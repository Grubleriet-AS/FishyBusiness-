// The anglerfish in the nets (steg 192, 03.12.2026; Jonas: «Breiflabb i garna», «Eget breiflabbgarn», «Står i 2–4 døgn», «Garnet kan
// ikke settes»; docs/planer/arter-i-sor.md «Breiflabb»). Høstingsforskriften (FOR-2021-12-23-3910, read 03.12.2026): § 19 b 360 mm, § 18
// every fourth day, § 39 no nets for it north of 62° N 20 December-20 May, § 47 nr. 2 60 cm with nets.
export default function (t){
  const K = t.K, P = K.P, H = (m, d, h = 12) => (Date.UTC(2028, m, d, h) - K.EPOCH) / 3.6e6;
  if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js)
  K.set('S', K.newState()); t.ok(K.fkBuild(), 'fiske.json leses');
  const S = K.get('S'), T = K.SPECIES.breiflabb, SELQ = K.get('SELQ');
  t.ok(T && !T.shell && !T.live && T.whole && T.tail && T.nomod && !T.stk && !T.nostk, 'breiflabben er en fisk i fellesbestanden, landes rund, sist i ALLSP, uten 3D-modell');
  { const A = K.get('ALLSP'), i = A.indexOf('breiflabb'); t.eq(A.slice(i - 1, i + 1), ['hummer', 'breiflabb'], 'breiflabben i ALLSP etter hummeren (og før leppefisken, S5)'); }
  t.ok(K.get('SP').includes('breiflabb') && K.get('PLAYSP').includes('breiflabb'), 'breiflabben er en av spillerens fisk (SP, PLAYSP)');
  t.ok(Math.min(...T.pm) >= 34 && Math.max(...T.pm) <= 39 && T.cls[0][1] <= Math.min(...T.pm), 'prisen fra sedlene (35–39 kr/kg i 2025), gulvet ikke over den laveste måneden');
  // § 47 nr. 2: 60 cm with nets, 2.47 kg by the length-weight; let go under it (the dice held still)
  t.near(K.minKgAt('breiflabb', P(62.5, 6.1)), 2.47, 0.02, 'minstemålet 60 cm er 2,47 kg');
  { const r0 = Math.random; Math.random = () => 0.5;
    try { t.ok(K.letGo('breiflabb', 2.3, P(62.5, 6.1), H(7, 15)) && !K.letGo('breiflabb', 2.7, P(62.5, 6.1), H(7, 15)), 'breiflabb under 60 cm slippes ut, over beholdes'); }
    finally { Math.random = r0; } }
  // § 39: north of 62° N from 20 December to 20 May (Norwegian time), never south of it
  const ALE = P(62.47, 6.0), BOD = P(67.3, 14.2), EGE = P(58.45, 5.9);
  t.ok(K.brfClosed(ALE, H(11, 20, 2)) && K.brfClosed(ALE, H(2, 15)) && K.brfClosed(ALE, H(4, 20)) && !K.brfClosed(ALE, H(4, 21, 6)) && !K.brfClosed(ALE, H(11, 19, 12)) && !K.brfClosed(ALE, H(7, 15)),
    'fredningen nord for 62° N: 20. desember til og med 20. mai (Ålesund), åpen 21. mai og 19. desember');
  t.ok(!K.brfClosed(EGE, H(2, 15)) && !K.brfClosed(EGE, H(11, 25)), 'ingen fredning sør for 62° N (Egersund)');
  // where and when (the notes' net landings of boats under 11 m): Møre in summer, the north in autumn, the north's winter thin
  const av = (p, h) => K.breiflabbAv(K.lokOfCell(p), h);
  const best = (la0, la1, lo0, lo1, h) => { let v = 0; for (let la = la0; la <= la1; la += 0.05) for (let lo = lo0; lo <= lo1; lo += 0.1) v = Math.max(v, av(P(la, lo), h)); return v; };
  const mo7 = best(62.2, 63.0, 5.5, 7.5, H(6, 15)), mo2 = best(62.2, 63.0, 5.5, 7.5, H(1, 15)), vf9 = best(67.8, 68.4, 13.5, 15.5, H(8, 15)), vf2 = best(67.8, 68.4, 13.5, 15.5, H(1, 15));
  t.ok(mo7 > 0.8 && mo2 < 0.4 * mo7, `Møre: mye i juli (${mo7.toFixed(2)}), lite i februar (${mo2.toFixed(2)})`);
  t.ok(vf9 > 0.4 && vf2 < 0.2 * vf9, `Vestfjorden: i september (${vf9.toFixed(2)}), nesten ingen i februar (${vf2.toFixed(3)})`);
  t.ok(K.teineHere(K.get('BREIF_AV'), ALE) && K.teineHere(K.get('BREIF_AV'), EGE), 'der sedlene har den: Møre og Rogaland');
  // the gear: the monkfish net takes it, the cod net a little, the jig and the line next to none
  t.ok(SELQ['garn:breiflabb'].breiflabb >= 5 * SELQ.garn.breiflabb && SELQ.garn.breiflabb > 0 && K.jigTake('breiflabb', H(7, 15), 'mark') < 0.05 && SELQ['line:bank'].breiflabb < 0.1, 'breiflabbgarnet tar den, torskegarna litt, juksa og line nesten ikke');
  t.ok(SELQ['garn:breiflabb'].torsk < 0.2 && SELQ['garn:breiflabb'].breiflabb >= 5 * SELQ['garn:breiflabb'].torsk, 'breiflabbgarnet tar lite torsk mot breiflabben');
  // the soak (§ 18, Jonas «Står i 2–4 døgn»): its own curve, best after about two days, where the cod net's is about a day
  { const b = K.soakBest('brf').h, g = K.soakBest('garn').h; t.ok(b >= 40 && b <= 72 && g < 36, `breiflabbgarnet holder mest etter ${b} timer, torskegarnet etter ${g}`);
    t.ok(K.soakFresh('brf', 72, 12) >= 40 && K.soakFresh('garn', 72, 12) < 40, 'etter tre døgn i sommervann (12 grader) er breiflabben B, garnfisken i torskegarn dårligere'); }
  t.ok(K.heatSoakShare('brf', 12) < K.heatSoakShare('garn', 12) && K.heatSoakShare('brf', 24) === 1, 'fangstmerkene regner breiflabbgarnet med dets egen kurve (et kort sett gir mindre av et døgn enn torskegarnet)');
  // a string in the sea: the monkfish net soaks on its own curve (soakKind), and takes about the share SELQ gives against the cod net
  { const dp0 = K.get('denPlace'), ds0 = K.get('denSp'), luck0 = K.get('luck'), q = P(69.4, 17.2);   // (at Senja, whose map the unit tests have)
    const sk0 = K.get('skreiShare'), gv0 = K.get('gearVertF');
    K.set('denPlace', p => ({p})); K.set('denSp', sp => sp === 'breiflabb' ? 0.01 : sp === 'torsk' ? 0.01 : 0); K.set('luck', () => 1); K.set('skreiShare', () => 0); K.set('gearVertF', () => 1);   // (no map in the unit tests: no skrei, no day and night)
    try {
      const soak = (ty, mesh, hrs) => { const s = {kind:'garn', ty, mesh, n:30, a:q, b:{x:q.x + 0.9, y:q.y}, tSet:0, acc:{}, dry:true, cond:1};
        for (let h = 1; h <= hrs; h++){ S.t = h * 60; K.soakHour(s, h); } return s.acc; };
      const kg = (A, sp) => (A[sp] || {}).kg || 0, bf = soak('breiflabb', 360, 48), cn = soak('bunn', 180, 48);
      t.ok(kg(bf, 'breiflabb') > 5 * kg(cn, 'breiflabb') && kg(cn, 'breiflabb') > 0 && kg(bf, 'torsk') < 0.5 * kg(cn, 'torsk'), `to døgn: breiflabbgarnet ${kg(bf, 'breiflabb').toFixed(0)} kg breiflabb, torskegarnet ${kg(cn, 'breiflabb').toFixed(1)} kg; torsk ${kg(bf, 'torsk').toFixed(1)} mot ${kg(cn, 'torsk').toFixed(1)} kg`);
      const b24 = soak('breiflabb', 360, 24), b72 = soak('breiflabb', 360, 72);
      t.ok(kg(b72, 'breiflabb') > 1.15 * kg(b24, 'breiflabb'), `breiflabbgarnet fisker videre det andre og tredje døgnet (${kg(b24, 'breiflabb').toFixed(0)} → ${kg(b72, 'breiflabb').toFixed(0)} kg)`);
    } finally { K.set('denPlace', dp0); K.set('denSp', ds0); K.set('luck', luck0); K.set('skreiShare', sk0); K.set('gearVertF', gv0); S.t = 0; } }
  // the rules: the closed season says § 39, the open season the mesh, the tending and the size
  { const js = q => JSON.stringify(K.rulesAt(q));
    t.ok(js({p:ALE, H:H(2, 15), len:10, gear:'garn'}).includes('"k":"bf39"') && js({p:ALE, H:H(7, 15), len:10, gear:'garn'}).includes('"k":"bf19"') && !js({p:ALE, H:H(7, 15), len:10, gear:'teiner'}).includes('bf19'), 'reglene: fredningen i mars (bf39), 360 mm og røkting i juli (bf19), ikke for teiner'); }
  // the Fiskeguide's soak card and the badge follow the species
  t.ok(K.NETTY.breiflabb && K.NETOPT.some(o => o[0] === 'breiflabb' && o[1] === 360), 'breiflabbgarnet på 360 mm er et garn i NETTY og NETOPT');
}
