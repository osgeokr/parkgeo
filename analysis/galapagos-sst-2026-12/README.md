# Sea surface temperature in the Galápagos Marine Reserve during the 2026-27 El Niño

Code and figures behind [El Niño has kept Galápagos waters at record warmth for the time of year for 104 days in a row](https://parkgeo.org/2026/12/galapagos-sea-temperature-record-el-nino/).

- `sst_protected_areas.py`: daily mean sea surface temperature inside protected area boundaries. Each sea cell is weighted by the share of the cell inside the boundary and by cos(latitude).
- `galapagos_daily_maps.py`: daily maps, 1 June to 12 December, for the 1991-2020 average and 1982, 1997, 2015 and 2026.
- `parkgeo_galapagos_figures.py`: the June to May curves, and helpers shared with the next script.
- `galapagos_interactive.py` with `galapagos_template.html`: the interactive map, the 1600 x 900 still and an MP4. The small locator map on the still uses `neighbours_50m.json` (Natural Earth 1:50m, public domain, cut from the world-atlas package).
- `galapagos_videos.py`: the news card (JPEG and MP4, 1080 x 1350) and the LinkedIn video (1920 x 1080), made from the interactive page.
- `results/daily_sst_Galapagos.csv`: daily mean (°C) and mean cell uncertainty (K) for the reserve, 1 January 1980 to 12 December 2026.
- `figures/`: the figures as published.

```
python sst_protected_areas.py
python galapagos_daily_maps.py
python parkgeo_galapagos_figures.py results fonts out
python galapagos_interactive.py results fonts out
python galapagos_videos.py out/galapagos-sea-temperature.html results out
```

The inputs are not included:

- ESA SST CCI Analysis v3, product `SST_GLO_SST_L4_REP_OBSERVATIONS_010_024`, dataset `ESACCI-GLO-SST-L4-REP-OBS-SST`, from the [Copernicus Marine Service](https://doi.org/10.48670/moi-00169) (free account).
- The reserve boundary from the World Database on Protected and Conserved Areas (WDPCA), December 2026, WDPA ID 11753. The drawing scripts read it as `results/galapagos_mr_boundary.json`, a list of polygons in GeoJSON coordinate order.
- Sentinel-2 cloudless 2016 by EOX IT Services GmbH (CC BY 4.0), cut to 92.8734-88.4466 W and 2.34 S-2.64 N.

Sources: ESA SST CCI Analysis v3, Copernicus Marine Service. Protected Planet (UNEP-WCMC and IUCN), WDPCA, Galápagos Marine Reserve. Sentinel-2 cloudless by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016 and 2017).
