# AGENTS.md — Occupancy Permits

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/occupancy-permits/collection.json) — canonical source.

Commercial, industrial, and occupancy building permits in the City of St. Louis

76,959 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/occupancy-permits/occupancy-permits.parquet' LIMIT 5;
```

Full schema: `table:columns` in collection.json.

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the city publishes it; its map layer (`occupancy-permits.pmtiles`) is materialized by joining to `parcels`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT t.HANDLE, t.APPTYPE, t.APPDESCRIPTION, TRY_CAST(substr(t.ISSUEDATE, 1, 4) AS INT) AS PERMIT_YEAR, TRY_CAST(t.ESTPROJECTCOST AS DOUBLE) AS ESTPROJECTCOST, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/occupancy-permits/occupancy-permits.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' p
    ON t.HANDLE = p.HANDLE
) TO 'occupancy-permits-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet occupancy-permits-geo.parquet occupancy-permits-geo-optimized.parquet
gpio convert geopackage occupancy-permits-geo.parquet occupancy-permits.gpkg
gpio convert shapefile occupancy-permits-geo.parquet occupancy-permits.shp
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/occupancy-permits/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/housing/occupancy-permits/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=6) on the City of St. Louis open data portal

## Provenance

Mirror of [Occupancy Permits](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=6) from the City of St. Louis; source: https://www.stlouis-mo.gov/data/upload/data-files/occupancy-permits.zip. No explicit license is published — see the source page. Synced 2026-12-09T12:51:55+00:00.
