#!/usr/bin/env python3
"""Esteira do banco de fotos Vitrine City — Wikimedia Commons (CC/domínio público, sem chave).
Uso: python3 baixar_tema.py <slug-tema> <query> [n]
Baixa N fotos, converte pra WebP 920px, salva em <slug-tema>/ e registra em indice.csv.
"""
import csv, io, json, os, sys, urllib.parse, urllib.request
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "VitrineCityPhotoBank/1.0 (markentingimperio@gmail.com)"}

def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=60))

def main():
    slug, query = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    data = api({"action": "query", "format": "json", "generator": "search",
                "gsrsearch": f"filetype:bitmap {query}", "gsrnamespace": 6,
                "gsrlimit": n * 4, "prop": "imageinfo",
                "iiprop": "url|extmetadata", "iiurlwidth": 1024})
    pages = list((data.get("query") or {}).get("pages", {}).values())
    outdir = os.path.join(BASE, slug)
    os.makedirs(outdir, exist_ok=True)
    idx_path = os.path.join(BASE, "indice.csv")
    novo = not os.path.exists(idx_path)
    baixadas = 0
    with open(idx_path, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if novo:
            w.writerow(["arquivo", "tema", "titulo", "licenca", "fonte", "pagina_fonte", "usada_em"])
        for p in pages:
            if baixadas >= n:
                break
            try:
                ii = p["imageinfo"][0]
                lic = ((ii.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")
                if "CC BY-NC" in lic or "Noncommercial" in lic:
                    continue
                rq = urllib.request.Request(ii["thumburl"], headers=UA)
                raw = urllib.request.urlopen(rq, timeout=60).read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.width < 640 or im.height > im.width * 1.25:
                    continue
                if im.width > 920:
                    im = im.resize((920, int(im.height * 920 / im.width)), Image.LANCZOS)
                nome = f"{slug}-{baixadas+1:02d}.webp"
                im.save(os.path.join(outdir, nome), "WEBP", quality=82)
                w.writerow([f"{slug}/{nome}", slug, (p.get("title") or "")[:80], lic,
                            ii.get("descriptionurl", ""), ii["thumburl"], ""])
                baixadas += 1
            except Exception as e:
                print("skip:", e, file=sys.stderr)
    print(f"{slug}: {baixadas} fotos")

if __name__ == "__main__":
    main()
