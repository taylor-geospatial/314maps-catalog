# AGENTS.md — Mortgage Lending (HMDA LAR) — St. Louis City

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/collection.json) — canonical source.

Home Mortgage Disclosure Act (HMDA) Loan Application Register (LAR) records for St. Louis city, 2022-2025: every reportable mortgage application at a covered lender, with the action taken (originated, denied, withdrawn...), denial reasons, loan terms, and the applicant's and tract's demographic and economic context. Published by the Federal Financial Institutions Examination Council (FFIEC) and the Consumer Financial Protection Bureau (CFPB) from lenders' required disclosures. Not a city dataset — see AGENTS.md for the tract join and the redlining-overlay method.

41,481 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/mortgage-lending.parquet' LIMIT 5;
```

## Key fields

- `census_tract` — 11-digit Census tract GEOID, 2020 vintage (2022+ filing years only — see Quirks). Joins to acs-tracts.geoid
- `action_taken / action_taken_desc` — 1 Loan originated, 2 Approved not accepted, 3 Denied, 4 Withdrawn, 5 Closed incomplete, 6 Purchased loan, 7/8 preapproval outcomes
- `derived_race / derived_ethnicity / derived_sex` — CFPB's own single-category aggregates — use these, not the raw 5-slot applicant_race-1..5 fields (not carried here)
- `denial_reason-1..4` — up to 4 reasons per denial, FFIEC's code list (1 Debt-to-income, 3 Credit history, 4 Collateral, ...)
- `loan_amount / property_value / income` — dollars (income in thousands); income/property_value are banded/rounded by HMDA's own privacy rules

Full schema: `table:columns` in collection.json.

## Quirks

41,481 rows, filing years 2022-2025 — NOT 2019-2025. HMDA's `census_tract` switched from 2010-vintage to 2020-vintage Census tracts starting with the 2022 filing year (measured 2026-12-13: county 29510's distinct tract set is IDENTICAL between 2022 and 2025; 2019 and 2021 each differ from 2025 by 4 renumbered tracts). `acs-tracts` here is 2020-vintage (GENZ2024), so 2022-2025 is the tract-vintage-consistent range; mixing in 2019-2021 would silently mis-join those 4 tracts onto the wrong, now-dissolved polygons.

## Joins

`census_tract` = acs-tracts.geoid (attribute join — see mortgage-lending-joined, one row per tract per year). **Flagship: denial rate by 1937 HOLC grade.** `holc-redlining` carries no tract GEOID at all (127 polygons keyed on area_id/grade only), so this is NOT a key join — it must be a spatial overlay. Assigning each tract to the HOLC grade at its CENTROID silently gives a split tract's *entire* loan count to one grade; the areal-weighted method below splits each tract's counts across every grade it actually overlaps, proportional to overlap area. The two methods give similar but not identical answers (measured 2026-12-13, 2022-2025 combined, tracts transformed to EPSG:26915 for area):

| grade | centroid denial rate | areal-weighted denial rate |
|---|---|---|
| A | 13.1% (6 tracts, 3,103 orig / 469 denied) | 15.9% |
| B | 21.8% (38 tracts, 8,077 / 2,247) | 21.7% |
| C | 23.1% (25 tracts, 4,923 / 1,482) | 23.6% |
| D | 21.4% (18 tracts, 2,862 / 778) | 21.5% |
| ungraded | 25.6% (17 tracts, 2,775 / 954) | 20.9% |

The areal method narrows the ungraded-vs-graded gap (25.6% -> 20.9%) and raises grade A (13.1% -> 15.9%) — exactly the direction you'd expect once split tracts stop being fully credited to whichever grade happens to contain the centroid.

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the city publishes it; its map layer (`mortgage-lending.pmtiles`) is materialized by joining to `acs-tracts`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT p.geoid, t.activity_year AS year, count(*) FILTER (t.action_taken = '1') AS n_originations, count(*) FILTER (t.action_taken = '3') AS n_denials, round(100.0 * count(*) FILTER (t.action_taken = '3') / NULLIF(count(*) FILTER (t.action_taken IN ('1','3')), 0), 1) AS denial_rate_pct, median(TRY_CAST(t.loan_amount AS DOUBLE)) FILTER (t.action_taken = '1') AS median_loan_amount, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/mortgage-lending.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/acs-tracts/acs-tracts.parquet' p
    ON t.census_tract = p.geoid
  GROUP BY p.geoid, p.geometry, t.activity_year
) TO 'mortgage-lending-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet mortgage-lending-geo.parquet mortgage-lending-geo-optimized.parquet
gpio convert geopackage mortgage-lending-geo.parquet mortgage-lending.gpkg
gpio convert shapefile mortgage-lending-geo.parquet mortgage-lending.shp
```

## Example

```sql
-- Flagship: denial rate by HOLC grade, areal-weighted overlay.
-- holc-redlining has no tract key, so this overlays geometry:
-- each tract's loan counts are split across every HOLC grade
-- it overlaps, weighted by the overlap's share of the tract's
-- area (computed in EPSG:26915, not WGS84 degrees).
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
CREATE TEMP TABLE hmda AS
  SELECT census_tract AS geoid,
         count(*) FILTER (action_taken = '1') AS n_orig,
         count(*) FILTER (action_taken = '3') AS n_denial
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/mortgage-lending.parquet'
  GROUP BY 1;
CREATE TEMP TABLE tracts AS
  SELECT geoid,
         ST_Transform(geometry, 'EPSG:4326', 'EPSG:26915', always_xy := true) AS geom_m,
         ST_Area(ST_Transform(geometry, 'EPSG:4326', 'EPSG:26915', always_xy := true)) AS area_m2
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/acs-tracts/acs-tracts.parquet';
CREATE TEMP TABLE holc_by_grade AS
  SELECT grade, ST_Union_Agg(ST_Transform(geometry, 'EPSG:4326', 'EPSG:26915', always_xy := true)) AS geom_m
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/holc-redlining/holc-redlining.parquet'
  WHERE grade IS NOT NULL GROUP BY grade;
CREATE TEMP TABLE graded_weights AS
  SELECT t.geoid, h.grade,
         ST_Area(ST_Intersection(t.geom_m, h.geom_m)) / t.area_m2 AS w
  FROM tracts t CROSS JOIN holc_by_grade h
  WHERE ST_Intersects(t.geom_m, h.geom_m);
CREATE TEMP TABLE weights AS
  SELECT geoid, grade, w FROM graded_weights
  UNION ALL
  SELECT t.geoid, 'ungraded' AS grade,
         1.0 - coalesce((SELECT sum(w) FROM graded_weights g WHERE g.geoid = t.geoid), 0) AS w
  FROM tracts t;
SELECT grade,
       round(100.0 * sum(wt.w * h.n_denial) / nullif(sum(wt.w * h.n_orig) + sum(wt.w * h.n_denial), 0), 1) AS denial_rate_pct
FROM weights wt JOIN hmda h ON h.geoid = wt.geoid
GROUP BY grade ORDER BY grade;
-- -> A 15.9, B 21.7, C 23.6, D 21.5, ungraded 20.9

-- Simpler centroid version (the mis-attribution trap this
-- flagship is built to avoid — see Joins above for why it
-- differs): join each tract's centroid to whichever HOLC
-- polygon contains it, then group/count normally.
SELECT geoid,
       (SELECT h.grade FROM holc_by_grade h
        WHERE ST_Contains(h.geom_m, ST_Centroid(t.geom_m)) LIMIT 1) AS grade
FROM tracts t;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/housing/mortgage-lending/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/housing/mortgage-lending/) — rendered README and file listing
- [FFIEC HMDA LAR data fields](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields)
- [FFIEC HMDA Data Browser](https://ffiec.cfpb.gov/data-browser/)

## Provenance

FFIEC/CFPB HMDA Loan Application Register — **not** City of St. Louis data. Filing years 2022-2025. No explicit per-dataset license found; a federal work, treated as public domain (https://resources.data.gov/open-licenses/). Synced 2026-12-13T21:30:01+00:00.
