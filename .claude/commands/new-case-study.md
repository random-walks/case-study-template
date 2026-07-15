---
name: new-showcase
description: Scaffold a new showcase directory from showcase-starter. Sets up notebooks/, manuscripts/, artifacts/, data/, jellycell.toml, local .gitignore.
argument-hint: <new-showcase-name>
---

Scaffold `showcase-$1/` by:

1. Running `pnpm showcase:new showcase-$1` — jellycell's scaffolder sets up the basic skeleton.
2. Copying the `manuscripts/tearsheets/` template structure from `showcase-starter/manuscripts/`.
3. Adding a `data/README.md` stub ("this showcase fetches data on first run; see notebook 01").
4. Adding the `STABLE_OVERRIDES` constant to `notebooks/01_load_and_explore.py` per `.claude/skills/committed-tearsheets.md`.
5. Updating the root `packages/python-showcase/README.md` showcase table with a one-line entry.

Report the scaffolded file tree and remind the user that the next step is to define the research question in the notebook 01 load cell before fetching data.
