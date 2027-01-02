// ---------- «Sett ut»: draw the gear on the chart as a line out from the boat, as long as the gear is, and confirm ----------
// The line starts at the boat and is exactly as long as the string: nets 30 m each, line 1.5 m a hook, pots 25 m apart, the same
// lengths startSet uses (core/10-gear.js). Drag its end, or tap the chart, to turn it; − and + change how much goes out where that
// can change (a net string is set whole). The line turns red with the reason when its end is on land or in under 5 m of water, when
// it crosses land, or when the rules say no. «Sett ut» sets it exactly where it is drawn. SETM itself is declared in 03-map.js.
// The wrasse pots (23.12.2026, tests/leppetest.py) have their own: 8 m apart, on 2 m of water or more, and their own name.
const setLep = c => c.kind === 'teine' && !!c.spec && c.spec.pot === 'lep';
const setUnitKm = c => c.kind === 'garn' ? GEAR.garn.km : c.kind === 'line' ? lineKm(c.spec.lk, LINE_KINDS[c.spec.lk].hooks) : setLep(c) ? POTS.lep.km : GEAR.teine.km;
const setKm = () => SETM.n * setUnitKm(SETM);
const setSpec = () => SETM.kind === 'garn' ? SETM.spec : Object.assign({}, SETM.spec, {n:SETM.n});
// (SETM.to: a trawl's tow, drawn to a place and not to a length, ui/03i-trawl.js)
function setEnd(){ if (SETM.to) return SETM.to; const p = S.boat.pos, km = setKm(); return {x:p.x + Math.sin(SETM.hdg) * km, y:p.y - Math.cos(SETM.hdg) * km}; }
function setLabelNow(){
  if (SETM.to) return trwSetLbl();
  const n = SETM.n, L = (no, en) => S.lang === 'no' ? no : en;
  if (SETM.kind === 'garn') return L(SETM.lbl[0], SETM.lbl[1]);
  // the bait goes with the choice (setChoices: «4 stamper bankline · makrell»)
  const bk = BAITS[SETM.spec.bait], bt = bk ? L(' · ' + bk.no.toLowerCase(), ' · ' + bk.en.toLowerCase()) : '';
  if (SETM.kind === 'line'){ const K = LINE_KINDS[SETM.spec.lk]; return L(n + ' ' + (n === 1 ? 'stamp' : 'stamper') + ' ' + K.no.toLowerCase(), n + ' ' + (n === 1 ? 'tub' : 'tubs') + ' of ' + K.en.toLowerCase()) + bt; }
  if (setLep(SETM)){ const k = lepBait(n, SETM.spec.bait), P = POTS.lep; return n + ' ' + (n === 1 ? L(P.one[0], P.one[1]) : L(P.no, P.en).toLowerCase()) + ' · ' + (k ? L(BAITS[k].no, BAITS[k].en).toLowerCase() : L('uten agn', 'no bait')); }
  return potsN(n) + bt;
}
// why the gear cannot go out as drawn, or null
function setWhy(){
  if (SETM.to) return trwSetWhy();
  const p = S.boat.pos, e = setEnd(), L = (no, en) => S.lang === 'no' ? no : en;
  if (S.boat.status !== 'idle') return L('Båten må ligge stille for å sette.', 'The boat must lie still to set.');
  const r = gearRules(SETM.kind, setSpec(), p, SETM.hdg); if (r) return r[0];
  if (isLand(e)) return L('Enden av redskapet havner på land.', 'The end of the gear lands on land.');
  if (!legClear(p, e)) return L('Redskapet krysser land.', 'The gear crosses land.');
  if (setLep(SETM)) return depthF(e) < 2 ? L('For grunt ved enden: under 2 m.', 'Too shallow at the end: under 2 m.') : null;
  if (depthF(e) < 5) return L('For grunt ved enden: under 5 m.', 'Too shallow at the end: under 5 m.');
  return null;
}
// a warning that does not stop the setting (spilltest 3, U11): Greenland halibut nets while the direct fishery is closed, when the halibut can
// only be bycatch (7 % of the week's landings; the rest is confiscated at the landing, ui/08-actions.js)
function setWarn(){
  const L = (no, en) => S.lang === 'no' ? no : en;
  if (SETM.kind === 'garn'){ const l = ((S.pgear || {}).nets || []).find(x => x.id === (SETM.spec || {}).nid);
    if (l && netTy(l) === 'kveite' && !bkDirect(S.t / 60, BOAT.len)) return L('Direktefisket etter blåkveite er stengt nå. Blåkveite kan bare være bifangst, høyst 7 % av ukas landinger, og resten blir inndratt.', 'The direct fishery for Greenland halibut is closed now. It can only be bycatch, at most 7 % of the week\'s landings, and the rest is confiscated.'); }
  // (steg 349: the string as drawn crosses or crowds someone else's gear; the sea is shared, so it is said and not refused)
  return SETM.to ? null : nbWarn(S.boat.pos, setEnd(), typeof FRIENDS !== 'undefined' ? FRIENDS.names() : []);
}
function setModeStart(c){
  const L = (no, en) => S.lang === 'no' ? no : en;
  if (S.boat.status !== 'idle'){ toast(L('Båten må ligge stille for å sette.', 'The boat must lie still to set.')); return; }
  // (a line starts on one tub and the player adds the rest with +, Discord 10.12.2026: «ville heller at den velger 1 stamp automatisk»;
  // all the tubs at once zoomed the chart far out on a phone. The autoline's lengths and the pots start as before)
  const one = c.kind === 'line' && !(c.spec && isAuto(c.spec.lk));
  SETM = {kind:c.kind, spec:Object.assign({}, c.spec), n:one ? Math.min(1, c.n) : c.n, max:c.n, hdg:S.boat.heading || 0, lbl:c.lbl, fix:c.kind === 'garn'};
  // (steg 349: beside a friend's string yours starts parallel to it, core/10h-nabobruk.js)
  { const h = typeof FRIENDS !== 'undefined' ? nbHdg(S.boat.pos, SETM.hdg, PEERGEAR.filter(FRIENDS.owns), NABO.par) : null; if (h != null) SETM.hdg = h; }
  setModeOpen();
}
// the chart with the line in it (the nets, lines and pots above, and the trawl's tow)
function setModeOpen(){
  if (typeof DOCK !== 'undefined') DOCK.close();
  if (!document.body.classList.contains('vplot')) openPlotter();
  document.body.classList.add('setmode');
  setModeFrame(); renderSetBar();
  requestAnimationFrame(() => { if (SETM){ setModeFrame(); renderSetBar(); } });
}
// zoom so the line fills about 40 % of the chart, centred on it
function setModeFrame(){
  const r = svg.getBoundingClientRect(); if (!r.height || !SETM) return;
  const want = 0.4 * Math.min(r.width, r.height) / Math.max(SETM.to ? dist(S.boat.pos, SETM.to) : setKm(), 0.03);
  view.z = clamp(want * MAP_H / r.height, 0.8, 160);
  const p = S.boat.pos, e = setEnd(); view.cx = (p.x + e.x) / 2; view.cy = (p.y + e.y) / 2;
  applyView(); scheduleStatic(); renderDyn();
}
function setSvg(u){
  if (!SETM) return '';
  const p = S.boat.pos, e = setEnd(), bad = !!setWhy(), cls = 'setline' + (bad ? ' bad' : ''), m = {x:(p.x + e.x) / 2, y:(p.y + e.y) / 2};
  // the length beside the line on its upper side, clear of the ring that shows where a tow is stopped (steg 32a)
  const len = SETM.to ? fmt(trwNm(p, e), 1) + ' nm' : fmt(setKm() * 1000, 0) + ' m', l = Math.max(1e-6, dist(p, e)), s = e.x - p.x > 0 ? 1 : -1, nx = s * (e.y - p.y) / l, ny = -s * (e.x - p.x) / l, w = len.length * 6.6 * u, o = 11 * u + Math.abs(nx) * w / 2 + Math.abs(ny) * 6 * u;
  const lab = {x:m.x + nx * o - w / 2, y:m.y + ny * o + 4 * u};
  return '<line x1="' + p.x + '" y1="' + p.y + '" x2="' + e.x + '" y2="' + e.y + '" class="' + cls + '" stroke-width="' + (3.5 * u) + '"/>' + (SETM.to ? trwBadSvg(u) : '') +
    '<circle cx="' + p.x + '" cy="' + p.y + '" r="' + (4.5 * u) + '" class="setbuoy' + (bad ? ' bad' : '') + '" stroke-width="' + (1.5 * u) + '"/>' +
    '<circle cx="' + e.x + '" cy="' + e.y + '" r="' + (16 * u) + '" class="sethandle' + (bad ? ' bad' : '') + '" stroke-width="' + (2 * u) + '"/>' +
    '<circle cx="' + e.x + '" cy="' + e.y + '" r="' + (4.5 * u) + '" class="setbuoy' + (bad ? ' bad' : '') + '" stroke-width="' + (1.5 * u) + '"/>' +
    txt(lab, len, 'wpn', 12 * u, 'stroke-width="' + (3 * u) + '"');
}
// a press near the end takes the line; elsewhere the chart pans as usual
const setGrab = mp => !!SETM && dist(mp, setEnd()) < 44 / view.px;
function setAim(mp){ const p = S.boat.pos; if (!SETM || dist(p, mp) < 1e-4) return; if (SETM.to) SETM.to = {x:mp.x, y:mp.y}; SETM.hdg = Math.atan2(mp.x - p.x, -(mp.y - p.y)); renderDyn(); renderSetBar(); }
// (a longer line frames the chart anew only when its end has left it: it zooms out no more than the line needs)
function setCount(d){ if (!SETM || SETM.fix) return; SETM.n = clamp(SETM.n + d, 1, SETM.max);
  const c = mapToClient(setEnd()), r = svg.getBoundingClientRect(), m = 24;
  if (r.height && (c.x < r.left + m || c.x > r.right - m || c.y < r.top + m || c.y > r.bottom - m)) setModeFrame();
  renderDyn(); renderSetBar(); }
function renderSetBar(){
  const el = $('setBar'); if (!el) return;
  if (!SETM){ el.hidden = true; return; }
  const L = (no, en) => S.lang === 'no' ? no : en, why = setWhy(), d = q => Math.max(0, Math.round(depthF(q)));
  el.hidden = false;
  el.querySelector('.sb-t').textContent = setLabelNow();
  // (the end of a tow can lie where the chart is not in yet, up to 15 nautical miles away: trwSetFig reads the depth only where it is)
  el.querySelector('.sb-d').textContent = SETM.to ? trwSetFig() : fmt(setKm() * 1000, 0) + ' m · ' + L('kurs ', 'course ') + deg3s(trueDeg(SETM.hdg, S.boat.pos)) + ' · ' + d(S.boat.pos) + '–' + d(setEnd()) + ' m ' + L('dyp', 'deep');
  const warn = !why && setWarn(), w = el.querySelector('.sb-w'); w.textContent = why || warn || (SETM.to ? L('Trykk i kartet der slepet skal ende, eller dra i enden av linja.', 'Tap the chart where the tow is to end, or drag the end of the line.') : L('Dra i enden av linja, eller trykk i kartet, for å velge retning.', 'Drag the end of the line, or tap the chart, to choose the direction.')); w.classList.toggle('bad', !!why); w.classList.toggle('warn', !!warn);
  el.querySelector('.sb-n').hidden = SETM.fix; el.querySelector('.sb-n b').textContent = SETM.n;
  el.querySelector('[data-sb="-"]').disabled = SETM.n <= 1; el.querySelector('[data-sb="+"]').disabled = SETM.n >= SETM.max;
  const go = el.querySelector('[data-sb=go]'); go.textContent = L('Sett ut', 'Set'); go.classList.toggle('off', !!why);
  el.querySelector('[data-sb=x]').textContent = L('Avbryt', 'Cancel');
}
// go: set the gear as drawn; otherwise just leave. Back to the deck either way, unless the chart is closed already
function setModeEnd(go, stay){
  if (!SETM) return;
  if (go){ const why = setWhy(); if (why){ toast(why); return; } const err = SETM.to ? trwSetGo() : startSet(SETM.kind, setSpec(), 0, SETM.hdg); if (err){ toast(SETM.to ? err : err[0]); return; } }
  SETM = null; document.body.classList.remove('setmode'); renderSetBar(); renderDyn(); panelDirty = true;
  if (!stay && document.body.classList.contains('vplot') && !G3.isActive()) G3.show(true, true);
  renderActs(); renderHud(); save();
}
$('setBar').addEventListener('click', e => {
  const b = e.target.closest('[data-sb]'); if (!b || b.disabled) return; const k = b.dataset.sb;
  if (k === '-' || k === '+') setCount(k === '+' ? 1 : -1); else if (k === 'x') setModeEnd(false); else if (k === 'go') setModeEnd(true);
});
