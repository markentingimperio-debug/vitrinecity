const assert = require('node:assert/strict');
const fs = require('node:fs');
const initRadar = require('./radar.js');
const h = fs.readFileSync(__dirname+'/index.html','utf8');
assert.ok(h.includes('<script src="radar.js"></script>'));
const elements = new Map();
const document = {getElementById(id){if(!elements.has(id))elements.set(id,{value:'',files:[],addEventListener(){},innerHTML:'',textContent:''});return elements.get(id)}};
const el=id=>document.getElementById(id);
Object.assign(el('market'),{value:'BR'}); el('language').value='pt';el('goal').value='mixed';el('kind').value='all';el('order').value='score';el('minimum').value='2';
let saved='{}';
const ctx = {document,localStorage:{getItem:()=>saved,setItem:(k,v)=>{saved=v}},confirm:()=>true,Blob,URL,setTimeout};
initRadar(ctx);
async function test(){
 el('seeds').value='adubo\n__proto__';el('expand').onclick();
 assert.ok(Object.hasOwn(JSON.parse(saved),'__proto__'));
 assert.ok(el('results').innerHTML.includes('Hipótese'));
 const base={keyword:'adubo',market:'BR',language:'pt',date:'2026-12-28',metric:100};
 el('batch').files=[{size:100,text:async()=>JSON.stringify({schema_version:2,mode:'live',observations:[
 {...base,source:'Google Ads',metric_type:'searches_per_month',evidence_kind:'provider_estimate'},
 {...base,source:'Google Search Console',metric_type:'impressions',evidence_kind:'owned_site_metric',language:'und'},
 {...base,keyword:'sinal yt',source:'YouTube',metric_type:'matching_video_results_estimate',evidence_kind:'supply_proxy'},
 {...base,keyword:'outro país',market:'US',source:'Google Ads',metric_type:'searches_per_month',evidence_kind:'provider_estimate'},
 {...base,keyword:'bing real',source:'Bing Webmaster',market:'GLOBAL',language:'und',metric_type:'impressions',evidence_kind:'owned_site_metric',provider_date:'2026-12-21'},
 {...base,keyword:'bing real',source:'Bing Webmaster',market:'GLOBAL',language:'und',metric_type:'impressions',evidence_kind:'owned_site_metric',provider_date:'2026-12-14'},
 {...base,keyword:'bing inválido',source:'Bing Webmaster',metric_type:'clicks',evidence_kind:'owned_site_metric'},
 {...base,keyword:'inadmissível',source:'YouTube',metric_type:'searches_per_month',evidence_kind:'provider_estimate'}
 ]})}];
 await el('loadbatch').onclick();
 assert.equal(JSON.parse(saved).adubo.observations.length,2);
 assert.equal(JSON.parse(saved)['inadmissível'],undefined);
 assert.equal(JSON.parse(saved)['bing real'].observations.length,2);
 assert.equal(JSON.parse(saved)['bing inválido'],undefined);
 const html=el('results').innerHTML;
 assert.ok(html.includes('Sinal de oferta'));
 assert.ok(html.includes('Validar em outra rede')); // GSC and Ads count as one platform.
 assert.ok(html.includes('20/100'));
 assert.ok(html.includes('0/100'));
 assert.ok(!html.includes('inadmissível'));
 el('market').value='US';el('kind').value='real';el('loadbatch').onclick=el('loadbatch').onclick; // event callback registered but mock doesn't dispatch
 el('batch').files=[{size:5,text:async()=>JSON.stringify({schema_version:2,mode:'live',observations:[]})}];
 await el('loadbatch').onclick();
 assert.ok(el('results').innerHTML.includes('outro país'));
 assert.ok(!el('results').innerHTML.includes('adubo'));
 el('market').value='GLOBAL'; await el('loadbatch').onclick();
 assert.ok(el('results').innerHTML.includes('bing real'));
 assert.ok(el('results').innerHTML.includes('20/100'));
 console.log('Frontend: hipótese, segurança de chave, importação, classificação, proxy, mercado e deduplicação de plataforma OK.');
}
test().catch(e=>{console.error(e);process.exitCode=1});
