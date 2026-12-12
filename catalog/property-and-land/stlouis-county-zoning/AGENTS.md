# AGENTS.md — Zoning in Unincorporated Areas

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/collection.json) — canonical source.

## What this is

2,605 zoning polygons for the **unincorporated** county only. Each of the county's 87 municipalities zones its own land, and none of that is here. A parcel inside a municipal boundary will not be found.

## Keys, columns and quirks

`ZONING` holds 49 distinct codes; 5 polygons carry none. Codes beginning `FP` are flood plain districts. District names come from St. Louis County Revised Ordinances 1003.030; `FPMI` and `C-2` appear in the data but not in that ordinance table.

The county's GeoJSON export of this layer places it off the Oregon coast. This collection is built from the shapefile export, whose own `.prj` is also wrong. See the README for the whole story. If you re-extract from the source, check the extent before trusting it.

There is no area column. Nine of the 2,605 polygons are topologically invalid upstream, so wrap geometry in `ST_MakeValid` before an overlay.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/zoning.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/zoning.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/96445a00a5d84419b8f0034568570523_3

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Zoning codes by family**

```sql
SELECT CASE WHEN ZONING LIKE 'FP%' THEN 'flood plain'
            WHEN ZONING LIKE 'R%'  THEN 'residence'
            WHEN ZONING LIKE 'C%'  THEN 'commercial'
            WHEN ZONING LIKE 'M%'  THEN 'manufacturing'
            ELSE 'other' END AS zone_family,
       count(*) AS polygons
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/zoning.parquet')
WHERE ZONING IS NOT NULL GROUP BY 1 ORDER BY polygons DESC;
```

**The invalid polygons, before you overlay anything**

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*) AS invalid
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/zoning.parquet')
WHERE NOT ST_IsValid(geometry);
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
