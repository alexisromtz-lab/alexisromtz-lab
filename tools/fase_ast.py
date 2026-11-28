#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HUELLA-FASE-AST-20261128
# HUELLA-FASE-AST-MODOS-20261128
"""Fase AST: la particion por fase de compilacion, medida con el compilador.

Un grafo de dependencias TypeScript tiene dos poblaciones de aristas que el ojo y
el `grep` confunden y que el emisor separa sin ambiguedad: las que sobreviven al
emitir (`E_val`, dependencias de ejecucion) y las que el emisor borra (`E_type`,
`import type` / `export type`). Un lector que no las separa publica un grafo de
ejecucion inflado y, con el, ciclos que no existen en tiempo de ejecucion. Este
lector mide las dos con la unica autoridad que decide la elision: el propio
compilador de TypeScript, via su API de sintaxis (`ts.createSourceFile`).

Universo declarado (U), sin el cual la cifra no significa nada:

  · ficheros `.ts/.tsx/.mts/.cts`, excluidos `.d.ts` y `node_modules`;
  · arista = `import`, `export ... from` o `import()` dinamico cuyo especificador
    empieza por `.` (los desnudos —`react`— no son aristas del grafo interno);
  · `E_type` = lo que el emisor borra: sentencia `import type`/`export type`, o
    TODOS los especificadores `type` inline. Un `import { type A, b }` es `mixto`
    y cuenta como VALOR, porque su sentencia sobrevive al emitir.

`mixto` se publica en columna propia y no entra en la particion: es una nota
sobre cuanto del grafo esta a caballo, no una tercera clase. Medido el
28-Nov-2026, la clase «todo inline» aporta 11 aristas de 11 274 (0,1 %), asi que
la particion binaria es la taxonomia honesta.

Uso:
    python3 -B tools/fase_ast.py                  # los 6 sujetos pinneados
    python3 -B tools/fase_ast.py --json           # filas crudas
    python3 -B tools/fase_ast.py --sujeto x=/ruta # mide un arbol local
    python3 -B tools/fase_ast.py --self-test      # banco de los falsadores
    python3 -B tools/fase_ast.py --conservar DIR  # no purga los clones

Limitaciones declaradas:
  · Mide aristas de SINTESIS. No resuelve el especificador a fichero: dos
    `import` del mismo modulo en un fichero son dos aristas, no una. Por eso su
    `estaticos` NO es comparable con el `aristas` de `platino-scan`, que cuenta
    pares resueltos. Se comparan las proporciones, nunca los totales.
  · La version del compilador se publica y se exige: una tabla medida con otra
    version no es la misma medicion (`--permitir-otra-version` lo fuerza y la
    fila lo declara).
  · `espejo_ts` reproduce la regla de `platino-scan` (espejo ON solo con
    `Node16`/`NodeNext`), no la capacidad real del compilador.
  · La columna `modo (raiz)` lee el primer `tsconfig.json` de la raiz, igual que
    `platino-scan`. La ultima columna publica la distribucion de TODO el arbol:
    un monorepo cuya raiz no declara modo no es un monorepo sin modo, y esa
    diferencia es la que convierte un `NO_MEDIDO` en un cero disfrazado.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSION_MEDIDA = "5.9.3"

# Los cuatro primeros son el corpus con el que se midio la banda [0,20, 0,40].
# Los dos ultimos entran despues, como falsador fuera de muestra de esa banda, y la
# disparan: f=0,1791 (vue) y f=0,0513 (nest). Se quedan en la lista porque el
# instrumento debe reproducir la refutacion, no solo el resultado que gusto.
SUJETOS = [
    {"etiqueta": "hono", "repo": "honojs/hono", "sha": "717dc17cb80bff270ddc557614fe3c3e1b916a1f"},
    {"etiqueta": "trpc", "repo": "trpc/trpc", "sha": "07180f3a07094649340d864db9f5cb4a22dfbe7b"},
    {"etiqueta": "astro", "repo": "withastro/astro", "sha": "d5af08b89ffd1dd0bafe6eb08be8cb7d821a021b"},
    {"etiqueta": "query", "repo": "TanStack/query", "sha": "e7916a9e2eb695531fe3aa7bc9983e3bc734889a"},
    {"etiqueta": "vue", "repo": "vuejs/core", "sha": "f03b8ef784ff258dd84f5107d91534d437bbf378"},
    {"etiqueta": "nest", "repo": "nestjs/nest", "sha": "50e2c19281fdcd2667d2667dfc4b907b376b851b"},
]

MODO_ESPEJO = {"Node16", "NodeNext"}

_JS = r"""
const ts = require(process.env.TS_MODULE);
const fs = require('fs'), path = require('path');
const root = process.argv[2];

const ficheros = [];
(function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    if (e.name === '.git' || e.name === 'node_modules') continue;
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p);
    else if (/\.(ts|tsx|mts|cts)$/.test(e.name)) ficheros.push([p, /\.d\.ts$/.test(e.name)]);
  }
})(root);

const C = { import: {}, export_from: {}, dynamic: {}, import_equals: {} };
const bump = (k, c) => { C[k][c] = (C[k][c] || 0) + 1; };
const clase = (isTypeOnly, names) => {
  if (isTypeOnly) return 'whole_type';
  if (names && names.length && names.every(x => x.isTypeOnly)) return 'all_inline_type';
  if (names && names.some(x => x.isTypeOnly)) return 'mixed';
  return 'value';
};
let dts = 0, escaneados = 0, estaticos = 0, estaticosJs = 0;

for (const [f, esDts] of ficheros) {
  if (esDts) { dts++; continue; }
  escaneados++;
  const sf = ts.createSourceFile(f, fs.readFileSync(f, 'utf8'), ts.ScriptTarget.Latest, true,
    /\.tsx$/.test(f) ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
  (function v(n) {
    if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier)) {
      const s = n.moduleSpecifier.text;
      if (s.startsWith('.')) {
        estaticos++; if (/\.js$/.test(s)) estaticosJs++;
        const c = n.importClause;
        const names = c && c.namedBindings && ts.isNamedImports(c.namedBindings) ? c.namedBindings.elements : null;
        bump('import', clase(c && c.isTypeOnly, names));
      }
    } else if (ts.isExportDeclaration(n) && n.moduleSpecifier && ts.isStringLiteral(n.moduleSpecifier)) {
      const s = n.moduleSpecifier.text;
      if (s.startsWith('.')) {
        estaticos++; if (/\.js$/.test(s)) estaticosJs++;
        const names = n.exportClause && ts.isNamedExports(n.exportClause)
          ? n.exportClause.elements.map(e => ({ isTypeOnly: e.isTypeOnly })) : null;
        bump('export_from', clase(!!n.isTypeOnly, names));
      }
    } else if (ts.isCallExpression(n) && n.expression.kind === ts.SyntaxKind.ImportKeyword) {
      const a = n.arguments[0];
      if (a && (ts.isStringLiteral(a) || ts.isNoSubstitutionTemplateLiteral(a)) && a.text.startsWith('.')) {
        bump('dynamic', 'value');
      }
    } else if (ts.isImportEqualsDeclaration(n) && ts.isExternalModuleReference(n.moduleReference)) {
      const ex = n.moduleReference.expression;
      if (ex && ts.isStringLiteral(ex) && ex.text.startsWith('.')) {
        bump('import_equals', n.isTypeOnly ? 'whole_type' : 'value');
      }
    }
    ts.forEachChild(n, v);
  })(sf);
}

const suma = o => Object.values(o).reduce((a, b) => a + b, 0);
const TIPO = new Set(['whole_type', 'all_inline_type']);
let val = 0, tipo = 0, mixto = 0;
for (const k of Object.keys(C)) {
  for (const [c, n] of Object.entries(C[k])) {
    if (TIPO.has(c)) tipo += n;
    else { val += n; if (c === 'mixed') mixto += n; }
  }
}
const total = val + tipo;

function host(r) {
  return {
    useCaseSensitiveFileNames: true,
    readDirectory: ts.sys.readDirectory,
    fileExists: ts.sys.fileExists,
    readFile: ts.sys.readFile,
    getCurrentDirectory: () => r,
    onUnRecoverableConfigFileDiagnostic: () => {},
  };
}

function modoDe(p, r) {
  try {
    const parsed = ts.getParsedCommandLineOfConfigFile(p, {}, host(r));
    if (parsed && parsed.options && typeof parsed.options.moduleResolution === 'number') {
      return ts.ModuleResolutionKind[parsed.options.moduleResolution] || 'NO_DECLARADO';
    }
  } catch (e) { return 'ILEGIBLE'; }
  return 'NO_DECLARADO';
}

function config(r) {
  const p = ts.findConfigFile(r, ts.sys.fileExists, 'tsconfig.json');
  if (!p) return { tsconfig: null, declarado: null, extends: null, modo: null };
  let crudo = {};
  try { crudo = ts.readConfigFile(p, ts.sys.readFile).config || {}; } catch (e) { crudo = {}; }
  const co = crudo.compilerOptions || {};
  const m = modoDe(p, r);
  return {
    tsconfig: path.relative(r, p),
    declarado: co.moduleResolution === undefined ? null : co.moduleResolution,
    extends: crudo.extends === undefined ? null : crudo.extends,
    modo: (m === 'NO_DECLARADO' || m === 'ILEGIBLE') ? null : m,
  };
}

// Un monorepo no se lee por su raiz: se publica la distribucion para que el
// lector vea si la raiz representa al arbol o solo a una carpeta.
function modosArbol(r) {
  const rutas = [];
  (function w(d) {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      if (e.name === '.git' || e.name === 'node_modules') continue;
      const p = path.join(d, e.name);
      if (e.isDirectory()) w(p); else if (e.name === 'tsconfig.json') rutas.push(p);
    }
  })(r);
  const cuenta = {};
  for (const p of rutas.slice(0, 400)) {
    const m = modoDe(p, r);
    cuenta[m] = (cuenta[m] || 0) + 1;
  }
  return { total: rutas.length, cuenta: cuenta };
}

process.stdout.write(JSON.stringify({
  ficheros: escaneados,
  dts_excluidos: dts,
  estaticos: estaticos,
  estaticos_js: estaticosJs,
  val: val,
  tipo: tipo,
  total: total,
  f: total ? tipo / total : null,
  mixto: mixto,
  mixto_pct: total ? mixto / total : null,
  js_pct: estaticos ? estaticosJs / estaticos : null,
  detalle: C,
  config: config(root),
  arbol: modosArbol(root),
}));
"""


def _ts_module(explicito: str | None, cwd: Path) -> tuple[str | None, str]:
    """Localiza el paquete `typescript`. Un modulo ausente es NO_MEDIDO, no cero."""
    if explicito:
        p = Path(explicito).expanduser()
        if (p / "package.json").exists() or p.name == "typescript":
            return str(p), "declarado"
        return None, f"declarado y no existe: {p}"
    node = shutil.which("node")
    if not node:
        return None, "node no esta en PATH"
    try:
        out = subprocess.run(
            [node, "-e", "process.stdout.write(require.resolve('typescript'))"],
            cwd=str(cwd), capture_output=True, text=True, timeout=60,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip(), "require.resolve"
    except Exception:
        pass
    npm = shutil.which("npm")
    if npm:
        try:
            root = subprocess.run([npm, "root", "-g"], capture_output=True, text=True, timeout=60).stdout.strip()
            cand = Path(root) / "typescript" / "package.json"
            if cand.exists():
                return str(cand.parent), "npm root -g"
        except Exception:
            pass
    return None, f"typescript no resoluble (npm i -g typescript@{VERSION_MEDIDA})"


def _version(ts_modulo: str) -> str | None:
    node = shutil.which("node")
    if not node:
        return None
    expr = f"process.stdout.write(require({ts_modulo!r} + '/package.json').version)"
    try:
        out = subprocess.run([node, "-e", expr], capture_output=True, text=True, timeout=60)
    except Exception:
        return None
    return out.stdout.strip() or None if out.returncode == 0 else None


def _correr(cmd: list[str], cwd: Path) -> tuple[int, str]:
    out = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=900)
    return out.returncode, (out.stdout + out.stderr).strip()


def _clonar(repo: str, sha: str, destino: Path) -> tuple[str | None, str]:
    """Clona el commit exacto. Devuelve (sha corto leido, nota).

    `--depth 1` con el SHA completo: reproduce el commit aunque el sujeto se haya
    movido, que es la unica forma de que la fila siga valiendo.
    """
    if (destino / ".git").exists():
        rc, salida = _correr(["git", "-C", str(destino), "rev-parse", "HEAD"], destino.parent)
        if rc == 0 and salida.strip() == sha:
            return salida.strip()[:7], "cache"
        shutil.rmtree(destino, ignore_errors=True)
    destino.mkdir(parents=True, exist_ok=True)
    _correr(["git", "init", "-q", str(destino)], destino.parent)
    _correr(["git", "-C", str(destino), "remote", "add", "origin", f"https://github.com/{repo}.git"], destino.parent)
    rc, salida = _correr(["git", "-C", str(destino), "fetch", "-q", "--depth", "1", "origin", sha], destino.parent)
    if rc != 0:
        return None, f"fetch fallo: {salida.splitlines()[-1] if salida else rc}"
    rc, salida = _correr(["git", "-C", str(destino), "checkout", "-q", "FETCH_HEAD"], destino.parent)
    if rc != 0:
        return None, "checkout fallo"
    return sha[:7], "clonado"


def _medir(raiz: Path, ts_modulo: str) -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
        fh.write(_JS)
        ruta = fh.name
    try:
        out = subprocess.run(
            [shutil.which("node") or "node", ruta, str(raiz)],
            capture_output=True, text=True, timeout=900,
            env={**__import__("os").environ, "TS_MODULE": ts_modulo},
        )
        if out.returncode != 0:
            raise RuntimeError((out.stderr or out.stdout).strip()[-400:] or out.returncode)
        return json.loads(out.stdout)
    finally:
        Path(ruta).unlink(missing_ok=True)


def fila(etiqueta: str, medicion: dict, sha_leido: str, nota: str) -> dict:
    cfg = medicion.get("config") or {}
    modo = cfg.get("modo")
    if modo is None:
        espejo = "NO_MEDIDO"
    else:
        espejo = "ON" if modo in MODO_ESPEJO else f"OFF ({modo})"
    return {
        "sujeto": etiqueta,
        "commit": sha_leido,
        "nota": nota,
        "ficheros": medicion["ficheros"],
        "estaticos": medicion["estaticos"],
        "estaticos_js": medicion["estaticos_js"],
        "val": medicion["val"],
        "tipo": medicion["tipo"],
        "total": medicion["total"],
        "f": medicion["f"],
        "mixto_pct": medicion["mixto_pct"],
        "js_pct": medicion["js_pct"],
        "tsconfig": cfg.get("tsconfig"),
        "declarado": cfg.get("declarado"),
        "extends": cfg.get("extends"),
        "modo": modo,
        "espejo": espejo,
        "modos_arbol": _modos(medicion.get("arbol") or {}),
    }


def _modos(arbol: dict) -> str:
    total = arbol.get("total") or 0
    if not total:
        return "SIN_TSCONFIG"
    cuenta = arbol.get("cuenta") or {}
    partes = ", ".join(
        f"{k}×{v}" for k, v in sorted(cuenta.items(), key=lambda kv: (-kv[1], kv[0]))
    )
    return f"{total} · {partes}"


def tabla(filas: list[dict]) -> str:
    cab = (
        "| sujeto | commit | ficheros | estaticos | E_val | E_type | f | mixto | .js | modo (raiz) | espejo_ts | tsconfig en el arbol |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    )
    cuerpo = "".join(
        f"| `{r['sujeto']}` | `{r['commit']}` | {r['ficheros']} | {r['estaticos']} | {r['val']} | {r['tipo']} | "
        f"**{r['f']:.4f}** | {_pct(r['mixto_pct'])} | {_pct(r['js_pct'])} | "
        f"{r['modo'] or 'NO_MEDIDO'} | {r['espejo']} | {r['modos_arbol']} |\n"
        for r in filas
    )
    return cab + cuerpo + _cohorte(filas)


def _pct(x: float | None) -> str:
    return "NO_MEDIDO" if x is None else f"{x * 100:.1f} %"


def _cohorte(filas: list[dict]) -> str:
    val = sum(r["val"] for r in filas)
    tipo = sum(r["tipo"] for r in filas)
    total = val + tipo
    if not total:
        return ""
    fs = [r["f"] for r in filas if r["f"] is not None]
    return (
        f"| **cohorte** | {len(filas)} sujetos | | {sum(r['estaticos'] for r in filas)} | {val} | {tipo} | "
        f"**{tipo / total:.4f}** | | | | | banda {min(fs):.4f}-{max(fs):.4f} · sobreconteo {total / val - 1:.1%} |\n"
    )


def self_test(explicito: str | None = None) -> int:
    """Falsadores del clasificador: un fichero por defecto, y el extends heredado."""
    ts_modulo, motivo = _ts_module(explicito, Path.cwd())
    if not ts_modulo:
        print(f"NO_MEDIDO: {motivo}", file=sys.stderr)
        return 3
    esperado = {
        "import": {"value": 2, "mixed": 1, "all_inline_type": 1, "whole_type": 1},
        "export_from": {"value": 1, "mixed": 1, "whole_type": 1},
        "dynamic": {"value": 1},
        "import_equals": {},
    }
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "a.ts").write_text(
            "import type { A } from './a';\n"
            "import { type B } from './b';\n"
            "import { type C, d } from './c';\n"
            "import './e';\n"
            "import { E } from './e';\n"
            "import type { X } from 'react';\n"
            "export const z = 1;\n",
            encoding="utf-8",
        )
        (raiz / "b.ts").write_text(
            "export type { F } from './f';\n"
            "export * from './g';\n"
            "export { type G, h } from './h';\n",
            encoding="utf-8",
        )
        (raiz / "c.ts").write_text("export const m = () => import('./k');\n", encoding="utf-8")
        (raiz / "d.d.ts").write_text("import type { A } from './a';\n", encoding="utf-8")
        (raiz / "tsconfig.json").write_text('{"extends": "./base.json"}\n', encoding="utf-8")
        (raiz / "base.json").write_text(
            '{"compilerOptions": {"moduleResolution": "nodenext"}}\n', encoding="utf-8"
        )
        m = _medir(raiz, ts_modulo)
    fallos = []
    if m["detalle"] != esperado:
        fallos.append(f"clasificacion: {json.dumps(m['detalle'], sort_keys=True)} != {json.dumps(esperado, sort_keys=True)}")
    if (m["dts_excluidos"], m["ficheros"]) != (1, 3):
        fallos.append(f"universo: dts={m['dts_excluidos']} ficheros={m['ficheros']} (esperado 1/3)")
    if (m["val"], m["tipo"], m["total"]) != (6, 3, 9):
        fallos.append(f"particion: val={m['val']} tipo={m['tipo']} total={m['total']} (esperado 6/3/9)")
    if m["estaticos"] != 8:
        fallos.append(f"estaticos={m['estaticos']} (esperado 8: el dinamico no es estatico)")
    if m["mixto"] != 2:
        fallos.append(f"mixto={m['mixto']} (esperado 2)")
    cfg = m["config"]
    if cfg["modo"] != "NodeNext":
        fallos.append(f"extends no resuelto: modo={cfg['modo']} (esperado NodeNext)")
    if cfg["declarado"] is not None:
        fallos.append(f"declarado deberia ser null y es {cfg['declarado']}")
    if cfg["extends"] != "./base.json":
        fallos.append(f"extends mal leido: {cfg['extends']}")
    if fila("x", m, "0000000", "banco")["espejo"] != "ON":
        fallos.append("la fila no propaga el espejo ON")
    arbol = m.get("arbol") or {}
    if arbol.get("total") != 1 or (arbol.get("cuenta") or {}).get("NodeNext") != 1:
        fallos.append(f"arbol mal contado: {arbol}")
    if fallos:
        for f in fallos:
            print(f"FALLA {f}", file=sys.stderr)
        return 1
    print("BANCO OK: clasificacion 8/8 · universo 1 dts · estaticos 8 · particion 6/3/9 · mixto 2 · extends NodeNext · arbol 1 (RC 0)")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Particion por fase de compilacion de un grafo TypeScript.")
    p.add_argument("--json", action="store_true", help="filas crudas")
    p.add_argument("--sujeto", action="append", default=[], metavar="ETIQUETA=RUTA",
                   help="mide un arbol local (repetible); sustituye a los pinneados")
    p.add_argument("--cache", metavar="DIR", help="directorio de clones (por defecto temporal)")
    p.add_argument("--conservar", metavar="DIR", help="no purga los clones")
    p.add_argument("--ts-modulo", metavar="RUTA", help="paquete typescript a usar")
    p.add_argument("--permitir-otra-version", action="store_true",
                   help="mide con una version distinta de la pinneada (la fila lo declara)")
    p.add_argument("--self-test", action="store_true", help="banco de los falsadores")
    args = p.parse_args(argv)

    if args.self_test:
        return self_test(args.ts_modulo)

    ts_modulo, motivo = _ts_module(args.ts_modulo, Path.cwd())
    if not ts_modulo:
        print(f"NO_MEDIDO: {motivo}", file=sys.stderr)
        return 3
    version = _version(ts_modulo)
    if version != VERSION_MEDIDA and not args.permitir_otra_version:
        print(
            f"VERSION NO COMPARABLE: typescript {version} != {VERSION_MEDIDA} pinneada. "
            f"Use --permitir-otra-version si la medicion es otra medicion.",
            file=sys.stderr,
        )
        return 4

    objetivo: list[tuple[str, Path, str, str]] = []
    temporal = None
    if args.sujeto:
        for s in args.sujeto:
            if "=" not in s:
                print(f"argumento invalido: {s} (ETIQUETA=RUTA)", file=sys.stderr)
                return 2
            etiqueta, ruta = s.split("=", 1)
            raiz = Path(ruta).expanduser()
            if not raiz.is_dir():
                print(f"no es un directorio: {raiz}", file=sys.stderr)
                return 2
            objetivo.append((etiqueta, raiz, "local", "local"))
    else:
        base = Path(args.cache) if args.cache else Path(tempfile.mkdtemp(prefix="fase-ast-"))
        temporal = base
        base.mkdir(parents=True, exist_ok=True)
        for s in SUJETOS:
            destino = base / s["etiqueta"]
            sha, nota = _clonar(s["repo"], s["sha"], destino)
            if sha is None:
                print(f"{s['etiqueta']}: NO_MEDIDO ({nota})", file=sys.stderr)
                return 5
            objetivo.append((s["etiqueta"], destino, sha, nota))

    filas = []
    try:
        for etiqueta, raiz, sha, nota in objetivo:
            filas.append(fila(etiqueta, _medir(raiz, ts_modulo), sha, nota))
    finally:
        if temporal is not None and args.conservar is None and args.cache is None:
            shutil.rmtree(temporal, ignore_errors=True)
        elif args.conservar and temporal is not None and str(args.conservar) != str(temporal):
            shutil.copytree(temporal, args.conservar, dirs_exist_ok=True)

    if args.json:
        print(json.dumps({"typescript": version, "filas": filas}, ensure_ascii=False, indent=2))
    else:
        print(f"<!-- typescript {version} · universo: .ts/.tsx/.mts/.cts sin .d.ts · arista = especificador relativo -->")
        print(tabla(filas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
