"""python3 -m unittest discover -s harness/tests"""

import contextlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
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


class Meta(unittest.TestCase):
    def test_idea_used_avoided(self):
        answer = ("```python\ndef priority(i, b):\n    # IDEA: not this one, it is in the code\n    return b\n```\n"
                  "IDEA: Penalise gaps under 5 so the fresh bin is opened less often.\n"
                  "**USED:** #3, #7\nAVOIDED: #2, #9, #3\n")  # fmt: skip
        meta = evolve.parse_meta(answer, [0, 2, 3, 5])
        self.assertEqual(meta["idea"], "Penalise gaps under 5 so the fresh bin is opened less often.")
        self.assertEqual(meta["used"], [3])  # #7 was not shown
        self.assertEqual(meta["avoided"], [2])  # #9 was not shown; #3 is already USED
        self.assertEqual(sorted(meta["dropped"]), [7, 9])
        self.assertEqual(meta["missing"], [])

    def test_empty_and_missing_lines(self):
        meta = evolve.parse_meta("```python\nx = 1\n```\nIDEA: try it\nUSED:\nAVOIDED: none", [1, 2])
        self.assertEqual((meta["idea"], meta["used"], meta["avoided"], meta["dropped"]), ("try it", [], [], []))
        meta = evolve.parse_meta("```python\nx = 1\n```", [])
        self.assertEqual((meta["idea"], meta["missing"]), (None, ["IDEA", "USED", "AVOIDED"]))
        # The blind arm shows nothing, so any id it names is dropped.
        self.assertEqual(evolve.parse_meta("IDEA: x\nUSED: 4", [])["dropped"], [4])


class DeadEnds(unittest.TestCase):
    ARCHIVE = [
        {"index": 0, "visible": 81.4, "sha256": "a", "code": BEST_FIT, "idea": evolve.BASELINE_IDEA, "improved": True},
        {"index": 1, "visible": 80.0, "sha256": "b", "code": "def priority(i, b):\n    return [1] * len(b)\n",
         "idea": "improver one", "improved": True},
        {"index": 2, "visible": None, "sha256": "c", "code": "SECRET_CRASH_CODE", "idea": "crash idea",
         "error": "exit 1: ZeroDivisionError: division by zero", "improved": False},
        {"index": 3, "visible": 85.0, "sha256": "d", "code": "SECRET_WORSE_CODE", "idea": "worse idea",
         "improved": False},
        {"index": 4, "visible": None, "sha256": None, "code": None, "idea": None, "error": "no python block in the answer",
         "improved": False},
        {"index": 5, "visible": 79.0, "sha256": "e", "code": "def priority(i, b):\n    return [2] * len(b)\n",
         "idea": "improver two", "improved": True},
        {"index": 6, "visible": 90.0, "sha256": "f", "code": "SECRET_OLD_CODE", "idea": "too old to show",
         "improved": False},
    ]  # fmt: skip

    def test_deadends_prompt(self):
        archive = self.ARCHIVE + [{"index": 7, "visible": 82.0, "sha256": "g", "code": "SECRET_TOP_CODE",
                                   "idea": "in the top three", "improved": False}]  # fmt: skip
        # k=4 keeps #5, #1, #0 and #7 in the top; the dead ends are the 2 most recent others: #4 and #6.
        prompt = evolve.build_prompt("TASK", BEST_FIT, 81.4, archive, 4, dead=2)
        self.assertEqual(evolve.shown_ids(archive, 4, 2), [0, 1, 4, 5, 6, 7])
        dead = prompt[prompt.index("=== DEAD ENDS"):prompt.index("=== END DEAD ENDS")]
        self.assertIn("#4 (failed: no code block) IDEA: (no IDEA line)", dead)
        self.assertIn("#6 (score 90.000) IDEA: too old to show", dead)
        self.assertNotIn("SECRET_OLD_CODE", prompt)
        self.assertNotIn("#3", dead)  # only the 2 most recent
        self.assertIn("SECRET_TOP_CODE", prompt)  # a top attempt that never improved shows as a best attempt
        self.assertIn("USED: #a, #b", prompt)

    def test_failures_without_code(self):
        prompt = evolve.build_prompt("TASK", BEST_FIT, 81.4, self.ARCHIVE, 3, dead=4)
        self.assertEqual(evolve.shown_ids(self.ARCHIVE, 3, 4), [0, 1, 2, 3, 4, 5, 6])
        self.assertIn("#2 (failed: crashed (ZeroDivisionError)) IDEA: crash idea", prompt)
        self.assertIn("--- attempt #5 (score 79.000) ---\nIDEA: improver two", prompt)
        for secret in ("SECRET_CRASH_CODE", "SECRET_WORSE_CODE", "SECRET_OLD_CODE", "division by zero"):
            self.assertNotIn(secret, prompt)

    def test_archive_and_blind_show_no_dead_ends(self):
        archive = evolve.build_prompt("TASK", BEST_FIT, 81.4, self.ARCHIVE, 3)
        self.assertNotIn("DEAD ENDS", archive)
        self.assertEqual(evolve.shown_ids(self.ARCHIVE, 3), [0, 1, 5])
        blind = evolve.build_prompt("TASK", BEST_FIT, 81.4, None, 3)
        self.assertIn("IDEA: <one sentence", blind)
        self.assertNotIn("USED", blind)

    def test_retrieve_index_has_no_code_until_asked(self):
        head, tail = evolve.retrieve_prompts("TASK", BEST_FIT, self.ARCHIVE)
        first = head + evolve.PLAN_ASK.format(reads=4)
        for secret in ("SECRET_CRASH_CODE", "SECRET_WORSE_CODE", "SECRET_OLD_CODE"):
            self.assertNotIn(secret, first)
        self.assertIn("#2 (failed: crashed (ZeroDivisionError)) IDEA: crash idea", first)
        self.assertIn("PLAN: <one sentence", first)
        self.assertNotIn("Write a priority.py", first)
        self.assertIn("than the best attempt so far (79.00)", tail)
        self.assertIn("USED: #a, #b", tail)

    def test_parse_plan_keeps_known_ids_up_to_the_limit(self):
        plan, read = evolve.parse_plan("**PLAN:** try harmonic fits\nREAD: #5, #99, 1, #5, #3", {0, 1, 3, 5}, 2)
        self.assertEqual(plan, "try harmonic fits")
        self.assertEqual(read, [5, 1])
        self.assertEqual(evolve.parse_plan("no lines", {1}, 4), ("", []))

    def test_diff_note_is_shorter_than_the_program(self):
        body = "".join(f"    x{i} = {i}\n" for i in range(40))
        best = {"index": 5, "visible": 79.0, "idea": "base", "code": f"def priority(item, bins):\n{body}    return bins\n"}
        other = {"index": 3, "visible": 85.0, "idea": "tweak", "code": best["code"].replace("x7 = 7", "x7 = 70")}
        n = evolve.diff_note(other, best)
        self.assertIn("diff against the best attempt #5", n)
        self.assertIn("+    x7 = 70", n)
        self.assertNotIn("x30 = 30", n)
        self.assertIn("x30 = 30", evolve.diff_note(best, best))  # the best itself in full

    def test_similar_ranks_by_shared_rare_words(self):
        archive = [{"index": i, "idea": idea} for i, idea in enumerate(
            ["best fit on the room", "penalize tiny leftover gaps", "worst fit on the room", "tiny gaps again"])]
        got = [a["index"] for a in evolve.similar(archive, "penalize tiny gaps", 2, skip={3})]
        self.assertEqual(got, [1])  # #3 skipped (already read); fit/room ideas share no word with the plan


class Credit(unittest.TestCase):
    def test_hand_built_log(self):
        base = {"run": "d1", "arm": "baseline", "index": 0, "visible": 80.0, "hidden": 82.0}
        rows = [
            # A dead end that cites nothing.
            {"index": 1, "visible": 82.0, "hidden": 83.0, "shown": [0], "used": [], "avoided": [], "idea": "worse"},
            # A failure: also a dead end, no outcome.
            {"index": 2, "visible": None, "hidden": None, "shown": [0, 1], "used": [], "avoided": [], "idea": "crash"},
            # Lowers the best by 10: keeps 5, passes 2.5 to #0 (USED) and 2.5 to the dead end #1 (AVOIDED).
            {"index": 3, "visible": 70.0, "hidden": 71.0, "shown": [0, 1, 2], "used": [0], "avoided": [1],
             "idea": "big win"},
            # Lowers it by 4: keeps 2, passes 1 to #3 and 1 to the dead end #2; #7 was never shown and is ignored.
            {"index": 4, "visible": 66.0, "hidden": 67.0, "shown": [0, 1, 2, 3], "used": [3, 7], "avoided": [2],
             "idea": "small win"},
        ]  # fmt: skip
        c = evolve.credit_of(base, rows)
        got = {i: round(a["credit"], 6) for i, a in c["attempts"].items()}
        self.assertEqual(got, {0: 2.5, 1: 2.5, 2: 1.0, 3: 6.0, 4: 2.0})
        self.assertEqual(c["outcome"], {1: 0.0, 2: 0.0, 3: 10.0, 4: 4.0})
        self.assertEqual({i for i, a in c["attempts"].items() if a["dead"]}, {1, 2})
        self.assertAlmostEqual(c["avoided"], 3.5)
        self.assertAlmostEqual(sum(got.values()), 80.0 - 66.0)  # credit is conserved
        self.assertEqual(c["group"], {1: "cites nothing", 2: "cites nothing", 3: "cites a dead end",
                                      4: "cites a dead end"})  # fmt: skip
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp, "log.jsonl")
            log.write_text("\n".join(json.dumps({"run": "d1", "arm": "deadends", **r}) for r in rows) + "\n"
                           + json.dumps(base) + "\n")  # fmt: skip
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                evolve.credit([log])
        text = out.getvalue()
        self.assertIn("run d1 arm deadends: total 14.00, dead 25.0%, avoided 25.0%; 2 dead ends of 4", text)
        self.assertIn("#3      6.00 (outcome 10.00)  big win", text)
        self.assertIn("cites a dead end:   2 attempts, mean hidden 69.00 over 2 scored", text)
        self.assertIn("cites nothing:   2 attempts, mean hidden 83.00 over 1 scored", text)


class Summary(unittest.TestCase):
    def test_three_arms(self):
        def arm(name, scores, tok):
            return [{"run": "d1", "arm": name, "index": i, "visible": v, "hidden": v + 1, "hidden_shift": 10.0,
                     "tokens": {"input": tok, "output": 0}} for i, v in enumerate(scores, 1)]  # fmt: skip

        base = {"run": "d1", "arm": "baseline", "index": 0, "visible": 80.0, "hidden": 81.0, "hidden_shift": 10.0}
        rows = [base, *arm("blind", [85, 79], 100), *arm("archive", [70, 60], 300), *arm("deadends", [75, 50], 200)]
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp, "log.jsonl")
            log.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                evolve.summary([log])
        text = out.getvalue()
        # Equal calls: blind 80 hidden, archive 61, deadends 51.
        self.assertIn("blind minus archive at equal calls: mean +19.00", text)
        self.assertIn("archive minus deadends at equal calls: mean +10.00", text)
        # Equal tokens, archive vs deadends: budget 400 (deadends' total), archive gets only its first call (71).
        self.assertIn("archive minus deadends at equal tokens: mean +20.00", text)
        # blind vs deadends: budget 200, deadends gets its first call (76) against blind's 80.
        self.assertIn("blind minus deadends at equal tokens: mean +4.00", text)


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
