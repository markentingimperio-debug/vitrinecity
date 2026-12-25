#!/usr/bin/env python3
"""
Executa trocas de fotos nas listas da Ipê (jardinagem/plantas-de-casa),
Pipa (comparativos/guias-de-compra) e inspeção do Antigravity (casa-e-limpeza),
usando exclusivamente o pool local (app/public/img/pool/) e fotos reais Pexels
verificadas (HTTP 200 + conferência visual).

Páginas sem foto específica verificada no banco são preservadas em lista de
pendências com motivo exato — nunca força foto errada nem inventa dados.
"""

import argparse
import datetime
import json
import re
from collections import Counter
from pathlib import Path

PUBLIC_DIR = Path("app/public")
SITEMAP_PATH = PUBLIC_DIR / "sitemap.xml"

# Banco verificado visualmente e por HTTP 200 (2026-12-25)
# Tupla: (img_src, abs_og_url, alt_pt, is_pool)
def px(pid_path: str, alt: str):
    base = f"https://images.pexels.com/photos/{pid_path}"
    return (f"{base}?auto=compress&cs=tinysrgb&w=1200", f"{base}?auto=compress&cs=tinysrgb&w=1200", alt, False)

def pool(fname: str, alt: str):
    return (f"/img/pool/{fname}", f"https://vitrinecity.com/img/pool/{fname}", alt, True)

BANK = {
    # Pool local Vitrine City
    "air-fryer": pool("air-fryer-e-forninho.jpg", "Air fryer e forno elétrico lado a lado na bancada da cozinha"),
    "mop": pool("mop-giratorio.jpg", "Mop giratório com balde centrífugo sobre piso limpo de cozinha"),
    "composteira": pool("composteira.jpg", "Composteira doméstica com camadas de folhas secas, resíduos orgânicos e composto"),
    "composto": pool("composto-nas-maos.jpg", "Mãos segurando composto orgânico fértil e escuro para jardinagem"),
    "panela-cozinha": pool("feijao-preto-panela.jpg", "Panela cozinhando sobre fogão em cozinha doméstica"),

    # Cozinha / Eletros / Casa
    "geladeira": px("6508357/pexels-photo-6508357.jpeg", "Geladeira doméstica aberta, limpa e organizada em cozinha clara"),
    "geladeira-int": px("4061622/pexels-photo-4061622.jpeg", "Interior de geladeira doméstica organizada com alimentos e potes"),
    "tv": px("6527053/pexels-photo-6527053.jpeg", "Sala de estar moderna com televisão instalada no painel"),
    "tv2": px("13722886/pexels-photo-13722886.jpeg", "Televisão montada em parede de sala de estar aconchegante"),
    "celular": px("10376030/pexels-photo-10376030.jpeg", "Mãos segurando e utilizando smartphone sobre mesa"),
    "notebook-tablet": px("19244582/pexels-photo-19244582.jpeg", "Tablet com teclado e monitor organizados sobre mesa de trabalho"),
    "notebook": px("2528118/pexels-photo-2528118.jpeg", "Notebook e tablet sobre escrivaninha iluminada"),
    "impressora": px("6044846/pexels-photo-6044846.jpeg", "Impressora de escritório organizada em prateleira com papel"),
    "cafeteira-chaleira": px("18071814/pexels-photo-18071814.jpeg", "Cafeteira e chaleira elétrica sobre bancada de cozinha"),
    "chaleira": px("1921673/pexels-photo-1921673.jpeg", "Chaleira elétrica sobre bancada clara de cozinha"),
    "batedeira": px("6996330/pexels-photo-6996330.jpeg", "Batedeira planetária sobre bancada de cozinha doméstica"),
    "liquidificador": px("6824660/pexels-photo-6824660.jpeg", "Liquidificador com ingredientes frescos sobre bancada"),
    "fogao-forno": px("25852330/pexels-photo-25852330/free-photo-of-cozinha-interior-fogao-forno.jpeg", "Fogão e forno domésticos limpos em cozinha moderna"),
    "queimador-fogao": px("11986450/pexels-photo-11986450.jpeg", "Detalhe limpo de fogão a gás doméstico com grades metálicas"),
    "panelas": px("5825385/pexels-photo-5825385.jpeg", "Panelas e utensílios organizados em cozinha doméstica"),
    "ferro": px("9462682/pexels-photo-9462682.jpeg", "Ferro de passar deslizando sobre tecido em detalhe"),
    "lavanderia": px("4700391/pexels-photo-4700391.jpeg", "Máquina de lavar roupas em lavanderia doméstica limpa"),
    "lavanderia-roupas": px("7282378/pexels-photo-7282378.jpeg", "Roupas sendo colocadas em máquina de lavar doméstica"),
    "aspirador": px("6196579/pexels-photo-6196579.jpeg", "Aspirador de pó com mangueira pronto para limpeza doméstica"),
    "ventilador": px("13983948/pexels-photo-13983948.jpeg", "Ventilador doméstico branco de pé limpo em ambiente residencial"),
    "agua-filtro": px("6857798/pexels-photo-6857798.jpeg", "Pessoa servindo água limpa e filtrada em copo na cozinha"),
    "torneira-agua": px("4108676/pexels-photo-4108676.jpeg", "Água limpa saindo da torneira da pia para um copo"),
    "banheiro-box": px("4194841/pexels-photo-4194841.jpeg", "Box de banheiro em vidro limpo com chuveiro moderno"),
    "chuveiro": px("4194867/pexels-photo-4194867.jpeg", "Chuveiro cromado limpo com azulejos claros no banheiro"),
    "vidro-janela": px("7641354/pexels-photo-7641354.jpeg", "Pessoa limpando vidro de janela com pano e borrifador"),
    "vidro-spray": px("9462734/pexels-photo-9462734.jpeg", "Mão aplicando limpa-vidros em janela residencial"),
    "cortina": px("12040654/pexels-photo-12040654.jpeg", "Cortina branca leve e limpa instalada em janela iluminada"),
    "despensa": px("3847407/pexels-photo-3847407.jpeg", "Potes de vidro com mantimentos organizados em bancada de cozinha"),
    "despensa-org": px("10568355/pexels-photo-10568355.jpeg", "Pessoa organizando potes de mantimentos na despensa"),
    "despensa-prat": px("10560073/pexels-photo-10560073.jpeg", "Prateleira de despensa organizada com potes de mantimentos"),
    "guarda-roupa": px("9957166/pexels-photo-9957166.jpeg", "Guarda-roupa organizado com cabides e cestos de roupas"),
    "arara-roupas": px("6461325/pexels-photo-6461325.jpeg", "Roupas limpas e organizadas em cabides de madeira"),
    "quarto-cama": px("13871309/pexels-photo-13871309.jpeg", "Quarto claro e organizado com cama arrumada e roupa de cama limpa"),
    "cama-lencol": px("6523294/pexels-photo-6523294.jpeg", "Cama arrumada com lençóis limpos em quarto bem iluminado"),
    "quarto-acolhedor": px("11295765/pexels-photo-11295765.jpeg", "Quarto residencial organizado com iluminação suave"),
    "sala-sofa": px("13201479/pexels-photo-13201479.jpeg", "Sala de estar moderna e limpa com sofá, tapete e móveis organizados"),
    "fitness-bike": px("20418621/pexels-photo-20418621.jpeg", "Bicicleta ergométrica para treino aeróbico em ambiente interno"),
    "fitness-esteira": px("20418606/pexels-photo-20418606.jpeg", "Esteiras ergométricas alinhadas para caminhada e corrida"),
    "ferramenta-furadeira": px("1249610/pexels-photo-1249610.jpeg", "Mãos utilizando parafusadeira e furadeira sem fio em madeira"),

    # Jardinagem & Horta
    "alho": px("6201574/pexels-photo-6201574.jpeg", "Cabeças de alho frescas com talos recém-colhidas"),
    "alho-raiz": px("7511812/pexels-photo-7511812.jpeg", "Bulbos de alho orgânico fresco com raízes"),
    "batata": px("7368055/pexels-photo-7368055.jpeg", "Batatas frescas, alho e ervas recém-colhidos"),
    "cenoura": px("9792531/pexels-photo-9792531.jpeg", "Cenouras frescas com ramos recém-colhidas da horta"),
    "gengibre": px("10112135/pexels-photo-10112135.jpeg", "Raízes de gengibre fresco para plantio e uso doméstico"),
    "limoeiro": px("8234311/pexels-photo-8234311.jpeg", "Limões crescendo no galho de limoeiro com folhas verdes"),
    "cebolinha-ervas": px("2073001/pexels-photo-2073001.jpeg", "Ervas e temperos frescos com cebolinha, salsinha e manjericão"),
    "ervas-alecrim": px("4113923/pexels-photo-4113923.jpeg", "Ramos frescos de alecrim, salsinha e cebolinha"),
    "salsinha": px("4021617/pexels-photo-4021617.jpeg", "Maço de salsinha verde fresca recém-colhida"),
    "hortela": px("6726878/pexels-photo-6726878.jpeg", "Folhas frescas de hortelã verde em vaso doméstico"),
    "hortela-vaso": px("4390599/pexels-photo-4390599.jpeg", "Pé de hortelã vigoroso crescendo em vaso grande"),
    "manjericao": px("35503513/pexels-photo-35503513/free-photo-of-manjericao-fresco-com-flores-brancas-em-jardim-natural.jpeg", "Manjericão verde fresco cultivado ao sol"),
    "abobrinha": px("37521727/pexels-photo-37521727/free-photo-of-fresh-zucchini-growing-in-a-lush-garden-patch.jpeg", "Abobrinha verde crescendo no pé em horta doméstica"),
    "tomate": px("5626731/pexels-photo-5626731.jpeg", "Tomates vermelhos maduros no pé com folhas verdes"),
    "pimenta": px("13533594/pexels-photo-13533594.jpeg", "Mudas de pimenta crescendo saudáveis em vaso"),
    "morango": px("24740363/pexels-photo-24740363/free-photo-of-natureza-morangos-fruta-fruto.jpeg", "Morangos vermelhos maduros crescendo no jardim"),
    "alface": px("34633434/pexels-photo-34633434/free-photo-of-campo-de-alface-organica-exuberante-no-verao.jpeg", "Hortaliças folhosas verdes crescendo em canteiro de horta"),
    "canteiro-elevado": px("38843811/pexels-photo-38843811/free-photo-of-canteiros-elevados-exuberantes-com-vegetacao-variada.jpeg", "Canteiros elevados com hortaliças e temperos variados"),
    "rega-jardim": px("95215/pexels-photo-95215.jpeg", "Regador despejando água sobre plantas verdes do jardim"),
    "poda-jardim": px("5231138/pexels-photo-5231138.jpeg", "Tesoura de poda cuidando de planta no jardim"),

    # Plantas de casa
    "orquidea": px("2132186/pexels-photo-2132186.jpeg", "Orquídea florida em vaso cerâmico em ambiente interno"),
    "orquidea-rega": px("7461838/pexels-photo-7461838.jpeg", "Orquídeas e plantas de interior em vasos com regador"),
    "planta-rega": px("6912816/pexels-photo-6912816.jpeg", "Pessoa regando planta de interior em vaso com regador"),
    "samambaia": px("6264427/pexels-photo-6264427.jpeg", "Folhas verdes exuberantes de samambaia"),
    "plantas-janela": px("11861432/pexels-photo-11861432.jpeg", "Sala iluminada com variedade de plantas de casa em vasos perto da janela"),
    "plantas-pendentes": px("3965567/pexels-photo-3965567.jpeg", "Plantas pendentes e trepadeiras decorando ambiente interno"),
    "plantas-vasos": px("39823779/pexels-photo-39823779/free-photo-of-vibrant-indoor-potted-green-plants-in-garden.jpeg", "Plantas ornamentais verdes saudáveis em vasos dentro de casa"),
    "plantas-sol": px("40436955/pexels-photo-40436955/free-photo-of-sunlit-indoor-garden-with-lush-greenery.jpeg", "Plantas de casa recebendo claridade natural pela janela"),
    "plantas-colecao": px("7245621/pexels-photo-7245621.jpeg", "Coleção de folhagens tropicais em vasos dentro de casa"),
    "suculenta-cacto": px("39337485/pexels-photo-39337485/free-photo-of-assorted-succulents-and-cacti-in-pots.jpeg", "Suculentas e cactos cultivados em vasos pequenos"),
}


def pick_photo_key(sec: str, slug: str, h1: str):
    t = f"{slug} {h1}".lower()

    if sec in ("comparativos", "guias-de-compra"):
        if any(w in t for w in ["air fryer", "air-fryer", "fritadeira"]):
            return "air-fryer"
        if any(w in t for w in ["mop", "rodo", "vassoura", "esfreg"]):
            return "mop"
        if any(w in t for w in ["composteira", "bokashi", "humus", "húmus", "adubo", "terra vegetal", "substrato"]):
            return "composteira" if "composteira" in t else "composto"
        if any(w in t for w in ["geladeira", "refrigerador", "freezer", "frigobar"]):
            return "geladeira"
        if any(w in t for w in ["tv ", "tv-", "televis", "streaming", "soundbar"]):
            return "tv"
        if any(w in t for w in ["celular", "smartphone", "carregador", "power bank"]):
            return "celular"
        if any(w in t for w in ["impressora", "multifuncional"]):
            return "impressora"
        if any(w in t for w in ["notebook", "tablet", "computador", "monitor", "teclado", "mouse"]):
            return "notebook-tablet"
        if any(w in t for w in ["ventilador", "climatizador", "circulador"]):
            return "ventilador"
        if any(w in t for w in ["batedeira"]):
            return "batedeira"
        if any(w in t for w in ["liquidificador", "mixer", "processador", "multiprocessador"]):
            return "liquidificador"
        if any(w in t for w in ["chaleira", "bule"]):
            return "chaleira"
        if any(w in t for w in ["cafeteira", "café", "cafe"]):
            return "cafeteira-chaleira"
        if any(w in t for w in ["panela de press", "panela-de-press"]):
            return "panela-cozinha"
        if any(w in t for w in ["panela", "frigideira", "assadeira", "forma", "cuscuzeira", "tábua", "tabua", "faca", "talher", "escorredor"]):
            return "panelas"
        if any(w in t for w in ["pote", "mantimento", "marmita", "organizador de cozinha"]):
            return "despensa"
        if any(w in t for w in ["fogão", "fogao", "cooktop", "forno", "micro-ondas", "microondas", "coifa", "depurador", "sanduicheira", "grill", "torradeira"]):
            return "fogao-forno"
        if any(w in t for w in ["máquina de lavar", "maquina-de-lavar", "lava e seca", "tanquinho", "centrífuga", "secadora", "varal"]):
            return "lavanderia"
        if any(w in t for w in ["ferro ", "ferro-", "vaporizador", "steamer", "passadeira"]):
            return "ferro"
        if any(w in t for w in ["aspirador", "robô aspirador", "robo-aspirador"]):
            return "aspirador"
        if any(w in t for w in ["chuveiro", "ducha"]):
            return "chuveiro"
        if any(w in t for w in ["purificador", "filtro de barro", "filtro-de-barro", "bebedouro", "torneira"]):
            return "agua-filtro"
        if any(w in t for w in ["colchão", "colchao", "travesseiro", "lençol", "lencol", "edredom", "cobertor", "manta", "cama", "toalha"]):
            return "cama-lencol"
        if any(w in t for w in ["cortina", "persiana"]):
            return "cortina"
        if any(w in t for w in ["guarda-roupa", "armário", "armario", "sapateira", "cabide"]):
            return "guarda-roupa"
        if any(w in t for w in ["sofá", "sofa", "poltrona", "tapete", "piso", "rack", "estante", "mesa", "cadeira"]):
            return "sala-sofa"
        if any(w in t for w in ["bicicleta ergom", "bicicleta-ergom"]):
            return "fitness-bike"
        if any(w in t for w in ["esteira"]):
            return "fitness-esteira"
        if any(w in t for w in ["furadeira", "parafusadeira", "ferramenta"]):
            return "ferramenta-furadeira"
        if any(w in t for w in ["mangueira", "rega", "planta", "muda", "vaso"]):
            return "rega-jardim"
        return None

    if sec == "casa-e-limpeza":
        if any(w in t for w in ["planta", "mosquito", "vaso"]):
            return "plantas-vasos"
        if any(w in t for w in ["vidro", "espelho", "janela"]):
            return "vidro-janela"
        if any(w in t for w in ["cortina"]):
            return "cortina"
        if any(w in t for w in ["geladeira", "congelador", "freezer"]):
            return "geladeira"
        if any(w in t for w in ["air fryer", "air-fryer"]):
            return "air-fryer"
        if any(w in t for w in ["cafeteira"]):
            return "cafeteira-chaleira"
        if any(w in t for w in ["forno", "fogão", "fogao", "queimador", "coifa"]):
            return "fogao-forno"
        if any(w in t for w in ["ventilador"]):
            return "ventilador"
        if any(w in t for w in ["ferro de passar", "ferro-de-passar"]):
            return "ferro"
        if any(w in t for w in ["despensa"]):
            return "despensa-org" if "organizar" in t else "despensa"
        if any(w in t for w in ["armário da cozinha", "armario-da-cozinha", "cozinha pequena"]):
            return "despensa-prat"
        if any(w in t for w in ["guarda-roupa", "armário de roupas", "armario-de-roupas", "mofo de armário", "mofo-de-armario", "mofo-do-guarda-roupa"]):
            return "guarda-roupa"
        if any(w in t for w in ["colchão", "colchao", "travesseiro", "roupa de cama", "roupa-de-cama", "lençol", "lencol", "lençóis", "lencois"]):
            return "cama-lencol"
        if any(w in t for w in ["quarto"]):
            return "quarto-cama"
        if any(w in t for w in ["sofá", "sofa", "tapete", "carpete"]):
            return "sala-sofa"
        if any(w in t for w in ["cabos", "fios", "documentos"]):
            return "notebook"
        if any(w in t for w in ["lavanderia", "roupa", "mancha", "amarelado", "toalha", "tecido", "tênis", "tenis"]):
            return "lavanderia-roupas" if any(w in t for w in ["lavar", "lavanderia", "mancha", "amarelado"]) else "arara-roupas"
        if any(w in t for w in ["mofo", "banheiro", "box"]):
            return "banheiro-box"
        return None

    if sec == "jardinagem":
        if any(w in t for w in ["composteira", "compostagem"]):
            return "composteira"
        if any(w in t for w in ["composto", "terra", "solo", "substrato", "adub", "bokashi", "calcário", "calcario", "minhoca", "borra"]):
            return "composto"
        if any(w in t for w in ["alho"]):
            return "alho"
        if any(w in t for w in ["gengibre"]):
            return "gengibre"
        if any(w in t for w in ["cenoura"]):
            return "cenoura"
        if any(w in t for w in ["batata"]):
            return "batata"
        if any(w in t for w in ["abobrinha", "abóbora", "abobora"]):
            return "abobrinha"
        if any(w in t for w in ["tomate"]):
            return "tomate"
        if any(w in t for w in ["pimenta"]):
            return "pimenta"
        if any(w in t for w in ["morango"]):
            return "morango"
        if any(w in t for w in ["limão", "limao", "limoeiro"]):
            return "limoeiro"
        if any(w in t for w in ["hortelã", "hortela"]):
            return "hortela-vaso" if "vaso" in t else "hortela"
        if any(w in t for w in ["salsinha", "salsa", "coentro"]):
            return "salsinha"
        if any(w in t for w in ["cebolinha", "cheiro-verde"]):
            return "cebolinha-ervas"
        if any(w in t for w in ["alecrim", "tomilho", "orégano", "erva", "tempero"]):
            return "ervas-alecrim"
        if any(w in t for w in ["manjericão", "manjericao"]):
            return "manjericao"
        if any(w in t for w in ["couve", "alface", "rúcula", "rucula", "hortaliça"]):
            return "alface"
        if any(w in t for w in ["cacto", "suculenta"]):
            return "suculenta-cacto"
        if any(w in t for w in ["poda", "podar"]):
            return "poda-jardim"
        if any(w in t for w in ["rega", "gotejamento", "autoirrig", "água", "agua"]):
            return "rega-jardim"
        if any(w in t for w in ["canteiro", "horta", "apartamento", "varanda", "vaso", "vertical", "espaçamento", "rotação", "praga", "pulg", "formiga", "mudas", "semente", "sol", "chuva", "gato", "cachorro", "pássaro", "criança", "polinizador"]):
            return "canteiro-elevado"
        return None

    if sec == "plantas-de-casa":
        if any(w in t for w in ["orquídea", "orquidea"]):
            return "orquidea"
        if any(w in t for w in ["samambaia"]):
            return "samambaia"
        if any(w in t for w in ["cacto", "suculenta", "jade", "babosa", "aloe", "espada-de-são-jorge", "espada-de-sao-jorge"]):
            return "suculenta-cacto"
        if any(w in t for w in ["pendente", "jiboia", "jibóia", "hera", "colar", "dinheiro-em-penca"]):
            return "plantas-pendentes"
        if any(w in t for w in ["rega", "regar", "água", "agua", "inverno", "borrifar"]):
            return "planta-rega"
        if any(w in t for w in ["sol", "luz", "janela", "claridade", "sombra", "pouca luz", "pouca-luz"]):
            return "plantas-sol"
        if any(w in t for w in ["vaso", "trocar", "replant", "substrato", "raiz", "adub", "muda"]):
            return "plantas-vasos"
        if any(w in t for w in ["sala", "quarto", "banheiro", "cozinha", "apartamento", "cantinho"]):
            return "plantas-janela"
        # Folhagens tropicais / cuidados gerais em vaso (maranta, peperômia, zamioculca, lírio, etc.)
        return "plantas-colecao"

    return None


def update_article_photo(fpath: Path, img_src: str, og_url: str, alt: str, is_pool: bool):
    s = fpath.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r'<figure><img src="([^"]+)" alt="([^"]*)"', s)
    if not m:
        return False, "no_figure"
    old_src = m.group(1)
    if old_src == img_src:
        return False, "already_same"

    # 1. Replace <figure><img ...><figcaption>...</figcaption></figure>
    cap = (
        "Foto ilustrativa: Acervo Vitrine City"
        if is_pool
        else 'Foto ilustrativa: <a href="https://www.pexels.com" rel="noopener">Pexels</a>'
    )
    new_fig = f'<figure><img src="{img_src}" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
    s2, n_fig = re.subn(r"<figure><img[^>]+><figcaption>.*?</figcaption></figure>", new_fig, s, count=1)
    if n_fig == 0:
        return False, "figure_pattern_mismatch"

    # 2. Replace og:image
    s2 = re.sub(
        r'<meta property="og:image" content="[^"]+">',
        f'<meta property="og:image" content="{og_url}">',
        s2,
        count=1,
    )
    # 3. Replace JSON-LD "image": "..."
    s2 = re.sub(
        r'"image":\s*"[^"]+"',
        f'"image": "{og_url}"',
        s2,
        count=1,
    )

    fpath.write_text(s2, encoding="utf-8")
    return True, old_src


def update_section_indexes(swaps_by_sec: dict):
    idx_updates = 0
    for sec, mapping in swaps_by_sec.items():
        idx_path = PUBLIC_DIR / sec / "index.html"
        if not idx_path.exists():
            continue
        html = idx_path.read_text(encoding="utf-8", errors="ignore")
        changed_here = 0
        for rel_href, (img_src, alt) in mapping.items():
            pat = rf'(<a class="rel-card" href="{re.escape(rel_href)}"><img src=")[^"]+(" alt=")[^"]*(")'
            html2, n = re.subn(pat, rf"\g<1>{img_src}\g<2>{alt}\g<3>", html, count=1)
            if n:
                html = html2
                changed_here += 1
        if changed_here:
            idx_path.write_text(html, encoding="utf-8")
            idx_updates += changed_here
    return idx_updates


def update_sitemap_lastmod(urls: list, today_str: str) -> int:
    if not urls or not SITEMAP_PATH.exists():
        return 0
    url_set = set(urls)
    sm = SITEMAP_PATH.read_text(encoding="utf-8")
    updated = 0

    def repl(match):
        nonlocal updated
        loc = match.group(1).strip()
        if loc in url_set:
            updated += 1
            return f"<url>\n    <loc>{loc}</loc>\n    <lastmod>{today_str}</lastmod>\n  </url>"
        return match.group(0)

    sm2 = re.sub(r"<url>\s*<loc>([^<]+)</loc>\s*<lastmod>[^<]*</lastmod>\s*</url>", repl, sm)
    if sm2 != sm:
        SITEMAP_PATH.write_text(sm2, encoding="utf-8")
    return updated


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--report-json", required=True)
    ap.add_argument("--urls-out", required=True)
    args = ap.parse_args()

    ipe = Path("equipe/ordem-troca-fotos.md").read_text(encoding="utf-8")
    pipa = Path("equipe/ordem-troca-fotos-pipa.md").read_text(encoding="utf-8")
    casa = Path("comando/antigravity/results/2026-12-25-inspecao-visual-fotos.md").read_text(encoding="utf-8")

    sources = [
        ("ipe", re.findall(r"https://vitrinecity\.com/(?:jardinagem|plantas-de-casa)/[^\s|\)]+\.html", ipe)),
        ("pipa", re.findall(r"https://vitrinecity\.com/(?:comparativos|guias-de-compra)/[^\s|\)]+\.html", pipa)),
        ("antigravity_casa", re.findall(r"https://vitrinecity\.com/casa-e-limpeza/[^\s|\)]+\.html", casa)),
    ]

    targets = {}
    for src_name, ulist in sources:
        for u in ulist:
            if u not in targets:
                targets[u] = src_name

    swapped = []
    pending = []
    already = []
    by_sec = Counter()
    pending_by_sec = Counter()
    swaps_by_sec = {}

    for u in sorted(targets.keys()):
        rel = u.replace("https://vitrinecity.com/", "")
        sec, fname = rel.split("/", 1)
        fp = PUBLIC_DIR / rel
        if not fp.exists():
            pending.append({"url": u, "sec": sec, "source": targets[u], "reason": "arquivo não encontrado em app/public/"})
            pending_by_sec[sec] += 1
            continue
        s = fp.read_text(encoding="utf-8", errors="ignore")
        m_h1 = re.search(r"<h1>(.*?)</h1>", s)
        h1 = m_h1.group(1).strip() if m_h1 else fname
        key = pick_photo_key(sec, fname, h1)
        if not key:
            pending.append({"url": u, "sec": sec, "source": targets[u], "h1": h1, "reason": "tema específico sem foto dedicada verificada no banco atual (preservado para não forçar foto inadequada)"})
            pending_by_sec[sec] += 1
            continue

        img_src, og_url, alt, is_pool = BANK[key]
        ok, info = update_article_photo(fp, img_src, og_url, alt, is_pool)
        if ok:
            swapped.append({"url": u, "sec": sec, "source": targets[u], "h1": h1, "bank_key": key, "old_src": info, "new_src": img_src})
            by_sec[sec] += 1
            swaps_by_sec.setdefault(sec, {})[f"/{rel}"] = (img_src, alt)
        elif info == "already_same":
            already.append({"url": u, "sec": sec, "bank_key": key})
        else:
            pending.append({"url": u, "sec": sec, "source": targets[u], "h1": h1, "reason": f"estrutura HTML diferente ({info})"})
            pending_by_sec[sec] += 1

    idx_updates = update_section_indexes(swaps_by_sec)
    sm_updates = update_sitemap_lastmod([x["url"] for x in swapped], args.date)

    Path(args.urls_out).write_text("\n".join(x["url"] for x in swapped) + ("\n" if swapped else ""), encoding="utf-8")
    summary = {
        "total_targets": len(targets),
        "swapped_count": len(swapped),
        "already_ok_count": len(already),
        "pending_count": len(pending),
        "index_cards_updated": idx_updates,
        "sitemap_lastmod_updated": sm_updates,
        "swapped_by_sec": dict(by_sec),
        "pending_by_sec": dict(pending_by_sec),
        "pending": pending,
        "sample_swapped": swapped[:25],
    }
    Path(args.report_json).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"TARGETS: {len(targets)} | SWAPPED: {len(swapped)} | ALREADY: {len(already)} | PENDING: {len(pending)}")
    print("SWAPPED BY SEC:", dict(by_sec))
    print("PENDING BY SEC:", dict(pending_by_sec))
    print(f"INDEX CARDS UPDATED: {idx_updates} | SITEMAP UPDATED: {sm_updates}")


if __name__ == "__main__":
    main()
