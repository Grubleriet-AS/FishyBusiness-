// Tilbakemelding #1724: a search mission stood at 2 of 3 places and 9 of 10 minutes after many places fished, until the time ran out.
// The hour of a place was counted where the boat had drifted to: over 0.8 km down the wind it began again at nought, and within 0.8 km of
// a place already fished it stood still. The place is where she began jigging (b.driftHome, lieDrift in 16b-dyn.js), as long as she lies
// there jigging. The real drift is run here, in the order step() has them: the missions' minute first, then the drift.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, L = K.get('TUR_LETE'), NM = K.get('NM'), W = K.get('window');
  const keep = {}; for (const n of ['dynDrift', 'windAt', 'isLand', 'groundCheck', 'coastDist', 'curBoat', 'crewAboard']) keep[n] = K.get(n);
  try {
    // the wind sets her east, 0.3 m/s: 1.08 km in an hour; alone, jigging by hand, so nobody runs her back up
    K.set('dynDrift', () => ({e:0.3, n:0, v:0.3, a:Math.PI / 2})); K.set('windAt', () => 8); K.set('isLand', () => false); K.set('groundCheck', () => null);
    K.set('coastDist', () => 5); K.set('curBoat', () => ({tx:0, ty:0})); K.set('crewAboard', () => []);
    S.lang = 'no'; S.tut = 0; S.me = S.cur; S.plan = null; b.type = 'sjarkny'; K.applyVessel(); b.port = null; b.gop = null; b.anch = null; b.fuel = 50; W.jigActive = true;
    const c = {x:500, y:500}, mk = seen => ({k:'lete', sp:'sei', p:c, r:L.R, seen:seen || [], spot:null, min:0, stage:'fish', from:null});
    const fish = (m, x, y, n) => { b.status = 'fishing'; b.pos = {x, y}; b.heading = 0; b.drv = null; b.driftHome = null; for (let i = 0; i < n; i++){ S.t++; K.turLeteMinute(m, b); K.lieDrift(S.t / 60); } };

    let m = mk(); fish(m, 500, 500, L.need);
    t.ok(K.dist(b.pos, c) > L.apart, 'hun driver lenger enn ' + L.apart + ' km på timen (' + K.dist(b.pos, c).toFixed(2) + ' km)');
    t.eq(m.seen.length, 1, 'en time juksing fra samme sted er en plass, også når båten driver');
    t.ok(m.seen[0] && K.dist(m.seen[0], c) < 0.1, 'plassen er der hun begynte å jukse');
    fish(m, 500, 502, L.need); fish(m, 500, 498, L.need);
    t.eq(m.stage, 'answer', 'tre timer på tre steder: spørsmålene er spillerens');

    m = mk([{x:501.5, y:500}]); fish(m, 500, 500, L.need);
    t.eq(m.seen.length, 2, 'driver hun inn mot en plass som er fisket, teller timen likevel');
    m = mk(); fish(m, 500 + L.R * NM - 0.3, 500, L.need);
    t.eq(m.seen.length, 1, 'driver hun ut av området, teller timen hun begynte innenfor');

    // what still does not count
    m = mk([{x:500, y:500}]); fish(m, 500 - 0.7, 500, 40);
    t.eq(m.min, 0, 'for nær en plass som er fisket: teller ikke');
    m = mk(); fish(m, 500 + L.R * NM + 0.5, 500, L.need); t.eq(m.seen.length + m.min, 0, 'utenfor området: teller ikke');
    m = mk(); fish(m, 500, 500, 30); fish(m, 500, 502, 30); t.eq(m.seen.length, 0, 'to halvtimer på to steder er ingen plass'); t.eq(m.min, 30, 'ny plass begynner på null');
    // half an hour, a stop, and the rest from the same place
    m = mk(); fish(m, 500, 500, 30); fish(m, 500, 500.3, 30); t.eq(m.seen.length, 1, 'to halvtimer på samme sted er en plass');
  } finally { for (const n in keep) K.set(n, keep[n]); W.jigActive = false; }
}
