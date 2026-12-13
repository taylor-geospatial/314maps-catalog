# AGENTS.md — Tree Canopy Height 2020 (1 m)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/collection.json) — canonical source.

The catalog's one **raster** collection: a single cloud-optimized GeoTIFF,
no GeoParquet, no PMTiles, no MapLibre style. Canopy height in whole metres
at about 0.9329 m on the ground, from the Meta / World Resources
Institute Canopy Height Model v2.

- **COG**: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/canopy-height-2020.tif`
- **Collection**: `https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/collection.json`
- **Grid**: EPSG:3857, 32,768 × 56,353 px,
  1.194328567 Web Mercator units per pixel
  (≈ 0.9329 m on the ground here), 256 × 256 internal tiles,
  8 overview levels
- **Band**: Byte, canopy height in metres. **Nodata 255.** 0 is a real
  value (no vegetation), so never treat 0 as missing.
- **Statistics** (embedded, exact, nodata excluded): min
  0, max 45, mean
  3.1336, stddev 6.0769, valid
  98.39%
- **Licence**: CC-BY-4.0 — the attribution is a condition. Reproduce it when
  you redistribute or publish a figure: *Meta and World Resources Institute (WRI) - 2026. Version 2 High Resolution Canopy Height Maps (CHMv2). Source imagery © 2016 Vantor.*

## The one rule for reading it

**Range-read it; do not download it.** It is 232 MB. GDAL,
rasterio and any COG reader will fetch only the tiles they need over
`/vsicurl/` or an HTTP range request, and the overviews mean a whole-city
view costs a few hundred kilobytes.

```bash
# one pixel, Forest Park interior
gdallocationinfo -valonly -wgs84 /vsicurl/https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/canopy-height-2020.tif -90.29350 38.63380

# header and statistics, no pixels
rio info https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/canopy-height-2020.tif
```

<!-- tests/check_published_docs.py runs python fences against the published
     catalog, but its runner installs only geopandas/pandas/pyarrow -- a
     rasterio import would fail there for want of the library, not the data.
     Both snippets below were run during the build instead; their output is
     the numbers in this file. -->
<!-- docs-check: skip -->
```python
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds

url = "https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/canopy-height-2020.tif"
with rasterio.open(url) as src:                     # EPSG:3857
    w, s, e, n = transform_bounds("EPSG:4326", src.crs,
                                  -90.2955, 38.6275, -90.2715, 38.6470)
    a = src.read(1, window=from_bounds(w, s, e, n, src.transform))
    a = a[a != 255]
    print(a.mean(), a.max(), (a > 3).mean())
```

## Spot checks

Read from this file, not asserted from elsewhere:

| Place | lon, lat | Pixel | 15 × 15 mean | 15 × 15 max |
|---|---|---:|---:|---:|
| Gateway Arch, the monument's plaza | -90.18488, 38.62453 | 0 m | 0.0 m | 0 m |
| Gateway Arch grounds, tree rows by the north pond | -90.18550, 38.62850 | 3 m | 3.87 m | 11 m |
| Forest Park, Kennedy Forest | -90.29350, 38.63380 | 9 m | 6.75 m | 11 m |
| Downtown, 11th at Chestnut | -90.19300, 38.62800 | 0 m | 0.0 m | 0 m |
| Mississippi, mid-channel east of the Arch | -90.17700, 38.62500 | 0 m | 0.0 m | 0 m |
| Downtown, 9th at Washington (inside a nodata patch) | -90.19200, 38.63200 | nodata | nodata | nodata |

The two Arch rows are the georeferencing check. They are 450 m apart on the
same landmark and they disagree the way the ground does: the monument's
plaza is bare, the tree rows by the north pond are not. A half-block offset
would show up as the two agreeing. The river row is the second check — open
water reads 0, with no nodata, so nodata here is not water. (The source
GeoTIFFs have been
reported as tagged `LOCAL_CS`; the two tiles this build reads carry real
EPSG:3857 GeoTIFF keys — `crs_override_applied` in
`staging/canopy-height/build-report.json` records that no `-a_srs` override
was needed. Check it again after any upstream re-release.)

## Canopy cover by neighborhood

The query behind the table in README.md — a real run, not a sketch. It reads
one window per neighborhood out of the COG and rasterizes the polygon:

<!-- docs-check: skip -->
```python
import duckdb, numpy as np, rasterio, shapely
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from pyproj import Transformer
from shapely import wkb

BASE = "https://data.source.coop/tge-labs/st-louis-open-data-mirror"
con = duckdb.connect(); con.execute("INSTALL httpfs; LOAD httpfs;")
hoods = con.execute(f"SELECT NHD_NAME, geometry FROM "
                    f"read_parquet('{BASE}/urban-development-and-planning/"
                    f"neighborhoods/neighborhoods.parquet')").fetchall()
tf = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
to3857 = lambda g: shapely.transform(
    g, lambda p: np.column_stack(tf.transform(p[:, 0], p[:, 1])))

with rasterio.open(f"{BASE}/environment/canopy-height-2020/canopy-height-2020.tif") as src:
    for name, geom in hoods:
        g = to3857(wkb.loads(bytes(geom)))
        win = from_bounds(*g.bounds, src.transform).round_offsets().round_lengths()
        win = win.intersection(Window(0, 0, src.width, src.height))
        a = src.read(1, window=win)
        inside = ~geometry_mask([g.__geo_interface__], a.shape,
                                src.window_transform(win))
        v = a[inside]; v = v[v != 255]
        # area in ground m2, not Mercator units: see the Quirks section
        km2 = v.size * (src.res[0] * np.cos(np.radians(geom.centroid.y))) ** 2 / 1e6
        print(name, round(float((v > 3).mean() * 100), 2),
              round(float(v.mean()), 2), round(km2, 2))
```

| Neighborhood | Canopy > 3 m | Mean height | Area |
|---|---:|---:|---:|
| Tower Grove Park | 48.2% | 6.58 m | 1.2 km² |
| Missouri Botanical Garden | 41.5% | 5.04 m | 0.3 km² |
| Carondelet Park | 40.2% | 4.34 m | 0.7 km² |
| O'Fallon Park | 31.3% | 4.33 m | 0.6 km² |
| Bellefontaine/Calvary Cemetery | 30.7% | 3.63 m | 3.5 km² |
| St. Louis Hills | 29.4% | 3.45 m | 3.1 km² |
| Compton Heights | 29.1% | 3.07 m | 0.7 km² |
| DeBaliviere Place | 28.5% | 3.25 m | 0.8 km² |
| Holly Hills | 28.3% | 2.91 m | 1.0 km² |
| Franz Park | 28.1% | 3.02 m | 1.0 km² |
| Skinker DeBaliviere | 26.7% | 2.90 m | 1.3 km² |
| Forest Park | 25.8% | 3.31 m | 5.5 km² |
| … | | | |
| Midtown | 2.8% | 0.22 m | 3.5 km² |
| Downtown | 2.7% | 0.24 m | 2.5 km² |
| Kosciusko | 1.3% | 0.12 m | 2.8 km² |

City-wide, inside the city line: **14.89%** of
the city's 168 km² is under canopy taller than 3 m,
mean height 1.571 m.

## The tornado baseline

The imagery behind these pixels was acquired 2019-04-10 → 2020-03-30. The
**16 May 2025** tornado cut across north and central St. Louis. This raster
is therefore the *before* image: difference a post-2025 canopy vintage
against it, inside the damage footprint, and the drop is tree loss. Nothing
in this collection measures the tornado itself — it is the baseline the
measurement needs.

## Cross-dataset

- `environment/city-trees` — the Forestry Division's **inventory** of
  planting sites (species, trunk diameter, condition). Join by location:
  sample this raster at each tree point to get a measured height beside the
  recorded diameter, or compare inventory density with canopy cover per
  neighborhood. An inventory counts stems the city maintains; this raster
  measures canopy regardless of ownership, so the two disagree on purpose.
- `environment/forest-park-trees` — the same, for Forest Park.
- `urban-development-and-planning/neighborhoods`, `government/wards` —
  the polygons for zonal statistics.
- `demographics/acs-*`, `demographics/holc-redlining` — canopy cover against
  income and the 1930s HOLC grades is the standard urban-heat equity
  question, and every layer it needs is in this catalog.

## Quirks

- **A Web Mercator "metre" is not a metre.** The pixel is
  1.194329 CRS units but about 0.9329 m on the
  ground at 38.6° N, because Mercator stretches by 1/cos(lat). Counting
  pixels and multiplying by 1.1943² gives the City of
  St. Louis an area of 276 km², against the 168 km²
  it really is. Scale by cos²(lat), or reproject to EPSG:26915 (UTM 15N)
  before measuring. Heights are unaffected
  — they are stored values, not distances on the grid.
- **Whole metres.** The band is Byte, so height is quantized to 1 m. A mean
  over a small window inherits that quantization.
- **0 is data, 255 is nodata.** 0 means "no vegetation", not "unknown":
  72.551% of the valid
  pixels are 0, which is most of the built city. The source tiles declare no
  nodata value at all — they mark the pixels the model produced no estimate
  for with a per-dataset TIFF mask band — so this build converts that mask
  into a declared nodata of 255: 29,740,083
  pixels here, 98.39% valid. A plain
  `gdal_translate` would have dropped the mask and published those pixels as
  0, asserting "no canopy" where the source asserts nothing. The nodata is
  **not** water — the Mississippi reads 0 with a clear mask — but compact
  rectangular patches a few hundred metres across, scattered over the city.
- **Not clipped to the city line.** The raster is a rectangle covering the
  city plus a margin, and reaches into St. Louis County and across the
  Mississippi into Illinois. Clip it yourself if you need city-only numbers
  (the README's city-wide row does).
- **The region box is wider than the data.** The catalog's region box runs
  -90.75 → -89.95, 38.35 → 38.95; the two source quadkeys only cover
  -90.3516 → -90.0, so the published bbox is the intersection. Ten more
  quadkeys would be needed for the whole box.
- **No style asset, by design.** Portolan treats a continuous COG with
  embedded min/max statistics as self-rendering ("render from source"), so
  there is no MapLibre style here. The `renders` object carries the colour
  ramp (`ylgn`, rescaled 0–25 m) that portolan-browser's deck.gl COG layer
  reads.

## Provenance

Not a mirror of a city dataset. Built by `tools/build_canopy_height.py` from
two zoom-10 quadkey tiles of the Meta/WRI CHMv2 global release
(`s3://dataforgood-fb-data/forests/v2/global/dinov3_global_chm_v2_ml3/chm/`, anonymous read): mosaicked, clipped on
the source pixel grid and re-encoded as one COG with embedded statistics.
Full-resolution pixel values are the source's own — the clip resamples
nothing. Built 2026-12-13T21:59:18Z.
