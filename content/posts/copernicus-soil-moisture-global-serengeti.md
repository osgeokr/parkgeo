---
title: "Copernicus soil moisture maps now cover the world at 1 km: a test on the Serengeti"
slug: "copernicus-soil-moisture-global-serengeti"
date: 2026-12-12T20:10:00-04:00
categories: ["data"]
summary: "Two Copernicus soil moisture products that used to stop at Europe's edge went global on 7 December, at about 1 km, daily, with a record from January 2015. ParkGeo opened both over Serengeti National Park to see what they show, from the surface layer down through the eight layers of the Soil Water Index."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/serengeti-soil-moisture-hero.png"
imageFit: "contain"   # map figure: show whole, do not crop
imageAlt: "Four maps of Serengeti National Park: Surface Soil Moisture and the Soil Water Index at T = 100 days, each on 5 March 2026 and 15 August 2026, coloured from brown (dry) to blue (saturated)"
imageCaption: "The two products over Serengeti National Park on a wet date and a dry date in 2026: Surface Soil Moisture and the slowest layer of the Soil Water Index. Colours outside the park are paler."
imageCredit: "Maps: ParkGeo. Data: Copernicus Land Monitoring Service; Protected Planet, WDPCA December 2026"
socialImage: "/images/social/copernicus-soil-moisture-global-serengeti.jpg"
socialText:
  - "Copernicus soil moisture maps now cover the world at 1 km."
  - "Surface Soil Moisture v2 and Soil Water Index 1 km v3 used to stop at Europe's edge. They went global on 7 December, daily, with a record from January 2015. ParkGeo opened both over Serengeti National Park for a wet date and a dry date in 2026, from the surface layer down through all eight layers of the index."
socialCredit: "Data: European Union's Copernicus Land Monitoring Service, Surface Soil Moisture 1 km v2 and Soil Water Index 1 km v3; Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026"
socialTags: "#Copernicus #soilmoisture #Sentinel1 #Serengeti #protectedareas #remotesensing #earthobservation #drought #opendata #GIS #conservationtech #nationalparks"
---

Two Copernicus soil moisture products that used to stop at the edge of Europe now cover the whole world, at a resolution of about 1 km.

The Copernicus Land Monitoring Service announced the change on 7 December. Surface Soil Moisture (SSM) version 2 and Soil Water Index (SWI) 1 km version 3 are free, updated daily, and come with a reprocessed record that starts in January 2015.

Any park in the world can now be looked up. ParkGeo opened both products over Serengeti National Park in Tanzania, for one wet date and one dry date in 2026, to see what they show and how to read them.

## Two products, one for the surface and one for what lies below

**Surface Soil Moisture** comes from the radar on the Copernicus Sentinel-1 satellites. It describes the top few centimetres of soil, and only where a satellite passed that day.

**Soil Water Index** has no gaps. It blends the Sentinel-1 surface values with coarser but daily observations from the ASCAT instruments on the Metop weather satellites, then runs them through a simple model of how water moves down through soil. The result is eight layers a day, each reacting more slowly than the one before.

Both are relative measures, in percent, and not the volume of water in the soil. The product manual for the index puts 0% at the wilting level and 100% at field capacity.

According to the announcement, version 2 of the surface product is better at flagging radar readings that do not reflect soil moisture, above all in very dry regions. It also uses leaf area data to account for seasonal vegetation and gives an uncertainty estimate for every pixel.

## What T means

The eight layers of the index are labelled with a number called T: 2, 5, 10, 15, 20, 40, 60 and 100 days.

T is a length of time. Each layer is a weighted average of past surface readings, and T sets how fast the weight of an old reading fades. By the arithmetic of that weighting, a reading T days old counts about 37% as much as one from today.

With T at 2 days, the index follows the last few days. With T at 100 days, readings from three months ago still count, and the value moves slowly.

The product manual links a larger T to water that has moved deeper into the soil, within the first metre. It does not turn T into a depth: the same T, it says, can match different depths in different soils. A validation report for an earlier version of the index gives only broad ranges by climate zone, and concludes that a clear relationship between T and soil depth cannot be provided.

## How the dates were chosen

ParkGeo first looked at one pixel near Seronera, in the centre of the park, in Copernicus Browser. The daily index at T = 2 for the year to 15 August 2026 peaked on 6 March, at 87.5%, and stayed between 14% and 19% through the first half of August.

![Copernicus Browser with a one-year chart of the Soil Water Index at T = 2 for a point in the central Serengeti, over a map of the index on 15 August 2026](/images/2026/12/serengeti-soil-moisture-browser.png "One year of the Soil Water Index at T = 2 for a pixel near Seronera, in Copernicus Browser. Surface Soil Moisture sits beside it in the same Soil Moisture group. *(Screenshot: Copernicus Browser, Copernicus Data Space Ecosystem. Data: European Union's Copernicus Land Monitoring Service)*")

Sentinel-1 passed over the park on 5 March and on 15 August. Those became the wet date and the dry date.

## The surface swings widely, the slow layers hold

On 5 March the surface layer averaged 76% across the park. On 15 August it averaged 21%.

The index layers fill in what happens between the surface and the slowest layer.

![Two stacks of nine map layers of Serengeti National Park, surface soil moisture on top and eight Soil Water Index layers below, for 5 March and 15 August 2026](/images/2026/12/serengeti-soil-moisture-layers.png "Surface Soil Moisture and all eight layers of the Soil Water Index inside Serengeti National Park, on the wet date and the dry date. *(Figure: ParkGeo. Data: Copernicus Land Monitoring Service; Protected Planet, WDPCA December 2026)*")

| Layer | 5 March | 15 August | Change (points) |
| :--- | ---: | ---: | ---: |
| SSM, surface | 75.7% | 21.4% | -54.3 |
| SWI, T = 2 days | 82.1% | 17.6% | -64.5 |
| SWI, T = 5 | 80.4% | 18.5% | -61.9 |
| SWI, T = 10 | 76.1% | 19.6% | -56.5 |
| SWI, T = 15 | 71.9% | 20.6% | -51.3 |
| SWI, T = 20 | 68.4% | 21.8% | -46.6 |
| SWI, T = 40 | 59.3% | 27.5% | -31.8 |
| SWI, T = 60 | 54.4% | 32.2% | -22.2 |
| SWI, T = 100 | 50.3% | 37.6% | -12.7 |

The order of the layers flips between the two dates. In March the values fall as T grows, from 82% to 50%: recent wet readings weigh most in the fast layers. In August they rise as T grows, from 18% to 38%: the fast layers reflect the dry weeks, while the slow ones still include readings from the wetter months before.

The slow layers are not separate measurements taken at depth. They are the same surface readings averaged over a longer time. In the T = 100 value for 15 August, a reading from early May, 100 days before, still carries about 37% of the weight of one from that day.

## How often the Serengeti is observed

The index arrives every day. The Browser chart for Seronera holds 366 values for the year.

The surface product depends on Sentinel-1 passes. Each Sentinel-1 satellite repeats its ground track every 12 days. Over the centre and south of the park, the Copernicus catalogue lists two tracks between June and mid-August 2026: one in the evening, at about 19:00 local time, and one around dawn, at about 06:20. Together they give two readings every 12 days, about 3 and 9 days apart.

No single pass covers the whole park. The pass on 5 March left out the western tip, and the one on 15 August did too. The surface maps here use those passes and fill the gap from the pass three days earlier, on 2 March and 12 August. The filled part is 3.4% of the park on the wet date and 4.7% on the dry date.

Where the two passes overlap, the later one is lower by 5.3 points in March and 1.6 points in August. They were taken three days apart and at different times of day, so the seam is not a like-for-like join.

{{< related "posts/nisar-validated-l-band-radar-byeonsanbando" >}}

## Limits to keep in mind

- **The values are relative.** A reading of 40% in sandy soil and 40% in clay are not the same amount of water.
- **The model is simple.** The manual for the index notes that it does not account for soil texture or for evapotranspiration, so moisture below the surface can be overestimated after rain.
- **Some land is out of reach.** The same manual lists dense forest, desert, permanently frozen ground and ice as places where the index does not work.
- **1 km is the grid, not always the detail.** Where Sentinel-1 passes are sparse, the manual puts the effective resolution of the index at 2 to 10 km.
- **Two dates are not a season.** The numbers above describe two days in one year.

## How to open it for another park

In [Copernicus Browser](https://browser.dataspace.copernicus.eu), both products are under Copernicus Land Monitoring Service, Bio-geophysical Parameters, Soil Moisture.

- Choose a product and a date, then place a marker on the map. The Browser shows the value at that point and, from the chart icon, its history for up to five years.
- To take the data away, use Download, Analytical, pick TIFF (32-bit float) and the raw layers, and tick the data mask.

The analytical download needs a free account.

The downloaded files hold digital numbers from 0 to 200. Multiplying by 0.5 gives percent. Higher numbers are flags or no data. A park average takes a few lines with rasterio and GeoPandas:

```python
import geopandas as gpd
import rasterio
from rasterio.mask import mask

park = gpd.read_file("serengeti_wdpca.shp")

with rasterio.open("SWI100_raw.tiff") as src:
    data, _ = mask(src, park.to_crs(src.crs).geometry, crop=True, filled=False)

dn = data[0]                       # band 1: digital numbers
ok = ~dn.mask & (dn <= 200)        # 0 to 200 are values; flags and no data are higher
print(round(float(dn[ok].mean()) * 0.5, 1))   # percent = DN x 0.5
```

The park boundary comes from the World Database on Protected and Conserved Areas (WDPCA), December 2026.

## What park managers can do with it

- **Look up your own park.** Coverage is now global and the record goes back to January 2015, so a dry year can be set against the years before it.
- **Know what each product gives.** Both are maps. The surface product is the radar reading itself, with gaps on days and in places no satellite passed. The index covers every pixel every day, at the cost of blending in coarser data and a model.
- **Compare a fast layer with a slow one.** A low T = 2 with a higher T = 100 means recent readings are drier than those of the past months. When both are low, the dry readings go back further.
- **Check the pass dates before comparing two surface maps.** A difference between maps can come from the hour of the pass or from a seam between tracks.
- **Treat it as context.** These are relative values from radar and a simple model. They add to rain gauges, river levels and field observation, and do not replace them.

## Sources

- Copernicus Data Space Ecosystem (7 December 2026). [From the surface to the roots: Copernicus expands soil moisture monitoring worldwide](https://dataspace.copernicus.eu/news/2026-12-7-surface-roots-copernicus-expands-soil-moisture-monitoring-worldwide).
- Copernicus Land Monitoring Service. [Product user manual: Soil Water Index 1 km, version 3](https://land.copernicus.eu/en/technical-library/product-user-manual-soil-water-index-version-3/@@download/file).
- Copernicus Land Monitoring Service. [Validation report: Soil Water Index 1 km, version 1](https://land.copernicus.eu/en/technical-library/validation-report-soil-water-index-version-1/@@download/file), appendix on T values and soil depth.
- Copernicus Land Monitoring Service. Surface Soil Moisture 1 km version 2 and Soil Water Index 1 km version 3, global, daily. Accessed through [Copernicus Browser](https://browser.dataspace.copernicus.eu) on 12 December 2026.
- Copernicus SentiWiki. [Sentinel-1 mission](https://sentiwiki.copernicus.eu/web/s1-mission).
- UNEP-WCMC and IUCN (2026). [Protected Planet](https://www.protectedplanet.net): The World Database on Protected and Conserved Areas (WDPCA), December 2026.
- This article was prepared using European Union's Copernicus Land Monitoring Service information.
- Code and result tables for the figures: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/soil-moisture-2026-12)
