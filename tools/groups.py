#!/usr/bin/env python3
"""Single source of truth for the 314maps thin root catalog taxonomy.

314maps is a *thin* root catalog: it holds a root `catalog.json`, one
`catalog.json` per group, and an `index.json`. It holds **zero data bytes**.
Every collection lives in an upstream Portolan catalog (city, county, or a
national mirror) and is referenced by absolute URL.

Everything in this product is generated from `GROUP_MAP` below:

* `tools/build_groups.py` emits `catalog/catalog.json` and
  `catalog/<group>/catalog.json`.
* `tools/build_index.py` emits `catalog/index.json`.
* `tests/test_index.py` checks the emitted files against this map.

Schema
------
``GROUP_MAP[group_id]``
    ``title``        human label shown in the browser sidebar / home cards
    ``description``  one-paragraph group blurb (shown under the card)
    ``collections``  ordered list of collection entries

Collection entry
    ``source``          ``"city"`` | ``"county"`` | ``"stub"`` (see SOURCES)
    ``upstream_group``  the group directory inside the upstream catalog
    ``id``              the collection directory slug inside that group
    ``index_id``        optional override for the id used in ``index.json``
                        and in the browser URL. Required when two upstream
                        catalogs ship the same slug (``zip-codes``,
                        ``streets``, ``zoning``), because the consuming app
                        keys datasets by this id and it must be globally
                        unique across the whole product.

Note on upstream STAC ids: both upstream catalogs set a collection's STAC
``id`` to ``"<group>/<slug>"`` (e.g. ``"urban-planning/zoning"``). That is not
usable as an index entry id, so index ids are derived from the slug here, not
copied from upstream metadata.
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _find_local(repo_name: str):
    """Locate a local clone of an upstream catalog repo, or return None.

    Only used to read upstream titles offline; the builds fall back to the
    published catalogs over HTTP when no clone is present. Override the search
    root with ``STL_CATALOG_REPOS=/path/to/dir-of-clones``.
    """
    candidates = []
    env = os.environ.get("STL_CATALOG_REPOS")
    if env:
        candidates.append(Path(env) / repo_name)
    candidates += [
        REPO_ROOT.parent / repo_name,
        REPO_ROOT.parent.parent / "repos" / repo_name,
        REPO_ROOT.parent / "repos" / repo_name,
        REPO_ROOT.parent.parent / repo_name,
    ]
    for cand in candidates:
        if (cand / "catalog").is_dir():
            return (cand / "catalog").resolve()
    return None

# --- this product -----------------------------------------------------------

CATALOG_ID = "314maps"
CATALOG_TITLE = "314maps — St. Louis Open Data"
CATALOG_BASE = "https://data.source.coop/tge-labs/314maps"
BROWSER_URL = "https://research.taylorgeospatial.org/314maps/"
PORTOLAN_EXTENSION = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
STAC_VERSION = "1.1.0"

CATALOG_DESCRIPTION = (
    "Cloud-native geospatial and civic open data for the St. Louis region, "
    "organized into ten browsable topic groups. 314maps is a thin index: it "
    "carries no data of its own and links straight through to the catalogs "
    "that do — the "
    "[City of St. Louis open data mirror](https://source.coop/tge-labs/st-louis-open-data-mirror) "
    "(68 collections from the city's open data portal, ArcGIS services, and "
    "Overture Maps extracts), the "
    "[St. Louis County open data mirror](https://source.coop/tge-labs/st-louis-county-open-data-mirror) "
    "(13 collections from the county GIS Service Center), and national "
    "federal mirrors (Census ACS, CDC PLACES, FEMA flood and risk, USA "
    "Structures) covering the wider metro. Every collection is GeoParquet, "
    "PMTiles, or ZSTD Parquet with STAC metadata, queryable in place with "
    "DuckDB. Browse it in the [314maps data browser](https://research.taylorgeospatial.org/314maps/). "
    "Not an official City of St. Louis or St. Louis County service."
)

# --- upstream catalogs ------------------------------------------------------

SOURCES = {
    "city": {
        "title": "City of St. Louis Open Data (Cloud-Native Mirror)",
        "base": "https://data.source.coop/tge-labs/st-louis-open-data-mirror",
        # Local clone, used by build_groups/build_index to read titles offline.
        "local": _find_local("portolan-catalog-stlouis"),
        # Used when a collection declares no provider with the producer role.
        "producer_fallback": "City of St. Louis",
    },
    "county": {
        "title": "St. Louis County Open Data (Cloud-Native Mirror)",
        "base": "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror",
        "local": _find_local("portolan-catalog-stlouis-county"),
        "producer_fallback": "St. Louis County",
    },
    # National mirrors. The conformance spike (see AGENTS.md, "National stubs")
    # settled the format: a stub is a metadata-only collection.json authored in
    # THIS product, whose data-role assets are absolute URLs into the catalog
    # that actually hosts the bytes. So a stub's `base` is this catalog's own
    # published base, and its "local clone" is this repository's catalog/ tree.
    # Stubs stay behind include_stubs (default False) until the taxonomy owner
    # turns them on.
    "stub": {
        "title": "National open data mirrors",
        "base": CATALOG_BASE,
        "local": REPO_ROOT / "catalog",
        "producer_fallback": "United States federal government",
    },
}

# ---------------------------------------------------------------------------
# National metadata-only stub collections.
#
# `authored` entries have a hand-written collection.json under
# `catalog/<group>/<id>/` and are wired into GROUP_MAP below, gated on
# include_stubs. All six are authored as of 2026-12-12 (see
# `catalog/environment-and-risk/fema-nfhl-mo/` for the worked example and
# AGENTS.md, "National stubs", for the rules a new one would follow).
#
# A stub's `upstream_group` is the directory it sits in, which for a stub is
# this catalog's own group id — that is what makes upstream_path() and
# collection_url() work for stubs unchanged.
#
# They are metadata-only by definition: 314maps stays thin, so a stub must
# never carry data bytes in this product. Its data-role assets are absolute
# URLs into the catalog that hosts them.
# ---------------------------------------------------------------------------
NATIONAL_STUBS = [
    {"source": "stub", "group": "people-and-equity", "id": "census-acs-national",
     "title": "American Community Survey (National)", "authored": True},
    {"source": "stub", "group": "people-and-equity", "id": "cdc-places-national",
     "title": "CDC PLACES (National)", "authored": True},
    {"source": "stub", "group": "people-and-equity", "id": "census-tract-income",
     "title": "Median Household Income — Census Tracts (National)", "authored": True},
    {"source": "stub", "group": "environment-and-risk", "id": "fema-nfhl-mo",
     "title": "FEMA National Flood Hazard Layer (Missouri)", "authored": True},
    {"source": "stub", "group": "environment-and-risk", "id": "fema-nri",
     "title": "FEMA National Risk Index", "authored": True},
    {"source": "stub", "group": "environment-and-risk", "id": "usa-structures-mo",
     "title": "USA Structures (Missouri)", "authored": True},
    {"source": "stub", "group": "environment-and-risk", "id": "fema-disaster-declarations",
     "title": "FEMA Disaster Declarations", "authored": True},
]

# --- the taxonomy -----------------------------------------------------------
#
# Every one of the 68 city + 13 county collections on disk appears exactly
# once. Group order here is the order groups appear in the root catalog, in
# index.json `subcatalogs`, and therefore on the browser home page.
#
# This started as the 8 groups in the original brief. `civic-and-boundaries`
# was overloaded (32 of 80 collections), so two groups were split out of it
# per the brief's explicit latitude: `economy-and-business` (licenses,
# districts, incentives, places) and `community-and-culture` (schools, parks,
# historic resources, neighborhood organizations). The original 8 group ids
# are unchanged, so no existing group path breaks.

GROUP_MAP = {
    "property-and-land": {
        "title": "Property & Land",
        "description": (
            "Parcels and their history, zoning, land use, city blocks, property "
            "sales and tax records, tax abatements, and the Overture address "
            "and building-footprint extracts that sit on top of them — for the "
            "City of St. Louis and for unincorporated St. Louis County."
        ),
        "collections": [
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "parcels"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "parcels-history"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "land-use"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "zoning"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "city-blocks"},
            {"source": "city", "upstream_group": "housing", "id": "property-sales"},
            {"source": "city", "upstream_group": "government", "id": "property-taxes"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "tax-abated-parcels"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "overture-addresses"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "overture-buildings"},
            {"source": "county", "upstream_group": "urban-planning", "id": "zoning",
             "index_id": "stlouis-county-zoning"},
            {"source": "city", "upstream_group": "government", "id": "stlouis-gazetteer"},
        ],
    },
    "vacancy-and-blight": {
        "title": "Vacancy & Blight",
        "description": (
            "Land Reutilization Authority holdings, the city's parcel-level "
            "vacancy composite, the Building Division's vacant-building "
            "register, demolition permits, and the Market Value Analysis — "
            "the layers used together to map abandonment, blight, and "
            "reinvestment potential across St. Louis."
        ),
        "collections": [
            {"source": "city", "upstream_group": "housing", "id": "lra-property"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "vacancy-composite"},
            {"source": "city", "upstream_group": "housing", "id": "market-value-analysis"},
            {"source": "city", "upstream_group": "housing", "id": "demolition-permits"},
            # The Building Division's vacant-building register, with its
            # violations and invoices. Not in the app's pending-id drafts, so
            # placed here rather than in housing-and-permits: it is an
            # inventory of vacant structures, which is this group's subject,
            # not a permit trail.
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "vacant-buildings"},
        ],
    },
    "housing-and-permits": {
        "title": "Housing & Permits",
        "description": (
            "Occupancy, electrical, mechanical, plumbing and building permit "
            "records from the City of St. Louis Building Division, with the "
            "inspections that follow them — the permit and enforcement trail "
            "behind construction, renovation, and reoccupation."
        ),
        "collections": [
            {"source": "city", "upstream_group": "housing", "id": "occupancy-permits"},
            {"source": "city", "upstream_group": "housing", "id": "electrical-permits"},
            {"source": "city", "upstream_group": "housing", "id": "mechanical-permits"},
            {"source": "city", "upstream_group": "housing", "id": "plumbing-permits"},
            {"source": "city", "upstream_group": "housing", "id": "building-permits"},
            {"source": "city", "upstream_group": "housing", "id": "mortgage-lending"},
            # Inspections, in the group the app's pending-id drafts assign
            # them to (DATASET_SUBCATALOGS: 'housing-and-permits').
            {"source": "city", "upstream_group": "housing", "id": "building-inspections"},
            {"source": "city", "upstream_group": "housing", "id": "housing-conservation-inspections"},
        ],
    },
    "safety-and-emergency": {
        "title": "Safety & Emergency",
        "description": (
            "SLMPD NIBRS crime incidents, police districts, outdoor warning "
            "siren locations, and 2025 tornado damage for the city, alongside "
            "St. Louis County 911 emergency service number zones, fire "
            "districts, county police patrol areas, and municipal police "
            "departments."
        ),
        "collections": [
            {"source": "city", "upstream_group": "law-safety-and-justice", "id": "crime"},
            {"source": "city", "upstream_group": "law-safety-and-justice", "id": "police-districts"},
            {"source": "city", "upstream_group": "law-safety-and-justice", "id": "siren-locations"},
            {"source": "city", "upstream_group": "law-safety-and-justice", "id": "tornado-damage-2025"},
            {"source": "city", "upstream_group": "law-safety-and-justice", "id": "tornado-assistance"},
            {"source": "county", "upstream_group": "emergency-communications", "id": "esn-boundaries"},
            {"source": "county", "upstream_group": "emergency-communications", "id": "fire-districts"},
            {"source": "county", "upstream_group": "police", "id": "patrol-areas"},
            {"source": "county", "upstream_group": "police", "id": "police-departments"},
        ],
    },
    "services-and-infrastructure": {
        "title": "Services & Infrastructure",
        "description": (
            "Citizens' Service Bureau 311 service requests, street "
            "centerlines and street permits, street sweeping routes, parking "
            "meters, bike infrastructure, lead service line risk, and the "
            "Overture transportation and infrastructure extracts — city and "
            "county."
        ),
        "collections": [
            {"source": "city", "upstream_group": "government", "id": "csb-311-requests"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "transit-stops"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "transit-routes"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "streets"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "street-permits"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "street-sweeping"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "parking-meters"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "bike-infrastructure"},
            {"source": "city", "upstream_group": "health", "id": "lead-service-lines"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "overture-infrastructure"},
            {"source": "city", "upstream_group": "transportation-infrastructure-and-utilities", "id": "overture-transportation"},
            {"source": "county", "upstream_group": "transportation", "id": "streets",
             "index_id": "stlouis-county-streets"},
        ],
    },
    "people-and-equity": {
        "title": "People & Equity",
        "description": (
            "American Community Survey estimates at tract and block-group "
            "level with margins of error, LODES jobs and commute flows, CDC "
            "PLACES health measures, 1930s HOLC redlining grades, and animal "
            "bite reports — the demographic, economic, and public-health "
            "context for everything else in the catalog."
        ),
        "collections": [
            {"source": "city", "upstream_group": "demographics", "id": "acs-block-groups"},
            {"source": "city", "upstream_group": "demographics", "id": "acs-tracts"},
            {"source": "city", "upstream_group": "demographics", "id": "cdc-places"},
            {"source": "city", "upstream_group": "demographics", "id": "holc-redlining"},
            {"source": "city", "upstream_group": "demographics", "id": "lodes-commutes"},
            {"source": "city", "upstream_group": "demographics", "id": "lodes-jobs"},
            {"source": "city", "upstream_group": "health", "id": "animal-bites"},
            # National stubs, authored in this product, data hosted elsewhere.
            # Only emitted with --include-stubs; off by default.
            {"source": "stub", "upstream_group": "people-and-equity", "id": "census-acs-national"},
            {"source": "stub", "upstream_group": "people-and-equity", "id": "cdc-places-national"},
            {"source": "stub", "upstream_group": "people-and-equity", "id": "census-tract-income"},
        ],
    },
    "environment-and-risk": {
        "title": "Environment & Risk",
        "description": (
            "Floodplains, flood control structures and MSD combined sewer "
            "overflow areas, the citywide street tree and Forest Park tree "
            "inventories, the Overture land, land cover, land use, and water "
            "extracts, and FEMA flood hazard areas for St. Louis County."
        ),
        "collections": [
            {"source": "city", "upstream_group": "environment", "id": "floodplain"},
            {"source": "city", "upstream_group": "environment", "id": "flood-controls"},
            # DATASET_SUBCATALOGS in the app's drafts assigns this group.
            {"source": "city", "upstream_group": "environment", "id": "msd-cso-areas"},
            {"source": "city", "upstream_group": "environment", "id": "canopy-height-2020"},
            {"source": "city", "upstream_group": "environment", "id": "city-trees"},
            {"source": "city", "upstream_group": "environment", "id": "forest-park-trees"},
            {"source": "city", "upstream_group": "environment", "id": "overture-land"},
            {"source": "city", "upstream_group": "environment", "id": "overture-land-cover"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "overture-land-use"},
            {"source": "city", "upstream_group": "environment", "id": "overture-water"},
            {"source": "county", "upstream_group": "natural-disaster-and-environmental", "id": "flood-hazard",
             "index_id": "stlouis-county-flood-hazard"},
            # National stubs, authored in this product, data hosted elsewhere.
            # Only emitted with --include-stubs; off by default.
            {"source": "stub", "upstream_group": "environment-and-risk", "id": "fema-nfhl-mo"},
            {"source": "stub", "upstream_group": "environment-and-risk", "id": "fema-nri"},
            {"source": "stub", "upstream_group": "environment-and-risk", "id": "usa-structures-mo"},
            {"source": "stub", "upstream_group": "environment-and-risk", "id": "fema-disaster-declarations"},
        ],
    },
    "economy-and-business": {
        "title": "Economy & Business",
        "description": (
            "Business licenses, the development-incentive geographies that "
            "shape where investment lands — community improvement districts, "
            "special business districts, TIF districts, qualified opportunity "
            "zones, tax sales, the Port Authority district — and the Overture "
            "places extract of businesses and points of interest."
        ),
        "collections": [
            {"source": "city", "upstream_group": "business-and-industry", "id": "business-licenses"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "community-improvement-districts"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "special-business-districts"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "tif-districts"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "opportunity-zones"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "tax-sales"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "port-authority-district"},
            {"source": "city", "upstream_group": "business-and-industry", "id": "overture-places"},
        ],
    },
    "civic-and-boundaries": {
        "title": "Civic & Boundaries",
        "description": (
            "The administrative geography of the region: city and county "
            "boundaries, neighborhoods, wards past and present, ZIP codes, "
            "election precincts, polling places and November 2024 results, "
            "county council districts, tax code boundaries, and the 88 "
            "municipalities of St. Louis County."
        ),
        "collections": [
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "city-boundary"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "neighborhoods"},
            {"source": "city", "upstream_group": "government", "id": "wards"},
            {"source": "city", "upstream_group": "government", "id": "wards-2010"},
            {"source": "city", "upstream_group": "government", "id": "zip-codes"},
            {"source": "city", "upstream_group": "government", "id": "election-precincts"},
            {"source": "city", "upstream_group": "government", "id": "election-results-nov-2024"},
            {"source": "city", "upstream_group": "government", "id": "polling-places"},
            {"source": "city", "upstream_group": "government", "id": "overture-divisions"},
            {"source": "county", "upstream_group": "urban-planning", "id": "county-boundary"},
            {"source": "county", "upstream_group": "urban-planning", "id": "municipal-boundaries"},
            {"source": "county", "upstream_group": "county-services", "id": "council-districts"},
            {"source": "county", "upstream_group": "county-services", "id": "tax-code-boundaries"},
            {"source": "county", "upstream_group": "county-services", "id": "zip-codes",
             "index_id": "stlouis-county-zip-codes"},
        ],
    },
    "community-and-culture": {
        "title": "Community & Culture",
        "description": (
            "Schools, city and county parks, local and national historic "
            "districts, individual historic landmarks, and the registered "
            "neighborhood organizations that represent St. Louis "
            "neighborhoods."
        ),
        "collections": [
            {"source": "city", "upstream_group": "education-and-training", "id": "schools"},
            {"source": "city", "upstream_group": "education-and-training", "id": "area-schools"},
            {"source": "city", "upstream_group": "leisure-and-culture", "id": "parks"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "historic-districts"},
            {"source": "city", "upstream_group": "urban-development-and-planning", "id": "historic-landmarks"},
            {"source": "city", "upstream_group": "community", "id": "neighborhood-organizations"},
            {"source": "county", "upstream_group": "parks", "id": "county-parks"},
        ],
    },
}


# --- helpers ----------------------------------------------------------------


def source_base(source: str) -> str:
    """Published base URL of the upstream catalog a collection comes from."""
    base = SOURCES[source]["base"]
    if not base:
        raise ValueError(f"source {source!r} has no published base URL yet")
    return base.rstrip("/")


def index_id(entry: dict) -> str:
    """Globally unique id for this collection in index.json / the app's URLs."""
    return entry.get("index_id") or entry["id"]


def upstream_path(entry: dict) -> str:
    """Path of the collection inside its upstream catalog, no leading slash."""
    return f"{entry['upstream_group']}/{entry['id']}"


def collection_url(entry: dict) -> str:
    """Absolute URL of the upstream collection.json this entry points at.

    This is where the metadata is *read from*: the city or county mirror for a
    city/county entry, and this product's own base for a stub (a stub has no
    upstream — it is authored here). It is NOT what the group catalogs and
    ``index.json`` link to; those use ``nested_collection_url`` below.
    """
    return f"{source_base(entry['source'])}/{upstream_path(entry)}/collection.json"


def nested_path(group_id: str, entry: dict) -> str:
    """Path of this collection *inside this product*, no leading slash.

    ``<group>/<index_id>`` — the path the 314maps app derives for a dataset by
    string concatenation, so a file must exist there (see F6 in
    ``build_groups.py``). For a stub this is identical to ``upstream_path``,
    because a stub's ``upstream_group`` is the group it sits in here.
    """
    return f"{group_id}/{index_id(entry)}"


def nested_collection_url(group_id: str, entry: dict) -> str:
    """Absolute URL of this collection's nested copy under the 314maps base.

    Every collection in this product — a national stub authored here, or a
    metadata-only projection of an upstream collection written by
    ``tools/build_collections.py`` — is reachable at this URL. The app refuses
    to open a STAC document that is not nested under its catalogUrl, and all
    of its internal dataset links resolve to exactly this shape.
    """
    return f"{CATALOG_BASE}/{nested_path(group_id, entry)}/collection.json"


def asset_url(entry: dict, href: str) -> str:
    """Resolve an upstream asset href (possibly relative) to an absolute URL."""
    if "://" in href:
        return href
    rel = href.lstrip("./")
    return f"{source_base(entry['source'])}/{upstream_path(entry)}/{rel}"


def local_collection_path(entry: dict):
    """Path to the upstream collection.json in a local clone, if available."""
    local = SOURCES[entry["source"]]["local"]
    if not local:
        return None
    return local / entry["upstream_group"] / entry["id"] / "collection.json"


def iter_collections(include_stubs: bool = True):
    """Yield ``(group_id, entry)`` for every mapped collection, in order."""
    for group_id, group in GROUP_MAP.items():
        for entry in group["collections"]:
            if entry["source"] == "stub" and not include_stubs:
                continue
            yield group_id, entry


def group_ids() -> list:
    return list(GROUP_MAP)


def expected_counts(include_stubs: bool = True) -> dict:
    """Collections per group, as the taxonomy declares them."""
    counts = {g: 0 for g in GROUP_MAP}
    for group_id, _entry in iter_collections(include_stubs=include_stubs):
        counts[group_id] += 1
    return counts


def validate() -> list:
    """Return a list of problems with the taxonomy (empty list means OK).

    Index ids and upstream paths are checked across *every* entry, stubs
    included: a stub is off by default but still owns its slug, and a
    collision that only appears under --include-stubs is still a defect. A
    stub is additionally required to have its hand-authored collection.json on
    disk in this product, since that file is what the build links to.
    """
    problems = []
    seen_index_ids = {}
    seen_upstream = {}
    for group_id, entry in iter_collections(include_stubs=True):
        if entry["source"] == "stub":
            path = local_collection_path(entry)
            if path is None or not path.exists():
                problems.append(
                    f"{group_id}/{entry['id']}: stub has no authored collection.json "
                    f"at {path}; author it or drop the GROUP_MAP entry"
                )
        if entry["source"] not in SOURCES:
            problems.append(f"{group_id}/{entry['id']}: unknown source {entry['source']!r}")
        iid = index_id(entry)
        if iid in seen_index_ids:
            problems.append(
                f"duplicate index id {iid!r} in {group_id} and {seen_index_ids[iid]}; "
                "add an explicit index_id override"
            )
        else:
            seen_index_ids[iid] = group_id
        key = (entry["source"], upstream_path(entry))
        if key in seen_upstream:
            problems.append(
                f"upstream {key[0]}:{key[1]} mapped twice ({seen_upstream[key]} and {group_id})"
            )
        else:
            seen_upstream[key] = group_id
    return problems


if __name__ == "__main__":
    problems = validate()
    counts = expected_counts()
    for gid, group in GROUP_MAP.items():
        print(f"{counts[gid]:3d}  {gid:30s} {group['title']}")
    print(f"{sum(counts.values()):3d}  TOTAL across {len(GROUP_MAP)} groups")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)
