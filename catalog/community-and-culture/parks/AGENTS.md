# AGENTS.md — City Parks

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/leisure-and-culture/parks/collection.json) — canonical source.

A database containing information on city parks, park amenities, and amenity attributes

117 rows; geometry: mixed — MultiPolygon, Polygon (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/leisure-and-culture/parks/parks.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/leisure-and-culture/parks/parks.pmtiles` (layer `parks`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `TEXT_` — park name
- `ACRES` — official acreage
- `NEW_CLASS` — park classification

Full schema: `table:columns` in collection.json.

## Quirks

**Known issue, checked 2026-12-12: upstream is dead.** The ArcGIS layer this was extracted from (PARKS/Reservable_Park_Amenities, layer "Parks") no longer exists — that FeatureServer now serves only a point layer of reservable amenities, not park boundaries. A sweep of every maps8/maps9 ArcGIS folder found no renamed replacement. The portal's static download (parks.zip) is reachable but dated 2013-05-30, older and smaller (116 rows) than the extract already published here. With no working upstream, this collection stays frozen at its last successful sync below; see `tools/sources.py` (the `parks` entry's `status`) for the fetch-side handling.

## Joins

Spatial: ST_Within against neighborhoods or wards; city-trees LOCATION_TYPE = 'Park' points fall inside these polygons.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/leisure-and-culture/parks/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/leisure-and-culture/parks/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=46) on the City of St. Louis open data portal

## Provenance

Mirror of [City Parks](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=46) from the City of St. Louis; source: https://maps9.stlouis-mo.gov/arcgis/rest/services/PARKS/Reservable_Park_Amenities/FeatureServer. No explicit license is published — see the source page. Synced 2026-08-05T01:04:57+00:00.
