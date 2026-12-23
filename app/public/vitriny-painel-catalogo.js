/* Painel-Catalogo — Vitrine City — REESTRUTURADO PARA ESCALA
   Modelo: { nome, imagem, categoria, cidade, link, oferta }
   Fonte: GET https://vitrinecity.onrender.com/api/marketplace/stores (business_name/name, facade_url/logo_url/image, category/category_name/ramo/business_type, city/cidade, href/url/slug, has_offer/oferta/on_offer). Categoria vazia -> 'Outros'; cidade vazia -> 'Todas'.
   AGROTECNICA: abre a LOJA PROPRIA externa (nunca /loja-agrotecnica.html). Ofertas com ancora #produto-<slug> quando o slug existe.
   Fallback: 5 lojas com fachada em /assets/. Vitrine: grade ate 12 por bloco, rotacao 8 s, todas as lojas antes de repetir; ofertas no 1o bloco. Setores/cidades so com loja. Busca pelo nome. Ofertas reais Agrotecnica. Cadastro POST https://vitrinecity.onrender.com/api/leads. */
(function () {
  'use strict';
  var LOJA_AGROTECNICA = 'https://muse.ai/s/loja-agrotecnica-cf6zvxnxalxr8e/KsiJ7UaM52UwRbenfrZ68kkih-k8Aw0NBhXsJ9jybks';
  var CATEGORIAS_ORDEM = ['Plantas e Jardim', 'Moda', 'Celulares', 'Comida e Bebida', 'Cursos e Digital', 'Serviços', 'Variedades', 'Outros'];
  var LOJAS_FALLBACK = [
    { nome: 'Agrotécnica', categoria: 'Plantas e Jardim', cidade: 'Silvânia/GO', img: '/assets/fachada-agrotecnica.webp', url: LOJA_AGROTECNICA, oferta: true },
    { nome: 'Café Aroma', categoria: 'Comida e Bebida', cidade: '', img: '/assets/fachada-cafe-aroma.webp', url: '/loja/cafe-aroma', oferta: false },
    { nome: 'TikTok Shop', categoria: 'Variedades', cidade: '', img: '/assets/fachada-tiktok-shop.webp', url: '/loja/tiktok-shop', oferta: true },
    { nome: 'Kiwify', categoria: 'Cursos e Digital', cidade: '', img: '/assets/fachada-kiwify.webp', url: '/loja/kiwify', oferta: false },
    { nome: 'Clicolo', categoria: 'Variedades', cidade: '', img: '/assets/fachada-clicolo.webp', url: '/loja/clicolo', oferta: false }
  ];
  var OFERTAS = [
    { nome: 'Terra vegetal adubada — 12 kg', preco: 'R$ 27,00', url: LOJA_AGROTECNICA + '#produto-terra-vegetal-adubada' },
    { nome: 'Terra vegetal adubada — 6 kg', preco: 'R$ 17,00', url: LOJA_AGROTECNICA + '#produto-terra-vegetal-adubada' },
    { nome: 'NPK 10-10-10 — 3 kg', preco: 'R$ 13,90', url: LOJA_AGROTECNICA + '#produto-npk-101010-premium' },
    { nome: 'Bicarbonato de sódio — 1 kg', preco: 'R$ 15,55', url: LOJA_AGROTECNICA }
  ];
  var POR_BLOCO = 12, INTERVALO_MS = 8000;
  var todasLojas = LOJAS_FALLBACK.slice(), categoriaAtiva = 'Todas', cidadeAtiva = 'Todas', busca = '', blocoAtual = 0, pausado = false, timer = null;
  function el(tag, cls, texto) { var n = document.createElement(tag); if (cls) n.className = cls; if (texto != null) n.textContent = texto; return n; }
  function txt(v) { return (v == null ? '' : String(v)).trim(); }
  function ehExterno(u) { return /^https?:\/\//.test(u || ''); }
  function normalizarCategoria(raw) {
    var c = txt(raw); if (!c) return 'Outros'; var b = c.toLowerCase();
    if (/planta|jardim|agro|horta|flor/.test(b)) return 'Plantas e Jardim';
    if (/moda|roupa|vestu|calçado|calcado/.test(b)) return 'Moda';
    if (/celular|smartphone|telefone|eletr/.test(b)) return 'Celulares';
    if (/comida|bebida|caf[eé]|restaurante|lanche|padaria|aliment/.test(b)) return 'Comida e Bebida';
    if (/curso|digital|kiwify|ebook|infoproduto/.test(b)) return 'Cursos e Digital';
    if (/servi[çc]o/.test(b)) return 'Serviços';
    if (/variedade|oferta|achadinho|geral|loja/.test(b)) return 'Variedades';
    return CATEGORIAS_ORDEM.indexOf(c) >= 0 ? c : 'Outros';
  }
  function normalizarLoja(s) {
    s = s || {};
    var nome = txt(s.business_name || s.name || s.reference || s.titulo) || 'Loja da cidade';
    var slug = txt(s.slug || s.reference || '');
    var url = txt(s.href || s.url || s.link) || (slug ? '/loja/' + slug : '/loja');
    var img = txt(s.facade_url || s.logo_url || s.image || s.img || s.fachada || '');
    var categoria = normalizarCategoria(s.category || s.category_name || s.categoria || s.ramo || s.business_type);
    var cidade = txt(s.city || s.cidade || s.municipio || '');
    var oferta = s.has_offer === true || s.oferta === true || s.on_offer === true || s.em_oferta === true || /agrotecnica/i.test(nome + slug);
    if (/agrotecnica/i.test(nome + slug)) { img = img || '/assets/fachada-agrotecnica.webp'; url = LOJA_AGROTECNICA; categoria = 'Plantas e Jardim'; cidade = cidade || 'Silvânia/GO'; }
    return { nome: nome, categoria: categoria, cidade: cidade, img: img, url: url, oferta: oferta };
  }
  function ordenarVitrine(lojas) { return lojas.slice().sort(function (a, b) { return (b.oferta - a.oferta) || a.nome.localeCompare(b.nome, 'pt-BR'); }); }
  function blocosDe(lojas) { var out = []; for (var i = 0; i < lojas.length; i += POR_BLOCO) out.push(lojas.slice(i, i + POR_BLOCO)); return out.length ? out : [[]]; }
  function lojasFiltradas() { var q = busca.toLowerCase(); return todasLojas.filter(function (l) { if (categoriaAtiva !== 'Todas' && l.categoria !== categoriaAtiva) return false; if (cidadeAtiva !== 'Todas' && l.cidade !== cidadeAtiva) return false; if (q && l.nome.toLowerCase().indexOf(q) < 0) return false; return true; }); }
  function modoFiltroAtivo() { return categoriaAtiva !== 'Todas' || cidadeAtiva !== 'Todas' || busca !== ''; }
  function criarControles() {
    var secao = document.querySelector('.painel-lojas') || document.getElementById('painel-carrossel');
    if (!secao || document.getElementById('painel-busca')) return;
    var buscaEl = el('input', 'painel-busca'); buscaEl.id = 'painel-busca'; buscaEl.type = 'search'; buscaEl.placeholder = 'Buscar loja ou produto'; buscaEl.setAttribute('aria-label', 'Buscar loja ou produto'); buscaEl.autocomplete = 'off';
    var setores = el('div', 'painel-setores'); setores.id = 'painel-setores'; setores.setAttribute('role', 'group'); setores.setAttribute('aria-label', 'Setores');
    var cidades = el('div', 'painel-cidades'); cidades.id = 'painel-cidades'; cidades.setAttribute('role', 'group'); cidades.setAttribute('aria-label', 'Cidades');
    var voltar = el('button', 'painel-voltar'); voltar.id = 'painel-voltar'; voltar.type = 'button'; voltar.textContent = 'Voltar à vitrine'; voltar.hidden = true;
    voltar.addEventListener('click', function () { categoriaAtiva = 'Todas'; cidadeAtiva = 'Todas'; busca = ''; var b = document.getElementById('painel-busca'); if (b) b.value = ''; blocoAtual = 0; renderizarTudo(); });
    buscaEl.addEventListener('input', function () { busca = buscaEl.value.trim(); blocoAtual = 0; renderizarTudo(); });
    var pai = secao.parentNode; if (pai) { pai.insertBefore(buscaEl, secao); pai.insertBefore(setores, secao); pai.insertBefore(cidades, secao); pai.insertBefore(voltar, secao); }
    var contador = el('p', 'painel-contador'); contador.id = 'painel-contador'; contador.setAttribute('aria-live', 'polite');
    var carrossel = document.getElementById('painel-carrossel'); if (carrossel && carrossel.parentNode) carrossel.parentNode.insertBefore(contador, carrossel.nextSibling);
  }
  function renderizarSetores() {
    var box = document.getElementById('painel-setores'); if (!box) return; box.innerHTML = '';
    var presentes = []; CATEGORIAS_ORDEM.forEach(function (c) { if (todasLojas.some(function (l) { return l.categoria === c; })) presentes.push(c); });
    ['Todas'].concat(presentes).forEach(function (c) { var b = el('button', 'painel-setor' + (categoriaAtiva === c ? ' painel-setor--ativo' : '')); b.type = 'button'; b.textContent = c; b.setAttribute('aria-pressed', categoriaAtiva === c ? 'true' : 'false'); b.addEventListener('click', function () { categoriaAtiva = c; blocoAtual = 0; renderizarTudo(); }); box.appendChild(b); });
    var cidadesBox = document.getElementById('painel-cidades'); if (!cidadesBox) return; cidadesBox.innerHTML = '';
    var cidades = []; todasLojas.forEach(function (l) { if (l.cidade && cidades.indexOf(l.cidade) < 0) cidades.push(l.cidade); });
    cidadesBox.style.display = cidades.length ? '' : 'none'; if (!cidades.length) return;
    ['Todas'].concat(cidades.sort(function (a, b) { return a.localeCompare(b, 'pt-BR'); })).forEach(function (c) { var b = el('button', 'painel-cidade' + (cidadeAtiva === c ? ' painel-cidade--ativo' : '')); b.type = 'button'; b.textContent = c; b.setAttribute('aria-pressed', cidadeAtiva === c ? 'true' : 'false'); b.addEventListener('click', function () { cidadeAtiva = c; blocoAtual = 0; renderizarTudo(); }); cidadesBox.appendChild(b); });
  }
  function cartaoLoja(l) {
    var a = el('a', 'painel-loja' + (l.oferta ? ' painel-loja--oferta' : '')); a.href = l.url;
    if (ehExterno(l.url)) { a.target = '_blank'; a.rel = 'noopener'; }
    if (l.img) { var img = el('img'); img.src = l.img; img.alt = 'Fachada da loja ' + l.nome; img.loading = 'lazy'; img.decoding = 'async'; img.onerror = function () { img.style.display = 'none'; }; a.appendChild(img); }
    var nome = el('div', 'painel-loja-nome', l.nome); nome.appendChild(el('small', null, l.categoria + (l.cidade ? ' · ' + l.cidade : ''))); a.appendChild(nome);
    if (l.oferta) a.appendChild(el('span', 'painel-loja-oferta', 'Oferta'));
    a.appendChild(el('span', 'painel-loja-entrar', 'Entrar na loja')); return a;
  }
  function renderizarGrade() {
    var trilho = document.getElementById('painel-carrossel'); if (!trilho) return;
    trilho.innerHTML = ''; trilho.classList.add('painel-grade');
    var filtro = modoFiltroAtivo();
    var voltar = document.getElementById('painel-voltar'); if (voltar) voltar.hidden = !filtro;
    var contador = document.getElementById('painel-contador');
    if (filtro) {
      var lista = ordenarVitrine(lojasFiltradas()); trilho.classList.add('painel-grade--rolavel');
      if (!lista.length) trilho.appendChild(el('p', 'painel-vazio', 'Nenhuma loja encontrada. Toque em Voltar à vitrine.'));
      lista.forEach(function (l) { trilho.appendChild(cartaoLoja(l)); });
      if (contador) contador.textContent = lista.length + (lista.length === 1 ? ' loja encontrada' : ' lojas encontradas');
    } else {
      trilho.classList.remove('painel-grade--rolavel');
      var blocos = blocosDe(ordenarVitrine(todasLojas)); if (blocoAtual >= blocos.length) blocoAtual = 0;
      blocos[blocoAtual].forEach(function (l) { trilho.appendChild(cartaoLoja(l)); });
      if (contador) contador.textContent = 'Vitrine ' + (blocoAtual + 1) + ' de ' + blocos.length + ' · ' + todasLojas.length + ' lojas';
    }
  }
  function renderizarTudo() { renderizarSetores(); renderizarGrade(); }
  function renderizarOfertas() {
    var lista = document.getElementById('painel-ofertas'); if (!lista) return; lista.innerHTML = '';
    OFERTAS.forEach(function (o) { var card = el('div', 'painel-oferta'); card.appendChild(el('h3', null, o.nome)); var p = el('p', null, 'Na loja Agrotécnica — '); p.appendChild(el('span', 'painel-preco', o.preco)); card.appendChild(p); var a = el('a', null, 'Ver na loja'); a.href = o.url; if (ehExterno(o.url)) { a.target = '_blank'; a.rel = 'noopener'; } card.appendChild(a); lista.appendChild(card); });
  }
  function buscarLojas(url) { return fetch(url, { headers: { Accept: 'application/json' } }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }).then(function (d) { var arr = Array.isArray(d) ? d : (d.stores || d.data || []); if (!arr.length) throw new Error('sem lojas'); return arr.map(normalizarLoja); }); }
  function carregarLojas() { buscarLojas('https://vitrinecity.onrender.com/api/marketplace/stores').catch(function () { return buscarLojas('https://vitrinecity.onrender.com/api/maps/stores'); }).then(function (lojas) { todasLojas = lojas; blocoAtual = 0; renderizarTudo(); }).catch(function () { todasLojas = LOJAS_FALLBACK.slice(); renderizarTudo(); }); }
  function avancarBloco(dir) { var total = blocosDe(ordenarVitrine(todasLojas)).length; blocoAtual = (blocoAtual + dir + total) % total; renderizarGrade(); }
  function iniciarCarrossel() {
    var trilho = document.getElementById('painel-carrossel'); var btn = document.getElementById('painel-pausa'); if (!trilho) return;
    function parar() { pausado = true; if (btn) btn.textContent = 'Retomar rotação'; }
    function retomar() { pausado = false; if (btn) btn.textContent = 'Pausar rotação'; }
    if (btn) btn.addEventListener('click', function () { if (pausado) retomar(); else parar(); });
    trilho.addEventListener('pointerdown', parar, { passive: true }); trilho.addEventListener('touchstart', parar, { passive: true });
    if (timer) clearInterval(timer);
    timer = setInterval(function () { if (pausado || document.hidden || modoFiltroAtivo()) return; avancarBloco(1); }, INTERVALO_MS);
    var anterior = document.getElementById('painel-anterior'); var proximoBtn = document.getElementById('painel-proximo');
    if (anterior) anterior.addEventListener('click', function () { parar(); avancarBloco(-1); });
    if (proximoBtn) proximoBtn.addEventListener('click', function () { parar(); avancarBloco(1); });
  }
  function iniciarCadastro() {
    var form = document.getElementById('painel-cadastro'); if (!form) return;
    form.addEventListener('submit', function (ev) {
      ev.preventDefault(); var nome = document.getElementById('painel-nome'); var email = document.getElementById('painel-email'); var loja = document.getElementById('painel-loja'); var consent = document.getElementById('painel-consent'); var zap = document.getElementById('painel-whatsapp'); var msg = document.getElementById('painel-msg');
      var n = (nome.value || '').trim(); var w = (zap.value || '').replace(/\D/g, '');
      if (n.length < 2) { msg.textContent = 'Por favor, escreva seu nome.'; nome.focus(); return; }
      if (!email || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) { msg.textContent = 'Por favor, escreva um e-mail válido.'; if (email) email.focus(); return; } if (consent && !consent.checked) { msg.textContent = 'Por favor, confirme o consentimento para contato.'; consent.focus(); return; } if (w.length < 8) { msg.textContent = 'Por favor, escreva um WhatsApp válido (só números, com DDD).'; zap.focus(); return; }
      var lead = { name: n, email: email.value.trim(), whatsapp: zap.value.trim(), store: (loja && loja.value.trim()) || 'vitrine-city-painel', source: 'painel-catalogo', consent: consent ? consent.checked : true };
      msg.textContent = 'Enviando...';
      fetch('https://vitrinecity.onrender.com/api/leads', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(lead) }).then(function (res) { if (!res.ok) throw new Error('HTTP ' + res.status); return res.json().catch(function () { return {}; }); }).then(function () { msg.textContent = 'Obrigado, ' + n + '! Você vai receber as novidades e ofertas da cidade.'; nome.value = ''; zap.value = ''; }).catch(function () { try { var lista = JSON.parse(localStorage.getItem('vitrinecity-leads-pendentes') || '[]'); lista.push(Object.assign({ criadoEm: new Date().toISOString() }, lead)); localStorage.setItem('vitrinecity-leads-pendentes', JSON.stringify(lista)); } catch (e) {} msg.textContent = 'Obrigado, ' + n + '! Seu cadastro foi salvo e será enviado à cidade.'; nome.value = ''; zap.value = ''; });
    });
  }
  function iniciar() { criarControles(); renderizarTudo(); renderizarOfertas(); carregarLojas(); iniciarCarrossel(); iniciarCadastro(); var fixo = document.getElementById('entrada-premium-fixo'); if (fixo) fixo.style.display = 'none'; }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar); else iniciar();
})();
