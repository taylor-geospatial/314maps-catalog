# Police Departments

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/collection.json) — canonical source.

Police department jurisdictions across St. Louis County, Missouri, with the contact details the County publishes for each agency.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.80099320927461, 38.387795, -90.11769074127317, 38.891742]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID_1 | int32 | A second Esri row identifier, left over from an earlier edit of the source layer. Redundant with OBJECTID. |
| OBJECTID | int32 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| Muni | string | Municipality the department serves. |
| Police_Dep | string | Police department name. The column name is truncated to ten characters by the county's shapefile-derived schema. |
| Precinct | string | St. Louis County Police precinct, where applicable. |
| PhoneNumbe | string | Contact telephone number, name truncated upstream. |
| Address | string | Street address of the department. |
| Website | string | Department website URL. |
| GlobalID | string | Esri globally unique row identifier (GUID). Unlike OBJECTID this is intended to be stable across edits, so it is the better key when comparing this mirror against a future refresh. |
| Access_to_data | string | Whether the department's incident data is accessible. Derived: the column mixes a yes/no flag with a date range - `Yes` 77, `No` 23, and '2025 - present' on 3 rows - so it is not a clean boolean. No style uses it. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./police-departments.parquet | 955.7 KB | 122031d8c484... |
| ./README.md | 5.7 KB | 12209bb4513b... |
| ./police-departments.pmtiles | 510.1 KB | 1220bc2b564d... |
| ./styles/default.json | 2.0 KB | 122090d88610... |
| ./police-departments.thumb.jpg | 119.3 KB | 122090ab6a1a... |
| ./styles/style-data-access.json | 1.4 KB | 1220a33f4c32... |
| ./styles/style-municipality.json | 1.9 KB | 1220d46551ff... |
| ./styles/style-precinct.json | 2.4 KB | 122009f4243b... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/police-departments/police-departments.parquet"
urllib.request.urlretrieve(url, "police-departments.parquet")
gdf = gpd.read_parquet("police-departments.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/46082313fbdc4be6a988496dbb43daec_0](https://gis.stlouiscountymo.gov/datasets/46082313fbdc4be6a988496dbb43daec_0)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/alldepartments_2024/FeatureServer

Queried directly from the county's ArcGIS Online feature service with `outSR=102696`, so this collection keeps the county's native CRS (`ESRI:102696`, NAD83 / Missouri East, US survey feet).

Fetch command:

    curl -G 'https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/alldepartments_2024/FeatureServer/0/query' --data-urlencode 'where=1=1' --data-urlencode 'outFields=*' --data-urlencode 'outSR=102696' --data-urlencode 'f=json'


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
