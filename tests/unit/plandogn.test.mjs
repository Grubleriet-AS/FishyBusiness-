// Round the clock (rhythm 'watch') the plan had no bait and no baiting: planDay (core/06g-plan2.js) left both to the day rhythm, so a
// line or pot plan in watches fished its baited tubs once and then had nothing to set. And a day with nothing to sail still ended with
// «lever» and «ut», so the engine (core/06h-plan2-engine.js) cast off, moored at the plant with an empty hold and laid the next day at
// once, again and again («Kastet loss fra X. Fortøyd i X.» every few minutes; measured in docs/planer/balanse-redskap.md, B1 20.12.2026:
// 13 of 536 net days and 13 of 638 line days at the players had an hour or more of it).
export const scripts = ['js/ui/02-format-state.js'];
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['egnSelf', 'egnOrder', 'buyGear', 'drFetch']) keep[n] = K.get(n);
  const orders = [], egned = [];
  const egn = (lk, n) => { egned.push([lk, n]); S.pgear.lines[lk].n -= n; S.pgear.shore.push({kind:'egnself', lk, n}); return null; };
  const sea = ['sett', 'trekk', 'juks', 'vent', 'sok'];
  try {
    K.set('egnSelf', egn); K.set('egnOrder', egn);
    K.ensureFleet();
    const savedRun = () => {
      K.save();
      const saved = JSON.parse(K.get('localStorage').getItem(K.get('KEY')));
      const ops = saved.fleet.find(v => v.id === saved.cur).ops;
      t.eq(saved.seq, S.seq, 'siste lagring ble lest tilbake');
      t.eq(ops.hold, S.ops.hold, 'planen husker hvor lenge båten skal ligge etter innlasting');
      return ops.run;
    };
    S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; S.crew = []; S.energy = 100; b.type = 'sjark'; K.applyVessel();
    globalThis.fmt = globalThis.fmt || String; globalThis.kr = globalThis.kr || String; globalThis.hm = globalThis.hm || String;
    const M = K.portById('botnhamn'), F = {x:M.p.x + 4, y:M.p.y};
    // she lies at the plant, in watches, with the given rig; nothing in the sea, nothing in the hold
    // (with the four aboard that round the clock takes, you counted: with fewer the plan makes day trips, D4-1b no. 6)
    const fresh = (rig, rhythm = 'watch') => {
      S.crew = rhythm === 'watch' ? ['A B', 'C D', 'E F'].map(name => ({name, fatigue:0})) : [];
      b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.anch = null; b.gop = null; b.land = null; b.landWait = null; b.shift = null;
      S.plan = null; S.sets = []; S.hold = []; S.jobs = []; orders.length = 0; egned.length = 0;
      S.pgear = K.newPGear(); S.pgear.baitPref = 'sild'; S.equip.linehaler = true;
      S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, M:M.id, rig, jig:false, dep:5, rhythm:'day', land:{mode:'near', port:null, when:'full'},
        places:[{id:'f1', k:'felt', x:F.x, y:F.y, n:rig === 'line' ? 8 : 10, soak:rig === 'line' ? 4 : 24, lk:rig === 'line' ? 'hyse' : undefined}]});
      const o = K.plan2Ops(); o.rhythm = rhythm; return o;
    };
    const H = S.t / 60, ks = d => d.steps.map(s => s.k);
    // 1. the line, eight tubs unbaited, no bait aboard: the day buys the bait at the plant and the crew bait the tubs there
    { const o = fresh('line'); S.pgear.lines.hyse.n = 8;
      const d = K.planDay(o, H, K.plan2State(o)), k = ks(d), agn = d.steps.find(s => s.k === 'agn'), eg = d.steps.find(s => s.k === 'egning');
      t.eq(agn && agn.kg, 40, 'døgndrift, uegnet line uten agn om bord: dagen kjøper agnet til de åtte stampene på mottaket', k);
      t.eq(eg && eg.n, 8, 'og mannskapet egner de åtte stampene der', k);
      t.ok(k.indexOf('lever') < k.indexOf('agn') && k.indexOf('agn') < k.indexOf('egning') && k.indexOf('egning') < k.indexOf('ut'), 'i rekkefølgen lever, agn, egning, ut', k);
      t.ok(/egner 8 stamper/.test(K.planDayText(o, d).map(x => x[1]).join(' | ')), 'og dagen som tekst sier det', K.planDayText(o, d).map(x => x[1])); }
    // 2. the engine does it where she lies: the bait bought once, the baiting started, no trip from the plant to the plant
    { const o = fresh('line'); S.pgear.lines.hyse.n = 8; o.on = true;
      K.set('buyGear', (what, k, kg) => { orders.push([what, k, kg]); S.pgear.bait[k] = (S.pgear.bait[k] || 0) + kg; return null; });
      K.plan2NewDay(o, H);
      t.eq(orders, [['bait', 'sild', 40]], 'motoren kjøper agnet ved kaia');
      t.eq(egned, [['hyse', 8]], 'og setter mannskapet til å egne');
      t.ok(!S.plan && b.status === 'port', 'uten å kaste loss fra mottaket for å gå til mottaket', {plan:!!S.plan, st:b.status});
      t.ok(o.run.wait && o.run.wait.k === 'idle' && /egnes nå/.test(o.run.wait.no), '«Nå» sier at lina egnes', o.run.wait); }
    // 3. the bait cannot be bought: one try, then she waits, not a new day every minute
    { const o = fresh('line'); S.pgear.lines.hyse.n = 8; o.on = true;
      K.set('buyGear', (what, k, kg) => { orders.push([what, k, kg]); return ['ikke råd', 'cannot afford']; });
      K.set('egnSelf', () => ['mangler agn', 'no bait']);
      K.plan2NewDay(o, H);
      t.eq(orders.length, 1, 'agnet kan ikke kjøpes: ett forsøk, ikke ett for hver nye dag', orders.length);
      t.ok(!S.plan && o.run.wait && o.run.wait.k === 'idle' && o.run.wait.until > H + 0.4, 'og planen venter ved kaia', o.run.wait);
      K.set('egnSelf', egn); }
    // 4. the pots, bait short for the pots aboard: the day buys it round the clock too
    { const o = fresh('teiner'); S.pgear.pots[K.potK()] = 6;
      const d = K.planDay(o, H, K.plan2State(o)), agn = d.steps.find(s => s.k === 'agn');
      t.ok(!!agn && agn.kg > 0, 'døgndrift, teiner uten agn: dagen kjøper agn på mottaket', ks(d)); }
    // 5. nets standing with the soak far from up, she at the plant with an empty hold: nothing to sail, so she waits at the quay until
    // it is time to go out for the haul (before: cast off, moored, new day, for hours)
    { const o = fresh('garn'); o.on = true;
      S.sets = [{vid:S.cur, kind:'garn', n:10, fid:'f1', id:'w1', a:{x:F.x, y:F.y}, b:{x:F.x + 0.3, y:F.y}, tSet:S.t - 4 * 60}];
      const timing = {}, d = K.planDay(o, H, K.plan2State(o), timing);
      t.ok(!ks(d).some(k => sea.includes(k)), 'garna står, og ståtida er ute om 20 timer: dagen har ingenting å seile', ks(d));
      t.ok(timing.idleUntil > H + 1 && timing.idleUntil < H + 20, 'dagen sier når båten må gå for å rekke trekkingen', {idleUntil:timing.idleUntil, H});
      K.plan2NewDay(o, H);
      t.ok(!S.plan && b.status === 'port', 'motoren blir liggende ved kaia', {plan:!!S.plan, st:b.status});
      t.ok(o.run.wait && o.run.wait.k === 'idle' && Math.abs(o.run.wait.until - timing.idleUntil) < 0.01, 'og venter til den timen', o.run.wait);
      const saved = savedRun();
      t.ok(!('idleUntil' in saved.day), 'garna står: ingen ekstra trekketid i den lagrede kystdagen');
      t.eq(saved.wait.until, o.run.wait.until, 'den vanlige ventetiden følger med i lagringen');
      // the day laid at that hour has the haul in it
      const d2 = K.planDay(o, timing.idleUntil, K.plan2State(o));
      t.ok(ks(d2).includes('trekk'), 'dagen som legges da, trekker garna', ks(d2));
      t.ok(!ks(d2).some(k => k === 'hjem' || k === 'hvile'), 'med fire om bord har dagen ingen hvile på land: vaktene hviler', ks(d2));
      // (one signs off: three are too few for the watches, so the same day has the rest in it. Before, she went on round the clock without)
      S.crew.pop(); const d3 = K.planDay(o, timing.idleUntil, K.plan2State(o)); t.ok(ks(d3).includes('trekk') && ks(d3).some(k => k === 'hjem' || k === 'hvile'), 'med tre om bord har den hvilen', ks(d3));
      S.sets = []; S.crew = []; }
    // 6. as before: nets aboard and nothing in the sea, the day sets them and ends at the plant; baited tubs are set, with no bait bought
    { const o = fresh('garn'); S.pgear.nets = [{id:'n1', n:10, cond:1, max:1}];
      const k = ks(K.planDay(o, H, K.plan2State(o)));
      t.ok(k.includes('sett') && k.includes('lever') && k.includes('ut') && !k.includes('agn') && !k.includes('egning'), 'garn om bord: dagen setter dem og går til mottaket, som før', k); }
    { const o = fresh('line'); Object.assign(S.pgear.lines.hyse, {n:8, baited:8, bt:{sild:8}}); S.pgear.bait = {sild:40};
      const d = K.planDay(o, H, K.plan2State(o)), k = ks(d);
      t.ok(k.includes('sett') && k.includes('trekk') && !k.includes('agn'), 'egnet line og agn om bord: dagen setter og trekker, uten agnkjøp', k);
      t.eq((d.steps.find(s => s.k === 'egning') || {}).n, 8, 'og de åtte trukne stampene egnes ved mottaket', k); }
    // 7. the day rhythm is untouched: the same line day as before (the baiting at home, no «ut»)
    { const o = fresh('line', 'day'); S.pgear.lines.hyse.n = 8; S.pgear.bait = {sild:60};
      const d = K.planDay(o, H, K.plan2State(o)), k = ks(d);
      t.ok(k.includes('egning') && k.includes('hvile') && !k.includes('ut') && d.idleUntil == null, 'dagdrift er som før', k); }
    // 8. a day laid while she lies at sea (after the search in the ring, a stop at sea): your energy is below what a watch needs, and
    // there is nothing to wait for out there: the watches give you the bunk once she works again. Before, the plan waited for energy
    // hour after hour with you awake, for the rest of the week (measured 20.12.2026: «Du har 47 % energi og trenger 65 % til dagen», 80 h)
    { const o = fresh('garn'); o.on = true; S.pgear.nets = [{id:'n1', n:10, cond:1, max:1}];
      b.status = 'idle'; b.port = null; b.pos = {x:F.x, y:F.y}; S.energy = 40;
      let ways = 0; K.set('drFetch', () => { ways++; });   // (the way is asked for and not found here: no route job is left running after the test)
      K.plan2NewDay(o, H);
      t.ok(!(o.run.wait && o.run.wait.k === 'energy'), 'døgndrift, dagen lagt på sjøen med 40 % energi: planen venter ikke på energi der ingen hvile er', o.run.wait);
      t.ok(!!o.run.trip || (ways === 1 && o.run.wait && o.run.wait.k === 'route'), 'hun går videre til turen (veien finnes), der vaktene gir deg køya', o.run.wait);
      // at the quay the day still waits for your rest, as before
      const o2 = fresh('garn'); o2.on = true; S.pgear.nets = [{id:'n1', n:10, cond:1, max:1}]; S.energy = 40;
      K.plan2NewDay(o2, H);
      t.ok(!('idleUntil' in savedRun().day), 'garn om bord: heller ikke et tomt ventetidspunkt i den lagrede kystdagen');
      t.ok(o2.run.wait && o2.run.wait.k === 'energy', 'ved kaia venter dagen fortsatt på hvilen din', o2.run.wait);
      S.crew = []; S.energy = 100; }
    // 9. four tubs stand with 22 hours left of their soak, four more are being baited for the empty field and are ready in two hours:
    // she waits for the baiting, not for the haul (before: the hour of the haul won, and the baited tubs lay ashore for most of a day)
    { const o = fresh('line'); o.on = true; o.places[0].n = 4; o.places[0].soak = 24;
      o.places.push({id:'f2', k:'felt', x:F.x, y:F.y + 2, n:4, soak:24, lk:'hyse'});
      S.sets = [{vid:S.cur, kind:'line', lk:'hyse', n:4, hooks:1200, fid:'f1', id:'w2', a:{x:F.x, y:F.y}, b:{x:F.x + 0.3, y:F.y}, tSet:S.t - 2 * 60}];
      S.pgear.shore.push({kind:'egnself', lk:'hyse', n:4}); S.jobs = [{until:S.t + 120}];
      const timing = {}, d = K.planDay(o, H, K.plan2State(o), timing);
      t.ok(!ks(d).some(k => sea.includes(k)) && timing.idleUntil > H + 15, 'fire stamper står, fire egnes: dagen har ingenting å seile før trekket om et knapt døgn', {k:ks(d), idleUntil:timing.idleUntil - H});
      K.plan2NewDay(o, H);
      t.ok(o.run.wait && o.run.wait.k === 'idle' && o.run.wait.until > H + 1.9 && o.run.wait.until < H + 2.2, 'planen våkner når egningen er ferdig om to timer, ikke når trekket forfaller', o.run.wait && o.run.wait.until - H);
      S.sets = []; S.jobs = []; }
    // 10. the mark for «the chores at the quay are being done» is not in what is saved for the player
    { const o = fresh('line'); S.pgear.lines.hyse.n = 8; o.on = true;
      let seen = null;   // (the run as it is while the chores are done: read when the bait is bought)
      K.set('buyGear', (what, k, kg) => { seen = Object.keys(o.run); S.pgear.bait[k] = (S.pgear.bait[k] || 0) + kg; return null; });
      K.plan2NewDay(o, H);
      t.eq(seen && seen.filter(k => !['day', 'i', 't0', 'dayN', 'cost0', 'trip', 'wait', 'closed'].includes(k)), [], 'turen som lagres, har ingen nye felt mens arbeidet ved kaia gjøres', seen); }
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; }
}
