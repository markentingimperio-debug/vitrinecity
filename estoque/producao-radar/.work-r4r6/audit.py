#!/usr/bin/env python3
"""Auditoria final dos lotes R4/R5/R6 contra o sitemap ao vivo e a seleção."""
import json, os, re, statistics
from xml.etree import ElementTree as ET

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r4r6"
BASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"

root = ET.parse(f"{W}/sitemap-live.xml").getroot()
URLS = {loc.text.strip() for loc in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
site_slugs = {u.rsplit("/", 1)[-1].removesuffix(".html") for u in URLS}
staged_old = set()
for d in ["lote-r1-fe", "lote-r2-fe", "lote-r3-fe"]:
    staged_old |= {f[:-3] for f in os.listdir(f"{BASE}/{d}") if f.endswith(".md")}

D = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
SEL = D["selecao"]
LOTES = {"R4": SEL[:50], "R5": SEL[50:100], "R6": SEL[100:]}

def body_of(t):
    p = t.split("---", 2)
    return p[2] if len(p) >= 3 else ""

def first_para(body):
    for chunk in body.split("\n"):
        c = chunk.strip()
        if c and not c.startswith("#"):
            return c
    return ""

problems, audit = [], []
for lote, items in LOTES.items():
    d = f"{BASE}/lote-{lote.lower()}"
    files = {f[:-3] for f in os.listdir(d) if f.endswith(".md")}
    want = {i["slug"] for i in items}
    if files != want:
        problems.append(f"{lote}: arquivos != seleção (faltando {sorted(want-files)}, sobrando {sorted(files-want)})")
    for i in items:
        slug = i["slug"]
        t = open(f"{d}/{slug}.md", encoding="utf-8").read()
        fm = t.split("---", 2)[1] if t.startswith("---") else ""
        def get(k):
            m = re.search(rf"^{k}:\s*(.+)$", fm, re.M)
            return m.group(1).strip().strip('"') if m else ""
        body = body_of(t)
        words = len(body.split())
        links = re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body)
        bad = [u for u in links if u not in URLS]
        fp = first_para(body)
        row = {"lote": lote, "ordem": i["ordem"], "termo": i["termo"], "slug": slug,
               "api": get("api"), "palavras": words, "links": len(links),
               "meta_len": len(get("meta_description")), "title": get("title"),
               "faq": "Perguntas que as pessoas também fazem" in body,
               "leia": "## Leia também" in body,
               "primeiro_paragrafo_palavras": len(fp.split())}
        audit.append(row)
        if get("slug") != slug: problems.append(f"{slug}: slug do frontmatter diverge")
        if not get("title"): problems.append(f"{slug}: sem title")
        if not (60 <= row["meta_len"] <= 200): problems.append(f"{slug}: meta com {row['meta_len']} caracteres")
        if get("api") not in ("DeepSeek", "OpenAI"): problems.append(f"{slug}: api inesperada '{get('api')}'")
        if words < 800: problems.append(f"{slug}: corpo com {words} palavras (<800)")
        if bad: problems.append(f"{slug}: {len(bad)} links fora do sitemap")
        if not (10 <= len(links) <= 15): problems.append(f"{slug}: {len(links)} links (fora de 10-15)")
        if not row["faq"]: problems.append(f"{slug}: sem seção de perguntas")
        if not row["leia"]: problems.append(f"{slug}: sem 'Leia também'")
        if "[SEM DADO]" in t: problems.append(f"{slug}: contém [SEM DADO]")
        if slug in site_slugs: problems.append(f"{slug}: slug já está no sitemap ao vivo")
        if slug in staged_old: problems.append(f"{slug}: slug colide com R1-R3")
        if row["primeiro_paragrafo_palavras"] < 15: problems.append(f"{slug}: 1º parágrafo curto demais ({row['primeiro_paragrafo_palavras']} palavras)")

json.dump({"audit": audit, "problemas": problems},
          open(f"{W}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

from collections import Counter
print(f"arquivos auditados: {len(audit)}")
print("por api:", Counter(r['api'] for r in audit))
for lote in ["R4", "R5", "R6"]:
    ws = [r["palavras"] for r in audit if r["lote"] == lote]
    ls = [r["links"] for r in audit if r["lote"] == lote]
    print(f"{lote}: palavras min {min(ws)} med {int(statistics.median(ws))} max {max(ws)} | links min {min(ls)} max {max(ls)}")
ws = [r["palavras"] for r in audit]
print(f"GERAL: palavras min {min(ws)} med {int(statistics.median(ws))} max {max(ws)} | total links {sum(r['links'] for r in audit)}")
print(f"problemas: {len(problems)}")
for p in problems: print(" -", p)
