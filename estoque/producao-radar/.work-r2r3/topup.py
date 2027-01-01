#!/usr/bin/env python3
"""Completa links (alvo 12) e garante '## Leia também' nos arquivos sinalizados
pela auditoria, usando candidates() corrigida."""
import json, os, re

HOME = os.path.expanduser("~")
W = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar/.work-r2r3"
OUTBASE = f"{HOME}/workspace/vitrinecity-publish-work/producao-radar"
src = open(f"{W}/build_gen.py").read().split('if __name__')[0]
ns = {}
exec(src, ns)
LINK_RE = re.compile(r"\[([^\]]+)\]\((https://vitrinecity\.com[^)\s]+)\)")

def body_of(t):
    p = t.split("---", 2)
    return p[2] if len(p) >= 3 else t

audit = json.load(open(f"{W}/audit.json", encoding="utf-8"))
targets = {}
for lote, d in [("R2", "lote-r2-fe"), ("R3", "lote-r3-fe")]:
    for p in audit[lote]["problemas"]:
        if "links_faixa" in p["falhas"] or "leia_tambem" in p["falhas"]:
            targets[p["slug"]] = d

for slug, d in sorted(targets.items()):
    path = f"{OUTBASE}/{d}/{slug}.md"
    t = open(path, encoding="utf-8").read()
    body = body_of(t)
    fm = t[:len(t) - len(body)]
    total = len(LINK_RE.findall(body))
    have = {u for _, u in LINK_RE.findall(body)}
    need = max(0, 12 - total)
    extra = [u for u in ns["candidates"](slug) if u not in have][:need]
    lines = []
    for u in extra:
        anchor = u.rsplit("/", 1)[-1].removesuffix(".html").replace("-", " ").capitalize()
        lines.append(f"- [{anchor}]({u})")
    if "## Leia também" in body:
        head, _, tail = body.partition("## Leia também")
        body = head + "## Leia também\n" + ("\n".join(lines) + "\n" if lines else "") + tail.lstrip("\n")
    else:
        body = body.rstrip() + "\n\n## Leia também\n\n" + "\n".join(lines) + "\n"
    open(path, "w", encoding="utf-8").write(fm + body)
    print(slug, "-> links:", len(LINK_RE.findall(body_of(open(path, encoding='utf-8').read()))), flush=True)
print("fim:", len(targets), "arquivos")
