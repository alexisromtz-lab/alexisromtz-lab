#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-TEST-VERIFICAR-SERVIDO-20261128
"""Banco del lector de la promesa servida (`tools/verificar_servido.py`).

El lector cruza tres superficies —indice, remoto, portada— y la red no cabe en un
test determinista. Por eso el banco NO mide la red: mide el JUICIO. `evaluar()`
recibe las tres superficies ya leidas y devuelve hallazgos; aqui se le entregan
capturas sinteticas, una por falsador, y se comprueba la nota, el codigo y la
precedencia. La verdad viva la mide el workflow `paridad.yml`, que si sale a la red.

Falsadores (cada uno rompe una sola cosa y nombra su nota):

  · declarar mas nuevo que el indice     -> PORTADA_ADELANTE   rc 1
  · declarar mas viejo que el indice     -> PORTADA_ATRAS      rc 3
  · mover la etiqueta de commit          -> ANCLA_DESPLAZADA   rc 1
  · citar una etiqueta inexistente       -> ANCLA_FANTASMA     rc 1
  · servir una version sin etiqueta      -> SIN_ANCLA          rc 1
  · retirar un artefacto o negar su HTTP -> ARTEFACTO_FALTANTE rc 1
  · declarar un paquete sin mapeo        -> PAQUETE_DESCONOCIDO rc 1
  · un hueco junto a un hallazgo         -> NO_MEDIDO          rc 2  (el hueco manda)

Y la politica: `compuerta` solo relaja el pendiente (3 -> 0); nunca el 1 ni el 2.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RUTA_LECTOR = RAIZ / "tools" / "verificar_servido.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("verificar_servido", RUTA_LECTOR)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)  # type: ignore[union-attr]
    return modulo


LECTOR = _cargar()

DECLARADO = [
    ("platino-scan", "1.5.3"),
    ("exact-lattice-quantiles", "0.29.0"),
    ("frontera-runner", "0.2.0"),
]
ANCLAS = [
    ("platino-scan-v1.5.1", "1a66e46d"),
    ("platino-scan-v1.5.3", "b241de81"),
    ("v0.29.0", "2251d4e6"),
    ("v0.2.0", "1276621"),
]


def _completo(prefijo: str) -> str:
    return (prefijo + "0" * 40)[:40]


def _tags_base() -> dict:
    return {etiqueta: _completo(sha) for etiqueta, sha in ANCLAS}


def _indice(version: str, http: int = 200, sdist: bool = True, enlaces: str = "sano") -> dict:
    rueda = {"sha256": "a" * 64, "url": "https://files/x.whl", "yanked": False, "http": http}
    fuente = {"sha256": "b" * 64, "url": "https://files/x.tar.gz", "yanked": False, "http": http}
    fila = {"version": version, "artefactos": {"bdist_wheel": rueda, "sdist": fuente if sdist else None}}
    if enlaces == "sano":
        fila["enlaces"] = {"urls": ["https://github.com/alexisromtz-lab/x"], "home_page": ""}
    elif enlaces == "huerfano":
        fila["enlaces"] = {"urls": [], "home_page": ""}
    # enlaces=None deja la clave fuera: la portada de ese paquete no se midio.
    return fila


def _indice_base() -> dict:
    return {
        "platino-scan": _indice("1.5.3"),
        "exact-lattice-quantiles": _indice("0.29.0"),
        "frontera-runner": _indice("0.2.0"),
    }


def _texto(declarado=None, anclas=None, fecha: str = "2026-11-28") -> str:
    declarado = DECLARADO if declarado is None else declarado
    anclas = ANCLAS if anclas is None else anclas
    pares = ", ".join("`%s %s`" % (n, v) for n, v in declarado)
    ganchos = ", ".join("`%s` \u2192 `%s`" % (t, s) for t, s in anclas)
    return ("Served on %s (UTC): %s, each re-installed from its page.\n\n"
            "Each served version is anchored to a tagged commit \u2014 %s \u2014 so it has a point "
            "to return to.\n" % (fecha, pares, ganchos))


def _juicio(declarado=None, anclas=None, indice=None, tags=None, tags_ilegibles=None) -> dict:
    return LECTOR.evaluar(
        LECTOR.leer_portada(_texto(declarado, anclas)),
        _indice_base() if indice is None else indice,
        _tags_base() if tags is None else tags,
        frozenset() if tags_ilegibles is None else tags_ilegibles,
    )


def _codigos(informe: dict) -> list:
    return [h["codigo"] for h in informe["hallazgos"]]


def _escribir_captura(carpeta, declarado=None, indice=None) -> Path:
    """La forma reducida que `--desde-carpeta` lee, sin red."""
    import json

    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    portada = LECTOR.leer_portada(_texto(declarado))
    (carpeta / "portada.json").write_text(json.dumps(portada), encoding="utf-8")
    datos = _indice_base() if indice is None else indice
    tags = _tags_base()
    for nombre in LECTOR.PAQUETES:
        (carpeta / ("pypi-%s.json" % nombre)).write_text(json.dumps(datos[nombre]), encoding="utf-8")
        (carpeta / ("tags-%s.json" % nombre)).write_text(json.dumps(tags), encoding="utf-8")
    return carpeta


# ------------------------------------------------------------------ verde
def test_paridad_verde():
    informe = _juicio()
    assert informe["veredicto"] == "PARIDAD"
    assert informe["rc"] == 0
    assert informe["fecha_declarada"] == "2026-11-28"
    assert set(informe["servido"]) == {n for n, _ in DECLARADO}
    assert {f["estado"] for f in informe["anclas"]} == {"ANCLA_VIVA"}


# ------------------------------------------------------------------ direccion
def test_falsador_portada_adelante_del_indice():
    """La portada promete lo que nadie puede instalar: es la mentira comprobable."""
    declarado = [("platino-scan", "1.5.3"), ("exact-lattice-quantiles", "0.30.0"),
                 ("frontera-runner", "0.2.0")]
    informe = _juicio(declarado=declarado)
    assert "PORTADA_ADELANTE" in _codigos(informe)
    assert informe["veredicto"] == "PORTADA_ADELANTE"
    assert informe["rc"] == 1


def test_falsador_portada_atras_del_indice():
    """El indice avanzo y la prosa no: pendiente, no mentira."""
    indice = _indice_base()
    indice["exact-lattice-quantiles"] = _indice("0.30.0")
    informe = _juicio(indice=indice)
    assert informe["veredicto"] == "PORTADA_ATRAS"
    assert informe["rc"] == 3


def test_la_misma_cifra_desfasada_no_vota_igual_en_las_dos_direcciones():
    adelante = _juicio(declarado=[("platino-scan", "1.5.9"), ("exact-lattice-quantiles", "0.29.0"),
                                  ("frontera-runner", "0.2.0")])
    atras = _juicio(indice=dict(_indice_base(), **{"platino-scan": _indice("1.5.9")}))
    assert (adelante["rc"], atras["rc"]) == (1, 3)


# ------------------------------------------------------------------ anclas
def test_falsador_ancla_desplazada():
    tags = _tags_base()
    tags["v0.29.0"] = _completo("deadbeef")
    informe = _juicio(tags=tags)
    assert "ANCLA_DESPLAZADA" in _codigos(informe)
    assert informe["rc"] == 1


def test_falsador_ancla_fantasma():
    tags = _tags_base()
    del tags["v0.2.0"]
    informe = _juicio(tags=tags)
    assert "ANCLA_FANTASMA" in _codigos(informe)
    assert informe["rc"] == 1


def test_falsador_version_servida_sin_ancla():
    """La 1.5.3 esta servida y solo se ancla la 1.5.1: no hay a donde volver."""
    anclas = [a for a in ANCLAS if a[0] != "platino-scan-v1.5.3"]
    informe = _juicio(anclas=anclas)
    assert "SIN_ANCLA" in _codigos(informe)
    assert informe["rc"] == 1


def test_la_etiqueta_anotada_apunta_al_commit_no_al_objeto():
    """`ls-remote` publica dos lineas por etiqueta anotada; manda la `^{}`."""
    crudo = (
        "aaaa000000000000000000000000000000000001\trefs/tags/v1.0.0\n"
        "bbbb000000000000000000000000000000000002\trefs/tags/v1.0.0^{}\n"
        "cccc000000000000000000000000000000000003\trefs/tags/v1.1.0\n"
    )
    assert LECTOR._parsear_tags(crudo) == {
        "v1.0.0": "bbbb000000000000000000000000000000000002",
        "v1.1.0": "cccc000000000000000000000000000000000003",
    }


def test_la_etiqueta_se_ata_al_paquete_por_prefijo_o_por_su_version_unica():
    declarado = dict(DECLARADO)
    assert LECTOR.paquete_de_la_etiqueta("platino-scan-v1.5.1", declarado) == "platino-scan"
    assert LECTOR.paquete_de_la_etiqueta("v0.29.0", declarado) == "exact-lattice-quantiles"
    assert LECTOR.paquete_de_la_etiqueta("v0.2.0", declarado) == "frontera-runner"
    assert LECTOR.paquete_de_la_etiqueta("v9.9.9", declarado) is None


# ------------------------------------------------------------------ artefactos
def test_falsador_artefacto_ausente():
    indice = _indice_base()
    indice["frontera-runner"] = _indice("0.2.0", sdist=False)
    informe = _juicio(indice=indice)
    assert "ARTEFACTO_FALTANTE" in _codigos(informe)
    assert informe["rc"] == 1


def test_falsador_artefacto_que_no_responde_200():
    indice = _indice_base()
    indice["platino-scan"] = _indice("1.5.3", http=503)
    informe = _juicio(indice=indice)
    assert "ARTEFACTO_FALTANTE" in _codigos(informe)
    assert informe["rc"] == 1


# ------------------------------------------------------------------ censo
def test_falsador_paquete_sin_mapeo():
    declarado = DECLARADO + [("un-paquete-nuevo", "1.0.0")]
    informe = _juicio(declarado=declarado)
    assert "PAQUETE_DESCONOCIDO" in _codigos(informe)
    assert informe["rc"] == 1


# ------------------------------------------------------------------ precedencia
def test_el_hueco_manda_sobre_el_hallazgo():
    """Sin una superficie leida la diferencia es desconocida, y un desconocido es 2."""
    indice = _indice_base()
    indice["frontera-runner"] = {"error": "URLError: timed out"}
    tags = _tags_base()
    tags["v0.29.0"] = _completo("deadbeef")
    informe = _juicio(indice=indice, tags=tags)
    assert informe["veredicto"] == "NO_MEDIDO"
    assert informe["rc"] == 2
    # Y no inventa un fantasma por el repositorio que no se pudo leer.
    assert [f["estado"] for f in informe["anclas"] if f["paquete"] == "frontera-runner"] == ["NO_MEDIDO"]


def test_el_ancla_movida_manda_sobre_la_portada_atrasada():
    """Un ancla movida es peor que un pendiente: la portada se arregla sola, el ancla no."""
    indice = dict(_indice_base(), **{"platino-scan": _indice("1.5.9")})
    tags = _tags_base()
    tags["platino-scan-v1.5.1"] = _completo("deadbeef")
    informe = _juicio(indice=indice, tags=tags)
    assert "PORTADA_ATRAS" in _codigos(informe) and "ANCLA_DESPLAZADA" in _codigos(informe)
    assert informe["veredicto"] == "ANCLA_DESPLAZADA"
    assert informe["rc"] == 1


# ------------------------------------- la pagina que existe y no lleva a ningun lado
def test_falsador_pagina_huerfana():
    """Sin project_urls ni home_page, quien llega desde el indice no puede volver."""
    indice = dict(_indice_base(), **{"platino-scan": _indice("1.5.3", enlaces="huerfano")})
    informe = _juicio(indice=indice)
    assert informe["veredicto"] == "PAGINA_HUERFANA"
    assert informe["rc"] == 3
    assert [h["paquete"] for h in informe["hallazgos"] if h["codigo"] == "PAGINA_HUERFANA"] \
        == ["platino-scan"]


def test_un_home_page_solo_basta_para_no_ser_huerfana():
    """La condicion es "ningun enlace", no "project_urls vacio": dos campos, un defecto."""
    indice = _indice_base()
    indice["platino-scan"] = _indice("1.5.3")
    indice["platino-scan"]["enlaces"] = {"urls": [], "home_page": "https://alexisromtz-lab.github.io/"}
    assert "PAGINA_HUERFANA" not in _codigos(_juicio(indice=indice))


def test_la_pagina_sin_medir_no_se_lee_como_huerfana():
    """Clave ausente = no medido. Un vacio de la captura no es un defecto del objeto."""
    indice = dict(_indice_base(), **{"platino-scan": _indice("1.5.3", enlaces=None)})
    informe = _juicio(indice=indice)
    assert "PAGINA_HUERFANA" not in _codigos(informe)
    assert informe["veredicto"] == "PARIDAD"


def test_una_pagina_huerfana_manda_sobre_una_portada_atrasada():
    """Dos pendientes: manda el que necesita un release para apagarse, no un renglon."""
    indice = dict(_indice_base(), **{"platino-scan": _indice("1.5.9", enlaces="huerfano")})
    informe = _juicio(indice=indice)
    assert "PORTADA_ATRAS" in _codigos(informe) and "PAGINA_HUERFANA" in _codigos(informe)
    assert informe["veredicto"] == "PAGINA_HUERFANA"


def test_la_pagina_huerfana_no_frena_la_compuerta(tmp_path):
    """Se publica y queda a la vista; la compuerta no la convierte en rojo ni la calla."""
    carpeta = tmp_path / "captura"
    _escribir_captura(carpeta, indice=dict(_indice_base(),
                                           **{"platino-scan": _indice("1.5.3", enlaces="huerfano")}))
    assert LECTOR.main(["--desde-carpeta", str(carpeta)]) == 3
    assert LECTOR.main(["--desde-carpeta", str(carpeta), "--politica", "compuerta"]) == 0
    # Y la superficie sobrevive la captura: si se perdiera, la compuerta mediria menos.
    guardado = LECTOR.desde_carpeta(carpeta, RAIZ / "README.md")[1]
    assert guardado["platino-scan"]["enlaces"] == {"urls": [], "home_page": ""}


def test_ningun_pendiente_manda_sobre_un_rojo():
    """El invariante de la tabla, no de un caso: rc 3 < rc 1 < rc 2 en orden."""
    ordenes = {codigo: nota["orden"] for codigo, nota in LECTOR.NOTAS.items()}
    assert len(set(ordenes.values())) == len(ordenes), "dos notas comparten orden: el max es ambiguo"
    pendientes = [o for c, o in ordenes.items() if LECTOR.NOTAS[c]["rc"] == 3]
    rojos = [o for c, o in ordenes.items() if LECTOR.NOTAS[c]["rc"] == 1]
    huecos = [o for c, o in ordenes.items() if LECTOR.NOTAS[c]["rc"] == 2]
    assert max(pendientes) < min(rojos) < min(huecos)


# ------------------------------------------------- el borde declarado: ODB privado
def test_el_odb_privado_declarado_es_un_paquete_conocido():
    """La declaracion no puede inventar sujetos ni heredar de un typo."""
    assert LECTOR.ODB_PRIVADOS <= set(LECTOR.PAQUETES)


def test_un_odb_privado_ilegible_no_vota_ni_se_omite():
    """No se puede anclar desde fuera, pero se publica con nombre y no enrojece."""
    tags = {k: v for k, v in _tags_base().items() if not k.startswith("platino-scan")}
    informe = _juicio(tags=tags, tags_ilegibles=frozenset({"platino-scan"}))
    assert informe["veredicto"] == "PARIDAD"
    assert informe["rc"] == 0
    assert informe["no_verificable_desde_fuera"] == ["platino-scan"]
    assert [f["estado"] for f in informe["anclas"] if f["paquete"] == "platino-scan"] == \
        ["ANCLA_NO_VERIFICABLE", "ANCLA_NO_VERIFICABLE"]
    # Y el indice, que si es medible, se sigue midiendo.
    assert informe["servido"]["platino-scan"] == "1.5.3"


def test_el_verde_no_afirma_lo_que_no_midio():
    """Un `PARIDAD` con anclas sin medir lleva el conteo dentro, no al lado."""
    completo = _juicio()
    assert "no verificables" not in completo["hallazgos"][-1]["detalle"]

    tags = {k: v for k, v in _tags_base().items() if not k.startswith("platino-scan")}
    parcial = _juicio(tags=tags, tags_ilegibles=frozenset({"platino-scan"}))
    assert "anclas verificadas 2 de 4" in parcial["hallazgos"][-1]["detalle"]
    assert "2 declaradas no verificables" in parcial["hallazgos"][-1]["detalle"]


def test_un_odb_privado_que_se_vuelve_legible_y_discrepa_enrojece():
    """El borde declarado cubre el caso ilegible, no el caso incomodo."""
    tags = _tags_base()
    tags["platino-scan-v1.5.1"] = _completo("deadbeef")
    informe = _juicio(tags=tags, tags_ilegibles=frozenset())
    assert informe["veredicto"] == "ANCLA_DESPLAZADA"
    assert informe["rc"] == 1


def test_el_ancla_se_exige_a_la_afirmacion_no_al_indice():
    """Si la portada y el indice ya no dicen lo mismo, esa diferencia es el hallazgo.

    Pedir ademas un ancla de la version servida convertiria un pendiente (3) en un
    rojo (1) que no lo es, y taparia la nota que si nombra el defecto.
    """
    indice = dict(_indice_base(), **{"platino-scan": _indice("1.5.9")})
    informe = _juicio(indice=indice)
    assert informe["veredicto"] == "PORTADA_ATRAS"
    assert informe["rc"] == 3
    assert "SIN_ANCLA" not in _codigos(informe)


def test_la_politica_compuerta_solo_relaja_el_pendiente(tmp_path):
    """`compuerta` publica el rc medido y solo baja el 3; el 1 y el 2 siguen votando."""
    def captura(declarado=None, indice=None):
        carpeta = tmp_path / ("c%d" % len(list(tmp_path.iterdir())))
        _escribir_captura(carpeta, declarado, indice)
        return str(carpeta)

    atras = captura(indice=dict(_indice_base(), **{"platino-scan": _indice("1.5.9")}))
    adelante = captura(declarado=[("platino-scan", "1.5.9"), ("exact-lattice-quantiles", "0.29.0"),
                                  ("frontera-runner", "0.2.0")])
    hueco = captura(indice={"platino-scan": {"error": "boom"},
                            "exact-lattice-quantiles": _indice("0.29.0"),
                            "frontera-runner": _indice("0.2.0")})

    assert LECTOR.main(["--desde-carpeta", atras]) == 3
    assert LECTOR.main(["--desde-carpeta", atras, "--politica", "compuerta"]) == 0
    assert LECTOR.main(["--desde-carpeta", adelante, "--politica", "compuerta"]) == 1
    assert LECTOR.main(["--desde-carpeta", hueco, "--politica", "compuerta"]) == 2


# ------------------------------------------------------------------ objeto real
def test_la_portada_real_declara_solo_paquetes_que_el_lector_mapea():
    real = LECTOR.leer_portada((RAIZ / "README.md").read_text(encoding="utf-8"))
    assert set(real["declarado"]) <= set(LECTOR.PAQUETES)
    assert len(real["declarado"]) == len(LECTOR.PAQUETES)


def test_la_portada_real_ancla_cada_version_que_declara():
    """Sin red: cada version declarada tiene un ancla cuyo tag dice esa misma version."""
    real = LECTOR.leer_portada((RAIZ / "README.md").read_text(encoding="utf-8"))
    for nombre, version in real["declarado"].items():
        casan = []
        for etiqueta, _ in real["anclas"]:
            if LECTOR.paquete_de_la_etiqueta(etiqueta, real["declarado"]) != nombre:
                continue
            m = LECTOR._RE_SEMVER_FIN.search(etiqueta)
            if m and m.group(1) == version:
                casan.append(etiqueta)
        assert casan, "`%s %s` no tiene ancla en la portada" % (nombre, version)


def test_la_portada_real_no_tiene_anclas_huerfanas():
    """Un par `tag -> sha` que no se ata a ningun paquete es ruido que el lector ignora."""
    real = LECTOR.leer_portada((RAIZ / "README.md").read_text(encoding="utf-8"))
    sueltas = [t for t, _ in real["anclas"]
               if LECTOR.paquete_de_la_etiqueta(t, real["declarado"]) is None]
    assert sueltas == []
