import contextlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/business-central/scripts"))
import al_compilar
import al_simbolos
import al_ids


class Regression(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root / ".alpackages"
        self.cache.mkdir()
        (self.root / "app.json").write_text(json.dumps({"name": "Demo", "idRanges": [{"from": 1, "to": 1}]}))
        with zipfile.ZipFile(self.cache / "demo.app", "w") as z:
            z.writestr("SymbolReference.json", json.dumps({
                "Name": "Demo", "Tables": [{"Name": "Contact", "Id": 5050}],
                "TableExtensions": [{"Name": "Extra", "TargetObject": "#" + "a"*32 + "#Contact",
                                     "Fields": [{"Name": "Sample Test", "Id": 50123}]}]}))
        output = contextlib.redirect_stdout(io.StringIO())
        self.out = output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_extension(self):
        args = ["campos", "Contact", "Sample", "--simbolos", str(self.cache)]
        self.assertEqual(al_simbolos.main(args), 0)
        self.assertIn("50123", self.out.getvalue())
        args[2] = "Missing"
        self.assertEqual(al_simbolos.main(args), 1)

    def test_insufficient_ids(self):
        self.assertEqual(al_ids.main([str(self.root), "--siguiente", "table", "--cuantos", "2"]), 1)

    def test_stale_package(self):
        (self.root / "old.app").touch()
        with (
            patch.object(al_compilar, "buscar_alc", return_value=Path("alc.exe")),
            patch.object(al_compilar.subprocess, "run", return_value=Mock(returncode=0, stdout="", stderr="")),
            patch.object(al_compilar.tempfile, "mkdtemp", return_value=str(self.root)),
        ):
            self.assertEqual(al_compilar.main([str(self.root), "--salida", str(self.root), "--entrega"]), 1)
