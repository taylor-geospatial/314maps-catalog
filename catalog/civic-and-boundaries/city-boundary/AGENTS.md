# AGENTS.md — City Boundary

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/city-boundary/collection.json) — canonical source.

St. Louis City limits

1 rows; geometry: Polygon (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/city-boundary/city-boundary.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/city-boundary/city-boundary.pmtiles` (layer `city-boundary`), styled by `styles/*.json` — `styles/default.json` is the default.

Full schema: `table:columns` in collection.json.

## Quirks

One polygon. St. Louis is an independent city — inside no county since 1876; its county-equivalent FIPS is 29510, the key into any national county-level dataset.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/urban-development-and-planning/city-boundary/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/city-boundary/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=67) on the City of St. Louis open data portal

## Provenance

Mirror of [City Boundary](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=67) from the City of St. Louis; source: https://maps8.stlouis-mo.gov/arcgis/rest/services/STLOUIS/BOUNDARIES/MapServer. No explicit license is published — see the source page. Synced 2026-08-05T01:04:57+00:00.
