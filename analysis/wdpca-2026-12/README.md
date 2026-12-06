# WDPCA national coverage, December 2026

Data and code behind the ParkGeo article
[Only 13 of 247 countries and territories top 30% protection on both land and sea](https://parkgeo.org/2026/12/wdpca-30-percent-december-2026/).

## Files

| File | What it is |
|---|---|
| `wdpca_country_coverage_2026-12.csv` | Land and marine coverage for 247 countries and territories, with and without OECMs |
| `global_statistics_2026-12-01.csv` | Global statistics file downloaded from Protected Planet |
| `wdpca_country_coverage.py` | Collects the country table from the Protected Planet country pages |
| `wdpca_30x30_analysis.ipynb` | Notebook: collection, counts and the Korean figures |
| `parkgeo_figures_en.py` | Figures used in the article (English, with the ParkGeo logo) |
| `wdpca_30x30_both_flags.py`, `wdpca_30x30_both_flags_wide.py`, `wdpca_30x30_more_charts.py` | Korean figures |
| `country_names_ko.csv` | Korean names (Ministry of Foreign Affairs of the Republic of Korea, national standard codes, July 2026) and flag file codes |
| `figures-ko/` | Korean figures used on the author's blog |
| `flags/`, `fonts/` | Flag SVGs and logo fonts used by the figure scripts |

## Notes

- The country table in this folder was read from the public Protected Planet country pages on 5 December 2026.
  `wdpca_country_coverage.py` does the same collection as a standalone script. Check a value against its
  country page before citing it.
- Coverage is by area only. It says nothing about management effectiveness or the other elements of Target 3.
- The figure scripts render HTML with headless Chrome through Playwright.

## Sources and licences

- Statistics: UNEP-WCMC and IUCN, Protected Planet, World Database on Protected and Conserved Areas (WDPCA),
  December 2026. https://www.protectedplanet.net
- Flags: flag-icons (MIT). https://github.com/lipis/flag-icons
- Fonts: Space Grotesk and JetBrains Mono (SIL Open Font License).
