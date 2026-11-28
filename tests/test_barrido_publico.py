#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-TEST-BARRIDO-PUBLICO-20261128
"""Banco del barrido publico (`tools/barrido_publico.py`).

El barrido clona y corre `uvx`: la red no cabe en un test determinista. Por eso el
banco NO mide la red, mide el JUICIO — `fila()` sobre capturas sinteticas, una por
falsador, y la tabla que sale de ellas.

Falsadores (cada uno rompe una sola cosa y nombra su nota):

  · un sujeto que se movio desde la fecha declarada -> SUJETO_MOVIDO, no silencio
  · un instrumento que no devuelve JSON            -> SIN_JSON con poblacion nula
  · un rc que no se propaga a la fila              -> la fila lo publica tal cual
  · una poblacion que se cuenta en vez de leerse   -> se lee, no se adivina
  · un digest largo que rompe la tabla             -> se corta, no se omite
"""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))

import barrido_publico as b  # noqa: E402

SUJETO = {"repo": "acme/arbol", "lenguaje": "python",
          "commit": "0123456789abcdef0123456789abcdef01234567"}

CEROS = {
    "archivos": 91,
    "hallazgos": [{"archivo": "a.py", "linea": 3}, {"archivo": "b.py", "linea": 9}],
    "ilegibles": [],
    "podados": 4,
}

SCAN = {
    "n_modulos": 1437,
    "n_aristas": 3119,
    "aristas_no_resueltas": 398,
    "cobertura_resolucion": 0.8868,
    "veredicto": "RIESGO_ESTRUCTURAL_ALTO",
    "digest_sujeto": "sha256:bc95ce4ee160c66c03c015661e2e3ba4b59b02211ff584a92a5dc67cfaec98c7",
    "hallazgos": [{"archivo": "x.ts", "categoria": "ciclo"}],
}


class LaFilaPublica(unittest.TestCase):

    def test_1_un_sujeto_en_su_commit_no_se_marca_movido(self):
        f = b.fila(SUJETO, "ceros-implicitos", SUJETO["commit"], 1, CEROS)
        self.assertFalse(f["movido"])
        self.assertEqual(f["poblacion"], 91)
        self.assertEqual(f["hallazgos"], 2)
        self.assertEqual(f["version"], b.INSTRUMENTOS["ceros-implicitos"]["version"])

    def test_2_un_sujeto_que_se_movio_lo_dice_no_lo_calla(self):
        f = b.fila(SUJETO, "ceros-implicitos", "fedcba9876543210fedcba9876543210fedcba98", 1, CEROS)
        self.assertTrue(f["movido"])
        self.assertEqual(f["commit_declarado"], SUJETO["commit"])
        self.assertIn("SUJETO_MOVIDO", b.tabla([f]))

    def test_3_sin_json_la_fila_es_no_medido_ni_cero(self):
        f = b.fila(SUJETO, "platino-scan", SUJETO["commit"], 2, None)
        self.assertEqual(f["nota"], "SIN_JSON")
        self.assertIsNone(f["poblacion"])
        self.assertIsNone(f["hallazgos"])

    def test_4_el_rc_de_la_corrida_no_se_reinterpreta(self):
        for rc in (0, 1, 2, 127):
            self.assertEqual(b.fila(SUJETO, "ceros-implicitos", SUJETO["commit"], rc, CEROS)["rc"], rc)

    def test_5_la_poblacion_del_grafo_se_lee_del_instrumento(self):
        f = b.fila(SUJETO, "platino-scan", SUJETO["commit"], 1, SCAN)
        self.assertEqual(f["poblacion"], 1437)
        self.assertEqual(f["ilegibles"], 398)
        self.assertTrue(f["digest"].startswith("sha256:bc95ce4e"))
        self.assertIn("cobertura 0.8868", f["nota"])


class LaTabla(unittest.TestCase):

    def test_6_el_digest_largo_se_corta_y_el_corto_se_publica_entero(self):
        largo = b.fila(SUJETO, "platino-scan", SUJETO["commit"], 1, SCAN)
        corto = b.fila(SUJETO, "ceros-implicitos", SUJETO["commit"], 1, CEROS)
        texto = b.tabla([largo, corto])
        self.assertIn("sha256:bc95ce4ee160c6…", texto)
        self.assertIn("| — |", texto)

    def test_7_el_resumen_cuenta_lo_medido_y_no_lo_declarado(self):
        filas = [b.fila(SUJETO, "ceros-implicitos", SUJETO["commit"], 1, CEROS),
                 b.fila(SUJETO, "platino-scan", "", 127, None)]
        linea = b.resumen(filas)
        self.assertIn("2 filas", linea)
        self.assertIn("1 medidas", linea)
        self.assertIn("1 sin JSON", linea)

    def test_8_el_barrido_clava_la_version_de_cada_instrumento(self):
        for nombre, spec in b.INSTRUMENTOS.items():
            self.assertRegex(spec["version"], r"^\d+\.\d+\.\d+$", nombre)
            self.assertTrue(spec["paquete"])

    def test_9_ningun_sujeto_declarado_queda_sin_instrumento(self):
        cubiertos = {s["repo"] for nombre in b.INSTRUMENTOS for s in b.sujetos_para(nombre)}
        self.assertEqual(cubiertos, {s["repo"] for s in b.SUJETOS})


class LaTasaNormaliza(unittest.TestCase):
    """El conteo crudo no compara sujetos de tamano distinto; la tasa si."""

    def test_10_la_tasa_es_por_mil_unidades_de_poblacion(self):
        self.assertAlmostEqual(b.tasa_de(19, 1437), 13.2219, places=3)
        self.assertAlmostEqual(b.tasa_de(6, 427), 14.0515, places=3)

    def test_11_poblacion_ausente_o_cero_no_es_una_tasa_de_cero(self):
        self.assertIsNone(b.tasa_de(5, None))
        self.assertIsNone(b.tasa_de(5, 0))
        self.assertIsNone(b.tasa_de(None, 100))

    def test_12_cero_hallazgos_sobre_poblacion_medida_es_tasa_cero_de_verdad(self):
        self.assertEqual(b.tasa_de(0, 1233), 0.0)

    def test_13_la_tasa_invierte_el_orden_que_sugiere_el_conteo(self):
        # rich 18/212 vs textual 10/987: el conteo dice 1.8x, la tasa dice 8.4x.
        self.assertLess(b.tasa_de(10, 987), b.tasa_de(1, 60))
        self.assertGreater(b.tasa_de(18, 212), b.tasa_de(10, 987) * 8)

    def test_14_la_tabla_publica_la_tasa_y_no_un_guion_por_cero(self):
        fila = b.fila(SUJETO, "platino-scan", SUJETO["commit"], 1, SCAN)
        self.assertAlmostEqual(fila["tasa"], 0.6959, places=3)
        self.assertIn("| 0.7 |", b.tabla([fila]))
        fila["tasa"] = None
        self.assertIn("| — |", b.tabla([fila]))

    def test_15_la_nota_del_scan_publica_la_categoria_del_veredicto(self):
        fila = b.fila(SUJETO, "platino-scan", SUJETO["commit"], 1, SCAN)
        self.assertIn("ciclo 1", fila["nota"])
        self.assertIn("RIESGO_ESTRUCTURAL_ALTO", fila["nota"])

    def test_16_el_espejo_encendido_se_publica_con_su_modo(self):
        payload = dict(SCAN, espejo_ts=True, resolucion_modulos="nodenext")
        self.assertEqual(b._espejo(payload), "on (nodenext)")

    def test_17_el_espejo_apagado_con_modo_leido_es_un_hecho_del_sujeto(self):
        payload = dict(SCAN, espejo_ts=False, resolucion_modulos="bundler")
        self.assertEqual(b._espejo(payload), "off (bundler)")

    def test_18_sin_modo_leido_el_espejo_es_no_medido_y_no_un_false(self):
        # `espejo_ts: false` sin `moduleResolution` no dice «no hizo falta»:
        # dice que el lector no miro. Un NO_MEDIDO no se publica como cero.
        payload = dict(SCAN, espejo_ts=False, resolucion_modulos=None)
        self.assertEqual(b._espejo(payload), "NO_MEDIDO")
        self.assertIn("espejo NO_MEDIDO", b.fila(SUJETO, "platino-scan",
                                                 SUJETO["commit"], 1, payload)["nota"])


if __name__ == "__main__":
    unittest.main()
