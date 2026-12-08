// Vederlaget bare for fangst som ikke var tilsiktet (steg 161, V1 of docs/planer/vederlag-tilsiktet.md; core/05-vessels.js catchIntent,
// catchTi, addCatch, moveKg; core/03l-room.js confTi, confPay, landConf; core/10-gear.js finishSet; core/10e-krabbefabrikk.js snoDeadLot).
// The density on the spot is stubbed (denPlace, denSp), so each case says exactly what the sounder measures there.
export default function (t){
  const K = t.K, {newState, ensureFleet, quotaState, codLimitNow, access, landConf, addCatch, moveKg, catchIntent, setIntent, confTi, confPay, CONF_PAY, TI, EPOCH, LEP, snoDeadLot} = K;
  globalThis.fmt = globalThis.fmt || (v => String(v));   // (addCatch's records line formats with ui/02-format-state.js fmt, which the core in Node has not loaded)
  const H3 = (Date.UTC(2027, 2, 10) - EPOCH) / 36e5;
  let tick = 0;
  // a fresh open-group boat at sea in March (no fresh-fish allowance), and a new game minute so nothing is remembered from the case before
  const mk = () => { const S = newState(); K.set('S', S); ensureFleet(); K.applyVessel(); S.me = S.cur; S.tripOwner = true; S.boat.status = 'fishing';
    S.t = Math.round(H3 * 60) + (++tick); S.boat.pos = {x:500, y:300}; return S; };
  // what the sounder measures on the spot: kg an hour by species, the rest none
  const sea = mix => { K.set('denPlace', () => ({c:0, d:50, h:1, E:1})); K.set('denSp', sp => mix[sp] || 0); };
  const full = () => { quotaState().torsk = codLimitNow(K.get('S').t / 60); };
  const lots = sp => K.get('S').hold.filter(x => x.sp === sp);
  const tiKg = sp => lots(sp).filter(x => x.ti).reduce((a, x) => a + x.kg, 0), plainKg = sp => lots(sp).filter(x => !x.ti).reduce((a, x) => a + x.kg, 0);

  // ---- the pure part: what of a confiscation is on purpose, and the compensation for the rest
  t.eq(confTi({kg:100, kr:3000}, null), {kg:0, kr:0}, 'confTi: ingen merket fangst, ingenting tilsiktet');
  t.eq(confTi({kg:100, kr:3000}, {kg:50}), {kg:50, kr:1500}, 'confTi: de merkede kiloene inndras først, til det en inndratt kilo er verdt');
  t.eq(confTi({kg:100, kr:3000}, {kg:200}), {kg:100, kr:3000}, 'confTi: aldri mer enn det som inndras');
  // (kontrollen 05.12.2026: merkede lotter som er verdt mindre per kilo enn de umerkede, ga vederlag selv når alt inndratt var tilsiktet)
  t.near(confPay({torsk:{kg:100, kr:3000}}, {torsk:{kg:100, kr:1000}}).ved, 0, 1e-9, 'confPay: alle inndratte kilo tilsiktet gir ikke vederlag, uansett hva de merkede lottene er verdt');
  t.near(confPay({torsk:{kg:100, kr:3000}}, {}).ved, 3000 * CONF_PAY, 1e-9, 'confPay: uten merker 20 % av alt som inndras, som før');
  t.near(confPay({torsk:{kg:100, kr:3000}}, {torsk:{kg:100, kr:3000}}).ved, 0, 1e-9, 'confPay: alt tilsiktet gir ikke vederlag');
  { const P = confPay({torsk:{kg:100, kr:3000}, sei:{kg:40, kr:400}}, {torsk:{kg:60, kr:1800}});
    t.near(P.ved, (1200 + 400) * CONF_PAY, 1e-9, 'confPay: vederlag for torsken som ikke var merket og for seien'); t.eq([P.tiKg, P.tiKr], [60, 1800], 'confPay: 60 kg og 1 800 kr tilsiktet'); }
  t.near(confPay({makrell:{kg:500, kr:6000}}, {}).ved, 0, 1e-9, 'confPay: makrell over kvoten gir ikke vederlag (§ 3 tredje ledd)');
  t.eq(TI.share, 0.5, 'grensen for hovedarten er 50 % (V-A)');

  // ---- full quota and the main species: marked
  let S = mk(); sea({torsk:10, sei:2}); full();
  addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq([tiKg('torsk'), plainKg('torsk')], [5, 0], 'kvoten full og mest torsk der (83 %): lotten er merket tilsiktet');
  // full quota, cod a bycatch where she fishes: not marked (the fish the sounder sums: 2 of 12)
  S = mk(); sea({torsk:2, sei:10}); full();
  addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq([tiKg('torsk'), plainKg('torsk')], [0, 5], 'kvoten full, men torsken er bifangst der (17 %): ikke tilsiktet');
  // exactly half is the main species (V-A «minst 50 %»)
  S = mk(); sea({torsk:5, sei:5}); full(); addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq(tiKg('torsk'), 5, 'torsken er akkurat halvparten: tilsiktet');
  // quota left: not marked, also on a pure cod ground
  S = mk(); sea({torsk:10}); quotaState().torsk = 0;
  addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq([tiKg('torsk'), plainKg('torsk')], [0, 5], 'kvote igjen: ikke tilsiktet');
  // the catch that crosses the quota: the lot that would be confiscated is marked
  S = mk(); sea({torsk:10}); const lim = codLimitNow(S.t / 60); quotaState().torsk = lim - 3;
  addCatch('torsk', 2, null, true, {how:'juksa'}); S.t++; addCatch('torsk', 2, null, true, {how:'juksa'});
  t.eq([plainKg('torsk'), tiKg('torsk')], [2, 2], 'fangsten som går over kvoten er tilsiktet, den før er det ikke');
  // the hand jig (your own bites, no opt) reads the place too
  S = mk(); sea({torsk:10}); full(); addCatch('torsk', 4, null, true);
  t.eq(tiKg('torsk'), 4, 'egne napp i juksespillet leses på stedet');
  // a species without a quota (saithe in the open group) is never full
  S = mk(); sea({sei:10}); full(); addCatch('sei', 5, null, true, {how:'juksa'});
  t.eq(tiKg('sei'), 0, 'sei uten kvote i åpen gruppe: ikke tilsiktet');
  // the check leaves the hold as it was
  S = mk(); sea({torsk:10}); full(); S.hold = [{sp:'torsk', kg:30, cls:1, n:10, fresh:90, bled:true, iced:true, hr:1, gut:true, hook:true}];
  { const a = JSON.stringify(S.hold); K.set('TI_AT', null); catchIntent('torsk', S.boat.pos, S.t / 60, 5); t.eq(JSON.stringify(S.hold), a, 'catchIntent endrer ikke rommet'); }

  // ---- the lots stay apart: a marked and an unmarked lot of the same hour are not merged, nor when they are gutted
  S = mk(); sea({torsk:10}); quotaState().torsk = 0; addCatch('torsk', 5, null, true, {how:'juksa'}); full();
  K.set('TI_AT', null); addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq(lots('torsk').length, 2, 'en merket og en umerket lott fra samme time står hver for seg');
  for (const x of lots('torsk').slice()) moveKg(x, x.kg, {gut:true});
  t.eq([lots('torsk').length, tiKg('torsk'), plainKg('torsk')], [2, 5, 5], 'sløyd: merket følger lotten, og de slås ikke sammen');
  for (const x of lots('torsk').slice()) moveKg(x, x.kg, {iced:true});
  t.eq([lots('torsk').length, tiKg('torsk'), plainKg('torsk')], [2, 5, 5], 'iset: det samme');
  for (const x of lots('torsk').slice()) moveKg(x, x.kg, {iced:true, frozen:true});
  t.eq([lots('torsk').filter(x => x.frozen).length, tiKg('torsk'), plainKg('torsk')], [2, 5, 5], 'fryst: det samme');

  // ---- gear in the sea is read when it was set (V-B)
  S = mk(); sea({torsk:10, hyse:1}); full();
  const ti = setIntent(S.boat.pos, S.t / 60); t.eq(ti, ['torsk'], 'settingen: torsken er tilsiktet der redskapet ble satt (hysa er ikke hovedart)');
  S.sets = [{id:'s1', kind:'garn', ti}, {id:'s2', kind:'garn'}];
  quotaState().torsk = 0;   // the quota is not full when she hauls: what was set on purpose is still on purpose
  S.boat.gop = {op:'haul', sid:'s1'}; addCatch('torsk', 6, null, false, {how:'garn', fresh:90});
  t.eq(tiKg('torsk'), 6, 'garnet satt med full kvote: fangsten er tilsiktet når det trekkes, selv om kvoten ikke er full da');
  full(); S.boat.gop = {op:'haul', sid:'s2'}; addCatch('torsk', 6, null, false, {how:'garn', fresh:90});
  t.eq(plainKg('torsk'), 6, 'garnet satt med kvote igjen: ikke tilsiktet, selv om kvoten er full når det trekkes');
  S.boat.gop = null; addCatch('torsk', 3, null, false, {how:'line', fresh:90});
  t.eq(plainKg('torsk'), 9, 'redskap uten setting (oppdragenes funnet redskap): ikke tilsiktet');

  // ---- the landing: the marked part is confiscated without compensation, an old save without marks as before (V-D)
  S = mk(); sea({torsk:10}); full();
  S.hold = [{sp:'torsk', kg:100, cls:1, n:30, fresh:90, bled:true, iced:true, hr:1, gut:true, hook:true}];
  let C = landConf(S.t / 60, quotaState(), access());
  t.ok(C.confBy.torsk > 0.99 && !Object.keys(C.tiKg).length, 'en lagring fra før: alt inndras, ingenting merket');
  t.near(confPay({torsk:{kg:100, kr:3000}}, {}).ved, 600, 1e-9, 'og vederlaget er 20 % som før');
  S.hold[0].ti = 1; C = landConf(S.t / 60, quotaState(), access());
  t.eq(C.tiKg, {torsk:100}, 'landConf sier hvor mye som er merket tilsiktet');

  // ---- the wrasse and the king crab are never confiscated, so never marked (S5: the wrasse goes back over its count quota)
  S = mk(); sea({leppefisk:10}); quotaState().lep = LEP.q;
  addCatch('leppefisk', 0.1, 1, false, {fresh:100});
  t.eq(tiKg('leppefisk'), 0, 'leppefisken merkes aldri, også der den er alt som står');
  S = mk(); sea({krabbe:10}); addCatch('krabbe', 2, 0, false, {fresh:100});
  t.eq(tiKg('krabbe'), 0, 'kongekrabben merkes aldri');

  // ---- the snow crab that dies in the tanks keeps its mark
  S = mk(); const y0 = snoDeadLot(5, 1), y1 = snoDeadLot(5, false);
  t.ok(y0 !== y1 && y0.ti === 1 && !y1.ti, 'død snøkrabbe: merket og umerket i hver sin lott');
}
