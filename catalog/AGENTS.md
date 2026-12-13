# AGENTS.md — 314maps (St. Louis Open Data)

A thin STAC catalog over 95 cloud-native open data collections for the
St. Louis region — about 15.9 million features in ten topic groups, drawn from
two local jurisdictions and from national federal mirrors. Browsable at
[314maps](https://research.taylorgeospatial.org/314maps/).

## Querying this data with an agent

1. **Read this catalog's AGENTS.md tree.** Start here, then follow the
   `rel: agents` link on the group or collection you need — every group and
   every collection has its own AGENTS.md with tested DuckDB queries, join
   keys, and data quirks, mirrored from the catalog that holds the bytes
   (see [Read this before querying anything](#read-this-before-querying-anything)
   below).
2. **Load the reading-portolan skill** — the definitive guide for querying
   any Portolan catalog (STAC metadata, DuckDB over GeoParquet/Parquet, COGs,
   PMTiles maps, cross-collection joins). Claude Code:
   `/plugin marketplace add portolan-sdi/portolan-skills` then
   `/plugin install portolan@portolan-skills`. No plugin support? Read it raw:
   https://raw.githubusercontent.com/portolan-sdi/portolan-skills/main/skills/reading-portolan/SKILL.md
3. **Geocode a place name** with `property-and-land/stlouis-gazetteer`, per
   the [stac-gazetteer](https://github.com/cholmes/stac-gazetteer) extension
   it declares.
4. **Spec and registry.** The
   [Portolan specification](https://github.com/portolan-sdi/portolan-spec) is
   ground truth for the metadata; [registry.portolan-sdi.org](https://registry.portolan-sdi.org)
   lists every registered Portolan catalog, including the city and county
   catalogs this one links to.
5. Most geometry here is WGS84 lon/lat (EPSG:4326); for distance math,
   transform to EPSG:26915 (UTM 15N, meters) first, the same convention the
   upstream city and county catalogs use.
6. Browsing or an LLM-ready single-file summary: the [314maps data browser](https://research.taylorgeospatial.org/314maps/)
   and its [llms.txt](https://research.taylorgeospatial.org/314maps/llms.txt).

## Read this before querying anything

**This catalog contains no data files.** There is nothing here to download. It
holds a root `catalog.json`, ten group `catalog.json` files (each with its own
`README.md`/`AGENTS.md`), one `collection.json` per collection (each with its
own `README.md`/`AGENTS.md` too — mirrored from the upstream catalog for a
city/county collection, hand-authored for a national stub), an `index.json`
manifest, and these two top-level Markdown files — about 2.6 MB in total,
roughly 1.6 MB of JSON and 1.1 MB of Markdown. Every parquet file, every set
of vector tiles, every style and every thumbnail lives somewhere else:

- **City**, 76 collections —
  [`https://data.source.coop/tge-labs/st-louis-open-data-mirror`](https://source.coop/tge-labs/st-louis-open-data-mirror)
- **County**, 13 collections —
  [`https://data.source.coop/tge-labs/st-louis-county-open-data-mirror`](https://source.coop/tge-labs/st-louis-county-open-data-mirror)
- **National federal mirrors**, 6 collections — Census ACS, CDC PLACES, FEMA
  flood hazard and risk, USA Structures, FEMA disaster declarations; each
  collection's assets name the host that serves its bytes.

So **every asset href you find here is an absolute URL into another
catalog**. Resolve it as given; never resolve an asset against this catalog's
base. The structural links — `root`, `parent`, and the root catalog's
`child` links — are relative and do resolve here.

Each collection here also carries a `rel: canonical` link to the upstream
`collection.json` it mirrors, plus `rel: describedby` and `rel: agents` links
to this collection's OWN `README.md`/`AGENTS.md` (`./README.md`,
`./AGENTS.md`), mirrored from the upstream catalog at build time — same
field notes, quirks, join keys and runnable queries, with a one-line
provenance note at the top naming the upstream `collection.json` as
canonical. A national stub's docs are hand-authored here instead, since a
stub has no upstream record to mirror.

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
  "collection_count": 95,
  "row_count": 15867138,
  "updated": "…",
  "subcatalogs": [{ "id": "property-and-land", "title": "Property & Land",
                    "href": "./property-and-land/catalog.json",
                    "description": "…" }],
  "collections": [{
    "id": "parcels",
    "href": "https://data.source.coop/tge-labs/314maps/property-and-land/parcels/collection.json",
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

`subcatalogs[].href` is relative to this catalog. On a collection entry,
`href` is the absolute URL of that collection's `collection.json` **here**,
while `data` and `thumbnail` are absolute URLs into the catalog that holds the
bytes. `upstream_id` is the collection's id in that catalog, and
`source_catalog` names which one it is.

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
group's `child` links (absolute, to `<group>/<index_id>/collection.json` in
this catalog) → each collection's assets (absolute, into the catalog that
holds the bytes) and its `rel: canonical` link (absolute, to that catalog's
own copy of the metadata).

The group catalogs are two levels deep by design: a group is a flat list of
collections, there are no nested subgroups, and a collection appears in exactly
one group. The ten group ids are `property-and-land`, `vacancy-and-blight`,
`housing-and-permits`, `safety-and-emergency`,
`services-and-infrastructure`, `people-and-equity`, `environment-and-risk`,
`economy-and-business`, `civic-and-boundaries`, `community-and-culture`.

Note three ids for the same collection. In its home catalog its STAC `id` is
path-qualified there (`"urban-development-and-planning/parcels"`). Here its
STAC `id` is path-qualified here (`"property-and-land/parcels"`). Its 314maps
index id is the bare, globally unique slug (`"parcels"`). `index.json` carries
the first and the third, as `upstream_id` and `id`.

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
- **Vacant buildings** is in Vacancy & Blight, with the LRA inventory and the
  vacancy composite, while **building inspections** and **housing
  conservation inspections** are in Housing & Permits with the permits they
  follow. All three come from the same Building Division.
- **Property taxes** and **property sales** are in Property & Land; the
  incentive geographies that modify them — TIF districts, CIDs, SBDs,
  opportunity zones, tax sales — are in Economy & Business.

## Caveats

- `rows`, `bytes`, `bbox`, and `updated` are copied from the upstream
  collections at build time. They are accurate as of this catalog's `updated`
  timestamp; the upstream `collection.json` is always authoritative.
- `crs` is `null` for 64 of the city collections, because those collections do
  not declare `proj:code` or `proj:epsg`. Their geometry is WGS84
  (`EPSG:4326`), stated in prose in each geometry column's description.
- `spatial` is `false` for four collections, all tabular by design:
  `lodes-commutes`, a block-group-to-block-group commute flow table with no
  geometry of its own (join its `home_geoid` or `work_geoid` to the block
  group GEOID in `acs-block-groups` to map it); `stlouis-gazetteer`, a
  sorted name index with a `bbox` struct column but no `geometry` column
  (look up a feature, then join its `feature_id` back to the source
  collection named in its `source` column for geometry); and
  `cdc-places-national` and `fema-disaster-declarations`, both joined by FIPS
  code.
- The six national federal collections are scoped to Missouri or to the whole
  country, not to the city or the county. `rows` and `bbox` say which; read the
  description before joining one to a local layer.
- Not an official City of St. Louis or St. Louis County service.
