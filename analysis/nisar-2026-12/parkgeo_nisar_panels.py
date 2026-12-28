"""Landscape (16:9) main image: two panels side by side on the same extent.

Style: smooth (anti-aliased) park boundary with a soft shadow, black footer strip with sensor name and date in bold
white text on the left, scale bar and north arrow on the right.

Usage:
  python hero_two_panel.py <nisar_dB.tif> <left_rgb.tif> <right_rgb.png> <boundary.geojson> <out.png> <lon_center> \
      "<left line 1>|<left line 2>" "<right line 1>|<right line 2>" [R,G,B line colour] [line width px]

Fonts: assets/fonts/NotoSans-Bold.ttf (Latin) or NotoSansKR-Bold.otf when a label contains Hangul.
Requires: numpy, rasterio, pyproj, pillow
"""
import json, os, re, sys
import numpy as np
import rasterio
from pyproj import Transformer
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import LineString

Image.MAX_IMAGE_PIXELS = None
nisar_tif, left_tif, right_png, boundary_path, out_png = sys.argv[1:6]
lon_c = float(sys.argv[6]); left_label, right_label = sys.argv[7:9]
LINE_COLOUR = tuple(int(v) for v in (sys.argv[9] if len(sys.argv) > 9 else '235,45,45').split(','))
LINE_WIDTH = float(sys.argv[10]) if len(sys.argv) > 10 else 3.0     # pixels of the output image
SIMPLIFY_M = 30.0                                                    # boundary simplification tolerance, metres
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")

with rasterio.open(nisar_tif) as src:
    bounds, crs = src.bounds, src.crs
right = Image.open(right_png).convert("RGB")
W, H = right.size
SINGLE = left_tif.lower() == "none"                         # one wide panel: pass 'none' as the left image
if SINGLE:
    left = None
elif left_tif.lower().endswith(".png"):                   # left panel may be a PNG on the same extent
    left = Image.open(left_tif).convert("RGB").resize((W, H), Image.BOX)
else:
    with rasterio.open(left_tif) as src:
        left = Image.fromarray(np.transpose(src.read([1, 2, 3]), (1, 2, 0))).resize((W, H), Image.BOX)
sx, sy = (bounds.right - bounds.left) / W, (bounds.top - bounds.bottom) / H      # metres per pixel
tf = Transformer.from_crs(4326, crs.to_epsg(), always_xy=True)
lat_mid = Transformer.from_crs(crs.to_epsg(), 4326, always_xy=True).transform((bounds.left + bounds.right) / 2, (bounds.top + bounds.bottom) / 2)[1]

gap, F = 12, int(round(H * 0.11))                       # gap between panels, footer height
pw = min(int(round(((16 / 9) * (H + F) - gap) / 2)), W)  # panel width for a 16:9 sheet
xc = (tf.transform(lon_c, lat_mid)[0] - bounds.left) / sx
x0 = int(round(min(max(xc - pw / 2, 0), W - pw)))
if SINGLE:
    pw, x0 = W, 0

rings = []
for feat in json.load(open(boundary_path, encoding="utf-8"))["features"]:
    g = feat["geometry"]
    for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
        for ring in poly:
            a = np.array(ring); px, py = tf.transform(a[:, 0], a[:, 1])
            xy = np.array(LineString(np.column_stack([px, py])).simplify(SIMPLIFY_M).coords)
            rings.append(np.column_stack([(xy[:, 0] - bounds.left) / sx - x0, (bounds.top - xy[:, 1]) / sy]))

def font(size, text=""):
    name = "NotoSansKR-Bold.otf" if re.search(r"[\uac00-\ud7a3]", text) else "NotoSans-Bold.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

def panel(img, label, with_scale):
    p = Image.new("RGB", (pw, H + F), (0, 0, 0))
    p.paste(img.crop((x0, 0, x0 + pw, H)), (0, 0))
    d = ImageDraw.Draw(p)
    S = 3                                                          # supersampling for smooth lines
    def mask(width):
        m = Image.new("L", (pw * S, H * S), 0); dm = ImageDraw.Draw(m)
        for r in rings:
            pts = [(float(x) * S, float(y) * S) for x, y in r]
            dm.line(pts + pts[:1], fill=255, width=max(int(round(width * S)), 1), joint="curve")
        return m
    shadow = mask(LINE_WIDTH + 2.5).filter(ImageFilter.GaussianBlur(S * 1.6)).resize((pw, H), Image.LANCZOS).point(lambda v: int(v * 0.60))
    line = mask(LINE_WIDTH).resize((pw, H), Image.LANCZOS)
    top = p.crop((0, 0, pw, H))
    top = Image.composite(Image.new("RGB", (pw, H), (0, 0, 0)), top, shadow)
    top = Image.composite(Image.new("RGB", (pw, H), LINE_COLOUR), top, line)
    p.paste(top, (0, 0)); d = ImageDraw.Draw(p)
    d.rectangle([0, H, pw, H + F], fill=(0, 0, 0))                  # footer strip
    fs = int(F * 0.30); f = font(fs, label); pad = int(F * 0.16)
    for i, line in enumerate(label.split("|")):
        d.text((pad, H + pad + i * int(fs * 1.25)), line, font=f, fill=(255, 255, 255))
    if with_scale:
        km = 4; seg = km * 1000 / sx / 2                           # two 2 km segments
        bx1 = pw - pad - int(F * 1.25); bx0 = bx1 - 2 * seg; by = H + int(F * 0.26); bh = int(F * 0.15)
        d.rectangle([bx0, by, bx0 + seg, by + bh], fill=(255, 255, 255))
        d.rectangle([bx0 + seg, by, bx1, by + bh], fill=(0, 0, 0), outline=(255, 255, 255), width=3)
        fsm = int(F * 0.24); fm = font(fsm)
        for x, t in ((bx0, "0"), (bx0 + seg, "2"), (bx1, "4 km")):
            w = d.textlength(t.split(" ")[0], font=fm)
            d.text((x - w / 2, by + bh + int(F * 0.03)), t, font=fm, fill=(255, 255, 255))
        ax = pw - pad - int(F * 0.22); ay0, ay1 = H + int(F * 0.46), H + int(F * 0.86)   # north arrow
        d.line([(ax, ay1), (ax, ay0)], fill=(255, 255, 255), width=4)
        d.polygon([(ax, ay0 - int(F * 0.10)), (ax - int(F * 0.10), ay0 + int(F * 0.08)), (ax + int(F * 0.10), ay0 + int(F * 0.08))], fill=(255, 255, 255))
        wn = d.textlength("N", font=fm); d.text((ax - wn / 2, H + int(F * 0.03)), "N", font=fm, fill=(255, 255, 255))
    return p

if SINGLE:
    sheet = panel(right, right_label, True)
else:
    sheet = Image.new("RGB", (pw * 2 + gap, H + F), (255, 255, 255))
    sheet.paste(panel(left, left_label, True), (0, 0)); sheet.paste(panel(right, right_label, True), (pw + gap, 0))
sheet.save(out_png)
print("saved", sheet.size, "aspect", round(sheet.width / sheet.height, 3), "| panel", round(pw * sx / 1000, 1), "x", round(H * sy / 1000, 1), "km")
