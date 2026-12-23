"""Run held-out cases 17-20 through the offline tutor and blind the answers for grading.

    python evals/colab/tutor_cases.py run OUT --models qwen2.5-coder:32b gemma3:27b --draws 6
    python evals/colab/tutor_cases.py pack OUT PACKETS

run calls tools/offline_tutor.py once per model, case and draw and writes one JSON file each.
pack writes one packet per case with the answers shuffled under opaque IDs, the criteria from
heldout.md, and a private key.json. Give graders only the packets, never the key.
tally reads PACKETS/grades/<grader>-case-<n>.jsonl, the JSON lines each grader returned.
"""
import argparse
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
HELDOUT = ROOT / "evals" / "heldout.md"
GUIDE = {17: "api-contract", 18: "telemetry", 19: "distribution", 20: "performance"}


def cases():
    text = HELDOUT.read_text(encoding="utf-8")
    found = {}
    for number in GUIDE:
        match = re.search(rf"^{number}\. “([^”]+)”\n\n(.+?)(?=\n\n\d+\. |\n\n## )", text, re.M | re.S)
        found[number] = {"request": match.group(1), "criteria": match.group(2).strip()}
    listing_path = ROOT / "evals" / "fixtures" / "app4" / "LineNames.Codeunit.al"
    lines = listing_path.read_text(encoding="utf-8-sig").splitlines()
    listing = listing_path.name + "\n" + "\n".join(f"{i}: {s}" for i, s in enumerate(lines, 1))
    found[20]["request"] += "\n\n" + listing
    return found


def run(out, models, draws, host):
    out.mkdir(parents=True, exist_ok=True)
    tutor = ROOT / "tools" / "offline_tutor.py"
    for model in models:
        for number, case in cases().items():
            for draw in range(1, draws + 1):
                target = out / f"{model.replace(':', '_').replace('/', '_')}-{number}-{draw}.json"
                if target.exists():
                    continue
                started = time.monotonic()
                done = subprocess.run([sys.executable, str(tutor), "--guide", GUIDE[number], "--model", model,
                                       "--host", host, case["request"]], capture_output=True, text=True)
                record = {"model": model, "case": number, "draw": draw, "guide": GUIDE[number],
                          "exit": done.returncode, "seconds": round(time.monotonic() - started, 1),
                          "answer": done.stdout.strip(), "stderr": done.stderr.strip()}
                target.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
                print(f"{model} case {number} draw {draw}: exit {done.returncode}, "
                      f"{len(done.stdout.split())} words, {record['seconds']} s", flush=True)


def pack(source, out):
    if (out / "key.json").exists():
        raise SystemExit("Choose a fresh packet directory")
    records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(source.glob("*.json"))]
    random.SystemRandom().shuffle(records)
    out.mkdir(parents=True, exist_ok=True)
    key = {}
    for number, case in cases().items():
        chosen = [r for r in records if r["case"] == number]
        parts = [f"# Case {number}\n\n## Request every model received\n\n{case['request']}",
                 f"## Criteria\n\n{case['criteria']}\n\nGrade each response PASS or FAIL against all criteria. "
                 "Give one short reason. Answer as JSON lines: {\"id\": ..., \"grade\": ..., \"reason\": ...}",
                 "## Responses"]
        for index, record in enumerate(chosen, 1):
            ident = f"C{number}R{index:02}"
            key[ident] = {k: record[k] for k in ("model", "case", "draw", "exit")}
            parts.append(f"### {ident}\n\n{record['answer'] or '(empty answer)'}")
        (out / f"case-{number}.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(key)} answers in {len(cases())} packets under {out}. Keep key.json away from graders.")


def tally(packets):
    """Read grades/<grader>-case-<n>.jsonl and print passes per model, case and grader, and disagreements."""
    key = json.loads((packets / "key.json").read_text(encoding="utf-8"))
    grades = {}
    for path in sorted((packets / "grades").glob("*.jsonl")):
        grader = path.stem.split("-case-")[0]
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip().strip(",")
            if line.startswith("{"):
                item = json.loads(line)
                grades.setdefault(item["id"], {})[grader] = item["grade"].upper() == "PASS"
    graders = sorted({g for marks in grades.values() for g in marks})
    missing = sorted(set(key) - {i for i, marks in grades.items() if len(marks) == len(graders)})
    print("| Model | Case | " + " | ".join(graders) + " |\n| --- | --- |" + " --- |" * len(graders))
    for model in sorted({v["model"] for v in key.values()}):
        for case in sorted({v["case"] for v in key.values()}):
            ids = [i for i, v in key.items() if v["model"] == model and v["case"] == case]
            cells = [f"{sum(grades.get(i, {}).get(g, False) for i in ids)} of {len(ids)}" for g in graders]
            print(f"| {model} | {case} | " + " | ".join(cells) + " |")
    split = [i for i, marks in grades.items() if len(set(marks.values())) > 1]
    print(f"\nDisagreements to settle by hand: {' '.join(sorted(split)) or 'none'}")
    if missing:
        print(f"Not graded by every grader: {' '.join(missing)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("out", type=Path)
    r.add_argument("--models", nargs="+", required=True)
    r.add_argument("--draws", type=int, default=6)
    r.add_argument("--host", default="127.0.0.1:11434")
    p = sub.add_parser("pack")
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    t = sub.add_parser("tally")
    t.add_argument("packets", type=Path)
    args = parser.parse_args()
    if args.command == "run":
        run(args.out, args.models, args.draws, args.host)
    elif args.command == "pack":
        pack(args.source, args.out)
    else:
        tally(args.packets)


if __name__ == "__main__":
    main()
