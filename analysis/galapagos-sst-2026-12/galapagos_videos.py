"""News card (1080 x 1350, MP4 and JPEG) and LinkedIn video (1920 x 1080 MP4) for the Galapagos article. No sound.

Usage: python galapagos_videos.py <interactive html> <results dir> <out dir> [--stills]
<interactive html> is the page made by galapagos_interactive.py; its maps, chart and numbers are reused as they are.
--stills only writes one picture per key moment; --reuse keeps the scenes already rendered in <out dir>/_scenes. Requires: playwright, ffmpeg.
"""
import base64, csv, datetime as dt, json, os, subprocess, sys
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
PAGE, RES, OUT = (Path(a) for a in sys.argv[1:4]); STILLS = '--stills' in sys.argv; OUT.mkdir(parents=True, exist_ok=True); TMP = OUT/'_scenes'; TMP.mkdir(exist_ok=True)
SLUG, DATE = 'galapagos-sea-temperature-record-el-nino', 'DECEMBER 31, 2026'
LOGO = '<div class="L"><div class="L1"><span>parkgeo</span><i></i></div><div class="L2"><em>&gt;</em> protected area <b>tech news</b></div></div>'
BASE = '''html,body{background:#04070b;margin:0;overflow:hidden}.ctl #play,.ctl .cmp,.tl input,.app h1,.app .brand{display:none!important}.ctl{display:block!important}
.L{display:inline-block}.L1{display:flex;align-items:flex-end;gap:.11em;font:700 var(--s)/.86 "Space Grotesk";letter-spacing:-.05em;color:#fff}.L1 i{width:.24em;height:.74em;background:#3ddc84}.L2{font:500 calc(var(--s)*.294)/1.5 "JetBrains Mono";letter-spacing:.03em;color:#fff;margin-top:calc(var(--s)*.15);white-space:nowrap}.L2 em{font-style:normal;color:#3ddc84}.L2 b{font-weight:700;background:#3ddc84;color:#0c2a20;padding:1px 6px}'''

CARD_CSS = BASE+'''body{width:1080px;height:1350px;background:#fff!important;color:#0c2a20;display:flex;flex-direction:column}
.bar{--s:46px;background:#0c2a20;border-bottom:6px solid #3ddc84;height:112px;padding:0 56px;display:flex;justify-content:space-between;align-items:center;flex:none}.site{font:700 22px/1 "JetBrains Mono";color:#fff;letter-spacing:.04em}
.body{flex:1;padding:26px 56px 0;display:flex;flex-direction:column}.meta{font:700 19px/1 "JetBrains Mono";letter-spacing:.12em;color:#0f6b43;display:flex;align-items:center;gap:18px}.meta i{width:13px;height:13px;background:#3ddc84}.meta span{color:#5b6b64;font-weight:500}
.h{font:700 54px/1.07 "Space Grotesk";letter-spacing:-.025em;margin-top:18px}
.panel{width:968px;margin-top:20px;background:#04070b;color:#e8edf1}.app{max-width:none!important;padding:14px!important;gap:12px 14px!important;grid-template-areas:"a b" "na nb" "c c" "l l"!important}
.app .v{font-size:46px!important}.app .a{font-size:20.5px!important;margin-top:3px!important}.app .tl{height:88px!important;margin-right:50px!important}.app .mo{margin-right:50px!important;height:20px!important;font-size:16px!important}.app .gr span{font-size:16px!important}
.app .leg{margin:0!important}.app .scale{max-width:none!important;flex:1 1 100%!important;font-size:16px!important;display:grid;grid-template-columns:auto 1fr;column-gap:18px;align-items:center}.app .ramp{margin:0!important}.app .tk{grid-column:2;margin-top:4px}
.stats{display:flex;gap:28px;margin-top:20px}.stat{flex:1;border-top:4px solid #0c2a20;padding-top:9px;font-size:19.5px;line-height:1.3}.stat b{display:block;font:700 46px/1 "Space Grotesk";letter-spacing:-.02em;color:#0f6b43;margin-bottom:5px}
.foot{margin-top:auto;border-top:2px solid #dfe6e2;padding:11px 0 14px;display:flex;justify-content:space-between;align-items:center}.cta{font:700 18px/1 "JetBrains Mono";letter-spacing:.06em}.cred{font-size:13.5px;line-height:1.4;color:#5b6b64;text-align:right}'''
CARD = f'''<div class="bar">{LOGO}<div class="site">parkgeo.org</div></div><div class="body"><div class="meta"><i></i>DATA &amp; REMOTE SENSING<span>{DATE}</span></div>
<div class="h">El Niño keeps Galápagos waters at record warmth for the time of year</div><div class="panel" id="slot"></div>
<div class="stats"><div class="stat"><b>104 days</b>in a row, each the warmest for its date since 1980</div><div class="stat"><b>+5.9°C</b>above the 1991-2020 average on 1-12 December</div><div class="stat"><b>+1.8°C</b>above the same days of 1997, another great El Niño</div></div>
<div class="foot"><div class="cta">TRY THE INTERACTIVE MAP AT PARKGEO.ORG</div><div class="cred">Galápagos Marine Reserve, Ecuador. Data: ESA SST CCI v3, Copernicus<br>Marine; WDPCA; Sentinel-2 cloudless 2016 by EOX (CC BY 4.0)</div></div></div>'''

LI_CSS = BASE+'''body{width:1920px;height:1080px;position:relative;container-type:normal!important;color:#fff}.scene{position:absolute;inset:0;display:none;background:#04070b}.on{display:block}
.hd{position:absolute;left:64px;top:38px;right:64px;font:700 58px/1.12 "Space Grotesk";letter-spacing:-.025em}.hd small{display:block;font:500 30px/1.3 "Noto Sans PG";letter-spacing:0;color:#b9c5cc;margin-top:6px}.r{color:#ff5a50}.g{color:#3ddc84}
.app{position:absolute;left:64px;top:142px;width:1364px;max-width:none!important;margin:0!important;padding:0!important;grid-template-columns:672px 672px!important;gap:12px 20px!important;grid-template-areas:"a b" "na nb" "c c"!important}
.app .v{font-size:55px!important}.app .a{font-size:26.5px!important;margin:0!important;line-height:1!important;white-space:nowrap}.app .num{display:flex;align-items:center;justify-content:center;gap:18px;height:62px}.app .v{order:2}.app .a::before{width:26px!important;height:5px!important}
.app .tl{height:116px!important;margin-right:74px!important}.app .mo{margin-right:74px!important;height:30px!important;font-size:23px!important;margin-top:4px}.app .gr span{font-size:23px!important}.app .leg{display:none!important}
.side{position:absolute;left:1476px;top:142px;width:380px;height:898px;display:flex;flex-direction:column}.side .k{font-size:29px;line-height:1.3;color:#b9c5cc}.side .d{font:700 50px/1.1 "Space Grotesk";margin-bottom:60px;white-space:nowrap}.side .n{font-weight:700;font-size:112px;line-height:1;letter-spacing:-.04em;color:#ff5a50;margin-bottom:12px;white-space:nowrap}
.side .sc{margin-top:auto;font-size:25px}.side .sc div{height:20px;border:1px solid #cfd6da;margin:12px 0 8px}.side .sc p{display:flex;justify-content:space-between;margin:0}.side .L{--s:62px;margin-top:64px}
#s1 .bg{position:absolute;right:0;top:0;width:1080px;height:1080px}#s1 .bg>*{position:absolute;inset:0;width:100%;height:100%}#s1 .sh{position:absolute;inset:0;background:linear-gradient(to right,#04070b 44%,rgba(4,7,11,.97) 48%,rgba(4,7,11,.86) 54%,rgba(4,7,11,.55) 63%,rgba(4,7,11,.2) 73%,rgba(4,7,11,0) 84%)}
#s1 .t{position:absolute;left:84px;top:150px;width:1060px}#s1 .k{font:700 30px/1 "JetBrains Mono";letter-spacing:.06em;color:#3ddc84}#s1 .b{font:700 168px/1 "Space Grotesk";letter-spacing:-.045em;margin:44px 0 26px}#s1 .q{font:700 62px/1.14 "Space Grotesk";letter-spacing:-.025em}#s1 .u{font-size:32px;color:#b9c5cc;margin-top:34px}#s1 .L,#s4 .L{--s:62px;position:absolute;left:84px;bottom:64px}#s4 .L{left:auto;right:64px;bottom:36px;--s:48px}
#s5 .c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}#s5 .L{--s:150px;text-align:left}#s5 .q{font:700 62px/1.2 "Space Grotesk";letter-spacing:-.02em;margin-top:84px}#s5 .w{font:700 46px/1 "JetBrains Mono";color:#3ddc84;margin-top:36px}#s5 .cr{position:absolute;left:0;right:0;bottom:48px;text-align:center;font-size:24px;line-height:1.45;color:#93a1aa}
#s4 svg{position:absolute;left:0;top:0}#fade{position:absolute;inset:0;background:#04070b;opacity:0;z-index:9}'''
LI = f'''<div class="scene" id="s1"><div class="bg" id="bg"></div><div class="sh"></div><div class="t"><div class="k">GALÁPAGOS MARINE RESERVE</div><div class="b"><span class="r">104 days</span></div><div class="q">in a row, the sea has been warmer than on the same date in any other year since 1980</div><div class="u">31 August to 12 December 2026, a strong El Niño year</div></div>{LOGO}</div>
<div class="scene" id="s2"><div class="hd" id="hd"></div><div id="slot"></div><div class="side"><div class="d" id="dd"></div><div class="n" id="nn"></div><div class="k" id="kk"></div><div class="sc">Sea surface temperature (°C)<div id="rp"></div><p><span>18</span><span>25</span><span>32</span></p></div>{LOGO}</div></div>
<div class="scene" id="s4"><div class="hd">In 1983 and 1998, the sea was warmest in <span class="g">March and April</span><small>This time is open: NOAA expects El Niño to weaken through the northern spring</small></div>__SVG__{LOGO}</div>
<div class="scene" id="s5"><div class="c">{LOGO}<div class="q">Read the analysis and try the interactive map</div><div class="w">parkgeo.org</div></div><div class="cr">Data: ESA SST CCI Analysis v3, Copernicus Marine Service; Protected Planet, WDPCA December 2026 (WDPA ID 11753);<br>Sentinel-2 cloudless 2016 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016 and 2017)</div></div><div id="fade"></div>'''

def curve_svg():
    S = {dt.date.fromisoformat(r[0]): float(r[1]) for r in list(csv.reader(open(RES/'daily_sst_Galapagos.csv')))[1:]}
    season = lambda y: [S.get(dt.date(y, 6, 1)+dt.timedelta(n)) for n in range(365)]
    X = lambda n: 150+n/364*1390; Y = lambda v: 905-(v-18.6)/(31-18.6)*680
    pl = lambda v, c, w, x='': '<polyline fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s points="%s"/>' % (c, w, x, ' '.join(f'{X(n):.1f},{Y(a):.1f}' for n, a in enumerate(v) if a is not None))
    mean = [np.mean([S[(dt.date(2026, 6, 1)+dt.timedelta(n)).replace(year=y)] for y in range(1991, 2021)]) for n in range(365)]; g = ''.join(pl(season(y), '#33414b', 1.5) for y in range(1980, 2026) if y not in (1982, 1997))
    o = ''.join(f'<line x1="150" x2="1540" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="#26323b"/><text x="132" y="{Y(t)+9:.1f}" text-anchor="end" fill="#b9c5cc" font-size="28">{t}{"°C" if t == 30 else ""}</text>' for t in range(20, 31, 2))
    o += ''.join(f'<text x="{X((dt.date(2026+(m < 6), m, 1)-dt.date(2026, 6, 1)).days):.0f}" y="952" fill="#b9c5cc" font-size="28">{dt.date(2026, m, 1):%b}</text>' for m in (6, 7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5))
    a, b, c = season(1982), season(1997), season(2026); pk = [(v.index(max(v)), max(v)) for v in (a, b)]; last = max(n for n, v in enumerate(c) if v is not None); print('peaks', pk, 'last', last, c[last])
    dot = lambda n, v, col, i: f'<circle class="pk" data-n="{n}" cx="{X(n):.1f}" cy="{Y(v):.1f}" r="11" fill="{col}" stroke="#fff" stroke-width="3"/>'
    o += f'<defs><clipPath id="cp"><rect id="cr" x="140" y="0" width="0" height="1080"/></clipPath></defs><g clip-path="url(#cp)">{g}{pl(mean, "#fff", 3.5, "stroke-dasharray=\'14 9\'")}{pl(a, "#5fb2e6", 5)}{pl(b, "#ffa53c", 5)}</g>{pl(c, "#ff4b45", 9)}'
    o += dot(last, c[last], '#ff4b45', 0)+dot(*pk[0], '#5fb2e6', 1)+dot(*pk[1], '#ffa53c', 2)
    T = lambda x, y, s, col, n=-1, anc='start', fs=32: f'<text class="pk" data-n="{n}" x="{x:.0f}" y="{y:.0f}" text-anchor="{anc}" fill="{col}" font-size="{fs}" font-weight="700">{s}</text>'
    o += T(X(last)-44, Y(c[last])-30, '2026: 29.7°C on 12 December', '#ff6a62', -1, 'end', 36)+T(X(pk[1][0])+66, Y(pk[1][1])-26, '1998: 30.2°C, 10 March', '#ffa53c', pk[1][0], 'end')+T(X(pk[0][0])+4, Y(pk[0][1])-26, '1983: 30.3°C, 20 April', '#5fb2e6', pk[0][0], 'start')
    o += T(1560, Y(mean[-1])+2, '1991-2020', '#fff', 364)+T(1560, Y(mean[-1])+40, 'average', '#fff', 364)+T(1560, Y(b[-1])-4, '1997-98', '#ffa53c', 364)+T(1560, Y(a[-1])+26, '1982-83', '#5fb2e6', 364)
    return f'<svg width="1920" height="1080" font-family="Noto Sans PG">{o}</svg>'

JS = '''()=>{window.sc=(id)=>{document.querySelectorAll('.scene').forEach(e=>e.classList.toggle('on',e.id===id))};
window.fade=o=>document.querySelector('#fade').style.opacity=o;
window.cmpTo=k=>{cmp=k;chart()};
window.li=n=>{show(n);const m=n==='mean',v=m?D.mean.y2026-D.mean[cmp]:D.daily.y2026[n]-D.daily[cmp][n];$('dd').textContent=m?'1-12 December':S.dates[n];$('nn').textContent=(Math.abs(v)<.05?'':v<0?'\\u2212':'+')+Math.abs(v).toFixed(1)+'°C';$('nn').style.color=v<.5?'#e8edf1':'#ff5a50'};
window.cv=n=>{document.querySelector('#cr').setAttribute('width',10+n/364*1390);document.querySelectorAll('.pk').forEach(e=>e.style.opacity=+e.dataset.n<=n?1:0)}}'''

def open_page(b, w, h, css, html):
    g = b.new_page(viewport={'width': w, 'height': h}); g.goto(PAGE.resolve().as_uri()+'?still'); g.evaluate('window.ready'); g.evaluate('document.documentElement.classList.remove("still")')
    g.evaluate('''([c,h])=>{const a=document.querySelector('.app');a.remove();const t=document.createElement('div');t.innerHTML=h;document.body.prepend(...t.childNodes);document.querySelector('#slot').style.containerType='inline-size';document.querySelector('#slot').append(a);const s=document.createElement('style');s.textContent=c;document.head.append(s)}''', [css, html]); g.evaluate(JS)
    g.evaluate('Promise.all(["700 20px Space Grotesk","700 20px JetBrains Mono","500 20px JetBrains Mono","500 20px Noto Sans PG","700 20px Noto Sans PG"].map(f=>document.fonts.load(f)))'); g.wait_for_timeout(300); return g

def scene(g, name, steps):
    """steps: list of (js expression, frames at 30 fps). One screenshot per step."""
    if '--reuse' in sys.argv and (TMP/f'{name}.mp4').exists(): return TMP/f'{name}.mp4'
    d = TMP/name; d.mkdir(exist_ok=True); lst = ['ffconcat version 1.0']
    for i, (js, n) in enumerate(steps):
        g.evaluate(js); g.screenshot(path=str(d/f'{i:04d}.jpg'), type='jpeg', quality=93); lst += [f"file '{name}/{i:04d}.jpg'", f'duration {n/30:.5f}']
    lst.append(f"file '{name}/{len(steps)-1:04d}.jpg'"); (TMP/f'{name}.txt').write_text('\n'.join(lst)); tot = sum(n for _, n in steps)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', str(TMP/f'{name}.txt'), '-vf', 'fps=30,format=yuv420p', '-frames:v', str(tot), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', str(TMP/f'{name}.tmp.mp4')], check=True)
    os.replace(TMP/f'{name}.tmp.mp4', TMP/f'{name}.mp4'); print(name, round(tot/30, 1), 's'); return TMP/f'{name}.mp4'

H2 = 'Since June, 2026 has pulled ever further from a <span class="g">normal year</span>'; H3 = '<span class="g">1997</span> kept pace until the end of August, then 2026 pulled ahead'
with sync_playwright() as p:
    b = p.chromium.launch(); NF = 98
    c = open_page(b, 1080, 1350, CARD_CSS, CARD); v = open_page(b, 1920, 1080, LI_CSS, LI.replace('__SVG__', curve_svg()))
    v.evaluate('''()=>{const ov=document.querySelector('#mb img').src;cmp='clim';paint('mb','y2026',D.nf);const k=document.createElement('canvas');k.width=k.height=376;k.getContext('2d').drawImage(document.querySelector('#mb canvas'),0,0);const i=new Image();i.src=ov;document.querySelector('#bg').append(k,i);document.querySelector('#rp').style.background=getComputedStyle(document.querySelector('.ramp')).backgroundImage;return i.decode()}''')
    setup = lambda k, h, t: f"(sc('s2'),cmpTo('{k}'),$('hd').innerHTML={json.dumps(h)},$('kk').textContent={json.dumps(t)})"
    if STILLS:
        for n, js in (('a', "show('mean')"), ('b', 'show(0)')): c.evaluate(js); c.screenshot(path=str(OUT/f'card_{n}.png'))
        for n, js in (('1', "sc('s1')"), ('2', setup('clim', H2, 'above the 1991-2020 average')+",li('mean')"), ('3', setup('y1997', H3, 'warmer than in 1997')+',li(60)'), ('4', "sc('s4'),cv(364)"), ('5', "sc('s5')")): v.evaluate(js); v.wait_for_timeout(100); v.screenshot(path=str(OUT/f'li_{n}.png'))
    else:
        c.evaluate("show('mean')"); c.screenshot(path=str(OUT/f'{SLUG}.jpg'), type='jpeg', quality=92)
        os.replace(scene(c, 'card', [("show('mean')", 42)]+[(f'show({n})', 3) for n in range(NF)]+[("show('mean')", 90)]), OUT/f'{SLUG}-card.mp4')
        parts = [scene(v, 's1', [("sc('s1'),fade(0)", 114)]+[(f'fade({i/8})', 1) for i in range(1, 9)])]
        v.evaluate(setup('clim', H2, 'above the 1991-2020 average')); parts.append(scene(v, 's2', [(f'li(0),fade({1-i/8})', 1) for i in range(9)]+[('fade(0)', 15)]+[(f'li({n})', 3) for n in range(NF)]+[("li('mean')", 84)]+[(f'fade({i/8})', 1) for i in range(1, 9)]))
        v.evaluate(setup('y1997', H3, 'compared with 1997')); parts.append(scene(v, 's3', [(f'li(0),fade({1-i/8})', 1) for i in range(9)]+[('fade(0)', 12)]+[(f'li({n})', 2) for n in range(NF)]+[("li('mean')", 84)]+[(f'fade({i/8})', 1) for i in range(1, 9)]))
        v.evaluate("sc('s4')"); parts.append(scene(v, 's4', [(f'cv(0),fade({1-i/8})', 1) for i in range(9)]+[('fade(0)', 24)]+[(f'cv({round(364*(i/100)**1)})', 1) for i in range(1, 101)]+[('cv(364)', 105)]+[(f'fade({i/8})', 1) for i in range(1, 9)]))
        v.evaluate("sc('s5')"); parts.append(scene(v, 's5', [(f'fade({1-i/8})', 1) for i in range(9)]+[('fade(0)', 114)]))
        (TMP/'all.txt').write_text('\n'.join(f"file '{q.name}'" for q in parts)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(TMP/'all.txt'), '-c', 'copy', '-movflags', '+faststart', str(OUT/f'{SLUG}-linkedin.mp4')], check=True)
    b.close()
