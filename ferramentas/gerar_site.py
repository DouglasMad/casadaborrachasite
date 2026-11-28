"""
Gera o site da Casa da Borracha a partir de produtos.json.

Uso:  python ferramentas/gerar_site.py
Saída: raiz do projeto (envie tudo para a hospedagem; a pasta ferramentas/ fica bloqueada pelo .htaccess)

Para adicionar/editar produtos: edite ferramentas/produtos.json
(coloque a foto em img/produtos/) e rode o script de novo.
"""
import json, os, html, unicodedata, re, hashlib
from urllib.parse import quote
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT  # o site fica na raiz do projeto
DATA = json.load(open(os.path.join(ROOT, "ferramentas", "produtos.json"), encoding="utf-8"))

# ---------------------------------------------------------------- config
SITE_URL = "https://www.casadaborrachajpa.com.br"
WHATS = "5521972545852"
WHATS_FMT = "(21) 97254-5852"
INSTAGRAM = "https://www.instagram.com/casadaborrachajpa/"
INSTAGRAM_USER = "@casadaborrachajpa"
LOJAS = [
    {
        "id": "anil", "nome": "Loja Anil",
        "rua": "Estrada do Engenho D'Água, 154", "bairro": "Anil", "cep": "22765-240",
        "tels": ["(21) 3882-3380"],
        "horario": [("Segunda a sexta", "8h às 18h"), ("Sábado", "8h às 13h")],
        "oh": ["Mo-Fr 08:00-18:00", "Sa 08:00-13:00"],
    },
    {
        "id": "tijuca", "nome": "Loja Tijuca",
        "rua": "Rua Conde de Bonfim, 519 – Loja B", "bairro": "Tijuca", "cep": "20520-051",
        "tels": ["(21) 2268-5181", "(21) 2268-6988"],
        "horario": [("Segunda a sexta", "9h às 18h"), ("Sábado", "9h às 13h")],
        "oh": ["Mo-Fr 09:00-18:00", "Sa 09:00-13:00"],
    },
]
DESTAQUES = [
    "Botas de Borracha", "Capacete MSA", "Cones", "Fita Antiderrapante",
    "Piso Moeda", "Mangueira de Jardim", "Rodízio com Trava Pneu Maciço", "Contentor 120 e 240 L",
]
BUSCAS_RAPIDAS = ["Bota de borracha", "Fita antiderrapante", "Piso moeda", "Cones", "Rodízio", "Espuma"]

CATS = DATA["categorias"]
# produtos que aparecem em duas categorias (ex.: Espuma Expansiva) contam uma vez só
TOTAL = len({p["nome"] for c in CATS for p in c["produtos"]})
ANO = date.today().year

e = lambda s: html.escape(str(s), quote=True)


def wa_link(msg):
    return f"https://wa.me/{WHATS}?text={quote(msg)}"


def tel_link(t):
    return "tel:+55" + re.sub(r"\D", "", t)


def maps_query(l):
    return f"{l['rua'].split(' – ')[0]}, {l['bairro']}, Rio de Janeiro - RJ, {l['cep']}"


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


# ---------------------------------------------------------------- ícones (SVG inline)
I = {
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.27-.2-.57-.35m-5.42 7.4h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89a11.82 11.82 0 0 0-3.48-8.41"/></svg>',
    "truck": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.62l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>',
    "store": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/><path d="M22 7v3a2 2 0 0 1-2 2a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 16 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 12 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 8 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 4 12a2 2 0 0 1-2-2V7"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/><path d="M8 12h.01M12 12h.01M16 12h.01"/></svg>',
    "building": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 5-5.5 10.2-7.4 11.8a1 1 0 0 1-1.2 0C9.5 20.2 4 15 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.9.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "plus": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>',
    "list": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1"/><path d="M9 12h6M9 16h6"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/></svg>',
    "x": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>',
}


# ---------------------------------------------------------------- partes comuns
def asset_v(rel):
    """Versão curta (hash) do arquivo, para o navegador baixar de novo quando ele mudar."""
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def make_og_images():
    """Gera as imagens de prévia (WhatsApp/Facebook), 1200x630 em JPG. Precisa do Pillow (pip install pillow)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Aviso: Pillow não instalado — imagens de prévia (img/og/) não foram atualizadas.")
        return
    W, H, NAVY, YEL = 1200, 630, (10, 31, 92), (255, 194, 26)
    os.makedirs(os.path.join(ROOT, "img", "og"), exist_ok=True)
    mascote = Image.open(os.path.join(ROOT, "assets", "mascote.png")).convert("RGBA")

    def font(size, bold=True):
        for f in (["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"] if bold
                  else ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]):
            for d in ("", "C:/Windows/Fonts/", "/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/"):
                try:
                    return ImageFont.truetype(d + f, size)
                except OSError:
                    pass
        return ImageFont.load_default()

    def wrap(d, text, f, maxw):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur); cur = w
        return lines + [cur]

    def base(titulo, maxw):
        im = Image.new("RGB", (W, H), NAVY)
        d = ImageDraw.Draw(im)
        for x in range(-H, W, 60):  # faixa zebrada amarela no rodapé
            d.polygon([(x, H), (x + 30, H), (x + 30 + 24, H - 24), (x + 24, H - 24)], fill=YEL)
        m = mascote.resize((96, 94), Image.LANCZOS)
        im.paste(m, (60, 56), m)
        d.text((172, 70), "CASA DA", font=font(30), fill=(255, 255, 255))
        d.text((172, 102), "BORRACHA", font=font(40), fill=YEL)
        y, f = 220, font(64)
        for ln in wrap(d, titulo, f, maxw):
            d.text((60, y), ln, font=f, fill=(255, 255, 255)); y += 76
        d.text((60, y + 18), "Anil · Tijuca · Rio de Janeiro", font=font(28, False), fill=(200, 210, 235))
        d.text((60, 520), "Orçamento pelo WhatsApp", font=font(30), fill=YEL)
        return im

    def card(im, src, box):
        x, y, w, h = box
        ImageDraw.Draw(im).rounded_rectangle((x, y, x + w, y + h), 28, fill=(255, 255, 255))
        pic = Image.open(os.path.join(ROOT, src)).convert("RGB")
        pic.thumbnail((w - 40, h - 40), Image.LANCZOS)
        im.paste(pic, (x + (w - pic.width) // 2, y + (h - pic.height) // 2))

    for c in CATS:
        im = base(c["nome"], 520)
        card(im, c["capa"], (660, 60, 480, 480))
        im.save(os.path.join(ROOT, "img", "og", f"{c['slug']}.jpg"), quality=85)
    im = base("Borracha, EPI e sinalização", 440)
    card(im, "img/hero/epi.webp", (540, 40, 620, 268))
    card(im, "img/hero/pisos.webp", (540, 322, 620, 268))
    im.save(os.path.join(ROOT, "img", "og", "site.jpg"), quality=85)


def head(title, desc, path, extra="", og="site"):
    canon = SITE_URL + "/" + ("" if path == "index.html" else path)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Casa da Borracha">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/img/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a1f5c">
<link rel="icon" type="image/png" href="favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..100,400..900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css?v={CSS_V}">
{extra}</head>
<body>
{sprite()}
"""


SPRITE_ICONS = ("wa", "plus")  # ícones repetidos em todos os cards viram <use>, deixando o HTML menor


def sprite():
    syms = "".join(I[k].replace("<svg ", f'<symbol id="i-{k}" ', 1).replace(' aria-hidden="true"', "").replace("</svg>", "</symbol>")
                   for k in SPRITE_ICONS)
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{syms}</svg>'


def use(k):
    return f'<svg aria-hidden="true"><use href="#i-{k}"/></svg>'


def header(active=""):
    def nav(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f"""<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<div class="topbar">
  <div class="wrap topbar-in">
    <span class="tb-item">{I['truck']} Entregamos em todo o Rio · Enviamos para todo o Brasil</span>
    <span class="tb-item tb-right">{I['phone']} Anil <a href="{tel_link(LOJAS[0]['tels'][0])}">{LOJAS[0]['tels'][0]}</a> · Tijuca <a href="{tel_link(LOJAS[1]['tels'][0])}">{LOJAS[1]['tels'][0]}</a></span>
  </div>
</div>
<header class="header">
  <div class="wrap header-in">
    <a class="brand" href="index.html" aria-label="Casa da Borracha – início">
      <img src="assets/mascote.png" alt="" width="44" height="43">
      <span class="brand-name">Casa da <b>Borracha</b></span>
    </a>
    <nav class="nav" id="menu" aria-label="Principal">
      {nav("produtos.html", "Produtos", "produtos")}
      {nav("index.html#categorias", "Categorias", "categorias")}
      {nav("index.html#sobre", "Sobre", "sobre")}
      {nav("index.html#lojas", "Lojas", "lojas")}
    </nav>
    <a class="btn btn-wa header-cta" href="{wa_link('Olá! Vim pelo site e gostaria de um orçamento.')}" target="_blank" rel="noopener">{I['wa']}<span>Orçamento</span></a>
    <button class="menu-btn" aria-controls="menu" aria-expanded="false" aria-label="Abrir menu">{I['menu']}</button>
  </div>
</header>
<main id="conteudo">
"""


def footer():
    cats = "".join(f'<li><a href="{c["slug"]}.html">{e(c["nome"])}</a></li>' for c in CATS)
    lojas = "".join(
        f'<li><strong>{e(l["nome"])}</strong><br>{e(l["rua"])} – {e(l["bairro"])}<br>CEP {e(l["cep"])}<br>'
        + " / ".join(f'<a href="{tel_link(t)}">{t}</a>' for t in l["tels"]) + "</li>"
        for l in LOJAS)
    return f"""</main>
<footer class="footer">
  <div class="hazard" aria-hidden="true"></div>
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="brand brand-light" href="index.html"><img src="assets/mascote.png" alt="" width="44" height="43"><span class="brand-name">Casa da <b>Borracha</b></span></a>
      <p>Borracha, EPIs, sinalização e materiais para empresas, condomínios, obras e para a sua casa. Duas lojas no Rio de Janeiro, entrega em todo o Rio e envio para todo o Brasil por transportadora.</p>
      <a class="btn btn-wa" href="{wa_link('Olá! Vim pelo site e gostaria de um orçamento.')}" target="_blank" rel="noopener">{I['wa']}<span>{WHATS_FMT}</span></a>
      <a class="footer-ig" href="{INSTAGRAM}" target="_blank" rel="noopener">{I['ig']}<span>{INSTAGRAM_USER}</span></a>
    </div>
    <div><h3>Categorias</h3><ul class="footer-cats">{cats}</ul></div>
    <div><h3>Nossas lojas</h3><ul class="footer-lojas">{lojas}</ul></div>
  </div>
  <div class="wrap footer-bottom">
    <span>© {ANO} Casa da Borracha. Todos os direitos reservados.</span>
    <span>Site por <a href="https://spsuporte.pt" target="_blank" rel="noopener">SP Suporte</a></span>
  </div>
</footer>
{quote_ui()}
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
<script defer src="/_vercel/insights/script.js"></script>
<script src="assets/app.js?v={JS_V}" defer></script>
</body>
</html>
"""


def quote_ui():
    return f"""<button class="fab" id="fab" aria-label="Abrir lista de orçamento">
  <span class="fab-wa">{I['wa']}</span>
  <span class="fab-list">{I['list']}<span class="fab-txt">Meu orçamento</span><span class="fab-count" id="fab-count">0</span></span>
</button>
<div class="drawer" id="drawer" hidden>
  <div class="drawer-backdrop" data-close></div>
  <aside class="drawer-panel" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
    <header class="drawer-head">
      <h2 id="drawer-title">Meu orçamento</h2>
      <button class="icon-btn" data-close aria-label="Fechar">{I['x']}</button>
    </header>
    <p class="drawer-hint">Monte sua lista e envie tudo de uma vez pelo WhatsApp. A gente responde com preços e disponibilidade.</p>
    <ul class="drawer-list" id="drawer-list"></ul>
    <div class="drawer-opts">
      <label for="drawer-modo">Como prefere receber?</label>
      <select id="drawer-modo">
        <option value="">Ainda não sei</option>
        <option value="entrega">Entrega no Rio</option>
        <option value="transportadora">Envio por transportadora (outras cidades)</option>
        {''.join(f'<option value="{e(l["id"])}">Retirar na {e(l["nome"])}</option>' for l in LOJAS)}
      </select>
      <div class="drawer-bairro" id="drawer-bairro-box" hidden>
        <label for="drawer-bairro">Bairro, cidade ou CEP da entrega</label>
        <input id="drawer-bairro" type="text" autocomplete="postal-code" placeholder="Ex.: Jacarepaguá ou 22750-000">
      </div>
    </div>
    <div class="drawer-empty" id="drawer-empty">
      {I['list']}
      <p>Sua lista está vazia.<br>Toque em <b>+ Orçamento</b> nos produtos para adicionar.</p>
      <a class="btn btn-outline" href="produtos.html">Ver produtos</a>
    </div>
    <footer class="drawer-foot">
      <button class="link-btn" id="drawer-clear">Limpar lista</button>
      <a class="btn btn-wa btn-lg" id="drawer-send" href="#" target="_blank" rel="noopener">{I['wa']}<span>Enviar pelo WhatsApp</span></a>
    </footer>
  </aside>
</div>
<script>window.CDB_WHATS="{WHATS}";window.CDB_LOJAS={json.dumps({l["id"]: l["nome"] for l in LOJAS}, ensure_ascii=False)};</script>
"""


def product_card(p, cat, show_cat=True, eager=False):
    nome = p["nome"]
    det = f'<p class="card-det">{e(p["detalhe"])}</p>' if p.get("detalhe") else ""
    catlbl = f'<a class="card-cat" href="{cat["slug"]}.html">{e(cat["nome"])}</a>' if show_cat else ""
    load = "eager" if eager else "lazy"
    busca = " ".join([nome, cat["nome"], p.get("detalhe", ""), p.get("tags", "")])
    return f"""<article class="card" data-busca="{e(norm(busca))}">
  <div class="card-img"><img src="{p['imagem']}" alt="{e(nome)}" width="600" height="600" loading="{load}" decoding="async"></div>
  <div class="card-body">
    {catlbl}
    <h3 class="card-title">{e(nome)}</h3>{det}
    <div class="card-actions">
      <button class="btn-add" type="button" data-add="{e(nome)}">{use('plus')}<span>Orçamento</span></button>
      <a class="btn-wa-sq" href="{wa_link(f'Olá! Vim pelo site e gostaria de um orçamento de: {nome}')}" target="_blank" rel="noopener" aria-label="Pedir {e(nome)} pelo WhatsApp" title="Pedir pelo WhatsApp" data-wa="produto">{use('wa')}</a>
    </div>
  </div>
</article>"""


def find_product(name):
    for c in CATS:
        for p in c["produtos"]:
            if p["nome"] == name:
                return p, c
    raise SystemExit(f"Destaque não encontrado: {name}")


# ---------------------------------------------------------------- página inicial
def page_index():
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "HardwareStore",
                "@id": f"{SITE_URL}/#{l['id']}",
                "name": f"Casa da Borracha – {l['bairro']}",
                "url": SITE_URL + "/",
                "image": f"{SITE_URL}/img/og/site.jpg",
                "logo": f"{SITE_URL}/favicon.png",
                "priceRange": "$$",
                "telephone": "+55" + re.sub(r"\D", "", l["tels"][0]),
                "address": {"@type": "PostalAddress", "streetAddress": l["rua"], "addressLocality": "Rio de Janeiro",
                            "addressRegion": "RJ", "addressCountry": "BR", **({"postalCode": l["cep"]} if l["cep"] else {})},
                "openingHours": l["oh"],
                "areaServed": [{"@type": "City", "name": "Rio de Janeiro"}, {"@type": "Country", "name": "Brasil"}],
                "sameAs": [INSTAGRAM],
            } for l in LOJAS
        ],
    }
    extra = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n'
    h = head("Casa da Borracha | Borracha, EPIs e Sinalização no Anil e na Tijuca – RJ",
             f"Mais de {TOTAL - TOTAL % 10} produtos em borracha, EPIs, sinalização, pisos, fitas, mangueiras, rodízios e material de limpeza. Lojas no Anil e na Tijuca. Orçamento pelo WhatsApp, entrega em todo o Rio e envio para todo o Brasil.",
             "index.html", extra)
    h += header()

    chips = "".join(f'<a class="chip" href="produtos.html?q={quote(b)}">{e(b)}</a>' for b in BUSCAS_RAPIDAS)
    h += f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow"><span class="dot"></span>Anil · Tijuca · Rio de Janeiro</p>
      <h1>Borracha, EPI e sinalização <span class="hl">no Rio de Janeiro.</span></h1>
      <p class="lead">Mais de {TOTAL - TOTAL % 10} produtos em um só lugar, de pisos e tapetes de borracha a rodízios, mangueiras, fitas e equipamentos de proteção. Peça seu orçamento pelo WhatsApp: entregamos em todo o Rio e enviamos para todo o Brasil por transportadora.</p>
      <div class="hero-ctas">
        <a class="btn btn-wa btn-lg" href="{wa_link('Olá! Vim pelo site e gostaria de um orçamento.')}" target="_blank" rel="noopener">{I['wa']}<span>Pedir orçamento</span></a>
        <a class="btn btn-ghost btn-lg" href="produtos.html"><span>Ver catálogo</span>{I['arrow']}</a>
      </div>
      <dl class="hero-stats">
        <div><dt>{TOTAL - TOTAL % 10}+</dt><dd>produtos</dd></div>
        <div><dt>{len(CATS)}</dt><dd>categorias</dd></div>
        <div><dt>2</dt><dd>lojas no Rio</dd></div>
      </dl>
    </div>
    <div class="hero-art" aria-hidden="true">
      <figure class="ha ha-1"><img src="img/hero/epi.webp" alt="" width="555" height="300"></figure>
      <figure class="ha ha-2"><img src="img/hero/pisos.webp" alt="" width="535" height="300"></figure>
      <figure class="ha ha-3"><img src="img/hero/mangueiras.webp" alt="" width="590" height="300"></figure>
      <div class="ha-badge">{I['truck']}<span><b>Entrega</b> no Rio e envio para todo o Brasil</span></div>
    </div>
  </div>
  <div class="hazard" aria-hidden="true"></div>
</section>

<section class="search-band">
  <div class="wrap">
    <form class="search-card" action="produtos.html" method="get" role="search">
      <label for="q-home" class="search-label">O que você está procurando?</label>
      <div class="search-row">
        <span class="search-ico">{I['search']}</span>
        <input id="q-home" name="q" type="search" placeholder="Ex.: bota de borracha, fita antiderrapante, rodízio…" autocomplete="off">
        <button class="btn btn-primary" type="submit">Buscar</button>
      </div>
      <div class="chips"><span class="chips-lbl">Mais buscados:</span>{chips}</div>
    </form>
  </div>
</section>

<section class="benefits">
  <div class="wrap benefits-grid">
    <div class="benefit">{I['store']}<div><h3>Duas lojas físicas</h3><p>No Anil e na Tijuca, com pronta-entrega.</p></div></div>
    <div class="benefit">{I['chat']}<div><h3>Orçamento rápido</h3><p>Mande sua lista pelo WhatsApp e receba preço e prazo em poucos minutos, no horário comercial.</p></div></div>
    <div class="benefit">{I['truck']}<div><h3>Entrega no Rio e envio para o Brasil</h3><p>Levamos até a sua empresa, obra ou casa no Rio, e enviamos para todo o país por transportadora.</p></div></div>
    <div class="benefit">{I['building']}<div><h3>Para empresas e condomínios</h3><p>Atendemos pedidos grandes e compras recorrentes.</p></div></div>
  </div>
</section>
"""
    cards = "".join(f"""<a class="cat-card" href="{c['slug']}.html">
  <div class="cat-img"><img src="{c['capa']}" alt="" width="520" height="520" loading="lazy" decoding="async"></div>
  <div class="cat-body"><h3>{e(c['nome'])}</h3><span class="cat-count">{len(c['produtos'])} produtos {I['arrow']}</span></div>
</a>""" for c in CATS)
    h += f"""
<section class="section" id="categorias">
  <div class="wrap">
    <div class="section-head">
      <div><p class="kicker">Catálogo</p><h2>Encontre por categoria</h2></div>
      <a class="link-arrow" href="produtos.html">Ver todos os produtos {I['arrow']}</a>
    </div>
    <div class="cat-grid">{cards}</div>
  </div>
</section>
"""
    dest = "".join(product_card(*find_product(n)) for n in DESTAQUES)
    h += f"""
<section class="section section-alt">
  <div class="wrap">
    <div class="section-head">
      <div><p class="kicker">Destaques</p><h2>Os mais procurados</h2></div>
      <a class="link-arrow" href="produtos.html">Ver catálogo completo {I['arrow']}</a>
    </div>
    <div class="prod-grid prod-grid-4">{dest}</div>
  </div>
</section>

<section class="section how">
  <div class="wrap how-grid">
    <div class="how-photo"><img src="img/hero/entrega.webp" alt="Entregador da Casa da Borracha entregando uma caixa" width="575" height="268" loading="lazy"></div>
    <div>
      <p class="kicker kicker-light">Como comprar</p>
      <h2>Do pedido à entrega, sem complicação</h2>
      <ol class="steps">
        <li><span class="step-n">1</span><div><h3>Monte sua lista</h3><p>Navegue pelo catálogo e toque em <b>+ Orçamento</b> nos itens que precisa.</p></div></li>
        <li><span class="step-n">2</span><div><h3>Envie pelo WhatsApp</h3><p>Sua lista vai pronta para o nosso atendimento. Respondemos com preço e prazo.</p></div></li>
        <li><span class="step-n">3</span><div><h3>Receba ou retire</h3><p>Entregamos em todo o Rio, enviamos para todo o Brasil por transportadora, ou retire numa das nossas lojas.</p></div></li>
      </ol>
      <a class="btn btn-wa btn-lg" href="{wa_link('Olá! Vim pelo site e gostaria de um orçamento.')}" target="_blank" rel="noopener">{I['wa']}<span>Falar com um vendedor</span></a>
    </div>
  </div>
</section>

<section class="section" id="sobre">
  <div class="wrap about">
    <div>
      <p class="kicker">Sobre nós</p>
      <h2>A loja de borracha e segurança do Rio</h2>
      <p>A <b>Casa da Borracha</b> é especializada em artigos de borracha, equipamentos de proteção individual, sinalização e materiais para o dia a dia de empresas, condomínios, obras e residências.</p>
      <p>Com duas lojas no Rio de Janeiro, no <b>Anil</b> e na <b>Tijuca</b>, reunimos em um só lugar pisos e tapetes, rodas e rodízios, mangueiras, fitas, espumas, colas, lixeiras, estrados e material de limpeza. Atendimento direto, orçamento rápido pelo WhatsApp, entrega em todo o Rio e envio para todo o Brasil por transportadora.</p>
    </div>
    <ul class="about-list">
      {''.join(f'<li><a href="{c["slug"]}.html"><img src="{c["capa"]}" alt="" width="64" height="64" loading="lazy"><span>{e(c["nome"])}</span></a></li>' for c in CATS[:6])}
    </ul>
  </div>
</section>
"""
    lojas = ""
    for l in LOJAS:
        q = quote(maps_query(l))
        horas = "".join(f"<li><span>{d}</span><b>{hr}</b></li>" for d, hr in l["horario"])
        tels = "".join(f'<a class="btn btn-outline btn-sm" href="{tel_link(t)}">{I["phone"]}<span>{t}</span></a>' for t in l["tels"])
        lojas += f"""<article class="store">
  <div class="store-map"><iframe title="Mapa – {e(l['nome'])}" src="https://maps.google.com/maps?q={q}&z=16&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
  <div class="store-body">
    <h3>{e(l['nome'])}</h3>
    <p class="store-addr">{I['pin']}<span>{e(l['rua'])}<br>{e(l['bairro'])} – Rio de Janeiro/RJ<br>CEP {e(l['cep'])}</span></p>
    <div class="store-hours">{I['clock']}<ul>{horas}</ul></div>
    <div class="store-actions">{tels}<a class="btn btn-primary btn-sm" href="https://www.google.com/maps/search/?api=1&query={q}" target="_blank" rel="noopener">{I['pin']}<span>Como chegar</span></a></div>
  </div>
</article>"""
    h += f"""
<section class="section section-alt" id="lojas">
  <div class="wrap">
    <div class="section-head">
      <div><p class="kicker">Venha nos visitar</p><h2>Nossas lojas</h2></div>
      <a class="link-arrow" href="{wa_link('Olá! Vim pelo site e gostaria de um orçamento.')}" target="_blank" rel="noopener">WhatsApp {WHATS_FMT} {I['arrow']}</a>
    </div>
    <div class="stores">{lojas}</div>
  </div>
</section>
{cta_band()}
"""
    h += footer()
    return h


def cta_band(q=""):
    msg = "Olá! Vim pelo site e não encontrei um produto. Vocês têm " + (f"“{q}”?" if q else "…")
    return f"""<section class="cta-band">
  <div class="wrap cta-in">
    <div>
      <h2>Não encontrou o que procura?</h2>
      <p>Temos muito mais itens na loja do que no site. Mande uma mensagem que a gente te ajuda.</p>
    </div>
    <a class="btn btn-white btn-lg" href="{wa_link(msg)}" target="_blank" rel="noopener">{I['wa']}<span>Perguntar no WhatsApp</span></a>
  </div>
</section>"""


# ---------------------------------------------------------------- catálogo
def page_catalog(cat=None):
    cats = [cat] if cat else CATS
    if cat:
        title = f"{cat['nome']} | Casa da Borracha – Anil e Tijuca, RJ"
        desc = f"{cat['descricao']} Orçamento pelo WhatsApp, entrega em todo o Rio e envio para todo o Brasil."
        path = f"{cat['slug']}.html"
        h1, sub = cat["nome"], cat["descricao"]
        count = len(cat["produtos"])
    else:
        title = "Catálogo de Produtos | Casa da Borracha – RJ"
        desc = f"Veja os {TOTAL} produtos da Casa da Borracha: EPIs, sinalização, pisos, fitas, mangueiras, rodízios, espumas, lixeiras e mais. Peça orçamento pelo WhatsApp."
        path = "produtos.html"
        h1, sub = "Catálogo de produtos", "Monte sua lista de orçamento e envie tudo de uma vez pelo WhatsApp."
        count = TOTAL
    crumbs = [("Início", SITE_URL + "/"), ("Produtos", f"{SITE_URL}/produtos.html")] + ([(cat["nome"], f"{SITE_URL}/{path}")] if cat else [])
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    og = cat["slug"] if cat and os.path.exists(os.path.join(ROOT, "img", "og", f"{cat['slug']}.jpg")) else "site"
    h = head(title, desc, path, extra, og=og) + header("produtos")
    crumb = f'<a href="index.html">Início</a><span>/</span><a href="produtos.html">Produtos</a>' + (f'<span>/</span><span aria-current="page">{e(cat["nome"])}</span>' if cat else "")
    chips = f'<a class="chip{" is-on" if not cat else ""}" href="produtos.html">Todos <small>{TOTAL}</small></a>' + "".join(
        f'<a class="chip{" is-on" if cat and c["slug"] == cat["slug"] else ""}" href="{c["slug"]}.html">{e(c["nome"])} <small>{len(c["produtos"])}</small></a>'
        for c in CATS)
    h += f"""
<section class="page-hero">
  <div class="wrap">
    <nav class="crumb" aria-label="Você está em">{crumb}</nav>
    <h1>{e(h1)}</h1>
    <p>{e(sub)}</p>
  </div>
  <div class="hazard hazard-thin" aria-hidden="true"></div>
</section>
<div class="toolbar">
  <div class="wrap toolbar-in">
    <div class="tb-search">
      <span class="search-ico">{I['search']}</span>
      <input id="q" type="search" placeholder="Buscar {('em ' + cat['nome']) if cat else 'produtos'}…" aria-label="Buscar produtos" autocomplete="off">
      <span class="tb-count" id="count" aria-live="polite">{count} produtos</span>
    </div>
    <nav class="chips chips-scroll" aria-label="Categorias">{chips}</nav>
  </div>
</div>
<section class="section section-catalog">
  <div class="wrap">
"""
    for c in cats:
        cards = "".join(product_card(p, c, show_cat=False, eager=(i < 4)) for i, p in enumerate(c["produtos"]))
        head_html = "" if cat else f'<div class="cat-sec-head"><h2>{e(c["nome"])}</h2><a class="link-arrow" href="{c["slug"]}.html">Ver página {I["arrow"]}</a></div>'
        h += f'<div class="cat-sec" data-cat>{head_html}<div class="prod-grid">{cards}</div></div>\n'
    h += f"""    <div class="empty" id="empty" hidden>
      {I['search']}
      <h2>Nenhum produto encontrado</h2>
      <p>Mas pode ser que a gente tenha! Pergunte para o nosso atendimento.</p>
      <a class="btn btn-wa" id="empty-wa" href="{wa_link('Olá! Vocês têm…')}" target="_blank" rel="noopener">{I['wa']}<span>Perguntar no WhatsApp</span></a>
    </div>
  </div>
</section>
"""
    if cat:
        others = [c for c in CATS if c["slug"] != cat["slug"]][:6]
        h += f"""<section class="section section-alt">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Veja também</p><h2>Outras categorias</h2></div><a class="link-arrow" href="produtos.html">Todos os produtos {I['arrow']}</a></div>
    <div class="cat-grid cat-grid-sm">{''.join(f'<a class="cat-card" href="{o["slug"]}.html"><div class="cat-img"><img src="{o["capa"]}" alt="" width="520" height="520" loading="lazy"></div><div class="cat-body"><h3>{e(o["nome"])}</h3><span class="cat-count">{len(o["produtos"])} produtos {I["arrow"]}</span></div></a>' for o in others)}</div>
  </div>
</section>
"""
    h += cta_band() + footer()
    return h


def page_404():
    h = head("Página não encontrada | Casa da Borracha", "Página não encontrada.", "404.html") + header()
    h += f"""<section class="section notfound"><div class="wrap">
<p class="kicker">Erro 404</p><h1>Ops! Essa página não existe mais.</h1>
<p>Nosso site foi renovado. Procure o produto no catálogo ou fale com a gente no WhatsApp.</p>
<div class="hero-ctas"><a class="btn btn-primary btn-lg" href="produtos.html">Ver catálogo</a><a class="btn btn-wa btn-lg" href="{wa_link('Olá! Vim pelo site e gostaria de um orçamento.')}" target="_blank" rel="noopener">{I['wa']}<span>WhatsApp</span></a></div>
</div></section>"""
    return h + footer()


# ---------------------------------------------------------------- extras (SEO / servidor)
def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    global CSS_V, JS_V
    CSS_V, JS_V = asset_v("assets/style.css"), asset_v("assets/app.js")
    os.makedirs(OUT, exist_ok=True)
    make_og_images()
    write("index.html", page_index())
    write("produtos.html", page_catalog())
    for c in CATS:
        write(f"{c['slug']}.html", page_catalog(c))
    write("404.html", page_404())

    urls = ["", "produtos.html"] + [f"{c['slug']}.html" for c in CATS]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n" for u in urls)
    write("sitemap.xml", sm + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

    # redireciona as páginas antigas do WebAcappella (mantém o Google e links antigos funcionando)
    old = {1: "index.html#lojas", 2: "index.html#sobre", 3: "sinalizacao.html", 4: "rodas-e-rodizios.html",
           5: "mangueiras.html", 6: "epis.html", 7: "fitas.html", 8: "pisos-e-tapetes.html", 9: "colas.html",
           10: "ferramentas.html", 11: "plasticos-e-embalagens.html", 12: "espumas-e-enchimentos.html",
           13: "lixeiras.html", 14: "produtos.html", 15: "estrados.html", 16: "material-de-limpeza.html"}
    ht = """# Casa da Borracha – configuração do servidor (Apache)
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html
AddDefaultCharset UTF-8
AddType image/webp .webp

# --- Forçar HTTPS (ative depois de instalar o certificado SSL na hospedagem) ---
# RewriteEngine On
# RewriteCond %{HTTPS} off
# RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# --- Páginas do site antigo -> páginas novas ---
<IfModule mod_rewrite.c>
RewriteEngine On
# bloqueia acesso público à pasta de ferramentas
RewriteRule ^ferramentas/ - [F,L]
""" + "".join(f"RewriteRule ^crbst_{k}\\.html$ /{v} [NE,R=301,L]\n" for k, v in old.items()) + """</IfModule>

# --- Compressão e cache ---
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml application/xml text/plain
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/webp "access plus 1 month"
  ExpiresByType image/png "access plus 1 month"
  ExpiresByType text/css "access plus 1 week"
  ExpiresByType application/javascript "access plus 1 week"
  ExpiresByType text/html "access plus 0 seconds"
</IfModule>
"""
    write(".htaccess", ht)

    # mesmas regras para a Vercel (que ignora o .htaccess). A pasta ferramentas/ nem é publicada: ver .vercelignore
    vercel = {
        "redirects": [{"source": f"/crbst_{k}.html", "destination": "/" + v.replace("index.html", ""), "permanent": True}
                      for k, v in old.items()],
        "headers": [
            {"source": "/(.*)", "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
                {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"},
            ]},
            # CSS/JS levam ?v=<hash> no link, então podem ficar em cache por bastante tempo
            {"source": "/(img|assets)/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=2592000"}]},
        ],
    }
    write("vercel.json", json.dumps(vercel, ensure_ascii=False, indent=2) + "\n")
    print(f"OK: {len(CATS)} categorias, {TOTAL} produtos -> {OUT}")


if __name__ == "__main__":
    main()
