// Ponte Meta Model API — proxy server-side pra API de modelos da Meta.
// Escolhida pelo Ricardo em 02/01/2027: a rede da VM do Ludo bloqueia a
// saída pra api.meta.ai (proxy responde 403 policy_denied), mas este
// servidor (Render) alcança a internet normalmente. A produção do Ludo
// chama ESTA ponte em vez de chamar a Meta direto.
//
// Como funciona:
// - GET /api/meta/status: diz apenas se as envs estão configuradas
//   ({ chave_configurada, token_configurado }) — NUNCA valores.
// - POST /api/meta/chat { prompt, modelo? }: chama
//   https://api.meta.ai/v1/chat/completions com a chave da env
//   META_API_KEY e devolve conteúdo + usage da resposta.
//   Modelo padrão: env META_MODELO_TEXTO ou 'muse-ember-1.1'.
// - POST /api/meta/image { prompt, modelo? }: chama
//   https://api.meta.ai/v1/images/generations (modelo padrão: env
//   META_MODELO_IMAGEM ou 'muse-image-2.0') e devolve a resposta da
//   API (URL/base64, o que ela retornar).
// - Os POSTs exigem o header x-token igual à env META_PROXY_TOKEN
//   (mesma convenção do /api/galeria/atualizar e do
//   /api/pagina-sob-demanda/concluir). Token errado/ausente: 401.
//
// PENDÊNCIA DE CONFIGURAÇÃO (não é código): duas variáveis de ambiente
// no serviço do Render, valores SÓ no painel do Render — NUNCA neste
// repo:
// - META_API_KEY: a chave da Meta Model API (dev.meta.ai), colada pelo
//   Ricardo. Enquanto não existir, os POSTs respondem 503
//   "aguardando-chave" e o status mostra chave_configurada:false.
// - META_PROXY_TOKEN: token interno gerado pelo Ludo, que os chamadores
//   (workers da VM) mandam no header x-token. Enquanto não existir, os
//   POSTs respondem 503 "ponte-nao-configurada" (mesmo padrão do
//   TELEGRAM_BOT_TOKEN no painel-telegram.js).

const META_BASE = 'https://api.meta.ai/v1';
const TIMEOUT_CHAT_MS = 120000;
const TIMEOUT_IMAGEM_MS = 240000;

export function setupMetaApi(app) {
  const chave = () => String(process.env.META_API_KEY || '').trim();
  const tokenPonte = () => String(process.env.META_PROXY_TOKEN || '').trim();

  const proteger = (req, res) => {
    res.set('Cache-Control', 'no-store');
    const esperado = tokenPonte();
    if (!esperado) {
      res.status(503).json({
        ok: false,
        motivo: 'ponte-nao-configurada',
        pendencia: 'Criar a variável de ambiente META_PROXY_TOKEN no serviço do Render (token interno do Ludo; valor fica só no Render, nunca no repo).',
      });
      return false;
    }
    if (req.get('x-token') !== esperado) {
      res.status(401).json({ ok: false, motivo: 'token-invalido' });
      return false;
    }
    if (!chave()) {
      res.status(503).json({
        ok: false,
        motivo: 'aguardando-chave',
        pendencia: 'Criar a variável de ambiente META_API_KEY no serviço do Render com a chave da Meta Model API (dev.meta.ai), colada pelo Ricardo — valor fica só no Render/cofre, nunca no repo.',
      });
      return false;
    }
    return true;
  };

  const chamarMeta = async (caminho, corpo, timeoutMs) => {
    const response = await fetch(`${META_BASE}${caminho}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${chave()}`,
      },
      body: JSON.stringify(corpo),
      signal: AbortSignal.timeout(timeoutMs),
    });
    let data = null;
    try {
      data = await response.json();
    } catch { /* resposta sem JSON: data fica null */ }
    return { response, data };
  };

  const erroDaApi = (res, status, data) => res.status(status).json({
    ok: false,
    motivo: 'erro-meta-api',
    // Mensagem de erro da própria API (não contém a chave).
    detalhe: data?.error?.message || data?.message || 'sem detalhe da API',
  });

  app.get('/api/meta/status', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    res.json({
      chave_configurada: !!chave(),
      token_configurado: !!tokenPonte(),
    });
  });

  app.post('/api/meta/chat', async (req, res) => {
    if (!proteger(req, res)) return;
    const body = req.body || {};
    const prompt = String(body.prompt || '').trim();
    if (!prompt) {
      return res.status(422).json({ ok: false, motivo: 'prompt-obrigatorio' });
    }
    const modelo = String(body.modelo || '').trim()
      || String(process.env.META_MODELO_TEXTO || '').trim()
      || 'muse-ember-1.1';
    try {
      const { response, data } = await chamarMeta('/chat/completions', {
        model: modelo,
        messages: [{ role: 'user', content: prompt }],
      }, TIMEOUT_CHAT_MS);
      if (!response.ok) return erroDaApi(res, response.status, data);
      return res.json({
        ok: true,
        modelo,
        conteudo: data?.choices?.[0]?.message?.content ?? null,
        usage: data?.usage || null,
        resposta: data,
      });
    } catch (err) {
      return res.status(502).json({
        ok: false,
        motivo: 'falha-ao-chamar-meta-api',
        detalhe: err?.name === 'TimeoutError' ? 'tempo esgotado aguardando a Meta API' : 'erro de rede ao chamar a Meta API',
      });
    }
  });

  app.post('/api/meta/image', async (req, res) => {
    if (!proteger(req, res)) return;
    const body = req.body || {};
    const prompt = String(body.prompt || '').trim();
    if (!prompt) {
      return res.status(422).json({ ok: false, motivo: 'prompt-obrigatorio' });
    }
    const modelo = String(body.modelo || '').trim()
      || String(process.env.META_MODELO_IMAGEM || '').trim()
      || 'muse-image-2.0';
    try {
      const { response, data } = await chamarMeta('/images/generations', {
        model: modelo,
        prompt,
      }, TIMEOUT_IMAGEM_MS);
      if (!response.ok) return erroDaApi(res, response.status, data);
      return res.json({
        ok: true,
        modelo,
        dados: data?.data || null,
        resposta: data,
      });
    } catch (err) {
      return res.status(502).json({
        ok: false,
        motivo: 'falha-ao-chamar-meta-api',
        detalhe: err?.name === 'TimeoutError' ? 'tempo esgotado aguardando a Meta API' : 'erro de rede ao chamar a Meta API',
      });
    }
  });
}
