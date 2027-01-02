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

Uso: python3 atualizar_tempo.py [--saida <dir app/public>]
Saída: <saida>/tempo/index.html + <saida>/tempo/<cidade>.html (5 cidades)
"""
import argparse
import json
import os
import urllib.parse
import urllib.request
from datetime import date, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
HOJE = date.today().isoformat()
HDR = {"User-Agent": "VitrineCityTempo/1.0 (vitrinecity.com)"}

CIDADES = [
    {"slug": "silvania", "nome": "Silvânia", "uf": "GO", "lat": -16.6666, "lon": -48.6125},
    {"slug": "anapolis", "nome": "Anápolis", "uf": "GO", "lat": -16.3267, "lon": -48.9528},
    {"slug": "goiania", "nome": "Goiânia", "uf": "GO", "lat": -16.6786, "lon": -49.2539},
    {"slug": "aparecida-de-goiania", "nome": "Aparecida de Goiânia", "uf": "GO", "lat": -16.8233, "lon": -49.2439},
    {"slug": "vianopolis", "nome": "Vianópolis", "uf": "GO", "lat": -16.7419, "lon": -48.5164},
]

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
.sources{margin:22px 0 6px;padding:14px 18px;background:#f8fafc;border:1px solid #d5e4f5;border-radius:12px;font-size:.92rem;color:#334e6f;line-height:1.55}
footer{background:#0b2860;color:#dbeafe;margin-top:10px}footer .inner{max-width:1060px;margin:auto;padding:26px 20px;text-align:center}
footer a{color:#ffc628;text-decoration:none;font-weight:700;margin:0 10px}
.editorial-meta{font-size:.92rem;color:#47617e;margin:0 0 18px}
@media(max-width:560px){body{font-size:18px}.card{padding:20px}}"""


def buscar(c):
    params = urllib.parse.urlencode({
        "latitude": c["lat"], "longitude": c["lon"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset",
        "timezone": "America/Sao_Paulo", "forecast_days": 7})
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


JS_REFRESH = """
<script>
(function(){
  var WMO = __WMO__;
  function txt(id, v){ var e = document.getElementById(id); if(e) e.textContent = v; }
  fetch("https://api.open-meteo.com/v1/forecast?latitude=__LAT__&longitude=__LON__&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset&timezone=America%2FSao_Paulo&forecast_days=7")
  .then(function(r){ return r.json(); })
  .then(function(d){
    var c = d.current || {};
    if(c.temperature_2m !== undefined) txt("wx-agora-temp", Math.round(c.temperature_2m) + "°C");
    if(c.weather_code !== undefined) txt("wx-agora-cond", WMO[c.weather_code] || "");
    if(c.apparent_temperature !== undefined) txt("wx-agora-sens", "Sensação de " + Math.round(c.apparent_temperature) + "°C");
    if(c.relative_humidity_2m !== undefined) txt("wx-agora-um", "Umidade: " + c.relative_humidity_2m + "%");
    if(c.wind_speed_10m !== undefined) txt("wx-agora-vento", "Vento: " + Math.round(c.wind_speed_10m) + " km/h");
    var dy = d.daily || {};
    (dy.time || []).forEach(function(t, i){
      var p = "wx-dia-" + i + "-";
      if(dy.temperature_2m_min && dy.temperature_2m_min[i] !== undefined)
        txt(p + "faixa", Math.round(dy.temperature_2m_min[i]) + "° / " + Math.round(dy.temperature_2m_max[i]) + "°");
      if(dy.weather_code && dy.weather_code[i] !== undefined) txt(p + "cond", WMO[dy.weather_code[i]] || "");
      if(dy.precipitation_probability_max && dy.precipitation_probability_max[i] !== null && dy.precipitation_probability_max[i] !== undefined)
        txt(p + "chuva", dy.precipitation_probability_max[i] + "%");
    });
    txt("wx-atualizado", "Atualizado agora, ao abrir a página.");
  })
  .catch(function(){});
})();
</script>"""


def pagina_cidade(c, d, todas):
    nome, slug = c["nome"], c["slug"]
    cur, dy = d["current"], d["daily"]
    cond = WMO.get(cur["weather_code"], "")
    hoje_max, hoje_min = dy["temperature_2m_max"][0], dy["temperature_2m_min"][0]
    chuva0 = dy["precipitation_probability_max"][0]
    linhas = ""
    for i, t in enumerate(dy["time"]):
        dt = date.fromisoformat(t)
        rotulo = "Hoje" if i == 0 else ("Amanhã" if i == 1 else DIAS[dt.weekday()].split("-")[0].capitalize())
        chuva = dy["precipitation_probability_max"][i]
        linhas += (f'<tr><td>{rotulo}<br><small>{dt.day:02d}/{dt.month:02d}</small></td>'
                   f'<td id="wx-dia-{i}-cond">{WMO.get(dy["weather_code"][i], "")}</td>'
                   f'<td id="wx-dia-{i}-faixa">{round(dy["temperature_2m_min"][i])}° / {round(dy["temperature_2m_max"][i])}°</td>'
                   f'<td id="wx-dia-{i}-chuva">{chuva if chuva is not None else "—"}%</td></tr>')
    outras = "".join(
        f'<a class="rel-card" href="/tempo/{o["slug"]}.html"><b>{o["nome"]} ({o["uf"]})</b>'
        f'<small>Previsão de hoje e dos próximos 7 dias</small></a>'
        for o in todas if o["slug"] != slug)
    titulo = f"Previsão do tempo em {nome} ({c['uf']}): hoje e próximos 7 dias | Vitrine City"
    descricao = (f"Previsão do tempo em {nome} ({c['uf']}): agora {round(cur['temperature_2m'])}°C, {cond.lower()}; "
                 f"hoje entre {round(hoje_min)}° e {round(hoje_max)}°C, chance de chuva de {chuva0}%. Veja os próximos 7 dias.")
    js = (JS_REFRESH.replace("__WMO__", json.dumps(WMO, ensure_ascii=False))
          .replace("__LAT__", str(c["lat"])).replace("__LON__", str(c["lon"])))
    corpo = f"""
<span class="kicker">Previsão do tempo</span>
<h1>Previsão do tempo em {nome} ({c['uf']})</h1>
<p class="editorial-meta">{data_extenso(dy['time'][0])} · Fonte: Open-Meteo · <span id="wx-atualizado">Dados gravados na última atualização automática ({HOJE}).</span></p>
<article class="card">
<div class="agora"><div class="temp" id="wx-agora-temp">{round(cur['temperature_2m'])}°C</div>
<div><strong id="wx-agora-cond" style="font-size:1.25rem;color:#0b2860">{cond}</strong><br>
<span id="wx-agora-sens">Sensação de {round(cur['apparent_temperature'])}°C</span><br>
<span id="wx-agora-um">Umidade: {cur['relative_humidity_2m']}%</span> · <span id="wx-agora-vento">Vento: {round(cur['wind_speed_10m'])} km/h</span></div></div>
<p style="margin-top:14px"><strong>Hoje:</strong> mínima de {round(hoje_min)}°C e máxima de {round(hoje_max)}°C, com {chuva0}% de chance de chuva. O sol nasce às {hora(dy['sunrise'][0])} e se põe às {hora(dy['sunset'][0])}.</p>
</article>
<article class="card">
<h2>Próximos 7 dias em {nome}</h2>
<table><thead><tr><th>Dia</th><th>Tempo</th><th>Mín / Máx</th><th>Chance de chuva</th></tr></thead>
<tbody>{linhas}</tbody></table>
<p>Planejando roça, obra, feira ou viagem? Confira a chance de chuva antes de sair: acima de 60%, leve guarda-chuva e, no campo, evite aplicar produtos que a chuva lava.</p>
<div class="sources"><strong>Fonte:</strong> Open-Meteo (modelos meteorológicos públicos, grade sobre {nome}/{c['uf']}). A previsão muda ao longo do dia: esta página se atualiza sozinha ao abrir e é regravada pelo atualizador automático da Vitrine City. Atualização de referência: {HOJE}.</div>
</article>
<section><h2>Tempo nas outras cidades da região</h2><div class="grid">{outras}</div>
<p style="margin-top:18px">Veja também: <a href="/tempo/">previsão do tempo de todas as cidades</a> · <a href="/jardinagem/">jardinagem e horta</a> · <a href="/loterias/">resultados das loterias</a></p></section>
{js}"""
    return shell(titulo, descricao, f"https://vitrinecity.com/tempo/{slug}.html",
                 corpo, f'<a href="/tempo/">Previsão do tempo</a> › {nome}')


def pagina_hub(dados):
    cards = ""
    for c, d in dados:
        cur = d["current"]
        cards += (f'<a class="rel-card" href="/tempo/{c["slug"]}.html"><b>{c["nome"]} ({c["uf"]})</b>'
                  f'<small>Agora: {round(cur["temperature_2m"])}°C · {WMO.get(cur["weather_code"], "")}<br>'
                  f'Hoje: {round(d["daily"]["temperature_2m_min"][0])}° a {round(d["daily"]["temperature_2m_max"][0])}°C · '
                  f'chuva: {d["daily"]["precipitation_probability_max"][0]}%</small></a>')
    titulo = "Previsão do tempo: Silvânia, Anápolis, Goiânia e região | Vitrine City"
    descricao = ("Previsão do tempo atualizada para Silvânia, Anápolis, Goiânia, Aparecida de Goiânia e Vianópolis (GO): "
                 "temperatura agora, chance de chuva e os próximos 7 dias.")
    corpo = f"""
<span class="kicker">Serviço</span>
<h1>Previsão do tempo na região</h1>
<p>Temperatura agora, chance de chuva e os <strong>próximos 7 dias</strong> nas cidades que a Vitrine City acompanha. Toque na sua cidade para ver a previsão completa — a página se atualiza sozinha a cada visita.</p>
<div class="grid">{cards}</div>
<article class="card" style="margin-top:22px">
<h2>Para que serve esta página</h2>
<p>Quem trabalha no campo, na obra, na feira ou na estrada decide o dia pela previsão: aplicar ou não um produto na lavoura, concretar ou não, sair de guarda-chuva ou não. Aqui a previsão é direta, em linguagem simples e com os próximos 7 dias na mesma tela.</p>
<div class="sources"><strong>Fonte:</strong> Open-Meteo. Atualizado em {HOJE}.</div>
</article>
<section><h2>Continue na Vitrine City</h2><div class="grid">
<a class="rel-card" href="/loterias/"><b>Resultados das loterias</b><small>Mega-Sena, Quina, Lotofácil e mais</small></a>
<a class="rel-card" href="/calculadoras/"><b>Calculadoras</b><small>Salário líquido, 13º salário e férias + 1/3</small></a>
<a class="rel-card" href="/beneficios/"><b>Benefícios e dinheiro</b><small>INSS, Bolsa Família, FGTS e seus direitos</small></a>
</div></section>"""
    return shell(titulo, descricao, "https://vitrinecity.com/tempo/", corpo, "Previsão do tempo")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=None)
    args = ap.parse_args()
    saida = args.saida or os.path.normpath(os.path.join(BASE, "..", "..", "app", "public"))
    destino = os.path.join(saida, "tempo")
    os.makedirs(destino, exist_ok=True)
    dados = []
    for c in CIDADES:
        d = buscar(c)
        dados.append((c, d))
        with open(os.path.join(destino, c["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(pagina_cidade(c, d, CIDADES))
        print(f"{c['slug']}: agora {round(d['current']['temperature_2m'])}°C, "
              f"hoje {round(d['daily']['temperature_2m_min'][0])}°/{round(d['daily']['temperature_2m_max'][0])}°")
    with open(os.path.join(destino, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina_hub(dados))
    print(f"OK: hub + {len(dados)} cidades em {destino}")


if __name__ == "__main__":
    main()
