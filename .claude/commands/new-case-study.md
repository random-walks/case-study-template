---
name: new-case-study
description: Instantiate a new blaise-oss published case study from case-study-template — create the repo, rename the project, and clone it into blaise-dev-workspace.
argument-hint: <case-study-slug>
---

Stand up `case-study-$1` by:

1. Creating the repo from the template:
   `gh repo create random-walks/case-study-$1 --template random-walks/case-study-template`.
2. Renaming the project: set `name` / `[tool.jellycell].project` in
   `pyproject.toml` and `jellycell.toml` to `case-study-$1`, add the
   analysis libraries this study needs to `dependencies`, and delete the
   template-only paragraph at the top of `CLAUDE.md`.
3. Cloning it into `blaise-dev-workspace` under
   `repos/published-case-studies/` via
   `scripts/new-repo.sh case-study-$1 --dir published-case-studies/case-study-$1`.
4. Authoring the analysis in `notebooks/` (start from `notebooks/tour.py`)
   and the paper in `manuscripts/MANUSCRIPT.md` — follow
   `.claude/skills/paper-cadence.md`, and keep tearsheets reproducible per
   `.claude/skills/committed-tearsheets.md`.

Publishing happens later and is manual: register a `ShowcaseSpec` in
`blaise-website`'s `scripts/sync-showcase-posts.ts`, add a study key for
`$1` to the workspace `scripts/sync-case-study.sh` (it only accepts the
studies listed in it), then run `./scripts/sync-case-study.sh <key>`
from the workspace root. The README's "Publish to the site" section has
the exact steps.

Report the created repo and clone path, and remind the user that the next
step is to define the research question in the notebook 01 load cell
before fetching data.
