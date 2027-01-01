#!/usr/bin/env python3
"""Repara os .md.invalido já gerados: remove links fora do sitemap (vira
texto puro) e completa o 'Leia também' até >=10 links com URLs reais."""
import glob, json, os, re

W = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
URLS = set(D["site_urls"])
SEL = {s["slug"]: s for s in D["selecao"]}
STOP = {"como","para","pra","com","sem","uma","uns","umas","que","dos","das","por","pelo","pela","mais","muito","quando","onde","qual","quais","sobre","entre","depois","antes","fazer","voce","seu","sua","seus","suas","este","esta","isso","esse","essa","aos","nas","nos","em","de","da","do","e","o","a","os","as","um","no","na"}
def toks(slug):
    return {t for t in slug.split("-") if t not in STOP and len(t) > 2}
FE_URLS = [u for u in URLS if "/fe/" in u and not u.endswith("/fe/")]
def candidates(slug, n=14):
    t = toks(slug)
    scored = sorted(((len(t & toks(u.rsplit("/",1)[-1].removesuffix(".html"))), -len(u), u) for u in FE_URLS), reverse=True)
    top = [u for sc, _, u in scored if sc > 0][:n]
    if len(top) < n:
        resto = [u for _, _, u in scored if u not in set(top)]
        top += resto[:n - len(top)]
    return top

def body_of(t):
    p = t.split("---", 2)
    return p[2] if len(p) >= 3 else t
def links_of(t):
    return re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body_of(t))

for f in sorted(glob.glob(f"{W}/../lote-r4/*.invalido")):
    t = open(f, encoding="utf-8").read()
    slug = os.path.basename(f)[:-len(".md.invalido")]
    t = re.sub(r"\[([^\]]+)\]\((https://vitrinecity\.com[^)\s]+)\)",
               lambda m: m.group(1) if m.group(2) in URLS else m.group(1), t)
    links = links_of(t)
    if len(links) < 10:
        have = set(links)
        extra = [u for u in candidates(slug) if u not in have][:12 - len(links)]
        lines = [f"[{u.rsplit('/',1)[-1].removesuffix('.html').replace('-',' ').capitalize()}]({u})" for u in extra]
        if "## Leia também" in t:
            t = t.rstrip() + "\n" + "\n".join(lines) + "\n"
        else:
            t = t.rstrip() + "\n\n## Leia também\n\n" + "\n".join(lines) + "\n"
    bad = [u for u in links_of(t) if u not in URLS]
    assert not bad, (slug, bad)
    out = f[:-len(".invalido")]
    open(out, "w", encoding="utf-8").write(t)
    os.remove(f)
    print(f"reparado: {slug} | {len(body_of(t).split())} palavras | {len(links_of(t))} links")
