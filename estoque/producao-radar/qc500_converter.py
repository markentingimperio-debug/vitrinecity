#!/usr/bin/env python3
"""Converte os 480 selecionados (qc500_selecao.json) pra HTML no padrao das
paginas existentes e stage em perfis-piloto/stage-auto/app/public/.
Saida: qc500_manifest.json (arquivos + urls por lote de push)."""
import os, re, json, html, urllib.request
from collections import defaultdict

BASE = os.path.expanduser('~/workspace/vitrinecity-publish-work')
RADAR = os.path.join(BASE, 'producao-radar')
CLONE_PUB = os.path.join(BASE, 'vitrinecity-git', 'app', 'public')
STAGE = os.path.join(BASE, 'perfis-piloto', 'stage-auto', 'app', 'public')
SITE = 'https://vitrinecity.com'
HOJE = '2027-01-01'
HOJE_BR = '01/01/2027'

sel_data = json.load(open(os.path.join(RADAR, 'qc500_selecao.json'), encoding='utf-8'))
sel = sel_data['selecionados']
titulos = sel_data['titulos_links']

def norm(u):
    u = u.strip()
    if u.startswith('/'):
        u = SITE + u
    return u.split('#')[0].split('?')[0].replace('http://', 'https://').rstrip('/')

live_norm = set()
for sm in ['sitemap.xml', 'sitemap-f4-l001.xml', 'sitemap-f4-anapolis-goiania-achadinhos.xml']:
    req = urllib.request.Request(f'{SITE}/{sm}', headers={'User-Agent': 'Mozilla/5.0'})
    live_norm.update(norm(x) for x in re.findall(r'<loc>([^<]+)</loc>', urllib.request.urlopen(req, timeout=60).read().decode()))
sel_norm = {norm(s['url']) for s in sel}
validos = live_norm | sel_norm

def rel(u):
    n = norm(u)
    return n[len(SITE):] + ('' if n.endswith('.html') or n == SITE else '')

# ---------- colher template de uma pagina doadora ----------
donor = open(os.path.join(CLONE_PUB, 'fe', 'a-esperanca-em-tempos-dificeis.html'), encoding='utf-8').read()
STYLE = re.search(r'<style>(.*?)</style>', donor, re.S).group(1)

NOMES = {'fe': 'Fé e devoções', 'oracoes': 'Orações', 'receitas': 'Receitas'}

def donor_da_secao(seg):
    d = os.path.join(CLONE_PUB, seg)
    if not os.path.isdir(d):
        return None
    melhor = None
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.html') and fn != 'index.html':
            h = open(os.path.join(d, fn), encoding='utf-8', errors='replace').read()
            if '<header>' in h and 'class="kicker"' in h:
                return h
            if melhor is None:
                melhor = h
    return melhor

secoes = {}
for s in sel:
    seg = s['secao']
    if seg in secoes:
        continue
    dh = donor_da_secao(seg)
    info = {'nome': seg.replace('-', ' ').title(), 'header': None, 'footer_mais': None, 'og': '', 'cards': []}
    if dh:
        mh = re.search(r'<header>.*?</header>', dh, re.S)
        if mh: info['header'] = mh.group(0)
        mk = re.search(r'<span class="kicker">([^<]+)</span>', dh)
        if mk and mk.group(1) not in ('Seção', 'Secao'):
            info['nome'] = mk.group(1)
    if seg in NOMES:
        info['nome'] = NOMES[seg]
        mo = re.search(r'property="og:image" content="([^"]+)"', dh)
        if mo: info['og'] = mo.group(1)
    # cards relacionados: paginas da secao no clone
    d = os.path.join(CLONE_PUB, seg)
    cards = []
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.html') or fn == 'index.html': continue
            h = open(os.path.join(d, fn), encoding='utf-8', errors='replace').read(6000)
            mt = re.search(r'<title>([^<]+)</title>', h)
            mi = re.search(r'property="og:image" content="([^"]+)"', h)
            if mt and mi and norm(f'{SITE}/{seg}/{fn}') in live_norm:
                cards.append({'href': f'/{seg}/{fn}', 'img': mi.group(1),
                              'titulo': re.sub(r'\s*\|\s*Vitrine City\s*$', '', mt.group(1)).strip()})
            if len(cards) >= 12: break
    info['cards'] = cards
    secoes[seg] = info
    print('secao', seg, '->', info['nome'], '| cards:', len(cards), '| header:', bool(info['header']))

HEADER_PADRAO = re.search(r'<header>.*?</header>', donor, re.S).group(0)

# ---------- markdown -> html ----------
LINK_RE = re.compile(r'\[([^\]]*)\]\(([^)\s]+)\)')

def inline(txt, validos):
    txt = html.escape(txt, quote=False)
    def rep_link(m):
        rotulo, url = m.group(1), m.group(2)
        rotulo = rotulo.replace('**', '')
        if 'vitrinecity.com' in url or url.startswith('/'):
            if norm(url) in validos:
                return f'<a href="{rel(url)}">{rotulo}</a>'
            return rotulo  # link morto: poda, mantem o texto
        return f'<a href="{html.escape(url, quote=True)}" rel="noopener">{rotulo}</a>'
    txt = LINK_RE.sub(rep_link, txt)
    txt = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', txt)
    txt = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', txt)
    txt = re.sub(r'`([^`]+)`', r'<code>\1</code>', txt)
    return txt

def md_para_html(body, validos):
    # junta URLs de link partidas em duas linhas no MD original
    body = re.sub(r'(\]\([^)\s]{0,200})\n[ \t]*', r'\1', body)
    # poda fragmentos de link quebrados (URL truncada na fonte, sem fechar parenteses)
    body = re.sub(r'\[([^\]]*)\]\([^)\n]{0,300}(?=\n\s*\n|\n#|$)', r'\1', body)
    # remove frontmatter residual e o H1 (titulo vem do frontmatter)
    lines = body.splitlines()
    out, i = [], 0
    blocos = []
    buf = []
    for ln in lines:
        if ln.strip() == '':
            if buf: blocos.append(buf); buf = []
        else:
            buf.append(ln)
    if buf: blocos.append(buf)
    primeiro_h1_pulado = False
    for b in blocos:
        primeira = b[0].strip()
        if primeira.startswith('# ') and not primeiro_h1_pulado:
            primeiro_h1_pulado = True
            continue
        if re.match(r'^#{2,4}\s', primeira):
            nivel = len(primeira) - len(primeira.lstrip('#'))
            tag = {2: 'h2', 3: 'h3', 4: 'h3'}[min(nivel, 4)]
            texto = ' '.join(x.strip().lstrip('#').strip() for x in b)
            out.append(f'<{tag}>{inline(texto, validos)}</{tag}>')
            continue
        if primeira.startswith('|') and len(b) >= 2:
            linhas = [x.strip() for x in b if x.strip().startswith('|')]
            def celulas(l):
                return [c.strip() for c in l.strip().strip('|').split('|')]
            cab = celulas(linhas[0])
            corpo = [celulas(l) for l in linhas[1:] if not re.match(r'^\|[\s:\-\|]+$', l.strip())]
            th = ''.join(f'<th>{inline(c, validos)}</th>' for c in cab)
            trs = ''.join('<tr>' + ''.join(f'<td>{inline(c, validos)}</td>' for c in r) + '</tr>' for r in corpo)
            out.append(f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>')
            continue
        if re.match(r'^(-{3,}|\*{3,})$', primeira):
            continue
        if all(re.match(r'^\s*([-*]|\d+[.)])\s+', x) for x in b if x.strip()):
            ordenada = bool(re.match(r'^\s*\d+[.)]\s+', primeira))
            tag = 'ol' if ordenada else 'ul'
            itens = []
            for x in b:
                m = re.match(r'^\s*(?:[-*]|\d+[.)])\s+(.*)$', x)
                if m: itens.append(m.group(1))
                elif itens: itens[-1] += ' ' + x.strip()
            lis = ''.join(f'<li>{inline(it, validos)}</li>' for it in itens)
            out.append(f'<{tag}>{lis}</{tag}>')
            continue
        if primeira.startswith('>'):
            texto = ' '.join(x.strip().lstrip('>').strip() for x in b)
            out.append(f'<blockquote>{inline(texto, validos)}</blockquote>')
            continue
        texto = ' '.join(x.strip() for x in b)
        out.append(f'<p>{inline(texto, validos)}</p>')
    return out

def parse_body(path):
    txt = open(path, encoding='utf-8').read()
    if txt.startswith('---'):
        end = txt.find('\n---', 3)
        if end > 0:
            return txt[end + 4:]
    return txt

FONTES_FE = ('<aside class="editorial-sources" aria-label="Fontes e revisão editorial"><strong>Fontes e revisão editorial:</strong> '
             'Textos bíblicos de domínio público (tradução João Ferreira de Almeida, 1911) e tradições cristãs revisados pela Equipe Editorial Vitrine City. '
             'Conteúdo informativo e devocional.</aside>')
FONTES_GERAL = ('<aside class="editorial-sources" aria-label="Fontes e revisão editorial"><strong>Fontes e revisão editorial:</strong> '
                'Conteúdo informativo revisado pela Equipe Editorial Vitrine City, a partir de fontes públicas e da experiência prática da equipe. '
                'Sem promessas de resultado.</aside>')

manifest = []
for s in sel:
    seg = s['secao']; info = secoes[seg]
    titulo = s['title']; meta = s['meta']; url = s['url']
    caminho_rel = url[len(SITE) + 1:]  # ex: fe/slug.html
    blocos = md_para_html(parse_body(s['path']), validos)
    # bloco Leia tambem: antes da secao de Perguntas, senao no fim do artigo
    leia_itens = ''.join(f'<li><a href="{rel(u)}">{html.escape(titulos.get(u, u))}</a></li>' for u in s['links_leia'])
    if not leia_itens:
        amostra = s['links_corpo'][:4]
        leia_itens = ''.join(f'<li><a href="{rel(u)}">{html.escape(titulos.get(u, u))}</a></li>' for u in amostra)
    leia = (f'<nav class="body-links" aria-label="Leia também em {html.escape(info["nome"])}"><h2>Leia também em {html.escape(info["nome"])}</h2>'
            f'<ul>{leia_itens}</ul><p class="sec-link">Veja todos os conteúdos em <a href="/{seg}/">{html.escape(info["nome"])}</a>.</p></nav>')
    idx_perg = next((i for i, b in enumerate(blocos) if b.startswith('<h2>') and 'pergunta' in b.lower()), None)
    if idx_perg is not None:
        blocos.insert(idx_perg, leia)
    else:
        blocos.append(leia)
    corpo = '\n'.join(blocos)
    fontes = FONTES_FE if seg in ('fe', 'oracoes') else FONTES_GERAL
    cards = [c for c in info['cards'] if c['href'] != '/' + caminho_rel][:6]
    grid = ''.join(f'<a class="rel-card" href="{c["href"]}"><img src="{c["img"]}" alt="" loading="lazy" width="400" height="260" decoding="async"><b>{html.escape(c["titulo"])}</b></a>' for c in cards)
    related = f'<section class="related"><h2>Mais de {html.escape(info["nome"])}</h2><div class="grid">{grid}</div></section>' if cards else ''
    header = info['header'] or HEADER_PADRAO
    ld = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'Article', 'headline': titulo, 'description': meta, 'url': url, 'inLanguage': 'pt-BR',
             'mainEntityOfPage': url,
             'author': {'@type': 'Organization', 'name': 'Equipe Editorial Vitrine City', 'url': SITE + '/'},
             'publisher': {'@type': 'Organization', 'name': 'Vitrine City', 'url': SITE + '/',
                           'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/vitrinecity-logo.png'}},
             'datePublished': HOJE, 'dateModified': HOJE},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Vitrine City', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': info['nome'], 'item': f'{SITE}/{seg}/'},
                {'@type': 'ListItem', 'position': 3, 'name': titulo, 'item': url}]}]}
    og_img = info['og']
    pagina = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titulo)} | Vitrine City</title><meta name="description" content="{html.escape(meta, quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{html.escape(titulo, quote=True)} | Vitrine City"><meta property="og:description" content="{html.escape(meta, quote=True)}"><meta property="og:url" content="{url}">{f'<meta property="og:image" content="{og_img}">' if og_img else ''}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><style>{STYLE}</style></head>
<body>{header}
<main><nav class="crumbs"><a href="/">Início</a> › <a href="/{seg}/">{html.escape(info['nome'])}</a> › {html.escape(titulo)}</nav>
<span class="kicker">{html.escape(info['nome'])}</span><h1>{html.escape(titulo)}</h1>
<p class="editorial-meta">Por <strong>Equipe Editorial Vitrine City</strong> · Atualizado em <time datetime="{HOJE}">{HOJE_BR}</time> · Seção: <a href="/{seg}/">{html.escape(info['nome'])}</a></p>
<article class="card">
{corpo}
{fontes}
</article>{related}
</main><footer><div class="inner"><p><a href="/">Vitrine City</a> · <a href="/loja">Ver lojas</a> · <a href="/{seg}/">Mais de {html.escape(info['nome'])}</a></p><p>© 2027 Vitrine City — conteúdo informativo, sem promessas de resultado.</p></div></footer></body></html>
'''
    destino = os.path.join(STAGE, caminho_rel)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, 'w', encoding='utf-8').write(pagina)
    manifest.append({'arquivo': 'app/public/' + caminho_rel, 'url': url, 'slug': s['slug'], 'origem': s['origem']})

json.dump(manifest, open(os.path.join(RADAR, 'qc500_manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('paginas geradas:', len(manifest))
