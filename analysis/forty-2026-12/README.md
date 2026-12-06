# ForTy 2020 in two national parks

Data and code behind [In Google's new forest type map, primary forest all but stops at the park boundary](https://parkgeo.org/2026/12/forty-forest-types-two-national-parks/).

- `build_forty_notebooks.py`: builds the analysis notebooks (clip ForTy tiles to a park and a 5 km buffer, class map, areas by zone, edge profile). Notes inside are in Korean.
- `results/`: class rasters (GeoTIFF, 10 m, UTM), park boundary and buffer rings (GeoPackage), area tables (CSV).
- `parkgeo_forty_figures.py`: draws the two article figures from `results/`.
- `figures/`: the figures as published.

```
python parkgeo_forty_figures.py results fonts figures
```

The ForTy tiles themselves are not included. Download them from [Figshare](https://plus.figshare.com/articles/dataset/_i_Forest_Typology_2020_v1_i_/32288616) (`raster_52S.zip` for Jirisan, `raster_19Q.zip` for Valle Nuevo).

Sources: Forest Typology (ForTy) 2020 v1, Neumann et al. 2026, CC BY 4.0. Park boundaries: Protected Planet (UNEP-WCMC and IUCN), October 2026, Site IDs 767 and 478142.
