#!/usr/bin/env python3
"""Compara el XLIFF generado por el compilador (*.g.xlf) con cada fichero de idioma.

    al_traducciones.py [PROYECTO]

Informa por idioma de las etiquetas sin traducir (no existen, están vacías o siguen marcadas
como pendientes) y de las obsoletas (ya no están en el generado). Sale con 1 si falta alguna
traducción y con 2 si no hay un *.g.xlf: compila antes con la característica TranslationFile.
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from al_cli import localized, parser, tr

PENDIENTE = {"needs-translation", "needs-adaptation", "needs-l10n", "new"}


def local(etiqueta):
    return etiqueta.rsplit("}", 1)[-1]


def unidades(ruta):
    """Devuelve (idioma destino, {id: (texto origen, texto destino, estado)})."""
    raiz = ET.parse(ruta).getroot()
    grupos = {}
    for bloque in raiz.iter():
        if local(bloque.tag) != "file":
            continue
        resultado = grupos.setdefault(bloque.get("target-language", ""), {})
        for nodo in bloque.iter():
            if local(nodo.tag) != "trans-unit":
                continue
            origen = destino = estado = ""
            for hijo in nodo:
                if local(hijo.tag) == "source":
                    origen = "".join(hijo.itertext())
                elif local(hijo.tag) == "target":
                    destino, estado = "".join(hijo.itertext()), hijo.get("state", "")
            resultado[nodo.get("id", "")] = (origen, destino, estado)
    if not grupos:
        raise ET.ParseError("Missing XLIFF file element")
    return grupos


@localized
def main(argv=None):
    p = parser("""Compare the compiler-generated XLIFF (*.g.xlf) with each language file.
Reports labels with no translation (absent, empty or still marked as pending) and stale ones.
Exit 1 if a translation is missing, 2 if no *.g.xlf exists. Build with the TranslationFile feature first.""", __doc__)
    p.add_argument("proyecto", metavar="PROJECT", nargs="?", default=".", help=tr("folder containing app.json", "carpeta con app.json"))
    p.add_argument("--max", type=int, default=15, help=tr("labels listed per language (default 15)", "etiquetas que se listan por idioma (por defecto 15)"))
    args = p.parse_args(argv)
    proyecto = Path(args.proyecto).resolve()
    generados = sorted(proyecto.rglob("*.g.xlf"))
    if not generados:
        print(tr("No *.g.xlf under {}. Enable TranslationFile in app.json and build.",
                 "No hay ningún *.g.xlf en {}. Activa TranslationFile en app.json y compila.").format(proyecto), file=sys.stderr)
        return 2
    falta_alguna = False
    for generado in generados:
        try:
            base = {k: v for group in unidades(generado).values() for k, v in group.items()}
        except ET.ParseError as fallo:
            print(tr("Cannot read {}: {}", "No se puede leer {}: {}").format(generado, fallo), file=sys.stderr)
            return 2
        idiomas = [f for f in sorted(generado.parent.glob("*.xlf")) if not f.name.endswith(".g.xlf")]
        print(tr("{} · {} labels · {} language files", "{} · {} etiquetas · {} ficheros de idioma").format(
            generado.relative_to(proyecto).as_posix(), len(base), len(idiomas)))
        for fichero in idiomas:
            try:
                groups = unidades(fichero)
            except ET.ParseError as fallo:
                print(tr("   {}: unreadable ({})", "   {}: ilegible ({})").format(fichero.name, fallo))
                falta_alguna = True
                continue
            for idioma, traducido in groups.items():
                faltan = [clave for clave in base
                          if clave not in traducido or not traducido[clave][1].strip() or traducido[clave][2] in PENDIENTE]
                cambiadas = [clave for clave in base if clave in traducido and clave not in faltan and traducido[clave][0] != base[clave][0]]
                sobran = [clave for clave in traducido if clave not in base]
                falta_alguna |= bool(faltan)
                print(tr("   {} ({}): {} missing, {} with a changed source, {} stale",
                         "   {} ({}): {} sin traducir, {} con el origen cambiado, {} obsoletas").format(
                    fichero.name, idioma or "?", len(faltan), len(cambiadas), len(sobran)))
                for marca, claves in (("MISSING", faltan), ("CHANGED", cambiadas), ("STALE", sobran)):
                    for clave in claves[: args.max]:
                        print(f"      {marca}  {clave}  {(base.get(clave) or traducido[clave])[0]!r}")
                    if len(claves) > args.max:
                        print(tr("      … {} more", "      … y {} más").format(len(claves) - args.max))
    return 1 if falta_alguna else 0


if __name__ == "__main__":
    sys.exit(main())
