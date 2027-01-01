// Página sob Demanda — fila de páginas pedidas pelos visitantes.
// Implementado pelo Ludo em 01/01/2027, a pedido do Ricardo.
//
// Como funciona:
// - A página /pedir-pagina.html?tema=<slug> dispara POST
//   /api/pagina-sob-demanda ao abrir: o pedido entra na fila (1 termo =
//   1 página, slug único no banco) e o visitante espera na sala de
//   espera (quiz + cupom) consultando o status.
// - GET /api/pagina-sob-demanda/status?slug=<slug>: se o arquivo da
//   página completa já existe no site (public/<cluster>/<slug>.html),
//   o status é "pronta" e a resposta traz a URL final; senão devolve
//   o status da fila.
// - GET /api/pagina-sob-demanda/fila: pedidos aguardando geração
//   (consumido pelo gerador do Ludo, que cria a página e publica).
// - POST /api/pagina-sob-demanda/concluir: marca o pedido como
//   pronta/descartado — só funciona com o token da variável de
//   ambiente PAGINA_SOB_DEMANDA_TOKEN (nunca no código).
// - GET /api/pagina-sob-demanda/resumo (só admin): contagens da fila.
// Piloto: só o cluster "fe". Teto de 50 pedidos novos por dia.

import fs from 'node:fs';
import path from 'node:path';

const CLUSTERS = new Set(['fe']);
const TETO_DIARIO = 50;

export function setupPaginaSobDemanda(app, { db, requireAdmin, publicDir }) {
  db.exec(`CREATE TABLE IF NOT EXISTS pagina_sob_demanda_pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    termo TEXT NOT NULL DEFAULT '',
    cluster TEXT NOT NULL DEFAULT 'fe',
    pagina_origem TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'fila',
    criado_em TEXT NOT NULL DEFAULT (datetime('now')),
    pronto_em TEXT
  )`);

  const limpo = (v, max = 120) => String(v || '').replace(/\s+/g, ' ').trim().slice(0, max);
  const slugValido = (s) => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s) && s.length >= 8 && s.length <= 70;
  const slugify = (t) => t.toLowerCase().normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 70);

  const arquivoExiste = (cluster, slug) =>
    fs.existsSync(path.join(publicDir, cluster, `${slug}.html`));
  const urlFinal = (cluster, slug) => `/${cluster}/${slug}.html`;

  const porSlug = db.prepare(
    `SELECT * FROM pagina_sob_demanda_pedidos WHERE slug = ?`);
  const inserir = db.prepare(
    `INSERT OR IGNORE INTO pagina_sob_demanda_pedidos
       (slug, termo, cluster, pagina_origem) VALUES (?, ?, ?, ?)`);
  const marcarPronta = db.prepare(
    `UPDATE pagina_sob_demanda_pedidos
        SET status = 'pronta', pronto_em = datetime('now')
      WHERE slug = ? AND status != 'pronta'`);
  const pedidosHoje = db.prepare(
    `SELECT COUNT(*) AS n FROM pagina_sob_demanda_pedidos
      WHERE date(criado_em) = date('now')`);

  const statusDe = (row) => {
    if (!row) return null;
    if (row.status !== 'pronta' && arquivoExiste(row.cluster, row.slug)) {
      marcarPronta.run(row.slug);
      row = porSlug.get(row.slug);
    }
    return {
      slug: row.slug,
      termo: row.termo,
      cluster: row.cluster,
      status: row.status,
      url: row.status === 'pronta' ? urlFinal(row.cluster, row.slug) : null,
    };
  };

  app.post('/api/pagina-sob-demanda', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const body = req.body || {};
    const termo = limpo(body.termo, 120);
    const cluster = CLUSTERS.has(body.cluster) ? body.cluster : 'fe';
    let slug = limpo(body.slug, 70).toLowerCase();
    if (!slugValido(slug)) slug = slugify(termo || slug);
    const palavras = termo ? termo.split(' ').filter(Boolean).length : 0;
    if (!slugValido(slug) || (termo && (palavras < 2 || palavras > 12))) {
      return res.status(422).json({ aceito: false, motivo: 'termo-invalido' });
    }
    if (arquivoExiste(cluster, slug)) {
      inserir.run(slug, termo, cluster, limpo(body.pagina_origem, 200));
      marcarPronta.run(slug);
      return res.json({ aceito: true, slug, cluster, status: 'pronta', url: urlFinal(cluster, slug) });
    }
    const existente = porSlug.get(slug);
    if (!existente && pedidosHoje.get().n >= TETO_DIARIO) {
      return res.status(429).json({ aceito: false, motivo: 'limite-diario' });
    }
    inserir.run(slug, termo, cluster, limpo(body.pagina_origem, 200));
    const st = statusDe(porSlug.get(slug));
    return res.status(202).json({ aceito: true, ...st });
  });

  app.get('/api/pagina-sob-demanda/status', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const slug = limpo(req.query.slug, 70).toLowerCase();
    if (!slugValido(slug)) return res.status(422).json({ motivo: 'slug-invalido' });
    const row = porSlug.get(slug);
    if (row) return res.json(statusDe(row));
    // Sem pedido registrado: a página pode já existir mesmo assim.
    for (const cluster of CLUSTERS) {
      if (arquivoExiste(cluster, slug)) {
        return res.json({ slug, cluster, status: 'pronta', url: urlFinal(cluster, slug) });
      }
    }
    return res.json({ slug, status: 'desconhecido' });
  });

  app.get('/api/pagina-sob-demanda/fila', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    const rows = db.prepare(
      `SELECT slug, termo, cluster, criado_em
         FROM pagina_sob_demanda_pedidos
        WHERE status = 'fila' ORDER BY id ASC LIMIT 20`).all();
    res.json({ pedidos: rows.filter((r) => !arquivoExiste(r.cluster, r.slug)) });
  });

  app.post('/api/pagina-sob-demanda/concluir', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const token = process.env.PAGINA_SOB_DEMANDA_TOKEN || '';
    if (!token || req.get('x-token') !== token) {
      return res.status(403).json({ motivo: 'sem-token' });
    }
    const body = req.body || {};
    const slug = limpo(body.slug, 70).toLowerCase();
    const status = ['pronta', 'descartado'].includes(body.status) ? body.status : null;
    if (!slugValido(slug) || !status) {
      return res.status(422).json({ motivo: 'dados-invalidos' });
    }
    const r = db.prepare(
      `UPDATE pagina_sob_demanda_pedidos
          SET status = ?, pronto_em = datetime('now')
        WHERE slug = ?`).run(status, slug);
    res.json({ atualizado: r.changes > 0, slug, status });
  });

  if (typeof requireAdmin === 'function') {
    app.get('/api/pagina-sob-demanda/resumo', requireAdmin, (_req, res) => {
      res.set('Cache-Control', 'no-store');
      const porStatus = db.prepare(
        `SELECT status, COUNT(*) AS n FROM pagina_sob_demanda_pedidos
          GROUP BY status`).all();
      const ultimos = db.prepare(
        `SELECT slug, termo, cluster, status, criado_em
           FROM pagina_sob_demanda_pedidos ORDER BY id DESC LIMIT 20`).all();
      res.json({ hoje: pedidosHoje.get().n, tetoDiario: TETO_DIARIO, porStatus, ultimos });
    });
  }
}
