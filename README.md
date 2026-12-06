# case-study-template

Starter template for a **blaise-oss published case study** — a
self-contained [jellycell](https://github.com/random-walks/jellycell) /
uv project whose `manuscripts/MANUSCRIPT.md` becomes a long-form post on
[blaiseoss.com](https://blaiseoss.com). Companion repos:
[`case-study-rat-containerization`](https://github.com/random-walks/case-study-rat-containerization),
[`case-study-resolution-equity`](https://github.com/random-walks/case-study-resolution-equity),
[`case-study-subway-accessibility`](https://github.com/random-walks/case-study-subway-accessibility).

The included `notebooks/tour.py` is a minimal factor-factory + jellycell
demo (a synthetic-data DiD) — read it, then replace it with your study.

## Start a new case study

1. **Use this template** on GitHub (or `gh repo create random-walks/case-study-<slug> --template random-walks/case-study-template`).
2. Rename the project: set `name` / `[tool.jellycell].project` in
   `pyproject.toml` and `jellycell.toml`, and add the analysis libraries
   this study needs to `dependencies`.
3. Clone it into `blaise-dev-workspace` under
   `repos/published-case-studies/` via
   `scripts/new-repo.sh <name> --dir published-case-studies/<name>`.
4. Author the analysis in `notebooks/`, the paper in
   `manuscripts/MANUSCRIPT.md` (see `.claude/skills/paper-cadence.md`).

## Develop

```bash
uv sync
uv run jellycell run notebooks/tour.py   # your study: for nb in notebooks/[0-9]*.py; do uv run jellycell run "$nb"; done
uv run jellycell render
uv run jellycell lint
```

## Publish to the site

Publishing is manual and takes three changes outside this repo before
the first sync:

1. **blaise-website**: add a `ShowcaseSpec` to
   `scripts/sync-showcase-posts.ts` (`showcaseDir` is
   `showcase-<name>`, which the sync maps to the repo directory
   `case-study-<name>`; plus `postSlug`, `project`, `summary`,
   `descOverride`, `safeArtifacts`). Commit that in blaise-website.
2. **blaise-dev-workspace**: `scripts/sync-case-study.sh` only knows
   the studies listed in it (`rat`, `resolution`, `subway`). Add a
   short key for the new study in three places: the `ALL_STUDIES`
   array, the `--check` case statement (key → post slug and repo
   directory), and the "Resolve the study" case statement (key prefix →
   `SLUG` and `ONLY`). `ONLY` is passed to the website sync as
   `--only`, which matches the start of `postSlug`. Commit that in the
   workspace repo.
3. From the workspace root, run
   `./scripts/sync-case-study.sh <key> --dry-run`, then without
   `--dry-run`. It commits this repo first (if dirty), then the
   generated post and assets in blaise-website, and pushes neither.
   `./scripts/sync-case-study.sh --check` reports drift for every
   registered study.

Never hand-edit the generated MDX; citations stay plain APA (the sync
is the only linker), and don't hard-wrap hyphenated words across
lines.

## Structure

```
case-study-template/
├── pyproject.toml        ← per-study deps (uv, package=false)
├── jellycell.toml        ← notebook/artifact/manuscript paths
├── notebooks/            ← plain-text notebooks (jupytext percent format)
├── manuscripts/          ← MANUSCRIPT.md (the post source of truth) + tearsheets/
├── artifacts/            ← committed JSON/PNG results
├── data/                 ← vendored inputs (+ .meta.json sidecars); caches gitignored
└── .claude/              ← skills + settings carried per study
```
