# AGENTS.md — Fire Districts

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/collection.json) — canonical source.

## What this is

60 fire protection districts and municipal fire departments.

## Keys, columns and quirks

`FIRE_DISTRICT` is the name. **Use `DISTRICT_TYPE`, not `FD_TYPE`**: the county misspells one category, giving `FIRE PROTECTION DISTRCT` on 25 rows and the correct spelling on 2, which splits one category into two legend entries. `DISTRICT_TYPE` normalizes that and maps the two null rows to `UNRECORDED`; `FD_TYPE` is kept unchanged.

`PROVIDER` overlaps `FD_TYPE` but does not match it row for row, and the county does not document how they differ.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/fire-districts.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/fire-districts.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/467a7d2cbf1d4975b59816c0e7aa5e36_0

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Districts by type, using the normalized column**

```sql
SELECT DISTRICT_TYPE, count(*) AS districts
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/fire-districts.parquet')
GROUP BY 1 ORDER BY districts DESC;
```

**The upstream misspelling, if you need to confirm it**

```sql
SELECT FD_TYPE, count(*) AS n
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/fire-districts.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
