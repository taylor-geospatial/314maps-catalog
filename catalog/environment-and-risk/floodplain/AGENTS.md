# AGENTS.md — Floodplain

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/floodplain/collection.json) — canonical source.

Floodplain areas for the City of St. Louis, from the city's Floodplain map service.

329 rows; geometry: Polygon (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/floodplain/floodplain.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/floodplain/floodplain.pmtiles` (layer `floodplain`), styled by `styles/*.json` — `styles/default.json` is the default.

Full schema: `table:columns` in collection.json.

## Joins

Spatial against parcels or block groups for exposure counts. For the disaster history behind the zones, the us-federal-data registry catalog's hazards/fema_disaster_declarations collection lists every federal declaration touching the city — filter county_geoid = '29510'; severe storms and floods lead (data.source.coop/portolan-mirrors/us-federal-data).

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/floodplain/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/environment/floodplain/) — rendered README and file listing
- [Source dataset](https://maps8.stlouis-mo.gov/arcgis/rest/services/STLOUIS/Floodplain/MapServer) on the City of St. Louis open data portal

## Provenance

Mirror of [Floodplain](https://maps8.stlouis-mo.gov/arcgis/rest/services/STLOUIS/Floodplain/MapServer) from the City of St. Louis; source: https://maps8.stlouis-mo.gov/arcgis/rest/services/STLOUIS/Floodplain/MapServer. No explicit license is published — see the source page. Synced 2026-08-05T16:51:48+00:00.
