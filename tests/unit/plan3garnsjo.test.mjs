// Driftsplan 3 with Greenland halibut nets that are not aboard (tilbakemelding #1510, 18.12.2026): the plan's depth band for nets is the
// first string's kind (plan3Band, core/06k-plan3.js). With every net in the sea (a plan's nets standing while its ring is moved, or set by
// hand) or at the net loft, there was no first string aboard, it read as a cod net, and a ring on the slope (350 m and deeper) was refused
// as too deep. The nets in the sea and ashore are the plan's nets then.
export default function (t){
  const K = t.K, {newState, DRP3} = K;
  K.set('S', newState()); const S = K.get('S');
  const band = () => K.plan3Band('garn'), same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const kv = {id:'n1', ty:'kveite', mesh:360, n:6, cond:1, max:0.95}, cod = {id:'n2', ty:'bunn', mesh:180, n:6, cond:1, max:0.95};
  const set = l => ({vid:S.cur, kind:'garn', n:l.n, id:'s1', a:{x:500, y:300}, b:{x:501, y:300}, tSet:S.t, mesh:l.mesh, ty:l.ty, lid:l.id, cond:1});
  // aboard: as before
  S.pgear.nets = [Object.assign({}, kv)]; S.sets = [];
  t.ok(same(band(), DRP3.depth.garnK), 'blåkveitegarn om bord: eggakantens bånd (' + band().join('–') + ' m)');
  // all of them in the sea: still the Greenland halibut net's band (red before: the cod net's 10–200 m)
  S.pgear.nets = []; S.sets = [set(kv)];
  t.ok(same(band(), DRP3.depth.garnK), 'alle blåkveitegarna i sjøen: planen godtar fortsatt eggakanten (' + band().join('–') + ' m)');
  // at the net loft, none aboard and none in the sea
  S.sets = []; S.pgear.shore = [{kind:'bot', lenke:Object.assign({}, kv), n:kv.n}];
  t.ok(same(band(), DRP3.depth.garnK), 'blåkveitegarna på bøteriet: eggakantens bånd (' + band().join('–') + ' m)');
  // cod nets in the sea: the cod net's band, as before
  S.pgear.shore = []; S.sets = [set(cod)];
  t.ok(same(band(), DRP3.depth.garn), 'torskegarn i sjøen: torskegarnets bånd (' + band().join('–') + ' m)');
  // a string aboard goes first, as plan3Take reads it
  S.pgear.nets = [Object.assign({}, cod)]; S.sets = [set(kv)];
  t.ok(same(band(), DRP3.depth.garn), 'torskegarn om bord og blåkveitegarn i sjøen: lenka om bord avgjør (' + band().join('–') + ' m)');
  // another boat's nets are not hers
  S.pgear.nets = []; S.sets = [Object.assign(set(kv), {vid:'annen'})];
  t.ok(same(band(), DRP3.depth.garn), 'en annen båts blåkveitegarn teller ikke (' + band().join('–') + ' m)');
  S.sets = [];
}
