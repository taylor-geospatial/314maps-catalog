# Neighborhood Organizations

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/community/neighborhood-organizations/collection.json) — canonical source.

Neighborhood Organizations as exported 6-20-20 Mirrored from [the city's open data portal](https://stlcity.maps.arcgis.com/home/item.html?id=ac198aeb9592458b8591c7258e719ad1); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/community/neighborhood-organizations/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![neighborhood](https://img.shields.io/badge/neighborhood-blue) ![organizations](https://img.shields.io/badge/organizations-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/community/neighborhood-organizations/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.3204926500021, 38.5330161000027, -90.1750452510021, 38.7743379120027]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| F501c3 | string |  |
| active | string |  |
| altContactName | string |  |
| bndryConfirmed | string |  |
| boundaryDesc | string |  |
| boundarySrc | string |  |
| catchment | string |  |
| cbdo | string |  |
| cbnMember | string |  |
| chdo | string |  |
| cityCounty | string |  |
| facebook | string |  |
| fillColor | string |  |
| incorporated | string |  |
| labelForMap | string |  |
| labelPoint | string |  |
| lastUpdate | string |  |
| mainContactName | string |  |
| matchToCityNbrhd | string |  |
| mtgDateTime | string |  |
| mtgLocation | string |  |
| name | string |  |
| nbrhdNum | int32 |  |
| orgType | string |  |
| slacoMember | string |  |
| nameId | string |  |
| Shape__Area | double | Feature area as computed by the service (ESRI Shape.STArea(), in the service's projection units). |
| Shape__Length | double | Feature perimeter or length as computed by the service (ESRI Shape.STLength(), in the service's projection units). |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./neighborhood-organizations.parquet | 78.5 KB | 12205329c100... |
| ./neighborhood-organizations.pmtiles | 613.3 KB | 1220674faaca... |
| ./styles/city-renderer.json | 795 B | 122050211d8f... |
| ./styles/default.json | 1.8 KB | 122033c74bb2... |
| ./styles/style-501c3.json | 1.1 KB | 1220abdfafe4... |
| ./styles/style-boundaries.json | 498 B | 12208659ddec... |
| ./thumbnail.png | 387.8 KB | 12205fee4d44... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/community/neighborhood-organizations/neighborhood-organizations.parquet"
urllib.request.urlretrieve(url, "neighborhood-organizations.parquet")
gdf = gpd.read_parquet("neighborhood-organizations.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Neighborhood_Organizations/FeatureServer](https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Neighborhood_Organizations/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://stlcity.maps.arcgis.com/home/item.html?id=ac198aeb9592458b8591c7258e719ad1). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Neighborhood_Organizations/FeatureServer --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.


## Attribution

City of St. Louis — Neighborhood Stabilization / CSB

## License

[other](https://stlcity.maps.arcgis.com/home/item.html?id=ac198aeb9592458b8591c7258e719ad1)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
