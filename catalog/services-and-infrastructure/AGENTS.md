# AGENTS.md — Services & Infrastructure

Citizens' Service Bureau 311 service requests, street centerlines and street permits, street sweeping routes, parking meters, bike infrastructure, lead service line risk, and the Overture transportation and infrastructure extracts — city and county.

This directory is one of ten topic groups in the 314maps thin catalog. It carries no data of its own: every `child` link below points at a metadata-only `collection.json` nested in this group, whose assets are absolute URLs into the catalog that actually hosts the bytes.

## Collections in this group

- `csb-311-requests` — CSB Service Requests (311)
- `transit-stops` — Metro Transit Stops
- `transit-routes` — Metro Transit Routes
- `streets` — City Streets
- `street-permits` — Street Permits
- `street-sweeping` — Street Sweeping Schedule
- `parking-meters` — Parking Meters
- `bike-infrastructure` — Bike Infrastructure
- `lead-service-lines` — Lead Service Line Inventory
- `overture-infrastructure` — Overture Infrastructure
- `overture-transportation` — Overture Transportation
- `stlouis-county-streets` — Street Centerlines

Read a collection's own `AGENTS.md` (`rel: agents` on its `collection.json`) for its schema, join keys, and runnable DuckDB queries — this file does not repeat them. See the catalog root's [AGENTS.md](../AGENTS.md) for how to query this catalog with an agent, including the reading-portolan skill.
