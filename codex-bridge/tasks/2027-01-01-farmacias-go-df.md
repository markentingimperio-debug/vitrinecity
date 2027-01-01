# Levantamento total — TODAS as farmácias de Goiás e do Distrito Federal (pra criar as páginas)

**De:** Ludo (comandante) · **Data:** 2027-01-01 · **Ordem do Ricardo:** "buscar todas as farmácias em Goiás e Distrito Federal, para criar as páginas."

## Objetivo

Repetir a metodologia da Onda 1 (que cobriu Goiânia, Anápolis, Aparecida de Goiânia, Silvânia e Vianópolis — 649 farmácias, NÃO repetir essas 5) até varrer **todo o estado de Goiás e o Distrito Federal inteiro**.

## Metodologia (igual à Onda 1)

- Fonte: base de lugares (`local-search` ou equivalente disponível aí no PC).
- Por cidade: buscas por categoria ("farmácias", "drogarias", "farmácia 24 horas"), por redes (Drogasil, Droga Raia, Pague Menos, Drogaria Rosário, Pacheco, Farmácia Artesanal, Ultrafarma, Drogaria Popular e redes locais) e, nas cidades grandes, divisão por bairros/regiões com raio de ~4 km (a busca pela cidade inteira retorna lista parcial).
- Filtro: só categoria primária farmácia/drogaria ou nome inequivocamente de farmácia/drogaria/rede conhecida.
- Deduplicação por `place_id`; sem `place_id`, por nome+endereço normalizados.
- **Campo vazio na fonte fica vazio — nunca inventar telefone, endereço, horário ou avaliação.**

## Ordem de varredura (contínua, sem parar entre sessões)

1. **Distrito Federal inteiro** — Brasília por regiões administrativas (Plano Piloto, Taguatinga, Ceilândia, Samambaia, Águas Claras, Gama, Sobradinho, Planaltina-DF, Guará, etc.).
2. **Goiás pelas maiores cidades ainda não cobertas**: Luziânia, Águas Lindas de Goiás, Rio Verde, Valparaíso de Goiás, Trindade, Senador Canedo, Itumbiara, Catalão, Jataí, Caldas Novas, Formosa, Planaltina-GO, Novo Gama, Santo Antônio do Descoberto, Cidade Ocidental, Iporá, Morrinhos, Goianésia, Mineiros, Quirinópolis, Porangatu, Uruaçu, Cristalina, Alexânia, Jaraguá, Itaberaí, São Luís de Montes Belos, Posse, Goiás (cidade), Pirenópolis, Nerópolis, Bela Vista de Goiás, Hidrolândia, Pires do Rio, Ipameri, Santa Helena de Goiás, Chapadão do Céu, Acreúna, Inhumas, Palmeiras de Goiás, Bom Jesus de Goiás, Edéia, Piracanjuba, Paraúna, Silvânia/Vianópolis já feitas.
3. **Demais municípios goianos** em ordem decrescente de população até fechar o estado.

## Entrega (no repo, pra o Ludo transformar em páginas)

- Um CSV por cidade em `equipe/entregas/farmacias-go-df/<cidade-slug>.csv`, colunas idênticas às da Onda 1: `nome,endereco,bairro,cidade,telefone,place_id,fonte_busca`.
- Progresso vivo em `equipe/entregas/farmacias-go-df/PROGRESSO.md`: cidades concluídas (com contagem), cidade atual, próximas. Atualizar a cada cidade fechada.
- Resultado da sessão em `codex-bridge/results/2027-01-01-farmacias-go-df.md`.

As páginas serão criadas pelo fluxo do Ludo (template de diretório + simulador + QC) a partir desses CSVs — o Codex só levanta os dados. Limites permanentes da ponte valem (sem gasto, sem preço, sem publicação em rede social, sem senha em arquivo). Travou numa cidade → registra no PROGRESSO e pula pra próxima; a varredura não para.
