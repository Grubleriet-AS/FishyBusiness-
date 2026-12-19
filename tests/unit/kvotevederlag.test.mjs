// A white sounder must not change what the landing pays (#1563). Exercise the lot and the set separately.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); K.ensureFleet(); K.applyVessel();
  S.me = S.cur; S.tripOwner = true; S.boat.status = 'fishing';
  S.t = Math.round((Date.UTC(2027, 2, 10) - K.EPOCH) / 6e4);
  const p = S.boat.pos = {x:500, y:300}, H = S.t / 60;
  K.set('denPlace', () => ({c:0, d:50, h:1, E:1}));
  K.set('denSp', sp => ({torsk:3, sei:1}[sp] || 0) / 30);
  K.quotaState().torsk = K.codLimitNow(H);
  t.ok(K.heatShown(K.heatSample(p, H), 'torsk') < 10, 'hvitt torskefelt med 3 kg torsk og 1 kg sei i timen');
  t.eq(K.tiWarn(K.tiHere(p, H)), null, 'ingen forhåndsvarsel i hvitt felt');
  t.eq(K.tiMain(p, H), ['torsk'], 'torsken utgjør fortsatt tre firedeler');
  t.eq(K.setIntent(p, H, 'garn'), ['torsk'], 'satt garn beholder merket for tilsiktet fangst');
  globalThis.fmt = globalThis.fmt || String;
  K.addCatch('torsk', 5, null, true, {how:'juksa'});
  const kg = S.hold.filter(l => l.sp === 'torsk' && l.ti).reduce((n, l) => n + l.kg, 0);
  t.eq(kg, 5, 'alle fem kilo fra juksa er tilsiktet');
  const conf = {torsk:{kg:5, kr:150}};
  t.eq(K.confPay(conf, {torsk:{kg}}).ved, 0, 'ingen utbetaling for tilsiktet fangst selv om loddet er hvitt');
  t.eq(K.confPay(conf, {}).ved, 30, 'samme verdi som bifangst gir fortsatt 30 kr');
}
