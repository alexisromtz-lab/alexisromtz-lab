#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-TEST-FASE-AST-20261128
"""Banco de la particion por fase de compilacion (`tools/fase_ast.py`).

El instrumento clona cuatro repositorios: la red no cabe en un test determinista.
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
"""

from __future__ import annotations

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

    def test_el_banco_del_instrumento_pasa(self):
        self.assertEqual(f.self_test(self.ts), 0)


if __name__ == "__main__":
    unittest.main()
