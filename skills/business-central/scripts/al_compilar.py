#!/usr/bin/env python3
"""Compila una extensión AL sin abrir VS Code y resume errores y avisos.

    al_compilar.py [proyecto] [--simbolos DIR] [--salida DIR]
                   [--analizadores auto|ninguno|CodeCop,UICop,PerTenantExtensionCop,AppSourceCop]
                   [--ruleset FICHERO] [--cambiados] [--entrega] [--max N] [--alc RUTA]

Por defecto compila una COPIA del proyecto: el repo no cambia y el .app queda en
una carpeta temporal. Con --entrega compila en el sitio, como VS Code: actualiza
el .g.xlf y los layouts, deja el .app en la carpeta del proyecto y lista los
ficheros que el compilador ha tocado.

Sale con 0 si compila, 1 si hay errores de AL y 2 si falta algo del entorno.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ANALIZADORES = {
    "codecop": "Microsoft.Dynamics.Nav.CodeCop.dll",
    "uicop": "Microsoft.Dynamics.Nav.UICop.dll",
    "pertenantextensioncop": "Microsoft.Dynamics.Nav.PerTenantExtensionCop.dll",
    "appsourcecop": "Microsoft.Dynamics.Nav.AppSourceCop.dll",
}
NO_COPIAR = shutil.ignore_patterns(".git", ".env", ".env.*", "*.pfx", "*.key", ".alpackages*", "*.app", ".snapshots", "node_modules", ".altestrunner")
# Con ubicación: «ruta(12,5): error AL0118: …». Sin ella (manifiesto, símbolos): «error AL1022: …».
DIAGNOSTICO = re.compile(r"^(?:(?P<donde>.*?)(?:\((?P<lin>\d+),(?P<col>\d+)\))?: )?(?P<nivel>error|warning|info) (?P<regla>[A-Z]{2,4}\d{3,5}): (?P<texto>.*)$")


class Entorno(Exception):
    """Falta el compilador, .NET o los símbolos."""


def version(nombre):
    return [int(n) for n in re.findall(r"\d+", nombre)]


def carpetas_extension():
    casa = Path.home()
    for base in (".vscode", ".vscode-server", ".vscode-insiders", ".vscode-server-insiders"):
        yield from sorted((casa / base / "extensions").glob("ms-dynamics-smb.al-*"), key=lambda p: version(p.name), reverse=True)


def buscar_alc(indicado=None):
    indicado = indicado or os.environ.get("ALC")
    if indicado:
        ruta = Path(indicado).expanduser()
        if not ruta.is_file():
            raise Entorno(f"No existe el compilador indicado: {ruta}")
        return ruta.resolve()
    en_path = shutil.which("alc")
    if en_path:
        return Path(en_path)
    for ext in carpetas_extension():
        for relativo in ("bin/alc.dll", "bin/linux/alc", "bin/darwin/alc", "bin/win32/alc.exe"):
            if (ext / relativo).is_file():
                return ext / relativo
    for suelto in sorted(Path("/opt/al").rglob("alc")) if Path("/opt/al").is_dir() else []:
        if suelto.is_file():
            return suelto
    raise Entorno(
        "No encuentro el compilador AL (alc). Instala la extensión «AL Language» de VS Code, "
        "pasa --alc RUTA o define ALC."
    )


def dotnet_mayor(alc):
    config = alc.with_name("alc.runtimeconfig.json")
    if not config.is_file():
        return None
    marco = json.loads(config.read_text(encoding="utf-8-sig"))["runtimeOptions"]["framework"]["version"]
    return int(marco.split(".")[0])


def tiene_runtime(dotnet, mayor):
    try:
        salida = subprocess.run([str(dotnet), "--list-runtimes"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return False
    return re.search(rf"Microsoft\.NETCore\.App {mayor}\.", salida) is not None


def buscar_dotnet(mayor):
    exe = "dotnet.exe" if os.name == "nt" else "dotnet"
    if mayor is None:
        if shutil.which("dotnet"):
            return Path(shutil.which("dotnet"))
        raise Entorno("Falta dotnet en PATH y no hay alc.runtimeconfig.json.")
    candidatos = []
    if os.environ.get("DOTNET_ROOT"):
        candidatos.append(Path(os.environ["DOTNET_ROOT"]) / exe)
    if shutil.which("dotnet"):
        candidatos.append(Path(shutil.which("dotnet")))
    casa = Path.home()
    privados = [
        Path(os.environ.get("APPDATA", casa / "AppData/Roaming")) / "Code/User/globalStorage",
        casa / ".config/Code/User/globalStorage",
        casa / ".vscode-server/data/User/globalStorage",
    ]
    for base in privados:
        carpetas = (base / "ms-dotnettools.vscode-dotnet-runtime/.dotnet").glob(f"{mayor}.*")
        # Las carpetas «~aspnetcore» también sirven, pero la simple basta para alc.
        for carpeta in sorted(carpetas, key=lambda p: (version(p.name), "aspnetcore" not in p.name), reverse=True):
            candidatos.append(carpeta / exe)
    for candidato in candidatos:
        if candidato.is_file() and tiene_runtime(candidato, mayor):
            return candidato
    raise Entorno(f"Falta .NET {mayor}: abre VS Code una vez con la extensión AL para que lo descargue, o instálalo.")


def ajustes_vscode(proyecto):
    """Lee al.codeAnalyzers, al.ruleSetPath y al.packageCachePath sin exigir JSON estricto."""
    texto = ""
    for carpeta in (proyecto, proyecto.parent):
        for fichero in [carpeta / ".vscode/settings.json", *carpeta.glob("*.code-workspace")]:
            if fichero.is_file():
                texto += fichero.read_text(encoding="utf-8-sig", errors="replace") + "\n"
    analizadores = re.findall(r"\$\{(\w+Cop)\}", texto)
    ruleset = re.search(r'"al\.ruleSetPath"\s*:\s*"([^"]+)"', texto)
    cache = re.search(r'"al\.packageCachePath"\s*:\s*"([^"]+)"', texto)
    return analizadores, ruleset.group(1) if ruleset else None, cache.group(1) if cache else None


def dll_analizadores(alc, nombres):
    rutas = []
    for nombre in nombres:
        dll = ANALIZADORES.get(nombre.lower())
        if dll is None:
            # LinterCop u otro analizador externo: se pasa la ruta a su DLL.
            ruta = Path(nombre).expanduser()
        else:
            ruta = next((c for c in (alc.parent / dll, alc.parent / "Analyzers" / dll) if c.is_file()), alc.parent / dll)
        if not ruta.is_file():
            raise Entorno(f"No encuentro el analizador {nombre} ({ruta})")
        rutas.append(str(ruta))
    return rutas


def cambios_git(proyecto):
    try:
        salida = subprocess.run(["git", "-C", str(proyecto), "status", "--porcelain", "--untracked-files=all", "."],
                                capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if salida.returncode != 0:
        return None
    raiz = subprocess.run(["git", "-C", str(proyecto), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    ficheros = set()
    for linea in salida.stdout.splitlines():
        ruta = linea[3:].split(" -> ")[-1].strip().strip('"')
        ficheros.add((Path(raiz) / ruta).resolve())
    return ficheros


def leer_diagnosticos(salida, raiz_compilada, proyecto):
    vistos, lista = set(), []
    for linea in salida.splitlines():
        m = DIAGNOSTICO.match(linea.strip())
        if not m:
            continue
        donde = (m["donde"] or "").strip()
        fichero = None
        if donde:
            try:
                fichero = (proyecto / Path(donde).resolve().relative_to(raiz_compilada.resolve())).resolve()
            except ValueError:
                fichero = Path(donde)
        clave = (str(fichero), m["lin"], m["col"], m["regla"], m["texto"])
        if clave in vistos:
            continue
        vistos.add(clave)
        lista.append({"fichero": fichero, "lin": m["lin"], "col": m["col"], "nivel": m["nivel"], "regla": m["regla"], "texto": m["texto"]})
    return lista


def mostrar(d, proyecto):
    if d["fichero"] is None:
        sitio = ""
    else:
        try:
            sitio = d["fichero"].relative_to(proyecto.resolve()).as_posix()
        except ValueError:
            sitio = str(d["fichero"])
        if d["lin"]:
            sitio += f"({d['lin']},{d['col']})"
    return f"{sitio} {d['regla']}: {d['texto']}".strip()


def compilar(args):
    proyecto = Path(args.proyecto).resolve()
    if not (proyecto / "app.json").is_file():
        raise Entorno(f"No hay app.json en {proyecto}")
    app = json.loads((proyecto / "app.json").read_text(encoding="utf-8-sig"))
    analizadores_repo, ruleset_repo, cache_repo = ajustes_vscode(proyecto)

    simbolos = Path(args.simbolos).resolve() if args.simbolos else (proyecto / (cache_repo or ".alpackages")).resolve()
    paquetes = list(simbolos.glob("*.app")) if simbolos.is_dir() else []
    if not paquetes:
        raise Entorno(f"No hay símbolos en {simbolos}. Descárgalos («AL: Download symbols») o pasa --simbolos DIR.")

    alc = buscar_alc(args.alc)
    orden = [str(alc)]
    if alc.suffix == ".dll":
        orden = [str(buscar_dotnet(dotnet_mayor(alc))), str(alc)]

    if args.analizadores == "auto":
        nombres = list(dict.fromkeys(analizadores_repo))
        if any(nombre.lower() not in ANALIZADORES for nombre in nombres):
            raise Entorno("Analizador externo. Verifica la DLL y usa --analyzers con opciones explícitas.")
    elif args.analizadores in ("ninguno", "none"):
        nombres = []
    else:
        nombres = [n.strip() for n in args.analizadores.split(",") if n.strip()]
    ruleset = args.ruleset or ruleset_repo
    antes = cambios_git(proyecto) if args.entrega else None

    temporal = Path(tempfile.mkdtemp(prefix="al-compilar-"))
    if args.entrega:
        raiz, salida = proyecto, Path(args.salida).resolve() if args.salida else proyecto
    else:
        raiz = temporal / "proyecto"
        def excluir(base, nombres):
            omitidos = set(NO_COPIAR(base, nombres))
            for nombre in set(nombres) - omitidos:
                ruta = Path(base) / nombre
                if ruta.is_symlink() or ruta.resolve() == temporal.resolve():
                    raise Entorno(f"Copia no admitida para {ruta}. Revisa la ruta antes de compilar.")
            return omitidos

        shutil.copytree(proyecto, raiz, ignore=excluir)
        salida = Path(args.salida).resolve() if args.salida else temporal / "salida"
    salida.mkdir(parents=True, exist_ok=True)

    orden += [f"/project:{raiz}", f"/packagecachepath:{simbolos}", f"/outfolder:{salida}"]
    if not args.entrega:
        orden.append("/generatereportlayout-")
    if nombres:
        orden.append("/analyzer:" + ",".join(dll_analizadores(alc, nombres)))
    if ruleset:
        ruta_ruleset = (proyecto / ruleset).resolve()  # si ya es absoluta, se queda como está
        if not ruta_ruleset.is_file():
            raise Entorno(f"No existe el ruleset {ruta_ruleset}")
        orden.append(f"/ruleset:{ruta_ruleset}")

    print(f"Compilando {app.get('name')} {app.get('version')} · símbolos: {len(paquetes)} · analizadores: {', '.join(nombres) or 'ninguno'}", flush=True)
    previos = {p: p.stat().st_mtime_ns for p in salida.glob("*.app")}
    proceso = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8", errors="replace")
    texto = proceso.stdout + "\n" + proceso.stderr
    registro = temporal / "registro.txt"
    registro.write_text(texto, encoding="utf-8")

    diagnosticos = leer_diagnosticos(texto, raiz, proyecto)
    errores = [d for d in diagnosticos if d["nivel"] == "error"]
    avisos = [d for d in diagnosticos if d["nivel"] == "warning"]
    if args.cambiados:
        tocados = cambios_git(proyecto)
        if tocados is None:
            print("--cambiados: la carpeta no está en un repo de git; se muestran todos los avisos.")
        else:
            avisos = [d for d in avisos if d["fichero"] in tocados]

    for d in errores[: args.max]:
        print("ERROR ", mostrar(d, proyecto))
    for d in avisos[: args.max]:
        print("AVISO ", mostrar(d, proyecto))
    oculto = max(0, len(errores) - args.max) + max(0, len(avisos) - args.max)
    if oculto:
        print(f"… y {oculto} más (registro completo: {registro})")
    if avisos:
        por_regla = {}
        for d in avisos:
            por_regla[d["regla"]] = por_regla.get(d["regla"], 0) + 1
        print("Avisos por regla:", " ".join(f"{r}×{n}" for r, n in sorted(por_regla.items(), key=lambda x: -x[1])))

    generados = sorted((p for p in salida.glob("*.app") if previos.get(p) != p.stat().st_mtime_ns), key=lambda p: p.stat().st_mtime, reverse=True)
    correcto = proceso.returncode == 0 and not errores and generados
    alcance = " en los ficheros cambiados" if args.cambiados else ""
    if not correcto:
        print(f"NO COMPILA: {len(errores)} errores, {len(avisos)} avisos{alcance} (registro: {registro})")
        if not errores:
            print("\n".join(texto.strip().splitlines()[-8:]))
        return 1
    print(f"COMPILA: 0 errores, {len(avisos)} avisos{alcance} · paquete: {generados[0]}")
    if args.entrega and antes is not None:
        tocados = sorted((cambios_git(proyecto) or set()) - antes)
        if tocados:
            print("El compilador ha modificado o creado en el repo (revísalo antes del commit):")
            for fichero in tocados:
                print("  ", fichero)
    return 0


def main(argv=None):
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("proyecto", nargs="?", default=".", help="carpeta con app.json (por defecto, la actual)")
    p.add_argument("--simbolos", "--symbols", help="carpeta de símbolos (por defecto, al.packageCachePath o .alpackages)")
    p.add_argument("--salida", "--output", help="carpeta donde dejar el .app")
    p.add_argument("--analizadores", "--analyzers", default="auto", help="auto (los de .vscode/settings.json), ninguno o una lista separada por comas")
    p.add_argument("--ruleset", help="fichero .ruleset.json (por defecto, al.ruleSetPath)")
    p.add_argument("--cambiados", "--changed", action="store_true", help="muestra solo los avisos de los ficheros cambiados según git")
    p.add_argument("--entrega", "--in-place", action="store_true", help="compila en el sitio, como VS Code, y deja el .app en el proyecto")
    p.add_argument("--max", type=int, default=25, help="diagnósticos que se listan de cada nivel (por defecto 25)")
    p.add_argument("--alc", help="ruta a alc, alc.exe o alc.dll (o variable ALC)")
    args = p.parse_args(argv)
    try:
        return compilar(args)
    except (Entorno, OSError, ValueError, KeyError) as fallo:
        print(f"ENTORNO: {fallo}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
