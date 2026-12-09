# Arabian oryx range and protected areas

Data and code behind [The Arabian oryx has recovered on 1% of its former range, nearly all of it inside protected areas](https://parkgeo.org/2026/12/arabian-oryx-range-protected-areas/).

- `oryx_range_protected_areas.ipynb`: the analysis (read the Red List range, read and filter WDPCA protected areas, overlap by site, share of the former range that is protected). Notes inside are in Korean.
- `results/`: result tables (CSV): one row per range site, the protected areas each site overlaps, and the headline numbers.
- `parkgeo_oryx_figures.py`: draws the article figure from the data and `results/`.
- `parkgeo_oryx_card.py`: draws the Instagram news card.
- `figures/`: the figure and the card as published.

```
python parkgeo_oryx_figures.py .
python parkgeo_oryx_card.py .
```

The input data is not included.

- Range of *Oryx leucoryx*: download from the [species page](https://www.iucnredlist.org/species/15569/288835565) on the IUCN Red List (Download, Spatial data, GeoPackage; free account needed) and save the zip in `data/iucn/`. The Red List terms do not allow the spatial data to be redistributed.
- Protected areas: download the December 2026 shapefiles for ARE, EGY, IRQ, ISR, JOR, KWT, OMN, PSE, QAT, SAU, SYR and YEM from [Protected Planet](https://www.protectedplanet.net) and save the zips in `data/wdpca/`.
- Base map: `ne_50m_admin_0_countries.geojson` from [Natural Earth](https://github.com/nvkelso/natural-earth-vector) in `data/naturalearth/`.
- Photo: [Arabian oryx (oryx leucoryx).jpg](https://commons.wikimedia.org/wiki/File:Arabian_oryx_(oryx_leucoryx).jpg) by Charles J. Sharp, Wikimedia Commons, CC BY-SA 3.0, saved as `data/photo/Arabian_oryx_Charles_J_Sharp.jpg`.

Sources: IUCN SSC Antelope Specialist Group 2026, *Oryx leucoryx*, The IUCN Red List of Threatened Species 2026-2. Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026.
