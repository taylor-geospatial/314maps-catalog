# Forest Park Trees

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/forest-park-trees/collection.json) — canonical source.

Forest Park Trees data Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=123); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/forest-park-trees/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![forest](https://img.shields.io/badge/forest-blue) ![park](https://img.shields.io/badge/park-blue) ![trees](https://img.shields.io/badge/trees-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/forest-park-trees/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.30421853468577, 38.62891548208673, -90.26397297350374, 38.64753723811479]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| ID | int32 |  |
| Status | string |  |
| Use_Class | int16 |  |
| Risk_Rating | string |  |
| Site | string |  |
| Common_Names | string |  |
| DBH | double | The city's service labels this field 'Size_DBH'. |
| Stems | int16 |  |
| Condition | string | Coded values from the city's service: N/A = Vacant. |
| Maintenance | string |  |
| Comment | string |  |
| Special | string |  |
| Data_Collected_By | string |  |
| Size_Class | string |  |
| Zone | int16 |  |
| Scientific_Name | string |  |
| Cultivar | string |  |
| Second_ID | string |  |
| Notes | string |  |
| Removed_By | string |  |
| Planted_By | string |  |
| Data_Collected_Date | timestamp[us] |  |
| Removal_Date | timestamp[us] |  |
| Planted_Date | timestamp[us] |  |
| Disease_Insect_Tool | string |  |
| Storm_Tool | string |  |
| Picture | string |  |
| GUID | string |  |
| Dedication_Program | string | Coded values from the city's service: TRIBUTE = Tree Tribute. |
| Dedicated_Year | timestamp[us] |  |
| Dedicated_To | string |  |
| Hardware_Installed | string | Coded values from the city's service: SS = Support System; LP = Lighting Protection; LF = Light Fixtures; MI = Multiple Installed; CB = Cable and/or Brace. |
| Occupancy_Rate | string | Coded values from the city's service: R = Rare; O = Occasional; F = Frequent; C = Constant. |
| Genus | string |  |
| Family | string |  |
| Subtaxa | string |  |
| Height | int16 |  |
| Crown_Spread | string |  |
| FPAC_Zone | int16 |  |
| FPF_Zone | int16 |  |
| Multi_Stemmed | int16 |  |
| Replacement_Eligibility | int16 |  |
| Native | string |  |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./forest-park-trees.parquet | 1.4 MB | 1220f092bc91... |
| ./forest-park-trees.pmtiles | 8.7 MB | 12200933dfaa... |
| ./styles/city-renderer.json | 1.4 KB | 1220a4fbaf0e... |
| ./styles/default.json | 851 B | 1220755bb30c... |
| ./styles/style-condition.json | 1.8 KB | 122021f01285... |
| ./styles/style-size.json | 1.5 KB | 122056623603... |
| ./thumbnail.png | 810.6 KB | 1220e90fe686... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/forest-park-trees/forest-park-trees.parquet"
urllib.request.urlretrieve(url, "forest-park-trees.parquet")
gdf = gpd.read_parquet("forest-park-trees.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://maps8.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FOREST_PARK_TREES/FeatureServer](https://maps8.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FOREST_PARK_TREES/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=123). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://maps8.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FOREST_PARK_TREES/FeatureServer --layers "FOREST_PARK_TREES" --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.


## Attribution

City of St. Louis — Forestry

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=123)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
