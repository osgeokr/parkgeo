---
title: "In Google's new forest type map, primary forest all but stops at the park boundary"
slug: "forty-forest-types-two-national-parks"
date: 2026-12-06T10:00:00-04:00
categories: ["data"]
summary: "ParkGeo ran the open ForTy 2020 map over Jirisan in Korea and Valle Nuevo in the Dominican Republic. Primary forest covers 64% and 48% of the parks, and 8% and 6% of the first kilometre outside them. The map's own limits say that gap should be read with care."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/forty-parks-hero.png"
imageFit: "contain"   # map figure: show whole, do not crop
imageAlt: "Forest type maps of Jirisan National Park in Korea and Valle Nuevo National Park in the Dominican Republic, with a 5 km zone around each"
imageCaption: "Forest types in and around Jirisan and Valle Nuevo national parks in 2020, from the ForTy map. Both parks are drawn to the same scale."
imageCredit: "Map: ParkGeo. Data: ForTy 2020 v1, CC BY 4.0; Protected Planet, October 2026"
socialImage: "/images/social/forty-forest-types-two-national-parks.jpg"
socialText:
  - "In Google's new forest type map, primary forest all but stops at the park boundary."
  - "ParkGeo ran the open 10 m map ForTy 2020 over two national parks. Primary forest covers 64.5% of Jirisan in Korea and 48.1% of Valle Nuevo in the Dominican Republic, and only 8.4% and 6.0% of the first kilometre outside them. The map has known limits, so the gap should be read with care."
socialCredit: "Data: Forest Typology (ForTy) 2020 v1, Neumann et al. 2026, CC BY 4.0. Park boundaries: Protected Planet"
socialTags: "#remotesensing #forestmonitoring #protectedareas #nationalparks #primaryforest #earthobservation #GIS #QGIS #conservationtech #opendata #Jirisan #ValleNuevo"
---

A global map released by Google in October sorts every forest on Earth into types, from primary forest to timber plantation. Applied to two national parks on opposite sides of the world, it shows the same pattern in both: primary forest fills much of the park and almost none of the land just outside.

ParkGeo ran the open dataset over Jirisan National Park in the Republic of Korea and Valle Nuevo National Park in the Dominican Republic. Primary forest covers 64.5% of Jirisan and 48.1% of Valle Nuevo. In the first kilometre outside the boundary, the share falls to 8.4% and 6.0%.

That contrast is striking, but the dataset's own documentation gives reasons not to read it simply as proof that the parks work.

## A map of forest types, not tree cover

Forest Typology 2020, known as ForTy, was published on 22 October by Google DeepMind and Google Research with the World Resources Institute and the International Institute for Applied Systems Analysis. Google describes it as sorting "every 10-by-10-meter patch of land" into six classes for the year 2020.

Most global forest maps record where trees are. This one records what kind of forest they form, using categories from the UN Food and Agriculture Organization and the EU Deforestation Regulation:

| Class | What it means |
| :--- | :--- |
| Primary forest | Native natural forest with no visible human disturbance |
| Naturally regenerating forest | Forest that grew back mainly on its own, including secondary forest |
| Planted forest | Planted or seeded, with a rotation longer than 40 years |
| Plantation forest | Intensively managed, even-aged, rotation of 40 years or less |
| Tree crops and agroforestry | Oil palm, rubber, orchards and similar, counted as farmland |
| Other land | Everything else, including grassland and tree cover under 10% |

The model was trained on about 1.7 million labelled locations, according to Google. Checked against more than 9,000 randomly chosen sites, it picked the right class 90% of the time.

Accuracy varies by class. The paper behind the map reports F1 scores of 82.9% for primary forest and 72.6% for naturally regenerating forest. Planted forest is the weakest class at 58.2%, the Earth Engine catalogue notes.

## What the map shows in two parks

Jirisan, designated in 1967, is Korea's first national park and covers 481 km² of temperate mountain forest. Valle Nuevo covers 906 km² of the Dominican Republic's central highlands.

Inside Jirisan, the map finds 310 km² of primary forest, 136 km² of naturally regenerating forest and 32 km² of planted forest. Almost nothing falls into other land.

Valle Nuevo is more mixed. Primary forest covers 436 km² and naturally regenerating forest 246 km², but 197 km², more than a fifth of the park, is other land. A band of plantation forest, 26 km² in all, runs through the middle of the park.

![Stacked bars of forest type shares inside each park, in the first kilometre outside and from 1 to 5 km outside](/images/2026/12/forty-parks-zones.png "Forest type shares inside the two parks and in two zones outside the boundary. *(Chart: ParkGeo. Data: ForTy 2020 v1, CC BY 4.0; Protected Planet, October 2026)*")

Two results stand out when the parks are set side by side.

Trees planted by people fall into different classes. In Jirisan they are all planted forest, with long rotations. In Valle Nuevo they are all plantation forest, with short ones. The map does not treat planted trees as one category.

And in both parks the mix of classes changes sharply at the boundary. Around Jirisan, planted forest and other land take over. Around Valle Nuevo, naturally regenerating forest and other land do.

## Three reasons for caution

**Primary forest does not mean untouched forest.** The class is defined by the absence of visible human disturbance. That is a matter of history, which a satellite cannot see directly. The catalogue warns that mature secondary forest can look like primary forest. Jirisan's 64.5% is better read as forest with no clear sign of human activity from above.

**The boundary effect may not be a protection effect.** The sharp change at the park edge may reflect real differences in management. But the paper lists other datasets among the model's training sources, including an earlier natural forest map and a database of planted forests, and those may carry boundary information of their own.

**The map is unsure at forest edges.** Among pixels classed as primary forest, the average probability is 0.55 in Jirisan and 0.62 in Valle Nuevo at 10 to 20 metres from the edge of a primary forest patch. At 200 metres inside it rises to 0.96 and 0.98. The catalogue says the class is deliberately conservative near roads, settlements and farmland.

Valle Nuevo's other land also needs a field check. The class includes grassland and sparse woodland as well as cropland, so the 197 km² cannot be read as farmland. It is probably a mix of highland grassland, burned areas and fields.

{{< related "posts/google-gem-15-v1-1-elevation-bukhansan" >}}

## How to run it on another park

The data is free under a CC BY 4.0 licence. It is available in Google Earth Engine as `projects/nature-trace/assets/forest_typology/forest_typology_2020_v1_0_collection` and as downloadable tiles on Figshare, grouped by grid zone.

Each tile holds five bands, one per forest class, with probabilities stored as whole numbers from 0 to 250. Other land is whatever remains. The class map is made by taking the most likely class in each pixel:

```python
import numpy as np
import rasterio

with rasterio.open("forty_tile.tif") as src:
    p = src.read().astype("int16")      # 5 bands, 0 to 250
p = p[:, ::-1, :]                       # tiles are stored south to north

other = 250 - p.sum(axis=0)             # probability of other land
classes = np.vstack([p, other[None]]).argmax(axis=0) + 1
# 1 primary ... 5 tree crops, 6 other land
```

One detail cost time. The Figshare tiles store their rows from south to north. They open correctly in QGIS, but cropping and merging them in Python returns empty results until each tile is flipped, as in the third line above.

After that, the work is ordinary GIS: clip to a park boundary from Protected Planet, count pixels by class, and multiply by 0.01 hectares. The pixel count matched the boundary area to within 0.01 km² in both parks.

## What park managers can do with it

- **Get a first forest type map.** Many parks have no map that separates old forest from regrowth and plantations. This gives a consistent starting point for any protected area in the world.
- **Decide where to look.** The plantation band in Valle Nuevo and the planted stands on Jirisan's western edge are places to check on the ground.
- **Compare parks on the same terms.** Because one model covers the whole world, shares can be compared across countries, with the caveats above.
- **Watch for change.** Google has also released an early annual series for 2017 to 2025 that shows what replaced lost forest. It is still being improved.

The probabilities are not calibrated, the catalogue says, and the map describes a single year. Local forest inventories and field knowledge should take priority where they exist.

*Disclosure: the author works for the Korea National Park Service, which manages Jirisan National Park, and on a cooperation project with the Dominican Republic's Ministry of Environment in which Valle Nuevo is a project site. ParkGeo is independent of both.*

## Sources

- Google DeepMind (22 October 2026). [Beyond tree cover: mapping the world's forest types](https://deepmind.google/blog/beyond-tree-cover-mapping-the-worlds-forest-types/).
- Neumann, M., Raichuk, A., Potapov, P., Lesiv, M., et al. (2026). Global forest typology at 10-meter resolution for forest and land-use monitoring. Scientific Data, 13, 1434. [doi.org/10.1038/s41597-026-08299-5](https://doi.org/10.1038/s41597-026-08299-5)
- Google Earth Engine Data Catalog. [Forest Typology (ForTy) 2020 v1.0](https://developers.google.com/earth-engine/datasets/catalog/projects_nature-trace_assets_forest_typology_forest_typology_2020_v1_0_collection).
- [Forest Typology 2020 v1](https://plus.figshare.com/articles/dataset/_i_Forest_Typology_2020_v1_i_/32288616), Figshare.
- UNEP-WCMC and IUCN (2026). Protected Planet, October 2026 release: [Jirisan](https://www.protectedplanet.net/767), [Valle Nuevo](https://www.protectedplanet.net/478142).
- Method and full analysis (in Korean): [foss4g.tistory.com/2146](https://foss4g.tistory.com/2146)
- Data and code for the figures: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/forty-2026-12)
