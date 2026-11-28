<!-- HUELLA-PERFIL-GITHUB-A2-20261019 -->
<!-- HUELLA-PERFIL-FISICA-20261020 -->
<!-- HUELLA-PERFIL-FISICA-7-INSTRUMENTOS-20261020 -->
<!-- HUELLA-PERFIL-NOMBRE-FIRMA-20261126 -->

# Platino Labs — Software Engineering & AI Factory

**José Alexis Román Martínez, founder.** We build products, audit the systems they run on, and secure
the writes and the commits along the way. The factory's product is measurement: applied computational
physics and AI metrology, shipped as instruments anyone can re-run — and as products people pay for.

<!-- HUELLA-PERFIL-BADGES-TECNOLOGIA-CLICKABLES-20261106 -->
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](https://pytest.org/)
<!-- HUELLA-PERFIL-ZENODO-BADGE-CLICKABLE-20261106 -->
<!-- HUELLA-PERFIL-ZENODO-BADGE-DINAMICO-20261106 -->
[![Zenodo](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fzenodo.org%2Fapi%2Frecords%3Fq%3Dcreators.orcid%3A0009-0001-9116-075X%26size%3D1&query=hits.total&label=Zenodo&suffix=%20deposits&logo=zenodo&logoColor=white&color=1682D4&style=flat-square)](https://zenodo.org/search?q=creators.orcid%3A0009-0001-9116-075X)
<!-- HUELLA-PERFIL-BADGES-CODIGO-20261106 -->
[![git-preflight-gate](https://img.shields.io/badge/git--preflight--gate-fail--closed-111111?style=flat-square)](https://github.com/alexisromtz-lab/git-preflight-gate)
[![platino-ai-gate](https://img.shields.io/badge/platino--ai--gate-commit_provenance-111111?style=flat-square)](https://github.com/alexisromtz-lab/platino-ai-gate)
<!-- HUELLA-PERFIL-BADGE-MEDIDO-CON-LECTOR-20261106 -->
[![corpus-medido](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Falexisromtz-lab%2Fcorpus-medido%2Fmain%2Fbadges%2Freglas.json&query=%24.message&label=corpus--medido&color=111111&style=flat-square)](https://github.com/alexisromtz-lab/corpus-medido)
[![la-auditora](https://img.shields.io/badge/la--auditora-live-111111?style=flat-square)](https://github.com/alexisromtz-lab/la-auditora)
[![platino-data-room](https://img.shields.io/badge/platino--data--room-pinned_to_a_commit-111111?style=flat-square)](https://github.com/alexisromtz-lab/platino-data-room)

I work on **failure diagnosis at the systems level**: CI pipelines, LLM inference serving, and
evaluation harnesses.

<!-- HUELLA-PERFIL-FRASE-RESTAURADA-20261106 -->

> **«Un número que no deriva no es una confirmación.»**
>
> *A number that does not derive is not a confirmation* — a figure that cannot be made to differ is
> not evidence. It is the house rule, and it has one consequence that shows in everything below:
> every claim carries the object that produced it, and every gate I ship fails closed when it has
> nothing to measure.

**No adivinamos: medimos** — *we do not guess, we measure.* Platino Labs is an applied
computational-physics laboratory that sells software: the discipline that decides whether a numerical
scheme converges is the same one that decides what a product page is allowed to claim. The public
instruments further down are the pedigree — and every one of them publishes its **negative** results
as results.

**Full record:** [Open Source Diagnostics — a measured record](https://github.com/alexisromtz-lab/auditor-toolkit/blob/main/case_studies/tt-metal.md)

<!-- HUELLA-PERFIL-NIVEL-6-MEDIDO-20261106 -->

**Nivel 6 — the page measures itself.** A profile is usually the one artifact nobody audits, so this
one ships with its own apparatus: `tests/test_paridad_perfil.py` reads *this file* and turns red when a
declared figure stops matching its table, when a cited repository leaves the measured public census
(`censo_medido.json`, signed by `tools/medir_censo.py --aplicar`), or when a sentence cites a
repository it never lists. The price further down is not typed either: `tools/medir_precio.py --check`
compares it against the live page and names the plan that moved. The `corpus-medido` badge is the same
idea one layer down: it does not carry a number, it carries an endpoint that
`tools/medir_reglas.py --check` goes red on when the corpus drifts. You do not have to believe this page —
clone it and watch it fail.

<!-- HUELLA-PERFIL-TRES-PUERTAS-20261031 -->

## Three doors — build, audit, secure

One factory, three doors. The same apparatus sits behind all three, so the doors are not marketing
labels: each one names a different object being measured, and each one can be checked from outside
before anyone talks to me.

| Door | What you get | What you can check before the first call |
|---|---|---|
| **Build — SaaS** | a booking platform and the verticals that run on it: hourly agenda, owner dashboard, price per slot | three live routes whose titles survive a negative control — see **What we ship** below |
| **Audit — diagnosis** | CI and supply-chain failure diagnosis, priced per finding, delivered as a report whose every graph is pinned to a commit | [live service page](https://alexisromtz-lab.github.io/la-auditora/) · [evidence room, 36 assets pinned to a commit](https://github.com/alexisromtz-lab/platino-data-room/releases/tag/arch-index-20261029-batch2) |
| **Secure — the writes** | a pre-flight gate that proves the identity of the destination *before* writing, and commits that must declare which model wrote them | [`git-preflight-gate`](https://github.com/alexisromtz-lab/git-preflight-gate) fails closed when it cannot measure · [`platino-ai-gate`](https://github.com/alexisromtz-lab/platino-ai-gate) rejects `Model: none` on real code · [the ladder itself, playable](https://indice-rc.vercel.app/simulador.html): 6 controls, 360 states, precedence read out of the gate instead of copied into a diagram |

**What is not in that table, and why.** The cloud-spend audit and the credential-history scan run
inside the private corpus: there is no public repository for them and no client case published yet, so
they are listed here as **capability, not proof** — declared, and `NO_MEDIDO` from where you are
standing. A page that shows three doors and hides which two have no published case is a brochure; this
one carries the boundary in the same paragraph as the offer.

<!-- HUELLA-PERFIL-START-HERE-10-20261106 -->

## Start here — ten repositories, in this order

**The arsenal.** Everything in this table is public, downloadable, and runs without talking to me —
that is the whole point. These are the instruments the audit door above is built from, and they are
already pointed at my own repository, in public, with their red days intact.

| # | Repository | What it is |
|---|---|---|
| 1 | [`auditor-toolkit`](https://github.com/alexisromtz-lab/auditor-toolkit) | the free pre-flight kit: catches the false green before it reaches the shard — case study and sample deliverable inside, and [the engines you can move yourself in the browser](https://alexisromtz-lab.github.io/auditor-toolkit/), each one asserting bit-for-bit against its Python oracle |
| 2 | [`git-preflight-gate`](https://github.com/alexisromtz-lab/git-preflight-gate) | pre-flight gate: verifies the identity of the destination **before** writing, and fails closed when it cannot measure |
| 3 | [`ast-channel-router`](https://github.com/alexisromtz-lab/ast-channel-router) | routes by extracted AST structure into declared channels |
| 4 | [`rf-signal-integrity`](https://github.com/alexisromtz-lab/rf-signal-integrity) | S-parameters and `Z₀` against a criterion sealed at `1.0e-4` before the first number |
| 5 | [`fotonica-monotile`](https://github.com/alexisromtz-lab/fotonica-monotile) | FDTD over the Hat monotile — contrast declared **NEGATIVE / SUSTAINED NULL** |
| 6 | [`acustica-monotile`](https://github.com/alexisromtz-lab/acustica-monotile) | acoustic bandgaps over the same tiling — 22 of 29 bins inside its homogeneous null |
| 7 | [`la-auditora`](https://github.com/alexisromtz-lab/la-auditora) | the audit service itself: supply-chain and CI failure diagnosis, published as a live page |
| 8 | [`platino-data-room`](https://github.com/alexisromtz-lab/platino-data-room) | the evidence room: every audit graph pinned to a commit, released as an index |
| 9 | [`platino-ai-gate`](https://github.com/alexisromtz-lab/platino-ai-gate) | two git hooks that make every commit declare which model wrote it — and reject `Model: none` on real code |
| 10 | [`corpus-medido`](https://github.com/alexisromtz-lab/corpus-medido) | the citable layer: the measurement rules in seven families, with every deposited note and the checksum that verifies it — the count is the badge above, read from `badges/reglas.json` |

<!-- HUELLA-PERFIL-INSTALABLE-MEDIDO-20261127 -->

**Ten repositories you clone, three packages you install.** The three belong to the same discipline — they
are readable, re-runnable, and they fail closed — but they are published artifacts, so the index is the
object that can go stale and the one a visitor can check without me:

```bash
uvx platino-scan .                             # import graph — cycles, layer breaks, barrels · RC 0 clean / RC 1 findings
uvx exact-lattice-quantiles --self-test        # exact phase margin, rational arithmetic · RC 0, 136 checks
uvx --from frontera-runner ceros-implicitos .  # zeros a tree writes without measuring · RC 1 findings / RC 2 nothing to measure
```

Served on 2026-11-28 (UTC): `platino-scan 1.5.8`, `exact-lattice-quantiles 0.29.0` and
`frontera-runner 0.2.8`, each re-installed from
[its](https://pypi.org/pypi/platino-scan/json)
[index](https://pypi.org/pypi/exact-lattice-quantiles/json)
[page](https://pypi.org/pypi/frontera-runner/json) in an empty directory before this line was written.
Each served version is anchored to a tagged commit — `platino-scan-v1.5.1` → `1a66e46d`,
`platino-scan-v1.5.3` → `b241de81`, `platino-scan-v1.5.8` → `ae4c7b5c`, `v0.29.0` → `2251d4e6`,
`v0.2.8` → `2f4d1a51` — so the artifact has a
point to return to, which is the difference between a release and an upload. `exact-lattice-quantiles` has
a public source and a deposited DOI, `10.5281/zenodo.24601553`, named in the `CITATION.cff` that GitHub
renders as *Cite this repository*; `frontera-runner` has a public source but no deposit yet, so its tag is
the only point of return. `platino-scan` is published from the private corpus and has no deposit, so its
package page is the only object that exists to check — and since 1.5.8 that page carries `project_urls`,
so the reader no longer arrives from the index without a route back.

No figure above is typed from memory. `tools/verificar_servido.py` reads the index page of each package,
the `sha256` of the served wheel and sdist, the remote tag list and this README, and votes in the same
direction the products already vote for their own tags: a front door one release behind the index is a
pending receipt, but a front door ahead of the index is a checkable lie, and a lie outranks a pending. It
runs nightly in `.github/workflows/paridad.yml` with no secret and no private network, because a claim a
visitor can re-run is worth more than a claim only I can read. Running it by hand, with nothing installed
and nothing exported, reproduces every figure in the paragraph above:

```bash
python3 tools/verificar_servido.py
```

One of the three pages it reads used to be a dead end, and the reader said so instead of skipping it:
`platino-scan` published no `project_urls` and no home page, so whoever arrived from the index had no
route back to the source, to this portfolio or to the offer. It was published as `PAGINA_HUERFANA` — a
pending, not a red, because the artifact installs fine and a release must not be blocked by a form field
— and it went out on the first upload of that package that declared either field. That upload is 1.5.8:
its page now carries `Homepage`, `Documentation` and `Issues`, and `tools/verificar_servido.py` went from
`rc 3` to `rc 0` without a line of the reader changing. The requirement was named in the lane that owns
the upload rather than repaired from the lane that measures it, which is the only version of that
sequence that leaves the control measuring.

One surface it cannot reach from public infrastructure, and says so rather than skipping quietly: the tags
of a package published from the private corpus live in a private object database, so the nightly reads its
index page but not its tags. The list of such repositories is declared in the reader, not inferred from an
error — and if one of them ever becomes readable, the reader measures it like any other and turns red on
disagreement.

`frontera-runner` carries the reason that last line is worth reading: `v0.2.0` had been published as a
release while the tree it named still called itself `0.1.0`, so two repositories adopting the gate were
receiving an executor that signed its receipts with the wrong version. The repair was a reader, not a
reminder — a test now compares `pyproject.toml` to `frontera_runner.__version__` — and the tag was moved
onto the tree whose manifest agrees, because nothing had reached the index yet. The same gap opened again
seven releases later in the other direction: eight tags existed with no version on the index at all,
`0.2.0` being the last upload that worked, and `0.2.8` is the first one the workflow could dispatch back
onto the index once the publisher was registered.

Install is not the claim; the check is. **`platino-scan` 1.5.1 exists because 1.5.0 was confidently
wrong.** The whole test is four lines and the digest below reproduces from them:

```bash
mkdir -p /tmp/mirror/src && cd /tmp/mirror
printf '{"compilerOptions":{"module":"nodenext","moduleResolution":"nodenext","target":"es2022","strict":true}}\n' > tsconfig.json
printf 'import { b } from "./b.js";\nexport const a = () => b() + 1;\n' > src/a.ts
printf 'import { a } from "./a.js";\nexport const b = () => 1;\n' > src/b.ts
uvx --from platino-scan==1.5.0 platino-scan . --json   # RC 0 · ARQUITECTURA_SANA · n_aristas 0 · 0 findings
uvx --from platino-scan==1.5.3 platino-scan . --json   # RC 1 · RIESGO_ESTRUCTURAL_ALTO · n_aristas 2 · 1 finding
```

Measured on that fixture, `digest_sujeto` is **`sha256:7fdf31ee6713a0ec…` in all three versions** — 1.5.0,
1.5.1 and 1.5.3 — so nothing about the subject changed; only what the scanner is able to see. 1.5.0 counts
`./b.js` as an external import, so the cycle behind it does not exist: `n_aristas` 0, verdict
`ARQUITECTURA_SANA`, RC 0. 1.5.1 and 1.5.3 resolve the mirror and report
`src/a.ts -> src/b.ts -> src/a.ts` with `espejo_ts: true`. All three are still served from the index today,
which is why the version lives in the command above and not in a bare `uvx platino-scan`: what matters is
that the version you get is the one that is right, not the one that is quiet.

**Then I pointed them at code that is not mine.** Nine public repositories, each cloned `--depth 1` and
read by the instrument that serves it from the index, pinned to the versions above — from
`textualize/rich` (18 implicit zeros over 212 files) to `trpc/trpc` (19 cycles over a 1437-module graph,
one of them in product code rather than a fixture). Every row carries the commit it was measured on, so
the table can be re-run instead of believed:
[`BARRIDO.md`](https://github.com/alexisromtz-lab/alexisromtz-lab/blob/main/BARRIDO.md). Its own blind
spot is in
there too — a verdict computed over 19 % of a graph — published rather than trimmed out, because an
instrument that only reports what flatters it is the false green it was built to catch.

<!-- HUELLA-PERFIL-OFERTA-2-20261030 -->

## The offer — two links, both live today

Rows 7 and 8 above are not method, they are the product. If you want the audit rather than the
essays: the service page is the door, and the evidence room is what the audit hands you —
**36 assets, 22 public graphs and 13 ingestion runs, every one pinned to a commit**, so a claim
can be re-run instead of believed.

| What it is | Where |
|---|---|
| **The audit** — CI and supply-chain failure diagnosis, priced per finding | [`la-auditora`](https://github.com/alexisromtz-lab/la-auditora) · [live page](https://alexisromtz-lab.github.io/la-auditora/) |
| **The evidence** — the pinned index behind it | [`platino-data-room` · `arch-index-20261029-batch2`](https://github.com/alexisromtz-lab/platino-data-room/releases/tag/arch-index-20261029-batch2) |

---

## Origin — the same rule, applied to physical systems first

Before evaluating models I measured systems where a false positive is not a bad metric, it is a
published result. **Seven instruments are public**, and every one of them publishes its **negative
results as results** — the criterion that fails is the one that stays sealed:

| Instrument | What it measures | The object that proves it |
|---|---|---|
| [`fotonica-monotile`](https://github.com/alexisromtz-lab/fotonica-monotile) | 2D TM Yee-FDTD scheme over the Hat monotile; noise floor declared as a bound (Q1..Q4 green) | contrast reported **NEGATIVE / SUSTAINED NULL** — 28 of 29 bins inside `3σ + riz`, failure run 1 vs 3 required · [DOI 10.5281/zenodo.23329943](https://doi.org/10.5281/zenodo.23329943) |
| [`acustica-monotile`](https://github.com/alexisromtz-lab/acustica-monotile) | acoustic 2D solver; `bandgap` bounds over the aperiodic Hat monotile | `T(ν)` does **not** separate from its homogeneous null control in **22 of 29** bins · [DOI 10.5281/zenodo.23329941](https://doi.org/10.5281/zenodo.23329941) |
| [`rf-signal-integrity`](https://github.com/alexisromtz-lab/rf-signal-integrity) | RF S-parameters and `Z₀` against a criterion sealed at `1.0e-4` **before** the first number | four nominal meshes **FAIL** `C1.1` and the criterion was **not moved** — the *domain* was declared defective (`dx ≤ 8.25e-5 m`); sweep verdict `NO PASA / CONTROL NO DISCRIMINA` |
| [`plasma-ade`](https://github.com/alexisromtz-lab/plasma-ade) | 1D ADE-FDTD cold plasma; wideband pulses | **9 criteria, 6 met, 3 failed and declared**; `C4a` frozen as a metrological result (`solver_plasma_cw_crudo_1649.txt`) · red seals **16 → 0** |
| [`gw-rw-zerilli`](https://github.com/alexisromtz-lab/gw-rw-zerilli) | 1D Regge–Wheeler / Zerilli leapfrog and 2D kick-drift hyperbolics: convergence order and perimetric absorption | Richardson `p = 2.0028629063990215` (`O(h²)`, tolerance `0.05`) and `R_dB = −45.931354463740675 dB` under the sealed `−40 dB`; `F3`, `C3b`, `C3a` and `c4` published **RED / NOT MEASURABLE / REFUSED** |<!-- HUELLA-PERFIL-GW-CIFRA-CON-CRUDO-20261020 -->
| [`optica-kerr-2d`](https://github.com/alexisromtz-lab/optica-kerr-2d) | 2D TE Kerr propagation, object vs falsifier | object **ROJO** at `13.11 %` against a sealed `0.03`, and the `χ³ = 0` falsifier **passes on both sides** (beam diffracts `19.06 %` ⇒ the solver cannot confine by itself) |
| [`sfqed-paper`](https://github.com/alexisromtz-lab/sfqed-paper) | strong-field QED paper **and its measuring apparatus** | 35-file verifiable bundle (34 declared + the manifest that cannot declare itself), one-command gate, 7-case *must-fail* bench that measures the verifier from outside — plus four **declared** unsealed items (`MOTORES.md` §6) and its own [methodology and boundaries](https://github.com/alexisromtz-lab/sfqed-paper/blob/main/METHODOLOGY_AND_BOUNDARIES.md) |<!-- HUELLA-PERFIL-SFQED-35-Y-METODO-20261020 -->

The rule did not change when the object changed from a field to a benchmark — the criterion is the
same, and so is the way it is allowed to fail. Nor did it change when the object turned out
*negative*: a criterion that fails is published with its raw capture and its command, and the
threshold is never moved to make it pass.

---

## Featured work

### 1. Scalable-context evaluation — same accuracy, 11.35× cheaper

A controlled 50-problem comparison on one corpus, two arms:

| arm | setup | result | cost |
|---|---|---|---|
| **A** | frontier reasoning model, no scaffolding | 50/50 correct | `0.265545000` |
| **B** | lightweight model + fail-closed structural gate (validators + bounded retries) | 50/50 correct | `0.023394983` |

Accuracy ties; cost does not. Measured ratio **11.3505×** — arm B costs **8.81 %** of arm A. The gate
itself was a non-factor in repair (0.2000 retries per problem): the structure lived in the answer
format, not in error recovery.

Verified artifacts (all three DOIs resolve, re-checked 2026-11-26):

- **Software `platino-core` v0.1.1** — [10.5281/zenodo.23459450](https://doi.org/10.5281/zenodo.23459450)
- **Measured corpus v0.1.1** — [10.5281/zenodo.23288831](https://doi.org/10.5281/zenodo.23288831)
- **Paper M5, pre-registered prediction (fulfilled at 768 s)** — [10.5281/zenodo.23363121](https://doi.org/10.5281/zenodo.23363121)

### 2. CI forensics in `tenstorrent/tt-metal` — one missing decorator, 12 blocked PRs

Two shards, `[sim_wh_n150]` and `[sim_bh_p150]`, were red across many unrelated open PRs. Almost every
author was reading the failure as their own.

Root cause: `tests/ttnn/unit_tests/operations/transformers/test_prefetcher_worker_pipes.py` calls
`device.load_sub_device_manager(...)` without the `@skip_for_slow_dispatch` guard that its sibling
`test_prefetcher.py` carries, producing
`TT_FATAL @ sub_device_manager_tracker.cpp:118: Using sub device managers is unsupported with slow dispatch`.

Evidence used before claiming independence:

- the culprit path is **absent from the diff** of every affected PR (12/12 checked);
- the failure signature is in the job log (`sub_device_manager_tracker.cpp:118` → 6–9 hits per red job),
  with `pipes>0` as the positive control for the grep;
- the same `TT_FATAL` reproduces on an unrelated branch and an unrelated PR run.

Delivered as **13 diagnostic comments across 12 open PRs** — no competing PRs opened. Where a job was
red for a *different* reason (8 of the candidates), it was excluded with the measured cause instead of
being handed a reusable diagnosis.

### 3. `vllm-project/vllm-omni` — 3 merged, 2 open

- **Timeout error mapping + `open_session` timeout** ([#9082](https://github.com/vllm-project/vllm-omni/pull/9082), open). The client waits 60 s, the server default was
  10 s, and `code="timeout"` did not exist in the wire protocol's error buckets — so a *server* timeout
  was reported to clients as `invalid_request_error` (a client fault). The message is a composite f-string
  that greps to 0 in source; the defect traces to a single emit site.
- **Client handshake budget** ([#9084](https://github.com/vllm-project/vllm-omni/pull/9084), merged) honoured when opening a duplex session (the only override in the tree was
  in `warmup.py`; no environment variable reached the serving path).
- **Docs** ([#9086](https://github.com/vllm-project/vllm-omni/pull/9086) and [#9096](https://github.com/vllm-project/vllm-omni/pull/9096), merged): `run_server.sh` override defaults aligned with the scripts; broken relative links to the
  serving API guides.
- **NPU profiler** ([#9129](https://github.com/vllm-project/vllm-omni/pull/9129), open): `with_stack` forwarded to the torch profiler.

Plus a full root-cause write-up on issue **#9072** (CI failure, "duplex open timed out"), with the
variable that was silently double-defined and the one-line fix for the error taxonomy.

### 4. `uv pip check` is green and the import still fails

A package set can be **coherent** and still be **incomplete**. Measured in a public CI pipeline: the
environment holds 117 packages, `uv pip check` reports `All installed packages are compatible`, and
**12.06 s later the same interpreter** raises `ModuleNotFoundError: No module named 'prisma'`. Nothing was
installed in between.

Coherence is a relation between **declarations**; completeness is a relation between declarations and
**code** — and no metadata-based check can see the second one. Here the package that the code reaches
through six import hops is declared in a *different* extra than the one being installed, so every
declared set is satisfied while the import is doomed.

Written up, deposited, discussed upstream, and now with a public corpus behind it:
[**Coherence is not completeness**](https://doi.org/10.5281/zenodo.23955654) · [10.5281/zenodo.23955654](https://doi.org/10.5281/zenodo.23955654)
· thread: [`astral-sh/uv#13963`](https://github.com/astral-sh/uv/issues/13963)
· rules: [`corpus-medido`](https://github.com/alexisromtz-lab/corpus-medido) — the measurement rules, Apache-2.0 / CC BY 4.0

---

<!-- HUELLA-PERFIL-PRODUCTOS-4-20261106 -->

## What we ship — three live products

The laboratory is funded by products, not the other way round. This block sits at the **end** of the
page on purpose: a landing page can be looked at, a repository can be re-run, and the item that can be
re-run is the one that belongs first. What follows is the commercial application of the instruments
above — **Studio City**, a booking platform for boutique studios, and two verticals on the same core.

| Product | What it is | Live route |
|---|---|---|
| **Studio City** | booking platform for boutique studios — hourly reservations, owner dashboard, per-hour schedule | [studiocity.app](https://studiocity.app/) |
| **Barber Labs** | the barbershop vertical: appointment system built on the Studio City booking core | [studiocity.app/barber-labs](https://studiocity.app/barber-labs) |
| **Padel Labs** | the court-slot vertical: scheduled play built on the same core | [studiocity.app/padel](https://studiocity.app/padel) |

Each route is checked against a negative control on the same host: an unregistered slug renders the
generic template, a real product renders its own title. Measured 2026-10-31 —
`/` → *Studio City — La plataforma integral para estudios boutique* · `/barber-labs` →
*Barber Labs — Sistema de citas para barberías | Studio City* · `/padel` → *Padel Labs · Studio City* ·
control `/zzz-control-negativo-xyz` → *Estudio · Studio City*.

The same rule that governs the instruments governs the products: what is written is what a command
can be pointed at. Commercial figures for the line — studios registered, studios on a paid plan,
currency collected — are **not** published here, because this page does not measure them. They live
in the evidence room with their command, or they are not claimed.

<!-- HUELLA-PERFIL-PRECIO-MEDIDO-20261106 -->

**The price ladder, measured — not quoted.** On 2026-11-06 the public pricing surface publishes three
plans and one launch condition, and nothing else. It is re-measurable with the instrument that ships
in this repository, which parses the live page instead of repeating a number typed here:

```bash
python3 tools/medir_precio.py --check       # captura ↔ sitio ↔ README · RC 0, o RC 1 con la celda culpable
python3 tools/medir_precio.py --aplicar     # firma una captura nueva: la única vía para mover una cifra
curl -s https://studiocity.app/             # el sujeto declarado, crudo
```

`Básico $499/mes` · `Pro $799/mes` · `Ilimitado $1,199/mes`, captured in `precio_medido.json` at
2026-11-06T19:19:21Z from `https://studiocity.app/`. The entry price is **$499/mes** — and no figure
on this page is typed from memory: if the site moves, `tools/medir_precio.py --check` turns red and
names the plan that moved before this commit ever reaches `main`.

A launch condition of `$249/mes` for the first month **is published on the site** — the stat strip
reads *Lanzamiento · primer mes* — so it is published here, in the same commit as the site and never
before. If it disappears from the site, the check above goes red and the figure leaves this page in
that same commit.

Two public sources quoting different numbers for the same product is precisely the defect this page
exists to refuse: a prospect who reads one figure here and another there does not doubt the price,
they doubt the laboratory.

## What I actually do

- **Differential diagnosis under noise** — separate "this PR broke it" from "the harness broke it", and
  prove which one before speaking.
- **Fail-closed instrumentation** — a gate with an empty universe returns red (`RC 31`), never a green.
  A check that searches for one shape does not certify the absence of the others.
- **Cost accounting for inference** — same-accuracy comparisons priced per problem on real runs.

## Toolbox

Python · Bash · GitHub Actions (workflow authority topology, SHA-pinned actions, OIDC sinks) · pytest &
property-based testing · AST / YAML validation · LLM serving (vLLM) · reproducibility bundles (CFF,
Zenodo, ORCID).

<!-- HUELLA-PERFIL-INSTALADOR-CANDADO-20261106 -->
## Working on this profile

The badges above are measured, not typed — and so is the push. The lock is
versioned in `hooks/pre-push`, but git does not clone `.git/hooks/`, so a fresh
clone carries no lock until it is armed once:

```bash
bash hooks/instalar.sh       # RC 0 = CANDADO ACTIVO
```

From then on every `git push` — and every `git push --dry-run` — measures the
`README.md` **of the commit that travels**, not the live page: a camo-proxied
image, a bare badge or a hand-written count blocks the push instead of
publishing itself. The instrument is the corpus's `verificar_vitrina.py`;
`VITRINA_INSTRUMENTO` and `VITRINA_PYTHON` override where it is found.

## Elsewhere

- **ORCID** — [0009-0001-9116-075X](https://orcid.org/0009-0001-9116-075X)
- **Software & corpus** — [github.com/alexisromtz-lab](https://github.com/alexisromtz-lab)