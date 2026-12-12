# AGENTS.md — St. Louis Gazetteer & Address Index

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/collection.json) — canonical source.

A [STAC Gazetteer v1.0.0](https://cholmes.github.io/stac-gazetteer/gazetteer/v1.0.0/)
names index for the St. Louis region: 786,159 rows, no geometry column, one
bounding box per name.

- **Parquet**: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/stlouis-gazetteer.parquet`
- **Collection**: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/collection.json`
- **Rows**: 786,159 in 192 row groups × 4,096 rows
- **Footer metadata**: 167,506 bytes (`gazetteer:footer_metadata_bytes`)
- **Sort guarantee**: strictly non-decreasing on the **UTF-8 bytes** of
  `name_norm` (`nfd-strip-marks-lower/1`), then `level`. Byte order, never
  locale collation.
- **Coordinates**: `bbox` struct (`xmin`, `ymin`, `xmax`, `ymax`), WGS84
  (EPSG:4326), float32.

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/stlouis-gazetteer.parquet' LIMIT 5;
```

Search by prefix, not by `LIKE`: a `>=`/`<` range on `name_norm` is what makes
the row-group statistics prunable, so one row group is read instead of the
whole file.

```sql
INSTALL httpfs; LOAD httpfs;
SELECT name, level, class, parent_name, bbox
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/stlouis-gazetteer.parquet')
WHERE name_norm >= 'market st' AND name_norm < 'market st~'
ORDER BY level, name
LIMIT 10;
```

Normalize the query the same way the column was built — NFD, strip combining
marks, lowercase, keep only letters, digits, space, apostrophe and hyphen,
collapse whitespace — or a prefix with punctuation in it will miss.

| Level | What it holds | Rows |
|---|---|---|
| 0 | Municipalities — the city and the county's incorporated places | 90 |
| 1 | Neighborhoods, wards (2020 and 2010), ZIP codes, election precincts, historic districts, police districts | 719 |
| 2 | Street names, historic landmarks, parks, schools, places | 19,568 |
| 3 | Street addresses | 765,782 |

Rank results by `level` (a municipality before a street before an address),
and use `parent_name` as the dropdown subtitle. `alt_of` marks an alias row
(`63103` for `ZIP 63103`, `W 2 P 3` for `Ward 2 Precinct 3`, the centerline's
`Forest Park Pky` for `Forest Park Pkwy`) — fold aliases onto their primary
before displaying, or the same place appears twice.

## Quirks

- Addresses are one row per distinct normalized name. A parcel addressed as a
  range also has a `1500-1598 Market St` row; a house number inside that
  range has no row of its own unless some other source has a point there.
- `source` says which collection a row came from. The Overture rows are
  Overture Maps Foundation data, not the city's (see the catalog's rule on
  `overture-*` collections), and the NAD rows are USDOT's.
- NAD has essentially no coverage inside the city limits — the city's parcels
  carry that, and NAD fills in the county and the exurbs.
- A NAD row's city is NAD's `Inc_Muni`, or its `Post_City` where NAD says
  `Unincorporated`. So `… , St. Louis, MO 63117` on a NAD row is the *postal*
  city; unincorporated St. Louis County addresses read that way. Rows inside
  the city limits come from `urban-development-and-planning/parcels`.
- The parks layer is the city's, and stale in places; `leisure-and-culture/parks`
  documents it.

## Links

- [View in the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/government/stlouis-gazetteer/collection.json)
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/)
- [STAC Gazetteer extension](https://cholmes.github.io/stac-gazetteer/gazetteer/v1.0.0/)

## Provenance

Derived index, not a mirror of one upstream file: built by
`tools/build_gazetteer.py` from the collections in the table above, the
St. Louis County mirror's `urban-planning/municipal-boundaries`, and the USDOT
National Address Database release 24 (Missouri), clipped to the region. Built
2026-12-12T11:54:26Z.
