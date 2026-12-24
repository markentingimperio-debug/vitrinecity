# Resultado — 2026-12-24-qa-paginas-novas

- **Status:** `pronto` (QA visual concluído com defeitos graves encontrados e catalogados para correção)
- **Data:** 2026-12-24
- **Executor:** Antigravity (equipe do Ricardo, sob comando do Ludo)

## Resumo executivo
- **Total de páginas novas publicadas em 24/12 (lotes IH a IP):** **80 artigos** em 7 categorias.
- **Conferência automatizada (HTTP, integridade de links internos e HTML):** **80 / 80 páginas** (100%).
- **Conferência VISUAL real em produção (`https://vitrinecity.com`, Chromium):** **46 páginas de artigos** (mínimo de 4 por categoria; 10/10 em `/comparativos/` e `/pesca-e-camping/`) + **página inicial (`/`)** + **`/loja`** (desktop e mobile 390px) = **48 páginas inspecionadas visualmente**.
- **Pontos aprovados:** todas as 80 páginas abrem com HTTP 200, texto legível, layout sem quebra nem overflow horizontal, e **0 links internos quebrados** (breadcrumbs, cabeçalho, rodapé e 6 cards relacionados por página apontam para URLs válidas).
- **Achados críticos do QA visual:**
  1. **Fotos trocadas (defeito grave)** em 5 das 7 categorias (pior em `/comparativos/` e `/pesca-e-camping/`, além de `/casa-e-limpeza/`, `/jardinagem/` e `/plantas-de-casa/`).
  2. **Fotos verticais (retrato 1200×1800 a 1200×2469) sem limitação de altura:** em várias páginas, a primeira dobra mostra apenas fundo preto, parede lisa ou topo da cabeça de uma pessoa, empurrando o assunto real da foto e todo o texto para muito abaixo da dobra.
  3. **Links internos no corpo do `<article>` ausentes em 76 das 80 páginas:** apenas 4 artigos de `/comparativos/` têm links internos no corpo do texto; os outros 76 têm links internos somente no breadcrumb e nos 6 cards de relacionados no rodapé.

---

## Conferência por categoria

### 1. `/jardinagem/` — 6 páginas conferidas visualmente (de 20 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **0 de 20 páginas** possuem link interno no corpo do `<article>` (apenas breadcrumb + 6 relacionados).
- **Defeitos visuais / fotos trocadas (graves):**
  - `https://vitrinecity.com/jardinagem/como-plantar-abobrinha-em-vaso-grande.html` — **Foto trocada (grave):** exibe mãos colhendo **alface roxa**, sem nenhuma relação com abobrinha em vaso.
  - `https://vitrinecity.com/jardinagem/como-plantar-cenoura-em-vaso-fundo.html` — **Foto trocada (grave):** exibe jardineiro plantando **alface em canteiro no chão**, não cenoura em vaso fundo.
  - `https://vitrinecity.com/jardinagem/como-plantar-gengibre-em-vaso-3.html` — **Foto trocada (grave):** exibe mudas de **alface romana** (e foto vertical 1200×1803), não gengibre.
  - `https://vitrinecity.com/jardinagem/como-plantar-hortela-sem-ela-tomar-conta-do-canteiro.html` — **Foto trocada + proporção extrema (grave):** exibe folha de **manjericão** (não hortelã) em formato ultra-vertical (1200×2469).
  - `https://vitrinecity.com/jardinagem/como-plantar-cebolinha-em-vaso.html` — **Foto genérica/fraca (médio):** exibe canteiro genérico de horta com tela e alface em foto vertical (1200×1800), sem mostrar cebolinha em vaso.
  - `https://vitrinecity.com/jardinagem/como-fazer-compostagem-domestica-sem-cheiro.html` — **Enquadramento ruim (médio):** foto vertical (1200×1800) cuja primeira dobra mostra quase só piso/parede e a quina de um vaso, sem mostrar composteira acima da dobra.

### 2. `/fe/` — 4 páginas conferidas visualmente (de 10 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **0 de 10 páginas** possuem link interno no corpo do `<article>` (apenas breadcrumb + 6 relacionados).
- **Defeitos visuais:**
  - `https://vitrinecity.com/fe/oracao-para-o-ano-novo-que-vai-comecar.html` — **Defeito visual de enquadramento (médio/grave):** usa foto vertical escura (1200×1800, `pexels-photo-28037682`) cujo topo é totalmente preto; na abertura da página aparece um **grande retângulo preto vazio** (as velas ficam escondidas abaixo da dobra). O mesmo arquivo de imagem se repete em `https://vitrinecity.com/fe/a-historia-de-sao-jose-esposo-de-maria.html`.
  - **Sem defeito de foto trocada** em `salmo-71-completo.html` (Bíblia aberta horizontal, excelente), `a-parabola-do-bom-samaritano-explicada.html` (altar com velas, OK) e `como-rezar-o-rosario-completo-2.html` (velas em igreja, OK).

### 3. `/casa-e-limpeza/` — 6 páginas conferidas visualmente (de 10 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **0 de 10 páginas** possuem link interno no corpo do `<article>` (apenas breadcrumb + 6 relacionados).
- **Defeitos visuais / fotos trocadas (graves):**
  - `https://vitrinecity.com/casa-e-limpeza/como-dobrar-e-guardar-lencois-e-toalhas-aproveitando-espaco.html` — **Foto trocada + enquadramento ruim (grave):** foto vertical (1200×1800) de borrifador limpando mesa de madeira; na primeira dobra aparece apenas uma **parede cinza vazia**, e nada de lençóis ou toalhas.
  - `https://vitrinecity.com/casa-e-limpeza/como-organizar-a-despensa-da-cozinha.html` — **Foto trocada (grave):** foto vertical de luva amarela e borrifador contra fundo cinza (limpeza, não organização de despensa).
  - `https://vitrinecity.com/casa-e-limpeza/como-organizar-o-armario-de-roupas-para-a-troca-de-estacao.html` — **Foto trocada (grave):** exibe poltrona de sala com luvas amarelas e borrifador sobre mesinha, sem relação com armário de roupas.
  - `https://vitrinecity.com/casa-e-limpeza/como-limpar-o-forno-por-dentro-com-seguranca.html` — **Foto trocada (grave):** exibe um **fogão a lenha aceso com panelas no fogo**, e não um forno doméstico sendo limpo.
  - `https://vitrinecity.com/casa-e-limpeza/como-limpar-o-sofa-de-tecido-em-casa.html` — **Enquadramento ruim (médio):** foto vertical (1200×1800) que mostra quase só parede bege e quadro na primeira dobra; o sofá fica fora da tela inicial.
  - `https://vitrinecity.com/casa-e-limpeza/como-fazer-a-faxina-de-fim-de-ano-sem-se-cansar-demais.html` — **OK (com ressalva menor):** mostra vassouras coloridas empilhadas (combina com faxina, embora vertical 1200×1600).

### 4. `/comparativos/` — 10 páginas conferidas visualmente (10 de 10 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **4 de 10 páginas** possuem 1 link interno no corpo do `<article>` (todos válidos: `/guias-de-compra/` em 3 páginas e `/achadinhos/jogo-de-panelas-antiaderente-5-pecas.html` em 1 página); **6 de 10 páginas** não possuem link interno no corpo.
- **Defeitos visuais / fotos trocadas (GRAVÍSSIMO — 8 de 10 páginas com foto errada ou quebrando a dobra):**
  - `https://vitrinecity.com/comparativos/bicicleta-ergometrica-ou-esteira-qual-escolher.html` — **Foto trocada (grave):** mostra uma **cozinha com armários brancos e fogão** em vez de bicicleta ergométrica ou esteira.
  - `https://vitrinecity.com/comparativos/celular-de-tela-grande-ou-celular-compacto-qual-escolher.html` — **Foto trocada (grave):** mostra **cozinha com fornos embutidos e adega** em vez de celulares.
  - `https://vitrinecity.com/comparativos/impressora-de-tanque-de-tinta-ou-impressora-de-cartucho-qual-escolher.html` — **Foto trocada (grave):** mostra **micro-ondas/forno embutido em cozinha** em vez de impressora.
  - `https://vitrinecity.com/comparativos/mop-giratorio-ou-rodo-comum-com-balde-qual-escolher.html` — **Foto trocada + enquadramento ruim (grave):** foto vertical (1200×1800) de bancada com liquidificador/fogão de indução; no topo da tela aparece apenas uma **parede branca lisa**.
  - `https://vitrinecity.com/comparativos/tv-smart-ou-tv-comum-com-aparelho-de-streaming-qual-escolher.html` — **Foto trocada + enquadramento ruim (grave):** foto vertical (1200×1800) de cozinha branca com liquidificador; no topo da tela aparece apenas **parede branca lisa**.
  - `https://vitrinecity.com/comparativos/air-fryer-ou-forno-eletrico-qual-escolher.html` — **Enquadramento muito ruim (médio/grave):** foto vertical (1200×1800) de cesta de batata frita com fundo escuro; acima da dobra aparece quase só um **retângulo preto** com a borda da grade.
  - `https://vitrinecity.com/comparativos/batedeira-planetaria-ou-batedeira-comum-qual-escolher.html` — **Foto trocada/genérica (médio):** exibe loja com **air fryer e liquidificador** em destaque, sem batedeira visível.
  - `https://vitrinecity.com/comparativos/chaleira-eletrica-ou-chaleira-comum-de-fogao-qual-escolher.html` — **Foto genérica (médio):** mostra parede de madeira com xícaras e utensílios pendurados (sem chaleira visível), em formato vertical 1200×1800.
  - `https://vitrinecity.com/comparativos/purificador-de-agua-eletrico-ou-filtro-de-barro-qual-escolher.html` — **Foto genérica (médio):** cozinha ampla com micro-ondas e cafeteira, sem purificador nem filtro de barro.
  - `https://vitrinecity.com/comparativos/panela-de-pressao-eletrica-ou-panela-de-pressao-comum-qual-escolher.html` — **OK (com ressalva menor):** mostra panelas cozinhando em fogão industrial (razoável, mas vertical 1200×1600 e sem panela de pressão em destaque).

### 5. `/oracoes/` — 4 páginas conferidas visualmente (de 10 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **0 de 10 páginas** possuem link interno no corpo do `<article>` (apenas breadcrumb + 6 relacionados).
- **Fotos e visual:** **Sem defeitos graves** nas 4 páginas conferidas (`oracao-por-quem-vai-fazer-uma-cirurgia-3.html`, `oracao-por-quem-cuida-de-um-idoso-em-casa.html`, `oracao-por-quem-esta-endividado-e-preocupado.html`, `oracao-de-reconciliacao-com-um-irmao-ou-amigo.html`). Todas trazem imagens coerentes de mãos em oração/terço e boa leitura. Observação menor: `oracao-por-quem-esta-endividado-e-preocupado.html` usa foto vertical (1200×1800), mas o tema (mãos em oração na estátua) aparece bem enquadrado.

### 6. `/pesca-e-camping/` — 10 páginas conferidas visualmente (10 de 10 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **0 de 10 páginas** possuem link interno no corpo do `<article>` (apenas breadcrumb + 6 relacionados).
- **Defeitos visuais / fotos trocadas (GRAVES — 6 de 10 páginas com foto do subtema errado ou cortada):**
  - `https://vitrinecity.com/pesca-e-camping/como-conservar-os-alimentos-no-acampamento-sem-geladeira.html` — **Foto trocada (grave):** usa foto vertical de **peixe fisgado na linha** (mesma foto repetida em 3 artigos) para um artigo sobre conservar alimentos sem geladeira; na primeira dobra aparece apenas um fio vertical borrado.
  - `https://vitrinecity.com/pesca-e-camping/como-escolher-a-linha-de-pesca-para-cada-tipo-de-pescaria.html` — **Foto trocada (grave):** exibe **barracas de camping entre pinheiros** em um artigo sobre linha de pesca.
  - `https://vitrinecity.com/pesca-e-camping/como-escolher-colchonete-ou-isolante-termico-para-acampar.html` — **Foto trocada (grave):** exibe **pescador lançando linha no lago** em um artigo sobre colchonete/isolante térmico.
  - `https://vitrinecity.com/pesca-e-camping/como-limpar-e-guardar-a-barraca-depois-da-viagem.html` — **Foto trocada (grave):** exibe **homem pescando com molinete** em um artigo sobre limpar e guardar barraca.
  - `https://vitrinecity.com/pesca-e-camping/como-montar-um-kit-de-primeiros-socorros-para-o-acampamento.html` — **Foto trocada (grave):** exibe **mãos segurando vara de pesca** em um artigo sobre kit de primeiros socorros.
  - `https://vitrinecity.com/pesca-e-camping/causo-o-peixe-que-escapou-na-beira-do-pesqueiro.html` e `https://vitrinecity.com/pesca-e-camping/como-guardar-anzois-e-material-cortante-com-seguranca.html` — **Enquadramento ruim (médio):** usam a mesma foto vertical (1200×1800) de peixe na linha onde a metade superior (primeira dobra) mostra apenas um fundo desfocado com um fio fino, sem o peixe aparecer acima da dobra.
  - **OK:** `causo-a-primeira-pescaria-do-neto.html` (varas de pesca à beira do rio, horizontal 1200×900, ótimo) e `como-fazer-uma-fogueira-segura-e-apagar-do-jeito-certo.html` (fogueira acesa, combina com o tema, embora vertical 1200×1800). `como-planejar-um-dia-em-um-pesqueiro-pesque-e-pague.html` combina com pesca (varas), mas foto vertical com topo borrado.

### 7. `/plantas-de-casa/` — 6 páginas conferidas visualmente (de 10 novas)
- **Abertura e legibilidade:** OK (HTTP 200, texto legível, 0 links quebrados).
- **Links internos no corpo do artigo:** **0 de 10 páginas** possuem link interno no corpo do `<article>` (apenas breadcrumb + 6 relacionados).
- **Defeitos visuais / fotos trocadas (graves):**
  - `https://vitrinecity.com/plantas-de-casa/como-cuidar-da-maranta-a-planta-rezadeira.html` — **Foto trocada (grave):** exibe **suculentas e cactos em vasos**, que não têm nada a ver com maranta (planta tropical de folhagem).
  - `https://vitrinecity.com/plantas-de-casa/como-cuidar-da-peperomia-dentro-de-casa-2.html` e `https://vitrinecity.com/plantas-de-casa/como-acabar-com-os-mosquitinhos-dos-vasos-de-dentro-de-casa.html` — **Foto inadequada + enquadramento ruim (grave):** ambas usam a mesma foto vertical (1200×1800, `pexels-photo-9724433`) em que a primeira dobra inteira mostra apenas o **topo da cabeça de uma pessoa encostada numa parede cinza externa**, sem nenhuma planta nem peperômia visível.
  - `https://vitrinecity.com/plantas-de-casa/como-regar-as-plantas-de-casa-no-inverno.html` — **Enquadramento ruim (médio):** foto vertical (1200×1800) em que a primeira dobra mostra apenas o rosto de um casal idoso; as plantas e o regador ficam escondidos abaixo da dobra.
  - **OK:** `como-cuidar-da-samambaia-dentro-de-casa.html` (folhas de samambaia, combina perfeitamente, embora vertical 1200×1800) e `como-trocar-a-planta-de-vaso-sem-estressar-a-planta.html` (horizontal 1200×800 com sala cheia de plantas em vasos, muito boa).

---

## Página inicial e `/loja`

- **`https://vitrinecity.com/` (página inicial):**
  - **Status visual:** **OK (abre normalmente, HTTP 200, 0 imagens quebradas, 0 erros de JS)** tanto no desktop quanto no mobile 390px.
  - **Observação menor:** no desktop, a barra fixa inferior (`nav.painel-rodape`) sobrepõe parcialmente o conteúdo na borda inferior da tela (comportamento esperado de barra fixa, sem impedir leitura nem clique).
- **`https://vitrinecity.com/loja`:**
  - **Status visual:** **OK (abre normalmente, HTTP 200, 0 imagens quebradas, 0 erros de JS)** após a API do catálogo responder, exibindo corretamente a busca e os produtos da Agrotécnica no desktop e no mobile 390px.
  - **Observação operacional:** quando o serviço backend (`vitrinecity.onrender.com`) está em *cold start*, a página pode permanecer alguns segundos exibindo `"Carregando a loja..."` até a API acordar e renderizar o catálogo.

---

## Tabela resumo por categoria

| Categoria | Novas (24/12) | Conferidas visualmente | Links no corpo (`<article>`) | Status visual |
|---|---:|---:|---:|---|
| `/jardinagem/` | 20 | 6 | 0 / 20 | **Com defeitos graves** (4 fotos trocadas + 2 enquadramentos fracos) |
| `/fe/` | 10 | 4 | 0 / 10 | **Com defeito visual** (foto escura vertical em 2 artigos de velas; sem foto trocada) |
| `/casa-e-limpeza/` | 10 | 6 | 0 / 10 | **Com defeitos graves** (4 fotos trocadas + 1 enquadramento ruim) |
| `/comparativos/` | 10 | 10 | 4 / 10 | **Com defeitos graves** (5 fotos totalmente trocadas + 4 genéricas/cortadas) |
| `/oracoes/` | 10 | 4 | 0 / 10 | **Sem defeitos graves** (apenas ausência de links no corpo do texto) |
| `/pesca-e-camping/` | 10 | 10 | 0 / 10 | **Com defeitos graves** (5 fotos trocadas camping↔pesca + 2 enquadramentos ruins) |
| `/plantas-de-casa/` | 10 | 6 | 0 / 10 | **Com defeitos graves** (1 foto trocada + 2 páginas sem planta visível na dobra) |
| **Inicial + `/loja`** | — | 2 | — | **Sem defeitos visuais** (observação de *cold start* da API em `/loja`) |
| **Total** | **80** | **48** | **4 / 80** | **Correção recomendada nas fotos e nos links internos de corpo** |

## Links e commits
- **Tarefa de origem:** [`comando/antigravity/tasks/2026-12-24-qa-paginas-novas.md`](../tasks/2026-12-24-qa-paginas-novas.md)
- **Commits auditados (lotes de 24/12):** `3503118` (`/jardinagem/`), `1f94675` (`/oracoes/`), `4588ab3` (`/fe/`), `86c8799` (`/casa-e-limpeza/`), `5dace2b` (`/comparativos/`), `d4b5481` (`/pesca-e-camping/`), `e43a37a` (`/plantas-de-casa/`).

## Pendências / recomendações para o Ludo
1. **Prioridade alta — corrigir fotos trocadas:** trocar imediatamente as fotos dos 5 artigos críticos de `/comparativos/` (bicicleta/esteira, celular, impressora, mop, TV), dos 5 artigos invertidos de `/pesca-e-camping/`, dos 4 artigos de `/casa-e-limpeza/`, dos 4 de `/jardinagem/` e dos 3 de `/plantas-de-casa/` listados acima (o pool próprio de fotos em `app/public/img/pool/` da tarefa 3 também ajudará a eliminar essas trocas de banco).
2. **Prioridade alta — padronizar orientação/altura da foto principal:** no gerador de artigos, filtrar apenas fotos **horizontais (landscape)** ou aplicar `max-height: 460px; object-fit: cover;` em `figure img` para evitar que fotos retrato 1200×1800 exibam apenas parede/fundo preto acima da dobra.
3. **Prioridade média — links internos no corpo do artigo:** incluir 2–3 links internos contextuais dentro do `<article>` nos próximos lotes (e nos 76 artigos de hoje que ficaram só com `.related`).
