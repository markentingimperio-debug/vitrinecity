#!/usr/bin/env python3
"""QC v2 — links contam contra (sitemap ao vivo + conjunto selecionado do lote),
com cascata de remocao ate estabilizar e backfill ate 480. Render poda o resto."""
import os, re, json, unicodedata, urllib.request
from collections import Counter

BASE = os.path.expanduser('~/workspace/vitrinecity-publish-work')
RADAR = os.path.join(BASE, 'producao-radar')
API = os.path.join(BASE, 'correcoes-gsc', 'producao-api')
SITE = 'https://vitrinecity.com'
ALVO = 480

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')

live = set()
for sm in ['sitemap.xml', 'sitemap-f4-l001.xml', 'sitemap-f4-anapolis-goiania-achadinhos.xml']:
    live.update(re.findall(r'<loc>([^<]+)</loc>', fetch(f'{SITE}/{sm}')))
live_r = {x.rstrip('/'): x for x in live}
print('live urls:', len(live))

def norm(u):
    u = u.strip()
    if u.startswith('/'):
        u = SITE + u
    u = u.split('#')[0].split('?')[0].replace('http://', 'https://')
    return u.rstrip('/')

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
    out = []
    for u in urls:
        if 'vitrinecity.com' in u or u.startswith('/'):
            out.append(norm(u))
    return out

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
        base = unicodedata.normalize('NFD', fn[:-3]).encode('ascii', 'ignore').decode()
        if base == alvo:
            return os.path.join(lote_dir, fn)
    return None

# ---------- montar candidatos ----------
cands = []  # dict: origem, path, slug, url, title, meta, cluster
vistos = {}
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

fora = []  # registros de fora desta rodada
for lote, api_, slug, cluster, pal, links, rd_, sim in rows:
    slug = slug.strip(); cluster = cluster.strip()
    origem = f'varredura-lote{lote}-{api_}'
    if sim.strip():
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'similaridade >=0,5 com pagina no ar (fora desta rodada por instrucao)'})
        continue
    if cluster == 'diretorio':
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'cluster diretorio fora desta rodada (template local proprio; textos com [SEM DADO] de dado local)'})
        continue
    path = find_api_file(os.path.join(API, f'{api_}-lote-grande-{lote}'), slug)
    if not path:
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'arquivo nao encontrado'})
        continue
    fm, _ = parse_md(path)
    url = fm.get('url', '')
    if not url:
        fora.append({'origem': origem, 'slug': slug, 'motivo': 'frontmatter sem url'})
        continue
    if url in vistos:
        fora.append({'origem': origem, 'slug': slug, 'motivo': f'duplicado interno com {vistos[url]}'})
        continue
    vistos[url] = origem
    titulo = re.sub(r'\s*\|\s*Vitrine City\s*$', '', fm.get('titulo', ''))
    cands.append({'origem': origem, 'path': path, 'slug': slug, 'url': url,
                  'title': titulo, 'meta': fm.get('meta_description', ''), 'cluster': cluster})
print('candidatos:', len(cands), '| fora pre-QC:', len(fora))

pool_urls = {norm(c['url']) for c in cands}

# ---------- QC estrutural (sem links) ----------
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
    fpt, stt = set(tokens(fp)), set(tokens(c['slug'])) | set(tokens(c['title'] or ''))
    rd = len(fp.split()) >= 25 and len(fpt & stt) >= 2
    if not rd: motivos.append('1o paragrafo sem resposta direta (heuristica)')
    c['palavras'] = wc; c['rd'] = rd; c['motivos_estrutural'] = motivos
    c['links_norm'] = sorted(set(raw_internal_links(body)))

ok = [c for c in cands if not c['motivos_estrutural']]
print('passaram no QC estrutural:', len(ok), '| reprovados estrutural:', len(cands) - len(ok))
print(Counter(m for c in cands for m in c['motivos_estrutural']))

def conta_links(c, universo):
    return len([u for u in c['links_norm'] if u in universo])

live_norm = {norm(u) for u in live}
# conjunto consistente maximo: comeca com todos os ok, cascata remove quem tem <10 links
# dentro do conjunto (live + conjunto), ate estabilizar
selecionados = list(ok)
mudou = True
while mudou:
    mudou = False
    universo = live_norm | {norm(x['url']) for x in selecionados}
    for c in list(selecionados):
        if conta_links(c, universo) < 10:
            selecionados.remove(c); mudou = True
consistente = list(selecionados)
print('conjunto consistente (links>=10 dentro do lote+live):', len(consistente))
# teto: prioridade = ordem original (R1,R2,R3,varredura), depois cascata de novo e backfill em passes
if len(selecionados) > ALVO:
    keep = set(id(c) for c in ok[:0])  # placeholder
    prio = [c for c in ok if c in consistente]
    selecionados = prio[:ALVO]
    mudou = True
    while mudou:
        mudou = False
        universo = live_norm | {norm(x['url']) for x in selecionados}
        for c in list(selecionados):
            if conta_links(c, universo) < 10:
                selecionados.remove(c); mudou = True
    # backfill em passes repetidos a partir do conjunto consistente
    restantes_pool = [c for c in consistente if c not in selecionados]
    prog = True
    while prog and len(selecionados) < ALVO:
        prog = False
        for c in list(restantes_pool):
            if len(selecionados) >= ALVO: break
            universo = live_norm | {norm(x['url']) for x in selecionados}
            if conta_links(c, universo) >= 10:
                selecionados.append(c); restantes_pool.remove(c); prog = True
restantes = [c for c in ok if c not in selecionados]
print('selecionados finais:', len(selecionados))
print('aprovados QC estrutural mas fora por links/capacidade:', len(restantes))

saida = {
    'live_urls': len(live),
    'selecionados': [{k: c[k] for k in ['origem', 'path', 'slug', 'url', 'title', 'meta', 'cluster', 'palavras', 'rd']} | {'links_finais': conta_links(c, live_norm | {norm(x['url']) for x in selecionados})} for c in selecionados],
    'reprovados_estrutural': [{'origem': c['origem'], 'slug': c['slug'], 'motivos': c['motivos_estrutural']} for c in cands if c['motivos_estrutural']],
    'fora_por_links_ou_capacidade': [{'origem': c['origem'], 'slug': c['slug']} for c in restantes],
    'fora_pre_qc': fora,
}
json.dump(saida, open(os.path.join(RADAR, 'qc500_selecao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('salvo qc500_selecao.json')
