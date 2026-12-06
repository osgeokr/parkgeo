"""ParkGeo figure: which QGIS version is supported when (English, logo included).

Usage: python parkgeo_qgis_timeline.py <fonts dir> <out dir>

All dates come from the QGIS road map, the QGIS.org blog and the visual changelogs
(see qgis_release_schedule.csv and qgis_ltr_targets.csv in this folder). Dates after
TODAY are plans published by the project and may move.
"""
import base64, sys
from datetime import date
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

FONTS, OUT = (Path(a) for a in sys.argv[1:3])
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#0c2a20", "#5b6b64", "#dfe6e2"
LTR, LATEST = "#18794e", "#1f6fb2"          # long-term release, latest release
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
TODAY = date(2026, 12, 6)
T0, T1 = date(2025, 5, 1), date(2027, 8, 1)  # time axis
SWITCH = date(2027, 3, 26)                  # 4.4.4 enters the long-term repository (road map)

# (label, sub label, start, end, kind); kind: ltr | latest | cand | plan
ROWS = [
    ("QGIS 3.44", "last of the 3.x series", [(date(2025, 6, 20), SWITCH, "ltr", "Long-term release until 26 March 2027")]),
    ("QGIS 4.0", "first release on Qt6", [(date(2026, 3, 6), date(2026, 7, 3), "latest", "Latest release")]),
    ("QGIS 4.2", "was to be long-term", [(date(2026, 7, 3), date(2026, 11, 20), "latest", "Latest release")]),
    ("QGIS 4.4", "released 20 November 2026", [(date(2026, 11, 20), SWITCH, "cand", "Candidate"),
                                               (SWITCH, T1, "planltr", "Long-term (planned)")]),
    ("QGIS 4.6", "planned", [(SWITCH, T1, "plan", "Latest (planned)")]),
]
# announced target dates for the first QGIS 4 long-term release: (target, label)
TARGETS = [
    (date(2026, 2, 15), "February 2026", "plan of April 2025"),
    (date(2026, 10, 15), "October 2026", "plan of October 2025"),
    (date(2027, 3, 5), "5 March 2027", "plan of October 2026"),
    (SWITCH, "26 March 2027", "road map today"),
]
SRC = "Sources: QGIS road map, QGIS.org blog and changelogs, read on 6 December 2026. Later dates are plans and may change."


def x(d):
    return (d - T0).days / (T1 - T0).days * 100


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

# month ticks: quarters labelled
ticks = ""
d = date(T0.year, T0.month, 1)
while d <= T1:
    if d.month in (1, 4, 7, 10):
        lab = d.strftime("%b") + (f" {d.year}" if d.month == 1 or d == date(2025, 7, 1) else "")
        ticks += f'<div class="tick" style="left:{x(d):.3f}%"><span>{lab}</span></div>'
    d = date(d.year + (d.month == 12), d.month % 12 + 1, 1)

rows = ""
for name, sub, bars in ROWS:
    segs = ""
    for s, e, kind, text in bars:
        segs += (f'<div class="bar {kind}" style="left:{x(s):.3f}%;width:{x(e) - x(s):.3f}%">'
                 f'<span>{text}</span></div>')
    rows += f'<div class="row"><div class="rl"><b>{name}</b><span>{sub}</span></div><div class="lane">{segs}</div></div>'

flags = ""
for i, (d, lab, sub) in enumerate(TARGETS):
    last = i == len(TARGETS) - 1
    side = "r" if i >= 2 and not last else ""
    flags += (f'<div class="flag{" now" if last else ""} {side}" style="left:{x(d):.3f}%">'
              f'<i></i><div class="ft{" up" if i == 2 else ""}"><b>{lab}</b><span>{sub}</span></div></div>')

html = f'''<!doctype html><meta charset="utf-8"><style>{font_faces()}
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff;width:1600px;height:900px;padding:30px 44px 26px;display:flex;flex-direction:column}}
h1{{font:700 34px/1.15 {FONT};letter-spacing:-0.01em}}
.sub{{font-size:17px;color:{MUTED};margin-top:5px}}
.top{{border-bottom:2px solid {INK};padding-bottom:14px}}
.chart{{flex:1;position:relative;margin-top:16px;display:flex;flex-direction:column}}
.plot{{position:absolute;left:230px;right:0;top:0;bottom:0}}
.tick{{position:absolute;top:0;bottom:0;border-left:1px solid {GRID}}}
.tick span{{position:absolute;bottom:-2px;left:6px;font-size:13.5px;color:{MUTED};white-space:nowrap}}
.today{{position:absolute;top:186px;bottom:26px;left:{x(TODAY):.3f}%;border-left:2px dashed {INK}}}
.today span{{position:absolute;bottom:-1px;left:7px;font-size:13.5px;font-weight:600;white-space:nowrap;background:#fff;padding:0 4px}}
.targets{{height:132px;position:relative;margin-left:230px}}
.tl{{position:absolute;left:-230px;top:6px;width:210px;font-size:15px;line-height:1.3;color:{MUTED}}}
.tl b{{display:block;color:{INK};font-size:16px}}
.axisline{{position:absolute;left:0;right:0;top:74px;border-top:2px solid {GRID}}}
.flag{{position:absolute;top:66px}}
.flag i{{display:block;width:16px;height:16px;border-radius:50%;background:#fff;border:3px solid {MUTED};margin-left:-8px}}
.flag.now i{{background:{LTR};border-color:{LTR}}}
.ft{{position:absolute;top:22px;left:-8px;white-space:nowrap;font-size:13.5px;line-height:1.3;color:{MUTED}}}
.ft.up{{top:auto;bottom:22px}}
.flag.r .ft{{left:auto;right:-8px;text-align:right}}
.ft b{{display:block;font-size:15.5px;color:{INK}}}
.flag:not(.now) .ft b{{text-decoration:line-through;text-decoration-color:{MUTED};font-weight:600}}
.rows{{flex:1;display:flex;flex-direction:column;justify-content:space-around;padding:6px 0 30px;position:relative}}
.row{{display:flex;align-items:center;height:62px}}
.rl{{width:230px;flex:none;line-height:1.25}}
.rl b{{display:block;font-size:21px}}
.rl span{{font-size:14px;color:{MUTED}}}
.lane{{flex:1;position:relative;height:44px}}
.bar{{position:absolute;top:0;bottom:0;display:flex;align-items:center;padding:0 12px;font-size:15.5px;font-weight:600;color:#fff;white-space:nowrap;overflow:hidden;border-radius:4px}}
.bar.ltr{{background:{LTR}}}
.bar.latest{{background:{LATEST}}}
.bar.cand{{background:repeating-linear-gradient(135deg,{LATEST} 0 9px,#4f93cc 9px 18px)}}
.bar.planltr{{background:#fff;border:2.5px dashed {LTR};color:{LTR};border-radius:0 4px 4px 0}}
.bar.plan{{background:#fff;border:2.5px dashed {LATEST};color:{LATEST}}}
.legend{{display:flex;gap:8px 24px;font-size:15px;align-items:center;flex-wrap:wrap;margin-top:6px}}
.sw{{display:inline-block;width:26px;height:15px;border-radius:3px;margin-right:7px;vertical-align:-2px}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:10px;border-top:1px solid {GRID};padding-top:10px}}
.src{{font-size:13.5px;color:{MUTED};line-height:1.5}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style>
<div class="top"><h1>QGIS 3 stays the long-term release until March 2027</h1>
<div class="sub">Which QGIS version is supported when, and how the date for the first QGIS 4 long-term release has moved.</div></div>
<div class="chart">
  <div class="plot">{ticks}<div class="today"><span>6 Dec 2026</span></div></div>
  <div class="targets"><div class="tl"><b>First QGIS 4 long-term release</b>target dates announced so far</div>
    <div class="axisline"></div>{flags}</div>
  <div class="rows">{rows}</div>
</div>
<div class="legend">
  <span><i class="sw" style="background:{LTR}"></i>Long-term release</span>
  <span><i class="sw" style="background:{LATEST}"></i>Latest release</span>
  <span><i class="sw" style="background:repeating-linear-gradient(135deg,{LATEST} 0 5px,#4f93cc 5px 10px)"></i>Latest release, long-term candidate</span>
  <span><i class="sw" style="background:#fff;border:2px dashed {MUTED}"></i>Planned</span>
</div>
<div class="foot"><div class="src">{SRC}</div>{LOGO}</div>'''

name = "qgis-ltr-timeline"
src = OUT / f"_{name}.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
    pg.goto(src.resolve().as_uri())
    pg.screenshot(path=str(OUT / f"{name}.png"))
    b.close()
src.unlink()
im = Image.open(OUT / f"{name}.png").convert("RGB")
im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(OUT / f"{name}.png", optimize=True)
print(name, "ok")
