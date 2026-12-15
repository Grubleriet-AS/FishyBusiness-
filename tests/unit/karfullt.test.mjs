// Tilbakemelding #1248 (15.12.2026): on the snekke, hauling line with a hired hand, the bleeding tub filled, the haul stopped to gut,
// and nobody bled or gutted: the haul stood still for good. Stopped to gut, only those under 85 % tired went on deck (13-work.js
// workAssign), and on an open boat nobody rests at sea (04-crew.js: no bunks), so with the hand worn out and the skipper low on energy
// nobody stood at the table, deckHands() was 0, fish() lifted the stop and set it again each minute, and the gear was never hauled on.
// Now the least tired goes, worn out or not, as at the hauler.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign, deckHands, deckPending, deckMinute, tubCap} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  const hand = f => { const c = Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:f, morale:62, traits:[], st:'haling', hab:{}}); c.id = 'kf1'; return c; };
  const sea = (fat, energy, gop, ord) => { S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = 'snekke'; applyVessel(); S.crew = fat == null ? [] : [hand(fat)];
    if (ord && S.crew[0]) S.crew[0].ord = {k:'hvil', til:S.t + 600};
    b.status = 'fishing'; b.port = null; b.gop = gop ? {kind:'line', op:'haul', auto:false} : null; b.deckStop = true; b.deckEnd = null; b.gear = true; b.anch = false; b.ice = 300; b.lieHelm = null;
    S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; S.energy = energy; S.mySt = 'haling'; S.equip = Object.assign({}, S.equip, {jukse:0}); W.jigActive = false;
    S.settings.gut = true; S.settings.ice = true; S.meal = null;
    S.hold = [{sp:'torsk', cls:1, kg:tubCap() + 5, n:50, bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true}]; };
  // the deck's minutes: each stands where the minute before put him, and the deck works what they do
  const work = m => { for (let i = 0; i < m; i++){ S.t++; const A = workAssign(); for (const p of A){ if (p.c) p.c.st = p.st; else S.mySt = p.st; } deckMinute(); } };
  for (const [what, fat, energy, gop, ord] of [
    ['line halvveis, leid mann utslitt (90), skipper med 10 % energi', 90, 10, true],
    ['line halvveis, leid mann utslitt (95), skipper med 5 % energi', 95, 5, true],
    ['line halvveis, leid mann hviler på ordre, skipper med 10 % energi', 40, 10, true, true],
    ['line halvveis, alene om bord med 10 % energi', null, 10, true],
    ['jukse, leid mann utslitt (90), skipper med 10 % energi', 90, 10, false]]){
    sea(fat, energy, gop, ord); const p0 = deckPending();
    S.t++; t.ok(deckHands() > 0, what + ': noen står ved bordet eller isen når karet er fullt', workAssign().map(p => p.st));
    work(240); t.ok(deckPending() < 0.5, what + ': karet blir tømt (' + Math.round(p0) + ' kg igjen før, ' + deckPending().toFixed(1) + ' etter fire timer)');
  }
  // as before: a fresh hand and a rested skipper both go on deck when stopped to gut
  sea(10, 90, true); S.t++; { const A = workAssign(); t.eq(A.filter(p => p.st === 'sloy' || p.st === 'is').length, 2, 'uthvilte: begge på dekk som før', A.map(p => p.st)); }
}
