"""Shared parts of the GEM-15 Instagram card and story: page capture, fonts, logo bar and text.

Imported by parkgeo_gem15_card.py and parkgeo_gem15_story.py (not run on its own).
The 3D views come from the ParkGeo 2D and 3D page (static/3d/bukhansan/), opened in the GEM-15 app colours
(?colours=gem15) with only the 3D map shown. Chrome needs software WebGL (SwiftShader) when run without a GPU.
"""
import base64, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, MUTED, GRID, GREEN = "#0c2a20", "#5b6b64", "#dfe6e2", "#0f6b43"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
GL_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
HIDE = ("#panel,#m2,.badge,.maplibregl-control-container{display:none!important}"
        "body{grid-template-columns:1fr!important;grid-template-rows:1fr!important}")

# Eunpyeong, looking east to Bukhansan, as in the article figure
CAM = {"center": [126.9300, 37.6395], "zoom": 14.0, "pitch": 62, "bearing": 70}

TITLE = "Google GEM-15: free 15 m heights, with and without buildings"
DATE = "DECEMBER 19, 2026"
STATS = [("15 m", "surface and terrain<br>models, near-global"),
         ("2.2 m", "terrain error in v1.1,<br>down from 6.4 m"),
         ("Free", "CC BY 4.0, no<br>account needed")]
CREDIT = ("Data: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0)<br>"
          "Boundary: Protected Planet, WDPCA December 2026")
CTA = "READ THE STORY AND TRY IT IN 3D AT PARKGEO.ORG"
DSM_LABEL = ("DSM", "surface, with buildings and trees")
DTM_LABEL = ("DTM", "bare ground, buildings removed")
PLACE = "Eunpyeong, at the western edge of Bukhansan National Park, Seoul"


def open_page(browser, url, width, height, scale=1):
    pg = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
    pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');"
                       f"s.textContent={json.dumps(HIDE)};document.head.appendChild(s)}})")
    pg.goto(url + ("&" if "?" in url else "?") + "colours=gem15")
    pg.wait_for_function("window.gemReady===true", timeout=60000)
    pg.evaluate("c => { maps.m3.resize(); maps.m3.jumpTo(c); }", CAM)
    pg.wait_for_function("maps.m3.areTilesLoaded()", timeout=90000)
    pg.wait_for_timeout(1500)
    return pg


def set_model(pg, model):
    """Switch the page between 'dsm' and 'dtm' and wait until the 3D view has redrawn."""
    pg.evaluate("""async m => { const r = document.querySelector('input[name=surf][value=' + m + ']');
        r.checked = true; r.dispatchEvent(new Event('input', { bubbles: true }));
        await new Promise(res => maps.m3.once('idle', res)); }""", model)
    pg.wait_for_function("maps.m3.areTilesLoaded()", timeout=90000)
    pg.wait_for_timeout(800)


def shot(pg, bearing=None):
    if bearing is not None:
        pg.evaluate("async b => { maps.m3.jumpTo({ bearing: b }); await new Promise(r => maps.m3.once('idle', r)); }",
                    bearing)
    return pg.screenshot(type="jpeg", quality=92)


def cycle_css():
    stops = []
    for line in (HERE / "GEM15_Cyclic_100m_ColorMap.txt").read_text().splitlines():
        if not line or line[0] in "#I":
            continue
        v, r, g, b = line.split(",")[:4]
        if float(v) <= 100:
            stops.append(f"rgb({r},{g},{b}) {min(float(v), 100.0):.1f}%")
    return ",".join(stops)


def font_faces(fonts):
    spec = [("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
            ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
            ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2")]
    css = ""
    for family, weight, name in spec:
        data = base64.b64encode((Path(fonts) / name).read_bytes()).decode()
        css += (f'@font-face{{font-family:"{family}";font-weight:{weight};'
                f'src:url(data:font/woff2;base64,{data}) format("woff2")}}')
    return css


def jpeg_uri(data):
    return "data:image/jpeg;base64," + base64.b64encode(data).decode()


BAR = ('<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>'
       '<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>'
       '<div class="site">parkgeo.org</div></div>')
