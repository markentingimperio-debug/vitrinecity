# Atualizador de Loterias rodando no PC (IP residencial) — configurar no Agendador de Tarefas

**De:** Ludo (comandante) · **Data:** 2027-01-02 · **Contexto:** as páginas de loterias da Vitrine City (lote 1 publicado em 02/01, commit `23cf7dd`) dependem da API oficial da Caixa (`servicebus2.caixa.gov.br/portaldeloterias/api/<modalidade>`). A Caixa responde **403 (WAF Azion)** pra qualquer IP de datacenter fora do Brasil: a VM do Ludo toma 403 na chamada direta, e a ponte criada no Render (commit `c0f5ec7`, `GET /api/loterias/:modalidade`) **também tomou 403 da Caixa** nas provas reais (Mega-Sena e Quina, 02/01). Conclusão: o atualizador só roda de um IP residencial brasileiro — **o PC do Ricardo**. A decisão de instalar é dele; o Ludo leva o pacote pronto.

## O que já está pronto no repo (não recriar)

- `automacao/loterias/atualizar_loterias.py` — busca a API (direto → ponte → base local), regenera hub + 10 páginas em `app/public/loterias/` e atualiza `dados-loterias.json`. Idempotente.
- `automacao/loterias/rodar_no_pc.py` — runner: `git pull --ff-only` → roda o atualizador → se as páginas/dados mudaram, commit + push sozinho. Log em `automacao/loterias/execucao-pc.log`.
- `automacao/loterias/atualizar-loterias-pc.bat` — ponto de entrada pro Agendador (usa `py -3` ou `python`).

## Objetivo

Configurar no **Agendador de Tarefas do Windows** deste PC a tarefa **"VitrineCity Loterias"** executando `atualizar-loterias-pc.bat`, pra as páginas se manterem sozinhas depois de cada sorteio.

## Pré-requisitos — conferir antes de agendar

1. Este clone do repo está atualizado (`git pull`) e o **push funciona** daqui (deploy key/SSH já configurado neste PC — testar com um `git push --dry-run`).
2. **Python 3** disponível como `py -3` ou `python` (o .bat tenta os dois).
3. Rodar o .bat **uma vez manualmente** e conferir: o log mostra as 10 modalidades com fonte "API oficial Caixa (direto)" e, havendo resultado novo, o push sai. Se a chamada direta der 403 também daqui, parar e registrar no resultado (não tentar jeitinhos).

## Agendamento (horários de Brasília, PC ligado)

- **Segunda a sábado, 22:30** — cobre todos os sorteios da noite (resultados saem ~21h–22h). Loteca (apuração no início da semana) entra na rodada de segunda.
- **Domingo, 12:30** — cobre a extração da Federal de domingo (11h).
- Configurar: "Executar estando o usuário conectado ou não" se não pedir senha (se pedir, usar "somente quando conectado" e registrar a escolha); NÃO marcar "parar se passar de X horas" abaixo de 30 min; se o PC estiver desligado no horário, marcar "executar assim que possível após o início perdido".

## Grade

Os sorteios estão em recesso de fim de ano e **retomam de 04 a 06/01/2027** — a tarefa precisa estar ativa antes disso. Rodadas sem sorteio novo são sem efeito (o atualizador é idempotente e o runner não commita nada).

## Entrega

- Resultado em `codex-bridge/results/2027-01-02-loterias-pc.md`: status (pronto/parcial/bloqueado), print/descrição da tarefa criada (nome, gatilhos, ação), trecho do log da rodada manual de prova e pendências.
- Limites permanentes da ponte valem: nenhum gasto, nenhuma mudança de preço, nenhuma publicação em rede social, nenhuma senha/chave em arquivo do repo. O token da ponte do Render **não** é necessário nesta rota (a chamada é direta) — não copiar token nenhum pro PC.
