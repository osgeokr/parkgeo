"""ParkGeo figures for the Orfeo ToolBox 10.0.0 article (English, logo included).

Usage: python parkgeo_otb_figures.py <fonts dir> <out dir>

Writes two files to <out dir>:
  otb-10-release-summary.jpg             article figure, 1600 x 900 (saved at 2x)
  orfeo-toolbox-10-nisar-pleiades-neo.jpg  Instagram news card, 1080 x 1350

Everything listed comes from the OTB release announcements in otb_releases.csv and
otb_10_changes.csv in this folder. The radar image is NASA/JPL-Caltech image PIA26616
(images/), and the logo is the Orfeo ToolBox project's own (logo/).
"""
import base64, csv, io, sys
from datetime import date
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FONTS, OUT = (Path(a) for a in sys.argv[1:3])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
GREEN, BLUE, AMBER = "#18794e", "#1f6fb2", "#b4610a"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'

rel = {r["version"]: date.fromisoformat(r["date"]) for r in csv.DictReader((HERE / "otb_releases.csv").open(encoding="utf-8"))}
changes = {}
for r in csv.DictReader((HERE / "otb_10_changes.csv").open(encoding="utf-8")):
    changes.setdefault(r["group"], []).append((r["item"], r["note"]))

PREV, RC, NEW = rel["9.1.1"], rel["10.0.0-rc1"], rel["10.0.0"]
gap_days = (NEW - PREV).days
gap_months = (NEW.year - PREV.year) * 12 + NEW.month - PREV.month - (NEW.day < PREV.day)
rc_weeks = round((NEW - RC).days / 7)


def fmt(d):
    return f"{d.day} {d.strftime('%B %Y')}"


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


def jpg_uri(path, width):
    im = Image.open(path).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


NISAR = HERE / "images" / "nisar-mount-desert-island-pia26616.jpg"
OTB_LOGO = "data:image/png;base64," + base64.b64encode((HERE / "logo" / "otb-logo.png").read_bytes()).decode()


def shoot(html, name, w, h, scale):
    src = OUT / f"_{name}.html"
    src.write_text(html, encoding="utf-8")
    png = OUT / f"_{name}.png"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(png))
        b.close()
    src.unlink()
    return png


COLORS = {"New data support": GREEN, "New compression": BLUE, "Breaking for developers": AMBER}
HEADS = {"New data support": "Reads new satellite data", "New compression": "Smaller files",
         "Breaking for developers": "Breaking changes for developers"}

# ---------------------------------------------------------------- article figure
T0, T1 = date(2025, 1, 1), date(2027, 2, 1)


def x(d):
    return (d - T0).days / (T1 - T0).days * 100


groups = ""
for group, items in changes.items():
    lis = "".join(f"<li><b>{i}</b><span>{n}</span></li>" for i, n in items)
    groups += f'<div class="grp" style="--c:{COLORS[group]}"><h2>{HEADS[group]}</h2><ul>{lis}</ul></div>'

ticks = ""
d = T0
while d <= T1:
    if d.month in (1, 7):
        ticks += f'<div class="tick" style="left:{x(d):.3f}%"><span>{d.strftime("%b %Y")}</span></div>'
    d = date(d.year + (d.month == 12), d.month % 12 + 1, 1)

LOGO = ('<div class="brand"><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>'
        '<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>')

hero = f"""<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff;width:1600px;height:900px;padding:26px 44px 22px;display:flex;flex-direction:column}}
h1{{font:700 34px/1.15 {FONT};letter-spacing:-0.01em}}
.sub{{font-size:17px;color:{MUTED};margin-top:5px}}
.top{{border-bottom:2px solid {INK};padding-bottom:12px;display:flex;justify-content:space-between;align-items:flex-end}}
.top img{{height:84px;margin:-8px 4px -2px 0}}
.mid{{display:flex;gap:36px;margin-top:20px}}
.pic{{width:800px;flex:none}}
.pic img{{display:block;width:800px;height:422px}}
.pic p{{font-size:14.5px;line-height:1.45;color:{MUTED};margin-top:8px}}
.pic p b{{color:{INK}}}
.grps{{flex:1;display:flex;flex-direction:column;justify-content:space-between}}
.grp{{border-left:6px solid var(--c);padding-left:18px}}
.grp h2{{font:700 19px/1.2 {FONT};color:var(--c)}}
.grp ul{{list-style:none;padding:0;margin-top:5px}}
.grp li{{display:flex;align-items:baseline;gap:12px;padding:4px 0}}
.grp li b{{font:700 27px/1.15 "Space Grotesk",sans-serif;letter-spacing:-0.01em;white-space:nowrap}}
.grp li span{{font-size:15.5px;color:{MUTED};line-height:1.25}}
.tl{{margin-top:auto;position:relative;height:126px}}
.axis{{position:absolute;left:0;right:0;top:82px;border-top:2px solid {GRID}}}
.tick{{position:absolute;top:82px;height:10px;border-left:1px solid {MUTED}}}
.tick span{{position:absolute;top:13px;left:-28px;font-size:13.5px;color:{MUTED};white-space:nowrap}}
.gap{{position:absolute;top:74px;height:18px;left:{x(PREV):.3f}%;width:{x(NEW) - x(PREV):.3f}%;background:repeating-linear-gradient(90deg,{GRID} 0 8px,#fff 8px 14px)}}
.gap span{{position:absolute;top:-32px;left:0;right:0;text-align:center;font-size:17px;font-weight:600}}
.pt{{position:absolute;top:71px}}
.pt i{{display:block;width:24px;height:24px;border-radius:50%;margin-left:-12px;background:#fff;border:4px solid {MUTED}}}
.pt.new i{{background:{GREEN};border-color:{GREEN}}}
.pt.rc i{{width:16px;height:16px;margin:4px 0 0 -8px;border-width:3px}}
.pt div{{position:absolute;bottom:32px;white-space:nowrap;font-size:14px;color:{MUTED};line-height:1.3}}
.pt div b{{display:block;font-size:18px;color:{INK}}}
.pt.l div{{left:-12px}} .pt.r div{{right:-12px;text-align:right}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:4px;border-top:1px solid {GRID};padding-top:9px}}
.src{{font-size:13.5px;color:{MUTED};line-height:1.5}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div class="top"><div><h1>What changes in Orfeo ToolBox 10.0.0</h1>
<div class="sub">The changes listed in the release announcement of {fmt(NEW)}, and the gap since the previous release.</div></div>
<img src="{OTB_LOGO}" alt=""></div>
<div class="mid">
  <div class="pic"><img src="{jpg_uri(NISAR, 1600)}" alt="">
  <p><b>The kind of data OTB 10 can now read.</b> NISAR L-band radar image of Mount Desert Island, Maine, 21 August 2025. Green is forest; magenta is bare ground and buildings. Image: NASA/JPL-Caltech</p></div>
  <div class="grps">{groups}</div>
</div>
<div class="tl">
  <div class="axis"></div>{ticks}
  <div class="gap"><span>{gap_months} months between stable releases</span></div>
  <div class="pt l" style="left:{x(PREV):.3f}%"><div><b>OTB 9.1.1</b>{fmt(PREV)}</div><i></i></div>
  <div class="pt rc r" style="left:{x(RC):.3f}%"><div><b>10.0.0-rc1</b>{fmt(RC)}</div><i></i></div>
  <div class="pt new l" style="left:{x(NEW):.3f}%"><div><b>OTB 10.0.0</b>{fmt(NEW)}</div><i></i></div>
</div>
<div class="foot"><div class="src">Sources: OTB release announcements (OSGeo, OTB forum), read on 9 December 2026. Logo: Orfeo ToolBox.</div>{LOGO}</div>"""

png = shoot(hero, "hero", 1600, 900, 2)
name = "otb-10-release-summary"
Image.open(png).convert("RGB").save(OUT / f"{name}.jpg", quality=88, optimize=True, progressive=True)
png.unlink()
print(name, "ok")

# ---------------------------------------------------------------- Instagram news card
rows = ""
for group, items in changes.items():
    names = ", ".join(i for i, _ in items)
    rows += (f'<div class="row" style="--c:{COLORS[group]}"><span class="k">{HEADS[group]}</span>'
             f'<span class="v">{names}</span></div>')

card = f"""<!doctype html><meta charset="utf-8"><style>{font_faces()}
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
h1{{font:700 59px/1.07 "Space Grotesk",sans-serif;letter-spacing:-0.02em;margin-top:20px}}
.ver{{margin-top:24px;background:{INK};color:#fff;padding:18px 30px;display:flex;align-items:center;justify-content:space-between}}
.ver .n{{font:700 84px/0.9 "Space Grotesk",sans-serif;letter-spacing:-0.04em;display:flex;align-items:center;gap:22px}}
.ver .n img{{height:92px;background:#fff;border-radius:12px;padding:8px 10px}}
.ver .d{{text-align:right;font-size:22px;line-height:1.4;color:#cfe3d9}}
.ver .d b{{display:block;font:700 26px/1.3 "JetBrains Mono",monospace;color:#3ddc84}}
.pic{{position:relative;height:318px;overflow:hidden}}
.pic img{{display:block;width:968px;height:318px;object-fit:cover;object-position:center top}}
.pic span{{position:absolute;left:0;bottom:0;background:rgba(12,42,32,.86);color:#fff;font-size:15.5px;line-height:1.35;padding:7px 12px}}
.rows{{margin-top:36px}}
.row{{display:flex;flex-direction:column;border-left:8px solid var(--c);padding:5px 0 5px 22px;margin-bottom:30px}}
.row .k{{font-size:25px;font-weight:600;color:var(--c)}}
.row .v{{font:700 46px/1.2 "Space Grotesk",sans-serif;letter-spacing:-0.01em;margin-top:2px}}
.foot{{margin-top:auto;border-top:2px solid {GRID};padding:12px 0 16px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.cta{{font:700 19px/1 "JetBrains Mono",monospace;letter-spacing:0.08em;white-space:nowrap}}
.cred{{font-size:14.5px;line-height:1.4;color:{MUTED};text-align:right}}
</style>
<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>
<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<div class="body">
<div class="meta"><i></i>OPEN-SOURCE TOOLS<span>DECEMBER 9, 2026</span></div>
<h1>Orfeo ToolBox 10 adds NISAR and Pléiades Neo support</h1>
<div class="ver"><div class="n"><img src="{OTB_LOGO}" alt="">10.0.0</div>
  <div class="d"><b>{fmt(NEW).upper()}</b>first stable release in {gap_months} months</div></div>
<div class="pic"><img src="{jpg_uri(NISAR, 1400)}" alt="">
  <span>NISAR radar image, Maine, 21 August 2025. Green is forest.</span></div>
<div class="rows">{rows}</div>
<div class="foot"><div class="cta">READ MORE AT PARKGEO.ORG</div>
<div class="cred">Sources: OTB release announcements (OSGeo, OTB forum)<br>Image: NASA/JPL-Caltech. Logo: Orfeo ToolBox</div></div>
</div>"""

png = shoot(card, "card", 1080, 1350, 1)
Image.open(png).convert("RGB").save(OUT / "orfeo-toolbox-10-nisar-pleiades-neo.jpg", quality=92)
png.unlink()
print("card ok")
