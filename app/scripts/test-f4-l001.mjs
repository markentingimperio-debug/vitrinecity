import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const app=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const pub=path.join(app,'public');
const dataset=JSON.parse(fs.readFileSync(path.join(app,'f4-l001-public.json'),'utf8'));
const routes=JSON.parse(fs.readFileSync(path.join(app,'f4-l001-paths.json'),'utf8'));
const origin='https://vitrinecity.com';
const html = p=>fs.readFileSync(path.join(pub,p.replace(/^\//,'')),'utf8');
const schema = s=>JSON.parse(s.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
const decode = s=>s.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
test('50 approved shops, 13 search pages, all 63 unique paths and 63 sitemap entries',()=>{
 assert.equal(dataset.lojas.length,50);assert.equal(dataset.grupo_a.termos.length,13);
 assert.equal(routes.length,63);assert.equal(new Set(routes).size,63);
 assert.equal(routes.filter(p=>p.includes('/lojas/')).length,50);
 assert.equal(routes.filter(p=>p.includes('/comprar/')).length,13);
 const xml=html('/sitemap-f4-l001.xml');
 const locs=[...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m=>m[1]);
 assert.deepEqual(locs,routes.map(p=>origin+p));
 const general=html('/sitemap.xml');for(const p of routes)assert.ok(general.includes('<loc>'+origin+p+'</loc>'),p);
 assert.ok(general.includes('<loc>https://vitrinecity.com/</loc>'));
});
test('canonicals, valid schema, all internal F4 targets and truthful public contact data',()=>{
 for(const p of routes){
   const doc=html(p);assert.equal((doc.match(/<link rel="canonical"/g)||[]).length,1);
   assert.ok(doc.includes(`<link rel="canonical" href="${origin+p}">`),p);
   const ld=schema(doc);assert.equal(ld['@context'],'https://schema.org');
   assert.ok(ld['@graph'].some(x=>x['@type']==='BreadcrumbList'));
   for(const a of doc.matchAll(/href="(\/diretorio\/[^"]+)"/g))assert.ok(routes.includes(decode(a[1])),a[1]);
   assert.doesNotMatch(doc,/@luizamodas5224|@casarao\.restaurantee|https:\/\/royaltech\.net\.br|drogavazsilvania\.com\.br|addereagro\.com|https:\/\/eletrosom\.com/);
   assert.doesNotMatch(doc,/maps\.google|google\.com\/maps|maps\.app\.goo/);
   const biz=ld['@graph'].find(x=>['LocalBusiness','Organization'].includes(x['@type']));
   if(biz){
     const row=dataset.lojas.find(x=>p.endsWith('/'+x.slug+'.html'));
     assert.ok(row);assert.equal(biz.name,row.nome);
     if(row.coordenadas)assert.deepEqual(biz.geo,{'@type':'GeoCoordinates',latitude:row.coordenadas.latitude,longitude:row.coordenadas.longitude});else assert.equal(biz.geo,undefined);
     if(row.place_id)assert.equal(biz.identifier.value,row.place_id);else assert.equal(biz.identifier,undefined);
     assert.equal(typeof biz.identifier?.value,row.place_id?'string':'undefined');
   }else{
     assert.ok(ld['@graph'].some(x=>x['@type']==='CollectionPage'));
     const list=ld['@graph'].find(x=>x['@type']==='ItemList');assert.equal(list.numberOfItems,1);
     assert.equal(list.itemListElement[0].name,'Agrotecnica');
     assert.ok(doc.includes('não há preço')||doc.includes('Não há preço'));
     assert.ok(doc.includes('/lojas/agrotecnica-silvania-go.html'));
     assert.ok(!ld['@graph'].some(x=>['Product','Offer'].includes(x['@type'])));
   }
 }
 const agro=html(routes[0]);for(const p of routes.slice(50))assert.ok(agro.includes('href="'+p+'"'));
 assert.ok(html(routes[1]).includes('contato@royaltech.net.br'));assert.ok(html(routes[4]).includes('lojaamore126@hotmail.com'));assert.ok(html(routes[29]).includes('(62) 3332-1700'));
});
