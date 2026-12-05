// Vederlaget V2, varslene (steg 162 of docs/planer/vederlag-tilsiktet.md; core/05-vessels.js tiHere, tiWarn, tiTold, TI_RULE, TI_WHY;
// core/10-gear.js finishSet; core/06h-plan2-engine.js plan2TiSay). What the game says before the fish is taken and as it is: the
// sounder's field, the deck and the jig card read tiHere and tiWarn; the jig says it once a spell, a set as it is set, and an operations
// plan once a day for each species. The density on the spot is stubbed (denPlace, denSp), as in vederlag.test.mjs.
export default function (t){
  const K = t.K, {newState, ensureFleet, quotaState, codLimitNow, addCatch, tiHere, tiWarn, finishSet, plan2TiSay, TI_RULE, TI_WHY, TI_REF, EPOCH, POTS} = K;
  globalThis.fmt = globalThis.fmt || (v => String(v));
  const toasts = []; globalThis.toast = m => toasts.push(m);
  const H3 = (Date.UTC(2027, 2, 10) - EPOCH) / 36e5;
  let tick = 0;
  const mk = () => { const S = newState(); K.set('S', S); ensureFleet(); K.applyVessel(); S.me = S.cur; S.tripOwner = true; S.boat.status = 'idle';
    S.t = Math.round(H3 * 60) + (++tick); S.boat.pos = {x:500, y:300}; S.lang = 'no'; toasts.length = 0; return S; };
  const sea = mix => { K.set('denPlace', () => ({c:0, d:50, h:1, E:1})); K.set('denSp', sp => mix[sp] || 0); };
  const full = () => { quotaState().torsk = codLimitNow(K.get('S').t / 60); };
  const logs = re => K.get('S').log.filter(e => re.test(e.no)).length;

  // ---- the words: the species in words (also without CHIRP), Norwegian and English, and the same rule everywhere
  t.eq(tiWarn([]), null, 'tiWarn: ingen art, ingen melding');
  t.eq(tiWarn(['torsk'])[0], 'Kvoten for torsk er full, og det er mest torsk her: torsk som tas her, inndras uten vederlag.', 'tiWarn: meldingen på norsk sier arten i klartekst');
  t.eq(tiWarn(['torsk'])[1], 'The quota for cod is full, and this is mostly cod: cod taken here is confiscated without compensation.', 'tiWarn: og på engelsk');
  t.ok(/^Kvotene for torsk og hyse er fulle/.test(tiWarn(['torsk', 'hyse'])[0]), 'tiWarn: to arter i flertall');
  t.ok(/^The quota for Greenland halibut is full/.test(tiWarn(['blakveite'])[1]), 'tiWarn: Greenland halibut beholder stor forbokstav på engelsk');
  t.ok(TI_RULE[0].split(/[.;] /).length >= 2 && /20 %/.test(TI_RULE[0]) && /minst halvparten/.test(TI_RULE[0]) && /makrell/.test(TI_RULE[0]), 'TI_RULE: regelen med 20 %, grensen og makrellen');
  t.eq(TI_REF, 'FOR-2010-03-12-390 § 3', 'kilden er forskriften om inndraging, § 3');
  t.ok(/^tilsiktet over kvoten/.test(TI_WHY[0]) && /^intended over the quota/.test(TI_WHY[1]), 'TI_WHY: samme ord som sluttseddelen');

  // ---- tiHere: before the fish is taken, the place now
  let S = mk(); sea({torsk:10, sei:2}); full();
  t.eq(tiHere(S.boat.pos, S.t / 60), ['torsk'], 'tiHere: kvoten full og mest torsk her: torsken er tilsiktet');
  S = mk(); sea({torsk:2, sei:10}); full();
  t.eq(tiHere(S.boat.pos, S.t / 60), [], 'tiHere: torsken er bifangst her: ingen melding');
  S = mk(); sea({torsk:10}); quotaState().torsk = 0;
  t.eq(tiHere(S.boat.pos, S.t / 60), [], 'tiHere: kvote igjen: ingen melding');
  S = mk(); sea({torsk:10}); full(); S.hold = [{sp:'torsk', kg:30, cls:1, n:10, fresh:90, bled:true, iced:true, hr:1, gut:true, hook:true}];
  { const a = JSON.stringify(S.hold); tiHere(S.boat.pos, S.t / 60); t.eq(JSON.stringify(S.hold), a, 'tiHere endrer ikke rommet'); }
  // (the same minute and place asks once; a new minute asks again: the quota filled in between)
  S = mk(); sea({torsk:10}); quotaState().torsk = 0; t.eq(tiHere(S.boat.pos, S.t / 60), [], 'tiHere: kvote igjen først');
  full(); t.eq(tiHere(S.boat.pos, S.t / 60), [], 'tiHere: husket samme spillminutt');
  S.t++; t.eq(tiHere(S.boat.pos, S.t / 60), ['torsk'], 'tiHere: neste minutt leses kvoten på nytt');

  // (the spot check 05.12.2026 at Kristiansand: inside the baseline east of Lindesnes the cod is free; a catch not taken yet is counted in
  // the zone where it would be taken, as bycAdd does, so the place is not said to be on purpose, and the catch there is not marked either)
  { const ruByc0 = K.get('ruByc'); K.set('ruByc', () => 'sorfri');
    S = mk(); sea({torsk:10}); full();
    t.eq([tiHere(S.boat.pos, S.t / 60), K.setIntent(S.boat.pos, S.t / 60, 'garn')], [[], []], 'sonen uten torskekvote (øst for Lindesnes): tiHere og setIntent sier ikke tilsiktet');
    t.eq(S.boat.byc, undefined, 'og tellingen i sonen er som før (ingen byc lagt igjen)');
    S.boat.status = 'fishing'; S.fsess = {x:500, y:300, t0:S.t, kg:0}; addCatch('torsk', 5, null, true, {how:'juksa'});
    t.eq(S.hold.filter(x => x.ti).length, 0, 'og fangsten der merkes ikke');
    K.set('ruByc', ruByc0); K.set('BYC_AT', null); }   // (bycHere keeps the zone ten minutes)
  // (the spot check at Bodø: the count from a catch in the south, left with the hold empty after the landing, freed the cod in the north)
  S = mk(); sea({torsk:10}); full(); S.boat.byc = {sorfri:{kg:500, cod:500}};
  t.eq(tiHere(S.boat.pos, S.t / 60), ['torsk'], 'tom last: tellingen fra en fangst i sør før leveringen teller ikke');
  t.eq(S.boat.byc, {sorfri:{kg:500, cod:500}}, 'og den står som den var (bycAdd tar den ved neste fangst)');

  // ---- the jig: said once a spell on the place, as the first catch taken on purpose comes aboard
  S = mk(); sea({torsk:10}); full(); S.boat.status = 'fishing'; S.fsess = {x:500, y:300, t0:S.t, kg:0};
  addCatch('torsk', 5, null, true, {how:'juksa'}); S.t++; addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq([logs(/^Kvoten for torsk er full/), toasts.length], [1, 1], 'juksa: meldingen og toasten én gang for økta på stedet');
  S.fsess = {x:500, y:300, t0:S.t, kg:0}; S.t++; addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq(logs(/^Kvoten for torsk er full/), 2, 'juksa: en ny økt sier det igjen');
  S = mk(); sea({torsk:10}); quotaState().torsk = 0; S.boat.status = 'fishing'; S.fsess = {x:500, y:300, t0:S.t, kg:0};
  addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq([logs(/^Kvoten for torsk er full/), toasts.length], [0, 0], 'juksa: kvote igjen, ingen melding');

  // ---- the toast from the simulation's fleet loop (kontrollen 05.12.2026: the loop set VTAG for every vessel, so `!VTAG` kept the toast
  // off the screen for your own boat too): for the vessel you follow yes, for another of your vessels and while the time away is played no
  S = mk(); sea({torsk:10}); full(); S.boat.status = 'fishing'; S.fsess = {x:500, y:300, t0:S.t, kg:0};
  K.onVessel(K.curVessel(), () => addCatch('torsk', 5, null, true, {how:'juksa'}));
  t.eq(toasts.length, 1, 'flåteløkka: toasten kommer for båten du følger');
  { const v2 = {id:'v2'}; S.fleet.push(v2); K.storeVessel(v2); S.fleet[1] = Object.assign(JSON.parse(JSON.stringify(v2)), {id:'v2'});
    t.eq(K.onVessel(S.fleet[1], () => K.vSeen()), false, 'flåteløkka: ikke for et annet av fartøyene dine');
    t.eq(K.onVessel(K.curVessel(), () => K.vSeen()), true, 'flåteløkka: vSeen for båten du følger');
    K.get('LANDQ').away = true; t.eq(K.onVessel(K.curVessel(), () => K.vSeen()), false, 'ikke mens tiden borte spilles inn'); K.get('LANDQ').away = false;
    S.fleet.pop(); }

  // ---- gear: said as it is set (V-B), with what it fishes by
  K.set('depthF', () => 30); globalThis.coordStr = () => '69°N'; globalThis.gearLogEntry = s => ({id:s.id});   // (no map in Node: the depth, and the position in the line from ui/)
  S = mk(); sea({torsk:10}); full(); S.sets = [];
  const pot = Object.keys(POTS)[0], g = {s:{kind:'teine', pot, n:4, bait:'makrell'}, a:{x:500, y:300}, b:{x:500.2, y:300}, n:4, done:4};
  finishSet(g, S.t / 60);
  t.ok(logs(/^Kvoten for torsk er full.*Teinene fisker etter det som gjaldt da de ble satt\.$/) === 1 && toasts.length === 1, 'settingen: loggen og toasten sier det når teinene settes');
  S = mk(); sea({torsk:10}); quotaState().torsk = 0; S.sets = [];
  finishSet({s:{kind:'teine', pot, n:4, bait:'makrell'}, a:{x:500, y:300}, b:{x:500.2, y:300}, n:4, done:4}, S.t / 60);
  t.eq([logs(/^Kvoten for/), toasts.length], [0, 0], 'settingen: kvote igjen, ingen melding');

  // ---- the operations plan (V-C): its word once a day for each species, also when the boat is not followed
  S = mk(); const o = {on:true}; S.ops = o; const say = () => S.msgs.filter(m => /^Kvoten for torsk er full.*Planen fisker videre der/.test(m.no)).length;
  plan2TiSay(['torsk']); plan2TiSay(['torsk']);
  t.eq(say(), 1, 'driftsplanen: én melding om dagen for arten');
  S.t += 24 * 60; plan2TiSay(['torsk']);
  t.eq(say(), 2, 'driftsplanen: neste dag igjen');
  o.on = false; S.t += 24 * 60; plan2TiSay(['torsk']);
  t.eq(say(), 2, 'driftsplanen av: ingen melding');
  // (addCatch on a plan: the marked catch gives the day's word, the unmarked none)
  S = mk(); S.ops = o; o.on = true; o.tiDay = null; sea({torsk:10}); full(); S.boat.status = 'fishing'; S.fsess = {x:500, y:300, t0:S.t, kg:0};
  addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq(S.msgs.filter(m => /Planen fisker videre der/.test(m.no)).length, 1, 'driftsplanen: tilsiktet fangst om bord gir dagsmeldingen');
  S = mk(); S.ops = o; o.tiDay = null; sea({torsk:10}); quotaState().torsk = 0; S.boat.status = 'fishing';
  addCatch('torsk', 5, null, true, {how:'juksa'});
  t.eq(S.msgs.filter(m => /Planen fisker videre der/.test(m.no)).length, 0, 'driftsplanen: kvote igjen, ingen melding');
}
