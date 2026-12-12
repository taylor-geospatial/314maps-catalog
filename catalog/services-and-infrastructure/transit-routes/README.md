# Metro Transit Routes

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/collection.json) — canonical source.

Metro Transit's bus and MetroLink routes as LineStrings — one per route and direction of travel, drawn from the longest alignment in the feed's `shapes.txt` that the direction's trips actually use. Each line carries the route's own `routes.txt` attributes (short and long name, GTFS `route_type` with the specification's name for it, and the agency's `route_color`/`route_text_color`), the direction's most common headsign, how many distinct shape variants the direction has in the feed, the stop count, the line's length in kilometres, and trip counts for one reference weekday and for the whole feed. 122 route-directions covering 63 route records: 59 MetroBus routes across Missouri and Illinois, plus the MetroLink Blue and Red light-rail lines, which Metro publishes as two route records each — one per schedule period in the feed.
Unlike the city's own datasets in this catalog, this is **not** City of St. Louis data. The producer is the Bi-State Development Agency dba Metro, a bi-state compact agency rather than a city department, and its network reaches from Chesterfield Valley to Shiloh-Scott, Illinois — so this collection deliberately extends far past the city line and nothing in it is clipped to the city boundary. Metro Transit – Saint Louis publishes the feed because it "seeks to promote the development of transit related applications as way to further serve the riders of our public transportation system"; the data is offered under the Terms of Use on its developer-resources page, which grant "non-exclusive, limited and revocable rights to use, reproduce, and redistribute" it and provide it "on an 'as is' and 'as available' basis". These lines are the shape of the published schedule, not a survey of the right-of-way: a GTFS shape is an approximation of the path a vehicle follows, and Metro publishes white (`FFFFFF`) as the route color for every bus route, so its own colors distinguish only the two MetroLink lines. Explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/transportation-infrastructure-and-utilities/transit-routes/collection.json).

![transit](https://img.shields.io/badge/transit-blue) ![gtfs](https://img.shields.io/badge/gtfs-blue) ![metro-transit](https://img.shields.io/badge/metro--transit-blue) ![bi-state](https://img.shields.io/badge/bi--state-blue) ![bus-routes](https://img.shields.io/badge/bus--routes-blue) ![metrolink](https://img.shields.io/badge/metrolink-blue) ![public-transportation](https://img.shields.io/badge/public--transportation-blue) ![st-louis](https://img.shields.io/badge/st--louis-blue) ![open-data](https://img.shields.io/badge/open--data-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.66385, 38.4682, -89.813842, 38.82576]

## Temporal Coverage

- **Start**: 2026-12-10T00:00:00Z
- **End**: 2027-03-14T23:59:59Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| route_id | string | GTFS `route_id`: the feed's own identifier for the route record. Metro publishes the MetroLink Blue and Red lines as two route records each, one per schedule period, so `route_id` and not `route_short_name` is the unique key. |
| agency_id | string | GTFS `agency_id` from `agency.txt` — 70006, Metro St. Louis, for every route in this feed. |
| route_short_name | string | GTFS `route_short_name`: the number or code riders use (`70`, `12X`, `MLB`). Not unique — Metro's Missouri and Illinois route sets both number from 1. |
| route_long_name | string | GTFS `route_long_name`: the route's full name, usually the main street or corridor it follows (`Grand`, `Natural Bridge`, `MetroLink Blue Line`). |
| route_type | int32 | GTFS `route_type`, the specification's transit-mode code. This feed uses 3 (Bus) and 2 (Rail, for MetroLink). |
| route_type_name | string | Derived: the GTFS specification's own name for `route_type` — `Bus` or `Rail` here. |
| mode | string | Derived: `rail` for GTFS `route_type` 0, 1, 2 or 12, `bus` otherwise. The coarse split the default styles colour by. |
| route_color | string | GTFS `route_color`: the agency's colour for the route as a six-digit hex string without `#`. Metro publishes `FFFFFF` for every bus route, so this only distinguishes the two MetroLink lines (`333399` blue, `CC0033` red). |
| route_text_color | string | GTFS `route_text_color`: the colour Metro uses for text drawn against `route_color`. |
| route_color_hex | string | Derived: `route_color` prefixed with `#`, so a MapLibre style can read it straight as a paint value. |
| direction_id | int32 | GTFS `direction_id` from `trips.txt`: 0 and 1 are the feed's two directions of travel. The specification gives them no fixed meaning — read `direction_headsign`. |
| direction_headsign | string | Derived: the most common `trip_headsign` among this route and direction's trips, i.e. what the destination sign usually reads. |
| shape_id | string | GTFS `shape_id` of the alignment published here — the longest of the shapes this route and direction's trips use (see the processing notes). |
| n_shapes | int32 | Derived: how many distinct `shape_id`s this route and direction's trips use in the feed. Above 1 means there are short-turn or deviation variants this single line does not show. |
| n_points | int32 | Derived: vertices in the published shape, from `shapes.txt`. |
| length_km | double | Derived: the published line's length in kilometres, measured after transforming to UTM zone 15N (EPSG:26915). |
| n_stops | int32 | Derived: distinct stops called at by this route and direction's trips, over the whole feed. |
| weekday_trips | int32 | Derived: trips scheduled for this route and direction on the reference weekday stated in the collection's processing notes. Zero where the route record belongs to a schedule period that does not cover that date — which is how the two MetroLink route records per line tell themselves apart. |
| trips_total | int32 | Derived: trips scheduled for this route and direction on any service day in the feed — weekday, Saturday and Sunday patterns added together. |
| geometry | binary | Feature geometry (WGS84, WKB encoding). |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box of the geometry (the GeoParquet covering column). |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./transit-routes.parquet | 389.1 KB | 1220d6aeda79... |
| ./transit-routes.pmtiles | 747.0 KB | 122052d723fb... |
| ./styles/default.json | 2.4 KB | 12205f237156... |
| ./styles/style-agency-colors.json | 1.1 KB | 12202f7043cc... |
| ./styles/style-frequency.json | 1.4 KB | 12208c776f87... |
| https://www.metrostlouis.org/Transit/google_transit.zip | 3.5 MB | 122059d9bb14... |

## Quick Start

```python
import geopandas as gpd
import urllib.request

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/transportation-infrastructure-and-utilities/transit-routes/transit-routes.parquet"
urllib.request.urlretrieve(url, "transit-routes.parquet")
gdf = gpd.read_parquet("transit-routes.parquet")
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

One LineString per (`route_id`, `direction_id`) pair. A GTFS feed has no route geometry: `shapes.txt` holds ordered points per `shape_id`, and `trips.txt` is what ties a shape to a route and direction. A direction commonly has several shapes (short-turns, deviations, construction reroutes), so one is picked as representative: the **longest** of the shapes the direction's trips use, measured after transforming to UTM zone 15N (EPSG:26915), with ties broken by trip count and then by `shape_id` so the choice is reproducible. The longest rather than the most-used shape, so the published line covers the whole route instead of a short-turn variant; `n_shapes` records how many variants were set aside. Nothing is dissolved or merged, and the route's `routes.txt` attributes are carried through as published.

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
