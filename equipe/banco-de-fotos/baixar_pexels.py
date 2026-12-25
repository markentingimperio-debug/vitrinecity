#!/usr/bin/env python3
"""Banco de fotos Vitrine City — fonte Pexels (API gratuita, chave em .env).
Uso: python3 baixar_pexels.py <slug-tema> <query-en> [n]
Mesmo padrão: WebP 920px, pasta por tema, indice.csv.
"""
import csv, io, json, os, sys, urllib.parse, urllib.request
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))

def load_key():
    with open(os.path.join(BASE, ".env"), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("PEXELS_API_KEY="):
                return line.strip().split("=", 1)[1]
    raise SystemExit("PEXELS_API_KEY ausente em .env")

def main():
    slug, query = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
        {"query": query, "per_page": n * 2, "orientation": "landscape", "size": "large"})
    req = urllib.request.Request(url, headers={"Authorization": load_key(),
                                                "User-Agent": "VitrineCityPhotoBank/1.0"})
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
        for ph in data.get("photos", []):
            if baixadas >= n:
                break
            try:
                src = ph["src"]["large2x"] or ph["src"]["large"]
                rq = urllib.request.Request(src, headers={"User-Agent": "VitrineCityPhotoBank/1.0"})
                raw = urllib.request.urlopen(rq, timeout=60).read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.width < 640:
                    continue
                if im.width > 920:
                    im = im.resize((920, int(im.height * 920 / im.width)), Image.LANCZOS)
                nome = f"{slug}-{existentes+baixadas+1:02d}.webp"
                im.save(os.path.join(outdir, nome), "WEBP", quality=82)
                w.writerow([f"{slug}/{nome}", slug, (ph.get("alt") or "")[:80],
                            "Pexels License", ph.get("url", ""), src, ""])
                baixadas += 1
            except Exception as e:
                print("skip:", e, file=sys.stderr)
    print(f"{slug} (pexels): {baixadas} fotos")

if __name__ == "__main__":
    main()
