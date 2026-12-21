#!/usr/bin/env python3
"""Compara los objetos de una app AL con lo que conceden sus conjuntos de permisos.

    al_permisos.py [RAIZ]      una app o una carpeta con varias

Un objeto propio sin entrada en ningún permissionset de la app es un error (sale con 1).
Las tablas ajenas que usa el código se listan como información: sus permisos llegan por
los conjuntos del usuario o por permisos indirectos. Es un análisis de texto; no sustituye
a una prueba con el rol real. Sale con 2 si no hay ningún app.json.
"""
import re
import sys
from pathlib import Path

from al_cli import localized, parser, tr

NOMBRE = r'("[^"]+"|[A-Za-z_]\w*)'
OBJETO = re.compile(r"^\s*(table|codeunit|page|report|query|xmlport)\s+\d+\s+" + NOMBRE, re.I | re.M)
CONJUNTO = re.compile(r"^\s*(permissionset|permissionsetextension)\s+\d+\s+" + NOMBRE, re.I | re.M)
ENTRADA = re.compile(r"\b(tabledata|table|codeunit|page|report|query|xmlport)\s+(\"[^\"]+\"|\*|[A-Za-z_]\w*)\s*=\s*([RIMDXrimdx]+)", re.I)
REGISTRO = re.compile(r":\s*Record\s+" + NOMBRE, re.I)
COMENTARIO = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)


def limpio(nombre):
    return nombre.strip('"').lower()


def analizar(app):
    """Devuelve (objetos propios, entradas concedidas, tablas ajenas usadas, nº de conjuntos)."""
    propios, concedido, usados, conjuntos = {}, {}, {}, 0
    for fichero in sorted(app.rglob("*.al")):
        if any(parte.startswith(".") for parte in fichero.relative_to(app).parts):
            continue
        texto = COMENTARIO.sub("", fichero.read_text(encoding="utf-8-sig", errors="replace"))
        es_temporal = re.search(r"\bTableType\s*=\s*Temporary\b", texto, re.I)
        del_sistema = re.search(r"\bSubtype\s*=\s*(Test|TestRunner|Install|Upgrade)\b", texto, re.I)
        for tipo, nombre in OBJETO.findall(texto):
            if (tipo.lower() == "table" and es_temporal) or (tipo.lower() == "codeunit" and del_sistema):
                continue  # ni las tablas temporales ni los codeunits que lanza el sistema necesitan entrada
            propios[(tipo.lower(), limpio(nombre))] = (nombre, fichero)
        if CONJUNTO.search(texto):
            conjuntos += len(CONJUNTO.findall(texto))
            for tipo, nombre, derechos in ENTRADA.findall(texto):
                concedido.setdefault((tipo.lower(), limpio(nombre)), set()).update(derechos)
        for nombre in REGISTRO.findall(texto):
            usados.setdefault(limpio(nombre), nombre)
    return propios, concedido, usados, conjuntos


def revisar(app, raiz):
    propios, concedido, usados, conjuntos = analizar(app)
    etiqueta = app.relative_to(raiz).as_posix() if app != raiz else app.name
    print(tr("{} · {} objects · {} permission sets", "{} · {} objetos · {} conjuntos de permisos").format(etiqueta, len(propios), conjuntos))
    faltan = []
    for (tipo, clave), (nombre, fichero) in sorted(propios.items()):
        clases = ("tabledata",) if tipo == "table" else (tipo,)
        if not any((clase, clave) in concedido or (clase, "*") in concedido for clase in clases):
            faltan.append((clases[0], nombre, fichero))
    for clase, nombre, fichero in faltan:
        print(tr("   MISSING  {} {} has no entry in this app's permission sets ({})",
                 "   FALTA  {} {} no tiene entrada en los conjuntos de esta app ({})").format(clase, nombre, fichero.relative_to(app).as_posix()))
    ajenas = sorted(nombre for clave, nombre in usados.items() if ("table", clave) not in propios)
    if ajenas:
        print(tr("   Other tables used by the code (check the real role or indirect permissions): {}",
                 "   Tablas ajenas que usa el código (comprueba el rol real o los permisos indirectos): {}").format(", ".join(ajenas)))
    if not faltan:
        print(tr("   every object is covered", "   todos los objetos están cubiertos"))
    return bool(faltan)


@localized
def main(argv=None):
    p = parser("""Compare the objects an AL app declares with what its permission sets grant.
An own object with no entry is an error (exit 1). Tables from other apps used by the code are
listed for review. Text analysis only. Test with the real role before release. Exit 2 without app.json.""", __doc__)
    p.add_argument("raiz", metavar="ROOT", nargs="?", default=".", help=tr("app folder or a folder with several apps", "una app o una carpeta con varias"))
    args = p.parse_args(argv)
    raiz = Path(args.raiz).resolve()
    apps = sorted(m.parent for m in raiz.rglob("app.json") if not any(x.startswith(".") for x in m.relative_to(raiz).parts))
    if not apps:
        print(tr("No app.json under {}", "No hay ningún app.json en {}").format(raiz), file=sys.stderr)
        return 2
    return 1 if any([revisar(app, raiz) for app in apps]) else 0


if __name__ == "__main__":
    sys.exit(main())
