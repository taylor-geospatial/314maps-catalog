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
import re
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

# Upstream URLs that are declared in an upstream collection.json but are not
# published. 314maps mirrors upstream metadata faithfully and does not patch it
# locally (AGENTS.md, "Upstream metadata gaps"), so the live check skips these
# rather than pretending the catalog is at fault. Each entry needs a reason and
# should be deleted once the upstream catalog publishes the file.
KNOWN_UPSTREAM_404 = {
    # The city mirror declares a thumbnail asset with file:size 9229, but the
    # image is not in the bucket. Reported upstream (portolan-catalog-stlouis);
    # the consequence here is one card with a broken thumbnail.
    "https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/"
    "msd-cso-areas/msd-cso-areas.thumb.jpg": "upstream declares it, bucket 404s",
}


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
            if rec.get(field) and rec[field] not in KNOWN_UPSTREAM_404:
                urls.append(rec[field])
    return sorted(set(urls))


def nested_collections():
    """`(group_id, entry, path, doc)` for every collection nested in this product.

    One per GROUP_MAP entry: a hand-authored national stub, or the
    metadata-only projection `tools/build_collections.py` writes of an upstream
    collection. Skips an entry whose file is missing — that is
    `test_every_mapped_collection_exists_locally`'s job to report.
    """
    out = []
    for group_id, entry in G.iter_collections(include_stubs=True):
        path = CATALOG / G.nested_path(group_id, entry) / "collection.json"
        if path.exists():
            out.append((group_id, entry, path, json.loads(path.read_text())))
    return out


def hrefs_in(node, path=""):
    """Yield `(json_path, href)` for every `href` string anywhere in `node`."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "href" and isinstance(value, str):
                yield (path or "<root>", value)
            else:
                yield from hrefs_in(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from hrefs_in(value, f"{path}[{i}]")


def is_absolute(href):
    """True for an href that carries a URI scheme (https:, s3:) or is //host."""
    return bool(re.match(r"^[A-Za-z][A-Za-z0-9+.\-]*:", href or "")) or \
        (href or "").startswith("//")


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


def test_every_mapped_collection_exists_locally():
    """F6, extended to datasets: every collection needs a file at its own path.

    The app blocks any STAC document that is not path-nested under its
    catalogUrl, and every internal dataset link it emits — home-page cards,
    agent answers, SEO pages, share URLs — resolves to
    `${CATALOG_BASE}/<group>/<index_id>/collection.json` by string
    concatenation, exactly as it does for a group. So a collection that exists
    only as an absolute link into the upstream mirror has no page the app can
    open. `tools/build_collections.py` writes the metadata-only projection that
    fills that path for every city/county entry; the national stubs are
    authored there by hand.
    """
    missing = [
        G.nested_path(group_id, entry)
        for group_id, entry in G.iter_collections(include_stubs=True)
        if not (CATALOG / G.nested_path(group_id, entry) / "collection.json").exists()
    ]
    assert missing == [], (
        "missing nested collection.json (run tools/build_collections.py): "
        f"{missing}"
    )


def test_nested_collections_have_canonical_link():
    """A projection is a mirror's copy; `canonical` names the real record.

    `PTL-PRO-002` wants it, and for a city/county projection it must point at
    the upstream collection.json the projection was derived from.
    """
    nested = nested_collections()
    assert len(nested) == sum(G.expected_counts().values())
    for group_id, entry, path, doc in nested:
        canonicals = [lnk for lnk in doc["links"] if lnk.get("rel") == "canonical"]
        rel = path.relative_to(CATALOG)
        assert len(canonicals) == 1, f"{rel}: expected one canonical link, got {canonicals}"
        href = canonicals[0]["href"]
        assert href.startswith("https://"), f"{rel}: canonical link is not absolute: {href}"
        if entry["source"] != "stub":
            assert href == G.collection_url(entry), (
                f"{rel}: canonical should be the upstream collection.json, got {href}"
            )


def test_nested_collections_have_local_readme_and_agents():
    """PTL-FIL-001/002/003: every projection carries its own mirrored docs.

    `tools/build_collections.py` fetches the upstream README.md/AGENTS.md and
    writes them beside the projection, with `describedby`/`agents` pointing at
    them RELATIVELY (`./README.md`, `./AGENTS.md`) rather than upstream. Each
    MIRRORED file (a projection's — a stub's docs are hand-authored here, not
    mirrored, so they carry no such line) also carries a one-line provenance
    blockquote naming the upstream collection.json as canonical.
    """
    offenders = []
    for group_id, entry, path, doc in nested_collections():
        rel = path.relative_to(CATALOG)
        dir_ = path.parent
        links = {lnk.get("rel"): lnk.get("href") for lnk in doc["links"]}
        for file_rel, href_rel in (("describedby", "./README.md"), ("agents", "./AGENTS.md")):
            href = links.get(file_rel)
            if href != href_rel:
                offenders.append(f"{rel}: {file_rel} href is {href!r}, expected {href_rel!r}")
                continue
            doc_path = dir_ / href_rel.lstrip("./")
            if not doc_path.exists():
                offenders.append(f"{rel}: {href_rel} does not exist on disk")
                continue
            if entry["source"] == "stub":
                continue  # hand-authored here; no "mirrored from" provenance line
            text = doc_path.read_text()
            if not any("Mirrored from the" in line for line in text.splitlines()[:5]):
                offenders.append(f"{rel}: {href_rel} has no provenance line near the top")
    assert offenders == [], f"missing/misconfigured mirrored docs: {offenders}"


def test_nested_collection_asset_hrefs_are_absolute():
    """Bytes stay at the mirrors, so no asset href may be relative.

    A relative asset href in a nested copy would resolve against the 314maps
    base, where the file does not exist — the whole point of the projection is
    that only metadata moves.
    """
    offenders = []
    for _group_id, _entry, path, doc in nested_collections():
        rel = path.relative_to(CATALOG)
        for jsonpath, href in hrefs_in(doc.get("assets") or {}, "assets"):
            if not is_absolute(href):
                offenders.append(f"{rel}: {jsonpath} = {href}")
    assert offenders == [], f"relative asset hrefs in nested collections: {offenders}"


def test_nested_collection_links_are_absolute_except_structure():
    """Only `root`/`parent` (and a stub's own docs) may be relative, and must resolve."""
    allowed_relative = {"root", "parent", "describedby", "agents"}
    offenders = []
    for group_id, entry, path, doc in nested_collections():
        rel = path.relative_to(CATALOG)
        selfs = [lnk["href"] for lnk in doc["links"] if lnk.get("rel") == "self"]
        assert selfs == [G.nested_collection_url(group_id, entry)], (
            f"{rel}: self link should be this nested copy's URL, got {selfs}"
        )
        for lnk in doc["links"]:
            href = lnk.get("href") or ""
            if is_absolute(href):
                continue
            if lnk.get("rel") not in allowed_relative:
                offenders.append(f"{rel}: rel={lnk.get('rel')} href={href}")
                continue
            target = (path.parent / href).resolve()
            if not target.exists():
                offenders.append(f"{rel}: rel={lnk.get('rel')} dangles: {href}")
    assert offenders == [], f"bad relative links in nested collections: {offenders}"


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


def test_group_catalog_children_point_at_the_nested_copies():
    """Group children are absolute URLs into THIS product's own base.

    Since the nested projections exist, a group's children are the collection
    pages the app can actually open — `{CATALOG_BASE}/<group>/<index_id>/
    collection.json`, the shape the national stubs have always used (AGENTS.md,
    "National stubs", rule 4). Absolute, so the app's `resolveRel` passes them
    through unchanged, and each one must have a real file behind it.
    """
    expected_children = {}
    for group_id, entry in G.iter_collections(include_stubs=True):
        expected_children.setdefault(group_id, []).append(
            G.nested_collection_url(group_id, entry)
        )
    for group_id, group in G.GROUP_MAP.items():
        doc = json.loads((CATALOG / group_id / "catalog.json").read_text())
        assert doc["id"] == group_id
        assert doc["stac_version"] == G.STAC_VERSION
        rels = {lnk.get("rel") for lnk in doc["links"]}
        assert {"root", "parent"} <= rels, f"{group_id} missing root/parent links"
        children = [lnk["href"] for lnk in doc["links"] if lnk.get("rel") == "child"]
        assert children == expected_children[group_id], (
            f"{group_id} child links are not the nested copies: {children}"
        )
        for href in children:
            assert href.startswith(G.CATALOG_BASE + "/"), (
                f"{group_id} child link is not nested under this product: {href}"
            )
            local = CATALOG / href[len(G.CATALOG_BASE) + 1:]
            assert local.exists(), f"{group_id} child link has no local file: {href}"
        for lnk in doc["links"]:
            if lnk.get("rel") in ("root", "parent"):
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


def test_group_catalogs_have_local_readme_and_agents():
    """The ten group dirs carry their own generated README.md/AGENTS.md.

    Clears the group-level half of PTL-FIL-001 (20 findings: 2 files missing
    x 10 groups). `tools/build_groups.py` generates them from GROUP_MAP; the
    group `catalog.json` links to them relatively.
    """
    offenders = []
    for group_id in G.group_ids():
        group_dir = CATALOG / group_id
        doc = json.loads((group_dir / "catalog.json").read_text())
        links = {lnk.get("rel"): lnk.get("href") for lnk in doc["links"]}
        for file_rel, href_rel, filename in (
            ("describedby", "./README.md", "README.md"),
            ("agents", "./AGENTS.md", "AGENTS.md"),
        ):
            if links.get(file_rel) != href_rel:
                offenders.append(f"{group_id}: {file_rel} href is {links.get(file_rel)!r}")
            if not (group_dir / filename).exists():
                offenders.append(f"{group_id}: missing {filename}")
    assert offenders == [], f"group dirs missing docs: {offenders}"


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


# --- the slow ones: every URL the app will fetch ----------------------------
#
# BUILD AND TEST ORDER. Since the nested projections exist, `collections[].href`
# and every group `child` link point into this product's OWN published base, so
# these three checks only pass against what is already on Source Cooperative.
# The order for a change that touches the catalog is:
#
#   1. build          build_collections.py -> build_groups.py -> build_index.py
#   2. test offline   python3 tests/test_index.py --offline      (or 314MAPS_SKIP_NETWORK=1)
#   3. publish        aws s3 cp --recursive catalog/ s3://tge-labs/314maps/
#   4. test live      python3 tests/test_index.py
#
# Step 2 proves every nested href has a file behind it locally
# (`test_every_mapped_collection_exists_locally`), which is what makes step 3
# safe to run before anything has verified the URLs over HTTP.


@pytest.mark.skipif(SKIP_NETWORK, reason="314MAPS_SKIP_NETWORK=1")
def test_all_index_urls_return_200(index):
    """Every href/data/thumbnail in index.json is live: nested here, bytes upstream.

    `KNOWN_UPSTREAM_404` is excluded — an upstream catalog declaring an asset
    it did not publish is an upstream bug, not this catalog's.
    """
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


@pytest.mark.skipif(SKIP_NETWORK, reason="314MAPS_SKIP_NETWORK=1")
def test_all_nested_collection_urls_return_200():
    """Every collection page the app can route to is published and serves 200.

    This is the check that would have caught the bug the projections fix: the
    app's dataset routes are `<group>/<index_id>/collection.json` under its own
    base, and before the projections existed every one of them 404ed.
    """
    urls = [
        G.nested_collection_url(group_id, entry)
        for group_id, entry in G.iter_collections(include_stubs=True)
    ]
    failures = check_urls(sorted(set(urls)))
    assert failures == {}, (
        "unreachable nested collection URLs (publish catalog/ first):\n"
        + "\n".join(f"  {reason}  {url}" for url, reason in sorted(failures.items()))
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
        ("F6: every mapped collection.json exists", test_every_mapped_collection_exists_locally, ()),
        ("nested collections carry a canonical link", test_nested_collections_have_canonical_link, ()),
        ("nested collections have local README/AGENTS", test_nested_collections_have_local_readme_and_agents, ()),
        ("nested collection asset hrefs are absolute", test_nested_collection_asset_hrefs_are_absolute, ()),
        ("nested collection links are absolute except structure", test_nested_collection_links_are_absolute_except_structure, ()),
        ("root children resolve locally", test_root_catalog_children_resolve_locally, ()),
        ("group children point at the nested copies", test_group_catalog_children_point_at_the_nested_copies, ()),
        ("group catalogs have local README/AGENTS", test_group_catalogs_have_local_readme_and_agents, ()),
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
        checks.append(("every nested collection URL returns 200", test_all_nested_collection_urls_return_200, ()))

    failed = 0
    skipped = 0
    for name, fn, args in checks:
        try:
            fn(*args)
        except pytest.skip.Exception as exc:  # a check that needs a local clone
            skipped += 1
            print(f"skip  {name}\n      {exc}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {name}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"ERROR {name}\n      {type(exc).__name__}: {exc}")
        else:
            print(f"ok    {name}")
    tail = f", {skipped} skipped" if skipped else ""
    print(f"\n{len(checks) - failed - skipped}/{len(checks)} checks passed{tail}.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
