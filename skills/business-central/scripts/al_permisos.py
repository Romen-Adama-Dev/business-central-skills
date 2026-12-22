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
import zipfile
import al_simbolos as symbols
from pathlib import Path

from al_cli import localized, parser, tr

NOMBRE = r'("(?:""|[^"])+"|[A-Za-z_]\w*)'
OBJETO = re.compile(r"^\s*(table|codeunit|page|report|query|xmlport)\s+\d+\s+" + NOMBRE, re.I | re.M)
CONJUNTO = re.compile(r"^\s*(permissionset|permissionsetextension)\s+\d+\s+" + NOMBRE, re.I | re.M)
ENTRADA = re.compile(r'\b(tabledata|table|codeunit|page|report|query|xmlport)\s+("(?:""|[^"])+"|\*|[A-Za-z_]\w*)\s*=\s*([RIMDXrimdx]+)', re.I)
REGISTRO = re.compile(r":\s*Record\s+" + NOMBRE, re.I)


def limpio(nombre):
    return (nombre[1:-1].replace('""', '"') if nombre.startswith('"') else nombre).lower()


def includes(text):
    for body in re.findall(r"\bIncludedPermissionSets\s*=([^;]+);", text, re.I):
        for name in re.findall(NOMBRE, re.sub(r"#[a-fA-F0-9-]{32,36}#", "", body)):
            yield limpio(name)


def resolve(folder, pending, grants):
    catalog = {}
    for item in symbols.objetos(folder):
        if item["tipo"] == "permissionset":
            catalog.setdefault(item["datos"]["Name"].lower(), []).append(item)
    seen = set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        matches = catalog.get(name, [])
        source = ""
        if len(matches) == 1:
            obj = matches[0]
            filename = obj["datos"].get("ReferenceSourceFileName")
            if filename:
                with zipfile.ZipFile(obj["paquete"]) as archive:
                    paths = [key for key in archive.namelist()
                             if key.replace("%20", " ").endswith(filename)]
                    if len(paths) == 1:
                        source = symbols.permission_text(archive.read(paths[0]).decode("utf-8-sig"))
        if not source or re.search(r"\bExcludedPermissionSets\s*=", source, re.I):
            print(tr("Unresolved set:", "Conjunto sin resolver:"), name)
            continue
        print(tr("Included set:", "Conjunto incluido:"), name)
        pending.update(includes(source))
        for kind, obj, rights in ENTRADA.findall(source):
            grants.setdefault((kind.lower(), limpio(obj)), set()).update(rights)


def analizar(app, folder=None):
    """Devuelve (objetos propios, entradas concedidas, tablas ajenas usadas, nº de conjuntos)."""
    pending = set()
    propios, concedido, usados, conjuntos = {}, {}, {}, 0
    for fichero in sorted(app.rglob("*.al")):
        if any(parte.startswith(".") for parte in fichero.relative_to(app).parts):
            continue
        texto = symbols.permission_text(fichero.read_text(encoding="utf-8-sig", errors="replace"))
        es_temporal = re.search(r"\bTableType\s*=\s*Temporary\b", texto, re.I)
        del_sistema = re.search(r"\bSubtype\s*=\s*(Test|TestRunner|Install|Upgrade)\b", texto, re.I)
        for tipo, nombre in OBJETO.findall(texto):
            if (tipo.lower() == "table" and es_temporal) or (tipo.lower() == "codeunit" and del_sistema):
                continue  # ni las tablas temporales ni los codeunits que lanza el sistema necesitan entrada
            propios[(tipo.lower(), limpio(nombre))] = (nombre, fichero)
        if CONJUNTO.search(texto):
            if re.search(r"\bExcludedPermissionSets\s*=", texto, re.I):
                print(tr("Exclusions present. Check the effective role.", "Hay exclusiones. Comprueba el rol efectivo."))
            else:
                pending.update(includes(texto))
            conjuntos += len(CONJUNTO.findall(texto))
            for tipo, nombre, derechos in ENTRADA.findall(texto):
                concedido.setdefault((tipo.lower(), limpio(nombre)), set()).update(derechos)
        for nombre in REGISTRO.findall(texto):
            usados.setdefault(limpio(nombre), nombre)
    if folder and pending:
        resolve(folder, pending, concedido)
    return propios, concedido, usados, conjuntos


def revisar(app, raiz, folder=None):
    pending = set()
    propios, concedido, usados, conjuntos = analizar(app, folder)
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
    if folder:
        for name in ajenas:
            rights = concedido.get(("tabledata", limpio(name)), set()) | concedido.get(("tabledata", "*"), set())
            print("   tabledata", name, "".join(sorted(rights)) or "?")
    if ajenas:
        print(tr("   Other tables used by the code (check the real role or indirect permissions): {}",
                 "   Tablas ajenas que usa el código (comprueba el rol real o los permisos indirectos): {}").format(", ".join(ajenas)))
    if not faltan and propios:
        print(tr("   every object is covered", "   todos los objetos están cubiertos"))
    return bool(faltan)


@localized
def main(argv=None):
    p = parser("""Compare the objects an AL app declares with what its permission sets grant.
An own object with no entry is an error (exit 1). Tables from other apps used by the code are
listed for review. Text analysis only. Test with the real role before release. Exit 2 without app.json.""", __doc__)
    p.add_argument("raiz", metavar="ROOT", nargs="?", default=".", help=tr("app folder or a folder with several apps", "una app o una carpeta con varias"))
    p.add_argument("--symbols", "--simbolos", type=Path, help=tr("resolve included sets", "resolver conjuntos incluidos"))
    args = p.parse_args(argv)
    raiz = Path(args.raiz).resolve()
    if args.symbols and not any(args.symbols.glob("*.app")):
        print(tr("No symbol packages", "No hay paquetes de símbolos"), file=sys.stderr)
        return 2
    apps = sorted(m.parent for m in raiz.rglob("app.json") if not any(x.startswith(".") for x in m.relative_to(raiz).parts))
    if not apps:
        print(tr("No app.json under {}", "No hay ningún app.json en {}").format(raiz), file=sys.stderr)
        return 2
    return 1 if any([revisar(app, raiz, args.symbols) for app in apps]) else 0


if __name__ == "__main__":
    sys.exit(main())
