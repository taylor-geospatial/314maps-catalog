# Emergency Service Number (ESN) Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/collection.json) — canonical source.

Emergency Service Number boundaries within St. Louis County, Missouri. Each polygon records which municipality, police agency, fire district, EMS provider and PSAP (public safety answering point) serve it, so a 911 call from that area routes correctly.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.7356102267872, 38.387796, -90.11769074122003, 38.891742]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int32 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| ESN | int32 | Emergency Service Number: the identifier for one combination of responding agencies, used to route a 911 call. Derived: 151 distinct values across 151 polygons, so it is unique per row in this collection. |
| MUNICIPALITY | string | Name of the municipality the feature falls in. Unincorporated county is represented differently per layer; check each collection's own notes before assuming a blank means unknown. |
| PSAP | string | Public Safety Answering Point - the dispatch centre that answers 911 calls for the area. Carries stray whitespace upstream; use PSAP_CLEAN. |
| POLICE | string | Police agency responding in the area. Use POLICE_CLEAN. |
| FIRE | string | Fire agency responding in the area. Use FIRE_CLEAN. |
| EMS | string | EMS agency responding in the area. Use EMS_CLEAN. |
| created_date | date32[day] | Esri system timestamp: when the row was first created. |
| last_edited_date | date32[day] | Esri system timestamp: when the row was last edited. The most reliable indication of how current an individual feature is, since the county publishes no per-layer currency statement. |
| FIREDISPATCH | string | Agency that dispatches the fire response. |
| EMSDISPATCH | string | Agency that dispatches the EMS response. |
| VOIP_ESN | string | Descriptive label for the VoIP routing entry, formatted as 'VOIP <municipality> - <fire district>'. Derived: populated on every row and effectively unique per row. |
| GlobalID | string | Esri globally unique row identifier (GUID). Unlike OBJECTID this is intended to be stable across edits, so it is the better key when comparing this mirror against a future refresh. |
| PRECINCT | string | Null on every one of the 151 rows. Kept so the schema matches the source. No style uses it. |
| PSAP_CLEAN | string | Derived during assembly: PSAP with whitespace trimmed and internal runs collapsed. The raw column has 14 distinct values for 13 real agencies, because one 'FLORISSANT PD' carries a trailing carriage return and newline. Styles use this column. |
| POLICE_CLEAN | string | Derived: POLICE with whitespace normalized. |
| FIRE_CLEAN | string | Derived: FIRE with whitespace normalized. |
| EMS_CLEAN | string | Derived: EMS with whitespace normalized. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./esn-boundaries.parquet | 1.0 MB | 12200bcb2a36... |
| ./README.md | 8.9 KB | 1220d19b4ff6... |
| ./esn-boundaries.thumb.jpg | 131.2 KB | 12201da4df6a... |
| ./esn-boundaries.pmtiles | 581.3 KB | 12204e621d27... |
| ./styles/default.json | 3.1 KB | 12207e62e9e3... |
| ./styles/style-ems-provider.json | 2.0 KB | 122019a029c3... |
| ./styles/style-fire-dispatch.json | 1.6 KB | 1220799eb9d2... |
| ./styles/style-fire-district.json | 2.0 KB | 122045f90628... |
| ./styles/style-police-agency.json | 1.9 KB | 1220f3cf6167... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/esn-boundaries/esn-boundaries.parquet"
urllib.request.urlretrieve(url, "esn-boundaries.parquet")
gdf = gpd.read_parquet("esn-boundaries.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/ccf15b92ade24e72b8dbdc249e053471_1](https://gis.stlouiscountymo.gov/datasets/ccf15b92ade24e72b8dbdc249e053471_1)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://maps.stlouisco.com/hosting/rest/services/EmergencyCommunications/Emergency_Communications_Public/FeatureServer/1

Fetched as the county's ArcGIS Hub shapefile export, because its GeoJSON export of this layer is defective (see below). The shapefile was reprojected to WGS84 (EPSG:4326) for consistency with the rest of this catalog; the county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet).

An Emergency Service Number identifies a combination of responding agencies, so a 911 call can be routed. The county populates `MUNICIPALITY`, `POLICE`, `FIRE`, `EMS`, `PSAP`, `FIREDISPATCH` and `EMSDISPATCH` per polygon, which makes this one of the richest layers in the catalog for styling: 151 polygons, one per distinct ESN, naming 13 dispatch centres. `PRECINCT` is present in the schema but null on every row; it is kept so the schema matches the source, and no style uses it.
UPSTREAM DEFECT: neither of the county's two exports of this layer is complete, and they fail in different ways. The GeoJSON export returns 1,359 rows, of which only 151 are intact; the other 1,208 have every attribute stripped to null and coordinates near longitude 7, latitude 9 - the Gulf of Guinea - while declaring WGS84. The shapefile export returns 1,208 rows with correct State Plane coordinates and correct attributes on the same row, but 1,057 of them carry no geometry: 906 are attribute-only records and 151 are empty shells. The two exports agree on how much of this layer is actually mappable, which is 151 polygons, so this collection is built from the shapefile export filtered to the records that have a geometry. The attribute-only records are not included; a consumer who needs them should go to the source.
The agency name columns carry stray whitespace upstream. Derived against this collection's 151 rows: `PSAP` has 14 distinct raw values but 13 real agencies, because one `FLORISSANT PD` carries a trailing carriage return and newline. `POLICE` collapses from 54 to 53 and `EMS` from 35 to 34 the same way; `FIRE` is already clean at 42. The derived `PSAP_CLEAN`, `POLICE_CLEAN`, `FIRE_CLEAN` and `EMS_CLEAN` columns trim and collapse that whitespace; the originals are kept unchanged alongside them. Styles use the derived columns.

Fetch command:

    curl -L 'https://gis.stlouiscountymo.gov/api/download/v1/items/ccf15b92ade24e72b8dbdc249e053471/shapefile?layers=1' -o layer.zip


St. Louis County attaches this disclaimer to the dataset rather than a license grant: "St. Louis County makes no warranty for fitness of use for a particular purpose express or implied, with respect to this map product... Do not make business decisions based on this data before validating your decision with the appropriate agency."


## Attribution

St. Louis County GIS Service Center

## License

[other](https://gis.stlouiscountymo.gov/)

## Contact

Chris Holmes <cholmes@9eo.org>

## Known Issues

The county's DCAT feed gives every sublayer of its `AGS_Zoning` service
the same description, "Zoning District Boundaries in Unincorporated St.
Louis County". That wording is correct only for the zoning sublayer; it is
wrong for the flood sublayers and the FIRM panel index that share the
service. Descriptions for the flood collection were written from FEMA's
own definitions instead of copied from the feed.

The county publishes no code list for its zoning district codes. The
district names in this catalog come from a third-party reproduction of the
county ordinance (see the zoning collection's notes), not from a county
source.


---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
