# City Trees (Planting Sites)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/collection.json) — canonical source.

All mapped planting sites within the city for tree plantings managed by the Forestry Division. Street tree planting sites are re-used, while park tree sites tend not to be. This data contains vacant sites, as well. Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=121); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/city-trees/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![city](https://img.shields.io/badge/city-blue) ![trees](https://img.shields.io/badge/trees-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.31904392699794, 38.53802648580809, -90.18165914755824, 38.77227180490985]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| Shape | binary |  |
| GDB_GEOMATTR_DATA | binary |  |
| GUID | string |  |
| ON_ | string |  |
| STREET_NUM | string |  |
| STREET | string |  |
| COMMON | string |  |
| DBH | int32 |  |
| STEMS | int32 |  |
| CONDITION | string |  |
| STORM_DAMAGE | string |  |
| HARDSCAPE_DAMAGE | string |  |
| OVERHEAD_UTILITY | string |  |
| CLEARANCE | string |  |
| ADDRESS | string |  |
| ELIGIBLE | string |  |
| REPLANT | string |  |
| TREATED | string |  |
| LOCATION_TYPE | string |  |
| LOCATION | string |  |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./city-trees.parquet | 11.5 MB | 122014d271ae... |
| ./city-trees.pmtiles | 3.0 MB | 122057dd7fe8... |
| ./styles/city-renderer.json | 2.5 KB | 122078e05835... |
| ./styles/default.json | 815 B | 1220efab6528... |
| ./styles/style-condition.json | 2.0 KB | 1220e15a6f05... |
| ./styles/style-planting-sites.json | 1.3 KB | 12207585ec2c... |
| ./styles/style-size.json | 1.5 KB | 1220448e4357... |
| ./styles/style-species.json | 2.0 KB | 1220b8a56073... |
| ./thumbnail.png | 386.2 KB | 122050ba5069... |
| https://static.stlouis-mo.gov/open-data/FORESTRY/CITY_TREES.geojson | 72.7 MB | 12208b861999... |
| https://static.stlouis-mo.gov/open-data/FORESTRY/CITY_TREES.zip | 12.5 MB | 1220c43fcd43... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/city-trees.parquet"
urllib.request.urlretrieve(url, "city-trees.parquet")
gdf = gpd.read_parquet("city-trees.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://maps9.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FORESTRY_TREES/MapServer](https://maps9.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FORESTRY_TREES/MapServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=121). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://maps9.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FORESTRY_TREES/MapServer --layers "CITY_TREES_ALL_SITES" --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Forestry

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=121)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
