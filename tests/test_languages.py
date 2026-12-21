"""Check both languages, keeping AL names, paths and diagnostics verbatim."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/business-central/scripts"))
import al_compilar
import al_ids
import al_simbolos


def invoke(module, *args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        try:
            code = module.main(list(args))
        except SystemExit as exc:
            code = exc.code
    return code, output.getvalue()


class Languages(unittest.TestCase):
    def test_standalone_rejects_application_dependencies(self):
        project = str(ROOT / "evals/fixtures/app")
        for flag in ("--standalone", "--autonomo"):
            code, message = invoke(al_compilar, project, flag)
            self.assertEqual(code, 2)
            self.assertIn("Standalone builds", message)

    def test_help_before_or_after_language(self):
        for module, english, spanish in [
            (al_compilar, "Compile a copy", "Compila una extensión"),
            (al_ids, "Scan AL apps", "Inventario de IDs"),
            (al_simbolos, "Read AL symbols", "Consulta los símbolos"),
        ]:
            with self.subTest(module=module.__name__):
                self.assertIn(spanish, invoke(module, "--help", "--idioma", "es")[1])
                self.assertIn(english, invoke(module, "--help")[1])
                self.assertEqual(invoke(module, "--lang", "fr")[0], 2)

    def test_id_report_and_aliases(self):
        path = str(ROOT / "evals/fixtures/app")
        self.assertIn("no conflicts", invoke(al_ids, path)[1])
        self.assertIn("sin choques", invoke(al_ids, path, "--lang", "es")[1])
        self.assertEqual(invoke(al_ids, path, "--siguiente", "page", "--cuantos", "1"),
                         invoke(al_ids, path, "--next", "page", "--count", "1", "--lang", "es"))

    def test_compiler_missing_symbols(self):
        path = str(ROOT / "evals/fixtures/app")
        code, message = invoke(al_compilar, path, "--simbolos", path, "--lang", "en")
        self.assertEqual(code, 2)
        self.assertIn("No symbols", message)
        code, message = invoke(al_compilar, path, "--symbols", path, "--lang", "es")
        self.assertEqual(code, 2)
        self.assertIn("No hay símbolos", message)

    def test_symbol_aliases_preserve_identifiers(self):
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(Path(folder) / "sample.app", "w") as package:
                package.writestr("SymbolReference.json", json.dumps({
                    "Name": "Demo", "Codeunits": [{"Id": 50100, "Name": "Avisos"}],
                }))
            for command, flag, lang, label in [
                ("events", "--symbols", "es", "0 eventos"),
                ("eventos", "--simbolos", "en", "0 events"),
            ]:
                code, text = invoke(al_simbolos, command, "Avisos", flag, folder, "--lang", lang)
                self.assertEqual(code, 1)
                self.assertIn(label, text)
                self.assertIn("Avisos", text)
