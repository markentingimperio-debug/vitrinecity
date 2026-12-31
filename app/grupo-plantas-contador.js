// Contador REAL do grupo Vitrine Social — piloto 🌱 Ofertas VIP Jardim e Plantas.
// Implementado pelo Ludo em 31/12/2026, a pedido do Ricardo.
//
// Como funciona:
// - A página grupo-plantas.html gera um ID de visitante no navegador
//   (localStorage) e dispara POST /api/grupo-plantas/entrar ao abrir.
// - Cada visitante conta UMA vez (visitor_id único no banco) — recarregar
//   a página não infla o número.
// - GET /api/grupo-plantas/contador devolve { total } de entradas reais;
//   a página exibe 1000 + total (desenho do Ricardo: base 1.000 + reais).
// - GET /api/grupo-plantas/resumo (só admin) mostra o total real, o de
//   hoje e a divisão por origem (UTM) e por dia — sem a base de 1.000.

export function setupGrupoPlantasContador(app, { db, requireAdmin }) {
  db.exec(`CREATE TABLE IF NOT EXISTS grupo_plantas_entradas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visitor_id TEXT NOT NULL UNIQUE,
    utm_source TEXT NOT NULL DEFAULT '',
    utm_medium TEXT NOT NULL DEFAULT '',
    utm_campaign TEXT NOT NULL DEFAULT '',
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
  )`);

  const inserir = db.prepare(
    `INSERT OR IGNORE INTO grupo_plantas_entradas
       (visitor_id, utm_source, utm_medium, utm_campaign)
     VALUES (?, ?, ?, ?)`);
  const contar = db.prepare(
    `SELECT COUNT(*) AS total FROM grupo_plantas_entradas`);
  const total = () => contar.get().total;
  const limpo = (v) => String(v || '').replace(/[^\w\-./]/g, '').slice(0, 80);

  app.get('/api/grupo-plantas/contador', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    res.json({ total: total() });
  });

  app.post('/api/grupo-plantas/entrar', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const body = req.body || {};
    const visitorId = limpo(body.visitorId);
    if (!visitorId || visitorId.length < 8) {
      return res.json({ total: total(), registrado: false });
    }
    const r = inserir.run(
      visitorId,
      limpo(body.utm_source),
      limpo(body.utm_medium),
      limpo(body.utm_campaign));
    res.json({ total: total(), registrado: r.changes > 0 });
  });

  if (typeof requireAdmin === 'function') {
    app.get('/api/grupo-plantas/resumo', requireAdmin, (_req, res) => {
      res.set('Cache-Control', 'no-store');
      const hoje = db.prepare(
        `SELECT COUNT(*) AS n FROM grupo_plantas_entradas
          WHERE date(criado_em) = date('now')`).get().n;
      const porOrigem = db.prepare(
        `SELECT utm_source, utm_medium, utm_campaign, COUNT(*) AS n
           FROM grupo_plantas_entradas
          GROUP BY utm_source, utm_medium, utm_campaign
          ORDER BY n DESC LIMIT 20`).all();
      const porDia = db.prepare(
        `SELECT date(criado_em) AS dia, COUNT(*) AS n
           FROM grupo_plantas_entradas
          GROUP BY dia ORDER BY dia DESC LIMIT 14`).all();
      res.json({ totalReal: total(), hoje, porOrigem, porDia });
    });
  }
}
