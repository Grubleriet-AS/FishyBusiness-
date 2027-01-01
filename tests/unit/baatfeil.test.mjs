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
    // the tries are counted for each of the minute's jobs: one that went well in between is a new start for that job, and for that job only
    { const A = m => K.eachVessel(() => { if (S.cur === bad.id && m) throw new Error('jobb A, ' + m); }), B = m => K.eachVessel(() => { if (S.cur === bad.id && m) throw new Error('jobb B, ' + m); }), day = () => { S.t += 600; };
      day(); A('først'); S.t++; A(); S.t++; A('siden'); t.ok(!halted(), 'feil, så bra, så en ny feil: hun får sitt ene forsøk til igjen'); S.t++; A('siden'); t.ok(halted(), 'og feiler det to ganger på rad: i ro'); K.withVessel(bad, () => K.vesselWake());
      day(); A('a'); B('b'); t.ok(!halted(), 'to jobber som feiler hver sin gang: ikke to forsøk på det samme'); day(); A(); B(); A('a'); B(); S.t++; A('a'); t.ok(halted(), 'en annen jobb som går bra, nullstiller ikke en som feiler hver gang'); K.withVessel(bad, () => K.vesselWake());
      A('a'); t.ok(!halted(), 'startet igjen: ett nytt forsøk'); A(); }
    // her own state is broken (a save with a part of her gone): the guard's own count and its halt must bear it, and so must taking her up
    { const ten = () => { reset(); S.msgs = []; let out = 0; try { run(10); } catch (e){ out = 1; } return [out, others(), halted(), S.cur === S.fleet[0].id && S.boatName]; }, want = [0, [10, 10, 10, 10], true, 'B1'], fix = f => { bad.boat.halt = null; f(); S.t += 600; };
      S.t += 600; bad.hold = [null]; fault = () => { for (const x of S.hold) x.fresh--; }; t.eq(ten(), want, 'lasta er ødelagt før minuttet: de andre går, hun ligger i ro, og du følger samme båt');
      fix(() => { bad.hold = []; }); fault = () => { S.hold.push(null); throw new Error('med ødelagt last'); }; t.eq(ten(), want, 'lasta blir ødelagt av det som feiler: det samme');
      fix(() => { bad.hold = {}; }); fault = () => { S.hold.push({}); }; t.eq(ten(), want, 'lasta er ikke en liste: det samme');
      const tp = bad.boat.type; fix(() => { bad.hold = []; bad.boat.type = 'finnes-ikke'; }); fault = null; t.eq(ten(), want, 'båten lar seg ikke ta fram: det samme'); t.ok(err.length === 1 && /finnes-ikke/.test(err[0]), 'og det meldes én gang', err); t.eq(S.msgs.filter(m => /B3.*ligger i ro/.test(JSON.stringify(m))).length, 1, 'og spilleren får beskjed, én gang');
      fix(() => { bad.boat.type = tp; }); delete bad.boat.halt; reset(); run(3); t.eq(n[bad.id], 3, 'hel igjen: hun går'); }
    // the map is on its way: no fault of hers
    { let k = 0; S.t += 600; reset(); fault = () => { if (k++ < 8) throw Object.assign(new Error('map: x is not loaded'), {pk:{}}); }; try { run(12); } catch (e){} t.ok(!halted() && n[bad.id] === 4, 'kartet er ikke lastet: hun venter og går videre når det er inne', n[bad.id]); }
    // the plan stops with her, and Start wakes her
    { fault = null; const o = K.withVessel(bad, () => { S.ops = K.plan2New({v:K.get('DRV3'), home:K.get('HOME0'), rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:500, y:300}], dep:5}); S.ops.on = true; return S.ops; });
      S.t += 600; fault = () => { S.cash -= 1; throw new Error('med plan'); }; try { run(3); } catch (e){} t.ok(!o.on && o.stop && o.stop.k === 'halt', 'planen hennes stopper og sier hvorfor', o.stop); fault = null; K.withVessel(bad, () => K.plan2Start(o)); t.ok(!halted() && o.on, 'og Start på planen setter henne i gang'); }
    // the boat model moves the boat you follow between the minutes (dynTick, outside the fleet's loop): at rest she lies still, whoever had her
    { const b = S.boat; let moved = 0; globalThis.SIMREADY = true;
      put('simAreaReady', () => true); put('styrTick', () => false); put('anvTick', () => {}); put('dynAuto', d => { moved++; d.X += 10; b.pos = {x:d.X / 1000, y:b.pos.y}; b.v = 8; });
      const under = () => { delete b.halt; Object.assign(b, {status:'sailing', port:null, anch:null, hopHold:null, v:8, heading:0, pos:{x:500, y:300}}); b.dyn = null; S.plan = {wps:[{x:520, y:300}], idx:0, speed:8}; moved = 0; }, go = typeof K.dynTry === 'function' ? K.dynTry : K.dynTick;
      under(); go(1); t.ok(moved === 1, 'under vei: båtmodellen flytter henne', moved);
      S.t += 600; fault = null; const first = S.fleet[0]; let armed = true; K.eachVessel(() => { if (S.cur === first.id && armed){ armed = false; S.cash -= 10; throw new Error('under vei'); } });
      const x0 = b.pos.x; moved = 0; for (let i = 0; i < 20; i++) go(1); t.eq([!!b.halt, moved, b.pos.x === x0, b.v], [true, 0, true, 0], 'i ro under vei: hun flytter seg ikke mellom minuttene heller, og farten er null');
      K.vesselWake && K.vesselWake(); go(1); t.ok(moved === 1, 'startet igjen: hun seiler videre på ruta', moved); t.ok(S.plan && S.plan.idx === 0, 'og ruta er den samme');
      // a fault in the model's own tick never comes out to the clock all the boats go by: on a route the minute step has her meanwhile
      let out = 0; const five = () => { for (let i = 0; i < 5; i++) try { go(1); } catch (e){ out++; } };
      S.t += 600; under(); err.length = 0; put('dynAuto', () => { throw new Error('i modellen'); }); five(); t.eq([out, !!b.halt, K.dynLive(), err.length], [0, false, false, 1], 'feil i båtmodellen på en rute: klokka går for alle, minuttet fører henne videre, og feilen meldes én gang');
      S.t += 600; under(); put('dynAuto', () => { S.cash -= 10; throw new Error('etter en betaling i modellen'); }); S.cash = 1000; five(); t.eq([out, !!b.halt, S.cash], [0, true, 990], 'feil i modellen etter en betaling: i ro med en gang, og trukket én gang');
      S.t += 600; under(); { let k = 0; put('dynAuto', () => { if (k++ < 1) throw new Error('en gang i modellen'); moved++; }); } five(); t.eq([out, !!b.halt, moved], [0, false, 4], 'feiler modellen bare én gang, har den henne igjen på neste');
      S.t += 600; under(); S.plan = null; S.settings = Object.assign({}, S.settings, {manual:true}); S.helm = {on:true, thr:0.8, rud:0, v:8, yaw:0}; put('helmRun', () => { throw new Error('i modellen ved roret'); }); five(); t.eq([out, !!b.halt, K.helmOn()], [0, true, false], 'feil i modellen ved roret: i ro, for ingenting annet flytter henne');
      // by hand: the helm lets go, and the hand on it again starts her
      S.t += 600; under(); S.plan = null; S.settings = Object.assign({}, S.settings, {manual:true}); S.helm = {on:true, thr:0.8, rud:0.2, v:8, yaw:0.1}; armed = true; K.eachVessel(() => { if (S.cur === first.id && armed){ armed = false; S.cash -= 10; throw new Error('ved roret'); } });
      t.eq([!!b.halt, K.helmOn(), S.helm.thr, b.v], [true, false, 0, 0], 'ved roret: rattet slippes, og motoren går i fri'); t.ok(K.helmTake() && !b.halt && K.helmOn(), 'og tar du roret igjen, er hun i gang');
      // another boat's fault never takes the wheel out of your hand
      S.helm.thr = 0.5; S.t += 600; fault = () => { S.cash -= 1; throw new Error('en annen båt'); }; run(3); t.ok(halted() && K.helmOn() && S.helm.thr === 0.5, 'feil på en annen båt: roret ditt er urørt', S.helm); fault = null; K.withVessel(bad, () => K.vesselWake());
      K.helmOff(); b.status = 'port'; b.port = K.get('HOME0'); S.plan = null; b.dyn = null; }
    // the bound vessel is still the one followed, whatever failed
    t.eq(S.cur, S.fleet[0].id, 'spilleren følger samme båt');
  } finally { console.error = ce; delete globalThis.SIMREADY; for (const k in keep) K.set(k, keep[k]); }
}
