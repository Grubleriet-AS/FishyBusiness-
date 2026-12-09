// The distress call in dangerous seas (core/05-vessels.js risk; tilbakemelding #388): since 17.11.2026 the coast's boats have no wind
// limit (windLim is Infinity: «Vinden er ikke så farlig»), so they stay out in a wind over BOAT.risk[3]. The wind alone must then not call
// the rescue boat (with the catch lost and the fee) at random minute after minute; the sea over the boat's danger limit (BOAT.risk[1])
// still does, and the ocean fleet keeps the wind as before.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, BOAT = K.get('BOAT'), M = K.get('Math');
  const rnd = M.random, mob = K.get('mobRisk'), res = K.get('rescue');
  let calls = 0, q = [];
  K.set('mobRisk', null); K.set('rescue', () => { calls++; });
  M.random = () => q.length ? q.shift() : 0.5;
  // one minute where the dice fall on the distress branch: under the gate (0.2/60), then r over 0.85
  const minute = (W, hs) => { calls = 0; q = [0.001, 0.95]; b.status = 'fishing'; b.hove = null; S.tut = null; K.risk(W, hs); return calls; };
  try {
    for (const ty of ['skiff', 'sjark']){
      b.type = ty; K.applyVessel(); b.engH = 0; b.svcAt = 0;
      const W = BOAT.risk[3] + 1, calm = BOAT.risk[0] * 0.5;
      t.ok(K.windLim() === Infinity && K.riskLevel(W, calm) === 2, ty + ': vinden ' + W.toFixed(1) + ' m/s alene er nivå 2, og båten snur ikke for den');
      t.eq(minute(W, calm), 0, ty + ': vinden alene tilkaller ikke redningsskøyta');
      t.eq(minute(0, BOAT.risk[1] + 0.1), 1, ty + ': sjøen over det båten tåler, tilkaller den som før');
      // Discord 08.12.2026 («farlig sjø selv om er kun 0,1–0,2 m bølger, og hyppige motorstopp»): the wind alone stops no engine on a flat
      // sea, and the danger shown where she is (riskHere) is not red from the wind alone
      q = [0.001, 0.5]; b.status = 'fishing'; b.hove = null; K.risk(W, calm);
      t.ok(b.status === 'fishing', ty + ': vinden alene på flat sjø gir ingen motorstopp (status ' + b.status + ')');
      t.ok(K.riskHere(W, calm) <= 1 && K.riskHere(0, BOAT.risk[1] + 0.1) === 2, ty + ': faren her er ikke «farlig» av vinden alene, men av sjøen');
    }
    b.type = 'autoliner'; K.applyVessel(); b.engH = 0; b.svcAt = 0;
    t.eq(minute(BOAT.risk[3] + 1, BOAT.risk[0] * 0.5), 1, 'havbåten: vinden over grensen tilkaller den som før');
    t.ok(K.riskHere(BOAT.risk[3] + 1, 0) === 2, 'havbåten: vinden over grensen er «farlig» som før');
  } finally { M.random = rnd; K.set('mobRisk', mob); K.set('rescue', res); b.type = 'sjark'; K.applyVessel(); }
}
