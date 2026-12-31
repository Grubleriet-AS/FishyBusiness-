// The steady list from what is stowed aboard (discord:6, 30.12.2026): each kind of gear is reckoned at one place (STAB_AT), so a boat with
// all the gear she has room for lay over all the time, the breisjark 11 degrees to port and the new hurtigsjark 6 to starboard. A crew
// stows and ballasts so she lies near upright: the fish in the hold, the gear, the helm and those resting give at most some 2 degrees together, still to the
// side they stand on. What moves while they work (the pull in the hauler, the tub on deck, a person at the rail) heels her as before.
export default function (t){
  const K = t.K, DEG = 180 / Math.PI; K.set('S', K.newState()); const S = K.get('S'); let n = 0;
  for (const ty of Object.keys(K.VESSELS).filter(k => K.STAB_AT[k])){
    S.boat.type = ty; K.applyVessel(); const m = K.get('BOAT').gearMax || {}, W = K.STAB_W;
    const net = (m.garn || 0) * W.net, tub = (m.stamp || 0) * W.tub, pot = (m.teine || 0) * W.potBig;
    for (const [hva, gp] of [['bare garn', {net}], ['bare stamper', {tub}], ['alt redskapet', {net, tub, pot}]]) for (const crew of [['ror'], ['ror', null]]){
      const gear = Object.values(gp).reduce((a, v) => a + v, 0); if (!gear) continue; n++;
      const St = K.stabOf(ty, {hold:0, deck:0, gear, gp, crew});
      t.ok(Math.abs(St.list) * DEG <= 2.01, ty + ': ' + hva + ' om bord, ' + crew.length + ' om bord, slagside ' + (St.list * DEG).toFixed(1) + '° (høyst 2°)');
    }
  }
  t.ok(n > 40, 'båter og laster prøvd: ' + n);
  const FOR = [['teinekat', {gear:200, gp:{tub:200}, crew:['ror']}, -0.724], ['kyst15', {gear:1125, gp:{tub:1125}, crew:['ror']}, -0.755], ['kyst15', {gear:1440, gp:{net:1440}, crew:['ror']}, 0.644],
    ['kyst21', {gear:825, gp:{tub:825}, crew:['ror']}, -0.746], ['garnsjark', {gear:500, gp:{tub:500}, crew:['ror']}, 1.724], ['hurtigsjark', {gear:12, gp:{kit:12}, crew:['ror']}, 0.526]];
  const L = (ty, o) => K.stabOf(ty, Object.assign({hold:0, deck:0, gear:0}, o)).list * DEG;
  // the side is still the gear's, and more gear is more list
  { const a = L('breisjark', {gear:180, gp:{net:180}}), b = L('breisjark', {gear:900, gp:{net:900}}); t.ok(b < a && a < 0, 'breisjark: garna om babord gir fortsatt litt slagside dit (' + a.toFixed(2) + '° → ' + b.toFixed(2) + '°)'); }
  { const a = L('sjarkny', {gear:540, gp:{net:540}}); t.ok(a > 0.5, 'sjarkny: garna om styrbord gir litt slagside dit (' + a.toFixed(2) + '°)'); }
  // the fish in the hold is stowed too (the pot catamaran has her three tubs to port of the middle line): empty deck and all the gear, half
  // full and full
  for (const ty of Object.keys(K.VESSELS).filter(k => K.STAB_AT[k])){
    S.boat.type = ty; K.applyVessel(); const m = K.get('BOAT').gearMax || {}, W = K.STAB_W, gp = {net:(m.garn || 0) * W.net, tub:(m.stamp || 0) * W.tub, pot:(m.teine || 0) * W.potBig, kit:4 * W.kit};
    const gear = Object.values(gp).reduce((a, v) => a + v, 0), cap = K.VESSELS[ty].holdCap, v = [];
    for (const f of [0.5, 1]) for (const g of [0, 1]) v.push(L(ty, {hold:cap * f, gear:g * gear, gp:g ? gp : {}, crew:['ror', null]}));
    t.ok(v.every(x => Math.abs(x) <= 2.01), ty + ': halvt og fullt rom, tomt dekk og alt redskapet, slagside ' + v.map(x => x.toFixed(1)).join(', ') + '° (høyst 2°)');
  }
  // under the limit nothing is changed: the numbers from before the change (ad62e0969)
  for (const [ty, o, was] of FOR) t.near(L(ty, o), was, 0.002, ty + ' ' + JSON.stringify(o) + ': under 2° som før');
  // the gear to port and the pull in the hauler to starboard: the pull moves her as much as with nothing on deck (within the little the
  // gear's weight takes), and never further over than it does alone
  for (const [ty, net] of [['breisjark', 900], ['sjark', 360], ['garnsjark', 720]]){
    const g = {gear:net, gp:{net}}, g0 = L(ty, g), gp1 = L(ty, {...g, pull:300}), p1 = L(ty, {pull:300});
    t.ok(g0 < 0 && p1 > 0 && gp1 < p1 && Math.abs((gp1 - g0) / p1 - 1) < 0.15, ty + ': 300 kg i haleren flytter henne ' + (gp1 - g0).toFixed(2) + '° med garna på babord, ' + p1.toFixed(2) + '° uten, og ender på ' + gp1.toFixed(2) + '°');
  }
  // the work heels her as before: the numbers from before the change
  t.near(L('sjark', {pull:200, crew:['haling']}), 3.066, 0.01, 'sjark: 200 kg i haleren krenger henne som før');
  t.near(L('plastsjark', {deck:300}), 3.778, 0.01, 'plastsjark: karet på dekk krenger henne som før');
}
