"""Record lab results in a local JSON file. Nothing leaves this computer."""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import sys

AREAS = ["Design", "Deploy", "Objects", "Logic", "Test", "Integrate"]
REFERENCES = Path(__file__).resolve().parents[1] / "references"


def labs():
    found = []
    for path in sorted(REFERENCES.glob("0*.md")):
        found += re.findall(r"^## Lab (\d\.\d) · (.+)$", path.read_text(encoding="utf-8"), re.M)
    return dict(found)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    default = os.environ.get("BC_LEARN_FILE") or str(Path.home() / ".bc-learn" / "progress.json")
    parser.add_argument("--file", type=Path, default=Path(default))
    sub = parser.add_subparsers(dest="command", required=True)
    done = sub.add_parser("done", help="record a finished lab")
    done.add_argument("lab")
    done.add_argument("--hint", action="store_true", help="the hint was used")
    sub.add_parser("status", help="show progress by area")
    args = parser.parse_args(argv)
    known = labs()
    record = json.loads(args.file.read_text(encoding="utf-8")) if args.file.is_file() else {}
    if args.command == "done":
        if args.lab not in known:
            parser.error("Unknown lab. Known: " + " ".join(known))
        record[args.lab] = {"date": datetime.date.today().isoformat(), "hint": args.hint}
        args.file.parent.mkdir(parents=True, exist_ok=True)
        args.file.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for number, area in enumerate(AREAS, 1):
        mine = [lab for lab in known if lab.startswith(f"{number}.")]
        finished = [lab for lab in mine if lab in record]
        hinted = sum(record[lab]["hint"] for lab in finished)
        pending = " ".join(lab for lab in mine if lab not in record) or "-"
        print(f"{number} {area:<10} {len(finished)}/{len(mine)} done, {hinted} with hint, pending: {pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
