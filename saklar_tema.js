export default function(component) {
  const mount = component.parentElement.querySelector('#temani-theme-mount');
  if (mount) mount.textContent = 'Saklar TEMANI: JavaScript berjalan, menyiapkan komponen.';
  try {
  // Buat ulang hanya jika komponen sebelumnya belum berhasil diinisialisasi.
  const existing = document.getElementById('temani-pull-switch');
  if (existing && existing.dataset.ready === 'true') {
    if (mount) mount.hidden = true;
    if (typeof existing.temaniCleanup === 'function') existing.temaniCleanup();
    else existing.remove();
  }
  if (existing) existing.remove();
  document.getElementById('temani-pull-style')?.remove();

  const style = document.createElement('style');
  style.id = 'temani-pull-style';
  style.textContent = `
    html[data-temani-theme] {
      --tm-secondary: var(--tm-soft, #eaf0e9);
      --tm-border: var(--tm-line, #c9d5ce);
    }
    html[data-temani-theme="light"] {
      color-scheme: light;
      --tm-on-accent: #ffffff;
    }
    html[data-temani-theme="dark"] {
      color-scheme: dark;
      --tm-on-accent: #142a1b;
    }
    /* Hanya styling: tidak mengubah penyimpanan atau logika Python. */
    html[data-temani-theme="dark"] :is(.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stHeader"]) {
      background:var(--tm-bg)!important; color:var(--tm-text)!important;
    }
    html[data-temani-theme="dark"] :is([data-testid="stSidebar"],[data-testid="stSidebarContent"]) {
      background:var(--tm-secondary)!important; color:var(--tm-text)!important;
    }
    html[data-temani-theme="dark"] :is(.stApp,[data-testid="stSidebar"]) :is(h1,h2,h3,h4,h5,h6,p,label,[data-testid="stMetricValue"],[data-testid="stMetricLabel"],[data-testid="stCaptionContainer"]) {color:var(--tm-text)!important;}
    html[data-temani-theme="dark"] :is([data-testid="stWidgetLabel"],[data-testid="stMarkdownContainer"],[data-testid="stRadio"],[data-testid="stCheckbox"],[data-testid="stMetric"],[data-testid="stToolbar"]) {color:var(--tm-text)!important;}
    html[data-temani-theme="dark"] [data-testid="stCaptionContainer"] p {color:var(--tm-muted)!important;}
    html[data-temani-theme="dark"] :is([data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div,[data-baseweb="textarea"],[data-baseweb="popover"],[data-baseweb="menu"],[data-baseweb="calendar"],[role="listbox"],[role="option"]) {
      background:var(--tm-surface)!important; color:var(--tm-text)!important; border-color:var(--tm-border)!important;
    }
    html[data-temani-theme="dark"] :is([data-baseweb="input"],[data-baseweb="select"],[data-baseweb="textarea"],[data-baseweb="calendar"],[role="listbox"]) :is(input,textarea,svg,button,span) {color:var(--tm-text)!important;}
    html[data-temani-theme="dark"] :is([data-baseweb="input"],[data-baseweb="textarea"]) :is(input,textarea) {background:transparent!important; caret-color:var(--tm-text);}
    html[data-temani-theme="dark"] :is([data-baseweb="input"],[data-baseweb="textarea"]) :is(input,textarea)::placeholder {color:var(--tm-muted)!important; opacity:1;}
    html[data-temani-theme="dark"] [role="option"]:hover {background:var(--tm-secondary)!important;}
    html[data-temani-theme="dark"] :is([data-testid="stButton"],[data-testid="stFormSubmitButton"],[data-testid="stDownloadButton"],[data-testid="stNumberInput"]) button {
      background:var(--tm-surface)!important; color:var(--tm-text)!important; border-color:var(--tm-border)!important;
    }
    html[data-temani-theme="dark"] :is(button[kind="primary"],button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"]) {background:var(--tm-accent)!important;color:var(--tm-on-accent)!important;}
    html[data-temani-theme="dark"] :is(button[kind="primary"],button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"]) p {color:var(--tm-on-accent)!important;}
    html[data-temani-theme="dark"] :is([data-testid="stVerticalBlockBorderWrapper"],[data-testid="stForm"],hr) {border-color:var(--tm-border)!important;}
    html[data-temani-theme="dark"] [data-testid="stAlert"] {background:var(--tm-secondary)!important; color:var(--tm-text)!important;}
    html[data-temani-theme="dark"] :is(.stApp,[data-testid="stSidebar"]) :focus-visible {outline:2px solid var(--tm-accent);outline-offset:2px;}
    .stElementContainer:has(#temani-theme-mount[hidden]), [data-testid="stElementContainer"]:has(#temani-theme-mount[hidden]) {display:none!important;}
    /* Posisi terhadap viewport, bukan terhadap sidebar atau container Streamlit. */
    #temani-pull-switch {position:fixed;top:0;right:18px;width:92px;transform:scale(1.2);transform-origin:top center;height:192px;z-index:2147483000;pointer-events:none;overflow:visible;}
    #temani-pull-switch svg {display:block;width:92px;height:192px;overflow:visible;pointer-events:none;}
    #temani-pull-grip {position:absolute;left:46px;top:96px;transform:translate(-50%,-50%);width:48px;height:48px;border:0;background:transparent;cursor:grab;pointer-events:auto;touch-action:none;padding:0;outline-offset:2px;border-radius:8px;-webkit-tap-highlight-color:transparent;}
    #temani-pull-grip:active {cursor:grabbing;}
    #temani-pull-grip:focus-visible {outline:2px solid var(--tm-accent);}
    #temani-pull-hint {position:absolute;right:80px;top:82px;white-space:nowrap;background:var(--tm-surface);color:var(--tm-text);border:1px solid var(--tm-border);border-radius:6px;padding:6px 9px;font:500 12px/1.4 system-ui,sans-serif;opacity:0;transition:opacity .16s;pointer-events:none;}
    #temani-pull-grip:hover ~ #temani-pull-hint,#temani-pull-grip:focus-visible ~ #temani-pull-hint {opacity:1;}
    @media(max-width:600px){#temani-pull-switch{right:8px;}}
    @media(prefers-reduced-motion:reduce){#temani-pull-hint{transition:none;}}
  `;
  document.head.appendChild(style);

  const root = document.createElement('div');
  root.id = 'temani-pull-switch';
  root.innerHTML = `
    <svg viewBox="0 0 92 192" aria-hidden="true">
      <defs>
        <radialGradient id="tm-bead" cx="30%" cy="25%" r="75%">
          <stop stop-color="#e5c58a"/><stop offset=".5" stop-color="#a47e43"/><stop offset="1" stop-color="#604a2b"/>
        </radialGradient>
        <linearGradient id="tm-brass" x1="0" x2="1" y1="0" y2="0">
          <stop stop-color="#76572d"/><stop offset=".34" stop-color="#e5c78a"/><stop offset=".64" stop-color="#b48c4d"/><stop offset="1" stop-color="#70512b"/>
        </linearGradient>
      </defs>
      <path id="tm-chain-line" fill="none" stroke="#826438" stroke-width=".9"/>
      <g id="tm-beads"></g>
      <g id="tm-handle">
        <rect x="-2.3" y="-1" width="4.6" height="5" rx="2" fill="url(#tm-brass)" stroke="#775b30" stroke-width=".6"/>
        <path d="M-4.5 5 Q-4.5 2 0 2 Q4.5 2 4.5 5 L4 14 Q3.5 19 0 19 Q-3.5 19 -4 14Z" fill="url(#tm-brass)" stroke="#775b30" stroke-width=".75"/>
        <path d="M-4.4 7 H4.4" stroke="#846436" stroke-width=".75"/>
      </g>
    </svg>
    <button id="temani-pull-grip" type="button" role="switch" aria-checked="false" aria-label="Tarik tali untuk mengaktifkan mode gelap"></button>
    <span id="temani-pull-hint" aria-hidden="true">Tarik untuk mode gelap</span>`;
  // Dipasang langsung pada body: tidak berada dalam iframe atau layout widget.
  document.body.appendChild(root);

  const grip = root.querySelector('#temani-pull-grip');
  const hint = root.querySelector('#temani-pull-hint');
  const line = root.querySelector('#tm-chain-line');
  const handle = root.querySelector('#tm-handle');
  const beadsGroup = root.querySelector('#tm-beads');
  const ns = 'http://www.w3.org/2000/svg';
  const BASE = 84, LIMIT = 52, THRESHOLD = 26;
  const SCALE = 1.2; // Saklar diperbesar 20%.
  const beads = Array.from({length: 30}, () => {
    const bead = document.createElementNS(ns, 'circle');
    bead.setAttribute('r', '1.85');
    bead.setAttribute('fill', 'url(#tm-bead)');
    bead.setAttribute('stroke', '#765a34');
    bead.setAttribute('stroke-width', '.35');
    beadsGroup.appendChild(bead);
    return bead;
  });

  let dark = false;
  try {
    const saved = localStorage.getItem('temani.theme');
    dark = saved === 'dark';
  } catch (_) { dark = false; }
  function applyTheme() {
    document.documentElement.dataset.temaniTheme = dark ? 'dark' : 'light';
    grip.setAttribute('aria-checked', String(dark));
    grip.setAttribute('aria-label', 'Tarik tali untuk mengaktifkan mode ' + (dark ? 'terang' : 'gelap'));
    hint.textContent = 'Tarik untuk mode ' + (dark ? 'terang' : 'gelap');
    try { localStorage.setItem('temani.theme', dark ? 'dark' : 'light'); } catch (_) {}
  }
  function toggleTheme() { dark = !dark; applyTheme(); }
  applyTheme();

  // Model fisika: massa-pegas teredam (vertikal) dan bandul kecil (horizontal).
  // x'' = -(k/m)x -(c/m)x'; theta'' = -(g/L)sin(theta) - b*theta'.
  const MASS = 1, K = 210, DAMPING = 13, GRAVITY = 980, ANGULAR_DAMPING = 4.5;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let x = 0, v = 0, theta = 0, omega = 0;
  let active = null, frame = 0, lastFrame = 0;
  let startX = 0, startY = 0, maxPull = 0, lastMove = 0;
  const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));

  function draw() {
    const length = BASE + x;
    const endX = 46 + Math.sin(theta) * length;
    const endY = Math.cos(theta) * length;
    const controlX = 46 + (endX - 46) * .32;
    const controlY = endY * .51;
    line.setAttribute('d', `M46 -3 Q${controlX} ${controlY} ${endX} ${endY}`);
    // Jarak antar-manik kira-kira tetap; manik tambahan keluar dari atas saat ditarik.
    beads.forEach((bead, i) => {
      const t = 1 - i * 5.1 / Math.max(length, 1);
      bead.style.display = t < -.04 ? 'none' : '';
      const s = clamp(t, 0, 1);
      bead.setAttribute('cx', (1-s)**2*46 + 2*(1-s)*s*controlX + s*s*endX);
      bead.setAttribute('cy', (1-s)**2*(-3) + 2*(1-s)*s*controlY + s*s*endY);
    });
    const angle = -Math.atan2(endX-controlX, endY-controlY) * 180 / Math.PI;
    handle.setAttribute('transform', `translate(${endX} ${endY}) rotate(${angle})`);
    grip.style.left = `${endX + Math.sin(theta)*9}px`;
    grip.style.top = `${endY + 10}px`;
  }
  function stopMotion() { cancelAnimationFrame(frame); frame = 0; lastFrame = 0; }
  function settle() { x = v = theta = omega = 0; stopMotion(); draw(); }
  function tick(now) {
    if (!lastFrame) lastFrame = now;
    let remaining = Math.min((now-lastFrame)/1000, .04);
    lastFrame = now;
    // Sub-step agar integrasi numerik stabil ketika frame rate turun.
    while (remaining > 0) {
      const dt = Math.min(remaining, 1/120); remaining -= dt;
      v += (-K*x-DAMPING*v)/MASS*dt;
      x += v*dt;
      if (x < -12) { x=-12; v=Math.max(0, v); }
      omega += (-GRAVITY/Math.max(48,BASE+x)*Math.sin(theta)-ANGULAR_DAMPING*omega)*dt;
      theta += omega*dt;
    }
    draw();
    if (Math.abs(x)<.15 && Math.abs(v)<1 && Math.abs(theta)<.002 && Math.abs(omega)<.02) settle();
    else frame = requestAnimationFrame(tick);
  }
  function springBack() {
    stopMotion();
    if (reduced.matches) settle();
    else frame = requestAnimationFrame(tick);
  }
  grip.addEventListener('pointerdown', e => {
    if (active !== null || e.button !== 0) return;
    e.preventDefault(); stopMotion(); grip.focus({preventScroll:true});
    active=e.pointerId; grip.setPointerCapture(active);
    startX=e.clientX; startY=e.clientY-x*SCALE; maxPull=0; lastMove=performance.now(); v=omega=0;
  });
  grip.addEventListener('pointermove', e => {
    if (e.pointerId !== active) return;
    const now=performance.now(), dt=Math.max(.008,(now-lastMove)/1000);
    const next=clamp((e.clientY-startY)/SCALE, 0, LIMIT);
    const nextTheta=clamp((e.clientX-startX)/(SCALE*(BASE+next)), -.32,.32);
    v=clamp((next-x)/dt,-220,220); omega=clamp((nextTheta-theta)/dt,-3,3);
    x=next; theta=nextTheta; lastMove=now; maxPull=Math.max(maxPull,x); draw();
  });
  function release(e, allowToggle) {
    if (e.pointerId !== active) return;
    const id=active; active=null;
    if (grip.hasPointerCapture(id)) grip.releasePointerCapture(id);
    if (allowToggle && maxPull>=THRESHOLD) toggleTheme();
    if (performance.now()-lastMove>80) v=omega=0;
    springBack();
  }
  grip.addEventListener('pointerup', e => release(e,true));
  grip.addEventListener('pointercancel', e => release(e,false));
  grip.addEventListener('lostpointercapture', e => release(e,false));
  // Aktivasi keyboard/pembaca layar tanpa memaksa gerakan tarik.
  grip.addEventListener('click', e => {
    if (e.detail !== 0 || active !== null) return;
    toggleTheme(); x=reduced.matches?0:32; v=0; theta=0; omega=0; springBack();
  });
  draw();
  root.dataset.ready = 'true';
  if (mount) mount.hidden = true;
  function cleanup() {
    stopMotion();
    root.remove();
    style.remove();
    if (!document.getElementById("temani-pull-switch")) delete document.documentElement.dataset.temaniTheme;
  }
  root.temaniCleanup = cleanup;
  console.info('[TEMANI] Saklar siap', root.getBoundingClientRect());
  return cleanup;
  } catch (error) {
    if (mount) {
      mount.hidden = false;
      mount.textContent = 'Saklar TEMANI gagal: ' + error.message;
    }
    console.error('[TEMANI] Gagal memasang saklar:', error);
    document.getElementById('temani-pull-switch')?.remove();
    document.getElementById('temani-pull-style')?.remove();
    delete document.documentElement.dataset.temaniTheme;
  }
}
