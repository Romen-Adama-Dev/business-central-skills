"""Symbol lookups, permission coverage, translation gaps and the held-out fixture."""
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
sys.path.insert(0, str(ROOT / "evals"))
import al_permisos
import al_simbolos
import al_traducciones
import run

SYMBOLS = {
    "Name": "Demo", "Publisher": "Sample", "Version": "1.0.0.0",
    "Tables": [{"Id": 50100, "Name": "Demo Note", "Fields": []}],
    "Pages": [{"Id": 50100, "Name": "Demo Card", "Controls": [{"Name": "content", "Controls": [
        {"Kind": 1, "Name": "General", "Controls": [
            {"Kind": 8, "Name": "Code", "Properties": [{"Name": "SourceExpression", "Value": "Rec.Code"}]}]}]}],
        "Actions": [{"Name": "processing", "Actions": [{"Kind": 2, "Name": "Send"}]}]}],
    "PageExtensions": [{"Id": 50101, "Name": "Demo Card Ext", "TargetObject": "Demo Card",
                        "ControlChanges": [{"Anchor": "Code", "Controls": [{"Kind": 8, "Name": "Extra"}]}]}],
    "EnumTypes": [{"Id": 50100, "Name": "Demo State", "Properties": [{"Name": "Extensible", "Value": "1"}],
                   "Values": [{"Name": "Open"}, {"Ordinal": 1, "Name": "Closed"}]}],
    "EnumExtensionTypes": [{"Id": 50101, "Name": "Demo State Ext", "TargetObject": "#63ca2fa44f034f2ba480172fef340d3f#Demo State",
                            "Values": [{"Ordinal": 50100, "Name": "Held"}]}],
    "Reports": [{"Id": 50100, "Name": "Demo List", "DataItems": [{"Name": "Note", "RelatedTable": "Demo Note", "Columns": [
        {"Name": "Total", "TypeDefinition": {"Name": "Decimal"}}]}],
        "Layouts": [{"Name": "Plain", "Properties": [{"Name": "Type", "Value": "Word"}]}]}],
    "PermissionSets": [{"Id": 50100, "Name": "Demo Read", "ReferenceSourceFileName": "DemoRead.PermissionSet.al",
                        "Properties": [{"Name": "IncludedPermissionSets", "Value": '"Demo Base"'}],
                        "Permissions": [{"Value": 1, "Id": 50100}]}],
}
PERMISSIONS = 'permissionset 50100 "Demo Read"\n{\n    Permissions = tabledata "Demo Note" = R,\n        codeunit "Demo, Tools" = X;\n}\n'


def invoke(module, *args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        code = module.main(list(args))
    return code, output.getvalue()


def write(root, name, text):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class SymbolLookups(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(Path(self.tmp.name) / "demo.app", "w") as package:
            package.writestr("SymbolReference.json", json.dumps(SYMBOLS))
            package.writestr("src/DemoRead.PermissionSet.al", PERMISSIONS)

    def tearDown(self):
        self.tmp.cleanup()

    def look(self, *args):
        return invoke(al_simbolos, *args, "--symbols", self.tmp.name)

    def test_controls_with_path_and_extension(self):
        code, text = self.look("controls", "Demo Card", "Code")
        self.assertEqual(code, 0)
        self.assertIn("field(Code) = Rec.Code   in content > General", text)
        text = self.look("controles", "Demo Card")[1]
        self.assertIn("action(Send)", text)
        self.assertIn("field(Extra)   ← Demo", text)
        self.assertEqual(self.look("controls", "Demo Card", "Absent")[0], 1)

    def test_enum_values_include_extensions(self):
        code, text = self.look("values", "Demo State")
        self.assertEqual(code, 0)
        self.assertIn("extensible", text)
        self.assertRegex(text, r"\b0  Open")
        self.assertRegex(text, r"50100  Held   ← Demo")

    def test_report_dataset_and_layout(self):
        text = self.look("dataset", "Demo List")[1]
        self.assertIn('dataitem(Note; "Demo Note") · 1 columns', text)
        self.assertIn("column(Total): Decimal", text)
        self.assertIn("layout Plain · Word", text)

    def test_permissions_come_from_source(self):
        text = self.look("permissions", "Demo Read")[1]
        self.assertIn('IncludedPermissionSets = "Demo Base"', text)
        self.assertIn('tabledata "Demo Note" = R', text)
        self.assertIn('codeunit "Demo, Tools" = X', text)

    def test_table_events_are_drafted(self):
        code, text = self.look("events", "Demo Note", "Modify")
        self.assertEqual(code, 0)
        self.assertIn('[EventSubscriber(ObjectType::Table, Database::"Demo Note", OnAfterModifyEvent, \'\', false, false)]', text)
        self.assertIn('var Rec: Record "Demo Note"; var xRec: Record "Demo Note"; RunTrigger: Boolean', text)
        self.assertNotIn("InsertEvent", text)
        self.assertIn("CurrFieldNo: Integer", self.look("eventos", "Demo Note", "Validate")[1])


class PermissionCoverage(unittest.TestCase):
    def test_missing_entries_and_system_codeunits(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "app.json", "{}")
            write(tmp, "Note.Table.al", 'table 50100 "Demo Note"\n{\n}\n')
            write(tmp, "Buffer.Table.al", 'table 50101 "Demo Buffer"\n{\n    TableType = Temporary;\n}\n')
            write(tmp, "Tests.Codeunit.al", 'codeunit 50102 "Demo Tests"\n{\n    Subtype = Test;\n}\n')
            write(tmp, "Tool.Codeunit.al", 'codeunit 50103 "Demo Tool"\n{\n    var\n        Customer: Record Customer;\n}\n')
            code, text = invoke(al_permisos, tmp)
            self.assertEqual(code, 1)
            self.assertIn('MISSING  tabledata "Demo Note"', text)
            self.assertIn('MISSING  codeunit "Demo Tool"', text)
            self.assertNotIn("Demo Buffer", text)
            self.assertNotIn("Demo Tests", text)
            self.assertIn("Other tables used by the code", text)
            write(tmp, "Read.PermissionSet.al",
                  'permissionset 50100 "Demo Read"\n{\n    Permissions = tabledata "Demo Note" = R,\n        codeunit * = X;\n}\n')
            code, text = invoke(al_permisos, tmp, "--lang", "es")
            self.assertEqual(code, 0)
            self.assertIn("todos los objetos están cubiertos", text)

    def test_no_app(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(invoke(al_permisos, tmp)[0], 2)


def xliff(language, units):
    body = "".join(
        f'<trans-unit id="{key}"><source>{source}</source>'
        + (f'<target{" state=" + chr(34) + state + chr(34) if state else ""}>{target}</target>' if target is not None else "")
        + "</trans-unit>" for key, source, target, state in units)
    return ('<?xml version="1.0" encoding="utf-8"?><xliff version="1.2" xmlns="urn:oasis:names:tc:xliff:document:1.2">'
            f'<file source-language="en-US" target-language="{language}"><body><group>{body}</group></body></file></xliff>')


class TranslationGaps(unittest.TestCase):
    def test_missing_changed_and_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(invoke(al_traducciones, tmp)[0], 2)
            write(tmp, "Translations/Demo.g.xlf", xliff("en-US", [
                ("a", "Open", None, ""), ("b", "Closed", None, ""), ("c", "Held", None, ""), ("d", "Sent", None, "")]))
            write(tmp, "Translations/Demo.es-ES.xlf", xliff("es-ES", [
                ("a", "Open", "Abierto", ""), ("b", "Closed", "", ""), ("c", "Held", "Held", "needs-translation"),
                ("d", "Send", "Enviado", "translated"), ("z", "Old", "Viejo", "")]))
            code, text = invoke(al_traducciones, tmp)
            self.assertEqual(code, 1)
            self.assertIn("Demo.es-ES.xlf (es-ES): 2 missing, 1 with a changed source, 1 stale", text)
            self.assertIn("MISSING  b", text)
            self.assertIn("CHANGED  d", text)
            self.assertIn("STALE  z", text)
            write(tmp, "Translations/Demo.es-ES.xlf", xliff("es-ES", [
                (key, source, "x", "translated") for key, source in (("a", "Open"), ("b", "Closed"), ("c", "Held"), ("d", "Sent"))]))
            self.assertEqual(invoke(al_traducciones, tmp)[0], 0)


class HeldOutFixture(unittest.TestCase):
    def test_key_matches_source(self):
        key = json.loads(run.read(ROOT / "evals/fixtures/expected2.json"))
        self.assertEqual(len({entry["file"] for entry in key}), 6)
        for entry in key:
            lines = run.read(ROOT / "evals/fixtures" / entry["file"]).splitlines()
            self.assertIn(entry["anchor"], lines[entry["line"] - 1])
            first, last = entry["accept"]
            self.assertTrue(1 <= first <= entry["line"] <= last <= len(lines))

    def test_guides_exist_and_prompt_is_clean(self):
        for version, guides in run.ALL_GUIDES.items():
            self.assertEqual(len(guides), {"v0.4": 14, "v0.5": 16}.get(version, 13), version)
        for names in run.ALL_GUIDES["v0.3"]:
            for name in names.split():
                self.assertTrue((run.SKILL / "references" / f"{name}.md").is_file(), name)
        for enabled in (False, True):
            text = run.prompt(13, enabled)
            self.assertIn("HoldGate.Codeunit.al", text)
            self.assertNotIn("ParcelQueue", text)
            self.assertNotIn("LABB", text)
            self.assertNotIn("expected2", text)
        self.assertEqual(run.prompt(13, False), run.prompt(13, False, run.SKILL, run.ALL_GUIDES["v0.2"]))


if __name__ == "__main__":
    unittest.main()
