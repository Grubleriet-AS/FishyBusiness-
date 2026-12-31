// Autonav turns a light boat with little rudder in a fresh wind (tilbakemelding #2049; core/16b-dyn.js dynAuto). At the harbours' four
// knots the wind on the pot catamaran's side held her bow while the wheel lay hard over for minutes: the throttle kept the harbour speed
// and nothing more, so she sailed straight on past the turn, in rings by the quay at Silda, and onto the breakwater. The game's own
// autopilot and boat model run here on open water; only the map, the wind, the sea and the stream are given.
export default function (t){
  const K = t.K, auto = K.sjvAuto, fresh = K.sjvFresh, live = K.sjvLive, D = 180 / Math.PI, KN = K.NM * 1000 / 3600, ALL = Object.keys(K.VESSELS), none = () => {}; let wind = 0;
  for (const [k, v] of Object.entries({dynBank:none, dynContact:none, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:() => null, gridScale:() => 1,
    dynAvoid:() => null, dynGroundAhead:() => null, sjvAuto:() => null, dynTight:() => false, dynLineHarb:() => ({out:null}), dynShallowF:() => 1, depthNav:() => 200, curBoat:() => ({x:0, y:0, m:0, tx:0, ty:0}),
    windAt:() => wind, windDir:() => 180, gridGamma:() => 0, seaDirF:() => 1, seaPartsNear:() => ({w:0.35, tp:2.5, dir:180, sw:0, swTp:0, swDir:0})})) K.set(k, v);
  // underway at kn knots on the grid course from (degrees), the route on course to: the seconds till her bow is within 15 degrees of it for
  // good, the most she did (knots) and the most throttle on the way, over ten game minutes; the wind is from the south
  function turn(type, from, to, w, kn = 4, each = none){
    const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; wind = w;
    const b = S.boat, a = to / D; b.status = 'sailing'; b.port = null; b.pos = {x:100, y:100}; b.heading = from / D; b.v = kn; b.dyn = null;
    S.plan = {wps:[{x:100 + 20 * Math.sin(a), y:100 - 20 * Math.cos(a)}], idx:0, speed:kn}; K.DYN.on = true; K.DYN.line = null;
    const d = K.dynState(b); d.u = kn * KN; let last = 0, max = 0, thr = 0;
    for (let T = 0; T < 600; T += 0.2){ each(S, K.DYN.line); K.dynAuto(d, 0.2); S.t = 600 + Math.floor(T / 60); max = Math.max(max, d.u); thr = Math.max(thr, d.thr); if (Math.abs(K.dynAng(d.psi, a)) * D > 15 + 40 * (T < 300)) last = T; }
    return {s:last, kn:max / KN, thr, end:[d.X, d.Y, d.psi, d.u, d.v, d.r]};
  }
  const f = x => x.toFixed(1), small = ALL.filter(k => K.VESSELS[k].len < 12), WAYS = [[243, 318], [134, 71], [180, 90]];
  t.ok(['skiff', 'hurtigsjark', 'teinekat', 'juksebat'].every(k => small.includes(k)), 'de lette båtene er med (' + small.length + ' typer under 12 m)');
  // red before the fix: skiff, trebat, hurtigsjark, teinekat and juksebat were never round in the ten minutes at 12 m/s
  const R = Object.fromEntries(small.map(k => [k, WAYS.map(([a, b]) => turn(k, a, b, 12))])), slow = small.filter(k => !R[k].every(r => r.s < 150));
  t.eq(slow, [], 'i 12 m/s på siden kommer alle båter under 12 m rundt på kursen innen 150 s; de som ikke gjør det');
  { const r = [9, 15].map(w => turn('teinekat', 243, 318, w)); t.ok(r.every(q => q.s < 150), 'teinekatamaranen også i 9 og 15 m/s (' + r.map(q => f(q.s)).join(', ') + ' s)'); }
  t.ok(small.every(k => R[k].every(r => r.kn < 8.2)), 'og aldri fortere enn åtte knop for å få det til (' + f(Math.max(...small.flatMap(k => R[k].map(r => r.kn)))) + ')');
  // in still water, and on the boats of 12 m and more, she keeps the speed she was given
  { const bad = small.filter(k => turn(k, 180, 90, 0).kn > 4.1); t.eq(bad, [], 'i stille vær holder de havnefarten i svingen; avvik'); }
  { const r = turn('kyst15', 90, 0, 12); t.ok(r.kn < 4.1, 'kystbåten på 14,99 m holder havnefarten i samme vind (' + f(r.kn) + ' knop)'); }
  // the speeds set for safety hold though she then turns slower (Codex on PR 1208: the kick went through the fog's limit, 6 knots for 2):
  // the game's own sjvAuto after a fog signal ahead and at the safe speed for what she sees, and lying still for a signal close by
  { const J = K.SJV, fog = (e19, kn) => S => { J.vid = S.cur; J.fog = true; J.own = null; J.ownOff = 0; J.e19 = e19; J.cap = kn * KN; };
    K.set('sjvAuto', auto); K.set('sjvFresh', none); K.set('sjvLive', () => true);
    const sg = turn('teinekat', 243, 318, 12, 3, fog({off:false, stop:false}, 9)), sf = turn('teinekat', 243, 318, 12, 3, fog(null, 3)), mi = K.sjvMinKn(), st = turn('teinekat', 243, 318, 12, 3, fog({off:false, stop:true}, 9));
    J.fog = false; J.e19 = null; J.cap = 0; K.set('sjvAuto', () => null); K.set('sjvFresh', fresh); K.set('sjvLive', live);
    t.ok(sg.kn < mi + 0.1, 'tåkesignal forut: ikke over minste styrefart (' + f(sg.kn) + ' av ' + f(mi) + ' knop)');
    t.ok(sf.kn < 3.1, 'sikker fart i tåke holdes (' + f(sf.kn) + ' av 3 knop)'); t.ok(Math.abs(st.end[3]) < 0.3, 'tåkesignal tett på: hun blir liggende (' + f(st.end[3] / KN) + ' knop)'); }
  // and by a quay (three knots) and past a mark, a pile or a bridge's pier (what her rudder bites at)
  { const q = turn('teinekat', 243, 318, 12, 3, (S, L) => { if (L) L.assist = L.s - 10; }); t.ok(q.kn < 3.1, 'ved kaia: manøverfarten på tre knop holdes (' + f(q.kn) + ')');
    K.set('dynAvoid', () => ({a:30, dh:0})); const m = turn('trebat', 243, 318, 12, 3); K.set('dynAvoid', () => null); t.ok(m.kn < 3.1, 'forbi et merke eller en brupilar: tre knop holdes (' + f(m.kn) + ')'); }
  // only where the wind holds her (the control of PR 1208): with the steerage way taken from her at every step she ends in the very same
  // place, on the same heading with the same speed, on every type and in every wind where she comes round without it
  const off = S => { K.DYN.steer = {pl:S.plan, way:0, mute:-1e9}; }, changed = {}, wrong = [];
  for (const w of [9, 12, 15]){ changed[w] = []; for (const k of ALL){ const no = WAYS.map(([a, b]) => turn(k, a, b, w, 4, off)), yes = WAYS.map(([a, b]) => turn(k, a, b, w)), same = JSON.stringify(no.map(r => r.end)) === JSON.stringify(yes.map(r => r.end)), slowest = Math.max(...no.map(r => r.s));
    if (!same){ changed[w].push(k); if (slowest < 300) wrong.push(k + ' ' + w + ' m/s'); } else if (small.includes(k) && slowest > 300) wrong.push(k + ' ' + w + ' m/s blir stående'); } }
  t.eq(wrong, [], 'båter som kommer rundt uten hjelpen, går nøyaktig som før, og alle som blir stående, får den; avvik');
  t.eq(changed[12], ['skiff', 'trebat', 'hurtigsjark', 'teinekat', 'juksebat'], 'i 12 m/s gjelder den bare de fem som blir stående');
  t.eq([changed[9], changed[15]], [['teinekat', 'juksebat'], ['skiff', 'trebat', 'snekke', 'plastsjark', 'hurtigsjark', 'teinekat', 'juksebat']], 'i 9 m/s to typer, i 15 m/s også snekka og plastsjarken, som blir stående der');
  // the next corner, and the way in: from the wrong course onto a leg of m metres at the harbours' five knots, a corner of 90 degrees to either
  // side, 60 m, and the stop at the end. How far she gets off the route once she has been past the first point, how long it takes and the fuel
  const dir = (p, h, m) => [p[0] + m * Math.sin(h / D), p[1] + m * Math.cos(h / D)];
  function way(type, from, W, each = none){
    const S = K.newState(), at = q => ({x:100 + q[0] / 1000, y:100 - q[1] / 1000}); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; wind = 12; const b = S.boat;
    b.status = 'sailing'; b.port = null; b.pos = at([0, 0]); b.heading = from / D; b.v = 5; b.dyn = null; const pl = S.plan = {wps:W.map(at), idx:0, speed:5}, Q = [[0, 0], ...W].map(q => [1e5 + q[0], 1e5 - q[1]]); K.DYN.on = true; K.DYN.line = null;
    const d = K.dynState(b), r = {s:0, off:0, fuel:0, end:1e9}; d.u = 5 * KN;
    for (; r.s < 1500 && S.plan === pl; r.s += 0.2){ each(S); K.dynAuto(d, 0.2); S.t = 600 + Math.floor(r.s / 60); r.fuel += K.fuelLph(Math.abs(d.u) / KN, 12) / 18000; if (!pl.idx) continue;
      let m = 1e9; for (let i = 1; i < Q.length; i++){ const [ax, ay] = Q[i - 1], vx = Q[i][0] - ax, vy = Q[i][1] - ay, u = Math.max(0, Math.min(1, ((d.X - ax) * vx + (d.Y - ay) * vy) / (vx * vx + vy * vy))); m = Math.min(m, Math.hypot(d.X - ax - u * vx, d.Y - ay - u * vy)); } r.off = Math.max(r.off, m); }
    r.end = Math.hypot(d.X - Q[3][0], d.Y - Q[3][1]); return r;
  }
  { const A = [], B = [], id = []; for (const k of changed[12]) for (const [a, h] of [[243, 318], [134, 71]]) for (const v of [90, -90]) for (const m of [40, 80, 150]){ const p = dir([0, 0], h, m), q = dir(p, h + v, 60), W = [p, q, dir(q, h, 60)]; A.push(way(k, a, W, off)); B.push(way(k, a, W)); id.push(k + ' ' + h + ' ' + v + ' ' + m); }
    const sum = (R, x) => R.reduce((n, r) => n + r[x], 0), most = (R, x) => Math.max(...R.map(r => r[x]));
    t.ok(most(B, 's') < 250, 'to skarpe hjørner etter hverandre, ' + B.length + ' turer: ruta er gått på høyst ' + f(most(B, 's')) + ' s (uten ' + f(most(A, 's')) + ')');
    // (the route ends where the line does, also when she is some way off it, with the help or without)
    t.ok(sum(B, 'end') < 0.8 * sum(A, 'end'), 'nærmere stoppet når ruta er slutt: snitt ' + f(sum(B, 'end') / B.length) + ' m (uten ' + f(sum(A, 'end') / A.length) + ')');
    t.eq(id.filter((n, i) => B[i].off > A[i].off + 12), [], 'og ingen kommer mer enn 12 m lenger av ruta enn uten hjelpen; avvik');
    t.ok(sum(B, 'off') < 0.6 * sum(A, 'off') && most(B, 'off') < 0.5 * most(A, 'off'), 'lengst av ruta: ' + f(most(B, 'off')) + ' m (uten ' + f(most(A, 'off')) + '), snitt ' + f(sum(B, 'off') / B.length) + ' m (uten ' + f(sum(A, 'off') / A.length) + ')');
    t.ok(sum(B, 'fuel') < sum(A, 'fuel'), 'og bruker ikke mer drivstoff: ' + sum(B, 'fuel').toFixed(2) + ' l på alle turene (uten ' + sum(A, 'fuel').toFixed(2) + ')'); }
}
