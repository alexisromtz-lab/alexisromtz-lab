# fase-py — import coupling, measured

fase-py builds the import graph of a Python package and reports three numbers:
modules, import edges, and the size of the largest strongly connected
component (SCC) — how much of the package is one mutually-importing knot.

A large SCC is not a bug and not a quality verdict. It is a coupling
measurement: where a change can propagate, and where splitting a package
will hurt.

## Measured on five public wheels (versions pinned)

| Package | Modules | Edges | Largest SCC |
|---|---:|---:|---:|
| dbt-core 1.12.7 | 231 | 1,208 | 157 (68.0%) |
| sentry-sdk 3.0.2 | 201 | 1,061 | 35 (17.4%) |
| prefect 3.9.6 | 866 | 3,846 | 308 (35.6%) |
| wandb 0.31.2 | 571 | 2,423 | 219 (38.4%) |
| mercadopago 3.6.1 | 69 | 113 | 0 (0%) |

Same instrument, same rules: 68% vs 0%. The contrast is the point.

## The package vs the directory that contains it

Pointed at the package directory, the root `__init__.py` is mostly re-exports and
its imports show up as coverage debt. Pointed at the directory that contains the
package, that debt is paid and the internal graph appears. Both are real readings
of the same tree:

| Package (commit) | Package read | Parent read |
|---|---|---|
| anyio `1044d39` | 198 edges · 45/46 modules · coverage 0.65 · 107 unindexed | 296 edges · 46 modules · coverage 1.0 · 11 deferred · 19 TYPE_CHECKING-only |
| requests `3c7baaa` | 75 edges · 18/19 modules · coverage 0.80 · 19 unindexed | 83 edges · 19 modules · coverage 1.0 · 18 TYPE_CHECKING-only |

## What ordering without separating phases costs

On anyio read at `src`, a reader that does not separate import phases needs 27
modules to cover 90% of the type-phase mass; an annotation-aware reader needs 10
— 2.70×. The runtime-only reader needs 33 of 46 modules to reach the same 90%
target. `--ciego --escalera` prints both counts and the factor.

## Re-run it on your own tree

```bash
uvx --from git+https://github.com/alexisromtz-lab/alexisromtz-lab@v0.4.0 fase-py --sujeto mine=src --recibo-md
```

The receipt is Markdown you can paste into an issue or a review. If a number
above does not reproduce on the pinned version, open an issue — that is a
finding, not an embarrassment.

## Who makes this

Platino Labs (José Alexis Román Martínez) sells measurement-first audits:
CI and supply-chain failure diagnosis, with every graph pinned to a commit
and every claim re-runnable by the client. The profile README of this
repository is the full record.
