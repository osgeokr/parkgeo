"""ParkGeo article figures for the SpeciesNet story (English, logo on every figure).

Draws the detections in SpeciesNet's output JSON on two of the project's own test photos.

    python parkgeo_speciesnet_figures.py results test_images fonts figures
"""
import base64
import json
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

RES, IMG, FONTS, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED = "#0c2a20", "#5b6b64"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
SPECIES, BROADER = "#3ddc84", "#ffb000"   # box colour: species-level answer, broader answer
MIN_CONF = 0.5                            # detections below this are not drawn
SRC = ("Photos: Snapshot Serengeti, from the SpeciesNet test images (CDLA-Permissive-1.0). "
       "Boxes and labels: SpeciesNet v4.0.3a output, run by ParkGeo on 6 December 2026.")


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
CSS = font_faces() + f'''
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff}}
.wrap{{padding:26px 30px 22px}}
h1{{font:700 27px/1.2 "Space Grotesk",sans-serif;letter-spacing:-0.02em}}
.sub{{font-size:16px;color:{MUTED};margin:6px 0 16px}}
.row{{display:flex;gap:14px}}
.tag{{font:700 13px/1 "JetBrains Mono",monospace;letter-spacing:0.02em;margin-bottom:8px}}
.tag span{{background:{INK};color:#fff;padding:5px 9px;display:inline-block}}
.photo{{position:relative;overflow:hidden;background:#000}}
.photo img{{position:absolute;left:0;display:block}}
.box{{position:absolute;border:3px solid;}}
.lab{{position:absolute;font:700 14px/1 {FONT};color:{INK};padding:4px 7px;white-space:nowrap}}
.legend{{display:flex;gap:22px;font-size:14.5px;margin:12px 0 14px}}
.sw{{display:inline-block;width:15px;height:15px;margin-right:7px;vertical-align:-2px}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;border-top:1px solid #dfe6e2;padding-top:12px}}
.src{{font-size:13px;color:{MUTED};line-height:1.5}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
'''
LEGEND = (f'<div class="legend"><span><i class="sw" style="background:{SPECIES}"></i>Answer at species level</span>'
          f'<span><i class="sw" style="background:{BROADER}"></i>Broader answer (family, class or just "animal")</span></div>')


def predictions(run, photo):
    preds = json.loads((RES / f"out_pc_{run}.json").read_text())["predictions"]
    return next(p for p in preds if Path(p["filepath"]).stem == photo)


def panel(photo, run, width, crop_top, crop_bottom):
    """One photo with its detections. crop_top/bottom: fractions of the photo height to keep."""
    path = IMG / f"{photo}.jpg"
    W, H = Image.open(path).size
    scale = width / W
    height = round((crop_bottom - crop_top) * H * scale)
    b64 = base64.b64encode(path.read_bytes()).decode()
    html = (f'<div class="photo" style="width:{width}px;height:{height}px">'
            f'<img src="data:image/jpeg;base64,{b64}" style="width:{width}px;top:{-crop_top * H * scale:.1f}px">')
    placed, labels = [], ""
    dets = [d for d in predictions(run, photo)["detections"] if d["conf"] >= MIN_CONF]
    for d in sorted(dets, key=lambda t: -t["bbox"][1]):
        x, y, w, h = d["bbox"]
        left, top = x * W * scale, (y - crop_top) * H * scale
        bw, bh = w * W * scale, h * H * scale
        pc = d["processed_classification"]
        parts = pc["class"].split(";")
        species_level = bool(parts[5]) or parts[-1] in ("human", "vehicle")
        col = SPECIES if species_level else BROADER
        text = f'{parts[-1]} {pc["score"]:.2f}'
        tw = 14 + 8.3 * len(text)
        lx = min(max(left, 2), width - tw - 2)
        ly = top - 24
        while any(lx < p[0] + p[2] and lx + tw > p[0] and ly < p[1] + 23 and ly + 23 > p[1] for p in placed):
            ly -= 25
        placed.append((lx, ly, tw))
        html += f'<div class="box" style="left:{left:.1f}px;top:{top:.1f}px;width:{bw:.1f}px;height:{bh:.1f}px;border-color:{col}"></div>'
        labels += f'<div class="lab" style="left:{lx:.1f}px;top:{ly:.1f}px;background:{col}">{text}</div>'
    return html + labels + "</div>"


def shot(html, name, width):
    src = OUT / f"_{name}.html"
    src.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style><body style='width:{width}px'>{html}", encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": width, "height": 600}, device_scale_factor=2)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
        b.close()
    src.unlink()
    Image.open(OUT / f"{name}.png").convert("RGB").save(OUT / f"{name}.jpg", quality=86, optimize=True)
    (OUT / f"{name}.png").unlink()


def hero():
    w = 563
    html = ('<div class="wrap"><h1>Same photo, same model, a different country code</h1>'
            '<div class="sub">Told the photo was taken in South Korea, SpeciesNet drops the species it knows do not live there and gives a broader answer.</div>'
            '<div class="row">'
            f'<div><div class="tag"><span>NO COUNTRY CODE</span></div>{panel("gazelles_and_zebra", "nocountry", w, 0.12, 0.93)}</div>'
            f'<div><div class="tag"><span>--country KOR</span></div>{panel("gazelles_and_zebra", "kor", w, 0.12, 0.93)}</div>'
            f'</div>{LEGEND}<div class="foot"><div class="src">{SRC}</div>{LOGO}</div></div>')
    shot(html, "speciesnet-country-code-hero", 1200)


def elephants():
    html = ('<div class="wrap"><h1>Five elephants named, one left as an unnamed animal</h1>'
            '<div class="sub">For the elephant half hidden in the bush, the classifier had no confident answer, so the final label falls back to the detector.</div>'
            f'{panel("african_elephants", "nocountry", 1140, 0.2, 0.74)}'
            f'{LEGEND}<div class="foot"><div class="src">{SRC}</div>{LOGO}</div></div>')
    shot(html, "speciesnet-elephants-fallback", 1200)


hero()
elephants()
