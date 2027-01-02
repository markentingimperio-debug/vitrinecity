#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runner das Loterias pra rodar no PC do Ricardo (IP residencial brasileiro).

Por quê no PC: a API oficial da Caixa (servicebus2.caixa.gov.br) bloqueia
com 403 (WAF Azion) tanto a VM do Ludo quanto o servidor Render — os dois
são IPs de datacenter fora do Brasil. Do PC (IP residencial BR) a chamada
direta responde, e o atualizar_loterias.py regenera as páginas.

O que faz, nesta ordem:
  1. git pull --ff-only (se falhar, aborta e registra — não publica por
     cima de base desatualizada);
  2. roda atualizar_loterias.py (mesma pasta);
  3. se app/public/loterias/ ou automacao/loterias/dados-loterias.json
     mudaram: commit + push (deploy key já configurada neste clone).
Log em execucao-pc.log (nesta pasta, ignorado pelo git via *.log).

Uso: python rodar_no_pc.py   (ou pelo atualizar-loterias-pc.bat)
"""
import os
import subprocess
import sys
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(BASE, "..", ".."))
LOG = os.path.join(BASE, "execucao-pc.log")
ALVOS = ["app/public/loterias", "automacao/loterias/dados-loterias.json"]


def log(msg):
    linha = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(linha)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(linha + "\n")


def rodar(cmd, **kw):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kw)


def main():
    log("=== rodada das loterias (PC) ===")
    r = rodar(["git", "pull", "--ff-only"])
    if r.returncode != 0:
        log(f"ABORTADO: git pull falhou: {(r.stderr or r.stdout).strip()[:300]}")
        return 1
    r = rodar([sys.executable, os.path.join(BASE, "atualizar_loterias.py")])
    for linha in (r.stdout or "").strip().splitlines():
        log("atualizador: " + linha)
    if r.returncode != 0:
        log(f"ABORTADO: atualizador saiu {r.returncode}: {(r.stderr or '').strip()[:300]}")
        return 1
    r = rodar(["git", "status", "--porcelain", "--"] + ALVOS)
    if not (r.stdout or "").strip():
        log("sem mudanca nas paginas/dados — nada a publicar.")
        return 0
    rodar(["git", "add", "--"] + ALVOS)
    r = rodar(["git", "commit", "-m",
               "Loterias: atualizacao automatica de resultados (rodada no PC)"])
    if r.returncode != 0:
        log(f"ABORTADO: commit falhou: {(r.stderr or r.stdout).strip()[:300]}")
        return 1
    r = rodar(["git", "push"])
    if r.returncode != 0:
        log(f"ABORTADO: push falhou: {(r.stderr or '').strip()[:300]}")
        return 1
    log("publicado: paginas de loterias atualizadas e enviadas (push OK).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
