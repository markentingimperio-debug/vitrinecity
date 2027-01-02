#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Item 10 da remodelagem — ficha de confiança (E-E-A-T) padronizada.

Para cada artigo de uma seção YMYL, substitui o <aside class="editorial-sources">
genérico por um bloco padrão com:
  - Fontes oficiais LINKADAS, escolhidas por seção + tema (slug/título);
  - "Atualizado em <data real>" — a data vem do dateModified do JSON-LD da
    própria página (ou de um "Atualizado em" visível já existente, ou do
    datePublished). NUNCA usa a data de hoje nem data de lote: inserir o bloco
    é mudança de molde, não revisão de conteúdo, então o dateModified da
    página NÃO é alterado por este script.
  - Autoria "Equipe Editorial Vitrine City" + link pra /metodo-editorial.html.

Idempotente: página que já tem data-ficha="v1" é pulada.
Pula index.html, pagina-N.html e stubs de redirect (meta refresh).

Uso:
  python3 scripts/aplicar-ficha-confianca.py beneficios [bem-estar fe oracoes ...]
  python3 scripts/aplicar-ficha-confianca.py --dry-run beneficios
Saída: relatório JSON em stdout com contagens por seção.
"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PUBLIC = REPO / "app/public"
HOJE_ROTULO = None  # preenchido só para páginas-produto com data visível

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

def fmt_data(iso: str) -> str:
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"

FONTES_BASE = {
    "beneficios": [
        ("Portal gov.br", "https://www.gov.br"),
        ("Meu INSS", "https://meu.inss.gov.br"),
    ],
    "bem-estar": [
        ("Portal gov.br", "https://www.gov.br"),
        ("Ministério da Saúde — gov.br", "https://www.gov.br/saude"),
    ],
    "fe": [
        ("Bíblia Online (tradução Almeida)", "https://www.bibliaonline.com.br"),
    ],
    "oracoes": [
        ("Bíblia Online (tradução Almeida)", "https://www.bibliaonline.com.br"),
    ],
}

# (regex no slug+título, fontes extras) — aplicadas na ordem, sem duplicar
FONTES_TEMA = [
    (r"inss|aposentador|pensao|auxilio|beneficio|prova-de-vida|salario-maternidade|salario-familia|bpc|loas|consignado|pericia|recurso",
     [("INSS — gov.br", "https://www.gov.br/inss")]),
    (r"bolsa-familia|cadunico|cras|gas-do-povo|auxilio-gas|tarifa-social",
     [("Ministério do Desenvolvimento e Assistência Social — gov.br", "https://www.gov.br/mds")]),
    (r"fgts|pis|pasep|abono|seguro-desemprego",
     [("Caixa Econômica Federal", "https://www.caixa.gov.br")]),
    (r"mei|das-|simples-nacional|declaracao-anual",
     [("Receita Federal — gov.br", "https://www.gov.br/receitafederal")]),
    (r"salario-minimo|calendario",
     [("Planalto — legislação", "https://www.planalto.gov.br")]),
    (r"farmacia-popular|remedio|saude|sus",
     [("Ministério da Saúde — gov.br", "https://www.gov.br/saude")]),
]

AVISO = {
    "beneficios": "Valores, calendários e regras podem mudar: confirme sempre o seu caso nos canais oficiais antes de decidir. Esta página é informativa e não garante a concessão de nenhum benefício.",
    "bem-estar": "Conteúdo informativo: não substitui a orientação de um profissional de saúde. Em caso de sintomas, procure o serviço de saúde.",
    "fe": "Conteúdo informativo e devocional, revisado a partir das passagens bíblicas citadas no texto.",
    "oracoes": "Conteúdo informativo e devocional, revisado a partir das passagens bíblicas citadas no texto.",
}

ROTULO_SECAO = {"beneficios": "Benefícios e dinheiro", "bem-estar": "Saúde e bem-estar",
                "fe": "Fé e espiritualidade", "oracoes": "Fé e espiritualidade"}

def fontes_da_pagina(secao: str, slug: str, titulo: str):
    fontes = list(FONTES_BASE[secao])
    alvo = f"{slug} {titulo}".lower()
    for padrao, extras in FONTES_TEMA:
        if re.search(padrao, alvo):
            for f in extras:
                if f not in fontes:
                    fontes.append(f)
    return fontes

def data_revisao(html: str):
    vis = re.search(r"Atualizado em\s+(\d{1,2}) de (\w+) de (\d{4})", html)
    if vis:
        try:
            return f"{vis.group(3)}-{MESES.index(vis.group(2).lower()) + 1:02d}-{int(vis.group(1)):02d}", "visivel"
        except ValueError:
            pass
    dm = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})"', html)
    if dm:
        return dm.group(1), "dateModified"
    dp = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})"', html)
    if dp:
        return dp.group(1), "datePublished"
    return None, None

def bloco(secao: str, slug: str, titulo: str, data_iso: str) -> str:
    links = " · ".join(f'<a href="{u}" rel="noopener" target="_blank">{n}</a>' for n, u in fontes_da_pagina(secao, slug, titulo))
    return ('<aside class="editorial-sources ficha-confianca" data-ficha="v1" aria-label="Fontes oficiais e revisão editorial">'
            f'<strong>Fontes oficiais:</strong> {links}.<br>'
            f'<strong>Atualizado em {fmt_data(data_iso)}</strong> · Por <strong>Equipe Editorial Vitrine City</strong> · '
            f'<a href="/metodo-editorial.html">Como produzimos e conferimos nosso conteúdo</a>.<br>'
            f'{AVISO[secao]}</aside>')

PADRAO_ASIDE = re.compile(r'<aside class="editorial-sources[^"]*"[^>]*>.*?</aside>', re.S)

def processa_arquivo(path: Path, secao: str, dry: bool):
    html = path.read_text(encoding="utf-8", errors="ignore")
    if 'data-ficha="v1"' in html:
        return "ja_tem"
    if 'http-equiv="refresh"' in html:
        return "stub"
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    titulo = re.sub(r"\s*\|\s*Vitrine City\s*$", "", m.group(1)).strip() if m else ""
    data_iso, origem = data_revisao(html)
    if not data_iso:
        return "sem_data"
    novo_bloco = bloco(secao, path.stem, titulo, data_iso)
    if PADRAO_ASIDE.search(html):
        novo = PADRAO_ASIDE.sub(novo_bloco, html, count=1)
        acao = "substituido"
    elif "</article>" in html:
        novo = html.replace("</article>", novo_bloco + "\n</article>", 1)
        acao = "inserido"
    elif "</main>" in html:
        novo = html.replace("</main>", novo_bloco + "\n</main>", 1)
        acao = "inserido_main"
    else:
        return "sem_local"
    if not dry:
        path.write_text(novo, encoding="utf-8")
    return acao

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    relatorio = {}
    for secao in args:
        pasta = PUBLIC / secao
        cont = {}
        for f in sorted(pasta.glob("*.html")):
            if f.name == "index.html" or re.fullmatch(r"pagina-\d+\.html", f.name):
                continue
            r = processa_arquivo(f, secao, dry)
            cont[r] = cont.get(r, 0) + 1
        relatorio[secao] = cont
    print(json.dumps({"dry_run": dry, "secoes": relatorio}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
