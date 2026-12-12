# AGENTS.md — Building Permits

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-permits/collection.json) — canonical source.

Data on commercial, industrial, and residential building permits in the City of St. Louis

91 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-permits/building-permits.parquet' LIMIT 5;
```

Full schema: `table:columns` in collection.json.

## Quirks

Building Permits (portal id 1) is the one dataset on the whole portal
with **no machine-readable distribution at all** — verified by fetching
the dataset page directly: its 5 listed distributions are each format
"Website" (interactive dashboards), there is no zip/CSV, and
`stlcitypermits.com` has no `GetBuildingPermits`-style endpoint (every
guess tried 404s, unlike electrical/mechanical/plumbing/demolition, which
all have a live feed there).

This collection is therefore the richest thing the portal actually
publishes for this dataset: the "Building Permits By Neighborhood"
dashboard's own data table, scraped verbatim (same technique as the
`crime` collection's SLMPD index scrape) — one row per neighborhood with
the city's own pre-aggregated total permit count, total value, and
average days-to-issue for **2021-2026**, the dashboard's default range.
It is not row-level permit data; none exists anywhere for this dataset.
`Outside of City`, `Unknown`, and `Unknown City` are the dashboard's own
catch-all rows (all zero in the current pull) and do not join to a
neighborhood.

A handful of the dashboard's neighborhood names differ from
`neighborhoods.NHD_NAME` in spelling only (verified against the published
collection): "Bellefontaine/Calvary Cemeteries" vs "...Cemetery",
"Northampton" vs "North Hampton", "The Greater Ville" vs "Greater Ville",
plus hyphen/space/case differences ("Clayton Tamm" vs "Clayton-Tamm",
"JeffVanderLou" vs "Jeff Vanderlou", "Forest Park Southeast" vs "...South
East") that a normalize-then-compare join resolves on its own. 88 of 91
rows join; the 3 catch-all rows above do not, by design.

## Joins

`Neighborhood` (normalized) = `neighborhoods.NHD_NAME` (normalized) — see
the reproduce section below for the exact alias/normalize expression.

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the
city's dashboard table publishes it; its map layer
(`building-permits.pmtiles`) is materialized by joining to
`neighborhoods`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT p.NHD_NAME, t.TotalNumber, t.TotalValue, t.AvgDaysToIssue, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-permits/building-permits.parquet' t
  JOIN (
    SELECT NHD_NAME, any_value(geometry) AS geometry
    FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet'
    GROUP BY NHD_NAME
  ) p
    ON lower(regexp_replace(
         CASE t.Neighborhood
           WHEN 'Bellefontaine/Calvary Cemeteries' THEN 'Bellefontaine/Calvary Cemetery'
           WHEN 'Northampton' THEN 'North Hampton'
           WHEN 'The Greater Ville' THEN 'Greater Ville'
           ELSE t.Neighborhood END, '[^a-zA-Z0-9]', '', 'g')) =
       lower(regexp_replace(p.NHD_NAME, '[^a-zA-Z0-9]', '', 'g'))
) TO 'building-permits-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet building-permits-geo.parquet building-permits-geo-optimized.parquet
gpio convert geopackage building-permits-geo.parquet building-permits.gpkg
gpio convert shapefile building-permits-geo.parquet building-permits.shp
```

## Example: the tornado-corridor's share of 2021-2026 building permits

`law-safety-and-justice/tornado-damage-2025` carries the NWS-mapped EF3
damage path for the May 16, 2025 tornado. Buffering that path 2 km and
summing this collection's own totals by whether a neighborhood falls
inside it — run against the published files, verified 2026-12-12:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH path AS (
  SELECT ST_Transform(geometry, 'OGC:CRS84', 'EPSG:26915', always_xy := true) g
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-damage-2025/tornado-damage-2025.parquet'
  WHERE source_layer = 'Nws Dat Damage Paths'
),
buf AS (SELECT ST_Buffer(g, 2000) g FROM path),
nb AS (
  SELECT NHD_NAME,
    ST_Intersects(ST_Transform(geometry, 'OGC:CRS84', 'EPSG:26915', always_xy := true),
                  (SELECT g FROM buf)) AS near_tornado
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet'
),
bp AS (
  SELECT CASE t.Neighborhood
           WHEN 'Bellefontaine/Calvary Cemeteries' THEN 'Bellefontaine/Calvary Cemetery'
           WHEN 'Northampton' THEN 'North Hampton'
           WHEN 'The Greater Ville' THEN 'Greater Ville'
           ELSE t.Neighborhood END AS nbhd_norm,
    t.TotalNumber, t.TotalValue
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/building-permits/building-permits.parquet' t
)
SELECT nb.near_tornado, count(*) AS n_neighborhoods,
  sum(bp.TotalNumber) AS n_permits, sum(bp.TotalValue) AS total_value
FROM bp
LEFT JOIN nb
  ON lower(regexp_replace(bp.nbhd_norm, '[^a-zA-Z0-9]', '', 'g')) =
     lower(regexp_replace(nb.NHD_NAME, '[^a-zA-Z0-9]', '', 'g'))
GROUP BY 1
ORDER BY 1;
```

Result (2026-12-12 sync): the 36 neighborhoods within 2 km of the mapped
tornado path hold 31% of the city's 2021-2026 building permits by count
(8,978 of 28,773) but 46% of total permit value ($2.89B of $6.25B) —
fewer permits, bigger dollars, consistent with major rebuild/reconstruction
rather than routine maintenance.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/building-permits/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/housing/building-permits/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=1) on the City of St. Louis open data portal

## Provenance

Mirror of [Building Permits](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=1) from the City of St. Louis; source: https://www.stlouis-mo.gov/data/dashboards/building-permits/neighborhoods.cfm (HTML dashboard table — see Quirks). No explicit license is published — see the source page. Synced 2026-12-12T12:41:33+00:00.
