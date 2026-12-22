// Tilbakemelding #1636: the sounder's field in the chart (ui/03c-heat.js heatTi = tiWarn(tiHere(...))) said «Kvoten for makrell er full,
// og det er mest makrell her: makrell som tas her, inndras uten vederlag» on a sjark lying still, also with gear that takes no mackerel.
// § 3 third paragraph of FOR-2010-03-12-390 leaves the catch over the quota of mackerel, herring and king crab out of the compensation
// (CONF_NOPAY in core/03l-room.js): it is confiscated without it wherever it is taken, so the place-bound warning told nothing. Now the
// warning where the boat lies (tiHere, core/05-vessels.js) leaves those species out. The rule itself is not changed: tiMain, catchIntent
// and setIntent (the marking x.ti, the set's s.ti, the landing note's row) are as before, checked below. The density is stubbed
// (denPlace, denSp), as in vederlagvarsel.test.mjs.
export default function (t){
  const K = t.K, {newState, ensureFleet, quotaState, codLimitNow, addCatch, tiHere, tiWarn, tiFull, tiMain, catchIntent, setIntent, EPOCH} = K;
  globalThis.fmt = globalThis.fmt || (v => String(v));
  globalThis.toast = () => {};
  const H8 = (Date.UTC(2027, 7, 12) - EPOCH) / 36e5;
  let tick = 0;
  const mk = () => { const S = newState(); K.set('S', S); ensureFleet(); K.applyVessel(); S.me = S.cur; S.tripOwner = true; S.boat.status = 'idle';
    S.t = Math.round(H8 * 60) + (++tick); S.boat.pos = {x:500, y:300}; S.lang = 'no'; K.set('TI_AT', null); K.set('TI_HERE', null); return S; };
  const sea = mix => { K.set('denPlace', () => ({c:0, d:50, h:1, E:1})); K.set('denSp', sp => mix[sp] || 0); };

  // the setting: mostly mackerel here, and the open group's 10 t of mackerel landed this year (the quota full)
  let S = mk(); sea({makrell:10, torsk:1, sei:1}); quotaState().makrell = 10000;
  t.ok(tiFull('makrell', 1, S.t / 60), 'makrellkvoten er full (makrell nå ville blitt inndratt)');
  t.eq(tiHere(S.boat.pos, S.t / 60), [], 'tiHere: full makrellkvote og mest makrell her: ingen melding om tilsiktet fangst');
  t.eq(tiWarn(tiHere(S.boat.pos, S.t / 60)), null, 'ekkoloddfeltet i kartet (heatTi) får ingen melding');

  // the rule is as before (only the warning is narrowed): the main species, the marking of a catch and the set's intent
  t.ok(tiMain(S.boat.pos, S.t / 60).includes('makrell'), 'tiMain uendret: makrellen er hovedarten her');
  t.ok(catchIntent('makrell', S.boat.pos, S.t / 60, 1), 'catchIntent uendret: makrell tatt her merkes som før');
  addCatch('makrell', 2, 0, true, {how:'juksa'});
  t.eq(S.hold.filter(x => x.sp === 'makrell' && x.ti).length, 1, 'merkingen uendret: makrell på juksa kommer om bord merket som før');
  t.ok(setIntent(S.boat.pos, S.t / 60, 'garn').includes('makrell'), 'setIntent uendret (garn, line og teiner leses som før)');

  // the same without the owner aboard (no mackerel quota at all, makLimit 0): the mackerel is not named
  S = mk(); sea({makrell:10, torsk:1}); S.tripOwner = false;
  t.ok(!tiHere(S.boat.pos, S.t / 60).includes('makrell'), 'tiHere: uten makrellkvote (eieren ikke om bord): makrellen nevnes ikke');

  // the cod with its quota full is still named (the control)
  S = mk(); sea({torsk:10, makrell:2}); quotaState().torsk = codLimitNow(S.t / 60);
  t.eq(tiHere(S.boat.pos, S.t / 60), ['torsk'], 'tiHere: torskekvoten full og mest torsk her: torsken nevnes som før');
}
