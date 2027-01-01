#!/usr/bin/env python3
"""QC + selecao do lote de 500/dia (01/01/2027).
Fontes: lotes R1-R3 do Radar + varredura lotes 3-31 (livres SEM similaridade marcada, fora diretorio).
Saida: qc500_resultado.json com aprovados/reprovados e motivos.
"""
import os, re, json, unicodedata, urllib.request
from collections import Counter

BASE = os.path.expanduser('~/workspace/vitrinecity-publish-work')
RADAR = os.path.join(BASE, 'producao-radar')
API = os.path.join(BASE, 'correcoes-gsc', 'producao-api')
OUT = os.path.join(RADAR, 'qc500_resultado.json')
SITE = 'https://vitrinecity.com'

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')

# ---------- sitemap ao vivo (principal + filhos f4) ----------
live = set()
for sm in ['sitemap.xml', 'sitemap-f4-l001.xml', 'sitemap-f4-anapolis-goiania-achadinhos.xml']:
    try:
        txt = fetch(f'{SITE}/{sm}')
        urls = re.findall(r'<loc>([^<]+)</loc>', txt)
        live.update(urls)
        print(sm, len(urls))
    except Exception as e:
        print(sm, 'ERRO', e)
print('live total unico:', len(live))

def norm(u):
    u = u.strip()
    if u.startswith('/'):
        u = SITE + u
    u = u.split('#')[0].split('?')[0]
    u = u.replace('http://', 'https://')
    return u

def url_ok(u):
    n = norm(u)
    if n in live:
        return n
    if n.rstrip('/') in {x.rstrip('/') for x in ()}:
        pass
    # tenta variacoes de barra final
    cand = {n, n + '/', n.rstrip('/')}
    for c in cand:
        if c in live:
            return c
    return None

live_rstrip = {x.rstrip('/'): x for x in live}
def url_ok2(u):
    n = norm(u)
    return live_rstrip.get(n.rstrip('/'))

STOP = set('de da do das dos para com que uma uns umas por pelo pela pelos pelas ao aos as os a e em no na nos nas se como mais mas ou quando muito ja so seu sua seus suas este esta isso esse essa aquele ser sao foi tambem entre sobre depois antes onde quer faz fazer pode podem deve devem voce ele ela eles elas lhe meu minha nosso nossa vosso teu tua lhe lhes nem tao tal quais qual quem cujo cuja serao era eram fui nosso pelo pela isto aquilo la ca ai sim nao'.split())

def tokens(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return [t for t in re.split(r'[^a-z0-9]+', s) if len(t) >= 4 and t not in STOP]

def parse_md(path):
    txt = open(path, encoding='utf-8').read()
    fm = {}
    body = txt
    if txt.startswith('---'):
        end = txt.find('\n---', 3)
        if end > 0:
            raw = txt[3:end]
            body = txt[end + 4:]
            cur = None
            for line in raw.splitlines():
                m = re.match(r'^([a-zA-Z_]+):\s*(.*)$', line)
                if m:
                    cur = m.group(1)
                    fm[cur] = m.group(2).strip().strip('"').strip("'")
                elif cur and line.strip().startswith('- '):
                    fm.setdefault(cur + '_list', []).append(line.strip()[2:].strip())
    return fm, body

LINK_RE = re.compile(r'\[([^\]]*)\]\(([^)\s]+)\)')
BARE_RE = re.compile(r'https?://vitrinecity\.com[^\s)\]]*')

def body_links(body):
    urls = [m.group(2) for m in LINK_RE.finditer(body)]
    urls += [m.group(0) for m in BARE_RE.finditer(body)]
    intern = []
    for u in urls:
        if 'vitrinecity.com' in u or u.startswith('/'):
            intern.append(u)
    return intern

def word_count(body):
    t = LINK_RE.sub(lambda m: m.group(1), body)
    t = re.sub(r'[#>*`\-]', ' ', t)
    return len(t.split())

def first_para(body):
    # primeiro bloco de texto apos o H1
    lines = body.splitlines()
    buf = []
    seen_h1 = False
    for ln in lines:
        s = ln.strip()
        if s.startswith('# '):
            seen_h1 = True
            continue
        if not seen_h1:
            continue
        if s.startswith('#'):
            if buf:
                break
            continue
        if not s:
            if buf:
                break
            continue
        if s.startswith('- ') or s.startswith('* ') or re.match(r'^\d+\.', s):
            if buf:
                break
            continue
        buf.append(s)
    return ' '.join(buf)

def qc(path, slug, url, title, meta, origem):
    fm, body = parse_md(path)
    motivos = []
    full = open(path, encoding='utf-8').read()
    if '[SEM DADO]' in full or '[SEM ' in full or 'XXXX' in full or 'Lorem ipsum' in full:
        motivos.append('placeholder/[SEM DADO]')
    wc = word_count(body)
    if wc < 800:
        motivos.append(f'palavras {wc} < 800')
    if not title:
        motivos.append('sem titulo')
    if not meta:
        motivos.append('sem meta_description')
    if title and slug:
        st = set(tokens(slug))
        tt = set(tokens(title))
        if st and len(st & tt) / len(st) < 0.5:
            motivos.append(f'titulo x slug overlap {len(st & tt)}/{len(st)}')
    # links internos validos contra o sitemap ao vivo
    raw_links = body_links(body)
    valid = {}
    for u in raw_links:
        ok = url_ok2(u)
        if ok:
            valid[ok] = True
    nlinks = len(valid)
    # resgate: links sugeridos no frontmatter
    rescue = 0
    if nlinks < 10:
        sug = fm.get('links_internos_sugeridos_list', []) or []
        sug_txt = fm.get('links_internos_sugeridos', '')
        sug += re.findall(r'https?://vitrinecity\.com[^\s,\]]+|/[a-z0-9\-/]+\.html', sug_txt)
        for u in sug:
            ok = url_ok2(u)
            if ok and ok not in valid:
                valid[ok] = True
                rescue += 1
        nlinks = len(valid)
    if nlinks < 10:
        motivos.append(f'links internos validos {nlinks} < 10')
    # resposta direta no 1o paragrafo
    fp = first_para(body)
    fpw = len(fp.split())
    fpt = set(tokens(fp))
    stt = set(tokens(slug)) | set(tokens(title or ''))
    rd = fpw >= 25 and len(fpt & stt) >= 2
    if not rd:
        motivos.append(f'1o paragrafo sem resposta direta (palavras={fpw}, overlap={len(fpt & stt)})')
    return {
        'origem': origem, 'path': path, 'slug': slug, 'url': url,
        'title': title, 'meta': meta, 'palavras': wc, 'links_validos': nlinks,
        'links_resgate_fm': rescue, 'rd': rd,
        'aprovado': not motivos, 'motivos': motivos,
    }

resultados = []
vistos_url = {}

# ---------- R1-R3 ----------
for lote in ['lote-r1-fe', 'lote-r2-fe', 'lote-r3-fe']:
    d = os.path.join(RADAR, lote)
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.md') or 'relatorio' in fn:
            continue
        path = os.path.join(d, fn)
        fm, _ = parse_md(path)
        slug = fm.get('slug') or fn[:-3]
        url = f'{SITE}/fe/{slug}.html'
        if url in vistos_url:
            resultados.append({'origem': lote, 'path': path, 'slug': slug, 'url': url,
                               'aprovado': False, 'motivos': [f'duplicado interno (ja em {vistos_url[url]})']})
            continue
        vistos_url[url] = lote
        r = qc(path, slug, url, fm.get('title', ''), fm.get('meta_description', ''), lote)
        resultados.append(r)

# ---------- varredura (livres sem similaridade, fora diretorio) ----------
rows = []
for line in open(os.path.join(API, 'QC-VARREDURA-LOTES-3-31.md'), encoding='utf-8'):
    m = re.match(r'\| (\d+) \| (deepseek|openai) \| ([^|]+) \| ([^|]+) \| (\d+) \| (\d+) \| ([^|]+) \| ([^|]*) \|', line)
    if m:
        rows.append(m.groups())
for lote, api_, slug, cluster, pal, links, rd_, sim in rows:
    slug = slug.strip(); cluster = cluster.strip()
    if sim.strip():
        continue  # marcado com similaridade >=0,5: fora desta rodada
    if cluster == 'diretorio':
        resultados.append({'origem': f'varredura-lote{lote}-{api_}', 'slug': slug, 'cluster': cluster,
                           'aprovado': False, 'motivos': ['cluster diretorio fora desta rodada (template local proprio + [SEM DADO] de dado local nao coletado)']})
        continue
    path = os.path.join(API, f'{api_}-lote-grande-{lote}', slug + '.md')
    if not os.path.exists(path):
        resultados.append({'origem': f'varredura-lote{lote}-{api_}', 'slug': slug, 'aprovado': False,
                           'motivos': [f'arquivo nao encontrado: {path}']})
        continue
    fm, _ = parse_md(path)
    url = fm.get('url', '')
    if not url:
        resultados.append({'origem': f'varredura-lote{lote}-{api_}', 'slug': slug, 'aprovado': False,
                           'motivos': ['frontmatter sem url']})
        continue
    if url in vistos_url:
        resultados.append({'origem': f'varredura-lote{lote}-{api_}', 'path': path, 'slug': slug, 'url': url,
                           'aprovado': False, 'motivos': [f'duplicado interno (ja em {vistos_url[url]})']})
        continue
    vistos_url[url] = f'varredura-lote{lote}'
    titulo = fm.get('titulo', '')
    titulo = re.sub(r'\s*\|\s*Vitrine City\s*$', '', titulo)
    r = qc(path, slug, url, titulo, fm.get('meta_description', ''), f'varredura-lote{lote}-{api_}')
    r['cluster'] = cluster
    resultados.append(r)

aprov = [r for r in resultados if r.get('aprovado')]
reprov = [r for r in resultados if not r.get('aprovado')]
print('total avaliados:', len(resultados))
print('aprovados QC:', len(aprov))
print('reprovados/fora:', len(reprov))
print('motivos:', Counter(m for r in reprov for m in r.get('motivos', [])))
json.dump({'live_urls': len(live), 'resultados': resultados},
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('salvo em', OUT)
