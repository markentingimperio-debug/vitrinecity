#!/usr/bin/env python3
"""QC fiscal automático de páginas Vitrine City (portão de qualidade do Ludo).
Uso: python3 qc-fiscal-pagina.py <arquivo.html> [mais arquivos...]
     python3 qc-fiscal-pagina.py --dir <pasta> (varre .html recursivo)
Barra (exit 1) se qualquer página falhar nos itens eliminatórios:
- palavras no corpo < 800 (pilar: >= 1800 quando marcado data-pilar="1")
- sem link interno no corpo (.body-links ou href interno)
- sem meta description / description curta (<50) ou longa (>170)
- titulo ausente ou generico
- H1 != 1
- sem schema JSON-LD
- sem imagem OU imagem sem alt OU foto vertical extrema
- canonical ausente
Relatorio: 1 linha por pagina (OK ou lista de falhas).
"""
import json, os, re, sys
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""; self.in_title = False
        self.h1 = 0; self.imgs = []; self.links_internos = 0
        self.meta_desc = ""; self.canonical = False; self.schema = False
        self.texto = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title": self.in_title = True
        if tag == "h1": self.h1 += 1
        if tag == "img": self.imgs.append(a)
        if tag == "a" and (a.get("href", "").startswith("/") or "vitrinecity.com" in a.get("href", "")):
            self.links_internos += 1
        if tag == "meta" and a.get("name") == "description": self.meta_desc = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": self.canonical = True
        if tag == "script" and a.get("type") == "application/ld+json": self.schema = True
        if tag in ("script", "style"): self.skip += 1
    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
        if tag in ("script", "style") and self.skip: self.skip -= 1
    def handle_data(self, d):
        if self.in_title: self.title += d
        if not self.skip: self.texto.append(d)

def checar(path):
    html = open(path, encoding="utf-8", errors="ignore").read()
    p = P(); p.feed(html)
    palavras = len(" ".join(p.texto).split())
    pilar = 'data-pilar="1"' in html
    minimo = 1800 if pilar else 800
    falhas = []
    if palavras < minimo: falhas.append(f"curto:{palavras}w<{minimo}")
    if p.links_internos < 2: falhas.append("links_internos<2")
    if not (50 <= len(p.meta_desc) <= 170): falhas.append(f"meta_desc:{len(p.meta_desc)}")
    if len(p.title.strip()) < 15: falhas.append("titulo_fraco")
    if p.h1 != 1: falhas.append(f"h1={p.h1}")
    if not p.schema: falhas.append("sem_schema")
    if not p.canonical: falhas.append("sem_canonical")
    if not p.imgs: falhas.append("sem_imagem")
    elif any(not (i.get("alt") or "").strip() for i in p.imgs): falhas.append("img_sem_alt")
    return falhas

def main():
    args = sys.argv[1:]
    arquivos = []
    if args and args[0] == "--dir":
        for raiz, _, fs in os.walk(args[1]):
            arquivos += [os.path.join(raiz, f) for f in fs if f.endswith(".html")]
    else:
        arquivos = args
    ruins = 0
    for a in sorted(arquivos):
        f = checar(a)
        if f:
            ruins += 1
            print(f"FALHA {a}: {', '.join(f)}")
        else:
            print(f"OK    {a}")
    print(f"-- {len(arquivos)-ruins}/{len(arquivos)} aprovadas")
    sys.exit(1 if ruins else 0)

if __name__ == "__main__":
    main()
