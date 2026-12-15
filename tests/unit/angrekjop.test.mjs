// An admin's correction (26.11.2026, table fixes, ui/10w-fix.js): a vessel bought by trade-in taken back, «as if the purchase never took
// place»: the old type as delivered, the refund (the new price less the 70 % the old one was taken in for), the loans paid down first.
export default function (t){
  const K = t.K;
  const setup = () => { const S = K.newState(); K.set('S', S); K.applyVessel(); return S; };
  t.eq(K.undoBuyKr('kyst21', 'plastsjark'), 9000000 - 595000, 'kyst21 mot plastsjark: 9 000 000 − 70 % av 850 000');
  t.eq(K.undoBuyKr('kyst21', 'nope'), null, 'en ukjent type gir ingen sum');
  const hav = Object.keys(K.VESSELS).find(k => K.VESSELS[k].cls === 'hav');
  t.eq(K.undoBuyKr(hav, 'plastsjark'), null, 'ikke fra havflåten');
  t.eq(K.undoBuyKr('kyst21', hav), null, 'ikke tilbake til havflåten');

  // the trade as the game does it: plastsjark in port, traded in for kyst21 with loans
  let S = setup(); S.boat.type = 'plastsjark'; K.applyVessel(); S.boat.port = S.boat.port || 'x'; S.cash = 2000000; S.sales = [{}, {}, {}]; S.fleet = S.fleet || []; S.crew = S.crew || [];
  const cash0 = S.cash, worth0 = () => S.cash - K.debt();
  const w0 = worth0();
  const x = K.deal(K.VESSELS.kyst21.price, Math.round(K.VESSELS.plastsjark.price * 0.7));
  t.ok(x.ok, 'kjøpet går gjennom (' + x.why + ')');
  K.finance(x, 120); S.boat.type = 'kyst21'; K.applyVessel();
  t.ok(K.debt() > 0, `kjøpet tok lån (${Math.round(K.debt())} kr)`);
  S.crew = [{}, {}, {}, {}, {}];
  t.eq(K.undoBuyWhy({to:'kyst21', from:'sjark'}), null, 'kan angres i havn');
  t.eq(K.undoBuyWhy({to:'snekke', from:'plastsjark'}), 'type', 'ikke når hun ikke er den typen');
  t.eq(K.undoBuyWhy({to:'kyst21', from:'kyst21'}), 'bad', 'ikke til samme type');
  const port = S.boat.port; S.boat.port = null; t.eq(K.undoBuyWhy({to:'kyst21', from:'plastsjark'}), 'port', 'ikke på sjøen'); S.boat.port = port;
  S.cargo = [{kg:5000}]; t.eq(K.undoBuyWhy({to:'kyst21', from:'plastsjark'}), 'hold', 'ikke med mer fisk enn det gamle rommet tar'); S.cargo = [];
  const r = K.undoBuyApply({to:'kyst21', from:'plastsjark'});
  t.ok(r.ok, 'angret');
  t.eq(S.boat.type, 'plastsjark', 'plastsjarken er tilbake');
  t.eq(K.BOAT.len, K.VESSELS.plastsjark.len, 'BOAT er plastsjarkens');
  t.eq(K.debt(), 0, 'lånene fra kjøpet er innfridd');
  t.eq(Math.round(S.cash), Math.round(cash0), `kassa er som før kjøpet (${Math.round(S.cash)} kr)`);
  t.eq(Math.round(worth0()), Math.round(w0), 'kasse minus gjeld er som før kjøpet');
  t.ok(S.crew.length <= K.VESSELS.plastsjark.crewMax, 'mannskapet får plass');
  t.ok(S.boat.fuel <= K.VESSELS.plastsjark.fuelCap, 'drivstoffet får plass');
  t.eq(K.undoBuyApply({to:'kyst21', from:'plastsjark'}).why, 'type', 'to ganger gjør ingenting');
  t.eq(K.undoBuyWhy({to:'kyst21', from:hav, kr:1}), 'bad', 'heller ikke med admins sum tilbake til havflåten');

  // the row is kept in the save: the same id is never done twice, also with a kyst21 bought again
  S = setup(); S.boat.type = 'kyst21'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  S.jobs = [{kind:'hold', lv:1, kr:40000, no:'Større lasterom', en:'Bigger hold', until:S.t + 600}, {kind:'paint', kr:5}];
  const r3 = K.undoBuyApply({id:41, to:'kyst21', from:'plastsjark', kr:0});
  t.ok(r3.ok && r3.jobs === 40000 && S.jobs.length === 1 && Math.round(S.cash) === 40000, 'verftsjobben på det nye skroget betales tilbake og tas av køen', r3);
  t.ok(S.fixDone && S.fixDone[41] && S.fixDone[41].ok, 'raden huskes i lagringen');
  S.boat.type = 'kyst21'; K.applyVessel();
  t.eq(K.undoBuyApply({id:41, to:'kyst21', from:'plastsjark', kr:0}).why, 'done', 'samme rad gjøres aldri to ganger, heller ikke med en ny kyst21');

  // with the admin's sum
  S = setup(); S.boat.type = 'kyst21'; K.applyVessel(); S.boat.port = 'x'; S.cash = -4268; S.fleet = S.fleet || []; S.crew = S.crew || [];
  const r2 = K.undoBuyApply({to:'kyst21', from:'plastsjark', kr:100000});
  t.eq(r2.kr, 100000, 'admins sum brukes'); t.eq(Math.round(S.cash), 95732, 'og går til kontoen uten lån');

  // the right bought with her (Julian 27.11.2026: kyst21 with h20, the boat taken back and the right and its loan left)
  S = setup(); S.boat.type = 'sjark'; K.applyVessel(); S.boat.port = 'x'; S.cash = -211065; S.fleet = S.fleet || []; S.crew = S.crew || [];
  const O = K.LIC_OFFERS.find(o => o.id === 'h20' || o.hl === 20 || o.k === 'h20') || K.LIC_OFFERS[K.LIC_OFFERS.length - 1];
  S.lic = {id:O.id, hl:O.hl, kpk:O.kpk, since:K.yearH(S.t / 60), from:'X'}; const lv = K.licValue(S.lic), reg0 = K.npcReg()[O.id];
  K.takeLoan(lv + 500000, 180);
  const d0 = K.debt(), wl0 = S.cash - d0;
  t.eq(K.undoBuyWhy({id:51, lic:'nope'}), 'lic', 'ikke en hjemmel båten ikke har');
  const r5 = K.undoBuyApply({id:51, lic:O.id});
  t.ok(r5.ok && r5.licKr === lv && !S.lic, 'hjemmelen går tilbake, og verdien betales (' + lv + ' kr)', r5);
  t.eq(K.npcReg()[O.id], Math.min(reg0 + 1, K.REGN[O.id] || reg0 + 1), 'registeret får plassen tilbake');
  t.eq(Math.round(K.debt()), Math.round(d0 - lv), 'lånene innfris med verdien');
  t.eq(Math.round(S.cash - K.debt()), Math.round(wl0 + lv), 'kasse minus gjeld går opp med hjemmelens verdi');
  t.eq(S.boat.type, 'sjark', 'båten står');
  t.eq(K.undoBuyApply({id:51, lic:O.id}).why, 'done', 'og aldri to ganger');
  // the boat and the right in one row
  S = setup(); S.boat.type = 'kyst21'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  S.lic = {id:O.id, hl:O.hl, kpk:O.kpk, since:K.yearH(S.t / 60), from:'X'};
  const r6 = K.undoBuyApply({id:52, from:'sjark', to:'kyst21', lic:O.id});
  t.ok(r6.ok && S.boat.type === 'sjark' && !S.lic && r6.kr === K.undoBuyKr('kyst21', 'sjark') + K.licValue({id:O.id, hl:O.hl, kpk:O.kpk, since:K.yearH(S.t / 60)}), 'båten og hjemmelen i samme rad', r6);
  // the right's price at the hour of the purchase (licAt), not its value now
  S = setup(); S.boat.type = 'sjark'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  S.lic = {id:O.id, hl:O.hl, kpk:O.kpk, since:K.yearH(S.t / 60), from:'X'};
  const at = '2026-11-24T21:46:26Z', Hb = (Date.parse(at) - K.WORLD_T0) * K.GAME_RATE / 60000 / 60, want = K.licValue(S.lic, Hb);
  const r7 = K.undoBuyApply({id:53, lic:O.id, licAt:at});
  t.ok(r7.ok && r7.licKr === want && want !== lv, 'hjemmelen betales med prisen da den ble kjøpt (' + want + ' kr, ikke ' + lv + ')', r7);
  // Innovasjon Norge's top-up given back (Julian 27.11.2026: 4,8 mill. in equity for kyst15 with h14, not 600 000)
  S = setup(); S.boat.type = 'sjark'; K.applyVessel(); S.boat.port = 'x'; S.cash = 404105; S.fleet = S.fleet || []; S.crew = S.crew || []; S.inUsed = true;
  const c8 = S.cash, r8 = K.undoBuyApply({id:54, inn:true});
  t.ok(r8.ok && r8.inn === true && !S.inUsed && S.cash === c8 && r8.kr === 0, 'toppfinansieringen kan brukes igjen, og ingenting annet endres', r8);
  t.eq(K.undoBuyWhy({id:55}), 'bad', 'en tom rad gjør ingenting');
  // the yard's rebuilds back on the boat and the gear paid back (Julian 27.11.2026: a drying room and better bunks, 186 250 kr of gear)
  S = setup(); S.boat.type = 'sjark'; K.applyVessel(); S.boat.port = 'x'; S.cash = 404105; S.fleet = S.fleet || []; S.crew = S.crew || []; S.inUsed = true;
  const c9 = S.cash, r9 = K.undoBuyApply({id:56, inn:true, upg:{dry:1, cabin:1}, gearKr:186250});
  t.ok(r9.ok && S.boat.upg.dry === 1 && S.boat.upg.cabin === 1 && r9.upgs.length === 2 && !S.inUsed, 'tørkerom og bedre køyer er tilbake, og toppfinansieringen er ledig', r9);
  t.eq(Math.round(S.cash - c9), 186250, 'utstyret betales tilbake når det ikke er lån');
  t.eq(K.undoBuyWhy({id:57, upg:{nope:1}}), 'bad', 'en ukjent ombygging gjør ingenting');
  t.eq(K.undoBuyWhy({id:58, upg:{dry:9}}), 'bad', 'et trinn som ikke finnes, gjør ingenting');
  S.boat.upg.dry = 2; const r10 = K.undoBuyApply({id:59, upg:{dry:1}});
  t.ok(r10.ok && S.boat.upg.dry === 2 && r10.upgs.length === 0, 'en ombygging senkes aldri', r10);
  // the pot hauler bought for the new boat, taken off with the purchase undone (Brisen98 15.12.2026: kyst21 with a pot hauler of
  // 58 000 kr back to the havsjark, which has no room for pots; the hauler was taken off and not paid): paid back as potsUnfit pays it
  S = setup(); S.boat.type = 'kyst21'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  S.equip.teinehaler = true; S.equip.teinehalerLv = 2;
  const want11 = K.EQUIP.teinehaler.price + K.EQUIP.teinehalerLv.tiers[1].kr, r11 = K.undoBuyApply({id:61, from:'sjark', to:'kyst21', kr:0});
  t.ok(r11.ok && !S.equip.teinehaler && !S.equip.teinehalerLv, 'teinehaleren tas av havsjarken', r11);
  t.eq(Math.round(S.cash), want11, 'og betales tilbake med trinnet (' + want11 + ' kr)');
  // the rest of what does not suit the boat she is again (the check 15.12.2026: kyst21 back to the wooden boat took the net hauler with its
  // tier and the sonar off unpaid, and the reels over her two were cut after the swap)
  S = setup(); S.boat.type = 'kyst21'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  Object.assign(S.equip, {garnhaler:true, garnhalerLv:2, sonar:true, jukse:8, jukseLv:2});
  const mx = K.VESSELS.trebat.jukseMax, gone = 8 - mx, EQ = K.EQUIP;
  const want14 = EQ.garnhaler.price + EQ.garnhalerLv.tiers[1].kr + EQ.sonar.price + gone * (EQ.jukse.price + EQ.jukseLv.tiers[1].kr);
  const r14 = K.undoBuyApply({id:64, from:'trebat', to:'kyst21', kr:0});
  t.ok(r14.ok && !S.equip.garnhaler && S.equip.garnhalerLv == null && !S.equip.sonar && S.equip.jukse === mx && S.equip.jukseLv === 2, 'garnhaleren og sonaren tas av, og trebåten beholder ' + mx + ' juksamaskiner med trinnet', r14);
  t.eq(Math.round(S.cash), want14, 'alt som tas av, betales med trinnene (' + want14 + ' kr)');
  // the pots left in the sea by the boat taken back (Brisen98: two strings of crab pots, which the havsjark can neither hold nor haul)
  S = setup(); S.boat.type = 'sjark'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  S.sets = [{id:'a', kind:'teine', pot:'big', n:20, vid:S.cur, tSet:S.t}, {id:'b', kind:'teine', pot:'big', n:10, vid:S.cur, tSet:S.t, lost:true},
    {id:'c', kind:'teine', pot:'lep', n:40, vid:S.cur, tSet:S.t}, {id:'d', kind:'teine', pot:'big', n:5, vid:'annen', tSet:S.t}];
  S.gearLog = [{id:'b', lost:S.t}];
  t.eq(K.undoBuyWhy({id:62, sea:true}), null, 'en rad med bare teinene i sjøen kan gjøres');
  const r12 = K.undoBuyApply({id:62, sea:true}), big = K.POTS.big.price;
  t.ok(r12.ok && r12.seaN === 30 && r12.seaKr === 30 * big, 'teinene hennes i sjøen tas opp, også de som har drevet (30 teiner)', r12);
  t.eq(S.sets.map(s => s.id).join(','), 'c,d', 'leppefiskteinene og en annen båts teiner står');
  t.eq(Math.round(S.cash), 30 * big, 'teinene betales til full pris');
  t.ok(S.gearLog[0].tHaul === S.t && !S.gearLog[0].lost, 'loggen sier at de drevne teinene er tatt opp, ikke tapt', S.gearLog[0]);
  S = setup(); S.boat.type = 'kyst21'; K.applyVessel(); S.boat.port = 'x'; S.cash = 0; S.fleet = S.fleet || []; S.crew = S.crew || [];
  S.sets = [{id:'e', kind:'teine', pot:'big', n:20, vid:S.cur, tSet:S.t}];
  const r13 = K.undoBuyApply({id:63, sea:true});
  t.ok(r13.ok && r13.seaN === 0 && S.sets.length === 1 && S.cash === 0, 'en båt med plass til teiner beholder dem i sjøen', r13);
  // the card names Kystfondet only when the top-up is offered (Julian 27.11.2026: «Kystfondet 4 329 162 kr» beside 4,8 mill. in equity)
  S = setup(); S.cash = 449398; S.fleet = S.fleet || []; S.sales = [{}, {}, {}];
  const dx = K.deal(28106404, 805000, false), dy = K.deal(28106404, 805000, true);
  t.ok(dx.inn === false && dx.inL > 0 && dy.inn === true, 'deal sier om toppfinansieringen var med', {x:dx.inn, y:dy.inn});
  t.eq(Math.round(dx.eqNeed), 4816281, 'uten toppfinansiering: 20 % minus innbyttet');
  t.eq(Math.round(dy.eqNeed), Math.round(28106404 * 0.05 - 805000), 'med toppfinansiering: 5 % minus innbyttet');
}
