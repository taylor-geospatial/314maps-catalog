# USA Structures (Missouri)

ORNL/FEMA USA Structures: building footprints for Missouri, as GeoParquet.
3,684,221 footprints in 348 row groups — one state-wide file out of the
56-state, 146,381,550-footprint national collection.

**314maps holds no bytes of this data.** This directory is metadata only. The
file lives at `parquetry.geomermaids.com`, and the asset `href` below is an
absolute URL into that host. 314maps describes the `state=MO` partition of a
national collection it does not host; see
[Provenance](#provenance-and-license) for who publishes what.

## What a row is

A row is one building footprint. FEMA's USA Structures attributes are kept as
delivered:

| Column | What it holds |
| --- | --- |
| `OCC_CLS` | Top-level occupancy class: Residential, Commercial, Industrial, Education, Government, Assembly, Agriculture, Utility and Misc, Unclassified |
| `PRIM_OCC`, `SEC_OCC` | Primary use within the occupancy class, and unit-range for multi-family/temporary lodging |
| `HEIGHT` | Structure height in metres, from LiDAR or other sources |
| `SQFEET`, `SQMETERS` | Footprint area |
| `PROP_ADDR`, `PROP_CITY`, `PROP_ST`, `PROP_ZIP`, `PROP_CNTY` | Address, where known |
| `FIPS`, `CENSUSCODE` | County FIPS and census tract GEOID the footprint sits in |
| `POP_MEDIAN`, `POP_CI95_LOWER`, `POP_CI95_UPPER` | ORNL's modelled residential population estimate, median and 95% interval |
| `PROD_DATE`, `IMAGE_NAME`, `IMAGE_DATE`, `SOURCE`, `VAL_METHOD` | Capture and validation provenance |
| `UUID` | Identifier stable across the whole USA Structures dataset |
| `geometry`, `bbox` | MultiPolygon footprint, lon/lat (OGC:CRS84), and its bounding box as the GeoParquet covering |

Missouri's delivery is vintage **2025-09-13** (`Deliverable20250913MO.zip`).
Structures under 450 square feet are not included — that is FEMA's own
minimum mapping size, not a 314maps filter.

## Population estimates are modelled, not counted

`POP_MEDIAN` and its interval are ORNL's estimate of residents per
*residential* building, built from block-group household sizes and
occupancy — not a census count of who actually lives there, and not set on
non-residential footprints (`OCC_CLS` other than `Residential`). The estimate
is present on **99.8%** of Missouri's residential footprints; the small
remainder with no estimate is ORNL's gap, not a 314maps omission.

## Provenance and license

- **Producer: Oak Ridge National Laboratory (ORNL).** ORNL extracts the
  footprints from imagery and LiDAR, classifies occupancy, and models the
  population per building.
- **Licensor: FEMA Geospatial Response Office.** FEMA publishes USA
  Structures, one zip per state, with
  [no access or use constraints](https://gis-fema.hub.arcgis.com/pages/usa-structures-data).
- **Processor and host: Geomermaids.** Geomermaids converts each state's
  geodatabase to GeoParquet and hosts the files and the upstream catalog at
  [geoparquet.geomermaids.com](https://geoparquet.geomermaids.com/).
- **314maps carries this metadata only.** The upstream collection is
  [`structures`](https://parquetry.geomermaids.com/structures/catalog/structures/collection.json),
  linked here as `rel: canonical`.

License: **CC-PDM-1.0**. Works of the United States federal government are
not subject to copyright protection in the United States
([17 U.S.C. 105](https://www.usa.gov/government-copyright)). What Geomermaids
changed is recorded in
[ATTRIBUTION.txt](https://parquetry.geomermaids.com/structures/latest/ATTRIBUTION.txt).

## Not an official product

This is not an official FEMA or ORNL product, and neither agency has reviewed
or endorsed this redistribution. Neither FEMA, ORNL nor Geomermaids is
affiliated with 314maps.

## Querying it

See [AGENTS.md](./AGENTS.md) for worked DuckDB queries over the remote file,
including an occupancy-class summary for the St. Louis region window.
