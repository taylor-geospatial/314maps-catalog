# AGENTS.md — 314maps (St. Louis Open Data)

A thin STAC catalog over 81 cloud-native open data collections for the
St. Louis region — about 8.4 million features in ten topic groups, drawn from
two jurisdictions. Browsable at [314maps](https://314maps.com/).

## Read this before querying anything

**This catalog contains no data files.** There is nothing here to download. It
holds a root `catalog.json`, ten group `catalog.json` files, an `index.json`
manifest, and these two Markdown files. Every collection — and every parquet,
pmtiles, and thumbnail — lives in one of two upstream catalogs:

- **City**, 68 collections —
  [`https://data.source.coop/tge-labs/st-louis-open-data-mirror`](https://source.coop/tge-labs/st-louis-open-data-mirror)
- **County**, 13 collections —
  [`https://data.source.coop/tge-labs/st-louis-county-open-data-mirror`](https://source.coop/tge-labs/st-louis-county-open-data-mirror)

Links in the group catalogs and in `index.json` are therefore **absolute URLs
into those catalogs**, not relative paths inside this one. Resolve them as
given. Each upstream catalog has its own `AGENTS.md` with field notes, quirks,
join keys, and runnable queries — read the one that owns your collection.

## The city/county split

**St. Louis City is not in St. Louis County.** The city separated in 1876 and
is an independent city. Separate governments, separate portals, separate
parcels, zoning, streets, and boundaries. Never treat one jurisdiction's layer
as covering the other.

Where both publish the same layer, the county copy is prefixed:

| Index id | Jurisdiction |
| --- | --- |
| `zip-codes`, `streets`, `zoning` | City of St. Louis |
| `stlouis-county-zip-codes`, `stlouis-county-streets`, `stlouis-county-zoning` | St. Louis County |
| `stlouis-county-flood-hazard` | St. Louis County |
| `council-districts`, `tax-code-boundaries`, `county-boundary`, `municipal-boundaries`, `county-parks`, `esn-boundaries`, `fire-districts`, `patrol-areas`, `police-departments` | St. Louis County |

Every other id is city data. `index.json` also carries `source_catalog`
(`"city"` or `"county"`) and `upstream_id` on each entry, so you never have to
guess.

The one genuine overlap: the county's street centerline file covers the whole
metropolitan core, including about 15,000 segments inside the city. It is
mirrored as published rather than clipped, so `streets` and
`stlouis-county-streets` are both useful. Filter the county file on
`COUNTYLEFT` when you need a single jurisdiction.

## Start from index.json

One request gets you everything. `https://data.source.coop/tge-labs/314maps/index.json`:

```json
{
  "id": "314maps",
  "title": "314maps — St. Louis Open Data",
  "collection_count": 81,
  "row_count": 8393565,
  "updated": "…",
  "subcatalogs": [{ "id": "property-and-land", "title": "Property & Land",
                    "href": "./property-and-land/catalog.json",
                    "description": "…" }],
  "collections": [{
    "id": "parcels",
    "href": "https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/collection.json",
    "subcatalog": "property-and-land",
    "subcatalog_title": "Property & Land",
    "title": "Parcels",
    "lead": "Current and historic parcel data",
    "description": "Current and historic parcel data",
    "keywords": ["…"],
    "producer": "City of St. Louis — Assessor's Office",
    "license": "other",
    "spatial": true,
    "format": "geoparquet",
    "crs": null,
    "rows": 134298,
    "bytes": 31605385,
    "bbox": [-90.3206, 38.5331, -90.1754, 38.7744],
    "data": "https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet",
    "thumbnail": "https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/thumbnail.png",
    "updated": "…",
    "source_catalog": "city",
    "upstream_id": "urban-development-and-planning/parcels"
  }]
}
```

`subcatalogs[].href` is relative to this catalog. Everything on a collection
entry — `href`, `data`, `thumbnail` — is absolute and points upstream.

Find a dataset, then query its parquet straight from the URL in `data`:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*) FROM read_parquet(
  'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet'
);
```

List every collection with its size and jurisdiction:

```bash
curl -s https://data.source.coop/tge-labs/314maps/index.json | jq -r '
  .collections[]
  | [.source_catalog, .subcatalog, .id, (.rows|tostring), .title]
  | @tsv'
```

## Walking it as STAC

`catalog.json` → ten `child` links (relative, `./<group>/catalog.json`) → each
group's `child` links (absolute, straight to an upstream `collection.json`).

The group catalogs are two levels deep by design: a group is a flat list of
collections, there are no nested subgroups, and a collection appears in exactly
one group. The ten group ids are `property-and-land`, `vacancy-and-blight`,
`housing-and-permits`, `safety-and-emergency`,
`services-and-infrastructure`, `people-and-equity`, `environment-and-risk`,
`economy-and-business`, `civic-and-boundaries`, `community-and-culture`.

Note that an upstream collection's own STAC `id` is path-qualified in its home
catalog (`"urban-development-and-planning/parcels"`), while its 314maps index
id is the bare, globally unique slug (`"parcels"`). Both are in `index.json`,
as `upstream_id` and `id`.

## Grouping that may surprise you

The taxonomy is topical, not organizational, so a few collections sit away from
their upstream group:

- Overture **addresses** and **buildings** are in Property & Land, with
  parcels, not with boundaries.
- **Animal bites** is in People & Equity, with CDC PLACES, as public health.
- **Lead service lines** is in Services & Infrastructure, as water
  infrastructure.
- County **zoning** is in Property & Land beside city zoning, not with the
  county's boundary layers.
- **Property taxes** and **property sales** are in Property & Land; the
  incentive geographies that modify them — TIF districts, CIDs, SBDs,
  opportunity zones, tax sales — are in Economy & Business.

## Caveats

- `rows`, `bytes`, `bbox`, and `updated` are copied from the upstream
  collections at build time. They are accurate as of this catalog's `updated`
  timestamp; the upstream `collection.json` is always authoritative.
- `crs` is `null` for 57 of the city collections, because those collections do
  not declare `proj:code` or `proj:epsg`. Their geometry is WGS84
  (`EPSG:4326`), stated in prose in each geometry column's description.
- `spatial` is `false` for two collections, both tabular by design:
  `lodes-commutes`, a block-group-to-block-group commute flow table with no
  geometry of its own (join its `home_geoid` or `work_geoid` to the block
  group GEOID in `acs-block-groups` to map it), and `stlouis-gazetteer`, a
  sorted name index with a `bbox` struct column but no `geometry` column
  (look up a feature, then join its `feature_id` back to the source
  collection named in its `source` column for geometry).
- National federal collections (Census ACS, CDC PLACES, FEMA flood and risk,
  USA Structures) are planned for People & Equity and Environment & Risk and
  are not published here yet.
- Not an official City of St. Louis or St. Louis County service.
