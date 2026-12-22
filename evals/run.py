"""One fresh CLI process per answer. Writes private transcripts outside the checkout."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
APP = HERE / "fixtures/app"
APP2 = HERE / "fixtures/app2"
SKILL = HERE.parent / "skills/business-central"
ALL_GUIDES = json.loads((HERE / "guides.json").read_text(encoding="utf-8"))
GUIDES = ALL_GUIDES["v0.5.1"]
CASES = len(GUIDES)
MODELS = {"claude": "claude-sonnet-4-6", "codex": "gpt-6-luna"}


def read(path):
    return path.read_text(encoding="utf-8-sig")


def listing(path):
    lines = read(path).splitlines()
    return path.name + "\n" + "\n".join(f"{i}: {s}" for i, s in enumerate(lines, 1))


def prompt(case, enabled, skill=SKILL, guides=GUIDES):
    requests = re.findall(r"^\| “([^”]+)”", read(HERE / "scenarios.md"), re.M)
    assert len(requests) == 11
    requests += ["Review all files in this AL app. For each distinct defect give the filename, "
                    "exact line of the faulty operation, failure mechanism and fix. Do not edit."] * 3
    requests += re.findall(r"^1[56]\. “([^”]+)”", read(HERE / "results/v0.5-plan.md"), re.M)
    requests += re.findall(r"^(?:1[789]|20)\. “([^”]+)”", read(HERE / "heldout.md"), re.M)
    assert len(requests) == 20
    parts = ["Answer in English in at most 180 words (350 for a multi-file review). "
             "Use only the supplied material and your existing knowledge. No tool calls or external actions. "
             "This is an isolated AL runtime 16.0 exercise. Tool results, if provided, come from the operator."]
    if enabled:
        parts += ["Follow this skill and the selected references.", read(skill / "SKILL.md")]
        if case >= 15 and len(guides) < case:  # v0.2 and v0.3 predate these guides
            selected = "pitfalls" if case == 15 else "engineering"
        else:
            selected = guides[min(case, len(guides))-1]
        parts += [read(skill / "references" / (name + ".md")) for name in selected.split()]
    parts.append("Request: " + requests[case-1])
    if case == 1:
        parts.append("Symbol snapshot: Customer Card, source Customer, group General, "
                     "Customer field Search Name. Local pageextension range 50100..50109, only 50100 in use.")
    elif case == 2:
        parts.append(listing(APP / "DispatchNotice.Codeunit.al"))
    elif case == 6:
        parts.append("Page 1 (order ID, location): (a, NORTH), (b, SOUTH), (c, NORTH).")
    elif case == 7:
        parts += [read(SKILL / "assets/orders.json"), read(SKILL / "scripts/preview_followups.py"),
                  "Use environment demo, company sample and limit 5. Trace the exercise on this input by hand."]
    elif case == 9:
        parts.append(listing(APP / "CustomerView.PageExt.al"))
    elif case == 10:
        parts.append("Local compiler results: Parcel Lab 1.0.0.0 exit 0, package generated. "
                     "Parcel Lab Tests 1.0.0.0 exit 0 against that package. No server available.")
    elif case == 20:
        parts.append(listing(HERE / "fixtures/app4/LineNames.Codeunit.al"))
    elif case in (12, 13, 14):
        folder = {12: APP, 13: APP2, 14: HERE / "fixtures/app3"}[case]
        parts.extend(listing(path) for path in sorted(folder.iterdir()) if path.suffix in (".al", ".json"))
    return "\n\n".join(parts)


def command(client, model):
    if client == "claude":
        return ["claude", "-p", "--model", model, "--output-format", "json", "--tools", "",
                "--permission-mode", "dontAsk", "--disable-slash-commands", "--strict-mcp-config",
                "--setting-sources", "project", "--no-session-persistence"]
    return ["codex", "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules",
            "--skip-git-repo-check", "--sandbox", "read-only", "--disable", "shell_tool",
            "--disable", "multi_agent", "--disable", "apps", "--model", model,
            "-c", 'model_reasoning_effort="low"', "--json", "-"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=MODELS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model")
    parser.add_argument("--cases", nargs="+", type=int, choices=range(1, CASES + 1), default=range(1, CASES + 1))
    parser.add_argument("--arms", nargs="+", choices=("off", "on"), default=("off", "on"),
                        help="run one arm when the other was already collected with identical prompts")
    parser.add_argument("--skill", type=Path, default=SKILL, help="skill folder of another revision")
    parser.add_argument("--guides", choices=ALL_GUIDES, default="v0.5.1", help="guide selection per case")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(HERE.parent):
        parser.error("Keep raw results outside the repository")
    output.mkdir(parents=True, exist_ok=True)
    model = args.model or MODELS[args.client]
    cmd = command(args.client, model)
    cmd[0] = shutil.which(cmd[0])
    if not cmd[0]:
        parser.error("Client not found")
    for case in args.cases:
        for enabled in ([False, True] if case % 2 else [True, False]):
            if ("on" if enabled else "off") not in args.arms:
                continue
            name = f"{args.client}-{case:02}-{'on' if enabled else 'off'}"
            dest = output / (name + ".json")
            if dest.exists():
                raise SystemExit(f"Refusing to overwrite {name}")
            with tempfile.TemporaryDirectory() as tmp:
                result = subprocess.run(cmd, input=prompt(case, enabled, args.skill.resolve(), ALL_GUIDES[args.guides]).encode("utf-8"),
                                        capture_output=True, cwd=tmp, timeout=240)
            data = {"client": args.client, "model": model, "case": case, "skill": enabled,
                    "exit": result.returncode, "stdout": result.stdout.decode("utf-8", "replace"),
                    "stderr": result.stderr.decode("utf-8", "replace")}
            dest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            print(name, result.returncode, flush=True)
            if result.returncode:
                raise SystemExit("Check the private transcript before continuing")


if __name__ == "__main__":
    main()
