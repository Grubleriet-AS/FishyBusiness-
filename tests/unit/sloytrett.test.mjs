// Tilbakemelding #1099 (19.12.2026): on a sjark with the energy nearly out and the bleeding tub full after hauling line, nobody gutted,
// while the screen said the catch was being gutted. Stopped to gut (b.deckStop), only those under 85 % tired came to the table
// (13-work.js workAssign), so with you under 15 % energy and the hand worn out too, nobody went; fish() saw no hands, said «Ferdig på
// dekk», found the tub full again and stopped again, every minute, and the tub was never emptied. A break at sea gives no rest (only
// the bunk does), so the stop lasted until you fell asleep. Now you go to the table, tired or not, as you stand at the rail tired or
// not (juksalene.test.mjs): your energy has its own rule (slower under 25 %, asleep at 0).
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign, deckHands, deckPending, tubCap} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  S.lang = 'no'; S.tut = 0; S.crew = []; S.me = S.cur; b.type = 'sjark'; applyVessel();
  const calls = []; K.get('hooks').onDeck = k => calls.push(k);
  const hand = fat => Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:fat, morale:62, traits:[]});
  const full = (energy, crew) => { b.status = 'fishing'; b.port = null; b.gop = null; b.deckStop = false; b.deckEnd = null; b.gear = true; b.anch = false;
    S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; S.energy = energy; W.jigActive = false; S.crew = crew; b.fishUntil = S.t + 600; calls.length = 0;
    S.hold = [{sp:'torsk', cls:K.get('SPECIES').torsk.ref, kg:tubCap() + 10, n:50, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}]; };
  for (const [e, crew, what] of [[10, [], 'alene, energi 10'], [10, [hand(90)], 'energi 10, dekksmannen 90 % sliten'], [3, [hand(95)], 'energi 3, dekksmannen 95 % sliten']]){
    full(e, crew); const kg0 = deckPending();
    for (let m = 0; m < 10; m++){ S.t++; K.fish(0, 5, 0.5); K.deckMinute(); }
    t.ok(deckHands() > 0, what + ': stoppet for å sløye står noen ved bordet', workAssign().map(p => [p.c ? 'mann' : 'du', p.st, p.why]));
    t.ok(deckPending() < kg0 - 1, what + ': karet tømmes (' + kg0.toFixed(0) + ' kg → ' + deckPending().toFixed(0) + ' kg på ti minutter)', deckPending());
    t.ok(calls.filter(k => k === 'stop').length === 1 && !calls.includes('go'), what + ': «karet er fullt» sies én gang, ingen «ferdig på dekk» før det er gjort', calls.join(','));
  }
  // the stop before leaving the grounds (05-vessels.js fish, deckFirst: alone with fish in the tub when the time is up) is not a full
  // tub: worn out, you leave the grounds with it ungutted as before, and the gutting waits (the kontroll on PR #853)
  full(10, []); S.hold[0].kg = 40; b.fishUntil = S.t; S.settings.deckFirst = true;
  const ends = []; K.set('endFishing', why => { ends.push(why); b.status = 'sailing'; });   // (the route home needs the map, not loaded here)
  for (let m = 0; m < 3 && b.status === 'fishing'; m++){ S.t++; K.fish(0, 5, 0.5); K.deckMinute(); }
  t.ok(ends.join() === 'done' && !b.deckStop && !b.deckEnd && deckPending() > 30, 'utslitt alene når tida er ute: går fra feltet med fisken usløyd som før', [ends, b.deckStop, b.deckEnd, deckPending().toFixed(0)]);
  // not stopped: a worn-out hand may still take a breather while the tub fills (the 85 % rule as before)
  full(80, [hand(95)]); S.hold[0].kg = 20; S.t++; const A = workAssign();
  t.ok(A.some(p => p.c && p.st === 'pause'), 'ikke stoppet: den utslitte tar en pust i bakken som før', A.map(p => [p.c ? 'mann' : 'du', p.st]));
}
