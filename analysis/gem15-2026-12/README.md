# Google GEM-15 v1.1 over Bukhansan National Park

Code and colour map behind [Google GEM-15 v1.1: free 15 m surface and terrain heights, tested on Bukhansan National Park](https://parkgeo.org/2026/12/google-gem-15-v1-1-elevation-bukhansan/).

- `GEM15_Cyclic_100m_ColorMap.txt`: QGIS colour map (Symbology, Singleband pseudocolor, load colour map from file). Ten colours, taken from the legend of the GEM-15 Earth Engine app, repeat every 100 m from 0 to 900 m. Heights above 900 m get the last colour.
- `parkgeo_gem15_hero.py`: composes the lead figure from three map exports.
- `figures/`: the figures as published, including the STAC Browser screenshot.

```
python parkgeo_gem15_hero.py <inputs dir> ../oryx-2026-12/fonts figures
```

The inputs are not included. They are three QGIS 3.44 map exports of the same window (EPSG:32652, x 315,100 to 318,700 m, y 4,166,700 to 4,169,100 m, 1200 x 800 px), each with the Bukhansan National Park boundary on top:

- `work_eunpyeong_img.png`: Esri World Imagery
- `work_eunpyeong_dsm.png`: GEM-15 v1.1 DSM (band 1) with the colour map, over the imagery
- `work_eunpyeong_dtm.png`: GEM-15 v1.1 DTM with the colour map, over the imagery

How the GEM-15 files were taken:

1. Find the cells in the [STAC catalog](https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json). Bukhansan needs w126s37 and w127s37, in group p30_p120.
2. In QGIS, add each COG as a raster layer over HTTPS, for example `https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/p30_p120/w126s37/dtm/zall/mosaic.tif`.
3. Join the two cells of each model with Raster > Miscellaneous > Build Virtual Raster.
4. Clip with Raster > Extraction > Clip Raster by Extent to x 309,000 to 336,000 m and y 4,161,000 to 4,179,000 m (EPSG:32652). The edges fall on the 15 m grid, so no resampling is needed.

Sources: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0). Esri World Imagery (Esri, Maxar, Earthstar Geographics, and the GIS User Community). Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026, Bukhansan National Park (WDPA ID 10932).
