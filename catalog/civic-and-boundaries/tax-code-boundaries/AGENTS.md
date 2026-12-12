# AGENTS.md — Tax Code Boundaries

> Mirrored from the [St. Louis County catalog](https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/tax-code-boundaries/collection.json) — canonical source.

## What this is

126 property tax code areas.

## Keys, columns and quirks

`VEP_ID` identifies the tax code, but the county publishes no lookup table, so the number cannot be resolved to a named taxing arrangement from this catalog alone.

See the municipal boundaries notes before joining on `MUNICODE`: it is `000` for unincorporated and will fan out.

## Access

- GeoParquet: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/tax-code-boundaries/tax-code-boundaries.parquet`
- Vector tiles: `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/tax-code-boundaries/tax-code-boundaries.pmtiles`
- Upstream record: https://gis.stlouiscountymo.gov/datasets/e29e81a922e6419abdcfa2c3300f03f3_3

Geometry is WGS84 (EPSG:4326). The county's native CRS is ESRI:102696 (NAD83 / Missouri East, US survey feet); see the collection README for what the reprojection cost.

## Recipes

Each of these was run against this collection's own file before it was written here.

**Tax code areas per municipality, without the 000 fan-out**

```sql
SELECT MUNICIP, count(*) AS tax_areas
FROM read_parquet('https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/county-services/tax-code-boundaries/tax-code-boundaries.parquet')
WHERE MUNICODE <> '000' GROUP BY 1 ORDER BY tax_areas DESC LIMIT 10;
```

## Gotchas in this environment

`ST_Transform` and `ST_Area_Spheroid` return Infinity or NaN in DuckDB spatial 1.4.1 on macOS arm64, so no recipe here reprojects or computes geodesic area. Where an area is needed, use the publisher's own area column, which was computed in the native CRS.
