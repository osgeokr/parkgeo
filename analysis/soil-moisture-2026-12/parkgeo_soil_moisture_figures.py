"""ParkGeo article figure for the Copernicus soil moisture story (English, logo on the figure).

Usage: python parkgeo_soil_moisture_figures.py <data dir> <boundary shp> <fonts dir> <out dir>

Inputs in <data dir>, downloaded from Copernicus Browser (Download > Analytical, TIFF 32-bit float,
WGS 84, raw layers with the dataMask band):
  SSM_<date>/*_SSM_(Raw).tiff        Surface Soil Moisture 1 km v2 (two passes per map, three days apart)
  SWI_<date>/*_SWI100_(Raw).tiff     Soil Water Index 1 km v3, T = 100

Band 1 holds digital numbers from 0 to 200 (percent = DN x 0.5; 255 = no data), band 2 the data mask.
The scaling was checked against the values Copernicus Browser shows for a point in both products.

One Sentinel-1 pass does not cover the whole park, so each surface map uses the later pass first
and fills the pixels it did not observe from the pass three days earlier.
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
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from playwright.sync_api import sync_playwright

DATA, SHP, FONTS, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
# dry (brown) to wet (blue), the same direction as the Copernicus Browser legend
RAMP = ["#8a4b12", "#d99a2b", "#f2e6a0", "#7fbbe3", "#1c4f9c"]
CMAP = LinearSegmentedColormap.from_list("drywet", RAMP)
NODATA = "#c9d0cc"
COLS = [
    dict(main="2026-03-05", fill="2026-03-02", label="5 March 2026", both="2 and 5 March 2026", season="wet season"),
    dict(main="2026-08-15", fill="2026-08-12", label="15 August 2026", both="12 and 15 August 2026", season="dry season"),
]
LAYERS = [
    dict(key="SSM", pattern="SSM_{d}/*_SSM_(Raw).tiff", abbr="SSM", name="Surface Soil Moisture", fill=True, extra=""),
    dict(key="SWI100", pattern="SWI_{d}/*_SWI100_(Raw).tiff", abbr="SWI", name="Soil Water Index", fill=False,
         extra='<em><i>T =</i> 100 <i>days</i></em>'),
]
# map frame: the park with a margin, inside the downloaded extent
W, E, S, N = 33.80, 35.34, -3.3736, -1.3677
MAP_W = 362  # CSS px per map
SRC = ("Data: Copernicus Land Monitoring Service, Surface Soil Moisture 1 km v2 and Soil Water Index 1 km v3. "
       "Boundary: Protected Planet, WDPCA December 2026.")

park = gpd.read_file(SHP).to_crs(4326)
KM_PER_DEG = 111.32 * np.cos(np.deg2rad((S + N) / 2))
MAP_H = round(MAP_W * ((N - S) * 110.57) / ((E - W) * KM_PER_DEG))


def read(layer, date):
    path = glob(str(DATA / layer["pattern"].format(d=date)))[0]
    with rasterio.open(path) as src:
        win = from_bounds(W, S, E, N, src.transform).round_offsets().round_lengths()
        dn, mask = src.read(1, window=win), src.read(2, window=win)
        tr = src.window_transform(win)
    return dn * 0.5, (mask > 0) & (dn <= 200), tr


def load(layer, col):
    """Percent values in the map frame, a validity mask, the in-park mask and the filled pixels."""
    pct, valid, tr = read(layer, col["main"])
    filled = np.zeros_like(valid)
    if layer["fill"]:
        pct2, valid2, _ = read(layer, col["fill"])
        filled = ~valid & valid2
        both = valid & valid2
        print(layer["key"], col["main"], "vs", col["fill"], "overlap mean difference",
              round(float((pct[both] - pct2[both]).mean()), 1), "points over", int(both.sum()), "pixels")
        pct = np.where(filled, pct2, pct)
        valid = valid | valid2
    inside = ~geometry_mask(park.geometry, pct.shape, tr)
    return pct, valid, inside, filled


def map_png(pct, valid, inside):
    rgba = CMAP(np.clip(pct / 100, 0, 1))
    rgba[~valid] = matplotlib.colors.to_rgba(NODATA)
    # outside the park: fade towards white so the park stands out
    fade = np.where(inside, 1.0, 0.42)[..., None]
    rgba[..., :3] = rgba[..., :3] * fade + (1 - fade)
    dpi = 200
    fig = plt.figure(figsize=(MAP_W * 2 / dpi, MAP_H * 2 / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(rgba, extent=(W, E, S, N), interpolation="nearest", aspect="auto")
    park.boundary.plot(ax=ax, color=INK, linewidth=1.4)
    ax.set_xlim(W, E)
    ax.set_ylim(S, N)
    ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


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
BASE_CSS = font_faces() + f'''
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px}}
.src{{font-size:13.5px;color:{MUTED};line-height:1.5}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
'''


def shot(html, name, width, height):
    src = OUT / f"_{name}.html"
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=False)
        b.close()
    src.unlink()
    print(name, "ok")


rows = []
groups = ""
for layer in LAYERS:
    cells = ""
    means = []
    for col in COLS:
        pct, valid, inside, filled = load(layer, col)
        sel = valid & inside
        mean = float(pct[sel].mean())
        cover = 100 * sel.sum() / inside.sum()
        from_fill = 100 * (filled & inside).sum() / inside.sum()
        means.append(mean)
        rows.append((layer["key"], col["main"], col["fill"] if layer["fill"] else "", round(mean, 1),
                     round(cover, 1), round(from_fill, 1)))
        cells += f'''<div class="cell">
          <div class="dh"><b>{col["label"]}</b><span>{col["season"].capitalize()}</span></div>
          <img src="{map_png(pct, valid, inside)}" width="{MAP_W}" height="{MAP_H}" alt="">
        </div>'''
    groups += f'''<div class="grp">
      <div class="gh"><b>{layer["abbr"]}</b><span>{layer["name"]}</span>{layer["extra"]}</div>
      <div class="pair">{cells}</div>
    </div>'''

bar_px = round(50 / ((E - W) * KM_PER_DEG) * MAP_W)
grad = ",".join(RAMP)
html = f'''<!doctype html><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:900px;padding:34px 44px 30px;display:flex;flex-direction:column;justify-content:space-evenly}}
.maps{{display:flex;justify-content:space-between}}
.gh{{display:flex;align-items:baseline;gap:14px;font-size:21px;color:{MUTED};border-bottom:2px solid {INK};
     padding-bottom:9px;margin-bottom:14px}}
.gh b{{font:700 44px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
.gh em{{margin-left:auto;font-style:normal;font-weight:700;font-size:27px;color:{INK};white-space:nowrap}}
.gh em i{{font-style:normal;font-weight:500;font-size:19px;color:{MUTED}}}
.pair{{display:flex;gap:20px}}
.cell{{width:{MAP_W}px}}
.dh{{display:flex;align-items:baseline;gap:10px;font-size:19px;color:{MUTED};margin-bottom:8px}}
.dh b{{font-size:25px;color:{INK}}}
.cell img{{display:block}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:28px}}
.bar{{font-size:22px}}
.bar i{{display:block;width:500px;height:18px;border-radius:2px;background:linear-gradient(90deg,{grad});margin:7px 0 5px}}
.bar div{{display:flex;justify-content:space-between;width:500px;color:{MUTED};font-size:19px}}
.key{{font-size:17px;color:{MUTED};line-height:1.9;white-space:nowrap}}
.ln{{display:inline-block;width:26px;height:0;border-top:3px solid {INK};margin-right:9px;vertical-align:5px}}
.sc{{display:inline-block;width:{bar_px}px;height:7px;border:2px solid {INK};border-top:0;margin-right:9px;vertical-align:1px}}
.src{{font-size:16px;color:{MUTED};line-height:1.45;max-width:400px}}
.logo-word{{font-size:48px}}
.logo-cursor{{width:11px;height:35px}}
.logo-sub{{font-size:14.5px}}
</style>
<div class="maps">{groups}</div>
<div class="bot"><div class="bar">Relative soil moisture<i></i>
<div><span>0% dry</span><span>50%</span><span>100% saturated</span></div></div>
<div class="key"><div><i class="ln"></i>Serengeti National Park</div><div><i class="sc"></i>50 km</div></div>
<div class="src">{SRC}</div>{LOGO}</div>'''
shot(html, "serengeti-soil-moisture-hero", 1600, 900)

with open(OUT / "serengeti_park_means.csv", "w", encoding="utf-8") as f:
    f.write("layer,date,fill_date,park_mean_percent,park_coverage_percent,park_share_from_fill_date_percent\n")
    for r in rows:
        f.write(",".join(str(v) for v in r) + "\n")
