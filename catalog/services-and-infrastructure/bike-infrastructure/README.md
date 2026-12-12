# Bike Infrastructure

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/bike-infrastructure/collection.json) — canonical source.

Bicycle infrastructure from the city's Biking Infrastructure Map service: existing bike facilities by type, the Brickline Greenway and Hodiamont Trail, park paths, multi-use paths, and planned and funded major bike facility projects. Mirrored from [the city's open data portal](https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Biking_Infrastructure_Map/MapServer); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/transportation-infrastructure-and-utilities/bike-infrastructure/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![bike](https://img.shields.io/badge/bike-blue) ![infrastructure](https://img.shields.io/badge/infrastructure-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/bike-infrastructure/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.32566218588272, 38.53389522980284, -90.13553780482623, 38.77066922575684]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| Shape | binary |  |
| StreetName | string |  |
| LeftCityCode | string |  |
| BikeFacilityType | string |  |
| GlobalID | string |  |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| source_layer | string |  |
| Shape_Leng | double |  |
| Name | string |  |
| Type | string |  |
| StudyArea | string |  |
| Length | double |  |
| Shape.STLength() | double |  |
| OBJECTID_1 | int64 |  |
| ET_ID | int32 |  |
| FROM_ | string |  |
| TO_ | string |  |
| FAC_TYPE | string |  |
| F_STATU | string |  |
| ON_OFF_ST | string |  |
| Miles | double |  |
| GtwyBkPln | string |  |
| BikeSTL | string |  |
| Project | string |  |
| Initial_Pr | string |  |
| Initial_Yr | int32 |  |
| F_Notes | string |  |
| SPEED | double |  |
| FCLASS | double |  |
| JURISDICTI | string |  |
| GBP_REC | string |  |
| COUNTY | string |  |
| AUDIT_YR | int32 |  |
| Con_Stripe | string |  |
| Con_Mark | string |  |
| Con_Sign | string |  |
| Con_Pave | string |  |
| Con_Other | string |  |
| Other_Type | string |  |
| Audit_Note | string |  |
| GBP_REC_EX | string |  |
| F_STATUS | string | Coded values from the city's service: Plannged = Planned. |
| Initial_Year | string |  |
| ID | int32 |  |
| EWG_ID | string |  |
| Detail | string |  |
| ProjSPON | string |  |
| Cost | int32 |  |
| EngYEAR | string |  |
| ConsYEAR | string |  |
| EWGfundCAT | string |  |
| Comments | string |  |
| BikeFacMap | string |  |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./bike-infrastructure.parquet | 426.5 KB | 12201e093aea... |
| ./bike-infrastructure.pmtiles | 1.2 MB | 12208472f2d6... |
| ./styles/default.json | 2.0 KB | 1220ed376cca... |
| ./thumbnail.png | 404.2 KB | 1220a200124e... |
| ./styles/style-network.json | 1.6 KB | 12209a4c0034... |
| ./styles/style-planned.json | 1.2 KB | 12200f1f97e5... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/bike-infrastructure/bike-infrastructure.parquet"
urllib.request.urlretrieve(url, "bike-infrastructure.parquet")
gdf = gpd.read_parquet("bike-infrastructure.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Biking_Infrastructure_Map/MapServer](https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Biking_Infrastructure_Map/MapServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Biking_Infrastructure_Map/MapServer). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Biking_Infrastructure_Map/MapServer --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

The service splits the network across five layers; all five were extracted and merged, with a `source_layer` column recording which one each feature came from.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.


## Attribution

City of St. Louis — Planning and Urban Design

## License

[other](https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Biking_Infrastructure_Map/MapServer)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
