#!/usr/bin/env python3
"""Auditoria final dos lotes R2/R3 em disco + dados pro relatório."""
import json, os, re, statistics

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
OUTBASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
D = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
URLS = set(D["site_urls"])
site_slugs = {u.rsplit("/", 1)[-1].removesuffix(".html") for u in URLS}
QC = f"{HOME}/workspace/vitrinecity-publish-work/correcoes-gsc/producao-api/QC-VARREDURA-LOTES-3-31.md"
stock = set(); inlist = False
for line in open(QC, encoding="utf-8"):
    if line.startswith("## Lista completa dos LIVRES"): inlist = True; continue
    if inlist and line.startswith("|") and "---" not in line:
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3 and c[0].isdigit(): stock.add(c[2])
r1 = {f[:-3] for f in os.listdir(f"{OUTBASE}/lote-r1-fe") if f.endswith(".md")}

def body_of(t):
    p = t.split("---", 2)
    return p[2] if len(p) >= 3 else t

out = {}
for lote, d in [("R2", "lote-r2-fe"), ("R3", "lote-r3-fe")]:
    rows, problems = [], []
    for f in sorted(os.listdir(f"{OUTBASE}/{d}")):
        if not f.endswith(".md"): continue
        slug = f[:-3]
        t = open(f"{OUTBASE}/{d}/{f}", encoding="utf-8").read()
        body = body_of(t)
        fm = t.split("---", 2)[1] if t.startswith("---") and t.count("---") >= 2 else ""
        api_m = re.search(r"^api:\s*(.+)$", fm, re.M)
        links = re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body)
        words = len(body.split())
        checks = {
            "frontmatter": bool(fm) and all(k in fm for k in ["title:", "meta_description:", "slug:", "cluster:", "api:"]),
            "slug_ok": f"slug: {slug}" in fm,
            "sem_placeholder": "[SEM DADO]" not in t and "```" not in body,
            "links_reais": all(u in URLS for u in links),
            "links_faixa": 10 <= len(links) <= 15,
            "palavras_min": words >= 850,
            "faq": "Perguntas que as pessoas também fazem" in body,
            "leia_tambem": "## Leia também" in body,
            "fora_sitemap": slug not in site_slugs,
            "fora_estoque": slug not in stock,
        }
        bad = [k for k, v in checks.items() if not v]
        if bad: problems.append({"slug": slug, "falhas": bad, "palavras": words, "links": len(links)})
        rows.append({"slug": slug, "api": api_m.group(1).strip() if api_m else "?",
                     "palavras": words, "links": len(links)})
    ws = [r["palavras"] for r in rows]; ls = [r["links"] for r in rows]
    out[lote] = {"n": len(rows), "rows": rows, "problemas": problems,
                 "deepseek": sum(1 for r in rows if r["api"] == "DeepSeek"),
                 "openai": sum(1 for r in rows if r["api"] == "OpenAI"),
                 "palavras": {"min": min(ws), "mediana": int(statistics.median(ws)), "max": max(ws)},
                 "links": {"min": min(ls), "mediana": int(statistics.median(ls)), "max": max(ls)},
                 "abaixo850": [r["slug"] for r in rows if r["palavras"] < 850]}
    print(lote, out[lote]["n"], "arquivos | DS", out[lote]["deepseek"], "OA", out[lote]["openai"],
          "| palavras", out[lote]["palavras"], "| links", out[lote]["links"], "| problemas:", problems)

r2s = {r["slug"] for r in out["R2"]["rows"]}; r3s = {r["slug"] for r in out["R3"]["rows"]}
out["colisoes"] = {"R1xR2": sorted(r1 & r2s), "R1xR3": sorted(r1 & r3s), "R2xR3": sorted(r2s & r3s),
                   "r1_total": len(r1)}
print("colisões:", out["colisoes"])
json.dump(out, open(f"{W}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
