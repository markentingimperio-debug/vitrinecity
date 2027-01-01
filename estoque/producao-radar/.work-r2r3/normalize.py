#!/usr/bin/env python3
"""Normalização final R2/R3: canoniza títulos de seção, insere FAQ onde falta
(via API, só o bloco), cria/completa 'Leia também' e equilibra links 10–15."""
import concurrent.futures, json, os, re, sys

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
OUTBASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
src = open(f"{W}/build_gen.py").read().split('if __name__')[0]
ns = {}
exec(src, ns)
URLS = ns["URLS"]

SEL = ns["SEL"]
termo_by_slug = {s["slug"]: s["termo"] for s in SEL}
EXTRA_TERMOS = {  # substitutos fora da seleção original
 "jejum-de-daniel-o-que-pode-comer": "jejum de daniel o que pode comer",
 "jejum-de-ester-3-dias-como-fazer": "jejum de ester 3 dias como fazer",
 "mensagem-de-deus-quando-estamos-triste": "mensagem de deus quando estamos triste",
 "mensagem-de-deus-repreendendo-todo-mal": "mensagem de deus repreendendo todo mal",
 "milagre-transformacao-da-agua-em-vinho": "milagre transformação da água em vinho",
 "oracao-milagrosa-menino-jesus-de-praga": "oração milagrosa menino jesus de praga",
 "oracao-poderosa-por-um-milagre-urgente": "oração poderosa por um milagre urgente",
 "oracao-forte-nosso-senhor-jesus-cristo": "oração forte nosso senhor jesus cristo",
 "promessa-de-deus-para-vida-sentimental": "promessa de deus para vida sentimental",
}
termo_by_slug.update(EXTRA_TERMOS)
LOT_TERMS = {"R2": [s["termo"] for s in SEL[:50]], "R3": [s["termo"] for s in SEL[50:]]}

FAQ_PROMPT = """Escreva SOMENTE o bloco de perguntas frequentes de uma página de fé católica do site Vitrine City, em Markdown, exatamente neste formato:

## Perguntas que as pessoas também fazem

**<pergunta 1>?**
<resposta curta de 2 a 4 frases>

**<pergunta 2>?**
<resposta curta de 2 a 4 frases>

**<pergunta 3>?**
<resposta curta de 2 a 4 frases>

**<pergunta 4>?**
<resposta curta de 2 a 4 frases>

As 4 perguntas nascem destas buscas reais do mesmo tema/cluster:
{perguntas}

A página é sobre: "{termo}". Regras: português simples e acolhedor (público 45+), fé católica, Bíblia Almeida Revista e Corrigida 1911 quando citar, NUNCA prometa milagre/cura/resultado garantido, nunca peça dinheiro, nenhum link, nenhum comentário fora do bloco."""

def body_of(t):
    p = t.split("---", 2)
    return p[2] if len(p) >= 3 else t

def canon_headings(t):
    t = re.sub(r"^##\s+Leia Também\s*$", "## Leia também", t, flags=re.M)
    t = re.sub(r"^##\s+Perguntas Que as Pessoas Também Fazem\s*$",
               "## Perguntas que as pessoas também fazem", t, flags=re.M)
    return t

def has_faq(t):
    return "perguntas que as pessoas também fazem" in t.lower()

def balance_links(t, slug):
    cands = ns["candidates"](slug)
    def count(x):
        return len(re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body_of(x)))
    n = count(t)
    if n > 15 and "## Leia também" in t:
        head, _, tail = t.partition("## Leia também")
        lines = tail.split("\n")
        i = len(lines) - 1
        while n > 15 and i >= 0:
            if re.match(r"\s*[-*]?\s*\[.+\]\(https://vitrinecity\.com[^)]+\)\s*$", lines[i]):
                n -= len(re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", lines[i]))
                lines[i] = ""
            i -= 1
        t = re.sub(r"\n{3,}", "\n\n", head + "## Leia também" + "\n".join(lines))
        n = count(t)
    if n < 10:
        have = set(re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body_of(t)))
        extra = [u for u in cands if u not in have][:12 - n]
        if extra:
            lines = []
            for u in extra:
                anchor = u.rsplit("/", 1)[-1].removesuffix(".html").replace("-", " ").capitalize()
                lines.append(f"- [{anchor}]({u})")
            if "## Leia também" in t:
                head, _, tail = t.partition("## Leia também")
                t = head + "## Leia também\n" + "\n".join(lines) + "\n" + tail.lstrip("\n")
            else:
                t = t.rstrip() + "\n\n## Leia também\n\n" + "\n".join(lines) + "\n"
    return t

def faq_block(item_slug, api, lote):
    termo = termo_by_slug.get(item_slug, item_slug.replace("-", " "))
    terms = LOT_TERMS[lote]
    base = terms.index(termo) if termo in terms else 0
    pergs = "\n".join(f"- {terms[(base + k) % len(terms)]}" for k in (1, 2, 3, 4))
    pf = f"{W}/prompts/faq-{item_slug}.txt"
    open(pf, "w", encoding="utf-8").write(FAQ_PROMPT.format(perguntas=pergs, termo=termo))
    for tent in range(3):
        try:
            raw = ns["call_api"](api, pf).strip()
        except Exception:
            continue
        raw = re.sub(r"^```[a-z]*\n|```$", "", raw).strip()
        i = raw.find("## Perguntas")
        if i >= 0:
            return raw[i:] + "\n"
    return None

def process(args):
    lote, d, f = args
    slug = f[:-3]
    path = f"{OUTBASE}/{d}/{f}"
    t = open(path, encoding="utf-8").read()
    t = canon_headings(t)
    actions = []
    if not has_faq(t):
        fm = t.split("---", 2)[1]
        api = re.search(r"^api:\s*(.+)$", fm, re.M).group(1).strip()
        bloco = faq_block(slug, api, lote)
        if bloco:
            if "## Leia também" in t:
                head, _, tail = t.partition("## Leia também")
                t = head.rstrip() + "\n\n" + bloco + "\n## Leia também" + tail
            else:
                t = t.rstrip() + "\n\n" + bloco
            actions.append("faq inserido")
        else:
            actions.append("faq FALHOU")
    t2 = balance_links(t, slug)
    if t2 != t: actions.append("links equilibrados")
    t = t2
    if t != open(path, encoding="utf-8").read():
        open(path, "w", encoding="utf-8").write(t)
    n = len(re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body_of(t)))
    return {"slug": slug, "lote": lote, "acoes": actions, "links_final": n}

if __name__ == "__main__":
    jobs = []
    for lote, d in [("R2", "lote-r2-fe"), ("R3", "lote-r3-fe")]:
        for f in sorted(os.listdir(f"{OUTBASE}/{d}")):
            if f.endswith(".md"):
                jobs.append((lote, d, f))
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(process, jobs))
    json.dump(res, open(f"{W}/normalize.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in res:
        if r["acoes"]:
            print(r["lote"], r["slug"], "->", r["acoes"], "| links:", r["links_final"], flush=True)
    print("normalizados:", sum(1 for r in res if r["acoes"]), "de", len(res))
