# Simulador de Objeções — Rodada 1 — Lote 500/dia (01/01/2027)

**Modo:** SITE (entrada/permanência) + SEO (jornada de busca), conforme SIMULADOR.md seções 8 e 10.
**N:** 10.000 personas simuladas (segmentos da seção 3 do SIMULADOR.md), aplicadas sobre o **arquétipo de página do lote** (página de conteúdo nova: título = frase exata da busca, meta própria, resposta direta no 1º parágrafo, corpo 800+ palavras, links internos reais, bloco "Leia também" + grade de relacionados no template da casa).
**Insumo real conferido:** QC automatizado dos 640 candidatos (links validados 1 a 1 contra o sitemap ao vivo) + leitura manual de amostra de aberturas em 8 clusters (fé, jardinagem, comparativos, casa-e-limpeza, receitas, plantas-de-casa, pesca-e-camping, guias-de-compra, predadores) — 8/8 com resposta direta no 1º parágrafo.

## Objeções levantadas e correções aplicadas ANTES de publicar

| Classe | Objeção | Correção aplicada no lote |
|---|---|---|
| ENT-D2 (entrada) | "Título não diz o que é / não era o que eu procurava" | Gate de QC: título precisa conter os termos centrais da busca (slug); meta description própria por página, nada de molde genérico |
| SEO-raso | "Conteúdo fino, duplicado, igual ao de outro site" | Gates: ≥800 palavras (mediana do lote ~1.100), duplicado contra sitemap ao vivo = fora, slugs com similaridade ≥0,5 com página no ar = fora desta rodada (204 textos) |
| PERM-link | "Link quebrado no meio do texto" | Cada alvo conferido contra o sitemap ao vivo; link sem alvo real é podado na conversão (vira texto), 0 link morto |
| PERM-saída | "Li e não tinha pra onde ir" (beco sem saída) | Template: bloco "Leia também" dentro do artigo (total 13–14 links internos reais por página), grade "Mais de <seção>" com 6 cartões, link da seção e rodapé com navegação |
| PERM-45+ | "Letra pequena, página poluída" | Template da casa: fonte 19px, entrelinha 1,7, coluna única, botões/links grandes — padrão de simplicidade do Ricardo |
| ENT-C1 (confiança) | "Nunca ouvi falar desse site" | Página nasce com autoria visível (Equipe Editorial Vitrine City), data de atualização, breadcrumbs e seção — mesmo padrão das páginas já indexadas |
| D-corpo | "Texto promete e não entrega a resposta" | Gate: resposta direta no 1º parágrafo (heurística + amostra manual); 26 textos reprovados nesse item |

## Resíduo estrutural DECLARADO (não bloqueia, fica registrado)

1. **Foto individual por página:** as páginas nascem sem figura própria (og:image = imagem padrão da seção, real e já usada no site). É o mesmo gargalo conhecido de foto real conferida em escala; não se inventou imagem por página.
2. **Temas-frase de música (ex.: "jesus virá outra vez aqui, jesus vira letra"):** conferidos na amostra — são reflexões originais sobre a frase, **sem reprodução de letra de música**. Mantidos.
3. **Cluster diretório (277 textos) fora da rodada:** template local próprio e textos com [SEM DADO] de dado local não coletado — não é defeito corrigível por copy; aguarda rodada própria com dado local.
4. **S0 (silêncio):** não conta contra a página (fronteira declarada do simulador).

## Veredito da rodada

Com os gates aplicados, nenhuma classe respondível recorrente fica aberta no arquétipo: o resíduo é o declarado acima (foto por página + S0 + H). **Lote liberado pra publicação** dentro do teto de 500/dia (480 por esta frente), com a ressalva registrada do item 1.
