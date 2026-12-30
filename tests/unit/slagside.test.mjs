// The steady list from what is stowed aboard (discord:6, 30.12.2026): each kind of gear is reckoned at one place (STAB_AT), so a boat with
// all the gear she has room for lay over all the time, the breisjark 11 degrees to port and the new hurtigsjark 6 to starboard. A crew
// stows and ballasts so she lies near upright: the gear, the helm and those resting give at most some 2 degrees together, still to the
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
  const L = (ty, o) => K.stabOf(ty, Object.assign({hold:0, deck:0, gear:0}, o)).list * DEG;
  // the side is still the gear's, and more gear is more list
  { const a = L('breisjark', {gear:180, gp:{net:180}}), b = L('breisjark', {gear:900, gp:{net:900}}); t.ok(b < a && a < 0, 'breisjark: garna om babord gir fortsatt litt slagside dit (' + a.toFixed(2) + '° → ' + b.toFixed(2) + '°)'); }
  { const a = L('sjarkny', {gear:540, gp:{net:540}}); t.ok(a > 0.5, 'sjarkny: garna om styrbord gir litt slagside dit (' + a.toFixed(2) + '°)'); }
  // the work heels her as before: the numbers from before the change
  t.near(L('sjark', {pull:200, crew:['haling']}), 3.066, 0.01, 'sjark: 200 kg i haleren krenger henne som før');
  t.near(L('plastsjark', {deck:300}), 3.778, 0.01, 'plastsjark: karet på dekk krenger henne som før');
}
