// Moving a hand to another boat of the company (core/04-crew.js crewMove; Jonas 09.12.2026 «Flytt mannskap», after Agnstaursund on Discord
// 08.–09.12.2026, three times: «Kan man flytte mannskap fra en båt til en annen, f.eks. når man kjøper ny båt?», and the same day: «skal ikke
// båtene trenge å ligge i samme havn … reise med bil, fly»). In the same harbour at once; elsewhere they travel and come aboard at a quay.
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.set('loreNewBoat', () => null); K.ensureFleet();
  const S = K.get('S'), b = S.boat, pid = 'finnsnes', q = K.portById(pid); b.status = 'port'; b.port = pid; b.pos = {x:q.p.x, y:q.p.y};
  const v2 = K.newVesselObj('sjark', pid), b2 = K.vget(v2, 'boat'); b2.status = 'port';
  const mk = n => { const c = K.genCrew(); c.name = n; return c; }, c = mk('Stian Nilsen'), d = mk('Kari Berg'), e = mk('Ola Hansen'); S.crew = [c, d, e]; c.share = 0.8;
  // 1. the same harbour: over at once, the agreement with them
  t.ok(K.crewMove(c, v2.id) === null && !S.crew.includes(c) && K.vget(v2, 'crew').includes(c) && !c.fly && !c.off && c.share === 0.8, 'samme havn: rett over, med samme avtale', [c.fly, c.off]);
  // 2. another harbour within a drive: by car, paid, aboard when she lies at a quay after the trip
  const far = K.PORTS.find(p => !p.rorbu && K.kmTrue(q.p, p.p) > 30 && K.kmTrue(q.p, p.p) < 150);
  b2.port = far.id; b2.pos = {x:far.p.x, y:far.p.y}; const cash0 = S.cash;
  t.ok(K.crewMove(d, v2.id) === null && d.fly && d.fly.how === 'car' && d.off && S.cash < cash0, 'en annen havn ' + Math.round(K.kmTrue(q.p, far.p)) + ' km unna: med bil, reisen betalt', [d.fly, cash0 - S.cash]);
  const arr = d.fly.arr; S.t = arr + 1; K.withVessel(v2, () => K.flyTick());
  t.ok(!d.fly && !d.off, 'framme og om bord når båten ligger til kai', [d.fly, d.off]);
  // 3. the other boat at sea: they travel and wait for her at a quay
  b2.status = 'sailing'; t.ok(K.crewMove(e, v2.id) === null && e.fly, 'den andre båten er ute: på reise');
  S.t = e.fly.arr + 10; K.withVessel(v2, () => K.flyTick()); t.ok(!!e.fly, 'venter til hun ligger til kai');
  b2.status = 'port'; K.withVessel(v2, () => K.flyTick()); t.ok(!e.fly && !e.off, 'om bord når hun kommer til kai');
  // 4. a long way: by air
  t.eq(K.crewMoveTrip(q.p, K.portById('hammerfest') ? K.portById('hammerfest').p : {x:q.p.x + 400, y:q.p.y}).how, 'air', 'langt unna: fly');
  // 5. not from a boat at sea, not over the other's places
  const f = mk('Per Olsen'); S.crew = [f]; b.status = 'sailing'; t.ok(Array.isArray(K.crewMove(f, v2.id)) && S.crew.includes(f), 'ikke fra en båt som er ute'); b.status = 'port';
  const room = K.VESSELS.sjark.crewMax; K.withVessel(v2, () => { while (S.crew.length < room) S.crew.push(mk('X')); });
  t.ok(Array.isArray(K.crewMove(f, v2.id)) && S.crew.includes(f), 'ikke over den andre båtens plasser (' + room + ')');
}
