#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ONDA 1 da expansão da seção Tempo da Vitrine City (02/01/2027).

Publica (nesta ordem): hubs dos 27 estados+DF, as 27 capitais e todos os
municípios de Goiás (246). Regiões administrativas do DF são geradas e ficam
em ESTOQUE (teto de 300 páginas novas compartilhado com as outras frentes).

Coordenadas: base pública de localidades do IBGE (municípios.csv/estados.csv
derivados do IBGE, em ~/workspace/vitrinecity-publish-work/tempo-onda1/dados/).
Cidade sem coordenada conferida fica fora e é registrada no manifesto.
RAs do DF: coordenadas via Open-Meteo Geocoding, aceitas só dentro da caixa
do DF e longe de qualquer município de GO (evita confundir Planaltina RA com
Planaltina-GO etc.); as não resolvidas ficam registradas pra onda 2.

Uso: python3 gerar_onda1.py [--repo <raiz do repo>]
Saídas no repo: app/public/tempo/**, automacao/tempo/cobertura.json
Saídas no workspace: tempo-onda1/{manifest-onda1.csv, urls-novas.txt, estoque/}
"""
import argparse
import csv
import json
import os
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atualizar_tempo as molde

WS = os.path.expanduser("~/workspace/vitrinecity-publish-work/tempo-onda1")
DADOS = os.path.join(WS, "dados")
CACHE = os.path.join(DADOS, "cache")
ESTOQUE = os.path.join(WS, "estoque")
HDR = {"User-Agent": "VitrineCityTempo/1.0 (vitrinecity.com)"}

# Regiões administrativas do DF (33) — nome de exibição e termo de busca.
# A busca usa o nome puro e o filtro admin1 == "Distrito Federal" (a busca com
# ", Brasília" retorna vazio na Open-Meteo Geocoding — verificado em 02/01).
RAS_DF = [
    ("Plano Piloto", "Plano Piloto"),
    ("Gama", "Gama"),
    ("Taguatinga", "Taguatinga"),
    ("Brazlândia", "Brazlândia"),
    ("Sobradinho", "Sobradinho"),
    ("Planaltina", "Planaltina"),
    ("Paranoá", "Paranoá"),
    ("Núcleo Bandeirante", "Núcleo Bandeirante"),
    ("Ceilândia", "Ceilândia"),
    ("Guará", "Guará"),
    ("Cruzeiro", "Cruzeiro"),
    ("Samambaia", "Samambaia"),
    ("Santa Maria", "Santa Maria"),
    ("São Sebastião", "São Sebastião"),
    ("Recanto das Emas", "Recanto das Emas"),
    ("Lago Sul", "Lago Sul"),
    ("Riacho Fundo", "Riacho Fundo"),
    ("Lago Norte", "Lago Norte"),
    ("Candangolândia", "Candangolândia"),
    ("Águas Claras", "Águas Claras"),
    ("Riacho Fundo II", "Riacho Fundo II"),
    ("Sudoeste e Octogonal", "Sudoeste"),
    ("Sobradinho II", "Sobradinho II"),
    ("Vicente Pires", "Vicente Pires"),
    ("Itapoã", "Itapoã"),
    ("Estrutural", "Cidade Estrutural"),
    ("Jardim Botânico", "Jardim Botânico"),
    ("SIA", "Setor de Indústria e Abastecimento"),
    ("Park Way", "Park Way"),
    ("Varjão", "Varjão"),
    ("Fercal", "Fercal"),
    ("Sol Nascente e Pôr do Sol", "Sol Nascente"),
    ("Arniqueira", "Arniqueira"),
]
DF_BBOX = (-16.05, -15.40, -48.35, -47.25)  # lat_min, lat_max, lon_min, lon_max


def slugify(nome):
    s = unicodedata.normalize("NFD", nome.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = "".join(ch if ch.isalnum() else "-" for ch in s)
    return "-".join(p for p in s.split("-") if p)


def ler_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def geocodificar(termo):
    url = ("https://geocoding-api.open-meteo.com/v1/search?"
           + urllib.parse.urlencode({"name": termo, "count": 10,
                                     "language": "pt", "format": "json"}))
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8")).get("results") or []


def buscar_cache(c):
    path = os.path.join(CACHE, c["slug"] + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    ultimo = None
    for _ in range(2):
        try:
            d = molde.buscar(c)
            os.makedirs(CACHE, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(d, f)
            return d
        except Exception as e:  # noqa: BLE001
            ultimo = e
            time.sleep(2)
    raise ultimo


def vizinhos(lista, cidade, n=11):
    """Irmãos da mesma UF: capital primeiro + vizinhas no alfabeto (rotação)."""
    outras = [o for o in lista if o["slug"] != cidade["slug"]]
    outras.sort(key=lambda o: (not o.get("capital"), o["nome"]))
    if not outras:
        return []
    idx = sum(1 for o in lista if o["nome"] < cidade["nome"]) % len(outras)
    rot = outras[idx:] + outras[:idx]
    cap = [o for o in outras if o.get("capital")]
    saida = cap + [o for o in rot if not o.get("capital")]
    vistos, final = set(), []
    for o in saida:
        if o["slug"] not in vistos:
            vistos.add(o["slug"])
            final.append(o)
    return final[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
    args = ap.parse_args()
    repo = args.repo
    public = os.path.join(repo, "app", "public")
    dest = os.path.join(public, "tempo")
    os.makedirs(dest, exist_ok=True)
    os.makedirs(ESTOQUE, exist_ok=True)

    municipios = ler_csv(os.path.join(DADOS, "municipios.csv"))
    estados_csv = {r["uf"]: r for r in ler_csv(os.path.join(DADOS, "estados.csv"))}
    uf_por_codigo = {r["codigo_uf"]: r["uf"] for r in estados_csv.values()}

    manifesto = []   # dicts pro CSV final
    urls_novas = []

    # ---------------- monta as listas de cidades ----------------
    capitais, goias = [], []
    for r in municipios:
        uf = uf_por_codigo[r["codigo_uf"]]
        c = {"slug": slugify(r["nome"]), "nome": r["nome"], "uf": uf,
             "lat": float(r["latitude"]), "lon": float(r["longitude"]),
             "tz": r["fuso_horario"] or "America/Sao_Paulo",
             "capital": r["capital"] == "1", "tipo": "municipio",
             "fonte": "IBGE localidades (base pública de municípios)"}
        if c["capital"]:
            c["tipo"] = "capital"
            capitais.append(c)
        if uf == "GO":
            goias.append(c)
    assert len(goias) == 246, f"GO deveria ter 246 municípios, tem {len(goias)}"
    assert len(capitais) == 27, f"capitais deveriam ser 27, são {len(capitais)}"
    por_slug_ibge = {}
    for c in capitais + goias:
        por_slug_ibge.setdefault(c["slug"], c)  # Goiânia entra 1x (capital+GO)
    publicadas = list(por_slug_ibge.values())
    # ordem de publicação: capitais primeiro, depois GO alfabético
    publicadas.sort(key=lambda c: (not c["capital"], c["uf"] != "GO", c["nome"]))

    # confere as 5 cidades originais contra a base do IBGE
    for orig in molde.CIDADES:
        ibge = por_slug_ibge[orig["slug"]]
        dlat = abs(ibge["lat"] - orig["lat"])
        dlon = abs(ibge["lon"] - orig["lon"])
        status = "OK" if dlat < 0.1 and dlon < 0.1 else "DIVERGE"
        print(f"[confere] {orig['slug']}: IBGE ({ibge['lat']},{ibge['lon']}) x "
              f"molde ({orig['lat']},{orig['lon']}) -> {status}")
        assert status == "OK", f"coordenada divergente em {orig['slug']}"

    # slugs já existentes no site (as 5 originais) — regenerar não conta como nova
    slugs_existentes = {f[:-5] for f in os.listdir(dest) if f.endswith(".html")} - {"index"}

    # ---------------- RAs do DF (estoque) ----------------
    geo_cache_path = os.path.join(DADOS, "cache-geo-df.json")
    geo_cache = {}
    if os.path.exists(geo_cache_path):
        with open(geo_cache_path, encoding="utf-8") as f:
            geo_cache = json.load(f)
    pontos_go = [(c["lat"], c["lon"]) for c in goias]
    ras = []
    for nome, termo in RAS_DF:
        if nome == "Planaltina":
            manifesto.append({"slug": "", "nome": nome, "uf": "DF", "tipo": "regiao-df",
                              "status": "excluida", "lat": "", "lon": "",
                              "fonte": "Open-Meteo Geocoding",
                              "url": "",
                              "obs": "Geocodificação ambígua: o ponto retornado é o de "
                                     "Planaltina (GO). Aguarda fonte oficial do GDF — onda 2."})
            continue
        if termo not in geo_cache:
            try:
                geo_cache[termo] = geocodificar(termo)
            except Exception as e:  # noqa: BLE001
                geo_cache[termo] = []
                print(f"[geo] {nome}: erro {e}")
            time.sleep(0.2)
        achou = None
        for r in geo_cache[termo]:
            lat, lon = r.get("latitude"), r.get("longitude")
            if lat is None:
                continue
            if r.get("admin1") != "Distrito Federal":
                continue
            if not (DF_BBOX[0] <= lat <= DF_BBOX[1] and DF_BBOX[2] <= lon <= DF_BBOX[3]):
                continue
            if any(abs(lat - la) < 0.02 and abs(lon - lo) < 0.02 for la, lo in pontos_go):
                continue
            achou = r
            break
        if achou is None:
            manifesto.append({"slug": "", "nome": nome, "uf": "DF", "tipo": "regiao-df",
                              "status": "excluida", "lat": "", "lon": "",
                              "fonte": "Open-Meteo Geocoding", "url": "",
                              "obs": "Sem resultado confirmado dentro do DF — onda 2."})
            continue
        slug = slugify(nome)
        if slug in por_slug_ibge:
            slug = slug + "-df"
        ras.append({"slug": slug, "nome": nome, "uf": "DF",
                    "lat": achou["latitude"], "lon": achou["longitude"],
                    "tz": "America/Sao_Paulo", "capital": False, "tipo": "regiao-df",
                    "fonte": "Open-Meteo Geocoding (ponto confirmado dentro do DF)"})
    with open(geo_cache_path, "w", encoding="utf-8") as f:
        json.dump(geo_cache, f, ensure_ascii=False)

    # ---------------- busca previsões e gera ----------------
    por_uf = {}
    for c in publicadas:
        por_uf.setdefault(c["uf"], []).append(c)
    dados = {}
    falhas = []
    for c in publicadas:
        try:
            dados[c["slug"]] = buscar_cache(c)
        except Exception as e:  # noqa: BLE001
            falhas.append((c, str(e)))
            print(f"[falha] {c['slug']}: {e}")
    for c, motivo in falhas:
        manifesto.append({"slug": c["slug"], "nome": c["nome"], "uf": c["uf"],
                          "tipo": c["tipo"], "status": "excluida",
                          "lat": c["lat"], "lon": c["lon"], "fonte": c["fonte"],
                          "url": "", "obs": f"Open-Meteo não respondeu: {motivo}"})
    ok = [c for c in publicadas if c["slug"] in dados]

    for c in ok:
        ctx = {"estado": molde.ESTADO_NOME.get(c["uf"], c["uf"]),
               "irmaos": vizinhos(por_uf.get(c["uf"], []), c),
               "farmacia_url": molde.farmacia_url(public, c)}
        with open(os.path.join(dest, c["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(molde.pagina_cidade(c, dados[c["slug"]], ctx))
        nova = c["slug"] not in slugs_existentes
        if nova:
            urls_novas.append(f"https://vitrinecity.com/tempo/{c['slug']}.html")
        manifesto.append({"slug": c["slug"], "nome": c["nome"], "uf": c["uf"],
                          "tipo": c["tipo"],
                          "status": "publicada" if nova else "publicada (regenerada)",
                          "lat": c["lat"], "lon": c["lon"], "fonte": c["fonte"],
                          "url": f"https://vitrinecity.com/tempo/{c['slug']}.html",
                          "obs": ""})

    # hubs por estado
    for e in molde.ESTADOS:
        lista = sorted(por_uf.get(e["uf"], []),
                       key=lambda c: (not c["capital"], c["nome"]))
        lista = [c for c in lista if c["slug"] in dados]
        if not lista:
            continue
        d_hub = os.path.join(dest, e["uf"].lower())
        os.makedirs(d_hub, exist_ok=True)
        with open(os.path.join(d_hub, "index.html"), "w", encoding="utf-8") as f:
            f.write(molde.pagina_hub_estado(e, lista, dados))
        urls_novas.append(f"https://vitrinecity.com/tempo/{e['uf'].lower()}/")
        manifesto.append({"slug": e["uf"].lower(), "nome": e["nome"], "uf": e["uf"],
                          "tipo": "hub-estado", "status": "publicada",
                          "lat": "", "lon": "", "fonte": "IBGE localidades",
                          "url": f"https://vitrinecity.com/tempo/{e['uf'].lower()}/",
                          "obs": f"{len(lista)} cidade(s) coberta(s)"})

    # hub principal
    caps = [c for c in ok if c["capital"]]
    caps.sort(key=lambda c: c["nome"])
    estados_cob = [{"uf": e["uf"], "nome": e["nome"],
                    "qtd": len([c for c in por_uf.get(e["uf"], []) if c["slug"] in dados])}
                   for e in molde.ESTADOS if por_uf.get(e["uf"])]
    busca = [{"nome": c["nome"], "uf": c["uf"], "slug": c["slug"]} for c in ok]
    with open(os.path.join(dest, "index.html"), "w", encoding="utf-8") as f:
        f.write(molde.pagina_hub([(c, dados[c["slug"]]) for c in caps],
                                 estados_cob, busca))

    # cobertura.json (pro atualizador legado não regredir o hub)
    cob = {"cidades": [{"slug": c["slug"], "nome": c["nome"], "uf": c["uf"],
                        "lat": c["lat"], "lon": c["lon"], "tz": c["tz"],
                        "capital": bool(c["capital"])} for c in ok]}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "cobertura.json"), "w", encoding="utf-8") as f:
        json.dump(cob, f, ensure_ascii=False, indent=1)

    # ---------------- DF em estoque ----------------
    brasilia = por_slug_ibge.get("brasilia")
    irmaos_df = ([brasilia] if brasilia else []) + ras
    geradas_df = 0
    for c in ras:
        try:
            d = buscar_cache(c)
        except Exception as e:  # noqa: BLE001
            manifesto.append({"slug": c["slug"], "nome": c["nome"], "uf": "DF",
                              "tipo": "regiao-df", "status": "excluida",
                              "lat": c["lat"], "lon": c["lon"], "fonte": c["fonte"],
                              "url": "", "obs": f"Open-Meteo não respondeu: {e}"})
            continue
        ctx = {"estado": "Distrito Federal",
               "irmaos": [o for o in irmaos_df if o["slug"] != c["slug"]][:11],
               "farmacia_url": None}
        est_dest = os.path.join(ESTOQUE, "tempo")
        os.makedirs(est_dest, exist_ok=True)
        with open(os.path.join(est_dest, c["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(molde.pagina_cidade(c, d, ctx))
        geradas_df += 1
        manifesto.append({"slug": c["slug"], "nome": c["nome"], "uf": "DF",
                          "tipo": "regiao-df", "status": "estoque",
                          "lat": c["lat"], "lon": c["lon"], "fonte": c["fonte"],
                          "url": f"https://vitrinecity.com/tempo/{c['slug']}.html",
                          "obs": "Pronta; entra na onda 2 (teto de 300 novas desta onda)."})

    # ---------------- saídas ----------------
    with open(os.path.join(WS, "manifest-onda1.csv"), "w", encoding="utf-8",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=["slug", "nome", "uf", "tipo", "status",
                                          "lat", "lon", "fonte", "url", "obs"])
        w.writeheader()
        w.writerows(manifesto)
    with open(os.path.join(WS, "urls-novas.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(urls_novas) + "\n")
    print(f"OK onda 1: {len(ok)} cidades publicadas ({len(urls_novas)} URLs novas "
          f"incl. hubs), {geradas_df} RAs do DF em estoque, "
          f"{len([m for m in manifesto if m['status'] == 'excluida'])} excluídas.")


if __name__ == "__main__":
    main()
