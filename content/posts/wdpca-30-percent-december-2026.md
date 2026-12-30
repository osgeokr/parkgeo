---
title: "30x30: only 13 of 247 countries and territories protect 30% of both land and sea"
slug: "wdpca-30-percent-december-2026"
date: 2026-12-05T22:00:00-04:00
categories: ["policy"]
summary: "A count from Protected Planet's December 2026 data: 48 places exceed 30% on land and 33 at sea, but few do both, and conserved areas outside protected areas still move the numbers in only a handful of countries."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/wdpca-30x30-hero.png"
imageFit: "contain"   # chart image: show whole, do not crop
imageAlt: "Bar chart of the 13 countries and territories above 30% protection on both land and sea, and six above 30% on land with no marine area recorded"
imageCaption: "Places above 30% on both land and sea, and six above 30% on land with no marine area recorded. Names as listed by Protected Planet."
imageCredit: "Chart: ParkGeo. Data: UNEP-WCMC and IUCN, WDPCA, December 2026"
socialImage: "/images/social/wdpca-30-percent-december-2026.jpg"
socialText:
  - "Only 13 of 247 countries and territories top 30% protection on both land and sea."
  - "ParkGeo read all 247 country pages of Protected Planet's December 2026 data. 48 places are above 30% on land and 33 at sea, but few do both, and 12 of the 13 are small islands and territories. Worldwide, coverage stands at 18.68% of land and 10.01% of the ocean, four years before the 2030 deadline."
socialCredit: "Data: Protected Planet (UNEP-WCMC and IUCN), WDPCA, December 2026"
socialTags: "#30x30 #protectedareas #ProtectedPlanet #biodiversity #KunmingMontreal #conservation #marineprotectedareas #OECM #conservationdata #opendata #nationalparks #GBF"
---

Four years before the 2030 deadline, only 13 countries and territories have more than 30% of both their land and their sea in protected and conserved areas.

Forty-eight have passed the mark on land and 33 at sea, according to the December 2026 release of the World Database on Protected and Conserved Areas (WDPCA), which ParkGeo compiled from the 247 country pages of Protected Planet.

Worldwide, coverage stands at 18.68% of land and 10.01% of the ocean.

## Few pass 30% on both land and sea

Target 3 of the Kunming-Montreal Global Biodiversity Framework, known as 30x30, calls for at least 30% of land and of sea to be conserved by 2030 through protected areas and other effective area-based conservation measures (OECMs). Progress is measured with the WDPCA, which UNEP-WCMC and IUCN publish every month on Protected Planet.

Protected Planet offers a downloadable file of global statistics, but no single table of national figures. Those sit on each country page. We read all 247 pages and put the numbers side by side.

| Area share at or above 30% | Land | Marine | Both | Either |
|---|---|---|---|---|
| Protected areas only | 46 | 33 | 13 | 66 |
| Protected areas and OECMs | 48 | 33 | 13 | 68 |

Twelve of the 13 places above 30% on both counts have less than 20,000 km² of land, and ten have less than 2,000 km². Most are small islands with very large marine protected areas. Panama, at 74,577 km², is the exception.

Six more places are above 30% on land and have no marine area in the data at all: Bhutan, Zambia, Luxembourg, Armenia, Slovakia and Bolivia. We list them separately instead of adding them to the 13.

Just below the land threshold are Japan (29.92%), Austria (29.66%), Mozambique (29.51%) and France (29.45%).

## OECMs lift two countries past 30%

OECMs are sites that are not protected areas but deliver lasting conservation results. Country pages give coverage with and without them, so the difference shows what they contribute.

![Stacked bar chart of 25 countries and territories where OECMs raise the protected share of land or sea](/images/2026/12/wdpca-30x30-oecm.png "Coverage from protected areas alone and with OECMs added, ordered by the size of the increase. *(Chart: ParkGeo. Data: UNEP-WCMC and IUCN, WDPCA, December 2026)*")

Only 27 of the 247 places have OECM figures, and the share changes in 25 of them.

Algeria goes from 4.66% of land to 54.41%, and Morocco from 2.14% to 33.75%. These are the only two that cross 30% on land because of OECMs.

Ghana, Guernsey, Uruguay and Colombia also gain more than seven percentage points on land, and Colombia and Canada gain the most at sea.

Elsewhere the effect is small. Globally, OECMs add 1.17 percentage points on land and 0.28 at sea.

{{< related "posts/arabian-oryx-range-protected-areas" >}}

## How to collect the figures

The national figures can be collected with a short Python script. The list of countries comes from the site's own search results, and each country page carries its statistics as JSON in an HTML attribute.

```python
import html, json, re, time, requests

BASE = "https://www.protectedplanet.net"
ATTR = "data-turbo-mount-region-country-pages-props-value"

def list_countries():
    found, page, pages = [], 1, 1
    while page <= pages:
        r = requests.get(BASE + "/en/search-areas-results",
                         params={"geo_type": "country", "requested_page": page},
                         headers={"Accept": "application/json"}, timeout=60)
        block = r.json()["areas"]
        pages = int(block["totalPages"])
        found += [(a["url"].split("/")[-1], a["title"]) for a in block["areas"]]
        page += 1
        time.sleep(0.3)
    return found

def read_country(iso3):
    page = requests.get(f"{BASE}/en/country/{iso3}", timeout=60).text
    props = json.loads(html.unescape(re.search(ATTR + r'="([^"]*)"', page).group(1)))
    return props["data"]   # "wdpa": protected areas only, "wdpa_oecm": with OECMs
```

Each of the two blocks has a `coverage` list with a `terrestrial` and a `marine` entry, holding `protected_percentage`, `protected_km2` and `total_km2`.

For regular or large-scale use, Protected Planet provides an official API on request.

## What park managers can do with it

- **Check your own country's page.** The figures there are what the world sees. If they differ from national statistics, the cause is usually data that has not been submitted or updated in the WDPCA.
- **Read the area figure for what it is.** Target 3 also asks for effective management, ecological representation, connectivity and equitable governance. Passing 30% in area is one condition among several.
- **Look at OECMs.** Algeria and Morocco show how much recognising and reporting conserved areas outside the protected area system can change a national figure. Most countries have not reported any.
- **Track change monthly.** The database is updated every month, so the same script can be rerun to see which countries move.

Some limits apply. The numbers are taken from public web pages, not from the official API, and should be checked against the country page before being cited.

In six places the marine protected area reported is larger than the total marine area, so their 100% values need care. A few places show zero for both land and sea area, which appears to mean missing values and not an absence of protected areas.

The Protected Planet Report 2024 counted 51 countries and territories above 30% on land; the two counts use different dates and methods and are not directly comparable.

*Disclosure: the author took part, in a professional capacity, in preparing the Dominican Republic's 2026 update to the WDPCA.*

## Sources

- UNEP-WCMC and IUCN (2026). [Protected Planet: The World Database on Protected and Conserved Areas (WDPCA)](https://www.protectedplanet.net), December 2026 release.
- Protected Planet. [Calculating protected and conserved area coverage](https://www.protectedplanet.net/en/resources/calculating-protected-area-coverage).
- UNEP-WCMC and IUCN (2024). Protected Planet Report 2024.
- Convention on Biological Diversity (2022). Kunming-Montreal Global Biodiversity Framework, Target 3.
- Method and full code (in Korean): [foss4g.tistory.com/2153](https://foss4g.tistory.com/2153)
- Flags: [flag-icons](https://github.com/lipis/flag-icons)
