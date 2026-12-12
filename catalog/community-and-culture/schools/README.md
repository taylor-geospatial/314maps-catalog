# City Public Schools

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/collection.json) — canonical source.

City of St. Louis public school information including school name, school address, grades, and ages. Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=125); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/education-and-training/schools/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![schools](https://img.shields.io/badge/schools-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.30500048581557, 38.554646252404936, -90.19139051644751, 38.72132174628509]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| Score | double |  |
| Match_type | string |  |
| Match_addr | string |  |
| Addr_type | string |  |
| AddNum | string |  |
| Side | string |  |
| StPreDir | string |  |
| StPreType | string |  |
| StName | string |  |
| StType | string |  |
| StDir | string |  |
| StAddr | string |  |
| City | string |  |
| County | string |  |
| State | string |  |
| StateAbbr | string |  |
| RegionAbbr | string |  |
| ZIP | string |  |
| ZIP4 | string |  |
| X | double |  |
| Y | double |  |
| DisplayX | double |  |
| DisplayY | double |  |
| Xmin | double |  |
| Xmax | double |  |
| Ymin | double |  |
| Ymax | double |  |
| User_fld | string |  |
| Comp_score | string |  |
| Status | string |  |
| IN_Street | string | The city's service labels this field 'Street or Intersection'. |
| IN_ZIP | string | The city's service labels this field 'ZIP Code'. |
| USER_School_Name | string | The city's service labels this field 'School Name'. |
| USER_Street_Address | string | The city's service labels this field 'Street Address'. |
| USER_State | string | The city's service labels this field 'State'. |
| USER_City | string | The city's service labels this field 'City'. |
| USER_ZIP | int32 | The city's service labels this field 'ZIP'. |
| USER_School_System | string | The city's service labels this field 'School System'. |
| POINT_X | double |  |
| POINT_Y | double |  |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./schools.parquet | 37.2 KB | 1220ebe08bc6... |
| ./schools.pmtiles | 382.0 KB | 1220ad6cd505... |
| ./styles/default.json | 1.3 KB | 1220b1c57489... |
| ./styles/style-plain.json | 799 B | 1220662e5b84... |
| ./styles/style-system.json | 2.1 KB | 12201be29dd5... |
| ./thumbnail.png | 195.4 KB | 12209b87b3ed... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/schools.parquet"
urllib.request.urlretrieve(url, "schools.parquet")
gdf = gpd.read_parquet("schools.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Schools/FeatureServer](https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Schools/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=125). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Schools/FeatureServer --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.


## Attribution

City of St. Louis — Planning and Urban Design

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=125)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
