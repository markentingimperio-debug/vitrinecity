#!/usr/bin/env python3
"""Ajuste final: arquivos fora da faixa de links ou sem 'Leia também' —
deslinka inline excedentes (mantém o texto-âncora) e garante a seção."""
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

def split_fm(t):
    p = t.split("---", 2)
    return p[0] + "---" + p[1] + "---", p[2]

def fix(path, slug):
    t = open(path, encoding="utf-8").read()
    fm, body = split_fm(t)
    total = len(LINK_RE.findall(body))
    has_leia = "## Leia também" in body
    if 10 <= total <= 15 and has_leia:
        return None
    # 1) deslinka inline excedentes (do fim pro começo, fora do Leia também)
    head, sep, tail = body.partition("## Leia também")
    target_inline = 11
    matches = list(LINK_RE.finditer(head))
    excesso = len(matches) + len(LINK_RE.findall(tail)) - target_inline if has_leia else total - target_inline
    if excesso > 0:
        # deslinka os últimos `excesso` links do head
        for m in reversed(matches[-excesso:]):
            head = head[:m.start()] + m.group(1) + head[m.end():]
    body = head + (sep + tail if has_leia else "")
    # 2) garante Leia também com links reais até total entre 12 e 15
    total = len(LINK_RE.findall(body))
    have = {u for _, u in LINK_RE.findall(body)}
    extra = [u for u in ns["candidates"](slug) if u not in have][:max(0, min(4, 15 - total))]
    lines = []
    for u in extra:
        anchor = u.rsplit("/", 1)[-1].removesuffix(".html").replace("-", " ").capitalize()
        lines.append(f"- [{anchor}]({u})")
    if has_leia:
        head, sep, tail = body.partition("## Leia também")
        body = head + "## Leia também\n" + "\n".join(lines) + "\n" + tail.lstrip("\n") if lines else body
    elif lines:
        body = body.rstrip() + "\n\n## Leia também\n\n" + "\n".join(lines) + "\n"
    open(path, "w", encoding="utf-8").write(fm + body)
    return len(LINK_RE.findall(body))

if __name__ == "__main__":
    for d in ["lote-r2-fe", "lote-r3-fe"]:
        for f in sorted(os.listdir(f"{OUTBASE}/{d}")):
            if f.endswith(".md"):
                r = fix(f"{OUTBASE}/{d}/{f}", f[:-3])
                if r is not None:
                    print(d, f, "-> links finais:", r, flush=True)
    print("fim")
