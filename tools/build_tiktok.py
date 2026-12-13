"""Paczka TikTok Shop: zdjęcia 1:1 (główne na białym tle + wersja spa) i produkty.xlsx."""
import os, sys, json, csv, importlib.util
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0], "__none__"]
spec = importlib.util.spec_from_file_location("comp", f"{R}/tools/comp.py"); comp = importlib.util.module_from_spec(spec); spec.loader.exec_module(comp)
P = json.load(open(f"{R}/tools/produkty.json", encoding="utf-8"))
SRC = {h: v[0] for h, v in comp.P.items()}
SRC.update({"cream": "cream-cut.png", "moisture-essence": "essence-cut.png", "matcha-soap": "matcha-cut.png"})
O = f"{R}/tiktok-shop"; os.makedirs(f"{O}/img", exist_ok=True)
for p in P:
    h = p["h"]; im = comp.cut(f"{R}/tools/assets/src/{SRC[h]}")
    k = min(960 / im.width, 960 / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    bg = Image.new("RGBA", (1200, 1200), "white"); bg.alpha_composite(im, ((1200 - im.width) // 2, (1200 - im.height) // 2))
    bg.convert("RGB").save(f"{O}/img/{h}-1-glowne.jpg", quality=90)
    s = Image.open(f"{R}/img/p-{h}.jpg"); s = s.crop((0, 110, 900, 1010)).resize((1200, 1200), Image.LANCZOS); s.save(f"{O}/img/{h}-2-spa.jpg", quality=88)
rows = {r["Handle"]: r for r in csv.DictReader(open(os.path.expanduser("~/rainbow-os/shopify_import.csv"), encoding="utf-8")) if r.get("Title")}
KAT = {"mydla": "Beauty & Personal Care > Bath & Body Care > Soap", "kremy": "Beauty & Personal Care > Skincare > Moisturizers", "esencje": "Beauty & Personal Care > Skincare > Serums & Toners", "olejki": "Beauty & Personal Care > Skincare > Face Oils, Cleansers & Masks", "suplementy": "Health > Food Supplements (osobna kwalifikacja)"}
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
wb = Workbook(); ws = wb.active; ws.title = "Produkty"
H = ["Lp.", "SKU", "Nazwa produktu (PL, tytuł oferty)", "Nazwa oryginalna", "Opis (PL)", "Kategoria (propozycja)", "Cena brutto (zł)", "Pojemność / waga netto", "Waga paczki (g)", "Nr zgłoszenia CPNP", "Zdjęcie główne", "Zdjęcie dodatkowe", "Uwagi"]
ws.append(H)
for i, p in enumerate(P, 1):
    r = rows[p["h"]]; sup = p["g"] == "suplementy"
    ws.append([i, r.get("Variant SKU") or p["h"].upper(), f'G&A Cosmetics {p["pl"]} – {p["n"]}', p["n"], p["d"], KAT[p["g"]], p["c"], "do uzupełnienia z etykiety", "do uzupełnienia", "nie dotyczy (suplement)" if sup else "do wpisania", f'{p["h"]}-1-glowne.jpg', f'{p["h"]}-2-spa.jpg', "Suplement diety: inne przepisy niż kosmetyki (zgłoszenie do GIS), osobna kategoria" if sup else ""])
for c in ws[1]: c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical="top")
for col, w in zip("ABCDEFGHIJKLM", [5, 18, 58, 34, 70, 52, 12, 24, 16, 22, 30, 30, 50]): ws.column_dimensions[col].width = w
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "C2"; wb.save(f"{O}/produkty.xlsx"); print("ok", len(P))
