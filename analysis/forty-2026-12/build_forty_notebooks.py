"""Build Jirisan_ForTy_Analysis.ipynb (plain JSON, no nbformat needed)."""
import json, sys

cells = []


def md(s):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": s.strip("\n")})


def code(s):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": s.strip("\n")})


md(r"""
# ForTy 산림유형 지도로 본 지리산국립공원

Google DeepMind와 Google Research가 WRI, IIASA와 함께 공개한 **ForTy(Forest Typology 2020 v1)** 자료를 지리산국립공원 경계로 잘라, 산림유형의 분포와 면적을 살펴보는 노트북입니다.

**사용 자료**
- ForTy 2020 v1 (10m, 5개 확률 밴드, CC BY 4.0): Figshare `raster_52S.zip`
- 지리산국립공원 경계: Protected Planet(WDPA) Site ID 767

**분석 순서**
1. 공원 경계 불러오기
2. 경계에 걸리는 타일 찾기, 상하 반전 보정, 모자이크
3. 6개 산림유형 분류도 계산
4. 유형별 면적 통계
5. 공원 안과 주변 완충대(0~1km, 1~5km) 비교
6. 분류 확신도와 원시림 가장자리 효과
7. 그림 (Nature, Science 지도 그림 양식 참고, Noto Sans KR)
8. 결과 저장 (GeoTIFF, CSV, PNG, PDF)
""")

md(r"""
## 1. 환경 설정

필요한 패키지는 `rasterio`, `geopandas`, `matplotlib`, `pandas`, `numpy`입니다.
폴더 구조는 다음과 같고, 이 노트북은 `2_Analysis` 폴더 안에서 실행합니다.
- `1_Data/ForTy`: ForTy zip (`raster_52S.zip` 등)
- `1_Data/WDPA`: Protected Planet에서 받은 경계 zip (압축을 풀지 않아도 됨)
- `1_Data/NaturalEarth`: 위치도용 국가 경계 (없으면 자동으로 받음)
- `2_Analysis/results`: 분석 결과 (GeoTIFF, CSV, GPKG)
- `3_Figures`: 그림 (PNG, PDF), `3_Figures/fonts`: Noto Sans KR
""")

code(r"""
import os, glob, zipfile, shutil
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.transform import from_origin
from rasterio.features import rasterize
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch, Rectangle
from matplotlib import font_manager

# 경로 (노트북은 2_Analysis 안에서 실행)
ROOT = Path.cwd().parent if Path.cwd().name == "2_Analysis" else Path.cwd()
DATA_DIR = ROOT / "1_Data"
FORTY_ZIP = DATA_DIR / "ForTy" / "raster_52S.zip"      # 지리산은 UTM 52S 구역
WDPA_DIR = DATA_DIR / "WDPA"                          # Protected Planet 경계 zip
OUT_DIR = ROOT / "2_Analysis" / "results"             # GeoTIFF, CSV, GPKG
FIG_DIR = ROOT / "3_Figures"                          # 그림 PNG, PDF
for _d in (OUT_DIR, FIG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

SITE_ID = 767            # Protected Planet 지리산 Site ID (WDPAID)
CRS_UTM = "EPSG:32652"   # ForTy 52S 구역 좌표계
RES = 10                 # 화소 크기(m)
BUFFERS_KM = [1, 5]      # 주변 완충대

# 그림에 쓰는 공원 이름과 위치도 설정 (Natural Earth ADM0_A3 코드)
PARK_KR, PARK_EN = "지리산국립공원", "Jirisan National Park"
LOC_MAIN = "KOR"                                   # 진하게 칠할 나라
LOC_NEIGHBORS = ["PRK", "JPN", "CHN", "RUS"]       # 연하게 칠할 주변 나라
LOC_EXTENT = ["KOR"]                               # 위치도 범위로 쓸 나라
LOC_RECT, LOC_RECT_BLOG = (0.012, 0.66, 0.2, 0.33), (0.01, 0.70, 0.17, 0.29)

# 글꼴: 노트북 폴더의 fonts 안 Noto Sans KR(OFL)을 등록해서 사용 (설치 불필요)
FONT_DIR = FIG_DIR / "fonts"
for _f in sorted(FONT_DIR.glob("NotoSansKR-*.ttf")):
    font_manager.fontManager.addfont(str(_f))
if any(e.name == "Noto Sans KR" for e in font_manager.fontManager.ttflist):
    mpl.rcParams["font.family"] = "Noto Sans KR"
else:
    print("fonts 폴더에 Noto Sans KR이 없어 기본 글꼴을 씁니다.")
mpl.rcParams["axes.unicode_minus"] = False
mpl.rcParams["figure.dpi"] = 150
print("글꼴:", mpl.rcParams["font.family"])
""")

code(r"""
# ForTy 6개 유형 (밴드 순서 1~5 + 기타 토지)
CLASSES = pd.DataFrame({
    "code": [1, 2, 3, 4, 5, 6],
    "name_kr": ["원시림", "자연재생림", "조림지", "단벌기 인공림", "수목작물, 혼농임업", "기타 토지"],
    "name_en": ["Primary forest", "Naturally regenerating forest", "Planted forest",
                "Plantation forest", "Tree crops and agroforestry", "Other land"],
    # ForTy 논문(Neumann et al., 2026) Fig. 1 범례 색. 기타 토지는 같은 그림의 육지 배경색
    "color": ["#36823c", "#88ca7d", "#4c9ec1", "#e160b6", "#daaf2d", "#eff0f0"],
    # 정의: Neumann et al. (2026) 표 6 "Operational Definition" 번역
    "def_kr": [
        "원시림: 자생 수종이 자연 재생한 숲으로, 인간 활동의 뚜렷한 흔적이 없고 생태 과정이 교란되지 않은 숲 (0.5 ha 초과)",
        "자연재생림: 주로 자연 재생으로 형성된 숲. 2차 회복림, 자생종과 도입종이 섞인 재생림, 맹아림 포함",
        "조림지: 주로 식재나 파종으로 조성되고 벌기령이 40년을 넘는 숲",
        "단벌기 인공림: 일정 간격으로 심어 집약 관리하는 동령 단순림으로, 벌기령이 40년 이하인 숲",
        "수목작물, 혼농임업: 목재 외 상품을 생산하는 농업 플랜테이션(고무, 기름야자, 과수원, 그늘 재배 카카오와 커피 등)",
        "기타 토지: 수목이 없는 토지 이용, 수관 피복 10% 미만의 성긴 수목지, FAO 산림 기준에 들지 않는 토지",
    ],
}).set_index("code")
CLASSES
""")

md(r"""
## 2. 지리산국립공원 경계 불러오기

Protected Planet에서 받은 zip은 보통 안에 zip이 3개 더 들어 있는 이중 압축 구조입니다(`..._shp_0.zip` 등).
아래 함수가 폴더에서 WDPA 파일을 찾아 `data/wdpa`에 풀고, 면(polygon) 레이어에서 Site ID 767만 골라냅니다.
""")

code(r"""
def _extract_nested(zip_path, dest):
    # zip 안의 zip까지 모두 풀기
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(dest)
    for inner in list(Path(dest).rglob("*.zip")):
        sub = inner.with_suffix("")
        if not sub.exists():
            with zipfile.ZipFile(inner) as zf:
                zf.extractall(sub)


def load_wdpa_boundary(base, site_id):
    wdpa_dir = base / "extracted"
    # 1) WDPA zip이 있으면 풀기 (ForTy zip은 제외)
    for z in base.glob("*.zip"):
        if z.name.startswith("raster_"):
            continue
        _extract_nested(z, wdpa_dir / z.stem)
    # 2) 후보 벡터 찾기: 폴더 안 shp, gpkg, gdb
    search_roots = [wdpa_dir] + [p for p in base.iterdir() if p.is_dir() and p != wdpa_dir]
    cands = []
    for root in search_roots:
        if root.exists():
            cands += [p for p in root.rglob("*.shp")]
            cands += [p for p in root.rglob("*.gpkg")]
            cands += [p for p in root.rglob("*.gdb") if p.is_dir()]
    frames = []
    for p in cands:
        if p.suffix == ".shp" and "point" in p.name.lower():
            continue
        if OUT_DIR in p.parents:          # 이전 실행 결과물은 건너뜀
            continue
        layers = [None]
        if p.suffix in (".gdb", ".gpkg"):
            import pyogrio
            try:
                layers = [l[0] for l in pyogrio.list_layers(p) if "point" not in l[0].lower()]
            except Exception:
                continue
        for lyr in layers:
            try:
                g = gpd.read_file(p, layer=lyr) if lyr else gpd.read_file(p)
            except Exception:
                continue
            idcol = next((c for c in ["SITE_ID", "WDPAID", "WDPA_PID", "site_id", "wdpaid"] if c in g.columns), None)
            if idcol is None or g.geom_type.isin(["Point", "MultiPoint"]).all():
                continue
            sel = g[pd.to_numeric(g[idcol], errors="coerce") == site_id]
            if len(sel):
                frames.append(sel.assign(_source=p.name))
    if not frames:
        raise FileNotFoundError(
            "Site ID %d 경계를 찾지 못했습니다. Protected Planet에서 받은 파일을 노트북 폴더에 넣어 주세요." % site_id)
    gdf = pd.concat(frames, ignore_index=True)
    gdf = gdf.drop_duplicates(subset=[c for c in gdf.columns if c not in ("geometry", "_source")])
    return gpd.GeoDataFrame(gdf, geometry="geometry", crs=frames[0].crs)


park_raw = load_wdpa_boundary(WDPA_DIR, SITE_ID)
show_cols = [c for c in ["SITE_ID", "WDPAID", "NAME", "NAME_ENG", "ORIG_NAME", "DESIG", "DESIG_ENG", "IUCN_CAT",
                         "STATUS_YR", "REP_AREA", "GIS_AREA", "GOV_TYPE", "MANG_AUTH", "_source"] if c in park_raw.columns]
park_raw[show_cols]
""")

code(r"""
# UTM 52N(EPSG:32652)으로 변환하고 하나의 도형으로 합치기
park = park_raw.to_crs(CRS_UTM)
park = gpd.GeoDataFrame({"name": ["Jirisan"]}, geometry=[park.union_all()], crs=CRS_UTM)

area_gis_km2 = park.area.iloc[0] / 1e6
rep_area = pd.to_numeric(park_raw.get("REP_AREA", pd.Series([np.nan])), errors="coerce").iloc[0]
print(f"경계 면적(UTM 52N 계산): {area_gis_km2:,.2f} km²")
print(f"WDPA 보고 면적(REP_AREA): {rep_area:,.2f} km²")
print("경계 범위(m):", [round(v) for v in park.total_bounds])
""")

md(r"""
## 3. 타일 선택과 상하 반전 보정

ForTy 타일은 **행 방향 화소 크기가 +10m**로 저장되어 있습니다. 즉 첫 행이 남쪽 끝입니다.
GDAL과 QGIS는 이 정보를 읽어 올바른 위치에 그려 주지만, `rasterio.merge` 같은 함수로 범위를 잘라 붙이면 빈 결과가 나옵니다.
그래서 타일을 읽은 뒤 배열을 위아래로 뒤집어 일반적인 북쪽 기준 격자로 맞춥니다.

zip을 풀지 않고 `/vsizip/` 경로로 필요한 타일만 바로 읽습니다.
""")

code(r"""
ZIP_ABS = str(FORTY_ZIP.resolve()).replace("\\", "/")


def tile_path(name):
    return f"/vsizip/{ZIP_ABS}/{name}"


def tile_index(zip_path):
    rows = []
    with zipfile.ZipFile(zip_path) as zf:
        names = sorted(n for n in zf.namelist() if n.endswith(".tif"))
    for n in names:
        with rasterio.open(tile_path(n)) as s:
            b = s.bounds
            rows.append({"tile": n, "xmin": b.left, "xmax": b.right,
                         "ymin": min(b.bottom, b.top), "ymax": max(b.bottom, b.top),
                         "yres": s.transform.e, "crs": s.crs.to_string()})
    return pd.DataFrame(rows)


tiles = tile_index(FORTY_ZIP)
print("52S 타일 수:", len(tiles), "| 행 방향 화소 크기:", tiles.yres.unique())

# 가장 넓은 완충대까지 포함하는 분석 범위 (10m 격자에 맞춤)
max_buf = max(BUFFERS_KM) * 1000
xmin, ymin, xmax, ymax = park.buffer(max_buf).total_bounds
xmin, ymin = np.floor([xmin / RES, ymin / RES]) * RES
xmax, ymax = np.ceil([xmax / RES, ymax / RES]) * RES

use = tiles[(tiles.xmin < xmax) & (tiles.xmax > xmin) & (tiles.ymin < ymax) & (tiles.ymax > ymin)]
use
""")

code(r"""
def read_tile_northup(name):
    # 타일을 읽어 북쪽 기준 배열과 왼쪽 위 좌표를 돌려줌
    with rasterio.open(tile_path(name)) as s:
        a = s.read()
        T = s.transform
        if T.e > 0:                      # 첫 행이 남쪽이면 상하 반전
            a = a[:, ::-1, :]
            top = T.f + T.e * s.height
        else:
            top = T.f
        return a, T.c, top


W = int((xmax - xmin) / RES)
H = int((ymax - ymin) / RES)
mosaic = np.full((5, H, W), 255, dtype=np.uint8)

for name in use.tile:
    a, left, top = read_tile_northup(name)
    c0 = int(round((left - xmin) / RES))
    r0 = int(round((ymax - top) / RES))
    # 대상 격자와 겹치는 부분만 복사
    rs, re_ = max(r0, 0), min(r0 + a.shape[1], H)
    cs, ce = max(c0, 0), min(c0 + a.shape[2], W)
    if rs < re_ and cs < ce:
        mosaic[:, rs:re_, cs:ce] = a[:, rs - r0:re_ - r0, cs - c0:ce - c0]
    del a

transform = from_origin(xmin, ymax, RES, RES)
print(f"모자이크 크기: {W} x {H} 화소 ({W*RES/1000:.1f} km x {H*RES/1000:.1f} km)")
""")

md(r"""
## 4. 6개 산림유형 분류도 계산

받은 zip에는 분류도가 따로 없고 5개 확률 밴드만 있습니다.
- 각 밴드 값(0~250)을 250으로 나누면 확률
- 기타 토지 = 250 - (5개 밴드 합)
- 6개 중 가장 큰 값을 그 화소의 유형으로 정함(argmax)
- 가장 큰 확률값은 **분류 확신도**로 따로 저장
""")

code(r"""
# 메모리를 아끼려고 uint8 그대로 계산 (값이 250 이하라 uint8로 충분)
valid = (mosaic != 255).all(axis=0)
band_sum = mosaic.sum(axis=0, dtype=np.int16)
print("밴드 합이 250을 넘는 화소:", int((band_sum[valid] > 250).sum()))

prob6 = np.empty((6, H, W), dtype=np.uint8)                  # (6, H, W), 0~250
prob6[:5] = mosaic
prob6[5] = np.clip(250 - band_sum, 0, 250).astype(np.uint8)
prob6[:, ~valid] = 0
del mosaic, band_sum

cls = (prob6.argmax(axis=0) + 1).astype(np.uint8)
cls[~valid] = 0
maxprob = prob6.max(axis=0).astype(np.float32) / 250
maxprob[~valid] = np.nan

print("유효 화소 비율:", f"{valid.mean():.4f}")
""")

md(r"""
## 5. 공원 안과 주변 완충대 구역 만들기

- 1: 공원 안
- 2: 경계 밖 0~1km
- 3: 경계 밖 1~5km

화소 중심이 도형 안에 들어오는 경우를 해당 구역으로 봅니다.
""")

code(r"""
geom_park = park.geometry.iloc[0]
ring1 = park.buffer(BUFFERS_KM[0] * 1000).iloc[0].difference(geom_park)
ring2 = park.buffer(BUFFERS_KM[1] * 1000).iloc[0].difference(park.buffer(BUFFERS_KM[0] * 1000).iloc[0])

ZONES = {1: "공원 안", 2: f"0~{BUFFERS_KM[0]}km 완충대", 3: f"{BUFFERS_KM[0]}~{BUFFERS_KM[1]}km 완충대"}
zone = rasterize([(ring2, 3), (ring1, 2), (geom_park, 1)], out_shape=(H, W),
                 transform=transform, fill=0, dtype="uint8")
inside = (zone == 1) & valid

px_area_ha = RES * RES / 10000
print(f"공원 안 화소: {inside.sum():,}개 = {inside.sum()*px_area_ha/100:,.2f} km² (경계 면적 {area_gis_km2:,.2f} km²)")
print("공원 안 무자료 화소:", int(((zone == 1) & ~valid).sum()))
""")

md(r"""
## 6. 유형별 면적 통계 (공원 안)
화소 1개 = 10m x 10m = 0.01ha 입니다. 분류 면적(화소별 최대 확률 유형)과 함께, 화소별 확률을 모두 더한 **확률 기반 기대 면적**도 계산합니다.
""")

code(r"""
counts = np.bincount(cls[inside], minlength=7)[1:]
stats = CLASSES[["name_kr", "name_en"]].copy()
stats["pixels"] = counts
stats["area_ha"] = counts * px_area_ha
stats["area_km2"] = stats.area_ha / 100
stats["share_pct"] = counts / counts.sum() * 100
stats["expected_km2"] = [prob6[k - 1][inside].sum() / 250 * px_area_ha / 100 for k in CLASSES.index]
stats["mean_conf"] = [np.nanmean(maxprob[inside & (cls == k)]) if counts[k - 1] else np.nan for k in CLASSES.index]

total = stats[["pixels", "area_ha", "area_km2", "share_pct", "expected_km2"]].sum()
stats_out = pd.concat([stats, pd.DataFrame([{"name_kr": "합계", "name_en": "Total", **total.to_dict()}], index=["합계"])])
stats_out.to_csv(OUT_DIR / "Jirisan_ForTy_ClassArea.csv", encoding="utf-8-sig")
stats_out.round({"area_ha": 1, "area_km2": 2, "share_pct": 1, "expected_km2": 2, "mean_conf": 2})
""")

md(r"""
## 7. 공원 안과 주변 완충대 비교
""")

code(r"""
rows = []
for z, zname in ZONES.items():
    m = (zone == z) & valid
    c = np.bincount(cls[m], minlength=7)[1:]
    rows.append(pd.Series(c / c.sum() * 100, index=CLASSES.name_kr, name=zname).to_frame().T
                .assign(area_km2=m.sum() * px_area_ha / 100))
zone_tbl = pd.concat(rows)
zone_tbl.to_csv(OUT_DIR / "Jirisan_ForTy_ZoneComparison.csv", encoding="utf-8-sig")
zone_tbl.round(1)
""")

md(r"""
## 8. 분류 확신도와 원시림 가장자리 효과
- 확신도(최대 확률)가 낮은 화소에서 1순위, 2순위 유형 조합
- 원시림 가장자리로부터의 거리별 평균 확률 (음수는 원시림 밖, 양수는 원시림 안)
""")

code(r"""
from scipy import ndimage

# 공원 범위로 자른 작업 창
r0, c0 = np.where(zone == 1)
rsl = slice(max(r0.min() - 20, 0), min(r0.max() + 20, H))
csl = slice(max(c0.min() - 20, 0), min(c0.max() + 20, W))
ext_park = [(xmin + csl.start * RES) / 1000, (xmin + csl.stop * RES) / 1000,
            (ymax - rsl.stop * RES) / 1000, (ymax - rsl.start * RES) / 1000]
del r0, c0

low = inside & (maxprob < 0.5)
print(f"확신도 0.5 미만 화소: {low.sum()/inside.sum()*100:.2f}% (공원 안)")
order = np.argsort(-prob6[:, low].astype(np.int16), axis=0)[:2] + 1
pairs = pd.Series([f"{CLASSES.name_kr[a]} / {CLASSES.name_kr[b]}" for a, b in order.T]).value_counts(normalize=True) * 100
display(pairs.head(6).round(1).rename("비율(%)").to_frame())

# 원시림 가장자리까지의 부호 있는 거리(m)
cls_c, ins_c = cls[rsl, csl], inside[rsl, csl]
p1_c, p2_c = prob6[0, rsl, csl], prob6[1, rsl, csl]
primary = (cls_c == 1) & valid[rsl, csl]
dist_out = ndimage.distance_transform_edt(~primary).astype(np.float32) * RES
dist_in = ndimage.distance_transform_edt(primary).astype(np.float32) * RES
sdist = np.where(primary, dist_in, -dist_out)
del dist_out, dist_in

edges = np.arange(-300, 501, 10)
sd = sdist[ins_c]
b = np.digitize(sd, edges) - 1
ok = (b >= 0) & (b < len(edges) - 1)
n = np.bincount(b[ok], minlength=len(edges) - 1)
edge_prof = pd.DataFrame({
    "dist_m": (edges[:-1] + edges[1:]) / 2,
    "n": n,
    "p_primary": np.bincount(b[ok], weights=p1_c[ins_c][ok] / 250, minlength=len(edges) - 1) / np.maximum(n, 1),
    "p_natreg": np.bincount(b[ok], weights=p2_c[ins_c][ok] / 250, minlength=len(edges) - 1) / np.maximum(n, 1),
})
edge_prof.to_csv(OUT_DIR / "Jirisan_ForTy_EdgeProfile.csv", index=False, encoding="utf-8-sig")
edge_prof.iloc[[0, 10, 20, 25, 29, 30, 31, 35, 40, 50, 60, 79]].round(3)
""")

md(r"""
## 9. 그림

Nature, Science 계열 학술지의 지도 그림(`references` 폴더)을 참고해 다음 원칙으로 다시 그립니다.

- 크기: 양단 폭 180 mm, 본문 7 pt, 패널 기호 a, b, c (굵게, 소문자)
- 글꼴: Noto Sans KR (PDF에 글꼴 포함)
- 색: ForTy 논문 Fig. 1의 범례 색, 공원 밖은 흰색과 섞어 흐리게
- 범례: 국문과 영문(논문 표기) 병기
- 지도 요소: 얇은 테두리, 흑백 교차 축척 막대, 작은 방위 표시, 위치도 삽입, 반투명 배경의 범례와 색 막대를 지도 안에 배치
- 지도와 통계 그래프를 한 그림의 여러 패널로 묶음
- 저장: PNG(300 dpi)와 PDF(벡터)
""")

code(r"""
MM = 1 / 25.4
INK, MUTED, LIGHT = "#1f1f1f", "#707070", "#d4d4d4"
mpl.rcParams.update({
    "font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7,
    "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5,
    "axes.linewidth": 0.5, "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "xtick.major.pad": 2, "ytick.major.pad": 2,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "savefig.dpi": 300, "savefig.facecolor": "white",
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
})


def panel_label(ax, s, x=0.0, y=1.0, dx=-2, dy=2):
    ax.annotate(s, xy=(x, y), xycoords="axes fraction", xytext=(dx, dy), textcoords="offset points",
                ha="right", va="bottom", fontsize=8.5, fontweight="bold")


def map_frame(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_linewidth(0.5)


def backdrop(ax, x, y, w, h, alpha=0.85):
    ax.add_patch(Rectangle((x, y), w, h, transform=ax.transAxes, facecolor="white", edgecolor="none",
                           alpha=alpha, zorder=5))


def scalebar(ax, x0, y0, segs=(0, 5, 10), h=0.32):
    for i, (a, b) in enumerate(zip(segs[:-1], segs[1:])):
        ax.add_patch(Rectangle((x0 + a, y0), b - a, h, facecolor=INK if i % 2 == 0 else "white",
                               edgecolor=INK, lw=0.4, zorder=7))
    for s in segs[:-1]:
        ax.text(x0 + s, y0 + h + 0.3, f"{s}", ha="center", va="bottom", fontsize=6, zorder=7)
    ax.text(x0 + segs[-1] - 0.35, y0 + h + 0.3, f"{segs[-1]} km", ha="left", va="bottom", fontsize=6, zorder=7)


def north_arrow(ax, x=0.965, y=0.955, size=0.06):
    ax.annotate("", xy=(x, y), xytext=(x, y - size), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.45", lw=0.7, color=INK), zorder=7)
    ax.text(x, y - size - 0.012, "N", transform=ax.transAxes, ha="center", va="top", fontsize=6.5,
            fontweight="bold", zorder=7)


def outline(ax, geom, **kw):
    # 경계선을 km 좌표로 그림
    bnd = geom.boundary
    for ln in getattr(bnd, "geoms", [bnd]):
        x, y = ln.xy
        ax.plot(np.asarray(x) / 1000, np.asarray(y) / 1000, **kw)


def inset_cbar(ax, im, label, rect=(0.60, 0.075, 0.33, 0.03), ticks=(0, 0.5, 1)):
    x, y, w, h = rect
    backdrop(ax, x - 0.04, y - 0.07, w + 0.075, h + 0.155, alpha=0.93)
    cax = ax.inset_axes(rect)
    cax.set_zorder(8)
    cb = plt.colorbar(im, cax=cax, orientation="horizontal", ticks=ticks)
    cb.outline.set_linewidth(0.4)
    cax.tick_params(labelsize=5.5, length=1.5, width=0.4, pad=1)
    cax.set_title(label, fontsize=6, pad=2.5, loc="left")
    return cb


def save(fig, stem):
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.02)


# 위치도용 국가 경계 (Natural Earth 1:10m, 공공 영역). 없으면 GitHub에서 받음
NE_DIR = DATA_DIR / "NaturalEarth"
NE_SHP = NE_DIR / "ne_10m_admin_0_countries.shp"
if not NE_SHP.exists():
    import urllib.request
    NE_DIR.mkdir(parents=True, exist_ok=True)
    base_url = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/10m_cultural/ne_10m_admin_0_countries"
    try:
        for ext in ["shp", "shx", "dbf", "prj", "cpg"]:
            urllib.request.urlretrieve(f"{base_url}.{ext}", NE_DIR / f"ne_10m_admin_0_countries.{ext}")
    except Exception as e:
        print("Natural Earth 내려받기 실패, 위치도 없이 그립니다:", e)
world = gpd.read_file(NE_SHP) if NE_SHP.exists() else None

# 표시용 RGBA (공원 밖은 흰색과 섞어 흐리게). 통계는 10m 원자료로 계산함
STEP = max(1, int(np.ceil(W / 1600)))
lut = np.zeros((7, 4))
for k in CLASSES.index:
    lut[k, :3] = mpl.colors.to_rgb(CLASSES.color[k]); lut[k, 3] = 1
cls_s, zone_s = cls[::STEP, ::STEP], zone[::STEP, ::STEP]
rgba = lut[cls_s]
outside = zone_s > 1
rgba[outside, :3] = rgba[outside, :3] * 0.42 + 0.58
rgba[zone_s == 0] = 0
extent_km = [xmin / 1000, xmax / 1000, ymin / 1000, ymax / 1000]
buf5 = park.buffer(BUFFERS_KM[1] * 1000).iloc[0]
print("표시용 솎기 간격:", STEP, "화소")
""")

md(r"""
### 그림 1. 산림유형 분류도와 구성

그림 1(논문용 가로 배치)과 블로그용 그림(세로 배치)이 같은 그리기 함수를 함께 씁니다.
범례는 국문과 영문(논문 Fig. 1 표기)을 병기하고, 공원을 가리지 않도록 지도 아래 띠로 둡니다.
""")

code(r"""
def legend_strip(axl, keys, extra, ncol=4, fs=6.2, col_x=None):
    # 지도 아래 띠 범례: 국문(위)과 영문(아래, 회색)을 칸마다 병기
    axl.set_axis_off()
    fig = axl.figure
    pos = axl.get_position()
    wpt = pos.width * fig.get_figwidth() * 72
    hpt = pos.height * fig.get_figheight() * 72
    X, Y = 1 / wpt, 1 / hpt
    en_fs, sw, sh = fs - 0.9, 9, 6.5
    kw = dict(transform=axl.transAxes, va="center", ha="left")
    y = 1 - (fs / 2 + 1) * Y
    t = axl.text(0, y, "ForTy 2020 산림유형", fontsize=fs, fontweight="bold", **kw)
    w = t.get_window_extent(renderer=fig.canvas.get_renderer()).width / (wpt * fig.dpi / 72)
    axl.text(w + 5 * X, y, "Forest Typology", fontsize=en_fs, color=MUTED, **kw)
    y -= (fs / 2 + 5) * Y
    row = (fs + en_fs + 5) * Y
    items = [("patch", k) for k in keys] + [("line", e) for e in extra]
    for i, (kind, it) in enumerate(items):
        r, c = divmod(i, ncol)
        xc = col_x[c] if col_x else c / ncol
        yc = y - r * row - row / 2
        if kind == "patch":
            axl.add_patch(Rectangle((xc, yc - sh * Y / 2), sw * X, sh * Y, transform=axl.transAxes,
                                    facecolor=CLASSES.color[it], edgecolor="#b5b5b5" if it == 6 else "none", lw=0.3))
            ko, en = CLASSES.name_kr[it], CLASSES.name_en[it]
        else:
            ls, color, lw, ko, en = it
            axl.plot([xc, xc + sw * X], [yc, yc], transform=axl.transAxes, color=color, lw=lw, ls=ls)
        axl.text(xc + (sw + 4) * X, yc + en_fs * 0.55 * Y, ko, fontsize=fs, **kw)
        axl.text(xc + (sw + 4) * X, yc - fs * 0.6 * Y, en, fontsize=en_fs, color=MUTED, **kw)


LEGEND_KEYS = [k for k in CLASSES.index if (zone_tbl[CLASSES.name_kr[k]] > 0.05).any()]
LEGEND_LINES = [("-", INK, 0.6, "국립공원 경계", "National park boundary"),
                ((0, (3, 2)), MUTED, 0.4, f"{BUFFERS_KM[1]} km 완충대", f"{BUFFERS_KM[1]} km buffer")]

# 그림 아래 주석 (원시림 정의, 확률 기반 기대 면적)
NOTE_EXPECTED = "확률 기반 기대 면적: 화소별 유형 확률(0~1)에 화소 면적을 곱해 더한 값. 막대는 화소마다 확률이 가장 높은 유형 하나로 센 면적."


def add_notes(fig, x, y, lines, fs=6, indent=0.03):
    # "주" 표시와 함께 여러 줄 주석을 씀 (lines는 줄 단위 문자열 목록)
    fig.text(x, y, "주", fontsize=fs, fontweight="bold", ha="left", va="top")
    fig.text(x + indent, y, "\n".join(lines), fontsize=fs, color="#4a4a4a", ha="left", va="top", linespacing=1.45)


def draw_classmap(ax, inset_rect=LOC_RECT, bar_y=1.6, label_fs=8):
    ax.imshow(rgba, extent=extent_km, interpolation="nearest", zorder=1)
    outline(ax, buf5, color=MUTED, lw=0.4, ls=(0, (3, 2)), zorder=3)
    outline(ax, geom_park, color=INK, lw=0.6, zorder=4)
    ax.set_xlim(extent_km[:2]); ax.set_ylim(extent_km[2:])
    map_frame(ax)
    scalebar(ax, extent_km[0] + 2.0, extent_km[2] + bar_y)
    north_arrow(ax)
    # 공원 이름 (공원 안 진한 녹색 위에 흰 글씨)
    import matplotlib.patheffects as pe
    lp = geom_park.centroid if geom_park.contains(geom_park.centroid) else geom_park.representative_point()
    halo = [pe.withStroke(linewidth=1.6, foreground="#1d4a21")]
    ax.text(lp.x / 1000, lp.y / 1000 + 0.45, PARK_KR, fontsize=label_fs, fontweight="bold", color="white",
            ha="center", va="bottom", zorder=8, path_effects=halo)
    ax.text(lp.x / 1000, lp.y / 1000 + 0.15, PARK_EN, fontsize=label_fs - 1.8, color="white",
            ha="center", va="top", zorder=8, path_effects=halo)
    if world is not None:
        axi = ax.inset_axes(list(inset_rect))
        kor = world[world.ADM0_A3 == LOC_MAIN].to_crs(CRS_UTM)
        nbr = world[world.ADM0_A3.isin(LOC_NEIGHBORS)].to_crs(CRS_UTM)
        kx0, ky0, kx1, ky1 = world[world.ADM0_A3.isin(LOC_EXTENT)].to_crs(CRS_UTM).total_bounds
        nbr.plot(ax=axi, color="#ececec", lw=0)
        kor.plot(ax=axi, color="#bdbdbd", lw=0)
        axi.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin, facecolor="none", edgecolor="#c62828", lw=0.8))
        axi.set_xlim(kx0 - 30e3, kx1 + 20e3); axi.set_ylim(ky0 - 20e3, ky1 + 20e3)
        axi.set_facecolor("#f7f9fb")
        map_frame(axi)
        for sp in axi.spines.values():
            sp.set_linewidth(0.4)


def draw_zone_bars(ax, fs=6):
    zt = zone_tbl
    ylabels = [f"공원 안\n{zt.area_km2.iloc[0]:.0f} km²", f"0~{BUFFERS_KM[0]} km\n{zt.area_km2.iloc[1]:.0f} km²",
               f"{BUFFERS_KM[0]}~{BUFFERS_KM[1]} km\n{zt.area_km2.iloc[2]:.0f} km²"]
    left = np.zeros(len(zt))
    ypos = np.arange(len(zt))[::-1]
    for k in CLASSES.index:
        v = zt[CLASSES.name_kr[k]].values
        ax.barh(ypos, v, left=left, height=0.66, color=CLASSES.color[k],
                edgecolor="#c4c4c4" if k == 6 else "white", lw=0.4 if k != 6 else 0.3)
        for y, l, w in zip(ypos, left, v):
            if w >= 7:
                ax.text(l + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=fs,
                        color="white" if k in (1, 3, 4) else INK)
        left += v
    ax.set_yticks(ypos, ylabels)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("구성비 (%)")
    ax.set_title("경계 안팎의 유형 구성", loc="left", pad=4, fontweight="medium")


def draw_area_bars(ax, fs=6):
    st = stats[stats.area_km2 >= 0.5].sort_values("area_km2")   # 0.5 km² 미만 유형은 생략
    y = np.arange(len(st))
    ax.barh(y, st.area_km2, height=0.62, color=st.index.map(CLASSES.color),
            edgecolor=["#c4c4c4" if k == 6 else "none" for k in st.index], lw=0.3)
    ax.scatter(st.expected_km2, y, marker="|", s=55, lw=1.0, color=INK, zorder=3, label="확률 기반 기대 면적")
    for yi, (a, p) in zip(y, zip(st.area_km2, st.share_pct)):
        ax.text(a + 6, yi, f"{a:,.1f} ({p:.1f}%)", va="center", fontsize=fs)
    ax.set_yticks(y, st.name_kr)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, st.area_km2.max() * 1.42)
    ax.set_xlabel("면적 (km²)")
    ax.set_title("공원 안 유형별 면적", loc="left", pad=4, fontweight="medium")
    ax.legend(loc="lower right", fontsize=fs - 0.2, handletextpad=0.2, borderaxespad=0.2)


SOURCE_NOTE = "자료: ForTy 2020 v1 (Neumann et al., 2026, CC BY 4.0), WDPA (2026년 10월판). 유형 정의는 같은 논문 표 6을 번역"
# 주석: 범례에 나온 유형의 공식 정의 한 줄씩 + 확률 기반 기대 면적
NOTE_LINES = [CLASSES.def_kr[k] for k in LEGEND_KEYS] + [NOTE_EXPECTED]
EXTRA_P = (len(NOTE_LINES) - 2) * 2.9     # 논문용 그림에 늘어나는 높이(mm)
EXTRA_B = (len(NOTE_LINES) - 2) * 3.3     # 블로그용 그림에 늘어나는 높이(mm)

# 논문용 그림 1 (180 mm 가로 배치)
# 지도 비율에 맞춰 그림 높이를 정함 (mm 단위로 배치)
ASPECT = (extent_km[3] - extent_km[2]) / (extent_km[1] - extent_km[0])
map_h = 0.645 * 180 * ASPECT
H_mm = map_h + 32.5 + EXTRA_P
f = lambda mm: mm / H_mm
fig = plt.figure(figsize=(180 * MM, H_mm * MM))
axm = fig.add_axes([0.0, f(32.5 + EXTRA_P), 0.645, f(map_h)])
axl = fig.add_axes([0.005, f(14.9 + EXTRA_P), 0.64, f(16.5)])
axb = fig.add_axes([0.725, f(H_mm - 40.3), 0.265, f(31.0)])
axc = fig.add_axes([0.725, f(25.4 + EXTRA_P), 0.265, f(41.5 + (map_h - 91.5))])
draw_classmap(axm)
legend_strip(axl, LEGEND_KEYS, LEGEND_LINES, ncol=4, fs=6, col_x=[0, 0.24, 0.535, 0.765])
draw_zone_bars(axb)
draw_area_bars(axc)
panel_label(axm, "a", dx=-1)
panel_label(axb, "b", x=0, dx=-34)
panel_label(axc, "c", x=0, dx=-34)
add_notes(fig, 0.005, f(10.5 + EXTRA_P), NOTE_LINES, fs=5.6, indent=0.017)
fig.text(0.005, 0.0, SOURCE_NOTE, fontsize=5.5, color=MUTED, ha="left", va="bottom")
save(fig, "Jirisan_ForTy_Fig1_ClassMap")
plt.show()
""")

md(r"""
### 블로그용 그림 (세로 배치)

티스토리 본문 폭과 휴대폰 화면에서 읽기 쉽게 지도를 본문 폭에 맞춰 키우고, 막대그래프 두 개를 지도 아래에 나란히 놓습니다.
""")

code(r"""
with mpl.rc_context({"font.size": 7.5, "axes.labelsize": 7.5, "axes.titlesize": 7.5,
                     "xtick.labelsize": 7, "ytick.labelsize": 7}):
    map_h = 160 * ASPECT
    H_mm = map_h + 92.6 + EXTRA_B
    f = lambda mm: mm / H_mm
    fig = plt.figure(figsize=(160 * MM, H_mm * MM))
    axm = fig.add_axes([0.0, f(91.6 + EXTRA_B), 1.0, f(map_h)])
    axl = fig.add_axes([0.01, f(72.7 + EXTRA_B), 0.98, f(16.24)])
    axb = fig.add_axes([0.125, f(26.5 + EXTRA_B), 0.335, f(36.3)])
    axc = fig.add_axes([0.655, f(26.5 + EXTRA_B), 0.335, f(36.3)])
    draw_classmap(axm, inset_rect=LOC_RECT_BLOG, bar_y=1.3, label_fs=10)
    legend_strip(axl, LEGEND_KEYS, LEGEND_LINES, ncol=4, fs=6.8)
    draw_zone_bars(axb, fs=6.5)
    draw_area_bars(axc, fs=6.5)
    panel_label(axm, "a", x=0, dx=8)
    panel_label(axb, "b", x=0, dx=-40)
    panel_label(axc, "c", x=0, dx=-48)
    add_notes(fig, 0.01, f(12.5 + EXTRA_B), NOTE_LINES, fs=6.4, indent=0.03)
    fig.text(0.995, 0.0, SOURCE_NOTE, fontsize=6, color=MUTED, ha="right", va="bottom")
    fig.savefig(FIG_DIR / "Jirisan_ForTy_Blog_Figure.png", dpi=250, bbox_inches="tight", pad_inches=0.04)
    plt.show()
""")

md(r"""
### 그림 2. 유형별 확률 지도 (공원 안)
""")

code(r"""
PSTEP = max(1, int(np.ceil((csl.stop - csl.start) / 1100)))
zone_p = zone[rsl, csl][::PSTEP, ::PSTEP]
show = sorted(stats.sort_values("area_km2", ascending=False).index[:4])   # 공원 안 면적 상위 4개 유형

fig, axes = plt.subplots(2, 2, figsize=(180 * MM, 132 * MM), gridspec_kw=dict(wspace=0.04, hspace=0.11))
for ax, k, lab in zip(axes.ravel(), show, "abcd"):
    p = prob6[k - 1, rsl, csl][::PSTEP, ::PSTEP] / 250
    p = np.ma.masked_where(zone_p != 1, p)
    top = CLASSES.color[k] if k != 6 else "#5f5a52"
    cm = mpl.colors.LinearSegmentedColormap.from_list(f"c{k}", ["#f6f5f1", top])
    cm.set_bad("white")
    im = ax.imshow(p, cmap=cm, vmin=0, vmax=1, extent=ext_park, interpolation="nearest")
    outline(ax, geom_park, color=INK, lw=0.45)
    ax.set_xlim(ext_park[:2]); ax.set_ylim(ext_park[2:])
    map_frame(ax)
    panel_label(ax, lab, dx=-1)
    mean_p = float(p.mean())
    ax.text(0.02, 0.97, f"{CLASSES.name_kr[k]}", transform=ax.transAxes, ha="left", va="top",
            fontsize=7.5, fontweight="bold", zorder=9)
    ax.text(0.02, 0.905, f"평균 확률 {mean_p:.2f}", transform=ax.transAxes, ha="left", va="top",
            fontsize=6, color=MUTED, zorder=9)
    inset_cbar(ax, im, "확률")
    if lab == "c":
        scalebar(ax, ext_park[0] + 1.5, ext_park[2] + 1.3)
axes[0, 1].annotate("", xy=(0.975, 0.97), xytext=(0.975, 0.90), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.45", lw=0.7, color=INK))
axes[0, 1].text(0.975, 0.885, "N", transform=axes[0, 1].transAxes, ha="center", va="top", fontsize=6.5, fontweight="bold")
save(fig, "Jirisan_ForTy_Fig2_Probability")
plt.show()

for k in [4, 5]:
    print(f"{CLASSES.name_kr[k]}: 공원 안 평균 확률 {prob6[k-1][inside].mean()/250:.4f}, 최대 {prob6[k-1][inside].max()/250:.2f}")
""")

md(r"""
### 그림 3. 분류 확신도와 원시림 가장자리 효과
""")

code(r"""
fig = plt.figure(figsize=(180 * MM, 74 * MM))
axa = fig.add_axes([0.0, 0.0, 0.53, 1.0])
axp = fig.add_axes([0.625, 0.17, 0.355, 0.72])

mp = np.ma.masked_where(zone_p != 1, maxprob[rsl, csl][::PSTEP, ::PSTEP])
cm = mpl.colormaps["magma"].copy(); cm.set_bad("white")
im = axa.imshow(mp, cmap=cm, vmin=0.4, vmax=1, extent=ext_park, interpolation="nearest")
outline(axa, geom_park, color=INK, lw=0.45)
axa.set_xlim(ext_park[:2]); axa.set_ylim(ext_park[2:])
map_frame(axa)
panel_label(axa, "a", dx=-1)
inset_cbar(axa, im, "분류 확신도 (최대 확률)", ticks=(0.4, 0.7, 1.0))
scalebar(axa, ext_park[0] + 1.5, ext_park[2] + 1.3)
north_arrow(axa)

ep = edge_prof[edge_prof.n > 200]
axp.axvspan(ep.dist_m.min() - 5, 0, color="#f3f3f3", lw=0, zorder=0)
axp.plot(ep.dist_m, ep.p_primary, color=CLASSES.color[1], lw=1.3, label="원시림 확률")
axp.plot(ep.dist_m, ep.p_natreg, color="#6aa85f", lw=1.3, ls=(0, (4, 1.5)), label="자연재생림 확률")
axp.axvline(0, color=INK, lw=0.5)
axp.axhline(0.5, color=LIGHT, lw=0.5, ls=":")
axp.text(-12, 1.02, "원시림 밖", ha="right", va="bottom", fontsize=6, color=MUTED)
axp.text(12, 1.02, "원시림 안", ha="left", va="bottom", fontsize=6, color=MUTED)
axp.set_xlim(ep.dist_m.min() - 5, ep.dist_m.max() + 5)
axp.set_ylim(0, 1.08)
axp.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
axp.set_xlabel("원시림 가장자리로부터의 거리 (m)")
axp.set_ylabel("평균 확률")
axp.legend(loc="center right", bbox_to_anchor=(0.99, 0.30), fontsize=6, handlelength=2.2)
axp.set_title("가장자리에서 원시림 확률이 낮아짐", loc="left", pad=10, fontweight="medium")
panel_label(axp, "b", x=0, dx=-22, dy=10)
save(fig, "Jirisan_ForTy_Fig3_Confidence")
plt.show()
""")

md(r"""
## 10. 결과 저장
- `2_Analysis/results/Jirisan_ForTy_Class.tif`: 공원 경계와 5km 완충대 범위 분류도(값 1~6, 0은 무자료), QGIS용 색상표 포함
- `2_Analysis/results/Jirisan_ForTy_MaxProb.tif`: 분류 확신도
- `2_Analysis/results/Jirisan_Boundary_WDPA767.gpkg`: UTM 52N 공원 경계와 완충대
- `3_Figures/Jirisan_ForTy_Fig1~3_*.png, .pdf`: 그림
- `3_Figures/Jirisan_ForTy_Blog_Figure.png`: 블로그용 그림
""")

code(r"""
profile = dict(driver="GTiff", height=H, width=W, count=1, crs=CRS_UTM, transform=transform,
               compress="deflate", tiled=True, blockxsize=512, blockysize=512)

# GeoTIFF도 임시 폴더에 쓴 뒤 복사 (기존 파일을 지우지 않고 덮어씀)
import tempfile
TMP = Path(tempfile.mkdtemp())
with rasterio.open(TMP / "Jirisan_ForTy_Class.tif", "w", dtype="uint8", nodata=0, **profile) as dst:
    dst.write(np.where(zone > 0, cls, 0).astype("uint8"), 1)
    cmap_dict = {0: (255, 255, 255, 0)}
    for k in CLASSES.index:
        h = CLASSES.color[k].lstrip("#")
        cmap_dict[k] = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    dst.write_colormap(1, cmap_dict)
    dst.update_tags(1, **{f"class_{k}": CLASSES.name_en[k] for k in CLASSES.index})

with rasterio.open(TMP / "Jirisan_ForTy_MaxProb.tif", "w", dtype="float32", nodata=np.nan, **profile) as dst:
    dst.write(np.where(zone > 0, maxprob, np.nan).astype("float32"), 1)
for name in ["Jirisan_ForTy_Class.tif", "Jirisan_ForTy_MaxProb.tif"]:
    shutil.copyfile(TMP / name, OUT_DIR / name)
shutil.rmtree(TMP, ignore_errors=True)

zones_gdf = gpd.GeoDataFrame({"zone": list(ZONES.values())}, geometry=[geom_park, ring1, ring2], crs=CRS_UTM)
# GPKG도 임시 폴더에 쓴 뒤 복사 (동기화 폴더나 네트워크 드라이브의 SQLite 잠금 문제 방지)
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td) / "Jirisan_Boundary_WDPA767.gpkg"
    zones_gdf.to_file(tmp, driver="GPKG")
    shutil.copyfile(tmp, OUT_DIR / tmp.name)
sorted(p.name for p in OUT_DIR.iterdir())
""")

md(r"""
## 참고 자료
- Neumann, M. et al. (2026). Global forest typology at 10-meter resolution for forest and land-use monitoring. *Scientific Data* 13, 1434. https://doi.org/10.1038/s41597-026-08299-5
- Figshare 데이터셋: https://plus.figshare.com/articles/dataset/_i_Forest_Typology_2020_v1_i_/32288616
- Protected Planet, Jirisan (Site ID 767): https://www.protectedplanet.net/767
- Natural Earth 1:10m Admin 0 Countries (공공 영역): https://www.naturalearthdata.com
- Noto Sans KR (SIL Open Font License): https://fonts.google.com/noto/specimen/Noto+Sans+KR
- 블로그 글: https://foss4g.tistory.com/2145

**그림 양식 참고 (`references` 폴더)**
- Neumann et al. (2026) *Scientific Data*, Fig. 1, 2 (ForTy 범례 색, 지역 확대 지도, 위치도)
- Lang et al. (2023) *Nature Ecology & Evolution*, Fig. 2, 4 (지도 안 색 막대, 흑백 축척 막대, 지도와 그래프 결합)
- Grantham et al. (2020) *Nature Communications*, Fig. 2, 4 (누적 막대 구성비)
- Reiner et al. (2023) *Nature Communications*, Fig. 3 (패널 구성, 누적 막대)
- Lesiv et al. (2022) *Scientific Data*, Fig. 2, 3 (산림 경영 유형 지도)
- Potapov et al. (2017) *Science Advances*, Fig. 1, 6 (원시림 경관 지도)
""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                    "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
for i, c in enumerate(nb["cells"]):
    c["id"] = f"c{i:02d}"
    c["source"] = c["source"].splitlines(keepends=True)
text = json.dumps(nb, ensure_ascii=False, indent=1)
open(sys.argv[1], "w", encoding="utf-8").write(text)
print("cells:", len(cells))

# 바예누에보국립공원(도미니카공화국) 판: 설정값만 바꿔 만듦
VN = [
    ("raster_52S.zip", "raster_19Q.zip"),
    ("지리산은 UTM 52S 구역", "바예누에보는 UTM 19Q 구역"),
    ("SITE_ID = 767            # Protected Planet 지리산 Site ID (WDPAID)",
     "SITE_ID = 478142         # Protected Planet 바예누에보 Site ID (WDPAID)"),
    ("EPSG:32652", "EPSG:32619"), ("52S 구역 좌표계", "19Q 구역 좌표계"), ("UTM 52N", "UTM 19N"),
    ("\\\"52S 타일 수:\\\"", "\\\"19Q 타일 수:\\\""),
    ("Protected Planet, Jirisan (Site ID 767): https://www.protectedplanet.net/767",
     "Protected Planet, Valle Nuevo (Site ID 478142): https://www.protectedplanet.net/478142"),
    ("Site ID 767", "Site ID 478142"),
    ("지리산국립공원", "바예누에보국립공원"), ("Jirisan National Park", "Valle Nuevo National Park"),
    ("[\\\"Jirisan\\\"]", "[\\\"Valle Nuevo\\\"]"),
    ("Jirisan_", "ValleNuevo_"), ("WDPA767", "WDPA478142"),
    ("LOC_MAIN = \\\"KOR\\\"", "LOC_MAIN = \\\"DOM\\\""),
    ("LOC_NEIGHBORS = [\\\"PRK\\\", \\\"JPN\\\", \\\"CHN\\\", \\\"RUS\\\"]",
     "LOC_NEIGHBORS = [\\\"HTI\\\", \\\"PRI\\\", \\\"CUB\\\", \\\"JAM\\\", \\\"TCA\\\", \\\"BHS\\\"]"),
    ("LOC_EXTENT = [\\\"KOR\\\"]", "LOC_EXTENT = [\\\"DOM\\\", \\\"HTI\\\"]"),
    ("LOC_RECT, LOC_RECT_BLOG = (0.012, 0.66, 0.2, 0.33), (0.01, 0.70, 0.17, 0.29)",
     "LOC_RECT, LOC_RECT_BLOG = (0.012, 0.79, 0.3, 0.2), (0.01, 0.81, 0.27, 0.18)"),
]
if len(sys.argv) > 2:
    for a, b in VN:
        assert a in text, a
        text = text.replace(a, b)
    assert "지리산" not in text and "Jirisan" not in text, "남은 지리산 표기"
    open(sys.argv[2], "w", encoding="utf-8").write(text)
    print("Valle Nuevo notebook written")
