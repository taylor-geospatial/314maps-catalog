# FEMA Disaster Declarations

FEMA's OpenFEMA Disaster Declarations Summaries (v2): 70,702 rows, 5,299
distinct disaster numbers, declaration dates 1953-05-02 to 2026-12-02 — every
federal disaster (`DR`), emergency (`EM`), and fire-management-assistance
(`FM`) declaration FEMA has made, one row per designated area of a
declaration.

**314maps holds no bytes of this data.** This directory is metadata only. The
files live on Source Cooperative's mirror at
`data.source.coop/portolan-mirrors/us-federal-data`, and the asset `href`s
below are absolute URLs into that host. This collection describes the whole
national table — FEMA does not publish disaster declarations one state at a
time. See [Provenance](#provenance-and-license) for who publishes what.

## What a row is, and why there is no geometry

A row is one designated area of one declaration: a disaster that hit three
counties produces three rows sharing a `disaster_number`. The main table has
**no geometry column** — FEMA identifies areas by FIPS code, not polygon:

| Column | What it holds |
| --- | --- |
| `disaster_number`, `fema_declaration_string` | The declaration's identifiers |
| `declaration_type` | `DR` major disaster, `EM` emergency, or `FM` fire management |
| `state`, `fips_state_code` | The state, by name and two-digit FIPS |
| `fips_county_code`, `designated_area` | The county (or county-equivalent) code and its name; `000` means a statewide declaration, not a specific county |
| `county_geoid` | Derived: `fips_state_code + fips_county_code` where the declaration is county-level, else `NULL` |
| `area_scope` | Derived: `'county'`, `'statewide'`, or `'tribal'` |
| `declaration_date`, `incident_begin_date`, `incident_end_date` | Dates |
| `incident_type` | Primary incident: Flood, Severe Storm, Hurricane, Fire, Biological, etc. |
| `ih_program_declared`, `ia_program_declared`, `pa_program_declared`, `hm_program_declared` | Which FEMA assistance programs were authorized |

**Missouri is FIPS state code `29`.** St. Louis County is designated area
code `189`; the independent city of St. Louis is code `510` (both also
receive statewide declarations, `fips_county_code = '000'`, which this table
does not resolve down to the county level — see
[Gotchas](./AGENTS.md#gotchas)).

The upstream collection also publishes a derived `county-rollup` asset — one
row per county/county-equivalent FIPS code, already joined to TIGER/Line
county geometry, with counts of declarations since 2000, in the last 12
months, and the most frequent incident type. That is the asset to reach for
when a map, not a FIPS filter, is what is needed; it is mirrored here
alongside the main table.

## Provenance and license

- **Producer and licensor: the Federal Emergency Management Agency (FEMA).**
  FEMA publishes the Disaster Declarations Summaries through
  [OpenFEMA](https://www.fema.gov/about/openfema).
- **Processor and host: Portolan Mirrors.** Portolan Mirrors converts FEMA's
  published summary file to cloud-native Parquet and GeoParquet, derives the
  county rollup and the Connecticut/Alaska crosswalk, and hosts the files on
  [Source Cooperative](https://source.coop/portolan-mirrors/us-federal-data).
- **314maps carries this metadata only.** The upstream collection is
  [`fema_disaster_declarations`](https://data.source.coop/portolan-mirrors/us-federal-data/hazards/fema_disaster_declarations/collection.json),
  linked here as `rel: canonical`.

License: **CC-PDM-1.0**. Works of the United States federal government are
not subject to copyright protection in the United States
([17 U.S.C. 105](https://www.usa.gov/government-copyright)); OpenFEMA
citation is requested.

## Not an official product

Neither FEMA nor Portolan Mirrors is affiliated with 314maps, and this is a
mirror, not the authoritative source — use the
[OpenFEMA Disaster Declarations Summaries v2](https://www.fema.gov/openfema-data-page/disaster-declarations-summaries-v2)
page for that.

## Querying it

See [AGENTS.md](./AGENTS.md) for a worked DuckDB query scoped to St. Louis
City and St. Louis County by FIPS code.
