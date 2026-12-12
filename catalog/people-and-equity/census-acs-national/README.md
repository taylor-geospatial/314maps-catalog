# American Community Survey (National)

American Community Survey 2020–2024 5-year estimates for all **85,184**
census tracts in the United States, Puerto Rico and the island areas (US
Census Bureau) — the tables the Bureau publishes only at tract level and
above: health insurance coverage, disability, nativity, group-quarters
population, and race-iterated income and poverty.

**314maps holds no bytes of this data.** This directory is metadata only.
The file lives on Source Cooperative's mirror at
`data.source.coop/portolan-mirrors/us-census-catalog`, and the asset `href`s
below are absolute URLs into that host. This is the **nationwide**
counterpart to 314maps' own
[`acs-tracts`](https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/acs-tracts/collection.json)
collection, which carries the same subject tables clipped to the 104 census
tracts of the City of St. Louis — use this collection for cross-boundary
queries that reach past the city line.

## What a row is

A row is one census tract, nationwide. The tables, as the Census Bureau
publishes them:

| Column | Source table | What it holds |
| --- | --- | --- |
| `pct_uninsured`, `pct_uninsured_moe` | B27001 | Percent with no health insurance coverage, and its margin of error |
| `pct_with_disability` | B18101 | Percent with a disability |
| `pct_foreign_born` | B05002 | Percent foreign-born |
| `group_quarters_pop` | B26001 | Population in group quarters (correctional facilities, nursing facilities, college dorms...) |
| `median_hh_income_black`, `_white_nh`, `_asian`, `_hispanic` | B19013B/H/D/I | Median household income by householder race/ethnicity |
| `pct_below_poverty_black` | B17020B | Poverty rate, Black or African American alone population |
| `population`, `pop_density`, `aland_sqkm` | B01003 + TIGER | Total population and land area |
| `geometry`, `bbox` | Cartographic boundary file | Tract polygon, lon/lat (EPSG:4326), and its bounding box as the GeoParquet covering |

Every estimate carries a `_moe` column (margin of error at the 90%
confidence level) and the headline statistics add a `_cv` (coefficient of
variation). These are **model-based survey estimates**, not a census count —
treat a small difference between two tracts as noise unless the margins of
error say otherwise.

## Why this collection, not a different ACS table

314maps' city catalog already carries `acs-tracts` (these same subject
tables, clipped to St. Louis) and `acs-block-groups` (finer-grained,
different tables). This stub exists for the question those two cannot
answer alone: how does a St. Louis tract compare to St. Louis County, to
Missouri, or to the national distribution? The upstream mirror publishes the
identical tables nationwide under the id `tracts/tract-wellbeing`; this stub
describes that collection.

## Provenance and license

- **Producer and licensor: the U.S. Census Bureau.** The Bureau produces the
  American Community Survey and the cartographic boundary files this
  collection is built from, and publishes both at
  [data.census.gov](https://data.census.gov/).
- **Processor and host: Portolan Mirrors.** Portolan Mirrors converts the
  published ACS summary file and boundary file to cloud-native GeoParquet
  and PMTiles, and hosts them on
  [Source Cooperative](https://source.coop/portolan-mirrors/us-census-catalog).
- **314maps carries this metadata only.** The upstream collection is
  [`tracts/tract-wellbeing`](https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-wellbeing/collection.json),
  linked here as `rel: canonical`.

License: **CC0-1.0**, as the upstream collection declares it — a U.S.
Government work, public domain
([Census Bureau open data policy](https://www.census.gov/about/policies/open-gov/open-data.html)).

## Not affiliated

Neither the U.S. Census Bureau nor Portolan Mirrors is affiliated with
314maps, and this is a mirror, not the authoritative source — use
[data.census.gov](https://data.census.gov/) for that.

## Querying it

See [AGENTS.md](./AGENTS.md) for a worked DuckDB query of the uninsured share
for St. Louis City and County tracts.
