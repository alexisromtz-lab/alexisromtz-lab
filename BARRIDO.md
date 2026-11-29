<!-- HUELLA-BARRIDO-PUBLICO-20261128 -->
<!-- HUELLA-BARRIDO-FASE-20261128 -->
# Sweep — the three instruments, measured on code that is not mine

Measured **2026-11-28 (UTC)**. Nine public repositories, each cloned `--depth 1` and read by the
instrument that serves it from `pypi.org`, pinned to the version that was on the index that day. No
token, no clone of my own trees, nothing written to the subjects.

The point of this page is not that the tools find things. It is that **every row carries the commit
it was measured on**, so a stranger can re-run one line and get the same number — or get a different
one and say so.

Reproduce the whole table (needs `git`, [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
and nothing else):

```bash
git clone -q https://github.com/alexisromtz-lab/alexisromtz-lab && cd alexisromtz-lab
python3 -B tools/barrido_publico.py          # clones into a temp dir, purges it, prints this table
```

Or run one instrument on a repository of your own, cold, straight from the index — no clone of mine,
no token, nothing to install:

```bash
cd /path/to/your/repo
uvx --from platino-scan==1.5.8 platino-scan . --json          # cycles and coupling across modules
uvx --from frontera-runner==0.2.8 ceros-implicitos . --json   # implicit zeros in Python
```

Four fields and you are done: `digest_sujeto` is the handle worth quoting (it names the tree, not the
run), `hallazgos[].archivo` is the locus, `cobertura_resolucion` is how much of the module graph the
resolver could actually walk, and `espejo_ts` says whether it even had a rule for `.ts` imports. If
coverage is below 0.9, the cycle count is a **lower bound**, not a measurement — the section further
down is the one where I found that out the expensive way.


| sujeto | commit | instrumento | rc | poblacion | hallazgos | tasa/1k | digest | nota |
|---|---|---|---|---|---|---|---|---|
| textualize/rich | 3a109cc | ceros-implicitos 0.2.8 | 1 | 212 | 18 | 84.9 | — | podados ['.git'] |
| Textualize/textual | 5e5b7ef | ceros-implicitos 0.2.8 | 1 | 987 | 10 | 10.1 | — | podados ['.git'] |
| encode/httpx | e347fb5 | ceros-implicitos 0.2.8 | 1 | 60 | 1 | 16.7 | — | podados ['.git'] |
| pallets/click | 08b803c | ceros-implicitos 0.2.8 | 1 | 91 | 4 | 44.0 | — | podados ['.git'] |
| tiangolo/fastapi | 05e6df7 | ceros-implicitos 0.2.8 | 0 | 1233 | 0 | 0.0 | — | podados ['.git'] |
| trpc/trpc | 07180f3 | platino-scan 1.5.8 | 1 | 1437 | 19 | 13.2 | sha256:bc95ce4ee160c6… | aristas 3119 · cobertura 0.8868 · espejo NO_MEDIDO · ciclo 19 · RIESGO_ESTRUCTURAL_ALTO |
| honojs/hono | 717dc17 | platino-scan 1.5.8 | 1 | 427 | 6 | 14.1 | sha256:0e94e4c041ca6e… | aristas 991 · cobertura 0.9822 · espejo NO_MEDIDO · ciclo 6 · RIESGO_ESTRUCTURAL_ALTO |
| withastro/astro | d5af08b | platino-scan 1.5.8 | 1 | 3289 | 1 | 0.3 | sha256:b50fe5fe8741e5… | aristas 951 · cobertura 0.1929 · espejo NO_MEDIDO · ciclo 1 · RIESGO_ESTRUCTURAL_ALTO |
| TanStack/query | e7916a9 | platino-scan 1.5.8 | 1 | 2343 | 3 | 1.3 | sha256:20f04263e4bc7b… | aristas 2143 · cobertura 0.8161 · espejo off (Bundler) · ciclo 3 · RIESGO_ESTRUCTURAL_ALTO |

**9 rows · 9 measured · 8 with findings · 0 without JSON.** The table was produced twice, on two
separate runs, and came back row-for-row identical — the pins in the tool are what make that true.

`tasa/1k` is findings per 1000 units of `poblacion`: `.py` files read for `ceros-implicitos`, modules
in the graph for `platino-scan`. The two units are different things and the column is **not** compared
across instruments — only within one.

## What this table claims, and what it does not

**It claims** that on those commits, with those versions, each instrument terminated, read a counted
population, and returned the number of findings in the `hallazgos` column. That is all. `poblacion` is
the instrument's own denominator — files read for `ceros-implicitos`, modules in the graph for
`platino-scan` — and it is published for the same reason a rate is published with its denominator:
`18` means nothing without `212` next to it.

**It does not claim** that the findings are defects. A finding is a candidate: an `a or 0` on a path
where the zero is an error is a bug, and the same expression on a path where the zero is the default
is not. The instrument's job is to make the population small enough that a human reads it; here that
population is 33 rows across five Python trees and 29 across four TypeScript graphs.

**It does not claim** a clean run is a clean tree. `tiangolo/fastapi` at `05e6df7` returns RC `0` over
`1233` files, and the honest reading is *nothing in the shape this instrument looks for*, not *no
implicit zeros*. A zero is explicit in FastAPI's code, or it lives behind a call the reader does not
follow — both are possible and the tool cannot tell them apart.

## The count lies; the rate does not

Sort the nine rows by `hallazgos` and you get one story. Sort them by `tasa/1k` and you get a
different one, and the difference is not cosmetic — **in each cohort the ranking inverts**.

Python, `ceros-implicitos`:

| by count | by rate per 1000 files |
|---|---|
| rich 18 | rich **84.9** |
| textual 10 | click **44.0** |
| click 4 | httpx **16.7** |
| httpx 1 | textual **10.1** |
| fastapi 0 | fastapi **0.0** |

`Textualize/textual` carries two and a half times the findings of `pallets/click` and, per file, four
and a half times *fewer*. Against `encode/httpx` it is ten to one by count and 1.65 to one the other
way by rate. The count answers *how many*; the rate answers *how dense*; only one of those compares
trees of different sizes, and a human triaging 33 candidates cares about density, because density is
what predicts whether the next hundred files bring more.

TypeScript, `platino-scan`: by count, `trpc/trpc` (19) looks 3.2× worse than `honojs/hono` (6). Per
1000 modules it is **13.2 against 14.1** — hono is 7 % denser, and the three-fold gap was the size of
the repository, not the architecture.

This is the whole reason `poblacion` is published next to `hallazgos`, and it is a defect in the
presentation of a measurement to publish a numerator alone: three instruments, nine subjects, and the
first comparison a reader would make by hand is the wrong one.

## One blind spot, and it turned out to have a cause

`withastro/astro` is the row that should not be read like the others. It resolves **19.29 %** of its
edges — `3980` imports it cannot follow, against `951` it can — and still returns a verdict of
`RIESGO_ESTRUCTURAL_ALTO` with `1` finding. The finding is real (a TWO-module cycle in
`packages/astro/e2e/fixtures/solid-circular/…`, a fixture, not product code), but a *verdict* computed
over a fifth of the graph is a verdict that has not earned its adjective.

The first version of this page called that a blind spot and stopped. It was not a blind spot: it was a
defect on my side, and pointing the instrument at someone else's repository is what surfaced it.

`platino-scan` has a resolver mode, `espejo_ts`, that makes `./b.js` resolve against `b.ts` — the
pattern every TypeScript project compiles with `moduleResolution: nodenext`. The reader turns it on by
reading `moduleResolution` from the **root** `tsconfig.json`. Astro's root config does not declare it:

```
astro/tsconfig.json                 → "extends": "./configs/tsconfig.base.json"
astro/configs/tsconfig.base.json:10 → "moduleResolution": "nodenext"
```

The reader detects `extends` (it reports `alias_extends: true` for `paths`) but does not follow it, so
the mirror stayed off — `espejo_ts: false`, `resolucion_modulos: null` — and every `.js` specifier in
astro's tree became an edge the resolver had no rule for. Measured on the same commit, independently of
the instrument:

| sujeto | aristas estáticas | con especificador `.js` | cobertura que reportó el instrumento |
|---|---|---|---|
| `withastro/astro` | 4936 | **3979 (80,6 %)** | 0.1929 |
| `TanStack/query` | 2676 | 237 (8,9 %) | 0.8161 |
| `trpc/trpc` | 2299 | 27 (1,2 %) | 0.8868 |
| `honojs/hono` | 1199 | **0 (0,0 %)** | 0.9822 |

Those first three columns come from [`tools/fase_ast.py`](tools/fase_ast.py) — the TypeScript
compiler's own AST at `5.9.3`, no regex — which is the same instrument that produces the
`E_val | E_type` split further down. It replaces a hand-measured column that had **no reader**
(`barrido_publico.py` never produced it, so nothing regenerated it) and that disagreed with itself:
`4996` here against `4931` seventeen lines below, on the same commit. A number nobody regenerates is a
number nobody can refute.

```bash
npm i --prefix /tmp/ts typescript@5.9.3 >/dev/null 2>&1
python3 -B tools/fase_ast.py --ts-modulo /tmp/ts/node_modules/typescript   # clones into a temp cache
```

The three subjects with 0–9 % `.js` specifiers are the three that resolve 82–98 % of their edges; the
one with 80,6 % is the one that resolves 19 %. On astro's own row, `3980` of `4931` edges unresolved is
**80,7 %** against **80,6 %** of its imports carrying a `.js` suffix — and the AST counts `4936` static
edges for that commit, five more than the resolver saw, so the two counts are within five edges of
being the same set. Being the same set is the mechanism, not a coincidence: a resolver with no `.js`
mirror rule can only fail on `.js` specifiers. That is what makes `0.1929` a statement about the
reader.

So `cobertura_resolucion: 0.1929` is not a property of astro. It is a property of a reader that said
`false` where it should have said `NO_MEDIDO`. The regenerated table contains its own control:
`TanStack/query` prints `espejo off (Bundler)` — the reader *did* find a mode in its config, so
`off` there is a measurement of the subject — while `trpc`, `hono` and `astro` print `espejo NO_MEDIDO`,
because nothing was read. Before this column existed the four rows were indistinguishable.

That following `extends` fixes astro is not a hypothesis here: it is measured. Reading the **root**
config and walking its `extends` chain, same commits, same compiler (`tools/fase_ast.py`):

| sujeto | modo en la raíz | tras seguir `extends` | `tsconfig.json` del árbol que sí declaran modo |
|---|---|---|---|
| `withastro/astro` | `NodeNext` | **`ON`** | 135 · `NO_DECLARADO`×87, `NodeNext`×46, `Bundler`×2 |
| `TanStack/query` | `Bundler` | `OFF (Bundler)` | 210 · `Bundler`×170, `NO_DECLARADO`×38, `Node10`×1, `NodeNext`×1 |
| `trpc/trpc` | `NO_MEDIDO` | `NO_MEDIDO` | 51 · `Bundler`×27, `NO_DECLARADO`×18, `NodeNext`×4, `Node16`×2 |
| `honojs/hono` | `NO_MEDIDO` | `NO_MEDIDO` | 21 · `Bundler`×14, `NO_DECLARADO`×5, `NodeNext`×2 |

Astro goes from `NO_MEDIDO` to `ON` on the same commit with nothing read but the inheritance chain —
so the size of the effect is known before anyone is asked to ship it. The last column is the part that
kills the comfortable reading: `hono` and `trpc` still print `NO_MEDIDO` at the root although their
trees declare a mode in 21 and 51 configs. **A root-only reader gives three different states the same
name**, and following `extends` repairs only the case where the mode is *inherited* rather than
*distributed*. A monorepo whose root is silent is not a monorepo without a mode.

Three consequences, in order of how much they cost:

1. **`espejo_ts: false` does not distinguish two different states**: *the subject writes no `.js`
   specifiers* (hono — a fact about the subject) from *the mode lives in a config I did not read*
   (astro — a fact about the reader). The first is a measurement; the second is a `NO_MEDIDO` wearing
   the clothes of a measurement. The row now prints `espejo NO_MEDIDO` when no mode was read.
2. **The coverage does not condition the verdict.** `1` cycle over a fifth of a graph and `19` over
   nine tenths of one carry the same string.
3. **The fix belongs to the package's lane, not to this page.** Following `extends` when reading
   `moduleResolution` — the same way `paths` already admits it does not follow it — and publishing
   `NO_MEDIDO` instead of `false` when nothing was read. The mutation is not applied to `platino-scan`
   from here: a measurement that quietly repairs its subject stops measuring. What *is* here is the
   instrument that measures it (`tools/fase_ast.py`) and the table above, so the package's lane gets a
   specification with a number attached instead of a suggestion.

There is a second thing the category column makes visible: **all 29 TypeScript findings are `ciclo`**,
so all four rows carry the identical verdict. `veredicto_de()` returns `RIESGO_ESTRUCTURAL_ALTO` when a
finding's category is `ciclo` or `capas`, and `ACOPLAMIENTO_ALTO_SIN_CICLOS` otherwise — it names the
*nature* of what was measured, which is the right call and is deliberately not a severity. The
consequence is that the third of its three verdicts, `ACOPLAMIENTO_ALTO_SIN_CICLOS`, is **unexercised
by this cohort**: nine subjects and not one reached the case that branch exists for. A verdict value
that no subject in the sample reaches is not evidence that the branch works.


Astro's `tasa/1k` of **0.3** — the lowest non-zero in the table — is the same fact from the other
side, and it comes with a warning that belongs with it: a cycle can only be found along an edge that
resolved, and astro resolved 19 % of its edges. A low cycle rate over a graph that is 81 % unwalked is
not a clean architecture. It is a dark room.


## Turning the light on, in a control clone

That last sentence is cheap to test, so I tested it: same commit, same instrument, one line changed.

| | astro's root `tsconfig.json` | `espejo_ts` | `cobertura` | aristas resueltas | ciclos |
|---|---|---|---|---|---|
| control | `"extends": "./configs/tsconfig.base.json"` | `NO_MEDIDO` | 0.1929 | 951 | 1 |
| experiment | one line added: `"compilerOptions": { "moduleResolution": "nodenext" }` | `on (nodenext)` | **0.74** | **3597** | **19** |

Reproduce it:

```bash
rm -rf /tmp/astro_ctl && git init -q /tmp/astro_ctl && cd /tmp/astro_ctl && \
  git remote add origin https://github.com/withastro/astro.git && \
  git fetch -q --depth 1 origin d5af08b89ffd1dd0bafe6eb08be8cb7d821a021b && git checkout -q FETCH_HEAD && \
  uvx --from platino-scan==1.5.8 platino-scan . --json > /tmp/astro_base.json
# then declare the mode the base config already declares, and re-run
python3 - <<'EOF'
import pathlib
p = pathlib.Path("tsconfig.json"); s = p.read_text()
p.write_text(s.replace('"extends": "./configs/tsconfig.base.json",',
  '"extends": "./configs/tsconfig.base.json",\n  "compilerOptions": { "moduleResolution": "nodenext" },', 1))
EOF
uvx --from platino-scan==1.5.8 platino-scan . --json > /tmp/astro_exp.json
```

Two things follow, and the second one is worth more than the first.

**The mechanism is confirmed rather than argued.** One config line, declared instead of inherited,
recovers 2 646 edges. The prediction I wrote down before running this was "coverage above 0.95" and it
was wrong: 0.74. What is left over is mostly explicable — 1 264 edges stay unresolved, and of the
relative `.js` specifiers in the tree, **1 039 of 4 126** point at paths with no `.ts` sibling at all —
which is
either a real `.js` file or a specifier to nothing. A wrong prediction that leaves a measurable
residue is worth more than a right one that leaves nothing.

**The published cycle count for astro was an artifact of the reader.** `1` → `19`, with nothing
changed but that line. The `1` in the table is not a property of astro; it is what the instrument sees
through the mode it could read. That is a defect in the number I published yesterday, and it is
upstream of the page: the row is honest about the mode, the count is still wrong.

## A third thing the light shows, and it is not the mirror

With the mode on, one of the 19 cycles is this one, two modules in `packages/astro-rss/src`:

```
index.ts:5  import { createCanonicalURL, isValidURL } from './util.js';
util.ts:1   import type { RSSOptions } from './index.js';
```

`util.ts:1` is a **type** import. TypeScript erases it; at runtime there is no cycle here at all. The
instrument counts it as an edge, so it counts a cycle that cannot happen. This is not a rare shape:
**1 362 of 5 025** relative import statements in astro's tree are erased at emit — `import type`,
`export type`, or every specifier inline-typed — so **27,1 %** of its graph is compile-time.

The four subjects measured first suggested a band. They do not survive a fifth:

| sujeto | `E_val` | `E_type` | `f` | sobreconteo |
|---|---|---|---|---|
| `honojs/hono` | 784 | 420 | 0.3488 | 53,6 % |
| `trpc/trpc` | 1 552 | 768 | 0.3310 | 49,5 % |
| `withastro/astro` | 3 663 | 1 362 | 0.2710 | 37,2 % |
| `TanStack/query` | 2 026 | 699 | 0.2565 | 34,5 % |
| `vuejs/core` | 1 173 | 256 | **0.1791** | 21,8 % |
| `nestjs/nest` | 4 329 | 234 | **0.0513** | 5,4 % |
| **cohorte (6)** | **13 527** | **3 739** | **0.2166** | **27,6 %** |

The first four are the corpus; the last two were added afterwards, as the out-of-sample falsifier that
`f ∈ [0,20, 0,40]` implied, and they fire. `f` spans **0,0513–0,3488** — a factor of **6,8×** — so the
share of a graph that is compile-time is not a constant of the ecosystem, and a per-repo correction
factor would be wrong in both directions. What *is* invariant is the partition itself: every relative
specifier is erased at emit or it is not. That is why the fix is a phase-aware reader and not a
discount.

`f` is also a **lower bound**, and as of 28-Nov-2026 the gap is measured instead of assumed. The
partition above is decided by syntax; the emitter decides by use. A relative specifier written
`import { V } from "./m.js"` and referenced only in a type position carries no `type` keyword, yet
`tsc` erases it too. `--emitido` therefore runs the pinned compiler's own emitter over every file
and asks the one question syntax cannot answer: which edges that are *not* marked `type` disappear
anyway. The two counts are kept on disjoint universes — syntax judges the marked ones (it is a
tautology, the emitter never keeps them), the emitter judges only the unmarked ones — because
counting survivors over the total made one file that imports the same specifier as both type and
value subtract an erased edge twice and report a **negative** gap. That negative was the
instrument's arithmetic, not the ecosystem's physics, and it is the reason this table exists in
this form.

| sujeto | `E_type` | `E_implicito` | `E_borrado` | `f` | `f_emit` | `g` |
|---|---|---|---|---|---|---|
| `honojs/hono` | 420 | **0** | 420 | 0.3488 | 0.3488 | +0.0000 |
| `trpc/trpc` | 768 | 1 | 769 | 0.3310 | 0.3315 | +0.0004 |
| `withastro/astro` | 1 362 | 1 | 1 363 | 0.2710 | 0.2712 | +0.0002 |
| `TanStack/query` | 699 | **0** | 699 | 0.2565 | 0.2565 | +0.0000 |
| `vuejs/core` | 256 | **0** | 256 | 0.1791 | 0.1791 | +0.0000 |
| `nestjs/nest` | 234 | **720** | 954 | 0.0513 | **0.2091** | **+0.1578** |
| **cohorte (6)** | **3 739** | **722** | **4 461** | **0.2166** | **0.2584** | **+0.0418** |

The prediction registered before the run was `g > 0` in every subject and `g ≤ 0,15`. **It fired.**
`g` is exactly zero in four of six — the syntax partition is not a lower bound that needs topping
up, it is the whole answer for them — and `nest` lands at `+0,1578`, above the cap. So the honest
statement is narrower than the one I wanted: `f` is a lower bound everywhere, tightly so in five
subjects, and in `nest` it underreads erasure by a factor of **4,1×** because that codebase writes
almost no `import type` (5,1 %) while importing services that are only ever used as constructor
parameter types. The lower bound is real; its *tightness* is a property of the subject's typing
discipline, exactly like `f` itself. What the emitter establishes is that it never erases less than
syntax says — the direction is invariant even where the size is not.

Two declarations this table needs to be read correctly. First, the emitter is configured from each
subject's **own root `tsconfig.json`** for the three flags that move elision
(`verbatimModuleSyntax`, `emitDecoratorMetadata`, `experimentalDecorators`); the declared default
elsewhere is `verbatimModuleSyntax:false, target:ES2020, module:ESNext, moduleResolution:Bundler`.
That is not a detail: judged with the default profile, `nest` appeared to erase 901 edges; judged
with the `emitDecoratorMetadata:true` its own tsconfig declares, it erases 720. 181 of those
"erasures" were the judge's default, not the project's compiler. Whether the root represents the
tree is a separate question, and it is measured below. Second, the residue is
published rather than hidden: 25 output edges across 17 266 are unexplained by any source edge
(`excedente` — if it ever stops being small, `E_type` is misclassifying), 2 files failed to emit,
and 0 edges were excluded as `import x = require()`.

## What the root config does not represent

The paragraph above used to say a monorepo's distributed configs *may* declare something else per
package. That was a premise wearing the clothes of a measurement — six trees carry **520** `tsconfig`
files between them, `trpc` 51, `query` 210, `astro` 135 — so it is now measured. For every file that
contributes a relative edge, the instrument walks up to the nearest `tsconfig.json`, resolves its
`extends` chain child-wins, and compares the three elision flags against the root's. Only files whose
effective profile differs are re-emitted, and the columns above are computed exactly as before, so
`E_borrado` and `g` here are still the account that was deposited.

| per-file profile, cohort of 6 | valor |
|---|---|
| hojas de `tsconfig` efectivas | **411** (157 con `extends`; **45** de esas cadenas nombran un paquete y no se resuelven) |
| archivos con perfil efectivo distinto al de la raíz | **341 / 6 371** (5,4 %) |
| de ellos, con alguna arista que un perfil pudiera borrar | **1** |
| aristas movidas por juzgar con la hoja | **0** bruto, **0** neto |

The prediction registered before the run was that the per-file profile would differ in under 10 % of
files and move under 1,0 % of the judged universe, in **every** subject. The movement clause holds in
all six. The share clause fires in `trpc` (147/908 = 16,2 %) and `query` (150/1311 = 11,4 %), so the
hypothesis is **REFUTADA** — and not where I said it would be. I expected `nest`, the one subject
whose erasure is real (720 edges) and the only one whose own config declares `emitDecoratorMetadata`,
to be the break point. `nest` is not named at all; the two that break are the two whose code marks
every type import and so gives a profile nothing to decide.

That gap is the finding, and it is the same shape as the `g` result one section up. **A tree can
disagree with its root about `verbatimModuleSyntax` in one file in six and still be measured with
zero error**, because elision is decided by *use*, not by *declaration*: 184 files differ in
`verbatimModuleSyntax`, 151 in `experimentalDecorators`, 6 in `emitDecoratorMetadata`, and of those
341 only one holds a specifier that either profile would erase — and on that one both profiles erase
it. The root is not representative of the tree's declarations. It is, on these six subjects,
sufficient for its erasure count, which is what the published bound needs and all it claims.

The hole is declared rather than closed: 45 leaves inherit through a package `extends`
(`@tsconfig/*`, resolved from `node_modules`), so their profile is read only as far as the leaf file
itself. That makes the 341 a **lower bound** on disagreement — and it cannot hide much: a hidden
profile can only move edges that some profile erases at all, which the table above bounds at 722 for
the entire cohort.

The two axes are independent, and `nest` proves it: `98,8 %` of its specifiers carry `.js` and it
resolves under `Node16` — the mirror is on, and coverage there is near one — yet only `5,1 %` of its
edges are type-only, and the emitter still erases 20,9 % of them. The `.js` share (a property of how
the subject writes) says nothing about `f` or about `g` (properties of its typing discipline), so
none of the three predicts another.

(An earlier version of this page said `1 247` of `3 674` = `33,9 %`; that count restricted itself to
`.js` specifiers and was hand-measured. `27,1 %` is a different universe — every relative specifier —
and the two are not compared. An even earlier version quoted `f = 0,2882` over four subjects as if it
were an ecosystem constant; that figure is now the four-subject sub-case of the table above, and the
falsifier it implied is the reason the last two rows exist.)

To see whether that moves the numbers, I ran my own crude detector on the same clone — a regex
resolver plus Tarjan, not the tool — over all edges and then over value-only edges:

| mis aristas | componentes cíclicas | módulos en ciclo |
|---|---|---|
| todas | 15 | 51 |
| sólo valor | **4** | **12** |

Those are **not** the tool's numbers: my resolver covers 2 736 edges where the tool covers 3 597, so
the two are not comparable in absolute terms and I am not publishing them as if they were. But the
direction is unambiguous: dropping type-only edges cuts cyclic components by roughly three quarters.

Which means the sentence `RIESGO_ESTRUCTURAL_ALTO` on all four TypeScript rows is a judgement over a
graph in which a third of the edges are not runtime edges. It may well be the right judgement — astro
does have value cycles, my crude pass finds 12 modules in them. But the verdict, as published, does
not distinguish "this code has a runtime cycle problem" from "this code declares a lot of types".

Both defects live in **`platino-scan 1.5.8`**, the version every row of that table pins. If you install
a later one, the thing to check is not whether the number changed but whether the row's `espejo_ts` can
still say `NO_MEDIDO`: as long as it can, the coverage is a statement about the reader.

## The one finding worth a human read

Of the 29 TypeScript candidates, one is not a fixture, not generated and not a test:
`packages/next/src/ssrPrepass.ts ⇄ packages/next/src/withTRPC.tsx` in `trpc/trpc@07180f3`. Two product
modules of a published package that import each other. A cycle of two is usually harmless at runtime
and expensive at bundling time — it decides which of the two is initialised first, and that is what the
`or 0`-class of findings and this one have in common: the code works, and the reason it works is not
written down.

Reproduce just that subject:

```bash
git clone -q --depth 1 https://github.com/trpc/trpc /tmp/trpc && \
uvx --from platino-scan==1.5.8 platino-scan /tmp/trpc --json \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["digest_sujeto"]); [print(h["causa"]) for h in d["hallazgos"] if "ssrPrepass" in h["archivo"]]'
```

The digest is the handle: `sha256:bc95ce4ee160c6…` today. If it changes, the tree changed and the row
is history — which is exactly what a dated measurement should do.

## The same partition, in a language that does not need a compiler

TypeScript needs two operators to answer *what runs*: the syntax (`import type`, `f`) and the emitter,
whose use-driven elision (`g`) no declaration predicts. CPython needs one. No importer elides an
`import` statement — `from __future__ import annotations` defers annotation *evaluation*, not the
import — so `g` is zero by construction in every subject, and the execution graph is decidable from
the AST alone: no compiler, no emit profile, no per-file config to walk. That is not a preference
about Python; it is why the same partition is *exact* here where over there it is a lower bound.

What Python has instead is **deferral**: an import inside a function body does not run when the module
is imported. A graph with no column for *when* an edge runs publishes `import + deferred + type` — the
`every edge` side of the pairs below — so it carries arcs that cannot fire on import, and with them
cycles. The partition is disjoint and decided syntactically:

> `E = E_import` ⊔ `E_deferred` ⊔ `E_type`

| sujeto | commit | aristas | import | deferred | type | d | t | ciclos | modulos | sin_resolver |
|---|---|---|---|---|---|---|---|---|---|---|
| `rich` | 3a109cc | 779 | 695 | 45 | 39 | 5,8 % | 5,0 % | 2->1 | 54->34 | 0 |
| `textual` | 5e5b7ef | 3 190 | 2 968 | 72 | 150 | 2,3 % | 4,7 % | 1->1 | 141->69 | 0 |
| `httpx` | e347fb5 | 124 | 115 | 2 | 7 | 1,6 % | 5,7 % | 2->0 | 17->0 | 0 |
| `fastapi` | 05e6df7 | 1 910 | 1 843 | 66 | 1 | 3,5 % | 0,1 % | 2->1 | 14->9 | 1 |
| `pydantic` | 6449f80 | 7 093 | 6 876 | 137 | 80 | 1,9 % | 1,1 % | 2->0 | 41->0 | 2 |
| `poetry` | 3cc663a | 1 501 | 992 | 106 | 403 | 7,1 % | 26,9 % | 4->0 | 67->0 | 0 |

`ciclos` and `modulos` are published as pairs — *with every edge → with import-time edges only* — and
never as a subtraction: thirteen components holding 334 modules become three holding 112 once deferred
and type edges are removed. `textual` is the sharpest case, 141 → 69: half the modules in its naive
cycles are there because an edge does not run when the module is imported.

The prediction registered before the run was that both classes be non-empty and that `d ∈ [0,02;
0,30]` and `t ∈ [0,02; 0,35]` in every subject. **H-P6-5 is REFUTADA on the `t` clause and holds on
`d`**: deferral stays between 1,6 % and 7,1 % in all six measurable subjects, but the type-guard share
runs from one edge in `fastapi` (0,1 %) through 1,1 % in `pydantic` to 26,9 % in `poetry` — a factor
of 512 on one partition. Same shape as `f`, same reason — *the partition is invariant, the share is
not.* `fastapi` guards almost nothing in-tree: across its four `TYPE_CHECKING` files, the only import
that resolves inside the tree is `fastapi/utils.py:22 → .routing`, and that one edge is the whole `t`.

### The codomain of `E_type`: what a type edge points at

`t` says how often a file hides an import behind `TYPE_CHECKING`; it says nothing about what that
import buys. If the modules only type edges reach were modules nothing executes, `t` would measure
reserved architecture, and a scanner could drop `TYPE_CHECKING` cycles by discarding their targets.
The test is one set difference over the same denominator as the `type` column:

> `T_only = { v : deg⁻(v) = 0 over E_import ∪ E_deferred }`
> `rho_reserva = |{ (u,v) ∈ E_type : v ∈ T_only }| / |E_type|`

A deferred edge counts as execution — it runs, on call — so only a destination with no executing edge
at all is reserved.

| sujeto | type | destinos | t_only | rho_reserva |
|---|---|---|---|---|
| `rich` | 39 | 13 | 0 | 0,0 % |
| `textual` | 150 | 65 | 17 | 11,3 % |
| `httpx` | 7 | 5 | 0 | 0,0 % |
| `fastapi` | 1 | 1 | 0 | 0,0 % |
| `pydantic` | 80 | 30 | 2 | 2,5 % |
| `poetry` | 403 | 50 | 3 | 36,0 % |

**`H-P6-6` is REFUTADA.** The registered prediction was `rho_reserva(poetry)` ≥ 80 % with a
`cota_error` of ±15 and the falsifier under 50 %; the measurement is 36,0 % over 403 type edges and 50
destinations, so the falsifier fires. Nearly two thirds of `poetry`'s type edges point at modules the
tree does execute: `t` measures *when a file imports* — its own convention — not *what exists only for
the checker*. The product consequence is negative and worth publishing: a filter that dropped
`TYPE_CHECKING` cycles by discarding reserved targets would have removed 3 of 50 modules in the worst
subject. Cycles through type edges are broken by class, not by codomain.

### The shape of that codomain: `t` is a shadow, not a property

A refuted hypothesis that names its own replacement is a measurement, not a dead end. If `rho_reserva`
is small because most type edges land on modules the tree does execute, the question that survives is
not *how many* destinations there are but *how the mass is distributed over them* — one sort over
counters the run already holds. **`H-P6-7`**, declared before firing: three destinations carry ≥ 50 %
of `poetry`'s type edges, falsifier under 25 %.

| sujeto | destino que más recibe | ocurrencias | de `E_type` | top-3 |
|---|---|---|---|---|
| `rich` | `rich.console` | 25 | 64,1 % | 74,4 % |
| `textual` | `textual.app` | 27 | 18,0 % | 40,7 % |
| `httpx` | `httpx._models` | 2 | 28,6 % | 71,4 % |
| `fastapi` | `fastapi.routing` | 1 | 100,0 % | 100,0 % |
| `pydantic` | `pydantic.fields` | 15 | 18,8 % | 36,2 % |
| `poetry` | `tests.types` | 143 | 35,5 % | 55,6 % |

**`H-P6-7` is CONFIRMADA**: 55,6 % over 403 edges and 50 destinations. The row that matters is not the
number but the name — the module `poetry` sends 143 type edges to is `tests/types.py`, a test fixture.
The 26,9 % in the partition table is to that extent a statement about poetry's *test* surface, and
dropping only those edges takes the column to 17,3 % (260 / 1 501): an arithmetic on two published
addends, not a re-measurement. The universe includes `tests/` by declaration, and narrowing it is a
different subject, not a better reading of this one. `httpx` and `fastapi` rest on 7 and 1 type edges —
their shares are arithmetic, not findings, and they are in the table so the reader can see that.

So the honest form of the column is a pair: the share *and* where it lands. `t` = 26,9 % pointing at
`tests.types` and `t` = 26,9 % pointing at a protocol package are not the same fact about a tree, and
the coupon alone cannot tell them apart. That is what the ranking buys.

### The origin side: `t` is a mixture, and its weight is the test tree

`H-P6-7` named where the type edges land. The remaining question is who sends them, and it has an
exact answer because every edge has exactly one origin. Split the file set on the *importing* path —
a `tests`/`test` directory at any level, or a name `conftest.py`, `test_*.py`, `*_test.py`:

> `V = V_prod` ⊔ `V_test`, so `E = E_prod` ⊔ `E_test`, and `t = type / aristas`

is the weighted mean of the two shares, with weight `sigma = origen_test / aristas`:

> `t = (1 − sigma) · t_prod + sigma · t_test`

The split is verified, not assumed: `origen_prod + origen_test = aristas` and `tipo_prod + tipo_test =
type` hold in all six subjects, so the identity above is checked against the run rather than asserted
about it. **`H-P6-8`**, sealed in the instrument before the cohort was touched: `t_test(poetry) >
t_prod(poetry) + 0,05` (falsifier `≤`), and `t_prod(poetry) < 0,20` (falsifier `> 0,25`).

| sujeto | origen_test | t | t_prod | t_test |
|---|---|---|---|---|
| `rich` | 24,8 % | 5,0 % | 6,7 % | 0,0 % |
| `textual` | 35,8 % | 4,7 % | 7,3 % | 0,0 % |
| `httpx` | 29,0 % | 5,7 % | 8,0 % | 0,0 % |
| `fastapi` | 65,3 % | 0,1 % | 0,1 % | 0,0 % |
| `pydantic` | 96,0 % | 1,1 % | 27,3 % | 0,0 % |
| `poetry` | 57,9 % | 26,9 % | 16,1 % | 34,6 % |

**`H-P6-8` is CONFIRMADA on both clauses**: `t_test(poetry)` = 34,6 % against `t_prod` = 16,1 %, and
`t_prod(poetry)` = 16,1 % under the 20 % ceiling. The consequence is not a correction of a digit; it is
a correction of the *ranking*. Ordered by `t`, `poetry` is first and `pydantic` fifth; ordered by
`t_prod`, `pydantic` is first and `poetry` second. `pydantic` publishes the smallest type share in the
table and carries the most type-dense core in it, because 96 % of its edges are test edges and its test
tree hides two of them; `poetry` publishes the largest share and it is the only subject whose test
tree is itself type-dense — 301 of its 403 type edges — which is the mechanism behind `tests.types`
sitting at the top of the previous table. A share published without `sigma` ranks subjects by how
type-dense their tests are, not by their code.

The partition does not narrow the spread: the range over the six subjects is 26,8 points for `t` and
27,1 for `t_prod`. It reorders it. A clause predicting that `t_prod` would compress the range by half
was dropped before the run for a reason that belongs on the page: it is the same claim as `C2` on a
different statistic, and two clauses asserting one thing are one test, not two. The range is published
here as a description with no band attached, and it is not offered as a prediction.

What the coefficient is not. `t_test = 0` in five of six subjects — exactly zero in four,
`pydantic`'s two edges rounding to 0,0 % — so `sigma` is identified by `poetry` alone: three numbers,
two degrees of freedom, and `V_test` is a route definition, not a semantic one, so a shipped `tests/`
helper would be counted as test code. Both are properties of the definition and they are in the
instrument where a reader can change them.


### The weight has a cheap proxy only where two densities agree (`H-P6-9`)

`sigma` is an edge share, so it needs the graph. Every tool that walks a tree can count files and
lines before it parses anything, and a scanner that could read `sigma` off those counts would know
from a listing whether the `t` it is about to report is about code or about tests. `H-P6-9` asks
whether that substitution exists, and it answers with an identity rather than a band.

Both proxies are node shares, exact by construction because the file set is split by the same route
rule that splits the edges, and counted over the indexed universe — the files the parser cannot read
included — so production plus tests sums to the total in every subject. The edge side is the parsed
subset instead, which is the gap declared below. Lines are counted as `\n` over the bytes already in
memory for `ast.parse`, so the second proxy costs no second read.

Write `e_test`, `e_prod` for the edges sent from each side, `n_test`, `n_prod` for the counted nodes,
`r = n_test / (n_test + n_prod)` and `alpha` for the ratio of the two internal import densities:

> `alpha = (e_test / n_test) / (e_prod / n_prod)`, so `sigma = r·alpha / (r·alpha + 1 − r)`

The proxy is therefore not approximately the weight: it *is* the weight up to `alpha`, and it is exact
if and only if the two densities are equal. Two consequences follow and both are measured, not
assumed. The deviation `sigma − r` vanishes with `alpha − 1`, so its **sign is the sign of `alpha − 1`**
and cannot be fixed in advance: under the file count `alpha` runs from 0,25 (`httpx`) to 1,55
(`fastapi`) and the six subjects split four under and two over; under the line count it runs from 0,40
to 5,95 and `rich` and `textual` cross to the over side. A clause on the direction of the error would
have been a guess about `alpha`, which is the very unknown the proxy was invented to avoid, and it was
dropped before the run.

Bands sealed before the cohort was touched. `C1`: `|sigma − r_lineas| ≤ 0,10` in every measurable
subject, falsifier `> 0,20`, dead band `(0,10; 0,20]`. `C2`: `max|sigma − r_lineas| ≤ max|sigma −
r_fich| − 0,02` over the cohort, falsifier `≥`, dead band `[max_fich − 0,02; max_fich)`.

| sujeto | sigma | r_lineas | r_fich | d_lineas | d_fich |
|---|---|---|---|---|---|
| `rich` | 24,8 % | 21,7 % | 31,6 % | 3,1 pp | 6,8 pp |
| `textual` | 35,8 % | 33,1 % | 41,6 % | 2,7 pp | 5,8 pp |
| `httpx` | 29,0 % | 50,3 % | 61,7 % | 21,2 pp | 32,6 pp |
| `fastapi` | 65,3 % | 73,6 % | 54,8 % | 8,3 pp | 10,5 pp |
| `pydantic` | 96,0 % | 80,0 % | 97,9 % | 16,0 pp | 1,9 pp |
| `poetry` | 57,9 % | 67,0 % | 57,3 % | 9,1 pp | 0,6 pp |

**`H-P6-9` is PARCIAL: the clauses do not fall together, and one of them is decided by a single
subject.** `C1` is REFUTADA by its own falsifier — `httpx` deviates 21,2 points on the line share
against a 20-point falsifier, with `pydantic` at 16,0 inside the dead band — and the identity says why:
`httpx` tests hold 61,7 % of the files and 50,3 % of the lines but send 29,0 % of the edges, because a
file under `tests/` averages 0,97 internal imports against 3,83 for a source file, `alpha` = 0,25.
`C2` is CONFIRMADA: the worst line deviation is 21,2 points against 32,6 for the file count, an
11,4-point improvement. It is confirmed by one subject's arithmetic, though, and that belongs next to
the verdict: drop `httpx` and the maxima are 16,0 for lines and 10,5 for files, so the file count wins.
A clause carried by the outlier it was sealed before is still carried by an outlier, and it is
published with that sentence attached or not at all.

What the cut does establish needed no band: **`sigma` reads the densities of the graph, not the sizes
of the tree**, so no count of nodes recovers it. The closest a free proxy comes over these six
subjects is 0,6 points — `poetry`, whose `alpha` over files is 1,02, which is the coincidence `C1`
hoped for and did not get — and the worst is 32,6. For a tool the proxy is a post-hoc consistency
check, never a substitute: a subject whose file share sits more than 20 points from its `sigma` has an
unusual density ratio and deserves a look, and the number is not published anywhere as the weight.

Two limits of the proxies, in the instrument where they can be changed. Lines are not statements — a
docstring-heavy test file raises `r_lineas` without carrying an edge, which is `pydantic` at 0,523 over
files and 5,952 over lines on the same tree. And the node counts include the files the parser could
not read while the edges cannot, a gap of 0 files at 3.14.8 that is printed with the run and would
have to be read as a correction on any other interpreter.

### What the pair `(t, sigma)` leaves of the core share

The mixture can be solved for the core share, and the solution is not a number but an interval,
because `t_test` is not one of the two published quantities:

> `t_prod ∈ [ max(0, (t − sigma) / (1 − sigma)), min(1, t / (1 − sigma)) ]`

Its width is what a reader of a published pair is entitled to, and it is not decoration: 0,0015 in
`fastapi` — `t` = 0,05 % under `sigma` = 65,3 %, so the pair pins the core at the sixth decimal —
against 0,6377 in `poetry`, where `sigma` = 57,9 % over a `t` of 26,9 % leaves the pair consistent
with a core share anywhere from 0 to 63,8 %. With a 5-point tolerance the pair determines the core in
1 of 6 subjects. The six measured `t_prod` fall inside their intervals, which checks the identity
against the run rather than asserting it.

The instrument has no use for this — it holds the edges, so `t_prod` is free — and the export is not
that a scanner should compute intervals. It is a rule about publication: **`(t, sigma)` is the minimum
form in which this measurement can be published, and where the width is large the pair is not a
reading of the core.** The reason is already on the page: the same `t` ordered the six subjects one
way and `t_prod` another (`H-P6-8`), and a reader holding `t` alone cannot tell which of the two they
are looking at until they know the width.

**The width is a function of the pair, not a third reading.** It looks like a quantity that needs the
edges, and it does not: with `sigma < 1` it is a closed form in the two published numbers, in four
regimes —

> `w = sigma / (1 − sigma)` if `t ≥ sigma` and `t ≤ 1 − sigma`; `w = (1 − t) / (1 − sigma)` if `t ≥ sigma`
> and `t > 1 − sigma`; `w = t / (1 − sigma)` if `t < sigma` and `t ≤ 1 − sigma`; `w = 1` if `t < sigma`
> and `t > 1 − sigma`.

All seven measured subjects fall in the third regime, and there the identity is not approximate: the
interval's floor clamps to 0, so the instrument computes `t / (1 − sigma)` on both sides of the
equality. The published widths are that expression — 0,001508 in `fastapi`, 0,066553 in `rich`,
0,087209 in `aiohttp`, 0,279720 in `pydantic`, 0,637658 in `poetry`. Publishing the width therefore adds
nothing a reader could not derive from the pair.

What it adds is the proof of what the pair cannot do:

> `w = 0` only when `sigma = 0`, or `t = 0`, or `t = 1`. For every subject with `0 < t < 1` and
> `sigma > 0` the pair leaves the core undetermined, by construction and not by tolerance.

Determination survives only in the corners where it is trivial: no test edges at all, and the core is
`t`; no typed edges at all; or nothing but typed edges. This retires the threshold this page published
in the last cut — "`t_prod` computed whenever the width exceeds 0,05, falsifier below 0,04" — as a rule
with no algebraic content behind it. In the regime that holds, the width is increasing in `t` for fixed
`sigma`, so the threshold separates subjects by how much typing they have and not by how uncertain the
pair is: it fires on six of seven and exempts the one whose core is 0,1 % type edges by measure. A pair
that is narrow because the subject does not type its core is not a pair that reads the subject.

So the export gets shorter and unconditional. **(t, sigma, t_prod), always**: `t` and `sigma` are the
protocol that makes two subjects comparable, `t_prod` is the reading, and the width is the receipt for
why the protocol is not the reading.

### A seventh subject, measured after the law was sealed (`H-P6-10`)

The six trees above are the material of the previous four cuts, and changing their number would move
every table already cited plus a verdict that is a function of the cohort. So the seventh subject is
measured apart from them: `aiohttp` pinned at `34cd9be` **before** its tree was cloned, in its own dated
capture, with the verdict read against the capture of the six and never against the working tree.

Bands sealed in the instrument with a synthetic bank and no data: `C1` `sigma < r_fich`, that is
`alpha < 1`, a direction that held in 4 of 6 and therefore had to be sealed with its own falsifier —
`sigma − r_fich > 1,0 pp`, dead band `(0; 1,0] pp`. `C2` the width of the interval on `t_prod` above
0,05, falsifier below 0,04, dead band `[0,04; 0,05]`. `C3` the seventh subject takes a different rank
by `t` and by `t_prod` inside the cohort of seven, falsifier the same rank — the question being whether
the non-injectivity found in `poetry` and `pydantic` survives a subject that did not produce it.

| sujeto | commit | aristas | tipo | sigma | r_fich | alpha | t | t_prod | ancho |
|---|---|---|---|---|---|---|---|---|---|
| `aiohttp` | `34cd9be` | 686 | 30 | 49,9 % | 48,5 % | 1,0534 | 4,4 % | 8,4 % | 0,0872 |

**`H-P6-10` is PARCIAL, and the clause that falls is the one about direction.** `C1` is REFUTADA by
its falsifier: `sigma` = 49,9 % against a file share of 48,5 %, a deviation of **+1,3 points** where the
gate admitted at most one. It is the first subject in seven where the count of files *under*predicts the
weight, and the algebra had already said it would be: `alpha` = 1,0534, the two densities 5,3 % apart.
Counting files misses `sigma` by 1,3 points and counting lines misses it by 21,4 — the opposite order
from the cohort, because `aiohttp` carries 71,2 % of its lines and only 49,9 % of its edges in the test
tree. `C2` of `H-P6-9` is a claim about maxima and it survives this subject — 0,2136 for lines against
0,3264 for files, still inside the 0,02 gate — but its *per-subject* reading does not survive at all.
The invariant was never the count: it is `alpha`.

`C2` is CONFIRMADA and it is the expensive one. The pair leaves `t_prod` in **[0; 8,72 %]**, and the
core actually measured is 8,43 %, sitting against the ceiling of its own interval: for this subject the
pair says nothing that a scanner could use, and the width is larger than the core share it is supposed
to bound. `C3` is CONFIRMADA with room: `aiohttp` ranks **5th by `t`** (4,4 %, behind `poetry`, `httpx`,
`rich` and `textual`) and **3rd by `t_prod`** (8,4 %, behind `pydantic` and `poetry`). A reader holding
`t` alone would file it among the least typed trees on the page; its core is the third most typed.

The mixture law gets a third witness here, and the cleanest one. `sigma` = 49,9 % and `t_test` = 0,29 %
— one type edge in 342, because `aiohttp`'s tests barely import `TYPE_CHECKING` at all — so
`t = 0,501·8,43 % + 0,499·0,29 %` reproduces the published 4,37 %. Publishing `t` alone halves the
coupling of that core, a factor of 1,93, and the halving is not noise: it is the weight of a test tree
that is half the graph by edges and empty of type imports.

What survives the cut is the part that was algebra and not induction. The identity `sigma =
r·alpha / (r·alpha + 1 − r)` reproduces the measured 0,498542 from `r` = 84/173 and `alpha` = 1,0534 on
a tree that took no part in forming it — computed on the integers, not on the rounded cells of the
table — and the sign lemma holds in all 14 subject-proxy cases now measured. The export to a scanner is
therefore narrower than it looked last cut and harder: **(t, sigma, t_prod), always, and no count of
nodes published as the weight** — because the count's error has a sign, the sign is `alpha − 1`, and
`alpha` exceeds 1 in three of these seven subjects.

### The shape of the core, and the file list it buys (`H-P6-11`)

`t_prod` says how much of the core is type coupling. It does not say where. Two cores can carry the same
`t_prod` with that mass on two module-contracts or spread over sixty, and only the first turns a
diagnosis into an instruction somebody can execute — "harden these six files", not "reduce type
coupling". So the fourth coordinate is the shape: the weight of type edges that both leave and arrive
inside the production tree, counted by destination module, and the smallest number of those modules
that covers half of it.

Edges touching the test tree are excluded, which is `H-P6-8`'s partition applied to the spine: a test
importing a core type measures the harness, not the core's coupling.

Two clauses, sealed in the instrument with a synthetic bank before the cohort was read, each per subject
and not on a cohort maximum (`H-P6-10` measured that a maximum hides 20-point inversions):

- **`C1`, budget** — the half-coverage set is at most 20 % of the core's modules, in every subject.
  Falsifier above 40 %; dead band `(20; 40] %`.
- **`C2`, specificity** — covering half the total coupling never costs fewer modules than covering half
  of the type coupling, in every subject. Falsifier `todas < tipo`, which would be a type graph more
  diffuse than the graph containing it, and would leave nothing to harden.

Fewer than three cores with a measurable spine is `NO_MEDIDO`: concentration over two subjects is an
anecdote.

| sujeto | t_prod | nucleo | destinos | tipo | mitad | mitad/nucleo | todas | todas/nucleo |
|---|---|---|---|---|---|---|---|---|
| `rich` | 6,7 % | 145 | 13 | 39 | 1 | 0,7 % | 8 | 5,5 % |
| `textual` | 7,3 % | 576 | 65 | 150 | 6 | 1,0 % | 6 | 1,0 % |
| `httpx` | 8,0 % | 23 | 5 | 7 | 2 | 8,7 % | 5 | 21,7 % |
| `fastapi` | 0,1 % | 557 | 1 | 1 | 1 | 0,2 % | 1 | 0,2 % |
| `pydantic` | 27,3 % | 68 | 28 | 78 | 6 | 8,8 % | 11 | 16,2 % |
| `poetry` | 16,1 % | 193 | 35 | 102 | 5 | 2,6 % | 22 | 11,4 % |
| `aiohttp` | 8,4 % | 89 | 15 | 29 | 5 | 5,6 % | 11 | 12,4 % |

**`H-P6-11` is CONFIRMADA on 7 of 7** — the six cohort trees plus the seventh subject measured apart, so
`aiohttp` takes part as material that did not produce the hypothesis. The worst budget is `pydantic` at
0,44× its ceiling: 6 modules of 68 cover half of the 78 type edges its core receives, against the 20 % the
clause allowed, and there the concentration is not a hypothesis — `pydantic.fields` alone takes 15 of the
78. `rich` covers its half with one file (`rich/console.py`, 25 of 39); `httpx` with 2 of 23; `textual`
with 6 of 576. `C2` holds 7 of 7, and in `textual` with equality, 6 against 6: its type spine and its
whole coupling are equally concentrated, which is the case where the file list is the same either way.

One subject passes vacuously and its own column says so. `fastapi`'s core takes a single type edge, in
`fastapi.routing`, over a nucleus of 557 modules: `t_prod` = 0,1 %, one destination, one module to cover
it. A budget of 0,2 % is not a spine; it is a tree that does not type its core. That is the declared
limit of `C1`, and the reason `t_prod` stays the first coordinate of the export: the budget divides by
the size of the core, so a core with no type coupling satisfies it for free.

**What the fourth coordinate buys, in a currency the earlier three did not move.** `httpx` and `textual`
sit 0,7 points apart on core share (8,0 % and 7,3 %) and 8,3× apart on budget (8,7 % of 23 modules
against 1,0 % of 576). No earlier coordinate separates them: not `t` (5,6 % against 4,7 %), not the width
(0,0795 against 0,0733), not `t_prod`. A `httpx` customer is told to harden 2 files of 23; a `textual`
customer, 6 of 576 — and the two instructions are of different kinds: two module-contracts cover a fifth
of a small graph, against six to cover a hundredth of a large one. That is the step from a figure to a
work order, and it is the only one of the four coordinates that names files.

### Who can produce that list (`H-P6-12`)

A work order is worth what it costs to produce. The list above is bought with a pass that resolves
annotations; a scanner that only parses imports is far cheaper and reaches every tree. The question that
prices the product is therefore not how concentrated the spine is but whether the cheaper reader can
name the same files: if the graph CPython actually executes already heads towards them, the annotation
pass refines the order of a list anyone can produce; if it does not, the list exists only under type
resolution, and that gap is the instrument's whole moat.

Two sets, both integer-defined and both read from `medicion_espina.json` without opening a tree.
`C_type` is the smallest prefix of the type spine's destination modules, ordered by descending weight
and then by name, that covers half the spine's mass. `C_run` is the same construction over the `import`
phase alone — the edges CPython executes, with `TYPE_CHECKING` folded to `False` — so it is exactly what
a reader that never resolves an annotation can see. Two clauses, sealed before the cohort was read:

- **`C1`, recovery** — `4·|C_type ∩ C_run| ≥ 3·|C_type|` in every subject. Falsifier `2·|∩| < |C_type|`,
  under half; dead band `[1/2; 3/4)`.
- **`C2`, centre of gravity** — the destination that carries the most runtime mass belongs to `C_type`.
  A set that recovers the tail of the list while missing the module everyone loads has not recovered it.

| sujeto | lista | prefijo | cargados | cabeza de ejecucion | dentro |
|---|---|---|---|---|---|
| `rich` | 1 | 1 | 1 | `rich.console` | si |
| `textual` | 6 | 1 | 6 | `textual.app` | si |
| `httpx` | 2 | 2 | 2 | `httpx._types` | no |
| `fastapi` | 1 | 0 | 1 | `fastapi` | no |
| `pydantic` | 6 | 3 | 6 | `pydantic.errors` | no |
| `poetry` | 5 | 2 | 5 | `poetry.utils.helpers` | no |
| `aiohttp` | 5 | 0 | 5 | `aiohttp.helpers` | no |

**`H-P6-12` is REFUTADA, and it falls on both clauses.** `C1` by its falsifier: in `textual` the
executed graph names 1 of the 6 files the spine buys, and across the seven cores the recovery is 9 of 26
modules — 34,6 %. Three subjects recover nothing of their list (`aiohttp` 0 of 5, `fastapi` 0 of 1) and
`poetry` keeps 2 of 5. `C2` by its falsifier in 5 of 7 cores: in `httpx` the module CPython loads most is
`httpx._types`, 12 edges, and the type spine is `httpx._models` — the file everyone imports at runtime is
not the file whose signature everyone cites. Only `rich` (`rich.console`) and `textual` (`textual.app`)
put the two centres on the same module, and both are frameworks whose hub is a single central file.

The reason is not that the files are absent, and this is the part worth publishing. **All 26 spine modules
load at runtime: 26 of 26.** The list is not missing from the executed graph; it is displaced inside it.
`C` is the prefix of a ranking, a function of the weight vector and not of the set of modules, so it
cannot survive a change of weights: folding the type edges into the executed ones re-weights every
destination, and a tree where `aiohttp.web_app` heads the type spine is a tree where `aiohttp.helpers`
heads the executed one. The same non-injectivity was measured one level up, between `t` and `t_prod` on
`poetry` and `pydantic`, and again between `sigma` and the count of files: a projection that changes
weights does not preserve order, and a published top-N is an order. Every ranking on this page that goes
out without saying which phases it folded is a different object from the one next to it.

What that leaves for a scanner is a split by verb, and it is the export to `platino-scan`:

- **Propose** the list — needs annotation resolution. 9 of 26 modules recovered is not a shortcut; a
  runtime-only reader that published these six files for `textual` would name one of them.
- **Verify** the list — runtime is enough. Given a spine, the executed graph answers whether each file
  actually loads, and here every one of the 26 does, so no module of the budget is spent on a file that
  never runs.

### What the fee buys, and what the cheap reader cannot price (`H-P6-13`)

The section above left one verb unpriced: *verify* is runtime-sufficient, *propose* is not — but how much
of the type mass the cheap reader holds was never a measurement, it was a hope. The cut proposed for this
section was to compare the half-coverage prefix over `import ∪ deferred` against `C_type`. It is retired
before measuring, and by algebra rather than by trial: `H-P6-12` already measured that all 26 spine modules
load at runtime, so the spine's *set* lies entirely inside the executing graph. Unioning the deferred
phase adds no destination to `C_type`; it can only re-weight the ranking. What the proposed cut asks is
therefore whether a prefix survives a change of weights — exactly what the previous section refuted.
Measuring it would have been the same defect as verifying an identity and publishing it as a hypothesis.

Replacing a question about order with a question about mass gives a coordinate that does not depend on the
weight vector at all. Two clauses, both integer comparisons, both sealed before the run, both read from
`medicion_espina.json` with no tree opened and no clone fetched:

- **`C1`, coverage** — `4·dentro ≥ 3·masa` in every measured subject, where `dentro` is the type mass whose
  destination appears in the executing graph (`import ∪ deferred`, the most favourable reading for a cheap
  reader). Falsifier `2·dentro < masa`; dead band `[1/2; 3/4)`.
- **`C2`, budget** — the count `k*` of core modules the runtime ranking needs to cover three quarters of the
  *reachable* mass satisfies `5·k* ≤ nucleo`. Falsifier `2·k* > nucleo`; dead band `(nucleo/5; nucleo/2]`.
  The denominator is the reachable mass and not the total, so that `C1` cannot decide `C2`.

| sujeto | masa de tipo | en el grafo | presupuesto 3/4 | nucleo | parte |
|---|---|---|---|---|---|
| `rich` | 39 | 39 | 5 | 145 | 3,4 % |
| `textual` | 150 | 132 | 53 | 576 | 9,2 % |
| `httpx` | 7 | 6 | 7 | 23 | 30,4 % |
| `fastapi` | 1 | 1 | 9 | 557 | 1,6 % |
| `pydantic` | 78 | 75 | 26 | 68 | 38,2 % |
| `poetry` | 102 | 102 | 59 | 193 | 30,6 % |
| `aiohttp` | 29 | 29 | 42 | 89 | 47,2 % |

**`H-P6-13` is PARCIAL: one half is confirmed, the other lands in its dead band.** `C1` holds 7 of 7, and
by a wide margin: 384 of the 406 type edges the seven cores receive have their destination in a graph
CPython executes, 94,6 %, with the worst case `httpx` at 6 of 7. Only 22 edges of 406 live in no executing
graph at all — 18 of them in `textual`, 3 in `pydantic`, 1 in `httpx`. So the *magnitude* of type coupling
is nearly free to observe: a reader that never resolves an annotation still counts 95 % of it.

`C2` does not hold as a commitment. Four of the seven cores fall in the dead band, from `httpx` at 7 of 23
modules (30,4 %) to `aiohttp` at 42 of 89 (47,2 %), which misses the falsifier by 3 modules. The seven
budgets span 1,6 % to 47,2 % of the core — a factor of 29 — and that span is the finding: **the magnitude
of the spine is cheap and the address of the spine is not.** The cheap reader can tell a customer *how
much* type coupling they carry almost for free; it cannot tell them *where to file the fix* without a
price that varies twenty-ninefold by tree, and the one thing it cannot price at all is the annotation-only
remainder, which it is not even able to see.

`fastapi` shows the second effect in one row: its core receives a single type edge, and covering three
quarters of one edge still costs 9 of 557 modules, because the destination sits 9th in the runtime
ranking. A mass of 1 does not make the address short.

The export to `platino-scan` follows from the two clauses and is a pair, never a member of it:

- **Publish `(dentro/masa, k*·5/nucleo)` together.** The first says whether the runtime graph contains the
  mass; the second says what it costs to reach it. Published alone, `k*` reads as a property of the tree
  when it is a property of the ranking, and `dentro` reads as free when it is free only where it is large.
- **Never quote a fixed fraction of the core.** "Harden the expensive fifth" is false for `aiohttp`
  (47,2 %) and vacuous for `fastapi` (1,6 %). The budget is a per-tree measurement, and this table is the
  proof that it cannot be interpolated.
- **Say which graph.** `import` alone is what executes on module load; `import ∪ deferred` is what executes
  at all. `H-P6-12` measures the first, this section the second, and a reader that folds the two measures
  neither.

### The ladder of readers, and which rung a tree needs (`H-P6-14`)

The previous section priced the spine, not the reader. It leaves one question that decides the offer:
given a tree, **which reader does it take to find the spine at all?** The cut sealed before this run
fixes the objective first — nine tenths of `Σ`, the total type mass the core receives — and keeps it
fixed across three rungs, because a bar that rises with the rung makes each rung a different question
with the same name:

- **rung 1 — `import`.** The graph a reader sees with `TYPE_CHECKING` folded to `False`: what CPython
  imports on module load.
- **rung 2 — `import ∪ deferred`.** Adds the imports inside function bodies, which run only when the
  function is called. Still syntax: no annotation is resolved.
- **rung 3 — annotations.** The type graph itself, `E_type`, which is what the spine actually is.

`k_r` is the number of core modules each rung's ranking needs to carry `⌈9/10 · Σ⌉`. `None` is
**INACCESIBLE** and it is not a large number: the rung cannot reach the objective at any count, because
the destinations it names do not carry that mass. The residue counts the destinations that carry type
mass and that no syntactic rung sees — the annotation resolver's invoice, in directions rather than
edges. Percentages below are of the core module count, so they are comparable with the budget column of
the previous section; two clauses, sealed before the cohort was read:

- **`C1`, sufficiency of rung 1** — rung 1 reaches nine tenths of `Σ` in at least three quarters of the
  measured subjects (`4·|ciegos| ≤ n`). Falsifier: more than half INACCESIBLE (`2·|ciegos| > n`) — there
  folding the deferred phase stops being an optimisation and the cheap reader is not a product. Dead
  band: more than a quarter and up to a half.
- **`C2`, thin residue** — in every subject with a residue, `10·|R| ≤ nucleo`. Falsifier `5·|R| > nucleo`:
  the resolver buys more than a fifth of the core's files and its price is not an instrument but a
  campaign. Dead band `10·|R| > nucleo ≥ 5·|R|`.

| sujeto | `Σ` | rung 1 (`import`) | rung 2 (∪ deferred) | rung 3 (annotations) | residue | core | rung needed |
|---|---|---|---|---|---|---|---|
| `rich` | 39 | 70 (48,3 %) | 41 (28,3 %) | 10 (6,9 %) | 0 | 145 | 1 |
| `textual` | 150 | inaccesible | inaccesible | 50 (8,7 %) | 18 | 576 | 3 |
| `httpx` | 7 | inaccesible | inaccesible | 5 (21,7 %) | 1 | 23 | 3 |
| `fastapi` | 1 | 9 (1,6 %) | 9 (1,6 %) | 1 (0,2 %) | 0 | 557 | 1 |
| `pydantic` | 78 | inaccesible | 45 (66,2 %) | 21 (30,9 %) | 3 | 68 | 2 |
| `poetry` | 102 | 111 (57,5 %) | 121 (62,7 %) | 25 (13,0 %) | 0 | 193 | 1 |
| `aiohttp` | 29 | 45 (50,6 %) | 45 (50,6 %) | 13 (14,6 %) | 0 | 89 | 1 |

**`H-P6-14` is PARCIAL: `C2` confirmed, `C1` in its dead band.** The residue stays under a tenth of the
core in each of the three trees that have one — 22 directions in total, the worst `textual` at 18 of 576
modules, 3,1 % — so the annotation resolver is a thin layer over a mass that is otherwise visible. But
rung 1 is INACCESIBLE in 3 of 7 trees (42,9 %): more than the quarter that would have confirmed it, not
enough to reach the half that would have refuted it. `textual` shows why INACCESIBLE is a different
object from *expensive*: its `import` graph reaches 132 of the 150 type edges — 88 % — and the clause
asks for 90 %, so no count of modules closes the gap. The reader is not short of files; it is short of
mass.

That band is not a weak result, it is the answer to the question the section asked, and it splits the
offer in two. In **4 of 7** trees the cheap `import` reader finds the spine and the deeper rungs are
optimisations — cheaper in `rich` (70 → 41) and the only way through in `pydantic` (inaccesible → 45) —
while in **3 of 7** no syntactic reader finds it at all and the annotation resolver is the entry price,
not an upgrade. A vendor that sold one reader would be wrong about three trees in seven, and wrong in
opposite directions.

**The monotonicity lemma was refuted by the instrument, and the refutation is published as measurement.**
The cut went in carrying a lemma that looked like algebra: since `D_import ⊆ D_import ∪ deferred`, every
module's weight can only grow, so the union could not need more modules. It is a theorem only if a rung
orders by one vector and accumulates the same one. Ours orders by the mass that **executes** and
accumulates the mass of **type**. `poetry` is the counterexample: rung 1 needs 111 modules and rung 2
needs 121. At the same cut of 111 modules the `import` prefix holds 98 type edges and the union prefix
holds 88; the union swaps out ten destinations carrying 13 edges — 12 of them the single module
`poetry.poetry` — and swaps in ten carrying 3. One module's demotion moves ten ranks. The lemma is
retracted as announced truth, and the correction is printed inside the verdict with the tree that
inverts it rather than in a footnote.

Two other things this section must not let a reader conflate:

- **Two budgets are called `k`.** `k*` (previous section) covers three quarters of the mass its own reader
  can *reach*, so its bar moves with the reader. `k_r` here covers nine tenths of the *total*, the same
  bar on every rung. Fixing the objective is what makes the rungs comparable; it is not what orders
  them — the order is published, measured, and `poetry` is where it inverts.
- **This is Python resolution.** `sys.path`, `__init__.py`, relative imports. A TypeScript monorepo
  resolves through `exports`, `paths` and `node_modules`, and these numbers do not describe it; that
  audit needs the package-resolution instrument. The boundary is stated because a result read outside
  its universe is a point of blindness wearing the shape of a result.

The measurement is available to the reader it is sold to, in one command and with no network: `python3
tools/fase_py.py --sujeto mio=RUTA --escalera` partitions a local tree with the same grammar and prints
the three rungs, the residue and the reader that tree needs. The decision rule the table supports is the
one a buyer can act on: if rung 1 reaches, the cheap reader prices the spine; if it is INACCESIBLE, the
annotation resolver is not an option to weigh, it is the first line of the work order.

### What it costs not to separate the phase (`H-P6-15`)

The ladder leaves an offer hanging: if rung 3 is the one that names the spine, why not sell one reader that
sees everything and skip the ladder? This cut was assigned to answer a different question — split the
22-edge residue into *lexical aliases* and *inference* — and the instrument retired it before it was
measured, for the same reason the monotonicity lemma fell: **every edge this instrument counts is born in an
`import` or a `from … import` statement**, and its class is decided by a guard (`type`) or by a function
body (`deferred`). No annotation is ever resolved, so a name that appears only in an annotation produces no
edge at all. `R_inference` is empty by construction, `R_alias` is the whole residue, and the "accessibility
rescue" clause that came with the assignment is a theorem, not a measurement: the union of the three phases
contains `E_type`, therefore its coverage is `Σ/Σ = 1`, therefore it is accessible at every count > 0. Both
clauses were dropped, and the third such algebraic retirement in this lineage is published as such.

What survives is falsifiable and is not algebra: **the set the blind reader sees is bigger, and that says
nothing about its invoice.** A reader that ranks modules by the union of the three phases and accumulates
type mass orders by `e(v) + t(v)` and accumulates `t(v)`. Per module the weight only grows; the *permutation*
is a different one, and a different permutation can need more modules for the same bar. `k_∪ ≥ k₃` is not
provable — with a constant `e` the orders coincide — so it is measured against the same fixed objective,
nine tenths of `Σ`:

- **`C1`, separating the phase pays** — the blind reader needs strictly more core modules than rung 3 in
  every measured subject (`k_∪ > k₃`). Falsifier: two or more subjects where it needs no more — there the
  order does not separate and the instrument is selling a preference. Dead band: exactly one.
- **`C2`, the residue does not pay for itself** — in every subject with a residue, `4·Σ_R ≤ Σ`. Falsifier
  `2·Σ_R > Σ`: the mass no syntactic reader sees is more than half the spine and the cheap readers are a
  decoy. Dead band `Σ/4 < Σ_R ≤ Σ/2`.

| tree | `Σ` | rung 3 (`k₃`) | blind reader (`k_∪`) | factor | residue (`Σ_R`) | core |
|---|---|---|---|---|---|---|
| `rich` | 39 | 10 | 34 | 3,40× | 0 | 145 |
| `textual` | 150 | 50 | 204 | 4,08× | 18 | 576 |
| `httpx` | 7 | 5 | 16 | 3,20× | 1 | 23 |
| `fastapi` | 1 | 1 | 7 | 7,00× | 0 | 557 |
| `pydantic` | 78 | 21 | 32 | 1,52× | 3 | 68 |
| `poetry` | 102 | 25 | 48 | 1,92× | 0 | 193 |
| `aiohttp` | 29 | 13 | 38 | 2,92× | 0 | 89 |

**`H-P6-15` is CONFIRMED on both clauses, and its window is declared: this is a re-reading.** The capture
predates the clause and the clauses were fixed inside the instrument before this page was written, but the
cohort had already been read once for the ladder, so this is not an out-of-sample prediction and is not
presented as one. What makes it refutable is the bench, not the timing: the verdict's two falsifiers and
both dead bands are exercised on synthetic trees that must flip it (`p615-c1-falsador`,
`p615-c1-banda`, `p615-c2-falsador`), so a claim that could never come out false is not what is being
published. `C1` holds 7 of 7 — the factor runs from 1,52× in `pydantic` to 7,00× in `fastapi` — and `C2`
holds where there is a residue to pay for. The cheapest tree in the table is also where the factor is
worst: `fastapi` has one edge of type mass in 557 core modules, so both readers reach the bar immediately
and the blind one pays six extra modules for a graph it does not need. That is the honest shape of the
result: **the blind reader buys coverage it already had, and pays in directions.**

The commercial reading follows from the two tables and needs no new number. The magnitude is cheap to know —
rung 1 sees 94,6 % of the type mass — but the domicile is what gets bought, and it moves 29× across the
cohort. The level a tree is billed at is a function of its measured reader and its core, not of its size:

- **level 1 — free self-diagnosis.** Rung 1 reaches the bar and the prefix it needs is at most a fifth of
  the core (`5·k₁ ≤ core`): `fastapi` (9 of 557). The answer is a list of files, not a project.
- **level 2 — static coupling audit.** Rung 1 does not reach, but the rung that does stays inside that
  fifth: none of the seven today, and that is a measurement, not a hole in the offer.
- **level 3 — deep work order.** Either the only reader that reaches is the annotation resolver, or the
  prefix it takes names more than a fifth of the core: `rich` (70 of 145), `textual` (50 of 576), `httpx`
  (5 of 23), `pydantic` (45 of 68), `poetry` (111 of 193), `aiohttp` (45 of 89). Six of seven trees here are
  not a diagnosis to read; they are a work order to place, and three of them have no cheap reader at any
  price.

The rung and the level are two different objects and the page will not let them collapse: `rich` needs rung
1 (the cheap reader reaches the bar) and is billed at level 3 (it reaches it by naming half the core). One
of them is a capability, the other a cost.

The instrument is now installable without cloning, and the entry point is the one this page prints:

```
uvx --from git+https://github.com/alexisromtz-lab/alexisromtz-lab fase-py --sujeto mio=RUTA --escalera --ciego
```

`--escalera` prints the three rungs, the residue and the reader a tree needs; `--ciego` prints this
section's table and the level. No third-party dependency is installed — the manifest declares `dependencies
= []` and a floor measured, not guessed: the report comes out byte for byte identical under CPython 3.9.6
and 3.14.8, so the floor is `>=3.9`.

`RUTA` is the import root, not the package inside it: point it at the directory that contains the package.
An `__init__.py` sitting at the root *is* the root, so it is not indexed as a module inside itself, and its
imports never enter the universe. That is a convention, and it used to be a silent one; the instrument now
warns on stderr when it sees that shape, because a denominator that shrinks without saying so invalidates
every quotient on this page at once. The Python/TypeScript boundary declared above holds word for word for
this section: `sys.path` resolution is the universe, and a monorepo resolved through `exports`, `paths` and
`node_modules` is not described by any number on this page.

### Declared limits, each with its reader

Resolution coverage is read as the ratio it is — `1 −
sin_resolver / aristas` — and not printed, because a ratio copied next to its own two addends is the
figure that goes stale first: it exiled `poetry` at 0,798 on a page whose table already carried the
380 and the 1 501 that produce it. Anything below 0,9 puts a subject out of the verdict, and the run
says so.

The exile was the instrument's defect, not the subject's: 380 of `poetry`'s imports name
`poetry.core.*`, and none of them can live in that tree — `poetry/core/` does not exist, and the code
that answers is the separate `poetry-core` distribution sharing the namespace. A ratio over the index
cannot tell a module the index lost from a module that was never here. The test is made on the
filesystem instead: a dotted name can live in the tree only if every interior prefix exists on disk,
so an absent `poetry/core/` makes those 380 external, like `import os`, and their mass is published as
`externos_por_prefijo` rather than absorbed. Disk and not index on purpose — a pruned file (`.venv`,
`build`) does exist, and absolving it would be a zero that is not a zero.

What survives that test is a real hole: three edges in 14 597 (0,02 %) — the vendored
`pydantic_core/__init__.py` importing its compiled `._pydantic_core`, and two mypy fixtures importing a
module they invent. One more shape adds a destination without being a hole: `from . import X` where
`X` is an attribute and not a submodule resolves to the package, because that is what the import
statement binds — 209 edges in `pydantic` and `rich` that a name-based resolver drops from the graph,
and with them from every denominator on this page.

The parser's grammar is part of the universe — with CPython 3.9 these six trees silently lose six
files of `pydantic`, among them `_internal/_generics.py` (45 edges), and one of `poetry` (5 edges);
the table above is 3.14.8 with zero unreadable files, and the count of unreadable files is printed
next to the run. A guard that cannot be folded (`if TYPE_CHECKING or x:`) is counted as an import —
the direction that hides no cycle — and published as `guardas_indecisas`, which counts type guards
and not every `if` in the subject.

Reproduce, at the commits above, pinned inside the tool:

```bash
git clone -q --depth 1 https://github.com/alexisromtz-lab/alexisromtz-lab /tmp/vin && \
python3 -B /tmp/vin/tools/fase_py.py --cache ~/.cache/fase-py/clones \
  --t-por-origen --por-destino --proxy-sigma && \
python3 -B /tmp/vin/tools/fase_py.py --h-p6-10 /tmp/vin/medicion_fase.json \
  --cache ~/.cache/fase-py/clones && \
python3 -B /tmp/vin/tools/fase_py.py --espina /tmp/vin/medicion_fase.json \
  --cache ~/.cache/fase-py/clones && \
python3 -B /tmp/vin/tools/fase_py.py --informe /tmp/vin/INFORME_FASE_PY.md
```

Every table above is read from one dated capture rather than retyped, which is what keeps a row from
drifting away from its instrument: `--captura medicion_fase.json` writes the six rows with the
timestamp, the interpreter and the argv that produced them, and `tests/test_fase_py.py` fails when a
number here and a number there disagree. A reader who trusts neither can read the JSON and skip both.
The seventh subject has its own capture for the same reason: `medicion_oos.json` is written by the run
that clones it and **read before cloning** on the next one, so an out-of-sample row costs no network to
re-verify — and a pin that moves invalidates the stored row instead of silently reusing it. The spine
table has a third: `medicion_espina.json` carries the weight of every destination module, so the file
list under it is recomputed offline, and the run reuses its rows while all seven pins stand.

Those three captures also compose a fourth artefact, `INFORME_FASE_PY.md`, which is the coordinates of
the seven subjects collected by name — `t`, `sigma`, `t_prod`, the width, the size of the
core, the type destinations, the mass they receive, the half-coverage list, how much of it the
executed graph recovers, how much of the mass executes and what three quarters of it costs in modules —
followed by the three verdicts verbatim from the instrument. It reads no tree and
touches no network: `--informe` loads the same three JSON files, so regenerating it costs milliseconds and
refuting it costs one command, `cmp INFORME_FASE_PY.md` against a fresh run. It carries no generation
date on purpose — the dated fact is each capture's `medido_en` — which is what makes it byte-reproducible.

## What the reader cannot tell you

`ceros-implicitos --json` publishes no digest, so its five rows have no handle beyond the commit. That
is a gap in that instrument's JSON surface, not in this table: the commit *is* the subject, and
`--depth 1` at a declared commit is enough for anyone to reproduce the row. A digest would make the
row self-verifying without trusting the clone; the column stays empty rather than filled with a number
I would have to compute elsewhere and call the instrument's.
