# AGENTS.md — ZIP Codes

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/collection.json) — canonical source.

## What this is

51 ZIP Code polygons intersecting the county.

## Keys, columns and quirks

`ZIPCODE` and `ZIPTEXT` carry the same five-digit value. `Populated` is null on 49 of 51 rows and cannot be used to filter.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/zip-codes.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/zip-codes.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/b61bcc91cd56493abf220b5b6834637f_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**ZIP Codes in the county**

```sql
SELECT ZIPCODE FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/zip-codes.parquet')
ORDER BY ZIPCODE LIMIT 10;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
