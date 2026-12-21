#!/usr/bin/env python3
"""Consulta los símbolos (.app) de un proyecto AL sin conexión: lo que existe de verdad.

    al_simbolos.py buscar  <texto> [--tipo table|page|codeunit|report|query|enum|interface|xmlport]
    al_simbolos.py campos  <tabla> [filtro]      campos con número y tipo, incluidos los de extensiones
    al_simbolos.py eventos <objeto> [filtro]     eventos publicados, con el suscriptor ya escrito
    al_simbolos.py metodos <objeto> [filtro]     procedimientos que se pueden llamar
    al_simbolos.py fuente  <objeto> [--buscar TEXTO] [--lineas 120-180]   código fuente del paquete
    al_simbolos.py controles <página> [filtro]   controles y acciones, para elegir el ancla de una extensión
    al_simbolos.py valores <enum> [filtro]       valores con ordinal, incluidos los de extensiones
    al_simbolos.py datos   <informe> [filtro]    dataitems, columnas y layouts de un informe
    al_simbolos.py permisos <conjunto>           conjuntos incluidos y permisos declarados en el fuente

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
CONTROLES = {1: "group", 2: "cuegroup", 3: "repeater", 4: "fixed", 5: "grid", 6: "part", 7: "systempart",
             8: "field", 9: "label", 10: "usercontrol"}
ACCIONES = {1: "group", 2: "action", 3: "separator", 4: "actionref", 5: "customaction"}
# Eventos de tabla que publica la plataforma; no figuran en los símbolos.
EVENTOS_TABLA = [(f"On{momento}{accion}Event", extra)
                 for accion, extra in (("Insert", ""), ("Modify", "x"), ("Delete", ""), ("Rename", "x"))
                 for momento in ("Before", "After")]


def propiedad(datos, nombre):
    return next((p.get("Value") for p in datos.get("Properties") or [] if p.get("Name") == nombre), None)


def sin_guid(destino):
    return re.sub(r"^#[0-9a-fA-F-]{32,36}#", "", str(destino or ""))


def extensiones(carpeta, tipo, nombre):
    for o in objetos(carpeta):
        destino = o["datos"].get("TargetObject") or o["datos"].get("Target")
        if o["tipo"] == tipo and sin_guid(destino).lower() == nombre.lower():
            yield o


def arbol(nodos, hijos, clases, nivel=0):
    """Aplana un árbol de controles o acciones en (nivel, clase, nodo)."""
    for nodo in nodos or []:
        clase = clases.get(nodo.get("Kind"), "area" if nodo.get("Kind") is None else f"kind {nodo['Kind']}")
        yield nivel, clase, nodo
        yield from arbol(nodo.get(hijos), hijos, clases, nivel + 1)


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
    return nombre if re.fullmatch(r"[A-Za-z_]\w*", nombre or "") else '"' + nombre.replace('"', '""') + '"'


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
            if o["tipo"] == "tableextension" and sin_guid(destino) == nombre:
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
            hubo |= eventos_tabla(o, args.filtro)
    return 0 if hubo else 1


def eventos_tabla(o, filtro):
    """Suscriptores a los eventos de tabla de la plataforma (no están en los símbolos)."""
    tabla = citar(o["datos"]["Name"])
    lineas = []
    for evento, extra in EVENTOS_TABLA:
        parametros = f"var Rec: Record {tabla}; " + (f"var xRec: Record {tabla}; " if extra else "") + "RunTrigger: Boolean"
        lineas.append((evento, "''", parametros))
    for momento in ("Before", "After"):
        lineas.append((f"On{momento}ValidateEvent", "'FIELD NAME'",
                       f"var Rec: Record {tabla}; var xRec: Record {tabla}; CurrFieldNo: Integer"))
    lineas = [x for x in lineas if not filtro or filtro.lower() in x[0].lower()]
    if lineas:
        print(tr("   Platform table events (not listed in symbols; compile to confirm):",
                 "   Eventos de tabla de la plataforma (no salen en los símbolos; compila para confirmar):"))
    for evento, elemento, parametros in lineas:
        print(f"   [EventSubscriber(ObjectType::Table, Database::{tabla}, {evento}, {elemento}, false, false)]")
        print(f"   local procedure {evento}({parametros})")
    if any(elemento != "''" for _, elemento, _ in lineas):
        print(tr("   Replace FIELD NAME with a field from the fields command.",
                 "   Sustituye FIELD NAME por un campo de la orden campos."))
    return bool(lineas)


def cmd_controles(args):
    paginas = elegir(args, {"page"})
    if not paginas:
        return 1
    hubo = False
    for pagina in paginas:
        print(linea_objeto(pagina))
        origenes = [(pagina["datos"].get("Controls"), pagina["datos"].get("Actions"), "")]
        for ext in extensiones(args.simbolos, "pageextension", pagina["datos"]["Name"]):
            origenes.append(([c for cambio in ext["datos"].get("ControlChanges") or [] for c in cambio.get("Controls") or []],
                             [a for cambio in ext["datos"].get("ActionChanges") or [] for a in cambio.get("Actions") or []],
                             f"   ← {ext['app']}"))
        filas = []
        for controles, acciones, origen in origenes:
            for hijos, clases, nodos in (("Controls", CONTROLES, controles), ("Actions", ACCIONES, acciones)):
                ruta = []
                for nivel, clase, nodo in arbol(nodos, hijos, clases):
                    ruta[nivel:] = [nodo.get("Name", "")]
                    if args.filtro and args.filtro.lower() not in nodo.get("Name", "").lower():
                        continue
                    expresion = propiedad(nodo, "SourceExpression")
                    detalle = f" = {expresion}" if expresion else ""
                    if args.filtro:
                        filas.append(f"   {clase}({citar(nodo.get('Name', ''))}){detalle}   in {' > '.join(ruta[:-1]) or '-'}{origen}")
                    else:
                        filas.append(f"   {'  ' * nivel}{clase}({citar(nodo.get('Name', ''))}){detalle}{origen}")
        hubo |= bool(filas)
        for fila in filas[: args.max]:
            print(fila)
        if len(filas) > args.max:
            print(tr("   … {} more. Filter or increase --max.", "   … y {} más; pasa un filtro o sube --max.").format(len(filas) - args.max))
        if not filas:
            print(tr("   No control or action matching \"{}\".", "   Ningún control o acción contiene «{}».").format(args.filtro or ""))
    return 0 if hubo else 1


def cmd_valores(args):
    enums = elegir(args, {"enum"})
    if not enums:
        return 1
    hubo = False
    for enum in enums:
        extensible = propiedad(enum["datos"], "Extensible") in ("1", "true", "True")
        print(linea_objeto(enum) + (" · extensible" if extensible else ""))
        filas = [(v, "") for v in enum["datos"].get("Values") or []]
        for ext in extensiones(args.simbolos, "enumextension", enum["datos"]["Name"]):
            filas += [(v, f"   ← {ext['app']}") for v in ext["datos"].get("Values") or []]
        filas = [(v, origen) for v, origen in filas if not args.filtro or args.filtro.lower() in v["Name"].lower()]
        hubo |= bool(filas)
        for valor, origen in filas[: args.max]:
            titulo = propiedad(valor, "Caption")
            print(f"   {valor.get('Ordinal', 0):>10}  {citar(valor['Name'])}"
                  f"{'  (' + titulo + ')' if titulo and titulo != valor['Name'] else ''}{origen}")
        if len(filas) > args.max:
            print(tr("   … {} more. Filter or increase --max.", "   … y {} más; pasa un filtro o sube --max.").format(len(filas) - args.max))
    return 0 if hubo else 1


def cmd_datos(args):
    informes = elegir(args, {"report"})
    if not informes:
        return 1
    hubo = False
    for informe in informes:
        print(linea_objeto(informe))
        filas = []
        for nivel, _, item in arbol(informe["datos"].get("DataItems"), "DataItems", {}):
            columnas = [c for c in item.get("Columns") or [] if not args.filtro or args.filtro.lower() in c["Name"].lower()]
            if args.filtro and not columnas and args.filtro.lower() not in item.get("Name", "").lower():
                continue
            filas.append(f"   {'  ' * nivel}dataitem({citar(item.get('Name', ''))}; {citar(item.get('RelatedTable') or '')})"
                         f" · {len(item.get('Columns') or [])} columns")
            filas += [f"   {'  ' * nivel}  column({citar(c['Name'])}): {tipo_al(c.get('TypeDefinition'))}" for c in columnas]
        hubo |= bool(filas)
        for fila in filas[: args.max]:
            print(fila)
        if len(filas) > args.max:
            print(tr("   … {} more. Filter by column or increase --max.", "   … y {} más; filtra por columna o sube --max.").format(len(filas) - args.max))
        for layout in informe["datos"].get("Layouts") or []:
            print(f"   layout {citar(layout.get('Name', ''))} · {propiedad(layout, 'Type') or '?'} · {propiedad(layout, 'LayoutFile') or ''}")
        for ext in extensiones(args.simbolos, "reportextension", informe["datos"]["Name"]):
            print(tr("   extended by {}", "   ampliado por {}").format(linea_objeto(ext)))
    return 0 if hubo else 1


def permission_text(text):
    """Keep quoted identifiers, ignore strings and comments when scanning grants."""
    tokens = r""""(?:""|[^"])*"|'(?:''|[^'])*'|//[^\n]*|/\*.*?\*/"""
    return re.sub(tokens, lambda m: m[0] if m[0].startswith('"') else ' ', text, flags=re.S)


def cmd_permisos(args):
    conjuntos = elegir(args, {"permissionset"})
    if not conjuntos:
        return 1
    for conjunto in conjuntos:
        d = conjunto["datos"]
        asignable = propiedad(d, "Assignable") in ("1", "true", "True")
        print(linea_objeto(conjunto) + (" · assignable" if asignable else ""))
        incluidos = propiedad(d, "IncludedPermissionSets")
        if incluidos:
            print("   IncludedPermissionSets =", re.sub(r"#[0-9a-fA-F-]{32,36}#", "", incluidos))
        relativo = d.get("ReferenceSourceFileName")
        with zipfile.ZipFile(conjunto["paquete"]) as z:
            entrada = next((n for n in z.namelist() if relativo and n.replace("%20", " ").endswith(relativo)), None)
            texto = z.read(entrada).decode("utf-8-sig", errors="replace") if entrada else ""
        entradas = [f"{clase} {objeto} = {derechos}" for clase, objeto, derechos in re.findall(
            r'\b(tabledata|table|codeunit|page|report|query|xmlport|system)\s+("(?:""|[^"])*"|[^\s=,;]+)\s*=\s*([RIMDXrimdx]+)', permission_text(texto), re.I)]
        entradas = [e for e in entradas if not args.filtro or args.filtro.lower() in e.lower()]
        for entrada in entradas[: args.max]:
            print("   ", " ".join(entrada.split()))
        if len(entradas) > args.max:
            print(tr("   … {} more. Filter or increase --max.", "   … y {} más; pasa un filtro o sube --max.").format(len(entradas) - args.max))
        if not texto:
            print(tr("Source unavailable. Rights unknown.", "Fuente no disponible. Derechos desconocidos."))
            if not d.get("Permissions"):
                continue
            print(tr("   {} direct entries. The package has no source, so object names and rights are not shown.",
                     "   {} entradas directas. El paquete no trae el fuente: no se muestran objetos ni derechos.").format(len(d["Permissions"])))
    return 0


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
  controls PAGE [FILTER]      controls and actions, to pick an extension anchor
  values ENUM [FILTER]        enum values with ordinals, including extensions
  dataset REPORT [FILTER]     data items, columns and layouts
  permissions SET [FILTER]    included sets and permissions declared in source
Use exact names or IDs except with search. Exit 1 for no match, 2 for missing packages.""", __doc__)
    aliases = dict(search="buscar", fields="campos", events="eventos", methods="metodos", source="fuente",
                   controls="controles", values="valores", dataset="datos", permissions="permisos")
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
    return {"buscar": cmd_buscar, "campos": cmd_campos, "eventos": cmd_eventos, "metodos": cmd_metodos, "fuente": cmd_fuente,
            "controles": cmd_controles, "valores": cmd_valores, "datos": cmd_datos, "permisos": cmd_permisos}[args.orden](args)


if __name__ == "__main__":
    sys.exit(main())
