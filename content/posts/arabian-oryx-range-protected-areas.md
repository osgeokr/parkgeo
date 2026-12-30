---
title: "The Arabian oryx has recovered on 1% of its former range, nearly all of it inside protected areas"
slug: "arabian-oryx-range-protected-areas"
date: 2026-12-09T08:10:00-04:00
categories: ["data"]
summary: "ParkGeo overlaid the IUCN Red List range of the Arabian oryx, moved from Vulnerable to Near Threatened this month, on protected area boundaries. The animal lives in seven sites covering 25,825 km², about 1% of its former range, and 98% of that lies inside protected areas."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/oryx-range-map-hero.png"
imageFit: "contain"   # map figure: show whole, do not crop
imageAlt: "Map of the Arabian Peninsula with the former range of the Arabian oryx, its seven current range sites and protected areas, beside a photo of an oryx and its Red List category moving from Vulnerable to Near Threatened"
imageCaption: "Current and former range of the Arabian oryx on the IUCN Red List, with protected areas in the 12 states the range touches."
imageCredit: "Map: ParkGeo. Data: IUCN Red List 2026-2; Protected Planet, WDPCA December 2026. Photo: Charles J. Sharp, CC BY-SA 3.0"
socialImage: "/images/social/arabian-oryx-range-protected-areas.jpg"
socialText:
  - "The Arabian oryx has recovered on 1% of its former range, nearly all of it inside protected areas."
  - "IUCN moved the Arabian oryx from Vulnerable to Near Threatened this month. ParkGeo overlaid its Red List range on protected area boundaries: the animal lives in seven sites covering 25,825 km², about 1% of its former range, and 98% of that lies inside protected areas."
socialCredit: "Data: IUCN Red List of Threatened Species 2026-2; Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026. Photo: Charles J. Sharp, Wikimedia Commons, CC BY-SA 3.0"
socialTags: "#ArabianOryx #IUCNRedList #protectedareas #ProtectedPlanet #reintroduction #conservation #biodiversity #GIS #GeoPandas #opendata #conservationtech #wildlife"
---

The Arabian oryx, hunted out of the wild in the 1970s, moved one step further from extinction this month. Its recovery is real, and it is confined to seven sites that together cover about 1% of the land the animal once roamed.

IUCN moved the species from Vulnerable to Near Threatened in the Red List update it announced on 3 December. ParkGeo overlaid the range map published with the new assessment on the World Database on Protected and Conserved Areas (WDPCA).

The current range covers 25,825 km². Of that, 98.1% lies inside protected areas.

## Back in the wild, in four countries

The new assessment, dated 6 June 2026, counts 1,240 to 1,310 mature animals in the wild and describes the population as increasing. The previous assessment, in 2016, listed the species as Vulnerable.

Every wild herd descends from animals bred in captivity and released. The Red List records the oryx as reintroduced in Israel, Oman, Saudi Arabia and the United Arab Emirates, and as extinct in eight other states of its former range, from Egypt's Sinai to Yemen.

The assessment counts seven locations and describes the population as severely fragmented.

## Seven sites, 1% of the former range

The range map that comes with the assessment holds eight polygons. Seven are the current, reintroduced range. The eighth is the former range, where the species is now extinct.

The former range covers about 2.6 million km², most of the Arabian Peninsula and the deserts to its north. The seven current sites add up to 25,825 km², or 0.98% of the original range.

| Site | Country | Range (km²) | Inside protected areas |
| :--- | :--- | ---: | ---: |
| 'Uruq Bani Ma'arid | Saudi Arabia | 12,760 | 100% |
| Arabian Oryx Protected Area | United Arab Emirates | 6,000 | 100% |
| The Arabian Oryx Reserve | Oman | 2,839 | 100% |
| Imam Saud bin Abdulaziz Royal Reserve | Saudi Arabia | 2,251 | 100% |
| Al Marmoun Desert | United Arab Emirates | 954 | 100% |
| Israel | Israel | 794 | 39% |
| Dubai Desert Conservation Reserve | United Arab Emirates | 227 | 100% |

One site, 'Uruq Bani Ma'arid on the edge of the Empty Quarter in Saudi Arabia, makes up almost half of the total.

## What the 98% does and does not show

Six of the seven sites lie entirely inside protected areas. That figure needs a caveat, because it is partly built into the map.

In those six sites the range polygon is, in effect, the boundary of a protected area. The Red List mappers drew the range along the reserve. The 100% is therefore less a finding than a statement of how the species survives: in reserves, and nowhere else.

The site in Israel is the exception. Its polygon does not follow a reserve boundary, and 39% of it falls inside protected areas, spread across seven nature reserves and national parks.

The assessment itself estimates that 81 to 90% of the population is protected. It lists drought, hunting and livestock farming as threats, and small, separate sites leave little room to move when a dry year comes.

## Protected land in the former range is 15 times larger

Protected areas cover far more of the oryx's former range than the oryx does. They overlap 377,908 km² of it, or 14.5%. That is about 15 times the area the animal occupies today, and most of it is in Saudi Arabia and Oman.

That figure is not a count of places ready for oryx. A protected area on the map may be mountain, coast or grazed land, and the WDPCA does not record whether a site is fenced, patrolled or suitable. It does suggest that land set aside in law is not what limits the species.

{{< related "posts/wdpca-30-percent-december-2026" >}}

## How to run it on another species

The range data is free for non-commercial use from the species page on the Red List website, under Download, Spatial data. It requires a free account and a short description of the intended use. The raw files may not be redistributed.

Two attribute codes separate the polygons: `presence` (1 is extant, 5 is extinct) and `origin` (1 is native, 2 is reintroduced). With GeoPandas, the overlap with protected areas takes a few lines:

```python
import geopandas as gpd

EQUAL_AREA = "ESRI:54009"   # Mollweide, for areas

rng = gpd.read_file("T15569A288835565.gpkg").to_crs(EQUAL_AREA)
extant = rng[rng["presence"] == 1]

pa = gpd.read_file("wdpca_polygons.gpkg").to_crs(EQUAL_AREA)
pa = pa[(pa["STATUS"] != "Proposed")
        & (~pa["DESIG_ENG"].str.contains("UNESCO-MAB", na=False))
        & (pa["REALM"] != "Marine")]

for _, site in extant.iterrows():
    hits = pa[pa.intersects(site.geometry)]
    inside = hits.union_all().intersection(site.geometry).area
    print(site["dist_comm"], round(inside / site.geometry.area * 100, 1))
```

Protected areas were downloaded country by country from Protected Planet for the 12 states the range touches. Proposed sites and UNESCO biosphere reserves were left out, as is usual for coverage statistics, and so were marine sites, since the oryx is a land animal. Merging the overlapping protected areas before intersecting keeps land from being counted twice.

Syria is missing from the result. Its protected areas are recorded in the WDPCA as points without boundaries.

## What park managers can do with it

- **Check what the map says about your site.** The Red List range of any assessed species can be laid over a park boundary in minutes, with the same two codes.
- **Read range polygons with care.** For reintroduced species the range may simply trace a reserve. An overlap of 100% can describe the mapping, not the animals.
- **Look at former range as well as current range.** Protected areas inside the former range are a first list of places to assess for reintroduction, not a shortlist.
- **Keep the terms in mind.** Results and maps can be published with attribution. The spatial data itself cannot be passed on.

## Sources

- IUCN (3 December 2026). [Sei whale and Arabian oryx recoveries highlight conservation wins in IUCN Red List update](https://iucn.org/press-release/202612/sei-whale-and-arabian-oryx-recoveries-highlight-conservation-wins-iucn-red).
- IUCN SSC Antelope Specialist Group (2026). [*Oryx leucoryx*](https://www.iucnredlist.org/species/15569/288835565). The IUCN Red List of Threatened Species 2026: e.T15569A288835565.
- UNEP-WCMC and IUCN (2026). [Protected Planet](https://www.protectedplanet.net): The World Database on Protected and Conserved Areas (WDPCA), December 2026.
- Natural Earth. [1:50m Cultural Vectors](https://www.naturalearthdata.com).
- Photo: Charles J. Sharp, Sharp Photography, via Wikimedia Commons, CC BY-SA 3.0.
- Method and full analysis (in Korean): [foss4g.tistory.com/2156](https://foss4g.tistory.com/2156)
- Code and result tables for the figure: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/oryx-2026-12)
