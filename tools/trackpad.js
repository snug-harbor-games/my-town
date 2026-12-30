// ---------- the track pad lesson (Mac, Dec 29, 2026) ----------
// On a computer, the first time you play: press down on the track pad, swipe up, and let go. A white glove hand shows it on a practice pad, then you do it once and the game starts.
// tools/trackpad.js: soccer/build.py and basketball/build.py put it in their games. padLesson(name, done) calls done() at once on an iPad or phone, or when you have learned it.
function padLesson(name, done) {
  const learned = (window.tbData || {}).padLesson || [];
  if (!matchMedia('(hover: hover) and (pointer: fine)').matches || learned.includes(name)) return done();
  const st = document.createElement('style');
  st.textContent = `.pl-body { display: flex; flex-direction: column; align-items: center; gap: 12px; width: 100%; text-align: center; }
    .pl-pad { width: min(100%, 400px, 62vh); touch-action: none; cursor: pointer; display: block; user-select: none; -webkit-user-select: none; }
    .pl-pad .pl-top { transition: transform .12s ease-out; } .pl-pad.down .pl-top { transform: translateY(8px); }`;
  document.head.appendChild(st);
  const o = document.createElement('div'); o.className = 'overlay'; o.id = 'padLesson'; o.setAttribute('role', 'dialog'); o.setAttribute('aria-label', 'How to use your track pad');
  o.innerHTML = `<div class="panel"><div class="pl-body"><h2 class="ad-title">Use your track pad</h2><p class="ad-text">Press down, swipe up, and let go.</p>
    <svg class="pl-pad" viewBox="0 0 420 300"><rect x="10" y="20" width="400" height="272" rx="30" fill="#b9b3c6"/>
      <g class="pl-top"><rect x="10" y="8" width="400" height="272" rx="30" fill="#ece8f2" stroke="#cfc8dc" stroke-width="4"/>
        <line class="pl-trail" x1="210" y1="0" x2="210" y2="0" stroke="#8fc8a4" stroke-width="18" stroke-linecap="round" opacity="0"/>
        <image class="pl-ball" href="${ART.ball}" x="172" y="172" width="76" height="76"/>
        <circle class="pl-ring" cx="210" cy="210" r="46" fill="none" stroke="#5fae7a" stroke-width="7" opacity="0"/></g>
      <g class="pl-hand" pointer-events="none"><path d="${SWIPE_HAND}" fill="#000" opacity=".18" transform="translate(5 7)"/><path d="${SWIPE_HAND}" fill="#fff" stroke="#3d3354" stroke-width="5" stroke-linejoin="round"/></g></svg></div></div>`;
  document.getElementById('hello').parentNode.appendChild(o); void o.offsetWidth; o.classList.add('open');
  const q = s => o.querySelector(s), pad = q('.pl-pad'), ball = q('.pl-ball'), ring = q('.pl-ring'), trail = q('.pl-trail'), hand = q('.pl-hand');
  const X = 210, Y = 210, UP = 130, ease = k => k * k * (3 - 2 * k), part = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
  const show = (down, dy, fly, h) => {   // down: the pad is pressed; dy: how far the swipe is; fly: the ball going off the top; h: the hand's strength
    pad.classList.toggle('down', down); ring.setAttribute('opacity', down ? .9 : 0); ring.setAttribute('cy', Y - dy);
    trail.setAttribute('y1', Y); trail.setAttribute('y2', Y - dy); trail.setAttribute('opacity', dy > 4 ? .8 * (1 - fly) : 0);
    ball.setAttribute('transform', `translate(0 ${-dy - fly * 60})`); ball.setAttribute('opacity', 1 - fly);
    hand.setAttribute('opacity', h); hand.setAttribute('transform', `translate(${X} ${Y - dy + (down ? 8 : 0)}) scale(1.05)`);
  };
  let t0 = performance.now(), mine = null, over = false;
  const tick = t => {
    if (over) return;
    if (!mine) { const c = ((t - t0) / 1000) % 3.4;   // press .4 to 1.1 s, swipe to 1.8, let go, rest
      show(c > .4 && c < 1.85, UP * ease(part(c, 1.1, 1.8)) * (c < 2.7 ? 1 : 0), c < 2.7 ? part(c, 1.85, 2.25) : 0, c < 2.4 ? Math.min(1, c / .3) * (1 - part(c, 2, 2.35)) : 0); }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  const at = e => e.clientY * 300 / pad.getBoundingClientRect().height, how = e => Math.max(0, Math.min(UP + 30, mine.y - at(e)));
  pad.addEventListener('pointerdown', e => { if (over) return; e.preventDefault(); try { pad.setPointerCapture(e.pointerId); } catch (_) {} mine = { y: at(e) }; beep([[587, 0, .06]]); show(true, 0, 0, 0); });
  pad.addEventListener('pointermove', e => { if (mine && !over) show(true, how(e), 0, 0); });
  const lift = e => {
    if (!mine || over) return; const dy = e.type === 'pointerup' ? how(e) : 0;
    if (dy < 45) { mine = null; t0 = performance.now(); show(false, 0, 0, 0); return; }   // no swipe yet: the hand shows it again
    over = true; beep([[659, 0, .1], [880, .08, .15]]); const s = performance.now();
    const go = t => { const k = part(t - s, 0, 350); show(false, dy, k, 0); if (k < 1) requestAnimationFrame(go); }; requestAnimationFrame(go);
    if (window.tbData) { tbData.padLesson = [...new Set([...learned, name])]; if (window.tbSave) tbSave(); }
    setTimeout(() => { o.classList.remove('open'); setTimeout(() => { o.remove(); st.remove(); }, 300); done(); }, 650);
  };
  pad.addEventListener('pointerup', lift); pad.addEventListener('pointercancel', lift);
}

