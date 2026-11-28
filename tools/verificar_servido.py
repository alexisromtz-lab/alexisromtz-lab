#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-VERIFICAR-SERVIDO-20261128
"""El lector de la promesa de la portada: indice <-> etiqueta <-> lo declarado.

Este repositorio no tiene motor: su unico objeto es lo que le promete al lector. El
banco de paridad (`tests/test_paridad_perfil.py`) ya comprueba que el README casa
consigo mismo. Lo que NO comprobaba nadie es que case con el mundo: la portada
declara tres versiones y cuatro anclas, y hasta hoy ninguna se comparaba contra el
indice ni contra el remoto. Un numero declarado en prosa sin lector es exactamente
la forma del defecto que este corpus lleva una semana cerrando.

El objeto, entonces, tiene tres superficies y una direccion:

  1. INDICE    — `https://pypi.org/pypi/<paquete>/json`: la version servida y los
                 dos artefactos, con el HTTP 200 de cada uno. Se pregunta porque la
                 pregunta es «se puede instalar hoy», no «lo publique yo».
  2. REMOTO    — `git ls-remote --tags <repo>`: la etiqueta que el README cita
                 existe, y el commit al que apunta empieza por el sha citado. Una
                 etiqueta anotada aparece dos veces (`<obj>` y `<obj>^{}`); manda la
                 linea `^{}`, que es el commit, no el objeto de la etiqueta.
  3. PORTADA   — el parrafo `Served on ...` de `README.md`: que versiones declara,
                 y el parrafo de anclas: `\u0060tag\u0060 -> \u0060sha\u0060`.

La direccion manda, y es la misma ley que ya rige las etiquetas en el corpus:
`indice > declarado` es un *pendiente* (la portada va un release atras; el mundo
avanzo y la prosa no), y `declarado > indice` es una *mentira comprobable* (el
lector instala y no encuentra nada). Un pendiente votado igual que una mentira
produce el rojo que nadie cree; una mentira votada igual que un pendiente produce
el verde que nadie mira. Por eso se separan.

Tabla de verdad unica (nota -> gravedad -> codigo de salida). La salida global es
la nota de mayor `orden`, no la ultima detectada:

    PARIDAD             orden 0  rc 0   las tres superficies dicen lo mismo
    PORTADA_ATRAS       orden 1  rc 3   el indice sirve mas nuevo que lo declarado
    PORTADA_ADELANTE    orden 2  rc 1   la portada declara lo que nadie puede instalar
    SIN_ANCLA           orden 3  rc 1   una version servida sin etiqueta a la que volver
    ANCLA_FANTASMA      orden 4  rc 1   una etiqueta citada que el remoto no tiene
    ANCLA_DESPLAZADA    orden 5  rc 1   la etiqueta existe y apunta a otro commit
    ARTEFACTO_FALTANTE  orden 6  rc 1   sin rueda, sin sdist, o sin HTTP 200
    PAQUETE_DESCONOCIDO orden 7  rc 1   la portada declara un paquete sin mapeo aqui
    NO_MEDIDO           orden 8  rc 2   no se pudo leer una superficie

`NO_MEDIDO` manda sobre todo hallazgo: sin minuendo la diferencia es desconocida, y
un desconocido es 2, nunca 0. Es la misma precedencia que `frontera_runner.recibo`
aplica a su hueco de medicion.

La excepcion declarada, y solo una: un paquete cuyo ODB es privado no es medible
desde infraestructura publica. `git ls-remote` contra el devuelve 128 a cualquiera
sin credencial, y eso no distingue "privado" de "typo" salvo por la declaracion
`ODB_PRIVADOS`, que tiene lector al reves y un falsador en la direccion peligrosa:
si el repositorio se vuelve legible y discrepa, enrojece como cualquier otro. El
estado `ANCLA_NO_VERIFICABLE` no vota (orden 0) y se publica con nombre -- una
superficie no medida se declara, no se omite.

`--politica compuerta` NO oculta nada: publica `rc` medido y `rc_compuerta` en el
mismo objeto, y solo relaja `PORTADA_ATRAS` (3 -> 0) para que un job nocturno no se
ponga rojo por ir un release atras. Nunca relaja 1 ni 2, y un test lo falsa.

Uso:
    python tools/verificar_servido.py                     # lee la red, imprime el veredicto
    python tools/verificar_servido.py --json              # idem, objeto canonico
    python tools/verificar_servido.py --desde-carpeta D   # lee una captura (tests)
    python tools/verificar_servido.py --capturar D        # escribe una captura reducida

Salida: 0 paridad · 1 deriva · 2 no medido · 3 pendiente · 20 invocacion.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PORTADA = RAIZ / "README.md"

# El universo que este lector sabe mapear. NO es un censo copiado: es el contrato
# del lector, y tiene lector al reves (`test_la_portada_no_declara_un_paquete_que_el
# _lector_no_mapee`). Una portada que nombra un cuarto paquete es PAQUETE_DESCONOCIDO
# hasta que esta tabla lo aprenda: la portada no puede inventar sujetos.
PAQUETES = {
    "platino-scan": "https://github.com/alexisromtz-lab/platino-labs.git",
    "exact-lattice-quantiles": "https://github.com/alexisromtz-lab/exact-lattice-quantiles.git",
    "frontera-runner": "https://github.com/alexisromtz-lab/frontera-runner.git",
}

# Un ODB privado no se puede anclar desde infraestructura publica: `ls-remote`
# devuelve 128 a cualquiera sin credencial. Es una PROPIEDAD DECLARADA de la
# superficie, no una inferencia del error -- un 128 tambien lo da un typo. Por eso
# la declaracion solo cubre el caso ilegible: si el repositorio se vuelve legible,
# se mide normal y una discrepancia enrojece. Lector al reves:
# `test_el_odb_privado_declarado_es_un_paquete_conocido`.
ODB_PRIVADOS = {"platino-scan"}

# El orden es la severidad del hueco, y manda sobre el hallazgo. Invariante que lo
# sostiene -- y que `test_ningun_pendiente_manda_sobre_un_rojo` verifica sobre la
# tabla entera: todo rc 3 queda por debajo de todo rc 1, y todo rc 1 por debajo del
# rc 2. Un pendiente que ganara el veredicto taparia el nombre de un defecto real,
# que es el falso verde en la direccion peligrosa.
NOTAS = {
    "PARIDAD": {"orden": 0, "rc": 0},
    "PORTADA_ATRAS": {"orden": 1, "rc": 3},
    "PAGINA_HUERFANA": {"orden": 2, "rc": 3},
    "PORTADA_ADELANTE": {"orden": 3, "rc": 1},
    "SIN_ANCLA": {"orden": 4, "rc": 1},
    "ANCLA_FANTASMA": {"orden": 5, "rc": 1},
    "ANCLA_DESPLAZADA": {"orden": 6, "rc": 1},
    "ARTEFACTO_FALTANTE": {"orden": 7, "rc": 1},
    "PAQUETE_DESCONOCIDO": {"orden": 8, "rc": 1},
    "NO_MEDIDO": {"orden": 9, "rc": 2},
}

_RE_FECHA = re.compile(r"Served on (\d{4}-\d{2}-\d{2})")
_RE_DECLARADO = re.compile(r"`([a-z][a-z0-9-]{1,63}) (\d+\.\d+\.\d+)`")
_RE_ANCLA = re.compile(r"`([A-Za-z0-9][A-Za-z0-9._-]*)`\s*\u2192\s*`([0-9a-f]{7,40})`")
_RE_SEMVER_FIN = re.compile(r"(\d+\.\d+\.\d+)$")


# ---------------------------------------------------------------- superficie 3
def parrafos(texto: str) -> list[str]:
    return [p for p in re.split(r"\n[ \t]*\n", texto) if p.strip()]


def leer_portada(texto: str) -> dict:
    """(fecha, declarado, anclas). La fecha se publica y no vota."""
    fecha = None
    declarado: dict[str, str] = {}
    for parrafo in parrafos(texto):
        if "Served on " not in parrafo:
            continue
        m = _RE_FECHA.search(parrafo)
        if not m:
            raise ValueError("SERVED_SIN_FECHA")
        fecha = m.group(1)
        for nombre, version in _RE_DECLARADO.findall(parrafo):
            declarado[nombre] = version
    if not declarado:
        raise ValueError("SERVED_AUSENTE")
    # Las anclas se buscan en el documento entero: el parrafo que las porta puede
    # partirse, y el patron (backtick-tag, flecha, backtick-hex) no tiene otro
    # portador en prosa. Un par nuevo y ajeno lo caza el test estructural.
    anclas = _RE_ANCLA.findall(texto)
    if not anclas:
        raise ValueError("ANCLAS_AUSENTES")
    return {"fecha_declarada": fecha, "declarado": declarado, "anclas": anclas}


def paquete_de_la_etiqueta(etiqueta: str, declarado: dict[str, str]) -> str | None:
    """`platino-scan-v1.5.1` se ata por prefijo; `v0.29.0` por su version unica."""
    for nombre in PAQUETES:
        if etiqueta.startswith(nombre + "-v"):
            return nombre
    m = _RE_SEMVER_FIN.search(etiqueta)
    if not m:
        return None
    candidatos = [n for n, v in declarado.items() if v == m.group(1)]
    return candidatos[0] if len(candidatos) == 1 else None


# ---------------------------------------------------------------- superficies 1 y 2
def leer_indice(nombre: str) -> dict:
    """Lo que el indice sirve hoy: version, sha256 de cada artefacto, su HTTP y sus enlaces."""
    url = "https://pypi.org/pypi/%s/json" % nombre
    with urllib.request.urlopen(url, timeout=45) as respuesta:
        datos = json.loads(respuesta.read().decode("utf-8"))
    info = datos.get("info") or {}
    # Ausente != vacio. Si el JSON no trae ninguna de las dos claves, la portada de
    # este paquete no se midio; un `None` explicito si es una medicion y dice "no hay".
    # Confundirlos convertiria una captura vieja en una pagina huerfana inventada.
    enlaces = None
    if "project_urls" in info or "home_page" in info:
        urls = [u.strip() for u in (info.get("project_urls") or {}).values()
                if isinstance(u, str) and u.strip()]
        enlaces = {"urls": urls, "home_page": (info.get("home_page") or "").strip()}
    artefactos = {}
    for fila in datos.get("urls", []):
        clase = fila.get("packagetype")
        if clase in ("bdist_wheel", "sdist"):
            artefactos[clase] = {
                "sha256": fila.get("digests", {}).get("sha256"),
                "url": fila.get("url"),
                "yanked": bool(fila.get("yanked")),
            }
    for clase, fila in artefactos.items():
        if fila["url"]:
            peticion = urllib.request.Request(fila["url"], method="HEAD")
            try:
                with urllib.request.urlopen(peticion, timeout=45) as r:
                    fila["http"] = getattr(r, "status", 200)
            except urllib.error.HTTPError as e:
                fila["http"] = e.code
    return {"version": info.get("version") or datos["info"]["version"],
            "artefactos": artefactos, "enlaces": enlaces}


def _parsear_tags(salida: str) -> dict[str, str]:
    """etiqueta -> commit. `^{}` es el commit; sin el, el objeto de la etiqueta."""
    etiquetas: dict[str, str] = {}
    sueltas: dict[str, str] = {}
    for linea in salida.splitlines():
        partes = linea.split("\t")
        if len(partes) != 2:
            continue
        sha, ref = partes
        if not ref.startswith("refs/tags/"):
            continue
        nombre = ref[len("refs/tags/"):]
        if nombre.endswith("^{}"):
            etiquetas[nombre[:-3]] = sha
        else:
            sueltas[nombre] = sha
    for nombre, sha in sueltas.items():
        etiquetas.setdefault(nombre, sha)
    return etiquetas


def leer_tags(repo: str) -> dict[str, str]:
    salida = subprocess.run(
        ["git", "ls-remote", "--tags", repo],
        capture_output=True, text=True, timeout=120, check=True,
    ).stdout
    return _parsear_tags(salida)


# ---------------------------------------------------------------- el juicio
def evaluar(portada: dict, indice: dict, tags: dict,
            tags_ilegibles: frozenset[str] = frozenset()) -> dict:
    """Las tres superficies ya leidas -> hallazgos con su nota. Sin red, sin reloj.

    `tags_ilegibles` nombra los paquetes cuyo mapa de etiquetas no se pudo leer y
    cuya ilegibilidad esta declarada en `ODB_PRIVADOS`. Se publican como
    `ANCLA_NO_VERIFICABLE` y no votan: omitirlos seria apagar el control en silencio,
    y votarlos seria un rojo que no se puede arreglar sin abrir el repositorio.
    """
    hallazgos: list[dict] = []

    def anotar(codigo: str, detalle: str, paquete: str | None = None) -> None:
        hallazgos.append({"codigo": codigo, "detalle": detalle, "paquete": paquete})

    declarado = portada["declarado"]
    for nombre in declarado:
        if nombre not in PAQUETES:
            anotar("PAQUETE_DESCONOCIDO",
                   "la portada declara `%s` y este lector no sabe a que repositorio atarlo"
                   % nombre, nombre)

    servido: dict[str, str] = {}
    for nombre, datos in indice.items():
        if "error" in datos:
            anotar("NO_MEDIDO", "no se midio `%s`: %s" % (nombre, datos["error"]), nombre)
            continue
        servido[nombre] = datos["version"]
        for clase in ("bdist_wheel", "sdist"):
            fila = datos["artefactos"].get(clase)
            if not fila or not fila.get("sha256"):
                anotar("ARTEFACTO_FALTANTE", "`%s %s` no publica %s" % (nombre, datos["version"], clase), nombre)
            elif fila.get("yanked"):
                anotar("ARTEFACTO_FALTANTE", "`%s %s` tiene %s retirado (yanked)" % (nombre, datos["version"], clase), nombre)
            elif fila.get("http") != 200:
                anotar("ARTEFACTO_FALTANTE", "`%s %s` %s responde HTTP %s"
                       % (nombre, datos["version"], clase, fila.get("http")), nombre)
        enlaces = datos.get("enlaces")
        if enlaces is not None and not enlaces["urls"] and not enlaces["home_page"]:
            # El artefacto esta bien y se instala; lo que falta es el camino de vuelta.
            # Quien llega desde el indice no encuentra la fuente, el portafolio ni la
            # oferta: la pagina existe y no lleva a ningun lado. No vota -- un release
            # pendiente no puede frenar una publicacion -- pero se nombra.
            anotar("PAGINA_HUERFANA",
                   "`%s %s` no declara project_urls ni home_page: quien llega desde el "
                   "indice no tiene a donde volver" % (nombre, datos["version"]), nombre)

    for nombre, version in declarado.items():
        if nombre not in servido:
            continue
        if servido[nombre] != version:
            mayor = _clave(servido[nombre]) > _clave(version)
            anotar("PORTADA_ATRAS" if mayor else "PORTADA_ADELANTE",
                   "la portada declara `%s %s`; el indice sirve `%s`%s"
                   % (nombre, version, servido[nombre],
                      " — la portada va un release atras" if mayor
                      else " — nadie puede instalar lo que promete"), nombre)

    anclas_leidas = []
    for etiqueta, sha_citado in portada["anclas"]:
        nombre = paquete_de_la_etiqueta(etiqueta, declarado)
        fila = {"etiqueta": etiqueta, "sha_citado": sha_citado,
                "sha_remoto": tags.get(etiqueta), "paquete": nombre}
        if nombre is not None and "error" in indice.get(nombre, {}):
            # Sin remoto leido no hay fantasma que declarar: seria un falso rojo.
            fila["estado"] = "NO_MEDIDO"
        elif nombre is not None and nombre in tags_ilegibles:
            fila["estado"] = "ANCLA_NO_VERIFICABLE"
        elif nombre is None:
            fila["estado"] = "SIN_PAQUETE"
        elif fila["sha_remoto"] is None:
            fila["estado"] = "ANCLA_FANTASMA"
            anotar("ANCLA_FANTASMA", "`%s` no existe en el remoto de `%s`" % (etiqueta, nombre), nombre)
        elif not fila["sha_remoto"].startswith(sha_citado):
            fila["estado"] = "ANCLA_DESPLAZADA"
            anotar("ANCLA_DESPLAZADA", "`%s` apunta a %s; la portada cita %s"
                   % (etiqueta, fila["sha_remoto"][:8], sha_citado), nombre)
        else:
            fila["estado"] = "ANCLA_VIVA"
        anclas_leidas.append(fila)

    for nombre, version in declarado.items():
        # El ancla es una obligacion de la AFIRMACION: se exige solo cuando la
        # portada y el indice ya dicen lo mismo. Si difieren, esa diferencia es el
        # hallazgo que nombra el defecto, y pedir ademas un ancla de la version
        # servida convertiria un pendiente (3) en un rojo que no lo es.
        if servido.get(nombre) != version:
            continue
        if nombre in tags_ilegibles:
            # La etiqueta no se pudo leer: no hay a que volver que se pueda exigir.
            continue
        vivas = [f for f in anclas_leidas
                 if f["paquete"] == nombre and f["estado"] == "ANCLA_VIVA"
                 and _RE_SEMVER_FIN.search(f["etiqueta"])
                 and _RE_SEMVER_FIN.search(f["etiqueta"]).group(1) == version]
        if not vivas:
            anotar("SIN_ANCLA", "`%s %s` no tiene etiqueta viva a la que volver" % (nombre, version), nombre)

    if not hallazgos:
        # Un verde que no dice cuanto no midio es un verde que se lee como cobertura
        # total. Si alguna ancla quedo declarada sin medir, la frase lo lleva dentro:
        # el rc sigue siendo 0 porque no hay hallazgo, pero la prosa no puede afirmar
        # mas de lo que se midio.
        total = len(anclas_leidas)
        vivas = sum(1 for f in anclas_leidas if f["estado"] == "ANCLA_VIVA")
        no_ver = sum(1 for f in anclas_leidas if f["estado"] == "ANCLA_NO_VERIFICABLE")
        detalle = "indice, etiqueta y portada dicen lo mismo en %d paquetes" % len(servido)
        if no_ver:
            detalle += "; anclas verificadas %d de %d, %d declaradas no verificables desde fuera" % (
                vivas, total, no_ver)
        anotar("PARIDAD", detalle)

    global_ = max(hallazgos, key=lambda h: NOTAS[h["codigo"]]["orden"])
    return {
        "rc": NOTAS[global_["codigo"]]["rc"],
        "veredicto": global_["codigo"],
        "fecha_declarada": portada["fecha_declarada"],
        "declarado": declarado,
        "servido": servido,
        "anclas": anclas_leidas,
        "hallazgos": hallazgos,
        "no_verificable_desde_fuera": sorted(
            {f["paquete"] for f in anclas_leidas if f["estado"] == "ANCLA_NO_VERIFICABLE"}),
    }


def _clave(version: str) -> tuple[int, int, int]:
    return tuple(int(x) for x in version.split("."))  # type: ignore[return-value]


# ---------------------------------------------------------------- captura
def capturar(destino: Path, portada: Path) -> int:
    """Escribe la forma reducida que `--desde-carpeta` lee. Nada mas que lo usado."""
    destino.mkdir(parents=True, exist_ok=True)
    texto = portada.read_text(encoding="utf-8")
    leida = leer_portada(texto)
    for nombre, repo in PAQUETES.items():
        try:
            indice = leer_indice(nombre)
        except Exception as e:  # noqa: BLE001 - la captura publica el fallo, no lo esconde
            indice = {"error": "%s: %s" % (type(e).__name__, e)}
        (destino / ("pypi-%s.json" % nombre)).write_text(
            json.dumps(indice, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
        try:
            tags = leer_tags(repo)
        except Exception as e:  # noqa: BLE001
            tags = {"__error__": "%s: %s" % (type(e).__name__, e)}
        (destino / ("tags-%s.json" % nombre)).write_text(
            json.dumps(tags, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    (destino / "portada.json").write_text(
        json.dumps(leida, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print("CAPTURA ESCRITA: %s (%d paquetes)" % (destino, len(PAQUETES)))
    return 0


def desde_carpeta(carpeta: Path, portada: Path) -> tuple[dict, dict, dict]:
    leida = json.loads((carpeta / "portada.json").read_text(encoding="utf-8")) if (carpeta / "portada.json").exists() \
        else leer_portada(portada.read_text(encoding="utf-8"))
    indice, tags = {}, {}
    for nombre in PAQUETES:
        indice[nombre] = json.loads((carpeta / ("pypi-%s.json" % nombre)).read_text(encoding="utf-8"))
        tags[nombre] = json.loads((carpeta / ("tags-%s.json" % nombre)).read_text(encoding="utf-8"))
    return leida, indice, tags


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="indice <-> etiqueta <-> portada")
    p.add_argument("--portada", type=Path, default=PORTADA)
    p.add_argument("--json", action="store_true")
    p.add_argument("--desde-carpeta", type=Path, default=None)
    p.add_argument("--capturar", type=Path, default=None)
    p.add_argument("--politica", choices=("medida", "compuerta"), default="medida")
    a = p.parse_args(argv)

    if a.capturar:
        return capturar(a.capturar, a.portada)

    try:
        if a.desde_carpeta:
            portada, indice, tags = desde_carpeta(a.desde_carpeta, a.portada)
        else:
            portada = leer_portada(a.portada.read_text(encoding="utf-8"))
            indice, tags = {}, {}
            for nombre, repo in PAQUETES.items():
                try:
                    indice[nombre] = leer_indice(nombre)
                except Exception as e:  # noqa: BLE001
                    indice[nombre] = {"error": "%s: %s" % (type(e).__name__, e)}
                try:
                    tags[nombre] = leer_tags(repo)
                except Exception as e:  # noqa: BLE001
                    tags[nombre] = {"__error__": "%s: %s" % (type(e).__name__, e)}
    except (OSError, ValueError) as e:
        print("NO_MEDIDO: %s" % e)
        return 2

    # Una etiqueta citada se busca por su nombre completo, no por repositorio, asi
    # que los tres mapas se fusionan. Un fallo de `ls-remote` en un ODB privado
    # declarado no se inyecta en el indice: el indice SI es medible, y convertirlo
    # en NO_MEDIDO tiraria una medicion buena para tapar una que no se puede hacer.
    # Cualquier otro fallo si es un hueco y manda.
    mapa_tags: dict[str, str] = {}
    ilegibles: set[str] = set()
    for nombre, datos in tags.items():
        if "__error__" in datos:
            if nombre in ODB_PRIVADOS:
                ilegibles.add(nombre)
            else:
                indice.setdefault(nombre, {}).setdefault("error", datos["__error__"])
            continue
        for etiqueta, sha in datos.items():
            mapa_tags[etiqueta] = sha

    informe = evaluar(portada, indice, mapa_tags, frozenset(ilegibles))
    informe["rc_medido"] = informe["rc"]
    informe["politica"] = a.politica
    rc = informe["rc"]
    if a.politica == "compuerta" and rc == 3:
        rc = 0
        informe["nota_politica"] = "%s no vota en compuerta (publicado, no oculto)" % informe["veredicto"]
    informe["rc_compuerta"] = rc

    if a.json:
        print(json.dumps(informe, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        print("VEREDICTO: %s · rc medido %d · rc compuerta %d"
              % (informe["veredicto"], informe["rc_medido"], informe["rc_compuerta"]))
        print("portada declara (Served on %s): %s" % (
            informe["fecha_declarada"],
            ", ".join("%s %s" % (k, v) for k, v in sorted(informe["declarado"].items()))))
        for nombre, version in sorted(informe["servido"].items()):
            print("  indice %-24s %s" % (nombre, version))
        for fila in informe["anclas"]:
            print("  ancla  %-28s %-16s %s" % (fila["etiqueta"], fila["estado"],
                                               (fila["sha_remoto"] or "AUSENTE")[:8]))
        for h in informe["hallazgos"]:
            print("  · %-20s %s" % (h["codigo"], h["detalle"]))
        if informe["no_verificable_desde_fuera"]:
            print("  ! declarado sin medir: %s (ODB privado: la etiqueta no se lee "
                  "desde fuera; el indice si se midio)"
                  % ", ".join(informe["no_verificable_desde_fuera"]))
    return rc


if __name__ == "__main__":
    sys.exit(main())
