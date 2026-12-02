// The jigging reels (02.12.2026, Julian's save 27.11.2026): eleven reels at tier 3 bought for a kyst21 that takes eight, and three of them
// paid back twice for their tiers when they went ashore. The buy gate counts the reels being fitted (tilbakemelding 377), a reel fitted
// past her places is paid back (06-services.js finishJob), and the reels a boat has no room for go ashore at their plain price with their
// tiers paid once (core/10-gear.js jigAshore, ui/11-boot.js).
export default function (t){
  const K = t.K, E = K.EQUIP, T = E.jukseLv.tiers;
  const setup = type => { const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.boat.status = 'port'; S.jobs = []; S.equip.jukse = 0; return S; };
  // 1. the gate: five aboard and three being fitted on a boat that takes eight, the ninth is refused; with two being fitted it is not
  let S = setup('kyst21'); const mx = K.VESSELS.kyst21.jukseMax;
  S.equip.jukse = 5; S.jobs = [1, 2, 3].map(() => ({kind:'fit', k:'jukse', kr:E.jukse.price, h:1}));
  t.ok(mx === 8 && !!K.buyGate('equip', 'jukse'), 'porten: fem om bord og tre under montering på en båt med plass til åtte, den niende nektes');
  S.jobs.pop(); t.eq(K.buyGate('equip', 'jukse'), null, 'porten: med to under montering kan den åttende kjøpes');
  // 2. a reel fitted past her places is paid back, not fitted
  S = setup('kyst21'); S.equip.jukse = mx; S.cash = 0; K.finishJob({kind:'fit', k:'jukse', kr:70000, h:1});
  t.ok(S.equip.jukse === mx && Math.round(S.cash) === 70000, 'monteringen: en maskin over plassen betales tilbake med det den kostet', {n:S.equip.jukse, cash:S.cash});
  // 3. ashore: Julian's eight reels at tier 3 on the sjark (five places): three go, each at its price and its two tiers, once
  const max = K.VESSELS.sjark.jukseMax, a = K.jigAshore('sjark', 8, 3), each = E.jukse.price + T[1].kr + T[2].kr;
  t.eq(a.over, 8 - max, 'i land: maskinene over plassen');
  t.eq(a.tierKr + a.reelKr, (8 - max) * each, 'i land: hver maskin med det den kostet, trinnene én gang (' + each + ' kr)');
  t.ok(a.tierKr + a.reelKr === 210000 && a.lv === 3, 'i land: Julians tre maskiner gir 210 000 kr, ikke 318 000, og trinn 3 står', a);
  // a tier that gives nothing at the new count is paid back for every reel, and the reels over at price and the tiers they keep
  const b = K.jigAshore('kyst15', 8, 3), m15 = K.VESSELS.kyst15.jukseMax, useless = T[1].tend >= m15 ? T[2].kr * 8 : 0;
  t.eq(b.tierKr + b.reelKr, useless + (8 - m15) * (E.jukse.price + (b.lv >= 2 ? T[1].kr : 0) + (b.lv >= 3 ? T[2].kr : 0)), 'i land: kyst15 fra åtte til fire, de unyttige trinnene for alle og resten for dem som går', b);
  t.eq(K.jigAshore('sjark', 3, 2).tierKr + K.jigAshore('sjark', 3, 2).reelKr, 0, 'ingenting tilbake når det er plass');
}
