# Resultado — 2026-12-25-republicacao-placar-final

- **Status:** `pronto` (rodada estrutural em massa 100% concluída nas 11 seções editoriais padrão + 636 trocas de fotos aplicadas e republicadas + verificação ao vivo 12/12 aprovada; aguardando QC do Ludo e conferência no Search Console)
- **Data:** 2026-12-25
- **Sessão:** `VM remota` (Linux Ubuntu 24.04 em nuvem — não é desktop local)
- **Executor:** Antigravity (equipe do Ricardo, sob comando do Ludo)

## Placar final consolidado (corrigidas × republicadas × indexadas)

> **Regra de transparência:** `Enviadas ao IndexNow` = notificação HTTP 200 de rastreamento (**NÃO equivale a indexação**). `Indexadas (Search Console)` = somente o que o Google Search Console exibir (pendente de leitura no GSC pelo Ricardo/Ludo, pois esta VM remota não possui acesso autenticado ao GSC).

| Frente / Lote | Seções cobertas | Corrigidas | Republicadas (`main` + `sitemap.xml` + Deploy Pages) | Enviadas ao IndexNow (HTTP 200) | Indexadas (Search Console) | Commit |
|---|---|---:|---:|---:|---|---|
| **Amostra estrutural (QC aprovado)** | 10 seções (1/seção) | 10 | 10 | *(já no ar)* | pendente de conferência no GSC | `9b37f40` |
| **Estrutural — Lote 1 (prioridade)** | `/fe/` (245), `/oracoes/` (263), `/receitas/` (252), `/jardinagem/` (270) | **1.030** | **1.030** | **1.030** *(0 erros)* | pendente de conferência no GSC | `78cf2b2` |
| **Estrutural — Lote 2** | `/casa-e-limpeza/` (243), `/plantas-de-casa/` (197), `/comparativos/` (244), `/guias-de-compra/` (181) | **865** | **865** | **865** *(0 erros)* | pendente de conferência no GSC | `67f49b6` |
| **Estrutural — Lote 3** | `/pesca-e-camping/` (224), `/roteiros-de-plantas/` (189), `/predadores/` (10) | **423** | **423** | **423** *(0 erros)* | pendente de conferência no GSC | `40cea18` |
| **Subtotal Estrutural Editorial** | **11 seções editoriais padrão (100%)** | **2.328** | **2.328** | **2.318** *(0 erros)* | **pendente de conferência no GSC** | — |
| **Trocas de fotos (Ipê + Pipa + Antigravity)** | `/casa-e-limpeza/` (84), `/jardinagem/` (187), `/plantas-de-casa/` (169), `/comparativos/` (135), `/guias-de-compra/` (61) + 5 índices | **636** *(+10 já adequadas; 111 pendentes com motivo)* | **636** *(+ 5 índices)* | **641** *(636 artigos + 5 índices, 0 erros)* | **pendente de conferência no GSC** | `ca60f91` |

### Inventário das 147 páginas não incluídas no script estrutural automático (com motivo exato)
- **12 páginas legadas de `/oracoes/`**, **10 de `/culinaria/`**, **11 de `/guias/`** e **3 de `/artigos/`** (total **36 páginas**): templates antigos sem `<figure>` de imagem (preservadas para não quebrar CSS legado).
- **111 páginas de `/achadinhos/`**: cards de produtos/ofertas (template diferente de artigo editorial).
- Total no repositório: `2.328 + 36 + 111 = 2.475` páginas HTML de conteúdo.

---

## Verificação ao vivo em produção (`https://vitrinecity.com`)

- **Deploy GitHub Pages (`Deploy VitrineCity`):** concluído com sucesso (`51847191660`, `success`, 31 s).
- **Sitemap:** [`app/public/sitemap.xml`](../../../app/public/sitemap.xml) válido (XML conferido, 2.788 URLs, `<lastmod>2026-12-25</lastmod>` atualizado em todas as URLs alteradas).
- **Amostra real conferida ao vivo no Chromium (12/12 aprovadas — HTTP 200, `figure img` = 460 px, 4 links internos em `.body-links`, 0 overflow, fotos novas carregadas):**
  1. `https://vitrinecity.com/casa-e-limpeza/como-limpar-a-geladeira-por-dentro-sem-estragar-a-borracha.html` — HTTP 200 · img 460 px (geladeira limpa) · 4 links corpo
  2. `https://vitrinecity.com/casa-e-limpeza/como-limpar-o-colchao-e-os-travesseiros.html` — HTTP 200 · img 460 px (cama/colchão limpo) · 4 links corpo
  3. `https://vitrinecity.com/casa-e-limpeza/como-limpar-o-ventilador-de-mesa.html` — HTTP 200 · img 460 px (ventilador doméstico branco) · 4 links corpo
  4. `https://vitrinecity.com/comparativos/bicicleta-ergometrica-ou-esteira-qual-escolher.html` — HTTP 200 · img 460 px (bicicleta ergométrica) · 4 links corpo
  5. `https://vitrinecity.com/comparativos/celular-de-tela-grande-ou-celular-compacto-qual-escolher.html` — HTTP 200 · img 460 px (smartphone) · 4 links corpo
  6. `https://vitrinecity.com/comparativos/air-fryer-ou-forno-eletrico-qual-escolher.html` — HTTP 200 · img 460 px (`/img/pool/air-fryer-e-forninho.jpg`) · 4 links corpo
  7. `https://vitrinecity.com/comparativos/mop-giratorio-ou-rodo-comum-com-balde-qual-escolher.html` — HTTP 200 · img 460 px (`/img/pool/mop-giratorio.jpg`) · 4 links corpo
  8. `https://vitrinecity.com/jardinagem/como-fazer-compostagem-domestica-sem-cheiro.html` — HTTP 200 · img 460 px (composteira) · 4 links corpo
  9. `https://vitrinecity.com/jardinagem/como-plantar-abobrinha-em-vaso-grande.html` — HTTP 200 · img 460 px (abobrinha no pé) · 4 links corpo
  10. `https://vitrinecity.com/jardinagem/como-plantar-gengibre-em-vaso-3.html` — HTTP 200 · img 460 px (gengibre fresco) · 4 links corpo
  11. `https://vitrinecity.com/plantas-de-casa/como-cuidar-da-maranta-a-planta-rezadeira.html` — HTTP 200 · img 460 px (folhagem tropical em vaso) · 4 links corpo
  12. `https://vitrinecity.com/fe/salmo-71-completo.html` — HTTP 200 · img 460 px (Bíblia aberta) · 4 links corpo

- **Prancha visual ao vivo:** [`equipe/entregas/verificacao-ao-vivo-25-12/amostra-ao-vivo-corrigidas.jpg`](../../../equipe/entregas/verificacao-ao-vivo-25-12/amostra-ao-vivo-corrigidas.jpg).

## Garantias de governança cumpridas
- **Produção nova:** mantida pausada (0 artigos novos criados nesta ordem).
- **Home simples prévia (`home-simples-previa.html`):** mantida separada; `app/public/index.html` não foi alterado (aguardando palavra do Adriano).
- **Fila pós-massa em espera (nada iniciado em paralelo):**
  1. Pilares / Páginas Grandes
  2. Paginação nos índices de seção (~24 artigos/página, `/fe/pagina-2.html`, amostra em `/fe/` primeiro para QC do Ludo)
  3. Popup de sugestão (1×/sessão, 25–30 s ou 60% scroll — o que vier por último, nunca chegada/loja/checkout/WhatsApp, amostra em 1 página de `/fe/` primeiro para QC do Ludo)

## Links e commits
- **Relatório Item 1 (Estrutural em massa):** [`2026-12-25-massa-estrutural.md`](./2026-12-25-massa-estrutural.md) · Commits `78cf2b2`, `67f49b6`, `40cea18`, `5795dcd`
- **Relatório Item 2 (Troca de fotos):** [`2026-12-25-troca-fotos.md`](./2026-12-25-troca-fotos.md) · Commits `ca60f91`, `f2c7841`
- **Scripts no repositório:** [`scripts/apply-structural-pattern.py`](../../../scripts/apply-structural-pattern.py) e [`scripts/apply-photo-swaps.py`](../../../scripts/apply-photo-swaps.py)

## Pendências
1. **Google Search Console:** conferência da coluna `Indexadas` pelo Ricardo/Ludo.
2. **111 fotos de nicho específico** listadas em `2026-12-25-troca-fotos.md` (caso o Ludo aprove ampliar o banco de fotos dedicadas para esses nichos).
3. **Aguardando QC final do Ludo** sobre este fechamento para liberar o início da fila pós-massa (começando pela paginação em `/fe/` ou pilares, conforme ordem do Ludo).
