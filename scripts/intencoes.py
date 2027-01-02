#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRAVA DE INTENÇÃO (item 6 da remodelagem) — módulo compartilhado.

Antes de criar uma página nova, o gerador consulta o índice de intenções
construído do sitemap: se o conjunto de palavras do slug novo já está contido
(contenção >= 0,8) no slug de uma página existente da MESMA seção, a intenção
já está coberta — o caminho certo é ENRIQUECER a página existente, não criar
outra disputando a mesma busca.

Uso como módulo:
    from intencoes import checar_intencao
    status, url = checar_intencao("como-plantar-tomate-em-vaso", "jardinagem")
    # status: "ok" (pode criar) ou "enriquecer" (url = página-pilar existente)

Uso como CLI:
    python3 scripts/intencoes.py build            # (re)gera scripts/intencoes.json
    python3 scripts/intencoes.py check <slug> [secao]
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITEMAP = RAIZ / "app/public/sitemap.xml"
INDICE = Path(__file__).resolve().parent / "intencoes.json"
LIMIAR = 0.8
MIN_TOKENS = 3

STOP = set("""como o a os as de do da dos das em no na nos nas um uma uns umas que para por com sem ao aos e ou se
qual quais quando onde quem quanto quanta quantos quantas meu minha seu sua dele dela isso isto esse essa este esta
fazer faz pode podem ter tem ser sao foi sobre entre mais menos muito muita ja ainda tambem so apenas
guia completo passo passos dicas dica tudo voce precisa saber aprenda veja confira
facil rapido rapida simples pratico pratica caseiro caseira perfeito perfeita ideal grande pequeno pequena grandes pequenos""".split())

def norm_tokens(texto):
    t = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return {w for w in re.split(r"[^a-z0-9]+", t) if len(w) > 2 and w not in STOP}

def _parse_sitemap():
    xml = SITEMAP.read_text(encoding="utf-8")
    entradas = []
    for loc in re.findall(r"<loc>(https://vitrinecity\.com/[^<]+)</loc>", xml):
        caminho = loc.replace("https://vitrinecity.com/", "").strip("/")
        if not caminho or "/" not in caminho:
            continue
        secao, slug = caminho.split("/", 1)
        slug = slug.removesuffix(".html")
        toks = norm_tokens(slug)
        if len(toks) >= MIN_TOKENS:
            entradas.append({"url": loc, "secao": secao, "slug": slug, "tokens": sorted(toks)})
    return entradas

def build():
    entradas = _parse_sitemap()
    INDICE.write_text(json.dumps({"urls": entradas}, ensure_ascii=False), encoding="utf-8")
    return len(entradas)

_cache = None

def _indice():
    global _cache
    if _cache is None:
        if not INDICE.exists():
            build()
        _cache = json.loads(INDICE.read_text(encoding="utf-8"))["urls"]
    return _cache

def checar_intencao(slug_novo, secao=None):
    """Retorna (status, url_pilar, score). status 'enriquecer' bloqueia a criação.

    Regra (calibrada nos clusters reais da auditoria de jardinagem): bloqueia
    quando o slug novo está quase todo contido num slug existente da mesma
    seção — |interseção|/|novo| >= 0,75, com |interseção| >= 3 e a página
    existente não sendo ampla demais (|interseção|/|existente| >= 0,5).
    Isso pega a variante com modificador (tomate-cereja-no-vaso x pilar de
    tomate em vaso) sem bloquear assunto novo que só compartilha os verbos
    genéricos da seção (girassol x abobrinha em vaso grande)."""
    toks = norm_tokens(slug_novo)
    if len(toks) < MIN_TOKENS:
        return ("ok", None, 0.0)
    melhor, melhor_url = 0.0, None
    for e in _indice():
        if secao and e["secao"] != secao:
            continue
        if e["slug"] == slug_novo:
            continue  # a própria página (reconstrução) não conta
        alvo = set(e["tokens"])
        inter = len(toks & alvo)
        if inter < MIN_TOKENS:
            continue
        cont_novo = inter / len(toks)
        cont_alvo = inter / len(alvo)
        score = cont_novo
        if cont_novo >= 0.75 and cont_alvo >= 0.5 and score > melhor:
            melhor, melhor_url = score, e["url"]
    if melhor_url:
        return ("enriquecer", melhor_url, round(melhor, 2))
    return ("ok", None, 0.0)

if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "build":
        print(f"indice de intencoes: {build()} URLs indexadas -> {INDICE}")
    elif len(sys.argv) >= 3 and sys.argv[1] == "check":
        print(checar_intencao(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
    else:
        print(__doc__)
