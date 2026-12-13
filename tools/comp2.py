"""Zdjęcia produktów na jednolitym tle (styl jubilerski): jeden produkt, miękkie światło, cień i odbicie.
Użycie: python3 -I tools/comp2.py [wariant] [katalog_wyj] [handle...]   (w ~/venv)
Wynik: img/p-<handle>.jpg 900x1125."""
import os, sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFile, ImageEnhance
from scipy import ndimage
ImageFile.LOAD_TRUNCATED_IMAGES = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/tools/assets/src"
W, H = 900, 1125
# wariant: (kolor środka, kolor brzegu, moc cienia, moc odbicia)
V = {"kamien": ((236, 231, 221), (205, 197, 183), .30, .16),
     "zielen": ((52, 70, 58), (17, 26, 21), .55, .22),
     "perla":  ((252, 250, 246), (222, 216, 205), .22, .12)}
# handle: (plik źródłowy, wysokość produktu jako część kadru, opcjonalny wycinek bez pudełka)
U = "../up/"
P = {
 "matcha-soap": (U+"matcha-soap.png", .46, None), "gyokuro-soap": (U+"gyokuro-soap.png", .46, None),
 "baby-soap": ("baby-cut.png", .40, None), "kakinouruoi-soap": ("kaki-cut.png", .50, None),
 "cream": (U+"cream.png", .46, None), "moisture-cream": (U+"moisture-cream.png", .40, None),
 "moisture-essence": (U+"moisture-essence.png", .70, None), "moisture-lotion": (U+"moisture-lotion.png", .72, None),
 "mens-lotion": (U+"mens-lotion.png", .72, None), "body-lotion": (U+"body-lotion.png", .72, None),
 "squalane": (U+"squalane.png", .68, None), "oilcleansing": (U+"oilcleansing.png", .72, None),
 "pack": (U+"pack.png", .62, None), "stocksolution": (U+"stocksolution.png", .66, None),
 "lactoferrin": (U+"lactoferrin.png", .56, (405, 85, 715, 735)), "phosphorus": (U+"phosphorus.png", .40, (300, 190, 675, 475)),
}
_s = None
def cut(path, box=None):
    im = Image.open(path)
    if box: im = im.crop(box)
    if path.endswith("-cut.png"): im = im.convert("RGBA")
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
    # światło z lewej góry, miękko gasnące w prawy dół; pod produktem jaśniejszy blat
    y, x = np.mgrid[0:H, 0:W].astype("float32")
    d = np.sqrt(((x - W * .30) / (W * 1.05)) ** 2 + ((y - H * .30) / (H * .95)) ** 2).clip(0, 1) ** 1.5
    img = np.array(c0, "float32")[None, None] * (1 - d[..., None]) + np.array(c1, "float32")[None, None] * d[..., None]
    img += np.random.default_rng(7).normal(0, 1.1, (H, W, 1))
    return Image.fromarray(img.clip(0, 255).astype("uint8")).convert("RGBA")
def render(h, var):
    c0, c1, shd, rf = V[var]; src, frac, box = P[h]
    im = cut(f"{A}/{src}", box); hh = int(H * frac); w = int(im.width * hh / im.height)
    if w > W * .66: hh = int(hh * W * .66 / w); w = int(W * .66)
    im = im.resize((w, hh), Image.LANCZOS)
    r, g, b, al = im.split(); rgb = ImageEnhance.Contrast(Image.merge("RGB", (r, g, b))).enhance(1.05)
    im = Image.merge("RGBA", (*rgb.split(), al))
    bg = backdrop(c0, c1); cx = W / 2; base = H * .53 + hh / 2
    # długi miękki cień w prawo (światło z lewej) + ciasny cień kontaktowy
    sil = Image.new("L", bg.size, 0); sil.paste(al.resize((w, max(8, int(hh * .16)))).transpose(Image.FLIP_TOP_BOTTOM), (int(cx - w / 2 + w * .10), int(base - 4)))
    long = Image.new("RGBA", bg.size, (60, 50, 35, 0)); long.putalpha(sil.filter(ImageFilter.GaussianBlur(w * .05 + 8)).point(lambda v: int(v * shd * 1.5)))
    bg.alpha_composite(long)
    sh = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    ew = w * .94; eh = max(10, w * .045)
    d.ellipse((cx - ew / 2, base - eh * .55, cx + ew / 2, base + eh * .6), fill=(40, 32, 20, int(255 * shd * 1.5)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(w * .018 + 4)))
    x = int(cx - w / 2)
    rr = im.transpose(Image.FLIP_TOP_BOTTOM); rh = int(hh * .22); rr = rr.crop((0, 0, w, rh))
    a = np.array(rr); a[:, :, 3] = (a[:, :, 3] * (np.linspace(rf, 0, rh) ** 1.4)[:, None]).astype("uint8")
    bg.alpha_composite(Image.fromarray(a).filter(ImageFilter.GaussianBlur(3)), (x, int(base) - 1))
    bg.alpha_composite(im, (x, int(base - hh)))
    return bg.convert("RGB")
if __name__ == "__main__":
    var = sys.argv[1] if len(sys.argv) > 1 else "perla"
    out = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/img"
    for h in (sys.argv[3:] or P):
        render(h, var).save(f"{out}/p-{h}.jpg", quality=88); print("ok", h)
