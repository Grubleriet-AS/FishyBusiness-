// Autonav holds a steady course with a boat in tow (tilbakemelding #1797; core/16b-dyn.js dynAuto). The tow holds her at 5.5 knots on full
// throttle, and the screw's race on the 14.99 m coastal vessel's big rudder pushed her sideways the moment the wheel went over: the
// autopilot steered by the course that slide gave, and the wheel went from hard over to hard over all the way in, her bow 56 degrees from
// side to side. The game's own autopilot and boat model run here on open water; only the map, the wind, the sea and the stream are given.
// Only the hulls with the cause (cal.slide over 1, core/16b-dyn.js dynCalRun) are steered otherwise, and only with a boat in tow.
export default function (t){
  const K = t.K, D = 180 / Math.PI, KN = K.NM * 1000 / 3600, ALL = Object.keys(K.VESSELS), f = x => x.toFixed(1);
  const avoid = K.dynAvoid; let give = {v:null}, hs = 0, cur = 0, ptow = false; globalThis.ptowTowing = () => ptow;   // (a player's boat in tow, ui/10o-ptow.js)
  const none = () => {};
  for (const [k, v] of Object.entries({dynBank:none, dynContact:none, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:() => null, gridScale:() => 1,
    dynAvoid:() => null, dynGroundAhead:() => null, sjvAuto:(d, h, ds, T) => give.v ? give.v(T) : null, dynTight:() => false, dynLineHarb:() => ({out:null}), dynShallowF:() => 1, depthNav:() => 200, curBoat:() => ({x:cur, y:0, m:cur, tx:cur, ty:0}),
    windAt:() => 6 * hs, windDir:() => 90, gridGamma:() => 0, seaDirF:() => 1, seaPartsNear:() => ({w:hs || 0.05, tp:4.5, dir:135, sw:0, swTp:0, swDir:0})})) K.set(k, v);
  // ten game minutes to settle from o.off radians off her course, then how far the bow and the rudder swing over the next five (degrees)
  function sail(type, o){
    const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; hs = o.sea || 0; cur = o.cur || 0; ptow = !!o.ptow;
    if (o.tow) S.turer = {act:[{k:'slep', stage:'tow', vid:S.cur}], board:[]};
    const b = S.boat; b.status = 'sailing'; b.port = null; b.pos = {x:100, y:100}; b.heading = o.off == null ? 0.5 : o.off; b.v = 5; b.dyn = null;
    S.plan = {wps:[{x:100, y:60}], idx:0, speed:o.kn || K.BOAT.vcruise}; K.DYN.on = true; K.DYN.line = null;
    const d = K.dynState(b), q = [1e9, -1e9, 1e9, -1e9]; let way = 0, n = 0;
    for (let T = 0; T < 900; T += 0.2){ const y = d.Y; if (o.lw != null && K.DYN.line) K.DYN.line.lw = o.lw; K.dynAuto(d, 0.2); S.t = 600 + Math.floor(T / 60); if (T < 600) continue;
      const p = K.dynAng(0, d.psi) * D, r = d.dl * D; q[0] = Math.min(q[0], p); q[1] = Math.max(q[1], p); q[2] = Math.min(q[2], r); q[3] = Math.max(q[3], r); way += y - d.Y; n += 0.2; }
    return {bow:q[1] - q[0], rud:q[3] - q[2], kn:way / n / KN, capF:K.DYN.env.capF, end:[d.X, d.Y, d.psi, d.u, d.v, d.r, d.dl]};
  }
  // a manoeuvre under tow along the points W (metres from the start, x east, y north) with o.piles in the water ([x, y, radius]) and o.off a way
  // given to another vessel (metres to starboard of the line from o.from to o.to along it): the most she is off her line (off), the least water
  // between her side and a pile (room), the full swings of the wheel from side to side (swings) and whether she came through (done)
  function way(type, W, o = {}){
    const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; hs = o.sea || 0; cur = o.cur || 0; ptow = false; S.turer = {act:[{k:'slep', stage:'tow', vid:S.cur}], board:[]};
    const at = q => ({x:100 + q[0] / 1000, y:100 - q[1] / 1000}), b = S.boat, ob = (o.piles || []).map(q => ({t:0, x:at(q).x * 1000, z:at(q).y * 1000, r:q[2]})), C = K.HIND.C, idx = new Map();
    for (const q of ob){ const k = Math.floor(q.x / C) * 1048576 + Math.floor(q.z / C); idx.set(k, (idx.get(k) || []).concat(q)); }
    K.set('obsIndex', () => idx); K.set('dynAvoid', ob.length ? avoid : () => null); give.v = o.off ? T => T.s > o.from && T.s < o.to ? {off:o.off, v:1e9} : null : null;
    b.status = 'sailing'; b.port = null; b.pos = at([0, 0]); b.heading = Math.atan2(W[0][0], W[0][1]); b.v = 5; b.dyn = null; S.plan = {wps:W.map(at), idx:0, speed:K.BOAT.vcruise}; K.DYN.on = true; K.DYN.line = null;
    const d = K.dynState(b), pl = S.plan, P = K.dynCalOf(b).P, r = {off:0, room:1e9, swings:0, T:0, over:0}; let side = 0;
    for (; r.T < 1800 && S.plan === pl; r.T += 0.2){ K.dynAuto(d, 0.2); S.t = 600 + Math.floor(r.T / 60); const T = K.DYN.line; if (!T) continue;
      if (T.s > T.end - 60){ r.done = true; break; }
      let m = 1e9; for (let i = 1; i < T.P.length; i++){ const [ax, ay] = T.P[i - 1], vx = T.P[i][0] - ax, vy = T.P[i][1] - ay, u = Math.max(0, Math.min(1, ((d.X - ax) * vx + (d.Y - ay) * vy) / (vx * vx + vy * vy))); m = Math.min(m, Math.hypot(d.X - ax - u * vx, d.Y - ay - u * vy)); }
      r.off = Math.max(r.off, m); if (o.off && T.s > o.from && T.s < o.to)r.over = Math.max(r.over, m - o.off);
      const sn = Math.sin(d.psi), c = Math.cos(d.psi); for (const q of ob){ const dx = q.x - d.X, dz = q.z - d.Y, a = Math.max(0, Math.abs(dx * sn - dz * c) - P.L / 2), l = Math.max(0, Math.abs(dx * c + dz * sn) - P.B / 2); r.room = Math.min(r.room, Math.hypot(a, l) - q.r); }
      if (Math.abs(d.dl) > 0.35 && Math.sign(d.dl) !== side){ if (side) r.swings++; side = Math.sign(d.dl); } }
    give.v = null; K.set('dynAvoid', () => null); return r;
  }
  const tow = Object.fromEntries(ALL.map(k => [k, sail(k, {tow:true})])), k15 = tow.kyst15;
  t.ok(k15.bow < 2 && k15.rud < 5, 'kystbåten på 14,99 m holder kursen med slep i stille vær (baugen ' + f(k15.bow) + '°, roret ' + f(k15.rud) + '°)');
  t.near(k15.kn, 5.5, 0.1, 'og gjør god slepefart langs ruta (knop)');
  t.eq(ALL.filter(k => !(tow[k].bow < 2 && tow[k].kn > 5.4)), [], 'alle båttypene holder kurs og fart med slep; avvik');
  { const r = [2, 3, 4].map(kn => sail('kyst15', {tow:true, kn})); t.ok(r.every(q => q.bow < 2), 'også når hun sleper saktere, 2, 3 og 4 knop (' + r.map(q => f(q.bow)).join(', ') + '°)'); }
  { const r = [1, 2, 3].map(sea => sail('kyst15', {tow:true, sea})); t.ok(r.every((q, i) => q.bow < 4 * (i + 1) && q.rud < 60), 'og i 1, 2 og 3 m sjø på låringen (' + r.map(q => f(q.bow)).join(', ') + '°)'); }
  { const r = [0.15, 0.4].map(cur => sail('kyst15', {tow:true, cur})); t.ok(r.every(q => q.bow < 2 && q.rud < 5), 'og med strømmen på tvers, 0,15 og 0,4 m/s (' + r.map(q => f(q.bow)).join(', ') + '°)'); }
  { const r = sail('kyst15', {ptow:true}); t.ok(r.bow < 2 && r.kn > 5.4, 'og med en annen spillers båt på slep (' + f(r.bow) + '°, ' + f(r.kn) + ' knop)'); }
  // the cause is in the hull: cal.slide is over 1 on the 14.99 m hulls alone, also when the others have a stronger engine, and with a boat in
  // tow the others steer as before: given a wrong eased leeway at every step they end in the very same place (the control of PR 1043)
  const big = ALL.filter(k => K.dynCal(k).slide > 1);
  t.eq(big, ALL.filter(k => K.VESSELS[k].len === 14.99), 'sideglidet veier mer enn svingen bare på skrogene på 14,99 m');
  t.eq(ALL.filter(k => !big.includes(k) && !(K.dynCal(k, 1.25).slide < 1)), [], 'og ikke på de andre med 25 % mer toppfart; avvik');
  { const bad = []; for (const k of ALL) if (!big.includes(k)) for (const sea of [0, 1.5]) if (JSON.stringify(sail(k, {tow:true, sea, lw:0}).end) !== JSON.stringify(sail(k, {tow:true, sea, lw:0.3}).end)) bad.push(k + ' ' + sea + ' m');
    t.eq(bad, [], 'de andre båttypene styrer med slep nøyaktig som før, i stille vær og 1,5 m sjø; avvik'); }
  // the manoeuvres with a tow on the hulls steered otherwise. Before the fix (kyst15 / snurrevad15): up to 23 / 12 m off the line in the
  // turns with 17 / 13 full swings of the wheel, 21 / 26 m in the winding sound with 50 / 40, 7 / 12 m past the line given way to, and the side
  // of snurrevad15 against the piles of a 20 m gate in 1.5 m sea. After it a turn of 120 degrees is wider on snurrevad15, 16.5 m for 12
  { const sin = a => Math.sin(a * Math.PI / 180), cos = a => Math.cos(a * Math.PI / 180), turn = a => [[0, 600], [600 * sin(a), 600 + 600 * cos(a)]];
    const sound = (a, l) => { const W = [[0, 300]]; for (let i = 0; i < 6; i++){ const h = (i % 2 ? -1 : 1) * a / 2, p = W[i]; W.push([p[0] + l * sin(h), p[1] + l * cos(h)]); } return W.concat([[W[6][0], W[6][1] + 300]]); };
    for (const k of big){ const T = [30, 60, 90, 120].map(a => way(k, turn(a))), Q = [[30, 100], [50, 150], [80, 250]].map(q => way(k, sound(...q))), G = [30, 60].map(off => way(k, [[0, 1200]], {off, from:300, to:700})), g = way(k, [[0, 1200]], {sea:1.5, piles:[[10, 600, 1], [-10, 600, 1]]});
      t.ok(T.every(r => r.done && r.swings <= 1) && T.slice(0, 3).every(r => r.off < 13) && T[3].off < 23, k + ' med slep i svinger på 30, 60, 90 og 120° (' + T.map(r => f(r.off)).join(', ') + ' m av linja)');
      t.ok(Q.every(r => r.done && r.off < 15 && r.swings <= 8), 'og i et buktet sund, svinger på 30, 50 og 80° (' + Q.map(r => f(r.off)).join(', ') + ' m av linja)');
      t.ok(G.every(r => r.done && r.over < 3 && r.swings <= 2), 'og når hun viker 30 og 60 m for et annet fartøy (' + G.map(r => f(r.over)).join(', ') + ' m forbi)');
      t.ok(g.done && g.room > 4, 'og mellom to peler med 20 m imellom i 1,5 m sjø (' + f(g.room) + ' m klaring)'); } }
  // without a tow the eased leeway (DYN.line.lw) has no say, also where the sea holds her back as a tow does: given a wrong one at every
  // step she ends in the very same place, on the same heading with the same rudder (Codex on PR 1043: the sea raises capF too)
  { const bad = [], cap = []; for (const k of ALL) for (const sea of [0, 3]){ const a = sail(k, {sea, lw:0}), c = sail(k, {sea, lw:0.3}); if (sea === 3) cap.push(a.capF); if (JSON.stringify(a.end) !== JSON.stringify(c.end)) bad.push(k + ' ' + sea + ' m'); }
    t.ok(cap.filter(c => c > 2).length >= 3, 'sjøen alene holder flere båttyper så langt nede som et slep gjør (capF over 2 på ' + cap.filter(c => c > 2).length + ')');
    t.eq(bad, [], 'uten slep styrer alle båttypene som før, i stille vær og i 3 m sjø; avvik'); }
  { const r = sail('kyst15', {}); t.ok(r.bow < 2 && r.kn > 9.9, 'uten slep går hun som før (' + f(r.bow) + '°, ' + f(r.kn) + ' knop)'); }
  delete globalThis.ptowTowing;
}
