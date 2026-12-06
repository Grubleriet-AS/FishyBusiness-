// «Slett driftsplanen» while the plan is on and she is out on its trip (plan2Delete, 06.12.2026; before, the button did nothing while the
// plan was on, and the page's own lines for a plan that was off left a trip still going as a route of yours): the trip ends where she is
// and nothing of it is left as your own route, so the next plan is not held by it («Venter: du har tatt over båten»).
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, {plan3New} = K;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.port = null; b.tow = null; S.shelter = null; b.anch = null;
  K.set('anchorSpot', () => ({ok:false, why:'deep'}));   // (no map in the unit tests: too deep to anchor, so she lies still)
  const del = typeof K.plan2Delete === 'function' ? K.plan2Delete : (o => { S.ops = null; if (S.plan && S.plan.ops) S.plan.ops = false; return false; });   // (the page's own lines before 06.12.2026)
  // 1. under way on the plan's trip, two jig places and the plant still ahead
  let o = plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); o.on = true; o.home = 'senjahopen'; o.run = {day:null, i:1, trip:{from:1, to:4}, wait:null}; S.ops = o;
  b.status = 'sailing'; b.v = 7; S.plan = {ops:true, opsK:'fish', wps:[{x:500, y:300, fish:12, jc:1}, {x:501, y:300, fish:12, jc:2}, {x:502, y:301, port:'senjahopen', fish:0}], idx:0, speed:7, p2:{from:1, to:4}};
  const cut = del(o);
  t.eq([cut, S.ops, S.plan, b.status, b.v], [true, null, null, 'idle', 0], 'slettet på planens tur: planen er borte, turen også, og båten ligger stille');
  t.ok(!K.drTook(), 'ingenting av turen står igjen som «din egen rute», så en ny plan holdes ikke');
  // 2. jigging at the plan's place: the jigging ends too
  o = plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); o.on = true; o.run = {day:null, i:1, trip:{from:1, to:4}, wait:null}; S.ops = o;
  b.status = 'fishing'; b.fishUntil = S.t + 600; S.plan = {ops:true, opsK:'fish', wps:[{x:500, y:300, fish:12, jc:1}, {x:502, y:301, port:'senjahopen', fish:0}], idx:1, speed:7, p2:{from:1, to:4}};
  del(o);
  t.eq([S.ops, S.plan, b.status, b.fishUntil], [null, null, 'idle', null], 'slettet mens planen jukser: juksingen slutter');
  // 3. at the quay, no trip: only the plan goes
  o = plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); o.on = true; S.ops = o; b.status = 'port'; b.port = 'senjahopen'; S.plan = null;
  t.eq([del(o), S.ops, b.status, b.port], [false, null, 'port', 'senjahopen'], 'slettet ved kai: bare planen blir borte');
}
