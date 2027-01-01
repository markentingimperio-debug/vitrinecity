#!/usr/bin/env python3
import re, subprocess, sys
from pathlib import Path
BASE = Path.home() / "workspace/vitrinecity-publish-work"
OUT = BASE / "producao-radar/lote-r1-fe"
WORK = OUT / ".work"
CHAT = Path.home() / "workspace/custom-connectors/custom.openai/bin/chat.py"
term = "mensagem de deus que tudo vai dar certo"
slug = "mensagem-de-deus-que-tudo-vai-dar-certo"
sm = (WORK / "sitemap.xml").read_text(encoding="utf-8", errors="ignore")
urls = re.findall(r"<loc>([^<]+)</loc>", sm)
fe = [u for u in urls if "/fe/" in u]
links = [u for u in fe if any(k in u for k in ("esperanca", "fe-", "promessa", "deus", "confianca", "nao-desista", "forca"))][:12]
if len(links) < 12:
    links += [u for u in fe if u not in links][: 12 - len(links)]
links_md = "\n".join(f"- {u}" for u in links[:12])
prompt = f"""Você é redator do portal Vitrine City (vitrinecity.com), público brasileiro de 45+ anos, linguagem simples, acolhedora e direta. Escreva uma página de fé completa em português brasileiro sobre a busca exata: "{term}".

REGRAS OBRIGATÓRIAS:
1. O PRIMEIRO parágrafo responde direto à busca: uma mensagem de Deus de que tudo vai dar certo, com base na fé e na Palavra.
2. Entre 850 e 1.050 palavras no corpo.
3. Subtítulos markdown (##) em 4 a 6 seções: a mensagem, o que a Bíblia diz sobre confiar em Deus nas dificuldades (cite livro, capítulo e versículo só se tiver certeza), como manter a fé quando tudo parece dar errado, exemplos de personagens bíblicos que esperaram em Deus, e uma oração curta ao final.
4. NÃO invente fatos nem estatísticas. NUNCA use colchetes ou placeholders. Não prometa milagre nem resultado garantido: acolha e fortaleça a fé.
5. Depois do corpo, inclua "## Perguntas que as pessoas também fazem" com 4 perguntas sobre mensagens de Deus, promessas de Deus e fé em tempos difíceis, respondidas em 2-3 frases cada.
6. Termine com "## Leia também" listando EXATAMENTE estas URLs, uma por linha, como link markdown com texto âncora curto e natural (não altere nenhuma URL):
{links_md}
7. NÃO escreva título H1 nem frontmatter. Comece direto no primeiro parágrafo."""
best = ""
for tent in range(1, 6):
    pf = WORK / f"retry42-{tent}.txt"
    pf.write_text(prompt, encoding="utf-8")
    out = subprocess.run([sys.executable, str(CHAT), str(pf), "--max-tokens", "4500"],
                         capture_output=True, text=True, timeout=600)
    b = out.stdout.strip()
    print(f"tentativa {tent}: {len(b.split())} palavras", flush=True)
    if len(b.split()) > len(best.split()): best = b
    if len(best.split()) >= 800: break
if len(best.split()) < 400:
    print("FALHA-42"); sys.exit(1)
title = "Mensagem de deus que tudo vai dar certo"
meta = "Mensagem de Deus que tudo vai dar certo: entenda o significado, o que a Bíblia diz e como viver essa palavra no dia a dia, com oração e reflexão."
fm = f"---\ntitle: \"{title}\"\nmeta_description: \"{meta}\"\nslug: {slug}\ncluster: \"Jesus, Deus e fé (geral)\"\n---\n\n# {title}\n\n"
(OUT / f"{slug}.md").write_text(fm + best + "\n", encoding="utf-8")
print("OK-42", len(best.split()), "palavras,", best.count("vitrinecity.com"), "links")
