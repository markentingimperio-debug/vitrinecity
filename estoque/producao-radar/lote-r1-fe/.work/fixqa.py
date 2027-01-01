import re, subprocess, sys
from pathlib import Path
OUT = Path.home() / "workspace/vitrinecity-publish-work/producao-radar/lote-r1-fe"
CHAT = Path.home() / "workspace/custom-connectors/custom.deploy/bin/chat.py"
casos = {
 "deus-de-promessa-deus-que-nao-e-homem-pra-mentir": "Deus de promessa, Deus que não é homem pra mentir (Números 23:19)",
 "deus-faz-infinitamente-mais-do-que-pedimos-ou-pensamos": "Deus faz infinitamente mais do que pedimos ou pensamos (Efésios 3:20)",
}
for slug, tema in casos.items():
    prompt = f"""Escreva SOMENTE uma seção markdown intitulada "## Perguntas que as pessoas também fazem" para uma página de fé do portal Vitrine City sobre: {tema}. São 4 perguntas frequentes de quem busca esse tema no Google, cada uma como subtítulo ### e respondida em 2 a 3 frases, em português brasileiro simples e acolhedor, sem prometer milagre ou resultado, sem inventar fatos. Não escreva mais nada além da seção."""
    pf = Path(f"qa-{slug[:30]}.txt"); pf.write_text(prompt, encoding="utf-8")
    best = ""
    for t in range(3):
        out = subprocess.run([sys.executable, str(CHAT), str(pf), "--max-tokens", "1200"], capture_output=True, text=True, timeout=300)
        b = out.stdout.strip()
        if len(b.split()) > len(best.split()): best = b
        if len(best.split()) >= 150: break
    f = OUT / f"{slug}.md"
    txt = f.read_text(encoding="utf-8")
    if "## Leia também" in txt and len(best) > 100:
        txt = txt.replace("\n## Leia também", "\n" + best + "\n\n## Leia também", 1)
        f.write_text(txt, encoding="utf-8")
        print("QA inserido:", slug, len(best.split()), "palavras")
    else:
        print("QA FALHOU:", slug, len(best.split()))
