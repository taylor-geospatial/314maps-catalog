# Tree Canopy Height 2020 (1 m)

> Mirrored from the [City of St. Louis catalog](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/collection.json) — canonical source.

Canopy height over the City of St. Louis at about 0.9329 m on the
ground, from the Meta / World Resources Institute global **Canopy Height
Model v2** (CHMv2). One Byte band: the height of the top of the vegetation
canopy above ground, in whole metres.

- **COG**: [`canopy-height-2020.tif`](https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/canopy-height-2020.tif) — 232 MB,
  32,768 × 56,353 px, EPSG:3857, 256 × 256 tiles,
  8 overview levels (16384x28176, 8192x14088, 4096x7044, 2048x3522, 1024x1761, 512x880, 256x440, 128x220)
- **Pixel size**: 1.194329 Web Mercator units, which is
  about **0.9329 m on the ground** at this latitude — Mercator's unit is
  stretched by 1/cos(lat). Multiply areas by cos²(lat), or they come out
  about 64% too large: counted raw, the city covers 276 km² instead of
  168.
- **Values**: 0–45 m; mean
  3.13 m, stddev 6.08 m
  (embedded in the file header). **255 is nodata.**
- **Acquisition**: 2019-04-10 → 2020-03-30 (the source imagery footprints that
  the model read, from the per-tile metadata GeoJSON)
- **Licence**: CC-BY-4.0. Required attribution: *Meta and World Resources Institute (WRI) - 2026. Version 2 High Resolution Canopy Height Maps (CHMv2). Source imagery © 2016 Vantor.*

This is the catalog's first raster collection and its only non-vector one.

## Why it is here

The city's own tree data is an **inventory**: `environment/city-trees` is
every planting site the Forestry Division manages, and
`environment/forest-park-trees` is the Forest Park register. Both are points
with a species and a trunk diameter. Neither says how much of a block is
under canopy, and neither covers private land.

This raster measures **height, everywhere** — back yards, railway
embankments, vacant lots, cemetery lawns. Together with the inventories it
answers questions neither can on its own.

It is also a **pre-tornado baseline**. The imagery behind it was acquired
between 2019-04-10 and 2020-03-30, years before the May 2025 tornado, so a
later canopy vintage differenced against this one measures the tree loss.

## What it measures, and what it does not

- The model estimates canopy height from high-resolution optical satellite
  imagery; it is not lidar and not a field measurement.
- Values are whole metres, so 0 covers everything from pavement to mown
  grass. Use a threshold (this catalog's documentation uses **> 3 m**) rather
  than `> 0` when you mean "tree".
- Buildings are not canopy, but a model trained on crown shape and shadow can
  confuse the two; expect noise on dense built blocks.
- Meta/WRI report R² rising from 0.53 (v1) to 0.86 (v2) globally, and say
  work continues on "regions where data is sparse" and "viewing-geometry
  effects". No St. Louis-specific accuracy figure is published.

## Numbers from this file

| Window | Mean | Max | Canopy > 3 m |
|---|---:|---:|---:|
| Forest Park | 2.248 m | 29 m | 19.08% |
| Downtown | 0.109 m | 21 m | 1.35% |
| City-wide (inside the city line) | 1.571 m | 38 m | 14.89% |

Canopy cover by neighborhood, from this raster and the mirror's own
`neighborhoods` polygons:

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
| … | | | |
| Midtown | 2.8% | 0.22 m | 3.5 km² |
| Downtown | 2.7% | 0.24 m | 2.5 km² |
| Kosciusko | 1.3% | 0.12 m | 2.8 km² |

## Read one pixel without downloading anything

```bash
# Kennedy Forest, Forest Park — GDAL fetches one 256 x 256 tile, not 232 MB
gdallocationinfo -valonly -wgs84 /vsicurl/https://data.source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/canopy-height-2020.tif -90.29350 38.63380
```

## Coverage

The published raster covers
`-90.3516, 38.3500, -90.0000, 38.8226` (WGS84) — the
intersection of the catalog's region box with the two source quadkey tiles,
which is the whole City of St. Louis plus a margin. The region box reaches
further west and north than those two tiles do; extending the raster there
would mean adding more of the model's quadkeys.

## Links

- [View in the data browser](https://research.taylorgeospatial.org/stlouis-data-browser/#/environment/canopy-height-2020/collection.json)
- [Browse on Source Cooperative](https://source.coop/tge-labs/st-louis-open-data-mirror/environment/canopy-height-2020/)
- [AWS Open Data registry entry](https://registry.opendata.aws/dataforgood-fb-forestsv2/)
- [Meta/WRI announcement](https://ai.meta.com/blog/world-resources-institute-dino-canopy-height-maps-v2/)

## Provenance

Mosaicked and clipped by `tools/build_canopy_height.py` from
`s3://dataforgood-fb-data/forests/v2/global/dinov3_global_chm_v2_ml3/chm/{0231113111,0231113113}.tif`
(anonymous read). Full-resolution pixels are the source's own: the clip is
snapped to the source pixel grid, so nothing is resampled. Built 2026-12-13T21:59:18Z.
