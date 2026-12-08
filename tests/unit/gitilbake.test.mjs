// «Gi båten tilbake til planen» (plan2Resume, core/06h-plan2-engine.js; 06.12.2026, tilbakemelding #624 and #708 and the same player on
// Discord 05.12.2026): what you have in hand ends where she is, and the plan lays the day from there. Before, only the plan's side was
// let go: jigging by hand she went on jigging for the hours left with the plan «på» and doing nothing, and on your own route or at the
// helm the plan was held again the same minute. A set or a haul in hand, the plan's own jigging and a way to shelter are left alone.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, {plan3New, plan2Resume} = K;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.port = null; b.tow = null; S.shelter = null;
  const mk = held => { const o = plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); o.on = true; o.held = held ? {t:S.t} : null; o.hold = S.t / 60 + 5;
    o.run = {day:null, i:0, trip:{from:0, to:1}, wait:{k:'x'}}; S.ops = o; return o; };
  const hand = () => typeof K.plan2HandJig === 'function' && K.plan2HandJig();

  // 1. jigging by hand (the action bar's «Jukse», six hours): it ends, she lies still, and the day is laid again
  b.status = 'fishing'; b.fishUntil = S.t + 360; b.gop = null; S.plan = null;
  let o = mk(false); t.ok(hand(), 'du jukser selv med planen på: regnes som håndjuksing');
  plan2Resume(o);
  t.eq([b.status, b.fishUntil, S.plan, o.held, o.hold, o.run.replan, o.run.trip, o.run.wait], ['idle', null, null, null, 0, true, null, null], 'gi tilbake mens du jukser selv: juksingen slutter, båten ligger stille, og dagen legges på nytt');
  // 2. under way on a route of your own: the route ends where she is
  b.status = 'sailing'; b.v = 6; S.plan = {wps:[{x:501, y:301, port:null, fish:0}], idx:0, speed:6, returning:false}; o = mk(true);
  plan2Resume(o);
  t.eq([b.status, S.plan, b.v, o.held, o.run.replan], ['idle', null, 0, null, true], 'gi tilbake på din egen rute: ruta slutter der båten er');
  // 3. at the helm by hand
  S.settings.manual = true; S.helm = {on:true, thr:0.5, rud:0, v:3, yaw:0}; b.status = 'sailing'; b.v = 3; S.plan = null; o = mk(true);
  t.ok(K.helmOn(), '(roret for hånd er på)');
  plan2Resume(o);
  t.eq([b.status, S.helm.on, b.v, o.held], ['idle', false, 0, null], 'gi tilbake med roret for hånd: roret slippes og båten stopper');
  // 4. a haul in hand is finished first: nothing of it is touched, and the plan goes on when the gear is in
  S.helm.on = false; b.status = 'fishing'; b.fishUntil = null; b.gop = {op:'haul', kind:'garn', n:2, done:0}; S.plan = null; o = mk(true);
  t.ok(!hand(), 'et trekk for hånd er ikke håndjuksing');
  plan2Resume(o);
  t.eq([b.status, !!b.gop, o.held], ['fishing', true, null], 'gi tilbake midt i et trekk: trekket gjøres ferdig');
  // 5. the plan's own jigging (her trip, S.plan.ops) is not yours
  b.gop = null; b.status = 'fishing'; b.fishUntil = S.t + 120; S.plan = {ops:true, wps:[{x:500, y:300, fish:2, jc:1}], idx:1}; o = mk(false);
  t.ok(!hand(), 'planens egen juksing er ikke håndjuksing');
  plan2Resume(o);
  t.eq([b.status, !!S.plan, b.fishUntil], ['fishing', true, S.t + 120], 'og den røres ikke');
  // 6. the plan's own way to shelter (a return on her trip, S.plan.ops) is left alone; «Returner samme vei» on a route of yours ends as
  // any route of yours (the independent check 06.12.2026: it stood, and the plan was held again the same minute)
  b.status = 'sailing'; b.v = 6; S.plan = {wps:[{x:501, y:301, port:'x', fish:0}], idx:0, speed:6, returning:true, ops:true}; o = mk(true);
  plan2Resume(o);
  t.eq([b.status, !!S.plan, b.v], ['sailing', true, 6], 'planens egen tur i ly: ruta står');
  S.plan = {wps:[{x:501, y:301, port:'x', fish:0}], idx:0, speed:6, returning:true, ops:false}; o = mk(true);
  plan2Resume(o);
  t.eq([b.status, S.plan, K.drTook()], ['idle', null, false], 'gi tilbake på «Returner samme vei»: ruta slutter');
  // 7. under tow, and casting off on a route of yours: nothing is touched (the page says she is not free, drTook)
  b.status = 'tow'; b.tow = {t:1}; S.plan = null; o = mk(true); plan2Resume(o); t.eq([b.status, !!b.tow], ['tow', true], 'under slep: ingenting røres'); b.tow = null;
  b.status = 'unmooring'; S.plan = {wps:[{x:501, y:301, port:null, fish:0}], idx:0, speed:6, returning:false}; o = mk(true); plan2Resume(o);
  t.eq([b.status, !!S.plan, K.drTook()], ['unmooring', true, true], 'mens hun kaster loss på din egen rute: ruta står, og siden sier at båten ikke er fri');
  // 8. a set in hand is finished first, as a haul is
  b.status = 'fishing'; b.fishUntil = null; b.gop = {op:'set', kind:'garn', n:2, done:0}; S.plan = null; o = mk(true); plan2Resume(o);
  t.eq([b.status, !!b.gop], ['fishing', true], 'gi tilbake midt i et sett: settet gjøres ferdig'); b.gop = null;
  S.shelter = null;
}
