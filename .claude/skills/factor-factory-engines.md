---
name: factor-factory-engines
description: Engine family selection guide for factor-factory 1.x. Apply when designing a notebook analysis — picks the right engine family for the research question and ensures the Panel / Estimate protocol is followed.
---

# factor-factory engine selection

`factor-factory` 1.0.3 ships 18 engine families organized by research task.
Every engine consumes a `factor_factory.tidy.Panel` and returns a frozen
result dataclass. This skill maps research questions to engines.

## Engine map

| Research question | Family | Method(s) | Extra |
| :--- | :--- | :--- | :--- |
| "Did *X* cause *Y*?" with panel + staggered treatment | `did` | `twfe`, `cs` (Callaway-Sant'Anna), `sa` (Sun-Abraham), `bjs` (Borusyak-Jaravel-Spiess) | `[did]` |
| "Does effect jump discontinuously at cutoff *c*?" | `rdd` | `rd_robust` (Calonico-Cattaneo-Farrell-Titiunik) | `[rdd]` |
| "What would *Y* have been without policy *P*?" | `scm` | `augmented`, `vanilla` | `[scm]` |
| "Is the outcome spatially clustered?" | `spatial` | `morans_i` (global + local / LISA) | `[spatial]` |
| "Trend decomposition?" | `stl` | `stl` (seasonal-trend-loess) | `[stl]` |
| "Where are the structural breaks?" | `changepoint` | `pelt`, `binary_segmentation`, `window` | `[changepoint]` |
| "Inequality — by group, over time?" | `inequality` | `theil`, `gini`, `oaxaca_blinder` | `[inequality]` |
| "Simple panel regression, fixed effects?" | `panel_reg` | `twfe`, `pooled`, `first_diff` | (in `[did]`) |
| "Event-study plot for a DiD?" | `did.event_study` | via `estimate(..., event_study=True)` | `[did]` |

## The Panel contract

Every engine requires `factor_factory.tidy.Panel`:

```python
from factor_factory.tidy import Panel, TreatmentEvent

panel = Panel.from_records(
    records,                               # sequence of record objects / rows
    geography="site",                      # str, the unit dimension name
    freq="ME",                             # str | None, resample frequency
    period_kind="timestamp",               # "timestamp" | "integer" | "float" | "ordinal"
    outcome_col="n",                       # str, counted per (unit, period) cell
    treatment_events=(                     # tuple[TreatmentEvent, ...], optional
        TreatmentEvent(
            name="mitigation",             # str, event identifier
            treated_units=treated_units,   # tuple of unit ids the event covers
            treatment_date=onset_date,     # date of onset (use period_value= for non-time panels)
            kind="binary",                 # "binary" | "continuous" | "categorical"
        ),
    ),
    unit_id_extractor=lambda r: r.unit_id, # Callable, record -> unit id
    period_extractor=lambda r: r.period,   # Callable, record -> period
    weights_col=None,                      # str | None, sample weights
)
```

**From a prepared panel on disk** (the usual path once records are staged):

```python
from factor_factory.tidy import Panel

panel = Panel.from_parquet("data/prepared_panel.parquet")
# panel is already a factor_factory.tidy.Panel
```

## The Estimate contract

Every engine family's `estimate()` returns a frozen result dataclass. The
`did` result (`DidResult`) carries:

```python
result.method         # method name (str)
result.att            # point estimate (float)
result.se             # std error (float)
result.ci_95          # 95% CI, tuple[float, float]
result.p_value        # two-sided p (float)
result.n              # sample size (int)
result.diagnostics    # dict[str, Any] | None, method-specific extras
result.to_dict()      # JSON-serializable dict
```

Field names are family-specific: `rdd` results expose `.estimate` / `.std_error`
/ `.bandwidth`, and `spatial` results expose `.statistic` / `.z_score`. All
carry `.method`, `.p_value`, `.diagnostics`, and `.to_dict()`.

A multi-method call (`estimate(panel, methods=("twfe", "cs", "sa", "bjs"))`)
returns a `DidResults` sequence — iterate it (`for r in results`), index it by
position (`results[0]`) or by method name (`results["cs"]`), and call
`results.summary_table()` for a side-by-side comparison.

## Canonical DiD pattern

```python
from factor_factory.engines.did import estimate as did_estimate

# outcome defaults to panel.outcome_col. Pass cluster="unit_id" (or another
# column in which units nest) for cluster-robust SEs; see the note below.
results = did_estimate(panel, methods=("twfe", "cs", "sa", "bjs"), cluster="unit_id")

# Cross-estimator check: report all four. Disagreement in sign or a large
# gap in magnitude is a finding to explain, not something to assert away.
for r in results:
    print(r.method, round(r.att, 3), round(r.se, 3), r.p_value)
```

**Clustering requires factor-factory >= 1.1.0.** In 1.0.3 and earlier,
`cs`, `sa` and `bjs` accepted `cluster=` and ignored it, and `twfe`
always clustered by unit whatever column was named; the `bjs` and `sa`
SEs were also too small even at the unit level. From 1.1.0:

- `twfe` clusters on the named column (`cluster=None` gives
  heteroskedasticity-robust SEs);
- `bjs` uses the Borusyak-Jaravel-Spiess conservative cluster-robust
  variance (`cluster=None` clusters by unit);
- `cs` and `sa` use unit-level influence-function SEs for `None` or
  `"unit_id"`, and sum the influence function within clusters for any
  other column (units must nest in clusters);
- an unknown `cluster=` column raises `ValueError`;
- `engines.sdid` raises `ValueError` on any `cluster=` other than
  `None` or `"unit_id"`.

Pin `factor-factory>=1.1.0` in `pyproject.toml` before relying on
clustered SEs, and note the version in the manuscript.

## Canonical RDD pattern

```python
from factor_factory.engines.rdd import estimate as rdd_estimate

results = rdd_estimate(
    panel,
    methods=("rd_robust",),
    outcome="compliance_rate",
    running_variable="store_sqft",
    cutoff=3000.0,
    design="sharp",         # "sharp" | "fuzzy" (fuzzy needs treatment=)
    polynomial_order=1,     # engine kwarg: local linear; bump to 2 for sensitivity
)
rd = results[0]
print(f"jump={rd.estimate:.3f}  p={rd.p_value:.3f}  h={rd.bandwidth:.1f}")

# Sensitivity — refit at a quadratic local polynomial
results_p2 = rdd_estimate(panel, methods=("rd_robust",), outcome="compliance_rate",
                          running_variable="store_sqft", cutoff=3000.0, polynomial_order=2)
```

## Canonical spatial pattern

```python
from factor_factory.engines.spatial import estimate as spatial_estimate

# Global + local Moran's I (only the morans_i engine ships in 1.0.3)
results = spatial_estimate(
    panel,
    methods=("morans_i",),
    outcome="outcome_rate",
    coordinates=("latitude", "longitude"),  # panel columns holding the coords
    k_neighbors=5,                           # engine kwarg: KNN spatial weights
)
moran = results["morans_i"]
print(f"Moran's I={moran.statistic:.3f}  p={moran.p_value:.3f}")
# moran.local_statistics holds the per-unit Local Moran's I (LISA) values
```

## The jellycell bridge

`factor_factory.jellycell` (shipped in 1.0+) provides:

- `factor_factory.jellycell.cells.as_jc_artifact(result)` — converts an Estimate to a dict that `jc.save()` can consume cleanly.
- `factor_factory.jellycell.figure.event_study_plot(result)` — returns matplotlib Figure for `jc.figure`.
- `factor_factory.jellycell.tearsheets.findings_payload(results)` — canonical dict structure for `jellycell.tearsheets.findings()`.

## Common mistakes

1. **Passing raw records or a `pd.DataFrame` directly to an engine** — build a `Panel.from_records(...)` (or `Panel.from_parquet(...)`) first.
2. **Forgetting `treatment_events` on the Panel** — DiD engines will error with a crisp message.
3. **Running TWFE on staggered treatment without checking** — TWFE is biased under heterogeneous ATT; always run `cs`/`sa`/`bjs` alongside.
4. **Using `methods="twfe"` (string) instead of `methods=("twfe",)` (tuple)** — the API expects iterable. String will work but iterate character-by-character in weird error messages.
5. **Mutating the Panel between engines** — Panels are frozen, don't try.

## When to invoke this skill

- Before writing any engine call — pick family first.
- When refactoring hand-rolled stats code to factor-factory engines.
- When deciding whether to add a new method vs. use an existing engine.

## Reference
- [factor-factory docs/og_context/03_specs/engine_protocol.md](https://github.com/random-walks/factor-factory/blob/main/docs/og_context/03_specs/engine_protocol.md)
- [factor-factory docs/og_context/03_specs/panel_contract.md](https://github.com/random-walks/factor-factory/blob/main/docs/og_context/03_specs/panel_contract.md)
