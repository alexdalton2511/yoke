#!/usr/bin/env python3
"""Executable governance, validation, rule-sync, and git-worktree CLI for Yoke."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

COMMIT_TYPES = ("feat", "fix", "test", "refactor", "docs", "chore")
COMMIT_SUBJECT_RE = re.compile(r"^(feat|fix|test|refactor|docs|chore): \S.*$")
MAX_COMMIT_SUBJECT_LEN = 50
MAX_COMMIT_BODY_LINE_LEN = 72
MAX_INTENT_WORDS = 15
MAX_EXPLORATION_LINES = 120
MAX_GLOSSARY_SENTENCES = 2
FIBONACCI_POINTS = (1, 2, 3, 5, 8, 13, 21)
SPLIT_THRESHOLD_POINTS = 13

RULE_TARGETS = (
    ("global.md", "copilot.instructions.md", "**"),
    ("dotnet.md", "dotnet.instructions.md", "**/*.{cs,csproj,sln,slnx}"),
    ("flutter.md", "flutter.instructions.md", "**/*.dart"),
)

REQUIRED_EXPLORATION_HEADINGS = (
    "## Modules & Entrypoints",
    "## Public Seams & Prior Art",
    "## Invariants & Constraints",
    "## Verification Commands",
)

REQUIRED_SPEC_HEADINGS = (
    "## Problem Statement",
    "## Solution",
    "## User Stories",
    "## Implementation Decisions",
    "## Testing Decisions",
    "## Vertical Slices",
    "## Out of Scope",
)

ALLOWED_ADR_STATUSES = ("proposed", "accepted", "deprecated", "superseded")
ADR_FILENAME_RE = re.compile(r"^(\d{4})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
GLOSSARY_TERM_RE = re.compile(r"^\*\*([^*]+)\*\*:\s*$", re.MULTILINE)
LEAKED_CODE_REF_RE = re.compile(
    r"(?:\b\w+\.(?:cs|dart|csproj|sln|slnx|tsx?|jsx?)\b|"
    r"\b(?:SELECT|INSERT|UPDATE|DELETE)\s+.+\bFROM\b|"
    r"\bdb\.\w+\.(?:find|insert|update|delete)|"
    r"\b(?:GET|POST|PUT|PATCH|DELETE)\s+/api/)",
    re.IGNORECASE,
)

# Token budgets enforced by `audit-repo` (bytes / 4 approximation).
BUDGET_MAX_RULES_BYTES = 7_200
BUDGET_MAX_SINGLE_SKILL_BYTES = 4_500
BUDGET_MAX_TOTAL_SKILLS_BYTES = 42_000

TLA2TOOLS_CANDIDATES = (
    Path.home() / ".local" / "share" / "tla" / "tla2tools.jar",
    Path("/usr/local/share/tla/tla2tools.jar"),
)
ELAN_BIN_DIR = Path.home() / ".elan" / "bin"
LEAN_FORBIDDEN_RE = re.compile(r"\b(sorry|axiom)\b")
TLC_STATS_RE = re.compile(
    r"([\d,]+)\s+states generated,\s+([\d,]+)\s+distinct states found",
)
TLC_DEPTH_RE = re.compile(r"The depth of the complete state graph search is\s+([\d,]+)")
TLC_FINAL_DEPTH_RE = re.compile(r"depth\s+(?:of\s+)?([\d,]+)", re.IGNORECASE)
MAX_TLC_FAILURE_LINES = 40

MERMAID_JS_CANDIDATES = (
    Path.home() / ".local" / "share" / "yoke" / "mermaid.min.js",
    Path("/usr/local/share/yoke/mermaid.min.js"),
)
CHROMIUM_CANDIDATES = ("chromium-browser", "chromium", "google-chrome", "google-chrome-stable")
MERMAID_FENCE_RE = re.compile(r"```mermaid[ \t]*\r?\n(.*?)\r?\n```", re.DOTALL)
DIAGRAM_DATA_WIDTH_RE = re.compile(r'data-width="(\d+)"')
DIAGRAM_DATA_HEIGHT_RE = re.compile(r'data-height="(\d+)"')
DIAGRAM_DATA_CHROME_W_RE = re.compile(r'data-chrome-w="(\d+)"')
DIAGRAM_DATA_CHROME_H_RE = re.compile(r'data-chrome-h="(\d+)"')
DIAGRAM_DATA_ERROR_RE = re.compile(r'data-error="([^"]*)"')
MEASURE_WINDOW_WIDTH = 1000
MEASURE_WINDOW_HEIGHT = 800
DIAGRAM_PADDING_PX = 32
DEFAULT_DIAGRAM_THEME = "yoke"
DEFAULT_DIAGRAM_SCALE = 2
DEFAULT_JPEG_QUALITY = 92
MIN_DIAGRAM_DIM_PX = 200
MAX_DIAGRAM_DIM_PX = 16_000


def is_sensitive_filename(path: Path | str) -> bool:
    """Return True for filenames that must never be read or scanned."""
    name = Path(path).name.lower()
    return name.startswith(".env") or "secret" in name or name.startswith("appsettings")


def _safe_read_text(path: Path) -> str:
    if is_sensitive_filename(path):
        raise ValueError(f"Refusing to read sensitive file: {path.name}")
    return path.read_text(encoding="utf-8")


def _split_frontmatter(markdown: str) -> tuple[dict[str, str], str]:
    if not markdown.startswith("---\n"):
        return {}, markdown
    end = markdown.find("\n---\n", 4)
    if end == -1:
        return {}, markdown
    raw_meta = markdown[4:end]
    body = markdown[end + 5 :]
    meta: dict[str, str] = {}
    for line in raw_meta.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta, body


def _count_sentences(text: str) -> int:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return 0
    # Strip abbreviations / decimals so sentence counts stay accurate.
    cleaned = re.sub(r"\b(?:e\.g|i\.e|vs|etc)\.", "abbr", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\d+\.\d+", "num", cleaned)
    parts = [part.strip() for part in re.split(r"[.!?]+(?:\s+|$)", cleaned) if part.strip()]
    return max(1, len(parts))


def _repo_root_default() -> Path:
    return Path(__file__).resolve().parent.parent


def compile_rule_to_instruction(source_text: str, apply_to: str) -> str:
    """Convert an Antigravity rule markdown file into a Copilot `.instructions.md` file."""
    meta, body = _split_frontmatter(source_text)
    description = meta.get("description", "Repository instructions")
    compiled_body = (
        body.replace("(./flutter.md)", "(./flutter.instructions.md)")
        .replace("(./dotnet.md)", "(./dotnet.instructions.md)")
        .replace("`rules/global.md`", "`instructions/copilot.instructions.md`")
        .replace("`rules/dotnet.md`", "`instructions/dotnet.instructions.md`")
        .replace("`rules/flutter.md`", "`instructions/flutter.instructions.md`")
        .replace("[flutter.md](./flutter.instructions.md)", "[flutter.instructions.md](./flutter.instructions.md)")
        .replace("[dotnet.md](./dotnet.instructions.md)", "[dotnet.instructions.md](./dotnet.instructions.md)")
        .strip()
    )
    header = (
        "---\n"
        f'description: "{description}"\n'
        f'applyTo: "{apply_to}"\n'
        "---\n\n"
        "<!-- Generated by tools/yoke_ctl.py rules-sync. Edit rules/*.md instead. -->\n\n"
    )
    return header + compiled_body + "\n"


def sync_rules(repo_root: Path, check_only: bool = False) -> list[str]:
    """Compile `rules/*.md` into `instructions/*.instructions.md` or verify parity."""
    rules_dir = repo_root / "rules"
    instructions_dir = repo_root / "instructions"
    instructions_dir.mkdir(parents=True, exist_ok=True)
    drifts: list[str] = []

    for rule_name, instruction_name, apply_to in RULE_TARGETS:
        rule_path = rules_dir / rule_name
        inst_path = instructions_dir / instruction_name
        if not rule_path.exists():
            drifts.append(f"Missing canonical rule file: {rule_path.relative_to(repo_root)}")
            continue
        expected = compile_rule_to_instruction(_safe_read_text(rule_path), apply_to)
        actual = _safe_read_text(inst_path) if inst_path.exists() else None
        if actual != expected:
            if check_only:
                drifts.append(f"Out of sync: {inst_path.relative_to(repo_root)} (run rules-sync)")
            else:
                inst_path.write_text(expected, encoding="utf-8")
    return drifts


def validate_commit_message(message: str) -> list[str]:
    """Validate Conventional Commit subject and body formatting."""
    errors: list[str] = []
    lines = message.replace("\r\n", "\n").rstrip("\n").split("\n")
    if not lines or not lines[0].strip():
        return ["Commit message subject cannot be empty."]
    subject = lines[0]
    if not COMMIT_SUBJECT_RE.match(subject):
        errors.append(
            f"Subject '{subject}' must match '<type>: <description>' with type in {COMMIT_TYPES}."
        )
    if len(subject) > MAX_COMMIT_SUBJECT_LEN:
        errors.append(
            f"Subject length {len(subject)} exceeds {MAX_COMMIT_SUBJECT_LEN} characters."
        )
    if len(lines) > 1 and lines[1] != "":
        errors.append("Second line must be blank separating subject and body.")
    for line_no, body_line in enumerate(lines[2:], start=3):
        if len(body_line) > MAX_COMMIT_BODY_LINE_LEN:
            errors.append(
                f"Body line {line_no} length {len(body_line)} exceeds {MAX_COMMIT_BODY_LINE_LEN} characters."
            )
    return errors


def validate_intent(intent: str) -> list[str]:
    """Validate a confirmed DoR/bug intent (1 crisp sentence, <= 15 words)."""
    cleaned = intent.strip()
    if not cleaned:
        return ["Intent cannot be empty."]
    errors: list[str] = []
    words = cleaned.split()
    if len(words) > MAX_INTENT_WORDS:
        errors.append(f"Intent has {len(words)} words; maximum is {MAX_INTENT_WORDS}.")
    if _count_sentences(cleaned) > 1:
        errors.append("Intent must be a single sentence.")
    return errors


def validate_glossary_text(text: str) -> list[str]:
    """Validate GLOSSARY.md format, tightness, and absence of implementation details."""
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or not lines[0].startswith("# "):
        errors.append("GLOSSARY.md must begin with an '# <Context Name>' heading.")
    if "## Language" not in text:
        errors.append("GLOSSARY.md must include a '## Language' section.")
        return errors

    language_section = text.split("## Language", 1)[1]
    term_matches = list(GLOSSARY_TERM_RE.finditer(language_section))
    if not term_matches:
        errors.append("GLOSSARY.md '## Language' section defines no '**Term**:' entries.")
        return errors

    for index, match in enumerate(term_matches):
        term = match.group(1).strip()
        block_start = match.end()
        block_end = term_matches[index + 1].start() if index + 1 < len(term_matches) else len(language_section)
        block = language_section[block_start:block_end].strip()
        block_lines = [line.strip() for line in block.splitlines() if line.strip() and not line.strip().startswith("#")]
        if not block_lines:
            errors.append(f"Term '{term}' is missing a definition.")
            continue
        def_lines = [line for line in block_lines if not line.startswith("_Avoid_:")]
        definition = " ".join(def_lines)
        sentence_count = _count_sentences(definition)
        if sentence_count > MAX_GLOSSARY_SENTENCES:
            errors.append(
                f"Term '{term}' definition has {sentence_count} sentences; maximum is {MAX_GLOSSARY_SENTENCES}."
            )
        if LEAKED_CODE_REF_RE.search(definition):
            errors.append(f"Term '{term}' definition leaks implementation details (file path, SQL, or route).")
    return errors


def validate_adr_directory(adr_dir: Path) -> list[str]:
    """Validate sequential numbering, headings, optional Status frontmatter, and body in docs/adr/."""
    if not adr_dir.exists():
        return []
    files = sorted(path for path in adr_dir.iterdir() if path.is_file() and path.suffix == ".md")
    if not files:
        return []

    errors: list[str] = []
    expected_num = 1
    for path in files:
        match = ADR_FILENAME_RE.match(path.name)
        if not match:
            errors.append(f"ADR filename '{path.name}' must match NNNN-kebab-slug.md.")
            continue
        num = int(match.group(1))
        if num != expected_num:
            errors.append(f"ADR '{path.name}' breaks sequential numbering (expected {expected_num:04d}).")
        expected_num = num + 1

        content = _safe_read_text(path)
        meta, body = _split_frontmatter(content)
        status = meta.get("status")
        if status and not any(status.lower().startswith(allowed) for allowed in ALLOWED_ADR_STATUSES):
            errors.append(f"ADR '{path.name}' has invalid status '{status}'.")
        body_lines = [line.strip() for line in body.splitlines() if line.strip()]
        if not body_lines or not body_lines[0].startswith("# "):
            errors.append(f"ADR '{path.name}' must contain an H1 decision title.")
        if len(body_lines) < 2:
            errors.append(f"ADR '{path.name}' must contain a decision rationale paragraph.")
    return errors


def next_adr_number(adr_dir: Path) -> str:
    """Return the next sequential 4-digit ADR number."""
    if not adr_dir.exists():
        return "0001"
    numbers = []
    for path in adr_dir.iterdir():
        match = ADR_FILENAME_RE.match(path.name)
        if match:
            numbers.append(int(match.group(1)))
    return f"{(max(numbers) + 1 if numbers else 1):04d}"


def _is_inside_git_worktree(path: Path) -> bool:
    current = path.resolve()
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return True
    return False


def validate_exploration_file(path: Path, allow_in_repo: bool = False) -> list[str]:
    """Validate out-of-repo placement, <= 120 lines, and required headings of exploration.md."""
    errors: list[str] = []
    if not path.exists():
        return [f"Exploration brief not found: {path}"]
    if not allow_in_repo and _is_inside_git_worktree(path):
        errors.append(f"Exploration brief '{path}' must live outside the git working tree.")
    text = _safe_read_text(path)
    line_count = len(text.splitlines())
    if line_count > MAX_EXPLORATION_LINES:
        errors.append(
            f"Exploration brief has {line_count} lines; maximum is {MAX_EXPLORATION_LINES}."
        )
    for heading in REQUIRED_EXPLORATION_HEADINGS:
        if heading not in text:
            errors.append(f"Exploration brief is missing required heading '{heading}'.")
    return errors


def parse_spec_slices(spec_text: str) -> list[dict[str, Any]]:
    """Parse numbered vertical slices and their 'Blocked by:' edges from a spec markdown file."""
    if "## Vertical Slices" not in spec_text:
        return []
    after = spec_text.split("## Vertical Slices", 1)[1]
    section = after.split("\n## ", 1)[0]
    slice_re = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*\s*$", re.MULTILINE)
    matches = list(slice_re.finditer(section))
    slices: list[dict[str, Any]] = []
    for index, match in enumerate(matches):
        slice_id = int(match.group(1))
        title = match.group(2).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(section)
        body = section[start:end]

        blocked_match = re.search(r"\*\*Blocked by:\*\*\s*(.+)", body)
        blocked_raw = blocked_match.group(1).strip() if blocked_match else "None"
        blocked_by: list[int] = []
        if not blocked_raw.lower().startswith("none"):
            blocked_by = [int(num) for num in re.findall(r"\b(\d+)\b", blocked_raw)]
        ac_count = len(re.findall(r"^\s*-\s+\[[ xX]\]\s+", body, re.MULTILINE))
        slices.append(
            {
                "id": slice_id,
                "title": title,
                "blocked_by": blocked_by,
                "ac_count": ac_count,
            }
        )
    return slices


def compute_slice_waves(slices: list[dict[str, Any]]) -> tuple[list[list[dict[str, Any]]], list[str]]:
    """Topologically group vertical slices into deterministic execution waves."""
    errors: list[str] = []
    by_id = {item["id"]: item for item in slices}
    for item in slices:
        for dep in item["blocked_by"]:
            if dep not in by_id:
                errors.append(f"Slice {item['id']} references unknown blocker {dep}.")
    if errors:
        return [], errors

    remaining = {item["id"]: set(item["blocked_by"]) for item in slices}
    waves: list[list[dict[str, Any]]] = []
    while remaining:
        ready = sorted(sid for sid, deps in remaining.items() if not deps)
        if not ready:
            return [], [f"Dependency cycle detected among slices: {sorted(remaining.keys())}"]
        waves.append([by_id[sid] for sid in ready])
        for sid in ready:
            del remaining[sid]
        for deps in remaining.values():
            deps.difference_update(ready)
    return waves, []


def _extract_h2_section(text: str, heading: str) -> str | None:
    """Return body prose between `heading` and the next `## ` heading, or None if missing."""
    match = re.search(rf"^{re.escape(heading)}[ \t]*$", text, re.MULTILINE)
    if not match:
        return None
    after = text[match.end() :]
    next_h2 = re.search(r"^## ", after, re.MULTILINE)
    return after[: next_h2.start()] if next_h2 else after


def validate_spec_text(spec_text: str) -> list[str]:
    """Validate spec template headings, non-empty bodies, slice blockers, ACs, and DAG acyclicity."""
    errors: list[str] = []
    for heading in REQUIRED_SPEC_HEADINGS:
        section = _extract_h2_section(spec_text, heading)
        if section is None:
            errors.append(f"Spec is missing required heading '{heading}'.")
        elif not section.strip():
            errors.append(f"Spec required section '{heading}' must contain non-empty content.")
    slices = parse_spec_slices(spec_text)
    if not slices:
        errors.append("Spec '## Vertical Slices' contains no numbered '**<Title>**' slices.")
        return errors
    for item in slices:
        if item["ac_count"] == 0:
            errors.append(f"Slice {item['id']} ('{item['title']}') has no '- [ ]' Acceptance Criteria.")
    _, dag_errors = compute_slice_waves(slices)
    errors.extend(dag_errors)
    return errors


def validate_spec_file(path: Path, allow_in_repo: bool = False) -> list[str]:
    """Validate out-of-repo placement and required structure of a sprint spec file."""
    if not path.exists():
        return [f"Spec not found: {path}"]
    errors: list[str] = []
    if not allow_in_repo and _is_inside_git_worktree(path):
        errors.append(
            f"Spec '{path}' must live outside the git working tree (use /tmp/<repo>-<slug>/spec.md)."
        )
    errors.extend(validate_spec_text(_safe_read_text(path)))
    return errors


def format_trello_title(points: int | float, title: str) -> dict[str, Any]:
    """Validate/round story points to Fibonacci and format '[<points>] <Title>'."""
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValueError("Card title cannot be empty.")
    rounded = min(FIBONACCI_POINTS, key=lambda candidate: (abs(candidate - points), candidate))
    adjusted = rounded != points
    return {
        "title": f"[{rounded}] {cleaned_title}",
        "points": rounded,
        "input_points": points,
        "adjusted": adjusted,
        "split_recommended": rounded >= SPLIT_THRESHOLD_POINTS,
    }


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        check=check,
    )


def check_branch_guard(repo: Path, require_clean: bool = True) -> list[str]:
    """Fail if the repo is on main/master or (optionally) has a dirty working tree."""
    errors: list[str] = []
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if branch in {"main", "master"}:
        errors.append(f"Refusing to operate directly on protected branch '{branch}'.")
    if require_clean:
        status_lines = [
            line
            for line in _git(repo, "status", "--porcelain").stdout.splitlines()
            if not line[3:].startswith(".worktrees")
        ]
        if status_lines:
            errors.append("Working tree is not clean.")
    return errors


WORKTREE_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
WORKTREE_ROOT_ENV = "YOKE_WORKTREE_ROOT"


def _resolve_worktree_root(worktree_root: Path | None = None) -> Path:
    """Resolve the external root directory for Yoke-managed git worktrees."""
    if worktree_root is not None:
        return worktree_root.expanduser().resolve()
    env_root = os.environ.get(WORKTREE_ROOT_ENV, "").strip()
    if env_root:
        return Path(env_root).expanduser().resolve()
    return (Path.home() / ".local" / "share" / "yoke" / "worktrees").resolve()


def _is_subpath(child: Path, parent: Path) -> bool:
    """Return True if `child` resolves inside (or equal to) `parent`."""
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _validate_repo_name(common_root: Path) -> tuple[str | None, str | None]:
    repo_name = common_root.name.strip()
    if not repo_name or repo_name in {".", ".."}:
        return None, f"Could not derive a valid repository name from '{common_root}'."
    return repo_name, None


def _git_common_repo_root(repo: Path) -> Path:
    """Resolve the shared repository root directory from either the main checkout or a worktree."""
    raw = _git(repo, "rev-parse", "--git-common-dir").stdout.strip()
    common_dir = Path(raw)
    if not common_dir.is_absolute():
        common_dir = (repo.resolve() / common_dir).resolve()
    else:
        common_dir = common_dir.resolve()
    return common_dir.parent if common_dir.name == ".git" else common_dir


def _find_worktree_for_branch(repo: Path, branch: str) -> Path | None:
    """Return the worktree path that currently has `branch` checked out, if any."""
    target_ref = f"refs/heads/{branch}"
    wt_list = _git(repo, "worktree", "list", "--porcelain").stdout
    current_wt: Path | None = None
    for line in wt_list.splitlines():
        if line.startswith("worktree "):
            current_wt = Path(line.split(" ", 1)[1]).resolve()
        elif line.startswith("branch ") and current_wt is not None:
            if line.split(" ", 1)[1] == target_ref:
                return current_wt
        elif not line.strip():
            current_wt = None
    return None


def _derive_worktree_slug(branch: str, slug_override: str | None = None) -> tuple[str | None, str | None]:
    """Validate `branch` and derive a safe directory slug under `.worktrees/`."""
    cleaned_branch = branch.strip()
    if not cleaned_branch:
        return None, "Branch name cannot be empty."
    if any(ch.isspace() for ch in cleaned_branch):
        return None, f"Branch name '{cleaned_branch}' must not contain whitespace."
    if cleaned_branch in {"main", "master"}:
        return None, f"Refusing to create a worktree for protected branch '{cleaned_branch}'."
    if ".." in cleaned_branch or "-wt-" in cleaned_branch:
        return None, f"Branch name '{cleaned_branch}' must not contain '..' or '-wt-'."
    if cleaned_branch.startswith("/") or cleaned_branch.endswith("/"):
        return None, f"Branch name '{cleaned_branch}' must not start or end with '/'."

    if slug_override is not None:
        slug = slug_override.strip()
    else:
        slug = cleaned_branch.split("/", 1)[1] if "/" in cleaned_branch else cleaned_branch
        slug = slug.replace("/", "-")
    if not slug or slug in {".", ".."} or not WORKTREE_SLUG_RE.match(slug):
        return None, f"Derived worktree slug '{slug}' is invalid (use [A-Za-z0-9._-])."
    return slug, None


def pull_base_branch(repo: Path, base: str = "main", remote: str = "origin") -> tuple[str | None, list[str]]:
    """Fetch `remote/base` and fast-forward local `base` without disturbing unrelated checkouts."""
    common_root = _git_common_repo_root(repo)
    fetch_proc = _git(common_root, "fetch", remote, base, check=False)
    if fetch_proc.returncode != 0:
        detail = (fetch_proc.stderr or fetch_proc.stdout).strip()
        return None, [f"Failed to fetch '{remote}/{base}': {detail}"]

    target_sha = _git(common_root, "rev-parse", "FETCH_HEAD").stdout.strip()
    local_ref = f"refs/heads/{base}"
    verify_proc = _git(common_root, "rev-parse", "--verify", local_ref, check=False)
    if verify_proc.returncode != 0:
        _git(common_root, "branch", base, target_sha)
        return target_sha, []

    current_sha = verify_proc.stdout.strip()
    if current_sha == target_sha:
        return target_sha, []

    is_anc = _git(common_root, "merge-base", "--is-ancestor", current_sha, target_sha, check=False).returncode == 0
    if not is_anc:
        return None, [
            f"Local '{base}' ({current_sha[:7]}) cannot fast-forward to '{remote}/{base}' "
            f"({target_sha[:7]}). Resolve divergence on '{base}' first."
        ]

    base_wt = _find_worktree_for_branch(common_root, base)
    if base_wt is not None:
        ff_proc = _git(base_wt, "merge", "--ff-only", target_sha, check=False)
        if ff_proc.returncode != 0:
            detail = (ff_proc.stderr or ff_proc.stdout).strip()
            return None, [f"Could not fast-forward checked-out '{base}' in '{base_wt}': {detail}"]
    else:
        _git(common_root, "branch", "-f", base, target_sha)
    return target_sha, []


def worktree_create(
    repo: Path,
    branch: str,
    slug: str | None = None,
    base: str = "main",
    remote: str = "origin",
    pull: bool = True,
    worktree_root: Path | None = None,
) -> tuple[dict[str, Any] | None, list[str]]:
    """Pull latest `base` (optional) and create an external worktree `<root>/<repo>/<slug>`."""
    resolved_slug, slug_err = _derive_worktree_slug(branch, slug_override=slug)
    if slug_err or resolved_slug is None:
        return None, [slug_err or "Invalid branch or worktree slug."]

    cleaned_branch = branch.strip()
    common_root = _git_common_repo_root(repo)
    repo_name, repo_err = _validate_repo_name(common_root)
    if repo_err or repo_name is None:
        return None, [repo_err or "Invalid repository name."]

    if pull:
        base_sha, pull_errors = pull_base_branch(common_root, base=base, remote=remote)
        if pull_errors or base_sha is None:
            return None, pull_errors
    else:
        verify_base = _git(common_root, "rev-parse", "--verify", f"refs/heads/{base}", check=False)
        if verify_base.returncode != 0:
            return None, [f"Base branch '{base}' does not exist locally."]
        base_sha = verify_base.stdout.strip()

    resolved_root = _resolve_worktree_root(worktree_root)
    wt_path = resolved_root / repo_name / resolved_slug
    if wt_path.exists():
        return None, [f"Worktree path already exists: {wt_path}"]
    if _git(common_root, "rev-parse", "--verify", f"refs/heads/{cleaned_branch}", check=False).returncode == 0:
        return None, [f"Branch '{cleaned_branch}' already exists."]

    wt_path.parent.mkdir(parents=True, exist_ok=True)
    add_proc = _git(common_root, "worktree", "add", str(wt_path), "-b", cleaned_branch, base, check=False)
    if add_proc.returncode != 0:
        detail = (add_proc.stderr or add_proc.stdout).strip()
        return None, [f"Failed to create worktree '{wt_path}': {detail}"]

    return {
        "repo_root": str(common_root),
        "worktree_path": str(wt_path),
        "branch": cleaned_branch,
        "base": base,
        "base_sha": base_sha,
        "outside_repo": not _is_subpath(wt_path, common_root),
    }, []


def worktree_sync_main(
    repo: Path,
    base: str = "main",
    remote: str = "origin",
    pull: bool = True,
) -> tuple[dict[str, Any] | None, list[str]]:
    """Pull latest `base`, report incoming changes, and rebase the clean worktree onto `base`."""
    clean_errors = worktree_verify_clean(repo)
    if clean_errors:
        return None, clean_errors

    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    pre_head_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

    if pull:
        new_base_sha, pull_errors = pull_base_branch(repo, base=base, remote=remote)
        if pull_errors or new_base_sha is None:
            return None, pull_errors
    else:
        verify_base = _git(repo, "rev-parse", "--verify", f"refs/heads/{base}", check=False)
        if verify_base.returncode != 0:
            return None, [f"Base branch '{base}' does not exist locally."]
        new_base_sha = verify_base.stdout.strip()

    old_base_sha = _git(repo, "merge-base", "HEAD", base).stdout.strip()
    ahead_commits = _git(repo, "rev-list", f"{old_base_sha}..HEAD").stdout.splitlines()
    incoming_raw = _git(
        repo, "log", "--reverse", "--format=%H\t%s", f"{old_base_sha}..{new_base_sha}"
    ).stdout.splitlines()
    incoming_commits = []
    for line in incoming_raw:
        if not line.strip():
            continue
        sha, subject = line.split("\t", 1) if "\t" in line else (line, "")
        incoming_commits.append({"sha": sha, "subject": subject})

    worktree_files = sorted(
        f for f in _git(repo, "diff", "--name-only", f"{old_base_sha}..HEAD").stdout.splitlines() if f
    )
    incoming_files = sorted(
        f for f in _git(repo, "diff", "--name-only", f"{old_base_sha}..{new_base_sha}").stdout.splitlines() if f
    )
    overlapping_files = sorted(set(worktree_files) & set(incoming_files))

    summary: dict[str, Any] = {
        "branch": branch,
        "base": base,
        "old_base_sha": old_base_sha,
        "new_base_sha": new_base_sha,
        "head_sha": pre_head_sha,
        "ahead_count": len(ahead_commits),
        "updated": bool(incoming_commits),
        "rebased": False,
        "conflict": False,
        "conflict_files": [],
        "incoming_commits": incoming_commits,
        "incoming_files": incoming_files,
        "worktree_files": worktree_files,
        "overlapping_files": overlapping_files,
    }
    if not incoming_commits:
        return summary, []

    rebase_proc = _git(repo, "rebase", base, check=False)
    if rebase_proc.returncode == 0:
        summary["rebased"] = True
        summary["head_sha"] = _git(repo, "rev-parse", "HEAD").stdout.strip()
        return summary, []

    conflict_files = sorted(
        f for f in _git(repo, "diff", "--name-only", "--diff-filter=U", check=False).stdout.splitlines() if f
    )
    _git(repo, "rebase", "--abort", check=False)
    summary["conflict"] = True
    summary["conflict_files"] = conflict_files
    conflict_label = ", ".join(conflict_files) if conflict_files else "see git output"
    return summary, [
        f"Rebase onto '{base}' conflicted and was aborted to keep worktree clean "
        f"(conflicts: {conflict_label}). Inspect {old_base_sha[:7]}..{new_base_sha[:7]} before aligning."
    ]


def worktree_spawn(repo: Path, unit_ids: list[str], worktree_root: Path | None = None) -> dict[str, Any]:
    """Spawn temporary parallel git worktrees under `<root>/<repo>/<parent_slug>-wt-<unit-id>`."""
    errors = check_branch_guard(repo, require_clean=True)
    if errors:
        raise RuntimeError("; ".join(errors))
    common_root = _git_common_repo_root(repo)
    repo_name, repo_err = _validate_repo_name(common_root)
    if repo_err or repo_name is None:
        raise RuntimeError(repo_err or "Invalid repository name.")
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    parent_slug, slug_err = _derive_worktree_slug(branch)
    if slug_err or parent_slug is None:
        raise RuntimeError(slug_err or f"Invalid branch for parallel worktree: '{branch}'.")
    resolved_root = _resolve_worktree_root(worktree_root)
    fork_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    created = []
    for unit_id in unit_ids:
        if ".." in unit_id or not WORKTREE_SLUG_RE.match(unit_id):
            raise RuntimeError(f"Invalid unit id '{unit_id}' (use [A-Za-z0-9._-] without '..').")
        wt_path = resolved_root / repo_name / f"{parent_slug}-wt-{unit_id}"
        wt_branch = f"{branch}-wt-{unit_id}"
        wt_path.parent.mkdir(parents=True, exist_ok=True)
        _git(repo, "worktree", "add", str(wt_path), "-b", wt_branch, fork_sha)
        created.append({"unit_id": unit_id, "worktree_path": str(wt_path), "branch": wt_branch})
    return {"branch": branch, "fork_sha": fork_sha, "worktrees": created}


def worktree_integrate(repo: Path, fork_sha: str, unit_ids: list[str]) -> list[str]:
    """Cherry-pick commits from temporary worktree branches onto the active feature branch."""
    errors = check_branch_guard(repo, require_clean=True)
    if errors:
        raise RuntimeError("; ".join(errors))
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    picked: list[str] = []
    for unit_id in unit_ids:
        wt_branch = f"{branch}-wt-{unit_id}"
        commits = _git(repo, "rev-list", "--reverse", f"{fork_sha}..{wt_branch}").stdout.splitlines()
        if commits:
            _git(repo, "cherry-pick", *commits)
            picked.extend(commits)
    return picked


def worktree_cleanup(
    repo: Path,
    unit_ids: list[str],
    force: bool = False,
    worktree_root: Path | None = None,
) -> None:
    """Remove temporary parallel worktrees and their `<branch>-wt-<unit-id>` branches."""
    common_root = _git_common_repo_root(repo)
    repo_name, _repo_err = _validate_repo_name(common_root)
    resolved_root = _resolve_worktree_root(worktree_root)
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    parent_slug, _slug_err = _derive_worktree_slug(branch)
    for unit_id in unit_ids:
        wt_branch = f"{branch}-wt-{unit_id}"
        found_path = _find_worktree_for_branch(repo, wt_branch)
        candidates: list[Path] = []
        if found_path is not None:
            candidates.append(found_path)
        if repo_name is not None and parent_slug is not None:
            candidates.append(resolved_root / repo_name / f"{parent_slug}-wt-{unit_id}")
        candidates.append(repo / ".worktrees" / unit_id)
        for wt_path in candidates:
            if wt_path.exists():
                cmd = ["worktree", "remove"] + (["--force"] if force else []) + [str(wt_path)]
                _git(repo, *cmd)
                break
        if _git(repo, "rev-parse", "--verify", wt_branch, check=False).returncode == 0:
            _git(repo, "branch", "-D", wt_branch)
    _git(repo, "worktree", "prune")
    wt_root = repo / ".worktrees"
    if wt_root.exists() and not any(wt_root.iterdir()):
        wt_root.rmdir()
    if repo_name is not None:
        ext_repo_dir = resolved_root / repo_name
        if ext_repo_dir.exists() and not any(ext_repo_dir.iterdir()):
            ext_repo_dir.rmdir()


def _parse_github_origin_slug(repo: Path) -> tuple[str | None, str | None]:
    """Return `(owner/repo, None)` from `origin` remote URL or `(None, error)`."""
    proc = _git(repo, "remote", "get-url", "origin", check=False)
    if proc.returncode != 0:
        return None, f"Could not read git remote 'origin' in '{repo}'."
    url = proc.stdout.strip()
    patterns = (
        r"^git@github\.com:([^/\s]+)/([^/\s]+?)(?:\.git)?/?$",
        r"^ssh://git@github\.com/([^/\s]+)/([^/\s]+?)(?:\.git)?/?$",
        r"^https://github\.com/([^/\s]+)/([^/\s]+?)(?:\.git)?/?$",
    )
    for pattern in patterns:
        match = re.match(pattern, url)
        if match:
            return f"{match.group(1)}/{match.group(2)}", None
    return None, f"Remote 'origin' ({url}) is not a supported GitHub URL."


def _normalize_repo_relpath(raw_path: str, repo: Path) -> tuple[str | None, str | None]:
    """Normalize a local or repo-relative path to a POSIX repo-relative path without traversal."""
    cleaned = raw_path.strip()
    if not cleaned:
        return None, "Image path cannot be empty."
    candidate = Path(cleaned)
    if candidate.is_absolute():
        try:
            rel = candidate.resolve().relative_to(repo.resolve()).as_posix()
        except ValueError:
            return None, f"Path '{raw_path}' is outside repository '{repo}'."
    else:
        rel_posix = cleaned.replace("\\", "/")
        parts = [part for part in rel_posix.split("/") if part and part != "."]
        if any(part == ".." for part in parts):
            return None, f"Path '{raw_path}' must not traverse outside the repository."
        rel = "/".join(parts)
    if not rel:
        return None, f"Path '{raw_path}' does not point to a file."
    return rel, None


def _file_exists_at_head(repo: Path, relpath: str) -> bool:
    return _git(repo, "cat-file", "-e", f"HEAD:{relpath}", check=False).returncode == 0


def build_pr_image_url(path: str, repo: Path = Path(".")) -> tuple[str | None, list[str]]:
    """Build a GitHub raw blob URL pinned to HEAD for a committed image file."""
    slug, slug_err = _parse_github_origin_slug(repo)
    if slug_err or slug is None:
        return None, [slug_err or "Could not resolve GitHub origin."]
    relpath, path_err = _normalize_repo_relpath(path, repo)
    if path_err or relpath is None:
        return None, [path_err or "Invalid image path."]
    sha_proc = _git(repo, "rev-parse", "HEAD", check=False)
    if sha_proc.returncode != 0:
        return None, [f"Could not resolve HEAD commit in '{repo}'."]
    head_sha = sha_proc.stdout.strip()
    if not _file_exists_at_head(repo, relpath):
        return None, [
            f"Image '{relpath}' is not committed at HEAD ({head_sha[:7]}). Commit it first."
        ]
    return f"https://github.com/{slug}/blob/{head_sha}/{relpath}?raw=true", []


def _strip_fenced_code_blocks(markdown_text: str) -> str:
    """Remove triple-backtick and triple-tilde fenced code blocks before scanning prose."""
    return re.sub(
        r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$",
        "",
        markdown_text,
    )


def validate_pr_body_text(text: str, repo: Path = Path(".")) -> list[str]:
    """Validate markdown image embeds in a PR body resolve via GitHub HTTPS URLs at HEAD."""
    errors: list[str] = []
    stripped = _strip_fenced_code_blocks(text)
    image_re = re.compile(r'!\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s")]+))(?:\s+"[^"]*")?\s*\)')
    matches = list(image_re.finditer(stripped))
    if not matches:
        return []

    slug, _ = _parse_github_origin_slug(repo)
    blob_re = re.compile(
        r"^https://github\.com/([^/]+/[^/]+)/blob/([^/]+)/([^?#]+)(?:\?([^#]*))?(?:#.*)?$"
    )
    raw_re = re.compile(
        r"^https://raw\.githubusercontent\.com/([^/]+/[^/]+)/([^/]+)/([^?#]+)(?:\?[^#]*)?(?:#.*)?$"
    )
    for match in matches:
        target = (match.group(1) or match.group(2) or "").strip()
        if not target.startswith("https://"):
            relpath, path_err = _normalize_repo_relpath(target, repo)
            hint = f"yoke-ctl pr-image-url {relpath}" if (not path_err and relpath) else "yoke-ctl pr-image-url <path>"
            if not path_err and relpath and _file_exists_at_head(repo, relpath):
                url, url_errs = build_pr_image_url(relpath, repo)
                if url and not url_errs:
                    hint = f"{hint} -> {url}"
            errors.append(
                f"Relative or non-HTTPS PR image embed '{target}' will break on GitHub; use {hint}."
            )
            continue

        blob_match = blob_re.match(target)
        if blob_match:
            url_slug, _ref, relpath, query = blob_match.groups()
            query_params = [param for param in (query or "").split("&") if param]
            if "raw=true" not in query_params:
                errors.append(
                    f"GitHub blob image URL '{target}' is missing '?raw=true' and will not render inline."
                )
            if slug and url_slug.lower() == slug.lower() and not _file_exists_at_head(repo, relpath):
                errors.append(
                    f"PR image URL '{target}' references '{relpath}', which does not exist at HEAD."
                )
            continue

        raw_match = raw_re.match(target)
        if raw_match:
            url_slug, _ref, relpath = raw_match.groups()
            if slug and url_slug.lower() == slug.lower() and not _file_exists_at_head(repo, relpath):
                errors.append(
                    f"PR image URL '{target}' references '{relpath}', which does not exist at HEAD."
                )
    return errors


def worktree_verify_clean(repo: Path) -> list[str]:
    """Verify no temporary `-wt-` worktrees remain for the active branch and the working tree is clean."""
    errors = check_branch_guard(repo, require_clean=True)
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    temp_prefix = f"branch refs/heads/{branch}-wt-"
    wt_list = _git(repo, "worktree", "list", "--porcelain").stdout
    for line in wt_list.splitlines():
        if line.startswith(temp_prefix):
            errors.append(f"Leftover temporary worktree branch: {line.split(' ', 1)[1]}")
    return errors


def compute_repo_budget(repo_root: Path) -> dict[str, Any]:
    """Compute byte sizes, estimated tokens, and budget headroom for rules/ and skills/."""
    rules_dir = repo_root / "rules"
    rule_entries: list[dict[str, Any]] = []
    global_bytes = 0
    rules_bytes = 0
    if rules_dir.exists():
        for path in sorted(rules_dir.glob("*.md")):
            size = len(_safe_read_text(path).encode("utf-8"))
            rules_bytes += size
            if path.name == "global.md":
                global_bytes = size
            rule_entries.append(
                {
                    "path": path.relative_to(repo_root).as_posix(),
                    "trigger": "always_on" if path.name == "global.md" else "glob",
                    "bytes": size,
                    "est_tokens": size // 4,
                }
            )

    skills_dir = repo_root / "skills"
    skill_entries: list[dict[str, Any]] = []
    total_skills_bytes = 0
    if skills_dir.exists():
        for md_path in sorted(skills_dir.rglob("*.md")):
            size = len(_safe_read_text(md_path).encode("utf-8"))
            total_skills_bytes += size
            if md_path.name == "SKILL.md":
                skill_entries.append(
                    {
                        "path": md_path.relative_to(repo_root).as_posix(),
                        "bytes": size,
                        "est_tokens": size // 4,
                        "budget_bytes": BUDGET_MAX_SINGLE_SKILL_BYTES,
                        "headroom_bytes": BUDGET_MAX_SINGLE_SKILL_BYTES - size,
                    }
                )

    return {
        "always_on": {
            "path": "rules/global.md",
            "bytes": global_bytes,
            "est_tokens": global_bytes // 4,
        },
        "rules": {
            "bytes": rules_bytes,
            "est_tokens": rules_bytes // 4,
            "budget_bytes": BUDGET_MAX_RULES_BYTES,
            "headroom_bytes": BUDGET_MAX_RULES_BYTES - rules_bytes,
            "files": rule_entries,
        },
        "skills": {
            "bytes": total_skills_bytes,
            "est_tokens": total_skills_bytes // 4,
            "budget_bytes": BUDGET_MAX_TOTAL_SKILLS_BYTES,
            "headroom_bytes": BUDGET_MAX_TOTAL_SKILLS_BYTES - total_skills_bytes,
            "skill_files": skill_entries,
        },
    }


def format_budget_report(budget: dict[str, Any]) -> str:
    """Format a deterministic budget report from `compute_repo_budget` output."""
    always_on = budget["always_on"]
    rules = budget["rules"]
    skills = budget["skills"]
    lines = [
        "Budget report (est. tokens = bytes // 4):",
        f"always_on ({always_on['path']}): {always_on['bytes']}B (~{always_on['est_tokens']} tok)",
        (
            f"rules/ total: {rules['bytes']}B / {rules['budget_bytes']}B "
            f"(~{rules['est_tokens']} tok, headroom {rules['headroom_bytes']}B)"
        ),
    ]
    for entry in rules["files"]:
        lines.append(
            f"  - {entry['path']} [{entry['trigger']}]: {entry['bytes']}B (~{entry['est_tokens']} tok)"
        )
    lines.append(
        f"skills/ total: {skills['bytes']}B / {skills['budget_bytes']}B "
        f"(~{skills['est_tokens']} tok, headroom {skills['headroom_bytes']}B)"
    )
    lines.append(f"SKILL.md files (cap {BUDGET_MAX_SINGLE_SKILL_BYTES}B each):")
    for entry in skills["skill_files"]:
        lines.append(
            f"  - {entry['path']}: {entry['bytes']}B "
            f"(~{entry['est_tokens']} tok, headroom {entry['headroom_bytes']}B)"
        )
    return "\n".join(lines)


def audit_yoke_repo(repo_root: Path) -> list[str]:
    """Validate rules sync, skill frontmatter, links, setup script targets, and byte budgets."""
    errors: list[str] = []
    errors.extend(sync_rules(repo_root, check_only=True))

    budget = compute_repo_budget(repo_root)
    rules_bytes = budget["rules"]["bytes"]
    if rules_bytes > BUDGET_MAX_RULES_BYTES:
        errors.append(f"rules/ size {rules_bytes}B exceeds budget {BUDGET_MAX_RULES_BYTES}B.")

    skills_dir = repo_root / "skills"
    skill_sizes = {entry["path"]: entry["bytes"] for entry in budget["skills"]["skill_files"]}
    if skills_dir.exists():
        for md_path in sorted(skills_dir.rglob("*.md")):
            if md_path.name == "SKILL.md":
                rel = md_path.relative_to(repo_root).as_posix()
                text = _safe_read_text(md_path)
                meta, _ = _split_frontmatter(text)
                if not meta.get("name") or not meta.get("description"):
                    errors.append(f"{rel}: missing name or description frontmatter.")
                size = skill_sizes[rel]
                if size > BUDGET_MAX_SINGLE_SKILL_BYTES:
                    errors.append(
                        f"{rel}: size {size}B exceeds budget {BUDGET_MAX_SINGLE_SKILL_BYTES}B."
                    )

    total_skills_bytes = budget["skills"]["bytes"]
    if total_skills_bytes > BUDGET_MAX_TOTAL_SKILLS_BYTES:
        errors.append(
            f"skills/ total size {total_skills_bytes}B exceeds budget {BUDGET_MAX_TOTAL_SKILLS_BYTES}B."
        )

    # Verify relative markdown links resolve across rules/, instructions/, and skills/.
    for folder in ("rules", "instructions", "skills"):
        for md_path in sorted((repo_root / folder).rglob("*.md")):
            text = _safe_read_text(md_path)
            for match in MARKDOWN_LINK_RE.finditer(text):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "file://")):
                    continue
                resolved = (md_path.parent / target).resolve()
                if not resolved.exists():
                    errors.append(
                        f"{md_path.relative_to(repo_root)}: broken relative link '{target}'."
                    )

    # Verify setup script symlink targets exist.
    for script_name in ("setup-copilot.sh", "setup-copilot.ps1", "setup-antigravity.sh", "setup-antigravity.ps1"):
        script_path = repo_root / "scripts" / script_name
        if not script_path.exists():
            errors.append(f"Missing setup script: scripts/{script_name}")
            continue
        script_text = _safe_read_text(script_path)
        if script_name.startswith("setup-copilot") and "instructions/copilot.instructions.md" not in script_text and r"instructions\copilot.instructions.md" not in script_text:
            errors.append(f"scripts/{script_name}: must symlink instructions/copilot.instructions.md.")
        if script_name.endswith(".ps1") and script_text.count("Split-Path -Parent") > 1:
            errors.append(f"scripts/{script_name}: double Split-Path -Parent points above repo root.")

    return errors


def resolve_tla2tools_jar(override: Path | None = None) -> Path | None:
    """Resolve `tla2tools.jar` from override, `TLA2TOOLS_JAR`, or standard user paths."""
    candidates: list[Path] = []
    if override is not None:
        candidates.append(override)
    env_jar = os.environ.get("TLA2TOOLS_JAR")
    if env_jar:
        candidates.append(Path(env_jar).expanduser())
    candidates.extend(TLA2TOOLS_CANDIDATES)
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def resolve_executable(name: str, extra_dirs: tuple[Path, ...] = ()) -> str | None:
    """Resolve an executable from `PATH` or fallback directories."""
    found = shutil.which(name)
    if found:
        return found
    for directory in extra_dirs:
        candidate = directory / name
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def _parse_tlc_stats(output: str) -> dict[str, int | None]:
    states_generated: int | None = None
    distinct_states: int | None = None
    depth: int | None = None
    for match in TLC_STATS_RE.finditer(output):
        states_generated = int(match.group(1).replace(",", ""))
        distinct_states = int(match.group(2).replace(",", ""))
    depth_match = TLC_DEPTH_RE.search(output) or TLC_FINAL_DEPTH_RE.search(output)
    if depth_match:
        depth = int(depth_match.group(1).replace(",", ""))
    return {
        "states_generated": states_generated,
        "distinct_states": distinct_states,
        "depth": depth,
    }


def _tlc_supports_no_generate_spec_te(java_bin: str, jar_path: Path) -> bool:
    try:
        proc = subprocess.run(
            [java_bin, "-cp", str(jar_path), "tlc2.TLC", "-h"],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError:
        return False
    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
    return "-noGenerateSpecTE" in combined


def _cleanup_generated_ttrace(spec_dir: Path, stem: str, before: set[Path]) -> None:
    for candidate in spec_dir.glob(f"{stem}_TTrace_*"):
        if candidate not in before and candidate.is_file():
            try:
                candidate.unlink()
            except OSError:
                pass


def verify_tla_diagram_pair(
    spec_path: Path,
    mermaid_js_path: Path | None = None,
) -> tuple[list[str], dict[str, Any]]:
    """Verify `<Stem>.tla` has an equally named `.mmd`/`.mermaid` source and byte-identical `.png`/`.jpg` render."""
    stem = spec_path.stem
    spec_dir = spec_path.parent
    info: dict[str, Any] = {
        "mmd": None,
        "image": None,
        "in_sync": False,
    }
    mmd_candidates = [
        spec_dir / f"{stem}{ext}"
        for ext in (".mmd", ".mermaid")
        if (spec_dir / f"{stem}{ext}").is_file()
    ]
    img_candidates = [
        spec_dir / f"{stem}{ext}"
        for ext in (".png", ".jpg", ".jpeg")
        if (spec_dir / f"{stem}{ext}").is_file()
    ]

    errors: list[str] = []
    if not mmd_candidates:
        errors.append(f"Missing statechart source for {spec_path.name}: expected {stem}.mmd.")
    elif len(mmd_candidates) > 1:
        names = ", ".join(candidate.name for candidate in mmd_candidates)
        errors.append(f"Ambiguous statechart sources for {spec_path.name}: keep only one of {names}.")
    else:
        info["mmd"] = str(mmd_candidates[0])

    if not img_candidates:
        errors.append(
            f"Missing rendered statechart for {spec_path.name}: expected {stem}.png (or .jpg/.jpeg); "
            f"run yoke-ctl render-diagram {stem}.mmd --out {stem}.png."
        )
    elif len(img_candidates) > 1:
        names = ", ".join(candidate.name for candidate in img_candidates)
        errors.append(f"Ambiguous rendered statecharts for {spec_path.name}: keep only one of {names}.")
    else:
        info["image"] = str(img_candidates[0])

    if errors:
        return errors, info

    diag_errors, diag_summary = render_diagram(
        mmd_candidates[0],
        out_path=img_candidates[0],
        check_only=True,
        mermaid_js_path=mermaid_js_path,
    )
    info["in_sync"] = bool(diag_summary.get("in_sync"))
    info["sha256"] = diag_summary.get("sha256")
    return diag_errors, info


def check_tla(
    spec_path: Path,
    cfg_path: Path | None = None,
    jar_path: Path | None = None,
    workers: str = "auto",
    verify_diagram: bool = True,
    mermaid_js_path: Path | None = None,
) -> tuple[list[str], dict[str, Any]]:
    """Run TLC model checker on `<spec.tla>` with `-metadir` in a temp dir and verify paired diagram."""
    resolved_spec = spec_path.expanduser().resolve()
    summary: dict[str, Any] = {
        "spec": resolved_spec.name,
        "passed": False,
        "states_generated": None,
        "distinct_states": None,
        "depth": None,
        "diagram": None,
    }
    if not resolved_spec.is_file() or resolved_spec.suffix != ".tla":
        return [f"TLA+ spec not found or not a .tla file: {spec_path}"], summary

    resolved_cfg: Path | None = None
    if cfg_path is not None:
        candidate_cfg = cfg_path.expanduser().resolve()
        if not candidate_cfg.is_file():
            return [f"TLA+ config file not found: {cfg_path}"], summary
        resolved_cfg = candidate_cfg
    else:
        sibling_cfg = resolved_spec.with_suffix(".cfg")
        if sibling_cfg.is_file():
            resolved_cfg = sibling_cfg

    java_bin = resolve_executable("java")
    if java_bin is None:
        return [
            "Java runtime not found on PATH. Install OpenJDK (e.g., java-21-openjdk) "
            "and re-run scripts/install-formal-tools.sh.",
        ], summary

    resolved_jar = resolve_tla2tools_jar(jar_path)
    if resolved_jar is None:
        return [
            "tla2tools.jar not found. Set TLA2TOOLS_JAR or install to "
            "~/.local/share/tla/tla2tools.jar (run yoke's scripts/install-formal-tools.sh).",
        ], summary

    before_traces = set(resolved_spec.parent.glob(f"{resolved_spec.stem}_TTrace_*"))
    with tempfile.TemporaryDirectory(prefix="yoke-tlc-") as tmp_dir:
        cmd = [
            java_bin,
            "-XX:+UseParallelGC",
            "-cp",
            str(resolved_jar),
            "tlc2.TLC",
            "-metadir",
            tmp_dir,
            "-cleanup",
            "-workers",
            str(workers),
        ]
        if _tlc_supports_no_generate_spec_te(java_bin, resolved_jar):
            cmd.append("-noGenerateSpecTE")
        if resolved_cfg is not None:
            cmd.extend(["-config", str(resolved_cfg)])
        cmd.append(str(resolved_spec))
        proc = subprocess.run(
            cmd,
            cwd=str(resolved_spec.parent),
            text=True,
            capture_output=True,
            check=False,
        )
    _cleanup_generated_ttrace(resolved_spec.parent, resolved_spec.stem, before_traces)

    output = "\n".join(part for part in (proc.stdout, proc.stderr) if part).strip()
    stats = _parse_tlc_stats(output)
    summary.update(stats)
    if proc.returncode != 0 or "No error has been found" not in output:
        excerpt_lines = output.splitlines()
        if len(excerpt_lines) > MAX_TLC_FAILURE_LINES:
            excerpt_lines = excerpt_lines[-MAX_TLC_FAILURE_LINES:]
        excerpt = "\n".join(excerpt_lines) if excerpt_lines else f"TLC exited with code {proc.returncode}."
        return [f"TLC failed for {resolved_spec.name} (exit {proc.returncode}):\n{excerpt}"], summary

    if verify_diagram:
        diag_errors, diag_info = verify_tla_diagram_pair(resolved_spec, mermaid_js_path=mermaid_js_path)
        summary["diagram"] = diag_info
        if diag_errors:
            return diag_errors, summary

    summary["passed"] = True
    return [], summary


def strip_lean_comments_and_strings(text: str) -> str:
    """Strip Lean 4 line/nested-block comments and string literals while keeping newlines."""
    out: list[str] = []
    i = 0
    length = len(text)
    block_depth = 0
    in_line_comment = False
    in_string = False

    while i < length:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < length else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append("\n")
            else:
                out.append(" ")
            i += 1
        elif block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                out.extend((" ", " "))
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                out.extend((" ", " "))
                i += 2
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
        elif in_string:
            if ch == "\\" and i + 1 < length:
                out.extend((" ", "\n" if nxt == "\n" else " "))
                i += 2
            elif ch == '"':
                in_string = False
                out.append(" ")
                i += 1
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
        else:
            if ch == "-" and nxt == "-":
                in_line_comment = True
                out.extend((" ", " "))
                i += 2
            elif ch == "/" and nxt == "-":
                block_depth = 1
                out.extend((" ", " "))
                i += 2
            elif ch == '"':
                in_string = True
                out.append(" ")
                i += 1
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def _iter_lean_files(lean_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in lean_dir.rglob("*.lean")
        if ".lake" not in path.relative_to(lean_dir).parts
    )


def scan_lean_forbidden(lean_dir: Path) -> list[str]:
    """Fail if any non-`.lake` Lean file contains non-comment/non-string `sorry` or `axiom`."""
    errors: list[str] = []
    for lean_file in _iter_lean_files(lean_dir):
        if is_sensitive_filename(lean_file):
            continue
        cleaned = strip_lean_comments_and_strings(_safe_read_text(lean_file))
        rel = lean_file.relative_to(lean_dir)
        for line_no, line in enumerate(cleaned.splitlines(), start=1):
            for match in LEAN_FORBIDDEN_RE.finditer(line):
                errors.append(f"{rel}:{line_no}: forbidden Lean keyword '{match.group(1)}'")
    return errors


def check_lean(lean_dir: Path) -> tuple[list[str], dict[str, Any]]:
    """Verify Lean 4 project builds with `lake build` and contains zero `sorry` or `axiom`."""
    resolved_dir = lean_dir.expanduser().resolve()
    summary: dict[str, Any] = {
        "dir": resolved_dir.name,
        "files": 0,
        "passed": False,
    }
    if not resolved_dir.is_dir():
        return [f"Lean directory not found: {lean_dir}"], summary
    has_lakefile = (resolved_dir / "lakefile.toml").is_file() or (resolved_dir / "lakefile.lean").is_file()
    if not has_lakefile:
        return [f"No lakefile.toml or lakefile.lean found in: {lean_dir}"], summary

    lean_files = _iter_lean_files(resolved_dir)
    summary["files"] = len(lean_files)
    errors = scan_lean_forbidden(resolved_dir)
    if errors:
        return errors, summary

    lake_bin = resolve_executable("lake", (ELAN_BIN_DIR,))
    if lake_bin is None:
        return [
            "Lean 4 (`lake`) not found. Install elan via "
            "https://elan.lean-lang.org/elan-init.sh or run yoke's scripts/install-formal-tools.sh.",
        ], summary

    env = os.environ.copy()
    if ELAN_BIN_DIR.is_dir():
        current_path = env.get("PATH", "")
        if str(ELAN_BIN_DIR) not in current_path.split(os.pathsep):
            env["PATH"] = f"{ELAN_BIN_DIR}{os.pathsep}{current_path}" if current_path else str(ELAN_BIN_DIR)

    proc = subprocess.run(
        [lake_bin, "build"],
        cwd=str(resolved_dir),
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        output = "\n".join(part for part in (proc.stdout, proc.stderr) if part).strip()
        excerpt_lines = output.splitlines()[-MAX_TLC_FAILURE_LINES:]
        excerpt = "\n".join(excerpt_lines) if excerpt_lines else f"lake build exited with code {proc.returncode}."
        return [f"lake build failed in {resolved_dir.name} (exit {proc.returncode}):\n{excerpt}"], summary

    summary["passed"] = True
    return [], summary


def resolve_mermaid_js(override: Path | None = None) -> Path | None:
    """Resolve `mermaid.min.js` from override, `MERMAID_JS`, or standard user paths."""
    candidates: list[Path] = []
    if override is not None:
        candidates.append(override.expanduser())
    env_js = os.environ.get("MERMAID_JS")
    if env_js:
        candidates.append(Path(env_js).expanduser())
    candidates.extend(MERMAID_JS_CANDIDATES)
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def resolve_chromium() -> str | None:
    """Resolve a Chromium-compatible browser from `YOKE_CHROMIUM_BIN` or `PATH`."""
    env_bin = os.environ.get("YOKE_CHROMIUM_BIN")
    if env_bin:
        candidate = Path(env_bin).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
        return resolve_executable(env_bin)
    for name in CHROMIUM_CANDIDATES:
        found = resolve_executable(name)
        if found:
            return found
    return None


def extract_mermaid_source(input_path: Path, block_index: int = 0) -> tuple[str | None, list[str]]:
    """Extract Mermaid diagram source from a `.mmd`/`.mermaid` file or a fenced block in Markdown."""
    if not input_path.is_file():
        return None, [f"Diagram input file not found: {input_path}"]
    text = _safe_read_text(input_path)
    if input_path.suffix.lower() in {".md", ".markdown"}:
        blocks = [match.group(1).strip() for match in MERMAID_FENCE_RE.finditer(text)]
        if not blocks:
            return None, [f"No ```mermaid code block found in {input_path}"]
        if block_index < 0 or block_index >= len(blocks):
            return None, [
                f"Mermaid block index {block_index} out of range for {input_path} (found {len(blocks)} block(s))."
            ]
        return blocks[block_index], []
    stripped = text.strip()
    if not stripped:
        return None, [f"Diagram input file is empty: {input_path}"]
    return stripped, []


def _mermaid_init_config(theme: str) -> dict[str, Any]:
    config: dict[str, Any] = {
        "startOnLoad": False,
        "securityLevel": "loose",
        "deterministicIds": True,
        "deterministicIDSeed": "yoke",
        "fontFamily": '"DejaVu Sans", "Liberation Sans", Arial, sans-serif',
        "flowchart": {
            "htmlLabels": True,
            "useMaxWidth": False,
            "curve": "basis",
            "nodeSpacing": 48,
            "rankSpacing": 56,
            "padding": 14,
        },
        "state": {
            "useMaxWidth": False,
            "dividerMargin": 10,
            "padding": 12,
        },
    }
    if theme == "yoke":
        config["theme"] = "base"
        config["themeVariables"] = {
            "darkMode": True,
            "background": "#0d1117",
            "primaryColor": "#1d4ed8",
            "primaryTextColor": "#f8fafc",
            "primaryBorderColor": "#60a5fa",
            "secondaryColor": "#6d28d9",
            "secondaryTextColor": "#f8fafc",
            "secondaryBorderColor": "#a78bfa",
            "tertiaryColor": "#0f766e",
            "tertiaryTextColor": "#f8fafc",
            "tertiaryBorderColor": "#2dd4bf",
            "lineColor": "#94a3b8",
            "textColor": "#f8fafc",
            "titleColor": "#f8fafc",
            "edgeLabelBackground": "#161b22",
            "mainBkg": "#1e3a8a",
            "nodeBorder": "#60a5fa",
            "clusterBkg": "#161b22",
            "clusterBorder": "#334155",
            "fontSize": "14px",
        }
    else:
        config["theme"] = theme
    return config


def _build_mermaid_html(
    mermaid_src: str,
    mermaid_js_path: Path,
    theme: str,
    padding_px: int = DIAGRAM_PADDING_PX,
) -> str:
    js_uri = mermaid_js_path.resolve().as_uri()
    src_json = json.dumps(mermaid_src).replace("</", "<\\/")
    init_json = json.dumps(_mermaid_init_config(theme))
    bg = "#0d1117" if theme in {"yoke", "dark"} else "#ffffff"
    dark_css = (
        """
  #container svg .node rect,
  #container svg .node polygon,
  #container svg .statediagram-state rect.basic {
    stroke-width: 2px;
  }
  #container svg circle.state-start,
  #container svg .state-start,
  #container svg .state-end {
    fill: #38bdf8 !important;
    stroke: #38bdf8 !important;
  }
  #container svg .statediagram-state .divider {
    stroke: #60a5fa !important;
  }
  #container svg .edgeLabel .labelBkg {
    background: rgba(22, 27, 34, 0.96) !important;
    color: #f8fafc !important;
    border-radius: 4px;
    padding: 1px 5px;
  }
  #container svg .edgeLabel span,
  #container svg .edgeLabel p {
    color: #f1f5f9 !important;
  }
  #container svg .arrowheadPath,
  #container svg marker path {
    fill: #94a3b8 !important;
    stroke: #94a3b8 !important;
  }
  #container svg path.transition,
  #container svg .flowchart-link {
    stroke: #94a3b8 !important;
    stroke-width: 1.75px;
  }
  #container svg .cluster-label span,
  #container svg .cluster-label p {
    color: #cbd5e1 !important;
  }"""
        if theme == "yoke"
        else """
  #container svg .edgeLabel .labelBkg {
    background: rgba(255, 255, 255, 0.96) !important;
    border-radius: 4px;
    padding: 1px 4px;
  }"""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  html, body {{
    margin: 0;
    padding: 0;
    background: {bg};
    font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
  }}
  #container {{
    display: inline-block;
    padding: {padding_px}px;
    background: {bg};
  }}
  #container svg {{
    display: block;
    overflow: visible;
    max-width: none !important;
    font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif !important;
  }}
  #container svg foreignObject {{
    overflow: visible;
  }}
  #container svg .node rect,
  #container svg .statediagram-state rect.basic {{
    rx: 8px;
    ry: 8px;
  }}{dark_css}
</style>
<script src="{html.escape(js_uri, quote=True)}"></script>
</head>
<body>
<div id="container"></div>
<script>
(async () => {{
  const src = {src_json};
  const padding = {padding_px};
  try {{
    mermaid.initialize({init_json});
    const {{ svg }} = await mermaid.render("yoke-diagram", src);
    const container = document.getElementById("container");
    container.innerHTML = svg;
    const svgEl = container.querySelector("svg");
    if (!svgEl) {{
      throw new Error("Mermaid did not emit an SVG element.");
    }}
    svgEl.style.maxWidth = "none";
    svgEl.style.overflow = "visible";
    try {{
      const bbox = svgEl.getBBox();
      const margin = 8;
      const vb = svgEl.viewBox && svgEl.viewBox.baseVal;
      const vbX = (vb && vb.width > 0) ? vb.x : bbox.x;
      const vbY = (vb && vb.height > 0) ? vb.y : bbox.y;
      const vbR = (vb && vb.width > 0) ? (vb.x + vb.width) : (bbox.x + bbox.width);
      const vbB = (vb && vb.height > 0) ? (vb.y + vb.height) : (bbox.y + bbox.height);
      const minX = Math.min(vbX, bbox.x - margin);
      const minY = Math.min(vbY, bbox.y - margin);
      const maxX = Math.max(vbR, bbox.x + bbox.width + margin);
      const maxY = Math.max(vbB, bbox.y + bbox.height + margin);
      const nextW = Math.ceil(maxX - minX);
      const nextH = Math.ceil(maxY - minY);
      if (minX < vbX || minY < vbY || maxX > vbR || maxY > vbB) {{
        svgEl.setAttribute("viewBox", `${{minX}} ${{minY}} ${{nextW}} ${{nextH}}`);
        svgEl.setAttribute("width", String(nextW));
        svgEl.setAttribute("height", String(nextH));
      }}
    }} catch (_bboxErr) {{
      // Ignore getBBox errors on environments without layout boxes.
    }}
    const rect = svgEl.getBoundingClientRect();
    let width = rect.width;
    let height = rect.height;
    const vbFinal = svgEl.viewBox && svgEl.viewBox.baseVal;
    if ((!width || !height) && vbFinal && vbFinal.width && vbFinal.height) {{
      width = vbFinal.width;
      height = vbFinal.height;
    }}
    document.body.dataset.width = String(Math.ceil(width + padding * 2));
    document.body.dataset.height = String(Math.ceil(height + padding * 2));
    document.body.dataset.chromeW = String(Math.max(0, {MEASURE_WINDOW_WIDTH} - window.innerWidth));
    document.body.dataset.chromeH = String(Math.max(0, {MEASURE_WINDOW_HEIGHT} - window.innerHeight));
    document.body.dataset.ready = "1";
  }} catch (err) {{
    document.body.dataset.error = String(err);
  }}
}})();
</script>
</body>
</html>
"""


def _chromium_env(tmp_root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["HOME"] = str(tmp_root)
    env["XDG_CONFIG_HOME"] = str(tmp_root / "config")
    env["XDG_DATA_HOME"] = str(tmp_root / "data")
    env["XDG_CACHE_HOME"] = str(tmp_root / "cache")
    return env


def _clamp_diagram_dim(raw: int) -> int:
    return max(MIN_DIAGRAM_DIM_PX, min(MAX_DIAGRAM_DIM_PX, raw))


def render_diagram(
    input_path: Path,
    out_path: Path | None = None,
    fmt: str | None = None,
    block_index: int = 0,
    scale: int = DEFAULT_DIAGRAM_SCALE,
    theme: str = DEFAULT_DIAGRAM_THEME,
    mermaid_js_path: Path | None = None,
    check_only: bool = False,
) -> tuple[list[str], dict[str, Any]]:
    """Deterministically render a Mermaid diagram to PNG/JPEG or verify SHA-256 parity with `--check`."""
    resolved_input = input_path.expanduser().resolve()
    summary: dict[str, Any] = {
        "input": str(resolved_input),
        "output": None,
        "format": None,
        "width": None,
        "height": None,
        "scale": scale,
        "sha256": None,
        "in_sync": False,
        "passed": False,
    }
    if scale < 1 or scale > 4:
        return [f"Scale must be between 1 and 4 (got {scale})."], summary

    inferred_fmt = fmt.lower() if fmt else None
    if inferred_fmt == "jpeg":
        inferred_fmt = "jpg"
    if inferred_fmt is None and out_path is not None:
        ext = out_path.suffix.lower().lstrip(".")
        inferred_fmt = "jpg" if ext in {"jpg", "jpeg"} else ("png" if ext == "png" else None)
    if inferred_fmt is None:
        inferred_fmt = "png"
    if inferred_fmt not in {"png", "jpg"}:
        return [f"Unsupported diagram format '{inferred_fmt}' (expected 'png' or 'jpg')."], summary
    summary["format"] = inferred_fmt

    resolved_out = (
        out_path.expanduser().resolve()
        if out_path is not None
        else resolved_input.with_suffix(f".{inferred_fmt}")
    )
    summary["output"] = str(resolved_out)

    if check_only and not resolved_out.is_file():
        return [
            f"Missing rendered diagram: {resolved_out} "
            f"(run yoke-ctl render-diagram {input_path} --out {resolved_out})",
        ], summary

    mermaid_src, src_errors = extract_mermaid_source(resolved_input, block_index=block_index)
    if src_errors or mermaid_src is None:
        return src_errors, summary

    chromium_bin = resolve_chromium()
    if chromium_bin is None:
        return [
            "Chromium browser not found on PATH. Install chromium-browser/chromium "
            "or set YOKE_CHROMIUM_BIN.",
        ], summary

    resolved_js = resolve_mermaid_js(mermaid_js_path)
    if resolved_js is None:
        return [
            "mermaid.min.js not found. Set MERMAID_JS or install to "
            "~/.local/share/yoke/mermaid.min.js (run yoke's scripts/install-formal-tools.sh).",
        ], summary

    magick_bin: str | None = None
    if inferred_fmt == "jpg":
        magick_bin = resolve_executable("magick") or resolve_executable("convert")
        if magick_bin is None:
            return [
                "ImageMagick (`magick` or `convert`) is required for JPEG output. "
                "Install ImageMagick or use --format png.",
            ], summary

    html_doc = _build_mermaid_html(mermaid_src, resolved_js, theme=theme, padding_px=DIAGRAM_PADDING_PX)
    with tempfile.TemporaryDirectory(prefix="yoke-diagram-") as tmp_dir:
        tmp_root = Path(tmp_dir)
        profile_dir = tmp_root / "profile"
        profile_dir.mkdir()
        html_file = tmp_root / "diagram.html"
        html_file.write_text(html_doc, encoding="utf-8")
        html_uri = html_file.as_uri()
        env = _chromium_env(tmp_root)

        base_flags = [
            chromium_bin,
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--disable-background-networking",
            "--disable-default-apps",
            "--disable-extensions",
            "--no-first-run",
            f"--user-data-dir={profile_dir}",
            "--virtual-time-budget=10000",
        ]

        measure_proc = subprocess.run(
            [
                *base_flags,
                f"--window-size={MEASURE_WINDOW_WIDTH},{MEASURE_WINDOW_HEIGHT}",
                f"--force-device-scale-factor={scale}",
                "--dump-dom",
                html_uri,
            ],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        dom = measure_proc.stdout or ""
        if measure_proc.returncode != 0:
            err_tail = (measure_proc.stderr or dom).strip().splitlines()[-15:]
            return [f"Chromium failed measuring diagram (exit {measure_proc.returncode}):\n" + "\n".join(err_tail)], summary

        error_match = DIAGRAM_DATA_ERROR_RE.search(dom)
        if error_match:
            return [f"Mermaid render error: {html.unescape(error_match.group(1))}"], summary

        width_match = DIAGRAM_DATA_WIDTH_RE.search(dom)
        height_match = DIAGRAM_DATA_HEIGHT_RE.search(dom)
        if not width_match or not height_match:
            return ["Mermaid diagram did not finish rendering dimensions in headless Chromium."], summary

        width = _clamp_diagram_dim(int(width_match.group(1)))
        height = _clamp_diagram_dim(int(height_match.group(1)))
        chrome_w_match = DIAGRAM_DATA_CHROME_W_RE.search(dom)
        chrome_h_match = DIAGRAM_DATA_CHROME_H_RE.search(dom)
        chrome_w = int(chrome_w_match.group(1)) if chrome_w_match else 0
        chrome_h = int(chrome_h_match.group(1)) if chrome_h_match else 0
        win_width = width + chrome_w
        win_height = height + chrome_h
        summary["width"] = width
        summary["height"] = height

        final_target = tmp_root / f"check.{inferred_fmt}" if check_only else resolved_out
        needs_crop = chrome_w > 0 or chrome_h > 0
        crop_bin = (magick_bin or resolve_executable("magick") or resolve_executable("convert")) if needs_crop else None
        needs_post = inferred_fmt == "jpg" or (needs_crop and crop_bin is not None)
        png_target = tmp_root / "render.png" if needs_post else final_target
        if not check_only:
            resolved_out.parent.mkdir(parents=True, exist_ok=True)
        shot_proc = subprocess.run(
            [
                *base_flags,
                f"--window-size={win_width},{win_height}",
                f"--force-device-scale-factor={scale}",
                "--hide-scrollbars",
                "--font-render-hinting=none",
                f"--screenshot={png_target}",
                html_uri,
            ],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        if shot_proc.returncode != 0 or not png_target.is_file():
            err_tail = (shot_proc.stderr or shot_proc.stdout or "").strip().splitlines()[-15:]
            return [f"Chromium screenshot failed (exit {shot_proc.returncode}):\n" + "\n".join(err_tail)], summary

        if needs_post:
            post_bin = magick_bin if inferred_fmt == "jpg" else crop_bin
            assert post_bin is not None
            post_cmd = [post_bin, str(png_target)]
            if needs_crop:
                post_cmd.extend(["-crop", f"{width * scale}x{height * scale}+0+0", "+repage"])
            post_cmd.append("-strip")
            if inferred_fmt == "jpg":
                jpg_bg = "#0d1117" if theme in {"yoke", "dark"} else "white"
                post_cmd.extend(["-background", jpg_bg, "-flatten", "-quality", str(DEFAULT_JPEG_QUALITY)])
            else:
                post_cmd.extend(["-define", "png:exclude-chunk=date,time"])
            post_cmd.append(str(final_target))
            conv_proc = subprocess.run(
                post_cmd,
                text=True,
                capture_output=True,
                check=False,
            )
            if conv_proc.returncode != 0 or not final_target.is_file():
                label = "JPEG conversion" if inferred_fmt == "jpg" else "PNG crop"
                err_tail = (conv_proc.stderr or conv_proc.stdout or "").strip().splitlines()[-15:]
                return [f"{label} failed (exit {conv_proc.returncode}):\n" + "\n".join(err_tail)], summary

        rendered_sha = hashlib.sha256(final_target.read_bytes()).hexdigest()
        summary["sha256"] = rendered_sha
        if check_only:
            actual_sha = hashlib.sha256(resolved_out.read_bytes()).hexdigest()
            if actual_sha != rendered_sha:
                return [
                    f"Diagram out of sync: {resolved_out} "
                    f"(expected sha256 {rendered_sha[:12]}, found {actual_sha[:12]}; "
                    f"re-run yoke-ctl render-diagram {input_path} --out {resolved_out})",
                ], summary
            summary["in_sync"] = True

    summary["passed"] = True
    return [], summary


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="yoke-ctl", description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=_repo_root_default())
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("rules-sync")
    sub.add_parser("rules-check")

    p_commit = sub.add_parser("validate-commit")
    p_commit.add_argument("message")

    p_intent = sub.add_parser("validate-intent")
    p_intent.add_argument("intent")

    p_glossary = sub.add_parser("validate-glossary")
    p_glossary.add_argument("path", type=Path)

    p_adr = sub.add_parser("validate-adr")
    p_adr.add_argument("path", type=Path)

    p_next_adr = sub.add_parser("next-adr")
    p_next_adr.add_argument("path", type=Path)

    p_exp = sub.add_parser("validate-exploration")
    p_exp.add_argument("path", type=Path)
    p_exp.add_argument("--allow-fixture", action="store_true")

    p_spec = sub.add_parser("validate-spec")
    p_spec.add_argument("path", type=Path)
    p_spec.add_argument("--allow-fixture", action="store_true")

    p_order = sub.add_parser("slice-order")
    p_order.add_argument("path", type=Path)
    p_order.add_argument("--json", action="store_true")

    p_trello = sub.add_parser("trello-title")
    p_trello.add_argument("points", type=float)
    p_trello.add_argument("title")

    p_guard = sub.add_parser("branch-guard")
    p_guard.add_argument("--repo", type=Path, default=Path.cwd())
    p_guard.add_argument("--allow-dirty", action="store_true")

    p_wt = sub.add_parser("worktree")
    p_wt.add_argument("--repo", type=Path, default=Path.cwd())
    p_wt.add_argument("--worktree-root", type=Path, default=None)
    wt_sub = p_wt.add_subparsers(dest="wt_command", required=True)
    wt_create = wt_sub.add_parser("create")
    wt_create.add_argument("branch")
    wt_create.add_argument("--slug", default=None)
    wt_create.add_argument("--base", default="main")
    wt_create.add_argument("--remote", default="origin")
    wt_create.add_argument("--no-pull", action="store_true")
    wt_sync = wt_sub.add_parser("sync-main")
    wt_sync.add_argument("--base", default="main")
    wt_sync.add_argument("--remote", default="origin")
    wt_sync.add_argument("--no-pull", action="store_true")
    wt_spawn = wt_sub.add_parser("spawn")
    wt_spawn.add_argument("unit_ids", nargs="+")
    wt_int = wt_sub.add_parser("integrate")
    wt_int.add_argument("--fork-sha", required=True)
    wt_int.add_argument("unit_ids", nargs="+")
    wt_clean = wt_sub.add_parser("cleanup")
    wt_clean.add_argument("--force", action="store_true")
    wt_clean.add_argument("unit_ids", nargs="+")
    wt_sub.add_parser("verify-clean")

    p_audit = sub.add_parser("audit-repo")
    p_audit.add_argument("--report", action="store_true")

    p_tla = sub.add_parser("check-tla")
    p_tla.add_argument("spec", type=Path)
    p_tla.add_argument("--cfg", type=Path, default=None)
    p_tla.add_argument("--jar", type=Path, default=None)
    p_tla.add_argument("--workers", default="auto")
    p_tla.add_argument("--skip-diagram", action="store_true")
    p_tla.add_argument("--mermaid-js", type=Path, default=None)
    p_tla.add_argument("--json", action="store_true")

    p_lean = sub.add_parser("check-lean")
    p_lean.add_argument("dir", type=Path)
    p_lean.add_argument("--json", action="store_true")

    p_diag = sub.add_parser("render-diagram")
    p_diag.add_argument("input", type=Path)
    p_diag.add_argument("--out", type=Path, default=None)
    p_diag.add_argument("--format", dest="fmt", choices=("png", "jpg", "jpeg"), default=None)
    p_diag.add_argument("--index", type=int, default=0)
    p_diag.add_argument("--scale", type=int, default=DEFAULT_DIAGRAM_SCALE)
    p_diag.add_argument("--theme", choices=("yoke", "default", "neutral", "dark"), default=DEFAULT_DIAGRAM_THEME)
    p_diag.add_argument("--mermaid-js", type=Path, default=None)
    p_diag.add_argument("--check", action="store_true")
    p_diag.add_argument("--json", action="store_true")

    p_pr_img = sub.add_parser("pr-image-url")
    p_pr_img.add_argument("path")
    p_pr_img.add_argument("--repo", type=Path, default=Path.cwd())

    p_pr_body = sub.add_parser("validate-pr-body")
    p_pr_body.add_argument("path")
    p_pr_body.add_argument("--repo", type=Path, default=Path.cwd())
    return parser


def _report_errors(errors: list[str], ok_message: str) -> int:
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(ok_message)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command == "rules-sync":
        return _report_errors(sync_rules(args.repo_root, check_only=False), "Synced rules -> instructions.")
    if args.command == "rules-check":
        return _report_errors(sync_rules(args.repo_root, check_only=True), "Rules and instructions are in sync.")
    if args.command == "validate-commit":
        return _report_errors(validate_commit_message(args.message), "Commit message is valid.")
    if args.command == "validate-intent":
        return _report_errors(validate_intent(args.intent), "Intent is valid.")
    if args.command == "validate-glossary":
        return _report_errors(validate_glossary_text(_safe_read_text(args.path)), "GLOSSARY.md is valid.")
    if args.command == "validate-adr":
        return _report_errors(validate_adr_directory(args.path), "ADRs are valid.")
    if args.command == "next-adr":
        print(next_adr_number(args.path))
        return 0
    if args.command == "validate-exploration":
        return _report_errors(
            validate_exploration_file(args.path, allow_in_repo=args.allow_fixture),
            "Exploration brief is valid.",
        )
    if args.command == "validate-spec":
        return _report_errors(
            validate_spec_file(args.path, allow_in_repo=args.allow_fixture),
            "Spec is valid.",
        )
    if args.command == "slice-order":
        slices = parse_spec_slices(_safe_read_text(args.path))
        waves, errors = compute_slice_waves(slices)
        if errors:
            return _report_errors(errors, "")
        if args.json:
            print(json.dumps(waves, indent=2))
        else:
            for idx, wave in enumerate(waves, start=1):
                labels = ", ".join(f"{item['id']}: {item['title']}" for item in wave)
                print(f"Wave {idx}: {labels}")
        return 0
    if args.command == "trello-title":
        print(json.dumps(format_trello_title(args.points, args.title)))
        return 0
    if args.command == "branch-guard":
        return _report_errors(
            check_branch_guard(args.repo, require_clean=not args.allow_dirty),
            "Branch guard passed.",
        )
    if args.command == "worktree":
        if args.wt_command == "create":
            result, errors = worktree_create(
                args.repo,
                args.branch,
                slug=args.slug,
                base=args.base,
                remote=args.remote,
                pull=not args.no_pull,
                worktree_root=args.worktree_root,
            )
            if errors or result is None:
                return _report_errors(errors, "")
            print(json.dumps(result, indent=2))
            return 0
        if args.wt_command == "sync-main":
            result, errors = worktree_sync_main(
                args.repo,
                base=args.base,
                remote=args.remote,
                pull=not args.no_pull,
            )
            if result is not None:
                print(json.dumps(result, indent=2))
            if errors:
                return _report_errors(errors, "")
            return 0
        if args.wt_command == "spawn":
            print(
                json.dumps(
                    worktree_spawn(args.repo, args.unit_ids, worktree_root=args.worktree_root),
                    indent=2,
                )
            )
            return 0
        if args.wt_command == "integrate":
            picked = worktree_integrate(args.repo, args.fork_sha, args.unit_ids)
            print(json.dumps({"integrated_commits": picked}, indent=2))
            return 0
        if args.wt_command == "cleanup":
            worktree_cleanup(
                args.repo,
                args.unit_ids,
                force=args.force,
                worktree_root=args.worktree_root,
            )
            print("Cleaned up worktrees.")
            return 0
        if args.wt_command == "verify-clean":
            return _report_errors(worktree_verify_clean(args.repo), "Worktrees are clean.")
    if args.command == "audit-repo":
        if args.report:
            print(format_budget_report(compute_repo_budget(args.repo_root)))
        return _report_errors(audit_yoke_repo(args.repo_root), "Yoke repo audit passed.")
    if args.command == "check-tla":
        errors, summary = check_tla(
            args.spec,
            cfg_path=args.cfg,
            jar_path=args.jar,
            workers=args.workers,
            verify_diagram=not args.skip_diagram,
            mermaid_js_path=args.mermaid_js,
        )
        if args.json:
            print(json.dumps({**summary, "errors": errors}, indent=2))
            return 1 if errors else 0
        ok_msg = (
            f"TLA+ passed: {summary['spec']} "
            f"(states: {summary['states_generated']}, distinct: {summary['distinct_states']}, "
            f"depth: {summary['depth']})"
        )
        return _report_errors(errors, ok_msg)
    if args.command == "check-lean":
        errors, summary = check_lean(args.dir)
        if args.json:
            print(json.dumps({**summary, "errors": errors}, indent=2))
            return 1 if errors else 0
        ok_msg = f"Lean 4 passed: {summary['dir']} ({summary['files']} files, 0 sorry/axiom)"
        return _report_errors(errors, ok_msg)
    if args.command == "render-diagram":
        errors, summary = render_diagram(
            args.input,
            out_path=args.out,
            fmt=args.fmt,
            block_index=args.index,
            scale=args.scale,
            theme=args.theme,
            mermaid_js_path=args.mermaid_js,
            check_only=args.check,
        )
        if args.json:
            print(json.dumps({**summary, "errors": errors}, indent=2))
            return 1 if errors else 0
        sha_short = (summary["sha256"] or "")[:12]
        prefix = "Diagram in sync" if args.check else "Rendered diagram"
        ok_msg = (
            f"{prefix}: {summary['output']} "
            f"({summary['width']}x{summary['height']} @{summary['scale']}x, sha256: {sha_short}; "
            "verify via .mmd/--check, skip visual inspection unless asked)"
        )
        return _report_errors(errors, ok_msg)
    if args.command == "pr-image-url":
        url, errors = build_pr_image_url(args.path, repo=args.repo)
        if errors or url is None:
            return _report_errors(errors, "")
        print(url)
        return 0
    if args.command == "validate-pr-body":
        body = sys.stdin.read() if args.path == "-" else _safe_read_text(Path(args.path))
        return _report_errors(
            validate_pr_body_text(body, repo=args.repo),
            "PR body image links are valid.",
        )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
