// Tilbakemelding #627 (04.12.2026): a jig plan stopped for good once the boat was rigged for nets with nets in the sea. plan2Go
// (core/06h-plan2-engine.js) re-rigs the boat for the plan's rig before each trip; the rig cannot be changed with gear in the sea
// (rigBlock, 10-gear.js), so the plan stopped with «kan ikke rigge om til bare juksa». The jig needs no rig: it is worked on any rig,
// also with nets, lines or pots in the sea (05-vessels.js, Jonas 09.10.2026), so a jig plan goes on rigged as she is.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, {plan3New, plan2Go} = K;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel();
  // the plan's own checks are not what is tested here: the crew, the jobs, the rules and the trip itself are stubbed, so plan2Go
  // reaches the rig and then the trip (plan2Trip), which records that the plan went on
  let sets = [], trips = 0;
  K.set('mySets', () => sets);
  K.set('plan2CrewWhy', () => null); K.set('plan2JobsHold', () => false); K.set('plan2RulesWhy', () => null); K.set('meAboard', () => false);
  K.set('hasHauler', kind => kind === 'garn');
  K.set('plan2Trip', () => { trips++; return null; }); K.set('plan2Boundary', () => {});
  const go = rig => { const o = plan3New({x:500, y:300}, rig, {tackle:'mark'}); o.on = true; o.run = {day:{steps:[{k:'ut'}, {k:'juks'}, {k:'hjem'}], t0:S.t / 60}, i:2, trip:null, wait:null};
    S.ops = o; trips = 0; plan2Go(o, S.t / 60, 2); return o; };

  // 1. rigged for nets, nets in the sea, a jig plan: it goes on (it stopped before the fix)
  b.rig = 'garn'; sets = [{kind:'garn', n:2, fid:'f1'}];
  let o = go('juksa');
  t.eq([o.on, o.stop && o.stop.k, trips], [true, null, 1], 'juksplan med garn i sjøen: planen går videre og stopper ikke på riggen');
  t.eq(K.rigOf(), 'garn', 'og båten er fortsatt rigget for garn (garna står)');
  // 2. the nets hauled: the plan goes on and the boat is rigged for the jig again
  sets = [];
  o = go('juksa');
  t.eq([o.on, o.stop && o.stop.k, trips, K.rigOf()], [true, null, 1, 'juksa'], 'garna tatt opp: planen går, og båten er rigget for juksa igjen');
  // 2b. and the jig plan can be chosen and started with the nets in the sea (the independent check 06.12.2026: plan3Gear left the jig
  // out when the rig could not be changed, so the page said «ikke om bord» and Start was «Ikke klar ennå», and plan3Apply refused)
  b.rig = 'garn'; sets = [{kind:'garn', n:2, fid:'f1'}]; b.gear = true;
  t.ok(K.plan3Gear().some(g => g.rig === 'juksa'), 'juksa kan velges til planen mens garna står i sjøen', K.plan3Gear().map(g => g.rig));
  t.eq(K.plan3Apply(K.plan3New({x:500, y:300}, 'juksa', {tackle:'mark'})), null, 'og planen kan startes: riggen står som den er');
  t.ok(typeof K.plan3Apply(K.plan3New({x:500, y:300}, 'line', {lk:'hyse', bait:'sild'})) === 'string', 'en lineplan kan fortsatt ikke startes med garn i sjøen');
  // 3. a plan with gear of another kind than the nets in the sea (a line plan) still stops with the reason, as before
  b.rig = 'garn'; sets = [{kind:'garn', n:2, fid:'f1'}];
  o = go('line');
  t.eq([o.on, o.stop && o.stop.k, trips], [false, 'rig', 0], 'lineplan med garn i sjøen: stopper fortsatt på riggen');
}
