# -*- coding: utf-8 -*-
# Experiência "Escolha a linha + sistema monobloco" (executado dentro do gen.py).
# Textos do sistema monobloco: cadastro oficial dos conjuntos monobloco (descrição, características e aplicação).
import collections as _cx, json as _js, os as _os

XP_LINHAS = ['I9', 'Slim', 'Lev', 'Vivaz', 'Stylus', 'Safira']
# modelos 3D do monobloco 3T por linha (com animação de estados); cor: arquivo. Linhas sem modelo ficam com a I9.
XP_MODELOS = {'I9': {'Branco': 'i9-monobloco-estados.glb'}, 'Slim': {'Branco': 'slim-monobloco-estados.glb'},
              'Lev': {'Branco': 'lev-branca-monobloco-estados.glb', 'Preto': 'lev-preta-monobloco-estados.glb'},
              'Vivaz': {'Branco': 'vivaz-branca-monobloco-estados.glb', 'Preto': 'vivaz-preta-monobloco-estados.glb'},
              'Stylus': {'Branco': 'stylus-monobloco-estados.glb'}, 'Safira': {'Branco': 'safira-monobloco-estados.glb'}}
# peças que o modelo não tem separadas (esconde a marcação): sup = suporte, par = parafusos
XP_SEM = {'Lev': 'sup', 'Slim': 'par', 'Stylus': 'sup', 'Safira': 'sup par'}
XP_MONO = [
    ('intro', 'O sistema monobloco', '<b>O sistema monobloco.</b> Clique nas opções para conhecer cada detalhe do conjunto <span class="xp-ln">I9</span> de 3 tomadas.', 'giro', ''),
    ('unica', 'Peça única', '<b>Peça única.</b> As tomadas formam uma só peça, o monobloco, já encaixada no suporte.', 'isolar', 'h-mono'),
    ('dentro', 'Por dentro', '<b>Por dentro.</b> Com a capa translúcida dá para ver os contatos e os barramentos metálicos que levam a energia a cada uma das tomadas.', 'dentro', 'h-barr'),
    ('montado', 'Já vem montado', '<b>Já vem montado.</b> Placa e mecanismo chegam montados, prontos para instalar. Ideal para obras novas e reformas que pedem instalação rápida, sem montagem de peças.', 'explodir', 'h-exp'),
    ('terra', 'Contato terra', '<b>Contato terra.</b> Tomadas com contato terra, no padrão brasileiro de plugues (NBR 14136), para equipamentos classe I.', 'terra', 'h-terra'),
    ('amp', '10 A ou 20 A', '<b>10 A ou 20 A.</b> A tomada de 10 A recebe plugues de pinos de 4,0 mm, da maioria dos eletrodomésticos. A de 20 A recebe pinos de 4,8 mm, de aparelhos de maior potência.', 'pinos', 'h-amp'),
    ('bornes', 'Bornes com plaquetas', '<b>Bornes com plaquetas.</b> Na parte de trás, os bornes com plaquetas recebem os fios do circuito.', 'tras', 'h-bornes'),
    ('inmetro', 'Certificado INMETRO', '<b>Certificado INMETRO.</b> O conjunto <span class="xp-ln">I9</span> de 3 tomadas de 10 A tem certificação de conformidade INMETRO (TÜV 22.1142).<img class="xp-selo" src="{R}assets/selo-inmetro.png" alt="Selo INMETRO">', 'volta', ''),
]
XP_HS = [('h-barr', '0m 0.011m 0.002m', '0m 0m 1m', 'Contatos e barramentos'), ('h-mono', '0m 0m 0.02m', '0m 0m 1m', 'Monobloco'), ('h-terra', '0m 0.0035m 0.02m', '0m 0m 1m', 'Contato terra'),
         ('h-amp', '0.006m 0.0211m 0.02m', '0m 0m 1m', 'Pinos de 4,0 mm (10 A)'), ('h-bornes', '0m 0m -0.066m', '0m 0m -1m', 'Bornes com plaquetas'),
         ('h-exp', '0m 0.05m 0.067m', '0m 0m 1m', 'Placa'), ('h-exp h-sup', '0m -0.055m 0.035m', '0m 0m 1m', 'Suporte'),
         ('h-exp', '0.018m 0m 0m', '1m 0m 0m', 'Monobloco'), ('h-exp h-par', '0m 0.045m -0.02m', '0m 0m -1m', 'Parafusos de fixação')]

def _xp_fatos(l):
    nomes = [l] + (['Vivaz Preta'] if l == 'Vivaz' else [])
    ps = [p for p in PRODS if p['l'] in nomes]
    pl = {'Conjunto': 'conjuntos', 'Placa': 'placas', 'Módulo': 'módulos', 'Tomada': 'tomadas', 'Interruptor': 'interruptores', 'Suporte': 'suportes'}
    tipos = [pl[t] for t, _ in _cx.Counter(p['k'] for p in ps).most_common() if t in pl][:4]
    cor = {'BR': 'branco', 'PT': 'preto', 'PRETO': 'preto', 'PRETA': 'preto', 'CZ': 'cinza', 'BRANCO': 'branco'}
    cs = set()
    for p in ps:
        t = {cor[w] for w in p['raw'].upper().split() if w in cor}; cs |= t or {'branco'}
    cs = sorted(cs, key=['branco', 'preto', 'cinza'].index)
    j = lambda xs: xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' e ' + xs[-1]
    mono = sum('MONOBLOCO' in p['raw'].upper() for p in ps)
    txt = f'{len(ps)} itens: {j(tipos)}, em {j(cs)}.'
    if mono: txt += f' {mono} conjuntos no sistema monobloco.'
    return txt

def explorar(R):
    lin = [l for l in XP_LINHAS if l in FOTO_LINHA]
    seg = ''.join(f'<button type="button" role="tab" id="xp-tab-{l.lower()}" aria-controls="xp-painel" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}" data-l="{E(l)}">{E(l)}</button>' for i, l in enumerate(lin))
    fotos = ''.join(f'<img class="xp-lf{" on" if i == 0 else ""}" data-l="{E(l)}" src="{R}{FOTO_LINHA[l]}" alt="Linha {E(l)} ILUMI aplicada na parede" {"" if i == 0 else LAZY}decoding="async">' for i, l in enumerate(lin))
    infos = ''.join(f'<div class="xp-lt{" on" if i == 0 else ""}" data-l="{E(l)}"><h3>Linha {E(l)}</h3><p>{E(_xp_fatos(l))}</p><a class="xp-lk" href="{R}{LIN_URL[l]}">Ver produtos da linha <span aria-hidden="true">→</span></a></div>' for i, l in enumerate(lin))
    passos = ''.join(f'<li class="xp-it" data-i="{i}"><button type="button" class="xp-pil" aria-expanded="false" aria-controls="xp-c-{k}"><span class="xp-mais" aria-hidden="true"></span>{E(rot)}</button><div class="xp-card" id="xp-c-{k}"><p>{txt.replace("{R}", R)}</p></div></li>' for i, (k, rot, txt, v, h) in enumerate(XP_MONO))
    hs = ''.join(f'<button type="button" tabindex="-1" slot="hotspot-{n}" class="xp-hs {" ".join(a.split()[1:])}" data-hs="{a.split()[0]}" data-position="{p}" data-normal="{nn}"><span class="xp-pt"></span><span>{E(t)}</span></button>' for n, (a, p, nn, t) in enumerate(XP_HS))
    # posição de cada marcação por modelo, medida nas peças de cada GLB em cada estado da animação (xp_hotspots.json)
    hsm = _js.load(open(_os.path.join(BASE, 'xp_hotspots.json'), encoding='utf-8'))
    dados = json_seguro({'passos': [{'v': v, 'h': h} for k, r, t, v, h in XP_MONO], 'modelos': XP_MODELOS, 'sem': XP_SEM, 'hs': hsm})
    n = len(XP_MONO)
    pn = [l for l in LINHAS_TI if l in FOTO_LINHA]
    return f'''<section class="sec" style="padding-top:8px;padding-bottom:clamp(40px,5vw,64px)"><div class="wrap"><div class="paineis paineis-g">{paineis(R, pn)}</div></div></section>
<section class="xp-mono" id="monobloco" aria-label="Sistema monobloco">
<div class="xp-fixo">
<div class="xp-cab"><p class="olho">Sistema monobloco</p><h2>Por dentro da <span class="xp-ln">I9</span></h2></div>
<div class="xp-nav"><div class="xp-setas"><button type="button" class="xp-seta" data-xp="-1" aria-label="Voltar"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 15l6-6 6 6"/></svg></button><button type="button" class="xp-seta" data-xp="1" aria-label="Avançar"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg></button></div>
<div class="xp-lw"><ul class="xp-lista">{passos}</ul></div></div>
<div class="xp-palco">{'<div class="xp-mod" role="group" aria-label="Linha do modelo 3D">' + ''.join(f'<button type="button" data-ml="{E(l)}" aria-pressed="{str(i == 0).lower()}">{E(l)}</button>' for i, l in enumerate(XP_MODELOS)) + '<span class="xp-cor" hidden></span></div>'}<model-viewer id="xp-mv" src="{R}assets/3d/i9-monobloco-estados.glb" alt="Conjunto ILUMI de 3 tomadas, sistema monobloco, em 3D" camera-controls touch-action="pan-y" interaction-prompt="none" tone-mapping="neutral" exposure="0.65" environment-image="neutral" shadow-intensity="0.6" shadow-softness="1" camera-orbit="-28deg 78deg 0.34m" camera-target="auto auto auto" min-camera-orbit="auto 20deg 0.06m" max-camera-orbit="auto 160deg 0.6m" interpolation-decay="110" field-of-view="28deg" min-field-of-view="10deg" max-field-of-view="40deg" animation-name="estados">{hs}</model-viewer>
<div class="xp-prog" aria-hidden="true">{"<i></i>" * n}</div><span class="xp-dica">Arraste para girar · role ou use dois dedos para aproximar</span></div>
</div><script type="application/json" id="xp-dados">{dados}</script></section>
<script type="module" src="{R}assets/explorar.js?v={VER}"></script>'''

XP_CSS = '''
.xp-mod{position:absolute;top:14px;left:50%;transform:translateX(-50%);z-index:5;display:flex;align-items:center;gap:4px;background:rgba(40,40,44,.72);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);padding:4px;border-radius:999px}
.xp-mod button{border:0;background:transparent;color:#d2d2d7;font:600 13.5px/1 inherit;font-family:inherit;padding:8px 14px;border-radius:999px;cursor:pointer}
.xp-mod button[aria-pressed="true"]{background:#f5f5f7;color:#1d1d1f}
.xp-cor{display:flex;gap:2px;margin-left:4px;padding-left:6px;border-left:1px solid rgba(255,255,255,.18)}.xp-cor[hidden]{display:none}
#xp-mv[data-sem~="sup"] .h-sup,#xp-mv[data-sem~="par"] .h-par{display:none!important}

/* ===== Escolha a linha + sistema monobloco ===== */
.xp-linhas{padding:8px 0 0}
.xp-mono .olho{margin-bottom:8px}
.xp-seg{display:inline-flex;gap:4px;padding:5px;background:#F0F1F3;border-radius:999px;margin-bottom:22px;overflow-x:auto;max-width:100%;scrollbar-width:none}
.xp-seg button{flex:none;border:0;background:transparent;padding:11px 22px;border-radius:999px;font:700 15px/1 inherit;font-family:inherit;color:#3A4047;cursor:pointer;transition:background .25s,color .25s,box-shadow .25s}
.xp-seg button[aria-selected="true"]{background:#fff;color:#16191C;box-shadow:0 1px 3px rgba(0,0,0,.12)}
.xp-box{position:relative;height:min(72vh,680px);min-height:460px;border-radius:32px;overflow:hidden;background:#0B5A2A}
.xp-lf{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.05);transition:opacity .8s,transform 1.4s cubic-bezier(.2,.7,.2,1)}
.xp-lf.on{opacity:1;transform:none}
.xp-box::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,46,21,.75) 0%,rgba(5,46,21,.28) 45%,rgba(5,46,21,0) 70%);pointer-events:none}
.xp-lt{position:absolute;left:48px;bottom:48px;z-index:2;max-width:430px;color:#fff;opacity:0;transform:translateY(16px);transition:opacity .5s,transform .6s cubic-bezier(.2,.7,.2,1);pointer-events:none}
.xp-lt.on{opacity:1;transform:none;pointer-events:auto}
.xp-lt h3{color:#fff;font-size:clamp(40px,5vw,68px);letter-spacing:-.04em;line-height:1;margin:0 0 14px}
.xp-lt p{font-size:17px;line-height:1.55;color:rgba(255,255,255,.88);margin:0 0 18px}
.xp-lk{display:inline-flex;gap:8px;align-items:center;padding:13px 22px;border-radius:999px;background:#25AE13;color:#04240E;font-weight:700;text-decoration:none}
.xp-mono{position:relative;background:#000;margin-top:96px}
.xp-fixo{position:relative;height:min(calc(100vh - var(--hdr-h,62px)),860px);min-height:600px;display:grid;grid-template-columns:minmax(330px,.9fr) 1.1fr;grid-template-rows:minmax(0,1fr);color:#F5F5F7;overflow:hidden}
.xp-cab{position:absolute;left:40px;top:40px;z-index:3}.xp-cab .olho{color:#9FE592}.xp-cab h2{color:#F5F5F7;font-size:clamp(26px,2.8vw,38px);letter-spacing:-.03em;margin:0}
.xp-nav{position:relative;z-index:2;display:flex;align-items:center;gap:18px;padding:0 0 0 36px;min-height:0;height:100%}
.xp-setas{display:flex;flex-direction:column;gap:12px}
.xp-seta{width:36px;height:36px;border-radius:50%;border:0;background:#2A2A2D;color:#F5F5F7;display:flex;align-items:center;justify-content:center;cursor:pointer;transition:opacity .2s,background .2s}
.xp-seta:hover{background:#3A3A3E}.xp-seta:disabled{opacity:.35;cursor:default}
.xp-lw{height:100%;overflow:hidden;-webkit-mask-image:linear-gradient(180deg,transparent 0,transparent 15%,#000 32%,#000 82%,transparent 100%);mask-image:linear-gradient(180deg,transparent 0,transparent 15%,#000 32%,#000 82%,transparent 100%)}
.xp-lista{position:relative;list-style:none;margin:0;padding:0;display:flex;flex-direction:column;align-items:flex-start;gap:12px;transition:transform .7s cubic-bezier(.2,.7,.2,1)}
.xp-it{display:flex;flex-direction:column;align-items:flex-start}
.xp-pil{display:inline-flex;align-items:center;gap:12px;min-height:56px;padding:0 24px 0 16px;border:0;border-radius:28px;background:#1D1D1F;color:#F5F5F7;font:700 16.5px/1 inherit;font-family:inherit;cursor:pointer;transition:background .25s,opacity .3s}
.xp-pil:hover{background:#2A2A2D}
.xp-mais{position:relative;width:24px;height:24px;border-radius:50%;border:1.6px solid #F5F5F7;flex:none}
.xp-mais::before,.xp-mais::after{content:"";position:absolute;left:50%;top:50%;width:10px;height:1.6px;background:#F5F5F7;transform:translate(-50%,-50%)}
.xp-mais::after{transform:translate(-50%,-50%) rotate(90deg)}
.xp-card{max-width:430px;max-height:0;overflow:hidden;opacity:0;border-radius:28px;background:#1D1D1F;transition:max-height .6s cubic-bezier(.2,.7,.2,1),opacity .4s}
.xp-card p{margin:0;padding:26px 28px;font-size:16.5px;line-height:1.55;color:#D2D2D7}.xp-card b{color:#F5F5F7}
.xp-selo{display:block;width:76px;margin-top:16px;filter:invert(1);opacity:.85}
.xp-it.on .xp-pil{max-height:0;min-height:0;padding:0;opacity:0;overflow:hidden}
.xp-it.on .xp-card{max-height:420px;opacity:1}
.xp-it:not(.on) .xp-pil{opacity:.6}
.xp-palco{position:relative;min-height:0;height:100%}
.xp-palco model-viewer{position:absolute;inset:0;width:100%;height:100%;--poster-color:transparent;outline:none;background:radial-gradient(70% 60% at 55% 50%,#232326 0%,#000 75%)}
.xp-hs{display:none;align-items:center;gap:10px;border:0;background:transparent;padding:0;color:#fff;font:600 13.5px/1 inherit;font-family:inherit;white-space:nowrap;pointer-events:none}
.xp-pt{width:14px;height:14px;border-radius:50%;background:#fff;box-shadow:0 0 0 6px rgba(255,255,255,.22);animation:xp-pulsa 1.8s infinite}
/* o model-viewer centraliza a marcação no ponto: só o ponto ocupa espaço, o rótulo fica ao lado (senão o ponto cai fora da peça) */
.xp-hs{position:relative;width:14px;height:14px}
.xp-hs span:last-child{position:absolute;left:calc(100% + 10px);top:50%;transform:translateY(-50%);background:rgba(29,29,31,.85);padding:7px 12px;border-radius:999px}
.xp-hs.on{display:flex}
@keyframes xp-pulsa{50%{box-shadow:0 0 0 11px rgba(255,255,255,.08)}}
.xp-prog{position:absolute;right:28px;top:50%;transform:translateY(-50%);z-index:3;display:flex;flex-direction:column;gap:8px}
.xp-prog i{width:4px;height:18px;border-radius:4px;background:#3A3A3E;transition:background .3s,height .3s}
.xp-prog i.on{background:#F5F5F7;height:30px}
.xp-dica{position:absolute;left:50%;bottom:26px;transform:translateX(-50%);z-index:3;font-size:13px;color:#86868B;transition:opacity .4s}
@media (max-width:860px){
 .xp-box{height:70vh}.xp-lt{left:22px;right:22px;bottom:26px}
 .xp-fixo{grid-template-columns:minmax(0,1fr);grid-template-rows:min(92vw,460px) auto;height:auto;min-height:0}
 .xp-lista{transform:none!important}.xp-lw{height:auto}
 .xp-palco{grid-row:1}.xp-nav{grid-row:2;padding:16px 16px 24px;align-items:flex-start}
 .xp-cab{left:20px;top:20px}.xp-setas,.xp-prog{display:none}
 .xp-lw{-webkit-mask-image:none;mask-image:none}.xp-card{max-width:none}
 .xp-mod{top:10px;left:10px;right:10px;transform:none;flex-wrap:wrap;justify-content:center;border-radius:22px;row-gap:4px;max-width:420px;margin:0 auto}.xp-mod button{padding:10px 11px;min-height:40px;font-size:13px}.xp-cor{flex-basis:100%;justify-content:center;margin:0;padding:4px 0 0;border-left:0;border-top:1px solid rgba(255,255,255,.18)}
 .xp-hs{font-size:12px;width:11px;height:11px}.xp-hs span:last-child{padding:5px 9px;left:calc(100% + 7px)}.xp-pt{width:11px;height:11px}
 .xp-dica{display:none}
 .xp-cab{display:none}
}
@media (prefers-reduced-motion:reduce){.xp-linhas *,.xp-mono *{transition-duration:.01ms!important;animation:none!important}}
'''

XP_JS = r'''/* ILUMI — Escolha a linha + sistema monobloco (model-viewer) */
const ROOT=document.documentElement.getAttribute('data-root')||'/';
/* seletor de linha */
const tabs=[...document.querySelectorAll('.xp-seg [role=tab]')];
function linha(b){const l=b.dataset.l;if(window.xpModelo)window.xpModelo(l,null,true);tabs.forEach(x=>{const s=x===b;x.setAttribute('aria-selected',String(s));x.tabIndex=s?0:-1});
  document.querySelectorAll('.xp-lf,.xp-lt').forEach(e=>e.classList.toggle('on',e.dataset.l===l));
  const im=document.querySelector('.xp-lf.on');if(im)im.loading='eager'}
tabs.forEach((b,i)=>{b.onclick=()=>linha(b);b.onkeydown=e=>{const n=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:null;if(n===null)return;e.preventDefault();const t=tabs[(n+tabs.length)%tabs.length];t.focus();linha(t)}});
/* sistema monobloco guiado pela rolagem */
const sec=document.getElementById('monobloco');
if(sec){
  const mv=document.getElementById('xp-mv'),its=[...sec.querySelectorAll('.xp-it')],lista=sec.querySelector('.xp-lista'),bar=[...sec.querySelectorAll('.xp-prog i')];
  const DD=JSON.parse(document.getElementById('xp-dados').textContent),D=DD.passos,M=DD.modelos;
  /* cada passo: órbita da câmera, alvo (relativo ao centro), estado da animação e movimento extra */
  const V={giro:['-28deg 78deg 0.36m',[0,0,0],0,'auto'],isolar:['58deg 74deg 0.52m',[0,0,.045],3],dentro:['72deg 80deg 0.21m',[0,0,-.004],3,'xray'],explodir:['68deg 78deg 0.44m',[0,0,.02],1],
    terra:['18deg 84deg 0.16m',[0,0,.019],0],pinos:['-24deg 96deg 0.14m',[0,.0216,.019],0],tras:['215deg 68deg 0.3m',[0,0,-.03],5],volta:['-28deg 78deg 0.36m',[0,0,0],0,'spin']};
  let capa=null,capaCor=[.74,.75,.74],alfa=1,tx=null,atual=-1,tA=0,anim=null,C={x:0,y:0,z:0},pronto=false,giro=null;
  const s=document.createElement('script');s.type='module';s.src=ROOT+'assets/3d/model-viewer.min.js';document.head.appendChild(s);
  customElements.whenDefined('model-viewer').then(()=>{customElements.get('model-viewer').meshoptDecoderLocation=ROOT+'assets/3d/meshopt_decoder.js'});
  /* marcações acompanham as peças de cada modelo (posições medidas por estado da animação) */
  mv.addEventListener('load',()=>{const f=(mv.src||'').split('/').pop().split('?')[0],P=(DD.hs||{})[f];if(P)P.forEach((p,n)=>{if(p)try{mv.updateHotspot({name:'hotspot-'+n,position:p[0],normal:p[1]})}catch(e){}})});
  mv.addEventListener('load',()=>{mv.model.materials.forEach(m=>{try{if(/white/i.test(m.name)){m.pbrMetallicRoughness.setBaseColorFactor([0.74,0.75,0.74,1]);m.pbrMetallicRoughness.setRoughnessFactor(0.55)}}catch(e){}});capa=mv.model.materials.filter(m=>{if(m.name!=='monobloco-capa')return false;try{m.getAlphaMode();return true}catch(e){return false}}).map(m=>{const b=m.pbrMetallicRoughness.baseColorFactor,c=(b[0]+b[1]+b[2])<.6?[b[0],b[1],b[2]]:[.74,.75,.74];m.pbrMetallicRoughness.setBaseColorFactor([...c,1]);m.pbrMetallicRoughness.setRoughnessFactor(.55);m.setAlphaMode('OPAQUE');return [m,c]});if(!capa.length)capa=null;alfa=1;cancelAnimationFrame(anim);ver++;tA=0;C=mv.getBoundingBoxCenter();mv.play();mv.pause();mv.currentTime=0;pronto=true;mostra(Math.max(atual,0),true)});
  const ease=k=>k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2,seta=t=>{try{mv.pause();mv.currentTime=Math.min(t,5.999)}catch(e){}};
  function tween(a,b,dur){return new Promise(ok=>{if(a===b)return ok();const ini=performance.now();const passo=n=>{const k=Math.min(1,(n-ini)/dur);tA=a+(b-a)*ease(k);seta(tA);if(k<1)anim=requestAnimationFrame(passo);else ok()};anim=requestAnimationFrame(passo)})}
  /* vai ao estado pedido passando pela peça montada: 0/2/4/6 = montado, 1 = explodido, 3 = isolado, 5 = puxado para trás */
  let fila=Promise.resolve(),ver=0;
  /* troca do modelo 3D (linhas e cores em XP_MODELOS) */
  const mbt=[...sec.querySelectorAll('.xp-mod [data-ml]')],corBox=sec.querySelector('.xp-cor');let mAtual='I9';
  function modelo(l,cor,soSeTiver){if(!M[l]){if(soSeTiver)return;l='I9'}const ms=M[l],cores=Object.keys(ms);cor=cor&&ms[cor]?cor:cores[0];mAtual=l;
    mbt.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.ml===l)));
    corBox.hidden=cores.length<2;corBox.innerHTML=cores.length<2?'':cores.map(c=>'<button type="button" data-mc="'+c+'" aria-pressed="'+(c===cor)+'">'+c+'</button>').join('');
    sec.querySelectorAll('.xp-ln').forEach(e=>e.textContent=l);
    mv.dataset.sem=(DD.sem||{})[l]||'';mv.setAttribute('exposure',cor==='Preto'?'0.95':'0.65');
    if(!mv.src.endsWith(ms[cor])){pronto=false;mv.src=ROOT+'assets/3d/'+ms[cor]}}
  window.xpModelo=modelo;
  sec.addEventListener('click',e=>{const b=e.target.closest('[data-ml]');if(b)return modelo(b.dataset.ml);const c=e.target.closest('[data-mc]');if(c)modelo(mAtual,c.dataset.mc)});
  function estado(alvo){const v=++ver;cancelAnimationFrame(anim);fila=(async()=>{const mont=Math.round(tA/2)*2;
    if(Math.abs(tA-mont)>.001){await tween(tA,mont,650);if(v!==ver)return}
    if(alvo===0)return;const base=alvo-1;tA=base;seta(base);await tween(base,alvo,1100)})()}
  function xray(on){if(!capa)return;cancelAnimationFrame(tx);const a0=alfa,a1=on?.16:1,ini=performance.now();if(on)capa.forEach(([m])=>m.setAlphaMode('BLEND'));
    const f=n=>{const k=Math.min(1,(n-ini)/900);alfa=a0+(a1-a0)*ease(k);try{capa.forEach(([m,c])=>m.pbrMetallicRoughness.setBaseColorFactor([...c,alfa]))}catch(e){}if(k<1)tx=requestAnimationFrame(f);else if(!on)capa.forEach(([m])=>m.setAlphaMode('OPAQUE'))};tx=requestAnimationFrame(f)}
  /* no celular o palco é quase quadrado: aproxima a câmera para a peça ocupar a tela */
  const perto=o=>{if(innerWidth>860)return o;const a=o.split(' ');return a[0]+' '+a[1]+' '+(parseFloat(a[2])*.78).toFixed(3)+'m'};
  function vista(nome){const v=V[nome]||V.giro;cancelAnimationFrame(giro);mv.autoRotate=v[3]==='auto';xray(v[3]==='xray');
    mv.cameraTarget=(C.x+v[1][0])+'m '+(C.y+v[1][1])+'m '+(C.z+v[1][2])+'m';mv.cameraOrbit=perto(v[0]);estado(v[2]);
    if(v[3]==='spin'){const ini=performance.now(),o=v[0].split(' ');const g=n=>{const k=Math.min(1,(n-ini)/2600);mv.cameraOrbit=perto((-28+360*ease(k))+'deg '+o[1]+' '+o[2]);if(k<1)giro=requestAnimationFrame(g)};giro=requestAnimationFrame(g)}}
  function mostra(i,forca){if(i===atual&&!forca)return;atual=i;
    its.forEach((x,j)=>{x.classList.toggle('on',j===i);x.querySelector('.xp-pil').setAttribute('aria-expanded',String(j===i))});
    bar.forEach((b,j)=>b.classList.toggle('on',j===i));
    sec.querySelectorAll('.xp-hs').forEach(h=>h.classList.toggle('on',!!D[i].h&&h.dataset.hs===D[i].h));
    if(pronto)vista(D[i].v);
    const pos=()=>{lista.style.transform='translateY('+((innerWidth>860?lista.parentNode.clientHeight*0.48:0)-its[i].offsetTop)+'px)'};pos();clearTimeout(mostra.t);mostra.t=setTimeout(pos,650);
    sec.querySelector('[data-xp="-1"]').disabled=i<=0;sec.querySelector('[data-xp="1"]').disabled=i>=its.length-1;
    }
  /* navegação só pelo clique (opções e setas); a rolagem da página fica livre */
  function irPara(i){mostra(Math.max(0,Math.min(its.length-1,i)))}
  its.forEach((x,i)=>x.querySelector('.xp-pil').addEventListener('click',()=>irPara(i)));
  sec.querySelectorAll('[data-xp]').forEach(b=>b.addEventListener('click',()=>irPara(atual+ +b.dataset.xp)));
  sec.addEventListener('keydown',e=>{if(e.target.closest('model-viewer'))return;if(e.key==='ArrowDown'||e.key==='ArrowRight'){e.preventDefault();irPara(atual+1)}else if(e.key==='ArrowUp'||e.key==='ArrowLeft'){e.preventDefault();irPara(atual-1)}});
  mostra(0,true);
}
'''
