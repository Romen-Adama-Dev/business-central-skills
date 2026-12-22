"""Checks with synthetic symbols. No Docker or external client calls."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/business-central/scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT / "tools"))
import check_release
import doctor
import run


class DailyUse(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def test_release_detects_removed_field_and_var_change(self):
        contract = {"table Sample": {"Fields": ["Size"], "Methods": ["TrySize"]}}
        parameter = {"Name": "Amount", "TypeDefinition": {"Name": "Integer"}}
        table = {"Name": "Sample", "Id": 50100, "Fields": [{"Name": "Size", "Id": 1}],
                 "Methods": [{"Name": "TrySize", "Parameters": [parameter]}]}

        def read():
            with zipfile.ZipFile(self.folder / "Sample.app", "w") as archive:
                archive.writestr("SymbolReference.json", json.dumps({"Name": "Lab", "Tables": [table]}))
            return check_release.snapshot(self.folder, contract)

        old = read()
        parameter["IsVar"] = True
        table["Fields"].clear()
        new = read()
        self.assertIsNone(new["table Sample/Fields/Size"])
        self.assertIsNotNone(old["table Sample/Fields/Size"])
        self.assertNotEqual(old["table Sample/Methods/TrySize"], new["table Sample/Methods/TrySize"])
        self.assertEqual(old["table Sample"], new["table Sample"])

    def test_doctor_does_not_accept_broken_archive(self):
        (self.folder / "Bad.app").write_bytes(b"invalid")
        with patch.object(doctor.build, "buscar_alc", side_effect=doctor.build.Entorno()), \
                patch.object(doctor.build, "buscar_dotnet", side_effect=doctor.build.Entorno()), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(doctor.main(["--symbols", str(self.folder)]), 2)
        for word in ("MISSING AL compiler", "MISSING .NET", "MISSING symbols", "Windows", "macOS", "Linux"):
            self.assertIn(word, output.getvalue())

    def test_candidate_is_compared_to_previous_even_when_saving(self):
        baseline = self.folder / "before.json"
        baseline.write_text('{"table Sample":"old"}', encoding="utf-8")
        candidate = self.folder / "candidate.json"
        (self.folder / "Mock.app").touch()
        args = ["check_release.py", "--symbols", str(self.folder), "--baseline", str(baseline),
                "--save", str(candidate)]
        with patch.object(sys, "argv", args), patch.object(check_release, "snapshot",
                return_value={"table Sample": "new"}), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(check_release.main(), 1)
            self.assertIn("CHANGED table Sample", output.getvalue())
        self.assertEqual(json.loads(candidate.read_text())["table Sample"], "new")
        self.assertEqual(json.loads(baseline.read_text())["table Sample"], "old")

    def test_all_prompts(self):
        for case in range(1, 21):
            request = run.prompt(case, False).split("Request: ")[-1]
            self.assertTrue(request.strip())
            for guides in run.ALL_GUIDES.values():
                prompt = run.prompt(case, True, guides=guides)
                self.assertEqual(prompt.split("Request: ")[-1], request)
                self.assertNotIn("Require distinct ledger reporting", prompt)
                self.assertNotIn("Fail persistent default edits", prompt)
                self.assertNotIn("Require all of", prompt)

    def test_v04_gets_its_own_report_and_localization_guides(self):
        for case, title in ((15, "one run"), (16, "España")):
            self.assertIn(title, run.prompt(case, True, guides=run.ALL_GUIDES["v0.4"]))

    @unittest.skipUnless(os.name == "nt", "Windows PowerShell guard")
    def test_local_runner_rejects_nonlocal_targets(self):
        for name, override, reason in [
            ("https://example.invalid", "", "No URLs"),
            ("lab", "tcp://example.invalid", "Docker overrides"),
            ("lab", "", "absolute local"),
        ]:
            env = dict(os.environ, DOCKER_CONTEXT="", DOCKER_TLS_VERIFY="", DOCKER_HOST=override)
            result = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "RemoteSigned",
                                     "-File", str(ROOT / "examples/local-tests/local-tests.ps1"), "-Container", name,
                                     "-App", "absent", "-Tests", "absent", "-TestAppId",
                                     "00000000-0000-0000-0000-000000000001"],
                                    capture_output=True, env=env, timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(reason.encode(), result.stderr.replace(b"\r\n", b" "))
