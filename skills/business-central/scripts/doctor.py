"""Read-only project preflight. Pass --symbols DIR or --alc PATH to match the build."""
import argparse
from pathlib import Path
import sys
import zipfile

import al_compilar as build


def fixes(name, major=10):
    if name == "AL compiler":
        return ["Windows / Linux / macOS (VS Code CLI): code --install-extension ms-dynamics-smb.al"]
    if name == ".NET":
        return [
            f"Windows: winget install -e --id Microsoft.DotNet.Runtime.{major}",
            "Linux / macOS (bash): curl -fsSL https://dot.net/v1/dotnet-install.sh -o dotnet-install.sh",
            f'bash dotnet-install.sh --channel {major}.0 --runtime dotnet && export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH"',
        ]
    return [
        "Use an approved matching offline cache in Downloads/bc-symbols. Run in the project.",
        r'Windows: New-Item -ItemType Directory -Force .alpackages; Copy-Item "$HOME\Downloads\bc-symbols\*.app" .alpackages',
        'Linux / macOS: mkdir -p .alpackages && cp "$HOME"/Downloads/bc-symbols/*.app .alpackages/',
    ]


def has_index(folder):
    for package in folder.glob("*.app"):
        try:
            with zipfile.ZipFile(package) as archive:
                if "SymbolReference.json" in archive.namelist():
                    return True
        except (OSError, zipfile.BadZipFile):
            continue
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alc")
    parser.add_argument("--symbols", "--simbolos", type=Path, default=Path(".alpackages"))
    args = parser.parse_args(argv)
    missing = []
    print("OK Python 3.10+ (helper runtime)")
    major = None
    try:
        alc = build.buscar_alc(args.alc)
        major = build.dotnet_mayor(alc)
        print("OK AL compiler found")
    except (build.Entorno, OSError, KeyError, ValueError):
        missing.append(("AL compiler", "builds AL projects. Check ALC and --alc overrides"))
    try:
        build.buscar_dotnet(major)
        print(f"OK .NET {major}" if major else "UNVERIFIED .NET runtime (host found, required version unknown)")
    except build.Entorno:
        missing.append((".NET", "runs managed alc. Recheck the version after installing AL Language"))
    if has_index(args.symbols):
        print("OK symbols (index present, dependency resolution requires a build)")
    else:
        missing.append(("symbols", "describe referenced objects and signatures"))
    for name, why in missing:
        print(f"MISSING {name} ({why})")
        for line in fixes(name, major or 10):
            print(line)
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
