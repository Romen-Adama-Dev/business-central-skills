"""Run held-out cases 17-20 through the offline tutor and blind the answers for grading.

    python evals/colab/tutor_cases.py run OUT --models qwen2.5-coder:32b gemma3:27b --draws 6
    python evals/colab/tutor_cases.py pack OUT PACKETS

run calls tools/offline_tutor.py once per model, case and draw and writes one JSON file each.
pack writes one packet per case with the answers shuffled under opaque IDs, the criteria from
heldout.md, and a private key.json. Give graders only the packets, never the key.
tally reads PACKETS/grades/<grader>-case-<n>.jsonl, the JSON lines each grader returned.
"""
import argparse
import hashlib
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
        blocks = re.findall(rf"^{number}\. (.*?)(?=^\d+\. |^## |\Z)", text, re.M | re.S)
        match = re.fullmatch(r'“([^”\n]+)”\n\n((?:Require|Input):? [^\n]+)', blocks[0].strip()) if len(blocks) == 1 else None
        if not match:
            raise ValueError(f"Expected one request and rubric for case {number}")
        found[number] = {"request": match.group(1), "criteria": match.group(2).strip()}
    listing_path = ROOT / "evals" / "fixtures" / "app4" / "LineNames.Codeunit.al"
    lines = listing_path.read_text(encoding="utf-8-sig").splitlines()
    listing = listing_path.name + "\n" + "\n".join(f"{i}: {s}" for i, s in enumerate(lines, 1))
    found[20]["request"] += "\n\n" + listing
    return found


def run(out, models, draws, host):
    out.mkdir(parents=True, exist_ok=True)
    tutor = ROOT / "tools" / "offline_tutor.py"
    if draws < 1 or len(set(models)) != len(models):
        raise ValueError("Choose distinct models and positive draws")
    for model in models:
        for number, case in cases().items():
            for draw in range(1, draws + 1):
                target = out / f"{model.replace(':', '_').replace('/', '_')}-{number}-{draw}.json"
                identity = dict(model=model, case=number, draw=draw, guide=GUIDE[number],
                                request_hash=hashlib.sha256(case["request"].encode()).hexdigest())
                if target.exists():
                    old = json.loads(target.read_text(encoding="utf-8"))
                    if any(old.get(k) != v for k, v in identity.items()):
                        raise ValueError("Incompatible run directory")
                    if old["exit"] == 0 and old["answer"].strip():
                        continue
                started = time.monotonic()
                done = subprocess.run([sys.executable, str(tutor), "--guide", GUIDE[number], "--model", model,
                                       "--host", host, case["request"]], capture_output=True, text=True)
                record = {**identity,
                          "exit": done.returncode, "seconds": round(time.monotonic() - started, 1),
                          "answer": done.stdout.strip(), "stderr": done.stderr.strip()}
                temp = target.with_suffix(".tmp")
                temp.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
                temp.replace(target)
                if done.returncode or not record["answer"]:
                    raise RuntimeError(f"Failed draw: {target.name}")
                print(f"{model} case {number} draw {draw}: exit {done.returncode}, "
                      f"{len(done.stdout.split())} words, {record['seconds']} s", flush=True)


def validate(records, draws):
    actual = {(r["model"], r["case"], r["draw"]) for r in records}
    expected = {(r["model"], n, i) for r in records for n in GUIDE for i in range(1, draws + 1)}
    if not expected or actual != expected or len(records) != len(expected) or any(r["exit"] for r in records):
        raise ValueError("Expected complete, unique, successful draws for each model and case")


def pack(source, out, draws=6):
    if out.exists() and any(out.iterdir()):
        raise SystemExit("Choose a fresh packet directory")
    records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(source.glob("*.json"))]
    validate(records, draws)
    labels = {part for r in records for part in re.split(r"[:/]", r["model"]) if len(part) >= 3}
    for label in list(labels):
        family = re.match(r"^([A-Za-z]{3,})\d", label)
        if family:
            labels.add(family[1])
    for r in records:
        if not r["answer"].strip() or any(re.search(re.escape(label), r["answer"], re.I) for label in labels):
            raise ValueError("Empty answer or possible model disclosure. Review privately before grading.")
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


def tally(packets, key_path=None, decisions=None, draws=6):
    key = json.loads((key_path or packets / "key.json").read_text(encoding="utf-8"))
    validate(list(key.values()), draws)
    grades = {i: {} for i in key}
    graders = set()
    for path in sorted((packets / "grades").glob("*.jsonl")):
        match = re.fullmatch(r"(.+)-case-(\d+)", path.stem)
        if not match:
            raise ValueError(f"Invalid grade file: {path.name}")
        grader, number = match.groups()
        graders.add(grader)
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            item = json.loads(line)
            i, vote = item["id"], item["grade"]
            if (i not in key or key[i]["case"] != int(number) or grader in grades[i]
                    or vote not in ("PASS", "FAIL")):
                raise ValueError(f"Unknown, misplaced, duplicate or invalid vote: {i}")
            grades[i][grader] = vote == "PASS"
    if len(graders) != 2 or any(set(v) != graders for v in grades.values()):
        raise ValueError("Exactly two graders must vote on every answer")
    split = {i for i, v in grades.items() if len(set(v.values())) > 1}
    rulings = {}
    if decisions:
        for line in decisions.read_text(encoding="utf-8-sig").splitlines():
            row = json.loads(line)
            i = row["id"]
            if i in rulings or row["grade"] not in ("PASS", "FAIL") or not row["reason"].strip():
                raise ValueError(f"Invalid ruling: {i}")
            rulings[i] = row["grade"] == "PASS"
        if set(rulings) != split:
            raise ValueError("Adjudicate exactly the disagreements")
    print("Disagreements:", *sorted(split))
    columns = sorted(graders)
    print("| Model | Case | " + " | ".join(columns) + " | Both | Adjudicated |")
    print("| --- " * 6 + "|")
    for model in sorted({v["model"] for v in key.values()}):
        for case in [*GUIDE, "Total"]:
            ids = [i for i, v in key.items() if v["model"] == model and case in (v["case"], "Total")]
            counts = [sum(grades[i][g] for i in ids) for g in columns]
            both = sum(all(grades[i].values()) for i in ids)
            cells = [f"{n} of {len(ids)}" for n in [*counts, both]]
            final = both + sum(rulings.get(i, False) for i in ids)
            cells.append("pending" if split.intersection(ids) and not decisions else f"{final} of {len(ids)}")
            print(f"| {model} | {case} | " + " | ".join(cells) + " |")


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
    t.add_argument("--key", type=Path)
    t.add_argument("--decisions", type=Path)
    for command in (p, t):
        command.add_argument("--draws", type=int, default=6)
    args = parser.parse_args()
    if args.command == "run":
        run(args.out, args.models, args.draws, args.host)
    elif args.command == "pack":
        pack(args.source, args.out, args.draws)
    else:
        tally(args.packets, args.key, args.decisions, args.draws)


if __name__ == "__main__":
    main()
