"""ParkGeo article figures (English, one set for all language editions, logo on every figure).
Usage: python parkgeo_figures_en.py <country csv> <flags dir> <names csv> <fonts dir> <out dir>
Names are the Protected Planet names from the country table. Text inside the figures is kept
to labels, numbers and a short legend; titles and notes go in the article body.
"""
import base64, csv, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CSV, FLAGS, NAMES, FONTS, OUT = (Path(a) for a in sys.argv[1:6])
LAND, SEA, INK, MUTED, GRID = "#18794e", "#1f6fb2", "#0c2a20", "#5b6b64", "#dfe6e2"
LAND_ADD, SEA_ADD = "#5cc08a", "#5aa5e0"
FONT = '"Noto Sans","Noto Sans CJK KR","Segoe UI",Arial,sans-serif'
SRC = "Source: Protected Planet (UNEP-WCMC and IUCN), WDPCA December 2026. Flags: flag-icons."

iso2 = {r["iso3"]: r["iso2"] for r in csv.DictReader(open(NAMES, encoding="utf-8-sig"))}
data = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
for r in data:
    for k, v in r.items():
        if k.endswith(("_km2", "_pct")):
            r[k] = float(v or 0)
    r["dl"] = round(r["land_pa_oecm_pct"] - r["land_pa_pct"], 2)
    r["dm"] = round(r["marine_pa_oecm_pct"] - r["marine_pa_pct"], 2)

both = sorted([r for r in data if r["land_pa_oecm_pct"] >= 30 and r["marine_pa_oecm_pct"] >= 30],
              key=lambda r: -r["land_pa_oecm_pct"])
# no marine area recorded at all: total sea area 0, protected sea area 0, land area > 0
nosea = sorted([r for r in data if r["land_pa_oecm_pct"] >= 30 and r["marine_total_km2"] == 0
                and r["marine_pa_km2"] == 0 and r["marine_pa_oecm_km2"] == 0 and r["land_total_km2"] > 0],
               key=lambda r: -r["land_pa_oecm_pct"])
oecm = sorted([r for r in data if r["dl"] > 0 or r["dm"] > 0], key=lambda r: -max(r["dl"], r["dm"]))


def flag(iso3):
    b = (FLAGS / f"{iso2[iso3]}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(b).decode()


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
BASE_CSS = font_faces() + f'''
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff}}
.legend{{display:flex;gap:24px;font-size:16px;align-items:center;flex-wrap:wrap}}
.sw{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:8px;vertical-align:-2px}}
.dash{{display:inline-block;width:0;height:18px;border-left:2px dashed {INK};margin-right:8px;vertical-align:-3px}}
.flag{{border:1px solid {GRID};border-radius:4px;flex:none}}
.track{{flex:1;position:relative;background:#f1f5f2;border-radius:0 4px 4px 0;display:flex}}
.ref{{position:absolute;left:30%;top:-4px;bottom:-4px;border-left:2px dashed {INK};opacity:.75}}
.none{{font-size:14px;color:{MUTED}}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px}}
.src{{font-size:13.5px;color:{MUTED};line-height:1.5}}
.brand{{flex:none}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
'''


def bar(pct, color, h=None):
    return (f'<div class="b"><div class="track"><div style="width:{min(pct, 100)}%;background:{color};border-radius:0 4px 4px 0"></div>'
            f'<div class="ref"></div></div><span class="val">{pct:g}%</span></div>')


def shot(html, name, width, height, full, scale):
    src = Path(f"_{name}.html")
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
        b.close()
    print(name, "ok")


# ---------- 1. hero, 16:9 ----------
def hrow(r, sea=True):
    second = bar(r["marine_pa_oecm_pct"], SEA) if sea else '<div class="b none">no marine area</div>'
    return (f'<div class="row"><img class="flag" src="{flag(r["iso3"])}" alt=""><div class="right">'
            f'<div class="name">{r["name"]}</div>{bar(r["land_pa_oecm_pct"], LAND)}{second}</div></div>')


half = (len(both) + 1) // 2
html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:900px;padding:34px 48px 0;position:relative;overflow:hidden}}
h1{{font-size:40px;font-weight:700;line-height:1.2}}
.sub{{font-size:20px;color:{MUTED};margin-top:6px}}
.legend{{position:absolute;right:48px;top:50px;font-size:18px}}
.grid{{display:grid;grid-template-columns:1fr 1fr 1fr;column-gap:40px;margin-top:20px}}
.head{{font-size:20px;font-weight:700;border-top:3px solid {INK};padding:10px 0 8px}}
.span2{{grid-column:1 / span 2}}
.row{{display:flex;align-items:center;height:88px;border-top:1px solid {GRID}}}
.flag{{width:68px;height:51px;margin-right:14px}}
.right{{flex:1;min-width:0}}
.name{{font-size:16.5px;font-weight:700;line-height:1.15;margin-bottom:4px}}
.b{{display:flex;align-items:center;height:16px}}
.track{{height:10px}}
.val{{width:70px;text-align:right;font-size:15.5px;font-weight:700;flex:none}}
.foot{{position:absolute;left:48px;right:48px;bottom:20px}}
</style><body>
<h1>Where protection covers more than 30%</h1>
<div class="sub">Share of land and sea in protected and conserved areas, {len(data)} countries and territories</div>
<div class="legend"><span><i class="sw" style="background:{LAND}"></i>Land</span>
<span><i class="sw" style="background:{SEA}"></i>Marine</span><span><i class="dash"></i>30%</span></div>
<div class="grid">
<div class="head span2">Above 30% on both land and sea: {len(both)}</div>
<div class="head">No marine area recorded, land above 30%: {len(nosea)}</div>
<div>{"".join(hrow(r) for r in both[:half])}</div><div>{"".join(hrow(r) for r in both[half:])}</div>
<div>{"".join(hrow(r, False) for r in nosea)}</div></div>
<div class="foot"><div class="src">{SRC}</div>{LOGO}</div>
</body></html>'''
shot(html, "wdpca-30x30-hero", 1600, 900, False, 1.5)

# ---------- 2. both land and sea (13) plus no marine area (6) ----------
def trow(r, sea=True):
    second = bar(r["marine_pa_oecm_pct"], SEA) if sea else '<div class="b none">no marine area</div>'
    return (f'<div class="row"><img class="flag" src="{flag(r["iso3"])}" alt="">'
            f'<div class="who"><div class="name">{r["name"]}</div>'
            f'<div class="meta">{r["iso3"]}, land {int(r["land_total_km2"]):,} km²</div></div>'
            f'<div class="bars">{bar(r["land_pa_oecm_pct"], LAND)}{second}</div></div>')


TALL_CSS = f'''
body{{width:1200px;padding:36px 48px 28px}}
.axis{{margin-left:484px;margin-right:78px;position:relative;height:24px;font-size:14px;color:{MUTED};margin-top:10px}}
.axis span{{position:absolute;transform:translateX(-50%);bottom:2px}}
.row{{display:flex;align-items:center;padding:10px 0;border-top:1px solid {GRID}}}
.flag{{width:64px;height:48px}}
.who{{width:420px;padding:0 16px;flex:none}}
.name{{font-size:18px;font-weight:700;line-height:1.2}}
.meta{{font-size:14px;color:{MUTED};margin-top:3px}}
.bars{{flex:1}}
.b{{display:flex;align-items:center;height:20px;margin:3px 0}}
.track{{height:14px}}
.val{{width:78px;text-align:right;font-size:16px;font-weight:700;flex:none}}
h2{{font-size:20px;font-weight:700;border-top:3px solid {INK};padding:16px 0 12px;margin-top:6px}}
.foot{{border-top:1px solid {GRID};padding-top:16px}}
'''
html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><style>{BASE_CSS}{TALL_CSS}</style><body>
<div class="legend"><span><i class="sw" style="background:{LAND}"></i>Land</span>
<span><i class="sw" style="background:{SEA}"></i>Marine</span><span><i class="dash"></i>30%</span></div>
<div class="axis"><span style="left:0">0</span><span style="left:30%">30</span><span style="left:50%">50</span><span style="left:100%">100%</span></div>
{"".join(trow(r) for r in both)}
<h2>No marine area recorded</h2>
{"".join(trow(r, False) for r in nosea)}
<div class="foot"><div class="src">{SRC}</div>{LOGO}</div>
</body></html>'''
shot(html, "wdpca-30x30-both", 1200, 800, True, 1.5)

# ---------- 3. what OECMs add ----------
def stacked(pa, add, c1, c2, has_area=True):
    if not has_area:
        return '<div class="b none">no marine area</div>'
    gap = '<div style="width:2px;background:#fff"></div>' if add > 0 else ""
    lab = f'{pa:g} → <b>{pa + add:g}%</b>' if add > 0 else f'{pa:g}%'
    plus = (f'<span class="plus"><i class="up" style="border-bottom-color:{c1}"></i>{add:g} pp</span>' if add > 0
            else '<span class="plus"><i class="flat"></i></span>')
    return (f'<div class="b"><div class="track"><div style="width:{min(pa, 100)}%;background:{c1}"></div>{gap}'
            f'<div style="width:{add}%;background:{c2};border-radius:0 4px 4px 0"></div><div class="ref"></div></div>'
            f'<span class="val">{lab}</span>{plus}</div>')


rows = ""
for r in oecm:
    rows += (f'<div class="row"><img class="flag" src="{flag(r["iso3"])}" alt="">'
             f'<span class="name">{r["name"]}</span><div class="bars">'
             f'{stacked(r["land_pa_pct"], r["dl"], LAND, LAND_ADD)}'
             f'{stacked(r["marine_pa_pct"], r["dm"], SEA, SEA_ADD, r["marine_total_km2"] > 0)}</div></div>')
html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1200px;padding:36px 48px 28px}}
.legend{{margin-bottom:12px;gap:20px;font-size:15px}}
.row{{display:flex;align-items:center;padding:8px 0;border-top:1px solid {GRID}}}
.flag{{width:48px;height:36px;margin-right:14px}}
.name{{width:170px;font-size:17px;font-weight:700;flex:none;line-height:1.15}}
.bars{{flex:1}}
.b{{display:flex;align-items:center;height:20px;margin:2px 0}}
.track{{height:13px}}
.val{{width:150px;text-align:right;font-size:15px;flex:none}}
.plus{{width:96px;text-align:right;font-size:15px;font-weight:700;flex:none}}
.up{{display:inline-block;width:0;height:0;border-left:6px solid transparent;border-right:6px solid transparent;border-bottom:10px solid {INK};margin-right:6px;vertical-align:1px}}
.flat{{display:inline-block;width:12px;height:3px;background:#b4c0ba;border-radius:2px;vertical-align:4px}}
.foot{{border-top:1px solid {GRID};padding-top:16px}}
</style><body>
<div class="legend"><span><i class="sw" style="background:{LAND}"></i>Land, protected areas</span>
<span><i class="sw" style="background:{LAND_ADD}"></i>Land, added by OECMs</span>
<span><i class="sw" style="background:{SEA}"></i>Marine, protected areas</span>
<span><i class="sw" style="background:{SEA_ADD}"></i>Marine, added by OECMs</span>
<span><i class="dash"></i>30%</span><span><i class="up"></i>increase</span>
<span><i class="flat" style="margin-right:8px"></i>no change</span></div>
{rows}
<div class="foot"><div class="src">{SRC}</div>{LOGO}</div>
</body></html>'''
shot(html, "wdpca-30x30-oecm", 1200, 800, True, 1.5)
print(len(both), len(nosea), len(oecm))
