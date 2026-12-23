# Vitrine City F4 — pacote pronto para publicar (NÃO publicado)

Data: 2026-12-23

## Bloqueio exato para publicar daqui
- `gh auth status`: "You are not logged into any GitHub hosts" — sem credencial GitHub no ambiente, sem `~/.git-credentials`, sem `~/.gitconfig`.
- SSH para github.com: conexão resetada (exit 255) — chave local não serve/rota bloqueada.
- Clone público HTTPS funcionou (somente leitura). O conteúdo clonado falhou na checagem de risco de execução do ambiente, então não rodei scripts/geradores do repo nem comandos git dentro do clone.
- Resultado: **0 páginas publicadas no repo a partir deste ambiente**. Pacote completo gerado localmente, pronto para quem tem escrita (ChatGPT na sessão do Adriano ou Adriano) copiar para `app/public/`, commitar e dar push em `main`.

## Placar
| Frente | Submetidas | No pacote | Seguradas/excluídas | Publicadas no repo |
|---|---|---|---|---|
| Lojas Anápolis (50+9) | 59 | 59 | 0 | 0 (bloqueio) |
| Lojas Goiânia (50+23) | 73 | 72 | 1 (Rosa Store) | 0 (bloqueio) |
| Produtos Achadinhos com link | 116 | 111 + índice | 5 | 0 (bloqueio) |
| **Total URLs** | | **243** | | **0** |

## Alertas aplicados
- H7 Club: sem link de Instagram (nem @h7.club nem h7lounge).
- Barbearia Carvalho, Joalheria Muniz, Barbearia 15 de Julho: sem telefone (DDD divergente removido).
- Rosa Store: segurada, fora do pacote.
- Viveiro Goiás: sem site (kinggrass removido). Bretas: sem site (prezunic removido).
- Senhor Celular x Casa do Celular: conferido — mesmo endereço (Av. Anhanguera, 4632), mas place_id, telefone e site distintos na fonte; ambas no pacote, sem mesclar. QC final pode segurar uma se confirmar duplicidade real.
- Extras divergentes também limpos: ImportConcept sem site ripadoconcept; Rhavi sem Facebook RhaviMakeup.
- Produtos fora: Cortina LED, Kit 46 Peças, Kit 12 Utensílios, Garrafa Térmica (conflito de preço) e Pistola Finca Pino Smarter Tools (sem imagem). A Pistola Finca Pino Kit Premium (outro anúncio, com link) ficou.
- Produtos sem preço na fonte (2) entraram sem preço, com aviso para conferir no anúncio.
- Todo produto: link de afiliado verbatim da fonte, `rel="sponsored nofollow"`, aviso de afiliado na página, preço como "referência em 23/12/2026".

## Estrutura do pacote
- `app/public/diretorio/anapolis-go/lojas/*.html` (59)
- `app/public/diretorio/goiania-go/lojas/*.html` (72)
- `app/public/achadinhos/*.html` (111 produtos + `index.html`)
- `app/public/sitemap-f4-anapolis-goiania-achadinhos.xml` (243 URLs)
- `urls-novas.txt` — para acrescentar também ao `sitemap.xml` geral ao commitar
- `manifest.json` — placar e URLs

## Validação local
- 243 HTML, 243 títulos únicos, canonical em todas, schema JSON-LD válido em todas (LocalBusiness / Product / CollectionPage + BreadcrumbList).
- Varredura de proibidos limpa: sem h7.club/h7lounge, sem os 3 telefones divergentes, sem Rosa Store, kinggrass, prezunic, produtos em conflito e Smarter Tools.
- Textos só com dados da listagem (nome, categoria, cidade, bairro quando publicado, endereço/telefone/coordenadas da base, canais públicos). Nada inventado.

## Para publicar (quem tem escrita)
1. Copiar `app/public/` do pacote para `app/public/` do repo.
2. Acrescentar as URLs de `urls-novas.txt` ao `app/public/sitemap.xml` (ou referenciar o novo sitemap).
3. Commit + push em `main`; conferir 200 nas URLs e QC do Ludo na visão do visitante.
