# Building Inspections - Existing Structures

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/collection.json) — canonical source.

Includes building inspections that have had complaints lodged against them. Includes results from violation letters to structural condemnations Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=11); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/building-inspections/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![building](https://img.shields.io/badge/building-blue) ![inspections](https://img.shields.io/badge/inspections-blue)

## Spatial Coverage

- **Bounding Box**: [-90.31663718063176, 38.54002528219566, -90.18238196250417, 38.72502865300412]

## Temporal Coverage

- **Start**: 2026-11-09T00:00:00Z
- **End**: 2026-12-11T00:00:00Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| InspectionID | int64 | stlcitypermits.com internal record id for the inspection. |
| InspectionType | string | Inspection type name as recorded by this feed. |
| InspectionTypeID | int64 | stlcitypermits.com internal type code for InspectionType. |
| ProjectAddress | string | Site street address. |
| ProjectAKAAddress | string | Alternate/also-known-as address for the site. |
| UnitNumber | string | Unit number inspected, where the site is multi-unit (blank otherwise). |
| CreatedDate | date | Date the inspection record was created in the city's system. |
| ModifiedDate | date | Date the inspection record was last modified. |
| COINumber | string | Certificate of Inspection/Occupancy number tied to this inspection, where one exists. |
| CurrentResult | string | Current status/result of the inspection, e.g. Pending, as recorded by this feed. |
| CurrentResultID | int64 | stlcitypermits.com internal code for CurrentResult. |
| CurrentResultDate | date | Date CurrentResult was last set. |
| ProjectCity | string | Site city (St. Louis for every row in practice). |
| ProjectState | string | Site state. |
| ProjectZipCode | string | Site ZIP code. |
| ProjectParcelID | string | Assessor parcel id of the project site. |
| ProjectASRParcelID | string | Assessor's own parcel id format for the site. |
| ProjectHandle | string | Parcel handle for the site — joins to the parcels collection's HANDLE. |
| ProjectWard | string | Ward of the project site (blank on some records). |
| ProjectNeighborhood | string | Neighborhood name of the project site, as recorded by this feed. |
| ProjectNeighborhoodNumber | string | City neighborhood number of the project site. |
| ProjectX | string | Site easting, MO State Plane East (ESRI:102696, feet) — not reprojected; use ProjectHandle to map this data instead. |
| ProjectY | string | Site northing, MO State Plane East (ESRI:102696, feet) — not reprojected; use ProjectHandle to map this data instead. |
| OwnerName | string | Property owner of record. |
| OwnerAddress | string | Owner mailing address. |
| OwnerCity | string | Owner mailing city. |
| OwnerState | string | Owner mailing state. |
| OwnerZipCode | string | Owner mailing ZIP code. |
| NumberOfStories | string | Number of stories recorded for the structure. |
| NumberOfUnits | string | Number of units recorded for the structure. |
| UseCode | string | Use/occupancy code recorded for the structure, where set. |
| UseCodeID | int64 | stlcitypermits.com internal code for UseCode. |
| Construction | string | Construction type recorded for the structure, where set. |
| ConstructionID | int64 | stlcitypermits.com internal code for Construction. |
| OccupancyLimitNumber | string | Occupancy limit recorded for the unit, where set. |
| Violations | struct(inspectionid bigint, violationlocation varchar, violationlocationid bigint, violationtype varchar, violationtypeid bigint, violationitem varchar, violationitemid bigint, violationanswer varchar, violationseverity varchar, violationseverityid bigint, violationresolution varchar, violationresolutionid bigint, violationpmcode varchar, violationtext varchar, violationinspectornotes varchar)[] | Nested list of violation records attached to this inspection, as the API returns them (often empty in this feed). |
| Results | struct(inspectionid bigint, currentresult varchar, currentresultid bigint)[] | Nested list of result records attached to this inspection (status history). |
| Images | json[] | Nested list of image attachments on this inspection, where any were uploaded. |
| Documents | json[] | Nested list of document attachments on this inspection, where any were uploaded. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./building-inspections.parquet | 185.8 KB | 12203f9dcde6... |
| ./building-inspections.pmtiles | 536.8 KB | 122023e53e12... |
| ./styles/default.json | 2.4 KB | 1220ed18b671... |
| ./styles/style-solid.json | 538 B | 12200a029e12... |
| ./building-inspections-joined.parquet | 204.5 KB | 1220b667afbf... |
| https://www.stlcitypermits.com/API/HCES/GetExistingStructureInspections | 3.7 MB | 12203514812e... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/building-inspections.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.stlcitypermits.com/API/HCES/GetExistingStructureInspections](https://www.stlcitypermits.com/API/HCES/GetExistingStructureInspections)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=11). Nothing was added to the data and no features were dropped except where noted below.

Downloaded from the city's portal: https://www.stlcitypermits.com/API/HCES/GetExistingStructureInspections (JSON, live feed; the portal lists no historical bulk download for this dataset).

Unlike demolition-permits/building-permits, this dataset does have a working row-level API: GetExistingStructureInspections, fetched directly as a single JSON array. A sibling endpoint on the same dataset page documents itself as good for only a 90-day search, and every query parameter tried against this endpoint was ignored — it is a rolling recent-activity window (observed: the last ~30 days), not a historical archive of every complaint-based inspection.

Converted to Parquet with gpio (zstd), keeping the source's own columns. The city publishes this without geometry, so it stays that way here.

The map layer is a derived product: the PMTiles were built by actually running the documented join against the `parcels` collection on parcel handle, so the data can be mapped without anyone having to run the join first. The Parquet is unjoined. The exact query is in AGENTS.md.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Building Commissioner

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=11)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
