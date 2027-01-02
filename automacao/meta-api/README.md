# Meta Model API — produção em massa de páginas-bloco

Integração da **Meta Model API** (dev.meta.ai) ao fluxo de conteúdo da Vitrine
City: gera páginas-bloco de perguntas e respostas em lotes de até **1.000
páginas** (15 temas por página), no mesmo padrão das corridas de páginas-bloco
de fé e benefícios já em produção.

## ⚠️ Regra de ouro: a chave NUNCA entra no git

- A chave da API é lida **só** da variável de ambiente `META_API_KEY`.
- Nunca escreva a chave em arquivo deste repositório, em commit, em log ou em
  mensagem de chat. Quem precisa da chave a obtém no cofre seguro do Ludo.
- O script aborta sem a variável (código de saída 4) e nunca imprime o valor.

## O que o gerador faz — e o que ele NÃO faz

`gerar_lote.py`:

1. Lê a fila do Radar (`fila-producao-radar-completa.csv`, colunas
   `ordem,lote,termo,nicho,cluster,fontes`).
2. Agrupa os temas por nicho + cluster, em blocos de 15, pulando temas já
   usados (parâmetro `--usados` + o próprio `manifest.csv`/`temas-usados.txt`
   da pasta de estoque) e quase-duplicatas dentro do bloco.
3. Faz **uma chamada por página** à Meta Model API
   (`POST https://api.meta.ai/v1/chat/completions`, formato OpenAI, modelo de
   texto **Ember 1.1** — ID configurável no topo do script ou via
   `META_API_MODEL`) pedindo título, meta description, abertura e as 15
   perguntas/respostas em JSON.
4. Roda o **QC programático**: 60–100 palavras por resposta (tolerância
   45–115), página com no mínimo 700 palavras, meta description na faixa e
   varredura de promessas proibidas (aprovação garantida, resultado garantido
   etc.). Página reprovada entra no manifest como `qc_reprovado` e não gera
   HTML.
5. Grava o HTML na **pasta de estoque** (padrão:
   `~/workspace/vitrinecity-publish-work/estoque-meta/<nicho>/`), com
   `manifest.csv`, `temas-usados.txt` e `gerar_lote.log` na raiz do estoque.

O gerador **não publica nada, não toca no `sitemap.xml` e não faz push de
páginas**. Ele só produz estoque.

## Como rodar

Pré-requisitos: Python 3 (só biblioteca padrão), acesso à fila do Radar e a
variável `META_API_KEY` definida no ambiente da máquina que vai rodar.

```bash
# 1) Definir a chave NO AMBIENTE (um dos caminhos abaixo — nunca em arquivo)
export META_API_KEY=...        # sessão local, valor vindo do cofre

# 2) Conferir o plano sem gastar nada (não chama a API)
python3 automacao/meta-api/gerar_lote.py --dry-run

# 3) Rodar o lote (1.000 páginas-bloco por padrão)
python3 automacao/meta-api/gerar_lote.py --lote 1000

# Variações
python3 automacao/meta-api/gerar_lote.py --lote 50 --nicho beneficios
python3 automacao/meta-api/gerar_lote.py --lote 10 --usados temas-usados.txt
```

### Onde a chave mora em cada ambiente

| Ambiente | Como a chave chega |
|---|---|
| VM do Ludo | O conector `custom.meta-model-api` guarda a chave no cofre; a vigia/rotina injeta `META_API_KEY` no ambiente do processo na hora de rodar. |
| Render (se um dia rodar lá) | Environment → `META_API_KEY` nas Environment Variables do serviço. Nunca no código nem no repo. |
| PC do Ricardo (Codex) | Variável de ambiente da sessão, colada a partir do cofre. Nunca em arquivo do repo. |

## Fluxo completo (estoque → ar)

```
fila do Radar → gerar_lote.py (Meta API) → ESTOQUE (estoque-meta/)
  → QC final do Ludo (amostra + regras da casa)
  → simulador de objeções (correções antes de publicar)
  → publicação dosada: teto de 500 páginas/dia, com merge do sitemap
    sobre o HEAD ao vivo e conferência de URLs (regra do repo)
```

Produção é sem teto; **publicação** é dosada. Placar sempre separado:
produzido × em estoque × QC aprovado × publicado × indexado.

## Estado em 2027-01-02

- Conector montado e chave no cofre (conta do Ricardo, pay-as-you-go).
- **Bloqueio conhecido:** a rede da VM do Ludo nega hoje a saída para
  `api.meta.ai` (proxy responde 403 `policy_denied` no CONNECT). OpenAI e
  DeepSeek passam pelo mesmo proxy — é específico deste host. A vigia horária
  `meta-api-destrava-testes` retesta; quando liberar, roda os testes de
  texto/imagem/vídeo e este gerador entra em produção sem mudar nada.
- Na primeira chamada real, conferir o ID do modelo com `GET /models` e
  ajustar `MODELO_TEXTO` no topo de `gerar_lote.py` se o ID do Ember 1.1 for
  diferente de `muse-ember-1.1`.
