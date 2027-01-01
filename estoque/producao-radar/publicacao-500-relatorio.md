# Publicação — 1º dia do teto de 500 páginas/dia (01/01/2027)

**Decisão do Ricardo:** teto do portal subiu de 300 pra 500 páginas/dia (reavaliação em 04/01/2027).
**Resultado do dia: 480 páginas novas PUBLICADAS por esta frente** (limite prudencial da tarefa) + 1 página do ciclo RSS da 00:36 (Sarah Beatriz, já dentro da baseline) = **481 páginas novas no dia, dentro do teto de 500**.
**Sitemap ao vivo: 4.928 → 5.408 URLs (+480, nenhuma URL perdida — verificado a cada push e na conferência final).**

---

## 1. Funil do dia (números contados dos arquivos e das conferências)

| Etapa | Nº |
|---|---|
| Textos avaliados (candidatos únicos) | **1.121** |
| — Lotes R1–R3 do Radar (fé) | 141 (150 arquivos − 9 slugs repetidos entre lotes) |
| — Varredura lotes 3–31, livres sem marca de similaridade, fora diretório | 499 |
| — Varredura marcados com similaridade ≥0,5 (FORA por instrução, aguardam canônica) | 204 |
| — Cluster diretório (FORA desta rodada) | 277 |
| **Passaram no QC estrutural** | **566** |
| **Passaram no simulador** (rodada sobre o arquétipo — ver §3) | **480** (os selecionados) |
| **PUBLICADOS** | **480** |

### Reprovados no QC (74 textos) — motivos
- **42** com `[SEM DADO]`/placeholder no texto (dado que não existia — não foi inventado)
- **26** sem resposta direta no 1º parágrafo (heurística; régua conservadora, ficaram fora)
- **8** com título que não corresponde à frase da busca (overlap título × slug < 50%)
- **1** abaixo de 800 palavras (754)
- (um texto pode ter mais de um motivo; a soma passa de 74)

### Aprovados no QC mas fora dos 480 (86 textos)
- Passaram em tudo, mas ficaram além do teto prudencial de 480 do dia ou sem o mínimo de 5 links de corpo válidos pra compor o artigo com 13–14 links reais. **Ficam como estoque pronto pra amanhã** (lista em `qc500_selecao.json` → `fora_por_links`).

### Composição dos 480 publicados
- Origem: Radar R1 = 49 · R2 = 31 · R3 = 37 · Varredura (APIs) = 363
- Clusters: fé 172 · receitas 73 · orações 65 · jardinagem 51 · pesca-e-camping 36 · casa-e-limpeza 32 · comparativos 17 · plantas-de-casa 14 · guias-de-compra 13 · predadores 7
- Profundidade: mediana **1.155 palavras** (mínimo 820)
- Links internos por artigo: **13–14** (corpo + bloco "Leia também"), todos validados

## 2. QC aplicado (por texto, sem exceção)
- Resposta direta no 1º parágrafo (heurística + leitura manual de amostra em 9 clusters: 9/9 respondendo direto)
- ≥800 palavras no corpo · title/meta da frase exata da busca · zero `[SEM DADO]` · zero dado inventado
- **Cada link interno conferido contra o sitemap ao vivo**: link sem alvo real foi podado na conversão (vira texto, sem href)
- Auditoria final nas 480 páginas publicadas: **11.016 links internos checados, 0 mortos**; 0 resíduo de markdown; 0 `[SEM DADO]`

## 3. Simulador de objeções
Rodada registrada em `simulador-lote-500-rodada1.md` (Modo SITE + SEO, N=10.000 sobre o arquétipo de página do lote). Classes levantadas e corrigidas antes de publicar: título/meta genéricos (gate da frase exata), conteúdo raso/duplicado (gates de profundidade e anti-duplicado), link quebrado (validação 1 a 1), beco sem saída (bloco "Leia também" + grade de relacionados + link da seção em toda página), padrão 45+ (template 19px/coluna única), confiança (autoria e data visíveis).
**Resíduo estrutural declarado:** páginas nascem sem foto individual (og:image = imagem padrão real da seção) — mesmo gargalo conhecido de foto conferida em escala; temas-frase de música conferidos na amostra são reflexões originais, sem reprodução de letra.

## 4. Publicação (rota git/deploy key — sem conector GitHub)
| Lote | Páginas | Commit | Sitemap |
|---|---|---|---|
| 1 | 160 | `0f7cc45d351e046c05eca2eb1f6846165cfdb087` | 4.928 → 5.088 |
| 2 | 160 | `4abaf0d69bf1cf284b7a1436bfd59c0d25b68c70` | 5.088 → 5.248 |
| 3 | 160 | `e7cb6f08c651ac9e5a63347fdbe590ae2df3d083` | 5.248 → 5.408 |

- Cada push mesclou o sitemap sobre o HEAD ao vivo (regra da casa) e a verificação pós-deploy do `push_git.py` confirmou: **nenhuma URL perdida, novas exatamente 1×**.
- Durante a janela desta frente, o ciclo RSS não publicou páginas novas (as contagens "antes" de cada lote bateram com o "depois" do anterior).
- **IndexNow: HTTP 200** pras 480 URLs (submissão única, chave do site).

## 5. Amostra ao vivo conferida (HTTP 200 + título novo no ar)
1. https://vitrinecity.com/fe/a-promessa-de-deus-tarda-mas-nao-falha.html
2. https://vitrinecity.com/jardinagem/borra-de-cafe-nas-plantas-quanto-usar-sem-exagerar.html
3. https://vitrinecity.com/receitas/doce-de-leite-caseiro-na-panela-de-pressao-com-lata.html
4. https://vitrinecity.com/pesca-e-camping/barraca-para-2-ou-para-4-pessoas-o-tamanho-real-por-dentro.html
5. https://vitrinecity.com/predadores/aguia-pescadora-como-ela-agarra-o-peixe-na-agua.html

## 6. O que ficou de fora e por quê (resumo)
- **204 textos** com similaridade ≥0,5 com página no ar — aguardam decisão de canônica do Ludo (instrução da tarefa).
- **277 textos do cluster diretório** — template local próprio (`/diretorio/<cidade>/comprar/...`) e textos com `[SEM DADO]` de dado local não coletado; rodada própria com dado local.
- **74 reprovados no QC** (motivos no §1) — voltam pra fila de correção das APIs.
- **86 aprovados além do teto do dia** — estoque pronto pro dia 2 do teto.
- **1 arquivo** da varredura com nome acentuado (`salpicão-de-frango...md`) foi localizado e tratado pelo slug normalizado — entrou no fluxo normal.
- **1 link truncado na fonte** (URL cortada no meio num texto do R2) — podado na conversão, página publicada sem o link quebrado.

## 7. Arquivos desta rodada
- `qc500_pipeline.py` / `qc500_pipeline2.py` — QC v1/v2 (histórico)
- `qc500_selecao3.py` — seleção final · `qc500_selecao.json` — listas completas (selecionados, reprovados com motivos, fora do dia)
- `qc500_converter.py` — conversão MD→HTML no template da casa · `qc500_manifest.json` — 480 arquivos/URLs
- `qc500_push.py` — publicação em lotes via push_git.py
- `simulador-lote-500-rodada1.md` — registro da rodada do simulador
