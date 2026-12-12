# HOLC Redlining Grades (1930s)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/holc-redlining/collection.json) — canonical source.

The 1930s Home Owners' Loan Corporation (HOLC) "residential security" grades for St. Louis, from the University of Richmond's Mapping Inequality project, which says of the source maps: "These maps, created in the 1930s, were used to grade the 'security' of real estate investments, leading to the practice known as redlining." Each polygon carries its grade — A ("Best"), B ("Still Desirable"), C ("Definitely Declining"), D ("Hazardous") — along with the neighborhood label from the original map sheet and the map's own fill color. Areas graded D were systematically denied mortgage capital, and the D-grade footprint remains one of the strongest predictors of present-day disinvestment; joining these 127 polygons against this catalog's parcel, vacancy, LRA land-bank and ACS income data shows that persistence directly.
Unlike the city's own datasets in this catalog, this is **not** City of St. Louis data: it is historical scholarship published by Mapping Inequality (Digital Scholarship Lab, University of Richmond), extracted for St. Louis from the project's national dataset as mirrored on Source Cooperative, and licensed CC BY-NC-SA 4.0 — the one collection in this catalog with a non-commercial license. Citation: Robert K. Nelson, LaDale Winling, et al., "Mapping Inequality," American Panorama, https://dsl.richmond.edu/panorama/redlining/. Explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/demographics/holc-redlining/collection.json).

![redlining](https://img.shields.io/badge/redlining-blue) ![holc](https://img.shields.io/badge/holc-blue) ![mapping-inequality](https://img.shields.io/badge/mapping--inequality-blue) ![history](https://img.shields.io/badge/history-blue) ![equity](https://img.shields.io/badge/equity-blue) ![st-louis](https://img.shields.io/badge/st--louis-blue) ![open-data](https://img.shields.io/badge/open--data-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/holc-redlining/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.39063, 38.51965, -90.17965, 38.75724]

## Temporal Coverage

- **Start**: 1930-01-01T00:00:00Z
- **End**: 1939-12-31T23:59:59Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| area_id | int32 | Mapping Inequality's id for the graded area. |
| city | string | City name as recorded by Mapping Inequality ('St. Louis'). |
| state | string | Two-letter state abbreviation ('MO'). |
| category | string | HOLC grade letter, duplicating `grade` per the source data dictionary. |
| grade | string | HOLC residential security grade: A ("Best"), B ("Still Desirable"), C ("Definitely Declining"), D ("Hazardous" — the redlined areas). |
| label | string | Area label from the original 1930s map sheet (e.g. 'D4'). |
| residential | bool | Classified as a residential area on the original map. |
| commercial | bool | Classified as a commercial area on the original map. |
| industrial | bool | Classified as an industrial area on the original map. |
| fill | string | Hex fill color associated with the grade on the original map. |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./holc-redlining.parquet | 40.5 KB | 12206b4d44de... |
| ./holc-redlining.pmtiles | 85.6 KB | 122037c96fbf... |
| ./styles/default.json | 2.3 KB | 12205bf0fbe8... |
| ./thumbnail.png | 491.1 KB | 1220bf8bfd50... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/holc-redlining/holc-redlining.parquet"
urllib.request.urlretrieve(url, "holc-redlining.parquet")
gdf = gpd.read_parquet("holc-redlining.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://data.source.coop/cboettig/mappinginequality/mappinginequality.parquet](https://data.source.coop/cboettig/mappinginequality/mappinginequality.parquet)

## Processing Notes

Extracted with DuckDB from the Mapping Inequality GeoParquet mirrored on Source Cooperative (https://data.source.coop/cboettig/mappinginequality/mappinginequality.parquet), keeping the polygons where city = 'St. Louis' and state = 'MO' and the source's own columns (grade, category, label, land-use flags, original map fill color).

Converted to GeoParquet with gpio and tiled to PMTiles with tippecanoe.


## Attribution

Mapping Inequality, Digital Scholarship Lab, University of Richmond

## License

[CC-BY-NC-SA-4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
