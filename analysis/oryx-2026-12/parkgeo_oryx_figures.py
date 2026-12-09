"""ParkGeo article figures for the Arabian oryx story (English, logo on every figure).

Usage: python parkgeo_oryx_figures.py <project dir> [--no-logo] [--ko]

With --no-logo the figures are written to figures/blog/ without the ParkGeo logo (for the Korean blog post).
With --ko only the map is made, in Korean and without the logo: figures/blog/oryx-range-map-hero-ko.png.
Site names stay as they are in the data; country names and the other labels are in Korean.

Reads, relative to <project dir>:
  data/iucn/extracted/*.gpkg                      IUCN Red List range of Oryx leucoryx (made by the notebook)
  data/wdpca/extracted/<ISO3>/*/*polygons.shp     WDPCA protected areas of the 12 range states (made by the notebook)
  data/naturalearth/ne_50m_admin_0_countries.geojson
  results/oryx_sites_protection.csv               one row per range site (made by the notebook)
  data/photo/Arabian_oryx_Charles_J_Sharp.jpg     photo by Charles J. Sharp, Wikimedia Commons, CC BY-SA 3.0
  fonts/                                          logo fonts (woff2)
Writes figures/oryx-range-map-hero.png (map, 1600 x 900 at 2x) and figures/oryx-range-numbers.png (chart).

The IUCN range polygons are only drawn, never written out: the raw spatial data may not be redistributed.
"""
import base64, io, sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(sys.argv[1])
KO = "--ko" in sys.argv
NO_LOGO = "--no-logo" in sys.argv or KO
FONTS, OUT = ROOT / "fonts", ROOT / "figures" / ("blog" if NO_LOGO else "")
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
GREEN, SAND, LAND, SEA, BORDER = "#0f6b43", "#f3d9a0", "#ecebe6", "#cfdfe8", "#a0a9a5"
PA_FILL, PA_EDGE = "#8fd0ae", "#2a7d59"
# IUCN Red List category colours, least to most threatened
CATEGORIES = [("LC", "Least Concern", "#60C659", "#000"), ("NT", "Near Threatened", "#CCE226", "#000"),
              ("VU", "Vulnerable", "#F9E814", "#000"), ("EN", "Endangered", "#FC7F3F", "#000"),
              ("CR", "Critically Endangered", "#D81E05", "#fff"), ("EW", "Extinct in the Wild", "#542344", "#fff"),
              ("EX", "Extinct", "#000000", "#fff")]
FONT = ('"Noto Sans CJK KR","Noto Sans KR","Malgun Gothic",sans-serif' if KO
        else '"Noto Sans","Segoe UI",Arial,sans-serif')
if KO:
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "Malgun Gothic", "sans-serif"]
# Text on the map figure, English or Korean
T = {
    "title": "Where the Arabian oryx lives now, and where it used to",
    "current": "Current range", "former": "Former range", "pa": "Protected areas",
    "name": "Arabian oryx", "category": "IUCN Red List category",
    "from": "Vulnerable", "to": "Near Threatened",
    "src": ("Data: IUCN Red List 2026-2 (IUCN SSC Antelope Specialist Group 2026); Protected Planet, WDPCA December 2026; "
            "Natural Earth.<br>Photo: Charles J. Sharp, Sharp Photography, via Wikimedia Commons (CC BY-SA 3.0)."),
    "countries": {}, "sites": {},
}
if KO:
    T.update({
        "title": "아라비아오릭스가 지금 사는 곳과 예전에 살던 곳",
        "current": "현재 분포역", "former": "과거 분포역", "pa": "보호지역",
        "name": "아라비아오릭스", "category": "IUCN 적색목록 등급",
        "from": "취약", "to": "준위협",
        "src": ("자료: IUCN 적색목록 2026-2 (IUCN SSC Antelope Specialist Group 2026), Protected Planet WDPCA 2026년 12월판, "
                "Natural Earth<br>사진: Charles J. Sharp, Sharp Photography, Wikimedia Commons (CC BY-SA 3.0)"),
        "countries": {"SAUDI ARABIA": "사우디아라비아", "OMAN": "오만", "YEMEN": "예멘", "IRAQ": "이라크", "IRAN": "이란",
                      "EGYPT": "이집트", "JORDAN": "요르단", "SYRIA": "시리아", "UAE": "아랍에미리트", "SUDAN": "수단"},
        "sites": {"Israel": "이스라엘"},  # a country name; the other site names are proper names kept as in the data
    })
SRC = ("Data: IUCN Red List of Threatened Species 2026-2, <i>Oryx leucoryx</i> (IUCN SSC Antelope Specialist Group 2026). "
       "Protected areas: Protected Planet (UNEP-WCMC and IUCN), WDPCA December 2026.")
# Local equal-area projection centred on the Arabian Peninsula
PROJ = "+proj=laea +lat_0=24 +lon_0=46 +datum=WGS84 +units=m"
XLIM, YLIM = (-2_130_000, 1_950_000), (-1_225_000, 1_415_000)
COUNTRY_LABELS = {  # lon, lat of the label
    "SAUDI ARABIA": (44.0, 25.4), "OMAN": (56.9, 21.3), "YEMEN": (47.3, 15.6), "IRAQ": (43.4, 32.9),
    "IRAN": (56.5, 30.5), "EGYPT": (30.0, 26.5), "JORDAN": (36.9, 30.9), "SYRIA": (38.6, 35.0),
    "UAE": (54.1, 23.55), "SUDAN": (32.0, 18.5),
}
# Where each site label sits: offset from the site in km (east, north) and the text anchor,
# keyed by the site name in the IUCN data
SITE_LABEL = {
    "'Uruq Bani Ma'arid": (150, -120, "left"), "Arabian Oryx Protected Area": (-70, -135, "right"),
    "The Arabian Oryx Reserve": (40, -120, "left"), "Imam Saud bin Abdulaziz Royal Re": (-140, 90, "right"),
    "Al Marmoun Desert": (-210, 70, "right"), "Israel": (-170, 75, "right"),
    "Dubai Desert Conservation Reserv": (70, 250, "center"),
}

sites = pd.read_csv(ROOT / "results" / "oryx_sites_protection.csv", encoding="utf-8-sig")
sites["no"] = range(1, len(sites) + 1)  # the table is already sorted by range area, largest first
rng = gpd.read_file(next((ROOT / "data" / "iucn" / "extracted").glob("*.gpkg"))).to_crs(PROJ)
extant, extinct = rng[rng["presence"] == 1], rng[rng["presence"] == 5]
# Protected areas: same rules as the notebook (no proposed sites, no UNESCO-MAB reserves, no marine sites)
pa = pd.concat([gpd.read_file(f) for f in sorted((ROOT / "data" / "wdpca" / "extracted").glob("*/*/*polygons.shp"))],
               ignore_index=True).drop_duplicates(subset="SITE_PID")
pa = pa[(pa["STATUS"] != "Proposed") & (~pa["DESIG_ENG"].str.contains("UNESCO-MAB", na=False))
        & (pa["REALM"] != "Marine")].to_crs(PROJ)
world = gpd.read_file(ROOT / "data" / "naturalearth" / "ne_50m_admin_0_countries.geojson").cx[10:80, 0:50].to_crs(PROJ)

total = sites["range_km2"].sum()
protected = sites["protected_km2"].sum()
former = extinct.area.sum() / 1e6 + total
pct_prot, pct_former = protected / total * 100, total / former * 100


def map_png(w_px, h_px):
    dpi = 200
    fig = plt.figure(figsize=(w_px * 2 / dpi, h_px * 2 / dpi), dpi=dpi)
    fig.patch.set_facecolor(SEA)  # the sea: the axes background is hidden by axis("off")
    ax = fig.add_axes([0, 0, 1, 1])
    world.plot(ax=ax, color=LAND, edgecolor="none")
    extinct.plot(ax=ax, color=SAND, edgecolor="none")
    world.boundary.plot(ax=ax, color=BORDER, linewidth=0.8)
    pa.plot(ax=ax, color=PA_FILL, edgecolor=PA_EDGE, linewidth=0.45, alpha=0.85, zorder=3)
    extant.plot(ax=ax, color=GREEN, edgecolor=INK, linewidth=0.9, zorder=4)
    for name, (lon, lat) in COUNTRY_LABELS.items():
        if KO and name == "UAE":
            lon, lat = 53.0, 24.0  # the Korean name is longer: keep it clear of the range polygon
        p = gpd.GeoSeries.from_xy([lon], [lat], crs=4326).to_crs(PROJ).iloc[0]
        # country names stay in the background: muted grey, with a thin halo in the colour underneath
        # (sand inside the former range, land grey outside) so borders do not cut through the letters
        under = LAND if name in ("IRAN", "EGYPT", "SUDAN") else SAND
        ax.text(p.x, p.y, T["countries"].get(name, name), fontsize=10.5, fontweight="medium", color="#7f8985", ha="center", va="center",
                zorder=3.5, path_effects=[pe.withStroke(linewidth=2.4, foreground=under)])
    for _, s in sites.iterrows():
        c = extant[extant["dist_comm"] == s["site"]].geometry.iloc[0].representative_point()
        dx, dy, ha = SITE_LABEL[s["site"]]
        ax.annotate(T["sites"].get(s["label"], s["label"]), xy=(c.x, c.y), xytext=(c.x + dx * 1000, c.y + dy * 1000), ha=ha, va="center",
                    fontsize=10.2, fontweight="bold", color=INK, zorder=7,
                    bbox=dict(boxstyle="round,pad=0.38", fc="#ffffff", ec=INK, lw=0.7),
                    arrowprops=dict(arrowstyle="-", color=INK, lw=0.9, shrinkA=0, shrinkB=0))
    # scale bar, 500 km
    x0, y0 = XLIM[0] + 70_000, YLIM[0] + 70_000
    ax.plot([x0, x0 + 500_000], [y0, y0], color=INK, linewidth=1.6)
    for x in (x0, x0 + 500_000):
        ax.plot([x, x], [y0, y0 + 22_000], color=INK, linewidth=1.6)
    ax.text(x0 + 250_000, y0 + 32_000, "500 km", fontsize=11.5, color=INK, ha="center", va="bottom")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect("equal")
    ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=SEA)
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def photo_jpg(width=640):
    """The oryx photo, scaled down and embedded for the inset on the map."""
    im = Image.open(ROOT / "data" / "photo" / "Arabian_oryx_Charles_J_Sharp.jpg").convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def font_faces():
    spec = [("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
            ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
            ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2")]
    css = ""
    for family, weight, name in spec:
        b64 = base64.b64encode((FONTS / name).read_bytes()).decode()
        css += (f'@font-face{{font-family:"{family}";font-weight:{weight};'
                f'src:url(data:font/woff2;base64,{b64}) format("woff2")}}')
    return css


LOGO = ('<div class="brand"><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>'
        '<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>')
if NO_LOGO:
    LOGO = ""
BASE_CSS = font_faces() + f'''
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff}}
.legend{{display:flex;gap:8px 20px;font-size:15px;align-items:center;flex-wrap:wrap}}
.sw{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:7px;vertical-align:-2px}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px}}
.src{{font-size:15.5px;color:{MUTED};line-height:1.5}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
.no{{flex:none;width:26px;height:26px;border-radius:50%;background:{INK};color:#fff;font-weight:700;font-size:14px;display:flex;align-items:center;justify-content:center}}
.nm b{{display:block;font-size:19px;white-space:nowrap}}
.nm span{{font-size:16px;color:{MUTED}}}
'''


def shot(html, name, width, height, full=False, scale=2):
    src = OUT / f"_{name}.html"
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
        b.close()
    src.unlink()
    print(name, "ok")


# ---------- 1. hero, 16:9: the map and the Red List status change ----------
MAP_W, MAP_H = 1068, 691
scale = ""
for code, name, bg, fg in CATEGORIES:
    cls = "now" if code == "NT" else "was" if code == "VU" else ""
    tag = "<em>2026</em>" if code == "NT" else "<em>2016</em>" if code == "VU" else ""
    scale += f'<div class="cat {cls}"><span style="background:{bg};color:{fg}">{code}</span>{tag}</div>'
hero = f'''<!doctype html><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:900px;padding:30px 44px 24px;display:flex;flex-direction:column}}
h1{{font:700 39px/1.15 {FONT};letter-spacing:-0.01em}}
.top{{border-bottom:2px solid {INK};padding-bottom:14px}}
.main{{flex:1;display:flex;gap:32px;min-height:0;padding-top:12px}}
.mapbox{{flex:none;width:{MAP_W}px;position:relative}}
.mapbox img{{display:block}}
.legend{{position:absolute;right:14px;bottom:26px;background:#fff;padding:10px 14px;flex-direction:column;align-items:flex-start;gap:8px;font-size:17px;box-shadow:0 1px 5px rgba(12,42,32,.22)}}
.sw.pa{{background:{PA_FILL};border:1px solid {PA_EDGE}}}
.card{{flex:1;min-width:0;display:flex;flex-direction:column;border-top:6px solid #d81e05}}
.card img{{display:block;width:100%;height:300px;object-fit:cover;object-position:50% 40%}}
.card h2{{font:700 35px/1.1 {FONT};margin-top:18px}}
.card .sci{{font-size:21px;font-style:italic;color:{MUTED};margin-top:4px}}
.lbl{{font:700 14px/1 {FONT};letter-spacing:.09em;text-transform:uppercase;color:{MUTED};margin-top:30px}}
.scale{{display:flex;justify-content:space-between;align-items:flex-start;margin-top:16px;height:100px}}
.cat{{width:58px;display:flex;flex-direction:column;align-items:center}}
.cat span{{width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 16px/1 {FONT};opacity:.3;margin-top:8px}}
.cat em{{font:700 17px/1 {FONT};font-style:normal;margin-top:9px}}
.cat.was span{{opacity:1;box-shadow:0 0 0 2px #fff,0 0 0 4px {MUTED}}}
.cat.was em{{color:{MUTED}}}
.cat.now span{{opacity:1;width:60px;height:60px;font-size:21px;margin-top:0;box-shadow:0 0 0 3px #fff,0 0 0 6px {INK}}}
.cat.now em{{margin-top:11px}}
.move{{font-size:23px;line-height:1.35;margin-top:10px}}
.move b{{font-weight:700}}
.move .arr{{color:{GREEN};font-weight:700;padding:0 4px}}
.foot{{margin-top:10px;border-top:1px solid {GRID};padding-top:10px}}
</style>
<div class="top"><h1>{T["title"]}</h1></div>
<div class="main">
  <div class="mapbox"><img src="{map_png(MAP_W, MAP_H)}" width="{MAP_W}" height="{MAP_H}" alt="">
    <div class="legend">
      <span><i class="sw" style="background:{GREEN}"></i>{T["current"]}</span>
      <span><i class="sw" style="background:{SAND}"></i>{T["former"]}</span>
      <span><i class="sw pa"></i>{T["pa"]}</span></div></div>
  <div class="card">
    <img src="{photo_jpg(900)}" alt="">
    <h2>{T["name"]}</h2><div class="sci">Oryx leucoryx</div>
    <div class="lbl">{T["category"]}</div>
    <div class="scale">{scale}</div>
    <div class="move"><b>{T["from"]}</b><span class="arr">&rarr;</span><b>{T["to"]}</b></div>
  </div>
</div>
<div class="foot"><div class="src">{T["src"]}</div>{LOGO}</div>'''
shot(hero, "oryx-range-map-hero-ko" if KO else "oryx-range-map-hero", 1600, 900)
if KO:
    sys.exit()

# ---------- 2. the numbers: how small the range is, and how much of it is protected ----------
cells = "".join(f'<i class="{"on" if i == 90 else ""}"></i>' for i in range(100))
rows = ""
for _, s in sites.iterrows():
    pct = s["protected_pct"]
    rows += f'''<div class="row">
      <div class="nm"><b>{s["label"]}</b><span>{s["country"]}, {s["range_km2"]:,.0f} km²</span></div>
      <div class="track"><div style="width:{pct}%"></div></div>
      <span class="val">{pct:.0f}%</span></div>'''
chart = f'''<!doctype html><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1440px;padding:30px 40px 26px}}
.main{{display:flex;gap:56px;align-items:stretch}}
.left{{flex:none;width:420px;display:flex;flex-direction:column}}
.right{{flex:1;min-width:0;display:flex;flex-direction:column}}
.big{{font:700 72px/1 {FONT};letter-spacing:-0.02em;color:{GREEN}}}
.cap{{font-size:20px;line-height:1.4;margin-top:10px}}
.grid{{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;width:300px;margin-top:20px}}
.grid i{{display:block;aspect-ratio:1;background:{SAND};border-radius:2px}}
.grid i.on{{background:{GREEN}}}
.gcap{{font-size:16px;color:{MUTED};margin-top:12px;line-height:1.45;width:340px}}
.hd{{display:flex;justify-content:space-between;font-size:16px;color:{MUTED};border-bottom:1px solid {GRID};padding-bottom:8px;margin-top:20px}}
.row{{display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid {GRID}}}
.nm{{width:400px;flex:none;line-height:1.25}}
.track{{flex:1;height:18px;background:#eef2ef;border-radius:3px;overflow:hidden}}
.track div{{height:100%;background:{GREEN}}}
.val{{width:62px;flex:none;text-align:right;font-size:20px;font-weight:700}}
.foot{{margin-top:22px;border-top:1px solid {GRID};padding-top:14px}}
</style>
<div class="main">
  <div class="left">
    <div class="big">{pct_former:.1f}%</div>
    <div class="cap">of the former range is occupied today:<br><b>{total:,.0f} km²</b> of about {former / 1e6:.1f} million km²</div>
    <div class="grid">{cells}</div>
    <div class="gcap">Each square is 1% of the former range. One square is occupied today.</div>
  </div>
  <div class="right">
    <div class="big">{pct_prot:.0f}%</div>
    <div class="cap">of the current range lies inside protected areas. Six of the seven sites follow the boundary of a protected area.</div>
    <div class="hd"><span>Current range sites, largest first</span><span>Share inside protected areas</span></div>
    {rows}
  </div>
</div>
<div class="foot"><div class="src">{SRC}<br>Areas are calculated in the Mollweide equal-area projection.</div>{LOGO}</div>'''
shot(chart, "oryx-range-numbers", 1440, 640, full=True)
