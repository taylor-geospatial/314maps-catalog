# 314maps — St. Louis Open Data

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![stac](https://img.shields.io/badge/stac-blue) ![catalog](https://img.shields.io/badge/catalog-blue) ![thin-catalog](https://img.shields.io/badge/thin--catalog-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

A browsable front door to cloud-native open data for the St. Louis region: 81
collections and about 8.4 million features, organized into ten topic groups,
drawn from the City of St. Louis and St. Louis County.

Browse it in the [314maps data browser](https://314maps.com/), or query any
file directly with DuckDB — no download needed. Not an official City of
St. Louis or St. Louis County service.

*Working with this data from code or an LLM agent? Read [AGENTS.md](AGENTS.md).*

## This catalog holds no data

314maps is a **thin catalog**. It carries metadata only: this README, a root
`catalog.json`, one `catalog.json` per group, and an `index.json` manifest.
Every collection physically lives in one of the catalogs below, and the group
catalogs here link straight to it by absolute URL. Nothing is duplicated and
nothing is re-hosted.

| Where the data lives | Collections |
| --- | --- |
| [City of St. Louis Open Data (Cloud-Native Mirror)](https://source.coop/tge-labs/st-louis-open-data-mirror) | 68 |
| [St. Louis County Open Data (Cloud-Native Mirror)](https://source.coop/tge-labs/st-louis-county-open-data-mirror) | 13 |

What 314maps adds is the **arrangement**: a single topic taxonomy spanning both
jurisdictions, so parcels, zoning, flood risk, and boundaries can be browsed
without first knowing which government published them.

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
- [Vacancy & Blight](vacancy-and-blight/catalog.json) — 3 collections, 30,475 features
- [Housing & Permits](housing-and-permits/catalog.json) — 4 collections, 652,589 features
- [Safety & Emergency](safety-and-emergency/catalog.json) — 8 collections, 390,127 features
- [Services & Infrastructure](services-and-infrastructure/catalog.json) — 10 collections, 2,067,994 features
- [People & Equity](people-and-equity/catalog.json) — 7 collections, 156,888 features
- [Environment & Risk](environment-and-risk/catalog.json) — 9 collections, 243,545 features
- [Economy & Business](economy-and-business/catalog.json) — 8 collections, 29,743 features
- [Civic & Boundaries](civic-and-boundaries/catalog.json) — 14 collections, 25,146 features
- [Community & Culture](community-and-culture/catalog.json) — 6 collections, 1,044 features

Thirteen of the 81 collections come from the county: four in Safety &
Emergency, five in Civic & Boundaries, and one each in Property & Land,
Services & Infrastructure, Environment & Risk, and Community & Culture.

## Using it

`index.json` is the fastest entry point: one request returns every collection
with its title, description, keywords, row count, size, bounding box, and the
absolute URLs of its metadata, data, and thumbnail.

```bash
curl -s https://data.source.coop/tge-labs/314maps/index.json \
  | jq -r '.collections[] | "\(.subcatalog)/\(.id)\t\(.rows)\t\(.title)"'
```

To walk it as STAC instead, start at `catalog.json`, follow a `child` link to a
group, and follow that group's `child` links out to the upstream collections.

Formats and access patterns are documented by the catalog that holds the data —
see the READMEs and AGENTS.md files in the two upstream catalogs linked above.

## Coverage notes

- Row counts and sizes are read from the upstream collections at build time, so
  they track whatever those catalogs last published.
- 57 of the city collections do not declare a machine-readable CRS, so their
  `crs` field in `index.json` is `null`. Their geometry is WGS84
  (`EPSG:4326`), as stated in each collection's geometry column description.
- National federal collections (Census ACS, CDC PLACES, FEMA flood and risk
  layers, USA Structures) are planned for the People & Equity and Environment &
  Risk groups and are not published here yet.

## License

Each collection keeps the license of the catalog that holds it; see that
collection's own metadata. Most are `other` — openly published government data
with no formal license statement.
