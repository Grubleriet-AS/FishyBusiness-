// ===== your own eyes on deck (steg 299, FP1, Jonas 26.12.2026; docs/planer/forsteperson.md). The camera button gets a third stop: after
// the bridge, the eye is in the head of your own figure (view3d/24-cinema.js OWN). The stations stand as signs where they are on deck;
// one that is behind you, off the picture or under the HUD stands in the row over the dock instead, so every job can be reached. A tap
// walks you there and gives you the job: S.myPost, the same order as «Sløye selv» (core/13-work.js postOf, ui/05b-work.js), so the
// pay is what the crew's own sharing gives. A tap on the job you have, or leaving the view, gives the work back to Auto.
// A trial: only with the switch in the Admin app, which is not saved. For everyone else the button has its two stops, and nothing here runs =====
const OWNEYES = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, SZ = 48, HOLD = 700;
  let allow = false, inn = false, mine = null, els = {}, key = '', rects = [], where = {};
  const box = document.createElement('div'), row = document.createElement('div'), me = document.createElement('button'); box.id = 'ownEyes'; box.hidden = true; row.className = 'oe-row'; me.type = 'button'; me.className = 'oe-b oe-me'; row.appendChild(me); box.appendChild(row); $('compass3d').parentNode.appendChild(box);
  const can = () => allow && typeof adminOk === 'function' && adminOk();
  // the camera button: the boat, the bridge, your own eyes (with the switch on), and round again
  function next(){
    if (G3.isOwn()) G3.setHelm(false); else if (G3.isHelm() && can()){ G3.setOwn(true); toast(L('Egne øyne. Dra for å se deg rundt, og trykk på en jobb for å gå dit.', 'Your own eyes. Drag to look around, and tap a job to go there.')); } else G3.setHelm(!G3.isHelm());
    tick();
  }
  // the job set here is given back, and only that one: «Sløye selv» from the Mannskap page stands
  function back(){ if (mine && S.myPost === mine) S.myPost = null; mine = null; }
  const myWork = () => workAssign().find(p => !p.c) || null;
  // the work that is done under deck or in the house on this boat (the icing on the havsjark): nobody stands there on deck, and you see from the bridge
  const inside = p => { const a = p && CREW3D.agents().find(q => q.me); return !!(a && a.st === p.st && a.goal && a.goal.inside === 'in'); };
  function take(k){
    if (S.myPost === k){ S.myPost = null; mine = null; toast(L('Du fordeler arbeidet med de andre igjen.', 'You share the work with the others again.')); tick(); return; }
    if (!WORK.has(k)){ toast(L('Ikke noe arbeid her nå: ', 'No work here now: ') + WORK.name(k).toLowerCase() + '.'); return; }
    S.myPost = mine = k; G3.ownAhead(); const p = myWork(), n = WORK.name(k).toLowerCase();
    toast(p && p.st === k ? L('Du tar jobben: ', 'You take the job: ') + n + '.' : L('Du får jobben når det går: ', 'You get the job when it can be done: ') + n + (p && workWhyText(p) ? ' (' + workWhyText(p) + ')' : '') + '.');
    tick();
  }
  box.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b === me){ if (S.myPost) take(S.myPost); } else take(b.dataset.st); });
  // every tick of the HUD: whether the view is on, the button, the stations and which of them have work, and what the HUD covers
  function tick(){
    if (typeof G3 === 'undefined' || !G3.isOwn) return; if (G3.isOwn() && !can()) G3.setHelm(false);
    const own = G3.isOwn(); if (inn && !own) back(); inn = own;
    // (a job from here that a closed page left behind: the Mannskap page sets only the table)
    if (!own && S.myPost && S.myPost !== 'sloy') S.myPost = null;
    const cb = $('camBtn'); if (own){ cb.classList.add('on', 'own'); cb.setAttribute('aria-label', L('Kamera: egne øyne', 'Camera: your own eyes')); } else if (cb.classList.contains('own')){ cb.classList.remove('own'); updateMapButtons(); }
    const show = own && G3.isActive() && meAboard() && !asleep(); box.hidden = !show; if (!show){ if (own) G3.ownWant([]); return; }
    const deck = typeof CREW3D !== 'undefined' && CREW3D.on() && !(VESSELS[S.boat.type] || {}).hand, P = deck ? WORK.posts() : [], k2 = P.join() + S.lang;
    if (k2 !== key){ key = k2; for (const k in els) els[k].remove(); els = {}; where = {}; for (const k of P){ const b = els[k] = document.createElement('button'); b.type = 'button'; b.className = 'oe-b'; b.dataset.st = k; b.hidden = true; box.appendChild(b); } G3.ownWant(P); }
    for (const k of P){ const b = els[k], w = WORK.has(k), n = WORK.name(k), on = S.myPost === k; if (b.firstChild ? b.firstChild.data !== n : true) b.textContent = n; b.classList.toggle('no', !w); b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); b.dataset.w = w ? 1 : 0; }
    const p = myWork(), t = p ? L('Du: ', 'You: ') + (WORK.name(p.st) || L('ved båten', 'on the boat')) + (p.st !== 'pause' && inside(p) ? L(' (under dekk)', ' (below deck)') : '') + (S.myPost ? ' ✕' : ' · Auto') : ''; if (me.textContent !== t) me.textContent = t; me.hidden = !t; me.classList.toggle('on', !!S.myPost); me.setAttribute('aria-label', S.myPost ? L('Gi fra deg jobben', 'Give the job back') : t);
    rects = ['hud', 'miniPlot', 'plotMin', 'gps3d', 'dockInfo', 'dockFan', 'phoneFab', 'logbook', 'camBtn', 'kinoBtn', 'kbBtn', 'helmThr', 'helmJoy', 'helmAct', 'helpBtn'].map(i => document.getElementById(i)).concat([...document.querySelectorAll('#dock > *, .ov')]).filter(e => e && e.offsetWidth).map(e => e.getBoundingClientRect()).filter(r => r.width && r.height);
    const d = $('dock').getBoundingClientRect(), B = box.getBoundingClientRect(); row.style.bottom = (d.height ? Math.max(8, B.bottom - d.top + 8) : 8) + 'px';
  }
  // every frame of the 3D view (view3d/24-cinema.js ownMarks): the signs moved to where the stations are on the screen. A sign keeps
  // its place, on deck or in the row, for HOLD ms, so it does not jump between them under a finger while the boat rolls
  function place(M){
    if (box.hidden) return; const B = box.getBoundingClientRect(), now = performance.now(), used = [row.getBoundingClientRect()];
    for (const k in els){
      const b = els[k], m = M[k], w = b.offsetWidth || 90, x = m && m.x != null ? m.x * B.width : -999, y = m && m.x != null ? m.y * B.height : -999, r = {left:B.left + x - w / 2 - 4, right:B.left + x + w / 2 + 4, top:B.top + y - SZ / 2 - 4, bottom:B.top + y + SZ / 2 + 4};
      const free = r.left > B.left && r.right < B.right && r.top > B.top && r.bottom < B.bottom && !rects.concat(used).some(q => r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top);
      let W = where[k]; if (!W || (W.deck !== free && now - W.t > HOLD)) W = where[k] = {deck:free, t:now};
      const deck = W.deck && m && m.x != null, hide = !deck && (b.dataset.w !== '1' || S.myPost === k);   // (one without work stands only on deck, faint; the job you have is in the row as «Du: …»)
      if (b.hidden !== hide) b.hidden = hide; if (hide) continue;
      if (deck){ if (b.parentNode !== box){ box.appendChild(b); delete b.dataset.dir; } b.style.transform = 'translate(' + (x - w / 2).toFixed(1) + 'px,' + (y - SZ / 2).toFixed(1) + 'px)'; used.push(r); }
      else { if (b.parentNode !== row){ row.appendChild(b); b.style.transform = ''; } const dir = !m || Math.abs(m.turn) < 0.35 ? '' : m.turn < 0 ? 'l' : 'r'; if ((b.dataset.dir || '') !== dir) b.dataset.dir = dir; }
    }
  }
  hooks.onOwnEyes = place;
  return {next, tick, can, on:() => allow, allow(v){ allow = !!v; if (!allow && G3.isOwn()) G3.setHelm(false); tick(); }, take, get mine(){ return mine; }};
})();
