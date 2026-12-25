#!/usr/bin/env python3
"""
Aplica o padrão estrutural aprovado no QC da amostra (2026-12-25) nas páginas de artigo da Vitrine City:
  1. figure img com max-height:460px (320px em mobile <=560px) + object-fit:cover + object-position:center;
  2. Bloco contextual .body-links dentro de </article> com 3 artigos da mesma categoria + link do índice da seção.

Idempotente: páginas já atualizadas são contabilizadas sem duplicar CSS ou blocos.

Uso:
  python3 scripts/apply-structural-pattern.py --sections fe oracoes receitas jardinagem --update-sitemap --urls-out /tmp/lote1.txt
  python3 scripts/apply-structural-pattern.py --all --update-sitemap
"""

import argparse
import datetime
import re
from pathlib import Path

PUBLIC_DIR = Path("app/public")
SITEMAP_PATH = PUBLIC_DIR / "sitemap.xml"

ALL_SECTIONS = [
    "fe",
    "oracoes",
    "receitas",
    "jardinagem",
    "casa-e-limpeza",
    "plantas-de-casa",
    "comparativos",
    "guias-de-compra",
    "pesca-e-camping",
    "roteiros-de-plantas",
    "predadores",
]

SECTION_LABELS = {
    "fe": "Fé e devoções",
    "oracoes": "Orações",
    "receitas": "Receitas",
    "jardinagem": "Jardinagem e horta",
    "casa-e-limpeza": "Casa e limpeza",
    "plantas-de-casa": "Plantas de casa",
    "comparativos": "Comparativos",
    "guias-de-compra": "Guias de compra",
    "pesca-e-camping": "Pesca e camping",
    "roteiros-de-plantas": "Roteiros de plantas",
    "predadores": "Predadores",
}

OLD_IMG_CSS = "figure{margin:0 0 22px}figure img{width:100%;height:auto;border-radius:14px;display:block}"
NEW_IMG_CSS = "figure{margin:0 0 22px}figure img{width:100%;height:auto;max-height:460px;object-fit:cover;object-position:center;border-radius:14px;display:block}"
OLD_MEDIA = "@media(max-width:560px){body{font-size:18px}.card{padding:20px}}"
NEW_MEDIA = "@media(max-width:560px){body{font-size:18px}.card{padding:20px}figure img{max-height:320px}}"

BODY_LINKS_CSS = (
    ".body-links{background:#f4f8ff;border:1px solid #cfe0f5;border-left:5px solid #1768e6;border-radius:12px;padding:16px 20px;margin:24px 0 6px}\n"
    ".body-links h2{margin:0 0 10px;font-size:1.15rem;color:#0b2860}\n"
    ".body-links ul{margin:0 0 10px;padding-left:1.3em}\n"
    ".body-links li{margin:.35em 0}\n"
    ".body-links a{color:#0f4db8;font-weight:700;text-decoration:underline;text-underline-offset:2px}\n"
    ".body-links a:focus-visible{outline:3px solid #ffc628;outline-offset:2px;border-radius:4px}\n"
    ".body-links .sec-link{margin:0;font-size:.98rem}\n"
)


def build_section_fallback_index(sec_dir: Path, sec: str):
    items = []
    for f in sorted(sec_dir.glob("*.html")):
        if f.name == "index.html":
            continue
        s = f.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<h1>(.*?)</h1>", s)
        if m:
            items.append((f"/{sec}/{f.name}", m.group(1).strip()))
        if len(items) >= 12:
            break
    return items


def patch_article(fpath: Path, sec: str, fallback_pool: list):
    s = fpath.read_text(encoding="utf-8", errors="ignore")
    has_new_css = NEW_IMG_CSS in s
    has_body_links = 'class="body-links"' in s

    if has_new_css and has_body_links:
        return "already_done"

    if OLD_IMG_CSS not in s and not has_new_css:
        return "skipped_non_standard"
    if "</article>" not in s:
        return "skipped_non_standard"

    s2 = s
    if not has_new_css:
        s2 = s2.replace(OLD_IMG_CSS, NEW_IMG_CSS, 1)

    if ".body-links{" not in s2:
        if OLD_MEDIA in s2:
            s2 = s2.replace(OLD_MEDIA, BODY_LINKS_CSS + NEW_MEDIA, 1)
        elif "</style>" in s2:
            s2 = s2.replace("</style>", "\n" + BODY_LINKS_CSS + "</style>", 1)

    if not has_body_links:
        km = re.search(r'<span class="kicker">(.*?)</span>', s2)
        kicker = km.group(1).strip() if km else SECTION_LABELS.get(sec, sec)
        self_href = f"/{sec}/{fpath.name}"

        chosen = []
        seen = {self_href}
        rels = re.findall(r'<a class="rel-card" href="([^"]+)"><img[^>]+><b>(.*?)</b></a>', s2)
        for href, title in rels:
            if href in seen:
                continue
            if href.startswith(f"/{sec}/") and (PUBLIC_DIR / href.lstrip("/")).exists():
                chosen.append((href, title.strip()))
                seen.add(href)
            if len(chosen) == 3:
                break

        if len(chosen) < 3:
            for href, title in fallback_pool:
                if href in seen:
                    continue
                chosen.append((href, title))
                seen.add(href)
                if len(chosen) == 3:
                    break

        items_html = "".join(f'<li><a href="{href}">{title}</a></li>' for href, title in chosen)
        block_html = (
            f'<nav class="body-links" aria-label="Leia também em {kicker}">'
            f'<h2>Leia também em {kicker}</h2>'
            f'<ul>{items_html}</ul>'
            f'<p class="sec-link">Veja todos os conteúdos em <a href="/{sec}/">{kicker}</a>.</p>'
            f'</nav>\n'
        )
        s2 = s2.replace("</article>", block_html + "</article>", 1)

    if s2 == s:
        return "already_done"

    fpath.write_text(s2, encoding="utf-8")
    return "changed"


def update_sitemap_lastmod(urls: list, today_str: str) -> int:
    if not urls or not SITEMAP_PATH.exists():
        return 0
    url_set = set(urls)
    sm = SITEMAP_PATH.read_text(encoding="utf-8")
    updated = 0

    def repl(match):
        nonlocal updated
        loc = match.group(1).strip()
        if loc in url_set:
            updated += 1
            return f"<url>\n    <loc>{loc}</loc>\n    <lastmod>{today_str}</lastmod>\n  </url>"
        return match.group(0)

    sm2 = re.sub(
        r"<url>\s*<loc>([^<]+)</loc>\s*<lastmod>[^<]*</lastmod>\s*</url>",
        repl,
        sm,
    )
    if sm2 != sm:
        SITEMAP_PATH.write_text(sm2, encoding="utf-8")
    return updated


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", nargs="+", help="Seções para aplicar o padrão estrutural")
    ap.add_argument("--all", action="store_true", help="Aplicar em todas as seções editoriais")
    ap.add_argument("--update-sitemap", action="store_true", help="Atualizar lastmod no sitemap.xml")
    ap.add_argument("--urls-out", help="Gravar lista de URLs alteradas (1 por linha) para IndexNow")
    ap.add_argument("--date", default=datetime.date.today().isoformat(), help="Data lastmod (YYYY-MM-DD)")
    args = ap.parse_args()

    sections = ALL_SECTIONS if args.all else (args.sections or [])
    if not sections:
        raise SystemExit("Informe --sections <sec...> ou --all")

    changed_urls = []
    totals = {"changed": 0, "already_done": 0, "skipped_non_standard": 0, "total": 0}

    for sec in sections:
        sec_dir = PUBLIC_DIR / sec
        if not sec_dir.exists():
            print(f"[AVISO] Seção inexistente: {sec}")
            continue
        fallback = build_section_fallback_index(sec_dir, sec)
        c = {"changed": 0, "already_done": 0, "skipped_non_standard": 0, "total": 0}
        for f in sorted(sec_dir.glob("*.html")):
            if f.name == "index.html":
                continue
            c["total"] += 1
            res = patch_article(f, sec, fallback)
            c[res] += 1
            if res == "changed":
                changed_urls.append(f"https://vitrinecity.com/{sec}/{f.name}")
        for k in totals:
            totals[k] += c[k]
        print(
            f"/{sec}/ | total={c['total']:3d} | alteradas={c['changed']:3d} | "
            f"ja_ok={c['already_done']:3d} | fora_padrao={c['skipped_non_standard']:2d}"
        )

    print(
        f"TOTAL | total={totals['total']} | alteradas={totals['changed']} | "
        f"ja_ok={totals['already_done']} | fora_padrao={totals['skipped_non_standard']}"
    )

    if args.update_sitemap and changed_urls:
        sm_upd = update_sitemap_lastmod(changed_urls, args.date)
        print(f"SITEMAP lastmod atualizado ({args.date}): {sm_upd} URLs")

    if args.urls_out:
        out_p = Path(args.urls_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text("\n".join(changed_urls) + ("\n" if changed_urls else ""), encoding="utf-8")
        print(f"URLs salvas em {out_p}: {len(changed_urls)}")


if __name__ == "__main__":
    main()
