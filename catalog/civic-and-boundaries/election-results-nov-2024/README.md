# November 2024 Election Results by Precinct

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/election-results-nov-2024/collection.json) — canonical source.

This is the detailed vote extract (dve) from the November 5, 2024, General Municipal Election for the City of St. Louis. Mirrored from [the city's open data portal](https://stlcity.maps.arcgis.com/home/item.html?id=6e72fa855cd445f7af37d79615f602d0); explore it in the [St. Louis data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/government/election-results-nov-2024/collection.json).

![st-louis](https://img.shields.io/badge/st--louis-blue) ![missouri](https://img.shields.io/badge/missouri-blue) ![open-data](https://img.shields.io/badge/open--data-blue) ![election](https://img.shields.io/badge/election-blue) ![results](https://img.shields.io/badge/results-blue) ![nov](https://img.shields.io/badge/nov-blue) ![2024](https://img.shields.io/badge/2024-blue)

*Working with this data from code or an LLM agent? Read [AGENTS.md](https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/election-results-nov-2024/AGENTS.md) — fields, quirks, joins, and runnable queries.*

## Spatial Coverage

- **Bounding Box**: [-90.32051059298894, 38.532024890458636, -90.16636362934655, 38.774375299544545]

## Temporal Coverage

- **Start**: 2024-11-05T00:00:00Z
- **End**: 2024-11-05T00:00:00Z

## Schema

| Column | Type | Description |
|--------|------|-------------|
| F_Precinct | string | Precinct label as reported in the November 2024 canvass file. |
| Precinct_ID | int64 | Precinct identifier. |
| Precinct_Reporting | string | Whether/what share of the precinct had reported. |
| Registered_Voters | int64 | Registered voters in the precinct. |
| Ballots_Cast | int64 | Ballots cast in the precinct; Turnout_Percentage is Ballots_Cast over Registered_Voters. |
| Turnout_Percentage | double |  |
| Contest_Title | string | Name of the contest (office or question); Contest_ID and Contest_Party identify it and its party where applicable. |
| Contest_ID | int64 |  |
| Contest_Party | json |  |
| Choice_Name | string | Candidate or ballot-choice name; Choice_ID and Choice_Party identify it. |
| Choice_ID | int64 |  |
| Choice_Party | string |  |
| Total_Votes | int64 | Total votes for the choice in the precinct across all voting modes. |
| Total_Overvotes | int64 | Overvotes — ballots where more choices were marked than allowed, so no vote counted (standard U.S. election tabulation term). |
| Total_Undervotes | int64 | Undervotes — ballots where fewer choices were marked than allowed (including blank), so a potential vote was not cast. |
| Total_Invalid_Votes | int64 |  |
| Absentee_Voting_Votes | int64 | Votes for the choice cast by mail absentee; the parallel *_Overvotes/*_Undervotes/*_Invalid_Votes columns break those measures out per voting mode. |
| Absentee_Voting_Overvotes | int64 |  |
| Absentee_Voting_Undervotes | int64 |  |
| Absentee_Voting_Invalid_Votes | int64 |  |
| Absentee_Voting___In_Person_Vot | int64 | Votes cast by in-person (no-excuse) absentee voting (column name truncated by the source; the __Ove/__Und/__Inv companions are its overvote/undervote/invalid counts). |
| Absentee_Voting___In_Person_Ove | int64 |  |
| Absentee_Voting___In_Person_Und | int64 |  |
| Absentee_Voting___In_Person_Inv | int64 |  |
| Election_Day_Voting_Votes | int64 | Votes for the choice cast at the polls on election day. |
| Election_Day_Voting_Overvotes | int64 |  |
| Election_Day_Voting_Undervotes | int64 |  |
| Election_Day_Voting_Invalid_Vot | int64 |  |
| Provisional_Voting_Votes | int64 | Votes for the choice cast on provisional ballots. |
| Provisional_Voting_Overvotes | int64 |  |
| Provisional_Voting_Undervotes | int64 |  |
| Provisional_Voting_Invalid_Vote | int64 |  |
| House_Votes_Votes | int64 |  |
| House_Votes_Overvotes | int64 |  |
| House_Votes_Undervotes | int64 |  |
| House_Votes_Invalid_Votes | int64 |  |
| ObjectId | int64 |  |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./election-results-nov-2024.parquet | 318.9 KB | 1220e10febd3... |
| ./election-results-nov-2024.pmtiles | 482.6 KB | 122077fec398... |
| ./thumbnail.png | 377.7 KB | 12209d524265... |
| ./styles/default.json | 1.6 KB | 1220e244bdbb... |
| ./styles/style-ballots.json | 1.2 KB | 1220a466882d... |
| ./styles/style-presidential.json | 1.6 KB | 1220a85d668f... |
| ./styles/style-registered.json | 1.3 KB | 12203cc4b6de... |
| ./election-results-nov-2024-joined.parquet | 252.3 KB | 12206e09ba6a... |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet("https://data.source.coop/tge-labs/st-louis-open-data-mirror/government/election-results-nov-2024/election-results-nov-2024.parquet")
print(df.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Nov24_Detailed_Vote_Totals_Test/FeatureServer](https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Nov24_Detailed_Vote_Totals_Test/FeatureServer)

## Processing Notes

Mirrored from the City of St. Louis open data portal (https://stlcity.maps.arcgis.com/home/item.html?id=6e72fa855cd445f7af37d79615f602d0). Nothing was added to the data and no features were dropped except where noted below.

Extracted from the city's own ArcGIS REST service with the Portolan CLI:

    portolan extract arcgis \
      https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/Nov24_Detailed_Vote_Totals_Test/FeatureServer --raw

That pages the service's `/query` endpoint for every feature, so this is the whole layer rather than the display-capped sample a browser request returns, and it carries across the service's field aliases. The service's own ESRI renderer was captured at the same time and is republished here as `styles/city-renderer.json`, so the map can be drawn in the city's own symbology.

The service publishes field aliases and coded-value domains but no field descriptions. The schema descriptions here come from those aliases and domains plus researched notes; a column without a description has no documentation at the source.

This is a FeatureServer table rather than a map layer, so it was paged through `/query` with `returnGeometry=false` and written straight to Parquet.

Converted to Parquet with gpio (zstd), keeping the source's own columns. The city publishes this without geometry, so it stays that way here.

The map layer is a derived product: the PMTiles were built by actually running the documented join against the `election-precincts` collection on ward and precinct, so the data can be mapped without anyone having to run the join first. The Parquet is unjoined. The exact query is in AGENTS.md.


## Attribution

City of St. Louis — Board of Election Commissioners

## License

[other](https://stlcity.maps.arcgis.com/home/item.html?id=6e72fa855cd445f7af37d79615f602d0)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
