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
  · `t` leido como escalar sin su origen        -> con el arbol de pruebas al 96 %, la cuota
                                                   mide el arnes y no el nucleo: ranking invertido
"""

from __future__ import annotations

import ast
import json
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


class Codominio(unittest.TestCase):
    """H-P6-6: `t` mide superficie reservada, y reservado es no recibir lo que se ejecuta."""

    def _medir(self, ficheros):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return f._medir(_arbol(Path(tmp.name), ficheros))

    def test_reservado_solo_si_nada_se_ejecuta(self):
        m = self._medir({
            "p/__init__.py": "",
            "p/tipos.py": "Alias = int\n",
            "p/valor.py": "V = 1\n",
            "p/tarde.py": "T = 2\n",
            "p/usa.py": (
                "from .valor import V\n"
                "if TYPE_CHECKING:\n"
                "    from .tipos import Alias\n"
                "    from .valor import V as W\n"
                "    from .tarde import T\n"
                "def g():\n"
                "    from .tarde import T\n"
                "    return T\n"
            ),
        })
        self.assertEqual((m["type"], m["t_only"], m["rho_reserva"]), (3, 1, 0.3333))

    def test_sin_aristas_de_tipo_rho_es_no_medido(self):
        m = self._medir({"p/__init__.py": "", "p/a.py": "import os\n"})
        self.assertIsNone(m["rho_reserva"])
        self.assertEqual(m["t_only"], 0)

    def test_tabla_de_destino_de_columnas_uniformes(self):
        filas = [f.fila("a", {"type": 3, "t_destinos": 2, "t_only": 1,
                              "rho_reserva": 0.3333, "cobertura": 1.0}, "abc1234")]
        lineas = f.tabla_destino(filas).splitlines()
        self.assertEqual(len(lineas), 3)
        self.assertEqual(len({lin.count("|") for lin in lineas}), 1)
        self.assertEqual(lineas[0].count("|") - 1, 5)
        # `cobertura` no se imprime: es 1 - sin_resolver/aristas y ya esta en la fila.
        self.assertNotIn("cobertura", lineas[0])

    def test_veredicto_tres_estados(self):
        base = {"sujeto": "poetry", "cobertura": 1.0, "type": 403, "fallos_parse": []}
        self.assertTrue(f._h_p6_6([{**base, "rho_reserva": 0.85}]).startswith(
            "H-P6-6 CONFIRMADA dentro"))
        self.assertIn("falsador disparado", f._h_p6_6([{**base, "rho_reserva": 0.49}]))
        # La banda muerta no se redondea hacia arriba: prediccion fallada no es refutacion.
        self.assertIn("REFUTADA POR COTA", f._h_p6_6([{**base, "rho_reserva": 0.60}]))

    def test_cobertura_baja_retiene_el_veredicto(self):
        v = f._h_p6_6([{"sujeto": "poetry", "cobertura": 0.798, "type": 403,
                        "fallos_parse": [], "rho_reserva": 0.99}])
        self.assertIn("NO_MEDIDO EN COBERTURA", v)
        self.assertNotIn("CONFIRMADA", v)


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
        self.assertEqual(lineas[0].count("|") - 1, 11)
        self.assertNotIn("cobertura", lineas[0])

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


class Dominio(unittest.TestCase):
    """`t` es una mezcla: cada arista tiene un origen y solo uno.

    El fichero que IMPORTA decide el origen, no el importado: `herramienta.py` importando
    bajo guarda no es una arista de prueba, y `tests/test_herramienta.py` importando en
    runtime si lo es.
    """

    def test_origen_por_ruta(self):
        raiz = Path("/r")
        for ruta, esperado in {
            "a/tests/b.py": True,
            "tests/b.py": True,
            "test/b.py": True,
            "conftest.py": True,
            "test_x.py": True,
            "x_test.py": True,
            "tests.py": False,
            "contest.py": False,
            "a/tests.py": False,
            "src/pkg/tests/util.py": True,
        }.items():
            self.assertEqual(f._es_test(raiz / ruta, raiz), esperado, ruta)

    def test_mezcla_cierra_en_ambos_lados(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "pkg/__init__.py": "",
                "pkg/nucleo.py": "X = 1\n",
                "pkg/usa.py": "import pkg.nucleo\n",
                "tests/test_usa.py": (
                    "from typing import TYPE_CHECKING\n"
                    "if TYPE_CHECKING:\n"
                    "    from pkg import nucleo\n"
                ),
            })
            m = f._medir(raiz)
        self.assertEqual(m["origen_prod"] + m["origen_test"], m["aristas"])
        self.assertEqual(m["tipo_prod"] + m["tipo_test"], m["type"])
        self.assertEqual((m["origen_prod"], m["origen_test"], m["tipo_prod"], m["tipo_test"]),
                         (1, 1, 0, 1))
        self.assertEqual((m["t_prod"], m["t_test"]), (0.0, 1.0))
        self.assertAlmostEqual(m["t"], 0.5)

    def test_tabla_de_origen_de_columnas_uniformes(self):
        filas = [dict(_fila(sujeto="a", origen_test=0, t_prod=0.1, t_test=0.3, aristas=10),
                      origen_prod=10),
                 dict(_fila(sujeto="b", origen_test=3, t_prod=0.5, t_test=0.0, aristas=4),
                      origen_prod=1),
                 dict(_fila(sujeto="c", origen_test=0, t_prod=None, t_test=None, aristas=0),
                      origen_prod=0)]
        trozos = f.tabla_origen(filas).splitlines()
        self.assertEqual(len(trozos), 5)
        self.assertEqual({len(t.split("|")) for t in trozos}, {7})
        self.assertIn("—", trozos[4])  # sin aristas no hay sigma, y no es cero

    def test_veredicto_tres_estados(self):
        def fila(prod, prue, **extra):
            return [dict(_fila(sujeto="poetry", t_prod=prod, t_test=prue, cobertura=1.0), **extra)]

        self.assertTrue(f._h_p6_8(fila(0.16, 0.35)).startswith("H-P6-8 CONFIRMADA"))
        self.assertIn("POR COTA", f._h_p6_8(fila(0.16, 0.18)))
        self.assertTrue(f._h_p6_8(fila(0.30, 0.31)).startswith("H-P6-8 REFUTADA"))
        self.assertTrue(f._h_p6_8(fila(0.16, 0.35, cobertura=0.5)).startswith("H-P6-8 NO_MEDIDO"))
        self.assertTrue(f._h_p6_8([]).startswith("H-P6-8 NO_MEDIDO"))


class TablaPublicada(unittest.TestCase):
    """La cifra publicada ES la corrida: si una deriva, esto falla.

    Lee `medicion_fase.json` (la captura fechada) contra las dos tablas de
    `BARRIDO.md`. Sin red y sin re-correr la cohorte: 4 KB en vez de seis clones.
    """

    @staticmethod
    def _tabla(cabecera):
        lineas = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8").splitlines()
        i = lineas.index(cabecera)
        filas = []
        for lin in lineas[i + 2:]:
            if not lin.startswith("|"):
                break
            filas.append([c.strip().strip("`") for c in lin.strip("|").split("|")])
        return filas

    @staticmethod
    def _num(txt):
        txt = txt.replace(" ", "").replace(",", ".").strip()
        return float(txt.rstrip("%")) / (100.0 if txt.endswith("%") else 1.0)

    def setUp(self):
        self.carga = json.loads((RAIZ / "medicion_fase.json").read_text(encoding="utf-8"))

    def test_1_la_captura_declara_de_donde_sale(self):
        self.assertTrue(self.carga["medido_en"].endswith("+00:00"))
        self.assertIn("fase_py.py", self.carga["comando"])
        self.assertEqual(len(self.carga["filas"]), 6)

    def test_2_particion_publicada_igual_a_la_medida(self):
        filas = self._tabla("| sujeto | commit | aristas | import | deferred | type |"
                            " d | t | ciclos | modulos | sin_resolver |")
        self.assertEqual([f[0] for f in filas], [x["sujeto"] for x in self.carga["filas"]])
        for celda, medido in zip(filas, self.carga["filas"]):
            aristas, imp, dif, typ = (self._num(c) for c in celda[2:6])
            self.assertEqual((aristas, imp, dif, typ),
                             (medido["aristas"], medido["import"], medido["deferred"], medido["type"]),
                             celda[0])
            self.assertAlmostEqual(self._num(celda[6]), medido["d"], delta=6e-4, msg=celda[0])
            self.assertAlmostEqual(self._num(celda[7]), medido["t"], delta=6e-4, msg=celda[0])
            self.assertEqual([int(x) for x in celda[8].split("->")],
                             [medido["ciclos_todas"], medido["ciclos_import"]], celda[0])
            self.assertEqual([int(x) for x in celda[9].split("->")],
                             [medido["modulos_todas"], medido["modulos_import"]], celda[0])
            self.assertEqual(int(celda[10]), medido["sin_resolver"], celda[0])
            if len(celda) > 11:  # la pagina puede publicar la compuerta; si lo hace, cuadra
                self.assertAlmostEqual(self._num(celda[11]), medido["cobertura"], delta=6e-4)

    def test_3_codominio_publicado_igual_al_medido(self):
        filas = self._tabla("| sujeto | type | destinos | t_only | rho_reserva |")
        self.assertEqual([f[0] for f in filas], [x["sujeto"] for x in self.carga["filas"]])
        for celda, medido in zip(filas, self.carga["filas"]):
            self.assertEqual(int(celda[1]), medido["type"], celda[0])
            self.assertEqual(int(celda[2]), medido["t_destinos"], celda[0])
            self.assertEqual(int(celda[3]), medido["t_only"], celda[0])
            self.assertAlmostEqual(self._num(celda[4]), medido["rho_reserva"], delta=6e-4, msg=celda[0])

    def test_4_el_veredicto_publicado_sale_del_instrumento(self):
        self.assertEqual(self.carga["filas"][-1]["sujeto"], "poetry")
        veredicto = f._h_p6_6(self.carga["filas"])
        self.assertIn("REFUTADA", veredicto)
        self.assertIn("0.3598", veredicto)
        self.assertIn("REFUTADA", (RAIZ / "BARRIDO.md").read_text(encoding="utf-8"))

    def test_5_forma_del_codominio_publicada_igual_a_la_medida(self):
        filas = self._tabla("| sujeto | destino que más recibe | ocurrencias | de `E_type` | top-3 |")
        self.assertEqual([f[0] for f in filas], [x["sujeto"] for x in self.carga["filas"]])
        for celda, medido in zip(filas, self.carga["filas"]):
            destino, n = medido["t_ranking"][0]
            self.assertEqual(celda[1], destino, celda[0])
            self.assertEqual(int(celda[2]), n, celda[0])
            self.assertAlmostEqual(self._num(celda[3]), n / medido["type"], delta=6e-4, msg=celda[0])
            self.assertAlmostEqual(self._num(celda[4]), medido["t_top3"], delta=6e-4, msg=celda[0])

    def test_6_h_p6_7_confirmada_y_nombrada(self):
        veredicto = f._h_p6_7(self.carga["filas"])
        self.assertTrue(veredicto.startswith("H-P6-7 CONFIRMADA"), veredicto)
        self.assertIn("tests.types", veredicto)

    def test_7_origen_publicado_igual_a_la_medida(self):
        filas = self._tabla("| sujeto | origen_test | t | t_prod | t_test |")
        self.assertEqual([f[0] for f in filas], [x["sujeto"] for x in self.carga["filas"]])
        for celda, medido in zip(filas, self.carga["filas"]):
            # la identidad del dominio se comprueba sobre la captura, no se supone
            self.assertEqual(medido["origen_prod"] + medido["origen_test"], medido["aristas"], celda[0])
            self.assertEqual(medido["tipo_prod"] + medido["tipo_test"], medido["type"], celda[0])
            self.assertAlmostEqual(self._num(celda[1]), medido["origen_test"] / medido["aristas"],
                                   delta=6e-4, msg=celda[0])
            for i, clave in enumerate(("t", "t_prod", "t_test"), start=2):
                self.assertAlmostEqual(self._num(celda[i]), medido[clave], delta=6e-4,
                                       msg=f"{celda[0]} {clave}")

    def test_8_h_p6_8_confirma_y_da_la_vuelta_al_ranking(self):
        veredicto = f._h_p6_8(self.carga["filas"])
        self.assertTrue(veredicto.startswith("H-P6-8 CONFIRMADA"), veredicto)
        self.assertIn("C1 CONFIRMADA", veredicto)
        self.assertIn("C2 CONFIRMADA", veredicto)
        # el hallazgo no es un digito: es que las dos ordenaciones no coinciden
        por_t = [x["sujeto"] for x in sorted(self.carga["filas"], key=lambda x: -x["t"])]
        por_prod = [x["sujeto"] for x in sorted(self.carga["filas"], key=lambda x: -x["t_prod"])]
        self.assertEqual((por_t[0], por_prod[0]), ("poetry", "pydantic"))
        self.assertNotEqual(por_t, por_prod)
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn("H-P6-8", pagina)
        # la cifra que cierra H-P6-7 sin copiarla: se recalcula de la captura
        poe = next(x for x in self.carga["filas"] if x["sujeto"] == "poetry")
        self.assertEqual(round(100 * poe["tipo_test"] / poe["type"]), 75)


if __name__ == "__main__":
    unittest.main()
