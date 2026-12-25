# Resultado — 2026-12-25-amostra-estrutural

- **Status:** `pronto` (aguardando QC e aprovação do Ludo antes de rodar na massa)
- **Data:** 2026-12-25
- **Sessão:** `VM remota` (Linux Ubuntu 24.04 em nuvem — não é desktop local)
- **Executor:** Antigravity (equipe do Ricardo, sob comando do Ludo)

## O que foi feito
1. Aplicado o fix estrutural de modelo em **exatamente 10 artigos de amostra** (1 por seção principal), **sem tocar na massa** (restante das páginas mantido intacto até aprovação do Ludo):
   - **Fix da imagem principal (`figure img`):** adicionado `max-height:460px;object-fit:cover;object-position:center;` no desktop e `figure img{max-height:320px}` em `@media(max-width:560px)` para celular.
   - **Bloco de links internos contextuais no corpo do `<article>` (`.body-links`):** inserido `<nav class="body-links" aria-label="Leia também em ...">` antes de `</article>` com 3 artigos relacionados da **mesma categoria** (todos verificados em disco) + link direto para o índice da seção (`/{secao}/`), em card de alto contraste (`#0f4db8` sobre `#f4f8ff`, borda lateral `#1768e6`, foco visível `#ffc628`).
2. Capturados e inspecionados visualmente o **antes** e o **depois** de todas as 10 páginas da amostra, com pranchas comparativas salvas em `equipe/entregas/amostra-estrutural/` (total 984 KB).

## Comparativo Antes × Depois (amostra de 10 páginas)

| Seção | URL da amostra | Altura `figure img` (Antes → Depois) | Início do 1º parágrafo (Antes → Depois) | Links internos no `<article>` (Antes → Depois) |
|---|---|---:|---:|---:|
| `/fe/` | https://vitrinecity.com/fe/oracao-para-o-ano-novo-que-vai-comecar.html | 1443px → **460px** | 1785px → **802px** | 0 → **4** |
| `/jardinagem/` | https://vitrinecity.com/jardinagem/como-plantar-cebolinha-em-vaso.html | 1443px → **460px** | 1785px → **802px** | 0 → **4** |
| `/casa-e-limpeza/` | https://vitrinecity.com/casa-e-limpeza/como-fazer-a-faxina-de-fim-de-ano-sem-se-cansar-demais.html | 641px → **460px** | 1033px → **852px** | 0 → **4** |
| `/comparativos/` | https://vitrinecity.com/comparativos/mop-giratorio-ou-rodo-comum-com-balde-qual-escolher.html | 1443px → **460px** | 1835px → **852px** | 0 → **4** |
| `/oracoes/` | https://vitrinecity.com/oracoes/oracao-por-quem-esta-endividado-e-preocupado.html | 1443px → **460px** | 1785px → **802px** | 0 → **4** |
| `/pesca-e-camping/` | https://vitrinecity.com/pesca-e-camping/como-fazer-uma-fogueira-segura-e-apagar-do-jeito-certo.html | 1443px → **460px** | 1835px → **852px** | 0 → **4** |
| `/plantas-de-casa/` | https://vitrinecity.com/plantas-de-casa/como-cuidar-da-samambaia-dentro-de-casa.html | 1443px → **460px** | 1785px → **802px** | 0 → **4** |
| `/receitas/` | https://vitrinecity.com/receitas/brigadeiro-de-colher-no-ponto-certo.html | 1443px → **460px** | 1785px → **802px** | 0 → **4** |
| `/guias-de-compra/` | https://vitrinecity.com/guias-de-compra/varal-de-roupa-de-chao-de-teto-ou-retratil.html | 641px → **460px** | 983px → **802px** | 0 → **4** |
| `/roteiros-de-plantas/` | https://vitrinecity.com/roteiros-de-plantas/zamioculca-a-planta-que-quase-nao-pede-agua.html | 1443px → **460px** | 1785px → **802px** | 0 → **4** |

### Efeito visual confirmado nas capturas
- Em `/fe/oracao-para-o-ano-novo-que-vai-comecar.html`, o topo deixou de ser um retângulo preto vazio e passou a exibir as velas acesas centralizadas + legenda + primeiro parágrafo já na primeira dobra.
- Em `/receitas/brigadeiro-de-colher-no-ponto-certo.html`, os brigadeiros (antes cortados fora da tela) passaram a aparecer em destaque logo na abertura.
- Em `/pesca-e-camping/como-fazer-uma-fogueira-segura-e-apagar-do-jeito-certo.html` e `/roteiros-de-plantas/zamioculca-a-planta-que-quase-nao-pede-agua.html`, o assunto central da foto e o início do texto ficaram imediatamente visíveis.
- O bloco `.body-links` encaixou de forma limpa e legível dentro do `<article>`, sem quebrar o layout nem duplicar visualmente os cards `.related`.

## Links e commits
- **Pranchas Antes × Depois:**
  - [`equipe/entregas/amostra-estrutural/comparacao-antes-depois-parte1.jpg`](../../../equipe/entregas/amostra-estrutural/comparacao-antes-depois-parte1.jpg)
  - [`equipe/entregas/amostra-estrutural/comparacao-antes-depois-parte2.jpg`](../../../equipe/entregas/amostra-estrutural/comparacao-antes-depois-parte2.jpg)
  - [`equipe/entregas/amostra-estrutural/bloco-links-internos-amostra.jpg`](../../../equipe/entregas/amostra-estrutural/bloco-links-internos-amostra.jpg)
- **Commit da amostra (10 páginas + 3 pranchas):** `9b37f40eab17fd8ab2448bf09ef31324c20736b2` (`feat(amostra): aplica fix estrutural (figure img + links internos) em 10 artigos para QC`)

## Pendências
- **Aguardando QC e aprovação expressa do Ludo** sobre a amostra de 10 páginas antes de executar a aplicação em massa nas demais páginas de artigo do site.
