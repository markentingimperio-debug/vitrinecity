#!/usr/bin/env python3
"""Seleção R2/R3 da fila do Radar: aplica travas (sitemap ao vivo, estoque 980,
lote R1) e regras de ruído. (Recriado após limpeza do /tmp em 01/01.)"""
import csv, json, os, re, sys, unicodedata
from xml.etree import ElementTree as ET

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
CSV = f"{HOME}/workspace/vitrinecity-publish-work/colheita-google/fila-producao-radar-completa.csv"
QC = f"{HOME}/workspace/vitrinecity-publish-work/correcoes-gsc/producao-api/QC-VARREDURA-LOTES-3-31.md"
R1DIR = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/lote-r1-fe"

def slugify(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return re.sub(r"-{2,}", "-", t)

urls = set()
for f in ["sitemap.xml", "sitemap-f4-l001.xml", "sitemap-f4-anapolis-goiania-achadinhos.xml"]:
    root = ET.parse(f"{W}/{f}").getroot()
    for loc in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
        urls.add(loc.text.strip())
def slug_of(u):
    return u.rsplit("/", 1)[-1].removesuffix(".html")
site_slugs = {slug_of(u) for u in urls}
print(f"sitemap: {len(urls)} URLs, {len(site_slugs)} slugs", file=sys.stderr)

stock = set()
inlist = False
for line in open(QC, encoding="utf-8"):
    if line.startswith("## Lista completa dos LIVRES"):
        inlist = True; continue
    if inlist and line.startswith("|") and "---" not in line:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0].isdigit():
            stock.add(cells[2])
print(f"estoque livres: {len(stock)}", file=sys.stderr)

r1_slugs = {f[:-3] for f in os.listdir(R1DIR) if f.endswith(".md")}
print(f"R1 slugs atuais: {len(r1_slugs)}", file=sys.stderr)

rows = []
with open(CSV, encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        rows.append(r)
fe = [r for r in rows if r["nicho"] == "fe"]
fe.sort(key=lambda r: int(r["ordem"]))

SKIP = {
 52: "busca de letra de música",
 54: "trecho de música em inglês",
 57: "título de livro com autor (busca bibliográfica)",
 74: "título de filme",
 75: "tema de saúde (jejum intermitente/emagrecimento), fora do nicho fé",
 76: "nome de produto comercial (creme de pentear)",
 84: "busca de cifra de música",
 91: "busca de cifra de música",
 92: "busca de letra de música",
 93: "tema de saúde (jejum para exame de sangue), fora do nicho fé",
 100: "tema de saúde (jejum para exame de sangue), fora do nicho fé",
 106: "busca de música por artista",
 108: "tema de saúde (jejum para exame de sangue), fora do nicho fé",
 111: "busca de letra de música",
 122: "busca de música/artista",
 137: "busca de música por artista",
 142: "título de livro com autor (busca bibliográfica)",
 148: "busca de música",
}
def generic_noise(termo):
    t = termo.lower()
    if re.search(r"\b(letra|cifra|tradu[cç][aã]o)\b", t) and "bíblia" not in t and "biblia" not in t:
        return "busca de letra/cifra/tradução de música (guarda genérica)"
    if t.startswith("jejum") and "deus" not in t and "bíbli" not in t:
        return "tema de jejum/saúde fora do nicho fé (guarda genérica)"
    return None

sel, pulados = [], []
used = set()
for r in fe:
    o = int(r["ordem"])
    if o <= 50:
        continue
    if len(sel) >= 100:
        break
    termo, cluster = r["termo"], r["cluster"]
    slug = slugify(termo)
    motivo = SKIP.get(o) or generic_noise(termo)
    if motivo:
        pulados.append({"ordem": o, "termo": termo, "motivo": motivo}); continue
    if slug in site_slugs:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug já existe no sitemap ao vivo"}); continue
    if slug in stock:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug já existe no estoque de 980 textos livres"}); continue
    if slug in r1_slugs:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug já gerado no lote R1"}); continue
    if slug in used:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug repetido dentro da seleção R2/R3"}); continue
    used.add(slug)
    sel.append({"ordem": o, "termo": termo, "slug": slug, "cluster": cluster})

print(f"selecionados: {len(sel)} | pulados: {len(pulados)}", file=sys.stderr)
json.dump({"selecao": sel, "pulados": pulados, "site_urls": sorted(urls)},
          open(f"{W}/selecao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
