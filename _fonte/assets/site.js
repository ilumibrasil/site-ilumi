/* ILUMI — site.js (sem dependências) */
(function(){
"use strict";
var CFG=window.ILUMI_CONFIG||{};
var ROOT=document.documentElement.getAttribute('data-root')||'/';
function $(s,r){return (r||document).querySelector(s)}
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
function norm(s){return String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function toast(t){var e=document.createElement('div');e.className='toast';e.setAttribute('role','status');e.textContent=t;document.body.appendChild(e);setTimeout(function(){e.remove()},2200)}

/* Imagens do Google Drive: tenta a URL alternativa e depois mostra "foto em breve" */
window.ie=function(el){var a=el.getAttribute('data-alt');if(a){el.removeAttribute('data-alt');el.src=a;return}
  var d=document.createElement('div');d.className='sem-foto';d.textContent='Foto em breve';el.replaceWith(d)};
$$('img[data-alt]').forEach(function(im){if(im.complete&&im.naturalWidth===0)window.ie(im)});

/* WhatsApp */
function wa(msg){return CFG.WHATSAPP?'https://wa.me/'+CFG.WHATSAPP+'?text='+encodeURIComponent(msg):ROOT+'contato/'}
$$('[data-wa]').forEach(function(a){a.href=wa(a.getAttribute('data-wa'));if(CFG.WHATSAPP){a.target='_blank';a.rel='noopener'}});

/* Menu móvel */
var mb=$('#menu-btn');if(mb)mb.addEventListener('click',function(){var m=$('#menu'),a=m.classList.toggle('aberto');mb.setAttribute('aria-expanded',String(a))});

/* Selo INMETRO oficial (se configurado) */

/* ===== Busca ===== */
var IDX=null,ov=$('#busca-ov');
function carregarIdx(){if(IDX)return Promise.resolve(IDX);return fetch(ROOT+'assets/busca.json').then(function(r){return r.json()}).then(function(j){IDX=j.map(function(p){p.b=norm(p.c+' '+p.n+' '+(p.l||'')+' '+(p.k||'')+' '+(p.f||''));return p});return IDX})}
var focoAntes=null;
function abrirBusca(q){if(!ov)return;focoAntes=document.activeElement;ov.classList.add('aberto');var i=$('#busca-q');if(q!=null)i.value=q;i.focus();buscar();document.body.style.overflow='hidden'}
function fecharBusca(){if(!ov||!ov.classList.contains('aberto'))return;ov.classList.remove('aberto');document.body.style.overflow='';if(focoAntes&&focoAntes.focus)focoAntes.focus()}
if(ov)ov.addEventListener('keydown',function(e){if(e.key!=='Tab')return;var f=$$('a[href],button,input',ov).filter(function(x){return x.offsetParent!==null});if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}});
function buscar(){var q=norm($('#busca-q').value).trim(),box=$('#busca-res');
  if(q.length<2){box.innerHTML='<div class="busca-vazio">Digite o nome ou o código do produto.</div>';return}
  carregarIdx().then(function(L){var t=q.split(/\s+/);
    var r=L.filter(function(p){return t.every(function(x){return p.b.indexOf(x)>=0})});
    r.sort(function(a,b){return (norm(a.c).indexOf(q)===0?0:1)-(norm(b.c).indexOf(q)===0?0:1)});
    box.innerHTML=r.length?r.slice(0,40).map(function(p){return '<a href="'+ROOT+p.u+'"><span class="th">'+(p.i?'<img src="'+esc(/^https?:/.test(p.i)?p.i:ROOT+p.i)+'" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">':'')+'</span><span><b>'+esc(p.n)+'</b><small>Ref. '+esc(p.c)+(p.l?' · Linha '+esc(p.l):'')+' · '+esc(p.k||'')+'</small></span></a>'}).join(''):'<div class="busca-vazio">Nenhum produto encontrado para “'+esc(q)+'”.</div>'});
}
if(ov){
  $$('[data-busca]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();abrirBusca()})});
  $('#busca-q').addEventListener('input',buscar);
  ov.addEventListener('click',function(e){if(e.target===ov)fecharBusca()});
  $('#busca-fechar').addEventListener('click',fecharBusca);
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape')fecharBusca();
    if(e.key==='/'&&!/input|textarea|select/i.test(document.activeElement.tagName)){e.preventDefault();abrirBusca()}
    if(ov.classList.contains('aberto')&&(e.key==='ArrowDown'||e.key==='ArrowUp')){var as=$$('#busca-res a');if(!as.length)return;e.preventDefault();var i=as.indexOf(document.activeElement);i=e.key==='ArrowDown'?Math.min(i+1,as.length-1):Math.max(i-1,-1);(i<0?$('#busca-q'):as[i]).focus()}
  });
}
$$('form[data-busca-form]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();abrirBusca($('input',f).value)})});

/* ===== Hero 3D ===== */
var palco=$('#palco');
if(palco){
  var fr=null;
  var mv=null,mvPronto=null;
  function carregarMV(){if(!mvPronto){mvPronto=new Promise(function(ok,err){var s=document.createElement('script');s.type='module';s.src=ROOT+'assets/3d/model-viewer.min.js';s.onload=ok;s.onerror=err;document.head.appendChild(s)}).then(function(){return customElements.whenDefined('model-viewer')}).then(function(){customElements.get('model-viewer').meshoptDecoderLocation=ROOT+'assets/3d/meshopt_decoder.js'})}return mvPronto}
  function carregarGLB(url){if(fr){fr.remove();fr=null}
    carregarMV().then(function(){if(!mv){mv=document.createElement('model-viewer');
      var A={'camera-controls':'','touch-action':'pan-y','auto-rotate':'','auto-rotate-delay':'2500','rotation-per-second':'16deg','interaction-prompt':'none','tone-mapping':'neutral','exposure':'0.65','environment-image':'neutral','shadow-intensity':'0.8','shadow-softness':'1','orientation':'90deg 0deg 0deg','camera-orbit':'-28deg 78deg auto','min-camera-orbit':'auto 25deg auto','max-camera-orbit':'auto 155deg auto','min-field-of-view':'12deg','alt':'Modelo 3D interativo da tomada ILUMI'};
      for(var k in A)mv.setAttribute(k,A[k]);mv.style.opacity='0';
      mv.addEventListener('load',function(){try{mv.model.materials.forEach(function(m){if(/white/i.test(m.name)){m.pbrMetallicRoughness.setBaseColorFactor([0.74,0.75,0.74,1]);m.pbrMetallicRoughness.setRoughnessFactor(0.55)}})}catch(e){}mv.style.opacity='1';var c=$('.palco-capa',palco);if(c)c.classList.add('sai')});
      palco.insertBefore(mv,palco.firstChild)}
      mv.src=/^https?:/.test(url)?url:ROOT+url})}
  function carregar3d(url){if(/\.glb(\?|$)/i.test(url))return carregarGLB(url);if(mv){mv.remove();mv=null}if(!fr){fr=document.createElement('iframe');fr.title='Modelo 3D interativo da tomada ILUMI';fr.setAttribute('allow','fullscreen; xr-spatial-tracking');fr.setAttribute('loading','lazy');palco.insertBefore(fr,palco.firstChild)}fr.style.opacity='0';fr.onload=function(){setTimeout(function(){fr.style.opacity='1';var c=$('.palco-capa',palco);if(c)c.classList.add('sai')},900)};fr.src=url}
  var capa=$('.palco-capa',palco);if(capa)capa.addEventListener('click',function(){carregar3d(palco.getAttribute('data-3d'))});
  var auto=function(){carregar3d(palco.getAttribute('data-3d'))};
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){if(es[0].isIntersecting){io.disconnect();(window.requestIdleCallback?requestIdleCallback(auto,{timeout:1500}):setTimeout(auto,600))}});io.observe(palco)}else auto();
  $$('[data-3d-linha]').forEach(function(b){b.addEventListener('click',function(){$$('[data-3d-linha]').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});carregar3d(b.getAttribute('data-3d-linha'));var l=$('#palco-link');if(l){l.href=b.getAttribute('data-href');l.textContent='Ver linha '+b.textContent.trim()+' →'}})});
}

/* ===== Painéis de linhas ===== */
$$('.paineis').forEach(function(w){var ps=$$('.painel',w);
  function ativar(p){ps.forEach(function(x){x.classList.toggle('ativo',x===p)})}
  ps.forEach(function(p){p.addEventListener('mouseenter',function(){ativar(p)});p.addEventListener('focus',function(){ativar(p)});
    p.addEventListener('click',function(e){if(!p.classList.contains('ativo')){e.preventDefault();ativar(p)}})});
});

/* ===== Categoria: filtros por grupo e texto ===== */
var grade=$('#grade-cat');
if(grade){
  var cards=$$('.card',grade),grupoAtual='',cont=$('#cont-cat'),txt=$('#filtro-cat');
  var LIM=24,lim=LIM,maisB=$('#mais-cat');
  function filtrar(reset){if(reset!==false)lim=LIM;var q=norm(txt?txt.value:'').trim(),n=0;
    cards.forEach(function(c){var ok=(!grupoAtual||c.getAttribute('data-g')===grupoAtual)&&(!q||norm(c.textContent).indexOf(q)>=0);if(ok)n++;c.hidden=!ok||n>lim});
    if(cont)cont.textContent=n+(n===1?' modelo':' modelos');if(maisB){maisB.hidden=n<=lim;maisB.textContent='Mostrar mais ('+(n-lim)+')'}}
  if(maisB)maisB.addEventListener('click',function(){lim+=LIM;filtrar(false)});
  $$('[data-grupo]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();var g=b.getAttribute('data-grupo');grupoAtual=grupoAtual===g?'':g;
    $$('[data-grupo]').forEach(function(x){x.setAttribute('aria-pressed',String(x.getAttribute('data-grupo')===grupoAtual))});filtrar();
    if(grupoAtual)history.replaceState(null,'','#'+encodeURIComponent(g));else history.replaceState(null,'',location.pathname);
    grade.scrollIntoView({behavior:'smooth',block:'start'})})});
  if(txt)txt.addEventListener('input',function(){filtrar()});
  filtrar();
  if(location.hash){var g0=decodeURIComponent(location.hash.slice(1)),b0=$('[data-grupo="'+g0.replace(/"/g,'')+'"]');if(b0){grupoAtual=g0;b0.setAttribute('aria-pressed','true');filtrar()}}
}

/* ===== Produto ===== */
$$('[data-foto]').forEach(function(b){b.addEventListener('click',function(){var im=$('#foto-pri img');if(im){im.src=b.getAttribute('data-foto');im.setAttribute('data-alt',b.getAttribute('data-foto-alt')||'')}var d=$('#dl-foto');if(d&&b.getAttribute('data-dl'))d.href=b.getAttribute('data-dl');
  $$('[data-foto]').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))})})});
$$('[data-copiar]').forEach(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-copiar');
  (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){toast('Código '+t+' copiado')},function(){toast('Código: '+t)})})});

/* ===== Newsletter ===== */
$$('form[data-news]').forEach(function(f){f.addEventListener('submit',function(e){
  var msg=$('.form-msg',f);
  if(CFG.NEWSLETTER_ACTION){f.action=CFG.NEWSLETTER_ACTION;f.method='post';return}
  e.preventDefault();if(msg)msg.textContent='Obrigado! Seu cadastro foi recebido.';f.reset()})});

/* ===== Calculadora de amperagem ===== */
var ca=$('#calc-a');
if(ca)ca.addEventListener('submit',function(e){e.preventDefault();var w=+$('#ca-w').value,v=+$('#ca-v').value;if(!(w>0))return;
  var a=w/v,t=a<=10?'10 A':(a<=20?'20 A':'');
  $('#ca-r').innerHTML='<div class="resp"><b>'+a.toFixed(1).replace('.',',')+' A</b>'+(t?'Use tomada e plugue de <strong>'+t+'</strong>.':'Acima de 20 A o aparelho precisa de circuito exclusivo, sem tomada de uso geral. Consulte um eletricista.')+'</div>'});

/* ===== Representantes ===== */
var RD=$('#dados-reps');
if(RD){
  var R=JSON.parse(RD.textContent),canal=$('[role="tab"][aria-selected="true"]')?$('[role="tab"][aria-selected="true"]').getAttribute('data-canal'):'varejo',uf='';
  var NOMES=JSON.parse($('#dados-ufs').textContent),lista=$('#lista-reps'),tip=$('.mapa-tip');
  var svg=$('#mapa-br'),SVGNS='http://www.w3.org/2000/svg',AJ={RN:[2,-1],PB:[3,0],PE:[-6,1],AL:[1,1],SE:[-1,1],ES:[1,0],RJ:[1,2],GO:[-8,10],MG:[0,4],PI:[-2,8],MA:[0,4],SC:[2,0]};
  if(svg)$$('.uf',svg).forEach(function(p){var u=p.getAttribute('data-uf');if(u==='DF')return;var b=p.getBBox(),a=AJ[u]||[0,0],t=document.createElementNS(SVGNS,'text');
    t.setAttribute('x',b.x+b.width/2+a[0]);t.setAttribute('y',b.y+b.height/2+a[1]);t.setAttribute('class','uf-lbl');t.setAttribute('data-uf',u);t.textContent=u;if(b.width<22)t.style.fontSize='8px';svg.appendChild(t)});
  function doCanal(){return R.filter(function(r){return r.c===canal})}
  function pintar(){var por={};doCanal().forEach(function(r){por[r.u]=(por[r.u]||0)+1});
    $$('.uf').forEach(function(p){var u=p.getAttribute('data-uf'),n=por[u]||0;p.setAttribute('class','uf'+(n>=8?' n3':n>=3?' n2':n>=1?' n1':'')+(u===uf?' sel':''));p.setAttribute('aria-label',NOMES[u]+': '+n+(n===1?' representante':' representantes'));p.setAttribute('aria-pressed',String(u===uf))});
    $$('.uf-lbl').forEach(function(t){t.setAttribute('class','uf-lbl'+(t.getAttribute('data-uf')===uf?' sel':''))});
    $$('[role="tab"]').forEach(function(b){var c=b.getAttribute('data-canal');var s=$('small',b);if(s)s.textContent=R.filter(function(r){return r.c===c}).length})}
  function card(r){var tel=(r.t||'').replace(/\D/g,'');
    return '<div class="rep"><b>'+esc(r.n)+'</b><small>'+esc(r.p)+(r.r?' · '+esc(r.r):'')+'</small>'+(r.t?'<a href="tel:+55'+tel+'">'+esc(r.t)+'</a>':'')+(r.e?'<a href="mailto:'+esc(r.e)+'">'+esc(r.e)+'</a>':'')+(/^\d{2}9\d{8}$/.test(tel)?'<a href="https://wa.me/55'+tel+'" target="_blank" rel="noopener">Chamar no WhatsApp</a>':'')+'</div>'}
  function listar(q){var L=doCanal(),tit;
    if(q){q=norm(q);L=L.filter(function(r){return norm(r.n+' '+r.p+' '+r.r+' '+NOMES[r.u]).indexOf(q)>=0});tit='Busca: “'+esc($('#cidade-q').value)+'”'}
    else if(uf){L=L.filter(function(r){return r.u===uf});tit=esc(NOMES[uf])}
    else{lista.innerHTML='<div class="vazio"><b>Clique no seu estado</b>Selecione um estado no mapa para ver os representantes '+esc($('[role="tab"][aria-selected="true"]').textContent.replace(/\d+/g,'').trim())+' da região.</div>';return}
    lista.innerHTML='<div class="lista-cab"><h2>'+tit+'</h2><span>'+L.length+(L.length===1?' representante':' representantes')+'</span></div>'+
      (L.length?'<div class="reps">'+L.map(card).join('')+'</div>':'<div class="vazio"><b>Sem representante neste canal</b>Fale com a fábrica: <a href="'+CFG.TEL_LINK+'">'+CFG.TEL+'</a> ou pelo <a href="'+ROOT+'contato/">formulário comercial</a>.</div>');
    if(innerWidth<900)lista.scrollIntoView({behavior:'smooth',block:'start'})}
  function sel(u){uf=u;$('#cidade-q').value='';pintar();listar('');var s=new URLSearchParams(location.search);s.set('canal',canal);if(uf)s.set('uf',uf);history.replaceState(null,'','?'+s)}
  $$('.uf').forEach(function(p){p.addEventListener('click',function(){sel(p.getAttribute('data-uf'))});
    p.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();sel(p.getAttribute('data-uf'))}});
    p.addEventListener('mousemove',function(e){var b=p.closest('.mapa-w').getBoundingClientRect();tip.style.display='block';tip.style.left=(e.clientX-b.left)+'px';tip.style.top=(e.clientY-b.top)+'px';tip.textContent=p.getAttribute('aria-label')});
    p.addEventListener('mouseleave',function(){tip.style.display='none'})});
  var TABS=$$('[role="tab"]');TABS.forEach(function(b,i){b.addEventListener('keydown',function(e){var n=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:e.key==='Home'?0:e.key==='End'?TABS.length-1:null;if(n===null)return;e.preventDefault();var t=TABS[(n+TABS.length)%TABS.length];t.focus();t.click()})});
  TABS.forEach(function(b){b.addEventListener('click',function(){canal=b.getAttribute('data-canal');TABS.forEach(function(x){x.setAttribute('aria-selected',String(x===b));x.tabIndex=x===b?0:-1});var pn=$('#lista-reps');if(pn)pn.setAttribute('aria-labelledby',b.id);pintar();listar('');var s=new URLSearchParams();s.set('canal',canal);if(uf)s.set('uf',uf);history.replaceState(null,'','?'+s)})});
  $('#form-cidade').addEventListener('submit',function(e){e.preventDefault();var q=$('#cidade-q').value.trim();if(q){uf='';pintar();listar(q)}});
  var qs=new URLSearchParams(location.search);
  if(qs.get('canal')){var tb=$('[data-canal="'+qs.get('canal').replace(/\W/g,'')+'"]');if(tb){canal=qs.get('canal');$$('[role="tab"]').forEach(function(x){x.setAttribute('aria-selected',String(x===tb));x.tabIndex=x===tb?0:-1})}}
  if(qs.get('uf')&&NOMES[qs.get('uf')])uf=qs.get('uf');
  pintar();listar('');
}
})();
