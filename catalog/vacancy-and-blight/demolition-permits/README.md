# Demolition Permits

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/collection.json) — canonical source.

Demolition permits Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=24); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/demolition-permits/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![demolition](https://img.shields.io/badge/demolition-blue) ![permits](https://img.shields.io/badge/permits-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.30136138006509, 38.56969786839114, -90.18669817559795, 38.701471820140334]

## Temporal Coverage

- **Start**: 2026-11-16T00:00:00Z
- **End**: 2026-12-09T00:00:00Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| PermitID | int64 | stlcitypermits.com internal record id for the permit. |
| PermitType | string | Permit type name; always 'Demolition Permit' in this feed. |
| PermitTypeID | int64 | stlcitypermits.com internal type code for Demolition Permit. |
| ApplicationDate | string | Date the application was filed, where recorded (often blank in this feed). |
| ContractorCompanyName | string | Demolition contractor of record. |
| ProjectAddress | string | Site street address. |
| ProjectAKAAddress | string | Alternate/also-known-as address for the site. |
| ProjectCity | string | Site city (St. Louis for every row in practice). |
| ProjectState | string | Site state. |
| ProjectZipCode | string | Site ZIP code. |
| ProjectParcelID | string | Assessor parcel id of the project site. |
| ProjectASRParcelID | string | Assessor's own parcel id format for the site. |
| ProjectHandle | string | Parcel handle for the site — joins to the parcels collection's HANDLE. |
| ProjectWard | string | Ward of the project site (blank on some records). |
| ProjectPrecinct | string | Election precinct of the project site. |
| ProjectDistrict | string | Building-permit district of the project site. |
| ProjectSubdistrict | string | Building-permit subdistrict of the project site. |
| ProjectCityBlockNumber | string | City block number of the project site. |
| ProjectNeighborhood | string | Neighborhood name of the project site, as recorded by this feed. |
| ProjectNeighborhoodNumber | string | City neighborhood number of the project site. |
| ProjectX | string | Site easting, MO State Plane East (ESRI:102696, feet) — not reprojected; use ProjectHandle to map this data instead. |
| ProjectY | string | Site northing, MO State Plane East (ESRI:102696, feet) — not reprojected; use ProjectHandle to map this data instead. |
| OwnerName | string | Property owner of record. |
| OwnerAddress | string | Owner mailing address. |
| OwnerCity | string | Owner mailing city. |
| OwnerState | string | Owner mailing state. |
| OwnerZipCode | string | Owner mailing ZIP code. |
| CurrentResult | string | Current status of the application, e.g. Draft, Pending Application, Pending Approval, Issued, Canceled. |
| CurrentResultID | int64 | stlcitypermits.com internal code for CurrentResult. |
| CurrentResultDate | date | Date CurrentResult was last set. |
| DemolitionPermitTotalFee | double | Total fee recorded for the permit, in dollars. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./demolition-permits.parquet | 8.7 KB | 1220f66f15d8... |
| ./demolition-permits.pmtiles | 30.3 KB | 12209ff3498c... |
| ./styles/default.json | 1.4 KB | 122073dab479... |
| ./styles/style-recent.json | 1.0 KB | 1220021e4ed1... |
| ./styles/style-solid.json | 534 B | 1220e3d26863... |
| ./styles/style-status.json | 1.5 KB | 12204604bab6... |
| ./demolition-permits-joined.parquet | 10.8 KB | 1220d220efb2... |
| https://www.stlcitypermits.com/API/Demolition/GetDemolitionPermits | 20.5 KB | 1220eec4125f... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/demolition-permits.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.stlcitypermits.com/API/Demolition/GetDemolitionPermits](https://www.stlcitypermits.com/API/Demolition/GetDemolitionPermits)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=24). Nothing was added to the data and no features were dropped except where noted below.

Downloaded from the city's portal: https://www.stlcitypermits.com/API/Demolition/GetDemolitionPermits (JSON, live feed; the portal lists no historical bulk download for this dataset).

Unlike the other permit families, this dataset has no zip/CSV download on the portal — its dataset page lists only an API/Web Service distribution and three dashboard pages. The API (stlcitypermits.com) was fetched directly: a single JSON array, converted straight to Parquet. It is a live snapshot of currently pending and recently resolved applications (confirmed: every query parameter tried was ignored and the response stayed the same size), not a historical archive — there is no endpoint for the city's full demolition-permit history.

Converted to Parquet with gpio (zstd), keeping the source's own columns. The city publishes this without geometry, so it stays that way here.

The map layer is a derived product: the PMTiles were built by actually running the documented join against the `parcels` collection on parcel handle, so the data can be mapped without anyone having to run the join first. The Parquet is unjoined. The exact query is in AGENTS.md.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Building Commissioner

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=24)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
