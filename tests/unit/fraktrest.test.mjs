// Freight left in the hold (tilbakemelding #1540): a freight mission given up or out of time while another boat in the fleet was bound
// took the freight off the bound boat (S.cargo), not off the boat that carried it, so the 20 tonnes stayed aboard her for good and took
// 10 tonnes of the hold (capHold: the freight beyond the deck's 10 tonnes takes hold room). A 21 m vessel with the yard's whole hold
// (93 500 kg) took 83 500 kg. turEnd takes it off the boat that carries it now, and turHour clears what an old save kept.
export default function (t){
  const K = t.K;
  if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => x.toFixed(d || 0).replace('.', ',');
  K.set('S', K.newState()); const S = K.get('S'); K.set('loreNewBoat', () => null); K.ensureFleet();
  const v1 = K.curVessel(); S.boat.type = 'kyst21'; S.boat.holdLv = 3; S.hold = []; K.applyVessel();
  const v2 = K.newVesselObj('sjark', S.boat.port || K.PORTS[0].id); S.fleet.push(v2);
  const bind = v => { K.storeVessel(K.curVessel()); K.bindVessel(v); };
  const T = K.turState(), from = K.PORTS[0].id, to = K.PORTS[1].id;
  const frakt = id => ({id, k:'frakt', cls:'lang', stage:'go', vid:v1.id, kg:20000, from, to, what:['kasser', 'boxes'], t0:S.t - 60, due:S.t + 600, pay:1000, nm:20});
  t.eq(K.capHold(), 93500, 'kyst21 med hele lasterommet tar 93 500 kg uten frakt');

  // given up while the other boat is bound: the freight goes off the boat that carries it
  T.act.push(frakt(1)); S.cargo = [{tur:1, kg:20000, no:'kasser', en:'boxes'}];
  t.eq(K.capHold(), 83500, 'med 20 tonn frakt (10 på dekk, 10 i rommet) tar hun 83 500 kg');
  bind(v2); K.turDrop(1); bind(v1);
  t.eq([T.act.length, (S.cargo || []).length, K.capHold()], [0, 0, 93500], 'oppdraget gitt fra seg mens den andre båten var valgt: frakta er tatt av båten som hadde den');

  // out of time while the other boat is bound
  T.act.push(frakt(2)); S.cargo = [{tur:2, kg:20000, no:'kasser', en:'boxes'}];
  bind(v2); T.act[0].due = S.t - 1; K.turHour(); bind(v1);
  t.eq([T.act.length, (S.cargo || []).length, K.capHold()], [0, 0, 93500], 'fristen gikk ut mens den andre båten var valgt: frakta er tatt av båten som hadde den');

  // an old save: the freight of an ended mission still aboard, the bound boat and the other, also when the record of it is gone; a live mission's freight, the race's and
  // freight with no record at all (the 3D tests put some aboard) stay
  // (the board's missions are numbered, T.seq; the record of the ended ones keeps the last 20, so mission 1 is gone from it after 2–21)
  T.act.push(frakt(3)); S.cargo = [{tur:1, kg:20000, no:'kasser', en:'boxes'}, {tur:3, kg:500, no:'kasser', en:'boxes'}, {tur:'L1:0', kg:300, no:'post', en:'mail'}, {tur:'t77', kg:100, no:'proviant', en:'provisions'}];
  v2.cargo = [{tur:2, kg:4000, no:'kasser', en:'boxes'}];
  T.done = []; for (let i = 21; i >= 2; i--) T.done.push({id:i, k:'foto', ok:true}); T.seq = Math.max(T.seq || 0, 21);
  K.turHour();
  t.eq([S.cargo.map(c => c.tur), v2.cargo.length, K.capHold()], [[3, 'L1:0', 't77'], 0, 93500], 'frakta til et oppdrag som er slutt, går av begge båtene; den som har et oppdrag eller ingen oppføring, blir');
  S.fleet = S.fleet.filter(v => v !== v2); T.act.length = 0; S.cargo = [];
}
