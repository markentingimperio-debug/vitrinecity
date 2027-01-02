// Ponte Feeds G1 — proxy server-side pros feeds RSS públicos do G1
// (g1.globo.com/rss/g1/...). Motivo (02/01/2027): a rede da VM do Ludo
// bloqueia a saída pro domínio globo.com (os 15 feeds testados no piloto
// da Conexão G1 retornaram 000/destination_unavailable da VM — ver
// conexao-g1/feeds-status.md), mas este servidor (Render) alcança a
// internet por outra saída. É o mesmo padrão das pontes da Meta
// (meta-api.js) e das Loterias (loterias-api.js).
//
// Como funciona:
// - GET /api/g1/status: diz apenas se o token está configurado
//   ({ token_configurado }) — NUNCA valores.
// - GET /api/g1/feed?nome=<editoria>: busca o RSS da editoria, faz o
//   parse e devolve { ok, feed, total, itens: [{ titulo, link, data }] }.
//   Editoria fora da lista: 422 (use nome=geral pro feed principal).
// - GET /api/g1/feeds: busca TODOS os feeds da lista e devolve o mesmo
//   formato por editoria, em { ok, gerado_em, feeds: { nome: {...} } }.
//   É a chamada que o coletor da Conexão G1 usa no ciclo de 2h.
// - A ponte devolve só TÍTULO + LINK + DATA de cada item — nunca o corpo
//   das matérias. A Conexão G1 usa o G1 só como radar de assuntos; o
//   conteúdo publicado é 100% autoral (regra do piloto).
// - Proteção: header x-token igual à env META_PROXY_TOKEN — a MESMA
//   convenção e o mesmo token interno das outras pontes, que já está
//   configurado no serviço do Render e no arquivo local dos workers
//   (fora do git). Token errado/ausente: 401. Env ausente: 503
//   "ponte-nao-configurada".

const G1_BASE = 'https://g1.globo.com/rss/g1';
const TIMEOUT_MS = 20000;

const FEEDS = {
  geral: '',
  economia: 'economia/',
  educacao: 'educacao/',
  saude: 'saude/',
  agro: 'agro/',
  'concursos-e-emprego': 'concursos-e-emprego/',
  politica: 'politica/',
  mundo: 'mundo/',
  tecnologia: 'tecnologia/',
  'ciencia-e-saude': 'ciencia-e-saude/',
  bemestar: 'bemestar/',
  'pop-arte': 'pop-arte/',
  esporte: 'esporte/',
  carros: 'carros/',
  'turismo-e-viagem': 'turismo-e-viagem/',
};

const decodificar = (s) => String(s || '')
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/&lt;/g, '<')
  .replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"')
  .replace(/&#0?39;|&apos;/g, "'")
  .replace(/&amp;/g, '&')
  .trim();

const campo = (bloco, tag) => {
  const m = bloco.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)</${tag}>`, 'i'));
  return m ? decodificar(m[1]) : '';
};

// Parse mínimo de RSS 2.0: extrai título, link e data de cada <item>.
// Não usa dependência externa de propósito (o app não tem parser XML).
const parseRss = (xml) => {
  const itens = [];
  const blocos = String(xml || '').match(/<item[\s>][\s\S]*?<\/item>/gi) || [];
  for (const bloco of blocos) {
    const titulo = campo(bloco, 'title');
    const link = campo(bloco, 'link');
    if (!titulo || !link) continue;
    itens.push({ titulo, link, data: campo(bloco, 'pubDate') || null });
  }
  return itens;
};

export function setupG1FeedsApi(app) {
  const tokenPonte = () => String(process.env.META_PROXY_TOKEN || '').trim();

  const proteger = (req, res) => {
    res.set('Cache-Control', 'no-store');
    const esperado = tokenPonte();
    if (!esperado) {
      res.status(503).json({
        ok: false,
        motivo: 'ponte-nao-configurada',
        pendencia: 'A variável de ambiente META_PROXY_TOKEN não está definida neste serviço (é a mesma das pontes da Meta e das Loterias).',
      });
      return false;
    }
    if (req.get('x-token') !== esperado) {
      res.status(401).json({ ok: false, motivo: 'token-invalido' });
      return false;
    }
    return true;
  };

  const buscarFeed = async (nome) => {
    const response = await fetch(`${G1_BASE}/${FEEDS[nome]}`, {
      headers: {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        Accept: 'application/rss+xml, application/xml, text/xml, */*',
      },
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (!response.ok) {
      return { ok: false, feed: nome, motivo: 'g1-recusou', status_g1: response.status };
    }
    const xml = await response.text();
    const itens = parseRss(xml);
    if (!itens.length) {
      return { ok: false, feed: nome, motivo: 'rss-sem-itens' };
    }
    return { ok: true, feed: nome, total: itens.length, itens };
  };

  app.get('/api/g1/status', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    res.json({ token_configurado: !!tokenPonte() });
  });

  app.get('/api/g1/feed', async (req, res) => {
    if (!proteger(req, res)) return;
    const nome = String(req.query.nome || 'geral').toLowerCase();
    if (!(nome in FEEDS)) {
      return res.status(422).json({ ok: false, motivo: 'feed-desconhecido', feeds_validos: Object.keys(FEEDS) });
    }
    try {
      const resultado = await buscarFeed(nome);
      return res.status(resultado.ok ? 200 : 502).json(resultado);
    } catch (err) {
      return res.status(502).json({
        ok: false,
        motivo: 'falha-ao-chamar-g1',
        detalhe: err?.name === 'TimeoutError' ? 'tempo esgotado aguardando o G1' : 'erro de rede ao chamar o G1',
      });
    }
  });

  app.get('/api/g1/feeds', async (req, res) => {
    if (!proteger(req, res)) return;
    const nomes = Object.keys(FEEDS);
    const resultados = await Promise.all(nomes.map(async (nome) => {
      try {
        return [nome, await buscarFeed(nome)];
      } catch (err) {
        return [nome, {
          ok: false,
          feed: nome,
          motivo: 'falha-ao-chamar-g1',
          detalhe: err?.name === 'TimeoutError' ? 'tempo esgotado aguardando o G1' : 'erro de rede ao chamar o G1',
        }];
      }
    }));
    const feeds = Object.fromEntries(resultados);
    const okTotal = resultados.filter(([, r]) => r.ok).length;
    return res.json({
      ok: okTotal > 0,
      gerado_em: new Date().toISOString(),
      feeds_ok: okTotal,
      feeds_total: nomes.length,
      feeds,
    });
  });
}
