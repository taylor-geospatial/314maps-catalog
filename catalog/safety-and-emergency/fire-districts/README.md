# Fire Districts

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/collection.json) — canonical source.

Fire protection service areas within St. Louis County, Missouri.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.73620515240516, 38.387795, -90.11769074127315, 38.891742]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| FD_TYPE | string | Type of fire service provider. Derived: the county misspells one category, giving 'FIRE PROTECTION DISTRCT' on 25 rows and 'FIRE PROTECTION DISTRICT' on 2, alongside 'MUNICIPAL FIRE DEPARTMENT' 19 and 'CONTRACT' 12, with 2 null. Use DISTRICT_TYPE for styling. |
| PROVIDER | string | Service provider category. Derived: overlaps FD_TYPE but does not match it row for row - it has no CONTRACT rows and a different split between the two spellings of 'FIRE PROTECTION DISTRICT'. The county does not document how the two columns differ. |
| GlobalID | string | Esri globally unique row identifier (GUID). Unlike OBJECTID this is intended to be stable across edits, so it is the better key when comparing this mirror against a future refresh. |
| FIRE_DISTRICT | string | Name of the fire district or department. |
| created_date | timestamp[ms, tz=+00:00] | Esri system timestamp: when the row was first created. |
| last_edited_date | timestamp[ms, tz=+00:00] | Esri system timestamp: when the row was last edited. The most reliable indication of how current an individual feature is, since the county publishes no per-layer currency statement. |
| SQ_MILES | double | Area in square miles as published by the county. Computed upstream in the native State Plane CRS, so it is more trustworthy than an area recomputed from the reprojected WGS84 geometry in this file. |
| DISTRICT_TYPE | string | Derived during assembly: FD_TYPE with the misspelling normalized to 'FIRE PROTECTION DISTRICT' and the two null rows mapped to 'UNRECORDED', so a legend shows one entry per real category. Styles use this column. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./fire-districts.parquet | 473.2 KB | 122067b933ee... |
| ./README.md | 6.5 KB | 1220d301cf27... |
| ./fire-districts.pmtiles | 272.1 KB | 1220a0e26d5c... |
| ./styles/default.json | 2.2 KB | 12200c247798... |
| ./fire-districts.thumb.jpg | 122.4 KB | 12205b69c8b9... |
| ./styles/style-area.json | 1.4 KB | 1220e2559697... |
| ./styles/style-district.json | 1.8 KB | 1220800d0d68... |
| ./styles/style-reference.json | 1.4 KB | 1220e5bb4e41... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/emergency-communications/fire-districts/fire-districts.parquet"
urllib.request.urlretrieve(url, "fire-districts.parquet")
gdf = gpd.read_parquet("fire-districts.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/467a7d2cbf1d4975b59816c0e7aa5e36_0](https://gis.stlouiscountymo.gov/datasets/467a7d2cbf1d4975b59816c0e7aa5e36_0)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/STLCO_Fire_Dist/FeatureServer

Queried directly from the county's ArcGIS Online feature service with `outSR=102696`, so this collection keeps the county's native CRS (`ESRI:102696`, NAD83 / Missouri East, US survey feet).

The county's `FD_TYPE` spells one category two ways: `FIRE PROTECTION DISTRCT` on 25 polygons and `FIRE PROTECTION DISTRICT` on 2. Styling on the raw column would split one category across two legend entries, so a derived `DISTRICT_TYPE` column normalizes the spelling and maps the two null rows to `UNRECORDED`. `FD_TYPE` is kept unchanged.

Fetch command:

    curl -G 'https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/STLCO_Fire_Dist/FeatureServer/0/query' --data-urlencode 'where=1=1' --data-urlencode 'outFields=*' --data-urlencode 'outSR=102696' --data-urlencode 'f=json'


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
