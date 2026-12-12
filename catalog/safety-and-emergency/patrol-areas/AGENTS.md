# AGENTS.md — County Police Patrol Areas

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/collection.json) — canonical source.

## What this is

The 8 St. Louis County Police patrol areas.

## Keys, columns and quirks

**The county's `Population` and `Precinct` values are swapped relative to their column names upstream.** The column named `Precinct` holds population-scale numbers and vice versa. The columns are published as the county published them; read the values, not the names, and see the README.

Three styles, not four: eight polygons with two numeric columns, one of which is mislabelled, do not support four honest readings.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/patrol-areas.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/patrol-areas.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/541e375cec124c1893d26fb66c70893f_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**The eight patrol areas as published, mislabelling included**

```sql
SELECT Precinct, Population
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/patrol-areas.parquet')
ORDER BY Precinct;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
