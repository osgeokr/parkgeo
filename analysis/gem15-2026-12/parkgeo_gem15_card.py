"""Instagram news card (1080 x 1350) for the GEM-15 v1.1 article.

Usage: python parkgeo_gem15_card.py <page url> <fonts dir> <out dir>

<page url> is the 2D and 3D page served locally (for example http://localhost:8765/3d/bukhansan/, from
`python -m http.server 8765` in static/). The card shows the same 3D view of Eunpyeong twice, from the
surface model and from the terrain model, in the GEM-15 app colours. Writes <out dir>/<slug>.jpg.
"""
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from parkgeo_gem15_social import (BAR, CREDIT, CTA, DATE, DSM_LABEL, DTM_LABEL, FONT, GL_ARGS, GREEN, GRID, INK,
                                  MUTED, PLACE, STATS, TITLE, cycle_css, font_faces, jpeg_uri, open_page, set_model,
                                  shot)

URL, FONTS, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3])
SLUG = "google-gem-15-v1-1-elevation-bukhansan"
PW, PH = 474, 600

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=GL_ARGS)
    pg = open_page(b, URL, PW, PH, scale=2)
    views = {}
    for m in ("dsm", "dtm"):
        set_model(pg, m)
        views[m] = jpeg_uri(shot(pg))
    b.close()

panels = "".join(f'''<div class="pn"><div class="hd"><b>{t}</b><span>{s}</span></div>
  <img src="{views[m]}" width="{PW}" height="{PH}" alt=""></div>''' for m, (t, s) in (("dsm", DSM_LABEL), ("dtm", DTM_LABEL)))
stats = "".join(f'<div class="stat"><span class="big">{a}</span>{t}</div>' for a, t in STATS)

html = f"""<!doctype html><meta charset="utf-8"><style>{font_faces(FONTS)}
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
h1{{font:700 58px/1.07 "Space Grotesk",sans-serif;letter-spacing:-0.02em;margin-top:22px}}
.place{{font-size:19px;color:{MUTED};margin-top:16px}}
.pns{{display:flex;justify-content:space-between;margin-top:12px}}
.hd{{display:flex;align-items:baseline;gap:10px;font-size:18px;color:{MUTED};border-bottom:2px solid {INK};padding-bottom:6px;margin-bottom:8px;white-space:nowrap}}
.hd b{{font:700 30px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
.pn img{{display:block}}
.key{{display:flex;align-items:center;gap:12px;font-size:19px;color:{MUTED};margin-top:12px}}
.key i{{display:block;width:300px;height:14px;border-radius:2px;background:linear-gradient(90deg,{cycle_css()})}}
.stats{{display:flex;gap:28px;margin-top:20px}}
.stat{{flex:1;border-top:4px solid {INK};padding-top:9px;font-size:20px;line-height:1.3}}
.stat .big{{display:block;font:700 46px/1 "Space Grotesk",sans-serif;letter-spacing:-0.02em;color:{GREEN};margin-bottom:4px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:12px 0 16px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 17px/1.35 "JetBrains Mono",monospace;letter-spacing:0.08em;max-width:420px}}
.cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style>
{BAR}
<div class="body">
<div class="meta"><i></i>DATA &amp; REMOTE SENSING<span>{DATE}</span></div>
<h1>{TITLE}</h1>
<div class="place">{PLACE}, in 3D</div>
<div class="pns">{panels}</div>
<div class="key">Height, colours repeat every 100 m<span>0 m</span><i></i><span>100 m</span></div>
<div class="stats">{stats}</div>
<div class="foot"><div class="cta">{CTA}</div><div class="cred">{CREDIT}</div></div>
</div>"""

OUT.mkdir(parents=True, exist_ok=True)
src, png = OUT / "_card.html", OUT / "_card.png"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(png))
    b.close()
Image.open(png).convert("RGB").save(OUT / f"{SLUG}.jpg", quality=92)
src.unlink(); png.unlink()
print("card ok")
