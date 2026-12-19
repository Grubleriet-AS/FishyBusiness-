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
}
