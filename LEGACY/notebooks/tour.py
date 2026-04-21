# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # Showcase starter
#
# A minimal jellycell tour for the blaise-website monorepo. Demonstrates the
# `load → step → save` flow with a placeholder OSS-toolkit summary; swap the
# raw cell for real data (PyPI downloads, GitHub stars, release cadence, …)
# when wiring in a specific project.

# %% tags=["jc.load", "name=raw"]
raw = {
    "toolkits": ["nyc311", "subway-access", "nyc-mesh"],
    "downloads_30d": [4_120, 1_870, 940],
    "open_issues": [7, 3, 5],
}

# %% tags=["jc.step", "name=summary", "deps=raw"]
import jellycell.api as jc

total_downloads = sum(raw["downloads_30d"])
total_issues = sum(raw["open_issues"])
summary = {
    "toolkit_count": len(raw["toolkits"]),
    "total_downloads_30d": total_downloads,
    "total_open_issues": total_issues,
    "avg_issues_per_toolkit": round(total_issues / len(raw["toolkits"]), 2),
}
jc.save(summary, "artifacts/summary.json", caption="OSS toolkit health snapshot")
print(f"{summary['toolkit_count']} toolkits, {total_downloads:,} 30d downloads")
