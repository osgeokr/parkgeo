"""ParkGeo article figures: daily temperature curves, and the helpers shared with galapagos_interactive.py.

Usage: python parkgeo_galapagos_figures.py <results dir> <fonts dir> <out dir>

<results dir> holds galapagos_mr_boundary.json (WDPA 11753; its interior rings are the island coastlines) and
daily_sst_Galapagos.csv (daily area-weighted mean inside the boundary), all made from ESA SST CCI v3.
Requires: numpy, matplotlib, playwright (chromium). Island images: <results dir>/../../data/sentinel2/Galapagos_S2cloudless_2016.jpg.
"""
import base64, csv, datetime as dt, io, json, sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch
RES, FONTS, OUT = (Path(a) for a in sys.argv[1:4]); OUT.mkdir(parents=True, exist_ok=True)
INK, MUTED, LINE = '#0c2a20', '#5b6b64', '#0c2a20'
for n in FONTS.glob('NotoSans-latin-*.ttf'): matplotlib.font_manager.fontManager.addfont(n)
plt.rcParams.update({'font.family': ['Noto Sans', 'DejaVu Sans'], 'axes.unicode_minus': False})
P = json.load(open(RES/'galapagos_mr_boundary.json'))
ext = [np.array(p[0]) for p in P]; outer = max(ext, key=lambda a: np.ptp(a[:, 0])*np.ptp(a[:, 1]))
isl = [np.array(r) for p in P for r in p[1:]]
inside = MP(outer)
rows = list(csv.reader(open(RES/'daily_sst_Galapagos.csv')))[1:]
D = [dt.date.fromisoformat(r[0]) for r in rows]; S = np.array([float(r[1]) for r in rows]); ix = {d: i for i, d in enumerate(D)}
dec = lambda y: np.mean([S[ix[dt.date(y, 12, k)]] for k in range(1, 13)])
MEAN = {y: dec(y) for y in (1982, 1997, 2015, 2026)}; MEAN['clim'] = np.mean([dec(y) for y in range(1991, 2021)])
print({k: round(float(v), 2) for k, v in MEAN.items()})

def fill(a):                                  # extend sea values under the islands so that shading reaches the coast
    a = a.copy()
    while np.isnan(a).any():
        p = np.pad(a, 1, constant_values=np.nan); n = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        with np.errstate(all='ignore'):
            import warnings; warnings.simplefilter('ignore'); m = np.nanmean(n, 0)
        a = np.where(np.isnan(a), m, a)
    return a

def face(n, fam, wt): return f'@font-face{{font-family:"{fam}";font-weight:{wt};src:url(data:font/woff2;base64,{base64.b64encode((FONTS/n).read_bytes()).decode()}) format("woff2")}}'
LOGO = '<div class="brand"><div class="logo"><span class="lw">parkgeo</span><span class="lc"></span></div><div class="ls"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div>'
CSS = face('space-grotesk-latin-700-normal.woff2', 'Space Grotesk', 700)+face('jetbrains-mono-latin-500-normal.woff2', 'JetBrains Mono', 500)+face('jetbrains-mono-latin-700-normal.woff2', 'JetBrains Mono', 700)+face('noto-sans-latin-500-normal.woff2', 'Noto Sans', 500)+f'''
*{{box-sizing:border-box;margin:0}} body{{font-family:"Noto Sans",Arial,sans-serif;color:{INK};background:#fff}} img{{display:block}}
.logo{{display:inline-flex;align-items:flex-end;gap:4px}} .lw{{font:700 38px/.86 "Space Grotesk";letter-spacing:-.05em}} .lc{{width:9px;height:28px;background:#1e9e62;margin-bottom:1px}}
.ls{{font:500 11.5px/1.5 "JetBrains Mono";letter-spacing:.03em;padding-left:2px;margin-top:6px;white-space:nowrap}} .gt{{color:#18794e}} .ls b{{font-weight:700;background:#0c2a20;color:#3ddc84;padding:1px 6px}}
.src{{font-size:14px;color:{MUTED};line-height:1.5}}'''

def shot(html, name, w, h):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2); g.set_content(html); g.evaluate('document.fonts.ready'); g.wait_for_timeout(400); g.screenshot(path=str(OUT/name)); b.close()

def curve():
    f = plt.figure(figsize=(16, 9), dpi=200); x = f.add_axes([.062, .165, .80, .775])
    base_ = dt.date(2001, 6, 1); span = [base_+dt.timedelta(k) for k in range(365)]
    def season(y):
        v = []
        for d in span:
            q = dt.date(y+(d.year-2001), d.month, d.day); v.append(S[ix[q]] if q in ix else np.nan)
        return np.array(v)
    allv = {y: season(y) for y in range(1980, 2026)}; clim = np.nanmean([allv[y] for y in range(1991, 2021)], 0); k = np.ones(15)/15; cs = np.convolve(np.r_[clim[-7:], clim, clim[:7]], k, 'valid')
    for y, v in allv.items(): x.plot(v, color='#d5dad7', lw=.9, zorder=1)
    x.plot(cs, color=INK, lw=2.4, ls=(0, (5, 3)), zorder=3)
    for y, c in ((1982, '#2f7dbd'), (1997, '#e08a1e'), (2015, '#7a6bb0')): x.plot(allv[y], color=c, lw=2.8, zorder=4)
    v = season(2026); x.plot(v, color='#a8171f', lw=5, zorder=6); j = np.where(~np.isnan(v))[0][-1]; x.plot(j, v[j], 'o', color='#a8171f', ms=13, zorder=7)
    x.annotate(f'2026-27\n{v[j]:.1f}°C on 12 Dec', (j, v[j]), (j-26, v[j]+.75), ha='right', va='center', fontsize=23, fontweight='bold', color='#a8171f', linespacing=1.3)
    for y, n, c, dy in ((1997, '1997-98', '#c9760f', 0), (1982, '1982-83', '#2f7dbd', 0), (2015, '2015-16', '#7a6bb0', 0)):
        x.text(369, allv[y][-1]+dy, n, color=c, fontsize=21, fontweight='bold', va='center'); q = np.nanargmax(allv[y]); print(n, 'peak', span[q].strftime('%d %b'), round(allv[y][q], 2))
    x.text(369, cs[-1], '1991-2020\naverage', color=INK, fontsize=19, va='center', linespacing=1.15)
    m = [(i, d.strftime('%b')) for i, d in enumerate(span) if d.day == 1]; x.set_xticks([i for i, _ in m], [n for _, n in m]); x.set_xlim(0, 364); x.set_ylim(17.6, 32); x.set_yticks(range(18, 32, 2), [f'{t}°C' if t == 30 else f'{t}' for t in range(18, 32, 2)])
    x.tick_params(labelsize=20, length=0, pad=9, colors=INK); x.grid(axis='y', color='#e6eae8'); x.set_axisbelow(True); x.spines[['top', 'right', 'left']].set_visible(False); x.spines['bottom'].set_color('#9aa6a0')
    b = io.BytesIO(); f.savefig(b, dpi=200); plt.close(f)
    shot(f'<meta charset="utf-8"><style>{CSS}</style><div style="position:relative;width:1600px;height:900px"><img width="1600" height="900" src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"><div style="position:absolute;right:44px;bottom:34px">{LOGO}</div><div class="src" style="position:absolute;left:99px;bottom:36px;font-size:17px">Daily sea surface temperature averaged over the Galápagos Marine Reserve. Grey: every other year since 1980.</div></div>', 'galapagos-sst-daily-el-nino-years.png', 1600, 900)

S2BOX = [-92.8734, -88.4466, -2.34, 2.64]      # bbox of the WMS request, EPSG:4326
def s2_land():
    """Sentinel-2 cloudless 2016 (EOX, CC BY 4.0), brightened for display only."""
    from PIL import Image
    a = np.asarray(Image.open(RES.parent.parent/'data/sentinel2/Galapagos_S2cloudless_2016.jpg').convert('RGB')).astype(float)/255
    a = np.clip((a-.035)/.50*np.array([1.06, 1, .84]), 0, 1)**.74; g = a.mean(2, keepdims=True); return np.clip(g+(a-g)*1.15, 0, 1)
LAND = s2_land()

if __name__ == '__main__': curve()
