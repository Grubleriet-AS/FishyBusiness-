// Driftsplan 3 (core/06k-plan3.js): when the home the plan finds is itself a fish plant, the plan lands there, not at another plant
// a little nearer the grounds (tilbakemelding #290, 08.12.2026: a skiff lying at the plant the player had chosen as her own got a plan
// that landed at a plant out in the islands instead). Before, plan3Derive set the landing to «near» and plan2Make picked of the three
// plants nearest the grounds the one reached soonest, without looking at the home. A home that is no plant keeps «near».
export default function (t){
  const K = t.K, {newState, PORTS, plan3New, plan3Derive, p2PlantOk, kmTrue, portById} = K;
  K.set('S', newState()); const S = K.get('S');
  S.pgear.lines.hyse.n = 8; S.pgear.lines.hyse.baited = 8;
  // a plant with another plant within 15 km of it: the ring between them, a little nearer the other one
  const plants = PORTS.filter(p => p.mottak && !p.rorbu && p2PlantOk(p));
  let A = null, B = null;
  for (const a of plants){ const b = plants.find(q => q !== a && kmTrue(q.p, a.p) > 4 && kmTrue(q.p, a.p) < 15); if (b){ A = a; B = b; break; } }
  t.ok(!!A && !!B, 'to mottak innen 15 km av hverandre (' + (A && A.id) + ', ' + (B && B.id) + ')');
  if (!A) return;
  const ring = {x:A.p.x + (B.p.x - A.p.x) * 0.6, y:A.p.y + (B.p.y - A.p.y) * 0.6};
  S.home = A.id; S.boat.status = 'port'; S.boat.port = A.id; S.boat.pos = {x:A.p.x, y:A.p.y}; S.me = S.cur;
  const o = plan3New(ring, 'line', {lk:'hyse', bait:'sild'});
  const why = plan3Derive(o, [{x:ring.x, y:ring.y, s:0.1}]);
  t.ok(!why, 'planen finnes (' + (why ? why.no || why : 'ingen feil') + ')');
  const home = portById(o.home);
  t.ok(!!home && p2PlantOk(home), 'hjemmet er et mottak (' + o.home + ')');
  t.ok(o.land.mode === 'port' && o.land.port === o.home, 'hjemmet er et mottak: planen leverer der (' + JSON.stringify([o.land.mode, o.land.port, o.home]) + ')');
  // a home that is no plant: the nearest plant, as before
  const Q = PORTS.find(p => !p.mottak && !p.rorbu && !p2PlantOk(p));
  if (Q){ S.home = Q.id; S.boat.port = Q.id; S.boat.pos = {x:Q.p.x, y:Q.p.y};
    const o2 = plan3New(Q.p, 'line', {lk:'hyse', bait:'sild'}), why2 = plan3Derive(o2, [{x:Q.p.x, y:Q.p.y, s:0.1}]), pl = p2PlantOk(portById(o2.home));
    t.ok(!why2, 'planen fra et hjem som ikke er mottak finnes (' + (why2 ? why2.no || why2 : 'ingen feil') + ')');
    t.ok(pl ? o2.land.mode === 'port' && o2.land.port === o2.home : o2.land.mode === 'near' && o2.land.port === null, 'et hjem som ' + (pl ? 'er' : 'ikke er') + ' mottak: ' + (pl ? 'leverer der' : 'nærmeste mottak som før') + ' (' + JSON.stringify([o2.land.mode, o2.land.port, o2.home]) + ')'); }
  // an ocean vessel: her home is only the plant nearest the ring (plan3Home), so she lands where the sea route is shortest, as before
  { const {applyVessel} = K, b = S.boat, t0 = b.type; b.type = 'autoliner'; applyVessel(); S.lag = null; S.ops = null; S.sets = [];
    S.home = A.id; b.status = 'port'; b.port = A.id; b.pos = {x:A.p.x, y:A.p.y};
    const o3 = plan3New(ring, 'line', {lk:'hyse'}), why3 = plan3Derive(o3, [{x:ring.x, y:ring.y, s:0.1}]);
    t.ok(!why3 && o3.land.mode === 'near' && o3.land.port === null, 'havfartøyet leverer der sjøveien er kortest, ikke ved hjemmet (' + JSON.stringify([why3 ? why3.no || why3 : null, o3.land.mode, o3.land.port, o3.home]) + ')');
    b.type = t0; applyVessel(); S.lag = null; }
}
