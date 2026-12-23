import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const app=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const pub=path.join(app,'public');
const dataset=JSON.parse(fs.readFileSync(path.join(app,'f4-l001-public.json'),'utf8'));
const l002=JSON.parse(fs.readFileSync(path.join(app,'f4-l002-public.json'),'utf8'));
const expansion=JSON.parse(fs.readFileSync(path.join(app,'f4-grupo-a-expansao.json'),'utf8')).grupo_a;
const shops=[...dataset.lojas,...l002.lojas];
const allRoutes=JSON.parse(fs.readFileSync(path.join(app,'f4-l001-paths.json'),'utf8'));
const routes=allRoutes.slice(0,98);
const origin='https://vitrinecity.com';
const html = p=>fs.readFileSync(path.join(pub,p.replace(/^\//,'')),'utf8');
const schema = s=>JSON.parse(s.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
const decode = s=>s.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
test('59 shops, 39 search pages, 98 base paths and 432 F4 sitemap entries',()=>{
 assert.equal(dataset.lojas.length,50);assert.equal(l002.lojas.length,9);assert.equal(dataset.grupo_a.termos.length,13);assert.equal(expansion.flatMap(x=>x.paginas).length,26);
 assert.equal(routes.length,98);assert.equal(new Set(routes).size,98);
 assert.equal(routes.filter(p=>p.includes('/lojas/')).length,59);
 assert.equal(routes.filter(p=>p.includes('/comprar/')).length,39);
 const xml=html('/sitemap-f4-l001.xml');
 const locs=[...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m=>m[1]);
 assert.deepEqual(locs,allRoutes.map(p=>origin+p));assert.equal(allRoutes.length,432);assert.equal(new Set(allRoutes).size,432);
 const general=html('/sitemap.xml');const generalUrls=[...general.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m=>m[1]);for(const p of routes)assert.equal(generalUrls.filter(u=>u===origin+p).length,1,p);
 assert.ok(general.includes('<loc>https://vitrinecity.com/</loc>'));
});
test('canonicals, valid schema, all internal F4 targets and truthful public contact data',()=>{
 for(const p of routes){
   const doc=html(p);assert.equal((doc.match(/<link rel="canonical"/g)||[]).length,1);
   assert.ok(doc.includes(`<link rel="canonical" href="${origin+p}">`),p);
   const ld=schema(doc);assert.equal(ld['@context'],'https://schema.org');
   assert.ok(ld['@graph'].some(x=>x['@type']==='BreadcrumbList'));
   for(const a of doc.matchAll(/href="(\/diretorio\/[^"]+)"/g))assert.ok(allRoutes.includes(decode(a[1])),a[1]);
   assert.doesNotMatch(doc,/@luizamodas5224|@casarao\.restaurantee|https:\/\/royaltech\.net\.br|drogavazsilvania\.com\.br|addereagro\.com|https:\/\/eletrosom\.com/);
   assert.doesNotMatch(doc,/maps\.google|google\.com\/maps|maps\.app\.goo/);
   const biz=ld['@graph'].find(x=>['LocalBusiness','Organization'].includes(x['@type']));
   if(biz){
     const row=shops.find(x=>p.endsWith('/'+x.slug+'.html'));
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
 const agro=html(routes[0]);for(const p of routes.filter(p=>p.includes('/comprar/')))assert.ok(agro.includes('href="'+p+'"'));
 assert.ok(html(routes[1]).includes('contato@royaltech.net.br'));assert.ok(html(routes[4]).includes('lojaamore126@hotmail.com'));assert.ok(html(routes[29]).includes('(62) 3332-1700'));
});

test('approved expansion copy is rendered verbatim, in four paragraphs with the correct city and reference',()=>{
 const slug=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 for(const city of expansion)for(const row of city.paginas){
   const c=slug(city.cidade);
   const p=`/diretorio/${c}-go/comprar/${slug(row.termo)}-em-${c}-go.html`;
   assert.ok(routes.includes(p));const doc=html(p);
   const intro=doc.match(/<div class="intro">([\s\S]*?)<\/div>/)[1];
   const lines=[...intro.matchAll(/<p>([\s\S]*?)<\/p>/g)].map(m=>decode(m[1].replace(/<[^>]*>/g,'')));
   assert.deepEqual(lines,row.texto_publicacao.split('\n'),p);assert.equal(lines.length,4);
   assert.ok(doc.includes('href="https://www.instagram.com/agrotecniica/"'));
   assert.ok(doc.includes('href="/diretorio/silvania-go/lojas/agrotecnica-silvania-go.html"'));
   assert.ok(doc.includes(`Diretório local de ${city.cidade} (GO)`));
   assert.ok(doc.includes(`<h1>comprar ${row.termo} em ${city.cidade} GO</h1>`));
 }
});
test('L002 is nine unique shop descriptions using only supplied channels and point data',()=>{
 const arr=l002.lojas;const texts=arr.map(x=>x.texto_publicacao);
 assert.equal(new Set(texts).size,9);
 assert.equal(new Set(arr.map(x=>x.place_id)).size,9);
 arr.forEach(s=>{
   assert.ok(s.texto_publicacao.split('\n').length>=3&&s.texto_publicacao.split('\n').length<=5);
   assert.equal(s.bairro,null);
   const doc=html('/diretorio/silvania-go/lojas/'+s.slug+'.html');
   const intro=doc.match(/<div class="intro">([\s\S]*?)<\/div>/)[1];
   assert.deepEqual([...intro.matchAll(/<p>([\s\S]*?)<\/p>/g)].map(m=>decode(m[1])),s.texto_publicacao.split('\n'));
   assert.ok(doc.includes(s.coordenadas.texto_original));
   if(s.numero_listagem===1)assert.ok(doc.includes('href="https://www.instagram.com/agua.damare/"'));else assert.doesNotMatch(doc,/instagram\.com|mailto:|tel:/);
   if(s.numero_listagem===6)assert.equal(schema(doc)['@graph'].find(x=>x['@type']==='LocalBusiness').address.streetAddress,undefined);
 });
});
