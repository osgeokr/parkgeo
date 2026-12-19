"""ParkGeo article figure: the GEM-15 v1.1 DSM at Eunpyeong in 2D and 3D, from the ParkGeo 2D and 3D page
(logo on the figure).

Usage: python parkgeo_gem15_3d.py <page url> <fonts dir> <out dir>

<page url> is the 2D and 3D page (static/3d/bukhansan/ in this repository, served locally, for example
http://localhost:8765/3d/bukhansan/). Its tiles come from parkgeo_gem15_3d_tiles.py. The script hides the page's
panel and controls, opens it in the GEM-15 app colours (?colours=gem15), puts both maps over Eunpyeong and captures them once the tiles have loaded. Only GEM-15
colours, GEM-15 shading and the park boundary are shown, with no imagery.
Chrome needs software WebGL (SwiftShader) when run without a GPU.
"""
import base64, json, sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL, FONTS, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).resolve().parent
INK, MUTED, PARK = "#0c2a20", "#5b6b64", "#0c2a20"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
CAM = {"center": [126.9300, 37.6395], "zoom": 14.0, "pitch": 62, "bearing": 70}
MW, MH = 1512, 780
SRC = ("Data: Google GEM-15 v1.1 DSM (This dataset is produced by Google, CC BY 4.0), drawn in the colours of the "
       "GEM-15 Earth Engine app with shading from the same model; 3D heights exaggerated 1.5 times. "
       "Boundary: Protected Planet, WDPCA December 2026. Made with MapLibre GL JS.")
HIDE = ("#panel,.badge,.maplibregl-ctrl-top-right,.maplibregl-ctrl-bottom-right,.maplibregl-ctrl-bottom-left"
        "{display:none!important} body{grid-template-columns:1fr 1fr!important}")


def capture():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome",
                              args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": MW, "height": MH}, device_scale_factor=1.5)
        pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');"
                           f"s.textContent={json.dumps(HIDE)};document.head.appendChild(s)}})")
        pg.goto(URL + ("&" if "?" in URL else "?") + "colours=gem15")
        pg.wait_for_function("window.gemReady===true", timeout=60000)
        pg.evaluate("c => { maps.m2.resize(); maps.m3.resize(); maps.m3.jumpTo(c); }", CAM)
        pg.wait_for_function("maps.m2.areTilesLoaded() && maps.m3.areTilesLoaded()", timeout=90000)
        pg.wait_for_timeout(3000)
        data = pg.screenshot(type="jpeg", quality=92)
        b.close()
    return data


def cycle_css():
    stops = []
    for line in (HERE / "GEM15_Cyclic_100m_ColorMap.txt").read_text().splitlines():
        if not line or line[0] in "#I":
            continue
        v, r, g, bl = line.split(",")[:4]
        if float(v) <= 100:
            stops.append(f"rgb({r},{g},{bl}) {min(float(v), 100.0):.1f}%")
    return ",".join(stops)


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
img = "data:image/jpeg;base64," + base64.b64encode(capture()).decode()
html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{width:1600px;height:1080px;padding:30px 44px 28px;font-family:{FONT};color:{INK};background:#fff;
     display:flex;flex-direction:column}}
.heads{{display:grid;grid-template-columns:1fr 1fr;gap:0 20px}}
.dh{{display:flex;align-items:baseline;gap:12px;font-size:18px;color:{MUTED};border-bottom:2px solid {INK};
     padding-bottom:7px;white-space:nowrap}}
.dh b{{font:700 30px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
img{{display:block;width:{MW}px;height:{MH}px;margin-top:14px}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:40px;margin-top:auto}}
.bar{{font-size:17px;white-space:nowrap}}
.bar i{{display:block;width:330px;height:16px;border-radius:2px;margin:7px 0 4px}}
.bar div{{display:flex;justify-content:space-between;width:330px;color:{MUTED};font-size:14.5px}}
.ln{{display:inline-block;width:26px;border-top:2px solid {PARK};margin:0 8px 0 0;vertical-align:5px}}
.key{{font-size:15px;color:{MUTED};margin-top:8px}}
.src{{font-size:14px;color:{MUTED};line-height:1.45;max-width:720px}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 40px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:9px;height:29px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 12.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div class="heads"><div class="dh"><b>2D</b><span>DSM seen from above</span></div>
<div class="dh"><b>3D</b><span>the same DSM, looking east to Bukhansan</span></div></div>
<img src="{img}" alt="">
<div class="bot"><div><div class="bar">DSM height, colours repeat every 100 m<i style="background:linear-gradient(90deg,{cycle_css()})"></i>
<div><span>0 m</span><span>50 m</span><span>100 m</span></div></div>
<div class="key"><i class="ln"></i>Bukhansan National Park</div></div>
<div class="src">{SRC}</div>{LOGO}</div>'''
src = OUT / "_3d.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 1080}, device_scale_factor=1.5)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / "gem15-eunpyeong-dsm-2d-3d.jpg"), type="jpeg", quality=88)
    b.close()
src.unlink()
print("2d 3d ok")
