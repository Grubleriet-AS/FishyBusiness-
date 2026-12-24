// The course with a boat in tow (tilbakemelding #1797; core/16b-dyn.js dynAuto, dynRudMax): the tow holds the speed at 5.5 knots with the
// engine at full, so the screw's race made the rudder bite twice what the autopilot's gains were measured with. The coastal vessel on
// 14.99 m went from hard over to hard over all the way, 56 degrees from side to side, and made 4.6 knots
export default function (t){
  const K = t.K, KN = K.NM * 1000 / 3600, D = 180 / Math.PI, ALL = Object.keys(K.VESSELS), keep = {}, f = (x, d = 1) => x.toFixed(d);
  let hs = 0, wind = 0, from = 0; const ready = globalThis.SIMREADY; globalThis.SIMREADY = true;
  const stub = {dynBank:() => {}, dynContact:() => {}, dynObsNear:() => ({boxes:[], units:[]}), dynGroundAhead:() => null, dynAvoid:() => null, dynTight:() => false, sjvAuto:() => null, styrTick:() => false, isLand:() => false, coastSegHit:() => false,
    groundCheck:() => null, depthNav:() => 100, curBoat:() => ({m:0, x:0, y:0}), gridScale:() => 1, gridGamma:() => 0, fuelUse:() => {}, tatAdd:() => {}, simAreaReady:() => true, anvTick:() => {},
    seaPartsNear:() => ({w:hs, tp:3 + 2 * hs, dir:from, sw:hs / 2, swTp:9, swDir:from}), windAt:() => wind, windDir:() => from};
  for (const [k, v] of Object.entries(stub)){ keep[k] = K[k]; K.set(k, v); }
  // north for 2 km from a start 17 degrees off, then a corner of th degrees; through the game's own tick (dynTick), dt real seconds a tick.
  // Returns the swing from side to side in the last half of the first leg and the speed there, and how far off the second leg she runs
  function sail(type, o = {}){
    hs = o.hs || 0; wind = o.wind || 0; from = o.from || 0; const S = K.newState(), dt = o.dt || 0.25, th = (o.th || 0) / D; K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; const b = S.boat;
    b.status = 'sailing'; b.port = null; b.pos = {x:100, y:100}; b.heading = o.hd == null ? 0.3 : o.hd; b.v = 0; b.dyn = null; S.helm = {on:false}; K.HELM.pace = null;
    if (o.tow !== false) S.turer = {act:[{k:'slep', stage:'tow', vid:S.cur, id:1, p:{x:100, y:100}}], board:[]};
    const c = {x:100, y:98}, e = {x:c.x + 2 * Math.sin(th), y:c.y - 2 * Math.cos(th)}; S.plan = {wps:[c, e], idx:0, speed:K.BOAT.vcruise}; K.DYN.on = true; K.DYN.line = null; K.DYN.dep = null; K.DYN.hold = false; K.DYN.debt = 0;
    const d = K.dynState(b), P = [], U = [], R = []; let wide = 0;
    for (let i = 0; i < 1200 / dt && b.status === 'sailing' && S.plan; i++){ K.dynTick(dt); S.t += dt * 6 / 60; const y = d.Y / 1000 - 98;
      if (y > 0.25 && y < 1){ P.push(Math.atan2(Math.sin(d.psi), Math.cos(d.psi)) * D); U.push(d.u / KN); R.push(Math.abs(d.dl) * D); }
      if (y < 0.1){ if (!th) break; const X = d.X - c.x * 1000, Y = d.Y - c.y * 1000, al = X * Math.sin(th) - Y * Math.cos(th), off = X * Math.cos(th) + Y * Math.sin(th); if (al > 0) wide = Math.max(wide, Math.abs(off)); if (al > 1200) break; } }
    return {swing:P.length ? Math.max(...P) - Math.min(...P) : 999, kn:U.length ? Math.min(...U) : 0, rud:R.length ? Math.max(...R) : 99, wide, tow:K.turTowing()};
  }
  try {
    const bad = (a, fn) => Object.keys(a).filter(k => !fn(a[k]));
    { const o = {}; for (const k of ALL) o[k] = sail(k); const w = ALL.reduce((a, k) => o[k].swing > o[a].swing ? k : a);
      t.ok(ALL.every(k => o[k].tow), 'båten har et slep på'); t.eq(bad(o, q => q.swing < 2 && q.kn > 5.3), [], 'med slep i stille vær holder hun kursen innen 2° og farten på 5,5 knop, alle båttypene (verst ' + w + ' ' + f(o[w].swing) + '°, ' + f(o[w].kn) + ' kn); avvik'); }
    { const o = {}; for (const [n, q] of Object.entries({'0,5 m fra siden':{hs:0.5, wind:6, from:90}, '1,5 m skrått aktenfra':{hs:1.5, wind:12, from:135}, '3 m forfra':{hs:3, wind:18}, 'baugen feil vei':{hd:2.8}, '60 bilder i sekundet':{dt:1 / 60}, 'et bilde i sekundet':{dt:1}})) o[n] = sail('kyst15', q);
      t.eq(bad(o, q => q.swing < 20 && q.kn > 5 && q.rud < 20), [], 'kystbåten på 14,99 m holder kursen med slep også i sjø, fra feil vei og ved høy og lav bildetakt (' + Object.entries(o).map(([k, q]) => k + ' ' + f(q.swing) + '°').join(', ') + '); avvik'); }
    { const o = {}; for (const th of [45, 90, 130]) o[th] = {a:sail('kyst15', {th}).wide, b:sail('kyst15', {th, tow:false}).wide};
      t.eq(bad(o, q => q.a < q.b + 5), [], 'og går ikke videre ut i hjørnene enn uten slep (' + Object.entries(o).map(([k, q]) => k + '°: ' + f(q.a, 0) + ' m mot ' + f(q.b, 0) + ' m').join(', ') + '); avvik'); }
    // what is as it was: all of the wheel where nothing holds her back, and never under half of it
    { const P = K.dynCal('kyst15').P, u = 5.5 * KN; t.eq([K.dynRudMax(P, u, 1), K.dynRudMax(P, 0, 11), K.dynRudMax(P, -1, 11), K.dynRudMax(P, 0.5, 99)], [1, 1, 1, 0.5], 'uten noe som holder igjen, og akterover, har autopiloten hele roret, og aldri under halvparten');
      t.ok(K.dynRudMax(P, u, 11, 0.5) > K.dynRudMax(P, u, 11), 'når skruen og roret er ute av vannet i sjøen, bruker den mer av roret'); }
  } finally { for (const k in keep) K.set(k, keep[k]); globalThis.SIMREADY = ready; }
}
