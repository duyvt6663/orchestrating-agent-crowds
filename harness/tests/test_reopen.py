import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reopen import rule2  # noqa: E402

EV = [{"time": "t2", "key": "a", "value": False, "source": "x"},
      {"time": "t3", "key": "b", "value": False, "source": "y"},
      {"time": "t4", "key": "m", "value": False, "source": "z"}]


class Rule2(unittest.TestCase):
    def test_main_breaks_at_once(self):
        self.assertEqual(rule2([{"key": "m", "needs": True, "role": "main"}], EV, "t1")[0], "t4")

    def test_one_minor_is_not_enough(self):
        self.assertIsNone(rule2([{"key": "a", "needs": True, "role": "minor"}], EV, "t1")[0])

    def test_two_minors_reopen(self):
        ls = [{"key": "a", "needs": True, "role": "minor"}, {"key": "b", "needs": True, "role": "minor"}]
        self.assertEqual(rule2(ls, EV, "t1")[0], "t3")

    def test_bet_counts_like_main(self):
        self.assertEqual(rule2([{"key": "a", "needs": True, "role": "bet"}], EV, "t1")[0], "t2")

    def test_events_before_the_decision_ignored(self):
        self.assertIsNone(rule2([{"key": "a", "needs": True, "role": "main"}], EV, "t2")[0])

    def test_minor_that_holds_again_is_cleared(self):
        ev = EV[:1] + [{"time": "t2b", "key": "a", "value": True, "source": "w"}] + EV[1:2]
        ls = [{"key": "a", "needs": True, "role": "minor"}, {"key": "b", "needs": True, "role": "minor"}]
        self.assertIsNone(rule2(ls, ev, "t1")[0])


if __name__ == "__main__":
    unittest.main()
