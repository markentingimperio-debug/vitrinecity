// Ponte Loterias Caixa — proxy server-side pra API pública das
// Loterias Caixa (servicebus2.caixa.gov.br/portaldeloterias/api/<mod>).
// Motivo (02/01/2027): a Caixa bloqueia (HTTP 403, WAF Azion) acessos de
// IPs de datacenter fora do Brasil — a VM do Ludo toma 403 na chamada
// direta. Este servidor (Render) tenta a mesma chamada oficial; o
// atualizador (automacao/loterias/atualizar_loterias.py) usa a ponte
// quando a rota direta falha.
//
// Como funciona:
// - GET /api/loterias/status: diz apenas se o token está configurado
//   ({ token_configurado }) — NUNCA valores.
// - GET /api/loterias/:modalidade: busca o JSON oficial da Caixa da
//   modalidade e devolve { ok, modalidade, dados }. Modalidades fora da
//   lista das 10 oficiais: 422.
// - Proteção: header x-token igual à env META_PROXY_TOKEN — a MESMA
//   convenção e o mesmo token interno da ponte da Meta (meta-api.js),
//   que já está configurado no serviço do Render e no arquivo local dos
//   workers (fora do git). Token errado/ausente: 401. Env ausente: 503
//   "ponte-nao-configurada".

const CAIXA_BASE = 'https://servicebus2.caixa.gov.br/portaldeloterias/api';
const TIMEOUT_MS = 30000;

const MODALIDADES = new Set([
  'megasena', 'quina', 'lotofacil', 'lotomania', 'duplasena',
  'timemania', 'diadesorte', 'maismilionaria', 'federal', 'loteca',
]);

export function setupLoteriasApi(app) {
  const tokenPonte = () => String(process.env.META_PROXY_TOKEN || '').trim();

  const proteger = (req, res) => {
    res.set('Cache-Control', 'no-store');
    const esperado = tokenPonte();
    if (!esperado) {
      res.status(503).json({
        ok: false,
        motivo: 'ponte-nao-configurada',
        pendencia: 'A variável de ambiente META_PROXY_TOKEN não está definida neste serviço (é a mesma da ponte da Meta).',
      });
      return false;
    }
    if (req.get('x-token') !== esperado) {
      res.status(401).json({ ok: false, motivo: 'token-invalido' });
      return false;
    }
    return true;
  };

  app.get('/api/loterias/status', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    res.json({ token_configurado: !!tokenPonte() });
  });

  app.get('/api/loterias/:modalidade', async (req, res) => {
    if (!proteger(req, res)) return;
    const modalidade = String(req.params.modalidade || '').toLowerCase();
    if (!MODALIDADES.has(modalidade)) {
      return res.status(422).json({ ok: false, motivo: 'modalidade-desconhecida' });
    }
    try {
      const response = await fetch(`${CAIXA_BASE}/${modalidade}`, {
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
          Accept: 'application/json, text/plain, */*',
          Referer: 'https://loterias.caixa.gov.br/',
        },
        signal: AbortSignal.timeout(TIMEOUT_MS),
      });
      if (!response.ok) {
        return res.status(502).json({
          ok: false,
          motivo: 'caixa-recusou',
          status_caixa: response.status,
        });
      }
      let data = null;
      try {
        data = await response.json();
      } catch { /* resposta sem JSON: data fica null */ }
      if (!data) {
        return res.status(502).json({ ok: false, motivo: 'caixa-sem-json' });
      }
      return res.json({ ok: true, modalidade, dados: data });
    } catch (err) {
      return res.status(502).json({
        ok: false,
        motivo: 'falha-ao-chamar-caixa',
        detalhe: err?.name === 'TimeoutError' ? 'tempo esgotado aguardando a Caixa' : 'erro de rede ao chamar a Caixa',
      });
    }
  });
}
