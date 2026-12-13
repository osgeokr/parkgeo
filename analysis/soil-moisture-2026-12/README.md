# Copernicus soil moisture over Serengeti National Park

Data and code behind [Copernicus soil moisture maps now cover the world at 1 km: a test on the Serengeti](https://parkgeo.org/2026/12/copernicus-soil-moisture-global-serengeti/).

- `parkgeo_soil_moisture_figures.py`: draws the lead figure (Surface Soil Moisture and Soil Water Index at T = 100 days, wet date and dry date) and writes `serengeti_park_means.csv`.
- `parkgeo_soil_moisture_layers.py`: draws the layer figure (surface layer and all eight Soil Water Index layers) and writes `serengeti_layer_means.csv`. It also writes a landscape version that the article does not use.
- `parkgeo_soil_moisture_card.py`: draws the Instagram news card.
- `parkgeo_soil_moisture_story.py`: renders the Instagram story clip (needs ffmpeg).
- `results/`: park averages (CSV).
- `figures/`: the figures and the card as published, and the Copernicus Browser screenshot used in the article.

```
python parkgeo_soil_moisture_figures.py <data dir> <boundary shp> ../oryx-2026-12/fonts figures
python parkgeo_soil_moisture_layers.py <data dir> <boundary shp> ../oryx-2026-12/fonts figures
python parkgeo_soil_moisture_card.py <data dir> <boundary shp> ../oryx-2026-12/fonts figures
```

The input data is not included.

- Soil moisture: in [Copernicus Browser](https://browser.dataspace.copernicus.eu), open Copernicus Land Monitoring Service, Bio-geophysical Parameters, Soil Moisture, then Download, Analytical (TIFF 32-bit float, WGS 84, raw layers with the data mask; free account needed). Save each download in `<data dir>` as:
  - `SSM_2026-03-02`, `SSM_2026-03-05`, `SSM_2026-08-12`, `SSM_2026-08-15`: Surface Soil Moisture 1 km v2
  - `SWI_2026-03-05`, `SWI_2026-08-15`: Soil Water Index 1 km v3, layer T = 100
  - `SWI8_2026-03-05`, `SWI8_2026-08-15`: Soil Water Index 1 km v3, all eight layers
- Park boundary: Serengeti National Park (site 916) from [Protected Planet](https://www.protectedplanet.net), December 2026 shapefile.

Band 1 of each file holds digital numbers from 0 to 200 (percent = DN x 0.5); band 2 is the data mask. The surface maps use the later Sentinel-1 pass and fill pixels it missed from the pass three days earlier.

Sources: Copernicus Land Monitoring Service, Surface Soil Moisture 1 km version 2 and Soil Water Index 1 km version 3. Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026.
