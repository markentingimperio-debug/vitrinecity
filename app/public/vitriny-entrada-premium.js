/* Entrada Premium — Vitrine City
   MODO SIMPLES GUIADO (publico 45+): tudo por clique/toque em botoes grandes.
   Nada aqui depende de WASD, setas ou teclado para navegar.
   1) Recepcao: boas-vindas UMA vez por visita (sessionStorage).
   2) Lista de lugares: cada lugar tem botao grande Entrar que leva DIRETO
      a pagina daquele lugar, sem andar pela cidade 3D.
   3) Ofertas do dia: 4 ofertas REAIS do seed da Agrotecnica
      (app/scripts/seed-store-products.mjs) — nenhum produto/preco inventado.
   4) Cadastro leve: nome + WhatsApp, opcional, nao trava a entrada. */
(function () {
  'use strict';
  var VISTA_KEY = 'vitrinecity-entrada-premium-vista';
  var PENDENTES_KEY = 'vitrinecity-leads-pendentes';
  /* Lugares reais da cidade (rotas ja expostas pela plataforma). */
  var LOJA_AGROTECNICA = 'https://muse.ai/s/loja-agrotecnica-cf6zvxnxalxr8e/KsiJ7UaM52UwRbenfrZ68kkih-k8Aw0NBhXsJ9jybks';var LUGARES = [
    { nome: 'Agrotecnica', desc: 'Plantas e jardim', url: LOJA_AGROTECNICA },
    { nome: 'Sertaneja Moda Country', desc: 'Roupas e moda', url: '/loja/' },
    { nome: 'Centro Educacional VitrineCity', desc: 'Cursos e produtos digitais', url: '/centro-educacional.html' },
    { nome: 'Avenida Premium', desc: 'Passear pela avenida da cidade', url: '/cidade' },
    { nome: 'Todas as lojas da cidade', desc: 'Ver a lista completa de lojas', url: '/loja' }
  ];
  var INTENCOES = [
    { id: 'plantas', rotulo: 'Plantas e jardim', lugar: LUGARES[0] },
    { id: 'moda', rotulo: 'Roupas e moda', lugar: LUGARES[1] },
    { id: 'celulares', rotulo: 'Celulares e eletronicos', lugar: null },
    { id: 'cursos', rotulo: 'Cursos e produtos digitais', lugar: LUGARES[2] },
    { id: 'passear', rotulo: 'So passear', lugar: LUGARES[4] }
  ];
  /* Ofertas do dia — Agrotecnica, conforme o seed (precos em centavos). */
  var OFERTAS = [
    { nome: 'Terra vegetal adubada — 12 kg', preco: 'R$ 27,00', url: LOJA_AGROTECNICA + '#produto-terra-vegetal-adubada' },
    { nome: 'Terra vegetal adubada — 6 kg', preco: 'R$ 17,00', url: LOJA_AGROTECNICA + '#produto-terra-vegetal-adubada' },
    { nome: 'NPK 10-10-10 — 3 kg', preco: 'R$ 13,90', url: LOJA_AGROTECNICA + '#produto-npk-101010-premium' },
    { nome: 'Bicarbonato de sodio — 1 kg', preco: 'R$ 15,55', url: LOJA_AGROTECNICA }
  ];
  function el(tag, cls, texto) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (texto != null) n.textContent = texto;
    return n;
  }
  function botaoLugar(lugar) {
    var b = el('a', 'entrada-premium-botao');
    b.href = lugar.url;
    b.innerHTML = '';
    var t = el('span', null, lugar.nome + ' — Entrar');
    var s = el('small', null, lugar.desc);
    b.appendChild(t); b.appendChild(s);
    return b;
  }
  function mostrarResultado(lugar, rotuloBotao) {
    var r = document.getElementById('entrada-premium-resultado');
    var nome = document.getElementById('entrada-premium-lugar-nome');
    var ir = document.getElementById('entrada-premium-ir');
    nome.textContent = lugar.nome;
    ir.href = lugar.url;
    ir.textContent = rotuloBotao || 'Entrar na loja';
    r.hidden = false;
    r.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  function montarPainel() {
    if (document.getElementById('entrada-premium-overlay')) return;
    var overlay = el('div', 'entrada-premium-overlay');
    overlay.id = 'entrada-premium-overlay';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-label', 'Bem-vindo a Vitrine City');
    overlay.hidden = true;
    var painel = el('div', 'entrada-premium-painel');
    var fechar = el('button', 'entrada-premium-fechar', 'Fechar X');
    fechar.type = 'button';
    fechar.setAttribute('aria-label', 'Fechar recepcao');
    fechar.addEventListener('click', fecharPainel);
    painel.appendChild(fechar);
    var agente = el('div', 'entrada-premium-agente');
    agente.appendChild(el('span', 'entrada-premium-avatar', '👋'));
    agente.appendChild(el('h2', null, 'Bem-vindo à Vitrine City!'));
    painel.appendChild(agente);
    painel.appendChild(el('p', 'entrada-premium-sub', 'O que você procura hoje? Escolha abaixo — é só tocar no botão. Não precisa andar pela cidade.'));
    painel.appendChild(el('p', 'entrada-premium-secao', 'O que você procura hoje?'));
    var intencoes = el('div', 'entrada-premium-intencoes');
    INTENCOES.forEach(function (it) {
      var b = el('button', 'entrada-premium-botao', it.rotulo);
      b.type = 'button';
      b.addEventListener('click', function () {
        var lugar = it.lugar;
        if (lugar) mostrarResultado(lugar, it.id === 'passear' ? 'Ver as lojas da cidade' : 'Entrar na loja');
        else mostrarResultado({ nome: 'Todas as lojas da cidade', url: '/loja' }, 'Ver as lojas da cidade');
      });
      intencoes.appendChild(b);
    });
    painel.appendChild(intencoes);
    var resultado = el('div', 'entrada-premium-resultado');
    resultado.id = 'entrada-premium-resultado';
    resultado.hidden = true;
    resultado.appendChild(el('div', null, 'Encontramos para você:'));
    resultado.appendChild(el('strong', null, ''));
    resultado.lastChild.id = 'entrada-premium-lugar-nome';
    var ir = el('a', 'entrada-premium-entrar', 'Entrar na loja');
    ir.id = 'entrada-premium-ir'; ir.href = '/loja';
    resultado.appendChild(ir);
    painel.appendChild(resultado);
    painel.appendChild(el('p', 'entrada-premium-secao', 'Lugares da cidade — toque em Entrar para ir direto'));
    var lugares = el('div', 'entrada-premium-lugares');
    LUGARES.forEach(function (l) { lugares.appendChild(botaoLugar(l)); });
    painel.appendChild(lugares);
    painel.appendChild(el('p', 'entrada-premium-secao', 'Ofertas do dia — Agrotecnica'));
    var ofertas = el('div', 'entrada-premium-ofertas');
    OFERTAS.forEach(function (o) {
      var card = el('div', 'entrada-premium-oferta');
      card.appendChild(el('h3', null, o.nome));
      var p = el('p', null, 'Na loja Agrotecnica — ');
      p.appendChild(el('span', 'entrada-premium-preco', o.preco));
      card.appendChild(p);
      var a = el('a', null, 'Ver na loja'); a.href = o.url;
      card.appendChild(a);
      ofertas.appendChild(card);
    });
    painel.appendChild(ofertas);
    var cadastro = el('form', 'entrada-premium-cadastro');
    cadastro.id = 'entrada-premium-cadastro';
    cadastro.appendChild(el('p', 'entrada-premium-secao', 'Quer receber as novidades e ofertas da cidade?'));
    var ln = el('label', null, 'Seu nome'); ln.setAttribute('for', 'entrada-premium-nome');
    var nome = el('input', null, null); nome.id = 'entrada-premium-nome'; nome.name = 'name'; nome.type = 'text'; nome.autocomplete = 'name'; nome.placeholder = 'Seu nome';
    var le = el('label', null, 'Seu e-mail'); le.setAttribute('for', 'entrada-premium-email'); var email = el('input', null, null); email.id = 'entrada-premium-email'; email.name = 'email'; email.type = 'email'; email.autocomplete = 'email'; email.required = true; var ll = el('label', null, 'Nome da sua loja'); ll.setAttribute('for', 'entrada-premium-loja'); var loja = el('input', null, null); loja.id = 'entrada-premium-loja'; loja.name = 'store'; loja.type = 'text'; var lc = el('label', null, 'Aceito receber contato da Vitrine City'); lc.setAttribute('for', 'entrada-premium-consent'); var consent = el('input', null, null); consent.id = 'entrada-premium-consent'; consent.name = 'consent'; consent.type = 'checkbox'; consent.required = true; var lw = el('label', null, 'Seu WhatsApp'); lw.setAttribute('for', 'entrada-premium-whatsapp');
    var zap = el('input', null, null); zap.id = 'entrada-premium-whatsapp'; zap.name = 'whatsapp'; zap.type = 'tel'; zap.autocomplete = 'tel'; zap.placeholder = '(11) 99999-9999';
    var enviar = el('button', 'entrada-premium-enviar', 'Quero receber'); enviar.type = 'submit';
    var msg = el('p', 'entrada-premium-msg', 'Opcional — você pode fechar este painel e entrar na cidade sem se cadastrar.');
    msg.id = 'entrada-premium-msg'; msg.setAttribute('role', 'status');
    cadastro.appendChild(ln); cadastro.appendChild(nome); cadastro.appendChild(le); cadastro.appendChild(email); cadastro.appendChild(ll); cadastro.appendChild(loja);
    cadastro.appendChild(lw); cadastro.appendChild(zap); cadastro.appendChild(lc); cadastro.appendChild(consent);
    cadastro.appendChild(enviar); cadastro.appendChild(msg);
    cadastro.addEventListener('submit', enviarCadastro);
    painel.appendChild(cadastro);
    overlay.appendChild(painel);
    document.body.appendChild(overlay);
    var fixo = el('button', 'entrada-premium-fixo', '📍 Lugares da cidade');
    fixo.type = 'button'; fixo.id = 'entrada-premium-fixo';
    fixo.setAttribute('aria-label', 'Abrir lugares da cidade');
    fixo.addEventListener('click', abrirPainel);
    document.body.appendChild(fixo);
  }
  function abrirPainel() {
    var o = document.getElementById('entrada-premium-overlay');
    if (o) { o.hidden = false; o.scrollTop = 0; }
  }
  function fecharPainel() {
    var o = document.getElementById('entrada-premium-overlay');
    if (o) o.hidden = true;
    try { sessionStorage.setItem(VISTA_KEY, '1'); } catch (e) {}
  }
  /* PONTO DE ENVIO DO CADASTRO — endpoint de leads ja usado pela plataforma
     (mesmo padrao JSON de POST https://vitrinecity.onrender.com/api/leads usado em loja-agrotecnica.html).
     Se o endpoint nao responder, o cadastro e salvo em localStorage
     (chave vitrinecity-leads-pendentes) para envio posterior. */
  function enviarCadastro(ev) {
    ev.preventDefault();
    var nome = document.getElementById('entrada-premium-nome');
    var zap = document.getElementById('entrada-premium-whatsapp');
    var msg = document.getElementById('entrada-premium-msg'); var email = document.getElementById('entrada-premium-email'); var loja = document.getElementById('entrada-premium-loja'); var consent = document.getElementById('entrada-premium-consent');
    var n = (nome.value || '').trim();
    var w = (zap.value || '').replace(/\D/g, '');
    if (n.length < 2) { msg.textContent = 'Por favor, escreva seu nome.'; nome.focus(); return; }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) { msg.textContent = 'Por favor, escreva um e-mail válido.'; email.focus(); return; } if (!consent.checked) { msg.textContent = 'Por favor, confirme o consentimento para contato.'; consent.focus(); return; } if (w.length < 8) { msg.textContent = 'Por favor, escreva um WhatsApp válido (só números, com DDD).'; zap.focus(); return; }
    var lead = { name: n, email: email.value.trim(), whatsapp: zap.value.trim(), store: (loja && loja.value.trim()) || 'vitrine-city-entrada', source: 'entrada-premium', consent: consent.checked };
    msg.textContent = 'Enviando...';
    fetch('https://vitrinecity.onrender.com/api/leads', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(lead) })
      .then(function (res) { if (!res.ok) throw new Error('HTTP ' + res.status); return res.json().catch(function () { return {}; }); })
      .then(function () { msg.textContent = 'Obrigado, ' + n + '! Você vai receber as novidades e ofertas da cidade.'; nome.value = ''; zap.value = ''; })
      .catch(function () {
        try {
          var lista = JSON.parse(localStorage.getItem(PENDENTES_KEY) || '[]');
          lista.push(Object.assign({ criadoEm: new Date().toISOString() }, lead));
          localStorage.setItem(PENDENTES_KEY, JSON.stringify(lista));
        } catch (e) {}
        msg.textContent = 'Obrigado, ' + n + '! Seu cadastro foi salvo e será enviado à cidade.';
        nome.value = ''; zap.value = '';
      });
  }
  function iniciar() {
    montarPainel();
    var jaViu = false;
    try { jaViu = sessionStorage.getItem(VISTA_KEY) === '1'; } catch (e) {}
    if (!jaViu) {
      setTimeout(function () {
        abrirPainel();
        try { sessionStorage.setItem(VISTA_KEY, '1'); } catch (e) {}
      }, 600);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
