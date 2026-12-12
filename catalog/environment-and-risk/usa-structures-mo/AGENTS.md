# AGENTS.md — USA Structures (Missouri)

Agent guide for one of the metadata-only stubs in 314maps whose data lives
somewhere else. Read [README.md](./README.md) first for what the data is;
this file is how to query it and what to watch out for.

## The one thing to know

The `href` in `collection.json` is an absolute `https://` URL into
`parquetry.geomermaids.com`. There is no data in this directory and there
never will be — 314maps is a thin catalog. Do not download the file into this
repository, and do not "fix" a relative path here: the path is remote on
purpose.

The host serves `Accept-Ranges: bytes` and
`Access-Control-Allow-Origin: *`, so DuckDB, a browser, and GDAL all read the
file in place. Confirmed 2026-12-12 against `state=MO/structures.parquet`.

## Query it with DuckDB

Missouri's footprints are the collection's one `data` asset. This is the
worked query — building counts, average LiDAR height, and modelled population
inside the St. Louis region window `[-90.75, 38.35, -89.95, 38.95]`, grouped
by occupancy class:

```sql
INSTALL httpfs; LOAD httpfs;

SELECT OCC_CLS,
       count(*)                 AS buildings,
       round(avg(HEIGHT), 1)    AS avg_height_m,
       sum(POP_MEDIAN)          AS modeled_pop
FROM read_parquet('https://parquetry.geomermaids.com/structures/latest/state=MO/structures.parquet')
WHERE bbox.xmin < -89.95 AND bbox.xmax > -90.75
  AND bbox.ymin < 38.95  AND bbox.ymax > 38.35
GROUP BY OCC_CLS
ORDER BY buildings DESC;
```

Run on 2026-12-12 with DuckDB from a cold process, over the network:

```
┌───────────────────┬───────────┬──────────────┬─────────────┐
│      OCC_CLS       │ buildings │ avg_height_m │ modeled_pop │
├───────────────────┼───────────┼──────────────┼─────────────┤
│ Residential        │    627622 │          5.0 │     1681336 │
│ Commercial         │     29982 │          5.4 │        NULL │
│ Industrial         │      5534 │          6.3 │        NULL │
│ Education          │      4184 │          6.5 │        NULL │
│ Unclassified       │      3275 │          6.8 │        NULL │
│ Assembly           │      3256 │          5.7 │        NULL │
│ Agriculture        │      2817 │          4.6 │        NULL │
│ Government         │      1955 │          6.7 │        NULL │
│ Utility and Misc   │       795 │          5.9 │        NULL │
└───────────────────┴───────────┴──────────────┴─────────────┘
Run Time (s): real 1.250
```

679,420 footprints in the window; 1,681,336 modelled residents across the
627,622 residential ones. `POP_MEDIAN` is `NULL` on every non-residential
occupancy class by design, not a data gap. **Always filter on `bbox` before
touching `geometry`** — it prunes row groups out of the 477 MB remote file,
which is how this comes back in a little over a second.

Confirming the file's own size and the St. Louis region bbox, both measured
2026-12-12:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT count(*) AS rows,
       min(bbox.xmin) AS xmin, min(bbox.ymin) AS ymin,
       max(bbox.xmax) AS xmax, max(bbox.ymax) AS ymax
FROM read_parquet('https://parquetry.geomermaids.com/structures/latest/state=MO/structures.parquet');
-- 3684221 | -95.75731 | 35.99594 | -89.1121 | 40.613083   (1.06 s)
```

The whole-state bbox above is what `extent.spatial.bbox` in
`collection.json` declares — Missouri's real footprint, not the national
collection's `[144.6134, -14.367669, -64.5773, 71.374685]`.

## What the 314maps index says about this collection

- `data` — the absolute remote URL of the `data` asset, Missouri's single
  file. There is only one file for the whole state, unlike the FEMA NFHL
  stub's five-of-97 county deliveries — no partial coverage to document.
- `bytes` — 477,426,862, the Missouri file's size. `rows` — 3,684,221, the
  whole state, from `table:row_count`.
- `crs` — `null`. The `geometry` column description says
  `lon/lat (OGC:CRS84)` in prose, not `EPSG:4326`, so `extract_crs`'s
  `EPSG:\d+` regex finds nothing — this is the upstream's own notation, not a
  gap this product introduces (`AGENTS.md`'s "Upstream metadata gaps" policy
  for the city catalog applies the same way here).
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Reaching the rest of the country

This stub covers only Missouri. The other 55 states and territories are
reached through the partition glob, through the anonymous S3 endpoint:

```sql
INSTALL httpfs; LOAD httpfs;
CREATE SECRET geomermaids (TYPE s3, ENDPOINT 's3.geomermaids.com',
                           URL_STYLE 'path', REGION 'us-east-1');
SELECT count(*) FROM 's3://parquetry/structures/latest/state=*/structures.parquet';
```

Or over HTTPS, one state at a time, by substituting the postal code in
`https://parquetry.geomermaids.com/structures/latest/state=<XX>/structures.parquet`.
There is no cross-state index file analogous to the NFHL stub's
`counties.parquet` — the upstream `structures` collection lists every state's
asset directly in its own `collection.json`.

## Gotchas

- **Population is modelled, not counted.** `POP_MEDIAN` is ORNL's estimate
  per residential building from block-group household sizes, not a census
  count of residents. It is `NULL` on every non-residential `OCC_CLS` and on
  the 0.2% of Missouri's residential footprints ORNL could not estimate.
- **OGC:CRS84, written in prose.** The declared CRS is lon/lat, equivalent to
  EPSG:4326/WGS84, but the column description does not spell out an EPSG
  code, so 314maps' `crs` field comes back `null`. Do not "fix" it here — fix
  belongs upstream if anywhere.
- **450 square feet is the floor.** Smaller structures are absent by FEMA's
  own capture rule, not filtered out downstream.
- **Vintage varies by state, not within it.** Missouri's whole delivery is
  one capture date, 2025-09-13 — unlike the FEMA NFHL stub, there is no
  per-county drift inside this file.

## Keeping the metadata honest

`file:size` and `file:checksum` for the `data` asset are mirrored from the
upstream `structures` collection, which Geomermaids maintains against FEMA's
published zips. Verified independently on 2026-12-12:

```bash
curl -sI https://parquetry.geomermaids.com/structures/latest/state=MO/structures.parquet \
  | grep -i content-length         # 477426862  == file:size
```

The `sha256sum` half of the spot check is not repeated here: the file is
477 MB, over this product's 200 MB streamed-checksum threshold for computing
one locally, so `file:checksum` is mirrored from the upstream
`collection.json` as published rather than recomputed — consistent with Rule
1 in [AGENTS.md § National stubs](../../AGENTS.md#national-stubs). The
`extent` bbox *is* independently computed here (see
[Query it with DuckDB](#query-it-with-duckdb)) because DuckDB only has to
scan the small `bbox` struct column's row-group statistics to get it, not the
whole file.

So the refresh procedure is: re-fetch the upstream `structures` collection's
`data-mo` asset, and copy `file:size`, `file:checksum`, `table:row_count` and
the vintage date straight across. Do not compute the checksum here — the
upstream already publishes it, and recomputing means downloading 477 MB that
314maps does not host.

## Thumbnail

This collection carries a `thumbnail` asset: a hexbin density plot of the
~679,000 region structure footprints (bbox centers only, not full
geometry — too many to draw individually), sequential yellow-orange-red
ramp, with faint St. Louis County/City outlines for context. Rendered by
`tools/make_stub_thumbnails.py` (`render_usa_structures_mo`) in this
repository and uploaded directly to this product's own publish base — never
committed as bytes under `catalog/`
(`tests/test_index.py::test_catalog_holds_no_data_bytes` still forbids
`.jpg`/`.png` there; the image lives only in the published S3 tree, at the
path its `href` names).

A PMTiles asset exists upstream
(`state=MO/structures.pmtiles`) but is deliberately **not** mirrored as an
asset here: registering a `visual`-role asset without a matching `style`
asset and a `rel: pmtiles` link trips two more findings, `PTL-VIZ-002` and
`PTL-VIZ-003`, that are not part of the accepted set. Reach the tiles file
directly at
`https://parquetry.geomermaids.com/structures/latest/state=MO/structures.pmtiles`
if a map view is ever added here; wiring it in properly would also mean
adding a `style` asset and the `rel: pmtiles` link, which this stub does not
attempt.
