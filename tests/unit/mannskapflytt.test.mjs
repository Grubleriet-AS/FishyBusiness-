// Moving a hand to another boat of the company (core/04-crew.js crewMove; Jonas 09.12.2026 «Flytt mannskap», after Agnstaursund on Discord
// 08.–09.12.2026, three times: «Kan man flytte mannskap fra en båt til en annen, f.eks. når man kjøper ny båt?»): both boats lying in the
// same harbour, room aboard the other, neither on a running plan; the agreement goes with them, nothing paid and no notice.
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.set('loreNewBoat', () => null); K.ensureFleet();
  const S = K.get('S'), b = S.boat, pid = b.port || K.PORTS[0].id; b.status = 'port'; b.port = pid;
  const v1 = K.curVessel(), v2 = K.newVesselObj('sjark', pid);
  const c = K.genCrew(), d = K.genCrew(); c.name = 'Stian Nilsen'; d.name = 'Kari Berg'; S.crew = [c, d]; c.share = 0.8;
  t.ok(K.crewMove(c, v2.id) === null, 'flyttet til den andre båten i samme havn');
  t.ok(!S.crew.includes(c) && K.vget(v2, 'crew').includes(c) && c.share === 0.8, 'Stian står på den nye båten, med samme avtale', [S.crew.length, K.vget(v2, 'crew').length]);
  t.ok(/Stian Nilsen er flyttet/.test(S.log[S.log.length - 1].no), 'linja i dagboka', S.log[S.log.length - 1].no);
  // not when the other lies in another harbour
  const other = K.PORTS.find(p => p.id !== pid && !p.rorbu).id; K.vget(v2, 'boat').port = other;
  t.ok(Array.isArray(K.crewMove(d, v2.id)) && S.crew.includes(d), 'ikke når den andre båten ligger i en annen havn');
  K.vget(v2, 'boat').port = pid;
  // not under way
  b.status = 'sailing'; t.ok(Array.isArray(K.crewMove(d, v2.id)), 'ikke når båten er ute'); b.status = 'port';
  // not over the other's places
  const room = K.VESSELS.sjark.crewMax; K.withVessel(v2, () => { while (S.crew.length < room) S.crew.push(K.genCrew()); });
  t.ok(Array.isArray(K.crewMove(d, v2.id)) && S.crew.includes(d), 'ikke over den andre båtens plasser (' + room + ')');
}
