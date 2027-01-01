#!/usr/bin/env python3
"""Pós-varredura de colisão R1×R2: move as 7 versões do R2 cujos slugs o lote R1
também entregou completos, e gera 7 temas substitutos (próximos livres da fila,
ordem >174, todas as travas). As 2 colisões com stubs do R1 (60/231 palavras)
ficam no R2 e são registradas no relatório."""
import csv, json, os, re, shutil, sys, unicodedata

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
OUTBASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
src = open(f"{W}/build_gen.py").read().split('if __name__')[0]
ns = {}
exec(src, ns)
URLS = ns["URLS"]

def slugify(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return re.sub(r"-{2,}", "-", t)

R1DIR = f"{OUTBASE}/lote-r1-fe"
R2DIR = f"{OUTBASE}/lote-r2-fe"
R3DIR = f"{OUTBASE}/lote-r3-fe"
r1 = {f[:-3] for f in os.listdir(R1DIR) if f.endswith(".md")}
r2 = {f[:-3] for f in os.listdir(R2DIR) if f.endswith(".md")}
r3 = {f[:-3] for f in os.listdir(R3DIR) if f.endswith(".md")}

def words(p):
    t = open(p, encoding="utf-8").read()
    return len(ns["body_of"](t).split())

REMOVE, KEEP_STUB = [], []
for s in sorted(r1 & r2):
    w = words(f"{R1DIR}/{s}.md")
    (KEEP_STUB if w < 400 else REMOVE).append((s, w))
print("remover (R1 completo):", REMOVE)
print("manter (R1 stub):", KEEP_STUB)

os.makedirs(f"{W}/descartados-colisao-r1", exist_ok=True)
for s, _ in REMOVE:
    shutil.move(f"{R2DIR}/{s}.md", f"{W}/descartados-colisao-r1/{s}.md")
r2 -= {s for s, _ in REMOVE}

# ---- seleção dos substitutos ----
QC = f"{HOME}/workspace/vitrinecity-publish-work/correcoes-gsc/producao-api/QC-VARREDURA-LOTES-3-31.md"
stock = set(); inlist = False
for line in open(QC, encoding="utf-8"):
    if line.startswith("## Lista completa dos LIVRES"): inlist = True; continue
    if inlist and line.startswith("|") and "---" not in line:
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3 and c[0].isdigit(): stock.add(c[2])
site_slugs = {u.rsplit("/", 1)[-1].removesuffix(".html") for u in URLS}
SKIP = {52,54,57,74,75,76,84,91,92,93,100,106,108,111,122,137,142,148,152,168}
def noise(t):
    t = t.lower()
    if re.search(r"\b(letra|cifra|tradu[cç][aã]o)\b", t) and "bíbli" not in t: return True
    if t.startswith("jejum") and "deus" not in t and "bíbli" not in t: return True
    return False

rows = []
with open(f"{HOME}/workspace/vitrinecity-publish-work/colheita-google/fila-producao-radar-completa.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh): rows.append(r)
fe = sorted([r for r in rows if r["nicho"] == "fe"], key=lambda r: int(r["ordem"]))
used = r1 | r2 | r3 | {s["slug"] for s in ns["SEL"]}
reps, pul = [], []
for r in fe:
    o = int(r["ordem"])
    if o <= 174 or len(reps) >= len(REMOVE): continue
    slug = slugify(r["termo"])
    if o in SKIP or noise(r["termo"]):
        pul.append((o, r["termo"], "ruído")); continue
    if slug in site_slugs: pul.append((o, r["termo"], "já no sitemap")); continue
    if slug in stock: pul.append((o, r["termo"], "já no estoque 980")); continue
    if slug in used: pul.append((o, r["termo"], "slug em uso (R1/R2/R3/seleção)")); continue
    used.add(slug)
    reps.append({"ordem": o, "termo": r["termo"], "slug": slug, "cluster": r["cluster"],
                 "lote": "R2", "api": "DeepSeek", "dir": R2DIR})
print("substitutos:", [(x["ordem"], x["slug"]) for x in reps])
print("pulados na faixa:", pul)

# FAQ: 4 termos vizinhos da própria faixa da fila
def sibs(item):
    idx = fe.index(next(r for r in fe if int(r["ordem"]) == item["ordem"]))
    return [fe[(idx + k) % len(fe)]["termo"] for k in (1, 2, 3, 4)]

results = []
for item in reps:
    ns["LOTES"]["R2"] = ns["LOTES"]["R2"] + [item]  # pro siblings() não quebrar
    globals()["__item"] = item
    # process() usa siblings() do módulo — substituímos temporariamente
    orig_sib = ns["siblings"]
    ns["siblings"] = lambda it, _s=sibs: _s(it)
    st = ns["process"](item)
    ns["siblings"] = orig_sib
    results.append(st)
    print(st, flush=True)

json.dump({"removidos": REMOVE, "mantidos_stub": KEEP_STUB,
           "substitutos": results, "pulados_faixa": pul},
          open(f"{W}/replace.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FIM substitutos:", sum(1 for r in results if r["status"].startswith("ok")), "/", len(results))
