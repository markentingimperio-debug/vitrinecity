# Tarefa — QA visual das 80 páginas novas publicadas hoje (24/12)

## Contexto
Hoje a linha de produção da Vitrine City publicou 80 artigos novos em vitrinecity.com (lotes IH a IP). O Ludo fez a conferência por amostragem via HTTP; falta o QA VISUAL, que é o seu trabalho nesta tarefa. Ordem direta do Ricardo via Ludo (o Bambu não está disponível agora; a tarefa vai direto pela fila do repositório).

## O que fazer
1. Abra o site https://vitrinecity.com e confira as páginas novas de hoje nestas categorias: /jardinagem/, /fe/, /casa-e-limpeza/, /comparativos/, /oracoes/, /pesca-e-camping/, /plantas-de-casa/ (os artigos de hoje são os dos temas: cebolinha em vaso, Salmo 71, faxina de fim de ano, air fryer x forno elétrico, oração pela cirurgia, kit de primeiros socorros de camping, peperômia, e os demais lotes do dia).
2. Em pelo menos 3 páginas de cada categoria, confira VISUALMENTE:
   - a página abre sem erro e o texto está legível;
   - a foto do artigo combina com o tema do título (foto trocada é defeito grave — anote a URL);
   - os links internos no corpo do artigo aparecem e não estão quebrados.
3. Confira também a página inicial e a página /loja: abrem normalmente, sem erro visual.
4. Escreva o resultado em comando/antigravity/results/2026-12-24-qa-paginas-novas.md com: total de páginas conferidas por categoria, lista de defeitos (URL + descrição) ou "sem defeitos" por categoria, e faça commit + push na main.
