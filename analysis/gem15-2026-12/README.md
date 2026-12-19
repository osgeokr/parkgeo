# Google GEM-15 v1.1 over Bukhansan National Park

Code, colour map and map tiles behind [Google GEM-15 v1.1: free 15 m surface and terrain heights, tested on Bukhansan National Park](https://parkgeo.org/2026/12/google-gem-15-v1-1-elevation-bukhansan/).

- `GEM15_Cyclic_100m_ColorMap.txt`: QGIS colour map (Symbology, Singleband pseudocolor, load colour map from file). Ten colours, taken from the legend of the GEM-15 Earth Engine app, repeat every 100 m from 0 to 900 m. Heights above 900 m get the last colour.
- `parkgeo_gem15_hero.py`: draws the lead figure (Sentinel-2 mosaic, DSM, DTM and heightmap for a 3.6 km x 2.4 km window at Eunpyeong) and writes `results/eunpyeong_heightmap_stats.csv`.
- `parkgeo_gem15_s2_window.py`: warps a browser capture of EOxCloudless 2025 (Sentinel-2, CC BY-NC-SA 4.0) onto the Eunpyeong window for the first panel of the lead figure. The capture is not included.
- `parkgeo_gem15_3d_tiles.py`: makes the web map tiles for the [2D and 3D page](https://parkgeo.org/3d/bukhansan/) (`static/3d/bukhansan/`): DSM and DTM in Terrarium encoding for MapLibre terrain, the two models in elevation tints and in the GEM-15 colours, the heightmap, the boundary and a mask outside the clip rectangle.
- `parkgeo_gem15_3d.py`: captures the page over Eunpyeong in 2D and 3D and frames it as the second figure of the article.
- `parkgeo_gem15_card.py`, `parkgeo_gem15_story.py` and `parkgeo_gem15_social.py`: the Instagram card (1080 x 1350) and story clip (1080 x 1920, 10.5 s), made from the 3D view of the page in the GEM-15 app colours.
- `results/`: heightmap statistics for the window (DSM minus DTM, on the 15 m cells).
- `figures/`: the figures as published, including the STAC Browser screenshot.

```
python parkgeo_gem15_s2_window.py <capture png> <west> <south> <east> <north> <imagery png>
python parkgeo_gem15_hero.py <data dir> <imagery png> ../oryx-2026-12/fonts figures
python parkgeo_gem15_3d_tiles.py <data dir> ../../static/3d/bukhansan/tiles
(cd ../../static && python -m http.server 8765)   # in another terminal
python parkgeo_gem15_3d.py http://localhost:8765/3d/bukhansan/ ../oryx-2026-12/fonts figures
python parkgeo_gem15_card.py http://localhost:8765/3d/bukhansan/ ../oryx-2026-12/fonts figures
python parkgeo_gem15_story.py http://localhost:8765/3d/bukhansan/ ../oryx-2026-12/fonts figures
```

The inputs are not included:

- `<data dir>`: `GEM15_DSM_Bukhansan.tif` and `GEM15_DTM_Bukhansan.tif` (the clipped files, see below) and the Bukhansan boundary shapefile in `wdpa/`.

How the GEM-15 files were taken:

1. Find the cells in the [STAC catalog](https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json). Bukhansan needs w126s37 and w127s37, in group p30_p120.
2. In QGIS, add each COG as a raster layer over HTTPS, for example `https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/p30_p120/w126s37/dtm/zall/mosaic.tif`.
3. Join the two cells of each model with Raster > Miscellaneous > Build Virtual Raster.
4. Clip with Raster > Extraction > Clip Raster by Extent to x 309,000 to 336,000 m and y 4,161,000 to 4,179,000 m (EPSG:32652). The edges fall on the 15 m grid, so no resampling is needed.

Sources: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0). Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026, Bukhansan National Park (WDPA ID 10932).

The lead figure includes EOxCloudless 2025 (EOX IT Services GmbH, contains modified Copernicus Sentinel data 2025) and is shared under CC BY-NC-SA 4.0. The page itself uses MapLibre GL JS 5.24.2 (BSD 3-Clause, copied to `static/3d/lib/`).
