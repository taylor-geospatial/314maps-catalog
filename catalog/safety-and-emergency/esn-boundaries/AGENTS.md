# AGENTS.md — Emergency Service Number (ESN) Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/collection.json) — canonical source.

## What this is

151 Emergency Service Number polygons. An ESN identifies one combination of responding agencies so a 911 call can be routed, which makes this the richest layer here for styling: police, fire, EMS, the answering point and both dispatch agencies are named per polygon.

## Keys, columns and quirks

`ESN` is unique per row in this collection.

**Use the `_CLEAN` columns for grouping and styling.** The raw `PSAP`, `POLICE`, `FIRE` and `EMS` carry stray whitespace upstream - `PSAP` has 14 distinct raw values for 13 real agencies, because one `FLORISSANT PD` carries a trailing carriage return and newline. `POLICE` collapses from 54 to 53 and `EMS` from 35 to 34 the same way; `FIRE` is already clean at 42. The originals are kept unchanged.

`PRECINCT` is null on every row. Neither of the county's two exports of this layer is complete; see the README.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/esn-boundaries.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/esn-boundaries.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/ccf15b92ade24e72b8dbdc249e053471_1

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Dispatch centres and how much area each answers for**

```sql
SELECT PSAP_CLEAN, count(*) AS esn_areas
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/esn-boundaries.parquet')
GROUP BY 1 ORDER BY esn_areas DESC;
```

**Who responds in one municipality**

```sql
SELECT MUNICIPALITY, PSAP_CLEAN, POLICE_CLEAN, FIRE_CLEAN, EMS_CLEAN
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/esn-boundaries.parquet')
WHERE MUNICIPALITY = 'KIRKWOOD';
```

**Whitespace, if you want to see why the derived columns exist**

```sql
SELECT count(DISTINCT PSAP) AS raw, count(DISTINCT PSAP_CLEAN) AS cleaned
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/esn-boundaries.parquet');
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
