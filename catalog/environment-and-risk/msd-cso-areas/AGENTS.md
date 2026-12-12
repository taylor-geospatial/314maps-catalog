# AGENTS.md — MSD Combined Sewer Overflow Areas

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/msd-cso-areas/collection.json) — canonical source.

There are five areas in Missouri that have an operational combined sewer system. The data represents the approximate extent of the infrastructure, as provided and updated by the designated authority.

1 rows; geometry: Polygon (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/msd-cso-areas/msd-cso-areas.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/msd-cso-areas/msd-cso-areas.pmtiles` (layer `msd-cso-areas`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `CA_NAME` — always 'Metropolitan St. Louis Sewer District' in this collection — the service's other four jurisdictions were filtered out before publishing
- `SHAPE_Area` — polygon area in square meters, as the service computes it (EPSG:26915)

Full schema: `table:columns` in collection.json.

## Quirks

Missouri DNR's statewide service, not a city dataset (see the description) — one polygon kept from its five. 99.3% of St. Louis city's area (170.3 of 171.6 km²) falls inside this MSD combined-sewer extent, which is itself larger than the city (226.4 km²) — it reaches into inner St. Louis County, and nothing here is clipped to the city line.

## Joins

Spatial only — no shared key with city layers. ST_Intersects/ST_Within against parcels or neighborhoods flags which fall inside the combined-sewer area.

## Example

```sql
-- Share of the city's own area inside the MSD combined-sewer
-- extent, computed in EPSG:26915 (meters).
-- Verified 2026-12-12: 99.3% (170.3 of 171.6 km2); the CSO
-- area itself is 226.4 km2, larger than the city.
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH city AS (
  SELECT ST_Transform(geometry, 'OGC:CRS84', 'EPSG:26915', always_xy := true) g
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/city-boundary/city-boundary.parquet'),
cso AS (
  SELECT ST_Transform(geometry, 'OGC:CRS84', 'EPSG:26915', always_xy := true) g
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/msd-cso-areas/msd-cso-areas.parquet')
SELECT round(ST_Area((SELECT g FROM city)) / 1e6, 1) AS city_km2,
       round(ST_Area((SELECT g FROM cso)) / 1e6, 1) AS cso_km2,
       round(100.0 * ST_Area(ST_Intersection((SELECT g FROM city), (SELECT g FROM cso)))
             / ST_Area((SELECT g FROM city)), 1) AS pct_city_in_cso;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/msd-cso-areas/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/environment/msd-cso-areas/) — rendered README and file listing
- [Source ArcGIS service](https://gis.dnr.mo.gov/host/rest/services/waste/CSO_Areas/MapServer) — Missouri DNR's statewide CSO_Areas layer; this layer has no portal dataset page

## Provenance

Mirror of one feature from [MSD Combined Sewer Overflow Areas](https://gis.dnr.mo.gov/host/rest/services/waste/CSO_Areas/MapServer), published by Missouri Department of Natural Resources — **not** City of St. Louis data. Source: https://gis.dnr.mo.gov/host/rest/services/waste/CSO_Areas/MapServer. No explicit license is published — see the source service. Synced 2026-12-12T13:47:30+00:00.
