"""Landscape (16:9) version of the 30% list for social media. Output: PNG via headless Chrome."""
import base64, csv, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CSV, FLAGS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
FONTS = Path(sys.argv[4]) if len(sys.argv) > 4 else Path(__file__).resolve().parent / "fonts"
LOGO = not (len(sys.argv) > 5 and sys.argv[5] == "nologo")   # 5th argument "nologo" leaves the ParkGeo logo out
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
both = [r for r in data
        if float(r["land_pa_oecm_pct"]) >= 30 and float(r["marine_pa_oecm_pct"]) >= 30]
# no marine area recorded at all: total sea area 0, protected sea area 0, land area > 0
nosea = [r for r in data
         if float(r["land_pa_oecm_pct"]) >= 30 and float(r["marine_total_km2"] or 0) == 0
         and float(r["marine_pa_oecm_km2"] or 0) == 0 and float(r["marine_pa_km2"] or 0) == 0
         and float(r["land_total_km2"] or 0) > 0]
for g in (both, nosea):
    g.sort(key=lambda r: -float(r["land_pa_oecm_pct"]))


def font_faces(folder):
    """Embed the logo fonts (Space Grotesk, JetBrains Mono) if the files are in the fonts folder."""
    spec = [("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
            ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
            ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2")]
    css = ""
    for family, weight, name in spec:
        path = Path(folder) / name
        if path.exists():
            b64 = base64.b64encode(path.read_bytes()).decode()
            css += (f'@font-face{{font-family:"{family}";font-weight:{weight};'
                    f'src:url(data:font/woff2;base64,{b64}) format("woff2")}}')
    return css


def flag(iso3):
    data_ = (FLAGS / f"{ISO2[iso3]}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(data_).decode()


def bar(pct, color):
    p = min(float(pct), 100)
    return (f'<div class="b"><div class="track"><div class="fill" style="width:{p}%;background:{color}"></div>'
            f'<div class="ref"></div></div><div class="val">{float(pct):g}%</div></div>')


def row(r, sea=True):
    second = bar(r["marine_pa_oecm_pct"], SEA) if sea else '<div class="b none">해역 없음</div>'
    return (f'<div class="row"><img class="flag" src="{flag(r["iso3"])}" alt="">'
            f'<div class="right"><div class="name">{KO[r["iso3"]]}</div>'
            f'{bar(r["land_pa_oecm_pct"], LAND)}{second}</div></div>')


half = (len(both) + 1) // 2
col1 = "".join(row(r) for r in both[:half])
col2 = "".join(row(r) for r in both[half:])
col3 = "".join(row(r, sea=False) for r in nosea)

BRAND = '''<div class="brand"><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div><div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>''' if LOGO else ""
NOTE_RIGHT = 420 if LOGO else 48
html = f'''<!doctype html><html lang="ko"><meta charset="utf-8"><style>
{font_faces(FONTS)}
*{{box-sizing:border-box;margin:0}}
body{{font-family:"Noto Sans CJK KR",sans-serif;color:{INK};background:#fff;width:1600px;height:900px;
padding:36px 48px 0;position:relative;overflow:hidden}}
h1{{font-size:40px;font-weight:700;line-height:1.25}}
.sub{{font-size:20px;color:{MUTED};margin-top:6px}}
.legend{{position:absolute;right:48px;top:52px;display:flex;gap:22px;font-size:18px;align-items:center}}
.sw{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:7px;vertical-align:-2px}}
.dash{{display:inline-block;width:0;height:18px;border-left:2px dashed {INK};margin-right:7px;vertical-align:-3px}}
.grid{{display:grid;grid-template-columns:1fr 1fr 1fr;column-gap:40px;margin-top:22px}}
.head{{font-size:21px;font-weight:700;border-top:3px solid {INK};padding:10px 0 8px}}
.span2{{grid-column:1 / span 2}}
.row{{display:flex;align-items:center;height:88px;border-top:1px solid {GRID}}}
.flag{{width:68px;height:51px;border:1px solid {GRID};border-radius:4px;flex:none;margin-right:14px}}
.right{{flex:1;min-width:0}}
.name{{font-size:19px;font-weight:700;line-height:1.2;margin-bottom:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.b{{display:flex;align-items:center;height:17px}}
.track{{flex:1;height:10px;position:relative;background:#f1f5f2;border-radius:0 4px 4px 0}}
.fill{{height:100%;border-radius:0 4px 4px 0}}
.ref{{position:absolute;left:30%;top:-3px;bottom:-3px;border-left:2px dashed {INK};opacity:.75}}
.val{{width:70px;text-align:right;font-size:15.5px;font-weight:700;flex:none}}
.none{{font-size:14px;color:{MUTED}}}
.note{{position:absolute;left:48px;right:{NOTE_RIGHT}px;bottom:20px;font-size:14px;color:{MUTED};line-height:1.5}}
.brand{{position:absolute;right:48px;bottom:22px;text-align:left}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}}
.logo-word{{font:700 34px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:8px;height:25px;background:#1e9e62;margin-bottom:1px}}
.logo-sub{{font:500 10.5px/1.5 "JetBrains Mono","Noto Sans CJK KR",monospace;letter-spacing:0.03em;padding-left:2px;margin-top:5px}}
.logo-sub .gt{{color:#18794e}}
.logo-sub b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
</style><body>
<h1>면적 기준 30%를 넘은 국가와 속령</h1>
<div class="sub">보호지역과 OECM의 면적 비율, 전체 247곳 가운데. 2026년 12월 기준</div>
<div class="legend"><span><i class="sw" style="background:{LAND}"></i>육상</span>
<span><i class="sw" style="background:{SEA}"></i>해양</span><span><i class="dash"></i>30% 기준선</span></div>
<div class="grid">
<div class="head span2">육상과 해양 모두 30%를 넘은 {len(both)}곳</div>
<div class="head">해역이 집계되지 않은 곳 가운데 육상 30%를 넘은 {len(nosea)}곳</div>
<div>{col1}</div><div>{col2}</div><div>{col3}</div>
</div>
<div class="note">자료: Protected Planet (UNEP-WCMC, IUCN) WDPCA 2026년 12월판 국가별 페이지 수치를 집계. 면적 비율만 본 것이며 30x30 목표의 다른 요건은 반영하지 않음. 깃발: flag-icons</div>
{BRAND}
</body></html>'''

Path("chart_wide.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1.5)
    pg.goto("file://" + str(Path("chart_wide.html").resolve()))
    pg.screenshot(path=str(OUT))
    b.close()
print(len(both), len(nosea), "->", OUT)
