// Driftsplan 3 on the edge of the shelf (tilbakemelding #2029): the plan finds its home itself (plan3Home, core/06k-plan3.js), but looked
// only at the harbours within 25 to 40 km of the ring (60 km for your own). A ring for Greenland halibut nets off the shelf lies further out
// than that; with the boat at sea there was no home, and Start said «Velg hvor båten skal ligge hjemme», a choice the page does not have.
// Now the nearest harbours stand in, however far off they are. A ring by the coast gets the home it had.
export default function (t){
  const K = t.K, {newState, applyVessel, plan3New, plan3Derive, plan2Check, portById, kmTrue, PORTS, DRP3} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; b.type = 'kyst21'; applyVessel();
  S.pgear.nets = [{id:'n1', ty:'kveite', mesh:360, n:6, cond:1, max:0.95}]; b.rig = 'garn'; S.sets = []; S.fleet = S.fleet || [];
  const nearest = p => PORTS.filter(q => !q.rorbu).reduce((m, q) => Math.min(m, kmTrue(q.p, p)), 1e9);
  const make = (ring, home) => { S.home = home; b.status = 'idle'; b.port = null; b.pos = {x:ring.x, y:ring.y}; const o = S.ops = plan3New(ring, 'garn'); return {o, why:plan3Derive(o, [{x:ring.x, y:ring.y, s:0.1}])}; };
  // the slope along the whole coast: off Stad, off Træna, off Senja and off Sørøya
  const naust = S.home || K.HOME0;
  for (const [n, la, lo] of [['Storegga', 62.8, 3.6], ['Trænabanken', 66.9, 8.2], ['Malangsgrunnen', 70.0, 16.2], ['Tromsøflaket', 72.3, 17.8]]){
    const ring = K.P(la, lo), near = nearest(ring), {o, why} = make(ring, naust), h = portById(o.home), C = plan2Check(o);
    t.ok(near > DRP3.homeR, n + ': ringen ligger ' + near.toFixed(0) + ' km fra nærmeste havn, utenfor søket');
    t.ok(!why && !!h, n + ': planen finner et hjem med båten på sjøen (' + (h ? h.name : 'ingen') + ')');
    t.ok(!C.errors.some(e => /ligge hjemme/.test(e)), n + ': Start ber ikke om å velge hjem (' + C.errors.join(' ') + ')');
    if (h) t.ok(kmTrue(h.p, ring) < near + 60, n + ': hjemmet er blant de nærmeste (' + kmTrue(h.p, ring).toFixed(0) + ' km)'); }
  // your own harbour is the home when it is about as near: a boat with no bunks rests her crew only there
  { const ring = K.P(70.0, 16.2), own = PORTS.filter(q => !q.rorbu && !K.portServices(q).verft).sort((x, y) => kmTrue(x.p, ring) - kmTrue(y.p, ring))[6];
    const type = Object.keys(K.VESSELS).find(k => !K.VESSELS[k].berths && K.VESSELS[k].cls !== 'hav'); b.type = type; applyVessel();
    const {o} = make(ring, own.id); t.eq(o.home, own.id, type + ', uten køyer: egen havn litt lenger unna velges, der mannskapet hviler'); b.type = 'kyst21'; applyVessel(); }
  // a plan that has a home keeps it when its ring is moved out on the shelf or its gear is changed, and takes one of the nearest only when that
  // home is gone (the control of PR #1149): a boat with no bunks rests her crew at the rorbu, and not at the quay nearest the ring
  { const ring = K.P(70.0, 16.2), type = Object.keys(K.VESSELS).find(k => !K.VESSELS[k].berths && K.VESSELS[k].cls !== 'hav');
    const far = PORTS.filter(q => !q.rorbu && !K.portServices(q).verft).sort((x, y) => kmTrue(x.p, ring) - kmTrue(y.p, ring))[12];
    const rb = {id:'rbtest', name:'Prøverorbua', rorbu:true, p:{x:far.p.x + 0.5, y:far.p.y}, xy:[far.p.x + 0.5, far.p.y]}; PORTS.push(rb);
    const again = (ty, rig, home) => { b.type = ty; applyVessel(); const {o} = make(ring, naust); o.rig = rig; o.home = home; const why = plan3Derive(o, [{x:ring.x, y:ring.y, s:0.1}]); return why || o.home; };
    S.pgear.lines.hyse.n = 8;
    for (const [ty, rig] of [['kyst21', 'garn'], ['kyst21', 'line'], ['kyst21', 'juksa'], [type, 'line'], [type, 'juksa']]){
      t.eq(again(ty, rig, far.id), far.id, ty + ' med ' + rig + ': planen beholder hjemmet den hadde når ringen ligger på sokkelen');
      t.eq(again(ty, rig, rb.id), rb.id, ty + ' med ' + rig + ': og rorbua den hadde, der mannskapet hviler'); }
    PORTS.splice(PORTS.indexOf(rb), 1);
    const g = again('kyst21', 'garn', 'rbtest'); t.ok(g !== 'rbtest' && !!portById(g), 'er hjemmet borte, finner planen et nytt (' + g + ')'); b.type = 'kyst21'; applyVessel(); }
  // by the coast: a harbour within the search, as before
  { const p = portById(naust), ring = {x:p.p.x + 3, y:p.p.y}, {o} = make(ring, naust); t.ok(kmTrue(portById(o.home).p, ring) < DRP3.homeR, 'en ring ved kysten får et hjem innenfor søket (' + o.home + ')'); }
  S.ops = null;
}
