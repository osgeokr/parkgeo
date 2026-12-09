"""Make light JPEG copies of article hero images for link previews.

WhatsApp and some other messaging apps skip og:image files larger than
about 300 KB. For every post's `image`, this writes a 1200 px wide JPEG to
static/images/og/<name>.jpg, which layouts/baseof.html uses for og:image.

Run from the repository root:  python3 tools/make_og_images.py
"""
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static/images/og"
LIMIT = 250 * 1024
OUT.mkdir(parents=True, exist_ok=True)

for post in sorted((ROOT / "content/posts").glob("*.md")):
    m = re.search(r'^image:\s*"?([^"\n]+)"?\s*$', post.read_text(encoding="utf-8"), re.M)
    if not m:
        continue
    src = ROOT / "static" / m.group(1).lstrip("/")
    dst = OUT / f"{src.stem}.jpg"
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        im = im.convert("RGBA")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    for q in (85, 80, 75, 70, 65, 60):
        im.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
        if dst.stat().st_size <= LIMIT:
            break
    print(f"{dst.relative_to(ROOT)}  {im.size[0]}x{im.size[1]}  {dst.stat().st_size // 1024} KB  q={q}")
