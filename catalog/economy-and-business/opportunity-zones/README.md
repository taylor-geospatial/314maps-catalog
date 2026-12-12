# Qualified Opportunity Zones

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/business-and-industry/opportunity-zones/collection.json) — canonical source.

Qualified Opportunity Zones (QOZs) within the City of Saint Louis. Qualified Opportunity Zones are nominated for that designation by the state and that nomination has been certified by the Secretary of the U.S. Treasury via his delegation authority to the Internal Revenue Service. More Info: [https://www.irs.gov/newsroom/opportunity-zones-frequently-asked-questions](https://www.irs.gov/newsroom/opportunity-zones-frequently-asked-questions) [https://www.cdfifund.gov/Pages/Opportunity-Zones.aspx](https://www.cdfifund.gov/Pages/Opportunity-Zones.aspx) Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=59); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/business-and-industry/opportunity-zones/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![opportunity](https://img.shields.io/badge/opportunity-blue) ![zones](https://img.shields.io/badge/zones-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/business-and-industry/opportunity-zones/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.2899212186781, 38.53185912114699, -90.166415192453, 38.77443816854672]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| Case_Number | string |  |
| District_Name | string |  |
| District_Location | string |  |
| District_Type | string |  |
| Shape__Area | double | Feature area as computed by the service (ESRI Shape.STArea(), in the service's projection units). |
| Shape__Length | double | Feature perimeter or length as computed by the service (ESRI Shape.STLength(), in the service's projection units). |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| geometry_bbox | struct<xmin: float not null, ymin: float not null, xmax: float not null, ymax: float not null> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./opportunity-zones.parquet | 66.6 KB | 1220bb7771da... |
| ./opportunity-zones.pmtiles | 56.3 KB | 1220a8f07589... |
| ./styles/default.json | 775 B | 12208ac754b0... |
| ./styles/style-boundaries.json | 476 B | 122031c4a4d9... |
| ./styles/style-labeled.json | 1.1 KB | 122087df6f51... |
| ./thumbnail.png | 388.8 KB | 12208fc5f731... |
| https://www.stlouis-mo.gov/data/upload/data-files/OpportunityZones.geojson | 162.3 KB | 12206575e743... |
| https://www.stlouis-mo.gov/data/upload/data-files/OpportunityZones.zip | 56.7 KB | 12201f1be0ec... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/business-and-industry/opportunity-zones/opportunity-zones.parquet"
urllib.request.urlretrieve(url, "opportunity-zones.parquet")
gdf = gpd.read_parquet("opportunity-zones.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://maps8.stlouis-mo.gov/arcgis/rest/services/SLDC/Opportunity_Zones/FeatureServer](https://maps8.stlouis-mo.gov/arcgis/rest/services/SLDC/Opportunity_Zones/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=59). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://maps8.stlouis-mo.gov/arcgis/rest/services/SLDC/Opportunity_Zones/FeatureServer --layers "Opportunity Zones" --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.

The city's own file(s) are published as `source` assets on this collection, linked directly to stlouis-mo.gov — this mirror never becomes the only way to reach the original.


## Attribution

City of St. Louis — St. Louis Development Corporation

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=59)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
