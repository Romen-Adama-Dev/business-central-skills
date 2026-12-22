"""Shared language selection for the three AL command-line tools."""
import argparse
from contextvars import ContextVar
from functools import wraps
import sys

_language = ContextVar("al_language", default="en")


def tr(english, spanish):
    return spanish if _language.get() == "es" else english


def localized(main):
    """Choose a language before argparse renders help, even for --help --lang es."""
    @wraps(main)
    def run(argv=None):
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="replace")
        selector = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        selector.add_argument("--lang", "--idioma", choices=("en", "es"), default="en")
        args, _ = selector.parse_known_args(argv)
        token = _language.set(args.lang)
        try:
            status = main(argv)
            if status == 2:
                print(tr("If a tool or package is missing, run the dependency check", "Si falta una herramienta o un paquete, ejecuta el diagnóstico"),
                      "(scripts/doctor.ps1 or sh scripts/doctor.sh)", file=sys.stderr)
            return status
        finally:
            _language.reset(token)
    return run


def parser(english, spanish):
    result = argparse.ArgumentParser(description=tr(english, spanish),
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    result.add_argument("--lang", "--idioma", choices=("en", "es"), default="en",
                        help=tr("output language (default en)", "idioma de salida (por defecto en)"))
    return result
