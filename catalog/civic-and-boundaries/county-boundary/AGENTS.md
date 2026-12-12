# AGENTS.md — County Boundary

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/county-boundary/collection.json) — canonical source.

## What this is

One polygon: the legal extent of St. Louis County. Use it to clip or to sanity-check any other layer's bounding box.

## Keys, columns and quirks

No join keys. `SQ_MI` is the county's own area figure.

This collection has one style, not four. One polygon with one numeric attribute does not support four distinct readings, and three styles that say nothing would be worse than one that does.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/county-boundary/county-boundary.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/county-boundary/county-boundary.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/0bd20b07a1af4891ac4edb91dde708ed_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**The envelope every other collection should fall inside**

```sql
INSTALL spatial; LOAD spatial;

SELECT ST_XMin(geometry) AS west, ST_YMin(geometry) AS south,
       ST_XMax(geometry) AS east, ST_YMax(geometry) AS north
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/county-boundary/county-boundary.parquet');
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
