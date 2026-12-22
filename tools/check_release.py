"""Compare public AL dependencies against a reviewed index. No package extraction."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/business-central/scripts"))
import al_simbolos as symbols  # noqa: E402

# One entry per cited external object. Built-in types/triggers are compiler checks.
CONTRACT = {
    "table Customer": {"Fields": ["No.", "Name", "Search Name", "Balance (LCY)", "Credit Limit (LCY)"]},
    "table Sales Header": {"Fields": ["No.", "Sell-to Customer No.", "Status"]},
    "page Customer Card": {"Controls": ["General"]},
    "codeunit Sales-Post": {"Events": ["OnAfterPostSalesDoc", "OnBeforePostSalesDoc",
                                       "OnAfterFinalizePostingOnBeforeCommit"]},
    "codeunit Purch.-Post": {"Events": ["OnAfterPostPurchaseDoc"]},
    "codeunit Upgrade Tag": {"Methods": ["HasUpgradeTag", "SetUpgradeTag"],
                              "Events": ["OnGetPerCompanyUpgradeTags", "OnGetPerDatabaseUpgradeTags"]},
    "enum Sales Document Type": {"Values": ["Order"]},
    "report Standard Sales - Invoice": {},
    "permissionset D365 BASIC": {},
}
BASE = Path(__file__).with_name("release.json")


def controls(nodes):
    for node in nodes or []:
        yield node
        yield from controls(node.get("Controls"))


def type_key(t):
    t = t or {}
    return [symbols.tipo_al(t), t.get("Length"), [type_key(a) for a in t.get("TypeArguments") or []]]


def signature(member, kind):
    if kind in ("Events", "Methods"):
        return [symbols.atributo_evento(member), type_key(member.get("ReturnTypeDefinition")),
                [[p["Name"], bool(p.get("IsVar")), type_key(p.get("TypeDefinition"))]
                 for p in member.get("Parameters") or []]]
    return [member.get("Id"), member.get("Ordinal"), member.get("Kind"),
            type_key(member.get("TypeDefinition")), symbols.propiedad(member, "FieldClass")]


def snapshot(folder, contract=CONTRACT):
    result = {}
    objects = {}
    for item in symbols.objetos(folder):
        data = item["datos"]
        name = item["tipo"] + " " + data["Name"]
        if name in contract:
            objects.setdefault(name, []).append(item)
    for name, spec in contract.items():
        matches = objects.get(name, [])
        if len(matches) != 1:
            result[name] = None
            continue
        item = matches[0]
        data = item["datos"]
        result[name] = [item["app"], item["espacio"], data.get("Id")]
        for kind, members in spec.items():
            group = data.get("Methods" if kind == "Events" else kind) or []
            if kind == "Controls":
                group = list(controls(group))
            for member in members:
                values = [signature(m, kind) for m in group if m["Name"] == member
                          and (kind != "Events" or symbols.atributo_evento(m))]
                result[name + "/" + kind + "/" + member] = sorted(values, key=str) or None
    return {k: hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest() if v else None
            for k, v in result.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symbols", "--simbolos", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, default=BASE)
    parser.add_argument("--save", type=Path, help="write a new candidate index without overwriting")
    args = parser.parse_args()
    if not any(args.symbols.glob("*.app")):
        parser.error("No .app packages in that folder")
    current = snapshot(args.symbols)
    previous = json.loads(args.baseline.read_text(encoding="utf-8"))
    changes = 0
    for key in sorted(previous.keys() | current.keys()):
        if not current.get(key):
            print("MISSING OR AMBIGUOUS", key)
        elif previous.get(key) != current[key]:
            print("CHANGED", key)
        else:
            continue
        changes += 1
    print(len(current), "entries,", changes, "differences")
    if args.save and all(current.values()) and previous.keys() <= current.keys():
        with args.save.open("x", encoding="utf-8") as file:
            print(json.dumps(current, indent=2, sort_keys=True), file=file)
    return int(bool(changes))


if __name__ == "__main__":
    sys.exit(main())
