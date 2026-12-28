# Radar de Palavras-Chave Multiplataforma

MVP independente do site, acessível em `tools/keyword-radar/index.html` após merge. Protótipo pronto para execução local (abrir o HTML), sem dependências, sem APIs ou pagamentos.

## Recursos operacionais
- Ideias de cauda longa rotuladas como hipóteses.
- Importação CSV com plataforma/data, busca por palavras, classificação heurística e cobertura entre canais.
- Métricas com tipos explícitos: pesquisas/mês, impressões, visualizações e menções não são somadas.
- Exportação CSV e JSON, armazenamento local e filtros.
- Código front-end estático. **Não existe coleta automática nem autenticação de plataformas nesta versão.**

## Roadmap para competir com ferramentas líderes
1. Backend com PostgreSQL, jobs periódicos, trilha de auditoria, OAuth e armazenamento seguro de credenciais.
2. Conectores oficiais Google Ads Keyword Planner, Search Console, Google Trends quando acessível e YouTube Data; conectores Meta/TikTok conforme APIs e permissões disponíveis.
3. Normalização temporal por país, idioma, plataforma e tipo de dado, além de intervalos de confiança e detecção de sazonalidade.
4. Clusters semânticos, intenção, dificuldade SERP, lacunas de concorrentes, priorização por potencial econômico e planos editoriais automaticamente revisáveis.
5. Experimentos e qualidade: benchmark contra planejadores líderes, precisão, cobertura, frescor, latência e taxa de falsos positivos. **Sem afirmar ser melhor sem testes.**
6. Integração Ludo/Muse via contratos versionados, webhooks autenticados e filas idempotentes; GitHub para código e revisão, não para tokens.

## Segurança
Sem scraping de contas privadas, sem APIs não autorizadas, sem credenciais no HTML, sem volumes inventados. Importações são salvas apenas no navegador atual. Exporte backups antes de limpar os dados.