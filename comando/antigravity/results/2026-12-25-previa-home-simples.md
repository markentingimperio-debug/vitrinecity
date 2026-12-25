# Resultado — 2026-12-25-previa-home-simples

- **Status:** `pronto` (prévia isolada publicada para QC do Ludo; home atual preservada intacta)
- **Data:** 2026-12-25
- **Sessão:** `VM remota` (Linux Ubuntu 24.04 em nuvem — não é desktop local)
- **Executor:** Antigravity (equipe do Ricardo, sob comando do Ludo)

## O que foi feito
1. Criada a prévia separada [`app/public/home-simples-previa.html`](../../../app/public/home-simples-previa.html) (com `noindex,nofollow` para não ser indexada antes da aprovação e faixa discreta de aviso no topo), **sem alterar** [`app/public/index.html`](../../../app/public/index.html).
2. Projetada para navegação autônoma por pessoa de 70+ anos (clareza estilo Google, sem popups, sem carrossel girando, sem barra fixa cobrindo conteúdo):
   - **Busca grande e direta:** campo de 60px de altura e fonte 20px, botão **Buscar** + botão **Limpar** + 4 chips de sugestão rápida (`Oração`, `Cores no Ano Novo`, `Pão de queijo`, `Agrotécnica`).
   - **Estado vazio amigável:** ao buscar algo sem correspondência, exibe caixa acolhedora com sugestões de palavras simples e botões grandes de recuperação (`Limpar busca`, `Ver Orações`, `Ver Receitas`, `Ver Agrotécnica`, `Pedir ajuda no WhatsApp`).
   - **Alvos de toque ≥ 56px auditados:** verificado via Playwright em desktop (1280px) e mobile (390px) — **0 elementos interativos abaixo de 56px** (`smallCount: 0`), **0 overflow horizontal** (`scrollWidth === 390`), **0 imagens quebradas**, **0 erros de JS**, e todos os **26 links internos** validados em disco.
   - **Alto contraste e foco visível:** fundo claro (`#f8fafc` / `#ffffff`), texto azul-marinho profundo (`#0f172a` / `#0b2860`), botões em azul acessível (`#0f4db8`) e verde WhatsApp (`#157347`), e anel de foco `:focus-visible` nítido de 4px em âmbar (`#d97706`) + link `Pular para o conteúdo principal`.
   - **Destaque somente de loja real publicada:** apenas a **Agrotécnica** (`/loja-agrotecnica.html` e `/loja`), usando a foto real já presente no repositório (`/assets/agrotecnica-premium-v2.webp`) e descrição oficial de `loja-agrotecnica.html` — **sem lojas fictícias** e **sem inventar preço, produto, endereço, horário ou telefone**.
   - **WhatsApp oficial confirmado:** apenas `https://wa.me/5562991000853` (`(62) 99100-0853`), já confirmado em `app/public/index.html`.
3. Capturadas e inspecionadas visualmente 3 evidências (desktop, estado vazio da busca e mobile 390px) em `equipe/entregas/previa-home-simples/`.

## Links e commits
- **Link da prévia (separada da home atual):** https://vitrinecity.com/home-simples-previa.html
- **Capturas de validação:**
  - [`equipe/entregas/previa-home-simples/previa-desktop.png`](../../../equipe/entregas/previa-home-simples/previa-desktop.png)
  - [`equipe/entregas/previa-home-simples/previa-busca-vazia.png`](../../../equipe/entregas/previa-home-simples/previa-busca-vazia.png)
  - [`equipe/entregas/previa-home-simples/previa-mobile-390.png`](../../../equipe/entregas/previa-home-simples/previa-mobile-390.png)
- **Commit da prévia e capturas:** `48c5cf6f67c24610bd4ccf09f45b354e60a96fb9` (`feat(previa): cria previa separada da Home Simples acessivel (70+)`)

## Pendências
- **Aguardando QC do Ludo e aprovação do Ricardo** antes de substituir `app/public/index.html` ou remover a tag `noindex`.
- Se o Ludo desejar que a busca da home simples também indexe dinamicamente todos os 2.475 artigos (via JSON leve gerado em build, ex. `/busca-indice.json`), podemos adicionar na versão final aprovada.
