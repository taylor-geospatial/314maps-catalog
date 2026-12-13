# AGENTS.md — City Public Schools

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/collection.json) — canonical source.

City of St. Louis public school information including school name, school address, grades, and ages.

133 rows; geometry: Point (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/schools.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/schools.pmtiles` (layer `schools`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `USER_School_Name` — school name
- `USER_School_System` — Public / Charter / Parochial / Independent, plus 'Public - *' program variants

Full schema: `table:columns` in collection.json.

## Quirks

The portal description mentions grades and ages, but neither the mirrored extract nor the upstream ArcGIS layer carries a grade/level column; school level cannot be derived from this data.

## Joins

Spatial to neighborhoods and wards. Higher ed is not in this layer: the us-federal-data registry catalog's education/ipeds_institutions collection carries the city's colleges and universities — filter county_geoid = '29510' (data.source.coop/portolan-mirrors/us-federal-data).

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/education-and-training/schools/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/schools/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=125) on the City of St. Louis open data portal

## Provenance

Mirror of [City Public Schools](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=125) from the City of St. Louis; source: https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/Schools/FeatureServer. No explicit license is published — see the source page. Synced 2026-08-05T16:51:48+00:00.
