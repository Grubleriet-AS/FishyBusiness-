// Land, the bottom, the rocks, the quays and the other boats against the hand's boat (steg 297, S4 of docs/planer/styr-selv.md;
// core/16-helm.js helmGround, helmWatch, core/16b-dyn.js dynContact, core/05e-sjovei.js sjvNudge), in a made-up world of a shore, a
// headland, a bay, a breakwater of 8 m, a sound, quays, boats lying still and boats under way
export default function (t){
  const K = t.K, KN = K.NM * 1000 / 3600, V = K.VESSELS, ALL = Object.keys(V), D = 180 / Math.PI, f = (x, d = 1) => x == null || !isFinite(x) ? '–' : x.toFixed(d), DT = 0.2, X0 = 1e5;
  // (the same throws every run: seed 1)
  let sd = 1; const rnd = () => { sd = sd + 0x6D2B79F5 | 0; let q = Math.imul(sd ^ sd >>> 15, 1 | sd); q = q + Math.imul(q ^ q >>> 7, 61 | q) ^ q; return ((q ^ q >>> 14) >>> 0) / 4294967296; }, pick = a => a[Math.floor(rnd() * a.length)], between = (a, b) => a + (b - a) * rnd();
  globalThis.SIMREADY = true; const said = [], toast0 = globalThis.toast, fmt0 = globalThis.fmt; globalThis.toast = m => said.push(m); globalThis.fmt = (v, d = 0) => v.toFixed(d).replace('.', ',');
  // the world in metres round 0, 0: land(x, z), deep(x, z), boxes (quays), vs (vessels, at G = 0), rocks
  const OPEN = {land:() => false, deep:() => 200, boxes:[], vs:[], rocks:[]}; let W = OPEN, G = 0, k = 0;
  const land = p => W.land(p.x * 1000 - X0, p.y * 1000 - X0), box = (x, z, l, w, a, kind = 'kai') => ({t:1, x:X0 + x, z:X0 + z, l, w, ux:Math.sin(a), uz:-Math.cos(a), k:kind, made:true});
  const cross = (a, c) => { const n = Math.ceil(Math.hypot(c.x - a.x, c.y - a.y) * 1000 / 0.5); for (let i = 1; i <= n; i++) if (land({x:a.x + (c.x - a.x) * i / n, y:a.y + (c.y - a.y) * i / n}) !== land({x:a.x + (c.x - a.x) * (i - 1) / n, y:a.y + (c.y - a.y) * (i - 1) / n})) return true; return false; };
  const E0 = {wE:0, wN:0, kT:1, kR:1, fe:0, fn:0, dq:0, cm:0, cx:0, cy:0, capF:1, cap:99, narrow:false}, deep = p => land(p) ? 0 : W.deep(p.x * 1000 - X0, p.y * 1000 - X0);
  const stub = {dynEnv:() => K.DYN.env = Object.assign({}, E0, {cap:K.BOAT.vmax * KN}), dynBank:() => {}, dynObsNear:() => ({boxes:W.boxes, units:[]}), isLand:land, coastSegHit:cross, coastDistM:() => -1, onUnitGround:() => false, harbourNear:() => false, inHarbour:() => W.harb === true,
    groundCheck:(a, c, sq = 0) => land(c) || deep(c) < K.BOAT.draft + sq ? c : null, depthNav:deep, tideH:() => 0, tidePlace:() => ({zc:0}), rocksIn:() => W.rocks.map(q => [(X0 + q[0]) / 1000, (X0 + q[1]) / 1000]), bedRock:() => false, nearestPlace:() => ({no:'her', en:'here'}), pressPut:() => {},
    sjvLive:() => true, sjvFresh:() => {}, sjvClock:() => (G + k++ * 0.2) / 3600, sjvNear:H => ({H:0, v:W.vs.map((q, i) => ({n:{id:'x' + i, name:'Prøve ' + i, player:!!q.player}, x:X0 + q.x, z:X0 + q.z, ve:Math.sin(q.hd) * q.kn * KN, vz:-Math.cos(q.hd) * q.kn * KN, hd:q.hd, L:q.L, B:q.L / 3.2, m:q.L ** 3 * 20})), s:[], f:[], g:[]}),
    fuelUse:() => {}, gridScale:() => 1, gridGamma:() => 0, tatAdd:() => {}, simAreaReady:() => true, anvTick:() => {}, portWhy:() => 'x'};
  const keep = {}; for (const [n, v] of Object.entries(stub)){ keep[n] = K[n]; K.set(n, v); }
  const err = []; if (K.HELM) K.HELM.err = null;
  function boat(type, x, z, hd, kn = 0, thr = 0, rud = 0){
    const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; const b = S.boat; b.status = 'sailing'; b.port = null; b.pos = {x:(X0 + x) / 1000, y:(X0 + z) / 1000}; b.heading = hd; b.v = kn; b.dyn = null; b.dmg = null; S.settings.manual = true; S.plan = null;
    Object.assign(K.HELM, {pace:null, par:null, away:false, rk:null, warn:null, look:0}); K.DYN.on = true; S.helm = {on:true, thr:0, rud:0, v:kn, yaw:0}; K.helmIdle(); const d = K.dynState(b); d.u = kn * KN; S.helm.thr = thr; S.helm.rud = rud; if (kn) K.HELM.sh = {n:thr, g:Math.sign(thr) || 1, t:99}; G = 0; k = 0; said.length = 0;
    return {S, b, d, h:S.helm, L:V[type].len, B:V[type].beam};
  }
  // how far her outline is in on land (m)
  const hull = (B, n = 24) => { const o = []; for (let i = 0; i < n; i++){ const a = i / n * 4, s = Math.floor(a), u = a - s, c = [[0.3, 0.5], [-0.45, 0.5], [-0.45, -0.5], [0.3, -0.5]], p = c[s], q = c[(s + 1) % 4]; o.push([(p[0] + (q[0] - p[0]) * u) * B.L, (p[1] + (q[1] - p[1]) * u) * B.B]); } o.push([0.5 * B.L, 0]); const cs = Math.cos(B.d.psi), sn = Math.sin(B.d.psi); return o.map(([a, b]) => [B.d.X - X0 + a * sn + b * cs, B.d.Y - X0 - a * cs + b * sn]); };
  const inside = B => { let m = 0; for (const [x, z] of hull(B)) if (W.land(x, z)){ let r = 0.25; for (; r < 20; r += 0.25){ let out = false; for (let i = 0; i < 12 && !out; i++) out = !W.land(x + Math.cos(i * Math.PI / 6) * r, z + Math.sin(i * Math.PI / 6) * r); if (out) break; } m = Math.max(m, r); } return m; };
  const clearOf = B => hull(B).every(([x, z]) => !W.boxes.concat(W.vs.map(q => box(q.x, q.z, q.L / 2, q.L / 6.4, q.hd))).some(o => { const dx = X0 + x - o.x, dz = X0 + z - o.z; return Math.abs(dx * o.ux + dz * o.uz) < o.l && Math.abs(dx * o.uz - dz * o.ux) < o.w; }));
  const tick = B => { k = 0; K.dynTick(DT); G += DT * 6; B.S.t = 600 + G / 60; if (!Number.isFinite(B.d.X + B.d.Y + B.d.u + B.d.v + B.d.r)) err.push('NaN'); };
  const bad = (a, fn) => Object.keys(a).filter(q => !fn(a[q], q)), dmg = B => { const q = B.b.dmg; return q ? (q.s || 0) + (q.h || 0) + (q.A || 0) : 0; }, hits = B => (B.b.hits || []).length;

  // ---- 500 times into something, and off again on her own engine ----
  // the shores and quays with their face at 0, 0 and the water to the south of it (z > 0), turned round by a
  const turn = (fn, a) => { const c = Math.cos(a), s = Math.sin(a); return (x, z) => fn(x * c + z * s, -x * s + z * c); };
  const at = (x, z, a) => [x * Math.cos(a) - z * Math.sin(a), x * Math.sin(a) + z * Math.cos(a)];
  const SHORE = {strand:() => (x, z) => z < 0, nes:() => (x, z) => z < -Math.abs(x) * 0.8, vik:B => (x, z) => z < Math.abs(x) * 0.8, molo:() => (x, z) => z < 0 && z > -8 && x < 30, sund:B => (x, z) => z < 0 || z > Math.max(4 * B, 26)};
  const RUN = {}, N = 500; let n = 0, tries = 0, stuck = [], worst = 0, lost = [], ground = [];
  const what = {land:0.4, kai:0.3, 'båt':0.3};
  for (n = 0; n < N && tries < 4 * N; tries++){
    const type = pick(ALL), v = V[type], r = rnd(), kind = r < 0.4 ? 'land' : r < 0.7 ? 'kai' : 'båt', a = between(-Math.PI, Math.PI), sh = pick(Object.keys(SHORE)), L = v.len; let w = Object.assign({}, OPEN);
    if (kind === 'land') w.land = turn(SHORE[sh](v.beam), a);
    if (kind === 'kai'){ const L1 = between(15, 60), c1 = at(0, -4, a), c2 = at(L1 - 3, 8, a); w.boxes = [box(c1[0], c1[1], L1, 4, a + Math.PI / 2)]; if (rnd() < 0.5) w.boxes.push(box(c2[0], c2[1], 10, 3, a, 'brygge')); if (rnd() < 0.5) w.land = turn((x, z) => z < -7, a); }
    if (kind === 'båt'){ const L1 = between(6, 60), c = at(0, -L1 / 6.4, a); w.vs = [{x:c[0], z:c[1], hd:a + Math.PI / 2, kn:0, L:L1}]; }
    W = w;
    // from three lengths off, straight at it or askew, ahead or astern; into land under three knots (over it she runs aground, below)
    const back = kind !== 'land' ? rnd() < 0.2 : rnd() < 0.3, ask = between(-1.1, 1.1), gap = sh === 'sund' && kind === 'land' ? Math.max(4 * v.beam, 26) / 2 : L * 0.6 + between(8, 30), top = kind === 'land' ? 2.8 : back ? 3 : v.vmax * between(0.2, 0.97), kn = Math.min(top, between(0.8, top)) * (back ? -1 : 1);
    const hd = a + (sh === 'sund' && kind === 'land' ? Math.PI / 2 * (rnd() < 0.5 ? 1 : -1) + ask * 0.12 : ask) + (back ? Math.PI : 0), p = at(sh === 'sund' && kind === 'land' ? 0 : -Math.tan(ask) * gap * 0.8, gap, a), B = boat(type, p[0], p[1], hd, kn, back ? -0.3 : kind === 'land' ? Math.min(0.28, 0.3 * 2.8 / 3.4) : kn / v.vmax, between(-0.3, 0.3)), id = n + ' ' + type + ' ' + kind + (kind === 'land' ? ' ' + sh : '') + ' ' + f(kn);
    if (inside(B) > 0 || !clearOf(B)) continue;
    if (kind === 'land') B.h.thr = Math.sign(kn) * Math.min(0.6, K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), Math.abs(kn) * KN));
    const h0 = hits(B); let T = 0, met = 0, deepIn = 0, still = 0;
    // she drives into it and keeps on for a while with the engine on
    const on = between(2, 12); while (T < 150 && B.b.status === 'sailing' && met < on){ const u0 = Math.hypot(B.d.u, B.d.v), X = B.d.X, Y = B.d.Y; tick(B); T += DT; if (Math.round(T / DT) % 3 === 0) deepIn = Math.max(deepIn, inside(B)); if (met || hits(B) > h0 || Math.hypot(B.d.X - X, B.d.Y - Y) < u0 * DT * 0.5 || said.length) met += DT; }
    if (!met) continue; n++;   // (she passed clear of it: thrown again)
    if (B.b.status !== 'sailing'){ ground.push(id); continue; }
    // the way she came first, then ahead, each with the wheel amidships and to both sides
    const ways = [[-1, 0], [1, 0], [-1, 1], [1, -1], [-1, -1], [1, 1]].map(([q, o]) => [q * Math.sign(kn), o]), X = B.d.X, Y = B.d.Y; let free = false, far = Math.max(15, 1.2 * L), T1 = 0;
    for (let i = 0; i < 12 && !free; i++){ const [q, o] = ways[i % 6]; B.h.thr = q; B.h.rud = o; for (let j = 0; j < (40 + 1.5 * far) / DT && !free && B.b.status === 'sailing'; j++){ tick(B); T1 += DT; if (j % 5 === 0) deepIn = Math.max(deepIn, inside(B)); free = Math.hypot(B.d.X - X, B.d.Y - Y) > far; if (Math.abs(B.d.u) > 2.4 * KN) B.h.thr = 0; else B.h.thr = q; } if (B.b.status !== 'sailing') break; }
    if (B.b.status !== 'sailing') ground.push(id + ' (på vei ut)'); else if (!free) stuck.push(id); worst = Math.max(worst, deepIn); if (deepIn > 0.75) lost.push(id + ' ' + f(deepIn) + ' m'); RUN[kind] = (RUN[kind] || 0) + 1;
  }
  const few = a => a.slice(0, 6).concat(a.length > 6 ? ['… ' + a.length + ' i alt'] : []);
  t.ok(n === N, n + ' påkjørsler av ' + tries + ' kast (land ' + RUN.land + ', kai ' + RUN.kai + ', båt ' + RUN['båt'] + ')');
  t.eq(few(stuck), [], N + ' påkjørsler i land, kai og båt: hun kommer løs på egen motor hver gang; satt fast');
  t.eq(few(ground), [], 'og ingen av dem ender på grunn under tre knop; på grunn');
  t.eq(few(lost), [], 'skroget står aldri mer enn 0,75 m inne i land (mest ' + f(worst, 2) + ' m); for langt inne');

  // ---- under a knot nothing does her harm; from a knot the paint; over three straight on, aground ----
  { const o = {}; for (const type of ALL) for (const [nm, w] of [['land', {land:(x, z) => z < 0}], ['kai', {boxes:[box(0, -4, 40, 4, Math.PI / 2)]}], ['båt', {vs:[{x:0, z:-3, hd:Math.PI / 2, kn:0, L:20}]}], ['bunn', {deep:(x, z) => Math.max(0.1, 0.9 * V[type].draft + z * 0.02)}], ['skjær', {rocks:[[0, 0]]}]]){
      W = Object.assign({}, OPEN, w); const B = boat(type, 0, V[type].len * 0.5 + (nm === 'bunn' ? V[type].draft * 8 : 6), 0, 0.85, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), 0.85 * KN); const z0 = B.d.Y; for (let i = 0; i < 60 / DT && B.b.status === 'sailing'; i++) tick(B); o[type + ' ' + nm] = {st:B.b.status, dmg:dmg(B), way:z0 - B.d.Y, need:6 + (nm === 'bunn' ? V[type].draft * 8 : 6) + 6}; }
    t.eq(few(bad(o, q => q.st === 'sailing' && q.dmg === 0)), [], 'under én knop i land, kai, båt, bunn og skjær: ingen skade og ikke på grunn, alle båttypene; avvik');
    t.eq(few(bad(o, (q, key) => q.way < q.need + (/bunn/.test(key) ? 12 : 0))), [], 'og hun stopper mot det hun møter; gikk videre'); }
  { const o = {}; for (const type of ALL){ W = Object.assign({}, OPEN, {land:(x, z) => z < 0}); let B = boat(type, 0, V[type].len * 0.5 + 8, 0, 2, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), 2 * KN); for (let i = 0; i < 20 / DT && B.b.status === 'sailing'; i++) tick(B); const a = {st:B.b.status, s:B.b.dmg && B.b.dmg.s, h:B.b.dmg && B.b.dmg.h || 0};
      B = boat(type, 0, V[type].len * 0.5 + 8, 0, Math.min(5, V[type].vmax * 0.9), 0.5); for (let i = 0; i < 20 / DT && B.b.status === 'sailing'; i++) tick(B); o[type] = {a, b:B.b.status, z:B.d.Y - X0 - 0.5 * V[type].len}; }
    t.eq(bad(o, q => q.a.st === 'sailing' && q.a.s > 0 && q.a.h === 0), [], 'to knop rett i land: skrammer i malingen, ikke på grunn; avvik');
    t.eq(bad(o, q => q.b === 'aground' && q.z > -1.5), [], 'over tre knop rett i land: på grunn, og det med baugen, ikke midt i båten; avvik'); }

  // ---- the bottom: scraping, then aground ----
  // a shoal that rises 1 in 25 to half her draught
  const shoal = type => (x, z) => Math.max(0.5 * V[type].draft, V[type].draft + 0.3 + z / 25);
  { const o = {}; for (const type of ALL){ W = Object.assign({}, OPEN, {deep:shoal(type)}); let B = boat(type, 0, V[type].len * 0.5 + 25, 0, 2, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), 2 * KN); let end = null, clear = 9; for (let i = 0; i < 90 / DT && B.b.status === 'sailing'; i++){ tick(B); clear = Math.min(clear, K.keelClear(B.b)); }
      const q = {st:B.b.status, s:B.b.dmg && B.b.dmg.s, h:B.b.dmg && B.b.dmg.h || 0, u:Math.abs(B.d.u) / KN, clear}, Y = B.d.Y; B.h.thr = -0.6; for (let i = 0; i < 90 / DT && B.b.status === 'sailing'; i++) tick(B); q.off = B.d.Y - Y; q.st2 = B.b.status;
      const kn = Math.min(6, 0.9 * V[type].vmax); B = boat(type, 0, V[type].len * 0.5 + 40, 0, kn, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), kn * KN); for (let i = 0; i < 60 / DT && B.b.status === 'sailing'; i++) tick(B); q.fast = B.b.status; o[type] = q; }
    t.eq(bad(o, q => q.st === 'sailing' && q.s > 0 && q.h === 0 && q.u < 0.1), [], 'to knop opp på en grunne: kjølen skraper, hun får skrammer og stopper, men går ikke på grunn; avvik');
    t.eq(bad(o, q => q.st2 === 'sailing' && q.off > 15), [], 'og hun bakker av på halv maskin; avvik');
    t.eq(bad(o, q => q.clear <= 0.02), [], 'vannet under kjølen teller ned til null når hun tar i bunnen; avvik');
    t.eq(bad(o, q => q.fast === 'aground'), [], 'i fart går hun på grunn der; avvik'); }

  // a flat shoal with a steep edge, two metres and more up her keel: driven up on to it with the engine on, turned on it, and off again the way
  // she came (found with the biggest ship at the berths of Trøndelag: the bottom held as hard on the way out as on the way in, and she sat)
  { const flat = type => (x, z) => z < 0 ? Math.max(0.2, V[type].draft - 2.5) : 200, o = {};
    for (const type of ALL) for (const [nm, rud] of [['rett', 0], ['svingt', 1]]){ W = Object.assign({}, OPEN, {deep:flat(type)}); const L = V[type].len, B = boat(type, 0, L * 0.5 + 10, 0, 2.6, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), 2.6 * KN); let y = 1e9; let on = false; for (let i = 0; i < 60 / DT && B.b.status === 'sailing' && !(on && !K.HELM.keel); i++){ if (i * DT > 15){ B.h.thr = 0.5; B.h.rud = rud; } tick(B); on = on || !!K.HELM.keel; y = Math.min(y, B.d.Y - X0); }   // (a skiff turns right round on it and drives off by herself)
      const q = {on, by:!K.HELM.keel, up:0.5 * L - y}, Y = B.d.Y, X = B.d.X; B.h.rud = 0; for (let i = 0; i < (60 + 2 * L) / DT && B.b.status === 'sailing'; i++){ B.h.thr = B.d.u < -2.4 * KN ? 0 : -1; tick(B); } q.off = Math.hypot(B.d.X - X, B.d.Y - Y); q.st = B.b.status; q.free = q.by || !K.HELM.keel; o[type + ' ' + nm] = q; }
    t.eq(few(bad(o, q => q.st === 'sailing' && q.free && q.off > 12)), [], 'opp på ei flat, bratt grunne og bakket av igjen, rett og svingt: løs hver gang; satt fast'); t.eq(few(bad(o, q => q.on && q.up < 12)), [], 'og grunna holdt henne på vei inn; gikk over'); }
  // she lay on the bottom when the hand took her (the tide fell, or a berth the map has shallow): she comes off, ahead as well as astern
  { const o = {}; for (const type of ALL) for (const s of [-1, 1]){ W = Object.assign({}, OPEN, {deep:() => 0.6 * V[type].draft}); const B = boat(type, 0, 0, 0); B.h.thr = s; for (let i = 0; i < 60 / DT; i++) tick(B); o[type + s] = {m:Math.abs(B.d.Y - X0), dmg:dmg(B), st:B.b.status}; }
    t.eq(few(bad(o, q => q.m > 15 && q.dmg === 0 && q.st === 'sailing')), [], 'lå hun på bunnen da hånda tok henne, kommer hun av begge veier, uten skade; avvik'); }
  // the word on it is the way off: astern when she went ahead on to it, ahead when she went astern
  { const o = {}; for (const s of [1, -1]){ W = Object.assign({}, OPEN, {deep:shoal('sjark')}); const B = boat('sjark', 0, V.sjark.len * 0.5 + 25, s > 0 ? 0 : Math.PI, 2 * s); B.h.thr = s * K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), 2 * KN); for (let i = 0; i < 90 / DT && !K.HELM.keel; i++) tick(B); for (let i = 0; i < 5; i++) tick(B); const q = K.helmWarn(); o[s] = q ? K.helmWarnSay(q).no[2] : null; } t.eq(o, {1:'Bakk eller sving av', '-1':'Gå fram eller sving av'}, 'varselet sier veien av igjen'); }
  // a harbour is dredged: the depth is not asked there, as groundCheck and Autonav have it
  { const o = {}; for (const type of ALL){ W = Object.assign({}, OPEN, {deep:() => 0.6 * V[type].draft, harb:true}); const B = boat(type, 0, 0, 0, 2, 0.4); let w = 0; for (let i = 0; i < 30 / DT; i++){ tick(B); if (K.HELM.keel || K.HELM.warn) w++; } o[type] = {m:X0 - B.d.Y, w}; } t.eq(bad(o, q => q.m > 15 && !q.w), [], 'i ei mudret havn spørres det ikke om dypet; avvik'); }

  // ---- the rocks: her hull against the rock, not her middle within twelve metres of it ----
  { const o = {}; for (const type of ALL){ const B0 = V[type].beam; W = Object.assign({}, OPEN, {rocks:[[B0 / 2 + 3 + 1.5, 0]]}); const kn = Math.min(6, V[type].vmax * 0.9); let B = boat(type, 0, 60, 0, kn, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), kn * KN); for (let i = 0; i < 40 && B.d.Y > X0 - 60 && B.b.status === 'sailing'; i++) for (let j = 0; j < 5; j++) tick(B); const by = [B.b.status, dmg(B)];
      W = Object.assign({}, OPEN, {rocks:[[0, 0]]}); B = boat(type, 0, V[type].len * 0.5 + 25, 0, kn, 0); B.h.thr = K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), kn * KN); for (let i = 0; i < 60 / DT && B.b.status === 'sailing'; i++) tick(B); o[type] = {by, on:B.b.status}; }
    t.eq(bad(o, q => q.by[0] === 'sailing' && q.by[1] === 0), [], 'halvannen meter klar av et skjær går hun forbi i seks knop; avvik'); t.eq(bad(o, q => q.on === 'aground'), [], 'og rett på det går hun på grunn; avvik'); }

  // ---- the other boats under way: a soft push, and only by hand ----
  const NPC = [[8, 6], [11, 7], [21, 8], [35, 28], [60, 12]];
  { const o = {}; let fastest = 0, most = 0; for (const type of ALL) for (const [L, kn] of NPC) for (const [nm, off, ang] of [['tvers', 0, Math.PI / 2], ['skrått', 3, 0.7], ['bakfra', 1.5, 0], ['forfra', -1, Math.PI]]){
      const ux = Math.sin(ang), uz = -Math.cos(ang), far = 6 * kn * KN * 6 + 40; W = Object.assign({}, OPEN, {vs:[{x:-ux * far + off * Math.cos(ang), z:-uz * far + off * Math.sin(ang), hd:ang, kn, L}]}); const B = boat(type, 0, 0, 0); let m = 0, touch = false;
      for (let i = 0; i < 20 / DT; i++){ const X = B.d.X, Y = B.d.Y; tick(B); m = Math.max(m, Math.hypot(B.d.X - X, B.d.Y - Y) / DT / KN); } const w = Math.hypot(B.d.X - X0, B.d.Y - X0); fastest = Math.max(fastest, m); most = Math.max(most, w); o[type + ' ' + L + ' m ' + nm] = {m, w, dmg:dmg(B), st:B.b.status, cl:(B.S.clashes || []).length, v:Math.hypot(B.d.u, B.d.v) / KN}; }
    t.eq(few(bad(o, q => q.m <= 3)), [], 'ingen båt i fart flytter henne fortere enn tre knop på skjermen (mest ' + f(fastest, 2) + ' kn, lengst ' + f(most) + ' m); avvik');
    t.eq(few(bad(o, q => q.w > 0.3)), [], 'men alle dytter henne; ikke rørt'); t.eq(few(bad(o, q => q.dmg === 0 && q.st === 'sailing' && !q.cl)), [], 'uten skade og uten sak om skyld; avvik'); }
  // with a quay close behind her the push does her no harm against it
  { const o = {}; for (const type of ALL){ const b = V[type].beam; W = Object.assign({}, OPEN, {boxes:[box(b / 2 + 0.5 + 4, 0, 60, 4, 0)], vs:[{x:-0.6 * b, z:300, hd:0, kn:8, L:21}]}); const B = boat(type, 0, 0, 0); for (let i = 0; i < 30 / DT; i++) tick(B); o[type] = {dmg:dmg(B), x:B.d.X - X0, st:B.b.status}; }
    t.eq(bad(o, q => q.dmg === 0 && q.x < 1.6 && q.st === 'sailing'), [], 'klemt mellom en båt i fart og kaia: ingen skade, og hun blir på riktig side av kaia; avvik'); }
  // with the course lock on she goes at the world's pace, and the push is as soft
  { W = Object.assign({}, OPEN, {vs:[{x:0.5, z:-400, hd:Math.PI, kn:8, L:21}]}); const B = boat('sjark', 0, 0, 0, 6, 0.75); const ok = K.helmLock(); let m = 0; for (let i = 0; i < 25 / DT; i++){ const X = B.d.X; tick(B); m = Math.max(m, Math.abs(B.d.X - X) / DT / KN); } t.ok(ok && m > 0.3 && m <= 3 && dmg(B) === 0, 'med kurslåsen på er dyttet like mykt (' + f(m, 2) + ' kn til siden)'); }
  // the switch for the blows (SJV.ghost off: the fault, § 164 and the settling, not in the game now) still gives them by hand, for the coast's
  // boats and another player's (found with hulltest 7: the soft push had taken the place of them all)
  { const o = {}; for (const player of [false, true]) for (const g of [true, false]){ K.SJV.ghost = g; K.SJV.clash.clear(); K.SJV.fix.clear(); W = Object.assign({}, OPEN, {vs:[{x:0, z:-18, hd:Math.PI / 2, kn:0, L:21, player}]}); const B = boat('sjark', 0, 0, 0, 4, 0.4); B.S.clashes = []; for (let i = 0; i < 20 / DT; i++) tick(B); o[(player ? 'spiller' : 'kysten') + (g ? '' : ', støtene på')] = (B.S.clashes || []).length > 0; } K.SJV.ghost = true;
    t.eq(o, {kysten:false, 'kysten, støtene på':true, spiller:false, 'spiller, støtene på':true}, 'er støtene slått på igjen (SJV.ghost av), er det støt med skyld og ikke et mykt dytt, også for hånd'); }
  // Autonav goes through the coast's vessels as before, to the last bit
  { const go = vs => { W = Object.assign({}, OPEN, {vs}); const B = boat('sjark', 0, 0, 0, 5, 0.6); B.h.on = false; B.S.plan = {wps:[{x:100, y:90}], idx:0, speed:5}; const P = K.dynCalOf(B.b).P, r = []; for (let i = 0; i < 100; i++){ G += 0.2; k = 0; K.dynInt(P, B.d, 0.5, 0.1, 0.2, 1, E0); K.dynMove(B.d, 0.2, E0); K.dynContact(B.b, B.d, P, {boxes:[], units:[]}); r.push(B.d.X, B.d.Y, B.d.psi, B.d.u, B.d.v, B.d.r); } return JSON.stringify(r) + dmg(B) + said.length; };
    t.ok(go([]) === go([{x:0, z:-20, hd:0.4, kn:0, L:21}, {x:-20, z:-30, hd:Math.PI / 2, kn:8, L:35}]), 'på Autonav går hun gjennom kystens båter som før, uten å merke dem'); }

  // ---- the warning: at least ten seconds before she takes the ground at «Sakte», with a number and a colour ----
  const warn = () => K.helmWarn ? K.helmWarn() : null;
  { const o = {}; for (const type of ALL) for (const [nm, w] of [['land', {land:(x, z) => z < 0}], ['grunne', {deep:shoal(type)}], ['skjær', {rocks:[[0, 0]]}]]) for (const [rn, rud] of [['rett', 0], ['sving', 0.12]]){
      W = Object.assign({}, OPEN, w); const kn = 8, B = boat(type, rud ? -25 : 0, V[type].len + 90, 0, 0, 0.3, 0); if (rud && nm === 'skjær') continue; let first = null, red = null, T = 0, say = null, near = 1e9, end = null;
      for (; T < 400 && !end; T += DT){ B.h.rud = rud && T > 30 ? -rud * Math.sign(Math.sin(T / 15)) : 0; B.h.thr = 0.3; const dm = B.b.hits && B.b.hits.length; tick(B); const q = warn(); if (q && first == null){ first = T; say = K.helmWarnSay(q).no.join(' · '); } if (!q && B.b.status === 'sailing' && !hits(B)) first = null; if (q && q.lvl === 2 && red == null) red = T; if (B.b.status !== 'sailing' || hits(B) || K.HELM.keel) end = T; }
      o[type + ' ' + nm + ' ' + rn] = {lead:end == null ? null : first == null ? -1 : end - first, red:end == null || red == null ? null : end - red, say}; }
    const L = Object.keys(o).filter(q => o[q].lead != null), least = L.reduce((a, q) => o[q].lead < o[a].lead ? q : a, L[0]); t.ok(L.length > ALL.length * 4, L.length + ' løp i Sakte tok land, grunne eller skjær');
    t.eq(few(L.filter(q => !(o[q].lead >= 10))), [], 'varselet kommer minst ti sekunder før hun tar det i Sakte (minst ' + f(o[least] && o[least].lead) + ' s: ' + least + '); for sent');
    t.eq(few(L.filter(q => !(o[q].red > 2 && o[q].red < o[q].lead))), [], 'gult først, så rødt de siste sekundene; avvik'); t.ok(L.every(q => /\d+ m · /.test(o[q].say || '')), 'med tall (' + (o['sjark land rett'] || {}).say + ' / ' + (o['sjark grunne rett'] || {}).say + ')'); }
  { // not for a quay, nor for the land behind it; not along a shore; astern when she backs; none when she lies still
    const see = (w, x, z, hd, kn, thr) => { W = Object.assign({}, OPEN, w); const B = boat('sjark', x, z, hd, kn, thr); if (thr == null) B.h.thr = Math.sign(kn) * K.helmLever(K.helmPar(B.b, K.dynCalOf(B.b)), Math.abs(kn) * KN); tick(B); return warn(); }, shore = {land:(x, z) => z < 0};
    t.ok(!see({land:(x, z) => z < -6, boxes:[box(0, -3, 40, 3, Math.PI / 2)]}, 0, 20, 0, 3), 'ingenting om kaia, eller om land bak den (V2)'); t.ok(!see(shore, 0, 9, Math.PI / 2, 3), 'langs land uten å gå mot det: stille');
    const q = see(shore, 0, 20, Math.PI, -2.5); t.ok(q && q.back && /akter/.test(K.helmWarnSay(q).no[0]), 'akterover varsler det akter (' + (q ? K.helmWarnSay(q).no.join(' ') : '–') + ')'); t.ok(!see(shore, 0, 8, 0, 0, 0), 'ligger hun stille, er det stille'); }

  t.eq(err, [], 'ingen NaN'); t.ok(!(K.HELM && K.HELM.err), 'ingen feil i det hun møter (' + (K.HELM && K.HELM.err ? K.HELM.err.stack.split('\n').slice(0, 2).join(' ') : '') + ')');
  for (const n1 in keep) K.set(n1, keep[n1]); globalThis.toast = toast0; globalThis.fmt = fmt0; K.set('S', K.newState());
}
