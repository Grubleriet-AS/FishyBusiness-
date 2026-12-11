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
  delete hooks.onPlanEv;
}
