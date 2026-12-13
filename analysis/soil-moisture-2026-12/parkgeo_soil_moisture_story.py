"""Instagram story clip (1080 x 1920, 30 fps, about 10 s, no sound) for the Copernicus soil moisture article.

Usage: python parkgeo_soil_moisture_story.py <data dir> <boundary shp> <fonts dir> <out dir> [t1 t2 ...]

Reads the same inputs as parkgeo_soil_moisture_layers.py and reuses its drawing code. The layers of the
wet-date stack land one by one, the stack then changes to the dry date, and the three facts come in.
With times (seconds) after the four paths it only writes still frames for checking.
"""
import base64, io, subprocess, sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[4])
STILLS = [float(a) for a in sys.argv[5:]]
INK, MUTED, GRID, GREEN = "#0c2a20", "#5b6b64", "#dfe6e2", "#0f6b43"
FONT = '"Noto Sans","Segoe UI",Arial,sans-serif'
FPS, DURATION = 30, 10.5

L = {"__name__": "layers"}
exec((HERE / "parkgeo_soil_moisture_layers.py").read_text(encoding="utf-8").split("\nLOGO = (")[0], L)
K, GAP = 0.5, 70                    # display scale of one layer and vertical step between layers, CSS px
SS, THICK = L["SS"], L["THICK"]


def layer_uri(stack, t):
    """One tilted layer with its slab edge, at display size."""
    top = L["tilt"](L["tile"](*L["layer"](stack, t)))
    im = Image.new("RGBA", (top.width, top.height + THICK * SS), (0, 0, 0, 0))
    edge = Image.new("RGBA", top.size, L["to_hex_rgba"]("#2a3d35"))
    edge.putalpha(top.getchannel("A"))
    for dy in range(THICK * SS, 0, -SS):
        im.alpha_composite(edge, (0, dy))
    im.alpha_composite(top, (0, 0))
    size = (round(im.width / SS * K), round(im.height / SS * K))
    im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), size


wet, dry = L["STACKS"]
layers, (LW, LH) = "", (0, 0)
ts = [None] + L["T_VALUES"]
for i, t in enumerate(ts):
    (a, (LW, LH)), (b, _) = layer_uri(wet, t), layer_uri(dry, t)
    layers += (f'<div class="ly" id="ly{i}" style="top:{i * GAP}px;z-index:{20 - i}">'
               f'<img src="{a}" width="{LW}" height="{LH}" alt=""><img class="dry" src="{b}" width="{LW}" height="{LH}" alt=""></div>')
STACK_H = LH + 8 * GAP
y0 = L["SQUASH"] * L["TILE_H"] * K * 0.74 - 22
labels = f'<div class="grp lb" id="lb0" style="top:{y0 - 62:.0f}px"><b>SSM</b><span>Surface Soil Moisture</span></div>'
labels += f'<div class="grp lb" id="lbswi" style="top:{y0 + GAP - 2:.0f}px"><b>SWI</b><span>Soil Water Index</span></div>'
labels += f'<div class="rule" id="rule" style="top:{y0 + GAP - 20:.0f}px;height:{7 * GAP + 40:.0f}px"></div>'
for i, t in enumerate(L["T_VALUES"], start=1):
    text = f"<i>T =</i> {t} <i>days</i>" if i == 1 else f'<i style="visibility:hidden">T =</i> {t}'
    labels += f'<div class="tv lb" id="lb{i}" style="top:{y0 + i * GAP - 19:.0f}px">{text}</div>'

html = f"""<!doctype html><meta charset="utf-8"><style>{L["font_faces"]()}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1920px;font-family:{FONT};color:{INK};background:#fff;position:relative;overflow:hidden}}
.bar{{position:absolute;left:0;top:0;width:1080px;height:310px;background:{INK};border-bottom:6px solid #3ddc84;
     padding:0 64px 34px;display:flex;justify-content:space-between;align-items:flex-end}}
.logo{{display:inline-flex;align-items:flex-end;gap:6px;color:#fff}}
.logo-word{{font:700 58px/0.86 "Space Grotesk",sans-serif;letter-spacing:-0.05em}}
.logo-cursor{{width:14px;height:43px;background:#3ddc84;margin-bottom:1px}}
.logo-sub{{font:500 17px/1.5 "JetBrains Mono",monospace;letter-spacing:0.03em;color:#fff;margin-top:9px}}
.logo-sub .gt{{color:#3ddc84}}
.logo-sub b{{font-weight:700;background:#3ddc84;color:{INK};padding:1px 7px}}
.site{{font:700 26px/1 "JetBrains Mono",monospace;color:#fff;letter-spacing:0.04em;padding-bottom:8px}}
h1{{position:absolute;left:64px;top:346px;width:960px;font:700 62px/1.08 "Space Grotesk",sans-serif;letter-spacing:-0.02em}}
.date{{position:absolute;left:64px;top:512px;display:flex;align-items:baseline;gap:14px;font-size:30px;color:{MUTED}}}
.date b{{font-size:40px;color:{INK}}}
.st{{position:absolute;left:64px;top:590px;width:960px;height:{STACK_H}px}}
.ly{{position:absolute;left:330px;width:{LW}px;height:{LH}px}}
.ly img{{position:absolute;left:0;top:0;display:block}}
.grp{{position:absolute;left:0;color:{MUTED};font-size:23px;line-height:1.25;white-space:nowrap}}
.grp b{{display:block;font:700 60px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em;margin-bottom:5px}}
.rule{{position:absolute;left:196px;width:0;border-left:3px solid {INK}}}
.tv{{position:absolute;left:210px;font-size:32px;font-weight:700;white-space:nowrap}}
.tv i{{font-style:normal;font-weight:500;font-size:21px;color:{MUTED}}}
.key{{position:absolute;left:64px;top:{590 + STACK_H + 16}px;display:flex;align-items:center;gap:14px;font-size:24px;color:{MUTED}}}
.key i{{display:block;width:330px;height:18px;border-radius:2px;background:linear-gradient(90deg,{",".join(L["RAMP"])})}}
.stats{{position:absolute;left:64px;top:{590 + STACK_H + 70}px;width:952px;display:flex;gap:26px}}
.stat{{flex:1;border-top:5px solid {INK};padding-top:10px;font-size:23px;line-height:1.3}}
.stat .big{{display:block;font:700 50px/1 "Space Grotesk",sans-serif;letter-spacing:-0.02em;color:{GREEN};margin-bottom:5px}}
.cta{{position:absolute;left:64px;top:{590 + STACK_H + 232}px;font:700 25px/1 "JetBrains Mono",monospace;letter-spacing:0.08em}}
.cred{{position:absolute;left:64px;top:{590 + STACK_H + 276}px;width:952px;font-size:19px;line-height:1.4;color:{MUTED}}}
</style>
<div class="bar"><div><div class="logo"><span class="logo-word">parkgeo</span><span class="logo-cursor"></span></div>
<div class="logo-sub"><span class="gt">&gt;</span> protected area <b>tech news</b></div></div><div class="site">parkgeo.org</div></div>
<h1 id="h1">Copernicus soil moisture maps now cover the world at 1 km</h1>
<div class="date" id="dwet"><b>{wet["title"]}</b><span>{wet["sub"]}</span></div>
<div class="date" id="ddry"><b>{dry["title"]}</b><span>{dry["sub"]}</span></div>
<div class="st">{labels}{layers}</div>
<div class="key" id="key">Serengeti National Park<span>0% dry</span><i></i><span>100% saturated</span></div>
<div class="stats">
  <div class="stat" id="s0"><span class="big">Worldwide</span>two products that used<br>to cover Europe only</div>
  <div class="stat" id="s1"><span class="big">Daily</span>within 24 hours of<br>the satellite pass</div>
  <div class="stat" id="s2"><span class="big">Since 2015</span>a reprocessed record<br>from January 2015</div>
</div>
<div class="cta" id="cta">READ THE ANALYSIS AT PARKGEO.ORG</div>
<div class="cred" id="cred">Data: Copernicus Land Monitoring Service; Protected Planet, WDPCA December 2026</div>
<script>
const $ = id => document.getElementById(id);
const ease = x => {{ x = Math.max(0, Math.min(1, x)); return 1 - Math.pow(1 - x, 3); }};
const ramp = (t, a, d) => ease((t - a) / d);
function fade(el, p, dy) {{ el.style.opacity = p; el.style.transform = 'translateY(' + ((1 - p) * dy) + 'px)'; }}
window.render = t => {{
  fade($('h1'), ramp(t, 0.2, 0.7), 24);
  const swap = ramp(t, 6.3, 1.1);                      // wet date to dry date
  $('dwet').style.opacity = ramp(t, 0.8, 0.5) * (1 - swap);
  $('ddry').style.opacity = swap;
  for (let i = 0; i < 9; i++) {{
    const p = ramp(t, 1.3 + i * 0.42, 0.55);           // layers land one by one, top first
    fade($('ly' + i), p, -70);
    $('ly' + i).querySelector('.dry').style.opacity = swap;
    fade($('lb' + i), p, 0);
  }}
  fade($('lbswi'), ramp(t, 1.3 + 0.42, 0.55), 0);
  $('rule').style.opacity = ramp(t, 1.3 + 0.42, 0.55);
  $('rule').style.transformOrigin = 'top';
  $('rule').style.transform = 'scaleY(' + ramp(t, 1.72, 3.4) + ')';
  $('key').style.opacity = ramp(t, 5.3, 0.6);
  for (let i = 0; i < 3; i++) fade($('s' + i), ramp(t, 7.9 + i * 0.3, 0.6), 20);
  fade($('cta'), ramp(t, 9.0, 0.6), 12);
  $('cred').style.opacity = ramp(t, 9.0, 0.6);
}};
render(0);
</script>"""

OUT.mkdir(parents=True, exist_ok=True)
src = OUT / "_story.html"
src.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(src.resolve().as_uri())
    pg.wait_for_timeout(500)
    if STILLS:
        for t in STILLS:
            pg.evaluate(f"render({t})")
            pg.screenshot(path=str(OUT / f"_story_{t:05.2f}.jpg"), type="jpeg", quality=92)
    else:
        tmp, final = OUT / "_story_tmp.mp4", OUT / "copernicus-soil-moisture-global-serengeti-story.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for n in range(round(DURATION * FPS)):
            pg.evaluate(f"render({n / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait() == 0:
            tmp.rename(final)
            print("story ok", final)
    b.close()
src.unlink()
