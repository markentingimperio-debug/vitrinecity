#!/usr/bin/env python3
"""Aplicador retroativo do Sistema Visual Único (vc-design.css) no acervo.

Uso:
  python3 scripts/aplicar-sistema-visual.py --modo hubs    [--secoes fe,oracoes] [--dry-run]
  python3 scripts/aplicar-sistema-visual.py --modo artigos [--secoes fe] [--max 400] [--dry-run]
  python3 scripts/aplicar-sistema-visual.py --modo perfis  [--dry-run]

Idempotente: página que já tem o link do vc-design.css só recebe o que falta.
Não toca em: analytics, player lite, barra de sugestões, cross-links, sitemap.
"""
import argparse, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "public")
LINK = '<link rel="stylesheet" href="/assets/vc-design.css">'
WA = "https://wa.me/5562991000853"

SECOES = ["fe", "oracoes", "receitas", "jardinagem", "plantas-de-casa",
          "casa-e-limpeza", "comparativos", "guias-de-compra", "pesca-e-camping",
          "roteiros-de-plantas", "beneficios", "sonhos", "bem-estar",
          "horoscopo", "curiosidades", "famosos"]

HERO_IMG = {
    "fe": "/img/pool/biblia-amanhecer.jpg",
    "oracoes": "/img/pool/oracao-da-manha-v102-vertical.jpg",
    "receitas": "/img/pool/prato-brasileiro.jpg",
    "jardinagem": "/img/pool/amanhecer-campo.jpg",
    "plantas-de-casa": "/img/pool/composto-nas-maos.jpg",
    "casa-e-limpeza": "/img/pool/mop-giratorio.jpg",
    "comparativos": "/img/pool/air-fryer-e-forninho.jpg",
    "guias-de-compra": "/img/pool/air-fryer-e-forninho.jpg",
    "roteiros-de-plantas": "/img/pool/composto-nas-maos.jpg",
}

def poe_link(html):
    if "assets/vc-design.css" in html:
        return html, False
    if "</style>" in html:
        return html.replace("</style>", "</style>\n" + LINK, 1), True
    if "</head>" in html:
        return html.replace("</head>", LINK + "\n</head>", 1), True
    return html, False

def poe_vc_card(html):
    n = html.count('class="rel-card"')
    return html.replace('class="rel-card"', 'class="rel-card vc-card"'), n

def links_do_rodape(html):
    """Extrai até 2 links reais dos blocos body-links/cross-links da página."""
    out = []
    for nav in re.findall(r'<nav class="(?:body-links|cross-links)"[^>]*>(.*?)</nav>', html, re.S):
        for href, txt in re.findall(r'<a href="([^"]+)">([^<]+)</a>', nav):
            t = txt.strip()
            if href.startswith("/") and t and (href, t) not in out:
                out.append((href, t))
            if len(out) >= 2:
                return out
    return out

def monta_vc_next(links, hub_href, hub_label):
    btns = []
    for i, (href, txt) in enumerate(links):
        cls = "vc-btn--primary" if i == 0 else "vc-btn--gold"
        btns.append(f'<a class="vc-btn {cls}" href="{href}">{txt}</a>')
    if not btns:
        btns.append(f'<a class="vc-btn vc-btn--primary" href="{hub_href}">{hub_label}</a>')
    btns.append(f'<a class="vc-btn vc-btn--whats" href="{WA}" target="_blank" rel="noopener">Falar no WhatsApp</a>')
    return ('<div class="vc-next"><h2>Continue agora</h2><p>Escolha o próximo passo:</p>'
            '<div class="vc-next-actions">' + "".join(btns) + "</div></div>\n")

def modo_hubs(secoes, dry):
    tot = {"arq": 0, "alt": 0}
    for sec in secoes:
        d = os.path.join(ROOT, sec)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn != "index.html" and not re.match(r"pagina-\d+\.html$", fn):
                continue
            path = os.path.join(d, fn)
            html = open(path, encoding="utf-8").read()
            tot["arq"] += 1
            orig = html
            html, _ = poe_link(html)
            html, _ = poe_vc_card(html)
            if fn == "index.html" and "vc-hub-hero" not in html:
                m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
                m_lead = re.search(r'<p class="lead">(.*?)</p>', html, re.S)
                if m_h1:
                    h1 = re.sub(r"<[^>]+>", "", m_h1.group(1)).strip()
                    lead = re.sub(r"<[^>]+>", "", m_lead.group(1)).strip() if m_lead else ""
                    img = HERO_IMG.get(sec)
                    style = f' style="--vc-hero-img:url(\'{img}\')"' if img else ""
                    hero = (f'<div class="vc-hub-hero"{style}><div class="vc-hub-hero-in">'
                            f'<span class="vc-badge">Seção · {h1}</span><h1>{h1}</h1>'
                            f'<p>{lead}</p></div></div>')
                    # substitui o bloco kicker+h1+lead pelo hero
                    padrao = re.compile(
                        r'<span class="kicker">.*?</span>\s*<h1[^>]*>.*?</h1>\s*(<p class="lead">.*?</p>)?',
                        re.S)
                    if padrao.search(html):
                        html = padrao.sub(hero, html, count=1)
            if html != orig:
                tot["alt"] += 1
                if not dry:
                    open(path, "w", encoding="utf-8").write(html)
    return tot

def modo_artigos(secoes, dry, maximo):
    tot = {"arq": 0, "alt": 0, "sem_modelo": 0}
    for sec in secoes:
        d = os.path.join(ROOT, sec)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".html") or fn == "index.html" or fn.startswith("pagina-"):
                continue
            if maximo and tot["arq"] >= maximo:
                return tot
            path = os.path.join(d, fn)
            html = open(path, encoding="utf-8").read()
            if "editorial-meta" not in html and 'class="card"' not in html:
                tot["sem_modelo"] += 1
                continue
            tot["arq"] += 1
            orig = html
            html, _ = poe_link(html)
            html, _ = poe_vc_card(html)
            if 'class="vc-next"' not in html:
                links = links_do_rodape(html)
                bloco = monta_vc_next(links, f"/{sec}/", "Ver tudo nesta seção")
                if '<aside class="editorial-sources"' in html:
                    html = html.replace('<aside class="editorial-sources"', bloco + '<aside class="editorial-sources"', 1)
                elif '<section class="related"' in html:
                    html = html.replace('<section class="related"', bloco + '<section class="related"', 1)
            if html != orig:
                tot["alt"] += 1
                if not dry:
                    open(path, "w", encoding="utf-8").write(html)
    return tot

def modo_perfis(dry, maximo):
    tot = {"arq": 0, "alt": 0, "pulados": 0}
    base = os.path.join(ROOT, "perfis")
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".html"):
                continue
            if maximo and tot["arq"] >= maximo:
                return tot
            path = os.path.join(d, fn)
            html = open(path, encoding="utf-8").read()
            if 'class="faixa' not in html or "</main>" not in html:
                tot["pulados"] += 1
                continue
            tot["arq"] += 1
            orig = html
            html, _ = poe_link(html)
            if "vc-badge" not in html:
                m = re.search(r"<title>.*\|\s*([^|]+?)\s+no (YouTube|Instagram|TikTok)", html)
                nome = f"{m.group(1)} no {m.group(2)}" if m else "Vitrine City"
                html = re.sub(r'(<div class="faixa[^"]*">)',
                              r'\1<span class="vc-badge">Perfil · ' + nome + "</span>", html, count=1)
            if 'class="vc-next"' not in html:
                bloco = ('<div class="vc-next"><h2>Continue na Vitrine City</h2>'
                         '<p>Tem muito mais vídeo e dica esperando por você:</p>'
                         '<div class="vc-next-actions">'
                         f'<a class="vc-btn vc-btn--primary" href="https://vitrinecity.com/perfis/{slug}.html">Mais deste perfil</a>'
                         '<a class="vc-btn vc-btn--gold" href="https://vitrinecity.com/perfis.html">Ver todos os perfis</a>'
                         f'<a class="vc-btn vc-btn--whats" href="{WA}" target="_blank" rel="noopener">Falar no WhatsApp</a>'
                         "</div></div>\n    ")
                html = html.replace("</main>", bloco + "</main>", 1)
            if html != orig:
                tot["alt"] += 1
                if not dry:
                    open(path, "w", encoding="utf-8").write(html)
    return tot

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", required=True, choices=["hubs", "artigos", "perfis"])
    ap.add_argument("--secoes", default="")
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    secs = [s.strip() for s in a.secoes.split(",") if s.strip()] or SECOES
    if a.modo == "hubs":
        r = modo_hubs(secs, a.dry_run)
    elif a.modo == "artigos":
        r = modo_artigos(secs, a.dry_run, a.max)
    else:
        r = modo_perfis(a.dry_run, a.max)
    print(a.modo, r, "(dry-run)" if a.dry_run else "")
