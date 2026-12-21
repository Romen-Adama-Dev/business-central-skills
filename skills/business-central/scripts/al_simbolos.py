#!/usr/bin/env python3
"""Consulta los símbolos (.app) de un proyecto AL sin conexión: lo que existe de verdad.

    al_simbolos.py buscar  <texto> [--tipo table|page|codeunit|report|query|enum|interface|xmlport]
    al_simbolos.py campos  <tabla> [filtro]      campos con número y tipo, incluidos los de extensiones
    al_simbolos.py eventos <objeto> [filtro]     eventos publicados, con el suscriptor ya escrito
    al_simbolos.py metodos <objeto> [filtro]     procedimientos que se pueden llamar
    al_simbolos.py fuente  <objeto> [--buscar TEXTO] [--lineas 120-180]   código fuente del paquete

Opciones comunes: --simbolos DIR (por defecto ./.alpackages), --tipo, --max N.
<objeto> y <tabla> son el nombre exacto o el ID; si no hay coincidencia exacta se
listan los parecidos. Sale con 1 si no encuentra nada y con 2 si faltan símbolos.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

from al_cli import localized, parser, tr

GRUPOS = {
    "Tables": "table", "Codeunits": "codeunit", "Pages": "page", "Reports": "report", "Queries": "query",
    "XmlPorts": "xmlport", "EnumTypes": "enum", "Interfaces": "interface", "PermissionSets": "permissionset",
    "TableExtensions": "tableextension", "PageExtensions": "pageextension", "ReportExtensions": "reportextension",
    "EnumExtensionTypes": "enumextension",
}
REFERENCIA = {"table": "Database", "codeunit": "Codeunit", "page": "Page", "report": "Report", "query": "Query", "xmlport": "XmlPort"}
ATRIBUTOS_EVENTO = ("IntegrationEvent", "BusinessEvent", "InternalEvent")


def version(texto):
    return [int(n) for n in re.findall(r"\d+", texto)]


def paquetes(carpeta):
    """Un paquete por app (el de versión más alta), con su índice de símbolos."""
    elegidos = {}
    for ruta in sorted(Path(carpeta).glob("*.app")):
        try:
            with zipfile.ZipFile(ruta) as z:
                indice = json.loads(z.read("SymbolReference.json").decode("utf-8-sig"))
        except (zipfile.BadZipFile, KeyError, ValueError):
            continue  # paquete de runtime o sin símbolos
        clave = (indice.get("Publisher"), indice.get("Name"))
        if clave not in elegidos or version(indice.get("Version", "")) > version(elegidos[clave][1].get("Version", "")):
            elegidos[clave] = (ruta, indice)
    return list(elegidos.values())


def recorrer(nodo, espacio=""):
    for grupo, tipo in GRUPOS.items():
        for objeto in nodo.get(grupo) or []:
            yield tipo, espacio, objeto
    for hijo in nodo.get("Namespaces") or []:
        yield from recorrer(hijo, f"{espacio}.{hijo.get('Name', '')}".strip("."))


def objetos(carpeta):
    for ruta, indice in paquetes(carpeta):
        for tipo, espacio, objeto in recorrer(indice):
            yield {"tipo": tipo, "espacio": espacio, "datos": objeto, "paquete": ruta, "app": indice.get("Name", ruta.stem)}


def citar(nombre):
    return nombre if re.fullmatch(r"[A-Za-z_]\w*", nombre or "") else f'"{nombre}"'


def tipo_al(definicion):
    if not definicion:
        return ""
    texto = definicion.get("Name", "")
    subtipo = definicion.get("Subtype")
    if subtipo and subtipo.get("Name"):
        texto += " " + citar(subtipo["Name"])
    if definicion.get("Temporary"):
        texto += " temporary"
    argumentos = definicion.get("TypeArguments")
    if argumentos:
        texto += " of [" + ", ".join(tipo_al(a) for a in argumentos) + "]"
    if definicion.get("ArrayDimensions"):
        texto = f"array[{', '.join(map(str, definicion['ArrayDimensions']))}] of {texto}"
    return texto


def firma(metodo):
    parametros = "; ".join(f"{'var ' if p.get('IsVar') else ''}{citar(p['Name'])}: {tipo_al(p.get('TypeDefinition'))}"
                           for p in metodo.get("Parameters") or [])
    retorno = tipo_al(metodo.get("ReturnTypeDefinition"))
    return f"{metodo['Name']}({parametros})" + (f": {retorno}" if retorno and retorno.lower() != "none" else "")


def atributo_evento(metodo):
    return next((a["Name"] for a in metodo.get("Attributes") or [] if a.get("Name") in ATRIBUTOS_EVENTO), None)


def localizar(carpeta, nombre, tipos=None):
    """Devuelve (exactos, parecidos) para un nombre o ID."""
    exactos, parecidos = [], []
    buscado = nombre.strip('"').lower()
    for o in objetos(carpeta):
        if tipos and o["tipo"] not in tipos:
            continue
        propio = str(o["datos"].get("Name", "")).lower()
        if propio == buscado or (buscado.isdigit() and o["datos"].get("Id") == int(buscado)):
            exactos.append(o)
        elif buscado in propio:
            parecidos.append(o)
    return exactos, parecidos


def linea_objeto(o):
    d = o["datos"]
    destino = d.get("TargetObject") or d.get("Target")
    extra = f" extends {citar(destino)}" if destino else ""
    espacio = f" · namespace {o['espacio']}" if o["espacio"] else ""
    return f"{o['tipo']} {d.get('Id', '')} {citar(d.get('Name', ''))}{extra} · {o['app']}{espacio}"


def elegir(args, tipos=None):
    exactos, parecidos = localizar(args.simbolos, args.nombre, tipos or ({args.tipo} if args.tipo else None))
    if not exactos:
        if parecidos:
            print(tr(
                    "No exact match for \"{}\". Similar objects:",
                    "No hay ningún objeto llamado exactamente «{}». Parecidos:").format(args.nombre))
            for o in parecidos[: args.max]:
                print("  ", linea_objeto(o))
        else:
            print(tr(
                    "\"{}\" not found in {}. Verify before use.",
                    "«{}» no existe en los símbolos de {}. No lo uses sin confirmarlo.").format(args.nombre, args.simbolos))
        return None
    return exactos


def filtrar(elementos, filtro):
    return [e for e in elementos if not filtro or filtro.lower() in e["Name"].lower()]


def cmd_buscar(args):
    exactos, parecidos = localizar(args.simbolos, args.nombre, {args.tipo} if args.tipo else None)
    todos = exactos + parecidos
    for o in todos[: args.max]:
        print(linea_objeto(o))
    if len(todos) > args.max:
        print(tr("… {} more. Refine the query or use --type.", "… y {} más; afina el texto o usa --tipo.").format(len(todos) - args.max))
    if not todos:
        print(tr("No names containing \"{}\" in {}.", "Nada contiene «{}» en los símbolos de {}.").format(args.nombre, args.simbolos))
    return 0 if todos else 1


def cmd_campos(args):
    tablas = elegir(args, {"table"})
    if not tablas:
        return 1
    any_match = False
    for tabla in tablas:
        print(linea_objeto(tabla))
        nombre = tabla["datos"]["Name"].lower()
        filas = [(c, "") for c in tabla["datos"].get("Fields") or []]
        for o in objetos(args.simbolos):
            destino = str(o["datos"].get("TargetObject") or o["datos"].get("Target") or "").lower()
            if o["tipo"] == "tableextension" and re.sub(r"^#[0-9a-f-]{32,36}#", "", destino) == nombre:
                filas += [(c, f"   ← {o['app']}") for c in o["datos"].get("Fields") or []]
        filas = [(c, origen) for c, origen in filas if not args.filtro or args.filtro.lower() in c["Name"].lower()]
        any_match |= bool(filas)
        for campo, origen in filas[: args.max]:
            clase = next((p["Value"] for p in campo.get("Properties") or [] if p.get("Name") == "FieldClass"), "")
            print(f"   {campo.get('Id', ''):>10}  {citar(campo['Name'])}: {tipo_al(campo.get('TypeDefinition'))}"
                  f"{'  [' + clase + ']' if clase and clase != 'Normal' else ''}{origen}")
        if len(filas) > args.max:
            print(tr(
                    "   … {} more fields. Filter or increase --max.",
                    "   … y {} campos más; pasa un filtro o sube --max.").format(len(filas) - args.max))
        if not filas:
            print(tr("   No fields matching \"{}\".", "   Ningún campo contiene «{}».").format(args.filtro))
    return 0 if any_match else 1


def cmd_eventos(args):
    encontrados = elegir(args)
    if not encontrados:
        return 1
    hubo = False
    for o in encontrados:
        eventos = filtrar([m for m in o["datos"].get("Methods") or [] if atributo_evento(m)], args.filtro)
        print(tr("{} · {} events", "{} · {} eventos").format(linea_objeto(o), len(eventos)))
        referencia = REFERENCIA.get(o["tipo"])
        for metodo in eventos[: args.max]:
            hubo = True
            clase = atributo_evento(metodo)
            if clase == "InternalEvent" or not referencia:
                print(tr(
                    "   [{}] {}   (unavailable to external subscribers)",
                    "   [{}] {}   (no se puede suscribir desde otra app)").format(clase, firma(metodo)))
                continue
            print(f"   [EventSubscriber(ObjectType::{o['tipo'].capitalize()}, {referencia}::{citar(o['datos']['Name'])}, {metodo['Name']}, '', false, false)]")
            print(f"   local procedure {firma(metodo)}")
        if len(eventos) > args.max:
            print(tr(
                    "   … {} more. Filter by name (e.g. OnAfter) or increase --max.",
                    "   … y {} más; pasa un filtro (p. ej. OnAfter) o sube --max.").format(len(eventos) - args.max))
        if o["tipo"] == "table":
            print(tr(
                    "   Implicit OnBefore/OnAfter table events (Insert, Modify, Delete, Rename, Validate) are omitted.",
                    "   Además, toda tabla publica OnBefore/OnAfter + Insert, Modify, Delete, Rename y Validate «Event» (no salen en los símbolos)."))
    return 0 if hubo else 1


def cmd_metodos(args):
    encontrados = elegir(args)
    if not encontrados:
        return 1
    hubo = False
    for o in encontrados:
        metodos = filtrar([m for m in o["datos"].get("Methods") or []
                           if not atributo_evento(m) and not m.get("IsLocal") and not m.get("IsInternal")], args.filtro)
        print(tr("{} · {} accessible procedures", "{} · {} procedimientos accesibles").format(linea_objeto(o), len(metodos)))
        hubo |= bool(metodos)
        for metodo in metodos[: args.max]:
            print("   procedure", firma(metodo))
        if len(metodos) > args.max:
            print(tr("   … {} more. Filter or increase --max.", "   … y {} más; pasa un filtro o sube --max.").format(len(metodos) - args.max))
    return 0 if hubo else 1


def cmd_fuente(args):
    encontrados = elegir(args)
    if not encontrados:
        return 1
    if len(encontrados) != 1:
        print(tr(
                    "Ambiguous object. Specify --type or isolate the dependency.",
                    "Objeto ambiguo. Usa --tipo o aísla los símbolos de la dependencia."))
        return 1
    o = encontrados[0]
    relativo = o["datos"].get("ReferenceSourceFileName")
    with zipfile.ZipFile(o["paquete"]) as z:
        entrada = next((n for n in z.namelist() if relativo and n.replace("%20", " ").endswith(relativo)), None)
        if not entrada:
            print(tr(
                    "{}: no source available in this package (symbols only).",
                    "{}: el paquete no incluye el código fuente de este objeto (solo símbolos).").format(linea_objeto(o)))
            return 1
        lineas = z.read(entrada).decode("utf-8-sig", errors="replace").splitlines()
    print(tr("{} · {} · {} lines", "{} · {} · {} líneas").format(linea_objeto(o), entrada, len(lineas)))
    if args.buscar:
        aciertos = [i for i, texto in enumerate(lineas, 1) if args.buscar.lower() in texto.lower()]
        for i in aciertos[: args.max]:
            print(f"{i:>6}: {lineas[i - 1].rstrip()}")
        if len(aciertos) > args.max:
            print(tr(
                    "… {} more lines. Refine --find or increase --max.",
                    "… y {} líneas más; afina --buscar o sube --max.").format(len(aciertos) - args.max))
        if not aciertos:
            print(tr("\"{}\" not found in the file.", "«{}» no aparece en el fichero.").format(args.buscar))
        return 0 if aciertos else 1
    desde, hasta = 1, min(len(lineas), 80)
    if args.lineas:
        desde, _, hasta = args.lineas.partition("-")
        desde, hasta = int(desde), min(len(lineas), int(hasta or desde))
    for i in range(desde, hasta + 1):
        print(f"{i:>6}: {lineas[i - 1].rstrip()}")
    if not args.lineas and len(lineas) > hasta:
        print(tr(
                    "… continues to line {}. Use --lines A-B or --find TEXT.",
                    "… sigue hasta la línea {}; usa --lineas A-B o --buscar TEXTO.").format(len(lineas)))
    return 0


@localized
def main(argv=None):
    p = parser("""Read AL symbols offline from local .app packages.
  search TEXT                 match object names or IDs
  fields TABLE [FILTER]       list fields including extensions
  events OBJECT [FILTER]      show events and draft subscribers
  methods OBJECT [FILTER]     list procedures
  source OBJECT               show source when available
Use exact names or IDs except with search. Exit 1 for no match, 2 for missing packages.""", __doc__)
    aliases = dict(search="buscar", fields="campos", events="eventos", methods="metodos", source="fuente")
    p.add_argument("orden", choices=[*aliases, *aliases.values()])
    p.add_argument("nombre", metavar="NAME", help=tr(
                    "exact name or ID, or partial name for search",
                    "nombre exacto o ID del objeto; en «buscar», el texto a buscar"))
    p.add_argument("filtro", metavar="FILTER", nargs="?", help=tr("field, event or method substring", "texto que debe contener el campo, evento o procedimiento"))
    p.add_argument("--symbols", "--simbolos", dest="simbolos", metavar="DIR", default=".alpackages", help=tr("folder with symbol packages", "carpeta con los .app de símbolos"))
    p.add_argument("--type", "--tipo", dest="tipo", choices=sorted(set(GRUPOS.values())), help=tr("restrict to one object type", "limita a un tipo de objeto"))
    p.add_argument("--find", "--buscar", dest="buscar", metavar="TEXT", help=tr(
                    "(source) show only lines containing this text",
                    "(fuente) muestra solo las líneas que contienen este texto"))
    p.add_argument("--lines", "--lineas", dest="lineas", metavar="A-B", help=tr("(source) line range, e.g. 120-180", "(fuente) rango de líneas, p. ej. 120-180"))
    p.add_argument("--max", type=int, default=40, help=tr("result limit (default 40)", "resultados que se listan (por defecto 40)"))
    args = p.parse_args(argv)
    args.orden = aliases.get(args.orden, args.orden)
    if args.max < 1:
        p.error(tr("--max must be positive", "--max debe ser positivo"))
    if args.lineas:
        if not re.fullmatch(r"[1-9]\d*(?:-[1-9]\d*)?", args.lineas):
            p.error("--lines A-B")
        inicio, _, fin = args.lineas.partition("-")
        if fin and int(fin) < int(inicio):
            p.error("--lines A-B (A <= B)")
    if not list(Path(args.simbolos).glob("*.app")):
        print(tr(
                    "No symbols in {}. Use --symbols DIR or download the packages first.",
                    "No hay símbolos en {}. Pasa --simbolos DIR o descárgalos antes.").format(Path(args.simbolos).resolve()), file=sys.stderr)
        return 2
    return {"buscar": cmd_buscar, "campos": cmd_campos, "eventos": cmd_eventos, "metodos": cmd_metodos, "fuente": cmd_fuente}[args.orden](args)


if __name__ == "__main__":
    sys.exit(main())
