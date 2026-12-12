# AGENTS.md — Police Departments

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/collection.json) — canonical source.

## What this is

103 police department jurisdiction polygons with contact details.

## Keys, columns and quirks

`Police_Dep`, `PhoneNumbe` and several other names are truncated to ten characters by the county's shapefile-derived schema.

`Access_to_data` mixes a yes/no flag with a date range (`Yes` 77, `No` 23, `2025 - present` 3), so it is not a clean boolean. `OBJECTID_1` is a redundant second row identifier.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/police-departments.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/police-departments.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/46082313fbdc4be6a988496dbb43daec_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Departments with a published website**

```sql
SELECT Police_Dep, Website
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/police-departments.parquet')
WHERE Website IS NOT NULL LIMIT 10;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
