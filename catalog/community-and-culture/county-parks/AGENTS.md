# AGENTS.md — County Park Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/collection.json) — canonical source.

## What this is

70 county-owned park polygons.

## Keys, columns and quirks

`PARK_NAME` and `Park_Number` identify a park. `Area_Acres` is measured from the polygon; `Deed_Acres` is the legal figure and the two differ. `Status` is blank on 56 of 70 rows.

Derived: 54 of the 70 parks fall in unincorporated county.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/county-parks.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/county-parks.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/70f4bbc659ce410794d55f127e087fee_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Largest parks by the county's own acreage**

```sql
SELECT PARK_NAME, Area_Acres
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/county-parks.parquet')
ORDER BY Area_Acres DESC LIMIT 10;
```

**Parks per municipality, by geometry rather than a name column**

```sql
INSTALL spatial; LOAD spatial;

SELECT m.MUNICIPALITY, count(*) AS parks
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/county-parks.parquet') p
JOIN read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/municipal-boundaries.parquet') m
  ON ST_Intersects(m.geometry, p.geometry)
GROUP BY 1 ORDER BY parks DESC LIMIT 10;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
