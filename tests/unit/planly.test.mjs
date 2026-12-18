// The weather's way to shelter while the plan has the boat lying at sea (tilbakemelding #1005, 11.12.2026): a plan boat at anchor or
// waiting by her gear has no route (S.plan null), so the coast's own turn-back (05-vessels.js vesselStep, startReturn) and the anchor
// dragging in a gale (06e-anchor.js anchorTick, shelterReturn) laid a route that was not the plan's (ops false). The engine read that as
// you taking the boat over (drTook, 06d-plan-felles.js) and held the plan until you gave her back: with the game closed she lay at the
// quay with the catch aboard, out of the plan, for the rest of the time away. The way to shelter is the plan's own trip now, and the plan
// lays the day again from the quay (plan2Landed), as it does after a shelter from one of its trips.
export default async function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, {plan3New} = K;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); if (!S.fleet) S.fleet = [];
  const sea = () => { const P = K.PORTS[0].p; b.status = 'idle'; b.port = null; b.v = 0; b.tow = null; b.gop = null; b.pos = {x:P.x + 0.6, y:P.y + 0.4}; S.plan = null; S.shelter = null; S.trail = []; };
  const mk = () => { const o = plan3New({x:b.pos.x, y:b.pos.y}, 'juksa', {tackle:'mark'}); o.on = true; o.held = null; o.hold = S.t / 60 + 5; S.ops = o; return o; };
  const settle = async () => { for (let i = 0; i < 200 && S.shelter; i++) await new Promise(r => setTimeout(r, 5)); };

  // This unit has no map tiles. Exercise both outcomes of the search explicitly.
  let found = false, calls = 0;
  K.set('leiaRoute', async (from, to) => {
    calls++;
    return found ? {wps:[{x:(from.x + to.x) / 2, y:(from.y + to.y) / 2}, to]} : {why:['ingen lei']};
  });

  // 1. no route found: even the fallback along the trail belongs to the plan
  sea(); S.settings.autoTo = 'home'; let o = mk();
  K.startReturn(true, 20, false, 0); await settle();
  t.ok(calls > 0 && !S.shelter && !S.plan?.wps.some(w => w.leia), 'søket fant ingen lei og reserveveien ble brukt');
  t.ok(!!S.plan && S.plan.returning, '(båten går i ly)');
  t.ok(!!S.plan && S.plan.ops === true && !K.drTook(), 'planbåt som ligger på sjøen uten rute, vinden over grensen: turen i ly er planens, ikke din');

  // 2. the anchor dragging in a gale: the nearest quay, as the plan's trip
  sea(); S.settings.autoTo = 'near'; o = mk();
  found = true; calls = 0;
  K.shelterReturn(25, 0); await settle();
  t.ok(calls > 0 && !S.shelter && S.plan?.wps[0]?.leia && S.plan.wps.at(-1).port === K.PORTS[0].id,
    'Autonav satte mellompunkt og mål ved nærmeste kai');
  t.ok(!!S.plan && S.plan.returning, '(ankeret slapp i kuling: båten går til en kai)');
  t.ok(!!S.plan && S.plan.ops === true && !K.drTook(), 'ankeret slepper i kuling med planen på: turen til kaia er planens, og planen holdes ikke');

  // 3. without a plan, or with the plan held by you, the way to shelter is yours as before
  sea(); S.settings.autoTo = 'home'; S.ops = null;
  K.startReturn(true, 20, false, 0); await settle();
  t.ok(!!S.plan && S.plan.ops === false, 'uten plan: turen i ly er din som før');
  sea(); o = mk(); o.held = {t:S.t};
  K.startReturn(true, 20, false, 0); await settle();
  t.ok(!!S.plan && S.plan.ops === false, 'planen holdt av deg: turen i ly er din som før');
  sea(); o = mk(); o.on = false;
  K.startReturn(true, 20, false, 0); await settle();
  t.ok(!!S.plan && S.plan.ops === false, 'planen av: turen i ly er din som før');
  S.ops = null; S.plan = null; S.shelter = null;
}
