// A hook change or a line repair can be ordered only once while it waits or runs (tilbakemelding #1115): the hooks to change were
// counted from the line alone (core/10b-gearcare.js hooksNeed), and the line only gets its new hooks when the job is done, so the same
// change could be ordered again and again (and the crew's own upkeep queued it once an hour beside a job on pause), each job taking its
// hooks from the store. Now the hooks already in the queue for that line are counted off, and a line already in the queue for repair is
// not queued a second time.
export default function (t){
  const K = t.K, {LINE_KINDS} = K;
  const had = globalThis.fmt; globalThis.fmt = n => String(n);   // (the log line's number format is the UI's)
  const S = K.newState(); K.set('S', S); K.set('teamEff', () => 1);   // (the sea state at the boat needs the map, which the unit tests do not load)
  const b = S.boat; b.status = 'port'; S.cash = 1e7; S.jobs = []; S.settings.careAuto = false;
  S.crew = [Object.assign(K.genCrew(), {bi:false, off:false})];
  const pg = S.pgear; K.careInit(pg); const L = pg.lines.hyse; L.n = 4; L.baited = 0; L.miss = 0.05; L.bent = 0.05; pg.hooks = 1000;
  const need = Math.round(0.1 * 4 * LINE_KINDS.hyse.hooks);

  // the hook change: once, and then the button and the order have nothing more to do
  t.eq(K.hooksJob('hyse', false), null, 'bytte av kroker bestilles første gang');
  t.eq(pg.hooks, 1000 - need, `jobben tar ${need} kroker fra lageret`);
  t.eq(K.hooksNeed('hyse'), 0, 'krokene som alt står i køen, telles ikke som kroker som må byttes');
  t.ok(K.careQuote('hooks', 'hyse', false) === null, 'ingen knapp for å bytte de samme krokene en gang til');
  t.ok(!!K.hooksJob('hyse', false), 'en ny bestilling avvises');
  t.eq(S.jobs.filter(j => j.kind === 'hk').length, 1, 'bare én krokjobb i køen');
  t.eq(pg.hooks, 1000 - need, 'og ingen flere kroker tatt');
  // a job on pause does not let the crew's own upkeep queue the change again (careTick)
  S.jobs[0].hold = true; S.settings.careAuto = true; S.t += 60; K.careTick(); S.settings.careAuto = false;
  t.eq(S.jobs.filter(j => j.kind === 'hk').length, 1, 'mannskapets eget vedlikehold legger ikke inn en ny krokjobb ved siden av en på pause');
  // (and without the job in the queue the same upkeep does queue it: the check above is not passed by a careTick that never got there)
  K.careJobCancel(S.jobs[0]); S.jobs = []; S.settings.careAuto = true; S.t += 60; K.careTick(); S.settings.careAuto = false;
  t.ok(S.jobs.length === 1 && S.jobs[0].kind === 'hk' && pg.hooks === 1000 - need, 'uten jobben i køen legger vedlikeholdet den inn selv');
  // the job done: the hooks are in order
  const j = S.jobs[0]; S.jobs = []; K.careJobDone(j);
  t.ok(L.miss < 0.001 && L.bent < 0.001, 'når jobben er ferdig, er krokene byttet');

  // the line repair: once
  L.cond = 0.5; L.max = 1;
  t.eq(K.lineFix('hyse', false), null, 'reparasjon av lina bestilles første gang');
  t.ok(K.careQuote('line', 'hyse', false) === null, 'ingen knapp for å reparere den samme lina en gang til');
  t.ok(!!K.lineFix('hyse', false), 'en ny bestilling av reparasjonen avvises');
  t.eq(S.jobs.filter(j => j.kind === 'lr').length, 1, 'bare én reparasjon av lina i køen');
  if (had === undefined) delete globalThis.fmt; else globalThis.fmt = had;
}
