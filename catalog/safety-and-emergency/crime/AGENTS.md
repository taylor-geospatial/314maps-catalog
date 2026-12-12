# AGENTS.md — Crime (NIBRS)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/crime/collection.json) — canonical source.

Downloadable NIBRS crime data published by the St. Louis Metropolitan Police Department.

389,454 rows; geometry: Point (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/crime/crime.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/crime/crime.pmtiles` (layer `crime`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `IncidentNum` — SLMPD incident number — rows are offenses, several can share one incident
- `IncidentDate` — date reported; the merged files span 2005-2026, dense from 2021 on
- `NIBRS` — FBI NIBRS offense code; NIBRSCategory is its name
- `CrimeAgainst` — Person / Property / Society
- `NbhdNum` — neighborhood number (joins neighborhoods.NHD_NUM)
- `District` — SLMPD police district (joins police-districts.DISTNO)
- `keep` — pipeline flag: true when coordinates were valid and inside the (buffered) city boundary

Full schema: `table:columns` in collection.json.

## Quirks

One row per offense, not per incident — count DISTINCT IncidentNum for incident-level figures, or filter on IncidentTopSRS_UCR for the hierarchy-rule top offense. 6,977 rows have NULL geometry (keep = false): table counts exceed map counts. SLMPD posts one CSV per month; a month's file can carry late-reported incidents from years earlier.

<!-- claim-check
SELECT 'crime NULL-geometry count no longer 6,977' AS drifted
FROM (SELECT count(*) FILTER (geometry IS NULL) AS g
      FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/crime/crime.parquet')
WHERE g <> 6977;
-->

## Joins

NbhdNum = neighborhoods.NHD_NUM; District = police-districts.DISTNO; spatial joins to block groups power the ambient-population rates in the demographics group AGENTS.md.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/law-safety-and-justice/crime/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/crime/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=69) on the City of St. Louis open data portal

## Provenance

Mirror of [Crime (NIBRS)](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=69) from the City of St. Louis; source: https://www.slmpd.org/crime_stats.shtml. No explicit license is published — see the source page. Synced 2026-12-09T10:03:06+00:00.
