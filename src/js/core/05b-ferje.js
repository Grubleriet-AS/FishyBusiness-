// The car ferries along the whole coast (Ø15 N3 of docs/planer/npc-flaaten.md, 11.11.2026; docs/systemer/npc-trafikk.md 4.18). Every
// crossing of data/ferje.json (tools/npc/ferje.py: Entur's national timetable, NLOD; the fairways found in the game's own 25 m mask)
// is sailed as a pure function of the shared clock: the ferries leave when the timetable says, take the crossing's time over the
// leg, lie at the ferry quay between the journeys and through the night, and take no fish. The same clock gives the same ferry at the
// same place for every player, also when nobody is there to see her. Only the crossings within AIS_KM of the boat you follow are worked
// out (ferjeNear, called by npcStates in 05-vessels.js, as coastNear is).
//
// The timetable has departures, not vessels. The journeys of a week are dealt out to as few ferries as can sail them (ferjeChain): a
// journey is taken by the ferry that has lain longest at its quay, and by a new one when none lies there. Each ferry is then a list
// of journeys through the week, and where she is at a minute is the journey she is on or the quay her last one ended at.
//
// No real vessel, owner or operator is in the data or here (Jonas 07.10.2026; choice 2 A 05.11.2026): the ferries' names are put
// together from two lists, by a seed from the crossing's quays, so everybody sees the same name.
//
// Senja's own ferry «MF Senjasund» (Botnhamn - Brensholmen, May to September, every 90 minutes 07-21, 12 knots) is one crossing among
// the others, with the route, the name, the id ('ferje') and the size she has always had.
//
// N4 (12.11.2026): the express boats (y 1, route type 1014) and the local passenger ferries (y 2, 1008) are crossings of the same kind,
// with their own sizes, their own wind limits (an express boat stops in less) and «MS» names. They are type 'ferry' in the game (the
// same ferry box in 3D and the same rules of the road till N7 has their models); the AIS card tells them apart by n.ex. The coastal
// route Bergen - Kirkenes (data k) is one round journey with its calls and times from Entur, leaving Bergen every day: the departure
// of day d is sailed by ship d mod n, so each ship goes round in n days (11) and is a pure function of the clock as the ferries are
// (kystStates). Senja's hand-laid «MS Kystpilen» is gone: she is one of these ships, and at Finnsnes they call by the timetable.
const FERJE_D = /*@include(data/ferje.json)*/null;
// length, beam and draught (m) by the crossing's kind (ferje.json y: car ferry, express boat, passenger ferry) and size class (k: an
// estimate from the departures a day and the longest leg, or for an express boat the longest journey)
const FERJE_SIZE = [[[34.0, 9.6, 2.6], [64.0, 13.4, 3.4], [112.0, 17.5, 4.4]], [[27.0, 8.6, 1.3], [35.0, 10.5, 1.6]], [[19.9, 6.5, 1.9], [28.0, 8.0, 2.4]]];
// a departure is cancelled when the wind at the quay is this or more (m/s), by the kind and the size class: a strong gale stops the
// small car ferries, a storm the large ones; an express boat (a light catamaran at 25-35 knots) stops at the start of a strong gale,
// a small passenger ferry a little after. The boat then lies where she is till a journey leaves from that quay in weather she sails in.
const FERJE_WIND = [[20, 22, 25], [16, 16], [18, 18]];
// the coastal route's ships: their made-up names (the first is Senja's old «MS Kystpilen»), call signs, the owner, and length, beam and
// draught by turn (the ships of the route are 116-138 m)
const KYST_NAMES = ['MS Kystpilen', 'MS Havbrisen', 'MS Fjordstjerna', 'MS Skumtoppen', 'MS Leiarvind', 'MS Nordvarden', 'MS Bølgeslag', 'MS Kystvarden', 'MS Sundbrisen', 'MS Fyrlykta', 'MS Morgenrøden', 'MS Havgløtt'];
const KYST_CS = ['LAKY', 'LAKV', 'LAKT', 'LAKR', 'LAKP', 'LAKN', 'LAKL', 'LAKJ', 'LAKG', 'LAKE', 'LAKC', 'LAKA'];
const KYST_OWN = 'Kystruta AS';
const KYST_SIZE = [[121.8, 21.0, 4.9], [135.8, 21.5, 5.1], [123.3, 19.2, 4.7]];
const FERJE_WEEK = 10080;
const FERJE_N1 = ['Stor', 'Lang', 'Ytter', 'Inner', 'Nord', 'Sør', 'Vest', 'Aust', 'Blå', 'Grå', 'Kvit', 'Høg', 'Låg', 'Brei', 'Djup'];
const FERJE_N2 = ['skjæret', 'båen', 'flua', 'straumen', 'leia', 'tangen', 'odden', 'taren', 'dønninga', 'bråttet', 'kavlen', 'fallet', 'røsta', 'drivet', 'draget'];
// the express boats' second part (a fast bird or a wind), so «MS Yttertern» is not mistaken for a car ferry
const FERJE_X2 = ['terna', 'svalen', 'lomen', 'skarven', 'spoven', 'krykkja', 'falken', 'pilen', 'vinden', 'brisen', 'kastet', 'sprøyten', 'glimtet', 'strålen', 'fløyten'];
const FERJE = {s:null, q:[], sum:null, legs:new Map(), k:null};
function ferjeInit(){
  if (FERJE.s) return FERJE;
  const D = FERJE_D || {q:[], l:[], s:[], meta:{}}, legs = FERJE.legs;
  FERJE.q = D.q.map(q => ({name:q[0], p:{x:q[1] / 1000, y:q[2] / 1000}})); FERJE.sum = D.meta && D.meta.sumDays || null; FERJE.s = [];
  for (const [a, b, f] of D.l){ const pts = [[f[0] / 1000, f[1] / 1000]]; let x = f[0], y = f[1]; for (let i = 2; i < f.length; i += 2){ x += f[i]; y += f[i + 1]; pts.push([x / 1000, y / 1000]); }
    legs.set(a + '|' + b, prepRoute(pts)); legs.set(b + '|' + a, prepRoute(pts.slice().reverse())); }
  const add = (o, pats) => {
    const s = Object.assign({i:FERJE.s.length, ch:{}, names:{}, y:0}, o), z = o.sz || FERJE_SIZE[s.y][o.k]; s.L = z[0]; s.B = z[1]; s.T = z[2];
    s.pats = pats.map((P, i) => ({i, q:P.q, tm:P.tm, R:P.R, dur:P.tm[P.tm.length - 1]}));
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const P of s.pats) for (const R of P.R) for (const p of R.pts){ x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y); }
    s.box = [x0, y0, x1, y1]; s.key = [...new Set(s.pats.flatMap(P => P.q))].map(q => FERJE.q[q].name).join('|'); FERJE.s.push(s); return s;
  };
  for (const e of D.s) add({k:e.k, y:e.y || 0, w:e.w || null, s:e.s || null}, e.p.map(([q, tm]) => ({q, tm, R:q.slice(1).map((b, j) => legs.get(q[j] + '|' + b))})));
  // Senja's ferry: the route laid by hand (NPC_ROUTES.ferry), 90 minutes between the departures from Botnhamn 07:00-20:30 and from
  // Brensholmen 45 minutes after, at 12 knots, in May to September; she lies as she always has (berthShift), with her bow out
  const qa = FERJE.q.push({name:'Botnhamn', p:NPCR.ferry.pts[0]}) - 1, qb = FERJE.q.push({name:'Brensholmen', p:NPCR.ferryRev.pts[0]}) - 1, tc = NPCR.ferry.len / (12 * NM) * 60;
  const day = [[420].concat(Array(9).fill(90)), [465].concat(Array(9).fill(90))];
  add({k:1, sz:[49.9, 12.4, 3.1], id:'ferje', name:'MF Senjasund', cs:'LMSB', own:'Senja Ferjedrift AS', m:[4, 8], lg:true, w:{d:[0, 0, 0, 0, 0, 0, 0], t:[day]}, s:null}, [{q:[qa, qb], tm:[tc], R:[NPCR.ferry]}, {q:[qb, qa], tm:[tc], R:[NPCR.ferryRev]}]);
  // the coastal route: one round journey (a pattern like a crossing's), its ships each a crossing of one ship for ferjeAt
  if (D.k){ const K = D.k, q = K.p, P = {i:0, q, tm:K.tm, R:q.slice(1).map((b, j) => legs.get(q[j] + '|' + b)), dur:K.tm[K.tm.length - 1]};
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const R of P.R) for (const p of R.pts){ x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y); }
    FERJE.k = {P, dep:K.dep, n:K.n, box:[x0, y0, x1, y1], v:{tr:[{t0:0, t1:P.dur, P}]}, ships:Array.from({length:K.n}, (_, i) => { const z = KYST_SIZE[i % KYST_SIZE.length];
      return {i, name:KYST_NAMES[i] || 'MS Kystpilen ' + (i + 1), cs:KYST_CS[i % KYST_CS.length], L:z[0], B:z[1], T:z[2], pats:[P]}; })}; }
  return FERJE;
}
// the crossing of kind y (0 car ferry, 1 express boat, 2 passenger ferry) that calls at both quays (by their names), or undefined
function ferjeFind(a, b, y = 0){ return ferjeInit().s.find(s => { const n = s.key.split('|'); return s.y === y && n.includes(a) && n.includes(b); }); }
// the week's journeys dealt out to ferries: [{tr:[{t0, t1, P}, ...]}, ...], t0 and t1 in minutes after Monday 00:00. The deal is done
// again from where the ferries lay at the week's end till it is the same week after week (four times at most), so a ferry begins
// the week at the quay she ended it at wherever the timetable lets her.
function ferjeChain(s, W){
  const trips = [];
  for (let d = 0; d < 7; d++){ const day = W.t[W.d[d]]; for (const P of s.pats){ let t = 0; for (const dt of day[P.i] || []){ t += dt; trips.push({t0:d * 1440 + t, t1:d * 1440 + t + P.dur, P}); } } }
  trips.sort((a, b) => a.t0 - b.t0 || a.P.i - b.P.i);
  let V = [];
  for (let pass = 0; pass < 4; pass++){
    const was = V.map(v => v.q + ':' + v.free); V = V.map(v => ({q:v.q, free:v.free - FERJE_WEEK, tr:[]}));
    for (const tr of trips){ const q0 = tr.P.q[0]; let b = null; for (const v of V) if (v.q === q0 && v.free <= tr.t0 && (!b || v.free < b.free)) b = v;
      // none at the quay: one lying at another quay of the crossing sails over empty in time, where a leg joins the two (N4: the
      // express boats' and the passenger ferries' journeys often begin where the last one did not end: Arendal took 25 boats)
      if (!b){ let hp = null; for (const v of V){ if (v.q === q0 || v.free > tr.t0) continue; const P = ferjeHop(s, v.q, q0); if (P && P.dur <= 60 && v.free + 2 + P.dur <= tr.t0 && (!b || v.free < b.free)){ b = v; hp = P; } }
        if (b){ const t1 = tr.t0 - 2, t0 = t1 - hp.dur; b.tr.push({t0, t1, P:hp, empty:true}); } }
      if (!b){ b = {q:q0, free:-1e9, tr:[]}; V.push(b); } b.tr.push(tr); b.free = tr.t1; b.q = tr.P.q[tr.P.q.length - 1]; }
    if (pass && V.length === was.length && V.every((v, i) => v.q + ':' + v.free === was[i])) break;
  }
  V = V.filter(v => v.tr.length);
  // a ferry whose week ends at another quay than it begins at (an odd number of crossings, a round that is not closed) sails over
  // empty ten minutes after her last journey, where a pattern of the crossing goes that way and there is time before Monday's first
  for (const v of V){ const a = v.tr[v.tr.length - 1], b = v.tr[0], q0 = a.P.q[a.P.q.length - 1], q1 = b.P.q[0]; if (q0 === q1) continue;
    const P = s.pats.find(P => P.q[0] === q0 && P.q[P.q.length - 1] === q1) || ferjeHop(s, q0, q1); if (!P || a.t1 + 10 + P.dur > b.t0 + FERJE_WEEK) continue;
    v.tr.push({t0:a.t1 + 10, t1:a.t1 + 10 + P.dur, P, empty:true}); }
  return V;
}
// one leg of the crossing from quay a to b as a pattern of its own (for a ferry sailing over empty), or null
function ferjeHop(s, a, b){
  for (const P of s.pats) for (let j = 0; j < P.R.length; j++){ const dep = j ? P.tm[2 * j - 1] : 0, dur = P.tm[2 * j] - dep;
    if (P.q[j] === a && P.q[j + 1] === b) return {i:-1, q:[a, b], tm:[dur], R:[P.R[j]], dur};
    if (P.q[j] === b && P.q[j + 1] === a && FERJE.legs.has(a + '|' + b)) return {i:-1, q:[a, b], tm:[dur], R:[FERJE.legs.get(a + '|' + b)], dur}; }
  return null;
}
// which of a ferry's journeys are sailed in the week that began at hour H0: not one that leaves in a wind over her limit, and not one
// from a quay she is not at because of it. Worked out once per ferry and week.
function ferjeSailed(s, v, H0){
  const M = v.okm || (v.okm = new Map()); if (M.has(H0)) return M.get(H0); if (M.size > 3) M.clear();   // (this week and the next, for a track or a look ahead across Sunday night)
  const lim = FERJE_WIND[s.y][s.k], ok = []; let q = v.tr[0].P.q[0];
  for (const tr of v.tr){ const go = tr.P.q[0] === q && windAt(H0 + tr.t0 / 60, FERJE.q[q].p) < lim; ok.push(go); if (go) q = tr.P.q[tr.P.q.length - 1]; }
  M.set(H0, ok); return ok;
}
// where a ferry is w minutes into the week: under way on a leg of the journey she is on, or at the quay. The legs are sailed at an
// even speed between the timetable's departure and arrival, from half her length off the one quay to half her length off the other
// (her middle is what is placed), where she lies with her bow in.
// the point she lies at, o (km) short of the end of leg R: fixed per leg and length, so kept (npcStates asks each look for every one under way)
const FERJE_DQ = new WeakMap();
function ferjeDock(R, o){ let M = FERJE_DQ.get(R); if (!M) FERJE_DQ.set(R, M = new Map()); let q = M.get(o); if (!q){ q = atRoute(R, R.len - o).p; M.set(o, q); } return q; }
function ferjeAt(s, v, w, ok){
  let lo = 0, hi = v.tr.length - 1, k = -1; while (lo <= hi){ const m = (lo + hi) >> 1; if (v.tr[m].t0 <= w){ k = m; lo = m + 1; } else hi = m - 1; }
  while (ok && k >= 0 && !ok[k]) k--;
  let tr, e; if (k < 0){ tr = v.tr[v.tr.length - 1]; e = w + FERJE_WEEK - tr.t0; if (ok && !ok[v.tr.length - 1]){ tr = v.tr[0]; e = -1; } } else { tr = v.tr[k]; e = w - tr.t0; }
  const P = tr.P, T = P.tm, n = P.R.length, off = R => s.lg ? 0 : Math.min(s.L / 2000 + 0.008, R.len * 0.25);
  const lie = (R, end) => { if (s.lg && P.q[end ? n : 0] === s.pats[0].q[0]){ const a = atRoute(s.pats[0].R[0], 0); return {p:a.p, hd:a.hd, v:0, q:P.q[end ? n : 0]}; }
    const a = atRoute(R, end ? R.len - off(R) : off(R)); return {p:a.p, hd:end ? a.hd : a.hd + Math.PI, v:0, q:P.q[end ? n : 0], R, end, o:off(R)}; };
  if (e < 0) return lie(P.R[0], false);
  for (let j = 0; j < n; j++){
    const dep = j ? T[2 * j - 1] : 0, arr = T[2 * j], R = P.R[j], o = off(R);
    if (e < dep){ const R0 = P.R[j - 1], a = atRoute(R0, R0.len - off(R0)); return {p:a.p, hd:a.hd, v:0, q:P.q[j], R:R0, end:true, o:off(R0)}; }
    // (under way: where she will lie at the end of the leg, and in how many hours, so one who keeps clear of her knows she stops there:
    // colregSit's dock, AS1 14.11.2026, Fitjar, where she laid to at her quay right on the line of one who passed astern of her)
    if (e < arr){ const run = R.len - 2 * o, a = atRoute(R, o + run * (e - dep) / (arr - dep)), q = ferjeDock(R, o);
      return {p:a.p, hd:a.hd, v:Math.round(run / ((arr - dep) / 60) / NM / gridScale(a.p) * 10) / 10, dock:{x:q.x, y:q.y, t:(arr - e) / 60}}; }
  }
  return lie(P.R[n - 1], true);
}
// the week the clock is in: the minutes since Monday 00:00, the hour that Monday began, the month, and whether it is the summer week's time
function ferjeClock(H){
  const d = gDate(H), w = ((d.getUTCDay() + 6) % 7) * 1440 + d.getUTCHours() * 60 + d.getUTCMinutes() + d.getUTCSeconds() / 60 + d.getUTCMilliseconds() / 60000;
  const doy = Math.floor((Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 0)) / 864e5), sd = FERJE.sum;
  return {w, H0:Math.round((H - w / 60) * 1000) / 1000, mon:d.getUTCMonth(), sum:!!sd && doy >= sd[0] && doy <= sd[1]};
}
function ferjeName(s, vi){
  if (s.name) return s.name; if (s.names[vi]) return s.names[vi];
  const used = new Set(Object.values(s.names)); let h = hashStr(s.key + '|' + vi), nm;
  const N2 = s.y === 1 ? FERJE_X2 : FERJE_N2;
  do { nm = (s.y ? 'MS ' : 'MF ') + FERJE_N1[h % FERJE_N1.length] + N2[Math.floor(h / FERJE_N1.length) % N2.length]; h = (h + 7919) >>> 0; } while (used.has(nm));
  return s.names[vi] = nm;
}
// a crossing's ferries at hour H: [{id, name, type:'ferry', p, hd, v, L, B, T}], as the timetable has them (wx false) or with the
// departures the weather stopped left out (the default). None outside the crossing's months or when it has no week for the season.
// at: the quays' rows (ferjeRow), shared by every crossing and the coastal route that ferjeNear asks,
// so the ships of different crossings at one quay lie one behind the other too, not in each other (tilbakemelding #677)
function ferjeStates(s, H, wx = true, C = ferjeClock(H), only, at = new Map()){
  if (s.m && (C.mon < s.m[0] || C.mon > s.m[1])) return [];
  const sk = C.sum && s.s ? 's' : 'w', W = s[sk]; if (!W) return [];
  let V = s.ch[sk]; if (!V){ V = s.ch[sk] = ferjeChain(s, W); for (let vi = 0; vi < V.length; vi++) ferjeName(s, vi); }   // (named in order, so a name never depends on who was asked for first)
  const out = [];
  for (let vi = 0; vi < V.length; vi++){
    const a = ferjeAt(s, V[vi], C.w, wx && !s.lg ? ferjeSailed(s, V[vi], C.H0) : null);
    // two ferries at the same quay lie one behind the other along the leg, a length and 15 m apart (the first by her number at the quay)
    if (a.R && !s.lg) ferjeRow(a, s.L, s.B, at);
    const id = s.id || 'j' + s.i + '.' + vi; if (only && only !== id) continue;
    const n = {id, name:ferjeName(s, vi), type:'ferry', p:s.lg ? berthShift(a.p, 'ferje', true) : a.p, hd:a.hd, v:a.v, L:s.L, B:s.B, T:s.T}; if (s.cs){ n.cs = s.cs; n.own = s.own; }   // (her made-up call sign and owner, for the AIS card)
    if (a.dock && !s.lg) n.dock = a.dock;
    if (s.y) n.ex = s.y;   // an express boat (1) or a passenger ferry (2), for the AIS card
    out.push(n);
  }
  return out;
}
// the coastal route's ships at hour H: [{id:'kyst<i>', name, type:'coastal', p, hd, v, L, B, T, cs, own}]. The departure from Bergen of
// day d (the clock's own days, at the timetable's time) is sailed by ship d mod n; a ship is on the journey she began last, or lies at
// Bergen till her next. She sails in all weather (the route's ships do; a call left out in a storm is not in the game).
function kystStates(H, only, at = new Map()){
  const K = ferjeInit().k, out = []; if (!K) return out;
  const t = gDate(H).getTime() / 60000, d0 = Math.floor((t - K.dep) / 1440);
  for (const sh of K.ships){
    const id = 'kyst' + sh.i; if (only && only !== id) continue;
    const d = d0 - (((d0 - sh.i) % K.n) + K.n) % K.n, a = ferjeAt(sh, K.v, t - (d * 1440 + K.dep), null);
    if (a.R) ferjeRow(a, sh.L, sh.B, at);   // (two at one quay: one behind the other, as the ferries)
    const n = {id, name:sh.name, type:'coastal', p:a.p, hd:a.hd, v:a.v, L:sh.L, B:sh.B, T:sh.T, cs:sh.cs, own:KYST_OWN}; if (a.dock) n.dock = a.dock;
    out.push(n);
  }
  return out;
}
// the quays' rows: quays within 150 m of each other are one (the coastal route's «Tromsø» lies 100 m from the express boats' Prostneset)
function ferjeQk(){
  const F = FERJE; if (!F.qk){ F.qk = F.q.map((q, i) => i); for (let i = 0; i < F.q.length; i++) for (let j = 0; j < i; j++) if (dist(F.q[i].p, F.q[j].p) < 0.15){ F.qk[i] = F.qk[j]; break; } }
  return F.qk;
}
// whether two hulls ({p, hd, L, B}, km and m) come within 7 m end to end or a metre side to side (separating axes)
function ferjeHit(a, b){
  const dx = b.p.x - a.p.x, dy = b.p.y - a.p.y, U = [[Math.sin(a.hd), -Math.cos(a.hd)], [Math.cos(a.hd), Math.sin(a.hd)], [Math.sin(b.hd), -Math.cos(b.hd)], [Math.cos(b.hd), Math.sin(b.hd)]];
  const h = [(a.L + 14) / 2000, (a.B + 2) / 2000, (b.L + 14) / 2000, (b.B + 2) / 2000];
  for (const [ux, uy] of U){ let r = 0; for (let k = 0; k < 4; k++) r += h[k] * Math.abs(U[k][0] * ux + U[k][1] * uy); if (Math.abs(dx * ux + dy * uy) >= r) return false; }
  return true;
}
// a ship of L x B m lying at quay a.q (ferjeAt's lie), placed in the row at (quay row -> the hulls lying there already, from every
// crossing and the coastal route ferjeNear asks): where she lies alone, else a length and 15 m out along her own leg at a time till
// she is clear of them, and no more than 0.45 of the leg out (tilbakemelding #677: before, only those of her own crossing were kept apart)
function ferjeRow(a, L, B, at){
  const k = ferjeQk()[a.q], row = at.get(k) || at.set(k, []).get(k), max = a.R.len * 0.45;
  let h = {p:a.p, hd:a.hd, L, B};
  for (let i = 1; row.some(o => ferjeHit(o, h)); i++){ const d = Math.min(a.o + i * (L + 15) / 1000, max); h = {p:atRoute(a.R, a.end ? a.R.len - d : d).p, hd:a.hd, L, B}; if (d >= max) break; }
  a.p = h.p; row.push(h);
}
// one crossing asked for alone: the rows at her quays as the whole list has them, from the coastal route and the crossings before her
// that call at one of them (worked out once per crossing)
function ferjeRowBefore(s, H, C, at){
  if (!s.prev){ const qk = ferjeQk(), qs = new Set(s.pats.flatMap(P => P.q.map(q => qk[q]))), sh = q => qs.has(qk[q]);
    s.prev = FERJE.s.slice(0, s.i).filter(o => !o.lg && o.pats.some(P => P.q.some(sh))); s.kq = !!FERJE.k && FERJE.k.P.q.some(sh); }
  if (s.kq) kystStates(H, null, at);
  for (const o of s.prev) ferjeStates(o, H, true, C, null, at);
}
// the ferries and the coastal route's ships within AIS range of the boat you follow (Senja's own ferry wherever she is, as before:
// aisShown hides her beyond the range), or the one asked for
function ferjeNear(H, only){
  const out = []; if (only && only !== 'ferje' && only[0] !== 'j' && only.indexOf('kyst') !== 0) return out;
  const F = ferjeInit(), pos = S && S.boat && S.boat.pos, C = ferjeClock(H), R = AIS_KM, at = new Map();
  if (F.k && (only ? only.indexOf('kyst') === 0 : pos && pos.x >= F.k.box[0] - R && pos.x <= F.k.box[2] + R && pos.y >= F.k.box[1] - R && pos.y <= F.k.box[3] + R))
    for (const n of kystStates(H, only, at)) if (only || dist(n.p, pos) <= R) out.push(n);
  if (only && only.indexOf('kyst') === 0) return out;
  for (const s of F.s){
    if (only ? (s.id ? only !== s.id : only.indexOf('j' + s.i + '.') !== 0) : !s.lg && (!pos || pos.x < s.box[0] - R || pos.x > s.box[2] + R || pos.y < s.box[1] - R || pos.y > s.box[3] + R)) continue;
    if (only && !s.lg) ferjeRowBefore(s, H, C, at);
    for (const n of ferjeStates(s, H, true, C, only, at)) if (only || s.lg || dist(n.p, pos) <= R) out.push(n);
  }
  return out;
}
