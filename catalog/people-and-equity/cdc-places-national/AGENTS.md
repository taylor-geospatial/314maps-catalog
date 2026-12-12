# AGENTS.md — CDC PLACES (National)

Agent guide for one of the metadata-only stubs in 314maps whose data lives
somewhere else. Read [README.md](./README.md) first for what the data is;
this file is how to query it and what to watch out for.

## The one thing to know

Every `href` in `collection.json` is an absolute `https://` URL into
`data.source.coop/portolan-mirrors/us-federal-data`. There is no data in
this directory and there never will be — 314maps is a thin catalog. Do not
download the files into this repository, and do not "fix" a relative path
here: the paths are remote on purpose.

The host serves `Accept-Ranges: bytes` and `Access-Control-Allow-Origin: *`,
so DuckDB, a browser, and GDAL all read the file in place. Confirmed
2026-12-12 against `health/places_tract/places_tract.parquet`.

## Query it with DuckDB

`county_geoid` is the 5-digit county FIPS code. St. Louis County is `29189`
and the independent city of St. Louis is `29510`. This is the worked query —
two mayor-relevant measures, diabetes and the uninsured share, averaged by
jurisdiction:

```sql
SELECT county_geoid, count(*) AS tracts,
       round(avg(diabetes_crudeprev), 1) AS avg_diabetes,
       round(avg(access2_crudeprev), 1) AS avg_uninsured
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-federal-data/health/places_tract/places_tract.parquet')
WHERE county_geoid IN ('29189', '29510')
GROUP BY county_geoid
ORDER BY county_geoid;
```

Run on 2026-12-12 with DuckDB from a cold process, over the network:

```
┌──────────────┬────────┬──────────────┬───────────────┐
│ county_geoid │ tracts │ avg_diabetes │ avg_uninsured │
├──────────────┼────────┼──────────────┼───────────────┤
│ 29189        │    236 │         12.1 │           7.4 │
│ 29510        │    104 │         15.2 │          10.3 │
└──────────────┴────────┴──────────────┴───────────────┘
Run Time (s): real 1.629
```

236 St. Louis County tracts and 104 City of St. Louis tracts — both figures
unweighted means of tract-level crude prevalence, not population-weighted.
The city runs higher on both measures: 15.2% diabetes prevalence versus
12.1%, and 10.3% uninsured (ages 18–64) versus 7.4%. 1.63 s over a 14.3 MB
remote file.

The geometry-bearing alternative, for a quick map of the headline uninsured
and diabetes measures without a TIGER join:

```sql
INSTALL spatial; LOAD spatial;
SELECT geoid, county_name, diabetes_crudeprev, access2_crudeprev, geometry
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-federal-data/health/places_tract/places_tract_points.parquet')
WHERE county_geoid IN ('29189', '29510')
LIMIT 5;
```

## What the 314maps index says about this collection

- `data` — the absolute remote URL of the `data` asset, the whole national
  table. There is no per-state partition — PLACES is published as one
  national file per geography level.
- `bytes` — 14,320,156, the national file's size. `rows` — 83,522, every US
  tract with a PLACES estimate, from `table:row_count`.
- `spatial` — `false`. The main table has no geometry column; this
  collection is deliberately tabular, joined by `geoid`/`county_geoid`
  rather than filtered by bounding box (see README.md). The point-geometry
  `points` asset is mirrored alongside it but is not the collection's `data`
  asset — registering it with a `visual` role here would also misclassify
  this collection as spatial in 314maps' index builder, which is why it is
  listed with role `data` instead.
- `bbox` — the national extent, `[-179.231086, 18.905547, 179.859681,
  71.439786]`, not a St. Louis bbox, because the `data` asset really is the
  whole country. Filter `county_geoid` as shown above to reach St. Louis.
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Gotchas

- **A `NULL` is "no model estimate," never a zero.** 35 of the 40 measures
  have no estimate in one or more whole states; see README.md for the list.
  None of those states is Missouri, so this does not affect St. Louis
  tracts directly, but do not assume every measure in every row is
  populated nationwide.
- **These are crude (unadjusted) prevalences, not age-adjusted.** PLACES
  also publishes age-adjusted prevalence in its source release; this mirror
  carries the crude figures only (`*_crudeprev`), as the column names say.
- **Unweighted averages across tracts are not population-weighted.** The
  12.1%/15.2% diabetes figures above treat every tract equally regardless
  of population; weight by `total_population` for a population-
  representative figure.
- **`county_geoid` groups rows; it is not the join key for geometry.** Join
  on `geoid` (the tract FIPS) to TIGER/Line tract boundaries for mapping,
  not `county_geoid`, which only identifies which county a tract sits in.

## Keeping the metadata honest

`file:size`, `file:checksum`, `table:row_count` and the full `table:columns`
array for the `data` and `points` assets are mirrored verbatim from the
upstream `health/places_tract` collection, per Rule 1 in
[AGENTS.md § National stubs](../../AGENTS.md#national-stubs). Verified
independently on 2026-12-12 for the `data` asset:

```bash
curl -sI https://data.source.coop/portolan-mirrors/us-federal-data/health/places_tract/places_tract.parquet \
  | grep -i content-length         # 14320156  == file:size
```

The `sha256sum` half of the spot check was not repeated locally: the file is
well under this product's 200 MB streamed-checksum threshold, but the
upstream collection already publishes `file:checksum`, so it is mirrored
rather than recomputed, per Rule 1.

So the refresh procedure is: re-fetch the upstream `places_tract` collection
whenever CDC publishes a new PLACES release, and copy `file:size`,
`file:checksum`, `table:row_count`, `updated` and the extent straight
across.

## Thumbnail

This collection carries a `thumbnail` asset: a tract-level choropleth of
`diabetes_crudeprev` for the St. Louis metro's core-county tracts (GEOID
prefixes `29189`, `29510`, `29183`, `29099`, `17119`, `17163`), joined on
`geoid` to `census-acs-national`'s tract `geometry` (the same tract
GEOID, same vintage cartographic boundary, one fewer host than a fresh
TIGER fetch), with faint St. Louis County/City outlines for context.
Rendered by `tools/make_stub_thumbnails.py` (`render_cdc_places_national`)
in this repository and uploaded directly to this product's own publish
base — never committed as bytes under `catalog/`
(`tests/test_index.py::test_catalog_holds_no_data_bytes` still forbids
`.jpg`/`.png` there; the image lives only in the published S3 tree, at the
path its `href` names).

The upstream collection also publishes a thumbnail, rendered from the
diabetes default style, but it maps every tract in the country, not
St. Louis, so this stub does not point at it.
