# Median Household Income — Census Tracts (National)

American Community Survey 2020–2024 5-year estimates of **median household
income** and its surrounding income/poverty context for all **85,184** census
tracts in the United States, Puerto Rico and the island areas (US Census
Bureau).

**314maps holds no bytes of this data.** This directory is metadata only.
The file lives on Source Cooperative's mirror at
`data.source.coop/portolan-mirrors/us-census-catalog`, and the asset `href`s
below are absolute URLs into that host.

## What a row is

A row is one census tract, nationwide. The headline column is overall median
household income; the rest of the row is the surrounding income/poverty
context the Census Bureau publishes alongside it:

| Column | Source table | What it holds |
| --- | --- | --- |
| `median_hh_income`, `_moe`, `_cv` | B19013 | Median household income in the past 12 months, 2024 inflation-adjusted dollars, for **every** household — not disaggregated by race |
| `per_capita_income`, `_moe` | B19301 | Per capita income |
| `pct_below_poverty`, `pct_below_2x_poverty` | C17002 | Share below the poverty line, and below twice it |
| `pct_snap` | B22010 | Share of households receiving SNAP |
| `pct_unemployed` | B23025 | Unemployment rate, share of the civilian labor force |
| `pct_income_under_25k` … `pct_income_200k_plus` | B19001 | Household income distribution, collapsed to 7 shares |
| `median_earnings`, `_moe`, `_cv` | B20002 | Median earnings for workers with earnings |
| `gini_index`, `_moe` | B19083 | Gini index of income inequality |
| `pct_below_poverty_under_18`, `pct_below_poverty_65_plus` | B17001 | Poverty rate by age |
| `population`, `pop_density`, `aland_sqkm` | B01003 + TIGER | Total population and land area |
| `geometry`, `bbox` | Cartographic boundary file | Tract polygon, lon/lat (EPSG:4326), and its bounding box as the GeoParquet covering |

Every estimate carries a `_moe` column (margin of error at the 90% confidence
level) where the Census Bureau publishes one, and the headline statistics add
a `_cv` (coefficient of variation). These are **model-based survey
estimates**, not a census count — treat a small difference between two
tracts as noise unless the margins of error say otherwise.

## Why this collection, not a different ACS table

314maps already carries two other income-adjacent collections, and this one
fills the gap between them:

- **`census-acs-national`** carries median household income too, but only
  its four race-iterated breakouts (B19013B/D/H/I: Black, Asian, White
  non-Hispanic, Hispanic householders) — each NULL on a large share of tracts
  wherever too few sample households of that race live there (61–71% NULL,
  depending on the race). It has no overall median household income column
  at all.
- **`acs-tracts`** carries overlapping income and poverty measures, clipped
  to the 104 census tracts of the City of St. Louis.
- **This collection** is the one place in 314maps with the **overall**
  median household income — every household, not split by race — at tract
  level, for the whole country. This is the figure a county-address briefing
  wants when it reports "median household income" for a tract: join on
  `GEOID` and read `median_hh_income` directly, with no NULL-by-race gaps to
  explain.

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
  [`tracts/tract-income`](https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-income/collection.json),
  linked here as `rel: canonical`.

License: **CC0-1.0**, as the upstream collection declares it — a U.S.
Government work, public domain
([Census Bureau open data policy](https://www.census.gov/about/policies/open-gov/open-data.html)).

## Not affiliated

Neither the U.S. Census Bureau nor Portolan Mirrors is affiliated with
314maps, and this is a mirror, not the authoritative source — use
[data.census.gov](https://data.census.gov/) for that.

## Querying it

See [AGENTS.md](./AGENTS.md) for a worked DuckDB query of median household
income for St. Louis City and County tracts.
