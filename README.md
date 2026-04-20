# showcase-starter

The canonical minimal factor-factory + jellycell demo. Read this, copy this, start your showcase here.

## What it does

Synthesizes 40 sites × 24 months of Poisson-distributed "complaint" counts with a mid-window treatment on half the sites, then runs four DiD estimators (TWFE, Callaway-Sant'Anna, Sun-Abraham, Borusyak-Jaravel-Spiess) to recover the known treatment effect of approximately −5 complaints/site/month.

## Run it

```bash
# From repo root
pnpm showcase:run showcase-starter notebooks/tour.py
pnpm showcase:render showcase-starter
pnpm showcase:view showcase-starter   # opens http://127.0.0.1:5179

# Or directly
cd packages/python-showcase
uv run jellycell --project showcase-starter run notebooks/tour.py
```

First run: ~4 s. Subsequent runs: cache hits, <1 s.

## Ground-truth vs. recovered ATT

| Method | ATT | SE | 95% CI |
|---|---:|---:|---|
| TWFE | −4.47 | 0.45 | [−5.36, −3.58] |
| Callaway-Sant'Anna | −4.25 | 1.20 | [−6.61, −1.90] |
| Sun-Abraham | −4.25 | 0.37 | [−4.98, −3.52] |
| Borusyak-Jaravel-Spiess | −4.47 | 0.20 | [−4.86, −4.07] |

Ground truth = −5.0; noise pulls estimates to −4.25 to −4.47. Every estimator agrees on sign and order of magnitude. When adoption is non-staggered (single cohort, as here), TWFE is unbiased; the staggered-robust estimators (CS / SA / BJS) confirm that match.

## File tour

```
showcase-starter/
├── jellycell.toml              ← project config (name, paths, lint rules)
├── notebooks/tour.py           ← the one demo notebook
├── artifacts/                  ← JSON + parquet outputs (committed)
│   ├── did_results.json
│   ├── panel_summary.json
│   ├── record_summary.json
│   └── main_results.parquet
├── manuscripts/                ← tearsheet outputs (not used in starter)
└── data/                       ← synthetic; no fetched data
```

## Copy-paste when starting a new showcase

```bash
cp -r showcase-starter showcase-<new-name>
# Edit jellycell.toml: name = "showcase-<new-name>"
# Edit notebooks/tour.py: rename to 01_load_and_explore.py; replace synthetic with real data fetch
```

Or use the wrapper:

```bash
pnpm showcase:new showcase-<new-name>
```

## What this starter deliberately *doesn't* do

- No real data fetch — that's in `showcase-resolution-equity` and `showcase-rat-containerization`.
- No diagnostics, robustness, or paper prose — those patterns live in the real showcases.
- No custom helpers — a starter should run on nothing but the optional-extras deps.

See `../../CHANGELOG.md` and `../AGENTS.md` for the full conventions.
