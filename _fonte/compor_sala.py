"""Aplica as fotos reais dos conjuntos ILUMI em salas (fotos Unsplash), em escala real, com luz e sombra do ambiente."""
import cv2, numpy as np, os, sys
W = '/mnt/user-data/uploads/Downloads/'
P = '/mnt/user-data/uploads/FOTOS DE PRODUTOS/'
OUT = '/home/claude/banners/out_sala'
os.makedirs(OUT, exist_ok=True)
BW, BH = 1440, 832

# linha: foto, produto, centro da placa (x,y relativos à foto), altura da placa (fração da altura da foto),
#        largura do recorte (fração da largura da foto), deslocamento horizontal do recorte (fração do recorte; 0 = placa no centro)
# linha: foto, produto, centro da placa (x,y relativos à foto), altura real da placa (fração da altura da foto), placa no banner (fração da altura)
JOBS = {
 'i9':     ('pipcke-SZ-DsEZxzlg-unsplash.jpg', 'I9/CONJUNTOS MONTADOS/94200-94201-94280.png', (.325, .50), .031, .10),
 'slim':   ('naksha-banwao-xpSYoZ3fuw0-unsplash.jpg', 'SLIM/CONJUNTOS MONTADOS/80200-80201-80280.png', (.312, .60), .034, .10),
 'vivaz':  ('poojan-thanekar-XWRW66qiRp8-unsplash.jpg', 'VIVAZ/CONJUNTOS MONTADOS/78200-78201.png', (.64, .43), .030, .10),
 'stylus': ('aalo-lens-ugIfsN9l_q4-unsplash.jpg', 'STYLUS/CONJUNTOS MONTADO/20200-20280-20201-20281.png', (.705, .585), .024, .10),
 'lev':    ('ali-moradi-nhzhEZvhZ1M-unsplash.jpg', 'LEV/CONJUNTOS MONTADOS PT/872004.png', (.275, .51), .030, .11),
 'safira': ('naksha-banwao-nAFuA8t5K9Y-unsplash.jpg', 'SAFIRA/CONJUNTOS MONTADOS/22200-22280-22201.png', (.325, .565), .027, .10),
}

def compor(nome, job):
    foto, prod, (cx, cy), hfr, alvo = job
    off = 0
    img = cv2.imread(W + foto, cv2.IMREAD_COLOR)
    H, Wd = img.shape[:2]
    ch = int(min(hfr * H / alvo, H, Wd * BH / BW)); cw = int(ch * BW / BH)
    x0 = int(np.clip(cx * Wd - cw / 2 - off * cw, 0, Wd - cw)); y0 = int(np.clip(cy * H - ch * .42, 0, H - ch))
    crop = img[y0:y0 + ch, x0:x0 + cw]
    s = BW / cw
    bg = cv2.resize(crop, (BW, BH), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA).astype(np.float32) / 255
    # produto
    fg = cv2.imread(P + prod, cv2.IMREAD_UNCHANGED)
    ys, xs = np.where(fg[:, :, 3] > 10); fg = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    th = int(round(hfr * H * s)); tw = int(round(fg.shape[1] * th / fg.shape[0]))
    fg = cv2.resize(fg, (tw, th), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    rgb, a = fg[:, :, :3], fg[:, :, 3:4]
    px = int((cx * Wd - x0) * s - tw / 2); py = int((cy * H - y0) * s - th / 2)
    # luz local: parede ao redor da placa (anel), comparada ao ponto mais claro da cena
    lum = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)
    ref = np.percentile(lum, 99.5)
    pad = int(th * .6)
    reg = bg[max(py - pad, 0):py + th + pad, max(px - pad, 0):px + tw + pad]
    loc = reg.reshape(-1, 3).mean(0)
    luz = cv2.GaussianBlur(bg, (0, 0), max(th * .8, 4))[py:py + th, px:px + tw]
    fator = np.clip(luz / max(ref, 1e-3), 0, 1.25)
    cinza = fator.mean(axis=2, keepdims=True)
    fator = .35 * fator + .65 * cinza
    fator = np.clip(.42 + .78 * fator, 0, 1.08)
    rgb = np.clip(rgb * fator, 0, 1)
    # nitidez compatível com a foto ampliada
    rgb = cv2.GaussianBlur(rgb, (0, 0), max(.5, .35 * s))
    # sombras (luz de cima)
    A = np.zeros((BH, BW), np.float32); A[py:py + th, px:px + tw] = a[:, :, 0]
    som1 = cv2.GaussianBlur(cv2.warpAffine(A, np.float32([[1, 0, th * .03], [0, 1, th * .07]]), (BW, BH)), (0, 0), th * .10) * .38
    som2 = cv2.GaussianBlur(cv2.warpAffine(A, np.float32([[1, 0, 0], [0, 1, th * .015]]), (BW, BH)), (0, 0), th * .025) * .35
    som = np.clip(som1 + som2, 0, .6)[..., None]
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    pcx, pcy = px + tw / 2, py + th / 2
    d = np.sqrt(((xx - pcx) / BW) ** 2 + ((yy - pcy) / BW) ** 2)
    desf = cv2.GaussianBlur(bg, (0, 0), 3.2)
    m = np.clip((d - .10) / .30, 0, 1)[..., None]
    bg = bg * (1 - m) + desf * m
    vin = (1 - .26 * np.clip((d - .12) / .55, 0, 1) ** 1.3)[..., None]
    poca = (1 + .07 * np.exp(-(d / .09) ** 2))[..., None]
    bg = np.clip(bg * vin * poca, 0, 1)
    out = bg * (1 - som * .85)
    r = out[py:py + th, px:px + tw]
    out[py:py + th, px:px + tw] = rgb * a + r * (1 - a)
    ruido = np.random.default_rng(3).normal(0, .006, (BH, BW, 1)).astype(np.float32)
    out = np.clip(out + ruido, 0, 1)
    cv2.imwrite(f'{OUT}/linha-{nome}.jpg', (out * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 82, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    print(nome, 'placa', th, 'px de', BH, f'({th / BH:.0%})', 'escala', round(s, 2))

if __name__ == '__main__':
    for n in (sys.argv[1:] or JOBS):
        compor(n, JOBS[n])
