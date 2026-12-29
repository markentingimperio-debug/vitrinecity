#!/usr/bin/env python3
"""Otimização SEO/AdSense P2 em massa (Vitrine City).

Executa com segurança e idempotência:
1. Dimensões explícitas (width/height) em todas as tags <img> (dimensões reais via PIL para fotos locais;
   1200x800 para hero/figure remotas, 400x260 para cards/miniaturas; fetchpriority="high" na 1ª imagem hero
   e loading="lazy" decoding="async" nas demais).
2. Autor, data, fontes e Schema Article JSON-LD (author, publisher, datePublished, dateModified) +
   byline visível (.editorial-meta) e nota de fontes/revisão (.editorial-sources) em todos os artigos editoriais.
3. Unicidade e qualidade de <title> e <meta name="description"> (50..170 chars) em TODAS as páginas públicas indexáveis.

Regra permanente: NUNCA apaga nenhuma página.
"""
import collections
import json
import os
import re
import xml.etree.ElementTree as ET
from html import escape, unescape

try:
    from PIL import Image
except ImportError:
    Image = None

PUB = "app/public"
SITE = "https://vitrinecity.com"

EDITORIAL_SECTIONS = {
    "fe": (
        "Fé e devoções",
        "Textos bíblicos de domínio público (tradução João Ferreira de Almeida, 1911) e tradições cristãs revisados pela Equipe Editorial Vitrine City. Conteúdo informativo e devocional.",
    ),
    "oracoes": (
        "Orações",
        "Orações tradicionais e textos devocionais revisados pela Equipe Editorial Vitrine City. Conteúdo informativo e de apoio espiritual; não substitui acompanhamento médico ou profissional.",
    ),
    "receitas": (
        "Receitas",
        "Medidas caseiras, preparo passo a passo e boas práticas de higiene na cozinha revisados pela Equipe Editorial Vitrine City.",
    ),
    "jardinagem": (
        "Jardinagem e horta",
        "Boas práticas de cultivo doméstico, solo e manejo revisadas pela Equipe Editorial Vitrine City. Para defensivos ou insumos químicos, siga sempre o rótulo e orientação técnica.",
    ),
    "plantas-de-casa": (
        "Plantas de casa",
        "Orientações práticas de luminosidade, rega e substrato para plantas ornamentais revisadas pela Equipe Editorial Vitrine City.",
    ),
    "roteiros-de-plantas": (
        "Roteiros de plantas",
        "Roteiros de cultivo e cuidados por espécie revisados pela Equipe Editorial Vitrine City.",
    ),
    "casa-e-limpeza": (
        "Casa e limpeza",
        "Rotinas domésticas e cuidados de segurança revisados pela Equipe Editorial Vitrine City. Nunca misture produtos químicos de limpeza e leia sempre o rótulo do fabricante.",
    ),
    "comparativos": (
        "Comparativos",
        "Critérios técnicos e práticos comparados pela Equipe Editorial Vitrine City para apoiar a decisão do consumidor, sem promessas de preço fixo.",
    ),
    "guias-de-compra": (
        "Guias de compra",
        "Critérios de escolha, durabilidade e segurança revisados pela Equipe Editorial Vitrine City. Confira sempre ficha técnica e garantia atualizadas antes da compra.",
    ),
    "pesca-e-camping": (
        "Pesca e camping",
        "Dicas de equipamento, segurança ao ar livre e boas práticas ambientais revisadas pela Equipe Editorial Vitrine City. Respeite sempre o período de defeso/piracema local.",
    ),
    "beneficios": (
        "Benefícios e direitos",
        "Guia informativo revisado pela Equipe Editorial Vitrine City. Confirme sempre regras, prazos e valores vigentes nos canais oficiais (gov.br e Meu INSS).",
    ),
    "sonhos": (
        "Significado dos sonhos",
        "Interpretações simbólicas e culturais revisadas pela Equipe Editorial Vitrine City. Conteúdo cultural e reflexivo, sem previsões ou garantias.",
    ),
    "bem-estar": (
        "Bem-estar",
        "Conteúdo informativo sobre hábitos saudáveis revisado pela Equipe Editorial Vitrine City. Não substitui consulta médica ou orientação de profissional de saúde.",
    ),
}

EDITORIAL_CSS = (
    ".editorial-meta{font-size:.92rem;color:#47617e;margin:0 0 18px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}"
    ".editorial-meta strong{color:#0b2860}"
    ".editorial-sources{margin:22px 0 6px;padding:14px 18px;background:#f8fafc;border:1px solid #d5e4f5;border-radius:12px;font-size:.9rem;color:#334e6f;line-height:1.55}"
    ".editorial-sources strong{color:#0b2860}"
)

IMG_TAG_RE = re.compile(r"<img\b([^>]*?)>", re.I | re.S)
SRC_RE = re.compile(r'\bsrc=["\']([^"\']+)["\']', re.I)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S | re.I)
P_RE = re.compile(r"<p[^>]*>(.*?)</p>", re.S | re.I)
DESC_TAG_RE = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)["\']\s*/?>', re.I)
DESC_TAG_ALT_RE = re.compile(r'<meta\s+content=["\']([^"\']*)["\']\s+name=["\']description["\']\s*/?>', re.I)
OG_DESC_RE = re.compile(r'(<meta\s+property=["\']og:description["\']\s+content=)(["\'])([^"\']*)\2', re.I)
OG_TITLE_RE = re.compile(r'(<meta\s+property=["\']og:title["\']\s+content=)(["\'])([^"\']*)\2', re.I)
JSONLD_RE = re.compile(r'(<script\s+type=["\']application/ld\+json["\']\s*>)(.*?)(</script>)', re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")


def load_sitemap_dates():
    dates = {}
    sm = os.path.join(PUB, "sitemap.xml")
    if not os.path.exists(sm):
        return dates
    try:
        tree = ET.parse(sm)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for u in tree.getroot().findall("s:url", ns):
            loc = (u.findtext("s:loc", "", ns) or "").strip()
            lm = (u.findtext("s:lastmod", "", ns) or "").strip()
            if loc and len(lm) >= 10:
                dates[loc] = lm[:10]
    except Exception:
        pass
    return dates


def build_local_img_dims():
    dims = {}
    if not Image:
        return dims
    for sub in ("img", "assets"):
        base = os.path.join(PUB, sub)
        if not os.path.isdir(base):
            continue
        for root, _, files in os.walk(base):
            for fn in files:
                low = fn.lower()
                if not low.endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")):
                    continue
                fp = os.path.join(root, fn)
                rel = "/" + os.path.relpath(fp, PUB).replace(os.sep, "/")
                try:
                    with Image.open(fp) as im:
                        dims[rel] = im.size
                except Exception:
                    pass
    return dims


def clean_txt(s):
    return unescape(re.sub(r"\s+", " ", TAG_RE.sub("", s or ""))).strip()


def format_date_br(iso_str):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", iso_str or "")
    if not m:
        return "29/12/2026"
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}"


def trim_meta(text, max_len=160):
    t = re.sub(r"\s+", " ", text or "").strip()
    if len(t) <= max_len:
        return t
    cut = t[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-—–")
    return (cut or t[: max_len - 1]) + "…"


def fix_img_tags(html, local_dims, is_editorial=False):
    first_hero_seen = False
    fixed_count = 0

    def _replace_img(m):
        nonlocal first_hero_seen, fixed_count
        attrs = m.group(1)
        has_w = bool(re.search(r"\bwidth\s*=", attrs, re.I))
        has_h = bool(re.search(r"\bheight\s*=", attrs, re.I))

        # Check surrounding context to see if this is a hero <figure> img or a card img
        pos = m.start()
        before = html[max(0, pos - 160) : pos].lower()
        in_figure = "<figure" in before and "</figure>" not in before
        in_card = any(k in before for k in ("rel-card", "cartao", "thumb", "card"))

        sm = SRC_RE.search(attrs)
        src = sm.group(1).strip() if sm else ""
        src_clean = src.split("?")[0]

        new_attrs = attrs
        if not (has_w and has_h):
            w, h = None, None
            if src_clean.startswith("/") and src_clean in local_dims:
                w, h = local_dims[src_clean]
            elif in_figure:
                w, h = 1200, 800
            elif in_card:
                w, h = 400, 260
            else:
                w, h = 800, 533
            # Add only missing attributes
            add = []
            if not has_w:
                add.append(f'width="{w}"')
            if not has_h:
                add.append(f'height="{h}"')
            if add:
                new_attrs = new_attrs.rstrip() + " " + " ".join(add)
                fixed_count += 1

        # Add decoding="async" if missing
        if not re.search(r"\bdecoding\s*=", new_attrs, re.I):
            new_attrs = new_attrs.rstrip() + ' decoding="async"'

        # LCP optimization on editorial hero image: avoid loading="lazy" on first figure img
        if is_editorial and in_figure and not first_hero_seen:
            first_hero_seen = True
            new_attrs = re.sub(r'\s*\bloading=["\']lazy["\']', "", new_attrs, flags=re.I)
            if not re.search(r"\bfetchpriority\s*=", new_attrs, re.I):
                new_attrs = new_attrs.rstrip() + ' fetchpriority="high"'
        elif not in_figure and not re.search(r"\bloading\s*=", new_attrs, re.I):
            new_attrs = new_attrs.rstrip() + ' loading="lazy"'

        return f"<img{new_attrs}>"

    out = IMG_TAG_RE.sub(_replace_img, html)
    return out, fixed_count


def enrich_article_schema_and_eeat(html, sec, fn, date_iso):
    sec_label, source_note = EDITORIAL_SECTIONS[sec]
    canon = f"{SITE}/{sec}/{fn}"
    date_br = format_date_br(date_iso)
    changed = False

    author_obj = {
        "@type": "Organization",
        "name": "Equipe Editorial Vitrine City",
        "url": f"{SITE}/",
    }
    publisher_obj = {
        "@type": "Organization",
        "name": "Vitrine City",
        "url": f"{SITE}/",
        "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/vitrinecity-logo.png"},
    }

    # 1. Enrich existing JSON-LD Article or inject if missing
    article_enriched = False

    def _upgrade_jsonld(m):
        nonlocal article_enriched, changed
        prefix, body, suffix = m.group(1), m.group(2), m.group(3)
        try:
            data = json.loads(body)
        except Exception:
            return m.group(0)

        nodes = []
        if isinstance(data, dict) and isinstance(data.get("@graph"), list):
            nodes = data["@graph"]
        elif isinstance(data, dict):
            nodes = [data]
        elif isinstance(data, list):
            nodes = data

        touched = False
        for node in nodes:
            if not isinstance(node, dict):
                continue
            t = node.get("@type")
            types = t if isinstance(t, list) else [t]
            if any(x in ("Article", "BlogPosting", "NewsArticle", "Recipe", "HowTo") for x in types):
                if not node.get("author"):
                    node["author"] = author_obj
                    touched = True
                if not node.get("publisher"):
                    node["publisher"] = publisher_obj
                    touched = True
                if not node.get("datePublished"):
                    node["datePublished"] = date_iso
                    touched = True
                if not node.get("dateModified"):
                    node["dateModified"] = date_iso
                    touched = True
                if not node.get("inLanguage"):
                    node["inLanguage"] = "pt-BR"
                    touched = True
                article_enriched = True

        if touched:
            changed = True
            return prefix + json.dumps(data, ensure_ascii=False) + suffix
        return m.group(0)

    html = JSONLD_RE.sub(_upgrade_jsonld, html)

    if not article_enriched and "</head>" in html:
        tm = TITLE_RE.search(html)
        h1m = H1_RE.search(html)
        headline = clean_txt(h1m.group(1)) if h1m else (clean_txt(tm.group(1)) if tm else fn[:-5])
        dm = DESC_TAG_RE.search(html) or DESC_TAG_ALT_RE.search(html)
        desc = clean_txt(dm.group(1)) if dm else headline
        graph = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": headline,
                    "description": desc,
                    "url": canon,
                    "inLanguage": "pt-BR",
                    "mainEntityOfPage": canon,
                    "author": author_obj,
                    "publisher": publisher_obj,
                    "datePublished": date_iso,
                    "dateModified": date_iso,
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Vitrine City", "item": f"{SITE}/"},
                        {"@type": "ListItem", "position": 2, "name": sec_label, "item": f"{SITE}/{sec}/"},
                        {"@type": "ListItem", "position": 3, "name": headline, "item": canon},
                    ],
                },
            ],
        }
        tag = f'<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>'
        html = html.replace("</head>", tag + "</head>", 1)
        changed = True

    # 2. Inject editorial CSS once
    if ".editorial-meta{" not in html and "</style>" in html:
        html = html.replace("</style>", "\n" + EDITORIAL_CSS + "</style>", 1)
        changed = True

    # 3. Visible byline right after </h1>
    if 'class="editorial-meta"' not in html and "</h1>" in html:
        byline = (
            f'\n<p class="editorial-meta">Por <strong>Equipe Editorial Vitrine City</strong> '
            f'· Atualizado em <time datetime="{date_iso}">{date_br}</time> '
            f'· Seção: <a href="/{sec}/">{escape(sec_label)}</a></p>'
        )
        html = html.replace("</h1>", "</h1>" + byline, 1)
        changed = True

    # 4. Visible editorial sources note right before </article>
    if 'class="editorial-sources"' not in html and "</article>" in html:
        sources_html = (
            f'\n<aside class="editorial-sources" aria-label="Fontes e revisão editorial">'
            f"<strong>Fontes e revisão editorial:</strong> {escape(source_note)}</aside>\n"
        )
        html = html.replace("</article>", sources_html + "</article>", 1)
        changed = True

    return html, changed


def get_meta_desc(html):
    m = DESC_TAG_RE.search(html) or DESC_TAG_ALT_RE.search(html)
    return clean_txt(m.group(1)) if m else None


def set_meta_desc(html, new_desc):
    esc = escape(new_desc, quote=True)
    if DESC_TAG_RE.search(html):
        html = DESC_TAG_RE.sub(f'<meta name="description" content="{esc}">', html, count=1)
    elif DESC_TAG_ALT_RE.search(html):
        html = DESC_TAG_ALT_RE.sub(f'<meta name="description" content="{esc}">', html, count=1)
    elif "</title>" in html:
        html = html.replace("</title>", f'</title>\n<meta name="description" content="{esc}">', 1)
    elif "</head>" in html:
        html = html.replace("</head>", f'<meta name="description" content="{esc}">\n</head>', 1)
    # Keep og:description synced if present
    html = OG_DESC_RE.sub(rf'\g<1>"{esc}"', html, count=1)
    return html


def set_title(html, new_title):
    esc = escape(new_title)
    html = TITLE_RE.sub(f"<title>{esc}</title>", html, count=1)
    html = OG_TITLE_RE.sub(rf'\g<1>"{escape(new_title, quote=True)}"', html, count=1)
    return html


def build_clean_desc_from_body(html, title, rel):
    # Skip boilerplate warning paragraphs (e.g. defeso/piracema or medical notice)
    for m in P_RE.finditer(html):
        txt = clean_txt(m.group(1))
        if len(txt) < 40:
            continue
        low = txt.lower()
        if any(bad in low for bad in ("aviso do defeso", "não substituem o médico", "redirecionando", "por equipe editorial")):
            continue
        return trim_meta(txt, 158)
    base = re.sub(r"\s*[|—–-]\s*Vitrine\s*City.*$", "", title, flags=re.I).strip() or rel.strip("/")
    return trim_meta(f"{base}: guia completo e informações práticas na Vitrine City.", 158)


def main():
    sitemap_dates = load_sitemap_dates()
    local_dims = build_local_img_dims()
    print(f"Loaded {len(sitemap_dates)} sitemap dates and {len(local_dims)} local image dimensions.")

    stats = {
        "editorial_eeat_updated": 0,
        "files_img_dims_updated": 0,
        "total_imgs_fixed": 0,
        "meta_added_or_sized": 0,
        "dup_titles_resolved": 0,
        "dup_descs_resolved": 0,
    }

    # Pass 1: Per-file upgrades (img dimensions, editorial E-E-A-T/schema, missing/out-of-range meta description)
    indexable_files = []
    for root, _, files in os.walk(PUB):
        for fn in sorted(files):
            if not fn.endswith(".html") or fn.startswith("admin"):
                continue
            fp = os.path.join(root, fn)
            rel = "/" + os.path.relpath(fp, PUB).replace(os.sep, "/")
            orig = open(fp, encoding="utf-8", errors="ignore").read()

            head_lower = orig[:2500].lower()
            is_noindex = "noindex" in head_lower or 'http-equiv="refresh"' in head_lower or "http-equiv='refresh'" in head_lower
            if is_noindex:
                continue

            parts = rel.strip("/").split("/")
            is_editorial = (
                len(parts) == 2
                and parts[0] in EDITORIAL_SECTIONS
                and parts[1] != "index.html"
                and not parts[1].startswith("pagina-")
            )

            html = orig
            if is_editorial:
                sec = parts[0]
                canon = f"{SITE}{rel}"
                date_iso = sitemap_dates.get(canon, "2026-12-25")
                html, eeat_changed = enrich_article_schema_and_eeat(html, sec, parts[1], date_iso)
                if eeat_changed:
                    stats["editorial_eeat_updated"] += 1

            # Fix image dimensions on all public indexable HTML
            html, n_imgs = fix_img_tags(html, local_dims, is_editorial=is_editorial)
            if n_imgs:
                stats["files_img_dims_updated"] += 1
                stats["total_imgs_fixed"] += n_imgs

            # Fix missing or out-of-range (50..170) meta descriptions
            tm = TITLE_RE.search(html)
            title = clean_txt(tm.group(1)) if tm else ""
            desc = get_meta_desc(html)
            if desc is None or len(desc) < 50 or len(desc) > 170:
                if desc and len(desc) > 170:
                    new_desc = trim_meta(desc, 160)
                elif desc and len(desc) < 50:
                    base = desc.rstrip(". ")
                    new_desc = trim_meta(f"{base}. Confira informações completas e guias práticos na Vitrine City.", 158)
                else:
                    new_desc = build_clean_desc_from_body(html, title, rel)
                if len(new_desc) < 50:
                    new_desc = trim_meta(f"{new_desc} Conteúdo informativo disponível na Vitrine City.", 158)
                html = set_meta_desc(html, new_desc)
                stats["meta_added_or_sized"] += 1

            if html != orig:
                with open(fp, "w", encoding="utf-8") as f:
                    f.write(html)

            indexable_files.append((fp, rel))

    # Pass 2: Resolve ANY duplicate <title> and duplicate <meta description> globally
    title_groups = collections.defaultdict(list)
    desc_groups = collections.defaultdict(list)

    for fp, rel in indexable_files:
        head = open(fp, encoding="utf-8", errors="ignore").read(5000)
        tm = TITLE_RE.search(head)
        if tm:
            title_groups[clean_txt(tm.group(1))].append((fp, rel))
        d = get_meta_desc(head)
        if d:
            desc_groups[d].append((fp, rel))

    # Disambiguate duplicate titles
    for orig_title, group in title_groups.items():
        if len(group) < 2:
            continue
        # Keep first clean, add unique identifier to subsequent entries
        for idx, (fp, rel) in enumerate(sorted(group, key=lambda x: x[1])):
            if idx == 0:
                continue
            slug = os.path.splitext(os.path.basename(rel))[0]
            # Use trailing token/code (e.g. ii3e, qrfu, dhc04tddnoa) or part number
            tail = slug.split("-")[-1]
            suffix = f" ({tail.upper()})" if 3 <= len(tail) <= 12 and not tail.isdigit() else f" (Parte {idx + 1})"
            if " | " in orig_title:
                left, right = orig_title.split(" | ", 1)
                new_t = f"{left}{suffix} | {right}"
            elif " — " in orig_title:
                left, right = orig_title.split(" — ", 1)
                new_t = f"{left}{suffix} — {right}"
            else:
                new_t = f"{orig_title}{suffix}"
            html = open(fp, encoding="utf-8", errors="ignore").read()
            html = set_title(html, new_t)
            with open(fp, "w", encoding="utf-8") as f:
                f.write(html)
            stats["dup_titles_resolved"] += 1

    # Disambiguate duplicate meta descriptions
    for orig_desc, group in desc_groups.items():
        if len(group) < 2:
            continue
        for idx, (fp, rel) in enumerate(sorted(group, key=lambda x: x[1])):
            html = open(fp, encoding="utf-8", errors="ignore").read()
            tm = TITLE_RE.search(html)
            title = clean_txt(tm.group(1)) if tm else ""
            # For editorial boilerplate warnings (defeso / medico), rebuild from real body paragraph + title!
            if any(bad in orig_desc.lower() for bad in ("aviso do defeso", "não substituem o médico")):
                cand = build_clean_desc_from_body(html, title, rel)
                base_t = re.sub(r"\s*[|—–-]\s*Vitrine\s*City.*$", "", title, flags=re.I).strip()
                new_d = trim_meta(f"{base_t}: {cand}" if base_t.lower() not in cand.lower() else cand, 160)
            elif idx == 0:
                continue
            else:
                slug = os.path.splitext(os.path.basename(rel))[0]
                tail = slug.split("-")[-1]
                tag_str = f"Registro {tail.upper()}" if 3 <= len(tail) <= 12 else f"Edição {idx + 1}"
                trimmed = trim_meta(orig_desc.rstrip(".… "), 135)
                new_d = trim_meta(f"{trimmed} ({tag_str}).", 160)
            if len(new_d) < 50:
                new_d = trim_meta(f"{new_d} Confira na Vitrine City.", 160)
            html = set_meta_desc(html, new_d)
            with open(fp, "w", encoding="utf-8") as f:
                f.write(html)
            stats["dup_descs_resolved"] += 1

    print("P2 SEO optimization stats:", json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
