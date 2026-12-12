# Vacant Buildings

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/collection.json) — canonical source.

Contains a list of all vacant buildings as maintained by the Building Division inspectors, includes list of violations and invoices Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=108); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/urban-development-and-planning/vacant-buildings/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![vacant](https://img.shields.io/badge/vacant-blue) ![buildings](https://img.shields.io/badge/buildings-blue)

## Spatial Coverage

- **Bounding Box**: [-90.31800351133143, 38.53960863772232, -90.18109218846367, 38.72909921502287]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| ParcelHandle | string | Parcel handle for the vacant building — joins to the parcels collection's HANDLE. This is the dictionary key of the source API's response, promoted to a column here. |
| mo | int64 | Undocumented by the source API (no field description is published); inferred from its range (0–366 in this snapshot) to be a count of months, most plausibly how long the parcel has been on the Building Division's vacant-building list. |
| vmin | int64 | Undocumented by the source API; inferred from its range (0–37) to be a count of minor violations recorded against the property. |
| vmaj | int64 | Undocumented by the source API; inferred from its range (0–54) to be a count of major violations recorded against the property. |
| csb | int64 | Undocumented by the source API; inferred from its range (0–4) to be a count of CSB (Citizens' Service Bureau, the city's 311 service) complaints recorded against the property — not a yes/no flag. |
| unpd | double | Undocumented by the source API; inferred from its range ($0–$9,450 in this snapshot) to be the unpaid balance of vacant-building registration fees and/or fines owed on the property, in dollars. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./vacant-buildings.parquet | 48.8 KB | 12209d56c986... |
| ./vacant-buildings.pmtiles | 1.2 MB | 1220b68a1fc7... |
| ./styles/default.json | 1.5 KB | 12202b6a3ff8... |
| ./styles/style-solid.json | 567 B | 12208f5776f6... |
| ./styles/style-violations.json | 1.4 KB | 1220dbead75d... |
| ./vacant-buildings-joined.parquet | 1.2 MB | 12207ef1b4e1... |
| https://www.stlcitypermits.com/API/VacantBuilding/GetVacantBuildingOverview | 548.0 KB | 1220b25c971a... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/vacant-buildings.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.stlcitypermits.com/API/VacantBuilding/GetVacantBuildingOverview](https://www.stlcitypermits.com/API/VacantBuilding/GetVacantBuildingOverview)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=108). Nothing was added to the data and no features were dropped except where noted below.

Downloaded from the city's portal: https://www.stlcitypermits.com/API/VacantBuilding/GetVacantBuildingOverview (JSON, live feed; GetAllVacantBuildings, the portal's other listed distribution, timed out on every attempt).

The portal lists two distributions for this dataset; GetAllVacantBuildings timed out on every attempt (60s, 300s, 500s) and was unusable. GetVacantBuildingOverview instead answers a JSON object keyed by parcel handle rather than an array of rows — each key was promoted to a `ParcelHandle` column before conversion. Unlike the inspection feeds above this is not a rolling date window: it is the Building Division's current per-parcel registry (9,162 parcels as of this sync), with no historical versioning. Several of its columns (`mo`, `vmin`, `vmaj`, `csb`, `unpd`) are undocumented abbreviations the source API gives no description for; their meanings here are inferred from observed value ranges and flagged as such in the column notes, not asserted as fact.

Converted to Parquet with gpio (zstd), keeping the source's own columns. The city publishes this without geometry, so it stays that way here.

The map layer is a derived product: the PMTiles were built by actually running the documented join against the `parcels` collection on parcel handle, so the data can be mapped without anyone having to run the join first. The Parquet is unjoined. The exact query is in AGENTS.md.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Building Commissioner

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=108)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
