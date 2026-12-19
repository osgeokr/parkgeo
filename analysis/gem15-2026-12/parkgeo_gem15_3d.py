"""ParkGeo article figure: QGIS 3D view of the GEM-15 v1.1 DSM at Eunpyeong, with Bukhansan behind (logo on the figure).

Usage: python parkgeo_gem15_3d.py <3d image> <fonts dir> <out dir>

<3d image> is a 1600 x 1000 px frame exported from the QGIS 3.44 3D map view (animation export, one frame):
terrain = GEM15_DSM_Bukhansan.tif, vertical scale 1.5, terrain tile resolution 128 px,
texture = Esri World Imagery and the park boundary, camera over Eunpyeong looking towards Bukhansan.
"""
import base64, sys
from pathlib import Path

from playwright.sync_api import sync_playwright

IMG, FONTS, OUT = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)
INK, MUTED = "#0c2a20", "#5b6b64"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
SRC = ("3D view in QGIS 3.44, heights exaggerated 1.5 times. Terrain: Google GEM-15 v1.1 DSM (This dataset is produced "
       "by Google, CC BY 4.0). Imagery: Esri, Maxar, Earthstar Geographics, and the GIS User Community. "
       "Boundary: Protected Planet, WDPCA December 2026.")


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


LOGO = ('<div class="brand"><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>'
        '<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>')
img = "data:image/jpeg;base64," + base64.b64encode(IMG.read_bytes()).decode()
html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{width:1600px;height:1080px;padding:34px 44px 30px;font-family:{FONT};color:{INK};background:#fff;
     display:flex;flex-direction:column;justify-content:space-between}}
img{{display:block;width:1512px;height:945px;object-fit:cover}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:40px}}
.src{{font-size:15px;color:{MUTED};line-height:1.45;max-width:1000px}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 40px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:9px;height:29px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 12.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style><img src="{img}" alt=""><div class="bot"><div class="src">{SRC}</div>{LOGO}</div>'''
src = OUT / "_3d.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 1080}, device_scale_factor=1.5)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / "gem15-eunpyeong-dsm-3d.jpg"), type="jpeg", quality=88)
    b.close()
src.unlink()
print("3d ok")
