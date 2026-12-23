"""Generate F4 texts and enrich the supplied, approved 243 HTML pages.
Run from any directory with Python 3; no network, no dependencies."""
from pathlib import Path
import collections, html, json, re, unicodedata, xml.etree.ElementTree as ET
from urllib.parse import urlsplit, unquote
APP=Path(__file__).resolve().parents[1]
PUB=APP/'public'; SOURCES=APP.parent/'docs'/'f4-fontes'
ORIGIN='https://vitrinecity.com'
AGRO='/diretorio/silvania-go/lojas/agrotecnica-silvania-go.html'
IG='https://www.instagram.com/agrotecniica/'
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
esc=lambda s: html.escape(str(s),quote=True)
def slug(s):
    s=''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def save_json(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def path_for(p): return PUB/(p.lstrip('/')+('index.html' if p.endswith('/') else ''))
def read(p): return path_for(p).read_text(encoding='utf-8')
def write(p,s): f=path_for(p); f.parent.mkdir(parents=True,exist_ok=True); f.write_text(s,encoding='utf-8')
def graph(s):
    return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s,re.S)[1])
def set_graph(doc,j):
    return re.sub(r'(<script type="application/ld\+json">).*?(</script>)',lambda m:m[1]+json.dumps(j,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+m[2],doc,count=1,flags=re.S)
def locs(file): return [el.text for el in ET.parse(file).iter(NS+'loc')]
def groups(md):
    section=None; title=None; lines=[]
    for ln in md.read_text(encoding='utf-8').splitlines():
        if ln.startswith('# LOTE ') or re.match(r'^## \d+\. ',ln):
            if title is not None:
                yield section,title,'\n'.join(lines).strip()
            title=None;lines=[]
            if ln.startswith('# LOTE '): section=ln
            else: title=re.sub(r'^## \d+\. ','',ln)
        elif title is not None: lines.append(ln)
    if title is not None: yield section,title,'\n'.join(lines).strip()
def links(items):
    return '<ul class="related">'+''.join('<li><a href="'+esc(p)+'">'+esc(t)+'</a></li>' for p,t in items)+'</ul>'
def panel(title,items): return '<section class="panel"><h2>'+esc(title)+'</h2>'+links(items)+'</section>'
def bread(p,title,parent=None):
    items=[{'@type':'ListItem','position':1,'name':'Vitrine City','item':ORIGIN+'/'}]
    if parent: items.append({'@type':'ListItem','position':2,'name':parent[1],'item':ORIGIN+parent[0]})
    items.append({'@type':'ListItem','position':len(items)+1,'name':title,'item':ORIGIN+p})
    return {'@type':'BreadcrumbList','itemListElement':items}
CSS=re.search(r'<style>(.*?)</style>',read('/diretorio/anapolis-go/lojas/pizza-jah-anapolis-go.html'),re.S)[1]+'.related{padding-left:22px}.related li{margin:6px 0}h2{line-height:1.3}.intro{font-size:1.1rem}.article{max-width:780px}.article li{margin:.5em 0}.row dd{overflow-wrap:anywhere}header a+ a{margin-left:15px}@media(max-width:540px){main{padding:18px 16px 48px}.panel{padding:16px}.row{grid-template-columns:1fr}}'
def shell(p,title,desc,category,body,entities,parent=None):
    canonical=ORIGIN+p
    j={'@context':'https://schema.org','@graph':[*entities,bread(p,title,parent)]}
    schema=json.dumps(j,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Vitrine City</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow">
<link rel="canonical" href="{esc(canonical)}"><meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{esc(title)} | Vitrine City"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canonical)}">
<script type="application/ld+json">{schema}</script><style>{CSS}</style></head>
<body><header><div class="inner"><a class="brand" href="/">Vitrine City</a><a href="/descobrir">Descobrir</a></div></header><main><section><small>{esc(category)}</small><h1>{esc(title)}</h1></section>{body}</main><footer class="foot"><a href="/">Vitrine City</a></footer></body></html>
'''
def copy_paras(text):
    return '<div class="intro">'+''.join('<p>'+esc(line).replace('@agrotecniica',f'<a href="{IG}" rel="noopener noreferrer">@agrotecniica</a>')+'</p>' for line in text.splitlines())+'</div>'
def collection(p,title,desc,items):
    u=ORIGIN+p;lid=u+'#lista'
    return [{'@type':'CollectionPage','@id':u+'#pagina','name':title,'url':u,'description':desc,'mainEntity':{'@id':lid}},
            {'@type':'ItemList','@id':lid,'numberOfItems':len(items),'itemListElement':[{'@type':'ListItem','position':i,'name':n,'url':ORIGIN+x} for i,(x,n) in enumerate(items,1)]}]
manifest=json.loads((SOURCES/'manifest.json').read_text())
package=[u.removeprefix(ORIGIN) for u in manifest['urls']]
assert len(package)==len(set(package))==243
assert all(u.startswith(ORIGIN+'/') for u in manifest['urls'])
assert locs(PUB/'sitemap-f4-anapolis-goiania-achadinhos.xml')==manifest['urls']
assert (SOURCES/'urls-novas.txt').read_text().splitlines()==manifest['urls']
shops=[];products=[];index='/achadinhos/'
for p in package:
    s=read(p);j=graph(s)
    assert re.search(r'rel="canonical" href="([^"]+)"',s)[1]==ORIGIN+p
    business=next((x for x in j.get('@graph',[]) if x['@type']=='LocalBusiness'),None)
    if business:
        cat=html.unescape(re.search(r'<dt>Categoria</dt><dd>(.*?)</dd>',s,re.S)[1])
        shops.append({'path':p,'name':business['name'],'city':business['address']['addressLocality'],'category':cat})
    elif p!=index:
        prod=next(x for x in j['@graph'] if x['@type']=='Product')
        assert re.search(r'<a class="cta" href="([^"]+)"',s)[1]==prod['offers']['url']
        products.append(p)
assert collections.Counter(s['city'] for s in shops)=={'Anápolis':59,'Goiânia':72}
assert len(products)==111 and index in package
assert not any('rosa-store' in p for p in package)

entries=[]
for section,title,body in groups(SOURCES/'vitrinecity-f4-textos-lote-a-b-2026-12-23.md'):
    assert len(body.splitlines())==4
    city=section.split(' — ')[-1].removeprefix('Setores ').removesuffix(' (GO)')
    if 'LOTE A' in section:
        term=title if title=='Adubo NPK' else title.lower()
        if term=='Adubo NPK':term='adubo NPK'
        p=f'/diretorio/{slug(city)}-go/comprar/{slug(term)}-em-{slug(city)}-go.html'
        entries.append(dict(lote='A',path=p,title=f'comprar {term} em {city} GO',city=city,term=term,body=body))
    else:
        sector=title.split(' — ')[0]
        p=f'/diretorio/{slug(city)}-go/setores/{slug(sector)}.html'
        entries.append(dict(lote='B',path=p,title=title,city=city,sector=sector,body=body))
for section,title,body in groups(SOURCES/'guias-e-oracoes-lote-c-d.md'):
    is_guide='LOTE C' in section
    entries.append(dict(lote='C' if is_guide else 'D',path=f"/{'guias' if is_guide else 'oracoes'}/{slug(title)}.html",title=title,body=body))
for _,title,body in groups(SOURCES/'receitas-lote-e.md'):
    entries.append(dict(lote='E',path=f'/culinaria/{slug(title)}.html',title=title,body=body))
counts=collections.Counter(e['lote'] for e in entries)
assert counts=={'A':39,'B':20,'C':10,'D':12,'E':10}
assert len({x['path'] for x in entries})==91
mapping={'Pizzarias':'pizzaria','Farmácias':'farmácia','Pet shops':'pet shop','Lojas de moda':'moda','Materiais de construção':'material de construção','Floriculturas':'floricultura','Calçados':'calçados','Barbearias':'barbearia','Oficinas mecânicas':'oficina mecânica','Supermercados':'supermercado'}
shop_sectors=collections.defaultdict(list)
sector_counts={}
for e in entries:
    p=e['path'];title=e['title'];copy=e['body'];lote=e['lote']
    if lote=='A':
        items=[(AGRO,'Agrotecnica')]
        others=[(x['path'],x['title']) for x in entries if x['lote']=='A' and x['city']==e['city'] and x!=e]
        body=copy_paras(copy)+panel('Referência do ramo',items)+'<p class="notice">A ficha cadastrada da Agrotecnica tem referência em Silvânia (GO). Confirme atendimento, disponibilidade e condições diretamente com a loja.</p>'+panel('Outras buscas de jardinagem em '+e['city'],others)
        desc=copy.splitlines()[0]
        write(p,shell(p,title,desc,'Busca local · '+e['city']+' (GO)',body,collection(p,title,desc,items)))
    elif lote=='B':
        prefix=mapping[e['sector']]
        items=[(s['path'],s['name']) for s in shops if s['city']==e['city'] and s['category'].startswith(prefix)]
        assert items,p
        sector_counts[p]=len(items)
        for sp,_ in items:shop_sectors[sp].append((p,title))
        others=[(x['path'],x['title']) for x in entries if x['lote']=='B' and x['city']==e['city'] and x!=e]
        body=copy_paras(copy)+panel('Lojas cadastradas',items)+'<p class="notice">Consulte a ficha de cada estabelecimento para ver os dados públicos disponíveis; nem todos os canais foram informados.</p>'+panel('Outros setores em '+e['city'],others)
        desc=copy.splitlines()[0]
        write(p,shell(p,title,desc,e['city']+' (GO) · Setor',body,collection(p,title,desc,items)))
    elif lote=='E':
        lines=copy.splitlines();assert len(lines)==4, (p,lines)
        timing,ingredients,preparation,tip=lines
        assert timing.startswith('Tempo de preparo:') and ingredients.startswith('Ingredientes') and preparation.startswith('Modo de preparo:') and tip.startswith('Dica final da vovó:')
        # Keep ingredient units, headings and original steps exactly as written.
        ing_body=ingredients.split(': ',1)[1];ing_label=ingredients.split(': ',1)[0]
        steps=re.split(r'(?<=\s)\d+\. ',preparation.removeprefix('Modo de preparo: 1. '))
        body='<article class="article"><p>'+esc(timing)+'</p><section class="panel"><h2>'+esc(ing_label)+'</h2><p>'+esc(ing_body)+'</p></section><section class="panel"><h2>Modo de preparo</h2><ol>'+''.join('<li>'+esc(x)+'</li>' for x in steps)+'</ol></section><p>'+esc(tip)+'</p></article>'
        body+='<section class="panel"><h2>Receitinhas da Vovó Maria</h2><a href="/receitas#receitinhas-da-vovo-maria">Canal Receitinhas da Vovó Maria na Vitrine City</a></section>'+panel('Mais receitas',[(x['path'],x['title']) for x in entries if x['lote']=='E' and x!=e])
        u=ORIGIN+p;desc=timing
        rec={'@type':'Recipe','@id':u+'#receita','name':title,'url':u,'recipeYield':timing.split('Rendimento: ')[1].rstrip('.'),'recipeIngredient':ing_body.split('; '),'recipeInstructions':[{'@type':'HowToStep','position':i,'text':step} for i,step in enumerate(steps,1)]}
        # Only encode totalTime when the supplied time has no unquantified extra step.
        t=timing.split('. Rendimento:')[0]
        if ', mais ' not in t:
            h=re.search(r'(\d+) horas?',t);m=re.search(r'(\d+) minutos?',t)
            if h or m:rec['totalTime']='PT'+(h[1]+'H' if h else '')+(m[1]+'M' if m else '')
        write(p,shell(p,title,desc,'Culinária · Receitinhas da Vovó Maria',body,[{'@type':'WebPage','url':u,'name':title,'mainEntity':{'@id':rec['@id']}},rec],('/receitas','Culinária')))
    else:
        # The sources use simple paragraphs, bold section headings and numbered lists.
        blocks=[]
        for chunk in re.split(r'\n\s*\n',copy):
            ls=chunk.splitlines()
            if re.fullmatch(r'\*\*[^*]+\*\*',chunk):blocks.append('<h2>'+esc(chunk[2:-2])+'</h2>')
            elif all(re.match(r'^\d+\. ',x) for x in ls):
                blocks.append('<ol>'+''.join('<li>'+esc(re.sub(r'^\d+\. ','',x))+'</li>' for x in ls)+'</ol>')
            else:
                blocks.append('<p>'+re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',esc(chunk)).replace('\n','<br>').replace('@agrotecniica',f'<a href="{IG}" rel="noopener noreferrer">@agrotecniica</a>')+'</p>')
        parent=('/plantas-e-jardinagem','Plantas e jardinagem') if lote=='C' else ('/conteudo','Conteúdo')
        body='<article class="panel article">'+''.join(blocks)+'</article><p><a href="'+parent[0]+('#guias-f4' if lote=='C' else '#oracoes-f4')+'">'+parent[1]+'</a></p>'
        if lote=='C':
            body+=panel('Loja digital de plantas e jardim',[(AGRO,'Agrotecnica')])
            # Related local search pages are derived only from topic matches.
            terms_map={0:'rosa do deserto',1:'rosa do deserto',2:'bokashi',3:'adubo NPK',4:'substrato para plantas',5:'adubo para plantas',6:'enraizador',7:'terra vegetal adubada',8:'húmus de minhoca',9:'produtos para jardinagem'}
            i=[x for x in entries if x['lote']=='C'].index(e);term=terms_map[i]
            local=f'/diretorio/silvania-go/comprar/{slug(term)}-em-silvania-go.html'
            body+=panel('Busca relacionada',[(local,'Comprar '+term+' em Silvânia GO')])
        body+=panel('Mais guias de plantas' if lote=='C' else 'Outras orações',[(x['path'],x['title']) for x in entries if x['lote']==lote and x!=e])
        u=ORIGIN+p;desc=copy.split('\n\n')[0].replace('\n',' ')
        write(p,shell(p,title,desc,'Plantas e jardinagem' if lote=='C' else 'Fé · Orações',body,[{'@type':'WebPage','url':u,'name':title,'mainEntity':{'@id':u+'#artigo'}},{'@type':'Article','@id':u+'#artigo','headline':title,'description':desc,'url':u,'inLanguage':'pt-BR','mainEntityOfPage':u}],parent))
# Add/remove only managed navigation on the imported HTML; retain supplied copy, values and links.
def append_managed(s,addition):
    s=re.sub(r'<!-- F4-NAVEGACAO -->.*?<!-- /F4-NAVEGACAO -->','',s,flags=re.S)
    if addition:return s.replace('</main>','<!-- F4-NAVEGACAO -->'+addition+'<!-- /F4-NAVEGACAO --></main>',1)
    return s
for shop in shops:
    p=shop['path'];s=read(p);j=graph(s)
    sectors=shop_sectors[p]
    # Drop dangling city-root breadcrumb from source; link real sector when matched.
    old=next(x for x in j['@graph'] if x['@type']=='BreadcrumbList')
    old.update(bread(p,shop['name'],sectors[0] if sectors else None))
    extra=panel('Setor desta loja',sectors) if sectors else ''
    if shop['category'].startswith(('floricultura','plantas','viveiro')):
        extra+=panel('Guias de plantas e jardim',[(x['path'],x['title']) for x in entries if x['lote']=='C'])
    write(p,append_managed(set_graph(s,j),extra))
for p in products:
    s=read(p);j=graph(s)
    product=next(x for x in j['@graph'] if x['@type']=='Product')
    # Source shows price reference date, not a verified current stock status.
    product['offers'].pop('availability',None)
    write(p,append_managed(set_graph(s,j),panel('Mais Achadinhos',[(index,'Ver todos os Achadinhos')])))
meta=[{k:v for k,v in e.items() if k!='body'} for e in entries]
save_json(APP/'f4-content-pages.json',meta)
extras=package+[e['path'] for e in entries]
assert len(extras)==len(set(extras))==334
save_json(APP/'f4-extra-paths.json',extras)
save_json(APP/'f4-sector-counts.json',sector_counts)
print('Pacote',len(package),'novos lotes',dict(counts),'total novas URLs',len(extras),'setores sem loja',sum(v==0 for v in sector_counts.values()))
