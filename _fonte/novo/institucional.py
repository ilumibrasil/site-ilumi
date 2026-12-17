# ======================= CONTEÚDO MIGRADO DO SITE ANTIGO =======================
# Blog, páginas institucionais, formulários, PDV, prêmios, cookies e redirecionamentos.
# Executado por gen.py depois de paginas.py (usa page(), topo(), E(), ico() etc.).
import json as _json, html as _html
ANT = _json.load(open(os.path.join(BASE, 'antigo.json'), encoding='utf-8'))
POSTS = [p for p in ANT['posts'] if p['tema'] != 'E-books']
POSTS_FORA = {p['antigo'] for p in ANT['posts'] if p['tema'] == 'E-books'}   # e-books antigos retirados: o endereço leva ao blog
TEMAS = ['Dicas', 'Notícias', 'Eventos', 'Prêmios', 'Decoração']
TEMA_DESC = {'Dicas': 'Instalação elétrica, produtos e escolhas certas', 'Notícias': 'Novidades da ILUMI', 'Eventos': 'Feiras, convenções e ações',
             'Prêmios': 'Reconhecimentos do mercado', 'Decoração': 'Ideias de iluminação e ambientes', 'E-books': 'Materiais para download'}
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
def data_br(d):
    try: a, m, dd = d.split('-'); return f'{int(dd)} de {MESES[int(m) - 1]} de {a}'
    except Exception: return ''

# arquivos que antes ficavam no WordPress e agora vão junto com o site, no mesmo endereço
ARQ_WP = {'wp-content/uploads/2026/09/CATALOGO-DE-PRODUTOS-2026-2_compressed-1-1.pdf': 'CATALOGO-DE-PRODUTOS-2026-2_compressed-1-1.pdf',
          'wp-content/uploads/pdf/ISOTUV.091794200.4239.23MainPT.pdf': 'certificado-iso-9001-ilumi.pdf'}
CATALOGO_PDF = BASE_URL + 'wp-content/uploads/2026/09/CATALOGO-DE-PRODUTOS-2026-2_compressed-1-1.pdf'
ISO_PDF = BASE_URL + 'wp-content/uploads/pdf/ISOTUV.091794200.4239.23MainPT.pdf'
ISO_URL = BASE_URL + 'qualidade/'
TRABALHE = BASE_URL + 'trabalhe-conosco/'
IMG_RELATORIO = 'assets/blog/reletorio-de-transparencia-2025-3239f8.jpg'
CANAL_ETICA_TEL, CANAL_ETICA_SITE = '0800 800 1120', 'https://www.contatoseguro.com.br/ilumi'
PROJETOS = [('Escola de Atletismo & Parkour', 'Lei de Incentivo PIE · Leme/SP', 'Atende 123 crianças e adolescentes nas escolas Altimira Pinke e Orlando Leme, com acompanhamento de psicólogos e dentistas. A fase 4 prevê até 200 vagas.', 'asqwqqq-bbbfd4'),
            ('Pequenos Grandes Leitores', 'PROAC · 5ª edição', 'Biblioteca infantil com 400 livros, brinquedos, jogos e móveis para estimular a leitura de crianças de até 8 anos.', 'wwwww-8ee0a8'),
            ('Seven Spheres', 'Lei de Incentivo ao Esporte · Ano 2', 'Jiu-jitsu e futebol de salão para jovens em situação de vulnerabilidade social, com ensino de valores e ética.', 'sssss-eea4f8'),
            ('Terapia de Vidas Passadas', 'Lei do Audiovisual', 'Filme sobre três irmãs que, em sessões de terapia de vidas passadas, buscam respostas para os problemas do presente.', 'ewewwew-242755'),
            ('Casa do Vovô', 'Fundo Municipal do Idoso · Ribeirão Preto/SP', 'Acolhimento institucional de idosos com 60 anos ou mais que não podem permanecer com a família.', 'ffffff-5a1e7d'),
            ('Projeto Cuidar – Hospital de Amor', 'Fundo da Criança e do Adolescente · Barretos/SP', 'Prevenção, tratamento e pesquisa do câncer infantojuvenil.', 'ddddd-46fdf5'),
            ('Orquestra Jovem Alvorada', 'Fundo da Criança e do Adolescente', 'Instrumentos e formação musical para jovens.', 'xxx4-4e60d9')]

def post_url(p): return f'blog/{p["slug"]}/'
def capa_post(R, p):
    return f'<img src="{R}{p["capa"]}" alt="" loading="lazy" decoding="async">' if p.get('capa') else f'<span class="post-sem">{E(p["tema"])}</span>'
def post_card(R, p, grande=False):
    return (f'<a class="pc{" pc-g" if grande else ""} rv" href="{R}{post_url(p)}" data-tema="{E(p["tema"])}"><span class="pc-img">{capa_post(R, p)}</span>'
            f'<span class="pc-t"><small><b>{E(p["tema"])}</b> · {E(data_br(p["data"]))}</small><b class="pc-h">{E(p["titulo"])}</b>' +
            (f'<span class="pc-r">{E(p["resumo"])}</span>' if grande and p["resumo"] else '') + '</span></a>')

def prosa(R, h):
    """HTML limpo do site antigo: imagens locais e links antigos trocados pelos endereços novos."""
    h = h.replace('@@R@@', R)
    def txt(m):   # endereço do site antigo escrito como texto: vira link para a página nova
        novo = rota_nova(m.group(0))
        return m.group(0) if novo is None else f'<a data-novo="1" href="@@NOVO@@{novo}">www.ilumi.com.br/{novo}</a>'
    h = re.sub(r'(?<![="/>])https?://(?:www\.)?ilumi\.com\.br/[^\s<"]*', txt, h)
    def lk(m):
        u = _html.unescape(m.group(1)); novo = rota_nova(u)
        return f'href="{R}{novo}"' if novo is not None else f'href="{E(u)}" target="_blank" rel="noopener"'
    h = re.sub(r'href="([^"@]+)"', lk, h)
    return h.replace(' data-novo="1" href="@@NOVO@@', ' href="' + R)

# ---------- redirecionamentos: endereço antigo -> endereço novo ----------
MAPA_PAG = {'': '', 'produtos': 'produtos/', 'blogposts': 'blog/', 'quem-somos': 'sobre/', 'tami': 'sobre/', 'lugar': 'contato/', 'sac': 'contato/',
            'certificados': DOC_URL, 'certificados-atualizado': DOC_URL, 'producao-da-ilumi-iso': 'qualidade/', 'politica-da-qualidade': 'politica-da-qualidade/',
            'projetos-2': 'esg/', 'linha-materiais-pdv': DOC_URL, 'politica-de-privacidade-2': 'politica-de-privacidade/',
            'canal-de-etica': 'canal-de-etica/', 'politica-de-cookies': 'politica-de-cookies/', 'relatorio-de-transparencia': 'relatorio-de-transparencia/',
            'trabalhe-conosco': 'trabalhe-conosco/', 'representantes': 'representantes/', 'como-calcular-a-amperagem': CALC_URL,
            'calculadora-de-tomadas-e-interruptores': CALC_TOM_URL, 'pesquisa': 'produtos/'}
def _cat(nome):
    c = next((c for c in CATS if slug(c) == nome), None)
    return CAT_URL[c] if c else 'produtos/'
def _lin(nome):
    l = next((l for l in LINHAS if slug(l) == nome), None)
    return LIN_URL[l] if l else 'linhas/'
def _cat(nome, _c=_cat):   # categoria que virou linha de produto: manda para a página da linha
    c = next((c for c in CATS if slug(c) == nome), None)
    l = LINHA_POR_CAT.get(c) if c else None
    return LIN_URL[l] if l and l in LIN_URL else _c(nome)
MAPA_PROD = {'linha-lev': _lin('lev'), 'linha-safira': _lin('safira'), 'linha-stylus': _lin('stylus'), 'linha-slim': _lin('slim'), 'vivaz': _lin('vivaz'),
             'linha-vivaz': _lin('vivaz'), 'linha-sobrepor': _lin('sobrepor'), 'i9-inove': _lin('i9'), 'i9': _lin('i9'), 'monobloco': 'linhas/#monobloco',
             'linha-pratika': _cat('interruptores-e-tomadas'), 'tomadas-e-interruptores': _cat('interruptores-e-tomadas'), 'black': _cat('interruptores-e-tomadas'),
             'linha-canaletas': _cat('canaletas-e-conexoes'), 'linha-de-canaletas': _cat('canaletas-e-conexoes'), 'linha-caixas-e-quadros': _cat('quadros-e-caixas'),
             'caixas-e-quadros-de-luz': _cat('quadros-e-caixas'), 'linha-telefonia': _cat('interruptores-e-tomadas'), 'telefonia': _cat('interruptores-e-tomadas'),
             'linha-eletronica': _cat('sensores-e-reles'), 'linha-iluminacao': _cat('iluminacao-e-soquetes'), 'iluminacao': _cat('iluminacao-e-soquetes'),
             'linha-flex': _cat('extensoes-e-filtros'), 'flex': _cat('extensoes-e-filtros'), 'linha-pinos-e-adaptadores': _cat('plugues-e-adaptadores'),
             'pinos': _cat('plugues-e-adaptadores'), 'linha-de-sobrepor': _lin('sobrepor')}
POST_ANT = {p['antigo']: post_url(p) for p in POSTS}
ANOS = {u.rstrip('/').split('/')[-1] for u in ANT['sitemaps'].get('post', [])} - set(POST_ANT) - {'como-calcular-a-amperagem', 'calculadora-de-tomadas-e-interruptores'}
_por_cod = {}
for _p in PRODS: _por_cod.setdefault(_p['c'].upper().lstrip('0'), _p)
PROD_ANT = {}
for o in ANT['prods']:
    alvo = _por_cod.get(o['sku'].upper().lstrip('0')) if o['sku'] else None
    if not alvo and o['sku']:   # código antigo sem sufixo de cor/embalagem: procura o mais parecido
        alvo = next((p for p in PRODS if p['c'].upper().lstrip('0').startswith(o['sku'].upper().lstrip('0'))), None)
    PROD_ANT[o['antigo']] = alvo['url'] if alvo else None

def rota_nova(u):
    """Para um endereço do site antigo, devolve o caminho novo (relativo à raiz) ou None se não for do site."""
    m = re.match(r'https?://(?:www\.)?ilumi\.com\.br/?(.*)$', u.strip())
    if not m: return None
    p = m.group(1).split('#')[0].split('?')[0].strip('/')
    if p in ARQ_WP: return p
    if p.startswith('wp-content/'): return None
    partes = p.split('/')
    if p in MAPA_PAG: return MAPA_PAG[p]
    if partes[0] == 'produtos' and len(partes) >= 2: return MAPA_PROD.get(partes[1], 'produtos/')
    if partes[0] == 'categoria-produto': return MAPA_PROD.get(partes[-1], 'produtos/')
    if partes[0] == 'produto' and len(partes) == 2: return PROD_ANT.get(partes[1]) or 'produtos/'
    if partes[0] in ('portfolio-items', 'portfolio_category'): return DOC_URL
    if partes[0] == 'representantes': return 'representantes/'
    if partes[0] in ('category', 'tag'): return 'blog/'
    if len(partes) == 1 and partes[0] in POST_ANT: return POST_ANT[partes[0]]
    if len(partes) == 1 and partes[0] in POSTS_FORA: return 'blog/'
    if len(partes) == 1 and partes[0] in ANOS: return 'sobre/#historia'
    return None

# ======================= BLOG =======================
def blog():
    R = '../'
    chips = ''.join(f'<button type="button" class="aba" data-tema="{E(t)}">{E(t)} <small>{sum(1 for p in POSTS if p["tema"] == t)}</small></button>' for t in TEMAS)
    dest = POSTS[0]
    cards = ''.join(post_card(R, p) for p in POSTS[1:])
    body = f'''{topo(R, [('Início', ''), ('Blog', 'blog/')], 'Conteúdos', 'Blog ILUMI', 'Dicas de instalação elétrica, como escolher o produto certo, novidades, eventos e prêmios da ILUMI.')}
<nav class="abas" aria-label="Temas do blog"><div class="wrap"><div class="abas-t" id="blog-temas"><button type="button" class="aba" data-tema="" aria-current="page">Todos <small>{len(POSTS)}</small></button>{chips}</div></div></nav>
<section class="sec"><div class="wrap"><div class="blog-dest">{post_card(R, dest, True)}</div>
<div class="pcs" id="blog-lista">{cards}</div><p class="blog-vazio" hidden>Nenhum post neste tema.</p></div></section>
<section class="sec sec-cinza"><div class="wrap"><div class="sec-cab"><div><p class="olho">Ferramentas</p><h2>Mais conteúdos</h2></div></div><div class="tiles">
<a class="tile" href="{R}{CALC_URL}"><span class="tile-ic">{ico2('calc', 24)}</span><b>Calculadora de amperagem</b><small>Tomada de 10 A ou de 20 A?</small></a>
<a class="tile" href="{R}{CALC_TOM_URL}"><span class="tile-ic">{ico2('calc', 24)}</span><b>Calculadora de tomadas e interruptores</b><small>Quantidade mínima por cômodo</small></a>
<a class="tile" href="{R}{DOC_URL}"><span class="tile-ic">{ico2('doc', 24)}</span><b>Central de documentos</b><small>Catálogo, certificados e manuais</small></a></div></div></section>
<section class="sec"><div class="wrap">{news_form()}</div></section>'''
    add(page('blog/', 'Blog ILUMI | Dicas de instalação elétrica, novidades e eventos', 'Dicas de instalação elétrica, tomadas, extensões, filtros de linha e iluminação, além de novidades, eventos e prêmios da ILUMI.',
             body, 'blog', [crumbs([('Início', ''), ('Blog', 'blog/')])]), '0.6')
    for i, p in enumerate(POSTS): post(p)

def post(p):
    R = '../../'
    rel = [x for x in POSTS if x['tema'] == p['tema'] and x is not p][:3]
    if len(rel) < 3: rel += [x for x in POSTS if x is not p and x not in rel][:3 - len(rel)]
    corpo = prosa(R, p['html'])
    tem_capa_no_texto = p.get('capa') and p['capa'] in p['html']
    cap = '' if tem_capa_no_texto or not p.get('capa') else f'<figure class="art-capa"><img src="{R}{p["capa"]}" alt="" decoding="async"></figure>'
    url = SITE + '/' + post_url(p)
    body = f'''<article class="art"><div class="wrap art-w">
<header class="art-cab">{migalha([('Início', ''), ('Blog', 'blog/'), (p['titulo'], post_url(p))], R)}
<p class="olho">{E(p['tema'])}</p><h1>{E(p['titulo'])}</h1><p class="art-meta"><time datetime="{p['data']}">{data_br(p['data'])}</time>{f" · {max(1, round(p['palavras'] / 200))} min de leitura" if p['palavras'] > 120 else ''}</p></header>
{cap}<div class="prosa">{corpo}</div>
<footer class="art-pe"><span>Compartilhe</span><a class="ico-btn" href="https://wa.me/?text={E(p['titulo'])}%20{E(url)}" target="_blank" rel="noopener" aria-label="Compartilhar no WhatsApp">{ico('zap', 20)}</a>
<a class="ico-btn" href="https://www.linkedin.com/sharing/share-offsite/?url={E(url)}" target="_blank" rel="noopener" aria-label="Compartilhar no LinkedIn">in</a>
<a class="ico-btn" href="https://www.facebook.com/sharer/sharer.php?u={E(url)}" target="_blank" rel="noopener" aria-label="Compartilhar no Facebook">{marca('facebook', 18)}</a></footer>
</div></article>
<section class="sec sec-cinza"><div class="wrap"><div class="sec-cab"><div><p class="olho">Continue lendo</p><h2>Mais do blog</h2></div><a class="lnk" href="{R}blog/">Ver todos {ico2('seta', 16)}</a></div><div class="pcs">{''.join(post_card(R, x) for x in rel)}</div></div></section>'''
    ld = [crumbs([('Início', ''), ('Blog', 'blog/'), (p['titulo'], post_url(p))]),
          {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['titulo'], "datePublished": p['data'], "dateModified": p['data'],
           "image": [SITE + '/' + p['capa']] if p.get('capa') else [], "author": {"@type": "Organization", "name": "ILUMI"},
           "publisher": {"@type": "Organization", "name": "ILUMI", "logo": {"@type": "ImageObject", "url": SITE + '/assets/logo-ilumi.png'}},
           "mainEntityOfPage": url, "description": p['resumo']}]
    add(page(post_url(p), f'{p["titulo"]} | Blog ILUMI', (p['resumo'] or p['titulo'])[:158], body, 'blog', ld,
             og_img=SITE + '/' + p['capa'] if p.get('capa') else ''), '0.4')

# ======================= PÁGINAS DE TEXTO =======================
def pagina_texto(path, crumb, olho, titulo, lead, conteudo, desc, extra_antes='', prio='0.3'):
    R = '../' * path.count('/')
    body = f'''{topo(R, [('Início', ''), (crumb, path)], olho, titulo, lead)}
{extra_antes}<section class="sec"><div class="wrap"><div class="prosa prosa-doc">{conteudo}</div></div></section>'''
    add(page(path, f'{titulo} | ILUMI', desc, body, '', [crumbs([('Início', ''), (crumb, path)])]), prio)

def limpa_titulos(h):   # títulos em negrito/caixa alta do WordPress
    h = re.sub(r'<h([234])><strong>(.*?)</strong></h\1>', r'<h\1>\2</h\1>', h)
    return re.sub(r'<h([234])>([^<]{4,})</h\1>', lambda m: f'<h{m.group(1)}>{m.group(2).capitalize() if m.group(2).isupper() else m.group(2)}</h{m.group(1)}>', h)

def institucionais():
    R = '../'
    # Política de privacidade e de cookies (texto integral do site antigo)
    pagina_texto('politica-de-privacidade/', 'Política de privacidade', 'LGPD', 'Política de privacidade', 'Como a ILUMI trata os dados pessoais de quem usa o site.',
                 prosa(R, limpa_titulos(ANT['inst']['politica-de-privacidade-2'])), 'Aviso de privacidade da ILUMI: quais dados pessoais tratamos, para que, com quem compartilhamos e como exercer seus direitos.')
    pagina_texto('politica-de-cookies/', 'Política de cookies', 'LGPD', 'Política de cookies', 'Quais cookies o site usa e como gerenciar suas preferências.',
                 prosa(R, limpa_titulos(re.sub(r'^\s*<h2>(<strong>)?POLÍTICA DE COOKIES(</strong>)?</h2>', '', ANT['inst']['politica-de-cookies']))) +
                 '<p><button type="button" class="btn btn-sec" data-cookies-abrir>Gerenciar cookies</button></p>', 'Política de cookies do site da ILUMI e como gerenciar suas preferências.')
    # Relatório de transparência
    rel = re.sub(r'<img [^>]*>', '', ANT['inst']['relatorio-de-transparencia'])
    pagina_texto('relatorio-de-transparencia/', 'Relatório de transparência', 'Social', 'Relatório de transparência e igualdade salarial',
                 'Lei nº 14.611/2023: transparência salarial e de critérios remuneratórios entre mulheres e homens.',
                 prosa(R, rel) + f'<figure><img src="{R}{IMG_RELATORIO}" alt="Relatório de transparência e igualdade salarial da ILUMI, 2º semestre de 2025" loading="lazy" decoding="async"></figure>',
                 'Relatório de Transparência e Igualdade Salarial de Mulheres e Homens da ILUMI, conforme a Lei nº 14.611/2023.', prio='0.4')
    # Canal de ética
    body = f'''{topo(R, [('Início', ''), ('Canal de ética', 'canal-de-etica/')], 'Governança', 'Canal de ética', 'Fazer o certo é o certo a ser feito. Relate qualquer conduta irregular no ambiente de trabalho, como assédio, fraude ou bullying.')}
<section class="sec"><div class="wrap"><div class="sec-cab"><div><p class="olho">Canal de denúncias</p><h2>3 formas de fazer uma denúncia</h2></div></div><div class="tiles tiles-3">
<a class="tile" href="{CANAL_ETICA_SITE}" target="_blank" rel="noopener"><span class="tile-ic">{ico2('doc', 24)}</span><b>Pelo site</b><small>Deixe seu relato, edite e acompanhe o andamento em contatoseguro.com.br/ilumi</small></a>
<a class="tile" href="{CANAL_ETICA_SITE}" target="_blank" rel="noopener"><span class="tile-ic">{ico('pessoa')}</span><b>Pelo aplicativo</b><small>Baixe o app Contato Seguro e tenha a plataforma no celular</small></a>
<a class="tile" href="tel:08008001120"><span class="tile-ic">{ico('fone')}</span><b>{CANAL_ETICA_TEL}</b><small>Ligue gratuitamente e registre o ocorrido</small></a></div></div></section>
<section class="faixa-verde"><div class="wrap faixa-w"><div><h2>Se identificar algum comportamento errado, não feche os olhos.</h2><p>Sua identidade não será revelada. O anonimato e o sigilo das informações são garantidos, e você estará protegido contra qualquer retaliação.</p></div>
<div class="faixa-acoes"><a class="btn btn-esc" href="{CANAL_ETICA_SITE}" target="_blank" rel="noopener">Fazer uma denúncia</a></div></div></section>'''
    add(page('canal-de-etica/', 'Canal de ética | ILUMI', 'Canal de ética e denúncias da ILUMI: relate condutas irregulares com sigilo e anonimato pelo site, aplicativo ou 0800 800 1120.',
             body, 'esg', [crumbs([('Início', ''), ('Canal de ética', 'canal-de-etica/')])]), '0.4')
    # Qualidade (ISO 9001 + política da qualidade)
    body = f'''{topo(R, [('Início', ''), ('Qualidade', 'qualidade/')], 'Qualidade', 'Qualidade certificada ISO 9001', 'Desde dezembro de 2023 a ILUMI tem a qualidade de seus processos atestada pelo certificado ISO 9001:2015.')}
<section class="sec"><div class="wrap inst"><div class="inst-t"><p class="olho">ISO 9001:2015</p><h2>O que a certificação garante</h2>
<p>A ISO 9001 é um padrão internacional que estabelece os requisitos para um sistema de gestão da qualidade eficaz. É definida pela International Organization for Standardization (ISO) e reconhecida em todo o mundo como referência para garantir a qualidade de produtos e serviços.</p>
<a class="btn btn-pri" href="{ISO_PDF}" target="_blank" rel="noopener">{ico('baixar')}Baixar certificado (PDF)</a></div>
<div class="inst-f inst-doc"><img src="{R}assets/blog/iso-tuv-09-1794200-4239-23-main-en-724x1024-1-eab350.jpg" alt="Certificado ISO 9001:2015 da ILUMI emitido pela TÜV" loading="lazy" decoding="async"></div></div></section>
<section class="sec sec-cinza"><div class="wrap"><div class="sec-cab"><div><p class="olho">Compromisso</p><h2>Política da qualidade</h2></div></div><div class="vals">
<div class="val"><b>Clientes</b><p>Proporcionar a satisfação dos clientes pela qualidade dos nossos produtos.</p></div>
<div class="val"><b>Pessoas e processos</b><p>Desenvolver colaboradores e processos para aprimorar a eficácia da gestão.</p></div>
<div class="val"><b>Compromissos</b><p>Honrar compromissos assumidos com clientes, fornecedores, legais e estatutários.</p></div></div>
<p style="margin-top:20px"><a class="lnk" href="{R}politica-da-qualidade/">Ver a política da qualidade completa {ico2("seta", 16)}</a></p></div></section>'''
    add(page('qualidade/', 'Qualidade ISO 9001 e política da qualidade | ILUMI', 'A ILUMI tem a qualidade de seus processos certificada pela ISO 9001:2015 desde dezembro de 2023. Baixe o certificado e conheça a política da qualidade.',
             body, 'sobre', [crumbs([('Início', ''), ('Qualidade', 'qualidade/')])]), '0.5')
    # Política da qualidade (texto oficial do quadro da ILUMI, mesma estética)
    body = f'''{topo(R, [('Início', ''), ('Qualidade', 'qualidade/'), ('Política da qualidade', 'politica-da-qualidade/')], '', 'Política da qualidade', 'O compromisso da ILUMI com clientes, colaboradores, fornecedores e demais partes interessadas.')}
<section class="pq"><div class="wrap pq-w"><div>
<h2>Política da <span>qualidade</span></h2>
<p class="pq-intro">A ILUMI, em compromisso com suas partes interessadas, tem como política:</p>
<ul><li>Proporcionar a satisfação dos clientes pela qualidade dos nossos produtos;</li>
<li>Desenvolver colaboradores e processos para aprimorar a eficácia da gestão;</li>
<li>Honrar compromissos assumidos com clientes, fornecedores, legais e estatutários.</li></ul>
<p class="pq-per">Você sabe <span>qual é a sua responsabilidade</span> sobre isso?</p></div>
<div class="pq-sel"><img src="{R}assets/blog/iso-tuv-09-1794200-4239-23-main-en-724x1024-1-eab350.jpg" alt="Certificado ISO 9001:2015 da ILUMI emitido pela TÜV" loading="lazy" decoding="async">
<p>Sistema de gestão da qualidade certificado ISO 9001:2015.</p><a class="btn btn-esc" href="{R}qualidade/">Conheça a certificação</a></div></div></section>'''
    add(page('politica-da-qualidade/', 'Política da qualidade | ILUMI', 'Política da qualidade da ILUMI: satisfação dos clientes pela qualidade dos produtos, desenvolvimento de colaboradores e processos e compromissos com clientes, fornecedores, legais e estatutários.',
             body, 'sobre', [crumbs([('Início', ''), ('Qualidade', 'qualidade/'), ('Política da qualidade', 'politica-da-qualidade/')])]), '0.5')
    # Materiais de PDV: retirado do site (pedido do Marketing); endereços antigos de PDV levam à Central de documentos

# ======================= FORMULÁRIOS =======================
REGIOES = ['Sul', 'Sudeste', 'Centro-Oeste', 'Norte', 'Nordeste', 'Alimentar', 'Engenharia']
MOTIVO_COM = ['Quero orçamento com representante', 'Faça seu pedido', 'Quero ser um representante ILUMI', 'Quero ser um fornecedor', 'Onde encontrar produtos ILUMI no Brasil', 'Solicitação de boleto']
MOTIVO_SAC = ['Devolução', 'Troca', 'Reembolso', 'Reclamação', 'Elogio', 'Outros']
AREAS = ['Administração', 'Almoxarifado', 'Compras', 'Controladoria', 'Departamento Pessoal', 'Engenharia', 'Expedição', 'Financeiro', 'Frota (Motorista/Ajudante)', 'Jurídico',
         'Logística', 'Manutenção', 'Marketing', 'Meio Ambiente', 'P&D', 'PCP', 'Produção', 'Qualidade', 'Recursos Humanos', 'Segurança do Trabalho', 'Serviços Gerais', 'Telemarketing', 'TI', 'Vendas']
UFS = 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split()

def campo(nome, rot, tipo='text', req=True, extra='', ac='', larg=''):
    return (f'<label class="campo{" " + larg if larg else ""}"><span>{rot}{" *" if req else ""}</span><input name="{nome}" type="{tipo}"{" required" if req else ""}'
            f'{f" autocomplete={chr(34)}{ac}{chr(34)}" if ac else ""}{extra}></label>')
def sel(nome, rot, ops, req=True, larg=''):
    return (f'<label class="campo{" " + larg if larg else ""}"><span>{rot}{" *" if req else ""}</span><select name="{nome}"{" required" if req else ""}><option value="">Selecione</option>'
            + ''.join(f'<option>{E(o)}</option>' for o in ops) + '</select></label>')
def area(nome, rot, req=False):
    return f'<label class="campo campo-l"><span>{rot}{" *" if req else ""}</span><textarea name="{nome}" rows="5"{" required" if req else ""}></textarea></label>'
def arquivo(nome, rot, aceita, req=True, mult=False):
    return (f'<label class="campo campo-l campo-arq"><span>{rot}{" *" if req else ""}</span><input name="{nome}" type="file" accept="{aceita}"{" required" if req else ""}{" multiple" if mult else ""}>'
            f'<small>Até 10 MB.</small></label>')
def pessoa():
    return ('<fieldset class="campo campo-l"><legend>Você é *</legend><label class="op"><input type="radio" name="Tipo de pessoa" value="Pessoa física" required>Pessoa física</label>'
            '<label class="op"><input type="radio" name="Tipo de pessoa" value="Pessoa jurídica">Pessoa jurídica</label></fieldset>')
def form(id_, destino, assunto, campos, botao, R):
    return (f'<form class="form" id="{id_}" method="post" enctype="multipart/form-data" data-form="{destino}" action="#">'
            f'<input type="hidden" name="_subject" value="{E(assunto)}"><input type="hidden" name="_template" value="table">'
            f'<input type="hidden" name="_next" value="{SITE}/obrigado/"><input type="text" name="_honey" class="sr" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:0;width:1px;height:1px;opacity:0;pointer-events:none">'
            f'<div class="form-g">{campos}</div>'
            f'<label class="aceite"><input type="checkbox" required>Li e aceito a <a href="{R}politica-de-privacidade/" target="_blank">Política de privacidade</a>. Meus dados serão usados só para responder a esta solicitação.</label>'
            f'<button class="btn btn-pri">{botao}</button><p class="form-msg" role="status"></p></form>')

def form_comercial(R):
    c = (campo('Nome', 'Nome completo', ac='name') + campo('Empresa', 'Empresa', req=False, ac='organization') + campo('E-mail', 'E-mail', 'email', ac='email')
         + campo('Celular', 'Celular / WhatsApp', 'tel', ac='tel') + campo('CPF/CNPJ', 'CPF ou CNPJ', extra=' inputmode="numeric"') + sel('Estado', 'Estado', UFS)
         + sel('Motivo do contato', 'Qual o motivo do contato?', MOTIVO_COM) + sel('Região de atuação', 'Região / canal', REGIOES, req=False)
         + area('Mensagem', 'Conte o que você precisa (produtos, quantidades, cidade)', True))
    return form('form-comercial', 'comercial', 'Site ILUMI – Comercial / Orçamento', c, 'Enviar solicitação', R)
def form_sac(R):
    c = (campo('Nome', 'Nome completo', ac='name') + campo('E-mail', 'E-mail', 'email', ac='email') + campo('Celular', 'Celular / WhatsApp', 'tel', ac='tel')
         + campo('CPF/CNPJ', 'CPF ou CNPJ', extra=' inputmode="numeric"') + pessoa() + sel('Motivo', 'Qual o motivo do contato?', MOTIVO_SAC)
         + campo('Produto e quantidade', 'Produto (código ou nome) e quantidade', larg='campo-l', req=False)
         + campo('Número da nota fiscal', 'Número da nota fiscal', req=False) + campo('Onde comprou', 'Onde comprou (loja e cidade)', req=False)
         + campo('Endereço', 'Endereço completo', larg='campo-l', ac='street-address') + campo('Cidade', 'Cidade', ac='address-level2') + sel('Estado', 'Estado', UFS)
         + campo('CEP', 'CEP', ac='postal-code', extra=' inputmode="numeric"')
         + ('<fieldset class="campo"><legend>Deseja a troca do produto?</legend><label class="op"><input type="radio" name="Deseja troca" value="Sim">Sim</label>'
            '<label class="op"><input type="radio" name="Deseja troca" value="Não">Não</label></fieldset>')
         + area('Mensagem', 'Descreva o ocorrido', True)
         + arquivo('attachment', 'Nota fiscal (PDF ou foto)', '.pdf,image/*', req=False) + arquivo('attachment2', 'Foto ou vídeo do produto', 'image/*,video/*', req=False))
    return form('form-sac', 'sac', 'Site ILUMI – SAC (troca, devolução, reclamação)', c, 'Enviar para o SAC', R)
def form_rh(R):
    c = (campo('Nome', 'Nome completo', ac='name') + campo('Telefone', 'Telefone / WhatsApp', 'tel', ac='tel') + campo('E-mail', 'E-mail', 'email', ac='email')
         + campo('Cidade', 'Cidade onde mora', ac='address-level2') + sel('Área de atuação', 'Área de interesse', AREAS)
         + area('Mensagem', 'Conte um pouco sobre você e sua experiência') + arquivo('attachment', 'Currículo (PDF)', '.pdf,application/pdf'))
    return form('form-rh', 'rh', 'Site ILUMI – Trabalhe conosco', c, 'Enviar currículo', R)

def contato():
    R = '../'
    body = f'''{topo(R, [('Início', ''), ('Fale conosco', 'contato/')], 'Fale conosco', 'Fale com a ILUMI', 'Orçamentos e pedidos, SAC (trocas, devoluções, reclamações e elogios) e currículos. Responderemos pelo e-mail ou telefone informado.')}
<section class="sec"><div class="wrap fc">
<div class="fc-form"><div class="seg" role="tablist" aria-label="Tipo de contato">
<button type="button" role="tab" class="seg-b" aria-selected="true" aria-controls="p-com" id="t-com">Comercial e orçamentos</button>
<button type="button" role="tab" class="seg-b" aria-selected="false" aria-controls="p-sac" id="t-sac">SAC</button>
<button type="button" role="tab" class="seg-b" aria-selected="false" aria-controls="p-rh" id="t-rh">Trabalhe conosco</button></div>
<div role="tabpanel" id="p-com" aria-labelledby="t-com"><p class="fc-intro">Pedidos, orçamentos, boletos, ser representante ou fornecedor. Encaminhamos para o representante da sua região.</p>{form_comercial(R)}</div>
<div role="tabpanel" id="p-sac" aria-labelledby="t-sac" hidden><p class="fc-intro">Troca, devolução, reembolso, reclamação ou elogio. Tenha em mãos a nota fiscal e, se possível, fotos do produto.</p>{form_sac(R)}</div>
<div role="tabpanel" id="p-rh" aria-labelledby="t-rh" hidden><p class="fc-intro">Envie seu currículo para o banco de talentos da ILUMI.</p>{form_rh(R)}</div></div>
<aside class="fc-lado">
<a class="tile" href="{TEL_LINK}"><span class="tile-ic">{ico('fone')}</span><b>{TEL}</b><small>Segunda a sexta, horário comercial</small></a>
<a class="tile" href="{RASTREIO}" target="_blank" rel="noopener"><span class="tile-ic">{ico('caminhao')}</span><b>Rastrear pedido</b><small>Acompanhe a entrega da sua compra</small></a>
<a class="tile" href="{R}representantes/"><span class="tile-ic">{ico2('mapa', 24)}</span><b>Representantes</b><small>Encontre quem atende a sua região</small></a>
<a class="tile" href="{R}canal-de-etica/"><span class="tile-ic">{ico('escudo')}</span><b>Canal de ética</b><small>Denúncias com sigilo e anonimato</small></a>
<div class="endereco endereco-p"><p class="olho">Fábrica</p><b>Rua Fábio Franzo, 230</b><p>Distrito Industrial Paulo Kinock – Leme/SP – CEP 13612-390</p><a class="lnk" href="https://www.google.com/maps/search/?api=1&amp;query=Rua+F%C3%A1bio+Franzo+230+Leme+SP" target="_blank" rel="noopener">Ver no mapa {ico2('seta', 16)}</a></div>
</aside></div></section>'''
    ld = [crumbs([('Início', ''), ('Fale conosco', 'contato/')]), dict(ORG, **{"@type": "Organization", "contactPoint": {"@type": "ContactPoint", "telephone": TEL_LD, "contactType": "customer service", "areaServed": "BR", "availableLanguage": "Portuguese"}})]
    add(page('contato/', 'Fale conosco | ILUMI Materiais Elétricos', f'Fale com a ILUMI: orçamentos, pedidos, SAC para trocas e devoluções, currículos e rastreio. {TEL}. Rua Fábio Franzo, 230, Leme/SP.',
             body, 'contato', ld), '0.6')
    # Trabalhe conosco (página própria, mesmo formulário)
    body = f'''{topo(R, [('Início', ''), ('Trabalhe conosco', 'trabalhe-conosco/')], 'Carreiras', 'Faça parte do time ILUMI', 'Somos uma indústria 100% nacional em Leme/SP, certificada como ótimo lugar para trabalhar (GPTW). Envie seu currículo para o nosso banco de talentos.')}
<section class="sec"><div class="wrap fc"><div class="fc-form">{form_rh(R)}</div>
<aside class="fc-lado"><div class="val"><b>Onde trabalhamos</b><p>Fábrica e escritório em Leme/SP. Vagas de produção, logística, qualidade, comercial, administração e mais.</p></div>
<a class="tile" href="{R}sobre/"><span class="tile-ic">{ico('pessoa')}</span><b>Conheça a ILUMI</b><small>História, valores e cultura</small></a>
<a class="tile" href="{R}{POST_ANT.get('gptw-great-place-to-work', 'blog/')}"><span class="tile-ic">{ico('check')}</span><b>Great Place to Work</b><small>Certificação GPTW</small></a></aside></div></section>'''
    add(page('trabalhe-conosco/', 'Trabalhe conosco | ILUMI', 'Trabalhe na ILUMI, indústria de material elétrico em Leme/SP certificada GPTW. Envie seu currículo para o banco de talentos.',
             body, '', [crumbs([('Início', ''), ('Trabalhe conosco', 'trabalhe-conosco/')])]), '0.5')
    # página de agradecimento do envio
    body = f'''<section class="sec"><div class="wrap obrigado"><span class="tile-ic">{ico('check')}</span><h1>Mensagem enviada</h1><p class="lead">Obrigado pelo contato. Nossa equipe vai responder pelo e-mail ou telefone informado.</p>
<div class="faixa-acoes"><a class="btn btn-pri" href="{R}produtos/">Ver produtos</a><a class="btn btn-sec" href="{R}">Página inicial</a></div></div></section>'''
    page('obrigado/', 'Mensagem enviada | ILUMI', 'Obrigado pelo contato.', body, '', robots='noindex,follow')

# ======================= ESG e SOBRE =======================
def esg():
    R = '../'
    pj = ''.join(f'<article class="proj2 rv"><span class="proj2-img"><img src="{R}assets/blog/{im}.jpg" alt="" loading="lazy" decoding="async"></span><div><p class="olho">{E(b)}</p><h3>{E(a)}</h3><p>{E(c)}</p></div></article>' for a, b, c, im in PROJETOS)
    body = f'''{topo(R, [('Início', ''), ('ESG', 'esg/')], 'ESG', 'ESG na ILUMI', 'Projetos sociais, esportivos, culturais e de saúde que apoiamos por meio de leis de incentivo e fundos municipais, e os canais que garantem transparência.')}
<section class="sec"><div class="wrap"><div class="sec-cab"><div><p class="olho">Social</p><h2>Projetos apoiados</h2></div></div><div class="projs2">{pj}</div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap inst"><div class="inst-t"><p class="olho">Social</p><h2>Relatório de transparência e igualdade salarial</h2><p>Os dados de remuneração entre mulheres e homens da ILUMI, conforme a Lei nº 14.611/2023, estão publicados no relatório de transparência.</p><a class="btn btn-sec" href="{R}relatorio-de-transparencia/">Ver relatório</a></div>
<div class="inst-f inst-doc"><img src="{R}{IMG_RELATORIO}" alt="Trecho do relatório de transparência e igualdade salarial da ILUMI" loading="lazy" decoding="async"></div></div></section>
<section class="sec sec-cinza"><div class="wrap"><div class="tiles">
<a class="tile" href="{R}canal-de-etica/"><span class="tile-ic">{ico('escudo')}</span><b>Canal de ética</b><small>Governança</small></a>
<a class="tile" href="{R}relatorio-de-transparencia/"><span class="tile-ic">{ico2('doc', 24)}</span><b>Relatório de transparência e igualdade salarial</b><small>Social</small></a>
<a class="tile" href="{R}qualidade/"><span class="tile-ic">{ico('check')}</span><b>Certificado ISO 9001</b><small>Qualidade</small></a></div></div></section>'''
    add(page('esg/', 'ESG e projetos sociais | ILUMI', 'Conheça os projetos sociais, esportivos, culturais e de saúde apoiados pela ILUMI, além do canal de ética e do relatório de transparência.',
             body, 'esg', [crumbs([('Início', ''), ('ESG', 'esg/')])]), '0.6')

# home: os 4 posts de dicas mais recentes, já no blog novo
BLOG = [(p['titulo'], BASE_URL + post_url(p), BASE_URL + p['capa'] if p.get('capa') else '', p['resumo']) for p in [x for x in POSTS if x['tema'] == 'Dicas'][:4]]

def cookies_banner():
    return ('<div class="ck" id="ck" role="dialog" aria-live="polite" aria-label="Preferências de cookies" hidden><div class="ck-t"><b>Cookies</b>'
            '<p>Usamos cookies necessários para o site funcionar e, com a sua permissão, cookies de estatística e marketing. Veja a <a href="@@R@@politica-de-cookies/">Política de cookies</a>.</p>'
            '<div class="ck-ops" hidden><label class="op"><input type="checkbox" checked disabled>Necessários</label><label class="op"><input type="checkbox" data-ck="estatistica">Estatística</label><label class="op"><input type="checkbox" data-ck="marketing">Marketing</label></div></div>'
            '<div class="ck-b"><button type="button" class="btn btn-sec" data-ck-pref>Preferências</button><button type="button" class="btn btn-sec" data-ck-neg>Só necessários</button><button type="button" class="btn btn-pri" data-ck-ok>Aceitar todos</button></div></div>')

def redirecionamentos():
    """Endereços do site antigo que mudaram: página leve que leva ao endereço novo (o GitHub Pages não faz 301)."""
    n = 0; linhas = []
    olds = set()
    for k, lista in ANT['sitemaps'].items():
        for u in lista: olds.add(u)
    for u in sorted(olds):
        novo = rota_nova(u)
        if novo is None: continue
        p = re.match(r'https?://(?:www\.)?ilumi\.com\.br/?(.*)$', u).group(1).strip('/')
        if not p or p.strip('/') == novo.split('#')[0].strip('/'): continue
        dst = os.path.join(OUT, p, 'index.html')
        if os.path.exists(dst) and 'location.replace' not in open(dst, encoding='utf-8').read(400): continue
        linhas.append(f'/{p}/ /{novo} 301')
        R = '../' * (p.count('/') + 1)
        alvo = R + novo
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>ILUMI</title><meta name="robots" content="noindex,follow">'
            f'<link rel="canonical" href="{SITE}/{novo}"><meta http-equiv="refresh" content="0; url={alvo}"><script>location.replace("{alvo}"+location.hash)</script>'
            f'<p>Esta página mudou de endereço: <a href="{alvo}">continuar</a>.</p></html>')
        n += 1
    # mesmo mapa no formato _redirects (Cloudflare Pages / Netlify): 301 de verdade no servidor quando o site sair do GitHub Pages
    open(os.path.join(OUT, '_redirects'), 'w', encoding='utf-8').write('# Endereços do site antigo (WordPress) -> site novo. 301 permanente.\n' + '\n'.join(sorted(set(linhas))) + '\n')
    # mesmo mapa para hospedagem Apache/cPanel (.htaccess), com https + www e cache dos arquivos estáticos
    ht = ['# Redirecionamentos 301 do site antigo (WordPress) para o site novo ILUMI. Gerado pelo gen.py.',
          '# Hospedagem Apache/cPanel. Em Cloudflare Pages/Netlify vale o arquivo _redirects (mesmo conteúdo).',
          'Options -Indexes', 'ErrorDocument 404 /404.html', 'DirectoryIndex index.html', '', '<IfModule mod_rewrite.c>', 'RewriteEngine On',
          'RewriteCond %{HTTPS} off [OR]', 'RewriteCond %{HTTP_HOST} !^www\\. [NC]', 'RewriteCond %{HTTP_HOST} ^(?:www\\.)?(.+)$ [NC]',
          'RewriteRule ^ https://www.%1%{REQUEST_URI} [R=301,L,NE]']
    for l in sorted(set(linhas)):
        o, d_, _ = l.split()
        ht.append('RewriteRule ^' + re.escape(o.strip('/')).replace('\\-', '-') + '/?$ ' + d_ + ' [R=301,L,NE]')
    ht += ['</IfModule>', '', '<IfModule mod_expires.c>', 'ExpiresActive On', 'ExpiresByType text/css "access plus 1 year"',
           'ExpiresByType application/javascript "access plus 1 year"', 'ExpiresByType image/jpeg "access plus 1 month"',
           'ExpiresByType font/woff "access plus 1 year"', 'ExpiresByType model/gltf-binary "access plus 1 month"', '</IfModule>',
           'AddType model/gltf-binary .glb', 'AddType font/woff .woff', '']
    open(os.path.join(OUT, '.htaccess'), 'w', encoding='utf-8').write('\n'.join(ht))
    return n

# ======================= DESTAQUES DA HOME =======================
# Sempre linhas de embutir: um sortimento de conjuntos com foto de cada linha; a home mistura e alterna a cada visita.
EMBUTIR = ['I9', 'Slim', 'Lev', 'Vivaz', 'Stylus', 'Safira']
def _destaques(n_por_linha=4):
    out = []
    for l in EMBUTIR:
        vistos, sel = set(), []
        for p in [x for x in PRODS if x['l'] == l and x['k'] == 'Conjunto' and x['img']]:
            g = nome_base(p)
            if g in vistos: continue
            vistos.add(g); sel.append(p['c'])
        # espalha a escolha pelo catálogo da linha (não só os primeiros)
        if len(sel) > n_por_linha: sel = [sel[round(i * (len(sel) - 1) / (n_por_linha - 1))] for i in range(n_por_linha)]
        out.append(sel)
    return [c for grupo in zip(*[g + [None] * (n_por_linha - len(g)) for g in out]) for c in grupo if c]
DESTAQUES = _destaques()

# ======================= LANÇAMENTOS DA HOME =======================
# Automático: os últimos códigos que entraram no Banco de Produtos. O gerador guarda em lancamentos.json
# a data em que viu cada código pela primeira vez; código novo no Banco = lançamento na próxima geração.
def _lancamentos(maximo=12, minimo=6):
    arq = os.path.join(BASE, 'lancamentos.json')
    try: vistos = json.load(open(arq, encoding='utf-8'))
    except Exception: vistos = {}
    hoje = __import__('datetime').date.today().isoformat()
    novos = [p['c'] for p in PRODS if p['c'] not in vistos]
    if novos and vistos:
        for c in novos: vistos[c] = hoje
        json.dump(dict(sorted(vistos.items())), open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    elif not vistos:   # primeira vez: só registra, sem lançamento
        json.dump({p['c']: hoje for p in PRODS}, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        return []
    # pega as datas mais recentes até ter o mínimo de produtos (com foto e no site)
    sel = []
    for dt in sorted({vistos[p['c']] for p in PRODS if p['c'] in vistos}, reverse=True):
        sel += [p for p in PRODS if vistos.get(p['c']) == dt and p['img']]
        if len(sel) >= minimo: break
    # alterna entre os tipos (ex.: abraçadeiras e conectores) para todos aparecerem
    grupos = {}
    for p in sel: grupos.setdefault(p['k'] or p['f'], []).append(p['c'])
    out = [c for fila in __import__('itertools').zip_longest(*grupos.values()) for c in fila if c]
    return out[:maximo]
LANCAMENTOS = _lancamentos()
