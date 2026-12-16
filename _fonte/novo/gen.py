# -*- coding: utf-8 -*-
"""Gera o site estático da ILUMI a partir do Banco de Produtos.
Uso: python3 gen.py  -> pasta ./saida pronta para subir no servidor."""
import json, re, os, sys, shutil, unicodedata, html, datetime, hashlib, subprocess
BASE = os.path.dirname(os.path.abspath(__file__))   # pasta do gerador (_fonte no repositório)
sys.path.insert(0, BASE)
from reps import REPS

# ======================= CONFIGURAÇÃO DO BUILD =======================
TEL = '(19) 3572-2299'                     # telefone exibido
TEL_LINK = 'tel:+551935722299'
TEL_LD = '+55-19-3572-2299'
SITE = 'https://www.ilumi.com.br'
# produtos obsoletos (pedido do Marketing em 16/12/2026): não aparecem no site; o endereço antigo leva ao catálogo
OBSOLETOS = set('19094 62041 19120 19121 1913 19140 19141 19142 19143 1917 1918 1919 19200 19201 19210 19211 1922 19280 1933 1990 2263 16812 16973 1783 1784 1785 1787 1788 1789 1060K 9134 12121ECT 12260ECT IL0052 IL0053 1948 1953 1954 22400 2248 2249 2250 2251 268D 345B 444A 445B 18093 180941 1713PCT 620652 5604 2480 85027S'.split())
FORA_DO_SITE = ['CONECTOR DE ALAVANCA']   # produtos ativos que não aparecem no site (trecho do nome)          # domínio final (canonical, sitemap)
# Ordem igual à do catálogo impresso: ajuste aqui e gere de novo.
ORDEM_CATEGORIAS = ['Interruptores e Tomadas', 'Plugues e Adaptadores', 'Extensões e Filtros', 'Iluminação e Soquetes',
                    'Quadros e Caixas', 'Canaletas e Conexões', 'Acessórios de Instalação', 'Sensores e Relés']
ORDEM_LINHAS = ['I9', 'Slim', 'Lev', 'Vivaz', 'Stylus', 'Safira', 'Sobrepor', 'Flex', 'Pinos e Adaptadores', 'Caixas e Quadros', 'Canaletas', 'Iluminação', 'Eletrônica']
UNE_LINHA = {'Vivaz Preta': 'Vivaz', 'PPA': 'Pinos e Adaptadores'}       # linhas unificadas (a cor vira variação dentro da linha)
LINHAS_FORA_TI = {'Flex', 'Pinos e Adaptadores', 'Caixas e Quadros', 'Canaletas', 'Iluminação', 'Eletrônica'}
# produtos sem linha no Banco entram na linha de produto da sua categoria (como era no site antigo)
# correções de família do Banco (o ideal é corrigir também no cadastro)
CORRIGE_FAMILIA = {'9801': 'Interruptores e Tomadas', '9802': 'Interruptores e Tomadas'}   # condulete da linha I9
LINHA_POR_CAT = {'Extensões e Filtros': 'Flex', 'Plugues e Adaptadores': 'Pinos e Adaptadores', 'Quadros e Caixas': 'Caixas e Quadros',
                 'Canaletas e Conexões': 'Canaletas', 'Iluminação e Soquetes': 'Iluminação', 'Sensores e Relés': 'Eletrônica'}                  # linhas que não são de tomadas e interruptores (PPA = pinos e plugues)
# Fotos ambientadas das linhas (URL). Sem foto = fundo verde com o produto.
FOTO_PAINEL = {l: f'assets/linhas/painel-{l.lower()}.jpg' for l in ['I9', 'Slim', 'Lev', 'Vivaz', 'Stylus', 'Safira', 'Sobrepor']}   # recorte centrado na peça (faixas da home)
FOTO_LINHA = {'I9': 'assets/linhas/linha-i9.jpg', 'Slim': 'assets/linhas/linha-slim.jpg', 'Lev': 'assets/linhas/linha-lev.jpg',
              'Vivaz': 'assets/linhas/linha-vivaz.jpg', 'Stylus': 'assets/linhas/linha-stylus.jpg', 'Safira': 'assets/linhas/linha-safira.jpg',
              'Sobrepor': 'assets/linhas/linha-sobrepor.jpg'}
FRASE_LINHA = {'I9': 'Linhas retas, visual minimalista', 'Slim': 'Leveza em cada detalhe', 'Lev': 'Acabamento que se destaca',
               'Vivaz': 'Cantos suaves para todo ambiente', 'Stylus': 'Praticidade em monobloco', 'Safira': 'Clássica e versátil',
               'Sobrepor': 'Instale sem quebrar a parede'}
FOTO_FABRICA = 'assets/fabrica/fabrica-ilumi-leme-fachada.jpg'   # foto aérea (drone) da fábrica em Leme/SP
FOTOS_FABRICA = ['assets/fabrica/fabrica-ilumi-leme-fachada.jpg', 'assets/fabrica/fabrica-ilumi-leme-patio.jpg', 'assets/fabrica/fabrica-ilumi-leme-vista-aerea.jpg']   # uma foto de cada ângulo
IMG_RELATORIO = 'https://www.ilumi.com.br/wp-content/uploads/2024/03/imagem-scaled.jpg'  # gráfico do relatório de transparência e igualdade salarial
CATALOGO_PDF = 'https://www.ilumi.com.br/wp-content/uploads/2026/09/CATALOGO-DE-PRODUTOS-2026-2_compressed-1-1.pdf'
LOGO = SITE + '/assets/logo-ilumi.png'
RASTREIO = 'https://ilumi.acompanharentrega.com.br/'
AREA_REP = 'https://representantes.ilumi.com.br/'
BLOG = [
    ('Filtro de linha: proteja seus equipamentos', 'https://www.ilumi.com.br/filtro-de-linha/', 'https://www.ilumi.com.br/wp-content/uploads/2025/07/Filtro-de-Linha-ambientado.png', 'Quando usar um filtro de linha e como ele protege os aparelhos da sua casa.'),
    ('Tomada baixa, média e alta: qual a diferença?', 'https://www.ilumi.com.br/24320-2/', 'https://www.ilumi.com.br/wp-content/uploads/2025/07/unnamed.png', 'Entenda as alturas de tomada e onde usar cada uma.'),
    ('Qual a funcionalidade do prensa cabo?', 'https://www.ilumi.com.br/qual-a-funcionalidade-do-prensa-cabo/', 'https://www.ilumi.com.br/wp-content/uploads/2025/07/zzzz.jpg', 'Segurança e eficiência na conexão de cabos e plugues.'),
    ('Extensão elétrica: qual é a melhor escolha?', 'https://www.ilumi.com.br/extensao-eletrica-qual-e-a-melhor-escolha/', 'https://www.ilumi.com.br/wp-content/uploads/2023/05/Design-sem-nome-e1749144940955.png', 'Comprimento, cabo e corrente: como escolher a extensão certa.'),
]
SOCIAL = [('Instagram', 'https://instagram.com/ilumibrasil'), ('Facebook', 'https://facebook.com/ilumibrasil/'),
          ('YouTube', 'https://www.youtube.com/channel/UCVnuwuaRa-NgNoKFUPJpKjA'), ('LinkedIn', 'https://linkedin.com/company/ilumi-materiais-el%C3%A9tricos')]
# =====================================================================

# versão dos arquivos de estilo e script: muda quando o código muda, e o navegador baixa a versão nova (sem cache velho)
VER = hashlib.md5(b''.join(open(os.path.join(BASE, *f), 'rb').read() for f in (('assets', 'site.css'), ('assets', 'site.js'), ('explorar.py',)))).hexdigest()[:8]
OUT = os.environ.get('ILUMI_SAIDA', os.path.join(BASE, 'saida'))
BASE_URL = os.environ.get('ILUMI_BASE', '/')
PREVIA = os.environ.get('ILUMI_PREVIA') == '1'  # prévia: páginas com noindex  # caminho do site no servidor: '/' no domínio final, '/site-ilumi/' no GitHub Pages
DADOS = os.environ.get('ILUMI_DADOS', os.path.join(BASE, 'dados', 'data.raw'))  # export do Banco de Produtos (NÃO versionar: contém usuários)
HOJE = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s or ''), quote=True)
def json_seguro(x):
    """JSON para dentro de <script>: impede que um texto com </script> feche a tag."""
    return json.dumps(x, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')

d = json.load(open(DADOS, encoding='utf-8'))
IMG = {i['c']: i['url'] for i in d['imagens'] if i.get('url')}
MAIS = d.get('imgMais', {})
CERT = {c['c']: c for c in d['certificados']}
COR = d['linhas']
# 3D: definidos aqui no site (não seguem o Banco). Do Banco vêm só produtos, certificados e imagens.
L3D = {"I9": "https://3d.ilumi.com.br/i9-monobloco-3t", "Slim": "https://3d.ilumi.com.br/slim-monobloco-3t", "Lev": "https://3d.ilumi.com.br/lev-monobloco-3t", "Safira": "https://3d.ilumi.com.br/safira-monobloco-3t", "Vivaz": "https://3d.ilumi.com.br/vivaz-monobloco-3t-br", "Vivaz Preta": "https://3d.ilumi.com.br/vivaz-monobloco-3t-pr"}
L3D['I9'] = 'assets/3d/i9-monobloco-estados.glb'
L3D['Slim'] = 'assets/3d/slim-monobloco-estados.glb'
L3D['Lev'] = 'Branco=assets/3d/lev-branca-monobloco-estados.glb|Preto=assets/3d/lev-preta-monobloco-estados.glb'
L3D['Vivaz'] = 'Branco=assets/3d/vivaz-branca-monobloco-estados.glb|Preto=assets/3d/vivaz-preta-monobloco-estados.glb'
L3D['Vivaz Preta'] = 'Preto=assets/3d/vivaz-preta-monobloco-estados.glb|Branco=assets/3d/vivaz-branca-monobloco-estados.glb'
L3D['Stylus'] = 'assets/3d/stylus-monobloco-estados.glb'
L3D['Safira'] = 'assets/3d/safira-monobloco-estados.glb'   # cores: Nome=arquivo|Nome=arquivo. Todos no mesmo padrão da I9: em pé, frente em +Z, centralizados (apple3d/montar_glb.py)  # 3D nativo no site (model-viewer); as demais linhas ainda usam o visualizador externo

def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def drive_id(u):
    m = re.search(r'[?&]id=([\w-]+)', u or '') or re.search(r'/d/([\w-]+)', u or '')
    return m.group(1) if m else ''
FOTOS_LOCAIS = {f[:-5] for f in os.listdir(os.path.join(BASE, 'assets', 'fotos')) if f.endswith('.webp')}
def thumb(u, w=600):
    i = drive_id(u)
    if i in FOTOS_LOCAIS: return f'@@R@@assets/fotos/{i}.webp'
    return f'https://lh3.googleusercontent.com/d/{i}=w{w}' if i else (u or '')
def alt_url(u):
    i = drive_id(u); return f'https://drive.google.com/uc?export=view&id={i}' if i else ''

# ---------- nomes legíveis ----------
ABREV = {'CJ': 'Conjunto', 'C/': 'com', 'S/': 'sem', 'BR': 'Branco', 'PT': 'Preto', 'CZ': 'Cinza', 'BG': 'Bege', 'AZ': 'Azul',
         'VM': 'Vermelho', 'AM': 'Amarelo', 'VD': 'Verde', 'TR': 'Transparente', 'PCT': 'pacote', 'PCS': 'peças', 'PÇS': 'peças',
         'EMB': 'embalagem', 'ECON': 'econômica', 'INT': 'interruptor', 'SIMP': 'simples', 'PARAL': 'paralelo', 'TOM': 'tomada', 'MOD': 'módulo'}
ACENTO = {'tres': 'três', 'saidas': 'saídas', 'saida': 'saída', 'extensao': 'extensão', 'extensoes': 'extensões', 'conexao': 'conexão',
          'conexoes': 'conexões', 'padrao': 'padrão', 'botao': 'botão', 'femea': 'fêmea', 'cordao': 'cordão', 'protecao': 'proteção',
          'iluminacao': 'iluminação', 'instalacao': 'instalação', 'eletrico': 'elétrico', 'eletrica': 'elétrica', 'abracadeira': 'abraçadeira',
          'abracadeiras': 'abraçadeiras', 'quadrupla': 'quádrupla', 'quadruplo': 'quádruplo', 'unico': 'único', 'unica': 'única',
          'distribuicao': 'distribuição', 'plastico': 'plástico', 'presenca': 'presença', 'rele': 'relé', 'nao': 'não', 'metalico': 'metálico',
          'automatico': 'automático', 'automatica': 'automática', 'modulo': 'módulo', 'modulos': 'módulos', 'intermediario': 'intermediário',
          'economica': 'econômica', 'economico': 'econômico', 'ate': 'até', 'tensao': 'tensão', 'receptaculo': 'receptáculo', 'angulo': 'ângulo',
          'eletronico': 'eletrônico', 'eletronica': 'eletrônica', 'termica': 'térmica', 'multipla': 'múltipla', 'movel': 'móvel',
          'telefonica': 'telefônica', 'logico': 'lógico', 'logica': 'lógica', 'cabecote': 'cabeçote', 'bifasico': 'bifásico',
          'monofasico': 'monofásico', 'trifasico': 'trifásico', 'regua': 'régua', 'pino': 'pino', 'lampada': 'lâmpada', 'lampadas': 'lâmpadas',
          'temporizador': 'temporizador', 'campainha': 'campainha', 'mini': 'mini', 'protetor': 'protetor', 'vertical': 'vertical'}
KEEP = re.compile(r'^(\d.*|2P|3P|2P\+T|\d+A|\d+V~?|USB|LED|E27|E14|PVC|IP\d+|NBR|4X2|4X4|I9|PPA|RJ\d+|TV|DPS|NA|NF|PP|CDT|IDR|DR)$')
def nome(p):
    out = []
    for i, w in enumerate(re.sub(r'\s+', ' ', p['n']).strip().split(' ')):
        W = w.upper()
        if W == 'ILUMI': continue
        if W in ABREV: out.append(ABREV[W]); continue
        if re.match(r'^\d+([,.]\d+)?M$', W): out.append(w[:-1] + ' m'); continue
        if KEEP.match(W): out.append(W.replace('~', '').replace('4X', '4x')); continue
        l = w.lower(); l = ACENTO.get(l, l)
        out.append(l)
    s = ' '.join(out)
    for n in ['Slim', 'Stylus', 'Vivaz', 'Lev', 'Safira', 'Sobrepor', 'Monobloco', 'Branco', 'Preto', 'Cinza']:
        s = re.sub(r'\b' + n.lower() + r'\b', n, s)
    return (s[:1].upper() + s[1:]).replace('  ', ' ')

def fnum(v, dec=3):
    if isinstance(v, (int, float)):
        return f"{v:.{dec}f}".rstrip('0').rstrip('.').replace('.', ',')
    return str(v)

# ---------- produtos ----------
ordL = {l: i for i, l in enumerate(ORDEM_LINHAS)}
ordC = {c: i for i, c in enumerate(ORDEM_CATEGORIAS)}
PRODS = []
for idx, p in enumerate(d['produtos']):
    if p.get('situacao') != 'Ativo': continue
    if any(t in p['n'].upper() for t in FORA_DO_SITE): continue
    if p['c'] in OBSOLETOS: continue
    sp = {i: v for i, v in p.get('sp', [])}
    o = dict(c=p['c'], raw=p['n'], l=UNE_LINHA.get(p.get('linha', ''), p.get('linha', '')), f=p.get('familia', ''), k=p.get('categoria', ''), d=(p.get('desc') or '').strip(),
             ca=[x.strip(' •-\t') for x in (p.get('carac') or '').split('\n') if x.strip(' •-\t')], a=(p.get('aplic') or '').strip(),
             u=p.get('unidade', ''), ncm=p.get('ncm', ''), idx=idx)
    o['f'] = CORRIGE_FAMILIA.get(o['c'], o['f'])
    if not o['l']: o['l'] = LINHA_POR_CAT.get(o['f'], '')
    o['nome'] = nome(p)
    o['slug'] = slug(o['nome'] + ' ' + o['c'])[:90]
    o['url'] = f"produto/{o['slug']}/"
    o['img'] = IMG.get(p['c'], '')
    o['mais'] = [u for u in dict.fromkeys(MAIS.get(p['c'], [])) if u and u != o['img']]
    ficha = []
    if sp.get(7): ficha.append(('Código de barras (EAN)', str(sp[7]))); o['ean'] = re.sub(r'\D', '', str(sp[7]))
    dims = [sp.get(i) for i in (2, 3, 4)]
    if all(isinstance(x, (int, float)) and x for x in dims): ficha.append(('Dimensões com embalagem (C x L x A)', ' x '.join(fnum(x, 1) for x in dims) + ' mm'))
    elif sp.get(5): ficha.append(('Diâmetro com embalagem', fnum(sp[5], 1) + ' mm'))
    if sp.get(0): ficha.append(('Peso líquido', fnum(sp[0]) + ' kg'))
    if sp.get(1): ficha.append(('Peso bruto', fnum(sp[1]) + ' kg'))
    if sp.get(17): ficha.append(('Quantidade na caixa inner', fnum(sp[17], 0) + ' peças'))
    if sp.get(26): ficha.append(('Quantidade na caixa master', fnum(sp[26], 0) + ' peças'))
    o['ficha'] = ficha
    c = CERT.get(p['c'])
    o['cert'] = c if (c and c.get('url')) else None
    o['cert_obs'] = (c or {}).get('obs', '')
    PRODS.append(o)
PRODS.sort(key=lambda o: (ordC.get(o['f'], 99), ordL.get(o['l'], 50) if o['l'] else 60, o['idx']))

# ---------- variações de cor (um card por modelo) e atributos tirados do nome oficial ----------
import collections as _col
COR_TOK = {'BR': 'Branco', 'BRANCO': 'Branco', 'BRANCA': 'Branco', 'PT': 'Preto', 'PRETO': 'Preto', 'PRETA': 'Preto', 'CZ': 'Cinza', 'CINZA': 'Cinza',
           'BG': 'Bege', 'BEGE': 'Bege', 'AZ': 'Azul', 'AZUL': 'Azul', 'VM': 'Vermelho', 'VERMELHO': 'Vermelho', 'VERMELHA': 'Vermelho',
           'AM': 'Amarelo', 'AMARELO': 'Amarelo', 'VD': 'Verde', 'VERDE': 'Verde', 'TR': 'Transparente', 'TRANSPARENTE': 'Transparente',
           'MARROM': 'Marrom', 'GRAFITE': 'Grafite', 'DOURADO': 'Dourado'}
HEX = {'Branco': '#FFFFFF', 'Preto': '#1B1D1C', 'Cinza': '#8C918E', 'Bege': '#D8C8A6', 'Azul': '#1F5FBF', 'Vermelho': '#C62828', 'Amarelo': '#F2C200',
       'Verde': '#25AE13', 'Transparente': 'linear-gradient(135deg,#fff 45%,#cfd8d3 55%)', 'Marrom': '#6B4A2E', 'Grafite': '#4A4F4C', 'Dourado': '#C9A44C'}
_G = _col.OrderedDict()
for p in PRODS:
    ws = p['raw'].upper().split()
    cs = [COR_TOK[w] for w in ws if w in COR_TOK]
    p['cor'] = cs[-1] if cs else ''
    _G.setdefault((p['f'], p['k'], p['l'], ' '.join(w for w in ws if w not in COR_TOK)), []).append(p)
    n = p['raw'].upper()
    m = re.search(r'\b(\d+)\s?A\b', n); p['amp'] = m.group(1) + ' A' if m else ''
    m = re.search(r'\b(\d+(?:/\d+)?)\s?V(?:~|\b)', n); p['volt'] = m.group(1) + ' V' if m else ''
    p['polo'] = '2P+T' if re.search(r'2P\s?\+\s?T', n) else ''
    m = re.search(r'\b(\d)\s?(TOMADAS|SAIDAS|SAÍDAS)', n); p['saidas'] = m.group(1) if m else ''
GRUPOS = []
for ps in _G.values():
    if len(ps) > 1:
        for p in ps:
            if not p['cor']: p['cor'] = 'Branco'
    ps.sort(key=lambda p: ({'Branco': 0, 'Preto': 1, 'Cinza': 2}.get(p['cor'], 5), p['idx']))
    for p in ps: p['irmaos'] = ps
    GRUPOS.append(ps)
BYC = {p['c']: p for p in PRODS}
CATS = sorted({p['f'] for p in PRODS}, key=lambda c: ordC.get(c, 99))
LINHAS = [l for l in ORDEM_LINHAS if any(p['l'] == l for p in PRODS)] + sorted({p['l'] for p in PRODS if p['l'] and p['l'] not in ORDEM_LINHAS})
CAT_URL = {c: f'produtos/{slug(c)}/' for c in CATS}
LIN_URL = {l: f'linhas/{slug(l)}/' for l in LINHAS}
LINHAS_TI = [l for l in LINHAS if l not in LINHAS_FORA_TI]
def por_cat(c): return [p for p in PRODS if p['f'] == c]
def por_lin(l): return [p for p in PRODS if p['l'] == l]
def foto_de(lista, pref=None):
    for p in lista:
        if p['img'] and (pref is None or pref(p)): return p
    for p in lista:
        if p['img']: return p
    return None
TOT = len(PRODS)
CAT_TXT = {
    'Interruptores e Tomadas': 'Tomadas, interruptores, placas, módulos e conjuntos monobloco em várias linhas de acabamento.',
    'Plugues e Adaptadores': 'Plugues macho e fêmea, pinos, benjamins e adaptadores de tomada no padrão brasileiro.',
    'Extensões e Filtros': 'Extensões elétricas, filtros de linha, réguas e tomadas em barra para casa e escritório.',
    'Iluminação e Soquetes': 'Soquetes, bocais, plafons e receptáculos para lâmpadas E27.',
    'Quadros e Caixas': 'Quadros de distribuição e caixas de passagem para instalações elétricas.',
    'Canaletas e Conexões': 'Canaletas de PVC com e sem divisória e conexões para instalação aparente.',
    'Acessórios de Instalação': 'Abraçadeiras, conectores, protetores de tomada e acessórios para o eletricista.',
    'Sensores e Relés': 'Sensores de presença, relés fotoelétricos e automação simples de iluminação.',
}
# Ícones: traço da Lucide (ISC) e marcas da Simple Icons (CC0), guardados em icones.json
ICN = json.load(open(os.path.join(BASE, 'icones.json'), encoding='utf-8'))
def ico(n, s=18):
    if n in ('zap', 'whatsapp'):
        return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{ICN["marca"]["whatsapp"]}"/></svg>'
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICN["ui"][n]}</svg>'
def marca(n, s=18):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{ICN["marca"][n]}"/></svg>'
def icone(c):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICN["cat"].get(c, ICN["cat"]["Acessórios de Instalação"])}</svg>'


def meta_desc(s, n=155):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n: return s
    s = s[:n - 1]; s = s[:s.rfind(' ')]
    return s.rstrip(',;:. ') + '…'


# ---------- layout ----------

ATUAL = ' aria-current="page"'

LAZY = 'loading="lazy" '



ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#organizacao", "name": "ILUMI Materiais Elétricos",
       "legalName": "ILUMI Indústria e Comércio Ltda.", "url": SITE + "/", "logo": LOGO, "foundingDate": "1998", "taxID": "04.081.167/0001-85",
       "telephone": TEL_LD, "sameAs": [u for _, u in SOCIAL],
       "address": {"@type": "PostalAddress", "streetAddress": "Rua Fábio Franzo, 230 – Distrito Industrial Paulo Kinock", "addressLocality": "Leme",
                   "addressRegion": "SP", "postalCode": "13612-390", "addressCountry": "BR"}}
def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + '/' + u} for i, (n, u) in enumerate(items)]}
def migalha(items, R):
    return '<nav class="migalha" aria-label="Você está em">' + ' <span aria-hidden="true">›</span> '.join(
        (f'<a href="{R}{u}">{E(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{E(n)}</span>') for i, (n, u) in enumerate(items)) + '</nav>'

SITEMAP = []
def add(url, prio='0.6'): SITEMAP.append((url, prio))

# ======================= HOME =======================


# ======================= PRODUTOS =======================


FAQ_TOMADA = [('Qual a diferença entre tomada de 10 A e 20 A?', 'A tomada de 20 A suporta correntes maiores e tem furos mais largos, para plugues de pinos de 4,8 mm. A de 10 A recebe plugues de pinos de 4,0 mm. Aparelhos de maior potência, como micro-ondas e air fryer, costumam usar plugue de 20 A.'),
              ('O que é uma tomada monobloco?', 'É o conjunto que já vem montado, com placa, suporte e módulos em uma única peça, o que agiliza a instalação.'),
              ('As tomadas ILUMI seguem o padrão brasileiro?', 'Sim. As tomadas e plugues ILUMI seguem o padrão brasileiro de plugues e tomadas da NBR 14136, e os itens que exigem certificação têm certificado INMETRO disponível na página de cada produto.')]






# ======================= REPRESENTANTES =======================
def canal(r):
    t = (r[0] + ' ' + r[2]).lower()
    if 'alimentar' in t or 'additar' in t or 'zanatta' in t: return 'alimentar'
    if 'construtora' in t or 'engenharia' in t or 'engemais' in t: return 'engenharia'
    return 'varejo'
seen, REPS_OK = set(), []
for r in REPS:
    k = (r[3], (r[5] or r[4]).lower())
    if k in seen: continue
    seen.add(k)
    REPS_OK.append({'n': r[0], 'p': r[1], 'r': r[2], 'u': r[3], 't': r[4], 'e': r[5], 'c': canal(r)})
UFN = {'AC': 'Acre', 'AL': 'Alagoas', 'AM': 'Amazonas', 'AP': 'Amapá', 'BA': 'Bahia', 'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo', 'GO': 'Goiás',
       'MA': 'Maranhão', 'MG': 'Minas Gerais', 'MS': 'Mato Grosso do Sul', 'MT': 'Mato Grosso', 'PA': 'Pará', 'PB': 'Paraíba', 'PE': 'Pernambuco', 'PI': 'Piauí',
       'PR': 'Paraná', 'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte', 'RO': 'Rondônia', 'RR': 'Roraima', 'RS': 'Rio Grande do Sul', 'SC': 'Santa Catarina',
       'SE': 'Sergipe', 'SP': 'São Paulo', 'TO': 'Tocantins'}
MAPA = json.load(open(os.path.join(BASE, 'mapa_br.json'), encoding='utf-8'))

def representantes():
    R = '../'
    paths = ''.join(f'<path class="uf" data-uf="{k.upper()}" d="{v}" tabindex="0" role="button"><title>{UFN[k.upper()]}</title></path>' for k, v in MAPA.items())
    paths += '<circle class="uf" data-uf="DF" cx="309" cy="248" r="6" tabindex="0" role="button"><title>Distrito Federal</title></circle>'
    n = lambda c: sum(1 for r in REPS_OK if r['c'] == c)
    abas = ''.join(f'<button role="tab" type="button" id="aba-{k}" aria-controls="lista-reps" tabindex="{0 if k == "varejo" else -1}" data-canal="{k}" aria-selected="{str(k == "varejo").lower()}">{t}<small>{n(k)}</small></button>'
                   for k, t in [('varejo', 'Atacado | Varejo'), ('alimentar', 'Alimentar | U.D.'), ('engenharia', 'Engenharia')])
    nojs = ''.join(f'<li><b>{E(r["n"])}</b> ({r["u"]}): {E(r["r"])} {E(r["t"])}</li>' for r in REPS_OK)
    body = topo(R, [('Início', ''), ('Representantes', 'representantes/')], '', 'Encontre um representante ILUMI na sua região', f'{len(REPS_OK)} representantes em {len({r["u"] for r in REPS_OK})} estados. Escolha o canal de atendimento e clique no seu estado.') + f'''<div class="wrap reps-pg">
<div><div class="canais" role="tablist" aria-label="Canal de atendimento">{abas}</div></div>
<div class="rep-box">
<div class="mapa-w"><svg id="mapa-br" viewBox="-6 -4 472 476" role="group" aria-label="Mapa do Brasil por estado">{paths}</svg><div class="mapa-tip"></div>
<div class="mapa-leg"><span><i class="l0"></i>Sem representante</span><span><i class="l1"></i>1 a 2</span><span><i class="l2"></i>3 a 7</span><span><i class="l3"></i>8 ou mais</span></div>
<form class="busca-cidade" id="form-cidade"><label for="cidade-q" class="sr">Buscar por cidade</label><input id="cidade-q" placeholder="Ou busque pela cidade (ex.: Campinas)"><button class="btn btn-esc">Buscar</button></form></div>
<div class="lista-w" id="lista-reps" role="tabpanel" aria-labelledby="aba-varejo" aria-live="polite"><noscript><ul>{nojs}</ul></noscript></div>
</div>
<div class="bloco-esc"><div><h2>Quer revender ou representar a ILUMI?</h2><p>Envie seus dados pelo formulário comercial e nossa equipe entra em contato.</p></div><a class="btn btn-pri" href="https://www.ilumi.com.br/sac/" target="_blank" rel="noopener">Formulário comercial</a></div>
</div>
<script type="application/json" id="dados-reps">{json_seguro(REPS_OK)}</script>
<script type="application/json" id="dados-ufs">{json_seguro(UFN)}</script>'''
    add(page('representantes/', 'Representantes ILUMI | Encontre quem atende a sua região',
             f'Encontre o representante ILUMI do seu estado: atacado e varejo, canal alimentar e engenharia. {len(REPS_OK)} representantes em {len({r["u"] for r in REPS_OK})} estados.',
             body, 'representantes', [crumbs([('Início', ''), ('Representantes', 'representantes/')])]), '0.8')

# ======================= INSTITUCIONAL =======================
PROJETOS = [('Escola de Atletismo & Parkour', 'Lei de Incentivo PIE · Leme/SP', 'Atletismo e parkour para crianças e adolescentes, com acompanhamento de psicólogos e dentistas.'),
            ('Pequenos Grandes Leitores', 'PROAC', 'Biblioteca infantil com livros, brinquedos e jogos para crianças de até 8 anos.'),
            ('Seven Spheres', 'Lei de Incentivo ao Esporte', 'Jiu-jitsu e futebol de salão para jovens em situação de vulnerabilidade social.'),
            ('Casa do Vovô', 'Fundo Municipal do Idoso · Ribeirão Preto/SP', 'Acolhimento institucional de idosos.'),
            ('Projeto Cuidar – Hospital de Amor', 'Fundo da Criança e do Adolescente · Barretos/SP', 'Prevenção, tratamento e pesquisa do câncer infantojuvenil.'),
            ('Orquestra Jovem Alvorada', 'Fundo da Criança e do Adolescente', 'Instrumentos e formação musical para jovens.')]






exec(open(os.path.join(BASE, 'explorar.py'), encoding='utf-8').read())
# dados da ficha técnica em PDF (mesmo formato do Banco de Produtos)
FICHA_IMG = {r['c']: r['url'].strip() for r in d['imagens'] if str(r.get('url', '')).startswith('http')}
FICHA_CERT = {r['c']: r for r in d['certificados']}
FICHA_BASE = {'tema': {'destaque': (d.get('tema') or {}).get('destaque', '#149546')}, 'linhas': d.get('linhas') or {}}
exec(open(os.path.join(BASE, 'paginas.py'), encoding='utf-8').read())
exec(open(os.path.join(BASE, 'institucional.py'), encoding='utf-8').read())
# ======================= GERAR =======================
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT + '/assets')
for f in ('site.css', 'site.js', 'ficha.js', 'logo-ilumi.png', 'logo-ilumi-branco.png', 'selo-inmetro.png', 'favicon.png'): shutil.copy(os.path.join(BASE, 'assets', f), OUT + '/assets/' + f)
shutil.copytree(os.path.join(BASE, 'assets', 'linhas'), OUT + '/assets/linhas')
shutil.copytree(os.path.join(BASE, 'assets', 'fabrica'), OUT + '/assets/fabrica')
shutil.copytree(os.path.join(BASE, 'assets', 'historia'), OUT + '/assets/historia')
shutil.copytree(os.path.join(BASE, 'assets', 'fotos'), OUT + '/assets/fotos')
shutil.copytree(os.path.join(BASE, 'assets', 'blog'), OUT + '/assets/blog')
shutil.copytree(os.path.join(BASE, 'assets', 'premios'), OUT + '/assets/premios')
shutil.copytree(os.path.join(BASE, 'assets', 'fontes'), OUT + '/assets/fontes')
for _wp, _f in ARQ_WP.items():   # PDFs do WordPress no mesmo endereço de antes, para os links antigos continuarem funcionando
    os.makedirs(os.path.dirname(os.path.join(OUT, _wp)), exist_ok=True); shutil.copy(os.path.join(BASE, 'assets', 'arquivos', _f), os.path.join(OUT, _wp))
shutil.copytree(os.path.join(BASE, 'assets', '3d'), OUT + '/assets/3d')
shutil.copytree(os.path.join(BASE, 'assets', 'vendor'), OUT + '/assets/vendor')
open(OUT + '/assets/config.js', 'w', encoding='utf-8').write('''/* Configurações que podem ser trocadas sem gerar o site de novo */
window.ILUMI_CONFIG = {
  WHATSAPP: "",          /* número com DDI e DDD, só dígitos. Ex.: "5519999999999". Vazio = botões levam para Contato */
  /* Rastreamento (os mesmos do site antigo). Só carregam depois que o visitante aceita os cookies. Vazio = desligado */
  GOOGLE_TAG: "GT-NGWVPZR",   /* Google Analytics / Google tag (vinha do Site Kit no WordPress) */
  RD_STATION: "https://d335luupugsy2.cloudfront.net/js/loader-scripts/3b3d8475-7f25-4c03-ab4a-d48f61f36113-loader.js",  /* RD Station Marketing */
  NEWSLETTER_ACTION: "", /* URL do formulário da ferramenta de e-mail (RD Station, Mailchimp...). AINDA NÃO CONFIGURADO: vazio = o site avisa que as inscrições abrem em breve */
  /* E-mails que recebem os formulários do Fale conosco (serviço FormSubmit: no primeiro envio chega um e-mail de ativação para confirmar).
     Vazio = o formulário avisa que o envio está em configuração e mostra o telefone. */
  FORM_COMERCIAL: "",
  FORM_SAC: "",
  FORM_RH: "",
  TEL: "@TEL@",
  TEL_LINK: "@TEL_LINK@"
};
'''.replace('@TEL_LINK@', TEL_LINK).replace('@TEL@', TEL) + 'window.ILUMI_FICHA_BASE = ' + json.dumps(FICHA_BASE, ensure_ascii=False) + ';\n')
home(); produtos_index(); linhas_index(); representantes(); sobre(); esg(); blog(); contato(); ferramentas(); calc_tomadas(); documentos(); comparar(); institucionais()
for c in CATS: categoria(c)
for l in LINHAS: linha(l)
for p in PRODS: produto(p)
page('404.html', 'Página não encontrada | ILUMI', 'Página não encontrada.', '<section class="topo"><div class="wrap topo-w"><div class="topo-t"><p class="olho">Erro 404</p><h1>Página não encontrada</h1><p class="lead">O endereço pode ter mudado. Use a busca ou <a href="/produtos/">veja todos os produtos</a>.</p></div></div></section>', robots='noindex,follow')
# 404 fica na raiz: corrigir caminhos relativos para absolutos
t = open(OUT + '/404.html', encoding='utf-8').read().replace('data-root="./"', f'data-root="{BASE_URL}"').replace('href="./', f'href="{BASE_URL}').replace('src="./', f'src="{BASE_URL}').replace('href="/produtos/"', f'href="{BASE_URL}produtos/"')
open(OUT + '/404.html', 'w', encoding='utf-8').write(t)
gerar_dados()
# endereços antigos de linhas unificadas continuam funcionando (redireciona para a linha nova)
for _velha, _nova in UNE_LINHA.items():
    _d = os.path.join(OUT, 'linhas', slug(_velha)); os.makedirs(_d, exist_ok=True)
    open(os.path.join(_d, 'index.html'), 'w', encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><title>Linha {_nova} | ILUMI</title><link rel="canonical" href="{SITE}/{LIN_URL[_nova]}"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url=../{slug(_nova)}/"><a href="../{slug(_nova)}/">Linha {_nova}</a>')
open(OUT + '/assets/site.css', 'a', encoding='utf-8').write(XP_CSS)
open(OUT + '/assets/explorar.js', 'w', encoding='utf-8').write(XP_JS)
# compacta CSS e JS publicados (os originais legíveis ficam no gerador); sem esbuild, publica sem compactar
_esb = shutil.which('esbuild') or next((x for x in ('/opt/npm-tools/node_modules/esbuild/bin/esbuild', os.path.join(BASE, 'node_modules', '.bin', 'esbuild')) if os.path.exists(x)), None)
if _esb and os.environ.get('ILUMI_MINIFICA', '1') == '1':
    for _f in ('site.css', 'site.js', 'explorar.js', 'ficha.js'):
        _a = os.path.join(OUT, 'assets', _f)
        if os.path.exists(_a):
            _r = subprocess.run([_esb, _a, '--minify', '--target=es2020', '--allow-overwrite', '--outfile=' + _a, '--log-level=warning'], capture_output=True, text=True)
            if _r.returncode: print('esbuild falhou em', _f, _r.stderr[:300])
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'<url><loc>{E(u)}</loc><lastmod>{HOJE}</lastmod><priority>{pr}</priority></url>\n' for u, pr in SITEMAP) + '</urlset>\n'
open(OUT + '/sitemap.xml', 'w', encoding='utf-8').write(sm)
open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('redirecionamentos do site antigo:', redirecionamentos())
print(len(SITEMAP), 'páginas;', TOT, 'produtos;', sum(1 for p in PRODS if p['cert']), 'com INMETRO;', len(REPS_OK), 'reps',
      {c: sum(1 for r in REPS_OK if r['c'] == c) for c in ('varejo', 'alimentar', 'engenharia')})
