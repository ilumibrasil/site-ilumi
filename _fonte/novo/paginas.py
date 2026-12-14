# -*- coding: utf-8 -*-
# Templates do site ILUMI (executado dentro do gen.py, compartilha as variáveis dele).
# Regra do projeto: nada de especificação inventada. Tudo vem do Banco de Produtos
# (nome oficial, descrição, características, aplicação, ficha e certificados) ou de páginas oficiais da ILUMI.

DESTAQUES = ['2634', '12300', '34014', '1416', '26331', '14011', '26330', '34002']  # escolha editorial (vitrine da home)
LANCAMENTOS = []   # calculado no institucional.py: os últimos códigos adicionados ao Banco
CALC_URL = 'ferramentas/'
CALC_TOM_URL = 'ferramentas/tomadas-e-interruptores/'
DOC_URL = 'documentos/'
CMP_URL = 'comparar/'
PDV_URL = 'materiais-pdv/'
ISO_URL = 'https://www.ilumi.com.br/producao-da-ilumi-iso/'
EBOOK_URL = 'https://www.ilumi.com.br/wp-content/uploads/2023/03/ilumi_ebook_construtoras.pdf.pdf'
TRABALHE = 'https://www.ilumi.com.br/trabalhe-conosco/'
# Marcos com fonte oficial (página Quem somos e posts do blog da ILUMI)
HISTORIA = [
    ('1998', 'O começo numa garagem', 'Carlos, Paulo e Marcelo, com o apoio do pai, Sr. Antonio Bezerra, começam a ILUMI na garagem da casa de Paulo e Jane, no Morro Doce, em São Paulo.', 'assets/historia/1998.jpg'),
    ('2003', 'Chegada a Leme/SP', 'A ILUMI chega à cidade de Leme, no interior paulista, com 100 colaboradores.', 'assets/historia/2003.jpg'),
    ('2007', 'Sede própria', 'Mudança para o Distrito Industrial de Leme, em sede própria.', 'assets/historia/2007.jpg'),
    ('2013', 'Recorde de produção', 'A produção salta de 2 milhões de peças, em 2008, para 7 milhões.', 'assets/historia/2013.jpg'),
    ('2014', 'ILUMI na Copa', 'Mais de 150 clientes assistem aos jogos da Copa nos estádios com a ILUMI.', 'assets/historia/2014.png'),
    ('2016', 'Sistema monobloco', 'Desenvolvimento do sistema monobloco, a instalação mais rápida do mercado de materiais elétricos.', 'assets/historia/2016.png'),
    ('2019', 'UniLUMI', 'Nasce a UniLUMI, para o conhecimento e o desenvolvimento de colaboradores e clientes.', 'assets/historia/2019.jpg'),
    ('2021', 'Patente do monobloco', 'O sistema monobloco recebe a patente.', 'assets/historia/2021.png'),
    ('2022', 'Great Place to Work', 'A ILUMI é certificada pelo GPTW como uma ótima empresa para trabalhar.', 'assets/historia/2022-gptw.png'),
    ('2023', 'ISO 9001', 'Desde dezembro de 2023, a qualidade dos processos da ILUMI é atestada pela certificação ISO 9001:2015. No mesmo ano a empresa completa 25 anos.', 'assets/historia/2023.png'),
    ('2024', 'Linha I9', 'Lançamento da linha I9, com o sistema monobloco. No mesmo ano, o 2º Encontro de Clientes reúne clientes de todo o país.', 'assets/historia/2024.png'),
    ('2025', 'Patrocínio ao tênis', 'A ILUMI é patrocinadora oficial do torneio ITF W35 2025.', 'assets/blog/itf-w35-2025.jpg'),
    ('2026', 'Catálogo 2026', 'O catálogo reúne {tot} produtos ativos, com ficha técnica e certificação INMETRO quando aplicável.', None),
]


def dl_url(u):
    i = drive_id(u)
    return f'https://drive.google.com/uc?export=download&id={i}' if i else (u or '')

def nome_base(p):
    s = p['nome']
    if len(p['irmaos']) > 1:
        for c in set(HEX):
            s = re.sub(r'\s*\b' + c + r'\b', '', s)
    return re.sub(r'\s{2,}', ' ', s).strip()

def grupos_de(ps):
    vis, out = set(), []
    for p in ps:
        k = id(p['irmaos'])
        if k in vis: continue
        vis.add(k); out.append([x for x in p['irmaos'] if x in ps] or [p])
    return out

def specs_curtas(p):
    """Atributos que estão escritos no nome oficial do produto."""
    return [x for x in (p['amp'], p['volt'], p['polo'], (p['saidas'] + ' saídas') if p['saidas'] else '') if x]

def destaques(p):
    rot = {p['amp']: 'corrente', p['volt']: 'tensão', p['polo']: 'com pino terra'}
    out = [(x, rot.get(x, 'saídas' if 'saídas' in x else '')) for x in specs_curtas(p)]
    out = [(a.replace(' saídas', ''), b) for a, b in out]
    if p['cert']: out.append(('INMETRO', 'certificado'))
    return out[:4]

def separa_carac(p):
    """Divide as características oficiais em diferenciais (comerciais) e dados técnicos de embalagem."""
    tec = re.compile(r'embalag|dimens|peso|c[oó]digo de barras|\bean\b|caixa inner|caixa master|unidade de venda', re.I)
    com, t = [], []
    for x in p['ca']:
        (t if tec.search(x) else com).append(x)
    return com, t

def frase_linha(l):
    ps = por_lin(l)
    tipos = []
    for p in ps:
        k = p['k'].lower()
        if k and k != 'outros' and k not in tipos: tipos.append(k)
    plural = {'conjunto': 'conjuntos', 'placa': 'placas', 'módulo': 'módulos', 'tomada': 'tomadas', 'interruptor': 'interruptores',
              'suporte': 'suportes', 'pino': 'pinos', 'caixa': 'caixas', 'pulsador': 'pulsadores'}
    t = [plural.get(x, x) for x in tipos[:4]]
    cores = sorted({p['cor'] for p in ps if p['cor']}, key=lambda c: ['Branco', 'Preto', 'Cinza'].index(c) if c in ('Branco', 'Preto', 'Cinza') else 9)
    txt = (', '.join(t[:-1]) + ' e ' + t[-1]) if len(t) > 1 else (t[0] if t else 'itens')
    return txt[:1].upper() + txt[1:], cores

def img_url(p, w=600):
    return thumb(p['img'], w) if p and p['img'] else ''

# ======================= COMPONENTES =======================
def ico2(n, s=20):
    m = {'cmp': 'grade', 'filtro': 'menu', 'prev': 'chev', 'next': 'chev'}
    v = ico(m.get(n, n) if n not in ICN['ui'] else n, s)
    if n == 'prev': v = v.replace('<svg ', '<svg style="transform:rotate(90deg)" ', 1)
    if n == 'next': v = v.replace('<svg ', '<svg style="transform:rotate(-90deg)" ', 1)
    return v

def card(p, R, eager=False):
    irs = p['irmaos'] if len(p.get('irmaos', [])) > 1 else [p]
    rep = next((x for x in irs if x['img']), irs[0])
    nm = nome_base(rep)
    bols = ''
    if len(irs) > 1:
        bols = '<span class="cores" aria-label="' + str(len(irs)) + ' cores">' + ''.join(
            f'<a href="{R}{x["url"]}" class="bol" style="background:{HEX.get(x["cor"], "#ccc")}" title="{E(x["cor"])} · Cód. {E(x["c"])}"><span class="sr">{E(nm)} {E(x["cor"])}</span></a>' for x in irs[:6]) + '</span>'
    selo = f'<img class="selo" src="{R}assets/selo-inmetro.png" alt="Certificado INMETRO" width="64" height="42" loading="lazy">' if rep['cert'] else ''
    meta = ' · '.join(x for x in [('Linha ' + rep['l']) if rep['l'] else rep['f'], rep['k'] if rep['k'] != 'Outros' else ''] if x)
    sp = ''.join(f'<li>{E(x)}</li>' for x in specs_curtas(rep)[:3])
    return (f'<article class="card"><div class="card-img">{img_tag(rep, 500, eager)}{selo}</div>'
            f'<div class="card-c"><p class="card-meta">{E(meta)}</p><h3 class="card-n"><a class="card-link" href="{R}{rep["url"]}">{E(nm)}</a></h3>'
            f'<p class="card-ref">Cód. {E(rep["c"])}</p>{f"<ul class=card-sp>{sp}</ul>" if sp else ""}'
            f'<div class="card-pe">{bols}<span class="card-ver" aria-hidden="true">Ver detalhes</span></div></div>'
            f'<button type="button" class="card-cmp" data-cmp="{E(rep["c"])}" aria-pressed="false" title="Comparar"><span class="sr">Comparar {E(nm)}</span>{ico2("cmp", 18)}</button></article>')

def migalha2(items, R):
    return migalha(items, R)

def catalogo(R, escopo, ps, titulo=''):
    """Lista com filtros. O HTML traz os primeiros 24 modelos (funciona sem JS e para buscadores);
    o site.js troca pela lista completa a partir de assets/catalogo.json."""
    gs = grupos_de(ps)
    cards = ''.join(card(g[0], R, eager=i < 4) for i, g in enumerate(gs[:24]))
    n = len(gs)
    return f'''<section class="cat" id="catalogo" data-escopo="{E(escopo)}" aria-label="{E(titulo or 'Catálogo')}">
<aside class="filtros" id="filtros" aria-label="Filtros"><div class="filtros-cab"><b>Filtros</b><button type="button" class="lnk-btn" data-limpar>Limpar</button><button type="button" class="ico-btn filtros-x" data-fechar-filtros aria-label="Fechar filtros">{ico('x')}</button></div>
<div class="filtros-corpo" id="filtros-corpo"></div><div class="filtros-pe"><button type="button" class="btn btn-pri" data-fechar-filtros>Ver <span data-total>{n}</span> modelos</button></div></aside>
<div class="cat-main">
<div class="cat-barra">
<div class="campo-busca">{ico('busca')}<label for="cat-q" class="sr">Filtrar por nome, código ou característica</label><input id="cat-q" type="search" placeholder="Filtrar por nome, código ou característica" autocomplete="off"></div>
<button type="button" class="btn btn-sec btn-filtros" data-abrir-filtros aria-controls="filtros">{ico2('filtro', 18)}Filtros<span class="nf" data-nf hidden></span></button>
<label class="ordem"><span class="sr">Ordenar</span><select id="cat-ordem"><option value="">Ordem do catálogo</option><option value="nome">Nome (A–Z)</option><option value="ref">Código</option></select></label>
</div>
<div class="cat-info"><span class="cat-n" id="cat-n" aria-live="polite"><b>{n}</b> modelos</span><div class="ativos" id="ativos"></div></div>
<div class="grade" id="grade">{cards}</div>
<div class="cat-vazio" id="cat-vazio" hidden><b>Nenhum produto com esses filtros.</b><button type="button" class="btn btn-sec" data-limpar>Limpar filtros</button></div>
<div class="mais-w"><button type="button" class="btn btn-sec" id="cat-mais"{"" if n > 24 else " hidden"}>Mostrar mais</button></div>
</div></section>'''

def abas_cat(R, atual):
    t = f'<a href="{R}produtos/" class="aba"{ATUAL if atual == "" else ""}>Todos</a>'
    t += ''.join(f'<a href="{R}{CAT_URL[c]}" class="aba"{ATUAL if c == atual else ""}>{E(c)}</a>' for c in CATS)
    return f'<nav class="abas" aria-label="Categorias de produtos"><div class="wrap"><div class="abas-t">{t}</div></div></nav>'

def topo(R, trilha, olho, titulo, texto, img_p=None, extra=''):
    im = f'<div class="topo-img">{img_tag(img_p, 700, eager=True)}</div>' if img_p else ''
    return (f'<section class="topo"><div class="wrap topo-w"><div class="topo-t">{migalha(trilha, R)}'
            f'<h1>{titulo}</h1><p class="lead">{texto}</p>{extra}</div>{im}</div></section>')   # cabeçalho enxuto: título + uma linha

# ======================= MOLDURA DA PÁGINA =======================
def page(path, title, desc, body, atual='', ld=None, og_img='', robots='index,follow'):
    depth = path.count('/')
    R = '../' * depth or './'
    url = SITE + '/' + path
    ld = ld or []
    cur = lambda k: ATUAL if k == atual else ''
    dd_cats = ''.join(f'<a class="dd-cat" href="{R}{CAT_URL[c]}"><span class="dd-ic">{icone(c)}</span><span><b>{E(c)}</b><small>{len(grupos_de(por_cat(c)))} modelos</small></span></a>' for c in CATS)
    dd_lins = ''
    for l in LINHAS_TI:
        if l in FOTO_LINHA:
            th = f'<img src="{R}{FOTO_PAINEL.get(l, FOTO_LINHA[l])}" alt="" loading="lazy" decoding="async">'
        else:
            hp = foto_de(por_lin(l), lambda p: p['k'] == 'Conjunto')
            th = f'<img class="prod" src="{E(img_url(hp, 300))}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer">' if hp else ''
        dd_lins += f'<a class="dd-lin" href="{R}{LIN_URL[l]}"><span class="dd-th">{th}</span><b>{E(l)}</b><small>{len(grupos_de(por_lin(l)))} modelos</small></a>'
    nav = f'''<ul class="nav-l">
<li class="has-dd"><a class="nav-a" href="{R}produtos/"{cur('produtos') or cur('linhas')}>Produtos</a><button type="button" class="dd-btn" aria-expanded="false" aria-controls="dd-p"><span class="sr">Abrir submenu Produtos</span>{ico2('chev', 16)}</button>
<div class="dd" id="dd-p"><div class="wrap dd-in"><div class="dd-cats">{dd_cats}</div>
<div class="dd-side"><p class="olho">Atalhos</p><a href="{R}produtos/">Todos os produtos</a><a href="{R}{CMP_URL}">Comparar produtos</a><a href="{R}{DOC_URL}">Central de documentos</a><a href="{CATALOGO_PDF}" target="_blank" rel="noopener">Catálogo 2026 (PDF)</a></div><div class="dd-lins"><p class="olho" style="grid-column:1/-1;margin:8px 0 0">Linhas de tomadas e interruptores</p>{dd_lins}<p class="dd-outras" style="grid-column:1/-1"><span class="olho">Outras linhas</span>{''.join(f'<a href="{R}{LIN_URL[x]}">{E(x)}</a>' for x in LINHAS if x not in LINHAS_TI)}</p></div></div></div></li>
<li><a class="nav-a" href="{R}sobre/"{cur('sobre')}>Sobre a ILUMI</a></li>
<li><a class="nav-a" href="{R}representantes/"{cur('representantes')}>Representantes</a></li>
<li class="has-dd"><a class="nav-a" href="{R}blog/"{cur('blog')}>Conteúdos</a><button type="button" class="dd-btn" aria-expanded="false" aria-controls="dd-c"><span class="sr">Abrir submenu Conteúdos</span>{ico2('chev', 16)}</button>
<div class="dd dd-peq" id="dd-c"><div class="dd-in"><a href="{R}blog/"><b>Blog</b><small>Dicas de instalação e novidades</small></a><a href="{R}{CALC_URL}"><b>Calculadora de amperagem</b><small>Tomada de 10 A ou 20 A?</small></a>
<a href="{R}{CALC_TOM_URL}"><b>Calculadora de tomadas e interruptores</b><small>Quantidade mínima por cômodo (NBR 5410)</small></a><a href="{R}{DOC_URL}"><b>Central de documentos</b><small>Catálogo, certificados e manuais</small></a></div></div></li>
<li><a class="nav-a" href="{R}esg/"{cur('esg')}>ESG</a></li>
<li><a class="nav-a" href="{R}contato/"{cur('contato')}>Contato</a></li>
</ul>
<div class="nav-extra"><a href="{RASTREIO}" target="_blank" rel="noopener">{ico('caminhao')}Rastrear pedido</a><a href="{AREA_REP}" target="_blank" rel="noopener">{ico('pessoa')}Área do representante</a><a href="{CATALOGO_PDF}" target="_blank" rel="noopener">{ico('baixar')}Catálogo 2026</a><a href="{TEL_LINK}">{ico('fone')}{TEL}</a></div>'''
    rodcats = ''.join(f'<a href="{R}{CAT_URL[c]}">{E(c)}</a>' for c in CATS)
    redes = ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="ILUMI no {n}"{"" if n.lower() in ICN["marca"] else ' class="txt"'}>{marca(n.lower(), 18) if n.lower() in ICN["marca"] else E(n)}</a>' for n, u in SOCIAL)
    h = f'''<!doctype html>
<html lang="pt-BR" data-root="{R}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{"noindex,nofollow" if PREVIA else robots}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="ILUMI Materiais Elétricos">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}">
{f'<meta property="og:image" content="{E(og_img)}">' if og_img else ''}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{R}assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://lh3.googleusercontent.com">
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/site.css">
<script>document.documentElement.className+=' js';function ie(e){{var a=e.getAttribute('data-alt');if(a){{e.removeAttribute('data-alt');e.src=a;return}}var d=document.createElement('div');d.className='sem-foto';d.textContent='Foto em breve';e.replaceWith(d)}}</script>
{''.join(f'<script type="application/ld+json">{json_seguro(x)}</script>' for x in ld)}
</head>
<body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<div class="util"><div class="wrap util-w"><span>Fábrica em Leme/SP · <a href="{TEL_LINK}">{TEL}</a></span>
<nav aria-label="Acesso rápido"><a href="{RASTREIO}" target="_blank" rel="noopener">{ico('caminhao')}Rastrear pedido</a><a href="{AREA_REP}" target="_blank" rel="noopener">{ico('pessoa')}Área do representante</a><a href="{CATALOGO_PDF}" target="_blank" rel="noopener">{ico('baixar')}Catálogo 2026</a></nav></div></div>
<header class="hdr" id="hdr"><div class="wrap hdr-w">
<a class="logo" href="{R}" aria-label="ILUMI, página inicial"><img src="{R}assets/logo-ilumi.png" alt="ILUMI" width="120" height="29"></a>
<nav class="nav" id="nav" aria-label="Principal">{nav}</nav>
<div class="hdr-acts"><button type="button" class="ico-btn" data-busca aria-label="Buscar produtos (atalho /)">{ico('busca')}</button>
<button type="button" class="ico-btn menu-btn" id="menu-btn" aria-label="Abrir menu" aria-expanded="false" aria-controls="nav"><span class="hb"><i></i><i></i><i></i></span></button></div>
</div></header>
<main id="conteudo">
{body}
</main>
<footer class="rod"><div class="wrap">
<div class="rod-top">
<div class="rod-marca"><img src="{R}assets/logo-ilumi-branco.png" alt="ILUMI" width="120" height="29" loading="lazy"><p>Fabricante brasileira de material elétrico desde 1998, com fábrica em Leme/SP e gestão da qualidade ISO 9001.</p><div class="redes">{redes}</div></div>
<div><b>Produtos</b>{rodcats}<a href="{R}linhas/">Linhas</a><a href="{R}{CMP_URL}">Comparar produtos</a></div>
<div><b>Serviços</b><a href="{R}representantes/">Encontrar representante</a><a href="{RASTREIO}" target="_blank" rel="noopener">Rastrear pedido</a><a href="{AREA_REP}" target="_blank" rel="noopener">Área do representante</a><a href="{R}{DOC_URL}">Central de documentos</a><a href="{R}{CALC_URL}">Calculadora de amperagem</a><a href="{R}{CALC_TOM_URL}">Calculadora de tomadas</a></div>
<div><b>A ILUMI</b><a href="{R}sobre/">Sobre a ILUMI</a><a href="{R}esg/">ESG</a><a href="{R}blog/">Blog</a><a href="{R}qualidade/">Qualidade ISO 9001</a><a href="{R}politica-da-qualidade/">Política da qualidade</a><a href="{R}canal-de-etica/">Canal de ética</a><a href="{R}trabalhe-conosco/">Trabalhe conosco</a></div>
<div><b>Atendimento</b><a href="{TEL_LINK}">{TEL}</a><a href="{R}contato/">Fale conosco</a><a href="{R}politica-de-privacidade/">Política de privacidade</a><a href="{R}politica-de-cookies/">Política de cookies</a><a href="{R}relatorio-de-transparencia/">Relatório de transparência</a><button type="button" class="lnk-rod" data-cookies-abrir>Gerenciar cookies</button></div>
</div>
<div class="rod-base"><span>ILUMI Indústria e Comércio Ltda. · CNPJ 04.081.167/0001-85 · Rua Fábio Franzo, 230 – Distrito Industrial Paulo Kinock – Leme/SP – CEP 13612-390</span><span>© {datetime.date.today().year} ILUMI</span></div>
</div></footer>
<div class="busca-ov" id="busca-ov" role="dialog" aria-modal="true" aria-label="Buscar produtos" hidden><div class="busca-box">
<div class="busca-campo">{ico('busca')}<label for="busca-q" class="sr">Buscar por código, nome, linha ou característica</label><input id="busca-q" type="search" placeholder="Código, nome, linha ou característica" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="busca-res" aria-autocomplete="list"><button type="button" class="ico-btn" id="busca-fechar" aria-label="Fechar busca">{ico('x')}</button></div>
<div class="busca-res" id="busca-res" role="listbox" aria-label="Resultados"></div></div></div>
<div class="cmp-bar" id="cmp-bar" hidden><div class="wrap cmp-w"><div class="cmp-itens" id="cmp-itens"></div><div class="cmp-acoes"><button type="button" class="lnk-btn" id="cmp-limpar">Limpar</button><a class="btn btn-pri" id="cmp-ir" href="{R}{CMP_URL}">Comparar</a></div></div></div>
<a class="zap" data-wa="Olá! Vim pelo site da ILUMI." href="{R}contato/" aria-label="Falar com a ILUMI">{ico('zap', 30)}</a>
{cookies_banner().replace("@@R@@", R) if "cookies_banner" in globals() else ""}
<script src="{R}assets/config.js"></script>
<script src="{R}assets/site.js" defer></script>
</body>
</html>'''
    dst = os.path.join(OUT, path, 'index.html') if path.endswith('/') or path == '' else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8').write(re.sub(r'(content="|"image": \["|"image": "|", ")@@R@@', lambda m: m.group(1) + SITE + '/', h).replace('@@R@@', R))
    return url

def img_tag(p, w=500, eager=False):
    if not p or not p['img']: return '<div class="sem-foto">Foto em breve</div>'
    return (f'<img src="{E(thumb(p["img"], w))}" data-alt="{E(alt_url(p["img"]))}" alt="{E(p["nome"])} ILUMI Cód. {E(p["c"])}" '
            f'{"" if eager else LAZY}decoding="async" referrerpolicy="no-referrer" onerror="ie(this)">')

# ======================= CULTURA E PRÊMIOS (Sobre) =======================
# Textos oficiais do painel da sala de reunião (arquivo "parede sala de reunião adm") e do painel de prêmios ("sala de marketing-2").
_SV = lambda d, w=1.75: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
CULT_ICN = {
 'alvo': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="2"/><path d="m13.5 10.5 6-6M16.5 4.5h3v3"/>',
 'escudo': '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
 'balanca': '<path d="M12 4v16M7 20h10M5 7h14M12 4l0 3"/><path d="m5 7-3 6h6zM19 7l-3 6h6z"/>',
 'check': '<circle cx="12" cy="12" r="9"/><path d="m7.5 12.5 3 3 6-7"/>',
 'ciclo': '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 20v-4h-4"/>',
 'setas': '<path d="M12 21V3M8 7l4-4 4 4"/><path d="M12 14H5M8 11l-3 3 3 3"/><path d="M12 12h7M16 9l3 3-3 3"/>',
 'inovacao': '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/><path d="M12 8v4M10 10h4"/>',
 'governanca': '<circle cx="9" cy="10" r="3"/><path d="M9 4v1.5M9 14.5V16M3 10h1.5M13.5 10H15M4.8 5.8l1 1M12.2 13.2l1 1M4.8 14.2l1-1M12.2 6.8l1-1"/><path d="m3 20 5-4 3 2 7-6M15 12h3v3"/>',
 'cliente': '<circle cx="8" cy="8" r="3"/><path d="M3 18c0-2.8 2.2-5 5-5s5 2.2 5 5"/><rect x="14" y="4" width="7" height="6" rx="1.5"/><path d="M17.5 5.5v3M16 7h3"/><path d="M15 14h6v6h-6z"/>',
 'eficiencia': '<rect x="3" y="4" width="6" height="8" rx="1"/><rect x="15" y="4" width="6" height="8" rx="1"/><path d="M5 7h2M5 9h2M17 7h2M17 9h2"/><path d="M5 20h14M7 20v-4M12 20v-4M17 20v-4M5 16h14l-7-3z"/>',
}
def secao_cultura(R):
    comp = [('alvo', 'Foco no Cliente', 'Atender bem quem depende do nosso trabalho, dentro e fora.'),
            ('escudo', 'Segurança', 'Cuidar de si, dos colegas e do ambiente. Vem primeiro!'),
            ('balanca', 'Ética nas Relações', 'Agir com integridade, respeito e transparência.'),
            ('check', 'Comprometimento', 'Assumir o trabalho como seu e entregar com qualidade.'),
            ('ciclo', 'Melhoria Contínua', 'Buscar sempre uma forma melhor de fazer, usando bem os recursos.'),
            ('setas', 'Adaptabilidade', 'Ajustar-se às mudanças e ainda entregar no prazo.')]
    pil = [('inovacao', 'Inovação'), ('governanca', 'Governança'), ('cliente', 'Cultura centrada no cliente'), ('eficiencia', 'Eficiência operacional')]
    return f'''<section class="cult" id="cultura"><div class="wrap cult-w">
<div class="cult-e">
<div class="cult-b cult-esc rv"><b>Nosso propósito</b><p>Estar presente na sua casa com produtos e soluções elétricas que facilitam a sua vida.</p></div>
<div class="cult-b cult-cl rv"><b>Nossa estratégia</b><p>Ser referência em inovação de produtos e soluções elétricas com excelência no atendimento ao cliente, fortalecendo nossa posição no mercado. Trabalhamos para melhorar a vida das pessoas.</p></div>
<div class="cult-pil rv">{''.join(f'<div><b>{t}</b>{_SV(CULT_ICN[k], 1.5)}</div>' for k, t in pil)}</div>
<div class="cult-b cult-cl rv"><b class="cult-base">Nossa base</b><p>Uma cultura orientada para a eficiência com pessoas engajadas, focadas em resultado e comprometidas com a evolução contínua.</p></div>
</div>
<div class="cult-d"><h2 class="rv">As <b>competências</b> que nos <b>movem</b></h2>
<div class="comp-g">{''.join(f'<div class="cmp-i rv"><span>{_SV(CULT_ICN[k], 2)}</span><div><b>{t}</b><p>{x}</p></div></div>' for k, t, x in comp)}</div>
<p class="cult-lema rv"><b>Uma cultura que se vê, se vive e se multiplica.</b><span>Cada atitude <b>conta</b> | Cada escolha <b>transforma</b> | Cada um <b>faz a diferença!</b></span></p></div>
</div></section>'''

PREMIOS_NOVOS = [('top-of-mind', 'Top of Mind · Revenda Construção', ['1º lugar em extensão elétrica / filtro de linha', '1º lugar em adaptadores de tomadas', '2º lugar em tomadas, plugues e interruptores']),
                 ('melhor-produto', 'Melhor Produto do Ano (29º)', ['1º lugar: CJ tomada 2P+T 10A 250V~ Stylus', '1º lugar: filtro de linha 1,0 m 5 tomadas 250V', '3º lugar: pino 3 saídas tipo T 3 saídas 10A 250V']),
                 ('matcon', 'Prêmio Marketing Strategy Matcon', ['Categoria: estratégia de marketing, vendas e inovação de produtos e serviços']),
                 ('anamaco', 'Anamaco', ['3º lugar em pulverização']),
                 ('abreme', 'ABREME', ['Bronze no segmento dispositivos elétricos residenciais'])]
def secao_premios_novos(R):
    itens = ''.join(f'<li class="prm rv"><span class="prm-img"><img src="{R}assets/premios/{k}.jpg" alt="{E(t)}" loading="lazy" decoding="async"></span><b>{E(t)}</b>{"".join(f"<small>{E(x)}</small>" for x in xs)}</li>' for k, t, xs in PREMIOS_NOVOS)
    return (f'<section class="prms" id="premios"><div class="wrap"><h2 class="rv">Desde 2013 entre os melhores!</h2><ul class="prm-g">{itens}</ul>'
            f'<p class="prm-mais"><a href="{R}blog/#premios">Outros prêmios e reconhecimentos no blog {ico2("seta", 16)}</a></p></div></section>')

# ======================= HOME =======================
def home():
    R = './'
    slides = [l for l in LINHAS if l in FOTO_LINHA]
    # no celular a foto troca pelo recorte vertical centrado na peça (a peça não fica atrás do texto)
    pic = lambda l, extra: (f'<picture>' + (f'<source media="(max-width:700px)" srcset="{R}{FOTO_PAINEL[l]}">' if l in FOTO_PAINEL else '') +
                            f'<img src="{R}{FOTO_LINHA[l]}" srcset="{R}{FOTO_LINHA[l][:-4]}-1440.jpg 1440w, {R}{FOTO_LINHA[l]} 2880w" sizes="100vw" alt="Linha {E(l)} ILUMI aplicada na parede" {extra}decoding="async"></picture>')
    sl = ''.join(f'<figure class="hs{" on" if i == 0 else ""}" data-i="{i}">{pic(l, "fetchpriority=high " if i == 0 else LAZY)}</figure>' for i, l in enumerate(slides))
    leg = ''.join(f'<a class="hs-leg{" on" if i == 0 else ""}" data-i="{i}" href="{R}{LIN_URL[l]}">Linha {E(l)} {ico2("seta", 16)}</a>' for i, l in enumerate(slides))
    dots = ''.join(f'<button type="button" class="hs-dot" data-ir="{i}" aria-label="Mostrar linha {E(l)}"{" aria-current=true" if i == 0 else ""}></button>' for i, l in enumerate(slides))
    cats = ''
    for c in CATS:
        hp = foto_de(por_cat(c), lambda p: p['k'] == 'Conjunto')
        cats += (f'<a class="ccard rv" href="{R}{CAT_URL[c]}"><span class="ccard-img">{img_tag(hp, 500)}</span><span class="ccard-t"><b>{E(c)}</b>'
                 f'<small>{len(grupos_de(por_cat(c)))} modelos</small></span><span class="ccard-seta">{ico2("seta", 18)}</span></a>')
    vitrines = [('Destaques', DESTAQUES), ('Lançamentos', LANCAMENTOS)]
    vitrines = [(t, [BYC[c] for c in cs if c in BYC]) for t, cs in vitrines if cs]
    tabs = ''.join(f'<button type="button" role="tab" id="vt-{i}" aria-controls="vp-{i}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{E(t)}</button>' for i, (t, _) in enumerate(vitrines))
    panes = ''.join(f'<div class="trilho"{" data-misturar" if i == 0 else ""} role="tabpanel" id="vp-{i}" aria-labelledby="vt-{i}"{"" if i == 0 else " hidden"}>{"".join(card(p, R).replace('<article class="card"', f'<article data-dl="{E(p["l"])}" class="card"', 1) for p in ps)}</div>' for i, (_, ps) in enumerate(vitrines))
    blog = ''.join(f'<a class="post rv" href="{u}"><span class="post-img"><img src="{E(im)}" alt="" loading="lazy" decoding="async"></span><span class="post-t"><b>{E(t)}</b><small>{E(x)}</small></span></a>' for t, u, im, x in BLOG)
    nreps = len(REPS_OK); nufs = len({r["u"] for r in REPS_OK}); ncert = sum(1 for p in PRODS if p['cert'])
    body = f'''
<section class="hero" aria-label="Apresentação">
<div class="hs-w" aria-hidden="true">{sl}</div><div class="hero-veu"></div>
<div class="wrap hero-c">
<p class="olho hero-in" style="--d:0">ILUMI · desde 1998</p>
<h1 class="hero-in" style="--d:1">Material elétrico que conecta inovação e qualidade.</h1>
<p class="lead hero-in" style="--d:2">Há mais de 28 anos desenvolvendo soluções que fazem parte do dia a dia dos brasileiros.</p>
<div class="hero-cta hero-in" style="--d:3"><a class="btn btn-pri btn-g" href="{R}produtos/">Conheça nossos produtos</a><a class="btn btn-vidro btn-g" href="{R}sobre/">Conheça a ILUMI</a></div>
</div>
<div class="wrap hero-pe"><div class="hs-legs">{leg}</div><div class="hs-dots">{dots}<button type="button" class="hs-pausa" aria-label="Pausar apresentação" aria-pressed="false"><i></i><i></i></button></div></div>
</section>

<section class="achar"><div class="wrap">
<div class="achar-box rv"><h2>Encontre seu produto</h2><p>Busque pelo código, nome, linha ou característica, como “20 A” ou “2P+T”.</p>
<form class="busca-g" role="search" data-busca-form><span class="bg-ic">{ico('busca')}</span><label for="bh" class="sr">Buscar produto</label><input id="bh" data-sugere placeholder="Ex.: 12300, tomada 20 A, linha Lev" autocomplete="off" role="combobox" aria-expanded="false" aria-autocomplete="list"><button class="btn btn-pri">Buscar</button></form></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="sec-cab rv"><div><p class="olho">Catálogo</p><h2>Categorias</h2></div><a class="lnk" href="{R}produtos/">Ver todos os produtos {ico2("seta", 16)}</a></div>
<div class="ccards">{cats}</div>
</div></section>

<section class="sec" style="padding-bottom:0"><div class="wrap"><div class="sec-cab rv"><div><p class="olho">Linhas</p><h2>Escolha a sua linha.</h2></div><a class="lnk" href="{R}linhas/">Todas as linhas {ico2("seta", 16)}</a></div></div>
{explorar(R)}</section>

{f"""<section class="sec sec-verde"><div class="wrap">
<div class="sec-cab rv"><div><p class="olho">Vitrine</p><h2>Produtos em destaque</h2></div>{f'<div class="vt-tabs" role="tablist" aria-label="Vitrines">{tabs}</div>' if len(vitrines) > 1 else ''}</div>
<div class="trilho-w">{panes}<div class="trilho-nav"><button type="button" class="ico-btn" data-trilho="-1" aria-label="Anteriores">{ico2('prev')}</button><button type="button" class="ico-btn" data-trilho="1" aria-label="Próximos">{ico2('next')}</button></div></div>
</div></section>""" if vitrines else ''}

<section class="sec"><div class="wrap inst">
<div class="inst-t rv"><p class="olho">A ILUMI</p><h2>Indústria brasileira, desde 1998.</h2>
<p>A ILUMI nasceu em uma garagem no bairro Morro Doce, em São Paulo. Em 2003 a fábrica foi para Leme, no interior paulista, onde está até hoje. Somos uma empresa 100% nacional, focada em inovação, qualidade e soluções em material elétrico.</p>
<a class="btn btn-sec" href="{R}sobre/">Nossa história</a></div>
<div class="inst-f rv"><img src="{R}{FOTO_FABRICA}" alt="Vista aérea da fábrica da ILUMI em Leme, São Paulo" loading="lazy" decoding="async"></div>
<dl class="nums rv"><div><dt>Fundação</dt><dd>1998</dd></div><div><dt>Produtos ativos</dt><dd>{TOT}</dd></div><div><dt>Com certificado INMETRO</dt><dd>{ncert}</dd></div><div><dt>Representantes</dt><dd>{nreps}<small> em {nufs} estados</small></dd></div><div><dt>Gestão da qualidade</dt><dd>ISO 9001</dd></div></dl>
</div></section>

<section class="sec sec-cinza"><div class="wrap">
<div class="sec-cab rv"><div><p class="olho">Ferramentas</p><h2>Tudo para especificar e comprar</h2></div></div>
<div class="tiles tiles-3">
<a class="tile rv" href="{R}representantes/"><span class="tile-ic">{ico2('mapa', 24)}</span><b>Encontre um representante</b><small>{nreps} representantes em {nufs} estados</small></a>
<a class="tile rv" href="{R}{DOC_URL}"><span class="tile-ic">{ico2('doc', 24)}</span><b>Central de documentos</b><small>Catálogo, certificados INMETRO e ISO 9001</small></a>
<a class="tile rv" href="{R}{CALC_TOM_URL}"><span class="tile-ic">{ico2('calc', 24)}</span><b>Calculadora de tomadas</b><small>Quantidade mínima por cômodo</small></a>
<a class="tile rv" href="{R}{CALC_URL}"><span class="tile-ic">{ico2('calc', 24)}</span><b>Calculadora de amperagem</b><small>Tomada de 10 A ou de 20 A?</small></a>
<a class="tile rv" href="{R}{CMP_URL}"><span class="tile-ic">{ico2('cmp', 24)}</span><b>Comparar produtos</b><small>Até 4 produtos lado a lado</small></a>
<a class="tile rv" href="{RASTREIO}" target="_blank" rel="noopener"><span class="tile-ic">{ico('caminhao')}</span><b>Rastrear pedido</b><small>Acompanhe a sua entrega</small></a>
</div></div></section>

<section class="faixa-verde"><div class="wrap faixa-w rv">
<div><h2>Precisa de ajuda para escolher?</h2><p>Fale com a nossa equipe ou baixe o catálogo completo.</p></div>
<div class="faixa-acoes"><a class="btn btn-esc" href="{R}contato/">Fale conosco</a><a class="btn btn-borda" href="{CATALOGO_PDF}" target="_blank" rel="noopener">{ico('baixar')}Catálogo 2026</a></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="sec-cab rv"><div><p class="olho">Conteúdos</p><h2>Dicas e novidades</h2></div><a class="lnk" href="{R}blog/">Ver todos {ico2("seta", 16)}</a></div>
<div class="posts">{blog}</div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap duo">
<a class="esg-card rv" href="{R}esg/"><p class="olho">ESG</p><h3>Compromisso que vai além da fábrica</h3><p>Projetos de esporte, leitura, saúde e cultura apoiados pela ILUMI.</p><span class="lnk">Conheça os projetos {ico2("seta", 16)}</span></a>
{news_form()}
</div></section>'''
    ld = [ORG, {"@context": "https://schema.org", "@type": "WebSite", "name": "ILUMI Materiais Elétricos", "url": SITE + "/", "inLanguage": "pt-BR",
                "publisher": {"@id": SITE + "/#organizacao"},
                "potentialAction": {"@type": "SearchAction", "target": SITE + "/produtos/?q={busca}", "query-input": "required name=busca"}}]
    add(page('', 'ILUMI Materiais Elétricos | Tomadas, interruptores, extensões e adaptadores',
             f'Fabricante de material elétrico em Leme/SP desde 1998: tomadas, interruptores, extensões, plugues e adaptadores. {TOT} produtos com ficha técnica e ISO 9001.',
             body, '', ld, og_img=SITE + '/' + FOTO_LINHA.get('I9', '')), '1.0')

def news_form():
    return '''<div class="news rv" id="fique-por-dentro"><p class="olho">Newsletter</p><h3>Fique por dentro</h3><p>Receba lançamentos, catálogos e novidades por e-mail.</p>
<form data-news><label class="campo"><span>Nome</span><input name="nome" autocomplete="name" required></label>
<label class="campo"><span>E-mail</span><input name="email" type="email" autocomplete="email" required></label>
<label class="aceite"><input type="checkbox" required>Aceito a <a href="@@R@@politica-de-privacidade/" target="_blank">Política de Privacidade</a>.</label>
<button class="btn btn-pri">Inscrever</button><p class="form-msg" role="status"></p></form></div>'''

def paineis(R, lista):
    pn = ''
    for i, l in enumerate(lista):
        txt, cores = frase_linha(l)
        n = len(grupos_de(por_lin(l)))
        pn += (f'<a class="painel{" ativo" if i == 0 else ""}" href="{R}{LIN_URL[l]}"><span class="fundo" style="background-image:url(\'{R}{FOTO_PAINEL.get(l, FOTO_LINHA[l])}\')"></span><span class="grad"></span>'
               f'<span class="nome-v" aria-hidden="true">{E(l)}</span><span class="txt"><small>{n} modelos</small><b>Linha {E(l)}</b><span class="painel-d">{E(txt)}</span><span class="btn btn-branco btn-p">Ver linha</span></span></a>')
    return pn

# ======================= CATÁLOGO =======================
def produtos_index():
    R = '../'
    cats = ''
    for c in CATS:
        hp = foto_de(por_cat(c), lambda p: p['k'] == 'Conjunto')
        cats += (f'<a class="ccard ccard-p" href="{R}{CAT_URL[c]}"><span class="ccard-img">{img_tag(hp, 400)}</span><span class="ccard-t"><b>{E(c)}</b>'
                 f'<small>{len(grupos_de(por_cat(c)))} modelos</small></span></a>')
    body = (topo(R, [('Início', ''), ('Produtos', 'produtos/')], 'Catálogo', 'Produtos ILUMI',
                 f'{len(GRUPOS)} modelos e {TOT} códigos de material elétrico, com ficha técnica, código de barras e certificado INMETRO quando aplicável.')
            + abas_cat(R, '') + f'<div class="wrap"><div class="ccards ccards-p ccards-4">{cats}</div>{catalogo(R, "todos", PRODS, "Todos os produtos")}'
            + '<div class="intro-seo"><h2>Material elétrico direto do fabricante</h2><p>A ILUMI fabrica em Leme/SP tomadas e interruptores de embutir e de sobrepor, plugues e adaptadores no padrão brasileiro (NBR 14136), extensões elétricas, filtros de linha, soquetes, canaletas, quadros e caixas de passagem. Cada produto tem página própria com código ILUMI, EAN, NCM, medidas da embalagem e, quando aplicável, o certificado INMETRO.</p></div></div>')
    add(page('produtos/', f'Produtos ILUMI | {TOT} itens de material elétrico com ficha técnica',
             f'Catálogo ILUMI com {TOT} produtos: tomadas, interruptores, extensões, filtros de linha, plugues, adaptadores, soquetes, canaletas e quadros. Filtre por linha, corrente e tensão.',
             body, 'produtos', [crumbs([('Início', ''), ('Produtos', 'produtos/')])]), '0.9')

def categoria(c):
    R = '../../'
    ps = por_cat(c)
    bp = foto_de(ps, lambda p: p['k'] == 'Conjunto')
    faq = FAQ_TOMADA if c == 'Interruptores e Tomadas' else []
    faq_html = ''.join(f'<details class="faq"><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
    lin_links = ''
    if c == 'Interruptores e Tomadas':
        lin_links = '<p>Linhas: ' + ', '.join(f'<a href="{R}{LIN_URL[l]}">{E(l)}</a>' for l in LINHAS_TI if any(p["l"] == l for p in ps)) + '.</p>'
    ng = len(grupos_de(ps))
    body = (topo(R, [('Início', ''), ('Produtos', 'produtos/'), (c, CAT_URL[c])], 'Categoria', E(c),
                 f'{E(CAT_TXT.get(c, ""))} {ng} modelos ({len(ps)} códigos, contando as cores).', bp)
            + abas_cat(R, c) + f'<div class="wrap">{catalogo(R, "cat:" + c, ps, c)}'
            + f'<div class="intro-seo"><h2>{E(c)} ILUMI</h2><p>{E(CAT_TXT.get(c, ""))} Os {len(ps)} itens são fabricados pela ILUMI e têm página própria com código, EAN, NCM e dados de embalagem. Para comprar ou revender, <a href="{R}representantes/">fale com o representante da sua região</a>.</p>{lin_links}{faq_html}</div></div>')
    ld = [crumbs([('Início', ''), ('Produtos', 'produtos/'), (c, CAT_URL[c])]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{c} ILUMI", "url": SITE + '/' + CAT_URL[c],
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(ps), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + '/' + p['url'], "name": p['nome']} for i, p in enumerate(ps[:100])]}}]
    if faq: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    add(page(CAT_URL[c], f'{c} | {len(ps)} produtos ILUMI', meta_desc(f'{c} ILUMI: {CAT_TXT.get(c, "")} {len(ps)} produtos com ficha técnica e certificado, direto do fabricante.'),
             body, 'produtos', ld, og_img=thumb(bp['img'], 1200) if bp else ''), '0.8')

# ======================= LINHAS =======================
def linhas_index():
    R = '../'
    com = [l for l in LINHAS_TI if l in FOTO_LINHA]
    outras = ''
    for l in LINHAS_TI + [x for x in LINHAS if x not in LINHAS_TI]:
        if l in FOTO_LINHA: continue
        hp = foto_de(por_lin(l), lambda p: p['k'] == 'Conjunto')
        txt, _ = frase_linha(l)
        outras += f'<a class="ccard ccard-p" href="{R}{LIN_URL[l]}"><span class="ccard-img">{img_tag(hp, 400)}</span><span class="ccard-t"><b>Linha {E(l)}</b><small>{E(txt)}</small></span></a>'
    body = (topo(R, [('Início', ''), ('Linhas', 'linhas/')], 'Linhas', 'Linhas ILUMI', 'Tomadas e interruptores por linha de acabamento, e as linhas Flex, Pinos e Adaptadores, Caixas e Quadros, Canaletas, Iluminação e Eletrônica.')
            + f'<div class="wrap"><section class="sec" style="padding-top:8px"><div class="paineis paineis-g">{paineis(R, com)}</div></section>'
            + (f'<section class="sec" style="padding-top:0"><div class="sec-cab"><div><p class="olho">Linhas de produto</p><h2>Outras linhas ILUMI</h2></div></div><div class="ccards ccards-p">{outras}</div></section>' if outras else '') + '</div>')
    add(page('linhas/', 'Linhas de tomadas e interruptores | ILUMI', meta_desc('Conheça as linhas de tomadas e interruptores ILUMI: ' + ', '.join(LINHAS_TI) + '. Placas, módulos e conjuntos com ficha técnica.'),
             body, 'linhas', [crumbs([('Início', ''), ('Linhas', 'linhas/')])]), '0.7')

def linha(l):
    R = '../../'
    ps = por_lin(l)
    gs = grupos_de(ps)
    hp = foto_de(ps, lambda p: p['k'] == 'Conjunto')
    u3 = L3D.get(l)
    txt, cores = frase_linha(l)
    LT = LINHAS_TI if l in LINHAS_TI else [l]
    cat_l = _col.Counter(p['f'] for p in ps).most_common(1)[0][0]
    trilha_l = [('Início', ''), ('Linhas', 'linhas/'), ('Linha ' + l, LIN_URL[l])] if l in LINHAS_TI else [('Início', ''), ('Produtos', 'produtos/'), (cat_l, CAT_URL[cat_l]), ('Linha ' + l, LIN_URL[l])]
    i = LT.index(l); ant, prox = LT[i - 1], LT[(i + 1) % len(LT)]
    cor = COR.get(l, '#25AE13')
    if l in FOTO_LINHA:
        heroi = (f'<div class="lh-foto"><picture>' + (f'<source media="(max-width:700px)" srcset="{R}{FOTO_PAINEL[l]}">' if l in FOTO_PAINEL else '') +
                 f'<img src="{R}{FOTO_LINHA[l]}" srcset="{R}{FOTO_LINHA[l][:-4]}-1440.jpg 1440w, {R}{FOTO_LINHA[l]} 2880w" sizes="100vw" alt="Linha {E(l)} ILUMI aplicada na parede" fetchpriority="high" decoding="async"></picture></div>')
    else:
        heroi = f'<div class="lh-foto lh-prod"><span>{img_tag(hp, 900, eager=True)}</span></div>'
    sw = ''.join(f'<span class="sw"><i style="background:{HEX.get(c, "#ccc")}"></i>{E(c)}</span>' for c in cores)
    # composição da linha: um bloco por tipo, com foto e quantidade (filtra o catálogo ao clicar)
    comp = ''
    tipos = []
    for p in ps:
        if p['k'] not in tipos: tipos.append(p['k'])
    for k in tipos:
        pk = [p for p in ps if p['k'] == k]
        fp = foto_de(pk)
        comp += f'<a class="comp rv" href="#catalogo" data-filtro="k={E(k)}"><span class="comp-img">{img_tag(fp, 400)}</span><b>{E(k)}</b><small>{len(grupos_de(pk))} modelos</small></a>'
    palco = (f'<div class="c3d-palco rv"><p class="c3d-dica">{ico("cubo")}Em 3D: gire e aproxime a linha {E(l)}</p>'
             f'<div class="palco" id="palco" data-3d="{E(u3.split('|')[0].split('=')[-1] if u3 else '')}">' + (('<div class="palco-cores" role="group" aria-label="Cor do modelo 3D">' + ''.join(f'<button type="button" data-3d="{E(c.split("=")[1])}" aria-pressed="{str(i == 0).lower()}"><i style="background:{HEX.get(c.split("=")[0], "#ccc")}"></i>{E(c.split("=")[0])}</button>' for i, c in enumerate(u3.split('|'))) + '</div>') if u3 and '|' in u3 else '') + f'<button class="palco-capa" type="button" aria-label="Abrir modelo 3D">{img_tag(hp, 900) if hp else ""}</button>'
             f'<span class="palco-dica" aria-hidden="true">{ico("gira")}Arraste para girar</span></div></div>') if u3 else ''
    body = f'''<section class="lh" style="--lc:{cor}">{heroi}<div class="lh-veu"></div>
<div class="wrap lh-c">{migalha(trilha_l, R)}
<p class="olho">Linha</p><h1 class="lh-nome">{E(l)}</h1><p class="lead">{E(txt)}. {len(gs)} modelos{(" em " + (", ".join(cores[:-1]) + " e " + cores[-1] if len(cores) > 1 else cores[0])).lower() if cores else ""}.</p>
<div class="hero-cta"><a class="btn btn-pri" href="#catalogo">Ver produtos da linha</a>{f'<a class="btn btn-vidro" href="#palco">Ver em 3D</a>' if u3 else ''}</div></div></section>
{"" if l not in LINHAS_TI else f"""<nav class="lin-nav" aria-label="Outras linhas"><div class="wrap lin-nav-w"><a class="ln-ant" href="{R}{LIN_URL[ant]}">{ico2('prev', 18)}<span><small>Anterior</small>Linha {E(ant)}</span></a>
<div class="ln-todas">{"".join(f'<a href="{R}{LIN_URL[x]}"{ATUAL if x == l else ""}>{E(x)}</a>' for x in LT)}</div>
<a class="ln-prox" href="{R}{LIN_URL[prox]}"><span><small>Próxima</small>Linha {E(prox)}</span>{ico2('next', 18)}</a></div></nav>"""}
<section class="sec sec-c3d"><div class="wrap{' c3d' if palco else ''}"><div class="c3d-comp">
<div class="sec-cab rv"><div><p class="olho">Composição</p><h2>O que compõe a linha {E(l)}</h2></div>{f'<div class="sws">{sw}</div>' if sw else ''}</div>
<div class="comps">{comp}</div></div>{palco}</div></section>
<div class="wrap">{catalogo(R, "lin:" + l, ps, "Linha " + l)}
<div class="intro-seo"><h2>Linha {E(l)} ILUMI</h2><p>A linha {E(l)} reúne {len(ps)} itens ILUMI. Cada peça tem página com código, EAN, medidas e certificado quando aplicável.</p></div></div>'''
    ld = [crumbs(trilha_l),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Linha {l} ILUMI", "url": SITE + '/' + LIN_URL[l],
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(ps), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + '/' + p['url']} for i, p in enumerate(ps[:100])]}}]
    og = (SITE + '/' + FOTO_LINHA[l]) if l in FOTO_LINHA else (thumb(hp['img'], 1200) if hp else '')
    add(page(LIN_URL[l], f'Linha {l} | Tomadas e interruptores ILUMI', meta_desc(f'Linha {l} ILUMI: {txt.lower()}. {len(gs)} modelos com fotos, fichas técnicas' + (' e modelo 3D' if u3 else '') + '.'),
             body, 'linhas', ld, og_img=og), '0.8')

# ======================= PRODUTO =======================
def produto(p):
    R = '../../'
    fotos = [u for u in [p['img']] + p['mais'] if u]
    irs = p['irmaos']
    nm = p['nome']
    galeria = ''
    if fotos:
        galeria = ''.join(f'<button type="button" class="mini" data-foto="{E(thumb(u, 1200))}" data-foto-alt="{E(alt_url(u))}" data-dl="{E(dl_url(u))}" aria-pressed="{str(i == 0).lower()}"><span class="sr">Foto {i + 1}</span><img src="{E(thumb(u, 160))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.remove()"></button>' for i, u in enumerate(fotos)) if len(fotos) > 1 else ''
        pri = f'<img src="{E(thumb(fotos[0], 1200))}" data-alt="{E(alt_url(fotos[0]))}" alt="{E(nm)} – ILUMI Cód. {E(p["c"])}" referrerpolicy="no-referrer" onerror="ie(this)" fetchpriority="high">'
    else:
        pri = '<div class="sem-foto">Foto em breve</div>'
    selo = f'<img class="selo-pp" src="{R}assets/selo-inmetro.png" alt="Certificado INMETRO" width="64" height="42">' if p['cert'] else ''
    cores = ''
    if len(irs) > 1:
        cores = '<div class="pp-cores"><p>Cor: <b>' + E(p['cor']) + '</b></p><div>' + ''.join(
            f'<a href="{R}{x["url"]}" class="bol-g{" sel" if x is p else ""}" style="background:{HEX.get(x["cor"], "#ccc")}" title="{E(x["cor"])} · Cód. {E(x["c"])}"{" aria-current=page" if x is p else ""}><span class="sr">{E(x["cor"])}</span></a>' for x in irs) + '</div></div>'
    resumo = p['d'] or f'{nm} fabricado pela ILUMI.'
    primeira = re.split(r'(?<=[.!?])\s', resumo, maxsplit=1)[0]
    chips = ''.join(f'<li><b>{E(a)}</b>{f"<span>{E(b)}</span>" if b else ""}</li>' for a, b in destaques(p))
    dif, tec_ca = separa_carac(p)
    difh = ''.join(f'<li>{ico("check")}<span>{E(x)}</span></li>' for x in dif)
    # especificações: produto e logística, só com dados cadastrados
    t_prod = [('Código ILUMI', p['c']), ('Categoria', p['f'] + (' · ' + p['k'] if p['k'] else ''))]
    if p['l']: t_prod.append(('Linha', p['l']))
    if p['cor']: t_prod.append(('Cor', p['cor']))
    if p['amp']: t_prod.append(('Corrente', p['amp']))
    if p['volt']: t_prod.append(('Tensão', p['volt']))
    if p['polo']: t_prod.append(('Configuração', p['polo']))
    if p['ncm']: t_prod.append(('NCM', p['ncm']))
    if p['cert']: t_prod.append(('Certificação', 'INMETRO' + (' · Nº ' + p['cert']['num'] if p['cert'].get('num') else '')))
    elif p['cert_obs']: t_prod.append(('Certificação', p['cert_obs']))
    t_log = ([('Unidade de venda', p['u'])] if p['u'] else []) + p['ficha']
    tab = lambda rows: ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td></tr>' for a, b in rows)
    docs = ''
    if p['cert'] and p['cert'].get('url'):
        c = p['cert']
        info = ' · '.join(x for x in [f'Nº {c["num"]}' if c.get('num') else '', c.get('norma', ''), f'válido até {c["val"]}' if c.get('val') else ''] if x)
        docs += f'<a class="doc" href="{E(dl_url(c["url"]))}" rel="nofollow"><span class="doc-ic">{ico2("doc", 22)}</span><span><b>Certificado INMETRO</b><small>{E(info) or "PDF"}</small></span>{ico("baixar")}</a>'
    if fotos: docs += f'<a class="doc" id="dl-foto" href="{E(dl_url(fotos[0]))}" rel="nofollow"><span class="doc-ic">{ico("baixar")}</span><span><b>Imagem do produto</b><small>Arquivo original em alta resolução</small></span>{ico("baixar")}</a>'
    _raw = d['produtos'][p['idx']]
    _fr = {'p': {k: _raw.get(k) for k in ('c', 'n', 'linha', 'familia', 'categoria', 'desc', 'carac', 'aplic', 'sp', 'ncm')},
           'i': FICHA_IMG.get(p['c']), 'mais': (d.get('imgMais') or {}).get(p['c']) or [], 'ce': FICHA_CERT.get(p['c'])}
    docs += f'<button type="button" class="doc" data-ficha><span class="doc-ic">{ico2("doc", 22)}</span><span><b>Ficha técnica</b><small>Baixar PDF</small></span>{ico("baixar")}</button><script type="application/json" id="ficha-dados">{json_seguro(_fr)}</script>'
    docs += f'<a class="doc" href="{CATALOGO_PDF}" target="_blank" rel="noopener"><span class="doc-ic">{ico2("doc", 22)}</span><span><b>Catálogo de produtos 2026</b><small>PDF completo</small></span>{ico("baixar")}</a>'
    cert = ''
    if p['cert']:
        c = p['cert']
        info = ' · '.join(x for x in [f'Nº {c["num"]}' if c.get('num') else '', c.get('norma', ''), f'Válido até {c["val"]}' if c.get('val') else ''] if x)
        cert = f'<div class="certi"><img src="{R}assets/selo-inmetro.png" alt="" width="64" height="42"><div><b>Produto certificado pelo INMETRO</b><span>{E(info)}</span></div><a class="lnk" href="{E(c["url"])}" target="_blank" rel="noopener">Ver certificado</a></div>'
    rel = [x for x in PRODS if x['irmaos'] is not irs and x['k'] == p['k'] and (x['l'] == p['l'] if p['l'] else x['f'] == p['f'])]
    if len(rel) < 6: rel += [x for x in PRODS if x['irmaos'] is not irs and x['f'] == p['f'] and x not in rel]
    relh = ''.join(card(g[0], R) for g in grupos_de(rel)[:12])
    trilha = [('Início', ''), ('Produtos', 'produtos/'), (p['f'], CAT_URL[p['f']])] + ([('Linha ' + p['l'], LIN_URL[p['l']])] if p['l'] else []) + [(nm, p['url'])]
    share_txt = f'{nm} – ILUMI Cód. {p["c"]}'
    body = f'''<section class="pp"><div class="wrap">{migalha(trilha, R)}
<div class="pp-w">
<div class="pp-gal"><div class="pp-palco" id="foto-pri">{pri}{selo}{f'<button type="button" class="pp-zoom ico-btn" data-zoom aria-label="Ampliar foto">{ico2("zoom")}</button>' if fotos else ''}</div>{f'<div class="minis">{galeria}</div>' if galeria else ''}</div>
<div class="pp-cab">
<p class="pp-meta">{f'<a href="{R}{LIN_URL[p["l"]]}">Linha {E(p["l"])}</a> · ' if p['l'] else ''}<a href="{R}{CAT_URL[p['f']]}">{E(p['k'] if p['k'] and p['k'] != 'Outros' else p['f'])}</a></p>
<h1>{E(nm)}</h1>
<p class="pp-ref">Cód. <b>{E(p['c'])}</b><button type="button" class="lnk-btn" data-copiar="{E(p['c'])}">Copiar código</button></p>
</div>
<div class="pp-info">
<p class="pp-resumo">{E(primeira)}</p>
{f'<ul class="pp-chips">{chips}</ul>' if chips else ''}
{cores}
<div class="pp-acoes"><a class="btn btn-pri" href="{R}representantes/">Encontrar representante</a><a class="btn btn-sec" data-wa="Olá! Quero um orçamento do produto ILUMI Cód. {E(p['c'])} – {E(nm)}" href="{R}contato/">Pedir orçamento</a></div>
<div class="pp-mini-acoes"><button type="button" class="lnk-btn" data-share data-share-txt="{E(share_txt)}">{ico2('share', 18)}Compartilhar</button><a class="lnk-btn" data-share-wa="{E(share_txt)}" href="https://wa.me/" target="_blank" rel="noopener">{ico('zap')}WhatsApp</a><button type="button" class="lnk-btn" data-cmp="{E(p['c'])}" aria-pressed="false">{ico2('cmp', 18)}<span>Comparar</span></button></div>
</div></div></div></section>
<nav class="pp-nav" aria-label="Seções do produto"><div class="wrap"><a href="#visao">Visão geral</a><a href="#specs">Especificações</a><a href="#docs">Documentos</a>{'<a href="#rel">Relacionados</a>' if relh else ''}</div></nav>
<section class="sec pp-sec" id="visao"><div class="wrap pp-dois">
<div><p class="olho">Visão geral</p><h2 class="pp-h2">Sobre o produto</h2><p class="pp-txt">{E(resumo)}</p>{f'<p class="pp-uso"><b>Onde usar</b>{E(p["a"])}</p>' if p['a'] else ''}</div>
{f'<div><p class="olho">Diferenciais</p><ul class="difs">{difh}</ul></div>' if difh else '<div></div>'}
</div></section>
<section class="sec pp-sec sec-cinza" id="specs"><div class="wrap">
<div class="sec-cab"><div><p class="olho">Técnico</p><h2>Especificações técnicas</h2></div></div>
<div class="specs"><div><h3>Produto</h3><table class="tab"><tbody>{tab(t_prod)}</tbody></table></div>
{f'<div><h3>Embalagem e logística</h3><table class="tab"><tbody>{tab(t_log)}</tbody></table></div>' if t_log else ''}</div>
{cert}
</div></section>
<section class="sec pp-sec" id="docs"><div class="wrap"><div class="sec-cab"><div><p class="olho">Downloads</p><h2>Documentos</h2></div></div><div class="docs">{docs}</div></div></section>
{f'<section class="sec pp-sec" id="rel" style="padding-top:0"><div class="wrap"><div class="sec-cab"><div><p class="olho">Veja também</p><h2>Produtos relacionados</h2></div><a class="lnk" href="{R}{CAT_URL[p["f"]]}">Ver categoria {ico2("seta", 16)}</a></div><div class="trilho-w"><div class="trilho">{relh}</div><div class="trilho-nav"><button type="button" class="ico-btn" data-trilho="-1" aria-label="Anteriores">{ico2("prev")}</button><button type="button" class="ico-btn" data-trilho="1" aria-label="Próximos">{ico2("next")}</button></div></div></div></section>' if relh else ''}
<section class="faixa-verde"><div class="wrap faixa-w"><div><h2>Encontre um representante ILUMI</h2><p>Encontre o representante ILUMI que atende a sua região.</p></div><div class="faixa-acoes"><a class="btn btn-esc" href="{R}representantes/">Encontrar representante</a></div></div></section>
<dialog class="zoom" id="zoom" aria-label="Fotos do produto"><button type="button" class="ico-btn zoom-x" data-zoom-fechar aria-label="Fechar">{ico('x')}</button><div class="zoom-palco"><img alt="{E(nm)}" id="zoom-img"></div>{'<button type="button" class="ico-btn zoom-p" data-zoom-ir="-1" aria-label="Foto anterior">' + ico2('prev') + '</button><button type="button" class="ico-btn zoom-n" data-zoom-ir="1" aria-label="Próxima foto">' + ico2('next') + '</button>' if len(fotos) > 1 else ''}</dialog>
<script type="application/json" id="fotos-pp">{json_seguro([thumb(u, 1600).replace('@@R@@', '') for u in fotos])}</script>'''
    prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": nm, "sku": p['c'], "mpn": p['c'],
               "brand": {"@type": "Brand", "name": "ILUMI"}, "manufacturer": {"@id": SITE + "/#organizacao"},
               "category": p['f'] + ' > ' + p['k'], "url": SITE + '/' + p['url'], "description": resumo}
    if fotos: prod_ld['image'] = [thumb(u, 1200) for u in fotos[:5]]
    if p['cor']: prod_ld['color'] = p['cor']
    g = p.get('ean', '')
    if len(g) in (8, 12, 13, 14): prod_ld['gtin' + str(len(g))] = g
    props = [{"@type": "PropertyValue", "name": a, "value": b} for a, b in [('Linha', p['l']), ('Corrente', p['amp']), ('Tensão', p['volt'])] if b]
    if p['cert']: props.append({"@type": "PropertyValue", "name": "Certificação", "value": "INMETRO " + (p['cert'].get('num') or '')})
    if props: prod_ld['additionalProperty'] = props
    title = f'{nm} | Cód. {p["c"]} | ILUMI'
    desc = meta_desc(f'{nm} ILUMI (Cód. {p["c"]}). ' + (primeira.rstrip('.') + '. ' if p['d'] else '') + ('Certificado INMETRO. ' if p['cert'] else '') + 'Ficha técnica, EAN e representante na sua região.')
    add(page(p['url'], title, desc, body, 'produtos', [prod_ld, crumbs(trilha)], og_img=thumb(fotos[0], 1200) if fotos else ''), '0.7')

# ======================= INSTITUCIONAL =======================
def sobre():
    R = '../'
    tl = ''
    for i, (ano, t, x, img) in enumerate(HISTORIA):
        x = x.format(tot=TOT)
        tl += (f'<li class="tl-i{" on" if i == 0 else ""}" data-i="{i}"><button type="button" class="tl-ano" aria-expanded="{str(i == 0).lower()}" aria-controls="tl-p{i}">{ano}</button>'
               f'<div class="tl-p" id="tl-p{i}"><h3>{E(t)}</h3><p>{E(x)}</p>{f"<img src={chr(34)}{E(img if img.startswith(chr(104)) else R + img)}{chr(34)} alt={chr(34)}{E(t)}{chr(34)}{(chr(32)+"class=tl-selo") if img.endswith(".png") else (chr(32)+"class=tl-foto")} loading=lazy decoding=async>" if img else ""}</div></li>')
    nreps = len(REPS_OK); nufs = len({r["u"] for r in REPS_OK}); ncert = sum(1 for p in PRODS if p['cert'])
    body = f'''{topo(R, [('Início', ''), ('Sobre a ILUMI', 'sobre/')], 'Sobre a ILUMI', 'De uma garagem em São Paulo para casas de todo o Brasil.', 'Somos uma empresa 100% nacional, focada em inovação, qualidade e soluções em material elétrico.')}
<section class="sec"><div class="wrap inst">
<div class="inst-t rv"><p class="olho">Quem somos</p><h2>Indústria brasileira, desde 1998.</h2><p>A ILUMI nasceu em 1998, em uma garagem no bairro Morro Doce, em São Paulo. Em 2003 a fábrica foi para Leme, no interior paulista. Somos uma empresa 100% nacional, focada em inovação, alta qualidade e soluções em material elétrico.</p></div>
<div class="inst-f rv"><img src="{R}assets/historia/2022.jpg" alt="Time ILUMI reunido na fábrica em Leme/SP" loading="lazy" decoding="async"></div>
<dl class="nums rv"><div><dt>Fundação</dt><dd>1998</dd></div><div><dt>Fábrica em Leme/SP</dt><dd>2003</dd></div><div><dt>Produtos ativos</dt><dd>{TOT}</dd></div><div><dt>Com certificado INMETRO</dt><dd>{ncert}</dd></div><div><dt>Representantes</dt><dd>{nreps}<small> em {nufs} estados</small></dd></div></dl>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="sec-cab rv"><div><p class="olho">Fábrica</p><h2>Nossa fábrica em Leme/SP</h2></div></div>
<div class="galeria">{''.join(f'<figure class="rv"><img src="{R}{f}" alt="Fábrica da ILUMI em Leme/SP vista do alto" loading="lazy" decoding="async"></figure>' for f in FOTOS_FABRICA)}</div></div></section>
<section class="sec sec-cinza" id="historia"><div class="wrap"><div class="sec-cab rv"><div><p class="olho">Linha do tempo</p><h2>Nossa história</h2></div></div>
<ol class="tl" id="tl" style="--n:{len(HISTORIA)}">{tl}</ol></div></section>
{secao_cultura(R)}
{secao_premios_novos(R)}
<section class="faixa-verde"><div class="wrap faixa-w"><div><h2>Qualidade certificada ISO 9001</h2><p>Política da qualidade: satisfação dos clientes pela qualidade dos produtos, desenvolvimento de colaboradores e processos e compromisso com clientes, fornecedores e obrigações legais.</p></div><div class="faixa-acoes"><a class="btn btn-esc" href="{ISO_URL}" target="_blank" rel="noopener">Ver certificado ISO 9001</a></div></div></section>'''
    add(page('sobre/', 'Sobre a ILUMI | Fabricante de material elétrico desde 1998',
             'Conheça a ILUMI: fabricante 100% nacional de material elétrico, fundada em 1998 e com fábrica em Leme/SP desde 2003. História, propósito, valores e ISO 9001.',
             body, 'sobre', [ORG, crumbs([('Início', ''), ('Sobre a ILUMI', 'sobre/')])], og_img=SITE + '/' + FOTO_FABRICA), '0.6')

def esg():
    R = '../'
    pj = ''.join(f'<div class="proj rv"><p class="olho">{E(b)}</p><b>{E(a)}</b><p>{E(c)}</p></div>' for a, b, c in PROJETOS)
    body = f'''{topo(R, [('Início', ''), ('ESG', 'esg/')], 'ESG', 'ESG na ILUMI', 'Projetos que apoiamos por meio de leis de incentivo e fundos municipais, e os canais que garantem transparência.')}
<section class="sec"><div class="wrap"><div class="sec-cab"><div><p class="olho">Social</p><h2>Projetos apoiados</h2></div></div><div class="projs">{pj}</div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap inst"><div class="inst-t"><p class="olho">Social</p><h2>Relatório de transparência e igualdade salarial</h2><p>Os dados de remuneração entre mulheres e homens e as ações da ILUMI para aumentar a diversidade estão publicados no relatório de transparência.</p><a class="btn btn-sec" href="https://www.ilumi.com.br/relatorio-de-transparencia/" target="_blank" rel="noopener">Ver relatório</a></div>
<div class="inst-f inst-doc"><img src="{E(IMG_RELATORIO)}" alt="Trecho do relatório de transparência e igualdade salarial da ILUMI" loading="lazy" decoding="async"></div></div></section>
<section class="sec sec-cinza"><div class="wrap"><div class="tiles">
<a class="tile" href="https://www.ilumi.com.br/canal-de-etica/" target="_blank" rel="noopener"><span class="tile-ic">{ico('escudo')}</span><b>Canal de ética</b><small>Governança</small></a>
<a class="tile" href="https://www.ilumi.com.br/relatorio-de-transparencia/" target="_blank" rel="noopener"><span class="tile-ic">{ico2('doc', 24)}</span><b>Relatório de transparência e igualdade salarial</b><small>Social</small></a>
<a class="tile" href="{ISO_URL}" target="_blank" rel="noopener"><span class="tile-ic">{ico('check')}</span><b>Certificado ISO 9001</b><small>Qualidade</small></a></div></div></section>'''
    add(page('esg/', 'ESG e projetos sociais | ILUMI', 'Conheça os projetos sociais, esportivos, culturais e de saúde apoiados pela ILUMI, além do canal de ética e do relatório de transparência.',
             body, 'esg', [crumbs([('Início', ''), ('ESG', 'esg/')])]), '0.6')

def blog():
    R = '../'
    posts = ''.join(f'<a class="post rv" href="{u}"><span class="post-img"><img src="{E(im)}" alt="" loading="lazy" decoding="async"></span><span class="post-t"><b>{E(t)}</b><small>{E(x)}</small></span></a>' for t, u, im, x in BLOG)
    body = f'''{topo(R, [('Início', ''), ('Conteúdos', 'blog/')], 'Conteúdos', 'Blog e conteúdos ILUMI', 'Dicas de instalação elétrica, como escolher o produto certo e novidades da ILUMI.')}
<section class="sec"><div class="wrap"><div class="posts">{posts}</div></div></section>
<section class="sec sec-cinza"><div class="wrap"><div class="sec-cab"><div><p class="olho">Ferramentas</p><h2>Mais conteúdos</h2></div></div><div class="tiles">
<a class="tile" href="{R}{CALC_URL}"><span class="tile-ic">{ico2('calc', 24)}</span><b>Calculadora de amperagem</b><small>Tomada de 10 A ou de 20 A?</small></a>
<a class="tile" href="{R}{CALC_TOM_URL}"><span class="tile-ic">{ico2('calc', 24)}</span><b>Calculadora de tomadas e interruptores</b><small>Quantidade mínima por cômodo</small></a>
<a class="tile" href="{R}{DOC_URL}"><span class="tile-ic">{ico2('doc', 24)}</span><b>Central de documentos</b><small>Catálogo, certificados e e-book</small></a></div></div></section>
<section class="sec"><div class="wrap duo">{news_form()}<a class="esg-card" href="{EBOOK_URL}" target="_blank" rel="noopener"><p class="olho">E-book</p><h3>Guia ILUMI para construtoras</h3><p>Material em PDF para quem especifica e compra em obra.</p><span class="lnk">Baixar PDF {ico2("seta", 16)}</span></a></div></section>'''
    add(page('blog/', 'Blog e conteúdos ILUMI | Dicas de instalação elétrica e novidades', 'Dicas sobre tomadas, extensões, filtros de linha e instalação elétrica, além de calculadoras, e-book e novidades da ILUMI.',
             body, 'blog', [crumbs([('Início', ''), ('Conteúdos', 'blog/')])]), '0.5')

def contato():
    R = '../'
    body = f'''{topo(R, [('Início', ''), ('Contato', 'contato/')], 'Contato', 'Fale com a ILUMI', 'Orçamentos, dúvidas comerciais, SAC, trocas e devoluções.')}
<section class="sec"><div class="wrap"><div class="tiles tiles-2">
<a class="tile" href="{TEL_LINK}"><span class="tile-ic">{ico('fone')}</span><b>{TEL}</b><small>Ligar para a fábrica</small></a>
<a class="tile" data-wa="Olá! Quero um orçamento ILUMI." href="https://www.ilumi.com.br/sac/"><span class="tile-ic">{ico('zap')}</span><b>Comercial</b><small>Orçamento, pedidos, boletos ou quero ser representante</small></a>
<a class="tile" href="https://www.ilumi.com.br/sac/" target="_blank" rel="noopener"><span class="tile-ic">{ico2('doc', 24)}</span><b>SAC</b><small>Troca, devolução, reembolso, reclamação ou elogio</small></a>
<a class="tile" href="{RASTREIO}" target="_blank" rel="noopener"><span class="tile-ic">{ico('caminhao')}</span><b>Rastrear pedido</b><small>Acompanhe a entrega da sua compra</small></a>
<a class="tile" href="{R}representantes/"><span class="tile-ic">{ico2('mapa', 24)}</span><b>Representantes</b><small>Encontre quem atende a sua região</small></a>
<a class="tile" href="{TRABALHE}" target="_blank" rel="noopener"><span class="tile-ic">{ico('pessoa')}</span><b>Trabalhe conosco</b><small>Vagas e banco de talentos</small></a></div>
<div class="endereco"><div><p class="olho">Endereço</p><h2>Rua Fábio Franzo, 230</h2><p>Distrito Industrial Paulo Kinock – Leme/SP – CEP 13612-390</p></div><a class="btn btn-sec" href="https://www.google.com/maps/search/?api=1&amp;query=Rua+F%C3%A1bio+Franzo+230+Leme+SP" target="_blank" rel="noopener">Ver no mapa</a></div>
</div></section>'''
    ld = [crumbs([('Início', ''), ('Contato', 'contato/')]), dict(ORG, **{"@type": "Organization", "contactPoint": {"@type": "ContactPoint", "telephone": TEL_LD, "contactType": "customer service", "areaServed": "BR", "availableLanguage": "Portuguese"}})]
    add(page('contato/', 'Contato | ILUMI Materiais Elétricos', f'Fale com a ILUMI: {TEL}. Orçamentos, SAC, rastreio de pedidos e atendimento comercial. Rua Fábio Franzo, 230, Leme/SP.',
             body, 'contato', ld), '0.5')

# ======================= FERRAMENTAS =======================
def calc_abas(R, atual):
    return (f'<nav class="abas" aria-label="Calculadoras"><div class="wrap"><div class="abas-t"><a class="aba" href="{R}{CALC_URL}"{ATUAL if atual == "a" else ""}>Amperagem</a>'
            f'<a class="aba" href="{R}{CALC_TOM_URL}"{ATUAL if atual == "t" else ""}>Tomadas e interruptores</a></div></div></nav>')

def ferramentas():
    R = '../'
    body = f'''{topo(R, [('Início', ''), ('Calculadora de amperagem', CALC_URL)], 'Ferramentas', 'Calculadora de amperagem', 'Descubra a corrente do aparelho e se ele precisa de tomada de 10 A ou de 20 A. Corrente (A) = Potência (W) ÷ Tensão (V).')}
{calc_abas(R, 'a')}
<section class="sec"><div class="wrap calc-w"><form id="calc-a" class="calc caixa">
<label class="campo"><span>Potência do aparelho (W)</span><input id="ca-w" type="number" min="1" inputmode="numeric" placeholder="Ex.: 1500" required></label>
<label class="campo"><span>Tensão da rede</span><select id="ca-v"><option value="127">127 V</option><option value="220">220 V</option></select></label>
<button class="btn btn-pri">Calcular</button><div id="ca-r" class="calc-r" aria-live="polite"></div></form>
<p class="nota">Resultado orientativo. O projeto da instalação deve ser feito por um profissional habilitado, conforme a NBR 5410.</p></div></section>'''
    add(page(CALC_URL, 'Calculadora de amperagem: tomada de 10 A ou 20 A? | ILUMI', 'Calcule a corrente do seu aparelho e descubra se ele precisa de tomada e plugue de 10 A ou 20 A. Ferramenta gratuita da ILUMI.',
             body, 'blog', [crumbs([('Início', ''), ('Calculadora de amperagem', CALC_URL)])]), '0.5')

def calc_tomadas():
    R = '../../'
    tipos = [('sala', 'Sala'), ('quarto', 'Quarto'), ('cozinha', 'Cozinha'), ('servico', 'Área de serviço / lavanderia'), ('banheiro', 'Banheiro'), ('varanda', 'Varanda'), ('outro', 'Outro cômodo (corredor, hall...)')]
    opts = ''.join(f'<option value="{k}">{t}</option>' for k, t in tipos)
    body = f'''{topo(R, [('Início', ''), ('Calculadora de tomadas e interruptores', CALC_TOM_URL)], 'Ferramentas', 'Calculadora de tomadas e interruptores', 'Some os cômodos e veja a quantidade mínima de tomadas de uso geral e de pontos de luz pedida pela NBR 5410.')}
{calc_abas(R, 't')}
<section class="sec"><div class="wrap calc-w calc-t">
<form id="calc-t" class="caixa calc">
<label class="campo"><span>Cômodo</span><select id="ct-tipo">{opts}</select></label>
<label class="campo"><span>Comprimento (m)</span><input id="ct-c" type="number" min="0.5" step="0.1" inputmode="decimal" placeholder="Ex.: 4" required></label>
<label class="campo"><span>Largura (m)</span><input id="ct-l" type="number" min="0.5" step="0.1" inputmode="decimal" placeholder="Ex.: 3,5" required></label>
<button class="btn btn-pri">Adicionar cômodo</button></form>
<div class="caixa ct-res" aria-live="polite"><div class="ct-cab"><h2>Seu projeto</h2><button type="button" class="lnk-btn" id="ct-limpar" hidden>Limpar</button></div><div id="ct-lista"><p class="nota">Adicione os cômodos para ver o total.</p></div></div>
</div>
<div class="wrap"><details class="faq"><summary>Quais regras a calculadora usa?</summary><p>NBR 5410, item 9.5.2: em salas e quartos, uma tomada a cada 5 m de perímetro (ou fração). Em cozinhas, copas e áreas de serviço, uma a cada 3,5 m de perímetro (ou fração). Banheiros: pelo menos uma, junto ao lavatório. Varandas: pelo menos uma. Demais cômodos: uma tomada até 6 m² de área e, acima disso, uma a cada 5 m de perímetro. Pelo menos um ponto de luz no teto por cômodo, comandado por interruptor. São quantidades mínimas; o projeto deve ser feito por um profissional habilitado.</p></details></div></section>'''
    add(page(CALC_TOM_URL, 'Calculadora de tomadas e interruptores por cômodo (NBR 5410) | ILUMI', 'Calcule a quantidade mínima de tomadas e pontos de luz de cada cômodo segundo a NBR 5410. Ferramenta gratuita da ILUMI.',
             body, 'blog', [crumbs([('Início', ''), ('Calculadora de tomadas e interruptores', CALC_TOM_URL)])]), '0.5')

def documentos():
    R = '../'
    linhas_c = ''
    for c in CATS:
        ps = [p for p in por_cat(c) if p['cert'] and p['cert'].get('url')]
        if not ps: continue
        rows = ''.join(f'<li data-t="{E(norm_txt(p["c"] + " " + p["nome"] + " " + (p["cert"].get("num") or "")))}"><a class="dc-p" href="{R}{p["url"]}"><b>{E(p["nome"])}</b><small>Cód. {E(p["c"])}{(" · Nº " + E(p["cert"]["num"])) if p["cert"].get("num") else ""}{(" · válido até " + E(p["cert"]["val"])) if p["cert"].get("val") else ""}</small></a><a class="lnk" href="{E(dl_url(p["cert"]["url"]))}" rel="nofollow">{ico("baixar")}PDF</a></li>' for p in ps)
        linhas_c += f'<details class="dc-g"><summary><b>{E(c)}</b><span>{len(ps)} certificados</span></summary><ul class="dc-l">{rows}</ul></details>'
    ncert = sum(1 for p in PRODS if p['cert'] and p['cert'].get('url'))
    mats = ''.join(f'<a class="doc" href="{E(m.get("f", "#"))}" target="_blank" rel="noopener"><span class="doc-ic">{ico2("doc", 22)}</span><span><b>{E(m["t"].title().replace("De ", "de "))}</b><small>{E(m.get("d", ""))}</small></span>{ico("baixar")}</a>' for m in d.get('marketing', []) if m.get('f') and 'TREIN' not in m.get('t', '').upper())
    body = f'''{topo(R, [('Início', ''), ('Central de documentos', DOC_URL)], 'Downloads', 'Central de documentos', f'Catálogo, certificados INMETRO de {ncert} produtos, certificado ISO 9001 e materiais para obra.')}
<section class="sec"><div class="wrap"><div class="sec-cab"><div><p class="olho">Geral</p><h2>Catálogos e materiais</h2></div></div>
<div class="docs">{mats or ''}<a class="doc" href="{CATALOGO_PDF}" target="_blank" rel="noopener"><span class="doc-ic">{ico2("doc", 22)}</span><span><b>Catálogo de produtos 2026 (versão web)</b><small>PDF compactado</small></span>{ico("baixar")}</a>
<a class="doc" href="{ISO_URL}" target="_blank" rel="noopener"><span class="doc-ic">{ico("escudo")}</span><span><b>Certificado ISO 9001</b><small>Sistema de gestão da qualidade</small></span>{ico2("seta", 18)}</a>
</div></div></section>
<section class="sec sec-cinza"><div class="wrap"><div class="sec-cab"><div><p class="olho">INMETRO</p><h2>Certificados por produto</h2></div>
<div class="campo-busca">{ico('busca')}<label for="dc-q" class="sr">Buscar certificado por código ou nome</label><input id="dc-q" type="search" placeholder="Código, nome ou nº do certificado"></div></div>
<div class="dcs" id="dcs">{linhas_c}</div><p class="cat-vazio" id="dc-vazio" hidden>Nenhum certificado encontrado.</p></div></section>'''
    add(page(DOC_URL, 'Central de documentos | Catálogo e certificados INMETRO | ILUMI', f'Baixe o catálogo ILUMI 2026, os certificados INMETRO de {ncert} produtos, o certificado ISO 9001 e materiais para obra e PDV.',
             body, 'produtos', [crumbs([('Início', ''), ('Central de documentos', DOC_URL)])]), '0.6')

def comparar():
    R = '../'
    body = f'''{topo(R, [('Início', ''), ('Comparar produtos', CMP_URL)], 'Ferramentas', 'Comparar produtos', 'Escolha até 4 produtos pelo botão “Comparar” nos cards ou na página do produto e veja as especificações lado a lado.')}
<section class="sec"><div class="wrap"><div class="cmp-add"><div class="campo-busca">{ico('busca')}<label for="cmp-q" class="sr">Adicionar produto pelo código ou nome</label><input id="cmp-q" data-sugere="cmp" placeholder="Adicionar produto pelo código ou nome" autocomplete="off" role="combobox" aria-expanded="false" aria-autocomplete="list"></div></div>
<div id="cmp-tab" class="cmp-tab" aria-live="polite"><p class="nota">Nenhum produto selecionado ainda. Use o campo acima ou o botão “Comparar” no catálogo.</p></div></div></section>'''
    add(page(CMP_URL, 'Comparar produtos ILUMI', 'Compare até 4 produtos ILUMI lado a lado: corrente, tensão, linha, cor, certificação e dados de embalagem.', body, 'produtos', robots='noindex,follow'), '0.3')

def norm_txt(s):
    return unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()

# ======================= DADOS PARA O NAVEGADOR =======================
def gerar_dados():
    """catalogo.json (um item por modelo, com facetas reais), busca.json (um item por código),
    busca-texto.json (texto oficial para busca) e fichas.json (comparador)."""
    cat = []
    for g in GRUPOS:
        rep = next((x for x in g if x['img']), g[0])
        cat.append({'u': rep['url'], 'n': nome_base(rep), 'c': rep['c'], 'i': img_url(rep, 500).replace('@@R@@', ''),
                    'l': rep['l'], 'f': rep['f'], 'k': rep['k'], 'a': rep['amp'], 't': rep['volt'], 'z': 1 if rep['cert'] else 0,
                    's': specs_curtas(rep)[:3], 'o': PRODS.index(rep),
                    'v': [[x['c'], x['cor'], x['url'], HEX.get(x['cor'], '#ccc')] for x in g] if len(g) > 1 else [],
                    'cs': [x['cor'] for x in g if x['cor']]})
    cat.sort(key=lambda x: x['o'])
    json.dump(cat, open(OUT + '/assets/catalogo.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    busca = [{'c': p['c'], 'n': p['nome'], 'u': p['url'], 'i': img_url(p, 120).replace('@@R@@', ''), 'l': p['l'], 'k': p['k'], 'f': p['f']} for p in PRODS]
    json.dump(busca, open(OUT + '/assets/busca.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    texto = {p['c']: norm_txt(' '.join([p['d'], ' '.join(x for x in p['ca'] if not re.search(r'c[oó]digo de barras|ean', x, re.I)), p['a'], p['cor'], p['amp'], p['volt'], p['polo']])) for p in PRODS}
    json.dump(texto, open(OUT + '/assets/busca-texto.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    fichas = {}
    for p in PRODS:
        rows = [('Linha', p['l']), ('Categoria', p['f']), ('Tipo', p['k']), ('Cor', p['cor']), ('Corrente', p['amp']), ('Tensão', p['volt']), ('Configuração', p['polo']),
                ('Certificação', ('INMETRO' + (' · Nº ' + p['cert']['num'] if p['cert'].get('num') else '')) if p['cert'] else (p['cert_obs'] or '')),
                ('Unidade de venda', p['u']), ('NCM', p['ncm'])] + p['ficha']
        fichas[p['c']] = {'n': p['nome'], 'u': p['url'], 'i': img_url(p, 400).replace('@@R@@', ''), 'r': [[a, b] for a, b in rows]}
    json.dump(fichas, open(OUT + '/assets/fichas.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
