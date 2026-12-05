// Tilbakemelding #415 (25.11.2026): alone aboard the trebåt with two jigging reels, the boat stopped to gut with the bleeding tub full and
// never fished again; «Fisk videre» was undone the next minute. Alone and tired (energy under 15 %), nobody went to the table (13-work.js
// workAssign: the deck takes only those under 0.85 tired), so the tub stayed full, fish() cleared the stop for want of hands and set it
// again for the full tub, every minute. A break at sea gives no rest (15-energy.js restRate), so it never ended until the skipper fell
// asleep. Alone, you see to the catch yourself, tired or not, as you stand at the rail tired or not (juksalene.test.mjs, feedback #4).
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  // (no map in the unit tests: a little cod everywhere, no rules, no swell)
  K.set('ruBlockMsg', () => null); K.set('recCatch', () => {}); K.set('biteF', () => 1); K.set('motionHere', () => ({f:1})); K.set('coldPen', () => 0);
  K.set('density', sp => sp === 'torsk' ? 0.05 : 0); K.set('luck', () => 1); K.set('skreiShare', () => 0);
  K.ensureFleet();
  const sea = energy => { S.lang = 'no'; S.tut = 0; S.crew = []; S.me = S.cur; b.type = 'trebat'; K.applyVessel();
    b.status = 'fishing'; b.port = null; b.gop = null; b.deckStop = true; b.deckEnd = null; b.gear = true; b.anch = false; b.ice = 100; b.lieHelm = null; b.fishUntil = null;
    S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; S.energy = energy; S.mySt = 'pause'; S.meal = null;
    S.equip = Object.assign({}, S.equip, {jukse:2, jukseLv:1}); K.applyVessel(); W.jigActive = false; S.settings.gut = true; S.settings.ice = true;
    S.hold = [{sp:'torsk', cls:1, kg:K.tubCap(), n:20, bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true}]; };
  // the game's minute for the work, the deck and the fishing (05-vessels.js vesselStep), with the energy held where it is
  const mins = m => { let fished = 0; for (let i = 0; i < m; i++){ S.t++; const A = K.workMinute(); K.holdMinute(S.t / 60, b.pos); K.fish(S.t / 60, 4, 0.3);
    if (!b.deckStop && (A || []).some(p => !p.c && p.st === 'fiske')) fished++; } return fished; };
  for (const e of [40, 12, 3]){
    sea(e); const p0 = K.deckPending(), f = mins(90);
    t.ok(K.deckPending() < p0 - 20 && f > 30, 'alene på trebåten med to juksamaskiner, energi ' + e + ' %, karet fullt: fangsten sløyes og fisket går videre (' + p0.toFixed(0) + ' → ' + K.deckPending().toFixed(0) + ' kg igjen, fisket ' + f + ' av 90 min)');
  }
  // «Fisk videre» with the tub full, tired: the deck gets seen to, and the fishing goes on after
  sea(10); b.deckStop = false; const f = mins(90);
  t.ok(f > 30, '«Fisk videre» alene og sliten med fullt kar: fisket går videre etter sløyingen (fisket ' + f + ' av 90 min)');
}
