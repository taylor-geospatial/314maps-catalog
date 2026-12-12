# AGENTS.md — County Council Districts (2022 Plan)

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/council-districts/collection.json) — canonical source.

## What this is

The 7 St. Louis County Council districts.

## Keys, columns and quirks

`DISTRICT` is 1-7 and is the join key. `COLOR` is a packed integer from the county's own cartography, not an attribute.

Three styles, not four: seven polygons with a number and a name support identity, a label and a reference view, and nothing more.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/council-districts/council-districts.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/council-districts/council-districts.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/3f19780f807443d490f94ab71d6c4f82_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Which council district contains a point**

```sql
INSTALL spatial; LOAD spatial;

SELECT DISTRICT, LONGNAME
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/council-districts/council-districts.parquet')
WHERE ST_Contains(geometry, ST_Point(-90.44, 38.63));
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
