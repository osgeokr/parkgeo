"""Interactive map, 1600x900 still and MP4 of the Galapagos Marine Reserve SST, every second day, 1 June to 12 December.

Usage: python galapagos_interactive.py <results dir> <fonts dir> <out dir>   (needs ffmpeg, playwright, scipy)
Reads galapagos_daily_jun_dec.npz (galapagos_daily_maps.py) and daily_sst_Galapagos.csv; layout in galapagos_template.html.
"""
import base64, datetime as dt, gzip, io, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_hex
from parkgeo_galapagos_figures import RES, FONTS, OUT, S, ix, fill, isl, outer, LAND, S2BOX, MP, PathPatch, face, CSS
V0, V1, STEP = 18., 32., 2
CMAP = LinearSegmentedColormap.from_list('s', [((t-V0)/(V1-V0), c) for t, c in ((18, '#08306b'), (21.3, '#1a5ca5'), (23.4, '#2f80c2'), (24.7, '#7dbcdc'), (25.75, '#f1e8cf'), (26.9, '#f9b65c'), (28, '#ee6c33'), (29.1, '#cf2326'), (30.4, '#9b0f1f'), (32, '#5f0517'))], 1024)
Z = np.load(RES/'galapagos_daily_jun_dec.npz'); la, lo = Z['la'].astype(float), Z['lo'].astype(float)
W = len(lo); mid = np.argmin(abs(la-.135)); a0 = mid-W//2; rows = slice(a0, a0+W); BOX = [lo[0]-.025, lo[-1]+.025, la[a0]-.025, la[a0+W-1]+.025]; assert la[0] < la[-1]
KEYS = ['clim', 'y1982', 'y1997', 'y2015', 'y2026']; FR = list(range(0, 195, STEP)); DAYS = [dt.date(2026, 6, 1)+dt.timedelta(n) for n in range(195)]; assert FR[-1] == 194
reserve = lambda k, d: float(S[ix[d.replace(year=int(k[1:]))]]) if k != 'clim' else float(np.mean([S[ix[d.replace(year=y)]] for y in range(1991, 2021)]))
buf = []
for k in KEYS:
    a = np.where(Z[k] == -9999, np.nan, Z[k]/100.); fr = [a[n] for n in FR]+[a[183:195].mean(0)]
    q = np.stack([np.clip(np.round((fill(f)[rows][::-1]-V0)/(V1-V0)*255), 0, 255) for f in fr]).astype(np.int16)
    q[1:] = q[1:]-q[:-1].copy(); buf.append((q & 255).astype(np.uint8).tobytes())
z = gzip.compress(b''.join(buf), 9); print('data MB', round(len(z)/1e6, 2))
DAILY = {k: [round(reserve(k, DAYS[n]), 3) for n in FR] for k in KEYS}; MEAN = {k: round(float(np.mean([reserve(k, DAYS[n]) for n in range(183, 195)])), 2) for k in KEYS}; print(MEAN)

def overlay(px=690):
    f = plt.figure(figsize=(px/100, px/100), dpi=200); x = f.add_axes([0, 0, 1, 1]); x.axis('off')
    for r in isl:
        big = max(np.ptp(r[:, 0]), np.ptp(r[:, 1])) > .06
        if big:
            for lw, al in ((9, .05), (6, .07), (3.5, .10)): x.plot(r[:, 0], r[:, 1], color='#04121f', lw=lw, alpha=al)
        x.plot(r[:, 0], r[:, 1], color='#fff', lw=.5 if big else .25, alpha=.5, zorder=4)
        if r[:, 1].mean() > 1 or (r[:, 1].mean() > .25 and r[:, 0].mean() > -90.3): x.fill(r[:, 0], r[:, 1], fc='#6f675c', ec='#d9d4cb', lw=.4, zorder=5)
    im = x.imshow(LAND, extent=S2BOX, origin='upper', interpolation='lanczos', aspect='auto', zorder=3); im.set_clip_path(PathPatch(MP.make_compound_path(*[MP(r, closed=True) for r in isl]), transform=x.transData))
    x.plot(outer[:, 0], outer[:, 1], color='w', lw=2.2, alpha=.95, zorder=6); x.set_xlim(BOX[:2]); x.set_ylim(BOX[2:])
    b = io.BytesIO(); f.savefig(b, dpi=200, transparent=True); plt.close(f)
    from PIL import Image
    o = io.BytesIO(); Image.open(b).quantize(256, method=Image.Quantize.FASTOCTREE).save(o, 'PNG', optimize=True); return base64.b64encode(o.getvalue()).decode()

def globe(px=300):
    """Small orthographic locator for the still: Ecuador highlighted, ring on the reserve. Land: Natural Earth 110m (world-atlas)."""
    T = json.load(open(Path(__file__).with_name('countries-110m.json'))); sc, tr = T['transform']['scale'], T['transform']['translate']
    arcs = [np.cumsum(np.array(a), 0)*sc+tr for a in T['arcs']]; ring = lambda ids: np.vstack([(arcs[i] if i >= 0 else arcs[~i][::-1]) for i in ids]); c0, p0 = np.radians(-84), np.radians(2)
    def proj(a):
        l, p = np.radians(a[:, 0])-c0, np.radians(a[:, 1]); z = np.sin(p0)*np.sin(p)+np.cos(p0)*np.cos(p)*np.cos(l)
        X, Y = np.cos(p)*np.sin(l), np.cos(p0)*np.sin(p)-np.sin(p0)*np.cos(p)*np.cos(l); k = np.where(z < 0, 1/(np.hypot(X, Y)+1e-9), 1); return X*k, Y*k, z
    f = plt.figure(figsize=(px/200, px/200), dpi=400); x = f.add_axes([0, 0, 1, 1]); x.axis('off'); x.set_xlim(-1.03, 1.03); x.set_ylim(-1.03, 1.03)
    disc = plt.Circle((0, 0), 1, fc='#0d2133', ec='#fff', lw=1.3); x.add_patch(disc)
    for g in T['objects']['countries']['geometries']:
        for p in ([g['arcs']] if g['type'] == 'Polygon' else g.get('arcs', [])):
            X, Y, z = proj(ring(p[0])); ec = str(g.get('id')) == '218'
            if (z > 0).any(): t, = x.fill(X, Y, fc='#ffd166' if ec else '#8798a5', ec='#0d2133', lw=.3, zorder=3 if ec else 2); t.set_clip_path(disc)
    X, Y, _ = proj(np.array([[-90.6, -.3]])); x.plot(X, Y, 'o', ms=9, mfc='none', mec='#fff', mew=1.6, zorder=5); x.plot(X, Y, 'o', ms=2.6, color='#fff', zorder=5)
    b = io.BytesIO(); f.savefig(b, dpi=400, transparent=True); plt.close(f); return base64.b64encode(b.getvalue()).decode()

d8 = lambda d: f'{d.day} {d:%B}'
STR = dict(name=dict(clim='1991-2020 average', y1982='1982', y1997='1997', y2015='2015', y2026='2026'), suf=dict(clim=', 1991-2020 average', y1982=' 1982', y1997=' 1997', y2015=' 2015', y2026=' 2026'), dates=[d8(DAYS[n]) for n in FR], mean='1-12 December', play='Play', pause='Pause', months=[[DAYS.index(dt.date(2026, m, 1))/STEP, dt.date(2026, m, 1).strftime('%b')] for m in range(6, 13)])
lut = [int(c) for i in range(255*4+1) for c in np.round(np.array(CMAP(i/(255*4))[:3])*255)]
data = dict(n=len(KEYS), w=W, h=W, nf=len(FR), keys=KEYS, daily=DAILY, mean=MEAN, lut=lut, z=base64.b64encode(z).decode())
h = (Path(__file__).with_name('galapagos_template.html')).read_text(encoding='utf-8')
fonts = CSS[:CSS.index('\n')]+face('noto-sans-latin-500-normal.woff2', 'Noto Sans PG', 500)+face('noto-sans-latin-700-normal.woff2', 'Noto Sans PG', 700)
for a, b in dict(LANG='en', TITLE='Galápagos sea surface temperature, June to December', FONTS=fonts, RAMP=','.join(to_hex(CMAP(i/28)) for i in range(29)), OVER=overlay(), H1='Galápagos Marine Reserve, Ecuador', TICKS=''.join(f'<span style="left:{(t-V0)/(V1-V0)*100:.2f}%">{t}</span>' for t in range(18, 33, 2)), PLAY='Play', DATELABEL='Date', COMPARE='Compare 2026 with', SST='Sea surface temperature (°C)', DATA=json.dumps(data, separators=(',', ':')), STR=json.dumps(STR, ensure_ascii=False)).items(): h = h.replace(f'__{a}__', b)
page = OUT/'galapagos-sea-temperature.html'; page.write_text(h, encoding='utf-8'); print('html MB', round(len(h)/1e6, 2))

from playwright.sync_api import sync_playwright
with sync_playwright() as p, tempfile.TemporaryDirectory() as t:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=2); g.goto(page.resolve().as_uri()+'?still'); g.evaluate('window.ready'); g.evaluate("u => {document.documentElement.classList.add('plain'); show('mean'); const m = new Image(); m.className = 'globe'; m.src = u; document.querySelector('#mb').append(m); return m.decode()}", 'data:image/png;base64,'+globe()); g.wait_for_timeout(400); g.screenshot(path=str(OUT/'galapagos-sst-hero.png'))
    if '--novideo' not in sys.argv:
        g = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1.2); g.goto(page.resolve().as_uri()+'?still'); g.evaluate('window.ready'); g.wait_for_timeout(300)
        for n in range(len(FR)): g.evaluate(f'show({n})'); g.screenshot(path=f'{t}/{n:03d}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '10', '-i', f'{t}/%03d.png', '-vf', 'tpad=stop_mode=clone:stop_duration=3,fps=30', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(OUT/'galapagos-sst-june-december.mp4')], check=True)
    b.close()
