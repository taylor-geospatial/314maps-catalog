# AGENTS.md — `314maps-catalog`

Repository guide for agents working on the 314maps thin root catalog. Read
[README.md](README.md) first for what the product is; this file is the rules.

## The one rule that matters

**This catalog holds zero data bytes.** It is a thin index over catalogs that
hold the real data. If a task seems to call for adding a parquet file, a
pmtiles file, a GeoTIFF, or a thumbnail to `catalog/`, the task is wrong or it
belongs in an upstream catalog. Stop and say so.

Permitted under `catalog/`: `catalog.json`, `<group>/catalog.json`,
`index.json`, `README.md`, `AGENTS.md`, and metadata-only collections at
`<group>/<index_id>/collection.json` — either a generated projection of an
upstream collection (see
[Nested collection projections](#nested-collection-projections)) or a
hand-authored national stub, which also carries its own `README.md` and
`AGENTS.md` (see [National stubs](#national-stubs)). Nothing else.

Metadata is not bytes: 95 `collection.json` files plus their mirrored or
generated `README.md`/`AGENTS.md` total about 2.6 MB, and no `.parquet`,
`.pmtiles`, `.tif` or image ever lands here.

## Single source of truth

`tools/groups.py` holds `GROUP_MAP`. It drives the root catalog, the ten group
catalogs, the 89 nested collection projections, `index.json`, and the tests.
Never hand-edit a generated file under `catalog/` — edit `GROUP_MAP` and
rebuild, or fix the upstream catalog a projection is derived from. Everything
in `catalog/` is generated output except `catalog/README.md`,
`catalog/AGENTS.md`, and the six national stub directories.

Each collection entry is `{source, upstream_group, id}`, plus `index_id` when
the slug needs qualifying. `source` names an entry in `SOURCES`;
`upstream_group`/`id` are the group directory and collection directory inside
that upstream catalog.

Upstream catalogs set a collection's STAC `id` to `"<group>/<slug>"` (e.g.
`"urban-planning/zoning"`). That is not usable as an index entry id. Index ids
come from the slug in `GROUP_MAP`, never copied from upstream metadata.

## Workflow

```bash
python3 tools/groups.py             # validate + print the taxonomy
python3 tools/build_collections.py  # the 89 nested projections
python3 tools/build_groups.py       # root + ten group catalogs
python3 tools/build_index.py        # index.json (~95 upstream fetches, cached)
python3 tests/test_index.py --offline   # everything but the live-URL checks
#   ... publish (see README.md, "Publishing") ...
python3 tests/test_index.py         # everything, incl. the live URL checks
```

Order is load-bearing in both directions:

- `build_groups.py` links each group's children at the nested copies, and
  `build_index.py` points `collections[].href` at them, so
  `build_collections.py` runs first. Neither of them checks; the tests do.
- `build_index.py` reads each group's title and description off disk, so never
  run it without `build_groups.py` first.
- The live-URL checks run **after** publishing. `collections[].href`, every
  group `child` link and every nested `self` link are URLs in this product's
  own published base; they answer 200 only once `catalog/` is uploaded. Use
  `--offline` (or `314MAPS_SKIP_NETWORK=1` under pytest) before the upload —
  `test_every_mapped_collection_exists_locally` is what makes that safe — and
  the full suite after.

## Hard constraints to preserve

- **F6.** The web app derives category links as
  `${CATALOG_BASE}/${group}/catalog.json` by string concatenation from the
  group id in `index.json`. Every group id must therefore have a real file at
  `catalog/<group>/catalog.json` *in this product*. Never satisfy a group with
  an `index.json` entry alone, and never point a group at an upstream URL.
- **F6 for datasets.** The app does the same one level down —
  `` `/${subcatalog}/${datasetId}/collection.json` `` in
  `src/data/saAgentQuestions.js`, the same shape in the prerendered SEO pages
  and the hardcoded report links — and `store/index.js::isExternalUrl` refuses
  any URL that is not path-nested under `catalogUrl`, asked with the
  `allowedDomains` whitelist *disabled*. So every mapped collection needs a
  real `collection.json` at `catalog/<group>/<index_id>/collection.json` *in
  this product*. A collection represented only by an absolute link into the
  upstream mirror has no page: the route 404s and the index-driven card is
  blocked as external. Never "fix" that in the app.
- **Three URL classes, not two.** (1) Relative, resolved inside this product:
  root `child` links, group and nested-collection `root`/`parent` links,
  `subcatalogs[].href`. (2) Absolute into *this* product's base: group `child`
  links, every nested collection's `self` link, `collections[].href` — these
  must be nested under `catalogUrl` or the app blocks them. (3) Absolute
  upstream: every asset href, a nested collection's
  `canonical`/`describedby`/`agents`/`license`/`via` links, and
  `collections[].data`/`.thumbnail` — this is where the bytes are. The app's
  `resolveRel` passes absolutes through and prefixes relatives with the
  catalog base; all three behaviours are load-bearing.
- **Globally unique index ids.** The app keys datasets by `collections[].id`.
  City and county both ship `zip-codes`, `streets`, and `zoning`; the county's
  are qualified as `stlouis-county-*` via `index_id`. Any new collision needs
  the same treatment.
- **Every upstream collection mapped exactly once.** All 76 city + 13 county
  collections appear in exactly one group. Disk is truth — the tests compare
  `GROUP_MAP` against the local clones, not against any written list.
- **STAC 1.1.0 + Portolan v0.3.0.** Keep `stac_version` and the
  `stac_extensions` entry on every emitted catalog.
- **Verbatim ports.** `extract_lead`, `extract_crs`, `is_cog_asset`,
  `is_spatial_collection`, and `strip_markdown` in `tools/build_index.py` are
  carried over unchanged from `956maps-catalog/tools/build_index.py`. Keep them
  that way so this index stays comparable with the 956maps contract. Changes
  belong in the 314maps-specific helpers beside them.

## Taxonomy notes

Ten groups. The brief specified eight; `civic-and-boundaries` held 32 of the
80 collections, so two groups were split out of it under the brief's explicit
latitude — `economy-and-business` (licenses, incentive districts, Overture
places) and `community-and-culture` (schools, parks, historic resources,
neighborhood organizations). The original eight group ids are unchanged, so no
group path moved.

Judgement calls worth knowing before you rebalance again:

- `overture-addresses` and `overture-buildings` sit in `property-and-land`
  rather than `civic-and-boundaries` — they describe the built environment on
  parcels.
- `animal-bites` sits in `people-and-equity` with `cdc-places`, as public
  health rather than civic administration.
- `lead-service-lines` sits in `services-and-infrastructure`, as water
  infrastructure rather than health.
- County `zoning` sits in `property-and-land` beside city `zoning`, not in
  `civic-and-boundaries`, so the two jurisdictions' zoning is in one place.
- `building-inspections` and `housing-conservation-inspections` sit in
  `housing-and-permits`, which is where `DATASET_SUBCATALOGS` in the app's
  `src/data/saAgentQuestions.js` already assigned them. When a pending id is
  in that map, follow it — the app ships hardcoded routes built from it, and a
  disagreement means a dead link.
- `vacant-buildings` sits in `vacancy-and-blight`. It is *not* in the app's
  pending-id map, so this is a judgement call: the Building Division's
  vacant-building register is an inventory of vacant structures, which is that
  group's subject, rather than a permit or inspection trail.
- `msd-cso-areas` sits in `environment-and-risk`, per the app's pending-id
  map. It is one row — the approximate extent of the MSD combined sewer
  service area.

## The city/county split

St. Louis City is **not** in St. Louis County. They separated in 1876 and are
independent jurisdictions with separate governments and separate open data
portals. 314maps browses both together; that is its reason to exist. Never
describe county data as city data or vice versa.

The two upstreams overlap in exactly one place: the county's street centerline
file covers the whole metropolitan core and includes about 15,000 segments
inside the city. It is mirrored as published rather than clipped, which is why
`streets` and `stlouis-county-streets` both exist and neither is redundant.

## Upstream metadata gaps (do not "fix" locally)

- 57 of the 68 city collections expose no machine-readable CRS — their
  geometry column description says "WGS84" in prose rather than `EPSG:4326`,
  and no `proj:code`/`proj:epsg` is set. `extract_crs` correctly returns
  `null`, and the app simply omits the CRS. The fix belongs in
  `portolan-catalog-stlouis`, not here.
- `environment/msd-cso-areas` in the city mirror declares a `thumbnail` asset
  (`./msd-cso-areas.thumb.jpg`, `file:size` 9229) that the bucket 404s. The
  projection and `index.json` mirror the declaration faithfully, so the
  314maps card shows a broken thumbnail until the city mirror publishes the
  image. `tests/test_index.py::KNOWN_UPSTREAM_404` keeps the live check honest
  about it; delete the entry when upstream fixes it. Do not special-case the
  URL in `build_index.py`.
- The boilerplate-stripping regexes in `build_index.py` currently match
  nothing: no published collection description carries the trailing browser
  blurb today, though the root catalogs do. They are kept as a defensive
  guard, because the upstream generators do emit that text.

## Nested collection projections

`tools/build_collections.py` writes `catalog/<group>/<index_id>/collection.json`
for every `source` of `city` or `county` in `GROUP_MAP`: a metadata-only
**projection** of the upstream record, ~15 KB each, 89 of them. It exists
because of *F6 for datasets* above — without it the app has no page for a
city or county dataset at all.

Rules for working on it:

1. **Never hand-edit a projection.** It is generated. To change one, change
   the upstream catalog and rebuild; the `canonical` link says which document
   that is.
2. **Every href that is not `self`/`root`/`parent` ends up absolute upstream.**
   The absolutizer walks the whole document and resolves any relative `href`
   with `urljoin` against the upstream `collection.json`'s own URL — assets,
   `alternate` blocks, style assets, `source-*` downloads, the thumbnail,
   links. An href that already carries a scheme (`https:`, `s3:`) is passed
   through untouched. `test_nested_collection_asset_hrefs_are_absolute` and
   `test_nested_collection_links_are_absolute_except_structure` enforce it. A
   relative asset href here would resolve against the 314maps base, where the
   file does not exist.
3. **`self` must be this nested copy's own URL.** The app's
   `normalizeCatalogUrl` reloads when a document's reported `self` path
   differs from the path it was fetched from, so an upstream `self` left in
   place would bounce the page. The six national stubs were given a `self`
   link at the same time, for the same reason.
4. **`canonical` points at the upstream `collection.json`.** The upstream
   record *is* the canonical one (`PTL-PRO-002`); this file is a mirror's
   projection of it. `test_nested_collections_have_canonical_link` requires
   exactly one, and for a projection it must equal `G.collection_url(entry)`.
5. **`id` is `<group>/<index_id>`**, matching the national stubs and the path
   the file sits at. `index.json` keeps the upstream value in `upstream_id`.
6. **`index.json` metadata still comes from upstream.** `build_index.py`
   fetches the upstream document, not the projection — same bytes, one fewer
   round trip through this product, and `data`/`thumbnail` keep resolving
   against the upstream path. Only `href` changed.
7. **Output stays byte-reproducible.** Nothing carries a build timestamp.
   `python3 tools/build_collections.py` twice over an unchanged upstream must
   leave `git status` clean — that is how a real upstream change is told apart
   from build noise.

### The upstream README and AGENTS are mirrored, with a provenance note

This used to be an open decision to absolutize `describedby`/`agents` to the
upstream `README.md`/`AGENTS.md` instead of copying them, accepting
`PTL-FIL-001/002/003` as the cost. It is settled now: `tools/build_collections.py`
fetches both files (via the upstream collection.json's own
`describedby`/`agents` links), rewrites every clearly-relative Markdown link
or image against the upstream collection's URL (absolute links, anchors, and
anything inside a fenced code block are left alone), stamps a deterministic
one-line provenance blockquote right after the title, and writes the result
beside the projection. `describedby`/`agents` then point at the local copy,
relatively (`./README.md`, `./AGENTS.md`) — the house style the national
stubs already used. Nothing is hand-maintained: a rebuild re-fetches and
re-transforms both files every time, so they can never drift from upstream.

Never hand-edit a mirrored `README.md`/`AGENTS.md` for the same reason you
never hand-edit a projection: change the upstream file and rebuild.

### Findings the projections add, and why they stay

Measured with `portolan` 0.10.0 / `rashid` 0.5.2 on 2026-12-12,
`rashid check catalog --schema --data-scope local --no-live`: **56 errors / 0
warnings** before the projections existed, **419 errors / 76 warnings / 3
info** with projections but no mirrored docs, **13 errors / 76 warnings / 3
info** after mirroring the docs (this change). Mirroring the docs cleared
every `PTL-FIL-001/002/003` finding and, as a side effect, every
`PTL-SCH-001` (the profile schema's `agents`-link requirement). Everything
left is inherited upstream metadata; no new rule *class* comes from the
transform itself.

| Finding | Severity | With projections, before docs mirrored → after | Status |
| --- | --- | --- | --- |
| `PTL-FIL-001` directory missing README.md / AGENTS.md | error | 198 → 0 | **Fixed.** Mirrored per projection. |
| `PTL-FIL-002`/`003` `agents`/`describedby` href must be relative | error | 99 / 99 → 0 / 0 | **Fixed.** Point at the local mirror. |
| `PTL-SCH-001` no entry has `rel: agents` | error | 10 → 0 | **Fixed**, as a side effect of mirroring. |
| `PTL-VIZ-001` no thumbnail asset | error | 13 → 0 | **Fixed**, as of the stub-thumbnails change: the 7 projections (`building-permits`, `building-inspections`, `housing-conservation-inspections`, `vacant-buildings`, `transit-routes`, `transit-stops`, `demolition-permits`) now publish a thumbnail upstream in the city mirror, and the 6 national stubs each carry a St. Louis-region thumbnail rendered by `tools/make_stub_thumbnails.py` and uploaded to this product's own publish base (see [National stubs § Thumbnail](#rules-for-authoring-one)). |
| `PTL-DAT-020` `table:columns` entries carry no description | warning | 58 → 58 | **Upstream's** column docs, unchanged. |
| `PTL-AST-003` asset has no `file:size`/`file:checksum` | warning | 18 → 18 | **Upstream's.** The nine Overture `*-tiles` assets, unchanged. |
| `PTL-VIZ-004` large vector asset with no visual derivative | info | 2 → 2 | **Upstream's**, unchanged; unrelated to the docs. |
| `PTL-EXT-002` extension not pinned by the registry | info | 1 → 1 | **Upstream's.** `stlouis-gazetteer`'s gazetteer extension, unchanged. |

`PTL-CNF-002` (the county's then-v0.2.0 schema declaration, 13 findings) is
gone already, independent of this change — fixed upstream and re-synced in an
earlier rebuild ("Refresh projections after county v0.3.0 bump").

## National stubs

A **stub** is a collection authored in this product whose data lives in
somebody else's catalog. `catalog/environment-and-risk/fema-nfhl-mo/` is the
worked example: FEMA's National Flood Hazard Layer for Missouri, with every
`data`-role asset an absolute `https://` URL into
`parquetry.geomermaids.com`. Stubs are listed in `NATIONAL_STUBS` in
`tools/groups.py`. `--include-stubs` defaults to **on** since 2026-12-12, when
this catalog was published — see
[Before turning stubs on](#before-turning-stubs-on) for the conditions that
had to hold first.

A stub is the hand-authored sibling of a
[nested collection projection](#nested-collection-projections): same path,
same `self`/`root`/`parent`/`canonical` shape, same metadata-only rule. The
difference is that a stub has no upstream STAC record to project, so its
title, extent, row count and asset selection are decisions made here — and it
carries its own `README.md` and `AGENTS.md`.

### Decision: author a stub, do not link out

A stub collection whose `data` asset is a remote absolute URL **conforms**.
Measured with `portolan` 0.10.0 / `rashid` 0.5.2 on 2026-12-12, the stub adds
exactly **one** error to the catalog — `PTL-VIZ-001`, the missing thumbnail —
and nothing else. The metadata, structural, Portolan-profile-schema and
extension passes are clean, and `rashid check --data` reads the remote bytes
over HTTP range requests and confirms every `file:size` and `file:checksum`
in 6.4 s. `PTL-AST-003` is explicit that this shape is intended: "a catalog
that describes data it does not host cannot checksum bytes it never touches",
so a missing `file:size`/`file:checksum` is a warning, not an error — and here
they are not even missing, because the upstream publishes them and the stub
mirrors them.

The rejected alternative was a group `catalog.json` carrying a plain
`rel: child` link to the upstream `collection.json` URL, with no stub file at
all. It is cheaper, and the index builder already handles remote collections
(`build_index.py` fetches each child over HTTP whatever host it is on), but it
loses on the app contract:

- **`collections[].data` comes out wrong.** `build_index.py` picks
  `assets["data"]`, falling back to the first asset whose roles contain
  `data`. The upstream NFHL collection is partitioned and keys its assets
  `data-<dfirm_id>`, 2,510 of them covering the whole United States. The
  fallback would hand the app `data-02090c` — an *Alaska* delivery — as the
  data file for a St. Louis product. A stub names one asset `data` and settles
  it.
- **Nothing would be scoped to Missouri.** `title`, `description`, `bbox`,
  `rows` and `keywords` would all be the national collection's: a 97.8-million
  row dataset with a `[-158.9, 17.9, -65.2, 64.9]` bbox on an Environment &
  Risk card. The stub declares Missouri — 3,529,407 rows, the state bbox —
  and says in its description which five deliveries it enumerates.
- **A 1.9 MB `collection.json` on every build.** The upstream collection is
  1,864,550 bytes because it lists 2,510 assets. `build_index.py` would fetch
  and parse it on every run. The stub is 15 KB.
- **No place for 314maps' own words.** A stub carries a `README.md` and an
  `AGENTS.md` with a DuckDB query scoped to this region. A bare child link
  carries nothing, and `PTL-FIL-001` wants those files beside every collection
  anyway.

So: **author the stub**. Linking out stays the right answer only for an
upstream collection that is already single-file, already scoped to this
region, and already named `data` — none of the six `NATIONAL_STUBS` are.

### Rules for authoring one

1. **Mirror, never recompute.** Copy `file:size`, `file:checksum`, `updated`,
   `checked`, `table:columns`, `providers`, `license`, `attribution` and
   `version` from the upstream `collection.json`. Both values were verified
   independently once (HTTP `Content-Length` and a streamed `sha256sum`) and
   matched; doing that for all of Missouri would mean downloading 1.37 GB of
   data this product does not host. Record the spot check, do not repeat it.
2. **Enumerate only what this region needs.** The FEMA stub lists the 5 of 97
   Missouri deliveries whose footprint touches the St. Louis region, and
   reaches the other 92 through `partition:glob` and the upstream `index`
   asset. Mirroring all 97 would put 97 checksums in this repository that go
   stale whenever FEMA republishes any Missouri county.
3. **Name the primary asset `data`.** `build_index.py` reads it by that exact
   key first. Do not leave it to dict order.
4. **Keep the group child link absolute.** `nested_collection_url()` resolves
   it against `CATALOG_BASE`, so the child link is
   `https://data.source.coop/tge-labs/314maps/<group>/<slug>/collection.json`.
   rashid is equally happy with the absolute and the relative form (both
   measured: 41 errors either way), and absolute keeps one rule instead of
   two. Since the projections landed, *every* collection in the product is
   linked this way, stub and projection alike.
5. **Write the README and AGENTS.** `PTL-FIL-001/002/003` require both files
   and their `rel: describedby` / `rel: agents` links; `PTL-FIL-005` wants the
   README to name the license and the provenance. Put a *run* DuckDB query in
   the AGENTS.md, with its row count and timing.
6. **Provenance links are not optional.** `PTL-PRO-001` needs an HTML
   `rel: via` to the original producer, `PTL-PRO-002` a `rel: canonical` to the
   upstream STAC collection, `PTL-PRO-003` a top-level `updated`. Mirror the
   upstream's `rel: license` too.
7. **Give it a region-framed thumbnail.** `tools/make_stub_thumbnails.py`
   renders a St. Louis-region view of each stub's own data (never the whole
   country) with DuckDB + GeoPandas/matplotlib, reusing the exact access
   pattern documented in the stub's own AGENTS.md, and writes it to
   `--out-dir` (default `build/thumbnails/`, gitignored, **outside**
   `catalog/`) — never into the git-tracked tree, since
   `test_catalog_holds_no_data_bytes` forbids `.jpg`/`.png` there regardless
   of what git tracks. Upload the rendered file directly to
   `s3://tge-labs/314maps/<group>/<id>/thumbnail.jpg`, then add a matching
   `thumbnail` asset entry to the stub's `collection.json` (`file:size` /
   `file:checksum` computed from the rendered file, the same multihash
   `1220<sha256 hex>` format every other thumbnail asset in this catalog
   uses). This clears `PTL-VIZ-001` honestly: the published bucket, not git,
   is what gains the few extra image bytes, and the image is the St. Louis
   view the upstream catalog does not publish.

### Findings that stay, and why

The numbers in this subsection are the stubs-only history, measured before the
nested projections existed. For the catalog's current totals see
[Findings the projections add](#findings-the-projections-add-and-why-they-stay)
above; the five rows below are still the live explanation of the stub
findings themselves.

The table below was measured against the FEMA NFHL stub first; all five
findings recur, one stub at a time, across the other five `NATIONAL_STUBS`
once they were authored (`fema-nri`, `usa-structures-mo`,
`fema-disaster-declarations`, `census-acs-national`, `cdc-places-national`).
Measured with `portolan` 0.10.0 / `rashid` 0.5.2 on 2026-12-12: the committed
catalog (six stubs authored on disk, still unwired — `include_stubs` stays
`False`) goes from 41 errors / 3 warnings before the five new stubs to
**46 errors / 7 warnings** after — exactly one new `PTL-VIZ-001` per stub,
plus one `PTL-DAT-005` each on `fema-nri`, `census-acs-national` and
`cdc-places-national` (all three single-file *national* tables, so rashid's
readable-asset union is the whole country, same shape as the mismatch
below), and one more `PTL-DAT-000` on `usa-structures-mo` (same
`s3.geomermaids.com` host as the FEMA NFHL stub). Nothing else moved.

| Finding | Severity | Status |
| --- | --- | --- |
| `PTL-VIZ-001` no thumbnail asset | error | **Structural.** A thumbnail is an image, and `test_catalog_holds_no_data_bytes` forbids `.png`/`.jpg` under `catalog/`. Pointing at an upstream's remote `thumbnail.png` clears the error (measured, FEMA NFHL), but every one of these images renders the contiguous United States or the whole country, so it would put a national map on a regional card. The honest fix is a region-framed thumbnail in the catalog that hosts the data. |
| `PTL-DAT-005` declared bbox inconsistent with asset union | warning | **Structural.** rashid derives the union from the assets it can read. For the FEMA NFHL stub that is 5 counties plus the national `index` asset, so declaring Missouri always contradicts it. For a single-file *national* stub (`fema-nri`, `census-acs-national`, `cdc-places-national`) the declared bbox is the national extent and the asset union is the same national file read back — the two disagree only at the edges (Puerto Rico, Guam, the Virgin Islands fall in or out of each depending on how rashid samples the file), which is the same honesty trade-off in miniature. Shrinking the declared extent to match rashid's sample exactly would mean the extent is no longer a faithful description of the data. |
| `PTL-DAT-000` listing `partition:glob` failed: no S3 region found | warning | **Structural.** The glob is `s3://parquetry/…` behind the anonymous endpoint `s3.geomermaids.com`, which rashid has no way to learn. Recurs on every stub with a `partition:glob` field (FEMA NFHL, `usa-structures-mo`); the upstream catalogs carry the same warning. |
| `PTL-DAT-006` `index` rows are not spatially ordered | warning | **Upstream's.** `counties.parquet` is not Hilbert-sorted. Describing someone else's data means inheriting their data-pass findings; do not try to fix it here. |
| `PTL-LIV-006` 404 on `./README.md`, `./AGENTS.md` | error | **Not yet published.** Every link in this catalog 404s under `--live` today, the pre-existing ten group catalogs included, because `https://data.source.coop/tge-labs/314maps/` does not exist yet. |

Two gaps the validators do **not** cover, so hold them in your head:

- **`--live` never probes the host that has the data.** It reported
  `PTL-LIV-000 asset probes skipped: no probeable asset hrefs`: rashid skips a
  host outside the publish base, so HTTP Range and CORS on
  `parquetry.geomermaids.com` go unchecked. Verified by hand instead —
  `Accept-Ranges: bytes`, `Access-Control-Allow-Origin: *` — and recorded in
  the stub's AGENTS.md. Re-check it when a stub's host changes.
- **Reachability is only verified by the tests.** `PTL-LNK-002` returns early
  when a catalog has an absolute `child` link it cannot map onto the file tree,
  which is every group catalog in this product. So an unlinked
  `collection.json` sitting under `catalog/` draws no finding from the
  validators. `test_group_catalog_children_point_at_the_nested_copies` closes
  the gap from the other side — it requires every group child link to have a
  real local file behind it — and `build_collections.py` warns about an orphan
  directory that `GROUP_MAP` no longer maps. Neither existed when the stubs
  were first committed.

### Before turning stubs on

*Historical: `--include-stubs` has defaulted to on since 2026-12-12. These
were the three conditions, and how each was settled.*

1. **314maps is published.** A stub's `index.json` `href` points into this
   catalog's own base. **Settled** by publishing `catalog/` to
   `s3://tge-labs/314maps/`, which is also what the nested projections need.
2. **The thumbnail question is answered** — a region-framed image upstream, or
   an accepted `PTL-VIZ-001`. **Settled** by accepting `PTL-VIZ-001`: a
   thumbnail is an image and this catalog holds no images, so the honest fix
   stays with whoever hosts the bytes.
3. **`bytes` is understood by whoever reads the card.** `collections[].bytes`
   is the `data` asset's size (36.7 MB), not the collection's (1.37 GB for
   Missouri). `rows` *is* the whole partition. **Documented** here rather than
   changed in `build_index.py`.

To re-measure the switch without touching the committed `catalog/`:

```bash
python3 tools/build_collections.py --catalog-root /tmp/stubs
python3 tools/build_groups.py --catalog-root /tmp/stubs --no-include-stubs
python3 tools/build_index.py  --catalog-root /tmp/stubs --no-include-stubs
# 89 collections instead of 95; environment-and-risk goes 14 -> 10,
# people-and-equity 9 -> 7. With stubs on:
# fema-nfhl-mo:        crs EPSG:4269, rows 3529407,  thumbnail null
# fema-nri:            crs null,      rows 3232,     thumbnail null
# usa-structures-mo:   crs null,      rows 3684221,  thumbnail null
# fema-disaster-declarations: spatial false, rows 70702, thumbnail null
# census-acs-national: crs EPSG:4326, rows 85184,    thumbnail null
# cdc-places-national: spatial false, rows 83522,    thumbnail null
```

## Style

- No `from __future__ import annotations`.
- `catalog/README.md` and `catalog/AGENTS.md` are Source Cooperative hosting
  documentation: keep them neutral. No repository links, no personal or
  organization branding. Reference only `https://source.coop/tge-labs/314maps`,
  `https://data.source.coop/tge-labs/314maps`, `https://research.taylorgeospatial.org/314maps/`, and the
  upstream catalogs' own Source Cooperative pages.
- Every factual claim in `catalog/**/*.md` must be derivable from the published
  catalogs or a cited source.
