# Zoning in Unincorporated Areas

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/collection.json) — canonical source.

Zoning district boundaries in unincorporated St. Louis County, Missouri. Incorporated municipalities set their own zoning and are not covered here.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.735616, 38.387806869468534, -90.11769485854647, 38.891753]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int32 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| ZONING | string | Zoning district code for unincorporated St. Louis County. Derived: 49 distinct codes across 2,605 polygons, with five polygons carrying no code at all. Codes beginning `FP` are flood plain districts. The district names are documented in this collection's README and AGENTS.md, sourced from the county's zoning ordinance (SLCRO 1003.030). Two codes in the data, `FPMI` and `C-2`, do not appear in that ordinance table. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float, ymin: float, xmax: float, ymax: float> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./zoning.parquet | 5.6 MB | 12209e4772ba... |
| ./zoning.thumb.jpg | 141.3 KB | 1220849fdb77... |
| ./README.md | 6.6 KB | 12200f1174df... |
| ./styles/default.json | 5.1 KB | 122055e8e868... |
| ./styles/style-district-code.json | 4.7 KB | 1220f7c89d81... |
| ./styles/style-floodplain-overlay.json | 4.7 KB | 12206d52f206... |
| ./styles/style-residential-density.json | 2.0 KB | 1220d5805fbe... |
| ./zoning.pmtiles | 5.0 MB | 1220bfb6a867... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/zoning/zoning.parquet"
urllib.request.urlretrieve(url, "zoning.parquet")
gdf = gpd.read_parquet("zoning.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/96445a00a5d84419b8f0034568570523_3](https://gis.stlouiscountymo.gov/datasets/96445a00a5d84419b8f0034568570523_3)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://maps.stlouisco.com/hosting/rest/services/Maps/AGS_Zoning/MapServer/3

Fetched as the county's ArcGIS Hub shapefile export, because its GeoJSON export of this layer is defective (see below). The shapefile was reprojected to WGS84 (EPSG:4326) for consistency with the rest of this catalog; the county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet).

District code meanings are NOT published by St. Louis County in any machine-readable form: the layer exposes a bare `ZONING` string with no coded-value domain, and the service's `drawingInfo` is null. The names used in this collection's styles and column notes come from a third-party reproduction of St. Louis County Revised Ordinances section 1003.030, 'Establishment of Districts', at [Zoneomics](https://www.zoneomics.com/code/saint-louis-county-unincorporated-MO/chapter_4) (amendment note O. No. 26111, 6-30-15). That is a republisher, not the county; the authoritative text is Chapter 1003 of the county ordinances. The `FP` prefix seen on codes such as `FPR2` and `FPC8` corresponds to the ordinance's `FP` Flood Plain district.
UPSTREAM DEFECT: the county's GeoJSON export of this layer declares WGS84 but returns coordinates around longitude -130, latitude 41 - off the Oregon coast, roughly 3,000 km from St. Louis County. The shapefile export is correct, so this collection is built from that instead. Its `.prj` is also wrong (it names State Plane Missouri East while the coordinates are Web Mercator), so the conversion overrides the declared CRS with EPSG:3857 and reprojects from there. The result matches the county boundary collection's extent to four decimal places.
Minimum lot sizes from the same table order the residential districts by density: R-1 one acre, R-1A 22,000 sq ft, R-2 15,000, R-3 10,000, R-4 7,500, R-5 6,000, R-6A 4,000, R-6AA 3,000, R-6 2,000, R-7 1,750, R-8 500. Note that R-6A and R-6AA permit LARGER lots than R-6, so the codes do not sort alphabetically by density.

Fetch command:

    curl -L 'https://gis.stlouiscountymo.gov/api/download/v1/items/96445a00a5d84419b8f0034568570523/shapefile?layers=3' -o layer.zip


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
