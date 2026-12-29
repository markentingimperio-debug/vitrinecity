#!/usr/bin/env python3
"""Gera índice estático leve app/public/search-index.json para busca local (Home + /buscar.html).

Inclui:
- Hubs institucionais, Loja, Agrotécnica, Cidade, Perfis Sociais e Para Empresas
- Todos os perfis de criadores/lojas (/perfis/*.html)
- Todas as seções editoriais e artigos públicos (exclui noindex, admin, stubs)
"""
import json
import os
import re
from html import unescape

PUB = "app/public"
OUT = os.path.join(PUB, "search-index.json")

SECTION_META = {
    "oracoes": ("Orações", "oracoes oracao rezar familia saude paz"),
    "fe": ("Fé e Devoções", "fe salmos terco biblia santos reflexoes"),
    "receitas": ("Receitas", "receitas comida bolo pao cozinha caseira"),
    "jardinagem": ("Jardinagem", "jardinagem horta plantar adubo terra sementes"),
    "plantas-de-casa": ("Plantas de Casa", "plantas vaso rega sombra folhas interiores"),
    "casa-e-limpeza": ("Casa e Limpeza", "casa limpeza faxina organizar banheiro cozinha"),
    "comparativos": ("Comparativos", "comparativos comparar qual escolher produtos"),
    "guias-de-compra": ("Guias de Compra", "guias de compra escolher produtos casa"),
    "pesca-e-camping": ("Pesca e Camping", "pesca camping barraca peixe pesqueiro"),
    "roteiros-de-plantas": ("Roteiros de Plantas", "roteiros plantas especies cuidados"),
    "beneficios": ("Benefícios", "beneficios inss direitos aposentadoria auxilio"),
    "sonhos": ("Significado dos Sonhos", "sonhos sonhar significado interpretacao"),
    "bem-estar": ("Bem-estar", "bem-estar saude rotina qualidade de vida"),
}

CORE_ENTRIES = [
    {
        "t": "Perfis Sociais — Criadores, Lojas e Canais Oficiais",
        "u": "/perfis.html",
        "c": "Perfis",
        "d": "Diretório com Instagram, TikTok, YouTube e Google de lojas, criadores e marcas na Vitrine City.",
        "k": "perfis sociais criadores canais youtube instagram tiktok lojas marcas diretorio",
    },
    {
        "t": "Para Empresas — Coloque sua Loja na Vitrine City",
        "u": "/para-empresas.html",
        "c": "Empresas",
        "d": "Planos, fachada digital, mapa da cidade e divulgação para lojistas e empresas locais.",
        "k": "empresas para empresas anunciar cadastrar minha loja comercio lojista plano predio digital vitrine",
    },
    {
        "t": "Agrotécnica — Loja Real de Plantas e Jardinagem",
        "u": "/loja-agrotecnica.html",
        "c": "Empresas",
        "d": "Terra vegetal, substratos, adubos, NPK, esterco bovino, bokashi e calcário.",
        "k": "agrotecnica loja real empresa terra vegetal adubo npk substrato bokashi jardinagem comprar",
    },
    {
        "t": "Loja Oficial Vitrine City (VC Entregas)",
        "u": "/loja",
        "c": "Empresas",
        "d": "Catálogo de produtos das lojas reais da Vitrine City com entrega local.",
        "k": "loja catalogo produtos comprar entregas vc entregas empresas",
    },
    {
        "t": "Explorar a Cidade Digital — Mapa Vitrine City",
        "u": "/cidade",
        "c": "Cidade",
        "d": "Navegue pelo mapa interativo da Vitrine City e descubra lojas e serviços.",
        "k": "cidade mapa explorar lojas bairros negocios local",
    },
    {
        "t": "Soluções e Serviços Digitais para Empresas",
        "u": "/solucoes.html",
        "c": "Empresas",
        "d": "Serviços e soluções digitais para presença local de empresas e comércios.",
        "k": "solucoes servicos empresas negocios marketing digital vitrine",
    },
    {
        "t": "Portfólio Comercial — Vitrine City",
        "u": "/portfolio.html",
        "c": "Empresas",
        "d": "Conheça projetos, vitrines e entregas da Vitrine City para empresas.",
        "k": "portfolio comercial empresas lojas cases",
    },
    {
        "t": "VC Entregas — Entrega Rápida da Vitrine City",
        "u": "/entregas.html",
        "c": "Empresas",
        "d": "Informações sobre entregas e lojas parceiras no VC Entregas.",
        "k": "entregas delivery vc entregas lojas pedidos",
    },
    {
        "t": "Descobrir Pessoas, Lojas e Novidades",
        "u": "/descobrir.html",
        "c": "Cidade",
        "d": "Explore destaques, perfis, lojas e conteúdos da Vitrine City.",
        "k": "descobrir novidades destaques lojas perfis",
    },
    {
        "t": "Ofertas e Indicações — Vitrine City",
        "u": "/ofertas.html",
        "c": "Empresas",
        "d": "Seleção de produtos e ofertas recomendadas na Vitrine City.",
        "k": "ofertas produtos afiliados comprar casa cozinha",
    },
    {
        "t": "Web Stories — Guias Visuais Rápidos",
        "u": "/stories/",
        "c": "Guias",
        "d": "Histórias visuais rápidas de fé, receitas, plantas e perfis sociais.",
        "k": "web stories historias visuais guias rapidos",
    },
]

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
DESC_RE = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)["\']', re.I)
NOINDEX_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', re.I)


def clean_text(s):
    s = unescape(re.sub(r"\s+", " ", s or "")).strip()
    return s


def strip_brand(title):
    return re.sub(r"\s*[|—–-]\s*Vitrine\s*City.*$", "", title, flags=re.I).strip() or title


def extract_meta(fp):
    head = open(fp, encoding="utf-8", errors="ignore").read(6000)
    if NOINDEX_RE.search(head):
        return None
    tm = TITLE_RE.search(head)
    if not tm:
        return None
    title = strip_brand(clean_text(tm.group(1)))
    if len(title) < 4:
        return None
    dm = DESC_RE.search(head)
    desc = clean_text(dm.group(1))[:150] if dm else ""
    return title, desc


def main():
    items = list(CORE_ENTRIES)
    seen_urls = {x["u"] for x in items}

    # 1. Section hubs
    for sec, (label, kw) in SECTION_META.items():
        sec_idx = os.path.join(PUB, sec, "index.html")
        url = f"/{sec}/"
        if os.path.exists(sec_idx) and url not in seen_urls:
            meta = extract_meta(sec_idx)
            desc = meta[1] if meta else f"Todos os conteúdos de {label} na Vitrine City."
            items.append({
                "t": f"Seção {label}",
                "u": url,
                "c": label,
                "d": desc,
                "k": kw,
            })
            seen_urls.add(url)

    # 2. All Perfis (/perfis/<slug>.html — top-level creator/store profiles)
    perfis_dir = os.path.join(PUB, "perfis")
    perfis_count = 0
    if os.path.isdir(perfis_dir):
        for fn in sorted(os.listdir(perfis_dir)):
            if not fn.endswith(".html") or fn == "index.html":
                continue
            fp = os.path.join(perfis_dir, fn)
            meta = extract_meta(fp)
            if not meta:
                continue
            title, desc = meta
            url = f"/perfis/{fn}"
            if url in seen_urls:
                continue
            slug_words = fn[:-5].replace("-", " ")
            items.append({
                "t": title,
                "u": url,
                "c": "Perfis",
                "d": desc or f"Perfil oficial de {title} na Vitrine City.",
                "k": f"perfil perfis {slug_words}",
            })
            seen_urls.add(url)
            perfis_count += 1

    # 3. Editorial articles across sections
    articles_count = 0
    for sec, (label, _) in SECTION_META.items():
        sec_dir = os.path.join(PUB, sec)
        if not os.path.isdir(sec_dir):
            continue
        for fn in sorted(os.listdir(sec_dir)):
            if not fn.endswith(".html") or fn == "index.html" or fn.startswith("pagina-"):
                continue
            fp = os.path.join(sec_dir, fn)
            meta = extract_meta(fp)
            if not meta:
                continue
            title, desc = meta
            url = f"/{sec}/{fn}"
            if url in seen_urls:
                continue
            items.append({
                "t": title,
                "u": url,
                "c": label,
                "d": desc,
            })
            seen_urls.add(url)
            articles_count += 1

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, separators=(",", ":"))

    sz_kb = os.path.getsize(OUT) / 1024
    print(f"Generated {OUT}: {len(items)} entries ({perfis_count} perfis, {articles_count} artigos, {sz_kb:.1f} KB)")


if __name__ == "__main__":
    main()
