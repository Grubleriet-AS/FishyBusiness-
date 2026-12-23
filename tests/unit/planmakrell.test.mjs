// A plan with the mackerel harp when the open group's 10 t are taken (tilbakemelding #1644): it went on with the harp at the mackerel, and
// all of it was confiscated. It fishes the mark hooks then, as it does without the owner aboard (#340), searches the ring again before it
// jigs, and the search leaves the mackerel out. The sea is stubbed (80 m of open water), as in plan3ring.
export default function (t){
  const K = t.K, {newState, plan3RingKm, plan3New, plan3Spots, plan3Derive, plan3Search, plan3SokNeed, plan3JigWatch, plan3Take, plan3Tackle, plan2State, quotaState} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.gear = true;
  K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0);
  S.lic = {id:'t'}; S.me = S.cur; const lim = K.get('MAKQ').open, H = S.t / 60, C = {x:500, y:300}, r = plan3RingKm('juksa');
  const o = plan3New(C, 'juksa', {tackle:'makrell'}); t.eq(plan3Derive(o, plan3Spots(o)), null, 'harpeplanen lages'); S.ops = o; S.target = 'makrell'; S.plan = null; b.status = 'port';
  // the mackerel stands east in the ring, the saithe west
  const den = (sp, p) => sp === 'makrell' ? (p.x > C.x ? 100 : 0) : sp === 'sei' ? (p.x < C.x ? 1 : 0) : 0, ids = o.places.map(q => q.id);
  const go = () => plan3Search(o, ids, H, {den, tier:'chirp', erf:5, seed:7}).map(g => !g.at ? 0 : g.at.x > C.x ? 'makrell' : 'sei');
  const q = quotaState(); q.makrell = lim - 3000;
  t.eq([plan3Tackle(o), go().join()], ['makrell', ids.map(() => 'makrell').join()], 'kvote igjen: harpa, der makrellen står');
  plan3JigWatch(o); t.eq([S.target, plan3SokNeed(o, plan2State(o)).length], ['makrell', 0], 'og plassene står');
  // what is in the hold counts with what is landed
  S.hold = [{sp:'makrell', kg:3000, t:S.t, q:1, fresh:100}]; t.eq(plan3Tackle(o), 'mark', 'resten av kvoten ligger i lasten: markkroker'); S.hold = [];
  // the quota taken
  q.makrell = lim;
  t.eq(plan3Tackle(o), 'mark', 'makrellkvoten er tatt: markkroker, ikke makrell som inndras');
  t.ok(!plan3Take(o, H).makrell && plan3Take(o, H).sei > 0, 'søket ser etter annen fisk enn makrellen');
  plan3JigWatch(o); t.eq([S.target, plan3SokNeed(o, plan2State(o)).join()], ['mix', ids.join()], 'båten rigges om, og ringen søkes på nytt før neste juksing');
  t.eq(go().join(), ids.map(() => 'sei').join(), 'søket velger bort plassene med makrell');
  plan3JigWatch(o); t.eq(plan3SokNeed(o, plan2State(o)).length, 0, 'og det søkes bare én gang');
  // the plans with other tackle search as before, with the quota taken, you ashore or a boat of 13 m and over: only the harp plan's change to the
  // mark hooks leaves the mackerel out
  const oth = () => ['mark', 'hoyt', 'kveite'].map(k => plan3Take({v:K.get('DRV3'), rig:'juksa', tackle:k}, H).makrell || 0), full = oth(), B = K.get('BOAT'), len = B.len;
  S.me = 'ikke-' + S.cur; const ashore = oth(); S.me = S.cur; B.len = 15; const big = oth(); B.len = len;
  // a new quota year: the harp again
  q.makrell = 0; const free = oth(); t.ok(free.every(v => v > 0), 'markkroker, høyt i sjøen og kveitepilk med kvote igjen: makrellen teller', free);
  t.eq(full, free, 'de samme med full kvote: søket er som før'); t.eq(ashore, free, 'og med deg i land'); t.eq(big, free, 'og på en båt på 15 m');
  // with quota left a harp plan is as before (the control of #953): the tackle is the departure's to put back (plan2Go, plan3Target), no place
  // is marked for a new search, and the search weighs the mackerel with the mark hooks when you are ashore
  const idle = () => { plan3JigWatch(o); return [S.target, o.places.some(x => x.move), plan3SokNeed(o, plan2State(o)).length]; };
  S.target = 'mix'; t.eq([idle(), plan3Tackle(o)], [['mix', false, 0], 'makrell'], 'ny kvote: harpa igjen fra avgangen, uten nytt søk'); for (const x of o.places) x.move = false;
  S.target = 'hoyt'; t.eq([idle(), plan3Tackle(o)], [['hoyt', false, 0], 'makrell'], 'ledig kvote, du bytter utstyr for hånd: plassene står'); for (const x of o.places) x.move = false;
  S.target = 'makrell'; S.me = 'ikke-' + S.cur; t.eq([idle(), plan3Tackle(o)], [['makrell', false, 0], 'mark'], 'ledig kvote, du går i land: plassene står'); for (const x of o.places) x.move = false;
  t.near(plan3Take(o, H).makrell || 0, 0.15, 1e-9, 'og søket teller makrellen med markkrokenes 0,15');
  S.target = 'mix'; S.me = S.cur; t.eq([idle(), plan3Tackle(o)], [['mix', false, 0], 'makrell'], 'ledig kvote, du går om bord igjen: plassene står');
}
