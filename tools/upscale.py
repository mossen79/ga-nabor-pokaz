"""Powiększa miniatury źródłowe 4x modelem Real-ESRGAN (wagi podaj jako argument). Wynik: tools/assets/up/<handle>.png
Użycie: python3 -I tools/upscale.py /sciezka/RealESRGAN_x4plus.pth"""
import os, sys, torch, numpy as np
from PIL import Image, ImageFile
from spandrel import ModelLoader
ImageFile.LOAD_TRUNCATED_IMAGES = True
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = f"{R}/tools/assets"
SRC = {"matcha-soap": "matcha-soap--photo1040.jpg", "gyokuro-soap": "gyokuro-soap--photo1070.jpg",
 "moisture-cream": "moisture-cream--photo2213.jpg", "moisture-essence": "moisture-essence--photo2212.jpg",
 "moisture-lotion": "moisture-lotion--photo2210.jpg", "mens-lotion": "mens-lotion--photo2215.jpg",
 "body-lotion": "body-lotion--photo1014.jpg", "squalane": "squalane--photo2216.jpg",
 "oilcleansing": "oilcleansing--photo2201.jpg", "pack": "pack--photo2503.jpg",
 "stocksolution": "stocksolution--photo5101.jpg", "lactoferrin": "lactoferrin--photo3012.jpg",
 "phosphorus": "phosphorus--photo7001.jpg", "cream": "cream--photo1204-2.jpg"}
dev = "mps" if torch.backends.mps.is_available() else "cpu"
m = ModelLoader().load_from_file(sys.argv[1]).to(dev).eval()
for h, f in SRC.items():
    im = Image.open(f"{A}/src/{f}").convert("RGB")
    x = torch.from_numpy(np.array(im)).permute(2, 0, 1).float().div(255)[None].to(dev)
    with torch.no_grad(): y = m(x)
    if max(im.size) < 150:  # bardzo małe źródła: drugi przebieg po zmniejszeniu do 2x
        y = torch.nn.functional.interpolate(y, scale_factor=.5, mode="bicubic", antialias=True).clamp(0, 1)
        with torch.no_grad(): y = m(y)
    out = (y[0].clamp(0, 1).permute(1, 2, 0).cpu().numpy() * 255).round().astype("uint8")
    Image.fromarray(out).save(f"{A}/up/{h}.png"); print(h, im.size, "->", out.shape[1], out.shape[0])
