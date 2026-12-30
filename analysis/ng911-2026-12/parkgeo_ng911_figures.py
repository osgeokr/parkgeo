"""ParkGeo figures for the Next Generation 911 article (English, logo included).

Usage: python parkgeo_ng911_figures.py <fonts dir> <out dir>

Writes to <out dir>:
  ng911-park-call-centers.png                             article figure, 1600 x 900 (saved at 2x)
  making-national-parks-safer-act-next-generation-911.jpg Instagram news card, 1080 x 1350
Counts are read from ng911_facts.csv.
"""
import base64, csv, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FONTS, OUT = (Path(a) for a in sys.argv[1:3])
OUT.mkdir(parents=True, exist_ok=True)
CENTERS, TRUNK, DONE = (int(r["value"]) for r in csv.DictReader((HERE / "ng911_facts.csv").open(encoding="utf-8")))
INK, MUTED, GRID, GREEN = "#0c2a20", "#5b6b64", "#dfe6e2", "#18794e"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'

css = ""
for fam, w, name in [("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
                     ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
                     ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2")]:
    b64 = base64.b64encode((FONTS / name).read_bytes()).decode()
    css += f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{b64}) format("woff2")}}'


def shoot(html, w, h, scale):
    src, png = OUT / "_t.html", OUT / "_t.png"
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.goto(src.resolve().as_uri())
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(png))
        b.close()
    src.unlink()
    im = Image.open(png).convert("RGB")
    png.unlink()
    return im


dots = "<i></i>" * CENTERS
tiles = '<i class="on"></i>' * DONE + "<i></i>" * (TRUNK - DONE)
BASE = f"""{css}*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff;display:flex;flex-direction:column}}
.logo{{display:inline-flex;align-items:flex-end}}
.logo-word{{font-family:"Space Grotesk";font-weight:700;line-height:.86;letter-spacing:-.05em}}
.logo-sub{{font-family:"JetBrains Mono";font-weight:500;line-height:1.5;letter-spacing:.03em}}
.logo-sub b{{font-weight:700;padding:1px 6px}}
.num{{font-family:"Space Grotesk";font-weight:700;line-height:.9;letter-spacing:-.04em}}
.dots,.tiles{{display:flex;flex-wrap:wrap}}
.dots i{{background:{INK};border-radius:50%}}
.tiles i{{border:5px solid {GREEN};border-radius:10px}} .tiles i.on{{background:{GREEN}}}
"""

hero = f"""<!doctype html><meta charset="utf-8"><style>{BASE}
body{{width:1600px;height:900px;padding:64px 72px 40px}}
.two{{display:flex;gap:96px;flex:1}}
.p{{flex:1;border-top:4px solid {INK};padding-top:34px}}
.p.g{{border-color:{GREEN}}}
.num{{font-size:190px}} .g .num{{color:{GREEN}}}
.t{{font-size:33px;line-height:1.3;font-weight:600;margin-top:22px;height:88px}}
.dots{{gap:14px;margin-top:40px;width:640px}} .dots i{{width:44px;height:44px}}
.tiles{{gap:18px;margin-top:40px}} .tiles i{{width:88px;height:88px}}
.k{{font-size:25px;color:{MUTED};margin-top:24px}}
.foot{{display:flex;justify-content:flex-end}}
.logo{{gap:5px}} .logo-word{{font-size:46px}} .cur{{width:11px;height:34px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font-size:14px;margin-top:7px}} .logo-sub em{{color:{GREEN};font-style:normal}} .logo-sub b{{background:{INK};color:#3ddc84}}
</style><div class="two">
<div class="p"><div class="num">{CENTERS}</div><div class="t">call centers in US national parks took 911 calls, directly or by transfer</div><div class="dots">{dots}</div><div class="k">June 2024</div></div>
<div class="p g"><div class="num">{TRUNK}</div><div class="t">park dispatch centers had their own 911 lines</div><div class="tiles">{tiles}</div><div class="k">{DONE} of the {TRUNK} had moved to Next Generation 911, 2023</div></div>
</div><div class="foot"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="cur"></span></div>
<div class="logo-sub"><em>&gt;</em> protected area <b>tech news</b></div></div></div>"""
shoot(hero, 1600, 900, 2).save(OUT / "ng911-park-call-centers.png", optimize=True)

card = f"""<!doctype html><meta charset="utf-8"><style>{BASE}
body{{width:1080px;height:1350px}}
.bar{{background:{INK};border-bottom:6px solid #3ddc84;height:112px;padding:0 56px;display:flex;justify-content:space-between;align-items:center}}
.logo{{gap:5px;color:#fff}} .logo-word{{font-size:46px}} .cur{{width:11px;height:34px;background:#3ddc84;margin-bottom:1px}}
.logo-sub{{font-size:13.5px;color:#fff;margin-top:7px}} .logo-sub em{{color:#3ddc84;font-style:normal}} .logo-sub b{{background:#3ddc84;color:{INK}}}
.site{{font:700 22px/1 "JetBrains Mono";color:#fff;letter-spacing:.04em}}
.body{{flex:1;padding:30px 56px 0;display:flex;flex-direction:column}}
.meta{{font:700 19px/1 "JetBrains Mono";letter-spacing:.12em;color:{GREEN};display:flex;align-items:center;gap:18px}}
.meta i{{width:13px;height:13px;background:#3ddc84}} .meta span{{color:{MUTED};font-weight:500}}
h1{{font:700 57px/1.08 "Space Grotesk";letter-spacing:-.02em;margin-top:22px}}
.big{{background:{INK};color:#fff;margin-top:34px;padding:34px 36px 36px}}
.big .r{{display:flex;align-items:center;gap:32px}} .big .num{{font-size:150px;color:#3ddc84}}
.big .r div+div{{font-size:31px;line-height:1.3;font-weight:600}}
.big .dots{{gap:10px;margin-top:28px}} .big .dots i{{width:32.5px;height:32.5px;background:#3ddc84}}
.two{{display:flex;align-items:center;gap:32px;margin-top:38px}}
.two .num{{font-size:120px;color:{GREEN}}}
.two .x{{font-size:28px;line-height:1.3;font-weight:600}}
.tiles{{gap:10px;margin-top:14px}} .tiles i{{width:46px;height:46px;border-radius:7px;border-width:4px}}
.steps{{display:flex;gap:28px;margin-top:58px}} .steps div{{flex:1;border-top:5px solid {GREEN};padding-top:14px;font-size:22px;line-height:1.35;color:{MUTED}}}
.steps b{{display:block;font:700 36px/1.15 "Space Grotesk";color:{INK};margin-bottom:4px}} .steps .n{{border-top-style:dashed;border-color:{MUTED}}}
.say{{font-size:32px;line-height:1.4;margin-top:54px}} .say b{{background:#e6f4ec;padding:1px 5px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:14px 0 20px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 19px/1 "JetBrains Mono";letter-spacing:.08em;white-space:nowrap}} .cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style><div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="cur"></span></div>
<div class="logo-sub"><em>&gt;</em> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<div class="body"><div class="meta"><i></i>POLICY &amp; PRACTICE<span>DECEMBER 30, 2026</span></div>
<h1>Are US national parks ready for Next Generation 911?</h1>
<div class="big"><div class="r"><div class="num">{CENTERS}</div><div>park call centers took 911 calls, directly or by transfer (June 2024)</div></div><div class="dots">{dots}</div></div>
<div class="two"><div class="num">{TRUNK}</div><div class="x">park dispatch centers had their own 911 lines in a separate 2023 count. {DONE} of them had moved to Next Generation 911.<div class="tiles">{tiles}</div></div></div>
<div class="steps"><div><b>9 Dec</b>passed the House</div><div><b>16 Dec</b>passed the Senate</div><div><b>22 Dec</b>sent to the president</div><div class="n"><b>Next</b>his decision</div></div>
<p class="say">The Making National Parks Safer Act asks for <b>a full assessment within one year</b>. It does not pay for new equipment.</p>
<div class="foot"><div class="cta">READ MORE AT PARKGEO.ORG</div><div class="cred">Sources: H.R. 7031; GAO-24-106783; Emergency<br>Communications Preparedness Center, 2023 report</div></div></div>"""
shoot(card, 1080, 1350, 1).save(OUT / "making-national-parks-safer-act-next-generation-911.jpg", quality=92)
