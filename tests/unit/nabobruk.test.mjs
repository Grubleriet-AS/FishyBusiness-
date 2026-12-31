// Fishing side by side (steg 349): your string against the others' gear (core/10h-nabobruk.js)
export default function (t){
  const K = t.K, P = (x, y) => ({x, y});
  if (typeof K.nbHit !== 'function'){ t.ok(false, 'kjernen har nbHit'); return; }
  const S = K.newState(); K.set('S', S); S.lang = 'no';
  const friend = {k:'line', a:P(10, 10), b:P(10, 4), user:'Kari', boat:'Havørn'}, other = {k:'garn', a:P(20, 10), b:P(22, 10), user:'Ola', boat:'Måken'}, npc = {k:'line', a:P(30, 10), b:P(30, 8), name:'Fiskefartøy'};

  t.ok(K.nbCross(P(9, 7), P(11, 7), friend.a, friend.b), 'en streng tvers over en annen krysser');
  t.ok(!K.nbCross(P(10.5, 10), P(10.5, 4), friend.a, friend.b), 'to strenger side om side krysser ikke');
  t.near(K.nbGap(P(10.5, 10), P(10.5, 4), friend.a, friend.b), 0.5, 1e-9, 'avstanden mellom to parallelle strenger');
  t.eq(K.nbGap(P(9, 7), P(11, 7), friend.a, friend.b), 0, 'en kryssing har avstand 0');

  const sets = [friend, other, npc];
  t.eq(K.nbHit(P(9, 7), P(11, 7), sets, 0.1), {s:friend, d:0, cross:true}, 'kryssingen finnes, og hvem sitt bruk det er');
  t.eq(K.nbHit(P(10.05, 10), P(10.05, 4), sets, 0.1).cross, false, '50 m ved siden av er for tett, men ingen kryssing');
  t.eq(K.nbHit(P(10.5, 10), P(10.5, 4), sets, 0.1), null, '500 m ved siden av går klar');
  t.eq(K.nbHit(P(0, 0), P(1, 0), [], 0.1), null, 'uten andres bruk i sjøen er det ingenting å si');

  t.ok(K.nbFriend(friend, ['kari']), 'vennens bruk kjennes på spillernavnet, uansett store og små bokstaver');
  t.ok(!K.nbFriend(other, ['Kari']), 'en annen spillers bruk er ikke vennens');
  t.ok(!K.nbFriend({user:''}, ['', 'Kari']), 'et bruk uten navn er aldri en venns, heller ikke når en venn mangler navn');
  t.ok(!K.nbFriend(npc, ['Kari']), 'et fiskefartøys bruk er ikke en venns');

  const north = 0, south = Math.PI;
  t.near(K.nbHdg(P(10.5, 9), north, [friend], 2), north, 1e-9, 'nær vennens streng nordover starter din parallelt, nordover');
  t.near(Math.cos(K.nbHdg(P(10.5, 5), south, [friend], 2) - south), 1, 1e-9, 'peker båten sørover, legges strengen parallelt sørover');
  t.near(Math.abs(Math.sin(K.nbHdg(P(10.5, 9), Math.PI / 2, [friend], 2))), 0, 1e-9, 'også fra tvers blir den parallell');
  t.eq(K.nbHdg(P(15, 9), north, [friend], 2), null, 'lenger unna enn 2 km gjelder båtens egen kurs');
  t.eq(K.nbHdg(P(10.5, 9), 1, [{a:P(10.4, 9), b:P(10.4, 9)}], 2), null, 'et sett uten lengde har ingen retning å følge');

  K.PEERGEAR.length = 0; K.NPCGEAR.length = 0; K.PEERGEAR.push(friend, other); K.NPCGEAR.push(npc);
  t.eq(K.nbWarn(P(0, 0), P(1, 0), ['Kari']), null, 'en streng i åpent vann får ingen linje');
  t.ok(/krysser bruket til Kari\./.test(K.nbWarn(P(9, 7), P(11, 7), ['Kari'])), 'kryssing av vennens bruk sier hvem');
  t.ok(/krysser bruket til en annen spiller\./.test(K.nbWarn(P(21, 9), P(21, 11), ['Kari'])), 'kryssing av en annens bruk sier ikke hvem');
  t.ok(/krysser bruket til et fiskefartøy\./.test(K.nbWarn(P(29, 9), P(31, 9), ['Kari'])), 'fiskefartøyenes bruk teller også');
  t.ok(/under 100 m fra bruket til Kari\./.test(K.nbWarn(P(10.05, 10), P(10.05, 4), ['Kari'])), 'for tett uten kryssing sier avstanden');
  K.PEERGEAR.length = 0; K.NPCGEAR.length = 0;
}
