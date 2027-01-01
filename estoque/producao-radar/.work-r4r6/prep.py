#!/usr/bin/env python3
"""Seleção R4/R5/R6 da fila do Radar: próximos 150 temas LIVRES após R1–R3.
Travas: sitemap AO VIVO (5.408 URLs), slugs staged em R1/R2/R3, estoque de
980 textos livres da varredura, duplicados dentro da seleção.
Ruído: mesma régua dos lotes R2/R3 (SKIP explícito + guarda genérica)."""
import csv, json, os, re, sys, unicodedata
from xml.etree import ElementTree as ET

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r4r6"
BASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
CSV = f"{HOME}/workspace/vitrinecity-publish-work/colheita-google/fila-producao-radar-completa.csv"
QC = f"{HOME}/workspace/vitrinecity-publish-work/correcoes-gsc/producao-api/QC-VARREDURA-LOTES-3-31.md"

def slugify(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return re.sub(r"-{2,}", "-", t)

root = ET.parse(f"{W}/sitemap-live.xml").getroot()
urls = {loc.text.strip() for loc in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
def slug_of(u):
    return u.rsplit("/", 1)[-1].removesuffix(".html")
site_slugs = {slug_of(u) for u in urls}
print(f"sitemap ao vivo: {len(urls)} URLs, {len(site_slugs)} slugs", file=sys.stderr)

stock = set()
inlist = False
for line in open(QC, encoding="utf-8"):
    if line.startswith("## Lista completa dos LIVRES"):
        inlist = True; continue
    if inlist and line.startswith("|") and "---" not in line:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0].isdigit():
            stock.add(cells[2])
print(f"estoque livres (varredura): {len(stock)}", file=sys.stderr)

staged = {}
for d in ["lote-r1-fe", "lote-r2-fe", "lote-r3-fe"]:
    for f in os.listdir(f"{BASE}/{d}"):
        if f.endswith(".md"):
            staged[f[:-3]] = d
print(f"slugs staged R1-R3: {len(staged)}", file=sys.stderr)

rows = []
with open(CSV, encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        rows.append(r)
rows.sort(key=lambda r: int(r["ordem"]))

# Régua de ruído herdada dos lotes R1–R3 (ordens já visitadas) — mantida
# porque a varredura recomeça da ordem 1.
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
 152: "busca de tradução de título de música",
 156: "tema de jejum/saúde fora do nicho fé (guarda genérica)",
 163: "busca de letra/cifra/tradução de música (guarda genérica)",
 168: "oração kardecista — fora da linha católica do cluster de fé do site",
 169: "busca de letra/cifra/tradução de música (guarda genérica)",
 172: "tema de jejum/saúde fora do nicho fé (guarda genérica)",
 181: "busca de playback de música",
 187: "busca de letra de música",
 191: "pesqueiro (local comercial) — termo fora do nicho fé",
 194: "busca de cifra de música",
 195: "busca de letra de música",
 196: "mensagem espírita (Chico Xavier) — fora da linha católica do site",
 199: "busca de cifra de música",
 200: "busca de letra de música",
 # Revisão manual da varredura R4–R6 (mesma régua):
 1: "trecho de letra de música (frase de louvor sem intenção de conteúdo)",
 5: "trecho de letra de música",
 13: "título de livro com autor (busca bibliográfica)",
 17: "trecho de letra de música",
 28: "busca de PDF de livro com autor (busca bibliográfica)",
 43: "busca de música por artista (YouTube)",
 202: "pergunta de ortografia/gramática, fora do nicho fé",
 204: "termo de política partidária, fora da linha editorial de fé do site",
 232: "busca de partitura de música",
 258: "busca de filme ('onde assistir')",
 259: "busca de filme ('onde assistir')",
 270: "tema espírita (Emmanuel/Chico Xavier) — fora da linha católica do site",
 273: "busca de tradução de título de música",
 284: "busca de música (YouTube)",
 308: "termo de evento/local específico (Caminho da Fé), sem intenção clara de conteúdo de fé",
 320: "busca em espanhol, fora do idioma do site",
 321: "busca de tradução (frase em inglês)",
 338: "termo de jogo eletrônico (League of Legends), fora do nicho",
 340: "busca de partitura de música",
 342: "oração xamânica — fora da linha católica do site",
 343: "busca de música",
 349: "pesqueiro (local comercial) — termo fora do nicho fé",
 350: "busca de música por artista",
 354: "trecho de letra de música (busca de significado da frase)",
 362: "busca de música por artista",
 365: "busca de louvor por artista",
 373: "termo ambíguo ligado a figura controversa (João de Deus), fora da linha do site",
 378: "busca de música por artista",
 385: "busca de música gospel",
 386: "busca de nome de bebê, fora do conteúdo de fé do site",
 387: "termo de jogo eletrônico (League of Legends), fora do nicho",
}
def generic_noise(termo):
    t = termo.lower()
    if re.search(r"\b(letra|cifra|tradu[cç][aã]o|playback|karaok[eê]|partitura)\b", t) and "bíblia" not in t and "biblia" not in t:
        return "busca de letra/cifra/tradução/playback/partitura de música (guarda genérica)"
    if "onde assistir" in t:
        return "busca de filme/série ('onde assistir') (guarda genérica)"
    if "pesqueiro" in t:
        return "pesqueiro (local comercial) — fora do nicho fé (guarda genérica)"
    if t.startswith("jejum") and "deus" not in t and "bíbli" not in t:
        return "tema de jejum/saúde fora do nicho fé (guarda genérica)"
    return None

sel, pulados = [], []
used = set()
for r in rows:
    if len(sel) >= 150:
        break
    o = int(r["ordem"])
    termo, cluster, nicho = r["termo"], r["cluster"], r["nicho"]
    slug = slugify(termo)
    motivo = SKIP.get(o) or generic_noise(termo)
    if motivo:
        pulados.append({"ordem": o, "termo": termo, "motivo": motivo}); continue
    if slug in site_slugs:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug já publicado no sitemap ao vivo"}); continue
    if slug in staged:
        pulados.append({"ordem": o, "termo": termo, "motivo": f"slug já staged em {staged[slug]}"}); continue
    if slug in stock:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug já existe no estoque de 980 textos livres"}); continue
    if slug in used:
        pulados.append({"ordem": o, "termo": termo, "motivo": "slug repetido dentro da seleção R4-R6"}); continue
    used.add(slug)
    sel.append({"ordem": o, "termo": termo, "slug": slug, "cluster": cluster, "nicho": nicho})

print(f"selecionados: {len(sel)} | pulados: {len(pulados)}", file=sys.stderr)
json.dump({"selecao": sel, "pulados": pulados, "site_urls": sorted(urls)},
          open(f"{W}/selecao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
