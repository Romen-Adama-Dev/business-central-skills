import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/business-central/scripts'))
sys.path.insert(0, str(ROOT / 'evals'))
import al_ids
import al_permisos
import al_simbolos
import al_traducciones
import blind


class AdversarialInputs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / "app"
        self.app.mkdir()
        (self.app / "app.json").write_text(json.dumps({
            "name": "Sample", "id": "self", "idRanges": [{"from": 50100, "to": 50104}]
        }), encoding="utf-8")

    def invoke(self, tool, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            status = tool.main(list(map(str, args)))
        return status, buf.getvalue()

    def test_foreign_ranges(self):
        for owner, end in [("self", 50104), ("foreign", 50102)]:
            with zipfile.ZipFile(self.root / (owner + ".app"), "w") as archive:
                archive.writestr("NavxManifest.xml", f'<Package xmlns="urn:demo"><App Id="{owner}"/>'
                                 f'<IdRanges><IdRange MinObjectId="50100" MaxObjectId="{end}"/></IdRanges></Package>')
        status, text = self.invoke(al_ids, self.app, "--symbols", self.root, "--next", "page")
        self.assertEqual(status, 0)
        self.assertTrue(text.endswith("50103\n"), text)

    def test_language_sections(self):
        def section(lang, target):
            return (f'<file target-language="{lang}"><body><trans-unit id="1"><source>Box</source>'
                    f'<target>{target}</target></trans-unit></body></file>')
        for filename, body in [("Demo.g.xlf", section("en", "")),
                               ("Demo.xlf", section("es", "") + section("fr", "Boite"))]:
            (self.app / filename).write_text("<xliff>" + body + "</xliff>", encoding="utf-8")
        status, text = self.invoke(al_traducciones, self.app)
        self.assertEqual(status, 1)
        self.assertIn("(es): 1 missing", text)
        self.assertIn("(fr): 0 missing", text)

    def test_recursive_grants_and_quotes(self):
        (self.app / "Role.al").write_text(
            'codeunit 50100 "Demo, ""Two""" {}\npermissionset 50101 AppRole\n'
            '{ IncludedPermissionSets = "Read, All"; }', encoding="utf-8")
        with zipfile.ZipFile(self.root / "Roles.app", "w") as z:
            z.writestr("SymbolReference.json", json.dumps({"Name": "Roles", "PermissionSets": [
                {"Name": "Read, All", "ReferenceSourceFileName": "A.al"},
                {"Name": "Nested", "ReferenceSourceFileName": "B.al"},
                {"Name": "Opaque", "Id": 50104}]}))
            z.writestr("A.al", 'permissionset 1 "Read, All" { IncludedPermissionSets = Nested; }')
            z.writestr("B.al", 'permissionset 2 Nested { IncludedPermissionSets = "Read, All"; '
                       'Permissions = codeunit "Demo, ""Two""" = X; }')
        self.assertEqual(self.invoke(al_permisos, self.app)[0], 1)
        status, text = self.invoke(al_permisos, self.app, "--symbols", self.root)
        self.assertEqual(status, 0, text)
        self.assertIn("Included set: nested", text)
        self.assertIn("unknown", self.invoke(al_simbolos, "permissions", "Opaque", "--symbols", self.root)[1])
        self.assertEqual(al_simbolos.citar('A"B'), '"A""B"')

    def test_table_extension_and_comments(self):
        with zipfile.ZipFile(self.root / "Tables.app", "w") as archive:
            archive.writestr("SymbolReference.json", json.dumps({
                "Name": "Warehouse", "Tables": [{"Name": "Bin", "Id": 50100, "Fields": []}],
                "TableExtensions": [{"Name": "More", "Id": 50101, "TargetObject": "#" + "AB"*16 + "#Bin",
                                     "Fields": [{"Id": 50102, "Name": "Extra, Tag", "TypeDefinition": {"Name": "Text"}}]}]
            }))
        status, text = self.invoke(al_simbolos, "fields", "Bin", "--symbols", self.root)
        self.assertIn("Extra, Tag", text)
        self.assertEqual(status, 0)
        code = '/* tabledata Secret = R */ tabledata "A//B" = R;'
        self.assertEqual(al_permisos.ENTRADA.findall(al_simbolos.permission_text(code)),
                         [('tabledata', '"A//B"', 'R')])

    def test_incomplete_votes_do_not_score(self):
        (self.root / "key.json").write_text('{"C01R01":{}}', encoding="utf-8")
        with self.assertRaises(ValueError):
            blind.tally(self.root)
