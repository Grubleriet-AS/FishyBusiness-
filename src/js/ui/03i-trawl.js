// ---------- the trawl on the screen (steg 32a, H4a of docs/planer/havsteget-h4-tral.md; the tow itself is core/10f-trawl.js) ----------
// «Sett ut trålen» opens the chart with the tow drawn from the boat to where it ends (V2 A, Jonas 11.11.2026: one tap in the chart): a tap or
// a drag of the end moves it, and the line is tried against the bottom, the rules and the gear in the sea before she shoots. It is red with
// the reason when the answer is no, and a ring stands where on the line it is. The bar and the pointer are «Sett ut»'s own
// (ui/03d-setmode.js), which asks here when SETM.to is set. While she tows, «Hal» takes the trawl in from where she is.
// the reason the trawl cannot go out whatever the line (no crew, too much weather, the trawl torn), or null
const trwOff = () => { const r = trwReady(); return r ? [r.no, r.en] : null; };
// the answer for the line as it stands, kept until the line, the boat (100 m) or the ten minutes change; asked again each second while the
// chart along it is still being fetched
const TRWC = {k:'', at:0, v:null, w:0};
function trwLine(){
  const p = S.boat.pos, to = SETM.to, k = [p.x.toFixed(1), p.y.toFixed(1), to.x.toFixed(3), to.y.toFixed(3), Math.floor(S.t / 10), S.lang].join('|'), v = TRWC.v;
  if (TRWC.k === k && v && !(v[0] && v[0].k === 'kart' && performance.now() - TRWC.at > 1000)) return v;
  TRWC.k = k; TRWC.at = performance.now(); TRWC.v = trwCheck(p, to);
  // (the bar and the line are drawn only when something is moved: while the chart is on its way they are drawn anew by themselves)
  if (TRWC.v[0] && TRWC.v[0].k === 'kart' && !TRWC.w) TRWC.w = setTimeout(() => { TRWC.w = 0; if (SETM && SETM.to){ renderDyn(); renderSetBar(); } }, 1100);
  return TRWC.v;
}
const trwRef = r => r.ref ? ' (' + (S.lang === 'no' ? r.ref.replace(/^H(?=østings)/, 'h') : r.ref) + ')' : '';
function trwSetWhy(){ if (S.boat.status !== 'idle') return GL('Båten må ligge stille for å sette.', 'The boat must lie still to set.'); const o = trwOff(); if (o) return GL(o[0], o[1]); const r = trwLine()[0]; if (!r) return null;
  // what to do about it: the ring (trwBadSvg) is where the line meets it, and at the boat herself no end of the line helps
  const how = !r.p || ['langt', 'kort', 'kart'].includes(r.k) ? '' : dist(r.p, S.boat.pos) < 0.3 ? GL(' Flytt båten først.', ' Move the boat first.') : GL(' Flytt enden så slepet går klar av ringen.', ' Move the end so the tow goes clear of the ring.');
  return GL(r.no, r.en) + trwRef(r) + how; }
// the first line offered: 15 nautical miles, four hours, on her heading or the nearest course to it that is allowed. A course whose chart is not in yet is taken as
// it is: the bar says so and asks again
function trwAim(){
  const b = S.boat, h0 = b.heading || 0, r = 15 * NM * gridScale(b.pos), at = d => ({x:b.pos.x + Math.sin(h0 + d) * r, y:b.pos.y - Math.cos(h0 + d) * r});
  for (let i = 0; i < 24; i++){ const q = at((i % 2 ? 1 : -1) * Math.ceil(i / 2) * Math.PI / 12), c = trwCheck(b.pos, q); if (!c.length || c[0].k === 'kart') return q; }
  return at(0);
}
function trwSetStart(){ const o = trwOff(); if (o){ toast(GL(o[0], o[1])); return; } SETM = {kind:'tral', to:trwAim(), n:1, max:1, fix:true}; setModeOpen(); }
// the line's name and figures in the bar: how far, and how long until the trawl is aboard again
function trwSetLbl(){ const L = trwNm(S.boat.pos, SETM.to), k = {st:'skyt', f:0, p:S.boat.pos, a:S.boat.pos, b:SETM.to, d:mapReadyAt(S.boat.pos, 0) ? depthF(S.boat.pos) : 300, kg:{}}; return GL('Slep på ' + fmt(L, 1) + ' nautiske mil', 'Tow of ' + fmt(L, 1) + ' nautical miles') + ' · ' + dur(trwLeft(k) / 60); }
function trwSetFig(){ const p = S.boat.pos, e = SETM.to, d = q => mapReadyAt(q, 0) ? Math.round(depthF(q)) : null, d0 = d(p), d1 = d(e); return GL('Kurs ', 'Course ') + deg3s(trueDeg(Math.atan2(e.x - p.x, -(e.y - p.y)), p)) + ' · ' + (d0 == null ? '' : d1 == null ? d0 + ' m ' + GL('dyp her', 'deep here') + ' · ' : d0 + '–' + d1 + ' m ' + GL('dyp', 'deep') + ' · ') + inReal(trwLeft({st:'skyt', f:0, p, a:p, b:e, d:d0 || 300, kg:{}})); }
function trwSetGo(){ const r = trwStart(SETM.to); return r ? GL(r.no, r.en) : null; }
// where on the line the answer is no
function trwBadSvg(u){ const r = trwLine().filter(x => x.p && !['langt', 'kort', 'kart'].includes(x.k)).slice(0, 4); return r.map(x => '<circle cx="' + x.p.x + '" cy="' + x.p.y + '" r="' + (9 * u) + '" fill="none" stroke="#e5484d" stroke-width="' + (2.5 * u) + '"/>').join(''); }
// the tow under way in the chart: what is done as a full line, the rest dashed to where it ends
function trwSvg(u){
  const b = S.boat, k = b.slep; if (!k) return ''; const c = '#ffb020', seg = (p, q, x) => '<line x1="' + p.x + '" y1="' + p.y + '" x2="' + q.x + '" y2="' + q.y + '" class="tralline" stroke="' + c + '" stroke-width="' + (2.6 * u) + '" stroke-linecap="round"' + x + '/>';
  const go = k.st === 'skyt' || k.st === 'slep', far = dist(b.pos, k.b) > 6 * u;
  return seg(k.a, b.pos, '') + (go && far ? seg(b.pos, k.b, ' opacity=".7" stroke-dasharray="' + (6 * u) + ' ' + (6 * u) + '"') + '<circle cx="' + k.b.x + '" cy="' + k.b.y + '" r="' + (5 * u) + '" fill="' + c + '" stroke="#0d1b24" stroke-width="' + (1.4 * u) + '"/>' : '') +
    '<circle cx="' + k.a.x + '" cy="' + k.a.y + '" r="' + (3.5 * u) + '" fill="' + c + '" stroke="#0d1b24" stroke-width="' + (1.2 * u) + '"/>';
}
// the catch sensors along the bag: each says when the bag has filled to it, so the player knows more than so many tonnes and no more
const TRW_SENS = [2, 5, 10, 15, 20, 30], trwSens = k => { const t = trwBagKg(k) / 1000; return TRW_SENS.filter(x => t >= x).pop() || 0; };
// what she does with the trawl: [the whole line, in English, the short one, in English]
function trwText(){
  const b = S.boat, k = b.slep; if (!k) return null; const left = dur(trwLeft(k) / 60), st = trwMin(k, k.st) * (1 - k.f), m = dur(st / 60), d = mapReadyAt(b.pos, 0) ? Math.round(depthF(b.pos)) : k.d, s = trwSens(k), t = k.st === 'sekk' ? fmt(k.tot / 1000, 1) : null;
  return k.st === 'skyt' ? ['Setter ut trålen · ' + m + ' til den er på bunnen', 'Shooting the trawl · ' + m + ' until it is on the bottom', 'Setter ut trålen', 'Shooting']
    : k.st === 'slep' ? ['Sleper på ' + d + ' m · ' + (helmOn() ? 'du styrer' : left + ' til trålen er om bord') + (s ? ' · over ' + s + ' tonn i sekken' : ''), 'Towing at ' + d + ' m · ' + (helmOn() ? 'you steer' : left + ' until the trawl is aboard') + (s ? ' · over ' + s + ' tonnes in the bag' : ''), 'Sleper', 'Towing']
    : k.st === 'hal' ? ['Haler trålen · ' + m, 'Hauling the trawl · ' + m, 'Haler trålen', 'Hauling'] : ['Tømmer sekken, ' + t + ' tonn · ' + m, 'Emptying the bag, ' + t + ' tonnes · ' + m, 'Tømmer sekken', 'Emptying the bag'];
}
// the last haul as the catch logbook has it: rows of the class cl (Om bord: ph-kv, 05b-work.js; the chart's fish panel: kv)
function trwRows(cl){
  const l = S.boat.slepL; if (!l || !l.u) return ''; const kv = (a, b) => '<div class="' + cl + '"><span>' + a + '</span><span>' + b + '</span></div>', W = TRW_WHY[l.why], G = (typeof GUIDE !== 'undefined' && GUIDE.COL) || {}, rest = l.kg - Object.values(l.sp).reduce((x, y) => x + y, 0);
  return kv(GL('Om bord', 'Aboard'), dayStr(l.t / 60) + ' ' + hm(l.t / 60)) + kv(GL('Slept', 'Towed'), dur(l.u / 60) + ' · ' + fmt(l.nm, 1) + ' nm') + kv(GL('Fangst, rund vekt', 'Catch, round weight'), '<b>' + fmt(l.kg, 0) + ' kg</b>') +
    Object.entries(l.sp).map(([sp, kg]) => kv('<i class="trsp" style="background:' + (G[sp] || '#5b6c76') + '"></i>' + SPECIES[sp][S.lang], fmt(kg, 0) + ' kg')).join('') + (rest >= 1 ? kv('<i class="trsp" style="background:#5b6c76"></i>' + GL('Annet', 'Other'), fmt(rest, 0) + ' kg') : '') +   // (slepL keeps the five heaviest species)
    kv(GL('Under minstemålet', 'Under the minimum size'), '<span class="' + (l.un > 15 ? 'r2' : 'r0') + '">' + fmt(l.un, 0) + ' % ' + GL('av fiskene · høyst 15 %', 'of the fish · at most 15 %') + '</span>') + (W && W[0] ? '<p class="' + (cl === 'kv' ? 'note' : 'ph-note') + '">' + GL(W[0], W[1]) + '</p>' : '');
}
// the trawl's card in Om bord: what it does now, and the last haul
function trwCard(){
  const x = trwText(), r = trwRows('ph-kv'); if (!x && !r) return '';
  return '<div class="ph-card"><h4>' + GL('Trålen', 'The trawl') + '</h4>' + (x ? '<p>' + GL(x[0], x[1]) + '</p>' : '') + (r ? '<div class="vsec"><h5>' + GL('Siste hal', 'Last haul') + '</h5>' + r + '</div>' : '') + '</div>';
}
// the fish panel of a trawler, in the place of the jig's start and stop
function trwPanel(){
  const b = S.boat, h = [];
  if (b.slep){ const x = trwText(); h.push('<p>' + GL(x[0], x[1]) + '</p>'); if (['skyt', 'slep'].includes(b.slep.st)) h.push('<div class="btns"><button class="btn primary" data-act="stopfish">' + GL('Hal trålen', 'Haul the trawl') + '</button></div>'); }
  else if (b.status === 'idle'){ const o = trwOff(); h.push('<div class="btns"><button class="btn primary" data-act="tralset"' + (o ? ' disabled' : '') + '>' + GL('Sett ut trålen', 'Shoot the trawl') + '</button></div>' + (o ? '<p class="note">' + GL(o[0], o[1]) + '</p>' : '')); }
  else h.push('<p class="note">' + GL('Legg båten stille på feltet for å sette ut trålen.', 'Lie still on the ground to shoot the trawl.') + '</p>');
  const r = trwRows('kv'); return h.join('') + (r ? '<h3>' + GL('Siste hal', 'Last haul') + '</h3>' + r : '');
}
