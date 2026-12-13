#!/usr/bin/env python3
"""Renders St. Louis-region thumbnails for the 7 national stub collections.

314maps is a thin catalog: no data bytes, including images, ever land under
`catalog/` (see AGENTS.md, "The one rule that matters", and
`tests/test_index.py::test_catalog_holds_no_data_bytes`, which scans the
`catalog/` tree on disk for `.jpg`/`.png` regardless of what git tracks). So
this script never writes into `catalog/`. It renders into `--out-dir`
(default `build/thumbnails/`, gitignored, outside `catalog/`) at the same
`<group>/<id>/thumbnail.jpg` layout the published bucket uses, so the caller
can `aws s3 cp` each file straight to `s3://tge-labs/314maps/<group>/<id>/
thumbnail.jpg` without ever touching the git-tracked tree.

Every one of the 7 stubs describes a *national* dataset, so a naive render
of its `data` asset shows the whole country — misleading on a St. Louis
card. Every function below instead renders the ST. LOUIS REGION view:
either the dataset's own St. Louis rows (fema-nfhl-mo, usa-structures-mo),
or a filtered slice of its single national file (fema-nri,
fema-disaster-declarations, census-acs-national, cdc-places-national),
reusing the exact DuckDB access patterns documented in each stub's own
AGENTS.md. A faint rendering of the St. Louis County and City of St. Louis
boundaries (from the county/city open-data mirrors this product already
links to) is drawn on top of every map for context and a consistent style
family across all 7.

Deterministic: each render queries the same remote files with the same
filters every time; the only thing that can change the output bytes is an
upstream data update (same caveat every stub's AGENTS.md already documents
for its own numbers).

Usage
-----
    python3 tools/make_stub_thumbnails.py                  # render all 7
    python3 tools/make_stub_thumbnails.py fema-nfhl-mo      # render one
    python3 tools/make_stub_thumbnails.py --out-dir /tmp/x  # custom output

Requires duckdb, pyarrow, geopandas/shapely, matplotlib+Pillow (see the geo
micromamba environment this product's AGENTS.md points at).
"""

import argparse
import sys
import time
from pathlib import Path

import duckdb
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = REPO_ROOT / "build" / "thumbnails"

# St. Louis region window, shared by every stub's AGENTS.md worked query.
REGION_BBOX = (-90.75, 38.35, -89.95, 38.95)  # xmin, ymin, xmax, ymax

# 3:2 landscape at DPI 100 -> 1024x683 px, matching the house card shape.
FIG_W_IN, FIG_H_IN = 10.24, 6.83
DPI = 100
JPEG_QUALITY = 85

BG_COLOR = "#f3f0e8"
COUNTY_LINE_COLOR = "#8a8275"
CITY_LINE_COLOR = "#5c554a"

COUNTY_BOUNDARY_URL = (
    "https://data.source.coop/tge-labs/st-louis-county-open-data-mirror/"
    "urban-planning/county-boundary/county-boundary.parquet"
)
CITY_BOUNDARY_URL = (
    "https://data.source.coop/tge-labs/st-louis-open-data-mirror/"
    "urban-development-and-planning/city-boundary/city-boundary.parquet"
)

# The St. Louis metro counties used by the county-level stubs (fema-nri,
# fema-disaster-declarations): the Missouri side of REGION_BBOX plus the nine
# counties that ring it, so the choropleth reads as a metro, not one dot.
# STCOFIPS / county_geoid share the same 5-digit state+county FIPS shape.
METRO_COUNTY_FIPS = [
    "29510",  # St. Louis city, MO (independent city)
    "29189",  # St. Louis County, MO
    "29183",  # St. Charles, MO
    "29099",  # Jefferson, MO
    "29071",  # Franklin, MO
    "29113",  # Lincoln, MO
    "29219",  # Warren, MO
    "17119",  # Madison, IL
    "17163",  # St. Clair, IL
    "17133",  # Monroe, IL
    "17027",  # Clinton, IL
]

# The same tract-level region the task's census-acs-national / cdc-places-
# national design calls for: the 5-digit county-FIPS prefixes of St. Louis
# city/County, St. Charles, Jefferson (MO) and Madison, St. Clair (IL).
TRACT_COUNTY_PREFIXES = ["29189", "29510", "29183", "29099", "17119", "17163"]


def connect():
    con = duckdb.connect()
    con.execute("SET memory_limit='16GB'")
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute("INSTALL spatial; LOAD spatial;")
    return con


def gdf_from_wkb(df, wkb_col="wkb", crs="EPSG:4326"):
    """Build a GeoDataFrame from a DuckDB result carrying an ST_AsWKB column.

    Every geometry here (NAD83 for the FEMA stubs, OGC:CRS84/WGS84 for the
    rest) is plotted as given, matplotlib-only, no reprojection: the shift
    between NAD83 and WGS84 is nominal at this scale, the same call each
    stub's own AGENTS.md already makes for its numbers.
    """
    wkb_bytes = [bytes(v) for v in df[wkb_col]]
    geom = gpd.GeoSeries.from_wkb(wkb_bytes, crs=crs)
    return gpd.GeoDataFrame(df.drop(columns=[wkb_col]), geometry=geom, crs=crs)


def new_axes():
    fig, ax = plt.subplots(figsize=(FIG_W_IN, FIG_H_IN), dpi=DPI)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(REGION_BBOX[0], REGION_BBOX[2])
    ax.set_ylim(REGION_BBOX[1], REGION_BBOX[3])
    ax.set_axis_off()
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax


def draw_region_context(ax, con):
    """Faint St. Louis County + City of St. Louis outlines, drawn on top.

    Pulled live from the two open-data mirrors 314maps already links to
    (county-boundary, city-boundary) -- the same "subtle light basemap"
    context on every one of the 6 thumbnails, so the family reads as one
    style and every card is recognizably St. Louis regardless of what data
    layer sits underneath.
    """
    for url, color, lw in (
        (COUNTY_BOUNDARY_URL, COUNTY_LINE_COLOR, 0.8),
        (CITY_BOUNDARY_URL, CITY_LINE_COLOR, 1.1),
    ):
        try:
            df = con.execute(
                f"SELECT ST_AsWKB(geometry) AS wkb FROM read_parquet('{url}')"
            ).df()
            gdf = gdf_from_wkb(df)
            gdf.boundary.plot(ax=ax, color=color, linewidth=lw, zorder=5)
        except Exception as exc:  # pragma: no cover - network/style only
            print(f"  (context layer {url} failed: {exc})", file=sys.stderr)


def save_jpeg(fig, out_path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        out_path,
        format="jpg",
        dpi=DPI,
        pil_kwargs={"quality": JPEG_QUALITY, "optimize": True},
    )
    plt.close(fig)


# --- per-stub renderers ------------------------------------------------------


def render_fema_nfhl_mo(con, out_path):
    """Flood zones from the 5 region deliveries, colored by risk class.

    Reuses the worked query from the stub's own AGENTS.md: the 5 county
    deliveries that cover the region, filtered on the bbox covering column
    before touching geometry. Every piece is plotted, not just `piece_id = 0`
    -- a zone's full outline is the union of ALL its pieces (piece_id = 0 is
    only the right filter for *counting* zones without double-counting, per
    the stub's AGENTS.md; using it here would silently drop most of a
    multi-piece zone's area).
    """
    urls = ",".join(
        f"'https://parquetry.geomermaids.com/nfhl/latest/state=MO/{d}.parquet'"
        for d in ("29189C", "29183C", "29099C", "29071C", "29113C")
    )
    df = con.execute(
        f"""
        SELECT risk, zone_subtype, ST_AsWKB(geometry) AS wkb
        FROM read_parquet([{urls}])
        WHERE bbox.xmin < {REGION_BBOX[2]} AND bbox.xmax > {REGION_BBOX[0]}
          AND bbox.ymin < {REGION_BBOX[3]} AND bbox.ymax > {REGION_BBOX[1]}
        """
    ).df()
    gdf = gdf_from_wkb(df, crs="EPSG:4269")

    fig, ax = new_axes()
    is_floodway = gdf["zone_subtype"] == "FLOODWAY"
    layers = (
        ("0.2 percent flood zone", "#a9cde6", 1),
        ("1 percent flood zone", "#2f6ca3", 2),
    )
    for risk, color, z in layers:
        sel = gdf[(gdf["risk"] == risk) & (~is_floodway)]
        if len(sel):
            sel.plot(ax=ax, color=color, linewidth=0, zorder=z)
    floodway = gdf[is_floodway]
    if len(floodway):
        floodway.plot(
            ax=ax, facecolor="#123a5e", edgecolor="#123a5e", hatch="///",
            linewidth=0.3, zorder=3,
        )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(gdf)


def render_usa_structures_mo(con, out_path):
    """Hexbin density of the ~679k region structure footprints.

    Too many footprints to draw individually on a thumbnail (the stub's own
    AGENTS.md calls this out), so this reads only each footprint's bbox
    center -- no geometry parsing, no polygon fill -- and bins it.
    """
    df = con.execute(
        f"""
        SELECT (bbox.xmin + bbox.xmax) / 2 AS x, (bbox.ymin + bbox.ymax) / 2 AS y
        FROM read_parquet(
          'https://parquetry.geomermaids.com/structures/latest/state=MO/structures.parquet'
        )
        WHERE bbox.xmin < {REGION_BBOX[2]} AND bbox.xmax > {REGION_BBOX[0]}
          AND bbox.ymin < {REGION_BBOX[3]} AND bbox.ymax > {REGION_BBOX[1]}
        """
    ).df()

    fig, ax = new_axes()
    # hexbin's `extent` is (left, right, bottom, top) == (xmin, xmax, ymin,
    # ymax), NOT the (xmin, ymin, xmax, ymax) order REGION_BBOX uses.
    hexbin_extent = (REGION_BBOX[0], REGION_BBOX[2], REGION_BBOX[1], REGION_BBOX[3])
    ax.hexbin(
        df["x"], df["y"], gridsize=70, cmap="YlOrRd", mincnt=1,
        extent=hexbin_extent, bins="log", linewidths=0.0, zorder=2,
    )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(df)


def render_fema_nri(con, out_path):
    """Choropleth of RISK_SCORE for the metro's MO + IL counties.

    The National Risk Index's `counties` file carries its own county
    geometry (confirmed: a `geometry` column, unlike the county-level
    disaster-rollup asset's separate TIGER join), so this is a direct
    choropleth with no join needed.
    """
    in_clause = ",".join(f"'{c}'" for c in METRO_COUNTY_FIPS)
    df = con.execute(
        f"""
        SELECT STCOFIPS, RISK_SCORE, ST_AsWKB(geometry) AS wkb
        FROM read_parquet('https://parquetry.geomermaids.com/nri/v1.20/counties.parquet')
        WHERE STCOFIPS IN ({in_clause})
        """
    ).df()
    gdf = gdf_from_wkb(df)

    fig, ax = new_axes()
    gdf.plot(
        ax=ax, column="RISK_SCORE", cmap="OrRd", edgecolor="white",
        linewidth=0.6, zorder=2,
    )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(gdf)


def render_fema_disaster_declarations(con, out_path):
    """Choropleth of declaration counts for the metro's counties.

    Non-spatial by design in the stub's own `data` asset, so this uses the
    `county-rollup` asset instead -- already joined to TIGER county geometry,
    exactly as the stub's AGENTS.md documents as "the map-ready version".
    """
    in_clause = ",".join(f"'{c}'" for c in METRO_COUNTY_FIPS)
    df = con.execute(
        f"""
        SELECT county_geoid, declarations_since_2000_excl_biological AS declarations,
               ST_AsWKB(geometry) AS wkb
        FROM read_parquet(
          'https://data.source.coop/portolan-mirrors/us-federal-data/hazards/'
          'fema_disaster_declarations/fema_disaster_declarations_county_rollup.parquet'
        )
        WHERE county_geoid IN ({in_clause})
        """
    ).df()
    gdf = gdf_from_wkb(df, crs="EPSG:4269")

    fig, ax = new_axes()
    gdf.plot(
        ax=ax, column="declarations", cmap="BuPu", edgecolor="white",
        linewidth=0.6, zorder=2,
    )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(gdf)


def render_census_acs_national(con, out_path):
    """Tract choropleth of the uninsured share, for the region's tracts.

    `tract-wellbeing` is one national file but already carries tract
    geometry (unlike cdc-places-national's main table), so this is a direct
    choropleth filtered by the GEOID county prefixes, the same filter shape
    as the stub's own AGENTS.md worked query.
    """
    like_clause = " OR ".join(f"geoid LIKE '{c}%'" for c in TRACT_COUNTY_PREFIXES)
    df = con.execute(
        f"""
        SELECT geoid, pct_uninsured, ST_AsWKB(geometry) AS wkb
        FROM read_parquet(
          'https://data.source.coop/portolan-mirrors/us-census-catalog/'
          'tracts/tract-wellbeing/tract-wellbeing.parquet'
        )
        WHERE {like_clause}
        """
    ).df()
    gdf = gdf_from_wkb(df)

    fig, ax = new_axes()
    gdf.plot(
        ax=ax, column="pct_uninsured", cmap="YlGn", edgecolor="none", zorder=2,
    )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(gdf)


def render_cdc_places_national(con, out_path):
    """Tract choropleth of diabetes prevalence, for the region's tracts.

    `places_tract` has no polygon geometry of its own (its own AGENTS.md
    says so: join on `geoid` to TIGER for mapping). Rather than a separate
    TIGER fetch, this joins straight to `tract-wellbeing`'s tract polygons
    (`census-acs-national`'s own data asset) on the same 11-digit tract
    GEOID both collections share -- one fewer host to depend on, same join
    key, same vintage cartographic boundary.
    """
    like_clause = " OR ".join(f"p.geoid LIKE '{c}%'" for c in TRACT_COUNTY_PREFIXES)
    df = con.execute(
        f"""
        SELECT p.geoid, p.diabetes_crudeprev, ST_AsWKB(a.geometry) AS wkb
        FROM read_parquet(
          'https://data.source.coop/portolan-mirrors/us-federal-data/'
          'health/places_tract/places_tract.parquet'
        ) p
        JOIN read_parquet(
          'https://data.source.coop/portolan-mirrors/us-census-catalog/'
          'tracts/tract-wellbeing/tract-wellbeing.parquet'
        ) a ON p.geoid = a.geoid
        WHERE {like_clause}
        """
    ).df()
    gdf = gdf_from_wkb(df)

    fig, ax = new_axes()
    gdf.plot(
        ax=ax, column="diabetes_crudeprev", cmap="RdPu", edgecolor="none", zorder=2,
    )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(gdf)


def render_census_tract_income(con, out_path):
    """Tract choropleth of median household income, for the region's tracts.

    `tract-income` carries its own `geometry` column, but this joins
    `median_hh_income` to geometry from `census-acs-national`'s own data
    asset (`tract-wellbeing`) instead, by `geoid` -- the same join pattern
    `render_cdc_places_national` uses, kept consistent across this group's
    renderers rather than adding a second, income-specific geometry read.
    """
    like_clause = " OR ".join(f"i.geoid LIKE '{c}%'" for c in TRACT_COUNTY_PREFIXES)
    df = con.execute(
        f"""
        SELECT i.geoid, i.median_hh_income, ST_AsWKB(a.geometry) AS wkb
        FROM read_parquet(
          'https://data.source.coop/portolan-mirrors/us-census-catalog/'
          'tracts/tract-income/tract-income.parquet'
        ) i
        JOIN read_parquet(
          'https://data.source.coop/portolan-mirrors/us-census-catalog/'
          'tracts/tract-wellbeing/tract-wellbeing.parquet'
        ) a ON i.geoid = a.geoid
        WHERE {like_clause}
        """
    ).df()
    gdf = gdf_from_wkb(df)

    fig, ax = new_axes()
    gdf.plot(
        ax=ax, column="median_hh_income", cmap="viridis", edgecolor="none", zorder=2,
    )
    draw_region_context(ax, con)
    save_jpeg(fig, out_path)
    return len(gdf)


RENDERERS = {
    "environment-and-risk/fema-nfhl-mo": render_fema_nfhl_mo,
    "environment-and-risk/usa-structures-mo": render_usa_structures_mo,
    "environment-and-risk/fema-nri": render_fema_nri,
    "environment-and-risk/fema-disaster-declarations": render_fema_disaster_declarations,
    "people-and-equity/census-acs-national": render_census_acs_national,
    "people-and-equity/cdc-places-national": render_cdc_places_national,
    "people-and-equity/census-tract-income": render_census_tract_income,
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stubs", nargs="*",
        help="stub ids to render (e.g. fema-nfhl-mo); default: all 7",
    )
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args(argv)

    wanted = set(args.stubs) or None
    con = connect()
    for path, renderer in RENDERERS.items():
        stub_id = path.rsplit("/", 1)[1]
        if wanted and stub_id not in wanted:
            continue
        out_path = args.out_dir / path / "thumbnail.jpg"
        t0 = time.time()
        n = renderer(con, out_path)
        print(f"{stub_id}: {n} rows -> {out_path} ({time.time() - t0:.1f}s, "
              f"{out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
