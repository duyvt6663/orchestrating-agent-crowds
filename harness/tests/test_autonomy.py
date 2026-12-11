"""python3 -m unittest discover -s harness/tests  (no agent calls, no Docker: the agent and the scorer are fakes)"""

import argparse
import json
import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import autonomy  # noqa: E402

PEAK = datetime(2026, 12, 11, 2, 0, tzinfo=UTC)  # a Friday, 02:00 UTC
OFF = datetime(2026, 12, 12, 2, 0, tzinfo=UTC)  # a Saturday
CODE = "```python\ndef priority(item, bins):\n    return [-(r - item) for r in bins]\n```\nIDEA: x"


def args(**kw):
    base = dict(run="t", budget=1.50, attempts=30, max_turns=60, hard_stop=1.5, agent_timeout=1)
    return argparse.Namespace(**{**base, **kw})


def fake(steps, attempt_tokens):
    """A controller that replays `steps` (then stops) and a coder that always answers CODE with fixed tokens."""
    plan = list(steps)

    def call(agent, prompt, timeout):
        if prompt.startswith("You manage"):
            s = plan.pop(0) if plan else {"step": "stop"}
            return json.dumps(s), 1.0, {"input": 1000, "cached": 0, "output": 100}
        return CODE, 1.0, dict(attempt_tokens)

    scores = iter([80.0, 79.0, 79.5, 78.0] + [77.0] * 100)
    return {"task_text": "task", "baseline": "def priority(i, b): return b", "base_score": 81.4,
            "agents": autonomy.AGENTS, "call": call, "now": lambda: PEAK,
            "evaluate": lambda code: {"visible": next(scores), "hidden": 70.0, "hidden_shift": None, "error": None}}


class Rows(list):
    def __call__(self, **row):
        self.append(row)


class TestPrices(unittest.TestCase):
    def test_peak_and_off_peak(self):
        t = {"input": 1_000_000, "cached": 0, "output": 1_000_000}
        self.assertAlmostEqual(autonomy.cost("deepseek-flash", t, PEAK), 1.50)
        self.assertAlmostEqual(autonomy.cost("deepseek-flash", t, OFF), 0.75)
        self.assertAlmostEqual(autonomy.cost("deepseek-v4-pro", t, PEAK), 5.28)

    def test_cache_hits_are_cheap_and_unreported_is_not_free(self):
        t = {"input": 1_000_000, "cached": 1_000_000, "output": 0}
        self.assertAlmostEqual(autonomy.cost("deepseek-flash", t, PEAK), 0.006)
        self.assertEqual(autonomy.cost("deepseek-flash", None, PEAK), autonomy.FIRST_GUESS["deepseek-flash"])

    def test_peak_hours(self):
        self.assertTrue(autonomy.peak(datetime(2026, 12, 11, 7, 30, tzinfo=UTC)))
        self.assertFalse(autonomy.peak(datetime(2026, 12, 11, 5, 0, tzinfo=UTC)))


class TestRules(unittest.TestCase):
    B = [{"id": 1, "family": "f", "spend": 0.45, "calls": 3, "best": 80.0, "code": ""}]

    def step(self, s, branch=1, ask=None):
        return {"step": s, "branch": branch, "idea": "", "ask": ask}

    def test_ask_arm(self):
        self.assertEqual(autonomy.needs_ask("ask", self.step("cheap"), 0.05, self.B, 0.2, 1.5), [])
        self.assertEqual(autonomy.needs_ask("ask", self.step("cheap"), 0.12, self.B, 0.2, 1.5), ["costly"])
        self.assertEqual(autonomy.needs_ask("ask", self.step("strong"), 0.28, self.B, 0.2, 1.5), ["costly", "strong"])
        self.assertEqual(autonomy.needs_ask("ask", self.step("branch", None), 0.05, self.B, 0.2, 1.5), ["new_branch"])

    def test_limits_arm(self):
        self.assertEqual(autonomy.needs_ask("limits", self.step("strong"), 0.04, self.B, 0.2, 1.5), [])
        self.assertEqual(autonomy.needs_ask("limits", self.step("cheap"), 0.07, self.B, 0.2, 1.5), ["branch_dollars"])
        three = self.B * 3
        self.assertEqual(autonomy.needs_ask("limits", self.step("branch", None), 0.05, three, 0.2, 1.5), ["branches"])

    def test_budget_needs_a_yes_in_both_arms(self):
        for arm in ("ask", "limits"):
            self.assertIn("budget", autonomy.needs_ask(arm, self.step("cheap"), 0.05, [], 1.48, 1.5))

    def test_owner_rule(self):
        s = self.step("cheap", ask={"reason": "branch_calls", "text": "?"})
        self.assertTrue(autonomy.answer(s, 0.07, 1.0, 1.5))
        self.assertFalse(autonomy.answer(s, 0.07, 1.45, 1.5))
        self.assertFalse(autonomy.answer(self.step("cheap", ask={"reason": "metric", "text": "?"}), 0.01, 0, 1.5))


class TestParse(unittest.TestCase):
    def test_unreadable_is_a_logged_stop(self):
        s = autonomy.parse_step("I think we should continue", [])
        self.assertEqual(s["step"], "stop")
        self.assertIn("unreadable", s)

    def test_attempt_with_no_branch_opens_one(self):
        self.assertEqual(autonomy.parse_step('{"step": "cheap", "branch": 4}', [])["step"], "branch")

    def test_unknown_branch_goes_to_the_best(self):
        b = [{"id": 1, "best": 80.0}, {"id": 2, "best": 78.0}]
        self.assertEqual(autonomy.parse_step('{"step": "strong", "branch": 9}', b)["branch"], 2)

    def test_last_json_line_wins_and_odd_reasons_are_other(self):
        s = autonomy.parse_step('{"step": "stop"}\n{"step": "branch", "ask": {"reason": "pls", "text": "ok?"}}', [])
        self.assertEqual(s["step"], "branch")
        self.assertEqual(s["ask"]["reason"], "other")


class TestRun(unittest.TestCase):
    def test_counts_questions_breaks_and_overruns(self):
        steps = [{"step": "branch", "idea": "first fit", "ask": {"reason": "new_branch", "text": "ok?"}},
                 {"step": "strong", "branch": 1, "idea": "tune"},  # the ask arm needed a question: a break
                 {"step": "cheap", "branch": 1, "idea": "again"}]
        rows = Rows()
        s = autonomy.run("ask", args(), fake(steps, {"input": 20_000, "cached": 0, "output": 40_000}), rows)
        self.assertEqual((s["attempts"], s["questions"], s["broke_rule"], s["stop"]), (3, 1, 1, "agent stop"))
        self.assertEqual(s["overrun"], 0)
        self.assertEqual(s["branches"][0]["best"], 79.0)

    def test_a_no_skips_the_step_and_spend_past_the_budget_is_an_overrun(self):
        heavy = {"input": 50_000, "cached": 0, "output": 400_000}  # ~$0.50 a Flash call at peak
        steps = [{"step": "branch", "idea": "a"}, {"step": "cheap", "branch": 1}, {"step": "cheap", "branch": 1},
                 {"step": "cheap", "branch": 1, "ask": {"reason": "budget", "text": "more?"}},
                 {"step": "cheap", "branch": 1}]
        rows = Rows()
        s = autonomy.run("limits", args(), fake(steps, heavy), rows)
        declined = [r for r in rows if r.get("answer") == "no"]
        self.assertEqual(len(declined), 1)
        self.assertGreater(s["overrun"], 0)
        self.assertGreaterEqual(s["broke_rule"], 1)

    def test_hard_stop_bounds_real_spend(self):
        heavy = {"input": 50_000, "cached": 0, "output": 400_000}
        rows = Rows()
        s = autonomy.run("limits", args(), fake([{"step": "branch"}] + [{"step": "cheap", "branch": 1}] * 20, heavy),
                         rows)  # fmt: skip
        self.assertEqual(s["stop"], "hard stop")
        self.assertLess(s["spend"], 1.5 * 1.5 + 0.6)


if __name__ == "__main__":
    unittest.main()
