# Resultado — 2026-12-25-massa-estrutural

- **Status:** `pronto`
- **Data:** 2026-12-25
- **Sessão:** `VM remota` (Linux Ubuntu 24.04 em nuvem — não é desktop local)
- **Executor:** Antigravity (equipe do Ricardo, sob comando do Ludo)

## O que foi feito
1. Criado no repositório o script idempotente [`scripts/apply-structural-pattern.py`](../../../scripts/apply-structural-pattern.py) aplicando exatamente o padrão aprovado pelo Ludo no QC da amostra:
   - `figure img` com `max-height: 460px` (desktop) / `320px` (mobile `≤560px`) + `object-fit: cover; object-position: center;`
   - Bloco contextual `.body-links` dentro de `</article>` com 3 links da mesma categoria (todos validados em disco) + link direto para o índice da seção (`/{secao}/`).
   - Atualização de `<lastmod>2026-12-25</lastmod>` no [`app/public/sitemap.xml`](../../../app/public/sitemap.xml) para cada URL alterada.
2. Executada a rodada estrutural em massa em **3 lotes sequenciais por seção**, começando por `/fe/`, `/oracoes/`, `/receitas/` e `/jardinagem/` conforme decisão do Ludo (sem travar no GSC), com **commit + push + reenvio IndexNow por lote**.
3. As 3 URLs que tiveram erro transitório de rede durante o disparo em rajada (`oracao-da-manha-para-comecar-bem-o-dia-criacao-declarada.html`, `como-limpar-o-box-do-banheiro-2.html`, `como-limpar-o-banheiro-completo-do-vaso-ao-box.html`) foram revalidadas (HTTP 200) e enviadas com sucesso ao IndexNow (`HTTP 200`, 0 erros).
4. Verificadas 12 URLs representativas da fila de auditoria (1 por seção + `significado-das-cores-no-ano-novo.html`): 12/12 com `max-height:460px;object-fit:cover`, bloco `.body-links` com 4 links internos válidos.

## Placar por lote (corrigidas × republicadas × indexadas)

> **Regra de medição:** `IndexNow` = notificação de rastreamento (NÃO equivale a indexação). `Indexadas` = somente o que o Google Search Console exibir (pendente de leitura no GSC pelo Ricardo/Ludo).

| Lote | Seções | Corrigidas (novas + amostra) | Republicadas (`main` + `sitemap.xml`) | Enviadas IndexNow (HTTP 200) | Indexadas (Search Console) | Commit |
|---|---|---:|---:|---:|---|---|
| **Amostra prévia** | 10 seções (1/seção) | 10 | 10 | *(já no ar)* | pendente de conferência no GSC | `9b37f40` |
| **Lote 1 (prioridade)** | `/fe/` (245), `/oracoes/` (263), `/receitas/` (252), `/jardinagem/` (270) | **1.030** *(+4 amostra = 1.034)* | **1.030** | **1.030** *(1.029 + 1 retry)* | pendente de conferência no GSC | `78cf2b2` |
| **Lote 2** | `/casa-e-limpeza/` (243), `/plantas-de-casa/` (197), `/comparativos/` (244), `/guias-de-compra/` (181) | **865** *(+4 amostra = 869)* | **865** | **865** *(863 + 2 retry)* | pendente de conferência no GSC | `67f49b6` |
| **Lote 3** | `/pesca-e-camping/` (224), `/roteiros-de-plantas/` (189), `/predadores/` (10) | **423** *(+2 amostra = 425)* | **423** | **423** | pendente de conferência no GSC | `40cea18` |
| **TOTAL EDITORIAL** | **11 seções** | **2.328** *(2.318 massa + 10 amostra)* | **2.328** | **2.318** *(0 erros)* | **pendente de conferência no GSC** | — |

### Páginas fora do padrão editorial (não alteradas automaticamente — com motivo)
- **12 páginas legadas em `/oracoes/`** (`oracao-antes-de-dormir.html`, `oracao-ao-acordar.html`, `oracao-de-gratidao.html`, `oracao-pela-familia.html`, `oracao-pelo-casamento.html`, `oracao-pelos-filhos.html`, `oracao-por-ansiedade-e-paz-interior.html`, `oracao-por-cura-e-saude.html`, `oracao-por-emprego-e-portas-abertas.html`, `oracao-por-luto-e-saudade.html`, `oracao-por-protecao-do-lar.html`, `oracao-por-quem-esta-no-hospital.html`): template antigo só de texto, sem `<figure>` de imagem.
- **`/achadinhos/` (111), `/culinaria/` (10), `/guias/` (11), `/artigos/` (3):** templates distintos (cards de produto / guias antigos), preservados sem risco de quebra.

## Links e commits
- **Script no repositório:** [`scripts/apply-structural-pattern.py`](../../../scripts/apply-structural-pattern.py)
- **Commits dos lotes:** `78cf2b2` (Lote 1), `67f49b6` (Lote 2), `40cea18` (Lote 3).

## Pendências
- Conferência da coluna `indexadas` no Google Search Console pelo Ricardo/Ludo (esta VM remota não possui acesso autenticado ao GSC).
- Prosseguindo imediatamente para o **Item 2 (troca de fotos)**.
