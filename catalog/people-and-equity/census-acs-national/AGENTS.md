# AGENTS.md — American Community Survey (National)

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
2026-12-12 against `tracts/tract-wellbeing/tract-wellbeing.parquet`.

## Query it with DuckDB

`geoid` is the 11-digit tract FIPS code: state (2) + county (3) + tract (6).
St. Louis City tracts start `29510`; St. Louis County tracts start `29189`.
This is the worked query — a mayor-relevant measure, uninsured share, for
every tract in both:

```sql
INSTALL httpfs; LOAD httpfs;

SELECT geoid, name, population, pct_uninsured, pct_uninsured_moe,
       pct_with_disability
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-wellbeing/tract-wellbeing.parquet')
WHERE geoid LIKE '29189%' OR geoid LIKE '29510%'
ORDER BY pct_uninsured DESC
LIMIT 8;
```

Run on 2026-12-12 with DuckDB from a cold process, over the network:

```
┌─────────────┬──────────────────────────────────────────────────┬────────────┬───────────────┬───────────────────┬─────────────────────┐
│    geoid    │                        name                        │ population │ pct_uninsured │ pct_uninsured_moe │ pct_with_disability │
├─────────────┼──────────────────────────────────────────────────┼────────────┼───────────────┼───────────────────┼─────────────────────┤
│ 29189214700 │ Census Tract 2147, St. Louis County, Missouri      │       7794 │          28.6 │              5.86 │               12.78 │
│ 29189212002 │ Census Tract 2120.02, St. Louis County, Missouri   │       2572 │         26.63 │             16.66 │               21.46 │
│ 29510107200 │ Census Tract 1072, St. Louis city, Missouri        │        596 │         26.17 │             17.96 │                30.2 │
│ 29510110100 │ Census Tract 1101, St. Louis city, Missouri        │       1843 │         26.15 │             11.74 │                 40.8 │
└─────────────┴──────────────────────────────────────────────────┴────────────┴───────────────┴───────────────────┴─────────────────────┘
Run Time (s): real 2.441
```

(Table truncated to 4 of the 8 returned rows above.) 2.44 s over a 59.7 MB
remote file; the ORDER BY forces a column-store scan of `pct_uninsured`
across all 85,184 tracts, not just the St. Louis ones, which is why it is
slower than a pure `geoid LIKE` filter would be.

Aggregated across both jurisdictions:

```sql
SELECT count(*) AS tracts, round(avg(pct_uninsured), 2) AS avg_uninsured
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-wellbeing/tract-wellbeing.parquet')
WHERE geoid LIKE '29189%' OR geoid LIKE '29510%';
-- 340 tracts | avg_uninsured 7.1   (1.2 s)
```

340 tracts across the city and county combined, average uninsured share
7.1% (unweighted mean of tract percentages, not population-weighted).

## What the 314maps index says about this collection

- `data` — the absolute remote URL of the `data` asset, the whole national
  table. There is no per-state partition — the Census Bureau and this
  mirror publish ACS tract indicators as one national file per theme.
- `bytes` — 56,402,330, the national file's size. `rows` — 85,184, every US
  and Puerto Rico tract, from `table:row_count`.
- `spatial` — `true`. `crs` — `EPSG:4326`, read from the `geometry` column's
  description, which (unlike the FEMA stubs in this catalog) does spell out
  the EPSG code.
- `bbox` — the national extent, `[-179.146711, 17.88329, -65.221081,
  71.387815]`, not a St. Louis bbox, because the `data` asset really is the
  whole country. Filter `geoid` as shown above to reach St. Louis.
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Gotchas

- **A `NULL` margin of error can mean a small sample, not an error.** Where
  the ACS has too few sample cases to estimate a margin of error reliably,
  `*_moe` comes back `NULL` while the point estimate may still be populated.
- **Unweighted averages across tracts are not population-weighted.** The
  7.1% figure above treats a 500-person tract and a 15,000-person tract
  identically. Weight by `population` for a population-representative
  figure.
- **This is a 5-year rolling estimate (2020–2024), not a single year.** A
  tract's `pct_uninsured` reflects conditions across that whole window, not
  2024 alone, and will not show a sudden single-year change.
- **`geoid` prefix matching needs the full 5-digit county code.** `29189%`
  is correct; a shorter or longer prefix will silently match the wrong
  tracts or none.

## Keeping the metadata honest

`file:size`, `file:checksum`, `table:row_count`, `license` and the full
`table:columns` array are mirrored verbatim from the upstream
`tracts/tract-wellbeing` collection, per Rule 1 in
[AGENTS.md § National stubs](../../AGENTS.md#national-stubs). Verified
independently on 2026-12-12 for the `data` asset:

```bash
curl -sI https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-wellbeing/tract-wellbeing.parquet \
  | grep -i content-length         # 56402330  == file:size
```

The `sha256sum` half of the spot check was not repeated locally: the file is
under this product's 200 MB streamed-checksum threshold, but the upstream
collection already publishes `file:checksum`, so it is mirrored rather than
recomputed, per Rule 1.

So the refresh procedure is: re-fetch the upstream `tract-wellbeing`
collection whenever the Census Bureau releases a new ACS 5-year vintage, and
copy `file:size`, `file:checksum`, `table:row_count`, `updated` and the
extent straight across.

## Thumbnail

This collection carries a `thumbnail` asset: a tract-level choropleth of
`pct_uninsured` for the tracts whose GEOID starts with `29189`, `29510`,
`29183`, `29099`, `17119` or `17163` (the St. Louis metro's core counties),
using this collection's own tract `geometry` column, with faint St. Louis
County/City outlines for context. Rendered by
`tools/make_stub_thumbnails.py` (`render_census_acs_national`) in this
repository and uploaded directly to this product's own publish base — never
committed as bytes under `catalog/`
(`tests/test_index.py::test_catalog_holds_no_data_bytes` still forbids
`.jpg`/`.png` there; the image lives only in the published S3 tree, at the
path its `href` names).

The upstream collection also publishes a thumbnail, but it renders every
tract in the country, not St. Louis, so this stub does not point at it.
