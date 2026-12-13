# AGENTS.md — Environment & Risk

Floodplains, flood control structures and MSD combined sewer overflow areas, the citywide street tree and Forest Park tree inventories, the Overture land, land cover, land use, and water extracts, and FEMA flood hazard areas for St. Louis County.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `floodplain` — Floodplain
- `flood-controls` — Flood Controls
- `msd-cso-areas` — MSD Combined Sewer Overflow Areas
- `canopy-height-2020` — Tree Canopy Height 2020 (1 m)
- `city-trees` — City Trees (Planting Sites)
- `forest-park-trees` — Forest Park Trees
- `overture-land` — Overture Land
- `overture-land-cover` — Overture Land Cover
- `overture-land-use` — Overture Land Use
- `overture-water` — Overture Water
- `stlouis-county-flood-hazard` — FEMA Flood Hazard Areas
- `fema-nfhl-mo` — FEMA National Flood Hazard Layer (Missouri)
- `fema-nri` — FEMA National Risk Index (Counties)
- `usa-structures-mo` — USA Structures (Missouri)
- `fema-disaster-declarations` — FEMA Disaster Declarations

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
