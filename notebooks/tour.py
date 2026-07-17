# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # Showcase starter — factor-factory + jellycell tour
#
# A ~60-line canonical demo. Synthesizes a balanced panel of 40 sites × 24
# months of "complaint" counts with a mid-window treatment on half the sites,
# runs four DiD estimators (TWFE, Callaway-Sant'Anna, Sun-Abraham,
# Borusyak-Jaravel-Spiess), and emits the results as jellycell artifacts.
#
# **Not a real analysis.** The goal is to verify the toolchain and demonstrate
# the canonical shape a showcase notebook takes. When starting a new case study,
# use this as the shape for notebook `01_load_and_preprocess.py` (see the
# README's "Start a new case study").
#
# Pattern notes:
# - No `jc.setup` cells (see `.claude/skills/jellycell-gotchas.md`).
# - Imports inlined per cell.
# - `panel_summary.json` carries a per-run timestamp; real studies pin
#   `Provenance(created_at=...)` for byte-identical regen (see
#   `.claude/skills/committed-tearsheets.md`).

# %% tags=["jc.load", "name=complaint_records"]
import datetime as dt

import jellycell.api as jc
import numpy as np
import pandas as pd

RNG_SEED = 42
N_UNITS = 40
N_PERIODS = 24
TREATMENT_PERIOD_IDX = 12  # mid-window

rng = np.random.default_rng(RNG_SEED)
units = tuple(f"site-{i:02d}" for i in range(N_UNITS))
periods = pd.date_range("2023-01-31", periods=N_PERIODS, freq="ME")
treated_units = units[: N_UNITS // 2]


class ComplaintRecord:
    __slots__ = ("unit_id", "period")

    def __init__(self, unit_id: str, period: dt.date) -> None:
        self.unit_id = unit_id
        self.period = period


records: list[ComplaintRecord] = []
for unit in units:
    base_rate = 12.0 + float(rng.normal(0, 3))
    for i, p in enumerate(periods):
        rate = base_rate + 0.1 * i
        if unit in treated_units and i >= TREATMENT_PERIOD_IDX:
            rate -= 5.0  # treatment drops complaints by ~5 per cell
        n = max(0, int(rng.poisson(max(0.1, rate))))
        for _ in range(n):
            records.append(ComplaintRecord(unit, p.date()))

jc.save(
    {"n_records": len(records), "n_units": N_UNITS, "n_periods": N_PERIODS},
    "artifacts/record_summary.json",
    caption=f"Synthesized {len(records):,} complaint records across {N_UNITS} sites × {N_PERIODS} months",
)

# %% tags=["jc.step", "name=panel", "deps=complaint_records"]
import datetime as dt

import jellycell.api as jc
import pandas as pd
from factor_factory.tidy import Panel, TreatmentEvent

panel = Panel.from_records(
    records,
    geography="site",
    freq="ME",
    period_kind="timestamp",
    treatment_events=(
        TreatmentEvent(
            name="mitigation",
            treated_units=treated_units,
            treatment_date=periods[TREATMENT_PERIOD_IDX].date(),
            kind="binary",
        ),
    ),
    unit_id_extractor=lambda r: r.unit_id,
    period_extractor=lambda r: r.period,
)
jc.save(
    panel.summary(),
    "artifacts/panel_summary.json",
    caption=(
        f"Balanced panel: {N_UNITS} sites × {N_PERIODS} months "
        f"(treated N={len(treated_units)}, t_0={periods[TREATMENT_PERIOD_IDX].date()})"
    ),
)

# %% tags=["jc.step", "name=did_results", "deps=panel"]
import jellycell.api as jc
from factor_factory.engines.did import estimate as did_estimate

methods = ("twfe", "cs", "sa", "bjs")
did_results = did_estimate(panel, methods=methods)

results_dict = {
    r.method: {
        "att": round(r.att, 4),
        "se": round(r.se, 4),
        "p_value": float(r.p_value),
        "ci_95_low": round(r.ci_95[0], 4),
        "ci_95_high": round(r.ci_95[1], 4),
        "n": r.n,
    }
    for r in did_results
}
jc.save(
    results_dict,
    "artifacts/did_results.json",
    caption="Four-estimator DiD ATT — all negative, consistent with -5 ground-truth effect",
)

# %% tags=["jc.table", "name=main_results"]
import jellycell.api as jc
import pandas as pd

summary = pd.DataFrame(
    [
        (
            r.method,
            round(r.att, 3),
            round(r.se, 3),
            f"[{r.ci_95[0]:.2f}, {r.ci_95[1]:.2f}]",
            f"{r.p_value:.4g}" if r.p_value >= 1e-10 else "<1e-10",
            r.n,
        )
        for r in did_results
    ],
    columns=["method", "ATT", "SE", "95% CI", "p", "N"],
)
summary["p"] = summary["p"].astype(str)
jc.table(
    summary,
    name="main_results",
    caption="Four DiD estimators on synthetic mitigation panel",
    notes="Ground-truth ATT = -5.0. All four estimators recover a negative effect; staggered-robust estimators (cs/sa/bjs) agree with TWFE here because adoption is non-staggered (single cohort).",
)

# %% [markdown]
# ## What comes next
#
# In a real showcase, this notebook would be `01_load_and_preprocess.py`,
# followed by `02_balance_and_pretrends.py` (event-study plot), `03_main_effects.py`
# (like this, but on real data), `04_diagnostics.py` (assumption checks),
# `05_robustness.py` (placebo, alternative estimators, sample restrictions),
# and `06_synthesis.py` (findings tearsheet via
# `jellycell.tearsheets.findings()`).
#
# See the companion repo `case-study-rat-containerization` for that full
# 14-notebook pattern on a real causal question.
