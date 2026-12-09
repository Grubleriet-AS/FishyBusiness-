// Man overboard stops the boat (core/14b-sikkerhet.js mobHalt, mobWater). Discord 08.12.2026: the route ran on at cruise speed after the
// fall (the MOB mark 6 km off after 26 minutes, the boat jigging at a fishing waypoint), and beside the buoy the boat «bare ville begynne
// og trekke istedet for og prioritere MOB»: the haul held her at 2.5 knots, over the ladder's and the sling's 2.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, MOBF = K.get('MOBF');
  b.type = 'sjark'; K.applyVessel(); const pt = K.portById('finnsnes'); S.t = 10 * 24 * 60 + 12 * 60;
  const C = [K.genCrew(), K.genCrew()]; C[0].name = 'Stian Nilsen'; C[1].name = 'Kari Berg'; S.crew = C; S.me = S.cur; MOBF.live = true; MOBF.fol = S.cur;
  const on = [{p:{c:C[0], st:'fiske'}, w:1.2}, {p:{c:C[1], st:'sloy'}, w:1}];
  // 1. under way on a route with a fishing waypoint 6 km ahead: the route is cut to the boat's stopping way, the fishing waypoint gone
  b.pos = {x:pt.p.x + 2, y:pt.p.y + 1}; b.status = 'sailing'; b.heading = 0; b.v = 7.5;
  S.plan = {wps:[{x:b.pos.x, y:b.pos.y - 6, fish:4}], idx:0, speed:7.5, full:false, returning:false, unsafe:[false]};
  K.mobStart(on[0], on, {sst:6, dark:false});
  const wp = S.plan && S.plan.wps[S.plan.wps.length - 1];
  t.ok(S.plan && S.plan.halt && !(wp.fish > 0) && K.dist(b.pos, wp) < 0.35, 'under seiling: ruta er kortet ned til båtens stoppelengde, uten fiskepunktet', S.plan && [S.plan.halt, wp, K.dist(b.pos, wp)]);
  t.ok(K.mobWater(), 'personen er i sjøen (mobWater)');
  // a waypoint with fishing or a haul while she is in the water: the boat stops there, no work
  S.plan = {wps:[{x:b.pos.x, y:b.pos.y, fish:3}], idx:0, speed:6, full:false, returning:false, unsafe:[false]}; b.status = 'sailing';
  K.arrive(S.plan.wps[0]);
  t.ok(b.status === 'idle' && !S.plan && !b.fishUntil, 'et fiskepunkt under mann over bord: båten stopper, ingen fisking', [b.status, b.fishUntil]);
  // the haul cannot be started
  S.sets = [{id:'g1', vid:S.cur, kind:'garn', n:10, a:{...b.pos}, b:{x:b.pos.x + 0.5, y:b.pos.y}}];
  const why = K.startHaul('g1');
  t.ok(why && /Mann over bord/.test(why[0]) && !b.gop, 'trekkingen kan ikke startes mens personen er i sjøen', why);
  // 2. fishing at the grounds when the hand goes over: the fishing stops
  S.mob = null; S.mobs = []; b.status = 'fishing'; b.fishUntil = S.t + 120; S.plan = null; b.v = 0;
  K.mobStart(on[0], on, {sst:6, dark:false});
  t.ok(b.status === 'idle' && !b.fishUntil, 'fisket på feltet: fisket stopper', [b.status, b.fishUntil]);
  // 3. fishing at a waypoint of a route with more ahead (the kontroll 09.12.2026): the route goes too, so she does not lie still under a
  // plan nobody starts again
  S.mob = null; S.mobs = []; b.status = 'fishing'; b.fishUntil = S.t + 120; b.v = 0;
  S.plan = {wps:[{x:b.pos.x, y:b.pos.y, fish:2}, {x:b.pos.x, y:b.pos.y - 3}], idx:1, speed:7, full:false, returning:false, unsafe:[false, false]};
  K.mobStart(on[0], on, {sst:6, dark:false});
  t.ok(b.status === 'idle' && !S.plan, 'fisket på et punkt i ruta: båten ligger stille, og ruta er tatt bort', [b.status, !!S.plan]);
  // 4. a trip of the driftsplan: cut by the plan's own abort
  let ab = 0; const pa = K.get('plan2Abort'); K.set('plan2Abort', o => { ab++; S.plan = null; b.status = 'idle'; });
  try { S.mob = null; S.mobs = []; b.status = 'fishing'; b.fishUntil = S.t + 120; S.plan = {wps:[{x:b.pos.x, y:b.pos.y - 3}], idx:0, speed:7, ops:true, unsafe:[false]};
    K.mobStart(on[0], on, {sst:6, dark:false}); t.ok(ab === 1 && !S.plan, 'driftsplanens tur: avbrutt med planens egen plan2Abort', ab); }
  finally { K.set('plan2Abort', pa); }
}
