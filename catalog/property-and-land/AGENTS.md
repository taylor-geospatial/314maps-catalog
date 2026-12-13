# AGENTS.md — Property & Land

Parcels and their history, zoning, land use, city blocks, property sales and tax records, tax abatements, and the Overture address and building-footprint extracts that sit on top of them — for the City of St. Louis and for unincorporated St. Louis County.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `parcels` — Parcels
- `parcels-history` — Parcels (Historical, 1997-2020)
- `land-use` — Strategic Land Use Plan
- `zoning` — Zoning
- `city-blocks` — City Blocks
- `property-sales` — Property Sales
- `property-taxes` — Property Taxes
- `tax-abated-parcels` — Tax-abated Parcels
- `overture-addresses` — Overture Addresses
- `overture-buildings` — Overture Buildings
- `stlouis-county-zoning` — Zoning in Unincorporated Areas
- `stlouis-gazetteer` — St. Louis Gazetteer & Address Index

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
