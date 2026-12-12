# May 2025 Tornado Damage

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-damage-2025/collection.json) — canonical source.

NWS/NOAA damage assessment data for the May 2025 St. Louis tornado, with Prop NS property stabilization and sales status. Mirrored from [the city's open data portal](https://stlcity.maps.arcgis.com/home/item.html?id=d2f73ad3cd2b434b91c6eacaef94df32); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/law-safety-and-justice/tornado-damage-2025/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![tornado](https://img.shields.io/badge/tornado-blue) ![damage](https://img.shields.io/badge/damage-blue) ![2025](https://img.shields.io/badge/2025-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-damage-2025/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.3344360917522, 38.6318933334107, -89.9732605546308, 38.7971232170628]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| FID | int64 |  |
| Id | int32 |  |
| event_id | string |  |
| stormdate | timestamp[us] |  |
| stormtime | string |  |
| starttime | timestamp[us] |  |
| starttimez | string |  |
| endtime | timestamp[us] |  |
| endtimez | string |  |
| startlat | double |  |
| startlon | double |  |
| endlat | double |  |
| endlon | double |  |
| length | double |  |
| width | double |  |
| injuries | float |  |
| fatalities | int32 |  |
| efscale | string |  |
| efnum | int32 |  |
| qc | string |  |
| maxwind | int32 |  |
| cropdamage | double |  |
| propdamage | double |  |
| comments | string |  |
| wfo | string |  |
| image_full | string |  |
| Shape__Length | double | Feature perimeter or length as computed by the service (ESRI Shape.STLength(), in the service's projection units). |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| source_layer | string |  |
| surveydate | timestamp[us] |  |
| surveytime | string |  |
| damage | float |  |
| damage_txt | string |  |
| dod_txt | string |  |
| damage_dir | string |  |
| windspeed | string |  |
| deaths | float |  |
| lat | double |  |
| lon | double |  |
| office | string |  |
| image | string |  |
| dod | float |  |
| surveytype | string |  |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./tornado-damage-2025.parquet | 38.8 KB | 1220071dd387... |
| ./tornado-damage-2025.pmtiles | 102.3 KB | 12204e19ae59... |
| ./styles/default.json | 2.2 KB | 12205d7013aa... |
| ./styles/style-layers.json | 1.5 KB | 1220b5a362a2... |
| ./styles/style-path.json | 738 B | 12206e3b52b4... |
| ./thumbnail.png | 287.4 KB | 1220a44d84a2... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-damage-2025/tornado-damage-2025.parquet"
urllib.request.urlretrieve(url, "tornado-damage-2025.parquet")
gdf = gpd.read_parquet("tornado-damage-2025.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/NS_Tornado_Map_WFL1/FeatureServer](https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/NS_Tornado_Map_WFL1/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://stlcity.maps.arcgis.com/home/item.html?id=d2f73ad3cd2b434b91c6eacaef94df32). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/NS_Tornado_Map_WFL1/FeatureServer --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.


## Attribution

City of St. Louis — City Emergency Management Agency

## License

[other](https://stlcity.maps.arcgis.com/home/item.html?id=d2f73ad3cd2b434b91c6eacaef94df32)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
