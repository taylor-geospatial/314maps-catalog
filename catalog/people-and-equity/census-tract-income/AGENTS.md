# AGENTS.md — Median Household Income — Census Tracts (National)

Agent guide for one of the metadata-only stubs in 314maps whose data lives
somewhere else. Read [README.md](./README.md) first for what the data is;
this file is how to query it and what to watch out for.

## The one thing to know

Every `href` in `collection.json` is an absolute `https://` URL into
`data.source.coop/portolan-mirrors/us-census-catalog`. There is no data in
this directory and there never will be — 314maps is a thin catalog. Do not
download the files into this repository, and do not "fix" a relative path
here: the paths are remote on purpose.

The host serves `Accept-Ranges: bytes` and `Access-Control-Allow-Origin: *`,
so DuckDB, a browser, and GDAL all read the file in place. Confirmed
2026-12-13 against `tracts/tract-income/tract-income.parquet`.

## Query it with DuckDB

`geoid` is the 11-digit tract FIPS code: state (2) + county (3) + tract (6).
St. Louis City tracts start `29510`; St. Louis County tracts start `29189`.
This is the worked query — median household income, overall (not
disaggregated by race), for every tract in both, highest first:

```sql
INSTALL httpfs; LOAD httpfs;

SELECT geoid, name, population, median_hh_income, median_hh_income_moe,
       median_hh_income_cv
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-income/tract-income.parquet')
WHERE geoid LIKE '29189%' OR geoid LIKE '29510%'
ORDER BY median_hh_income DESC
LIMIT 8;
```

Run on 2026-12-13 with DuckDB from a cold process, over the network:

```
┌─────────────┬───────────────────────────────────────────────────┬────────────┬───────────────────┬───────────────────────┬──────────────────────┐
│    geoid    │                         name                       │ population │ median_hh_income  │ median_hh_income_moe  │ median_hh_income_cv  │
├─────────────┼───────────────────────────────────────────────────┼────────────┼───────────────────┼───────────────────────┼──────────────────────┤
│ 29189221627 │ Census Tract 2216.27, St. Louis County, Missouri   │       6307 │          250001.0 │                  NULL │                 NULL │
│ 29189215400 │ Census Tract 2154, St. Louis County, Missouri      │       5818 │          250001.0 │                  NULL │                 NULL │
│ 29189215302 │ Census Tract 2153.02, St. Louis County, Missouri   │       3082 │          228523.0 │               64031.0 │                 0.17 │
│ 29189215234 │ Census Tract 2152.34, St. Louis County, Missouri   │       1641 │          217670.0 │               91737.0 │                0.256 │
│ 29189217500 │ Census Tract 2175, St. Louis County, Missouri      │       5571 │          213679.0 │               38527.0 │                 0.11 │
│ 29189217701 │ Census Tract 2177.01, St. Louis County, Missouri   │       5923 │          212727.0 │               68761.0 │                0.196 │
│ 29189221629 │ Census Tract 2216.29, St. Louis County, Missouri   │       6281 │          212614.0 │               39426.0 │                0.113 │
│ 29189217600 │ Census Tract 2176, St. Louis County, Missouri      │       7466 │          205368.0 │               39067.0 │                0.116 │
└─────────────┴───────────────────────────────────────────────────┴────────────┴───────────────────┴───────────────────────┴──────────────────────┘
Run Time (s): real 2.607
```

All 8 of the top tracts by this measure happen to fall in St. Louis County
rather than the City of St. Louis — the two `250001.0` values with a `NULL`
margin of error are ACS's published top-code (the "$250,000 or more" jam
value never carries a margin of error).

Aggregated across both jurisdictions:

```sql
SELECT count(*) AS tracts,
       round(median(median_hh_income), 0) AS median_of_medians,
       round(avg(median_hh_income), 0) AS avg_median
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-income/tract-income.parquet')
WHERE geoid LIKE '29189%' OR geoid LIKE '29510%';
```

```
┌────────┬───────────────────┬────────────┐
│ tracts │ median_of_medians │ avg_median │
├────────┼───────────────────┼────────────┤
│    340 │           72577.0 │    80547.0 │
└────────┴───────────────────┴────────────┘
Run Time (s): real 1.504
```

340 tracts across the city and county combined. "Median of medians" here
means `median()` applied across the 340 tracts' own already-published
medians, not a recomputed county- or region-level median income — a median
cannot be aggregated from medians, so this is a convenient cross-tract
summary statistic, not a substitute for a real county-level ACS estimate
(see [Gotchas](#gotchas)).

## What the 314maps index says about this collection

- `data` — the absolute remote URL of the `data` asset, the whole national
  table. There is no per-state partition — the Census Bureau and this
  mirror publish ACS tract indicators as one national file per theme.
- `bytes` — 59,663,585, the national file's size. `rows` — 85,184, every US
  and Puerto Rico tract, from `table:row_count`.
- `spatial` — `true`. `crs` — `EPSG:4326`, read from the `geometry` column's
  description.
- `bbox` — the national extent, `[-179.146711, 17.88329, -65.221081,
  71.387815]`, not a St. Louis bbox, because the `data` asset really is the
  whole country. Filter `geoid` as shown above to reach St. Louis.
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Gotchas

- **`median_hh_income` cannot be aggregated across tracts.** A median is not
  additive: there is no way to combine the medians of two tracts into the
  median of their union. The `median()`/`avg()` figures above are a
  convenient cross-tract summary, not a county-level ACS estimate — for a
  real county-level figure, query the Census Bureau's county-level product
  directly rather than aggregating this one.
- **`250001.0` is a top-code, not a real value.** ACS publishes household
  income above $250,000 as a single jam value, `$250,000 or more`, encoded
  here as `250001`, always with a `NULL` margin of error. Do not treat it as
  a literal dollar estimate — it marks "at least this high", and two tracts
  that are both top-coded are not necessarily close in actual income.
- **`median_hh_income` is NULL on 1.59% of tracts.** Wherever the ACS sample
  is too small to publish a median at all. Read NULL as "not published
  here", never as zero.
- **A `NULL` margin of error can mean a small sample or a top-code, not an
  error.** See the top-code note above; a non-top-coded `NULL` usually means
  too few sample cases to estimate a margin reliably, while the point
  estimate may still be populated.
- **This is a 5-year rolling estimate (2020–2024), not a single year.** A
  tract's `median_hh_income` reflects conditions across that whole window,
  not 2024 alone, and will not show a sudden single-year change.
- **`geoid` prefix matching needs the full 5-digit county code.** `29189%`
  is correct; a shorter or longer prefix will silently match the wrong
  tracts or none.

## Keeping the metadata honest

`file:size`, `file:checksum`, `table:row_count`, `license` and the full
`table:columns` array are mirrored verbatim from the upstream
`tracts/tract-income` collection, per Rule 1 in
[AGENTS.md § National stubs](../../AGENTS.md#national-stubs). Verified
independently on 2026-12-13 for the `data` asset:

```bash
curl -sI https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-income/tract-income.parquet \
  | grep -i content-length         # 59663585  == file:size
```

```
content-length: 59663585
accept-ranges: bytes
access-control-allow-origin: *
```

The `sha256sum` half of the spot check was not repeated locally: the file is
under this product's 200 MB streamed-checksum threshold, but the upstream
collection already publishes `file:checksum`, so it is mirrored rather than
recomputed, per Rule 1.

So the refresh procedure is: re-fetch the upstream `tract-income` collection
whenever the Census Bureau releases a new ACS 5-year vintage, and copy
`file:size`, `file:checksum`, `table:row_count`, `updated` and the extent
straight across.

## Thumbnail

This collection carries a `thumbnail` asset: a tract-level choropleth of
`median_hh_income` for the tracts whose GEOID starts with `29189`, `29510`,
`29183`, `29099`, `17119` or `17163` (the St. Louis metro's core counties),
with faint St. Louis County/City outlines for context. Rendered by
`tools/make_stub_thumbnails.py` (`render_census_tract_income`) in this
repository and uploaded directly to this product's own publish base — never
committed as bytes under `catalog/`
(`tests/test_index.py::test_catalog_holds_no_data_bytes` still forbids
`.jpg`/`.png` there; the image lives only in the published S3 tree, at the
path its `href` names).

`tract-income` carries its own `geometry` column, but the renderer joins
`median_hh_income` to geometry from `census-acs-national`'s own data asset
(`tract-wellbeing`) by `geoid` instead — the same join pattern
`render_cdc_places_national` already uses in this script, kept consistent
across the group's renderers rather than adding a second, income-specific
geometry read.

The upstream collection also publishes a thumbnail (`styles/default.json`,
median household income, viridis), but it renders every tract in the
country, not St. Louis, so this stub does not point at it.
