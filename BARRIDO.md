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


### Declared limits, each with its reader Resolution coverage is read as the ratio it is — `1 −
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
  --t-por-origen --por-destino
```

Both tables above are read from one dated capture rather than retyped, which is what keeps a row from
drifting away from its instrument: `--captura medicion_fase.json` writes the six rows with the
timestamp, the interpreter and the argv that produced them, and `tests/test_fase_py.py` fails when a
number here and a number there disagree. A reader who trusts neither can read the JSON and skip both.

## What the reader cannot tell you

`ceros-implicitos --json` publishes no digest, so its five rows have no handle beyond the commit. That
is a gap in that instrument's JSON surface, not in this table: the commit *is* the subject, and
`--depth 1` at a declared commit is enough for anyone to reproduce the row. A digest would make the
row self-verifying without trusting the clone; the column stays empty rather than filled with a number
I would have to compute elsewhere and call the instrument's.
