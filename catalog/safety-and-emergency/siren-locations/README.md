# Siren Locations

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/siren-locations/collection.json) — canonical source.

Public emergency siren locations. While these sirens are generally thought of as "tornado sirens" they can be used in other circumstances/emergencies. Mirrored from [the city's open data portal](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=132); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/law-safety-and-justice/siren-locations/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![siren](https://img.shields.io/badge/siren-blue) ![locations](https://img.shields.io/badge/locations-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/siren-locations/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.31539648450195, 38.54270827851776, -90.18308809668325, 38.76487441426991]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| OBJECTID | int64 |  |
| Shape | binary |  |
| Siren | int16 | Identifier of the outdoor warning siren (the portal's siren spreadsheet labels this 'Siren Number'). |
| SIREN_LOCATION_ADDRESS | string | Address/location of the siren (portal label 'Siren Location/Address'). |
| Property_Comments | string |  |
| PROPERTY_OWNER | string |  |
| FACILITY | string | Facility the siren is located at (name-based; this extract is a field-inspection layer richer than the portal spreadsheet). |
| Solar_Panels_Condition | string | Condition of the siren's solar panels; Batteries_Condition and SolarandBatteryNotes are the companion battery fields (name-based inspection fields). |
| Batteries_Condition | string |  |
| SolarandBatteryNotes | string |  |
| TYPE | string | Siren type/model (name-based). |
| Date_Last_Tested | timestamp[us] | Date the siren was last tested; 'Working' records whether it worked (name-based inspection fields). |
| Working | string |  |
| Numberofcells | double |  |
| Avg_Ambient | double | The city's service labels this field 'Average Ambient'. |
| Anyunusualsoundeventsduringtest | string | The city's service labels this field 'Unusal Sound Events During Testing'. |
| Birthmarkvisible | string |  |
| PoleMount | string |  |
| PoleHeight | double | Height of the siren pole; PoleMount, PoleLean, Polemountedin and PoleConditionNotes describe the pole installation and condition (name-based inspection fields). |
| Solar | string |  |
| Any_nearby_encroachments_or_cle | string | The city's service labels this field 'Nearby Encroachments or Overhead/Vertical Clearance Issues'. |
| MinAmbient | double | The city's service labels this field 'Minimum Ambient'. |
| MaxAmbient | double | The city's service labels this field 'Maximum Ambient'. |
| PoleConditionNotes | string |  |
| OtherNotes | string |  |
| PoleLean | string |  |
| Polemountedin | string |  |
| Isthepoledirectlyadjacenttotraf | string | The city's service labels this field 'Pole Directly Adjacent to Driving Traffic Within 20 feet'. |
| GeneralSurroundings | string |  |
| Isthepolepubliclyaccessibleorbe | string | The city's service labels this field 'Pole Publicly Accessible'. |
| Location_Description | string |  |
| Z | string |  |
| Xfield | double | The city's service labels this field 'X'. |
| Yfield | double | The city's service labels this field 'Y'. |
| GlobalID | string |  |
| CreationDate | timestamp[us] |  |
| Creator | string |  |
| EditDate | timestamp[us] |  |
| Editor | string |  |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./siren-locations.parquet | 27.3 KB | 122038641156... |
| ./siren-locations.pmtiles | 293.5 KB | 12209c0f49ce... |
| ./styles/default.json | 836 B | 1220ba06d0cf... |
| ./styles/style-ownership.json | 1.4 KB | 122005c68a9e... |
| ./styles/style-plain.json | 782 B | 1220b3ef72cc... |
| ./thumbnail.png | 188.0 KB | 12205b377fd7... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/siren-locations/siren-locations.parquet"
urllib.request.urlretrieve(url, "siren-locations.parquet")
gdf = gpd.read_parquet("siren-locations.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://maps8.stlouis-mo.gov/arcgis/rest/services/BPS/City_of_St__Louis_Firehouses_and_Outdoor_Warning_Sirens1/MapServer](https://maps8.stlouis-mo.gov/arcgis/rest/services/BPS/City_of_St__Louis_Firehouses_and_Outdoor_Warning_Sirens1/MapServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=132). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://maps8.stlouis-mo.gov/arcgis/rest/services/BPS/City_of_St__Louis_Firehouses_and_Outdoor_Warning_Sirens1/MapServer --layers "Outdoor Warning Siren Locations" --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics, so a spatial filter can skip most of the file over the network — and tiled to PMTiles with tippecanoe.


## Attribution

City of St. Louis — City Emergency Management Agency

## License

[other](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=132)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
