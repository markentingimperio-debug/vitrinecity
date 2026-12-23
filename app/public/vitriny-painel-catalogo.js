/* Painel-Catalogo — Vitrine City (primeira tela)
   Lojas: dados que a plataforma ja expoe — GET /api/marketplace/stores
   (mesma fonte do registro de lojas da cidade, vitriny-spatial-store-registry.js),
   com fallback para /api/maps/stores e, por ultimo, para as 5 lojas com fachada
   em app/public/assets/ (Agrotecnica, Cafe Aroma, TikTok Shop, Kiwify, Clicolo).
   Ofertas: 4 ofertas REAIS do seed da Agrotecnica (seed-store-products.mjs).
   Cadastro: POST /api/leads (mesmo padrao JSON de loja-agrotecnica.html). */
(function () {
  'use strict';
  var LOJAS_FALLBACK = [
    { nome: 'Agrotecnica', desc: 'Plantas e jardim', img: '/assets/fachada-agrotecnica.webp', url: '/loja-agrotecnica.html', oferta: true },
    { nome: 'Café Aroma', desc: 'Café', img: '/assets/fachada-cafe-aroma.webp', url: '/loja/cafe-aroma', oferta: false },
    { nome: 'TikTok Shop', desc: 'Ofertas e achadinhos', img: '/assets/fachada-tiktok-shop.webp', url: '/loja/tiktok-shop', oferta: false },
    { nome: 'Kiwify', desc: 'Cursos e produtos digitais', img: '/assets/fachada-kiwify.webp', url: '/loja/kiwify', oferta: false },
    { nome: 'Clicolo', desc: 'Ofertas', img: '/assets/fachada-clicolo.webp', url: '/loja/clicolo', oferta: false }
  ];
  var OFERTAS = [
    { nome: 'Terra vegetal adubada — 12 kg', preco: 'R$ 27,00', url: '/loja-agrotecnica.html' },
    { nome: 'Terra vegetal adubada — 6 kg', preco: 'R$ 17,00', url: '/loja-agrotecnica.html' },
    { nome: 'NPK 10-10-10 — 3 kg', preco: 'R$ 13,90', url: '/loja-agrotecnica.html' },
    { nome: 'Bicarbonato de sódio — 1 kg', preco: 'R$ 15,55', url: '/loja-agrotecnica.html' }
  ];
  var pausado = false;
  function el(tag, cls, texto) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (texto != null) n.textContent = texto;
    return n;
  }
  function normalizarLoja(s) {
    var nome = s.business_name || s.name || s.reference || 'Loja da cidade';
    var slug = s.slug || s.reference || '';
    var url = s.href || (slug ? '/loja/' + slug : '/loja');
    var img = s.facade_url || s.logo_url || '';
    if (/agrotecnica/i.test(nome + slug)) { img = img || '/assets/fachada-agrotecnica.webp'; url = '/loja-agrotecnica.html'; }
    return { nome: nome, desc: s.business_type || 'Loja da cidade', img: img, url: url, oferta: /agrotecnica/i.test(nome + slug) };
  }
  function renderizarLojas(lojas) {
    var trilho = document.getElementById('painel-carrossel');
    if (!trilho) return;
    trilho.innerHTML = '';
    lojas.forEach(function (l) {
      var a = el('a', 'painel-loja' + (l.oferta ? ' painel-loja--oferta' : ''));
      a.href = l.url;
      if (l.img) {
        var img = el('img'); img.src = l.img; img.alt = 'Fachada da loja ' + l.nome; img.loading = 'lazy'; img.decoding = 'async';
        img.onerror = function () { img.style.display = 'none'; };
        a.appendChild(img);
      }
      var nome = el('div', 'painel-loja-nome', l.nome);
      nome.appendChild(el('small', null, l.desc));
      a.appendChild(nome);
      a.appendChild(el('span', 'painel-loja-entrar', 'Entrar na loja'));
      trilho.appendChild(a);
    });
  }
  function renderizarOfertas() {
    var lista = document.getElementById('painel-ofertas');
    if (!lista) return;
    lista.innerHTML = '';
    OFERTAS.forEach(function (o) {
      var card = el('div', 'painel-oferta');
      card.appendChild(el('h3', null, o.nome));
      var p = el('p', null, 'Na loja Agrotecnica — ');
      p.appendChild(el('span', 'painel-preco', o.preco));
      card.appendChild(p);
      var a = el('a', null, 'Ver na loja'); a.href = o.url;
      card.appendChild(a); lista.appendChild(card);
    });
  }
  function buscarLojas(url) {
    return fetch(url, { headers: { Accept: 'application/json' } }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (d) {
      var arr = Array.isArray(d) ? d : (d.stores || d.data || []);
      if (!arr.length) throw new Error('sem lojas');
      return arr.map(normalizarLoja);
    });
  }
  function carregarLojas() {
    buscarLojas('/api/marketplace/stores')
      .catch(function () { return buscarLojas('/api/maps/stores'); })
      .then(renderizarLojas)
      .catch(function () { renderizarLojas(LOJAS_FALLBACK); });
  }
  function iniciarCarrossel() {
    var trilho = document.getElementById('painel-carrossel');
    var btn = document.getElementById('painel-pausa');
    if (!trilho) return;
    function parar() { pausado = true; if (btn) btn.textContent = '▶ Retomar rotação'; }
    function retomar() { pausado = false; if (btn) btn.textContent = '⏸ Pausar rotação'; }
    if (btn) btn.addEventListener('click', function () { if (pausado) retomar(); else parar(); });
    trilho.addEventListener('pointerdown', parar, { passive: true });
    trilho.addEventListener('touchstart', parar, { passive: true });
    setInterval(function () {
      if (pausado || document.hidden) return;
      var max = trilho.scrollWidth - trilho.clientWidth;
      if (max <= 0) return;
      var proximo = trilho.scrollLeft + trilho.clientWidth * 0.85;
      trilho.scrollTo({ left: proximo >= max ? 0 : proximo, behavior: 'smooth' });
    }, 4500);
    var anterior = document.getElementById('painel-anterior');
    var proximoBtn = document.getElementById('painel-proximo');
    if (anterior) anterior.addEventListener('click', function () { parar(); trilho.scrollBy({ left: -trilho.clientWidth * 0.85, behavior: 'smooth' }); });
    if (proximoBtn) proximoBtn.addEventListener('click', function () { parar(); trilho.scrollBy({ left: trilho.clientWidth * 0.85, behavior: 'smooth' }); });
  }
  /* PONTO DE ENVIO DO CADASTRO — POST /api/leads (JSON, como em loja-agrotecnica.html).
     Se o endpoint nao responder, salva em localStorage (vitrinecity-leads-pendentes). */
  function iniciarCadastro() {
    var form = document.getElementById('painel-cadastro');
    if (!form) return;
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var nome = document.getElementById('painel-nome');
      var zap = document.getElementById('painel-whatsapp');
      var msg = document.getElementById('painel-msg');
      var n = (nome.value || '').trim();
      var w = (zap.value || '').replace(/\D/g, '');
      if (n.length < 2) { msg.textContent = 'Por favor, escreva seu nome.'; nome.focus(); return; }
      if (w.length < 8) { msg.textContent = 'Por favor, escreva um WhatsApp válido (só números, com DDD).'; zap.focus(); return; }
      var lead = { name: n, whatsapp: zap.value.trim(), store: 'vitrine-city-painel', source: 'painel-catalogo', consent: true };
      msg.textContent = 'Enviando...';
      fetch('/api/leads', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(lead) })
        .then(function (res) { if (!res.ok) throw new Error('HTTP ' + res.status); return res.json().catch(function () { return {}; }); })
        .then(function () { msg.textContent = 'Obrigado, ' + n + '! Você vai receber as novidades e ofertas da cidade.'; nome.value = ''; zap.value = ''; })
        .catch(function () {
          try {
            var lista = JSON.parse(localStorage.getItem('vitrinecity-leads-pendentes') || '[]');
            lista.push(Object.assign({ criadoEm: new Date().toISOString() }, lead));
            localStorage.setItem('vitrinecity-leads-pendentes', JSON.stringify(lista));
          } catch (e) {}
          msg.textContent = 'Obrigado, ' + n + '! Seu cadastro foi salvo e será enviado à cidade.';
          nome.value = ''; zap.value = '';
        });
    });
  }
  function iniciar() {
    renderizarLojas(LOJAS_FALLBACK);
    renderizarOfertas();
    carregarLojas();
    iniciarCarrossel();
    iniciarCadastro();
    var fixo = document.getElementById('entrada-premium-fixo');
    if (fixo) fixo.style.display = 'none';
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
