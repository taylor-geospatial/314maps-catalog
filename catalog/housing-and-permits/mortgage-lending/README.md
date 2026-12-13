# Mortgage Lending (HMDA LAR) — St. Louis City

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/collection.json) — canonical source.

Home Mortgage Disclosure Act (HMDA) Loan Application Register (LAR) records for St. Louis city, 2022-2025: every reportable mortgage application at a covered lender, with the action taken (originated, denied, withdrawn...), denial reasons, loan terms, and the applicant's and tract's demographic and economic context. Published by the Federal Financial Institutions Examination Council (FFIEC) and the Consumer Financial Protection Bureau (CFPB) from lenders' required disclosures. Not a city dataset — see AGENTS.md for the tract join and the redlining-overlay method. Explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/mortgage-lending/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![mortgage](https://img.shields.io/badge/mortgage-blue) ![lending](https://img.shields.io/badge/lending-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.32051589533225, 38.532001591520135, -90.16671561256314, 38.77428387126793]

## Temporal Coverage

- **Start**: 2022-01-01T00:00:00Z
- **End**: 2025-12-31T23:59:59Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| activity_year | string | HMDA filing/activity year. |
| lei | string | Legal Entity Identifier of the reporting financial institution (an institution identifier, not a person). |
| state_code | string | FIPS state code of the property (29 = Missouri). |
| county_code | string | FIPS state+county code of the property (29510 = St. Louis city). |
| census_tract | string | 11-digit Census tract GEOID of the property. 2022+ vintage uses 2020 Census tract boundaries (see AGENTS.md for why 2019-2021 are excluded from this collection). |
| conforming_loan_limit | string | C Conforming, NC Nonconforming, U Undetermined, NA Not Applicable — whether loan_amount exceeds the GSE conforming loan limit. |
| derived_loan_product_type | string | CFPB-derived loan product from loan_type + lien_status (e.g. 'Conventional:First Lien'). |
| derived_dwelling_category | string | CFPB-derived dwelling type from construction_method + total_units (e.g. 'Single Family (1-4 Units):Site-Built'). |
| derived_ethnicity | string | CFPB's single aggregated ethnicity category across applicant and co-applicant fields (Hispanic or Latino / Not Hispanic or Latino / Joint / Ethnicity Not Available / Free Form Text Only). |
| derived_race | string | CFPB's single aggregated race category across applicant and co-applicant fields. |
| derived_sex | string | CFPB's single aggregated sex category across applicant and co-applicant fields. |
| action_taken | string | 1 Loan originated, 2 Approved not accepted, 3 Denied, 4 Withdrawn by applicant, 5 Closed for incompleteness, 6 Purchased loan, 7 Preapproval denied, 8 Preapproval approved not accepted. |
| action_taken_desc | string | Decoded action_taken (derived by this mirror from FFIEC's own code list). |
| purchaser_type | string | Type of entity purchasing the loan from the originating institution, if any (0 = not applicable/not sold). |
| preapproval | string | 1 Preapproval requested, 2 Preapproval not requested. |
| loan_type | string | 1 Conventional, 2 FHA-insured, 3 VA-guaranteed, 4 USDA RHS/FSA-guaranteed. |
| loan_purpose | string | 1 Home purchase, 2 Home improvement, 31 Refinancing, 32 Cash-out refinancing, 4 Other, 5 Not applicable. |
| lien_status | string | 1 Secured by a first lien, 2 Secured by a subordinate lien. |
| loan_amount | string | Loan amount (or amount applied for), in dollars. |
| loan_to_value_ratio | string | Ratio of total debt secured by the property to the property's value, as a percentage. |
| interest_rate | string | Interest rate for the loan or application. |
| rate_spread | string | Difference between the loan's APR and the average prime offer rate (APOR) for a comparable transaction. |
| hoepa_status | string | 1 High-cost mortgage, 2 Not a high-cost mortgage, 3 Not applicable. |
| property_value | string | Value of the property securing the loan, rounded to the nearest $10,000 interval. |
| occupancy_type | string | 1 Principal residence, 2 Second residence, 3 Investment property. |
| income | string | Gross annual income relied on in the credit decision, in thousands of dollars. |
| debt_to_income_ratio | string | Ratio of total monthly debt to total monthly income relied on in the credit decision, banded (e.g. '36%', '20%-<30%', '>60%'). |
| applicant_age | string | Applicant's age, banded (<25, 25-34, ..., 65-74, >74); 8888 = information not provided/not applicable. |
| co-applicant_age | string | Co-applicant's age, same banding as applicant_age; 9999 = no co-applicant. |
| applicant_age_above_62 | string | Yes/No/NA — whether the applicant's age is 62 or above. |
| denial_reason-1 | string | Principal reason for denial: 1 Debt-to-income ratio, 2 Employment history, 3 Credit history, 4 Collateral, 5 Insufficient cash, 6 Unverifiable information, 7 Credit application incomplete, 8 Mortgage insurance denied, 9 Other, 10 Not applicable. |
| denial_reason-2 | string | Second reason for denial, same code list as denial_reason-1 (no code 10). |
| denial_reason-3 | string | Third reason for denial, same code list as denial_reason-1 (no code 10). |
| denial_reason-4 | string | Fourth reason for denial, same code list as denial_reason-1 (no code 10). |
| tract_population | string | Total population of the property's Census tract. |
| tract_minority_population_percent | string | Percentage of minority population to total population in the tract. |
| ffiec_msa_md_median_family_income | string | FFIEC median family income, in dollars, for the MSA/MD the tract is in. |
| tract_to_msa_income_percentage | string | Tract median family income as a percentage of the MSA/MD median family income. |
| tract_owner_occupied_units | string | Number of owner-occupied dwelling units in the tract. |
| tract_one_to_four_family_homes | string | Number of 1-4 family dwellings in the tract. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./mortgage-lending.parquet | 721.8 KB | 1220167e1ed9... |
| ./mortgage-lending.pmtiles | 303.6 KB | 1220bbda47a9... |
| ./styles/default.json | 1.7 KB | 1220bf47148d... |
| ./styles/style-originations.json | 1.4 KB | 1220bf83ea1f... |
| ./mortgage-lending-joined.parquet | 29.2 KB | 1220ead0ddb5... |
| https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2022&counties=29510 | 4.5 MB | 122082411a82... |
| https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2023&counties=29510 | 3.3 MB | 1220303641bb... |
| https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2024&counties=29510 | 3.5 MB | 12201ccda768... |
| https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2025&counties=29510 | 3.8 MB | 1220ac6e78c4... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/mortgage-lending.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2025&counties=29510](https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2025&counties=29510)

## Processing Notes

Not a city-portal dataset: the FFIEC HMDA Data Browser's CSV export API, one static file per filing year (https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?years=2022&counties=29510, etc.). The endpoint 301-redirects — a plain GET that does not follow redirects returns a 180-byte stub instead of the CSV (NOTES-data-findings.md); Python's urllib follows redirects by default, so this is fetched directly rather than through curl.

Years 2022-2025 were merged, not the full 2019-2025 range evaluated: HMDA's `census_tract` switched from 2010-vintage to 2020-vintage Census tract numbering starting with the 2022 filing year (measured 2026-12-13: county 29510's distinct tract set is IDENTICAL between 2022 and 2025; 2019 and 2021 each differ from 2025 by 4 tracts renumbered in the 2020 Census). `acs-tracts` here is GENZ2024 (2020-vintage) geometry, so 2022-2025 is the tract-vintage-consistent range; shipping 2019-2021 too would silently mis-join those 4 tracts' loans onto the wrong (now-dissolved) tract polygons in the `-joined` aggregate.

Curated from the public LAR's 99-column schema to the equity-relevant subset documented in `table:columns`: CFPB's own single-category `derived_race`/`derived_ethnicity`/`derived_sex` (not the raw 5-slot applicant_race-1..5/ethnicity-1..5 fields, which this collection drops), `action_taken` (decoded into `action_taken_desc` from FFIEC's own code list), denial reasons, and loan/tract economics. The public LAR carries no applicant-identifying field at all — no name, address, or exact age (`applicant_age` ships pre-banded, e.g. "25-34") — HMDA's own privacy-protection rules strip those before publication, so nothing was dropped here for privacy beyond the columns this mirror does not carry.

Converted straight to Parquet with DuckDB (no geometry; `year` comes from `activity_year`). Each filing year's CSV is a fixed historical file once published, unlike OpenFEMA's live query above, so every year is a checksummed `source` asset. Field meanings are from FFIEC's own [LAR data fields documentation](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields).


## Attribution

FFIEC / Consumer Financial Protection Bureau (CFPB) — HMDA

## License

[other](https://resources.data.gov/open-licenses/)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
