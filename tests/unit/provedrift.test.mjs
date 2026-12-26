// Tilbakemelding #1868: the fishing time of a survey station stood still. The minute was counted where the boat had drifted to, and jigging
// by hand alone she drifts out of the station's kilometre before its time is done. It counts from where she began jigging (b.driftHome,
// lieDrift in 16b-dyn.js), as a search mission's place does (letedrift.test.mjs). The real drift is run here, in the order step() has them.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, R = K.get('TUR').stasjonR, W = K.get('window');
  const keep = {}; for (const n of ['dynDrift', 'windAt', 'isLand', 'groundCheck', 'coastDist', 'curBoat', 'crewAboard', 'windDir']) keep[n] = K.get(n);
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

    // asleep alone aboard the status stays 'fishing', but nobody fishes and she drifts away (sleepDrift, as vesselStep has it)
    m = mk(120); fish(m, 500, 500, 10); K.set('windDir', () => 270); S.sleep = {until:S.t + 600};
    t.ok(K.sleepAlone() && b.status === 'fishing', 'hun sover alene om bord, og statusen er fortsatt fishing');
    for (let i = 0; i < 100; i++){ S.t++; K.turProveMinute(m, b); K.sleepDrift(S.t / 60); }
    t.ok(K.dist(b.pos, c) > R && m.min < 100, 'sover hun alene og driver ut av stasjonen, står tida (' + m.min + ' av 110 min, ' + K.dist(b.pos, c).toFixed(2) + ' km ute)');
    S.sleep = null;

    // every type that can jig (rigs in VESSELS), through the missions' own minute (turMinute), with gear of her own standing in the sea
    const V = K.get('VESSELS'), step = n => { for (let i = 0; i < n; i++){ S.t++; K.turMinute(); K.lieDrift(S.t / 60); } };
    const lie = (x, y) => { b.status = 'fishing'; b.pos = {x, y}; b.heading = 0; b.drv = null; b.driftHome = null; b.gop = null; S.hold = []; };
    const jigs = Object.keys(V).filter(k => (V[k].rigs || []).includes('juksa')); t.ok(jigs.length > 5, jigs.length + ' båttyper kan jukse');
    for (const k of jigs){ b.type = k; K.applyVessel(); m = Object.assign(mk(200), {vid:S.cur}); S.turer = {act:[m], board:[], done:[]};
      S.sets = [{id:1, vid:S.cur, kind:'garn', n:6, t0:S.t, a:{x:500, y:500.1}, b:{x:500, y:500.4}}];
      lie(500, 500); step(119); t.ok(K.dist(b.pos, c) > R && m.min === 119, k + ': hvert minutt teller mens hun driver, med garn stående (' + m.min + ' min)');
      // hauling her gear there is no jigging ground to count from: where she lies decides, as before
      b.gop = {op:'haul', kind:'garn'}; step(5); t.eq(b.driftHome, null, k + ': under haling har hun ingen jukseplass'); t.eq(m.min, 120, k + ': haling utenfor stasjonen teller ikke (bare minuttet hun jukset før den)'); b.gop = null; }
    b.type = 'sjarkny'; K.applyVessel(); S.sets = []; S.turer = {act:[], board:[], done:[]};

    // the race's station, as the race makes it (lopMake) and keeps it (S.lop.run.tasks, not on the board)
    const LOP = K.get('LOP'), j = LOP.legs.findIndex(L => L.fix.k === 'prove'); for (const n of ['isLandFar', 'coastDistFar', 'ruBlockMsg']) keep[n] = K.get(n);
    K.set('isLandFar', () => false); K.set('coastDistFar', () => 3); K.set('ruBlockMsg', () => null); b.gear = true;
    const run = {id:'lnk-1', vid:S.cur, type:'sjarkny', cls:'middels', t0:S.t, legs:[], pen:[], ded:[], st:'run', tasks:[]}; S.lop = {run, hist:[], best:{}, legsN:0, seq:1};
    const q = K.lopMake(run, j, 'fix', LOP.legs[j].fix); t.ok(q && q.kind === 'stasjon' && q.stage === 'fish', 'løpets oppgave er prøvestasjonen'); run.tasks.push(q);
    lie(q.p.x + R - 0.2, q.p.y); step(q.need - 1); t.ok(K.dist(b.pos, q.p) > R, 'løpet: hun driver ut av stasjonen');
    t.eq(q.min, q.need - 1, 'løpet: hvert minutt på stasjonen teller');
  } finally { for (const n in keep) K.set(n, keep[n]); W.jigActive = false; }
}
