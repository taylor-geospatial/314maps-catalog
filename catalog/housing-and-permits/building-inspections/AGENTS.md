# AGENTS.md — Building Inspections - Existing Structures

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/collection.json) — canonical source.

Includes building inspections that have had complaints lodged against them. Includes results from violation letters to structural condemnations

1,277 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/building-inspections.parquet' LIMIT 5;
```

## Key fields

- `ProjectHandle` — parcel handle — joins to parcels.HANDLE
- `InspectionType` — 'ES - Complaint' dominates (1,127 of 1,277); 'ES - 5-16-25 Tornado' (74) flags the post-tornado inspection sweep
- `CurrentResult` — status in the city's permit-tracking system, e.g. Violation Letter, Structural Condemnation, Notice to Secure, Abated
- `ProjectX` — ESRI:102696 (MO State Plane East, feet) — not reprojected; join ProjectHandle to map this data
- `ProjectY` — ESRI:102696 (MO State Plane East, feet) — not reprojected; join ProjectHandle to map this data

Full schema: `table:columns` in collection.json.

## Quirks

Unlike demolition-permits/building-permits, this dataset has a working row-level API (GetExistingStructureInspections), but every query parameter tried was ignored: it is a rolling ~30-day snapshot of complaint-based inspections (observed 2026-11-11 to 2026-12-11), not a historical archive — same caveat as demolition-permits. 1,277 of 1,277 rows' ProjectHandle join to parcels.HANDLE.

## Joins

ProjectHandle = parcels.HANDLE (parcel handle).

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the city publishes it; its map layer (`building-inspections.pmtiles`) is materialized by joining to `parcels`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT t.ProjectHandle AS HANDLE, t.InspectionID, t.InspectionType, t.ProjectAddress, t.ProjectNeighborhood, t.OwnerName, t.CurrentResult, t.CurrentResultDate, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/building-inspections.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' p
    ON t.ProjectHandle = p.HANDLE
) TO 'building-inspections-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet building-inspections-geo.parquet building-inspections-geo-optimized.parquet
gpio convert geopackage building-inspections-geo.parquet building-inspections.gpkg
gpio convert shapefile building-inspections-geo.parquet building-inspections.shp
```

## Example

```sql
-- The May 16, 2025 EF-3 tornado's inspection sweep, by
-- neighborhood (dedupe parcels first: a HANDLE can repeat
-- across condo/sub-account rows, which would otherwise fan
-- out the join).
-- Verified 2026-12-12: Academy 34, Greater Ville 10,
-- Fountain Park 9, O'Fallon 6 — the tornado's own path.
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH p AS (
  SELECT HANDLE, any_value(NBRHD) AS NBRHD
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet'
  GROUP BY HANDLE)
SELECT n.NHD_NAME, count(*) AS n_tornado_inspections
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/building-inspections.parquet' t
JOIN p ON t.ProjectHandle = p.HANDLE
JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet' n
  ON p.NBRHD = n.NHD_NUM
WHERE t.InspectionType = 'ES - 5-16-25 Tornado'
GROUP BY 1 ORDER BY 2 DESC LIMIT 8;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/building-inspections/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/housing/building-inspections/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=11) on the City of St. Louis open data portal

## Provenance

Mirror of [Building Inspections - Existing Structures](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=11) from the City of St. Louis; source: https://www.stlcitypermits.com/API/HCES/GetExistingStructureInspections. No explicit license is published — see the source page. Synced 2026-12-12T13:47:30+00:00.
