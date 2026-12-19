"""ParkGeo article figure for the Google GEM-15 v1.1 story (English, logo on the figure).

Usage: python parkgeo_gem15_hero.py <data dir> <imagery png> <fonts dir> <out dir>

Inputs:
  <data dir>/GEM15_DSM_Bukhansan.tif    GEM-15 v1.1 DSM clipped to the Bukhansan rectangle (EPSG:32652, 15 m, band 1 = dsm)
  <data dir>/GEM15_DTM_Bukhansan.tif    GEM-15 v1.1 DTM, same grid
  <data dir>/wdpa/*-polygons.shp        Bukhansan National Park boundary (WDPCA, WDPA ID 10932)
  <imagery png>                          EOxCloudless 2025 (Sentinel-2) for the window below, 1200 x 800 px,
                                         from parkgeo_gem15_s2_window.py

Window: EPSG:32652, x 315,100 to 318,700 m, y 4,166,700 to 4,169,100 m (3.6 km x 2.4 km), drawn at 3 m per px.
The 15 m cells are drawn as squares (nearest neighbour), so nothing is smoothed. The first panel is the 10 m
EOxCloudless 2025 mosaic of Sentinel-2 (CC BY-NC-SA 4.0), so the figure is shared under that licence too.
hillshade_window() is kept for a shaded relief of the DSM instead of the imagery.

DSM and DTM use GEM15_Cyclic_100m_ColorMap.txt (next to this script): ten colours from the GEM-15 Earth Engine
app that repeat every 100 m. The heightmap is DSM minus DTM, from 0 to 25 m, as in the same app.
"""
import base64, io, sys
from glob import glob
from pathlib import Path

import geopandas as gpd
import numpy as np
import tifffile
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

DATA, IMAGERY, FONTS, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).resolve().parent

X0, X1, Y0, Y1 = 315100, 318700, 4166700, 4169100
RES = 3                                    # m per output pixel
W, H = (X1 - X0) // RES, (Y1 - Y0) // RES  # 1200 x 800
INK, MUTED, PARK = "#0c2a20", "#5b6b64", "#1a7f5a"
NODATA = (201, 208, 204)
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
SRC = ("Data: Google GEM-15 v1.1 (This dataset is produced by Google, CC BY 4.0). Imagery: EOxCloudless 2025 by "
       "EOX IT Services GmbH (contains modified Copernicus Sentinel data 2025, CC BY-NC-SA 4.0). "
       "Boundary: Protected Planet, WDPCA December 2026. Figure: CC BY-NC-SA 4.0.")
GREENS = [(0, (255, 255, 255)), (12.5, (116, 196, 118)), (25, (0, 68, 27))]


def read_window(path):
    """Band 1 resampled (nearest) onto the 3 m output grid."""
    with tifffile.TiffFile(path) as tif:
        page = tif.pages[0]
        a = page.asarray().astype("float32")
        tie = page.tags["ModelTiepointTag"].value
        scale = page.tags["ModelPixelScaleTag"].value
    if a.ndim == 3:            # band-interleaved: band 1 is the first sample
        a = a[..., 0]
    ox, oy, px = tie[3], tie[4], scale[0]
    xs = X0 + (np.arange(W) + 0.5) * RES
    ys = Y1 - (np.arange(H) + 0.5) * RES
    cols = np.floor((xs - ox) / px).astype(int)
    rows = np.floor((oy - ys) / px).astype(int)
    return a[np.ix_(rows, cols)]


def hillshade_window(path, az=315.0, alt=45.0):
    """Shaded relief of band 1, sampled bilinearly onto the 3 m grid; empty cells take the nearest value."""
    from scipy import ndimage
    with tifffile.TiffFile(path) as tif:
        page = tif.pages[0]
        a = page.asarray().astype("float32")
        tie = page.tags["ModelTiepointTag"].value
        px = page.tags["ModelPixelScaleTag"].value[0]
    if a.ndim == 3:
        a = a[..., 0]
    bad = ~np.isfinite(a)
    if bad.any():
        a = a[tuple(ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True))]
    xs = X0 + (np.arange(W) + 0.5) * RES
    ys = Y1 - (np.arange(H) + 0.5) * RES
    C, Rr = np.meshgrid((xs - tie[3]) / px - 0.5, (tie[4] - ys) / px - 0.5)
    z = ndimage.map_coordinates(a, [Rr, C], order=1)
    gy, gx = np.gradient(z, RES)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    zen, azr = np.radians(90 - alt), np.radians(az)
    hs = np.cos(zen) * np.cos(slope) + np.sin(zen) * np.sin(slope) * np.cos(azr - aspect)
    g = np.clip(40 + 215 * hs, 0, 255).astype("uint8")
    return Image.fromarray(np.dstack([g, g, g]))


def cycle_stops():
    stops = []
    for line in (HERE / "GEM15_Cyclic_100m_ColorMap.txt").read_text().splitlines():
        if not line or line[0] in "#I":
            continue
        v, r, g, b = line.split(",")[:4]
        if float(v) <= 100:
            stops.append((min(float(v), 100.0), (int(r), int(g), int(b))))
    return stops


def ramp(values, stops):
    vals = np.array([s[0] for s in stops])
    out = np.zeros(values.shape + (3,), "uint8")
    for c in range(3):
        out[..., c] = np.interp(values, vals, [s[1][c] for s in stops])
    return out


def colour(arr, stops, cyclic):
    v = np.mod(arr, 100.0) if cyclic else np.clip(arr, stops[0][0], stops[-1][0])
    rgb = ramp(np.nan_to_num(v), stops)
    rgb[~np.isfinite(arr)] = NODATA
    return Image.fromarray(rgb)


park = gpd.read_file(glob(str(DATA / "wdpa" / "*-polygons.shp"))[0]).to_crs(32652)


def draw_park(img):
    d = ImageDraw.Draw(img)
    for geom in park.geometry:
        polys = getattr(geom, "geoms", [geom])
        for p in polys:
            for ring in [p.exterior, *p.interiors]:
                pts = [((x - X0) / RES, (Y1 - y) / RES) for x, y in ring.coords]
                d.line(pts, fill=PARK, width=4, joint="curve")
    return img


def png64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


dsm = read_window(DATA / "GEM15_DSM_Bukhansan.tif")
dtm = read_window(DATA / "GEM15_DTM_Bukhansan.tif")
cyc = cycle_stops()
panels = [
    ("Sentinel-2", "cloudless 2025", draw_park(Image.open(IMAGERY).convert("RGB").resize((W, H)))),
    ("DSM", "surface, with buildings and trees", draw_park(colour(dsm, cyc, True))),
    ("DTM", "bare earth", draw_park(colour(dtm, cyc, True))),
    ("Heightmap", "DSM minus DTM", draw_park(colour(dsm - dtm, GREENS, False))),
]
# heightmap statistics on the 15 m cells of the window (not the 3 m drawing grid)
step = 15 // RES
hm = (dsm - dtm)[step // 2::step, step // 2::step]
hm = hm[np.isfinite(hm)]
(OUT.parent / "results").mkdir(exist_ok=True)
with open(OUT.parent / "results" / "eunpyeong_heightmap_stats.csv", "w", encoding="utf-8") as f:
    f.write("cells,median_m,p90_m,p99_m,max_m,share_25m_or_more_percent\n")
    f.write(f"{hm.size},{np.median(hm):.1f},{np.percentile(hm, 90):.1f},{np.percentile(hm, 99):.1f},"
            f"{hm.max():.1f},{100 * (hm >= 25).mean():.1f}\n")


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
PW, PH = 540, 360
KM_PX = round(1000 / (X1 - X0) * PW)
cyc_css = ",".join(f"rgb{c} {v:.1f}%" for v, c in cyc)
grn_css = ",".join(f"rgb{c} {v / 25 * 100:.0f}%" for v, c in GREENS)
cells = "".join(f'''<div class="cell"><div class="dh"><b>{t}</b><span>{s}</span></div>
  <img src="{png64(img)}" width="{PW}" height="{PH}" alt=""></div>''' for t, s, img in panels)

html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{width:1600px;height:900px;padding:30px 44px 30px;font-family:{FONT};color:{INK};background:#fff;
     display:flex;justify-content:space-between}}
.maps{{display:grid;grid-template-columns:{PW}px {PW}px;gap:22px 20px;align-content:center}}
.dh{{display:flex;align-items:baseline;gap:12px;font-size:18px;color:{MUTED};border-bottom:2px solid {INK};
     padding-bottom:7px;margin-bottom:10px;white-space:nowrap}}
.dh b{{font:700 30px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
.cell img{{display:block;image-rendering:pixelated}}
.side{{width:380px;display:flex;flex-direction:column;justify-content:space-between;padding:56px 0 0}}
.bar{{font-size:19px;margin-bottom:30px}}
.bar i{{display:block;width:360px;height:18px;border-radius:2px;margin:8px 0 5px}}
.bar div{{display:flex;justify-content:space-between;width:360px;color:{MUTED};font-size:16px}}
.key{{font-size:17px;color:{MUTED};line-height:1.9;white-space:nowrap}}
.ln{{display:inline-block;width:26px;height:0;border-top:3px solid {PARK};margin-right:9px;vertical-align:5px}}
.sq{{display:inline-block;width:16px;height:16px;background:rgb{NODATA};margin:0 14px 0 5px;vertical-align:-2px}}
.sc{{display:inline-block;width:{KM_PX}px;height:7px;border:2px solid {INK};border-top:0;margin-right:9px;vertical-align:1px}}
.src{{font-size:14px;color:{MUTED};line-height:1.45;margin:26px 0}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 48px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:11px;height:35px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 14.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div class="maps">{cells}</div>
<div class="side"><div>
<div class="bar">DSM and DTM: height, colours repeat every 100 m<i style="background:linear-gradient(90deg,{cyc_css})"></i>
<div><span>0 m</span><span>50 m</span><span>100 m</span></div></div>
<div class="bar">Heightmap: height above ground<i style="background:linear-gradient(90deg,{grn_css});border:1px solid #dfe6e2"></i>
<div><span>0 m</span><span>12.5 m</span><span>25 m or more</span></div></div>
<div class="key"><div><i class="ln"></i>Bukhansan National Park</div><div><i class="sq"></i>No data</div>
<div><i class="sc"></i>1 km</div></div></div>
<div><div class="src">{SRC}</div>{LOGO}</div></div>'''

src = OUT / "_hero.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / "gem15-bukhansan-dsm-dtm-hero.png"))
    b.close()
src.unlink()
print("hero ok")
