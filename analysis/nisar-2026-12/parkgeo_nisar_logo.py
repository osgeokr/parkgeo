"""Put the ParkGeo logo on a two-panel NISAR figure for the article (English).

Usage: python parkgeo_nisar_logo.py <panels png> <fonts dir> <out png>

<panels png> comes from hero_two_panel.py: two maps on the same extent, each with a black footer strip
(sensor name and date on the left, scale bar and north arrow on the right). The logo goes into the footer
of the right panel, between the label and the scale bar, in the light-on-dark colours of the site header.
Fonts: Space Grotesk 700 and JetBrains Mono 500/700 (woff2, as in ../oryx-2026-12/fonts).
Requires: pillow, fonttools, brotli
"""
import io, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

src, fonts, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
X_FRAC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.714   # logo left edge, as a fraction of the image width


def font(name, size):
    f = TTFont(fonts / name); f.flavor = None
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    return ImageFont.truetype(buf, size)


im = Image.open(src).convert("RGB")
W, H = im.size
S = 3
fh = round(H * 0.11)                       # footer height of hero_two_panel.py
word_px = round(fh * 0.38)
lg = Image.new("RGBA", (round(W * 0.2) * S, fh * S), (0, 0, 0, 0))
d = ImageDraw.Draw(lg)
f_word = font("space-grotesk-latin-700-normal.woff2", word_px * S)
f_sub = font("jetbrains-mono-latin-500-normal.woff2", round(word_px * 0.30) * S)
f_subb = font("jetbrains-mono-latin-700-normal.woff2", round(word_px * 0.30) * S)
yb = round(fh * 0.56) * S                   # baseline of the word
x = 0
for ch in "parkgeo":                        # letter spacing of -0.05 em, as on the site
    d.text((x, yb), ch, font=f_word, fill=(255, 255, 255), anchor="ls")
    x += d.textlength(ch, font=f_word) - 0.05 * word_px * S
x += 0.05 * word_px * S + 4 * S
d.rectangle([x, yb - 0.73 * word_px * S, x + round(word_px * 0.23) * S, yb], fill=(30, 158, 98))
ys = yb + round(word_px * 0.22) * S
d.text((2 * S, ys), ">", font=f_sub, fill=(61, 220, 132), anchor="lt")
xs = 2 * S + d.textlength("> ", font=f_sub)
d.text((xs, ys), "protected area", font=f_sub, fill=(255, 255, 255), anchor="lt")
xs += d.textlength("protected area ", font=f_sub)
tw = d.textlength("tech news", font=f_subb); pad = 5 * S
bb = f_subb.getbbox("tech news")
d.rectangle([xs, ys - 3 * S, xs + tw + 2 * pad, ys + bb[3] + 3 * S], fill=(61, 220, 132))
d.text((xs + pad, ys), "tech news", font=f_subb, fill=(12, 42, 32), anchor="lt")
lg = lg.resize((lg.width // S, lg.height // S), Image.LANCZOS)
im.paste(lg, (round(W * X_FRAC), H - fh), lg)
im.save(out)
print(out, im.size)
