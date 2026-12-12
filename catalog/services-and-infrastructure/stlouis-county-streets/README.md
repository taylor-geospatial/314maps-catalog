# Street Centerlines

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/collection.json) — canonical source.

Street centerlines with address ranges within St. Louis County and St. Louis City, Missouri. The County maintains this file for the whole metropolitan core, so it reaches beyond the county line - see `COUNTYLEFT` and `COUNTYRIGHT`.

![st-louis-county](https://img.shields.io/badge/st--louis--county-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![county-government](https://img.shields.io/badge/county--government-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![flood](https://img.shields.io/badge/flood-blue) ![emergency-services](https://img.shields.io/badge/emergency--services-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue) ![geoparquet](https://img.shields.io/badge/geoparquet-blue) ![stac](https://img.shields.io/badge/stac-blue) ![pmtiles](https://img.shields.io/badge/pmtiles-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.749155, 38.39373568758516, -90.123906, 38.881941480998485]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int32 | Esri system row identifier. Unique within the layer but not stable across refreshes of the source, so do not use it as a join key between this mirror and a later copy. |
| STRDIR | string | Directional prefix or suffix, for example N or SW. |
| STRNAME | string | Street name without direction or suffix. |
| STRSUF | string | Street type suffix, for example AVE, RD, BLVD. |
| FULL_NAME | string | Assembled street name. Derived: the most useful single column for labelling, since it combines direction, name and suffix. |
| ALIAS | string | Alternate name for the segment, where one exists. |
| LEFTADD1 | int32 | Low address number in the left-side range. |
| LEFTADD2 | int32 | High address number in the left-side range. |
| RIGHTADD1 | int32 | Low address number in the right-side range. |
| RIGHTADD2 | int32 | High address number in the right-side range. |
| CITYLEFT | string | Municipality on the left side of the segment. |
| CITYRIGHT | string | Municipality on the right side of the segment. |
| ZIPLEFT | string | ZIP Code on the left side of the segment. |
| ZIPRIGHT | string | ZIP Code on the right side of the segment. |
| SYMBOL | int32 | Cartographic symbol code, 1 through 8. Undocumented: the county publishes no legend for these values, so they are treated as opaque classes rather than given invented names. Derived: class 2 covers 66,040 of 81,361 segments. |
| HWYCLASS | string | Highway classification code. Undocumented: the county publishes no code list for these values. Derived distribution: null on 65,466 of 81,361 segments, then `CRS` 9,322, `ARS` 4,260, `CRS2` 1,722, `PKS` 201 and `PVT` 196. Because four in five segments are unclassified, a map styled on this column is mostly fallback colour; the style that uses it says so. |
| RAMPFROM | string | Road the ramp leaves, where the segment is a ramp. |
| RAMPTO | string | Road the ramp joins, where the segment is a ramp. |
| EXITNO | string | Highway exit number, where the segment is an exit. |
| last_edited_date | timestamp[us, tz=UTC] | Esri system timestamp: when the row was last edited. The most reliable indication of how current an individual feature is, since the county publishes no per-layer currency statement. |
| COUNTYLEFT | string | County on the left side of the segment. Derived: this is how the overlap with the City of St. Louis is visible - 65,415 segments are in St. Louis County and 15,484 in St. Louis City, which is a separate jurisdiction covered by the companion city catalog. See the root README. |
| COUNTYRIGHT | string | County on the right side of the segment. |
| MSAG_COMMUNITY_LEFT | string | Master Street Address Guide community on the left side, used for 911 address validation. |
| MSAG_COMMUNITY_RIGHT | string | Master Street Address Guide community on the right side. |
| STATUS | string | Segment status. Derived: `Current` 80,850, `Historical` 297, `Preliminary` 118, null 96. A consumer mapping the present street network should filter to Current. |
| geometry | binary | Feature geometry, WKB, EPSG:4326. |
| geometry_bbox | struct<xmin: float, ymin: float, xmax: float, ymax: float> | Per-row bounding box struct (xmin, ymin, xmax, ymax) used as the GeoParquet covering column, so a reader can skip row groups that fall outside a query window. Derived at conversion time, not from the source. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./streets.parquet | 8.7 MB | 12203c14ace8... |
| ./README.md | 7.9 KB | 12200bb2ff04... |
| ./streets.pmtiles | 39.0 MB | 12205cbdd38b... |
| ./styles/default.json | 2.0 KB | 1220438f0882... |
| ./streets.thumb.jpg | 202.2 KB | 1220dbabfdb2... |
| ./styles/style-cartographic-class.json | 2.2 KB | 1220ebadd8a4... |
| ./styles/style-highway-class.json | 2.1 KB | 12205da1759e... |
| ./styles/style-status.json | 1.6 KB | 122022759000... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/transportation/streets/streets.parquet"
urllib.request.urlretrieve(url, "streets.parquet")
gdf = gpd.read_parquet("streets.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://gis.stlouiscountymo.gov/datasets/7bdfd2d7880c4a52b765cc1e7192cee8_1](https://gis.stlouiscountymo.gov/datasets/7bdfd2d7880c4a52b765cc1e7192cee8_1)

## Processing Notes

Mirrored from the St. Louis County Geospatial Data Center on 2026-12-09. Upstream service: https://maps.stlouisco.com/hosting/rest/services/Maps/StreetsCenterlines/MapServer/1

Fetched through the county's ArcGIS Hub download API because the upstream service host (`maps.stlouisco.com`) returns HTTP 403 to automated clients. The Hub reprojects its exports, so this collection is in WGS84 (EPSG:4326) and the county's native State Plane coordinates are not recoverable through this route.

The county maintains this centerline file for the wider metropolitan core, not just the county. Derived from the published data: 65,415 segments have `COUNTYLEFT = 'SAINT LOUIS COUNTY'`, 15,484 have `'SAINT LOUIS CITY'`, and the remainder fall in Jefferson, Franklin, St. Charles and Madison counties. The city segments overlap the companion City of St. Louis catalog's own `streets` collection; this is the one intentional overlap between the two catalogs. Filter on `COUNTYLEFT` to get county-only geometry.

Fetch command:

    curl -L 'https://gis.stlouiscountymo.gov/api/download/v1/items/7bdfd2d7880c4a52b765cc1e7192cee8/geojson?layers=1'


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
