# People & Equity

American Community Survey estimates at tract and block-group level with margins of error, LODES jobs and commute flows, CDC PLACES health measures, 1930s HOLC redlining grades, and animal bite reports — the demographic, economic, and public-health context for everything else in the catalog.

Part of the [314maps](https://data.source.coop/tge-labs/314maps) thin catalog — see the [root README](https://data.source.coop/tge-labs/314maps/README.md) for what that means. This group links 10 collections, each nested under this directory:

| Collection | Index id |
| --- | --- |
| [ACS Demographics — Block Groups](./acs-block-groups/collection.json) | `acs-block-groups` |
| [ACS Demographics — Tracts](./acs-tracts/collection.json) | `acs-tracts` |
| [CDC PLACES Health Measures](./cdc-places/collection.json) | `cdc-places` |
| [HOLC Redlining Grades (1930s)](./holc-redlining/collection.json) | `holc-redlining` |
| [LODES Commute Flows](./lodes-commutes/collection.json) | `lodes-commutes` |
| [LODES Jobs](./lodes-jobs/collection.json) | `lodes-jobs` |
| [Animal Bites](./animal-bites/collection.json) | `animal-bites` |
| [American Community Survey (National)](./census-acs-national/collection.json) | `census-acs-national` |
| [CDC PLACES (National)](./cdc-places-national/collection.json) | `cdc-places-national` |
| [Median Household Income — Census Tracts (National)](./census-tract-income/collection.json) | `census-tract-income` |

Each collection's own `README.md` and `AGENTS.md` — mirrored from its upstream catalog, with a provenance note at the top — carry the field-level detail: schema, quirks, joins, and runnable queries. This file is only this group's table of contents.
