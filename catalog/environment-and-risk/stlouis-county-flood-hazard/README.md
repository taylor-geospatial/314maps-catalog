# FEMA Flood Hazard Areas

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/collection.json) — canonical source.

FEMA flood hazard areas in St. Louis County, Missouri, from the county's adopted Flood Insurance Rate Map: Special Flood Hazard Areas subject to a 1% annual chance of flooding, areas of 0.2% annual chance, and the regulatory floodway.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.73622602060453, 38.386689, -90.11769486381304, 38.891192]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| FLD_ZONE | string | FEMA flood zone designation as published in the National Flood Hazard Layer. Derived distribution: `AE` 1,968, `AH` 140, `A` 40, `AO` 2, and 1,970 rows labelled '0.2 PCT ANNUAL CHANCE FLOOD HAZARD'. Zone meanings come from FEMA's own NFIP definitions, cited in the README, not from the county. |
| FLOODWAY | string | Marks the regulatory floodway. Derived: 59 of 4,120 rows carry `FLOODWAY` and the rest are blank, not null. The 59 floodway polygons are byte-identical duplicates of 59 Special Flood Hazard Area polygons; see this collection's notes. |
| ZONE_CLASS | string | Added during assembly, not present upstream: a six-class grouping of FLD_ZONE and FLOODWAY suitable for a legend, since neither source column alone separates the floodway from the 1% and 0.2% areas. Used by this collection's styles. |
| SOURCE_SUBLAYER | string | Added during assembly, not present upstream: which of the county's flood sublayers the row came from, since three sublayers were merged into this one collection. Derived: 'Special Flood Hazard Area (1% annual chance)' 2,150 rows and 'Other Flood Areas (0.2% annual chance)' 1,970 rows. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float, ymin: float, xmax: float, ymax: float> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./flood-hazard.parquet | 31.9 MB | 12202ea062ca... |
| ./README.md | 6.8 KB | 12207ae161f6... |
| ./flood-hazard.pmtiles | 11.5 MB | 1220ff7a2920... |
| ./styles/default.json | 1.7 KB | 1220a08c5d7d... |
| ./flood-hazard.thumb.jpg | 145.0 KB | 1220faef2ec1... |
| ./styles/style-fema-zone.json | 1.5 KB | 12204fbb9cb0... |
| ./styles/style-floodway.json | 1.2 KB | 1220245c0367... |
| ./styles/style-severity.json | 1.7 KB | 1220514b1422... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/natural-disaster-and-environmental/flood-hazard/flood-hazard.parquet"
urllib.request.urlretrieve(url, "flood-hazard.parquet")
gdf = gpd.read_parquet("flood-hazard.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/96445a00a5d84419b8f0034568570523](https://gis.stlouiscountymo.gov/datasets/96445a00a5d84419b8f0034568570523)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://maps.stlouisco.com/hosting/rest/services/Maps/AGS_Zoning/MapServer

Fetched through the county's ArcGIS Hub download API because the upstream service host (`maps.stlouisco.com`) returns HTTP 403 to automated clients. The Hub reprojects its exports, so this collection is in WGS84 (EPSG:4326) and the county's native State Plane coordinates are not recoverable through this route.

This collection merges two sublayers of the county's `AGS_Zoning` service: Special Flood Hazard Areas (1% annual chance, sublayer 1, 2,150 features) and Other Flood Areas (0.2% annual chance, sublayer 2, 1,970 features), for 4,120 features. The service's third flood sublayer, FEMA Floodway (sublayer 4, 59 features), was NOT added separately: its 59 geometries are identical to the 59 rows of sublayer 1 where `FLOODWAY = 'FLOODWAY'`, verified by comparing total area and with `ST_Equals` (all 59 matched). Publishing it as its own collection would have duplicated those features. The floodway is instead a value of the derived `ZONE_CLASS` column, so it is still separately styleable and mappable.
`SOURCE_SUBLAYER` records which sublayer each row came from. `FLD_ZONE` carries FEMA's own zone codes (AE, AH, A, AO); their definitions are FEMA's, see the [FEMA flood zone glossary](https://www.fema.gov/glossary/flood-zones). The county's DCAT feed describes every sublayer of this service as 'Zoning District Boundaries', which is wrong for the flood sublayers; the description here was not copied from it.

Fetch command:

    curl -L 'https://gis.stlouiscountymo.gov/api/download/v1/items/96445a00a5d84419b8f0034568570523/geojson?layers=1'  # and layers=2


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
