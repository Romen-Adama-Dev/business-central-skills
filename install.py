"""Install the skill in a project or home directory. Existing copies are kept unless --update is given."""
import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raiz", type=Path)
    parser.add_argument("--cliente", "--client", choices=["claude", "codex", "ambos", "both"], default="both")
    parser.add_argument("--update", "--actualizar", action="store_true", help="replace an existing installed copy")
    args = parser.parse_args()
    root = args.raiz.expanduser().resolve()
    if not root.is_dir():
        parser.error(f"Directory does not exist {root}")
    source = Path(__file__).resolve().parent / "skills/business-central"
    targets = [root / folder / "skills" / source.name
               for client, folder in (("claude", ".claude"), ("codex", ".agents"))
               if args.cliente in (client, "ambos", "both")]
    for dest in targets:
        if source in dest.resolve().parents or dest.resolve() == source:
            parser.error(f"Destination is inside the source: {dest}")
        if dest.is_symlink() or (dest.exists() and not args.update):
            parser.error(f"Destination exists (use --update to replace it): {dest}")
        if dest.exists() and not (dest / "SKILL.md").is_file():
            parser.error(f"Destination is not an installed skill: {dest}")
    for dest in targets:
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        print(dest)


if __name__ == "__main__":
    main()
