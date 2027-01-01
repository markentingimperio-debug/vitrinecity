#!/usr/bin/env python3
"""Lotes R2/R3 do Radar — geração via DeepSeek + OpenAI (prompt v2 adaptado
pra página NOVA, formato do lote R1). Retomável: pula arquivos já válidos.
(Recriado após limpeza do /tmp em 01/01, com retry da chamada principal.)"""
import json, os, re, subprocess, sys, threading, unicodedata
import concurrent.futures

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r4r6"
OUTBASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
DS_CHAT = f"{HOME}/workspace/custom-connectors/custom.deploy/bin/chat.py"
OA_CHAT = f"{HOME}/workspace/custom-connectors/custom.openai/bin/chat.py"
DS_MODEL = "deepseek-ai/deepseek-v4.1-flash-1214"
OA_MODEL = "gpt-4.1"
lock = threading.Lock()
log = open(f"{W}/gen.log", "a", encoding="utf-8")

def say(m):
    with lock:
        print(m, flush=True); log.write(m + "\n"); log.flush()

D = json.load(open(f"{W}/selecao.json", encoding="utf-8"))
SEL, PULADOS, URLS = D["selecao"], D["pulados"], set(D["site_urls"])

LOTES = {"R4": SEL[:50], "R5": SEL[50:100], "R6": SEL[100:]}
for lote, items in LOTES.items():
    for i, s in enumerate(items):
        s["lote"] = lote
        s["api"] = "DeepSeek" if i < 25 else "OpenAI"
        s["dir"] = f"{OUTBASE}/lote-{lote.lower()}"
        os.makedirs(s["dir"], exist_ok=True)

STOP = {"como","para","pra","com","sem","uma","uns","umas","que","dos","das","por","pelo","pela","mais","muito","quando","onde","qual","quais","sobre","entre","depois","antes","fazer","voce","seu","sua","seus","suas","este","esta","isso","esse","essa","aos","nas","nos","em","de","da","do","e","o","a","os","as","um","no","na"}
def toks(slug):
    return {t for t in slug.split("-") if t not in STOP and len(t) > 2}

FE_URLS = [u for u in URLS if "/fe/" in u and not u.endswith("/fe/")]
def candidates(slug, n=14):
    t = toks(slug)
    scored = []
    for u in FE_URLS:
        cs = u.rsplit("/", 1)[-1].removesuffix(".html")
        scored.append((len(t & toks(cs)), -len(cs), u))
    scored.sort(reverse=True)
    top = [u for sc, _, u in scored if sc > 0][:n]
    if len(top) < n:  # completa com as próximas melhores mesmo sem sobreposição
        resto = [u for _, _, u in scored if u not in set(top)]
        top += resto[:n - len(top)]
    return top

def siblings(item):
    items = LOTES[item["lote"]]
    i = items.index(item)
    return [items[(i + k) % 50]["termo"] for k in (1, 2, 3, 4)]

PROMPT = """Escreva em português brasileiro simples e acolhedor (público 45+, linguagem do dia a dia, frases curtas) o texto completo de uma página NOVA do site Vitrine City, seção de fé.

BUSCA REAL QUE A PÁGINA RESPONDE (foi assim que as pessoas pesquisaram no Google): "{termo}"
SLUG DA PÁGINA: {slug}
CLUSTER: {cluster}

FORMATO DE SAÍDA (exatamente assim, sem nenhum comentário fora do texto):

---
title: "<título claro e atrativo nascido da frase da busca, com a primeira letra maiúscula>"
meta_description: "<resumo honesto da página em até 160 caracteres, entre aspas>"
slug: {slug}
cluster: "{cluster}"
api: {api}
---

# <o mesmo título, sem aspas>

<corpo da página em Markdown, com seções ## quando ajudar>

EXTENSÃO: corpo entre 1.000 e 1.350 palavras (conteúdo de verdade, específico do tema — nada de encheção repetida).

RESPOSTA DIRETA (obrigatório): o PRIMEIRO parágrafo do corpo é a acolhida — 2 a 3 frases curtas conversando com quem vive essa situação ou fez essa busca, dizendo o sentido do tema; o aprofundamento (e a oração completa, quando o tema pedir) vem logo em seguida.

ORIENTAÇÃO DO TEMA: página de fé católica acolhedora: introdução que conversa com o leitor, o conteúdo central fiel à tradição da Igreja (significado, o que a Bíblia diz, como rezar/praticar), oração ORIGINAL escrita por você quando o tema pedir (nunca copie letra de música nem texto protegido — se a busca citar uma canção conhecida, escreva uma reflexão/mensagem sobre o tema, sem reproduzir a letra), como viver isso no dia a dia, e fechamento curto. Se citar a Bíblia, use a tradução Almeida Revista e Corrigida 1911.

PERGUNTAS RELACIONADAS (obrigatório): perto do fim, inclua a seção "## Perguntas que as pessoas também fazem" com 4 perguntas nascidas destas buscas reais do mesmo cluster, cada uma com resposta curta de 2 a 4 frases:
{perguntas}

LINKS INTERNOS CONTEXTUAIS (obrigatório — estilo Wikipédia): NÃO deixe os links só pro fim. Dentro do corpo, quando o texto mencionar um assunto vizinho, transforme a menção em link na hora, com âncora natural e variada (nunca "clique aqui"). Total na página: entre 10 e 15 links internos, SOMENTE destas URLs reais:
{links}
No fim do corpo, mantenha a seção "## Leia também" com 3 ou 4 links dessa mesma lista (podem repetir os mais importantes do corpo).
NUNCA invente link fora da lista. Se um assunto vizinho não estiver na lista, mencione sem link.

REGRAS INEGOCIÁVEIS DE FÉ: NUNCA prometa milagre, cura, prosperidade, emprego ou qualquer resultado garantido — a oração é confiança em Deus, não fórmula mágica nem amuleto. NUNCA peça dinheiro, doação ou oferta. Tom respeitoso, acolhedor e honesto.
REGRAS GERAIS INEGOCIÁVEIS: ZERO dado inventado (nada de telefone, endereço, preço, data, estatística ou nome próprio que não seja conhecimento bíblico/geral consolidado). NUNCA escreva [SEM DADO] nem qualquer marcador de posição. Nada de sensacionalismo. Entregue só o texto da página."""

EXP = """Abaixo está o rascunho de uma página de fé do site Vitrine City. Ele ficou curto. Expanda o CORPO para ficar entre 1.050 e 1.350 palavras, mantendo EXATAMENTE o mesmo frontmatter, o mesmo título e a mesma estrutura de seções, acrescentando conteúdo útil e específico do tema: mais explicação bíblica, exemplos do dia a dia, como praticar/rezar, erros comuns de entendimento e o fechamento. Mantenha entre 10 e 15 links internos no total, SOMENTE das URLs que já estão no rascunho ou desta lista de URLs reais: {links}. REGRAS: nunca prometa milagre/cura/resultado garantido, nunca peça dinheiro, nunca copie letra de música, zero dado inventado, nunca escreva [SEM DADO]. Devolva SÓ o texto completo final, sem nenhum comentário fora do texto.

RASCUNHO:
{draft}"""

def call_api(api, prompt_file):
    # SEM --max-tokens: no DeepSeek o teto era consumido inteiro pelo
    # raciocínio (reasoning_tokens) e o conteúdo voltava vazio (visto no
    # item 183: 6000/6000 reasoning, 0 palavras). Sem teto, volta completo.
    if api == "DeepSeek":
        cmd = ["python3", DS_CHAT, prompt_file, "--model", DS_MODEL]
    else:
        cmd = ["python3", OA_CHAT, prompt_file, "--model", OA_MODEL]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        raise RuntimeError(f"rc={r.returncode} err={r.stderr[-300:]}")
    return r.stdout

def clean(t):
    t = t.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-z]*\n", "", t); t = re.sub(r"\n```$", "", t)
    i = t.find("---")
    if i > 0: t = t[i:]
    return t.strip() + "\n"

def body_of(t):
    parts = t.split("---", 2)
    return parts[2] if len(parts) >= 3 else t

def links_of(t):
    return re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", body_of(t))

def validate(t, item):
    if not t.startswith("---"): return "sem frontmatter"
    if f"slug: {item['slug']}" not in t: return "slug divergente"
    if "[SEM DADO]" in t: return "contem [SEM DADO]"
    bad = [u for u in links_of(t) if u not in URLS]
    if bad: return f"link fora do sitemap: {bad[0]}"
    return None

def fix_frontmatter(t, item):
    parts = t.split("---", 2)
    if len(parts) < 3: return t
    fm, body = parts[1], parts[2]
    def get(k):
        m = re.search(rf"^{k}:\s*(.+)$", fm, re.M)
        return m.group(1).strip().strip('"') if m else ""
    title = get("title") or item["termo"].capitalize()
    meta = get("meta_description")
    if not meta or len(meta) > 200:
        meta = (title + ": entenda o significado, o que a Bíblia diz e como viver essa fé no dia a dia, com oração e perguntas frequentes.")[:160]
    newfm = (f'\ntitle: "{title}"\nmeta_description: "{meta}"\n'
             f'slug: {item["slug"]}\ncluster: "{item["cluster"]}"\napi: {item["api"]}\n')
    return "---" + newfm + "---" + body

def strip_bad_links(t):
    """Determinístico: link cuja URL não está no sitemap vira texto puro
    (mantém a âncora, remove o link). Garante 0 link morto sem regenerar."""
    def rep(m):
        return m.group(1) if m.group(2) in URLS else m.group(1)
    return re.sub(r"\[([^\]]+)\]\((https://vitrinecity\.com[^)\s]+)\)", rep, t)

def repair_links(t, item, cands):
    body = body_of(t)
    links = links_of(t)
    if len(links) > 15 and "## Leia também" in t:
        head, _, tail = t.partition("## Leia também")
        lines = tail.split("\n")
        total, removed, i = len(links), 0, len(lines) - 1
        while total > 15 and i >= 0:
            if re.match(r"\s*[-*]?\s*\[.+\]\(https://vitrinecity\.com[^)]+\)\s*$", lines[i]):
                total -= len(re.findall(r"\((https://vitrinecity\.com[^)\s]+)\)", lines[i]))
                lines[i] = ""; removed += 1
            i -= 1
        t = re.sub(r"\n{3,}", "\n\n", head + "## Leia também" + "\n".join(lines))
        return t, f"-{removed} links do Leia também" if removed else ""
    if len(links) < 10:
        have = set(links)
        extra = [u for u in cands if u not in have][:12 - len(links)]
        if extra:
            lines = []
            for u in extra:
                anchor = u.rsplit("/", 1)[-1].removesuffix(".html").replace("-", " ").capitalize()
                lines.append(f"[{anchor}]({u})")
            if "## Leia também" in t:
                t = t.rstrip() + "\n" + "\n".join(lines) + "\n"
            else:
                t = t.rstrip() + "\n\n## Leia também\n\n" + "\n".join(lines) + "\n"
            return t, f"+{len(extra)} links no Leia também"
    return t, ""

def process(item):
    slug, api = item["slug"], item["api"]
    out = f"{item['dir']}/{slug}.md"
    cands = candidates(slug)
    links_txt = "\n".join(f"- {u}" for u in cands)
    pergs = "\n".join(f"- {s}" for s in siblings(item))
    stats = {"slug": slug, "lote": item["lote"], "api": api, "ordem": item["ordem"]}
    if os.path.exists(out):
        t = open(out, encoding="utf-8").read()
        if validate(t, item) is None and len(body_of(t).split()) >= 850:
            stats.update(palavras=len(body_of(t).split()), links=len(links_of(t)), status="ja existia valido")
            say(f"[skip] {slug}"); return stats
    pf = f"{W}/prompts/{item['lote']}-{item['ordem']:03d}-{slug}.txt"
    os.makedirs(f"{W}/prompts", exist_ok=True)
    open(pf, "w", encoding="utf-8").write(PROMPT.format(
        termo=item["termo"], slug=slug, cluster=item["cluster"], api=api,
        perguntas=pergs, links=links_txt))
    txt, err = None, None
    for tent in range(3):
        try:
            raw = clean(call_api(api, pf))
        except Exception as e:
            err = str(e); say(f"[retry {tent+1}] {slug}: {err[:120]}"); continue
        if len(body_of(raw).split()) >= 600:
            txt = raw; break
        err = f"saida curta ({len(body_of(raw).split())} palavras)"
        say(f"[retry {tent+1}] {slug}: {err}")
    if txt is None:
        stats.update(status=f"FALHA API: {err}", palavras=0, links=0); return stats
    txt = fix_frontmatter(txt, item)
    for rodada in range(2):
        w = len(body_of(txt).split())
        if w >= 900: break
        ef = f"{W}/prompts/exp-{item['lote']}-{item['ordem']:03d}.txt"
        open(ef, "w", encoding="utf-8").write(EXP.format(links=links_txt, draft=txt))
        try:
            novo = fix_frontmatter(clean(call_api(api, ef)), item)
            if len(body_of(novo).split()) > w: txt = novo
        except Exception as e:
            say(f"[exp falhou] {slug}: {str(e)[:100]}"); break
    txt = strip_bad_links(txt)
    prob = validate(txt, item)
    if prob:
        stats.update(status=f"INVALIDO: {prob}", palavras=len(body_of(txt).split()), links=len(links_of(txt)))
        open(out + ".invalido", "w", encoding="utf-8").write(txt); return stats
    txt, rep = repair_links(txt, item, cands)
    open(out, "w", encoding="utf-8").write(txt)
    stats.update(palavras=len(body_of(txt).split()), links=len(links_of(txt)),
                 status="ok" + (f" (reparo links: {rep})" if rep else ""))
    say(f"[ok] {item['lote']} {api} {slug}: {stats['palavras']} palavras, {stats['links']} links")
    return stats

if __name__ == "__main__":
    items = LOTES["R4"] + LOTES["R5"] + LOTES["R6"]
    if len(sys.argv) > 1:
        want = {int(x) for x in sys.argv[1:]}
        items = [i for i in items if i["ordem"] in want]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(process, items))
    json.dump({"resultados": results, "pulados": PULADOS},
              open(f"{W}/stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for r in results if r["status"].startswith("ok") or r["status"].startswith("ja"))
    say(f"FIM: {ok}/{len(results)} ok")
