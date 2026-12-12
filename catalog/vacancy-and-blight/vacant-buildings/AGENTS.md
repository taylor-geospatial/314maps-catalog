# AGENTS.md — Vacant Buildings

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/collection.json) — canonical source.

Contains a list of all vacant buildings as maintained by the Building Division inspectors, includes list of violations and invoices

9,162 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/vacant-buildings.parquet' LIMIT 5;
```

## Key fields

- `ParcelHandle` — parcel handle — joins to parcels.HANDLE; the source API's dictionary key, promoted to a column here
- `mo` — undocumented by the source; inferred (0-366 observed) to be months on the vacant-building list
- `vmin` — undocumented; inferred (0-37 observed) to be minor violations
- `vmaj` — undocumented; inferred (0-54 observed) to be major violations
- `csb` — undocumented; inferred (0-4 observed) to be a CSB complaint count, not a yes/no flag
- `unpd` — undocumented; inferred ($0-$9,450 observed, 2,415 of 9,162 nonzero) to be unpaid registration fees/fines

Full schema: `table:columns` in collection.json.

## Quirks

The only working distribution for this dataset (GetAllVacantBuildings) timed out on every attempt; this collection mirrors GetVacantBuildingOverview instead, a JSON object keyed by parcel handle rather than an array of rows — each key was promoted to a ParcelHandle column. Unlike the inspection feeds above, this is NOT a rolling date window: it is the Building Division's current per-parcel registry, 9,162 parcels as of this sync, with no historical versioning. 9,113 of 9,162 rows' ParcelHandle join to parcels.HANDLE.

## Joins

ParcelHandle = parcels.HANDLE (parcel handle).

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the city publishes it; its map layer (`vacant-buildings.pmtiles`) is materialized by joining to `parcels`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT t.ParcelHandle AS HANDLE, t.mo, t.vmin, t.vmaj, t.csb, t.unpd, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/vacant-buildings.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' p
    ON t.ParcelHandle = p.HANDLE
) TO 'vacant-buildings-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet vacant-buildings-geo.parquet vacant-buildings-geo-optimized.parquet
gpio convert geopackage vacant-buildings-geo.parquet vacant-buildings.gpkg
gpio convert shapefile vacant-buildings-geo.parquet vacant-buildings.shp
```

## Example

```sql
-- Unpaid fees and major violations by neighborhood
-- (parcels deduped first — see building-inspections'
-- AGENTS.md for why).
-- Verified 2026-12-12: Jeff Vanderlou leads at $594,150
-- unpaid across 355 vacant parcels; O'Fallon, Greater
-- Ville, Wells Goodfellow, and Penrose follow — all
-- North St. Louis.
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH p AS (
  SELECT HANDLE, any_value(NBRHD) AS NBRHD
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet'
  GROUP BY HANDLE)
SELECT n.NHD_NAME, count(*) AS n_vacant,
       sum(t.unpd) AS total_unpaid, sum(t.vmaj) AS total_major_violations
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/vacant-buildings.parquet' t
JOIN p ON t.ParcelHandle = p.HANDLE
JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet' n
  ON p.NBRHD = n.NHD_NUM
GROUP BY 1 ORDER BY 3 DESC LIMIT 8;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/urban-development-and-planning/vacant-buildings/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/vacant-buildings/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=108) on the City of St. Louis open data portal

## Provenance

Mirror of [Vacant Buildings](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=108) from the City of St. Louis; source: https://www.stlcitypermits.com/API/VacantBuilding/GetVacantBuildingOverview. No explicit license is published — see the source page. Synced 2026-12-12T13:47:30+00:00.
