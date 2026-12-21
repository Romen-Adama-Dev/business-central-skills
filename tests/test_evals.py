"""Offline checks for the matched evaluation. Never start a model client."""
import json
from pathlib import Path
import sys
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
import run


class EvaluationIntegrity(unittest.TestCase):
    def test_six_independent_targets(self):
        fixtures = EVALS / "fixtures"
        key = json.loads(run.read(fixtures / "expected.json"))
        self.assertEqual(len(key), 6)
        self.assertEqual(len({entry["file"] for entry in key}), 6)
        self.assertEqual(len({entry["rule"] for entry in key}), 6)
        for entry in key:
            lines = run.read(fixtures / entry["file"]).splitlines()
            self.assertGreater(entry["line"], 0)
            self.assertIn(entry["anchor"], lines[entry["line"] - 1])
            self.assertTrue(entry["finding"])

    def test_matched_inputs(self):
        for case in range(1, 13):
            with self.subTest(case=case):
                baseline = run.prompt(case, False)
                treatment = run.prompt(case, True)
                self.assertEqual(baseline.split("Request: ")[-1], treatment.split("Request: ")[-1])
                self.assertNotIn("name: business-central", baseline)
                self.assertIn("name: business-central", treatment)
                for text in (baseline, treatment):
                    self.assertNotIn("expected.json", text)
                    self.assertNotIn("LAB02", text)
                    self.assertNotIn("Expected evidence", text)

    def test_fixture_is_numbered_and_test_app_excluded(self):
        prompt = run.prompt(12, False)
        for path in run.APP.glob("*.al"):
            self.assertIn(run.listing(path), prompt)
        self.assertNotIn("ParcelChecks.Codeunit.al", prompt)
        self.assertNotIn("PTE0008", prompt)
