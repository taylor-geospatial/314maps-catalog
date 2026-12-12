# AGENTS.md — Parcels

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/collection.json) — canonical source.

Current and historic parcel data

134,298 rows; geometry: mixed — MultiPolygon, Polygon (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/parcels.pmtiles` (layer `parcels`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `HANDLE` — assessor parcel handle — the city-wide parcel join key
- `ParcelId` — 10-digit parcel id (same as AsrParcelId elsewhere)
- `OWNERNAME` — current owner
- `AsdTotal` — total assessed value (dollars)
- `VacantLot` — Access-style boolean: -1 vacant, 0 not
- `FirstYearBuilt` — 0 means unknown (28k parcels)
- `NBRHD` — neighborhood number (joins neighborhoods.NHD_NUM)
- `WARD` — current ward number
- `Zoning` — zoning code on the parcel record

Full schema: `table:columns` in collection.json.

## Quirks

134,362 parcels. Owner addresses and legal descriptions are as-recorded by the assessor; casing is inconsistent. Many numeric codes (OwnerCode, AsrClassCode, SpecParcelType) have no published decode.

## Joins

property-sales.AsrParcelId = parcels.ParcelId; tax-abated-parcels and lra-property share HANDLE; neighborhoods via NBRHD = NHD_NUM; wards via WARD.

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/urban-development-and-planning/parcels/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/parcels/) — rendered README and file listing
- [Source dataset](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=82) on the City of St. Louis open data portal

## Provenance

Mirror of [Parcels](https://www.stlouis-mo.gov/data/datasets/dataset.cfm?id=82) from the City of St. Louis; source: https://maps8.stlouis-mo.gov/arcgis/rest/services/PDA/PARCELS_PUBLIC/MapServer. No explicit license is published — see the source page. Synced 2026-12-09T09:57:53+00:00.
