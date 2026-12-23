// Node.js 18+ | node scripts/indexnow-submit.js <URL-do-sitemap|arquivo.txt>
const HOST = 'vitrinecity.com';
const ENDPOINT = 'https://api.indexnow.org/indexnow';
const LIMITE = 10_000;
const chave = process.env.INDEXNOW_KEY?.trim();
const resumo = { total: 0, ok: 0, enviadas: 0, erros: 0 };

function erro(mensagem) {
  resumo.erros++;
  console.error(mensagem);
}

function decodificar(texto) {
  const entidades = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
  return texto.trim().replace(/&(#x[\da-fA-F]+|#\d+|amp|lt|gt|quot|apos);/g,
    (_, nome) => entidades[nome] ?? String.fromCodePoint(
      nome.startsWith('#x') ? parseInt(nome.slice(2), 16) : Number(nome.slice(1))
    ));
}

async function lerEntrada(origem, visitados = new Set()) {
  if (!/^https?:\/\//i.test(origem)) {
    if (visitados.size || !/\.txt$/i.test(origem)) throw new Error('Entrada inválida: ' + origem);
    const { readFile } = await import('node:fs/promises');
    return (await readFile(origem, 'utf8')).split(/\r?\n/).map(l => l.trim()).filter(Boolean);
  }

  // Evita ciclos em índices que apontam para outros sitemaps.
  if (visitados.has(origem)) return [];
  visitados.add(origem);
  const resposta = await fetch(origem, { signal: AbortSignal.timeout(30000) });
  if (!resposta.ok) throw new Error(origem + ' — HTTP ' + resposta.status);
  const xml = (await resposta.text()).replace(/<!--[\s\S]*?-->/g, '');
  const indice = /<(?:[\w.-]+:)?sitemapindex\b/i.test(xml);
  if (!indice && !/<(?:[\w.-]+:)?urlset\b/i.test(xml)) throw new Error('Sitemap inválido: ' + origem);

  // Lê apenas o loc principal, ignorando extensões como image:loc.
  const padrao = /<((?:[\w.-]+:)?)(url|sitemap)\b[^>]*>\s*<\1loc\b[^>]*>([\s\S]*?)<\/\1loc\s*>/gi;
  const urls = [];
  for (const [, , tipo, valor] of xml.matchAll(padrao)) {
    if (indice !== (tipo.toLowerCase() === 'sitemap')) continue;
    const cdata = valor.trim().match(/^<!\[CDATA\[([\s\S]*?)\]\]>$/);
    const url = cdata ? cdata[1].trim() : decodificar(valor);
    if (!indice) urls.push(url);
    else {
      try {
        for (const pagina of await lerEntrada(url, visitados)) urls.push(pagina);
      } catch (e) {
        erro(e.message);
      }
    }
  }
  if (!urls.length) throw new Error('Nenhuma URL encontrada em ' + origem);
  return urls;
}

async function verificar(url) {
  try {
    const endereco = new URL(url);
    if (!['http:', 'https:'].includes(endereco.protocol)) throw new Error('Protocolo inválido');
    // Consulta a URL original sem transformar redirecionamentos em HTTP 200.
    const resposta = await fetch(endereco, { redirect: 'manual', signal: AbortSignal.timeout(15000) });
    await resposta.body?.cancel();
    const registro = 'HTTP ' + resposta.status + ' — ' + url;
    if (resposta.status !== 200) return erro(registro);
    resumo.ok++;
    console.log(registro);
    if (endereco.host !== HOST) return erro('Fora do domínio do IndexNow: ' + url);
    return endereco.href;
  } catch (e) {
    erro(url + ' — ' + e.message);
  }
}

async function enviar(urls) {
  for (let i = 0; i < urls.length; i += LIMITE) {
    const urlList = urls.slice(i, i + LIMITE);
    const lote = 'IndexNow, lote ' + (i / LIMITE + 1) + ' (' + urlList.length + ' URLs)';
    try {
      const resposta = await fetch(ENDPOINT, {
        method: 'POST',
        redirect: 'error',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        body: JSON.stringify({ host: HOST, key: chave, urlList }),
        signal: AbortSignal.timeout(30000)
      });
      await resposta.body?.cancel();
      // HTTP 202 indica recebimento com validação da chave pendente.
      if (![200, 202].includes(resposta.status)) throw new Error('HTTP ' + resposta.status);
      resumo.enviadas += urlList.length;
      console.log(lote + ' — HTTP ' + resposta.status);
    } catch (e) {
      erro(lote + ' — ' + e.message);
    }
  }
}

async function executar() {
  if (!chave) console.warn('INDEXNOW_KEY vazia ou ausente. Envio ao IndexNow desativado.');
  const origem = process.argv[2];
  if (!origem) throw new Error('Uso: node scripts/indexnow-submit.js <URL-do-sitemap|arquivo.txt>');
  const urls = await lerEntrada(origem);
  resumo.total = urls.length;
  if (!urls.length) throw new Error('Arquivo vazio.');

  // Limita a cinco consultas simultâneas e evita envios duplicados.
  const validas = new Set();
  for (let i = 0; i < urls.length; i += 5) {
    const resultados = await Promise.all(urls.slice(i, i + 5).map(verificar));
    for (const url of resultados) if (url) validas.add(url);
  }
  if (chave) await enviar([...validas]);
}

executar().catch(e => erro(e.message)).finally(() => {
  console.log('\nRelatório final');
  console.log('Total de URLs:', resumo.total);
  console.log('HTTP 200:', resumo.ok);
  console.log('Enviadas ao IndexNow:', resumo.enviadas);
  console.log('Erros encontrados:', resumo.erros);
  if (resumo.erros) process.exitCode = 1;
});
