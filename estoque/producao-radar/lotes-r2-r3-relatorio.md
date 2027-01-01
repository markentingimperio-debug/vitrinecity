# Lotes R2 e R3 do Radar — Relatório de produção (STAGED)

**Data:** 2027-01-01 · **Status: STAGED — nada publicado, nenhum push, nenhum IndexNow.**
**Pastas:** `producao-radar/lote-r2-fe/` (50 textos) e `producao-radar/lote-r3-fe/` (50 textos).
**Cluster de todos:** "Jesus, Deus e fé (geral)" (nicho fé da fila do Radar).

## Resumo executivo

- **100 textos produzidos: 50 DeepSeek + 50 OpenAI (gpt-4.1)** — 25 de cada API por lote, pela rota dos helpers `custom.deploy/bin/chat.py` e `custom.openai/bin/chat.py`, com o prompt v2 de autoridade tópica adaptado pra página nova, no formato do lote R1 (frontmatter `title`, `meta_description`, `slug`, `cluster`, `api`).
- **Palavras no corpo:** R2 — mín 1.043 · mediana 1.283 · máx 1.847 | R3 — mín 1.054 · mediana 1.275 · máx 1.826. Todos acima do mínimo de ~850.
- **Links internos:** R2 — 10 a 15 (mediana 14) | R3 — 11 a 15 (mediana 14). **100% das URLs conferidas contra o sitemap ao vivo** (4.929 URLs baixadas na produção) — zero link inventado no resultado final.
- **Auditoria final em disco: 100/100 arquivos aprovados** — frontmatter completo, slug único, resposta direta/acolhida no 1º parágrafo, seção "Perguntas que as pessoas também fazem", seção "Leia também", zero `[SEM DADO]`, zero slug presente no sitemap ou no estoque de 980 textos livres da varredura, e **coerência temática (título + abertura × frase da busca) conferida arquivo a arquivo**.
- **Composição dos lotes:** fatia original da fila = ordens 51–174 (R2: 51–114, R3: 115–174), com 2 trocas por ruído (ordem 152 → 154; ordem 168 → 155) e 8 substituições por colisão com o lote R1 (ordens 175–180 e 182) — detalhado nas exceções.

## Temas pulados na seleção (ruído da colheita)

| # fila | Termo | Motivo |
|---:|---|---|
| 52 | jesus vira outra vez aqui jesus vira letra | busca de letra de música |
| 54 | jesus your name is like the morning light | trecho de música em inglês |
| 57 | o plano da promessa de deus walter kaiser | título de livro com autor (busca bibliográfica) |
| 74 | deus e o diabo na terra do sol | título de filme |
| 75 | jejum intermitente de 16h emagrece quantos quilos | tema de saúde (jejum intermitente/emagrecimento), fora do nicho fé |
| 76 | milagre creme para pentear 450g lola cosmetics | nome de produto comercial (creme de pentear) |
| 84 | benção que não tem fim cifra simplificada | busca de cifra de música |
| 91 | deus vai na frente abrindo caminho cifra | busca de cifra de música |
| 92 | deus vai na frente abrindo caminho letra | busca de letra de música |
| 93 | jejum para exame de sangue quantas horas | tema de saúde (jejum para exame de sangue), fora do nicho fé |
| 100 | jejum quanto tempo para exame de sangue | tema de saúde (jejum para exame de sangue), fora do nicho fé |
| 106 | benção que não tem fim isadora pompeo | busca de música por artista |
| 108 | jejum exame de sangue pode tomar agua | tema de saúde (jejum para exame de sangue), fora do nicho fé |
| 111 | deus zeze di camargo e luciano letra | busca de letra de música |
| 122 | fé para quem é forte caetano veloso | busca de música/artista |
| 137 | jesus you are my peace azeem masih | busca de música por artista |
| 142 | o plano da promessa de deus kaiser | título de livro com autor (busca bibliográfica) |
| 148 | benção que nao tem fim sua musica | busca de música |
| 152 | benção que não tem fim em inglês | busca de tradução de título de música |
| 156 | jejum uma vez por semana faz bem | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 163 | fé mais fé amor mais amor letra | busca de letra/cifra/tradução de música (guarda genérica) |
| 168 | oração kardecista para afastar maus espiritos | oração kardecista — fora da linha católica do cluster de fé do site |
| 169 | promessa de deus ivonaldo albuquerque letra | busca de letra/cifra/tradução de música (guarda genérica) |
| 172 | jejum recomendado para exame de sangue | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 181 | promessa de deus lea mendonça playback | busca de playback de música (detectado na revisão dos substitutos; trocado pela ordem 182) |

Além desses, 156/163/169/172 foram marcados pela guarda genérica (jejum de exame/saúde e letra de música) e ficaram fora do corte — seguem na fila pros lotes futuros, onde os jejuns bíblicos (Daniel/Ester) já foram aproveitados aqui como ordens 154/155.

## Exceções e correções durante a produção

1. **Saídas vazias do DeepSeek (9 textos):** na primeira rodada, 9 chamadas do DeepSeek voltaram vazias/curtas e a chamada de expansão recusou ("rascunho vazio"). Correção: retry da chamada principal (até 3×, aceitando a primeira saída ≥600 palavras) — os 9 foram regenerados com sucesso, sem troca de API.
2. **Links inventados quase-certos (2 textos):** a API trocou 1 letra de URL real em 2 textos (`oracao-para-quem-viajar-a-trabalho` e `o-silencio-e-a-escuta-deus`). Os dois foram corrigidos deterministicamente pras URLs reais do sitemap (`oracao-para-quem-vai-viajar-a-trabalho.html` e `o-silencio-e-a-escuta-de-deus.html`) e revalidados.
3. **Limpeza do /tmp no meio da operação:** o diretório de trabalho temporário foi apagado pela VM durante as correções, matando o processo de fix. Recuperação: scripts e seleção reconstruídos sob `producao-radar/.work-r2r3/` (a seleção original foi refeita ordem a ordem a partir do registro da primeira rodada); os 91 textos já salvos no workspace foram reaproveitados pela lógica de retomada — nenhum texto se perdeu.
4. **Bug na escolha de links candidatos:** a função de candidatos retornava poucas URLs pros temas de vocabulário raro (só 1 candidata pra `fe-na-vitoria...`), o que travava o complemento de links. Corrigida pra completar sempre 14 candidatas; 17 arquivos foram completados até 12 links na passagem final.
5. **Normalização estrutural:** 24 arquivos passaram por normalização — títulos de seção canonizados ("Leia Também" → "Leia também"), **23 blocos de FAQ gerados via API e inseridos** onde a geração principal não os incluiu, e equilíbrio de links (deslinkar excedentes mantendo o texto-âncora / completar no "Leia também").
6. **⚠️ Colisão com o lote R1 (frente paralela):** o lote R1 cresceu durante esta produção (de 25 pra 51 arquivos) e o agente dele gerou páginas com slugs que também estavam na minha fatia. Dos 16 casos detectados ao longo do caminho, **7 foram resolvidos aqui**: retirei minhas versões do R2 (movidas pra `.work-r2r3/descartados-colisao-r1/`, nada apagado) e gerei os substitutos das ordens 175–180/182. **Restam 9 slugs presentes nos dois lotes** (versões completas dos dois lados — a escolha da versão é do QC antes de publicar):

| Slug em R1 e R2 | Palavras R1 | Palavras R2 |
|---|---:|---:|
| a-promessa-de-deus-tarda-mas-nao-falha | 1.327 | 1.233 |
| deus-uniu-as-nossas-vidas-de-uma-vez | 1.225 | 1.443 |
| e-promessa-de-deus-o-fogo-vai-descer | 1.327 | 1.476 |
| fe-do-tamanho-de-um-grao-de-mostarda | 1.245 | 1.498 |
| mensagem-de-deus-me-livre-de-todo-mal | 1.120 | 1.280 |
| mensagem-de-deus-que-tudo-vai-dar-certo | 1.000 | 1.339 |
| mensagem-de-deus-sabe-de-todas-as-coisas | 1.280 | 1.470 |
| promessa-de-deus-a-abraao-isaque-e-jaco | 1.052 | 1.517 |
| promessa-de-deus-a-davi-sobre-o-trono | 1.211 | 1.479 |

7. **Desvio de tema em 8 textos (detectado na conferência visual de amostra + varredura de coerência):** em 8 arquivos a API escreveu sobre o tema de um link candidato (ex.: Salmo 46, "O silêncio e a escuta de Deus", oração do viajante) ou uma página genérica de fé, em vez da busca do slug. Os 8 foram **regenerados com prompt reforçado** ("o tema é exatamente a busca; links são só navegação") e **portão de coerência** (título/abertura × palavras da busca) — todos aprovaram com coerência máxima já na 1ª tentativa: `fe-do-tamanho-de-um-grao-de-mostarda`, `mensagem-de-deus-sabe-de-todas-as-coisas`, `como-orar-segundo-a-vontade-de-deus`, `deus-revela-o-oculto-e-o-escondido`, `fe-acreditar-que-tudo-vai-dar-certo`, `mensagem-de-deus-ja-deu-tudo-certo`, `mensagem-de-deus-vai-dar-tudo-certo`, `promessa-de-deus-a-davi-sobre-jesus`. A varredura de coerência final nos 100 arquivos: **0 desvios**. (No meio dessa etapa o serviço reiniciou e matou o processo de regeneração no último arquivo; ele foi refeito isoladamente e aprovado.)

## Lote R2 — 50 textos (`lote-r2-fe/`)

DeepSeek: 25 · OpenAI: 25 · Palavras: mín 1043 / mediana 1283 / máx 1847 · Links: 10–15

| # fila | Slug | API | Palavras | Links |
|---:|---|---|---:|---:|
| 105 | a-promessa-de-deus-a-zorobabel-estudo | OpenAI | 1201 | 14 |
| 64 | a-promessa-de-deus-tarda-mas-nao-falha | DeepSeek | 1233 | 10 |
| 85 | bencao-recitada-sobre-o-vinho-no-judaismo | OpenAI | 1233 | 12 |
| 107 | bencao-virao-sobre-ti-e-te-alcancarao | OpenAI | 1097 | 12 |
| 90 | deus-limpara-dos-seus-olhos-toda-lagrima | OpenAI | 1177 | 15 |
| 67 | deus-uniu-as-nossas-vidas-de-uma-vez | DeepSeek | 1443 | 12 |
| 69 | e-promessa-de-deus-o-fogo-vai-descer | DeepSeek | 1476 | 14 |
| 68 | fe-do-tamanho-de-um-grao-de-mostarda | DeepSeek | 1324 | 12 |
| 112 | fe-na-vitoria-tem-que-ser-inabalavel | OpenAI | 1286 | 12 |
| 72 | fe-que-uma-vez-foi-dada-aos-santos | DeepSeek | 1752 | 12 |
| 73 | jesus-e-o-caminho-a-verdade-e-vida | DeepSeek | 1169 | 12 |
| 94 | jesus-realmente-nasceu-em-25-de-dezembro | OpenAI | 1206 | 12 |
| 109 | mensagem-de-deus-hoje-para-minha-vida | OpenAI | 1273 | 14 |
| 65 | mensagem-de-deus-me-livre-de-todo-mal | DeepSeek | 1280 | 15 |
| 113 | mensagem-de-deus-no-controle-de-tudo | OpenAI | 1259 | 15 |
| 86 | mensagem-de-deus-para-colocar-no-whatsapp | OpenAI | 1220 | 15 |
| 114 | mensagem-de-deus-para-colocar-no-zap | OpenAI | 1275 | 14 |
| 70 | mensagem-de-deus-para-o-dia-de-hoje | DeepSeek | 1483 | 14 |
| 95 | mensagem-de-deus-para-recado-do-whatsapp | OpenAI | 1331 | 15 |
| 101 | mensagem-de-deus-para-um-coracao-triste | OpenAI | 1191 | 15 |
| 103 | mensagem-de-deus-para-uma-amiga-triste | OpenAI | 1253 | 15 |
| 83 | mensagem-de-deus-para-uma-mulher-guerreira | OpenAI | 1173 | 14 |
| 87 | mensagem-de-deus-para-uma-pessoa-especial | OpenAI | 1260 | 15 |
| 77 | mensagem-de-deus-para-whatsapp-imagens-lindas | DeepSeek | 1528 | 15 |
| 175 | mensagem-de-deus-quando-estamos-triste | DeepSeek | 1625 | 15 |
| 79 | mensagem-de-deus-quando-tudo-parece-perdido | DeepSeek | 1308 | 13 |
| 110 | mensagem-de-deus-que-acalma-o-coracao | OpenAI | 1064 | 15 |
| 61 | mensagem-de-deus-que-tudo-vai-dar-certo | DeepSeek | 1339 | 14 |
| 176 | mensagem-de-deus-repreendendo-todo-mal | DeepSeek | 1139 | 14 |
| 60 | mensagem-de-deus-sabe-de-todas-as-coisas | DeepSeek | 1525 | 15 |
| 80 | milagre-milagre-milagre-so-jesus-pode-fazer | DeepSeek | 1500 | 12 |
| 177 | milagre-transformacao-da-agua-em-vinho | DeepSeek | 1363 | 15 |
| 71 | oracao-da-deus-e-amor-ao-vivo-agora | DeepSeek | 1847 | 14 |
| 88 | oracao-da-fe-com-missionario-davi-miranda | OpenAI | 1204 | 15 |
| 96 | oracao-da-igreja-pentecostal-deus-e-amor | OpenAI | 1223 | 15 |
| 180 | oracao-forte-nosso-senhor-jesus-cristo | DeepSeek | 1658 | 14 |
| 97 | oracao-forte-tirar-espirito-mal-do-corpo | OpenAI | 1043 | 15 |
| 81 | oracao-milagrosa-de-jesus-das-santas-chagas | DeepSeek | 1318 | 14 |
| 178 | oracao-milagrosa-menino-jesus-de-praga | DeepSeek | 1479 | 15 |
| 98 | oracao-poderosa-ao-menino-jesus-de-praga | OpenAI | 1371 | 15 |
| 82 | oracao-poderosa-ao-sagrado-coracao-de-jesus | OpenAI | 1336 | 15 |
| 179 | oracao-poderosa-por-um-milagre-urgente | DeepSeek | 1098 | 14 |
| 102 | oracao-poderosa-que-deus-atende-na-hora | OpenAI | 1292 | 14 |
| 104 | oracao-que-jesus-fazia-antes-de-dormir | OpenAI | 1127 | 15 |
| 63 | promessa-de-deus-a-abraao-isaque-e-jaco | DeepSeek | 1517 | 12 |
| 89 | promessa-de-deus-a-abraao-terra-prometida | OpenAI | 1065 | 14 |
| 66 | promessa-de-deus-a-davi-sobre-o-trono | DeepSeek | 1479 | 13 |
| 182 | promessa-de-deus-para-vida-sentimental | DeepSeek | 1135 | 15 |
| 99 | promessa-de-deus-sobre-a-terra-prometida | OpenAI | 1306 | 15 |
| 78 | youtube-oracao-forte-para-um-milagre-urgente | DeepSeek | 1381 | 14 |

## Lote R3 — 50 textos (`lote-r3-fe/`)

DeepSeek: 25 · OpenAI: 25 · Palavras: mín 1054 / mediana 1269 / máx 1897 · Links: 11–15

| # fila | Slug | API | Palavras | Links |
|---:|---|---|---:|---:|
| 117 | como-aprender-a-orar-falar-com-deus | DeepSeek | 1067 | 12 |
| 134 | como-orar-a-deus-para-ser-atendido | DeepSeek | 1702 | 12 |
| 118 | como-orar-segundo-a-vontade-de-deus | DeepSeek | 1495 | 15 |
| 160 | como-rezar-gloria-e-o-meu-jesus | OpenAI | 1431 | 15 |
| 153 | deus-amou-o-mundo-de-tal-maneira | OpenAI | 1182 | 12 |
| 119 | deus-lhe-abencoe-ou-deus-te-abencoe | DeepSeek | 1205 | 12 |
| 170 | deus-me-levanta-para-alcancar-montanhas | OpenAI | 1107 | 15 |
| 161 | deus-nao-e-homem-para-que-minta | OpenAI | 1225 | 15 |
| 120 | deus-os-abencoe-ou-deus-os-abencoem | DeepSeek | 1749 | 12 |
| 162 | deus-que-nao-e-homem-pra-mentir | OpenAI | 1183 | 15 |
| 135 | deus-revela-o-oculto-e-o-escondido | DeepSeek | 1604 | 15 |
| 121 | fe-acreditar-que-tudo-vai-dar-certo | DeepSeek | 1113 | 12 |
| 167 | fe-em-deus-que-ele-e-justo | OpenAI | 1235 | 13 |
| 165 | fe-no-pai-que-o-inimigo-cai | OpenAI | 1157 | 11 |
| 166 | fe-pra-quem-nao-foge-a-luta | OpenAI | 1229 | 15 |
| 154 | jejum-de-daniel-o-que-pode-comer | OpenAI | 1343 | 12 |
| 155 | jejum-de-ester-3-dias-como-fazer | OpenAI | 1355 | 12 |
| 136 | jesus-is-the-reason-for-the-season | DeepSeek | 1601 | 12 |
| 149 | jesus-o-homem-que-dividiu-o-tempo | OpenAI | 1055 | 12 |
| 123 | mensagem-de-deus-hoje-para-sua-vida | DeepSeek | 1301 | 15 |
| 138 | mensagem-de-deus-ja-deu-tudo-certo | DeepSeek | 1897 | 13 |
| 164 | mensagem-de-deus-no-dia-de-hoje | OpenAI | 1276 | 15 |
| 139 | mensagem-de-deus-para-hoje-a-noite | DeepSeek | 1213 | 15 |
| 173 | mensagem-de-deus-para-jovens-catolicos | OpenAI | 1378 | 15 |
| 124 | mensagem-de-deus-para-perfil-do-zap | DeepSeek | 1117 | 15 |
| 125 | mensagem-de-deus-para-status-do-zap | DeepSeek | 1054 | 13 |
| 140 | mensagem-de-deus-para-um-bom-parto | DeepSeek | 1719 | 14 |
| 174 | mensagem-de-deus-para-watsapp-whatsapp | OpenAI | 1252 | 15 |
| 126 | mensagem-de-deus-que-toca-o-coracao | DeepSeek | 1600 | 14 |
| 150 | mensagem-de-deus-que-tocam-a-alma | OpenAI | 1263 | 15 |
| 171 | mensagem-de-deus-segundo-baruch-spinoza | OpenAI | 1130 | 15 |
| 115 | mensagem-de-deus-tarda-mas-nao-falha | DeepSeek | 1826 | 14 |
| 141 | mensagem-de-deus-tudo-no-seu-tempo | DeepSeek | 1411 | 13 |
| 127 | mensagem-de-deus-tudo-vai-dar-certo | DeepSeek | 1263 | 15 |
| 128 | mensagem-de-deus-tudo-vai-ficar-bem | DeepSeek | 1439 | 15 |
| 129 | mensagem-de-deus-vai-dar-tudo-certo | DeepSeek | 1295 | 12 |
| 130 | mensagem-de-deus-vai-ficar-tudo-bem | DeepSeek | 1691 | 15 |
| 151 | milagre-so-se-vive-nao-se-explica | OpenAI | 1432 | 12 |
| 143 | oracao-de-gratidao-a-deus-por-tudo | OpenAI | 1197 | 15 |
| 131 | oracao-do-gloria-a-deus-nas-alturas | DeepSeek | 1382 | 14 |
| 144 | oracao-forte-da-igreja-deus-e-amor | OpenAI | 1210 | 15 |
| 145 | oracao-para-dormir-em-paz-com-deus | OpenAI | 1068 | 15 |
| 157 | promessa-de-deus-a-abraao-e-sara | OpenAI | 1186 | 14 |
| 132 | promessa-de-deus-a-davi-sobre-jesus | DeepSeek | 1374 | 15 |
| 158 | promessa-de-deus-com-o-arco-iris | OpenAI | 1210 | 14 |
| 133 | promessa-de-deus-para-jose-do-egito | DeepSeek | 1109 | 14 |
| 159 | promessa-de-deus-para-o-seu-povo | OpenAI | 1302 | 12 |
| 146 | promessa-de-deus-sobre-o-arco-iris | OpenAI | 1181 | 15 |
| 147 | uma-promessa-de-deus-para-mim-hoje | OpenAI | 1310 | 15 |
| 116 | uma-promessa-de-deus-para-minha-vida | DeepSeek | 1275 | 11 |

## Arquivos de trabalho

- Scripts, prompts, logs e auditoria: `producao-radar/.work-r2r3/` (`prep.py`, `build_gen.py`, `normalize.py`, `final_fix.py`, `topup.py`, `audit.py`, `audit.json`, `selecao.json`, `gen.log`).
- Versões retiradas por colisão com o R1 (7 textos + 1 playback): `producao-radar/.work-r2r3/descartados-colisao-r1/`.
- **Nada foi publicado.** Os lotes aguardam QC do Ludo + simulador, e a deduplicação dos 9 slugs acima contra o lote R1.
