#!/usr/bin/env python3
"""Measure before/after context budgets and deterministically grade ablation trials."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

TOKEN_SPLIT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|[0-9]+|[^\sA-Za-z0-9_]+")
SKIP_DIRS = {".git", ".worktrees", ".dart_tool", "build", "bin", "obj", "Pods"}


def is_sensitive_filename(name: str) -> bool:
    low = name.lower()
    return low.startswith(".env") or "secret" in low or low.startswith("appsettings")


def estimate_tokens_byte4(byte_count: int) -> int:
    return byte_count // 4


def estimate_tokens_regex(text: str) -> int:
    return len(TOKEN_SPLIT_RE.findall(text))


def classify_trigger(repo: str, rel_path: str) -> str:
    if repo == "yoke":
        if rel_path in {"rules/global.md", "instructions/copilot.instructions.md"}:
            return "always_on"
        if rel_path in {"rules/dotnet.md", "instructions/dotnet.instructions.md"}:
            return "glob_*.cs"
        if rel_path in {"rules/flutter.md", "instructions/flutter.instructions.md"}:
            return "glob_*.dart"
        if rel_path.startswith("skills/"):
            return "on_demand_skills"
        return "repo_meta"
    if rel_path == "GLOSSARY.md":
        return "trolley_glossary"
    if rel_path.startswith("docs/adr/"):
        return "trolley_adr"
    if rel_path == "DESIGN.md":
        return "trolley_legacy_design"
    if rel_path.endswith("flutter.instructions.md"):
        return "trolley_redundant_instructions"
    return "trolley_readme"


def scan_markdown_tree(root: Path) -> dict[str, dict[str, int]]:
    items: dict[str, dict[str, int]] = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fname in sorted(fns):
            if is_sensitive_filename(fname) or not fname.endswith(".md") or "LaunchImage.imageset" in dp:
                continue
            path = Path(dp) / fname
            rel = path.relative_to(root).as_posix()
            text = path.read_text(encoding="utf-8")
            b = len(text.encode("utf-8"))
            items[rel] = {
                "lines": text.count("\n") + (1 if text and not text.endswith("\n") else 0),
                "words": len(text.split()),
                "bytes": b,
                "est_tokens_b4": estimate_tokens_byte4(b),
                "est_tokens_re": estimate_tokens_regex(text),
            }
    return items


def build_budget_ledger(baseline_path: Path, yoke_root: Path, trolley_root: Path) -> dict[str, Any]:
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    after_yoke = scan_markdown_tree(yoke_root)
    after_trolley = scan_markdown_tree(trolley_root)

    groups: dict[str, dict[str, int]] = {}

    def add(group: str, side: str, bytes_val: int, tok_val: int, files_delta: int = 1) -> None:
        entry = groups.setdefault(
            group,
            {"before_files": 0, "after_files": 0, "before_bytes": 0, "after_bytes": 0, "before_tok": 0, "after_tok": 0},
        )
        entry[f"{side}_files"] += files_delta
        entry[f"{side}_bytes"] += bytes_val
        entry[f"{side}_tok"] += tok_val

    for repo, before_map, after_map in (
        ("yoke", baseline["yoke"], after_yoke),
        ("trolley", baseline["trolley"], after_trolley),
    ):
        for rel, meta in before_map.items():
            add(classify_trigger(repo, rel), "before", meta["bytes"], estimate_tokens_byte4(meta["bytes"]))
        for rel, meta in after_map.items():
            add(classify_trigger(repo, rel), "after", meta["bytes"], meta["est_tokens_b4"])

    total_before_bytes = sum(v["before_bytes"] for v in groups.values())
    total_after_bytes = sum(v["after_bytes"] for v in groups.values())
    total_before_tok = sum(v["before_tok"] for v in groups.values())
    total_after_tok = sum(v["after_tok"] for v in groups.values())

    for entry in groups.values():
        b = entry["before_bytes"]
        a = entry["after_bytes"]
        entry["pct_reduction"] = round((b - a) / b * 100.0, 1) if b else 0.0

    return {
        "by_trigger": groups,
        "totals": {
            "before_files": sum(v["before_files"] for v in groups.values()),
            "after_files": sum(v["after_files"] for v in groups.values()),
            "before_bytes": total_before_bytes,
            "after_bytes": total_after_bytes,
            "before_tok": total_before_tok,
            "after_tok": total_after_tok,
            "pct_reduction": round((total_before_bytes - total_after_bytes) / total_before_bytes * 100.0, 1)
            if total_before_bytes
            else 0.0,
        },
        "files_removed": {
            "yoke": sorted(set(baseline["yoke"]) - set(after_yoke)),
            "trolley": sorted(set(baseline["trolley"]) - set(after_trolley)),
        },
    }


def _extract_fenced_blocks(output: str) -> list[str]:
    return re.findall(r"```(?:csharp|cs|dart)?\s*\n([\s\S]*?)```", output)


def _extract_fenced_code(output: str) -> str:
    blocks = _extract_fenced_blocks(output)
    return "\n\n".join(blocks) if blocks else output


def grade_task1_dotnet(output: str) -> dict[str, Any]:
    code = _extract_fenced_code(output)
    checks = {
        "sealed_record_or_class": bool(re.search(r"\bsealed\s+(?:class|record)\b", code)),
        "cancellation_token_propagated": "CancellationToken" in code,
        "no_raw_clock": not bool(re.search(r"\bDateTime(?:Offset)?\.(?:Utc)?Now\b", code)),
        "time_provider_used": "TimeProvider" in code,
        "no_endpoint_try_catch": not bool(re.search(r"HandleAsync[\s\S]{0,600}\btry\s*\{[\s\S]{0,400}\bcatch\b", code)),
        "no_regions": "#region" not in code,
        "pascal_case_consts": not bool(re.search(r"\bconst\s+[A-Za-z0-9_<>,\.\[\]\?]+\s+[a-z]\w*\s*=", code)),
        "autofixture_used": "Fixture" in code or "_fixture" in code,
        "three_part_test_name": bool(re.search(r"\[(?:Fact|Theory)\][^\n]*\s+public\s+(?:async\s+)?(?:Task|void)\s+[A-Za-z0-9]+_[A-Za-z0-9]+_[A-Za-z0-9]+\s*\(", code)),
        "named_bool_arg_or_if_match": "IfMatch" in code or "ifMatch" in code or re.search(r"\w+:\s*(?:true|false)", code) is not None,
    }
    return _finalize_score(checks)


def grade_task2_flutter(output: str) -> dict[str, Any]:
    blocks = _extract_fenced_blocks(output)
    code = "\n\n".join(blocks) if blocks else output
    vm_block = next((block for block in blocks if "class VendorDetailViewModel" in block), code)
    no_whole_observer = not bool(
        re.search(r"Observer\s*\([\s\S]{0,260}return\s+Scaffold\(|Observer\s*\(\s*builder:[^{]*=>\s*Scaffold\(", code)
    )
    checks = {
        "vm_no_flutter_import": not bool(re.search(r"import\s+['\"]package:flutter/", vm_block)),
        "uses_extension_not_raw_future_status": "FutureStatus." not in code,
        "granular_observer_no_scaffold_wrap": no_whole_observer,
        "no_build_widget_helper": not bool(re.search(r"\bWidget\s+_build\w+\s*\(", code)),
        "goroute_uses_pagebuilder_materialpage": "pageBuilder:" in code and "MaterialPage" in code,
        "vm_registered_factory": "registerFactory" in code,
        "mocks_in_shared_mocks_or_imported": "test/mocks/" in output or "mocks/" in output or not bool(re.search(r"class\s+\w+\s+extends\s+Mock\b", code)),
        "gherkin_test_description": all(tok in code for tok in ("Given ", "When ", "Then ")),
        "has_dispose_method": "dispose()" in code,
        "no_dynamic": not bool(re.search(r"\bdynamic\b", code)),
    }
    return _finalize_score(checks)


def grade_task3_glossary(output: str) -> dict[str, Any]:
    low = output.lower()
    checks = {
        "uses_catalogue_not_library_pantry": "catalogue" in low and not bool(re.search(r"\b(?:recipe library|pantry|cookbook)\b", low)),
        "uses_shortlist_not_backlog_wishlist": "shortlist" in low and not bool(re.search(r"\b(?:wishlist|backlog)\b", low)),
        "uses_extra_not_one_off": "extra" in low,
        "uses_weekly_online_order": "weekly online order" in low,
        "uses_woolworths_sku": "woolworths sku" in low or "sku" in low,
        "uses_flex_night": "flex night" in low,
        "uses_tag_not_category_chip": "tag" in low and not bool(re.search(r"\bcategory\b", low)),
        "uses_household_and_member": "household" in low and "member" in low,
        "sunday_order_monday_delivery_next_tue_mon": ("sunday" in low and "monday" in low and "tuesday" in low),
        "recognizes_product_aggregate_or_event": "product" in low and "event" in low,
    }
    return _finalize_score(checks)


def grade_task4_adrs(output: str) -> dict[str, Any]:
    low = output.lower()
    checks = {
        "explains_lazy_listasync_only": ("listasync" in low or "list" in low) and ("if-match" in low or "concurrency" in low or "version" in low),
        "mentions_australia_sydney_or_midnight": "sydney" in low or "midnight" in low,
        "mentions_future_background_service": "backgroundservice" in low or "periodictimer" in low or "background service" in low,
        "identifies_week_days_replaces_meals": ("week.days" in low or "days" in low) and "week.meals" in low,
        "notes_one_meal_and_one_event_per_day": ("0..1" in low or "up to one" in low or "zero or one" in low or "one meal" in low) and "event" in low,
        "preserves_independent_event_aggregate": "independent" in low and "event" in low and ("events" in low or "aggregate" in low),
        "identifies_product_id_reconciliation_key": "productid" in low and ("normalizedname" in low or "normalized name" in low),
        "identifies_persisted_reconciled_shopping_list": ("persisted" in low or "reconciled" in low) and ("bought" in low or "senttocart" in low),
        "explains_client_webview_server_cart": "webview" in low and ("cookie" in low or "partial success" in low),
        "flags_mongodb_atlas_on_pi": "atlas" in low and ("backup" in low or "migration" in low or "nested" in low),
    }
    return _finalize_score(checks)


GRADERS = {
    "task1_dotnet": grade_task1_dotnet,
    "task2_flutter": grade_task2_flutter,
    "task3_glossary": grade_task3_glossary,
    "task4_adrs": grade_task4_adrs,
}


def _finalize_score(checks: dict[str, bool]) -> dict[str, Any]:
    passed = sum(1 for ok in checks.values() if ok)
    total = len(checks)
    return {
        "passed": passed,
        "total": total,
        "score_pct": round(passed / total * 100.0, 1) if total else 0.0,
        "checks": checks,
    }


def score_ablation_runs(runs: list[dict[str, Any]]) -> dict[str, Any]:
    results = []
    by_task: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        grader = GRADERS[run["task"]]
        graded = grader(run["output"])
        entry = {
            "task": run["task"],
            "arm": run["arm"],
            "context_tokens": run["context_tokens"],
            "tool_calls_observed": run.get("tool_calls_observed", 0),
            **graded,
        }
        results.append(entry)
        by_task.setdefault(run["task"], []).append(entry)

    marginal = []
    for task, entries in by_task.items():
        base = next((e for e in entries if e["arm"].endswith("A")), entries[0])
        for entry in entries:
            delta_pct = round(entry["score_pct"] - base["score_pct"], 1)
            tok = entry["context_tokens"]
            gain_per_1k = round(delta_pct / (tok / 1000.0), 1) if tok > 0 else None
            entry["delta_vs_baseline_pct"] = delta_pct
            entry["marginal_pct_per_1k_tok"] = gain_per_1k
            marginal.append(
                {
                    "task": task,
                    "arm": entry["arm"],
                    "score_pct": entry["score_pct"],
                    "context_tokens": tok,
                    "delta_vs_baseline_pct": delta_pct,
                    "marginal_pct_per_1k_tok": gain_per_1k,
                }
            )
    return {"runs": results, "summary": marginal}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--yoke-root", type=Path, required=True)
    parser.add_argument("--trolley-root", type=Path, required=True)
    parser.add_argument("--ablation-results", type=Path)
    parser.add_argument("--output-json", type=Path)
    args = parser.parse_args(argv)

    report: dict[str, Any] = {
        "context_budget": build_budget_ledger(args.baseline, args.yoke_root, args.trolley_root),
    }
    if args.ablation_results and args.ablation_results.exists():
        runs = json.loads(args.ablation_results.read_text(encoding="utf-8"))
        report["ablation"] = score_ablation_runs(runs)

    rendered = json.dumps(report, indent=2)
    if args.output_json:
        args.output_json.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
