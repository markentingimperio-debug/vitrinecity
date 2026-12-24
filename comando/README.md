# Posto de comando — Ludo comanda todos daqui

Decisão do Ricardo (2026-12-24): UM só lugar de comando. O Ludo deixa as tarefas aqui, cada executor lê as suas, executa e devolve o resultado aqui. Ninguém espera arquivo por link, e-mail ou conversa.

## Como funciona
- Tarefas do Codex: `codex-bridge/tasks/` → resultados em `codex-bridge/results/` (ponte já existente).
- Tarefas do Antigravity: `comando/antigravity/tasks/` → resultados em `comando/antigravity/results/`
- Tarefas do Claude Code: `comando/claude-code/tasks/` → resultados em `comando/claude-code/results/`
- Material compartilhado entre todos: `equipe/` (ver `equipe/README.md`).

## Protocolo de cada executor
1. No início de TODA sessão neste repositório, abrir a sua pasta `tasks/` e listar as tarefas pendentes (sem arquivo de resultado correspondente).
2. Executar dentro dos limites permanentes abaixo.
3. Gravar o resultado em `results/` com o MESMO nome do arquivo da tarefa: status (pronto/parcial/bloqueado), o que foi feito, links e commits, pendências.
4. Commit + push de tudo ao final. Dúvida ou bloqueio: registrar como `bloqueado` no resultado — nunca travar em silêncio.

## Limites permanentes (valem pra todos)
- Nenhum gasto ou movimentação de dinheiro sem aprovação do Ricardo repassada pelo Ludo.
- Nenhuma mudança de preços.
- Nenhuma publicação em redes sociais.
- Nenhuma senha, código ou chave escrita em arquivos do repositório.
- Nenhum dado pessoal de clientes nos arquivos.
- QC final de publicação é do Ludo.
