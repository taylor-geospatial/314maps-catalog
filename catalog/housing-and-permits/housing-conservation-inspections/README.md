# Housing Conservation Inspections

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/collection.json) — canonical source.

List of housing conservation inspections performed by Building Division inspectors Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=113); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/housing-conservation-inspections/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![housing](https://img.shields.io/badge/housing-blue) ![conservation](https://img.shields.io/badge/conservation-blue) ![inspections](https://img.shields.io/badge/inspections-blue)

## Spatial Coverage

- **Bounding Box**: [-90.31725061022719, 38.54002086337142, -90.18627056982837, 38.72909921502287]

## Temporal Coverage

- **Start**: 2026-11-11T00:00:00Z
- **End**: 2026-12-12T00:00:00Z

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
| Results | struct(inspectionid bigint, currentresult varchar, currentresultid bigint, coinumber varchar, coiissuedate date)[] | Nested list of result records attached to this inspection (status history). |
| Images | json[] | Nested list of image attachments on this inspection, where any were uploaded. |
| Documents | json[] | Nested list of document attachments on this inspection, where any were uploaded. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./housing-conservation-inspections.parquet | 129.3 KB | 1220734c142a... |
| ./housing-conservation-inspections.pmtiles | 505.2 KB | 1220bfb4b587... |
| ./styles/default.json | 2.5 KB | 122070240446... |
| ./styles/style-solid.json | 562 B | 1220cc5858f8... |
| ./housing-conservation-inspections-joined.parquet | 179.4 KB | 122034b560d3... |
| https://www.stlcitypermits.com/API/HCES/GetHousingConservationInspections | 1.8 MB | 12207466b513... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/housing-conservation-inspections.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.stlcitypermits.com/API/HCES/GetHousingConservationInspections](https://www.stlcitypermits.com/API/HCES/GetHousingConservationInspections)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=113). Nothing was added to the data and no features were dropped except where noted below.

Downloaded from the city's portal: https://www.stlcitypermits.com/API/HCES/GetHousingConservationInspections (JSON, live feed; the portal lists no historical bulk download for this dataset).

Same API family and the same live-snapshot caveat as building-inspections: GetHousingConservationInspections ignores every query parameter tried and returns a rolling ~30-day window, not a historical archive. This is genuinely row-level inspection data (address, parcel handle, violations, current result) — more than the district-level `HouseConsDist` code already on the parcels collection, which only says whether a parcel sits in a housing conservation district at all, not whether or when it was inspected.

Converted to Parquet with gpio (zstd), keeping the source's own columns. The city publishes this without geometry, so it stays that way here.

The map layer is a derived product: the PMTiles were built by actually running the documented join against the `parcels` collection on parcel handle, so the data can be mapped without anyone having to run the join first. The Parquet is unjoined. The exact query is in AGENTS.md.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Building Commissioner

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=113)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
