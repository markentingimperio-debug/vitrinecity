#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Atualizador das páginas de Previsão do Tempo da Vitrine City (páginas vivas).

Fonte: Open-Meteo (https://open-meteo.com) — API pública gratuita, sem chave.
Desenho (site estático): o script busca a previsão e GRAVA os dados na página
(snapshot bom para SEO e para abrir rápido). Além disso, cada página traz um
script pequeno que, ao abrir no navegador, busca a Open-Meteo de novo e
atualiza os números na tela — a página nunca fica velha entre uma regeneração
e outra. Idempotente.

Molde v2 (02/01/2027, padrão elevado a pedido do Ricardo): agora + hoje em
destaque, próximos 7 dias em cartões grandes, bloco "O que isso significa pra
você" gerado por regra a partir dos dados (chuva/seca/calor/frio/vento), links
cruzados reais (farmácias da cidade quando a página existe, jardinagem, outras
cidades da UF), ficha de confiança com fonte e data real, JSON-LD WebPage +
BreadcrumbList e título "Previsão do tempo em <Cidade> — hoje e próximos dias".

Uso: python3 atualizar_tempo.py [--saida <dir app/public>]
Saída: <saida>/tempo/index.html + <saida>/tempo/<cidade>.html (cidades de CIDADES
ou da cobertura registrada em cobertura.json, quando existir)
"""
import argparse
import json
import os
import urllib.parse
import urllib.request
from datetime import date, datetime
from zoneinfo import ZoneInfo

BASE = os.path.dirname(os.path.abspath(__file__))
HOJE = datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()
HDR = {"User-Agent": "VitrineCityTempo/1.0 (vitrinecity.com)"}

CIDADES = [
    {"slug": "silvania", "nome": "Silvânia", "uf": "GO", "lat": -16.6666, "lon": -48.6125, "tz": "America/Sao_Paulo"},
    {"slug": "anapolis", "nome": "Anápolis", "uf": "GO", "lat": -16.3267, "lon": -48.9528, "tz": "America/Sao_Paulo"},
    {"slug": "goiania", "nome": "Goiânia", "uf": "GO", "lat": -16.6786, "lon": -49.2539, "tz": "America/Sao_Paulo"},
    {"slug": "aparecida-de-goiania", "nome": "Aparecida de Goiânia", "uf": "GO", "lat": -16.8233, "lon": -49.2439, "tz": "America/Sao_Paulo"},
    {"slug": "vianopolis", "nome": "Vianópolis", "uf": "GO", "lat": -16.7419, "lon": -48.5164, "tz": "America/Sao_Paulo"},
]

ESTADOS = [
    {"uf": "AC", "nome": "Acre"}, {"uf": "AL", "nome": "Alagoas"},
    {"uf": "AP", "nome": "Amapá"}, {"uf": "AM", "nome": "Amazonas"},
    {"uf": "BA", "nome": "Bahia"}, {"uf": "CE", "nome": "Ceará"},
    {"uf": "DF", "nome": "Distrito Federal"}, {"uf": "ES", "nome": "Espírito Santo"},
    {"uf": "GO", "nome": "Goiás"}, {"uf": "MA", "nome": "Maranhão"},
    {"uf": "MT", "nome": "Mato Grosso"}, {"uf": "MS", "nome": "Mato Grosso do Sul"},
    {"uf": "MG", "nome": "Minas Gerais"}, {"uf": "PA", "nome": "Pará"},
    {"uf": "PB", "nome": "Paraíba"}, {"uf": "PR", "nome": "Paraná"},
    {"uf": "PE", "nome": "Pernambuco"}, {"uf": "PI", "nome": "Piauí"},
    {"uf": "RJ", "nome": "Rio de Janeiro"}, {"uf": "RN", "nome": "Rio Grande do Norte"},
    {"uf": "RS", "nome": "Rio Grande do Sul"}, {"uf": "RO", "nome": "Rondônia"},
    {"uf": "RR", "nome": "Roraima"}, {"uf": "SC", "nome": "Santa Catarina"},
    {"uf": "SP", "nome": "São Paulo"}, {"uf": "SE", "nome": "Sergipe"},
    {"uf": "TO", "nome": "Tocantins"},
]
ESTADO_NOME = {e["uf"]: e["nome"] for e in ESTADOS}

WMO = {0: "Céu limpo", 1: "Quase limpo", 2: "Parcialmente nublado", 3: "Nublado",
       45: "Nevoeiro", 48: "Nevoeiro com geada", 51: "Garoa leve", 53: "Garoa",
       55: "Garoa forte", 56: "Garoa congelante", 57: "Garoa congelante forte",
       61: "Chuva fraca", 63: "Chuva moderada", 65: "Chuva forte",
       66: "Chuva congelante", 67: "Chuva congelante forte", 71: "Neve fraca",
       73: "Neve", 75: "Neve forte", 77: "Granizo fino", 80: "Pancadas fracas",
       81: "Pancadas de chuva", 82: "Pancadas fortes", 85: "Neve fraca",
       86: "Neve", 95: "Tempestade", 96: "Tempestade com granizo",
       99: "Tempestade com granizo forte"}
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

CSS = """*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:linear-gradient(180deg,#fbfdff,#e8f3ff);color:#12263f;font-size:19px;line-height:1.7}
a{color:#1768e6}header{background:#0b2860;color:#fff}header .inner{max-width:1060px;margin:auto;padding:16px 20px;display:flex;align-items:center;gap:22px;flex-wrap:wrap}
.brand{color:#fff;text-decoration:none;font-size:1.45rem;font-weight:800}.brand span{color:#ffc628}
header nav a{color:#dbeafe;text-decoration:none;font-weight:700;margin-right:18px}header nav a:hover{color:#ffc628}
main{max-width:1060px;margin:0 auto;padding:26px 20px 60px}
.crumbs{font-size:.95rem;color:#47617e;margin-bottom:14px}.crumbs a{color:#1768e6;text-decoration:none}
h1{font-size:clamp(1.7rem,4.5vw,2.6rem);line-height:1.2;color:#0b2860;margin:.2em 0 .5em}
.card{background:#fff;border:1px solid #e0ebf7;border-radius:18px;padding:28px;box-shadow:0 2px 10px rgba(11,40,96,.05);margin-bottom:22px}
h2{color:#0b2860;font-size:1.45rem;line-height:1.3;margin:1.1em 0 .5em}
p{margin:0 0 1em}ul,ol{margin:0 0 1em;padding-left:1.4em}li{margin:.35em 0}
.kicker{display:inline-block;background:#ffc628;color:#0b2860;font-weight:800;border-radius:999px;padding:4px 14px;font-size:.9rem;margin-bottom:10px}
.agora{display:flex;flex-wrap:wrap;gap:18px;align-items:center}
.agora .temp{font-size:3.4rem;font-weight:800;color:#0b2860;line-height:1}
table{width:100%;border-collapse:collapse;margin:10px 0 18px;font-size:1rem}
th,td{border:1px solid #d5e4f5;padding:10px 12px;text-align:left}th{background:#eef4fc;color:#0b2860}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px}
.rel-card{background:#fff;border:1px solid #e0ebf7;border-radius:18px;text-decoration:none;color:#12263f;display:block;padding:16px}
.rel-card b{display:block;font-size:1.05rem;line-height:1.35;color:#0b2860}
.rel-card small{color:#47617e}
.dias{display:grid;grid-template-columns:repeat(auto-fill,minmax(138px,1fr));gap:12px;margin:8px 0 6px}
.dia{background:#f4f9ff;border:1px solid #d5e4f5;border-radius:14px;padding:14px 10px;text-align:center}
.dia .rot{font-weight:800;color:#0b2860;font-size:1rem}
.dia .dt{color:#47617e;font-size:.85rem}
.dia .cond{display:block;margin:6px 0;font-size:.95rem;min-height:2.4em}
.dia .faixa{font-size:1.35rem;font-weight:800;color:#0b2860}
.dia .chuva{display:block;color:#1768e6;font-weight:700;font-size:.95rem}
.sig li{margin:.55em 0}
.sources{margin:22px 0 6px;padding:14px 18px;background:#f8fafc;border:1px solid #d5e4f5;border-radius:12px;font-size:.92rem;color:#334e6f;line-height:1.55}
.busca{width:100%;padding:16px 18px;font-size:1.15rem;border:2px solid #0f4db8;border-radius:14px;margin:6px 0 14px}
footer{background:#0b2860;color:#dbeafe;margin-top:10px}footer .inner{max-width:1060px;margin:auto;padding:26px 20px;text-align:center}
footer a{color:#ffc628;text-decoration:none;font-weight:700;margin:0 10px}
.editorial-meta{font-size:.92rem;color:#47617e;margin:0 0 18px}
@media(max-width:560px){body{font-size:18px}.card{padding:20px}}"""


def buscar(c):
    params = urllib.parse.urlencode({
        "latitude": c["lat"], "longitude": c["lon"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset",
        "timezone": c.get("tz", "America/Sao_Paulo"), "forecast_days": 7})
    req = urllib.request.Request(f"https://api.open-meteo.com/v1/forecast?{params}", headers=HDR)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def data_extenso(iso):
    d = date.fromisoformat(iso)
    return f"{DIAS[d.weekday()]}, {d.day} de {MESES[d.month - 1]} de {d.year}"


def hora(iso):
    return datetime.fromisoformat(iso).strftime("%H:%M")


def shell(titulo, descricao, canonical, corpo, crumb, jsonld_extra=""):
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title><meta name="description" content="{descricao}"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{titulo}"><meta property="og:description" content="{descricao}"><meta property="og:url" content="{canonical}">
{jsonld_extra}<style>{CSS}</style></head>
<body><header><div class="inner"><a class="brand" href="/">Vitrine <span>City</span></a><nav><a href="/buscar.html">Buscar</a><a href="/tempo/">Previsão do tempo</a><a href="/loterias/">Loterias</a><a href="/beneficios/">Benefícios e dinheiro</a></nav></div></header>
<main><nav class="crumbs"><a href="/">Início</a> › {crumb}</nav>
{corpo}
</main>
<footer><div class="inner"><a href="/">Início</a><a href="/tempo/">Previsão do tempo</a><a href="/loterias/">Loterias</a><a href="/calculadoras/">Calculadoras</a><a href="/beneficios/">Benefícios</a><p>Vitrine City — previsão do tempo com dados da Open-Meteo, atualizada automaticamente.</p></div></footer>
</body></html>"""


def jsonld_webpage(titulo, descricao, canonical, crumbs):
    """crumbs: lista de (nome, url)."""
    itens = [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
             for i, (n, u) in enumerate(crumbs)]
    obj = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": titulo, "description": descricao,
         "url": canonical, "dateModified": HOJE, "inLanguage": "pt-BR",
         "isPartOf": {"@type": "WebSite", "name": "Vitrine City",
                      "url": "https://vitrinecity.com/"}},
        {"@type": "BreadcrumbList", "itemListElement": itens}]}
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False) + "</script>")


# ---------------------------------------------------------------------------
# Bloco "O que isso significa pra você" — regras a partir dos dados.
# A MESMA lógica é espelhada em JS (JS_REFRESH) pra página se manter viva.
# ---------------------------------------------------------------------------
def regras_significado(d):
    cur, dy = d["current"], d["daily"]
    cod0 = dy["weather_code"][0]
    cod1 = dy["weather_code"][1] if len(dy["weather_code"]) > 1 else cod0
    max0, min0 = dy["temperature_2m_max"][0], dy["temperature_2m_min"][0]
    chuva0 = dy["precipitation_probability_max"][0]
    chuva0 = 0 if chuva0 is None else chuva0
    soma0 = dy["precipitation_sum"][0] or 0
    vento = cur["wind_speed_10m"]
    probs = [(p if p is not None else 0) for p in dy["precipitation_probability_max"]]
    soma_semana = sum((s or 0) for s in dy["precipitation_sum"])
    itens = []
    if cod0 in (95, 96, 99) or cod1 in (95, 96, 99):
        itens.append("<strong>Tempestade no radar:</strong> evite áreas abertas, árvores e "
                     "estruturas leves; no trânsito, reduza a velocidade e, se a chuva apertar, "
                     "pare em local seguro. Confira calhas e telhado quando o tempo firmar.")
    if chuva0 >= 70 or soma0 >= 15:
        itens.append("<strong>Chuva forte hoje:</strong> trânsito mais lento e risco de pontos de "
                     "alagamento — saia com antecedência. É dia de olhar goteiras, calhas e telhado. "
                     "No campo, adie aplicação de produtos que a chuva lava.")
    elif chuva0 >= 40:
        itens.append("<strong>Chuva provável hoje:</strong> leve o guarda-chuva e programe as "
                     "tarefas de rua para os intervalos sem chuva.")
    if max0 >= 35:
        itens.append("<strong>Calor extremo:</strong> beba água ao longo do dia, evite o sol das "
                     "10h às 16h e redobre a atenção com idosos, crianças e animais. Plantas em vaso "
                     "pedem rega de manhã cedo ou no fim da tarde — veja as dicas em "
                     "<a href=\"/jardinagem/\">jardinagem e horta</a>.")
    if min0 <= 12:
        itens.append("<strong>Frio chegando:</strong> proteja as plantas sensíveis ao frio "
                     "(cobertura leve ou trazer os vasos pra dentro) — mais dicas em "
                     "<a href=\"/jardinagem/\">jardinagem e horta</a> — e não esqueça o agasalho "
                     "de idosos e crianças nas primeiras horas do dia.")
    if max(probs) < 20 and soma_semana < 2:
        itens.append("<strong>Semana seca pela frente:</strong> sem chuva relevante nos próximos "
                     "7 dias. Regue plantas e horta nos horários frescos (começo da manhã ou fim "
                     "da tarde) e economize água — o passo a passo está em "
                     "<a href=\"/jardinagem/\">jardinagem e horta</a>.")
    if vento >= 40:
        itens.append("<strong>Vento forte:</strong> prenda objetos soltos no quintal, confira "
                     "telhas e antenas e proteja vasos e plantas altas.")
    if not itens:
        itens.append("<strong>Dia tranquilo:</strong> tempo firme, sem extremos previstos. Bom "
                     "momento para obra, feira, viagem e trabalho no campo. Se o sol estiver "
                     "forte, protetor solar e água por perto.")
    return itens[:4]


JS_REFRESH = """
<script>
(function(){
  var WMO = __WMO__;
  function txt(id, v){ var e = document.getElementById(id); if(e) e.textContent = v; }
  function significado(d){
    var cur = d.current || {}, dy = d.daily || {};
    var cod0 = dy.weather_code ? dy.weather_code[0] : 0;
    var cod1 = dy.weather_code && dy.weather_code.length > 1 ? dy.weather_code[1] : cod0;
    var max0 = dy.temperature_2m_max ? dy.temperature_2m_max[0] : 0;
    var min0 = dy.temperature_2m_min ? dy.temperature_2m_min[0] : 99;
    var chuva0 = dy.precipitation_probability_max && dy.precipitation_probability_max[0] != null ? dy.precipitation_probability_max[0] : 0;
    var soma0 = dy.precipitation_sum && dy.precipitation_sum[0] ? dy.precipitation_sum[0] : 0;
    var vento = cur.wind_speed_10m || 0;
    var probs = (dy.precipitation_probability_max || []).map(function(p){ return p == null ? 0 : p; });
    var somaSemana = (dy.precipitation_sum || []).reduce(function(a, s){ return a + (s || 0); }, 0);
    var maxProb = probs.length ? Math.max.apply(null, probs) : 100;
    var itens = [];
    if([95,96,99].indexOf(cod0) >= 0 || [95,96,99].indexOf(cod1) >= 0)
      itens.push("<strong>Tempestade no radar:</strong> evite áreas abertas, árvores e estruturas leves; no trânsito, reduza a velocidade e, se a chuva apertar, pare em local seguro. Confira calhas e telhado quando o tempo firmar.");
    if(chuva0 >= 70 || soma0 >= 15)
      itens.push("<strong>Chuva forte hoje:</strong> trânsito mais lento e risco de pontos de alagamento — saia com antecedência. É dia de olhar goteiras, calhas e telhado. No campo, adie aplicação de produtos que a chuva lava.");
    else if(chuva0 >= 40)
      itens.push("<strong>Chuva provável hoje:</strong> leve o guarda-chuva e programe as tarefas de rua para os intervalos sem chuva.");
    if(max0 >= 35)
      itens.push("<strong>Calor extremo:</strong> beba água ao longo do dia, evite o sol das 10h às 16h e redobre a atenção com idosos, crianças e animais. Plantas em vaso pedem rega de manhã cedo ou no fim da tarde — veja as dicas em <a href=\\"/jardinagem/\\">jardinagem e horta</a>.");
    if(min0 <= 12)
      itens.push("<strong>Frio chegando:</strong> proteja as plantas sensíveis ao frio (cobertura leve ou trazer os vasos pra dentro) — mais dicas em <a href=\\"/jardinagem/\\">jardinagem e horta</a> — e não esqueça o agasalho de idosos e crianças nas primeiras horas do dia.");
    if(maxProb < 20 && somaSemana < 2)
      itens.push("<strong>Semana seca pela frente:</strong> sem chuva relevante nos próximos 7 dias. Regue plantas e horta nos horários frescos (começo da manhã ou fim da tarde) e economize água — o passo a passo está em <a href=\\"/jardinagem/\\">jardinagem e horta</a>.");
    if(vento >= 40)
      itens.push("<strong>Vento forte:</strong> prenda objetos soltos no quintal, confira telhas e antenas e proteja vasos e plantas altas.");
    if(!itens.length)
      itens.push("<strong>Dia tranquilo:</strong> tempo firme, sem extremos previstos. Bom momento para obra, feira, viagem e trabalho no campo. Se o sol estiver forte, protetor solar e água por perto.");
    var ul = document.getElementById("wx-significado");
    if(ul) ul.innerHTML = itens.slice(0, 4).map(function(i){ return "<li>" + i + "</li>"; }).join("");
  }
  fetch("https://api.open-meteo.com/v1/forecast?latitude=__LAT__&longitude=__LON__&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset&timezone=__TZ__&forecast_days=7")
  .then(function(r){ return r.json(); })
  .then(function(d){
    var c = d.current || {};
    if(c.temperature_2m !== undefined) txt("wx-agora-temp", Math.round(c.temperature_2m) + "°C");
    if(c.weather_code !== undefined) txt("wx-agora-cond", WMO[c.weather_code] || "");
    if(c.apparent_temperature !== undefined) txt("wx-agora-sens", "Sensação de " + Math.round(c.apparent_temperature) + "°C");
    if(c.relative_humidity_2m !== undefined) txt("wx-agora-um", "Umidade: " + c.relative_humidity_2m + "%");
    if(c.wind_speed_10m !== undefined) txt("wx-agora-vento", "Vento: " + Math.round(c.wind_speed_10m) + " km/h");
    var dy = d.daily || {};
    if(dy.temperature_2m_min && dy.temperature_2m_min[0] !== undefined)
      txt("wx-hoje-faixa", Math.round(dy.temperature_2m_min[0]) + "°C e " + Math.round(dy.temperature_2m_max[0]) + "°C");
    if(dy.precipitation_probability_max && dy.precipitation_probability_max[0] != null)
      txt("wx-hoje-chuva", dy.precipitation_probability_max[0] + "%");
    (dy.time || []).forEach(function(t, i){
      var p = "wx-dia-" + i + "-";
      if(dy.temperature_2m_min && dy.temperature_2m_min[i] !== undefined)
        txt(p + "faixa", Math.round(dy.temperature_2m_min[i]) + "° / " + Math.round(dy.temperature_2m_max[i]) + "°");
      if(dy.weather_code && dy.weather_code[i] !== undefined) txt(p + "cond", WMO[dy.weather_code[i]] || "");
      if(dy.precipitation_probability_max && dy.precipitation_probability_max[i] !== null && dy.precipitation_probability_max[i] !== undefined)
        txt(p + "chuva", "💧 " + dy.precipitation_probability_max[i] + "%");
    });
    significado(d);
    txt("wx-atualizado", "Atualizado agora, ao abrir a página.");
  })
  .catch(function(){});
})();
</script>"""


def pagina_cidade(c, d, ctx=None):
    """ctx: {estado, irmaos: [cidades da mesma UF], farmacia_url: str|None}"""
    ctx = ctx or {}
    nome, slug, uf = c["nome"], c["slug"], c["uf"]
    estado = ctx.get("estado") or ESTADO_NOME.get(uf, uf)
    cur, dy = d["current"], d["daily"]
    cond = WMO.get(cur["weather_code"], "")
    hoje_max, hoje_min = dy["temperature_2m_max"][0], dy["temperature_2m_min"][0]
    chuva0 = dy["precipitation_probability_max"][0]
    chuva0_txt = "—" if chuva0 is None else str(chuva0)
    cartoes = ""
    for i, t in enumerate(dy["time"]):
        dt = date.fromisoformat(t)
        rotulo = "Hoje" if i == 0 else ("Amanhã" if i == 1 else DIAS[dt.weekday()].split("-")[0].capitalize())
        chuva = dy["precipitation_probability_max"][i]
        cartoes += (f'<div class="dia"><div class="rot">{rotulo}</div>'
                    f'<div class="dt">{dt.day:02d}/{dt.month:02d}</div>'
                    f'<span class="cond" id="wx-dia-{i}-cond">{WMO.get(dy["weather_code"][i], "")}</span>'
                    f'<div class="faixa" id="wx-dia-{i}-faixa">{round(dy["temperature_2m_min"][i])}° / {round(dy["temperature_2m_max"][i])}°</div>'
                    f'<span class="chuva" id="wx-dia-{i}-chuva">💧 {chuva if chuva is not None else "—"}%</span></div>')
    sig = "".join(f"<li>{i}</li>" for i in regras_significado(d))
    irmaos = [o for o in ctx.get("irmaos", []) if o["slug"] != slug][:11]
    cards_irmaos = "".join(
        f'<a class="rel-card" href="/tempo/{o["slug"]}.html"><b>{o["nome"]} ({o["uf"]})</b>'
        f'<small>Previsão de hoje e dos próximos 7 dias</small></a>' for o in irmaos)
    cards_irmaos += (f'<a class="rel-card" href="/tempo/{uf.lower()}/"><b>Todas as cidades de {estado}</b>'
                     f'<small>Índice do estado na Vitrine City</small></a>')
    if ctx.get("farmacia_url"):
        cards_irmaos = (f'<a class="rel-card" href="{ctx["farmacia_url"]}"><b>Farmácias em {nome}</b>'
                        f'<small>Endereços e telefones no diretório da cidade</small></a>') + cards_irmaos
    titulo = f"Previsão do tempo em {nome} — hoje e próximos dias | Vitrine City"
    descricao = (f"Previsão do tempo em {nome} ({uf}): agora {round(cur['temperature_2m'])}°C, {cond.lower()}; "
                 f"hoje entre {round(hoje_min)}° e {round(hoje_max)}°C, chance de chuva de {chuva0_txt}%. "
                 f"O que o tempo significa pra você e os próximos 7 dias.")
    js = (JS_REFRESH.replace("__WMO__", json.dumps(WMO, ensure_ascii=False))
          .replace("__LAT__", str(c["lat"])).replace("__LON__", str(c["lon"]))
          .replace("__TZ__", urllib.parse.quote(c.get("tz", "America/Sao_Paulo"), safe="")))
    ld = jsonld_webpage(titulo, descricao, f"https://vitrinecity.com/tempo/{slug}.html",
                        [("Início", "https://vitrinecity.com/"),
                         ("Previsão do tempo", "https://vitrinecity.com/tempo/"),
                         (estado, f"https://vitrinecity.com/tempo/{uf.lower()}/"),
                         (nome, f"https://vitrinecity.com/tempo/{slug}.html")])
    corpo = f"""
<span class="kicker">Previsão do tempo</span>
<h1>Previsão do tempo em {nome} ({uf})</h1>
<p class="editorial-meta">{data_extenso(dy['time'][0])} · Fonte: Open-Meteo · <span id="wx-atualizado">Dados gravados na última atualização automática ({HOJE}).</span></p>
<article class="card">
<div class="agora"><div class="temp" id="wx-agora-temp">{round(cur['temperature_2m'])}°C</div>
<div><strong id="wx-agora-cond" style="font-size:1.25rem;color:#0b2860">{cond}</strong><br>
<span id="wx-agora-sens">Sensação de {round(cur['apparent_temperature'])}°C</span><br>
<span id="wx-agora-um">Umidade: {cur['relative_humidity_2m']}%</span> · <span id="wx-agora-vento">Vento: {round(cur['wind_speed_10m'])} km/h</span></div></div>
<p style="margin-top:14px"><strong>Hoje:</strong> mínima de <span id="wx-hoje-faixa">{round(hoje_min)}°C e {round(hoje_max)}°C</span>, com <span id="wx-hoje-chuva">{chuva0_txt}%</span> de chance de chuva. O sol nasce às {hora(dy['sunrise'][0])} e se põe às {hora(dy['sunset'][0])}.</p>
</article>
<article class="card">
<h2>O que isso significa pra você em {nome}</h2>
<ul class="sig" id="wx-significado">{sig}</ul>
</article>
<article class="card">
<h2>Próximos 7 dias em {nome}</h2>
<div class="dias">{cartoes}</div>
<p>Planejando roça, obra, feira ou viagem? Confira a chance de chuva antes de sair: acima de 60%, leve guarda-chuva e, no campo, evite aplicar produtos que a chuva lava.</p>
</article>
<section><h2>Continue na Vitrine City</h2><div class="grid">{cards_irmaos}</div>
<p style="margin-top:18px">Veja também: <a href="/tempo/">previsão do tempo de todo o Brasil</a> · <a href="/jardinagem/">jardinagem e horta</a> · <a href="/loterias/">resultados das loterias</a></p></section>
<div class="sources"><strong>Ficha de confiança:</strong> previsão da <a href="https://open-meteo.com/">Open-Meteo</a> (modelos meteorológicos públicos, grade sobre {nome}/{uf}), sem edição dos números pela Vitrine City. A previsão muda ao longo do dia: esta página se atualiza sozinha ao abrir e é regravada pelo atualizador automático. Atualizado em {data_extenso(HOJE)}. <a href="/metodo-editorial.html">Como a Vitrine City produz e revisa o conteúdo</a>.</div>
{js}"""
    return shell(titulo, descricao, f"https://vitrinecity.com/tempo/{slug}.html",
                 corpo, f'<a href="/tempo/">Previsão do tempo</a> › <a href="/tempo/{uf.lower()}/">{estado}</a> › {nome}',
                 jsonld_extra=ld)


def pagina_hub_estado(e, cidades, dados_por_slug=None):
    """e: {uf, nome}; cidades: lista de dicts da UF coberta (ordenada, capital 1ª)."""
    dados_por_slug = dados_por_slug or {}
    uf = e["uf"]
    cards = ""
    for c in cidades:
        d = dados_por_slug.get(c["slug"])
        extra = ""
        if d:
            extra = (f'<br>Agora: {round(d["current"]["temperature_2m"])}°C · '
                     f'{WMO.get(d["current"]["weather_code"], "")}')
        cap = " · capital" if c.get("capital") else ""
        cards += (f'<a class="rel-card" href="/tempo/{c["slug"]}.html"><b>{c["nome"]} ({uf}){cap}</b>'
                  f'<small>Previsão de hoje e dos próximos 7 dias{extra}</small></a>')
    titulo = f"Previsão do tempo em {e['nome']} ({uf}): todas as cidades | Vitrine City"
    descricao = (f"Previsão do tempo nas cidades de {e['nome']} ({uf}) acompanhadas pela Vitrine City: "
                 f"temperatura agora, chance de chuva e os próximos 7 dias.")
    if len(cidades) == 1:
        nota = (f"<p>Por enquanto acompanhamos a capital, <strong>{cidades[0]['nome']}</strong>. "
                f"Mais cidades de {e['nome']} entram nas próximas ondas de expansão.</p>")
    else:
        nota = f"<p>Acompanhamos <strong>{len(cidades)} cidades</strong> de {e['nome']}. Toque na sua para ver a previsão completa — cada página se atualiza sozinha a cada visita.</p>"
    corpo = f"""
<span class="kicker">Previsão do tempo</span>
<h1>Previsão do tempo em {e['nome']} ({uf})</h1>
{nota}
<div class="grid">{cards}</div>
<div class="sources"><strong>Fonte:</strong> Open-Meteo (modelos meteorológicos públicos). Atualizado em {data_extenso(HOJE)}.</div>
<section><h2>Continue na Vitrine City</h2><div class="grid">
<a class="rel-card" href="/tempo/"><b>Tempo em todo o Brasil</b><small>Escolha outro estado</small></a>
<a class="rel-card" href="/loterias/"><b>Resultados das loterias</b><small>Mega-Sena, Quina, Lotofácil e mais</small></a>
<a class="rel-card" href="/beneficios/"><b>Benefícios e dinheiro</b><small>INSS, Bolsa Família, FGTS e seus direitos</small></a>
</div></section>"""
    ld = jsonld_webpage(titulo, descricao, f"https://vitrinecity.com/tempo/{uf.lower()}/",
                        [("Início", "https://vitrinecity.com/"),
                         ("Previsão do tempo", "https://vitrinecity.com/tempo/"),
                         (e["nome"], f"https://vitrinecity.com/tempo/{uf.lower()}/")])
    return shell(titulo, descricao, f"https://vitrinecity.com/tempo/{uf.lower()}/",
                 corpo, f'<a href="/tempo/">Previsão do tempo</a> › {e["nome"]}', jsonld_extra=ld)


def pagina_hub(destaques, estados_cob, busca):
    """destaques: [(cidade, dados)]; estados_cob: [{uf, nome, qtd}]; busca: [{nome, uf, slug}]."""
    cards = ""
    for c, d in destaques:
        cur = d["current"]
        cards += (f'<a class="rel-card" href="/tempo/{c["slug"]}.html"><b>{c["nome"]} ({c["uf"]})</b>'
                  f'<small>Agora: {round(cur["temperature_2m"])}°C · {WMO.get(cur["weather_code"], "")}<br>'
                  f'Hoje: {round(d["daily"]["temperature_2m_min"][0])}° a {round(d["daily"]["temperature_2m_max"][0])}°C · '
                  f'chuva: {d["daily"]["precipitation_probability_max"][0]}%</small></a>')
    estados = ""
    for e in estados_cob:
        estados += (f'<a class="rel-card" href="/tempo/{e["uf"].lower()}/"><b>{e["nome"]} ({e["uf"]})</b>'
                    f'<small>{e["qtd"]} cidade(s) acompanhada(s)</small></a>')
    busca_json = json.dumps(busca, ensure_ascii=False)
    titulo = "Previsão do tempo no Brasil: escolha sua cidade | Vitrine City"
    descricao = ("Previsão do tempo atualizada para cidades de todo o Brasil: temperatura agora, "
                 "chance de chuva, o que o tempo significa pra você e os próximos 7 dias.")
    corpo = f"""
<span class="kicker">Serviço</span>
<h1>Previsão do tempo</h1>
<p>Temperatura agora, chance de chuva e os <strong>próximos 7 dias</strong> na sua cidade. Digite o nome dela ou escolha o estado — a página de cada cidade se atualiza sozinha a cada visita.</p>
<input class="busca" id="busca-cidade" type="search" placeholder="Digite o nome da sua cidade…" aria-label="Buscar cidade">
<div class="grid" id="resultado-busca"></div>
<h2>Cidades em destaque</h2>
<div class="grid">{cards}</div>
<h2>Escolha o estado</h2>
<div class="grid">{estados}</div>
<article class="card" style="margin-top:22px">
<h2>Para que serve esta página</h2>
<p>Quem trabalha no campo, na obra, na feira ou na estrada decide o dia pela previsão: aplicar ou não um produto na lavoura, concretar ou não, sair de guarda-chuva ou não. Aqui a previsão é direta, em linguagem simples, com os próximos 7 dias na mesma tela e um resumo do que o tempo significa pra você.</p>
<div class="sources"><strong>Fonte:</strong> Open-Meteo. Atualizado em {data_extenso(HOJE)}.</div>
</article>
<section><h2>Continue na Vitrine City</h2><div class="grid">
<a class="rel-card" href="/loterias/"><b>Resultados das loterias</b><small>Mega-Sena, Quina, Lotofácil e mais</small></a>
<a class="rel-card" href="/calculadoras/"><b>Calculadoras</b><small>Salário líquido, 13º salário e férias + 1/3</small></a>
<a class="rel-card" href="/beneficios/"><b>Benefícios e dinheiro</b><small>INSS, Bolsa Família, FGTS e seus direitos</small></a>
</div></section>
<script>
(function(){{
  var CIDADES = {busca_json};
  var inp = document.getElementById("busca-cidade"), out = document.getElementById("resultado-busca");
  function norm(s){{ return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }}
  inp.addEventListener("input", function(){{
    var q = norm(inp.value.trim());
    if(q.length < 2){{ out.innerHTML = ""; return; }}
    var achou = CIDADES.filter(function(c){{ return norm(c.nome).indexOf(q) >= 0; }}).slice(0, 30);
    out.innerHTML = achou.map(function(c){{
      return '<a class="rel-card" href="/tempo/' + c.slug + '.html"><b>' + c.nome + ' (' + c.uf + ')</b><small>Previsão de hoje e dos próximos 7 dias</small></a>';
    }}).join("") || '<p>Nenhuma cidade encontrada com esse nome entre as acompanhadas.</p>';
  }});
}})();
</script>"""
    ld = jsonld_webpage(titulo, descricao, "https://vitrinecity.com/tempo/",
                        [("Início", "https://vitrinecity.com/"),
                         ("Previsão do tempo", "https://vitrinecity.com/tempo/")])
    return shell(titulo, descricao, "https://vitrinecity.com/tempo/", corpo,
                 "Previsão do tempo", jsonld_extra=ld)


def farmacia_url(saida, c):
    """URL da página de farmácias da cidade no diretório, se ela existir."""
    cand = os.path.join(saida, "diretorio", f"{c['slug']}-{c['uf'].lower()}",
                        "setores", "farmacias.html")
    if os.path.exists(cand):
        return f"/diretorio/{c['slug']}-{c['uf'].lower()}/setores/farmacias.html"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=None)
    args = ap.parse_args()
    saida = args.saida or os.path.normpath(os.path.join(BASE, "..", "..", "app", "public"))
    destino = os.path.join(saida, "tempo")
    os.makedirs(destino, exist_ok=True)
    cidades = list(CIDADES)
    cob_path = os.path.join(BASE, "cobertura.json")
    if os.path.exists(cob_path):
        with open(cob_path, encoding="utf-8") as f:
            cidades = json.load(f)["cidades"]
    por_uf = {}
    for c in cidades:
        por_uf.setdefault(c["uf"], []).append(c)
    dados = {}
    for c in cidades:
        d = buscar(c)
        dados[c["slug"]] = d
        ctx = {"estado": ESTADO_NOME.get(c["uf"], c["uf"]),
               "irmaos": por_uf.get(c["uf"], []),
               "farmacia_url": farmacia_url(saida, c)}
        with open(os.path.join(destino, c["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(pagina_cidade(c, d, ctx))
        print(f"{c['slug']}: agora {round(d['current']['temperature_2m'])}°C")
    for e in ESTADOS:
        lista = por_uf.get(e["uf"], [])
        if not lista:
            continue
        d_hub = os.path.join(destino, e["uf"].lower())
        os.makedirs(d_hub, exist_ok=True)
        with open(os.path.join(d_hub, "index.html"), "w", encoding="utf-8") as f:
            f.write(pagina_hub_estado(e, lista, dados))
    destaques_c = [c for c in cidades if c.get("capital")][:27]
    if len(destaques_c) < 5:
        destaques_c = cidades[:5]
    estados_cob = [{"uf": e["uf"], "nome": e["nome"], "qtd": len(por_uf.get(e["uf"], []))}
                   for e in ESTADOS if por_uf.get(e["uf"])]
    busca = [{"nome": c["nome"], "uf": c["uf"], "slug": c["slug"]} for c in cidades]
    with open(os.path.join(destino, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina_hub([(c, dados[c["slug"]]) for c in destaques_c], estados_cob, busca))
    print(f"OK: hub + {len(cidades)} cidades + {len(estados_cob)} estados em {destino}")


if __name__ == "__main__":
    main()
