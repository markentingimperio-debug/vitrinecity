#!/usr/bin/env python3
"""Bateria de buscas local-search para farmácias - Onda 1 Vitrine City.
Salva JSON bruto por chamada em raw/. Não interpreta nada aqui."""
import subprocess, json, os, sys, time, hashlib

BASE = os.path.expanduser("~/workspace/vitrinecity-publish-work/levantamento-farmacias")
RAW = os.path.join(BASE, "raw")
os.makedirs(RAW, exist_ok=True)
BIN = "/opt/hatch/bin/local-search"

def run(tag, queries, location, radius=None, limit=40):
    fname = os.path.join(RAW, tag + ".json")
    if os.path.exists(fname) and os.path.getsize(fname) > 10:
        print(f"skip {tag}")
        return
    cmd = [BIN]
    for q in queries:
        cmd += ["--query", q]
    cmd += ["--location", location, "--limit", str(limit)]
    if radius:
        cmd += ["--radius", radius]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        data = out.stdout.strip()
        # valida JSON
        json.loads(data)
        with open(fname, "w") as f:
            f.write(data)
        n = len(json.loads(data).get("results", []))
        print(f"ok {tag}: {n} results")
    except Exception as e:
        print(f"FAIL {tag}: {e} :: {out.stderr[:200] if 'out' in dir() else ''}")
    time.sleep(1)

QBASE = ["farmácias", "drogarias", "farmácia 24 horas"]
QCHAINS = ["Drogasil", "Droga Raia", "Pague Menos", "Drogaria Rosário", "Drogaria Pacheco", "Farmácia Artesanal"]

jobs = []

# ---------- cidades pequenas: busca base + redes ----------
for cidade, loc in [("silvania", "Silvânia, GO"), ("vianopolis", "Vianópolis, GO")]:
    jobs.append((f"{cidade}-base", QBASE + [f"farmácias em {loc}"], loc, "8 km"))
    jobs.append((f"{cidade}-redes", QCHAINS[:3] + ["farmácia popular", "drogaria"], loc, "8 km"))

# ---------- Aparecida de Goiânia ----------
ap = "Aparecida de Goiânia, GO"
jobs.append(("aparecida-base", QBASE + [f"farmácias em {ap}"], ap, "10 km"))
jobs.append(("aparecida-redes", QCHAINS, ap, "10 km"))
for b in ["Garavelo", "Cidade Livre", "Buriti Sereno", "Vila Brasília", "Centro",
          "Parque Trindade", "Jardim Bela Morada", "Cruzeiro do Sul", "Jardim Tiradentes",
          "Parque Flamboyant", "Independência", "Jardim Helvécia", "Vila São Tomaz",
          "Jardim Olímpico", "Residencial Village Garavelo", "Setor Araguaia"]:
    jobs.append((f"aparecida-{b.lower().replace(' ','-')}", QBASE, f"{b}, {ap}", "4 km"))

# ---------- Anápolis ----------
an = "Anápolis, GO"
jobs.append(("anapolis-base", QBASE + [f"farmácias em {an}"], an, "10 km"))
jobs.append(("anapolis-redes", QCHAINS, an, "10 km"))
for b in ["Centro", "Jundiaí", "Vila Jaiara", "Cidade Jardim", "Bairro de Lourdes",
          "Jardim Europa", "Recanto do Sol", "Parque Iracema", "Anápolis City",
          "Vila Santa Isabel", "Jardim Goiano", "Parque Brasília", "Jardim das Américas",
          "Bairro Boa Vista", "Setor Industrial", "Vivian Parque", "Jardim Alexandrina",
          "Parque Residencial Ander", "São Joaquim", "Filostro Machado"]:
    jobs.append((f"anapolis-{b.lower().replace(' ','-')}", QBASE, f"{b}, {an}", "4 km"))

# ---------- Goiânia ----------
gy = "Goiânia, GO"
jobs.append(("goiania-base", QBASE + [f"farmácias em {gy}"], gy, "12 km"))
jobs.append(("goiania-redes1", QCHAINS[:3], gy, "12 km"))
jobs.append(("goiania-redes2", QCHAINS[3:] + ["Drogaria Araújo", "Ultrafarma", "Farmácia Permanente"], gy, "12 km"))
for b in ["Centro", "Campinas", "Jardim Goiás", "Setor Bueno", "Setor Oeste", "Setor Marista",
          "Setor Sul", "Setor Universitário", "Jardim América", "Parque Amazônia", "Vila União",
          "Setor Pedro Ludovico", "Negrão de Lima", "Jardim Novo Mundo", "Conjunto Vera Cruz",
          "Parque Atheneu", "Jardim Atlântico", "Jardim Europa", "Finsocial", "Jardim São José",
          "Setor Aeroporto", "Setor Coimbra", "Vila Nova", "Jardim Bela Vista", "Setor Jaó",
          "Alto da Glória", "Setor Santa Genoveva", "Jardim Balneário Meia Ponte", "Cidade Jardim",
          "Parque Industrial João Braz", "Jardim Presidente", "Residencial Eldorado", "Vila Rosa",
          "Jardim Planalto", "Jardim das Esmeraldas", "Parque das Laranjeiras", "Moinho dos Ventos",
          "Urias Magalhães", "Jardim Curitiba", "Parque Tremendão", "Vila Finsocial",
          "Setor Cândida de Morais", "Jardim Guanabara", "Vila João Vaz", "Setor Progresso",
          "Parque Oeste Industrial", "Jardim Itaipu", "Residencial Alphaville Flamboyant",
          "Jardim Mariliza", "Setor Sudoeste", "Vila Canaã", "Jardim Petrópolis"]:
    jobs.append((f"goiania-{b.lower().replace(' ','-')}", QBASE, f"{b}, {gy}", "4 km"))

only = sys.argv[1] if len(sys.argv) > 1 else None
for tag, qs, loc, rad in jobs:
    if only and not tag.startswith(only):
        continue
    run(tag, qs, loc, rad)
print("DONE", len(jobs))
