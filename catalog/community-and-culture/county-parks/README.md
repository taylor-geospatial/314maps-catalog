# County Park Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/collection.json) — canonical source.

Boundaries of the parks operated by St. Louis County Parks and Recreation.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.694429, 38.40283276459191, -90.17765285986768, 38.86352123177241]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int32 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| PARK_NAME | string | Park name as published by the county. |
| Area_Acres | double | Park area in acres, computed by the county from the polygon. |
| Deed_Acres | string | Acreage recorded on the deed, which may differ from Area_Acres because a deed figure is a legal description rather than a measurement of the mapped polygon. |
| Status | string | Ownership or operating status. Derived: this column is mostly an empty string - blank on 56 of 70 rows, `STLCO` on 11, null on 3 - so it does not usefully separate the parks. No style uses it. |
| Park_Number | string | County park number. |
| last_edited_date | timestamp[ms, tz=+00:00] | Esri system timestamp: when the row was last edited. The most reliable indication of how current an individual feature is, since the county publishes no per-layer currency statement. |
| MUNICIPALITY | string | Name of the municipality the feature falls in. Unincorporated county is represented differently per layer; check each collection's own notes before assuming a blank means unknown. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./county-parks.parquet | 164.7 KB | 12207ed948e9... |
| ./README.md | 5.6 KB | 1220a7f53de6... |
| ./county-parks.pmtiles | 130.0 KB | 122070aeaf56... |
| ./styles/default.json | 1.8 KB | 1220068441c7... |
| ./county-parks.thumb.jpg | 114.9 KB | 12209fe1a858... |
| ./styles/style-municipality.json | 1.9 KB | 12202f282267... |
| ./styles/style-reference.json | 1.4 KB | 1220cf3b097f... |
| ./styles/style-size.json | 1.5 KB | 122025e5ffae... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/parks/county-parks/county-parks.parquet"
urllib.request.urlretrieve(url, "county-parks.parquet")
gdf = gpd.read_parquet("county-parks.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/70f4bbc659ce410794d55f127e087fee_0](https://gis.stlouiscountymo.gov/datasets/70f4bbc659ce410794d55f127e087fee_0)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/Park_Boundaries/FeatureServer

Queried directly from the county's ArcGIS Online feature service with `outSR=102696`, so this collection keeps the county's native CRS (`ESRI:102696`, NAD83 / Missouri East, US survey feet).

Fetch command:

    curl -G 'https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/Park_Boundaries/FeatureServer/0/query' --data-urlencode 'where=1=1' --data-urlencode 'outFields=*' --data-urlencode 'outSR=102696' --data-urlencode 'f=json'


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
