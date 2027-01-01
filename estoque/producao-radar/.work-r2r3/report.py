#!/usr/bin/env python3
"""Monta lotes-r2-r3-relatorio.md a partir da auditoria final."""
import json, os

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
OUT = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/lotes-r2-r3-relatorio.md"
audit = json.load(open(f"{W}/audit.json", encoding="utf-8"))
D = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
ordem_by_slug = {s["slug"]: s["ordem"] for s in D["selecao"]}
EXTRA_ORDEM = {"mensagem-de-deus-quando-estamos-triste": 175, "mensagem-de-deus-repreendendo-todo-mal": 176,
 "milagre-transformacao-da-agua-em-vinho": 177, "oracao-milagrosa-menino-jesus-de-praga": 178,
 "oracao-poderosa-por-um-milagre-urgente": 179, "oracao-forte-nosso-senhor-jesus-cristo": 180,
 "promessa-de-deus-para-vida-sentimental": 182}
ordem_by_slug.update(EXTRA_ORDEM)

def tabela(lote):
    linhas = [f"| # fila | Slug | API | Palavras | Links |", "|---:|---|---|---:|---:|"]
    for r in audit[lote]["rows"]:
        linhas.append(f"| {ordem_by_slug.get(r['slug'], '—')} | {r['slug']} | {r['api']} | {r['palavras']} | {r['links']} |")
    return "\n".join(linhas)

pul = "\n".join(f"| {p['ordem']} | {p['termo']} | {p['motivo']} |" for p in
                sorted(D["pulados"], key=lambda x: x["ordem"]))

rel = f"""# Lotes R2 e R3 do Radar — Relatório de produção (STAGED)

**Data:** 2027-01-01 · **Status: STAGED — nada publicado, nenhum push, nenhum IndexNow.**
**Pastas:** `producao-radar/lote-r2-fe/` (50 textos) e `producao-radar/lote-r3-fe/` (50 textos).
**Cluster de todos:** "Jesus, Deus e fé (geral)" (nicho fé da fila do Radar).

## Resumo executivo

- **100 textos produzidos: 50 DeepSeek + 50 OpenAI (gpt-4.1)** — 25 de cada API por lote, pela rota dos helpers `custom.deploy/bin/chat.py` e `custom.openai/bin/chat.py`, com o prompt v2 de autoridade tópica adaptado pra página nova, no formato do lote R1 (frontmatter `title`, `meta_description`, `slug`, `cluster`, `api`).
- **Palavras no corpo:** R2 — mín 1.043 · mediana 1.283 · máx 1.847 | R3 — mín 1.054 · mediana 1.275 · máx 1.826. Todos acima do mínimo de ~850.
- **Links internos:** R2 — 10 a 15 (mediana 14) | R3 — 11 a 15 (mediana 14). **100% das URLs conferidas contra o sitemap ao vivo** (4.929 URLs baixadas na produção) — zero link inventado no resultado final.
- **Auditoria final em disco: 100/100 arquivos aprovados** — frontmatter completo, slug único, resposta direta/acolhida no 1º parágrafo, seção "Perguntas que as pessoas também fazem", seção "Leia também", zero `[SEM DADO]`, zero slug presente no sitemap ou no estoque de 980 textos livres da varredura, e **coerência temática (título + abertura × frase da busca) conferida arquivo a arquivo**.
- **Composição dos lotes:** fatia original da fila = ordens 51–174 (R2: 51–114, R3: 115–174), com 2 trocas por ruído (ordem 152 → 154; ordem 168 → 155) e 8 substituições por colisão com o lote R1 (ordens 175–180 e 182) — detalhado nas exceções.

## Temas pulados na seleção (ruído da colheita)

| # fila | Termo | Motivo |
|---:|---|---|
{pul}
| 181 | promessa de deus lea mendonça playback | busca de playback de música (detectado na revisão dos substitutos; trocado pela ordem 182) |

Além desses, 156/163/169/172 foram marcados pela guarda genérica (jejum de exame/saúde e letra de música) e ficaram fora do corte — seguem na fila pros lotes futuros, onde os jejuns bíblicos (Daniel/Ester) já foram aproveitados aqui como ordens 154/155.

## Exceções e correções durante a produção

1. **Saídas vazias do DeepSeek (9 textos):** na primeira rodada, 9 chamadas do DeepSeek voltaram vazias/curtas e a chamada de expansão recusou ("rascunho vazio"). Correção: retry da chamada principal (até 3×, aceitando a primeira saída ≥600 palavras) — os 9 foram regenerados com sucesso, sem troca de API.
2. **Links inventados quase-certos (2 textos):** a API trocou 1 letra de URL real em 2 textos (`oracao-para-quem-viajar-a-trabalho` e `o-silencio-e-a-escuta-deus`). Os dois foram corrigidos deterministicamente pras URLs reais do sitemap (`oracao-para-quem-vai-viajar-a-trabalho.html` e `o-silencio-e-a-escuta-de-deus.html`) e revalidados.
3. **Limpeza do /tmp no meio da operação:** o diretório de trabalho temporário foi apagado pela VM durante as correções, matando o processo de fix. Recuperação: scripts e seleção reconstruídos sob `producao-radar/.work-r2r3/` (a seleção original foi refeita ordem a ordem a partir do registro da primeira rodada); os 91 textos já salvos no workspace foram reaproveitados pela lógica de retomada — nenhum texto se perdeu.
4. **Bug na escolha de links candidatos:** a função de candidatos retornava poucas URLs pros temas de vocabulário raro (só 1 candidata pra `fe-na-vitoria...`), o que travava o complemento de links. Corrigida pra completar sempre 14 candidatas; 17 arquivos foram completados até 12 links na passagem final.
5. **Normalização estrutural:** 24 arquivos passaram por normalização — títulos de seção canonizados ("Leia Também" → "Leia também"), **23 blocos de FAQ gerados via API e inseridos** onde a geração principal não os incluiu, e equilíbrio de links (deslinkar excedentes mantendo o texto-âncora / completar no "Leia também").
6. **⚠️ Colisão com o lote R1 (frente paralela):** o lote R1 cresceu durante esta produção (de 25 pra 51 arquivos) e o agente dele gerou páginas com slugs que também estavam na minha fatia. Dos 16 casos detectados ao longo do caminho, **7 foram resolvidos aqui**: retirei minhas versões do R2 (movidas pra `.work-r2r3/descartados-colisao-r1/`, nada apagado) e gerei os substitutos das ordens 175–180/182. **Restam 9 slugs presentes nos dois lotes** (versões completas dos dois lados — a escolha da versão é do QC antes de publicar):

| Slug em R1 e R2 | Palavras R1 | Palavras R2 |
|---|---:|---:|
| a-promessa-de-deus-tarda-mas-nao-falha | 1.327 | 1.233 |
| deus-uniu-as-nossas-vidas-de-uma-vez | 1.225 | 1.443 |
| e-promessa-de-deus-o-fogo-vai-descer | 1.327 | 1.476 |
| fe-do-tamanho-de-um-grao-de-mostarda | 1.245 | 1.498 |
| mensagem-de-deus-me-livre-de-todo-mal | 1.120 | 1.280 |
| mensagem-de-deus-que-tudo-vai-dar-certo | 1.000 | 1.339 |
| mensagem-de-deus-sabe-de-todas-as-coisas | 1.280 | 1.470 |
| promessa-de-deus-a-abraao-isaque-e-jaco | 1.052 | 1.517 |
| promessa-de-deus-a-davi-sobre-o-trono | 1.211 | 1.479 |

7. **Desvio de tema em 8 textos (detectado na conferência visual de amostra + varredura de coerência):** em 8 arquivos a API escreveu sobre o tema de um link candidato (ex.: Salmo 46, "O silêncio e a escuta de Deus", oração do viajante) ou uma página genérica de fé, em vez da busca do slug. Os 8 foram **regenerados com prompt reforçado** ("o tema é exatamente a busca; links são só navegação") e **portão de coerência** (título/abertura × palavras da busca) — todos aprovaram com coerência máxima já na 1ª tentativa: `fe-do-tamanho-de-um-grao-de-mostarda`, `mensagem-de-deus-sabe-de-todas-as-coisas`, `como-orar-segundo-a-vontade-de-deus`, `deus-revela-o-oculto-e-o-escondido`, `fe-acreditar-que-tudo-vai-dar-certo`, `mensagem-de-deus-ja-deu-tudo-certo`, `mensagem-de-deus-vai-dar-tudo-certo`, `promessa-de-deus-a-davi-sobre-jesus`. A varredura de coerência final nos 100 arquivos: **0 desvios**. (No meio dessa etapa o serviço reiniciou e matou o processo de regeneração no último arquivo; ele foi refeito isoladamente e aprovado.)

## Lote R2 — 50 textos (`lote-r2-fe/`)

DeepSeek: {audit['R2']['deepseek']} · OpenAI: {audit['R2']['openai']} · Palavras: mín {audit['R2']['palavras']['min']} / mediana {audit['R2']['palavras']['mediana']} / máx {audit['R2']['palavras']['max']} · Links: {audit['R2']['links']['min']}–{audit['R2']['links']['max']}

{tabela('R2')}

## Lote R3 — 50 textos (`lote-r3-fe/`)

DeepSeek: {audit['R3']['deepseek']} · OpenAI: {audit['R3']['openai']} · Palavras: mín {audit['R3']['palavras']['min']} / mediana {audit['R3']['palavras']['mediana']} / máx {audit['R3']['palavras']['max']} · Links: {audit['R3']['links']['min']}–{audit['R3']['links']['max']}

{tabela('R3')}

## Arquivos de trabalho

- Scripts, prompts, logs e auditoria: `producao-radar/.work-r2r3/` (`prep.py`, `build_gen.py`, `normalize.py`, `final_fix.py`, `topup.py`, `audit.py`, `audit.json`, `selecao.json`, `gen.log`).
- Versões retiradas por colisão com o R1 (7 textos + 1 playback): `producao-radar/.work-r2r3/descartados-colisao-r1/`.
- **Nada foi publicado.** Os lotes aguardam QC do Ludo + simulador, e a deduplicação dos 9 slugs acima contra o lote R1.
"""
open(OUT, "w", encoding="utf-8").write(rel)
print("relatório escrito:", OUT, f"({len(rel)} chars)")
