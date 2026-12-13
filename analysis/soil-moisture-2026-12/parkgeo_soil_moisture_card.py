"""Instagram news card (1080 x 1350) for the Copernicus soil moisture article.

Usage: python parkgeo_soil_moisture_card.py <data dir> <boundary shp> <fonts dir> <out dir>

Reads the same inputs as parkgeo_soil_moisture_figures.py and writes
<out dir>/copernicus-soil-moisture-global-serengeti.jpg.
"""
import base64, io, sys
from glob import glob
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from playwright.sync_api import sync_playwright

DATA, SHP, FONTS, OUT = (Path(a) for a in sys.argv[1:5])
INK, MUTED, GRID, GREEN = "#0c2a20", "#5b6b64", "#dfe6e2", "#0f6b43"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
RAMP = ["#8a4b12", "#d99a2b", "#f2e6a0", "#7fbbe3", "#1c4f9c"]
CMAP = LinearSegmentedColormap.from_list("drywet", RAMP)
NODATA = "#c9d0cc"
W, E, S, N = 33.80, 35.34, -3.3736, -1.3677
MAP_W = 230
MAP_H = round(MAP_W * ((N - S) * 110.57) / ((E - W) * 111.32 * np.cos(np.deg2rad((S + N) / 2))))
DATES = [("2026-03-05", "2026-03-02", "5 March 2026"), ("2026-08-15", "2026-08-12", "15 August 2026")]
park = gpd.read_file(SHP).to_crs(4326)


def read(pattern, date):
    with rasterio.open(glob(str(DATA / pattern.format(d=date)))[0]) as src:
        win = from_bounds(W, S, E, N, src.transform).round_offsets().round_lengths()
        dn, mask = src.read(1, window=win), src.read(2, window=win)
        tr = src.window_transform(win)
    return dn * 0.5, (mask > 0) & (dn <= 200), tr


def load(kind, main, fill):
    if kind == "SSM":   # later pass first, gaps filled from the pass three days earlier
        pct, valid, tr = read("SSM_{d}/*_SSM_(Raw).tiff", main)
        pct2, valid2, _ = read("SSM_{d}/*_SSM_(Raw).tiff", fill)
        pct, valid = np.where(~valid & valid2, pct2, pct), valid | valid2
    else:
        pct, valid, tr = read("SWI_{d}/*_SWI100_(Raw).tiff", main)
    return pct, valid, ~geometry_mask(park.geometry, pct.shape, tr)


def map_png(pct, valid, inside):
    rgba = CMAP(np.clip(pct / 100, 0, 1))
    rgba[~valid] = matplotlib.colors.to_rgba(NODATA)
    fade = np.where(inside, 1.0, 0.42)[..., None]
    rgba[..., :3] = rgba[..., :3] * fade + (1 - fade)
    fig = plt.figure(figsize=(MAP_W * 2 / 200, MAP_H * 2 / 200), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(rgba, extent=(W, E, S, N), interpolation="nearest", aspect="auto")
    park.boundary.plot(ax=ax, color=INK, linewidth=1.2)
    ax.set_xlim(W, E); ax.set_ylim(S, N); ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def font_faces():
    spec = [("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
            ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
            ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2")]
    return "".join(f'@font-face{{font-family:"{f}";font-weight:{w};src:url(data:font/woff2;base64,'
                   f'{base64.b64encode((FONTS / n).read_bytes()).decode()}) format("woff2")}}' for f, w, n in spec)


means, groups = {}, ""
for kind, name, extra in [("SSM", "Surface Soil Moisture", ""), ("SWI", "Soil Water Index", "<em>T = 100 days</em>")]:
    cells = ""
    for main, fill, label in DATES:
        pct, valid, inside = load(kind, main, fill)
        means[kind, main] = float(pct[valid & inside].mean())
        cells += f'<div><img src="{map_png(pct, valid, inside)}" width="{MAP_W}" height="{MAP_H}" alt=""><span>{label}</span></div>'
    groups += f'<div class="grp"><div class="gh"><b>{kind}</b><span>{name}</span>{extra}</div><div class="pair">{cells}</div></div>'
drop_ssm = means["SSM", "2026-03-05"] - means["SSM", "2026-08-15"]
drop_swi = means["SWI", "2026-03-05"] - means["SWI", "2026-08-15"]
print("drops", round(drop_ssm, 1), round(drop_swi, 1))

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
h1{{font:700 63px/1.07 "Space Grotesk",sans-serif;letter-spacing:-0.02em;margin-top:22px}}
.maps{{margin-top:36px;display:flex;justify-content:space-between}}
.gh{{display:flex;align-items:baseline;gap:10px;font-size:18px;color:{MUTED};border-bottom:2px solid {INK};padding-bottom:7px;margin-bottom:10px}}
.gh b{{font:700 38px/1 "Space Grotesk",sans-serif;color:{INK}}}
.gh em{{margin-left:auto;font-style:normal;font-weight:700;font-size:18px;color:{INK}}}
.pair{{display:flex;gap:8px}}
.pair img{{display:block}}
.pair span{{display:block;font-size:20px;font-weight:700;margin-top:7px}}
.key{{display:flex;align-items:center;gap:12px;font-size:19px;color:{MUTED};margin-top:18px}}
.key i{{display:block;width:260px;height:14px;border-radius:2px;background:linear-gradient(90deg,{",".join(RAMP)})}}
.stats{{display:flex;gap:28px;margin-top:38px}}
.stat{{flex:1;border-top:4px solid {INK};padding-top:14px;font-size:23px;line-height:1.3}}
.stat .big{{display:block;font:700 92px/0.95 "Space Grotesk",sans-serif;letter-spacing:-0.03em;color:{GREEN};margin-bottom:6px}}
.stat .big small{{font-size:34px;letter-spacing:0;margin-left:6px}}
.say{{font-size:31px;line-height:1.38;margin-top:38px}}
.say b{{background:#e3f3ea;padding:1px 6px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:12px 0 16px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 19px/1 "JetBrains Mono",monospace;letter-spacing:0.08em;white-space:nowrap}}
.cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style>
<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>
<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<div class="body">
<div class="meta"><i></i>DATA &amp; REMOTE SENSING<span>DECEMBER 12, 2026</span></div>
<h1>Copernicus soil moisture maps now cover the world at 1 km</h1>
<div class="maps">{groups}</div>
<div class="key">Serengeti National Park, relative soil moisture<span>0% dry</span><i></i><span>100% saturated</span></div>
<div class="stats">
  <div class="stat"><span class="big">1 km</span>daily maps, worldwide,<br>with a record from 2015</div>
  <div class="stat"><span class="big">{drop_ssm:.0f}<small>points</small></span>drop at the surface, wet<br>date to dry date</div>
  <div class="stat"><span class="big">{drop_swi:.0f}<small>points</small></span>drop in the slowest layer<br>of the Soil Water Index</div>
</div>
<div class="say">Two products that used to stop at Europe's edge went global on 7&nbsp;December. <b>ParkGeo tried them on the Serengeti.</b></div>
<div class="foot"><div class="cta">READ THE ANALYSIS AT PARKGEO.ORG</div>
<div class="cred">Data: Copernicus Land Monitoring Service, SSM 1 km v2 and SWI 1 km v3<br>Boundary: Protected Planet, WDPCA December 2026</div></div>
</div>'''

OUT.mkdir(parents=True, exist_ok=True)
src, png = OUT / "_card.html", OUT / "_card.png"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(png), full_page=False)
    b.close()
Image.open(png).convert("RGB").save(OUT / "copernicus-soil-moisture-global-serengeti.jpg", quality=92)
src.unlink(); png.unlink()
print("card ok")
