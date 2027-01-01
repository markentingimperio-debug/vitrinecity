#!/usr/bin/env python3
"""Gera levantamento-onda1.md e filtra o CSV só pras 5 cidades da onda 1."""
import json, os, csv, collections

BASE = os.path.expanduser("~/workspace/vitrinecity-publish-work/levantamento-farmacias")
d = json.load(open(os.path.join(BASE, "levantamento-onda1.json")))
CIDADES = ["Goiânia", "Aparecida de Goiânia", "Anápolis", "Silvânia", "Vianópolis"]
dentro = [r for r in d if r["cidade"] in CIDADES]
fora = [r for r in d if r["cidade"] not in CIDADES]

# CSV só onda 1
with open(os.path.join(BASE, "levantamento-onda1.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["nome", "endereco", "bairro", "cidade", "telefone", "place_id", "ja_tem_pagina", "fonte_busca"])
    for r in dentro:
        w.writerow([r["nome"], r["endereco"], r["bairro"] or "não encontrado", r["cidade"],
                    r["telefone"] or "não encontrado", r["place_id"], r["ja_tem_pagina"], r["fonte"]])

cont = collections.Counter(r["cidade"] for r in dentro)
comp = collections.Counter(r["cidade"] for r in dentro if r["ja_tem_pagina"] == "sim")
sem_tel = sum(1 for r in dentro if not r["telefone"])
sem_end = sum(1 for r in dentro if not r["endereco"])
sem_bairro = sum(1 for r in dentro if not r["bairro"])

L = []
L.append("# Levantamento de farmácias — Onda 1 (Vitrine City)")
L.append("")
L.append("Data: 2027-01-01 · Pedido: contagem por cidade das farmácias reais da onda 1, pra integração no diretório vitrinecity.com.")
L.append("")
L.append("## Contagem por cidade")
L.append("")
L.append("| Cidade | Encontradas | Já com página | Faltantes |")
L.append("|---|---|---|---|")
for c in CIDADES:
    L.append(f"| {c} | {cont[c]} | {comp[c]} | {cont[c]-comp[c]} |")
tot = len(dentro); totp = sum(comp.values())
L.append(f"| **TOTAL onda 1** | **{tot}** | **{totp}** | **{tot-totp}** |")
L.append("")
L.append("## Metodologia")
L.append("")
L.append("- Ferramenta: `local-search` (base de lugares), 99 chamadas de busca salvas em `raw/`.")
L.append("- Por cidade: buscas por categoria (\"farmácias\", \"drogarias\", \"farmácia 24 horas\"), por redes "
         "(Drogasil, Droga Raia, Pague Menos, Drogaria Rosário, Pacheco, Farmácia Artesanal, Ultrafarma etc.) "
         "e, em Goiânia/Anápolis/Aparecida, buscas divididas por bairros/setores (54 recortes em Goiânia, 20 em Anápolis, 16 em Aparecida) com raio de 4 km, porque a busca pela cidade inteira retorna lista parcial.")
L.append("- Filtro: só entrou quem a fonte classifica como farmácia/drogaria (categoria primária `pharmacy`) ou cujo nome é inequivocamente de farmácia/drogaria/rede conhecida.")
L.append("- Deduplicação por `place_id` (1.281 retornos duplicados removidos de 2.946 resultados brutos); sem `place_id`, por nome+endereço normalizados.")
L.append("- Fechadas permanentemente: a fonte não marcou nenhuma das encontradas como fechada permanentemente (0 descartes por esse motivo).")
L.append("- Cruzamento com o site: conferido direto no repo publicado (`app/public/diretorio/.../lojas/`), casando nome + endereço da página ao vivo.")
L.append("")
L.append("## Limites honestos da cobertura")
L.append("")
L.append("- A contagem **não é o universo absoluto**: cada chamada da busca tem teto de retorno e a divisão por bairros reduz, mas não elimina, perdas. Farmácias muito novas, sem ficha na base de lugares ou em bairros não recortados podem ter ficado de fora.")
L.append("- Cobertura estimada (estimativa do Ludo pelo método, não medição oficial): Silvânia e Vianópolis **quase completas** (cidades pequenas, busca pela cidade inteira cobre bem; 12 e 6 lojas são plausíveis pro porte). Anápolis **~60–75%**. Aparecida de Goiânia **~55–70%**. Goiânia **~50–65%** (maior cidade, mais bairros e mais lojas por recorte).")
L.append(f"- Campos vazios na fonte ficam como \"não encontrado\", nunca inventados: {sem_tel} sem telefone, {sem_end} sem endereço, {sem_bairro} sem bairro identificado no endereço da fonte.")
L.append("- Ruídos conhecidos da fonte: endereços às vezes truncados/malformados; em Silvânia, a Drogaria Visão da Av. Dom Bosco, 1436 aparece com o mesmo telefone da Farmácia Rede União (+556233323226) — conferir antes de publicar essa ficha. Duas unidades da Drogaria Visão em Silvânia (nº 819 e nº 1436) podem ser mudança de endereço da mesma loja.")
L.append("- Inclui 1 farmácia pública municipal (Farmácia Básica Municipal de Silvânia) — é farmácia real na base, mas não é comércio; decidir se entra no diretório comercial.")
L.append("")
L.append("## Observação sobre o estado atual do site")
L.append("")
L.append("A tarefa partia de 8 páginas de farmácia no ar. Conferindo o repo, há **9**: além das 8 listadas, existe a página da **Rede Drogavaz (Av. Mario Ferreira, 85, Silvânia)**. Páginas de setor de farmácias existem só em Goiânia e Anápolis (conferido no repo); Aparecida, Silvânia e Vianópolis ainda não têm página de setor.")
L.append("")
L.append(f"## Fora do escopo (apareceram nas buscas da região metropolitana, fora das 5 cidades)")
L.append("")
for r in fora:
    L.append(f"- {r['nome']} — {r['cidade']} (place_id {r['place_id']})")
L.append("")
for c in CIDADES:
    itens = [r for r in dentro if r["cidade"] == c]
    L.append(f"## {c} — {len(itens)} farmácias ({comp[c]} já com página, {len(itens)-comp[c]} faltantes)")
    L.append("")
    L.append("| Nome | Endereço | Bairro | Telefone | Página no ar? | place_id |")
    L.append("|---|---|---|---|---|---|")
    for r in itens:
        L.append(f"| {r['nome']} | {r['endereco'] or 'não encontrado'} | {r['bairro'] or 'não encontrado'} | {r['telefone'] or 'não encontrado'} | {r['ja_tem_pagina']} | {r['place_id']} |")
    L.append("")

open(os.path.join(BASE, "levantamento-onda1.md"), "w", encoding="utf-8").write("\n".join(L))
print("MD ok:", len(dentro), "dentro,", len(fora), "fora")
