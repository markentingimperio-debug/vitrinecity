# Radar de Palavras-Chave Multiplataforma — v2 (prévia)

Projeto independente do site em produção. Abra index.html localmente para usar o painel. O coletor Python 3 usa apenas biblioteca padrão, sem serviços pagos. Não há rotina agendada ativa, nem coleta real validada nesta PR.

## Uso sem rede / sem custos

```sh
cd tools/keyword-radar
python3 -m unittest -v
node test_frontend.cjs
python3 collector.py --source gsc --source ads --source youtube --term "terra adubada"
```

O dry-run não chama APIs e produz zero observações em `~/.keyword-radar/radar-dry-run.json`. Os testes usam respostas sintéticas, não resultados de mercado.

## Coleta real, somente após validar acesso e quota com o responsável

Configure credenciais **fora do repositório**, no ambiente de execução privado. Não grave respostas reais no GitHub público. O coletor grava exclusivamente em `~/.keyword-radar/radar-live.json` (coleta real) ou `~/.keyword-radar/radar-dry-run.json` (dry-run). Em Unix o diretório deve pertencer ao usuário e ter permissão 0700; o arquivo recebe 0600. Caminhos arbitrários e diretórios simbólicos não são aceitos. Cada execução substitui somente o arquivo correspondente ao seu modo. A coleta depende de permissões, quotas e disponibilidade dos provedores.

| Fonte | Variáveis de ambiente | Métrica |
|---|---|---|
| Search Console | RADAR_GSC_SITE (propriedade verificada), RADAR_GSC_ACCESS_TOKEN ou trio OAuth abaixo | Impressões e cliques do próprio site (28 dias finalizados; país filtrado; idioma desconhecido; até 2500 principais consultas) |
| Google Ads | RADAR_ADS_CUSTOMER_ID, RADAR_ADS_API_VERSION (ex.: v26), RADAR_ADS_ACCESS_TOKEN ou trio OAuth; RADAR_ADS_LOGIN_CUSTOMER_ID opcional | Média histórica aproximada de buscas/mês, variantes próximas, concorrência paga e série fornecida |
| Bing Webmaster | RADAR_BING_SITE (URL HTTPS verificada), RADAR_BING_ACCESS_TOKEN (escopo Webmaster.read) ou RADAR_BING_API_KEY existente | Consultas principais, cliques e impressões do próprio site; mercado GLOBAL, idioma desconhecido, janela de agregação não especificada |
| YouTube Data | RADAR_YOUTUBE_API_KEY (chave restrita à API) | Estimativa de resultados de vídeos correspondentes, NÃO volume de buscas; proxy de oferta |

Para GSC ou Ads, o trio OAuth respectivo é prefixo RADAR_GSC ou RADAR_ADS seguido de _OAUTH_CLIENT_ID, _OAUTH_CLIENT_SECRET e _REFRESH_TOKEN. O coletor usa o endpoint oficial de refresh, sem gravar tokens. GSC exige escopo webmaster-tools readonly; Ads exige escopo adwords e projeto Google Cloud aprovado para keyword research. A API Ads deixou de exigir developer token em setembro/2026. Confirme versão e quota antes de usar.

Ative explicitamente RADAR_ALLOW_LIVE=YES e forneça --live. Exemplo, **não executar sem validação da autorização, quota e política de dados**:

```sh
RADAR_ALLOW_LIVE=YES python3 collector.py --live --source gsc --source ads --source youtube --term "terra adubada" --market BR --language pt
```

Para Bing, execute separadamente com mercado GLOBAL (sem atribuir país ou idioma aos dados), usando credencial existente aprovada no cofre privado:

```sh
RADAR_ALLOW_LIVE=YES python3 collector.py --live --source bing --market GLOBAL
```

A data informada pelo Bing é preservada como `provider_date` (UTC); não é uma janela de medição nem um volume de buscas. O coletor não soma linhas de datas diferentes. A chave opcional é transmitida somente ao endpoint HTTPS documentado; prefira OAuth de leitura. Não gere ou exiba a chave no Git.

Não há operações de mutation/campanha; até 20 termos por execução, sem retry automático e com timeout. Importe o JSON pelo painel. Ele não autentica arquivos externos e não deve ser usado para dados não confiáveis. A opção GLOBAL deixa o país em aberto. YouTube relembra idioma/região como preferências de busca e não mede audiência regional. Uma execução parcial retorna status por fonte; ausência de métrica nunca vira zero. Agendamento fica para aprovação futura, em executor privado, com lock, quota e retenção.

## Matriz de integrações e limitações

- **Google Ads:** [métricas históricas](https://developers.google.com/google-ads/api/docs/keyword-planning/generate-historical-metrics), [níveis de acesso](https://developers.google.com/google-ads/api/docs/api-policy/access-levels), [migração de tokens](https://developers.google.com/google-ads/api/docs/api-policy/developer-token). Há restrições de keyword planning para Explorer; validar uso permitido, Basic/Standard.
- **Search Console:** [Search Analytics](https://developers.google.com/webmaster-tools/v1/searchanalytics/query). Dados da propriedade, não do mercado inteiro; resultados limitados às principais linhas.
- **YouTube:** [search.list](https://developers.google.com/youtube/data/reference/rest/v3/search/list), [quota](https://developers.google.com/youtube/data/determine_quota_cost). Limite por projeto; resultados não são buscas.
- **Google Trends:** [API alfa](https://developers.google.com/search/apis/trends). Acesso restrito a selecionados. Importação manual de índices é alternativa; índice não é volume.
- **TikTok:** [Research Tools FAQ](https://developers.tiktok.com/docs/en/research-api-faq/). Acesso de pesquisa sujeito à elegibilidade e aprovação, não assumir uso comercial. Creative Center e relatórios autorizados podem alimentar o CSV; não inferir volume global a partir de views.
- **Instagram/Facebook:** Insights autorizados de contas próprias, hashtags e tendências quando disponíveis conforme permissões. Não tratar alcance, compartilhamentos ou menções como buscas. Adaptador oficial pendente de revisão dos escopos e da conta.
- **Pinterest:** [Trends](https://business.pinterest.com/guides-and-education/) para tendências e sazonalidade, importação manual autorizada por ora; API ainda não verificada na conta.
- **Bing:** [Microsoft Ads Ad Insight](https://learn.microsoft.com/en-us/advertising/ad-insight-service/getkeywordideas?view=bingads-13) oferece métricas e sugestões mediante autorização. O adaptador [Bing Webmaster GetQueryStats](https://learn.microsoft.com/en-us/dotnet/api/microsoft.bing.webmaster.api.interfaces.iwebmasterapi.getquerystats) já implementado é distinto do Ad Insight; leitura de tráfego da propriedade, não demanda global. Teste ao vivo ainda pendente.
- **ChatGPT/Muse:** expansão semântica e intenção são hipóteses; não temos acesso a contagens privadas de buscas do ChatGPT. Não chamar API paga nem misturar sugestões com medições.

## Ranking e qualidade

O painel usa mercado e idioma; consultas do próprio site sem idioma explícito aparecem no mercado correto. Google Ads e GSC contam como a mesma plataforma para cobertura, sem somar impressões com buscas. Proxy de oferta do YouTube não aumenta score de demanda. Score é heurístico e depende de evidência importada, tendência, intenção e concorrência fornecidas; concorrência paga do Ads não equivale a dificuldade SEO. Não é previsão de vendas. O CSV segue esquema padronizado, não aceita todo formato bruto de exportação de cada provedor. Exportação inclui contexto e tipos de dado. Arquivos JSON de coleta têm schema_version 2; importação não prova autenticidade.

Próximos passos: autenticação ao vivo validada, testes de contrato por provedor, histórico e score calibrado com cliques/conversões, grupos semânticos, lacunas de SERP e integração Ludo via PR; benchmark de precisão/cobertura/frescor com concorrentes antes de alegar superioridade. Sem ativação de cron, serviços pagos, publicação ou alteração de produção sem aprovação.
