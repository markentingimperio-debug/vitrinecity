#!/usr/bin/env python3
"""Publica os 480 do manifest em lotes via push_git.py (rota git/deploy key).
Uso: python3 qc500_push.py <lote_idx> <tam>  — checa o pendente da automacao RSS antes."""
import os, sys, json, subprocess, time

BASE = os.path.expanduser('~/workspace/vitrinecity-publish-work')
RADAR = os.path.join(BASE, 'producao-radar')
PERFIS = os.path.join(BASE, 'perfis-piloto')
PEND = os.path.join(PERFIS, 'automacao-pendente.json')

idx = int(sys.argv[1]); tam = int(sys.argv[2])
man = json.load(open(os.path.join(RADAR, 'qc500_manifest.json'), encoding='utf-8'))
lote = man[idx * tam:(idx + 1) * tam]
if not lote:
    print(json.dumps({'lote': idx, 'resultado': 'vazio'})); sys.exit(0)

# espera o pendente da automacao RSS ficar livre (max ~4 min)
for _ in range(8):
    p = json.load(open(PEND, encoding='utf-8'))
    if not p.get('arquivos') and not p.get('urls_novas'):
        break
    print('pendente RSS ocupado, aguardando 30s...', flush=True)
    time.sleep(30)
else:
    print(json.dumps({'lote': idx, 'resultado': 'bloqueado', 'motivo': 'automacao-pendente.json ocupado pela automacao RSS'}))
    sys.exit(1)

json.dump({'arquivos': [m['arquivo'] for m in lote],
           'urls_novas': [m['url'] for m in lote], 'tentativas': 0},
          open(PEND, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'lote {idx}: {len(lote)} paginas -> push_git.py', flush=True)
out = subprocess.run(['python3', os.path.join(PERFIS, 'push_git.py')],
                     capture_output=True, text=True, timeout=1200)
print(out.stdout[-2000:])
if out.returncode != 0:
    print('STDERR:', out.stderr[-1000:])
