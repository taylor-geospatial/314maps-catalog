# Area Schools — Public and Private, with Grade Levels (NCES)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/collection.json) — canonical source.

Every NCES-recognized public and private K-12 school in the City of St. Louis and St. Louis County, with its grade span. Public schools are the 2024-25 Public School Characteristics file (NCES EDGE program, built on the Common Core of Data); private schools are the 2023-24 Private School Universe Survey (PSS, Institute of Education Sciences), collected every two years. Each record carries the school's lowest and highest grade (PK through 12), a level derived from that span — elementary, middle, high, prekindergarten, or combined, the last common among parochial K-8 schools — enrollment, and point location. Unlike the city's own schools layer (facility locations only, with no grade data), this collection covers every NCES-recognized school regardless of operator or county, derived rather than mirrored verbatim: see AGENTS.md for the exact classification rule. Explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/education-and-training/area-schools/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![area](https://img.shields.io/badge/area-blue) ![schools](https://img.shields.io/badge/schools-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.700954, 38.419846, -90.1913, 38.839317]

## Temporal Coverage

- **Start**: open
- **End**: ongoing

## Schema

| Column | Type | Description |
|--------|------|-------------|
| name | string | School name, as published by NCES (public SCH_NAME or private PINST). |
| type | string | 'public' or 'private'. |
| level | string | Derived from the grade span (see AGENTS.md), not copied from either source's own label: elementary, middle, high, prekindergarten, or combined (lowest grade PK/K and highest grade 7 or above — common among parochial K-8 schools). |
| grade_low | string | Lowest grade the school serves, normalized to PK, K, or 1-12. NULL for ungraded private schools. |
| grade_high | string | Highest grade the school serves, normalized to PK, K, or 1-12. NULL for ungraded private schools. |
| enrollment | int32 | Total enrollment: public MEMBER (NCES Common Core of Data) or private NUMSTUDS (PSS, K-12 + ungraded). |
| source_id | string | NCESSCH (public, 12-digit numeric string) or PPIN (private, letter-prefixed) — the originating NCES identifier. |
| county_fips | string | County-equivalent FIPS: 29510 St. Louis city (independent city, no county), 29189 St. Louis County. |
| city | bool | True when county_fips is 29510 (St. Louis city), false for St. Louis County (29189). |
| school_level_source | string | The source's own level label, kept for comparison: public SCHOOL_LEVEL verbatim (Elementary/Middle/High/Secondary/Prekindergarten/Other), private LEVEL2 decoded (Elementary/Middle, Secondary/High, Combined/Other). |
| vintage | string | School year this row's data describes: 2024-25 for public rows, 2023-24 for private rows. |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./area-schools.parquet | 40.3 KB | 1220ccb2335d... |
| ./area-schools.pmtiles | 38.6 KB | 1220dae0d3f0... |
| ./styles/default.json | 1.9 KB | 122005ad5f0e... |
| ./styles/style-private.json | 2.0 KB | 1220acb0c31f... |
| ./styles/style-public.json | 1.9 KB | 12209b25583e... |
| ./styles/style-type.json | 1.4 KB | 1220721c33ec... |
| https://hub.arcgis.com/api/download/v1/items/5cd68dad64f641f6b847367493e92657/csv?redirect=true&layers=1 | 42.7 MB | 1220d9538c86... |
| https://nces.ed.gov/surveys/pss/zip/pss2324_pu_csv.zip | 3.8 MB | 1220b9c85d08... |
| ./area-schools.thumb.jpg | 87.4 KB | 1220129d39f9... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/area-schools.parquet"
urllib.request.urlretrieve(url, "area-schools.parquet")
gdf = gpd.read_parquet("area-schools.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://hub.arcgis.com/api/download/v1/items/5cd68dad64f641f6b847367493e92657/csv?redirect=true&layers=1](https://hub.arcgis.com/api/download/v1/items/5cd68dad64f641f6b847367493e92657/csv?redirect=true&layers=1)

## Processing Notes

Two NCES products, different vintages, merged into one union schema — not a city-portal dataset. Public schools: [Public School Characteristics 2024-25](https://data-nces.opendata.arcgis.com/datasets/nces::public-school-characteristics-current) (NCES EDGE program, built on the Common Core of Data), filtered to `CNTY IN ('29189','29510') AND STATUS = '1'` (St. Louis city + county, open schools only) — 379 rows. Private schools: [Private School Universe Survey (PSS) 2023-24](https://ies.ed.gov/use-work/resource-library/resource/other-resource/2023-24-private-school-universe-survey-pss-public-use-data) public-use data (Institute of Education Sciences), filtered to `PSTABB = 'MO' AND PCNTY IN ('189','510')` — 154 rows. Downloaded fresh from https://hub.arcgis.com/api/download/v1/items/5cd68dad64f641f6b847367493e92657/csv?redirect=true&layers=1 and https://nces.ed.gov/surveys/pss/zip/pss2324_pu_csv.zip respectively (the dataset page's plain convenience links 400; the ArcGIS Hub export API is the one that serves bytes).

`level` is derived, not copied from either source's own label: 'combined' whenever the lowest grade is PK/K and the highest is grade 7 or above (catches the many parochial K-8 and PK-12 schools), otherwise the public SCHOOL_LEVEL (Secondary folded into 'high') or the private LEVEL/LEVEL2 fields. `grade_low`/`grade_high` are normalized to PK, K, or 1-12; the private side's LOGR2024/HIGR2024 codes are decoded per [the codebook](https://nces.ed.gov/surveys/pss/pdf/codebook2023_24.pdf) — transitional kindergarten and transitional first grade (3 of 154 rows) map to the nearest adjacent band, PK and K respectively, since this collection's grade vocabulary has no slot for them. `county_fips` is the county-equivalent FIPS (29510 St. Louis city, 29189 St. Louis County); `city` is true for 29510.

Built directly with DuckDB's spatial extension — ST_Point from each source's own lon/lat columns — then converted to spec GeoParquet with gpio (zstd, Hilbert row order, covering bbox) and tiled to PMTiles with tippecanoe, the same path as every other point collection here. Both federal works are public domain under 17 U.S.C. § 105; the license link points at the open-licenses page that statute citation resolves to.


## Attribution

U.S. Department of Education — National Center for Education Statistics (NCES)

## License

[other](https://resources.data.gov/open-licenses/)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
