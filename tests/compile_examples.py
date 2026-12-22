"""Compile the AL snippets in the guides using an existing local symbol cache."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

SKILL = Path(__file__).resolve().parents[1] / "skills/business-central"
FILES = {
    "distribution": ["LABCustomerTier.TableExt.al"],
    "api-contract": ["LABCustomerAPI.Page.al"],
    "telemetry": ["LABExportTrace.Codeunit.al"],
    "localization-es": ["LABBookRoute.Codeunit.al"],
    "start": ["DemoCustomerSearch.PageExt.al"],
    "design": ["DemoRateProvider.Interface.al", "DemoFlatRate.Codeunit.al"],
    "upgrade": ["DemoShipmentNote.Table.al", "DemoCarrierUpgrade.Codeunit.al", "DemoCarrierInstall.Codeunit.al"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symbols", type=Path, required=True)
    parser.add_argument("--application", default="27.0.0.0")
    parser.add_argument("--runtime", default="16.0")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        manifest = {
            "id": str(uuid.uuid4()), "name": "AL Examples", "publisher": "Sample",
            "version": "1.0.0.0", "platform": args.application, "application": args.application,
            "runtime": args.runtime, "idRanges": [{"from": 50100, "to": 50199}],
        }
        (folder / "app.json").write_text(json.dumps(manifest), encoding="utf-8")
        report = SKILL.parents[1] / "examples/report"
        for name in ("LayoutLab.Report.al", "LayoutLabExtra.ReportExt.al", "Standard.rdlc", "Compact.rdlc"):
            shutil.copyfile(report / name, folder / name)
        for guide, names in FILES.items():
            text = (SKILL / "references" / f"{guide}.md").read_text(encoding="utf-8")
            blocks = re.findall(r"```al\n(.*?)```", text, flags=re.S)
            for name, block in zip(names, blocks, strict=True):
                (folder / name).write_text(block, encoding="utf-8")
        suffix = {"tableextension": "TableExt", "pageextension": "PageExt"}
        for lab in sorted((SKILL.parent / "bc-learn/references").glob("*.md")):
            for block in re.findall(r"```al\n(.*?)```", lab.read_text(encoding="utf-8"), flags=re.S):
                kind, name = re.match(r'(\w+) \d+ "([^"]+)"', block).groups()
                name = name.replace(" ", "") + "." + suffix.get(kind, kind.capitalize()) + ".al"
                (folder / name).write_text(block, encoding="utf-8")
        return subprocess.run([
            sys.executable, str(SKILL / "scripts/al_compilar.py"), tmp,
            "--symbols", str(args.symbols.resolve()), "--analyzers", "CodeCop", "--output", tmp,
        ]).returncode


if __name__ == "__main__":
    sys.exit(main())
