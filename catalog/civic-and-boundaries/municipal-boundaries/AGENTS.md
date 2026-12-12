# AGENTS.md — Municipal Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/collection.json) — canonical source.

## What this is

126 rows covering the county's incorporated municipalities plus the unincorporated remainder. Derived: `MUNICIPALITY` holds 88 distinct values, of which 87 are municipalities and the 88th is `UNINCORPORATED`. Several municipalities are split across more than one polygon.

## Keys, columns and quirks

`MUNICIPALITY` is the name; unincorporated county is spelled `UNINCORPORATED` and accounts for 37 of the 126 rows.

**`MUNICODE` is not a unique key.** It is `000` on all 37 unincorporated rows. Joining another layer on `MUNICODE` alone produces a cartesian product across those rows - joining the tax code collection this way returns 1,369 rows for `000`, which is 37 x 37, not 37. Filter out `000`, or join on geometry.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/municipal-boundaries.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/municipal-boundaries.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/2273a9e78bae4b94a2a1e6bf67e375e1_10

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Municipalities split across several polygons**

```sql
SELECT MUNICIPALITY, count(*) AS polygons
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/municipal-boundaries.parquet')
GROUP BY 1 HAVING count(*) > 1 ORDER BY polygons DESC;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
