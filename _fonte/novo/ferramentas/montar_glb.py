"""Gera o GLB da I9 3T em pé, com animação de 'vista explodida' (placa, suporte e parafusos se afastam)."""
import json, struct, numpy as np, math, sys
src, dst = sys.argv[1], sys.argv[2]
b = open(src, 'rb').read()
L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); bin0 = b[28 + L:]
# raiz nova girando 90° em Z (peça em pé, como na parede)
# giro da raiz para deixar a frente em +Z e a peça em pé: 'z90' (export da I9) ou 'x90' (export da Slim/Lev: frente em +Y)
modo = sys.argv[3] if len(sys.argv) > 3 else 'z90'
eixo, ang = modo[0], math.radians(float(modo[1:]))
q = {'x': [math.sin(ang / 2), 0, 0, math.cos(ang / 2)], 'y': [0, math.sin(ang / 2), 0, math.cos(ang / 2)], 'z': [0, 0, math.sin(ang / 2), math.cos(ang / 2)]}[eixo]
roots = j['scenes'][0]['nodes']
j['nodes'].append({'name': 'RAIZ', 'rotation': q, 'children': roots}); ri = len(j['nodes']) - 1
j['scenes'][0]['nodes'] = [ri]
def mat(n):
    T = np.eye(4); T[:3, 3] = n.get('translation', [0, 0, 0])
    x, y, z, w = n.get('rotation', [0, 0, 0, 1]); R = np.eye(4)
    R[:3, :3] = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
    S = np.diag(list(n.get('scale', [1, 1, 1])) + [1])
    return np.array(n['matrix']).reshape(4, 4).T if 'matrix' in n else T @ R @ S
pai = {c: i for i, n in enumerate(j['nodes']) for c in n.get('children', [])}
def mundo(i):
    M = mat(j['nodes'][i])
    while i in pai: i = pai[i]; M = mat(j['nodes'][i]) @ M
    return M
# estados no tempo: 0 montado, 1 explodido, 2 montado, 3 monobloco isolado, 4 montado, 5 monobloco puxado para trás, 6 montado
EST = {'PLACA':    [0, .048, 0, .11, 0, 0, 0],
       'TAMPA':    [0, .062, 0, .125, 0, 0, 0],
       'SUPORTE':  [0, .022, 0, .085, 0, 0, 0],
       'PARAFUSO': [0, -.026, 0, .085, 0, 0, 0],
       'MONOBLOCO':[0, 0, 0, 0, 0, -.05, 0]}
desl = EST
extra = bytearray(); acc0 = len(j['accessors']); bv0 = len(j['bufferViews'])
def add(arr, tipo, minmax=False):
    global extra
    while len(extra) % 4: extra += b'\0'
    off = len(bin0) + ((4 - len(bin0) % 4) % 4) + len(extra)
    data = np.asarray(arr, np.float32).tobytes(); extra += data
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data)})
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(arr), 'type': tipo}
    if minmax: a['min'] = [float(np.min(arr))]; a['max'] = [float(np.max(arr))]
    j['accessors'].append(a); return len(j['accessors']) - 1
t = add([float(i) for i in range(7)], 'SCALAR', True)
canais, amostras = [], []
for i, n in enumerate(j['nodes']):
    nome = n.get('name', '')
    k = next((k for k in desl if nome.upper().startswith(k)), None)
    if not k or 'mesh' not in n and not n.get('children'): continue
    if 'matrix' in n:  # decompõe só a translação
        M = np.array(n['matrix']).reshape(4, 4).T; n.pop('matrix')
        n['translation'] = list(M[:3, 3])
        from numpy.linalg import norm
        s = [norm(M[:3, 0]), norm(M[:3, 1]), norm(M[:3, 2])]; R = M[:3, :3] / s
        w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2; n['rotation'] = [(R[2, 1]-R[1, 2])/(4*w), (R[0, 2]-R[2, 0])/(4*w), (R[1, 0]-R[0, 1])/(4*w), w]; n['scale'] = s
    t0 = np.array(n.get('translation', [0, 0, 0]), float)
    P = mundo(pai[i]) if i in pai else np.eye(4)
    # Z da frente no espaço da RAIZ: a raiz só gira em Z, então o eixo Z do modelo não muda
    inv = np.linalg.inv(P[:3, :3])
    out = add([list(t0 + inv @ np.array([0, 0, z])) for z in desl[k]], 'VEC3')
    amostras.append({'input': t, 'output': out, 'interpolation': 'LINEAR'})
    canais.append({'sampler': len(amostras) - 1, 'target': {'node': i, 'path': 'translation'}})
    print('anima', nome)
# material próprio da capa do monobloco (para deixá-la translúcida e mostrar os barramentos)
for nd in j['nodes']:
    if nd.get('name','').upper().startswith('MONOBLOCO') and 'mesh' in nd:
        for pr in j['meshes'][nd['mesh']]['primitives']:
            mt = j['materials'][pr['material']]
            if 'gold' not in mt.get('name', '') and 'chrome' not in mt.get('name', ''):
                novo = dict(mt); novo['name'] = 'monobloco-capa'; j['materials'].append(novo); pr['material'] = len(j['materials'])-1
j['animations'] = [{'name': 'estados', 'samplers': amostras, 'channels': canais}]
pad = (4 - len(bin0) % 4) % 4
binf = bin0 + b'\0' * pad + bytes(extra)
while len(binf) % 4: binf += b'\0'
j['buffers'][0]['byteLength'] = len(binf)
js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(binf)) + struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(binf)) + b'BIN\0' + binf
open(dst, 'wb').write(out)
