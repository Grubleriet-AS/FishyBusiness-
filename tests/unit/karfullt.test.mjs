// Tilbakemelding #1248 (15.12.2026): on the snekke, hauling line with a hired hand, the bleeding tub filled, the haul stopped to gut,
// and nobody bled or gutted: the haul stood still for good. Stopped to gut, only those under 85 % tired went on deck (13-work.js
// workAssign), and on an open boat nobody rests at sea (04-crew.js: no bunks), so with the hand worn out and the skipper low on energy
// nobody stood at the table, deckHands() was 0, fish() lifted the stop and set it again each minute, and the gear was never hauled on.
// Now, with the line half in, the least tired goes, worn out or not, as at the hauler. Jigging, nothing hangs, and nothing is changed.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign, deckHands, deckPending, deckMinute, tubCap, fish} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  // the haul itself is not run here: fish() hands the minute to gearOpMinute once the deck is done, and that is what is counted
  let hauled = 0; K.set('gearOpMinute', () => { hauled++; });
  const hand = f => { const c = Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:f, morale:62, traits:[], st:'haling', hab:{}}); c.id = 'kf1'; return c; };
  const sea = (fat, energy, gop, ord) => { S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = 'snekke'; applyVessel(); S.crew = fat == null ? [] : [hand(fat)];
    if (ord && S.crew[0]) S.crew[0].ord = {k:'hvil', til:S.t + 600};
    b.status = 'fishing'; b.port = null; b.gop = gop ? {kind:'line', op:'haul', auto:false} : null; b.deckStop = true; b.deckEnd = null; b.fishUntil = null; b.gear = true; b.anch = false; b.ice = 300; b.lieHelm = null;
    S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; S.energy = energy; S.mySt = 'haling'; S.equip = Object.assign({}, S.equip, {jukse:0}); W.jigActive = false;
    S.settings.gut = true; S.settings.ice = true; S.meal = null; hauled = 0;
    S.hold = [{sp:'torsk', cls:1, kg:tubCap() + 5, n:50, bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true}]; };
  // the game's minute, as far as the deck and the haul go: each stands where the minute before put him, the deck works, then fish()
  const work = m => { for (let i = 0; i < m; i++){ S.t++; const A = workAssign(); for (const p of A){ if (p.c) p.c.st = p.st; else S.mySt = p.st; } deckMinute(); fish(S.t / 60, 4, 0.3); } };
  for (const [what, fat, energy, ord] of [
    ['leid mann utslitt (90), skipper med 10 % energi', 90, 10],
    ['leid mann utslitt (95), skipper med 5 % energi', 95, 5],
    ['leid mann hviler på ordre, skipper med 10 % energi', 40, 10, true],
    ['alene om bord med 10 % energi', null, 10]]){
    sea(fat, energy, true, ord); const p0 = deckPending();
    S.t++; t.ok(deckHands() > 0, 'line halvveis, ' + what + ': noen står ved bordet eller isen når karet er fullt', workAssign().map(p => p.st));
    work(240); t.ok(deckPending() < 0.5, 'line halvveis, ' + what + ': karet blir tømt (' + Math.round(p0) + ' kg før, ' + deckPending().toFixed(1) + ' etter fire timer)');
    t.ok(!b.deckStop && hauled > 0, 'line halvveis, ' + what + ': stoppen er over, og trekket går videre (' + hauled + ' minutter trukket)');
  }
  // jigging, with nothing half in: as before, the worn out are not sent to the table (nothing hangs there: the stop is lifted)
  sea(90, 10, false); S.t++; t.eq(deckHands(), 0, 'jukse, utslitt mann og skipper med 10 % energi: som før, ingen sendes til bordet');
  // as before: a fresh hand and a rested skipper both go on deck when stopped to gut
  sea(10, 90, true); S.t++; { const A = workAssign(); t.eq(A.filter(p => p.st === 'sloy' || p.st === 'is').length, 2, 'uthvilte: begge på dekk som før', A.map(p => p.st)); }
}
