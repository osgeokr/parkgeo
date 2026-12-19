"""ParkGeo article figure for the Google GEM-15 v1.1 story (English, logo on the figure).

Usage: python parkgeo_gem15_hero.py <inputs dir> <fonts dir> <out dir>

Inputs in <inputs dir>, all exported from QGIS 3.44 for the same extent
(EPSG:32652, x 315,100 to 318,700 m, y 4,166,700 to 4,169,100 m; 3.6 km x 2.4 km, 1200 x 800 px, 3 m per px):
  work_eunpyeong_img.png   Esri World Imagery with the Bukhansan National Park boundary (WDPCA)
  work_eunpyeong_dsm.png   GEM-15 v1.1 DSM, styled with GEM15_Cyclic_100m_ColorMap.txt, over the imagery
  work_eunpyeong_dtm.png   GEM-15 v1.1 DTM, same style

GEM15_Cyclic_100m_ColorMap.txt, next to this script, is the QGIS colour map used for both models:
ten colours repeating every 100 m from 0 to 900 m. The colour map copies the cyclic palette of the GEM-15 Earth Engine app, so every 100 m of height
runs once through the same sequence of colours.
"""
import base64, sys
from pathlib import Path

from playwright.sync_api import sync_playwright

INP, FONTS, OUT = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED = "#0c2a20", "#5b6b64"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
SRC = ("Data: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0). Imagery: Esri, Maxar, "
       "Earthstar Geographics, and the GIS User Community. Boundary: Protected Planet, WDPCA December 2026.")
PANEL_W, PANEL_H = 490, 327          # CSS px; source panels are 1200 x 800 px for 3,600 m
KM_PX = round(1000 / 3600 * PANEL_W)


def b64(path):
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def font_faces():
    spec = [("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
            ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
            ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2")]
    css = ""
    for family, weight, name in spec:
        data = base64.b64encode((FONTS / name).read_bytes()).decode()
        css += (f'@font-face{{font-family:"{family}";font-weight:{weight};'
                f'src:url(data:font/woff2;base64,{data}) format("woff2")}}')
    return css


def cycle_gradient():
    """One 100 m cycle of the QGIS colour map as a CSS gradient."""
    stops = []
    for line in (Path(__file__).resolve().parent / "GEM15_Cyclic_100m_ColorMap.txt").read_text().splitlines():
        if not line or line[0] in "#I":
            continue
        v, r, g, b = line.split(",")[:4]
        v = float(v)
        if v <= 100:
            stops.append(f"rgb({r},{g},{b}) {min(v, 100):.1f}%")
    return ",".join(stops)


LOGO = ('<div class="brand"><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>'
        '<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>')

PANELS = [("img", "Satellite image", ""),
          ("dsm", "GEM-15 DSM", "surface, with buildings and trees"),
          ("dtm", "GEM-15 DTM", "bare earth")]
cells = "".join(f'''<div class="cell"><div class="dh"><b>{t}</b><span>{s}</span></div>
  <img src="{b64(INP / f"work_eunpyeong_{k}.png")}" width="{PANEL_W}" height="{PANEL_H}" alt=""></div>'''
                for k, t, s in PANELS)

html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{width:1600px;height:560px;padding:34px 44px 30px;font-family:{FONT};color:{INK};background:#fff;
     display:flex;flex-direction:column;justify-content:space-between}}
.maps{{display:flex;justify-content:space-between}}
.cell{{width:{PANEL_W}px}}
.dh{{display:flex;align-items:baseline;gap:12px;font-size:19px;color:{MUTED};border-bottom:2px solid {INK};
     padding-bottom:8px;margin-bottom:12px;white-space:nowrap}}
.dh b{{font:700 30px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
.cell img{{display:block}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:28px}}
.bar{{font-size:20px}}
.bar i{{display:block;width:420px;height:18px;border-radius:2px;background:linear-gradient(90deg,{cycle_gradient()});margin:7px 0 5px}}
.bar div{{display:flex;justify-content:space-between;width:420px;color:{MUTED};font-size:17px}}
.key{{font-size:17px;color:{MUTED};line-height:1.9;white-space:nowrap}}
.ln{{display:inline-block;width:26px;height:0;border-top:3px solid #1a7f5a;margin-right:9px;vertical-align:5px}}
.sc{{display:inline-block;width:{KM_PX}px;height:7px;border:2px solid {INK};border-top:0;margin-right:9px;vertical-align:1px}}
.src{{font-size:14px;color:{MUTED};line-height:1.45;max-width:430px}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 48px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:11px;height:35px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 14.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div class="maps">{cells}</div>
<div class="bot"><div class="bar">Height, colours repeat every 100 m<i></i>
<div><span>0 m</span><span>50 m</span><span>100 m</span></div></div>
<div class="key"><div><i class="ln"></i>Bukhansan National Park</div><div><i class="sc"></i>1 km</div></div>
<div class="src">{SRC}</div>{LOGO}</div>'''

src = OUT / "_hero.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 560}, device_scale_factor=2)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / "gem15-bukhansan-dsm-dtm-hero.png"))
    b.close()
src.unlink()
print("hero ok")
