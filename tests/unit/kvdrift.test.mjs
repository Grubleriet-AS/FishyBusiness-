// The coast guard alongside a boat that drifts (tilbakemelding #750, 06.12.2026): lying still on the field, the boat drifts across the
// wind between the minute steps (core/16b-dyn.js lieDrift, b.drv, drawn along it by livePose), while the ship's place was worked out
// once a minute from where the boat lay before the drift of the minute before was applied (kvMinute runs before vesselStep). Drifting
// toward the side the ship lies on, the boat went in under her hull. Here the minute is stepped as step() does it, and the ship's place
// (kvNpcs at the frame's clock) must keep the two half-beams and the gap from the boat as it is drawn, all through the minute.
export default function (t){
  const K = t.K, {KV, KVS, VESSELS, kvOff, kvNpcs, kvMinute, kvState, newState} = K;
  const S = newState(); K.set('S', S);
  const b = S.boat; b.type = 'skiff'; b.status = 'fishing'; b.pos = {x:600, y:700}; b.heading = 0; b.port = null;
  const bB = VESSELS.skiff.beam, need = bB / 2 + KVS.kyst.B / 2 + KV.gap.sjo, d0 = kvOff(bB, KVS.kyst, 'sjo') * 1000;
  // 20 m a minute to starboard (east, the heading is north): a skiff lying across a fresh breeze
  const dr = 0.02;
  S.t = 1000; b.drv = {x:dr, y:0, t:S.t, st:'fishing'};
  const st = kvState(); st.visit = {t0:S.t, hav:null, p:{x:b.pos.x + d0 / 1000, y:b.pos.y}, hd:0, v:0};
  const worst = [];
  for (let m = 0; m < 3; m++){
    // step(): the clock, kvMinute, then vesselStep's lieDrift (the minute before's drift applied, the next one set)
    S.t += 1; kvMinute();
    b.pos = {x:b.pos.x + b.drv.x, y:b.pos.y + b.drv.y}; b.drv = {x:dr, y:0, t:S.t, st:'fishing'};
    for (const f of [0, 0.25, 0.5, 0.75, 0.99]){
      const H = (S.t + f) / 60, live = {x:b.pos.x + b.drv.x * f, y:b.pos.y + b.drv.y * f}, n = kvNpcs(H)[0];
      const across = (n.p.x - live.x) * 1000;   // (heading north: starboard is +x)
      worst.push([m, f, +across.toFixed(1)]);
    }
  }
  const bad = worst.filter(w => w[2] < need - 0.5);
  t.ok(!bad.length, 'Kystvakta ligger ' + d0.toFixed(1) + ' m fra en skiff som driver 20 m i minuttet mot henne, hele minuttet (minst ' + need.toFixed(1) + ' m mellom sentrene)', bad.slice(0, 4));
  const far = worst.filter(w => w[2] > d0 + 1);
  t.ok(!far.length, 'og hun blir ikke liggende igjen bak båten', far.slice(0, 4));
  // at the quay she does not move with anything: the boat lies where the berth has her
  b.status = 'port'; b.drv = null; const n0 = kvNpcs((S.t + 0.5) / 60)[0];
  t.ok(n0.p === st.visit.p || (n0.p.x === st.visit.p.x && n0.p.y === st.visit.p.y), 'ved kai står hun der plassen ble regnet ut');
}
