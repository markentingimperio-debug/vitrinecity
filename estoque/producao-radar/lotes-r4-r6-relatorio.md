# Lotes R4, R5 e R6 do Radar — Relatório de produção (STAGED)

**Data:** 2027-01-01 · **Status: STAGED — nada publicado, nenhum push, nenhum IndexNow.**
**Pastas:** `producao-radar/lote-r4/` (50 textos), `producao-radar/lote-r5/` (50 textos), `producao-radar/lote-r6/` (50 textos).
**Cluster de todos:** "Jesus, Deus e fé (geral)" (nicho fé da fila do Radar — a fé não se esgotou; nenhum tema de plantas foi necessário).

## Resumo executivo

- **150 textos produzidos: 75 DeepSeek + 75 OpenAI (gpt-4.1)** — 25 de cada API por lote, pelas rotas `custom.deploy/bin/chat.py` e `custom.openai/bin/chat.py`, com o prompt v2 de autoridade tópica (mesmo formato dos lotes R1–R3: frontmatter `title`, `meta_description`, `slug`, `cluster`, `api`).
- **Palavras no corpo:** mín 1160 · mediana 1379 · máx 1786 — todos acima do mínimo de ~800.
- **Links internos:** 12 a 15 por página, **1817 links no total, 100% conferidos contra o sitemap AO VIVO** (5.408 URLs baixadas nesta produção) — zero link morto, zero link inventado no resultado final.
- **Auditoria final em disco: 150/150 arquivos aprovados** — frontmatter completo, slug único, resposta direta/acolhida no 1º parágrafo, seção "Perguntas que as pessoas também fazem", seção "Leia também", zero `[SEM DADO]`, zero slug presente no sitemap ao vivo, zero colisão com os lotes R1–R3 staged e com o estoque de 980 textos livres da varredura.
- **Seleção:** fila percorrida na ordem (ordens 1–395 examinadas); 150 livres selecionados e **245 registros pulados** (colisões com o que já existe + ruído da colheita, detalhados abaixo).

## Lote R4 — 50 temas (palavras: mín 1167 · med 1380 · máx 1619)

| # fila | Termo (busca real) | Slug | API | Palavras | Links |
|---:|---|---|---|---:|---:|
| 183 | mensagem de deus agradecendo por tudo | mensagem-de-deus-agradecendo-por-tudo | DeepSeek | 1506 | 12 |
| 184 | mensagem de deus para alguém especial | mensagem-de-deus-para-alguem-especial | DeepSeek | 1415 | 13 |
| 185 | oração poderosa menino jesus de praga | oracao-poderosa-menino-jesus-de-praga | DeepSeek | 1254 | 15 |
| 186 | promessa de deus sobre a ressurreição | promessa-de-deus-sobre-a-ressurreicao | DeepSeek | 1619 | 12 |
| 188 | mensagem de deus mostrando a verdade | mensagem-de-deus-mostrando-a-verdade | DeepSeek | 1531 | 12 |
| 189 | oração forte para um milagre urgente | oracao-forte-para-um-milagre-urgente | DeepSeek | 1455 | 15 |
| 190 | oração milagrosa ao senhor do bonfim | oracao-milagrosa-ao-senhor-do-bonfim | DeepSeek | 1167 | 15 |
| 192 | promessa de deus que estaria conosco | promessa-de-deus-que-estaria-conosco | DeepSeek | 1383 | 15 |
| 197 | mensagem de deus para amiga querida | mensagem-de-deus-para-amiga-querida | DeepSeek | 1335 | 12 |
| 198 | promessa de deus da terra prometida | promessa-de-deus-da-terra-prometida | DeepSeek | 1472 | 12 |
| 201 | promessa de deus no novo testamento | promessa-de-deus-no-novo-testamento | DeepSeek | 1272 | 12 |
| 203 | deus vai na frente abrindo caminho | deus-vai-na-frente-abrindo-caminho | DeepSeek | 1239 | 12 |
| 205 | mensagem de deus abençoe nosso dia | mensagem-de-deus-abencoe-nosso-dia | DeepSeek | 1284 | 15 |
| 206 | mensagem de deus abençoe sua noite | mensagem-de-deus-abencoe-sua-noite | DeepSeek | 1328 | 13 |
| 207 | mensagem de deus gratidão por tudo | mensagem-de-deus-gratidao-por-tudo | DeepSeek | 1181 | 12 |
| 208 | mensagem de deus para irmão doente | mensagem-de-deus-para-irmao-doente | DeepSeek | 1406 | 12 |
| 209 | mensagem de deus te abençoe sempre | mensagem-de-deus-te-abencoe-sempre | DeepSeek | 1408 | 12 |
| 210 | promessa de deus depois do diluvio | promessa-de-deus-depois-do-diluvio | DeepSeek | 1440 | 12 |
| 211 | promessa de deus para nossas vidas | promessa-de-deus-para-nossas-vidas | DeepSeek | 1366 | 12 |
| 212 | promessa de deus para quem obedece | promessa-de-deus-para-quem-obedece | DeepSeek | 1308 | 12 |
| 213 | credo ao sagrado coração de jesus | credo-ao-sagrado-coracao-de-jesus | DeepSeek | 1321 | 12 |
| 214 | deus de aliança deus de promessas | deus-de-alianca-deus-de-promessas | DeepSeek | 1412 | 12 |
| 217 | deus usa os loucos para confundir | deus-usa-os-loucos-para-confundir | DeepSeek | 1402 | 12 |
| 220 | mensagem de deus abençoe sua vida | mensagem-de-deus-abencoe-sua-vida | DeepSeek | 1558 | 12 |
| 221 | mensagem de deus contra o inimigo | mensagem-de-deus-contra-o-inimigo | DeepSeek | 1543 | 12 |
| 222 | mensagem de deus esta no controle | mensagem-de-deus-esta-no-controle | OpenAI | 1380 | 12 |
| 223 | mensagem de deus falando com você | mensagem-de-deus-falando-com-voce | OpenAI | 1262 | 12 |
| 224 | mensagem de deus inicio de semana | mensagem-de-deus-inicio-de-semana | OpenAI | 1293 | 12 |
| 225 | mensagem de deus mensagem de deus | mensagem-de-deus-mensagem-de-deus | OpenAI | 1281 | 12 |
| 226 | mensagem de deus reflexão da vida | mensagem-de-deus-reflexao-da-vida | OpenAI | 1407 | 12 |
| 227 | mensagem de deus renova as forcas | mensagem-de-deus-renova-as-forcas | OpenAI | 1380 | 12 |
| 228 | milagre que só deus poderia fazer | milagre-que-so-deus-poderia-fazer | OpenAI | 1254 | 12 |
| 229 | oração de jesus das santas chagas | oracao-de-jesus-das-santas-chagas | OpenAI | 1420 | 12 |
| 230 | oração do nosso senhor dos passos | oracao-do-nosso-senhor-dos-passos | OpenAI | 1286 | 12 |
| 231 | promessa de deus não tem validade | promessa-de-deus-nao-tem-validade | OpenAI | 1390 | 12 |
| 233 | deus habita no meio dos louvores | deus-habita-no-meio-dos-louvores | OpenAI | 1436 | 12 |
| 234 | jesus eu quero declarar teu nome | jesus-eu-quero-declarar-teu-nome | OpenAI | 1328 | 12 |
| 235 | jesus lava os pés dos discípulos | jesus-lava-os-pes-dos-discipulos | OpenAI | 1375 | 12 |
| 236 | jesus manso e humilde de coração | jesus-manso-e-humilde-de-coracao | OpenAI | 1524 | 12 |
| 237 | mensagem de deus abençoe seu dia | mensagem-de-deus-abencoe-seu-dia | OpenAI | 1319 | 12 |
| 238 | mensagem de deus para uma pessoa | mensagem-de-deus-para-uma-pessoa | OpenAI | 1547 | 12 |
| 239 | mensagem de deus reflexão do dia | mensagem-de-deus-reflexao-do-dia | OpenAI | 1450 | 12 |
| 240 | mensagem de deus você vai vencer | mensagem-de-deus-voce-vai-vencer | OpenAI | 1305 | 12 |
| 241 | mensagem para quem zomba de deus | mensagem-para-quem-zomba-de-deus | OpenAI | 1273 | 12 |
| 242 | milagre que a hóstia virou carne | milagre-que-a-hostia-virou-carne | OpenAI | 1224 | 12 |
| 243 | oração do nosso senhor do bonfim | oracao-do-nosso-senhor-do-bonfim | OpenAI | 1329 | 12 |
| 244 | oração forte para falar com deus | oracao-forte-para-falar-com-deus | OpenAI | 1340 | 12 |
| 245 | oração jesus cristo rei do mundo | oracao-jesus-cristo-rei-do-mundo | OpenAI | 1390 | 12 |
| 246 | pai nosso foi ensinado por jesus | pai-nosso-foi-ensinado-por-jesus | OpenAI | 1305 | 12 |
| 247 | promessa de deus em nossas vidas | promessa-de-deus-em-nossas-vidas | OpenAI | 1556 | 12 |

## Lote R5 — 50 temas (palavras: mín 1163 · med 1409 · máx 1727)

| # fila | Termo (busca real) | Slug | API | Palavras | Links |
|---:|---|---|---|---:|---:|
| 248 | promessa de deus para os gentios | promessa-de-deus-para-os-gentios | DeepSeek | 1419 | 12 |
| 250 | deus não faz acepção de pessoas | deus-nao-faz-acepcao-de-pessoas | DeepSeek | 1449 | 12 |
| 253 | mensagem de deus agora para mim | mensagem-de-deus-agora-para-mim | DeepSeek | 1727 | 12 |
| 254 | mensagem de deus hoje para você | mensagem-de-deus-hoje-para-voce | DeepSeek | 1456 | 12 |
| 255 | mensagem de deus para os idosos | mensagem-de-deus-para-os-idosos | DeepSeek | 1432 | 12 |
| 256 | mensagem de deus para uma amiga | mensagem-de-deus-para-uma-amiga | DeepSeek | 1447 | 12 |
| 257 | mensagem do amor de deus igreja | mensagem-do-amor-de-deus-igreja | DeepSeek | 1430 | 12 |
| 260 | oração do menino jesus de praga | oracao-do-menino-jesus-de-praga | DeepSeek | 1426 | 12 |
| 261 | oração forte no sangue de jesus | oracao-forte-no-sangue-de-jesus | DeepSeek | 1374 | 12 |
| 262 | oração para pedir perdão a deus | oracao-para-pedir-perdao-a-deus | DeepSeek | 1245 | 12 |
| 263 | promessa de deus feita a abraão | promessa-de-deus-feita-a-abraao | DeepSeek | 1490 | 12 |
| 264 | promessa de deus para os judeus | promessa-de-deus-para-os-judeus | DeepSeek | 1215 | 12 |
| 265 | promessa de deus que se cumpriu | promessa-de-deus-que-se-cumpriu | DeepSeek | 1710 | 12 |
| 266 | promessa de deus vai se cumprir | promessa-de-deus-vai-se-cumprir | DeepSeek | 1363 | 12 |
| 267 | promessa de deus é prego batido | promessa-de-deus-e-prego-batido | DeepSeek | 1491 | 12 |
| 268 | como orar quando esta em jejum | como-orar-quando-esta-em-jejum | DeepSeek | 1280 | 12 |
| 269 | fé a serviço da justiça social | fe-a-servico-da-justica-social | DeepSeek | 1379 | 12 |
| 271 | fé tamanho do grão de mostarda | fe-tamanho-do-grao-de-mostarda | DeepSeek | 1411 | 12 |
| 274 | jesus jesus tu és meu salvador | jesus-jesus-tu-es-meu-salvador | DeepSeek | 1259 | 12 |
| 276 | mensagem de deus hoje para mim | mensagem-de-deus-hoje-para-mim | DeepSeek | 1272 | 12 |
| 277 | mensagem de deus na minha vida | mensagem-de-deus-na-minha-vida | DeepSeek | 1456 | 12 |
| 278 | mensagem de deus para mim hoje | mensagem-de-deus-para-mim-hoje | DeepSeek | 1331 | 12 |
| 279 | mensagem de deus vai te honrar | mensagem-de-deus-vai-te-honrar | DeepSeek | 1513 | 12 |
| 280 | promessa de deus na minha vida | promessa-de-deus-na-minha-vida | DeepSeek | 1632 | 12 |
| 281 | promessa de deus para mim hoje | promessa-de-deus-para-mim-hoje | DeepSeek | 1506 | 12 |
| 282 | promessa de deus para o brasil | promessa-de-deus-para-o-brasil | OpenAI | 1430 | 12 |
| 283 | uma promessa de deus para hoje | uma-promessa-de-deus-para-hoje | OpenAI | 1322 | 12 |
| 285 | benção final da missa de hoje | bencao-final-da-missa-de-hoje | OpenAI | 1232 | 12 |
| 287 | como orar a deus de madrugada | como-orar-a-deus-de-madrugada | OpenAI | 1364 | 12 |
| 288 | deus ja tem um caminho aberto | deus-ja-tem-um-caminho-aberto | OpenAI | 1278 | 12 |
| 289 | deus obrigado por mais um dia | deus-obrigado-por-mais-um-dia | OpenAI | 1367 | 12 |
| 290 | deus quer que todos se salvem | deus-quer-que-todos-se-salvem | OpenAI | 1387 | 12 |
| 291 | deus vai fazer uma coisa nova | deus-vai-fazer-uma-coisa-nova | OpenAI | 1461 | 12 |
| 293 | mensagem de deus cuida de mim | mensagem-de-deus-cuida-de-mim | OpenAI | 1285 | 12 |
| 294 | mensagem de deus de boa tarde | mensagem-de-deus-de-boa-tarde | OpenAI | 1409 | 12 |
| 295 | mensagem de deus não se zomba | mensagem-de-deus-nao-se-zomba | OpenAI | 1524 | 12 |
| 296 | mensagem de deus sobre a vida | mensagem-de-deus-sobre-a-vida | OpenAI | 1281 | 12 |
| 297 | oração forte em nome de jesus | oracao-forte-em-nome-de-jesus | OpenAI | 1335 | 12 |
| 298 | promessa de deus feita a davi | promessa-de-deus-feita-a-davi | OpenAI | 1163 | 12 |
| 299 | promessa de deus feita a jacó | promessa-de-deus-feita-a-jaco | OpenAI | 1201 | 12 |
| 300 | uma promessa de deus para mim | uma-promessa-de-deus-para-mim | OpenAI | 1349 | 12 |
| 303 | como rezar creio em deus pai | como-rezar-creio-em-deus-pai | OpenAI | 1453 | 12 |
| 304 | deus ama quem dá com alegria | deus-ama-quem-da-com-alegria | OpenAI | 1419 | 12 |
| 305 | deus não é homem para mentir | deus-nao-e-homem-para-mentir | OpenAI | 1331 | 12 |
| 306 | deus sabe de todas as coisas | deus-sabe-de-todas-as-coisas | OpenAI | 1439 | 12 |
| 307 | mensagem de deus na sua vida | mensagem-de-deus-na-sua-vida | OpenAI | 1238 | 12 |
| 309 | oração da igreja deus é amor | oracao-da-igreja-deus-e-amor | OpenAI | 1246 | 12 |
| 310 | promessa de deus ao rei davi | promessa-de-deus-ao-rei-davi | OpenAI | 1447 | 12 |
| 311 | promessa de deus vence o mal | promessa-de-deus-vence-o-mal | OpenAI | 1375 | 12 |
| 312 | deus sabe deus ouve deus vê | deus-sabe-deus-ouve-deus-ve | OpenAI | 1517 | 12 |

## Lote R6 — 50 temas (palavras: mín 1160 · med 1362 · máx 1786)

| # fila | Termo (busca real) | Slug | API | Palavras | Links |
|---:|---|---|---|---:|---:|
| 313 | deus te abençoe e te guarde | deus-te-abencoe-e-te-guarde | DeepSeek | 1581 | 12 |
| 314 | fé como um grão de mostarda | fe-como-um-grao-de-mostarda | DeepSeek | 1287 | 12 |
| 315 | jejum que não agrada a deus | jejum-que-nao-agrada-a-deus | DeepSeek | 1583 | 12 |
| 316 | oração de creio em deus pai | oracao-de-creio-em-deus-pai | DeepSeek | 1540 | 12 |
| 317 | oração do creio em deus pai | oracao-do-creio-em-deus-pai | DeepSeek | 1576 | 12 |
| 318 | deus baal nos dias de hoje | deus-baal-nos-dias-de-hoje | DeepSeek | 1535 | 12 |
| 319 | deus leu o que você apagou | deus-leu-o-que-voce-apagou | DeepSeek | 1538 | 12 |
| 322 | fé que pensa razão que crê | fe-que-pensa-razao-que-cre | DeepSeek | 1786 | 12 |
| 324 | deus tem o melhor pra mim | deus-tem-o-melhor-pra-mim | DeepSeek | 1575 | 12 |
| 325 | fé de um grão de mostarda | fe-de-um-grao-de-mostarda | DeepSeek | 1222 | 12 |
| 326 | fé mais fé amor mais amor | fe-mais-fe-amor-mais-amor | DeepSeek | 1319 | 12 |
| 328 | fé que tudo vai dar certo | fe-que-tudo-vai-dar-certo | DeepSeek | 1482 | 12 |
| 329 | promessa de deus o que é | promessa-de-deus-o-que-e | DeepSeek | 1361 | 12 |
| 330 | deus é bom o tempo todo | deus-e-bom-o-tempo-todo | DeepSeek | 1666 | 12 |
| 331 | oração poderosa de jesus misericordioso | oracao-poderosa-de-jesus-misericordioso | DeepSeek | 1518 | 12 |
| 332 | benção apostólica da igreja evangélica | bencao-apostolica-da-igreja-evangelica | DeepSeek | 1618 | 12 |
| 334 | promessa de deus sobre relacionamento | promessa-de-deus-sobre-relacionamento | DeepSeek | 1444 | 12 |
| 336 | promessa de deus significado bíblico | promessa-de-deus-significado-biblico | DeepSeek | 1428 | 12 |
| 337 | milagre eucarístico de buenos aires | milagre-eucaristico-de-buenos-aires | DeepSeek | 1433 | 12 |
| 339 | benção final celebração da palavra | bencao-final-celebracao-da-palavra | DeepSeek | 1683 | 12 |
| 341 | milagre que canonizou carlo acutis | milagre-que-canonizou-carlo-acutis | DeepSeek | 1474 | 12 |
| 344 | mensagem de deus de agradecimento | mensagem-de-deus-de-agradecimento | DeepSeek | 1290 | 12 |
| 345 | mensagem de deus em agradecimento | mensagem-de-deus-em-agradecimento | DeepSeek | 1288 | 12 |
| 346 | mensagem de deus meus sentimentos | mensagem-de-deus-meus-sentimentos | DeepSeek | 1609 | 12 |
| 347 | oração forte de jesus crucificado | oracao-forte-de-jesus-crucificado | DeepSeek | 1469 | 12 |
| 348 | oração poderosa para milagre hoje | oracao-poderosa-para-milagre-hoje | OpenAI | 1241 | 12 |
| 351 | promessa de deus passagem biblica | promessa-de-deus-passagem-biblica | OpenAI | 1509 | 12 |
| 352 | benção apostólica final do culto | bencao-apostolica-final-do-culto | OpenAI | 1235 | 12 |
| 353 | benção final do culto evangélico | bencao-final-do-culto-evangelico | OpenAI | 1263 | 12 |
| 355 | mensagem de deus perfil whatsapp | mensagem-de-deus-perfil-whatsapp | OpenAI | 1282 | 12 |
| 356 | mensagem de deus status whatsapp | mensagem-de-deus-status-whatsapp | OpenAI | 1362 | 12 |
| 357 | oração de jesus pelos discípulos | oracao-de-jesus-pelos-discipulos | OpenAI | 1316 | 12 |
| 358 | oração milagrosa de jesus cristo | oracao-milagrosa-de-jesus-cristo | OpenAI | 1218 | 12 |
| 359 | promessa de deus em deuteronômio | promessa-de-deus-em-deuteronomio | OpenAI | 1160 | 12 |
| 360 | promessa de deus para humanidade | promessa-de-deus-para-humanidade | OpenAI | 1286 | 12 |
| 361 | deus de promessa deus grandioso | deus-de-promessa-deus-grandioso | OpenAI | 1336 | 12 |
| 366 | mensagem de deus para instagram | mensagem-de-deus-para-instagram | OpenAI | 1517 | 12 |
| 367 | mensagem de deus realiza sonhos | mensagem-de-deus-realiza-sonhos | OpenAI | 1258 | 12 |
| 368 | oração poderosa que deus atende | oracao-poderosa-que-deus-atende | OpenAI | 1221 | 12 |
| 372 | promessa de deus sendo cumprida | promessa-de-deus-sendo-cumprida | OpenAI | 1188 | 12 |
| 374 | benção judaica antes de dormir | bencao-judaica-antes-de-dormir | OpenAI | 1242 | 12 |
| 377 | jesus transforma agua em vinho | jesus-transforma-agua-em-vinho | OpenAI | 1313 | 12 |
| 379 | mensagem de deus para refletir | mensagem-de-deus-para-refletir | OpenAI | 1343 | 12 |
| 380 | mensagem de deus para whatsapp | mensagem-de-deus-para-whatsapp | OpenAI | 1380 | 12 |
| 382 | oração de agradecimento a deus | oracao-de-agradecimento-a-deus | OpenAI | 1288 | 12 |
| 383 | oração jesus das santas chagas | oracao-jesus-das-santas-chagas | OpenAI | 1297 | 12 |
| 384 | oração para um milagre urgente | oracao-para-um-milagre-urgente | OpenAI | 1173 | 12 |
| 388 | como orar a deus corretamente | como-orar-a-deus-corretamente | OpenAI | 1374 | 12 |
| 394 | jesus quero declarar seu nome | jesus-quero-declarar-seu-nome | OpenAI | 1233 | 12 |
| 395 | jesus quero declarar teu nome | jesus-quero-declarar-teu-nome | OpenAI | 1446 | 12 |

## Temas pulados na seleção

### Colisões com o que já existe (137 registros — não são ruído, só já têm destino)

- slug já publicado no sitemap ao vivo: **114**
- slug já staged: **23**

### Ruído da colheita (108 registros — pulados com motivo, próximo livre entrou no lugar)

| # fila | Termo | Motivo |
|---:|---|---|
| 1 | credo em cruz inimigo sem luz antes de você me olhar quem me olhou foi jesus | trecho de letra de música (frase de louvor sem intenção de conteúdo) |
| 5 | deus esta aqui aleluia tão certo como ar que eu respiro | trecho de letra de música |
| 9 | jejum intermitente de 18 horas emagrece quantos quilos por semana | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 13 | o plano da promessa de deus walter c kaiser jr | título de livro com autor (busca bibliográfica) |
| 16 | é a promessa de deus o fogo vai descer cifra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 17 | fé na vida fé no homem fé no que virá | trecho de letra de música |
| 20 | jesus you are my peace azeem masih tradução português | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 25 | deus ja tem um caminho aberto pelas aguas cifra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 26 | deus ja tem um caminho aberto pelas aguas letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 28 | o plano da promessa de deus walter kaiser pdf | busca de PDF de livro com autor (busca bibliográfica) |
| 39 | jejum intermitente 16h emagrece quantos quilos por semana | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 40 | jejum intermitente de 7 dias emagrece quantos quilos | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 41 | jejum para ultrassom abdominal total pode tomar café | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 42 | jejum para ultrassom abdominal total pode tomar água | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 43 | youtube debaixo da promessa de deus ângela gonçalves | busca de música por artista (YouTube) |
| 44 | deus nao rejeita oração oração é alimento letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 48 | jesus you are my peace azeem masih tradução | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 50 | jesus thank you for mercy e grace tradução | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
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
| 154 | jejum de daniel o que pode comer | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 155 | jejum de ester 3 dias como fazer | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 156 | jejum uma vez por semana faz bem | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 163 | fé mais fé amor mais amor letra | busca de letra/cifra/tradução de música (guarda genérica) |
| 168 | oração kardecista para afastar maus espiritos | oração kardecista — fora da linha católica do cluster de fé do site |
| 169 | promessa de deus ivonaldo albuquerque letra | busca de letra/cifra/tradução de música (guarda genérica) |
| 172 | jejum recomendado para exame de sangue | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 181 | promessa de deus lea mendonça playback | busca de playback de música |
| 187 | deus de promessa kellen byanca letra | busca de letra de música |
| 191 | pesqueiro promessa de deus onde fica | pesqueiro (local comercial) — termo fora do nicho fé |
| 193 | jejum exame de sangue quantas horas | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 194 | jesus quero declarar teu nome cifra | busca de cifra de música |
| 195 | jesus quero declarar teu nome letra | busca de letra de música |
| 196 | mensagem de chico xavier sobre deus | mensagem espírita (Chico Xavier) — fora da linha católica do site |
| 199 | promessa de deus lea mendonça cifra | busca de cifra de música |
| 200 | promessa de deus lea mendonça letra | busca de letra de música |
| 202 | benção tem acento circunflexo no e | pergunta de ortografia/gramática, fora do nicho fé |
| 204 | jesus seria de esquerda ou direita | termo de política partidária, fora da linha editorial de fé do site |
| 215 | deus de promessa grace zola cifra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 216 | deus de promessa grace zola letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 218 | jejum ajuda a desinflamar o corpo | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 219 | jejum maximo para exame de sangue | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 232 | benção que não tem fim partitura | busca de partitura de música |
| 249 | benção que não tem fim playback | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 251 | jejum sexta feira até que horas | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 252 | jesus you are my peace tradução | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 258 | milagre na cela 7 onde assistir | busca de filme ('onde assistir') |
| 259 | milagre na rua 34 onde assistir | busca de filme ('onde assistir') |
| 270 | fé humana e fé divina emmanuel | tema espírita (Emmanuel/Chico Xavier) — fora da linha católica do site |
| 272 | jejum antes de exame de sangue | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 273 | jesus be the name em português | busca de tradução de título de música |
| 275 | karaokê benção que não tem fim | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 284 | youtube benção que não tem fim | busca de música (YouTube) |
| 286 | bençãos que não tem fim letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 292 | jejum o que acontece no corpo | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 301 | benção que não tem fim cifra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 302 | benção que não tem fim letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 308 | milagre km 100 caminho da fe | termo de evento/local específico (Caminho da Fé), sem intenção clara de conteúdo de fé |
| 320 | fe y esperanza es lo mismo | busca em espanhol, fora do idioma do site |
| 321 | fé acima do medo em inglês | busca de tradução (frase em inglês) |
| 323 | jejum faz bem para o corpo | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 327 | fé pra quem é forte letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 333 | jejum hemograma completo quantas horas | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 335 | jejum para ultrassom abdominal total | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 338 | warwick benção do inverno prestigio | termo de jogo eletrônico (League of Legends), fora do nicho |
| 340 | jesus alegria dos homens partitura | busca de partitura de música |
| 342 | oração xamanica ao grande espírito | oração xamânica — fora da linha católica do site |
| 343 | deus de promessas musica catolica | busca de música |
| 349 | pesqueiro promessa de deus tuiuti | pesqueiro (local comercial) — termo fora do nicho fé |
| 350 | promessa de deus marquinhos gomes | busca de música por artista |
| 354 | fé cega faca amolada significado | trecho de letra de música (busca de significado da frase) |
| 362 | deus de promessa kemilly santos | busca de música por artista |
| 363 | jejum faz perder massa muscular | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 364 | jesus girl franni cash tradução | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 365 | louvor deus de promessa kemilly | busca de louvor por artista |
| 369 | promessa de deus cassiane letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 370 | promessa de deus letra cassiane | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 371 | promessa de deus letra ivonaldo | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 373 | benção joão de deus fluminense | termo ambíguo ligado a figura controversa (João de Deus), fora da linha do site |
| 375 | deus de promessa kemilly letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 376 | jejum absoluto pode tomar água | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 378 | kellen byanca deus de promessa | busca de música por artista |
| 381 | milagre fundo de quintal cifra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 385 | promessa de deus música gospel | busca de música gospel |
| 386 | promessa de deus nome feminino | busca de nome de bebê, fora do conteúdo de fé do site |
| 387 | ww benção do inverno prestigio | termo de jogo eletrônico (League of Legends), fora do nicho |
| 389 | deus de obras completas letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 390 | deus não rejeita oração letra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 391 | jejum biblico pode tomar agua | tema de jejum/saúde fora do nicho fé (guarda genérica) |
| 392 | jesus is coming back tradução | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |
| 393 | jesus meu primeiro amor cifra | busca de letra/cifra/tradução/playback/partitura de música (guarda genérica) |

## Exceções e correções durante a produção

1. **DeepSeek devolvia conteúdo vazio com `--max-tokens 6000`:** a chamada consumia o teto inteiro em tokens de raciocínio (`reasoning_tokens: 6000/6000`, 0 palavras de conteúdo) — reproduzido e medido no item 183. Correção: chamadas **sem `--max-tokens`** nas duas APIs; o mesmo prompt passou a voltar completo (1.288 palavras). Foi a causa das 3 tentativas vazias do teste inicial do lote.
2. **Reinício do serviço da VM no meio da 1ª rodada:** o processo de geração morreu com 9 arquivos prontos. Recuperação: rodada relançada com o script retomável (pula arquivos já válidos) — nenhum texto se perdeu e nenhum foi gerado em duplicidade.
3. **Links inventados quase-certos (5 textos da 1ª rodada):** a API trocou/encurtou URLs reais (ex.: `/fe/mensagem-deus-no-dia-de-hoje.html`, inexistente). Correção determinística, sem regenerar: link fora do sitemap vira texto puro (âncora preservada) e o "Leia também" é completado com URLs reais até ≥10 links. A mesma trava (`strip_bad_links`) entrou no pipeline — da retomada em diante, **zero arquivos inválidos**.
4. **Normalização estrutural (1 arquivo):** `pai-nosso-foi-ensinado-por-jesus` veio com o título da seção em caixa alta ("Perguntas Que As Pessoas Também Fazem"); canonizado pra forma padrão da casa.
5. **Temas-frase de música mantidos como reflexão:** seguindo o critério dos lotes R1–R3, buscas que são títulos/frases de louvor sem pedido de letra/cifra (ex.: "deus de aliança deus de promessas") viraram páginas de reflexão ORIGINAL — o prompt proíbe reproduzir letra de música. Já pedidos explícitos de letra, cifra, partitura, playback ou tradução foram pulados como ruído (tabela acima).

**Nada foi publicado.** Os 150 textos estão staged nas pastas dos lotes, aguardando QC + simulador de objeções do Ludo.
