# AGENTS.md — Vacancy & Blight

Land Reutilization Authority holdings, the city's parcel-level vacancy composite, the Building Division's vacant-building register, demolition permits, and the Market Value Analysis — the layers used together to map abandonment, blight, and reinvestment potential across St. Louis.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `lra-property` — LRA Property
- `vacancy-composite` — Parcel Vacancy Composite
- `market-value-analysis` — 2024 Market Value Analysis
- `demolition-permits` — Demolition Permits
- `vacant-buildings` — Vacant Buildings

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
