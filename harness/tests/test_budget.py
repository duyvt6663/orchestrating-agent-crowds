"""harness/budget.py: the cost gate on the Claude subscription.

    python3 -m unittest discover -s harness/tests
"""

import io
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import budget  # noqa: E402


class Gate(unittest.TestCase):
    def test_which_models_are_costly(self) -> None:
        self.assertEqual(budget.costly_model("sonnet"), "sonnet")
        self.assertEqual(budget.costly_model("env -u X claude -p --model opus --tools ''"), "opus")
        self.assertEqual(budget.costly_model("codex exec --skip-git-repo-check -"), "codex")
        for cheap in ("haiku", "env -u X claude -p --model haiku", "dsh --profile headless -", "deepseek"):
            self.assertIsNone(budget.costly_model(cheap), cheap)

    def test_openai_api_runs_gate_by_dollars(self) -> None:
        cmd = "python3 /x/harness/oai.py --model gpt-6.2-astra"
        self.assertEqual(budget.costly_model(cmd), "gpt-6.2-astra")
        budget.gate({"gpt-6.2-astra": 46}, approved=False)  # ~$8
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            budget.gate({"gpt-6.2-astra": 450}, approved=False)

    def test_small_or_cheap_runs_pass(self) -> None:
        budget.gate({"sonnet": 20}, approved=False)
        budget.gate({}, approved=False)

    def test_a_large_costly_run_stops_with_an_estimate_unless_approved(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as stop:
            budget.gate({"sonnet": 450}, approved=False)
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("450 calls", err.getvalue())
        with redirect_stderr(io.StringIO()):
            budget.gate({"sonnet": 450}, approved=True)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            budget.gate({"codex": 46}, approved=False)  # 46 Codex reviews would drain the ChatGPT plan


if __name__ == "__main__":
    unittest.main()
