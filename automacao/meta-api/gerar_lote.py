#!/usr/bin/env python3
"""Páginas-Bloco em massa via Meta Model API — Vitrine City.

Gera páginas-bloco de perguntas e respostas (15 temas por página) a partir da
fila do Radar, no MESMO padrão visual/estrutural das corridas de páginas-bloco
já produzidas (fé e benefícios): head completo, schema Article + BreadcrumbList
+ FAQPage, seções .qa com link "Ver página completa" pra /pedir-pagina.html.

NADA é publicado: a saída vai pra uma pasta de ESTOQUE (fora do site), com
manifest.csv e log de progresso. Publicação é etapa separada, do Ludo, depois
de QC + simulador de objeções, dosada a 500 páginas/dia.

A geração chama a PONTE da Meta Model API no Render
(POST https://vitrinecity.onrender.com/api/meta/chat): a rota direta
api.meta.ai é bloqueada na rede desta VM, e a chave da Meta fica só na
env do serviço no Render — nunca passa por esta máquina. O acesso à
ponte usa o token interno gravado no arquivo local
~/workspace/vitrinecity-publish-work/meta-proxy-token.txt (fora do git,
chmod 600), lido em tempo de execução e nunca impresso em log.

Uso:
    python3 gerar_lote.py --dry-run                 # só o plano, sem rede
    python3 gerar_lote.py --lote 1000               # 1.000 páginas-bloco
    python3 gerar_lote.py --lote 50 --nicho beneficios
    python3 gerar_lote.py --lote 10 --nicho fe --usados temas-ja-usados.txt

Códigos de saída: 0 = ok; 2 = fila insuficiente; 3 = falha de API/parse;
4 = token da ponte ausente/ilegível.
"""

import argparse
import csv
import html as html_mod
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

# --- Trava de intenção (item 6 da remodelagem): módulo compartilhado do repo.
# Intenção já coberta por página no ar = enriquecer a existente, não criar outra.
try:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    from intencoes import checar_intencao as _checar_intencao
except Exception:
    _checar_intencao = None


def _trava_intencao(slug_base, secao_path):
    """Devolve a URL da página que já cobre a intenção, ou None."""
    if _checar_intencao is None:
        return None
    try:
        status, url, _score = _checar_intencao(slug_base, secao_path)
    except Exception:
        return None
    return url if status == "enriquecer" else None

# ------------------------------------------------------------------ config
# Ponte da Meta Model API no Render (a rota direta api.meta.ai é bloqueada
# na rede desta VM; a chave da Meta vive só na env do serviço no Render).
PONTE_CHAT_URL = os.environ.get(
    "META_PONTE_URL", "https://vitrinecity.onrender.com/api/meta/chat")
# Token interno da ponte: arquivo LOCAL fora do git (chmod 600). O caminho
# pode ser sobrescrito por META_PONTE_TOKEN; o valor nunca é impresso.
TOKEN_PONTE_PATH = Path(os.environ.get(
    "META_PONTE_TOKEN",
    "~/workspace/vitrinecity-publish-work/meta-proxy-token.txt",
)).expanduser()
# ID do modelo de texto (Ember 1.1), repassado à ponte no campo "modelo".
# Configurável aqui ou via META_API_MODEL.
MODELO_TEXTO = os.environ.get("META_API_MODEL", "muse-ember-1.1")

SITE = "https://vitrinecity.com"
POR_BLOCO = 15
MIN_PAL, MAX_PAL = 60, 100          # alvo de palavras por resposta
TOL = 15                            # tolerância -> faixa aceita 45-115
MIN_PALAVRAS_PAGINA = 700           # QC: profundidade mínima da página
MAX_TENTATIVAS = 2                  # por página (1 geração + 1 correção)

FILA_PADRAO = Path(
    "~/workspace/vitrinecity-publish-work/colheita-google/"
    "fila-producao-radar-completa.csv"
).expanduser()
SAIDA_PADRAO = Path(
    "~/workspace/vitrinecity-publish-work/estoque-meta/"
).expanduser()

# nicho da fila -> seção do site (caminho, nome, texto de fontes)
SECOES = {
    "fe": {
        "path": "fe",
        "nome": "Fé e devoções",
        "fontes": (
            "Textos bíblicos de domínio público (tradução João Ferreira de "
            "Almeida, 1911) e tradições cristãs revisados pela Equipe "
            "Editorial Vitrine City. Conteúdo informativo e devocional."
        ),
    },
    "beneficios": {
        "path": "beneficios",
        "nome": "Benefícios e direitos",
        "fontes": (
            "informações baseadas nas regras públicas dos programas e órgãos "
            "oficiais (INSS, Caixa Econômica Federal, Ministério do "
            "Desenvolvimento e Assistência Social e portal gov.br), "
            "revisadas pela Equipe Editorial Vitrine City. Valores, "
            "calendários e regras podem mudar: confira sempre a informação "
            "atual no órgão oficial (gov.br, Meu INSS ou telefone 135) "
            "antes de tomar qualquer decisão. Conteúdo informativo, sem "
            "promessa de concessão de benefício."
        ),
    },
}

CSS = (
    "*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,"
    "sans-serif;background:linear-gradient(180deg,#fbfdff,#e8f3ff);"
    "color:#12263f;font-size:19px;line-height:1.7}"
    "a{color:#1768e6}header{background:#0b2860;color:#fff}"
    "header .inner{max-width:1060px;margin:auto;padding:16px 20px;"
    "display:flex;align-items:center;gap:22px;flex-wrap:wrap}"
    ".brand{color:#fff;text-decoration:none;font-size:1.45rem;"
    "font-weight:800}.brand span{color:#ffc628}"
    "header nav a{color:#dbeafe;text-decoration:none;font-weight:700;"
    "margin-right:18px}header nav a:hover{color:#ffc628}"
    "main{max-width:1060px;margin:0 auto;padding:26px 20px 60px}"
    ".crumbs{font-size:.95rem;color:#47617e;margin-bottom:14px}"
    ".crumbs a{color:#1768e6;text-decoration:none}"
    "h1{font-size:clamp(1.7rem,4.5vw,2.6rem);line-height:1.2;"
    "color:#0b2860;margin:.2em 0 .5em}"
    ".card{background:#fff;border:1px solid #e0ebf7;border-radius:18px;"
    "padding:28px;box-shadow:0 2px 10px rgba(11,40,96,.05)}"
    "article p{margin:0 0 1em}"
    "article h2{color:#0b2860;font-size:1.45rem;line-height:1.3;"
    "margin:1.2em 0 .5em}"
    ".kicker{display:inline-block;background:#ffc628;color:#0b2860;"
    "font-weight:800;border-radius:999px;padding:4px 14px;"
    "font-size:.9rem;margin-bottom:10px}"
    ".next-step{background:#fff8e1;border-left:6px solid #ffc628;"
    "border-radius:12px;padding:18px 20px;margin:26px 0}"
    ".next-step h2{margin-top:0;font-size:1.25rem;color:#0b2860}"
    "footer{background:#0b2860;color:#dbeafe;margin-top:10px}"
    "footer .inner{max-width:1060px;margin:auto;padding:26px 20px;"
    "text-align:center}"
    "footer a{color:#ffc628;text-decoration:none;font-weight:700;"
    "margin:0 10px}"
    ".editorial-meta{font-size:.92rem;color:#47617e;margin:0 0 18px;"
    "display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}"
    ".editorial-meta strong{color:#0b2860}"
    ".editorial-sources{margin:22px 0 6px;padding:14px 18px;"
    "background:#f8fafc;border:1px solid #d5e4f5;border-radius:12px;"
    "font-size:.9rem;color:#334e6f;line-height:1.55}"
    ".editorial-sources strong{color:#0b2860}"
    ".qa{border-top:1px solid #e0ebf7;padding:20px 0 6px}"
    ".qa:first-of-type{border-top:none}"
    "@media(max-width:560px){body{font-size:18px}.card{padding:20px}}"
)

# promessas e afirmações proibidas (QC programático)
PROIBIDAS = [
    r"garant\w* (a |o |de )?(aprova|concess|resultado|ganho|cura|benef)",
    r"100%\s*(garantido|de certeza|aprovado)",
    r"você (vai|irá) (ganhar|receber|conseguir|ser aprovado)",
    r"resultado garantido",
    r"cura garantida",
    r"dinheiro fácil",
    r"sem (nenhum )?risco",
    r"aprovad[oa] na hora",
]

# negação na mesma frase/cláusula ANULA a ocorrência de promessa:
# "sem prometer resultado garantido" e "não como fórmula mágica que
# garante resultados" são negações legítimas, não promessas. O A/B
# Ember × DeepSeek (02/01/2027) mostrou a regex cega reprovando páginas
# boas só por isso (DeepSeek 3/3, Ember 1/3).
NEGACOES = re.compile(r"\b(não|nao|sem|nunca|jamais)\b")
DELIM_FRASE = ".!?;:\n"


def promessa_afirmativa(texto: str, padrao: str):
    """Trecho casado se o padrão aparece como promessa AFIRMATIVA.

    Pra cada ocorrência do padrão, olha a janela desde o delimitador de
    frase/cláusula anterior (., !, ?, ;, :) até o início da ocorrência:
    se houver negação (não/sem/nunca/jamais) nessa janela, a ocorrência
    é uma negação legítima e é ignorada. Negação DEPOIS da ocorrência
    não conta. Retorna None se todas as ocorrências forem negadas.
    """
    for m in re.finditer(padrao, texto):
        ini = m.start()
        corte = max(texto.rfind(d, 0, ini) for d in DELIM_FRASE)
        if NEGACOES.search(texto[corte + 1:ini]):
            continue
        return m.group(0)
    return None


# ------------------------------------------------------------------ utils
def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.lower()).strip()


def slugify(s: str, maxlen: int = 60) -> str:
    s = norm_text(s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:maxlen].strip("-") or "tema"


def palavras_fortes(s: str) -> set:
    stop = {
        "como", "qual", "quais", "quem", "onde", "quando", "para", "pelo",
        "pela", "isso", "essa", "esse", "sobre", "fazer", "pode", "deve",
        "mais", "muito", "tambem", "direito", "perguntas", "respostas",
    }
    return {t for t in re.split(r"[^a-z0-9]+", norm_text(s))
            if len(t) > 3 and t not in stop}


def similar(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / max(1, min(len(a), len(b)))


def esc(s: str) -> str:
    return html_mod.escape(s or "", quote=True)


# ------------------------------------------------------------------ fila
def carregar_fila(caminho: Path):
    """Lê a fila do Radar: colunas ordem,lote,termo,nicho,cluster,fontes."""
    grupos = {}
    with caminho.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            termo = (row.get("termo") or "").strip()
            nicho = (row.get("nicho") or "").strip().lower()
            cluster = (row.get("cluster") or "").strip()
            if not termo or not nicho:
                continue
            grupos.setdefault((nicho, cluster), []).append(termo)
    return grupos


def carregar_usados(caminhos) -> set:
    """Temas já usados: arquivos .txt (1 por linha) ou .csv (coluna termo)."""
    usados = set()
    for cam in caminhos or []:
        p = Path(cam).expanduser()
        if not p.exists():
            continue
        if p.suffix.lower() == ".csv":
            with p.open(encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    for col in ("termo", "tema"):
                        if row.get(col):
                            usados.add(norm_text(row[col]))
        else:
            for linha in p.read_text(encoding="utf-8").splitlines():
                if linha.strip():
                    usados.add(norm_text(linha))
    return usados


def montar_blocos(grupos, usados, limite_paginas, nicho_filtro=None):
    """Agrupa temas novos em blocos de POR_BLOCO, na ordem da fila."""
    blocos = []
    consumidos = set(usados)
    for (nicho, cluster), termos in grupos.items():
        if nicho_filtro and nicho != nicho_filtro:
            continue
        novos = []
        fortes = []
        for termo in termos:
            n = norm_text(termo)
            if n in consumidos:
                continue
            pf = palavras_fortes(termo)
            if any(similar(pf, f) >= 0.75 for f in fortes):
                continue  # quase-duplicata dentro do grupo
            novos.append(termo)
            fortes.append(pf)
        for i in range(0, len(novos) - POR_BLOCO + 1, POR_BLOCO):
            if len(blocos) >= limite_paginas:
                return blocos
            chunk = novos[i:i + POR_BLOCO]
            blocos.append({"nicho": nicho, "cluster": cluster,
                           "temas": chunk})
            consumidos.update(norm_text(t) for t in chunk)
    return blocos


# ------------------------------------------------------------------- API
def ler_token_ponte() -> str:
    """Lê o token interno da ponte do arquivo local. Nunca imprime o valor."""
    try:
        token = TOKEN_PONTE_PATH.read_text(encoding="utf-8").strip()
    except OSError as e:
        raise RuntimeError(
            f"token da ponte ilegível em {TOKEN_PONTE_PATH}: {e}") from e
    if not token:
        raise RuntimeError(f"token da ponte vazio em {TOKEN_PONTE_PATH}")
    return token


def chamar_ponte(token: str, prompt: str, timeout=280,
                 extras: dict = None) -> dict:
    """POST na ponte /api/meta/chat. Retorna {conteudo, usage, modelo}.

    A ponte devolve {ok, modelo, conteudo, usage}; erro vem como
    {ok: false, motivo, detalhe} (HTTP 4xx/5xx) e vira ValueError aqui.
    """
    corpo_dict = {"prompt": prompt, "modelo": MODELO_TEXTO}
    if extras:
        corpo_dict.update(extras)
    corpo = json.dumps(corpo_dict).encode("utf-8")
    req = urllib.request.Request(
        PONTE_CHAT_URL,
        data=corpo,
        headers={
            "x-token": token,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dados = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            detalhe = e.read().decode("utf-8", "replace")[:300]
        except Exception:
            detalhe = ""
        raise ValueError(f"ponte HTTP {e.code}: {detalhe}") from e
    if not dados.get("ok"):
        raise ValueError(
            f"ponte recusou: {dados.get('motivo')} {dados.get('detalhe')}")
    return {"conteudo": dados.get("conteudo") or "",
            "usage": dados.get("usage") or {},
            "modelo": dados.get("modelo") or MODELO_TEXTO}


def extrair_json(texto: str) -> dict:
    texto = (texto or "").strip()
    if texto.startswith("```"):
        texto = re.sub(r"^```(?:json)?\s*|\s*```$", "", texto)
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise ValueError("resposta sem JSON")
    return json.loads(texto[ini:fim + 1])


def montar_prompt(bloco: dict) -> tuple:
    """(sistema, pedido) da página-bloco — fonte única do prompt.

    O gerador e os testes A/B usam exatamente este texto.
    """
    secao = SECOES.get(bloco["nicho"], {"nome": bloco["nicho"]})
    temas = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(bloco["temas"]))
    sistema = (
        "Você é redator da Vitrine City, site brasileiro de conteúdo "
        "informativo. Escreva em português brasileiro claro, para público "
        "45+, frases diretas. Nunca prometa aprovação de benefício, ganho "
        "de dinheiro, cura ou resultado garantido. Quando a regra depender "
        "do caso, diga isso e indique o canal oficial de confirmação."
    )
    pedido = (
        f"Seção: {secao['nome']}. Assunto do grupo: {bloco['cluster']}.\n"
        f"Abaixo estão {len(bloco['temas'])} buscas reais de leitores. "
        "Transforme CADA busca numa pergunta clara e responda uma a uma, "
        "na mesma ordem.\n\n"
        "Responda SOMENTE com um JSON válido neste formato:\n"
        '{"titulo": "...", "descricao": "...", "abertura": "...", '
        '"qa": [{"pergunta": "...", "resposta": "..."}]}\n\n'
        "Regras:\n"
        "- titulo: título da página no formato '<Assunto>: perguntas e "
        "respostas'.\n"
        "- descricao: meta description de 140 a 160 caracteres.\n"
        "- abertura: 1 parágrafo de 70 a 110 palavras que responde o "
        "assunto de forma direta logo no início.\n"
        f"- qa: exatamente {len(bloco['temas'])} itens, um por busca, "
        "na mesma ordem; cada resposta com 60 a 100 palavras, completa, "
        "sem enrolação, terminando com o próximo passo prático quando "
        "couber.\n\n"
        f"Buscas:\n{temas}"
    )
    return sistema, pedido


def gerar_conteudo(token: str, bloco: dict) -> tuple:
    """Uma chamada por página-bloco via ponte: (conteúdo JSON, usage)."""
    sistema, pedido = montar_prompt(bloco)
    # a ponte recebe um prompt único: sistema + pedido, nesta ordem
    dados = chamar_ponte(token, sistema + "\n\n" + pedido)
    return extrair_json(dados["conteudo"]), dados["usage"]


# -------------------------------------------------------------------- QC
def qc_pagina(conteudo: dict, n_temas: int):
    """Retorna lista de problemas (vazia = aprovado no QC programático)."""
    problemas = []
    qa = conteudo.get("qa") or []
    if len(qa) != n_temas:
        problemas.append(f"qa={len(qa)} esperado={n_temas}")
    total = len((conteudo.get("abertura") or "").split())
    for i, item in enumerate(qa):
        n = len((item.get("resposta") or "").split())
        total += n
        if not (MIN_PAL - TOL <= n <= MAX_PAL + TOL):
            problemas.append(f"resposta {i + 1} com {n} palavras")
        if not (item.get("pergunta") or "").strip():
            problemas.append(f"resposta {i + 1} sem pergunta")
    if total < MIN_PALAVRAS_PAGINA:
        problemas.append(f"página rasa: {total} palavras")
    texto_todo = json.dumps(conteudo, ensure_ascii=False).lower()
    for padrao in PROIBIDAS:
        if promessa_afirmativa(texto_todo, padrao):
            problemas.append(f"promessa proibida: /{padrao}/")
    titulo = conteudo.get("titulo") or ""
    if len(titulo) < 10:
        problemas.append("título curto demais")
    desc = conteudo.get("descricao") or ""
    if not (100 <= len(desc) <= 200):
        problemas.append(f"meta description com {len(desc)} caracteres")
    return problemas


# ------------------------------------------------------------------ HTML
def renderizar(bloco: dict, conteudo: dict, parte: int, hoje: date) -> tuple:
    nicho = bloco["nicho"]
    secao = SECOES.get(nicho, {
        "path": slugify(nicho, 30),
        "nome": nicho.replace("-", " ").title(),
        "fontes": ("conteúdo revisado pela Equipe Editorial Vitrine City. "
                   "Conteúdo informativo, sem promessas de resultado."),
    })
    titulo_base = re.sub(r"\s*[—-]\s*parte\s+\d+\s*$", "",
                         conteudo["titulo"].strip(), flags=re.I)
    titulo = f"{titulo_base} — parte {parte}"
    descricao = conteudo["descricao"].strip()
    topico_slug = slugify(re.sub(r":.*$", "", titulo_base), 45)
    slug = f"{topico_slug}-perguntas-e-respostas-parte-{parte}"
    url = f"{SITE}/{secao['path']}/{slug}.html"
    data_iso = hoje.isoformat()
    data_br = hoje.strftime("%d/%m/%Y")

    faq = [{"@type": "Question", "name": q["pergunta"].strip(),
            "acceptedAnswer": {"@type": "Answer",
                               "text": q["resposta"].strip()}}
           for q in conteudo["qa"]]
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "headline": titulo,
             "description": descricao, "url": url, "inLanguage": "pt-BR",
             "mainEntityOfPage": url,
             "author": {"@type": "Organization",
                        "name": "Equipe Editorial Vitrine City",
                        "url": "https://vitrinecity.com/"},
             "publisher": {"@type": "Organization", "name": "Vitrine City",
                           "url": "https://vitrinecity.com/",
                           "logo": {"@type": "ImageObject",
                                    "url": "https://vitrinecity.com/assets/"
                                           "vitrinecity-logo.png"}},
             "datePublished": data_iso, "dateModified": data_iso},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Vitrine City",
                 "item": "https://vitrinecity.com/"},
                {"@type": "ListItem", "position": 2, "name": secao["nome"],
                 "item": f"{SITE}/{secao['path']}/"},
                {"@type": "ListItem", "position": 3, "name": titulo,
                 "item": url}]},
            {"@type": "FAQPage", "mainEntity": faq},
        ],
    }

    secoes_qa = []
    for q, tema in zip(conteudo["qa"], bloco["temas"]):
        secoes_qa.append(
            '<section class="qa"><h2>' + esc(q["pergunta"].strip()) +
            "</h2>\n<p>" + esc(q["resposta"].strip()) + "</p>\n"
            '<p><a class="ver-completa" href="/pedir-pagina.html?tema=' +
            slugify(tema, 70) + '">Ver página completa deste tema →</a></p>'
            "</section>"
        )

    html_out = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titulo)} | Vitrine City</title><meta name="description" content="{esc(descricao)}"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{esc(titulo)} | Vitrine City"><meta property="og:description" content="{esc(descricao)}"><meta property="og:url" content="{url}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><style>{CSS}</style><link rel="stylesheet" href="/assets/vc-design.css"></head>
<body><header><div class="inner"><a class="brand" href="/">Vitrine <span>City</span></a><nav><a href="/loja">Lojas</a><a href="/{secao['path']}/">{esc(secao['nome'])}</a></nav></div></header>
<main><nav class="crumbs"><a href="/">Início</a> › <a href="/{secao['path']}/">{esc(secao['nome'])}</a> › {esc(titulo)}</nav>
<span class="kicker">{esc(secao['nome'])}</span><h1>{esc(titulo)}</h1>
<p class="editorial-meta">Por <strong>Equipe Editorial Vitrine City</strong> · Atualizado em <time datetime="{data_iso}">{data_br}</time> · Seção: <a href="/{secao['path']}/">{esc(secao['nome'])}</a></p>
<article class="card">
<p>{esc(conteudo['abertura'].strip())}</p>
{chr(10).join(secoes_qa)}
<aside class="next-step"><h2>Continue consultando</h2><p>Não achou a sua pergunta aqui? Busque outro tema ou veja tudo o que temos nesta seção.</p><ul>
<li><a href="/{secao['path']}/">Ver todos os conteúdos em {esc(secao['nome'])}</a></li>
<li><a href="/buscar.html">Buscar outro tema na Vitrine City</a></li>
</ul></aside>
<div class="vc-next"><h2>Continue agora</h2><p>Escolha o próximo passo:</p><div class="vc-next-actions"><a class="vc-btn vc-btn--primary" href="/{secao['path']}/">Ver todos os conteúdos em {esc(secao['nome'])}</a><a class="vc-btn vc-btn--gold" href="/buscar.html">Buscar outro tema</a><a class="vc-btn vc-btn--whats" href="https://wa.me/5562991000853" target="_blank" rel="noopener">Falar no WhatsApp</a></div></div>
<aside class="editorial-sources" aria-label="Fontes e revisão editorial"><strong>Fontes e revisão editorial:</strong> {esc(secao['fontes'])}</aside>
</article>
</main><footer><div class="inner"><p><a href="/">Vitrine City</a> · <a href="/loja">Ver lojas</a> · <a href="/{secao['path']}/">Mais de {esc(secao['nome'])}</a></p><p>© {hoje.year} Vitrine City — conteúdo informativo, sem promessas de resultado.</p></div></footer></body></html>
"""
    return slug, html_out


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(
        description="Páginas-bloco em massa via Meta Model API (estoque).")
    ap.add_argument("--lote", type=int, default=1000,
                    help="nº de páginas-bloco do lote (padrão: 1000)")
    ap.add_argument("--fila", default=str(FILA_PADRAO),
                    help="CSV da fila do Radar")
    ap.add_argument("--saida", default=str(SAIDA_PADRAO),
                    help="pasta de estoque de saída")
    ap.add_argument("--nicho", default=None,
                    help="filtrar um nicho da fila (ex.: fe, beneficios)")
    ap.add_argument("--usados", action="append", default=[],
                    help="arquivo(s) de temas já usados (.txt ou .csv); "
                         "pode repetir a flag")
    ap.add_argument("--dry-run", action="store_true",
                    help="só monta o plano e imprime; não chama a API")
    args = ap.parse_args()

    fila = Path(args.fila).expanduser()
    if not fila.exists():
        print(f"Fila não encontrada: {fila}", file=sys.stderr)
        return 2
    saida = Path(args.saida).expanduser()
    saida.mkdir(parents=True, exist_ok=True)

    usados = carregar_usados(args.usados)
    # o estoque se auto-deduplica: manifest e temas-usados das rodadas
    # anteriores desta mesma pasta entram na lista de usados
    usados |= carregar_usados([saida / "temas-usados.txt",
                               saida / "manifest.csv"])

    grupos = carregar_fila(fila)
    blocos = montar_blocos(grupos, usados, args.lote, args.nicho)
    total_temas = sum(len(b["temas"]) for b in blocos)
    print(f"Plano: {len(blocos)} páginas-bloco | {total_temas} temas | "
          f"modelo {MODELO_TEXTO} | saída {saida}")
    for b in blocos[:10]:
        print(f"  - {b['nicho']} | {b['cluster'][:60]} | "
              f"{len(b['temas'])} temas")
    if len(blocos) > 10:
        print(f"  ... e mais {len(blocos) - 10}")
    if not blocos:
        print("Nenhum bloco novo: fila esgotada ou tudo já usado.",
              file=sys.stderr)
        return 2
    if args.dry_run:
        print("DRY-RUN: nenhuma chamada de API feita.")
        return 0

    try:
        token = ler_token_ponte()
    except RuntimeError as e:
        print(f"{e}. O token fica no arquivo local fora do git "
              "(nunca num arquivo do repo).", file=sys.stderr)
        return 4

    manifest_path = saida / "manifest.csv"
    usados_path = saida / "temas-usados.txt"
    log_path = saida / "gerar_lote.log"
    novo_manifest = not manifest_path.exists()
    mf = manifest_path.open("a", encoding="utf-8", newline="")
    mw = csv.writer(mf)
    if novo_manifest:
        mw.writerow(["pagina", "slug", "nicho", "cluster", "n_temas",
                     "arquivo", "status", "data"])
    uf = usados_path.open("a", encoding="utf-8")
    lf = log_path.open("a", encoding="utf-8")

    def log(msg):
        linha = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(linha, flush=True)
        lf.write(linha + "\n")
        lf.flush()

    # numeração "parte N" continua a partir do que já existe no estoque.
    # ATENÇÃO: a chave aqui tem que ser a MESMA do loop de geração
    # (base_slug = slug do tópico, SEM o sufixo "-perguntas-e-respostas"
    # que o renderizar() acrescenta ao slug). Sem tirar o sufixo, a chave
    # nunca casa, toda rodada nova renumera do 1 e SOBRESCREVE arquivo
    # de página já aprovada com o mesmo slug (bug pego no lote 1 de
    # 02/01/2027: 9 linhas no manifest, só 6 arquivos em disco).
    partes = {}
    if manifest_path.exists():
        with manifest_path.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                m = re.search(r"-parte-(\d+)$", row.get("slug") or "")
                if m:
                    base = row["slug"][:m.start()]
                    base = re.sub(r"-perguntas-e-respostas$", "", base)
                    partes[(base,)] = max(partes.get((base,), 0),
                                          int(m.group(1)))

    hoje = date.today()
    ok = falhas = 0
    tot_in = tot_out = tot_reas = 0
    for idx, bloco in enumerate(blocos, 1):
        conteudo, problemas = None, []
        for tent in range(1, MAX_TENTATIVAS + 1):
            try:
                conteudo, usage = gerar_conteudo(token, bloco)
            except (urllib.error.URLError, ValueError, KeyError,
                    json.JSONDecodeError) as e:
                log(f"[{idx}/{len(blocos)}] ERRO API {bloco['nicho']}/"
                    f"{bloco['cluster'][:40]}: {type(e).__name__}: {e}")
                conteudo = None
                break
            tot_in += usage.get("prompt_tokens") or 0
            tot_out += usage.get("completion_tokens") or 0
            tot_reas += (usage.get("completion_tokens_details") or {}
                         ).get("reasoning_tokens") or 0
            problemas = qc_pagina(conteudo, len(bloco["temas"]))
            if not problemas:
                break
            log(f"[{idx}/{len(blocos)}] QC reprovou (tentativa {tent}): "
                + "; ".join(problemas[:4]))
        if conteudo is None:
            falhas += 1
            continue
        if problemas:
            falhas += 1
            mw.writerow(["", "", bloco["nicho"], bloco["cluster"],
                         len(bloco["temas"]), "", "qc_reprovado",
                         hoje.isoformat()])
            mf.flush()
            continue
        titulo_base = re.sub(r"\s*[—-]\s*parte\s+\d+\s*$", "",
                             conteudo["titulo"].strip(), flags=re.I)
        base_slug = slugify(re.sub(r":.*$", "", titulo_base), 45)
        chave = (base_slug,)
        partes[chave] = partes.get(chave, 0) + 1
        slug, html_out = renderizar(bloco, conteudo, partes[chave], hoje)
        _secao_path = SECOES.get(bloco["nicho"], {}).get("path", slugify(bloco["nicho"], 30))
        _pilar = _trava_intencao(base_slug, _secao_path)
        if _pilar:
            falhas += 1
            mw.writerow([titulo_base, slug, bloco["nicho"], bloco["cluster"],
                         len(bloco["temas"]), "", "trava_intencao",
                         hoje.isoformat()])
            mf.flush()
            log(f"[{idx}/{len(blocos)}] TRAVA DE INTENÇÃO: '{base_slug}' já "
                f"coberto por {_pilar} — enriquecer a existente, não criar outra")
            continue
        destino = saida / bloco["nicho"]
        destino.mkdir(parents=True, exist_ok=True)
        arquivo = destino / f"{slug}.html"
        arquivo.write_text(html_out, encoding="utf-8")
        for tema in bloco["temas"]:
            uf.write(tema + "\n")
        uf.flush()
        mw.writerow([titulo_base, slug, bloco["nicho"], bloco["cluster"],
                     len(bloco["temas"]), str(arquivo), "estoque",
                     hoje.isoformat()])
        mf.flush()
        ok += 1
        log(f"[{idx}/{len(blocos)}] OK {slug} ({ok} ok, {falhas} falhas)")

    mf.close()
    uf.close()
    log(f"FIM: {ok} páginas em estoque, {falhas} falhas. Tokens via ponte: "
        f"entrada={tot_in} saída={tot_out} (raciocínio={tot_reas}). "
        "Nada publicado — aguardando QC do Ludo + simulador.")
    lf.close()
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
