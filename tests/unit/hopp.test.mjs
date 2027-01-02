// Hopp over resten av ruta, the core (HO1, steg 104; docs/planer/hopp.md, Jonas 12.11.2026): the price ladder by the real minutes saved
// (75 øre a minute the first hour, 50 the next three, 25 after, at least 5 kr, no cap), the next stop the hop goes to, the reasons it is
// refused before anything is run (only with no route under way: Jonas 12.11.2026), and the crew's fatigue an hour at sea (crewSeaFat,
// the number crewTick uses).
export default async function (t){
  const K = t.K, {hopPrice, hopStop, hopWhy, crewSeaFat, newState, HOP, BOAT} = K;
  // 1. the ladder: Jonas' table (A, 12.11.2026)
  for (const [m, kr] of [[3, 5], [10, 8], [60, 45], [80, 55], [286, 147], [520, 205], [1857, 539]]) t.eq(hopPrice(m), kr, m + ' ekte minutter koster ' + kr + ' kr');
  t.eq(hopPrice(0.5), HOP.min, 'et halvt minutt koster minsteprisen (' + HOP.min + ' kr)');
  // the total always rises with the time (no route is cheaper for being longer, so nobody gains by a detour)
  let up = true, prev = 0; for (let m = 0; m <= 3000; m += 0.5){ const p = hopPrice(m); if (p < prev) up = false; prev = p; }
  t.ok(up, 'prisen stiger aldri ned når minuttene øker (0–3000 min)');
  // the lowest step is dearer per saved hour than every trim fully used (Jonas: «dyrere per time enn trim»)
  const trimBest = Math.max(...Object.values(K.BOOSTS).map(B => B.nok / (B.h / 6 * (B.x - 1))));
  t.ok(HOP.steps[HOP.steps.length - 1][1] * 60 > trimBest, 'laveste trinn ' + HOP.steps[HOP.steps.length - 1][1] * 60 + ' kr/t er dyrere enn den dyreste trimmen per spart time (' + trimBest.toFixed(1) + ' kr/t)');

  // the server's ladder (supabase/migrations/20261112200000_hopp.sql hop_price) on whole minutes: the edges of the steps, the same
  // numbers tests/sqltest.py asks the database for
  for (const [m, kr] of [[1, 5], [6, 5], [7, 5], [59, 44], [61, 46], [239, 135], [241, 135], [3360, 915]]) t.eq(hopPrice(m), kr, m + ' min: ' + kr + ' kr (som hop_price i databasen)');
  // 2. the next stop: a harbour, fishing, gear work, an anchor, or the route's end
  const w = (o) => Object.assign({x:0, y:0, port:null, fish:0}, o);
  t.eq(hopStop({idx:0, wps:[w(), w(), w({port:'p1'})]}), 2, 'rett til havna');
  t.eq(hopStop({idx:0, wps:[w(), w({fish:2}), w(), w({port:'p1'})]}), 1, 'til fiskeplassen først');
  t.eq(hopStop({idx:2, wps:[w(), w({fish:2}), w(), w({port:'p1'})]}), 3, 'etter fisket: til havna');
  t.eq(hopStop({idx:0, wps:[w(), w({act:{op:'set'}}), w()]}), 1, 'til redskapsarbeidet');
  t.eq(hopStop({idx:0, wps:[w(), w({anchor:true}), w()]}), 1, 'til ankringen');
  t.eq(hopStop({idx:0, wps:[w(), w(), w()]}), 2, 'til siste punkt når ruta ikke har noe stopp');

  // the stop of a hop bought (HO3): the same harbour, or within 100 m of the next stop on the route sailed now
  { const {hopMatch} = K, S0 = newState(); K.set('S', S0); S0.boat.status = 'sailing';
    S0.plan = {idx:0, wps:[w({x:1, y:1}), w({x:5, y:5, port:'p1'})]};
    t.ok(hopMatch({x:9, y:9, port:'p1'}), 'samme havn: hoppet går dit');
    t.ok(!hopMatch({x:9, y:9, port:'p2'}), 'en annen havn: hoppet venter i Kaiboden');
    // (the kontroll of HO3: a quay place in a harbour is 'hs:' + a hash, a plant can be 'mØF50'; the stop's own place decides too, so a
    // harbour id kept with characters lost never sends a hop paid for to Kaiboden)
    S0.plan = {idx:0, wps:[w({x:1, y:1}), w({x:5, y:5, port:'hs:ab12'})]};
    t.ok(hopMatch({x:5, y:5, port:'hs:ab12'}), 'en kaiplass i havna (hs:…): samme stopp');
    t.ok(hopMatch({x:5, y:5, port:'hsab12'}), 'havne-id-en uten kolon, men samme plass: samme stopp');
    S0.plan = {idx:0, wps:[w({x:1, y:1}), w({x:5, y:5, fish:1})]};
    t.ok(hopMatch({x:5.05, y:5, port:null}), 'et fiskestopp 50 m unna: samme stopp');
    t.ok(!hopMatch({x:5.3, y:5, port:null}), 'et fiskestopp 300 m unna: ruta er endret');
    t.ok(!hopMatch(null), 'uten stopp i kjøpet: ingen hopp'); }
  // 3. refused before anything is run, and nothing changed
  const S = newState(); K.set('S', S); S.cur = S.cur || 'v1';
  const sailing = () => { S.boat.status = 'sailing'; S.boat.port = null; S.plan = {idx:0, wps:[w({x:1, y:1}), w({x:2, y:2, port:'p1'})], speed:8}; S.tut = null; S.turer = null; };
  S.boat.status = 'port'; S.plan = null; t.ok(!!hopWhy(), 'i havn: ' + (hopWhy() || [''])[0]);
  sailing(); S.plan = null; t.ok(!!hopWhy(), 'uten rute: ' + (hopWhy() || [''])[0]);
  sailing(); t.eq(hopWhy(), null, 'på en rute du har lagt: ingen grunn (verken været eller dieselen nekter, Jonas 12.11.2026)');
  sailing(); S.plan.ops = true; t.ok(!!hopWhy(), 'Driftsplanen: ' + (hopWhy() || [''])[0]);
  sailing(); S.plan.p2 = true; t.ok(!!hopWhy(), 'Driftsplan 2: ' + (hopWhy() || [''])[0]);
  sailing(); S.turer = {board:[], act:[{k:'frakt', vid:'en-annen'}], done:[]}; t.eq(hopWhy(), null, 'et turoppdrag på en annen båt i flåten stopper ikke dette hoppet');
  // the time the game was closed not yet played in (S.t behind the world's clock): the hop would count minutes the catch-up sails anyway
  { const W = K.WCLOCK, on = W.on; W.on = true; sailing(); t.ok(/henter/.test((hopWhy() || [''])[0]), 'tida fra et lukket spill er ikke spilt inn: ' + (hopWhy() || [''])[0]); W.on = on; }
  // (Jonas 12.11.2026: «Ingenting skal være en hindring for å kjøpe "hopp". Det er dårlig business.»): a trip mission, the first trip,
  // «Stopp båten», Autonav's way round, an anchor, a leak, someone in the water and a tow refuse nothing
  for (const [what, set] of [['et turoppdrag i gang med båten', () => { S.turer = {board:[], act:[{k:'frakt', vid:S.cur}], done:[]}; }], ['første tur', () => { S.tut = {v:2}; }],
      ['«Stopp båten»', () => { S.plan.halt = true; }], ['Autonav finner en vei rundt', () => { S.plan.replan = {t:0}; }], ['ankeret ute', () => { S.boat.anch = {}; }],
      ['båten tar inn vann', () => { S.boat.dmg = {A:0.002, w:0.1}; }], ['mann over bord', () => { S.mob = {id:'m1'}; S.plan.mob = true; }], ['et slep av en annen spiller', () => { S.ptowH = {id:'x', st:'tow'}; }]]){
    sailing(); set(); t.eq(hopWhy(), null, what + ': ingen hindring for hoppet'); S.boat.anch = null; S.boat.dmg = null; S.mob = null; S.ptowH = null; }
  // what a hop paid for waits for (HO3, the kontroll): what passes by itself (the time the game was closed played in, Autonav's way round),
  // and nothing else
  const {hopWait, hopCovers} = K;
  sailing(); t.ok(!hopWait(), 'ingenting å vente på');
  { const W = K.WCLOCK, on = W.on; W.on = true; sailing(); t.ok(hopWait(), 'tida fra et lukket spill spilles inn: hoppet venter'); W.on = on; }
  sailing(); S.plan.replan = {t:0}; t.ok(hopWait(), 'Autonav finner en vei rundt: hoppet venter');
  sailing(); S.boat.dmg = {A:0.002, w:0.1}; t.ok(!hopWait(), 'båten tar inn vann: venter ikke, hoppet legges i Kaiboden'); S.boat.dmg = null;
  // the minutes paid for cover the trip made (a little more wind since the purchase is covered; a purchase for far fewer minutes is not)
  t.ok(hopCovers(27, 27) && hopCovers(27, 20), 'et hopp for 27 min dekker en tur på 27 og på 20 min');
  t.ok(hopCovers(27, 31), 'litt mer vind siden kjøpet (31 min): dekket');
  t.ok(!hopCovers(1, 60) && !hopCovers(27, 40), 'et hopp kjøpt for 1 min dekker ikke en tur på 60, og 27 min ikke 40');
  // the hold (Jonas 12.11.2026: «stopper båten momentant som om den var fryst i tiden»): at the stop the card prices, for the purchase of
  // that stop only, and gone when the route no longer leads there, the end has passed, or she is not sailing
  { const {hopHoldOn, hopHeld, hopHoldFor, hopHoldOff} = K; sailing(); S.cur = 'v1'; const h = hopHoldOn();
    t.ok(!!h && hopHeld(S.boat) && h.to.port === 'p1' && S.boat.v === 0, 'holdet: ved stoppet ruta går til, og ingen fart');
    t.ok(hopHoldFor({boat:'v1', to:{x:2, y:2, port:'p1'}}), 'et kjøp for samme stopp og båt: hoppet gjøres fra holdet');
    t.ok(!hopHoldFor({boat:'v2', to:{x:2, y:2, port:'p1'}}) && !hopHoldFor({boat:'v1', to:{x:9, y:9, port:'p9'}}), 'en annen båt eller et annet stopp: ikke dette holdet');
    S.plan.wps[1] = w({x:7, y:7, port:'p7'}); t.ok(!hopHeld(S.boat) && !S.boat.hopHold, 'ruta endret: holdet er borte');
    sailing(); hopHoldOn(); S.t = S.boat.hopHold.until; t.ok(!hopHeld(S.boat), 'etter ' + K.HOP.holdReal + ' ekte minutter: holdet er borte'); S.t = 0;
    sailing(); hopHoldOn(); hopHoldOff(); t.ok(!S.boat.hopHold, 'sluppet: ingen hold');
    sailing(); S.boat.status = 'port'; S.boat.hopHold = {t0:0, until:999, to:{x:2, y:2, port:'p1'}}; t.ok(!hopHeld(S.boat), 'ikke på sjøen: ikke holdt'); }
  // another page or device has the game (TAB): no hop here
  { globalThis.TAB = {lost:true}; sailing(); t.ok(/annet sted/.test((hopWhy() || [''])[0]), 'spillet åpent et annet sted: ' + (hopWhy() || [''])[0]); delete globalThis.TAB; }
  // the cover's words: never «1 minutter»
  t.eq(K.hopMinWords(1)[0], '1 minutt', '«1 minutt»'); t.eq(K.hopCoverMax(27), 32, 'et hopp for 27 min dekker høyst 32');
  sailing(); const before = JSON.stringify([S.boat.pos, S.boat.fuel, S.plan.idx]); hopWhy(); t.eq(JSON.stringify([S.boat.pos, S.boat.fuel, S.plan.idx]), before, 'hopWhy endrer ingenting');

  // the time saved in words, rounded to the whole minute first (never «1 t 60 min»)
  const {hopSaved} = K;
  for (const [m, w] of [[119.6, '2 t'], [60, '1 t'], [75, '1 t 15 min'], [0.3, '1 min'], [27.2, '27 min'], [59.6, '1 t']]) t.eq(hopSaved(m), w, m + ' min: «' + w + '»');
  t.eq(hopSaved(75, true), '1 h 15 min', 'på engelsk: «1 h 15 min»');
  // 5. the crew's fatigue an hour at sea: one function for crewTick and the hop
  K.applyVessel();
  const c = {attr:{uth:2}}; const F = BOAT.fac || {};
  t.near(crewSeaFat(c, false, 0, false), 3 * 0.4 * (1.4 - 0.32) * ((BOAT.fx && BOAT.fx.fat) || 1) * (F.house === 'open' ? 1.1 : 1), 1e-9, 'seiling uten arbeid: ' + crewSeaFat(c, false, 0, false).toFixed(2) + ' i timen');
  t.near(crewSeaFat(c, true, 1, true) / crewSeaFat(c, false, 0, false), 2 * (1 / 0.4) * 1.25, 1e-9, 'fiske, fullt arbeid og natt: 6,25 ganger');

  // 6. what the others see (HO2): a report far from the last one is jumped, not glided to (PT_SNAP), so the boat goes out at the start
  // and comes in at the stop; nothing new in pos_put
  const {ptTake, PT_SNAP} = K, now = 5e6;
  ptTake({id:'hop1', at:now - 3000, x:100, y:100, hd:0, st:'sailing', v:8}, now - 3000);
  const T1 = ptTake({id:'hop1', at:now, x:100 + 2 * PT_SNAP, y:100, hd:0, st:'port', v:0}, now);
  t.eq(T1.off, null, 'et hopp på ' + 2 * PT_SNAP + ' km: de andre ser båten forsvinne og dukke opp ved målet, uten å gli dit');
  ptTake({id:'hop2', at:now - 3000, x:100, y:100, hd:0, st:'sailing', v:8}, now - 3000);
  const T2 = ptTake({id:'hop2', at:now, x:100.05, y:100, hd:0, st:'sailing', v:8}, now);
  t.ok(!!T2.off && T2.off.dur > 0, 'en vanlig rapport 50 m unna glir som før (kontroll av testen: ' + (T2.off ? Math.round(T2.off.dur) + ' ms' : 'ingen glidning') + ')');

  // 7. on a route with a checked way (Autonav 2.0, pl.b2; steg 145): the dry run goes along the bane by the bane's own speeds, so the minutes and the price
  // are those the trip takes when it is sailed. Asked every minute of the way: two legs with bends, a point the player drew between them, to a fishing stop
  { const FARB = K.get('FARB'), w0 = FARB.w, gc = K.groundCheck, fb = K.get('farbBoats'), hs = K.get('hsAt'), D = K.get('DYN').on, far = {x:9e6, z:9e6}, at = (x, z, r) => [far.x + x, far.z + z, r || 0], S7 = newState(); K.set('S', S7); K.ensureFleet(); const b = S7.boat;
    FARB.w = {land:() => 0, coast:() => [1e9, 0], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true}; K.set('groundCheck', () => null); K.set('hsAt', () => 0.5); K.get('DYN').on = false;
    try { b.type = 'sjark'; K.applyVessel(); let boats = []; K.set('farbBoats', () => boats);
      const bb = K.baneBoat('sjark', 8), B1 = K.baneBuild([at(0, 0), at(900, 0), at(900, 700), at(1700, 1100)], Object.assign({}, bb, {end:false})), B2 = K.baneBuild([at(1700, 1100), at(2500, 1100), at(2600, 300), at(4200, 200)], Object.assign({}, bb, {end:true}));
      const km = q => ({x:q[0] / 1000, y:q[1] / 1000}), make = () => { const pl = {wps:[Object.assign(km(at(1700, 1100)), {port:null, fish:0}), Object.assign(km(at(4200, 200)), {port:null, fish:2})], idx:0, speed:8}; K.planInto(pl, {pts:K.banePts(B2), bane:B2}, 1, 2); K.planInto(pl, {pts:K.banePts(B1), bane:B1}, 0, 1); S7.plan = pl; b.pos = km(at(0, 0)); b.status = 'sailing'; b.port = null; b.hopHold = null; S7.trail = []; return pl; };
      const pl = make(), T0 = S7.t, seen = []; let same = true;
      while (b.status === 'sailing' && S7.t - T0 < 200){ const was = JSON.stringify([S7.plan, b, S7.trail, S7.t]), q = K.hopRun(false); if (JSON.stringify([S7.plan, b, S7.trail, S7.t]) !== was) same = false; seen.push([S7.t, q.min, q.kr, q.why]); S7.t++; K.baneSail(pl, b, Infinity); }
      const T1 = S7.t, bad = seen.filter(r => r[3] || r[0] + r[1] !== T1);
      t.ok(b.status === 'fishing' && T1 - T0 > 15 && same, 'turen seilt til feltet på ' + (T1 - T0) + ' min, og regnestykket for hoppet endret verken båten, ruta eller sporet', [b.status, same]);
      t.eq(bad, [], 'tida hoppet sparer, er den turen tar, spurt hvert minutt på veien');
      // short stretches with a speed limit, inside one minute's way, and with the same speed on both sides of them: they are in the time too (Lindesnes, 31.12.2026:
      // 150 m at 5 knots was not seen from the ends of the minute, and the time was a minute short)
      { const f0 = K.get('fartAt'), Z = [400, 820, 1300, 1900, 2700, 3200, 3700]; try { K.set('fartAt', p => Z.some(z => Math.abs(p.x * 1000 - far.x - z) < 60) ? {kn:3} : null);
          const pz = make(), Tz = S7.t, sz = []; while (b.status === 'sailing' && S7.t - Tz < 200){ const q = K.hopRun(false); sz.push([S7.t, q.min]); S7.t++; K.baneSail(pz, b, Infinity); } const Te = S7.t;
          t.ok(Te - Tz > T1 - T0 + 3, 'med sju korte soner med 3 knop tar turen lenger', [Te - Tz, T1 - T0]); t.eq(sz.filter(r => r[0] + r[1] !== Te).map(r => [r[0] - Tz, r[0] + r[1] - Te]), [], 'og hoppet regner med dem, spurt hvert minutt'); } finally { K.set('fartAt', f0); } }
      // Short patches of head seas can slow her between two calm ends of a minute.
      { const dir = K.get('seaDirF'), calm = K.get('hsAt'), runs = K.FART.R, rough = [400, 820, 1300, 1900, 2700, 3200, 3700];
        try {
          K.FART.R = []; // The synthetic route lies outside all mapped speed limits.
          K.set('seaDirF', () => 1);
          K.set('hsAt', p => rough.some(x => Math.abs(p.x * 1000 - far.x - x) < 45) ? 5 : 0.5);
          const plan = make(), start = S7.t, estimates = [];
          const state = () => JSON.stringify([b, S7.plan, S7.trail, S7.t, Object.keys(S7), Object.keys(plan), Object.keys(plan.b2)]);
          let unchanged = true;
          while (b.status === 'sailing' && S7.t - start < 200){
            const before = state();
            estimates.push(K.hopRun(false).min);
            if (state() !== before) unchanged = false;
            S7.t++; K.baneSail(plan, b, Infinity);
          }
          const minutes = S7.t - start;
          t.ok(b.status === 'fishing' && minutes > T1 - T0, 'Short patches of head seas slow the trip', [minutes, T1 - T0]);
          t.eq(estimates, estimates.map((_, i) => minutes - i), 'Hopp includes the head seas in the time left at every minute');
          t.ok(unchanged, 'The estimate preserves the boat, plan, trail and clock without adding fields');
        } finally { K.set('hsAt', calm); K.set('seaDirF', dir); K.FART.R = runs; } }
      // in slices (steg 146): the card's own run hands the page over between them. The same answer as in one go, also when the clock goes on meanwhile and when her
      // trim runs out on the way, and everything in the game is as it was each time the page has it
      { const G = K.get('hopRunG'), A = K.get('hopRunA'), trim = on => { if (on){ S7.trim = {k:'turbo', t0:S7.t, until:S7.t + 7}; b.trim = {...S7.trim}; } else { delete S7.trim; delete b.trim; } K.applyVessel(); };
        for (const on of [false, true]) for (const bane of [true, false]){ trim(on); const pl = make(); pl.full = false; if (!bane) delete pl.b2; const all = () => JSON.stringify([S7.plan, b, S7.trail, S7.trim, S7.draftSpeed, K.get('BOAT').vmax]), was = all(), t0 = S7.t, one = K.hopRun(false), b20 = pl.b2;
          t.eq([all() === was, !!one.why, one.min > 10, one.trimMin], [true, false, true, on ? 7 : 0], 'i ett: ' + (bane ? 'langs banen' : 'mellom punktene') + (on ? ', finjusteringen går ut på veien' : ''));
          const g = G(() => true); let n = 0, kept = true, r, now = was;
          // (the clock goes on with two minutes at a time; at the tenth slice her trim runs out in the game too, as vesselStep ends it, and stays ended)
          while (!(r = g.next()).done){ n++; if (all() !== now || pl.b2 !== b20) kept = false; if (n === 3 || n === 6) S7.t += 2; if (on && n === 10){ S7.t = t0 + 7; K.get('trimEnd')(); now = all(); } if (n > 1000) break; } S7.t = t0;
          t.ok(kept && n === one.min + 0, 'i biter: spillet er som det var hver gang siden har det', [kept, n, one.min]); t.eq(r.value, one, 'og svaret er det samme'); trim(false); }
        // stopped half way, and the plan changed under it
        { const pl = make(), was = JSON.stringify([S7.plan, b]), g = G(() => true); g.next(); g.next(); g.return(); t.eq(JSON.stringify([S7.plan, b]), was, 'kortet lukket halvveis: alt som det var'); }
        { const pl = make(), g = G(() => true); g.next(); pl.idx++; const r = g.next(); t.eq([r.done, r.value, pl.idx], [true, {gone:true}, 1], 'ruta endret seg imens: ikke noe svar, og ingenting skrives tilbake'); }
        // (the sandbox's timers never fire: the page's turn between two slices is given here, and with a slice of 0 ms there is one every minute)
        { const sl = K.HOP.slice, st = K.get('setTimeout'); let turns = 0; K.set('setTimeout', f => { turns++; Promise.resolve().then(f); }); K.HOP.slice = 0;
          make(); t.eq(await A(), K.hopRun(false), 'kortets egen utregning gir det samme'); t.ok(turns > 5, 'og siden får slippe til imellom', turns); make(); let n = 0; t.eq(await A(() => ++n < 1), null, 'og slutter når kortet er lukket'); K.HOP.slice = sl; K.set('setTimeout', st); } }
      // the game taken over by another page or device while the run hands the page over: nothing is hopped here, and so nothing bought is used (hopPress tells hop_use only of a hop made; Codex, 02.01.2027)
      { const GO = K.get('hopGo'), sl = K.HOP.slice, st = K.get('setTimeout'), mn = K.get('mapNeed'); let n = 0, at = 0, k = 'lost'; K.set('mapNeed', async () => {}); K.set('setTimeout', f => { if (++n === at) globalThis.TAB = {[k]:true}; Promise.resolve().then(f); }); K.HOP.slice = 0;
        try { make(); const all = () => JSON.stringify([S7.plan, b.pos, b.status, b.heading]), q = await GO(true, null); t.ok(!q.why && b.status === 'fishing' && n > 5, 'hoppet i biter: hun er fremme', [q.why, n]); const last = n;
          for (k of ['lost', 'held']) for (at of [2, last]){ make(); const was = all(); n = 0; const r = await GO(true, null); t.ok(/annet sted/.test((r.why || [''])[0]) && all() === was && n >= at, 'spillet tatt over av en annen side midt i utregningen (' + k + ', bit ' + at + ' av ' + last + '): ikke noe hopp her', [r.why, n]); delete globalThis.TAB; } }
        finally { delete globalThis.TAB; K.HOP.slice = sl; K.set('setTimeout', st); K.set('mapNeed', mn); } }
      // the hop itself: at the stop, heading as the bane ends, the bane's points one in 250 m in the trail
      const p2 = make(), q2 = K.hopRun(false), n2 = p2.wps.length; K.hopDo(q2);
      t.ok(b.status === 'fishing' && Math.hypot(b.pos.x - km(at(4200, 200)).x, b.pos.y - km(at(4200, 200)).y) < 1e-6 && Math.abs(b.heading - K.baneAt(B2, B2.len).psi) < 1e-6, 'hoppet setter henne på feltet, med kursen banen ender i', b.pos);
      t.ok(S7.trail.length > 3 && S7.trail.length < n2, 'sporet har banens punkter som når hun seiler, ett hver 250 m', [S7.trail.length, n2]);
      // a vessel that has come to lie at the stop: she is set down on her own way short of it, clear of the other, and it still counts as the stop
      const ship = {t:1, x:at(4200, 200)[0], z:at(4200, 200)[1], l:8, w:3, ux:1, uz:0}; make(); boats = [ship]; FARB.w = null; const q3 = K.hopRun(false), to = Object.assign({port:null}, km(at(4200, 200))); K.hopDo(q3);
      const d3 = Math.hypot(b.pos.x - to.x, b.pos.y - to.y) * 1000;
      t.ok(b.status === 'fishing' && d3 > 8 && d3 < 40 && !K.farbPose(b.pos.x * 1000, b.pos.y * 1000, b.heading, K.farbBoat('sjark'), S7.t / 60, {m:FARB.side, boats:true, trafficOnly:true}), 'ligger det et fartøy på plassen, settes hun på sin egen vei rett ved, klar av det', d3);
      make(); boats = Array.from({length:12}, (_, i) => ({t:1, x:ship.x - i * 14, z:ship.z, l:8, w:3, ux:1, uz:0})); K.hopDo(K.hopRun(false)); t.near(Math.hypot(b.pos.x - to.x, b.pos.y - to.y), 0, 1e-9, 'og er det ingen plass innen ' + HOP.near + ' m, leveres hoppet på selve stoppet, som før');
    } finally { FARB.w = w0; K.set('groundCheck', gc); K.set('farbBoats', fb); K.set('hsAt', hs); K.get('DYN').on = D; } }
}
