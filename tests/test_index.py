#!/usr/bin/env python3
"""Checks for the 314maps thin root catalog.

Run with pytest:

    python3 -m pytest tests/test_index.py -v

or standalone (same checks, no pytest needed):

    python3 tests/test_index.py

The network check (every href/data/thumbnail returns 200) is the slow one; skip
it with `--offline`, or `314MAPS_SKIP_NETWORK=1` under pytest.
"""

import concurrent.futures
import json
import os
import sys
from pathlib import Path

import pytest
import requests

TOOLS = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS))

import groups as G  # noqa: E402

CATALOG = G.REPO_ROOT / "catalog"
INDEX_PATH = CATALOG / "index.json"
SKIP_NETWORK = os.environ.get("314MAPS_SKIP_NETWORK") == "1"

# These are someone else's public buckets. Stay gentle.
HTTP_WORKERS = 8
HTTP_TIMEOUT = 45
USER_AGENT = "314maps-catalog-tests/0.1"


# --- fixtures / helpers -----------------------------------------------------


def load_index():
    assert INDEX_PATH.exists(), f"{INDEX_PATH} missing — run tools/build_index.py"
    return json.loads(INDEX_PATH.read_text())


@pytest.fixture(scope="session")
def index():
    return load_index()


def disk_collections():
    """Every (source, 'group/slug') present in a local clone of an upstream catalog."""
    found = set()
    for source in ("city", "county"):
        local = G.SOURCES[source]["local"]
        if not local:
            continue
        for path in local.glob("*/*/collection.json"):
            found.add((source, f"{path.parent.parent.name}/{path.parent.name}"))
    return found


def check_url(url):
    """Return None if `url` is reachable, else a short reason.

    HEAD first (cheap); some object stores and CDNs answer HEAD with 403/405,
    so fall back to a 1-byte ranged GET rather than pulling whole parquet files.
    """
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.head(url, timeout=HTTP_TIMEOUT, allow_redirects=True, headers=headers)
        if resp.status_code == 200:
            return None
        if resp.status_code in (403, 405, 400, 501):
            resp = requests.get(
                url, timeout=HTTP_TIMEOUT, allow_redirects=True,
                headers={**headers, "Range": "bytes=0-0"}, stream=True,
            )
            resp.close()
            if resp.status_code in (200, 206):
                return None
        return f"HTTP {resp.status_code}"
    except requests.RequestException as exc:
        return f"{type(exc).__name__}: {exc}"


def check_urls(urls):
    """Return {url: reason} for every URL that is not reachable."""
    failures = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=HTTP_WORKERS) as pool:
        futures = {pool.submit(check_url, u): u for u in urls}
        for fut in concurrent.futures.as_completed(futures):
            reason = fut.result()
            if reason:
                failures[futures[fut]] = reason
    return failures


def index_urls(index):
    """Every URL the consuming app will request from index.json entries."""
    urls = []
    for rec in index["collections"]:
        for field in ("href", "data", "thumbnail"):
            if rec.get(field):
                urls.append(rec[field])
    return sorted(set(urls))


# --- taxonomy ---------------------------------------------------------------


def test_taxonomy_is_valid():
    """GROUP_MAP has no duplicate index ids and no doubly-mapped upstreams."""
    assert G.validate() == []


def test_every_disk_collection_mapped_exactly_once():
    """Disk is truth: all 68 city + 13 county collections, each in one group."""
    disk = disk_collections()
    if not disk:
        pytest.skip("no local clones of the upstream catalogs found")
    mapped = []
    # Stubs live in THIS product, not in the upstream clones this test walks.
    for _group_id, entry in G.iter_collections(include_stubs=False):
        mapped.append((entry["source"], G.upstream_path(entry)))
    assert sorted(mapped) == sorted(set(mapped)), "a collection is mapped more than once"
    assert set(mapped) == disk, (
        f"unmapped on disk: {sorted(disk - set(mapped))}; "
        f"mapped but absent from disk: {sorted(set(mapped) - disk)}"
    )


def test_index_ids_are_globally_unique():
    """The app keys datasets by index id, so collisions must be qualified."""
    ids = [G.index_id(e) for _g, e in G.iter_collections()]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    assert dupes == [], f"duplicate index ids: {dupes}"


# --- F6: group catalogs must physically exist -------------------------------


def test_every_group_catalog_exists_locally():
    """F6: the app links categories at ${CATALOG_BASE}/${group}/catalog.json.

    A group that exists only as an index.json `subcatalog` entry would 404 on
    click, so every group needs a real file at that exact path in this product.
    """
    missing = [g for g in G.group_ids() if not (CATALOG / g / "catalog.json").exists()]
    assert missing == [], f"missing group catalog.json for: {missing}"


def test_root_catalog_children_resolve_locally():
    """Root `child` links are relative and must resolve inside this product."""
    root = json.loads((CATALOG / "catalog.json").read_text())
    assert root["id"] == G.CATALOG_ID
    assert root["stac_version"] == G.STAC_VERSION
    children = [lnk["href"] for lnk in root["links"] if lnk.get("rel") == "child"]
    assert len(children) == len(G.GROUP_MAP)
    for href in children:
        assert "://" not in href, f"root child link should be relative: {href}"
        assert (CATALOG / href.lstrip("./")).exists(), f"root child link dangles: {href}"


def test_group_catalog_children_are_absolute_upstream_urls():
    """Group children live upstream; the app's resolveRel passes absolutes through."""
    for group_id, group in G.GROUP_MAP.items():
        doc = json.loads((CATALOG / group_id / "catalog.json").read_text())
        assert doc["id"] == group_id
        assert doc["stac_version"] == G.STAC_VERSION
        rels = {lnk.get("rel") for lnk in doc["links"]}
        assert {"root", "parent"} <= rels, f"{group_id} missing root/parent links"
        for lnk in doc["links"]:
            if lnk.get("rel") == "child":
                assert lnk["href"].startswith("https://"), (
                    f"{group_id} child link is not absolute: {lnk['href']}"
                )
                assert lnk["href"].endswith("/collection.json")
            elif lnk.get("rel") in ("root", "parent"):
                assert "://" not in lnk["href"], (
                    f"{group_id} {lnk['rel']} link should be relative: {lnk['href']}"
                )
        n_children = sum(1 for lnk in doc["links"] if lnk.get("rel") == "child")
        # Since 2026-12-12 the product is published and stubs are enabled by
        # default, so every GROUP_MAP entry contributes a child link (stubs
        # point at this product's own base, which is live).
        expected = len(group["collections"])
        assert n_children == expected, (
            f"{group_id}: {n_children} child links, {expected} entries in GROUP_MAP"
        )


def test_catalog_holds_no_data_bytes():
    """Thin-catalog rule: metadata only, no parquet/pmtiles/tif/thumbnails."""
    data_suffixes = {".parquet", ".pmtiles", ".tif", ".tiff", ".png", ".jpg",
                     ".jpeg", ".zip", ".gpkg", ".fgb", ".csv"}
    offenders = [
        str(p.relative_to(CATALOG))
        for p in CATALOG.rglob("*")
        if p.is_file() and p.suffix.lower() in data_suffixes
    ]
    assert offenders == [], f"data bytes found in a thin catalog: {offenders}"


# --- index.json contract ----------------------------------------------------


def test_index_counts_match_group_map(index):
    """index.json per-group counts equal what the taxonomy declares."""
    per_group = {}
    for rec in index["collections"]:
        per_group[rec["subcatalog"]] = per_group.get(rec["subcatalog"], 0) + 1
    expected = {k: v for k, v in G.expected_counts().items() if v}
    assert per_group == expected
    assert index["collection_count"] == len(index["collections"])
    assert index["collection_count"] == sum(expected.values())


def test_index_subcatalogs_match_groups(index):
    """One subcatalog per group, in GROUP_MAP order, with the F6-shaped href."""
    assert [s["id"] for s in index["subcatalogs"]] == G.group_ids()
    for sub in index["subcatalogs"]:
        assert sub["href"] == f"./{sub['id']}/catalog.json"
        assert sub["title"], f"{sub['id']} has no title"
        assert sub["description"], f"{sub['id']} has no description"


def test_index_entries_match_consumer_contract(index):
    """Every field hydrateFromIndex reads is present and the right shape."""
    required = ("id", "href", "subcatalog", "subcatalog_title", "title", "lead",
                "description", "keywords", "producer", "license", "spatial",
                "format", "crs", "rows", "bytes", "bbox", "data", "thumbnail",
                "updated")
    sub_titles = {s["id"]: s["title"] for s in index["subcatalogs"]}
    for rec in index["collections"]:
        missing = [k for k in required if k not in rec]
        assert missing == [], f"{rec.get('id')} missing index fields: {missing}"
        # hydrateFromIndex skips any entry without both id and href.
        assert rec["id"] and rec["href"], f"unusable index entry: {rec}"
        assert rec["subcatalog"] in sub_titles
        assert rec["subcatalog_title"] == sub_titles[rec["subcatalog"]]
        assert isinstance(rec["keywords"], list)
        assert rec["producer"], f"{rec['id']} has no producer"
        assert rec["description"], f"{rec['id']} has no description"
        assert rec["lead"], f"{rec['id']} has no lead"
        assert rec["format"] in ("geoparquet", "parquet", "cog")
        if rec["bbox"] is not None:
            assert len(rec["bbox"]) >= 4


def test_index_urls_are_absolute(index):
    """Collections live upstream, so their URLs must be absolute, not relative."""
    for rec in index["collections"]:
        for field in ("href", "data", "thumbnail"):
            value = rec.get(field)
            if value:
                assert value.startswith("https://"), (
                    f"{rec['id']}.{field} is not an absolute URL: {value}"
                )


def test_index_descriptions_have_no_browser_boilerplate(index):
    """The upstream generators' trailing browser/DuckDB blurbs are stripped."""
    for rec in index["collections"]:
        for field in ("lead", "description"):
            text = (rec[field] or "").lower()
            for phrase in ("st. louis data browser", "314maps data browser",
                           "query any file directly with duckdb",
                           "browse the files on source cooperative"):
                assert phrase not in text, (
                    f"{rec['id']}.{field} still has boilerplate: {phrase!r}"
                )


# --- the slow one: every URL the app will fetch -----------------------------


@pytest.mark.skipif(SKIP_NETWORK, reason="314MAPS_SKIP_NETWORK=1")
def test_all_index_urls_return_200(index):
    """Every href/data/thumbnail in index.json is live upstream."""
    urls = index_urls(index)
    failures = check_urls(urls)
    assert failures == {}, "unreachable URLs:\n" + "\n".join(
        f"  {reason}  {url}" for url, reason in sorted(failures.items())
    )


@pytest.mark.skipif(SKIP_NETWORK, reason="314MAPS_SKIP_NETWORK=1")
def test_all_group_child_urls_return_200():
    """Every absolute child link in every group catalog is live upstream."""
    urls = set()
    for group_id in G.group_ids():
        doc = json.loads((CATALOG / group_id / "catalog.json").read_text())
        for lnk in doc["links"]:
            if lnk.get("rel") == "child":
                urls.add(lnk["href"])
    failures = check_urls(sorted(urls))
    assert failures == {}, "unreachable group child URLs:\n" + "\n".join(
        f"  {reason}  {url}" for url, reason in sorted(failures.items())
    )


# --- standalone runner ------------------------------------------------------


def _main(argv):
    offline = "--offline" in argv
    idx = load_index()
    checks = [
        ("taxonomy is valid", test_taxonomy_is_valid, ()),
        ("every disk collection mapped exactly once", test_every_disk_collection_mapped_exactly_once, ()),
        ("index ids globally unique", test_index_ids_are_globally_unique, ()),
        ("F6: every group catalog.json exists", test_every_group_catalog_exists_locally, ()),
        ("root children resolve locally", test_root_catalog_children_resolve_locally, ()),
        ("group children are absolute upstream URLs", test_group_catalog_children_are_absolute_upstream_urls, ()),
        ("catalog holds no data bytes", test_catalog_holds_no_data_bytes, ()),
        ("index counts match GROUP_MAP", test_index_counts_match_group_map, (idx,)),
        ("index subcatalogs match groups", test_index_subcatalogs_match_groups, (idx,)),
        ("index entries match consumer contract", test_index_entries_match_consumer_contract, (idx,)),
        ("index URLs are absolute", test_index_urls_are_absolute, (idx,)),
        ("descriptions have no boilerplate", test_index_descriptions_have_no_browser_boilerplate, (idx,)),
    ]
    if not offline:
        checks.append((
            f"all {len(index_urls(idx))} index URLs return 200",
            test_all_index_urls_return_200, (idx,)))
        checks.append(("all group child URLs return 200", test_all_group_child_urls_return_200, ()))

    failed = 0
    for name, fn, args in checks:
        try:
            fn(*args)
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {name}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"ERROR {name}\n      {type(exc).__name__}: {exc}")
        else:
            print(f"ok    {name}")
    print(f"\n{len(checks) - failed}/{len(checks)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
