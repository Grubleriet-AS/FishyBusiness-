// The wake's profile (core/05f-kjolvann.js wakeProfile, #461): what the boat's own fields, her speed, the sea and the graphics level
// make of her Kelvin wake. A big hull draws a wake her size, a slow small boat does not break her arms, and a big sea swallows the
// wake's waves without touching its foam.
export default function (t){
  const wakeProfile = t.K.get('wakeProfile'), V = t.K.get('VESSELS');
  const P = (type, kn, sea = {}, lvl = 2) => wakeProfile(V[type], kn, sea, {lvl});
  t.ok(P('pelagisk', 17).A > 1.5, `pelagisk ved 17 knop: ${P('pelagisk', 17).A.toFixed(2)} m høye kjølvannsbølger (taket var 0,6 m for alle)`);
  t.ok(P('pelagisk', 17).A <= 2, 'aldri over 2 m');
  t.ok(P('trebat', 5.3).A < 0.35, `trebåten ved 5,3 knop: ${P('trebat', 5.3).A.toFixed(2)} m, under 0,35`);
  t.ok(P('pelagisk', 17).armBreak > 0.6, `pelagisk brekker langs armene: ${P('pelagisk', 17).armBreak.toFixed(2)}`);
  t.ok(P('trebat', 5.3).armBreak < 0.3, `trebåten ved 5,3 knop brekker knapt: ${P('trebat', 5.3).armBreak.toFixed(2)}`);
  t.ok(P('sjark', 8).armBreak > 0.6, `sjarken ved 8 knop brekker: ${P('sjark', 8).armBreak.toFixed(2)}`);
  t.ok(P('hurtigsjark', 30).pf > 0.9 && P('sjark', 30).pf === 0, 'bare et planende skrog går i plan (feltet planing, ikke navnet)');
  const calm = P('sjark', 8, {hs:0}), rough = P('sjark', 8, {hs:2.5});
  t.ok(rough.slopeGain < 0.6 * calm.slopeGain, `2,5 m sjø svelger sjarkens kjølvannsbølger: helling ${rough.slopeGain.toFixed(2)} mot ${calm.slopeGain.toFixed(2)}`);
  t.ok(P('pelagisk', 17, {hs:2.5}).slopeGain > 1.5 * rough.slopeGain, 'men ikke trålerens');
  t.ok(P('sjark', 8, {wind:18}).foamLife < P('sjark', 8, {wind:3}).foamLife, 'sterk vind bryter skummet fortere');
  t.ok(P('sjark', 8, {}, 0).slopeGain < P('sjark', 8, {}, 2).slopeGain, 'lavere grafikknivå tegner slakere kjølvann');
  t.ok(P('hurtigsjark', 30).streakLen > 3 * P('sjark', 7).streakLen, `stripa bak en planende båt er lang: ${P('hurtigsjark', 30).streakLen.toFixed(0)} m mot sjarkens ${P('sjark', 7).streakLen.toFixed(0)} m ved 7 knop`);
  t.ok(P('sjark', 8, {hs:0}).jitter > 0.3 && P('sjark', 8, {hs:2.5}).jitter > 0.95, 'armene skjelver alltid litt, og fullt i 2 m sjø');
  t.ok(P('sjark', 0).A === 0 && P('sjark', 0).armBreak === 0, 'stille båt: ingenting');
  // in a turn (Magnus 09.12.2026): a hard turn at speed whirls up the water by the stern and the arms hardly form; a gentle turn, or
  // a slow one, keeps the ordinary Kelvin wake. yr: the turn rate (rad/s); the radius v / yr, here 2 and 10 lengths
  const T = (type, kn, R) => { const b = V[type], v = kn * 0.5144; return wakeProfile(b, kn, {}, {lvl:2}, v / (R * b.len)); };
  t.ok(P('sjark', 8).turn === 0, 'rett fram: ingen sving');
  t.ok(T('sjark', 8, 2).turn > 0.8, `hard sving i fart (radius 2 lengder, 8 knop): ${T('sjark', 8, 2).turn.toFixed(2)}`);
  t.ok(T('sjark', 8, 10).turn < 0.1, `slak sving (10 lengder): ${T('sjark', 8, 10).turn.toFixed(2)}, vanlig kjølvann`);
  t.ok(T('sjark', 2, 2).turn < 0.15, `hard sving sakte (2 knop): ${T('sjark', 2, 2).turn.toFixed(2)}, lite kav`);
  t.ok(T('pelagisk', 14, 2).turn > 0.8, 'også for en stor båt: etter lengden, ikke typen');
  // a smooth strip along the hull at speed, and a big hull's bow shows its own wave system beside the stern's (Magnus' Figure 5,
  // 09.12.2026)
  t.ok(P('sjark', 8).strip > 0.8 && P('sjark', 1).strip === 0, 'en glatt stripe langs skroget i fart, ikke når hun ligger');
  t.ok(P('pelagisk', 17).bowSys > 0.5 && P('sjark', 8).bowSys < 0.1, `baugens eget bølgesystem på en stor båt (${P('pelagisk', 17).bowSys.toFixed(2)}), ikke på sjarken`);
  t.ok(P('sjark', 0).strip === 0 && P('sjark', 0).bowSys === 0, 'stille båt: ingen stripe, ingen baugbølger');
}
