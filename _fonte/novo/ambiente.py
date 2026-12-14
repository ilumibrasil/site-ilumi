"""Banners das linhas ILUMI: foto real do conjunto aplicada em close num ambiente interno (fotos Unsplash),
com luz do ambiente, sombra projetada e sombra de contato. A peça é o destaque do banner."""
import cv2, numpy as np, os, sys
A = '/home/claude/banners/amb/'
P = '/mnt/user-data/uploads/FOTOS DE PRODUTOS/'
OUT = '/home/claude/banners/out_amb'
os.makedirs(OUT, exist_ok=True)
BW, BH = 1440, 832

# ambiente, recorte (x0, y0, largura) na foto de 2400 px, peças [(arquivo, cx, cy)] em fração do banner,
# altura da peça (fração do banner), sombra (dx, dy) e força da luz local
ESPELHA = {'i9', 'stylus', 'lev'}
JOBS = {
 'i9':     ('nogueira2.jpg', (600, 40, 1800), [('I9/CONJUNTOS MONTADOS/94200-94201-94280.png', .705, .47)], .38, (8, 14), .6),
 'slim':   ('concreto.jpg', (400, 363, 1800), [('SLIM/CONJUNTOS MONTADOS/80200-80201-80280.png', .693, .335)], .34, (10, 14), .35),
 'lev':    ('ripado.jpg', (600, 0, 1800), [('LEV/CONJUNTOS MONTADOS BR/87200-87121.png', .71, .45), ('LEV/CONJUNTOS MONTADOS PT/872004.png', .87, .45)], .36, (8, 14), .6),
 'vivaz':  ('prateleira.jpg', (900, 520, 1500), [('VIVAZ/CONJUNTOS MONTADOS/78123-78124.png', .665, .47), ('/home/claude/banners/prod/vivaz-preta-781234.png', .845, .47)], .42, (12, 16), .72),
 'stylus': ('banco.jpg', (600, 200, 1800), [('STYLUS/CONJUNTOS MONTADO/20200-20280-20201-20281.png', .72, .40)], .40, (-10, 14), .8),
 'safira': ('verde.jpg', (120, 440, 1500), [('SAFIRA/CONJUNTOS MONTADOS/22200-22280-22201.png', .66, .44)], .42, (12, 16), .4),
}

def carrega(f):
    fg = cv2.imread(f if f.startswith('/') else P + f, cv2.IMREAD_UNCHANGED)
    if fg.shape[2] == 3:  # sem alfa: fundo branco vira transparente
        a = (255 - cv2.cvtColor(fg, cv2.COLOR_BGR2GRAY).clip(0, 255)); fg = np.dstack([fg, (a > 8).astype(np.uint8) * 255])
    ys, xs = np.where(fg[:, :, 3] > 10)
    return fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def compor(nome, job):
    amb, (cx0, cy0, cw), pecas, hrel, (dx, dy), forca = job
    src = cv2.imread(A + amb)
    if nome in ESPELHA: src = cv2.flip(src, 1)
    ch = int(round(cw * BH / BW))
    bg = cv2.resize(src[cy0:cy0 + ch, cx0:cx0 + cw], (BW, BH), interpolation=cv2.INTER_CUBIC if cw < BW else cv2.INTER_AREA)
    if nome == 'slim':  # apaga a tomada preta que existe na foto original
        g = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY); m = np.zeros_like(g)
        m[340:445, 960:1040] = (g[340:445, 960:1040] < 60).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((11, 11), np.uint8)); bg = cv2.inpaint(bg, m, 9, cv2.INPAINT_TELEA)
    bg = bg.astype(np.float32) / 255
    out = bg.copy()
    luzmap = cv2.GaussianBlur(bg, (0, 0), 60)
    ref = np.percentile(cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY), 99.5)
    camadas = []
    for f, px, py in pecas:
        fg = carrega(f)
        th = int(BH * hrel); tw = int(fg.shape[1] * th / fg.shape[0])
        fg = cv2.resize(fg, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        x0 = int(BW * px - tw / 2); y0 = int(BH * py - th / 2)
        camadas.append((fg, x0, y0, tw, th))
    # sombras de todas as peças
    Am = np.zeros((BH, BW), np.float32)
    for fg, x0, y0, tw, th in camadas: Am[y0:y0 + th, x0:x0 + tw] = np.maximum(Am[y0:y0 + th, x0:x0 + tw], fg[:, :, 3])
    longa = cv2.GaussianBlur(cv2.warpAffine(Am, np.float32([[1, 0, dx], [0, 1, dy]]), (BW, BH)), (0, 0), 18) * .45
    contato = cv2.GaussianBlur(cv2.warpAffine(Am, np.float32([[1, 0, dx * .12], [0, 1, dy * .12 + 1]]), (BW, BH)), (0, 0), 2.5) * .5
    som = np.clip(longa + contato, 0, .8)[..., None]
    out = out * (1 - som * .85)
    for fg, x0, y0, tw, th in camadas:
        rgb, a = fg[:, :, :3], fg[:, :, 3:4]
        luz = luzmap[y0:y0 + th, x0:x0 + tw] / max(ref, 1e-3)
        cinza = luz.mean(axis=2, keepdims=True)
        tint = .5 * luz + .5 * cinza                 # leva a cor da luz sem tingir demais o branco
        fator = (1 - forca) + forca * np.clip(tint * 1.25, .35, 1.15)
        r = np.clip(rgb * fator, 0, 1)
        # leve gradiente de luz de cima para baixo e vinheta suave na peça
        gy = np.linspace(1.03, .93, th, dtype=np.float32)[:, None, None]
        r = np.clip(r * gy, 0, 1)
        r = cv2.GaussianBlur(r, (0, 0), .5)
        reg = out[y0:y0 + th, x0:x0 + tw]
        out[y0:y0 + th, x0:x0 + tw] = r * a + reg * (1 - a)
    ruido = np.random.default_rng(3).normal(0, .007, (BH, BW, 1)).astype(np.float32)
    img = (np.clip(out + ruido, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/linha-{nome}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 86, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])

if __name__ == '__main__':
    for n in sys.argv[1:] or list(JOBS):
        compor(n, JOBS[n]); print('ok', n)
