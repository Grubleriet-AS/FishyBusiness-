// Autonav holds a steady course with a boat in tow (tilbakemelding #1797; core/16b-dyn.js dynAuto). The tow holds her at 5.5 knots on full
// throttle, and the screw's race on the 14.99 m coastal vessel's big rudder pushed her sideways the moment the wheel went over: the
// autopilot steered by the course that slide gave, and the wheel went from hard over to hard over all the way in, her bow 56 degrees from
// side to side. The game's own autopilot and boat model run here on open water; only the map, the wind, the sea and the stream are given.
export default function (t){
  const K = t.K, D = 180 / Math.PI, KN = K.NM * 1000 / 3600, ALL = Object.keys(K.VESSELS), f = x => x.toFixed(1);
  let hs = 0, cur = 0, ptow = false; globalThis.ptowTowing = () => ptow;   // (a player's boat in tow, ui/10o-ptow.js)
  const none = () => {};
  for (const [k, v] of Object.entries({dynBank:none, dynContact:none, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:() => null, gridScale:() => 1,
    dynAvoid:() => null, dynGroundAhead:() => null, sjvAuto:() => null, dynTight:() => false, dynLineHarb:() => ({out:null}), dynShallowF:() => 1, depthNav:() => 200, curBoat:() => ({x:cur, y:0, m:cur, tx:cur, ty:0}),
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
  const tow = Object.fromEntries(ALL.map(k => [k, sail(k, {tow:true})])), k15 = tow.kyst15;
  t.ok(k15.bow < 2 && k15.rud < 5, 'kystbåten på 14,99 m holder kursen med slep i stille vær (baugen ' + f(k15.bow) + '°, roret ' + f(k15.rud) + '°)');
  t.near(k15.kn, 5.5, 0.1, 'og gjør god slepefart langs ruta (knop)');
  t.eq(ALL.filter(k => !(tow[k].bow < 2 && tow[k].kn > 5.4)), [], 'alle båttypene holder kurs og fart med slep; avvik');
  { const r = [2, 3, 4].map(kn => sail('kyst15', {tow:true, kn})); t.ok(r.every(q => q.bow < 2), 'også når hun sleper saktere, 2, 3 og 4 knop (' + r.map(q => f(q.bow)).join(', ') + '°)'); }
  { const r = [1, 2, 3].map(sea => sail('kyst15', {tow:true, sea})); t.ok(r.every((q, i) => q.bow < 4 * (i + 1) && q.rud < 60), 'og i 1, 2 og 3 m sjø på låringen (' + r.map(q => f(q.bow)).join(', ') + '°)'); }
  { const r = [0.15, 0.4].map(cur => sail('kyst15', {tow:true, cur})); t.ok(r.every(q => q.bow < 2 && q.rud < 5), 'og med strømmen på tvers, 0,15 og 0,4 m/s (' + r.map(q => f(q.bow)).join(', ') + '°)'); }
  { const r = sail('kyst15', {ptow:true}); t.ok(r.bow < 2 && r.kn > 5.4, 'og med en annen spillers båt på slep (' + f(r.bow) + '°, ' + f(r.kn) + ' knop)'); }
  // without a tow the eased leeway (DYN.line.lw) has no say, also where the sea holds her back as a tow does: given a wrong one at every
  // step she ends in the very same place, on the same heading with the same rudder (Codex on PR 1043: the sea raises capF too)
  { const bad = [], cap = []; for (const k of ALL) for (const sea of [0, 3]){ const a = sail(k, {sea, lw:0}), c = sail(k, {sea, lw:0.3}); if (sea === 3) cap.push(a.capF); if (JSON.stringify(a.end) !== JSON.stringify(c.end)) bad.push(k + ' ' + sea + ' m'); }
    t.ok(cap.filter(c => c > 2).length >= 3, 'sjøen alene holder flere båttyper så langt nede som et slep gjør (capF over 2 på ' + cap.filter(c => c > 2).length + ')');
    t.eq(bad, [], 'uten slep styrer alle båttypene som før, i stille vær og i 3 m sjø; avvik'); }
  { const r = sail('kyst15', {}); t.ok(r.bow < 2 && r.kn > 9.9, 'uten slep går hun som før (' + f(r.bow) + '°, ' + f(r.kn) + ' knop)'); }
  delete globalThis.ptowTowing;
}
