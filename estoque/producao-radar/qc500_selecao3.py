#!/usr/bin/env python3
"""Selecao v3: QC estrutural + links do CORPO >=5 validos (live ou lote) e
bloco 'Leia tambem' completa com links reais da mesma secao ate 12-15 no artigo.
Saida: qc500_selecao.json (sobrescreve) com links_corpo e links_leia_tambem por pagina."""
import os, re, json, unicodedata, urllib.request
from collections import Counter

BASE = os.path.expanduser('~/workspace/vitrinecity-publish-work')
RADAR = os.path.join(BASE, 'producao-radar')
API = os.path.join(BASE, 'correcoes-gsc', 'producao-api')
CLONE = os.path.join(BASE, 'vitrinecity-git', 'app', 'public')
SITE = 'https://vitrinecity.com'
ALVO = 480

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')

live = set()
for sm in ['sitemap.xml', 'sitemap-f4-l001.xml', 'sitemap-f4-anapolis-goiania-achadinhos.xml']:
    live.update(re.findall(r'<loc>([^<]+)</loc>', fetch(f'{SITE}/{sm}')))
print('live urls:', len(live))

def norm(u):
    u = u.strip()
    if u.startswith('/'):
        u = SITE + u
    return u.split('#')[0].split('?')[0].replace('http://', 'https://').rstrip('/')

live_norm = {norm(u) for u in live}
live_by_norm = {norm(u): u for u in live}

STOP = set('de da do das dos para com que uma uns umas por pelo pela pelos pelas ao aos as os a e em no na nos nas se como mais mas ou quando muito ja so seu sua seus suas este esta isso esse essa aquele ser sao foi tambem entre sobre depois antes onde quer faz fazer pode podem deve devem voce ele ela eles elas lhe meu minha nosso nossa vosso teu tua lhe lhes nem tao tal quais qual quem cujo cuja serao era eram fui isto aquilo la ca ai sim nao'.split())

def tokens(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return [t for t in re.split(r'[^a-z0-9]+', s) if len(t) >= 4 and t not in STOP]

def parse_md(path):
    txt = open(path, encoding='utf-8').read()
    fm, body = {}, txt
    if txt.startswith('---'):
        end = txt.find('\n---', 3)
        if end > 0:
            raw = txt[3:end]; body = txt[end + 4:]
            for line in raw.splitlines():
                m = re.match(r'^([a-zA-Z_]+):\s*(.*)$', line)
                if m:
                    fm[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fm, body

LINK_RE = re.compile(r'\[([^\]]*)\]\(([^)\s]+)\)')
BARE_RE = re.compile(r'https?://vitrinecity\.com[^\s)\]]*')

def raw_internal_links(body):
    urls = [m.group(2) for m in LINK_RE.finditer(body)] + [m.group(0) for m in BARE_RE.finditer(body)]
    return sorted({norm(u) for u in urls if 'vitrinecity.com' in u or u.startswith('/')})

def word_count(body):
    t = LINK_RE.sub(lambda m: m.group(1), body)
    t = re.sub(r'[#>*`\-]', ' ', t)
    return len(t.split())

def first_para(body):
    buf, seen = [], False
    for ln in body.splitlines():
        s = ln.strip()
        if s.startswith('# '):
            seen = True; continue
        if not seen: continue
        if s.startswith('#'):
            if buf: break
            continue
        if not s:
            if buf: break
            continue
        if s.startswith('- ') or s.startswith('* ') or re.match(r'^\d+\.', s):
            if buf: break
            continue
        buf.append(s)
    return ' '.join(buf)

def find_api_file(lote_dir, slug):
    p = os.path.join(lote_dir, slug + '.md')
    if os.path.exists(p):
        return p
    alvo = unicodedata.normalize('NFD', slug).encode('ascii', 'ignore').decode()
    for fn in os.listdir(lote_dir):
        if unicodedata.normalize('NFD', fn[:-3]).encode('ascii', 'ignore').decode() == alvo:
            return os.path.join(lote_dir, fn)
    return None

def secao_de(url):
    m = re.match(r'https://vitrinecity\.com/([^/]+)/', url)
    return m.group(1) if m else ''

# titulos das paginas ao vivo (do clone) para o bloco Leia tambem / related
live_titles = {}
for root, dirs, files in os.walk(CLONE):
    for fn in files:
        if fn.endswith('.html'):
            rel = os.path.relpath(os.path.join(root, fn), CLONE)
            url = SITE + '/' + rel.replace(os.sep, '/')
            if norm(url) in live_norm:
                try:
                    h = open(os.path.join(root, fn), encoding='utf-8', errors='replace').read(6000)
                    mt = re.search(r'<title>([^<]+)</title>', h)
                    if mt:
                        live_titles[norm(url)] = re.sub(r'\s*\|\s*Vitrine City\s*$', '', mt.group(1)).strip()
                except Exception:
                    pass
print('titulos ao vivo colhidos:', len(live_titles))

# ---------- candidatos (mesma ordem de prioridade da v2) ----------
cands, vistos, fora = [], {}, []
for lote in ['lote-r1-fe', 'lote-r2-fe', 'lote-r3-fe']:
    d = os.path.join(RADAR, lote)
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.md') or 'relatorio' in fn: continue
        path = os.path.join(d, fn)
        fm, _ = parse_md(path)
        slug = fm.get('slug') or fn[:-3]
        url = f'{SITE}/fe/{slug}.html'
        if url in vistos: continue
        vistos[url] = lote
        cands.append({'origem': lote, 'path': path, 'slug': slug, 'url': url,
                      'title': fm.get('title', ''), 'meta': fm.get('meta_description', ''), 'cluster': 'fe'})
rows = []
for line in open(os.path.join(API, 'QC-VARREDURA-LOTES-3-31.md'), encoding='utf-8'):
    m = re.match(r'\| (\d+) \| (deepseek|openai) \| ([^|]+) \| ([^|]+) \| (\d+) \| (\d+) \| ([^|]+) \| ([^|]*) \|', line)
    if m: rows.append(m.groups())
for lote, api_, slug, cluster, pal, links, rd_, sim in rows:
    slug = slug.strip(); cluster = cluster.strip()
    origem = f'varredura-lote{lote}-{api_}'
    if sim.strip():
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'similaridade >=0,5 com pagina no ar (fora desta rodada por instrucao)'}); continue
    if cluster == 'diretorio':
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'cluster diretorio fora desta rodada (template local proprio; textos com [SEM DADO] de dado local)'}); continue
    path = find_api_file(os.path.join(API, f'{api_}-lote-grande-{lote}'), slug)
    if not path:
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'arquivo nao encontrado'}); continue
    fm, _ = parse_md(path)
    url = fm.get('url', '')
    if not url:
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'frontmatter sem url'}); continue
    if url in vistos:
        fora.append({'origem': origem, 'slug': slug, 'motivo': f'duplicado interno com {vistos[url]}'}); continue
    vistos[url] = origem
    titulo = re.sub(r'\s*\|\s*Vitrine City\s*$', '', fm.get('titulo', ''))
    cands.append({'origem': origem, 'path': path, 'slug': slug, 'url': url,
                  'title': titulo, 'meta': fm.get('meta_description', ''), 'cluster': cluster})

# ---------- QC estrutural ----------
for c in cands:
    fm, body = parse_md(c['path'])
    full = open(c['path'], encoding='utf-8').read()
    motivos = []
    if '[SEM DADO]' in full or '[SEM ' in full or 'XXXX' in full or 'Lorem ipsum' in full:
        motivos.append('placeholder/[SEM DADO]')
    wc = word_count(body)
    if wc < 800: motivos.append(f'palavras {wc} < 800')
    if not c['title']: motivos.append('sem titulo')
    if not c['meta']: motivos.append('sem meta_description')
    if c['title'] and c['slug']:
        st, tt = set(tokens(c['slug'])), set(tokens(c['title']))
        if st and len(st & tt) / len(st) < 0.5:
            motivos.append(f'titulo x slug overlap {len(st & tt)}/{len(st)}')
    fp = first_para(body)
    rd = len(fp.split()) >= 25 and len(set(tokens(fp)) & (set(tokens(c['slug'])) | set(tokens(c['title'] or '')))) >= 2
    if not rd: motivos.append('1o paragrafo sem resposta direta (heuristica)')
    c['palavras'] = wc; c['rd'] = rd; c['motivos'] = motivos
    c['links_raw'] = raw_internal_links(body)
    c['secao'] = secao_de(c['url'])

ok = [c for c in cands if not c['motivos']]
print('candidatos:', len(cands), '| QC estrutural ok:', len(ok))

def links_corpo(c, universo):
    return [u for u in c['links_raw'] if u in universo and u != norm(c['url'])]

# fixpoint: seleciona quem tem >=5 links de corpo validos (live ou lote)
sel = list(ok)
while True:
    universo = live_norm | {norm(x['url']) for x in sel}
    nova = [c for c in sel if len(links_corpo(c, universo)) >= 5]
    if len(nova) == len(sel): break
    sel = nova
print('apos fixpoint (corpo>=5):', len(sel))
if len(sel) > ALVO:
    sel = sel[:ALVO]
    while True:
        universo = live_norm | {norm(x['url']) for x in sel}
        nova = [c for c in sel if len(links_corpo(c, universo)) >= 5]
        if len(nova) == len(sel): break
        sel = nova
    # backfill
    resto = [c for c in ok if c not in sel]
    prog = True
    while prog and len(sel) < ALVO:
        prog = False
        for c in list(resto):
            if len(sel) >= ALVO: break
            universo = live_norm | {norm(x['url']) for x in sel}
            if len(links_corpo(c, universo)) >= 5:
                sel.append(c); resto.remove(c); prog = True
print('selecionados:', len(sel))

# ---------- montar links finais por pagina ----------
universo = live_norm | {norm(x['url']) for x in sel}
titulo_de = dict(live_titles)
for c in sel:
    titulo_de[norm(c['url'])] = c['title']
por_secao = {}
for u in live_norm:
    por_secao.setdefault(secao_de(u + '/') if not u.endswith('.html') else secao_de(u), []).append(u)
# corrige agrupamento por secao usando a url original
por_secao = {}
for u in live:
    por_secao.setdefault(secao_de(u), []).append(norm(u))
for c in sel:
    por_secao.setdefault(c['secao'], []).append(norm(c['url']))

for c in sel:
    corpo = links_corpo(c, universo)
    alvo_total = 13
    falta = max(0, alvo_total - len(corpo))
    leia = []
    if falta:
        meus = set(tokens(c['slug']))
        pool = [u for u in por_secao.get(c['secao'], []) if u not in corpo and u != norm(c['url'])]
        pool.sort(key=lambda u: -len(meus & set(tokens(u))))
        for u in pool:
            if len(leia) >= falta: break
            if u in titulo_de:
                leia.append(u)
    c['links_corpo'] = corpo
    c['links_leia'] = leia
    c['total_links_artigo'] = len(corpo) + len(leia)

saida = {
    'live_urls': len(live),
    'selecionados': [{k: c[k] for k in ['origem', 'path', 'slug', 'url', 'title', 'meta', 'cluster', 'secao', 'palavras', 'rd', 'links_corpo', 'links_leia', 'total_links_artigo']} for c in sel],
    'reprovados_estrutural': [{'origem': c['origem'], 'slug': c['slug'], 'motivos': c['motivos']} for c in cands if c['motivos']],
    'fora_por_links': [{'origem': c['origem'], 'slug': c['slug']} for c in ok if c not in sel],
    'fora_pre_qc': fora,
    'titulos_links': titulo_de,
}
json.dump(saida, open(os.path.join(RADAR, 'qc500_selecao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total links artigo: min', min(c['total_links_artigo'] for c in sel), 'max', max(c['total_links_artigo'] for c in sel))
print('salvo qc500_selecao.json')
