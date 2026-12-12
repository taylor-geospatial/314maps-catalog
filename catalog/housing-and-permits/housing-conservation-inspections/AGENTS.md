# AGENTS.md — Housing Conservation Inspections

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/collection.json) — canonical source.

List of housing conservation inspections performed by Building Division inspectors

1,413 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/housing-conservation-inspections.parquet' LIMIT 5;
```

## Key fields

- `ProjectHandle` — parcel handle — joins to parcels.HANDLE
- `InspectionType` — always 'Housing Conservation' in this feed
- `CurrentResult` — status, e.g. Certificate Issued, Certificate Denial Letter - Major Violations, No Entry

Full schema: `table:columns` in collection.json.

## Quirks

Same API family and live-snapshot caveat as building-inspections: GetHousingConservationInspections ignores every query parameter and returns a rolling ~30-day window (observed 2026-11-11 to 2026-12-12), not a historical archive. This is genuinely row-level data — more than parcels.HouseConsDist, which only says whether a parcel sits in a housing conservation district, not whether or when it was inspected. 1,407 of 1,413 rows' ProjectHandle join to parcels.HANDLE.

## Joins

ProjectHandle = parcels.HANDLE (parcel handle).

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the city publishes it; its map layer (`housing-conservation-inspections.pmtiles`) is materialized by joining to `parcels`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT t.ProjectHandle AS HANDLE, t.InspectionID, t.InspectionType, t.ProjectAddress, t.ProjectNeighborhood, t.OwnerName, t.CurrentResult, t.CurrentResultDate, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/housing-conservation-inspections.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' p
    ON t.ProjectHandle = p.HANDLE
) TO 'housing-conservation-inspections-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet housing-conservation-inspections-geo.parquet housing-conservation-inspections-geo-optimized.parquet
gpio convert geopackage housing-conservation-inspections-geo.parquet housing-conservation-inspections.gpkg
gpio convert shapefile housing-conservation-inspections-geo.parquet housing-conservation-inspections.shp
```

## Example

```sql
-- Inspection volume and certificate-denial rate by
-- neighborhood (parcels deduped first — see
-- building-inspections' AGENTS.md for why).
-- Verified 2026-12-12: Central West End leads at 152
-- inspections; Dutchtown and Tower Grove South carry the
-- highest denial counts (13, 12).
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH p AS (
  SELECT HANDLE, any_value(NBRHD) AS NBRHD
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet'
  GROUP BY HANDLE)
SELECT n.NHD_NAME, count(*) AS n_inspections,
       count(*) FILTER (t.CurrentResult LIKE 'Certificate Denial%') AS n_denials
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/housing-conservation-inspections.parquet' t
JOIN p ON t.ProjectHandle = p.HANDLE
JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet' n
  ON p.NBRHD = n.NHD_NUM
GROUP BY 1 ORDER BY 2 DESC LIMIT 8;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/housing-conservation-inspections/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/housing/housing-conservation-inspections/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=113) on the City of St. Louis open data portal

## Provenance

Mirror of [Housing Conservation Inspections](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=113) from the City of St. Louis; source: https://www.stlcitypermits.com/API/HCES/GetHousingConservationInspections. No explicit license is published — see the source page. Synced 2026-12-12T13:47:30+00:00.
