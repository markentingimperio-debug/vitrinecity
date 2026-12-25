# Banco de Fotos — contas conectadas (equipe/banco-de-fotos/)

Fontes ligadas na esteira do banco de fotos da Vitrine City (Ludo, 2026-12-25):

| Fonte | Conta | Acesso | Uso |
|---|---|---|---|
| Wikimedia Commons | — (sem conta) | API aberta, sem chave | Temas gerais (script baixar_tema.py) |
| Pixabay | markentingimperio@gmail.com (login Google) | Chave de API gratuita com o Ludo (.env local, FORA do repo) | Temas gerais + jardinagem (baixar_pixabay.py) |
| Pexels | markentingimperio@gmail.com (login Google, perfil "luis ricardo") | Chave de API gratuita com o Ludo (.env local, FORA do repo) | Temas gerais + sonhos/casa (baixar_pexels.py) |
| Google Flow (Nano Banana) | markentingimperio@gmail.com, Chrome do PC do Ricardo | Créditos do plano da conta | Imagens de NICHO que os bancos não cobrem (via PC) |

## Regras
- Chave de API NUNCA entra no Git (repo público = vazamento). Quem precisar de
  lote de fotos pede ao Ludo, que baixa e atualiza o indice.csv.
- Toda foto usada registra a página na coluna usada_em do indice.csv.
- Licenças CC BY/BY-SA (Wikimedia) exigem crédito com a fonte do índice.
- Foto de produto = sempre a foto real do produto (banco é pra conteúdo).
