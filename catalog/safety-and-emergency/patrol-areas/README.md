# County Police Patrol Areas

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/collection.json) — canonical source.

Patrol areas of the St. Louis County Police Department, by precinct.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.73561023148858, 38.38779504771719, -90.11769074127317, 38.891741916861214]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| FID | int32 | Esri system row identifier, equivalent to OBJECTID. |
| Population | string | Population of the precinct. See this collection's notes: the county's published values for Population and Precinct are swapped relative to their column names in the source. |
| Precinct | double | St. Louis County Police precinct number. Derived: 8 polygons, one per precinct. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./patrol-areas.parquet | 254.5 KB | 1220646ccbd6... |
| ./README.md | 5.0 KB | 1220c1948bf8... |
| ./patrol-areas.thumb.jpg | 128.1 KB | 12201eeeb267... |
| ./styles/default.json | 2.6 KB | 122065979993... |
| ./styles/style-precinct-number.json | 1.3 KB | 12204ab08815... |
| ./styles/style-reference.json | 1.4 KB | 1220cc1818f6... |
| ./patrol-areas.pmtiles | 46.2 KB | 1220bbc3ef62... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/police/patrol-areas/patrol-areas.parquet"
urllib.request.urlretrieve(url, "patrol-areas.parquet")
gdf = gpd.read_parquet("patrol-areas.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/541e375cec124c1893d26fb66c70893f_0](https://gis.stlouiscountymo.gov/datasets/541e375cec124c1893d26fb66c70893f_0)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/SLCPD_Patrol_Areas/FeatureServer

Queried directly from the county's ArcGIS Online feature service with `outSR=102696`, so this collection keeps the county's native CRS (`ESRI:102696`, NAD83 / Missouri East, US survey feet).

The county's own item description records this layer as 'Current St. Louis County Patrol areas. Updated: June 27, 2017', so the boundaries may predate later precinct changes. The county also publishes a second, differently-named patrol-area item; this collection mirrors `SLCPD_Patrol_Areas`.

Fetch command:

    curl -G 'https://services2.arcgis.com/w657bnjzrjguNyOy/arcgis/rest/services/SLCPD_Patrol_Areas/FeatureServer/0/query' --data-urlencode 'where=1=1' --data-urlencode 'outFields=*' --data-urlencode 'outSR=102696' --data-urlencode 'f=json'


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
