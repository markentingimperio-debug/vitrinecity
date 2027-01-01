# Levantamento de farmácias — Onda 1 (Vitrine City)

Data: 2027-01-01 · Pedido: contagem por cidade das farmácias reais da onda 1, pra integração no diretório vitrinecity.com.

## Contagem por cidade

| Cidade | Encontradas | Já com página | Faltantes |
|---|---|---|---|
| Goiânia | 344 | 4 | 340 |
| Aparecida de Goiânia | 131 | 0 | 131 |
| Anápolis | 156 | 2 | 154 |
| Silvânia | 12 | 3 | 9 |
| Vianópolis | 6 | 0 | 6 |
| **TOTAL onda 1** | **649** | **9** | **640** |

## Metodologia

- Ferramenta: `local-search` (base de lugares), 99 chamadas de busca salvas em `raw/`.
- Por cidade: buscas por categoria ("farmácias", "drogarias", "farmácia 24 horas"), por redes (Drogasil, Droga Raia, Pague Menos, Drogaria Rosário, Pacheco, Farmácia Artesanal, Ultrafarma etc.) e, em Goiânia/Anápolis/Aparecida, buscas divididas por bairros/setores (52 recortes em Goiânia, 20 em Anápolis, 16 em Aparecida) com raio de 4 km, porque a busca pela cidade inteira retorna lista parcial.
- Filtro: só entrou quem a fonte classifica como farmácia/drogaria (categoria primária `pharmacy`) ou cujo nome é inequivocamente de farmácia/drogaria/rede conhecida.
- Deduplicação por `place_id` (1.281 retornos duplicados removidos de 2.946 resultados brutos); sem `place_id`, por nome+endereço normalizados.
- Fechadas permanentemente: a fonte não marcou nenhuma das encontradas como fechada permanentemente (0 descartes por esse motivo).
- Cruzamento com o site: conferido direto no repo publicado (`app/public/diretorio/.../lojas/`), casando nome + endereço da página ao vivo.

## Limites honestos da cobertura

- A contagem **não é o universo absoluto**: cada chamada da busca tem teto de retorno e a divisão por bairros reduz, mas não elimina, perdas. Farmácias muito novas, sem ficha na base de lugares ou em bairros não recortados podem ter ficado de fora.
- Cobertura estimada (estimativa do Ludo pelo método, não medição oficial): Silvânia e Vianópolis **quase completas** (cidades pequenas, busca pela cidade inteira cobre bem; 12 e 6 lojas são plausíveis pro porte). Anápolis **~60–75%**. Aparecida de Goiânia **~55–70%**. Goiânia **~50–65%** (maior cidade, mais bairros e mais lojas por recorte).
- Campos vazios na fonte ficam como "não encontrado", nunca inventados: 63 sem telefone, 16 sem endereço, 422 sem bairro identificado no endereço da fonte.
- Ruídos conhecidos da fonte: endereços às vezes truncados/malformados; em Silvânia, a Drogaria Visão da Av. Dom Bosco, 1436 aparece com o mesmo telefone da Farmácia Rede União (+556233323226) — conferir antes de publicar essa ficha. Duas unidades da Drogaria Visão em Silvânia (nº 819 e nº 1436) podem ser mudança de endereço da mesma loja.
- Inclui 1 farmácia pública municipal (Farmácia Básica Municipal de Silvânia) — é farmácia real na base, mas não é comércio; decidir se entra no diretório comercial.

## Observação sobre o estado atual do site

A tarefa partia de 8 páginas de farmácia no ar. Conferindo o repo, há **9**: além das 8 listadas, existe a página da **Rede Drogavaz (Av. Mario Ferreira, 85, Silvânia)**. Páginas de setor de farmácias existem só em Goiânia e Anápolis (conferido no repo); Aparecida, Silvânia e Vianópolis ainda não têm página de setor.

## Fora do escopo (apareceram nas buscas da região metropolitana, fora das 5 cidades)

- CD Pague Menos — Hidrolândia (place_id 1006716666665625)
- Drogaria Galvão — Senador Canedo (place_id 3264248083816312)
- Drogaria Júlio Pina — Senador Canedo (place_id 1296786218319649)
- Drogaria Solução 3 Vila Galvão- Farmácia-Medicamentos, Perfumaria, Entrega a domicílio, Farmácia perto — Senador Canedo (place_id 1378349356872958)
- Drogaria Goiás — Trindade (place_id 1301273591111123)

## Goiânia — 344 farmácias (4 já com página, 340 faltantes)

| Nome | Endereço | Bairro | Telefone | Página no ar? | place_id |
|---|---|---|---|---|---|
| A Farmacêutica | Av. Itacaré, Quadra 07 - Lote 21 | Lote 21 | +5562995792207 | nao | 5256051247829041 |
| Central Farmácia | Avenida Mal Deodoro, 36 | não encontrado | +556235796700 | nao | 769223584123163 |
| Droga já | Av. Anhanguera, 4580 | não encontrado | +556232255204 | nao | 350303180491342 |
| Droga Med | Av Gercina Borges Teixeira, 3083 - Qd 126, Lt 12A conjunto vera cruz 2, Av. Gercina Borges Teixeira, 3083 | Qd 126, Lt 12A conjunto vera cruz 2, Av. Gercina Borges Teixeira, 3083 | +5562981242020 | nao | 1251553805947674 |
| Droga Rafa | Av. F, Qd D - Lt. 02 sala 1 | Lt. 02 sala 1 | +556230924600 | nao | 600648182568143 |
| Droga Raia | Av. República do Líbano, 2320 | não encontrado | +5562996619531 | nao | 1135908097975074 |
| Droga Raia | Av. T-7, 788 | não encontrado | +556232518654 | nao | 789815088867276 |
| Droga Raia | Av. 85, 3022 | não encontrado | +5562999880779 | nao | 546618733829795 |
| Drogacunha | Praça da feira, Av. Gercina Borges Teixeira, 2272 | não encontrado | +556235937100 | nao | 745347323408115 |
| Drogagildes Drogarias | Av. Gameleiras, 1923 - Q.X-2 LT06 Sala 2 | Q.X-2 LT06 Sala 2 | +556232299467 | nao | 1131798494749955 |
| DrogaMárys | R. 3, 351 | não encontrado | +556239453737 | nao | 743373604814695 |
| Drogaria Aldeia - Jardim Guanabara | Av. Vera Cruz, 874 | não encontrado | +556232070530 | nao | 6191766490856956 |
| Drogaria Alvoris | Praça da feira - Av. Gercina Borges Teixeira, 2272 | Av. Gercina Borges Teixeira, 2272 | +5562982387918 | nao | 1813031943019319 |
| Drogaria Angelica | Av. Genésiode Limabrito, qd49 lt21 | não encontrado | +556232107352 | nao | 1322236772424721 |
| Drogaria Atheneu | Avenida Parque Atheneu Quadra, 7 | não encontrado | +556232731000 | nao | 415733893718955 |
| Drogaria Barateza | Esquina com a - Av. Belo Horizonte, R. Poços de Caldas | Av. Belo Horizonte, R. Poços de Caldas | +556234136441 | nao | 1267506164551794 |
| Drogaria Barbosa | R. VF-17, n° 211 | não encontrado | +556239976764 | nao | 858168389705367 |
| Drogaria Barbosa | Rua Vf -41, 17 - qd 12 lt 01 | qd 12 lt 01 | +5562994891263 | nao | 1509053709763492 |
| Drogaria Bem Estar | Rua Prof. Alfredo de Castro | não encontrado | +556232824066 | nao | 1130681104185741 |
| Drogaria Benedita | Av. Goiás, 60 | não encontrado | +5562992583644 | nao | 510547595395027 |
| Drogaria Bom Brasil | Av. Pio XII, 544 | não encontrado | não encontrado | nao | 1311678860334858 |
| Drogaria Brasileira | Av. Anhanguera, 5.646 | não encontrado | +5562981259664 | nao | 1611689863560204 |
| Drogaria Brlim | Rua C 0116 - s/n Qd 3 lt 1 | s/n Qd 3 lt 1 | não encontrado | nao | 1202173761311773 |
| Drogaría Bryfarma | Av. Rezende, QUADRA 52 - LOTE 03 | LOTE 03 | +5562996214701 | nao | 1270447576826718 |
| Drogaria Campos | Av. Gercina Borges Teixeira, 5030 | não encontrado | +5562985121616 | nao | 462555820259015 |
| Drogaria Canaa | Av. Inhumas, 166 | não encontrado | +5562991282189 | nao | 2323463221348977 |
| Drogaria Canaã & Recanto do Bosque (Farmácia & Entrega Rápida) | Av. Goiás Norte, 12373 - Qd 16, Lt 25 | Qd 16, Lt 25 | +5562993460366 | nao | 1589342835033118 |
| Drogaria Clik Ofertas | não encontrado | não encontrado | não encontrado | nao | 1138801721077542 |
| Drogaria Digital Farma | Praça Pindorama | não encontrado | +556236379879 | nao | 173344625636795 |
| Drogaria Dionefarma | Farmácia, Drogaria, Perfumaria, Medicamentos Preço Bom, Saúde - Praça Santa Teresinha, 125 - Qd 17 Lt 15 | Qd 17 Lt 15 | +5562992456105 | nao | 446103945122708 |
| Drogaria Disk Farma | Av. São Luiz, 8 - Qd. 04 Lt | Qd. 04 Lt | +556232583536 | nao | 2123606971181933 |
| Drogaria Dízimo | Rua Independência Qd 09 lt 14 | não encontrado | +556235930042 | nao | 1450213055500060 |
| Drogaria do Beco - Vera Cruz Goiânia | Avenida Leopoldo de Bulhões, 133, Qd.OI3, Lt.07 | não encontrado | +556232710309 | nao | 632472791337258 |
| Drogaria Do Desconto | Av. Hamburgo, 54 | não encontrado | +556230924600 | nao | 1349307538931021 |
| Drogaria do Povo | Absay Teixeira Q 67 - s/n Lt12a | s/n Lt12a | +5562984480781 | nao | 862092075782467 |
| Drogaria Dose Única | RUA BOLÍVIA, 268 QD 03 LT 16 SALA 01 | não encontrado | +5562982416106 | nao | 479762271674449 |
| Drogaria DROGABELLA setor campinas | Em frente ao Sup. Tatico de Campinas - R. Pouso Alto, nº 1263 - Qd. 2-A Lt. 01 | Qd. 2-A Lt. 01 | +556232935545 | nao | 4840625532881782 |
| Drogaria Drogabem | Ac. Alameda Câmara Filho, S/N - QD. 132, LT. 21 | QD. 132, LT. 21 | +556236226950 | nao | 497548973383653 |
| Drogaria Drogacetar | R. JC 10, 128-188 | não encontrado | não encontrado | nao | 852350712875668 |
| Drogaria Drogalab | esquina com - Avenida Oeste, 1165, Av. Mal. Rondon, 9 | Avenida Oeste, 1165, Av. Mal. Rondon, 9 | +556232915800 | nao | 947667670679423 |
| Drogaria DROGALE | Rua B16 Qd.36, Rua L-10, N°19 | não encontrado | +5562991540973 | nao | 1276537610092466 |
| Drogaria Drogalife | R. VA-2, 314-344 | não encontrado | +556232052987 | nao | 9258465374189052 |
| Drogaria Drogamais | Av. França, QD 1 - lt 2 | lt 2 | +5562986277220 | nao | 1739857629914952 |
| Drogaria Drogamed Prime | Al. Leopoldo de Bulhões, 1098 - Qd 27A Lt 11 | Qd 27A Lt 11 | +5562991167329 | nao | 2387418898268938 |
| Drogaria Drogamedica | Av. Berlim, 1144 | não encontrado | não encontrado | nao | 977299017619141 |
| Drogaria Drogana's | Av. Rio Verde, 7908 | não encontrado | +5562984875645 | nao | 583079139935773 |
| Drogaria Droganna | Av. Morais Jardim, N° 323 - Qd233 Lt14 | Qd233 Lt14 | +556236382961 | nao | 1551384022496010 |
| Drogaria Drogasur - Goiânia | Esquina com - Avenida Marechal Rondon, R. Dr. Benjamim Luiz Vieira | Avenida Marechal Rondon, R. Dr. Benjamim Luiz Vieira | +556239200022 | nao | 5083812098396800 |
| Drogaria Drogavale | Av.Perimetral Qd.45 Lt.04 nº 854 St.Campinas | não encontrado | +5562996966151 | nao | 1390049491564845 |
| Drogaria Drogavida | R. Bartolomeu Bueno, Qd 01 Lt 10 | não encontrado | +5562999984580 | nao | 778632176504898 |
| Drogaria Drogazelo | Av. C-104, 1.868 - Qd. 426, Lt. 1, sala 1 | Qd. 426, Lt. 1, sala 1 | +556232862034 | nao | 594723069957346 |
| Drogaria Drogazelo | Avenida Consolação nº 1702 Vila Santa Rita (região Cidade Jardim / Bairro | não encontrado | +5562999406955 | nao | 2689589107894468 |
| Drogaria Drogranossa | R. 25 de Março | não encontrado | +556235170088 | nao | 626279336746959 |
| Drogaria Dú Léo | R. da Divisa, QD.264 - LT.18 | LT.18 | +5562993430303 | nao | 1995904350911012 |
| Drogaria Duofarma | Avenida Interligação Quadra 1, 2 | não encontrado | +556230884245 | nao | 2377903209223495 |
| Drogaria e Farmácia Rosa Popular | Av. Eli Alves Forte, 1987 - Q04 LT13 | Q04 LT13 | +556232934234 | nao | 603813598919158 |
| Drogaria Economize Mais | R. Pedro Araújo Lima, 35 - quadra 29, lote 16 | quadra 29, lote 16 | +556235811042 | nao | 622069119204784 |
| Drogaria Eldorado | R. das Orquídeas, 1921 | não encontrado | +556232560494 | nao | 2666098660445954 |
| Drogaria Encanto Farma | Av. Independência, 3302 - Quadra 171 Lote 01E R07 Loja 451 | Quadra 171 Lote 01E R07 Loja 451 | +5562981145251 | nao | 1861305024610093 |
| Drogaria Encanto Farma | R. 402, 440 | não encontrado | +5562983370991 | nao | 983126897008259 |
| Drogaria Esplendor | Av. Goiás, 5699 | não encontrado | não encontrado | nao | 908996644400253 |
| Drogaria Estação | Av. Oeste, 1337 - quadra g1 lote 13 | quadra g1 lote 13 | +556232297575 | nao | 817351526155824 |
| Drogaria Estar Bem | Av. João Luiz de Almeida, R. Min. Guimarães Natal, 428 - c | c | +556232955638 | nao | 366199515684879 |
| Drogaria Evolução | Av. Dom Eduardo, QD.518 - LT.01 n.10 | LT.01 n.10 | +556232717817 | nao | 586521910858928 |
| Drogaria Extra Mais Farma - Entrega Grátis | Av. Inhumas, QD 18 - Lote 13 N-503 | Lote 13 N-503 | +5562996075959 | nao | 1010677851015321 |
| Drogaria Farma Luz | Av. Central, 258 | não encontrado | +556232100404 | nao | 1134473415008554 |
| Drogaria Farmacenter | Praça Washington | não encontrado | +556232061775 | nao | 2978287655656208 |
| Drogaria Farmael | Av. Lúcio Rebelo, 1414 | não encontrado | +5562981806552 | nao | 1330527398126470 |
| Drogaria Farmalev | Av. T-63, 240 | não encontrado | +556232559930 | nao | 1223982691686363 |
| Drogaria farmalex I Farmácia Delivery | Av. Mangalô, 2541 | não encontrado | +5562996801343 | nao | 2414576198886932 |
| Drogaria Farmana | PC FRANCISCO ALVES DE OLIVEIRA QUADRA158, LOTE 12 LOJA 01 Nº 65 | não encontrado | +5562998046255 | nao | 1031289492370948 |
| Drogaria Farmasil Jardim Nova Esperança | Av. Central, 330 - QD 137, LT 13 | QD 137, LT 13 | +556232713344 | nao | 1080282567459612 |
| Drogaria Farmavic | Rua 25 de Março 1175 - Qd 92 Lt 1 Jd Curitiba 3 | Qd 92 Lt 1 Jd Curitiba 3 | +556220206671 | nao | 1536964493642752 |
| Drogaria Florença | Posto BR - Av. dos Alpes, Quadra 75 - Sl 02 | Sl 02 | +5562991351493 | nao | 1264273084315005 |
| Drogaria Formoso 2 | R. Frei Confalone | não encontrado | +556235937000 | nao | 1377231470082966 |
| Drogaria Gil | R. SC 18, 463 | não encontrado | +556232821355 | nao | 465787213257407 |
| Drogaria Girassol | Avenida Parque Atheneu, s/n Unidade 301, Qd. 06 Lt. 10 | não encontrado | +5562982185400 | nao | 1283823189613083 |
| Drogaria Goiás | Zap (13 - 99720-6868 | não encontrado | +5562995276817 | nao | 1137034531450174 |
| Drogaria Gomes e Gomes | Av. do Povo, s/n - QD.14 LT08 sl2 | QD.14 LT08 sl2 | +556232514099 | nao | 1323746585475291 |
| Drogaria goyafarma | R. Padre Monte | não encontrado | +556236379806 | nao | 595142616460699 |
| Drogaria Guets Pharma | Av. Comercial, 160 - Qd 13 Lt 11 | Qd 13 Lt 11 | +5562998304243 | nao | 1363745041287411 |
| Drogaria Hiper Popular | Av. São Carlos, Qd. nº 45, lt 37, sl 01 | não encontrado | +556241417711 | nao | 795945771562559 |
| drogaria hiperdrogas | Av. Otávio Lúcio | não encontrado | +556232297127 | nao | 536376621638268 |
| Drogaria HiperFarma | Rua RP-1, Nº 316, Qd-5 Lt-12 Jardim Belvedere | não encontrado | +5562992513127 | nao | 582202067970535 |
| Drogaria Intermais | Av. Genésio de Lima Brito, 1372 | não encontrado | +5562985468892 | nao | 820692482350347 |
| Drogaria jardins | Rua itauçu Q 03 LT 10 Conjunto Guadalajara | não encontrado | +556232957520 | nao | 2092743671167031 |
| Drogaria Jóia | Av. Rio Branco, 7 | não encontrado | +556232105285 | nao | 5626227610744015 |
| Drogaria Lara | Av. dos Ipês, 1149-1291 | não encontrado | +5562985651241 | nao | 599921941702456 |
| Drogaria Mais Remédios | não encontrado | não encontrado | +556236398333 | nao | 459535833893110 |
| Drogaria Mais Saúde - Farmácia | Av. Carrinho Cunha | não encontrado | +5562995015625 | nao | 361889422806665 |
| Drogaria Mariliza | Av. Aristóteles | não encontrado | +556232732445 | nao | 1220709732103552 |
| drogaria md | Av. Vera Cruz, Quadra 55 - Lt 01 | Lt 01 | +5562984675945 | nao | 5346203545446117 |
| Drogaria Medeiros | jd - Av. Pres. Kennedy, 1312 | Av. Pres. Kennedy, 1312 | +556236394803 | nao | 781612232855170 |
| Drogaria Medfácil | Av. A | não encontrado | +556232655555 | nao | 472158165751981 |
| Drogaria Medfácil | Av. Olinda, nº277 | não encontrado | +556232841808 | nao | 469884447905062 |
| Drogaria MedFácil | R. P-28, 11 | não encontrado | +556232916667 | nao | 1219363461991372 |
| Drogaria Medfácil | Av. Anhanguera, 6392 - Qd 2A | Qd 2A | +556239110300 | nao | 1324783485385103 |
| Drogaria Medfacil | R. Buriti Alegre, 60-142 - Parque Buritis, Trindade | Parque Buritis, Trindade | +556232941919 | nao | 1322115082466155 |
| Drogaria Medfácil | av. caxias, Praça Pindorama, 11 - Q38 l | Q38 l | +556239210807 | nao | 3523961251166968 |
| Drogaria Medfácil | AV SAO LUIZ QC3 LT24 | não encontrado | +5562984812200 | nao | 910945068631894 |
| Drogaria Medfácil, Goiás Norte - Urias Magalhães | Av. Goiás, 5730 | não encontrado | +556230855500 | nao | 844372915419653 |
| Drogaria Medfácil - Jardim Goiás | Av. Fued José Sebba, 1107 | não encontrado | +556235486493 | nao | 9197675963648313 |
| Drogaria MedFácil | Parque Santa Cruz | R. SC 5, 26 | não encontrado | +556236382025 | nao | 948619124319196 |
| Drogaria MedFácil Setor Coimbra - Entrega Grátis | Praça Valter Santos, 364 | não encontrado | +556232333424 | nao | 1157631769213845 |
| Drogaria Medpop | Av. Central, 733 | não encontrado | +556239221966 | nao | 607393657394682 |
| Drogaria Mentes Farma - Conjunto Vera Cruz Goiânia | R. Frei Confalone, 358 | não encontrado | +5562994396666 | nao | 3072142032937003 |
| Drogaria Miranda | não encontrado | não encontrado | não encontrado | nao | 2604713849733279 |
| Drogaria Mix Pharma | Av. Genésio de Lima Brito, 1372 | não encontrado | +5562985468892 | nao | 632401412591088 |
| Drogaria Mix Popular - Entrega Grátis | Av. Nazareth, 1623 - QUADRA 75;LOTE 02 | QUADRA 75;LOTE 02 | +5562995519615 | nao | 1103494678200086 |
| Drogaria Multfarma | Av. Mangalô, 2957 - Qd.01, Lt.32 | Qd.01, Lt.32 | +5562984009692 | nao | 1134111791395788 |
| Drogaria Multfarma | Av. Anhanguera, 2161 | não encontrado | +556239230525 | nao | 1229225707853027 |
| Drogaria Neto | Av. Gercina Borges Teixeira, Qd 22 - Lt 36 | Lt 36 | +5562993163674 | nao | 1038433121379592 |
| Drogaria New Pharma - Entrega Mais Rápida da Região Noroeste de Goiânia | Av. Central, 1374 | não encontrado | +5562994686428 | nao | 1495948011781499 |
| Drogaria NexFarma | R. SC 26, 25 - sala:02, Q.04, L.01 | sala:02, Q.04, L.01 | +5562996507288 | nao | 1299460068878470 |
| Drogaria Nossa Rede - Unidade Center Pharma | Av. Sen. José Rodrigues de Morais Neto, 1650 | não encontrado | +5562982078585 | nao | 957994539778051 |
| Drogaria Novais | Farmácia , Medicamentos , Remédio , Drogaria , Perfumaria Fraldas , Tele Entregas , Atendimento Farmacêutico - FAvenida Uruguaiana, 683 , Q.52, L.27 | FAvenida Uruguaiana, 683 , Q.52, L.27 | +556232844330 | nao | 3148281202143283 |
| Drogaria Orama | Av. Aderup, 204 | não encontrado | +5562981951592 | nao | 1761408834653363 |
| Drogaria Pacheco | Av. Fued José Sebba, 1462 - qd 78 lt 3 | qd 78 lt 3 | +5562996347130 | nao | 806677992305269 |
| Drogaria Padrão | Praça NS Fátima, 1457 | não encontrado | +556230928431 | nao | 1160097184547927 |
| Drogaria Pharma Brasil | Quadra 134 10, Av. C-12, S/N | não encontrado | +556232472700 | nao | 5747463765266197 |
| Drogaria Plus Farma | Av. C-4, 632 | não encontrado | +556232517971 | nao | 962366878494378 |
| Drogaria Polyfarma | Av. Genésio de Lima Brito, quadra 33 - lote 01 | lote 01 | +5562994555887 | nao | 1243841076706082 |
| drogaria popular | Av. C, 174 | não encontrado | +556235866013 | nao | 1160342621491930 |
| Drogaria Popular | Av. Parque Atheneu, 363 - Lote 14, Unidade 201 | Lote 14, Unidade 201 | +556232849091 | nao | 1093965948202491 |
| Drogaria Preço Bom | Rodovia BR 153 1296 - KM1296 S 30 | KM1296 S 30 | não encontrado | nao | 466570364979994 |
| Drogaria Premium Farma no Bairro Goiá | R. Padre Monte, Qd 26 - Lt 14 | Lt 14 | +5562981811060 | nao | 627997806288082 |
| Drogaria Primavera | Av. Anhanguera, 2479 - 2479St | 2479St | +556232320110 | nao | 2176499935864778 |
| Drogaria Primavera | Av. Laurício Pedro Rasmussen, 893 | não encontrado | +556232320101 | nao | 1151030943176154 |
| Drogaria Pro Saude | Alamenda Contorno, 2914 - Qd.Area Lt.Area | Qd.Area Lt.Area | +556232823477 | nao | 308094501490578 |
| Drogaria Progresso | Farmácia, Drogaria, Perfumaria, Santa Marta, Medicamentos Preço Bom, Saúde, Plus - Av. João Damasceno, 460 | Av. João Damasceno, 460 | +556235865757 | nao | 5199746766819580 |
| Drogaria Provérbios 11 | Avenida Gercina Borges Teixeira 3248, Quadra QR173, Lote 01, Sala 01, Conjunto Vera Cruz, Goiânia - GO, CEP 74.493-060 Conjunto Vera Cruz 2 | GO, CEP 74.493-060 Conjunto Vera Cruz 2 | +5562991282338 | nao | 9354579531269886 |
| Drogaria Qualifarma | Av. Guarapari, 763 | não encontrado | +5562996417657 | nao | 832461137814808 |
| Drogaria Queiroz | Rua 25 De Março Qd 01 Lt03 | não encontrado | +5562991303816 | nao | 499947079801214 |
| Drogaria Ramos | R. 2012 Unidade 201, Sala 01 a 04 | não encontrado | +5562996643714 | nao | 602452322032096 |
| Drogaria Real Farma | R. das Orquídeas, QD. CP-20 LT. 20, Nº 1921 | não encontrado | +556232122142 | nao | 618688044019712 |
| Drogaria Rede Farma Sudoeste | R. Luiz de Matos, 1471 - 75) 9877-8715 | 75) 9877-8715 | +5562992612335 | nao | 1390257945675336 |
| Drogaria Rede Leofarma | Praça da Bandeira, Qd 31 - Lt 10 | Lt 10 | +5562994722682 | nao | 425540632952251 |
| Drogaria Rede Vida | Av. Paranaíba | não encontrado | +556239213773 | nao | 3540016192797503 |
| Drogaria Rocha | não encontrado | não encontrado | +556232580606 | nao | 1015392375800159 |
| Drogaria Rodrigues | R. PH 6, 382 - Qd 13 Lt 01 | Qd 13 Lt 01 | +5562992583511 | nao | 931538949124702 |
| Drogaria - Rubi Farma | Av. Central, 641 | não encontrado | +5562981797825 | nao | 992315202743223 |
| Drogaria Saluti | R. Frei Confalone, 512 | não encontrado | +5562982633226 | nao | 1135750251349070 |
| Drogaria Santa Paula | não encontrado | não encontrado | não encontrado | nao | 579750894959559 |
| Drogaria Santo Remédio | Av. Leopoldo de Bulhões, 129 | não encontrado | +556232710309 | nao | 630457672681572 |
| Drogaria Santos e Lima | Av. Circular, 25 | não encontrado | +556232413527 | nao | 3895950860620289 |
| Drogaria São Benedito | Av. Universitária, 1670 | não encontrado | +556232610628 | nao | 1641518559828210 |
| Drogaria sao felix ltda | Praça Valter Santos, 364 | não encontrado | +556232333424 | nao | 1468573197816702 |
| Drogaria São Paulo | Av. Rio Verde, S/N | não encontrado | +556239148998 | nao | 1538552294982742 |
| Drogaria São Paulo | av e,s/n , quadrab5 lote 01e - jd goias goiania / GOCEP: | jd goias goiania / GOCEP: | +556239417563 | nao | 1910794652931763 |
| Drogaria São Paulo | AVENIDA RUA DO LIBANO, S/N - QUADRADE8 LT 23/24 | QUADRADE8 LT 23/24 | +556236361344 | nao | 1973382186703069 |
| Drogaria SÃO Paulo | R. T-61, 86 | não encontrado | +556239899891 | nao | 2200897303974784 |
| Drogaria São Salvador | Rua Sessenta e Oito, 453 | não encontrado | +556232258100 | nao | 1210633699782116 |
| Drogaria São Simão | Av. Pres. Kennedy, 1648 - quadra 50 lote 4 | quadra 50 lote 4 | +556232056349 | nao | 950634810007617 |
| Drogaria Sara Farma  | R. RB 1, 150 | não encontrado | +5562993598890 | nao | 613216180625448 |
| Drogaria + saúde | R. 3, Qd 69 - Lt 13 | Lt 13 | +556232953302 | nao | 1445676883297869 |
| Drogaria Saúde Certa | Av. César Lattes | não encontrado | +556230301202 | nao | 823918940193006 |
| Drogaria Saúde em Dia | Av. Eng. Fuad Rassi, 1429 | não encontrado | +556231007890 | nao | 1601996687118578 |
| Drogaria Saúde Farma | R. Nossa Sra. da Conceição | não encontrado | +556230886666 | nao | 4776898405745497 |
| Drogaria Saúde Mais | Av. Nerópolis, quadra 2 lote 1 sala 3 | não encontrado | +5562995289949 | nao | 1010661893983863 |
| Drogaria Silva | Rua Noel Rosa, Qd 126 - Lt 8b número 598 | Lt 8b número 598 | +5562984050706 | nao | 577661861171407 |
| Drogaria Social | Av. Pio XII, 126 | não encontrado | +556232958227 | nao | 962034681550324 |
| Drogaria sousa | Av. Francisco Magalhães, 580 | não encontrado | +556235395359 | nao | 522266550872278 |
| Drogaria Tudo Farma | Ao lado do Posto Ipiranga - AV: São Francisco, N° 1014 - Qd: 43 Lt: 62 | Qd: 43 Lt: 62 | +5562982005052 | nao | 1993378431404655 |
| Drogaria Unifarma | R. Itajubá, 201 | não encontrado | não encontrado | nao | 1061315200085276 |
| Drogaria Vieira Gomes | Av. Leopoldo de Bulhões, 1660 - Qd 105 lt 1 | Qd 105 lt 1 | não encontrado | nao | 1117290399726513 |
| Drogaria Vital | Av. Parque Atheneu, 811 - UNIDADE 203 L 21 | UNIDADE 203 L 21 | +5562981440808 | nao | 1689150015138439 |
| Drogaria Vital | Rua Da Divisa, Q. 266, L. 46, S/N | não encontrado | +556235178800 | nao | 583448946669174 |
| Drogaria Vitta | Av. Santos Dumond Esq. Av. Goiânia, Qd. 79, Lote 6A, s/n | não encontrado | +556239995027 | nao | 1694677890886626 |
| Drogaria Vitta | Av. São francisco Quadra 33 Lote 51/53 nº 471 | não encontrado | +556239995029 | nao | 1275682596508712 |
| Drogaria Viva Bem | 70, R. Urbâno Berquó, 2 | não encontrado | +556232873044 | nao | 3373939272835044 |
| Drogarias Gifarma | Av. Anápolis, Quadra X-5 Lote 1-E | não encontrado | +556232088080 | nao | 1200621356271201 |
| Drogarias Medbom | 6ª Etapa - Av. Interligação, QD 2 - Lote 01 E 02 | Lote 01 E 02 | +558001569000 | nao | 1461123111070042 |
| Drogarias Medfacil Bueno | esquina com a - Avenida T-8, R. T-30, qdr64 lt 5 | Avenida T-8, R. T-30, qdr64 lt 5 | +556233003689 | nao | 1575429320779796 |
| Drogarias MeskPharma | Av. Anápolis, 2121 | não encontrado | +5562991800304 | nao | 1126302948952423 |
| Drogarias Nossa Rede | não encontrado | não encontrado | não encontrado | nao | 919668356917160 |
| Drogarias Nossa+Rede | Av. C-171, 171 | não encontrado | +556232240589 | nao | 963617555734345 |
| Drogarias Nossa Rede | Av. Goiânia, 854 | não encontrado | não encontrado | nao | 626053479815357 |
| Drogarias Nossa Rede Un Goias 1 | RUA JC 37 ESQ C/ JC 10 QD 76 LT 01 JARDIM CRURITIBA I | não encontrado | +5562995276817 | nao | 1388776280017180 |
| Drogarias Nossa Rede Unid. Radar | R. JC 74, SN - Quadra 153 lote 05 | Quadra 153 lote 05 | +556231428112 | nao | 526916783092773 |
| Drogarias Nossa Rede - Unidade Med Sempre - Bairro Jardim São José | Av. Gercina Borges Teixeira | não encontrado | +5562991754334 | nao | 1091293383812133 |
| Drogarias Pacheco | Av. Rio Verde | não encontrado | +556230851850 | nao | 1835157943893428 |
| Drogarias Pacheco | R. Jose De Melo Q 94, 0 | não encontrado | +5562998385741 | nao | 3395427687260463 |
| Drogarias Pacheco | Av. C-171, 255 - QUADRA 601 LOTE 13 | QUADRA 601 LOTE 13 | +556232591288 | nao | 803453554143248 |
| Drogarias Pacheco | R. T-65, 480 | não encontrado | +556232554553 | nao | 595846152043640 |
| Drogarias Pacheco | Av. Ipanema, 932 QUADRA04 - LOTE 12/13 | LOTE 12/13 | +556232884280 | nao | 730092598161374 |
| Drogarias Pacheco | R. Buriti, 691 | não encontrado | +551132747400 | nao | 1535608457859182 |
| Drogarias Pacheco | R. 109, 354 - QUADRA D LOTE 05 | QUADRA D LOTE 05 | +556239965869 | nao | 1938595596339335 |
| Drogarias Pacheco | Av. E, 455 - Qd B-05 - Lt 01 | Lt 01 | +556230939001 | nao | 1323581718837638 |
| Drogarias Pacheco | Av. 136, 748 - QD245 LT12 | QD245 LT12 | +556234349546 | nao | 581515240092465 |
| Drogarias Pacheco | Av. Assis Chateaubriand, 542 - QUADRAC-5 LOTE 21, 542 | QUADRAC-5 LOTE 21, 542 | +556230925501 | nao | 4207224636229047 |
| Drogarias Pacheco | 5ª Av., 1044 - QUADRA 60 LOTE 13 | QUADRA 60 LOTE 13 | +556239960080 | nao | 621894475997962 |
| Drogarias Pacheco | Av 87, 296 | não encontrado | +5562996673620 | nao | 2001400807747464 |
| Drogarias Pacheco | R. 82, S/N - QUADRA F-13 | QUADRA F-13 | +556232233835 | nao | 750434659565026 |
| Drogarias Pacheco | Av. República do Líbano, 2576 | não encontrado | +556236361344 | nao | 1451625166964858 |
| Drogarias Pacheco | Loteamento - Av. Milão, 1440 | Av. Milão, 1440 | +556235584302 | nao | 1209748599867917 |
| Drogarias Pacheco | Av. Perimetral Norte, EUC 90/91/92, 90 | não encontrado | +556236058271 | nao | 1442413354657469 |
| Drogarias Pacheco | Av. T-9, 3311 | não encontrado | +5562996488952 | nao | 1787196625406667 |
| Drogarias Pacheco | Av. Perimetral Norte, 8303 | não encontrado | +556236058271 | nao | 1343701866310077 |
| Drogarias Pacheco | Av. T-1, 2326 - QUADRA 97 LOTE 09 | QUADRA 97 LOTE 09 | +556232516065 | nao | 1671789503724049 |
| Drogarias Pacheco | Av. T-4, 399 | não encontrado | +5562998602517 | nao | 766938198055002 |
| Drogarias Pacheco | Av. T-2, 133 | não encontrado | +556232869158 | nao | 1888594464873418 |
| Drogarias Pacheco | Av. T-63, 1063 | não encontrado | +556232550921 | nao | 3881545908799707 |
| Drogarias Pacheco | R. 1131, 1131 | não encontrado | +556236397319 | nao | 555221551004050 |
| Drogarias Pacheco | R. 148, 100 | não encontrado | +5562996488952 | nao | 7289657304475784 |
| Drogarias Pacheco | R. 28, 477 | não encontrado | +556239146002 | nao | 4592002881080556 |
| Drogarias Pacheco | R. 250, 16 | não encontrado | +551132747400 | nao | 759211920388049 |
| Drogarias Pacheco | Av. T-15, 560 - QUADRA 134 LOTE 01 | QUADRA 134 LOTE 01 | +556232515993 | nao | 2400889240210077 |
| Drogarias Pacheco | Av. Euríco Viana, 5707 | não encontrado | +551132747400 | nao | 1063476459854782 |
| Drogarias Rafah | Av. Rio Vermelho, s/n | não encontrado | +556232891882 | nao | 655939576086264 |
| Drogarias Ultra Popular | Av. 24 de Outubro, 1129 | não encontrado | +556230935700 | nao | 770510958974303 |
| Drogarias Ultra Popular | Av. Fued José Sebba, 380 - QD L LT 06 | QD L LT 06 | +556236366451 | nao | 1260827298083443 |
| Drogarias Xavier | Av. Goiás, 1051 | não encontrado | +5562999121717 | nao | 616102884300831 |
| Drogarias Xavier Novo Horizonte | Av. César Lattes, 949 | não encontrado | +556239012110 | nao | 2605248843012673 |
| DrogaSHOP | esq. c - Av. Tocantins, R. 4, 678 | Av. Tocantins, R. 4, 678 | +5562996220990 | nao | 3586401374937863 |
| Drogashop São José - Farmácia | Av. Dom Eduardo | não encontrado | +5562994855535 | nao | 1206155837762400 |
| Drogasil | Av. Engler, 30 - Qd. 01 Lt.23 | Qd. 01 Lt.23 | +556232739706 | nao | 648928432762743 |
| Drogasil | R. 10, 248 | não encontrado | +5562996119250 | nao | 3019640941661426 |
| Drogasil | Avenida Vereador José Monteiro Q. 8, 1730 | não encontrado | +5562999176736 | nao | 429235095917565 |
| Drogasil | Av. Goiás, 740 - Quadra 12 Lote 69 E SL 2 | Quadra 12 Lote 69 E SL 2 | +5562998452775 | nao | 3266671686924544 |
| Drogasil | Avenida b, 729 Quadra H 1 Lote 72, Av. B, 729 - 6 | 6 | +5562999076439 | nao | 5403232993123731 |
| Drogasil | Av. B, 50 | não encontrado | +5562999218654 | nao | 623671900194993 |
| Drogasil | Avenida Anhanguera, 6426 | não encontrado | +5562999367968 | nao | 825116700565444 |
| Drogasil | Praça Comendador Germano Roriz, 22 | não encontrado | +5562998465310 | nao | 801523071452910 |
| Drogasil | 5ª Av., 895 - Quadra 48 Lote 19 | Quadra 48 Lote 19 | +5562998539026 | nao | 1284573796162662 |
| Drogasil | Av. República do Líbano, 2320 | não encontrado | +5562996619531 | nao | 2482929951870601 |
| Drogasil | Av. Castelo Branco, 1492 | não encontrado | +5562996052501 | nao | 628738318857927 |
| Drogasil jardim Guanabara esquina com rua carioca | Av. Vera Cruz, 259 | não encontrado | +5562996313064 | nao | 1798118570725521 |
| Drugstore Vera Cruz | Rua Padre Eliezer, 275 Qd Qc17 Lt 09 Na praça da feira Conjunto Vera Cruz I | não encontrado | +556232992399 | nao | 1115348576059435 |
| Farmação Popular | R. 23, 35 - Unidade: 201 | Unidade: 201 | +556232848864 | nao | 1325909798544306 |
| Farmácia | Av. Fued José Sebba, 1184 | não encontrado | não encontrado | nao | 5893751050679708 |
| Farmácia | Av. Inhumas Q 36, 0 | não encontrado | +556232971575 | nao | 1640993520170402 |
| Farmacia | Av. Genésio do Carmo Qd.32 Lt.01 Rio Formoso - Goiânia/Go Cep: | Goiânia/Go Cep: | +556532598456 | nao | 672132801140783 |
| Farmacia | Av. Cubatão, 418-474 | não encontrado | +5562994516232 | nao | 1779880789530406 |
| Farmácia Alme | Av. Sen. José Rodrigues de Morais Neto, 1172 | não encontrado | +556232484200 | nao | 982033377119163 |
| Farmácia Artesanal | Av. Anhanguera, 6409 | não encontrado | +556232677000 | nao | 1023858961663696 |
| Farmácia Artesanal | R. 4, 562 | não encontrado | +556232677000 | sim | 888191734268011 |
| Farmácia Artesanal - Goiânia - Setor Sul | Rua 83, Nº71 | não encontrado | +556232677000 | nao | 757698606029770 |
| Farmácia Artesanal - Goiânia - Setor Sul Drive Thru | Av. Dep. Jamel Cecílio, 1610 - QD F41 LT 200 | QD F41 LT 200 | +556232677000 | nao | 620965292673322 |
| Farmácia Artesanal - Setor Marista | Alameda Cel. Joaquim de Bastos, 299 - Quadra 219 | Quadra 219 | +556232677000 | nao | 3561015977559177 |
| Farmácia Atende Farma - Guanabara | Av. Goiânia, qd 85 - LT 13 | LT 13 | +5562993028722 | nao | 1317602819365592 |
| Farmácia Bronze | R. Lapa, 2-98 | não encontrado | não encontrado | nao | 3959603290990913 |
| Farmácia Bueno | Praça C, Qd 172 - lote 16 | lote 16 | +5562998519591 | nao | 1097792752098287 |
| Farmacia Central | Rua JC- 02 Q. 02 L.02 | não encontrado | +556235956307 | nao | 9310918138970765 |
| Farmácia Chagas | R. Nativo da Natividade, q 35, lote 1 sl 1, n 240 | não encontrado | +5562994961505 | nao | 1215385239043093 |
| Farmácia Chagas | Av. Planície, 1144 | não encontrado | +556232058828 | nao | 1765209547166284 |
| Farmácia Com | R. Padre 16, 72 | não encontrado | +556239202360 | nao | 620207347612529 |
| Farmácia Cruz Verde Santos Dumont | Av. Anhanguera, 15332 | não encontrado | +556230701006 | nao | 1375542976765461 |
| Farmácia da Família | Av. José Inácio Sobrinho, Nº 1344 | não encontrado | +556230915583 | nao | 1336596154180777 |
| Farmácia da pinga | R. P, 25 - Qd 02 | Qd 02 | +14157957171 | nao | 1289279932306605 |
| Farmácia de Insumos e Medicamentos Especiais | R. B, 55 | não encontrado | +556230304079 | nao | 571002425754633 |
| Farmácia de Manipulação Vegeton | R. 24, 175 | não encontrado | +556232252550 | nao | 9182867391773588 |
| Farmácia Deveras | 441, Avenida C, 12 | não encontrado | +5562994765554 | nao | 608969318514632 |
| Farmácia Distrital Oeste | Av. Gercina Borges Teixeira | não encontrado | +556234137318 | nao | 1300374337773493 |
| Farmácia do Bairro | Av. Rio Branco | não encontrado | +5562991045578 | nao | 623614892680063 |
| Farmácia do Trabalhador | Av. Uruguaiana, 627 | não encontrado | +556239310066 | nao | 2728996237489131 |
| Farmácia do Trabalhador | Av. Campos Elísios, 737 | não encontrado | +556232060707 | nao | 1793143241022584 |
| Farmácia do trabalhador | Av. Campos Elísios, 845 | não encontrado | +556232331912 | nao | 584128806759573 |
| Farmácia do Trabalhador | não encontrado | não encontrado | +556232060707 | nao | 602961952339993 |
| Farmácia do Trabalhador, praça do palmito | faça o retorno - Avenida Campos Elísios, Quadra 217 Lote 01, número 739 abaixo da avenida anhanguera, estando na | Avenida Campos Elísios, Quadra 217 Lote 01, número 739 abaixo da avenida anhanguera, estando na | +5562993323540 | nao | 1136184901083484 |
| Farmácia DrogaShop Jardim Atlântico | Av. Independência, N° 1358 - QD. 108, LT. 27/28 | QD. 108, LT. 27/28 | +5562991774427 | nao | 1695477697914340 |
| Farmácia Drogazen | R. Francisco Bontempo, 98 - Qd 03 Lt 16 | Qd 03 Lt 16 | +5562992424425 | nao | 1370345770801579 |
| Farmácia Du Povo | Praça Terminal Isidória | não encontrado | +556232460800 | nao | 5040308809425770 |
| Farmácia e Drogaria Bispo, Av. Goiás - St. Central, Goiânia - GO | Av. Goiás | não encontrado | +5562999121717 | nao | 3159990697493193 |
| Farmácia e Drogaria Canaã - Morada do Sol | Rua da Divisa 810, R. L-01, 64B - Qd 07 | Qd 07 | +5562991544215 | nao | 3010814529260353 |
| Farmácia e Drogaria Droga Rápida | R. Haroldo Barbosa, 2 - Quadra QC51 Lote 08 | Quadra QC51 Lote 08 | +556239230974 | nao | 1513264716036436 |
| Farmacia e Drogaria Droga Ryos | Av. Americano do Brasil, 846 | não encontrado | +5562982820285 | nao | 1708803976471730 |
| Farmacia e Drogaria Droga Ryos | Prç. Ver. Boaventura Moreira de Andrade, 195 - Qd.27 Lt.13 | Qd.27 Lt.13 | +5562982222170 | sim | 716192220309750 |
| Farmácia FarMed | Jardim Curitiba | Goiânia - GO | III - Av. Oriente, Q. 103, L. 20A, 148 | Av. Oriente, Q. 103, L. 20A, 148 | +5562994093893 | nao | 1770106800800680 |
| Farmácia Fito Farmaco | Rua 0145, 34 - qd 63 lt 21 | qd 63 lt 21 | +556232812956 | nao | 523930283401838 |
| Farmácia Goiânia - Drogaria Estar Bem Loja 2 | Av. Eng. Fuad Rassi, 1248 | não encontrado | +556232114982 | sim | 4458508484375678 |
| Farmacia Homeopática São Paulo | R. - 22, 0072 - 193 Qd. 112 | 193 Qd. 112 | +556232293726 | nao | 9085989728151257 |
| Farmácia IAFAS | R. Dos Bombeiros Q 250, 107 | não encontrado | +556234123500 | nao | 26875483732144129 |
| Farmácia Ideal | Av. Barão do R. Branco, 717 | não encontrado | +556232897099 | nao | 728192655696449 |
| Farmácia Leal | Rua Presidente Rodrigues Alves QD66 LT33 N 1043 - St. Faicalville, Goiânia - GO, 74350-115 atendimento&)982313704 | não encontrado | +5562982326102 | nao | 1206813367161239 |
| Farmácia Localize farma | Av. Padre Feijó, 175 | não encontrado | +5562998524026 | nao | 596515269758607 |
| Farmácia Longevitá | Av. D | não encontrado | +5562981168254 | nao | 777132826756379 |
| Farmácia M19 | Goiás | não encontrado | +556232481289 | nao | 1179272141455993 |
| farmácia manipulação | R. Jaraguá, 259 | não encontrado | +5562992920057 | nao | 2074572376303643 |
| Farmácia Modelo - Drogaria (Ao lado da Pão & Companhia) | Av. República do Líbano, 2396 | não encontrado | +556232141666 | nao | 1530443604277653 |
| Farmácia Modelo - Drogaria (Entre o Hotel Castro's e a Richesse) | Av. República do Líbano, 1620 | não encontrado | +556232291966 | sim | 2138883722957034 |
| Farmácia Nossa Guia | R. 74, 535 | não encontrado | +556232242452 | nao | 632242946029567 |
| Farmácia Nossa Senhora Aparecida | R. César Lates, 91 | não encontrado | não encontrado | nao | 28627382963519588 |
| Farmácia Nossa Senhora Aparecida | Avenida César Lates Q 91a, 628 | não encontrado | +556230922333 | nao | 1464820731869474 |
| Farmácia Nova Vila | Avenida Eng Fuad Rassi Q 12, 544 | não encontrado | +556232031818 | nao | 1330288671432099 |
| Farmácia Oásis | Rua | não encontrado | não encontrado | nao | 968358762061167 |
| Farmácia Officinal | Alameda Cel. Joaquim de Bastos, 250 | não encontrado | +556232670300 | nao | 1043858062961594 |
| Farmácia Officinal Filial | Av. Dr. Ismerino Soares de Carvalho, 622 | não encontrado | +556232670300 | nao | 2835756400106359 |
| Farmácia Pacheco | R. Rio Quente, 159 - 159 | 159 | +556239318240 | nao | 1598105328400131 |
| Farmácia Pague Menos | Rua 109, Av. Eng. Eurico Viana, 214 | não encontrado | +556232818163 | nao | 5193766717327668 |
| Farmácia Pague Menos | Alameda Couto Magalhães, 5 - QD. 213, LT. 6 | QD. 213, LT. 6 | +556232551051 | nao | 1063009527673115 |
| Farmácia Pague Menos | Av. Assis Chateaubriand, 1086 - Qd.G5 Lt.8E | Qd.G5 Lt.8E | +556232152548 | nao | 1375574856262828 |
| Farmácia Pague Menos | Avenida T 9, 1174 | não encontrado | +556232516673 | nao | 602503924781685 |
| Farmácia Pague Menos | Avenida 136, R. L-01, 41 - Quadra 49 | Quadra 49 | +556235872347 | nao | 1131839254419160 |
| Farmácia Pague Menos | R. Monte Castelo, 35 - Qd 6 Lt 1 | Qd 6 Lt 1 | +556232472115 | nao | 765685304637457 |
| Farmácia Pague Menos | Av. Olinda, 415 - QD 14 LOTE 1 | QD 14 LOTE 1 | +556240028282 | nao | 535976764952472 |
| Farmácia Pague Menos | R. 10, 180 | não encontrado | +556232244676 | nao | 1090216165229963 |
| Farmacia Pague Menos | Av. B, 17 | não encontrado | +556232257835 | nao | 590007359162669 |
| Farmácia Pague Menos | Av. 85, 594 - Qd 09, Lote 06 | Qd 09, Lote 06 | +556240028282 | nao | 1007945829902059 |
| Farmácia Pague Menos | Av. Portugal, 1148 - Sl 10 | Sl 10 | +556232567855 | nao | 1300575280479208 |
| Farmácia Parque Atheneu | R. Vinte e Um | não encontrado | +556232304601 | nao | 9151735608253472 |
| Farmácia Plenitude | Av. Genésio do Carmo, Quadra 27 - Lote 3 | Lote 3 | +5562996337766 | nao | 1119210525333683 |
| Farmácia Popular | Av. Aristóteles, 489 - Qd:30 Lt:20 Sala 02 | Qd:30 Lt:20 Sala 02 | +556232734598 | nao | 430475285714245 |
| Farmácia Popular | não encontrado | não encontrado | +14157957171 | nao | 1148195590642646 |
| Farmacia Popular | R. 15, 388 | não encontrado | não encontrado | nao | 469136296076239 |
| Farmacia Popular - Menor preço de verdade | R. Vf 66, N° 5 - Q. 50 L. 01 Sala 6 | Q. 50 L. 01 Sala 6 | +5562993632397 | nao | 8092347090818028 |
| Farmácia Preço Baixo | Av. 24 de outubro qd 49 lt 11 n.1100 | não encontrado | +556232919812 | nao | 1128194296691893 |
| Farmácia Ramos | Av. T-13, 845 | não encontrado | +556232804847 | nao | 1400942927059302 |
| Farmácia Ramos - Farmácia de manipulação | Av. Goiás Norte, 845 - S | S | +556232102185 | nao | 755464282362838 |
| Farmácia Reativa | Rua João de Abreu, 343 | não encontrado | +556232153399 | nao | 610444270442166 |
| Farmácia São Marcos | Avenida - R. Dona Florinda | R. Dona Florinda | +5562981878201 | nao | 1553565071773302 |
| Farmacia SeteFarma | Av. Mangalô, 1834 | não encontrado | +5562992508853 | nao | 1565989773860375 |
| Farmácia Universitária | Praça Universitária, 294 | não encontrado | +556232096191 | nao | 1083371262275229 |
| Farmácias Associadas - Drogaria Manancial | Av. D. Terezinha de Morais, 800 | não encontrado | +5562999792399 | nao | 1687409305462876 |
| Farmácias Chagas | Av. Mantiqueira | não encontrado | +556232101807 | nao | 605313358864089 |
| Farmácias Nissei | Alameda do Contorno, 3392 | não encontrado | não encontrado | nao | 1318379586071839 |
| Farmácias Nissei | Al. Emílio Povoa 146, Quadra 64, Lote 08 E 10 | não encontrado | não encontrado | nao | 4195830184053050 |
| Farmácias Nissei | Av. Alphaville Flamboyant, 800 - QUADRA ÁREA, LOTE 02 | QUADRA ÁREA, LOTE 02 | não encontrado | nao | 474757122125138 |
| Farmácias Nissei | R. 61, 270 - Lj 01 | Lj 01 | não encontrado | nao | 1149412223240109 |
| Farmácias Nissei | R. 44, 399 | não encontrado | não encontrado | nao | 2720297348180601 |
| Farmácias Nissei | Av. Assis Chateaubriand, 964 | não encontrado | +5562993338098 | nao | 948203777455564 |
| Farmácias Nissei | Av. Independência, 2895 | não encontrado | não encontrado | nao | 986463496370066 |
| Farmácias Nissei | R. José Hermano, 638 | não encontrado | não encontrado | nao | 1343595690834302 |
| Farmácias Nissei | Av. Pires Fernandes, 154 - Quadra 55-A, Loja 03 | Quadra 55-A, Loja 03 | +554132139335 | nao | 2315852742129833 |
| Farmácias Nissei | Av. T-63, 770 | não encontrado | +5562993307542 | nao | 5316645378418305 |
| Farmácias Nissei | Av. T-63, 1250 | não encontrado | +554132139309 | nao | 1214372436853218 |
| Farmácias Nissei | Av. César Lattes, 766 | não encontrado | não encontrado | nao | 2650047705423326 |
| Farmácias Nissei | Av. Central, 894 | não encontrado | não encontrado | nao | 1068349325253227 |
| Farmácias Nissei | Av. Milão, 1792 | não encontrado | +554132139559 | nao | 491898586917855 |
| Farmácias Nissei | Av. T-7, 216 | não encontrado | não encontrado | nao | 1336519407621390 |
| Farmácias Nissei | Av. T-7, 980 | não encontrado | +554132139651 | nao | 601125212894592 |
| Farmácias Nissei | Av. Rio Branco, 10 - Quadra 01, Lote 2/1 | Quadra 01, Lote 2/1 | +554132139362 | nao | 9711676838852007 |
| Farmácias Pague Menos | Avenida Quinta Avenida, 2145 | não encontrado | +556232024223 | nao | 562544455536342 |
| Farmacias Pague Menos | Avenida Goias, 415 | não encontrado | +556240028282 | nao | 435578241829753 |
| Farmamix Drogaria | Av. Laguna, 1045 | não encontrado | +556232117298 | nao | 601739102586592 |
| FarmaPop Farmácia Drogaria | Av. Anápolis, Qd 03 - Lot 01 | Lot 01 | +556232086298 | nao | 1784355122179866 |
| Fharma Cidadão | R. JC 61, 84 - Quadra 130, Lote 16, Sala 3 | Quadra 130, Lote 16, Sala 3 | +5562993958850 | nao | 847991547254591 |
| Gynfarma | Av. São Luiz, 318 | não encontrado | +556232883790 | nao | 1019557428624672 |
| Homeofarma Farmácia de Manipulação | esq. c - R. 3, R. 24 | R. 3, R. 24 | +556232290654 | nao | 6358034594277716 |
| Medicamentos Populares | R. JC 20-A, 1 | não encontrado | +556235955252 | nao | 744475183482063 |
| MedPopBrasil - Farmácia no Conjunto Vera Cruz | Avenida Frei Confalloni, 731 Q- C46 L-07 - Conjunto Vera Cruz II, conjuto vera cruz, 2 | Conjunto Vera Cruz II, conjuto vera cruz, 2 | +556232991502 | nao | 3278810339030620 |
| MS Drogarias | não encontrado | não encontrado | não encontrado | nao | 958638459119218 |
| Pharmacus Farmácia de Manipulação | R. 8, 527 | não encontrado | +556232126562 | nao | 455757283077415 |
| Pharmus Farmácia de Manipulação e Cosméticos | Rua, 0024 - 220 qd H11 lt | 220 qd H11 lt | +556432421313 | nao | 2075615509856054 |
| Sinus Farma | Av. Gercina Borges Teixeira, 2 | não encontrado | +5562996866669 | nao | 1172860037735226 |

## Aparecida de Goiânia — 131 farmácias (0 já com página, 131 faltantes)

| Nome | Endereço | Bairro | Telefone | Página no ar? | place_id |
|---|---|---|---|---|---|
| Dorgaria menor Preço | Av. Benedito Silvestre de Tolêdo, qd 172 - lt01 sala 01 | lt01 sala 01 | +5562994016775 | nao | 1025663799604965 |
| Droga Nunes | Av. Central, Qd 02 - Lt 20 | Lt 20 | +556232226489 | nao | 5367875953247822 |
| Droga Prime | Av. Irmã Catarina Colavite, 272 | não encontrado | +556232806737 | nao | 800416994381804 |
| Droga Rápida | RUA 05, Av. das Nações, QD.01 - LT.19 | LT.19 | +556235373645 | nao | 729645714761077 |
| Drogaflora | R. Dr. Adail Viana Santana, Quadra 065 - Lote 0015 | Lote 0015 | +5562993434917 | nao | 1027183348773035 |
| Drogamarys | Avenida Paz Q 160, S/N | não encontrado | +5562999680187 | nao | 1440558356356673 |
| DROGARIA | Av. da Liberdade, 857 | não encontrado | +556232488114 | nao | 9835520413159722 |
| Drogaria Ajax | Avenida Dom - Av. Dom Abel Ribeiro, Quadra 30 - Lt. 01 | Lt. 01 | +556235835103 | nao | 606123375503363 |
| Drogaria Amanda | R. 4 Jardim Tiradentes, Quadra 25 - lt 14 | lt 14 | +556235941592 | nao | 1144647603073443 |
| Drogaria AmiFarma | R. 1, S/N - Qd. 19 Lt 01 | Qd. 19 Lt 01 | +5562996261312 | nao | 602771176045396 |
| Drogaria Araújo | Av. Flamingo, Quadra 22 - Lote 8 | Lote 8 | +5562994562696 | nao | 1515980692424855 |
| Drogaria Atacadão | Av. Bela Vista, Qd 15 - Lt 24 | Lt 24 | +5562981159717 | nao | 1896397274551636 |
| Drogaria Bem Estar | Av. W-4, 393-467 | não encontrado | +556230852424 | nao | 1041774101856788 |
| Drogaria Biofarma | Av. União, 4 - Qd 20 Lt | Qd 20 Lt | +556235885756 | nao | 1484601652927519 |
| Drogaria bom preço | Av. W-5, quadra 92 | não encontrado | não encontrado | nao | 1234791651669077 |
| Drogaria Central | Av. C, Quadra 05 Lote 18 | não encontrado | +556235371000 | nao | 473429710810394 |
| Drogaria Cerrado | Com - Rua 10-A, Av. União, s/n - QD 11 LT 06 | QD 11 LT 06 | +556235885323 | nao | 576548720679403 |
| Drogaria Cl | R. José Cândido Queirós, 17 | não encontrado | não encontrado | nao | 942952287542911 |
| Drogaria Clara | Avenida, 08 | não encontrado | +556235372105 | nao | 299013862418911 |
| Drogaria Costa | não encontrado | não encontrado | +556230973096 | nao | 1548491102762689 |
| Drogaria cristal | Av.indepencia qd.02 LT.04 | não encontrado | +556235842700 | nao | 525294872615945 |
| Drogaria Cruz | Av. das Nações, Q40 - L39/40 Sala 3 | L39/40 Sala 3 | +5562995264817 | nao | 575481072142302 |
| Drogaria Descontão | Av. Euclídes da Cunha, QD 02 - lote 03 | lote 03 | +556241020710 | nao | 1242266136541045 |
| Drogaria do Parque | Av. Dom Antônio Ribeiro de Oliveira, Quadra 36,lote 30, S/n - SLS 5-7 | SLS 5-7 | +556232739396 | nao | 391242586448009 |
| Drogaria do Povo Rede 2000 - Entrega ate 14 km,Farmácia Tele Entrega,Farmácia perto de mim,Número de Farmácia | Av. das Acácias, Q.02 - lt.11 | lt.11 | +5562992064822 | nao | 1785262032305643 |
| Drogaria drogão | Avenida Flamingo Q 29 - s/n lt 18 | s/n lt 18 | não encontrado | nao | 404914538287901 |
| Drogaria Drogatem | R. José Cândido Queirós | não encontrado | +5562994785797 | nao | 1678408850114803 |
| Drogaria Drogativa | Rua R4 esq c/Av Central Qd 04 Lt 25 Sala 1e2 | não encontrado | +5562992293292 | nao | 3207259929512839 |
| Drogaria Drogavida | Rua doutor Pedro Ludovico Teixeira, Setor | não encontrado | +5562992840196 | nao | 2014828439020750 |
| Drogaria Drogavista | Rua Aruana qd 27 lt 15 sl 2 | não encontrado | +556230975451 | nao | 457301269597227 |
| Drogaria Drogavit | R. Aruanã, s/n | não encontrado | +5562992497616 | nao | 1243631063042670 |
| Drogaria e Farmácia Decolores | Av. da Alvorada, 24 | não encontrado | +556232845536 | nao | 1307443463910464 |
| Drogaria Escobar | Praça Isabelina Naves Carneiro, Qd. 25 - Lt. 15/16 Sala 04 | Lt. 15/16 Sala 04 | +5562981764449 | nao | 601582862474386 |
| Drogaria Farma Vida | Av. Graça Aranha | não encontrado | +556232280351 | nao | 1316817676128996 |
| Drogaria Farma vida | R. Verona, qd21 - lt05 sala 5 | lt05 sala 5 | +5562991502276 | nao | 3881599928721240 |
| Drogaria FarmaFácil | Av. Bela Vista, qd 21 - lote 15 | lote 15 | +5562985597934 | nao | 3958224701155892 |
| Drogaria Farmathias | c - Av. Independência, 3 lt 11 | Av. Independência, 3 lt 11 | +5562993908300 | nao | 957569229849019 |
| Drogaria FarmaVeiga | Av. Veiga Valle, 503 | não encontrado | não encontrado | nao | 2022798671395175 |
| Drogaria Girassol | Av. Olímpica Qd: 24 Lt:23 | não encontrado | +556232789707 | nao | 2014535872090361 |
| Drogaria Glória Medicamentos e Perfumaria | R. Alfa | não encontrado | +556235484313 | nao | 511724667550344 |
| Drogaria Ideal | Rua r03 | não encontrado | +5562981275871 | nao | 9100358643391642 |
| Drogaria Imperial | R. R-3, Qd. 17 - Lt. 1 | Lt. 1 | +556232839366 | nao | 1359352832234497 |
| Drogaria Independência | Av. Arão de Souza | não encontrado | +5562994016687 | nao | 752314369427513 |
| Drogaria Jardins Pharma | não encontrado | não encontrado | +556235417888 | nao | 1149972513334973 |
| Drogaria Jozy | R. 33, quadra 30 - lote 12 | lote 12 | +5562992330933 | nao | 729785741433101 |
| Drogaria Junior | R. das Gaivotas, 542 | não encontrado | +556232485200 | nao | 1199257247532714 |
| Drogaria Lene Farma | Av. Bela Vista, Q 20 - LOTE 17 | LOTE 17 | +5562981158902 | nao | 3993212854291360 |
| Drogaria Lider | Av. Brasil, Quadra 28 lote 09, Sala 01 e 02 | não encontrado | +556235843584 | nao | 446531640959966 |
| Drogaria Luíza | Av. Dr. Ignácio Xavier da Silva | não encontrado | +5562992774173 | nao | 1308778470155398 |
| Drogaria Marttins | Av. Independência, Qd 04 - LT 01 | LT 01 | +5562994020192 | nao | 9045048292239685 |
| Drogaria Medc Pharma | não encontrado | não encontrado | +556235781829 | nao | 476987521889159 |
| Drogaria Medfácil | Av. Independência, qd 51 - lt 2 | lt 2 | +556230973700 | nao | 5596839717059331 |
| Drogaria Medfácil, Cruzeiro Do Sul - Entrega Grátis | Av. São João, Q.23 - L.56 Sala 03 | L.56 Sala 03 | +5562994687897 | nao | 407694625221544 |
| Drogaria Medfácil St. Santa Luzia - Entrega Grátis | Av. W-5, 1354 | não encontrado | +556235980062 | nao | 1929583824626835 |
| Drogaria Medfácil Vila Brasília | esq. c - Av. São Paulo, Av. Rudá, Quadra 42 - Lote 01 | Lote 01 | +556232802150 | nao | 958102162257468 |
| Drogaria Medfarma | Av. Veiga Valle, 599-689 | não encontrado | +556235497973 | nao | 1072817150004796 |
| Drogaria Menor Preço 24 Horas | Av. Independência, QD. 14 - LT. 11E SL.01 | LT. 11E SL.01 | +5562983307771 | nao | 2102389616946112 |
| Drogaria Mesquita | R. Aruanã | não encontrado | +556236249240 | nao | 3500080603617649 |
| Drogaria Multfarma | R. 11, 1 | não encontrado | +556232885990 | nao | 1119181242350759 |
| Drogaria Paris | esquina com a - Rua Doutor Adail Viana Santana, Av. Copacabana, Qd 48 - Lt. 01 | Lt. 01 | +5562981667739 | nao | 1379990179831574 |
| Drogaria Pedro | Av. Brasil | não encontrado | não encontrado | nao | 1351653913587953 |
| Drogaria Popular | Rua 22 qd 38 lt 20 | não encontrado | +556232488312 | nao | 803164135355532 |
| Drogaria Popular | Av. Independência, QD 3 - Lote 12 | Lote 12 | +556235842260 | nao | 460489545966845 |
| Drogaria Popular Multifarma | Av. Curussá, Qd 13 - Lt 26 | Lt 26 | +556235196579 | nao | 570510521195668 |
| Drogaria Preço Justo | não encontrado | não encontrado | não encontrado | nao | 3002891959859661 |
| Drogaria Preço Minimo - Entrega Grátis | Av. São Paulo, Qd 21 - Lt 1 Sl 04 | Lt 1 Sl 04 | +556232801546 | nao | 3723745097755582 |
| Drogaria Pro Saude | Avenida S Paulo - s/n Q 21 Lt 1 S 2 | s/n Q 21 Lt 1 S 2 | não encontrado | nao | 567737158386110 |
| Drogaria Rede Center | Av. Xavier Almeida, QD. 05 - LT. 09 SALA 01 E 05 | LT. 09 SALA 01 E 05 | +5562994436015 | nao | 1811877186154528 |
| Drogaria rede center | Av. Xavier Almeida | não encontrado | não encontrado | nao | 1056967817213010 |
| Drogaria Redemays | Av. Irmã Catarina Colavitti, Qd.18 Lt.23 | não encontrado | +556232802299 | nao | 1987204252120215 |
| Drogaria Rende Mais Popular | Rua 5 Qd. 55, Rua L-24 | não encontrado | +556232493098 | nao | 619377226172757 |
| Drogaria Ribeiro | Avenida Contorno, Q, R. 43-E, 15 - Sl. 02 | Sl. 02 | +556235486678 | nao | 2431573500324530 |
| Drogaria Rodrigues | Avenida das Nações quadra 01, lote 03, sala 03, s/n | não encontrado | +5562999756412 | nao | 609277342049922 |
| Drogaria Rs Farma | Av. Barão do Rio Branco, Qd 15 - Lt 09 LJ 01/02 | Lt 09 LJ 01/02 | +5562996237800 | nao | 1636321077709829 |
| Drogaria Santos | 74930-570, Av. da Paz, 567-635 | não encontrado | não encontrado | nao | 964942148383264 |
| Drogaria Santos Parque Trindade | R. Wilton Pinheiro, qd 04 - Lt 14 | Lt 14 | +556233002000 | nao | 626239149873313 |
| Drogaria Sim | R. Abrão Lourenço de Carvalho, 254 | não encontrado | +556230855476 | nao | 1804624027038846 |
| Drogaria Target | Rua X-16, QD. 29 LT. 01, sala 01 Sitios Santa Luzia | não encontrado | +5562995198810 | nao | 1053543056124027 |
| Drogaria Tavares | Avenida, 8 quadra 59 lote | não encontrado | +5562981747689 | nao | 1189246524985456 |
| Drogaria Terra | Av. Independência | não encontrado | +556232838252 | nao | 596093345255482 |
| Drogaria Vitória – Farmácia e Entrega Rápida no Setor dos Afonsos | R. Sacramento Q125 L04E | não encontrado | +5562994377164 | nao | 1321670746344261 |
| Drogaria yeshua | Quadra 09 lote 01 sala 02 | não encontrado | +5562994072259 | nao | 634636389066585 |
| Drogarias Diskremedio | Av. da Igualdade, qd 160 lt 14 | não encontrado | +556235783562 | nao | 496480195780958 |
| Drogarias Mais Economica II | Av. Contorno | não encontrado | +556235768415 | nao | 1682777835608655 |
| Drogarias Motta | Av. V-6, Qd 326 - Lt 15 | Lt 15 | +556241030327 | nao | 1680154735675193 |
| Drogarias Nossa Rede | não encontrado | não encontrado | +5562982175540 | nao | 1127768475216516 |
| Drogarias Nossa Rede | Av. Uirapuru, 74953-620 | não encontrado | +5594992924333 | nao | 1407412750102691 |
| Drogarias Nossa Rede | R. Vinte e Um de Abril | não encontrado | +556230973035 | nao | 1664480624438535 |
| Drogarias Pacheco | Av. Independência, S/N - QUADRA 008 LT 0001 | QUADRA 008 LT 0001 | +556230851446 | nao | 1550946942290233 |
| Drogarias Passe bem | R. J-4, Qd 76 - lt 13 | lt 13 | +5562985991005 | nao | 1403992327783999 |
| Drogasil | Av. Santana, Qd 30 - Lt 24 | Lt 24 | +5562998667811 | nao | 1410359850037289 |
| Drogasil | Av. C, 004 | não encontrado | +5562996591748 | nao | 506906309050152 |
| Drogasil | Av. Escultor Veiga Vale | não encontrado | +5562996511131 | nao | 603585138790925 |
| Drogasil (Aparecida de Goiânia 9) | Av. Brasil, 61 | não encontrado | +5562996878017 | nao | 3135285279971711 |
| Drogawhite Farmácia e Drogaria do Garavelo - Av. da Paz, Qd 126 Lt 4 Sala 1 St. Garavelo, Aparecida de Goiânia | Av. da Paz, QUADRA 126 - LOTE 04 | LOTE 04 | +5562998260569 | nao | 1291521665423981 |
| Farmácia Adão farma | avenida hortencia Qd. 07 Lt. 04 | não encontrado | +556232831615 | nao | 516153793748856 |
| Farmácia Aloe Vera | Av. Rio Verde | não encontrado | +556232802455 | nao | 827638932059649 |
| Farmacia Aparecida de Goiania | Av. Independência, Qd C - 2 lt 4 | 2 lt 4 | +556232488000 | nao | 631330922122368 |
| Farmacia Aparecida de Goiania | Avenida C-4 QD 37 LT 13-E | não encontrado | +556235370020 | nao | 1718005215658794 |
| Farmácia Artesanal | R. José Cândido Queirós, Quadra 17 Lote 5-A Sala2 | não encontrado | +556230850755 | nao | 1103584440543188 |
| Farmácia Artesanal | Avenida Rio Verde - QD. 99 Lote 2/12 Loja 01 Buriti Shopping | QD. 99 Lote 2/12 Loja 01 Buriti Shopping | +556232677000 | nao | 1411491332684215 |
| Farmácia Associadas - Unidade Droga NOVA | Avenida Professor Nami Jafet, qd 36 - lt 006 | lt 006 | +5562986315883 | nao | 775274064972120 |
| Farmácia de Alto Custo de Aparecida de Goiânia | R. Manaus, 438-528 | não encontrado | +556235456046 | nao | 736860170731806 |
| Farmácia de Manipulação Borges | R. das Oliveiras, 580-790 | não encontrado | +5562982940576 | nao | 7991563444218400 |
| Farmacia Distrital | Av. Argélia | não encontrado | +556235376743 | nao | 903355824401125 |
| Farmácia Distrital Aparecida de Goiânia Central | R. Manaus, Qd 12 - Lt 07 | Lt 07 | +556235459938 | nao | 1332780240594583 |
| Farmácia do Cidadão | R. Abrão Lourenço de Carvalho, Quadra 18, Lote 2A - Sala 3 | Sala 3 | +556230975191 | nao | 1696357347984128 |
| Farmácia do Povo | Av. Flamingo, 580 - Quadra 29 Lote 18 | Quadra 29 Lote 18 | +556232838020 | nao | 583895430060529 |
| Farmácia Do Povo - Cidade Livre | Av. Independência, qd C - 2 lt 4 | 2 lt 4 | +5562994343484 | nao | 349276938223245 |
| Farmácia Drogaria Droga Vaz | R. X-16, Q.14 - LT.14 | LT.14 | +5562981259131 | nao | 3866288847033523 |
| Farmácia Em Casa | Av. Sen. Antônio Ramos Caiado, 1821-1861 | não encontrado | +556232838424 | nao | 1205149650278967 |
| Farmácia Goiânia | Av. W-5, Qd. 25 - Lt.23 | Lt.23 | +556232780023 | nao | 1191406735143247 |
| Farmácia Pague Menos | Rua Dr. Adail Viana Santana, 25. QD 10 LT 03/04 SN, 3 etapa | não encontrado | não encontrado | nao | 1259879519061132 |
| Farmácia Pague Menos | Av. Rio Verde, QD. 97 - LT.10-3 | LT.10-3 | +556240028282 | nao | 5377865185632667 |
| Farmácia Popular | R. Suaiba | não encontrado | não encontrado | nao | 582782576656616 |
| Farmácia Popular Daqui | Av. V-1 | não encontrado | +556232775396 | nao | 754052935852209 |
| Farmácia Pró Saúde | R. Tapajós, Qd 54 - Lote 15 | Lote 15 | +5562981335907 | nao | 920019793638650 |
| Farmácia Santa Mônica | Avenida Bela Vista Quadra, 35 Lote 20 S/N Parque Trindade I, Av. Bela Vista, S/N | não encontrado | +5562982222173 | nao | 1411938912642605 |
| Farmácia Super Descontão | Av. São João, Quadra 12 Lote 5 Sala 2 | não encontrado | +556239832585 | nao | 1762248834115661 |
| Farmácia Vila Brasília | Avenida Ruda Q 48, S/N | não encontrado | +556232801142 | nao | 606572047660212 |
| FARMÁCIAS Associadas | Av. Barão do Rio Branco | não encontrado | não encontrado | nao | 1302134861121463 |
| FARMÁCIAS Associadas | R. Jassytatá | não encontrado | não encontrado | nao | 946020514169001 |
| Farmácias Kalel | Rua J-4 Quadra lote 13 s/n | não encontrado | +5562985991005 | nao | 1452874376474292 |
| Farmácias nissei | Av. Independência, Q 9, 0 | não encontrado | não encontrado | nao | 1269096031707257 |
| Farmula Farmacia de Manipulacao | Av. Independência, QD. 50 - LT 11 | LT 11 | +556231425844 | nao | 1008244723189304 |
| Gifarma Drogarias - Aparecida de Goiânia 24h | Avenida Independência esquina com a rua 32 qd.51 lt 8/9, S/N | não encontrado | +556239522828 | nao | 1657758568743858 |
| Medic Pharma Farmacia de Manipulacao | R. Abrão Lourenço de Carvalho, 16 | não encontrado | +556230976644 | nao | 364273349242016 |
| Pague Menos | Rua Guarujá Qd c8 | não encontrado | +5562981062654 | nao | 517440191357268 |
| Petfarmashop Ltda - FarmÁCia VeterinÁRia | R. 8, Quadra 22 Lote 02 Sala 03 | não encontrado | +5562998506018 | nao | 1432657004628049 |
| Raia Drogasil | Av. Elmar Arantes Cabral | não encontrado | não encontrado | nao | 1483925405387948 |
| Verde Shop Farmácia de Manipulação | Avenida Rio Verde, Qd. 96 Lt. 09 Sala 2 | não encontrado | +556235482600 | nao | 1567013160420811 |

## Anápolis — 156 farmácias (2 já com página, 154 faltantes)

| Nome | Endereço | Bairro | Telefone | Página no ar? | place_id |
|---|---|---|---|---|---|
| Anadrogas | R. Silvânia, Qd 23 - Lt 30 | Lt 30 | +5562993922243 | nao | 1660412211574813 |
| Arte Farmacêutica Anápolis | R. Manoel D'abadia, Nº 138 | não encontrado | +5562992829135 | nao | 1395292117627642 |
| Droga Nova | Praça James Fanstone, 14 | não encontrado | +556233240115 | nao | 1389298155812266 |
| Droga Silva | Av. Brasil Sul, 2320 | não encontrado | +556230991531 | nao | 1409341239635289 |
| DrogaBen Farmácia Anápolis – Entrega Rápida e Preço Justo | Av. Santos Dumont, 277 - Qd 53 Lot.3 | Qd 53 Lot.3 | +5562991471612 | nao | 1008669658026156 |
| Drogaria aliança Anápolis farmácia | Av. Patriarca, qd59 lt29 | não encontrado | +5562993362540 | nao | 2177170969125724 |
| Drogaria Alpha Medicamentos e Perfumaria | R. Londrina, Quadra 145 - Lote 07 A | Lote 07 A | +5562993706058 | nao | 905952934713104 |
| Drogaria Avenida | Fica atrás do Posto de Saúde do Parque Iracema - Avenida Marechal Deodoro, Qd.18, Lt.01. Esquina com a, Av. Paranapuã, 153 | Avenida Marechal Deodoro, Qd.18, Lt.01. Esquina com a, Av. Paranapuã, 153 | +5562992713252 | nao | 1101936430705784 |
| Drogaria Avenida | Rua 25, Q 11, 17 | não encontrado | +5562991801916 | nao | 519611883381284 |
| Drogaria Bella Farma | Av. João Florentino, 547 | não encontrado | +556233145042 | nao | 1751868742267456 |
| Drogaria Bem Estar - Farmácia Anápolis | Farmácia Jaiara Farmácia - Av. Fernando Costa, 1419 | Av. Fernando Costa, 1419 | +5562995602197 | nao | 3301737486777742 |
| Drogaria Bom Jesus | Drogaria, Álcool, Medicação, Vitamina, Fraldas, Ivermectina - Av. Prof. Benvindo Machado, 370 | Av. Prof. Benvindo Machado, 370 | +556233883000 | nao | 2982799502010532 |
| Drogaria Bom Preço | Av. Juscelino Kubitscheck, Quadra 159 - Lote 11 Loja 01 | Lote 11 Loja 01 | +5562991007104 | nao | 920188736976590 |
| Drogaria Brasil | Av. Brasil Sul, 1731 | não encontrado | +5562991866082 | nao | 1217457989089720 |
| Drogaria Cardoso | Av. Pedro Ludovico | não encontrado | +5562992790066 | nao | 1473318064356005 |
| Drogaria Carmo | Av. Brasil Norte, 1500 - qd B lt 1 | qd B lt 1 | +556230981900 | nao | 739964360426943 |
| Drogaria Center Farma | Av. Nair Xavier Correia | não encontrado | não encontrado | nao | 624982300087304 |
| Drogaria comercial Farma | Av. Comercial Q 72, 14 | não encontrado | +556233141281 | nao | 822839532431942 |
| Drogaria da Família | R. Zacarias Elias | não encontrado | +5562993677649 | nao | 2827105320802501 |
| Drogaria Dias | Av. do Estado | não encontrado | +556233133333 | nao | 488661287259166 |
| Drogaria Diskfarma | Av. 10, 705 - Quadra 18, lote 14 | Quadra 18, lote 14 | +556233157041 | nao | 2252471371887354 |
| Drogaria Droga Vila Medicamentos | Av. Bernardo Sayão, 1390 | não encontrado | +5562995266964 | nao | 1141428960234674 |
| Drogaria Farma luz | Av. Colorado, qd 4 - Lt 8 sala 1 | Lt 8 sala 1 | +5562992389622 | nao | 1131765998587704 |
| Drogaria Farma Luz | Rua Frei João Batista Vogel | não encontrado | +5562993160260 | nao | 1419632762341602 |
| Drogaria Farma Parque | Esquina com - Rua PB 20, Av. PB 1, Qd 49 | Rua PB 20, Av. PB 1, Qd 49 | +556239762600 | nao | 437034825785209 |
| Drogaria Farma Verde | Av. Faiad Hanna, 57-199 | não encontrado | não encontrado | nao | 1158610615972556 |
| Drogaria Farmale | R. Primeiro de Maio, 401 | não encontrado | +556239790009 | nao | 1221436648613068 |
| Drogaria Farmarana | Av. Contorno | não encontrado | não encontrado | nao | 1129315468641735 |
| Drogaria Farmasul | R. Maria Augusta Rocha | não encontrado | +556233143462 | nao | 1935206844096235 |
| Drogaria Farmed | Rua 01 Quadra 28, Av. Principal, 01A | não encontrado | +5562991030381 | nao | 973079977491722 |
| Drogaria Fernando Costa Medicamentos e Perfumaria | Av. Fernando Costa, 870 | não encontrado | +556233191212 | nao | 554599239784617 |
| Drogaria Imperial | Avenida 25, Quadra 09, Lote 04 | não encontrado | +556239762006 | nao | 736990800714162 |
| Drogaria ipê | Av. dos Ipês | não encontrado | não encontrado | nao | 900115469275364 |
| Drogaria Jaiara | Av. Fernando Costa, Nº 1135 | não encontrado | +556233185656 | nao | 1673212663542248 |
| Drogaria Jandaia Medicamentos e Perfumaria | Av. Souzânia, 300 | não encontrado | +556230994255 | nao | 784769092975441 |
| Drogaria LC Farma | Praça Sebastião Silva, 80 | não encontrado | +5562991019192 | nao | 542409381014993 |
| Drogaria Leal Pharma | ESQUINA COM - RUA 19, Av. Araguaia, Rua 19 - QD 78 - LOTE 01 SALA 02 | LOTE 01 SALA 02 | +5562991159857 | nao | 1315647822810364 |
| Drogaria Líder | Av. Goiás, 2330 | não encontrado | +556233883030 | nao | 592555985576013 |
| Drogaria Lider Pharma | R. Tuiuti, Qd 14 | não encontrado | +5562991457169 | nao | 1282537956343081 |
| Drogaria Líder Pharma Polocentro | Rua Sargento Euclides 345 Q13 L17 Sala 01 Lider Pharma Polocentro 1 Etapa | não encontrado | +5562992438917 | nao | 1364497041651697 |
| DROGARIA MADS medicamentos, perfumarias, fraldas e leite farmácia em Anápolis | Adv - Av. Prof. Benvindo Machado, 534 | Av. Prof. Benvindo Machado, 534 | +5562992723138 | nao | 2134658260811354 |
| Drogaria Mais Saude Medicamentos | Av. Comercial Q 41, 19 - D | D | +5562993183450 | nao | 2080947345688818 |
| Drogaria Mais Vida | Av Elias Zac Zac Q58, Av. L-001 | não encontrado | +5562991323480 | nao | 1122363459110692 |
| Drogaria MedFarma | Av. Santos Dumont, 929 | não encontrado | +5562993459094 | nao | 1029419891019166 |
| Drogaria MellPHARMA | R. Col. Libanesa | não encontrado | não encontrado | nao | 3735485156712111 |
| Drogaria Nobre Pharma | Av. Nair Xavier Correia, 675 | não encontrado | +5562994049725 | nao | 966693451495782 |
| Drogaria Nossa Farma | Av. João Florentino, 8 | não encontrado | +5562993451560 | nao | 1187711241955820 |
| drogaria oásis | R. Itália, 166 | não encontrado | +556230991373 | nao | 623517690197167 |
| Drogaria Oliveira | Av. Mato Grosso, 185 | não encontrado | +556233283355 | nao | 363057299336212 |
| Drogaria Pacheco | Av. Universitária, 1358 | não encontrado | +5562998670153 | nao | 1452658996353104 |
| Drogaria PAIXÃO II | 115, R. Quinze de Dezembro, 21 - 1 | 1 | não encontrado | nao | 1121524662558174 |
| Drogaria Peixoto | RUA 17 QD 35 LT 33 N 45 | não encontrado | +556233330107 | nao | 312470174368931 |
| Drogaria Pharma Med | Av. Mato Grosso, 504 | não encontrado | +5562994292848 | nao | 595963583189895 |
| Drogaria Primícias | comercial L - 2, s/n - qd50, lt5/6, Sala 05 | qd50, lt5/6, Sala 05 | +556233141515 | nao | 426506262829397 |
| Drogaria Pro Saúde | Av. 24 de Agosto, 814 | não encontrado | não encontrado | nao | 1516602195517670 |
| Drogaria Promessa | Av. Universitária, Qd 60 - Lt01 - sala06 - 1 andar | 1 andar | +556237028701 | nao | 1787909111822479 |
| Drogaria Rafamed | Av. 25, 0 - quadra 18 lote 22 | quadra 18 lote 22 | +5562992611844 | nao | 842122154919564 |
| Drogaria Real | R. Henrique Bitencourt, 1 | não encontrado | +5562993657700 | nao | 634301989123184 |
| Drogaria Reis | Av. Pedro Ludovico, S/N - Quadra 03, Lote 11 | Quadra 03, Lote 11 | +556233211007 | nao | 1144858934314834 |
| Drogaria Rodrigues | Av. Central, 188-268 | não encontrado | não encontrado | nao | 1045607970926765 |
| Drogaria Salus | I E II ETAPA - R L, 003 - N° 175 QUADRA03 LOTE 01-A LOJA 07 PISO TERREO | N° 175 QUADRA03 LOTE 01-A LOJA 07 PISO TERREO | +5562993587923 | nao | 1594206088134492 |
| Drogaria Santa Clara | Av. Cachoeira Dourada, Qd 31 - Lt 18 | Lt 18 | +556233875372 | nao | 808293666997265 |
| Drogaria Santa Pharma | Avenida Fernando Costa, 1270 | não encontrado | +556230994515 | nao | 2084059228441248 |
| Drogaria Santa Terezinha | não encontrado | não encontrado | +556233112892 | nao | 805467887285666 |
| Drogaria São Francisco | R. Zacarias Elias, n 177 - Qd 48 Lt 4 | Qd 48 Lt 4 | +5562995108181 | nao | 1018258410136067 |
| Drogaria São Geraldo | Av. Universitária, 2076 | não encontrado | +556233183131 | nao | 2831690933675632 |
| Drogaria São Geraldo | R. Argentina, 466 | não encontrado | +556233182016 | nao | 7819763761430290 |
| Drogaria São Mateus | R. Francisco de Melo Moura, QD. C - LT. 17 | LT. 17 | +5562994026955 | nao | 1440613059793155 |
| Drogaria São Pedro | Av. Bandeirante, 740 | não encontrado | +556233331561 | nao | 2448127278883430 |
| Drogaria Saúde | Av. São Paulo, 630 | não encontrado | +556230995161 | nao | 793526151710066 |
| Drogaria Saúde Farma | R. José Neto Paranhos, 685 | não encontrado | +556233173007 | nao | 231871309621532 |
| Drogaria Shop Farma | R. Miguel Tôrres, 40 | não encontrado | +556230986572 | nao | 1281403339096210 |
| Drogaria Soares | Av. Tiradentes, 1278 | não encontrado | +556233153330 | nao | 1128889215374242 |
| Drogaria Thiago Farma | R. Itá Gontijo Braga, Qd. 42 - Lt. 12 | Lt. 12 | +5562994644203 | nao | 1028614264487043 |
| Drogaria Unifarma | Av. Ayrton Senna da Silva, 2356 | não encontrado | +556233141134 | nao | 1298041158131441 |
| Drogaria Unisaúde | R. Victor Antônio Braga, 2 - Lt 06 | Lt 06 | +5562995337772 | nao | 1407474627304585 |
| Drogaria Visão | Av. do Estado, 345 | não encontrado | +5562992532636 | nao | 712454883601186 |
| Drogarias Farma | Av. Pedro Ludovico, 1179 | não encontrado | não encontrado | nao | 9558215664212885 |
| Drogarias FarMacedo | Av. Pedro Ludovico, 2640 | não encontrado | +5562995701551 | nao | 938577685811958 |
| Drogarias FarMelhor | Av. Pinheiro Chagas, 22 | não encontrado | +5562981440479 | nao | 469536975830859 |
| Drogarias Nacional Praça Dom Emanuel | Praça Dom Emanuel, 184 | não encontrado | +556230994009 | nao | 602757259021392 |
| Drogarias Nossa Rede | R. Varig, 140 | não encontrado | +556233115791 | nao | 628939519659171 |
| Drogarias Nossa Rede - Nova Vida | Av. Pedro Ludovico, 2650 - Lj 2 | Lj 2 | +5562993874579 | nao | 1411662270910960 |
| Drogarias Pacheco | Av. Minas Gerais, 370 - 370 | 370 | +556230999446 | nao | 1329729968369950 |
| Drogarias Pacheco | Av. Mato Grosso, 2603 | não encontrado | +5562996689622 | nao | 1955209301799228 |
| Drogarias Ultra Popular | R. Gen. Joaquim Inácio, 61 | não encontrado | +556239437171 | nao | 1333005168729972 |
| Drogarias Ultra Popular | Av. Santos Dumont, 223 | não encontrado | +556237013755 | nao | 2257110094757058 |
| Drogarias Ultra Popular | Av. São Francisco de Assis, 464 | não encontrado | +556237710825 | nao | 1492527182557958 |
| Drogarias Ultra Popular | R. Eng. Portela, 207 | não encontrado | +556239439090 | nao | 923716379984993 |
| Drogarias Ultra Popular | R. Dr. Evandro Pinto Silva, 2878 - Quadra 41, Lote 60 | Quadra 41, Lote 60 | +556233185757 | nao | 534806458990056 |
| Drogarias Ultra Popular | R. José Neto Paranhos, 460 - Qd-39, Lt-31/32P | Qd-39, Lt-31/32P | +5562998222776 | nao | 1001519418509130 |
| Drogarias Ultra Popular | Av. Fernando Costa, 317 | não encontrado | +5562991182377 | nao | 10068860739819494 |
| Drogarias Ultra Popular | Av. João Florentino | não encontrado | +556233188787 | nao | 564366050007965 |
| Drogarias Ultra Popular Jaiara | Av. Fernando Costa, 220 | não encontrado | +5562992501098 | nao | 1277682990957523 |
| Drogasil | R. Barão de Cotegipe, 119 - Loja 1 | Loja 1 | +5562996097718 | nao | 5271603666294798 |
| Drogasil | Av. Brasil Sul, 2420 | não encontrado | +5562996087741 | nao | 1661765298306389 |
| Drogasil | Av. Minas Gerais, 10 - Quadra B Lote 1 | Quadra B Lote 1 | +5562996464241 | nao | 1521994004929755 |
| Drogasil | Av. Mato Grosso, 1070 | não encontrado | +5562996158144 | nao | 812607863083025 |
| Drogasil | Av. Tiradentes, 570 | não encontrado | +5562996802612 | nao | 3170428876454400 |
| Farma e Farma Popular 24 Horas | Av. Independência | não encontrado | +5562992048798 | nao | 1496284730800029 |
| Farmácia | Av. Ipiranga | não encontrado | +554132139388 | nao | 1751140078784481 |
| Farmacia | R. Jaraguá, 1-201 | não encontrado | não encontrado | nao | 1261151104655871 |
| Farmácia Abc | R. Eng. Portela, 2477-2479 | não encontrado | não encontrado | nao | 1280253609971525 |
| Farmácia Anápolis - DrogaLu | Av. Pedro Ludovico, 2640 | não encontrado | +5562992791131 | nao | 1103918794815006 |
| Farmácia Artesanal - Anápolis - Jundiaí | Av. Pinheiro Chagas, 211 - Quadra 11 Lote 36 | Quadra 11 Lote 36 | +556232677000 | nao | 2276567186117617 |
| Farmácia Artesanal - Anápolis - Setor Central | R. Manoel D'abadia, 237 | não encontrado | +556232677000 | nao | 884547422504736 |
| Farmácia Bom Pastor | R. Mauá, n° 1027 | não encontrado | +5562992688593 | nao | 1457354541967438 |
| Farmacia Brasil Poupa Lar | Av. dos Pirineus, Quadra 10 - Lote 47 | Lote 47 | +5562993425050 | nao | 516045764217701 |
| Farmácia Cristo Redentor | Av. Miguel João, 210 | não encontrado | +5562985962183 | nao | 631631604755141 |
| Farmácia de Manipulação Rede Ultra Brasil | R. Barão do Rio Branco, 810 | não encontrado | +556230995101 | nao | 924812872761107 |
| Farmácia Dois Irmãos | R. T, 10 | não encontrado | +5562991168191 | nao | 308666501446512 |
| Farmácia Droga Certa Bairro JK Nova Capital | Av. Jamel Cecílio, 2325 - Qd. 27 Lt. 15 | Qd. 27 Lt. 15 | +5562995675400 | nao | 1485960199499337 |
| Farmácia Drogadar | Av. Bandeirante, 4 | não encontrado | não encontrado | nao | 2326744317707228 |
| Farmácia Drogadez Anápolis | Av. 10, 482-614 | não encontrado | +556233154768 | nao | 1163487248768628 |
| Farmácia Drogalana | R. Cel. Aquiles de Pina, 158 | não encontrado | não encontrado | sim | 791654143159188 |
| Farmacia Drogamilla | R. Itá Gontijo Braga, Qd. 42 - Lt. 12 | Lt. 12 | +5562994644203 | nao | 1180053053640858 |
| Farmácia Drogaria Fabril | Av. Goiás, 320 | não encontrado | +5562995001410 | nao | 442245131432636 |
| Farmacia e Drogaria Morrinhos Anapolis | R. Paranaguá, Quadra 110 - Lote 7 | Lote 7 | +556233194213 | nao | 858768955264566 |
| Farmácia e Drogaria Oeste | Av. Tiradentes, 2 | não encontrado | não encontrado | sim | 668138558029074 |
| Farmácia El Shaday | Av. Fernando Costa, 2120 | não encontrado | +556233191219 | nao | 1616494198812758 |
| Farmacia Faz Bem | R. Bela Vista, 126 | não encontrado | +556230987578 | nao | 795378041484707 |
| Farmácia genérica | Av. do Estado, Qd. 25 - LT. 18 | LT. 18 | +556233180595 | nao | 190586580330934 |
| Farmácia JK | Av. Brasil Norte, 1420 | não encontrado | +556233214477 | nao | 1575789763011206 |
| Farmácia JK | Av. Jamel Cecílio, 180 | não encontrado | +556233142284 | nao | 1114590535802153 |
| Farmácia JL | R. da Pecuária, 160 | não encontrado | não encontrado | nao | 2048380332670792 |
| Farmácia Jovita | Av. Angélica, 2430 | não encontrado | +556233173288 | nao | 1807873439545574 |
| Farmácia Jovita | R. Quinze de Dezembro, 158 | não encontrado | não encontrado | nao | 10040406212652694 |
| Farmácia Jundiaí | Av. Mato Grosso, n° 266 - Sl 03 | Sl 03 | +556233240211 | nao | 1618537498867423 |
| Farmácia Junqueira | Av. Acdo Adahil L Dias Q 56, 13 | não encontrado | +5562986424696 | nao | 1196726757912273 |
| Farmácia Master Farma Popular Bairro de Lourdes | Av. Bandeirante, Quadra: 37, Lote: 14 | não encontrado | +5562992359525 | nao | 25022714350656081 |
| Farmácia Mato Grosso | Av. Mato Grosso, 755 | não encontrado | +5513997986898 | nao | 1332800277634263 |
| Farmácia Natuervas | R. Barão do Rio Branco, 774 | não encontrado | +5562993611110 | nao | 1315823155828344 |
| Farmácia Popular - Anápolis | Av. Prof. Benvindo Machado, 676 | não encontrado | +5562992855775 | nao | 395382425997247 |
| Farmácia Real | R. 7, qd 14 - lt 30 | lt 30 | +5562992890804 | nao | 1508152751221281 |
| Farmácia São Luís | Rua Luiz Godoy, 445 | não encontrado | +556233197324 | nao | 386529713623409 |
| Farmácia São Marcos | Av. Nair Xavier Correia, 980 | não encontrado | +5562992796961 | nao | 614166068033218 |
| Farmácia Super Popular Parque | Avenida Planaltina, Qd 37 - Lt 18 | Lt 18 | +5562994025886 | nao | 1327039315284690 |
| Farmácia Super Popular Primavera | Rua JP 1 Quadra 1 Lote 1 Rua JP1 Quadra 1 Lote 1 | não encontrado | +5562991090611 | nao | 2037011816712378 |
| Farmácia União Medicamentos e Perfumaria | Av. Brasil, 393 | não encontrado | +556233240038 | nao | 646537436910827 |
| Farmácia WM FARMA | PATIO POSTO IPIRANGA - Av. Pedro Ludovico, 4360 | Av. Pedro Ludovico, 4360 | +5562992886912 | nao | 1186215759286684 |
| Farmácias Associadas | esq. com - Rua 4, Av. Anderson Clayton, qd. 9 - lt. 3, loja 1 | lt. 3, loja 1 | +5562992554240 | nao | 3908346652639448 |
| Farmácias Associadas Drogaria Droga Plena - Vila Jaiara, Anápolis - GO | R. Ipameri, Qd 63 - Lt 01 | Lt 01 | +5562993762073 | nao | 4019519514976595 |
| Farmácias Associadas | Drogaria Mato Grosso em Anápolis | Av. Mato Grosso, 720 | não encontrado | +5562993908329 | nao | 596072023316069 |
| Farmácias Bueno 24 horas | posto carreteiro - Av Brasil norte esquina com, Av. Universitária, 4801 no | Av Brasil norte esquina com, Av. Universitária, 4801 no | +5562991665859 | nao | 784007137538808 |
| Farmácias Bueno Recanto | Av. Perimetral Qd 30/A Lt 01 | não encontrado | +5562994269004 | nao | 563486955506776 |
| Farmácias Nissei | R. Gen. Joaquim Inácio, 328 | não encontrado | não encontrado | nao | 1129797138558272 |
| GBIO | 949, Viela PR 3, 773 | não encontrado | +556233161216 | nao | 3148416572078121 |
| Gen Drogaria | Av. Visc. de Taunay, 175 | não encontrado | +5562981091893 | nao | 1362506897491832 |
| Gen Drogaria | Av. do Estado, Qd 23 - Lt 21 | Lt 21 | +5562993713322 | nao | 549754238068016 |
| Leomed Drogarias | Av. Brasil Norte, 3280 | não encontrado | +556239439090 | nao | 1214100906804483 |
| Leomed Drogarias 24 Horas | Av. Brasil Norte, 2520 | não encontrado | +556233188787 | nao | 5084950354965466 |
| Mais Saúde Farmácia - Parque Calixtópolis | R. Luziânia, quadra 31 - lote 35 | lote 35 | +5562999992526 | nao | 1382888793926271 |
| Nossa Farmácia Popular | Av. Ayrton Senna da Silva, Qd 12 - Lt 52 N° 654 | Lt 52 N° 654 | +5562991541161 | nao | 1567607383757677 |
| Pharmacy JK 24 Hours | Av. Santos Dumont, 222 | não encontrado | +556233214477 | nao | 993754685093472 |
| Rede Goiás Drogarias | Av. 25, 350 - QD27 LT07 | QD27 LT07 | +5562999762121 | nao | 3990669077835002 |
| Supermercado Pague Menos | não encontrado | não encontrado | não encontrado | nao | 578223768529873 |

## Silvânia — 12 farmácias (3 já com página, 9 faltantes)

| Nome | Endereço | Bairro | Telefone | Página no ar? | place_id |
|---|---|---|---|---|---|
| Drogaria Silvânia | Av. Mario Ferreira, 68 | não encontrado | +556233322331 | nao | 607817487497515 |
| Drogaria Visão | Av. Dom Bosco, 1436 | não encontrado | +556233323226 | nao | 839422114072123 |
| Drogaria Visão | Av. Dom Bosco, 819 | não encontrado | +6233321117 | nao | 2417790855057676 |
| Drogarias Raji | Av. Dom Bosco, Nº1580 | não encontrado | +5562998692446 | nao | 581762451497274 |
| Drogarias Ultra Popular | R. Vinte e Quatro de Outubro, 125 | não encontrado | +5562993434250 | nao | 1141303597381117 |
| Drogavaz | Av. Dom Bosco | não encontrado | +5562996386076 | nao | 959210749481208 |
| Drogavaz - Maria de Lourdes | R. Maria da Conceição Caixeta, Qd. 3 - Lt. 7 | Lt. 7 | +5562996284242 | nao | 1774140360296187 |
| Farmacia Basica Municipal De Silvania | R. Manoel Sanches, 69 | não encontrado | +556233323410 | nao | 1279027766250841 |
| Farmácia Cristo Redentor | R. Vinte e Quatro de Outubro, 113 | não encontrado | +5562999586809 | sim | 1579470029190358 |
| FARMACIA Droga Villas | Av. Dom Bosco, 552 | não encontrado | não encontrado | nao | 978105000854952 |
| Farmácia Rede União | Av. Dom Bosco, 9 | não encontrado | +556233323226 | sim | 1150482032168616 |
| Rede Drogavaz | Av. Mario Ferreira, N° 85 | não encontrado | +5562998554009 | sim | 738898160722082 |

## Vianópolis — 6 farmácias (0 já com página, 6 faltantes)

| Nome | Endereço | Bairro | Telefone | Página no ar? | place_id |
|---|---|---|---|---|---|
| Droga Villa's | Rua Dr Eugênio Jardim, 156 | não encontrado | +5562933351388 | nao | 27961732060136978 |
| Drogaria Essencial Mais | Ferreira santos, Galeria Paidim - R. Guarani | R. Guarani | +5562991783113 | nao | 1572479917292159 |
| Drogaria Poupe Já | Centro, R. Cel. Felismino Viana, 430 | não encontrado | +556233351464 | nao | 5535790519822379 |
| Farmácia Michelle | R. Antônio Sanches García, 20 | não encontrado | +556233351820 | nao | 3957636157842453 |
| Rede DrogaVaz | R. Cel. Felismino Viana, 420 | não encontrado | +5562999810505 | nao | 1381200796577982 |
| Venfarma Drogaria | R. Eng. Calil Elias Neto, 325 - Sl 2 | Sl 2 | +5562993434787 | nao | 1082498104033383 |
