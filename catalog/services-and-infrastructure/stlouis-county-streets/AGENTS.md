# AGENTS.md — Street Centerlines

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/collection.json) — canonical source.

## What this is

81,361 street centreline segments. This is the county's street file, and it is **not county-only**: 15,484 segments lie in the City of St. Louis, which is a separate jurisdiction, plus a fringe in Jefferson, Franklin, St. Charles and Madison counties.

## Keys, columns and quirks

`FULL_NAME` is the assembled name and the most useful label. Address ranges are `LEFTADD1`/`LEFTADD2` and `RIGHTADD1`/`RIGHTADD2`; `MSAG_COMMUNITY_LEFT`/`_RIGHT` are the 911 Master Street Address Guide communities.

**Filter before you map.** `STATUS` is `Current` on 80,850 segments, `Historical` on 297, `Preliminary` on 118 and null on 96. `HWYCLASS` is null on 65,466 of 81,361 segments, so a map styled on it is four-fifths fallback colour. `SYMBOL` is an undocumented 1-8 code with no published legend.

`COUNTYLEFT` is how you scope to one jurisdiction, and it is the one intentional overlap with the companion city catalog.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/streets.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/streets.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/7bdfd2d7880c4a52b765cc1e7192cee8_1

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Current segments inside the county only**

```sql
SELECT count(*) AS current_in_county
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/streets.parquet')
WHERE STATUS = 'Current' AND COUNTYLEFT = 'SAINT LOUIS COUNTY';
```

**The jurisdiction split, including the city segments**

```sql
SELECT COUNTYLEFT, count(*) AS segments
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/streets.parquet')
GROUP BY 1 ORDER BY segments DESC;
```

**How sparse the classification is, before you style on it**

```sql
SELECT coalesce(HWYCLASS, '(null)') AS hwyclass, count(*) AS segments
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/streets.parquet')
GROUP BY 1 ORDER BY segments DESC;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
