// «Planen har stått i ro i 3 timer: båten venter på en vei i ly», day after day, with the boat at the quay and the plan «På» and «Klar»
// (a player by e-mail 18.–19.12.2026; in the usage data 41 of 406 plan players had that stall in nine days, 12 of them for whole days).
// S.shelter (06-services.js shelterReturn) says a way to shelter is being found, and the plan waits for it (plan2Guard). It is saved with
// the state, and the search lives only in the page that began it: a page closed while it ran came back with the flag on and nothing to
// take it away, and a search that answered after she was no longer lying idle left it on too. And the time away never waited for the
// search (playMinutes waits for drWaiting), so it played on for hours with her lying in the sea she was to leave.
// shelterBusy (06d-plan-felles.js) counts a search only while this page runs it, and not past SHELTER_MAX.
export default async function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, {plan3New} = K;
  const init = (K, S) => { S.lang = 'no'; S.tut = 0; S.boat.type = 'sjark'; K.applyVessel(); if (!S.fleet) S.fleet = []; };
  init(K, S);
  const sea = () => { const P = K.PORTS[0].p; b.status = 'idle'; b.port = null; b.v = 0; b.tow = null; b.gop = null; b.pos = {x:P.x + 0.6, y:P.y + 0.4}; S.plan = null; S.shelter = null; S.trail = []; };
  const mk = () => { const o = plan3New({x:b.pos.x, y:b.pos.y}, 'juksa', {tackle:'mark'}); o.on = true; o.held = null; o.hold = S.t / 60 + 5; S.ops = o; return o; };
  const turns = async n => { for (let i = 0; i < n; i++) await new Promise(r => setTimeout(r, 2)); };
  // the days' minutes in one state, kept and sent
  const mins = (o, ev, k) => Object.entries(o.dag ? o.dag.m : {}).concat(ev.filter(x => x[0] === 'plan_day').flatMap(x => Object.entries(x[1].min))).filter(x => x[0] === k).reduce((a, x) => a + x[1], 0);

  // 1. the search runs: the plan waits for it, as before, and so does the time away
  let open, gate = new Promise(r => { open = r; });
  K.set('leiaRoute', async (from, to) => { await gate; return {wps:[{x:(from.x + to.x) / 2, y:(from.y + to.y) / 2}, to]}; });
  sea(); mk(); K.shelterReturn(25, 0);
  t.ok(!!S.shelter && K.plan2Guard(b) === 'shelter', 'mens veien i ly letes opp, venter planen på den (som før)');
  t.ok(K.drWaiting() === true, 'og tida du var borte, venter på søket: båten blir ikke liggende ute resten av fraværet');

  // 2. the page is closed while the search runs. The save comes back in a new page (a second core), which runs no search; she is
  // brought to the quay and the plan started there, as the player did
  const save = JSON.parse(JSON.stringify({shelter:S.shelter, ops:S.ops}));
  const K2 = t.fresh(); K2.set('S', K2.newState()); const S2 = K2.get('S'), b2 = S2.boat; init(K2, S2);
  S2.shelter = save.shelter; S2.ops = save.ops; const o2 = S2.ops;
  b2.status = 'port'; b2.port = K2.PORTS[0].id; b2.pos = {x:K2.PORTS[0].p.x, y:K2.PORTS[0].p.y}; S2.plan = null; o2.held = null; o2.hold = S2.t / 60 + 10;
  const ev = []; K2.hooks.onPlanEv = (k, d) => ev.push([k, d]);
  t.ok(!!S2.shelter, '(lagringen har flagget fra søket som gikk da siden ble lukket)');
  t.ok(K2.drWaiting() === false, 'etter lasting venter ikke tida du var borte på et søk som ingen kjører');
  const n = K2.P2LOG.stallH * 60 + 5;
  for (let i = 0; i < n; i++){ K2.plan2Step(S2.t / 60); S2.t += 1; }
  t.eq(mins(o2, ev, 'g:shelter'), 0, 'etter lasting står planen ikke i «venter på en vei i ly»');
  t.ok(!(o2.log || []).some(e => e.kind === 'stall'), 'og loggen får ingen «Planen har stått i ro i 3 timer»');
  t.ok(S2.shelter == null, 'flagget fra lagringen er tatt bort');

  // 3. the search answers after she is no longer lying idle (towed in, or taken to the quay by you, while it ran): its answer is not
  // used, and its flag, which shelterReturn leaves, does not hold the plan past the limit
  const MAX = (() => { try { return K.get('SHELTER_MAX'); } catch (e){ return 20000; } })();   // (the name is the fix's: the checks below are red on what she does without it, not on the name)
  const real = Date.now; let now = real(); Date.now = () => now;
  try {
    b.status = 'port'; b.port = K.PORTS[0].id; open(); await turns(20);
    t.ok(!S.plan, '(svaret fra et søk etter at hun ligger ved kaia, brukes ikke)');
    now += MAX + 1;
    t.ok(K.plan2Guard(b) !== 'shelter', 'et søk som svarte for sent, holder ikke planen');
    t.ok(K.drWaiting() === false, 'og ikke tida du var borte');

    // 4. a search that has not answered at the limit lets the plan and the time away go; its answer is still hers if she lies idle
    // when it comes, as before
    gate = new Promise(r => { open = r; });
    sea(); mk(); K.shelterReturn(25, 0);
    t.ok(K.plan2Guard(b) === 'shelter', '(et nytt søk holder planen mens det går)');
    now += MAX + 1;
    t.ok(K.plan2Guard(b) !== 'shelter' && K.drWaiting() === false, 'et søk som ikke har svart på ' + Math.round(MAX / 1000) + ' s, slipper planen og tida du var borte');
    open(); await turns(20);
    t.ok(!S.shelter && !!S.plan && S.plan.returning && S.plan.ops === true, 'og svarer det seint mens hun fortsatt ligger stille, tar det henne i ly som planens tur (som før)');
  } finally { Date.now = real; }

  // 5. a search that gets to finish takes her to the quay as the plan's own trip, as before
  gate = Promise.resolve();
  sea(); mk(); K.shelterReturn(25, 0); await turns(20);
  t.ok(!S.shelter && !!S.plan && S.plan.returning && S.plan.ops === true && S.plan.wps.at(-1).port === K.PORTS[0].id, 'et søk som får gå ferdig, tar henne til nærmeste kai som planens tur (som før)');
  t.ok(K.drWaiting() === false, 'og da venter ingenting lenger');

  // 6. two boats of the fleet turn for the weather in the same minute (22.12.2026): each has her own search, and each goes to the quay.
  // Till then the last one's flag took the first one's place, and the first lay on in the sea with no route
  K.ensureFleet(); const v1 = K.curVessel(), v2 = JSON.parse(JSON.stringify(v1)); v2.id = 'v2'; S.fleet.push(v2);
  gate = new Promise(r => { open = r; });
  for (const v of [v1, v2]) K.onVessel(v, () => { sea(); S.ops = null; K.shelterReturn(25, 0); });
  t.ok([v1, v2].every(v => { let q; K.onVessel(v, () => { q = K.shelterBusy(); }); return q; }), 'to båter vender for været i samme minutt: begge venter på veien i ly');
  open(); await turns(40); K.storeVessel(K.curVessel());
  t.eq([v1, v2].map(v => v.plan && v.plan.returning && v.boat.status), ['sailing', 'sailing'], 'og begge går til kai');
  t.ok(K.drWaiting() === false && !S.shelter, 'og ingenting venter etterpå');
  // one of them answered too late (she was taken in tow): her flag goes with the answer, and does not hold the other
  gate = new Promise(r => { open = r; }); K.onVessel(v1, () => { sea(); K.shelterReturn(25, 0); S.boat.status = 'port'; S.boat.port = K.PORTS[0].id; });
  let q2; K.onVessel(v2, () => { S.plan = null; S.boat.status = 'idle'; q2 = K.shelterBusy(); }); t.ok(q2 === false, 'søket for den ene båten holder ikke planen til den andre');
  open(); await turns(40); t.ok(K.drWaiting() === false && !S.shelter, 'et svar som ikke brukes, tar flagget sitt med seg');
  S.fleet.length = 1; S.ops = null; S.plan = null; S.shelter = null;
}
