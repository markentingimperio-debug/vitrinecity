# Otimização SEO e AdSense — Vitrine City (P0, P1 e P2)

- **Sessão:** VM remota (Linux Ubuntu 24.04 em nuvem)
- **Data:** 2026-12-29
- **Status:** `pronto` (aguardando QC final do Ludo e conferência de indexação no GSC)
- **Limites permanentes respeitados:** nenhuma página válida/indexada/com impressões ou cliques foi apagada; sem alteração de preços; sem spam; sem publicação em redes sociais; sem movimentação financeira; sem senhas/chaves/dados pessoais nos arquivos.

---

## O que foi feito

### Lote P0 — Correções críticas (HTML, links mortos/vazados, home/busca + perfis/empresas)
1. **`/loja` e `/cidade` corrigidos de `application/octet-stream` para `text/html; charset=utf-8`:**
   - Causa raiz: existiam dois arquivos sem extensão (`app/public/loja` e `app/public/cidade`) criados no commit `b2bbc4b9` que sobrepunham `loja.html` e `cidade.html` no GitHub Pages (e faziam o navegador baixar o arquivo). Além disso, em `app/public/loja`, o bloco `<section class="conteudo-extra">` havia sido inserido dentro de uma template string JS.
   - Correção: o conteúdo editorial e os canonicals foram mesclados corretamente em `app/public/loja.html` e `app/public/cidade.html` com CSS adequado, e os dois arquivos sem extensão foram removidos via `git rm`.
2. **Eliminação de links mortos e vazados em todo o HTML público (`scripts/fix-p0-links.py`):**
   - **324 URLs vazadas de preview sandbox (`https://muse.ai/s/loja-agrotecnica-...`)** substituídas pela página oficial `/loja-agrotecnica.html` (e URL canônica em JSON-LD).
   - **71 links internos quebrados/vazados** corrigidos (incluindo `/plantas-e-jardinagem` → `/jardinagem/`, `/conteudo#oracoes-f4` → `/oracoes/`, `/loja/official_agrotecnica/agrotecnica` → `/loja-agrotecnica.html`, `/servicos-digitais.html` → `/solucoes.html`, links legados de `/musicas`, `/cinema`, `/jogos`, `/ofertas/...`, `/city`, `/stores`, e remoção de vazamentos `/admin-logistica.html` e `/admin-entregas.html` em página pública).
   - **7 cards de vídeo inexistentes** em `/perfis/` removidos para zerar 404 internos.
   - Corrigida tag `<option>` malformada em `app/public/pesquisar.html`.
   - Criados `app/public/favicon.svg` (zerou 12 referências 404), `app/public/perfis/index.html` (redirect canônico para `/perfis.html`, zerando 404 em `/perfis/`) e `app/public/stories/index.html` (205 Web Stories indexados, zerando 404 em `/stories/`).
   - Auditoria pós-P0: **0 links internos mortos** (excluindo endpoints `/api/*`) e **0 URLs vazadas** em todo o HTML público.
3. **Home e Busca conectadas a Perfis Sociais e Para Empresas (`scripts/build-search-index.py`, `app/public/index.html`, `app/public/buscar.html`):**
   - Criado índice estático leve `app/public/search-index.json` (**2.420 entradas**: hubs institucionais, **88 entradas de Perfis Sociais**, **7 entradas de Empresas/Lojas**, e **2.309 artigos editoriais**).
   - Home (`app/public/index.html`): adicionados cards grandes e acessíveis para **Perfis sociais** (`/perfis.html`) e **Para empresas** (`/para-empresas.html`), atalhos no rodapé, chips rápidos de busca (`Perfis sociais`, `Para empresas`), `action="/buscar.html"` e carregamento sob demanda de `/search-index.json`.
   - Busca (`app/public/buscar.html`): reestruturada para operar 100% no GitHub Pages estático com `/search-index.json` (antes quebrava em `/api/search` 404), agrupando resultados em *Empresas, Lojas e Cidade*, *Perfis Sociais* e *Artigos, Orações, Receitas e Guias*.

---

### Lote P1 — Regeneração automática dos 6 feeds RSS com gate de qualidade e GUID estável
1. **Gerador determinístico (`scripts/generate-rss-feeds.py`):**
   - Regenera os **6 feeds oficiais**:
     - `feed.xml` (30 itens, balanceado entre 9 seções)
     - `feed-fe-oracoes.xml` (25 itens)
     - `feed-receitas.xml` (22 itens)
     - `feed-jardinagem-plantas.xml` (25 itens)
     - `feed-casa-limpeza.xml` (25 itens)
     - `feed-guias-comparativos.xml` (25 itens)
   - **Gate de qualidade:** exclui páginas `noindex`, redirect stubs, artigos curtos (<650 palavras), título/meta inválidos ou imagem ausente/quebrada (290/2.249 artigos elegíveis após P2).
   - **GUID estável:** `<guid isPermaLink="true">` sempre igual à URL canônica; determinismo comprovado (hashes MD5 idênticos em execuções consecutivas).
   - **Conformidade RSS 2.0 / Media RSS / Atom:** adicionado atributo obrigatório `length` em todos os `<enclosure>`, `atom:link rel="self"`, `<media:content>` e auto-descoberta `<link rel="alternate" type="application/rss+xml">` em `index.html` e nos índices de seção.
2. **Automação no CI (`.github/workflows/pages.yml`):**
   - Adicionado passo `Regenerate RSS feeds and static search index` executando `python3 scripts/generate-rss-feeds.py` e `python3 scripts/build-search-index.py` automaticamente antes de todo deploy do GitHub Pages.

---

### Lote P2 — Paginação de índices, dimensões de imagens, E-E-A-T/schema, title/meta únicos e sitemap limpo
1. **Paginação dos 13 índices de seção (`scripts/paginate-section-indexes.py`):**
   - **13 índices atualizados + 90 páginas paginadas criadas** (24 artigos por página, padrão `/<secao>/pagina-2.html`...):
     - `/fe/` (14 páginas · 333 artigos), `/jardinagem/` (11 · 259), `/oracoes/` (10 · 226), `/casa-e-limpeza/` (10 · 228), `/comparativos/` (10 · 228), `/guias-de-compra/` (9 · 194), `/pesca-e-camping/` (9 · 215), `/plantas-de-casa/` (8 · 186), `/receitas/` (8 · 181), `/roteiros-de-plantas/` (8 · 173), `/sonhos/` (3 · 54), `/beneficios/` (2 · 28), `/bem-estar/` (1 · 4).
   - Botões grandes `← Anterior` / `Próxima →` (`min-height: 56px`), números de página, `<link rel="prev">` / `<link rel="next">`, canonical próprio, `<title>` e `<meta description>` únicos por página, `CollectionPage` + `BreadcrumbList` JSON-LD e `width="400" height="260"` nos cards.
2. **Dimensões explícitas de imagens + E-E-A-T (autor/data/fontes/schema) + Title/Meta únicos (`scripts/optimize-seo-p2.py`):**
   - **19.759 tags `<img>` em 3.826 arquivos** receberam `width` e `height` explícitos (dimensões reais lidas via `PIL` para fotos locais; `1200×800` para hero `<figure>`, `400×260` para cards), `decoding="async"` e `fetchpriority="high"` na primeira imagem hero (sem `loading="lazy"` na hero para melhor LCP).
   - **2.309 artigos editoriais** enriquecidos com:
     - JSON-LD `Article` completo (`author`: `Equipe Editorial Vitrine City`, `publisher`: `Vitrine City`, `datePublished`, `dateModified`).
     - Byline visível `.editorial-meta` logo após `<h1>` com autor, data formatada e link da seção.
     - Bloco `.editorial-sources` ao final do artigo com transparência editorial e referências específicas da categoria (sem spam).
   - **322 meta descriptions** ausentes ou fora de 50–170 caracteres normalizadas; **28 `<title>` duplicados** e **33 `<meta description>` duplicadas** desambiguados em todo o site público.
3. **Sitemap limpo e validado (`scripts/clean-sitemap.py`):**
   - Preservadas **100% das 4.505 URLs válidas anteriores** (0 URLs válidas removidas) + adicionadas **97 URLs válidas** (90 páginas paginadas + 7 hubs públicos), totalizando **4.602 URLs únicas**, **0 404**, **0 noindex**, **0 duplicatas**, XML válido.

### Gate de qualidade pós-P2 (4.668 páginas HTML indexáveis)
| Métrica | Antes | Depois |
|---|---|---|
| `/loja` e `/cidade` retornando `application/octet-stream` | 2 | **0** (`text/html; charset=utf-8`) |
| Links vazados (`muse.ai` + `/admin-*` em público) | 326 | **0** |
| Links internos mortos em HTML público (excl. `/api/*`) | 38 alvos únicos | **0** |
| Imagens `<img>` sem `width`/`height` | 19.759 | **0** |
| Artigos sem `author`/`datePublished`/`dateModified` no schema | 2.296 | **0** |
| JSON-LD quebrado em artigos | 0 | **0** |
| Grupos de `<title>` duplicado (site inteiro) | 14 (42 págs.) | **0** |
| Grupos de `<meta description>` duplicada (site inteiro) | 16 (47 págs.) | **0** |
| Páginas sem `<meta description>` ou fora de 50–170 chars | 323 | **0** |
| Feeds RSS com regeneração automática no CI + `enclosure length` | 0/6 | **6/6** |
| Índices de seção paginados (24 itens/pág.) | 0/13 | **13/13** (+90 páginas) |

---

## Links e commits

- **Commit P0:** `7bd9e286` — `fix(p0): corrige /loja e /cidade para HTML, elimina links mortos/vazados e conecta home/busca a perfis e empresas` (deploy GitHub Actions run `52594908245` — `success` em 28s)
- **Commit P1:** `0180f949` — `feat(p1): automatiza regeneracao dos 6 feeds RSS com gate de qualidade e GUID estavel` (deploy GitHub Actions run `52595230449` — `success` em 27s)
- **Commit P2:** `4015cf5d` — `feat(p2): paginacao de 13 indices, dimensoes em 19.759 imgs, autor/data/fontes/schema, title/meta unicos e sitemap limpo` (deploy GitHub Actions run `52595839221` — `success` em 25s)

### Verificação live executada em `https://vitrinecity.com` (após deploy `52595839221`)
- **P0 live (HTTP + Chromium headless):**
  - `https://vitrinecity.com/loja` → `HTTP 200`, `text/html; charset=utf-8`, `H1="Peça pelo VC Entregas."`
  - `https://vitrinecity.com/cidade` → `HTTP 200`, `text/html; charset=utf-8`, `H1="Explore as ruas"`
  - `https://vitrinecity.com/` → `HTTP 200`, cards `/perfis.html` e `/para-empresas.html` presentes, busca live retornou `10` itens para `"perfis"` (1º `/perfis.html`) e `7` itens para `"empresas"` (1º `/para-empresas.html`)
  - `https://vitrinecity.com/buscar.html?q=frei+gilson` → `HTTP 200`, card do perfil renderizado live via `/search-index.json` (`2.420` entradas)
  - `https://vitrinecity.com/perfis/` → `HTTP 200` (antes `404`), `https://vitrinecity.com/stories/` → `HTTP 200`, `https://vitrinecity.com/favicon.svg` → `HTTP 200` (`image/svg+xml`)
- **P1 live (6 feeds RSS):**
  - `https://vitrinecity.com/feed.xml` → `HTTP 200`, `30` itens, `30` GUIDs únicos, `enclosure length` OK
  - `https://vitrinecity.com/feed-fe-oracoes.xml` → `HTTP 200`, `25` itens, `25` GUIDs únicos, `enclosure length` OK
  - `https://vitrinecity.com/feed-receitas.xml` → `HTTP 200`, `22` itens, `22` GUIDs únicos, `enclosure length` OK
  - `https://vitrinecity.com/feed-jardinagem-plantas.xml` → `HTTP 200`, `25` itens, `25` GUIDs únicos, `enclosure length` OK
  - `https://vitrinecity.com/feed-casa-limpeza.xml` → `HTTP 200`, `25` itens, `25` GUIDs únicos, `enclosure length` OK
  - `https://vitrinecity.com/feed-guias-comparativos.xml` → `HTTP 200`, `25` itens, `25` GUIDs únicos, `enclosure length` OK
- **P2 live (paginação, artigos e sitemap):**
  - `https://vitrinecity.com/fe/` (`24` cards), `https://vitrinecity.com/fe/pagina-2.html` (`24` cards), `https://vitrinecity.com/fe/pagina-14.html` (`21` cards), `https://vitrinecity.com/receitas/pagina-2.html`, `https://vitrinecity.com/jardinagem/pagina-2.html`, `https://vitrinecity.com/oracoes/pagina-2.html` → todos `HTTP 200`, `pager=True`, `rel="prev"/"next"` OK, `<title>` único.
  - Amostra live de artigos (`/fe/significado-das-cores-no-ano-novo.html`, `/receitas/brigadeiro-de-colher-no-ponto-certo.html`, `/jardinagem/como-plantar-cebolinha-em-vaso.html`, `/casa-e-limpeza/como-fazer-a-faxina-de-fim-de-ano-sem-se-cansar-demais.html`) → `HTTP 200`, 100% das `<img>` com `width`/`height`, `.editorial-meta`, `.editorial-sources` e JSON-LD `author`/`publisher`/`dateModified` presentes.
  - `https://vitrinecity.com/sitemap.xml` → `HTTP 200`, `4.602` URLs únicas, XML válido.
- **Envio ao IndexNow (separado de indexação no GSC):**
  - `110/110` URLs prioritárias (home, `/loja`, `/cidade`, `/buscar.html`, `/perfis.html`, `/para-empresas.html`, `/stories/`, 13 índices e 90 páginas paginadas) aceitas com `HTTP 200` (`0` erros).

---

## Pendências

1. **QC final do Ludo:** revisar amostra visual de `/loja`, `/cidade`, home/busca (`perfis`/`empresas`), índices paginados (`/fe/`, `/fe/pagina-2.html`), byline/fontes nos artigos e os 6 feeds RSS.
2. **Conferência de indexação no Google Search Console (GSC):** pendente de leitura no GSC pelo Ludo (envio ao IndexNow não equivale a indexação no Google).
3. **Profundidade editorial de artigos legados (<800 palavras):** no teste amostral com `equipe/qc-fiscal-pagina.py`, todos os critérios técnicos (meta, título, H1, schema, canonical, imagens, links internos) passaram; artigos legados abaixo de 800 palavras continuam na frente editorial própria (não foi injetado texto artificial/spam).
4. **Stub legado `loja/centro-educacional` (referenciado no commit `c34edc95`):** agora destravado após a remoção do arquivo sem extensão `app/public/loja`; aguardando confirmação do Ludo caso deseje criar a pasta `app/public/loja/` com o redirect stub.
