// The mackerel as the player's species (MK1, steg 178, 01.12.2026; Jonas 30.11.2026: «innføre flere arter i spillet som feks makrell»,
// 01.12.2026: «Kjør på», «Som forskriften»; docs/planer/arter-i-sor.md S1). The order of ALLSP is the per-species seeds' (the schools, the
// prices' weekly drift, the stock years), so no species may move; the mackerel is fished with the harp, landed round, has no local stock,
// and the open group's 10 t a year (J-191-2026 § 17) for a boat under 13 m with the owner aboard.
export default function (t){
  const K = t.K;
  t.eq(K.get('ALLSP').join(' '), 'torsk hyse sei lyr lange brosme uer kveite krabbe blakveite sild makrell snokrabbe taskekrabbe sjokreps hummer breiflabb leppefisk snabeluer', 'ALLSP står i samme rekkefølge som før (taskekrabben fra MK2, sjøkrepsen fra S6, hummeren fra S4, breiflabben fra steg 192, leppefisken fra S5 og snabelueren fra steg 32a sist)');
  t.ok(K.get('SP').includes('makrell') && K.get('PLAYSP').includes('makrell') && !K.get('SP').includes('sild') && !K.get('PLAYSP').includes('snokrabbe'), 'makrellen er spillerens art; silda og snøkrabben er havflåtens som før');
  const M = K.SPECIES.makrell; t.ok(M.whole && M.nostk && M.jig === 0.15, 'makrellen landes rund, har ingen lokal bestand, og vanlig juksa tar 0,15 av den');
  // the harp: the mackerel at its full, little else
  const H = 1000; t.near(K.jigTake('makrell', H, 'makrell'), 1, 1e-9, 'harpa tar makrellen fullt'); t.ok(K.jigTake('torsk', H, 'makrell') < 0.15 && K.jigTake('sei', H, 'makrell') > 0.25, 'harpa tar nesten ikke torsk, litt sei');
  t.near(K.jigTake('makrell', H, 'mark'), 0.15, 1e-9, 'vanlig juksa tar 0,15 av makrellen');
  t.ok(K.HEATI.makrell === 11 && K.get('HEAT').sp.includes('makrell'), 'ekkoloddet har en egen makrellkanal som kan velges på CHIRP og sonar');
  K.set('S', K.newState()); const S = K.get('S'), keep = S.target; t.eq(K.jigChoose('makrell'), null, 'jigChoose tar «makrell»'); t.ok(K.jigMak() && K.jigKind() === 'mark', 'og det er markkroksettet som slites'); K.jigChoose('mark'); t.ok(!K.jigMak(), 'tilbake til markkroker'); S.target = keep;
  // no local stock: the catch takes nothing from the shared stock, and the stock read is the baseline alone
  { const p = {x:500, y:800}; S.stock = {}; K.takeStock(p, 500, 'makrell'); t.eq(Object.keys(S.stock).length, 0, 'makrell tar ingenting fra den lokale bestanden'); }
  // the quota: 10 t for a boat under 13 m with the owner aboard, none over 13 m or without the owner
  const B = K.get('BOAT'), len0 = B.len; B.len = 10.9; t.eq(K.makLimit('open') + ' ' + K.makLimit('lukket') + ' ' + K.makLimit('none'), '10000 10000 0', 'under 13 m: 10 t i åpen og lukket gruppe, ingenting uten eieren');
  B.len = 13.5; t.eq(K.makLimit('open'), 0, '13 m og over: ingen makrellkvote'); B.len = 10.9;
  S.tripOwner = false; t.eq(K.makLimit('lukket'), 0, 'lukket gruppe for torsk, men eieren ikke om bord: ingen makrellkvote (§ 20)'); S.tripOwner = true;
  t.ok(K.QKEEP.includes('makrell'), 'makrellen følger kvoteåret når en rett kjøpes eller selges (QKEEP)');
  const q = K.quotaState(); t.eq(q.makrell, 0, 'kvoteåret har makrell fra start');
  K.set('bycConf', () => ({kg:0, by:{}})); K.set('sorConf', () => ({cod:0, kg:0, by:{}, ok:0})); K.set('sorAcc', () => null);
  S.hold = [{sp:'makrell', kg:12000, t:S.t, q:1, fresh:100}, {sp:'sei', kg:1000, t:S.t, q:1, fresh:100}];
  let C = K.landConf(1000, q, 'open'); t.near(C.confBy.makrell, 2 / 12, 1e-6, '12 t makrell på en tom kvote: 2 t inndras');
  t.ok(C.saleKg < 1500, 'makrellen teller ikke i ferskfiskordningens ferske landinger (' + Math.round(C.saleKg) + ' kg)');
  q.makrell = 10000; C = K.landConf(1000, q, 'open'); t.near(C.confBy.makrell, 1, 1e-9, 'kvoten tatt: all makrell inndras');
  q.makrell = 0; B.len = 14; C = K.landConf(1000, q, 'open'); t.near(C.confBy.makrell, 1, 1e-9, 'båt på 14 m: all makrell inndras');
  B.len = len0; S.hold = [];
  // (MK3, steg 189, 02.12.2026; Jonas: «Kystprisen fra sedlene») the price is the coast fleet's on hooks, not the ocean fleet's: the
  // landing notes 2025, boats under 28 m, Fangstverdi over Rundvekt, the jig and line where they landed 5 t or more in the month (June-
  // November), else all their gears. MK1 had the ocean fleet's (28 m and over): 14.5 in June-July and 37-48 in August-October.
  const pm = K.SPECIES.makrell.pm;
  t.eq(pm.join(' '), '19.7 24.1 20 42.8 26.7 27.1 23.4 26.2 30.7 38 38.2 43.5', 'makrellprisen er kystflåtens fra sedlene 2025 (krok juni–november)');
  t.ok(pm[7] < 30 && pm[8] < 35 && pm[5] > 20, 'august og september under havflåtens pris, juni over');
}
