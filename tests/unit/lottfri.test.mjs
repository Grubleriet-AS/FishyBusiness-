// A hand put ashore before a trip (c.offTrip, set by depart) has a share of the fish caught while aboard and none of what the others
// take without them (tilbakemelding #1871).
export default function (t){
  const added = ['kr', 'fmt'].filter(k => !(k in globalThis));
  for (const k of added) globalThis[k] = v => String(Math.round(v));
  try { play(t); } finally { for (const k of added) delete globalThis[k]; }
}
function play(t){
  const K = t.K;
  K.set('S', K.newState()); K.set('loreNewBoat', () => null); K.ensureFleet();
  const S = K.get('S'), b = S.boat, cod = K.SPECIES.torsk.ref;
  b.type = 'sjark'; K.applyVessel(); b.port = 'finnsnes'; b.pos = {...K.portById('finnsnes').p};
  const hand = name => Object.assign(K.genCrew(), {name, off:false, bi:false, share:1, ask:1, lv:'erfaren'});
  const a = hand('Per Berg'), c = hand('Ole Hansen');
  const start = () => { S.crew = [a, c]; S.hold = []; b.trip = null; for (const x of S.crew){ x.off = false; delete x.trip; delete x.offTrip; } };
  const fish = kg => { b.status = 'fishing'; K.addCatch('torsk', kg, cod, true); };
  // «Gi fri neste tur» at the quay, and the boat casts off
  const cast = () => { b.status = 'port'; b.port = 'finnsnes'; S.plan = null; K.depart(); };
  const pay = (D, x) => K.lottSplit(D).per.find(p => p.c === x)?.kr || 0;

  // the catch was lost with the tow (rescue), so nothing was landed; then one is put ashore for the next trip
  start(); fish(100); S.hold = [];
  a.off = true; cast(); t.ok(a.offTrip, 'avgangen merker den som har fri'); fish(500);
  t.eq(pay(100000, a), 0, 'fri hele turen: ingen lott av fangsten de andre tok');
  t.ok(pay(100000, c) > 0, 'den som var om bord, får lott');

  // fish still in the hold when one is put ashore: a share of that fish only
  start(); fish(100); const both = pay(100000, a);
  a.off = true; cast(); t.eq(pay(100000, a), both, 'før ny fangst er lotten som før');
  fish(300);
  t.near(pay(400000, a), both, 1, 'fri fra midt i fangsten: lott bare av fisken fra før');
  fish(400);
  t.near(pay(800000, a), both, 1, 'mer fangst uten ham gir ham ikke mer');
  t.ok(pay(800000, c) > both * 2, 'den som ble om bord, har lott av alt');
  b.trip = JSON.parse(JSON.stringify(b.trip));
  t.near(pay(800000, a), both, 1, 'det holder gjennom en lagring');

  // let go before the landing: the share still owed is paid, once
  const cash = S.cash, want = pay(K.holdNet() - K.tripCost().sum, a), got = K.crewSettle(a);
  t.ok(want > 0 && got === want && cash - S.cash === want, 'sagt opp før leveringen: får lotten han har til gode');
  t.eq(pay(800000, a), 0, 'og ikke en gang til ved leveringen');

  // back aboard for the last part of it
  start(); fish(100); a.off = true; cast(); fish(100); a.off = false; delete a.offTrip; fish(200);
  t.ok(pay(400000, a) > both * 2.5 && pay(400000, a) < pay(400000, c), 'tilbake om bord: lott av fisken fra før og etter, ikke av den imellom');
  t.eq(K.lottSplit(400000).per.length, 2, 'hver står én gang på sluttseddelen');

  // time off given at sea, or off sick: no departure since, so the share of the trip stands as before
  start(); fish(100); a.off = true; fish(100);
  t.eq(pay(200000, a), pay(200000, c), 'fri gitt på sjøen: lotten av turen står');
}
