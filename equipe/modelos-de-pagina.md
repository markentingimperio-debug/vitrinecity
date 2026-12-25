# Modelos de página por categoria — Vitrine City (Ludo, 2026-12-25)

Montagem padronizada: bruto do DeepSeek + foto do banco entram no modelo da
categoria e a página sai pronta. QC: `qc-fiscal-pagina.py` (eliminatório) +
QC de profundidade/originalidade do Ludo.

## Estrutura comum (todas as categorias)
- H1 único = a busca principal (keyword com volume)
- Abertura respondendo a busca em 2–3 frases (gancho + resposta direta)
- Corpo em H2 por subtema, mínimo 800 palavras úteis (pilar: 1.800+ com data-pilar="1")
- 1 foto real do banco no topo (figure, max-height 460px) + alt descritivo
- Bloco .body-links com 3 relacionados da mesma categoria + link do índice
- Meta description 50–170 caracteres com a keyword
- Canonical, Open Graph, schema (Article; FAQ quando houver perguntas)
- CTA único da categoria ao final + botão WhatsApp visível (padrão de simplicidade)

## Fé / Orações (seções /fe/ e /oracoes/)
- Salmo/oração INTEGRAL (Almeida 1911) em bloco destacado quando for o tema
- Explicação versículo/trecho a trecho, contexto, como rezar, FAQ 3–5 perguntas
- Schema Article + FAQPage. Zero promessa de milagre, zero pedido de doação

## Receitas (/receitas/)
- Tempo, rendimento, ingredientes com medidas exatas, passo a passo numerado
- Dicas de ponto/variações, FAQ. Schema Recipe + Article

## Jardinagem (/jardinagem/, /plantas-de-casa/, /roteiros-de-plantas/)
- Passo a passo prático, época, dosagens; esterco só curtido; agrotóxico só
  regularizado com EPI. Schema Article + HowTo quando for tutorial

## Sonhos (/fe/ — significados)
- Significado direto na abertura, variações do sonho, contexto cultural
- Zero previsão de futuro/loteria. Schema Article + FAQPage

## Casa e guias (/casa-e-limpeza/, /guias-de-compra/, /comparativos/)
- Resposta direta + tabela quando comparar; nunca misturar produtos de
  limpeza; nunca inventar preço (preço só com fonte e data)
- Schema Article (+ FAQPage quando houver FAQ)
