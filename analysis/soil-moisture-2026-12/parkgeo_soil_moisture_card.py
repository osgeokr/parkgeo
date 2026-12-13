"""Instagram news card (1080 x 1350) for the Copernicus soil moisture article.

Usage: python parkgeo_soil_moisture_card.py <data dir> <boundary shp> <fonts dir> <out dir>

Reads the same inputs as parkgeo_soil_moisture_layers.py, reuses its drawing code and writes
<out dir>/copernicus-soil-moisture-global-serengeti.jpg.
"""
import base64, sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[4])
INK, MUTED, GRID, GREEN = "#0c2a20", "#5b6b64", "#dfe6e2", "#0f6b43"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'

# the drawing code of the layer figure, without the part that lays out and saves that figure
L = {"__name__": "layers"}
exec((HERE / "parkgeo_soil_moisture_layers.py").read_text(encoding="utf-8").split("\nLOGO = (")[0], L)
L["GAP"] = 200                      # layers sit closer together on the card
STACK_H = 690                       # height of one stack on the card, CSS px
LABEL_W = 236

cols, rows = "", []
for n, stack in enumerate(L["STACKS"]):
    uri, (pw, ph) = L["stack_png"](stack, rows)
    k = STACK_H / ph
    w = pw * k
    labels = ""
    if n == 0:
        gap, y0 = L["GAP"] * k, L["SQUASH"] * L["TILE_H"] * k * 0.74 - 22
        labels += f'<div class="grp" style="top:{y0 - 56:.0f}px"><b>SSM</b><span>Surface Soil Moisture</span></div>'
        labels += f'<div class="grp" style="top:{y0 + gap - 6:.0f}px"><b>SWI</b><span>Soil Water Index</span></div>'
        labels += f'<div class="rule" style="top:{y0 + gap - 22:.0f}px;height:{7 * gap + 36:.0f}px"></div>'
        for i, t in enumerate(L["T_VALUES"], start=1):
            text = f"<i>T =</i> {t} <i>days</i>" if i == 1 else f'<i style="visibility:hidden">T =</i> {t}'
            labels += f'<div class="tv" style="top:{y0 + i * gap - 17:.0f}px">{text}</div>'
    lw = LABEL_W if n == 0 else 0
    cols += f"""<div class="col"><div class="hd" style="margin-left:{lw}px"><b>{stack["title"]}</b><span>{stack["sub"]}</span></div>
      <div class="st" style="width:{lw + w:.0f}px;height:{STACK_H}px">{labels}
      <img src="{uri}" width="{w:.0f}" height="{STACK_H}" style="left:{lw}px" alt=""></div></div>"""

html = f"""<!doctype html><meta charset="utf-8"><style>{L["font_faces"]()}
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
h1{{font:700 61px/1.07 "Space Grotesk",sans-serif;letter-spacing:-0.02em;margin-top:22px}}
.cols{{display:flex;justify-content:space-between;margin-top:26px;padding-right:26px}}
.hd{{display:flex;align-items:baseline;gap:10px;font-size:20px;color:{MUTED};margin-bottom:10px}}
.hd b{{font-size:26px;color:{INK}}}
.st{{position:relative}}
.st img{{position:absolute;top:0}}
.grp{{position:absolute;left:0;color:{MUTED};font-size:17px;line-height:1.25;white-space:nowrap}}
.grp b{{display:block;font:700 42px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em;margin-bottom:4px}}
.rule{{position:absolute;left:142px;width:0;border-left:2px solid {INK}}}
.tv{{position:absolute;left:152px;font-size:24px;font-weight:700;white-space:nowrap}}
.tv i{{font-style:normal;font-weight:500;font-size:16px;color:{MUTED}}}
.key{{display:flex;align-items:center;gap:12px;font-size:19px;color:{MUTED};margin-top:12px}}
.key i{{display:block;width:260px;height:14px;border-radius:2px;background:linear-gradient(90deg,{",".join(L["RAMP"])})}}
.stats{{display:flex;gap:28px;margin-top:20px}}
.stat{{flex:1;border-top:4px solid {INK};padding-top:9px;font-size:20px;line-height:1.3}}
.stat .big{{display:block;font:700 46px/1 "Space Grotesk",sans-serif;letter-spacing:-0.02em;color:{GREEN};margin-bottom:4px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:12px 0 16px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 19px/1 "JetBrains Mono",monospace;letter-spacing:0.08em;white-space:nowrap}}
.cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style>
<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>
<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<div class="body">
<div class="meta"><i></i>DATA &amp; REMOTE SENSING<span>DECEMBER 12, 2026</span></div>
<h1>Copernicus soil moisture maps now cover the world at 1 km</h1>
<div class="cols">{cols}</div>
<div class="key">Serengeti National Park, relative soil moisture<span>0% dry</span><i></i><span>100% saturated</span></div>
<div class="stats">
  <div class="stat"><span class="big">Worldwide</span>two products that used<br>to cover Europe only</div>
  <div class="stat"><span class="big">Daily</span>within 24 hours of<br>the satellite pass</div>
  <div class="stat"><span class="big">Since 2015</span>a reprocessed record<br>from January 2015</div>
</div>
<div class="foot"><div class="cta">READ THE ANALYSIS AT PARKGEO.ORG</div>
<div class="cred">Data: Copernicus Land Monitoring Service, SSM 1 km v2 and SWI 1 km v3<br>Boundary: Protected Planet, WDPCA December 2026</div></div>
</div>"""

OUT.mkdir(parents=True, exist_ok=True)
src, png = OUT / "_card.html", OUT / "_card.png"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(png), full_page=False)
    b.close()
Image.open(png).convert("RGB").save(OUT / "copernicus-soil-moisture-global-serengeti.jpg", quality=92)
src.unlink(); png.unlink()
print("card ok")
