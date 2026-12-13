# AGENTS.md — Safety & Emergency

SLMPD NIBRS crime incidents, police districts, outdoor warning siren locations, and 2025 tornado damage for the city, alongside St. Louis County 911 emergency service number zones, fire districts, county police patrol areas, and municipal police departments.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `crime` — Crime (NIBRS)
- `police-districts` — Police District Boundaries
- `siren-locations` — Siren Locations
- `tornado-damage-2025` — May 2025 Tornado Damage
- `tornado-assistance` — Tornado Assistance Registrations (FEMA DR-4877)
- `esn-boundaries` — Emergency Service Number (ESN) Boundaries
- `fire-districts` — Fire Districts
- `patrol-areas` — County Police Patrol Areas
- `police-departments` — Police Departments

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
