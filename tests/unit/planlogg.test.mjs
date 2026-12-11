// The plan's own log (#539): 9 of 22 player reports on the plan said it stopped or stood still without them seeing why, and the save kept
// only the last stop. plan2Note (core/06h-plan2-engine.js) keeps the last P2LOG.max stops, spoken waits, takeovers, failed acts, Start,
// Pause, «Gi tilbake» and silent states; plan2Tick counts the day's minutes by state and sends plan_day when the date turns.
export default function (t){
  const K = t.K, {newState, plan3New, plan2Stop, plan2Wait, plan2Start, plan2Pause, plan2Resume, plan2Step, plan2Brief, P2LOG, hooks} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat;
  const ev = []; hooks.onPlanEv = (k, d) => ev.push([k, d]);
  const fresh = () => { const o = plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); S.ops = o; o.on = true; return o; };

  // a stop and a spoken wait are logged and sent; the same wait again, or a quiet one, is not
  let o = fresh();
  plan2Wait(o, 'wx', 'Venter på været.', 'Waits for the weather.', S.t / 60 + 2);
  plan2Wait(o, 'wx', 'Venter på været.', 'Waits for the weather.', S.t / 60 + 3);
  plan2Wait(o, 'dep', 'Venter på avgang.', 'Waits to leave.', S.t / 60 + 1);
  plan2Stop(o, 'check', 'Feltet er stengt.', 'The field is closed.');
  t.eq((o.log || []).map(e => e.kind + ':' + e.k).join(','), 'wait:wx,stop:check', 'en venting planen sier fra om og et stopp står i loggen, ikke samme venting to ganger eller en stille venting');
  t.ok(o.log[1].no === 'Feltet er stengt.' && o.log[1].t === Math.round(S.t) && o.log[1].e != null && 'hs' in o.log[1] && 'x' in o.log[1], 'oppføringen har grunnen, tida, energien, sjøen og stedet');
  t.eq(ev.map(x => x[0]).join(','), 'plan_wait,plan_stop', 'og de sendes som plan_wait og plan_stop');
  t.ok(ev.every(x => JSON.stringify(x[1]).length < 4000), 'hver hendelse er under 4 kB');

  // Start, Pause and «Gi tilbake» are logged; the log keeps the last max
  o = fresh(); plan2Start(o); plan2Pause(o); plan2Start(o); plan2Resume(o);
  t.eq(o.log.map(e => e.kind).join(','), 'start,pause,start,resume', 'Start, Pause og «Gi tilbake» står i loggen');
  for (let i = 0; i < P2LOG.max + 5; i++) plan2Stop(o, 'k' + i, 'x', 'x');
  t.eq(o.log.length, P2LOG.max, 'loggen holder de siste ' + P2LOG.max);
  t.eq(o.log[o.log.length - 1].k, 'k' + (P2LOG.max + 4), 'og den nyeste står sist');

  // a route of your own while the plan is on: a takeover, once
  o = fresh(); b.status = 'idle'; S.plan = {wps:[], idx:0}; ev.length = 0;
  plan2Step(S.t / 60); S.t += 1; plan2Step(S.t / 60);
  t.eq(o.log.filter(e => e.kind === 'held').length, 1, 'en egen rute mens planen er på gir én oppføring «held»');
  t.eq(o.log[o.log.length - 1].k, 'route', 'med hva som tok over (ruta)');
  S.plan = null;

  // a silent state: out of fuel at sea, three hours, one stall with the reason, and the minutes counted
  o = fresh(); b.status = 'adrift'; ev.length = 0;
  const n = P2LOG.stallH * 60 + 5;
  for (let i = 0; i < n; i++){ plan2Step(S.t / 60); S.t += 1; }
  const st = o.log.filter(e => e.kind === 'stall');
  t.eq(st.length, 1, 'en plan som står stille i ' + P2LOG.stallH + ' timer, får én oppføring «stall»');
  t.ok(st[0] && st[0].k === 'g:st:adrift' && /drivstoff/.test(st[0].no), 'med grunnen: tom for drivstoff (' + (st[0] && st[0].no) + ')');
  const mins = Object.entries(o.dag ? o.dag.m : {}).concat(ev.filter(x => x[0] === 'plan_day').flatMap(x => Object.entries(x[1].min)));
  t.eq(mins.filter(([k]) => k === 'g:st:adrift').reduce((a, [, v]) => a + v, 0), n, 'minuttene i den stille tilstanden telles');
  b.status = 'idle';

  // the day's minutes go out once when the date turns
  o = fresh(); ev.length = 0; o.dag = {d:'2000-01-01', m:{sea:600, 'w:wx':120}};
  b.status = 'adrift'; plan2Step(S.t / 60); b.status = 'idle';
  const day = ev.filter(x => x[0] === 'plan_day');
  t.eq(day.length, 1, 'plan_day sendes én gang når datoen skifter');
  t.ok(day[0] && day[0][1].d === '2000-01-01' && day[0][1].n === 720 && day[0][1].min.sea === 600, 'med dagens minutter per tilstand');
  t.ok(o.dag && o.dag.d !== '2000-01-01', 'og den nye dagen telles fra null');

  // for the feedback: small, codes only
  o = fresh(); for (let i = 0; i < P2LOG.max; i++) plan2Stop(o, 'check', 'en lang tekst om hvorfor planen stoppet her og nå '.repeat(4), 'x');
  const B = plan2Brief(o), J = JSON.stringify(B);
  t.ok(J.length < 600, 'kortversjonen til tilbakemeldingen er liten (' + J.length + ' tegn)');
  t.ok(B.log.length === P2LOG.brief && !/lang tekst/.test(J), 'med de siste kodene og ingen tekster');
  t.ok(plan2Brief(null) === null, 'ingen plan: ingenting');

  // (the independent check, 11.12.2026) the log goes with the save, and a set or haul the boat could not do is logged
  o = fresh(); plan2Stop(o, 'check', 'x', 'x'); const o2 = JSON.parse(JSON.stringify(o));
  t.ok(o2.log && o2.log.length === 1 && o2.log[0].k === 'check', 'loggen kommer med gjennom lagringen (JSON)');
  o = fresh(); o.run = {day:null, i:0, trip:null, wait:null}; K.get('plan2ActWhy')({act:{only:'set'}}, ['Ingen blåse om bord.', 'No buoy aboard.']);
  t.eq(o.log && o.log.map(e => e.kind + ':' + e.k).join(','), 'fail:set', 'det båten ikke fikk satt, står i loggen som «fail»');

  // a plan stopped in a silent state and started again later in the same state: the hours it was off do not count
  o = fresh(); b.status = 'adrift'; ev.length = 0;
  for (let i = 0; i < 30; i++){ plan2Step(S.t / 60); S.t += 1; }
  plan2Stop(o, 'check', 'x', 'x'); S.t += 5 * 60; plan2Start(o); plan2Step(S.t / 60); S.t += 1;
  t.eq(o.log.filter(e => e.kind === 'stall').length, 0, 'en plan startet igjen i samme stille tilstand får ikke «stall» for timene den var av');
  b.status = 'idle';

  // a plan deleted mid-day sends its day, and plan_day stays under 4 kB with every state
  o = fresh(); ev.length = 0; o.dag = {d:'2000-01-02', m:{sea:60}};
  K.get('plan2Delete')(o);
  t.eq(ev.filter(x => x[0] === 'plan_day').length, 1, 'en plan som slettes, sender døgnet den har talt');
  const big = {}; for (const s of ['held', 'hove', 'mob', 'sea', 'land', 'act', 'w:wx', 'w:dep', 'w:rest', 'w:energy', 'w:idle', 'w:make', 'w:route', 'g:shelter', 'g:landing', 'g:shift', 'g:busy', 'g:st:adrift', 'g:st:engine', 'g:st:aground', 'g:st:fishing', 'g:st:sailing', 'g:st:unmooring', 'g:st:ptow']) big[s] = 1440;
  o = fresh(); ev.length = 0; o.dag = {d:'2000-01-03', m:big}; K.get('plan2DayEv')(o, o.dag);
  t.ok(ev.length === 1 && JSON.stringify(ev[0][1]).length < 4000, 'plan_day med alle tilstandene er under 4 kB (' + (ev[0] ? JSON.stringify(ev[0][1]).length : '–') + ')');

  // a make that fails after its await, for another boat in the fleet: the stop and its log are hers, not the boat you follow
  K.ensureFleet(); const v1 = K.curVessel(), vB = K.newVesselObj('sjark', b.port || K.PORTS[0].id); S.fleet.push(vB);
  const oB = K.withVessel(vB, () => { const S2 = K.get('S'); S2.boat.status = 'idle'; S2.boat.pos = {x:b.pos.x + 7, y:b.pos.y + 3}; const q = plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); q.on = true; S2.ops = q; return q; });
  const cb = K.withVessel(vB, () => K.get('plan2MakeFail')(oB, K.get('S').cur));
  b.status = 'port'; cb('Fant ingen vei til feltet.');
  const eB = oB.log && oB.log[oB.log.length - 1];
  t.ok(eB && eB.kind === 'stop' && eB.st === 'idle' && Math.abs(eB.x - vB.boat.pos.x) < 0.11, 'en laging som feiler etter ventingen, logges på den båten planen hører til (' + JSON.stringify(eB && [eB.st, eB.x]) + ')');
  t.ok(!oB.on && K.curVessel() === v1, 'planen hennes stoppes, og båten du følger er fortsatt bundet');
  S.fleet = S.fleet.filter(v => v !== vB); b.status = 'idle';

  // the feedback's meta under the server's limit: the plan's log goes first, then the plan
  const fit = K.get('plan2MetaFit'), pl = {on:true, log:[[1, 'stop', 'check']]};
  const M1 = fit({a:'x', plan:pl}, 3800); t.ok(M1.plan && M1.plan.log.length === 1, 'liten meta: planen og loggen står');
  const M2 = fit({a:'x'.repeat(3700), plan:{...pl, log:Array(20).fill([1, 'stop', 'check'])}}, 3800); t.ok(M2.plan && M2.plan.log.length === 0, 'for stor: loggen tas bort først');
  const M3 = fit({a:'x'.repeat(3790), plan:pl}, 3800); t.ok(!('plan' in M3) && M3.a.length === 3790, 'fortsatt for stor: planen tas bort, resten står');

  // the page's time of an entry, from the game's clock
  const when = K.get('plan2LogWhen'), n0 = 30 * 24 * 60, now = n0 + Math.round((10 - K.driftHod(n0 / 60)) * 60);   // (10:00 by the game's clock)
  t.eq(when(now - 60, now)[0], 'i dag 09:00', 'samme døgn: «i dag»');
  t.eq(when(now - 12 * 60, now)[1], 'yesterday 22:00', 'døgnet før: «i går»');
  t.ok(/^\d+\.\d+\. 10:00$/.test(when(now - 3 * 24 * 60, now)[0]), 'eldre: dato og klokkeslett (' + when(now - 3 * 24 * 60, now)[0] + ')');
  delete hooks.onPlanEv;
}
