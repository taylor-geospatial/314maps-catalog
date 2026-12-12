# FEMA National Flood Hazard Layer (Missouri)

FEMA's flood zones for Missouri — the National Flood Hazard Layer's
`S_FLD_HAZ_AR` layer — as GeoParquet 2.0. 220,053 zones in 3,529,407 rows,
from the 97 county-wide deliveries FEMA publishes for the state.

**314maps holds no bytes of this data.** This directory is metadata only. The
files live at `parquetry.geomermaids.com`, and every asset `href` below is an
absolute URL into that host. 314maps describes the `state=MO` partition of a
national collection it does not host; see
[Provenance](#provenance-and-license) for who publishes what.

## What a row is

A row is a *piece* of a flood zone, not a whole zone. The upstream pipeline
cuts each FEMA polygon into pieces of at most 100 vertices so that a point
lookup tests a small polygon instead of a county-sized one. `piece_id` numbers
the pieces of a zone from 0, so `count(*) FILTER (piece_id = 0)` counts zones
and `count(*)` counts pieces.

FEMA's attributes are kept as delivered:

| Column | What it holds |
| --- | --- |
| `flood_zone` | FEMA `FLD_ZONE`: `A`, `AE`, `AH`, `AO`, `VE`, `X`, `D`, `OPEN WATER`, `AREA NOT INCLUDED` |
| `zone_subtype` | FEMA `ZONE_SUBTY`, e.g. `FLOODWAY`, `0.2 PCT ANNUAL CHANCE FLOOD HAZARD`; `NULL` when blank |
| `sfha` | FEMA `SFHA_TF`: inside the Special Flood Hazard Area (1 percent annual chance) |
| `static_bfe` | FEMA `STATIC_BFE`, feet in the zone's vertical datum; `NULL` where FEMA writes `-9999` |
| `dual_zone` | FEMA `DUAL_ZONE`: two zones overlap (`AR/A`…) |
| `source_feature_id` | FEMA's `FLD_AR_ID` for the zone the piece came from |
| `dfirm_id`, `county`, `state`, `fema_update_date` | which county delivery the row came from, and when FEMA published it |
| `risk`, `floodplain`, `subzone` | added upstream by Geomermaids, **not FEMA's**: a plain-language reading of zone and subtype |
| `geometry`, `bbox` | the piece outline, and its bounding box as the GeoParquet covering |

Geometry is NAD83 lon/lat (**EPSG:4269**), as FEMA delivers it — not EPSG:4326
like most of this catalog. Reprojection is a nominal shift at this scale, but
the declared CRS differs, so a join against a WGS84 layer should say so.

Counties are updated independently. `fema_update_date` across Missouri runs
from 2003-09-03 to 2026-11-12, so neighbouring counties can disagree at their
shared border because they were mapped years apart.

## What is listed here, and what is not

Five of the 97 Missouri deliveries are listed as `data`-role assets — the ones
whose footprint covers the St. Louis region:

| Asset | County | FEMA delivery | FEMA updated | Rows | Size |
| --- | --- | --- | --- | --- | --- |
| `data` | St. Louis | `29189C` | 2025-08-10 | 94,221 | 36.7 MB |
| `data-29183c` | St. Charles | `29183C` | 2024-08-25 | 86,213 | 33.1 MB |
| `data-29099c` | Jefferson | `29099C` | 2025-10-02 | 49,144 | 19.3 MB |
| `data-29071c` | Franklin | `29071C` | 2020-06-04 | 50,730 | 20.6 MB |
| `data-29113c` | Lincoln | `29113C` | 2018-10-05 | 24,710 | 9.3 MB |

FEMA has no separate county-wide delivery for the independent city of
St. Louis (FIPS 29510). The `29189C` St. Louis County delivery's footprint
covers the city, which is why `data` points at it.

The other 92 Missouri deliveries are reached two ways, without being listed
one by one:

- `partition:glob` — `s3://parquetry/nfhl/latest/state=MO/*.parquet`, through
  the anonymous S3 endpoint `s3.geomermaids.com`.
- the `index` asset — `counties.parquet`, one row per delivery file with its
  state, county, `dfirm_id`, FEMA date, row counts, byte size, sha256 and
  bbox. Filter it on `state = 'MO'`, then read the files it names.

## Provenance and license

- **Producer and licensor: the Federal Emergency Management Agency (FEMA).**
  FEMA produces the National Flood Hazard Layer and publishes it county by
  county through the [Flood Map Service Center](https://msc.fema.gov/portal/home).
- **Processor and host: Geomermaids.** Geomermaids assembles the county
  shapefile deliveries, cuts the zones into pieces, converts them to
  GeoParquet, and hosts the files and the upstream catalog at
  [geoparquet.geomermaids.com](https://geoparquet.geomermaids.com/).
- **314maps carries this metadata only.** The upstream collection is
  [`flood-hazard-areas`](https://parquetry.geomermaids.com/nfhl/catalog/flood-hazard-areas/collection.json),
  linked here as `rel: canonical`.

License: **CC-PDM-1.0**. Works of the United States federal government are not
subject to copyright protection in the United States
([17 U.S.C. 105](https://www.usa.gov/government-copyright)). What Geomermaids
changed is recorded in
[ATTRIBUTION.txt](https://parquetry.geomermaids.com/nfhl/latest/ATTRIBUTION.txt).

## Not for official use

This is **not a FEMA product** and **not the effective Flood Insurance Rate
Map**. Do not use it for flood zone determinations, insurance rating, or any
regulatory or legal purpose — use the
[FEMA Flood Map Service Center](https://msc.fema.gov/portal/home) for those.
FEMA has not reviewed, approved or endorsed this redistribution, and neither
FEMA nor Geomermaids is affiliated with 314maps.

## Querying it

See [AGENTS.md](./AGENTS.md) for worked DuckDB queries over the remote files,
including a flood-zone summary for the St. Louis region window.
