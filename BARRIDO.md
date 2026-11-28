<!-- HUELLA-BARRIDO-PUBLICO-20261128 -->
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

| sujeto | imports relativos | con especificador `.js` | cobertura que reportó el instrumento |
|---|---|---|---|
| `withastro/astro` | 4996 | **3988 (79,8 %)** | 0.1929 |
| `TanStack/query` | 2410 | 238 (9,9 %) | 0.8161 |
| `trpc/trpc` | 2306 | 28 (1,2 %) | 0.8868 |
| `honojs/hono` | 1062 | **0 (0,0 %)** | 0.9822 |

The three subjects with 0–10 % `.js` specifiers are the three that resolve 82–98 % of their edges; the
one with 79,8 % is the one that resolves 19 %. On astro's numbers alone, `3980` of `4931` edges
unresolved is **80,7 %** against **79,8 %** of imports carrying a `.js` suffix — the two masses coincide
to within nine tenths of a point, and the two counts are independently defined, so this is a
correspondence and not an identity.

So `cobertura_resolucion: 0.1929` is not a property of astro. It is a property of a reader that said
`false` where it should have said `NO_MEDIDO`. The regenerated table contains its own control:
`TanStack/query` prints `espejo off (Bundler)` — the reader *did* find a mode in its config, so
`off` there is a measurement of the subject — while `trpc`, `hono` and `astro` print `espejo NO_MEDIDO`,
because nothing was read. Before this column existed the four rows were indistinguishable.

Three consequences, in order of how much they cost:

1. **`espejo_ts: false` does not distinguish two different states**: *the subject writes no `.js`
   specifiers* (hono — a fact about the subject) from *the mode lives in a config I did not read*
   (astro — a fact about the reader). The first is a measurement; the second is a `NO_MEDIDO` wearing
   the clothes of a measurement. The row now prints `espejo NO_MEDIDO` when no mode was read.
2. **The coverage does not condition the verdict.** `1` cycle over a fifth of a graph and `19` over
   nine tenths of one carry the same string.
3. **The fix belongs to the package's lane, not to this page.** Following `extends` when reading
   `moduleResolution` — the same way `paths` already admits it does not follow it — and publishing
   `NO_MEDIDO` instead of `false` when nothing was read. Written here, not applied here: a measurement
   that quietly repairs its subject stops measuring.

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

## What the reader cannot tell you

`ceros-implicitos --json` publishes no digest, so its five rows have no handle beyond the commit. That
is a gap in that instrument's JSON surface, not in this table: the commit *is* the subject, and
`--depth 1` at a declared commit is enough for anyone to reproduce the row. A digest would make the
row self-verifying without trusting the clone; the column stays empty rather than filled with a number
I would have to compute elsewhere and call the instrument's.
