// The bare tubs in a save must read the same in this code and in the code before it (#851): after an upgrade, and after a
// rollback by the emergency brake. The code before is modelled below, copied from main's 10-gear.js and 10b-gearcare.js.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S);
  S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; S.crew = []; S.energy = 100;
  globalThis.fmt = globalThis.fmt || String; globalThis.kr = globalThis.kr || String; globalThis.hm = globalThis.hm || String;
  K.set('hsWork', () => 0);
  const b = S.boat; b.type = 'sjark'; K.applyVessel(); S.equip.linehaler = true;
  const kg = K.get('LINE_KINDS').hyse.baitKg;
  const fresh = bare => {
    const p = K.portById('finnsnes'); b.status = 'port'; b.port = p.id; b.pos = {...p.p}; b.berth = 'main';
    S.jobs = []; S.sets = []; S.hold = [];
    const pg = S.pgear = K.newPGear(); pg.bait = {sild:100}; Object.assign(pg.lines.hyse, {n:8, baited:0, bare});
  };
  const L = () => S.pgear.lines.hyse;
  const egnJob = p => S.jobs.filter(j => j.kind === 'egn')[p];
  const take = p => { const j = egnJob(p); S.jobs.splice(S.jobs.indexOf(j), 1); return j; };
  const shoreOff = j => { const sh = S.pgear.shore, i = sh.findIndex(x => x.kind === 'egnself' && x.n === j.n); if (i >= 0) sh.splice(i, 1); };
  // the code before #851: a crew job takes the tubs off L.n and never touches L.bare; the bare kept are min(L.bare, unbaited)
  const OLD = {
    egn: n => { L().n -= n; S.pgear.bait.sild -= n * kg; S.jobs.push({kind:'egn', lk:'hyse', n, h:1, bait:'sild'}); S.pgear.shore.push({kind:'egnself', lk:'hyse', n, bait:'sild'}); },
    haul: n => K.careBack({kind:'line', lk:'hyse'}, n),
    set: n => { L().n -= n; L().baited -= n; },
    buy: n => { L().n += n; },
    done: p => { const j = take(p); shoreOff(j); L().n += j.n; L().baited += j.n; },
    cancel: p => { const j = take(p); shoreOff(j); L().n += j.n; S.pgear.bait.sild += j.n * kg; },
    deck: () => Math.min(L().bare || 0, L().n - L().baited),
  };
  const NEW = {
    egn: n => t.ok(!K.egnSelf('hyse', n, 'sild'), 'egning av ' + n + ' godtatt'),
    haul: n => K.gearBack({kind:'line', lk:'hyse'}, n),
    set: OLD.set,
    buy: n => t.ok(!K.buyGear('stamp', 'hyse', n), 'kjøp av ' + n),
    done: p => K.gearJob(take(p)),
    cancel: p => K.gearJobCancel(take(p)),
    deck: () => K.egnDeckBare(L()),
  };
  const reload = () => { S.jobs = JSON.parse(JSON.stringify(S.jobs)); S.pgear = JSON.parse(JSON.stringify(S.pgear)); };
  // ops before the save in code A, after it in code B
  const run = (bare, before, after, A, B) => {
    fresh(bare);
    for (const [op, x] of before) A[op](x);
    reload();
    for (const [op, x] of after) B[op](x);
    return [L().n, L().baited, B.deck(), S.pgear.bait.sild];
  };
  const cases = [
    // [name, bare at start, ops before the save, ops after, what the player chose: n, baited, bare on deck, sild]
    ['egn 4 av 8 bare, trekk 4, avbryt', 8, [['egn',4]], [['haul',4],['cancel',0]], [12,0,8,100]],
    ['to jobber med 5 bare, begge avbrutt', 5, [['egn',4],['egn',4]], [['cancel',1],['cancel',0]], [8,0,5,100]],
    ['to jobber med 5 bare, første fullført, andre avbrutt', 5, [['egn',4],['egn',4]], [['done',0],['cancel',0]], [8,4,4,80]],
    ['kjøp under egningen, så avbrudd', 8, [['egn',4],['buy',4]], [['cancel',0]], [12,0,8,100]],
    ['trekk og kjøp etter lagring, så avbrudd', 6, [['egn',4]], [['haul',4],['buy',2],['cancel',0]], [14,0,6,100]],
  ];
  for (const [name, bare, before, after, want] of cases){
    t.eq(run(bare, before, after, NEW, OLD), want, 'tilbakerulling: ' + name);
    t.eq(run(bare, before, after, OLD, NEW), want, 'oppgradering: ' + name);
    t.eq(run(bare, before, after, NEW, NEW), want, 'samme kode: ' + name);
  }
  // A save written here is one the code before could have written itself: the rest then goes exactly as the old game does,
  // also a job finished there, whose tubs the old code still counts as bare at the next haul (as it does today).
  const seqs = [
    [8, [['egn',4]], [['done',0],['set',4],['haul',4]]],
    [5, [['egn',4],['egn',4]], [['done',1],['haul',4],['cancel',0]]],
    [8, [['egn',4],['haul',4],['buy',4],['egn',2]], [['cancel',1],['done',0]]],
  ];
  for (const [bare, before, after] of seqs)
    t.eq(run(bare, before, after, NEW, OLD), run(bare, before, after, OLD, OLD), 'den gamle koden leser lagringen som sin egen: ' + JSON.stringify(before));
  // Jobs done in the same minute are all taken off the queue before the first is finished (05-vessels.js): the tubs the
  // others kept bare must not be dropped meanwhile. Found by Codex and the control on e9cacb81e.
  const same = (lk, bare, n, baited, ops, order, reloadFirst) => {
    fresh(0); const X = S.pgear.lines[lk]; Object.assign(X, {n, baited, bare, bt:{sild:baited}});
    for (const [op, k] of ops) t.ok(!(op === 'egn' ? K.egnSelf(lk, k, 'sild') : K.stripSelf(lk, 'sild', k)), op + ' ' + k + ' godtatt');
    if (reloadFirst) reload();
    const Y = S.pgear.lines[lk], done = order.map(i => S.jobs[i]); S.jobs = S.jobs.filter(j => !done.includes(j)); done.forEach(j => K.gearJob(j));
    return [Y.n, Y.baited, K.egnDeckBare(Y), K.egnFreeAuto(Y)];
  };
  for (const lk of ['hyse', 'bank']) for (const rl of [false, true]){
    const nm = ' (' + lk + (rl ? ', etter lagring' : '') + ')';
    t.eq(same(lk, 12, 12, 0, [['egn',1],['egn',1]], [0,1], rl), [12,2,10,0], 'to egnejobber ferdige i samme minutt holder ti bare' + nm);
    t.eq(same(lk, 12, 12, 0, [['egn',1],['egn',1]], [1,0], rl), [12,2,10,0], 'samme, i motsatt rekkefølge' + nm);
    t.eq(same(lk, 12, 12, 0, [['egn',1],['egn',2],['egn',3]], [0,1,2], rl), [12,6,6,0], 'tre egnejobber i samme minutt' + nm);
    t.eq(same(lk, 5, 8, 0, [['egn',4],['egn',4]], [0,1], rl), [8,8,0,0], 'tre frie og fem bare, begge ferdige i samme minutt' + nm);
    t.eq(same(lk, 8, 12, 4, [['egn',2],['strip',2]], [0,1], rl), [12,4,8,0], 'egning og rensing ferdige i samme minutt' + nm);
    t.eq(same(lk, 8, 12, 4, [['egn',2],['strip',2]], [1,0], rl), [12,4,8,0], 'rensing og egning ferdige i samme minutt' + nm);
    t.eq(same(lk, 6, 12, 4, [['strip',2],['egn',3],['egn',3]], [1,0], rl), [9,5,4,0], 'egning og rensing ferdige mens en egnejobb står igjen' + nm);
  }
  // a strip that goes straight on to baiting (then), done in the same minute as a baiting job of the same size
  for (const order of [[1,0],[0,1]]){
    fresh(0); Object.assign(L(), {n:12, baited:4, bare:6, bt:{sild:4}});
    t.ok(!K.egnSelf('hyse', 4, 'sild') && !K.stripSelf('hyse', 'sild', 4, 'sild'), 'egning av fire og rensing av fire som egnes på nytt');
    const done = order.map(i => S.jobs[i]); S.jobs = S.jobs.filter(j => !done.includes(j)); done.forEach(j => K.gearJob(j));
    t.eq([L().n, L().baited, K.egnDeckBare(L()), K.egnFreeAuto(L()), S.jobs.map(j => j.returnBare)], [8,4,4,0,[0]], 'rensing med ny egning i samme minutt som en egnejobb, rekkefølge ' + order);
  }
  // an older save, two jobs with no mark of their own done in the same minute
  fresh(12); L().n = 10; S.jobs = [1, 1].map(n => ({kind:'egn', lk:'hyse', n, h:1, bait:'sild'})); S.pgear.shore = [1, 1].map(n => ({kind:'egnself', lk:'hyse', n, bait:'sild'}));
  { const done = S.jobs; S.jobs = []; done.forEach(j => K.gearJob(j)); }
  t.eq([L().n, L().baited, K.egnDeckBare(L()), K.egnFreeAuto(L())], [12,2,10,0], 'eldre lagring: to jobber ferdige i samme minutt');
  // one of two jobs done here, the other called off after a rollback: the old code takes the first entry that fits
  fresh(5); NEW.egn(4); NEW.egn(4); NEW.done(0); reload(); OLD.cancel(0);
  t.eq([L().n, L().baited, OLD.deck()], [8,4,4], 'en ferdig her, den andre avbrutt etter tilbakerulling');
  // Codex' finding on 31c3c0095: after a rollback the old code calls the second job off and takes the first entry that fits;
  // back in this code the first job is done at once, before anything has read the line. The job's own count must decide.
  for (const read of [false, true]){
    fresh(5); NEW.egn(4); NEW.egn(4); reload(); OLD.cancel(1); reload();
    if (read) K.egnFreeAuto(L());
    NEW.done(0);
    t.eq([L().n, L().baited, K.egnDeckBare(L()), K.egnFreeAuto(L())], [8,4,4,0], 'tilbakerulling, andre jobb avbrutt der, første ferdig her' + (read ? ' (lina lest først)' : ' (uten lesing først)'));
  }
  // and the same with the two done in the same minute after the old code has been at the save
  fresh(8); NEW.egn(1); NEW.egn(2); reload(); OLD.haul(4); reload();
  { const done = S.jobs; S.jobs = []; done.forEach(j => K.gearJob(j)); }
  t.eq([L().n, L().baited, K.egnDeckBare(L()), K.egnFreeAuto(L())], [12,3,5,4], 'etter tilbakerulling og tilbake: to jobber ferdige i samme minutt');
  // Reading the line changes nothing in the save, also with older jobs and an excess nothing accounts for (Codex on 04e877b55).
  for (const [bare, n, jobs] of [[5, 0, [4, 4]], [12, 2, [1, 2]], [8, 8, []], [3, 4, [4]]]){
    fresh(bare); L().n = n;
    S.jobs = jobs.map(k => ({kind:'egn', lk:'hyse', n:k, h:1, bait:'sild'})); S.pgear.shore = jobs.map(k => ({kind:'egnself', lk:'hyse', n:k, bait:'sild'}));
    const snap = () => JSON.stringify([S.jobs, S.pgear]), was = snap();
    K.egnFreeAuto(L()); K.egnDeckBare(L()); K.egnFreeAuto(S.pgear.lines.bank);
    t.eq(snap(), was, 'lesing endrer ikke lagringen: ' + JSON.stringify([bare, n, jobs]));
  }
  // a full queue turns the baiting down and settles nothing on the older jobs
  fresh(5); L().n = 4; S.jobs = [{kind:'egn', lk:'hyse', n:4, h:1, bait:'sild'}].concat(Array.from({length:5}, () => ({kind:'egn', lk:'bank', n:1})));
  S.pgear.shore = [{kind:'egnself', lk:'hyse', n:4, bait:'sild'}];
  { const was = JSON.stringify([S.jobs, S.pgear]); t.ok(!!K.egnSelf('hyse', 2, 'sild') && JSON.stringify([S.jobs, S.pgear]) === was, 'full kø: avvist egning endrer ingenting, heller ikke på eldre jobber'); }
}
