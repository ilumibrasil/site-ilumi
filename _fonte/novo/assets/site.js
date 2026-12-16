/* ILUMI — site.js (sem dependências) */
(function(){
"use strict";
var CFG=window.ILUMI_CONFIG||{};
var ROOT=document.documentElement.getAttribute('data-root')||'/';
function $(s,r){return (r||document).querySelector(s)}
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
function norm(s){return String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function url(u){return /^https?:/.test(u||'')?u:ROOT+(u||'')}
function toast(t){var e=document.createElement('div');e.className='toast';e.setAttribute('role','status');e.textContent=t;document.body.appendChild(e);setTimeout(function(){e.remove()},2400)}
function json(n){json.c=json.c||{};if(!json.c[n])json.c[n]=fetch(ROOT+'assets/'+n).then(function(r){return r.json()});return json.c[n]}
var reduz=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* imagens: falha do Drive e fade ao carregar */
window.ie=window.ie||function(el){var a=el.getAttribute('data-alt');if(a){el.removeAttribute('data-alt');el.src=a;return}var d=document.createElement('div');d.className='sem-foto';d.textContent='Foto em breve';el.replaceWith(d)};
function marcaOk(root){$$('.card-img img:not(.selo)',root).forEach(function(im){if(im.complete&&im.naturalWidth)im.classList.add('ok');else{im.addEventListener('load',function(){im.classList.add('ok')});im.addEventListener('error',function(){im.classList.add('ok')})}})}
marcaOk();

/* WhatsApp */
function wa(msg){return CFG.WHATSAPP?'https://wa.me/'+CFG.WHATSAPP+'?text='+encodeURIComponent(msg):ROOT+'contato/'}
$$('[data-wa]').forEach(function(a){a.href=wa(a.getAttribute('data-wa'));if(CFG.WHATSAPP){a.target='_blank';a.rel='noopener'}});

/* ===== Cabeçalho ===== */
var hdr=$('#hdr');
function medidas(){if(!hdr)return;var r=hdr.getBoundingClientRect();document.documentElement.style.setProperty('--hdr-h',hdr.offsetHeight+'px');document.documentElement.style.setProperty('--nav-top',Math.max(r.bottom,0)+'px')}
/* rolagem: uma leitura de layout por quadro (requestAnimationFrame), não a cada evento */
var rolouPend=false;
function rolou(){if(hdr){hdr.classList.toggle('rolou',scrollY>8);medidas()}rolouPend=false}
addEventListener('scroll',function(){if(!rolouPend){rolouPend=true;requestAnimationFrame(rolou)}},{passive:true});addEventListener('resize',medidas);rolou();
$$('.has-dd').forEach(function(li){var b=$('.dd-btn',li);if(!b)return;
  b.addEventListener('click',function(e){e.stopPropagation();var ab=!li.classList.contains('aberto');$$('.has-dd.aberto').forEach(function(x){if(x!==li){x.classList.remove('aberto');$('.dd-btn',x).setAttribute('aria-expanded','false')}});li.classList.toggle('aberto',ab);b.setAttribute('aria-expanded',String(ab))});
  li.addEventListener('keydown',function(e){if(e.key==='Escape'){li.classList.remove('aberto');b.setAttribute('aria-expanded','false');b.focus()}})});
document.addEventListener('click',function(e){if(!e.target.closest('.has-dd'))$$('.has-dd.aberto').forEach(function(x){x.classList.remove('aberto');$('.dd-btn',x).setAttribute('aria-expanded','false')})});
var mb=$('#menu-btn'),nav=$('#nav');
function menu(a){medidas();nav.classList.toggle('aberto',a);mb.setAttribute('aria-expanded',String(a));mb.setAttribute('aria-label',a?'Fechar menu':'Abrir menu');document.body.classList.toggle('menu-aberto',a)}
if(mb&&nav){mb.addEventListener('click',function(){var a=!nav.classList.contains('aberto');menu(a);if(a){var f=$('.nav-a',nav);if(f)f.focus({preventScroll:true})}});
  /* celular: Esc fecha, tocar num link fecha, voltar para o desktop fecha */
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.classList.contains('aberto')){menu(false);mb.focus()}});
  nav.addEventListener('click',function(e){if(e.target.closest('a[href]')&&nav.classList.contains('aberto'))menu(false)});
  matchMedia('(min-width:1081px)').addEventListener('change',function(m){if(m.matches&&nav.classList.contains('aberto'))menu(false)})}

/* ===== Busca com sugestões ===== */
var IDX=null,TXT=null;
function indice(){if(IDX)return Promise.resolve(IDX);return json('busca.json').then(function(L){IDX=L.map(function(p){p.b=norm(p.c+' '+p.n+' '+(p.l?'linha '+p.l:'')+' '+p.k+' '+p.f);return p});return IDX})}
function texto(){if(TXT)return Promise.resolve(TXT);return json('busca-texto.json').then(function(t){TXT=t;return t})}
function procura(q){var t=norm(q).replace(/(\d)\s+(a|v)\b/g,'$1$2').trim().split(/\s+/).filter(function(w){return w.length>1||/\d/.test(w)});if(!t.length)return Promise.resolve([]);
  return Promise.all([indice(),texto().catch(function(){return {}})]).then(function(r){var L=r[0],T=r[1],qn=norm(q).replace(/(\d)\s+(a|v)\b/g,'$1$2').trim();
    var rx=t.map(function(w){return /^\d{1,2}$/.test(w)?new RegExp('(^|[^\\d,.])'+w+'($|[^\\d,.])'):null});
    var tem=function(str,w,i){return rx[i]?rx[i].test(str):str.indexOf(w)>=0};
    var res=[];L.forEach(function(p){var b=p.b,x=T[p.c]||'',s=0,ok=t.every(function(w,i){if(tem(b,w,i)){s+=3;return true}if(tem(x,w,i)){s+=1;return true}return false});
      if(!ok)return;var c=norm(p.c);if(c===qn)s+=100;else if(c.indexOf(qn)===0)s+=40;if(norm(p.n).indexOf(qn)>=0)s+=10;res.push([s,p])});
    res.sort(function(a,b){return b[0]-a[0]});return res.map(function(x){return x[1]})})}
function marca(txt,q){var t=esc(txt);norm(q).replace(/(\d)\s+(a|v)\b/g,'$1$2').split(/\s+/).filter(function(w){return w.length>2||/\d[av]$/.test(w)}).forEach(function(w){var i=norm(t).indexOf(w);if(i>=0)t=t.slice(0,i)+'<mark>'+t.slice(i,i+w.length)+'</mark>'+t.slice(i+w.length)});return t}
function itemHTML(p,q,i){return '<a class="sug-i" role="option" id="sug-'+i+'" href="'+url(p.u)+'"><span class="sug-th">'+(p.i?'<img src="'+esc(url(p.i))+'" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">':'')+'</span><span><b>'+marca(p.n,q)+'</b><small>Cód. '+marca(p.c,q)+(p.l?' · Linha '+esc(p.l):'')+' · '+esc(p.k||p.f)+'</small></span></a>'}
function atalhos(){var a=$$('.dd-cat').slice(0,8).map(function(x){return '<a href="'+x.getAttribute('href')+'">'+esc($('b',x).textContent)+'</a>'}).join('');return a?'<p class="sug-g">Categorias</p><div class="sug-chips">'+a+'</div>':''}
var ov=$('#busca-ov'),bq=$('#busca-q'),br=$('#busca-res'),focoAntes=null,seq=0;
function abrirBusca(q){if(!ov)return;focoAntes=document.activeElement;ov.hidden=false;document.body.style.overflow='hidden';if(q!=null)bq.value=q;bq.focus();buscar();indice();texto()}
function fecharBusca(){if(!ov||ov.hidden)return;ov.hidden=true;document.body.style.overflow='';if(focoAntes&&focoAntes.focus)focoAntes.focus()}
function buscar(){var q=bq.value.trim(),n=++seq;if(q.length<2){br.innerHTML=atalhos()+'<p class="sug-vazio">Digite o código, nome, linha ou uma característica, como “20 A”.</p>';bq.setAttribute('aria-expanded','false');return}
  procura(q).then(function(r){if(n!==seq)return;bq.setAttribute('aria-expanded','true');
    br.innerHTML=r.length?'<p class="sug-g">'+r.length+(r.length===1?' produto':' produtos')+'</p>'+r.slice(0,30).map(function(p,i){return itemHTML(p,q,i)}).join('')+(r.length>30?'<a class="sug-todos" href="'+ROOT+'produtos/?q='+encodeURIComponent(q)+'#catalogo">Ver todos os '+r.length+' resultados</a>':''):'<p class="sug-vazio">Nenhum produto para “'+esc(q)+'”. Tente o código ou outra palavra.</p>'})}
if(ov){$$('[data-busca]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();abrirBusca()})});
  bq.addEventListener('input',buscar);$('#busca-fechar').addEventListener('click',fecharBusca);
  ov.addEventListener('click',function(e){if(e.target===ov)fecharBusca()});
  ov.addEventListener('keydown',function(e){var as=$$('a',br);
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!as.length)return;e.preventDefault();var i=as.indexOf(document.activeElement);i=e.key==='ArrowDown'?Math.min(i+1,as.length-1):Math.max(i-1,-1);(i<0?bq:as[i]).focus()}
    if(e.key==='Enter'&&document.activeElement===bq&&as.length){e.preventDefault();as[0].click()}
    if(e.key==='Tab'){var f=$$('a[href],button,input',ov).filter(function(x){return x.offsetParent!==null});var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')fecharBusca();if(e.key==='/'&&!/input|textarea|select/i.test(document.activeElement.tagName)){e.preventDefault();abrirBusca()}})}
/* sugestões no próprio campo (home e comparador) */
$$('input[data-sugere]').forEach(function(inp){var box=document.createElement('div');box.className='sug';box.hidden=true;box.setAttribute('role','listbox');box.id='sug-'+Math.random().toString(36).slice(2,7);inp.setAttribute('aria-controls',box.id);
  (inp.closest('.busca-g,.campo-busca')||inp.parentNode).appendChild(box);var n=0,modo=inp.getAttribute('data-sugere');
  inp.addEventListener('focus',function(){indice();texto()});
  inp.addEventListener('input',function(){var q=inp.value.trim(),k=++n;if(q.length<2){box.hidden=true;inp.setAttribute('aria-expanded','false');return}
    procura(q).then(function(r){if(k!==n)return;box.hidden=false;inp.setAttribute('aria-expanded','true');
      box.innerHTML=r.length?r.slice(0,7).map(function(p,i){return itemHTML(p,q,i)}).join('')+(modo!=='cmp'&&r.length>7?'<a class="sug-todos" href="'+ROOT+'produtos/?q='+encodeURIComponent(q)+'#catalogo">Ver os '+r.length+' resultados</a>':''):'<p class="sug-vazio">Nenhum produto encontrado.</p>';
      if(modo==='cmp')$$('.sug-i',box).forEach(function(a,i){a.addEventListener('click',function(e){e.preventDefault();cmpAdd(r[i].c);inp.value='';box.hidden=true})})})});
  inp.addEventListener('keydown',function(e){var as=$$('a',box);if(e.key==='ArrowDown'&&as.length){e.preventDefault();as[0].focus()}if(e.key==='Escape'){box.hidden=true}});
  box.addEventListener('keydown',function(e){var as=$$('a',box),i=as.indexOf(document.activeElement);if(e.key==='ArrowDown'){e.preventDefault();(as[i+1]||as[i]).focus()}if(e.key==='ArrowUp'){e.preventDefault();(i>0?as[i-1]:inp).focus()}if(e.key==='Escape'){box.hidden=true;inp.focus()}});
  document.addEventListener('click',function(e){if(!box.contains(e.target)&&e.target!==inp)box.hidden=true})});
$$('form[data-busca-form]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();var q=$('input',f).value.trim();if(!q)return abrirBusca();location.href=ROOT+'produtos/?q='+encodeURIComponent(q)+'#catalogo'})});

/* ===== Comparador ===== */
var CK='ilumi-cmp';
function cmpLista(){try{return JSON.parse(localStorage.getItem(CK)||'[]')}catch(e){return []}}
function cmpSalva(l){try{localStorage.setItem(CK,JSON.stringify(l))}catch(e){}cmpPinta()}
function cmpAdd(c){var l=cmpLista();if(l.indexOf(c)>=0)return;if(l.length>=4){toast('Compare até 4 produtos');return}l.push(c);cmpSalva(l);toast('Adicionado ao comparador')}
function cmpTira(c){cmpSalva(cmpLista().filter(function(x){return x!==c}))}
function cmpPinta(){var l=cmpLista(),bar=$('#cmp-bar');
  $$('[data-cmp]').forEach(function(b){var on=l.indexOf(b.getAttribute('data-cmp'))>=0;b.setAttribute('aria-pressed',String(on));var s=$('span:not(.sr)',b);if(s&&b.classList.contains('lnk-btn'))s.textContent=on?'No comparador':'Comparar'});
  var naPagina=!!$('#cmp-tab');
  if(bar){bar.hidden=!l.length||naPagina;document.body.classList.toggle('com-cmp',!bar.hidden);
    if(l.length)indice().then(function(L){$('#cmp-itens').innerHTML=l.map(function(c){var p=L.filter(function(x){return x.c===c})[0]||{c:c,n:c};return '<span class="cmp-it" title="'+esc(p.n)+'">'+(p.i?'<img src="'+esc(url(p.i))+'" alt="'+esc(p.n)+'" referrerpolicy="no-referrer">':'')+'<button type="button" data-tira="'+esc(c)+'" aria-label="Remover '+esc(p.n)+'">×</button></span>'}).join('');
      $$('[data-tira]',bar).forEach(function(b){b.addEventListener('click',function(){cmpTira(b.getAttribute('data-tira'))})});$('#cmp-ir').textContent='Comparar ('+l.length+')'})}
  if(naPagina)cmpTabela()}
document.addEventListener('click',function(e){var b=e.target.closest('[data-cmp]');if(!b)return;e.preventDefault();var c=b.getAttribute('data-cmp');if(cmpLista().indexOf(c)>=0)cmpTira(c);else cmpAdd(c)});
var cl=$('#cmp-limpar');if(cl)cl.addEventListener('click',function(){cmpSalva([])});
function cmpTabela(){var box=$('#cmp-tab'),l=cmpLista();if(!l.length){box.innerHTML='<p class="nota">Nenhum produto selecionado ainda. Use o campo acima ou o botão “Comparar” no catálogo.</p>';return}
  json('fichas.json').then(function(F){var ps=l.map(function(c){return F[c]?{c:c,f:F[c]}:null}).filter(Boolean),nomes=[];
    ps.forEach(function(p){p.f.r.forEach(function(r){if(r[1]&&nomes.indexOf(r[0])<0)nomes.push(r[0])})});
    var h='<table class="cmp-t"><thead><tr><th scope="row"><span class="sr">Produto</span></th>'+ps.map(function(p){return '<td><div class="cmp-p">'+(p.f.i?'<img src="'+esc(url(p.f.i))+'" alt="" referrerpolicy="no-referrer">':'')+'<a href="'+url(p.f.u)+'">'+esc(p.f.n)+'</a><small class="nota">Cód. '+esc(p.c)+'</small><button type="button" class="lnk-btn" data-tira-t="'+esc(p.c)+'">Remover</button></div></td>'}).join('')+'</tr></thead><tbody>';
    nomes.forEach(function(n){var v=ps.map(function(p){var r=p.f.r.filter(function(x){return x[0]===n})[0];return r?r[1]:''});var dif=v.some(function(x){return x!==v[0]});
      h+='<tr'+(dif?' class="dif"':'')+'><th scope="row">'+esc(n)+'</th>'+v.map(function(x){return '<td>'+(x?esc(x):'—')+'</td>'}).join('')+'</tr>'});
    box.innerHTML=h+'</tbody></table>';$$('[data-tira-t]',box).forEach(function(b){b.addEventListener('click',function(){cmpTira(b.getAttribute('data-tira-t'))})})})}
cmpPinta();

/* ===== Catálogo com filtros ===== */
var cat=$('#catalogo');
if(cat){(function(){
  var esc0=cat.getAttribute('data-escopo'),grade=$('#grade'),corpo=$('#filtros-corpo'),LIM=24,lim=LIM,dados=[],sel={},q='',ordem='';
  var FAC=[['f','Categoria'],['l','Linha'],['k','Tipo'],['a','Corrente'],['t','Tensão'],['cor','Cor'],['z','Certificação']];
  var qs=new URLSearchParams(location.search);if(qs.get('q')){q=qs.get('q');$('#cat-q').value=q}
  FAC.forEach(function(f){var v=qs.get(f[0]);if(v)sel[f[0]]=v.split('|')});
  function val(p,k){if(k==='cor')return p.cs&&p.cs.length?p.cs:[];if(k==='z')return p.z?['Certificado INMETRO']:['Sem certificação INMETRO'];return p[k]?[p[k]]:[]}
  function casa(p,ign){for(var k in sel){if(k===ign||!sel[k].length)continue;var vs=val(p,k);if(!sel[k].some(function(x){return vs.indexOf(x)>=0}))return false}
    if(q){var b=p._b;return norm(q).split(/\s+/).every(function(w){return b.indexOf(w)>=0})}return true}
  function cardJS(p){var cores='';if(p.v&&p.v.length)cores='<span class="cores">'+p.v.slice(0,6).map(function(v){return '<a href="'+url(v[2])+'" class="bol" style="background:'+v[3]+'" title="'+esc(v[1])+' · Cód. '+esc(v[0])+'"><span class="sr">'+esc(p.n+' '+v[1])+'</span></a>'}).join('')+'</span>';
    var meta=[p.l?'Linha '+p.l:p.f,p.k!=='Outros'?p.k:''].filter(Boolean).join(' · ');
    return '<article class="card"><div class="card-img">'+(p.i?'<img src="'+esc(url(p.i))+'" alt="'+esc(p.n)+' ILUMI Cód. '+esc(p.c)+'" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="ie(this)">':'<div class="sem-foto">Foto em breve</div>')+(p.z?'<img class="selo" src="'+ROOT+'assets/selo-inmetro.png" alt="Certificado INMETRO" width="64" height="42" loading="lazy">':'')+'</div>'+
      '<div class="card-c"><p class="card-meta">'+esc(meta)+'</p><h3 class="card-n"><a class="card-link" href="'+url(p.u)+'">'+esc(p.n)+'</a></h3><p class="card-ref">Cód. '+esc(p.c)+'</p>'+(p.s&&p.s.length?'<ul class="card-sp">'+p.s.map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ul>':'')+
      '<div class="card-pe">'+cores+'<span class="card-ver" aria-hidden="true">Ver detalhes</span></div></div><button type="button" class="card-cmp" data-cmp="'+esc(p.c)+'" aria-pressed="false" title="Comparar"><span class="sr">Comparar '+esc(p.n)+'</span>'+($('.card-cmp svg')?$('.card-cmp svg').outerHTML:'+')+'</button></article>'}
  function facetas(){var h='';FAC.forEach(function(f){var k=f[0];if(esc0.indexOf('cat:')===0&&k==='f')return;if(esc0.indexOf('lin:')===0&&k==='l')return;
      var cont={},tot={};dados.forEach(function(p){val(p,k).forEach(function(v){tot[v]=(tot[v]||0)+1;if(casa(p,k))cont[v]=(cont[v]||0)+1})});
      var vs=Object.keys(tot);if(vs.length<2)return;
      if(k==='a'||k==='t')vs.sort(function(a,b){return parseFloat(a)-parseFloat(b)});else if(k!=='f'&&k!=='l')vs.sort(function(a,b){return tot[b]-tot[a]});
      var s=sel[k]||[];h+='<fieldset class="fg"><legend>'+f[1]+'</legend><div>'+vs.map(function(v,i){var n=cont[v]||0,on=s.indexOf(v)>=0;
        return '<label class="op'+(k==='cor'?' sw-op':'')+'"'+(n||on?'':' data-zero')+(i>=8&&!on?' data-extra hidden':'')+'><input type="checkbox" data-k="'+k+'" value="'+esc(v)+'"'+(on?' checked':'')+'>'+(k==='cor'?'<i style="background:'+({Branco:'#fff',Preto:'#1B1D1C',Cinza:'#8C918E',Bege:'#D8C8A6',Azul:'#1F5FBF',Vermelho:'#C62828',Amarelo:'#F2C200',Verde:'#25AE13',Transparente:'#eef3f0',Marrom:'#6B4A2E',Grafite:'#4A4F4C',Dourado:'#C9A44C'}[v]||'#ccc')+'"></i>':'')+'<span>'+esc(v)+'</span><span class="q">'+n+'</span></label>'}).join('')+'</div>'+(vs.length>8?'<button type="button" class="fg-mais">Mostrar mais</button>':'')+'</fieldset>'});
    corpo.innerHTML=h;
    $$('input',corpo).forEach(function(i){i.addEventListener('change',function(){var k=i.getAttribute('data-k'),s=sel[k]=sel[k]||[];if(i.checked)s.push(i.value);else sel[k]=s.filter(function(x){return x!==i.value});lim=LIM;render(true)})});
    $$('.fg-mais',corpo).forEach(function(b){b.addEventListener('click',function(){var ex=$$('[data-extra]',b.parentNode),mostra=ex.some(function(x){return x.hidden});ex.forEach(function(x){x.hidden=!mostra});b.textContent=mostra?'Mostrar menos':'Mostrar mais'})})}
  function render(facs){var r=dados.filter(function(p){return casa(p)});
    if(ordem==='nome')r.sort(function(a,b){return a.n.localeCompare(b.n,'pt')});else if(ordem==='ref')r.sort(function(a,b){return a.c.localeCompare(b.c,'pt',{numeric:true})});
    grade.innerHTML=r.slice(0,lim).map(cardJS).join('');marcaOk(grade);cmpPinta();
    $('#cat-n').innerHTML='<b>'+r.length+'</b> '+(r.length===1?'modelo':'modelos');$$('[data-total]').forEach(function(x){x.textContent=r.length});
    $('#cat-vazio').hidden=r.length>0;var m=$('#cat-mais');m.hidden=r.length<=lim;m.textContent='Mostrar mais ('+(r.length-lim)+')';
    var at='',n=0;for(var k in sel)sel[k].forEach(function(v){n++;at+='<button type="button" class="ativo-f" data-k="'+k+'" data-v="'+esc(v)+'">'+esc(v)+'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>'});
    if(q){n++;at+='<button type="button" class="ativo-f" data-q>“'+esc(q)+'”<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>'}
    $('#ativos').innerHTML=at;var nf=$('[data-nf]');if(nf){nf.hidden=!n;nf.textContent=n}
    $$('.ativo-f').forEach(function(b){b.addEventListener('click',function(){if(b.hasAttribute('data-q')){q='';$('#cat-q').value=''}else{var k=b.getAttribute('data-k');sel[k]=sel[k].filter(function(x){return x!==b.getAttribute('data-v')})}lim=LIM;render(true)})});
    if(facs)facetas();
    var u=new URLSearchParams();for(var k2 in sel)if(sel[k2].length)u.set(k2,sel[k2].join('|'));if(q)u.set('q',q);history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:'')+location.hash)}
  json('catalogo.json').then(function(L){dados=L.filter(function(p){return esc0==='todos'||(esc0.indexOf('cat:')===0&&p.f===esc0.slice(4))||(esc0.indexOf('lin:')===0&&p.l===esc0.slice(4))});
    dados.forEach(function(p){p._b=norm([p.n,p.c,p.l,p.k,p.f,(p.s||[]).join(' '),(p.v||[]).map(function(v){return v[0]+' '+v[1]}).join(' ')].join(' '))});render(true)});
  var tq;$('#cat-q').addEventListener('input',function(e){clearTimeout(tq);tq=setTimeout(function(){q=e.target.value.trim();lim=LIM;render(true)},180)});
  $('#cat-ordem').addEventListener('change',function(e){ordem=e.target.value;render(false)});
  $('#cat-mais').addEventListener('click',function(){lim+=LIM;render(false)});
  $$('[data-limpar]').forEach(function(b){b.addEventListener('click',function(){sel={};q='';$('#cat-q').value='';lim=LIM;render(true)})});
  var fl=$('#filtros'),fundo=document.createElement('div');fundo.className='filtros-fundo';document.body.appendChild(fundo);
  function painel(ab){fl.classList.toggle('aberto',ab);fundo.classList.toggle('on',ab);document.body.style.overflow=ab?'hidden':''}
  $$('[data-abrir-filtros]').forEach(function(b){b.addEventListener('click',function(){painel(true)})});
  $$('[data-fechar-filtros]').forEach(function(b){b.addEventListener('click',function(){painel(false)})});fundo.addEventListener('click',function(){painel(false)});
  $$('[data-filtro]').forEach(function(a){a.addEventListener('click',function(){var kv=a.getAttribute('data-filtro').split('=');sel={};sel[kv[0]]=[kv[1]];lim=LIM;render(true)})});
})()}

/* ===== Produto ===== */
var FOTOS=$('#fotos-pp')?JSON.parse($('#fotos-pp').textContent):[],fi=0;
$$('[data-foto]').forEach(function(b,i){b.addEventListener('click',function(){fi=i;var im=$('#foto-pri img');if(im){im.src=b.getAttribute('data-foto');im.setAttribute('data-alt',b.getAttribute('data-foto-alt')||'')}var d=$('#dl-foto');if(d&&b.getAttribute('data-dl'))d.href=b.getAttribute('data-dl');$$('[data-foto]').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))})})});
var zd=$('#zoom');
if(zd&&FOTOS.length){var zi=$('#zoom-img'),zp=$('.zoom-palco',zd);
  function zMostra(){zi.src=url(FOTOS[fi]);zp.classList.remove('z')}
  function zAbre(){zMostra();if(zd.showModal)zd.showModal();else zd.setAttribute('open','')}
  $$('[data-zoom]').forEach(function(b){b.addEventListener('click',zAbre)});var pal=$('#foto-pri');if(pal)pal.addEventListener('click',function(e){if(!e.target.closest('button'))zAbre()});
  $$('[data-zoom-fechar]').forEach(function(b){b.addEventListener('click',function(){zd.close()})});
  $$('[data-zoom-ir]').forEach(function(b){b.addEventListener('click',function(){fi=(fi+ +b.getAttribute('data-zoom-ir')+FOTOS.length)%FOTOS.length;zMostra()})});
  zp.addEventListener('click',function(e){var r=zi.getBoundingClientRect();zi.style.transformOrigin=((e.clientX-r.left)/r.width*100)+'% '+((e.clientY-r.top)/r.height*100)+'%';zp.classList.toggle('z')});
  zp.addEventListener('mousemove',function(e){if(!zp.classList.contains('z'))return;var r=zp.getBoundingClientRect();zi.style.transformOrigin=((e.clientX-r.left)/r.width*100)+'% '+((e.clientY-r.top)/r.height*100)+'%'});
  zd.addEventListener('keydown',function(e){if(e.key==='ArrowRight'||e.key==='ArrowLeft'){fi=(fi+(e.key==='ArrowRight'?1:-1)+FOTOS.length)%FOTOS.length;zMostra()}})}
$$('[data-copiar]').forEach(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-copiar');(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){toast('Código '+t+' copiado')},function(){toast('Código: '+t)})})});
$$('[data-share]').forEach(function(b){b.addEventListener('click',function(){var d={title:document.title,text:b.getAttribute('data-share-txt'),url:location.href};
  if(navigator.share)navigator.share(d).catch(function(){});else(navigator.clipboard?navigator.clipboard.writeText(location.href):Promise.reject()).then(function(){toast('Link copiado')},function(){toast(location.href)})})});
$$('[data-share-wa]').forEach(function(a){a.href='https://wa.me/?text='+encodeURIComponent(a.getAttribute('data-share-wa')+' '+location.href)});
$$('[data-imprimir]').forEach(function(b){b.addEventListener('click',function(){print()})});
/* ficha técnica em PDF: o mesmo gerador do Banco de Produtos, carregado só no clique */
$$('[data-ficha]').forEach(function(b){b.addEventListener('click',function(){var dd=$('#ficha-dados');if(!dd)return;var r=JSON.parse(dd.textContent);
  function vai(){window.ILUMI_FICHA(r,b)}if(window.ILUMI_FICHA)return vai();var s=document.createElement('script');s.src=ROOT+'assets/ficha.js';s.onload=vai;document.head.appendChild(s)})});
var ppn=$$('.pp-nav a');if(ppn.length&&'IntersectionObserver' in window){var secs=ppn.map(function(a){return $(a.getAttribute('href'))}).filter(Boolean);
  var io2=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)ppn.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id)})})},{rootMargin:'-40% 0px -55% 0px'});secs.forEach(function(s){io2.observe(s)})}

/* ===== Home: apresentação das linhas ===== */
var hs=$$('.hs');
if(hs.length>1){var hi=0,pausa=reduz,tm;
  function hsIr(i){hi=(i+hs.length)%hs.length;hs.forEach(function(x,j){x.classList.toggle('on',j===hi)});$$('.hs-leg').forEach(function(x,j){x.classList.toggle('on',j===hi)});$$('.hs-dot').forEach(function(x,j){if(j===hi)x.setAttribute('aria-current','true');else x.removeAttribute('aria-current')});var im=$('img',hs[hi]);if(im)im.loading='eager'}
  function hsAuto(){clearInterval(tm);if(!pausa)tm=setInterval(function(){hsIr(hi+1)},6000)}
  $$('.hs-dot').forEach(function(d){d.addEventListener('click',function(){hsIr(+d.getAttribute('data-ir'));hsAuto()})});
  var hp=$('.hs-pausa');if(hp){hp.setAttribute('aria-pressed',String(pausa));hp.addEventListener('click',function(){pausa=!pausa;hp.setAttribute('aria-pressed',String(pausa));hp.setAttribute('aria-label',pausa?'Continuar apresentação':'Pausar apresentação');hsAuto()})}
  hsAuto()}
/* vitrines e trilhos */
$$('.vt-tabs').forEach(function(tl){var ts=$$('[role="tab"]',tl);ts.forEach(function(t,i){t.addEventListener('click',function(){ts.forEach(function(x){var s=x===t;x.setAttribute('aria-selected',String(s));x.tabIndex=s?0:-1;$('#'+x.getAttribute('aria-controls')).hidden=!s})});
  t.addEventListener('keydown',function(e){var n=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:null;if(n===null)return;e.preventDefault();var o=ts[(n+ts.length)%ts.length];o.focus();o.click()})})});
$$('[data-trilho]').forEach(function(b){b.addEventListener('click',function(){var t=$$('.trilho',b.closest('.trilho-w')).filter(function(x){return !x.hidden})[0];if(t)t.scrollBy({left:+b.getAttribute('data-trilho')*t.clientWidth*.8,behavior:reduz?'auto':'smooth'})})});
/* painéis das linhas */
$$('.paineis').forEach(function(w){var ps=$$('.painel',w);function at(p){ps.forEach(function(x){x.classList.toggle('ativo',x===p)})}
  ps.forEach(function(p){p.addEventListener('mouseenter',function(){at(p)});p.addEventListener('focus',function(){at(p)});p.addEventListener('click',function(e){if(!p.classList.contains('ativo')){e.preventDefault();at(p)}})})});

/* ===== 3D (página de linha) ===== */
var palco=$('#palco');
if(palco){var fr=null,mv=null,mvP=null;
  function carregaMV(){if(!mvP){mvP=new Promise(function(ok,err){var s=document.createElement('script');s.type='module';s.src=ROOT+'assets/3d/model-viewer.min.js';s.onload=ok;s.onerror=err;document.head.appendChild(s)}).then(function(){return customElements.whenDefined('model-viewer')}).then(function(){customElements.get('model-viewer').meshoptDecoderLocation=ROOT+'assets/3d/meshopt_decoder.js'})}return mvP}
  function capaSai(){var c=$('.palco-capa',palco);if(c)c.classList.add('sai')}
  function c3d(u){if(/\.glb(\?|$)/i.test(u)){if(fr){fr.remove();fr=null}carregaMV().then(function(){if(!mv){mv=document.createElement('model-viewer');var A={'camera-controls':'','touch-action':'pan-y','auto-rotate':'','auto-rotate-delay':'2500','rotation-per-second':'16deg','interaction-prompt':'none','tone-mapping':'neutral','exposure':'0.65','environment-image':'neutral','shadow-intensity':'0.8','shadow-softness':'1','camera-orbit':'-28deg 78deg auto','alt':'Modelo 3D interativo ILUMI'};for(var k in A)mv.setAttribute(k,A[k]);mv.style.opacity='0';mv.addEventListener('load',function(){mv.model.materials.forEach(function(m){try{var b=m.pbrMetallicRoughness.baseColorFactor;if(/white/i.test(m.name)||(m.name==='monobloco-capa'&&b[0]+b[1]+b[2]>=.6)){m.pbrMetallicRoughness.setBaseColorFactor([0.74,0.75,0.74,1]);m.pbrMetallicRoughness.setRoughnessFactor(0.55)}}catch(e){}});mv.style.opacity='1';capaSai()});palco.insertBefore(mv,palco.firstChild)}mv.src=url(u)});return}
    if(mv){mv.remove();mv=null}if(!fr){fr=document.createElement('iframe');fr.title='Modelo 3D interativo ILUMI';fr.setAttribute('allow','fullscreen; xr-spatial-tracking');palco.insertBefore(fr,palco.firstChild)}fr.style.opacity='0';fr.onload=function(){setTimeout(function(){fr.style.opacity='1';capaSai()},900)};fr.src=u}
  var auto=function(){c3d(palco.getAttribute('data-3d'))};var cp=$('.palco-capa',palco);if(cp)cp.addEventListener('click',auto);
  if('IntersectionObserver' in window){var io3=new IntersectionObserver(function(es){if(es[0].isIntersecting){io3.disconnect();(window.requestIdleCallback?requestIdleCallback(auto,{timeout:1500}):setTimeout(auto,600))}},{rootMargin:'200px'});io3.observe(palco)}else auto()}

/* ===== Sobre: linha do tempo ===== */
var tli=$$('.tl-i');tli.forEach(function(li,i){var b=$('.tl-ano',li);b.addEventListener('click',function(){tli.forEach(function(x){var s=x===li;x.classList.toggle('on',s);$('.tl-ano',x).setAttribute('aria-expanded',String(s))})});
  b.addEventListener('keydown',function(e){var n=e.key==='ArrowRight'||e.key==='ArrowDown'?i+1:e.key==='ArrowLeft'||e.key==='ArrowUp'?i-1:null;if(n===null)return;e.preventDefault();var o=tli[(n+tli.length)%tli.length];$('.tl-ano',o).focus();$('.tl-ano',o).click()})});

/* ===== Calculadoras ===== */
var ca=$('#calc-a');
if(ca)ca.addEventListener('submit',function(e){e.preventDefault();var w=+$('#ca-w').value,v=+$('#ca-v').value;if(!(w>0))return;var a=w/v,t=a<=10?'10 A':(a<=20?'20 A':'');
  $('#ca-r').innerHTML='<div class="resp"><b>'+a.toFixed(1).replace('.',',')+' A</b>'+(t?'<span>Use tomada e plugue de <strong>'+t+'</strong>.</span>':'<span>Acima de 20 A o aparelho precisa de circuito exclusivo, sem tomada de uso geral. Consulte um eletricista.</span>')+'</div>'});
var ct=$('#calc-t');
if(ct){var CC=[],NOME={sala:'Sala',quarto:'Quarto',cozinha:'Cozinha',servico:'Área de serviço',banheiro:'Banheiro',varanda:'Varanda',outro:'Outro cômodo'};
  /* NBR 5410, 9.5.2 — quantidades mínimas */
  function regra(t,c,l){var p=2*(c+l),a=c*l,tug;
    if(t==='sala'||t==='quarto')tug=Math.ceil(p/5);else if(t==='cozinha'||t==='servico')tug=Math.ceil(p/3.5);else if(t==='banheiro'||t==='varanda')tug=1;else tug=a<=6?1:Math.ceil(p/5);
    return {tug:Math.max(tug,1),luz:1,va:a<=6?100:100+60*Math.floor((a-6)/4)}}
  function pinta(){var lst=$('#ct-lista');$('#ct-limpar').hidden=!CC.length;if(!CC.length){lst.innerHTML='<p class="nota">Adicione os cômodos para ver o total.</p>';return}
    var T=0,L=0;lst.innerHTML='<ul class="ct-l">'+CC.map(function(x,i){T+=x.r.tug;L+=x.r.luz;return '<li><span>'+NOME[x.t]+'<small>'+x.c.toString().replace('.',',')+' × '+x.l.toString().replace('.',',')+' m · iluminação mínima '+x.r.va+' VA</small></span><span>'+x.r.tug+(x.r.tug>1?' tomadas':' tomada')+' · '+x.r.luz+' ponto de luz<button type="button" class="ct-x" data-i="'+i+'" aria-label="Remover cômodo">✕</button></span></li>'}).join('')+'</ul><div class="ct-tot"><div><b>'+T+'</b><span>tomadas de uso geral (mínimo)</span></div><div><b>'+L+'</b><span>pontos de luz com interruptor (mínimo)</span></div></div><a class="btn btn-pri" style="margin-top:16px" href="'+ROOT+'produtos/interruptores-e-tomadas/">Ver tomadas e interruptores</a>';
    $$('.ct-x',lst).forEach(function(b){b.addEventListener('click',function(){CC.splice(+b.getAttribute('data-i'),1);pinta()})})}
  ct.addEventListener('submit',function(e){e.preventDefault();var t=$('#ct-tipo').value,c=parseFloat(String($('#ct-c').value).replace(',','.')),l=parseFloat(String($('#ct-l').value).replace(',','.'));if(!(c>0&&l>0))return;CC.push({t:t,c:c,l:l,r:regra(t,c,l)});pinta();ct.reset();$('#ct-tipo').focus()});
  $('#ct-limpar').addEventListener('click',function(){CC=[];pinta()})}

/* ===== Central de documentos ===== */
var dq=$('#dc-q');
if(dq)dq.addEventListener('input',function(){var q=norm(dq.value).trim(),n=0;$$('.dc-g').forEach(function(g){var k=0;$$('li',g).forEach(function(li){var ok=!q||li.getAttribute('data-t').indexOf(q)>=0;li.hidden=!ok;if(ok)k++});g.hidden=!k;g.open=!!q&&k>0;n+=k});$('#dc-vazio').hidden=n>0});

/* ===== Newsletter ===== */
$$('form[data-news]').forEach(function(f){f.addEventListener('submit',function(e){var msg=$('.form-msg',f);if(CFG.NEWSLETTER_ACTION){f.action=CFG.NEWSLETTER_ACTION;f.method='post';return}e.preventDefault();if(msg)msg.textContent='Obrigado! Seu cadastro foi recebido.';f.reset()})});

/* ===== Representantes ===== */
var RD=$('#dados-reps');
if(RD){
  var R=JSON.parse(RD.textContent),TABS=$$('.canais [role="tab"]'),canal=TABS.filter(function(b){return b.getAttribute('aria-selected')==='true'})[0].getAttribute('data-canal'),uf='';
  var NOMES=JSON.parse($('#dados-ufs').textContent),lista=$('#lista-reps'),tip=$('.mapa-tip'),svg=$('#mapa-br'),SVGNS='http://www.w3.org/2000/svg',AJ={RN:[2,-1],PB:[3,0],PE:[-6,1],AL:[1,1],SE:[-1,1],ES:[1,0],RJ:[1,2],GO:[-8,10],MG:[0,4],PI:[-2,8],MA:[0,4],SC:[2,0]};
  if(svg)$$('.uf',svg).forEach(function(p){var u=p.getAttribute('data-uf');if(u==='DF')return;var b=p.getBBox(),a=AJ[u]||[0,0],t=document.createElementNS(SVGNS,'text');t.setAttribute('x',b.x+b.width/2+a[0]);t.setAttribute('y',b.y+b.height/2+a[1]);t.setAttribute('class','uf-lbl');t.setAttribute('data-uf',u);t.textContent=u;if(b.width<22)t.style.fontSize='8px';svg.appendChild(t)});
  function doCanal(){return R.filter(function(r){return r.c===canal})}
  function pintar(){var por={};doCanal().forEach(function(r){por[r.u]=(por[r.u]||0)+1});
    $$('.uf').forEach(function(p){var u=p.getAttribute('data-uf'),n=por[u]||0;p.setAttribute('class','uf'+(n>=8?' n3':n>=3?' n2':n>=1?' n1':'')+(u===uf?' sel':''));p.setAttribute('aria-label',NOMES[u]+': '+n+(n===1?' representante':' representantes'));p.setAttribute('aria-pressed',String(u===uf))});
    $$('.uf-lbl').forEach(function(t){t.setAttribute('class','uf-lbl'+(t.getAttribute('data-uf')===uf?' sel':''))});
    TABS.forEach(function(b){var c=b.getAttribute('data-canal'),s=$('small',b);if(s)s.textContent=R.filter(function(r){return r.c===c}).length})}
  function card(r){var tel=(r.t||'').replace(/\D/g,'');return '<div class="rep"><b>'+esc(r.n)+'</b><small>'+esc(r.p)+(r.r?' · '+esc(r.r):'')+'</small>'+(r.t?'<a href="tel:+55'+tel+'">'+esc(r.t)+'</a>':'')+(r.e?'<a href="mailto:'+esc(r.e)+'">'+esc(r.e)+'</a>':'')+(/^\d{2}9\d{8}$/.test(tel)?'<a href="https://wa.me/55'+tel+'" target="_blank" rel="noopener">Chamar no WhatsApp</a>':'')+'</div>'}
  function listar(q){var L=doCanal(),tit;
    if(q){q=norm(q);L=L.filter(function(r){return norm(r.n+' '+r.p+' '+r.r+' '+NOMES[r.u]).indexOf(q)>=0});tit='Busca: “'+esc($('#cidade-q').value)+'”'}
    else if(uf){L=L.filter(function(r){return r.u===uf});tit=esc(NOMES[uf])}
    else{lista.innerHTML='<div class="vazio"><b>Clique no seu estado</b>Selecione um estado no mapa para ver os representantes da região.</div>';return}
    lista.innerHTML='<div class="lista-cab"><h2>'+tit+'</h2><span>'+L.length+(L.length===1?' representante':' representantes')+'</span></div>'+(L.length?'<div class="reps">'+L.map(card).join('')+'</div>':'<div class="vazio"><b>Sem representante neste canal</b>Fale com a fábrica: <a href="'+CFG.TEL_LINK+'">'+CFG.TEL+'</a> ou pelo <a href="'+ROOT+'contato/">formulário comercial</a>.</div>');
    if(innerWidth<900)lista.scrollIntoView({behavior:reduz?'auto':'smooth',block:'start'})}
  function sel(u){uf=u;$('#cidade-q').value='';pintar();listar('');var s=new URLSearchParams(location.search);s.set('canal',canal);if(uf)s.set('uf',uf);history.replaceState(null,'','?'+s)}
  $$('.uf').forEach(function(p){p.addEventListener('click',function(){sel(p.getAttribute('data-uf'))});p.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();sel(p.getAttribute('data-uf'))}});
    p.addEventListener('mousemove',function(e){var b=p.closest('.mapa-w').getBoundingClientRect();tip.style.display='block';tip.style.left=(e.clientX-b.left)+'px';tip.style.top=(e.clientY-b.top)+'px';tip.textContent=p.getAttribute('aria-label')});p.addEventListener('mouseleave',function(){tip.style.display='none'})});
  TABS.forEach(function(b,i){b.addEventListener('keydown',function(e){var n=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:e.key==='Home'?0:e.key==='End'?TABS.length-1:null;if(n===null)return;e.preventDefault();var t=TABS[(n+TABS.length)%TABS.length];t.focus();t.click()});
    b.addEventListener('click',function(){canal=b.getAttribute('data-canal');TABS.forEach(function(x){x.setAttribute('aria-selected',String(x===b));x.tabIndex=x===b?0:-1});lista.setAttribute('aria-labelledby',b.id);pintar();listar('');var s=new URLSearchParams();s.set('canal',canal);if(uf)s.set('uf',uf);history.replaceState(null,'','?'+s)})});
  $('#form-cidade').addEventListener('submit',function(e){e.preventDefault();var q=$('#cidade-q').value.trim();if(q){uf='';pintar();listar(q)}});
  var qs2=new URLSearchParams(location.search);if(qs2.get('canal')){var tb=TABS.filter(function(x){return x.getAttribute('data-canal')===qs2.get('canal')})[0];if(tb){canal=qs2.get('canal');TABS.forEach(function(x){x.setAttribute('aria-selected',String(x===tb));x.tabIndex=x===tb?0:-1})}}
  if(qs2.get('uf')&&NOMES[qs2.get('uf')])uf=qs2.get('uf');pintar();listar('')}

/* ===== Animações ao rolar ===== */
var rv=$$('.rv');if(rv.length){if(reduz||!('IntersectionObserver' in window))rv.forEach(function(x){x.classList.add('in')});
  else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});rv.forEach(function(x){io.observe(x)})}}
})();
/* barra de categorias: setas, arrastar com o mouse e roda do mouse na horizontal */
(function(){document.querySelectorAll('.abas-t').forEach(function(t){var w=t.parentElement;
  var e=document.createElement('button'),d=document.createElement('button');e.type=d.type='button';e.className='abas-s e';d.className='abas-s d';e.setAttribute('aria-label','Categorias anteriores');d.setAttribute('aria-label','Mais categorias');e.innerHTML='&#8249;';d.innerHTML='&#8250;';w.appendChild(e);w.appendChild(d);
  function at(){var m=t.scrollWidth-t.clientWidth;var fe=t.scrollLeft>4,fd=t.scrollLeft<m-4;e.classList.toggle('on',fe);d.classList.toggle('on',fd);w.classList.toggle('fe',fe);w.classList.toggle('fd',fd)}
  e.onclick=function(){t.scrollLeft-=t.clientWidth*.7};d.onclick=function(){t.scrollLeft+=t.clientWidth*.7};
  t.addEventListener('scroll',at,{passive:true});addEventListener('resize',at);
  t.addEventListener('wheel',function(ev){if(Math.abs(ev.deltaY)>Math.abs(ev.deltaX)&&t.scrollWidth>t.clientWidth){var a=t.scrollLeft;t.scrollLeft+=ev.deltaY;if(t.scrollLeft!==a)ev.preventDefault()}},{passive:false});
  var x0=0,s0=0,moveu=false,ativo=false;
  t.addEventListener('pointerdown',function(ev){if(ev.pointerType!=='mouse')return;ativo=true;moveu=false;x0=ev.clientX;s0=t.scrollLeft});
  addEventListener('pointermove',function(ev){if(!ativo)return;var dx=ev.clientX-x0;if(Math.abs(dx)>5){moveu=true;t.classList.add('arr')}if(moveu)t.scrollLeft=s0-dx});
  addEventListener('pointerup',function(){if(!ativo)return;ativo=false;setTimeout(function(){t.classList.remove('arr')},0)});
  t.addEventListener('click',function(ev){if(moveu){ev.preventDefault();moveu=false}},true);
  var cur=t.querySelector('[aria-current]');if(cur)t.scrollLeft=cur.offsetLeft-t.clientWidth/2+cur.offsetWidth/2;
  at()})})();
/* ===== conteúdo migrado: filtros, formulários, galerias e cookies ===== */
(function(){
var CFG=window.ILUMI_CONFIG||{};
function filtro(barra,lista,vazio){var b=document.getElementById(barra),l=document.getElementById(lista);if(!b||!l)return;
  function aplica(t){[].forEach.call(b.querySelectorAll('[data-tema]'),function(x){if(x.getAttribute('data-tema')===t)x.setAttribute('aria-current','page');else x.removeAttribute('aria-current')});
    var n=0;[].forEach.call(l.children,function(c){var ok=!t||c.getAttribute('data-tema')===t;c.hidden=!ok;if(ok)n++});
    var d=document.querySelector('.blog-dest');if(d)d.hidden=!!t;var v=document.querySelector(vazio);if(v)v.hidden=n>0}
  b.addEventListener('click',function(e){var x=e.target.closest('[data-tema]');if(!x)return;var t=x.getAttribute('data-tema');aplica(t);history.replaceState(null,'',t?'#'+t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z]+/g,'-'):location.pathname)});
  var h=decodeURIComponent(location.hash.slice(1));if(h){[].some.call(b.querySelectorAll('[data-tema]'),function(x){var t=x.getAttribute('data-tema');if(t&&t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z]+/g,'-')===h){aplica(t);return true}})}}
filtro('blog-temas','blog-lista','.blog-vazio');
/* abas do Fale conosco (#sac e #trabalhe abrem direto) */
var tabs=[].slice.call(document.querySelectorAll('.seg-b'));
function abre(b){tabs.forEach(function(x){var on=x===b;x.setAttribute('aria-selected',on);document.getElementById(x.getAttribute('aria-controls')).hidden=!on})}
tabs.forEach(function(b){b.addEventListener('click',function(){abre(b);history.replaceState(null,'','#'+b.id.slice(2))})});
var hh={'#sac':'t-sac','#rh':'t-rh','#trabalhe':'t-rh','#com':'t-com','#orcamento':'t-com'}[location.hash];if(hh&&document.getElementById(hh))abre(document.getElementById(hh));
/* formulários: enviados pelo FormSubmit para o e-mail configurado em config.js */
[].forEach.call(document.querySelectorAll('form[data-form]'),function(f){var em={comercial:CFG.FORM_COMERCIAL,sac:CFG.FORM_SAC,rh:CFG.FORM_RH}[f.getAttribute('data-form')];
  f.addEventListener('submit',function(e){var m=f.querySelector('.form-msg');
    var grande=[].some.call(f.querySelectorAll('input[type=file]'),function(i){return [].some.call(i.files||[],function(x){return x.size>10*1024*1024})});
    if(grande){e.preventDefault();m.className='form-msg erro';m.textContent='Cada arquivo pode ter no máximo 10 MB.';return}
    if(!em){e.preventDefault();m.className='form-msg erro';m.textContent='O envio por formulário está em configuração. Enquanto isso, ligue para '+(CFG.TEL||'(19) 3572-2299')+'.';return}
    f.action='https://formsubmit.co/'+em;m.className='form-msg';m.textContent='Enviando…'})});
/* newsletter: ainda sem ferramenta de e-mail ligada */
[].forEach.call(document.querySelectorAll('form[data-news]'),function(f){f.addEventListener('submit',function(e){if(CFG.NEWSLETTER_ACTION)return;e.preventDefault();e.stopImmediatePropagation();var m=f.querySelector('.form-msg');if(m)m.textContent='As inscrições na newsletter abrem em breve.'},true)});
/* fotos das galerias dos posts em tela cheia */
document.addEventListener('click',function(e){var i=e.target.closest('.post-gal img');if(!i)return;var o=document.createElement('div');o.className='foto-ov';o.innerHTML='<img alt="">';o.firstChild.src=i.currentSrc||i.src;o.addEventListener('click',function(){o.remove()});document.addEventListener('keydown',function k(ev){if(ev.key==='Escape'){o.remove();document.removeEventListener('keydown',k)}});document.body.appendChild(o)});
/* cookies */
var ck=document.getElementById('ck'),CH='ilumi-cookies';function le(){try{return JSON.parse(localStorage.getItem(CH))}catch(e){return null}}
function grava(v){try{localStorage.setItem(CH,JSON.stringify(v))}catch(e){}window.ILUMI_COOKIES=v;ck.hidden=true;document.dispatchEvent(new CustomEvent('ilumi:cookies',{detail:v}))}
if(ck){var v=le();window.ILUMI_COOKIES=v;if(!v)ck.hidden=false;
  ck.querySelector('[data-ck-ok]').onclick=function(){grava({estatistica:true,marketing:true,data:Date.now()})};
  ck.querySelector('[data-ck-neg]').onclick=function(){var o=ck.querySelector('.ck-ops');if(!o.hidden){grava({estatistica:!!ck.querySelector('[data-ck=estatistica]').checked,marketing:!!ck.querySelector('[data-ck=marketing]').checked,data:Date.now()});return}grava({estatistica:false,marketing:false,data:Date.now()})};
  ck.querySelector('[data-ck-pref]').onclick=function(){var o=ck.querySelector('.ck-ops');o.hidden=!o.hidden;ck.querySelector('[data-ck-neg]').textContent=o.hidden?'Só necessários':'Salvar escolhas'};
  document.addEventListener('click',function(e){if(e.target.closest('[data-cookies-abrir]')){var v=le()||{};ck.querySelector('[data-ck=estatistica]').checked=!!v.estatistica;ck.querySelector('[data-ck=marketing]').checked=!!v.marketing;ck.querySelector('.ck-ops').hidden=false;ck.querySelector('[data-ck-neg]').textContent='Salvar escolhas';ck.hidden=false}})}
})();
/* 3D da linha: troca de cor (ex.: Lev branca e preta) */
(function(){var pc=document.querySelector('.palco-cores'),palco=document.getElementById('palco');if(!pc||!palco)return;
pc.addEventListener('click',function(e){var b=e.target.closest('button[data-3d]');if(!b)return;[].forEach.call(pc.children,function(x){x.setAttribute('aria-pressed',x===b)});
  var u=b.getAttribute('data-3d');palco.setAttribute('data-3d',u);var mv=palco.querySelector('model-viewer');var root=document.documentElement.getAttribute('data-root')||'./';
  if(mv){mv.setAttribute('exposure',/preta|preto/i.test(u)?'1':'0.65');mv.src=root+u}else{var cp=palco.querySelector('.palco-capa');if(cp)cp.click()}})})();
/* rastreamento: Google tag (estatística) e RD Station (marketing), só com consentimento */
(function(){var C=window.ILUMI_CONFIG||{},feito={};
function carrega(v){v=v||{};
  if(v.estatistica&&C.GOOGLE_TAG&&!feito.g){feito.g=1;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+C.GOOGLE_TAG;document.head.appendChild(s);
    window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',C.GOOGLE_TAG)}
  if(v.marketing&&C.RD_STATION&&!feito.r){feito.r=1;var r=document.createElement('script');r.async=true;r.src=C.RD_STATION;document.head.appendChild(r)}}
try{carrega(JSON.parse(localStorage.getItem('ilumi-cookies')))}catch(e){}
document.addEventListener('ilumi:cookies',function(e){carrega(e.detail)})})();
/* destaques da home: linhas de embutir misturadas, ordem nova a cada visita */
(function(){var t=document.querySelector('[data-misturar]');if(!t)return;var cs=[].slice.call(t.children),G={},L=[];
cs.forEach(function(c){var l=c.getAttribute('data-dl')||'';if(!G[l]){G[l]=[];L.push(l)}G[l].push(c)});
function emb(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),x=a[i];a[i]=a[j];a[j]=x}return a}
L.forEach(function(l){emb(G[l])});emb(L);var out=[],max=Math.max.apply(null,L.map(function(l){return G[l].length}));
for(var k=0;k<max;k++)L.forEach(function(l){if(G[l][k])out.push(G[l][k])});
out.forEach(function(c,i){c.hidden=i>=12;t.appendChild(c)})})();
