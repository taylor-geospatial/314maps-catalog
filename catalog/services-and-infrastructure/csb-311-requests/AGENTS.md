# AGENTS.md — CSB Service Requests (311)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/csb-311-requests/collection.json) — canonical source.

The Citizens' Service Bureau (CSB) is the customer service department for the City of St. Louis. This dataset provides access to some of the data collected when services are requested. The X/Y coordinates are in WGS 84 Web Mercator (EPSG:3857). File new service request here: https://www.stlouis-mo.gov/government/departments/public-safety/neighborhood-stabilization-office/citizens-service-bureau/csb-request-submit.cfm

1,518,085 rows; geometry: Point (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/csb-311-requests/csb-311-requests.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/csb-311-requests/csb-311-requests.pmtiles` (layer `csb-311-requests`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `REQUESTID` — request id
- `DATETIMEINIT` — opened (2008-09 through present)
- `GROUP` — category (37 values; trash/debris is the biggest)
- `STATUS` — CLOSED/CANCEL/open-ish states; case varies by era
- `PROBADDRESS` — problem address
- `NEIGHBORHOOD` — neighborhood number (joins neighborhoods.NHD_NUM)
- `WARD` — ward at time of request

Full schema: `table:columns` in collection.json.

## Quirks

1,518,085 rows; 18,244 have no usable coordinates (geometry IS NULL) — they remain in the table, so tabular counts and map counts differ. Coordinates were Web-Mercator SRX/SRY in the source, reprojected to WGS84; ~500 points falling outside the (buffered) city boundary were nulled. Status casing varies (CLOSED vs Closed).

<!-- claim-check
SELECT 'csb-311-requests counts drifted from 1,518,085 rows / 18,244 NULL-geometry' AS drifted
FROM (SELECT count(*) AS n, count(*) FILTER (geometry IS NULL) AS g
      FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/csb-311-requests/csb-311-requests.parquet')
WHERE n <> 1518085 OR g <> 18244;
-->

## Joins

PROBADDRESS matches parcel situs addresses (fuzzy); NEIGHBORHOOD = neighborhoods.NHD_NUM; WARD = wards.DISTRICT.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/government/csb-311-requests/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/government/csb-311-requests/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=5) on the City of St. Louis open data portal

## Provenance

Mirror of [CSB Service Requests (311)](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=5) from the City of St. Louis; source: https://www.stlouis-mo.gov/data/upload/data-files/csb.zip. No explicit license is published — see the source page. Synced 2026-12-09T12:36:18+00:00.
