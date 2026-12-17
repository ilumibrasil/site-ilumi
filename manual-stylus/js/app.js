/* ILUMI STYLUS+ — Manual de instalação
   Navegação por hash: #inicio · #4x2 · #4x2-3 (etapa 3) · #4x4 · #monobloco · #tresd · #anel
   Sem frameworks. O conteúdo vem de js/data.js. */
{
  const $ = (s, el = document) => el.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ICO = {
    zoom: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2M11 8.5v5M8.5 11h5"/></svg>',
    full: '<svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
    ext: '<svg viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
    cube: '<svg class="cube" viewBox="0 0 24 24"><path d="M12 2 3 7v10l9 5 9-5V7z M3 7l9 5 9-5 M12 12v10"/></svg>',
    arrow: '<svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>'
  };
  /* Ilustrações representativas dos cards (esquema da caixa, não do produto) */
  const ART = {
    cx42: '<svg viewBox="0 0 60 80"><rect x="14" y="4" width="32" height="72" rx="3"/><rect x="20" y="14" width="20" height="52" rx="2"/><circle cx="30" cy="9" r="1.6"/><circle cx="30" cy="71" r="1.6"/></svg>',
    cx44: '<svg viewBox="0 0 80 80"><rect x="4" y="4" width="72" height="72" rx="3"/><rect x="14" y="14" width="22" height="52" rx="2"/><rect x="44" y="14" width="22" height="52" rx="2"/><circle cx="9" cy="9" r="1.6"/><circle cx="71" cy="71" r="1.6"/></svg>',
    mono: '<svg viewBox="0 0 80 80"><rect x="4" y="4" width="72" height="72" rx="3"/><rect x="16" y="16" width="48" height="48" rx="4"/><path d="M28 32h24M28 40h24M28 48h24"/></svg>'
  };

  const store = {
    get(k) { try { return JSON.parse(localStorage.getItem('stylus:' + k)); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem('stylus:' + k, JSON.stringify(v)); } catch (e) { /* sem armazenamento */ } }
  };

  /* O visualizador oficial pode ser incorporado por iframe (sem bloqueio de frame).
     Quando o próprio manual está dentro de outro frame (pré-visualização), mostra só o botão de nova aba. */
  let framed = true;
  try { framed = window.self !== window.top; } catch (e) { /* frame de outro domínio */ }
  const CAN_EMBED = !framed && !/claude|anthropic/i.test(location.hostname);

  /* ---------- início ---------- */
  $('#modes').innerHTML = MODOS.map((m) => `
    <a class="mode" href="#${m.id}">
      <span class="art" aria-hidden="true">${ART[m.icone]}</span>
      <span class="n">${m.num}</span>
      <h3>${esc(m.titulo)}</h3>
      <p>${esc(m.resumo)}</p>
      <span class="go">VER INSTALAÇÃO ${ICO.arrow}</span>
    </a>`).join('');

  const gal = $('#gal');
  gal.innerHTML = FOTOS.map((f) => `<figure><img loading="lazy" src="${esc(f.src)}" alt="STYLUS+ ref. ${esc(f.ref)}" width="132" height="132"><figcaption>Ref. ${esc(f.ref)}</figcaption></figure>`).join('');
  let galOk = 0;
  gal.querySelectorAll('img').forEach((img) => {
    img.addEventListener('error', () => img.closest('figure').remove() || (!gal.children.length && ($('#galWrap').hidden = true)));
    img.addEventListener('load', () => galOk++);
  });

  $('#switchModes').innerHTML = MODOS.map((m) => `<a href="#${m.id}" data-m="${m.id}">${m.num} · ${esc(m.titulo)}</a>`).join('');
  document.querySelectorAll('#vistas').forEach((ul) => {
    ul.innerHTML = VIEWER.vistas.map((v) => `<li class="${/anel/i.test(v) ? 'hl' : ''}">${esc(v)}</li>`).join('');
  });

  /* ---------- visualizador 3D ---------- */
  function mountViewer(box) {
    box.innerHTML = `
      <div class="v-cover">
        ${ICO.cube}
        <p>${CAN_EMBED ? 'Visualizador 3D oficial da linha STYLUS+.' : 'Neste ambiente o visualizador não pode ser incorporado. Abra-o em uma nova aba.'}</p>
        ${CAN_EMBED ? '<button class="v-btn" type="button" data-load>Carregar visualizador 3D</button>' : ''}
        <a class="v-btn ${CAN_EMBED ? 'alt' : ''}" href="${VIEWER.url}" target="_blank" rel="noopener">Abrir em nova aba ${ICO.ext}</a>
      </div>`;
    const btn = box.querySelector('[data-load]');
    if (btn) btn.addEventListener('click', () => {
      box.innerHTML = `
        <iframe src="${VIEWER.url}" title="Visualizador 3D STYLUS+" allow="fullscreen; xr-spatial-tracking; accelerometer; gyroscope" allowfullscreen loading="lazy"></iframe>
        <div class="v-bar">
          <button type="button" aria-label="Tela cheia" data-fs>${ICO.full}</button>
          <a href="${VIEWER.url}" target="_blank" rel="noopener" aria-label="Abrir em nova aba">${ICO.ext}</a>
        </div>`;
      box.querySelector('[data-fs]').addEventListener('click', () => fullscreen(box));
    });
  }
  document.querySelectorAll('[data-viewer]').forEach(mountViewer);

  function fullscreen(el) {
    const req = el.requestFullscreen || el.webkitRequestFullscreen;
    if (document.fullscreenElement || document.webkitFullscreenElement) {
      (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    } else if (req) {
      try { const p = req.call(el); if (p && p.catch) p.catch(() => {}); } catch (e) { /* não suportado */ }
    }
  }

  /* ---------- ampliação ---------- */
  const lb = $('#lb'), lbImg = $('#lbImg');
  let lbW = 100;
  function openZoom(src, alt) {
    lbImg.src = src; lbImg.alt = alt || ''; lbW = 100; lbImg.style.width = '';
    lb.hidden = false; $('#lbClose').focus();
  }
  function scaleZoom(d) { lbW = Math.max(100, Math.min(400, lbW + d)); lbImg.style.width = `min(${lbW}%, ${9 * lbW}px)`; }
  $('#lbIn').addEventListener('click', () => scaleZoom(50));
  $('#lbOut').addEventListener('click', () => scaleZoom(-50));
  $('#lbClose').addEventListener('click', () => { lb.hidden = true; });
  lb.addEventListener('click', (e) => { if (e.target === lb || e.target.id === 'lbScroll') lb.hidden = true; });
  document.addEventListener('click', (e) => {
    const z = e.target.closest('[data-zoom]');
    if (z && !e.target.closest('.tools .ic-btn[data-fs]')) openZoom(z.dataset.zoom, z.dataset.alt);
  });

  /* ---------- tutorial ---------- */
  let mode = null, idx = 0;

  function renderStep() {
    const s = mode.steps[idx], n = mode.steps.length, num = idx + 1;
    const step = $('#step');
    step.className = 'step' + (s.alerta ? ' alert' : '') + (s.pendente ? ' pend' : '');
    const marks = (s.marcas || []).map((m) => `<span class="mark" style="left:${m.x}%;top:${m.y}%"><i></i><b>${esc(m.rotulo)}</b></span>`).join('');
    step.innerHTML = `
      <div class="s-head">
        <span class="s-n">${num}</span>
        <h2>${esc(s.titulo)}</h2>
      </div>
      ${s.img ? `
      <div class="stage">
        <div class="tools">
          <button class="ic-btn" type="button" aria-label="Ampliar imagem" data-zoom="${esc(s.img)}" data-alt="${esc(s.alt || '')}">${ICO.zoom}</button>
          <button class="ic-btn" type="button" aria-label="Tela cheia" data-fs>${ICO.full}</button>
        </div>
        <div class="pic" data-zoom="${esc(s.img)}" data-alt="${esc(s.alt || '')}">
          <img src="${esc(s.img)}" alt="${esc(s.alt || '')}">
          ${marks}
        </div>
      </div>` : ''}
      ${s.alerta && !s.img ? `<div class="warn-art" aria-hidden="true"><svg viewBox="0 0 48 48"><path d="M26 4 10 27h12l-2 17 18-25H25z"/><path d="M6 6l36 36"/></svg><span>Energia desligada</span></div>` : ''}
      ${s.pendente ? `<div class="pending"><span class="pill">Em preparação</span><p>${esc(s.texto)}</p></div>` : ''}
      <div class="s-body">
        ${s.pendente ? '' : `<p class="s-text">${esc(s.texto)}</p>`}
        ${s.itens && !(s.itens.length === 1 && s.itens[0] === s.texto) ? `<ul class="s-list">${s.itens.filter((t) => t !== s.texto).map((t) => `<li>${esc(t)}</li>`).join('')}</ul>` : ''}
        ${s.fonte ? `<p class="src">Fonte: ${esc(s.fonte)}</p>` : ''}
      </div>`;
    const fs = step.querySelector('[data-fs]');
    if (fs) fs.addEventListener('click', (e) => { e.stopPropagation(); fullscreen(step.querySelector('.stage')); });

    $('#progBar').style.width = (num / n * 100) + '%';
    $('#prog').setAttribute('aria-valuenow', num);
    $('#prog').setAttribute('aria-valuemax', n);
    $('#count').textContent = `${num} / ${n}`;
    $('#prev').disabled = idx === 0;
    const last = idx === n - 1;
    $('#next').innerHTML = last ? `Concluir ${ICO.arrow}` : `Próxima etapa ${ICO.arrow}`;
    $('#dots').innerHTML = mode.steps.map((st, i) => `<li><button type="button" data-i="${i}" class="${i < idx ? 'done' : ''} ${st.pendente ? 'pend' : ''}" ${i === idx ? 'aria-current="step"' : ''} aria-label="Etapa ${i + 1}: ${esc(st.titulo)}">${i + 1}</button></li>`).join('');
    store.set('passo-' + mode.id, idx);
  }

  function go(i, push = true) {
    idx = Math.max(0, Math.min(mode.steps.length - 1, i));
    if (push) history.replaceState(null, '', '#' + mode.id + (idx ? '-' + (idx + 1) : ''));
    renderStep();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  $('#prev').addEventListener('click', () => go(idx - 1));
  $('#next').addEventListener('click', () => { if (idx < mode.steps.length - 1) go(idx + 1); else location.hash = 'inicio'; });
  $('#dots').addEventListener('click', (e) => { const b = e.target.closest('button[data-i]'); if (b) go(+b.dataset.i); });
  $('#tBack').addEventListener('click', () => { location.hash = 'inicio'; });
  $('#tRestart').addEventListener('click', () => go(0));
  document.addEventListener('keydown', (e) => {
    if (!lb.hidden && e.key === 'Escape') { lb.hidden = true; return; }
    if (!mode || $('#v-tutorial').hidden || !lb.hidden) return;
    if (e.key === 'ArrowRight') go(idx + 1);
    if (e.key === 'ArrowLeft') go(idx - 1);
  });
  /* deslizar para trocar de etapa */
  let tx = 0, ty = 0;
  $('#step').addEventListener('touchstart', (e) => { tx = e.touches[0].clientX; ty = e.touches[0].clientY; }, { passive: true });
  $('#step').addEventListener('touchend', (e) => {
    const dx = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty;
    if (Math.abs(dx) > 70 && Math.abs(dx) > Math.abs(dy) * 1.5) go(idx + (dx < 0 ? 1 : -1));
  }, { passive: true });

  /* ---------- rotas ---------- */
  function route() {
    const h = location.hash.slice(1) || 'inicio';
    const m = h.match(/^(4x2|4x4|monobloco)(?:-(\d+))?$/);
    let view = ['inicio', 'tresd', 'anel'].includes(h) ? h : 'inicio';
    if (m) {
      view = 'tutorial';
      mode = MODOS.find((x) => x.id === m[1]);
      $('#tNum').textContent = mode.num;
      $('#tTitle').textContent = mode.titulo;
      document.querySelectorAll('#switchModes a').forEach((a) => a.toggleAttribute('aria-current', a.dataset.m === mode.id));
      const saved = store.get('passo-' + mode.id);
      go(m[2] ? +m[2] - 1 : (saved || 0), !m[2]);
    }
    document.querySelectorAll('.view').forEach((v) => { v.hidden = v.dataset.view !== view; });
    document.querySelectorAll('.topnav a').forEach((a) => a.toggleAttribute('aria-current', a.getAttribute('href') === '#' + view));
    document.body.classList.toggle('tut', view === 'tutorial');
    if (!m) window.scrollTo(0, 0);
    const titles = { inicio: 'Manual de instalação STYLUS+', tresd: 'STYLUS+ em 3D', anel: 'Anel nivelador STYLUS+' };
    document.title = view === 'tutorial' ? `${mode.titulo} · STYLUS+` : titles[view];
  }
  addEventListener('hashchange', route);
  route();
}
