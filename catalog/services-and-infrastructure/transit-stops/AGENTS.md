# AGENTS.md — Metro Transit Stops

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/collection.json) — canonical source.

Every stop in Metro Transit's static General Transit Feed Specification (GTFS) feed, as a point, with the service that calls there counted from the feed's own schedule tables. Each stop carries its `stop_id` and `stop_code` (the number posted on the flag, and the one Metro's trip planner asks for), the stop name and description as the agency writes them, the GTFS `wheelchair_boarding` flag, the number of routes serving it, the route short names in a readable list, how many of those routes are bus and how many rail, and two trip counts — `weekday_trips` on one reference service date and `trips_total` across every service day in the feed. 5,215 stops, from Chesterfield Valley in west St. Louis County to Shiloh-Scott in Illinois, with the Downtown, Central West End, North Hanley and Fairview Heights transit centers as the busiest.

Unlike the city's own datasets in this catalog, this is **not** City of St. Louis data. The producer is the Bi-State Development Agency dba Metro, a bi-state compact agency rather than a city department, and its service area covers St. Louis city, St. Louis County and the Illinois Metro East — so this collection deliberately extends far past the city line and nothing in it is clipped to the city boundary. Metro Transit – Saint Louis publishes the feed because it "seeks to promote the development of transit related applications as way to further serve the riders of our public transportation system"; the data is offered under the Terms of Use on its developer-resources page, which grant "non-exclusive, limited and revocable rights to use, reproduce, and redistribute" it and provide it "on an 'as is' and 'as available' basis". The GTFS feed is a schedule, not a survey of the street: a stop is here because Metro schedules trips to it, and `weekday_trips` describes the published timetable rather than service actually operated.

5,215 rows; geometry: Point (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/transit-stops.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/transit-stops.pmtiles` (layer `transit-stops`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `stop_id` — GTFS stop id — the key stop_times.txt references; `stop_code` (what riders see) is identical here
- `stop_name` — `STREET @ CROSS STREET` plus NB/SB/EB/WB, or a transit centre / MetroLink station name
- `wheelchair_boarding` — 1 = boardable by a rider in a wheelchair, 2 = not possible, NULL = unknown (one stop)
- `n_routes` — distinct routes calling here; 4,672 of 5,215 stops have exactly one
- `routes_served` — their route_short_names, numeric first
- `modes` — bus or rail — never both, see quirks
- `weekday_trips` — trips on the reference weekday (max 361, North Hanley Transit Center)
- `trips_total` — trips on every service day in the feed

Full schema: `table:columns` in collection.json.

## Quirks

Bi-State Development Agency dba Metro's data, not the city's — see the description. It is derived from Metro's static GTFS feed, so every count here describes the **published schedule**, not service actually operated. The feed carries no `feed_info.txt` and therefore no `feed_version`; the snapshot is identified by the archive's ETag and sha2-256 and by the `calendar.txt` window, which is this collection's temporal extent. Nothing is clipped to the city line: Metro is a bi-state agency and the network runs from Chesterfield Valley, Missouri to Shiloh-Scott, Illinois, so joins against city layers need a spatial filter, not an assumption. `weekday_trips` counts one reference service date (stated in README.md's processing notes) with `calendar_dates.txt` holiday exceptions applied; `trips_total` counts every service day in the feed. `modes` is only ever `bus` or `rail`: Metro gives MetroLink platforms their own stop ids and publishes no `parent_station`, so a station and the bus stops outside it are separate rows — counting rail and bus stops as distinct places is correct here, but treating them as distinct *locations* is not.

<!-- claim-check
SELECT count(*) AS stops,
       count(*) FILTER (n_routes = 1) AS single_route
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/transit-stops.parquet'
HAVING count(*) <> 5215
    OR count(*) FILTER (n_routes = 1) <> 4672;
-->

## Joins

Spatial, always — there is no shared key with the city's layers. Transform to EPSG:26915 before any distance work: ST_Transform(geometry, 'EPSG:4326', 'EPSG:26915', always_xy := true), then ST_DWithin in metres. `transit-routes` joins by route_short_name, but that name is not unique (Metro numbers its Missouri and Illinois route sets from 1 independently).

## Example

```sql
-- Transit access to the land bank: how many LRA vacant lots
-- sit within 400 m of a Metro stop, and of a frequent one.
-- Aggregate per lot, not per lot/stop pair: most lots have
-- several stops in range, so a bare join counts pairs.
-- Verified 2026-12-12: 7,993 vacant lots, 7,626 within 400 m,
-- 2,846 within 400 m of a stop with 50+ weekday trips.
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH s AS (
  SELECT ST_Transform(geometry, 'EPSG:4326', 'EPSG:26915',
                      always_xy := true) AS g, weekday_trips
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/transit-stops.parquet'),
lra AS (
  SELECT row_number() OVER () AS lot_id,
         ST_Transform(ST_Centroid(geometry), 'EPSG:4326',
                      'EPSG:26915', always_xy := true) AS g
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/lra-property/lra-property.parquet'
  WHERE Usage ILIKE 'vacant lot'),
near AS (
  SELECT l.lot_id, max(s.weekday_trips) AS best_weekday_trips
  FROM lra l JOIN s ON ST_DWithin(l.g, s.g, 400)
  GROUP BY 1)
SELECT (SELECT count(*) FROM lra)          AS vacant_lots,
       count(*)                            AS within_400m,
       count(*) FILTER (best_weekday_trips >= 50)
                                           AS near_frequent
FROM near;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/transportation-infrastructure-and-utilities/transit-stops/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/) — rendered README and file listing
- [Metro Transit developer resources](https://www.metrostlouis.org/developer-resources/) — where the feed is published, and its Terms of Use
- [GTFS Schedule reference](https://gtfs.org/documentation/schedule/reference/) — the specification every source field here comes from

## Provenance

Derived by this mirror from the static GTFS feed published by Bi-State Development Agency dba Metro (Metro Transit) — **not** City of St. Louis data. Source: https://www.metrostlouis.org/Transit/google_transit.zip. License: other — Metro grants "non-exclusive, limited and revocable rights to use, reproduce, and redistribute" the data under the Terms of Use at https://www.metrostlouis.org/developer-resources/, and provides it "on an 'as is' and 'as available' basis". Feed snapshot: ETag `f1ba882a11881dfa06c886d2ce19e1c5`, sha2-256 `59d9bb14916a3e95f0a20ce8c2a3ae513ad5dc830f36ddd48da1aaaf421e0ad9`, tables last written 2026-12-10, `calendar.txt` service window 2026-12-10 to 2027-03-14, reference weekday 2026-12-23. Synced 2026-12-12T12:42:06+00:00.
