"""Install the skill in a project or home directory without replacing existing copies."""
import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raiz", type=Path)
    parser.add_argument("--cliente", "--client", choices=["claude", "codex", "ambos", "both"], default="both")
    args = parser.parse_args()
    root = args.raiz.expanduser().resolve()
    if not root.is_dir():
        parser.error(f"Directory does not exist {root}")
    source = Path(__file__).resolve().parent / "skills/business-central"
    targets = [root / folder / "skills" / source.name
               for client, folder in (("claude", ".claude"), ("codex", ".agents"))
               if args.cliente in (client, "ambos", "both")]
    for dest in targets:
        if dest.exists() or dest.is_symlink() or source in dest.resolve().parents:
            parser.error(f"Destination exists or is inside the source: {dest}")
    for dest in targets:
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        print(dest)


if __name__ == "__main__":
    main()
