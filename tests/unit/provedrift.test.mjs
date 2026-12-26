// Tilbakemelding #1868: the fishing time of a survey station stood still. The minute was counted where the boat had drifted to, and jigging
// by hand alone she drifts out of the station's kilometre before its time is done. It counts from where she began jigging (b.driftHome,
// lieDrift in 16b-dyn.js), as a search mission's place does (letedrift.test.mjs). The real drift is run here, in the order step() has them.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, R = K.get('TUR').stasjonR, W = K.get('window');
  const keep = {}; for (const n of ['dynDrift', 'windAt', 'isLand', 'groundCheck', 'coastDist', 'curBoat', 'crewAboard']) keep[n] = K.get(n);
  try {
    // the wind sets her east, 0.3 m/s: 1.08 km in an hour; alone, jigging by hand, so nobody runs her back up
    K.set('dynDrift', () => ({e:0.3, n:0, v:0.3, a:Math.PI / 2})); K.set('windAt', () => 8); K.set('isLand', () => false); K.set('groundCheck', () => null);
    K.set('coastDist', () => 5); K.set('curBoat', () => ({tx:0, ty:0})); K.set('crewAboard', () => []);
    S.lang = 'no'; S.tut = 0; S.me = S.cur; S.plan = null; b.type = 'sjarkny'; K.applyVessel(); b.port = null; b.gop = null; b.anch = null; b.fuel = 50; W.jigActive = true;
    const c = {x:500, y:500}, mk = need => ({k:'prove', kind:'stasjon', p:c, need, min:0, stage:'fish', owner:'', id:1});
    // (two kilos come aboard in the first minute, so the station ends at the measuring board)
    const fish = (m, x, y, n, kg = 2) => { b.status = 'fishing'; b.pos = {x, y}; b.heading = 0; b.drv = null; b.driftHome = null; S.hold = [];
      for (let i = 0; i < n && m.stage === 'fish'; i++){ S.t++; K.turProveMinute(m, b); if (!i && kg) S.hold = [{sp:'sei', kg, t:S.t, q:1}]; K.lieDrift(S.t / 60); } };

    let m = mk(120); fish(m, 500, 500, 119);
    t.ok(K.dist(b.pos, c) > R, 'hun driver ut av stasjonens ' + R + ' km (' + K.dist(b.pos, c).toFixed(2) + ' km)');
    t.eq(m.min, 119, 'to timer på stasjonen teller hvert minutt, også når båten driver');
    m = mk(120); fish(m, 500, 500, 120); t.eq(m.stage, 'measure', 'tida er fisket: målebrettet');
    m = mk(60); fish(m, 500 + R - 0.2, 500, 60); t.eq(m.stage, 'measure', 'begynte hun nær kanten, teller timen likevel');
    m = mk(60); fish(m, 500 - R - 0.5, 500, 59); t.ok(m.min > 0 && m.min < 59, 'driver hun inn på stasjonen, teller det fra da (' + m.min + ' min)');

    // what still does not count
    m = mk(60); fish(m, 500 + R + 0.2, 500, 60); t.eq(m.min, 0, 'begynte hun utenfor og driver bort: teller ikke');
    m = mk(60); fish(m, 500, 500, 30); fish(m, 500 + R + 0.2, 500, 30); t.eq(m.min, 30, 'ny start utenfor stasjonen: teller ikke');
    m = mk(60); b.status = 'idle'; b.pos = {x:500, y:500}; b.driftHome = null; for (let i = 0; i < 10; i++){ S.t++; K.turProveMinute(m, b); K.lieDrift(S.t / 60); }
    t.eq(m.min, 0, 'ligger hun stille uten å fiske: teller ikke');
  } finally { for (const n in keep) K.set(n, keep[n]); W.jigActive = false; }
}
