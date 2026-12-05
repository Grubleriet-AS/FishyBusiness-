// The lobster in the crab pots set for it (S4, steg 191, 03.12.2026; Jonas: «S4 hummer», «Valg «for hummer»», påmelding «Automatisk»,
// fredningsområdene «Alle redskap»; docs/planer/arter-i-sor.md S4). Hummerforskriften (FOR-2021-12-23-3890 with J-140-2026): the season
// (§ 8), the sizes (§ 10), the roe (§ 11), the sign-up (§ 2); the lobster reserves (FOR-2006-07-06-883 with J-132-2026, layer 9).
export default function (t){
  const K = t.K, P = K.P, H = (m, d, h = 12) => (Date.UTC(2028, m, d, h) - K.EPOCH) / 3.6e6;
  if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js)
  K.set('S', K.newState()); t.ok(K.fkBuild(), 'fiske.json leses');
  const S = K.get('S'), T = K.SPECIES.hummer;
  t.ok(T && T.shell && T.live && T.whole && T.tail && T.nomod, 'hummeren er et skalldyr som landes levende og rund, sist i ALLSP, uten 3D-modell');
  { const A = K.get('ALLSP'), i = A.indexOf('hummer'); t.eq(A.slice(i - 2, i + 1), ['taskekrabbe', 'sjokreps', 'hummer'], 'hummeren i ALLSP etter sjøkrepsen (og før breiflabben, steg 192)'); }
  t.ok(T.pm[9] > 340 && T.pm[10] > 330 && T.pm[11] > 320 && T.cls[0][1] <= Math.min(T.pm[9], T.pm[10], T.pm[11]), 'prisen i sesongen fra sedlene (oktober–desember 2025), gulvet ikke over den laveste');
  // the season (§ 8): 1 October 08:00 (06:00 UTC), to 30 November from Vestland south, to 31 December north of it
  const ARE = P(58.46, 8.78), EGE = P(58.45, 5.99), TRD = P(63.6, 9.3), FIN = P(70.98, 25.97);
  t.ok(!K.hummerOpen(ARE, H(8, 30)) && !K.hummerOpen(ARE, H(9, 1, 5)) && K.hummerOpen(ARE, H(9, 1, 7)) && K.hummerOpen(ARE, H(10, 30)), 'sesongen åpner 1. oktober kl. 08 (ikke 30. september, ikke kl. 07)');
  t.ok(!K.hummerOpen(ARE, H(11, 15)) && K.hummerOpen(TRD, H(11, 15)) && !K.hummerOpen(TRD, H(0, 5)), 'stengt i desember fra Vestland og sørover, åpen i Trøndelag til nyttår');
  // (the independent check) Vestland's border with Møre inside the fjords, the end in Norwegian time, and the Agder line off inner Ryfylke
  t.ok(K.hummerOpen(P(62.15, 6.07), H(11, 15)) && K.hummerOpen(P(62.1, 7.2), H(11, 15)) && !K.hummerOpen(P(62.15, 5.2), H(11, 15)), 'Volda og Geirangerfjorden er Møre (åpen i desember), Stad er Vestland (stengt)');
  t.ok(K.hummerOpen(ARE, H(10, 30, 22)) && !K.hummerOpen(ARE, H(10, 30, 23)) && K.hummerOpen(TRD, H(11, 31, 22)) && !K.hummerOpen(TRD, H(11, 31, 23)), 'sesongen slutter ved midnatt norsk tid (kl. 23 UTC), 30. november i sør og 31. desember i nord');
  t.ok(K.hummerAgder(P(58.03, 7.46)) && K.hummerAgder(P(59.1, 10.2)) && !K.hummerAgder(P(59.45, 6.6)) && !K.hummerAgder(EGE), 'maksmålet: Mandal og Vestfold ja, indre Ryfylke (Hylsfjorden) og Egersund nei');
  // where (the notes' pot landings): the Skagerrak and Rogaland in October, none in Finnmark
  const best = (la0, la1, lo0, lo1, h) => { let v = 0; for (let la = la0; la <= la1; la += 0.05) for (let lo = lo0; lo <= lo1; lo += 0.1) v = Math.max(v, K.hummerAv(K.lokOfCell(P(la, lo)), h)); return v; };
  const sk = best(58.0, 59.1, 7.0, 11.0, H(9, 15)), ro = best(58.3, 59.4, 5.0, 6.4, H(9, 15)), sk6 = best(58.0, 59.1, 7.0, 11.0, H(5, 15));
  t.ok(sk > 0.2 && ro > 0.3 && sk6 < 0.05 * sk, `Skagerrak (${sk.toFixed(2)}) og Rogaland (${ro.toFixed(2)}) i oktober, nesten ingen i juni (${sk6.toFixed(3)})`);
  t.ok(best(70.3, 71.0, 22, 30, H(9, 15)) === 0 && K.hummerHere(ARE) && !K.hummerHere(FIN), 'ingen i Finnmark');
  { const ar = K.AREAS.hum; t.ok(ar(null, 20) === 1 && ar(null, 50) > 0.3 && ar(null, 50) < 0.7 && ar(null, 70) === 0, 'ikke dypere enn rundt 60 m (HI: 5–40 m)'); }
  // the sizes (§ 10) and the roe (§ 11), with the dice held still
  { const r0 = Math.random; Math.random = () => 0.5;
    try {
      t.ok(K.letGo('hummer', 0.38, EGE, H(9, 15)) && !K.letGo('hummer', 0.9, EGE, H(9, 15)) && K.letGo('hummer', 0.9, ARE, H(9, 15)) && !K.letGo('hummer', 0.6, ARE, H(9, 15)),
        'minstemålet 90 mm (0,42 kg) overalt, maksmålet 115 mm (0,85 kg) fra svenskegrensa til og med Agder (Arendal), ikke i Rogaland (Egersund)');
      t.ok(K.letGo('hummer', 0.6, ARE, H(11, 15)), 'etter sesongen slippes hummeren ut (§ 12)');
      Math.random = () => 0.05; t.ok(K.letGo('hummer', 0.6, EGE, H(9, 15)), 'rognhummer slippes ut (HUM.rogn av fangsten)');
    } finally { Math.random = r0; } }
  // the pots: without the rig no lobster (60 mm vents only in the lobster rig); with it the lobster in the season, the crab as before
  { const d0 = K.get('density'), luck0 = K.get('luck');
    K.set('density', sp => sp === 'hummer' ? 0.002 : sp === 'krabbe' || sp === 'taskekrabbe' ? 0.002 : 0); K.set('luck', () => 1);   // (little of each, so the pots do not fill)
    try {
      const soak = (rig, H0) => { const s = {kind:'teine', pot:'big', n:12, a:EGE, b:EGE, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, bait:'makrell', cond:1}; if (rig) s[rig] = 1;
        for (let h = 1; h <= 24; h++){ S.t = s.tSet + h * 60; K.soakHour(s, H0 + h); } return s.acc; };
      const kg = (A, sp) => (A[sp] || {}).kg || 0, a = soak(null, H(9, 15)), b = soak('hu', H(9, 15)), c = soak('hu', H(7, 15)), d = soak('kr', H(9, 15));
      t.ok(kg(a, 'hummer') === 0 && kg(d, 'hummer') === 0 && kg(b, 'hummer') > 0 && kg(c, 'hummer') === 0, `bare teiner satt for hummer tar hummer, og bare i sesongen (${kg(b, 'hummer').toFixed(1)} kg på et døgn i oktober, 0 i august)`);
      t.near(kg(b, 'krabbe') / kg(a, 'krabbe'), K.HU.crab, 0.02, 'satt for hummer tar de krabben som krabbeteinene');
    } finally { K.set('density', d0); K.set('luck', luck0); S.t = 0; } }
  // the rig: offered only in the season and where the lobster is; the remembered choice the same; Finnmark and August go out for crab
  { S.pgear.pots.big = 12; S.pgear.bait = {makrell:50}; S.boat.pos = {...EGE}; S.pgear.potRig = 'hummer';
    S.t = H(9, 15) * 60; t.ok((K.cycleSpec('teine', null, 12) || {}).hu === true && K.potSp() === 'hummer', 'i sesongen i Rogaland: driftsplanen setter teinene for hummer når det ble valgt sist');
    S.t = H(7, 15) * 60; t.ok(!(K.cycleSpec('teine', null, 12) || {}).hu && !(K.cycleSpec('teine', {hu:true}, 12) || {}).hu && K.potSp() === 'krabbe', 'i august: for krabbe, også når hummer ble valgt sist eller nå');
    S.t = H(9, 15) * 60; S.boat.pos = {...FIN}; t.ok(!(K.cycleSpec('teine', {hu:true}, 12) || {}).hu, 'i Finnmark (ingen hummer): for krabbe');
    S.pgear.potRig = 'krabbe'; S.t = 0; }
  // the sign-up (§ 2): the first set for the lobster in a season signs the boat up, once a year, with a participant number
  { S.humReg = undefined; S.t = H(9, 2) * 60; const r1 = K.hummerReg(), r2 = K.hummerReg(); S.t = (Date.UTC(2029, 9, 2, 12) - K.EPOCH) / 6e4; const r3 = K.hummerReg();
    t.ok(r1 && /^H-\d{5}$/.test(r1.nr) && r1 === r2 && r3.y === r1.y + 1, `påmeldingen: deltakernummer ${r1 && r1.nr}, én gang per sesong`); S.t = 0; S.humReg = undefined; }
  // «haul and set again» keeps the lobster rig (startSet caught; at Senja, whose map the unit tests have)
  { const st0 = K.get('startSet'), hs0 = K.get('hsAt'), q = P(69.4, 17.2); let cap = null;
    K.set('startSet', (kind, spec) => { cap = spec; return null; }); K.set('hsAt', () => 0.3);
    try { const s = {id:'hu1', kind:'teine', pot:'big', n:12, a:q, b:{x:q.x + 0.3, y:q.y}, tSet:0, acc:{}, dead:0, bait:'makrell', cond:1, hu:1};
      S.sets.push(s); S.boat.pos = {...q}; S.boat.gop = {op:'haul', kind:'teine', sid:s.id, n:12, done:12, prog:0, reset:true, kg:0, rel:0, soak:24, dead:0, a:{...q}, b:{...q}};
      try { K.finishHaul(S.boat.gop, 1); } catch (e){ t.note('finishHaul: ' + e.message); }
      t.ok(cap && cap.hu === true && !cap.kr, `trekk og sett ut igjen: teinene ut igjen for hummer (${JSON.stringify(cap)})`); }
    finally { K.set('startSet', st0); K.set('hsAt', hs0); S.sets = []; S.boat.gop = null; } }
  // the rules: closed season blocks, the open season says the sizes and the sign-up (§§ 2-11)
  { const js = q => JSON.stringify(K.rulesAt(q));
    t.ok(js({p:EGE, H:H(7, 15), len:10, gear:'teiner', sp:'hummer'}).includes('hu8') && js({p:EGE, H:H(9, 15), len:10, gear:'teiner', sp:'hummer'}).includes('hu10'), 'reglene: fredningstid i august (hu8), sesongen i oktober (hu10)'); }
  // the lobster reserves (layer 9): an area of §§ 1/3 bans nets and pots but not the jig
  { const L = K.get('RU').L[9]; t.ok(L && L.f.length >= 70, `fredningsområdene for hummer er i reglene (${L ? L.f.length : 0} områder)`);
    let hit = null; if (L) for (const f of L.f){ if (!/andre redskaper enn/i.test(f.a.merknader || '')) continue; const c = {x:(f.bb[0] + f.bb[2]) / 2, y:(f.bb[1] + f.bb[3]) / 2}; if (K.ruAt(9, c).length){ hit = c; break; } }
    const has = (g, k) => JSON.stringify(K.rulesAt({p:hit, H:H(5, 15), len:10, gear:g})).includes('"k":"' + k + '"');
    t.ok(hit && has('garn', 'hf1') && has('teiner', 'hf1') && !has('juksa', 'hf1'), 'i et fredningsområde for hummer (§ 1): garn og teiner sperret, juksa lov'); }
  // (the independent check) the § 1/§ 3 areas «langs hele sjølinjen ned til 50 meters dyp» stop the nets only to 50 m
  { const L = K.get('RU').L[9], d0 = K.get('depthF'); let c50 = null;
    for (const f of L.f){ if (!/andre redskaper enn/i.test(f.a.merknader || '') || !/50 meters dyp/i.test(f.a.merknader || '')) continue; const c = {x:(f.bb[0] + f.bb[2]) / 2, y:(f.bb[1] + f.bb[3]) / 2}; if (K.ruAt(9, c).length){ c50 = c; break; } }
    const has = (k, dep) => { K.set('depthF', () => dep); try { return JSON.stringify(K.rulesAt({p:c50, H:H(5, 15), len:10, gear:'garn'})).includes('"k":"' + k + '"'); } finally { K.set('depthF', d0); } };
    t.ok(c50 && has('hf1', 20) && !has('hf1', 80), 'et område «ned til 50 meters dyp»: garn sperret på 20 m, lov på 80 m'); }
}
