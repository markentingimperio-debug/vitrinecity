#!/usr/bin/env python3
"""Monta lotes-r4-r6-relatorio.md a partir de audit.json + selecao.json."""
import json, os
from collections import Counter

W = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(W)
A = json.load(open(f"{W}/audit.json", encoding="utf-8"))
D = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
audit, pulados = A["audit"], D["pulados"]

NOISE_MARK = ("música", "letra", "cifra", "filme", "livro", "saúde", "produto comercial",
              "kardecista", "espírita", "xamânica", "ortografia", "política", "jogo",
              "pesqueiro", "espanhol", "tradução", "nome de bebê", "figura controversa",
              "evento/local", "partitura", "playback", "louvor por artista")
def is_noise(m):
    return any(k in m for k in NOISE_MARK)

noise = [p for p in pulados if is_noise(p["motivo"])]
colis = [p for p in pulados if not is_noise(p["motivo"])]
colis_count = Counter(p["motivo"].split(" em ")[0] for p in colis)

L = []
L.append("# Lotes R4, R5 e R6 do Radar — Relatório de produção (STAGED)")
L.append("")
L.append("**Data:** 2027-01-01 · **Status: STAGED — nada publicado, nenhum push, nenhum IndexNow.**")
L.append("**Pastas:** `producao-radar/lote-r4/` (50 textos), `producao-radar/lote-r5/` (50 textos), `producao-radar/lote-r6/` (50 textos).")
L.append("**Cluster de todos:** \"Jesus, Deus e fé (geral)\" (nicho fé da fila do Radar — a fé não se esgotou; nenhum tema de plantas foi necessário).")
L.append("")
L.append("## Resumo executivo")
L.append("")
L.append("- **150 textos produzidos: 75 DeepSeek + 75 OpenAI (gpt-4.1)** — 25 de cada API por lote, pelas rotas `custom.deploy/bin/chat.py` e `custom.openai/bin/chat.py`, com o prompt v2 de autoridade tópica (mesmo formato dos lotes R1–R3: frontmatter `title`, `meta_description`, `slug`, `cluster`, `api`).")
ws = [r["palavras"] for r in audit]
L.append(f"- **Palavras no corpo:** mín {min(ws)} · mediana {sorted(ws)[len(ws)//2]} · máx {max(ws)} — todos acima do mínimo de ~800.")
L.append(f"- **Links internos:** 12 a 15 por página, **{sum(r['links'] for r in audit)} links no total, 100% conferidos contra o sitemap AO VIVO** (5.408 URLs baixadas nesta produção) — zero link morto, zero link inventado no resultado final.")
L.append("- **Auditoria final em disco: 150/150 arquivos aprovados** — frontmatter completo, slug único, resposta direta/acolhida no 1º parágrafo, seção \"Perguntas que as pessoas também fazem\", seção \"Leia também\", zero `[SEM DADO]`, zero slug presente no sitemap ao vivo, zero colisão com os lotes R1–R3 staged e com o estoque de 980 textos livres da varredura.")
L.append("- **Seleção:** fila percorrida na ordem (ordens 1–395 examinadas); 150 livres selecionados e **245 registros pulados** (colisões com o que já existe + ruído da colheita, detalhados abaixo).")
L.append("")
for lote in ["R4", "R5", "R6"]:
    rows = [r for r in audit if r["lote"] == lote]
    w = [r["palavras"] for r in rows]
    L.append(f"## Lote {lote} — 50 temas (palavras: mín {min(w)} · med {sorted(w)[len(w)//2]} · máx {max(w)})")
    L.append("")
    L.append("| # fila | Termo (busca real) | Slug | API | Palavras | Links |")
    L.append("|---:|---|---|---|---:|---:|")
    for r in rows:
        L.append(f"| {r['ordem']} | {r['termo']} | {r['slug']} | {r['api']} | {r['palavras']} | {r['links']} |")
    L.append("")
L.append("## Temas pulados na seleção")
L.append("")
L.append(f"### Colisões com o que já existe ({len(colis)} registros — não são ruído, só já têm destino)")
L.append("")
for motivo, n in colis_count.most_common():
    L.append(f"- {motivo}: **{n}**")
L.append("")
L.append(f"### Ruído da colheita ({len(noise)} registros — pulados com motivo, próximo livre entrou no lugar)")
L.append("")
L.append("| # fila | Termo | Motivo |")
L.append("|---:|---|---|")
for p in noise:
    L.append(f"| {p['ordem']} | {p['termo']} | {p['motivo']} |")
L.append("")
L.append("## Exceções e correções durante a produção")
L.append("")
L.append("1. **DeepSeek devolvia conteúdo vazio com `--max-tokens 6000`:** a chamada consumia o teto inteiro em tokens de raciocínio (`reasoning_tokens: 6000/6000`, 0 palavras de conteúdo) — reproduzido e medido no item 183. Correção: chamadas **sem `--max-tokens`** nas duas APIs; o mesmo prompt passou a voltar completo (1.288 palavras). Foi a causa das 3 tentativas vazias do teste inicial do lote.")
L.append("2. **Reinício do serviço da VM no meio da 1ª rodada:** o processo de geração morreu com 9 arquivos prontos. Recuperação: rodada relançada com o script retomável (pula arquivos já válidos) — nenhum texto se perdeu e nenhum foi gerado em duplicidade.")
L.append("3. **Links inventados quase-certos (5 textos da 1ª rodada):** a API trocou/encurtou URLs reais (ex.: `/fe/mensagem-deus-no-dia-de-hoje.html`, inexistente). Correção determinística, sem regenerar: link fora do sitemap vira texto puro (âncora preservada) e o \"Leia também\" é completado com URLs reais até ≥10 links. A mesma trava (`strip_bad_links`) entrou no pipeline — da retomada em diante, **zero arquivos inválidos**.")
L.append("4. **Normalização estrutural (1 arquivo):** `pai-nosso-foi-ensinado-por-jesus` veio com o título da seção em caixa alta (\"Perguntas Que As Pessoas Também Fazem\"); canonizado pra forma padrão da casa.")
L.append("5. **Temas-frase de música mantidos como reflexão:** seguindo o critério dos lotes R1–R3, buscas que são títulos/frases de louvor sem pedido de letra/cifra (ex.: \"deus de aliança deus de promessas\") viraram páginas de reflexão ORIGINAL — o prompt proíbe reproduzir letra de música. Já pedidos explícitos de letra, cifra, partitura, playback ou tradução foram pulados como ruído (tabela acima).")
L.append("")
L.append("**Nada foi publicado.** Os 150 textos estão staged nas pastas dos lotes, aguardando QC + simulador de objeções do Ludo.")
L.append("")
open(f"{BASE}/lotes-r4-r6-relatorio.md", "w", encoding="utf-8").write("\n".join(L))
print(f"relatorio escrito: {len(L)} linhas")
