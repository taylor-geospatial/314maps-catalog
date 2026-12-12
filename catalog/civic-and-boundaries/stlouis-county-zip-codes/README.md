# ZIP Codes

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/collection.json) — canonical source.

ZIP code areas covering St. Louis County, Missouri.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.736194, 38.387797, -90.11769074127317, 38.891733]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| ZIPCODE | int32 | Five-digit USPS ZIP Code. |
| GlobalID | string | Esri globally unique row identifier (GUID). Unlike OBJECTID this is intended to be stable across edits, so it is the better key when comparing this mirror against a future refresh. |
| created_date | timestamp[ms] | Esri system timestamp: when the row was first created. |
| last_edited_date | timestamp[ms, tz=+00:00] | Esri system timestamp: when the row was last edited. The most reliable indication of how current an individual feature is, since the county publishes no per-layer currency statement. |
| Populated | string | Flag for whether the ZIP Code has population. Derived: this column is almost entirely empty - null on 49 of 51 rows, with `No` on the remaining 2 - so it cannot be used to filter populated areas. No style uses it. |
| ZIPTEXT | string | ZIP Code as text, equivalent to ZIPCODE. |
| EDIT_YEAR | int32 | Year the county last edited the polygon. Undocumented: the county does not say what prompts an edit. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./zip-codes.parquet | 313.2 KB | 122052cfde19... |
| ./README.md | 5.5 KB | 12203de63c16... |
| ./zip-codes.pmtiles | 194.5 KB | 12201d843874... |
| ./styles/default.json | 1.9 KB | 122043095a54... |
| ./zip-codes.thumb.jpg | 120.2 KB | 12208c88f01e... |
| ./styles/style-labels.json | 891 B | 1220dad97037... |
| ./styles/style-reference.json | 1.4 KB | 1220e4e00ffa... |
| ./styles/style-revised.json | 1.4 KB | 1220572c8bb2... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/zip-codes/zip-codes.parquet"
urllib.request.urlretrieve(url, "zip-codes.parquet")
gdf = gpd.read_parquet("zip-codes.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/b61bcc91cd56493abf220b5b6834637f_0](https://gis.stlouiscountymo.gov/datasets/b61bcc91cd56493abf220b5b6834637f_0)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/ZipCodes_StLouisCounty/FeatureServer

Queried directly from the county's ArcGIS Online feature service with `outSR=102696`, so this collection keeps the county's native CRS (`ESRI:102696`, NAD83 / Missouri East, US survey feet).

Fetch command:

    curl -G 'https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/ZipCodes_StLouisCounty/FeatureServer/0/query' --data-urlencode 'where=1=1' --data-urlencode 'outFields=*' --data-urlencode 'outSR=102696' --data-urlencode 'f=json'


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
