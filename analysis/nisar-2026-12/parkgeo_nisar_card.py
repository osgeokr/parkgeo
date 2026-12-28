"""Instagram news card for the NISAR article: a still (1080 x 1350 JPEG) and a moving version (MP4).

Usage: python parkgeo_nisar_card.py <panels png> <brand fonts dir> <Noto Sans dir> <out dir>

<panels png> is the two-panel figure from parkgeo_nisar_panels.py before the logo is added
(2756 x 1550: Sentinel-2 on the left, NISAR on the right, a 170 px footer strip under each map).
The card shows one map window. In the moving version the cloudy Sentinel-2 image is wiped away
from left to right until the NISAR radar image of the same day covers the whole window, then the wipe
line comes back to the middle and stays there, with both images in view (9 s, 30 fps, no sound).
The still is that last frame.
Requires: pillow, numpy, playwright (Chrome), ffmpeg
"""
import base64, io, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

panels, BRAND, NOTO, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
SLUG = "nisar-validated-l-band-radar-byeonsanbando"
INK, MUTED, GRID, GREEN = "#0c2a20", "#5b6b64", "#dfe6e2", "#0f6b43"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
FPS = 30
# seconds: optical image alone, wipe to all radar, radar alone, back to the middle, both in view
T_HOLD_A, T_WIPE, T_HOLD_B, T_BACK, T_HOLD_MID = 1.0, 3.0, 1.2, 1.6, 2.2
DURATION = T_HOLD_A + T_WIPE + T_HOLD_B + T_BACK + T_HOLD_MID
MAP_W, MAP_H = 968, 700                # map window on the card, CSS px

# ---- the two maps, cut from the panel figure on the same window
src = Image.open(panels).convert("RGB")
PANEL_W, MAP_ROWS = 1372, 1380         # one panel and the map part above the footer strip
crop_h = round(PANEL_W * MAP_H / MAP_W)
TOP = 205                              # rows 205 to 205 + crop_h hold the whole park
optical = src.crop((0, TOP, PANEL_W, TOP + crop_h)).resize((MAP_W, MAP_H), Image.LANCZOS)
radar = src.crop((src.width - PANEL_W, TOP, src.width, TOP + crop_h)).resize((MAP_W, MAP_H), Image.LANCZOS)


def uri(im):
    buf = io.BytesIO(); im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def font_faces():
    spec = [("Space Grotesk", 700, BRAND / "space-grotesk-latin-700-normal.woff2", "woff2"),
            ("JetBrains Mono", 500, BRAND / "jetbrains-mono-latin-500-normal.woff2", "woff2"),
            ("JetBrains Mono", 700, BRAND / "jetbrains-mono-latin-700-normal.woff2", "woff2"),
            ("Noto Sans", 400, NOTO / "NotoSans-Regular.ttf", "truetype"),
            ("Noto Sans", 700, NOTO / "NotoSans-Bold.ttf", "truetype")]
    css = ""
    for family, weight, path, fmt in spec:
        b64 = base64.b64encode(path.read_bytes()).decode()
        css += (f'@font-face{{font-family:"{family}";font-weight:{weight};'
                f'src:url(data:font/{fmt};base64,{b64}) format("{fmt}")}}')
    return css


def card(img, chip_side, sensor, kind, when):
    return f"""<!doctype html><meta charset="utf-8"><style>{font_faces()}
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
h1{{font:700 58px/1.07 "Space Grotesk",sans-serif;letter-spacing:-0.02em;margin-top:20px}}
.map{{position:relative;width:{MAP_W}px;height:{MAP_H}px;margin-top:24px;background:#000}}
.map img{{display:block}}
.chip{{position:absolute;top:16px;{chip_side}:16px;background:rgba(12,42,32,.92);color:#fff;padding:10px 16px 11px;
      border-left:6px solid #3ddc84;font-size:19px;line-height:1.3}}
.chip b{{display:block;font:700 27px/1.15 "Space Grotesk",sans-serif;letter-spacing:-0.01em}}
.chip em{{font-style:normal;color:#3ddc84;font-weight:700}}
.key{{font-size:19px;color:{MUTED};margin-top:12px}}
.key b{{color:{INK}}}
.stats{{display:flex;gap:28px;margin-top:18px}}
.stat{{flex:1;border-top:4px solid {INK};padding-top:9px;font-size:20px;line-height:1.3}}
.stat .big{{display:block;font:700 46px/1 "Space Grotesk",sans-serif;letter-spacing:-0.02em;color:{GREEN};margin-bottom:4px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:12px 0 16px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 19px/1 "JetBrains Mono",monospace;letter-spacing:0.08em;white-space:nowrap}}
.cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style>
<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>
<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<div class="body">
<div class="meta"><i></i>DATA &amp; REMOTE SENSING<span>DECEMBER 27, 2026</span></div>
<h1>NISAR's validated radar data are free to download</h1>
<div class="map" id="map"><img src="{uri(img)}" width="{MAP_W}" height="{MAP_H}" alt="">
<div class="chip"><b>{sensor}</b><em>{kind}</em>, {when}</div></div>
<div class="key"><b>Byeonsanbando National Park, Korea.</b> Same day, two satellites. Red line: park boundary.</div>
<div class="stats">
  <div class="stat"><span class="big">24 cm</span>L-band radar wavelength,<br>sees through cloud</div>
  <div class="stat"><span class="big">12 days</span>between passes over<br>the same place</div>
  <div class="stat"><span class="big">10 m</span>map-ready grid in the<br>scene ParkGeo used</div>
</div>
<div class="foot"><div class="cta">READ THE TEST AT PARKGEO.ORG</div>
<div class="cred">Data: NISAR L2 GCOV, NASA and ISRO, via ASF DAAC; contains modified<br>Copernicus Sentinel data 2026; Protected Planet, WDPCA</div></div>
</div>"""


OUT.mkdir(parents=True, exist_ok=True)
shots = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    for name, html in (("a", card(optical, "right", "Sentinel-2A", "Optical", "14 Dec 2026, 02:27 UTC")),
                       ("b", card(radar, "left", "NISAR", "L-band radar", "14 Dec 2026, 20:46 UTC"))):
        f = OUT / f"_card_{name}.html"
        f.write_text(html, encoding="utf-8")
        pg.goto(f.resolve().as_uri())
        pg.wait_for_timeout(300)
        box = pg.eval_on_selector("#map", "e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height] }")
        shots.append(Image.open(io.BytesIO(pg.screenshot(full_page=False))).convert("RGB"))
        f.unlink()
    b.close()
A, B = (np.asarray(s) for s in shots)             # A: optical card, B: radar card
x0, y0, w, h = (round(v) for v in box)


def frame(k):
    """k = 0: all optical, k = 1: all radar. The radar card shows left of the wipe line."""
    out = A.copy()
    x = x0 + round(k * w)
    out[y0:y0 + h, x0:x] = B[y0:y0 + h, x0:x]
    if 0 < k < 1:
        out[y0:y0 + h, max(x0, x - 3):min(x0 + w, x + 3)] = 255      # the wipe line
        if x0 + 30 < x < x0 + w - 30:                                # and its handle
            im = Image.fromarray(out)
            d = ImageDraw.Draw(im)
            cy = y0 + h // 2
            d.ellipse([x - 26, cy - 26, x + 26, cy + 26], fill=(255, 255, 255), outline=(12, 42, 32), width=3)
            d.polygon([(x - 15, cy), (x - 5, cy - 9), (x - 5, cy + 9)], fill=(12, 42, 32))
            d.polygon([(x + 15, cy), (x + 5, cy - 9), (x + 5, cy + 9)], fill=(12, 42, 32))
            out = np.asarray(im)
    return out


def ease(u):
    u = min(max(u, 0), 1)
    return u * u * (3 - 2 * u)


def position(t):
    """Where the wipe line is at time t: 0 at the left edge, 1 at the right edge."""
    t1 = T_HOLD_A + T_WIPE
    t2 = t1 + T_HOLD_B
    if t < t2:
        return ease((t - T_HOLD_A) / T_WIPE)
    return 1 - 0.5 * ease((t - t2) / T_BACK)


Image.fromarray(frame(0.5)).save(OUT / f"{SLUG}.jpg", quality=92)

n = round(FPS * DURATION)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1350",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                       "-preset", "medium", "-movflags", "+faststart", str(OUT / f"{SLUG}-card.mp4")],
                      stdin=subprocess.PIPE)
for i in range(n):
    ff.stdin.write(frame(position(i / FPS)).tobytes())
ff.stdin.close(); ff.wait()
print("card ok", (x0, y0, w, h))
