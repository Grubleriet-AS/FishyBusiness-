// A fault on one boat never stops the others (Driftsplan 4 D4-1b no. 4, 31.12.2026). The fleet's loop had no guard: one boat's minute threw, and
// every boat after her in the list lost hers, minute after minute, and what she had paid just before the fault was paid again each time. Five
// boats: the third fails, in each of the ways; the others are counted, and the cash.
export default function (t){
  const K = t.K, err = [], keep = {}, put = (n, f) => { if (!(n in keep)) keep[n] = K.get(n); K.set(n, f); }, ce = console.error;
  console.error = (...a) => err.push(a.map(String).join(' '));
  try {
    K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'); S.tut = 0; S.lang = 'no'; S.cash = 1000; S.t = 60 * 24 * 40 + 7;
    while (S.fleet.length < 5){ const c = S.fleet.length, v = K.newVesselObj('plastsjark', K.get('HOME0'), null); if (S.fleet.length === c) S.fleet.push(v); } S.fleet.forEach((v, i) => { K.withVessel(v, () => { S.boatName = 'B' + (i + 1); S.hold = []; }); });
    const bad = S.fleet[2], n = {}, reset = () => { for (const v of S.fleet) n[v.id] = 0; err.length = 0; }; let fault = null;
    const run = m => { for (let i = 0; i < m; i++){ K.eachVessel(() => { if (S.cur === bad.id && fault) fault(); n[S.cur]++; }); S.t++; } }, others = () => S.fleet.filter(v => v !== bad).map(v => n[v.id]), halted = () => !!K.vget(bad, 'boat').halt;
    // no fault: every boat her minute
    reset(); run(10); t.eq(S.fleet.map(v => n[v.id]), [10, 10, 10, 10, 10], 'uten feil: alle får minuttet sitt'); t.eq(err.length, 0, 'og ingenting meldes');
    // the fault pays first: once, not each minute
    reset(); S.cash = 1000; fault = () => { S.cash -= 100; throw new Error('etter betalingen'); }; let threw = false; try { run(10); } catch (e){ threw = true; }
    t.ok(!threw, 'feilen kommer ikke ut av løkka'); t.eq(others(), [10, 10, 10, 10], 'feil etter en betaling: de fire andre får alle minuttene sine'); t.eq(S.cash, 900, 'betalingen er trukket én gang, ikke ti'); t.ok(halted(), 'og båten ligger i ro'); t.eq(err.length, 1, 'feilen meldes én gang');
    t.ok(/plastsjark/.test(err[0] || '') && /etter betalingen/.test(err[0] || ''), 'med båttypen og hva som gikk galt', err[0]); t.ok(S.msgs.some(m => /ligger i ro/.test(m.no || m.txt || JSON.stringify(m)) && /B3/.test(JSON.stringify(m))), 'og spilleren får beskjed om hvilken båt');
    // still at rest when the save is read again
    if (halted()){ const c = JSON.parse(JSON.stringify(S.fleet[2])); t.ok(c.boat && c.boat.halt, 'i ro står i lagringen'); }
    reset(); run(5); t.eq([n[bad.id], S.cash], [0, 900], 'i ro: ingen flere minutter og ingen flere trekk');
    // the player starts her
    fault = null; if (typeof K.vesselWake === 'function') K.withVessel(bad, () => K.vesselWake()); reset(); run(5); t.eq(n[bad.id], 5, 'spilleren starter henne: hun går igjen');
    // the catch and the quota count as the cash does
    for (const [what, f] of [['fangsten', () => { S.hold.push({sp:'torsk', kg:50, fresh:100}); }], ['kvoten', () => { S.quota = S.quota || {y:1, torsk:0}; S.quota.torsk += 40; }]]){
      reset(); fault = () => { f(); throw new Error('etter ' + what); }; try { run(10); } catch (e){} t.ok(halted() && others().every(x => x === 10), what + ' er endret før feilen: i ro med en gang'); fault = null; if (typeof K.vesselWake === 'function') K.withVessel(bad, () => { K.vesselWake(); S.hold = []; }); }
    // nothing changed: one more try
    { let k = 0; reset(); fault = () => { if (k++ < 1) throw new Error('en gang'); }; try { run(10); } catch (e){} t.ok(!halted() && n[bad.id] === 9, 'ingenting endret, og neste minutt går bra: hun fortsetter', n[bad.id]); }
    { let k = 0; S.t += 600; reset(); fault = () => { k++; throw new Error('hver gang'); }; try { run(10); } catch (e){} t.ok(halted() && k === 2, 'feiler det igjen: i ro etter to forsøk', k); fault = null; if (typeof K.vesselWake === 'function') K.withVessel(bad, () => K.vesselWake()); }
    // the map is on its way: no fault of hers
    { let k = 0; S.t += 600; reset(); fault = () => { if (k++ < 8) throw Object.assign(new Error('map: x is not loaded'), {pk:{}}); }; try { run(12); } catch (e){} t.ok(!halted() && n[bad.id] === 4, 'kartet er ikke lastet: hun venter og går videre når det er inne', n[bad.id]); }
    // the plan stops with her, and Start wakes her
    { fault = null; const o = K.withVessel(bad, () => { S.ops = K.plan2New({v:K.get('DRV3'), home:K.get('HOME0'), rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:500, y:300}], dep:5}); S.ops.on = true; return S.ops; });
      S.t += 600; fault = () => { S.cash -= 1; throw new Error('med plan'); }; try { run(3); } catch (e){} t.ok(!o.on && o.stop && o.stop.k === 'halt', 'planen hennes stopper og sier hvorfor', o.stop); fault = null; K.withVessel(bad, () => K.plan2Start(o)); t.ok(!halted() && o.on, 'og Start på planen setter henne i gang'); }
    // the bound vessel is still the one followed, whatever failed
    t.eq(S.cur, S.fleet[0].id, 'spilleren følger samme båt');
  } finally { console.error = ce; for (const k in keep) K.set(k, keep[k]); }
}
