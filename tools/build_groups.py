#!/usr/bin/env python3
"""Emit the 314maps root catalog and its group catalogs from GROUP_MAP.

Writes, under `--catalog-root` (default `catalog/`):

* `catalog.json` — the root. `child` links are RELATIVE (`./<group>/catalog.json`)
  so the root resolves inside this product.
* `<group>/catalog.json` — one per group in `tools/groups.py`. `root`/`parent`
  links are relative; every `child` link is an ABSOLUTE URL pointing at the
  collection's NESTED copy inside this product —
  `{CATALOG_BASE}/<group>/<index_id>/collection.json` — which is either a
  hand-authored national stub or the metadata-only projection written by
  `tools/build_collections.py`. Run that tool before this one; the bytes still
  live upstream, only ~25 KB of JSON per collection is projected here.

Why each group must be a real file here: the 314maps web app derives its home
page category links as `${CATALOG_BASE}/${group}/catalog.json`, so a group that
exists only as an index.json `subcatalog` entry would 404 when a visitor clicks
it. The app's `resolveRel` passes absolute URLs straight through, which is what
lets the *children* live upstream while the group itself lives here.

Child titles are read from the upstream collection.json — from a local clone if
one is present, otherwise fetched (and cached under `.cache/`).
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import groups as G  # noqa: E402
from fetchcache import JsonFetcher  # noqa: E402

DEFAULT_CATALOG = G.REPO_ROOT / "catalog"


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_upstream_titles(include_stubs=False, offline=False, fetcher=None):
    """Return {(group_id, index_id): collection.json} for every mapped entry.

    Prefers a local clone (fast, deterministic); falls back to the published
    catalog over HTTP. Returns `(docs, errors)`.
    """
    docs = {}
    jobs = []
    for group_id, entry in G.iter_collections(include_stubs=include_stubs):
        key = (group_id, G.index_id(entry))
        local = G.local_collection_path(entry)
        if local and local.exists():
            docs[key] = json.loads(local.read_text())
            continue
        if offline:
            continue
        jobs.append((key, G.collection_url(entry), local))

    errors = {}
    if jobs:
        if fetcher is None:
            with JsonFetcher() as f:
                fetched, errors = f.get_many(jobs)
        else:
            fetched, errors = fetcher.get_many(jobs)
        docs.update(fetched)
    return docs, errors


def build_root(updated=None):
    links = [
        {"rel": "self", "href": f"{G.CATALOG_BASE}/catalog.json",
         "type": "application/json"},
        {"rel": "root", "href": "./catalog.json", "type": "application/json",
         "title": G.CATALOG_TITLE},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
         "title": "Human-readable documentation"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
         "title": "Agent/LLM usage guide"},
        {"rel": "alternate", "href": G.BROWSER_URL, "type": "text/html",
         "title": "Open in the 314maps data browser"},
        {"rel": "about", "href": "https://source.coop/tge-labs/314maps",
         "type": "text/html", "title": "Source Cooperative hosting page"},
    ]
    # The upstream catalogs this one indexes.
    for source in ("city", "county"):
        links.append({
            "rel": "related",
            "href": f"{G.source_base(source)}/catalog.json",
            "type": "application/json",
            "title": G.SOURCES[source]["title"],
        })
    for group_id, group in G.GROUP_MAP.items():
        links.append({
            "rel": "child",
            "href": f"./{group_id}/catalog.json",
            "type": "application/json",
            "title": group["title"],
        })
    return {
        "type": "Catalog",
        "stac_version": G.STAC_VERSION,
        "stac_extensions": [G.PORTOLAN_EXTENSION],
        "id": G.CATALOG_ID,
        "title": G.CATALOG_TITLE,
        "description": G.CATALOG_DESCRIPTION,
        "license": "other",
        "providers": [
            {"name": "City of St. Louis", "roles": ["producer", "licensor"],
             "url": "https://www.stlouis-mo.gov/data/"},
            {"name": "St. Louis County", "roles": ["producer", "licensor"],
             "url": "https://data-stlcogis.opendata.arcgis.com/"},
            {"name": "TGE Labs", "roles": ["host"],
             "url": "https://source.coop/tge-labs/314maps"},
        ],
        "portolan:collection_count": sum(G.expected_counts().values()),
        "links": links,
        "updated": updated or _now(),
    }


def build_group(group_id, group, docs, include_stubs=False, updated=None):
    links = [
        {"rel": "self", "href": f"{G.CATALOG_BASE}/{group_id}/catalog.json",
         "type": "application/json"},
        {"rel": "root", "href": "../catalog.json", "type": "application/json",
         "title": G.CATALOG_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json",
         "title": G.CATALOG_TITLE},
    ]
    for entry in group["collections"]:
        if entry["source"] == "stub" and not include_stubs:
            continue
        doc = docs.get((group_id, G.index_id(entry))) or {}
        links.append({
            "rel": "child",
            # The nested copy in THIS product: a hand-authored national stub,
            # or the metadata-only projection tools/build_collections.py writes
            # of an upstream collection. Absolute, like the stubs have always
            # been (AGENTS.md, "National stubs", rule 4) — one rule, not two.
            "href": G.nested_collection_url(group_id, entry),
            "type": "application/json",
            "title": doc.get("title") or entry["id"],
        })
    n_children = sum(1 for lnk in links if lnk["rel"] == "child")
    return {
        "type": "Catalog",
        "stac_version": G.STAC_VERSION,
        "stac_extensions": [G.PORTOLAN_EXTENSION],
        "id": group_id,
        "title": group["title"],
        "description": group["description"],
        "links": links,
        "portolan:collection_count": n_children,
        "updated": updated or _now(),
    }


def write_json(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalog-root", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--include-stubs", action=argparse.BooleanOptionalAction, default=True,
                        help="Include source='stub' national collections (published 2026-12-12).")
    parser.add_argument("--offline", action="store_true",
                        help="Only read local clones; do not fetch upstream titles.")
    parser.add_argument("--refresh", action="store_true",
                        help="Ignore cached upstream responses.")
    args = parser.parse_args(argv)

    problems = G.validate()
    if problems:
        for p in problems:
            print(f"taxonomy error: {p}", file=sys.stderr)
        return 1

    with JsonFetcher(refresh=args.refresh) as fetcher:
        docs, errors = load_upstream_titles(
            include_stubs=args.include_stubs, offline=args.offline, fetcher=fetcher
        )
        if fetcher.stats["downloaded"] or fetcher.stats["revalidated"]:
            print(fetcher.stats_line())

    stamp = _now()
    root = args.catalog_root
    write_json(root / "catalog.json", build_root(updated=stamp))
    total = 0
    for group_id, group in G.GROUP_MAP.items():
        doc = build_group(group_id, group, docs,
                          include_stubs=args.include_stubs, updated=stamp)
        write_json(root / group_id / "catalog.json", doc)
        total += doc["portolan:collection_count"]
        print(f"  {doc['portolan:collection_count']:3d}  {group_id}/catalog.json")

    print(f"Wrote {root/'catalog.json'} + {len(G.GROUP_MAP)} group catalogs "
          f"({total} collection links).")
    for key, err in sorted(errors.items()):
        print(f"  WARN could not read title for {key[0]}/{key[1]}: {err}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
