"""Buduje sklep.html z tools/produkty.json; style bierze z index.html, żeby obie strony były spójne."""
import json, os, re, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = open(f"{R}/index.html", encoding="utf-8").read()
css = re.search(r"<style>(.*?)</style>", idx, re.S).group(1)
fonts = "\n".join(re.findall(r'<link[^>]+fonts[^>]+>', idx))
P = json.load(open(f"{R}/tools/produkty.json", encoding="utf-8"))
G = [("wszystko", "Wszystko"), ("mydla", "Mydła"), ("kremy", "Kremy"), ("esencje", "Esencje i lotiony"), ("olejki", "Olejki i maski"), ("suplementy", "Suplementy")]
GN = dict(G)
e = html.escape
cards = "\n".join(f'''      <article class="product" data-g="{p["g"]}">
        <img src="img/p-{p["h"]}.jpg" alt="{e(p["alt"])}" loading="lazy" width="900" height="1125">
        <div><small>{GN[p["g"]]}</small><h3>{e(p["n"])}</h3><p class="pl">{e(p["pl"])}</p><p>{e(p["d"])}</p>
          <div class="buy"><b>{p["c"]} zł</b><button class="btn small" type="button" data-h="{p["h"]}">Dodaj do koszyka</button></div></div>
      </article>''' for p in P)
filt = "\n".join(f'      <button type="button" class="chip{" on" if k=="wszystko" else ""}" data-f="{k}" aria-pressed="{"true" if k=="wszystko" else "false"}">{v}</button>' for k, v in G)
extra = """
/* sklep */
.shophead{padding:64px 0 28px}
.shophead h1{font-size:clamp(40px,5.4vw,72px)}
.shophead h1 em{font-style:italic;font-weight:500;background:var(--goldgrad);-webkit-background-clip:text;background-clip:text;color:transparent}
.shophead .lead{margin-top:20px}
.by{margin-top:26px;display:flex;gap:16px;align-items:center}
.by img{width:64px;height:64px;border-radius:50%;object-fit:cover;object-position:50% 10%;border:1px solid var(--gold)}
.by b{display:block;font-size:18px}.by span{font-size:15px;color:var(--muted)}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0 34px}
.chip{font:inherit;font-size:16px;font-weight:500;padding:10px 18px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.chip:hover{border-color:var(--gold)}
.chip.on{background:var(--goldgrad);color:#000;border-color:transparent;font-weight:700}
.shop{padding:0 0 88px}
.products{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}
.product[hidden]{display:none}
.product img{height:auto}
.product div{align-content:start;flex:1}
.product h3{font-size:27px}
.product p.pl{color:var(--ink);font-weight:500}
.product .buy{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0 0;margin-top:auto;flex-wrap:wrap}
.product .buy b{font-family:var(--display);font-size:32px;color:var(--gold);line-height:1}
.cartbtn span{display:inline-block;min-width:22px;margin-left:6px;padding:1px 7px;border-radius:999px;background:#000;color:var(--gold);font-size:13px}
.tiktok{border-top:1px solid var(--line);background:var(--forest);padding:56px 0}
.tiktok .wrap{display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap}
.tiktok p{color:var(--muted);max-width:34em;margin-top:10px}
.btn[aria-disabled=true]{opacity:.55;cursor:not-allowed}
dialog{background:var(--card);color:var(--ink);border:1px solid var(--gold);border-radius:12px;padding:30px;width:min(520px,calc(100vw - 32px))}
dialog::backdrop{background:rgba(0,0,0,.7)}
dialog h2{font-size:34px}
dialog ul{list-style:none;padding:0;margin:18px 0;display:grid;gap:10px;font-size:17px}
dialog li{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid var(--line);padding-bottom:10px}
dialog .sum{display:flex;justify-content:space-between;font-weight:700;font-size:20px}
dialog .demo{margin:18px 0;background:rgba(212,175,55,.12);color:var(--gold);border-radius:8px;padding:14px 16px;font-size:16px}
dialog .acts{display:flex;gap:12px;flex-wrap:wrap}
@media (max-width:900px){nav a.keep{display:inline-block !important}}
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
      <a class="keep" href="sklep.html" aria-current="page" style="color:var(--gold)">Sklep</a>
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
    <div class="by">
      <img src="img/klaudia-hero.jpg" alt="Klaudia Kubisz">
      <div><b>Poleca Klaudia Kubisz</b><span>Dyrektor Generalna G&amp;A Cosmetics Polska</span></div>
    </div>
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
