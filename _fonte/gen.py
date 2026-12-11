# -*- coding: utf-8 -*-
"""Gera o site estático da ILUMI a partir do Banco de Produtos.
Uso: python3 gen.py  -> pasta ./saida pronta para subir no servidor."""
import json, re, os, sys, shutil, unicodedata, html, datetime
sys.path.insert(0, '/home/claude/site')
from reps import REPS

# ======================= CONFIGURAÇÃO DO BUILD =======================
SITE = 'https://www.ilumi.com.br'          # domínio final (canonical, sitemap)
# Ordem igual à do catálogo impresso: ajuste aqui e gere de novo.
ORDEM_CATEGORIAS = ['Interruptores e Tomadas', 'Plugues e Adaptadores', 'Extensões e Filtros', 'Iluminação e Soquetes',
                    'Quadros e Caixas', 'Canaletas e Conexões', 'Acessórios de Instalação', 'Sensores e Relés']
ORDEM_LINHAS = ['I9', 'Slim', 'Lev', 'Vivaz', 'Vivaz Preta', 'Stylus', 'Safira', 'Sobrepor', 'PPA']
MAIS_VENDIDOS = ['2634', '12300', '34014', '1416', '26331', '14011', '26330', '34002']
# Fotos ambientadas das linhas (URL). Sem foto = fundo verde com o produto.
FOTO_LINHA = {'I9': 'assets/linhas/linha-i9.jpg', 'Slim': 'assets/linhas/linha-slim.jpg', 'Lev': 'assets/linhas/linha-lev.jpg',
              'Vivaz': 'assets/linhas/linha-vivaz.jpg', 'Stylus': 'assets/linhas/linha-stylus.jpg', 'Safira': 'assets/linhas/linha-safira.jpg',
              'Sobrepor': 'assets/linhas/linha-sobrepor.jpg'}
FRASE_LINHA = {'I9': 'Linhas retas, visual minimalista', 'Slim': 'Leveza em cada detalhe', 'Lev': 'Acabamento que se destaca',
               'Vivaz': 'Cantos suaves para todo ambiente', 'Stylus': 'Praticidade em monobloco', 'Safira': 'Clássica e versátil',
               'Sobrepor': 'Instale sem quebrar a parede'}
FOTO_FABRICA = 'https://www.ilumi.com.br/wp-content/uploads/2024/03/imagem-scaled.jpg'
CATALOGO_PDF = 'https://www.ilumi.com.br/wp-content/uploads/2026/09/CATALOGO-DE-PRODUTOS-2026-2_compressed-1-1.pdf'
LOGO = 'https://www.ilumi.com.br/wp-content/uploads/2023/04/logo-ilumi-branco.png'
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

OUT = '/home/claude/gen/saida'
HOJE = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s or ''), quote=True)

d = json.load(open('/home/claude/src/data.raw', encoding='utf-8'))
IMG = {i['c']: i['url'] for i in d['imagens'] if i.get('url')}
MAIS = d.get('imgMais', {})
CERT = {c['c']: c for c in d['certificados']}
COR = d['linhas']
L3D = {k: v.split()[0] for k, v in d['linha3d'].items()}

def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def drive_id(u):
    m = re.search(r'[?&]id=([\w-]+)', u or '') or re.search(r'/d/([\w-]+)', u or '')
    return m.group(1) if m else ''
FOTOS_LOCAIS = {f[:-5] for f in os.listdir('/home/claude/gen/assets/fotos') if f.endswith('.webp')}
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
    sp = {i: v for i, v in p.get('sp', [])}
    o = dict(c=p['c'], raw=p['n'], l=p.get('linha', ''), f=p.get('familia', ''), k=p.get('categoria', ''), d=(p.get('desc') or '').strip(),
             ca=[x.strip(' •-\t') for x in (p.get('carac') or '').split('\n') if x.strip(' •-\t')], a=(p.get('aplic') or '').strip(),
             u=p.get('unidade', ''), ncm=p.get('ncm', ''), idx=idx)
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
BYC = {p['c']: p for p in PRODS}
CATS = sorted({p['f'] for p in PRODS}, key=lambda c: ordC.get(c, 99))
LINHAS = [l for l in ORDEM_LINHAS if any(p['l'] == l for p in PRODS)] + sorted({p['l'] for p in PRODS if p['l'] and p['l'] not in ORDEM_LINHAS})
CAT_URL = {c: f'produtos/{slug(c)}/' for c in CATS}
LIN_URL = {l: f'linhas/{slug(l)}/' for l in LINHAS}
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
ICONES = {
    'Interruptores e Tomadas': '<rect x="10" y="4" width="28" height="40" rx="4"/><rect x="16" y="11" width="16" height="10" rx="2"/><circle cx="24" cy="32" r="5"/><circle cx="22" cy="32" r=".8" fill="currentColor"/><circle cx="26" cy="32" r=".8" fill="currentColor"/>',
    'Plugues e Adaptadores': '<path d="M18 6v10M30 6v10"/><path d="M13 16h22v8a11 11 0 0 1-22 0z"/><path d="M24 35v9"/>',
    'Extensões e Filtros': '<rect x="6" y="18" width="36" height="12" rx="4"/><circle cx="15" cy="24" r="2.5"/><circle cx="24" cy="24" r="2.5"/><circle cx="33" cy="24" r="2.5"/><path d="M42 24c4 0 4 10-4 12"/>',
    'Iluminação e Soquetes': '<path d="M17 30a11 11 0 1 1 14 0v5H17z"/><path d="M18 39h12M20 43h8"/>',
    'Quadros e Caixas': '<rect x="8" y="6" width="32" height="36" rx="3"/><path d="M14 14h20M14 22h20"/><rect x="15" y="28" width="5" height="8"/><rect x="22" y="28" width="5" height="8"/><rect x="29" y="28" width="5" height="8"/>',
    'Canaletas e Conexões': '<path d="M4 18h40v14H4z"/><path d="M4 22h40M24 18v14"/>',
    'Acessórios de Instalação': '<path d="M30 8a8 8 0 0 0-9 11L8 32l8 8 13-13a8 8 0 0 0 11-9l-5 5-5-1-1-5z"/>',
    'Sensores e Relés': '<circle cx="24" cy="30" r="5"/><path d="M15 21a13 13 0 0 1 18 0M10 15a20 20 0 0 1 28 0"/>',
}
def icone(c): return f'<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONES.get(c, ICONES["Acessórios de Instalação"])}</svg>'

def meta_desc(s, n=155):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n: return s
    s = s[:n - 1]; s = s[:s.rfind(' ')]
    return s.rstrip(',;:. ') + '…'

def is_inmetro(p): return bool(p['cert'])

# ---------- layout ----------
def ico(n):
    I = {'busca': '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>', 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
         'caminhao': '<path d="M3 6h11v9H3zM14 9h4l3 3v3h-7"/><circle cx="7" cy="17" r="1.8"/><circle cx="17" cy="17" r="1.8"/>',
         'folha': '<path d="M5 19c0-8 6-14 15-14 0 9-6 15-14 15"/><path d="M5 19l7-7"/>', 'livro': '<path d="M4 5h7a3 3 0 0 1 3 3v11a2 2 0 0 0-2-2H4zM20 5h-4a3 3 0 0 0-3 3"/>',
         'fone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
         'pessoa': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>', 'zap': '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.9A8 8 0 1 1 21 12z"/>',
         'baixar': '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>', 'escudo': '<path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
         'gira': '<path d="M21 12a9 9 0 1 1-3-6.7"/><path d="M21 4v5h-5"/>', 'x': '<path d="M6 6l12 12M18 6L6 18"/>',
         'check': '<path d="M5 12l5 5 9-10"/>'}
    return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[n]}</svg>'

NAV = [('produtos/', 'Produtos', 'produtos'), ('linhas/', 'Linhas', 'linhas'), ('representantes/', 'Representantes', 'representantes'),
       ('sobre/', 'Sobre nós', 'sobre'), ('esg/', 'ESG', 'esg'), ('blog/', 'Blog', 'blog'), ('contato/', 'Contato', 'contato')]

def page(path, title, desc, body, atual='', ld=None, og_img='', extra_head='', robots='index,follow'):
    depth = path.count('/')
    R = '../' * depth or './'
    url = SITE + '/' + path
    ld = ld or []
    nav = ''.join(f'<a href="{R}{u}"{" aria-current=\"page\"" if k == atual else ""}>{t}</a>' for u, t, k in NAV)
    rodcats = ''.join(f'<a href="{R}{CAT_URL[c]}">{E(c)}</a>' for c in CATS[:6])
    redes = ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{n}</a>' for n, u in SOCIAL)
    h = f'''<!doctype html>
<html lang="pt-BR" data-root="{R}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="ILUMI Materiais Elétricos">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}">
{f'<meta property="og:image" content="{E(og_img)}">' if og_img else ''}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#073112">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://drive.google.com">
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/site.css">
<script>function ie(e){{var a=e.getAttribute('data-alt');if(a){{e.removeAttribute('data-alt');e.src=a;return}}var d=document.createElement('div');d.className='sem-foto';d.textContent='Foto em breve';e.replaceWith(d)}}</script>
{extra_head}
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)}
</head>
<body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<div class="barra-topo"><div class="wrap">
<span>Fábrica em Leme/SP · <a href="tel:+551935722299">(19) 3572-2299</a></span>
<nav aria-label="Acesso rápido"><a href="{RASTREIO}" target="_blank" rel="noopener">{ico('caminhao')}<b>Rastrear pedido</b></a><a href="{R}esg/">{ico('folha')}ESG</a><a href="{R}blog/">{ico('livro')}Blog</a><a href="{AREA_REP}" target="_blank" rel="noopener">{ico('pessoa')}Área do representante</a></nav>
</div></div>
<header class="topo"><div class="wrap">
<a class="logo" href="{R}" aria-label="ILUMI, página inicial"><img src="{R}assets/logo-ilumi.png" alt="ILUMI" width="132" height="32"></a>
<nav class="menu" id="menu" aria-label="Principal">{nav}</nav>
<div class="topo-acoes">
<button class="btn btn-ico" data-busca aria-label="Buscar produtos (atalho /)">{ico('busca')}</button>
<a class="btn btn-acc btn-catalogo" href="{CATALOGO_PDF}" target="_blank" rel="noopener">{ico('baixar')}Catálogo 2026</a>
<button class="btn btn-ico menu-btn" id="menu-btn" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu">{ico('menu')}</button>
</div></div></header>
<main id="conteudo">
{body}
</main>
<footer class="rodape"><div class="wrap">
<div class="rod-top">
<div class="marca"><img src="{R}assets/logo-ilumi-branco.png" alt="ILUMI" width="140" height="34" style="height:34px;width:auto"><p>Fabricante de material elétrico desde 1998. Tomadas, interruptores, extensões, plugues e adaptadores com gestão da qualidade ISO 9001, produzidos em Leme/SP.</p><div class="redes">{redes}</div></div>
<div><b>Produtos</b>{rodcats}<a href="{R}linhas/">Linhas de acabamento</a></div>
<div><b>Para você</b><a href="{R}representantes/">Encontrar representante</a><a href="{RASTREIO}" target="_blank" rel="noopener">Rastrear pedido</a><a href="{R}ferramentas/">Calculadora de amperagem</a><a href="{CATALOGO_PDF}" target="_blank" rel="noopener">Catálogo 2026 (PDF)</a><a href="{AREA_REP}" target="_blank" rel="noopener">Área do representante</a></div>
<div><b>A ILUMI</b><a href="{R}sobre/">Sobre nós</a><a href="{R}esg/">ESG e projetos sociais</a><a href="{R}blog/">Blog</a><a href="https://www.ilumi.com.br/canal-de-etica/" target="_blank" rel="noopener">Canal de ética</a><a href="https://www.ilumi.com.br/trabalhe-conosco/" target="_blank" rel="noopener">Trabalhe conosco</a></div>
<div><b>Atendimento</b><a href="tel:+551935722299">(19) 3572-2299</a><a href="{R}contato/">Fale conosco</a><a href="https://www.ilumi.com.br/politica-de-privacidade-2/" target="_blank" rel="noopener">Política de privacidade</a><a href="https://www.ilumi.com.br/relatorio-de-transparencia/" target="_blank" rel="noopener">Relatório de transparência</a></div>
</div>
<div class="rod-base"><span>ILUMI Indústria e Comércio Ltda. · CNPJ 04.081.167/0001-85 · Rua Fábio Franzo, 230 – Distrito Industrial Paulo Kinock – Leme/SP – CEP 13612-390</span><span>© {datetime.date.today().year} ILUMI</span></div>
</div></footer>
<div class="busca-ov" id="busca-ov" role="dialog" aria-modal="true" aria-label="Buscar produtos"><div class="busca-box">
<div class="busca-campo">{ico('busca')}<label for="busca-q" class="sr">Buscar produto por nome ou código</label><input id="busca-q" type="search" placeholder="Nome ou código do produto (ex.: 12300)" autocomplete="off"><button class="btn btn-ico" id="busca-fechar" aria-label="Fechar busca">{ico('x')}</button></div>
<div class="busca-res" id="busca-res"></div></div></div>
<a class="zap" data-wa="Olá! Vim pelo site da ILUMI." href="{R}contato/" aria-label="Falar com a ILUMI">{ico('zap').replace('width="18" height="18"', 'width="28" height="28"')}</a>
<script src="{R}assets/config.js"></script>
<script src="{R}assets/site.js" defer></script>
</body>
</html>'''
    dst = os.path.join(OUT, path, 'index.html') if path.endswith('/') or path == '' else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8').write(re.sub(r'(content="|"image": \["|"image": "|", ")@@R@@', lambda m: m.group(1) + SITE + '/', h).replace('@@R@@', R))
    return url

def img_tag(p, w=500, cls='', eager=False):
    if not p or not p['img']: return '<div class="sem-foto">Foto em breve</div>'
    return (f'<img src="{E(thumb(p["img"], w))}" data-alt="{E(alt_url(p["img"]))}" alt="{E(p["nome"])} ILUMI Ref. {E(p["c"])}" '
            f'{"" if eager else "loading=\"lazy\" "}decoding="async" referrerpolicy="no-referrer" onerror="ie(this)"{f" class={cls}" if cls else ""}>')

def selo(p):
    return '<span class="inmetro" title="Produto certificado INMETRO"><i>' + ico('check').replace('width="18" height="18"', 'width="12" height="12"').replace('currentColor', '#fff') + '</i>INMETRO</span>' if is_inmetro(p) else ''

def card(p, R, g=''):
    linha = f'<i class="dot" style="background:{COR.get(p["l"], "#ccc")}"></i>Linha {E(p["l"])} · ' if p['l'] else ''
    return (f'<a class="card" href="{R}{p["url"]}"{f" data-g={chr(34)}{E(g)}{chr(34)}" if g else ""}>{selo(p)}<div class="foto">{img_tag(p)}</div>'
            f'<span class="ref">REF. {E(p["c"])}</span><h3>{E(p["nome"])}</h3><span class="meta">{linha}{E(p["k"])}</span></a>')

ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#organizacao", "name": "ILUMI Materiais Elétricos",
       "legalName": "ILUMI Indústria e Comércio Ltda.", "url": SITE + "/", "logo": LOGO, "foundingDate": "1998", "taxID": "04.081.167/0001-85",
       "telephone": "+55-19-3572-2299", "sameAs": [u for _, u in SOCIAL],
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
def home():
    R = './'
    hero = BYC.get('94123') or foto_de(por_lin('I9'), lambda p: p['k'] == 'Conjunto')
    lin3d = [l for l in LINHAS if l in L3D and l != 'Vivaz Preta']
    botoes3d = ''.join(f'<button type="button" data-3d-linha="{E(L3D[l])}" data-href="{R}{LIN_URL[l]}" aria-pressed="{str(i == 0).lower()}">{E(l)}</button>' for i, l in enumerate(lin3d))
    pil = ''.join(f'<a class="pilula" href="{R}{CAT_URL[c]}">{icone(c)}<span>{E(c)}<small>{len(por_cat(c))} produtos</small></span></a>' for c in CATS)
    pn = paineis(R, [l for l in LINHAS if l in FOTO_LINHA])
    mv = ''.join(card(BYC[c], R) for c in MAIS_VENDIDOS if c in BYC)
    blog = ''.join(f'<a class="post" href="{u}"><div class="im"><img src="{E(im)}" alt="" loading="lazy"></div><div class="c"><h3>{E(t)}</h3><p>{E(x)}</p></div></a>' for t, u, im, x in BLOG)
    nreps = len(REPS_OK); nufs = len({r["u"] for r in REPS_OK})
    body = f'''
<section class="hero"><div class="wrap">
<div class="hero-txt">
<a class="selo-topo" href="{CATALOGO_PDF}" target="_blank" rel="noopener"><b>NOVO</b>Catálogo de produtos 2026 →</a>
<h1>Material elétrico que deixa a instalação <em>mais fácil.</em></h1>
<p class="lead">Fabricante de tomadas, interruptores, extensões, plugues e adaptadores em Leme/SP desde 1998. São {TOT} produtos com ficha técnica completa e gestão da qualidade ISO 9001.</p>
<form class="busca-hero" role="search" data-busca-form><label for="bh" class="sr">Buscar produto</label><input id="bh" placeholder="Nome ou código do produto (ex.: 12300)"><button class="btn btn-esc">Buscar</button></form>
<div class="hero-provas"><span>{ico('escudo')}ISO 9001</span><span>{ico('check')}Produtos certificados INMETRO</span><span>{ico('pessoa')}{nreps} representantes em {nufs} estados</span></div>
</div>
<div class="hero-3d">
<div class="palco" id="palco" data-3d="{E(L3D.get('I9', ''))}">
<button class="palco-capa" type="button" aria-label="Abrir modelo 3D interativo">{img_tag(hero, 900, eager=True) if hero else ''}</button>
<span class="palco-dica">{ico('gira')}Arraste para girar a peça</span>
</div>
<div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center"><div class="palco-linhas" aria-label="Escolha a linha em 3D">{botoes3d}</div><a class="lnk" style="color:#fff" id="palco-link" href="{R}{LIN_URL.get('I9', 'linhas/')}">Ver linha I9 →</a></div>
</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="sec-cab"><div><h2>Nossos produtos</h2><p>Escolha a categoria e veja códigos, fichas técnicas e certificados.</p></div><a class="lnk" href="{R}produtos/">Ver todos os {TOT} produtos →</a></div>
<div class="pilulas">{pil}</div>
</div></section>

<section class="sec" style="padding-top:24px"><div class="wrap">
<div class="sec-cab centro"><div><h2>Linhas de tomadas e interruptores</h2><p>Passe o mouse para conhecer cada linha.</p></div></div>
<div class="paineis">{pn}</div>
</div></section>

<section class="sec sec-verde"><div class="wrap">
<div class="sec-cab"><div><h2>Mais vendidos</h2><p>Os produtos ILUMI que mais saem nas lojas de todo o Brasil.</p></div><a class="lnk" href="{R}produtos/">Ver catálogo completo →</a></div>
<div class="grade2">{mv}</div>
</div></section>

<section class="ajuda ajuda-verde"><div class="wrap">
<div><h2>Precisa de ajuda?</h2><p>Fale com a nossa equipe ou baixe o catálogo completo de produtos.</p></div>
<div><a class="btn btn-esc" href="{R}contato/">Fale conosco</a><a class="btn btn-clr" href="{CATALOGO_PDF}" target="_blank" rel="noopener">{ico('baixar')}Baixar catálogo</a></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="sobre">
<div class="t"><span class="olho">Sobre nós</span><h2 class="tit">Feito no Brasil, desde 1998.</h2>
<p>A ILUMI nasceu em 1998, em uma garagem no bairro Morro Doce, em São Paulo. Em 2003 a fábrica foi para Leme, no interior paulista, onde estamos até hoje. Somos uma empresa 100% nacional, focada em inovação, qualidade e soluções em material elétrico.</p>
<p>Nosso propósito é estar presente nas casas com produtos que facilitem a vida das pessoas.</p>
<div class="numeros"><div><b>1998</b><span>ano de fundação</span></div><div><b>{TOT}</b><span>produtos ativos</span></div><div><b>ISO 9001</b><span>gestão da qualidade</span></div></div>
<a class="btn btn-esc" style="align-self:flex-start;margin-top:8px" href="{R}sobre/">Sobre nós</a></div>
<div class="f"><img src="{E(FOTO_FABRICA)}" alt="Fábrica da ILUMI em Leme, São Paulo" loading="lazy"></div>
</div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
{news_form()}
</div></section>

<section class="sec" style="padding-top:24px"><div class="wrap">
<div class="sec-cab"><div><h2>Blog</h2><p>Dicas de instalação, novidades e eventos da ILUMI.</p></div><a class="lnk" href="{R}blog/">Ver todos os posts →</a></div>
<div class="blog">{blog}</div>
</div></section>

<section class="sec" style="padding-top:24px"><div class="wrap">
<div class="destaques">
<a class="dest d-esc" href="{R}esg/"><span class="olho" style="color:var(--acc)">ESG</span><div><h3>Compromisso que vai além da fábrica</h3><p style="margin-top:10px">Projetos de esporte, leitura, saúde e cultura apoiados pela ILUMI, além de canal de ética e relatório de transparência.</p></div><span class="lnk" style="color:#fff">Conheça os projetos →</span></a>
<a class="dest d-acc" href="{RASTREIO}" target="_blank" rel="noopener"><span class="olho" style="color:#fff">Pedidos</span><div><h3>Rastreie seu pedido</h3><p style="margin-top:10px">Acompanhe a entrega da sua compra ILUMI em tempo real.</p></div><span class="lnk" style="color:#fff">{ico('caminhao')} Rastrear agora →</span></a>
<a class="dest d-clr" href="{R}representantes/"><span class="olho">Representantes</span><div><h3>Encontre o representante da sua região</h3><p style="margin-top:10px">Atacado e varejo, canal alimentar e engenharia em {nufs} estados.</p></div><span class="lnk">Ver no mapa →</span></a>
</div>
</div></section>'''
    ld = [ORG, {"@context": "https://schema.org", "@type": "WebSite", "name": "ILUMI Materiais Elétricos", "url": SITE + "/", "inLanguage": "pt-BR",
                "publisher": {"@id": SITE + "/#organizacao"}}]
    add(page('', 'ILUMI Materiais Elétricos | Tomadas, interruptores, extensões e adaptadores',
             f'Fabricante de material elétrico em Leme/SP desde 1998. Tomadas, interruptores, extensões, plugues e adaptadores com ISO 9001 e certificação INMETRO. {TOT} produtos.',
             body, '', ld, og_img=thumb(hero['img'], 1200) if hero else ''), '1.0')

def news_form():
    return '''<div class="news" id="fique-por-dentro"><div class="t"><h2>Fique por dentro!</h2><p>Receba lançamentos, catálogos e novidades por e-mail.</p></div>
<form data-news><label class="campo">Nome<input name="nome" autocomplete="name" placeholder="Seu nome" required></label>
<label class="campo">E-mail<input name="email" type="email" autocomplete="email" placeholder="Seu melhor e-mail" required></label>
<button class="btn btn-esc" style="min-height:50px">Inscrever</button>
<label class="aceite"><input type="checkbox" required>Aceito a <a href="https://www.ilumi.com.br/politica-de-privacidade-2/" target="_blank" rel="noopener">Política de Privacidade</a>. Dados usados para comunicação e marketing.</label>
<p class="form-msg" role="status"></p></form></div>'''

# ======================= PRODUTOS =======================
def cat_menu(R, atual):
    return ('<aside class="cat-menu" aria-label="Categorias"><h2>Produtos</h2>' + f'<a href="{R}produtos/"{" aria-current=page" if atual == "" else ""}>Todos<small>{TOT}</small></a>' +
            ''.join(f'<a href="{R}{CAT_URL[c]}"{" aria-current=page" if c == atual else ""}>{E(c)}<small>{len(por_cat(c))}</small></a>' for c in CATS) + '</aside>')

def produtos_index():
    R = '../'
    tiles = ''
    for c in CATS:
        hp = foto_de(por_cat(c))
        tiles += f'<a class="grupo" href="{R}{CAT_URL[c]}"><span class="th">{img_tag(hp, 300) if hp else ""}</span>{E(c)}<small>{len(por_cat(c))} produtos</small></a>'
    lt = ''
    for l in LINHAS:
        hp = foto_de(por_lin(l), lambda p: p['k'] == 'Conjunto')
        lt += f'<a class="grupo" href="{R}{LIN_URL[l]}"><span class="th">{img_tag(hp, 300) if hp else ""}</span>Linha {E(l)} ›<small>{len(por_lin(l))} itens</small></a>'
    banner_p = foto_de(por_lin('I9'), lambda p: p['k'] == 'Conjunto')
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Produtos', 'produtos/')], R)}
<div class="cat">{cat_menu(R, '')}<div class="cat-main">
<div class="banner">{img_tag(banner_p, 700, eager=True) if banner_p else ''}<div><h1>Produtos ILUMI</h1><p>{TOT} produtos de material elétrico com ficha técnica, código de barras e certificação. Escolha uma categoria ou linha.</p></div></div>
<h2 class="tit" style="font-size:24px;margin-top:36px">Categorias</h2><div class="grupos">{tiles}</div>
<h2 class="tit" style="font-size:24px;margin-top:28px">Linhas de acabamento</h2><div class="grupos">{lt}</div>
<div class="intro-seo"><h2>Material elétrico direto do fabricante</h2><p>A ILUMI fabrica em Leme/SP tomadas e interruptores de embutir e de sobrepor, plugues e adaptadores no padrão brasileiro (NBR 14136), extensões elétricas, filtros de linha, soquetes, canaletas, quadros e caixas de passagem. Cada produto tem página própria com código ILUMI, EAN, NCM, medidas da embalagem e, quando aplicável, o certificado INMETRO.</p></div>
</div></div></div>'''
    ld = [crumbs([('Início', ''), ('Produtos', 'produtos/')])]
    add(page('produtos/', f'Produtos ILUMI | {TOT} itens de material elétrico com ficha técnica',
             f'Catálogo ILUMI com {TOT} produtos: tomadas, interruptores, extensões, filtros de linha, plugues, adaptadores, soquetes, canaletas e quadros. Fichas técnicas e certificados.',
             body, 'produtos', ld), '0.9')

FAQ_TOMADA = [('Qual a diferença entre tomada de 10 A e 20 A?', 'A tomada de 20 A suporta correntes maiores e tem furos mais largos, para plugues de pinos de 4,8 mm. A de 10 A recebe plugues de pinos de 4,0 mm. Aparelhos de maior potência, como micro-ondas e air fryer, costumam usar plugue de 20 A.'),
              ('O que é uma tomada monobloco?', 'É o conjunto que já vem montado, com placa, suporte e módulos em uma única peça, o que agiliza a instalação.'),
              ('As tomadas ILUMI seguem o padrão brasileiro?', 'Sim. As tomadas e plugues ILUMI seguem o padrão brasileiro de plugues e tomadas da NBR 14136, e os itens que exigem certificação têm certificado INMETRO disponível na página de cada produto.')]

def categoria(c):
    R = '../../'
    ps = por_cat(c)
    if c == 'Interruptores e Tomadas':
        grupo = lambda p: ('Linha ' + p['l']) if p['l'] else p['k']
    else:
        grupo = lambda p: p['k'] or 'Outros'
    gs = []
    for p in ps:
        g = grupo(p)
        if g not in gs: gs.append(g)
    tiles = ''
    for g in gs:
        gp = [p for p in ps if grupo(p) == g]; hp = foto_de(gp, lambda p: p['k'] == 'Conjunto')
        tiles += f'<button type="button" class="grupo" data-grupo="{E(g)}" aria-pressed="false"><span class="th">{img_tag(hp, 300) if hp else ""}</span>{E(g)} ›<small>{len(gp)} itens</small></button>'
    cards = ''.join(card(p, R, grupo(p)) for p in ps)
    bp = foto_de(ps, lambda p: p['k'] == 'Conjunto')
    faq = FAQ_TOMADA if c == 'Interruptores e Tomadas' else []
    faq_html = ''.join(f'<h3>{E(q)}</h3><p>{E(a)}</p>' for q, a in faq)
    lin_links = ''
    if c == 'Interruptores e Tomadas':
        lin_links = '<p style="margin-top:14px">Linhas: ' + ', '.join(f'<a href="{R}{LIN_URL[l]}">{E(l)}</a>' for l in LINHAS if any(p["l"] == l for p in ps)) + '.</p>'
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Produtos', 'produtos/'), (c, CAT_URL[c])], R)}
<div class="cat">{cat_menu(R, c)}<div class="cat-main">
<div class="banner">{img_tag(bp, 700, eager=True) if bp else ''}<div><h1>{E(c)}</h1><p>{E(CAT_TXT.get(c, ''))} {len(ps)} produtos ILUMI.</p></div></div>
<div class="grupos" aria-label="Filtrar por grupo">{tiles}</div>
<div class="ferr"><label for="filtro-cat" class="sr">Filtrar nesta categoria</label><input id="filtro-cat" type="search" placeholder="Filtrar por nome ou código"><span id="cont-cat">{len(ps)} produtos</span></div>
<div class="grade" id="grade-cat">{cards}</div>
<div class="intro-seo"><h2>{E(c)} ILUMI</h2><p>{E(CAT_TXT.get(c, ''))} Todos os {len(ps)} itens são fabricados pela ILUMI em Leme/SP e têm página própria com código, EAN, NCM e dados de embalagem. Para comprar ou revender, <a href="{R}representantes/">fale com o representante da sua região</a>.</p>{lin_links}{faq_html}</div>
</div></div></div>'''
    ld = [crumbs([('Início', ''), ('Produtos', 'produtos/'), (c, CAT_URL[c])]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{c} ILUMI", "url": SITE + '/' + CAT_URL[c],
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(ps), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + '/' + p['url'], "name": p['nome']} for i, p in enumerate(ps[:100])]}}]
    if faq: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    add(page(CAT_URL[c], f'{c} | {len(ps)} produtos ILUMI', meta_desc(f'{c} ILUMI: {CAT_TXT.get(c, "")} {len(ps)} produtos com ficha técnica e certificado, direto do fabricante.'),
             body, 'produtos', ld, og_img=thumb(bp['img'], 1200) if bp else ''), '0.8')

def paineis(R, lista):
    pn = ''
    for i, l in enumerate(lista):
        ps = por_lin(l); hp = foto_de(ps, lambda p: p['k'] == 'Conjunto'); cor = COR.get(l, '#1A7043')
        if l in FOTO_LINHA:
            fundo = f"background-image:url('{R}{FOTO_LINHA[l]}')"; prodimg = ''
        else:
            fundo = f"background:radial-gradient(120% 90% at 70% 35%,{cor} 0%,#0F4A2B 70%)"
            prodimg = f'<img class="prod" src="{E(thumb(hp["img"], 700))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if hp else ''
        frase = FRASE_LINHA.get(l, f'{len(ps)} itens')
        pn += (f'<a class="painel{" ativo" if i == 0 else ""}" href="{R}{LIN_URL[l]}" aria-label="Linha {E(l)}: {E(frase)}"><span class="fundo" style="{fundo}"></span>{prodimg}<span class="grad"></span>'
               f'<span class="nome-v" aria-hidden="true">{E(l)}</span><span class="txt"><small>Linha {E(l)}</small><h3>{E(frase)}</h3><span class="btn">Ver mais</span></span></a>')
    return pn

def linhas_index():
    R = '../'
    pn = paineis(R, [l for l in LINHAS if l in FOTO_LINHA] + [l for l in LINHAS if l not in FOTO_LINHA])
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Linhas', 'linhas/')], R)}
<div class="pag-cab"><h1>Linhas ILUMI</h1><p>Tomadas, interruptores, placas e módulos organizados por linha de acabamento. Passe o mouse para conhecer cada uma.</p></div>
<div class="paineis" style="margin-top:28px">{pn}</div></div>'''
    add(page('linhas/', 'Linhas de tomadas e interruptores | ILUMI', meta_desc('Conheça as linhas de tomadas e interruptores ILUMI: ' + ', '.join(LINHAS) + '. Placas, módulos e conjuntos com ficha técnica.'),
             body, 'linhas', [crumbs([('Início', ''), ('Linhas', 'linhas/')])]), '0.7')

def linha(l):
    R = '../../'
    ps = por_lin(l)
    tipos = []
    for p in ps:
        if p['k'] not in tipos: tipos.append(p['k'])
    tiles = ''
    for t in tipos:
        tp = [p for p in ps if p['k'] == t]; hp = foto_de(tp)
        tiles += f'<button type="button" class="grupo" data-grupo="{E(t)}" aria-pressed="false"><span class="th">{img_tag(hp, 300) if hp else ""}</span>{E(t)} ›<small>{len(tp)} itens</small></button>'
    cards = ''.join(card(p, R, p['k']) for p in ps)
    hp = foto_de(ps, lambda p: p['k'] == 'Conjunto')
    u3 = L3D.get(l)
    palco = (f'<div class="hero-3d" style="max-width:560px;margin:28px 0 8px"><div class="palco" id="palco" data-3d="{E(u3)}"><button class="palco-capa" type="button" aria-label="Abrir modelo 3D">{img_tag(hp, 900) if hp else ""}</button>'
             f'<span class="palco-dica">{ico("gira")}Arraste para girar a peça</span></div></div>') if u3 else ''
    cats = sorted({p['f'] for p in ps}, key=lambda c: ordC.get(c, 99))
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Linhas', 'linhas/'), ('Linha ' + l, LIN_URL[l])], R)}
<div class="cat">{cat_menu(R, '')}<div class="cat-main">
<div class="banner" style="background:linear-gradient(110deg,#073112 0%,{COR.get(l, '#0F4A2B')} 140%)">{img_tag(hp, 700, eager=True) if hp else ''}<div><h1>Linha {E(l)}</h1><p>{len(ps)} itens da linha {E(l)}: {E(", ".join(t.lower() for t in tipos[:5]))}.</p></div></div>
{palco}
<div class="grupos">{tiles}</div>
<div class="ferr"><label for="filtro-cat" class="sr">Filtrar nesta linha</label><input id="filtro-cat" type="search" placeholder="Filtrar por nome ou código"><span id="cont-cat">{len(ps)} produtos</span></div>
<div class="grade" id="grade-cat">{cards}</div>
<div class="intro-seo"><h2>Linha {E(l)} ILUMI</h2><p>A linha {E(l)} reúne {len(ps)} itens ILUMI em {E(", ".join(c.lower() for c in cats))}. Cada peça tem página com código, EAN, medidas e certificado quando aplicável.{" Gire o modelo 3D acima para ver o acabamento de perto." if u3 else ""}</p></div>
</div></div></div>'''
    ld = [crumbs([('Início', ''), ('Linhas', 'linhas/'), ('Linha ' + l, LIN_URL[l])]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Linha {l} ILUMI", "url": SITE + '/' + LIN_URL[l],
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(ps), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + '/' + p['url']} for i, p in enumerate(ps[:100])]}}]
    add(page(LIN_URL[l], f'Linha {l} | Tomadas e interruptores ILUMI', meta_desc(f'Linha {l} ILUMI: {len(ps)} itens entre ' + ', '.join(t.lower() for t in tipos[:4]) + '. Veja fotos, fichas técnicas' + (' e o modelo 3D' if u3 else '') + '.'),
             body, 'linhas', ld, og_img=thumb(hp['img'], 1200) if hp else ''), '0.8')

def produto(p):
    R = '../../'
    fotos = [u for u in [p['img']] + p['mais'] if u]
    minis = ''.join(f'<button type="button" data-foto="{E(thumb(u, 1200))}" data-foto-alt="{E(alt_url(u))}" aria-pressed="{str(i == 0).lower()}" aria-label="Foto {i + 1}"><img src="{E(thumb(u, 160))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.visibility=\'hidden\'"></button>' for i, u in enumerate(fotos)) if len(fotos) > 1 else ''
    pri = (f'<img src="{E(thumb(fotos[0], 1200))}" data-alt="{E(alt_url(fotos[0]))}" alt="{E(p["nome"])} – ILUMI Ref. {E(p["c"])}" referrerpolicy="no-referrer" onerror="ie(this)" fetchpriority="high">' if fotos else '<div class="sem-foto">Foto em breve</div>')
    chips = f'<span class="chip esc">REF. {E(p["c"])}</span><button class="copiar" data-copiar="{E(p["c"])}">Copiar código</button>'
    if p['l']: chips += f'<a class="chip" href="{R}{LIN_URL[p["l"]]}"><i class="dot" style="background:{COR.get(p["l"], "#ccc")}"></i>Linha {E(p["l"])}</a>'
    chips += f'<a class="chip" href="{R}{CAT_URL[p["f"]]}">{E(p["f"])}</a>'
    resumo = p['d'] or f'{p["nome"]} fabricado pela ILUMI em Leme/SP.'
    tab = [('Código ILUMI', E(p['c'])), ('Categoria', E(p['f'] + ' · ' + p['k']))]
    if p['l']: tab.append(('Linha', E(p['l'])))
    if p['u']: tab.append(('Unidade de venda', E(p['u'])))
    if p['ncm']: tab.append(('NCM', E(p['ncm'])))
    tab += [(a, E(b)) for a, b in p['ficha']]
    if not p['cert']: tab.append(('Certificação', E(p['cert_obs'] or 'Consulte a ILUMI')))
    tabh = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in tab)
    cert = ''
    if p['cert']:
        c = p['cert']
        dl = ''.join(f'<dt>{a}</dt><dd>{E(b)}</dd>' for a, b in [('Certificado', c.get('num')), ('Norma', c.get('norma')), ('Emissão', c.get('emi')), ('Validade', c.get('val'))] if b)
        cert = (f'<div class="caixa cert"><span class="ic" data-selo>{ico("escudo").replace("width=\"18\" height=\"18\"", "width=\"34\" height=\"34\"")}</span><div style="flex:1;min-width:0"><h2>Certificado INMETRO</h2>'
                f'<p>Este produto possui certificação de conformidade INMETRO.</p><dl>{dl}</dl><a class="btn btn-esc" href="{E(c["url"])}" target="_blank" rel="noopener">Ver certificado</a></div></div>')
    car = ''.join(f'<li>{E(x)}</li>' for x in p['ca'])
    rel = [x for x in PRODS if x is not p and x['k'] == p['k'] and (x['l'] == p['l'] if p['l'] else x['f'] == p['f'])][:8]
    if len(rel) < 4: rel += [x for x in PRODS if x is not p and x['f'] == p['f'] and x not in rel][:8 - len(rel)]
    relh = ''.join(card(x, R) for x in rel)
    trilha = [('Início', ''), ('Produtos', 'produtos/'), (p['f'], CAT_URL[p['f']])] + ([('Linha ' + p['l'], LIN_URL[p['l']])] if p['l'] else []) + [(p['nome'], p['url'])]
    body = f'''<div class="wrap">{migalha(trilha, R)}
<article class="prod">
<div class="galeria"><div class="foto-pri" id="foto-pri">{selo(p)}{pri}</div><div class="minis">{minis}</div></div>
<div class="info">
<div class="chips">{chips}</div>
<h1>{E(p['nome'])}</h1>
<p class="resumo">{E(resumo)}</p>
<div class="acoes"><a class="btn btn-acc" href="{R}representantes/">Onde comprar</a><a class="btn btn-esc" data-wa="Olá! Quero um orçamento do produto ILUMI Ref. {E(p['c'])} – {E(p['nome'])}" href="{R}contato/">Pedir orçamento</a></div>
{cert}
{f'<section class="caixa"><h2>Características</h2><ul>{car}</ul></section>' if car else ''}
{f'<section class="caixa"><h2>Onde usar</h2><p>{E(p["a"])}</p></section>' if p['a'] else ''}
<section class="caixa"><h2>Ficha técnica</h2><table class="tab"><tbody>{tabh}</tbody></table></section>
</div></article>
{f'<section class="sec" style="padding-bottom:0"><div class="sec-cab"><h2>Produtos relacionados</h2></div><div class="grade">{relh}</div></section>' if relh else ''}
</div>'''
    prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": p['nome'], "sku": p['c'], "mpn": p['c'],
               "brand": {"@type": "Brand", "name": "ILUMI"}, "manufacturer": {"@id": SITE + "/#organizacao"},
               "category": p['f'] + ' > ' + p['k'], "url": SITE + '/' + p['url'], "description": resumo}
    if fotos: prod_ld['image'] = [thumb(u, 1200) for u in fotos[:5]]
    g = p.get('ean', '')
    if len(g) in (8, 12, 13, 14): prod_ld['gtin' + str(len(g))] = g
    if p['l']: prod_ld['additionalProperty'] = [{"@type": "PropertyValue", "name": "Linha", "value": p['l']}]
    if p['cert']: prod_ld.setdefault('additionalProperty', []).append({"@type": "PropertyValue", "name": "Certificação", "value": "INMETRO " + (p['cert'].get('num') or '')})
    title = f'{p["nome"]} | Ref. {p["c"]} | ILUMI'
    spec = ', '.join(x for x in re.findall(r'\b(2P\+T|2P|\d+A|\d+V|\d+(?:,\d+)? m)\b', p['nome']))
    desc = meta_desc(f'{p["nome"]} ILUMI (Ref. {p["c"]}). ' + (p['d'].split('. ')[0].rstrip('.') + '. ' if p['d'] else '') + ('Certificado INMETRO. ' if p['cert'] else '') + 'Ficha técnica, EAN e onde comprar.')
    add(page(p['url'], title, desc, body, 'produtos', [prod_ld, crumbs(trilha)], og_img=thumb(fotos[0], 1200) if fotos else ''), '0.7')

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
MAPA = json.load(open('/home/claude/site/mapa_br.json', encoding='utf-8'))

def representantes():
    R = '../'
    paths = ''.join(f'<path class="uf" data-uf="{k.upper()}" d="{v}" tabindex="0" role="button"><title>{UFN[k.upper()]}</title></path>' for k, v in MAPA.items())
    paths += '<circle class="uf" data-uf="DF" cx="309" cy="248" r="6" tabindex="0" role="button"><title>Distrito Federal</title></circle>'
    n = lambda c: sum(1 for r in REPS_OK if r['c'] == c)
    abas = ''.join(f'<button role="tab" type="button" data-canal="{k}" aria-selected="{str(k == "varejo").lower()}">{t}<small>{n(k)}</small></button>'
                   for k, t in [('varejo', 'Atacado | Varejo'), ('alimentar', 'Alimentar | U.D.'), ('engenharia', 'Engenharia')])
    nojs = ''.join(f'<li><b>{E(r["n"])}</b> ({r["u"]}): {E(r["r"])} {E(r["t"])}</li>' for r in REPS_OK)
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Representantes', 'representantes/')], R)}
<div class="pag-cab"><h1>Encontre um representante</h1><p>Primeiro escolha o canal de atendimento, depois clique no seu estado no mapa para ver quem atende a sua região.</p></div>
<div style="margin-top:24px"><div class="abas" role="tablist" aria-label="Canal de atendimento">{abas}</div></div>
<div class="rep-box">
<div class="mapa-w"><svg id="mapa-br" viewBox="-6 -4 472 476" role="group" aria-label="Mapa do Brasil por estado">{paths}</svg><div class="mapa-tip"></div>
<div class="mapa-leg"><span><i style="background:#164D2C"></i>Sem representante</span><span><i style="background:#1F7A3E"></i>1 a 2</span><span><i style="background:#23963F"></i>3 a 7</span><span><i style="background:#2DB33F"></i>8 ou mais</span></div>
<form class="busca-cidade" id="form-cidade"><label for="cidade-q" class="sr">Buscar por cidade</label><input id="cidade-q" placeholder="Ou busque pela cidade (ex.: Campinas)"><button class="btn btn-acc">Buscar</button></form></div>
<div class="lista-w" id="lista-reps" aria-live="polite"><noscript><ul>{nojs}</ul></noscript></div>
</div>
<div class="bloco-esc" style="margin-top:48px"><div><h2>Quer revender ou representar a ILUMI?</h2><p>Envie seus dados pelo formulário comercial e nossa equipe entra em contato.</p></div><a class="btn btn-acc" href="https://www.ilumi.com.br/sac/" target="_blank" rel="noopener">Formulário comercial</a></div>
</div>
<script type="application/json" id="dados-reps">{json.dumps(REPS_OK, ensure_ascii=False).replace("</", "<\\/")}</script>
<script type="application/json" id="dados-ufs">{json.dumps(UFN, ensure_ascii=False)}</script>'''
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

def sobre():
    R = '../'
    val = [('Excelência nos produtos e processos', 'Buscamos o mais alto padrão de qualidade.'), ('Respeito pelo indivíduo e pelas diversidades', 'Valorizamos as diferenças.'),
           ('Desenvolvimento de pessoas e clientes', 'Capacitação contínua de colaboradores, fornecedores e clientes.'), ('Gente servindo gente', 'Cultura de empresa de serviços dentro de uma indústria.'),
           ('Crescimento sustentável', 'Preservação ambiental e desenvolvimento social.'), ('Paz e bem', 'Ambiente alegre e respeitoso.')]
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Sobre nós', 'sobre/')], R)}
<div class="pag-cab"><h1>Sobre a ILUMI</h1><p>De uma garagem em São Paulo para casas de todo o Brasil.</p></div>
<section class="sec" style="padding-top:28px"><div class="sobre"><div class="t">
<p>A ILUMI nasceu em 1998, em uma garagem no bairro Morro Doce, em São Paulo. Em 2003 a fábrica foi para Leme, no interior paulista. Somos uma empresa 100% nacional, focada em inovação, alta qualidade e soluções em material elétrico.</p>
<div class="numeros"><div><b>1998</b><span>fundação</span></div><div><b>2003</b><span>fábrica em Leme/SP</span></div><div><b>{TOT}</b><span>produtos ativos</span></div></div></div>
<div class="f"><img src="{E(FOTO_FABRICA)}" alt="Fábrica da ILUMI em Leme/SP" loading="lazy"></div></div></section>
<div class="cols">
<div class="dest d-esc" style="min-height:200px"><span class="olho" style="color:var(--acc)">Propósito</span><h3 style="font-size:22px;text-transform:none">Estar presente nas casas com produtos e soluções que facilitem a vida das pessoas.</h3></div>
<div class="dest d-clr" style="min-height:200px"><span class="olho">Visão</span><h3 style="font-size:22px;text-transform:none">Ser referência em atendimento e no desenvolvimento de produtos e soluções.</h3></div>
<div class="dest d-acc" style="min-height:200px"><span class="olho" style="color:#fff">Missão</span><h3 style="font-size:22px;text-transform:none">Estar presente em todos os lares brasileiros.</h3></div></div>
<section class="sec"><div class="sec-cab"><h2>Nossos valores</h2></div><div class="cols">{''.join(f'<div class="caixa"><h2 style="font-size:18px">{a}</h2><p>{b}</p></div>' for a, b in val)}</div></section>
<section class="caixa" style="padding:32px"><h2 style="font-size:26px">Política da qualidade · ISO 9001</h2><p style="margin-bottom:10px">A ILUMI, em compromisso com suas partes interessadas, tem como política:</p>
<ul style="color:var(--ink);font-weight:600"><li>Proporcionar a satisfação dos clientes pela qualidade dos nossos produtos;</li><li>Desenvolver colaboradores e processos para aprimorar a eficácia da gestão;</li><li>Honrar compromissos assumidos com os clientes, fornecedores, legais e estatutários.</li></ul>
<a class="btn btn-esc" style="margin-top:18px" href="https://www.ilumi.com.br/producao-da-ilumi-iso/" target="_blank" rel="noopener">Ver certificado ISO 9001</a></section>
</div>'''
    add(page('sobre/', 'Sobre a ILUMI | Fabricante de material elétrico desde 1998',
             'Conheça a ILUMI: fabricante 100% nacional de material elétrico, fundada em 1998 e com fábrica em Leme/SP desde 2003. Propósito, valores e política da qualidade ISO 9001.',
             body, 'sobre', [ORG, crumbs([('Início', ''), ('Sobre nós', 'sobre/')])], og_img=FOTO_FABRICA), '0.6')

def esg():
    R = '../'
    pj = ''.join(f'<div class="rep" style="background:#fff"><span class="chip" style="align-self:flex-start">{E(b)}</span><b>{E(a)}</b><small>{E(c)}</small></div>' for a, b, c in PROJETOS)
    body = f'''<div class="wrap">{migalha([('Início', ''), ('ESG', 'esg/')], R)}
<div class="pag-cab"><h1>ESG na ILUMI</h1><p>Responsabilidade social, ambiental e de governança: projetos que apoiamos por meio de leis de incentivo e fundos municipais, e os canais que garantem transparência.</p></div>
<section class="sec" style="padding-top:28px"><div class="sec-cab"><h2>Projetos apoiados</h2></div><div class="reps">{pj}</div></section>
<div class="destaques">
<a class="dest d-esc" href="https://www.ilumi.com.br/canal-de-etica/" target="_blank" rel="noopener"><span class="olho" style="color:var(--acc)">Governança</span><h3>Canal de ética</h3><span class="lnk" style="color:#fff">Acessar →</span></a>
<a class="dest d-clr" href="https://www.ilumi.com.br/relatorio-de-transparencia/" target="_blank" rel="noopener"><span class="olho">Social</span><h3>Relatório de transparência e igualdade salarial</h3><span class="lnk">Acessar →</span></a>
<a class="dest d-acc" href="{R}sobre/"><span class="olho" style="color:#fff">Qualidade</span><h3>Política da qualidade ISO 9001</h3><span class="lnk" style="color:#fff">Ver política →</span></a></div>
</div>'''
    add(page('esg/', 'ESG e projetos sociais | ILUMI', 'Conheça os projetos sociais, esportivos, culturais e de saúde apoiados pela ILUMI, além do canal de ética e do relatório de transparência.',
             body, 'esg', [crumbs([('Início', ''), ('ESG', 'esg/')])]), '0.6')

def blog():
    R = '../'
    posts = ''.join(f'<a class="post" href="{u}"><div class="im"><img src="{E(im)}" alt="" loading="lazy"></div><div class="c"><h3>{E(t)}</h3><p>{E(x)}</p></div></a>' for t, u, im, x in BLOG)
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Blog', 'blog/')], R)}
<div class="pag-cab"><h1>Blog ILUMI</h1><p>Dicas de instalação elétrica, como escolher o produto certo e novidades da ILUMI.</p></div>
<section class="sec" style="padding-top:28px"><div class="blog">{posts}</div></section>
<div class="wrap" style="padding:0">{news_form()}</div></div>'''
    add(page('blog/', 'Blog ILUMI | Dicas de instalação elétrica e novidades', 'Dicas sobre tomadas, extensões, filtros de linha e instalação elétrica, além de novidades e eventos da ILUMI.',
             body, 'blog', [crumbs([('Início', ''), ('Blog', 'blog/')])]), '0.5')

def contato():
    R = '../'
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Contato', 'contato/')], R)}
<div class="pag-cab"><h1>Fale com a ILUMI</h1><p>Orçamentos, dúvidas comerciais, SAC, trocas e devoluções.</p></div>
<div class="destaques" style="margin-top:28px">
<div class="dest d-esc"><span class="olho" style="color:var(--acc)">Telefone</span><h3>(19) 3572-2299</h3><a class="btn btn-acc" style="align-self:flex-start" href="tel:+551935722299">Ligar agora</a></div>
<div class="dest d-clr"><span class="olho">Comercial</span><h3 style="font-size:22px;text-transform:none">Orçamento, pedidos, boletos ou quero ser representante</h3><a class="btn btn-esc" style="align-self:flex-start" data-wa="Olá! Quero um orçamento ILUMI." href="https://www.ilumi.com.br/sac/">Falar com o comercial</a></div>
<div class="dest d-clr"><span class="olho">SAC</span><h3 style="font-size:22px;text-transform:none">Troca, devolução, reembolso, reclamação ou elogio</h3><a class="btn btn-esc" style="align-self:flex-start" href="https://www.ilumi.com.br/sac/" target="_blank" rel="noopener">Abrir SAC</a></div>
<div class="dest d-acc"><span class="olho" style="color:#fff">Pedidos</span><h3 style="font-size:22px;text-transform:none">Acompanhe a entrega da sua compra</h3><a class="btn" style="align-self:flex-start;background:#fff;color:var(--g900)" href="{RASTREIO}" target="_blank" rel="noopener">Rastrear pedido</a></div>
</div>
<section class="caixa" style="margin-top:18px;padding:28px"><h2>Endereço</h2><p>Rua Fábio Franzo, 230 – Distrito Industrial Paulo Kinock – Leme/SP – CEP 13612-390</p><a class="lnk" href="https://www.google.com/maps/search/?api=1&amp;query=Rua+F%C3%A1bio+Franzo+230+Leme+SP" target="_blank" rel="noopener">Ver no mapa →</a></section>
</div>'''
    ld = [crumbs([('Início', ''), ('Contato', 'contato/')]), dict(ORG, **{"@type": "Organization", "contactPoint": {"@type": "ContactPoint", "telephone": "+55-19-3572-2299", "contactType": "customer service", "areaServed": "BR", "availableLanguage": "Portuguese"}})]
    add(page('contato/', 'Contato | ILUMI Materiais Elétricos', 'Fale com a ILUMI: (19) 3572-2299. Orçamentos, SAC, rastreio de pedidos e atendimento comercial. Rua Fábio Franzo, 230, Leme/SP.',
             body, 'contato', ld), '0.5')

def ferramentas():
    R = '../'
    body = f'''<div class="wrap">{migalha([('Início', ''), ('Ferramentas', 'ferramentas/')], R)}
<div class="pag-cab"><h1>Calculadora de amperagem</h1><p>Descubra a corrente do aparelho e se ele precisa de tomada de 10 A ou de 20 A. Corrente (A) = Potência (W) ÷ Tensão (V). Para o projeto final, consulte um eletricista e a NBR 5410.</p></div>
<section class="caixa" style="margin-top:28px;padding:32px"><form id="calc-a" class="calc">
<label class="campo">Potência do aparelho (W)<input id="ca-w" type="number" min="1" inputmode="numeric" placeholder="Ex.: 1500" required></label>
<label class="campo">Tensão da rede<select id="ca-v"><option value="127">127 V</option><option value="220">220 V</option></select></label>
<button class="btn btn-acc" style="min-height:50px">Calcular</button></form><div id="ca-r" aria-live="polite"></div></section>
<div class="cols" style="margin-top:18px"><a class="dest d-clr" style="min-height:180px" href="{R}{CAT_URL['Interruptores e Tomadas']}"><h3 style="font-size:22px">Tomadas e interruptores</h3><span class="lnk">Ver produtos →</span></a>
<a class="dest d-clr" style="min-height:180px" href="{R}{CAT_URL['Plugues e Adaptadores']}"><h3 style="font-size:22px">Plugues e adaptadores</h3><span class="lnk">Ver produtos →</span></a>
<a class="dest d-clr" style="min-height:180px" href="https://www.ilumi.com.br/wp-content/uploads/2023/03/ilumi_ebook_construtoras.pdf.pdf" target="_blank" rel="noopener"><h3 style="font-size:22px">E-book para construtoras</h3><span class="lnk">Baixar PDF →</span></a></div>
</div>'''
    add(page('ferramentas/', 'Calculadora de amperagem: tomada de 10 A ou 20 A? | ILUMI', 'Calcule a corrente do seu aparelho e descubra se ele precisa de tomada e plugue de 10 A ou 20 A. Ferramenta gratuita da ILUMI.',
             body, '', [crumbs([('Início', ''), ('Ferramentas', 'ferramentas/')])]), '0.5')

exec(open('/home/claude/gen/v3.py', encoding='utf-8').read())
# ======================= GERAR =======================
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT + '/assets')
for f in ('site.css', 'site.js', 'logo-ilumi.png', 'logo-ilumi-branco.png', 'selo-inmetro.png'): shutil.copy('/home/claude/gen/assets/' + f, OUT + '/assets/' + f)
shutil.copytree('/home/claude/gen/assets/linhas', OUT + '/assets/linhas')
shutil.copytree('/home/claude/gen/assets/fotos', OUT + '/assets/fotos')
open(OUT + '/assets/config.js', 'w', encoding='utf-8').write('''/* Configurações que podem ser trocadas sem gerar o site de novo */
window.ILUMI_CONFIG = {
  WHATSAPP: "",          /* número com DDI e DDD, só dígitos. Ex.: "5519999999999". Vazio = botões levam para Contato */
  NEWSLETTER_ACTION: "", /* URL do formulário da ferramenta de e-mail (RD Station, Mailchimp...). Vazio = só confirma na tela */
  SELO_INMETRO: ""       /* URL da imagem oficial do selo INMETRO. Vazio = selo em texto */
};
''')
home(); produtos_index(); linhas_index(); representantes(); sobre(); esg(); blog(); contato(); ferramentas()
for c in CATS: categoria(c)
for l in LINHAS: linha(l)
for p in PRODS: produto(p)
page('404.html', 'Página não encontrada | ILUMI', 'Página não encontrada.', f'<div class="wrap"><div class="pag-cab"><h1>Página não encontrada</h1><p>O endereço pode ter mudado. Use a busca ou <a href="/produtos/">veja todos os produtos</a>.</p></div></div>', robots='noindex,follow')
# 404 fica na raiz: corrigir caminhos relativos para absolutos
t = open(OUT + '/404.html', encoding='utf-8').read().replace('data-root="./"', 'data-root="/"').replace('href="./', 'href="/').replace('src="./', 'src="/')
open(OUT + '/404.html', 'w', encoding='utf-8').write(t)
busca = [{'c': p['c'], 'n': p['nome'], 'u': p['url'], 'i': thumb(p['img'], 120).replace('@@R@@', '') if p['img'] else '', 'l': p['l'], 'k': p['k'], 'f': p['f']} for p in PRODS]
json.dump(busca, open(OUT + '/assets/busca.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'<url><loc>{E(u)}</loc><lastmod>{HOJE}</lastmod><priority>{pr}</priority></url>\n' for u, pr in SITEMAP) + '</urlset>\n'
open(OUT + '/sitemap.xml', 'w', encoding='utf-8').write(sm)
open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print(len(SITEMAP), 'páginas;', TOT, 'produtos;', sum(1 for p in PRODS if p['cert']), 'com INMETRO;', len(REPS_OK), 'reps',
      {c: sum(1 for r in REPS_OK if r['c'] == c) for c in ('varejo', 'alimentar', 'engenharia')})
