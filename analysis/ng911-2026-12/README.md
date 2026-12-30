# Next Generation 911 in US national parks

Data and code behind [Making National Parks Safer Act would check 911 technology at US park call centers](https://parkgeo.org/2026/12/making-national-parks-safer-act-next-generation-911/).

- `ng911_facts.csv`: the three counts used, each with its period, source and page.
- `parkgeo_ng911_figures.py`: draws the article figure and the news card.
- `figures/`: the figures as published.

```
python parkgeo_ng911_figures.py fonts figures
```

The counts come from two reports with different dates and definitions, so they should not be read as parts of one total.

- GAO (2024). Next Generation 911, GAO-24-106783: https://www.gao.gov/products/gao-24-106783
- Emergency Communications Preparedness Center. Annual Strategic Assessment, calendar year 2023: https://www.govinfo.gov/content/pkg/CMR-HS2-00193188/pdf/CMR-HS2-00193188.pdf
