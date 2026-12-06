"""Draw the 'both land and sea >= 30%' list with flags. Output: PNG via headless Chrome."""
import base64, csv, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CSV, FLAGS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
# ISO3 -> ISO2 only for the rows drawn (flag files are named by ISO2)
ISO2 = {"HMD": "hm", "ATF": "tf", "UMI": "um", "MTQ": "mq", "GLP": "gp", "SYC": "sc", "PCN": "pn",
        "CXR": "cx", "NCL": "nc", "SHN": "sh", "PAN": "pa", "PLW": "pw", "BES": "bq",
        "ARM": "am", "BOL": "bo", "BTN": "bt", "LUX": "lu", "SVK": "sk", "ZMB": "zm"}
# Korean names: Ministry of Foreign Affairs (ROK) national standard codes, 2026-07 (data.go.kr 15091117); middle dots replaced
KO = {"HMD": "허드 및 맥도널드 제도", "ATF": "프랑스령 남방 및 남극지역", "UMI": "미국령 군소 제도",
      "MTQ": "마르티니크", "GLP": "과들루프", "SYC": "세이셸", "PCN": "핏케언 섬", "CXR": "크리스마스섬",
      "NCL": "뉴 칼레도니아", "SHN": "세인트 헬레나 섬", "PAN": "파나마", "PLW": "팔라우",
      "BES": "보네르섬", "BTN": "부탄", "ZMB": "잠비아", "LUX": "룩셈부르크",
      "ARM": "아르메니아", "SVK": "슬로바키아", "BOL": "볼리비아"}
LAND, SEA, INK, MUTED, GRID = "#18794e", "#1f6fb2", "#0c2a20", "#5b6b64", "#dfe6e2"

data = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
rows = [r for r in data
        if float(r["land_pa_oecm_pct"]) >= 30 and float(r["marine_pa_oecm_pct"]) >= 30]
# no marine area recorded at all: total sea area 0, protected sea area 0, land area > 0
nosea = [r for r in data
         if float(r["land_pa_oecm_pct"]) >= 30 and float(r["marine_total_km2"] or 0) == 0
         and float(r["marine_pa_oecm_km2"] or 0) == 0 and float(r["marine_pa_km2"] or 0) == 0
         and float(r["land_total_km2"] or 0) > 0]
for g in (rows, nosea):
    g.sort(key=lambda r: -float(r["land_pa_oecm_pct"]))
    assert all(r["iso3"] in ISO2 for r in g), [r["iso3"] for r in g if r["iso3"] not in ISO2]


def flag(iso3):
    data = (FLAGS / f"{ISO2[iso3]}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode()


def bar(pct, color):
    p = min(float(pct), 100)
    return (f'<div class="track"><div class="fill" style="width:{p}%;background:{color}"></div>'
            f'<div class="ref"></div></div><div class="val">{float(pct):g}%</div>')


def row(r, sea=True):
    area = f'{int(r["land_total_km2"]):,}'
    second = (f'<div class="b">{bar(r["marine_pa_oecm_pct"], SEA)}</div>' if sea
              else '<div class="b none">해역 없음</div>')
    return f'''<div class="row">
  <img class="flag" src="{flag(r["iso3"])}" alt="">
  <div class="who"><div class="name">{KO[r["iso3"]]}</div><div class="en">{r["name"]}</div><div class="meta">{r["iso3"]}, 육지 {area} km²</div></div>
  <div class="bars"><div class="b">{bar(r["land_pa_oecm_pct"], LAND)}</div>{second}</div>
</div>'''


body = "".join(row(r) for r in rows)
body += f'<h2>해역이 집계되지 않은 곳 가운데 육상 30%를 넘은 {len(nosea)}곳</h2>'
body += "".join(row(r, sea=False) for r in nosea)

html = f'''<!doctype html><html lang="ko"><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
body{{font-family:"Noto Sans CJK KR",sans-serif;color:{INK};background:#fff;width:1200px;padding:44px 48px 36px}}
h1{{font-size:34px;font-weight:700;line-height:1.3}}
.sub{{font-size:19px;color:{MUTED};margin:10px 0 22px}}
.legend{{display:flex;gap:26px;font-size:17px;margin-bottom:6px;align-items:center}}
.sw{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:8px;vertical-align:-2px}}
.dash{{display:inline-block;width:0;height:18px;border-left:2px dashed {INK};margin-right:8px;vertical-align:-3px}}
.axis{{margin-left:484px;margin-right:78px;position:relative;height:24px;font-size:14px;color:{MUTED}}}
.axis span{{position:absolute;transform:translateX(-50%);bottom:2px}}
.row{{display:flex;align-items:center;padding:11px 0;border-top:1px solid {GRID}}}
.flag{{width:64px;height:48px;border:1px solid {GRID};border-radius:4px;flex:none}}
.who{{width:420px;padding:0 16px;flex:none}}
.name{{font-size:19px;font-weight:700;line-height:1.25}}
.en{{font-size:15px;line-height:1.3;margin-top:2px}}
.meta{{font-size:14.5px;color:{MUTED};margin-top:3px}}
.bars{{flex:1}}
.b{{display:flex;align-items:center;height:20px;margin:3px 0}}
.track{{flex:1;height:14px;position:relative;background:#f1f5f2;border-radius:0 4px 4px 0}}
.fill{{height:100%;border-radius:0 4px 4px 0}}
.ref{{position:absolute;left:30%;top:-5px;bottom:-5px;border-left:2px dashed {INK};opacity:.75}}
.val{{width:78px;text-align:right;font-size:16px;font-weight:700;flex:none}}
h2{{font-size:24px;font-weight:700;border-top:3px solid {INK};padding:20px 0 14px;margin-top:6px}}
.none{{font-size:14.5px;color:{MUTED}}}
.note{{border-top:1px solid {GRID};margin-top:0;padding-top:16px;font-size:14.5px;color:{MUTED};line-height:1.6}}
</style><body>
<h1>육상과 해양 모두 면적 기준 30%를 넘은 국가와 속령 {len(rows)}곳</h1>
<div class="sub">보호지역과 OECM의 면적 비율, 전체 247곳 가운데. 2026년 12월 기준</div>
<div class="legend"><span><i class="sw" style="background:{LAND}"></i>육상</span>
<span><i class="sw" style="background:{SEA}"></i>해양</span><span><i class="dash"></i>30% 기준선</span></div>
<div class="axis"><span style="left:0">0</span><span style="left:30%">30</span><span style="left:50%">50</span><span style="left:100%">100%</span></div>
{body}
<div class="note">자료: Protected Planet (UNEP-WCMC, IUCN), WDPCA 2026년 12월판 국가별 페이지 수치를 ParkGeo가 집계. 영문 이름은 Protected Planet 표기, 국문 이름은 외교부 국가표준코드 표기, 깃발은 flag-icons(ISO 3166 코드 기준) 묶음을 그대로 사용.<br>
면적 비율만 본 것으로, 30x30 목표의 관리 효과성 등 다른 요건은 반영하지 않음. 해양 보호 면적이 전체 해역보다 크게 집계된 곳은 100%로 표시.<br>
해역이 집계되지 않은 곳: 전체 해역 면적과 해양 보호 면적이 모두 0이고 육지 면적이 0보다 큰 곳.</div>
</body></html>'''

Path("chart.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=2)
    pg.goto("file://" + str(Path("chart.html").resolve()))
    pg.screenshot(path=str(OUT), full_page=True)
    b.close()
print(len(rows), len(nosea), [r["iso3"] for r in nosea], "->", OUT)
