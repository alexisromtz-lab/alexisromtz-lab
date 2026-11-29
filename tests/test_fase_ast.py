#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-TEST-FASE-AST-20261128
"""Banco de la particion por fase de compilacion (`tools/fase_ast.py`).

El instrumento clona seis repositorios: la red no cabe en un test determinista.
Por eso el banco mide el JUICIO sobre fixtures sinteticos y, cuando hay compilador,
mide el clasificador real contra un arbol de tres ficheros cuyo resultado se calculo
a mano. Si no hay TypeScript, se salta con NO_MEDIDO y el motivo en voz alta: un
verde sin banco es peor que un salto declarado.

Falsadores (cada uno rompe una sola cosa y nombra su nota):

  · `false` donde no se leyo nada               -> NO_MEDIDO, no un cero
  · un modo distinto de los dos con espejo      -> OFF (<modo>), no ON
  · tsconfig repartido por el arbol             -> se publica, no se resume en la raiz
  · una columna que no cuadra en la tabla       -> el banco cuenta celdas, no confia
  · un `export type` contado como arista viva   -> E_type, y el ciclo fantasma no existe
  · `import { type A, b }` fuera de la particion -> se nota en `mixto`, no se suma dos veces
  · el emisor borra lo que la sintaxis no marca -> `g = f_emit - f`: `f` es cota inferior
  · `import x = require()` juzgado como ESM      -> se declara NO medible, no se adivina
  · un perfil unico por repo sobre un monorepo  -> perfil de la hoja, y el `sesgo` publicado
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))

import fase_ast as f  # noqa: E402


def _medicion(modo=None, arbol=None) -> dict:
    return {
        "ficheros": 3,
        "dts_excluidos": 0,
        "estaticos": 6,
        "estaticos_js": 2,
        "val": 4,
        "tipo": 2,
        "total": 6,
        "f": 2 / 6,
        "mixto": 1,
        "mixto_pct": 1 / 6,
        "js_pct": 2 / 6,
        "detalle": {},
        "config": {"tsconfig": "tsconfig.json", "declarado": modo, "extends": None,
                   "modo": modo},
        "arbol": arbol if arbol is not None else {"total": 1, "cuenta": {modo or "NO_DECLARADO": 1}},
    }


def _medicion_emitida(borrado=5, medible=6, sinref=1, no_medibles=0, fallos_emit=0,
                      tipo=2, implicito=3) -> dict:
    """Una medicion con el juicio del emisor, para el banco de la tabla y de la fila."""
    m = _medicion("Bundler")
    m["emitido"] = {
        "medible": medible, "tipo_asintactico": tipo, "implicito": implicito, "excedente": 0,
        "val_emit": medible - borrado, "borrado": borrado,
        "f_emit": borrado / medible, "g": implicito / medible,
        "sinref": sinref, "sinref_pct": sinref / medible,
        "no_medibles": no_medibles, "archivos_no_medibles": 0, "fallos_emit": fallos_emit,
    }
    return m


def _medicion_perfil(ppa: dict, medible: int = 1000) -> dict:
    """Una medicion con la segunda cuenta del emisor ya puesta, para el veredicto."""
    m = _medicion_emitida(medible=medible)
    m["emitido"]["perfil_por_archivo"] = ppa
    return m


def _ts() -> str | None:
    """Compilador para el banco: `FASE_AST_TS`, o la cache declarada, o el sondeo normal."""
    import os

    for candidato in (
        os.environ.get("FASE_AST_TS"),
        str(Path.home() / ".cache" / "fase-ast" / "node_modules" / "typescript"),
    ):
        if candidato and Path(candidato).is_dir():
            return candidato
    modulo, _motivo = f._ts_module(None, RAIZ)
    return modulo


class EspejoTest(unittest.TestCase):
    def test_no_leido_no_es_false(self):
        """Sin modo leido la fila dice NO_MIDIDO: 'false' seria afirmar algo del sujeto."""
        fila = f.fila("x", _medicion(), "0000000", "banco")
        self.assertEqual(fila["espejo"], "NO_MEDIDO")
        self.assertIsNone(fila["modo"])

    def test_los_dos_modos_con_espejo(self):
        for modo in ("NodeNext", "Node16"):
            with self.subTest(modo=modo):
                self.assertEqual(f.fila("x", _medicion(modo), "0", "b")["espejo"], "ON")

    def test_otro_modo_se_nombra(self):
        """Un modo declarado que no enciende el espejo se publica con su nombre."""
        self.assertEqual(f.fila("x", _medicion("Bundler"), "0", "b")["espejo"], "OFF (Bundler)")


class ArbolTest(unittest.TestCase):
    def test_sin_tsconfig_no_se_inventa_un_cero(self):
        self.assertEqual(f._modos({}), "SIN_TSCONFIG")
        self.assertEqual(f._modos({"total": 0, "cuenta": {}}), "SIN_TSCONFIG")

    def test_la_distribucion_se_ordena_por_masa_y_luego_por_nombre(self):
        texto = f._modos({"total": 5, "cuenta": {"NodeNext": 1, "Bundler": 3, "NO_DECLARADO": 1}})
        self.assertEqual(texto, "5 · Bundler×3, NO_DECLARADO×1, NodeNext×1")


class TablaTest(unittest.TestCase):
    def test_todas_las_filas_tienen_las_celdas_de_la_cabecera(self):
        """Una columna anadida a medias rompe la tabla en silencio: se cuentan celdas."""
        filas = [
            f.fila("uno", _medicion("NodeNext"), "aaaaaaa", "banco"),
            f.fila("dos", _medicion(), "bbbbbbb", "banco"),
        ]
        lineas = [ln for ln in f.tabla(filas).splitlines() if ln.startswith("|")]
        celdas = {ln.count("|") for ln in lineas}
        self.assertEqual(len(celdas), 1, f"tabla desalineada: {sorted(celdas)}")
        self.assertEqual(lineas[0].count("|"), 13)  # 12 columnas declaradas

    def test_las_columnas_del_emisor_solo_aparecen_si_se_midio(self):
        """`--emitido` anade tres columnas; sin el, la tabla no insinua una medicion."""
        sin = [ln for ln in f.tabla([f.fila("x", _medicion(), "0", "b")]).splitlines()
               if ln.startswith("|")]
        con = [ln for ln in f.tabla([f.fila("x", _medicion_emitida(), "0", "b")]).splitlines()
               if ln.startswith("|")]
        self.assertEqual(sin[0].count("|"), 13)
        self.assertEqual(con[0].count("|"), 16, "E_borrado / f_emit / g")
        self.assertEqual(len({ln.count("|") for ln in con}), 1, f"tabla desalineada: {con}")

    def test_una_fila_sin_emitido_no_se_presenta_como_medida(self):
        fila = f.fila("x", _medicion(), "0", "b")
        self.assertFalse(fila["emitido"])
        self.assertIsNone(fila["f_emit"], "no medido no es cero")
        self.assertIsNone(fila["g"])


class ClasificadorTest(unittest.TestCase):
    """Mide el compilador, no una copia del compilador."""

    @classmethod
    def setUpClass(cls):
        cls.ts = _ts()
        if not cls.ts:
            raise unittest.SkipTest("NO_MEDIDO: typescript no resoluble, el banco no corre")

    def test_extends_resuelve_el_modo_de_la_raiz(self):
        """El defecto de `platino-scan`: el modo vive en el base y la raiz solo lo hereda."""
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "base.json").write_text(
                '{"compilerOptions": {"moduleResolution": "nodenext"}}', encoding="utf-8")
            (raiz / "tsconfig.json").write_text('{"extends": "./base.json"}', encoding="utf-8")
            (raiz / "src").mkdir()
            (raiz / "src" / "a.ts").write_text("export const a = 1;\n", encoding="utf-8")
            m = f._medir(raiz, self.ts)
        self.assertEqual(m["config"]["declarado"], None, "la raiz no declara el modo")
        self.assertEqual(m["config"]["extends"], "./base.json")
        self.assertEqual(m["config"]["modo"], "NodeNext", "heredado por extends")
        self.assertEqual(m["arbol"], {"total": 1, "cuenta": {"NodeNext": 1}})

    def test_particion_val_type_con_fixture_contado_a_mano(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "tsconfig.json").write_text('{"compilerOptions": {}}', encoding="utf-8")
            (raiz / "src").mkdir()
            (raiz / "src" / "a.ts").write_text(textwrap.dedent("""
                import type { A } from "./a";        // eraser: E_type
                export type { E } from "./e";        // eraser: E_type
                import { b } from "./b";             // value
                import { type C, d } from "./c";     // mixto: cuenta como value
                import "./side";                     // value, sin especificador de tipo
                export async function f() { await import("./f"); }  // dinamica: value, no estatica
            """), encoding="utf-8")
            (raiz / "src" / "a.d.ts").write_text(
                'import type { Z } from "./z";\n', encoding="utf-8")
            m = f._medir(raiz, self.ts)
        self.assertEqual(m["dts_excluidos"], 1, "un .d.ts no es codigo que se emita")
        self.assertEqual(m["tipo"], 2, "import type + export type")
        self.assertEqual(m["estaticos"], 5, "las cinco sentencias estaticas")
        self.assertEqual(m["mixto"], 1, "import { type C, d } se nota aparte")
        self.assertEqual(m["val"], 4, "b, c, side y la dinamica")
        self.assertEqual(m["total"], m["val"] + m["tipo"])

    def test_f_es_cota_inferior_porque_el_emisor_borra_mas_que_la_sintaxis(self):
        """La particion se decide por sintaxis; el emisor decide por uso.

        `import { V }` usado solo en posicion de tipo no lleva `type` y sin embargo se
        borra al emitir. El clasificador lo cuenta como `val`, asi que `E_type` nunca
        sobreestima el borrado: `f` es una cota inferior. Si algun dia el clasificador
        mirase el uso, este test debe cambiar a proposito, no en silencio.
        """
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "tsconfig.json").write_text(
                '{"compilerOptions": {"target": "ES2022", "module": "ES2022",'
                ' "moduleResolution": "Bundler", "outDir": "out"}}', encoding="utf-8")
            (raiz / "src").mkdir()
            (raiz / "src" / "a.ts").write_text(
                "export interface Solo { x: number }\n"
                "export const VALOR = 1;\n", encoding="utf-8")
            (raiz / "src" / "t_type.ts").write_text(
                'import type { Solo } from "./a.js";\n'
                "export const f = (v: Solo) => v.x;\n", encoding="utf-8")
            (raiz / "src" / "t_solo_tipo.ts").write_text(
                'import { VALOR } from "./a.js";\n'
                "export type T = typeof VALOR;\n", encoding="utf-8")
            (raiz / "src" / "t_valor.ts").write_text(
                'import { VALOR } from "./a.js";\n'
                "export const g = () => VALOR;\n", encoding="utf-8")
            m = f._medir(raiz, self.ts)
            emitido = self._emitir(raiz)
        self.assertEqual(m["tipo"], 1, "solo t_type lleva la palabra type")
        self.assertEqual(m["val"], 2, "t_solo_tipo y t_valor son, por sintaxis, valor")
        sobreviven = {k for k, v in emitido.items() if "./a" in v}
        self.assertEqual(sobreviven, {"t_valor"},
                         "el emisor borra t_solo_tipo: por eso f es cota inferior")

    _EMITIR_JS = """
const ts = require(process.env.TS_MODULE);
const path = require("path"), fs = require("fs");
const raiz = process.argv[2];
const entradas = fs.readdirSync(path.join(raiz, "src")).filter(f => /^t_.*\\.ts$/.test(f))
  .map(f => path.join(raiz, "src", f));
const programa = ts.createProgram(entradas, {
  target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ES2022,
  moduleResolution: ts.ModuleResolutionKind.Bundler,
  outDir: path.join(raiz, "out"),
});
const r = programa.emit();
if (r.emitSkipped) { console.error("emitSkipped"); process.exit(1); }
const salida = {};
for (const f of fs.readdirSync(path.join(raiz, "out"))) {
  if (f.endsWith(".js")) salida[f.replace(/\\.js$/, "")] = fs.readFileSync(path.join(raiz, "out", f), "utf8");
}
process.stdout.write(JSON.stringify(salida));
"""

    def _emitir(self, raiz):
        """El emisor real, por la misma puerta que usa el instrumento: `TS_MODULE`."""
        script = raiz / "_emitir.js"
        script.write_text(self._EMITIR_JS, encoding="utf-8")
        out = subprocess.run(
            [shutil.which("node") or "node", str(script), str(raiz)],
            capture_output=True, text=True, timeout=300,
            env={**os.environ, "TS_MODULE": self.ts},
        )
        self.assertEqual(out.returncode, 0, f"sin emit no hay falsador: {out.stderr[-300:]}")
        return json.loads(out.stdout)

    def test_emitido_declara_lo_que_no_puede_juzgar(self):
        """`import x = require()` no se emite como ESM: se excluye y se declara, no se adivina.

        El arbol mezcla las tres salidas del emisor: la arista que sobrevive, la que
        se borra solo por uso (sin `type`) y la que el extractor no puede juzgar.
        """
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "src").mkdir()
            (raiz / "src" / "a.ts").write_text(
                "export interface Solo { x: number }\nexport const V = 1;\n", encoding="utf-8")
            (raiz / "src" / "lado.ts").write_text("export const L = 2;\n", encoding="utf-8")
            (raiz / "src" / "t_valor.ts").write_text(
                'import { V } from "./a";\nexport const g = () => V;\n', encoding="utf-8")
            (raiz / "src" / "t_tipo.ts").write_text(
                'import { Solo } from "./a";\nexport const h = (v: Solo) => v.x;\n', encoding="utf-8")
            (raiz / "src" / "t_lado.ts").write_text(
                'import "./lado";\nexport const k = 1;\n', encoding="utf-8")
            (raiz / "src" / "t_cjs.cts").write_text(
                'import x = require("./a");\nexport const y = x.V;\n', encoding="utf-8")
            m = f._medir(raiz, self.ts, emitir=True)
        em = m["emitido"]
        self.assertEqual(m["total"], 4, "cuatro aristas relativas, una por fichero")
        self.assertEqual(em["medible"], 3, "el .cts queda fuera del juicio y se declara")
        self.assertEqual(em["no_medibles"], 1)
        self.assertEqual(em["val_emit"], 2, "sobreviven el valor y el efecto secundario")
        self.assertEqual(em["borrado"], 1, "t_tipo se borra sin llevar la palabra type")
        self.assertAlmostEqual(em["f_emit"], 1 / 3, places=9)
        self.assertEqual(em["sinref"], 0, "Solo se menciona en la anotacion: no es import muerto")
        self.assertGreaterEqual(em["f_emit"], m["f"], "f es cota inferior, por construccion")
        self.assertEqual(em["fallos_emit"], 0)
        self.assertIsNone(m["config"]["verbatim"], "la raiz no declara verbatimModuleSyntax")

    def test_el_banco_del_instrumento_pasa(self):
        self.assertEqual(f.self_test(self.ts), 0)


class H_P6_4Test(unittest.TestCase):
    """El veredicto se calcula contra umbrales pre-registrados; no se afirma."""

    @staticmethod
    def _ppa(sesgo=0, distinto=0, medidos=100, hojas=3, ext=0, no=0, bruto=0) -> dict:
        return {
            "sesgo": sesgo, "sesgo_abs": bruto, "archivos_distinto": distinto,
            "archivos_medidos": medidos,
            "distinto_pct": (distinto / medidos) if medidos else None,
            "hojas": hojas, "hojas_con_extends": ext, "hojas_extends_no_resuelto": no,
        }

    def test_sin_cuenta_no_se_publica_veredicto(self):
        """Una tabla sin la segunda cuenta no insinua que la hipotesis se midio."""
        fila = f.fila("x", _medicion_emitida(), "0", "b")
        self.assertIsNone(fila["perfil_por_archivo"])
        self.assertNotIn("H-P6-4", f.tabla([fila]))

    def test_dentro_de_umbral_confirma(self):
        filas = [f.fila("x", _medicion_perfil(self._ppa(sesgo=5, distinto=3)), "0", "b")]
        self.assertIn("veredicto CONFIRMADA", f.tabla(filas))

    def test_un_sujeto_que_rompe_se_nombra(self):
        """El promedio no tapa a quien discrepa: el veredicto lo nombra con su cifra."""
        filas = [
            f.fila("bueno", _medicion_perfil(self._ppa()), "0", "b"),
            f.fila("malo", _medicion_perfil(self._ppa(sesgo=-500, distinto=60)), "0", "b"),
        ]
        texto = f.tabla(filas)
        veredicto = [ln for ln in texto.splitlines() if ln.startswith("veredicto")]
        self.assertEqual(len(veredicto), 1)
        self.assertIn("REFUTADA", veredicto[0])
        self.assertIn("`malo`", veredicto[0])
        self.assertNotIn("`bueno`", veredicto[0])

    def test_el_veredicto_nombra_la_clausula_que_rompio(self):
        """Un sesgo de cero junto a 20 % de archivos no es contradiccion: es la clausula 2."""
        filas = [f.fila("x", _medicion_perfil(self._ppa(sesgo=0, distinto=20, bruto=9)), "0", "b")]
        veredicto = [ln for ln in f.tabla(filas).splitlines() if ln.startswith("veredicto")][0]
        self.assertIn("REFUTADA", veredicto)
        self.assertIn("rompe archivos", veredicto)
        self.assertNotIn("rompe sesgo", veredicto)
        self.assertIn("bruto 9 aristas", veredicto)

    def test_una_sola_celda_de_la_tabla_no_se_desalinea(self):
        """La segunda cuenta va en prosa, no en columnas: los pipes siguen iguales."""
        filas = [f.fila("x", _medicion_perfil(self._ppa(sesgo=1, distinto=1)), "0", "b")]
        lineas = [ln for ln in f.tabla(filas).splitlines() if ln.startswith("|")]
        self.assertEqual(len({ln.count("|") for ln in lineas}), 1)


class PerfilPorArchivoTest(unittest.TestCase):
    """H-P6-4 con el compilador: la hoja que apaga la elision no se juzga como la raiz."""

    @classmethod
    def setUpClass(cls):
        cls.ts = _ts()
        if not cls.ts:
            raise unittest.SkipTest("NO_MEDIDO: typescript no resoluble, el banco no corre")

    @staticmethod
    def _arbol(raiz: Path, hoja_verbatim: bool) -> None:
        """Raiz que conserva (verbatim true) y un paquete que elige lo contrario.

        La arista de cada fichero usa su import SOLO en posicion de tipo, asi que el
        veredicto lo decide el flag del tsconfig, no el contenido del fichero.
        """
        (raiz / "tsconfig.json").write_text(
            '{"compilerOptions": {"verbatimModuleSyntax": true}}', encoding="utf-8")
        (raiz / "b.ts").write_text("export interface Solo { x: number }\n", encoding="utf-8")
        (raiz / "t_raiz.ts").write_text(
            'import { Solo } from "./b";\nexport const f = (v: Solo) => v.x;\n', encoding="utf-8")
        sub = raiz / "sub"
        sub.mkdir()
        (sub / "tsconfig.json").write_text(
            '{"compilerOptions": {"verbatimModuleSyntax": %s}}'
            % ("true" if hoja_verbatim else "false"), encoding="utf-8")
        (sub / "t_sub.ts").write_text(
            'import { Solo } from "../b";\nexport const g = (v: Solo) => v.x;\n', encoding="utf-8")

    def test_la_hoja_que_apaga_verbatim_borra_lo_que_la_raiz_conserva(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._arbol(raiz, hoja_verbatim=False)
            m = f._medir(raiz, self.ts, emitir=True)
        em = m["emitido"]
        ppa = m["emitido"]["perfil_por_archivo"]
        self.assertEqual(m["val"], 2, "las dos aristas son de valor por sintaxis")
        self.assertEqual(em["implicito"], 0, "juzgado con la raiz, verbatim conserva todo")
        self.assertEqual(ppa["implicito_archivo"], 1, "la hoja de sub/ si borra t_sub")
        self.assertEqual(ppa["sesgo"], 1, "ese es el sesgo de suponer un perfil unico")
        self.assertEqual(ppa["sesgo_abs"], 1, "uno solo se movio: neto y bruto coinciden")
        self.assertEqual(ppa["difiere_por_flag"]["verbatimModuleSyntax"], 1)
        self.assertEqual(ppa["difiere_por_flag"]["emitDecoratorMetadata"], 0)
        self.assertEqual(
            ppa["distinto_con_implicito"], 1,
            "el discrepante si tenia algo que mover: el cero bruto no es por falta de materia")
        self.assertEqual((ppa["archivos_igual"], ppa["archivos_distinto"]), (1, 1))
        self.assertEqual(ppa["hojas"], 2, "raiz y sub/, no una sola")
        self.assertEqual(ppa["hojas_extends_no_resuelto"], 0)
        self.assertAlmostEqual(ppa["g_archivo"], 1 / 2, places=9)

    def test_si_la_hoja_coincide_el_sesgo_es_cero(self):
        """La cuenta nueva no inventa un sesgo donde el arbol es homogeneo."""
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._arbol(raiz, hoja_verbatim=True)
            m = f._medir(raiz, self.ts, emitir=True)
        ppa = m["emitido"]["perfil_por_archivo"]
        self.assertEqual(ppa["archivos_distinto"], 0, "las dos hojas declaran lo mismo")
        self.assertEqual(ppa["archivos_igual"], 2)
        self.assertEqual(ppa["sesgo"], 0, "un perfil por archivo identico no mueve el borrado")
        self.assertEqual(ppa["sesgo_abs"], 0)
        self.assertEqual(ppa["distinto_con_implicito"], 0)
        self.assertEqual(ppa["implicito_archivo"], m["emitido"]["implicito"])


if __name__ == "__main__":
    unittest.main()
