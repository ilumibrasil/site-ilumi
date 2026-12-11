"""Compõe as fotos reais dos conjuntos ILUMI em paredes (fotos Unsplash), com luz e sombra do ambiente."""
import cv2, numpy as np, os, sys
W = '/mnt/user-data/uploads/Downloads/'
P = '/mnt/user-data/uploads/FOTOS DE PRODUTOS/'
OUT = '/home/claude/banners/out'
os.makedirs(OUT, exist_ok=True)
BW, BH = 1800, 1040

# linha: (parede, crop_y relativo 0..1 do centro, x relativo do produto no recorte, produto, altura relativa, luz (dx,dy), sobrepor?)
JOBS = {
 'i9':      ('bernard-hermant-u7VDgNGb78w-unsplash.jpg', .52, .50, 'I9/CONJUNTOS MONTADOS/94200-94201-94280.png', .40, (18, 22), False),
 'slim':    ('sergi-dolcet-escrig-aPzjUHIRgnI-unsplash.jpg', .40, .58, 'SLIM/CONJUNTOS MONTADOS/80200-80201-80280.png', .38, (-20, 18), False, .36),
 'lev':     ('elizaveta-shitikova-nK42uKQd_D0-unsplash.jpg', .55, .50, 'LEV/CONJUNTOS MONTADOS PT/872004.png', .40, (16, 20), False),
 'vivaz':   ('bahareh-moradian-mzBTIkHinRU-unsplash.jpg', .45, .50, 'VIVAZ/CONJUNTOS MONTADOS/78200-78201.png', .40, (14, 20), False),
 'stylus':  ('vino-li-55nuS2rUYmQ-unsplash.jpg', .50, .50, 'STYLUS/CONJUNTOS MONTADO/20200-20280-20201-20281.png', .40, (-18, 22), False),
 'safira':  ('zeynep-s-EvlMhRcT1b4-unsplash.jpg', .40, .50, 'SAFIRA/CONJUNTOS MONTADOS/22200-22280-22201.png', .40, (-16, 20), False),
 'sobrepor':('giorgio-trovato-P7KojDDFUio-unsplash.jpg', .55, .50, 'SOBREPOR/BOX/63200 - 63280 - 63201.png', .36, (-26, 30), True),
}

def recorte(img, cy):
    h, w = img.shape[:2]
    s = BW / w
    img = cv2.resize(img, (BW, int(round(h * s))), interpolation=cv2.INTER_AREA)
    h = img.shape[0]
    if h < BH:
        s2 = BH / h; img = cv2.resize(img, (int(BW * s2), BH), interpolation=cv2.INTER_CUBIC)
        x0 = (img.shape[1] - BW) // 2; return img[:, x0:x0 + BW]
    y0 = int(np.clip(cy * h - BH / 2, 0, h - BH))
    return img[y0:y0 + BH]

def compor(nome, job, ajuste=None):
    parede, cy, px, prod, hrel, (dx, dy), sobre = job[:7]; pyr = job[7] if len(job) > 7 else .47
    bg = cv2.imread(W + parede, cv2.IMREAD_COLOR)
    bg = recorte(bg, cy).astype(np.float32) / 255
    fg = cv2.imread(P + prod, cv2.IMREAD_UNCHANGED)
    ys, xs = np.where(fg[:, :, 3] > 10); fg = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    th = int(BH * hrel); tw = int(fg.shape[1] * th / fg.shape[0])
    fg = cv2.resize(fg, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    rgb, a = fg[:, :, :3], fg[:, :, 3:4]
    x0 = int(BW * px - tw / 2); y0 = int(BH * pyr - th / 2)
    # luz do ambiente: parede desfocada na área do produto, normalizada pelo trecho mais iluminado
    lum = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)
    ref = np.percentile(lum, 97)
    luz = cv2.GaussianBlur(bg, (0, 0), 7)[y0:y0 + th, x0:x0 + tw]
    fator = np.clip(luz / max(ref, 1e-3), 0, 1.2)
    # mantém neutralidade parcial (branco do produto não vira a cor da parede)
    cinza = fator.mean(axis=2, keepdims=True)
    fator = .55 * fator + .45 * cinza
    fator = .25 + .85 * fator
    rgb = np.clip(rgb * fator * 1.04, 0, 1)
    # leve desfoque para casar nitidez com a foto
    rgb = cv2.GaussianBlur(rgb, (0, 0), .6)
    # sombras
    A = np.zeros((BH, BW), np.float32); A[y0:y0 + th, x0:x0 + tw] = a[:, :, 0]
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    som_longa = cv2.GaussianBlur(cv2.warpAffine(A, M, (BW, BH)), (0, 0), 22 if not sobre else 26) * (.42 if not sobre else .55)
    Mc = np.float32([[1, 0, dx * .15], [0, 1, dy * .15 + 1]])
    som_contato = cv2.GaussianBlur(cv2.warpAffine(A, Mc, (BW, BH)), (0, 0), 3) * (.45 if not sobre else .6)
    som = np.clip(som_longa + som_contato, 0, .75)[..., None]
    cor_som = np.array([.10, .12, .14], np.float32)  # sombra levemente fria (BGR)
    out = bg * (1 - som) + bg * cor_som * som
    # produto
    reg = out[y0:y0 + th, x0:x0 + tw]
    out[y0:y0 + th, x0:x0 + tw] = rgb * a + reg * (1 - a)
    # grão da foto por cima de tudo para unificar
    ruido = np.random.default_rng(7).normal(0, .008, (BH, BW, 1)).astype(np.float32)
    out = np.clip(out + ruido, 0, 1)
    img = (out * 255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/linha-{nome}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 86, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    return img

if __name__ == '__main__':
    sel = sys.argv[1:] or list(JOBS)
    for n in sel:
        compor(n, JOBS[n]); print('ok', n)
