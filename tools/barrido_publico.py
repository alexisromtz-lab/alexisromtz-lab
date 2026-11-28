#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-BARRIDO-PUBLICO-20261128
"""Barrido publico: los instrumentos del indice, medidos sobre codigo ajeno.

Un instrumento que solo se ha medido sobre el arbol que lo escribio no ha probado
nada hacia afuera. Este lector corre los ejecutables que ya sirve `pypi.org` —cada
uno clavado en su version— sobre sujetos publicos de terceros, y publica lo que
devuelven junto al commit que midieron:

    (sujeto, commit, instrumento, rc, poblacion, hallazgos, tasa/1k, digest)

No vota y no bloquea: escribe una tabla. La fila vale por su par (commit, digest),
que es lo unico que un tercero puede re-medir sin creernos. Un sujeto que se movio
desde la fecha declarada NO se calla: se publica con su `SUJETO_MOVIDO` y el commit
que de verdad se leyo, porque una medicion fechada que envejece en silencio es una
portada atrasada con otra forma.

Uso:
    python3 -B tools/barrido_publico.py                 # tabla Markdown por stdout
    python3 -B tools/barrido_publico.py --json          # filas crudas
    python3 -B tools/barrido_publico.py --solo trpc     # un sujeto (subcadena)
    python3 -B tools/barrido_publico.py --conservar DIR # no purga los clones

Limitaciones declaradas:
  · Mide lo que el instrumento dice, no la verdad del sujeto: un rc 0 es «no
    encontro», no «no hay».
  · Los clones son `--depth 1`, asi que reproduce el commit declarado solo
    mientras el sujeto no se mueva; cuando se mueve, la fila lo dice.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# --------------------------------------------------------------- lo declarado

# Cada instrumento: el paquete del indice que lo sirve, la version clavada y los
# lenguajes del sujeto a los que se aplica. Clavar la version es el punto: un
# `uvx --from platino-scan` sin `==` mide la ultima que haya, y entonces la fila
# no se puede re-medir.
INSTRUMENTOS = {
    "ceros-implicitos": {
        "paquete": "frontera-runner",
        "version": "0.2.8",
        "lenguajes": ("python",),
        "comando": ["ceros-implicitos"],
    },
    "platino-scan": {
        "paquete": "platino-scan",
        "version": "1.5.8",
        "lenguajes": ("typescript",),
        "comando": ["platino-scan"],
    },
}

# Sujetos publicos de terceros. `commit` es el que se midio el 2026-11-28; no es
# una promesa de que siga ahi, es la fecha de la fila.
SUJETOS = (
    {"repo": "textualize/rich", "lenguaje": "python",
     "commit": "3a109ccdffe5b2d0e30684a304fbd388e99ce57b"},
    {"repo": "Textualize/textual", "lenguaje": "python",
     "commit": "5e5b7ef58b8c5572c13a3ff9027d756623661495"},
    {"repo": "encode/httpx", "lenguaje": "python",
     "commit": "e347fb5e93b91f7cf63a575f595f33db8d90fe20"},
    {"repo": "pallets/click", "lenguaje": "python",
     "commit": "08b803cf32ceb2ae6a772c62d5da42757a897d44"},
    {"repo": "tiangolo/fastapi", "lenguaje": "python",
     "commit": "05e6df7e906c3decba377c37548019973f40bf15"},
    {"repo": "trpc/trpc", "lenguaje": "typescript",
     "commit": "07180f3a07094649340d864db9f5cb4a22dfbe7b"},
    {"repo": "honojs/hono", "lenguaje": "typescript",
     "commit": "717dc17cb80bff270ddc557614fe3c3e1b916a1f"},
    {"repo": "withastro/astro", "lenguaje": "typescript",
     "commit": "d5af08b89ffd1dd0bafe6eb08be8cb7d821a021b"},
    {"repo": "TanStack/query", "lenguaje": "typescript",
     "commit": "e7916a9e2eb695531fe3aa7bc9983e3bc734889a"},
)

# ------------------------------------------------------------------- juicio


def tasa_de(hallazgos: int | None, poblacion: int | None) -> float | None:
    """Hallazgos por cada 1000 unidades de poblacion.

    Se normaliza porque el conteo crudo no compara sujetos de tamano distinto:
    en esta cohorte `textualize/rich` tiene 18 hallazgos sobre 212 archivos y
    `Textualize/textual` 10 sobre 987 —el conteo dice que rich es peor por 1,8x
    y la tasa dice que es peor por 8,4x—. Con poblacion ausente o cero la tasa
    es `None` (NO_MEDIDO), nunca 0.0: un cero de calculo no es un cero del sujeto.
    """
    if hallazgos is None or not poblacion:
        return None
    return hallazgos * 1000.0 / poblacion


def _resumen_ceros(payload: dict) -> dict:
    """`ceros-implicitos --json`: poblacion = archivos .py leidos."""
    return {
        "poblacion": payload.get("archivos"),
        "hallazgos": len(payload.get("hallazgos") or []),
        "ilegibles": len(payload.get("ilegibles") or []),
        "digest": None,
        "nota": "podados {0}".format(payload.get("podados", 0)),
    }


def _resumen_scan(payload: dict) -> dict:
    """`platino-scan --json`: poblacion = modulos del grafo, y su cobertura."""
    categorias = _categorias(payload.get("hallazgos"))
    return {
        "poblacion": payload.get("n_modulos"),
        "hallazgos": len(payload.get("hallazgos") or []),
        "ilegibles": payload.get("aristas_no_resueltas"),
        "digest": payload.get("digest_sujeto"),
        "nota": "aristas {0} · cobertura {1} · espejo {2} · {3} · {4}".format(
            payload.get("n_aristas"),
            payload.get("cobertura_resolucion"),
            _espejo(payload),
            categorias or "sin categoria",
            payload.get("veredicto"),
        ),
    }


def _espejo(payload: dict) -> str:
    """Si el resolutor tenia encendido el espejo `.js` -> `.ts`.

    Se publica porque explica la cobertura y porque `false` no distingue dos
    estados muy distintos: «el sujeto no escribe especificadores `.js`» de «el
    `moduleResolution` vive en un `tsconfig` base que el lector no sigue». El
    primero es una propiedad del sujeto; el segundo, un `NO_MEDIDO` disfrazado de
    dato. Medido el 2026-11-28: `withastro/astro` escribe el 79,8 % de sus
    imports relativos con `.js` y la fila dice `espejo no`.
    """
    if payload.get("espejo_ts"):
        return "on ({0})".format(payload.get("resolucion_modulos") or "?")
    if payload.get("resolucion_modulos"):
        return "off ({0})".format(payload["resolucion_modulos"])
    return "NO_MEDIDO"


def _categorias(hallazgos: list | None) -> str:
    """El veredicto de `platino-scan` es categorico, no de severidad: dice la
    naturaleza del hallazgo (`ciclo`/`capas` => RIESGO ESTRUCTURAL ALTO) y no su
    magnitud. Publicar el conteo por categoria deja ver de que habla el veredicto
    sin inferirlo de su nombre."""
    cuenta: dict[str, int] = {}
    for h in hallazgos or []:
        clave = str((h or {}).get("categoria") or "?")
        cuenta[clave] = cuenta.get(clave, 0) + 1
    return ", ".join("{0} {1}".format(k, v) for k, v in sorted(cuenta.items()))


ADAPTADORES = {"ceros-implicitos": _resumen_ceros, "platino-scan": _resumen_scan}


def fila(sujeto: dict, instrumento: str, sha_leido: str, rc: int,
         payload: dict | None) -> dict:
    """Una fila de la tabla. `payload is None` = no hubo JSON que leer."""
    fila = {
        "sujeto": sujeto["repo"],
        "commit_declarado": sujeto["commit"],
        "commit_leido": sha_leido,
        "movido": bool(sha_leido) and sha_leido[:7] != sujeto["commit"][:7],
        "instrumento": instrumento,
        "version": INSTRUMENTOS[instrumento]["version"],
        "rc": rc,
        "poblacion": None,
        "hallazgos": None,
        "tasa": None,
        "ilegibles": None,
        "digest": None,
        "nota": "",
    }
    if payload is None:
        fila["nota"] = "SIN_JSON"
        return fila
    fila.update(ADAPTADORES[instrumento](payload))
    fila["tasa"] = tasa_de(fila["hallazgos"], fila["poblacion"])
    return fila


def sujetos_para(instrumento: str) -> list[dict]:
    lenguaje = INSTRUMENTOS[instrumento]["lenguajes"]
    return [s for s in SUJETOS if s["lenguaje"] in lenguaje]


def tabla(filas: list[dict]) -> str:
    """Markdown. El commit se publica corto: es un nombre, no una firma."""
    lineas = [
        "| sujeto | commit | instrumento | rc | poblacion | hallazgos | tasa/1k | digest | nota |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for f in filas:
        commit = f["commit_leido"][:7] if f["commit_leido"] else "NO_MEDIDO"
        if f["movido"]:
            commit = "{0} (SUJETO_MOVIDO, se declaro {1})".format(
                commit, f["commit_declarado"][:7])
        digest = (f["digest"] or "—")
        if len(digest) > 21:
            digest = digest[:21] + "…"
        tasa = "—" if f["tasa"] is None else "{0:.1f}".format(f["tasa"])
        lineas.append("| {sujeto} | {commit} | {instrumento} {version} | {rc} | "
                      "{poblacion} | {hallazgos} | {tasa} | {digest} | {nota} |".format(
                          sujeto=f["sujeto"], commit=commit,
                          instrumento=f["instrumento"], version=f["version"],
                          rc=f["rc"], poblacion=f["poblacion"],
                          hallazgos=f["hallazgos"], tasa=tasa, digest=digest,
                          nota=f["nota"]))
    return "\n".join(lineas)


def resumen(filas: list[dict]) -> str:
    """Una linea que cabe en un pie de tabla."""
    medidos = [f for f in filas if f["hallazgos"] is not None]
    rojos = [f for f in medidos if f["hallazgos"]]
    return ("{0} filas · {1} medidas · {2} con hallazgos · {3} sin JSON".format(
        len(filas), len(medidos), len(rojos), len(filas) - len(medidos)))


# ------------------------------------------------------------------ ejecucion


def _entorno() -> dict:
    """Entorno minimo: `uvx` necesita HOME para su cache y poco mas."""
    return {"HOME": os.environ.get("HOME", ""),
            "PATH": os.environ.get("PATH", "/usr/bin:/bin:/usr/sbin:/sbin")}


def _uvx() -> str:
    return shutil.which("uvx") or str(Path.home() / ".local/bin/uvx")


def _correr(cmd: list[str], cwd: Path) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=str(cwd), env=_entorno(),
                       capture_output=True, text=True)
    return p.returncode, p.stdout


def _json_de(salida: str) -> dict | None:
    """El JSON del instrumento, o None si no lo hay.

    `uvx` escribe «Installed …» por stderr, pero un instrumento que avisa por
    stdout antes del objeto no se descarta: se busca el primer objeto y se intenta.
    """
    texto = salida.strip()
    if not texto:
        return None
    try:
        return json.loads(texto)
    except ValueError:
        m = re.search(r"\{.*\}", texto, re.S)
        if not m:
            return None
        try:
            return json.loads(m.group(0))
        except ValueError:
            return None


def _clonar(repo: str, destino: Path) -> str:
    """Clon superficial y devuelve el commit leido ('' si no se pudo clonar)."""
    rc, _ = _correr(["git", "clone", "--depth", "1", "-q",
                     "https://github.com/{0}.git".format(repo), str(destino)],
                    destino.parent)
    if rc != 0:
        return ""
    rc, salida = _correr(["git", "rev-parse", "HEAD"], destino)
    return salida.strip() if rc == 0 else ""


def barrer(conservar: Path | None, filtro: str | None) -> list[dict]:
    filas: list[dict] = []
    base = conservar or Path(tempfile.mkdtemp(prefix="barrido-"))
    base.mkdir(parents=True, exist_ok=True)
    try:
        for instrumento, spec in INSTRUMENTOS.items():
            for sujeto in sujetos_para(instrumento):
                if filtro and filtro not in sujeto["repo"]:
                    continue
                nombre = sujeto["repo"].replace("/", "_")
                destino = base / nombre
                if destino.exists():
                    shutil.rmtree(destino)
                sha = _clonar(sujeto["repo"], destino)
                if not sha:
                    filas.append(fila(sujeto, instrumento, "", 127, None))
                    continue
                cmd = ([_uvx(), "--from",
                        "{0}=={1}".format(spec["paquete"], spec["version"])]
                       + spec["comando"] + [str(destino), "--json"])
                rc, salida = _correr(cmd, base)
                filas.append(fila(sujeto, instrumento, sha, rc,
                                  _json_de(salida)))
    finally:
        if conservar is None:
            shutil.rmtree(base, ignore_errors=True)
    return filas


# ---------------------------------------------------------------------- CLI


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Corre los instrumentos del indice sobre sujetos publicos.")
    p.add_argument("--json", action="store_true", help="filas crudas, no tabla")
    p.add_argument("--solo", default=None, help="subcadena del sujeto")
    p.add_argument("--conservar", type=Path, default=None,
                   help="deja los clones en esta carpeta en vez de purgarlos")
    args = p.parse_args(argv)

    filas = barrer(args.conservar, args.solo)
    if args.json:
        print(json.dumps(filas, indent=2, ensure_ascii=False))
        return 0
    print(tabla(filas))
    print()
    print(resumen(filas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
