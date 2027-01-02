#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Item 10 da remodelagem — lastmod REAL por URL no sitemap.

Constrói o mapa slug→data (scripts/lastmod-map.json) a partir do dateModified
(ou datePublished) do JSON-LD de cada página em app/public — a data real da
última alteração de conteúdo daquela URL — e reescreve o <lastmod> do
sitemap.xml URL a URL. URLs sem arquivo/data local mantêm o lastmod atual
(fonte "mantido"). Acaba com o lastmod em lote (milhares de URLs com a mesma
data de republicação).

Regra de manutenção: rodar depois de qualquer lote que altere conteúdo;
republicação sem mudança de conteúdo não muda o dateModified da página,
logo não muda o lastmod.

Uso: python3 scripts/corrigir-lastmod.py [--dry-run]
"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PUBLIC = REPO / "app/public"
SITEMAP = PUBLIC / "sitemap.xml"
MAPA = REPO / "scripts/lastmod-map.json"
SITE = "https://vitrinecity.com"

def data_da_pagina(path: Path):
    try:
        html = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None, None
    dm = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})"', html)
    if dm:
        return dm.group(1), "dateModified"
    dp = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})"', html)
    if dp:
        return dp.group(1), "datePublished"
    return None, None

def arquivo_da_url(url: str):
    p = url[len(SITE):].lstrip("/")
    if p == "":
        cand = PUBLIC / "index.html"
        return cand if cand.exists() else None
    cand = PUBLIC / p
    if cand.is_file():
        return cand
    if not p.endswith(".html"):
        cand2 = PUBLIC / p / "index.html"
        if cand2.is_file():
            return cand2
    return None

def main():
    dry = "--dry-run" in sys.argv
    xml = SITEMAP.read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    mapa = {}
    stats = {"dateModified": 0, "datePublished": 0, "mantido": 0}
    for url in urls:
        f = arquivo_da_url(url)
        data, fonte = data_da_pagina(f) if f else (None, None)
        if data:
            mapa[url] = {"data": data, "fonte": fonte}
            stats[fonte] += 1
        else:
            stats["mantido"] += 1
    def troca(m):
        bloco, loc, resto = m.group(1), m.group(2), m.group(3)
        if loc in mapa:
            nova = mapa[loc]["data"]
            if "<lastmod>" in resto:
                resto = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{nova}</lastmod>", resto, count=1)
            else:
                resto = f"<lastmod>{nova}</lastmod>" + resto
            return f"<url><loc>{loc}</loc>{resto}</url>"
        return bloco
    novo = re.sub(r"(<url><loc>([^<]+)</loc>(.*?)</url>)", troca, xml, flags=re.S)
    from collections import Counter
    antes = Counter(re.findall(r"<lastmod>([^<]+)</lastmod>", xml))
    depois = Counter(re.findall(r"<lastmod>([^<]+)</lastmod>", novo))
    print(json.dumps({
        "urls_total": len(urls), "fontes": stats,
        "datas_distintas_antes": len(antes), "datas_distintas_depois": len(depois),
        "top_antes": antes.most_common(3), "top_depois": depois.most_common(3),
        "dry_run": dry,
    }, ensure_ascii=False, indent=1))
    if not dry:
        MAPA.write_text(json.dumps(mapa, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        SITEMAP.write_text(novo, encoding="utf-8")

if __name__ == "__main__":
    main()
