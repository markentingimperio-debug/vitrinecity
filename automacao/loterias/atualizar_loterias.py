#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Atualizador das páginas de Loterias da Vitrine City (páginas vivas).

Fonte oficial: API pública das Loterias Caixa
  https://servicebus2.caixa.gov.br/portaldeloterias/api/<modalidade>
A Caixa bloqueia (HTTP 403, WAF Azion) acessos vindos de IPs de datacenter
fora do Brasil — caso desta VM. Por isso o script tenta, nesta ordem:
  1. a API da Caixa direto;
  2. a PONTE no Render (app/loterias-api.js: GET /api/loterias/<modalidade>,
     protegida pelo mesmo token interno da ponte da Meta — arquivo local
     fora do git, nunca impresso), que busca a mesma API oficial;
  3. a última base verificada em dados-loterias.json (mesma pasta), que o
     próprio script atualiza a cada execução bem-sucedida.
Idempotente: rodar de novo com os mesmos dados gera os mesmos arquivos
(o git não mostra diferença).

Uso:
  python3 atualizar_loterias.py [--sem-api] [--saida <dir app/public>]

Saída: <saida>/loterias/index.html + <saida>/loterias/<slug>.html (10 modalidades)
Página de SERVIÇO: resultado, datas e como conferir. Nenhum link de aposta.
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import date

BASE = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(BASE, "dados-loterias.json")
API = "https://servicebus2.caixa.gov.br/portaldeloterias/api/{mod}"
# Ponte no Render (fallback quando a Caixa bloqueia a saída desta VM).
# URL sobrescrevível por LOTERIAS_PONTE_URL; token no arquivo local fora
# do git (caminho sobrescrevível por LOTERIAS_PONTE_TOKEN; valor nunca
# é impresso) — mesmo arquivo/token da ponte da Meta.
PONTE = os.environ.get(
    "LOTERIAS_PONTE_URL", "https://vitrinecity.onrender.com/api/loterias/{mod}")
TOKEN_PONTE_PATH = os.path.expanduser(os.environ.get(
    "LOTERIAS_PONTE_TOKEN",
    "~/workspace/vitrinecity-publish-work/meta-proxy-token.txt"))
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://loterias.caixa.gov.br/",
}
HOJE = date.today().isoformat()

CSS = """*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:linear-gradient(180deg,#fbfdff,#e8f3ff);color:#12263f;font-size:19px;line-height:1.7}
a{color:#1768e6}header{background:#0b2860;color:#fff}header .inner{max-width:1060px;margin:auto;padding:16px 20px;display:flex;align-items:center;gap:22px;flex-wrap:wrap}
.brand{color:#fff;text-decoration:none;font-size:1.45rem;font-weight:800}.brand span{color:#ffc628}
header nav a{color:#dbeafe;text-decoration:none;font-weight:700;margin-right:18px}header nav a:hover{color:#ffc628}
main{max-width:1060px;margin:0 auto;padding:26px 20px 60px}
.crumbs{font-size:.95rem;color:#47617e;margin-bottom:14px}.crumbs a{color:#1768e6;text-decoration:none}
h1{font-size:clamp(1.7rem,4.5vw,2.6rem);line-height:1.2;color:#0b2860;margin:.2em 0 .5em}
.card{background:#fff;border:1px solid #e0ebf7;border-radius:18px;padding:28px;box-shadow:0 2px 10px rgba(11,40,96,.05);margin-bottom:22px}
h2{color:#0b2860;font-size:1.45rem;line-height:1.3;margin:1.1em 0 .5em}h3{color:#0b2860;font-size:1.2rem;margin:1em 0 .4em}
p{margin:0 0 1em}ul,ol{margin:0 0 1em;padding-left:1.4em}li{margin:.35em 0}
.kicker{display:inline-block;background:#ffc628;color:#0b2860;font-weight:800;border-radius:999px;padding:4px 14px;font-size:.9rem;margin-bottom:10px}
.lead{font-size:1.12rem;color:#1d3a5f}
.bolas{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 6px}
.bola{width:54px;height:54px;border-radius:50%;background:#0b2860;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:1.2rem;box-shadow:0 2px 6px rgba(11,40,96,.25)}
.bola.trevo{background:#1d7a3a;border-radius:16px}
.bola.coluna{background:#ffc628;color:#0b2860;width:46px;height:46px;font-size:1.05rem}
table{width:100%;border-collapse:collapse;margin:10px 0 18px;font-size:1rem}
th,td{border:1px solid #d5e4f5;padding:10px 12px;text-align:left}th{background:#eef4fc;color:#0b2860}
.notice{background:#fff8e1;border-left:6px solid #ffc628;border-radius:12px;padding:18px 20px;margin:22px 0}
.prox{background:#e9f7ee;border:1px solid #bfe6cc;border-left:6px solid #1d7a3a;border-radius:12px;padding:18px 20px;margin:22px 0}
.prox h2{margin-top:0}
.acumulou{display:inline-block;background:#b91c1c;color:#fff;font-weight:800;border-radius:999px;padding:4px 14px;font-size:.95rem}
.saiu{display:inline-block;background:#1d7a3a;color:#fff;font-weight:800;border-radius:999px;padding:4px 14px;font-size:.95rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px}
.rel-card{background:#fff;border:1px solid #e0ebf7;border-radius:18px;overflow:hidden;text-decoration:none;color:#12263f;display:block;padding:16px}
.rel-card b{display:block;font-size:1.05rem;line-height:1.35;color:#0b2860}
.rel-card small{color:#47617e}
.sources{margin:22px 0 6px;padding:14px 18px;background:#f8fafc;border:1px solid #d5e4f5;border-radius:12px;font-size:.92rem;color:#334e6f;line-height:1.55}
footer{background:#0b2860;color:#dbeafe;margin-top:10px}footer .inner{max-width:1060px;margin:auto;padding:26px 20px;text-align:center}
footer a{color:#ffc628;text-decoration:none;font-weight:700;margin:0 10px}
.editorial-meta{font-size:.92rem;color:#47617e;margin:0 0 18px}
@media(max-width:560px){body{font-size:18px}.card{padding:20px}.bola{width:48px;height:48px;font-size:1.05rem}}"""


def brl(v):
    if v is None:
        return "—"
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + s


def buscar_api(mod_api):
    req = urllib.request.Request(API.format(mod=mod_api), headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def buscar_ponte(mod_api):
    with open(TOKEN_PONTE_PATH, encoding="utf-8") as f:
        token = f.read().strip()
    req = urllib.request.Request(
        PONTE.format(mod=mod_api), headers={"x-token": token})
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode("utf-8"))
    if not resp.get("ok") or not resp.get("dados"):
        raise RuntimeError(f"ponte recusou: {resp.get('motivo', 'sem motivo')}")
    return resp["dados"]


def buscar(mod_api):
    """Retorna (dados, via): tenta a Caixa direto, depois a ponte."""
    try:
        return buscar_api(mod_api), "direto"
    except Exception:
        return buscar_ponte(mod_api), "ponte Render"


def mapear_api(m, d):
    """Mapeia o JSON oficial da Caixa para o nosso formato (best effort)."""
    novo = dict(m)
    novo["concurso"] = d.get("numero", m["concurso"])
    novo["data"] = d.get("dataApuracao", m["data"])
    dezenas = [str(x) for x in (d.get("listaDezenas") or [])]
    if m["tipo"] == "federal":
        rateio = d.get("listaRateioPremio") or []
        novo["bilhetes"] = [
            {"premio": f"{i+1}º prêmio", "bilhete": dez,
             "valor": (rateio[i].get("valorPremio") if i < len(rateio) else None)}
            for i, dez in enumerate(dezenas[:5])]
    elif m["tipo"] == "loteca":
        jogos = d.get("listaResultadoEquipeEsportiva") or []
        if jogos:
            novo["jogos"] = [
                {"jogo": j.get("numeroJogo"), "casa": j.get("descricaoEquipeUm", ""),
                 "placar": f"{j.get('golsEquipeUm', '')} x {j.get('golsEquipeDois', '')}",
                 "fora": j.get("descricaoEquipeDois", ""),
                 "coluna": j.get("descricaoColuna", "")} for j in jogos]
            novo["colunas"] = [j["coluna"] for j in novo["jogos"]]
    else:
        if dezenas:
            novo["dezenas"] = dezenas
        seg = d.get("listaDezenasSegundoSorteio")
        if seg:
            novo["dezenas2"] = [str(x) for x in seg]
        trevos = d.get("listaTrevos") or d.get("trevosSorteados")
        if trevos:
            novo["trevos"] = [str(x) for x in trevos]
        mes = d.get("nomeMesSorte") or d.get("mesSorte")
        if mes:
            novo["mes_sorte"] = mes
        time_c = d.get("nomeTimeCoracao") or d.get("nomeTimeCoracaoMesSorte")
        if time_c:
            novo["time_coracao"] = str(time_c).strip()
    novo["acumulou"] = bool(d.get("acumulado", m.get("acumulou")))
    rateio = d.get("listaRateioPremio") or []
    if rateio:
        novo["rateio"] = [
            {"faixa": r.get("descricaoFaixa", ""), "ganhadores": r.get("numeroDeGanhadores", 0),
             "valor": r.get("valorPremio")} for r in rateio]
    if d.get("valorArrecadado"):
        novo["arrecadacao"] = d["valorArrecadado"]
    loc = d.get("localSorteio") or ""
    cid = d.get("nomeMunicipioUFSorteio") or ""
    if loc or cid:
        novo["local"] = (loc.title() + (f", {cid.title()}" if cid else "")).strip(", ")
    prox = dict(m.get("proximo") or {})
    if d.get("numeroConcursoProximo"):
        prox["numero"] = d["numeroConcursoProximo"]
    if d.get("dataProximoConcurso"):
        prox["data"] = d["dataProximoConcurso"]
    if d.get("valorEstimadoProximoConcurso"):
        prox["estimativa"] = d["valorEstimadoProximoConcurso"]
    novo["proximo"] = prox
    return novo


def bolas(dezenas, classe=""):
    return '<div class="bolas">' + "".join(
        f'<span class="bola {classe}">{d}</span>' for d in dezenas) + "</div>"


def tabela_rateio(rateio):
    linhas = "".join(
        f"<tr><td>{r['faixa']}</td><td>{r['ganhadores']:,}</td>"
        f"<td>{brl(r['valor']) if r.get('valor') else ('Acumulou' if r['ganhadores'] == 0 else '—')}</td></tr>"
        for r in rateio)
    return ('<table><thead><tr><th>Faixa</th><th>Ganhadores</th>'
            f'<th>Prêmio por aposta</th></tr></thead><tbody>{linhas}</tbody></table>')


def bloco_resultado(m):
    t = m["tipo"]
    if t == "federal":
        linhas = "".join(
            f"<tr><td>{b['premio']}</td><td><strong>{b['bilhete']}</strong></td><td>{brl(b['valor'])}</td></tr>"
            for b in m["bilhetes"])
        return ('<table><thead><tr><th>Prêmio</th><th>Bilhete sorteado</th>'
                f'<th>Valor do bilhete inteiro</th></tr></thead><tbody>{linhas}</tbody></table>')
    if t == "loteca":
        cols = bolas(m["colunas"], "coluna")
        jogos = ""
        if m.get("jogos"):
            linhas = "".join(
                f"<tr><td>{j['jogo']}</td><td>{j['casa']}</td><td>{j['placar']}</td>"
                f"<td>{j['fora']}</td><td><strong>{j['coluna']}</strong></td></tr>"
                for j in m["jogos"])
            jogos = ('<h3>Jogos deste concurso (grade conferida)</h3><table><thead><tr>'
                     '<th>Jogo</th><th>Mandante</th><th>Placar</th><th>Visitante</th><th>Coluna</th>'
                     f'</tr></thead><tbody>{linhas}</tbody></table>')
        return f"<p><strong>Colunas dos 14 jogos (1 = mandante, X = empate, 2 = visitante):</strong></p>{cols}{jogos}"
    html = bolas(m["dezenas"])
    if m.get("dezenas2"):
        html = ("<h3>1º sorteio</h3>" + html + "<h3>2º sorteio</h3>" + bolas(m["dezenas2"]))
    if m.get("trevos"):
        html += "<h3>Trevos sorteados</h3>" + bolas(m["trevos"], "trevo")
    if m.get("mes_sorte"):
        html += f'<p><strong>Mês da Sorte:</strong> {m["mes_sorte"]}</p>'
    if m.get("time_coracao"):
        html += f'<p><strong>Time do Coração:</strong> {m["time_coracao"]}</p>'
    return html


def dezenas_texto(m):
    if m["tipo"] == "federal":
        return ", ".join(b["bilhete"] for b in m["bilhetes"])
    if m["tipo"] == "loteca":
        return " – ".join(m["colunas"])
    txt = ", ".join(m.get("dezenas", []))
    if m.get("dezenas2"):
        txt += " (1º sorteio) e " + ", ".join(m["dezenas2"]) + " (2º sorteio)"
    if m.get("trevos"):
        txt += "; trevos " + " e ".join(m["trevos"])
    if m.get("mes_sorte"):
        txt += f"; Mês da Sorte: {m['mes_sorte']}"
    if m.get("time_coracao"):
        txt += f"; Time do Coração: {m['time_coracao']}"
    return txt


def shell(titulo, descricao, canonical, corpo, crumb_secao, jsonld_extra=""):
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title><meta name="description" content="{descricao}"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{titulo}"><meta property="og:description" content="{descricao}"><meta property="og:url" content="{canonical}">
{jsonld_extra}<style>{CSS}</style></head>
<body><header><div class="inner"><a class="brand" href="/">Vitrine <span>City</span></a><nav><a href="/buscar.html">Buscar</a><a href="/loterias/">Loterias</a><a href="/beneficios/">Benefícios e dinheiro</a><a href="/calculadoras/">Calculadoras</a></nav></div></header>
<main><nav class="crumbs"><a href="/">Início</a> › {crumb_secao}</nav>
{corpo}
</main>
<footer><div class="inner"><a href="/">Início</a><a href="/loterias/">Loterias</a><a href="/tempo/">Previsão do tempo</a><a href="/calculadoras/">Calculadoras</a><a href="/beneficios/">Benefícios</a><p>Vitrine City — página de serviço com resultados oficiais das Loterias Caixa. A Vitrine City não vende apostas e não tem vínculo com a Caixa Econômica Federal.</p></div></footer>
</body></html>"""


def pagina_modalidade(m, todas):
    nome, slug = m["nome"], m["slug"]
    esp = f" ({m['especial']})" if m.get("especial") else ""
    titulo = f"Resultado da {nome}: concurso {m['concurso']}{esp} — dezenas e ganhadores | Vitrine City"
    dez = dezenas_texto(m)
    sit = "acumulou" if m["acumulou"] else "saiu"
    descricao = (f"Resultado da {nome}, concurso {m['concurso']} ({m['data']}): {dez}. "
                 f"O prêmio principal {sit}. Veja o rateio completo e a data do próximo sorteio.")
    faq = [
        (f"Qual foi o resultado da {nome} no concurso {m['concurso']}?",
         f"No concurso {m['concurso']}, de {m['data']}, o resultado foi: {dez}."),
        (f"A {nome} acumulou no concurso {m['concurso']}?",
         ("Sim, o prêmio principal acumulou." if m["acumulou"] else "Não, o prêmio principal saiu.")
         + f" O próximo concurso é o {m['proximo']['numero']}, em {m['proximo']['data']}."),
        (f"Quando é o próximo sorteio da {nome}?",
         f"O concurso {m['proximo']['numero']} está marcado para {m['proximo']['data']}. "
         f"Os sorteios da {nome} acontecem em: {m['dias_sorteio']}."),
    ]
    jsonld = ('<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@graph": [
            {"@type": "Article", "headline": f"Resultado da {nome} — concurso {m['concurso']}",
             "description": descricao, "url": f"https://vitrinecity.com/loterias/{slug}.html",
             "inLanguage": "pt-BR", "dateModified": HOJE,
             "author": {"@type": "Organization", "name": "Equipe Editorial Vitrine City"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Vitrine City", "item": "https://vitrinecity.com/"},
                {"@type": "ListItem", "position": 2, "name": "Loterias", "item": "https://vitrinecity.com/loterias/"},
                {"@type": "ListItem", "position": 3, "name": nome, "item": f"https://vitrinecity.com/loterias/{slug}.html"}]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq]}]}, ensure_ascii=False) + "</script>")
    selo = ('<span class="acumulou">ACUMULOU</span>' if m["acumulou"]
            else '<span class="saiu">PRÊMIO SAIU</span>')
    prox = m["proximo"]
    prox_txt = (f"<p><strong>Concurso {prox['numero']}</strong> — {prox['data']}.</p>"
                + (f"<p>Prêmio estimado: <strong>{brl(prox['estimativa'])}</strong></p>"
                   if prox.get("estimativa") else
                   "<p>Prêmio estimado: a ser divulgado pela Caixa.</p>")
                + f"<p>Os sorteios da {nome} acontecem em: {m['dias_sorteio']}.</p>")
    outras = "".join(
        f'<a class="rel-card" href="/loterias/{o["slug"]}.html"><b>{o["nome"]}</b>'
        f'<small>Concurso {o["concurso"]} · {o["data"]}</small></a>'
        for o in todas if o["slug"] != slug)
    corpo = f"""
<span class="kicker">Loterias — resultado oficial</span>
<h1>Resultado da {nome} — concurso {m['concurso']}{esp}</h1>
<p class="editorial-meta">Sorteio de {m['data_extenso']} · {m['local']} · Fonte: Caixa Econômica Federal</p>
<article class="card">
<p><strong>Resposta direta:</strong> no concurso {m['concurso']} da {nome}, de {m['data']}, o resultado foi <strong>{dez}</strong>. {selo}</p>
{bloco_resultado(m)}
<h2>Premiação do concurso {m['concurso']}</h2>
{tabela_rateio(m['rateio']) if m.get('rateio') else ''}
{f"<p>Arrecadação total do concurso: {brl(m['arrecadacao'])}</p>" if m.get('arrecadacao') else ''}
</article>
<div class="prox"><h2>Próximo sorteio da {nome}</h2>{prox_txt}</div>
<article class="card">
<h2>Como conferir seu jogo da {nome}</h2>
<ol>
<li>Pegue o seu bilhete (ou o comprovante do canal eletrônico) e confira o <strong>número do concurso</strong>: ele precisa ser o {m['concurso']} para valer este resultado.</li>
<li>Compare os números do seu jogo com o resultado acima. <strong>A ordem em que os números foram sorteados não importa.</strong></li>
<li>Confira também as <strong>faixas menores</strong>: muita gente ganha prêmio pequeno e não percebe. A tabela de premiação acima mostra todas as faixas deste concurso.</li>
<li>Ganhou? O prazo para retirar o prêmio é de <strong>90 dias corridos</strong> contados do sorteio. Prêmios menores são pagos nas casas lotéricas; os maiores, nas agências da Caixa — leve documento oficial com foto e o bilhete.</li>
<li>Guarde o bilhete em local seguro: ele é o único comprovante do jogo.</li>
</ol>
<h2>Sobre a {nome}</h2>
<p>{m['sobre']}</p>
<p>Esta é uma página de serviço da Vitrine City: reunimos o resultado oficial, o rateio e a data do próximo sorteio no mesmo lugar. A Vitrine City <strong>não vende apostas</strong> e não tem vínculo com a Caixa Econômica Federal. Em caso de dúvida ou de prêmio, confirme sempre no canal oficial da Caixa ou numa casa lotérica.</p>
<div class="sources"><strong>Fonte:</strong> Caixa Econômica Federal (Loterias Caixa), resultado do concurso {m['concurso']} de {m['data']}. Página atualizada em {HOJE} pelo atualizador automático da Vitrine City.</div>
</article>
<section><h2>Outros resultados de loteria</h2><div class="grid">{outras}</div>
<p style="margin-top:18px">Veja também: <a href="/loterias/">todos os resultados de loteria</a> · <a href="/beneficios/calendario-do-inss-2027.html">calendário de pagamentos do INSS 2027</a> · <a href="/calculadoras/">calculadoras de salário, 13º e férias</a></p></section>"""
    return shell(titulo, descricao, f"https://vitrinecity.com/loterias/{slug}.html",
                 corpo, f'<a href="/loterias/">Loterias</a> › {nome}', jsonld)


def pagina_hub(mods):
    cards = ""
    for m in mods:
        esp = f" · {m['especial']}" if m.get("especial") else ""
        sit = " · <strong>acumulou</strong>" if m["acumulou"] else ""
        prox = m["proximo"]
        estim = f" · próximo prêmio estimado: {brl(prox['estimativa'])}" if prox.get("estimativa") else ""
        cards += (f'<a class="rel-card" href="/loterias/{m["slug"]}.html"><b>{m["nome"]}</b>'
                  f'<small>Concurso {m["concurso"]} · {m["data"]}{esp}{sit}<br>'
                  f'Resultado: {dezenas_texto(m)}<br>Próximo: concurso {prox["numero"]}, {prox["data"]}{estim}</small></a>')
    titulo = "Resultados das Loterias Caixa: Mega-Sena, Quina, Lotofácil e mais | Vitrine City"
    descricao = ("Resultados oficiais das Loterias Caixa atualizados: Mega-Sena, Quina, Lotofácil, Lotomania, "
                 "Dupla Sena, Timemania, Dia de Sorte, +Milionária, Loteria Federal e Loteca — dezenas, rateio e próximo sorteio.")
    jsonld = ('<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "CollectionPage", "name": "Loterias",
        "description": descricao, "url": "https://vitrinecity.com/loterias/", "inLanguage": "pt-BR"},
        ensure_ascii=False) + "</script>")
    corpo = f"""
<span class="kicker">Serviço</span>
<h1>Resultados das Loterias Caixa</h1>
<p>Confira aqui, numa página só, o <strong>último resultado oficial</strong> de cada loteria da Caixa: as dezenas sorteadas, quem ganhou, quanto pagou cada faixa e quando é o próximo sorteio. Toque na loteria para ver o resultado completo.</p>
<div class="grid">{cards}</div>
<article class="card" style="margin-top:22px">
<h2>Como usar esta página</h2>
<p>Escolha a loteria, compare os números do seu bilhete com o resultado do concurso e confira também as faixas menores de premiação. O prazo para retirar qualquer prêmio é de <strong>90 dias corridos</strong> após o sorteio. Prêmios menores saem nas casas lotéricas; os maiores, nas agências da Caixa, com documento e bilhete.</p>
<p>A Vitrine City é uma página de serviço: <strong>não vendemos apostas</strong>, não temos vínculo com a Caixa Econômica Federal e os resultados vêm dos dados oficiais das Loterias Caixa. Na dúvida, confirme no canal oficial da Caixa.</p>
<div class="sources"><strong>Fonte:</strong> Caixa Econômica Federal (Loterias Caixa). Atualizado em {HOJE}.</div>
</article>
<section><h2>Continue na Vitrine City</h2><div class="grid">
<a class="rel-card" href="/calculadoras/"><b>Calculadoras</b><small>Salário líquido, 13º salário e férias + 1/3</small></a>
<a class="rel-card" href="/tempo/"><b>Previsão do tempo</b><small>Silvânia, Anápolis, Goiânia e região</small></a>
<a class="rel-card" href="/beneficios/"><b>Benefícios e dinheiro</b><small>INSS, Bolsa Família, FGTS e seus direitos</small></a>
</div></section>"""
    return shell(titulo, descricao, "https://vitrinecity.com/loterias/", corpo, "Loterias", jsonld)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sem-api", action="store_true", help="não tenta a API da Caixa (usa só a base local)")
    ap.add_argument("--saida", default=None, help="diretório app/public (padrão: ../../app/public do repo)")
    args = ap.parse_args()
    saida = args.saida or os.path.normpath(os.path.join(BASE, "..", "..", "app", "public"))
    destino = os.path.join(saida, "loterias")
    os.makedirs(destino, exist_ok=True)

    with open(DADOS, encoding="utf-8") as f:
        base = json.load(f)
    mods = base["modalidades"]
    fontes = {}
    if not args.sem_api:
        mudou = False
        for m in mods:
            try:
                d, via = buscar(m["api"])
                if d and d.get("numero", 0) >= m["concurso"]:
                    novo = mapear_api(m, d)
                    if novo != m:
                        m.update(novo)
                        mudou = True
                    fontes[m["slug"]] = f"API oficial Caixa ({via})"
                else:
                    fontes[m["slug"]] = f"base verificada (API sem dado novo, via {via})"
            except Exception as e:  # 403 do WAF, ponte fora etc.
                fontes[m["slug"]] = f"base verificada (API e ponte indisponíveis: {type(e).__name__})"
        if mudou:
            base["atualizado_em"] = HOJE
            with open(DADOS, "w", encoding="utf-8") as f:
                json.dump(base, f, ensure_ascii=False, indent=1)
    else:
        fontes = {m["slug"]: "base verificada (--sem-api)" for m in mods}

    for m in mods:
        with open(os.path.join(destino, m["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(pagina_modalidade(m, mods))
    with open(os.path.join(destino, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina_hub(mods))
    for m in mods:
        print(f"{m['slug']}: concurso {m['concurso']} ({m['data']}) — {fontes[m['slug']]}")
    print(f"OK: hub + {len(mods)} páginas em {destino}")


if __name__ == "__main__":
    main()
