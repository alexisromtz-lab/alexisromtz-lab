#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-TEST-FASE-PY-20261128
"""Banco de la particion por fase de ejecucion (`tools/fase_py.py`).

El instrumento clona seis repositorios: la red no cabe en un test determinista. Por eso
el banco mide el JUICIO sobre arboles sinteticos —construidos aqui, con el codigo de
produccion— y delega la cohorte en `--self-test`, que se ejecuta como subproceso.

Falsadores (cada uno rompe una sola cosa y nombra su nota):

  · `if not TYPE_CHECKING:` contado como tipo   -> es runtime: falso verde de la direccion peligrosa
  · un `if` corriente publicado como guarda     -> `guardas_indecisas` es censo de guardas, no de `if`
  · un fichero ilegible que se calla            -> se publica en `fallos_parse` y saca al sujeto del test
  · cobertura baja leida como cero              -> NO_MEDIDO con su cobertura, nunca una cifra
  · un paquete PEP 420 partido en ficheros      -> `src/` como raiz: hay arboles sin un solo `__init__.py`
  · pin abreviado                               -> `git fetch` lo lee como rama: el pin es de 40 hex
  · una columna que no cuadra en la tabla       -> el banco cuenta celdas, no confia
  · un veredicto sin nombre                     -> la refutacion nombra sujeto y clausula
"""

from __future__ import annotations

import ast
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))

import fase_py as f  # noqa: E402

HERRAMIENTA = RAIZ / "tools" / "fase_py.py"


def _fila(**campos) -> dict:
    base = {"sujeto": "s", "cobertura": 1.0, "type": 5, "deferred": 5,
            "t": 0.05, "d": 0.05, "fallos_parse": []}
    base.update(campos)
    return base


def _arbol(tmp: Path, ficheros: dict) -> Path:
    for nombre, cuerpo in ficheros.items():
        ruta = tmp / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(textwrap.dedent(cuerpo))
    return tmp


class Particion(unittest.TestCase):
    """Las tres clases son disjuntas y se deciden sin ejecutar el sujeto."""

    def test_particion_cerrada_y_ciclo_fantasma(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "pkg/__init__.py": "",
                "pkg/x.py": "from pkg import y\n",
                "pkg/y.py": "if TYPE_CHECKING:\n    from pkg import x\n",
            })
            m = f._medir(raiz)
            self.assertEqual(m["aristas"], m["import"] + m["deferred"] + m["type"])
            self.assertEqual((m["import"], m["deferred"], m["type"]), (1, 0, 1))
            self.assertEqual((m["ciclos_todas"], m["ciclos_import"]), (1, 0))

    def test_paquete_pep420_sin_init(self):
        """`poetry` no tiene `__init__.py` en `src/poetry/`: sin raiz `src/` nada resuelve."""
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "src/pkg/a.py": "from pkg.b import X\n",
                "src/pkg/b.py": "X = 1\n",
            })
            m = f._medir(raiz)
            self.assertEqual((m["aristas"], m["sin_resolver"], m["cobertura"]), (1, 0, 1.0))


class Guardas(unittest.TestCase):
    """La direccion del error importa: ocultar un ciclo es peor que inventarlo."""

    def _lector(self, raiz: Path, nombre: str):
        modulos, _ = f._indice(raiz)
        return f.Lector(nombre, False, modulos, {n.split(".")[0] for n in modulos})

    def test_not_type_checking_es_runtime(self):
        self.assertIs(f.verdad_runtime(ast.parse("not TYPE_CHECKING", mode="eval").body), True)
        self.assertIs(f.verdad_runtime(ast.parse("TYPE_CHECKING and x", mode="eval").body), False)
        self.assertIsNone(f.verdad_runtime(ast.parse("TYPE_CHECKING or x", mode="eval").body))

    def test_guarda_indecisa_se_cuenta_como_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "p/__init__.py": "",
                "p/b.py": "X = 1\n",
                "p/a.py": "import os\nif TYPE_CHECKING or os.environ:\n    from .b import X\n",
            })
            lec = self._lector(raiz, "p.a")
            lec.visit(ast.parse((raiz / "p/a.py").read_bytes()))
            self.assertEqual(lec.cuenta["import"], 1)
            self.assertEqual(lec.indecisas, 1)

    def test_if_corriente_no_es_guarda(self):
        """El censo publica guardas de tipos, no todos los `if` del sujeto."""
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "p/__init__.py": "",
                "p/b.py": "X = 1\n",
                "p/c.py": "import os\nif os.name == 'nt':\n    from .b import X\n",
            })
            lec = self._lector(raiz, "p.c")
            lec.visit(ast.parse((raiz / "p/c.py").read_bytes()))
            self.assertEqual((lec.indecisas, lec.cuenta["import"]), (0, 1))


class Veredicto(unittest.TestCase):
    """H-P6-5 se decide con lo medido; una cota inferior no es un cero."""

    def test_confirma_con_banda(self):
        self.assertTrue(f._h_p6_5([_fila()]).startswith("H-P6-5 CONFIRMADA"))

    def test_nombra_sujeto_y_clausula(self):
        v = f._h_p6_5([_fila(sujeto="x", t=0.9)])
        self.assertIn("H-P6-5 REFUTADA", v)
        self.assertIn("`x` rompe", v)
        self.assertIn("t-fuera", v)

    def test_cobertura_baja_es_no_medido(self):
        v = f._h_p6_5([_fila(sujeto="poetry", cobertura=0.798, t=0.9)])
        self.assertNotIn("REFUTADA", v)
        self.assertIn("poetry (0.798)", v)

    def test_universo_incompleto_es_no_medido(self):
        v = f._h_p6_5([_fila(sujeto="pyd", fallos_parse=["a: invalid syntax"], t=0.9)])
        self.assertNotIn("REFUTADA", v)
        self.assertIn("pyd (1 ilegibles)", v)


class Cohorte(unittest.TestCase):
    """Lo que se puede afirmar sin red: el pin y la forma de la tabla."""

    def test_pin_es_sha_completo(self):
        for s in f.SUJETOS:
            self.assertRegex(s["pin"], r"^[0-9a-f]{40}$", s["etiqueta"])

    def test_tabla_de_columnas_uniformes(self):
        filas = [
            f.fila("a", {"aristas": 2, "import": 1, "deferred": 1, "type": 0, "d": 0.5,
                         "t": 0.0, "cobertura": 1.0, "ciclos_todas": 2, "ciclos_import": 1,
                         "modulos_todas": 3, "modulos_import": 2, "sin_resolver": 0}, "abc1234"),
            f.fila("b", {"aristas": 0, "import": 0, "deferred": 0, "type": 0, "d": None,
                         "t": None, "cobertura": None, "ciclos_todas": 0, "ciclos_import": 0,
                         "modulos_todas": 0, "modulos_import": 0, "sin_resolver": 3}, "def5678"),
        ]
        lineas = f.tabla(filas).splitlines()
        self.assertEqual(len(lineas), 4)
        self.assertEqual(len({lin.count("|") for lin in lineas}), 1)
        self.assertEqual(lineas[0].count("|") - 1, 12)

    def test_self_test_delega_y_pasa(self):
        r = subprocess.run([sys.executable, "-B", str(HERRAMIENTA), "--self-test"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"BANCO OK: \d+ comprobaciones")

    def test_ruta_inexistente_no_se_mide_como_cero(self):
        r = subprocess.run([sys.executable, "-B", str(HERRAMIENTA), "--sujeto", f"x={RAIZ/'no-existe'}"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("NO_MEDIDO", r.stderr)


if __name__ == "__main__":
    unittest.main()
