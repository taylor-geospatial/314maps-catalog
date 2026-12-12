# AGENTS.md — City Trees (Planting Sites)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/collection.json) — canonical source.

All mapped planting sites within the city for tree plantings managed by the Forestry Division. Street tree planting sites are re-used, while park tree sites tend not to be. This data contains vacant sites, as well.

135,241 rows; geometry: Point (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/city-trees.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/city-trees.pmtiles` (layer `city-trees`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `COMMON` — common name; the literal value 'Vacant' marks an empty planting site (31,994 of them)
- `DBH` — trunk diameter (inches) at breast height
- `CONDITION` — Excellent..Dead, Stump; N/A mostly = vacant sites
- `LOCATION_TYPE` — Easement (street trees), Park, Median

Full schema: `table:columns` in collection.json.

## Quirks

135,241 records = trees AND empty planting sites; filter COMMON <> 'Vacant' for actual trees.

<!-- claim-check
SELECT 'vacant planting sites no longer 31,994' AS drifted
FROM (SELECT count(*) FILTER (COMMON = 'Vacant') AS v
      FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/city-trees.parquet')
WHERE v <> 31994;
-->

## Joins

Address fields (STREET_NUM, STREET) join loosely to parcel situs addresses.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/city-trees/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/environment/city-trees/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=121) on the City of St. Louis open data portal

## Provenance

Mirror of [City Trees (Planting Sites)](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=121) from the City of St. Louis; source: https://maps9.stlouis-mo.gov/arcgis/rest/services/FORESTRY/FORESTRY_TREES/MapServer. No explicit license is published — see the source page. Synced 2026-12-09T09:57:53+00:00.
