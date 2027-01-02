// Galeria — venda automática de imagem HD avulsa (R$ 9,90).
// Implementado pelo Ludo em 01/01/2027, modelo do Ricardo:
// "fechar e entregar automático" — sem WhatsApp.
//
// Como funciona:
// - A galeria (galeria.html, site estático) abre um painel de compra no
//   próprio card: POST /api/galeria/pedido {slug, email} cria o pedido
//   (status aguardando_link) e devolve um código curto (HD-XXXXXX).
// - Um worker do Ludo (worker_vendas_hd.py) lê GET /api/galeria/fila,
//   cria o pedido no Mercado Pago (o token do MP NÃO fica no servidor),
//   grava checkout_url/mp_order_id via POST /api/galeria/atualizar
//   (protegido pelo token da env GALERIA_VENDAS_TOKEN, header x-token —
//   mesma convenção do /api/pagina-sob-demanda/concluir) e, quando o
//   pagamento é confirmado, sobe o arquivo HD e grava download_url +
//   download_expira_em com status entregue.
// - A página acompanha com GET /api/galeria/pedido?codigo=&email=
//   (o e-mail precisa ser o mesmo do pedido) e mostra o botão de
//   download quando o pedido está entregue e o link ainda é válido.
// - GET /api/galeria/resumo (só admin): contagens da fila de vendas.
// Escopo v1: só a imagem avulsa do card. Pacotes 10/30 ficam fora.

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const PRECO = 9.9;
const TETO_DIARIO = 200;
const ALFABETO_CODIGO = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
const STATUS_WORKER = new Set([
  'aguardando_pagamento', 'pago', 'entregue', 'cancelado', 'erro', 'teste',
]);

export function setupGaleriaVendas(app, { db, requireAdmin, publicDir }) {
  db.exec(`CREATE TABLE IF NOT EXISTS galeria_pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL,
    email TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'aguardando_link',
    mp_order_id TEXT,
    checkout_url TEXT,
    download_url TEXT,
    download_expira_em TEXT,
    criado_em TEXT NOT NULL DEFAULT (datetime('now')),
    atualizado_em TEXT NOT NULL DEFAULT (datetime('now'))
  )`);

  const limpo = (v, max = 200) => String(v || '').replace(/\s+/g, ' ').trim().slice(0, max);
  const emailValido = (e) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e) && e.length <= 160;
  const slugValidoFmt = (s) => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s) && s.length >= 3 && s.length <= 80;

  // Slugs vendáveis = os que estão na galeria publicada. A fonte é o
  // manifest.json que o gerador da galeria grava em public/galeria/
  // (slug + título); sem ele, vale a existência da imagem com marca.
  const manifestPath = path.join(publicDir, 'galeria', 'manifest.json');
  const carregarManifest = () => {
    try {
      const arr = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
      if (Array.isArray(arr)) return new Map(arr.map((i) => [i.slug, i.titulo || i.slug]));
    } catch { /* cai pro fallback */ }
    return null;
  };
  const tituloDoSlug = (slug) => {
    const m = carregarManifest();
    if (m) return m.get(slug) || null;
    const marca = path.join(publicDir, 'galeria', 'img', 'marca', `${slug}.jpg`);
    return fs.existsSync(marca) ? slug : null;
  };

  const novoCodigo = () => {
    let c;
    do {
      const b = crypto.randomBytes(6);
      c = 'HD-' + Array.from(b, (x) => ALFABETO_CODIGO[x % ALFABETO_CODIGO.length]).join('');
    } while (porCodigo.get(c));
    return c;
  };

  const porCodigo = db.prepare(`SELECT * FROM galeria_pedidos WHERE codigo = ?`);
  const abertoPorSlugEmail = db.prepare(
    `SELECT * FROM galeria_pedidos
      WHERE slug = ? AND lower(email) = lower(?)
        AND status IN ('aguardando_link', 'aguardando_pagamento', 'pago', 'entregue')
      ORDER BY id DESC LIMIT 1`);
  const inserir = db.prepare(
    `INSERT INTO galeria_pedidos (codigo, slug, email) VALUES (?, ?, ?)`);
  const pedidosHoje = db.prepare(
    `SELECT COUNT(*) AS n FROM galeria_pedidos WHERE date(criado_em) = date('now')`);

  const linkValido = (row) =>
    row.download_url && row.download_expira_em &&
    new Date(row.download_expira_em.replace(' ', 'T')) > new Date();

  const visaoDoComprador = (row) => ({
    codigo: row.codigo,
    slug: row.slug,
    titulo: tituloDoSlug(row.slug),
    preco: PRECO,
    status: row.status,
    checkout_url: ['aguardando_pagamento', 'pago', 'entregue'].includes(row.status)
      ? row.checkout_url : null,
    download_url: row.status === 'entregue' && linkValido(row) ? row.download_url : null,
    download_expira_em: row.status === 'entregue' ? row.download_expira_em : null,
  });

  app.post('/api/galeria/pedido', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const body = req.body || {};
    const slug = limpo(body.slug, 80).toLowerCase();
    const email = limpo(body.email, 160);
    if (!slugValidoFmt(slug) || !tituloDoSlug(slug)) {
      return res.status(422).json({ aceito: false, motivo: 'imagem-invalida' });
    }
    if (!emailValido(email)) {
      return res.status(422).json({ aceito: false, motivo: 'email-invalido' });
    }
    const existente = abertoPorSlugEmail.get(slug, email);
    if (existente) {
      return res.status(200).json({ aceito: true, ...visaoDoComprador(existente) });
    }
    if (pedidosHoje.get().n >= TETO_DIARIO) {
      return res.status(429).json({ aceito: false, motivo: 'limite-diario' });
    }
    const codigo = novoCodigo();
    inserir.run(codigo, slug, email);
    return res.status(201).json({ aceito: true, ...visaoDoComprador(porCodigo.get(codigo)) });
  });

  app.get('/api/galeria/pedido', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const codigo = limpo(req.query.codigo, 20).toUpperCase();
    const email = limpo(req.query.email, 160);
    const row = codigo ? porCodigo.get(codigo) : null;
    if (!row || !email || row.email.toLowerCase() !== email.toLowerCase()) {
      return res.status(404).json({ motivo: 'pedido-nao-encontrado' });
    }
    return res.json(visaoDoComprador(row));
  });

  // Fila do worker (mesmo espírito do /api/pagina-sob-demanda/fila):
  // pedidos aguardando o link de pagamento ou a confirmação dele.
  app.get('/api/galeria/fila', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    const rows = db.prepare(
      `SELECT codigo, slug, email, status, mp_order_id, criado_em
         FROM galeria_pedidos
        WHERE status IN ('aguardando_link', 'aguardando_pagamento')
          AND criado_em >= datetime('now', '-7 days')
        ORDER BY id ASC LIMIT 20`).all();
    res.json({ pedidos: rows });
  });

  app.post('/api/galeria/atualizar', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const token = process.env.GALERIA_VENDAS_TOKEN || process.env.PAGINA_SOB_DEMANDA_TOKEN || '';
    if (!token || req.get('x-token') !== token) {
      return res.status(403).json({ motivo: 'sem-token' });
    }
    const body = req.body || {};
    const codigo = limpo(body.codigo, 20).toUpperCase();
    const row = codigo ? porCodigo.get(codigo) : null;
    if (!row) return res.status(404).json({ motivo: 'pedido-nao-encontrado' });

    const campos = [];
    const valores = [];
    if (body.status !== undefined) {
      if (!STATUS_WORKER.has(body.status)) {
        return res.status(422).json({ motivo: 'status-invalido' });
      }
      campos.push('status = ?'); valores.push(body.status);
    }
    for (const campo of ['mp_order_id', 'checkout_url', 'download_url', 'download_expira_em']) {
      if (body[campo] !== undefined) {
        campos.push(`${campo} = ?`);
        valores.push(limpo(body[campo], campo === 'download_url' || campo === 'checkout_url' ? 1000 : 200) || null);
      }
    }
    if (!campos.length) return res.status(422).json({ motivo: 'nada-para-atualizar' });
    campos.push(`atualizado_em = datetime('now')`);
    valores.push(codigo);
    const r = db.prepare(
      `UPDATE galeria_pedidos SET ${campos.join(', ')} WHERE codigo = ?`).run(...valores);
    return res.json({ atualizado: r.changes > 0, codigo });
  });

  if (typeof requireAdmin === 'function') {
    app.get('/api/galeria/resumo', requireAdmin, (_req, res) => {
      res.set('Cache-Control', 'no-store');
      const porStatus = db.prepare(
        `SELECT status, COUNT(*) AS n FROM galeria_pedidos GROUP BY status`).all();
      const ultimos = db.prepare(
        `SELECT codigo, slug, email, status, criado_em, atualizado_em
           FROM galeria_pedidos ORDER BY id DESC LIMIT 20`).all();
      res.json({ hoje: pedidosHoje.get().n, tetoDiario: TETO_DIARIO, preco: PRECO, porStatus, ultimos });
    });
  }
}
