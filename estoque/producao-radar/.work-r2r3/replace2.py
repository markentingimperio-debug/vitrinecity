#!/usr/bin/env python3
"""Troca o substituto #181 (busca de playback de música — ruído que a guarda
não pegou) por 1 tema livre seguinte da fila, mesmas travas."""
import csv, json, os, re, shutil, unicodedata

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

R2DIR = f"{OUTBASE}/lote-r2-fe"
bad = "promessa-de-deus-lea-mendonca-playback"
shutil.move(f"{R2DIR}/{bad}.md", f"{W}/descartados-colisao-r1/{bad}.md")
print("removido:", bad)

r1 = {f[:-3] for f in os.listdir(f"{OUTBASE}/lote-r1-fe") if f.endswith(".md")}
r2 = {f[:-3] for f in os.listdir(R2DIR) if f.endswith(".md")}
r3 = {f[:-3] for f in os.listdir(f"{OUTBASE}/lote-r3-fe") if f.endswith(".md")}
QC = f"{HOME}/workspace/vitrinecity-publish-work/correcoes-gsc/producao-api/QC-VARREDURA-LOTES-3-31.md"
stock = set(); inlist = False
for line in open(QC, encoding="utf-8"):
    if line.startswith("## Lista completa dos LIVRES"): inlist = True; continue
    if inlist and line.startswith("|") and "---" not in line:
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3 and c[0].isdigit(): stock.add(c[2])
site_slugs = {u.rsplit("/", 1)[-1].removesuffix(".html") for u in URLS}
def noise(t):
    t = t.lower()
    if re.search(r"\b(letra|cifra|tradu[cç][aã]o|playback)\b", t) and "bíbli" not in t: return True
    if t.startswith("jejum") and "deus" not in t and "bíbli" not in t: return True
    return False

rows = []
with open(f"{HOME}/workspace/vitrinecity-publish-work/colheita-google/fila-producao-radar-completa.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh): rows.append(r)
fe = sorted([r for r in rows if r["nicho"] == "fe"], key=lambda r: int(r["ordem"]))
used = r1 | r2 | r3 | {s["slug"] for s in ns["SEL"]}
item, pul = None, []
for r in fe:
    o = int(r["ordem"])
    if o <= 181: continue
    slug = slugify(r["termo"])
    if noise(r["termo"]): pul.append((o, r["termo"], "ruído")); continue
    if slug in site_slugs: pul.append((o, r["termo"], "já no sitemap")); continue
    if slug in stock: pul.append((o, r["termo"], "já no estoque 980")); continue
    if slug in used: pul.append((o, r["termo"], "slug em uso")); continue
    item = {"ordem": o, "termo": r["termo"], "slug": slug, "cluster": r["cluster"],
            "lote": "R2", "api": "DeepSeek", "dir": R2DIR}
    break
print("novo substituto:", item["ordem"], item["slug"], "| pulados:", pul)

idx = fe.index(next(r for r in fe if int(r["ordem"]) == item["ordem"]))
orig_sib = ns["siblings"]
ns["siblings"] = lambda it: [fe[(idx + k) % len(fe)]["termo"] for k in (1, 2, 3, 4)]
st = ns["process"](item)
ns["siblings"] = orig_sib
print(st)
json.dump({"removido_playback": bad, "novo": st, "pulados": pul},
          open(f"{W}/replace2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
