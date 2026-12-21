"""Blind the private transcripts for grading, then tally the grades. No model is called here.

    python evals/blind.py pack  OUT off+prev=DIR [off+prev=DIR ...] new=DIR [new=DIR ...]
    python evals/blind.py tally OUT

pack writes one packet per case with the responses in random order under opaque IDs, and a private
key.json. Each DIR holds the files written by run.py. A label before + also takes the baseline (off)
answers from that DIR. tally reads OUT/grades/*.json (one file per grader and case) and prints the tables.
"""
import json
from pathlib import Path
import random
import statistics
import sys

import run


def final_text(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    problems = [] if data["exit"] == 0 else [f"exit {data['exit']}"]
    if data["client"] == "claude":
        reply = json.loads(data["stdout"])
        text = reply.get("result") or ""
        if reply.get("is_error") or reply.get("permission_denials") or reply.get("num_turns", 1) != 1:
            problems.append("error, denied tool or extra turn")
        if data["model"] not in reply.get("modelUsage", {data["model"]: 0}):
            problems.append("model changed")
    else:
        items = [json.loads(line).get("item", {}) for line in data["stdout"].splitlines() if line.startswith("{")]
        text = "\n".join(item.get("text", "") for item in items if item.get("type") == "agent_message")
        if any(item.get("type") not in (None, "agent_message", "reasoning") for item in items):
            problems.append("tool call")
    if not text.strip():
        problems.append("empty answer")
    return text.strip(), problems


def pack(out, sources):
    if (out / "key.json").exists():
        raise ValueError("Choose a fresh packet directory")
    cells = []
    for source in sources:
        label, folder = source.split("=", 1)
        takes_off, label = label.startswith("off+"), label.removeprefix("off+")
        for path in sorted(Path(folder).glob("*.json")):
            client, case, arm = path.stem.split("-")
            if arm == "off" and not takes_off:
                continue
            text, problems = final_text(path)
            cells.append({"case": int(case), "client": client, "arm": "off" if arm == "off" else label,
                          "run": Path(folder).name, "text": text, "problems": problems})
    random.SystemRandom().shuffle(cells)
    out.mkdir(parents=True, exist_ok=True)
    key = {}
    for case in sorted({cell["case"] for cell in cells}):
        chosen = [cell for cell in cells if cell["case"] == case]
        packet = [f"# Case {case:02}\n\n## What every model received\n\n{run.prompt(case, False)}\n\n## Responses"]
        for number, cell in enumerate(chosen, 1):
            ident = f"C{case:02}R{number:02}"
            key[ident] = {name: cell[name] for name in ("case", "client", "arm", "run", "problems")}
            packet.append(f"### {ident}\n\n{cell['text'] or '(no answer)'}")
        (out / f"case-{case:02}.md").write_text("\n\n".join(packet) + "\n", encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    invalid = {ident: cell["problems"] for ident, cell in key.items() if cell["problems"]}
    print(f"{len(key)} responses in {len({c['case'] for c in cells})} packets · invalid: {invalid or 'none'}")


def tally(out):
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    votes = {}
    for path in sorted((out / "grades").glob("*.json")):
        seen = set()
        for grade in json.loads(path.read_text(encoding="utf-8"))["grades"]:
            if grade["id"] in seen or grade["id"] not in key or type(grade["pass"]) is not bool:
                raise ValueError(f"Invalid grade in {path.name}")
            seen.add(grade["id"])
            votes.setdefault(grade["id"], []).append(grade)
    rulings = out / "rulings.json"
    rulings = json.loads(rulings.read_text(encoding="utf-8")) if rulings.is_file() else {}
    split = sorted(i for i, v in votes.items() if len({g["pass"] for g in v}) > 1)
    if any(len(votes.get(i, [])) != 2 for i in key):
        raise ValueError("Expected two independent votes per response")
    if any(i not in split or type(v) is not bool for i, v in rulings.items()):
        raise ValueError("Invalid ruling")
    graded = list(key)
    print(f"graded {len(graded)}/{len(key)} · graders disagree on {len(split)} · ruled {len([i for i in split if i in rulings])}")
    print("unruled:", " ".join(i for i in split if i not in rulings) or "none")
    table, hits = {}, {}
    for ident in graded:
        cell = key[ident]
        if ident in split and ident not in rulings:
            continue
        passed = rulings[ident] if ident in split else votes[ident][0]["pass"]
        table.setdefault((cell["client"], cell["case"], cell["arm"]), []).append(bool(passed) and not cell["problems"])
        for name in ("mechanisms", "exact"):
            values = [g[name] for g in votes[ident] if isinstance(g.get(name), (int, float))]
            if values:
                hits.setdefault((cell["client"], cell["case"], cell["arm"], name), []).append(statistics.mean(values))
    arms = sorted({arm for _, _, arm in table}, key=lambda a: (a != "off", a))
    for client in sorted({c for c, _, _ in table}):
        print(f"\n| {client} case | " + " | ".join(arms) + " |\n| --- |" + " --- |" * len(arms))
        totals = {arm: [0, 0] for arm in arms}
        for case in sorted({c for cl, c, _ in table if cl == client}):
            row = []
            for arm in arms:
                results = table.get((client, case, arm), [])
                totals[arm][0] += sum(results)
                totals[arm][1] += len(results)
                row.append(f"{sum(results)}/{len(results)}")
            print(f"| {case:02} | " + " | ".join(row) + " |")
        print("| all | " + " | ".join(f"{a}/{b}" for a, b in totals.values()) + " |")
        for case in sorted({c for cl, c, _, _ in hits if cl == client}):
            print(f"review {case:02}: " + " · ".join(
                f"{arm} mechanisms {statistics.mean(hits[(client, case, arm, 'mechanisms')]):.1f} "
                f"exact {statistics.mean(hits[(client, case, arm, 'exact')]):.1f}"
                for arm in arms if (client, case, arm, "mechanisms") in hits))


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("pack", "tally"):
        sys.exit(__doc__)
    pack(Path(sys.argv[2]), sys.argv[3:]) if sys.argv[1] == "pack" else tally(Path(sys.argv[2]))
