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

COTA INFERIOR Y SU HUECO (`--emitido`). Este lector, por si solo, solo ve el
`import type` EXPLICITO, de modo que su `f` es una COTA INFERIOR: el emisor borra
ademas todo `import {V}` cuyos nombres se usan exclusivamente en posicion de tipo
(`export type T = typeof V`, anotaciones, `implements`) y todo import cuyos nombres
no se mencionan nunca. `--emitido` mide esa frontera con el juez que la decide —el
propio emisor, via `ts.transpileModule` por archivo; la elision es local al archivo
importador, y `--self-test` comprueba que coincide con el emit de un programa
completo.

La descomposicion es sobre universos DISJUNTOS, y esa es la unica forma de que el
numero signifique algo:

  · `E_type` (sintaxis): aristas marcadas `type`. No sobreviven nunca, por
    construccion. Pedirle al emisor que lo confirme es pedirle una tautologia.
  · `E_implicito` (emisor): aristas NO marcadas `type` que desaparecen al emitir
    porque sus nombres solo se usan en posicion de tipo. Esto es lo unico que el
    emisor aporta, y es lo que la sintaxis no puede ver.
  · `E_borrado` = `E_type + E_implicito`, `f_emit` = `E_borrado / E_medible`,
    `g` = `E_implicito / E_medible` = `f_emit - f`.

Contar supervivientes sobre el total mezclaba los dos universos: un archivo que
importa el MISMO especificador como tipo y como valor ve sobrevivir el especificador
una sola vez, se le atribuye a la arista de tipo y `g` salia NEGATIVA (hono -0,0091,
astro -0,0006 el 28-Nov-2026) por aritmetica de conteo, no por fisica. La columna
`excedente` es la auditoria de esa separacion: aristas de salida que ninguna arista
de valor explica. Si algun dia deja de ser 0, `E_type` esta mal clasificando.

  · `sinref` = aristas de VALOR cuyos nombres no aparecen NUNCA fuera de una
    declaracion import/export; es la parte del borrado implicito que es import
    muerto. `E_implicito - sinref` es la elision de tipo implicita propiamente.

Perfil del emit. El de defecto es `verbatimModuleSyntax:false` —el perfil que elide,
que es aquel en el que existen los ciclos fantasma—, `target:ES2020`, `module:ESNext`
y `moduleResolution:Bundler`. Pero el perfil que decide la elision de un proyecto no
es el del instrumento: es el del SUJETO. `emitDecoratorMetadata:true` conserva
imports que solo aparecen en el tipo de un parametro decorado, y juzgar ese fichero
con el perfil de defecto inventaria elision donde el proyecto compila un import vivo
(nest declara ese flag en su tsconfig raiz). Por eso los tres flags que cambian la
elision —`verbatimModuleSyntax`, `emitDecoratorMetadata`, `experimentalDecorators`—
se leen del tsconfig RAIZ del sujeto, se sustituyen en el perfil, y la fila publica
`perfil_sujeto` para que el lector sepa que esa fila no se juzgo con el mismo juez
que las demas.

SEGUNDA CUENTA: EL PERFIL DE LA HOJA (H-P6-4). Suponer que la raiz representa al
arbol es una suposicion, no una medida: `trpc` tiene 51 `tsconfig.json` internos y
`hono` 21. `--emitido` mide ademas el perfil efectivo de la hoja mas cercana a cada
fichero —subiendo por los ancestros hasta el primer `tsconfig.json`, resolviendo su
cadena `extends` y aplicando el hijo sobre el padre— y re-emite SOLO los archivos
cuyos tres flags difieren de los efectivos de la raiz; el resto cuesta comparar tres
booleanos. Publica `sesgo` = `E_implicito(hoja) - E_implicito(raiz)`, `g_archivo`, y
cuantos archivos y hojas discrepan. Un neto de cero no es un cero: `sesgo_abs` acumula
el valor absoluto por archivo, y `distinto_con_implicito` cuenta cuantos discrepantes
tenian algo que un perfil pudiera borrar —sin ese denominador, un bruto de cero no
distingue "el perfil no importa" de "no habia nada que mover". La cuenta de la raiz no
se toca: `g` sigue siendo el numero publicado en la version 0.2.0. Un `extends` a
paquete sin `node_modules` no se inventa: se cuenta en `hojas_extends_no_resuelto`.
`E_medible` excluye las aristas de `import x = require()` y los archivos que las
contienen, porque su forma emitida no es ESM y el extractor no puede juzgarlas; la
columna `no_medibles` publica esa masa para que el lector sepa que proporcion del
grafo quedo fuera del juicio.

Uso:
    python3 -B tools/fase_ast.py                  # los 6 sujetos pinneados
    python3 -B tools/fase_ast.py --json           # filas crudas
    python3 -B tools/fase_ast.py --sujeto x=/ruta # mide un arbol local
    python3 -B tools/fase_ast.py --emitido        # ademas mide la elision del emisor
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

// --- juicio del emisor (`--emitido`): la elision la decide el compilador, no yo ---
const EMITIR = process.env.FASE_AST_EMITIR === '1';
const CO_EMITIR = {
  target: ts.ScriptTarget.ES2020,
  module: ts.ModuleKind.ESNext,
  moduleResolution: ts.ModuleResolutionKind.Bundler,
  jsx: ts.JsxEmit.ReactJSX,
  verbatimModuleSyntax: false,
  isolatedModules: false,
};
let medible = 0, tipoAsintactico = 0, implicito = 0, excedente = 0, sinref = 0;
let noMedibles = 0, archivosNoMedibles = 0, fallosEmit = 0;

const TIPO = new Set(['whole_type', 'all_inline_type']);

// Segunda cuenta del emisor: el perfil de la HOJA de tsconfig mas cercana al fichero.
// No sustituye la cuenta de la raiz, que es la que la version 0.2.0 publico: la
// acompana, para que el lector vea cuanto sesgaba suponer un perfil unico por repo.
const RA = path.resolve(root);
const TRES = ['verbatimModuleSyntax', 'emitDecoratorMetadata', 'experimentalDecorators'];
const cacheHoja = new Map(), cacheDir = new Map();
let implicitoArchivo = 0, archivosPerfilIgual = 0, archivosPerfilDistinto = 0;
let archivosSinHoja = 0, fallosEmitArchivo = 0;
// Neto y bruto no son el mismo numero: dos ficheros que borran de mas y de menos
// suman cero. El bruto es la unica forma de decir "ningun fichero se movio".
let sesgoAbs = 0;
// De los ficheros con perfil propio, cuantos tenian algo que un perfil pudiera borrar
// (bajo la raiz o bajo la hoja). Sin ese denominador, un bruto de cero no distingue
// "el perfil no importa" de "no habia nada que mover".
let distintoConImplicito = 0;
const difierePorFlag = Object.create(null);
for (const k of TRES) difierePorFlag[k] = 0;

// Un unico clasificador para las dos cuentas: la de `f` y la del emisor. Dos
// traversales con reglas parecidas divergen, y la divergencia se publica como si
// fuera un hallazgo.
function claseArista(n) {
  if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier) && n.moduleSpecifier.text.startsWith('.')) {
    const c = n.importClause, nombres = [];
    if (c) {
      if (c.name) nombres.push(c.name.text);
      const nb = c.namedBindings;
      if (nb && ts.isNamespaceImport(nb)) nombres.push(nb.name.text);
      else if (nb && ts.isNamedImports(nb)) for (const e of nb.elements) nombres.push(e.name.text);
    }
    const names = c && c.namedBindings && ts.isNamedImports(c.namedBindings) ? c.namedBindings.elements : null;
    const taxon = clase(c && c.isTypeOnly, names);
    return { spec: n.moduleSpecifier.text, nombres: nombres, clase: 'import', taxon: taxon, tipo: TIPO.has(taxon) };
  }
  if (ts.isExportDeclaration(n) && n.moduleSpecifier && ts.isStringLiteral(n.moduleSpecifier) && n.moduleSpecifier.text.startsWith('.')) {
    const names = n.exportClause && ts.isNamedExports(n.exportClause)
      ? n.exportClause.elements.map(e => ({ isTypeOnly: e.isTypeOnly })) : null;
    const taxon = clase(!!n.isTypeOnly, names);
    return { spec: n.moduleSpecifier.text, nombres: [], clase: 'export_from', taxon: taxon, tipo: TIPO.has(taxon) };
  }
  if (ts.isCallExpression(n) && n.expression.kind === ts.SyntaxKind.ImportKeyword) {
    const a = n.arguments[0];
    if (a && (ts.isStringLiteral(a) || ts.isNoSubstitutionTemplateLiteral(a)) && a.text.startsWith('.'))
      return { spec: a.text, nombres: [], clase: 'dynamic', taxon: 'value', tipo: false };
    return null;
  }
  if (ts.isImportEqualsDeclaration(n) && ts.isExternalModuleReference(n.moduleReference)) {
    const ex = n.moduleReference.expression;
    if (ex && ts.isStringLiteral(ex) && ex.text.startsWith('.')) {
      const taxon = n.isTypeOnly ? 'whole_type' : 'value';
      return { spec: ex.text, nombres: [], clase: 'import_equals', taxon: taxon, tipo: TIPO.has(taxon) };
    }
  }
  return null;
}

// Aristas relativas de un fuente ya parseado, con los nombres que liga cada una.
function aristasLocales(sf) {
  const out = [];
  (function v(n) {
    const a = claseArista(n);
    if (a) out.push(a);
    ts.forEachChild(n, v);
  })(sf);
  return out;
}

// Identificadores mencionados fuera de toda declaracion import/export: un nombre
// ausente de este conjunto no puede ser usado como valor ni como tipo.
function refsFuera(sf) {
  const s = new Set();
  (function v(n, dentro) {
    const d = dentro || ts.isImportDeclaration(n) || ts.isExportDeclaration(n) || ts.isImportEqualsDeclaration(n);
    if (!d && ts.isIdentifier(n)) s.add(n.text);
    ts.forEachChild(n, c => v(c, d));
  })(sf, false);
  return s;
}

// El emisor solo puede juzgar unas aristas: las que la sintaxis NO declara muertas.
// Una arista marcada `type` no sobrevive nunca, por construccion, y pedirle al
// emisor que lo confirme es pedirle que confirme la tautologia. Lo que aporta es
// otra cosa: aristas de valor que desaparecen igual, porque sus nombres solo se
// usan en posicion de tipo. Se cuentan sobre universos distintos y se publican
// por separado; contarlas juntas hacia que un fichero que importa el MISMO
// especificador como tipo y como valor restara una arista borrada y `g` saliera
// negativa por aritmetica, no por fisica.
function medirEmitido(f, texto, sf, aristas) {
  if (aristas.some(a => a.clase === 'import_equals')) { archivosNoMedibles++; noMedibles += aristas.length; return; }
  const refs = refsFuera(sf);
  let tipoAristas = 0, valAristas = 0;
  for (const a of aristas) {
    if (a.tipo) { tipoAristas++; continue; }
    valAristas++;
    if (a.clase === 'import' && a.nombres.length && a.nombres.every(n => !refs.has(n))) sinref++;
  }
  let js;
  try {
    js = ts.transpileModule(texto, { compilerOptions: PERFIL, fileName: f }).outputText;
  } catch (e) { fallosEmit++; return; }
  const salida = aristasLocales(ts.createSourceFile(f + '.js', js, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS))
    .filter(a => a.clase !== 'import_equals').length;
  medible += aristas.length;
  tipoAsintactico += tipoAristas;
  implicito += Math.max(0, valAristas - salida);
  excedente += Math.max(0, salida - valAristas);

  // Solo los ficheros que aportan aristas al universo juzgado entran en el
  // denominador de la segunda cuenta: uno sin aristas no puede mover el borrado, y
  // contarlo diluiria el sesgo hasta volverlo invisible.
  if (!aristas.length) return;
  const h = perfilArchivo(f);
  if (h.igual) {
    archivosPerfilIgual++;
    implicitoArchivo += Math.max(0, valAristas - salida);
    return;
  }
  archivosPerfilDistinto++;
  for (const k of h.difieren) difierePorFlag[k]++;
  const conRaiz = Math.max(0, valAristas - salida);
  try {
    const jsA = ts.transpileModule(texto, { compilerOptions: h.perfil, fileName: f }).outputText;
    const salidaA = aristasLocales(ts.createSourceFile(f + '.js', jsA, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS))
      .filter(a => a.clase !== 'import_equals').length;
    const conHoja = Math.max(0, valAristas - salidaA);
    implicitoArchivo += conHoja;
    sesgoAbs += Math.abs(conHoja - conRaiz);
    if (conRaiz > 0 || conHoja > 0) distintoConImplicito++;
  } catch (e) {
    fallosEmitArchivo++;
    implicitoArchivo += conRaiz;
  }
}


const CONFIG = config(root);
const PERFIL = perfilEmit(CONFIG);

// Perfil efectivo de la raiz, con su cadena `extends` resuelta. Es la referencia
// contra la que se mide el perfil de cada hoja; se publica aparte porque la cuenta
// heredada de la version 0.2.0 juzga con el perfil CRUDO de la raiz.
const RAIZ_TS = (function () {
  const directo = path.join(RA, 'tsconfig.json');
  if (esFichero(directo)) return directo;
  try { return ts.findConfigFile(RA, ts.sys.fileExists, 'tsconfig.json') || null; } catch (e) { return null; }
})();
const RAIZ_FLAGS = RAIZ_TS ? hoja(RAIZ_TS) : { flags: {}, extends: 0, no: 0, ciclo: false };

for (const [f, esDts] of ficheros) {
  if (esDts) { dts++; continue; }
  escaneados++;
  const texto = fs.readFileSync(f, 'utf8');
  const sf = ts.createSourceFile(f, texto, ts.ScriptTarget.Latest, true,
    /\.tsx$/.test(f) ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
  const aristas = aristasLocales(sf);
  for (const a of aristas) {
    if (a.clase === 'import' || a.clase === 'export_from') {
      estaticos++; if (/\.js$/.test(a.spec)) estaticosJs++;
    }
    bump(a.clase, a.taxon);
  }
  if (EMITIR) medirEmitido(f, texto, sf, aristas);
}

const suma = o => Object.values(o).reduce((a, b) => a + b, 0);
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
  if (!p) return { tsconfig: null, declarado: null, extends: null, modo: null, verbatim: null };
  let crudo = {};
  try { crudo = ts.readConfigFile(p, ts.sys.readFile).config || {}; } catch (e) { crudo = {}; }
  const co = crudo.compilerOptions || {};
  const m = modoDe(p, r);
  return {
    tsconfig: path.relative(r, p),
    declarado: co.moduleResolution === undefined ? null : co.moduleResolution,
    extends: crudo.extends === undefined ? null : crudo.extends,
    modo: (m === 'NO_DECLARADO' || m === 'ILEGIBLE') ? null : m,
    verbatim: co.verbatimModuleSyntax === undefined ? null : !!co.verbatimModuleSyntax,
    decoradores: co.emitDecoratorMetadata === true,
    experimental: co.experimentalDecorators === true,
  };
}

// El perfil del emit no es del instrumento, es del SUJETO. `emitDecoratorMetadata`
// hace que el emisor conserve imports que solo aparecen en tipos de parametro de un
// constructor decorado; juzgar esos ficheros con el perfil por defecto inventaria
// elision donde el proyecto compila un import vivo. Donde el sujeto no declara, el
// perfil por defecto es el declarado arriba y se publica como tal.
function perfilEmit(co) {
  const p = Object.assign({}, CO_EMITIR);
  if (co && co.verbatim === true) p.verbatimModuleSyntax = true;
  if (co && co.decoradores === true) p.emitDecoratorMetadata = true;
  if (co && co.experimental === true) p.experimentalDecorators = true;
  return p;
}

// Un monorepo no hereda de su raiz: hereda de la hoja mas cercana. `nest` declara
// `emitDecoratorMetadata` en la raiz y un paquete hijo puede apagarlo; al reves, un
// paquete puede encenderlo bajo una raiz que no lo declara. Suponer un perfil unico
// comete los dos sesgos opuestos y no publica ninguno.
function perfilDeFlags(fl) {
  const p = Object.assign({}, CO_EMITIR);
  if (!fl) return p;
  if (fl.verbatimModuleSyntax === true) p.verbatimModuleSyntax = true;
  if (fl.emitDecoratorMetadata === true) p.emitDecoratorMetadata = true;
  if (fl.experimentalDecorators === true) p.experimentalDecorators = true;
  return p;
}

function esFichero(p) {
  try { return fs.statSync(p).isFile(); } catch (e) { return false; }
}

function ubicarExtends(padre, e) {
  if (typeof e !== 'string') return null;
  if (e.startsWith('.') || path.isAbsolute(e)) {
    const b = path.resolve(path.dirname(padre), e);
    for (const c of [b, b + '.json', path.join(b, 'tsconfig.json')]) if (esFichero(c)) return c;
    return null;
  }
  try {
    for (const id of [e, e + '/tsconfig.json']) {
      const c = require.resolve(id, { paths: [path.dirname(padre)] });
      if (esFichero(c)) return c;
    }
  } catch (err) { return null; }
  return null;
}

// Flags efectivos de una hoja: cadena `extends` resuelta, el hijo gana sobre el
// padre. Un `extends` a paquete sin `node_modules` no se inventa: se cuenta.
function hoja(p, vistos) {
  if (cacheHoja.has(p)) return cacheHoja.get(p);
  vistos = vistos || new Set();
  if (vistos.has(p)) return { flags: {}, extends: 0, no: 0, ciclo: true };
  vistos.add(p);
  const crudo = leerTsconfig(p);
  let flags = {}, nExtends = 0, no = 0, ciclo = false;
  if (crudo.extends !== undefined) {
    nExtends = 1;
    const d = ubicarExtends(p, crudo.extends);
    if (d) {
      const s = hoja(d, vistos);
      flags = Object.assign({}, s.flags);
      nExtends += s.extends; no += s.no; ciclo = ciclo || !!s.ciclo;
    } else no = 1;
  }
  const co = crudo.compilerOptions || {};
  for (const k of TRES) if (co[k] !== undefined) flags[k] = !!co[k];
  const r = { flags: flags, extends: nExtends, no: no, ciclo: ciclo };
  if (!ciclo) cacheHoja.set(p, r);
  return r;
}

function leerTsconfig(p) {
  try { return ts.readConfigFile(p, ts.sys.readFile).config || {}; } catch (e) { return {}; }
}

// Sube por los ancestros hasta el primer tsconfig.json, sin salir del sujeto.
function tsconfigCercano(abs) {
  const ini = path.dirname(abs);
  if (cacheDir.has(ini)) return cacheDir.get(ini);
  const vistos = [];
  let d = ini, hallado = null;
  while (d === RA || d.startsWith(RA + path.sep)) {
    const p = path.join(d, 'tsconfig.json');
    if (esFichero(p)) { hallado = p; break; }
    vistos.push(d);
    const up = path.dirname(d);
    if (up === d) break;
    d = up;
  }
  for (const v of vistos) cacheDir.set(v, hallado);
  cacheDir.set(ini, hallado);
  return hallado;
}

function perfilArchivo(abs) {
  const p = tsconfigCercano(abs);
  if (!p) { archivosSinHoja++; return { igual: true, sinHoja: true }; }
  const r = hoja(p);
  const difieren = TRES.filter(k => (!!r.flags[k]) !== (!!RAIZ_FLAGS.flags[k]));
  return {
    igual: !difieren.length, sinHoja: false, difieren: difieren,
    perfil: perfilDeFlags(r.flags), tsconfig: path.relative(RA, p),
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

// Hojas realmente usadas, con su coste de resolucion a la vista.
const hojasUsadas = new Set(Array.from(cacheDir.values()).filter(Boolean));
let hojasConExtends = 0, hojasNoResueltas = 0, hojasCiclo = 0;
for (const p of hojasUsadas) {
  const r = hoja(p);
  if (r.extends) hojasConExtends++;
  if (r.no) hojasNoResueltas++;
  if (r.ciclo) hojasCiclo++;
}
const denomPerfil = archivosPerfilIgual + archivosPerfilDistinto;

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
  emitido: EMITIR ? {
    medible: medible,
    tipo_asintactico: tipoAsintactico,
    implicito: implicito,
    excedente: excedente,
    val_emit: medible - (tipoAsintactico + implicito),
    borrado: tipoAsintactico + implicito,
    f_emit: medible ? (tipoAsintactico + implicito) / medible : null,
    g: medible ? implicito / medible : null,
    sinref: sinref,
    sinref_pct: medible ? sinref / medible : null,
    no_medibles: noMedibles,
    archivos_no_medibles: archivosNoMedibles,
    fallos_emit: fallosEmit,
    perfil: {
      verbatim: PERFIL.verbatimModuleSyntax === true,
      decoradores: PERFIL.emitDecoratorMetadata === true,
      experimental: PERFIL.experimentalDecorators === true,
      sujeto: CONFIG.decoradores || CONFIG.verbatim === true,
    },
    perfil_por_archivo: {
      raiz: RAIZ_TS ? path.relative(RA, RAIZ_TS) : null,
      raiz_flags: RAIZ_FLAGS.flags,
      raiz_extends: RAIZ_FLAGS.extends,
      raiz_extends_no_resuelto: RAIZ_FLAGS.no,
      hojas: hojasUsadas.size,
      hojas_con_extends: hojasConExtends,
      hojas_extends_no_resuelto: hojasNoResueltas,
      hojas_con_ciclo: hojasCiclo,
      archivos_igual: archivosPerfilIgual,
      archivos_distinto: archivosPerfilDistinto,
      archivos_sin_hoja: archivosSinHoja,
      archivos_medidos: denomPerfil,
      distinto_pct: denomPerfil ? archivosPerfilDistinto / denomPerfil : null,
      implicito_archivo: implicitoArchivo,
      sesgo: implicitoArchivo - implicito,
      sesgo_abs: sesgoAbs,
      distinto_con_implicito: distintoConImplicito,
      difiere_por_flag: difierePorFlag,
      g_archivo: medible ? implicitoArchivo / medible : null,
      fallos_emit_archivo: fallosEmitArchivo,
    },
  } : null,
  detalle: C,
  config: CONFIG,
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


def _medir(raiz: Path, ts_modulo: str, emitir: bool = False) -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
        fh.write(_JS)
        ruta = fh.name
    try:
        out = subprocess.run(
            [shutil.which("node") or "node", ruta, str(raiz)],
            capture_output=True, text=True, timeout=1800,
            env={**__import__("os").environ, "TS_MODULE": ts_modulo,
                 "FASE_AST_EMITIR": "1" if emitir else "0"},
        )
        if out.returncode != 0:
            raise RuntimeError((out.stderr or out.stdout).strip()[-400:] or out.returncode)
        return json.loads(out.stdout)
    finally:
        Path(ruta).unlink(missing_ok=True)


def fila(etiqueta: str, medicion: dict, sha_leido: str, nota: str) -> dict:
    cfg = medicion.get("config") or {}
    em = medicion.get("emitido")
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
        "verbatim": cfg.get("verbatim"),
        "emitido": em.get("medible") is not None if em else False,
        "medible": (em or {}).get("medible"),
        "tipo_asintactico": (em or {}).get("tipo_asintactico"),
        "implicito": (em or {}).get("implicito"),
        "excedente": (em or {}).get("excedente"),
        "borrado": (em or {}).get("borrado"),
        "f_emit": (em or {}).get("f_emit"),
        "g": (em or {}).get("g"),
        "sinref_pct": (em or {}).get("sinref_pct"),
        "perfil_sujeto": ((em or {}).get("perfil") or {}).get("sujeto", False),
        "perfil_por_archivo": (em or {}).get("perfil_por_archivo") if em else None,
        "no_medibles": (em or {}).get("no_medibles"),
        "fallos_emit": (em or {}).get("fallos_emit"),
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
    em = any(r["emitido"] for r in filas)
    cab = (
        "| sujeto | commit | ficheros | estaticos | E_val | E_type | f | mixto | .js | modo (raiz) | espejo_ts | tsconfig en el arbol |"
        + (" E_borrado / E_medible | f_emit | g |" if em else "")
        + "\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|"
        + ("---|---|---|" if em else "")
        + "\n"
    )
    cuerpo = "".join(
        f"| `{r['sujeto']}` | `{r['commit']}` | {r['ficheros']} | {r['estaticos']} | {r['val']} | {r['tipo']} | "
        f"**{r['f']:.4f}** | {_pct(r['mixto_pct'])} | {_pct(r['js_pct'])} | "
        f"{r['modo'] or 'NO_MEDIDO'} | {r['espejo']} | {r['modos_arbol']} |"
        + (f" {r['borrado']} / {r['medible']} | **{r['f_emit']:.4f}** | {r['g']:+.4f} |" if em else "")
        + "\n"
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
    linea = (
        f"| **cohorte** | {len(filas)} sujetos | | {sum(r['estaticos'] for r in filas)} | {val} | {tipo} | "
        f"**{tipo / total:.4f}** | | | | | banda {min(fs):.4f}-{max(fs):.4f} · sobreconteo {total / val - 1:.1%} |"
    )
    if not any(r["emitido"] for r in filas):
        return linea + "\n"
    med = sum(r["medible"] for r in filas)
    bor = sum(r["borrado"] for r in filas)
    f_emit = bor / med if med else None
    impl = sum(r["implicito"] or 0 for r in filas)
    if f_emit is None:
        nota = " NO_MEDIDO | | |\n"
    else:
        nota = f" {bor} / {med} | **{f_emit:.4f}** | {impl / med:+.4f} |\n"
    pie = (
        f"\nborrado no medible (`import x = require()`): {sum(r['no_medibles'] or 0 for r in filas)} aristas · "
        f"elision implicita medida por el emisor: {impl} aristas ({impl / med:.1%} del universo juzgado) · "
        f"aristas del emisor sin explicacion: {sum(r['excedente'] or 0 for r in filas)} · "
        f"fallos del emisor: {sum(r['fallos_emit'] or 0 for r in filas)} archivos"
        f"{_perfil(filas)}"
    )
    return linea + nota + pie + _h_p6_4(filas) + "\n"


def _perfil(filas: list[dict]) -> str:
    propios = [r["sujeto"] for r in filas if r["perfil_sujeto"]]
    if not propios:
        return ""
    return (
        f" · juzgados con SU tsconfig, no con el perfil de defecto: {', '.join(propios)} "
        f"(declaran `verbatimModuleSyntax` / `emitDecoratorMetadata` / `experimentalDecorators`)"
    )


# Pre-registrados el 28-Nov-2026, antes de correr la cuenta por archivo.
UMBRAL_SESGO_PCT = 0.010
UMBRAL_DISTINTO_PCT = 0.10


def _h_p6_4(filas: list[dict]) -> str:
    """H-P6-4: la hoja de tsconfig mas cercana no cambia el borrado que publica la raiz.

    Se cumple si el sesgo agregado no pasa del 1,0 % del universo juzgado y menos del
    10 % de los archivos tienen perfil efectivo distinto, en CADA sujeto. Un sujeto
    que rompe se nombra con su cifra: no hay promedio que tape a quien discrepa.
    """
    ppa = [r for r in filas if r.get("perfil_por_archivo")]
    if not ppa:
        return ""
    rompen = []
    for r in ppa:
        p = r["perfil_por_archivo"]
        med = r.get("medible") or 0
        sesgo = (abs(p.get("sesgo") or 0) / med) if med else 0.0
        dist = p.get("distinto_pct") or 0.0
        falla = []
        if sesgo > UMBRAL_SESGO_PCT:
            falla.append("sesgo")
        if dist > UMBRAL_DISTINTO_PCT:
            falla.append("archivos")
        if falla:
            rompen.append((r["sujeto"], p, sesgo, "+".join(falla)))
    hojas = sum(r["perfil_por_archivo"].get("hojas") or 0 for r in ppa)
    con_ext = sum(r["perfil_por_archivo"].get("hojas_con_extends") or 0 for r in ppa)
    no_res = sum(r["perfil_por_archivo"].get("hojas_extends_no_resuelto") or 0 for r in ppa)
    med = sum(r["perfil_por_archivo"].get("archivos_medidos") or 0 for r in ppa)
    dis = sum(r["perfil_por_archivo"].get("archivos_distinto") or 0 for r in ppa)
    sesgo = sum(r["perfil_por_archivo"].get("sesgo") or 0 for r in ppa)
    bruto = sum(r["perfil_por_archivo"].get("sesgo_abs") or 0 for r in ppa)
    con_imp = sum(r["perfil_por_archivo"].get("distinto_con_implicito") or 0 for r in ppa)
    por_flag = {}
    for f_ in ("verbatimModuleSyntax", "emitDecoratorMetadata", "experimentalDecorators"):
        por_flag[f_] = sum((r["perfil_por_archivo"].get("difiere_por_flag") or {}).get(f_, 0) for r in ppa)
    cabeza = (
        f"perfil por archivo (H-P6-4, pre-registrada 28-Nov-2026: sesgo <= {UMBRAL_SESGO_PCT:.1%} "
        f"del universo juzgado y <= {UMBRAL_DISTINTO_PCT:.0%} de archivos con perfil propio, en cada sujeto): "
        f"{hojas} hojas de tsconfig ({con_ext} con `extends`, {no_res} sin resolver) · "
        f"perfil efectivo distinto de la raiz en {dis}/{med} archivos "
        f"({_pct(dis / med if med else None)}) · flags que difieren "
        f"`verbatim` {por_flag['verbatimModuleSyntax']} · `emitDecoratorMetadata` {por_flag['emitDecoratorMetadata']} · "
        f"`experimentalDecorators` {por_flag['experimentalDecorators']} · "
        f"sesgo agregado {sesgo:+d} aristas (bruto {bruto} aristas movidas; "
        f"{con_imp} de los {dis} discrepantes tenian elision implicita que mover)"
    )
    if not rompen:
        return (
            "\n" + cabeza + "\n"
            "veredicto CONFIRMADA: el perfil de la raiz representa al arbol en los seis sujetos\n"
        )
    det = "; ".join(
        f"`{s}` rompe {q}: sesgo {(p.get('sesgo') or 0):+d} aristas ({ses:.2%} del universo), "
        f"bruto {p.get('sesgo_abs') or 0} aristas, {p.get('archivos_distinto')}/{p.get('archivos_medidos')} archivos"
        for s, p, ses, q in rompen
    )
    return "\n" + cabeza + "\nveredicto REFUTADA: " + det + "\n"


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
    if m.get("emitido") is not None:
        fallos.append("el banco sin --emitido no debe publicar una medicion del emisor")
    if fila("x", m, "0000000", "banco")["emitido"]:
        fallos.append("la fila sin --emitido se declara medida por el emisor")
    if fila("x", m, "0000000", "banco")["perfil_por_archivo"] is not None:
        fallos.append("sin --emitido la fila no debe publicar un perfil por archivo")

    # Banco del emisor: cada forma tiene un veredicto del compilador, no del ojo.
    with tempfile.TemporaryDirectory() as tmp:
        banco = Path(tmp)
        for nombre, cuerpo in {
            "z1.ts": "export type A = number;\n",
            "z2.ts": "export const V = 1;\n",
            "z3.ts": "export const V = 2;\n",
            "z4.ts": "export const S = 4;\n",
            "z5.ts": "export const N = 5;\n",
            "z6.ts": "export interface G { a: number }\n",
            "s1.ts": "import type { A } from './z1';\nexport const x: A = 1;\n",
            "s2.ts": "import { V } from './z2';\nexport type T = typeof V;\nexport const y = 1;\n",
            "s3.ts": "import { V } from './z3';\nexport const z = V;\n",
            "s4.ts": "import './z4';\nexport const w = 4;\n",
            "s5.ts": "import { N } from './z5';\nexport const q = 1;\n",
            "s6.ts": "import { G } from './z6';\nexport const g: G = { a: 1 };\n",
        }.items():
            (banco / nombre).write_text(cuerpo, encoding="utf-8")
        e = _medir(banco, ts_modulo, emitir=True)
    em = e.get("emitido") or {}
    if (em.get("medible"), em.get("val_emit"), em.get("borrado"), em.get("sinref")) != (6, 2, 4, 1):
        fallos.append(
            f"emisor: medible/val_emit/borrado/sinref = "
            f"{em.get('medible')}/{em.get('val_emit')}/{em.get('borrado')}/{em.get('sinref')} (esperado 6/2/4/1)"
        )
    if (em.get("tipo_asintactico"), em.get("implicito"), em.get("excedente")) != (1, 3, 0):
        fallos.append(
            f"emisor: tipo/implicito/excedente = "
            f"{em.get('tipo_asintactico')}/{em.get('implicito')}/{em.get('excedente')} (esperado 1/3/0)"
        )
    if em.get("sinref", 0) > em.get("implicito", 0):
        fallos.append(f"emisor: sinref={em.get('sinref')} > implicito={em.get('implicito')}, imposible")
    if em.get("no_medibles") != 0 or em.get("fallos_emit") != 0:
        fallos.append(f"emisor: no_medibles={em.get('no_medibles')} fallos={em.get('fallos_emit')} (esperado 0/0)")
    # Un arbol sin ningun tsconfig no tiene hoja: la cuenta lo declara y no inventa sesgo.
    ppa = em.get("perfil_por_archivo") or {}
    if (ppa.get("archivos_sin_hoja"), ppa.get("archivos_igual"), ppa.get("archivos_distinto"),
            ppa.get("sesgo"), ppa.get("hojas")) != (6, 6, 0, 0, 0):
        fallos.append(
            f"perfil por archivo: sin_hoja={ppa.get('archivos_sin_hoja')} igual={ppa.get('archivos_igual')} "
            f"distinto={ppa.get('archivos_distinto')} sesgo={ppa.get('sesgo')} hojas={ppa.get('hojas')} "
            f"(esperado 6/6/0/0/0)"
        )
    if em.get("f_emit") is None or abs(em["f_emit"] - 4 / 6) > 1e-9:
        fallos.append(f"emisor: f_emit={em.get('f_emit')} (esperado 0.6667)")
    if em.get("f_emit") is None or e["f"] is None or em["f_emit"] < e["f"]:
        fallos.append(f"cota inferior violada: f_emit={em.get('f_emit')} < f={e['f']}")
    if not fila("x", e, "0000000", "banco")["emitido"]:
        fallos.append("la fila con --emitido no publica la medicion del emisor")
    if fallos:
        for f in fallos:
            print(f"FALLA {f}", file=sys.stderr)
        return 1
    print("BANCO OK: clasificacion 8/8 · universo 1 dts · estaticos 8 · particion 6/3/9 · mixto 2 · extends NodeNext · arbol 1 · emisor 6/2/4 · implicito 3 · sinref 1 · perfil sin hoja 6 (RC 0)")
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
    p.add_argument("--emitido", action="store_true",
                   help="mide ademas la elision real del emisor: f_emit, g, sinref")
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
            filas.append(fila(etiqueta, _medir(raiz, ts_modulo, emitir=args.emitido), sha, nota))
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
