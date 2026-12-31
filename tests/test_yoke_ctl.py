"""Unit and integration tests for tools/yoke_ctl.py."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

YOKE_ROOT = Path(__file__).resolve().parent.parent
TROLLEY_ROOT = YOKE_ROOT.parent.parent / "trolley" / "agent_text_audit_code"
sys.path.insert(0, str(YOKE_ROOT / "tools"))

import yoke_ctl  # noqa: E402


class YokeCtlValidationTests(unittest.TestCase):
    def test_sensitive_filename_guard_blocks_env_secrets_and_appsettings(self) -> None:
        self.assertTrue(yoke_ctl.is_sensitive_filename(".env"))
        self.assertTrue(yoke_ctl.is_sensitive_filename(".env.local"))
        self.assertTrue(yoke_ctl.is_sensitive_filename("secrets.json"))
        self.assertTrue(yoke_ctl.is_sensitive_filename("appsettings.Production.json"))
        self.assertFalse(yoke_ctl.is_sensitive_filename("GLOSSARY.md"))

    def test_rules_sync_and_check_detect_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rules").mkdir()
            (root / "rules" / "global.md").write_text(
                '---\ntrigger: always_on\ndescription: "Global"\n---\n\nSee [flutter.md](./flutter.md).\n',
                encoding="utf-8",
            )
            (root / "rules" / "dotnet.md").write_text(
                '---\ntrigger: glob\nglobs: "**/*.cs"\ndescription: "Dotnet"\n---\n\nBody.\n',
                encoding="utf-8",
            )
            (root / "rules" / "flutter.md").write_text(
                '---\ntrigger: glob\nglobs: "**/*.dart"\ndescription: "Flutter"\n---\n\nBody.\n',
                encoding="utf-8",
            )
            self.assertEqual(len(yoke_ctl.sync_rules(root, check_only=True)), 3)
            self.assertEqual(yoke_ctl.sync_rules(root, check_only=False), [])
            self.assertEqual(yoke_ctl.sync_rules(root, check_only=True), [])

            copilot_text = (root / "instructions" / "copilot.instructions.md").read_text(encoding="utf-8")
            self.assertIn('applyTo: "**"', copilot_text)
            self.assertIn("./flutter.instructions.md", copilot_text)

            (root / "instructions" / "copilot.instructions.md").write_text("drifted\n", encoding="utf-8")
            self.assertEqual(len(yoke_ctl.sync_rules(root, check_only=True)), 1)

    def test_validate_commit_message_enforces_conventional_commit_limits(self) -> None:
        self.assertEqual(yoke_ctl.validate_commit_message("feat: add recipe tag filter"), [])
        self.assertEqual(
            yoke_ctl.validate_commit_message(
                "fix: handle empty week\n\nExplain why the fallback now returns an empty list cleanly."
            ),
            [],
        )
        self.assertTrue(yoke_ctl.validate_commit_message("update: invalid type"))
        self.assertTrue(yoke_ctl.validate_commit_message("feat: " + "a" * 60))
        self.assertTrue(yoke_ctl.validate_commit_message("feat: short\nno blank line"))
        self.assertTrue(yoke_ctl.validate_commit_message("feat: short\n\n" + "x" * 80))

    def test_validate_intent_enforces_single_sentence_and_word_cap(self) -> None:
        self.assertEqual(yoke_ctl.validate_intent("Replace prose rules with executable checks and tests."), [])
        self.assertTrue(yoke_ctl.validate_intent(""))
        self.assertTrue(yoke_ctl.validate_intent("Sentence one. Sentence two."))
        self.assertTrue(yoke_ctl.validate_intent(" ".join(["word"] * 16)))

    def test_validate_glossary_accepts_trolley_and_rejects_leaks(self) -> None:
        valid = (
            "# Shop\n\nA grocery context.\n\n## Language\n\n"
            "**Cart**:\nItems selected for checkout.\n_Avoid_: Basket\n"
        )
        self.assertEqual(yoke_ctl.validate_glossary_text(valid), [])
        leaked = (
            "# Shop\n\nDesc.\n\n## Language\n\n"
            "**Cart**:\nStored via CartService.cs and POST /api/cart.\n_Avoid_: Basket\n"
        )
        self.assertTrue(yoke_ctl.validate_glossary_text(leaked))
        verbose = (
            "# Shop\n\nDesc.\n\n## Language\n\n"
            "**Cart**:\nOne. Two. Three.\n_Avoid_: Basket\n"
        )
        self.assertTrue(yoke_ctl.validate_glossary_text(verbose))

        if (TROLLEY_ROOT / "GLOSSARY.md").exists():
            trolley_glossary = (TROLLEY_ROOT / "GLOSSARY.md").read_text(encoding="utf-8")
            self.assertEqual(yoke_ctl.validate_glossary_text(trolley_glossary), [])

    def test_validate_adr_and_next_adr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            adr_dir = Path(tmp) / "adr"
            adr_dir.mkdir()
            (adr_dir / "0001-first-choice.md").write_text("# Use REST\n\nSimpler caching.\n", encoding="utf-8")
            self.assertEqual(yoke_ctl.validate_adr_directory(adr_dir), [])
            self.assertEqual(yoke_ctl.next_adr_number(adr_dir), "0002")

            (adr_dir / "0003-gap.md").write_text("# Gap\n\nSkipped 0002.\n", encoding="utf-8")
            self.assertTrue(yoke_ctl.validate_adr_directory(adr_dir))

        if (TROLLEY_ROOT / "docs" / "adr").exists():
            self.assertEqual(yoke_ctl.validate_adr_directory(TROLLEY_ROOT / "docs" / "adr"), [])

    def test_validate_exploration_enforces_location_lines_and_headings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            exp = Path(tmp) / "exploration.md"
            good = "\n".join(yoke_ctl.REQUIRED_EXPLORATION_HEADINGS) + "\n\nContent.\n"
            exp.write_text(good, encoding="utf-8")
            self.assertEqual(yoke_ctl.validate_exploration_file(exp, allow_in_repo=False), [])

            exp.write_text(good + ("line\n" * 120), encoding="utf-8")
            self.assertTrue(yoke_ctl.validate_exploration_file(exp, allow_in_repo=True))

            exp.write_text("## Only One\n", encoding="utf-8")
            self.assertTrue(yoke_ctl.validate_exploration_file(exp, allow_in_repo=True))

    def test_validate_spec_and_slice_order_waves_and_cycles(self) -> None:
        good_spec = """
## Problem Statement
Users wait too long.
## Solution
Batch requests.
## User Stories
1. As a shopper, I want fast lists.
## Implementation Decisions
Batch endpoint.
## Testing Decisions
HTTP seam.
## Vertical Slices
1. **Core batching**
   - **Blocked by:** None
   - **Delivers:** API
   - **Acceptance Criteria:**
     - [ ] Returns batch
2. **Client adapter**
   - **Blocked by:** 1
   - **Delivers:** Dart client
   - **Acceptance Criteria:**
     - [ ] Parses batch
3. **Cache layer**
   - **Blocked by:** 1
   - **Delivers:** ETag cache
   - **Acceptance Criteria:**
     - [ ] Caches ETag
## Out of Scope
Offline mode.
"""
        self.assertEqual(yoke_ctl.validate_spec_text(good_spec), [])
        waves, errors = yoke_ctl.compute_slice_waves(yoke_ctl.parse_spec_slices(good_spec))
        self.assertEqual(errors, [])
        self.assertEqual([[s["id"] for s in wave] for wave in waves], [[1], [2, 3]])

        cyclic = good_spec.replace("**Blocked by:** None", "**Blocked by:** 2")
        self.assertTrue(yoke_ctl.validate_spec_text(cyclic))

    def test_validate_spec_rejects_empty_required_sections_and_enforces_rules_budget(self) -> None:
        self.assertEqual(yoke_ctl.BUDGET_MAX_RULES_BYTES, 7_200)
        empty_decisions = """
## Problem Statement
Users wait too long.
## Solution
Batch requests.
## User Stories
1. As a shopper, I want fast lists.
## Implementation Decisions

## Testing Decisions
HTTP seam.
## Vertical Slices
1. **Core batching**
   - **Blocked by:** None
   - **Delivers:** API
   - **Acceptance Criteria:**
     - [ ] Returns batch
## Out of Scope
Offline mode.
"""
        errors = yoke_ctl.validate_spec_text(empty_decisions)
        self.assertTrue(any("## Implementation Decisions" in err for err in errors))

        empty_out_of_scope = empty_decisions.replace(
            "## Implementation Decisions\n\n", "## Implementation Decisions\nBatch endpoint.\n"
        ).replace("Offline mode.", "   \n")
        errors_oos = yoke_ctl.validate_spec_text(empty_out_of_scope)
        self.assertTrue(any("## Out of Scope" in err for err in errors_oos))

    def test_trello_title_rounds_fibonacci_and_flags_split(self) -> None:
        exact = yoke_ctl.format_trello_title(5, "Add caching")
        self.assertEqual(exact["title"], "[5] Add caching")
        self.assertFalse(exact["adjusted"])
        self.assertFalse(exact["split_recommended"])

        rounded = yoke_ctl.format_trello_title(4, "Refine flow")
        self.assertEqual(rounded["points"], 3)
        self.assertTrue(rounded["adjusted"])

        large = yoke_ctl.format_trello_title(13, "Rewrite sync")
        self.assertTrue(large["split_recommended"])

    def _init_repo_with_origin(self, tmp: str) -> tuple[Path, Path, Path, dict[str, str]]:
        """Create a bare origin, primary repo on main, and peer clone for pushing upstream updates."""
        env = {
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
            "PATH": "/usr/bin:/bin",
        }
        origin = Path(tmp) / "origin.git"
        repo = Path(tmp) / "repo"
        peer = Path(tmp) / "peer"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(origin)], check=True, capture_output=True, env=env)
        subprocess.run(["git", "clone", str(origin), str(repo)], check=True, capture_output=True, env=env)
        (repo / ".gitignore").write_text(".worktrees/\n", encoding="utf-8")
        (repo / "README.md").write_text("base\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True, capture_output=True, env=env)
        subprocess.run(["git", "-C", str(repo), "commit", "-m", "chore: init"], check=True, capture_output=True, env=env)
        subprocess.run(["git", "-C", str(repo), "push", "-u", "origin", "main"], check=True, capture_output=True, env=env)
        subprocess.run(["git", "clone", str(origin), str(peer)], check=True, capture_output=True, env=env)
        return origin, repo, peer, env

    def test_validate_spec_file_enforces_out_of_repo_placement(self) -> None:
        good_spec = """
## Problem Statement
Users wait too long.
## Solution
Batch requests.
## User Stories
1. As a shopper, I want fast lists.
## Implementation Decisions
Batch endpoint.
## Testing Decisions
HTTP seam.
## Vertical Slices
1. **Core batching**
   - **Blocked by:** None
   - **Delivers:** API
   - **Acceptance Criteria:**
     - [ ] Returns batch
## Out of Scope
Offline mode.
"""
        with tempfile.TemporaryDirectory() as tmp:
            ext_spec = Path(tmp) / "spec.md"
            ext_spec.write_text(good_spec, encoding="utf-8")
            self.assertEqual(yoke_ctl.validate_spec_file(ext_spec, allow_in_repo=False), [])

            missing = Path(tmp) / "missing.md"
            self.assertTrue(any("not found" in err.lower() for err in yoke_ctl.validate_spec_file(missing)))

            repo = Path(tmp) / "repo"
            repo.mkdir()
            (repo / ".git").mkdir()
            in_repo_spec = repo / "docs" / "specs" / "demo.md"
            in_repo_spec.parent.mkdir(parents=True)
            in_repo_spec.write_text(good_spec, encoding="utf-8")

            errs = yoke_ctl.validate_spec_file(in_repo_spec, allow_in_repo=False)
            self.assertTrue(any("outside the git working tree" in err for err in errs))
            self.assertEqual(yoke_ctl.validate_spec_file(in_repo_spec, allow_in_repo=True), [])

    def test_resolve_worktree_root_defaults_to_local_share_yoke(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(yoke_ctl.WORKTREE_ROOT_ENV, None)
            expected = (Path.home() / ".local" / "share" / "yoke" / "worktrees").resolve()
            self.assertEqual(yoke_ctl._resolve_worktree_root(), expected)

    def test_worktree_create_and_pull_base_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt_root = Path(tmp) / "wt_root"
            _origin, repo, peer, env = self._init_repo_with_origin(tmp)

            # Push a new commit to origin/main while primary checkout sits behind on main.
            (peer / "upstream1.txt").write_text("one\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(peer), "add", "."], check=True, capture_output=True, env=env)
            subprocess.run(["git", "-C", str(peer), "commit", "-m", "feat: upstream one"], check=True, capture_output=True, env=env)
            subprocess.run(["git", "-C", str(peer), "push", "origin", "main"], check=True, capture_output=True, env=env)
            upstream1_sha = subprocess.run(
                ["git", "-C", str(peer), "rev-parse", "HEAD"], check=True, text=True, capture_output=True, env=env
            ).stdout.strip()

            with mock.patch.dict(os.environ, {yoke_ctl.WORKTREE_ROOT_ENV: str(wt_root)}):
                created, errors = yoke_ctl.worktree_create(repo, "feat/new-flow")
                self.assertEqual(errors, [])
                assert created is not None
                self.assertEqual(created["base"], "main")
                self.assertEqual(created["base_sha"], upstream1_sha)
                self.assertEqual(created["branch"], "feat/new-flow")
                expected_wt = (wt_root / repo.name / "new-flow").resolve()
                self.assertEqual(created["worktree_path"], str(expected_wt))
                self.assertTrue(created["outside_repo"])
                self.assertFalse((repo / ".worktrees").exists())
                self.assertTrue((expected_wt / "upstream1.txt").exists())

                # Primary checkout stays on main and is fast-forwarded.
                primary_branch = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()
                primary_sha = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()
                self.assertEqual(primary_branch, "main")
                self.assertEqual(primary_sha, upstream1_sha)

                # Switch primary checkout to another branch and push another commit to origin/main.
                subprocess.run(["git", "-C", str(repo), "checkout", "-b", "chore/other"], check=True, capture_output=True, env=env)
                (peer / "upstream2.txt").write_text("two\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(peer), "add", "."], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(peer), "commit", "-m", "feat: upstream two"], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(peer), "push", "origin", "main"], check=True, capture_output=True, env=env)
                upstream2_sha = subprocess.run(
                    ["git", "-C", str(peer), "rev-parse", "HEAD"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()

                created2, errors2 = yoke_ctl.worktree_create(repo, "feat/second-flow")
                self.assertEqual(errors2, [])
                assert created2 is not None
                self.assertEqual(created2["base_sha"], upstream2_sha)
                self.assertTrue((wt_root / repo.name / "second-flow" / "upstream2.txt").exists())
                still_other = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()
                local_main_sha = subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "refs/heads/main"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()
                self.assertEqual(still_other, "chore/other")
                self.assertEqual(local_main_sha, upstream2_sha)

                # Guardrails: protected branches, -wt-, duplicate path/branch, diverged local main.
                for bad_branch in ("main", "master", "feat/bad-wt-name"):
                    res, errs = yoke_ctl.worktree_create(repo, bad_branch, pull=False)
                    self.assertIsNone(res)
                    self.assertTrue(errs)

                dup_res, dup_errs = yoke_ctl.worktree_create(repo, "feat/new-flow", pull=False)
                self.assertIsNone(dup_res)
                self.assertTrue(any("already exists" in e for e in dup_errs))

                dup_path_res, dup_path_errs = yoke_ctl.worktree_create(repo, "fix/new-flow", pull=False)
                self.assertIsNone(dup_path_res)
                self.assertTrue(any("Worktree path already exists" in e for e in dup_path_errs))

                # Diverge local main and verify pull_base_branch refuses non-FF update.
                subprocess.run(["git", "-C", str(repo), "checkout", "main"], check=True, capture_output=True, env=env)
                (repo / "local_only.txt").write_text("diverged\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(repo), "commit", "-m", "chore: local diverge"], check=True, capture_output=True, env=env)
                div_res, div_errs = yoke_ctl.worktree_create(repo, "feat/after-diverge")
                self.assertIsNone(div_res)
                self.assertTrue(any("cannot fast-forward" in e for e in div_errs))

    def test_worktree_sync_main_noop_rebase_and_conflict_abort(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt_root = Path(tmp) / "wt_root"
            _origin, repo, peer, env = self._init_repo_with_origin(tmp)
            with mock.patch.dict(os.environ, {yoke_ctl.WORKTREE_ROOT_ENV: str(wt_root)}):
                created, errors = yoke_ctl.worktree_create(repo, "feat/sync-me")
                self.assertEqual(errors, [])
                assert created is not None
                wt = Path(created["worktree_path"])

                (wt / "feature.txt").write_text("feature work\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(wt), "add", "."], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(wt), "commit", "-m", "feat: add feature"], check=True, capture_output=True, env=env)
                old_head = subprocess.run(
                    ["git", "-C", str(wt), "rev-parse", "HEAD"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()

                # No upstream updates.
                noop, noop_errs = yoke_ctl.worktree_sync_main(wt)
                self.assertEqual(noop_errs, [])
                assert noop is not None
                self.assertFalse(noop["updated"])
                self.assertFalse(noop["rebased"])
                self.assertEqual(noop["incoming_commits"], [])
                self.assertEqual(noop["ahead_count"], 1)
                self.assertEqual(noop["head_sha"], old_head)

                # Non-conflicting update on origin/main.
                (peer / "main_update.txt").write_text("from main\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(peer), "add", "."], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(peer), "commit", "-m", "feat: main update"], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(peer), "push", "origin", "main"], check=True, capture_output=True, env=env)
                new_main_sha = subprocess.run(
                    ["git", "-C", str(peer), "rev-parse", "HEAD"], check=True, text=True, capture_output=True, env=env
                ).stdout.strip()

                synced, sync_errs = yoke_ctl.worktree_sync_main(wt)
                self.assertEqual(sync_errs, [])
                assert synced is not None
                self.assertTrue(synced["updated"])
                self.assertTrue(synced["rebased"])
                self.assertFalse(synced["conflict"])
                self.assertEqual(synced["old_base_sha"], created["base_sha"])
                self.assertEqual(synced["new_base_sha"], new_main_sha)
                self.assertNotEqual(synced["head_sha"], old_head)
                self.assertEqual(len(synced["incoming_commits"]), 1)
                self.assertEqual(synced["incoming_commits"][0]["subject"], "feat: main update")
                self.assertEqual(synced["incoming_files"], ["main_update.txt"])
                self.assertEqual(synced["worktree_files"], ["feature.txt"])
                self.assertEqual(synced["overlapping_files"], [])
                self.assertTrue((wt / "main_update.txt").exists())

                # Conflicting update on origin/main.
                (peer / "feature.txt").write_text("conflicting main edit\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(peer), "add", "."], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(peer), "commit", "-m", "fix: edit feature"], check=True, capture_output=True, env=env)
                subprocess.run(["git", "-C", str(peer), "push", "origin", "main"], check=True, capture_output=True, env=env)

                out_buf = io.StringIO()
                err_buf = io.StringIO()
                with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
                    rc = yoke_ctl.main(["worktree", "--repo", str(wt), "sync-main"])
                self.assertEqual(rc, 1)
                payload = json.loads(out_buf.getvalue())
                self.assertTrue(payload["updated"])
                self.assertFalse(payload["rebased"])
                self.assertTrue(payload["conflict"])
                self.assertEqual(payload["conflict_files"], ["feature.txt"])
                self.assertEqual(payload["overlapping_files"], ["feature.txt"])
                self.assertIn("aborted", err_buf.getvalue())
                # Worktree must be clean after automatic rebase abort.
                self.assertEqual(yoke_ctl.worktree_verify_clean(wt), [])

    def test_worktree_verify_clean_is_scoped_to_current_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt_root = Path(tmp) / "wt_root"
            _origin, repo, _peer, _env = self._init_repo_with_origin(tmp)
            with mock.patch.dict(os.environ, {yoke_ctl.WORKTREE_ROOT_ENV: str(wt_root)}):
                alpha, err_a = yoke_ctl.worktree_create(repo, "feat/alpha", pull=False)
                beta, err_b = yoke_ctl.worktree_create(repo, "feat/beta", pull=False)
                self.assertEqual(err_a, [])
                self.assertEqual(err_b, [])
                assert alpha is not None and beta is not None
                wt_alpha = Path(alpha["worktree_path"])
                wt_beta = Path(beta["worktree_path"])

                spawned = yoke_ctl.worktree_spawn(wt_alpha, ["u1"])
                spawned_wt = Path(spawned["worktrees"][0]["worktree_path"])
                self.assertEqual(spawned_wt, (wt_root / repo.name / "alpha-wt-u1").resolve())
                self.assertFalse((wt_alpha / ".worktrees").exists())
                self.assertTrue(yoke_ctl.worktree_verify_clean(wt_alpha))
                self.assertEqual(yoke_ctl.worktree_verify_clean(wt_beta), [])

                yoke_ctl.worktree_cleanup(wt_alpha, ["u1"])
                self.assertFalse(spawned_wt.exists())
                self.assertEqual(yoke_ctl.worktree_verify_clean(wt_alpha), [])

    def test_branch_guard_and_worktree_lifecycle_in_temp_git_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt_root = Path(tmp) / "wt_root"
            repo = Path(tmp) / "repo"
            repo.mkdir()
            env = {
                "GIT_AUTHOR_NAME": "Test",
                "GIT_AUTHOR_EMAIL": "test@example.com",
                "GIT_COMMITTER_NAME": "Test",
                "GIT_COMMITTER_EMAIL": "test@example.com",
                "PATH": "/usr/bin:/bin",
            }
            subprocess.run(["git", "init", "-b", "main", str(repo)], check=True, capture_output=True, env=env)
            (repo / "README.md").write_text("init\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True, capture_output=True, env=env)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "chore: init"], check=True, capture_output=True, env=env)

            # Protected branch must fail guard.
            self.assertTrue(yoke_ctl.check_branch_guard(repo))

            subprocess.run(["git", "-C", str(repo), "checkout", "-b", "feat/parallel"], check=True, capture_output=True, env=env)
            self.assertEqual(yoke_ctl.check_branch_guard(repo), [])

            with mock.patch.dict(os.environ, {yoke_ctl.WORKTREE_ROOT_ENV: str(wt_root)}):
                spawned = yoke_ctl.worktree_spawn(repo, ["u1", "u2"])
                fork_sha = spawned["fork_sha"]
                self.assertFalse((repo / ".worktrees").exists())
                for unit in spawned["worktrees"]:
                    wt = Path(unit["worktree_path"])
                    self.assertEqual(wt, (wt_root / repo.name / f"parallel-wt-{unit['unit_id']}").resolve())
                    (wt / f"{unit['unit_id']}.txt").write_text(unit["unit_id"] + "\n", encoding="utf-8")
                    subprocess.run(["git", "-C", str(wt), "add", "."], check=True, capture_output=True, env=env)
                    subprocess.run(
                        ["git", "-C", str(wt), "commit", "-m", f"feat: add {unit['unit_id']}"],
                        check=True,
                        capture_output=True,
                        env=env,
                    )

                picked = yoke_ctl.worktree_integrate(repo, fork_sha, ["u1", "u2"])
                self.assertEqual(len(picked), 2)
                self.assertTrue((repo / "u1.txt").exists())
                self.assertTrue((repo / "u2.txt").exists())
                self.assertTrue(yoke_ctl.worktree_verify_clean(repo))

                yoke_ctl.worktree_cleanup(repo, ["u1", "u2"])
                self.assertEqual(yoke_ctl.worktree_verify_clean(repo), [])
                self.assertFalse((wt_root / repo.name).exists())

    def test_compute_and_format_repo_budget_reports_always_on_rules_and_skills(self) -> None:
        budget = yoke_ctl.compute_repo_budget(YOKE_ROOT)
        self.assertGreater(budget["always_on"]["bytes"], 0)
        self.assertEqual(budget["always_on"]["est_tokens"], budget["always_on"]["bytes"] // 4)
        self.assertEqual(
            budget["rules"]["bytes"],
            sum(item["bytes"] for item in budget["rules"]["files"]),
        )
        self.assertEqual(
            budget["rules"]["headroom_bytes"],
            yoke_ctl.BUDGET_MAX_RULES_BYTES - budget["rules"]["bytes"],
        )
        self.assertEqual(
            budget["skills"]["headroom_bytes"],
            yoke_ctl.BUDGET_MAX_TOTAL_SKILLS_BYTES - budget["skills"]["bytes"],
        )
        retro_entry = next(
            (item for item in budget["skills"]["skill_files"] if item["path"] == "skills/retro/SKILL.md"),
            None,
        )
        self.assertIsNotNone(retro_entry)
        assert retro_entry is not None
        self.assertGreater(retro_entry["headroom_bytes"], 0)

        report = yoke_ctl.format_budget_report(budget)
        self.assertIn("always_on (rules/global.md)", report)
        self.assertIn("rules/ total:", report)
        self.assertIn("skills/ total:", report)
        self.assertIn("skills/retro/SKILL.md", report)

    def test_audit_repo_report_cli_prints_budget_on_pass_and_fail(self) -> None:
        stdout_buf = io.StringIO()
        with contextlib.redirect_stdout(stdout_buf):
            rc = yoke_ctl.main(["--repo-root", str(YOKE_ROOT), "audit-repo", "--report"])
        self.assertEqual(rc, 0)
        pass_out = stdout_buf.getvalue()
        self.assertIn("Budget report", pass_out)
        self.assertIn("skills/retro/SKILL.md", pass_out)
        self.assertIn("Yoke repo audit passed.", pass_out)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rules").mkdir()
            (root / "rules" / "global.md").write_text("# Global\n", encoding="utf-8")
            big_skill = root / "skills" / "big"
            big_skill.mkdir(parents=True)
            (big_skill / "SKILL.md").write_text(
                '---\nname: big\ndescription: "Oversized"\n---\n\n' + ("x" * 4600),
                encoding="utf-8",
            )
            fail_out = io.StringIO()
            fail_err = io.StringIO()
            with contextlib.redirect_stdout(fail_out), contextlib.redirect_stderr(fail_err):
                rc_fail = yoke_ctl.main(["--repo-root", str(root), "audit-repo", "--report"])
            self.assertEqual(rc_fail, 1)
            self.assertIn("Budget report", fail_out.getvalue())
            self.assertIn("skills/big/SKILL.md", fail_out.getvalue())
            self.assertIn("ERROR:", fail_err.getvalue())

    def test_check_tla_reports_missing_tools_success_and_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "Demo.tla"
            spec.write_text("---- MODULE Demo ----\n====\n", encoding="utf-8")
            jar = Path(tmp) / "tla2tools.jar"
            jar.write_text("jar", encoding="utf-8")

            with mock.patch.object(yoke_ctl, "resolve_executable", return_value=None):
                errors, summary = yoke_ctl.check_tla(spec, jar_path=jar)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Java runtime not found" in err for err in errors))

            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/java"),
                mock.patch.object(yoke_ctl, "resolve_tla2tools_jar", return_value=None),
            ):
                errors, _ = yoke_ctl.check_tla(spec)
            self.assertTrue(any("tla2tools.jar not found" in err for err in errors))

            captured_cmd: list[str] = []

            def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                if "-h" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, "-noGenerateSpecTE\n", "")
                captured_cmd.extend(cmd)
                return subprocess.CompletedProcess(
                    cmd,
                    0,
                    (
                        "Model checking completed. No error has been found.\n"
                        "1,234 states generated, 567 distinct states found, 0 states left on queue.\n"
                        "The depth of the complete state graph search is 9.\n"
                    ),
                    "",
                )

            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/java"),
                mock.patch.object(yoke_ctl, "resolve_tla2tools_jar", return_value=jar),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_run),
            ):
                out_buf = io.StringIO()
                with contextlib.redirect_stdout(out_buf):
                    rc = yoke_ctl.main(["check-tla", str(spec), "--jar", str(jar), "--skip-diagram"])
            self.assertEqual(rc, 0)
            self.assertIn("-metadir", captured_cmd)
            self.assertIn("-noGenerateSpecTE", captured_cmd)
            metadir = captured_cmd[captured_cmd.index("-metadir") + 1]
            self.assertNotIn(str(spec.parent), metadir)
            self.assertIn("states: 1234", out_buf.getvalue())
            self.assertIn("distinct: 567", out_buf.getvalue())
            self.assertIn("depth: 9", out_buf.getvalue())

            def fake_fail(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                if "-h" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, "", "")
                return subprocess.CompletedProcess(cmd, 12, "Error: Invariant TypeOK is violated.\n", "")

            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/java"),
                mock.patch.object(yoke_ctl, "resolve_tla2tools_jar", return_value=jar),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_fail),
            ):
                errors, summary = yoke_ctl.check_tla(spec, jar_path=jar)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Invariant TypeOK is violated" in err for err in errors))

    def test_check_lean_scans_forbidden_keywords_and_runs_lake_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lean_dir = Path(tmp) / "lean"
            lean_dir.mkdir()
            (lean_dir / "lakefile.toml").write_text('name = "demo"\n', encoding="utf-8")
            (lean_dir / "Demo.lean").write_text(
                '-- sorry axiom in line comment\n'
                '/- outer /- sorry -/ axiom -/\n'
                'def msg : String := "sorry axiom"\n'
                'theorem ok : True := trivial\n',
                encoding="utf-8",
            )
            lake_cache = lean_dir / ".lake" / "pkg"
            lake_cache.mkdir(parents=True)
            (lake_cache / "Ignored.lean").write_text("axiom ignored : True\n", encoding="utf-8")

            with mock.patch.object(yoke_ctl, "resolve_executable", return_value=None):
                errors, _ = yoke_ctl.check_lean(lean_dir)
            self.assertTrue(any("elan-init.sh" in err for err in errors))

            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/lake"),
                mock.patch.object(
                    yoke_ctl.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess(["lake", "build"], 0, "Build completed.\n", ""),
                ),
            ):
                out_buf = io.StringIO()
                with contextlib.redirect_stdout(out_buf):
                    rc = yoke_ctl.main(["check-lean", str(lean_dir)])
            self.assertEqual(rc, 0)
            self.assertIn("0 sorry/axiom", out_buf.getvalue())

            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/lake"),
                mock.patch.object(
                    yoke_ctl.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess(["lake", "build"], 1, "", "type mismatch\n"),
                ),
            ):
                errors, summary = yoke_ctl.check_lean(lean_dir)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("type mismatch" in err for err in errors))

            (lean_dir / "Bad.lean").write_text("theorem bad : False := sorry\naxiom cheat : False\n", encoding="utf-8")
            with mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/lake"):
                errors, summary = yoke_ctl.check_lean(lean_dir)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Bad.lean:1: forbidden Lean keyword 'sorry'" in err for err in errors))
            self.assertTrue(any("Bad.lean:2: forbidden Lean keyword 'axiom'" in err for err in errors))

    def test_extract_mermaid_source_handles_raw_markdown_and_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mmd = Path(tmp) / "flow.mmd"
            mmd.write_text("flowchart TD\n  A --> B\n", encoding="utf-8")
            src, errors = yoke_ctl.extract_mermaid_source(mmd)
            self.assertEqual(errors, [])
            self.assertEqual(src, "flowchart TD\n  A --> B")

            md = Path(tmp) / "doc.md"
            md.write_text(
                "# Title\n\n```mermaid\nstateDiagram-v2\n  [*] --> A\n```\n\n```mermaid\nflowchart LR\n  X --> Y\n```\n",
                encoding="utf-8",
            )
            src_0, errors_0 = yoke_ctl.extract_mermaid_source(md, block_index=0)
            src_1, errors_1 = yoke_ctl.extract_mermaid_source(md, block_index=1)
            _, errors_oob = yoke_ctl.extract_mermaid_source(md, block_index=2)
            self.assertEqual(errors_0, [])
            self.assertEqual(errors_1, [])
            self.assertIn("stateDiagram-v2", src_0 or "")
            self.assertIn("flowchart LR", src_1 or "")
            self.assertTrue(any("out of range" in err for err in errors_oob))

            plain = Path(tmp) / "plain.md"
            plain.write_text("# No diagrams here\n", encoding="utf-8")
            _, errors_none = yoke_ctl.extract_mermaid_source(plain)
            self.assertTrue(any("No ```mermaid code block" in err for err in errors_none))

    def test_render_diagram_reports_missing_tools_errors_png_and_jpeg(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mmd = Path(tmp) / "diagram.mmd"
            mmd.write_text("flowchart TD\n  A --> B\n", encoding="utf-8")
            js_bundle = Path(tmp) / "mermaid.min.js"
            js_bundle.write_text("/* stub */", encoding="utf-8")
            png_out = Path(tmp) / "assets" / "diagram.png"
            jpg_out = Path(tmp) / "assets" / "diagram.jpg"

            with mock.patch.object(yoke_ctl, "resolve_chromium", return_value=None):
                errors, summary = yoke_ctl.render_diagram(mmd, out_path=png_out, mermaid_js_path=js_bundle)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Chromium browser not found" in err for err in errors))

            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=None),
            ):
                errors, _ = yoke_ctl.render_diagram(mmd, out_path=png_out)
            self.assertTrue(any("mermaid.min.js not found" in err for err in errors))

            def fake_syntax_error(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                return subprocess.CompletedProcess(
                    cmd, 0, '<body data-error="Syntax error in text"></body>', ""
                )

            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_syntax_error),
            ):
                errors, summary = yoke_ctl.render_diagram(mmd, out_path=png_out, mermaid_js_path=js_bundle)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Mermaid render error: Syntax error in text" in err for err in errors))

            captured_cmds: list[list[str]] = []

            def fake_success(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                captured_cmds.append(cmd)
                if "--dump-dom" in cmd:
                    return subprocess.CompletedProcess(
                        cmd, 0, '<body data-ready="1" data-width="640" data-height="480"></body>', ""
                    )
                for arg in cmd:
                    if arg.startswith("--screenshot="):
                        Path(arg.split("=", 1)[1]).write_bytes(b"fake-png-bytes")
                if cmd[0] == "/usr/bin/magick":
                    Path(cmd[-1]).write_bytes(b"fake-jpg-bytes")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_success),
            ):
                out_buf = io.StringIO()
                with contextlib.redirect_stdout(out_buf):
                    rc = yoke_ctl.main(
                        ["render-diagram", str(mmd), "--out", str(png_out), "--scale", "2", "--mermaid-js", str(js_bundle)]
                    )
            self.assertEqual(rc, 0)
            self.assertTrue(png_out.is_file())
            self.assertIn("640x480 @2x", out_buf.getvalue())
            shot_cmd = captured_cmds[1]
            self.assertIn("--window-size=640,480", shot_cmd)
            self.assertIn("--force-device-scale-factor=2", shot_cmd)

            captured_cmds.clear()
            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/magick"),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_success),
            ):
                errors, summary = yoke_ctl.render_diagram(mmd, out_path=jpg_out, mermaid_js_path=js_bundle)
            self.assertEqual(errors, [])
            self.assertTrue(summary["passed"])
            self.assertEqual(summary["format"], "jpg")
            self.assertTrue(jpg_out.is_file())
            self.assertEqual(captured_cmds[-1][0], "/usr/bin/magick")
            self.assertIn("-strip", captured_cmds[-1])

            # --check mode: missing output fails, matching hash passes, drifted hash fails.
            missing_out = Path(tmp) / "assets" / "missing.png"
            with mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"):
                errors, summary = yoke_ctl.render_diagram(
                    mmd, out_path=missing_out, check_only=True, mermaid_js_path=js_bundle
                )
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Missing rendered diagram" in err for err in errors))

            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_success),
            ):
                check_buf = io.StringIO()
                with contextlib.redirect_stdout(check_buf):
                    rc_sync = yoke_ctl.main(
                        ["render-diagram", str(mmd), "--out", str(png_out), "--check", "--mermaid-js", str(js_bundle)]
                    )
            self.assertEqual(rc_sync, 0)
            self.assertIn("Diagram in sync:", check_buf.getvalue())
            self.assertIn("skip visual inspection unless asked", check_buf.getvalue())

            png_out.write_bytes(b"drifted-png-bytes")
            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_success),
            ):
                errors, summary = yoke_ctl.render_diagram(
                    mmd, out_path=png_out, check_only=True, mermaid_js_path=js_bundle
                )
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Diagram out of sync" in err for err in errors))

            # Headless Chromium chrome-height compensation expands --window-size and crops PNG cleanly.
            chrome_cmds: list[list[str]] = []

            def fake_chrome_overhead(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                chrome_cmds.append(cmd)
                if "--dump-dom" in cmd:
                    return subprocess.CompletedProcess(
                        cmd,
                        0,
                        '<body data-ready="1" data-width="640" data-height="480" data-chrome-w="0" data-chrome-h="143"></body>',
                        "",
                    )
                for arg in cmd:
                    if arg.startswith("--screenshot="):
                        Path(arg.split("=", 1)[1]).write_bytes(b"tall-png-bytes")
                if cmd[0] == "/usr/bin/magick":
                    Path(cmd[-1]).write_bytes(b"cropped-png-bytes")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            cropped_out = Path(tmp) / "assets" / "cropped.png"
            with (
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/magick"),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_chrome_overhead),
            ):
                errors, summary = yoke_ctl.render_diagram(
                    mmd, out_path=cropped_out, scale=2, mermaid_js_path=js_bundle
                )
            self.assertEqual(errors, [])
            self.assertTrue(summary["passed"])
            self.assertIn("--window-size=640,623", chrome_cmds[1])
            self.assertEqual(chrome_cmds[2][0], "/usr/bin/magick")
            self.assertIn("-crop", chrome_cmds[2])
            self.assertIn("1280x960+0+0", chrome_cmds[2])

            dark_html = yoke_ctl._build_mermaid_html("stateDiagram-v2\n  [*] --> A\n", js_bundle, theme="yoke")
            self.assertIn("#0d1117", dark_html)
            self.assertIn("#1d4ed8", dark_html)

    def test_verify_tla_diagram_pair_and_check_tla_enforce_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spec_dir = Path(tmp)
            spec = spec_dir / "OrderFlow.tla"
            spec.write_text("---- MODULE OrderFlow ----\n====\n", encoding="utf-8")
            jar = spec_dir / "tla2tools.jar"
            jar.write_text("jar", encoding="utf-8")
            js_bundle = spec_dir / "mermaid.min.js"
            js_bundle.write_text("/* stub */", encoding="utf-8")

            # Missing both .mmd and .png.
            errors, _ = yoke_ctl.verify_tla_diagram_pair(spec, mermaid_js_path=js_bundle)
            self.assertTrue(any("Missing statechart source" in err for err in errors))
            self.assertTrue(any("Missing rendered statechart" in err for err in errors))

            # Ambiguous .png + .jpg.
            mmd = spec_dir / "OrderFlow.mmd"
            mmd.write_text("stateDiagram-v2\n  [*] --> idle\n", encoding="utf-8")
            png = spec_dir / "OrderFlow.png"
            jpg = spec_dir / "OrderFlow.jpg"
            png.write_bytes(b"rendered-bytes")
            jpg.write_bytes(b"rendered-bytes")
            errors, _ = yoke_ctl.verify_tla_diagram_pair(spec, mermaid_js_path=js_bundle)
            self.assertTrue(any("Ambiguous rendered statecharts" in err for err in errors))
            jpg.unlink()

            def fake_all(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                if "tlc2.TLC" in cmd:
                    if "-h" in cmd:
                        return subprocess.CompletedProcess(cmd, 0, "-noGenerateSpecTE\n", "")
                    return subprocess.CompletedProcess(
                        cmd,
                        0,
                        (
                            "Model checking completed. No error has been found.\n"
                            "10 states generated, 5 distinct states found, 0 states left on queue.\n"
                            "The depth of the complete state graph search is 3.\n"
                        ),
                        "",
                    )
                if "--dump-dom" in cmd:
                    return subprocess.CompletedProcess(
                        cmd, 0, '<body data-ready="1" data-width="400" data-height="300"></body>', ""
                    )
                for arg in cmd:
                    if arg.startswith("--screenshot="):
                        Path(arg.split("=", 1)[1]).write_bytes(b"rendered-bytes")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/java"),
                mock.patch.object(yoke_ctl, "resolve_tla2tools_jar", return_value=jar),
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_all),
            ):
                errors, summary = yoke_ctl.check_tla(spec, jar_path=jar, mermaid_js_path=js_bundle)
            self.assertEqual(errors, [])
            self.assertTrue(summary["passed"])
            self.assertTrue(summary["diagram"]["in_sync"])

            png.write_bytes(b"stale-bytes")
            with (
                mock.patch.object(yoke_ctl, "resolve_executable", return_value="/usr/bin/java"),
                mock.patch.object(yoke_ctl, "resolve_tla2tools_jar", return_value=jar),
                mock.patch.object(yoke_ctl, "resolve_chromium", return_value="/usr/bin/chromium-browser"),
                mock.patch.object(yoke_ctl, "resolve_mermaid_js", return_value=js_bundle),
                mock.patch.object(yoke_ctl.subprocess, "run", side_effect=fake_all),
            ):
                errors, summary = yoke_ctl.check_tla(spec, jar_path=jar, mermaid_js_path=js_bundle)
            self.assertFalse(summary["passed"])
            self.assertTrue(any("Diagram out of sync" in err for err in errors))

    def test_pr_image_url_and_validate_pr_body(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "-C", str(repo), "init", "-b", "main"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "remote", "add", "origin", "git@github.com:acme/demo.git"],
                check=True,
            )
            img = repo / "formal" / "tla" / "Flow.png"
            img.parent.mkdir(parents=True)
            img.write_bytes(b"png")
            untracked = repo / "formal" / "tla" / "Draft.png"
            untracked.write_bytes(b"png")
            subprocess.run(["git", "-C", str(repo), "add", "formal/tla/Flow.png"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "chore: add diagram"], check=True, capture_output=True)
            head_sha = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"],
                check=True,
                text=True,
                capture_output=True,
            ).stdout.strip()

            # SSH remote
            url, errs = yoke_ctl.build_pr_image_url("formal/tla/Flow.png", repo=repo)
            self.assertEqual(errs, [])
            self.assertEqual(url, f"https://github.com/acme/demo/blob/{head_sha}/formal/tla/Flow.png?raw=true")

            # HTTPS remote
            subprocess.run(
                ["git", "-C", str(repo), "remote", "set-url", "origin", "https://github.com/acme/demo.git"],
                check=True,
            )
            url, errs = yoke_ctl.build_pr_image_url("formal/tla/Flow.png", repo=repo)
            self.assertEqual(errs, [])
            self.assertEqual(url, f"https://github.com/acme/demo/blob/{head_sha}/formal/tla/Flow.png?raw=true")

            # Untracked file rejected
            url, errs = yoke_ctl.build_pr_image_url("formal/tla/Draft.png", repo=repo)
            self.assertIsNone(url)
            self.assertTrue(any("not committed at HEAD" in err for err in errs))

            # Path traversal rejected
            url, errs = yoke_ctl.build_pr_image_url("../outside.png", repo=repo)
            self.assertIsNone(url)
            self.assertTrue(any("traverse outside" in err for err in errs))

            # Non-GitHub remote rejected
            subprocess.run(
                ["git", "-C", str(repo), "remote", "set-url", "origin", "https://gitlab.com/acme/demo.git"],
                check=True,
            )
            url, errs = yoke_ctl.build_pr_image_url("formal/tla/Flow.png", repo=repo)
            self.assertIsNone(url)
            self.assertTrue(any("not a supported GitHub URL" in err for err in errs))

            # Restore GitHub remote for validate_pr_body tests
            subprocess.run(
                ["git", "-C", str(repo), "remote", "set-url", "origin", "git@github.com:acme/demo.git"],
                check=True,
            )
            valid_body = (
                f"![Flow](https://github.com/acme/demo/blob/{head_sha}/formal/tla/Flow.png?raw=true)\n"
                "```markdown\n![Example](relative/ignored.png)\n```\n"
            )
            self.assertEqual(yoke_ctl.validate_pr_body_text(valid_body, repo=repo), [])

            rel_errs = yoke_ctl.validate_pr_body_text("![Flow](formal/tla/Flow.png)", repo=repo)
            self.assertEqual(len(rel_errs), 1)
            self.assertIn("yoke-ctl pr-image-url formal/tla/Flow.png", rel_errs[0])
            self.assertIn(f"https://github.com/acme/demo/blob/{head_sha}/formal/tla/Flow.png?raw=true", rel_errs[0])

            no_raw_errs = yoke_ctl.validate_pr_body_text(
                f"![Flow](https://github.com/acme/demo/blob/{head_sha}/formal/tla/Flow.png)",
                repo=repo,
            )
            self.assertEqual(len(no_raw_errs), 1)
            self.assertIn("?raw=true", no_raw_errs[0])

            missing_errs = yoke_ctl.validate_pr_body_text(
                f"![Missing](https://github.com/acme/demo/blob/{head_sha}/formal/tla/Nope.png?raw=true)",
                repo=repo,
            )
            self.assertEqual(len(missing_errs), 1)
            self.assertIn("does not exist at HEAD", missing_errs[0])

            raw_missing_errs = yoke_ctl.validate_pr_body_text(
                f"![Missing](https://raw.githubusercontent.com/acme/demo/{head_sha}/formal/tla/Nope.png)",
                repo=repo,
            )
            self.assertEqual(len(raw_missing_errs), 1)
            self.assertIn("does not exist at HEAD", raw_missing_errs[0])

    def test_live_yoke_repo_passes_audit(self) -> None:
        self.assertEqual(yoke_ctl.audit_yoke_repo(YOKE_ROOT), [])


if __name__ == "__main__":
    unittest.main()
