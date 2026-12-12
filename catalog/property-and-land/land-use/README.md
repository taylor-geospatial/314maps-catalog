# Strategic Land Use Plan

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/land-use/collection.json) — canonical source.

Strategic land use (SLUP),parcel, and zoning data Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=78); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/urban-development-and-planning/land-use/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![land](https://img.shields.io/badge/land-blue) ![use](https://img.shields.io/badge/use-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/land-use/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.3205682511757, 38.5332830931291, -90.1751264641654, 38.7743467187954]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| FID | int64 |  |
| OBJECTID_1 | int32 |  |
| Status | string | Status of the plan geography (all rows are 'Active' via the Boundary field in the current extract). |
| SLUP_LATES | string | Strategic Land Use Plan category code (latest designation): NPA Neighborhood Preservation Area, NDA Neighborhood Development Area, NCA Neighborhood Commercial Area, RCA Regional Commercial Area, BIPA Business/Industrial Preservation Area, BIDA Business/Industrial Development Area, IPDA Institutional Preservation and Development Area, ROSPDA Recreational/Open Space Preservation and Development Area, SMUA Specialty Mixed Use Area, OA Opportunity Area (category names from the city's adopted 2005 Strategic Land Use Plan document). |
| SUM_COUNTE | double |  |
| ORIG_FID | int32 |  |
| Boundary | string | Whether the geography is the active plan boundary ('Active' in current data). |
| NOCATS | string |  |
| NAME | string | Name of the SLUP amendment area the polygon belongs to, where applicable (e.g. '26 Midtown Corridor'); blank for unamended base-plan areas. |
| PLANNER | string | Planning staff member associated with the amendment record. |
| UPDATED | timestamp[us] | Date the record was last updated. |
| COMMENTS | string | Planner's free-text comments on the amendment/designation. |
| PDA_RESOLU | string | Planning agency resolution reference for the amendment that set this designation (PDA_RESOL_ is the truncated companion field; inferred from name). |
| PDA_RESOL_ | string |  |
| APPROVED | string | Approval date/flag for the amendment (name-based). |
| WIP_MTG_DA | timestamp[us] |  |
| GEOGRAPHY | string | List of city block numbers / census identifiers the amendment covers (observed values are space-separated block numbers). |
| Shape_Leng | double |  |
| Shape_Area | double |  |
| Acres | double | Polygon area in acres. |
| Shape__Area | double | Feature area as computed by the service (ESRI Shape.STArea(), in the service's projection units). |
| Shape__Length | double | Feature perimeter or length as computed by the service (ESRI Shape.STLength(), in the service's projection units). |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./land-use.parquet | 5.3 MB | 1220dfbfaa37... |
| ./land-use.pmtiles | 8.0 MB | 1220aef68863... |
| ./styles/default.json | 1.8 KB | 1220ed8edd56... |
| ./styles/style-amendments.json | 1.2 KB | 1220021c03a0... |
| ./styles/style-boundaries.json | 462 B | 122028fc3221... |
| ./thumbnail.png | 465.8 KB | 12203f9f50b0... |
| https://www.stlouis-mo.gov/data/upload/data-files/SLUPShapefiles2019.zip | 4.4 MB | 1220aea74851... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/land-use/land-use.parquet"
urllib.request.urlretrieve(url, "land-use.parquet")
gdf = gpd.read_parquet("land-use.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Strategic_Land_Use_Plan/FeatureServer](https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Strategic_Land_Use_Plan/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=78). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Strategic_Land_Use_Plan/FeatureServer --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

This mirrors the 2025 Strategic Land Use Plan from the live service. The 2019 shapefile edition the portal still offers is linked as a source asset but is not what this collection contains.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — Planning and Urban Design

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=78)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
