# 314maps — St. Louis Open Data

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![stac](https://img.shields.io/badge/stac-blue) ![catalog](https://img.shields.io/badge/catalog-blue) ![thin-catalog](https://img.shields.io/badge/thin--catalog-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

A browsable front door to cloud-native open data for the St. Louis region: 95
collections and about 15.9 million features, organized into ten topic groups,
drawn from the City of St. Louis, St. Louis County, and national federal
mirrors covering the wider metro.

Browse it in the [314maps data browser](https://research.taylorgeospatial.org/314maps/), or query any
file directly with DuckDB — no download needed. Not an official City of
St. Louis or St. Louis County service.

*Working with this data from code or an LLM agent? Read [AGENTS.md](AGENTS.md) —
it routes to the reading-portolan skill, the per-collection AGENTS.md pattern,
and the Portolan spec and registry.*

## This catalog holds no data

314maps is a **thin catalog**. It carries metadata only: this README, a root
`catalog.json`, one `catalog.json` plus a `README.md`/`AGENTS.md` per group,
one `collection.json` per collection (each with its own `README.md`/`AGENTS.md`,
mirrored from the upstream catalog or hand-authored for a national stub), and
an `index.json` manifest. About 2.6 MB in total (roughly 1.6 MB of JSON and
1.1 MB of Markdown), and not one byte of data. Every parquet file, every set
of vector tiles, every style and every thumbnail stays in the catalog that
hosts it, and every asset href here is an absolute URL into that catalog.
Nothing is duplicated and nothing is re-hosted.

| Where the data lives | Collections |
| --- | --- |
| [City of St. Louis Open Data (Cloud-Native Mirror)](https://source.coop/tge-labs/st-louis-open-data-mirror) | 76 |
| [St. Louis County Open Data (Cloud-Native Mirror)](https://source.coop/tge-labs/st-louis-county-open-data-mirror) | 13 |
| National federal mirrors — Census ACS, CDC PLACES, FEMA flood and risk, USA Structures | 6 |

A collection's metadata appears twice on the web, then: once in the catalog
that holds its bytes, and once here at
`<group>/<index_id>/collection.json`. The copy here carries a `rel: canonical`
link to the other, which is the authoritative record.

What 314maps adds is the **arrangement**: a single topic taxonomy spanning
every jurisdiction, so parcels, zoning, flood risk, and boundaries can be
browsed without first knowing which government published them.

## The city/county split — read this first

**St. Louis City is not in St. Louis County.** The city separated from the
county in 1876 and is an independent city. They are separate jurisdictions with
separate governments and separate open data portals, and each publishes its own
parcels, zoning, streets, and boundaries.

314maps is the one place the two are browsed together. Where a layer exists on
both sides, the county copy carries a `stlouis-county-` prefix:
`stlouis-county-zip-codes`, `stlouis-county-streets`,
`stlouis-county-zoning`, `stlouis-county-flood-hazard`. Everything else
unprefixed is city data unless its description says otherwise.

The two catalogs overlap in exactly one place. The county's street centerline
file is maintained for the whole metropolitan core and includes about 15,000
segments inside the city. It is mirrored as published rather than clipped, so
`streets` (city) and `stlouis-county-streets` (county) are both useful and
neither is redundant. Scope with `COUNTYLEFT` on the county file when you need
one jurisdiction.

## Groups

- [Property & Land](property-and-land/catalog.json) — 12 collections, 4,796,014 features
- [Vacancy & Blight](vacancy-and-blight/catalog.json) — 5 collections, 39,661 features
- [Housing & Permits](housing-and-permits/catalog.json) — 7 collections, 655,370 features
- [Safety & Emergency](safety-and-emergency/catalog.json) — 8 collections, 390,127 features
- [Services & Infrastructure](services-and-infrastructure/catalog.json) — 12 collections, 2,073,331 features
- [People & Equity](people-and-equity/catalog.json) — 9 collections, 325,594 features
- [Environment & Risk](environment-and-risk/catalog.json) — 14 collections, 7,531,108 features
- [Economy & Business](economy-and-business/catalog.json) — 8 collections, 29,743 features
- [Civic & Boundaries](civic-and-boundaries/catalog.json) — 14 collections, 25,146 features
- [Community & Culture](community-and-culture/catalog.json) — 6 collections, 1,044 features

Thirteen of the 95 collections come from the county: four in Safety &
Emergency, five in Civic & Boundaries, and one each in Property & Land,
Services & Infrastructure, Environment & Risk, and Community & Culture. Six
are national federal mirrors: four in Environment & Risk, two in People &
Equity. The rest is City of St. Louis data.

## Using it

`index.json` is the fastest entry point: one request returns every collection
with its title, description, keywords, row count, size, bounding box, the URL
of its `collection.json` here, and the absolute upstream URLs of its data file
and thumbnail.

```bash
curl -s https://data.source.coop/tge-labs/314maps/index.json \
  | jq -r '.collections[] | "\(.subcatalog)/\(.id)\t\(.rows)\t\(.title)"'
```

To walk it as STAC instead, start at `catalog.json`, follow a `child` link to a
group, and follow that group's `child` links to the collections. Each
collection's assets point at the catalog that holds the bytes, and its
`rel: canonical` link points at that catalog's own copy of the metadata.

Formats and access patterns are documented by the catalog that holds the data —
follow a collection's `rel: describedby` and `rel: agents` links, or read the
READMEs and AGENTS.md files in the upstream catalogs linked above.

## Coverage notes

- Row counts and sizes are read from the upstream collections at build time, so
  they track whatever those catalogs last published.
- 64 of the city collections do not declare a machine-readable CRS, so their
  `crs` field in `index.json` is `null`. Their geometry is WGS84
  (`EPSG:4326`), as stated in each collection's geometry column description.
- The six national federal collections (Census ACS, CDC PLACES, FEMA flood
  hazard and risk, USA Structures, FEMA disaster declarations) are scoped to
  Missouri or to the nation, not to the city or the county. Read each one's
  description before joining it to a local layer.

## License

Each collection keeps the license of the catalog that holds it; see that
collection's own metadata. Most are `other` — openly published government data
with no formal license statement.
