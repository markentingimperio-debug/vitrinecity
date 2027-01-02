// Painel da Operação — Mini App do Telegram.
// Aprovado pelo Ricardo em 02/01/2027: um botão no chat do bot
// @agrotecnicavendas_bot abre este painel DENTRO do Telegram com a
// saúde das conexões e os comandos básicos (pausar/retomar por rede).
//
// Como funciona:
// - A página é app/public/painel-telegram.html (GitHub Pages serve em
//   vitrinecity.com/painel-telegram.html; o botão de menu do bot aponta
//   pra ela) e consome este módulo pela API do Render.
// - GET /api/painel/resumo: devolve o snapshot painel-status.json
//   (gerado pelo exportar_painel.py do Distribuidor Social a partir do
//   config.json + estado-redes.json + fila + log do poster, versionado
//   em app/public/) mesclado com dados vivos deste servidor: o contador
//   REAL do grupo Plantas (banco) e as pausas manuais (banco).
// - GET /api/painel/pausas: { pausas: { rede: true/false } } — lido
//   pelo distribuidor.py no início de cada rodada, que mescla no
//   estado-redes.json (campo pausa_manual) e honra a pausa.
// - POST /api/painel/pausar { rede, acao: 'pausar'|'retomar', initData }:
//   grava a pausa AQUI (fonte da verdade). Exige initData válido do
//   Telegram WebApp, validado por HMAC com o token do bot.
//
// PENDÊNCIA DE CONFIGURAÇÃO (não é código): a validação dos comandos
// precisa da variável de ambiente TELEGRAM_BOT_TOKEN no serviço do
// Render (o valor é o token do bot @agrotecnicavendas_bot, que vive no
// cofre — NUNCA escrever o token neste repo). Enquanto a env não
// existir, POST /pausar responde 503 com esta pendência e a leitura
// (resumo/pausas) funciona normalmente. Opcional recomendado:
// PAINEL_TELEGRAM_ADMIN_ID com o ID numérico do Telegram do Ricardo —
// com ela, só ele executa comandos; sem ela, qualquer usuário com
// initData válido do bot consegue pausar/retomar.

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const REDES_COMANDO = new Set([
  'telegram', 'instagram_story', 'instagram_feed',
  'facebook_story', 'facebook_post',
]);

export function validarInitData(initData, botToken) {
  if (!initData || !botToken) return { ok: false, motivo: 'sem-dados' };
  let params;
  try {
    params = new URLSearchParams(String(initData));
  } catch {
    return { ok: false, motivo: 'init-data-invalido' };
  }
  const hash = params.get('hash');
  if (!hash) return { ok: false, motivo: 'sem-hash' };
  params.delete('hash');
  const dcs = [...params.entries()]
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .map(([k, v]) => `${k}=${v}`)
    .join('\n');
  const secret = crypto.createHmac('sha256', 'WebAppData').update(botToken).digest();
  const calculado = crypto.createHmac('sha256', secret).update(dcs).digest('hex');
  const a = Buffer.from(calculado, 'hex');
  const b = Buffer.from(hash, 'hex');
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) {
    return { ok: false, motivo: 'assinatura-invalida' };
  }
  const authDate = Number(params.get('auth_date') || 0);
  if (!authDate || Date.now() / 1000 - authDate > 24 * 3600) {
    return { ok: false, motivo: 'init-data-expirado' };
  }
  let user = null;
  try {
    user = JSON.parse(params.get('user') || 'null');
  } catch { /* user fica null */ }
  return { ok: true, user };
}

export function setupPainelTelegram(app, { db, publicDir }) {
  db.exec(`CREATE TABLE IF NOT EXISTS painel_pausas (
    rede TEXT PRIMARY KEY,
    pausado INTEGER NOT NULL DEFAULT 0,
    atualizado_em TEXT NOT NULL DEFAULT (datetime('now'))
  )`);

  const snapshotPath = path.join(publicDir, 'painel-status.json');
  const lerSnapshot = () => {
    try {
      return JSON.parse(fs.readFileSync(snapshotPath, 'utf8'));
    } catch {
      return null;
    }
  };
  const pausasDb = () => {
    const out = {};
    for (const r of db.prepare(`SELECT rede, pausado FROM painel_pausas`).all()) {
      out[r.rede] = !!r.pausado;
    }
    return out;
  };
  const totalGrupo = () => {
    try {
      return db.prepare(
        `SELECT COUNT(*) AS total FROM grupo_plantas_entradas`).get().total;
    } catch {
      return null;
    }
  };
  const grupoHoje = () => {
    try {
      return db.prepare(
        `SELECT COUNT(*) AS n FROM grupo_plantas_entradas
          WHERE date(criado_em) = date('now')`).get().n;
    } catch {
      return null;
    }
  };

  app.get('/api/painel/pausas', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    res.json({ pausas: pausasDb() });
  });

  app.get('/api/painel/resumo', (_req, res) => {
    res.set('Cache-Control', 'no-store');
    const snap = lerSnapshot();
    const pausas = pausasDb();
    const total = totalGrupo();
    const resumo = {
      geradoEm: snap?.geradoEm || null,
      snapshotDisponivel: !!snap,
      destinos: snap?.destinos || null,
      redesDistribuidor: snap?.redesDistribuidor || {},
      fila: snap?.fila || null,
      poster: snap?.poster || null,
      grupoPlantas: total === null ? null : {
        totalReal: total,
        exibido: 1000 + total,
        hoje: grupoHoje(),
      },
      pausas,
      comandos: {
        validacaoConfigurada: !!process.env.TELEGRAM_BOT_TOKEN,
        redes: [...REDES_COMANDO],
      },
    };
    // A pausa gravada aqui manda no que o painel mostra, mesmo que o
    // snapshot (gerado na última rodada do distribuidor) esteja atrás.
    for (const [rede, pausado] of Object.entries(pausas)) {
      if (resumo.redesDistribuidor[rede]) {
        resumo.redesDistribuidor[rede].pausaManual = pausado;
      }
    }
    res.json(resumo);
  });

  app.post('/api/painel/pausar', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const token = process.env.TELEGRAM_BOT_TOKEN || '';
    if (!token) {
      return res.status(503).json({
        ok: false,
        motivo: 'validacao-nao-configurada',
        pendencia: 'Criar a variável de ambiente TELEGRAM_BOT_TOKEN no serviço do Render com o token do bot @agrotecnicavendas_bot (valor fica só no Render/cofre, nunca no repo).',
      });
    }
    const body = req.body || {};
    const rede = String(body.rede || '');
    const acao = body.acao === 'retomar' ? 'retomar' : body.acao === 'pausar' ? 'pausar' : null;
    if (!REDES_COMANDO.has(rede) || !acao) {
      return res.status(422).json({ ok: false, motivo: 'dados-invalidos' });
    }
    const v = validarInitData(body.initData, token);
    if (!v.ok) return res.status(403).json({ ok: false, motivo: v.motivo });
    const adminId = (process.env.PAINEL_TELEGRAM_ADMIN_ID || '').trim();
    if (adminId && String(v.user?.id || '') !== adminId) {
      return res.status(403).json({ ok: false, motivo: 'usuario-nao-autorizado' });
    }
    const pausado = acao === 'pausar' ? 1 : 0;
    db.prepare(
      `INSERT INTO painel_pausas (rede, pausado, atualizado_em)
       VALUES (?, ?, datetime('now'))
       ON CONFLICT(rede) DO UPDATE SET pausado = excluded.pausado,
         atualizado_em = datetime('now')`).run(rede, pausado);
    res.json({ ok: true, rede, pausado: !!pausado });
  });
}
