# AGENTS.md — Metro Transit Routes

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/collection.json) — canonical source.

Metro Transit's bus and MetroLink routes as LineStrings — one per route and direction of travel, drawn from the longest alignment in the feed's `shapes.txt` that the direction's trips actually use. Each line carries the route's own `routes.txt` attributes (short and long name, GTFS `route_type` with the specification's name for it, and the agency's `route_color`/`route_text_color`), the direction's most common headsign, how many distinct shape variants the direction has in the feed, the stop count, the line's length in kilometres, and trip counts for one reference weekday and for the whole feed. 122 route-directions covering 63 route records: 59 MetroBus routes across Missouri and Illinois, plus the MetroLink Blue and Red light-rail lines, which Metro publishes as two route records each — one per schedule period in the feed.

Unlike the city's own datasets in this catalog, this is **not** City of St. Louis data. The producer is the Bi-State Development Agency dba Metro, a bi-state compact agency rather than a city department, and its network reaches from Chesterfield Valley to Shiloh-Scott, Illinois — so this collection deliberately extends far past the city line and nothing in it is clipped to the city boundary. Metro Transit – Saint Louis publishes the feed because it "seeks to promote the development of transit related applications as way to further serve the riders of our public transportation system"; the data is offered under the Terms of Use on its developer-resources page, which grant "non-exclusive, limited and revocable rights to use, reproduce, and redistribute" it and provide it "on an 'as is' and 'as available' basis". These lines are the shape of the published schedule, not a survey of the right-of-way: a GTFS shape is an approximation of the path a vehicle follows, and Metro publishes white (`FFFFFF`) as the route color for every bus route, so its own colors distinguish only the two MetroLink lines.

122 rows; geometry: LineString (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/transit-routes.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/transit-routes.pmtiles` (layer `transit-routes`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `route_id` — GTFS route id — the unique key; `route_short_name` is not unique
- `route_type` — GTFS mode code: 3 = Bus, 2 = Rail (MetroLink)
- `mode` — derived coarse split, bus or rail
- `direction_id` — 0 or 1; the spec gives them no fixed meaning, read `direction_headsign`
- `shape_id` — the alignment published here — the longest of the direction's shapes
- `n_shapes` — shape variants set aside; > 1 means short-turns or deviations are not shown
- `length_km` — length of the published line, measured in EPSG:26915
- `route_color` — Metro publishes FFFFFF for all 59 bus routes; only MetroLink has real colors
- `weekday_trips` — trips on the reference weekday; 0 for the four route records of the other schedule period

Full schema: `table:columns` in collection.json.

## Quirks

Bi-State Development Agency dba Metro's data, not the city's — see the description. It is derived from Metro's static GTFS feed, so every count here describes the **published schedule**, not service actually operated. The feed carries no `feed_info.txt` and therefore no `feed_version`; the snapshot is identified by the archive's ETag and sha2-256 and by the `calendar.txt` window, which is this collection's temporal extent. Nothing is clipped to the city line: Metro is a bi-state agency and the network runs from Chesterfield Valley, Missouri to Shiloh-Scott, Illinois, so joins against city layers need a spatial filter, not an assumption. `weekday_trips` counts one reference service date (stated in README.md's processing notes) with `calendar_dates.txt` holiday exceptions applied; `trips_total` counts every service day in the feed. One row per (route_id, direction_id) — 122 rows over 63 route records. Metro publishes the MetroLink Blue and Red lines as two route records each, one per schedule period in the feed, so each line appears up to four times and four route-directions have `weekday_trips = 0`. Filter `weekday_trips > 0` for the network in service on the reference date. A GTFS shape approximates the path a vehicle follows; it is not a survey of the right-of-way, so it will not line up exactly with the city's `streets` centerlines.

<!-- claim-check
SELECT count(*) AS route_directions,
       count(DISTINCT route_id) AS route_records,
       count(*) FILTER (weekday_trips = 0) AS off_period
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/transit-routes.parquet'
HAVING count(*) <> 122
    OR count(DISTINCT route_id) <> 63
    OR count(*) FILTER (weekday_trips = 0) <> 4;
-->

## Joins

`transit-stops` by route_short_name (not unique — prefer a spatial join, or rebuild the exact membership from the feed's trips.txt/stop_times.txt). Spatially: against `streets` for the corridors a route follows, and against `acs-block-groups.pct_commute_transit` to compare supplied service with reported transit commuting.

## Example

```sql
-- Where the scheduled network is densest: route-kilometres
-- inside each city neighborhood, counting only the route
-- records in service on the reference weekday.
-- Verified 2026-12-12: Central West End 48.4 km, Downtown
-- West 47.1, Baden 28.3, Midtown 22.7.
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT n.NHD_NAME,
       round(sum(ST_Length(ST_Transform(
         ST_Intersection(r.geometry, n.geometry),
         'EPSG:4326', 'EPSG:26915', always_xy := true)) / 1000),
         1) AS route_km
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/transit-routes.parquet' r
JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet' n
  ON ST_Intersects(r.geometry, n.geometry)
WHERE r.weekday_trips > 0
GROUP BY 1 ORDER BY 2 DESC LIMIT 10;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/transportation-infrastructure-and-utilities/transit-routes/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/) — rendered README and file listing
- [Metro Transit developer resources](https://www.metrostlouis.org/developer-resources/) — where the feed is published, and its Terms of Use
- [GTFS Schedule reference](https://gtfs.org/documentation/schedule/reference/) — the specification every source field here comes from

## Provenance

Derived by this mirror from the static GTFS feed published by Bi-State Development Agency dba Metro (Metro Transit) — **not** City of St. Louis data. Source: https://www.metrostlouis.org/Transit/google_transit.zip. License: other — Metro grants "non-exclusive, limited and revocable rights to use, reproduce, and redistribute" the data under the Terms of Use at https://www.metrostlouis.org/developer-resources/, and provides it "on an 'as is' and 'as available' basis". Feed snapshot: ETag `f1ba882a11881dfa06c886d2ce19e1c5`, sha2-256 `59d9bb14916a3e95f0a20ce8c2a3ae513ad5dc830f36ddd48da1aaaf421e0ad9`, tables last written 2026-12-10, `calendar.txt` service window 2026-12-10 to 2027-03-14, reference weekday 2026-12-23. Synced 2026-12-12T12:42:06+00:00.
