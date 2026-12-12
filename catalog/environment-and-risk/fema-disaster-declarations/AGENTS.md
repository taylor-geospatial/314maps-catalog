# AGENTS.md — FEMA Disaster Declarations

Agent guide for one of the metadata-only stubs in 314maps whose data lives
somewhere else. Read [README.md](./README.md) first for what the data is;
this file is how to query it and what to watch out for.

## The one thing to know

Every `href` in `collection.json` is an absolute `https://` URL into
`data.source.coop/portolan-mirrors/us-federal-data`. There is no data in this
directory and there never will be — 314maps is a thin catalog. Do not
download the files into this repository, and do not "fix" a relative path
here: the paths are remote on purpose.

The host serves `Accept-Ranges: bytes` and `Access-Control-Allow-Origin: *`,
so DuckDB, a browser, and GDAL all read the files in place. Confirmed
2026-12-12 against `fema_disaster_declarations.parquet`.

## Query it with DuckDB

Missouri is FIPS state code `29`; St. Louis County is `189` and the
independent city of St. Louis is `510`. This is the worked query — every
declaration touching either, by designated area:

```sql
SELECT fips_county_code, designated_area, count(*) AS declarations
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-federal-data/hazards/fema_disaster_declarations/fema_disaster_declarations.parquet')
WHERE fips_state_code = '29' AND fips_county_code IN ('189', '510')
GROUP BY 1, 2
ORDER BY 1;
```

Run on 2026-12-12 with DuckDB from a cold process, over the network:

```
┌───────────────────┬─────────────────────┬──────────────┐
│ fips_county_code  │   designated_area    │ declarations │
├───────────────────┼─────────────────────┼──────────────┤
│ 189               │ St. Louis (County)   │            34 │
│ 510               │ St. Louis            │            25 │
└───────────────────┴─────────────────────┴──────────────┘
Run Time (s): real 1.360
```

34 declarations have named St. Louis County and 25 have named the city of
St. Louis by area code directly; this does **not** include statewide
Missouri declarations (`fips_county_code = '000'`), which also apply to both
— see [Gotchas](#gotchas). 1.36 s over a 3.9 MB remote file.

A map-ready version of the same idea, using the derived `county-rollup`
asset (already joined to TIGER county geometry):

```sql
INSTALL spatial; LOAD spatial;
SELECT county_geoid, NAMELSAD, declarations_since_2000_excl_biological,
       most_frequent_incident_type_excl_biological
FROM read_parquet('https://data.source.coop/portolan-mirrors/us-federal-data/hazards/fema_disaster_declarations/fema_disaster_declarations_county_rollup.parquet')
WHERE county_geoid IN ('29189', '29510');
-- 29189 St. Louis County  | 10 declarations since 2000 (excl. COVID-19) | Severe Storm
-- 29510 St. Louis city    |  8 declarations since 2000 (excl. COVID-19) | Severe Storm
```

## What the 314maps index says about this collection

- `data` — the absolute remote URL of the `data` asset, the whole national
  table (70,702 rows). There is no per-state partition — FEMA's declarations
  dataset is not split that way.
- `bytes` — 3,928,496, the national file's size. `rows` — 70,702, every
  declaration record in the country, from `table:row_count`.
- `spatial` — `false`. The main table has no geometry column; this
  collection is deliberately tabular, filtered by FIPS code rather than by
  bounding box (see README.md). The geometry-bearing `county-rollup` asset is
  mirrored alongside it but is not the collection's `data` asset.
- `bbox` — the national extent, `[-179.231086, -14.601813, 179.859681,
  71.439786]` (Guam to the Virgin Islands); not a Missouri or St. Louis
  bbox, because the `data` asset really is the whole country.
- `thumbnail` — the St. Louis region thumbnail; see [Thumbnail](#thumbnail).

## Gotchas

- **A statewide declaration does not carry a county code.** `fips_county_code
  = '000'` on a statewide row, with `designated_area` naming the state, not
  a county. The query above finds the 59 declarations that name St. Louis
  County or the city **directly**; it misses statewide Missouri
  declarations that also apply to both but are not filtered to county grain
  in the main table. The `county-rollup` asset's
  `declarations_total`/`declarations_since_2000` columns already fold
  statewide declarations into every county of the state — use that asset
  when "how many declarations has this county had" needs to include
  statewide ones.
- **`fips_county_code` is not unique by itself.** It repeats across states
  (Missouri's `189` is a different place from another state's `189`).
  Always filter on `fips_state_code` + `fips_county_code` together, or use
  the derived `county_geoid` column, which concatenates them.
- **Connecticut and Alaska have legacy/retired codes TIGER/Line no longer
  carries.** The upstream `crosswalk` asset (mirrored here as metadata) maps
  8 Connecticut legacy county codes and 12 Alaska code/area combinations to
  current TIGER GEOIDs where one exists. This does not affect Missouri or
  St. Louis, but matters for a nationwide query.
- **`county_geoid` is `NULL` on a tribal-area row too**, not just a
  statewide one (`area_scope = 'tribal'`). Tribal-area rows are also
  excluded from the `county-rollup` asset's counts.

## Keeping the metadata honest

`file:size`, `file:checksum`, `table:row_count` and the full `table:columns`
array for the `data`, `county-rollup` and `crosswalk` assets are mirrored
verbatim from the upstream `fema_disaster_declarations` collection, per
Rule 1 in [AGENTS.md § National stubs](../../AGENTS.md#national-stubs).
Verified independently on 2026-12-12 for the `data` asset:

```bash
curl -sI https://data.source.coop/portolan-mirrors/us-federal-data/hazards/fema_disaster_declarations/fema_disaster_declarations.parquet \
  | grep -i content-length         # 3928496  == file:size
```

The `sha256sum` half of the spot check was not repeated locally: the main
table is under the 200 MB streamed-checksum threshold, but the upstream
collection already publishes `file:checksum`, so it is mirrored rather than
recomputed, consistent with Rule 1.

So the refresh procedure is: re-fetch the upstream collection whenever FEMA
adds a new declaration (OpenFEMA refreshes continuously — `last_refresh` in
the table is per-row), and copy `file:size`, `file:checksum`,
`table:row_count`, `updated` and the extent straight across for the three
mirrored assets.

## Thumbnail

This collection carries a `thumbnail` asset: a choropleth of
`declarations_since_2000_excl_biological` for the St. Louis metro's 11
counties, from the `county-rollup` asset (already joined to TIGER county
geometry), with faint St. Louis County/City outlines for context. Rendered
by `tools/make_stub_thumbnails.py` (`render_fema_disaster_declarations`) in
this repository and uploaded directly to this product's own publish base —
never committed as bytes under `catalog/`
(`tests/test_index.py::test_catalog_holds_no_data_bytes` still forbids
`.jpg`/`.png` there; the image lives only in the published S3 tree, at the
path its `href` names).

The upstream collection also publishes a thumbnail rendered from the
`county-rollup` asset's default style, but it is a national choropleth, not
a St. Louis-framed one, so this stub does not point at it.
