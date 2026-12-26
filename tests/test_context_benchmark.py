"""Unit tests for tools/context_benchmark.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

YOKE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(YOKE_ROOT / "tools"))

import context_benchmark as cb  # noqa: E402


class ContextBenchmarkTests(unittest.TestCase):
    def test_dotnet_grader_distinguishes_good_and_bad_outputs(self) -> None:
        bad = "public class Bad { public void HandleAsync() { try { var x = DateTime.UtcNow; } catch {} } }\n#region x\nconst int low = 1;"
        good = (
            "public sealed class Good(TimeProvider timeProvider) {\n"
            "  private const int MaxItems = 5;\n"
            "  public async Task HandleAsync(CancellationToken ct) { var now = timeProvider.GetUtcNow(); }\n"
            "}\n"
            "[Fact]\npublic void Archive_WhenActive_SetsArchived() { var x = _fixture.Create<string>(); archive(force: true); }"
        )
        self.assertLess(cb.grade_task1_dotnet(bad)["score_pct"], 30.0)
        self.assertEqual(cb.grade_task1_dotnet(good)["score_pct"], 100.0)

    def test_flutter_grader_scores_rules(self) -> None:
        bad = "Observer(builder: (_) => Scaffold()); Widget _buildRow() {} dynamic x; test('works', () {});"
        good = (
            "abstract class _FooViewModel { void dispose() {} }\n"
            "registerFactory<FooViewModel>(() => FooViewModel());\n"
            "GoRoute(path: '/x', pageBuilder: (_, state) => MaterialPage<Object?>(child: child));\n"
            "test('Given x When y Then z', () {});"
        )
        self.assertLess(cb.grade_task2_flutter(bad)["score_pct"], 50.0)
        self.assertGreaterEqual(cb.grade_task2_flutter(good)["score_pct"], 90.0)

    def test_score_ablation_runs_computes_marginal_gain_per_1k(self) -> None:
        scored = cb.score_ablation_runs(
            [
                {"task": "task3_glossary", "arm": "3A", "context_tokens": 0, "output": "pantry wishlist category"},
                {
                    "task": "task3_glossary",
                    "arm": "3C",
                    "context_tokens": 1000,
                    "output": "Catalogue Shortlist Extra Weekly online order Woolworths SKU Flex night Tag Household Member Sunday Monday Tuesday Product Event",
                },
            ]
        )
        self.assertEqual(len(scored["summary"]), 2)
        self.assertGreater(scored["summary"][1]["marginal_pct_per_1k_tok"], 50.0)


if __name__ == "__main__":
    unittest.main()
