# AGENTS.md — Overture Land

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/overture-land/collection.json) — canonical source.

Land features from the Overture base theme: representations of physical land surfaces, sourced from OpenStreetMap — global land derived from the inverse of OSM coastlines, plus translations of OSM `natural` tags (forests, grass, sand, wetlands, peaks, and more), classified by `subtype` and `class`. Overture documents this data well: the [base theme guide](https://docs.overturemaps.org/guides/base/) covers what the theme models, how Overture builds it, and how to query it, and the schema reference gives every field of its feature type — [`land`](https://docs.overturemaps.org/schema/reference/base/land/).

Unlike everything else in this catalog, this is **not** City of St. Louis data: it comes from the [Overture Maps Foundation](https://overturemaps.org/), a collaborative project building open, interoperable map data for the world. This collection is a St. Louis extract of that global dataset — everything inside the city's bounding box, which also takes in the Illinois shore of the Mississippi (East St. Louis, Cahokia Heights) — included here to demonstrate how a city's open-data catalog can blend in other St. Louis-relevant open data alongside the city's own. The GeoParquet was extracted from Overture release 2026-11-18.0, and the map tiles reference Overture's own global PMTiles for that same release — the tiles behind [explore.overturemaps.org](https://explore.overturemaps.org/).

69,028 rows; geometry: mixed — LineString, MultiPolygon, Point, Polygon (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/overture-land/overture-land.parquet' LIMIT 5;
```

PMTiles for maps: Overture's own global theme tiles at `https://overturemaps-extras-us-west-2.s3.us-west-2.amazonaws.com/tiles/2026-11-18.0/base.pmtiles` (layers `land`), styled by `styles/*.json` — `styles/default.json` is the default. Not clipped to St. Louis: only the Parquet is the extract. The tiles are the same release, 2026-11-18.0.

## Key fields

- `subtype` — tree, forest, shrub, grass, sand, rock, wetland
- `class` — finer class

Full schema: `table:columns` in collection.json.

## Quirks

Overture Maps Foundation data, not the city's — see the description. `id` is a GERS id (stable across Overture releases); `sources` records the upstream dataset per feature; struct/list columns (names, sources) are nested Parquet — DuckDB reads them natively. Geometries crossing the bbox edge are clipped to it. 61k of the 64k features are individual tree points from OSM.

## Joins

Compare tree points with city-trees and forest-park-trees (Forestry's inventories).

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/overture-land/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/environment/overture-land/) — rendered README and file listing
- [Overture base theme guide](https://docs.overturemaps.org/guides/base/) — what the theme models, how Overture builds it, how to query it
- [Overture schema reference: land](https://docs.overturemaps.org/schema/reference/base/land/) — every field of the `land` feature type

## Provenance

St. Louis-bbox extract of the [Overture Maps Foundation](https://overturemaps.org/) base theme, release 2026-11-18.0 (`s3://overturemaps-us-west-2/release/2026-11-18.0/theme=base/`) — **not** City of St. Louis data. License: ODbL-1.0 (see [Overture attribution](https://docs.overturemaps.org/attribution/)). Synced 2026-12-12T14:47:51+00:00.
