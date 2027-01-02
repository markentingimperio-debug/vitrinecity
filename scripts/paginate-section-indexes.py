#!/usr/bin/env python3
"""Paginação dos índices de seção da Vitrine City (P2).

Padrão aprovado:
- 24 artigos por página
- URLs: /<secao>/ (página 1) e /<secao>/pagina-2.html, pagina-3.html...
- Botões grandes Anterior / Próxima (min-height 56px) + números de página
- rel="prev" / rel="next", canonical próprio, <title> e <meta description> únicos por página
- Imagens dos cards com width="400" height="260" e lazy loading após os 4 primeiros
- Schema CollectionPage + BreadcrumbList e link RSS da seção
"""
import json
import math
import os
import re
from html import escape, unescape

PUB = "app/public"
SITE = "https://vitrinecity.com"
PER_PAGE = 24

SECTIONS = {
    "fe": ("Fé e devoções", "Salmos, terço, novenas, santos e reflexões em linguagem clara.", "feed-fe-oracoes.xml"),
    "oracoes": ("Orações", "Orações completas para família, saúde, paz, proteção e gratidão.", "feed-fe-oracoes.xml"),
    "receitas": ("Receitas", "Receitas caseiras passo a passo com ingredientes simples do dia a dia.", "feed-receitas.xml"),
    "jardinagem": ("Jardinagem e horta", "Guias práticos para plantar temperos, legumes e cuidar da horta.", "feed-jardinagem-plantas.xml"),
    "plantas-de-casa": ("Plantas de casa", "Cuidados fáceis com rega, luz, vasos e adubação em ambientes internos.", "feed-jardinagem-plantas.xml"),
    "casa-e-limpeza": ("Casa e limpeza", "Dicas práticas e seguras para limpar, cuidar e organizar a casa.", "feed-casa-limpeza.xml"),
    "comparativos": ("Comparativos", "Comparações objetivas para ajudar você a escolher melhor para sua casa.", "feed-guias-comparativos.xml"),
    "guias-de-compra": ("Guias de compra", "Orientações claras sobre o que observar antes de comprar utilidades.", "feed-guias-comparativos.xml"),
    "pesca-e-camping": ("Pesca e camping", "Dicas de pescaria, pesqueiros, camping, equipamentos e causos.", "feed.xml"),
    "roteiros-de-plantas": ("Roteiros de plantas", "Roteiros práticos de cuidado, substrato e recuperação por espécie.", "feed-jardinagem-plantas.xml"),
    "beneficios": ("Benefícios e direitos", "Guias explicativos sobre benefícios sociais, INSS e orientações práticas.", "feed.xml"),
    "sonhos": ("Significado dos sonhos", "Interpretações culturais e reflexões sobre os sonhos mais pesquisados.", "feed.xml"),
    "bem-estar": ("Bem-estar", "Orientações práticas para rotina equilibrada, descanso e qualidade de vida.", "feed.xml"),
}

# Imagem padrão por seção (fallback de card, validada com exists na emissão)
SECTION_DEFAULT_IMGS = {
    "fe": ["img/pool/indice-fe-vertical.jpg", "img/pool/maos-oracao-biblia.jpg"],
    "oracoes": ["img/pool/indice-oracoes-1-vertical.jpg", "img/pool/maos-oracao-biblia.jpg"],
    "receitas": ["img/pool/prato-brasileiro.jpg", "img/pool/brigadeiros.jpg"],
    "jardinagem": ["img/pool/composto-nas-maos.jpg", "img/pool/composteira.jpg"],
    "plantas-de-casa": ["img/pool/composteira.jpg", "img/pool/composto-nas-maos.jpg"],
    "roteiros-de-plantas": ["img/pool/composto-nas-maos.jpg", "img/pool/composteira.jpg"],
    "casa-e-limpeza": ["img/pool/mop-giratorio.jpg"],
    "comparativos": ["img/pool/air-fryer-e-forninho.jpg"],
    "guias-de-compra": ["img/pool/air-fryer-e-forninho.jpg"],
    "pesca-e-camping": ["img/pool/amanhecer-campo.jpg"],
}

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")
FIG_IMG_RE = re.compile(r'<figure\b[^>]*>.*?<img\b([^>]+)>', re.S | re.I)
ANY_IMG_RE = re.compile(r'<img\b([^>]+)>', re.I)
ATTR_SRC_RE = re.compile(r'\bsrc=["\']([^"\']+)["\']', re.I)
ATTR_ALT_RE = re.compile(r'\balt=["\']([^"\']*)["\']', re.I)
NOINDEX_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', re.I)


def clean(s):
    return unescape(re.sub(r"\s+", " ", TAG_RE.sub("", s or ""))).strip()


def strip_brand(t):
    return re.sub(r"\s*[|—–-]\s*Vitrine\s*City.*$", "", t, flags=re.I).strip() or t


def read_article_card(sec, fn):
    fp = os.path.join(PUB, sec, fn)
    txt = open(fp, encoding="utf-8", errors="ignore").read(14000)
    if NOINDEX_RE.search(txt[:2000]):
        return None
    h1m = H1_RE.search(txt)
    tm = TITLE_RE.search(txt)
    title = clean(h1m.group(1)) if h1m else (strip_brand(clean(tm.group(1))) if tm else fn[:-5].replace("-", " ").title())
    if not title:
        title = fn[:-5].replace("-", " ").title()

    img_src = ""
    img_alt = title
    # Varre TODAS as imagens do artigo até achar uma válida de verdade:
    # externa (http) vale; local (absoluto ou relativo) só vale se o arquivo
    # EXISTE em app/public — src que não resolve pra arquivo real não sai.
    candidatos = []
    for rx in (FIG_IMG_RE, ANY_IMG_RE):
        candidatos.extend(rx.findall(txt))
    for attrs in candidatos:
        sm = ATTR_SRC_RE.search(attrs)
        if not sm:
            continue
        cand = sm.group(1).strip()
        if not cand or cand.startswith("data:"):
            continue
        if cand.startswith(("http://", "https://")):
            img_src = cand
        elif cand.startswith("/"):
            if not os.path.isfile(os.path.join(PUB, cand.lstrip("/").split("?")[0])):
                continue
            img_src = cand
        else:
            rel = cand.split("?")[0]
            if os.path.isfile(os.path.join(PUB, sec, rel)):
                img_src = f"/{sec}/{rel}"
            elif os.path.isfile(os.path.join(PUB, rel)):
                img_src = f"/{rel}"
            else:
                continue
        am = ATTR_ALT_RE.search(attrs)
        if am and am.group(1).strip():
            img_alt = clean(am.group(1))
        break
    if not img_src:
        # Fallback: imagem padrão da seção já hospedada no pool (se existir).
        for padrao in SECTION_DEFAULT_IMGS.get(sec, []):
            if os.path.isfile(os.path.join(PUB, padrao)):
                img_src = "/" + padrao
                break

    # Extract existing order hint from current index if needed later; prioritize pilar
    is_pilar = 'data-pilar="1"' in txt or "pilar" in fn.lower()
    return {
        "fn": fn,
        "url": f"/{sec}/{fn}",
        "title": title,
        "img_src": img_src,
        "img_alt": img_alt,
        "pilar": is_pilar,
    }


def page_url(sec, num):
    return f"/{sec}/" if num == 1 else f"/{sec}/pagina-{num}.html"


def build_pager_html(sec, page, total_pages):
    if total_pages <= 1:
        return ""
    parts = ['<nav class="pager" aria-label="Navegação entre páginas da seção">']
    if page > 1:
        parts.append(f'<a class="pager-btn" href="{page_url(sec, page - 1)}" rel="prev">← Anterior</a>')
    else:
        parts.append('<span class="pager-btn disabled" aria-disabled="true">← Anterior</span>')

    # Smart page window: always show 1, total_pages, and page-2..page+2
    nums = sorted({1, total_pages} | {n for n in range(max(1, page - 2), min(total_pages, page + 2) + 1)})
    parts.append('<div class="pager-nums">')
    prev_n = 0
    for n in nums:
        if prev_n and n > prev_n + 1:
            parts.append('<span class="pager-gap" aria-hidden="true">…</span>')
        if n == page:
            parts.append(f'<span class="pager-num current" aria-current="page">{n}</span>')
        else:
            parts.append(f'<a class="pager-num" href="{page_url(sec, n)}">{n}</a>')
        prev_n = n
    parts.append("</div>")

    if page < total_pages:
        parts.append(f'<a class="pager-btn" href="{page_url(sec, page + 1)}" rel="next">Próxima →</a>')
    else:
        parts.append('<span class="pager-btn disabled" aria-disabled="true">Próxima →</span>')
    parts.append("</nav>")
    return "\n".join(parts)


def render_index_page(sec, label, lead, feed_file, items, page, total_pages, total_items):
    rel_u = page_url(sec, page)
    canon = f"{SITE}{rel_u}"
    start_i = (page - 1) * PER_PAGE + 1
    end_i = start_i + len(items) - 1

    if page == 1:
        title = f"{label} | Vitrine City"
        desc = f"{label} na Vitrine City: {total_items} textos completos, em linguagem simples, para ler no celular ou no computador."
        h1_text = label
        subtitle = f"{total_items} textos publicados nesta seção (mostrando {start_i} a {end_i}). Toque em um card para ler."
    else:
        title = f"{label} — Página {page} de {total_pages} | Vitrine City"
        desc = f"{label} na Vitrine City — página {page} de {total_pages}: conteúdos {start_i} a {end_i} de {total_items} guias em linguagem simples."
        h1_text = f"{label} — Página {page}"
        subtitle = f"Página {page} de {total_pages} · mostrando textos {start_i} a {end_i} de {total_items} publicados nesta seção."

    if len(desc) > 165:
        desc = desc[:162].rsplit(" ", 1)[0] + "."

    prev_link = f'<link rel="prev" href="{SITE}{page_url(sec, page - 1)}">' if page > 1 else ""
    next_link = f'<link rel="next" href="{SITE}{page_url(sec, page + 1)}">' if page < total_pages else ""

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": h1_text,
                "description": desc,
                "url": canon,
                "inLanguage": "pt-BR",
                "isPartOf": {"@type": "WebSite", "name": "Vitrine City", "url": f"{SITE}/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Vitrine City", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": label, "item": f"{SITE}/{sec}/"},
                ],
            },
        ],
    }

    cards = []
    for idx, it in enumerate(items):
        load_attr = 'fetchpriority="high"' if idx < 2 else ('loading="eager"' if idx < 4 else 'loading="lazy"')
        img_html = (
            f'<img src="{escape(it["img_src"])}" alt="{escape(it["img_alt"])}" width="400" height="260" decoding="async" {load_attr}>'
            if it["img_src"]
            else ""
        )
        cards.append(f'<a class="rel-card vc-card" href="{escape(it["url"])}">{img_html}<b>{escape(it["title"])}</b></a>')

    pager = build_pager_html(sec, page, total_pages)
    crumbs_tail = f'{escape(label)}' if page == 1 else f'<a href="/{sec}/">{escape(label)}</a> › Página {page}'

    _hero_imgs = SECTION_DEFAULT_IMGS.get(sec) or []
    _hero_img = _hero_imgs[0] if _hero_imgs else ""
    if page == 1:
        _style = f' style="--vc-hero-img:url(\'/{_hero_img}\')"' if _hero_img else ""
        hero_html = (f'<div class="vc-hub-hero"{_style}><div class="vc-hub-hero-in">'
                     f'<span class="vc-badge">Seção · {escape(label)}</span>'
                     f'<h1>{escape(h1_text)}</h1><p>{escape(lead)}</p></div></div>')
    else:
        hero_html = (f'<span class="kicker">Seção</span>\n<h1>{escape(h1_text)}</h1>\n'
                     f'<p class="lead">{escape(lead)}</p>')
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{escape(canon)}">
{prev_link}{next_link}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{escape(label)} — Vitrine City" href="{SITE}/{feed_file}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{escape(canon)}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<style>
*{{box-sizing:border-box}}
body{{margin:0;font-family:Arial,Helvetica,sans-serif;background:linear-gradient(180deg,#fbfdff,#e8f3ff);color:#12263f;font-size:19px;line-height:1.65}}
a{{color:#0f4db8}}
header{{background:#0b2860;color:#fff}}
header .inner{{max-width:1060px;margin:auto;padding:16px 20px;display:flex;align-items:center;gap:18px;flex-wrap:wrap}}
.brand{{color:#fff;text-decoration:none;font-size:1.45rem;font-weight:800}}.brand span{{color:#ffc628}}
header nav{{display:flex;gap:14px;flex-wrap:wrap;margin-left:auto}}
header nav a{{color:#dbeafe;text-decoration:none;font-weight:700;padding:8px 10px;border-radius:8px}}
header nav a:hover{{color:#ffc628}}
main{{max-width:1060px;margin:0 auto;padding:26px 20px 60px}}
.crumbs{{font-size:.95rem;color:#47617e;margin-bottom:14px}}.crumbs a{{color:#0f4db8;text-decoration:none;font-weight:700}}
.kicker{{display:inline-block;background:#ffc628;color:#0b2860;font-weight:800;border-radius:999px;padding:4px 14px;font-size:.9rem;margin-bottom:10px}}
h1{{font-size:clamp(1.7rem,4.5vw,2.5rem);line-height:1.2;color:#0b2860;margin:.15em 0 .35em}}
.lead{{color:#334e6f;margin:0 0 8px;font-size:1.05rem}}
.count-line{{color:#47617e;margin:0 0 22px;font-size:.96rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}}
.rel-card{{background:#fff;border:1px solid #d5e4f5;border-radius:16px;overflow:hidden;text-decoration:none;color:#12263f;display:flex;flex-direction:column;transition:border-color .15s,box-shadow .15s}}
.rel-card:hover{{border-color:#0f4db8;box-shadow:0 6px 18px rgba(11,40,96,.1)}}
.rel-card img{{width:100%;height:155px;object-fit:cover;display:block;background:#e6f0fa}}
.rel-card b{{display:block;padding:13px 15px;font-size:1.02rem;line-height:1.35}}
.pager{{margin:34px 0 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px}}
.pager-btn{{display:inline-flex;align-items:center;justify-content:center;min-height:56px;padding:12px 22px;border-radius:14px;background:#0f4db8;color:#fff;font-weight:800;font-size:1.05rem;text-decoration:none;border:2px solid #0f4db8}}
.pager-btn:hover{{background:#0b2860;border-color:#0b2860}}
.pager-btn.disabled{{background:#e2e8f0;border-color:#cbd5e1;color:#64748b;cursor:default}}
.pager-nums{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center}}
.pager-num{{display:inline-flex;align-items:center;justify-content:center;min-width:48px;min-height:48px;padding:8px 12px;border-radius:12px;background:#fff;border:2px solid #cbd5e1;color:#0b2860;font-weight:800;text-decoration:none}}
.pager-num:hover{{border-color:#0f4db8;background:#eff6ff}}
.pager-num.current{{background:#ffc628;border-color:#d97706;color:#0b2860}}
.pager-gap{{padding:0 4px;color:#64748b;font-weight:700}}
footer{{background:#0b2860;color:#dbeafe;margin-top:20px}}
footer .inner{{max-width:1060px;margin:auto;padding:26px 20px;text-align:center}}
footer a{{color:#ffc628;text-decoration:none;font-weight:700;margin:0 10px}}
@media(max-width:560px){{body{{font-size:18px}}.pager-btn{{flex:1 1 44%}}}}
</style>
<link rel="stylesheet" href="/assets/vc-design.css">
</head>
<body>
<header><div class="inner"><a class="brand" href="/">Vitrine <span>City</span></a><nav><a href="/buscar.html">Buscar</a><a href="/perfis.html">Perfis</a><a href="/para-empresas.html">Para empresas</a><a href="/loja">Lojas</a></nav></div></header>
<main>
<nav class="crumbs" aria-label="Caminho"><a href="/">Início</a> › {crumbs_tail}</nav>
{hero_html}
<p class="count-line">{escape(subtitle)}</p>
{pager if page > 1 else ""}
<div class="grid">
{"".join(cards)}
</div>
{pager}
</main>
<footer><div class="inner"><p><a href="/">Início</a> · <a href="/buscar.html">Buscar</a> · <a href="/perfis.html">Perfis Sociais</a> · <a href="/para-empresas.html">Para Empresas</a> · <a href="/loja">Lojas</a></p><p>© 2026 Vitrine City — conteúdo informativo revisado pela equipe editorial.</p></div></footer>
</body>
</html>
"""


def main():
    created_pages = []
    updated_indexes = 0
    for sec, (label, lead, feed_file) in SECTIONS.items():
        sec_dir = os.path.join(PUB, sec)
        if not os.path.isdir(sec_dir):
            continue

        # Preserve existing order from current index.html if present, then append new articles sorted
        existing_order = []
        idx_path = os.path.join(sec_dir, "index.html")
        if os.path.exists(idx_path):
            old_html = open(idx_path, encoding="utf-8", errors="ignore").read()
            existing_order = re.findall(r'href="/' + re.escape(sec) + r'/([^"/]+\.html)"', old_html)

        order_rank = {fn: i for i, fn in enumerate(existing_order)}

        articles = []
        for fn in sorted(os.listdir(sec_dir)):
            if not fn.endswith(".html") or fn == "index.html" or fn.startswith("pagina-"):
                continue
            card = read_article_card(sec, fn)
            if card:
                articles.append(card)

        # Sort: pilares first, then existing curated order, then alphabetical
        articles.sort(key=lambda a: (0 if a["pilar"] else 1, order_rank.get(a["fn"], 999999), a["fn"]))

        total_items = len(articles)
        total_pages = max(1, math.ceil(total_items / PER_PAGE))

        # Clean up any stale pagina-N.html beyond total_pages (none exist yet, safe guard)
        for fn in os.listdir(sec_dir):
            m = re.match(r"^pagina-(\d+)\.html$", fn)
            if m and int(m.group(1)) > total_pages:
                os.remove(os.path.join(sec_dir, fn))

        for p in range(1, total_pages + 1):
            chunk = articles[(p - 1) * PER_PAGE : p * PER_PAGE]
            html = render_index_page(sec, label, lead, feed_file, chunk, p, total_pages, total_items)
            out_path = os.path.join(sec_dir, "index.html" if p == 1 else f"pagina-{p}.html")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(html)
            if p == 1:
                updated_indexes += 1
            else:
                created_pages.append(f"/{sec}/pagina-{p}.html")

        print(f"  /{sec}/ : {total_items} artigos -> {total_pages} página(s)")

    print(f"Pagination summary: {updated_indexes} section indexes updated, {len(created_pages)} paginated pages created.")


if __name__ == "__main__":
    main()
