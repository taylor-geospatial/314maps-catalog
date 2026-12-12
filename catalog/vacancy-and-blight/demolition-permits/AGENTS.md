# AGENTS.md — Demolition Permits

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/collection.json) — canonical source.

Demolition permits

24 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/demolition-permits.parquet' LIMIT 5;
```

Full schema: `table:columns` in collection.json.

## Quirks

Unlike the other permit families (electrical/mechanical/plumbing/
occupancy), the portal publishes no zip/CSV for this dataset — its only
machine-readable distribution is the live feed behind
`stlcitypermits.com`, which this collection mirrors directly. Every query
parameter tried against it (`?all`, `?days=3650`, `?StartDate=...`) was
ignored; it always answers with the same small set of currently
pending/recently resolved applications (24 rows as of this sync, spanning
`CurrentResultDate` 2026-11-16 to 2026-12-09). **This is a live snapshot,
not a historical archive** — there is no endpoint for this dataset's full
demolition-permit history. `CurrentResult` is one of Draft, Pending
Application, Pending Approval, Issued, Canceled.

23 of the 24 rows' `ProjectHandle` join to `parcels.HANDLE` (one does not
— verify before assuming full coverage). `ProjectX`/`ProjectY` are MO
State Plane East (ESRI:102696, feet) and are **not** reprojected in this
file; use the `ProjectHandle` join below to map this data rather than
those columns.

## Joins

`ProjectHandle` = `parcels.HANDLE` (parcel handle) — see the reproduce
section below. `ProjectNeighborhood` is the feed's own neighborhood name
and is close to, but not guaranteed to exactly match, `neighborhoods.NHD_NAME`.

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the
city publishes it; its map layer (`demolition-permits.pmtiles`) is
materialized by joining to `parcels`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT t.ProjectHandle AS HANDLE, t.PermitID, t.ContractorCompanyName, t.ProjectAddress, t.ProjectNeighborhood, t.OwnerName, t.CurrentResult, t.CurrentResultDate, TRY_CAST(substr(t.CurrentResultDate::VARCHAR, 1, 4) AS INT) AS PERMIT_YEAR, t.DemolitionPermitTotalFee, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/demolition-permits.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' p
    ON t.ProjectHandle = p.HANDLE
) TO 'demolition-permits-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet demolition-permits-geo.parquet demolition-permits-geo-optimized.parquet
gpio convert geopackage demolition-permits-geo.parquet demolition-permits.gpkg
gpio convert shapefile demolition-permits-geo.parquet demolition-permits.shp
```

## Example: proximity to the May 2025 tornado damage path

`law-safety-and-justice/tornado-damage-2025` carries the NWS-mapped EF3
damage path for the May 16, 2025 tornado (`stormdate`, `width` in yards).
Buffering that path and measuring distance from each joined permit's
parcel centroid — run against the published files, verified 2026-12-12:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH path AS (
  SELECT ST_Transform(geometry, 'OGC:CRS84', 'EPSG:26915', always_xy := true) g
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-damage-2025/tornado-damage-2025.parquet'
  WHERE source_layer = 'Nws Dat Damage Paths'
),
demo AS (
  SELECT t.ProjectAddress, t.ProjectNeighborhood,
    ST_Transform(ST_Centroid(p.geometry), 'OGC:CRS84', 'EPSG:26915', always_xy := true) c
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/demolition-permits.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' p
    ON t.ProjectHandle = p.HANDLE
)
SELECT demo.ProjectAddress, demo.ProjectNeighborhood,
  round(ST_Distance(demo.c, path.g)) AS meters_from_tornado_path
FROM demo, path
ORDER BY meters_from_tornado_path
LIMIT 5;
```

Result (2026-12-12 sync): of the 23 parcel-joined rows, 4 sit within 2 km
of the mapped path — closest is 622 N Skinker (West End), 1,129 m away.
This feed is a live snapshot (see Quirks), so read this as "where current
demolition activity sits relative to the tornado corridor today," not as
a count of tornado-caused demolitions.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/demolition-permits/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/housing/demolition-permits/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=24) on the City of St. Louis open data portal

## Provenance

Mirror of [Demolition Permits](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=24) from the City of St. Louis; source: https://www.stlcitypermits.com/API/Demolition/GetDemolitionPermits (live feed — see Quirks). No explicit license is published — see the source page. Synced 2026-12-12T12:41:33+00:00.
