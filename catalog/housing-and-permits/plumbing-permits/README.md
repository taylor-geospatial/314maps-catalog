# Plumbing Permits

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/plumbing-permits/collection.json) — canonical source.

Plumbing permit information by property type, year, neighborhood, ward, and project type. Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=53); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/plumbing-permits/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![plumbing](https://img.shields.io/badge/plumbing-blue) ![permits](https://img.shields.io/badge/permits-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/plumbing-permits/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.31978250038378, 38.534098793964816, -90.17908577360657, 38.77396562909735]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| ADDRADJUSTED | string |  |
| ADDRNUM | string |  |
| ADDRSUF | string |  |
| APPDATE | string | Date the permit application was filed; ISSUEDATE/COMPLETEDATE/CANCELDATE are the issue, completion and cancellation dates. |
| APPDESCRIPTION | string | Free-text description of the permitted work. |
| APPNUM | string | Permit application number. |
| APPTYPE | string | Permit application type code; 'AP' (Plumbing) in this dataset (city 'Permit Application Type' vocabulary). |
| ASRNBRHD | string |  |
| CANCELDATE | string |  |
| CANCELTYPE | string | Cancellation code; only 'C' appears and no decode is published. |
| CDADIST | string |  |
| CDASUBDIST | string |  |
| CENSBLOCK00 | string |  |
| CITYBLOCK | string |  |
| COMPLETEDATE | string |  |
| ESTPROJECTCOST | string | Estimated project cost in dollars. |
| FIRSTDATE | string |  |
| GEOCITYBLOCKPART | string |  |
| HANDLE | string | Citywide parcel handle (join key to parcels). |
| ISSUEDATE | string |  |
| LASTDATE | string |  |
| MAINSTRUCTYPE | string | Main structure type code (city 'Permit Structure Type' vocabulary; STRUCTYPE1-3 are additional). |
| NBRHD | string |  |
| NBROFUNITS | string | Number of units covered by the permit. |
| NLC | string |  |
| OWNERADDR | string |  |
| OWNERCITY | string |  |
| OWNERCODE | string | Taxing-status component of the parcel key (see parcels.OwnerCode). |
| OWNERNAME | string |  |
| OWNERSTATE | string |  |
| OWNERZIP | string |  |
| PARCEL | string |  |
| PARCEL9 | string |  |
| PARITY | string |  |
| POLICEDIST | string |  |
| PRCLERR | string | Parcel geocoding match/error code (city ComCode.mdb CdPrclErr). |
| PRECINCT02 | string |  |
| PROJECTTYPE | string | Project type: 1 New Construction, 2 Addition, 3 Alteration, 4 Repair, 5 Replacement, 6 Demolition, 9 Other (city 'Permit Project Type' vocabulary). |
| STDIR | string |  |
| STNAME | string |  |
| STRUCTYPE1 | string |  |
| STRUCTYPE2 | string |  |
| STRUCTYPE3 | string |  |
| STTYPE | string |  |
| TMPCITYBLOCK | string |  |
| TMPPARCEL | string |  |
| UNITNUM | string |  |
| UPDATEGEO | string |  |
| WARD00 | string |  |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./plumbing-permits.parquet | 9.8 MB | 1220555dccef... |
| ./plumbing-permits.pmtiles | 18.3 MB | 1220be45211c... |
| ./thumbnail.png | 456.1 KB | 122074e15d8d... |
| ./styles/default.json | 1.4 KB | 1220adef5ed4... |
| ./styles/style-recent.json | 1.0 KB | 12209c52c3ac... |
| ./styles/style-solid.json | 530 B | 12201fc33571... |
| ./plumbing-permits-joined.parquet | 11.7 MB | 12206c436314... |
| https://www.stlouis-mo.gov/data/upload/data-files/plumbing-permits.zip | 15.2 MB | 122020348181... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/plumbing-permits/plumbing-permits.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.stlouis-mo.gov/data/upload/data-files/plumbing-permits.zip](https://www.stlouis-mo.gov/data/upload/data-files/plumbing-permits.zip)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=53). Nothing was added to the data and no features were dropped except where noted below.

Downloaded from the city's portal: https://www.stlouis-mo.gov/data/upload/data-files/plumbing-permits.zip (zipped CSV).

Converted to Parquet with gpio (zstd), keeping the source's own columns. The city publishes this without geometry, so it stays that way here.

The map layer is a derived product: the PMTiles were built by actually running the documented join against the `parcels` collection on parcel handle, so the data can be mapped without anyone having to run the join first. The Parquet is unjoined. The exact query is in AGENTS.md.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Building Commissioner

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=53)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
