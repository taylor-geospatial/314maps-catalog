#!/usr/bin/env python3
"""Emit a nested, metadata-only PROJECTION of every mapped upstream collection.

Why this exists
---------------
314maps' web app treats any STAC document that is not path-nested under its
configured `catalogUrl` (`https://data.source.coop/tge-labs/314maps/catalog.json`)
as an *external* catalog and refuses to open it. Separately, every internal
link the app emits for a dataset — home-page cards, agent answers, SEO pages,
share URLs — resolves to

    https://data.source.coop/tge-labs/314maps/<group>/<index_id>/collection.json

So a thin catalog whose only record of a collection is an absolute link into
the upstream mirror has no page the app can open. The national stubs already
live at exactly that path and work; this tool gives every city/county
collection the same shape.

A projection is **metadata only** — the thin-catalog rule is untouched. Every
asset href (parquet, pmtiles, styles, thumbnail, source downloads) and every
non-structural link href is rewritten to the ABSOLUTE upstream URL, so the
bytes keep living in the mirror that hosts them. The only thing that moves is
~25 KB of JSON per collection.

What it writes
--------------
`<catalog-root>/<group>/<index_id>/collection.json` for every GROUP_MAP entry
whose `source` is `city` or `county`. `source="stub"` entries are hand-authored
in this product (see AGENTS.md, "National stubs") and are never touched.

The transform
-------------
* **Every relative href becomes absolute upstream.** Resolved with `urljoin`
  against the upstream collection.json's own URL, at any depth — `assets.*`,
  `assets.*.alternate.*`, and links alike. A href that already carries a URI
  scheme (`https:`, `s3:`) is left exactly as it is.
* **`self`** → this nested copy's URL under the 314maps base.
* **`root` / `parent`** → relative (`../../catalog.json`, `../catalog.json`),
  the house style the root/group catalogs and the national stubs all use.
* **`canonical`** → the upstream collection.json. The upstream record *is* the
  canonical one; this file is a mirror's projection of it, and `canonical` is
  how a Portolan mirror says so (`PTL-PRO-002`).
* **`describedby` / `agents`** (and `license`, `via`, `related`, `pmtiles`, …)
  are kept and absolutized to upstream. The upstream README.md/AGENTS.md are
  deliberately *not* copied here: one file per collection keeps the projection
  cheap to re-sync. See AGENTS.md, "Nested collection projections", for the
  `PTL-FIL-001` findings that follow from that.
* **`id`** → `"<group>/<index_id>"`, matching the national stubs and the path
  the file actually sits at. The upstream id (`"<upstream_group>/<slug>"`) is
  not unique across the two mirrors once the county's `zoning`/`streets`/
  `zip-codes` are folded in, and `index.json` keeps the upstream value in
  `upstream_id` anyway.

Output is byte-reproducible: nothing is stamped with the build time, so a
rebuild against an unchanged upstream rewrites the same bytes.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parent))

import groups as G  # noqa: E402
from fetchcache import JsonFetcher  # noqa: E402

DEFAULT_CATALOG = G.REPO_ROOT / "catalog"

# Anything with a URI scheme is already absolute and is passed through
# untouched — including the `s3://` hrefs in alternate-assets blocks.
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")

# Structural links this product owns and rewrites itself; an upstream copy of
# one is dropped rather than absolutized.
OWNED_RELS = {"self", "root", "parent", "canonical"}


def is_absolute(href):
    return bool(SCHEME_RE.match(href or "")) or (href or "").startswith("//")


def absolutize(href, base_url):
    """Resolve one href against the upstream collection.json's own URL."""
    if not href or is_absolute(href):
        return href
    return urljoin(base_url, href)


def absolutize_hrefs(node, base_url):
    """Recursively absolutize every `href` string anywhere in `node`.

    Returns a new structure; the input is not mutated. Key order is preserved,
    which is what makes the output byte-reproducible.
    """
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if key == "href" and isinstance(value, str):
                out[key] = absolutize(value, base_url)
            else:
                out[key] = absolutize_hrefs(value, base_url)
        return out
    if isinstance(node, list):
        return [absolutize_hrefs(v, base_url) for v in node]
    return node


def project_links(upstream_links, group_id, group_title, entry, upstream_url):
    """Rewrite the upstream link list for the nested copy."""
    links = [
        {"rel": "self", "href": G.nested_collection_url(group_id, entry),
         "type": "application/json"},
        {"rel": "root", "href": "../../catalog.json", "type": "application/json",
         "title": G.CATALOG_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json",
         "title": group_title},
        {"rel": "canonical", "href": upstream_url, "type": "application/json",
         "title": f"Upstream collection in the {G.SOURCES[entry['source']]['title']}"},
    ]
    for link in upstream_links or []:
        if link.get("rel") in OWNED_RELS:
            continue
        links.append(absolutize_hrefs(link, upstream_url))
    return links


def project(group_id, entry, upstream, upstream_url):
    """Return the nested projection of one upstream collection.json."""
    group_title = G.GROUP_MAP[group_id]["title"]
    doc = {}
    for key, value in upstream.items():
        if key == "links":
            continue
        if key == "id":
            doc["id"] = G.nested_path(group_id, entry)
            continue
        doc[key] = absolutize_hrefs(value, upstream_url)
    doc["links"] = project_links(
        upstream.get("links"), group_id, group_title, entry, upstream_url
    )
    return doc


def relative_hrefs(doc):
    """Every href in `doc` that is still relative, as `path=href` strings.

    Used by the build's own self-check and mirrored by
    `tests/test_index.py::test_nested_collection_asset_hrefs_are_absolute`.
    """
    found = []

    def walk(node, path):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "href" and isinstance(value, str):
                    if not is_absolute(value):
                        found.append(f"{path}.href={value}")
                else:
                    walk(value, f"{path}.{key}")
        elif isinstance(node, list):
            for i, value in enumerate(node):
                walk(value, f"{path}[{i}]")

    for key, value in doc.items():
        if key == "links":
            continue  # root/parent are relative on purpose
        walk(value, key)
    return found


def write_json(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def projected_entries():
    """`(group_id, entry)` for every entry this tool is responsible for.

    Stubs are excluded: their collection.json is hand-authored in this product.
    """
    return [
        (group_id, entry)
        for group_id, entry in G.iter_collections(include_stubs=True)
        if entry["source"] != "stub"
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalog-root", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--refresh", action="store_true",
                        help="Ignore cached upstream responses and re-download.")
    parser.add_argument("--no-cache", action="store_true",
                        help="Do not read or write .cache/.")
    parser.add_argument("--concurrency", type=int, default=6,
                        help="Parallel upstream fetches (default 6).")
    parser.add_argument("--allow-missing", action="store_true",
                        help="Exit 0 even if some upstream collections could not be read.")
    args = parser.parse_args(argv)

    problems = G.validate()
    if problems:
        for p in problems:
            print(f"taxonomy error: {p}", file=sys.stderr)
        return 1

    entries = projected_entries()
    jobs = [
        ((group_id, G.index_id(entry)),
         G.collection_url(entry),
         G.local_collection_path(entry))
        for group_id, entry in entries
    ]

    with JsonFetcher(use_cache=not args.no_cache, refresh=args.refresh) as fetcher:
        docs, errors = fetcher.get_many(jobs, concurrency=args.concurrency)
        print(fetcher.stats_line())

    written = 0
    per_group = {}
    bad = []
    for group_id, entry in entries:
        upstream = docs.get((group_id, G.index_id(entry)))
        if upstream is None:
            continue
        upstream_url = G.collection_url(entry)
        doc = project(group_id, entry, upstream, upstream_url)
        dangling = relative_hrefs(doc)
        if dangling:
            bad.append(f"{G.nested_path(group_id, entry)}: {dangling}")
            continue
        write_json(
            args.catalog_root / group_id / G.index_id(entry) / "collection.json", doc
        )
        written += 1
        per_group[group_id] = per_group.get(group_id, 0) + 1

    for group_id in G.group_ids():
        print(f"  {per_group.get(group_id, 0):3d}  {group_id}/*/collection.json")
    print(f"Wrote {written} nested collection projections under {args.catalog_root}.")

    # An orphan is a projection directory for a collection no longer mapped —
    # nothing in the validators reports one (see AGENTS.md on PTL-LNK-002).
    expected_dirs = {
        args.catalog_root / group_id / G.index_id(entry)
        for group_id, entry in G.iter_collections(include_stubs=True)
    }
    orphans = sorted(
        str(p.relative_to(args.catalog_root))
        for p in args.catalog_root.glob("*/*/")
        if p.is_dir() and p not in expected_dirs
    )
    for orphan in orphans:
        print(f"  WARN orphaned collection directory (not in GROUP_MAP): {orphan}",
              file=sys.stderr)

    for line in bad:
        print(f"  ERROR relative href survived the projection: {line}", file=sys.stderr)
    for key, err in sorted(errors.items()):
        print(f"  ERROR upstream fetch failed for {key[0]}/{key[1]}: {err}",
              file=sys.stderr)
    if (errors or bad) and not args.allow_missing:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
