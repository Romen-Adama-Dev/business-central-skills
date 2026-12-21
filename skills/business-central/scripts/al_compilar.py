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
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from al_cli import localized, parser, tr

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
            raise Entorno(tr("Compiler not found: {}", "No existe el compilador indicado: {}").format(ruta))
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
        tr("AL compiler not found. Install AL Language, pass --alc PATH or set ALC.",
           "No encuentro el compilador AL (alc). Instala la extensión «AL Language» de VS Code, "
           "pasa --alc RUTA o define ALC.")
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
        raise Entorno(tr(
                    "Missing dotnet on PATH and alc.runtimeconfig.json.",
                    "Falta dotnet en PATH y no hay alc.runtimeconfig.json."))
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
    raise Entorno(tr(
                    "Missing .NET {}. Install the runtime or open VS Code with AL Language to download it.",
                    "Falta .NET {}: abre VS Code una vez con la extensión AL para que lo descargue, o instálalo.").format(mayor))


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
            raise Entorno(tr("Analyzer not found: {} ({})", "No encuentro el analizador {} ({})").format(nombre, ruta))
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
        raise Entorno(tr("No app.json in {}", "No hay app.json en {}").format(proyecto))
    app = json.loads((proyecto / "app.json").read_text(encoding="utf-8-sig"))
    analizadores_repo, ruleset_repo, cache_repo = ajustes_vscode(proyecto)

    simbolos = Path(args.simbolos).resolve() if args.simbolos else (proyecto / (cache_repo or ".alpackages")).resolve()
    paquetes = list(simbolos.glob("*.app")) if simbolos.is_dir() else []
    if args.standalone:
        if args.simbolos or any(app.get(k) for k in ("platform", "application", "dependencies")):
            raise Entorno(tr("Standalone builds require no dependencies or symbol path.",
                             "La compilación autónoma requiere una app sin dependencias ni ruta de símbolos."))
        paquetes = []
    elif not paquetes:
        raise Entorno(tr(
                    "No symbols in {}. Run AL: Download Symbols or use --symbols DIR.",
                    "No hay símbolos en {}. Descárgalos («AL: Download symbols») o pasa --simbolos DIR.").format(simbolos))

    alc = buscar_alc(args.alc)
    orden = [str(alc)]
    if alc.suffix == ".dll":
        orden = [str(buscar_dotnet(dotnet_mayor(alc))), str(alc)]

    if args.analizadores == "auto":
        nombres = list(dict.fromkeys(analizadores_repo))
        if any(nombre.lower() not in ANALIZADORES for nombre in nombres):
            raise Entorno(tr(
                    "External analyzer. Verify the DLL and select it explicitly with --analyzers.",
                    "Analizador externo. Verifica la DLL y usa --analyzers con opciones explícitas."))
    elif args.analizadores in ("ninguno", "none"):
        nombres = []
    else:
        nombres = [n.strip() for n in args.analizadores.split(",") if n.strip()]
    ruleset = args.ruleset or ruleset_repo
    antes = cambios_git(proyecto) if args.entrega else None

    temporal = Path(tempfile.mkdtemp(prefix="al-compilar-"))
    if args.standalone:
        simbolos = temporal / "symbols"
        simbolos.mkdir()
    if args.entrega:
        raiz, salida = proyecto, Path(args.salida).resolve() if args.salida else proyecto
    else:
        raiz = temporal / "proyecto"
        def excluir(base, nombres):
            omitidos = set(NO_COPIAR(base, nombres))
            for nombre in set(nombres) - omitidos:
                ruta = Path(base) / nombre
                if ruta.is_symlink() or ruta.resolve() == temporal.resolve():
                    raise Entorno(tr(
                    "Cannot copy {}. Check the path before compiling.",
                    "Copia no admitida para {}. Revisa la ruta antes de compilar.").format(ruta))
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
            raise Entorno(tr("Ruleset not found: {}", "No existe el ruleset {}").format(ruta_ruleset))
        orden.append(f"/ruleset:{ruta_ruleset}")

    selected = ', '.join(nombres) or tr("none", "ninguno")
    print(tr(
                    "Building {} {} · symbols: {} · analyzers: {}",
                    "Compilando {} {} · símbolos: {} · analizadores: {}").format(app.get('name'), app.get('version'), len(paquetes), selected), flush=True)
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
            print(tr(
                    "--changed: Git status unavailable. Showing all warnings.",
                    "--cambiados: la carpeta no está en un repo de git; se muestran todos los avisos."))
        else:
            avisos = [d for d in avisos if d["fichero"] in tocados]

    for d in errores[: args.max]:
        print("ERROR ", mostrar(d, proyecto))
    for d in avisos[: args.max]:
        print(tr("WARNING ", "AVISO "), mostrar(d, proyecto))
    oculto = max(0, len(errores) - args.max) + max(0, len(avisos) - args.max)
    if oculto:
        print(tr("… {} more (full log: {})", "… y {} más (registro completo: {})").format(oculto, registro))
    if avisos:
        por_regla = {}
        for d in avisos:
            por_regla[d["regla"]] = por_regla.get(d["regla"], 0) + 1
        print(tr("Warnings by rule:", "Avisos por regla:"), " ".join(f"{r}×{n}" for r, n in sorted(por_regla.items(), key=lambda x: -x[1])))

    generados = sorted((p for p in salida.glob("*.app") if previos.get(p) != p.stat().st_mtime_ns), key=lambda p: p.stat().st_mtime, reverse=True)
    correcto = proceso.returncode == 0 and not errores and generados
    alcance = tr(" in changed files", " en los ficheros cambiados") if args.cambiados else ""
    if not correcto:
        print(tr(
                    "BUILD FAILED: {} errors, {} warnings{} (log: {})",
                    "NO COMPILA: {} errores, {} avisos{} (registro: {})").format(len(errores), len(avisos), alcance, registro))
        if not errores:
            print("\n".join(texto.strip().splitlines()[-8:]))
        return 1
    print(tr(
                    "BUILD OK: 0 errors, {} warnings{} · package: {}",
                    "COMPILA: 0 errores, {} avisos{} · paquete: {}").format(len(avisos), alcance, generados[0]))
    if args.entrega and antes is not None:
        tocados = sorted((cambios_git(proyecto) or set()) - antes)
        if tocados:
            print(tr(
                    "Review these files created or changed by the compiler before committing:",
                    "El compilador ha modificado o creado en el repo (revísalo antes del commit):"))
            for fichero in tocados:
                print("  ", fichero)
    return 0


@localized
def main(argv=None):
    p = parser("""Compile a copy of an AL project and summarize errors and warnings.
The log stays in temporary storage. Use --output DIR to choose where to save the package.
Use --in-place to build in the project and update generated layouts and translations.
Exit 0 for success, 1 for build failure, 2 for environment errors.""", __doc__)
    p.add_argument("proyecto", metavar="PROJECT", nargs="?", default=".", help=tr(
                    "folder containing app.json (default current directory)",
                    "carpeta con app.json (por defecto, la actual)"))
    p.add_argument("--symbols", "--simbolos", dest="simbolos", metavar="DIR", help=tr(
                    "symbol folder (default al.packageCachePath or .alpackages)",
                    "carpeta de símbolos (por defecto, al.packageCachePath o .alpackages)"))
    p.add_argument("--output", "--salida", dest="salida", metavar="DIR", help=tr("package output directory", "carpeta donde dejar el .app"))
    p.add_argument("--analyzers", "--analizadores", dest="analizadores", metavar="LIST", default="auto", help=tr(
                    "auto (workspace settings), none or a comma-separated list",
                    "auto (los de .vscode/settings.json), ninguno o una lista separada por comas"))
    p.add_argument("--ruleset", help=tr(
                    ".ruleset.json file (default al.ruleSetPath)",
                    "fichero .ruleset.json (por defecto, al.ruleSetPath)"))
    p.add_argument("--changed", "--cambiados", dest="cambiados", action="store_true", help=tr(
                    "only show warnings from files changed in Git",
                    "muestra solo los avisos de los ficheros cambiados según git"))
    p.add_argument("--in-place", "--entrega", dest="entrega", action="store_true", help=tr(
                    "build in the project and update generated files",
                    "compila en el sitio, como VS Code, y deja el .app en el proyecto"))
    p.add_argument("--max", type=int, default=25, help=tr(
                    "diagnostic limit per severity (default 25)",
                    "diagnósticos que se listan de cada nivel (por defecto 25)"))
    p.add_argument("--alc", help=tr("path to alc, alc.exe or alc.dll (or set ALC)", "ruta a alc, alc.exe o alc.dll (o variable ALC)"))
    p.add_argument("--standalone", "--autonomo", action="store_true",
                   help=tr("compile a dependency-free app with an empty symbol cache",
                           "compilar una app sin dependencias con una caché vacía"))
    args = p.parse_args(argv)
    try:
        return compilar(args)
    except (Entorno, OSError, ValueError, KeyError) as fallo:
        print(tr("ENVIRONMENT: {}", "ENTORNO: {}").format(fallo), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
