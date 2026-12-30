// Autonav keeps steerage way on a light planing hull in a fresh wind (tilbakemelding #2049; core/16b-dyn.js dynAuto, T.bite). At four
// knots, under a harbour's limit of five, the pot catamaran lay on one heading with the wheel hard over and went off the line, onto the breakwater at Silda or round and
// round. The game's own autopilot and boat model on open water; only the map, the wind, the sea and the stream are given.
export default function (t){
  const K = t.K, KN = K.NM * 1000 / 3600, none = () => {}; let wind = 0, hs = 0, fog = 1e9;
  for (const [k, v] of Object.entries({dynBank:none, dynContact:none, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:() => null, gridScale:() => 1,
    dynAvoid:() => null, dynGroundAhead:() => null, sjvAuto:() => ({off:0, v:5 * KN}), sjvFogCapV:() => fog, dynTight:() => false, dynLineHarb:() => ({out:null}), dynShallowF:() => 1, depthNav:() => 200, curBoat:() => ({x:0, y:0, m:0, tx:0, ty:0}),
    windAt:() => wind, windDir:() => 90, gridGamma:() => 0, seaDirF:() => 1, seaPartsNear:() => ({w:hs, tp:4, dir:90, sw:0, swTp:0, swDir:0})})) K.set(k, v);
  // five game minutes on a straight line on each of eight headings, 5 knots allowed: the most she is off it (m) and her top speed after a minute (knots)
  function sail(type, w, far = 40){
    wind = w; hs = Math.max(0.05, w / 30); let off = 0, kn = 0, end = 0;
    for (let i = 0; i < 8; i++){ const a = i * Math.PI / 4, s = Math.sin(a), c = Math.cos(a), S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600;
      const b = S.boat; Object.assign(b, {status:'sailing', port:null, pos:{x:100, y:100}, heading:a, v:3, dyn:null}); const pl = S.plan = {wps:[{x:100 + far * s, y:100 - far * c}], idx:0, speed:K.BOAT.vcruise}; K.DYN.on = true; K.DYN.line = null;
      const d = K.dynState(b); for (let T = 0; T < 300 && S.plan === pl; T += 0.2){ K.dynAuto(d, 0.2); const x = d.X - 1e5, y = d.Y - 1e5; off = Math.max(off, Math.abs(x * c + y * s)); if (T > 60) kn = Math.max(kn, d.u / KN); end = Math.max(end, x * s - y * c - far * 1000); } }
    return {off, kn, end}; }
  const f = r => r.off.toFixed(0) + ' m, ' + r.kn.toFixed(1) + ' knop', plan = Object.keys(K.VESSELS).filter(k => K.VESSELS[k].planing);
  t.ok(plan.includes('teinekat') && plan.length >= 4, 'de planende båtene: ' + plan.join(', '));
  { const r = sail('teinekat', 10); t.ok(r.off < 10, 'teinekatamaranen holder linja i 10 m/s der fartsgrensa er 5 knop, alle kurser (' + f(r) + ')'); t.ok(r.kn < 5.1, 'og går ikke fortere enn roret trenger'); }
  { const r = plan.map(k => [k, sail(k, 12)]); t.eq(r.filter(q => !(q[1].off < 12)).map(q => q[0]), [], 'alle de planende holder linja i 12 m/s (' + r.map(q => q[0] + ' ' + f(q[1])).join('; ') + ')'); }
  { const r = sail('teinekat', 3); t.ok(r.kn < 5.05, 'i lett bris holder hun fartsgrensa (' + f(r) + ')'); }
  { const r = sail('teinekat', 10, 0.3); t.ok(r.end < 1, 'hun stanser på punktet i 10 m/s (' + r.end.toFixed(2) + ' m forbi)'); }
  { fog = 0; const r = sail('teinekat', 12); fog = 1e9; t.ok(r.kn < 5.05, 'når tåkereglene stanser henne, får hun ikke mer fart (' + f(r) + ')'); }
}
