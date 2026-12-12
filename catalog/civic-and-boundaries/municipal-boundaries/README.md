# Municipal Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/collection.json) — canonical source.

Municipal boundaries within St. Louis County, Missouri. Polygons tagged `UNINCORPORATED` are the parts of the county that belong to no municipality and are governed directly by the County.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.7361761448005, 38.38780752558651, -90.11769485575401, 38.891753]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int32 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| SQ_MILES | double | Area in square miles as published by the county. Computed upstream in the native State Plane CRS, so it is more trustworthy than an area recomputed from the reprojected WGS84 geometry in this file. |
| MUNICIPALITY | string | Name of the municipality the feature falls in. Unincorporated county is represented differently per layer; check each collection's own notes before assuming a blank means unknown. |
| MUNI | string | Short municipality name or abbreviation used by the county. |
| MUNICODE | string | County municipality code, zero-padded to three characters. Derived: `000` marks unincorporated county and is the most common value. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./municipal-boundaries.parquet | 845.4 KB | 1220104c6ef2... |
| ./README.md | 5.6 KB | 122094add417... |
| ./municipal-boundaries.pmtiles | 368.3 KB | 122021648fb3... |
| ./styles/default.json | 1.9 KB | 12208f58005e... |
| ./municipal-boundaries.thumb.jpg | 126.9 KB | 12205a15e6d9... |
| ./styles/style-area.json | 1.6 KB | 12201358e0ce... |
| ./styles/style-municipality.json | 1.9 KB | 12200cb78a7a... |
| ./styles/style-reference.json | 1.4 KB | 12205298fbaa... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/urban-planning/municipal-boundaries/municipal-boundaries.parquet"
urllib.request.urlretrieve(url, "municipal-boundaries.parquet")
gdf = gpd.read_parquet("municipal-boundaries.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/2273a9e78bae4b94a2a1e6bf67e375e1_10](https://gis.stlouiscountymo.gov/datasets/2273a9e78bae4b94a2a1e6bf67e375e1_10)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://maps.stlouisco.com/hosting/rest/services/Maps/AGS_Jurisdictions/MapServer/10

Fetched through the county's ArcGIS Hub download API because the upstream service host (`maps.stlouisco.com`) returns HTTP 403 to automated clients. The Hub reprojects its exports, so this collection is in WGS84 (EPSG:4326) and the county's native State Plane coordinates are not recoverable through this route.

Derived from the published data: 126 polygons naming 87 distinct municipalities, plus 37 polygons tagged `UNINCORPORATED`. A municipality may appear as several polygons where its territory is not contiguous.

Fetch command:

    curl -L 'https://gis.stlouiscountymo.gov/api/download/v1/items/2273a9e78bae4b94a2a1e6bf67e375e1/geojson?layers=10'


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
