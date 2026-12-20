// The line against the jig (docs/planer/line-og-15-meteren.md, issue #870, 19.12.2026; Jonas: «100%»): measured at the best place within
// 20 km of five harbours, the line gave 10-35 % of the jig's kroner an hour of work. V1 A: the coastal line takes twice as much a hook
// (GEAR.line.q 0.045 -> 0.09) and a tub is hauled in half the time (GEAR.line.haul 25/700 -> 12.5/700 min a hook). V4 A: the second
// man at the line hauler gives 60 % (30 % before; the nets' 40 % and the pots' 30 % stand), and the 15 m coastal vessel takes 45 tubs
// (33). The autoline is held where it was calibrated: AUTOQ is reckoned against the coastal line's q, so it halves as q doubles.
export default function (t){
  const K = t.K, {GEAR, VESSELS} = K, S = K.newState(); K.set('S', S);
  t.eq(GEAR.line.q, 0.09, 'kystlina tar 0,09 per 100 krok (dobbelt av 0,045)');
  t.near(GEAR.line.q * K.AUTOQ, 9.6 * 0.032 * 0.615, 1e-12, 'autolina: q × AUTOQ er som kalibrert (9,6 × 0,032 × 0,615)');
  const B = K.BOAT;   // (each file has a context of its own, run.mjs: nothing to put back)
  K.set('hasHauler', () => true); K.set('coldPen', () => 0); S.equip = {};
  const team = n => K.set('workTeam', () => ({n, sum:n, eff:1, crew:[], me:true}));
  const line = {kind:'line', op:'haul', hooksPer:600}, garn = {kind:'garn', op:'haul'}, teine = {kind:'teine', op:'haul'};
  { Object.assign(B, VESSELS.sjark); team(1);
    t.near(K.gopUnitMin(line, 0, 0), 12.5 / 700 * 600, 1e-9, 'en stamp hyseline trekkes på 10,7 min (21,4 før)');
    t.near(K.gopUnitMin({kind:'line', op:'set', hooksPer:600}, 0, 0), 5 * 600 / 700, 1e-9, 'settingen av en stamp er som før (4,3 min)');
    Object.assign(B, VESSELS.kyst15); const one = K.gopUnitMin(line, 0, 0); team(2);
    t.near(one / K.gopUnitMin(line, 0, 0), 1.6, 1e-9, 'to ved linehaleren på 15-meteren: 60 % raskere (30 % før)');
    t.near(K.gopUnitMin({kind:'line', op:'set', hooksPer:600}, 0, 0), 5 * 600 / 700 / 1.3, 1e-9, 'to som setter line: 30 % som før (3,3 min per stamp), 60 % gjelder bare trekket');   // (the cross-check of 5a5f3d054)
    team(3); t.near(K.gopUnitMin(garn, 0, 0), 4 / 1.4, 1e-9, 'garna: to som trekker gir 40 %, som før');
    Object.assign(B, VESSELS.kyst21); team(3); t.near(K.gopUnitMin(teine, 0, 0), 1.2 / 1.6, 1e-9, 'teinene: 30 % per mann til, som før');
  }
  // the plan's own estimate of a tub hauled (DRP2.work.trekk.line, 06g-plan2.js: planDay sets the day's hours by it) follows the gear's
  // pace: within a tenth of a tub of haddock line hauled by one hand with the hauler (found by the cross-check of PR #871)
  { const real = GEAR.line.haul * K.LINE_KINDS.hyse.hooks / 60, plan = K.DRP2.work.trekk.line;
    t.ok(Math.abs(plan / real - 1) <= 0.1, 'driftsplanens anslag for en stamp trukket (' + (plan * 60).toFixed(1) + ' min) følger redskapets ' + (real * 60).toFixed(1) + ' min'); }
  t.eq(VESSELS.kyst15.gearMax.stamp, 45, '15-meteren tar 45 stamper');
  t.eq([VESSELS.sjark, VESSELS.breisjark, VESSELS.kyst21].map(v => v.gearMax.stamp), [24, 33, 33], 'havsjarken, breisjarken og 21-meteren som før');
  t.eq(VESSELS.kyst15.gearMax.garn, 160, '15-meterens garn som før');
}
