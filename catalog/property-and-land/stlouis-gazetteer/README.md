# St. Louis Gazetteer & Address Index

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/collection.json) — canonical source.

A searchable names index for the St. Louis region — 786,159 rows, each a name
and a bounding box — built from this mirror's own collections plus the
St. Louis County municipal boundaries and the USDOT National Address
Database. Explore it in the
[St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/government/stlouis-gazetteer/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![gazetteer](https://img.shields.io/badge/gazetteer-blue) ![geocoding](https://img.shields.io/badge/geocoding-blue) ![addresses](https://img.shields.io/badge/addresses-blue) ![search](https://img.shields.io/badge/search-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/AGENTS.md) — fields, quirks, and runnable queries.*

This is a [STAC Gazetteer v1.0.0](https://cholmes.github.io/stac-gazetteer/gazetteer/v1.0.0/)
index: the rows ascend by the **UTF-8 bytes** of `name_norm` (not locale
collation) in 4,096-row row groups, and every row group's
`name_norm` minimum and maximum are in the Parquet footer. A client reads the
167,506-byte footer once, binary-searches those statistics, and
fetches the one row group that can hold a prefix — so prefix search runs in a
browser over plain HTTP Range requests, with no server, no database, and
without downloading the 35.7 MB file. This is the index the
[314maps](https://github.com/taylor-geospatial/portolan-catalog-stlouis)
search box reads.

Not an official city geocoder. Addresses are the city's published parcel
situs values and NAD's points, neither corrected here.

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Index Layout

- **File**: `stlouis-gazetteer.parquet` (35.70 MB, zstd)
- **Sort**: `name_norm` ascending by UTF-8 byte order, then `level`
- **Normalization**: `nfd-strip-marks-lower/1` — NFD, strip combining marks,
  lowercase, keep only letters/digits/space/apostrophe/hyphen, collapse
  whitespace, trim
- **Row groups**: 192 × 4,096 rows
  (~182 KB each)
- **Footer metadata**: 167,506 bytes

| Level | What it holds | Rows |
|---|---|---|
| 0 | Municipalities — the city and the county's incorporated places | 90 |
| 1 | Neighborhoods, wards (2020 and 2010), ZIP codes, election precincts, historic districts, police districts | 719 |
| 2 | Street names, historic landmarks, parks, schools, places | 19,568 |
| 3 | Street addresses | 765,782 |

## Spatial Coverage

- **Bounding Box**: [-90.75, 38.35, -89.95, 38.95]

The city's own layers cover the city; the county municipal boundaries and the
NAD address supplement extend the index across the surrounding region.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| name | string | Display name or formatted street address. |
| name_norm | string | Normalized sort key (nfd-strip-marks-lower/1), sorted byte-wise UTF-8 ascending. |
| level | int32 | Gazetteer hierarchy level: 0=municipality, 1=neighborhood/ward/ZIP/precinct/district, 2=street/landmark/park/school/place, 3=street address. |
| feature_id | string | Stable feature identifier from the source layer. |
| bbox | struct | WGS84 (EPSG:4326) bounding box struct {xmin, ymin, xmax, ymax} as float32. |
| country | string | ISO country code (US). |
| parent_name | string | Parent municipality, ZIP, or feature-type context for dropdown display. |
| source | string | Catalog collection id supplying this gazetteer row. |
| class | string | Feature class (address, street, city, municipality, neighborhood, ward, zip, precinct, historic_district, police_district, landmark, park, school, poi). |
| alt_of | string | Primary feature_id when this row is an alternate name alias. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./stlouis-gazetteer.parquet | 35.7 MB | 1220bad9fea9c9... |

## Quick Start

Prefix search, the way the browser does it — the `>=`/`<` range on the sorted
column lets DuckDB skip every row group but one:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT name, class, parent_name, bbox
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/stlouis-gazetteer.parquet')
WHERE name_norm >= 'soulard' AND name_norm < 'soulard~'
ORDER BY level
LIMIT 10;
```

An address prefix. Parcels are indexed at the house number the city
addresses them by, so `1200 market` finds City Hall's parcel; a number the
city does not use (`1520 market`, inside the block range the city publishes
as `1500-1598 Market St`) has no row, because nothing is interpolated here:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT name, class, parent_name
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/stlouis-gazetteer.parquet')
WHERE name_norm >= '1200 market' AND name_norm < '1200 market~'
LIMIT 5;
```

## Rows per source

| Source | Rows |
|---|---|
| `usdot-nad-r24` | 621,799 |
| `urban-development-and-planning/parcels` | 143,983 |
| `business-and-industry/overture-places` | 17,100 |
| `transportation-infrastructure-and-utilities/streets` | 1,723 |
| `urban-development-and-planning/historic-landmarks` | 487 |
| `government/election-precincts` | 415 |
| `education-and-training/schools` | 133 |
| `leisure-and-culture/parks` | 115 |
| `urban-development-and-planning/historic-districts` | 108 |
| `st-louis-county/urban-planning/municipal-boundaries` | 88 |
| `urban-development-and-planning/neighborhoods` | 88 |
| `government/zip-codes` | 60 |
| `government/wards-2010` | 28 |
| `government/wards` | 14 |
| `stl-places` | 10 |
| `law-safety-and-justice/police-districts` | 6 |
| `urban-development-and-planning/city-boundary` | 2 |

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`
- **collection**: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/stlouis-gazetteer/collection.json`

## Source

Derived from the collections listed above, read from their published copies in
this mirror and in the
[St. Louis County mirror](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/catalog.json),
plus the [USDOT National Address Database](https://parquetry.geomermaids.com/addresses/catalog/nad/collection.json) release 24.

## Processing Notes

Built by `tools/build_gazetteer.py`. Each source's name field is read as
published, cleaned of the city's ` ` and `<Null>` placeholders, and title-cased
only where the source is ALL CAPS; nothing is renamed and no name is invented.
Street-type suffixes are the one normalization applied to the text: the city's
parcels spell them `AV`/`LA`, its centerlines `AVE`/`LN`/`PKY` and NAD
`Avenue`/`Lane`/`Parkway`, so all three are written in one USPS short form
(`Ave`, `Ln`, `Pkwy`) — otherwise the same street is three different strings
and a typed suffix matches only one of them. Where a centerline's own
spelling differs from that form it is also kept, as an `alt_of` alias row.

Names are deduplicated on (`name_norm`, `level`, `parent_name`); addresses
additionally collapse to one row per distinct `name_norm`, with the city's
parcels inserted before the NAD supplement so a city address always comes from
city data. Street rows carry the envelope of every centerline segment with
that name. Every row's bounding box is range-checked against the region before
it is written, and the file's sort order and per-row-group statistics are
asserted after it is written.

## Attribution

City of St. Louis — Information Technology Services Agency; St. Louis County
Office of Geographic Information Systems; U.S. Department of Transportation,
National Address Database, release 24; Overture Maps Foundation.

## License

[other](https://www.stlouis-mo.gov/data/) — the City of St. Louis publishes no explicit license for
its data; NAD is a work of the U.S. federal government; Overture places are
ODbL. Consult each source for terms.

## Contact

Chris Holmes <cholmes@9eo.org>
