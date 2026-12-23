// ---------- aircraft over the coast (plan E4, 05.10.2026) ----------
// Regional turboprops between the coast's airports and helicopters between the bases and the hospitals, on a deterministic timetable
// like the coastal fleet: each route flies a few times a day each way between 06 and 22, by the day's hash. They fly straight between
// the fields at the cruise speed, climbing out and descending in (about 3 degrees in), and are drawn and heard in 3D within about 15 km
// (view3d.js drawAir, tools/air/fly.py). The fields are a hand list (ICAO, position in degrees) from memory, within a few hundred metres;
// the routes are a plausible network, not a real timetable.
const AIRFIELDS = {
  ENTC:[69.6833, 18.9189], ENDU:[69.0558, 18.5404], ENAN:[69.2925, 16.1442], ENEV:[68.4913, 16.6781], ENSR:[69.7868, 20.9594], ENHK:[70.4867, 22.1397],
  ENHF:[70.6797, 23.6686], ENAT:[69.9761, 23.3717], ENNA:[70.0688, 24.9735], ENHV:[71.0097, 25.9836], ENMH:[71.0297, 27.8267], ENBV:[70.8714, 29.0342],
  ENBS:[70.6005, 29.6914], ENSS:[70.3554, 31.0449], ENVD:[70.0653, 29.8447], ENKR:[69.7258, 29.8913], ENBO:[67.2692, 14.3653], ENSH:[68.2433, 14.6692],
  ENLK:[68.1525, 13.6094], ENSK:[68.5788, 15.0334], ENRS:[67.5278, 12.1036], ENRA:[66.3639, 14.3014], ENMS:[65.7840, 13.2149], ENST:[65.9568, 12.4689],
  ENBN:[65.4611, 12.2175], ENRM:[64.8383, 11.1461], ENNM:[64.4722, 11.5786], ENVA:[63.4578, 10.9240], ENKB:[63.1118, 7.8245], ENML:[62.7447, 7.2625],
  ENAL:[62.5625, 6.1197], ENOV:[62.1800, 6.0741], ENFL:[61.5836, 5.0247], ENBR:[60.2934, 5.2181], ENHD:[59.3453, 5.2084], ENZV:[58.8767, 5.6378], ENCN:[58.2042, 8.0854]
};
// helicopter places: the ambulance and rescue bases, hospitals and a heliport (positions in degrees, within a few hundred metres)
const HELIPADS = {
  unn:[69.6820, 18.9870], finnsnes:[69.2290, 17.9800], harstad:[68.7920, 16.5420], gravdal:[68.1210, 13.5030], bodo:[67.2800, 14.4050], varoy:[67.6546, 12.7270],
  hammerfest:[70.6630, 23.6900], banak:[70.0688, 24.9735], kirkenes:[69.7258, 29.8913], vadso:[70.0700, 29.7500], mo:[66.3200, 14.1700], sandnes:[65.9600, 12.4900],
  bronnoy:[65.4611, 12.2175], namsos:[64.4700, 11.5000], orland:[63.6989, 9.6040], alesund:[62.4600, 6.3500], forde:[61.4500, 5.8600], floro:[61.5836, 5.0247], sola:[58.8767, 5.6378]
};
// [from, to, flights a day each way]
const AIR_ROUTES = [
  ['ENTC', 'ENBO', 4], ['ENTC', 'ENSR', 2], ['ENSR', 'ENHK', 2], ['ENHK', 'ENHF', 2], ['ENTC', 'ENAT', 3], ['ENTC', 'ENHF', 3], ['ENTC', 'ENAN', 2], ['ENTC', 'ENEV', 2],
  ['ENAT', 'ENHF', 2], ['ENHF', 'ENHV', 3], ['ENHV', 'ENMH', 2], ['ENMH', 'ENBV', 2], ['ENBV', 'ENBS', 2], ['ENBS', 'ENSS', 2], ['ENSS', 'ENVD', 2], ['ENVD', 'ENKR', 3],
  ['ENTC', 'ENNA', 2], ['ENBO', 'ENEV', 3], ['ENBO', 'ENSH', 4], ['ENBO', 'ENLK', 4], ['ENBO', 'ENSK', 3], ['ENBO', 'ENAN', 3], ['ENBO', 'ENRS', 2], ['ENBO', 'ENRA', 3],
  ['ENBO', 'ENST', 3], ['ENST', 'ENBN', 3], ['ENST', 'ENMS', 2], ['ENBN', 'ENRM', 2], ['ENRM', 'ENNM', 2], ['ENNM', 'ENVA', 3], ['ENBN', 'ENVA', 2], ['ENVA', 'ENKB', 3],
  ['ENKB', 'ENML', 2], ['ENML', 'ENAL', 2], ['ENAL', 'ENOV', 2], ['ENOV', 'ENFL', 2], ['ENFL', 'ENBR', 4], ['ENBR', 'ENHD', 4], ['ENHD', 'ENZV', 3], ['ENZV', 'ENCN', 3]
];
const HELI_ROUTES = [
  ['unn', 'finnsnes', 2], ['unn', 'harstad', 2], ['harstad', 'gravdal', 1], ['bodo', 'gravdal', 2], ['bodo', 'varoy', 2], ['bodo', 'mo', 1], ['banak', 'hammerfest', 2],
  ['kirkenes', 'vadso', 2], ['bronnoy', 'sandnes', 2], ['orland', 'namsos', 1], ['alesund', 'forde', 1], ['floro', 'forde', 2], ['sola', 'floro', 1]
];
const AIR = {plane:{kmh:470, alt:[700, 5500]}, heli:{kmh:250, alt:[250, 500]}, view:16};
let AIRL = null;
function airLegs(){
  if (AIRL) return AIRL;
  AIRL = [];
  const add = (kind, A, B, n, k) => { const a = P(A[0], A[1]), b = P(B[0], B[1]), d = dist(a, b); if (d < 2) return;
    AIRL.push({kind, a, b, d, n, k, hd:Math.atan2(b.x - a.x, -(b.y - a.y)), dur:d / AIR[kind].kmh, alt:kind === 'heli' ? AIR.heli.alt[0] + Math.min(1, d / 150) * (AIR.heli.alt[1] - AIR.heli.alt[0]) : Math.min(AIR.plane.alt[1], AIR.plane.alt[0] + d * 22)}); };
  AIR_ROUTES.forEach(([f, t, n], i) => { add('plane', AIRFIELDS[f], AIRFIELDS[t], n, i * 2); add('plane', AIRFIELDS[t], AIRFIELDS[f], n, i * 2 + 1); });
  HELI_ROUTES.forEach(([f, t, n], i) => { add('heli', HELIPADS[f], HELIPADS[t], n, 500 + i * 2); add('heli', HELIPADS[t], HELIPADS[f], n, 500 + i * 2 + 1); });
  return AIRL;
}
// the departures of a leg on day d (hours from the epoch): spread over 06–22, a little different each day
const airDeps = (L, d) => { const out = []; for (let j = 0; j < L.n; j++) out.push(d * 24 + 6.2 + (j + 0.15 + hash(L.k * 977 + d * 131 + j * 17) * 0.7) * (15.5 / L.n)); return out; };
// the aircraft in the air at H within km of p: {kind, p, alt (m), hd, pitch, v (km/h), id}
function airStates(H, p, km){
  const out = [], R = km || AIR.view, d0 = Math.floor(H / 24);
  for (const L of airLegs()){
    // the leg's line must pass within R of p
    const ux = (L.b.x - L.a.x) / L.d, uy = (L.b.y - L.a.y) / L.d, s0 = clamp((p.x - L.a.x) * ux + (p.y - L.a.y) * uy, 0, L.d);
    if (Math.hypot(L.a.x + ux * s0 - p.x, L.a.y + uy * s0 - p.y) > R) continue;
    for (const d of [d0 - 1, d0]) for (const dep of airDeps(L, d)){
      const u = (H - dep) / L.dur; if (u < 0 || u > 1) continue;
      const s = u * L.d, q = {x:L.a.x + ux * s, y:L.a.y + uy * s}; if (dist(q, p) > R) continue;
      // climb out at about 8 % and come in on a 3 degree slope, the cruise between (km from each end)
      const up = L.kind === 'heli' ? 1.2 : 0.08, dn = L.kind === 'heli' ? 1.2 : 0.052, alt = Math.max(0, Math.min(L.alt, s * 1000 * up, (L.d - s) * 1000 * dn));
      const pitch = alt < L.alt - 1 ? (s * 1000 * up < (L.d - s) * 1000 * dn ? Math.atan(up) : -Math.atan(dn)) : 0;
      out.push({kind:L.kind, p:q, alt:Math.max(alt, L.kind === 'heli' ? 15 : 30), hd:L.hd, pitch, v:AIR[L.kind].kmh, id:L.k * 100 + (dep - d * 24 | 0)});
    }
  }
  return out;
}

// ---------- Christmas on the coast (steg 277; Jonas 22.12.2026: «gjøre verden litt mer "julete" … frem mot den ekte 3. januar») ----------
// The players' Christmas falls in the middle of the game's August (a game day is four real hours), so all of this goes by the real
// Norwegian clock (worldNow, the server's), the same moment for everyone, and the game says so itself: Santa has come in the wrong month.
// Until 3 January: trees with lights on the quays and at the mastheads, stars and coloured lights at the windows (06-buildings-lights.js,
// 22-docks-air.js); snow down to the sea on 24-26 December (15-env-mooring.js); the church bells on Christmas Eve at five (10e-sound.js);
// Santa's sleigh over the harbour at seven, and a few times later without notice; an echo of him on the radar (03h-radar.js); and
// Kystposten (09h-press.js). It is looks and sound only: nothing here is asked by the weather, the fish, the prices or the boats.
// The sleigh passes every boat in the same minute, wherever she is: the pass is laid round the boat's own place. «lead» seconds after a
// trip's moment he is at his nearest; «near» m off at «low» m; the speed is 480 knots by the game's clock where he comes in and leaves
// (END s from the nearest point) and some 30 over the boat, so there is time to look up.
const JULA = {
  from:Date.UTC(2026, 11, 22, 11), to:Date.UTC(2027, 0, 3, 23),                 // Norwegian winter time is UTC + 1: gone at midnight after 3 January
  snow:[Date.UTC(2026, 11, 23, 23), Date.UTC(2026, 11, 26, 23)],                // 24, 25 and 26 December
  bells:[Date.UTC(2026, 11, 24, 16), Date.UTC(2026, 11, 24, 16, 5)],            // Christmas Eve 17:00, five minutes
  // [when, his true course]: the game's midnight falls at 19 and 23 Norwegian time, so it is dark along the whole coast
  trips:[[Date.UTC(2026, 11, 24, 18), 195], [Date.UTC(2026, 11, 24, 22), 15], [Date.UTC(2026, 11, 26, 18, 12), 200], [Date.UTC(2026, 11, 28, 21, 49), 170],
    [Date.UTC(2026, 11, 30, 18, 5), 20], [Date.UTC(2026, 11, 31, 22, 8), 190], [Date.UTC(2027, 0, 2, 17, 52), 165], [Date.UTC(2027, 0, 3, 22, 2), 10]].map(([ms, crs]) => ({ms, crs})),
  lead:90, END:50, near:950, low:115, v0:100, kn:480,
  snd:null,   // where the 3D view has the church and the sleigh, {kirke, jul} ([x, y, z] m), for the sound (ui/10e-sound.js)
  run:null, off:false, at:null, at0:0,
  // open: Christmas on the players' site too (on 22.12.2026, after Jonas had tried it on the test address, docs/spill-dette/277.md); false leaves
  // it on the test addresses only. maal: the measuring link there («#julmaal»); skip: left out for a row of it (view3d/22-docks-air.js)
  open:true, maal:false, skip:false
};
// «bw0» in the address (the tests' games, tests/_env.py): off, so no test says one thing in Christmas week and another after. «#jul=2412-1859» on a
// test address sets the Christmas clock (day, month, hour, minute, Norwegian time) and lets it run, to see what comes; not on the players' site
if (typeof location !== 'undefined'){
  const h = location.hash || '', m = /(?:^#|[#,])jul=(\d\d)(\d\d)-(\d\d)(\d\d)/.exec(h), test = /^(localhost$|127\.0\.0\.1$|\[::1\]$|test\.)/.test(location.hostname);
  if (/(^|[#,])bw0(?![\w=])/.test(h) || !test && !JULA.open) JULA.off = true;   // (goes before «jul=»)
  else if (test && /(^|[#,])julmaal/.test(h)){ JULA.maal = true; JULA.at = JULA.trips[0].ms + (JULA.lead - 8) * 1000; JULA.at0 = Date.now(); }   // (Christmas Eve, the sleigh near, snow: all there is to draw)
  else if (m && test){ JULA.at = Date.UTC(+m[2] === 1 ? 2027 : 2026, +m[2] - 1, +m[1], +m[3] - 1, +m[4]); JULA.at0 = Date.now(); }
}
const julaMs = () => JULA.at != null ? JULA.at + (Date.now() - JULA.at0) : worldNow();
const julaIn = (W, ms) => !JULA.off && !JULA.skip && ms >= W[0] && ms < W[1];
const julaOn = (ms = julaMs()) => julaIn([JULA.from, JULA.to], ms);
const julaSnow = (ms = julaMs()) => julaIn(JULA.snow, ms);
const julaBells = (ms = julaMs()) => julaIn(JULA.bells, ms);
// the pass under way at ms for a boat at p, or null: laid round the place she had when he was first asked for, and kept there (the boat sails on);
// another place altogether (more than 10 km off: another boat of the company) gets a pass of its own
function julaRun(ms, p){
  const i = JULA.off || JULA.skip || !p ? -1 : JULA.trips.findIndex(q => ms >= q.ms && ms < q.ms + (JULA.lead + JULA.END) * 1000);
  if (i < 0) return JULA.run = null;
  if (!JULA.run || JULA.run.i !== i || dist(JULA.run.p0, p) > 10) JULA.run = {i, p0:{x:p.x, y:p.y}, side:1, dc:0, alt:0};
  return JULA.run;
}
// where he is at ms on the pass R: {p (km), alt (m over the sea), hd (the grid's heading), v (knots by the game's clock), T (s from his nearest)}, or null
function julaSleigh(ms, R){
  const q = R && JULA.trips[R.i]; if (!q) return null; const T = (ms - q.ms) / 1000 - JULA.lead; if (!(Math.abs(T) <= JULA.END)) return null;
  // along: v0 at the nearest point and 480 knots at the ends (m/s on the screen, where the game's clock runs GAME_RATE times); across: a
  // shallow bow with the boat on its outside
  const vE = JULA.kn * NM / 3.6 * GAME_RATE, k = (vE - JULA.v0) / (3 * JULA.END * JULA.END), a = JULA.v0 * T + k * T * T * T, va = JULA.v0 + 3 * k * T * T, B = 2.2e-6, c = JULA.near + B * a * a;
  const h0 = (q.crs + R.dc) * Math.PI / 180 - gridGamma(R.p0) * Math.PI / 180, s = Math.sin(h0), o = Math.cos(h0), e = R.side * c;
  return {p:{x:R.p0.x + (s * a + o * e) / 1000, y:R.p0.y + (-o * a + s * e) / 1000}, alt:JULA.low + R.alt + 500 * Math.abs(a) / 28000, hd:h0 + R.side * Math.atan(2 * B * a), v:va / GAME_RATE * 3.6 / NM, T};
}
// the pass turned so he is seen: the side, a turn of up to 40 degrees and the height with most of the pass over the ground between (low
// unless much is gained: high up he is above the picture where the camera looks down on the boat), by the
// heights hgt(x, z) (m); once a pass, from the 3D view, which has them (view3d/22-docks-air.js)
function julaAim(R, hgt){
  if (!R || R.aimed) return R; R.aimed = true; const q = JULA.trips[R.i], ex = R.p0.x * 1000, ez = R.p0.y * 1000, eh = Math.max(0, hgt(ex, ez) || 0) + 6; let best = null;
  for (const alt of [0, 90, 280]) for (const dc of [0, -20, 20, -40, 40]) for (const side of [1, -1]){
    const r = {i:R.i, p0:R.p0, side, dc, alt}; let n = 0;
    for (let T = -20; T <= 20; T += 5){ const s = julaSleigh(q.ms + (JULA.lead + T) * 1000, r), x = s.p.x * 1000, z = s.p.y * 1000; let ok = true;
      for (let u = 0.1; ok && u <= 1.001; u += 0.1){ const g = hgt(ex + (x - ex) * u, ez + (z - ez) * u); if (g > eh + (s.alt - eh) * u - (u > 0.95 ? 60 : 0)) ok = false; }
      if (ok) n += T ? 1 : 3; }
    const w = n - Math.abs(dc) / 40 - alt / 90; if (!best || w > best.w) best = {w, r}; }
  Object.assign(R, {side:best.r.side, dc:best.r.dc, alt:best.r.alt}); return R;
}
// his echo on a radar of rk km at p (grid km; gs: the grid's scale), as one of radarTargets' (core/12r-radar.js), or null: up in the air, so no
// land shades him, and no risk of collision. The speed is what the watch at the coast radio has, 480 knots
function julaEcho(ms, p, rk, gs){
  const s = julaSleigh(ms, julaRun(ms, p)); if (!s) return null; const dx = s.p.x - p.x, dy = s.p.y - p.y, rng = Math.hypot(dx, dy) / (gs || 1); if (rng > rk) return null;
  return {id:'_jul', p:s.p, L:12, brg:Math.atan2(dx, -dy), rng, cog:s.hd, v:JULA.kn, cpa:Infinity, tcpa:-1, risk:false, lim:0, air:true};
}
// what the coast radio says of it, once each (ui/06d-season-folk.js asks every second): [when, how long it is news (ms), no, en]
const JULA_VHF = [
  [JULA.bells[0], 240000, 'Kirkeklokkene ringer jula inn langs kysten. God jul til alle om bord.', 'The church bells are ringing in Christmas along the coast. Merry Christmas to all on board.'],
  [JULA.trips[0].ms, 60000, 'Ukjent ekko i 480 knop, kurs sør. Ni trekkdyr, én rød lanterne i baugen. Se mot nord.', 'Unknown echo at 480 knots, course south. Nine draught animals, one red light at the bow. Look to the north.']
];
const julaVhf = (a, b) => JULA.off ? [] : JULA_VHF.filter(q => b >= q[0] && b < q[0] + q[1] && !(a >= q[0]));

// ---- what he drops, where he hides, and the hats (steg 296, Jonas 22.12.2026: «Kjør på med pakke 2») ----
// The parcels: from a trip's nearest moment till the next one there are parcels in the sea along the whole coast, at the same places for
// every player, and far between (Jonas 22.12.2026: «Sørg for at tettheten mellom pakkene ikke er så tett … folk må ut å seile»): one to a cell of
// JULP.cell km, kept «edge» of the cell from its sides so no two lie close, at least «shore» km from land and «havn» km from a harbour. The chart
// shows those within «see» km. A boat that comes within «r» m takes one aboard; each player has at most «max» of a trip's, and the rest lie there for the
// others. What has been taken is in the save, S.jul = {i: the trip, p: [the cells taken of it], r: the trip the radio has told of, d: the day he was
// last found (and the harbour, at), n: how many days he has been found, h: the day the radio last told of him}; a game without it has taken nothing.
const JULP = {cell:20, edge:0.15, shore:0.5, havn:4, r:60, max:3, see:40, spread:14};
const julaHar = i => S.jul && S.jul.i === i && Array.isArray(S.jul.p) ? S.jul.p : [];
const julaSt = () => S.jul && typeof S.jul === 'object' ? S.jul : (S.jul = {});
// the trip whose parcels are out at ms (the first are in the air a few seconds before he is at his nearest), or -1
function julaTur(ms = julaMs()){ let i = -1; if (julaOn(ms)) JULA.trips.forEach((q, k) => { if (ms >= q.ms + (JULA.lead - JULP.spread / 2 - 8) * 1000) i = k; }); return i; }
const JULPM = new Map();   // a cell's parcel (or null: no water for one there), kept, for the chart and the 3D view ask every second
// open water for a parcel, by the national core's coast alone (200 m; it is in from the start, so the chart has them 40 km off with no map to
// fetch), hence the wide berth; null before the core is in
const julaVann = p => !farL('land', p) || !farL('dc', p) ? null : !isLandFar(p) && coastDistFar(p) >= JULP.shore && !julaHavn(p, JULP.havn * 1000);
function julaCelle(i, cx, cy){
  const id = i + ':' + cx + ':' + cy; if (JULPM.has(id)) return JULPM.get(id); let q = null; const s = Math.imul(i + 1, 7919);
  const at = u => JULP.edge + u * (1 - 2 * JULP.edge);
  for (let k = 0; k < 24 && !q; k++){ const p = {x:(cx + at(h2(cx * 31 + s + k, cy * 17 + 3))) * JULP.cell, y:(cy + at(h2(cy * 31 + s + k, cx * 17 + 5))) * JULP.cell}; let ok = null;
    try { ok = julaVann(p); } catch (e){} if (ok === null) return null;   // (the map is on its way)
    if (ok) q = {id, i, p, land:JULA.trips[i].ms + (JULA.lead + (h2(cx * 7 + s, cy * 13) - 0.5) * JULP.spread) * 1000, k:Math.floor(h2(cx + s, cy) * 3)}; }
  if (JULPM.size > 900) JULPM.clear(); JULPM.set(id, q); return q;
}
// the parcels left for this player within R km of p: {id, i, p, land: when it is down on the sea (ms), k: its paper}
function julaPakker(ms, p, R){
  const i = julaTur(ms), out = [], C = JULP.cell; if (i < 0 || !p) return out; const got = julaHar(i); if (got.length >= JULP.max) return out;
  for (let cy = Math.floor((p.y - R) / C); cy <= Math.floor((p.y + R) / C); cy++) for (let cx = Math.floor((p.x - R) / C); cx <= Math.floor((p.x + R) / C); cx++){
    const q = julaCelle(i, cx, cy); if (q && dist(q.p, p) <= R && !got.includes(q.id)) out.push(q); }
  return out;
}
// the one a boat L m long has come to on her way from a to b (km), or null
function julaVed(ms, a, b, L = 10){
  const r = (JULP.r + L / 2) / 1000, dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
  return julaPakker(ms, b, r + Math.sqrt(l2)).find(q => { if (ms < q.land) return false; const u = l2 ? clamp(((q.p.x - a.x) * dx + (q.p.y - a.y) * dy) / l2, 0, 1) : 0; return dist(q.p, {x:a.x + dx * u, y:a.y + dy * u}) <= r; }) || null;
}
// the first one on a way sailed through the points W (km), leg by leg in bits of 10 km (a bit asks only for the cells round it), or null
function julaPaa(ms, W, L){
  if (W.length < 2) return W.length ? julaVed(ms, W[0], W[0], L) : null;
  for (let i = 1; i < W.length; i++){ const a = W[i - 1], b = W[i], n = Math.max(1, Math.ceil(dist(a, b) / 10)), at = u => ({x:a.x + (b.x - a.x) * u, y:a.y + (b.y - a.y) * u});
    for (let k = 0; k < n; k++){ const q = julaVed(ms, at(k / n), at((k + 1) / n), L); if (q) return q; } }
  return null;
}
// where the boat has been since a = {v: the vessel, x, y, wps, idx: her route and the next point on it then}, taken a moment ago: through the points of
// the route she has passed since (one or two of them, or after a hop, 06j-hopp.js, all up to its stop, as if she had sailed there) to where she is.
// Passed: the plan's own index has gone on, or the route is over and she is moored in its harbour or lies at the point last put in her track (arrive),
// so a route broken off has given nothing. Another vessel, or a boat moved by hand: only where she is
const julaFra = p => { const pl = S.boat.status === 'sailing' && S.plan; return {v:S.cur, x:p.x, y:p.y, wps:pl && pl.wps, idx:pl ? pl.idx : 0}; };
function julaVei(a, p){
  if (!a || a.v !== S.cur) return [p]; const b = S.boat, W = a.wps || [], T = (S.trail || [])[(S.trail || []).length - 1]; let k = -1;
  if (S.plan && S.plan.wps === W){ k = S.plan.idx - 1; if (k < a.idx) return [a, p]; }   // (on the same leg still, however far)
  else k = W.findIndex((w, i) => i >= a.idx && (b.status === 'port' ? !!w.port && w.port === b.port : !!T && dist(w, T) < 0.001 && dist(w, p) < 0.05));
  return k >= a.idx ? [a, ...W.slice(a.idx, k + 1), p] : dist(a, p) < 2 ? [a, p] : [p];
}
// what is in it: ice, bait or fuel, of what there is room for aboard (a fifth of the ice bin, 15 kg of bait, a tenth of the tank, and never more
// than a small boat can use); gingerbread when nothing has room. Drawn from the key, so opening it again gives the same. {k, n, bait, t:[no, en]}
function julaGave(key){
  const b = S.boat, pg = S.pgear || {}, ice = (BOAT.iceCap || 0) - (b.ice || 0), fuel = (BOAT.fuelCap || 0) - (b.fuel || 0), any = o => Object.values(o || {}).some(q => (q && typeof q === 'object' ? q.n : q) > 0), L = [];
  if (ice >= 10) L.push({k:'is', n:Math.round(Math.min(ice, clamp(BOAT.iceCap * 0.2, 30, 300)))});
  if (fuel >= 5) L.push({k:'diesel', n:Math.round(Math.min(fuel, clamp(BOAT.fuelCap * 0.1, 10, 120)))});
  if (any(pg.lines) || any(pg.pots)) L.push({k:'agn', n:15, bait:BAITS[pg.baitPref] ? pg.baitPref : 'makrell'});
  const g = L.length ? L[hashStr(key) % L.length] : {k:'kake', n:0}, B = BAITS[g.bait];
  g.t = g.k === 'is' ? [g.n + ' kg is', g.n + ' kg of ice'] : g.k === 'diesel' ? [g.n + (BOAT.diesel ? ' liter diesel' : ' liter bensin'), g.n + (BOAT.diesel ? ' litres of diesel' : ' litres of petrol')]
    : g.k === 'agn' ? [g.n + ' kg ' + B.no.toLowerCase() + ' til agn', g.n + ' kg of ' + B.en.toLowerCase() + ' for bait'] : ['pepperkaker til alle om bord', 'gingerbread for all on board'];
  return g;
}
function julaGi(g){
  const b = S.boat; if (g.k === 'is') b.ice = Math.min(BOAT.iceCap, (b.ice || 0) + g.n); else if (g.k === 'diesel') fuelAdd(b, Math.min(g.n, BOAT.fuelCap - (b.fuel || 0)), 0);
  else if (g.k === 'agn'){ const B = baitOf(S.pgear); B[g.bait] = (B[g.bait] || 0) + g.n; } return g;
}
// a parcel taken aboard at ms (the time away is played in minute by minute, as it was then): the gift, or null when it is gone already, the trip's
// three are taken or a later trip's are out
function julaTa(q, ms = julaMs()){
  const got = julaHar(q.i).slice(); if (got.includes(q.id) || got.length >= JULP.max || q.i !== julaTur(ms) || (S.jul || {}).i > q.i) return null;
  got.push(q.id); Object.assign(julaSt(), {i:q.i, p:got}); return julaGi(julaGave('jp' + q.id));
}
// Santa's helper, the nisse: in every harbour (a unit's place id at p, km) one hides, at a new place each Norwegian day: on a roof, on the quay or at the
// top of a lighthouse within 4 km; found by a tap on him in the 3D view, which picks the roof (view3d/22-docks-air.js). Once a day, wherever it is
// the harbours he hides in: the units (01-world.js UNITA) and the quays without one (07-harbours.js QUAYS, Finnsnes), in a unit's frame {id, o, u, n; q: the quay's face};
// the nearest within R m of p (km)
const JULH = {n:-1, l:[]};
function julaHavn(p, R = 2000){
  if (JULH.n !== UNITA.length){ JULH.n = UNITA.length; JULH.l = UNITA.concat(Object.keys(QUAYS).filter(k => !UNITS[k] && QUAYS[k].main).map(k => { const f = quayFace(k, 'main'); return {id:k, o:[f.x, f.z], u:[f.ux, f.uz], n:[f.nx, f.nz], q:f}; })); }
  let U = null, bd = R; for (const q of JULH.l){ const d = Math.hypot(q.o[0] - p.x * 1000, q.o[1] - p.y * 1000); if (d < bd){ bd = d; U = q; } } return U;
}
const julaDag = (ms = julaMs()) => new Date(ms + 3600000).toISOString().slice(0, 10);
function julaNisse(id, p, ms = julaMs()){
  if (!julaOn(ms)) return null; const J = S.jul || {}, day = julaDag(ms), dn = Math.floor((ms + 3600000) / 864e5); if (J.d === day && J.at !== id) return null;   // (found today: he is where he was found, and nowhere else)
  let k = ['tak', 'brygge', 'fyr'][(hashStr(id) + dn) % 3], f = null;
  if (k === 'fyr'){ let bd = 4; for (const q of FYR || []){ const d = Math.hypot(q[0] - p.x, q[1] - p.y); if (d < bd){ bd = d; f = q; } } if (!f) k = 'tak'; }
  return {id, day, k, f, r:hashStr(day + '|' + id), found:J.d === day};
}
// he is found: the day's gift, or null when it has been given
function julaFant(N){ const J = julaSt(); if (!N || J.d === N.day || N.day !== julaDag()) return null; J.d = N.day; J.at = N.id; J.n = (J.n || 0) + 1; return julaGi(julaGave('jn' + N.day + N.id)); }
// the look with a red hat for everyone aboard in Christmas, his own back after (S.settings.jlue false: off, in the wardrobe). Only drawn: what is
// saved and what the others are sent is the look as it is
const julaLook = l => !l || typeof l !== 'object' || !julaOn() || (S.settings || {}).jlue === false ? l : Object.assign({}, l, {ht:'nisse', hk:null});
