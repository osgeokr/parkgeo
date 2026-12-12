"""ParkGeo figures: Serengeti soil moisture, surface layer plus eight Soil Water Index layers.

Writes two figures from the same layers:
  serengeti-soil-moisture-layers.png        portrait, tilted stacks, wet season beside dry season
  serengeti-soil-moisture-layers-wide.png   landscape 16:9, flat maps, one row per date

Usage: python parkgeo_soil_moisture_layers.py <data dir> <boundary shp> <fonts dir> <out dir>

Each stack runs from the surface (SSM, top) through the eight Soil Water Index layers
(T = 2 to 100 days, slower-responding layers lower down). The figure carries labels, a colour bar,
a source line and the logo only; the article text explains the rest.

Inputs in <data dir>, downloaded from Copernicus Browser (Download > Analytical, TIFF 32-bit float,
WGS 84, raw layers with the dataMask band):
  SSM_<date>/*_SSM_(Raw).tiff          Surface Soil Moisture 1 km v2 (two passes per stack)
  SWI8_<date>/*_SWI<TTT>_(Raw).tiff    Soil Water Index 1 km v3, all eight T values

Band 1 holds digital numbers from 0 to 200 (percent = DN x 0.5; 255 = no data), band 2 the data mask.
"""
import base64, io, sys
from glob import glob
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from PIL import Image, ImageDraw
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from playwright.sync_api import sync_playwright

DATA, SHP, FONTS, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
RAMP = ["#8a4b12", "#d99a2b", "#f2e6a0", "#7fbbe3", "#1c4f9c"]  # dry to wet
CMAP = LinearSegmentedColormap.from_list("drywet", RAMP)
NODATA = "#c9d0cc"
T_VALUES = [2, 5, 10, 15, 20, 40, 60, 100]
STACKS = [
    dict(main="2026-03-05", fill="2026-03-02", title="5 March 2026", sub="Wet season"),
    dict(main="2026-08-15", fill="2026-08-12", title="15 August 2026", sub="Dry season"),
]
W, E, S, N = 33.84, 35.30, -3.35, -1.39   # tight frame around the park
SRC = ("Data: Copernicus Land Monitoring Service, Surface Soil Moisture 1 km v2 and Soil Water Index 1 km v3. "
       "Boundary: Protected Planet, WDPCA December 2026.")

# geometry of one layer, in output pixels at 2x (the stack is drawn at 2x and the page shows it at half size)
SS = 2                                   # supersampling inside the stack image
TILE_W = 800
KM_PER_DEG = 111.32 * np.cos(np.deg2rad((S + N) / 2))
TILE_H = round(TILE_W * ((N - S) * 110.57) / ((E - W) * KM_PER_DEG))
SQUASH, SHEAR, GAP, THICK = 0.42, 0.28, 270, 16

park = gpd.read_file(SHP).to_crs(4326)


def read(pattern, date):
    path = glob(str(DATA / pattern.format(d=date)))[0]
    with rasterio.open(path) as src:
        win = from_bounds(W, S, E, N, src.transform).round_offsets().round_lengths()
        dn, mask = src.read(1, window=win), src.read(2, window=win)
        tr = src.window_transform(win)
    return dn * 0.5, (mask > 0) & (dn <= 200), tr


def layer(stack, t):
    """Percent values, validity and in-park masks for one layer; t is None for the surface layer."""
    if t is None:
        pct, valid, tr = read("SSM_{d}/*_SSM_(Raw).tiff", stack["main"])
        pct2, valid2, _ = read("SSM_{d}/*_SSM_(Raw).tiff", stack["fill"])
        pct = np.where(~valid & valid2, pct2, pct)
        valid = valid | valid2
    else:
        pct, valid, tr = read(f"SWI8_{{d}}/*_SWI{t:03d}_(Raw).tiff", stack["main"])
    inside = ~geometry_mask(park.geometry, pct.shape, tr)
    return pct, valid, inside


def tile(pct, valid, inside):
    """Flat RGBA tile of the park interior with its outline, at SS times the tile size."""
    rgba = (CMAP(np.clip(pct / 100, 0, 1)) * 255).astype(np.uint8)
    rgba[~valid] = (np.array(to_rgba(NODATA)) * 255).astype(np.uint8)
    rgba[..., 3] = np.where(inside, 255, 0)
    w, h = TILE_W * SS, TILE_H * SS
    colour = Image.fromarray(rgba[..., :3], "RGB").resize((w, h), Image.BILINEAR)
    alpha = Image.fromarray(rgba[..., 3], "L").resize((w, h), Image.BILINEAR).point(lambda v: 255 if v > 127 else 0)
    im = Image.merge("RGBA", (*colour.split(), alpha))
    draw = ImageDraw.Draw(im)
    for geom in park.geometry:
        polys = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
        for poly in polys:
            xy = [((x - W) / (E - W) * w, (N - y) / (N - S) * h) for x, y in poly.exterior.coords]
            draw.line(xy + [xy[0]], fill=INK, width=3 * SS, joint="curve")
    return im


def tilt(im):
    """Lay the tile down: squash the north-south axis and lean the far (north) edge to the right."""
    w, h = im.size
    out_w, out_h = round(w + SHEAR * h), round(SQUASH * h)
    coef = (1, SHEAR / SQUASH, -SHEAR * h, 0, 1 / SQUASH, 0)
    return im.transform((out_w, out_h), Image.AFFINE, coef, resample=Image.BICUBIC)


def stack_png(stack, rows):
    layers = [None] + T_VALUES
    tiles = []
    for t in layers:
        pct, valid, inside = layer(stack, t)
        sel = valid & inside
        rows.append((stack["main"], "SSM" if t is None else f"SWI T={t}", round(float(pct[sel].mean()), 1),
                     round(100 * sel.sum() / inside.sum(), 1)))
        tiles.append(tilt(tile(pct, valid, inside)))
    tw, th = tiles[0].size
    canvas = Image.new("RGBA", (tw, th + (len(tiles) - 1) * GAP * SS + THICK * SS), (0, 0, 0, 0))
    for i in reversed(range(len(tiles))):          # deepest layer first, so upper layers overlap it
        y = i * GAP * SS
        edge = Image.new("RGBA", tiles[i].size, to_hex_rgba("#2a3d35"))
        edge.putalpha(tiles[i].getchannel("A"))
        for dy in range(THICK * SS, 0, -SS):        # slab edge under the tile
            canvas.alpha_composite(edge, (0, y + dy))
        canvas.alpha_composite(tiles[i], (0, y))
    canvas = canvas.resize((canvas.width // SS, canvas.height // SS), Image.LANCZOS)
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), canvas.size


def to_hex_rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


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

rows = []
cols = ""
LABEL_W = 268                                 # one label column, left of the first stack only
for n, stack in enumerate(STACKS):
    uri, (pw, ph) = stack_png(stack, rows)
    cw, ch = pw / 2, ph / 2                      # CSS size: the page is captured at device scale 2
    gap, tile_h = GAP / 2, SQUASH * TILE_H / 2
    labels, lw = "", LABEL_W if n == 0 else 0
    if n == 0:
        y0 = tile_h * 0.74 - 32
        labels += f'<div class="grp" style="top:{y0 - 30:.0f}px"><b>SSM</b><span>Surface Soil Moisture</span></div>'
        labels += f'<div class="grp" style="top:{y0 + gap - 30:.0f}px"><b>SWI</b><span>Soil Water Index</span></div>'
        labels += f'<div class="rule" style="top:{y0 + gap - 34:.0f}px;height:{7 * gap + 50:.0f}px"></div>'
        for i, t in enumerate(T_VALUES, start=1):
            text = (f"<i>T =</i> {t} <i>days</i>" if i == 1 else f'<i style="visibility:hidden">T =</i> {t}')
            labels += f'<div class="tv" style="top:{y0 + i * gap - 24:.0f}px">{text}</div>'
    cols += f'''<div class="col">
      <div class="hd" style="margin-left:{lw + 6}px"><b>{stack["title"]}</b><span>{stack["sub"]}</span></div>
      <div class="st" style="width:{lw + cw:.0f}px;height:{ch:.0f}px">{labels}
        <img src="{uri}" width="{cw:.0f}" height="{ch:.0f}" style="left:{lw}px" alt=""></div>
    </div>'''
print("cw", cw)

grad = ",".join(RAMP)
html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff;width:1500px;padding:34px 34px 26px}}
.cols{{display:flex;justify-content:space-between}}
.hd{{display:flex;align-items:baseline;gap:14px;font-size:25px;color:{MUTED};margin:0 0 16px 0}}
.hd b{{font-size:34px;color:{INK}}}
.st{{position:relative}}
.st img{{position:absolute;top:0}}
.grp{{position:absolute;left:4px;width:150px;color:{MUTED};font-size:20px;line-height:1.25}}
.grp b{{display:block;font:700 46px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em;margin-bottom:5px}}
.rule{{position:absolute;left:158px;width:0;border-left:2px solid {INK}}}
.tv{{position:absolute;left:170px;font-size:27px;font-weight:700;color:{INK};white-space:nowrap}}
.tv i{{font-style:normal;font-weight:500;font-size:19px;color:{MUTED}}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:22px}}
.bar{{font-size:23px}}
.bar i{{display:block;width:560px;height:20px;border-radius:2px;background:linear-gradient(90deg,{grad});margin:9px 0 6px}}
.bar div{{display:flex;justify-content:space-between;width:560px;color:{MUTED};font-size:20px}}
.src{{font-size:17px;color:{MUTED};margin-top:16px;max-width:1000px;line-height:1.45}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 48px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:11px;height:35px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 14.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div class="cols">{cols}</div>
<div class="bot"><div><div class="bar">Relative soil moisture, Serengeti National Park<i></i>
<div><span>0% dry</span><span>50%</span><span>100% saturated</span></div></div>
<div class="src">{SRC}</div></div>{LOGO}</div>'''

src = OUT / "_layers.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1500, "height": 900}, device_scale_factor=2)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / "serengeti-soil-moisture-layers.png"), full_page=True)
    b.close()
src.unlink()

# ---- landscape version: flat maps, one row per date, one column per layer ----
MAP_W = 166
MAP_H = round(MAP_W * TILE_H / TILE_W)


def flat_png(stack, t):
    im = tile(*layer(stack, t)).resize((MAP_W * 2, MAP_H * 2), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


heads = '<div class="g ssm"><b>SSM</b><span>Surface Soil Moisture</span></div>'
heads += '<div class="g swi"><b>SWI</b><span>Soil Water Index</span></div>'
tvals = "<div></div>" + "".join(
    f'<div class="t">{"<i>T =</i> " if t == 2 else ""}{t}{" <i>days</i>" if t == 2 else ""}</div>' for t in T_VALUES)
body = ""
for stack in STACKS:
    maps = "".join(f'<img src="{flat_png(stack, t)}" width="{MAP_W}" height="{MAP_H}" alt="">'
                   for t in [None] + T_VALUES)
    body += f'<div class="rh"><b>{stack["title"]}</b><span>{stack["sub"]}</span></div><div class="row">{maps}</div>'

html = f"""<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff;width:1600px;height:900px;padding:54px 44px 46px;
     display:flex;flex-direction:column;justify-content:space-between}}
.row,.heads,.tv{{display:grid;grid-template-columns:repeat(9,1fr);justify-items:center}}
.heads{{align-items:end}}
.g{{justify-self:stretch;display:flex;flex-direction:column;gap:4px;color:{MUTED};font-size:16px;white-space:nowrap;
    border-bottom:2px solid {INK};padding-bottom:7px;margin:0 6px}}
.g b{{font:700 44px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
.swi{{grid-column:2 / 10}}
.tv{{margin-top:8px}}
.t{{font-size:27px;font-weight:700;white-space:nowrap}}
.t i{{font-style:normal;font-weight:500;font-size:19px;color:{MUTED}}}
.rh{{display:flex;align-items:baseline;gap:12px;font-size:22px;color:{MUTED};margin:0 0 2px 6px}}
.rh b{{font-size:29px;color:{INK}}}
.row + .rh{{margin-top:20px}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px}}
.bar{{font-size:22px}}
.bar i{{display:block;width:560px;height:18px;border-radius:2px;background:linear-gradient(90deg,{grad});margin:7px 0 5px}}
.bar div{{display:flex;justify-content:space-between;width:560px;color:{MUTED};font-size:19px}}
.src{{font-size:16px;color:{MUTED};line-height:1.45;max-width:560px}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 48px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:11px;height:35px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 14.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div><div class="heads">{heads}</div><div class="tv">{tvals}</div></div>
<div>{body}</div>
<div class="bot"><div class="bar">Relative soil moisture, Serengeti National Park<i></i>
<div><span>0% dry</span><span>50%</span><span>100% saturated</span></div></div>
<div class="src">{SRC}</div>{LOGO}</div>"""

src = OUT / "_wide.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / "serengeti-soil-moisture-layers-wide.png"))
    b.close()
src.unlink()


with open(OUT / "serengeti_layer_means.csv", "w", encoding="utf-8") as f:
    f.write("date,layer,park_mean_percent,park_coverage_percent\n")
    for r in rows:
        f.write(",".join(str(v) for v in r) + "\n")
print("ok")
