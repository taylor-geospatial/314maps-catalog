# AGENTS.md — `314maps-catalog`

Repository guide for agents working on the 314maps thin root catalog. Read
[README.md](README.md) first for what the product is; this file is the rules.

## The one rule that matters

**This catalog holds zero data bytes.** It is a thin index over catalogs that
hold the real data. If a task seems to call for adding a parquet file, a
pmtiles file, a GeoTIFF, or a thumbnail to `catalog/`, the task is wrong or it
belongs in an upstream catalog. Stop and say so.

Permitted under `catalog/`: `catalog.json`, `<group>/catalog.json`,
`index.json`, `README.md`, `AGENTS.md`, and (later) metadata-only national
stub collections. Nothing else.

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
- **Every upstream collection mapped exactly once.** All 67 city + 13 county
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

- 57 of the 67 city collections expose no machine-readable CRS — their
  geometry column description says "WGS84" in prose rather than `EPSG:4326`,
  and no `proj:code`/`proj:epsg` is set. `extract_crs` correctly returns
  `null`, and the app simply omits the CRS. The fix belongs in
  `portolan-catalog-stlouis`, not here.
- The boilerplate-stripping regexes in `build_index.py` currently match
  nothing: no published collection description carries the trailing browser
  blurb today, though the root catalogs do. They are kept as a defensive
  guard, because the upstream generators do emit that text.

## Style

- No `from __future__ import annotations`.
- `catalog/README.md` and `catalog/AGENTS.md` are Source Cooperative hosting
  documentation: keep them neutral. No repository links, no personal or
  organization branding. Reference only `https://source.coop/tge-labs/314maps`,
  `https://data.source.coop/tge-labs/314maps`, `https://314maps.com/`, and the
  upstream catalogs' own Source Cooperative pages.
- Every factual claim in `catalog/**/*.md` must be derivable from the published
  catalogs or a cited source.
