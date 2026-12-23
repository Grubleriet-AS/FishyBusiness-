// The wrasse in its own pots (S5, steg 193, 03.12.2026; Jonas: «Egen leppefiskteine», «Per stykk, levende», «Én art, tre slag», «Åpen
// gruppe, 10 000 stk»; docs/planer/arter-i-sor.md S5). J-246-2025 (2026) and J-201-2026 (2027), read on fiskeridir.no 03.12.2026:
// § 3 the open group's 10 000, § 4 the season, § 8 the sizes, § 16 100/400 pots. Sak 19/2025 table 2.3 for the kinds by region.
export default function (t){
  const K = t.K, P = K.P, H = (y, m, d, h = 12) => (Date.UTC(y, m, d, h) - K.EPOCH) / 3.6e6;
  K.set('S', K.newState()); t.ok(K.fkBuild(), 'fiske.json leses');
  const T = K.SPECIES.leppefisk, LEP = K.get('LEP');
  t.ok(T && T.shell && T.live && T.whole && T.tail && T.nomod && T.stkSale, 'leppefisken: bare i teiner, levende, rund, sist i ALLSP, ikke tegnet i fiskekarene, selges per stykk');
  { const A = K.get('ALLSP'); t.eq(A.slice(-3), ['breiflabb', 'leppefisk', 'snabeluer'], 'leppefisken etter breiflabben i ALLSP, og bare snabelueren (steg 32a) etter den'); }
  t.ok(!K.get('SP').includes('leppefisk') && K.get('PLAYSP').includes('leppefisk'), 'ikke i fiskelistene (juksa, garn, line), men en av spillerens arter');
  // the price a piece: the class's price a kilo times the kind's mean weight (16.8, 16.8 and 40 kr in August)
  const pc = k => T.pm[7] * T.cls[k][1] / T.cls[0][1] * LEP.w[k];
  t.ok(Math.abs(pc(0) - 16.8) < 1 && Math.abs(pc(1) - 16.8) < 1.5 && Math.abs(pc(2) - 40) < 2.5, `prisen per stykk i august: grønngylt ${pc(0).toFixed(1)}, bergnebb ${pc(1).toFixed(1)}, berggylt ${pc(2).toFixed(1)} kr`);
  t.ok(T.cls.every((c, k) => c[1] <= Math.min(...T.pm.slice(6, 10)) * T.cls[k][1] / T.cls[0][1] + 1e-6), 'gulvet ikke over sesongens laveste måned');
  // § 4: 2026 13 July 08:00 south, 27 July north; 2027 12 and 26 July; closes 20 October 20:00 (Norwegian summer time, UTC+2)
  const EGE = P(58.45, 5.9), ALE = P(62.47, 6.0), ARE = P(58.46, 8.78);
  t.ok(!K.lepOpen(EGE, H(2026, 6, 13, 5.9)) && K.lepOpen(EGE, H(2026, 6, 13, 6.1)) && !K.lepOpen(EGE, H(2027, 6, 12, 5.9)) && K.lepOpen(EGE, H(2027, 6, 12, 6.1)), 'åpner 13. juli 2026 og 12. juli 2027 kl. 08 sør for 62° N');
  t.ok(!K.lepOpen(ALE, H(2027, 6, 20)) && !K.lepOpen(ALE, H(2027, 6, 26, 5.9)) && K.lepOpen(ALE, H(2027, 6, 26, 6.1)), 'åpner 26. juli 2027 kl. 08 nord for 62° N');
  t.ok(K.lepOpen(EGE, H(2027, 9, 20, 17.9)) && !K.lepOpen(EGE, H(2027, 9, 20, 18.1)) && !K.lepOpen(EGE, H(2027, 0, 15)) && !K.lepOpen(ALE, H(2027, 11, 1)), 'stenger 20. oktober kl. 20, stengt om vinteren');
  t.ok(K.letGo('leppefisk', 0.045, EGE, H(2027, 9, 25)) && !K.letGo('leppefisk', 0.045, EGE, H(2027, 7, 15)), 'leppefisk utenfor sesongen slippes ut');
  t.eq(K.lepWhen(EGE, H(2026, 11, 3)).slice(0, 1).concat(K.lepWhen(EGE, H(2026, 11, 3))[2]), ['12. juli 2027 kl. 08', 'J-201-2026'], 'neste åpning etter sesongen er neste års, med J-meldingen');
  // the regions of sak 19/2025 and their kinds: the Skagerrak bergnebb, Vestlandet grønngylt, north of 62° N no grønngylt
  t.eq([K.lepReg(ARE), K.lepReg(EGE), K.lepReg(ALE)], [0, 1, 2], 'Sørlandet øst for Lista, Vestlandet til 62° N, nord for 62° N');
  const mE = K.lepMix(EGE), mA = K.lepMix(ARE), mN = K.lepMix(ALE);
  t.ok(mE.p[0] > 0.75 && mA.p[1] > 0.7 && mN.p[0] === 0 && mN.p[1] > 0.6, `slagene: Vestlandet grønngylt ${mE.p[0].toFixed(2)}, Sørlandet bergnebb ${mA.p[1].toFixed(2)}, nord bergnebb ${mN.p[1].toFixed(2)}`);
  // § 8: the shares kept, and the draw: the kept ones within the sizes, the rest outside
  t.ok([0, 1, 2].every(k => K.lepKeep(k) > 0.3 && K.lepKeep(k) < 0.95) && K.lepKeep(2) < K.lepKeep(0), 'andelen over minstemålet; berggylten har også maksmål og beholdes minst');
  { let bad = 0, kept = 0; for (let i = 0; i < 4000; i++){ const f = K.lepDraw(EGE); const ok = f.cm >= LEP.min[f.k] && !(LEP.max[f.k] && f.cm > LEP.max[f.k]); if (ok !== f.ok) bad++; if (f.ok) kept++; }
    t.ok(bad === 0 && Math.abs(kept / 4000 - mE.kn) < 0.04, `trekningen følger § 8 (feil ${bad}), andelen beholdt ${(kept / 4000).toFixed(2)} mot ${mE.kn.toFixed(2)}`); }
  // where and when: the notes' pot landings, Rogaland and Vestlandet in July-September, nothing in winter
  const av = (p, h) => K.lepAv(K.lokOfCell(p), h);
  t.ok(av(EGE, H(2027, 7, 15)) > 0.3 && av(EGE, H(2027, 0, 15)) < 0.05, `Rogaland: i august (${av(EGE, H(2027, 7, 15)).toFixed(2)}), ikke i januar`);
  t.ok(K.lepHere(EGE) && K.lepHere(ARE) && !K.lepHere(P(69.65, 18.95)), 'der sedlene har den: Rogaland og Skagerrak, ikke i Troms');
  // the pots: the species they are set for, the room by the boat (§ 16's 400 at most, none on the big vessels)
  t.eq(K.potSp('lep'), 'leppefisk', 'leppefiskteinene er satt for leppefisk');
  const V = K.VESSELS, caps = Object.keys(V).map(k => [k, K.lepCap(k)]);
  t.ok(caps.every(([k, c]) => c <= 400 && (V[k].cls === 'hav' || V[k].len > 22 ? c === 0 : c > 0 || V[k].len < 5.5)), 'plass til leppefiskteiner på kystbåtene, høyst 400, ingen på havbåtene');
  t.ok(K.lepCap('snekke') > 0 && K.lepCap('snekke') < K.lepCap('sjark'), `snekka har plass (${K.lepCap('snekke')}), sjarken mer (${K.lepCap('sjark')})`);
  t.ok(LEP.q === 10000 && LEP.n[0] === 100 && LEP.n[1] === 400, 'åpen gruppe 10 000 stk., 100 teiner til og med Agder og 400 lenger nord');
  // the room on deck at a time (23.12.2026): a string or half of one on the open boats, more on the larger, never over the room she has in all
  t.eq(['skiff', 'trebat', 'sjark', 'kyst15', 'kyst21'].map(k => K.lepDeck(k)), [12, 12, 45, 100, 150], 'på dekk om gangen: 12 på de åpne båtene, 45 på sjarken, 100 og 150 på kystbåtene');
  t.ok(Object.keys(V).every(k => K.lepDeck(k) <= K.lepCap(k) && K.lepDeck(k) * K.POTS.lep.kg <= (V[k].deckCargo || 0) + 1e-9 || !K.lepCap(k)), 'aldri mer på dekk enn plassen i alt og det dekket bærer');
  // the string: 20 pots 8 m apart, on 2 m of water or more; the crab pots' strings keep their 5 m
  t.ok(K.get('LEP_LENKE') === 20 && K.POTS.lep.km === 0.008, 'en lenke er høyst 20 teiner med 8 m mellom');
  // the bait: crab before shrimp, the wish first, none when there is not enough for the whole string
  { const S = K.get('S'), pg = S.pgear, B = K.baitOf(pg); for (const k of Object.keys(B)) B[k] = 0; const kg = 20 * K.POTS.lep.agn;
    t.ok(K.lepBait(20) === null, 'uten agn om bord: null');
    B.makrell = 100; t.ok(K.lepBait(20) === null && K.lepBait(20, 'makrell') === null, 'makrell går ikke i leppefiskteina');
    B.reke = kg; t.eq([K.lepBait(20), K.lepBait(21)], ['reke', null], 'reke når det er nok til hele lenka, ellers uten');
    B.krabbe = kg; t.eq([K.lepBait(20), K.lepBait(20, 'reke')], ['krabbe', 'reke'], 'krabbe først, men det spilleren velger når det rekker');
    pg.pots.lep = 0; t.eq(K.lepChoices(pg).length, 0, 'ingen valg uten leppefiskteiner om bord');
    pg.pots.lep = 45; t.eq(K.lepChoices(pg).map(c => c.n + ' ' + c.bait), ['20 krabbe', '20 reke', '10 krabbe', '10 reke'], 'valgene: hele lenka og en halv, med hvert agn som rekker');
    B.krabbe = B.reke = 1; t.eq(K.lepChoices(pg).map(c => c.n + ' ' + c.bait), ['20 null', '10 krabbe', '10 reke'], 'agn til en halv lenke: hel uten agn, halv med');
    pg.pots.lep = 7; B.krabbe = B.reke = 0; t.eq(K.lepChoices(pg).map(c => c.lbl[0]), ['7 leppefiskteiner · uten agn'], 'sju teiner og ikke noe agn: ett valg');
    // the bait goes with the pots that went out
    B.krabbe = 5; const kr0 = K.tripOf(S.boat).baitKr || 0; K.lepBaitUse({n:12, bait:'krabbe'}); t.ok(Math.abs(B.krabbe - 3.8) < 1e-9 && K.tripOf(S.boat).baitKr > kr0, 'agnet til 12 teiner er 1,2 kg, og det føres på turen');
    K.lepBaitUse({n:12, nb:1}); t.ok(Math.abs(B.krabbe - 3.8) < 1e-9, 'uten agn: ingenting trekkes'); pg.pots.lep = 0; }
  // the depth: all alive to 10 m, fewer from deeper water, never none
  t.ok(K.lepUp(2) === 1 && K.lepUp(10) === 1 && K.lepUp(15) < 0.7 && K.lepUp(15) > 0.6 && K.lepUp(60) === 0.3, 'levende opp: alle fra 10 m, ' + K.lepUp(15).toFixed(2) + ' fra 15 m, 0,30 fra dypt vann');
  // an hour's soak: without bait 0.6 of the catch; a string set before 23.12.2026 (neither bait nor nb) as with bait and whatever the depth
  { const S = K.get('S'), d0 = K.get('density'), l0 = K.get('luck'); K.set('density', sp => sp === 'leppefisk' ? 0.02 : 0); K.set('luck', () => 1);   // (little of it, so the pots do not fill)
    const run = o => { S.cstk = {}; S.lstk = {}; const s = Object.assign({id:'q', kind:'teine', pot:'lep', n:20, a:EGE, b:EGE, depth:6, tSet:H(2027, 7, 15) * 60, acc:{}, dead:0}, o); for (let h = 1; h <= 24; h++){ S.t = s.tSet + h * 60; K.soakHour(s, H(2027, 7, 15) + h); } const a = s.acc.leppefisk || {kg:0}; return {kg:a.kg, dead:s.dead}; };
    const b = run({bait:'krabbe'}), nb = run({nb:1}), old = run({}), oldDeep = run({depth:18}), deep = run({bait:'krabbe', depth:18});
    t.ok(b.kg > 0 && Math.abs(nb.kg / b.kg - 0.6) < 0.05, `uten agn fisker lenka ${(nb.kg / b.kg).toFixed(2)} av det den gjør med`);
    t.ok(Math.abs(b.kg / old.kg - 0.5) < 0.03, `en ny lenke tar halvparten av en fra før (${(b.kg / old.kg).toFixed(2)})`);
    t.ok(old.kg > 0 && Math.abs(oldDeep.kg / old.kg - 1) < 1e-6 && Math.abs(oldDeep.dead - old.dead) < 1e-6, 'en lenke som sto ute før endringen, fisker som før, også på dypere vann');
    t.ok(Math.abs(deep.kg / b.kg - K.lepUp(18)) < 0.05 && deep.dead > b.dead, `fra 18 m: ${(deep.kg / b.kg).toFixed(2)} levende av det på 6 m, resten døde`); S.cstk = {}; S.lstk = {}; K.set('density', d0); K.set('luck', l0); S.t = 0; }
  // its own stock layer: the wrasse and the crabs in one cell do not fish each other down
  { const S = K.get('S'); S.cstk = {}; S.lstk = {}; const l0 = K.stockAt(EGE, 'leppefisk'), c0 = K.stockAt(EGE, 'taskekrabbe'); K.takeStock(EGE, 300, 'leppefisk', true);
    const l1 = K.stockAt(EGE, 'leppefisk'), c1 = K.stockAt(EGE, 'taskekrabbe'); K.takeStock(EGE, 300, 'taskekrabbe', true);
    t.ok(l1 < l0 && c1 === c0 && K.stockAt(EGE, 'leppefisk') === l1 && T.stk === 'lstk', `egen bestand: leppefisken ${l0}→${l1.toFixed(3)}, krabben urørt (${c1}), og krabbens uttak rører ikke leppefisken`); }
}
