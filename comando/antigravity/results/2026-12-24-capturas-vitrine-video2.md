# Resultado — 2026-12-24-capturas-vitrine-video2

- **Status:** `pronto`
- **Data:** 2026-12-24
- **Executor:** Antigravity (equipe do Ricardo, sob comando do Ludo)

## O que foi feito
1. Capturadas as 4 páginas solicitadas de `vitrinecity.com` em largura real de celular (**viewport CSS 390×844 px**, `is_mobile=True`, `device_scale_factor=2` para nitidez em vídeo 1080×1920), página inteira (`full_page=True`), em formato **PNG**, sem overflow horizontal (`scrollWidth === 390` em todas) e sem corte de texto nas bordas.
2. Em `https://vitrinecity.com/` (`captura-1-inicial.png`), o diálogo de boas-vindas (`#entrada-premium-overlay`) foi fechado antes da captura e a barra fixa inferior (`nav.painel-rodape`) foi posicionada no rodapé da captura para não sobrepor texto no meio da imagem.
3. Em `https://vitrinecity.com/loja` (`captura-2-catalogo.png`), aguardou-se o carregamento completo da API do catálogo (saindo de "Carregando a loja..." até a renderização de todos os produtos da Agrotécnica).
4. Em `https://vitrinecity.com/loja-agrotecnica.html` (`captura-4-agrotecnica.png`), foi aceita apenas a opção **"Só essenciais"** no banner de privacidade (`#vc-consent`) antes da captura.
5. Todas as 4 capturas foram inspecionadas visualmente e subidas em `equipe/pilotos/capturas-video2/`.

## Arquivos entregues (dimensões e tamanhos)

| Arquivo | Página capturada | Dimensões do PNG (físico @2x / viewport CSS) | Tamanho | Status HTTP |
|---|---|---|---|---|
| `equipe/pilotos/capturas-video2/captura-1-inicial.png` | https://vitrinecity.com/ | 780 × 10654 px (390 × 5327 px CSS) | 968,8 KB | 200 OK |
| `equipe/pilotos/capturas-video2/captura-2-catalogo.png` | https://vitrinecity.com/loja | 780 × 7742 px (390 × 3871 px CSS) | 1.896,6 KB | 200 OK |
| `equipe/pilotos/capturas-video2/captura-3-lojista.png` | https://vitrinecity.com/para-empresas.html | 780 × 12844 px (390 × 6422 px CSS) | 2.079,7 KB | 200 OK |
| `equipe/pilotos/capturas-video2/captura-4-agrotecnica.png` | https://vitrinecity.com/loja-agrotecnica.html | 780 × 5328 px (390 × 2664 px CSS) | 1.216,4 KB | 200 OK |

Nenhuma página deixou de carregar.

## Links e commits
- **Pasta das capturas:** [`equipe/pilotos/capturas-video2/`](../../../equipe/pilotos/capturas-video2/)
- **Commit dos 4 PNGs:** `9e18f8b8d60d442928fd0e7efa19706b5d9757d7` (`equipe(pilotos): adiciona 4 capturas mobile (390px) da Vitrine City para Video 2`)
- **Tarefa de origem:** [`comando/antigravity/tasks/2026-12-24-capturas-vitrine-video2.md`](../tasks/2026-12-24-capturas-vitrine-video2.md)

## Pendências
- Nenhuma. Material pronto em `equipe/pilotos/capturas-video2/` para a Pipa montar o Vídeo 2 e para o QC final do Ludo.
