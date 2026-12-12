# Metro Transit Stops

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/collection.json) — canonical source.

Every stop in Metro Transit's static General Transit Feed Specification (GTFS) feed, as a point, with the service that calls there counted from the feed's own schedule tables. Each stop carries its `stop_id` and `stop_code` (the number posted on the flag, and the one Metro's trip planner asks for), the stop name and description as the agency writes them, the GTFS `wheelchair_boarding` flag, the number of routes serving it, the route short names in a readable list, how many of those routes are bus and how many rail, and two trip counts — `weekday_trips` on one reference service date and `trips_total` across every service day in the feed. 5,215 stops, from Chesterfield Valley in west St. Louis County to Shiloh-Scott in Illinois, with the Downtown, Central West End, North Hanley and Fairview Heights transit centers as the busiest.
Unlike the city's own datasets in this catalog, this is **not** City of St. Louis data. The producer is the Bi-State Development Agency dba Metro, a bi-state compact agency rather than a city department, and its service area covers St. Louis city, St. Louis County and the Illinois Metro East — so this collection deliberately extends far past the city line and nothing in it is clipped to the city boundary. Metro Transit – Saint Louis publishes the feed because it "seeks to promote the development of transit related applications as way to further serve the riders of our public transportation system"; the data is offered under the Terms of Use on its developer-resources page, which grant "non-exclusive, limited and revocable rights to use, reproduce, and redistribute" it and provide it "on an 'as is' and 'as available' basis". The GTFS feed is a schedule, not a survey of the street: a stop is here because Metro schedules trips to it, and `weekday_trips` describes the published timetable rather than service actually operated. Explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/transportation-infrastructure-and-utilities/transit-stops/collection.json).

![transit](https://img.shields.io/badge/transit-blue) ![gtfs](https://img.shields.io/badge/gtfs-blue) ![metro-transit](https://img.shields.io/badge/metro--transit-blue) ![bi-state](https://img.shields.io/badge/bi--state-blue) ![bus-stops](https://img.shields.io/badge/bus--stops-blue) ![metrolink](https://img.shields.io/badge/metrolink-blue) ![public-transportation](https://img.shields.io/badge/public--transportation-blue) ![st-louis](https://img.shields.io/badge/st--louis-blue) ![open-data](https://img.shields.io/badge/open--data-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.662094, 38.469747, -89.812139, 38.825646]

## Temporal Coverage

- **Start**: 2026-12-10T00:00:00Z
- **End**: 2027-03-14T23:59:59Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| stop_id | string | GTFS `stop_id`: the feed's own identifier for the stop, and the key `stop_times.txt` references. |
| stop_code | string | GTFS `stop_code`: the short code displayed to riders on the stop flag and accepted by Metro's trip planner. Metro sets it equal to `stop_id` for all 5,215 stops. |
| stop_name | string | GTFS `stop_name`, as the agency writes it — usually `STREET @ CROSS STREET` with a direction abbreviation (NB/SB/EB/WB), or a transit centre or MetroLink station name. |
| stop_desc | string | GTFS `stop_desc`: Metro's longer description of where the stop sits, e.g. `NEAR SIDE THEKLA @ EMERSON SB`. |
| wheelchair_boarding | int32 | GTFS `wheelchair_boarding`: 1 = some vehicles at this stop can be boarded by a rider in a wheelchair, 2 = wheelchair boarding is not possible, null = no accessibility information. Metro flags 2,174 stops as 1 and 3,040 as 2. |
| n_routes | int32 | Derived: distinct `route_id`s with a scheduled trip calling at this stop, over the whole feed. |
| n_bus_routes | int32 | Derived: how many of `n_routes` are bus routes (GTFS `route_type` 3). |
| n_rail_routes | int32 | Derived: how many of `n_routes` are rail routes (GTFS `route_type` 0, 1, 2 or 12 — MetroLink is 2). |
| routes_served | string | Derived: the distinct `route_short_name` values serving this stop, numeric names first. Metro reuses some short names across its Missouri and Illinois route sets, so `n_routes` can exceed the number of names listed here. |
| modes | string | Derived from `n_bus_routes`/`n_rail_routes`: `bus`, `rail`, `bus+rail` or `none`. Only `bus` and `rail` occur in this feed — Metro gives MetroLink platforms their own stop ids rather than grouping them with the bus stops outside, and publishes no `parent_station` to tie the two together. |
| weekday_trips | int32 | Derived: scheduled trips calling at this stop on the reference weekday stated in the collection's processing notes. A schedule count, not observed service. |
| trips_total | int32 | Derived: scheduled trips calling at this stop on any service day in the feed — weekday, Saturday and Sunday patterns added together, across both schedule periods the feed carries. |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./transit-stops.parquet | 393.5 KB | 12202b64679d... |
| ./transit-stops.pmtiles | 3.0 MB | 1220f790d20c... |
| ./styles/default.json | 2.7 KB | 122061a19a14... |
| ./styles/style-interchanges.json | 1.5 KB | 122002181355... |
| ./styles/style-modes.json | 1.6 KB | 1220b9ea9c3a... |
| https://www.metrostlouis.org/Transit/google_transit.zip | 3.5 MB | 122059d9bb14... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-stops/transit-stops.parquet"
urllib.request.urlretrieve(url, "transit-stops.parquet")
gdf = gpd.read_parquet("transit-stops.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.metrostlouis.org/Transit/google_transit.zip](https://www.metrostlouis.org/Transit/google_transit.zip)

## Processing Notes

Derived from Metro Transit's static [General Transit Feed Specification](https://gtfs.org/documentation/schedule/reference/) archive, downloaded from the agency's [developer-resources page](https://www.metrostlouis.org/developer-resources/) at https://www.metrostlouis.org/Transit/google_transit.zip (that URL redirects to gtfs.metrostlouis.org, which serves the same bytes). GTFS is the one source format in this catalog that is not already geospatial — a zip of CSVs with latitude and longitude in two of its eight files — so the geometry here is built rather than converted.

The feed carries no `feed_info.txt`, so it publishes no `feed_version`. This snapshot is identified instead by the archive's ETag `f1ba882a11881dfa06c886d2ce19e1c5` and sha2-256 `59d9bb14916a3e95f0a20ce8c2a3ae513ad5dc830f36ddd48da1aaaf421e0ad9` (3,703,527 bytes), whose tables were last written 2026-12-10. Its `calendar.txt` service window runs 2026-12-10 to 2027-03-14. `Last-Modified` on this host is not usable as a version: it reports the time of the request, so it changes on every fetch while the bytes do not.

Every row of `stops.txt` with usable coordinates becomes one Point from its `stop_lon`/`stop_lat`. The service columns are counted by joining `stop_times.txt` to `trips.txt` to `routes.txt`: `n_routes`, `n_bus_routes`, `n_rail_routes` and `routes_served` describe the distinct routes calling at the stop, and `modes` summarises the bus/rail mix. No stop was dropped and no attribute altered; the feed's own `stop_id`, `stop_code`, `stop_name`, `stop_desc` and `wheelchair_boarding` are carried through as published.

`weekday_trips` counts trips scheduled on one reference service date, 2026-12-23 — the first Wednesday at least seven days after the feed's earliest `calendar.txt` start date that no `calendar_dates.txt` exception touches. The seven-day offset is deliberate: this feed habitually carries the outgoing schedule's last week beside the incoming one, and a reference day inside the first week would count the schedule that is about to end. Service on that date is resolved the way the specification says — the `calendar.txt` weekly pattern and date range, then `calendar_dates.txt` exceptions applied (type 2 removes a service, type 1 adds one), which is what keeps Christmas and New Year's Day out of the count. `trips_total` counts trips on every service day in the feed instead, so a route record belonging to the other schedule period is still visible there.

Converted to GeoParquet with gpio — zstd compression, Hilbert row order, and a covering bbox column with row-group statistics — and tiled to PMTiles with tippecanoe. Coordinates are checked against a St. Louis *metro* bounding box after derivation rather than the city's: Metro is a bi-state agency and its network crosses into Illinois, so nothing here is clipped to the city line.

The agency's own feed archive is published as a `source` asset on this collection, linked directly to metrostlouis.org — this mirror never becomes the only way to reach the original.


## Attribution

Bi-State Development Agency dba Metro (Metro Transit)

## License

[other](https://www.metrostlouis.org/developer-resources/)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
