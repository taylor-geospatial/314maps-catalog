# AGENTS.md — Housing & Permits

Occupancy, electrical, mechanical, plumbing and building permit records from the City of St. Louis Building Division, with the inspections that follow them — the permit and enforcement trail behind construction, renovation, and reoccupation.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `occupancy-permits` — Occupancy Permits
- `electrical-permits` — Electrical Permits
- `mechanical-permits` — Mechanical Permits
- `plumbing-permits` — Plumbing Permits
- `building-permits` — Building Permits
- `mortgage-lending` — Mortgage Lending (HMDA LAR) — St. Louis City
- `building-inspections` — Building Inspections - Existing Structures
- `housing-conservation-inspections` — Housing Conservation Inspections

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
