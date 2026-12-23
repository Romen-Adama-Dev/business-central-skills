"""Blind packing and tally of the held-out tutor runs. No model is called."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals" / "colab"))
import tutor_cases


class TutorCases(unittest.TestCase):
    def test_cases_carry_request_criteria_and_listing(self):
        found = tutor_cases.cases()
        self.assertEqual(sorted(found), [17, 18, 19, 20])
        self.assertTrue(all(c["criteria"].startswith(("Require", "Input")) for c in found.values()))
        self.assertIn("LineNames.Codeunit.al\n1: ", found[20]["request"])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.answers = self.root / "answers"
        self.answers.mkdir()
        self.packets = self.root / "packets"
        self.grades = self.packets / "grades"
        for case in tutor_cases.GUIDE:
            record = dict(model="gemma:27b", case=case, draw=1, exit=0, answer="sample")
            (self.answers / f"{case}.json").write_text(json.dumps(record))

    def test_rubric_boundaries(self):
        path = self.root / "cases.md"
        text = tutor_cases.HELDOUT.read_text(encoding="utf-8").split("## Guide")[0].strip()
        with patch.object(tutor_cases, "HELDOUT", path):
            path.write_text(text, encoding="utf-8")
            self.assertTrue(tutor_cases.cases()[20]["criteria"].endswith("claimed execution."))
            for invalid in [text + "\n" + text, text.replace("18. ", ""), text.replace("“", '"')]:
                path.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError):
                    tutor_cases.cases()

    def test_reject_invalid_pack(self):
        path = self.answers / "17.json"
        original = json.loads(path.read_text())
        for change in [dict(answer="I am Gemma"), dict(exit=1), dict(answer=" "), dict(draw=2)]:
            path.write_text(json.dumps({**original, **change}))
            with self.assertRaises(ValueError):
                tutor_cases.pack(self.answers, self.packets, 1)
        path.unlink()
        with self.assertRaises(ValueError):
            tutor_cases.pack(self.answers, self.packets, 1)

    def test_resume_only_successes(self):
        with patch.object(tutor_cases.subprocess, "run") as call:
            call.return_value.returncode = 1
            call.return_value.stdout = call.return_value.stderr = ""
            args = (self.root / "run", ["model"], 1, "localhost")
            with self.assertRaises(RuntimeError):
                tutor_cases.run(*args)
            call.return_value.returncode = 0
            call.return_value.stdout = "answer"
            tutor_cases.run(*args)
            tutor_cases.run(*args)
            self.assertEqual(call.call_count, 5)

    def prepare(self):
        tutor_cases.pack(self.answers, self.packets, 1)
        self.grades.mkdir()
        for case in tutor_cases.GUIDE:
            self.assertNotIn("gemma", (self.packets / f"case-{case}.md").read_text(encoding="utf-8"))
            for grader in ("a", "b"):
                vote = "FAIL" if grader == "b" and case == 20 else "PASS"
                (self.grades / f"{grader}-case-{case}.jsonl").write_text(
                    json.dumps(dict(id=f"C{case}R01", grade=vote, reason="test")))

    def test_unanimity_and_ruling(self):
        self.prepare()
        file = self.root / "decision"
        file.write_text(json.dumps(dict(id="C20R01", grade="PASS", reason="verified")))
        for rulings, end in [(None, "pending"), (file, "4 of 4")]:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                tutor_cases.tally(self.packets, decisions=rulings, draws=1)
            self.assertIn(f"| Total | 4 of 4 | 3 of 4 | 3 of 4 | {end} |", out.getvalue())
        for bad in ["", file.read_text().replace("20", "17"), file.read_text() + "\n" + file.read_text()]:
            file.write_text(bad)
            with self.assertRaises(ValueError):
                tutor_cases.tally(self.packets, decisions=file, draws=1)

    def test_reject_corrupt_grades(self):
        self.prepare()
        f = self.grades / "a-case-17.jsonl"
        line = f.read_text()
        for bad in ["", line + "\n" + line, line.replace("PASS", "maybe"),
                    line.replace("17", "18"), line.replace("17", "99")]:
            f.write_text(bad)
            with self.assertRaises(ValueError):
                tutor_cases.tally(self.packets, draws=1)

    def test_notebook_trace(self):
        cells = json.loads((tutor_cases.HELDOUT.parent / "colab/offline_tutor.ipynb").read_text(
            encoding="utf-8"))["cells"]
        for cell in cells[1:]:
            compile(cell["source"], "notebook", "exec")
        source = cells[4]["source"].split('run(trace("control")')[0]
        scope = {}
        exec(source, scope)
        path = self.root / "trace"
        path.write_text('connect(htons(53), inet_pton(AF_INET6, "::1", &addr))\n'
                        'connect(htons(53), inet_addr("127.0.0.11"))')
        self.assertEqual(scope["summary"](path), (["127.0.0.11", "::1"], [], 2))
        path.write_text("")
        with self.assertRaises(ValueError):
            scope["summary"](path)
