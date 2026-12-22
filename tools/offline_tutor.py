"""Ask a local Ollama model with a compact core and one guide. Loopback only, no tools."""
import argparse
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CORE = Path(__file__).with_name("core.md")
LOCAL = {"127.0.0.1", "localhost", "[::1]"}
CHARS_PER_TOKEN = 3  # conservative for prose mixed with code
RESERVE = 700        # tokens kept for the answer


def compose(skill, guide, question):
    path = ROOT / "skills" / skill / "references" / (guide + ".md")
    if not path.is_file():
        raise ValueError("Unknown guide. Choose one of: " + " ".join(
            sorted(p.stem for p in path.parent.glob("*.md"))))
    return "\n\n".join([CORE.read_text(encoding="utf-8"), path.read_text(encoding="utf-8"), "Request: " + question])


def budget(text, context):
    needed = len(text) // CHARS_PER_TOKEN + RESERVE
    if needed > context:
        raise ValueError(f"Prompt needs about {needed} tokens and the context is {context}. "
                         "Raise --num-ctx or pick a shorter guide. Nothing is truncated silently.")
    return needed


def call(host, path, payload=None):
    name, _, port = host.rpartition(":")
    if name not in LOCAL or not port.isdigit():
        raise ValueError("Loopback hosts only, for example 127.0.0.1:11434")
    request = urllib.request.Request(f"http://{host}{path}", method="POST" if payload else "GET",
                                     data=json.dumps(payload).encode() if payload else None,
                                     headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never through a proxy
    with opener.open(request, timeout=600) as response:
        return json.loads(response.read())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--guide", required=True, help="reference name, for example transactions")
    parser.add_argument("--skill", default="business-central", choices=("business-central", "bc-learn"))
    parser.add_argument("--model", help="a model already pulled, as `ollama list` shows it")
    parser.add_argument("--host", default="127.0.0.1:11434")
    parser.add_argument("--num-ctx", type=int, default=8192)
    parser.add_argument("--dry-run", action="store_true", help="print the prompt size and stop")
    args = parser.parse_args(argv)
    try:
        text = compose(args.skill, args.guide, args.question)
        needed = budget(text, args.num_ctx)
        if args.dry_run:
            print(f"{len(text)} characters, about {needed} tokens with the answer, context {args.num_ctx}")
            return 0
        if not args.model:
            parser.error("--model is required")
        models = {m["name"]: m for m in call(args.host, "/api/tags").get("models", [])}
        entry = models.get(args.model) or models.get(args.model + ":latest")
        if entry is None:
            raise ValueError("Model not pulled on this computer. Nothing is downloaded from here.")
        if entry.get("remote_host") or entry.get("remote_model") or "cloud" in entry["name"]:
            raise ValueError("That model runs in the cloud. Choose a local one.")
        answer = call(args.host, "/api/chat", {
            "model": entry["name"], "stream": False, "options": {"num_ctx": args.num_ctx},
            "messages": [{"role": "user", "content": text}]})
    except (ValueError, OSError, urllib.error.URLError, KeyError) as error:
        print("ERROR:", error, file=sys.stderr)
        return 2
    print(answer["message"]["content"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
