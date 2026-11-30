#!/usr/bin/env bash
# Acuna el archivo de fase-ast en Zenodo desde un commit SELLADO.
#
# Estado: el camino `PUBLICAR=1` NUNCA se ha ejecutado. Este script se valida con `bash -n`
# y con su modo por omision, que es simulacion: imprime el plan y sale 0 sin tocar la red.
# Un script de publicacion que se estrena contra el registro real no es un instrumento, es
# un acto publico sin verificacion previa (RC 11).
#
# Uso:
#   bash files/acunar_zenodo_fase_ast.sh              # simulacion, cero red
#   PUBLICAR=1 bash files/acunar_zenodo_fase_ast.sh   # deposita y PUBLICA (A0.11: lo decide el dueno)
#
# Requiere en el entorno para PUBLICAR=1: ZENODO_TOKEN. Nunca se imprime: solo longitud y prefijo.

set -euo pipefail

# Pin a la etiqueta, no a un sha suelto: la etiqueta es inmutable y dice que version se deposita.
# `de4f92b` describia un arbol anterior al recibo de precio; el deposito y la ficha publica
# habrian tenido dos sujetos distintos.
COMMIT="${COMMIT:-v0.3.1}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NOMBRE="fase-ast-${COMMIT}"
DESTINO="${DESTINO:-/tmp/dist-fase-ast}"
PUBLICAR="${PUBLICAR:-0}"

if ! git -C "$REPO" rev-parse --verify --quiet "${COMMIT}^{commit}" >/dev/null; then
  echo "NO_MEDIDO: el commit ${COMMIT} no existe en ${REPO}" >&2
  exit 2
fi

SALIDA="$(git -C "$REPO" rev-parse "${COMMIT}^{commit}")"
EPOCA="$(git -C "$REPO" log -1 --format=%ct "$SALIDA")"

mkdir -p "$DESTINO"
ARCHIVO="${DESTINO}/${NOMBRE}.tar.gz"
# `git archive` es determinista por construccion; SOURCE_DATE_EPOCH fija la marca de tiempo
# del gzip. Sin el, dos corridas del mismo commit dan dos SHA256 y el recibo no se replica.
git -C "$REPO" archive --format=tar --prefix="${NOMBRE}/" "$SALIDA" |
  SOURCE_DATE_EPOCH="$EPOCA" gzip -n -9 >"$ARCHIVO"

SUMA="$(shasum -a 256 "$ARCHIVO" | cut -d' ' -f1)"
TAMANO="$(wc -c <"$ARCHIVO" | tr -d ' ')"

echo "commit      ${SALIDA}"
echo "epoca       ${EPOCA}"
echo "archivo     ${ARCHIVO}"
echo "bytes       ${TAMANO}"
echo "sha256      ${SUMA}"

if [ "$PUBLICAR" != "1" ]; then
  echo "SIMULACION: no se ha tocado la red. Para depositar y publicar: PUBLICAR=1."
  exit 0
fi

if [ -z "${ZENODO_TOKEN:-}" ]; then
  echo "NO_MEDIDO: PUBLICAR=1 exige ZENODO_TOKEN en el entorno." >&2
  exit 3
fi
echo "token       longitud=${#ZENODO_TOKEN} prefijo=${ZENODO_TOKEN:0:4}"

# Deposito nuevo con los ficheros ya construidos. El id que devuelve la API es lo unico que
# autoriza a hablar de «archivado»: sin id, el acto no ocurrio.
RESPUESTA="$(curl -sS -X POST "https://zenodo.org/api/deposit/depositions" \
  -H "Authorization: Bearer ${ZENODO_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{}')"
ID="$(printf '%s' "$RESPUESTA" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("id",""))')"
if [ -z "$ID" ]; then
  echo "NO_MEDIDO: el deposito no devolvio id. Respuesta sin token impreso arriba." >&2
  exit 4
fi

curl -sS -X PUT "https://zenodo.org/api/deposit/depositions/${ID}/files" \
  -H "Authorization: Bearer ${ZENODO_TOKEN}" \
  -F "name=${NOMBRE}.tar.gz" \
  -F "file=@${ARCHIVO}" >/dev/null

curl -sS -X POST "https://zenodo.org/api/deposit/depositions/${ID}/actions/publish" \
  -H "Authorization: Bearer ${ZENODO_TOKEN}" >/dev/null

echo "publicado   deposito ${ID} · sha256 ${SUMA}"
