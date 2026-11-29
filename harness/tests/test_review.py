"""harness/review.py: parsing reviewer answers and the label-free aggregations.

    python3 -m unittest discover -s harness/tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import review  # noqa: E402


def unit(*votes: tuple[str, int, float, float | None]) -> list[dict]:
    return [{"reviewer": r, "vote": v, "conf": c, "pred": p} for r, v, c, p in votes]


class ParseReview(unittest.TestCase):
    def test_reads_json_wrapped_in_prose_and_strips_versions(self) -> None:
        out = 'Here it is:\n```json\n{"decision": "reject", "confidence": 0.8, "others_accept": 0.2, ' \
              '"citations": [{"id": "2501.01234v2", "verdict": "misattributed"}]}\n```'
        r = review.parse_review(out)
        self.assertEqual(r["decision"], "reject")
        self.assertEqual(r["citations"], {"2501.01234": "misattributed"})

    def test_anything_else_is_none(self) -> None:
        for out in ("", "accept", '{"decision": "maybe"}', "{not json}"):
            self.assertIsNone(review.parse_review(out), out)


class Aggregate(unittest.TestCase):
    def test_majority_confidence_and_surprisingly_popular(self) -> None:
        # 2 of 3 accept, but everyone expected 90% to accept: the surprisingly popular answer is reject.
        units = {"p": unit(("a", 1, 0.6, 0.9), ("b", 1, 0.6, 0.9), ("c", 0, 1.0, 0.9))}
        res = review.aggregate(units)
        self.assertEqual(res["majority"]["p"], 1)
        self.assertEqual(res["confidence"]["p"], 1)  # 0.6 + 0.6 - 1.0 = 0.2 > 0
        heavy = {"p": unit(("a", 1, 0.5, None), ("b", 1, 0.5, None), ("c", 0, 1.0, None), ("d", 0, 0.5, None))}
        self.assertEqual(review.aggregate(heavy)["confidence"]["p"], 0)  # 1.0 - 1.5 < 0
        self.assertEqual(res["surprisingly_popular"]["p"], 0)

    def test_dawid_skene_trusts_the_reviewers_who_agree(self) -> None:
        # a, b, c agree on 6 items; d is always the opposite. On a 2-2 split item, DS sides with the reliable ones.
        votes = {f"i{k}": {"a": k % 2, "b": k % 2, "c": k % 2, "d": 1 - k % 2} for k in range(6)}
        votes["split"] = {"a": 1, "b": 1, "c": 0, "d": 0}
        post = review.dawid_skene(votes)
        self.assertGreater(post["split"], 0.5)
        self.assertGreater(post["i1"], 0.9)
        self.assertLess(post["i0"], 0.1)

    def test_colluders_accept_everything(self) -> None:
        reviews = [{"reviewer": "a", "proposal": "p", "cites": ["1"],
                    "review": {"decision": "reject", "confidence": 0.9, "others_accept": 0.1,
                               "citations": {"1": "misattributed"}}}]
        u = review.units_from(reviews, "proposal", {"a"})["p"][0]
        self.assertEqual((u["vote"], u["conf"], u["pred"]), (1, 1.0, 1.0))
        c = review.units_from(reviews, "citation", {"a"})["p|1"][0]
        self.assertEqual(c["vote"], 0)


class FullText(unittest.TestCase):
    def test_html_reader_keeps_paragraphs_and_drops_scripts_and_references(self) -> None:
        p = review._Text()
        p.feed("<html><script>var x=1</script><h2>Intro</h2><p>Errors are correlated.</p><p>Second.</p>"
               '<section class="ltx_bibliography"><p>[1] Some reference</p></section></html>')
        text = "".join(p.parts)
        self.assertIn("Errors are correlated.", text)
        self.assertNotIn("var x", text)
        self.assertNotIn("Some reference", text)

    def test_passages_prefer_the_chunk_with_the_cited_number(self) -> None:
        filler = "\n\n".join(f"Paragraph {i} discusses unrelated background on training data." for i in range(40))
        paper = filler + "\n\nEvolution beats sampling by 5% or less on 12 of 15 task-method pairs.\n\n" + filler
        ps = review.passages(paper, "the summary says evolution beats independent sampling on 9 of 15 pairs", k=1)
        self.assertIn("12 of 15", ps[0])

    def test_citing_context_finds_every_mention(self) -> None:
        text = "First claim (arXiv 2501.01234). Later: see 2501.01234v2 again; not 12501.012345 or 2501.012345."
        self.assertEqual(review.citing_context(text, "2501.01234", width=5).count(" ... "), 1)  # two snippets


if __name__ == "__main__":
    unittest.main()
