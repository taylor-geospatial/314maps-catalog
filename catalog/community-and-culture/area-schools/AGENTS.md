# AGENTS.md — Area Schools — Public and Private, with Grade Levels (NCES)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/collection.json) — canonical source.

Every NCES-recognized public and private K-12 school in the City of St. Louis and St. Louis County, with its grade span. Public schools are the 2024-25 Public School Characteristics file (NCES EDGE program, built on the Common Core of Data); private schools are the 2023-24 Private School Universe Survey (PSS, Institute of Education Sciences), collected every two years. Each record carries the school's lowest and highest grade (PK through 12), a level derived from that span — elementary, middle, high, prekindergarten, or combined, the last common among parochial K-8 schools — enrollment, and point location. Unlike the city's own schools layer (facility locations only, with no grade data), this collection covers every NCES-recognized school regardless of operator or county, derived rather than mirrored verbatim: see AGENTS.md for the exact classification rule.

533 rows; geometry: Point (WGS84 lon/lat unless noted).

## Access

```sql
INSTALL httpfs; LOAD httpfs;  -- DuckDB
SELECT * FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/area-schools.parquet' LIMIT 5;
```

PMTiles for maps: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/area-schools.pmtiles` (layer `area-schools`), styled by `styles/*.json` — `styles/default.json` is the default.

## Key fields

- `level` — elementary / middle / high / combined / prekindergarten / other — derived from grade span, not copied from either source's own label: see Quirks
- `grade_low` — normalized lowest grade: PK, K, or 1-12
- `grade_high` — normalized highest grade: PK, K, or 1-12
- `type` — public or private
- `source_id` — NCESSCH (public, 12-digit numeric string) or PPIN (private, letter-prefixed) — the two id spaces never collide
- `county_fips` — 29510 St. Louis city, 29189 St. Louis County
- `city` — true for 29510, false for 29189
- `school_level_source` — the source's own level label, kept for comparison: public SCHOOL_LEVEL verbatim, private LEVEL2 decoded (Elementary/Middle, Secondary/High, Combined/Other)
- `vintage` — 2024-25 for public rows, 2023-24 for private rows — the two sources are not the same school year

Full schema: `table:columns` in collection.json.

## Quirks

`level` is derived from the grade span, not copied verbatim from either source: a school is 'combined' whenever its lowest grade is PK/K and its highest is grade 7 or above (the task's own examples are K-8 and PK-12) — this is deliberate, because trusting the source labels directly would call most K-8 parochial schools 'elementary'. 106 of 154 private schools (69%) are 'combined' by this rule; only 23 of 379 public schools (6%) are. Three private rows are 'ungraded' (LOGR2024/HIGR2024 = 1) and carry a NULL grade_low/grade_high; their level falls back to the decoded LEVEL2 label. Transitional kindergarten and transitional first grade (3 of 154 private rows) have no slot in the PK/K/1-12 vocabulary; they map to the nearest adjacent band (PK and K respectively) — a researched judgment call, not an NCES-stated equivalence.

## Joins

Spatial to neighborhoods, wards, and the city boundary (29189 rows extend past it into the county — this collection is not clipped to the city line). The city's own `schools` collection, in this same group, is the facility registry without grade levels or county coverage; cross-reference its AGENTS.md. Higher ed is out of scope here too, same as `schools`: see us-federal-data's education/ipeds_institutions.

## Example

```sql
-- Nearest elementary, middle, and high school to a point in Soulard. ST_Distance_Sphere has read this catalog's lon/lat in the wrong axis order in testing (root AGENTS.md); transform to a metric CRS first instead.
INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;
WITH pt AS (
  SELECT ST_Transform(ST_Point(-90.2075, 38.6095),
         'EPSG:4326', 'EPSG:26915', always_xy := true) AS geom
),
s AS (
  SELECT level, name,
         ST_Transform(geometry, 'EPSG:4326', 'EPSG:26915',
                      always_xy := true) AS geom_m
  FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/area-schools.parquet'
  WHERE level IN ('elementary', 'middle', 'high')
)
SELECT level, name,
       ST_Distance(geom_m, (SELECT geom FROM pt)) AS meters
FROM s
QUALIFY row_number() OVER (PARTITION BY level ORDER BY meters) = 1
ORDER BY level;

-- Counts by level x type (the combined-school prevalence above)
SELECT level, type, count(*) FROM 'https://data.source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/area-schools.parquet'
GROUP BY 1, 2 ORDER BY 2, 3 DESC;
```

## Links

- [View on the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/education-and-training/area-schools/collection.json) — map, styles, legends, downloads
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/education-and-training/area-schools/) — rendered README and file listing
- [NCES Public School Characteristics](https://data-nces.opendata.arcgis.com/datasets/nces::public-school-characteristics-current) — public schools, ArcGIS Hub dataset page
- [NCES Private School Universe Survey (PSS)](https://ies.ed.gov/use-work/resource-library/resource/other-resource/2023-24-private-school-universe-survey-pss-public-use-data) — private schools, IES Resource Library
- [PSS codebook](https://nces.ed.gov/surveys/pss/pdf/codebook2023_24.pdf) — decodes the private side's coded grade-level columns

## Provenance

Merged by this mirror from two NCES products — **not** City of St. Louis data. Public: [Public School Characteristics 2024-25](https://hub.arcgis.com/api/download/v1/items/5cd68dad64f641f6b847367493e92657/csv?redirect=true&layers=1) (NCES EDGE/Common Core of Data), St. Louis city + county, open schools only. Private: [PSS 2023-24](https://nces.ed.gov/surveys/pss/zip/pss2324_pu_csv.zip) public-use data (IES), Missouri, St. Louis city + county. Both are federal works, public domain under 17 U.S.C. § 105 (https://resources.data.gov/open-licenses/). Synced 2026-12-13T09:33:47+00:00.
