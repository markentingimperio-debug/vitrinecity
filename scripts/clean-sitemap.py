#!/usr/bin/env python3
"""Limpa e atualiza app/public/sitemap.xml preservando 100% das URLs válidas existentes (P2).

Regras rígidas:
- NUNCA remove páginas existentes válidas (preserva todas as URLs indexadas/com impressões/cliques).
- Remove apenas URLs inexistentes (404), páginas noindex/redirect stubs, páginas admin ou duplicatas.
- Adiciona novas páginas de paginação dos índices (/<secao>/pagina-N.html) e hubs públicos válidos ausentes.
- Valida XML final (bem formado, 0 duplicatas, 0 404, 0 noindex).
"""
import datetime
import os
import re
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

PUB = "app/public"
SITE = "https://vitrinecity.com"
SITEMAP = os.path.join(PUB, "sitemap.xml")
TODAY = datetime.date.today().isoformat()

SECTIONS = [
    "fe", "oracoes", "receitas", "jardinagem", "plantas-de-casa",
    "casa-e-limpeza", "comparativos", "guias-de-compra", "pesca-e-camping",
    "roteiros-de-plantas", "beneficios", "sonhos", "bem-estar",
]

CORE_HUBS = [
    f"{SITE}/",
    f"{SITE}/loja",
    f"{SITE}/cidade",
    f"{SITE}/loja-agrotecnica.html",
    f"{SITE}/perfis.html",
    f"{SITE}/para-empresas.html",
    f"{SITE}/buscar.html",
    f"{SITE}/stories/",
    f"{SITE}/solucoes.html",
    f"{SITE}/portfolio.html",
    f"{SITE}/entregas.html",
    f"{SITE}/descobrir.html",
    f"{SITE}/ofertas.html",
]

NOINDEX_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', re.I)
REFRESH_RE = re.compile(r'http-equiv=["\']refresh["\']', re.I)


def url_to_disk_path(loc):
    if not loc.startswith(SITE):
        return None
    path = loc[len(SITE):]
    if not path or path == "/":
        return os.path.join(PUB, "index.html")
    if path.endswith("/"):
        return os.path.join(PUB, path.lstrip("/"), "index.html")
    cand = os.path.join(PUB, path.lstrip("/"))
    if os.path.isfile(cand):
        return cand
    if os.path.isfile(cand + ".html"):
        return cand + ".html"
    return None


def is_valid_indexable(loc):
    fp = url_to_disk_path(loc)
    if not fp or not os.path.isfile(fp):
        return False, "404"
    bn = os.path.basename(fp)
    if bn.startswith("admin") or bn in ("404.html", "500.html", "home-simples-previa.html"):
        return False, "excluded"
    head = open(fp, encoding="utf-8", errors="ignore").read(2500)
    if NOINDEX_RE.search(head) or REFRESH_RE.search(head):
        return False, "noindex"
    return True, "ok"


def main():
    entries = {}  # loc -> (lastmod, changefreq, priority)
    removed_404 = 0
    removed_noindex = 0
    removed_dup = 0
    kept = 0

    if os.path.exists(SITEMAP):
        tree = ET.parse(SITEMAP)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for u in tree.getroot().findall("s:url", ns):
            loc = (u.findtext("s:loc", "", ns) or "").strip()
            lm = (u.findtext("s:lastmod", "", ns) or TODAY).strip()[:10]
            cf = (u.findtext("s:changefreq", "", ns) or "").strip()
            pr = (u.findtext("s:priority", "", ns) or "").strip()
            if not loc:
                continue
            if loc in entries:
                removed_dup += 1
                continue
            ok, reason = is_valid_indexable(loc)
            if not ok:
                if reason == "404":
                    removed_404 += 1
                else:
                    removed_noindex += 1
                continue
            entries[loc] = (lm, cf, pr)
            kept += 1

    added = 0
    # Ensure core hubs exist
    for hub in CORE_HUBS:
        if hub not in entries:
            ok, _ = is_valid_indexable(hub)
            if ok:
                entries[hub] = (TODAY, "daily" if hub == f"{SITE}/" else "weekly", "1.0" if hub == f"{SITE}/" else "0.8")
                added += 1

    # Ensure all section indexes + paginated pages (/sec/pagina-N.html) exist and have fresh lastmod
    for sec in SECTIONS:
        sec_dir = os.path.join(PUB, sec)
        if not os.path.isdir(sec_dir):
            continue
        idx_loc = f"{SITE}/{sec}/"
        if is_valid_indexable(idx_loc)[0]:
            if idx_loc not in entries:
                added += 1
            entries[idx_loc] = (TODAY, "daily", "0.8")
        for fn in sorted(os.listdir(sec_dir)):
            if fn.startswith("pagina-") and fn.endswith(".html"):
                loc = f"{SITE}/{sec}/{fn}"
                if is_valid_indexable(loc)[0]:
                    if loc not in entries:
                        added += 1
                    entries[loc] = (TODAY, "weekly", "0.6")

    # Sort deterministically: home first, core hubs, then alphabetical
    def sort_key(loc):
        if loc == f"{SITE}/":
            return (0, loc)
        if loc in CORE_HUBS:
            return (1, CORE_HUBS.index(loc), loc)
        return (2, loc)

    ordered = sorted(entries.keys(), key=sort_key)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc in ordered:
        lm, cf, pr = entries[loc]
        parts = [f"<url><loc>{xml_escape(loc)}</loc>"]
        if lm:
            parts.append(f"<lastmod>{xml_escape(lm)}</lastmod>")
        if cf:
            parts.append(f"<changefreq>{xml_escape(cf)}</changefreq>")
        if pr:
            parts.append(f"<priority>{xml_escape(pr)}</priority>")
        parts.append("</url>")
        lines.append("".join(parts))
    lines.append("</urlset>")
    xml_out = "\n".join(lines) + "\n"

    with open(SITEMAP, "w", encoding="utf-8") as f:
        f.write(xml_out)

    # Validate XML strictly
    root = ET.fromstring(xml_out)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    final_locs = [u.findtext("s:loc", "", ns) for u in root.findall("s:url", ns)]
    assert len(final_locs) == len(set(final_locs)), "Duplicate loc found!"
    print(
        f"Sitemap cleaned & validated: total={len(final_locs)} | kept={kept} | added={added} | "
        f"removed_404={removed_404} | removed_noindex={removed_noindex} | removed_dup={removed_dup}"
    )


if __name__ == "__main__":
    main()
