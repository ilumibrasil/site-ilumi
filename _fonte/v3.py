
def dl_url(u):
    i = drive_id(u)
    return f'https://drive.google.com/uc?export=download&id={i}' if i else (u or '')
# ======================= V3: produtos modernos =======================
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
    key = (p['f'], p['k'], p['l'], ' '.join(w for w in ws if w not in COR_TOK))
    _G.setdefault(key, []).append(p)
GRUPOS = []
for key, ps in _G.items():
    if len(ps) > 1:
        for p in ps:
            if not p['cor']: p['cor'] = 'Branco'
    ordem = {'Branco': 0, 'Preto': 1, 'Cinza': 2}
    ps.sort(key=lambda p: (ordem.get(p['cor'], 5), p['idx']))
    for p in ps: p['irmaos'] = ps
    GRUPOS.append(ps)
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
def bolinha(c, tam=''):
    return f'<i class="bol{tam}" style="background:{HEX.get(c, "#ccc")}" title="{E(c)}"></i>'

def destaques(p):
    n = p['raw'].upper()
    out = []
    m = re.search(r'(\d+(?:[,.]\d+)?)\s?M\b', n)
    a = re.search(r'\b(\d+)\s?A\b', n); v = re.search(r'\b(\d+)\s?V', n)
    if a: out.append((a.group(1) + ' A', 'corrente máxima'))
    if v: out.append((v.group(1) + ' V', 'tensão'))
    if '2P+T' in n or '2P + T' in n: out.append(('2P+T', 'com pino terra'))
    elif re.search(r'\b2P\b', n): out.append(('2P', 'bipolar'))
    if m: out.append((m.group(1).replace('.', ',') + ' m', 'de comprimento'))
    s = re.search(r'\b(\d)\s?(TOMADAS|SAIDAS|SAÍDAS|VIAS|POSI)', n)
    if s: out.append((s.group(1), 'tomadas' if 'TOM' in s.group(2) else ('saídas' if 'SA' in s.group(2) else ('vias' if 'VIA' in s.group(2) else 'posições'))))
    elif 'QUADRUPL' in n: out.append(('4', 'saídas'))
    elif 'TRIPL' in n: out.append(('3', 'saídas'))
    if p['cert']: out.append(('INMETRO', 'produto certificado'))
    if p['l'] and len(out) < 4: out.append((p['l'], 'linha'))
    if len(out) < 3 and p['k']: out.append((p['k'], 'tipo'))
    seen, res = set(), []
    for x in out:
        if x[0] in seen: continue
        seen.add(x[0]); res.append(x)
    return res[:4]

def card(p, R, g=''):
    irs = p['irmaos'] if len(p.get('irmaos', [])) > 1 else [p]
    rep = next((x for x in irs if x['img']), irs[0])
    bols = ''
    if len(irs) > 1:
        bols = '<span class="cores">' + ''.join(f'<a href="{R}{x["url"]}" class="bol" style="background:{HEX.get(x["cor"], "#ccc")}" title="{E(x["cor"])} · Ref. {E(x["c"])}" aria-label="{E(nome_base(x))} {E(x["cor"])}"></a>' for x in irs) + f'<small>{len(irs)} cores</small></span>'
    refs = ' '.join(x['c'] for x in irs)
    cert = ''
    selo_img = f'<img class="selo-img" src="{R}assets/selo-inmetro.png" alt="Selo de segurança INMETRO" width="64" height="46" loading="lazy">' if any(x['cert'] for x in irs) else ''
    lin = f'<span class="lin" style="--c:{COR.get(rep["l"], "#25AE13")}">Linha {E(rep["l"])}</span>' if rep['l'] else f'<span class="lin" style="--c:#25AE13">{E(rep["k"])}</span>'
    return (f'<article class="card"{f" data-g={chr(34)}{E(g)}{chr(34)}" if g else ""}><a class="card-link" href="{R}{rep["url"]}"><span class="sr">{E(nome_base(rep))}</span></a>'
            f'<div class="foto">{img_tag(rep)}{selo_img}</div><div class="card-c"><div class="card-tags">{lin}{cert}</div>'
            f'<h3>{E(nome_base(rep))}</h3><span class="ref-s">Ref. {E(rep["c"])}<span class="sr"> {E(refs)}</span></span>{bols}'
            f'<span class="ver">Ver detalhes <b aria-hidden="true">→</b></span></div></article>')

def abas(R, atual):
    t = f'<a href="{R}produtos/" class="aba"{" aria-current=page" if atual == "" else ""}><span class="aba-ic">' \
        f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></svg></span>Todos</a>'
    t += ''.join(f'<a href="{R}{CAT_URL[c]}" class="aba"{" aria-current=page" if c == atual else ""}><span class="aba-ic">{icone(c)}</span>{E(c)}</a>' for c in CATS)
    return f'<nav class="abas-cat" aria-label="Categorias de produtos"><div class="wrap"><div class="abas-trilho">{t}</div></div></nav>'

def topo_verde(R, trilha, titulo, texto, img_p=None):
    im = f'<div class="tv-img">{img_tag(img_p, 700, eager=True)}</div>' if img_p else ''
    return (f'<section class="topo-verde"><div class="wrap tv-w"><div class="tv-t">{migalha(trilha, R)}<h1>{titulo}</h1><p>{texto}</p></div>{im}</div></section>')

def lista(ps, R, grupo_fn, rotulo_todos='Todos'):
    gs = []
    for p in ps:
        g = grupo_fn(p)
        if g not in gs: gs.append(g)
    chips = ''
    if len(gs) > 1:
        for g in gs:
            gp = [p for p in ps if grupo_fn(p) == g]; hp = foto_de(gp, lambda p: p['k'] == 'Conjunto')
            chips += f'<button type="button" class="chip-g" data-grupo="{E(g)}" aria-pressed="false"><span class="th">{img_tag(hp, 160) if hp else ""}</span><span>{E(g)}<small>{len(grupos_de(gp))}</small></span></button>'
        chips = f'<div class="chips-g" aria-label="Filtrar">{chips}</div>'
    cards = ''.join(card(gr[0], R, grupo_fn(gr[0])) for gr in grupos_de(ps))
    n = len(grupos_de(ps))
    return (f'{chips}<div class="ferr2"><div class="busca-in">{ico("busca")}<label for="filtro-cat" class="sr">Filtrar</label><input id="filtro-cat" type="search" placeholder="Filtrar por nome ou código"></div>'
            f'<span id="cont-cat">{n} {"item" if n == 1 else "itens"}</span></div><div class="grade2" id="grade-cat">{cards}</div><div class="mais-w"><button type="button" class="btn btn-esc" id="mais-cat" hidden>Mostrar mais</button></div>')

def produtos_index():
    R = '../'
    tiles = ''
    for c in CATS:
        hp = foto_de(por_cat(c))
        tiles += (f'<a class="cat-tile" href="{R}{CAT_URL[c]}"><span class="ct-ic">{icone(c)}</span><span class="ct-t"><b>{E(c)}</b><small>{E(CAT_TXT.get(c, ""))}</small>'
                  f'<span class="ver">{len(por_cat(c))} produtos →</span></span><span class="ct-img">{img_tag(hp, 400) if hp else ""}</span></a>')
    lt = ''
    for l in LINHAS:
        hp = foto_de(por_lin(l), lambda p: p['k'] == 'Conjunto')
        lt += f'<a class="lin-tile" href="{R}{LIN_URL[l]}" style="--c:{COR.get(l, "#25AE13")}"><span class="th">{img_tag(hp, 300) if hp else ""}</span><b>Linha {E(l)}</b><small>{len(por_lin(l))} itens</small></a>'
    mv = ''.join(card(BYC[c], R) for c in MAIS_VENDIDOS if c in BYC)
    body = (topo_verde(R, [('Início', ''), ('Produtos', 'produtos/')], 'Produtos ILUMI', f'{TOT} produtos de material elétrico com ficha técnica, código de barras e certificado INMETRO quando aplicável.', foto_de(por_lin('I9'), lambda p: p['k'] == 'Conjunto'))
            + abas(R, '') + f'''<div class="wrap">
<section class="sec" style="padding-top:40px"><div class="cat-tiles">{tiles}</div></section>
<section class="sec" style="padding-top:8px"><div class="sec-cab"><div><h2>Linhas de acabamento</h2><p>Tomadas e interruptores organizados pelo visual de cada linha.</p></div></div><div class="lin-tiles">{lt}</div></section>
<section class="sec" style="padding-top:8px"><div class="sec-cab"><div><h2>Mais vendidos</h2></div></div><div class="grade2">{mv}</div></section>
<div class="intro-seo"><h2>Material elétrico direto do fabricante</h2><p>A ILUMI fabrica em Leme/SP tomadas e interruptores de embutir e de sobrepor, plugues e adaptadores no padrão brasileiro (NBR 14136), extensões elétricas, filtros de linha, soquetes, canaletas, quadros e caixas de passagem. Cada produto tem página própria com código ILUMI, EAN, NCM, medidas da embalagem e, quando aplicável, o certificado INMETRO.</p></div>
</div>''')
    add(page('produtos/', f'Produtos ILUMI | {TOT} itens de material elétrico com ficha técnica',
             f'Catálogo ILUMI com {TOT} produtos: tomadas, interruptores, extensões, filtros de linha, plugues, adaptadores, soquetes, canaletas e quadros. Fichas técnicas e certificados.',
             body, 'produtos', [crumbs([('Início', ''), ('Produtos', 'produtos/')])]), '0.9')

def categoria(c):
    R = '../../'
    ps = por_cat(c)
    gf = (lambda p: ('Linha ' + p['l']) if p['l'] else p['k']) if c == 'Interruptores e Tomadas' else (lambda p: p['k'] or 'Outros')
    bp = foto_de(ps, lambda p: p['k'] == 'Conjunto')
    faq = FAQ_TOMADA if c == 'Interruptores e Tomadas' else []
    faq_html = ''.join(f'<details class="faq"><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
    lin_links = ''
    if c == 'Interruptores e Tomadas':
        lin_links = '<p style="margin-top:14px">Linhas: ' + ', '.join(f'<a href="{R}{LIN_URL[l]}">{E(l)}</a>' for l in LINHAS if any(p["l"] == l for p in ps)) + '.</p>'
    body = (topo_verde(R, [('Início', ''), ('Produtos', 'produtos/'), (c, CAT_URL[c])], E(c), f'{E(CAT_TXT.get(c, ""))} {len(ps)} produtos ILUMI.', bp) + abas(R, c)
            + f'<div class="wrap"><section style="padding-top:28px">{lista(ps, R, gf)}</section>'
            + f'<div class="intro-seo"><h2>{E(c)} ILUMI</h2><p>{E(CAT_TXT.get(c, ""))} Todos os {len(ps)} itens são fabricados pela ILUMI em Leme/SP e têm página própria com código, EAN, NCM e dados de embalagem. Para comprar ou revender, <a href="{R}representantes/">fale com o representante da sua região</a>.</p>{lin_links}{faq_html}</div></div>')
    ld = [crumbs([('Início', ''), ('Produtos', 'produtos/'), (c, CAT_URL[c])]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{c} ILUMI", "url": SITE + '/' + CAT_URL[c],
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(ps), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + '/' + p['url'], "name": p['nome']} for i, p in enumerate(ps[:100])]}}]
    if faq: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    add(page(CAT_URL[c], f'{c} | {len(ps)} produtos ILUMI', meta_desc(f'{c} ILUMI: {CAT_TXT.get(c, "")} {len(ps)} produtos com ficha técnica e certificado, direto do fabricante.'),
             body, 'produtos', ld, og_img=thumb(bp['img'], 1200) if bp else ''), '0.8')

def linha(l):
    R = '../../'
    ps = por_lin(l)
    hp = foto_de(ps, lambda p: p['k'] == 'Conjunto')
    u3 = L3D.get(l)
    tipos = []
    for p in ps:
        if p['k'] not in tipos: tipos.append(p['k'])
    palco = (f'<section class="sec" style="padding-bottom:16px"><div class="l3d"><div class="palco" id="palco" data-3d="{E(u3)}"><button class="palco-capa" type="button" aria-label="Abrir modelo 3D">{img_tag(hp, 900) if hp else ""}</button>'
             f'<span class="palco-dica">{ico("gira")}Arraste para girar a peça</span></div><div class="l3d-t"><span class="olho">Veja em 3D</span><h2 class="tit">Gire, aproxime e veja o acabamento da linha {E(l)}.</h2><p>Use o mouse ou o dedo para girar o modelo e conferir cada detalhe antes de especificar.</p></div></div></section>') if u3 else ''
    cats = sorted({p['f'] for p in ps}, key=lambda c: ordC.get(c, 99))
    foto_bg = f"background:linear-gradient(90deg,rgba(4,36,14,.88) 0%,rgba(4,36,14,.55) 45%,rgba(4,36,14,.05) 100%),url('{R}{FOTO_LINHA[l]}') center/cover" if l in FOTO_LINHA else ''
    body = (f'<section class="topo-verde{" com-foto" if foto_bg else ""}" style="--lc:{COR.get(l, "#25AE13")};{foto_bg}"><div class="wrap tv-w"><div class="tv-t">{migalha([("Início", ""), ("Linhas", "linhas/"), ("Linha " + l, LIN_URL[l])], R)}<h1>Linha {E(l)}</h1><p>{len(ps)} itens: {E(", ".join(t.lower() for t in tipos[:5]))}.</p></div>'
            f'{f"<div class=tv-img>{img_tag(hp, 700, eager=True)}</div>" if hp and not foto_bg else ""}</div></section>' + abas(R, '__')
            + f'<div class="wrap">{palco}<section style="padding-top:20px">{lista(ps, R, lambda p: p["k"])}</section>'
            + f'<div class="intro-seo"><h2>Linha {E(l)} ILUMI</h2><p>A linha {E(l)} reúne {len(ps)} itens ILUMI em {E(", ".join(c.lower() for c in cats))}. Cada peça tem página com código, EAN, medidas e certificado quando aplicável.</p></div></div>')
    ld = [crumbs([('Início', ''), ('Linhas', 'linhas/'), ('Linha ' + l, LIN_URL[l])]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Linha {l} ILUMI", "url": SITE + '/' + LIN_URL[l],
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(ps), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + '/' + p['url']} for i, p in enumerate(ps[:100])]}}]
    add(page(LIN_URL[l], f'Linha {l} | Tomadas e interruptores ILUMI', meta_desc(f'Linha {l} ILUMI: {len(ps)} itens entre ' + ', '.join(t.lower() for t in tipos[:4]) + '. Veja fotos, fichas técnicas' + (' e o modelo 3D' if u3 else '') + '.'),
             body, 'linhas', ld, og_img=thumb(hp['img'], 1200) if hp else ''), '0.8')

def produto(p):
    R = '../../'
    fotos = [u for u in [p['img']] + p['mais'] if u]
    minis = ''.join(f'<button type="button" data-dl="{E(dl_url(u))}" data-foto="{E(thumb(u, 1200))}" data-foto-alt="{E(alt_url(u))}" aria-pressed="{str(i == 0).lower()}" aria-label="Foto {i + 1}"><img src="{E(thumb(u, 160))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.visibility=\'hidden\'"></button>' for i, u in enumerate(fotos)) if len(fotos) > 1 else ''
    downs = ''
    if fotos: downs += f'<a class="dl" id="dl-foto" href="{E(dl_url(fotos[0]))}" target="_blank" rel="noopener" download>' + ico('baixar') + 'Baixar imagem</a>'
    if p['cert'] and p['cert'].get('url'): downs += f'<a class="dl" href="{E(dl_url(p["cert"]["url"]))}" target="_blank" rel="noopener" download>' + ico('baixar') + 'Baixar certificado INMETRO</a>'
    pri = (f'<img src="{E(thumb(fotos[0], 1200))}" data-alt="{E(alt_url(fotos[0]))}" alt="{E(p["nome"])} – ILUMI Ref. {E(p["c"])}" referrerpolicy="no-referrer" onerror="ie(this)" fetchpriority="high">' if fotos else '<div class="sem-foto">Foto em breve</div>')
    irs = p['irmaos']
    cores = ''
    if len(irs) > 1:
        cores = '<div class="pp-cores"><span>Cor: <b>' + E(p['cor']) + '</b></span><div>' + ''.join(
            f'<a href="{R}{x["url"]}" class="bol-g{" sel" if x is p else ""}" style="background:{HEX.get(x["cor"], "#ccc")}" title="{E(x["cor"])} · Ref. {E(x["c"])}" aria-label="{E(x["cor"])}"{" aria-current=page" if x is p else ""}></a>' for x in irs) + '</div></div>'
    resumo = p['d'] or f'{p["nome"]} fabricado pela ILUMI em Leme/SP.'
    dest = ''.join(f'<div class="dst"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in destaques(p))
    carh = ''.join(f'<div class="feat"><span class="fi">{ico("check")}</span><p>{E(x)}</p></div>' for x in p['ca'])
    tab = [('Código ILUMI', E(p['c'])), ('Categoria', E(p['f'] + ' · ' + p['k']))]
    if p['l']: tab.append(('Linha', E(p['l'])))
    if p['cor'] and len(irs) > 1: tab.append(('Cor', E(p['cor'])))
    if p['u']: tab.append(('Unidade de venda', E(p['u'])))
    if p['ncm']: tab.append(('NCM', E(p['ncm'])))
    tab += [(a, E(b)) for a, b in p['ficha']]
    if not p['cert']: tab.append(('Certificação', E(p['cert_obs'] or 'Consulte a ILUMI')))
    tabh = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in tab)
    cert = ''
    if p['cert']:
        c = p['cert']
        dl = ''.join(f'<div><dt>{a}</dt><dd>{E(b)}</dd></div>' for a, b in [('Certificado', c.get('num')), ('Emissão', c.get('emi')), ('Validade', c.get('val'))] if b)
        cert = (f'<section class="pp-cert"><div class="wrap pc-w"><div class="pc-ic"><img src="{R}assets/selo-inmetro.png" alt="Selo de segurança INMETRO"></div>'
                f'<div class="pc-t"><span class="olho" style="color:#04240E">Certificado INMETRO</span><h2>Produto com certificação de conformidade.</h2>'
                f'<p>{E(c.get("norma", ""))}</p><dl>{dl}</dl></div><a class="btn" style="background:#04240E;color:#fff" href="{E(c["url"])}" target="_blank" rel="noopener">Ver certificado</a></div></section>')
    rel = [x for x in PRODS if x['irmaos'] is not irs and x['k'] == p['k'] and (x['l'] == p['l'] if p['l'] else x['f'] == p['f'])]
    if len(rel) < 6: rel += [x for x in PRODS if x['irmaos'] is not irs and x['f'] == p['f'] and x not in rel]
    relg = grupos_de(rel)[:10]
    relh = ''.join(card(g[0], R) for g in relg)
    trilha = [('Início', ''), ('Produtos', 'produtos/'), (p['f'], CAT_URL[p['f']])] + ([('Linha ' + p['l'], LIN_URL[p['l']])] if p['l'] else []) + [(p['nome'], p['url'])]
    body = f'''<section class="pp-hero"><div class="wrap">{migalha(trilha, R)}
<div class="pp-w">
<div class="pp-galeria"><div class="pp-palco" id="foto-pri">{pri}{f'<img class="selo-pp" src="{R}assets/selo-inmetro.png" alt="Selo de segurança INMETRO" width="64" height="46">' if p['cert'] else ''}</div>{f'<div class="minis">{minis}</div>' if minis else ''}</div>
<div class="pp-info">
<div class="pp-tags">{f'<a href="{R}{LIN_URL[p["l"]]}" class="pp-tag">Linha {E(p["l"])}</a>' if p['l'] else ''}<a href="{R}{CAT_URL[p['f']]}" class="pp-tag">{E(p['k'] or p['f'])}</a>{'<span class="pp-tag in">' + ico('check') + 'Certificado INMETRO</span>' if p['cert'] else ''}</div>
<h1>{E(p['nome'])}</h1>
<div class="pp-ref">Ref. <b>{E(p['c'])}</b><button class="copiar" data-copiar="{E(p['c'])}">Copiar código</button></div>
{cores}
<div class="acoes"><a class="btn btn-branco" href="{R}representantes/">Onde comprar</a><a class="btn btn-esc" data-wa="Olá! Quero um orçamento do produto ILUMI Ref. {E(p['c'])} – {E(p['nome'])}" href="{R}contato/">Pedir orçamento</a></div>
{f'<div class="dls">{downs}</div>' if downs else ''}
</div></div></div></section>
{f'<section class="wrap"><div class="dsts">{dest}</div></section>' if dest else ''}
<section class="wrap pp-sobre"><span class="olho">Sobre o produto</span><p>{E(resumo)}</p>{f'<p class="pp-uso"><b>Onde usar:</b> {E(p["a"])}</p>' if p['a'] else ''}</section>
{f'<section class="sec" style="padding-top:8px"><div class="wrap"><div class="sec-cab centro"><div><h2>Características</h2></div></div><div class="feats">{carh}</div></div></section>' if carh else ''}
{cert}
<section class="wrap" style="padding-top:48px"><details class="ficha"><summary><span>Especificações técnicas</span><span class="ab" aria-hidden="true">+</span></summary><table class="tab"><tbody>{tabh}</tbody></table></details></section>
{f'<section class="sec" style="padding-bottom:0"><div class="wrap"><div class="sec-cab"><div><h2>Combina com</h2></div><a class="lnk" href="{R}{CAT_URL[p["f"]]}">Ver categoria →</a></div><div class="trilho">{relh}</div></div></section>' if relh else ''}'''
    prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": p['nome'], "sku": p['c'], "mpn": p['c'],
               "brand": {"@type": "Brand", "name": "ILUMI"}, "manufacturer": {"@id": SITE + "/#organizacao"},
               "category": p['f'] + ' > ' + p['k'], "url": SITE + '/' + p['url'], "description": resumo}
    if fotos: prod_ld['image'] = [thumb(u, 1200) for u in fotos[:5]]
    if p['cor'] and len(irs) > 1: prod_ld['color'] = p['cor']
    g = p.get('ean', '')
    if len(g) in (8, 12, 13, 14): prod_ld['gtin' + str(len(g))] = g
    props = []
    if p['l']: props.append({"@type": "PropertyValue", "name": "Linha", "value": p['l']})
    if p['cert']: props.append({"@type": "PropertyValue", "name": "Certificação", "value": "INMETRO " + (p['cert'].get('num') or '')})
    if props: prod_ld['additionalProperty'] = props
    title = f'{p["nome"]} | Ref. {p["c"]} | ILUMI'
    desc = meta_desc(f'{p["nome"]} ILUMI (Ref. {p["c"]}). ' + (p['d'].split('. ')[0].rstrip('.') + '. ' if p['d'] else '') + ('Certificado INMETRO. ' if p['cert'] else '') + 'Ficha técnica, EAN e onde comprar.')
    add(page(p['url'], title, desc, body, 'produtos', [prod_ld, crumbs(trilha)], og_img=thumb(fotos[0], 1200) if fotos else ''), '0.7')
