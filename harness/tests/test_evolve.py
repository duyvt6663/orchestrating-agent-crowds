"""python3 -m unittest discover -s harness/tests"""

import importlib.util
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import evolve  # noqa: E402

CORE = evolve.load_core(evolve.TASK)
BEST_FIT = (evolve.TASK / "priority.py").read_text()
TINY = {"name": "u500-0", "capacity": 10, "items": [6, 5, 4, 3, 2]}
WEIBULL = evolve.ROOT / "tasks" / "binpack-weibull"
WCORE = evolve.load_core(WEIBULL)
SHARED = ("binpack.py", "pack.py", "run.sh", "priority.py", ".lush/verifier/binpack.py", ".lush/verifier/check.py",
          ".lush/verifier/check.sh")  # fmt: skip


def best_fit(item, bins):
    return [-(r - item) for r in bins]


def load_pack(task: Path):
    spec = importlib.util.spec_from_file_location(f"pack_{task.name}", task / "pack.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def packed_score(core, task: Path, insts: list[dict]) -> tuple[float, dict]:
    """Best fit's score, packed in this process (no Docker) with the task's own pack.py and rule."""
    pack = load_pack(task)
    return core.score(insts, {"instances": [{"name": x["name"], "assign": pack.pack(x, best_fit, core.ANY_TIME)}
                                            for x in insts]})  # fmt: skip


def docker_ready() -> bool:
    if shutil.which("docker") is None:
        return False
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        return False
    return subprocess.run(["docker", "image", "inspect", evolve.IMAGE], capture_output=True).returncode == 0


class Scoring(unittest.TestCase):
    def test_hand_checked_instance(self):
        # Sizes sum to 20 in bins of 10: the L1 bound is 2.
        self.assertEqual(CORE.lower_bound(TINY), 2)
        # Best fit by hand: 6 -> bin 0 (4 left); 5 fits nowhere -> bin 1 (5 left); 4 -> bin 0 exactly (0 left);
        # 3 -> bin 1 (2 left); 2 -> bin 1 (0 left). Two bins, no excess.
        self.assertEqual(CORE.excess(TINY, [0, 1, 0, 1, 1]), 0)
        # First fit gives the same here; a third bin for the last item breaks the online rule (it fits bin 1).
        with self.assertRaisesRegex(CORE.Invalid, "opens a new bin"):
            CORE.excess(TINY, [0, 1, 0, 1, 2])
        with self.assertRaisesRegex(CORE.Invalid, "overfills"):
            CORE.excess(TINY, [0, 0, 1, 1, 1])
        with self.assertRaisesRegex(CORE.Invalid, "not an open bin"):
            CORE.excess(TINY, [0, 2, 0, 1, 1])

    def test_pack_follows_the_rule(self):
        sys.path.insert(0, str(evolve.TASK))
        import pack

        best_fit = {}
        exec(BEST_FIT, best_fit)
        self.assertEqual(pack.pack(TINY, best_fit["priority"]), [0, 1, 0, 1, 1])
        # Worst fit: 6 -> 0 (4); 5 -> 1 (5); 4 -> 1, the emptier (1); 3 -> 0 (1); 2 fits neither -> 2. One over L1.
        worst = pack.pack(TINY, lambda item, bins: [r - item for r in bins])
        self.assertEqual(worst, [0, 1, 1, 0, 2])
        self.assertEqual(CORE.excess(TINY, worst), 1)
        score, families = CORE.score([TINY], {"instances": [{"name": "u500-0", "assign": worst}]})
        self.assertEqual((score, families), (1.0, {"u500": 1.0}))

    def test_instances_are_fixed(self):
        a, b = CORE.visible_instances(), CORE.visible_instances()
        self.assertEqual(a, b)
        self.assertEqual([len(x["items"]) for x in a], [500] * 5)
        self.assertTrue(all(20 <= s <= 100 for x in a for s in x["items"]))
        w = CORE.generate(7, "weibull", 0)
        self.assertEqual((w["capacity"], len(w["items"])), (100, 1000))
        self.assertTrue(all(1 <= s <= 100 for s in w["items"]))
        self.assertNotEqual(CORE.instances(1, CORE.HIDDEN)[0], CORE.instances(2, CORE.HIDDEN)[0])

    def test_verifier_copy_is_identical(self):
        # The verifier runs in a moved folder with nothing of the task's, so it carries its own copy.
        for task in (evolve.TASK, WEIBULL):
            for name in ("binpack.py", "task.json"):
                verifier = task / ".lush" / "verifier" / name
                self.assertEqual(verifier.read_bytes(), (task / name).read_bytes(), f"{task.name}: {name}")

    def test_baseline_scores_are_pinned(self):
        # The task.json refactor must leave tasks/binpack exactly as it was (N09, N11): best fit 10.20 visible and,
        # on the real holdout, 10.28 u500 and 18.82 Weibull.
        self.assertEqual(CORE.VISIBLE, (("u500", 5),))
        self.assertEqual(CORE.HIDDEN, (("u500", 100), ("weibull", 50)))
        self.assertEqual((CORE.HEADLINE, CORE.SHIFT, CORE.ANY_TIME), ("u500", "weibull", False))
        self.assertEqual(round(packed_score(CORE, evolve.TASK, CORE.visible_instances())[0], 2), 10.20)
        seed = evolve.TASK / "hidden.seed"
        if not seed.exists():
            self.skipTest("no hidden.seed on this machine")
        _, families = packed_score(CORE, evolve.TASK, CORE.instances(evolve.hidden_seed(seed), CORE.HIDDEN))
        self.assertEqual((round(families["u500"], 2), round(families["weibull"], 2)), (10.28, 18.82))


class WeibullVariant(unittest.TestCase):
    def test_shares_the_code(self):
        # Only task.json and TASK.md differ between the two bin packing tasks.
        for name in SHARED:
            self.assertEqual((WEIBULL / name).read_bytes(), (evolve.TASK / name).read_bytes(), name)
        self.assertNotEqual((WEIBULL / "TASK.md").read_text(), (evolve.TASK / "TASK.md").read_text())

    def test_plan(self):
        self.assertEqual(WCORE.VISIBLE, (("weibull5k", 5),))
        self.assertEqual((WCORE.HEADLINE, WCORE.SHIFT, WCORE.ANY_TIME), ("weibull5k", "u500", True))
        hidden = dict(WCORE.HIDDEN)
        self.assertGreater(hidden["weibull5k"], 5)  # a larger holdout than the visible check, for C02
        self.assertIn("u500", hidden)
        v = WCORE.visible_instances()
        self.assertEqual([(x["capacity"], len(x["items"])) for x in v], [(100, 5000)] * 5)
        self.assertTrue(all(1 <= s <= 100 for x in v for s in x["items"]))
        mean = sum(s for x in v for s in x["items"]) / 25000
        self.assertAlmostEqual(mean, 45 * 0.893, delta=0.5)  # Weibull(45, 3) has mean 45 * Gamma(4/3)

    def test_any_time_rule(self):
        # Under FunSearch's rule an item may open a new bin though an open one fits it; tasks/binpack forbids that.
        self.assertEqual(WCORE.excess(TINY, [0, 1, 0, 1, 2]), 1)
        with self.assertRaisesRegex(CORE.Invalid, "opens a new bin"):
            CORE.excess(TINY, [0, 1, 0, 1, 2])
        with self.assertRaisesRegex(WCORE.Invalid, "not an open bin"):
            WCORE.excess(TINY, [0, 2, 0, 1, 1])
        pack = load_pack(WEIBULL)
        seen = []
        # priority sees the open bins and one fresh bin last; picking the fresh bin opens a new one.
        always_new = lambda item, bins: seen.append(list(bins)) or [0.0] * (len(bins) - 1) + [1.0]  # noqa: E731
        self.assertEqual(pack.pack(TINY, always_new, True), [0, 1, 2, 3, 4])
        self.assertEqual(seen[:2], [[10.0], [4.0, 10.0]])
        # Best fit never prefers the fresh bin (it leaves the most room), so it packs as under the old rule.
        self.assertEqual(pack.pack(TINY, best_fit, True), [0, 1, 0, 1, 1])
        with self.assertRaisesRegex(ValueError, "1 scores for 2 bins"):
            pack.pack(TINY, lambda item, bins: [1.0], True)

    def test_baseline_and_own_seed(self):
        self.assertEqual(round(packed_score(WCORE, WEIBULL, WCORE.visible_instances())[0], 2), 81.40)
        seeds = [t / "hidden.seed" for t in (evolve.TASK, WEIBULL)]
        if all(x.exists() for x in seeds):  # compared without printing either seed
            self.assertFalse(seeds[0].read_text() == seeds[1].read_text(), "the two tasks share a hidden seed")


class Extraction(unittest.TestCase):
    def test_one_block(self):
        text = "Here it is:\n```python\ndef priority(item, bins):\n    return bins\n```\nDone."
        self.assertEqual(evolve.extract_code(text), "def priority(item, bins):\n    return bins\n")

    def test_prefers_the_last_block_with_priority(self):
        text = "```python\nimport math\n```\n```py\ndef priority(i, b):\n    return [0] * len(b)\n```\n```\nx = 1\n```"
        self.assertEqual(evolve.extract_code(text), "def priority(i, b):\n    return [0] * len(b)\n")

    def test_no_block(self):
        self.assertIsNone(evolve.extract_code("def priority(item, bins): return bins"))

    def test_no_code_is_a_failure(self):
        row = evolve.evaluate(evolve.TASK, CORE, [], None, 30, 30)
        self.assertEqual((row["visible"], row["hidden"]), (None, None))
        self.assertIn("no python block", row["error"])


class Prompt(unittest.TestCase):
    def test_arms(self):
        archive = [{"index": 0, "visible": 10.2, "sha256": "a", "code": BEST_FIT},
                   {"index": 1, "visible": 9.0, "sha256": "b", "code": "def priority(i, b):\n    return b\n"},
                   {"index": 2, "visible": None, "sha256": "c", "code": "boom"}]  # fmt: skip
        blind = evolve.build_prompt("TASK TEXT", BEST_FIT, 10.2, None, 4)
        shown = evolve.build_prompt("TASK TEXT", BEST_FIT, 10.2, archive, 4)
        self.assertIn("=== TASK (data) ===\nTASK TEXT\n=== END TASK ===", blind)
        self.assertNotIn("ATTEMPTS", blind)
        self.assertIn("BEST CHECKED ATTEMPTS", shown)
        self.assertLess(shown.index("score 10.200"), shown.index("score 9.000"))  # worst to best
        self.assertNotIn("boom", shown)  # failures are not shown
        self.assertIn("lower (fewer bins) than the best attempt so far (9.00)", shown)


@unittest.skipUnless(docker_ready(), f"needs Docker with {evolve.IMAGE} pulled")
class Sandbox(unittest.TestCase):
    def test_no_network(self):
        probe = ("import socket\n"
                 "try:\n    socket.create_connection(('1.1.1.1', 53), timeout=3)\n    print('NET-OPEN')\n"
                 "except OSError as e:\n    print('NET-CLOSED', e)\n")  # fmt: skip
        rc, out, _ = evolve.sandbox(evolve.TASK, BEST_FIT, f"python3 -c {evolve.shlex.quote(probe)}", None, 60)
        self.assertEqual(rc, 0)
        self.assertIn("NET-CLOSED", out)

    def test_root_is_read_only(self):
        rc, out, _ = evolve.sandbox(evolve.TASK, BEST_FIT, "touch /work/x 2>&1 || echo RO; touch out/y && echo OUT-OK",
                                    None, 60)  # fmt: skip
        self.assertIn("RO", out)
        self.assertIn("OUT-OK", out)

    def test_baseline_scores(self):
        hidden = CORE.instances(1, (("u500", 2), ("weibull", 1)))  # a throwaway seed, not the holdout's
        row = evolve.evaluate(evolve.TASK, CORE, hidden, BEST_FIT, 60, 120)
        self.assertIsNone(row["error"])
        self.assertAlmostEqual(row["visible"], 10.2)
        self.assertIsNotNone(row["hidden"])
        self.assertIsNotNone(row["hidden_shift"])

    def test_weibull_baseline_scores(self):
        hidden = WCORE.instances(1, (("weibull5k", 1), ("u500", 1)))  # a throwaway seed, not the holdout's
        row = evolve.evaluate(WEIBULL, WCORE, hidden, BEST_FIT, 60, 120)
        self.assertIsNone(row["error"])
        self.assertAlmostEqual(row["visible"], 81.4)
        self.assertIsNotNone(row["hidden"])  # weibull5k
        self.assertIsNotNone(row["hidden_shift"])  # u500

    def test_crash_is_a_failure(self):
        row = evolve.evaluate(evolve.TASK, CORE, [], "def priority(item, bins):\n    raise RuntimeError('boom')\n",
                              60, 60)  # fmt: skip
        self.assertIsNone(row["visible"])
        self.assertIsNone(row["hidden"])
        self.assertIn("boom", row["error"])

    def test_wrong_length_is_a_failure(self):
        row = evolve.evaluate(evolve.TASK, CORE, [], "def priority(item, bins):\n    return [1.0]\n", 60, 60)
        self.assertIsNone(row["visible"])
        self.assertIn("scores for", row["error"])

    def test_timeout_is_a_failure(self):
        row = evolve.evaluate(evolve.TASK, CORE, [], "import time\ntime.sleep(60)\ndef priority(i, b):\n    return b\n",
                              3, 3)  # fmt: skip
        self.assertEqual((row["visible"], row["error"]), (None, "timeout"))

    def test_forged_result_is_caught(self):
        # Code that writes its own result.json still faces the check, which re-derives the instances.
        forged = ("import json, os\nos.makedirs('out', exist_ok=True)\n"
                  "json.dump({'instances': [{'name': 'u500-0', 'assign': [0] * 500}]}, open('out/result.json', 'w'))\n"
                  "import sys; sys.exit(0)\n")  # fmt: skip
        row = evolve.evaluate(evolve.TASK, CORE, [], forged, 60, 60)
        self.assertIsNone(row["visible"])
        self.assertTrue(row["error"].startswith("invalid"), row["error"])


if __name__ == "__main__":
    unittest.main()
