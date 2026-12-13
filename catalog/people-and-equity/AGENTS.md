# AGENTS.md — People & Equity

American Community Survey estimates at tract and block-group level with margins of error, LODES jobs and commute flows, CDC PLACES health measures, 1930s HOLC redlining grades, and animal bite reports — the demographic, economic, and public-health context for everything else in the catalog.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `acs-block-groups` — ACS Demographics — Block Groups
- `acs-tracts` — ACS Demographics — Tracts
- `cdc-places` — CDC PLACES Health Measures
- `holc-redlining` — HOLC Redlining Grades (1930s)
- `lodes-commutes` — LODES Commute Flows
- `lodes-jobs` — LODES Jobs
- `animal-bites` — Animal Bites
- `census-acs-national` — American Community Survey (National)
- `cdc-places-national` — CDC PLACES (National)
- `census-tract-income` — Median Household Income — Census Tracts (National)

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
