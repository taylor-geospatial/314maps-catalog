# AGENTS.md — FEMA National Flood Hazard Layer (Missouri)

Agent guide for the one collection in 314maps that is a **metadata-only stub
over data hosted somewhere else**. Read [README.md](./README.md) first for what
the data is; this file is how to query it and what to watch out for.

## The one thing to know

Every `href` in `collection.json` is an absolute `https://` URL into
`parquetry.geomermaids.com`. There are no bytes in this directory and there
never will be — 314maps is a thin catalog. Do not download the files into this
repository, and do not "fix" a relative path here: the paths are remote on
purpose.

The host serves `Accept-Ranges: bytes` and
`Access-Control-Allow-Origin: *`, so DuckDB, a browser, and GDAL all read the
files in place. Confirmed 2026-12-12 against
`state=MO/29189C.parquet`.

## Query it with DuckDB

The five deliveries that cover the St. Louis region are the collection's
`data`-role assets. This is the worked query — flood-zone pieces and zones
inside the St. Louis region window `[-90.75, 38.35, -89.95, 38.95]`, grouped
by the upstream `risk` reading:

```sql
INSTALL httpfs; LOAD httpfs;

SELECT risk,
       count(*)                      AS pieces,
       count(*) FILTER (piece_id = 0) AS zones
FROM read_parquet([
  'https://parquetry.geomermaids.com/nfhl/latest/state=MO/29189C.parquet',  -- St. Louis
  'https://parquetry.geomermaids.com/nfhl/latest/state=MO/29183C.parquet',  -- St. Charles
  'https://parquetry.geomermaids.com/nfhl/latest/state=MO/29099C.parquet',  -- Jefferson
  'https://parquetry.geomermaids.com/nfhl/latest/state=MO/29071C.parquet',  -- Franklin
  'https://parquetry.geomermaids.com/nfhl/latest/state=MO/29113C.parquet'   -- Lincoln
])
WHERE bbox.xmin < -89.95 AND bbox.xmax > -90.75
  AND bbox.ymin < 38.95  AND bbox.ymax > 38.35
GROUP BY risk
ORDER BY pieces DESC;
```

Run on 2026-12-12 with DuckDB from a cold process, over the network:

```
┌────────────────────────┬────────┬───────┐
│          risk          │ pieces │ zones │
├────────────────────────┼────────┼───────┤
│ 0.2 percent flood zone │  71870 │  7545 │
│ 1 percent flood zone   │  48010 │  4729 │
│ minimal                │  47275 │   748 │
│ unmapped               │      1 │     1 │
└────────────────────────┴────────┴───────┘
Run Time (s): real 0.573
```

167,156 pieces of 13,023 flood zones in the window, in 0.573 s cold / 0.504 s
warm. It is that fast because the filter is on the `bbox` covering column, so
DuckDB prunes row groups and range-requests only the bytes it needs out of
119 MB of remote parquet. **Always filter on `bbox` before touching
`geometry`.**

A point-in-zone lookup, which is what a flood question usually is:

```sql
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;

SELECT county, flood_zone, zone_subtype, sfha, risk
FROM read_parquet('https://parquetry.geomermaids.com/nfhl/latest/state=MO/29189C.parquet')
WHERE bbox.xmin <= -90.44897 AND bbox.xmax >= -90.44897   -- prune row groups first
  AND bbox.ymin <=  38.55625 AND bbox.ymax >=  38.55625
  AND ST_Within(ST_Point(-90.44897, 38.55625), geometry); -- then test the polygon
-- St. Louis | AE | NULL | true | 1 percent flood zone     (0.351 s)
```

A point with no row is a point outside every mapped zone, not an error: the
deliveries cover mapped areas, and there are gaps between them.

## Reaching all 97 Missouri deliveries

`read_parquet` over an `https://` glob does not work — HTTP cannot be listed.
Two paths that do:

```sql
-- 1. the partition glob, through the anonymous S3 endpoint
INSTALL httpfs; LOAD httpfs;
CREATE SECRET geomermaids (TYPE s3, ENDPOINT 's3.geomermaids.com',
                           URL_STYLE 'path', REGION 'us-east-1');
SELECT count(*) FROM 's3://parquetry/nfhl/latest/state=MO/*.parquet';
-- 3529407 rows across the 97 deliveries, in 1.5 s (2026-12-12)

-- 2. the index asset: one row per delivery file, 403 KB
SELECT county, dfirm_id, path, fema_update_date, features, zones, bytes
FROM 'https://parquetry.geomermaids.com/nfhl/latest/counties.parquet'
WHERE state = 'MO'
ORDER BY county;
```

The index route is the cheap one, and the honest one when a question only
needs a few counties: filter it, then `read_parquet` the `path` values it
returns, prefixed with `https://parquetry.geomermaids.com/nfhl/latest/`.

## What the 314maps index says about this collection

`index.json` carries one record per collection, and for a partitioned stub two
of its fields are about the `data` asset alone, not about Missouri:

- `data` — the absolute remote URL of the `data` asset,
  `…/state=MO/29189C.parquet`. The app's download and query links point
  straight at the host, never at 314maps.
- `bytes` — 36,733,578, the size of that one file. All 97 Missouri deliveries
  are 1,367,128,141 bytes. Do not read `bytes` as the size of the collection.
- `rows` — 3,529,407, which *is* all of Missouri, from `table:row_count`.
- `crs` — `EPSG:4269`, read out of the `geometry` column description.
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Gotchas

- **A row is a piece, not a zone.** `count(*)` counts pieces. Count zones with
  `count(*) FILTER (piece_id = 0)`, or
  `count(DISTINCT (dfirm_id, source_feature_id))`. `source_feature_id` is not
  unique across counties.
- **EPSG:4269, not 4326.** Geometry is NAD83 lon/lat as FEMA delivers it. The
  rest of this catalog is mostly WGS84. The shift is nominal at this scale,
  but say so in any join.
- **Counties disagree at their borders.** `fema_update_date` for Missouri runs
  2003-09-03 to 2026-11-12. Two adjacent deliveries can be two decades apart.
- **`static_bfe` is `NULL`, not `-9999`.** Upstream already cleaned FEMA's
  sentinel.
- **Not the regulatory map.** Never answer a flood-zone determination,
  insurance rating, or permitting question from this collection. Point at the
  [FEMA Flood Map Service Center](https://msc.fema.gov/portal/home).

## Keeping the metadata honest

The five `file:size` / `file:checksum` values are mirrored from the upstream
collection, which Geomermaids re-checks against FEMA's list daily; a delivery
FEMA republishes replaces its file, and the checksum changes with it. Verified
independently on 2026-12-12 for the `data` asset:

```bash
curl -sI https://parquetry.geomermaids.com/nfhl/latest/state=MO/29189C.parquet \
  | grep -i content-length         # 36733578  == file:size
curl -sL https://parquetry.geomermaids.com/nfhl/latest/state=MO/29189C.parquet \
  | sha256sum                      # 7f9805...e019, i.e. file:checksum minus the '1220' multihash prefix
```

So the refresh procedure is: re-fetch the upstream `collection.json`, and copy
`file:size`, `file:checksum`, `updated` and `checked` for the five assets, plus
`table:row_count`, `partition:file_count` and the extent, straight across. Do
not compute them here — the upstream already publishes them, and recomputing
means downloading 1.37 GB that 314maps does not host.

## Thumbnail

This collection carries a `thumbnail` asset: flood zones in the St. Louis
region window (`[-90.75, 38.35, -89.95, 38.95]`), colored by risk class (1%
annual chance, 0.2% annual chance, floodway), with faint St. Louis
County/City outlines for context. It is rendered by
`tools/make_stub_thumbnails.py` (`render_fema_nfhl_mo`) in this repository
and uploaded directly to this product's own publish base — never committed
as bytes under `catalog/` (`tests/test_index.py::test_catalog_holds_no_data_bytes`
still forbids `.jpg`/`.png` there; the image lives only in the published S3
tree, at the path its `href` names).

The upstream collection also publishes its own
[`thumbnail.png`](https://parquetry.geomermaids.com/nfhl/catalog/flood-hazard-areas/thumbnail.png),
but it renders the contiguous United States, not Missouri, so this stub does
not point at it — it would put a national map on a Missouri card.
