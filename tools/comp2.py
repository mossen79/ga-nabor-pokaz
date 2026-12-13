"""Zdjęcia produktów na jednolitym tle (styl jubilerski): jeden produkt, miękkie światło, cień i odbicie.
Użycie: python3 -I tools/comp2.py [wariant] [katalog_wyj] [handle...]   (w ~/venv)
Wynik: img/p-<handle>.jpg 900x1125."""
import os, sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFile
from scipy import ndimage
ImageFile.LOAD_TRUNCATED_IMAGES = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/tools/assets/src"
W, H = 900, 1125
# wariant: (kolor środka, kolor brzegu, moc cienia, moc odbicia)
V = {"kamien": ((236, 231, 221), (205, 197, 183), .30, .16),
     "zielen": ((52, 70, 58), (17, 26, 21), .55, .22),
     "perla":  ((250, 248, 244), (226, 221, 212), .22, .14)}
# handle: (plik, wysokość produktu jako część kadru)
P = {
 "matcha-soap": ("matcha-cut.png", .34), "gyokuro-soap": ("gyokuro-soap--photo1070.jpg", .34),
 "baby-soap": ("baby-cut.png", .32), "kakinouruoi-soap": ("kaki-cut.png", .40),
 "cream": ("cream-cut.png", .36), "moisture-cream": ("moisture-cream--photo2213.jpg", .32),
 "moisture-essence": ("essence-cut.png", .52), "moisture-lotion": ("moisture-lotion--photo2210.jpg", .54),
 "mens-lotion": ("mens-lotion--photo2215.jpg", .54), "body-lotion": ("body-lotion--photo1014.jpg", .54),
 "squalane": ("squalane--photo2216.jpg", .50), "oilcleansing": ("oilcleansing--photo2201.jpg", .54),
 "pack": ("pack--photo2503.jpg", .46), "stocksolution": ("stocksolution--photo5101.jpg", .48),
 "lactoferrin": ("lactoferrin--photo3012.jpg", .40), "phosphorus": ("phosphorus--photo7001.jpg", .36),
}
_s = None
def cut(path):
    im = Image.open(path)
    if path.endswith(".png"): im = im.convert("RGBA")
    else:
        global _s
        from rembg import remove, new_session
        _s = _s or new_session("isnet-general-use")
        im = im.convert("RGB"); k = max(1, round(1100 / max(im.size)))
        im = remove(im.resize((im.width * k, im.height * k), Image.LANCZOS), session=_s)
    a = np.array(im); m = a[:, :, 3] > 60
    lab, n = ndimage.label(m)
    if n > 1:
        sz = ndimage.sum(m, lab, range(1, n + 1)); keep = [i + 1 for i, s in enumerate(sz) if s > 0.08 * sz.max()]
        a[:, :, 3] = np.where(np.isin(lab, keep), a[:, :, 3], 0)
    # lekko zwęź maskę, żeby zdjąć jasną obwódkę po wycięciu
    al = Image.fromarray(a[:, :, 3]).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    a[:, :, 3] = np.array(al)
    ys, xs = np.where(a[:, :, 3] > 60)
    return Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def backdrop(c0, c1):
    y, x = np.mgrid[0:H, 0:W].astype("float32")
    d = np.sqrt(((x - W / 2) / (W * .75)) ** 2 + ((y - H * .46) / (H * .70)) ** 2).clip(0, 1) ** 1.6
    img = np.array(c0, "float32")[None, None] * (1 - d[..., None]) + np.array(c1, "float32")[None, None] * d[..., None]
    img += np.random.default_rng(7).normal(0, 1.1, (H, W, 1))  # delikatne ziarno przeciw pasmom
    return Image.fromarray(img.clip(0, 255).astype("uint8")).convert("RGBA")
def render(h, var):
    c0, c1, shd, rf = V[var]; src, frac = P[h]
    im = cut(f"{A}/{src}"); hh = int(H * frac); w = int(im.width * hh / im.height)
    if w > W * .62: hh = int(hh * W * .62 / w); w = int(W * .62)
    im = im.resize((w, hh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 50, 2))
    bg = backdrop(c0, c1); cx = W / 2; base = H * .50 + hh / 2
    sh = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    ew = w * .92; eh = max(12, w * .06)
    d.ellipse((cx - ew / 2, base - eh * .5, cx + ew / 2, base + eh * .7), fill=(0, 0, 0, int(255 * shd)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(w * .03 + 5)))
    big = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.ellipse((cx - w * .8, base - 10, cx + w * .8, base + w * .22), fill=(0, 0, 0, int(255 * shd * .28)))
    bg.alpha_composite(big.filter(ImageFilter.GaussianBlur(w * .12 + 10)))
    x = int(cx - w / 2)
    r = im.transpose(Image.FLIP_TOP_BOTTOM); rh = int(hh * .32); r = r.crop((0, 0, w, rh))
    a = np.array(r); a[:, :, 3] = (a[:, :, 3] * (np.linspace(rf, 0, rh) ** 1.3)[:, None]).astype("uint8")
    bg.alpha_composite(Image.fromarray(a).filter(ImageFilter.GaussianBlur(2)), (x, int(base) - 1))
    bg.alpha_composite(im, (x, int(base - hh)))
    return bg.convert("RGB")
if __name__ == "__main__":
    var = sys.argv[1] if len(sys.argv) > 1 else "kamien"
    out = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/img"
    for h in (sys.argv[3:] or P):
        render(h, var).save(f"{out}/p-{h}.jpg", quality=88); print("ok", h)
