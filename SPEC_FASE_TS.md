# SPEC_FASE_TS — particion por fase de ejecucion para TypeScript

Semilla pre-registrada. Se escribe **antes** de medir: las predicciones y su falsador quedan
sellados aqui y no se reescriben despues de ver el numero.

Estado: `NO_MEDIDO`. Este documento no contiene cifras del mundo TypeScript, y cualquier
cifra que aparezca aqui y no venga de `fase-ts` es una cifra inventada.

## Por que este análogo y no otro

El instrumento Python mide una sola cosa que si decide algo: **en que fase ocurre una arista
de import**, porque de la fase depende que lector hay que comprar. TypeScript tiene la misma
particion con nombres distintos y un borde que Python no tiene: el import tiene **dos vidas**
—la que sobrevive al `tsc` y la que desaparece al emitir— y esa diferencia se decide en
`importsNotUsedAsValues` / `verbatimModuleSyntax`, no en el grafo.

## Las tres fases

| fase | constructo | sobrevive al emit? | equivalente Python |
|---|---|---|---|
| **P1 runtime** | `import x from "./a"` con uso de valor | si | `import` |
| **P2 diferida** | `await import("./a")` · `require()` en rama | si, en el punto de llamada | `deferred` |
| **P3 tipo** | `import type { T }` · `import { type T }` | **no** | `type` (`TYPE_CHECKING`) |

`P3` es la unica que el emisor borra. Por eso `verbatimModuleSyntax: false` la vuelve
invisible: el compilador puede borrar un import que el lector conto como P1 y el recibo
firmaria un acoplamiento que no llega al `.js`.

## Las dos raices de resolucion (y por que son dos)

Un especificador en TypeScript se resuelve contra **dos** tablas, y elegir una sola es el
mismo defecto que en Python producia `cobertura = 1.0` sobre un grafo incompleto:

1. `tsconfig.json` → `compilerOptions.paths` + `baseUrl`: alias de **compilacion**.
2. `package.json` → `exports` + `imports`: alias de **ejecucion** (Node).

Un alias que vive solo en (1) no existe para (2) y al reves. La cobertura del recibo se mide
contra la union **declarada**, y cada especificador que resuelve en una sola tabla se publica
como deuda con la tabla que lo resuelve — igual que `aristas_no_indexadas`.

## Predicciones pre-registradas

**H-TS-1 (la fase se puede medir sin ejecutar).** Sobre 5 repos TypeScript publicos, la
particion `P1/P2/P3` es decidible con el AST del compilador y **cero** ejecucion del sujeto.

- Falsador: un solo sujeto donde `import { type T }` no se distingue de `import { T }` sin
  type-checker completo.
- `P(éxito) = 0.85`. Alta porque la sintaxis lo declara; baja por `verbatimModuleSyntax`.

**H-TS-2 (el orden encarece el peldaño, como en Python).** Ordenar por la union de fases y
acumular la masa de tipo pide **estrictamente mas** ficheros que ordenar por la masa de tipo.

- Falsador: dos o mas sujetos donde `k_ciego <= k_tipo`. Banda muerta: exactamente uno.
- `P(éxito) = 0.7`. Es H-P6-15 C1, que en Python se confirmo en 7 de 7 — pero alli no habia
  borrado del emisor, asi que la analogia no se hereda: se mide.

**H-TS-3 (la resolucion partida es deuda, no error).** En todo sujeto con alias en
`tsconfig.paths` y ninguno en `package.json.exports`, la cobertura contra la union es
estrictamente menor que contra una sola tabla, y el recibo **nombra** la tabla que falta.

- Falsador: un sujeto con alias partido donde las dos coberturas coinciden.
- `P(éxito) = 0.6`.

## Falsador del documento entero

Si `fase-ts` no puede publicar **un recibo reproducible en menos de 5 s** sobre un repo
ajeno, la semilla no germino: el documento se marca `REFUTADO` y no se publica `v0.1.0`.
Un especificacion sin instrumento es una promesa, y las promesas no son producto.

## Lo que este documento NO decide

- No fija precio. El precio sale de la calibracion (`niveles`), y sin calibracion es
  `NO_COTIZADO`.
- No elige el lector: lo mide.
- No promete paridad de cifras con Python. Paridad de **forma** (una fila por sujeto, aristas
  por fase, lector minimo, deuda desglosada), no de valores.
