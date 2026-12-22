"""Plan follow-ups from normalized sample data. No writes or network calls."""
import argparse
import json
import re
from datetime import date
from pathlib import Path


def parse_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Expected YYYY-MM-DD")
    return date.fromisoformat(value)


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", value):
        raise ValueError("Invalid sample identifier")
    return value


def preview(rows, environment, company, before, limit):
    identifier(environment)
    identifier(company)
    cutoff = parse_date(before)
    if not isinstance(rows, list) or type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Expected an array and a limit between 1 and 100")
    seen = set()
    candidates = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"environment", "company", "id", "status", "due", "version", "handled"}:
            raise ValueError("Unexpected order schema")
        if (row["environment"], row["company"]) != (environment, company):
            raise ValueError("Scope mismatch")
        key = identifier(row["id"])
        version = identifier(row["version"])
        if key in seen:
            raise ValueError("Duplicate order")
        seen.add(key)
        due = parse_date(row["due"])
        if row["status"] not in ("open", "closed") or type(row["handled"]) is not bool:
            raise ValueError("Invalid order state")
        if due < cutoff and row["status"] == "open" and not row["handled"]:
            candidates.append({"id": key, "version": version,
                               "key": f"{environment}:{company}:followup:{key}:{due}"})
            if len(candidates) > limit:
                raise ValueError("Preview exceeds limit")
    candidates.sort(key=lambda item: item["key"])
    return {"mode": "preview", "environment": environment, "company": company,
            "before": before, "scanned": len(rows), "candidates": candidates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--company", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--before", required=True)
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    try:
        rows = json.loads(args.fixture.read_text(encoding="utf-8-sig"))
        result = preview(rows, args.environment, args.company, args.before, args.limit)
    except (ValueError, OSError) as exc:
        parser.error(str(exc) + " (environment check: doctor.ps1 or doctor.sh)")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
