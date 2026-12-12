# CDC PLACES (National)

CDC's PLACES: Local Data for Better Health, 2025 release, census tract
level: **83,522** rows, one per tract, with 40 model-based chronic-disease,
prevention, risk-behavior, disability, health-status and social-needs
measures.

**314maps holds no bytes of this data.** This directory is metadata only.
The file lives on Source Cooperative's mirror at
`data.source.coop/portolan-mirrors/us-federal-data`, and the asset `href`s
below are absolute URLs into that host. This is the **nationwide**
counterpart to 314maps' own
[`cdc-places`](https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/cdc-places/collection.json)
collection, which carries the same PLACES measures clipped to the City of
St. Louis — use this collection for cross-boundary queries that reach past
the city line.

## What a row is, and what has no geometry

A row is one census tract's set of 40 measures, each as a crude prevalence
percent with its 95% confidence interval, e.g.:

| Column | What it holds |
| --- | --- |
| `geoid`, `county_geoid` | 11-digit tract FIPS; 5-digit county FIPS it sits in |
| `diabetes_crudeprev` | Crude prevalence of diagnosed diabetes among adults |
| `mhlth_crudeprev` | Crude prevalence of frequent mental distress |
| `access2_crudeprev` | Crude prevalence of lack of health insurance, adults 18–64 — the uninsured share |
| `foodinsecu_crudeprev` | Crude prevalence of food insecurity in the past 12 months |
| `<measure>_crude95ci` | Confidence interval of the matching `<measure>_crudeprev`, as `'(low, high)'` text |

**The main table has no geometry column.** Join `geoid` to TIGER/Line tract
boundaries to map it, or read the upstream collection's `points` asset
(mirrored here too), which carries the four headline measures with a
representative point geometry already attached.

A `NULL` is "no model estimate," never a zero: 35 of the 40 measures have no
estimate in one or more whole states — the 7 Health-Related Social Needs
measures in 11 states (CO, FL, KY, OR, PA, SD, TN, TX, VT, WA, WY), and a
further 28 measures in Kentucky and Pennsylvania. None of those 11 states is
Missouri, so St. Louis tracts are unaffected by that particular gap.

## Why this collection, not the city's own `cdc-places`

314maps' city catalog already carries `cdc-places`, these same 40 PLACES
measures clipped to St. Louis. This stub exists for the question that
collection cannot answer alone: how does a St. Louis tract's chronic-disease
or social-needs measure compare to St. Louis County, or to the national
distribution? Both collections carry the same measure definitions, from the
same 2025 PLACES release.

## Provenance and license

- **Producer and licensor: the U.S. Centers for Disease Control and
  Prevention.** CDC produces PLACES in partnership with the Robert Wood
  Johnson Foundation and the CDC Foundation, and publishes it at
  [data.cdc.gov](https://data.cdc.gov/d/yjkw-uj5s).
- **Processor and host: Portolan Mirrors.** Portolan Mirrors converts the
  published Socrata export to cloud-native Parquet, derives the point
  geometry asset, and hosts the files on
  [Source Cooperative](https://source.coop/portolan-mirrors/us-federal-data).
- **314maps carries this metadata only.** The upstream collection is
  [`health/places_tract`](https://data.source.coop/portolan-mirrors/us-federal-data/health/places_tract/collection.json),
  linked here as `rel: canonical`.

License: **CC-PDM-1.0**. Works of the United States federal government are
not subject to copyright protection in the United States
([17 U.S.C. 105](https://www.usa.gov/government-copyright)).

## Not affiliated

Neither the CDC nor Portolan Mirrors is affiliated with 314maps, and this is
a mirror, not the authoritative source — use
[CDC PLACES](https://www.cdc.gov/places/index.html) for that.

## Querying it

See [AGENTS.md](./AGENTS.md) for a worked DuckDB query of diabetes and
uninsured-share prevalence for St. Louis City and County tracts.
