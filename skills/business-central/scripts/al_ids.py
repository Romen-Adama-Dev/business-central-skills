#!/usr/bin/env python3
"""Inventario de IDs de objeto de una o varias extensiones AL.

    al_ids.py [carpeta]                       informe: rangos, usados, choques, fuera de rango
    al_ids.py [carpeta] --siguiente codeunit  primer ID libre de ese tipo (--cuantos N para varios)

Busca cada app.json bajo la carpeta (una app por app.json) y lee sus .al. Comprueba:
  - dos objetos del mismo tipo con el mismo ID, dentro de una app o entre apps del repo;
  - IDs de objeto fuera de los idRanges de su app.json;
  - el mismo número de campo añadido dos veces a la misma tabla base;
  - (aviso) campos de tableextension y valores de enumextension fuera de los idRanges.

Sale con 1 si encuentra algún choque u objeto fuera de rango; los avisos no cuentan.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CON_ID = ("table", "tableextension", "page", "pageextension", "codeunit", "report", "reportextension",
          "xmlport", "query", "enum", "enumextension", "permissionset", "permissionsetextension")
OBJETO = re.compile(
    r'^\s*(?P<tipo>' + "|".join(sorted(CON_ID, key=len, reverse=True)) + r')\s+(?P<id>\d+)\s+(?P<nombre>"[^"]+"|\w+)'
    r'(?:\s+extends\s+(?P<base>"[^"]+"|\w+))?', re.IGNORECASE)
CAMPO = re.compile(r'^\s*field\(\s*(\d+)\s*;', re.IGNORECASE)
VALOR = re.compile(r'^\s*value\(\s*(\d+)\s*;', re.IGNORECASE)
IGNORAR = {".git", ".alpackages", ".snapshots", "node_modules", ".altestrunner"}


def sin_comentarios(texto):
    texto = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group().count("\n"), texto, flags=re.S)
    return re.sub(r"//[^\n]*", "", texto)


def ficheros_al(carpeta, otras_apps):
    for ruta in sorted(carpeta.rglob("*.al")):
        partes = ruta.relative_to(carpeta).parts
        if any(p in IGNORAR or p.startswith(".alpackages") for p in partes):
            continue
        if any(otra in ruta.parents for otra in otras_apps):
            continue
        yield ruta


def leer_app(carpeta, otras_apps):
    manifiesto = json.loads((carpeta / "app.json").read_text(encoding="utf-8-sig"))
    rangos = [(r["from"], r["to"]) for r in manifiesto.get("idRanges", [])]
    if not rangos and "idRange" in manifiesto:
        rangos = [(manifiesto["idRange"]["from"], manifiesto["idRange"]["to"])]
    objetos, miembros = [], []
    for ruta in ficheros_al(carpeta, otras_apps):
        actual = None
        lineas = sin_comentarios(ruta.read_text(encoding="utf-8-sig", errors="replace")).splitlines()
        for numero, linea in enumerate(lineas, 1):
            m = OBJETO.match(linea)
            if m:
                actual = {"tipo": m["tipo"].lower(), "id": int(m["id"]), "nombre": m["nombre"].strip('"'),
                          "base": (m["base"] or "").strip('"'), "fichero": ruta, "linea": numero}
                objetos.append(actual)
                continue
            if actual and actual["tipo"] in ("tableextension", "enumextension"):
                patron = CAMPO if actual["tipo"] == "tableextension" else VALOR
                m = patron.match(linea)
                if m:
                    miembros.append({"objeto": actual, "id": int(m.group(1)), "fichero": ruta, "linea": numero})
    return {"carpeta": carpeta, "nombre": manifiesto.get("name", carpeta.name), "rangos": rangos,
            "objetos": objetos, "miembros": miembros}


def en_rango(numero, rangos):
    return any(desde <= numero <= hasta for desde, hasta in rangos)


def tramos(numeros):
    """[1,2,3,7] -> '1-3, 7'"""
    salida, inicio, previo = [], None, None
    for n in sorted(set(numeros)):
        if inicio is None:
            inicio = previo = n
        elif n == previo + 1:
            previo = n
        else:
            salida.append((inicio, previo))
            inicio = previo = n
    if inicio is not None:
        salida.append((inicio, previo))
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in salida)


def libres(app, tipo, cuantos, ocupados_fuera=()):
    usados = {o["id"] for o in app["objetos"] if o["tipo"] == tipo} | set(ocupados_fuera)
    propios = [o["id"] for o in app["objetos"] if o["tipo"] == tipo and en_rango(o["id"], app["rangos"])]
    tope = max(propios, default=-1)
    # Primero los que siguen al más alto ya usado; si el rango se acaba, los huecos anteriores.
    resultado = []
    for despues in (True, False):
        for desde, hasta in sorted(app["rangos"]):
            if despues:
                desde = max(desde, tope + 1)
            else:
                hasta = min(hasta, tope)
            for n in range(desde, hasta + 1):
                if n not in usados:
                    usados.add(n)
                    resultado.append(n)
                    if len(resultado) == cuantos:
                        return resultado
    return resultado


def revisar(apps, raiz):
    """Devuelve (problemas, avisos). Solo los problemas hacen fallar la comprobación."""
    problemas, avisos = [], []

    def sitio(o):
        return f"{o['fichero'].relative_to(raiz).as_posix()}:{o['linea']}"

    por_clave, campos_por_base = {}, {}
    for app in apps:
        for o in app["objetos"]:
            por_clave.setdefault((o["tipo"], o["id"]), []).append((app, o))
            if app["rangos"] and not en_rango(o["id"], app["rangos"]):
                problemas.append(f"FUERA DE RANGO  {o['tipo']} {o['id']} \"{o['nombre']}\" ({sitio(o)}); rangos de «{app['nombre']}»: {app['rangos']}")
        for m in app["miembros"]:
            o = m["objeto"]
            clase = "campo" if o["tipo"] == "tableextension" else "valor"
            donde = f"{m['fichero'].relative_to(raiz).as_posix()}:{m['linea']}"
            if app["rangos"] and not en_rango(m["id"], app["rangos"]):
                # El compilador solo valida contra idRanges los IDs de objeto; en campos y valores es higiene.
                avisos.append(f"AVISO  {clase} {m['id']} de {o['tipo']} \"{o['nombre']}\" fuera de los idRanges de la app ({donde})")
            campos_por_base.setdefault((o["tipo"], o["base"].lower(), m["id"]), []).append(donde)
    for (tipo, base, numero), sitios in campos_por_base.items():
        if base and len(sitios) > 1:
            clase = "campo" if tipo == "tableextension" else "valor"
            problemas.append(f"CHOQUE  {clase} {numero} añadido {len(sitios)} veces a \"{base}\": {', '.join(sitios)}")
    for (tipo, numero), casos in sorted(por_clave.items()):
        if len(casos) > 1:
            detalle = ", ".join(f"\"{o['nombre']}\" ({sitio(o)})" for _, o in casos)
            alcance = "entre apps del repo" if len({id(a) for a, _ in casos}) > 1 else "en la misma app"
            problemas.append(f"CHOQUE  {tipo} {numero} {alcance}: {detalle}")
    return problemas, avisos


def main(argv=None):
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("carpeta", nargs="?", default=".", help="repo o carpeta de la app (por defecto, la actual)")
    p.add_argument("--siguiente", "--next", metavar="TIPO", help="tipo de objeto del que se quiere el siguiente ID libre")
    p.add_argument("--cuantos", "--count", type=int, default=1, help="cuántos IDs libres devolver con --siguiente")
    args = p.parse_args(argv)

    raiz = Path(args.carpeta).resolve()
    carpetas = sorted({m.parent for m in raiz.rglob("app.json")
                       if not any(x in IGNORAR or x.startswith(".alpackages") for x in m.relative_to(raiz).parts)})
    if not carpetas:
        print(f"No hay ningún app.json bajo {raiz}", file=sys.stderr)
        return 2
    try:
        apps = [leer_app(c, [o for o in carpetas if o != c and c in o.parents]) for c in carpetas]
    except (OSError, ValueError, KeyError, TypeError) as error:
        p.error(str(error))

    if args.siguiente:
        tipo = args.siguiente.lower()
        if tipo not in CON_ID:
            print(f"Tipo desconocido: {tipo}. Tipos con ID: {', '.join(CON_ID)}", file=sys.stderr)
            return 2
        if args.cuantos < 1:
            p.error("--cuantos debe ser positivo")
        incompleto = False
        for app in apps:
            # Un ID vale para todo el tenant: se evitan también los que usan las otras apps del repo.
            fuera = {o["id"] for otra in apps if otra is not app for o in otra["objetos"] if o["tipo"] == tipo}
            encontrados = libres(app, tipo, args.cuantos, fuera)
            incompleto |= len(encontrados) < args.cuantos
            etiqueta = f"{app['nombre']}: " if len(apps) > 1 else ""
            print(etiqueta + (" ".join(map(str, encontrados)) if encontrados else f"sin IDs libres de {tipo} en {app['rangos']}"))
        return int(incompleto)

    for app in apps:
        relativa = app["carpeta"].relative_to(raiz).as_posix()
        print(f"== {app['nombre']} ({relativa}) · rangos: {', '.join(f'{a}-{b}' for a, b in app['rangos']) or 'sin idRanges'}")
        for tipo in CON_ID:
            ids = [o["id"] for o in app["objetos"] if o["tipo"] == tipo]
            if ids:
                print(f"   {tipo:<22} {len(ids):>4}  {tramos(ids)}")
    problemas, avisos = revisar(apps, raiz)
    for linea in problemas + avisos:
        print(linea)
    resumen = f"{len(problemas)} problemas" if problemas else "sin choques ni objetos fuera de rango"
    print(f"Resultado: {resumen}" + (f", {len(avisos)} avisos" if avisos else ""))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
