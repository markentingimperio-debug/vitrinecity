#!/usr/bin/env python3
"""Parse dos JSONs brutos do local-search: filtra farmácias/drogarias,
deduplica por place_id (fallback nome+endereço), descarta fechadas permanentemente,
cruza com as páginas já no ar e gera CSV + dados pra o relatório."""
import json, os, re, glob, unicodedata, csv, collections

BASE = os.path.expanduser("~/workspace/vitrinecity-publish-work/levantamento-farmacias")
RAW = os.path.join(BASE, "raw")

def norm(s):
    s = (s or "").lower()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

# cidade esperada por prefixo do arquivo
def cidade_do_arquivo(fn):
    base = os.path.basename(fn)
    if base.startswith("goiania"): return "Goiânia"
    if base.startswith("aparecida"): return "Aparecida de Goiânia"
    if base.startswith("anapolis"): return "Anápolis"
    if base.startswith("silvania"): return "Silvânia"
    if base.startswith("vianopolis"): return "Vianópolis"
    return "?"

FARM_KEYS = ["farmacia", "drogaria", "drogasil", "droga raia", "pague menos", "drogaria rosario",
             "drogaria pacheco", "farmacia artesanal", "ultrafarma", "drogaria araujo",
             "farmacia popular", "drogaria moderna", "farmacia permanente"]

records = {}   # place_id -> record
sem_id = {}    # chave nome+endereco -> record
stats = collections.Counter()
brutos = 0

for fn in sorted(glob.glob(os.path.join(RAW, "*.json"))):
    cidade_esperada = cidade_do_arquivo(fn)
    try:
        data = json.load(open(fn))
    except Exception:
        continue
    for r in data.get("results", []):
        brutos += 1
        desc = r.get("place_description") or ""
        nome = r.get("name") or ""
        m = re.search(r"Primary Category:\s*(.+)", desc)
        primary = m.group(1).strip().lower() if m else ""
        eh_farmacia = primary == "pharmacy" or any(k in norm(nome) for k in FARM_KEYS)
        if not eh_farmacia:
            continue
        if "permanently closed" in desc.lower() or "permanently_closed" in desc.lower():
            stats["fechada_permanente"] += 1
            continue
        addr = r.get("address") or {}
        cidade = addr.get("locality") or cidade_esperada
        # normaliza cidade (resultados podem vazar de cidades vizinhas)
        cn = norm(cidade)
        if "aparecida" in cn: cidade = "Aparecida de Goiânia"
        elif cn.startswith("goiania"): cidade = "Goiânia"
        elif cn.startswith("anapolis"): cidade = "Anápolis"
        elif cn.startswith("silvania"): cidade = "Silvânia"
        elif cn.startswith("vianopolis"): cidade = "Vianópolis"
        endereco = addr.get("street_address") or ""
        # bairro: tenta extrair do endereço (parte após " - ") ou da descrição
        bairro = ""
        if " - " in endereco:
            partes = [p.strip() for p in endereco.split(" - ")]
            if len(partes) >= 2 and not re.search(r"\d{5}-?\d{3}", partes[-1]):
                bairro = partes[-1]
        rec = {
            "nome": nome,
            "endereco": endereco,
            "bairro": bairro,
            "cidade": cidade,
            "telefone": r.get("phone_number") or "",
            "place_id": r.get("place_id") or "",
            "categoria": primary,
            "fonte": os.path.basename(fn),
        }
        pid = rec["place_id"]
        if pid:
            if pid in records:
                # completa campos vazios
                old = records[pid]
                for k in ("telefone", "endereco", "bairro"):
                    if not old[k] and rec[k]:
                        old[k] = rec[k]
                stats["dup_place_id"] += 1
            else:
                records[pid] = rec
        else:
            chave = norm(nome) + "|" + norm(endereco)
            if chave not in sem_id:
                sem_id[chave] = rec
            else:
                stats["dup_sem_id"] += 1

todos = list(records.values()) + list(sem_id.values())

# ---------- cruzamento com páginas já no ar ----------
# Conferido no repo (app/public/diretorio): nome + endereço batendo com a página ao vivo.
# place_ids confirmados:
COM_PAGINA_IDS = {
    "2138883722957034",  # Farmácia Modelo (Av. República do Líbano, 1620) - Goiânia
    "4458508484375678",  # Drogaria Estar Bem Loja 2 (Av. Eng. Fuad Rassi, 1248) - Goiânia
    "716192220309750",   # Droga Ryos (Prç. Boaventura M. de Andrade, 195) - Goiânia
    "888191734268011",   # Farmácia Artesanal (R. 4, 562) - Goiânia
    "791654143159188",   # Farmácia Drogalana (R. Cel. Aquiles de Pina, 158) - Anápolis
    "668138558029074",   # Farmácia e Drogaria Oeste (Av. Tiradentes, 2) - Anápolis
    "1150482032168616",  # Farmácia Rede União (Av. Dom Bosco, 9) - Silvânia
    "1579470029190358",  # Farmácia Cristo Redentor (R. 24 de Outubro, 113) - Silvânia
    "738898160722082",   # Rede Drogavaz (Av. Mario Ferreira, 85) - Silvânia [9ª página achada no repo, além das 8 da tarefa]
}
def ja_tem_pagina(rec):
    return "sim" if rec["place_id"] in COM_PAGINA_IDS else "nao"

for rec in todos:
    rec["ja_tem_pagina"] = ja_tem_pagina(rec)

todos.sort(key=lambda r: (r["cidade"], norm(r["nome"])))

# CSV
csv_path = os.path.join(BASE, "levantamento-onda1.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["nome", "endereco", "bairro", "cidade", "telefone", "place_id", "ja_tem_pagina", "fonte_busca"])
    for r in todos:
        w.writerow([r["nome"], r["endereco"], r["bairro"] or "não encontrado",
                    r["cidade"], r["telefone"] or "não encontrado", r["place_id"],
                    r["ja_tem_pagina"], r["fonte"]])

# JSON intermediário pro relatório
json.dump(todos, open(os.path.join(BASE, "levantamento-onda1.json"), "w"), ensure_ascii=False, indent=1)

cont = collections.Counter(r["cidade"] for r in todos)
com_pagina = collections.Counter(r["cidade"] for r in todos if r["ja_tem_pagina"] == "sim")
print("resultados brutos:", brutos)
print("descartadas fechadas permanentemente:", stats["fechada_permanente"])
print("duplicados por place_id:", stats["dup_place_id"], "| dup sem id:", stats["dup_sem_id"])
print("TOTAL únicos:", len(todos))
for c in ["Goiânia", "Aparecida de Goiânia", "Anápolis", "Silvânia", "Vianópolis"]:
    print(f"{c}: {cont.get(c,0)} encontradas | {com_pagina.get(c,0)} já com página | {cont.get(c,0)-com_pagina.get(c,0)} faltantes")
outras = {c: n for c, n in cont.items() if c not in ["Goiânia", "Aparecida de Goiânia", "Anápolis", "Silvânia", "Vianópolis"]}
if outras:
    print("vazaram de outras cidades:", outras)
sem_tel = sum(1 for r in todos if not r["telefone"])
sem_bairro = sum(1 for r in todos if not r["bairro"])
print("sem telefone na fonte:", sem_tel, "| sem bairro identificado:", sem_bairro)
