/* ILUMI — Escolha a linha + sistema monobloco (model-viewer) */
const ROOT=document.documentElement.getAttribute('data-root')||'/';
/* seletor de linha */
const tabs=[...document.querySelectorAll('.xp-seg [role=tab]')];
function linha(b){const l=b.dataset.l;tabs.forEach(x=>{const s=x===b;x.setAttribute('aria-selected',String(s));x.tabIndex=s?0:-1});
  document.querySelectorAll('.xp-lf,.xp-lt').forEach(e=>e.classList.toggle('on',e.dataset.l===l));
  const im=document.querySelector('.xp-lf.on');if(im)im.loading='eager'}
tabs.forEach((b,i)=>{b.onclick=()=>linha(b);b.onkeydown=e=>{const n=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:null;if(n===null)return;e.preventDefault();const t=tabs[(n+tabs.length)%tabs.length];t.focus();linha(t)}});
/* sistema monobloco guiado pela rolagem */
const sec=document.getElementById('monobloco');
if(sec){
  const mv=document.getElementById('xp-mv'),its=[...sec.querySelectorAll('.xp-it')],lista=sec.querySelector('.xp-lista'),bar=[...sec.querySelectorAll('.xp-prog i')];
  const D=JSON.parse(document.getElementById('xp-dados').textContent);
  /* cada passo: órbita da câmera, alvo (relativo ao centro), estado da animação e movimento extra */
  const V={giro:['-28deg 78deg 0.36m',[0,0,0],0,'auto'],isolar:['58deg 74deg 0.52m',[0,0,.045],3],dentro:['72deg 80deg 0.21m',[0,0,-.004],3,'xray'],explodir:['68deg 78deg 0.44m',[0,0,.02],1],
    terra:['18deg 84deg 0.16m',[0,0,.019],0],pinos:['-24deg 96deg 0.14m',[0,.0216,.019],0],tras:['215deg 68deg 0.3m',[0,0,-.03],5],volta:['-28deg 78deg 0.36m',[0,0,0],0,'spin']};
  let capa=null,alfa=1,tx=null,atual=-1,tA=0,anim=null,C={x:0,y:0,z:0},pronto=false,giro=null;
  const s=document.createElement('script');s.type='module';s.src=ROOT+'assets/3d/model-viewer.min.js';document.head.appendChild(s);
  customElements.whenDefined('model-viewer').then(()=>{customElements.get('model-viewer').meshoptDecoderLocation=ROOT+'assets/3d/meshopt_decoder.js'});
  mv.addEventListener('load',()=>{try{mv.model.materials.forEach(m=>{if(/white/i.test(m.name)){m.pbrMetallicRoughness.setBaseColorFactor([0.74,0.75,0.74,1]);m.pbrMetallicRoughness.setRoughnessFactor(0.55)}})}catch(e){}capa=mv.model.materials.find(m=>m.name==='monobloco-capa');if(capa){capa.pbrMetallicRoughness.setBaseColorFactor([.74,.75,.74,1]);capa.pbrMetallicRoughness.setRoughnessFactor(.55)}C=mv.getBoundingBoxCenter();mv.play();mv.pause();mv.currentTime=0;pronto=true;mostra(Math.max(atual,0),true)});
  const ease=k=>k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2,seta=t=>{try{mv.pause();mv.currentTime=Math.min(t,5.999)}catch(e){}};
  function tween(a,b,dur){return new Promise(ok=>{if(a===b)return ok();const ini=performance.now();const passo=n=>{const k=Math.min(1,(n-ini)/dur);tA=a+(b-a)*ease(k);seta(tA);if(k<1)anim=requestAnimationFrame(passo);else ok()};anim=requestAnimationFrame(passo)})}
  /* vai ao estado pedido passando pela peça montada: 0/2/4/6 = montado, 1 = explodido, 3 = isolado, 5 = puxado para trás */
  let fila=Promise.resolve(),ver=0;
  function estado(alvo){const v=++ver;cancelAnimationFrame(anim);fila=(async()=>{const mont=Math.round(tA/2)*2;
    if(Math.abs(tA-mont)>.001){await tween(tA,mont,650);if(v!==ver)return}
    if(alvo===0)return;const base=alvo-1;tA=base;seta(base);await tween(base,alvo,1100)})()}
  function xray(on){if(!capa)return;cancelAnimationFrame(tx);const a0=alfa,a1=on?.16:1,ini=performance.now();if(on)capa.setAlphaMode('BLEND');
    const f=n=>{const k=Math.min(1,(n-ini)/900);alfa=a0+(a1-a0)*ease(k);try{capa.pbrMetallicRoughness.setBaseColorFactor([.74,.75,.74,alfa])}catch(e){}if(k<1)tx=requestAnimationFrame(f);else if(!on)capa.setAlphaMode('OPAQUE')};tx=requestAnimationFrame(f)}
  function vista(nome){const v=V[nome]||V.giro;cancelAnimationFrame(giro);mv.autoRotate=v[3]==='auto';xray(v[3]==='xray');
    mv.cameraTarget=(C.x+v[1][0])+'m '+(C.y+v[1][1])+'m '+(C.z+v[1][2])+'m';mv.cameraOrbit=v[0];estado(v[2]);
    if(v[3]==='spin'){const ini=performance.now(),o=v[0].split(' ');const g=n=>{const k=Math.min(1,(n-ini)/2600);mv.cameraOrbit=(-28+360*ease(k))+'deg '+o[1]+' '+o[2];if(k<1)giro=requestAnimationFrame(g)};giro=requestAnimationFrame(g)}}
  function mostra(i,forca){if(i===atual&&!forca)return;atual=i;
    its.forEach((x,j)=>{x.classList.toggle('on',j===i);x.querySelector('.xp-pil').setAttribute('aria-expanded',String(j===i))});
    bar.forEach((b,j)=>b.classList.toggle('on',j===i));
    sec.querySelectorAll('.xp-hs').forEach(h=>h.classList.toggle('on',!!D[i].h&&h.dataset.hs===D[i].h));
    if(pronto)vista(D[i].v);
    const pos=()=>{lista.style.transform='translateY('+((innerWidth>860?lista.parentNode.clientHeight*0.48:0)-its[i].offsetTop)+'px)'};pos();clearTimeout(mostra.t);mostra.t=setTimeout(pos,650);
    sec.querySelector('[data-xp="-1"]').disabled=i<=0;sec.querySelector('[data-xp="1"]').disabled=i>=its.length-1;
    sec.querySelector('.xp-dica').style.opacity=i>=its.length-1?0:1}
  function passoDaRolagem(){const r=sec.getBoundingClientRect(),total=sec.offsetHeight-innerHeight;return Math.floor(Math.min(Math.max(((parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hdr-h'))||62)-r.top)/total,0),.9999)*its.length)}
  let pend=false;addEventListener('scroll',()=>{if(pend)return;pend=true;requestAnimationFrame(()=>{pend=false;mostra(passoDaRolagem())})},{passive:true});
  function irPara(i){i=Math.max(0,Math.min(its.length-1,i));const total=sec.offsetHeight-innerHeight;
    scrollTo({top:sec.getBoundingClientRect().top+scrollY-(parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hdr-h'))||62)+total*(i+.5)/its.length,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
  its.forEach((x,i)=>x.querySelector('.xp-pil').addEventListener('click',()=>irPara(i)));
  sec.querySelectorAll('[data-xp]').forEach(b=>b.addEventListener('click',()=>irPara(atual+ +b.dataset.xp)));
  mostra(passoDaRolagem(),true);
}
