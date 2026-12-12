# AGENTS.md — FEMA Flood Hazard Areas

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/collection.json) — canonical source.

## What this is

4,120 FEMA flood hazard polygons, merged from three of the county's sublayers: Special Flood Hazard Area (1% annual chance), Other Flood Areas (0.2% annual chance), and FEMA Floodway.

## Keys, columns and quirks

`SOURCE_SUBLAYER` records which sublayer a row came from and `ZONE_CLASS` is a six-class grouping for legends. Both were added during assembly and are not upstream.

**The floodway rows are duplicates.** The county's floodway sublayer is 59 polygons that are byte-identical to the 59 Special Flood Hazard Area polygons where `FLOODWAY = 'FLOODWAY'` - proven with `ST_Equals` and identical total area. They were not merged in twice. Filter on `FLOODWAY` rather than looking for a separate floodway layer.

Zone letter meanings are FEMA's, from the NFIP definitions; the county's own feed describes all of these sublayers as 'Zoning District Boundaries', which is wrong for every one of them.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/flood-hazard.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/flood-hazard.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/96445a00a5d84419b8f0034568570523

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Flood hazard by class**

```sql
SELECT ZONE_CLASS, count(*) AS polygons
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/flood-hazard.parquet')
GROUP BY 1 ORDER BY polygons DESC;
```

**The regulatory floodway, which is a subset and not a separate layer**

```sql
SELECT count(*) AS floodway_polygons
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/flood-hazard.parquet')
WHERE FLOODWAY = 'FLOODWAY';
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
