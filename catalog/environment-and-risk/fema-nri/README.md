# FEMA National Risk Index (Counties)

FEMA's National Risk Index, version 1.20 (December 2025), at county level:
3,232 rows keyed by `STCOFIPS`, one per US county or county equivalent —
including the independent city of St. Louis (`29510`) alongside St. Louis
County (`29189`), which the Census Bureau and FEMA both treat as separate
county-equivalent geographies.

**314maps holds no bytes of this data.** This directory is metadata only. The
file lives at `parquetry.geomermaids.com`, and the asset `href`s below are
absolute URLs into that host. Unlike the FEMA NFHL stub, this collection
describes the **whole national table**, not a state partition — the NRI is
published as one file per geography level, not one file per state. See
[Provenance](#provenance-and-license) for who publishes what.

## What a row is

A row is one county's hazard profile. FEMA publishes 466 columns per level;
the headline ones:

| Column | What it holds |
| --- | --- |
| `STCOFIPS`, `STATEFIPS`, `COUNTYFIPS` | The county's combined, state, and county FIPS codes — the join key |
| `COUNTY`, `COUNTYTYPE`, `STATE`, `STATEABBRV` | Name and type |
| `POPULATION`, `BUILDVALUE`, `AGRIVALUE`, `AREA` | Exposure: 2020 population, building value, agriculture value, area |
| `RISK_SCORE`, `RISK_RATNG`, `RISK_VALUE` | Composite National Risk Index: percentile, rating class, dollar value |
| `EAL_SCORE`, `EAL_RATNG`, `EAL_VALT` | Expected Annual Loss: percentile, rating, total dollars a year |
| `SOVI_SCORE`, `SOVI_RATNG` | Social Vulnerability percentile and rating |
| `RESL_SCORE`, `RESL_RATNG` | Community Resilience percentile and rating |
| `<HAZARD>_RISKS`, `<HAZARD>_RISKR` | Per-hazard risk score and rating, repeated for each of the 18 hazards (e.g. `RFLD_` river flooding, `TRND_` tornado, `WFIR_` wildfire) |
| `geometry`, `bbox` | County polygon, lon/lat, reprojected from FEMA's Web Mercator; bounding box as the GeoParquet covering |

The full 466-column schema, with FEMA's own description for every column, is
mirrored verbatim into `collection.json`'s `table:columns` — see
[Keeping the metadata honest](./AGENTS.md#keeping-the-metadata-honest) for
why it is copied rather than trimmed. The upstream `hazards` and `dictionary`
assets (mirrored here too) are the quick references: `hazards.parquet` maps
each hazard's column prefix to its period of record, and
`NRIDataDictionary.csv` is FEMA's own field dictionary as shipped.

**Scores are national percentiles among counties**, 0–100 — compare a county
against other counties, never against a tract (the NRI's sibling
`tracts` collection scores tracts separately and the two are not
comparable). A rating classifies that percentile into five bands, Very Low to
Very High, or "No Rating, Insufficient Data" where FEMA has none. The NRI is
a **screening tool**, not a property-level assessment.

## Provenance and license

- **Producer and licensor: the Federal Emergency Management Agency (FEMA).**
  FEMA produces the National Risk Index and publishes it through
  [OpenFEMA](https://www.fema.gov/about/openfema/data-sets/national-risk-index-data).
- **Processor and host: Geomermaids.** Geomermaids converts FEMA's
  geodatabase to GeoParquet, builds the PMTiles, and hosts the files and the
  upstream catalog at
  [geoparquet.geomermaids.com](https://geoparquet.geomermaids.com/).
- **314maps carries this metadata only.** The upstream collection is
  [`counties`](https://parquetry.geomermaids.com/nri/catalog/counties/collection.json),
  linked here as `rel: canonical`.

License: **CC-PDM-1.0**. Works of the United States federal government are
not subject to copyright protection in the United States
([17 U.S.C. 105](https://www.usa.gov/government-copyright)). FEMA's own
technical documentation is linked as `rel: related` in `collection.json`.

## Not a property-level assessment

The NRI "is intended to help state, local, tribal, and territorial
governments ... understand their natural hazard risks," per FEMA — it
compares communities to each other, not individual properties, and is not a
substitute for a site-specific hazard assessment or a flood zone
determination. Neither FEMA nor Geomermaids is affiliated with 314maps.

## Querying it

See [AGENTS.md](./AGENTS.md) for a worked DuckDB query scoped to St. Louis
City and St. Louis County.
