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
  const V={geral:['-28deg 78deg 0.34m',[0,0,0],0],frente:['0deg 90deg 0.2m',[0,0,.01],0],explodir:['62deg 76deg 0.42m',[0,0,.02],1],tomada:['6deg 88deg 0.1m',[0,0,.019],0],tras:['200deg 80deg 0.28m',[0,0,-.01],0]};
  let atual=-1,tExp=0,anim=null,C={x:0,y:0,z:0},pronto=false;
  const s=document.createElement('script');s.type='module';s.src=ROOT+'assets/3d/model-viewer.min.js';document.head.appendChild(s);
  customElements.whenDefined('model-viewer').then(()=>{customElements.get('model-viewer').meshoptDecoderLocation=ROOT+'assets/3d/meshopt_decoder.js'});
  mv.addEventListener('load',()=>{try{mv.model.materials.forEach(m=>{if(/white/i.test(m.name)){m.pbrMetallicRoughness.setBaseColorFactor([0.74,0.75,0.74,1]);m.pbrMetallicRoughness.setRoughnessFactor(0.55)}})}catch(e){}C=mv.getBoundingBoxCenter();mv.play();mv.pause();mv.currentTime=0;pronto=true;mostra(Math.max(atual,0),true)});
  function explode(alvo){cancelAnimationFrame(anim);const t0=tExp,ini=performance.now(),dur=1000;
    const passo=n=>{let k=Math.min(1,(n-ini)/dur);k=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;tExp=t0+(alvo-t0)*k;try{mv.pause();mv.currentTime=Math.min(tExp,.999)}catch(e){}if(k<1)anim=requestAnimationFrame(passo)};anim=requestAnimationFrame(passo)}
  function vista(nome){const v=V[nome]||V.geral;mv.cameraTarget=(C.x+v[1][0])+'m '+(C.y+v[1][1])+'m '+(C.z+v[1][2])+'m';mv.cameraOrbit=v[0];explode(v[2])}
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
