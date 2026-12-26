// ===== your own eyes on deck (steg 299, FP1, Jonas 26.12.2026; docs/planer/forsteperson.md). The camera button gets a third stop: after
// the bridge, the eye is in the head of your own figure (view3d/24-cinema.js OWN). The jobs stand in the row over the dock, each
// always in its place (faint while it has no work: that comes and goes with every fish), with an arrow to the side it is on, and as a sign where it is on deck when that is in the picture and clear of the HUD.
// A tap on either walks you there and gives you the job: S.myPost, the same order as «Sløye selv» (core/13-work.js postOf, ui/05b-work.js), so the
// pay is what the crew's own sharing gives. A tap on the job you have, or leaving the view, gives the work back to Auto.
// A trial: only with the switch in the Admin app, which is not saved. For everyone else the button has its two stops, and nothing here runs =====
const OWNEYES = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, SZ = 48, HOLD = 500;
  let allow = false, inn = false, mine = null, was = null, held = null, els = {}, chips = {}, key = '', rects = [], where = {};
  const box = document.createElement('div'), foot = document.createElement('div'), row = document.createElement('div'), me = document.createElement('button'); box.id = 'ownEyes'; box.hidden = true; foot.className = 'oe-foot'; row.className = 'oe-row'; me.type = 'button'; me.className = 'oe-b oe-me'; foot.append(me, row); box.appendChild(foot); $('compass3d').parentNode.appendChild(box);
  const can = () => allow && typeof adminOk === 'function' && adminOk();
  // the camera button: the boat, the bridge, your own eyes (with the switch on), and round again
  function next(){
    if (G3.isOwn()) G3.setHelm(false); else if (G3.isHelm() && can()){ G3.setOwn(true); toast(L('Egne øyne. Dra for å se deg rundt, og trykk på en jobb for å gå dit.', 'Your own eyes. Drag to look around, and tap a job to go there.')); } else G3.setHelm(!G3.isHelm());
    tick();
  }
  // the job set here is given back, and only that one: «Sløye selv» from the Mannskap page stands, also when another was taken here in between
  function back(){ if (mine && S.myPost === mine) S.myPost = was; mine = was = null; }
  const myWork = () => workAssign().find(p => !p.c) || null;
  // the work that is done under deck or in the house on this boat (the icing on the havsjark): nobody stands there on deck, and you see from the bridge
  const inside = p => { const a = p && CREW3D.agents().find(q => q.me); return !!(a && a.st === p.st && a.goal && a.goal.inside === 'in'); };
  function take(k){
    if (S.myPost === k){ S.myPost = mine = was = null; toast(L('Du fordeler arbeidet med de andre igjen.', 'You share the work with the others again.')); tick(); return; }
    if (!WORK.has(k)){ toast(L('Ikke noe arbeid her nå: ', 'No work here now: ') + WORK.name(k).toLowerCase() + '.'); return; }
    if (!mine) was = S.myPost === 'sloy' ? 'sloy' : null; S.myPost = mine = k; G3.ownAhead(); const p = myWork(), n = WORK.name(k).toLowerCase();
    toast(p && p.st === k ? L('Du tar jobben: ', 'You take the job: ') + n + '.' : L('Du får jobben når det går: ', 'You get the job when it can be done: ') + n + (p && workWhyText(p) ? ' (' + workWhyText(p) + ')' : '') + '.');
    tick();
  }
  box.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b === me){ if (S.myPost) take(S.myPost); } else take(b.dataset.st); });
  // (a sign under a finger stands still until it is let go, so the boat's roll does not take it away from under the tap)
  box.addEventListener('pointerdown', e => { held = e.target.closest('button'); }); for (const n of ['pointerup', 'pointercancel']) window.addEventListener(n, () => { setTimeout(() => { held = null; }, 60); });
  // every tick of the HUD: whether the view is on, the button, the stations and which of them have work, and what the HUD covers
  function tick(){
    if (typeof G3 === 'undefined' || !G3.isOwn) return; if (G3.isOwn() && !can()) G3.setHelm(false);
    const own = G3.isOwn(); if (inn && !own) back(); inn = own;
    // (a job from here that a closed page left behind: the Mannskap page sets only the table)
    if (!own && S.myPost && S.myPost !== 'sloy') S.myPost = null;
    const cb = $('camBtn'); if (own){ cb.classList.add('on', 'own'); cb.setAttribute('aria-label', L('Kamera: egne øyne', 'Camera: your own eyes')); } else if (cb.classList.contains('own')){ cb.classList.remove('own'); updateMapButtons(); }
    const show = own && G3.isActive() && meAboard() && !asleep(); box.hidden = !show; if (!show){ if (key){ key = ''; G3.ownWant([]); } return; }
    const deck = typeof CREW3D !== 'undefined' && CREW3D.on() && !(VESSELS[S.boat.type] || {}).hand, P = deck ? WORK.posts() : [], k2 = P.join() + S.lang;
    if (k2 !== key){ key = k2; for (const E of [els, chips]) for (const k in E) E[k].remove(); els = {}; chips = {}; where = {};
      for (const k of P) for (const [E, to] of [[els, box], [chips, row]]){ const b = E[k] = document.createElement('button'); b.type = 'button'; b.className = 'oe-b'; b.dataset.st = k; b.textContent = WORK.name(k); b.hidden = E === els; to.appendChild(b); }
      G3.ownWant(P); }
    const p = myWork(), t = p ? L('Du: ', 'You: ') + (WORK.name(p.st) || L('ved båten', 'on the boat')) + (p.st !== 'pause' && inside(p) ? L(' (under dekk)', ' (below deck)') : '') + (S.myPost ? ' ✕' : ' · Auto') : ''; if (me.textContent !== t) me.textContent = t; me.hidden = !t; me.classList.toggle('on', !!S.myPost); me.setAttribute('aria-label', S.myPost ? L('Gi fra deg jobben', 'Give the job back') : t);
    // (one without work is faint. Yours has no sign on deck: it would hang before your own hands)
    for (const k of P){ const w = WORK.has(k), on = S.myPost === k; els[k].classList.toggle('no', !w); els[k].dataset.own = on || p && p.st === k ? 1 : 0; chips[k].classList.toggle('no', !w && !on); chips[k].classList.toggle('on', on); chips[k].setAttribute('aria-pressed', String(on)); }
    rects = ['hud', 'miniPlot', 'plotMin', 'gps3d', 'dockInfo', 'dockFan', 'phoneFab', 'logbook', 'camBtn', 'kinoBtn', 'kbBtn', 'helmThr', 'helmJoy', 'helmAct', 'helpBtn'].map(i => document.getElementById(i)).concat([...document.querySelectorAll('#dock > *, .ov')]).filter(e => e && e.offsetWidth).map(e => e.getBoundingClientRect()).filter(r => r.width && r.height);
    const d = $('dock').getBoundingClientRect(), B = box.getBoundingClientRect(); foot.style.bottom = (d.height ? Math.max(8, B.bottom - d.top + 8) : 8) + 'px';
  }
  // every frame of the 3D view (view3d/24-cinema.js ownMarks): the signs moved to where the stations are on the screen, and the arrows in
  // the row. A sign is shown or taken away only when it has been so for HOLD ms, so it does not blink at the edge while the boat rolls
  function place(M){
    if (box.hidden) return; const B = box.getBoundingClientRect(), now = performance.now(), used = [foot.getBoundingClientRect()];
    for (const k in els){
      const b = els[k], m = M[k], dir = !m || b.dataset.own === '1' || Math.abs(m.turn) < 0.35 ? '' : m.turn < 0 ? 'l' : 'r'; if ((chips[k].dataset.dir || '') !== dir) chips[k].dataset.dir = dir; if (held === b) continue; if (b.dataset.own === '1'){ b.hidden = true; delete where[k]; continue; }
      const w = b.offsetWidth || 90, x = m && m.x != null ? m.x * B.width : -999, y = m && m.x != null ? m.y * B.height : -999, r = {left:B.left + x - w / 2 - 4, right:B.left + x + w / 2 + 4, top:B.top + y - SZ / 2 - 4, bottom:B.top + y + SZ / 2 + 4};
      const free = r.left > B.left && r.right < B.right && r.top > B.top && r.bottom < B.bottom && !rects.concat(used).some(q => r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top);
      const W = where[k] || (where[k] = {on:free, t:now}); if (W.on === free) W.t = now; else if (now - W.t > HOLD || (!free && (!m || m.x == null))){ W.on = free; W.t = now; }
      if (b.hidden === W.on) b.hidden = !W.on; if (W.on){ b.style.transform = 'translate(' + (x - w / 2).toFixed(1) + 'px,' + (y - SZ / 2).toFixed(1) + 'px)'; used.push(r); }
    }
  }
  hooks.onOwnEyes = place;
  return {next, tick, can, on:() => allow, allow(v){ allow = !!v; G3.ownMay(allow); if (!allow && G3.isOwn()) G3.setHelm(false); tick(); }, take, get mine(){ return mine; }};
})();
