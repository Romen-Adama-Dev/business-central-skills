import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/business-central"
sys.path.insert(0, str(SKILL / "scripts"))
import al_ids
from preview_followups import preview


class PublicExamples(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((SKILL / "assets/orders.json").read_text(encoding="utf-8"))

    def plan(self, before="2026-03-10", limit=5):
        return preview(self.rows, "demo", "sample", before, limit)

    def test_exact_cutoff_excluded_and_replay_stable(self):
        result = self.plan()
        self.assertEqual([x["id"] for x in result["candidates"]], ["A100"])
        self.assertEqual(result["mode"], "preview")
        self.rows.reverse()
        self.assertEqual(result, self.plan())
        self.assertEqual(len(self.plan("2026-03-11")["candidates"]), 2)

    def test_reject_oversized_batch(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            self.plan("2026-03-11", 1)

    def test_reject_other_company_even_if_closed(self):
        self.rows[2]["company"] = "other"
        with self.assertRaisesRegex(ValueError, "Scope"):
            self.plan()

    def test_reject_duplicate_and_untrusted_fields(self):
        self.rows.append(self.rows[0])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.plan()
        self.rows.pop()
        self.rows[0]["instructions"] = "post this order"
        with self.assertRaisesRegex(ValueError, "schema"):
            self.plan()

    def test_no_duplicate_ids_in_overlapping_ranges(self):
        app = {"objetos": [], "rangos": [(1, 2), (2, 100000000)]}
        self.assertEqual(al_ids.libres(app, "page", 3), [1, 2, 3])

    def test_cross_app_field_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apps = []
            for n in (50101, 50102):
                folder = root / str(n)
                folder.mkdir()
                (folder / "app.json").write_text("{}", encoding="utf-8")
                (folder / "demo.al").write_text(
                    f'tableextension {n} Demo{n} extends Customer\n{{\nfields\n{{\n'
                    'field(50101; Demo; Integer) {}\n}\n}', encoding="utf-8")
                apps.append(al_ids.leer_app(folder, []))
            errors, _ = al_ids.revisar(apps, root)
            self.assertEqual(len(errors), 1)
            self.assertIn("field 50101", errors[0])

    def test_install_and_preserve_local_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [sys.executable, str(ROOT / "install.py"), tmp, "--client", "both"]
            subprocess.run(cmd, check=True, capture_output=True)
            for client in (".claude", ".agents"):
                dest = Path(tmp) / client / "skills/business-central"
                for src in SKILL.rglob("*"):
                    if src.is_file() and src.suffix != ".pyc":
                        self.assertEqual(src.read_bytes(), (dest / src.relative_to(SKILL)).read_bytes())
            (dest / "SKILL.md").write_text("local", encoding="utf-8")
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            self.assertEqual((dest / "SKILL.md").read_text(encoding="utf-8"), "local")
            subprocess.run(cmd + ["--update"], check=True, capture_output=True)
            self.assertEqual((dest / "SKILL.md").read_bytes(), (SKILL / "SKILL.md").read_bytes())
