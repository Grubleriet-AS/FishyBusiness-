// ===== THE HELM ON THE SCREEN (core/16-helm.js; the user's wish 03.10.2026; the telegraph and the wheel, S3 of docs/planer/styr-selv.md) =====
// In 3D with «Manuell styring» on. On the right the telegraph (#helmThr): nine steps from full ahead to full astern, tapped or slid along;
// on a low screen three buttons, one step up, stop, one step down. On the left the wheel (#helmJoy): notches of five degrees, and it stays
// where it is let go; under it «Midtskips» and «Kurslås», over it the thrusters' buttons on the boats that have them, held down. With the
// course lock on, the wheel's place has the course's −10, −1, +1 and +10. Touching any of it at sea takes the helm. A button over them offers
// «Fortøy» when she is slow by a quay, and «Kast loss» when she lies moored.
// Under the compass the warning of the land, the bottom or a rock ahead (#helmWarn, S4; core/16-helm.js helmWatch): yellow, then red.
// The arrow by the telegraph is the engine itself (her revolutions come after the order), and the mark on the wheel the rudder itself.
// Every order goes through the core's (helmOrder, helmWheel, helmSide, helmLock), as the keys' and a controller's do (ui/10z-kontroll.js),
// which also says what they are called there (hint: the small letters on the buttons).
const HUI = (() => {
  const wrap = $('mapwrap'), L = (no, en) => S.lang === 'en' ? en : no;
  const TEL = [['Stopp', 'Stop'], ['Meget sakte', 'Dead slow'], ['Sakte', 'Slow'], ['Halv', 'Half'], ['Full', 'Full']];
  const tel = i => L(...TEL[Math.abs(i)]), key = k => '<kbd class="hk" data-hk="' + k + '" hidden></kbd>';
  const mk = (tag, id, html) => { const e = document.createElement(tag); e.id = id; e.innerHTML = html; return e; };
  const STEPS = [4, 3, 2, 1, 0, -1, -2, -3, -4], way = i => i > 0 ? 'fram' : i < 0 ? 'bakk' : 'stopp', arrow = i => i > 0 ? '▲' : i < 0 ? '▼' : '■';
  const thr = mk('div', 'helmThr', '<div class="ht-full" role="slider" aria-valuemin="-4" aria-valuemax="4">' + STEPS.map(i => '<div class="ht-s ' + way(i) + '" data-i="' + i + '"><i>' + arrow(i) + '</i><span></span>' + (i === 4 ? key('opp') : i === 0 ? key('stopp') : i === -4 ? key('ned') : '') + '</div>').join('') + '<u class="ht-n"></u></div>'
    + '<div class="ht-mini">' + [1, 0, -1].map(k => '<button type="button" class="ht-s ' + way(k) + '" data-k="' + k + '"><i>' + arrow(k) + '</i><span></span>' + key(k > 0 ? 'opp' : k ? 'ned' : 'stopp') + '</button>').join('') + '</div>');
  const joy = mk('div', 'helmJoy', '<div class="hj-row hj-sp">' + [['b', -1], ['b', 1], ['h', -1], ['h', 1]].map(([w, k]) => '<button type="button" data-sp="' + w + '" data-k="' + k + '"><i>' + (k < 0 ? '◀' : '▶') + '</i><span></span>' + key(w + (k < 0 ? 'b' : 's')) + '</button>').join('') + '</div>'
    + '<div class="hj-t" role="slider" aria-valuemin="-35" aria-valuemax="35">' + key('babord') + '<div class="hj-g">' + '<s></s>'.repeat(2 * HELM_NOTCH + 1) + '<u class="hj-a"></u><b class="hj-k"></b></div>' + key('styrbord') + '</div>'
    + '<div class="hj-row hj-l">' + [-10, -1, 1, 10].map(k => '<button type="button" data-lk="' + k + '"><span>' + (k < 0 ? '−' : '+') + Math.abs(k) + '°</span>' + key('l' + k) + '</button>').join('') + '</div>'
    + '<div class="hj-row"><button type="button" class="hj-m"><span></span>' + key('midt') + '</button><button type="button" class="hj-lock"><span></span>' + key('laas') + '</button></div>');
  const btn = document.createElement('button'); btn.id = 'helmAct'; btn.type = 'button'; btn.hidden = true; btn.innerHTML = '<span></span>' + key('fortoy');
  // the warning: what and how far off, and the water under the keel or the seconds. On an upright phone it stands under the info box
  const warn = mk('div', 'helmWarn', '<b aria-live="assertive"></b><span></span><i></i>'), wcss = document.createElement('style'); warn.hidden = true;
  wcss.textContent = '#helmWarn{position:absolute;z-index:7;left:50%;transform:translateX(-50%);top:calc(env(safe-area-inset-top,0px) + 44px);display:flex;flex-wrap:wrap;align-items:baseline;justify-content:center;gap:2px 10px;box-sizing:border-box;width:max-content;max-width:min(440px,calc(100vw - 2 * (var(--hudW,176px) + 24px)));padding:9px 18px;border-radius:12px;border:2px solid #1b1400;background:#ffcf5a;color:#1b1400;font:700 18px/1.2 var(--sans);font-variant-numeric:tabular-nums;box-shadow:0 4px 14px rgba(0,0,0,.45);pointer-events:none}'
    + '#helmWarn[hidden],body.vplot #helmWarn,body.kino-clean #helmWarn{display:none}#helmWarn i{font-style:normal;font-size:16px}#helmWarn i:empty,#helmWarn span:empty{display:none}#helmWarn.red{background:#c4161c;border-color:#fff;color:#fff}'
    + '@media (max-width:560px){#helmWarn{left:8px;transform:none;max-width:calc(100vw - var(--hlmR) - 128px);padding:8px 12px;font-size:16px;justify-content:flex-start}#helmWarn i{font-size:14px}}';
  document.head.append(wcss); wrap.append(thr, joy, btn, warn);
  const slim = matchMedia('(max-width:560px)');
  function showWarn(q){
    if (warn.hidden !== !q) warn.hidden = !q; if (!q) return;
    const w = helmWarnSay(q)[S.lang === 'en' ? 'en' : 'no']; warn.classList.toggle('red', q.lvl === 2); [...warn.children].forEach((e, i) => txt(e, w[i]));
    const h = slim.matches && $('hud'); sty(warn, 'top', h && h.offsetHeight ? Math.round(h.getBoundingClientRect().bottom - wrap.getBoundingClientRect().top) + 8 + 'px' : '');
  }
  const q = (e, s) => e.querySelector(s), full = q(thr, '.ht-full'), rows = [...full.querySelectorAll('.ht-s')], mini = [...thr.querySelectorAll('.ht-mini .ht-s')], rpm = q(thr, '.ht-n');
  const trk = q(joy, '.hj-t'), grad = q(joy, '.hj-g'), knob = q(joy, '.hj-k'), act = q(joy, '.hj-a'), mid = q(joy, '.hj-m'), lock = q(joy, '.hj-lock'), sp = [...joy.querySelectorAll('[data-sp]')];
  // (a write to the page only when it changes: this runs five times a second)
  const txt = (e, s) => { if (e.textContent !== s) e.textContent = s; }, sty = (e, k, v) => { if (e.style[k] !== v) e.style[k] = v; }, att = (e, k, v) => { if (e.getAttribute(k) !== v) e.setAttribute(k, v); };
  const eat = e => { e.preventDefault(); e.stopPropagation(); };
  // a finger or the mouse on one of the buttons: at once when it goes down, as the rest of the helm
  const press = (e, fn) => { e.addEventListener('pointerdown', ev => { eat(ev); if (ev.button) return; hand('skjerm'); fn(ev); show(); }); e.addEventListener('click', ev => { eat(ev); if (!ev.detail){ hand('skjerm'); fn(ev); show(); } }); };   // (detail 0: Enter on it)
  // who gave the last order: 'skjerm', 'tast' or 'kontroll' (ui/10z-kontroll.js: a controller that goes away with the helm lets go of it)
  let HAND = ''; const hand = h => { if (h) HAND = h; return HAND; };
  // the telegraph: the step under the finger, as it goes down and as it slides
  { let at = null; const step = e => { const r = full.getBoundingClientRect(); return 4 - clamp(Math.floor((e.clientY - r.top) / (r.height / 9)), 0, 8); };
    full.addEventListener('pointerdown', e => { eat(e); if (e.button) return; hand('skjerm'); if (!helmOrder(at = step(e))) return; full.setPointerCapture(e.pointerId); show(); });
    full.addEventListener('pointermove', e => { if (!full.hasPointerCapture(e.pointerId)) return; const i = step(e); if (i !== at){ helmOrder(at = i); show(); } });
    for (const b of mini){ const k = +b.dataset.k; press(b, () => k ? helmStepBy(k) : helmOrder(0)); } }
  // the wheel: to the notch under the finger, and it stays there
  { let at = null; const notch = e => { const r = grad.getBoundingClientRect(); return clamp(Math.round(((e.clientX - r.left) / r.width * 2 - 1) * HELM_NOTCH), -HELM_NOTCH, HELM_NOTCH); };
    trk.addEventListener('pointerdown', e => { eat(e); if (e.button) return; hand('skjerm'); if (!helmWheel(at = notch(e))) return; trk.setPointerCapture(e.pointerId); show(); });
    trk.addEventListener('pointermove', e => { if (!trk.hasPointerCapture(e.pointerId)) return; const n = notch(e); if (n !== at){ helmWheel(at = n); show(); } }); }
  press(mid, () => helmWheel(0)); press(lock, () => helmLock());
  for (const b of joy.querySelectorAll('[data-lk]')) press(b, () => helmLockBy(+b.dataset.lk));
  // the thrusters: as long as a button is held. More hands at once (two fingers, a finger and a key) are laid together, and each lets go of its own
  const SP = {}; function side(who, bow, stern){ if (bow || stern) SP[who] = [bow, stern]; else if (SP[who]) delete SP[who]; else return; if ((bow || stern) && !helmOn() && !helmTake()) return; let b = 0, h = 0; for (const k in SP){ b += SP[k][0]; h += SP[k][1]; } helmSide(b, h); }
  for (const b of sp){ const w = b.dataset.sp, k = +b.dataset.k, id = 'f' + w + k, off = () => { side(id, 0, 0); b.classList.remove('on'); };
    b.addEventListener('pointerdown', e => { eat(e); if (e.button) return; b.setPointerCapture(e.pointerId); hand('skjerm'); side(id, w === 'b' ? k : 0, w === 'h' ? k : 0); b.classList.add('on'); });
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, off); b.addEventListener('contextmenu', e => e.preventDefault()); }
  btn.addEventListener('click', e => { e.stopPropagation(); const ok = btn.dataset.a === 'moor' ? helmMoor() : !jobsHold() && helmCast(); if (ok){ save(); if (typeof refreshAll === 'function') refreshAll(); } tick(); });
  // where on the telegraph the engine runs, between the steps: the steps are not even in revolutions
  function telPos(n){ const a = Math.abs(n); let i = 1; while (i < 4 && HELM_TEL[i] < a) i++; return Math.sign(n) * (i - 1 + clamp((a - HELM_TEL[i - 1]) / (HELM_TEL[i] - HELM_TEL[i - 1]), 0, 1)); }
  const three = k => String(k).padStart(3, '0');
  // the controls as the helm is
  function show(){
    const h = S.helm || {thr:0, rud:0}, on = helmOn(), i = on ? telAt(h.thr) : null, lk = helmLocked(), n = on ? wheelAt() : 0, d = S.boat.dyn, bc = document.body.classList;
    bc.toggle('helm-hand', on); bc.toggle('helm-lock', lk); bc.toggle('helm-side', helmThrusters() > 0);
    for (const r of rows){ const k = +r.dataset.i; r.classList.toggle('on', k === i); txt(q(r, 'span'), tel(k)); }
    for (const r of mini){ const k = +r.dataset.k, me = i != null && Math.sign(i) === k; r.classList.toggle('on', me); txt(q(r, 'span'), !k ? tel(0) : me ? tel(i) : ''); att(r, 'aria-label', k > 0 ? L('Ett trinn opp', 'One step up') : k ? L('Ett trinn ned', 'One step down') : tel(0)); }
    att(full, 'aria-label', L('Maskintelegraf', 'Engine telegraph')); att(full, 'aria-valuenow', String(i || 0)); att(full, 'aria-valuetext', i ? tel(i) + ' ' + (i > 0 ? L('forover', 'ahead') : L('akterover', 'astern')) : tel(0));
    const r = on ? helmShaft(h).n : null; rpm.hidden = r == null; if (r != null) sty(rpm, 'top', ((4 - telPos(r) + 0.5) / 9 * 100).toFixed(1) + '%');
    const pct = x => ((clamp(x, -1, 1) + 1) * 50).toFixed(1) + '%', deg = n * 5;
    sty(knob, 'left', pct(n / HELM_NOTCH)); txt(knob, deg ? L(deg < 0 ? 'BB' : 'SB', deg < 0 ? 'P' : 'S') + ' ' + Math.abs(deg) + '°' : '0°'); knob.classList.toggle('bb', deg < 0); knob.classList.toggle('sb', deg > 0);
    sty(act, 'left', pct(d ? (d.dl || 0) / DYN_RUD : 0)); att(trk, 'aria-label', L('Ror', 'Rudder')); att(trk, 'aria-valuenow', String(deg));
    txt(q(mid, 'span'), L('Midtskips', 'Midships')); txt(q(lock, 'span'), L('Kurslås', 'Course lock') + (lk ? ' ' + three(HELM.lock.kurs) + '°' : '')); lock.classList.toggle('on', lk); att(lock, 'aria-pressed', String(lk));
    if (helmThrusters()) for (const b of sp){ const bow = b.dataset.sp === 'b'; txt(q(b, 'span'), bow ? L('Baug', 'Bow') : L('Hekk', 'Stern')); b.hidden = !bow && helmThrusters() < 2; att(b, 'aria-label', bow ? L('Baugpropell', 'Bow thruster') + (b.dataset.k < 0 ? L(' mot babord', ' to port') : L(' mot styrbord', ' to starboard')) : L('Hekkpropell', 'Stern thruster') + (b.dataset.k < 0 ? L(' mot babord', ' to port') : L(' mot styrbord', ' to starboard'))); }
  }
  // what the controls are called on the keyboard or the controller in use ({opp, ned, stopp, babord, styrbord, midt, laas, fortoy, bb, bs, hb, hs, l-10, l-1, l1, l10}; null: none)
  let HINT = null; function hint(m){ if (m === HINT) return; HINT = m; for (const e of document.querySelectorAll('#helmThr .hk, #helmJoy .hk, #helmAct .hk')){ const s = m && m[e.dataset.hk]; e.hidden = !s; e.dataset.s = s || ''; } }   // (drawn by the stylesheet, so a button's text is its name alone)
  // the helm is there to be steered: shown, or hidden only by the cinema's clean picture (the keys and a controller steer on there); not while
  // the drawer has its place (FULL, as in the stylesheet)
  const FULL = matchMedia('(orientation:portrait),(max-width:1250px),(max-height:760px) and (max-width:1313px)');
  const live = () => { const c = document.body.classList; return c.contains('helm') && c.contains('v3d') && !(c.contains('dk-open') && FULL.matches); };
  // every tick: shown in 3D with the setting on, at sea where the hand can take her; the button where it can be used
  function tick(){
    // not while the market's showroom or the paint shop has the screen: the boat in view is not the one the helm steers (tilbakemelding #101)
    const away = typeof G3 !== 'undefined' && (G3.showing || G3.painting);
    const on = !!(S.settings && S.settings.manual) && document.body.classList.contains('v3d') && !away, b = S.boat;
    document.body.classList.toggle('helm', on && (helmOn() || helmCan()));
    const moor = on && helmMoorable(), cast = on && b.status === 'port' && !portBusy(b) && !(S.plan && S.plan.depAt);
    btn.hidden = !(moor || cast);
    if (moor){ btn.dataset.a = 'moor'; txt(btn.firstChild, (moor.kind === 'port' ? L('Fortøy i ', 'Moor in ') : L('Fortøy ved ', 'Moor at ')) + moor.name); }
    else if (cast){ btn.dataset.a = 'cast'; txt(btn.firstChild, L('Kast loss', 'Cast off')); }
    showWarn(on ? helmWarn() : null); if (on) show(); if (typeof KTR !== 'undefined') KTR.tick(on);
  }
  return {tick, show, side, hint, hand, live, get act(){ return btn.hidden ? null : btn; }};
})();
