#!/usr/bin/env python3
# Pós-pass do Lote R1: regera páginas faltantes/curtas e completa links das demais.
import csv, json, re, subprocess, sys, unicodedata, urllib.request
from pathlib import Path

BASE = Path.home() / "workspace/vitrinecity-publish-work"
CSV = BASE / "colheita-google/fila-producao-radar-completa.csv"
OUT = BASE / "producao-radar/lote-r1-fe"
WORK = OUT / ".work"; WORK.mkdir(parents=True, exist_ok=True)
CHAT = Path.home() / "workspace/custom-connectors/custom.deploy/bin/chat.py"

def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t[:90].strip("-")

sm_path = WORK / "sitemap.xml"
if not sm_path.exists():
    sm_path.write_bytes(urllib.request.urlopen("https://vitrinecity.com/sitemap.xml", timeout=60).read())
urls = re.findall(r"<loc>([^<]+)</loc>", sm_path.read_text(encoding="utf-8", errors="ignore"))
url_set = set(urls)
fe_urls = [u for u in urls if "/fe/" in u and u.rstrip("/").split("/")[-1] not in ("fe", "")]

SKIP_SUB = ["cifra", "letra da musica", "letra de musica", " pdf", "traducao", "tradução",
            "youtube", "ultrassom", "jejum intermitente", "emagrece quantos", "walter",
            "kaiser", "azeem", "angela goncalves", "ângela gonçalves"]
MANUAL_SKIP = {
 "credo em cruz inimigo sem luz antes de você me olhar quem me olhou foi jesus": "trecho de reza/louvor cantado, não é tema de página",
 "deus esta aqui aleluia tão certo como ar que eu respiro": "trecho de letra de louvor",
 "é a promessa de deus o fogo vai descer cifra": "cifra de música",
 "fé na vida fé no homem fé no que virá": "trecho de letra de música (Chico Buarque)",
 "deus ja tem um caminho aberto pelas aguas cifra": "cifra de música",
 "deus ja tem um caminho aberto pelas aguas letra": "letra de música",
 "deus nao rejeita oração oração é alimento letra": "letra de música",
 "jejum para ultrassom abdominal total pode tomar café": "tema de saúde/exame, fora do nicho fé",
 "jejum para ultrassom abdominal total pode tomar água": "tema de saúde/exame, fora do nicho fé",
}
def skip_reason(term):
    tl = term.lower()
    if term in MANUAL_SKIP: return MANUAL_SKIP[term]
    for s in SKIP_SUB:
        if s in tl: return f"ruído de colheita (contém '{s.strip()}')"
    if len(term.split()) < 3: return "termo curto demais / nome solto"
    return None

rows = []
with open(CSV, encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["nicho"] == "fe": rows.append(r)
selected, skipped = [], []
for r in rows:
    if len(selected) >= 50: break
    reason = skip_reason(r["termo"])
    if reason: skipped.append({"ordem": r["ordem"], "termo": r["termo"], "motivo": reason})
    else: selected.append(r)

by_cluster = {}
for r in rows:
    if not skip_reason(r["termo"]):
        by_cluster.setdefault(r["cluster"], []).append(r["termo"])

STOP = set("deus jesus cristo senhor para com uma que do da de e o a os as em no na nos nas por pelo pela seu sua seus suas me te se ao aos à às foi ser está esta este isso vida".split())
def pick_links(term, slug, n=12):
    words = {w for w in slug.split("-") if len(w) > 3 and w not in STOP}
    scored = []
    for u in fe_urls:
        s = u.rstrip("/").split("/")[-1].replace(".html", "")
        if s == slug: continue
        scored.append((len(words & set(s.split("-"))), u))
    scored.sort(key=lambda x: -x[0])
    top = [u for sc, u in scored if sc > 0][:n]
    if len(top) < 10:
        for sc, u in scored:
            if u not in top: top.append(u)
            if len(top) >= 10: break
    return top[:15]

def humanize(term):
    t = term.strip()
    return t[0].upper() + t[1:]

def anchor(u):
    s = u.rstrip("/").split("/")[-1].replace(".html", "").replace("-", " ")
    return s[0].upper() + s[1:]

def gen_body(term, cluster, links, vizinhos, tent):
    links_md = "\n".join(f"- {u}" for u in links)
    viz_md = "\n".join(f"- {v}" for v in vizinhos) or "- (nenhum)"
    prompt = f"""Você é redator do portal Vitrine City (vitrinecity.com), público brasileiro de 45+ anos, linguagem simples, acolhedora e direta. Escreva uma página de fé completa em português brasileiro sobre a busca exata: "{term}".

REGRAS OBRIGATÓRIAS:
1. O PRIMEIRO parágrafo responde direto e por completo à busca "{term}".
2. Texto rico e profundo: entre 850 e 1.050 palavras no corpo.
3. Subtítulos markdown (##) em 4 a 6 seções: explicação do tema/versículo ou oração, o que a Bíblia diz (cite livro, capítulo e versículo só se tiver certeza; na dúvida descreva sem número), como aplicar na vida de hoje, e uma oração curta ou reflexão ao final quando fizer sentido.
4. NÃO invente fatos, datas, nomes nem estatísticas. NUNCA use colchetes ou placeholders.
5. Depois do corpo, inclua "## Perguntas que as pessoas também fazem" com 4 perguntas derivadas destes temas vizinhos reais (responda em 2-3 frases cada): {viz_md}
6. Termine com "## Leia também" listando EXATAMENTE estas URLs, uma por linha, como link markdown com texto âncora curto e natural (não altere nenhuma URL):
{links_md}
7. NÃO escreva título H1 nem frontmatter. Comece direto no primeiro parágrafo.
8. Tom de fé cristã acolhedor, sem prometer milagre, cura ou resultado financeiro."""
    pf = WORK / f"fix-{slugify(term)[:40]}-{tent}.txt"
    pf.write_text(prompt, encoding="utf-8")
    out = subprocess.run([sys.executable, str(CHAT), str(pf), "--max-tokens", "4500"],
                         capture_output=True, text=True, timeout=600)
    return out.stdout.strip()

def split_fm(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            return text[:end+4], text[end+4:].lstrip("\n")
    return "", text

report = {"regeneradas": [], "links_completados": [], "ok": [], "falhas": []}
for idx, r in enumerate(selected, 1):
    term, cluster = r["termo"], r["cluster"]
    slug = slugify(term)
    dest = OUT / f"{slug}.md"
    links = pick_links(term, slug)
    vizinhos = [t for t in by_cluster.get(cluster, []) if t != term][:8]
    need_regen, need_links = False, False
    fm, body = "", ""
    if dest.exists():
        fm, body = split_fm(dest.read_text(encoding="utf-8"))
        nlinks = len([u for u in re.findall(r"https://vitrinecity\.com[^)\s]+", body) if u.rstrip(").,") in url_set])
        if len(body.split()) < 750: need_regen = True
        elif nlinks < 10: need_links = True
    else:
        need_regen = True
    if need_regen:
        best = ""
        for tent in range(1, 4):
            b = gen_body(term, cluster, links, vizinhos, tent)
            if len(b.split()) > len(best.split()): best = b
            if len(best.split()) >= 800: break
        if len(best.split()) < 400:
            report["falhas"].append({"slug": slug, "termo": term, "palavras": len(best.split())})
            print(f"[{idx}] FALHA regen {slug}: {len(best.split())} palavras", flush=True)
            continue
        body = best
        title = humanize(term)
        if len(title) > 70: title = title[:67].rsplit(" ", 1)[0] + "..."
        meta = f"{humanize(term)}: entenda o significado, o que a Bíblia diz e como viver essa palavra no dia a dia, com oração e reflexão no Vitrine City."
        if len(meta) > 160: meta = meta[:157].rsplit(" ", 1)[0] + "..."
        fm = f"---\ntitle: \"{title.replace(chr(34),'')}\"\nmeta_description: \"{meta.replace(chr(34),'')}\"\nslug: {slug}\ncluster: \"{cluster}\"\n---\n\n# {title}"
        report["regeneradas"].append(slug)
        print(f"[{idx}] regenerada {slug}: {len(body.split())} palavras", flush=True)
    if need_links or need_regen:
        # garante seção Leia também completa com URLs reais
        present = [u for u in re.findall(r"https://vitrinecity\.com[^)\s]+", body) if u.rstrip(").,") in url_set]
        if len(set(present)) < 10:
            body = re.sub(r"\n## Leia também.*$", "", body, flags=re.S).rstrip()
            sec = "\n\n## Leia também\n\n" + "\n".join(f"- [{anchor(u)}]({u})" for u in links[:12]) + "\n"
            body = body + sec
            if not need_regen: report["links_completados"].append(slug)
            print(f"[{idx}] links completados {slug}", flush=True)
    dest.write_text((fm + "\n\n" + body.strip() + "\n") if fm else (body.strip() + "\n"), encoding="utf-8")
    if not need_regen and not need_links:
        report["ok"].append(slug)

# validação final
final = []
for r in selected:
    slug = slugify(r["termo"])
    dest = OUT / f"{slug}.md"
    if not dest.exists():
        final.append({"slug": slug, "existe": False}); continue
    text = dest.read_text(encoding="utf-8")
    found = [u.rstrip(").,") for u in re.findall(r"https://vitrinecity\.com[^)\s]+", text)]
    valid = [u for u in found if u in url_set]
    final.append({"slug": slug, "termo": r["termo"], "cluster": r["cluster"], "existe": True,
                  "palavras": len(text.split()), "links_validos": len(set(valid)),
                  "links_mortos": sorted(set(u for u in found if u not in url_set)),
                  "sem_dado": "[SEM DADO]" in text})
(WORK / "fix-resultado.json").write_text(json.dumps(
    {"selected": [r["termo"] for r in selected], "skipped": skipped, "report": report, "final": final},
    ensure_ascii=False, indent=1), encoding="utf-8")
print("FIM-FIX", flush=True)
