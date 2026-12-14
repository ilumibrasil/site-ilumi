"""Prepara o conteúdo extraído do site antigo (WordPress) para o gerador do site novo.
Entrada: /home/claude/antigo (conteudo.json, img/, arq/, mapa-img.json)
Saída:   gen/antigo.json, gen/assets/blog/*.jpg, gen/assets/arquivos/*.pdf"""
import json, os, re, html, unicodedata, shutil
from html.parser import HTMLParser
from PIL import Image

SRC = '/home/claude/antigo'
BASE = os.path.dirname(os.path.abspath(__file__))
IMG_OUT = os.path.join(BASE, 'assets', 'blog')
ARQ_OUT = os.path.join(BASE, 'assets', 'arquivos')
os.makedirs(IMG_OUT, exist_ok=True); os.makedirs(ARQ_OUT, exist_ok=True)

d = json.load(open(f'{SRC}/conteudo.json', encoding='utf-8'))
mimg = json.load(open(f'{SRC}/mapa-img.json'))
usadas = {}

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def chave(u):
    u = html.unescape(u).replace('http://', 'https://')
    for k in (u, u.replace('https://www.', 'https://'), u.replace('https://', 'https://www.')):
        if k in mimg: return k
    return None

def img_local(u):
    k = chave(u)
    if not k: return None
    nome = os.path.splitext(mimg[k])[0] + '.jpg'
    if nome not in usadas:
        im = Image.open(f'{SRC}/img/{mimg[k]}')
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA'); fundo = Image.new('RGB', im.size, 'white'); fundo.paste(im, mask=im.split()[3]); im = fundo
        else: im = im.convert('RGB')
        if im.width > 1400: im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
        im.save(f'{IMG_OUT}/{nome}', quality=80, optimize=True, progressive=True)
        usadas[nome] = im.size
    return 'assets/blog/' + nome

# ---------- limpeza do HTML do WordPress/Avada ----------
OK = {'p', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'a', 'img', 'strong', 'em', 'b', 'i', 'blockquote', 'figure', 'figcaption', 'table', 'thead', 'tbody', 'tr', 'td', 'th', 'iframe', 'br', 'hr'}
MAP = {'h1': 'h2', 'h5': 'h4', 'h6': 'h4', 'b': 'strong', 'i': 'em'}
class Limpa(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.o = []; s.pilha = []; s.skip = 0
    def handle_starttag(s, t, a):
        a = dict(a); t = MAP.get(t, t)
        if t in ('script', 'style', 'svg', 'button', 'form', 'noscript'): s.skip += 1; return
        if s.skip or t not in OK: return
        if t == 'img':
            src = a.get('data-orig-src') or a.get('src') or ''
            loc = img_local(src) if src and not src.startswith('data:') else None
            if loc:
                w, h = usadas[os.path.basename(loc)]
                s.o.append(f'<img src="@@R@@{loc}" alt="{html.escape(a.get("alt") or "")}" width="{w}" height="{h}" loading="lazy" decoding="async">')
            return
        if t == 'iframe':
            src = a.get('src') or ''
            if 'youtube' in src or 'youtu.be' in src:
                src = src.replace('http://', 'https://').split('?')[0]
                s.o.append(f'<div class="video"><iframe src="{html.escape(src)}" title="Vídeo" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
            return
        if t == 'a':
            href = a.get('href') or ''
            if not href or href.startswith('#') or 'profile/sceweb' in href: s.pilha.append(None); return
            s.o.append(f'<a href="{html.escape(href)}">'); s.pilha.append('a'); return
        if t in ('br', 'hr'): s.o.append(f'<{t}>'); return
        s.o.append(f'<{t}>'); s.pilha.append(t)
    def handle_endtag(s, t):
        t = MAP.get(t, t)
        if t in ('script', 'style', 'svg', 'button', 'form', 'noscript'): s.skip = max(0, s.skip - 1); return
        if s.skip or t not in OK or t in ('img', 'iframe', 'br', 'hr'): return
        # fecha o último aberto com esse nome
        for i in range(len(s.pilha) - 1, -1, -1):
            if s.pilha[i] == t or (t == 'a' and s.pilha[i] is None):
                x = s.pilha.pop(i)
                if x: s.o.append(f'</{x}>')
                return
    def handle_data(s, x):
        if not s.skip: s.o.append(html.escape(x, quote=False))

FALTAM = set()
def grande(h):
    def tr(m):
        href, img = m.group(1), m.group(2)
        if chave(href): return f'<a href="{href}">' + re.sub(r'(data-orig-src|src)="[^"]+"', lambda x: f'{x.group(1)}="{href}"', img) + '</a>'
        FALTAM.add(html.unescape(href)); return m.group(0)
    h = re.sub(r'<a[^>]*href="([^"]+wp-content/uploads/[^"]+\.(?:jpe?g|png|webp))"[^>]*>\s*(<img[^>]*>)\s*</a>', tr, h, flags=re.I)
    def mini(m):
        u = m.group(2); g = re.sub(r'-\d{2,4}x\d{2,4}(?=\.(?:jpe?g|png|webp)$)', '', u, flags=re.I)
        if g != u:
            if chave(g): return m.group(1) + g + '"'
            FALTAM.add(html.unescape(g))
        return m.group(0)
    return re.sub(r'((?:data-orig-src|src)=")([^"]+)"', mini, h)
def limpa(h):
    h = grande(h)
    p = Limpa(); p.feed(h)
    out = ''.join(p.o)
    out = re.sub(r'\s+', ' ', out)
    out = re.sub(r'<(p|h2|h3|h4|li|strong|em|a[^>]*)>\s*</\1?[a-z0-9]*>', '', out)
    for _ in range(3): out = re.sub(r'<(p|h2|h3|h4|strong|em|li)>\s*</(p|h2|h3|h4|strong|em|li)>', '', out)
    out = re.sub(r'(<br>\s*){2,}', '<br>', out)
    # imagens que só abriam a foto grande no WordPress: fica só a imagem
    out = re.sub(r'<a href="[^"]*wp-content/uploads/[^"]+\.(?:jpe?g|png|webp)">\s*(<img[^>]*>)\s*</a>', r'\1', out, flags=re.I)
    # sequência de 2+ fotos vira galeria
    IMG = r'<img [^>]*>'
    def gal(m):
        ims = re.findall(IMG, m.group(0))
        return f'<div class="post-gal" data-n="{min(len(ims), 4)}">' + ''.join(ims) + '</div>'
    out = re.sub(rf'(?:(?:<p>)?\s*{IMG}\s*(?:</p>)?\s*){{2,}}', gal, out)
    for _ in range(6): out = re.sub(r'</div>\s*(?:<br>\s*|<p>\s*</p>\s*)*<div class="post-gal" data-n="\d">', '', out)
    out = re.sub(r'<div class="post-gal" data-n="\d">((?:<img [^>]*>)+)</div>', lambda m: f'<div class="post-gal" data-n="{min(len(re.findall("<img", m.group(1))), 4)}">{m.group(1)}</div>', out)
    out = re.sub(r'^[^<]+', '', out)
    out = re.sub(r'<p>\s*<br>\s*', '<p>', out).replace('<br></p>', '</p>')
    return out.strip()

def texto(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()

SIGLAS = {'ILUMI', 'UNILUMI', 'SIPAT', 'ETEC', 'ANAMACO', 'ABREME', 'TOP', 'MIND', 'LED', 'USB', 'GPTW', 'ITF', 'W35', 'ABC', 'II', 'VI', 'LLE'}
def titulo(t):
    t = html.unescape(t).strip().replace('Ofical', 'Oficial').replace('TOF OF MIND', 'TOP OF MIND').replace('Batimap', 'Batimat')
    letras = [c for c in t if c.isalpha()]
    if letras and sum(c.isupper() for c in letras) / len(letras) > .8:
        ps = []
        for i, w in enumerate(t.split()):
            W = w.upper().strip('.,:!?')
            if W in SIGLAS: ps.append('UnILUMI' if W == 'UNILUMI' else w.upper())
            else: ps.append(w.capitalize() if i == 0 else w.lower())
        t = ' '.join(ps)
    return t

RENOMEIA = {'24320-2': 'tomada-baixa-media-e-alta', '2-encontro-de-clientes-ilumi-2': 'patrocinadora-oficial-itf-w35-2025', 'acao-de-natal-ilumi-2019-2': 'acao-de-natal-ilumi-2019',
            'feicon-batimap-2017': 'feicon-batimat-2017', 'tof-of-mind-2018-2019': 'top-of-mind-2018-2019', 'melhor-produto-do-ano-2': 'melhor-produto-do-ano-2020',
            'melhor-produto-do-ano': 'melhor-produto-do-ano-2019'}
TITULO_FIXO = {'melhor-produto-do-ano-2019': 'Melhor produto do ano 2019', 'melhor-produto-do-ano-2020': 'Melhor produto do ano 2020'}
NAO_POST = {'como-calcular-a-amperagem', 'calculadora-de-tomadas-e-interruptores'}   # eram as páginas das calculadoras
def tema(cats, slg):
    c = set(cats)
    if 'Prêmios' in c: return 'Prêmios'
    if 'E-Books' in c: return 'E-books'
    if 'Feiras e Eventos' in c: return 'Eventos'
    if 'Dicas para Decoração' in c and 'canaleta' not in slg: return 'Decoração'
    if 'Notícias' in c and not any(k in slg for k in ('amperagem', 'interruptor-bipolar', 'chuvas', 'acidentes', 'iluminacao-certa', 'economia', 'lampadas', 'tipos-de-lampadas')): return 'Notícias'
    return 'Dicas'

posts = []
for p in d['posts']:
    velho = p['url'].rstrip('/').split('/')[-1]
    if 'Linha do Tempo' in p['cats'] or velho in NAO_POST: continue
    corpo = limpa(p['html'])
    # o PDF dos e-books antigos não existe mais: tira o link quebrado
    corpo = re.sub(r'<a href="[^"]*ilumi_ebook_(?!construtoras\.pdf\.pdf)[^"]*">(.*?)</a>', r'\1', corpo)
    capa = img_local(p['img']) if p.get('img') else None
    if not capa:
        m = re.search(r'src="@@R@@([^"]+)"', corpo); capa = m.group(1) if m else None
    t = texto(corpo)
    resumo = (html.unescape(p.get('desc') or '') or t)[:180].rsplit(' ', 1)[0].strip(' ,.–-') + '…' if len(t) > 40 else ''
    posts.append({'antigo': velho, 'slug': RENOMEIA.get(velho, velho), 'titulo': TITULO_FIXO.get(RENOMEIA.get(velho, velho), titulo(p['titulo'])), 'data': (p['data'] or '')[:10],
                  'tema': tema(p['cats'], velho), 'capa': capa, 'resumo': resumo, 'html': corpo, 'palavras': len(t.split())})
posts.sort(key=lambda x: x['data'], reverse=True)

# ---------- páginas institucionais ----------
pg = {k: v['html'] for k, v in d['pages'].items()}
inst = {k: limpa(pg[k]) for k in ('canal-de-etica', 'politica-de-privacidade-2', 'politica-de-cookies', 'relatorio-de-transparencia', 'producao-da-ilumi-iso', 'projetos-2')}
# materiais de PDV: título, categoria e imagem de cada item das 2 páginas
pdv = []
for k in ('linha-materiais-pdv', 'linha-materiais-pdv/page/2'):
    for m in re.finditer(r'<li class="([^"]*post-card[^"]*)"[^>]*>(.*?)aria-label="([^"]+)"\s*>\s*<img[^>]*src="([^"]+)"', d['pages'][k]['html'], re.S):
        cls, _, ti, im = m.groups()
        cat = [c for c in cls.split() if c in ('banner', 'display', 'expositor', 'outros', 'totem')]
        pdv.append({'titulo': html.unescape(ti).strip(), 'img': img_local(im), 'cat': (cat or ['outros'])[0]})

# ---------- produtos antigos (para os redirecionamentos) ----------
prods = [{'antigo': p['url'].rstrip('/').split('/')[-1], 'sku': (p.get('sku') or '').strip(), 'titulo': p.get('titulo') or ''} for p in d['prods']]
mapas = {k: [u['loc'] for u in v] for k, v in d['sitemaps'].items()}

json.dump({'posts': posts, 'inst': inst, 'pdv': pdv, 'prods': prods, 'sitemaps': mapas}, open(os.path.join(BASE, 'antigo.json'), 'w', encoding='utf-8'), ensure_ascii=False)
for f in ('CATALOGO-DE-PRODUTOS-2026-2_compressed-1-1.pdf', 'ilumi_ebook_construtoras.pdf.pdf', 'certificado-iso-9001-ilumi.pdf'):
    shutil.copy(f'{SRC}/arq/{f}', ARQ_OUT + '/' + f)
json.dump(sorted(FALTAM), open('/home/claude/antigo/faltam.json', 'w'))
print(len(FALTAM), 'imagens grandes faltando')
print(len(posts), 'posts;', len(pdv), 'itens PDV;', len(usadas), 'imagens;', sum(os.path.getsize(f'{IMG_OUT}/{f}') for f in os.listdir(IMG_OUT)) // 1024 // 1024, 'MB')
from collections import Counter; print(Counter(p['tema'] for p in posts))
