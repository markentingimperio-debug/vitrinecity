# Meta Model API — produção em massa de páginas-bloco

Integração da **Meta Model API** (dev.meta.ai) ao fluxo de conteúdo da Vitrine
City: gera páginas-bloco de perguntas e respostas em lotes de até **1.000
páginas** (15 temas por página), no mesmo padrão das corridas de páginas-bloco
de fé e benefícios já em produção.

## ⚠️ Regra de ouro: a chave NUNCA entra no git — e nem passa por esta VM

- Desde 02/01/2027 o gerador chama a **ponte no Render**
  (`POST https://vitrinecity.onrender.com/api/meta/chat`): a rota direta
  `api.meta.ai` é bloqueada na rede da VM do Ludo (proxy 403) e a chave da
  Meta fica **só** na env `META_API_KEY` do serviço no Render.
- O acesso à ponte usa o token interno gravado no arquivo local
  `~/workspace/vitrinecity-publish-work/meta-proxy-token.txt` (fora do git,
  chmod 600). O script lê o token em tempo de execução, aborta sem ele
  (código de saída 4) e nunca imprime o valor.
- Nunca escreva chave ou token em arquivo deste repositório, em commit, em
  log ou em mensagem de chat.

## O que o gerador faz — e o que ele NÃO faz

`gerar_lote.py`:

1. Lê a fila do Radar (`fila-producao-radar-completa.csv`, colunas
   `ordem,lote,termo,nicho,cluster,fontes`).
2. Agrupa os temas por nicho + cluster, em blocos de 15, pulando temas já
   usados (parâmetro `--usados` + o próprio `manifest.csv`/`temas-usados.txt`
   da pasta de estoque) e quase-duplicatas dentro do bloco.
3. Faz **uma chamada por página** à ponte da Meta Model API no Render
   (`POST https://vitrinecity.onrender.com/api/meta/chat`, header `x-token`,
   modelo de texto **Ember 1.1** — ID configurável no topo do script ou via
   `META_API_MODEL`) pedindo título, meta description, abertura e as 15
   perguntas/respostas em JSON. O usage (tokens de entrada/saída/raciocínio)
   de cada chamada é somado e registrado no log da rodada.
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

Pré-requisitos: Python 3 (só biblioteca padrão), acesso à fila do Radar e o
arquivo local do token da ponte
(`~/workspace/vitrinecity-publish-work/meta-proxy-token.txt`, fora do git).

```bash
# 1) Conferir o plano sem gastar nada (não chama a API)
python3 automacao/meta-api/gerar_lote.py --dry-run

# 2) Rodar o lote (1.000 páginas-bloco por padrão)
python3 automacao/meta-api/gerar_lote.py --lote 1000

# Variações
python3 automacao/meta-api/gerar_lote.py --lote 50 --nicho beneficios
python3 automacao/meta-api/gerar_lote.py --lote 10 --usados temas-usados.txt
```

### Onde as credenciais moram

| Peça | Onde fica |
|---|---|
| Chave da Meta Model API | Só na env `META_API_KEY` do serviço no Render. Nunca na VM, nunca no repo. |
| Token interno da ponte | Arquivo local `~/workspace/vitrinecity-publish-work/meta-proxy-token.txt` (chmod 600, fora do git); caminho sobrescrevível pela env `META_PONTE_TOKEN`. |
| URL da ponte | Padrão `https://vitrinecity.onrender.com/api/meta/chat`; sobrescrevível pela env `META_PONTE_URL`. |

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

- **Ponte no Render NO AR E PROVADA:** o Ricardo gravou a chave na env
  `META_API_KEY` do serviço e os testes reais pela ponte passaram — chat
  `muse-ember-1.1` respondeu e `muse-image-2.0` gerou imagem aprovada.
- O gerador foi adaptado pra chamar a ponte (commit desta adaptação); a rota
  direta `api.meta.ai` segue bloqueada na rede da VM e não é mais usada.
- A/B Ember × DeepSeek rodado em 02/01/2027: ver
  `~/workspace/vitrinecity-publish-work/estoque-meta/ab-ember-deepseek/RELATORIO.md`.
