// Tilbakemelding #1099: alone aboard the sjark with the energy nearly out, the bleeding tub full after a line was hauled: the fishing
// and the haul stopped to gut (05-vessels.js fish, deckStop) and the toast said «you gut and ice the catch», but nobody went to the
// table. The stop rule in 13-work.js workAssign sent only those under 0.85 tired, so at 15 % energy or less you stayed on a break, a
// break at sea gives no rest (15-energy.js restRate), and the deck waited until you fell asleep at 0. Now, stopped to gut with nobody at
// the table or the ice, the least tired awake goes, worn out or not, as you stand at the rail alone (tests/unit/juksalene.test.mjs).
// Seen red 14.12.2026 against the working branch before the fix: at 10 % and 3 % energy you were on a break and deckHands() was 0.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign, deckHands, deckPending, tubCap, fish} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  S.lang = 'no'; S.tut = 0; S.crew = []; S.me = S.cur; b.type = 'sjark'; applyVessel();
  const stopped = energy => {
    b.status = 'fishing'; b.port = null; b.anch = false; b.gear = true; b.deckEnd = null; b.fishUntil = null;
    // a line half hauled, stopped with the tub full
    b.gop = {op:'haul', kind:'line', sid:'s1', n:2, done:1, prog:0, kg:0, rel:0, dead:0};
    S.sets = [{id:'s1', vid:S.cur, kind:'line', n:2}];
    b.deckStop = true; S.plan = null; S.jobs = []; S.sleep = null; S.rest = null; S.energy = energy; S.mySt = 'pause'; W.jigActive = false;
    S.settings.gut = true; S.settings.ice = true; b.gutAboard = true; b.ice = 200;
    S.hold = [{sp:'torsk', cls:K.SPECIES.torsk.ref, kg:tubCap() + 20, n:40, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}];
  };
  for (const e of [60, 20, 10, 3]){
    stopped(e); S.t++;
    const me = workAssign().find(p => !p.c);
    t.ok(me && (me.st === 'sloy' || me.st === 'is'), 'alene, karet fullt etter lina, energi ' + e + ' %: du sløyer', me && me.st);
    t.ok(deckHands() > 0, 'alene, energi ' + e + ' %: noen på dekk (deckHands ' + deckHands() + ')');
    // the stop holds while the deck is worked: no «Ferdig på dekk» every minute with the tub still full
    const n0 = S.log.length; fish(S.t / 60, 3, 0.3);
    t.ok(b.deckStop && deckPending() > 0.5 && !S.log.slice(n0).some(l => /Ferdig på dekk/.test(l.no)), 'alene, energi ' + e + ' %: stoppet for å sløye til karet er tatt unna, uten «Ferdig på dekk»');
  }
  // asleep (energy 0): nobody on deck, as 15-energy.js says
  stopped(0); S.sleep = {until:S.t + 480}; S.t++;
  t.ok(!workAssign().some(p => !p.c), 'alene og sovnet: ikke på dekk');
  S.sleep = null; S.hold = []; b.gop = null; b.deckStop = false; S.sets = [];
}
