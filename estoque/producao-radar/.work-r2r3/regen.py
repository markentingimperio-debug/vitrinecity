#!/usr/bin/env python3
"""Regenera os 8 textos com desvio de tema (a API escreveu sobre o tema de um
link candidato ou página genérica). Portão de coerência título/corpo × slug."""
import os, re, sys, unicodedata

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
OUTBASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
src = open(f"{W}/build_gen.py").read().split('if __name__')[0]
ns = {}
exec(src, ns)

ns["PROMPT"] = ns["PROMPT"].replace(
    'BUSCA REAL QUE A PÁGINA RESPONDE (foi assim que as pessoas pesquisaram no Google): "{termo}"',
    'BUSCA REAL QUE A PÁGINA RESPONDE (foi assim que as pessoas pesquisaram no Google): "{termo}"\n\nATENÇÃO MÁXIMA AO TEMA: a página é EXATAMENTE sobre a busca acima ("{termo}"). O título e o primeiro parágrafo precisam conter as palavras centrais dessa busca. NÃO escreva sobre outro assunto: os links listados mais abaixo são só referências de navegação de OUTRAS páginas — nunca transforme o tema de um link no tema desta página, e não escreva uma página genérica sobre fé.')

STOP = {'como','para','pra','com','sem','uma','que','dos','das','por','pelo','pela','mais','quando','sobre','fazer','voce','seu','sua','este','esta','aos','nas','nos','em','de','da','do','e','o','a','os','as','um','no','na','foi','ser'}
def norm(s):
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return {t for t in re.split(r'[^a-z0-9]+', s) if t and t not in STOP and len(t) > 2}

def coherence(path, slug):
    t = open(path, encoding="utf-8").read()
    m = re.search(r'^title:\s*"?(.+?)"?$', t, re.M)
    title = m.group(1) if m else ''
    body = t.split('---', 2)[2] if t.count('---') >= 2 else t
    first = ' '.join(body.split('#', 1)[-1].split('\n\n')[1:3]) if '#' in body else body[:600]
    stoks = norm(slug)
    s_title = len(stoks & norm(title)) / max(1, len(stoks))
    s_first = len(stoks & norm(first)) / max(1, len(stoks))
    return s_title, s_first

ALVOS = [
 ("R2", "fe-do-tamanho-de-um-grao-de-mostarda"),
 ("R2", "mensagem-de-deus-sabe-de-todas-as-coisas"),
 ("R3", "como-orar-segundo-a-vontade-de-deus"),
 ("R3", "deus-revela-o-oculto-e-o-escondido"),
 ("R3", "fe-acreditar-que-tudo-vai-dar-certo"),
 ("R3", "mensagem-de-deus-ja-deu-tudo-certo"),
 ("R3", "mensagem-de-deus-vai-dar-tudo-certo"),
 ("R3", "promessa-de-deus-a-davi-sobre-jesus"),
]
by_slug = {s["slug"]: s for lote in ("R2", "R3") for s in ns["LOTES"][lote]}
EXTRA = {  # substitutos que não estão em LOTES
 "fe-acreditar-que-tudo-vai-dar-certo": ("R3", "DeepSeek"),
}
results = []
for lote, slug in ALVOS:
    item = by_slug.get(slug)
    if item is None:  # fe-acreditar está na seleção R3 (SEL[50:]) — LOTES cobre; fallback improvável
        item = next(s for s in ns["SEL"] if s["slug"] == slug)
        item = dict(item); item["lote"] = lote; item["api"] = "DeepSeek"
        item["dir"] = f"{OUTBASE}/lote-{lote.lower()}-fe"
    path = f"{item['dir']}/{slug}.md"
    ok = False
    for tent in range(3):
        if os.path.exists(path): os.remove(path)
        if os.path.exists(path + ".invalido"): os.remove(path + ".invalido")
        it = dict(item)
        if tent == 2:
            it["api"] = "OpenAI" if item["api"] == "DeepSeek" else "DeepSeek"
        st = ns["process"](it)
        if os.path.exists(path):
            s_t, s_f = coherence(path, slug)
            print(f"[coerência] {slug} tent {tent+1} ({it['api']}): título {s_t:.2f} / abertura {s_f:.2f} | {st['status']}", flush=True)
            if (s_t >= 0.34 or s_f >= 0.5) and st["status"].startswith("ok"):
                results.append({"slug": slug, "api_final": it["api"], "tentativas": tent + 1,
                                "coerencia": [round(s_t, 2), round(s_f, 2)], "status": "ok"})
                ok = True; break
        else:
            print(f"[sem arquivo] {slug} tent {tent+1}: {st['status']}", flush=True)
    if not ok:
        results.append({"slug": slug, "status": "FALHA coerência após 3 tentativas"})
        print("[FALHA]", slug, flush=True)

import json
json.dump(results, open(f"{W}/regen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("REGEN:", json.dumps(results, ensure_ascii=False))
