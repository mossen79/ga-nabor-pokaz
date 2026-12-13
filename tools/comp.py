"""Montaż produktów na tłach spa. Użycie: python3 -I tools/comp.py  (z katalogu repo, w ~/venv)
Źródła: tools/assets/src, tła: tools/assets/bg (1024x1280). Wynik: img/p-<handle>.jpg 900x1125."""
import os, sys, numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFile
from scipy import ndimage
ImageFile.LOAD_TRUNCATED_IMAGES = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/tools/assets"; OUT = f"{ROOT}/img"
BASE = {"basalt": 0.775, "trav": 0.705, "slate": 0.76}
# handle: (plik źródłowy, tło, wysokość produktu w px, cień, odbicie)
P = {
 "gyokuro-soap":     ("gyokuro-soap--photo1070.jpg", "basalt", 330, .6, .2),
 "baby-soap":        ("baby-cut.png", "trav", 300, .4, 0),
 "kakinouruoi-soap": ("kaki-cut.png", "slate", 430, .55, .12),
 "moisture-lotion":  ("moisture-lotion--photo2210.jpg", "trav", 620, .38, 0),
 "mens-lotion":      ("mens-lotion--photo2215.jpg", "basalt", 620, .6, .2),
 "body-lotion":      ("body-lotion--photo1014.jpg", "slate", 620, .6, .18),
 "squalane":         ("squalane--photo2216.jpg", "trav", 620, .38, 0),
 "oilcleansing":     ("oilcleansing--photo2201.jpg", "basalt", 620, .6, .2),
 "moisture-cream":   ("moisture-cream--photo2213.jpg", "slate", 300, .6, .18),
 "pack":             ("pack--photo2503.jpg", "trav", 520, .38, 0),
 "stocksolution":    ("stocksolution--photo5101.jpg", "slate", 560, .6, .18),
 "lactoferrin":      ("lactoferrin--photo3012.jpg", "basalt", 400, .6, .2),
 "phosphorus":       ("phosphorus--photo7001.jpg", "trav", 360, .38, 0),
}
_s = None
def cut(path):
    im = Image.open(path)
    if path.endswith(".png"):
        im = im.convert("RGBA")
    else:
        global _s
        from rembg import remove, new_session
        _s = _s or new_session("isnet-general-use")
        im = im.convert("RGB"); k = max(1, round(1100 / max(im.size)))
        im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
        im = remove(im, session=_s)
    a = np.array(im); m = a[:, :, 3] > 60
    lab, n = ndimage.label(m)
    if n > 1:  # zostaw tylko elementy istotnej wielkości
        sz = ndimage.sum(m, lab, range(1, n + 1)); keep = [i + 1 for i, s in enumerate(sz) if s > 0.08 * sz.max()]
        a[:, :, 3] = np.where(np.isin(lab, keep), a[:, :, 3], 0)
    ys, xs = np.where(a[:, :, 3] > 60)
    return Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def place(bg, im, cx, base, shadow, reflect):
    x = int(cx - im.width / 2); y = int(base - im.height)
    sh = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    ew = im.width * 0.95; eh = max(14, im.width * 0.07)
    d.ellipse((cx - ew / 2, base - eh * 0.55, cx + ew / 2, base + eh * 0.75), fill=(0, 0, 0, int(255 * shadow)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(im.width * 0.035 + 6)))
    if reflect:
        rf = im.transpose(Image.FLIP_TOP_BOTTOM); hh = int(im.height * 0.4); rf = rf.crop((0, 0, rf.width, hh))
        a = np.array(rf); a[:, :, 3] = (a[:, :, 3] * np.linspace(reflect, 0, hh)[:, None]).astype("uint8")
        bg.alpha_composite(Image.fromarray(a).filter(ImageFilter.GaussianBlur(2.5)), (x, int(base) - 2))
    bg.alpha_composite(im, (x, y))
only = sys.argv[1:]
for h, (src, bgn, hh, shd, rf) in P.items():
    if only and h not in only: continue
    im = cut(f"{A}/src/{src}")
    w = int(im.width * hh / im.height)
    if w > 760: hh = int(hh * 760 / w); w = 760
    im = im.resize((w, hh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    r, g, b, al = im.split(); rgb = ImageEnhance.Brightness(Image.merge("RGB", (r, g, b))).enhance(0.93 if bgn != "trav" else 1.0)
    im = Image.merge("RGBA", (*rgb.split(), al))
    bg = Image.open(f"{A}/bg/{bgn}.png").convert("RGBA")
    place(bg, im, bg.width / 2, bg.height * BASE[bgn], shd, rf)
    bg.convert("RGB").resize((900, 1125), Image.LANCZOS).save(f"{OUT}/p-{h}.jpg", quality=86)
    print("ok", h, im.size)
