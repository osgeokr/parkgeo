"""Collect national protected-area coverage statistics from Protected Planet.

Source : https://www.protectedplanet.net (UNEP-WCMC and IUCN, WDPCA)
Method : 1) read the site's own "Countries" list (search-areas-results, 9 per page)
         2) open every country page found there
         3) read the coverage figures embedded in the page
            (attribute data-turbo-mount-region-country-pages-props-value)
Output : wdpca_country_coverage_YYYY-MM.csv in the folder of this script

No country codes are typed in by hand: the list comes from the website itself.
Requires: Python 3.9+, requests  (pip install requests)
Usage   : python wdpca_country_coverage.py
"""
import csv
import html
import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import requests

BASE = "https://www.protectedplanet.net"
LIST_URL = BASE + "/en/search-areas-results"
ATTR = "data-turbo-mount-region-country-pages-props-value"
PAUSE = 0.3  # seconds between requests, to stay polite to the server

session = requests.Session()
session.headers.update({
    "User-Agent": "wdpca-country-coverage/1.0 (research script)",
    "Accept-Language": "en",
})


def get(url, **kwargs):
    """GET with a few retries."""
    for attempt in range(4):
        try:
            r = session.get(url, timeout=60, **kwargs)
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed: {url}")


def list_countries():
    """Return [(iso3, name, n_sites_text)] from the site's Countries list."""
    found, page, total_pages, total = [], 1, 1, None
    while page <= total_pages:
        r = get(LIST_URL,
                params={"geo_type": "country", "requested_page": page},
                headers={"Accept": "application/json",
                         "X-Requested-With": "XMLHttpRequest"})
        block = r.json()["areas"]
        total_pages, total = int(block["totalPages"]), int(block["total"])
        for a in block["areas"]:
            found.append((a["url"].rstrip("/").split("/")[-1], a["title"],
                          a.get("totalAreas", "")))
        page += 1
        time.sleep(PAUSE)
    # keep order, drop duplicates
    seen, unique = set(), []
    for item in found:
        if item[0] not in seen:
            seen.add(item[0])
            unique.append(item)
    if total is not None and len(unique) != total:
        print(f"warning: site reports {total} entries, collected {len(unique)}",
              file=sys.stderr)
    return unique


def num(value):
    """'18,551' -> '18551'; None -> ''."""
    return "" if value is None else str(value).replace(",", "")


def coverage(props, db, realm):
    """Pick one coverage block: db = wdpa | wdpa_oecm, realm = terrestrial | marine."""
    for c in (props.get("data", {}).get(db) or {}).get("coverage", []):
        if c.get("type") == realm:
            return c
    return {}


def read_country(iso3):
    r = get(f"{BASE}/en/country/{iso3}")
    if r is None:
        return None
    m = re.search(ATTR + r'="([^"]*)"', r.text)
    if not m:
        return None
    return json.loads(html.unescape(m.group(1)))


def main():
    countries = list_countries()
    print(f"countries and territories listed on the site: {len(countries)}")
    rows, missing = [], []
    for i, (iso3, name, n_sites) in enumerate(countries, 1):
        props = read_country(iso3)
        time.sleep(PAUSE)
        if props is None:
            missing.append(iso3)
            continue
        pa_l, pa_m = coverage(props, "wdpa", "terrestrial"), coverage(props, "wdpa", "marine")
        oe_l, oe_m = coverage(props, "wdpa_oecm", "terrestrial"), coverage(props, "wdpa_oecm", "marine")
        oecm = bool(oe_l or oe_m)
        if not oecm:  # no separate PA + OECM figures: same as PA only
            oe_l, oe_m = pa_l, pa_m
        m_sites = re.match(r"[\d,]+", n_sites or "")
        rows.append({
            "iso3": iso3,
            "name": name,
            "sites": num(m_sites.group(0)) if m_sites else "",
            "land_total_km2": num(pa_l.get("total_km2")),
            "land_pa_km2": num(pa_l.get("protected_km2")),
            "land_pa_pct": num(pa_l.get("protected_percentage")),
            "land_pa_oecm_km2": num(oe_l.get("protected_km2")),
            "land_pa_oecm_pct": num(oe_l.get("protected_percentage")),
            "marine_total_km2": num(pa_m.get("total_km2")),
            "marine_pa_km2": num(pa_m.get("protected_km2")),
            "marine_pa_pct": num(pa_m.get("protected_percentage")),
            "marine_pa_oecm_km2": num(oe_m.get("protected_km2")),
            "marine_pa_oecm_pct": num(oe_m.get("protected_percentage")),
            "oecm_reported": "yes" if oecm else "no",
        })
        if i % 25 == 0:
            print(f"  {i}/{len(countries)}")

    out = Path(__file__).resolve().parent / f"wdpca_country_coverage_{date.today():%Y-%m}.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    def pct(row, key):
        return float(row[key] or 0)

    land = [r for r in rows if pct(r, "land_pa_oecm_pct") >= 30]
    sea = [r for r in rows if pct(r, "marine_pa_oecm_pct") >= 30]
    both = [r for r in land if pct(r, "marine_pa_oecm_pct") >= 30]
    print(f"saved: {out.name} ({len(rows)} rows)")
    if missing:
        print("no data page:", ", ".join(missing))
    print(f"land >= 30%: {len(land)} | marine >= 30%: {len(sea)} | both: {len(both)}")
    print("both:", ", ".join(r["iso3"] for r in both))


if __name__ == "__main__":
    main()
