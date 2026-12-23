"""Blind packing and tally of the held-out tutor runs. No model is called."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals" / "colab"))
import tutor_cases


class TutorCases(unittest.TestCase):
    def test_cases_carry_request_criteria_and_listing(self):
        found = tutor_cases.cases()
        self.assertEqual(sorted(found), [17, 18, 19, 20])
        self.assertTrue(all(c["criteria"].startswith(("Require", "Input")) for c in found.values()))
        self.assertIn("LineNames.Codeunit.al\n1: ", found[20]["request"])

    def test_pack_hides_the_model_and_tally_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            answers, packets = Path(tmp, "a"), Path(tmp, "p")
            answers.mkdir()
            for case in (17, 18, 19, 20):
                for model in ("qwen:32b", "gemma:27b"):
                    Path(answers, f"{model[:4]}-{case}.json").write_text(json.dumps(
                        {"model": model, "case": case, "draw": 1, "exit": 0, "answer": f"answer {case}"}))
            with contextlib.redirect_stdout(io.StringIO()):
                tutor_cases.pack(answers, packets)
            text = Path(packets, "case-17.md").read_text(encoding="utf-8")
            self.assertNotIn("qwen", text)
            self.assertIn("## Criteria", text)
            key = json.loads(Path(packets, "key.json").read_text())
            Path(packets, "grades").mkdir()
            for grader, verdict in (("a", "PASS"), ("b", "FAIL")):
                lines = [json.dumps({"id": i, "grade": verdict, "reason": "-"}) for i in key]
                Path(packets, "grades", f"{grader}-case-all.jsonl").write_text("\n".join(lines))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                tutor_cases.tally(packets)
            self.assertIn("| qwen:32b | 17 | 1 of 1 | 0 of 1 |", out.getvalue())
            self.assertIn("Disagreements to settle by hand: C", out.getvalue())


if __name__ == "__main__":
    unittest.main()
