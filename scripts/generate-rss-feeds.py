#!/usr/bin/env python3
"""Regeneração automática e determinística dos 6 feeds RSS da Vitrine City (P1).

Características:
- Gate de qualidade por página (exclui noindex, stubs, texto raso, título/meta fracos ou imagem ausente/quebrada).
- GUID estável baseado exclusivamente na URL canônica (<guid isPermaLink="true">).
- RSS 2.0 + Atom self-link + Media RSS (<media:content>) + <enclosure> válido com atributo length obrigatório.
- Ordenação estável por data real (JSON-LD dateModified/datePublished ou sitemap.xml lastmod) + qualidade + URL.
- Validação XML automática de todos os 6 feeds gerados (falha com exit 1 se algum feed ficar inválido ou vazio).
"""
import datetime
import email.utils
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from html import unescape
from xml.sax.saxutils import escape as xml_escape

PUB = "app/public"
SITE = "https://vitrinecity.com"

FEEDS = [
    {
        "filename": "feed.xml",
        "title": "Vitrine City — Novidades",
        "link": f"{SITE}/",
        "description": "Conteúdos recentes da Vitrine City: fé, orações, receitas, jardinagem, plantas, casa e guias úteis.",
        "sections": [
            "receitas",
            "fe",
            "oracoes",
            "jardinagem",
            "plantas-de-casa",
            "casa-e-limpeza",
            "guias-de-compra",
            "comparativos",
            "roteiros-de-plantas",
        ],
        "limit": 200,
        "balanced": True,
    },
    {
        "filename": "feed-fe-oracoes.xml",
        "title": "Vitrine City — Fé e Orações",
        "link": f"{SITE}/fe/",
        "description": "Orações, salmos e conteúdos de fé revisados da Vitrine City.",
        "sections": ["fe", "oracoes"],
        "limit": 200,
        "balanced": True,
    },
    {
        "filename": "feed-receitas.xml",
        "title": "Vitrine City — Receitas",
        "link": f"{SITE}/receitas/",
        "description": "Receitas caseiras passo a passo da Vitrine City.",
        "sections": ["receitas"],
        "limit": 200,
        "balanced": False,
    },
    {
        "filename": "feed-jardinagem-plantas.xml",
        "title": "Vitrine City — Jardinagem e Plantas",
        "link": f"{SITE}/jardinagem/",
        "description": "Guias práticos de jardinagem, hortas e plantas de casa da Vitrine City.",
        "sections": ["jardinagem", "plantas-de-casa", "roteiros-de-plantas"],
        "limit": 200,
        "balanced": True,
    },
    {
        "filename": "feed-casa-limpeza.xml",
        "title": "Vitrine City — Casa e Limpeza",
        "link": f"{SITE}/casa-e-limpeza/",
        "description": "Dicas práticas de limpeza e organização doméstica da Vitrine City.",
        "sections": ["casa-e-limpeza"],
        "limit": 200,
        "balanced": False,
    },
    {
        "filename": "feed-guias-comparativos.xml",
        "title": "Vitrine City — Guias e Comparativos",
        "link": f"{SITE}/guias-de-compra/",
        "description": "Guias de compra e comparativos úteis para o dia a dia na Vitrine City.",
        "sections": ["guias-de-compra", "comparativos"],
        "limit": 200,
        "balanced": True,
    },
]

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
DESC_RE = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)["\']', re.I)
CANON_RE = re.compile(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']', re.I)
NOINDEX_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', re.I)
REFRESH_RE = re.compile(r'http-equiv=["\']refresh["\']', re.I)
OG_IMG_RE = re.compile(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)["\']', re.I)
FIG_IMG_RE = re.compile(r'<figure\b[^>]*>.*?<img\b[^>]*src=["\']([^"\']+)["\']', re.S | re.I)
ANY_IMG_RE = re.compile(r'<img\b[^>]*src=["\']([^"\']+)["\']', re.I)
JSONLD_RE = re.compile(r'<script\s+type=["\']application/ld\+json["\']\s*>(.*?)</script>', re.S | re.I)
SCRIPT_STYLE_RE = re.compile(r'<(?:script|style)\b[^>]*>.*?</(?:script|style)>', re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")


POOL_FILE_RE = re.compile(r"^(.+?)(?:-v(\d+))?-vertical\.(jpg|jpeg|png)$", re.I)
POOL_GENERIC_RE = re.compile(r"^(.+)\.(jpg|jpeg|png|webp)$", re.I)


def load_pool_index():
    """slug -> arquivo em img/pool (verticais do banco têm prioridade:
    maior versão vence; genérico só entra se não houver vertical)."""
    pool_dir = os.path.join(PUB, "img", "pool")
    idx = {}
    if not os.path.isdir(pool_dir):
        return idx, []
    for nome in os.listdir(pool_dir):
        m = POOL_FILE_RE.match(nome)
        if m:
            slug, ver = m.group(1), int(m.group(2) or 0)
            if slug not in idx or ver > idx[slug][0]:
                idx[slug] = (ver, nome)
            continue
        g = POOL_GENERIC_RE.match(nome)
        if g and g.group(1) not in idx:
            idx[g.group(1)] = (-1, nome)
    return idx, sorted(idx, key=len, reverse=True)


def pool_match(slug, idx, ordenado):
    """Exato, ou maior slug do pool que é prefixo da página com fronteira
    de hífen (banco 'salmo-42' x página 'salmo-42-completo-...')."""
    if slug in idx:
        return idx[slug][1]
    for cand in ordenado:
        if slug.startswith(cand + "-"):
            return idx[cand][1]
    return None


def load_sitemap_dates():
    dates = {}
    sm = os.path.join(PUB, "sitemap.xml")
    if not os.path.exists(sm):
        return dates
    try:
        tree = ET.parse(sm)
        root = tree.getroot()
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for u in root.findall("s:url", ns):
            loc = (u.findtext("s:loc", "", ns) or "").strip()
            lm = (u.findtext("s:lastmod", "", ns) or "").strip()
            if loc and lm:
                dates[loc] = lm[:10]
    except Exception:
        pass
    return dates


def clean_text(s):
    return unescape(re.sub(r"\s+", " ", s or "")).strip()


def strip_brand(title):
    return re.sub(r"\s*[|—–-]\s*Vitrine\s*City.*$", "", title, flags=re.I).strip() or title


def parse_iso_date(date_str):
    if not date_str:
        return None
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", date_str.strip())
    if not m:
        return None
    try:
        return datetime.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), 12, 0, 0, tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def resolve_image(raw_src):
    if not raw_src:
        return None, 0, None
    src = raw_src.strip()
    if src.startswith("data:") or src.endswith(".svg"):
        return None, 0, None
    if src.startswith("/"):
        local_path = os.path.join(PUB, src.lstrip("/").split("?")[0])
        if not os.path.isfile(local_path):
            return None, 0, None
        size = os.path.getsize(local_path)
        if size < 1024:
            return None, 0, None
        url = f"{SITE}{src}"
    elif src.startswith("https://"):
        url = src
        size = 0
    else:
        return None, 0, None

    low = url.lower().split("?")[0]
    if low.endswith(".webp"):
        mime = "image/webp"
    elif low.endswith(".png"):
        mime = "image/png"
    else:
        mime = "image/jpeg"
    return url, size, mime


def inspect_article(fp, section, sitemap_dates, pool_idx=None, pool_ordenado=None):
    html = open(fp, encoding="utf-8", errors="ignore").read()
    if NOINDEX_RE.search(html) or REFRESH_RE.search(html):
        return None

    tm = TITLE_RE.search(html)
    dm = DESC_RE.search(html)
    cm = CANON_RE.search(html)
    if not tm or not dm or not cm:
        return None

    title = strip_brand(clean_text(tm.group(1)))
    desc = clean_text(dm.group(1))
    canon = cm.group(1).strip()

    # Quality gate (alinhado com equipe/qc-fiscal-pagina.py)
    if len(title) < 15 or not (50 <= len(desc) <= 175):
        return None
    if not canon.startswith(f"{SITE}/{section}/") or not canon.endswith(".html"):
        return None

    # Count words in visible text
    visible = TAG_RE.sub(" ", SCRIPT_STYLE_RE.sub(" ", html))
    words = len(visible.split())
    if words < 650:
        return None

    # Resolve primary image: vertical do banco hospedada (img/pool, casa
    # pelo slug) tem prioridade — é o formato de Pin; senão figure/og/img.
    img_url, img_len, img_mime = None, 0, None
    if pool_idx:
        slug = os.path.basename(canon)[:-5] if canon.endswith(".html") else ""
        nome_pool = pool_match(slug, pool_idx, pool_ordenado or []) if slug else None
        if nome_pool:
            caminho = os.path.join(PUB, "img", "pool", nome_pool)
            if os.path.isfile(caminho) and os.path.getsize(caminho) >= 1024:
                img_url = f"{SITE}/img/pool/{nome_pool}"
                img_len = os.path.getsize(caminho)
                img_mime = "image/png" if nome_pool.lower().endswith(".png") else "image/jpeg"
    if not img_url:
        for rx in (FIG_IMG_RE, OG_IMG_RE, ANY_IMG_RE):
            m = rx.search(html)
            if m:
                u, l, mt = resolve_image(m.group(1))
                if u:
                    img_url, img_len, img_mime = u, l, mt
                    break
    if not img_url:
        return None

    # Extract stable publication/modified date
    dt = None
    for m in JSONLD_RE.finditer(html):
        try:
            obj = json.loads(m.group(1))
            objs = obj if isinstance(obj, list) else [obj]
            for o in objs:
                if not isinstance(o, dict):
                    continue
                for k in ("dateModified", "datePublished"):
                    cand = parse_iso_date(str(o.get(k, "")))
                    if cand:
                        dt = cand
                        break
                if dt:
                    break
        except Exception:
            continue
        if dt:
            break

    if not dt and canon in sitemap_dates:
        dt = parse_iso_date(sitemap_dates[canon])
    if not dt:
        dt = datetime.datetime(2026, 12, 25, 12, 0, 0, tzinfo=datetime.timezone.utc)

    # Quality score (prefere >= 800w, foto local do pool, e links internos)
    qscore = (2 if words >= 800 else 1) + (1 if "/img/pool/" in img_url else 0) + (1 if "body-links" in html else 0)

    return {
        "title": title,
        "link": canon,
        "guid": canon,  # Estável: sempre a URL canônica exata
        "description": desc,
        "category": section,
        "dt": dt,
        "pubDate": email.utils.format_datetime(dt, usegmt=True),
        "img_url": img_url,
        "img_len": img_len,
        "img_mime": img_mime,
        "words": words,
        "qscore": qscore,
    }


def select_items(by_section, sections, limit, balanced):
    if not balanced or len(sections) == 1:
        pool = []
        for s in sections:
            pool.extend(by_section.get(s, []))
        pool.sort(key=lambda x: (x["dt"], x["qscore"], x["words"], x["guid"]), reverse=True)
        return pool[:limit]

    # Round-robin balanceado por seção garantindo diversidade sem spam
    queues = []
    for s in sections:
        arr = sorted(
            by_section.get(s, []),
            key=lambda x: (x["dt"], x["qscore"], x["words"], x["guid"]),
            reverse=True,
        )
        if arr:
            queues.append(arr)

    selected = []
    seen = set()
    idx = 0
    while len(selected) < limit and queues:
        progressed = False
        for q in queues:
            if idx < len(q) and len(selected) < limit:
                it = q[idx]
                if it["guid"] not in seen:
                    seen.add(it["guid"])
                    selected.append(it)
                    progressed = True
        if not progressed:
            break
        idx += 1
    return selected


def render_rss(cfg, items):
    self_url = f"{SITE}/{cfg['filename']}"
    if items:
        latest_dt = max(x["dt"] for x in items)
        build_date = email.utils.format_datetime(latest_dt, usegmt=True)
    else:
        build_date = email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc), usegmt=True)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        f"<title>{xml_escape(cfg['title'])}</title>",
        f"<link>{xml_escape(cfg['link'])}</link>",
        f"<description>{xml_escape(cfg['description'])}</description>",
        "<language>pt-BR</language>",
        f"<lastBuildDate>{build_date}</lastBuildDate>",
        f'<atom:link href="{xml_escape(self_url)}" rel="self" type="application/rss+xml"/>',
    ]

    for it in items:
        lines.extend([
            "<item>",
            f"<title>{xml_escape(it['title'])}</title>",
            f"<link>{xml_escape(it['link'])}</link>",
            f'<guid isPermaLink="true">{xml_escape(it["guid"])}</guid>',
            f"<description>{xml_escape(it['description'])}</description>",
            f"<category>{xml_escape(it['category'])}</category>",
            f"<pubDate>{it['pubDate']}</pubDate>",
            f'<media:content url="{xml_escape(it["img_url"])}" medium="image" type="{it["img_mime"]}"/>',
            f'<enclosure url="{xml_escape(it["img_url"])}" length="{it["img_len"]}" type="{it["img_mime"]}"/>',
            "</item>",
        ])

    lines.extend(["</channel>", "</rss>", ""])
    return "\n".join(lines)


def main():
    sitemap_dates = load_sitemap_dates()
    pool_idx, pool_ordenado = load_pool_index()
    print(f"Pool de imagens hospedadas: {len(pool_idx)} slugs casáveis.")
    all_sections = sorted({s for cfg in FEEDS for s in cfg["sections"]})
    by_section = {}
    scanned = 0
    passed = 0

    for sec in all_sections:
        sec_dir = os.path.join(PUB, sec)
        if not os.path.isdir(sec_dir):
            by_section[sec] = []
            continue
        arr = []
        for fn in sorted(os.listdir(sec_dir)):
            if not fn.endswith(".html") or fn == "index.html" or fn.startswith("pagina-"):
                continue
            scanned += 1
            item = inspect_article(os.path.join(sec_dir, fn), sec, sitemap_dates, pool_idx, pool_ordenado)
            if item:
                arr.append(item)
                passed += 1
        by_section[sec] = arr

    print(f"RSS quality gate: {passed}/{scanned} artigos elegíveis across {len(all_sections)} seções.")

    errors = 0
    for cfg in FEEDS:
        items = select_items(by_section, cfg["sections"], cfg["limit"], cfg["balanced"])
        xml_str = render_rss(cfg, items)
        out_path = os.path.join(PUB, cfg["filename"])
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(xml_str)
        # Validate well-formed XML + unique stable GUIDs + required enclosure length
        try:
            root = ET.fromstring(xml_str)
            ch = root.find("channel")
            xml_items = ch.findall("item")
            guids = [x.findtext("guid") for x in xml_items]
            assert len(xml_items) > 0, "feed vazio"
            assert len(guids) == len(set(guids)), "GUID duplicado"
            for x in xml_items:
                enc = x.find("enclosure")
                assert enc is not None and "length" in enc.attrib, "enclosure sem length"
            print(f"  OK {cfg['filename']}: {len(xml_items)} itens | GUIDs únicos={len(set(guids))} | bytes={len(xml_str.encode('utf-8'))}")
        except Exception as e:
            print(f"  ERRO {cfg['filename']}: {e}", file=sys.stderr)
            errors += 1

    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
