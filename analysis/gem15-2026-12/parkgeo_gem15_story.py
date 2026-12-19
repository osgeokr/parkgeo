"""Instagram story clip (1080 x 1920, 30 fps, about 10.5 s, no sound) for the GEM-15 v1.1 article.

Usage: python parkgeo_gem15_story.py <page url> <fonts dir> <out dir> [t1 t2 ...]

<page url> is the 2D and 3D page served locally (see parkgeo_gem15_card.py). The camera turns slowly over
Eunpyeong in the surface model, the view then fades to the terrain model at the same camera, so the
apartment blocks sink away, and the three facts come in. With times (seconds) after the three arguments it
only writes still frames for checking.
"""
import subprocess, sys, tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from parkgeo_gem15_social import (BAR, CAM, CREDIT, CTA, DSM_LABEL, DTM_LABEL, FONT, GL_ARGS, GREEN, INK, MUTED,
                                  PLACE, STATS, TITLE, cycle_css, font_faces, open_page, set_model, shot)

URL, FONTS, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3])
STILLS = [float(a) for a in sys.argv[4:]]
SLUG = "google-gem-15-v1-1-elevation-bukhansan"
FPS, DURATION = 30, 10.5
MW, MH = 952, 860
MAP_IN, SWAP_A, SWAP_D = 0.8, 4.6, 1.2          # map fades in; DSM to DTM fade starts and lasts (s)


def bearing(t):
    return CAM["bearing"] - 14 + 28 * t / DURATION   # a slow 28 degree turn over the clip


frames = sorted(set(STILLS)) if STILLS else [n / FPS for n in range(round(DURATION * FPS))]
tmp = Path(tempfile.mkdtemp(prefix="gem15_story_"))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=GL_ARGS)
    pg = open_page(b, URL, MW, MH)
    for m, keep in (("dsm", lambda t: t < SWAP_A + SWAP_D), ("dtm", lambda t: t >= SWAP_A)):
        set_model(pg, m)
        for n, t in enumerate(frames):
            if keep(t):
                (tmp / f"{m}_{n:04d}.jpg").write_bytes(shot(pg, bearing(t)))
    b.close()

stats = "".join(f'<div class="stat" id="s{i}"><span class="big">{a}</span>{t}</div>' for i, (a, t) in enumerate(STATS))
TOP = 590
html = f"""<!doctype html><meta charset="utf-8"><style>{font_faces(FONTS)}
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
h1{{position:absolute;left:64px;top:346px;width:960px;font:700 60px/1.08 "Space Grotesk",sans-serif;letter-spacing:-0.02em}}
.lab{{position:absolute;left:64px;top:{TOP - 66}px;display:flex;align-items:baseline;gap:14px;font-size:27px;color:{MUTED};white-space:nowrap}}
.lab b{{font:700 44px/1 "Space Grotesk",sans-serif;color:{INK};letter-spacing:-0.02em}}
.map{{position:absolute;left:64px;top:{TOP}px;width:{MW}px;height:{MH}px;border-top:3px solid {INK}}}
.map img{{position:absolute;left:0;top:0;width:{MW}px;height:{MH}px;display:block}}
.place{{position:absolute;left:64px;top:{TOP + MH + 14}px;font-size:22px;color:{MUTED}}}
.key{{position:absolute;left:64px;top:{TOP + MH + 52}px;display:flex;align-items:center;gap:14px;font-size:23px;color:{MUTED}}}
.key i{{display:block;width:330px;height:18px;border-radius:2px;background:linear-gradient(90deg,{cycle_css()})}}
.stats{{position:absolute;left:64px;top:{TOP + MH + 106}px;width:952px;display:flex;gap:26px}}
.stat{{flex:1;border-top:5px solid {INK};padding-top:10px;font-size:23px;line-height:1.3}}
.stat .big{{display:block;font:700 50px/1 "Space Grotesk",sans-serif;letter-spacing:-0.02em;color:{GREEN};margin-bottom:5px}}
.cta{{position:absolute;left:64px;top:{TOP + MH + 268}px;font:700 23px/1 "JetBrains Mono",monospace;letter-spacing:0.06em}}
.cred{{position:absolute;left:64px;top:{TOP + MH + 308}px;width:952px;font-size:18px;line-height:1.4;color:{MUTED}}}
</style>
{BAR}
<h1 id="h1">{TITLE}</h1>
<div class="lab" id="ldsm"><b>{DSM_LABEL[0]}</b><span>{DSM_LABEL[1]}</span></div>
<div class="lab" id="ldtm"><b>{DTM_LABEL[0]}</b><span>{DTM_LABEL[1]}</span></div>
<div class="map" id="map"><img id="dsm" alt=""><img id="dtm" alt=""></div>
<div class="place" id="place">{PLACE}, in 3D</div>
<div class="key" id="key">Height, colours repeat every 100 m<span>0 m</span><i></i><span>100 m</span></div>
<div class="stats">{stats}</div>
<div class="cta" id="cta">{CTA}</div>
<div class="cred" id="cred">{CREDIT}</div>
<script>
const $ = id => document.getElementById(id);
const ease = x => {{ x = Math.max(0, Math.min(1, x)); return 1 - Math.pow(1 - x, 3); }};
const ramp = (t, a, d) => ease((t - a) / d);
function fade(el, p, dy) {{ el.style.opacity = p; el.style.transform = 'translateY(' + ((1 - p) * dy) + 'px)'; }}
window.render = async (t, dsm, dtm) => {{
  fade($('h1'), ramp(t, 0.2, 0.7), 24);
  const show = ramp(t, {MAP_IN}, 0.7), swap = ramp(t, {SWAP_A}, {SWAP_D});
  $('map').style.opacity = show;
  $('dsm').style.opacity = 1; $('dtm').style.opacity = swap;
  const jobs = [];
  for (const [id, src] of [['dsm', dsm], ['dtm', dtm]]) {{
    const im = $(id);
    if (src) {{ if (!im.src.endsWith(src)) {{ im.src = src; jobs.push(im.decode()); }} }}
    else im.style.opacity = id === 'dtm' ? 0 : 1;
  }}
  await Promise.all(jobs);
  $('ldsm').style.opacity = ramp(t, 1.1, 0.5) * (1 - swap);
  $('ldtm').style.opacity = swap;
  fade($('place'), ramp(t, 1.4, 0.6), 0);
  fade($('key'), ramp(t, 1.4, 0.6), 0);
  for (let i = 0; i < 3; i++) fade($('s' + i), ramp(t, 7.4 + i * 0.3, 0.6), 20);
  fade($('cta'), ramp(t, 8.6, 0.6), 12);
  $('cred').style.opacity = ramp(t, 8.6, 0.6);
}};
render(0);
</script>"""

OUT.mkdir(parents=True, exist_ok=True)
src = OUT / "_story.html"
src.write_text(html, encoding="utf-8")


def frame_args(n):
    d, m = tmp / f"dsm_{n:04d}.jpg", tmp / f"dtm_{n:04d}.jpg"
    return [d.resolve().as_uri() if d.exists() else None, m.resolve().as_uri() if m.exists() else None]


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(src.resolve().as_uri())
    pg.wait_for_timeout(500)
    if STILLS:
        for n, t in enumerate(frames):
            pg.evaluate("a => render(a[0], a[1], a[2])", [t] + frame_args(n))
            pg.screenshot(path=str(OUT / f"_story_{t:05.2f}.jpg"), type="jpeg", quality=92)
    else:
        part, final = OUT / "_story_tmp.mp4", OUT / f"{SLUG}-story.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(part)], stdin=subprocess.PIPE)
        for n, t in enumerate(frames):
            pg.evaluate("a => render(a[0], a[1], a[2])", [t] + frame_args(n))
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait() == 0:
            part.rename(final)
            print("story ok", final)
    b.close()
src.unlink()
for f in tmp.glob("*.jpg"):
    f.unlink()
tmp.rmdir()
