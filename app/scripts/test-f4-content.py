"""Structural QC of all F4 URLs, local source fidelity and cross-linking."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import collections, json, re, xml.etree.ElementTree as ET
APP=Path(__file__).resolve().parents[1];PUB=APP/'public'
ORIGIN='https://vitrinecity.com'
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
def load(name):return json.loads((APP/name).read_text())
def locs(name):return [x.text for x in ET.parse(PUB/name).iter(NS+'loc')]
def file_for(p):return PUB/(p.lstrip('/')+('index.html' if p.endswith('/') else ''))
class Page(HTMLParser):
    def __init__(self,doc):
        super().__init__(convert_charrefs=True);self.hrefs=[];self.canon=[];self.schemas=[];self.buf=None;self.p=[];self.visible=[];self.inpara=False;self.feed(doc)
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=='a' and 'href' in a:self.hrefs.append(a['href'])
        if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
        if t=='script' and a.get('type')=='application/ld+json':self.buf=''
        if t=='p':self.inpara=True;self.p.append('')
    def handle_data(self,d):
        if self.buf is not None:self.buf+=d
        else:self.visible.append(d)
        if self.inpara:self.p[-1]+=d
    def handle_endtag(self,t):
        if t=='script' and self.buf is not None:self.schemas.append(json.loads(self.buf));self.buf=None
        if t=='p':self.inpara=False
def gs(x):return x.get('@graph',[x])
routes=load('f4-l001-paths.json'); extras=load('f4-extra-paths.json'); meta=load('f4-content-pages.json')
assert len(routes)==len(set(routes))==432
assert len(extras)==len(set(extras))==334 and routes[98:]==extras
assert len(set(routes[:98]+extras[:243]))==341
assert locs('sitemap-f4-l001.xml')==[ORIGIN+p for p in routes]
assert locs('sitemap-f4-anapolis-goiania-achadinhos.xml')==[ORIGIN+p for p in extras[:243]]
general=locs('sitemap.xml');assert len(general)==len(set(general))==449 and set(ORIGIN+p for p in routes)<=set(general)
assert collections.Counter(x['lote'] for x in meta)=={'A':39,'B':20,'C':10,'D':12,'E':10}
pages={};titles=set();valid=set(routes)|{'/','/cidade','/descobrir','/receitas','/plantas-e-jardinagem','/conteudo'}
for p in routes:
    doc=file_for(p).read_text();page=pages[p]=Page(doc)
    assert page.canon==[ORIGIN+p],p
    assert len(page.schemas)==1 and page.schemas[0]['@context']=='https://schema.org',p
    title=re.search(r'<title>(.*?)</title>',doc,re.S)[1]
    assert title not in titles,(p,title)
    titles.add(title)
    for href in page.hrefs:
        u=urlsplit(href)
        if not u.netloc and u.path.startswith('/'):
            assert u.path in valid or file_for(u.path).exists(),(p,href)
assert sum('/diretorio/anapolis-go/lojas/' in p for p in routes)==59
assert sum('/diretorio/goiania-go/lojas/' in p for p in routes)==72
assert sum(p.startswith('/achadinhos/') for p in routes)==112
assert not any('rosa-store' in p or 'smarter-tools' in p for p in routes)
product_pages=[(p,x) for p,x in pages.items() if p.startswith('/achadinhos/') and p!='/achadinhos/']
for p,x in product_pages:
    prod=next(g for g in gs(x.schemas[0]) if g['@type']=='Product')
    assert prod['offers']['url'] in x.hrefs and prod['offers']['url'].startswith('https://')
    assert 'availability' not in prod['offers'] and '/achadinhos/' in x.hrefs
    assert 'rel="sponsored nofollow noopener noreferrer"' in file_for(p).read_text()
assert sum('price' not in next(g for g in gs(x.schemas[0]) if g['@type']=='Product')['offers'] for _,x in product_pages)==2
assert set(p for p,_ in product_pages)<=set(pages['/achadinhos/'].hrefs)
agro='/diretorio/silvania-go/lojas/agrotecnica-silvania-go.html'
for e in meta:
    p=e['path'];x=pages[p];ld=gs(x.schemas[0])
    if e['lote']=='A':
        assert agro in x.hrefs and p in pages[agro].hrefs
    elif e['lote']=='B':
        items=next(g for g in ld if g['@type']=='ItemList')['itemListElement']
        assert items and all(y['url'].startswith(ORIGIN+'/diretorio/'+p.split('/')[2]+'/lojas/') for y in items)
        for y in items:
            target=y['url'].removeprefix(ORIGIN)
            assert target in x.hrefs and p in pages[target].hrefs
    elif e['lote']=='C':
        assert agro in x.hrefs and p in pages[agro].hrefs
        assert '/plantas-e-jardinagem#guias-f4' in x.hrefs
    elif e['lote']=='D':
        assert '/conteudo#oracoes-f4' in x.hrefs
    else:
        assert '/receitas#receitinhas-da-vovo-maria' in x.hrefs
        rec=next(y for y in ld if y['@type']=='Recipe')
        assert rec['recipeIngredient'] and rec['recipeInstructions'] and rec['recipeYield']
# Source text A/B is exactly the four lines of each approved block, in order.
md=(APP.parent/'docs/f4-fontes/vitrinecity-f4-textos-lote-a-b-2026-12-23.md').read_text()
blocks=re.findall(r'^## \d+\. [^\n]+\n((?:[^\n]+\n?){4})',md,re.M)
assert len(blocks)==59
for e,b in zip([x for x in meta if x['lote'] in ['A','B']],blocks):
    assert pages[e['path']].p[:4]==b.strip().splitlines(),e['path']
print('QC: 432 canonicals e JSON-LD válidos; 432 F4 únicos; 449 sitemap geral; 243 pacote; 341 acumulado intermediário; 20 setores com links recíprocos; 59 textos idênticos; 111 ofertas com URL original; 2 sem preço.')

def source_blocks(path):
    s=path.read_text()
    return re.findall(r'^## \d+\. ([^\n]+)\n(.*?)(?=^## \d+\. |^# LOTE |\Z)',s,re.M|re.S)
def norm(s):return re.sub(r'\s+([,.;:!?])',r'\1',' '.join(s.split()))
sources=APP.parent/'docs/f4-fontes'
for title,copy in source_blocks(sources/'guias-e-oracoes-lote-c-d.md'):
    e=next(e for e in meta if e['title']==title and e['lote'] in ['C','D'])
    visible=norm(' '.join(pages[e['path']].visible))
    for line in copy.strip().splitlines():
        line=norm(re.sub(r'^\d+\. ','',line.replace('**','')))
        if line:assert line in visible,(e['path'],line)
for title,copy in source_blocks(sources/'receitas-lote-e.md'):
    e=next(e for e in meta if e['title']==title and e['lote']=='E')
    visible=norm(' '.join(pages[e['path']].visible))
    timing,ingredients,preparation,tip=copy.strip().splitlines()
    assert timing in visible and tip in visible and ingredients.split(': ',1)[1] in visible
    steps=re.split(r'(?<=\s)\d+\. ',preparation.removeprefix('Modo de preparo: 1. '))
    assert all(x in visible for x in steps),e['path']
print('QC: conteúdo integral dos 22 guias/orações e 10 receitas conferido contra Markdown.')
