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
  · una cuota de nodos leida como `sigma`       -> `sigma` es de aristas: el proxy solo acierta
                                                   si las dos densidades de import coinciden
  · una muestra elegida despues de ver el numero -> el pin del septimo sujeto va sellado antes de
                                                   clonar y su captura es propia, no una fila mas
                                                   de la cohorte que ya esta citada
  · la masa que el grafo contiene leida como su precio -> el lector barato ve el 94,6 % de la masa
                                                   de tipo y aun asi no puede nombrar los ficheros:
                                                   magnitud y domicilio son dos clausulas y no se
                                                   implican, y el presupuesto se mide por arbol
  · la RUTA es el paquete                       -> su `__init__` no se indexa: sus importaciones
                                                   se declaran como deuda de cobertura y el sujeto
                                                   sale del test, en vez de dar 3 aristas de 7
                                                   con `cobertura = 1.0`
  · un recibo que cotiza sin calibracion        -> el precio sale `NO_COTIZADO` con la fuente que
                                                   lo niega; `precio_medido.json` mide otro sujeto
                                                   y cruzarlo con N1/N2/N3 serian dos sujetos
  · deuda declarada leida como deuda pagada     -> `aristas_no_indexadas` cuenta lo que se pierde
                                                   y `modulos_omitidos` los nodos que faltan:
                                                   dos numeros, no uno
  · un recibo cotizado sin bandera              -> `--tarifas` es el acto que convierte una tarifa en precio:
                                                   sin la bandera la salida es `NO_COTIZADO`
                                                   aunque el fichero este al lado, y la linea
                                                   de repro la ensena para que se pueda repetir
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


class SCCFases(unittest.TestCase):
    """v0.4.0: fases encadenadas, grados de libertad m_S, beta1 y puentes con impacto."""

    FICHEROS = {
        "pkg/__init__.py": "",
        "pkg/i1.py": "import pkg.i2\nimport pkg.t1\n",
        "pkg/i2.py": "import pkg.i1\n\ndef f():\n    import pkg.d1\n",
        "pkg/d1.py": "def g():\n    import pkg.i1\n",
        "pkg/t1.py": "if TYPE_CHECKING:\n    import pkg.i1\n",
        "pkg/solo.py": "X = 1\n",
        "pkg/rap.py": "from . import rap\n",
    }

    def _medir(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return f._medir(_arbol(Path(tmp.name), self.FICHEROS))

    def test_1_tres_fases_m_y_beta1(self):
        m = self._medir()
        self.assertEqual((m["scc_mayor_all"], m["scc_mayor_runtime"],
                          m["scc_mayor_import"]), (4, 3, 2))
        self.assertEqual((m["m_all"], m["m_runtime"], m["m_import"]), (4, 5, 6))
        self.assertEqual((m["beta1_scc_all"], m["beta1_scc_runtime"],
                          m["beta1_scc_import"]), (4, 3, 2))
        self.assertEqual((m["beta1_cond_all"], m["beta1_cond_runtime"],
                          m["beta1_cond_import"]), (0, 0, 0))
        self.assertEqual((m["scc_universo"], m["ficheros"]), (7, 7))
        self.assertEqual((m["cond_v_all"], m["cond_c_all"]), (4, 4))
        # El lazo de `pkg.rap` cuenta un ciclo de longitud 1 y no cambia la SCC mayor.
        self.assertEqual((m["scc_mayor"], m["beta1_scc_import"]), (4, 2))

    def test_2_beta1_cond_cuenta_diamantes_e_incluye_aislados(self):
        diam = f._metricas_scc({("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")},
                               {"a", "b", "c", "d"})
        self.assertEqual((diam["scc_mayor"], diam["scc_n"], diam["m"]),
                         (0, 0, 4))
        self.assertEqual((diam["beta1_scc"], diam["beta1_cond"]), (0, 1))
        self.assertEqual((diam["cond_e"], diam["cond_v"], diam["cond_c"]), (4, 4, 1))
        tri = f._metricas_scc({("x", "y"), ("y", "z"), ("z", "x")}, {"x", "y", "z", "w"})
        self.assertEqual((tri["scc_mayor"], tri["m"], tri["beta1_scc"], tri["beta1_cond"]),
                         (3, 2, 1, 0))
        self.assertEqual((tri["cond_e"], tri["cond_v"], tri["cond_c"]), (0, 2, 2))
        lazo = f._metricas_scc({("s", "s")}, {"s"})
        self.assertEqual((lazo["scc_mayor"], lazo["m"], lazo["beta1_scc"],
                          lazo["beta1_cond"]), (0, 1, 1, 0))
        ais = f._metricas_scc({("a", "b")}, {"a", "b", "z"})
        self.assertEqual((ais["m"], ais["cond_e"], ais["cond_v"], ais["cond_c"]),
                         (3, 1, 3, 2))

    def test_3_puentes_fuertes_impacto_conjunto_y_hub(self):
        m = self._medir()
        p = m["puentes_fuertes"]
        self.assertEqual((p["n"], p["peelers"], p["fracturas"], p["sin_cambio_cmax"],
                          p["max_dcmax"]), (5, 4, 1, 0, 2))
        self.assertEqual(p["por_tipo"], {"deferred": 2, "import": 2, "type": 1})
        self.assertEqual(p["por_clase"], {"import": 2, "deferred": 2, "type": 1})
        self.assertEqual(p["hub"], {"vertice": "pkg.i1", "puentes": 4})
        self.assertEqual(p["top_incidencia"][0], {"vertice": "pkg.i1", "puentes": 4})
        aristas = {(a["origen"], a["destino"]): a for a in p["aristas"]}
        self.assertNotIn(("pkg.i2", "pkg.i1"), aristas)  # tiene camino alterno via d1
        self.assertEqual(aristas[("pkg.i1", "pkg.i2")]["dcmax"], 2)
        self.assertEqual(aristas[("pkg.i1", "pkg.i2")]["dm"], 2)
        self.assertEqual(aristas[("pkg.d1", "pkg.i1")]["tipo"], "deferred")
        self.assertEqual(aristas[("pkg.t1", "pkg.i1")]["tipo"], "type")
        self.assertEqual(aristas[("pkg.t1", "pkg.i1")]["dcmax"], 1)
        self.assertEqual(p["conjunto"], {"scc_mayor": 0, "m": 7, "dcmax": 4, "dm": 3})

    def test_4_cli_publica_fases_en_json_y_recibo(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = _arbol(Path(tmp), self.FICHEROS)
            r_json = subprocess.run(
                [sys.executable, str(HERRAMIENTA), "--sujeto", f"fases={ruta}", "--json"],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(r_json.returncode, 0, r_json.stderr)
            fila = json.loads(r_json.stdout)["filas"][0]
            self.assertEqual((fila["scc_mayor_all"], fila["scc_mayor_runtime"],
                              fila["scc_mayor_import"]), (4, 3, 2))
            self.assertEqual((fila["m_all"], fila["m_runtime"], fila["m_import"]), (4, 5, 6))
            self.assertEqual(fila["puentes_fuertes"]["hub"],
                             {"vertice": "pkg.i1", "puentes": 4})
            r_md = subprocess.run(
                [sys.executable, str(HERRAMIENTA), "--sujeto", f"fases={ruta}", "--recibo-md"],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(r_md.returncode, 0, r_md.stderr)
            texto = r_md.stdout
            self.assertIn("@v0.4.0", texto)
            self.assertIn("scc mayor all 4 · runtime 3 · import 2", texto)
            self.assertIn("m all 4 · runtime 5 · import 6", texto)
            self.assertIn("beta1 SCC all 4 · runtime 3 · import 2", texto)
            self.assertIn("puentes fuertes all: 5 (deferred 2, import 2, type 1)", texto)
            self.assertIn("hub pkg.i1 (4)", texto)
            self.assertLessEqual(len(texto.splitlines()), 25)


class RaizPaquete(unittest.TestCase):
    """La RUTA puede ser el paquete: lo que el indice no nombra se declara, no se omite."""

    CENSO = {
        "__init__.py": "from .core import Motor\nfrom .tipos import Contrato\n",
        "core.py": "from .tipos import Contrato\n",
        "tipos.py": "Contrato = 1\n",
    }

    def test_init_raiz_es_deuda_y_no_verde(self):
        """3 de 7 aristas con `cobertura = 1.0` era el falso verde de la direccion peligrosa."""
        with tempfile.TemporaryDirectory() as tmp:
            paquete = _arbol(Path(tmp) / "mipaq", self.CENSO)
            m = f._medir(paquete)
            self.assertEqual((m["aristas"], m["no_indexadas"], m["cobertura"]), (1, 2, 0.3333))
            self.assertLess(m["cobertura"], 0.9)

    def test_el_padre_no_declara_deuda(self):
        """Pasar el directorio que lo contiene mide el paquete entero y no debe nada."""
        with tempfile.TemporaryDirectory() as tmp:
            paquete = _arbol(Path(tmp) / "mipaq", self.CENSO)
            m = f._medir(paquete.parent)
            self.assertEqual((m["aristas"], m["no_indexadas"], m["cobertura"]), (3, 0, 1.0))

    def test_init_raiz_sin_imports_no_es_deuda(self):
        """Una deuda que no existe se declararia como ruido: un `__init__` vacio no pierde nada."""
        with tempfile.TemporaryDirectory() as tmp:
            paquete = _arbol(Path(tmp) / "mipaq", {"__init__.py": "",
                                                   "a.py": "from .b import X\n",
                                                   "b.py": "X = 1\n"})
            m = f._medir(paquete)
            self.assertEqual((m["no_indexadas"], m["cobertura"]), (0, 1.0))


class Recibo(unittest.TestCase):
    """`--recibo-md`: la cara publica de la MISMA corrida, y el precio solo con fuente.

    El primer contacto es el unico acto irreversible del producto: un recibo que cotiza sin
    calibracion, o que firma integridad sobre un grafo incompleto, no se corrige despues.
    """

    CENSO = RaizPaquete.CENSO

    @staticmethod
    def _correr(etiqueta: str, ruta: Path):
        salida = subprocess.run(
            [sys.executable, str(HERRAMIENTA), "--sujeto", f"{etiqueta}={ruta}", "--recibo-md"],
            capture_output=True, text=True, timeout=120,
        )
        return salida.returncode, salida.stdout

    def test_1_la_deuda_se_publica_desglosada_no_en_un_solo_numero(self):
        """Aristas no indexadas y modulos omitidos son dos deudas: se declaran por separado."""
        with tempfile.TemporaryDirectory() as tmp:
            paquete = _arbol(Path(tmp) / "mipaq", self.CENSO)
            m = f._medir(paquete)
            self.assertEqual((m["no_indexadas"], m["modulos_omitidos"]), (2, 1))
            rc, texto = self._correr("pkg", paquete)
            self.assertEqual(rc, 0)
            self.assertIn("cobertura: 0,3333", texto)
            self.assertIn("aristas no indexadas 2", texto)
            self.assertIn("1 omitido(s)", texto)
            self.assertIn("pasa el directorio que lo CONTIENE", texto)

    def test_2_el_directorio_padre_no_declara_deuda_ni_la_cobra(self):
        """Un recibo que anuncia una deuda inexistente ensena a ignorar el aviso."""
        with tempfile.TemporaryDirectory() as tmp:
            paquete = _arbol(Path(tmp) / "mipaq", self.CENSO)
            m = f._medir(paquete.parent)
            self.assertEqual((m["no_indexadas"], m["modulos_omitidos"]), (0, 0))
            _, texto = self._correr("padre", paquete.parent)
            self.assertNotIn("pasa el directorio que lo CONTIENE", texto)

    def test_3_sin_calibracion_el_precio_es_no_cotizado_y_no_un_numero(self):
        """`precio_medido.json` mide OTRO sujeto: cruzarlo con N1/N2/N3 serian dos sujetos."""
        tarifas, fuente = f._tarifas(RAIZ / f.PRECIO)
        self.assertEqual(tarifas, {})
        self.assertIn("no declara niveles", fuente)
        self.assertIn("NO_COTIZADO", f._cotiza(1, tarifas, fuente))
        fila = {**_espina("ve", {"a": 6, "b": 4}, {"a": 5, "b": 5}, {}),
                "aristas": 3, "import": 2, "deferred": 1, "type": 1, "ficheros": 4,
                "no_indexadas": 0, "modulos_omitidos": 0, "scc_mayor": 2}
        texto = f._recibo([fila])
        self.assertIn("nivel: N1 autodiagnostico", texto)
        self.assertIn("precio: NO_COTIZADO", texto)

    def test_4_el_precio_publicado_es_exactamente_el_declarado(self):
        """Paridad: ni una cifra del recibo que no este en la calibracion, ni al reves."""
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "calibracion.json"
            ruta.write_text(json.dumps({"niveles": {
                "N1": {"importe": "0"}, "N3": {"importe": "2,400", "periodo": "una vez"},
            }}), encoding="utf-8")
            tarifas, fuente = f._tarifas(ruta)
        self.assertEqual(tarifas, {1: "0", 3: "2,400 una vez"})
        self.assertEqual(f._cotiza(3, tarifas, fuente), "2,400 una vez (`calibracion.json`)")
        # un nivel que la calibracion no declara no hereda la cifra vecina
        self.assertEqual(f._cotiza(2, tarifas, fuente), "NO_COTIZADO (`calibracion.json`)")

    def test_5_el_recibo_cabe_en_veinticinco_lineas(self):
        """El primer contacto se lee sin scroll: un recibo largo no se lee, se archiva."""
        fila = {**_espina("ve", {"a": 6, "b": 4}, {"a": 5, "b": 5}, {}),
                "aristas": 3, "import": 2, "deferred": 1, "type": 1, "ficheros": 4,
                "no_indexadas": 0, "modulos_omitidos": 0, "scc_mayor": 2}
        self.assertLessEqual(len(f._recibo([fila]).splitlines()), 25)

    def test_6_la_calibracion_del_producto_declara_procedencia_y_orden(self):
        """Una tarifa sin procedencia es una cifra con firma: el fichero la declara o no vale."""
        datos = json.loads((RAIZ / f.CALIBRACION).read_text(encoding="utf-8"))
        self.assertTrue(datos.get("procedencia"), "la calibracion B2B no dice de donde sale")
        importes = [int(datos["niveles"][f"N{n}"]["importe"]) for n in (1, 2, 3)]
        self.assertEqual(importes, sorted(importes), "un peldano caro mas barato que el anterior")
        self.assertEqual(importes[0], 0, "N1 es la puerta: si cobra, no es autodiagnostico")

    def test_7_el_recibo_con_tarifas_nombra_la_fuente_y_ensena_la_bandera(self):
        """Lo que el recibo cotiza, el comando impreso lo reproduce; si no, el primer contacto miente."""
        fila = {**_espina("ve", {"a": 6, "b": 4}, {"a": 5, "b": 5}, {}),
                "aristas": 3, "import": 2, "deferred": 1, "type": 1, "ficheros": 4,
                "no_indexadas": 0, "modulos_omitidos": 0, "scc_mayor": 2}
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "calibracion_b2b.json"
            ruta.write_text(json.dumps({"niveles": {
                "N1": {"importe": "0", "periodo": "sin costo"}}}), encoding="utf-8")
            texto = f._recibo([fila], str(ruta))
        self.assertIn(f"--tarifas {ruta}", texto)
        self.assertIn("precio: 0 sin costo (`calibracion_b2b.json`)", texto)
        self.assertNotIn("precio: NO_COTIZADO", texto)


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
                         "modulos_todas": 3, "modulos_import": 2, "scc_mayor": 2,
                         "scc_mayor_all": 2, "scc_mayor_runtime": 1, "scc_mayor_import": 0,
                         "sin_resolver": 0}, "abc1234"),
            f.fila("b", {"aristas": 0, "import": 0, "deferred": 0, "type": 0, "d": None,
                         "t": None, "cobertura": None, "ciclos_todas": 0, "ciclos_import": 0,
                         "modulos_todas": 0, "modulos_import": 0, "scc_mayor": 0,
                         "scc_mayor_all": 0, "scc_mayor_runtime": 0, "scc_mayor_import": 0,
                         "sin_resolver": 3}, "def5678"),
        ]
        lineas = f.tabla(filas).splitlines()
        self.assertEqual(len(lineas), 4)
        self.assertEqual(len({lin.count("|") for lin in lineas}), 1)
        self.assertEqual(lineas[0].count("|") - 1, 12)
        self.assertIn("scc all/runtime/import", lineas[0])
        self.assertIn("| 2/1/0 |", lineas[2])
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


class Proxy(unittest.TestCase):
    """H-P6-9: una cuota de nodos (ficheros, lineas) contra `sigma`, que es de aristas.

    La identidad que sostiene el corte es exacta: `sigma = r·alpha/(r·alpha + 1 - r)` con
    `alpha` el cociente de las dos densidades de import. Un proxy solo acierta si `alpha` = 1,
    y el signo del error es el signo de `alpha - 1`, que no se puede fijar antes de medir.
    """

    def test_cuentas_sobre_el_universo_indexado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "pkg/__init__.py": "",
                "pkg/nucleo.py": "X = 1\nY = 2\n",
                "pkg/usa.py": "from pkg import nucleo\n",
                "tests/test_usa.py": "from pkg import nucleo\n\n\n",
            })
            m = f._medir(raiz)
        # los nodos se cuentan sobre TODOS los ficheros indexados: cierran con el total
        self.assertEqual(m["fich_prod"] + m["fich_test"], m["ficheros"])
        self.assertEqual((m["fich_test"], m["fich_prod"]), (1, 3))
        self.assertEqual((m["lineas_test"], m["lineas_prod"]), (3, 3))
        self.assertAlmostEqual(m["r_fich"], 0.25)
        self.assertAlmostEqual(m["r_lineas"], 0.5)

    def test_identidad_del_peso_con_densidades(self):
        for fich_test, fich_prod, e_test, e_prod in ((1, 3, 1, 3), (5, 5, 1, 9), (2, 8, 6, 6)):
            sigma = e_test / (e_test + e_prod)
            r = fich_test / (fich_test + fich_prod)
            alpha = (e_test / fich_test) / (e_prod / fich_prod)
            self.assertAlmostEqual(sigma, r * alpha / (r * alpha + 1 - r), places=12)
            self.assertEqual(sigma > r, alpha > 1)  # el signo del error es el de alpha - 1

    def test_veredicto_tres_estados(self):
        def fila(sujeto, sigma, rl, rf, **extra):
            return dict(_fila(sujeto=sujeto, aristas=100, origen_test=round(100 * sigma),
                              r_lineas=rl, r_fich=rf), **extra)

        justas = [fila("a", 0.30, 0.28, 0.35), fila("b", 0.40, 0.36, 0.50)]
        self.assertTrue(f._h_p6_9(justas).startswith("H-P6-9 CONFIRMADA"))
        # C1 dentro y C2 muerta: contar ficheros predice igual de bien que contar lineas
        self.assertIn("PARCIAL", f._h_p6_9([fila("a", 0.30, 0.28, 0.28),
                                            fila("b", 0.40, 0.36, 0.41)]))
        self.assertIn("C1 REFUTADA POR COTA", f._h_p6_9([fila("a", 0.30, 0.15, 0.05),
                                                         fila("b", 0.40, 0.30, 0.05)]))
        refutada = f._h_p6_9([fila("a", 0.30, 0.05, 0.05), fila("b", 0.40, 0.05, 0.05)])
        self.assertTrue(refutada.startswith("H-P6-9 REFUTADA"), refutada)
        self.assertIn("C1 REFUTADA (falsador)", refutada)
        # cobertura baja no deja comparar dos universos: no se emite veredicto
        self.assertIn("NO_MEDIDO EN COBERTURA",
                      f._h_p6_9([fila("a", 0.30, 0.28, 0.35, cobertura=0.5),
                                 fila("b", 0.40, 0.36, 0.50)]))
        self.assertIn("NO_MEDIDO", f._h_p6_9([fila("a", 0.30, 0.28, 0.35)]))

    def test_cota_contiene_el_nucleo_y_se_abre_con_sigma(self):
        filas = [
            dict(_fila(sujeto="poetry", aristas=1501, origen_test=869, type=403,
                       tipo_prod=161, origen_prod=632, t_prod=0.2547)),
            dict(_fila(sujeto="fastapi", aristas=1910, origen_test=1247, type=1,
                       tipo_prod=1, origen_prod=663, t_prod=0.0015)),
            dict(_fila(sujeto="sin-nucleo", aristas=10, origen_test=10, type=0,
                       tipo_prod=0, origen_prod=0)),
        ]
        cotas, resumen = f.cota_rescate(filas)
        self.assertEqual([c[0] for c in cotas], ["poetry", "fastapi"])  # sigma = 1 no acota
        poetry, fastapi = cotas
        self.assertLess(poetry[1], poetry[4])  # 0 < t_prod medido
        self.assertLess(poetry[4], poetry[2])  # y por debajo del borde superior
        # con t_test = 0 el nucleo medido cae EN el borde: la identidad, comprobada
        self.assertAlmostEqual(fastapi[4], fastapi[2], places=6)
        self.assertGreater(poetry[3], 0.60)
        self.assertLess(fastapi[3], 0.01)
        self.assertIn("`poetry`", resumen)
        self.assertIn("`fastapi`", resumen)
        self.assertIn("1 de 2", resumen)


class TablaPublicada(unittest.TestCase):
    """La cifra publicada ES la corrida: si una deriva, esto falla.

    Lee `medicion_fase.json` (la captura fechada) contra las tablas de `BARRIDO.md`.
    Sin red y sin re-correr la cohorte: 5 KB en vez de seis clones.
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

    @staticmethod
    def _pp(txt):
        """Una desviacion entre cuotas se publica en puntos porcentuales, no en porcentaje."""
        return float(txt.replace(" ", "").replace(",", ".").replace("pp", "")) / 100.0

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

    def test_9_proxy_publicado_igual_a_la_medida(self):
        filas = self._tabla("| sujeto | sigma | r_lineas | r_fich | d_lineas | d_fich |")
        self.assertEqual([f[0] for f in filas], [x["sujeto"] for x in self.carga["filas"]])
        for celda, medido in zip(filas, self.carga["filas"]):
            self.assertEqual(medido["fich_prod"] + medido["fich_test"], medido["ficheros"], celda[0])
            sigma = medido["origen_test"] / medido["aristas"]
            r_lineas = medido["lineas_test"] / (medido["lineas_test"] + medido["lineas_prod"])
            self.assertAlmostEqual(self._num(celda[1]), sigma, delta=6e-4, msg=celda[0])
            self.assertAlmostEqual(self._num(celda[2]), r_lineas, delta=6e-4, msg=celda[0])
            self.assertAlmostEqual(self._num(celda[3]), medido["fich_test"] / medido["ficheros"],
                                   delta=6e-4, msg=celda[0])
            self.assertAlmostEqual(self._pp(celda[4]), abs(sigma - r_lineas), delta=6e-4, msg=celda[0])
            self.assertAlmostEqual(self._pp(celda[5]), abs(sigma - medido["r_fich"]), delta=6e-4,
                                   msg=celda[0])

    def test_10_veredicto_anchos_y_densidades_salen_de_la_captura(self):
        veredicto = f._h_p6_9(self.carga["filas"])
        self.assertTrue(veredicto.startswith("H-P6-9 PARCIAL"), veredicto)
        self.assertIn("C1 REFUTADA (falsador)", veredicto)
        self.assertIn("C2 CONFIRMADA", veredicto)
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn("H-P6-9", pagina)
        cotas, resumen = f.cota_rescate(self.carga["filas"])
        for sujeto, lo, hi, _, medido in cotas:
            self.assertLessEqual(lo, medido, sujeto)
            self.assertLessEqual(medido, hi + 1e-12, sujeto)
        angosta = min(cotas, key=lambda c: c[3])
        ancha = max(cotas, key=lambda c: c[3])
        self.assertEqual((angosta[0], ancha[0]), ("fastapi", "poetry"))
        for c in (angosta, ancha):  # los anchos citados en la pagina no se teclean
            self.assertIn(f"{c[3]:.4f}".replace(".", ","), pagina)
        self.assertEqual(sum(c[3] <= 0.05 for c in cotas), 1)
        self.assertIn("1 of 6", pagina)
        # las densidades que explican la fila peor medida, recalculadas de la captura
        httpx = next(x for x in self.carga["filas"] if x["sujeto"] == "httpx")
        d_test = httpx["origen_test"] / httpx["fich_test"]
        d_prod = httpx["origen_prod"] / httpx["fich_prod"]
        for cifra in (d_test, d_prod, d_test / d_prod):
            self.assertIn(f"{cifra:.2f}".replace(".", ","), pagina)
        pyd = next(x for x in self.carga["filas"] if x["sujeto"] == "pydantic")
        alfa_lineas = (pyd["origen_test"] / pyd["lineas_test"]) / (
            pyd["origen_prod"] / pyd["lineas_prod"])
        self.assertIn(f"{alfa_lineas:.3f}".replace(".", ","), pagina)


class FueraDeMuestra(unittest.TestCase):
    """La fila del septimo sujeto ES su corrida, y su pin no se movio despues de verla.

    `medicion_oos.json` es una captura propia y no una septima fila de `medicion_fase.json`:
    la cohorte de seis esta citada y el veredicto de H-P6-9 es funcion de esa cohorte, asi que
    anadirle un arbol reescribiria cuatro tablas y un veredicto ya publicados.
    """

    def setUp(self):
        self.cohorte = json.loads((RAIZ / "medicion_fase.json").read_text(
            encoding="utf-8"))["filas"]
        self.carga = json.loads((RAIZ / "medicion_oos.json").read_text(encoding="utf-8"))
        self.medido = self.carga["filas"][0]

    def test_1_el_sujeto_se_sello_antes_de_medirlo(self):
        self.assertEqual(len(self.carga["filas"]), 1)
        self.assertEqual(self.medido["sujeto"], f.OOS["etiqueta"])
        self.assertTrue(f.OOS["pin"].startswith(self.medido["commit"]),
                        (f.OOS["pin"], self.medido["commit"]))
        self.assertNotIn(self.medido["sujeto"], [x["sujeto"] for x in self.cohorte])
        self.assertTrue(self.carga["medido_en"].endswith("+00:00"))
        self.assertIn("--h-p6-10", self.carga["comando"])

    def test_2_tabla_publicada_igual_a_la_medida(self):
        filas = TablaPublicada._tabla(
            "| sujeto | commit | aristas | tipo | sigma | r_fich | alpha | t | t_prod | ancho |")
        self.assertEqual(len(filas), 1)
        celda, m = filas[0], self.medido
        self.assertEqual((celda[0], celda[1]), (m["sujeto"], m["commit"]))
        self.assertEqual((int(celda[2]), int(celda[3])), (m["aristas"], m["type"]))
        sigma = m["origen_test"] / m["aristas"]
        r_fich = m["fich_test"] / m["ficheros"]
        alpha = (m["origen_test"] / m["fich_test"]) / (m["origen_prod"] / m["fich_prod"])
        esperado = (sigma, r_fich, alpha, m["type"] / m["aristas"],
                    m["tipo_prod"] / m["origen_prod"], f._ancho(m))
        for txt, valor in zip(celda[4:10], esperado):
            self.assertAlmostEqual(TablaPublicada._num(txt), valor, delta=6e-4, msg=celda[0])

    def test_3_el_veredicto_de_la_pagina_es_el_del_instrumento(self):
        veredicto = f._h_p6_10(self.cohorte, self.medido)
        self.assertTrue(veredicto.startswith("H-P6-10 PARCIAL"), veredicto)
        self.assertIn("C1 REFUTADA (falsador)", veredicto)
        self.assertIn("C2 CONFIRMADA", veredicto)
        self.assertIn("C3 CONFIRMADA", veredicto)
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn("`H-P6-10` is PARCIAL", pagina)
        # las dos cifras que el veredicto nombra se publican, no se teclean
        m = self.medido
        d_fich = (m["origen_test"] / m["aristas"] - m["fich_test"] / m["ficheros"]) * 100
        self.assertIn("+" + f"{d_fich:.1f}".replace(".", ",") + " points", pagina)
        self.assertIn(f"{f._ancho(m) * 100:.2f}".replace(".", ",") + " %", pagina)

    def test_4_la_identidad_se_reproduce_fuera_de_muestra(self):
        m = self.medido
        r = m["fich_test"] / m["ficheros"]
        alpha = (m["origen_test"] / m["fich_test"]) / (m["origen_prod"] / m["fich_prod"])
        sigma = m["origen_test"] / m["aristas"]
        self.assertAlmostEqual(r * alpha / (r * alpha + 1 - r), sigma, delta=1e-12)
        self.assertEqual(sigma > r, alpha > 1)

    def test_5_la_cohorte_citada_sigue_teniendo_seis(self):
        self.assertEqual(len(self.cohorte), 6)
        self.assertTrue(f._h_p6_10(self.cohorte, self.medido).startswith("H-P6-10"))


class Ancho(unittest.TestCase):
    """El ancho del intervalo es una FUNCION del par, y no una tercera lectura.

    Lo que se somete a prueba no es el instrumento —`_ancho` calcula los dos extremos y los
    resta— sino la afirmacion publicada: que la formula cerrada lo reproduce sin informacion
    extra, y que la determinacion del nucleo solo ocurre en los rincones degenerados. Si el
    ancho fuese una medicion independiente, el umbral de 0,05 tendria contenido; como es una
    funcion de (t, sigma), el umbral solo separa sujetos por cuanto se tipan.
    """

    def setUp(self):
        self.filas = json.loads((RAIZ / "medicion_fase.json").read_text(
            encoding="utf-8"))["filas"]
        self.filas += json.loads((RAIZ / "medicion_oos.json").read_text(
            encoding="utf-8"))["filas"]

    @staticmethod
    def _regimen(t, sigma):
        if t >= sigma:
            return "A1" if t <= 1 - sigma else "A2"
        return "B1" if t <= 1 - sigma else "B2"

    def test_1_la_formula_cerrada_reproduce_el_ancho_medido(self):
        for m in self.filas:
            t = m["type"] / m["aristas"]
            sigma = f._sigma(m)
            cerrado = {"A1": sigma / (1 - sigma),
                       "A2": (1 - t) / (1 - sigma),
                       "B1": t / (1 - sigma),
                       "B2": 1.0}[self._regimen(t, sigma)]
            self.assertAlmostEqual(f._ancho(m), cerrado, delta=1e-15, msg=m["sujeto"])

    def test_2_los_siete_caen_en_el_mismo_regimen(self):
        regimenes = {self._regimen(m["type"] / m["aristas"], f._sigma(m))
                     for m in self.filas}
        self.assertEqual(regimenes, {"B1"})
        self.assertEqual(len(self.filas), 7)

    def test_3_solo_los_rincones_determinan_el_nucleo(self):
        aristas = 1000
        sin_pruebas = _fila(aristas=aristas, type=100, origen_test=0, origen_prod=900,
                            tipo_test=0, tipo_prod=100)
        sin_tipos = _fila(aristas=aristas, type=0, origen_test=300, origen_prod=700,
                          tipo_test=0, tipo_prod=0)
        todo_tipo = _fila(aristas=aristas, type=aristas, origen_test=300,
                          origen_prod=700, tipo_test=300, tipo_prod=700)
        generico = _fila(aristas=aristas, type=100, origen_test=300, origen_prod=700,
                         tipo_test=10, tipo_prod=90)
        for f_ in (sin_pruebas, sin_tipos, todo_tipo):
            self.assertEqual(f._ancho(f_), 0.0, f_["sujeto"])
        self.assertGreater(f._ancho(generico), 0.0)

    def test_4_el_umbral_se_retiro_de_la_pagina(self):
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        # la regla se retira como INSTRUCCION; se cita para poder retirarla
        self.assertNotIn("whenever the width exceeds 0,05, and no count", pagina)
        self.assertIn("This retires the threshold", pagina)
        self.assertIn("**(t, sigma, t_prod), always**", pagina)
        self.assertIn("`w = 0` only when `sigma = 0`, or `t = 0`, or `t = 1`", pagina)

    def test_5_el_par_no_separa_httpx_de_textual_y_la_espina_si(self):
        espina = {x["sujeto"]: x for x in json.loads(
            (RAIZ / "medicion_espina.json").read_text(encoding="utf-8"))["filas"]}
        httpx, textual = espina["httpx"], espina["textual"]
        t_prod = (httpx["t_prod"], textual["t_prod"])
        # Mismo nucleo de tipo (0,7 puntos) y presupuestos que difieren 8,3 veces.
        self.assertLess(abs(t_prod[0] - t_prod[1]), 0.01)
        k = [f._cubre(list(f._masa_espina(x, "type").values())) / x["fich_prod"]
             for x in (httpx, textual)]
        self.assertAlmostEqual(k[0] / k[1], 8.35, delta=0.02)
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn("8,3× apart on budget", pagina)
        self.assertIn("harden 2 files of 23", pagina)


class Espina(unittest.TestCase):
    """La cuarta coordenada: la captura de la espina es su corrida y la pagina la cita.

    `medicion_espina.json` no reescribe `medicion_fase.json`: la cohorte de seis esta citada
    en cuatro tablas y en dos veredictos. El septimo sujeto entra aqui porque la espina es
    una propiedad del arbol, no de la muestra, y se publica junto a la cohorte que la sostiene.
    """

    def setUp(self):
        self.carga = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))
        self.filas = self.carga["filas"]

    def test_1_la_captura_declara_origen_y_siete_sujetos(self):
        self.assertEqual(len(self.filas), 7)
        self.assertTrue(self.carga["medido_en"].endswith("+00:00"))
        self.assertIn("--espina", self.carga["comando"])
        # ningun pin se movio: cada fila empieza por el sha que el sujeto declara
        pines = {s["etiqueta"]: s["pin"] for s in f.SUJETOS}
        pines[f.OOS["etiqueta"]] = f.OOS["pin"]
        for fila in self.filas:
            self.assertTrue(pines[fila["sujeto"]].startswith(fila["commit"]),
                            (fila["sujeto"], fila["commit"], pines[fila["sujeto"]]))
        self.assertEqual([x["sujeto"] for x in self.filas][-1], f.OOS["etiqueta"])

    def test_2_tabla_publicada_igual_a_la_medida(self):
        filas = TablaPublicada._tabla(
            "| sujeto | t_prod | nucleo | destinos | tipo | mitad | mitad/nucleo"
            " | todas | todas/nucleo |")
        self.assertEqual([c[0] for c in filas], [x["sujeto"] for x in self.filas])
        for celda, m in zip(filas, self.filas):
            tipo, todas = f._masa_espina(m, "type"), f._masa_espina(m)
            k_tipo = f._cubre(list(tipo.values()))
            k_todas = f._cubre(list(todas.values()))
            self.assertEqual((int(celda[2]), int(celda[3]), int(celda[4])),
                             (m["fich_prod"], len(tipo), sum(tipo.values())), celda[0])
            self.assertEqual((int(celda[5]), int(celda[7])), (k_tipo, k_todas), celda[0])
            for txt, valor in ((celda[1], m["t_prod"]), (celda[6], k_tipo / m["fich_prod"]),
                               (celda[8], k_todas / m["fich_prod"])):
                self.assertAlmostEqual(TablaPublicada._num(txt), valor, delta=6e-4,
                                       msg=celda[0])

    def test_3_el_veredicto_de_la_pagina_es_el_del_instrumento(self):
        veredicto = f._h_p6_11(self.filas)
        self.assertTrue(veredicto.startswith("H-P6-11 CONFIRMADA"), veredicto)
        self.assertIn("C1 CONFIRMADA", veredicto)
        self.assertIn("C2 CONFIRMADA", veredicto)
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn("`H-P6-11` is CONFIRMADA on 7 of 7", pagina)
        # el peor presupuesto y el margen se publican con su valor computado, no a mano
        peor = max(f._cubre(list(f._masa_espina(m, "type").values())) / m["fich_prod"]
                   for m in self.filas)
        self.assertIn(f"{peor * 100:.1f}".replace(".", ",") + " %", pagina)
        self.assertIn(f"{peor / 0.20:.2f}".replace(".", ",") + "×", pagina)

    def test_4_la_espina_solo_cuenta_el_nucleo(self):
        for m in self.filas:
            for clase in f.CLASES:
                for destino in m["espina"][clase]:
                    self.assertNotIn("tests.", destino, (m["sujeto"], clase))
                    self.assertNotIn(".tests", destino, (m["sujeto"], clase))

    def test_5_la_cohorte_citada_no_se_reescribio(self):
        cohorte = json.loads((RAIZ / "medicion_fase.json").read_text(
            encoding="utf-8"))["filas"]
        self.assertEqual(len(cohorte), 6)
        self.assertEqual([x["sujeto"] for x in cohorte],
                         [s["etiqueta"] for s in f.SUJETOS])

class Recuperacion(unittest.TestCase):
    """`H-P6-12`: la lista de la espina NO se recupera del grafo que ejecuta.

    El corte se selló antes de leer el dato y cae en las dos cláusulas. Lo que se publica no es
    que los modulos falten —los 26 cargan— sino que el prefijo de la mitad es una estadistica
    de orden y el orden no sobrevive a un cambio de pesos.
    """

    def setUp(self):
        self.filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]

    def _cuenta(self, m):
        tipo = f._conjunto_cubre(f._masa_espina(m, "type"))
        run = f._conjunto_cubre(f._masa_espina(m, "import"))
        nombres = {n for n, _ in tipo}
        ejecutado = f._masa_espina(m, "import")
        return (nombres, {n for n, _ in run},
                sum(1 for n in nombres if n in ejecutado))

    def test_1_el_veredicto_cae_en_las_dos_clausulas(self):
        veredicto = f._h_p6_12(self.filas)
        self.assertTrue(veredicto.startswith("H-P6-12 REFUTADA"), veredicto)
        self.assertIn("C1 REFUTADA (falsador)", veredicto)
        self.assertIn("C2 REFUTADA (falsador)", veredicto)
        # la segunda clausula nombra cuantos nucleos caen, no solo el primero
        self.assertIn("en 5 de 7 nucleos", veredicto)

    def test_2_tabla_publicada_igual_a_la_medida(self):
        filas = TablaPublicada._tabla(
            "| sujeto | lista | prefijo | cargados | cabeza de ejecucion | dentro |")
        self.assertEqual([c[0] for c in filas], [m["sujeto"] for m in self.filas])
        for celda, m in zip(filas, self.filas):
            nombres, run, cargados = self._cuenta(m)
            ejecutado = f._masa_espina(m, "import")
            cabeza = sorted(ejecutado.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            self.assertEqual((int(celda[1]), int(celda[2]), int(celda[3])),
                             (len(nombres), len(nombres & run), cargados), celda[0])
            self.assertEqual(celda[4], cabeza, celda[0])
            self.assertEqual(celda[5], "si" if cabeza in nombres else "no", celda[0])

    def test_3_los_modulos_cargan_y_lo_que_no_sobrevive_es_el_orden(self):
        """La direccion peligrosa: leer la refutacion como 'los ficheros no existen'."""
        for m in self.filas:
            nombres, _, cargados = self._cuenta(m)
            self.assertEqual(cargados, len(nombres), m["sujeto"])
        self.assertEqual(sum(len(self._cuenta(m)[0]) for m in self.filas), 26)
        self.assertEqual(sum(len(self._cuenta(m)[0] & self._cuenta(m)[1])
                             for m in self.filas), 9)

    def test_4_la_refutacion_no_la_produce_el_sujeto_fuera_de_muestra(self):
        """`aiohttp` entro despues: si el veredicto dependiera de el, seria su hallazgo."""
        cohorte = self.filas[:-1]
        self.assertEqual([m["sujeto"] for m in cohorte][-1], "poetry")
        self.assertTrue(f._h_p6_12(cohorte).startswith("H-P6-12 REFUTADA"))

    def test_5_un_sujeto_sin_cobertura_sale_y_se_nombra(self):
        malo = dict(self.filas[0], sujeto="roto", cobertura=0.5)
        veredicto = f._h_p6_12([malo] + self.filas[1:])
        self.assertIn("roto (cobertura)", veredicto)
        self.assertTrue(veredicto.startswith("H-P6-12 REFUTADA"))


def _espina(nombre, tipo, imp, dif, nucleo=20, cobertura=1.0, fallos=()) -> dict:
    """Fila sintetica con la forma de `medicion_espina.json`: masas por destino y por fase."""
    return {"sujeto": nombre, "commit": "0" * 7, "nota": "sintetica", "t_prod": 0.05,
            "fich_prod": nucleo, "espina": {"type": tipo, "import": imp, "deferred": dif},
            "cobertura": cobertura, "fallos_parse": list(fallos)}


class Presupuesto(unittest.TestCase):
    """`H-P6-13`: la magnitud del acoplamiento es barata, el domicilio no.

    El corte se retiro antes de medirlo por algebra —`import + deferred` no anade un destino a la
    espina, solo reordena, y el orden es lo que H-P6-12 ya refuto— y se sustituyo por dos clausulas
    sobre masa. Lo que este banco protege es que la mitad confirmada no se lea como la otra: el
    grafo barato contiene el 94,6 % de la masa y aun asi no puede facturar la lista.
    """

    def setUp(self):
        self.filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]

    def test_1_el_veredicto_cae_parcial(self):
        veredicto = f._h_p6_13(self.filas)
        self.assertTrue(veredicto.startswith("H-P6-13 PARCIAL"), veredicto)
        self.assertIn("C1 CONFIRMADA", veredicto)
        self.assertIn("C2 EN BANDA MUERTA", veredicto)
        # la cola publica la masa que ningun grafo ejecuta, no solo el porcentaje
        self.assertIn("22 de 406", veredicto)

    def test_1b_las_cifras_de_la_pagina_son_las_de_la_captura(self):
        """Una cifra publicada sin lector envejece en la copia: esta se recalcula aqui."""
        masa = sum(f._fila_p6_13(m)[1] for m in self.filas)
        dentro = sum(f._fila_p6_13(m)[2] for m in self.filas)
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn(f"{dentro} of the {masa} type edges", pagina)
        self.assertIn(f"{100 * dentro / masa:.1f}".replace(".", ",") + " %", pagina)
        self.assertIn(f"Only {masa - dentro} edges of {masa} live in no executing", pagina)
        self.assertIn("is PARCIAL", pagina)

    def test_2_tabla_publicada_igual_a_la_medida(self):
        filas = TablaPublicada._tabla(
            "| sujeto | masa de tipo | en el grafo | presupuesto 3/4 | nucleo | parte |")
        self.assertEqual([c[0] for c in filas], [m["sujeto"] for m in self.filas])
        for celda, m in zip(filas, self.filas):
            nombre, masa, dentro, k, nucleo = f._fila_p6_13(m)
            self.assertEqual(nombre, celda[0])
            self.assertEqual((int(celda[1]), int(celda[2]), int(celda[3]), int(celda[4])),
                             (masa, dentro, k, nucleo), celda[0])
            self.assertAlmostEqual(TablaPublicada._num(celda[5]), k / nucleo, delta=6e-4,
                                   msg=celda[0])

    def test_3_el_presupuesto_es_techo_entero_y_se_agota_antes_o_no_es_cero(self):
        tipo = {"a": 4, "b": 3, "c": 1}
        ejecutado = {"a": 9, "b": 5, "c": 1}
        # tres cuartos de 8 son 6: entran a y b, y el techo es exacto, sin float
        self.assertEqual(f._presupuesto(tipo, ejecutado, 3, 4, 8), 2)
        # tres cuartos de 3 son 2,25 -> techo 3: basta `a`; y el orden manda sobre el tamano
        self.assertEqual(f._presupuesto(tipo, ejecutado, 3, 4, 3), 1)
        # masa que el ranking alcanzable no alcanza: None, nunca 0 modulos
        self.assertIsNone(f._presupuesto({"z": 5}, ejecutado, 3, 4, 5))
        self.assertIsNone(f._presupuesto(tipo, {}, 3, 4, 8))

    def test_4_la_masa_ejecutada_es_import_mas_deferred_y_no_type(self):
        m = _espina("s", {"a": 5, "b": 2}, {"a": 3, "c": 1}, {"b": 7, "d": 4})
        self.assertEqual(f._masa_ejecutada(m), {"a": 3, "c": 1, "b": 7, "d": 4})
        # el mismo destino suma las dos fases que corren, y `type` queda fuera
        m2 = _espina("s", {"a": 5}, {"a": 3}, {"a": 7})
        self.assertEqual(f._masa_ejecutada(m2), {"a": 10})

    def test_5_el_denominador_del_presupuesto_es_la_masa_alcanzable(self):
        """La direccion peligrosa: cobrar la masa total cuando el grafo solo alcanza parte."""
        # masa 12, solo 3 alcanzables; tres cuartos de 3 son 2,25 -> 3, y un solo modulo basta
        m = _espina("parcial", {"a": 3, "b": 9}, {"a": 1}, {})
        _, masa, dentro, k, _ = f._fila_p6_13(m)
        self.assertEqual((masa, dentro, k), (12, 3, 1))
        # tres cuartos de la masa TOTAL no se alcanza ni con el ranking entero: el instrumento
        # no puede prometerlo, y por eso el denominador es `dentro` y no `masa`
        self.assertIsNone(f._presupuesto({"a": 3, "b": 9}, {"a": 1}, 3, 4, masa))
        # el falsador de C2 con nucleo pequeno: dos modulos de tres ya pasan de la mitad
        m2 = _espina("caro", {"a": 2, "b": 4}, {"a": 1, "b": 1}, {}, nucleo=3)
        self.assertEqual(f._fila_p6_13(m2)[3], 2)
        veredicto = f._h_p6_13([m2, _espina("lleno", {"a": 3}, {"a": 3}, {}, nucleo=20),
                                _espina("lleno2", {"a": 2}, {"a": 2}, {}, nucleo=20)])
        self.assertIn("C2 REFUTADA (falsador)", veredicto)
        self.assertIn("pide 2 de 3 modulos para cubrir tres cuartos; el primero, `caro`",
                      veredicto)

    def test_6_el_veredicto_no_lo_produce_el_sujeto_fuera_de_muestra(self):
        cohorte = self.filas[:-1]
        self.assertEqual([m["sujeto"] for m in cohorte][-1], "poetry")
        self.assertTrue(f._h_p6_13(cohorte).startswith("H-P6-13 PARCIAL"))

    def test_7_un_sujeto_sin_masa_ejecutable_sale_y_se_nombra(self):
        # ejecuta, pero ninguna de sus aristas ejecutadas toca un destino de la espina
        mudo = _espina("mudo", {"a": 4}, {"b": 1}, {})
        veredicto = f._h_p6_13(self.filas + [mudo])
        self.assertIn("mudo (sin masa ejecutable)", veredicto)
        self.assertTrue(veredicto.startswith("H-P6-13 PARCIAL"), veredicto)
        # bajo tres medidos no hay veredicto: dos sujetos no son un universal
        self.assertIn("NO_MEDIDO", f._h_p6_13([self.filas[0], mudo]))


class Escalera(unittest.TestCase):
    """`H-P6-14`: tres peldaños de lector sobre un objetivo fijo.

    El corte nacio como lema —`k(import + deferred) <= k(import)`— y la medida lo dejo
    condicional: el peldaño ordena por la masa que ejecuta y acumula la de tipo. Lo que este
    banco protege es que el instrumento no lo vuelva a dar por hecho, porque un instrumento
    que suponga monotonia devuelve una cifra falsa sin fallar.
    """

    def setUp(self):
        self.filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]

    def test_1_el_veredicto_cae_parcial(self):
        veredicto = f._h_p6_14(self.filas)
        self.assertTrue(veredicto.startswith("H-P6-14 PARCIAL"), veredicto)
        self.assertIn("C1 EN BANDA MUERTA", veredicto)
        self.assertIn("C2 CONFIRMADA", veredicto)
        # los tres ciegos del peldaño 1 se nombran: un veredicto sin poblacion no es medible
        for ciego in ("textual", "httpx", "pydantic"):
            self.assertIsNone(f._escalera(
                next(m for m in self.filas if m["sujeto"] == ciego))[2], ciego)

    def test_2_el_peldano_2_puede_costar_mas_que_el_1(self):
        """La refutacion del lema, en la cohorte publicada y no en una sintetica."""
        poetry = next(m for m in self.filas if m["sujeto"] == "poetry")
        _, _, k1, k2, k3, _, _ = f._escalera(poetry)
        self.assertGreater(k2, k1)
        # el peldaño 3 si es monotono por construccion: ordena y acumula el mismo vector
        self.assertLessEqual(k3, k1)
        self.assertIn("El peldaño 2 no es gratis: en `poetry` pide 121 modulos frente a 111",
                      f._h_p6_14(self.filas))

    def test_3_objetivo_fijo_y_el_mismo_en_los_tres_peldanos(self):
        """Los dos `k` de la casa no son el mismo objeto: el de H-P6-14 cubre `9/10` de Sigma."""
        distintos = []
        for m in self.filas:
            fila = f._escalera(m)
            sigma = sum(f._masa_espina(m, "type").values())
            self.assertEqual(fila[1], sigma, m["sujeto"])
            for k in fila[2:5]:
                if k is None:
                    continue
                cubierto = sum(sorted(f._masa_espina(m, "type").values(),
                                      reverse=True)[:k])
                self.assertGreaterEqual(cubierto, -(-9 * sigma // 10), m["sujeto"])
            # el presupuesto de H-P6-13 ordena por otro denominador: `k*` y `k_1` no son el
            # mismo objeto, aunque en un sujeto concreto coincidan por coincidencia
            k_estrella = f._fila_p6_13(m)[3]
            distintos.append(k_estrella != fila[2])
        self.assertGreaterEqual(distintos.count(True), 5, distintos)

    def test_4_inaccesible_es_none_y_nunca_cero(self):
        """Un cero de indice no es estado del objeto: el peldaño barato no llega, no llega a 0.

        La masa que decide es la que el ranking ALCANZA, no la que pesa: un destino con una
        sola arista de `import` cuenta entero. `import` es ciego cuando los destinos que
        nombra no suman nueve decimos de `Sigma` — aqui 6 de 10.
        """
        ciego = _espina("ciego", {"a": 6, "b": 4}, {"a": 5}, {})
        fila = f._escalera(ciego)
        self.assertIsNone(fila[2])
        self.assertIsNone(fila[3])
        self.assertEqual(fila[4], 2)          # el resolutor si: los dos modulos
        self.assertEqual(fila[5], 1)          # y el residuo es una direccion
        # el mismo sujeto con `import` completo es accesible y no hay residuo
        ve = f._escalera(_espina("ve", {"a": 6, "b": 4}, {"a": 5, "b": 5}, {}))
        self.assertEqual((ve[2], ve[5]), (2, 0))

    def test_5_el_residuo_se_cobra_en_direcciones_y_tiene_banda(self):
        # cinco destinos que solo ve el resolutor sobre un nucleo de veinte: un cuarto
        caro = _espina("caro", {**{f"t{i}": 2 for i in range(5)}, "a": 10},
                       {"a": 10}, {}, nucleo=20)
        self.assertEqual(f._escalera(caro)[5], 5)
        veredicto = f._h_p6_14([caro, _espina("uno", {"a": 20}, {"a": 20}, {}, nucleo=100),
                                _espina("dos", {"a": 20}, {"a": 20}, {}, nucleo=100)])
        self.assertIn("C2 REFUTADA (falsador)", veredicto)
        self.assertIn("`caro`, con 5 destinos en 20 modulos", veredicto)
        # quince destinos que solo ve el resolutor sobre un nucleo de cien: entre un decimo
        # y un quinto, la banda muerta de C2
        dentro = _espina("medio", {**{f"t{i}": 1 for i in range(15)}, "a": 3},
                         {"a": 3}, {}, nucleo=100)
        self.assertIn("C2 EN BANDA MUERTA", f._h_p6_14(
            [dentro, _espina("uno", {"a": 20}, {"a": 20}, {}, nucleo=100),
             _espina("dos", {"a": 20}, {"a": 20}, {}, nucleo=100)]))

    def test_6_la_escalera_no_lo_produce_el_sujeto_fuera_de_muestra(self):
        cohorte = self.filas[:-1]
        self.assertEqual([m["sujeto"] for m in cohorte][-1], "poetry")
        self.assertTrue(f._h_p6_14(cohorte).startswith("H-P6-14 PARCIAL"))

    def test_7_un_sujeto_sin_masa_ejecutable_sale_y_se_nombra(self):
        mudo = _espina("mudo", {"a": 4}, {"b": 1}, {})
        veredicto = f._h_p6_14(self.filas + [mudo])
        self.assertIn("mudo (sin masa ejecutable)", veredicto)
        self.assertTrue(veredicto.startswith("H-P6-14 PARCIAL"), veredicto)
        self.assertIn("NO_MEDIDO", f._h_p6_14([self.filas[0], mudo]))

    def test_8_el_lector_minimo_es_el_primer_peldano_que_llega(self):
        """El orden de compra es el de la escalera, no el del numero de modulos.

        Un peldaño mas alto exige un lector mas caro, asi que el minimo se busca peldaño a
        peldaño. Ordenar por `k` elegiria el lector profundo cuando es el unico accesible y
        lo venderia como si fuera el barato.
        """
        self.assertEqual(f._lector_minimo(("x", 10, 3, 5, 1, 0, 20)), 1)
        self.assertEqual(f._lector_minimo(("x", 10, None, 5, 1, 0, 20)), 2)
        self.assertEqual(f._lector_minimo(("x", 10, None, None, 1, 0, 20)), 3)
        self.assertIsNone(f._lector_minimo(("x", 10, None, None, None, 0, 20)))
        # el barato pide mas modulos que el profundo y aun asi es el que se compra
        self.assertEqual(f._lector_minimo(("x", 10, 9, 12, 2, 0, 20)), 1)

    def test_9_la_escalera_se_mide_con_un_comando_sobre_un_arbol_propio(self):
        """El CTA del informe es una promesa: aqui se ejecuta sobre un arbol sintetico.

        Sin este test, `--escalera` seria una vista declarada y no medida, y el comando que
        se publica para que un cliente se autodiagnostique podria no existir.
        """
        with tempfile.TemporaryDirectory() as tmp:
            raiz = _arbol(Path(tmp), {
                "p/__init__.py": "",
                "p/a.py": "X = 1\n",
                "p/b.py": "from .a import X\n",
                "p/c.py": ("from typing import TYPE_CHECKING\n"
                           "if TYPE_CHECKING:\n"
                           "    from .a import X\n"
                           "    from .b import X as Y\n"),
            })
            r = subprocess.run([sys.executable, "-B", str(HERRAMIENTA),
                                "--sujeto", f"mio={raiz}", "--escalera"],
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("| sujeto | Sigma | import | import+deferred | anotaciones", r.stdout)
        self.assertIn("| `mio` |", r.stdout)
        # arbol de solo anotaciones: los dos peldaños sintacticos son ciegos y solo el
        # resolutor llega. Es el caso que hace del peldaño 3 precio de entrada y no mejora.
        self.assertIn("| inaccesible | inaccesible |", r.stdout)
        self.assertIn("peldaño 3 de 3", r.stdout)
        # un arbol no es una cohorte: el veredicto se publica con su motivo, no se omite
        self.assertIn("H-P6-14 NO_MEDIDO", r.stdout)

    def test_10_la_tabla_publicada_de_la_escalera_es_la_de_la_captura(self):
        """La pagina no es una copia: cada celda se recalcula contra `medicion_espina.json`.

        Es la misma compuerta que `TablaPublicada` aplica a la particion y al presupuesto. Un
        numero que se publica y no se recalcula envejece donde nadie mira, y aqui el que
        envejece es el que se le vende al cliente.
        """
        cab = ("| sujeto | `Σ` | rung 1 (`import`) | rung 2 (∪ deferred)"
               " | rung 3 (annotations) | residue | core | rung needed |")
        lineas = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8").splitlines()
        i = lineas.index(cab)
        publicadas = []
        for lin in lineas[i + 2:]:
            if not lin.startswith("|"):
                break
            publicadas.append([c.strip().strip("`") for c in lin.strip("|").split("|")])
        self.assertEqual([p[0] for p in publicadas], [m["sujeto"] for m in self.filas])
        for celda, m in zip(publicadas, self.filas):
            sujeto, sigma, k1, k2, k3, residuo, nucleo = f._escalera(m)
            self.assertEqual(int(celda[1]), sigma, sujeto)
            self.assertEqual((int(celda[5]), int(celda[6])), (residuo, nucleo), sujeto)
            self.assertEqual(int(celda[7]), f._lector_minimo(f._escalera(m)), sujeto)
            for col, k in zip(celda[2:5], (k1, k2, k3)):
                if k is None:
                    self.assertEqual(col, "inaccesible", sujeto)
                    continue
                modulos, parte = col.split("(")
                self.assertEqual(int(modulos), k, sujeto)
                self.assertAlmostEqual(
                    TablaPublicada._num(parte.rstrip(")")), k / nucleo, delta=6e-4,
                    msg=sujeto)


class Informe(unittest.TestCase):
    """El entregable se regenera de las capturas: si deriva de ellas, esto falla."""

    CAPTURAS = ("medicion_fase.json", "medicion_oos.json", "medicion_espina.json")

    def test_1_el_informe_versionado_es_el_que_producen_las_capturas(self):
        with tempfile.TemporaryDirectory() as tmp:
            for nombre in self.CAPTURAS:
                (Path(tmp) / nombre).write_bytes((RAIZ / nombre).read_bytes())
            destino = Path(tmp) / "INFORME_FASE_PY.md"
            self.assertEqual(f._informe(destino), 0)
            self.assertEqual(destino.read_bytes(),
                             (RAIZ / "INFORME_FASE_PY.md").read_bytes())

    def test_2_cada_fila_del_informe_es_la_de_su_captura(self):
        texto = (RAIZ / "INFORME_FASE_PY.md").read_text(encoding="utf-8")
        espina = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]
        for m in espina:
            tipo = f._conjunto_cubre(f._masa_espina(m, "type"))
            run = f._conjunto_cubre(f._masa_espina(m, "import"))
            comunes = len({n for n, _ in tipo} & {n for n, _ in run})
            self.assertIn(f"## `{m['sujeto']}` @ `{m['commit']}`", texto)
            self.assertIn(f"| recuperacion por el grafo ejecutado | {comunes} de"
                          f" {len(tipo)} en el prefijo de la mitad", texto, m["sujeto"])
            self.assertIn(f"| nucleo | {m['fich_prod']} de", texto, m["sujeto"])
            _, masa, dentro, k, nucleo = f._fila_p6_13(m)
            self.assertIn(f"| masa de tipo en el grafo que ejecuta | {dentro} de {masa}",
                          texto, m["sujeto"])
            self.assertIn(f"| presupuesto para tres cuartos | {k} de {nucleo} modulos",
                          texto, m["sujeto"])
            _, masa_escalera, k1, k2, k3, residuo, nucleo_escalera = f._escalera(m)
            self.assertIn(f"| escalera a nueve decimos de {masa_escalera} aristas", texto,
                          m["sujeto"])
            self.assertIn(f"| residuo de anotacion | {residuo} destino(s) que solo ve el",
                          texto, m["sujeto"])
            for k_peldano in (k1, k2, k3):
                if k_peldano is not None:
                    self.assertIn(f"{k_peldano} (", texto, m["sujeto"])
            self.assertIn(f"sobre {nucleo_escalera} modulos |", texto, m["sujeto"])

    def test_3_los_veredictos_del_informe_son_los_del_instrumento(self):
        texto = (RAIZ / "INFORME_FASE_PY.md").read_text(encoding="utf-8")
        espina = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]
        self.assertIn(f"`H-P6-11` — {f._h_p6_11(espina)}", texto)
        self.assertIn(f"`H-P6-12` — {f._h_p6_12(espina)}", texto)
        self.assertIn(f"`H-P6-13` — {f._h_p6_13(espina)}", texto)
        self.assertIn(f"`H-P6-14` — {f._h_p6_14(espina)}", texto)

    def test_5_el_informe_declara_sus_coordenadas_y_sus_limites(self):
        """Un limite que se cae del informe no protege a nadie: el conteo se verifica aqui."""
        texto = (RAIZ / "INFORME_FASE_PY.md").read_text(encoding="utf-8")
        self.assertIn("seis coordenadas", texto)
        # el limite que impide leer el peldaño 2 como una mejora gratuita
        self.assertIn("La escalera no es monotona por construccion", texto)
        # y el que impide confundir los dos presupuestos que se llaman `k`
        self.assertIn("Dos presupuestos se llaman `k` y no son el mismo objeto", texto)

    def test_6_el_informe_publica_el_comando_y_la_frontera_de_alcance(self):
        """El CTA es una cifra mas: si el comando desaparece del informe, deja de ser cierto.

        Y la frontera se declara donde se lee: estas cifras son resolucion Python. Un
        monorepo TypeScript resuelve por `exports`/`paths`/`node_modules`, y publicar esta
        tabla como si lo describiera seria un punto ciego con forma de resultado.
        """
        texto = (RAIZ / "INFORME_FASE_PY.md").read_text(encoding="utf-8")
        self.assertIn("--sujeto mio=RUTA --escalera", texto)
        self.assertIn("El alcance es resolucion Python", texto)
        self.assertIn("node_modules", texto)

    def test_4_sin_capturas_no_hay_informe(self):
        """Un fichero ausente es NO_MEDIDO, nunca un informe a medias."""
        with tempfile.TemporaryDirectory() as tmp:
            salida = subprocess.run(
                [sys.executable, "-B", str(RAIZ / "tools" / "fase_py.py"),
                 "--informe", str(Path(tmp) / "INFORME_FASE_PY.md")],
                capture_output=True, text=True, cwd=tmp)
            self.assertEqual(salida.returncode, 2, salida.stderr)
            self.assertIn("NO_MEDIDO", salida.stderr)
            self.assertFalse((Path(tmp) / "INFORME_FASE_PY.md").exists())


class PrecioDelOrden(unittest.TestCase):
    """`H-P6-15`: lo unico falsable del lector ciego es su factura, no su cobertura.

    Su conjunto contiene al de las anotaciones por construccion —toda arista de tipo es un
    import, y la union de las tres fases lo incluye—, asi que publicar su cobertura como
    merito seria vender un teorema. Lo que se mide es el orden: cuantos modulos del nucleo
    pide para el mismo objetivo de nueve decimos. Este banco protege las dos cosas que un
    instrumento puede olvidar sin fallar: que el residuo se cuenta en MASA y que el objetivo
    es el mismo en los dos lectores.
    """

    def test_1_la_cohorte_publicada_confirma_el_precio(self):
        filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]
        veredicto = f._h_p6_15(filas)
        self.assertTrue(veredicto.startswith("H-P6-15 CONFIRMADA"), veredicto)
        self.assertIn("C1 CONFIRMADA", veredicto)
        self.assertIn("C2 CONFIRMADA", veredicto)
        # el peor caso de la cohorte se nombra: 7 modulos frente a 1 en `fastapi`
        self.assertIn("`fastapi`", veredicto)

    def test_2_el_ciego_no_es_un_cuarto_peldano(self):
        """En los siete sujetos medidos ordenar sin separar la fase cuesta modulos."""
        filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]
        for m in filas:
            _, _, k3, k_ciego, _, _ = f._ciego(m)
            self.assertIsNotNone(k3, m["sujeto"])
            self.assertGreater(k_ciego, k3, m["sujeto"])

    def test_3_el_residuo_se_cuenta_en_masa(self):
        """Un destino pesado fuera del grafo que ejecuta no puede leerse como `1`."""
        fila = {"sujeto": "s", "fich_prod": 10, "t_prod": 0.1, "cobertura": 1.0,
                "fallos_parse": [],
                "espina": {"type": {"a": 20, "z": 60}, "import": {"a": 100},
                           "deferred": {}}}
        self.assertEqual(f._ciego(fila)[4], 60)

    def test_4_escritura_imposible_no_se_calla(self):
        """Un sujeto sin masa de tipo medible sale `NO_MEDIDO`, no con cero modulos."""
        flaco = {"sujeto": "x", "fich_prod": 0, "t_prod": None, "cobertura": 1.0,
                 "fallos_parse": [], "espina": {"type": {}, "import": {}, "deferred": {}}}
        self.assertEqual(len(f._ciego(flaco)), 1)
        self.assertIn("—", f.tabla_ciego([flaco]))

    def test_5_tabla_y_veredicto_no_discrepan(self):
        """La tabla publica el factor; el veredicto nombra el peor. Es el mismo calculo."""
        filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]
        tabla = f.tabla_ciego(filas)
        for m in filas:
            _, _, k3, k_ciego, _, _ = f._ciego(m)
            self.assertIn(f"| `{m['sujeto']}` |", tabla)
            self.assertIn(f"| {k3} | {k_ciego} |", tabla, m["sujeto"])
        self.assertEqual(len(tabla.splitlines()), len(filas) + 2)

    def test_6_la_tabla_publicada_se_recalcula_celda_a_celda(self):
        """La pagina no es una copia: cada celda sale de `medicion_espina.json`."""
        filas = json.loads((RAIZ / "medicion_espina.json").read_text(
            encoding="utf-8"))["filas"]
        publicadas = TablaPublicada._tabla(
            "| tree | `Σ` | rung 3 (`k₃`) | blind reader (`k_∪`) | factor | residue (`Σ_R`)"
            " | core |")
        self.assertEqual([p[0] for p in publicadas], [m["sujeto"] for m in filas])
        for celda, m in zip(publicadas, filas):
            _, sigma, k3, k_ciego, sigma_r, nucleo = f._ciego(m)
            self.assertEqual(int(celda[1]), sigma, m["sujeto"])
            self.assertEqual((int(celda[2]), int(celda[3])), (k3, k_ciego), m["sujeto"])
            self.assertEqual((int(celda[5]), int(celda[6])), (sigma_r, nucleo), m["sujeto"])
            # el factor se publica con dos decimales: la tolerancia es media unidad de la
            # ultima cifra, no mas, para que una celda cambiada no pase
            self.assertAlmostEqual(TablaPublicada._num(celda[4].replace("×", "")),
                                   k_ciego / k3, delta=6e-3, msg=m["sujeto"])

    def test_7_el_cta_publicado_es_el_que_el_paquete_declara(self):
        """El comando que capta y el manifiesto no pueden divergir: uno se ejecuta."""
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        manifiesto = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
        nombre = manifiesto.split('name = "', 1)[1].split('"', 1)[0]
        verbo = next(l.split("=", 1)[0].strip() for l in manifiesto.splitlines()
                     if ":main" in l)
        self.assertEqual((nombre, verbo), ("fase-py", "fase-py"))
        self.assertIn(f"uvx --from git+https://github.com/alexisromtz-lab/alexisromtz-lab"
                      f" {verbo} --sujeto mio=RUTA --escalera --ciego", pagina)
        # los dos verbos que el CTA vende se publican juntos o el comando no es ejecutable
        for flag in ("--escalera", "--ciego"):
            self.assertIn(flag, pagina)


class Paquete(unittest.TestCase):
    """El CTA se ejecuta sin clonar: `uvx --from git+… fase-py --self-test`.

    Un comando de captacion que no arranca cuesta mas que no tenerlo. Lo que se protege es
    lo que rompe en silencio: que el manifiesto deje de declarar el punto de entrada, que el
    modulo se mueva fuera de la raiz que el paquete declara, o que aparezca una dependencia
    externa en un instrumento que se vende como de cero instalacion.
    """

    def setUp(self):
        texto = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
        self.claves = {}
        for linea in texto.splitlines():
            linea = linea.strip()
            if not linea or linea.startswith(("[", "#")):
                continue
            clave, _, valor = linea.partition("=")
            self.claves[clave.strip()] = valor.strip()

    def _valor(self, clave):
        """Una sola linea por clave: el manifiesto es de tres campos y no admite ambiguedad."""
        self.assertIn(clave, self.claves, f"falta `{clave}` en pyproject.toml")
        return self.claves[clave]

    def test_1_sin_dependencias_externas(self):
        self.assertEqual(self._valor("dependencies"), "[]")
        # El suelo lo sostiene una medida, no una corazonada: el informe sale byte a byte
        # igual en 3.9.6 y en 3.14.8. Un suelo que excluya un interprete que funciona
        # encarece la instalacion sin comprar nada.
        minimo = int(self._valor("requires-python").strip('"').lstrip(">=").split(".")[0])
        self.assertEqual(minimo, 3)
        self.assertLessEqual(minimo, sys.version_info[0])

    def test_2_el_punto_de_entrada_apunta_a_lo_que_existe(self):
        destino = self._valor("fase-py").strip('"')
        modulo, _, atributo = destino.partition(":")
        self.assertEqual(modulo, "fase_py")
        self.assertTrue(callable(getattr(f, atributo)))
        self.assertEqual(self._valor("py-modules"), '["fase_py"]')

    def test_3_el_modulo_vive_donde_el_paquete_lo_busca(self):
        """`package-dir` dice `tools/`: si el instrumento se mueve, `uvx` instala un vacio."""
        self.assertEqual(self._valor("package-dir"), '{"" = "tools"}')
        self.assertTrue((RAIZ / "tools" / "fase_py.py").is_file())

    def test_4_el_modo_de_uso_que_se_vende_existe(self):
        """`--escalera` y `--ciego` son los dos verbos del CTA: sin ellos no hay comando."""
        salida = subprocess.run(
            [sys.executable, "-B", str(HERRAMIENTA), "--help"],
            capture_output=True, text=True)
        self.assertEqual(salida.returncode, 0, salida.stderr)
        for verbo in ("--escalera", "--ciego", "--sujeto", "--informe"):
            self.assertIn(verbo, salida.stdout)


class RaizDelUniverso(unittest.TestCase):
    """La RUTA que se pasa es el arbol, no el paquete de dentro.

    Un `__init__.py` en la raiz ES la raiz, asi que no se indexa como modulo de si misma y
    sus importaciones no entran en el universo. El silencio ahi encoge el denominador de
    todas las cuotas de la pagina a la vez, asi que el instrumento avisa por `stderr` —la
    salida publicada no cambia— y este banco lo ata al aviso y a la pagina.
    """

    def _arbol(self, td):
        paquete = Path(td) / "paquete"
        paquete.mkdir()
        (paquete / "__init__.py").write_text("import os\nfrom .util import x\n",
                                             encoding="utf-8")
        (paquete / "util.py").write_text("x = 1\n", encoding="utf-8")
        return paquete

    def test_1_el_aviso_nombra_la_salida(self):
        with tempfile.TemporaryDirectory() as td:
            paquete = self._arbol(td)
            self.assertIn("Pasa el directorio que la CONTIENE", f._aviso_raiz_paquete(paquete))
            self.assertIsNone(f._aviso_raiz_paquete(paquete.parent))

    def test_2_el_aviso_es_la_medida_y_no_un_adorno(self):
        """Lo que el aviso describe, medido: el `__init__` de la raiz no entra en el universo."""
        with tempfile.TemporaryDirectory() as td:
            paquete = self._arbol(td)
            dentro, _ = f._indice(paquete)
            fuera, _ = f._indice(paquete.parent)
            self.assertEqual(sorted(dentro), ["util"])
            self.assertIn("paquete", fuera)
            self.assertIn("paquete.util", fuera)

    def test_3_el_cli_avisa_por_stderr(self):
        with tempfile.TemporaryDirectory() as td:
            paquete = self._arbol(td)
            salida = subprocess.run(
                [sys.executable, "-B", str(HERRAMIENTA), "--sujeto", f"mio={paquete}"],
                capture_output=True, text=True)
            self.assertEqual(salida.returncode, 0, salida.stderr)
            self.assertIn("Pasa el directorio que la CONTIENE", salida.stderr)
            self.assertNotIn("Pasa el directorio que la CONTIENE", salida.stdout)

    def test_4_la_pagina_declara_la_convencion(self):
        pagina = (RAIZ / "BARRIDO.md").read_text(encoding="utf-8")
        self.assertIn("point it at the directory that contains the package", pagina)
        self.assertIn("warns on stderr", pagina)


if __name__ == "__main__":
    unittest.main()
