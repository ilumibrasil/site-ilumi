"""Separa as peças de um GLB exportado como uma malha só, usando o material de cada parte.
Uso: python3 separar_pecas.py entrada.glb saida.glb 'material=PECA,material=PECA,...'
Ex.: 'whitehighglossplastic=PLACA,lightgreyhighglossplastic=MONOBLOCO,mattegold=MONOBLOCO,mattechrome=PARAFUSO'
Só mexe nos nós cujo nome está na lista NOS (ou em todos, se vazio)."""
import json, struct, sys
src, dst, regra = sys.argv[1], sys.argv[2], dict(x.split('=') for x in sys.argv[3].split(','))
nos = sys.argv[4].split(',') if len(sys.argv) > 4 else []
b = open(src, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); binf = b[20 + L + 8:]
for i, n in enumerate(list(j['nodes'])):
    if 'mesh' not in n or (nos and not any(n.get('name', '').upper().startswith(k) for k in nos)): continue
    prs = j['meshes'][n['mesh']]['primitives']; grupos = {}
    for pr in prs:
        nome = regra.get(j['materials'][pr['material']]['name'])
        if not nome: raise SystemExit('material sem regra: ' + j['materials'][pr['material']]['name'])
        grupos.setdefault(nome, []).append(pr)
    n.pop('mesh'); filhos = n.setdefault('children', [])
    for nome, ps in grupos.items():
        j['meshes'].append({'name': nome, 'primitives': ps})
        j['nodes'].append({'name': nome + '^' + n.get('name', ''), 'mesh': len(j['meshes']) - 1}); filhos.append(len(j['nodes']) - 1)
    n['name'] = 'GRUPO ' + n.get('name', '')
    print('separado:', {k: len(v) for k, v in grupos.items()})
js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
open(dst, 'wb').write(b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(binf)) + struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(binf)) + b'BIN\0' + binf)
