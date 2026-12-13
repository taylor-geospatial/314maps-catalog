# 314maps-catalog

Generator for the **314maps thin root catalog** — the STAC catalog that the
[314maps](https://research.taylorgeospatial.org/314maps/) web app loads on startup.

Published to `https://data.source.coop/tge-labs/314maps`.

## What this is

314maps is a browsable front door to St. Louis regional open data. It presents
95 collections in ten topic groups, spanning two published Portolan catalogs
and national federal mirrors.

It is a **thin** catalog. It carries metadata only — **zero data bytes**. Every
collection's *bytes* physically live in an upstream catalog, and 314maps points
at them by absolute URL:

| Upstream | Collections | Published base |
| --- | --- | --- |
| City of St. Louis Open Data (Cloud-Native Mirror) | 76 | `https://data.source.coop/tge-labs/st-louis-open-data-mirror` |
| St. Louis County Open Data (Cloud-Native Mirror) | 13 | `https://data.source.coop/tge-labs/st-louis-county-open-data-mirror` |
| National federal mirrors (authored here as stubs) | 6 | the host's own catalog, e.g. `https://parquetry.geomermaids.com/nfhl/` |

The *metadata* of all 95, on the other hand, is nested inside this product, one
`collection.json` per collection — see
[Nested collection projections](#nested-collection-projections). That is what
gives every dataset a page the app can open.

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
- `catalog/<group>/<index_id>/collection.json` — a metadata-only collection:
  either the projection of an upstream collection (generated, 89 of them) or a
  hand-authored national stub (6), optionally with its own `README.md` and
  `AGENTS.md`

No `.parquet`, `.pmtiles`, `.tif`, or thumbnail ever lands here. If a dataset
needs bytes, it belongs in the city catalog, the county catalog, or a new
upstream catalog of its own — not in this product.
`tests/test_index.py::test_catalog_holds_no_data_bytes` enforces this. The
whole published tree is about 2.6 MB: roughly 1.6 MB of JSON and 1.1 MB of
mirrored/generated Markdown documentation.

## Layout

```
catalog/
  catalog.json                  root; relative child links to the ten groups
  index.json                    generated manifest the app actually fetches
  README.md  AGENTS.md          published docs
  <group>/<index_id>/collection.json
                                one per collection: a generated projection of
                                an upstream collection, or a national stub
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
  build_collections.py          emits <group>/<index_id>/collection.json, the
                                nested metadata-only projections
  build_groups.py               emits catalog.json + the ten group catalogs
  build_index.py                emits index.json (fetches ~90 upstream docs)
  fetchcache.py                 conditional-GET JSON fetcher, caches in .cache/
tests/
  test_index.py                 taxonomy, F6, consumer contract, live URLs
```

## How to regenerate

```bash
python3 tools/groups.py             # print the taxonomy, validate it
python3 tools/build_collections.py  # catalog/<group>/<index_id>/collection.json
python3 tools/build_groups.py       # catalog/catalog.json + catalog/<group>/catalog.json
python3 tools/build_index.py        # catalog/index.json  (~95 HTTP fetches, cached)
python3 tests/test_index.py --offline   # everything except the live-URL checks
# ... publish ...                       # see Publishing, below
python3 tests/test_index.py         # all checks, including every URL returns 200
```

Order matters twice over:

- `build_groups.py` links each group's children at the nested copies, so
  `build_collections.py` has to have written them (the tests catch a missing
  one; `build_groups.py` itself does not).
- `build_index.py` reads each group's title and description out of the group
  `catalog.json` on disk, and refuses to run if one is missing.

And the live-URL checks come **after** publishing: `collections[].href` and
every group `child` link now point into this product's own published base, so
they only answer 200 once `catalog/` is on Source Cooperative. Run
`tests/test_index.py --offline` before the upload — it proves every nested href
has a local file behind it — and the full suite after.

Requirements: Python 3.12+, `httpx` (builds), `requests` + `pytest` (tests).

Useful flags:

| Flag | Effect |
| --- | --- |
| `--refresh` (all three builds) | ignore `.cache/`, re-download every upstream doc |
| `--no-cache` (`build_collections.py`, `build_index.py`) | neither read nor write `.cache/` |
| `--concurrency N` (`build_collections.py`, `build_index.py`) | parallel upstream fetches (default 6) |
| `build_groups.py --offline` | read titles from local clones only, no network |
| `tests/test_index.py --offline` | skip the live-URL checks |
| `314MAPS_SKIP_NETWORK=1` | the same, under pytest |
| `--include-stubs` / `--no-include-stubs` (both catalog builds) | include the national stubs (**on** since 2026-12-12) |

`tools/fetchcache.py` caches upstream `collection.json` bodies in `.cache/`
(gitignored) and revalidates with `If-None-Match` / `If-Modified-Since`. A warm
build costs ~95 cheap `304 Not Modified` round-trips and about 2 seconds.

`build_groups.py` reads collection titles from local clones of the upstream
repos when it finds them — it looks beside this repo, in a sibling `repos/`
directory, and at `$STL_CATALOG_REPOS` — and falls back to HTTP otherwise.

## Changing the taxonomy

Edit `GROUP_MAP` in `tools/groups.py`, then rerun the commands above. That dict
drives the root catalog, the group catalogs, the nested collection
projections, `index.json`, and the tests; nothing else encodes the taxonomy.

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

### F6 again, for datasets — every collection must exist at its path too

The app does the same thing one level down, and for every internal dataset
link it emits. `src/data/saAgentQuestions.js`:

```js
return `/${subcatalog}/${datasetId}/collection.json`;
```

`scripts/generate-seo.mjs` builds the prerendered dataset pages' "interactive
map" links the same way (`${SITE_URL}/#/${col.subcatalog}/${col.id}/collection.json`),
and so do the hardcoded report links in `src/utils/saReportEnrich.js`. The
router is in hash mode under `/314maps/`, and `fromBrowserPath` resolves the
hash path against `catalogUrl`, so every one of those routes fetches

```
https://data.source.coop/tge-labs/314maps/<group>/<index_id>/collection.json
```

On top of that, `store/index.js::isExternalUrl` calls any URL that is not
path-nested under `catalogUrl` **external** — and `toBrowserPath` asks it with
the `allowedDomains` whitelist *disabled*, so listing `data.source.coop` does
not help. With `allowExternalAccess: false`, `BrowseMixin.browse` refuses to
fetch such a URL and `Browse.vue` shows "Accessing external catalogs is not
allowed!".

Those are the two halves of one requirement: a collection needs a real
`collection.json` **nested at `<group>/<index_id>/` inside this product**, or
it has no page at all. That is what
[Nested collection projections](#nested-collection-projections) provides, and
`tests/test_index.py::test_every_mapped_collection_exists_locally` guards it.

### Absolute vs. relative URLs

`hydrateFromIndex`'s `resolveRel` passes anything matching `^https?://`
straight through and prefixes everything else with the catalog base. That is
what makes a thin catalog possible:

- **Relative**, resolved inside this product: root `child` links, group
  `root`/`parent` links, every nested collection's `root`/`parent` links,
  `subcatalogs[].href`.
- **Absolute, into this product's own base**: group `child` links, every
  nested collection's `self` link, and `collections[].href`. These have to be
  nested under `catalogUrl` or the app blocks them.
- **Absolute, pointing upstream**: every asset href in a nested collection,
  its `canonical`/`describedby`/`agents`/`license`/`via` links, and
  `collections[].data` / `.thumbnail`. This is where the bytes are.

### Description cleanup

The upstream generators append a trailing blurb to some descriptions —
"Explore it in the St. Louis data browser…", "Query any file directly with
DuckDB…". 314maps has its own browser, so `build_index.py` strips those
patterns before writing `index.json`, and
`test_index_descriptions_have_no_browser_boilerplate` checks none survive.

## Nested collection projections

`tools/build_collections.py` writes one `collection.json` per mapped
city/county collection at `catalog/<group>/<index_id>/collection.json` — a
**metadata-only projection** of the upstream record. The thin-catalog rule is
untouched: ~15 KB of JSON moves, the bytes never do.

Why it exists is [F6 for datasets](#f6-again-for-datasets--every-collection-must-exist-at-its-path-too):
the app can only open a STAC document nested under its own `catalogUrl`, and
every dataset link it emits resolves to that exact path. The national stubs
have always lived there and have always worked; the projections give the other
89 collections the same shape. Nothing in the app had to change.

What the transform does:

| Field | Becomes |
| --- | --- |
| every asset href — parquet, pmtiles, each style, thumbnail, `source-*` downloads, `alternate` `s3://` | the **absolute upstream URL**, resolved with `urljoin` against the upstream `collection.json`'s own URL |
| `self` | this nested copy's URL under the 314maps base |
| `root` / `parent` | relative (`../../catalog.json`, `../catalog.json`) |
| `canonical` | the upstream `collection.json` — it *is* the canonical record, and this is the Portolan mirror pattern (`PTL-PRO-002`) |
| `describedby` / `agents` / `license` / `via` / `pmtiles` / `related` | kept, absolutized to upstream |
| `id` | `<group>/<index_id>`, matching the stubs and the path the file sits at |
| everything else — `title`, `description`, `extent`, `keywords`, `providers`, `table:columns`, `updated`, … | verbatim from upstream |

Nothing is stamped with the build time, so the output is byte-reproducible: a
rebuild against an unchanged upstream writes identical bytes.

A projection is **not** hand-editable. To change one, change the upstream
catalog and rebuild — the `canonical` link says where that is.

### The upstream README and AGENTS are mirrored, with a provenance note

`tools/build_collections.py` fetches the upstream `README.md` / `AGENTS.md`
(via the upstream collection.json's own `describedby`/`agents` links) and
writes them beside each projection, with every clearly-relative Markdown link
or image (`./x`, `../x`, a bare relative filename) rewritten to an absolute
upstream URL — an absolute link, an anchor, or anything inside a fenced code
block is left untouched. A deterministic one-line provenance blockquote is
inserted right after the title: `> Mirrored from the [<City of St. Louis|St.
Louis County> catalog](<upstream collection.json URL>) — canonical source.`
The projection's own `describedby`/`agents` links then point at the local
copy, relatively (`./README.md`, `./AGENTS.md`) — the house style the
national stubs already used. This was a 178-file, 89-collection mitigation of
the trade-off this section used to describe (one `README.md` + `AGENTS.md`
mirrored per projection, re-fetched and re-transformed on every rebuild — no
files hand-maintained here, no DuckDB examples that could drift from the
source).

Measured with `portolan` 0.10.0 / `rashid` 0.5.2 on 2026-12-12
(`rashid check catalog --schema --data-scope local --no-live`), mirroring the
docs took the catalog from **419 errors / 76 warnings / 3 info** (every
`PTL-FIL-001`/`002`/`003` finding, one `PTL-SCH-001` per collection missing an
`agents` link, plus the findings below) to **13 errors / 76 warnings / 3
info**:

| Finding | Severity | Before → after | Why it remains (or doesn't) |
| --- | --- | --- | --- |
| `PTL-FIL-001` directory is missing README.md / AGENTS.md | error | 198 → 0 | **Fixed.** Mirrored per projection. |
| `PTL-FIL-002` / `PTL-FIL-003` `agents`/`describedby` href must be a relative path | error | 99 / 99 → 0 / 0 | **Fixed.** Both now point at the local mirror. |
| `PTL-SCH-001` profile schema: no entry has `rel: agents` | error | 10 → 0 | **Fixed**, as a side effect: the schema's `anyOf` is satisfied once every projection carries its own `agents` link. |
| `PTL-VIZ-001` no thumbnail asset | error | 13 → 0 | **Fixed.** The 7 projections (`building-permits`, `building-inspections`, `housing-conservation-inspections`, `vacant-buildings`, `transit-routes`, `transit-stops`, `demolition-permits`) now publish a thumbnail upstream in the city mirror, and the 6 national stubs each carry a St. Louis-region thumbnail generated by `tools/make_stub_thumbnails.py` and uploaded to this product's own publish base. |
| `PTL-DAT-020` `table:columns` entries carry no description | warning | 58 → 58 | **Upstream's** column docs, unchanged. |
| `PTL-AST-003` asset has no `file:size` / `file:checksum` | warning | 18 → 18 | **Upstream's.** The nine Overture `*-tiles` assets, unchanged. |
| `PTL-VIZ-004` large vector asset with no visual derivative | info | 2 → 2 | **Upstream's**, unchanged; unrelated to the docs. |
| `PTL-EXT-002` extension not pinned by the registry | info | 1 → 1 | **Upstream's.** `stlouis-gazetteer`'s STAC gazetteer extension, unchanged. |

`PTL-CNF-002` (13, the county's then-v0.2.0 schema declaration) is gone
already, independent of this change — fixed upstream and re-synced in an
earlier rebuild (see git history, "Refresh projections after county v0.3.0
bump").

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

`include_stubs` defaults to **`True`** since 2026-12-12, when this catalog was
published: a stub's `index.json` `href` points into 314maps' own base, and that
base is now live. All 95 collections — 89 projections plus the 6 stubs — are in
the group catalogs and `index.json`.

The one thing a stub still has that a projection does not is its own
`README.md` and `AGENTS.md`, written here, with a DuckDB query scoped to this
region. A stub is *authored*; a projection is *generated*. `build_collections.py`
never touches a stub directory.

## Publishing

`catalog/` syncs 1:1 to `s3://tge-labs/314maps/` on Source Cooperative. Upload
by content type — the whole tree is a few hundred small files — and **never**
delete remote:

```bash
export AWS_DEFAULT_REGION=us-west-2 AWS_REGION=us-west-2
export AWS_ENDPOINT_URL_S3=https://data.source.coop
export AWS_ENDPOINT_URL_STS=https://data.source.coop/.sts
export AWS_ROLE_ARN=arn:aws:iam::tge-labs--rails-publishing:role/FullAccess
export AWS_WEB_IDENTITY_TOKEN_FILE=$HOME/.config/source-coop/rails-publishing.key
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN

aws s3 cp --recursive catalog/ s3://tge-labs/314maps/ \
  --exclude '*' --include '*.json' --content-type application/json
aws s3 cp --recursive catalog/ s3://tge-labs/314maps/ \
  --exclude '*' --include '*.md' --content-type text/markdown
```

Publish between the offline and the live test runs — see
[How to regenerate](#how-to-regenerate).
