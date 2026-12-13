# Tornado Assistance Registrations (FEMA DR-4877)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/collection.json) — canonical source.

FEMA Individual and Households Program (IHP) registrations for Major Disaster Declaration DR-4877 ("Severe Storms, Straight-line Winds, Tornadoes, and Flooding"), declared for the May 16, 2025 incident that included the St. Louis tornado. One row per valid registration for St. Louis city and St. Louis County, with the FEMA-determined damage assessment (destroyed, habitability repairs required, real/personal property loss value), assistance amounts (Housing Assistance, Other Needs Assistance, total IHP), insurance status, and a Census block-group-level geocode. Not a city dataset — see AGENTS.md for the block-group join and its quirks. Explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/law-safety-and-justice/tornado-assistance/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![tornado](https://img.shields.io/badge/tornado-blue) ![assistance](https://img.shields.io/badge/assistance-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.32051589533225, 38.532001591520135, -90.16671561256314, 38.77428387126793]

## Temporal Coverage

- **Start**: 2025-06-09T00:00:00Z
- **End**: 2025-06-09T00:00:00Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| id | int64 | FEMA's unique registration ID. |
| disasterNumber | int64 | FEMA disaster number; constant 4877 for every row in this collection. |
| declarationDate | timestamp | Date FEMA declared the disaster (2025-06-09). |
| county | string | Applicant-reported county, parish, or independent city of the damaged dwelling. |
| fips | string | 2-digit state + 3-digit county FIPS of the damaged dwelling as reported by the applicant (29510 St. Louis city, 29189 St. Louis County). May disagree with censusGeoid's county — see AGENTS.md. |
| censusGeoid | string | FEMA's address-based geocode of the damaged dwelling: 12-character Census Block Group GEOID (2-digit state + 3-digit county + 6-digit tract + 1-digit block group). 'NO_INTERSECT' means the address did not fall within any Census geography. |
| censusYear | int64 | Census vintage used to derive censusGeoid. |
| damagedCity | string | City name of the damaged dwelling, as entered by the applicant (no spelling validation). |
| damagedZipCode | string | ZIP code of the damaged dwelling. |
| grossIncome | string | Self-reported gross household income, banded. |
| ownRent | string | O = Owner, R = Renter of the damaged dwelling; null = unknown. |
| ownRent_desc | string | Decoded ownRent (derived by this mirror from FEMA's own code list). |
| residenceType | string | Damaged-dwelling type code: A Apartment, B Boat, C Condo, H House/Duplex, M Mobile Home, N Non-Traditional, O Other, TH Townhouse, T Travel Trailer, ALF Assisted Living Facility, MIL Military Housing, CD College Dorm, CF Correctional Facility. |
| residenceType_desc | string | Decoded residenceType (derived by this mirror from FEMA's own code list). |
| homeOwnersInsurance | boolean | Whether the applicant reported having homeowners insurance. |
| floodInsurance | boolean | Whether the applicant reported having flood insurance. |
| ihpEligible | boolean | Whether the applicant was eligible for the Individuals and Households Program (Housing Assistance and/or Other Needs Assistance). |
| ihpAmount | double | Total approved IHP award (Housing Assistance + Other Needs Assistance), in dollars. |
| haAmount | double | Total Housing Assistance award under IHP, in dollars. |
| onaAmount | double | Total Other Needs Assistance award under IHP, in dollars. |
| habitabilityRepairsRequired | boolean | Whether repairs are required to make the dwelling habitable. |
| destroyed | boolean | Whether FEMA determined the home was destroyed (majority of two or more major structural components lost, or equivalent criteria FEMA's data dictionary defines). |
| roofDamage | boolean | Whether the damaged dwelling's roof was reported damaged. |
| rpfvl | double | Real Property FEMA Verified Loss: FEMA-determined dollar value of disaster-caused damage to real property (floors, walls, roads/bridges, electrical, plumbing, HVAC, etc). Does not address land damage. |
| ppfvl | double | Personal Property FEMA Verified Loss: FEMA-determined dollar value of disaster-caused damage to personal property (appliances, furniture, etc). Does not address land damage. |
| rentalAssistanceEligible | boolean | Whether the applicant was eligible for Rental Assistance. |
| rentalAssistanceAmount | double | Rental Assistance amount awarded, in dollars. |
| tsaCheckedIn | boolean | Whether the applicant checked in to a Transitional Sheltering Assistance (TSA) property. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./tornado-assistance.parquet | 198.1 KB | 12203ecd1794... |
| ./tornado-assistance.pmtiles | 274.6 KB | 122008ea60ac... |
| ./styles/default.json | 1.6 KB | 12207650c909... |
| ./styles/style-destroyed.json | 1.3 KB | 1220414ca58d... |
| ./styles/style-registrations.json | 1.3 KB | 12206be4c781... |
| ./tornado-assistance-joined.parquet | 39.5 KB | 1220b0a11526... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/tornado-assistance.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://www.fema.gov/api/open/v2/IndividualsAndHouseholdsProgramValidRegistrations](https://www.fema.gov/api/open/v2/IndividualsAndHouseholdsProgramValidRegistrations)

## Processing Notes

Not a city-portal dataset: FEMA's OpenFEMA **v2** API (https://www.fema.gov/openfema-data-page/individuals-and-households-program-valid-registrations-v2) — v1 of this dataset 404s. Paged with OData `$filter`/`$top`/`$skip` ($top above 1000 is not honored by the server):

    https://www.fema.gov/api/open/v2/IndividualsAndHouseholdsProgramValidRegistrations
      ?$filter=disasterNumber eq 4877 and (fips eq '29510' or fips eq '29189')

That one filter pulls BOTH St. Louis city (fips 29510, 14,716 rows) and St. Louis County (fips 29189, 1,483 rows) — the storm's damage path crossed the city/county line — 16,199 rows total (measured 2026-12-13; 112 more rows FEMA attaches to disaster 4877 under some other county's fips are excluded).

Curated from OpenFEMA's ~100-field schema to the columns documented in `table:columns`: declaration/geography, damage assessment (destroyed, habitabilityRepairsRequired, roofDamage, rpfvl/ppfvl), assistance amounts (ihpAmount/haAmount/onaAmount), insurance flags, and the applicant's ownRent/residenceType, decoded here from FEMA's own data dictionary into `_desc` columns alongside the raw codes. Registrations are already anonymized by FEMA — there is no applicant name, address, or free-text field anywhere in this source's ~100 columns, so nothing was dropped for privacy beyond the columns this mirror simply does not carry.

`censusGeoid` is FEMA's own address-based geocode of the damaged dwelling — a 12-character Census Block Group GEOID — and disagrees with the applicant's self-reported `fips` for a real fraction of rows: of the 14,716 city (fips 29510) registrations, 12,657 geocode into a city block group, 1,699 geocode into a St. Louis *County* block group (addresses near the city line), and 327 are FEMA's own `NO_INTERSECT` (no geocode at all). The `-joined` block-group aggregate (`tools/make_joined_pmtiles.py`) keys strictly on `censusGeoid` against `acs-block-groups`, which is scoped to the city, so county-geocoded and NO_INTERSECT rows are not part of that mapped aggregate — see AGENTS.md.

Converted straight to Parquet with DuckDB (no geometry; this is a tabular source, the same reasoning as lodes-commutes). FEMA keeps refreshing this dataset's rows until the disaster closes out, so there is no checksummed `source` asset — see sources.py rule 3's reasoning for a live, filtered query endpoint — only a `rel: via` link to https://www.fema.gov/openfema-data-page/individuals-and-households-program-valid-registrations-v2.


## Attribution

Federal Emergency Management Agency (FEMA) — OpenFEMA

## License

[other](https://resources.data.gov/open-licenses/)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
