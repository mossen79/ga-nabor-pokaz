"""Buduje sklep.html z tools/produkty.json; style bierze z index.html, żeby obie strony były spójne."""
import json, os, re, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = open(f"{R}/index.html", encoding="utf-8").read()
css = re.search(r"<style>(.*?)</style>", idx, re.S).group(1)
fonts = "\n".join(re.findall(r'<link[^>]+fonts[^>]+>', idx))
ALL = json.load(open(f"{R}/tools/produkty.json", encoding="utf-8"))
P = [p for p in ALL if p["g"] != "suplementy"]  # suplementy czekają na zdjęcia od producenta
BY = {p["h"]: p for p in P}
RIT = ["matcha-soap", "moisture-essence", "cream"]; KROK = ["Oczyść", "Nawilż", "Odżyw"]
G = [("wszystko", "Wszystko"), ("mydla", "Mydła"), ("kremy", "Kremy"), ("esencje", "Esencje i lotiony"), ("olejki", "Olejki i maski")]
GN = dict(G)
e = html.escape
cards = "\n".join(f'''      <article class="product" data-g="{p["g"]}">
        <figure><img src="img/p-{p["h"]}.jpg" alt="{e(p["alt"])}" loading="lazy" width="900" height="1125"></figure>
        <div><small>{GN[p["g"]]}</small><h3>{e(p["n"])}</h3><p class="pl">{e(p["pl"])}</p><p>{e(p["d"])}</p>
          <div class="buy"><b>{p["c"]} zł</b><button class="btn small" type="button" data-h="{p["h"]}">Dodaj do koszyka</button></div></div>
      </article>''' for p in P)
rit = "\n".join(f'''      <li><figure><img src="img/p-{h}.jpg" alt="{e(BY[h]["alt"])}" loading="lazy" width="900" height="1125"></figure>
        <span class="no">Krok {i+1}</span><h3>{k}</h3><p>{e(BY[h]["n"])}</p></li>''' for i, (h, k) in enumerate(zip(RIT, KROK)))
RITJS = json.dumps(RIT)
ritsum = sum(BY[h]["c"] for h in RIT)
filt = "\n".join(f'      <button type="button" class="chip{" on" if k=="wszystko" else ""}" data-f="{k}" aria-pressed="{"true" if k=="wszystko" else "false"}">{v}</button>' for k, v in G)
extra = """
/* sklep: jasna odsłona. Układ: szeroka siatka, zdjęcie na perłowym tle bez ramek, opis pod spodem jak w katalogu jubilera */
:root{
  --paper:#f7f4ee;      /* perłowa biel, tło */
  --card:#ffffff;       /* powierzchnie */
  --ink:#1c2420;        /* głęboka zieleń-czerń, tekst */
  --muted:#6b6f68;      /* tekst pomocniczy */
  --forest:#efeae0;     /* pasy */
  --gold:#8a6a1f;       /* stare złoto, czytelne na jasnym */
  --goldgrad:linear-gradient(135deg,#c9a54a 0%,#a8842e 50%,#7d5f17 100%);
  --line:#ddd6c8;       /* linie */
  color-scheme:light;
}
header{background:rgba(247,244,238,.94);backdrop-filter:blur(8px)}
.brand b{letter-spacing:.06em}
.btn{background:var(--ink);color:var(--paper);font-weight:600;letter-spacing:.04em}
.btn:hover{filter:none;background:var(--gold)}
.btn.ghost{background:none;color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.shophead{padding:84px 0 64px;text-align:center}
.shophead .eyebrow{letter-spacing:.28em}
.shophead h1{font-size:clamp(40px,5.6vw,76px);font-weight:500;max-width:14em;margin:18px auto 0}
.shophead h1 em{font-style:italic;font-weight:500;color:var(--gold)}
.shophead .lead{margin:22px auto 0;font-size:20px}
.rule{width:64px;height:1px;background:var(--gold);margin:34px auto 0}
.by{margin-top:30px;display:inline-flex;gap:14px;align-items:center;text-align:left}
.by img{width:56px;height:56px;border-radius:50%;object-fit:cover;object-position:50% 10%;border:1px solid var(--line)}
.by b{display:block;font-size:16px;font-weight:600}.by span{font-size:14px;color:var(--muted)}
.chips{display:flex;gap:6px 30px;flex-wrap:wrap;justify-content:center;margin:0 0 48px;padding:18px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.chip{font:inherit;font-size:14px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;padding:8px 2px;border:0;border-bottom:1px solid transparent;background:none;color:var(--muted);cursor:pointer}
.chip:hover{color:var(--ink)}
.chip.on{color:var(--ink);border-bottom-color:var(--gold)}
.shop{padding:0 0 104px}
.products{grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:56px 32px}
.product{background:none;border:0;border-radius:0;overflow:visible}
.product[hidden]{display:none}
.product img{height:auto;border-radius:2px;transition:transform .5s ease}
.product figure{overflow:hidden;border-radius:2px}
.product:hover img{transform:scale(1.035)}
.product div{padding:20px 4px 0;align-content:start;flex:1;gap:6px;text-align:center}
.product small{color:var(--gold);letter-spacing:.22em;font-size:12px}
.product h3{font-size:28px;font-weight:600}
.product p{font-size:16px}
.product p.pl{color:var(--ink);font-weight:500;font-size:16px}
.product .buy{display:grid;justify-items:center;gap:14px;padding:12px 0 0;margin-top:auto}
.product .buy b{font-family:var(--display);font-size:28px;font-weight:600;color:var(--ink);line-height:1;font-variant-numeric:lining-nums}
.product .buy .btn{background:none;color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);border-radius:0;padding:12px 26px;font-size:13px;letter-spacing:.16em;text-transform:uppercase}
.product .buy .btn:hover{background:var(--ink);color:var(--paper)}
.cartbtn{border-radius:0;letter-spacing:.14em;text-transform:uppercase;font-size:13px !important}
.cartbtn span{display:inline-block;min-width:22px;margin-left:8px;padding:1px 7px;border-radius:999px;background:var(--paper);color:var(--ink);font-size:12px}
.ritual{background:var(--card);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:72px 0;margin-bottom:64px}
.ritual .top{display:flex;justify-content:space-between;align-items:end;gap:24px;flex-wrap:wrap;margin-bottom:36px}
.ritual h2{font-weight:500;margin-top:12px}
.ritual .top p.sub{color:var(--muted);margin-top:10px;max-width:32em}
.ritual .set{display:grid;justify-items:end;gap:12px}
.ritual .set b{font-family:var(--display);font-size:34px;font-weight:600;line-height:1}
.ritual .set b small{font-family:var(--body);font-size:14px;font-weight:500;color:var(--muted);margin-right:10px;letter-spacing:.04em}
.ritual ol{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.ritual li{display:grid;gap:6px;text-align:center}
.ritual li figure{overflow:hidden;border-radius:2px;margin:0 0 12px}
.ritual li img{width:100%;height:auto}
.ritual .no{font-size:12px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:var(--gold)}
.ritual li h3{font-size:30px;font-weight:600}
.ritual li p{font-size:16px;color:var(--muted)}
@media (max-width:700px){.ritual{padding:48px 0;margin-bottom:44px}.ritual ol{gap:10px}.ritual li h3{font-size:21px}.ritual li p{font-size:13px}.ritual .set{justify-items:start}}
.tiktok{border-top:1px solid var(--line);background:var(--forest);padding:64px 0}
.tiktok .wrap{display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap}
.tiktok h2{font-weight:500}
.tiktok p{color:var(--muted);max-width:34em;margin-top:10px}
.btn[aria-disabled=true]{opacity:.55;cursor:not-allowed;border-radius:0}
dialog{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:2px;padding:34px;width:min(520px,calc(100vw - 32px));box-shadow:0 30px 80px rgba(28,36,32,.25)}
dialog::backdrop{background:rgba(28,36,32,.45)}
dialog h2{font-size:34px;font-weight:500}
dialog ul{list-style:none;padding:0;margin:18px 0;display:grid;gap:10px;font-size:17px}
dialog li{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid var(--line);padding-bottom:10px}
dialog .sum{display:flex;justify-content:space-between;font-weight:700;font-size:20px}
dialog .demo{margin:18px 0;background:var(--forest);color:var(--muted);border-radius:2px;padding:14px 16px;font-size:15px}
dialog .acts{display:flex;gap:12px;flex-wrap:wrap}
dialog .btn{border-radius:0}
@media (max-width:900px){nav a.keep{display:inline-block !important}.shophead{padding:52px 0 32px}.products{gap:44px 20px}}
@media (prefers-reduced-motion:reduce){.product img{transition:none}.product:hover img{transform:none}}
"""
page = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex,nofollow">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sklep G&A Cosmetics</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<style>{css}{extra}</style>
</head>
<body>

<header>
  <div class="wrap bar">
    <a class="brand" href="index.html"><b>G&amp;A Cosmetics</b><span>Uji · Kioto</span></a>
    <nav aria-label="Główna">
      <a class="keep" href="index.html">Nabór dyrektorów</a>
      <a class="keep" href="sklep.html" aria-current="page" style="color:var(--gold);font-weight:700">Sklep</a>
      <button class="btn small cartbtn" type="button" id="koszyk">Koszyk<span id="ile">0</span></button>
    </nav>
  </div>
</header>

<main>
<div class="shophead">
  <div class="wrap">
    <p class="eyebrow">Sklep · {len(P)} produktów</p>
    <h1 style="margin-top:18px">Pielęgnacja z <em>zielonej herbaty z Uji</em></h1>
    <p class="lead">Mydła, kremy, esencje i olejki G&amp;A Cosmetics. Każdy produkt powstaje w Japonii, z herbaty uprawianej w Uji pod Kioto.</p>
    <div class="rule"></div>
    <div class="by">
      <img src="img/klaudia-hero.jpg" alt="Klaudia Kubisz">
      <div><b>Poleca Klaudia Kubisz</b><span>Dyrektor Generalna G&amp;A Cosmetics Polska</span></div>
    </div>
  </div>
</div>

<div class="ritual">
  <div class="wrap">
    <div class="top">
      <div>
        <p class="eyebrow">Rytuał z Uji</p>
        <h2>Trzy kroki, rano i wieczorem</h2>
        <p class="sub">Mydło, esencja i krem: pełna pielęgnacja twarzy w jednym zestawie.</p>
      </div>
      <div class="set"><b><small>Zestaw</small>{ritsum} zł</b><button class="btn small" type="button" id="zestaw">Dodaj zestaw do koszyka</button></div>
    </div>
    <ol>
{rit}
    </ol>
  </div>
</div>

<div class="shop">
  <div class="wrap">
    <div class="chips" role="group" aria-label="Filtr kategorii">
{filt}
    </div>
    <div class="products" id="lista">
{cards}
    </div>
  </div>
</div>

<div class="tiktok">
  <div class="wrap">
    <div>
      <p class="eyebrow">TikTok Shop</p>
      <h2 style="margin-top:12px">Kup prosto z filmu Klaudii</h2>
      <p>Te same produkty będą dostępne w TikTok Shop, z zakupem jednym kliknięciem podczas transmisji na żywo.</p>
    </div>
    <a class="btn ghost" aria-disabled="true" role="link" tabindex="0">Wkrótce w TikTok Shop</a>
  </div>
</div>
</main>

<footer>
  <div class="wrap">
    <span>G&amp;A Cosmetics · kosmetyki z zielonej herbaty z Uji, Kioto</span>
    <span>Wersja pokazowa · ceny i opisy do akceptacji</span>
  </div>
</footer>

<dialog id="okno" aria-labelledby="okno-t">
  <h2 id="okno-t">Koszyk</h2>
  <ul id="poz"></ul>
  <div class="sum"><span>Razem</span><span id="razem">0 zł</span></div>
  <p class="demo">Wersja pokazowa. Zamówienia i płatności nie są jeszcze uruchomione.</p>
  <div class="acts">
    <button class="btn small" type="button" id="zamknij">Wróć do sklepu</button>
    <button class="btn small ghost" type="button" id="wyczysc">Wyczyść koszyk</button>
  </div>
</dialog>

<script>
const P={json.dumps({p["h"]:[p["n"],p["c"]] for p in P},ensure_ascii=False)};
const k={{}};const $=s=>document.querySelector(s);
function rys(){{
  const e=Object.entries(k);let s=0,n=0;
  $('#poz').innerHTML=e.length?'':'<li><span>Koszyk jest pusty.</span></li>';
  e.forEach(([h,q])=>{{s+=q*P[h][1];n+=q;const li=document.createElement('li');
    const a=document.createElement('span');a.textContent=q+' × '+P[h][0];
    const b=document.createElement('span');b.textContent=q*P[h][1]+' zł';li.append(a,b);$('#poz').append(li);}});
  $('#razem').textContent=s+' zł';$('#ile').textContent=n;
}}
document.querySelectorAll('[data-h]').forEach(b=>b.addEventListener('click',()=>{{k[b.dataset.h]=(k[b.dataset.h]||0)+1;rys();b.textContent='Dodano ✓';setTimeout(()=>b.textContent='Dodaj do koszyka',1200);}}));
$('#zestaw').addEventListener('click',ev=>{{{RITJS}.forEach(h=>k[h]=(k[h]||0)+1);rys();ev.target.textContent='Dodano ✓';setTimeout(()=>ev.target.textContent='Dodaj zestaw do koszyka',1200);}});
$('#koszyk').addEventListener('click',()=>{{rys();$('#okno').showModal();}});
$('#zamknij').addEventListener('click',()=>$('#okno').close());
$('#wyczysc').addEventListener('click',()=>{{for(const h in k)delete k[h];rys();}});
document.querySelectorAll('.chip').forEach(c=>c.addEventListener('click',()=>{{
  document.querySelectorAll('.chip').forEach(x=>{{x.classList.toggle('on',x===c);x.setAttribute('aria-pressed',x===c);}});
  document.querySelectorAll('#lista .product').forEach(p=>p.hidden=c.dataset.f!=='wszystko'&&p.dataset.g!==c.dataset.f);
}}));
</script>
</body>
</html>
"""
open(f"{R}/sklep.html", "w", encoding="utf-8").write(page)
print("sklep.html", len(page), "znaków,", len(P), "produktów")
