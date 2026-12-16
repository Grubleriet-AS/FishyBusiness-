// Tilbakemelding #1099 (16.12.2026): on the sjark after hauling the line, with your energy nearly gone and the hand worn out, the
// bleeding tub was full and the fishing stopped «to gut and ice», but nobody gutted: everyone over 0.85 tired was left out of «all hands
// on deck» (13-work.js workAssign, ctx.stop), and a break at sea on an open boat gives no rest (04-crew.js crewTick, 15-energy.js
// restRate), so it stood for good while the line said the catch was being gutted (05-vessels.js: deckStop flipped stop and go each
// minute with nobody at the table, deckHands). Now the least tired of those awake goes, worn out or not, as the freight on the quay and
// the jig alone do. A rest on order is still left out.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign, deckHands} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  let hn = 0; const hand = fat => { const c = Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:fat, morale:62, traits:[], st:'pause', hab:{}}); c.id = 'kx' + (++hn); delete c.mate; delete c.sk; return c; };
  const lot = kg => ({sp:'torsk', cls:1, kg, n:Math.round(kg / 3), bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true});
  const sit = (type, energy, fats, o) => { o = o || {}; S.t = 20 * 1440 + 10 * 60; S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = type; applyVessel(); hn = 0; S.crew = fats.map(hand);
    b.status = 'fishing'; b.port = null; b.gop = null; b.deckStop = true; b.gear = true; b.anch = false; b.ice = 500; b.lieHelm = null;
    S.plan = null; S.jobs = []; S.sleep = o.asleep ? {until:S.t + 100000} : null; S.rest = null; S.energy = energy; S.mySt = 'pause'; S.myPost = null; S.meal = null;
    S.equip = Object.assign({}, S.equip, {jukse:0}); W.jigActive = false; S.settings.gut = true; S.settings.ice = true; S.hold = [lot(150)]; };
  const mins = m => { let A = []; for (let i = 0; i < m; i++){ S.t++; A = workAssign(); for (const p of A){ if (p.c){ p.c.st = p.st; p.c.why = p.why; } else S.mySt = p.st; } } return A; };
  const at = A => A.map(p => (p.c ? p.c.id : 'me') + ':' + p.st).join(' ');
  const deck = A => A.filter(p => p.st === 'sloy' || p.st === 'is');
  for (const type of ['sjark', 'trebat', 'plastsjark']){
    // you nearly out of energy (12 %) and the hand worn out (the report): someone guts, the least tired first
    sit(type, 12, [92]); let A = mins(10);
    t.ok(deck(A).length > 0 && deckHands() > 0, type + ', du på 12 % energi og dekksmannen på 92: noen sløyer når fisket står for å sløye', at(A));
    t.ok(deck(A).some(p => !p.c), type + ', du minst sliten (12 % energi mot 92): du går til bordet', at(A));
    sit(type, 4, [88]); A = mins(10);
    t.ok(deck(A).some(p => p.c), type + ', dekksmannen minst sliten (88 mot 96): han går til bordet', at(A));
    // alone, worn out
    sit(type, 10, []); A = mins(10); t.ok(deck(A).length === 1, type + ', alene på 10 % energi: du sløyer', at(A));
    // you asleep, two worn-out hands: one goes
    sit(type, 0, [95, 91], {asleep:true}); A = mins(10); t.ok(deck(A).length >= 1, type + ', du sover og to utslitte: én sløyer', at(A));
    // a rest on order is still out of it
    sit(type, 90, [95]); S.crew[0].ord = {k:'hvil', til:S.t + 1000}; A = mins(5);
    t.ok(!deck(A).some(p => p.c), type + ', hvil på ordre: står utenfor også nå', at(A));
    // rested: as before, all hands on deck
    sit(type, 90, [20]); A = mins(5); t.eq(deck(A).length, 2, type + ', uthvilte: begge på dekk som før (' + at(A) + ')');
  }
  S.crew = []; b.deckStop = false; S.hold = [];
}
