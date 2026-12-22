import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/business-central"


class Packaging(unittest.TestCase):
    def test_metadata_and_license(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        header = skill.split("---", 2)[1]
        self.assertIn(f"name: {SKILL.name}\n", header)
        self.assertIn("description: ", header)
        self.assertEqual((SKILL / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_relative_links(self):
        for doc in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)#]+)", doc.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((doc.parent / link).is_file(), f"{doc.name} -> {link}")

    def test_skill_distribution(self):
        for path in SKILL.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                self.assertTrue(path.name == "LICENSE" or path.suffix in {".md", ".py", ".yaml", ".json", ".sh", ".ps1"}, path)
