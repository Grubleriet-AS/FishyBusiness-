// The same four tubs must be left alone when planning the trip, buying bait and doing the work (#1419).
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S);
  S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; S.crew = []; S.energy = 100;
  const b = S.boat; b.type = 'sjark'; K.applyVessel(); S.plan = null; S.equip.linehaler = true;
  const fresh = (bare, bait, id = 'vangshamn') => {
    const home = K.portById(id), M = K.portById('botnhamn'); S.jobs = [];
    b.status = 'port'; b.port = home.id; b.pos = {...home.p}; S.sets = []; S.hold = [];
    const pg = S.pgear = K.newPGear(); pg.bait = bait; pg.baitPref = 'sild';
    Object.assign(pg.lines.hyse, {n:8, baited:0, bare});
    S.ops = K.plan2New({v:K.get('DRV3'), home:home.id, M:M.id, rig:'line', jig:false, dep:5, rhythm:'day',
      land:{mode:'near', port:null, when:'trip'}, places:[{id:'f1', k:'felt', x:home.p.x + 4, y:home.p.y, n:4, soak:4, lk:'hyse'}]});
    return K.plan2Ops();
  };
  const steps = o => K.planDay(o, S.t / 60, K.plan2State(o)).steps;
  let o = fresh(4, {sild:20, makrell:20});
  const day = steps(o);
  t.ok(!day.some(s => s.k === 'agn'), 'fire av åtte holdes bare, 20 kg sild holder uten tur til mottaket');
  t.eq(day.find(s => s.k === 'egning')?.n, 4, 'dagen setter av tid til fire stamper');
  K.set('hsWork', () => 0); globalThis.fmt = globalThis.fmt || String;
  globalThis.kr = globalThis.kr || String;
  globalThis.hm = globalThis.hm || String;
  K.plan2Egn(o, day.find(s => s.k === 'egning'));
  t.eq(S.pgear.lines.hyse.n, 4, 'de fire bare stampene ligger igjen');
  t.eq(S.pgear.lines.hyse.bare, 4, 'alle de gjenværende skal fortsatt være bare');
  t.eq(S.pgear.bait.makrell, 20, 'makrellen er urørt');
  o = fresh(8, {});
  t.ok(!steps(o).some(s => ['agn','egning'].includes(s.k)), 'alle holdes bare, ingen agntur eller egning');
  o = fresh(4, {sild:8, makrell:8});
  const stop = steps(o).find(s => s.k === 'agn');
  t.eq(stop?.kg, 12, 'planen mangler tolv kilo sild til fire stamper');
  const buy = K.get('buyGear'), orders = [];
  try {
    K.set('buyGear', (what, k, kg) => { orders.push([what, k, kg]); return ['test']; });
    K.plan2Bait(o, stop);
    t.eq(orders, [['bait','sild',12]], 'innkjøpet gjelder bare stampene som skal egnes');
    orders.length = 0;
    o = fresh(4, {sild:20, makrell:12});
    Object.assign(S.pgear.lines.bank, {n:6, baited:0, bare:2});
    const mix = steps(o);
    t.ok(!mix.some(s => s.k === 'agn'), 'fire bankstamper og fire hysestamper kan egnes med hvert sitt slag');
    t.eq(mix.find(s => s.k === 'egning')?.n, 8, 'begge linetypene trekker fra sine bare stamper');
    K.plan2Bait(o, stop);
    t.eq(orders, [], 'ny beregning ved mottaket kjøper ingenting når begge slag holder');
    S.pgear.bait = {sild:8, makrell:20};
    const topUp = steps(o).find(s => s.k === 'agn');
    t.eq(topUp?.kg, 4, '20 kg makrell til hyse og bare fire kg ekstra sild til bank');
    K.plan2Bait(o, topUp);
    t.eq(orders, [['bait','sild',4]], 'kjøper de fire som mangler');
    t.eq(S.pgear.bait, {sild:8, makrell:20}, 'planlegging og avvist kjøp forbruker ikke agn');
    orders.length = 0;
    o = fresh(0, {makrell:30}, 'husoy');
    const shed = steps(o);
    t.ok(!shed.some(s => s.k === 'agn') && shed.find(s => s.k === 'egning')?.where === 'egnebu', 'egnebua har eget agn, ingen ekstra agntur');
    o.run = {day:{steps:shed}};
    K.plan2Bait(o, stop);
    t.eq(orders, [], 'selv en eldre plan med agnstopp kjøper ikke til egnebua');
    orders.length = 0;
    K.plan2Egn(o, shed.find(s => s.k === 'egning'));
    t.ok(S.pgear.shore.some(j => j.kind === 'egn' && j.n === 8) && S.pgear.bait.makrell === 30, 'egnebua tar alle åtte uten å ta av agnet om bord');
    o = fresh(0, {}, 'husoy'); o.rhythm = 'multi'; o.days = 2;
    const away = steps(o);
    t.eq(away.find(s => s.k === 'agn')?.kg, 40, 'første natt borte trenger mannskapet eget agn');
    o.run = {day:{steps:away}};
    K.plan2Bait(o, away.find(s => s.k === 'agn'));
    t.eq(orders, [['bait','sild',40]], 'innkjøpet gjennomføres selv med egnebu hjemme');
  } finally { K.set('buyGear', buy); }
  // Count the actual tubs hauled today, including a partial set and a line already due on arrival.
  o = fresh(0, {}); o.places[0].n = 8;
  Object.assign(S.pgear.lines.hyse, {baited:8, bt:{sild:8}});
  const trip = steps(o);
  t.eq(trip.find(s => s.k === 'agn')?.kg, 40, 'åtte satt og trukket i dag trenger 40 kg til kvelden');
  t.eq(trip.find(s => s.k === 'egning')?.n, 8, 'dagens trekk telles én gang');
  // Return the eight unbaited, run the real purchase and job, then ask for the next day's set.
  const tubs = S.pgear.lines.hyse;
  tubs.n = tubs.baited = 0; tubs.bt = {};
  K.gearBack({kind:'line', lk:'hyse'}, 8);
  b.port = o.M; o.run = {day:{steps:trip}};
  const refill = trip.find(s => s.k === 'agn'); if (refill) K.plan2Bait(o, refill);
  t.eq(S.pgear.bait.sild, 40, 'mottaket selger nøyaktig 40 kg');
  b.port = o.home;
  K.plan2Egn(o, trip.find(s => s.k === 'egning'));
  if (S.jobs.length) K.gearJob(S.jobs.shift());
  t.ok(tubs.baited === 8 && S.pgear.bait.sild === 0 && steps(o).some(s => s.k === 'sett' && s.n === 8), 'etter kveldens egning setter neste tur alle åtte');
  o = fresh(0, {}); o.places[0].n = 8;
  Object.assign(S.pgear.lines.hyse, {n:3, baited:3, bt:{sild:3}});
  t.eq(steps(o).find(s => s.k === 'agn')?.kg, 15, 'bare tre satt av åtte ønsket');
  o.places[0].soak = 48;
  t.ok(!steps(o).some(s => s.k === 'agn' || s.k === 'egning'), 'line som står over natta trenger ikke agn i kveld');
  o = fresh(4, {}); o.places[0].lk = 'bank';
  for (const hours of [6, 0]){
    const st = K.plan2State(o);
    st.sets = [{fid:'f1', kind:'line', lk:'bank', n:3, tSet:S.t - hours * 60}];
    const d = K.planDay(o, S.t / 60, st).steps;
    t.eq(d.find(s => s.k === 'agn')?.kg, 29, 'fire frie hysestamper og tre bankstamper etter ' + hours + ' timer i sjøen');
    t.eq(d.find(s => s.k === 'egning')?.n, 7, 'alle sju egnes én gang');
  }
  o = fresh(0, {sild:20});
  const line = S.pgear.lines.hyse;
  Object.assign(line, {baited:8, bt:{sild:8}});
  t.ok(!K.stripSelf('hyse','sild',4), 'tar agnet av fire stamper');
  K.gearJob(S.jobs.shift());
  t.eq(line.bare, 4, 'de fire skal holdes bare');
  t.ok(!!K.egnSelf('hyse',4,'makrell') && line.bare === 4, 'avvist egning beholder valget');
  K.egnSelf('hyse',4,'sild'); K.gearJobCancel(S.jobs.shift());
  t.eq([line.bare, line.n, S.pgear.bait.sild], [4,8,20], 'avbrutt egning gir stampene og agnet tilbake');
  t.ok(!K.egnSelf('hyse',4,'sild'), 'spilleren egner de fire igjen');
  K.gearJob(S.jobs.shift());
  t.eq([line.baited, line.bare], [8,0], 'ingen skal lenger holdes bare');
  line.n = line.baited = 0; line.bt = {};
  K.gearBack({kind:'line', lk:'hyse'}, 8);
  t.eq(steps(o).find(s => s.k === 'egning')?.n, 8, 'planen egner hele lina etter neste trekk');
  o = fresh(6, {}, 'husoy');
  S.cash = 0;
  t.ok(!!K.egnOrder('hyse',4,'sild') && S.pgear.lines.hyse.bare === 6, 'avvist bestilling bevarer alle seks');
  S.cash = 1e6;
  t.ok(!K.egnOrder('hyse',4,'sild'), 'to frie og to av seks bare bestilles egnet');
  S.t = S.pgear.shore[0].ready; K.shoreTick();
  t.eq([S.pgear.lines.hyse.baited, S.pgear.lines.hyse.bare], [4,4], 'bare de fire uberørte er fortsatt reservert');
  o = fresh(4, {}); S.pgear.lines.hyse.n = 0;
  K.gearBack({kind:'line', lk:'hyse'}, 8);
  t.eq(steps(o).find(s => s.k === 'egning')?.n, 8, 'et gammelt merke uten stamper om bord smitter ikke over på trekket');
  // A job temporarily moves tubs off deck. Check the player's choice both during the job and after it ends.
  const start = (bare = 8, lk = 'hyse') => {
    fresh(0, {sild:100}, 'finnsnes');
    S.crew = []; b.berth = 'main';
    const L = S.pgear.lines[lk]; Object.assign(L, {n:8, baited:0, bare}); return L;
  };
  const stock = L => [L.n, L.baited, K.egnDeckBare(L), K.egnFreeAuto(L)];
  const haul = () => K.gearBack({kind:'line', lk:'hyse'}, 4);
  let L = start();
  b.status = 'idle'; b.port = null; S.crew = [Object.assign(K.genCrew(), {bi:false, off:false})];
  t.ok(K.seaWork() && !K.egnSelf('hyse',4,'sild'), 'mannskapet starter egning på sjøen');
  haul();
  t.eq(stock(L), [8,0,4,4], 'trekket gir fire frie mens jobben går');
  K.gearJobCancel(S.jobs.shift());
  t.eq(stock(L), [12,0,8,4], 'avbrudd etter trekk gir alle åtte bare tilbake');
  t.eq(S.pgear.bait.sild, 100, 'avbrudd gir agnet tilbake én gang');
  L = start();
  t.ok(!K.egnSelf('hyse',4,'sild') && !K.buyGear('stamp','hyse',4), 'kjøper fire nye stamper på Finnsnes mens fire egnes');
  t.eq(stock(L), [8,0,4,4], 'nye stamper er frie med en gang');
  K.gearJob(S.jobs.shift());
  t.eq(stock(L), [12,4,4,4], 'kjøpet holdes utenfor de fire bare etter fullført egning');
  L = start(5);
  t.ok(!K.egnSelf('hyse',4,'sild') && !K.egnSelf('hyse',4,'sild'), 'to like jobber bruker først tre frie, deretter fem bare');
  haul();
  K.gearJob(S.jobs.pop());
  K.gearJobCancel(S.jobs.shift());
  t.eq(stock(L), [12,4,1,7], 'siste jobb fullført først, den første gir én reservert stamp tilbake');
  L = start(5);
  K.egnSelf('hyse',4,'sild'); K.egnSelf('hyse',4,'sild');
  S.jobs = JSON.parse(JSON.stringify(S.jobs)); S.pgear = JSON.parse(JSON.stringify(S.pgear)); L = S.pgear.lines.hyse;
  haul();
  K.gearJobCancel(S.jobs.pop());
  K.gearJob(S.jobs.shift());
  t.eq(stock(L), [12,4,4,4], 'etter innlasting gir den siste jobben fire bare tilbake');
  L = start(8, 'bank');
  t.ok(!K.egnSelf('bank',3,'sild'), 'banklina har sin egen jobb');
  K.gearBack({kind:'line', lk:'bank'}, 2);
  K.gearJobCancel(S.jobs.shift());
  t.eq(stock(L), [10,0,8,2], 'banklina beholder valget ved avbrudd');
  L = start(); b.port = 'husoy';
  t.ok(!K.egnOrder('hyse',4,'sild'), 'egnebua tar fire bare');
  haul();
  t.eq(stock(L), [8,0,4,4], 'egnebua binder ikke nye trekk');
  S.t = S.pgear.shore[0].ready; K.shoreTick();
  t.eq(stock(L), [12,4,4,4], 'egnebua leverer uten å reservere det som kom inn senere');
  L = start();
  S.jobs = Array.from({length:6}, () => ({kind:'egn', lk:'bank', n:1}));
  t.ok(!!K.egnSelf('hyse',4,'sild') && L.bare === 8 && S.pgear.bait.sild === 100, 'full kø endrer verken agn eller bare stamper');
  // Older saves kept the reservation on the line, even for the four tubs off deck.
  for (const cancel of [true, false]){
    L = start(); L.n = 4;
    S.jobs = [{kind:'egn', lk:'hyse', bait:'sild', n:4}];
    S.pgear.shore = [{kind:'egnself', lk:'hyse', bait:'sild', n:4}];
    if (cancel){ haul(); K.gearJobCancel(S.jobs.shift()); }
    else { K.buyGear('stamp','hyse',4); K.gearJob(S.jobs.shift()); }
    t.eq(stock(L), cancel ? [12,0,8,4] : [12,4,4,4], 'eldre jobb uten eget merke ved ' + (cancel ? 'avbrudd' : 'kjøp'));
  }
  // Codex on 04e877b55: an older save with two pending jobs. Working out the plan's status must not change what happens next.
  for (const lk of ['hyse', 'bank']) for (const order of [[1,0],[0,1]]){
    const res = [false, true].map(calc => {
      const o2 = fresh(0, {sild:200}); o2.places[0].lk = lk; b.berth = 'main';
      S.pgear.lines.hyse.n = 0; const X = S.pgear.lines[lk]; Object.assign(X, {n:0, baited:0, bare:5});
      S.jobs = [4, 4].map(n => ({kind:'egn', lk, n, h:1, bait:'sild'})); S.pgear.shore = [4, 4].map(n => ({kind:'egnself', lk, n, bait:'sild'}));
      S.jobs = JSON.parse(JSON.stringify(S.jobs)); S.pgear = JSON.parse(JSON.stringify(S.pgear));
      const Y = S.pgear.lines[lk], [fin, can] = order.map(i => S.jobs[i]);
      if (calc){ K.plan2State(o2); steps(o2); K.egnFreeAuto(Y); }
      S.jobs = S.jobs.filter(j => j !== fin); K.gearJob(fin);
      if (calc) K.plan2State(o2);
      S.jobs = S.jobs.filter(j => j !== can); K.gearJobCancel(can);
      const before = S.pgear.bait.sild; K.plan2Egn(o2, {k:'egning', where:'mannskapet'});
      return [Y.n + S.jobs.reduce((a, j) => a + j.n, 0), Y.baited, K.egnDeckBare(Y), before - S.pgear.bait.sild];
    });
    t.eq(res[1], res[0], 'eldre lagring, to jobber (' + lk + ', ferdig/avbrutt ' + order + '): planens beregning endrer ikke utfallet');
    t.eq(res[0], [8,4,4,0], 'og de fire uegnede holdes bare, uten ny egning, som i spillet før (' + lk + ', ' + order + ')');
  }
  // Codex on 7c073c41e: an older save, two pending jobs, the oldest done and the other called off. A tub bought or hauled before
  // the job is done must not change the outcome (the newest job holds the bare tubs first, as this code takes free tubs first).
  for (const lk of ['hyse', 'bank']) for (const ev of ['buy', 'haul']){
    const res = ['none', 'before', 'after'].map(when => {
      const o2 = fresh(0, {sild:200}); o2.places[0].lk = lk; b.berth = 'main'; b.port = 'finnsnes';
      S.pgear.lines.hyse.n = 0; const X = S.pgear.lines[lk]; Object.assign(X, {n:0, baited:0, bare:5});
      S.jobs = [4, 4].map(n => ({kind:'egn', lk, n, h:1, bait:'sild'})); S.pgear.shore = [4, 4].map(n => ({kind:'egnself', lk, n, bait:'sild'}));
      const Y = S.pgear.lines[lk], [old, young] = S.jobs, more = () => ev === 'buy' ? K.buyGear('stamp', lk, 1) : K.gearBack({kind:'line', lk}, 1);
      if (when === 'before') more();
      S.jobs = S.jobs.filter(j => j !== old); K.gearJob(old);
      S.jobs = S.jobs.filter(j => j !== young); K.gearJobCancel(young);
      if (when === 'after') more();
      return [Y.n - (when === 'none' ? 0 : 1), Y.baited, K.egnDeckBare(Y)];
    });
    t.eq(res[1], res[2], 'eldre lagring, eldste jobb ferdig, nyeste avbrutt (' + lk + '): ' + ev + ' før eller etter gir det samme');
    t.eq(res[1], res[0], 'og det samme som uten (' + lk + ', ' + ev + ')');
    t.eq(res[0], [8,4,4], 'fire holdes bare (' + lk + ', ' + ev + ')');
  }
  // Several fishing days on the plan's own baiting, with the crew (Vangshamn) and with the shed (Husøy): four tubs are kept bare
  // all the way, and tubs bought or hauled on the way are baited the same evening, never left standing.
  for (const [home, where] of [['vangshamn', 'mannskapet'], ['husoy', 'egnebu']]) for (const oldJobs of [false, true]){
    const o3 = fresh(4, {sild:2000}, home), Y = S.pgear.lines.hyse; b.berth = 'main';
    if (oldJobs){ Object.assign(Y, {n:2, bare:5}); S.jobs = [3, 3].map(n => ({kind:'egn', lk:'hyse', n, h:1, bait:'sild'})); S.pgear.shore = [3, 3].map(n => ({kind:'egnself', lk:'hyse', n, bait:'sild'})); }
    const keep = () => K.egnDeckBare(Y), nm = ' (' + where + (oldJobs ? ', eldre jobber ved start' : '') + ')';
    const evening = () => {
      K.plan2Egn(o3, {k:'egning', where});
      const done = S.jobs.filter(j => j.kind === 'egn'); S.jobs = S.jobs.filter(j => !done.includes(j)); done.forEach(j => K.gearJob(j));
      for (const j of S.pgear.shore.filter(x => x.kind === 'egn')) S.t = Math.max(S.t, j.ready); K.shoreTick();
    };
    const log = [];
    for (let day = 1; day <= 5; day++){
      if (day === 2){ b.port = 'finnsnes'; t.ok(!K.buyGear('stamp', 'hyse', 2), 'dag 2: to nye stamper' + nm); b.port = home; }
      evening();
      log.push([Y.n, Y.baited, keep(), K.egnFreeAuto(Y)]);
      const out = Y.baited; Y.n -= out; Y.baited = 0; Y.bt = {};           // the day's set: every baited tub goes in the sea
      K.gearBack({kind:'line', lk:'hyse'}, out); S.t += 1440;              // and is hauled, back on deck unbaited
    }
    const bare0 = oldJobs ? 2 : 4;   // (older jobs: the two bare on deck stay; the three out are baited by the jobs)
    t.ok(log.every(r => r[2] === bare0 && r[3] === 0 && r[1] === r[0] - bare0), 'fem fiskedager: hver kveld er alt unntatt de bare egnet' + nm + ' ' + JSON.stringify(log));
    t.eq(log[4][0], 10, 'de to kjøpte er med og egnes, ingen blir stående' + nm);
  }
}
