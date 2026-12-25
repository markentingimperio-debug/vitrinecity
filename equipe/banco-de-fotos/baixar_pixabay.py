#!/usr/bin/env python3
"""Banco de fotos Vitrine City — fonte Pixabay (API gratuita, chave em .env).
Uso: python3 baixar_pixabay.py <slug-tema> <query-en> [n]
Mesmo padrão do baixar_tema.py: WebP 920px, pasta por tema, indice.csv.
"""
import csv, io, json, os, sys, urllib.parse, urllib.request
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "VitrineCityPhotoBank/1.0"}

def load_key():
    with open(os.path.join(BASE, ".env"), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("PIXABAY_API_KEY="):
                return line.strip().split("=", 1)[1]
    raise SystemExit("PIXABAY_API_KEY ausente em .env")

def main():
    slug, query = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    url = "https://pixabay.com/api/?" + urllib.parse.urlencode(
        {"key": load_key(), "q": query, "image_type": "photo",
         "orientation": "horizontal", "safesearch": "true", "per_page": n * 2})
    req = urllib.request.Request(url, headers=UA)
    data = json.load(urllib.request.urlopen(req, timeout=60))
    outdir = os.path.join(BASE, slug)
    os.makedirs(outdir, exist_ok=True)
    existentes = len([f for f in os.listdir(outdir) if f.endswith(".webp")])
    idx_path = os.path.join(BASE, "indice.csv")
    novo = not os.path.exists(idx_path)
    baixadas = 0
    with open(idx_path, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if novo:
            w.writerow(["arquivo", "tema", "titulo", "licenca", "fonte", "pagina_fonte", "usada_em"])
        for hit in data.get("hits", []):
            if baixadas >= n:
                break
            try:
                rq = urllib.request.Request(hit["largeImageURL"], headers=UA)
                raw = urllib.request.urlopen(rq, timeout=60).read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.width < 640:
                    continue
                if im.width > 920:
                    im = im.resize((920, int(im.height * 920 / im.width)), Image.LANCZOS)
                nome = f"{slug}-{existentes+baixadas+1:02d}.webp"
                im.save(os.path.join(outdir, nome), "WEBP", quality=82)
                w.writerow([f"{slug}/{nome}", slug, (hit.get("tags") or "")[:80],
                            "Pixabay Content License", hit.get("pageURL", ""), hit["largeImageURL"], ""])
                baixadas += 1
            except Exception as e:
                print("skip:", e, file=sys.stderr)
    print(f"{slug} (pixabay): {baixadas} fotos")

if __name__ == "__main__":
    main()
