# NISAR validated L-band data over Byeonsanbando National Park

Code and figures behind [NISAR's validated radar data are free to download: a first look over Byeonsanbando National Park](https://parkgeo.org/2026/12/nisar-validated-l-band-radar-byeonsanbando/).

- `parkgeo_nisar_gcov_park.py`: reads one or more NISAR L2 GCOV files (HDF5), cuts a rectangle around the park, converts HH and HV backscatter from linear power to decibels, writes a two-band GeoTIFF and an HH, HV and ratio composite (R = HH from -17 to -2 dB, G = HV from -24 to -9 dB, B = HH/HV ratio, averaged 2 x 2 to 20 m).
- `parkgeo_nisar_panels.py`: draws two maps on the same extent side by side (a Sentinel-2 true colour image and the NISAR composite), with the park boundary, a scale bar and a north arrow.
- `parkgeo_nisar_logo.py`: puts the ParkGeo logo on the two-panel figure.
- `parkgeo_nisar_card.py`: the Instagram card as a still (1080 x 1350) and as a moving version (MP4, 9 s), in which the cloudy Sentinel-2 image is wiped away, the NISAR image covers the window, and the wipe line comes back to the middle.
- `figures/`: the figures as published, including the ASF Vertex screenshot.

```
python parkgeo_nisar_gcov_park.py out/Byeonsanbando_NISAR_GCOV_20261214 126.20 35.52 126.75 35.76 <boundary geojson> <frame 019 h5> <frame 020 h5>
python parkgeo_nisar_panels.py out/..._HH_HV_dB.tif <Sentinel-2 TCI tif> out/..._RGB_HH_HV_ratio.png <boundary geojson> panels.png 126.57 "Sentinel-2A|14 Dec 2026, 02:27 UTC" "NISAR L-band (HH, HV)|14 Dec 2026, 20:46 UTC"
python parkgeo_nisar_logo.py panels.png ../oryx-2026-12/fonts figures/nisar-byeonsanbando-s2-nisar-hero.png
python parkgeo_nisar_card.py panels.png ../oryx-2026-12/fonts <Noto Sans dir> figures
```

The inputs are not included:

- NISAR L2 GCOV, track 53 ascending, frames 19 and 20, 14 December 2026 (`NISAR_L2_PR_GCOV_038_053_A_019_4005_DHDH_A_20261214T204611_20261214T204648_P05036_N_F_J_001.h5` and the frame 020 file of the same pass), from [ASF Vertex](https://search.asf.alaska.edu/) with a NASA Earthdata account. About 5 GB each.
- Sentinel-2 Level-2A true colour images (TCI) of 12 December (Sentinel-2C) and 14 December 2026 (Sentinel-2A), clipped to the same rectangle.
- The park boundary from the World Database on Protected and Conserved Areas (WDPCA), WDPA ID 30712.

Sources: NISAR L2 GCOV, NASA and ISRO, distributed by the Alaska Satellite Facility DAAC. Contains modified Copernicus Sentinel data 2026. Protected Planet (UNEP-WCMC and IUCN), WDPCA, Byeonsanbando National Park (WDPA ID 30712).
