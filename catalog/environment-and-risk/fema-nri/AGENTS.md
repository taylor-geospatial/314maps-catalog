# AGENTS.md — FEMA National Risk Index (Counties)

Agent guide for one of the metadata-only stubs in 314maps whose data lives
somewhere else. Read [README.md](./README.md) first for what the data is;
this file is how to query it and what to watch out for.

## The one thing to know

Every `href` in `collection.json` is an absolute `https://` URL into
`parquetry.geomermaids.com`. There is no data in this directory and there
never will be — 314maps is a thin catalog. Do not download the files into
this repository, and do not "fix" a relative path here: the paths are remote
on purpose.

The host serves `Accept-Ranges: bytes` and `Access-Control-Allow-Origin: *`,
so DuckDB, a browser, and GDAL all read the file in place. Confirmed
2026-12-12 against `v1.20/counties.parquet`.

## Query it with DuckDB

St. Louis City (`29510`) and St. Louis County (`29189`) are two rows in the
national table, keyed by `STCOFIPS`:

```sql
INSTALL httpfs; LOAD httpfs;

SELECT STCOFIPS, COUNTY, STATE, POPULATION, RISK_SCORE, RISK_RATNG,
       EAL_RATNG, SOVI_RATNG, RESL_RATNG
FROM read_parquet('https://parquetry.geomermaids.com/nri/v1.20/counties.parquet')
WHERE STCOFIPS IN ('29189', '29510')
ORDER BY STCOFIPS;
```

Run on 2026-12-12 with DuckDB from a cold process, over the network:

```
┌──────────┬───────────┬──────────┬─────────────┬────────────┬──────────────────┬──────────────────┬──────────────────┬──────────────────┐
│ STCOFIPS │  COUNTY   │  STATE   │ POPULATION  │ RISK_SCORE │    RISK_RATNG     │     EAL_RATNG     │    SOVI_RATNG     │    RESL_RATNG     │
├──────────┼───────────┼──────────┼─────────────┼────────────┼──────────────────┼──────────────────┼──────────────────┼──────────────────┤
│ 29189    │ St. Louis │ Missouri │     1003734 │      99.33 │ Relatively High   │ Relatively High   │ Relatively Low    │ Relatively High   │
│ 29510    │ St. Louis │ Missouri │      301414 │      98.70 │ Relatively High   │ Relatively High   │ Relatively High   │ Relatively High   │
└──────────┴───────────┴──────────┴─────────────┴────────────┴──────────────────┴──────────────────┴──────────────────┴──────────────────┘
Run Time (s): real 1.649
```

Both county equivalents land in the top 2% nationally for composite risk
(`RISK_SCORE` 99.33 and 98.70), but their social vulnerability ratings split:
St. Louis County rates `Relatively Low` while the independent city rates
`Relatively High` — the same risk exposure lands on populations with very
different capacity to absorb it. 2 rows in 1.65 s over a 132 MB remote file —
cheap because the query reads two STCOFIPS values out of 3,232, not the whole
table.

A per-hazard breakdown for the city, the hazard this catalog's other stub
(`fema-nfhl-mo`) covers in detail:

```sql
SELECT RFLD_RISKS AS riverine_flood_score, RFLD_RISKR AS riverine_flood_rating,
       CFLD_RISKS AS coastal_flood_score, HRCN_RISKS AS hurricane_score,
       TRND_RISKS AS tornado_score, TRND_RISKR AS tornado_rating
FROM read_parquet('https://parquetry.geomermaids.com/nri/v1.20/counties.parquet')
WHERE STCOFIPS = '29510';
-- riverine_flood_score 92.73 (Relatively High) | tornado_score 97.5 (Very High)   (0.9 s)
```

## What the 314maps index says about this collection

- `data` — the absolute remote URL of the `data` asset, the whole national
  counties table. There is no per-state partition to pick from, unlike the
  FEMA NFHL or USA Structures stubs — the NRI publishes one file per
  geography level for the whole country.
- `bytes` — 132,560,594, the national file's size. `rows` — 3,232, every US
  county or county equivalent, from `table:row_count`.
- `bbox` — the national extent, `[144.6179, -14.373775, -64.5651,
  71.361351]`, not a Missouri or St. Louis bbox. This is honest, not a bug:
  the `data` asset really is the whole country, because FEMA does not
  publish the NRI one state at a time. Filter the two STCOFIPS values above
  to reach St. Louis.
- `crs` — `null`. The `geometry` column description says
  `lon/lat (OGC:CRS84), reprojected from FEMA's Web Mercator` in prose, not
  `EPSG:4326`, so `extract_crs`'s `EPSG:\d+` regex finds nothing — the
  upstream's own notation, not a gap introduced here.
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Gotchas

- **Compare counties with counties.** `RISK_SCORE` and every other `_SCORE`
  column are percentiles among counties specifically. The sibling `tracts`
  collection scores tracts separately; the two scales are not comparable row
  for row.
- **A `NULL` rating is "No Rating, Insufficient Data," not a zero.** FEMA
  withholds a rating where it has insufficient data for that hazard in that
  county, which is different from a genuinely low risk.
- **`STCOFIPS` `29510` is the independent city, not a county inside
  `29189`.** St. Louis City and St. Louis County are separate jurisdictions
  (see the root [AGENTS.md § the city/county split](../../AGENTS.md)); do
  not sum or average the two rows as though one contained the other.
- **This is a screening tool.** Never answer a property-level or
  regulatory-grade risk question from this collection — see
  [README.md § Not a property-level assessment](./README.md#not-a-property-level-assessment).

## Keeping the metadata honest

`file:size`, `file:checksum`, `table:row_count`, `version` and the full
466-column `table:columns` array are mirrored verbatim from the upstream
`counties` collection — copied, not retyped, straight from its
`collection.json` — per Rule 1 in
[AGENTS.md § National stubs](../../AGENTS.md#national-stubs). The column
list is long because FEMA publishes 466 columns at this level (18 hazards
times several columns each, plus the composite indices); trimming it would
mean inventing which columns matter, which is not this product's call to
make. Verified independently on 2026-12-12 for the `data` asset:

```bash
curl -sI https://parquetry.geomermaids.com/nri/v1.20/counties.parquet \
  | grep -i content-length         # 132560594  == file:size
```

The `sha256sum` half of the spot check was not repeated locally: FEMA's own
pipeline through Geomermaids already publishes `file:checksum` in the
upstream `collection.json`, and Rule 1 says mirror it rather than
recomputing — recomputing would mean downloading 132 MB that 314maps does
not host.

So the refresh procedure is: re-fetch the upstream `counties` collection, and
copy `file:size`, `file:checksum`, `table:row_count`, `version`, `updated`
and the extent straight across whenever FEMA republishes a National Risk
Index version.

## Thumbnail

This collection carries a `thumbnail` asset: a `RISK_SCORE` choropleth for
the 11 Missouri and Illinois counties of the St. Louis metro (its own
`geometry` column, no TIGER join needed), with faint St. Louis County/City
outlines for context. Rendered by `tools/make_stub_thumbnails.py`
(`render_fema_nri`) in this repository and uploaded directly to this
product's own publish base — never committed as bytes under `catalog/`
(`tests/test_index.py::test_catalog_holds_no_data_bytes` still forbids
`.jpg`/`.png` there; the image lives only in the published S3 tree, at the
path its `href` names).

The upstream collection also publishes its own
[`thumbnail.png`](https://parquetry.geomermaids.com/nri/v1.20/thumbnail.png),
but it renders every county in the country by `RISK_RATNG`, not St. Louis, so
this stub does not point at it.
