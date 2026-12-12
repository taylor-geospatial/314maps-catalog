# 314maps-catalog

Generator for the **314maps thin root catalog** — the STAC catalog that the
[314maps](https://314maps.com/) web app loads on startup.

Published to `https://data.source.coop/tge-labs/314maps`.

## What this is

314maps is a browsable front door to St. Louis regional open data. It presents
81 collections in ten topic groups, spanning two published Portolan catalogs
and national federal mirrors.

It is a **thin** catalog. It carries metadata only — **zero data bytes**. Every
collection physically lives in an upstream catalog, and 314maps links to it by
absolute URL:

| Upstream | Collections | Published base |
| --- | --- | --- |
| City of St. Louis Open Data (Cloud-Native Mirror) | 68 | `https://data.source.coop/tge-labs/st-louis-open-data-mirror` |
| St. Louis County Open Data (Cloud-Native Mirror) | 13 | `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror` |
| National federal mirrors (stubs, off by default) | 6 of 6 authored | the host's own catalog, e.g. `https://parquetry.geomermaids.com/nfhl/` |

St. Louis City is **not** part of St. Louis County — they separated in 1876 and
are separate jurisdictions with separate governments and separate open data
portals. 314maps is the one place their data is browsed together, which is the
whole point of it existing.

## The thin-catalog rule

Everything under `catalog/` must be one of:

- `catalog/catalog.json` — the root
- `catalog/<group>/catalog.json` — one per group (ten of them)
- `catalog/index.json` — the browser's single-request manifest
- `catalog/README.md`, `catalog/AGENTS.md` — published documentation
- `catalog/<group>/<slug>/` — a metadata-only national stub collection
  (`collection.json`, `README.md`, `AGENTS.md`; off by default, see below)

No `.parquet`, `.pmtiles`, `.tif`, or thumbnail ever lands here. If a dataset
needs bytes, it belongs in the city catalog, the county catalog, or a new
upstream catalog of its own — not in this product.
`tests/test_index.py::test_catalog_holds_no_data_bytes` enforces this.

## Layout

```
catalog/
  catalog.json                  root; relative child links to the ten groups
  index.json                    generated manifest the app actually fetches
  README.md  AGENTS.md          published docs
  property-and-land/catalog.json
  vacancy-and-blight/catalog.json
  housing-and-permits/catalog.json
  safety-and-emergency/catalog.json
  services-and-infrastructure/catalog.json
  people-and-equity/catalog.json
  environment-and-risk/catalog.json
  economy-and-business/catalog.json
  civic-and-boundaries/catalog.json
  community-and-culture/catalog.json
tools/
  groups.py                     GROUP_MAP — the single source of truth
  build_groups.py               emits catalog.json + the ten group catalogs
  build_index.py                emits index.json (fetches ~80 upstream docs)
  fetchcache.py                 conditional-GET JSON fetcher, caches in .cache/
tests/
  test_index.py                 taxonomy, F6, consumer contract, live URLs
```

## How to regenerate

```bash
python3 tools/groups.py          # print the taxonomy, validate it
python3 tools/build_groups.py    # catalog/catalog.json + catalog/<group>/catalog.json
python3 tools/build_index.py     # catalog/index.json  (~80 HTTP fetches, cached)
python3 tests/test_index.py      # all checks, including every URL returns 200
```

Order matters: `build_index.py` reads each group's title and description out of
the group `catalog.json` on disk, and refuses to run if one is missing.

Requirements: Python 3.12+, `httpx` (builds), `requests` + `pytest` (tests).

Useful flags:

| Flag | Effect |
| --- | --- |
| `build_index.py --refresh` | ignore `.cache/`, re-download every upstream doc |
| `build_index.py --no-cache` | neither read nor write `.cache/` |
| `build_index.py --concurrency N` | parallel upstream fetches (default 6) |
| `build_groups.py --offline` | read titles from local clones only, no network |
| `tests/test_index.py --offline` | skip the live-URL checks |
| `--include-stubs` (both builds) | include the authored national stubs (off by default) |

`tools/fetchcache.py` caches upstream `collection.json` bodies in `.cache/`
(gitignored) and revalidates with `If-None-Match` / `If-Modified-Since`. A warm
build costs 80 cheap `304 Not Modified` round-trips and about 2 seconds.

`build_groups.py` reads collection titles from local clones of the upstream
repos when it finds them — it looks beside this repo, in a sibling `repos/`
directory, and at `$STL_CATALOG_REPOS` — and falls back to HTTP otherwise.

## Changing the taxonomy

Edit `GROUP_MAP` in `tools/groups.py`, then rerun the four commands above. That
dict drives the root catalog, the group catalogs, `index.json`, and the tests;
nothing else encodes the taxonomy.

To move a collection between groups, move its entry. To add a group, add a key.
To add an upstream collection, add `{"source", "upstream_group", "id"}` — the
tests will tell you if its slug collides with one already in use.

Two upstream slugs appear in both catalogs, so their index ids are qualified
with an explicit `index_id`: `zip-codes`, `streets`, and `zoning` from the
county become `stlouis-county-zip-codes`, `stlouis-county-streets`, and
`stlouis-county-zoning`. The consuming app keys datasets by index id, so these
must stay globally unique — `test_index_ids_are_globally_unique` checks it.

## Consumer contract

The app makes **one** request — `${CATALOG_BASE}/index.json` — and builds its
whole home page and sidebar from the response
(`956maps/src/utils/saCatalogIndex.js` → `saHome.js::hydrateFromIndex`).

Top level: `id`, `title`, `collection_count`, `row_count`, `updated`,
`subcatalogs[]`, `collections[]`.

`subcatalogs[]` supplies each group's `id`, `title`, `href`, `description`.
Groups appear in the order they are listed.

`collections[]` entries are skipped unless they have **both** `id` and `href`.
Beyond those, the app reads `subcatalog`, `subcatalog_title`, `title`, `lead`,
`description`, `keywords`, `spatial`, `format`, `media_type`, `raster`, `crs`,
`rows`, `bytes`, `data`, `thumbnail`, and `updated`. `producer`, `license`,
`bbox`, `source_catalog`, and `upstream_id` round out the record for other
consumers.

### F6 — every group must physically exist at its path

The home page derives each category link as:

```js
const groupUrl = `${base}/${subId}/catalog.json`;
```

It builds that URL by **string concatenation from the group id**. It never
looks for a link. So every group id in `index.json` **must** have a real file
at `catalog/<group>/catalog.json` in this product, or clicking that category
404s. This is why 314maps still ships ten group catalogs despite holding no
data: the groups are the one piece of structure that cannot be delegated
upstream.

`tests/test_index.py::test_every_group_catalog_exists_locally` guards it.

### Absolute vs. relative URLs

`hydrateFromIndex`'s `resolveRel` passes anything matching `^https?://`
straight through and prefixes everything else with the catalog base. That is
what makes a thin catalog possible:

- **Relative**, resolved inside this product: root `child` links, group
  `root`/`parent` links, `subcatalogs[].href`.
- **Absolute**, pointing upstream: group `child` links, and every
  `collections[].href`, `.data`, and `.thumbnail`.

### Description cleanup

The upstream generators append a trailing blurb to some descriptions —
"Explore it in the St. Louis data browser…", "Query any file directly with
DuckDB…". 314maps has its own browser, so `build_index.py` strips those
patterns before writing `index.json`, and
`test_index_descriptions_have_no_browser_boilerplate` checks none survive.

## National stubs — authored here, data hosted elsewhere

Metadata-only national collections (Census ACS, CDC PLACES, FEMA NFHL for
Missouri, FEMA National Risk Index, USA Structures for Missouri, FEMA disaster
declarations) are listed in `NATIONAL_STUBS` in `tools/groups.py`. All six are
now authored.

The conformance spike settled their format: a stub is a **`collection.json`
authored in this product** whose `data`-role assets are absolute URLs into the
catalog that hosts the bytes — not a bare `child` link to a remote
`collection.json`. The worked example is
`catalog/environment-and-risk/fema-nfhl-mo/`, FEMA's flood zones for Missouri,
with the data at `parquetry.geomermaids.com`. It validates: the only finding it
adds to the catalog is `PTL-VIZ-001`, the missing thumbnail, and
`rashid check --data` verifies every remote `file:size` and `file:checksum`
over HTTP range requests. The other five follow the same shape — one, two
(`fema-nri`, `census-acs-national`) are single national files rather than a
state partition, and `fema-disaster-declarations` is non-spatial by design
(no `geometry` column in its `data` asset; join by FIPS code instead). The
reasoning, the rules for authoring one, and the findings that stay are in
[AGENTS.md § National stubs](AGENTS.md#national-stubs).

Being metadata-only is not optional for them: 314maps stays thin. A stub's data
assets are remote by definition, and no bytes land here.

`include_stubs` still defaults to `False` everywhere. All six stubs are wired
into `GROUP_MAP` behind that flag, so the committed `catalog/` is built without
it — the group catalogs and `index.json` carry 81 collections, not 87. It
stays off until this catalog is published, because a stub's `index.json`
`href` points into 314maps' own published base and that base does not exist
yet.

## Publishing

Not wired up yet. This repository currently generates the catalog only; it has
no GitHub remote and no publish step. Once there is one, `catalog/` syncs 1:1
to `s3://tge-labs/314maps` on Source Cooperative.
