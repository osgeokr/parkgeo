"""ParkGeo article figures for the ForTy 2020 story (English, logo on every figure).

Usage: python parkgeo_forty_figures.py <results dir> <fonts dir> <out dir>

Inputs in <results dir> (made by build_forty_notebooks.py):
  <Park>_ForTy_Class.tif            most likely class per 10 m pixel, park plus 5 km buffer (0 = outside)
  <Park>_Boundary_*.gpkg            park boundary from Protected Planet (first row) and buffer rings, in UTM
  <Park>_ForTy_ZoneComparison.csv   class shares inside the park, 0-1 km outside, 1-5 km outside

Maps are drawn to the same ground scale so the two parks can be compared by eye.
"""
import base64, csv, io, sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from rasterio.features import rasterize
from playwright.sync_api import sync_playwright

RES, FONTS, OUT = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
# Class colours follow the legend of the ForTy paper (Neumann et al., 2026, Fig. 1)
CLASSES = [
    (1, "Primary forest", "#36823c"),
    (2, "Naturally regenerating forest", "#88ca7d"),
    (3, "Planted forest", "#4c9ec1"),
    (4, "Plantation forest", "#e160b6"),
    (5, "Tree crops and agroforestry", "#daaf2d"),
    (6, "Other land", "#e6e9e8"),
]
COLOR = {c: col for c, _, col in CLASSES}
NAME = {c: n for c, n, _ in CLASSES}
PARKS = [
    dict(key="Jirisan", gpkg="Jirisan_Boundary_WDPA767.gpkg", name="Jirisan National Park",
         place="Republic of Korea"),
    dict(key="ValleNuevo", gpkg="ValleNuevo_Boundary_WDPA478142.gpkg", name="Valle Nuevo National Park",
         place="Dominican Republic"),
]
SRC = ("Data: Forest Typology (ForTy) 2020 v1, Neumann et al. 2026, CC BY 4.0. "
       "Park boundaries: Protected Planet (UNEP-WCMC and IUCN), October 2026.")
ZONES = ["Inside the park", "0 to 1 km outside", "1 to 5 km outside"]


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def read_zone_table(key):
    """Rows are the three zones in file order; columns 1..6 are class shares in percent."""
    rows = list(csv.reader(open(RES / f"{key}_ForTy_ZoneComparison.csv", encoding="utf-8-sig")))[1:]
    return [dict(shares=[float(v) for v in r[1:7]], area=float(r[7])) for r in rows]


def map_png(park, px_per_km):
    """Class map as a PNG data URI: full colour inside the park, faded in the buffer."""
    with rasterio.open(RES / f"{park['key']}_ForTy_Class.tif") as src:
        cls = src.read(1)
        tr, shape = src.transform, src.shape
        b = src.bounds
    zones_gdf = gpd.read_file(RES / park["gpkg"])
    geom = zones_gdf.iloc[[0]]  # first row is the park itself; the other rows are the buffer rings
    inside = rasterize([(g, 1) for g in geom.geometry], out_shape=shape, transform=tr, fill=0).astype(bool)
    rgba = np.zeros(shape + (4,), dtype=np.uint8)
    for c, col in COLOR.items():
        rgb = np.array(hex_rgb(col), dtype=float)
        faded = (rgb * 0.38 + 255 * 0.62).astype(np.uint8)
        rgba[(cls == c) & inside] = (*rgb.astype(np.uint8), 255)
        rgba[(cls == c) & ~inside] = (*faded, 255)
    w_km, h_km = (b.right - b.left) / 1000, (b.top - b.bottom) / 1000
    w_px, h_px = w_km * px_per_km, h_km * px_per_km
    dpi = 200
    fig = plt.figure(figsize=(w_px * 2 / dpi, h_px * 2 / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(rgba, extent=(b.left, b.right, b.bottom, b.top), interpolation="lanczos")
    geom.boundary.plot(ax=ax, color=INK, linewidth=1.5)
    ax.set_xlim(b.left, b.right)
    ax.set_ylim(b.bottom, b.top)
    ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True)
    plt.close(fig)
    uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return uri, round(w_px), round(h_px)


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
.legend{{display:flex;gap:8px 20px;font-size:15px;align-items:center;flex-wrap:wrap}}
.sw{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:7px;vertical-align:-2px}}
.sw.o{{border:1px solid #b9c2be}}
.ln{{display:inline-block;width:22px;height:0;border-top:2.5px solid {INK};margin-right:7px;vertical-align:4px}}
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


def legend(codes, boundary=False):
    items = "".join(f'<span><i class="sw{" o" if c == 6 else ""}" style="background:{COLOR[c]}"></i>{NAME[c]}</span>'
                    for c in codes)
    if boundary:
        items += '<span><i class="ln"></i>Park boundary (paler colours: the 5 km zone outside)</span>'
    return f'<div class="legend">{items}</div>'


def shot(html, name, width, height, full, scale=2):
    src = OUT / f"_{name}.html"
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
        b.close()
    src.unlink()
    # the figures use few colours, so a 256-colour palette cuts the file size without visible change
    from PIL import Image
    im = Image.open(OUT / f"{name}.png").convert("RGB")
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(OUT / f"{name}.png", optimize=True)
    print(name, "ok")


zones = {p["key"]: read_zone_table(p["key"]) for p in PARKS}

# ---------- 1. hero, 16:9: the two parks at the same ground scale ----------
PX_KM = 10.2
panels = ""
for p in PARKS:
    uri, w, h = map_png(p, PX_KM)
    z = zones[p["key"]]
    panels += f'''<div class="panel">
      <div class="ph"><b>{p["name"]}</b><span>{p["place"]}, {z[0]["area"]:,.0f} km²</span></div>
      <div class="mapbox"><img src="{uri}" width="{w}" height="{h}" alt=""></div>
      <div class="stat"><span class="big" style="color:{COLOR[1]}">{z[0]["shares"][0]:.1f}%</span>
        <span>primary forest inside the park,<br><b>{z[1]["shares"][0]:.1f}%</b> in the first kilometre outside</span></div>
    </div>'''
bar_px = round(10 * PX_KM)
hero = f'''<!doctype html><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:900px;padding:30px 44px 26px;display:flex;flex-direction:column}}
h1{{font:700 34px/1.15 {FONT};letter-spacing:-0.01em}}
.sub{{font-size:17px;color:{MUTED};margin-top:5px}}
.top{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;border-bottom:2px solid {INK};padding-bottom:14px}}
.maps{{flex:1;display:flex;gap:36px;padding-top:12px;min-height:0}}
.panel{{flex:1;display:flex;flex-direction:column;min-width:0}}
.ph{{display:flex;align-items:baseline;gap:12px;font-size:15.5px;color:{MUTED}}}
.ph b{{font-size:21px;color:{INK}}}
.mapbox{{flex:1;display:flex;align-items:center;justify-content:center;min-height:0}}
.stat{{display:flex;align-items:center;gap:14px;font-size:16.5px;line-height:1.35;border-top:1px solid {GRID};padding-top:10px}}
.stat .big{{font:700 40px/1 {FONT};letter-spacing:-0.02em}}
.scale{{display:flex;align-items:center;gap:8px;font-size:13.5px;color:{MUTED}}}
.scale i{{display:block;width:{bar_px}px;height:6px;border:1.5px solid {INK};border-top:0}}
.lg{{margin-top:10px}}
.foot{{margin-top:10px;border-top:1px solid {GRID};padding-top:10px}}
</style>
<div class="top"><div><h1>Two national parks, seen through Google's forest type map</h1>
<div class="sub">Most likely forest type per 10 m pixel in 2020. Both maps are drawn to the same scale.</div></div>
<div class="scale"><i></i>10 km</div></div>
<div class="maps">{panels}</div>
<div class="lg">{legend([1, 2, 3, 4, 5, 6], boundary=True)}</div>
<div class="foot"><div class="src">{SRC}</div>{LOGO}</div>'''
shot(hero, "forty-parks-hero", 1600, 900, False)

# ---------- 2. composition inside and outside the boundary ----------
def stacked(z):
    segs = ""
    for i, v in enumerate(z["shares"]):
        if v <= 0:
            continue
        c = i + 1
        dark = c in (1, 3, 4)
        label = f"{v:.0f}" if v >= 4 else ""
        segs += (f'<div class="seg" style="width:{v}%;background:{COLOR[c]};color:{"#fff" if dark else INK}">'
                 f'{label}</div>')
    return f'<div class="stack">{segs}</div>'


blocks = ""
for p in PARKS:
    rows = ""
    for name, z in zip(ZONES, zones[p["key"]]):
        rows += (f'<div class="row"><div class="zl"><b>{name}</b><span>{z["area"]:,.0f} km²</span></div>'
                 f'{stacked(z)}<div class="pv"><b>{z["shares"][0]:.1f}%</b></div></div>')
    blocks += (f'<div class="blk"><div class="bh"><b>{p["name"]}</b><span>{p["place"]}</span>'
               f'<em>Primary forest</em></div>{rows}</div>')
comp = f'''<!doctype html><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1440px;padding:30px 40px 26px}}
.blk{{margin-top:22px}}
.bh{{display:flex;align-items:baseline;gap:12px;font-size:15.5px;color:{MUTED};border-bottom:2px solid {INK};padding-bottom:8px;margin-bottom:10px}}
.bh b{{font-size:21px;color:{INK}}}
.bh em{{margin-left:auto;font-style:normal;font-size:14px;width:92px;text-align:right}}
.row{{display:flex;align-items:center;gap:16px;padding:6px 0}}
.zl{{width:210px;flex:none;line-height:1.25}}
.zl b{{display:block;font-size:17px}}
.zl span{{font-size:14px;color:{MUTED}}}
.stack{{flex:1;display:flex;height:46px;gap:2px}}
.seg{{display:flex;align-items:center;justify-content:center;font-size:16px;font-weight:600;min-width:0;overflow:hidden}}
.seg:first-child{{border-radius:4px 0 0 4px}} .seg:last-child{{border-radius:0 4px 4px 0}}
.pv{{width:92px;flex:none;text-align:right;font-size:19px;color:{COLOR[1]}}}
.axis{{display:flex;margin:4px 108px 0 226px;justify-content:space-between;font-size:13.5px;color:{MUTED}}}
.foot{{margin-top:20px;border-top:1px solid {GRID};padding-top:14px}}
</style>
{legend([1, 2, 3, 4, 5, 6])}
{blocks}
<div class="axis"><span>0</span><span>25</span><span>50</span><span>75</span><span>100%</span></div>
<div class="foot"><div class="src">Share of area by most likely forest type, in percent. Segments under 4% are not labelled.<br>{SRC}</div>{LOGO}</div>'''
shot(comp, "forty-parks-zones", 1440, 600, True)
