"""Pruebas de los scripts de la skill. Ejecutar: python -m unittest discover -s tests"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "business-central" / "scripts"))
import al_compilar  # noqa: E402
import al_ids  # noqa: E402


def escribir(raiz, ruta, texto):
    fichero = Path(raiz) / ruta
    fichero.parent.mkdir(parents=True, exist_ok=True)
    fichero.write_text(texto, encoding="utf-8")
    return fichero


def ejecutar(modulo, argumentos):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
        codigo = modulo.main(["--lang", "es", *argumentos])
    return codigo, salida.getvalue()


class Ids(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        escribir(self.raiz, "app/app.json", json.dumps({"name": "App", "idRanges": [{"from": 50100, "to": 50109}]}))
        escribir(self.raiz, "test/app.json", json.dumps({"name": "Tests", "idRanges": [{"from": 50110, "to": 50119}]}))
        escribir(self.raiz, "app/src/A.Codeunit.al", 'codeunit 50100 "PRE A"\n{\n}\n')
        escribir(self.raiz, "app/src/B.Codeunit.al", "codeunit 50102 PREB\n{\n}\n")
        escribir(self.raiz, "test/src/T.Codeunit.al", 'codeunit 50110 "PRE Tests"\n{\n    Subtype = Test;\n}\n')

    def tearDown(self):
        self.tmp.cleanup()

    def test_repo_limpio(self):
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 0, texto)
        self.assertIn("50100, 50102", texto)
        self.assertIn("sin choques", texto)

    def test_choque_en_la_misma_app(self):
        escribir(self.raiz, "app/src/C.Codeunit.al", 'codeunit 50100 "PRE C"\n{\n}\n')
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 1)
        self.assertIn("CHOQUE  codeunit 50100 en la misma app", texto)

    def test_choque_entre_apps_y_fuera_de_rango(self):
        escribir(self.raiz, "test/src/U.Codeunit.al", 'codeunit 50100 "PRE Otra"\n{\n}\n')
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 1)
        self.assertIn("entre apps del repo", texto)
        self.assertIn("FUERA DE RANGO  codeunit 50100", texto)

    def test_mismo_id_en_tipos_distintos_no_choca(self):
        escribir(self.raiz, "app/src/A.Page.al", 'page 50100 "PRE A"\n{\n}\n')
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 0, texto)

    def test_codigo_comentado_y_simbolos_no_cuentan(self):
        escribir(self.raiz, "app/src/D.Codeunit.al", '// codeunit 50100 "Vieja"\n/*\ncodeunit 50100 "Otra"\n*/\ncodeunit 50103 "PRE D"\n{\n}\n')
        escribir(self.raiz, "app/.alpackages/X.al", 'codeunit 50100 "Simbolo"\n{\n}\n')
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 0, texto)

    def test_campo_repetido_en_la_misma_tabla_base(self):
        extension = 'tableextension {0} "PRE {1}" extends Customer\n{{\n    fields\n    {{\n        field(50100; "PRE {1}"; Text[10]) {{ }}\n    }}\n}}\n'
        escribir(self.raiz, "app/src/E1.TableExt.al", extension.format(50100, "Uno"))
        escribir(self.raiz, "app/src/E2.TableExt.al", extension.format(50101, "Dos"))
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 1)
        self.assertIn('campo 50100 añadido 2 veces a "customer"', texto)

    def test_campo_fuera_de_rango_solo_avisa(self):
        escribir(self.raiz, "app/src/E.TableExt.al",
                 'tableextension 50100 "PRE E" extends Item\n{\n    fields\n    {\n        field(60000; "PRE X"; Integer) { }\n    }\n}\n')
        codigo, texto = ejecutar(al_ids, [str(self.raiz)])
        self.assertEqual(codigo, 0, texto)
        self.assertIn("AVISO  campo 60000", texto)

    def test_siguiente_sigue_al_mas_alto_y_luego_rellena_huecos(self):
        codigo, texto = ejecutar(al_ids, [str(self.raiz / "app"), "--siguiente", "codeunit", "--cuantos", "8"])
        self.assertEqual(codigo, 0)
        self.assertEqual(texto.split(), ["50103", "50104", "50105", "50106", "50107", "50108", "50109", "50101"])

    def test_siguiente_evita_los_ids_de_las_otras_apps_del_repo(self):
        escribir(self.raiz, "test/app.json", json.dumps({"name": "Tests", "idRanges": [{"from": 50100, "to": 50119}]}))
        codigo, texto = ejecutar(al_ids, [str(self.raiz), "--siguiente", "codeunit"])
        self.assertIn("App: 50103", texto)
        self.assertIn("Tests: 50111", texto)

    def test_tramos(self):
        self.assertEqual(al_ids.tramos([7, 1, 2, 3, 3]), "1-3, 7")


class Compilar(unittest.TestCase):
    def test_lee_errores_y_avisos_y_los_refiere_al_proyecto(self):
        with tempfile.TemporaryDirectory() as tmp:
            copia, proyecto = Path(tmp) / "copia", Path(tmp) / "repo"
            (copia / "src").mkdir(parents=True)
            (proyecto / "src").mkdir(parents=True)
            salida = "\n".join([
                f"{copia / 'src' / 'A.al'}(12,5): error AL0118: The name 'X' does not exist in the current context.",
                f"{copia / 'src' / 'A.al'}(12,5): error AL0118: The name 'X' does not exist in the current context.",
                f"{copia / 'src' / 'B.al'}(3,9): warning AA0137: The variable 'Y' is declared but never used.",
                "warning AL1025: Something about the manifest.",
                "Compilation ended at '10:00:00'.",
            ])
            encontrados = al_compilar.leer_diagnosticos(salida, copia, proyecto)
            self.assertEqual([d["regla"] for d in encontrados], ["AL0118", "AA0137", "AL1025"])
            self.assertEqual(encontrados[0]["fichero"], (proyecto / "src" / "A.al").resolve())
            self.assertEqual(al_compilar.mostrar(encontrados[0], proyecto)[:17], "src/A.al(12,5) AL")
            self.assertIsNone(encontrados[2]["fichero"])

    def test_lee_los_ajustes_de_vscode_aunque_tengan_comentarios(self):
        with tempfile.TemporaryDirectory() as tmp:
            proyecto = Path(tmp) / "app"
            escribir(proyecto, ".vscode/settings.json",
                     '{\n  // analizadores\n  "al.codeAnalyzers": ["${CodeCop}", "${UICop}"],\n  "al.ruleSetPath": "./x.ruleset.json",\n}\n')
            escribir(tmp, "repo.code-workspace", '{"settings": {"al.codeAnalyzers": ["${PerTenantExtensionCop}"], "al.packageCachePath": "./.alpackages-bc27"}}')
            analizadores, ruleset, cache = al_compilar.ajustes_vscode(proyecto)
            self.assertEqual(analizadores, ["CodeCop", "UICop", "PerTenantExtensionCop"])
            self.assertEqual(ruleset, "./x.ruleset.json")
            self.assertEqual(cache, "./.alpackages-bc27")

    def test_compilador_indicado_que_no_existe(self):
        with self.assertRaises(al_compilar.Entorno):
            al_compilar.buscar_alc("/no/existe/alc.dll")

    def test_sin_app_json_es_fallo_de_entorno(self):
        with tempfile.TemporaryDirectory() as tmp:
            codigo, texto = ejecutar(al_compilar, [tmp])
            self.assertEqual(codigo, 2)
            self.assertIn("No hay app.json", texto)

    def test_sin_simbolos_es_fallo_de_entorno(self):
        with tempfile.TemporaryDirectory() as tmp:
            escribir(tmp, "app.json", json.dumps({"name": "App", "version": "1.0.0.0"}))
            codigo, texto = ejecutar(al_compilar, [tmp])
            self.assertEqual(codigo, 2)
            self.assertIn("No hay símbolos", texto)

    def test_orden_de_versiones(self):
        nombres = ["ms-dynamics-smb.al-9.0.1", "ms-dynamics-smb.al-18.1.2842859", "ms-dynamics-smb.al-17.0.5"]
        self.assertEqual(max(nombres, key=al_compilar.version), "ms-dynamics-smb.al-18.1.2842859")


if __name__ == "__main__":
    unittest.main()
