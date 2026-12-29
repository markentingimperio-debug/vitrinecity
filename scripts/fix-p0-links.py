#!/usr/bin/env python3
"""P0 fix: elimina links mortos e links vazados em app/public/ (Vitrine City).

Regras:
- Nunca apaga páginas válidas/indexadas.
- Corrige apenas href/src/url quebrados ou vazados em HTML público.
- Gera relatório claro das substituições realizadas.
"""
import os
import re
from html import escape

PUB = "app/public"

# 1. Substituição global de URLs vazadas (muse.ai preview sandbox -> loja oficial Agrotécnica)
MUSE_RE = re.compile(
    r'https://muse\.ai/s/loja-agrotecnica-cf6zvxnxalxr8e/KsiJ7UaM52UwRbenfrZ68kkih-k8Aw0NBhXsJ9jybks(?:#[A-Za-z0-9_-]+)?'
)

# 2. Substituições exatas de links internos mortos em páginas públicas
EXACT_HREF_MAP = {
    'href="/plantas-e-jardinagem"': 'href="/jardinagem/"',
    'href="/conteudo#oracoes-f4"': 'href="/oracoes/"',
    '"item":"https://vitrinecity.com/conteudo"': '"item":"https://vitrinecity.com/oracoes/"',
    'href="/loja/official_agrotecnica/agrotecnica"': 'href="/loja-agrotecnica.html"',
    'href="/servicos-digitais.html"': 'href="/solucoes.html"',
    'href="/jardinagem/folhas-amarelas-as-causas-alem-do-excesso-de-agua.html"': 'href="/jardinagem/como-descobrir-por-que-as-folhas-da-planta-estao-amarelando.html"',
    'href="/musicas"': 'href="/vitriny-music-arena.html"',
    'href="/arena-musical"': 'href="/vitriny-music-arena.html"',
    'href="/cinema"': 'href="/vitriny-cinema.html"',
    'href="/sala-de-cinema"': 'href="/vitriny-cinema.html"',
    'href="/jogos"': 'href="/vitriny-games.html"',
    'href="/stories"': 'href="/stories/"',
    'href="/cidade/avenida-premium"': 'href="/cidade"',
    'href="/cidade/bairro-premium"': 'href="/cidade"',
    'href="/ofertas/shopee-petisqueiras-22698377160"': 'href="/ofertas.html"',
    'href="/ofertas/jarra-vidro-borossilicato-14l"': 'href="/ofertas.html"',
    'href="/ofertas/potes-vidro-rishon-370ml"': 'href="/ofertas.html"',
    'href="/ofertas/parafusadeira-black-tools-tb21pw"': 'href="/ofertas.html"',
    'href="/centros/mercadolivre"': 'href="/ofertas.html"',
    'href="/centros/shopee"': 'href="/ofertas.html"',
    'href="/centros/cakto"': 'href="/ofertas.html"',
    'href="/centros/kiwify"': 'href="/ofertas.html"',
    'href="/centros/tiktok"': 'href="/ofertas.html"',
    'href="/noticias"': 'href="/descobrir.html"',
    'href="/esportes"': 'href="/perfis.html"',
    'href="/entretenimento"': 'href="/vitriny-cinema.html"',
    'href="/city"': 'href="/cidade"',
    'href="/stores"': 'href="/loja"',
    'href="/courses"': 'href="/descobrir.html"',
    'href="/favorites"': 'href="/minha-conta.html"',
    'href="/admin-logistica.html"': 'href="/entregas.html"',
    'href="/admin-entregas.html"': 'href="/para-empresas.html"',
}

# 3. 7 URLs mortas de vídeos inexistentes em perfis/*.html e páginas irmãs
DEAD_PERFIS_URLS = [
    "https://vitrinecity.com/perfis/fabio-teruel/youtube-voce-esta-muito-perto-de-registrar-o-seu-milagre.html",
    "https://vitrinecity.com/perfis/tiago-brunet/youtube-cafe-com-destino-retrospectiva-segunda-feira.html",
    "https://vitrinecity.com/perfis/johnny-hoffmann/youtube-hoje-e-daqui-de-casa-johnyhoffmannoficial-churrasco-comida.html",
    "https://vitrinecity.com/perfis/felipe-neto/youtube-agora-que-vem-a-operacao-de-fimose.html",
    "https://vitrinecity.com/perfis/fabio-teruel/youtube-28-de-dezembro-oracao-da-manha-para-viver-uma-semana-de-vito.html",
    "https://vitrinecity.com/perfis/fabio-teruel/youtube-oracao-da-manha-de-hoje-28-de-dezembro-a-melhor-oracao-para.html",
    "https://vitrinecity.com/perfis/palmeiras/youtube-pay-em-acao-relembre-os-destaques-de-2026.html",
]


def build_stories_index():
    """Cria app/public/stories/index.html listando Web Stories publicados (evita 404 em /stories/)."""
    stories_dir = os.path.join(PUB, "stories")
    if not os.path.isdir(stories_dir):
        return
    items = []
    for fn in sorted(os.listdir(stories_dir)):
        if not fn.endswith(".html") or fn == "index.html":
            continue
        fp = os.path.join(stories_dir, fn)
        txt = open(fp, encoding="utf-8", errors="ignore").read(4096)
        m = re.search(r"<title>(.*?)</title>", txt, re.S | re.I)
        title = re.sub(r"\s+", " ", m.group(1)).strip() if m else fn[:-5].replace("-", " ").title()
        title = re.sub(r"\s*[|—–-]\s*Vitrine\s*City.*$", "", title, flags=re.I).strip() or title
        items.append((title, f"/stories/{fn}"))

    cards = "\n".join(
        f'<li><a href="{u}">{escape(t)}</a></li>'
        for t, u in items[:120]
    )
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Web Stories — Guias Visuais | Vitrine City</title>
<meta name="description" content="Explore os Web Stories e guias visuais rápidos publicados na Vitrine City sobre fé, receitas, plantas, casa e perfis sociais.">
<link rel="canonical" href="https://vitrinecity.com/stories/">
<meta name="robots" content="index, follow">
<style>
  body{{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#f4f7fb;color:#111827;line-height:1.5}}
  header{{background:#0b2545;color:#fff;padding:18px 20px}}
  header a{{color:#ffd166;text-decoration:none;font-weight:800;font-size:20px}}
  main{{max-width:960px;margin:0 auto;padding:28px 20px 60px}}
  h1{{color:#0b2545;margin:0 0 8px}}
  .lead{{color:#4b5563;margin:0 0 24px}}
  ul{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
  li a{{display:block;padding:14px 16px;background:#fff;border:1px solid #cbd5e1;border-radius:12px;color:#0b2545;text-decoration:none;font-weight:600}}
  li a:hover{{border-color:#1768e6;background:#eff6ff}}
  footer{{text-align:center;padding:24px;color:#4b5563;font-size:14px}}
  footer a{{color:#1768e6}}
</style>
</head>
<body>
<header><a href="/">Vitrine City</a> · Web Stories</header>
<main>
  <h1>Web Stories da Vitrine City</h1>
  <p class="lead">Guias visuais rápidos e destaques dos perfis e categorias da Vitrine City ({len(items)} publicados).</p>
  <ul>
{cards}
  </ul>
</main>
<footer><a href="/">Início</a> · <a href="/perfis.html">Perfis Sociais</a> · <a href="/para-empresas.html">Para Empresas</a> · <a href="/buscar.html">Buscar</a></footer>
</body>
</html>
"""
    with open(os.path.join(stories_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Created app/public/stories/index.html ({len(items)} stories indexed)")


def main():
    files_changed = 0
    muse_replaced = 0
    href_replaced = 0
    dead_cards_removed = 0
    pesquisar_fixed = False

    # Build regex to remove dead <a>...</a> cards or <li>...</li> containing DEAD_PERFIS_URLS
    dead_card_res = [
        re.compile(r'\s*<a\b[^>]*href=["\']' + re.escape(u) + r'["\'][^>]*>.*?</a>', re.S | re.I)
        for u in DEAD_PERFIS_URLS
    ]

    for root, _, files in os.walk(PUB):
        for fn in files:
            if not fn.endswith(".html"):
                continue
            if fn.startswith("admin"):
                continue
            fp = os.path.join(root, fn)
            orig = open(fp, encoding="utf-8", errors="ignore").read()
            txt = orig

            # 1. Replace leaked muse.ai URLs
            if "muse.ai" in txt:
                # Inside JSON-LD use full canonical URL; in HTML href use relative /loja-agrotecnica.html
                def _rep_muse(m):
                    nonlocal muse_replaced
                    muse_replaced += 1
                    start = m.start()
                    before = txt[max(0, start - 20):start]
                    if '"url"' in before or "'url'" in before or "sameAs" in before:
                        return "https://vitrinecity.com/loja-agrotecnica.html"
                    return "/loja-agrotecnica.html"
                txt = MUSE_RE.sub(_rep_muse, txt)

            # 2. Exact dead/leaked href fixes
            for old, new in EXACT_HREF_MAP.items():
                if old in txt:
                    cnt = txt.count(old)
                    txt = txt.replace(old, new)
                    href_replaced += cnt

            # 3. Remove dead cards pointing to 7 missing perfis video HTMLs
            if "/perfis/" in fp:
                for cre in dead_card_res:
                    txt, n = cre.subn("", txt)
                    dead_cards_removed += n

            # 4. Fix malformed <option> in pesquisar.html
            if fn == "pesquisar.html":
                bad_opt = '<option value="all">Todas as plataformas</option value="mercadolivre">Mercado Livre</option>'
                good_opt = '<option value="all">Todas as plataformas</option><option value="mercadolivre">Mercado Livre</option>'
                if bad_opt in txt:
                    txt = txt.replace(bad_opt, good_opt)
                    pesquisar_fixed = True

            if txt != orig:
                with open(fp, "w", encoding="utf-8") as f:
                    f.write(txt)
                files_changed += 1

    build_stories_index()
    print(f"Summary: files_changed={files_changed}, muse_replaced={muse_replaced}, href_replaced={href_replaced}, dead_perfis_cards_removed={dead_cards_removed}, pesquisar_option_fixed={pesquisar_fixed}")


if __name__ == "__main__":
    main()
