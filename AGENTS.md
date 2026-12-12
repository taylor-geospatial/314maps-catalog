# AGENTS.md — `314maps-catalog`

Repository guide for agents working on the 314maps thin root catalog. Read
[README.md](README.md) first for what the product is; this file is the rules.

## The one rule that matters

**This catalog holds zero data bytes.** It is a thin index over catalogs that
hold the real data. If a task seems to call for adding a parquet file, a
pmtiles file, a GeoTIFF, or a thumbnail to `catalog/`, the task is wrong or it
belongs in an upstream catalog. Stop and say so.

Permitted under `catalog/`: `catalog.json`, `<group>/catalog.json`,
`index.json`, `README.md`, `AGENTS.md`, and metadata-only national stub
collections (`<group>/<slug>/collection.json` + `README.md` + `AGENTS.md`; see
[National stubs](#national-stubs)). Nothing else.

## Single source of truth

`tools/groups.py` holds `GROUP_MAP`. It drives the root catalog, the ten group
catalogs, `index.json`, and the tests. Never hand-edit a generated file under
`catalog/` — edit `GROUP_MAP` and rebuild. Everything in `catalog/` except the
two Markdown files is generated output.

Each collection entry is `{source, upstream_group, id}`, plus `index_id` when
the slug needs qualifying. `source` names an entry in `SOURCES`;
`upstream_group`/`id` are the group directory and collection directory inside
that upstream catalog.

Upstream catalogs set a collection's STAC `id` to `"<group>/<slug>"` (e.g.
`"urban-planning/zoning"`). That is not usable as an index entry id. Index ids
come from the slug in `GROUP_MAP`, never copied from upstream metadata.

## Workflow

```bash
python3 tools/groups.py          # validate + print the taxonomy
python3 tools/build_groups.py    # root + ten group catalogs
python3 tools/build_index.py     # index.json (~80 upstream fetches, cached)
python3 tests/test_index.py      # everything, incl. 239 live URL checks
```

Run all four before committing. `build_index.py` depends on the group catalogs
existing on disk, so never run it without `build_groups.py` first.

## Hard constraints to preserve

- **F6.** The web app derives category links as
  `${CATALOG_BASE}/${group}/catalog.json` by string concatenation from the
  group id in `index.json`. Every group id must therefore have a real file at
  `catalog/<group>/catalog.json` *in this product*. Never satisfy a group with
  an `index.json` entry alone, and never point a group at an upstream URL.
- **Absolute upstream, relative local.** Group `child` links and every
  `collections[].href`/`.data`/`.thumbnail` are absolute upstream URLs. Root
  `child` links, group `root`/`parent` links, and `subcatalogs[].href` stay
  relative. The app's `resolveRel` passes absolutes through and prefixes
  relatives with the catalog base; both behaviours are load-bearing.
- **Globally unique index ids.** The app keys datasets by `collections[].id`.
  City and county both ship `zip-codes`, `streets`, and `zoning`; the county's
  are qualified as `stlouis-county-*` via `index_id`. Any new collision needs
  the same treatment.
- **Every upstream collection mapped exactly once.** All 68 city + 13 county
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
- The boilerplate-stripping regexes in `build_index.py` currently match
  nothing: no published collection description carries the trailing browser
  blurb today, though the root catalogs do. They are kept as a defensive
  guard, because the upstream generators do emit that text.

## National stubs

A **stub** is a collection authored in this product whose data lives in
somebody else's catalog. `catalog/environment-and-risk/fema-nfhl-mo/` is the
worked example: FEMA's National Flood Hazard Layer for Missouri, with every
`data`-role asset an absolute `https://` URL into
`parquetry.geomermaids.com`. Stubs are listed in `NATIONAL_STUBS` in
`tools/groups.py` and stay behind `--include-stubs` (default **off**) until
the publish step exists — see [Before turning stubs on](#before-turning-stubs-on).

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
4. **Keep the group child link absolute.** `collection_url()` resolves a stub
   against `CATALOG_BASE`, so the child link is
   `https://data.source.coop/tge-labs/314maps/<group>/<slug>/collection.json`.
   The "absolute upstream, relative local" invariant holds unchanged, and
   rashid is equally happy with the absolute and the relative form (both
   measured: 41 errors either way). Absolute keeps one rule instead of two.
5. **Write the README and AGENTS.** `PTL-FIL-001/002/003` require both files
   and their `rel: describedby` / `rel: agents` links; `PTL-FIL-005` wants the
   README to name the license and the provenance. Put a *run* DuckDB query in
   the AGENTS.md, with its row count and timing.
6. **Provenance links are not optional.** `PTL-PRO-001` needs an HTML
   `rel: via` to the original producer, `PTL-PRO-002` a `rel: canonical` to the
   upstream STAC collection, `PTL-PRO-003` a top-level `updated`. Mirror the
   upstream's `rel: license` too.

### Findings that stay, and why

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
- **Reachability is never verified.** `PTL-LNK-002` returns early when a
  catalog has an absolute `child` link it cannot map onto the file tree, which
  is every group catalog in this product. So an unlinked `collection.json`
  sitting under `catalog/` draws no finding. That is why the FEMA stub can be
  committed while `include_stubs` is off — but it also means nothing will tell
  you about a stub directory you forgot to wire up.

### Before turning stubs on

`--include-stubs` is off by default and should stay off until all three hold:

1. **314maps is published.** A stub's `index.json` `href` points into this
   catalog's own base, and `https://data.source.coop/tge-labs/314maps/…`
   returns 404 today, so `test_all_index_urls_return_200` fails for any
   enabled stub. Publishing is the blocker, not the stub format.
2. **The thumbnail question is answered** — a region-framed image upstream, or
   an accepted `PTL-VIZ-001`.
3. **`bytes` is understood by whoever reads the card.** `collections[].bytes`
   is the `data` asset's size (36.7 MB), not the collection's (1.37 GB for
   Missouri). `rows` *is* the whole partition. Either document it in the app or
   change `build_index.py` deliberately.

Proof that the switch works, with the committed `catalog/` untouched:

```bash
python3 tools/build_groups.py --catalog-root /tmp/stubs --include-stubs
python3 tools/build_index.py  --catalog-root /tmp/stubs --include-stubs
# 87 collections, 10 subcatalogs; environment-and-risk goes 9 -> 13,
# people-and-equity goes 7 -> 9 (all six NATIONAL_STUBS now authored)
# fema-nfhl-mo:        crs EPSG:4269, rows 3529407,  thumbnail null
# fema-nri:            crs null,      rows 3232,     thumbnail null
# usa-structures-mo:   crs null,      rows 3684221,  thumbnail null
# fema-disaster-declarations: spatial false, rows 70702, thumbnail null
# census-acs-national: crs EPSG:4326, rows 85184,    thumbnail null
# cdc-places-national: spatial false, rows 83522,    thumbnail null
python3 tools/build_groups.py && python3 tools/build_index.py
git diff --stat -- catalog/     # only the `updated` stamps (and gazetteer) move
```

## Style

- No `from __future__ import annotations`.
- `catalog/README.md` and `catalog/AGENTS.md` are Source Cooperative hosting
  documentation: keep them neutral. No repository links, no personal or
  organization branding. Reference only `https://source.coop/tge-labs/314maps`,
  `https://data.source.coop/tge-labs/314maps`, `https://314maps.com/`, and the
  upstream catalogs' own Source Cooperative pages.
- Every factual claim in `catalog/**/*.md` must be derivable from the published
  catalogs or a cited source.
