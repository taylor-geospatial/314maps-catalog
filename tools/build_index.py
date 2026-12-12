#!/usr/bin/env python3
"""Build catalog/index.json for the 314maps thin root catalog.

Ported from `956maps-catalog/tools/build_index.py`. That version walked local
disk two levels deep, because every collection.json lived beside its data in
the same product. 314maps holds no collections at all, so this version:

* reads the subcatalog list from `tools/groups.py` (GROUP_MAP) and takes each
  group's title/description from the group `catalog.json` on disk — which also
  makes the build fail loudly if a group catalog is missing (see F6 in
  `build_groups.py`);
* fetches each collection's `collection.json` from its upstream published
  catalog over HTTP, revalidating an on-disk `.cache/` (`tools/fetchcache.py`);
* emits an absolute `href` pointing at the collection's NESTED copy in this
  product (`{CATALOG_BASE}/<group>/<index_id>/collection.json`, written by
  `tools/build_collections.py`), and absolute UPSTREAM `data` / `thumbnail`
  URLs, because the bytes live in the upstream buckets, not here. The
  consuming app's `resolveRel` passes absolute URLs through unchanged and only
  prefixes the relative ones, so both forms are valid in the same index;
* strips the St. Louis generator's trailing "explore it in the St. Louis data
  browser" boilerplate out of descriptions, since this product has its own
  browser;
* falls back to a per-source producer name ("City of St. Louis",
  "St. Louis County") when a collection declares no provider with the
  `producer` role.

`extract_lead`, `extract_crs`, `is_cog_asset`, `is_spatial_collection` and
`strip_markdown` are carried over verbatim so the index stays byte-comparable
with the 956maps contract.

Output schema (consumed by `956maps/src/utils/saHome.js:hydrateFromIndex`):
    id, title, collection_count, row_count, updated, subcatalogs[], collections[]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import groups as G  # noqa: E402
from fetchcache import JsonFetcher  # noqa: E402

DEFAULT_CATALOG = G.REPO_ROOT / "catalog"

MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")

# Trailing boilerplate the St. Louis city/county catalog generators append to
# descriptions. 314maps has its own browser, so it is stripped here rather than
# shown to visitors. Each pattern is anchored to the end of the text.
BOILERPLATE_RES = [
    # "... Explore it in the St. Louis data browser, browse the files on
    #  Source Cooperative, or query any file directly with DuckDB ..."
    re.compile(r"\s*Explore (?:it|and download|this data).*$", re.IGNORECASE),
    re.compile(r"\s*(?:You can )?[Bb]rowse (?:it|this|the files|collections) (?:in|on) the.*$"),
    re.compile(r"\s*(?:Mirrored|Republished) from .*? in cloud-native.*$", re.IGNORECASE),
    re.compile(r"\s*Query (?:it|any file|this file) directly with DuckDB.*$", re.IGNORECASE),
    re.compile(r"\s*Not an official (?:city|County|St\. Louis).*$", re.IGNORECASE),
]

SUBCATALOG_BOILERPLATE_RE = re.compile(r"\s*Browse collections in the 314maps.*$")


# --- carried over verbatim from 956maps-catalog -----------------------------


def strip_markdown(text: str) -> str:
    clean = MD_LINK_RE.sub(r"\1", text or "")
    clean = clean.replace("`", "")
    return " ".join(clean.split()).strip()


def extract_lead(desc: str) -> str:
    clean = strip_markdown(desc)
    if not clean:
        return ""
    m = re.search(r"^(.+?[.!?])(?:\s|$)", clean)
    if m and len(m.group(1)) <= 260:
        return m.group(1)
    if len(clean) <= 220:
        return clean
    return clean[:220].rsplit(" ", 1)[0].rstrip(",;:-") + "."


def extract_crs(coll: dict[str, Any], data_asset: dict[str, Any] | None) -> str | None:
    if data_asset:
        for k in ("proj:code", "proj:epsg"):
            v = data_asset.get(k)
            if v:
                return f"EPSG:{v}" if isinstance(v, int) else str(v)
    if coll.get("proj:code"):
        return str(coll["proj:code"])
    if coll.get("proj:epsg"):
        return f"EPSG:{coll['proj:epsg']}"
    for col in coll.get("table:columns") or []:
        if col.get("name") == "geometry":
            m = re.search(r"EPSG:\d+", col.get("description") or "")
            if m:
                return m.group(0)
    summaries = coll.get("summaries") or {}
    if isinstance(summaries.get("proj:code"), list) and summaries["proj:code"]:
        return str(summaries["proj:code"][0])
    return None


def is_cog_asset(asset: dict[str, Any] | None) -> bool:
    if not asset:
        return False
    atype = (asset.get("type") or "").lower()
    href = (asset.get("href") or "").lower()
    return "geotiff" in atype or href.endswith((".tif", ".tiff"))


def is_spatial_collection(coll: dict[str, Any], data_asset: dict[str, Any] | None) -> bool:
    if is_cog_asset(data_asset):
        return True
    if coll.get("geoparquet:feature_count") is not None:
        return True
    if any(lnk.get("rel") == "pmtiles" for lnk in (coll.get("links") or [])):
        return True
    if any("visual" in (a.get("roles") or []) for a in (coll.get("assets") or {}).values()):
        return True
    if any(c.get("name") == "geometry" for c in (coll.get("table:columns") or [])):
        return True
    return False


# --- 314maps specifics ------------------------------------------------------


def clean_description(desc: str) -> str:
    """Strip markdown, then the upstream generators' trailing boilerplate."""
    clean = strip_markdown(desc or "")
    for pattern in BOILERPLATE_RES:
        clean = pattern.sub("", clean).strip()
    return clean.strip()


def load_subcatalogs(catalog_root: Path) -> list[dict[str, Any]]:
    """Read one subcatalog record per group from the group catalog.json on disk.

    Raises if a group catalog is missing: the app links categories at
    `${CATALOG_BASE}/${group}/catalog.json`, so a group without a file there is
    a broken home page, and that must never ship.
    """
    subcatalogs = []
    missing = []
    for group_id, group in G.GROUP_MAP.items():
        path = catalog_root / group_id / "catalog.json"
        if not path.exists():
            missing.append(str(path))
            continue
        doc = json.loads(path.read_text())
        desc = strip_markdown(doc.get("description") or group["description"])
        desc = SUBCATALOG_BOILERPLATE_RE.sub("", desc).strip()
        subcatalogs.append({
            "id": doc.get("id") or group_id,
            "title": doc.get("title") or group["title"],
            "href": f"./{group_id}/catalog.json",
            "description": desc,
        })
    if missing:
        raise SystemExit(
            "missing group catalog.json (run tools/build_groups.py first):\n  "
            + "\n  ".join(missing)
        )
    return subcatalogs


def collection_record(group_id: str, group_title: str, entry: dict, coll: dict) -> dict:
    """Build one index.json collections[] record from an upstream collection.json."""
    cid = G.index_id(entry)
    assets = coll.get("assets") or {}
    data_asset = assets.get("data") or next(
        (a for a in assets.values() if "data" in (a.get("roles") or [])),
        None,
    )
    thumb_asset = assets.get("thumbnail") or next(
        (a for a in assets.values() if "thumbnail" in (a.get("roles") or [])),
        None,
    )
    spatial = is_spatial_collection(coll, data_asset)
    cog = is_cog_asset(data_asset)
    fmt = "cog" if cog else ("geoparquet" if spatial else "parquet")

    rows = coll.get("table:row_count")
    if rows is None:
        rows = coll.get("geoparquet:feature_count")
    elif cog:
        rows = None

    data_bytes = (data_asset or {}).get("file:size")

    # Absolute, because the bytes live in the upstream bucket, not here.
    data_url = None
    if data_asset and data_asset.get("href"):
        data_url = G.asset_url(entry, data_asset["href"])
    thumb_url = None
    if thumb_asset and thumb_asset.get("href"):
        thumb_url = G.asset_url(entry, thumb_asset["href"])

    producer = next(
        (p.get("name") for p in (coll.get("providers") or [])
         if "producer" in (p.get("roles") or [])),
        G.SOURCES[entry["source"]]["producer_fallback"],
    )
    full_desc = strip_markdown(coll.get("description") or "")
    clean_desc = clean_description(coll.get("description") or "")

    bboxes = ((coll.get("extent") or {}).get("spatial") or {}).get("bbox") or []
    bbox = bboxes[0] if bboxes and isinstance(bboxes[0], list) and len(bboxes[0]) >= 4 else None

    return {
        "id": cid,
        # The nested copy inside this product. The app refuses to open a STAC
        # document that is not path-nested under its catalogUrl, and all of its
        # internal dataset links resolve to this exact shape. `data` and
        # `thumbnail` below stay ABSOLUTE UPSTREAM: the bytes never move.
        "href": G.nested_collection_url(group_id, entry),
        "subcatalog": group_id,
        "subcatalog_title": group_title,
        "title": coll.get("title") or cid,
        "lead": extract_lead(clean_desc or full_desc),
        "description": clean_desc or full_desc,
        "keywords": coll.get("keywords") or [],
        "producer": producer,
        "license": coll.get("license") or "other",
        "spatial": spatial,
        "format": fmt,
        "crs": extract_crs(coll, data_asset) if spatial else None,
        "rows": rows,
        "bytes": data_bytes,
        "bbox": bbox,
        "data": data_url,
        "thumbnail": thumb_url,
        "updated": coll.get("updated") or None,
        # 314maps-only provenance: which upstream catalog actually holds this.
        "source_catalog": entry["source"],
        "upstream_id": coll.get("id") or G.upstream_path(entry),
    }


def build_index(catalog_root: Path, fetcher: JsonFetcher, include_stubs: bool = False):
    """Return `(index, errors)`."""
    root_doc = json.loads((catalog_root / "catalog.json").read_text())
    subcatalogs = load_subcatalogs(catalog_root)
    sub_titles = {s["id"]: s["title"] for s in subcatalogs}

    entries = list(G.iter_collections(include_stubs=include_stubs))
    jobs = [
        ((group_id, G.index_id(entry)),
         G.collection_url(entry),
         G.local_collection_path(entry))
        for group_id, entry in entries
    ]
    docs, errors = fetcher.get_many(jobs)

    collections = []
    total_rows = 0
    newest_updated = root_doc.get("updated") or ""
    for group_id, entry in entries:
        coll = docs.get((group_id, G.index_id(entry)))
        if coll is None:
            continue
        rec = collection_record(group_id, sub_titles[group_id], entry, coll)
        if isinstance(rec["rows"], int):
            total_rows += rec["rows"]
        if (rec["updated"] or "") > newest_updated:
            newest_updated = rec["updated"]
        collections.append(rec)

    index = {
        "id": root_doc.get("id") or G.CATALOG_ID,
        "title": root_doc.get("title") or G.CATALOG_TITLE,
        "collection_count": len(collections),
        "row_count": total_rows,
        "updated": newest_updated or None,
        "subcatalogs": subcatalogs,
        "collections": collections,
    }
    return index, errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalog-root", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--out", type=Path, default=None,
                        help="Output path (defaults to <catalog-root>/index.json).")
    parser.add_argument("--include-stubs", action=argparse.BooleanOptionalAction, default=True,
                        help="Include source='stub' national collections (published 2026-12-12).")
    parser.add_argument("--refresh", action="store_true",
                        help="Ignore cached upstream responses and re-download.")
    parser.add_argument("--no-cache", action="store_true",
                        help="Do not read or write .cache/.")
    parser.add_argument("--concurrency", type=int, default=6,
                        help="Parallel upstream fetches (default 6; these are public buckets).")
    parser.add_argument("--allow-missing", action="store_true",
                        help="Exit 0 even if some upstream collections could not be read.")
    args = parser.parse_args(argv)

    problems = G.validate()
    if problems:
        for p in problems:
            print(f"taxonomy error: {p}", file=sys.stderr)
        return 1

    with JsonFetcher(use_cache=not args.no_cache, refresh=args.refresh) as fetcher:
        original_get_many = fetcher.get_many

        def get_many(jobs):
            return original_get_many(jobs, concurrency=args.concurrency)

        fetcher.get_many = get_many  # type: ignore[method-assign]
        index, errors = build_index(args.catalog_root, fetcher,
                                    include_stubs=args.include_stubs)
        print(fetcher.stats_line())

    out_path = args.out or (args.catalog_root / "index.json")
    out_path.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")

    per_group: dict[str, int] = {}
    for rec in index["collections"]:
        per_group[rec["subcatalog"]] = per_group.get(rec["subcatalog"], 0) + 1
    for sub in index["subcatalogs"]:
        print(f"  {per_group.get(sub['id'], 0):3d}  {sub['id']}")
    print(
        f"Wrote {out_path} ({index['collection_count']} collections across "
        f"{len(index['subcatalogs'])} subcatalogs, {index['row_count']:,} rows)."
    )

    expected = G.expected_counts(include_stubs=args.include_stubs)
    if per_group != {k: v for k, v in expected.items() if v}:
        print(f"  WARN counts differ from GROUP_MAP: expected {expected}", file=sys.stderr)
    for key, err in sorted(errors.items()):
        print(f"  ERROR upstream fetch failed for {key[0]}/{key[1]}: {err}", file=sys.stderr)
    if errors and not args.allow_missing:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
