---
title: "Google GEM-15 v1.1: free 15 m surface and terrain heights, tested on Bukhansan National Park"
slug: "google-gem-15-v1-1-elevation-bukhansan"
date: 2026-12-19T10:20:00-04:00
categories: ["data"]
summary: "Version 1.1 of GEM-15, Google's near-global 15 m elevation dataset, cuts the error of its bare-earth model from 6.40 m to 2.20 m. ParkGeo took the files for Bukhansan National Park in Korea straight into QGIS and compared surface and terrain heights over a district at the park edge."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/gem15-bukhansan-s2-dsm-dtm-hero.png"
imageFit: "contain"   # map figure: show whole, do not crop
imageAlt: "Four maps of the same 3.6 km by 2.4 km area at the western edge of Bukhansan National Park: a Sentinel-2 satellite mosaic of apartment blocks and wooded hills, the GEM-15 surface model with the blocks standing out, the GEM-15 terrain model where they are gone, and a heightmap in which the blocks are the darkest green"
imageCaption: "Eunpyeong, a district at the western edge of Bukhansan National Park, in a Sentinel-2 mosaic, in the two GEM-15 v1.1 models and in the heightmap, the surface model minus the terrain model. In the two models, colours repeat every 100 m of height."
imageCredit: "Maps: ParkGeo. Data: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0); EOxCloudless 2025 by EOX IT Services GmbH, contains modified Copernicus Sentinel data 2025 (CC BY-NC-SA 4.0); Protected Planet, WDPCA December 2026. Figure: CC BY-NC-SA 4.0"
socialImage: "/images/social/google-gem-15-v1-1-elevation-bukhansan.jpg"
socialText:
  - "Google GEM-15: free 15 m heights, with and without buildings."
  - "Google's GEM-15 v1.1 gives a near-global surface model, with buildings and trees, and a terrain model of the bare ground, both at 15 m and free under CC BY 4.0. The terrain error fell from 6.4 m to 2.2 m in the new version. ParkGeo took both models for Bukhansan National Park in Seoul and put them in 2D and 3D, where the apartment blocks of Eunpyeong stand in one model and vanish in the other."
socialCredit: "Data: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0); Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026"
socialTags: "#GEM15 #GoogleEarthEngine #DEM #DSM #DTM #elevation #Bukhansan #protectedareas #remotesensing #earthobservation #opendata #GIS #3Dmapping #conservationtech #nationalparks"
---

Google has released version 1.1 of GEM-15, its near-global elevation dataset at a 15 m grid. The update was added to the Earth Engine data catalog on 10 December, two months after version 1.0.

GEM-15 comes in two models. The digital surface model (DSM) follows the top of whatever covers the ground, from trees to rooftops. The digital terrain model (DTM) estimates the bare earth underneath.

The biggest change in version 1.1 is in the terrain model. Against aerial lidar, its error fell from 6.40 m to 2.20 m. The data are free under a CC BY 4.0 licence.

ParkGeo took the files for Bukhansan National Park in Seoul, Korea, straight into QGIS to see how they can be used for a protected area.

## Two models from optical stereo imagery

GEM-15 is built from sub-meter optical stereo satellite imagery taken up to 2024. The surface model comes from that imagery. The terrain model is predicted from it by a machine learning model.

For version 1.1, the terrain model also uses radar and lidar from space: C-band radar from Sentinel-1, L-band radar from NISAR for 2025 and 2026, and GEDI lidar for 2019 to 2025. Both models were also cleaned of stripes along the orbit tracks of the ALOS satellite.

The data cover latitudes from 60°S to 84°N. Russia, China, Mongolia, Greenland and Antarctica are not included. Heights are referenced to the EGM2008 geoid (EPSG:3855). Version 1.0 used EGM96, so files from the two versions should not be mixed without converting one of them.

The catalog labels the dataset experimental and under review.

{{< related "posts/nisar-validated-l-band-radar-byeonsanbando" >}}

## How much better version 1.1 is

The catalog page compares each model with a common free alternative: Copernicus GLO-30 for the surface model and FABDEM for the terrain model. The figures below are root mean square errors against aerial lidar, across nine datasets.

| Model | Free alternative | GEM-15 v1.0 | GEM-15 v1.1 |
| :--- | ---: | ---: | ---: |
| Surface (DSM) | 4.63 m, GLO-30 | 5.03 m | 4.45 m |
| Terrain (DTM) | 4.22 m, FABDEM | 6.40 m | 2.20 m |

In version 1.0, both models had a larger error than the free alternative. In version 1.1, both have a smaller one.

The page also gives a caution. GEDI lidar is now an input to the terrain model, so a comparison with GEDI is no longer an independent check. The terrain model was also trained on US 3DEP lidar, which overlaps some of the US test sites.

## Three ways in, one of them without an account

The files can be reached in three ways:

- **Earth Engine**, as the asset `projects/climate-and-sustainability/assets/gem-15_v1_1`. This needs an Earth Engine account.
- **Google Cloud Storage**, as Cloud Optimized GeoTIFFs (COGs) at `gs://climate-and-sustainability/gem-15_v1.1.0`. The same files open over plain HTTPS.
- **A STAC catalog**, which lists every file with its footprint and address.

STAC, the SpatioTemporal Asset Catalog, is a standard way of listing files that have a place and a time. The catalog is a set of JSON files, but it can be browsed in [STAC Browser](https://radiantearth.github.io/stac-browser/#/external/storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json) without any account.

The catalog groups the world into 10° by 10° blocks. Each block holds one item per 1° by 1° cell, named after its south-west corner. Cell w126s37, for example, covers 126°E to 127°E and 37°N to 38°N.

![STAC Browser showing the GEM-15 item w126s37 over the Korean peninsula, with its DSM and DTM assets and its metadata](/images/2026/12/gem15-stac-browser-item.jpg "The GEM-15 item for cell w126s37 in STAC Browser. Each item has two assets, the surface model and the terrain model, and each asset is one COG file. *(Screenshot: STAC Browser. Data: Google GEM-15 v1.1)*")

Each item has two files. The surface model file has five bands: the height itself, three percentiles of the heights inside each 15 m cell, and their standard deviation. The terrain model file has one band. Values are 32-bit floats, and places with no data, such as open water, are left as NaN.

The files are in the local UTM zone, at 15 m on a grid aligned to multiples of 15 m.

## Taking only the park

A COG can be read in part. A GIS reads only the pieces it needs from the cloud, so a cell does not have to be downloaded whole.

Bukhansan National Park straddles 127°E and needs two cells. In QGIS 3.44, ParkGeo opened the files from their HTTPS addresses, joined the two cells into a virtual raster, and clipped a 27 km by 18 km rectangle around the park boundary from the World Database on Protected and Conserved Areas (WDPCA). The two models came to about 50 MB together.

## Buildings stand out in one model and vanish in the other

The difference between the two models shows best where a city meets the park. The lead figure shows Eunpyeong, a district at the western edge of Bukhansan, in a 3.6 km by 2.4 km window.

In the surface model, each apartment block is a small patch of colour different from the ground around it. In the terrain model the patches are gone, and the valley floor runs smoothly between the hills. On the wooded hills both models look alike in shape.

Subtracting the terrain model from the surface model gives a heightmap: the height of whatever stands on the ground. The Earth Engine app shows the same layer, from 0 to 25 m. In the window above, half of the cells are under 6 m. The darkest cells, at 25 m or more and up to 52 m, sit almost all on the apartment blocks. They make up under 2% of the window. The wooded hills come out in lighter greens.

A 15 m cell mixes rooftops with the gaps between buildings, and trees with clearings. The heightmap is better read as the general height of the built-up and wooded cover than as the height of single buildings or trees.

In three dimensions the difference is plain. ParkGeo has put the two models on [a page that shows them in 2D and 3D side by side](/3d/bukhansan/), in the colours of the Earth Engine app. The two maps move together, and readers can switch between the surface model, the terrain model and the heightmap.

![The GEM-15 surface model over Eunpyeong in two views: from above on the left, and in 3D looking east on the right, with apartment blocks rising from the valley and the ridges of Bukhansan behind](/images/2026/12/gem15-eunpyeong-dsm-2d-3d.jpg "The surface model over Eunpyeong from above and in 3D, with heights exaggerated 1.5 times. Apartment blocks rise as spikes, while the ridges of Bukhansan stand behind. *(Figure: ParkGeo, from the 2D and 3D page. Data: Google GEM-15 v1.1; Protected Planet, WDPCA December 2026)*")

## Limits to keep in mind

- **It is experimental.** The catalog marks the dataset as under review. A second preprint listed on the catalog page, by I. Elkhrachy, examines reference artefacts in GEM-15.
- **Some of the map is missing.** Five countries and territories are excluded, and water has no values.
- **15 m is still coarse for structures.** Buildings and single trees are averaged with what lies around them.
- **The imagery is from up to 2024.** Heights show the ground and buildings as they were then.
- **Faint stripes can remain.** In wooded areas ParkGeo still saw fine striped patterns when zoomed in close.

## What park managers can do with it

- **Get a bare-earth model for parks that have none.** Where national lidar does not exist, a 2.2 m terrain error is a step up from the free 30 m alternatives.
- **Take only your park.** With the STAC catalog and COGs, a park and its surroundings come to tens of megabytes, in any GIS that reads COGs, without an account.
- **Compare the two models.** The gap between the surface and terrain models marks where buildings and tall vegetation stand, around a park edge or inside it.
- **Check the height reference first.** GEM-15 v1.1 is on EGM2008. Other elevation data, and version 1.0, may not be.
- **Credit the source.** The licence asks users to state that the dataset is produced by Google.

## Sources

- Google Earth Engine Data Catalog. [GEM-15 v1.1: Near-Global Surface and Terrain Elevation Models (15 m)](https://developers.google.com/earth-engine/datasets/catalog/projects_climate-and-sustainability_assets_gem-15_v1_1). This dataset is produced by Google, CC BY 4.0.
- Google Earth Engine. [Data catalog release notes](https://developers.google.com/earth-engine/docs/data-catalog/release-notes), 13 October and 10 December 2026.
- GEM-15 v1.1 [STAC catalog](https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json), opened in [STAC Browser](https://radiantearth.github.io/stac-browser/).
- Batchu, V. V., Neumann, M., Li, T., Allen, B., Zhang, J., and Van Arsdale, C. (2026). GEM-15: Global surface and terrain elevation models (15 meters) from sub-meter optical stereo imagery. EarthArXiv preprint. [doi:10.31223/X55N75](https://doi.org/10.31223/X55N75).
- Elkhrachy, I. (2026). Inherited reference artefacts in Google's GEM-15. EarthArXiv preprint. [doi:10.31223/X5DV5N](https://doi.org/10.31223/X5DV5N).
- EOX IT Services GmbH. [EOxCloudless](https://cloudless.eox.at) 2025, contains modified Copernicus Sentinel data 2025. CC BY-NC-SA 4.0.
- UNEP-WCMC and IUCN (2026). [Protected Planet](https://www.protectedplanet.net): The World Database on Protected and Conserved Areas (WDPCA), December 2026. Bukhansan National Park, WDPA ID 10932.
- Step-by-step guides in Korean: [about GEM-15](https://foss4g.tistory.com/2161) and [downloading it in QGIS](https://foss4g.tistory.com/2162) (in Korean).
- ParkGeo. [GEM-15 in 2D and 3D: Bukhansan National Park](/3d/bukhansan/), interactive page made with [MapLibre GL JS](https://maplibre.org/).
- Code, colour map, map tiles and figures: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/gem15-2026-12)
