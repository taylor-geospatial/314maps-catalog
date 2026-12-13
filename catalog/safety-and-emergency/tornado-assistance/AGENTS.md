# AGENTS.md — Tornado Assistance Registrations (FEMA DR-4877)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/collection.json) — canonical source.

FEMA Individual and Households Program (IHP) registrations for Major Disaster Declaration DR-4877 ("Severe Storms, Straight-line Winds, Tornadoes, and Flooding"), declared for the May 16, 2025 incident that included the St. Louis tornado. One row per valid registration for St. Louis city and St. Louis County, with the FEMA-determined damage assessment (destroyed, habitability repairs required, real/personal property loss value), assistance amounts (Housing Assistance, Other Needs Assistance, total IHP), insurance status, and a Census block-group-level geocode. Not a city dataset — see AGENTS.md for the block-group join and its quirks.

16,199 rows; tabular (no geometry).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/tornado-assistance.parquet' LIMIT 5;
```

## Key fields

- `censusGeoid` — FEMA's geocode of the damaged dwelling — a 12-character Census block group GEOID, 'NO_INTERSECT' when unmappable. Joins to acs-block-groups.geoid, NOT the same as `fips`
- `fips` — applicant-reported county (29510 city, 29189 county) — can disagree with censusGeoid's county: see Quirks
- `ownRent_desc / residenceType_desc` — decoded from FEMA's own code list — ownRent raw codes O/R, residenceType raw codes A/B/C/H/M/N/O/TH/T/ALF/MIL/CD/CF
- `ihpAmount / haAmount / onaAmount` — approved assistance dollars: total IHP, Housing Assistance, Other Needs Assistance
- `destroyed` — FEMA's determination that the home was destroyed — 113 of 14,716 city registrations
- `rpfvl / ppfvl` — FEMA-verified real/personal property loss value in dollars (does not include land)

Full schema: `table:columns` in collection.json.

## Quirks

16,199 rows: 14,716 St. Louis city (fips 29510) + 1,483 St. Louis County (fips 29189) — one combined OpenFEMA query, since the storm's damage path crossed the city/county line. `censusGeoid` (FEMA's address geocode) disagrees with the applicant's self-reported `fips` for a real share of rows: of the 14,716 city registrations, 12,657 geocode into a city block group, 1,699 geocode into a St. Louis *County* block group (addresses near the line), and 327 are FEMA's own `NO_INTERSECT`. `tornado-assistance-joined` keys on censusGeoid against the city-scoped acs-block-groups, so those 2,026 rows are not part of the mapped aggregate — they remain in the full tabular file. 292 of the city's 314 block groups have at least one registration.

## Joins

`censusGeoid` = acs-block-groups.geoid (attribute join, not spatial — no centroid risk here; see tornado-assistance-joined, built with this exact join). Cross-reference `law-safety-and-justice/tornado-damage-2025` in this same group (NWS/NOAA damage-path polygons) for a second, independently-sourced view of the same event.

## Reproduce the geometry join

This collection is published as plain (non-geo) Parquet, exactly as the city publishes it; its map layer (`tornado-assistance.pmtiles`) is materialized by joining to `acs-block-groups`. To build your own GeoParquet:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
COPY (
  SELECT p.geoid, count(*) AS n_registrations, sum(t.ihpAmount) AS total_ihp_amount, count(*) FILTER (t.destroyed) AS n_destroyed, round(100.0 * count(*) FILTER (t.ownRent = 'O' AND NOT t.homeOwnersInsurance) / NULLIF(count(*) FILTER (t.ownRent = 'O'), 0), 1) AS pct_uninsured_owners, p.geometry
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/tornado-assistance.parquet' t
  JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/acs-block-groups/acs-block-groups.parquet' p
    ON t.censusGeoid = p.geoid
  GROUP BY p.geoid, p.geometry
) TO 'tornado-assistance-geo.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
```

Then convert as needed:

```bash
gpio convert geoparquet tornado-assistance-geo.parquet tornado-assistance-geo-optimized.parquet
gpio convert geopackage tornado-assistance-geo.parquet tornado-assistance.gpkg
gpio convert shapefile tornado-assistance-geo.parquet tornado-assistance.shp
```

## Example

```sql
-- Registrations + total IHP $ by neighborhood, via block-group
-- centroids (measured 2026-12-13; real numbers, not estimates).
-- Top 5 by registration count:
--   Greater Ville    1,473 regs   $9,092,554   31 destroyed
--   O'Fallon         1,285 regs   $6,517,548    8 destroyed
--   Penrose            928 regs   $4,104,121    4 destroyed
--   Academy             876 regs   $4,336,933   10 destroyed
--   The Ville           875 regs   $5,245,313   35 destroyed
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
WITH bg AS (
  SELECT geoid, ST_Centroid(geometry) AS centroid
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/demographics/acs-block-groups/acs-block-groups.parquet'
),
bg_nbhd AS (
  SELECT bg.geoid, n.NHD_NAME
  FROM bg LEFT JOIN 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/urban-development-and-planning/neighborhoods/neighborhoods.parquet' n
    ON ST_Within(bg.centroid, n.geometry)
)
SELECT coalesce(bn.NHD_NAME, 'No BG match') AS neighborhood,
       count(*) AS n_registrations, sum(r.ihpAmount) AS total_ihp,
       count(*) FILTER (r.destroyed) AS n_destroyed
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/tornado-assistance.parquet' r
LEFT JOIN bg_nbhd bn ON bn.geoid = r.censusGeoid
GROUP BY 1 ORDER BY 2 DESC LIMIT 10;

-- Uninsured share among owner-occupied damage registrations:
-- 7,096 owner + homeDamage rows, 3,181 (44.8%) report no
-- homeowners insurance.
SELECT count(*) AS n_owner_damage,
       count(*) FILTER (NOT homeOwnersInsurance) AS n_uninsured,
       round(100.0 * count(*) FILTER (NOT homeOwnersInsurance)
             / count(*), 1) AS pct_uninsured
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/tornado-assistance.parquet'
WHERE ownRent = 'O' AND homeDamage;

-- Destroyed-structures map: block groups by count destroyed
-- (113 destroyed city-wide; The Ville 35, Greater Ville 31,
-- Kingsway East 12 are the top three neighborhoods).
SELECT geoid, n_destroyed, geometry
FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/tornado-assistance-joined.parquet'
WHERE n_destroyed > 0 ORDER BY n_destroyed DESC;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/law-safety-and-justice/tornado-assistance/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/law-safety-and-justice/tornado-assistance/) — rendered README and file listing
- [OpenFEMA dataset page & field dictionary](https://www.fema.gov/openfema-data-page/individuals-and-households-program-valid-registrations-v2)

## Provenance

FEMA's OpenFEMA v2 API — **not** City of St. Louis data. Source: https://www.fema.gov/openfema-data-page/individuals-and-households-program-valid-registrations-v2. Federal work, public domain under 17 U.S.C. § 105 (https://resources.data.gov/open-licenses/). Synced 2026-12-13T21:30:01+00:00.
