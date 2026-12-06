"""Three more charts from the WDPCA country table:
   1) land >= 30%   2) marine >= 30%   3) what OECMs add.
Usage: python wdpca_30x30_more_charts.py <country csv> <flags dir> <names csv> <out dir>
Korean names: Ministry of Foreign Affairs (ROK) national standard codes, 2026-07;
middle dots replaced with "및".
"""
import base64, csv, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CSV, FLAGS, NAMES, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
LAND, SEA, INK, MUTED, GRID = "#18794e", "#1f6fb2", "#0c2a20", "#5b6b64", "#dfe6e2"
LAND_ADD, SEA_ADD = "#5cc08a", "#5aa5e0"          # lighter step of the same hue = OECM share
FONT = '"Noto Sans CJK KR","Noto Sans KR","Malgun Gothic",sans-serif'

names = {r["iso3"]: r for r in csv.DictReader(open(NAMES, encoding="utf-8-sig"))}
data = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
for r in data:
    for k, v in r.items():
        if k.endswith(("_km2", "_pct")):
            r[k] = float(v or 0)


def flag(iso3):
    b = (FLAGS / f'{names[iso3]["iso2"]}.svg').read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(b).decode()


BASE_CSS = f'''
*{{box-sizing:border-box;margin:0}}
body{{font-family:{FONT};color:{INK};background:#fff;width:1200px;padding:44px 48px 32px}}
h1{{font-size:34px;font-weight:700;line-height:1.3}}
.sub{{font-size:19px;color:{MUTED};margin:10px 0 20px}}
.legend{{display:flex;gap:26px;font-size:16px;margin-bottom:10px;align-items:center;flex-wrap:wrap}}
.sw{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:8px;vertical-align:-2px}}
.dash{{display:inline-block;width:0;height:18px;border-left:2px dashed {INK};margin-right:8px;vertical-align:-3px}}
.flag{{border:1px solid {GRID};border-radius:3px;flex:none}}
.track{{flex:1;position:relative;background:#f1f5f2;border-radius:0 4px 4px 0;display:flex}}
.ref{{position:absolute;left:30%;top:-4px;bottom:-4px;border-left:2px dashed {INK};opacity:.75}}
.note{{border-top:1px solid {GRID};margin-top:0;padding-top:14px;font-size:14px;color:{MUTED};line-height:1.6}}
'''
SOURCE = ("자료: Protected Planet (UNEP-WCMC, IUCN), WDPCA 2026년 12월판 국가별 페이지 수치를 집계. "
          "국문 이름은 외교부 국가표준코드 표기, 깃발은 flag-icons(ISO 3166 코드 기준).")


def shot(html, name):
    src = Path(f"_{name}.html")
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=2)
        pg.goto(src.resolve().as_uri())
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
        b.close()
    print(name, "ok")


# ---------- 1, 2: ranked lists in two columns ----------
def ranked(key, color, title, sub, name, extra_note=""):
    rows = sorted([r for r in data if r[key] >= 30], key=lambda r: -r[key])
    half = (len(rows) + 1) // 2

    def row(i, r):
        p = min(r[key], 100)
        return (f'<div class="row"><span class="rank">{i}</span>'
                f'<img class="flag" src="{flag(r["iso3"])}" alt="">'
                f'<span class="name">{names[r["iso3"]]["name_ko"]}</span>'
                f'<div class="track"><div style="width:{p}%;background:{color};border-radius:0 4px 4px 0"></div>'
                f'<div class="ref"></div></div><span class="val">{r[key]:g}%</span></div>')
    cols = ["".join(row(i + 1, r) for i, r in enumerate(rows[:half])),
            "".join(row(i + 1 + half, r) for i, r in enumerate(rows[half:]))]
    html = f'''<!doctype html><html lang="ko"><meta charset="utf-8"><style>{BASE_CSS}
.grid{{display:grid;grid-template-columns:1fr 1fr;column-gap:44px}}
.row{{display:flex;align-items:center;height:40px;border-top:1px solid {GRID}}}
.rank{{width:26px;font-size:13.5px;color:{MUTED};flex:none}}
.flag{{width:32px;height:24px;margin-right:10px}}
.name{{width:196px;font-size:15.5px;font-weight:700;line-height:1.15;flex:none;padding-right:8px}}
.track{{height:12px}}
.val{{width:64px;text-align:right;font-size:15px;font-weight:700;flex:none}}
</style><body>
<h1>{title.format(n=len(rows))}</h1>
<div class="sub">{sub.format(total=len(data))}</div>
<div class="legend"><span><i class="sw" style="background:{color}"></i>보호지역과 OECM의 면적 비율</span>
<span><i class="dash"></i>30% 기준선</span></div>
<div class="grid"><div>{cols[0]}</div><div>{cols[1]}</div></div>
<div class="note">{SOURCE}<br>면적 비율만 본 것으로, 30x30 목표의 관리 효과성 등 다른 요건은 반영하지 않음.{extra_note}</div>
</body></html>'''
    shot(html, name)
    return rows


land_rows = ranked("land_pa_oecm_pct", LAND, "육상 면적 기준 30%를 넘은 국가와 속령 {n}곳",
                   "육상과 내륙수역, 전체 {total}곳 가운데. 2026년 12월 기준", "wdpca_30x30_land_ko")
sea_rows = ranked("marine_pa_oecm_pct", SEA, "해양 면적 기준 30%를 넘은 국가와 속령 {n}곳",
                  "해양과 연안, 전체 {total}곳 가운데. 2026년 12월 기준", "wdpca_30x30_marine_ko",
                  " 해양 보호 면적이 전체 해역보다 크게 집계된 곳은 100%로 표시.")

# ---------- 3: what OECMs add ----------
for r in data:
    r["dl"] = round(r["land_pa_oecm_pct"] - r["land_pa_pct"], 2)
    r["dm"] = round(r["marine_pa_oecm_pct"] - r["marine_pa_pct"], 2)
oecm = sorted([r for r in data if r["dl"] > 0 or r["dm"] > 0], key=lambda r: -max(r["dl"], r["dm"]))


def stacked(pa, add, c1, c2, has_area=True):
    if not has_area:
        return '<div class="b none">해역 없음</div>'
    gap = '<div style="width:2px;background:#fff"></div>' if add > 0 else ""
    lab = f'{pa:g} → <b>{pa + add:g}%</b>' if add > 0 else f'{pa:g}%'
    plus = (f'<span class="plus"><i class="up" style="border-bottom-color:{c1}"></i>{add:g}%p</span>' if add > 0
            else '<span class="plus"><i class="flat"></i></span>')
    return (f'<div class="b"><div class="track"><div style="width:{min(pa, 100)}%;background:{c1}"></div>{gap}'
            f'<div style="width:{add}%;background:{c2};border-radius:0 4px 4px 0"></div><div class="ref"></div></div>'
            f'<span class="val">{lab}</span>{plus}</div>')


body = ""
for r in oecm:
    body += (f'<div class="row"><img class="flag" src="{flag(r["iso3"])}" alt="">'
             f'<span class="name">{names[r["iso3"]]["name_ko"]}</span><div class="bars">'
             f'{stacked(r["land_pa_pct"], r["dl"], LAND, LAND_ADD)}'
             f'{stacked(r["marine_pa_pct"], r["dm"], SEA, SEA_ADD, r["marine_total_km2"] > 0)}</div></div>')
reported = sum(1 for r in data if r["oecm_reported"] == "yes")
html = f'''<!doctype html><html lang="ko"><meta charset="utf-8"><style>{BASE_CSS}
.row{{display:flex;align-items:center;padding:8px 0;border-top:1px solid {GRID}}}
.flag{{width:48px;height:36px;margin-right:14px}}
.name{{width:170px;font-size:18px;font-weight:700;flex:none}}
.bars{{flex:1}}
.b{{display:flex;align-items:center;height:20px;margin:2px 0}}
.track{{height:13px}}
.val{{width:150px;text-align:right;font-size:15px;flex:none}}
.plus{{width:96px;text-align:right;font-size:15px;font-weight:700;flex:none}}
.none{{font-size:14px;color:{MUTED}}}
.up{{display:inline-block;width:0;height:0;border-left:6px solid transparent;border-right:6px solid transparent;border-bottom:10px solid;margin-right:6px;vertical-align:1px}}
.flat{{display:inline-block;width:12px;height:3px;background:#b4c0ba;border-radius:2px;vertical-align:4px}}
.legend .up{{border-bottom-color:{INK}}}
</style><body>
<h1>OECM이 보호 면적 비율을 높인 국가와 속령 {len(oecm)}곳</h1>
<div class="sub">보호지역만의 비율과 OECM을 더한 비율. OECM 수치가 실린 {reported}곳 가운데 비율이 달라진 곳. 2026년 12월 기준</div>
<div class="legend"><span><i class="sw" style="background:{LAND}"></i>육상 보호지역</span>
<span><i class="sw" style="background:{LAND_ADD}"></i>육상 OECM 추가분</span>
<span><i class="sw" style="background:{SEA}"></i>해양 보호지역</span>
<span><i class="sw" style="background:{SEA_ADD}"></i>해양 OECM 추가분</span>
<span><i class="dash"></i>30% 기준선</span>
<span><i class="up"></i>OECM으로 늘어난 폭</span><span><i class="flat" style="margin-right:8px"></i>변화 없음</span></div>
{body}
<div class="note">{SOURCE}<br>OECM: 보호지역은 아니지만 생물다양성 보전에 효과가 있는 지역(기타 효과적인 지역 기반 보전 수단). 늘어난 폭이 큰 순으로 배열.</div>
</body></html>'''
shot(html, "wdpca_30x30_oecm_ko")
print(len(land_rows), len(sea_rows), len(oecm), reported)
