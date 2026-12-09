"""Instagram news card (1080 x 1350) for the Arabian oryx article.

Usage: python parkgeo_oryx_card.py <project dir>

Reads the same inputs as parkgeo_oryx_figures.py (including the photo in data/photo/) and writes figures/arabian-oryx-range-protected-areas.jpg.
The IUCN range polygons are only drawn, never written out.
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
FONTS, OUT = ROOT / "fonts", ROOT / "figures"
INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
GREEN, SAND, LAND, SEA, BORDER = "#0f6b43", "#f3d9a0", "#ecebe6", "#cfdfe8", "#a0a9a5"
PA_FILL, PA_EDGE = "#8fd0ae", "#2a7d59"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
PROJ = "+proj=laea +lat_0=24 +lon_0=46 +datum=WGS84 +units=m"
MAP_W, MAP_H = 968, 650
YLIM = (-1_225_000, 1_415_000)
half = (YLIM[1] - YLIM[0]) * MAP_W / MAP_H / 2
XLIM = (-70_000 - half, -70_000 + half)
COUNTRY_LABELS = {"SAUDI ARABIA": (44.0, 25.4), "OMAN": (56.9, 21.3), "YEMEN": (47.3, 15.6), "IRAQ": (43.4, 32.9),
                  "IRAN": (59.6, 27.2), "EGYPT": (30.0, 26.5), "SUDAN": (32.0, 18.5), "SYRIA": (38.6, 35.0)}

sites = pd.read_csv(ROOT / "results" / "oryx_sites_protection.csv", encoding="utf-8-sig")
rng = gpd.read_file(next((ROOT / "data" / "iucn" / "extracted").glob("*.gpkg"))).to_crs(PROJ)
extant, extinct = rng[rng["presence"] == 1], rng[rng["presence"] == 5]
pa = pd.concat([gpd.read_file(f) for f in sorted((ROOT / "data" / "wdpca" / "extracted").glob("*/*/*polygons.shp"))],
               ignore_index=True).drop_duplicates(subset="SITE_PID")
pa = pa[(pa["STATUS"] != "Proposed") & (~pa["DESIG_ENG"].str.contains("UNESCO-MAB", na=False))
        & (pa["REALM"] != "Marine")].to_crs(PROJ)
world = gpd.read_file(ROOT / "data" / "naturalearth" / "ne_50m_admin_0_countries.geojson").cx[5:85, 0:50].to_crs(PROJ)

total = sites["range_km2"].sum()
former = extinct.area.sum() / 1e6 + total
pct_former = total / former * 100
pct_prot = sites["protected_km2"].sum() / total * 100
n_full = int((sites["protected_pct"] > 99.95).sum())


def map_png():
    dpi = 200
    fig = plt.figure(figsize=(MAP_W * 2 / dpi, MAP_H * 2 / dpi), dpi=dpi)
    fig.patch.set_facecolor(SEA)
    ax = fig.add_axes([0, 0, 1, 1])
    world.plot(ax=ax, color=LAND, edgecolor="none")
    extinct.plot(ax=ax, color=SAND, edgecolor="none")
    world.boundary.plot(ax=ax, color=BORDER, linewidth=0.8)
    pa.plot(ax=ax, color=PA_FILL, edgecolor=PA_EDGE, linewidth=0.4, alpha=0.85, zorder=3)
    extant.plot(ax=ax, color=GREEN, edgecolor=INK, linewidth=1.0, zorder=4)
    # a ring around each current site, so the small ones can be found at this size
    for _, s in extant.iterrows():
        c = s.geometry.representative_point()
        ax.scatter([c.x], [c.y], s=900, facecolors="none", edgecolors=INK, linewidths=1.6, zorder=5)
    # a line from the photo (top right corner of the map, see .photo in the CSS) to the place it was taken
    shot = extant[extant["dist_comm"].str.startswith("Dubai Desert")].geometry.iloc[0].representative_point()
    px, py = 800, 229   # a point on the bottom edge of the photo box, in map pixels
    tx = XLIM[0] + px / MAP_W * (XLIM[1] - XLIM[0])
    ty = YLIM[1] - py / MAP_H * (YLIM[1] - YLIM[0])
    ax.plot([shot.x, tx], [shot.y, ty], color=INK, linewidth=1.6, zorder=6, solid_capstyle="round")
    ax.scatter([shot.x], [shot.y], s=28, color=INK, zorder=7)
    for name, (lon, lat) in COUNTRY_LABELS.items():
        p = gpd.GeoSeries.from_xy([lon], [lat], crs=4326).to_crs(PROJ).iloc[0]
        under = LAND if name in ("IRAN", "EGYPT", "SUDAN") else SAND
        ax.text(p.x, p.y, name, fontsize=11, fontweight="medium", color="#7f8985", ha="center", va="center",
                zorder=3.5, path_effects=[pe.withStroke(linewidth=2.4, foreground=under)])
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect("equal")
    ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=SEA)
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def photo_jpg(width=520):
    im = Image.open(ROOT / "data" / "photo" / "Arabian_oryx_Charles_J_Sharp.jpg").convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=90)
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


html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1350px;font-family:{FONT};color:{INK};background:#fff;display:flex;flex-direction:column}}
.bar{{background:{INK};border-bottom:6px solid #3ddc84;height:112px;padding:0 56px;display:flex;justify-content:space-between;align-items:center}}
.logo{{display:inline-flex;align-items:flex-end;gap:5px;color:#fff}}
.logo-word{{font:700 46px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:11px;height:34px;background:#3ddc84;margin-bottom:1px}}
.logo-sub{{font:500 13.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;color:#fff;margin-top:7px}}
.logo-sub .gt{{color:#3ddc84}}
.logo-sub b{{font-weight:700;background:#3ddc84;color:{INK};padding:1px 6px}}
.site{{font:700 22px/1 "JetBrains Mono",monospace;color:#fff;letter-spacing:0.04em}}
.body{{flex:1;padding:30px 56px 0;display:flex;flex-direction:column}}
.meta{{font:700 19px/1 "JetBrains Mono",monospace;letter-spacing:0.12em;color:{GREEN};display:flex;align-items:center;gap:18px}}
.meta i{{width:13px;height:13px;background:#3ddc84;display:inline-block}}
.meta span{{color:{MUTED};font-weight:500}}
h1{{font:700 59px/1.07 "Space Grotesk",sans-serif;letter-spacing:-0.02em;margin-top:22px}}
.map{{margin-top:24px;position:relative}}
.map img{{display:block}}
.legend{{position:absolute;left:12px;bottom:12px;background:#fff;padding:10px 14px;display:flex;flex-direction:column;gap:6px;font-size:17px;box-shadow:0 1px 5px rgba(12,42,32,.22)}}
.photo{{position:absolute;top:12px;right:12px;background:#fff;padding:5px;box-shadow:0 1px 6px rgba(12,42,32,.28)}}
.photo img{{width:240px;height:207px}}
.sw{{display:inline-block;width:17px;height:17px;border-radius:3px;margin-right:8px;vertical-align:-2px}}
.sw.pa{{background:{PA_FILL};border:1px solid {PA_EDGE}}}
.sw.ring{{background:none;border:2.5px solid {INK};border-radius:50%}}
.stats{{display:flex;gap:28px;margin-top:22px}}
.stat{{flex:1;border-top:4px solid {INK};padding-top:10px;font-size:20px;line-height:1.3}}
.stat .big{{display:block;font:700 78px/0.95 "Space Grotesk",sans-serif;letter-spacing:-0.03em;color:{GREEN};margin-bottom:6px}}
.cats{{display:flex;align-items:center;gap:12px;height:74px;margin-bottom:7px}}
.cat{{width:58px;height:58px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 21px/1 {FONT};background:#F9E814}}
.cat.now{{width:70px;height:70px;font-size:25px;background:#CCE226;box-shadow:0 0 0 3px #fff,0 0 0 6px {INK};margin-left:6px}}
.arr{{font:700 30px/1 {FONT};color:{GREEN}}}
.say{{font-size:27px;line-height:1.38;margin-top:20px}}
.say b{{background:#e3f3ea;padding:1px 6px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:12px 0 16px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 19px/1 "JetBrains Mono",monospace;letter-spacing:0.08em;white-space:nowrap}}
.cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style>
<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>
<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<div class="body">
<div class="meta"><i></i>DATA &amp; REMOTE SENSING<span>DECEMBER 9, 2026</span></div>
<h1>The Arabian oryx is back in the wild, on 1% of its former range</h1>
<div class="map"><img src="{map_png()}" width="{MAP_W}" height="{MAP_H}" alt="">
  <div class="photo"><img src="{photo_jpg()}" alt=""></div>
  <div class="legend"><span><i class="sw" style="background:{GREEN}"></i>Current range</span>
  <span><i class="sw" style="background:{SAND}"></i>Former range</span>
  <span><i class="sw pa"></i>Protected areas</span></div></div>
<div class="stats">
  <div class="stat"><span class="big">{pct_former:.0f}%</span>of the former range is<br>occupied today</div>
  <div class="stat"><span class="big">{pct_prot:.0f}%</span>of the current range is<br>inside protected areas</div>
  <div class="stat"><div class="cats"><span class="cat">VU</span><span class="arr">&rarr;</span><span class="cat now">NT</span></div>Vulnerable to Near Threatened<br>on the IUCN Red List</div>
</div>
<div class="say">Every wild herd lives in one of seven sites. <b>{"Six" if n_full == 6 else n_full} of them lie entirely inside protected areas.</b></div>
<div class="foot"><div class="cta">READ THE ANALYSIS AT PARKGEO.ORG</div>
<div class="cred">Data: IUCN Red List 2026-2; Protected Planet, WDPCA December 2026<br>Photo: Charles J. Sharp, Wikimedia Commons (CC BY-SA 3.0)</div></div>
</div>'''

src = OUT / "_card.html"
src.write_text(html, encoding="utf-8")
png = OUT / "_card.png"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(png), full_page=False)
    b.close()
Image.open(png).convert("RGB").save(OUT / "arabian-oryx-range-protected-areas.jpg", quality=92)
src.unlink()
png.unlink()
print("card ok")
