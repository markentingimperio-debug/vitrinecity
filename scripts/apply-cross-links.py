#!/usr/bin/env python3
"""
Cross-linking tematico entre secoes (Fase 1 / Otimizacao 4 da analise
G1 x Vitrine City, 2027-01-02): alem do "Leia tambem" intra-secao
(apply-structural-pattern.py), injeta nos artigos um bloco
<nav class="cross-links"> com ate 3 links para OUTRAS secoes, escolhidos
pela tabela editavel scripts/afinidades-crosslink.json (secao do artigo +
palavras-chave no titulo/slug).

Pipeline editorial: rodar DEPOIS de apply-structural-pattern.py nos lotes
de artigos (o bloco cruzado entra logo apos o </nav> do .body-links;
sem .body-links, entra antes do </article>).

Idempotente: artigo que ja tem .cross-links e contabilizado sem duplicar.
Destino que nao existe em app/public e pulado (nunca linka pra 404) e o
proprio artigo nunca entra na lista.

Uso:
  python3 scripts/apply-cross-links.py --files oracoes/oracao-....html receitas/....html
  python3 scripts/apply-cross-links.py --sections oracoes fe receitas
  python3 scripts/apply-cross-links.py --all --dry-run
"""

import argparse
import json
import re
import unicodedata
from pathlib import Path

PUBLIC_DIR = Path("app/public")
AFINIDADES_PATH = Path(__file__).with_name("afinidades-crosslink.json")

ALL_SECTIONS = [
    "fe", "oracoes", "receitas", "jardinagem", "casa-e-limpeza",
    "plantas-de-casa", "comparativos", "guias-de-compra", "pesca-e-camping",
    "roteiros-de-plantas", "predadores", "sonhos", "beneficios",
]

CROSS_CSS = (
    ".cross-links{background:#f2f8f0;border:1px solid #cfe3c8;border-left:5px solid #1e6b34;border-radius:12px;padding:16px 20px;margin:24px 0 6px}\n"
    ".cross-links h2{margin:0 0 10px;font-size:1.15rem;color:#14401f}\n"
    ".cross-links ul{margin:0;padding-left:1.3em}\n"
    ".cross-links li{margin:.35em 0}\n"
    ".cross-links a{color:#14532a;font-weight:700;text-decoration:underline;text-underline-offset:2px}\n"
    ".cross-links a:focus-visible{outline:3px solid #ffc628;outline-offset:2px;border-radius:4px}\n"
    ".cross-links .cross-tag{display:inline-block;font-size:.78rem;font-weight:700;color:#1e6b34;background:#e2efdb;border-radius:999px;padding:1px 9px;margin-left:6px;vertical-align:1px}\n"
)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[-_]+", " ", s)


def titulo_do_artigo(s: str, fpath: Path) -> str:
    m = re.search(r"<h1>(.*?)</h1>", s, re.S)
    base = re.sub(r"<[^>]+>", " ", m.group(1)) if m else fpath.stem
    return norm(base + " " + fpath.stem)


def escolher_links(sec: str, titulo_norm: str, self_href: str, afinidades, max_links: int):
    escolhidos = []
    vistos = {self_href}
    for regra in afinidades:
        if sec not in regra.get("secoes", []):
            continue
        palavras = [norm(p) for p in regra.get("palavras", [])]
        if palavras and not any(p in titulo_norm for p in palavras):
            continue
        for link in regra.get("links", []):
            href = link["href"]
            if href in vistos:
                continue
            if not (PUBLIC_DIR / href.lstrip("/")).exists():
                continue
            escolhidos.append(link)
            vistos.add(href)
            if len(escolhidos) >= max_links:
                return escolhidos
    return escolhidos


def patch_article(fpath: Path, sec: str, afinidades, max_links: int):
    s = fpath.read_text(encoding="utf-8", errors="ignore")
    if 'class="cross-links"' in s:
        return "already_done", []
    if "</article>" not in s or "</style>" not in s:
        return "skipped_non_standard", []

    self_href = f"/{sec}/{fpath.name}"
    links = escolher_links(sec, titulo_do_artigo(s, fpath), self_href, afinidades, max_links)
    if not links:
        return "sem_afinidade", []

    s2 = s
    if ".cross-links{" not in s2:
        s2 = s2.replace("</style>", "\n" + CROSS_CSS + "</style>", 1)

    items = "".join(
        f'<li><a href="{l["href"]}">{l["titulo"]}</a>'
        f'<span class="cross-tag">{l["secao_destino"]}</span></li>'
        for l in links
    )
    block = (
        '<nav class="cross-links" aria-label="Veja também em outras seções">'
        "<h2>Veja também</h2>"
        f"<ul>{items}</ul></nav>\n"
    )
    m = re.search(r'(<nav class="body-links".*?</nav>)\n?', s2, re.S)
    if m:
        s2 = s2[: m.end()] + block + s2[m.end():]
    else:
        s2 = s2.replace("</article>", block + "</article>", 1)

    if s2 == s:
        return "already_done", []
    fpath.write_text(s2, encoding="utf-8")
    return "changed", [l["href"] for l in links]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", nargs="+", help="Seções para varrer")
    ap.add_argument("--files", nargs="+", help="Arquivos relativos a app/public (ex.: oracoes/x.html)")
    ap.add_argument("--all", action="store_true", help="Todas as seções editoriais")
    ap.add_argument("--dry-run", action="store_true", help="Só mostra o que faria (não escreve)")
    args = ap.parse_args()

    cfg = json.loads(AFINIDADES_PATH.read_text(encoding="utf-8"))
    afinidades = cfg["afinidades"]
    max_links = int(cfg.get("max_links", 3))

    alvos = []  # (fpath, sec)
    if args.files:
        for rel in args.files:
            p = PUBLIC_DIR / rel
            alvos.append((p, rel.split("/")[0]))
    else:
        sections = ALL_SECTIONS if args.all else (args.sections or [])
        if not sections:
            raise SystemExit("Informe --files, --sections ou --all")
        for sec in sections:
            sec_dir = PUBLIC_DIR / sec
            if not sec_dir.exists():
                print(f"[AVISO] Seção inexistente: {sec}")
                continue
            for f in sorted(sec_dir.glob("*.html")):
                if f.name != "index.html" and not re.match(r"pagina-\d+\.html", f.name):
                    alvos.append((f, sec))

    totais = {"changed": 0, "already_done": 0, "skipped_non_standard": 0, "sem_afinidade": 0}
    for fpath, sec in alvos:
        if not fpath.exists():
            print(f"[ERRO] arquivo inexistente: {fpath}")
            totais["skipped_non_standard"] += 1
            continue
        if args.dry_run:
            s = fpath.read_text(encoding="utf-8", errors="ignore")
            if 'class="cross-links"' in s:
                res, links = "already_done", []
            elif "</article>" not in s:
                res, links = "skipped_non_standard", []
            else:
                links = escolher_links(sec, titulo_do_artigo(s, fpath),
                                       f"/{sec}/{fpath.name}", afinidades, max_links)
                res = "changed" if links else "sem_afinidade"
        else:
            res, links = patch_article(fpath, sec, afinidades, max_links)
        totais[res] += 1
        if res == "changed":
            print(f"[OK] /{sec}/{fpath.name} -> {links}")
    print(f"TOTAL {totais} (dry_run={args.dry_run})")


if __name__ == "__main__":
    main()
