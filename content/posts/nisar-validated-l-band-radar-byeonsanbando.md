---
title: "NISAR's validated radar data are free to download: a first look over Byeonsanbando National Park"
slug: "nisar-validated-l-band-radar-byeonsanbando"
date: 2026-12-27T20:45:00-04:00
categories: ["data"]
summary: "Validated L-band radar data from NISAR, the joint satellite of NASA and ISRO, have been open to everyone since November. ParkGeo downloaded one scene over Byeonsanbando National Park in Korea and set it beside a Sentinel-2 image from the same day, when clouds hid the park from the optical satellite."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/nisar-byeonsanbando-s2-nisar-hero.jpg"
imageFit: "contain"   # map figure: show whole, do not crop
imageAlt: "Two satellite views of Byeonsanbando National Park on the west coast of Korea on the same day, with the park boundary in red: on the left a Sentinel-2 image in which cloud covers almost all of the park, on the right a NISAR radar image in which the wooded hills, a reservoir, farmland and the sea are all visible"
imageCaption: "Byeonsanbando National Park on 14 December 2026 (UTC). Sentinel-2A, an optical satellite, saw mostly cloud. NISAR's L-band radar, 18 hours later and before sunrise, saw the whole park. The radar image combines the HH and HV polarizations."
imageCredit: "Maps: ParkGeo. Data: NISAR L2 GCOV, NASA and ISRO, distributed by the Alaska Satellite Facility DAAC; contains modified Copernicus Sentinel data 2026; Protected Planet, WDPCA (WDPA ID 30712)"
socialImage: "/images/social/nisar-validated-l-band-radar-byeonsanbando.jpg"
socialText:
  - "NISAR's validated radar data are free to download."
  - "Validated L-band radar data from NISAR, the joint satellite of NASA and ISRO, have been open to everyone since 6 November. The radar sees through cloud, returns to the same place every 12 days and comes on a map-ready grid. ParkGeo downloaded one scene over Byeonsanbando National Park in Korea and set it beside a Sentinel-2 image of the same day, when cloud hid the park from the optical satellite."
socialCredit: "Data: NISAR L2 GCOV, NASA and ISRO, via ASF DAAC; contains modified Copernicus Sentinel data 2026; Protected Planet (UNEP-WCMC and IUCN), WDPCA"
socialTags: "#NISAR #SAR #radar #Lband #NASA #ISRO #Sentinel2 #remotesensing #earthobservation #opendata #GIS #Byeonsanbando #protectedareas #conservationtech #nationalparks"
---

Validated data from NISAR, the radar satellite built by NASA and the Indian Space Research Organisation (ISRO), are now free for anyone to download. The Alaska Satellite Facility (ASF), which archives the data for NASA, opened the validated L-band products on 6 November.

Radar sees through cloud and works at night. NISAR passes over the same place every 12 days, and its products come already fitted to a map grid.

ParkGeo downloaded one scene over Byeonsanbando National Park, on the west coast of Korea, to see what a park manager gets and how to get it.

## Two radars on one satellite

NISAR stands for NASA-ISRO Synthetic Aperture Radar. It was launched on 30 July 2025 from the Satish Dhawan Space Centre in India, on an ISRO GSLV Mark II rocket.

The satellite carries two radars that share a 12 m reflector. NASA built the L-band radar, which works at a wavelength of 24 cm. ISRO built the S-band radar, at about 10 cm.

The mission's Science Users' Handbook lists what each band is good for: L-band for getting through foliage, S-band for sensitivity to light vegetation. It also puts the upper limit of L-band sensitivity to forest biomass at about 100 tonnes per hectare.

The L-band radar covers nearly all land. The S-band radar is used over India and selected areas elsewhere, and ISRO distributes those data through its own portal, Bhoonidhi.

| Item | Value |
| :--- | :--- |
| Orbit | 747 km, crossing the equator at 6 a.m. and 6 p.m. |
| Repeat | 12 days |
| Look direction | Left of the flight track |
| Swath | More than 240 km |
| L-band | 1.257 GHz, 24 cm wavelength |
| Data policy | Free and open |

Source: NISAR Science Users' Handbook, second edition.

## From beta to validated in ten months

NASA and ISRO agreed on a free and open data policy for NISAR. The data were released in stages as calibration went on. ASF's user guide describes three:

| Stage | Released | What it is |
| :--- | :--- | :--- |
| Beta | January and February 2026 | Early data, before calibration, with known issues |
| Provisional | July 2026 | Calibrated, partly validated |
| Validated | 6 November 2026 | Calibrated and validated, Level 0 to Level 2 |

The validated products start with data acquired from 21 October 2026.

On 27 December, ParkGeo counted 135 validated scenes of one product type, GCOV, inside a rectangle drawn around South Korea. Each orbit track had five to seven passes, 12 days apart.

## GCOV, the product that opens as a map

NISAR products come in levels. Levels 0 and 1 are close to the raw radar signal. Level 2 products are placed on a map grid.

For a first look, the Level 2 product called GCOV (Geocoded Polarimetric Covariance) is the practical choice. According to its product specification, GCOV holds radar backscatter for each polarization on a UTM grid, with the effect of slopes facing toward or away from the radar reduced. The correction uses the Copernicus DEM.

The grid spacing depends on the bandwidth of the radar mode:

| Bandwidth | GCOV grid |
| :--- | ---: |
| 40 MHz | 10 m |
| 20 MHz | 20 m |
| 5 MHz | 80 m |

Most of those scenes were taken in the 40 MHz mode. The scene ParkGeo used is one of them. It holds two polarizations, HH and HV, on a 10 m grid.

## Finding the scene in Vertex

The search tool is [ASF Vertex](https://search.asf.alaska.edu/). Four choices are enough:

1. Set **Dataset** to NISAR.
2. Draw the area of interest on the map, or paste its coordinates.
3. Open **Filters**, set the dates, and under Science Product choose GCOV.
4. Press **SEARCH**.

For a rectangle around Byeonsanbando and the week of 10 to 16 December, Vertex returned three scenes. Two were neighbouring frames from one pass on 14 December. The third was from another track a day earlier.

![ASF Vertex with a NISAR GCOV scene selected: the scene outline on a map of Korea, three scenes listed on the left, and a 5.59 GB HDF5 file listed on the right](/images/2026/12/nisar-asf-vertex-search.jpg "The search result in ASF Vertex. Selecting a scene draws its outline on the map and lists its files on the right. *(Screenshot: ASF Vertex)*")

Downloading needs a free NASA Earthdata account. The file ParkGeo used is 5.59 GB.

One thing to check is the frame edge. NISAR scenes are cut into fixed frames of about 240 km by 240 km, and Byeonsanbando happens to sit where two frames meet. The northern frame missed the southern end of the park. The southern frame held all of it.

## What is in the file

A GCOV file is in HDF5 format. The images sit under `/science/LSAR/GCOV/grids/frequencyA`:

- `HHHH` and `HVHV`: backscatter in the HH and HV polarizations
- `mask`: which cells are valid
- `numberOfLooks`: how many radar samples were averaged into each cell
- `xCoordinates`, `yCoordinates` and `projection`: the grid and its EPSG code

The scene over Byeonsanbando is in UTM zone 52N (EPSG:32652). Backscatter is stored as linear power, so ParkGeo converted it to decibels before drawing it.

The file name carries the rest. In `NISAR_L2_PR_GCOV_038_053_A_019_4005_DHDH_A_20261214T204611_...`, 053 is the track, A means an ascending pass, 019 is the frame, 4005 gives the two bandwidths, and the time is in UTC.

## Same day, two satellites

The lead figure sets the radar scene beside a Sentinel-2 image of the same UTC day.

Sentinel-2A passed at 02:27 UTC on 14 December, late morning in Korea. Cloud covered almost all of the park. NISAR passed at 20:46 UTC, which is 5:46 a.m. the next day in Korea, before sunrise. The radar image shows the whole park.

Between 7 and 17 December, Sentinel-2 imaged Byeonsanbando four times. Only the image of 12 December shows most of the park.

![Byeonsanbando National Park in a mostly clear Sentinel-2 image of 12 December 2026 on the left and in the NISAR radar image of 14 December on the right, with the park boundary in red](/images/2026/12/nisar-byeonsanbando-clear-day.jpg "The clearest Sentinel-2 image of the period, from 12 December, beside the NISAR image. *(Maps: ParkGeo. Data: NISAR L2 GCOV, NASA and ISRO, distributed by ASF DAAC; contains modified Copernicus Sentinel data 2026; Protected Planet, WDPCA)*")

In the radar image, red is the HH polarization, green is HV, and blue is the ratio of the two. ParkGeo averaged the cells two by two, to 20 m, to calm the grainy noise that radar images have.

Set beside the clear optical image, the pattern is easy to read. The wooded hills are bright in both polarizations. The sea and the reservoir inside the park send almost nothing back and stay dark. On the plain east of the park, field boundaries show as a grid.

{{< related "posts/orfeo-toolbox-10-nisar-pleiades-neo" >}}

## Limits to keep in mind

- **Radar images are grainy.** The noise, called speckle, is part of how radar images form. Averaging cells reduces it at the cost of detail.
- **Dark does not always mean water.** The handbook notes that calm open water, bare ground and tidal flats can all return a low signal.
- **The colours are not natural colours.** They show how the surface scatters radio waves, not what the eye would see.
- **Files are large.** The scene ParkGeo used is 5.59 GB, with more than 30,000 cells on each side.
- **Check the frame edge.** A park at the edge of a frame may need the neighbouring frame, or a pass from another track.
- **One scene is one moment.** This test looked at a single date. It did not measure change.

## What park managers can do with it

- **See the park when optical satellites cannot.** In a cloudy season, a radar pass every 12 days fills gaps between clear optical images.
- **Start from GCOV.** It opens on a map grid, so it can be laid over a park boundary in a GIS after one conversion to decibels.
- **Read only the park.** HDF5 lets a script read the rows and columns it needs, so a 5 GB file does not have to be loaded whole.
- **Stay on one track.** Scenes from the same track and frame are taken from the same direction, which makes dates easier to compare.
- **Use both kinds of image.** Radar and optical images show different things. Together they cover each other's gaps.

## Sources

- NISAR (2025). [NASA-ISRO SAR (NISAR) Mission Science Users' Handbook](https://doi.org/10.48577/jpl.UD4HV3), Second Edition. NASA Jet Propulsion Laboratory.
- Shiroma, G. H. X. (2026). NASA SDS Product Specification, Level-2 Geocoded Polarimetric Covariance (L2 GCOV). JPL D-102274, Rev F.
- Alaska Satellite Facility. [NISAR Data User Guide](https://nisar-docs.asf.alaska.edu/), including the data availability overview.
- Alaska Satellite Facility. [Vertex](https://search.asf.alaska.edu/), data search. NISAR L2 GCOV, track 53, frame 19, 14 December 2026.
- ISRO National Remote Sensing Centre. [NISAR S-SAR Data Products Release](https://bhoonidhi.nrsc.gov.in/NISAR/NisarProducts.html), Bhoonidhi.
- European Space Agency. Copernicus Sentinel-2 Level-2A images of 12 and 14 December 2026. Contains modified Copernicus Sentinel data 2026.
- UNEP-WCMC and IUCN (2026). [Protected Planet](https://www.protectedplanet.net): The World Database on Protected and Conserved Areas (WDPCA). Byeonsanbando National Park, WDPA ID 30712.
- Step-by-step guide in Korean: [introducing NISAR and downloading its data](https://foss4g.tistory.com/2163) (in Korean).
- Code and figures: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/nisar-2026-12)
