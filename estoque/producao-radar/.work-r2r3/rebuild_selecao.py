#!/usr/bin/env python3
"""Reconstrói a selecao.json ORIGINAL (perdida na limpeza do /tmp) a partir das
ordens registradas na primeira rodada de prep, com termo/cluster do CSV."""
import csv, json, os, re, unicodedata

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
CSV = f"{HOME}/workspace/vitrinecity-publish-work/colheita-google/fila-producao-radar-completa.csv"

def slugify(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return re.sub(r"-{2,}", "-", t)

R2_ORDENS = [51,53,55,56,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,77,78,79,80,81,82,83,85,86,87,88,89,90,94,95,96,97,98,99,101,102,103,104,105,107,109,110,112,113,114]
R3_ORDENS = [115,116,117,118,119,120,121,123,124,125,126,127,128,129,130,131,132,133,134,135,136,138,139,140,141,143,144,145,146,147,149,150,151,153,154,155,157,158,159,160,161,162,164,165,166,167,170,171,173,174]
assert len(R2_ORDENS) == 50 and len(R3_ORDENS) == 50

by_ordem = {}
with open(CSV, encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        by_ordem[int(r["ordem"])] = r

sel = []
for o in R2_ORDENS + R3_ORDENS:
    r = by_ordem[o]
    sel.append({"ordem": o, "termo": r["termo"], "slug": slugify(r["termo"]), "cluster": r["cluster"]})

PULADOS = [
 (52,"busca de letra de música"),(54,"trecho de música em inglês"),
 (57,"título de livro com autor (busca bibliográfica)"),(74,"título de filme"),
 (75,"tema de saúde (jejum intermitente/emagrecimento), fora do nicho fé"),
 (76,"nome de produto comercial (creme de pentear)"),(84,"busca de cifra de música"),
 (91,"busca de cifra de música"),(92,"busca de letra de música"),
 (93,"tema de saúde (jejum para exame de sangue), fora do nicho fé"),
 (100,"tema de saúde (jejum para exame de sangue), fora do nicho fé"),
 (106,"busca de música por artista"),
 (108,"tema de saúde (jejum para exame de sangue), fora do nicho fé"),
 (111,"busca de letra de música"),(122,"busca de música/artista"),
 (137,"busca de música por artista"),
 (142,"título de livro com autor (busca bibliográfica)"),(148,"busca de música"),
 (152,"busca de tradução de título de música"),
 (156,"tema de jejum/saúde fora do nicho fé (guarda genérica)"),
 (163,"busca de letra/cifra/tradução de música (guarda genérica)"),
 (168,"oração kardecista — fora da linha católica do cluster de fé do site"),
 (169,"busca de letra/cifra/tradução de música (guarda genérica)"),
 (172,"tema de jejum/saúde fora do nicho fé (guarda genérica)"),
]
pulados = [{"ordem": o, "termo": by_ordem[o]["termo"], "motivo": m} for o, m in PULADOS]

atual = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
json.dump({"selecao": sel, "pulados": pulados, "site_urls": atual["site_urls"]},
          open(f"{W}/selecao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("selecao reconstruida:", len(sel), "temas | pulados:", len(pulados))
print("R2:", sel[0]["slug"], "...", sel[49]["slug"])
print("R3:", sel[50]["slug"], "...", sel[99]["slug"])
