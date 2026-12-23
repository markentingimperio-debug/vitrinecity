import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const app = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const site = 'https://vitrinecity.com';
const base = '/diretorio/silvania-go';
const data = JSON.parse(fs.readFileSync(path.join(app,'f4-l001-public.json'),'utf8'));
const l002 = JSON.parse(fs.readFileSync(path.join(app,'f4-l002-public.json'),'utf8'));
const expansion = JSON.parse(fs.readFileSync(path.join(app,'f4-grupo-a-expansao.json'),'utf8')).grupo_a;
const shops = [...data.lojas,...l002.lojas];
const terms = data.grupo_a.termos;
if (data.lojas.length!==50 || l002.lojas.length!==9 || terms.length!==13 || new Set(shops.map(s=>s.slug)).size!==59) throw new Error('F4: contagens inesperadas');
if (expansion.length!==2 || expansion.map(c=>c.cidade).join('|')!=='Anápolis|Goiânia' || expansion.some(c=>c.uf!=='GO'||c.loja_referencia_id!==data.grupo_a.loja_referencia_id||c.paginas.length!==13||c.paginas.some((p,i)=>p.termo!==terms[i]||p.texto_publicacao.split('\n').length!==4))) throw new Error('Grupo A: expansão inválida');
const esc = s => String(s ?? '').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
const slug = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const shopPath = s=>`${base}/lojas/${s.slug}.html`;
const kwPath = (t,c='Silvânia')=>`/diretorio/${slug(c)}-go/comprar/${slug(t)}-em-${slug(c)}-go.html`;
const canonical = p=>site+p;
const agro = shops.find(s=>s.id_loja===data.grupo_a.loja_referencia_id);
if (!agro || !agro.loja_digital || agro.categoria!=='plantas e jardim') throw new Error('Referência A não corresponde a L001');
const keywordTitle = (t,c='Silvânia')=>`comprar ${t} em ${c} GO`;
const newKeywords=expansion.flatMap(c=>c.paginas.map(p=>({cidade:c.cidade,...p})));
const basePaths = [...data.lojas.map(shopPath),...terms.map(t=>kwPath(t)),...newKeywords.map(p=>kwPath(p.termo,p.cidade)),...l002.lojas.map(shopPath)];
const extras = JSON.parse(fs.readFileSync(path.join(app,'f4-extra-paths.json'),'utf8'));
const editorial = JSON.parse(fs.readFileSync(path.join(app,'f4-content-pages.json'),'utf8'));
const allPaths = [...basePaths,...extras];
if (basePaths.length!==98||extras.length!==334||allPaths.length!==432||new Set(allPaths).size!==432) throw new Error('Caminhos duplicados ou ausentes');
if(extras.some(p=>!fs.existsSync(path.join(app,'public',p.replace(/^\//,'')+(p.endsWith('/')?'index.html':''))))) throw new Error('Páginas F4 adicionais ausentes; execute generate-f4-content.py antes.');
const css = `*{box-sizing:border-box}body{margin:0;background:#f4f8fb;color:#122743;font:16px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:#0755a0;text-underline-offset:3px}a:focus-visible{outline:3px solid #b87919;outline-offset:4px}header{background:white;border-bottom:1px solid #d7e1ea}header .inner{max-width:1050px;padding:16px 22px;margin:auto;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}.brand{color:#0b2854;text-decoration:none;font-size:1.3rem;font-weight:800}.nav{display:flex;gap:18px;flex-wrap:wrap}main{max-width:960px;margin:0 auto;padding:36px 20px 64px}h1{font-size:clamp(29px,5vw,46px);letter-spacing:-.035em;line-height:1.12;margin:9px 0 18px}h2{font-size:1.23rem;margin:0 0 12px;line-height:1.35}.muted{color:#4b6177}.hero{padding:26px 0 10px}.hero small{font-size:.98rem;color:#45617c}.intro{font-size:1.08rem;max-width:760px}.panel{background:white;border:1px solid #dbe4ed;border-radius:12px;padding:23px;margin:18px 0}.row{display:grid;grid-template-columns:140px 1fr;gap:8px 15px;padding:8px 0;border-bottom:1px solid #edf1f5}.row:last-child{border-bottom:0}.row dt{font-weight:600;color:#415975}.row dd{margin:0;overflow-wrap:anywhere}.list{padding-left:21px;margin:10px 0}.list li{padding:3px 0;overflow-wrap:anywhere}.related{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:9px;list-style:none;padding:0}.related a{display:block;padding:10px 12px;border:1px solid #dbe4ed;border-radius:8px;background:#fafcff;font-weight:600}.notice{background:#edf5ef;border-left:4px solid #2b7750;padding:14px 16px;margin-top:20px;color:#173f2c}.pager{display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}.cta{display:inline-block;background:#1768b8;color:white;text-decoration:none;padding:10px 16px;border-radius:8px;font-weight:700}.foot{padding:22px;text-align:center;color:#50657c;font-size:.9rem;border-top:1px solid #d7e1ea}@media(max-width:540px){main{padding-top:18px}.panel{padding:17px}.row{grid-template-columns:1fr;gap:1px}.nav{gap:12px}}`;
function writePublic(rel,content){const p=path.join(app,'public',rel.replace(/^\//,''));fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,content,'utf8');}
function bread(title,p){return {'@type':'BreadcrumbList',itemListElement:[{'@type':'ListItem',position:1,name:'Vitrine City',item:site+'/'},{'@type':'ListItem',position:2,name:title,item:canonical(p)}]}}
function shell(title,description,p,graph,body,city='Silvânia') {
  const schema=JSON.stringify({'@context':'https://schema.org','@graph':graph}).replace(/</g,'\\u003c');
  return `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(title)} | Vitrine City</title><meta name="description" content="${esc(description)}"><meta name="robots" content="index,follow">
<link rel="canonical" href="${esc(canonical(p))}"><meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="${esc(title)} | Vitrine City"><meta property="og:description" content="${esc(description)}"><meta property="og:url" content="${esc(canonical(p))}">
<script type="application/ld+json">${schema}</script><style>${css}</style></head>
<body><header><div class="inner"><a class="brand" href="/">Vitrine City</a><nav class="nav" aria-label="Navegação"><a href="/cidade">Cidade</a><a href="/descobrir">Descobrir</a></nav></div></header>
<main>${body}</main><footer class="foot"><a href="/">Vitrine City</a> · Diretório local de ${esc(city)} (GO)</footer></body></html>\n`;
}
const external = ch=>{
  if(ch.tipo==='maps'||!ch.valor) return null;
  if(ch.tipo==='instagram'&&/^@[a-zA-Z0-9._]+$/.test(ch.valor))return 'https://www.instagram.com/'+ch.valor.slice(1)+'/';
  if(ch.tipo==='email'&&/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(ch.valor))return 'mailto:'+ch.valor;
  if(ch.tipo==='telefone'&&/^\([0-9]{2}\)\s[0-9-]+$/.test(ch.valor))return 'tel:+55'+ch.valor.replace(/\D/g,'');
  if(['instagram','site','facebook','link_publico'].includes(ch.tipo)&&ch.url_fonte){
    try{const u=new URL(/^https?:\/\//i.test(ch.url_fonte)?ch.url_fonte:'https://'+ch.url_fonte);if(['https:','http:'].includes(u.protocol)&&!u.username&&!u.password)return u.href;}catch{}
  }
  return null;
};
function linkList(items,cls='related'){return `<ul class="${cls}">${items.map(x=>`<li><a href="${esc(x.path)}">${esc(x.title)}</a></li>`).join('')}</ul>`;}
function details(s){const rows=[['Categoria',s.categoria],['Cidade',s.cidade+' / '+s.uf]];
  if(s.bairro)rows.push(['Bairro',s.bairro]);if(s.endereco)rows.push(['Endereço',s.endereco]);if(s.referencia_geral)rows.push(['Referência geral',s.referencia_geral]);
  if(s.coordenadas)rows.push(['Coordenadas',s.coordenadas.texto_original]);
  return `<section class="panel" aria-labelledby="local"><h2 id="local">Referências da loja</h2><dl>${rows.map(([k,v])=>`<div class="row"><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl></section>`;
}
function entity(s,p){
  // Organizations without a physical point are not represented as a storefront with a street address.
  const obj={'@type':s.endereco||s.coordenadas?'LocalBusiness':'Organization','@id':canonical(p)+'#empresa',name:s.nome,url:canonical(p),description:s.texto_publicacao.split('\n').slice(0,2).join(' ')};
  if(s.endereco||s.coordenadas){
    obj.address={'@type':'PostalAddress',addressLocality:s.cidade,addressRegion:s.uf,addressCountry:'BR'};
    if(s.endereco)obj.address.streetAddress=s.endereco;
    if(s.coordenadas)obj.geo={'@type':'GeoCoordinates',latitude:s.coordenadas.latitude,longitude:s.coordenadas.longitude};
  } else {obj.location={'@type':'Place',name:s.cidade+' ('+s.uf+')'};}
  if(s.place_id)obj.identifier={'@type':'PropertyValue',propertyID:'place_id',value:s.place_id};
  const sames=s.canais_publicacao.filter(c=>['instagram','site','facebook','link_publico'].includes(c.tipo)).map(external).filter(Boolean);
  if(sames.length)obj.sameAs=sames;
  const tel=s.canais_publicacao.find(c=>c.tipo==='telefone');if(tel)obj.telephone=tel.valor;
  const email=s.canais_publicacao.find(c=>c.tipo==='email');if(email)obj.email=email.valor;
  return obj;
}
function contacts(s){const names={instagram:'Instagram',site:'Site',facebook:'Facebook',link_publico:'Link público',email:'E-mail',telefone:'Telefone'};
  const channels=s.canais_publicacao.filter(c=>c.tipo!=='maps'&&c.valor);
  if(!channels.length)return '';
  return `<section class="panel"><h2>Canais públicos autorizados</h2><ul class="list">${channels.map(c=>{const url=external(c);return `<li><strong>${esc(names[c.tipo]||c.tipo)}:</strong> ${url?`<a href="${esc(url)}"${url.startsWith('http')?' rel="noopener noreferrer"':''}>${esc(c.valor)}</a>`:esc(c.valor)}</li>`}).join('')}</ul></section>`;
}
function shopPage(s,i){
  const p=shopPath(s),title=`${s.nome} em Silvânia (GO)`;
  const description=s.texto_publicacao.split('\n').slice(0,2).join(' ');
  const business=entity(s,p);
  const related=shops.filter(x=>x!==s&&x.categoria===s.categoria).slice(0,6);
  const relatedTerms=s===agro?terms:[]; // Other stores have no evidenced relation to the product terms.
  const neighbor1=shops[(i+shops.length-1)%shops.length],neighbor2=shops[(i+1)%shops.length];
  const body=`<section class="hero"><small>${esc(s.categoria)} · Silvânia (GO)</small><h1>${esc(s.nome)}</h1><div class="intro">${s.texto_publicacao.split('\n').map(l=>`<p>${esc(l)}</p>`).join('')}</div></section>
${details(s)}${contacts(s)}
${relatedTerms.length?`<section class="panel"><h2>Buscas sobre plantas e jardim em Silvânia</h2><p class="muted">Consulte as páginas de busca por termo. O cadastro não confirma disponibilidade de cada produto.</p>${linkList(relatedTerms.map(t=>({path:kwPath(t),title:keywordTitle(t)})))}</section>`:''}
${s===agro?expansion.map(c=>`<section class="panel"><h2>Buscas sobre plantas e jardim em ${esc(c.cidade)}</h2>${linkList(c.paginas.map(p=>({path:kwPath(p.termo,c.cidade),title:keywordTitle(p.termo,c.cidade)})))}</section>`).join(''):''}${s===agro?['Aparecida de Goiânia','Trindade','Senador Canedo'].map(c=>`<section class="panel"><h2>Buscas sobre plantas e jardim em ${esc(c)}</h2>${linkList(editorial.filter(x=>x.lote==='A'&&x.city===c).map(x=>({path:x.path,title:x.title})))}</section>`).join('')+`<section class="panel"><h2>Guias de plantas e jardim</h2>${linkList(editorial.filter(x=>x.lote==='C').map(x=>({path:x.path,title:x.title})))}</section>`:''}${related.length?`<section class="panel"><h2>Outras lojas da mesma categoria</h2>${linkList(related.map(x=>({path:shopPath(x),title:x.nome})))}</section>`:''}
<section class="panel"><h2>Mais lojas em Silvânia</h2><nav class="pager" aria-label="Lojas do diretório"><a href="${esc(shopPath(neighbor1))}">${esc(neighbor1.nome)}</a><a href="${esc(shopPath(neighbor2))}">${esc(neighbor2.nome)}</a></nav></section>`;
  return shell(title,description,p,[{'@type':'WebPage','@id':canonical(p)+'#pagina',url:canonical(p),name:title,description,mainEntity:{'@id':business['@id']}},business,bread(title,p)],body);
}
// Editorial wording expresses search intent, never a catalogue, stock or a price.
const searchIntro=[
'Se você está procurando rosa do deserto em Silvânia, esta página reúne a referência local do ramo de plantas e jardim para iniciar sua consulta.',
'Esta página organiza a busca por adubo NPK em Silvânia. Consulte a ficha local do ramo de plantas e jardim para perguntar sobre esse termo.',
'Para pesquisar bokashi em Silvânia, use a referência cadastrada no diretório de plantas e jardim e consulte os canais públicos indicados.',
'Quem busca adubo orgânico em Silvânia pode partir da ficha de referência local, sem presumir que o item esteja disponível.',
'Está procurando substrato para plantas em Silvânia? Veja a ficha cadastrada no segmento de plantas e jardim e confira o canal público para consulta.',
'Esta busca por terra vegetal adubada em Silvânia encaminha para uma referência do segmento de plantas e jardim registrada no diretório.',
'Para consultar sobre enraizador em Silvânia, o diretório apresenta uma referência do ramo de plantas e jardim; confirme diretamente os detalhes da busca.',
'A busca por biochar em Silvânia tem como ponto de partida a ficha local do ramo de plantas e jardim, com os dados públicos listados.',
'Se seu objetivo é encontrar húmus de minhoca em Silvânia, consulte a referência do ramo de plantas e jardim e pergunte pelo termo no canal informado.',
'Esta página de busca por perlita em Silvânia indica onde consultar a ficha local do ramo de plantas e jardim.',
'Qual referência local consultar quando a busca é por adubo para plantas em Silvânia? O diretório apresenta a ficha de plantas e jardim cadastrada.',
'Quem pesquisa uma loja de plantas em Silvânia encontra aqui a referência digital do ramo de plantas e jardim cadastrada no diretório.',
'Para explorar a busca por produtos para jardinagem em Silvânia, consulte a ficha da referência digital do ramo de plantas e jardim.'
];
function keywordPage(t,i){
  const p=kwPath(t),title=keywordTitle(t),desc=searchIntro[i]+' Disponibilidade, estoque e preços não constam na listagem.';
  const body=`<section class="hero"><small>Busca local · Silvânia (GO)</small><h1>${esc(title)}</h1><p class="intro">${esc(searchIntro[i])}</p></section>
<section class="panel"><h2>Referência do ramo em Silvânia</h2><h3>${esc(agro.nome)}</h3><p>${esc(agro.texto_publicacao.split('\n')[0])}</p><p>${esc(agro.texto_publicacao.split('\n')[1])}</p><a class="cta" href="${esc(shopPath(agro))}">Consultar a ficha da ${esc(agro.nome)}</a><p class="notice">O L001 registra o ramo de plantas e jardim, não a oferta específica de ${esc(t)}. Confirme diretamente com a loja a disponibilidade e condições de compra. Não há preço, estoque ou oferta confirmados nesta página.</p></section>
<section class="panel"><h2>Outras buscas de jardinagem em Silvânia</h2>${linkList(terms.filter(x=>x!==t).map(x=>({path:kwPath(x),title:keywordTitle(x)})))}</section>`;
  const listId=canonical(p)+'#referencias';
  const graph=[{'@type':'CollectionPage','@id':canonical(p)+'#pagina',url:canonical(p),name:title,description:desc,mainEntity:{'@id':listId}},
    {'@type':'ItemList','@id':listId,name:'Referência local do ramo de plantas e jardim (não é catálogo de produtos)',numberOfItems:1,itemListElement:[{'@type':'ListItem',position:1,name:agro.nome,url:canonical(shopPath(agro)),item:{'@id':canonical(shopPath(agro))+'#empresa'}}]},bread(title,p)];
  return shell(title,desc,p,graph,body);
}
// These four editorial lines are supplied verbatim; only markup is added.
function expandedKeywordPage(row) {
  const {termo:t,cidade:c,texto_publicacao:copy}=row;
  const p=kwPath(t,c), title=keywordTitle(t,c), lines=copy.split('\n');
  const desc=lines.slice(0,2).join(' ');
  const handle=agro.canais_publicacao.find(ch=>ch.tipo==='instagram');
  const instagram=external(handle);
  const paragraphs=lines.map(l=>`<p>${esc(l).replace(esc(handle.valor),`<a href="${esc(instagram)}" rel="noopener noreferrer">${esc(handle.valor)}</a>`)}</p>`).join('');
  const body=`<section class="hero"><small>Busca local · ${esc(c)} (GO)</small><h1>${esc(title)}</h1><div class="intro">${paragraphs}</div></section>
<section class="panel"><h2>Referência do ramo</h2><h3>${esc(agro.nome)}</h3><a class="cta" href="${esc(shopPath(agro))}">Consultar a ficha da ${esc(agro.nome)}</a><p class="notice">A ficha cadastrada no diretório tem como referência Silvânia (GO). Confirme diretamente com a loja o atendimento na cidade e a disponibilidade de ${esc(t)}. Não há preço, estoque ou oferta confirmados nesta página.</p></section>
<section class="panel"><h2>Outras buscas de jardinagem em ${esc(c)}</h2>${linkList(terms.filter(x=>x!==t).map(x=>({path:kwPath(x,c),title:keywordTitle(x,c)})))}</section>`;
  const listId=canonical(p)+'#referencias';
  const graph=[{'@type':'CollectionPage','@id':canonical(p)+'#pagina',url:canonical(p),name:title,description:desc,mainEntity:{'@id':listId}},
    {'@type':'ItemList','@id':listId,name:'Referência do ramo de plantas e jardim (não é catálogo de produtos)',numberOfItems:1,itemListElement:[{'@type':'ListItem',position:1,name:agro.nome,url:canonical(shopPath(agro)),item:{'@id':canonical(shopPath(agro))+'#empresa'}}]},bread(title,p)];
  return shell(title,desc,p,graph,body,c);
}
shops.forEach((s,i)=>writePublic(shopPath(s),shopPage(s,i)));
newKeywords.forEach(row=>writePublic(kwPath(row.termo,row.cidade),expandedKeywordPage(row)));
terms.forEach((t,i)=>writePublic(kwPath(t),keywordPage(t,i)));
const xml=`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${allPaths.map(p=>`  <url><loc>${esc(canonical(p))}</loc></url>`).join('\n')}\n</urlset>\n`;
writePublic('/sitemap-f4-l001.xml',xml);
fs.writeFileSync(path.join(app,'f4-l001-paths.json'),JSON.stringify(allPaths,null,2)+'\n');
// The main server builds its live sitemap from f4-l001-paths.json;
// preserve every pre-existing static sitemap entry for static fallback.
const fallbackSitemap=path.join(app,'public','sitemap.xml');
if(fs.existsSync(fallbackSitemap)){
  const before=fs.readFileSync(fallbackSitemap,'utf8');
  const managed=new Set(allPaths.map(canonical));
  const retained=before.replace(/^[ \t]*<url>\s*<loc>([^<]+)<\/loc>[\s\S]*?<\/url>[ \t]*(?:\r?\n)?/gm,(entry,loc)=>managed.has(loc)?'':entry);
  if(!/<\/urlset>\s*$/.test(retained))throw new Error('Sitemap geral inválido');
  const additions=allPaths.map(p=>`  <url><loc>${canonical(p)}</loc></url>`).join('\n');
  fs.writeFileSync(fallbackSitemap,retained.replace(/\s*<\/urlset>\s*$/,'\n'+additions+'\n</urlset>\n'),'utf8');
}

console.log(`Geradas ${shops.length} lojas + ${terms.length+newKeywords.length} buscas A da base, ${allPaths.length} URLs F4 integradas.`);
