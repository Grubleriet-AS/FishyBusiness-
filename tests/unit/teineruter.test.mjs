// Sak #1137 (29.12.2026, spillere på Discord: «etter setting av teiner så kommer firkanten»): the shellfish layers (S.cstk of the king
// crab, the brown crab, the Norway lobster and the lobster, S.lstk of the wrasse) were read and fished one 2 km cell at a time, a cell
// held about 650 kg, and no crab came in from round it. 30 pots on a good place took more than that in a day, so the cell went to the
// floor (0.1) and the sounder's map showed it as an empty square with sharp edges, and the catch followed the square. They are now read
// and taken between the four nearest cells by the same weights as the fish (stockW), fill from the cells round them (stkHourLayer), the
// crabs and the lobsters hold what a cell holds of fish, and what a string takes thins out the crab within its reach
// (KC.near in 10-gear.js), so that a week's catch is about what it was.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.haill = null;
  const FEM = ['krabbe', 'taskekrabbe', 'sjokreps', 'hummer', 'leppefisk'], p = {x:300.4, y:400.7}, H0 = 1000;
  const lag = sp => K.SPECIES[sp].stk || 'cstk', clean = () => { S.stock = {}; S.bstk = {}; S.sstk = {}; S.cstk = {}; S.lstk = {}; S.wq = null; };
  // the largest step between points 10 m apart along a line through (p.x, y), both ways
  const sprang = (sp, q) => { let j = 0; for (const [dx, dy] of [[1, 0], [0, 1]]){ let prev = null; for (let i = -300; i <= 300; i++){ const v = K.stockAt({x:q.x + dx * i / 100, y:q.y + dy * i / 100}, sp, H0); if (prev !== null) j = Math.max(j, Math.abs(v - prev)); prev = v; } } return j; };

  for (const sp of FEM){
    // 1. no hard edge, however hard the place is fished (down to the floor)
    clean(); for (let i = 0; i < 40; i++) K.takeStock(p, 500, sp);
    const j = sprang(sp, p), lo = K.stockAt(p, sp, H0);
    t.ok(lo < 0.3 && j < 0.01, `${sp}: tynnet ut til ${lo.toFixed(2)} der teinene står, uten skarp kant (største sprang på 10 m ${j.toFixed(4)})`);
    t.ok(Object.values(S[lag(sp)]).every(v => v >= 0.1 - 1e-12), `${sp}: ingen rute under gulvet 0,1`);
    // 2. what is taken comes off the four nearest cells by the weights it is read with, and is the catch
    clean(); K.takeStock(p, 20, sp); { const m = S[lag(sp)], W = K.stockW(p), tot = Object.values(m).reduce((a, v) => a + 1 - v, 0);
      t.ok(Object.keys(m).length === 4 && W.every(([k, w]) => Math.abs((1 - m[k]) - w * tot) < 1e-9), `${sp}: uttaket fordeles på de fire nærmeste rutene med vektene til stockW (${Object.keys(m).length} ruter)`); }
    // 3. a square from an old save (one cell at the floor) is soft at once, and fills from round it
    clean(); S[lag(sp)][K.stockIdx(p)] = 0.1; t.ok(sprang(sp, {x:301, y:401}) < 0.01, `${sp}: en firkant fra en gammel lagring leses uten skarp kant`);
    { const mid = {x:301, y:401}, v0 = K.stockAt(mid, sp, H0); for (let h = 1; h <= 72; h++) K.stockHour(H0 + h); const v3 = K.stockAt(mid, sp, H0 + 72), nb = K.stockAt({x:303, y:401}, sp, H0 + 72); for (let h = 73; h <= 336; h++) K.stockHour(H0 + h); const v14 = K.stockAt(mid, sp, H0 + 336);
      t.ok(v3 > v0 + 0.4 && nb < 1 && nb > 0.8 && v14 > 0.9, `${sp}: det siger inn fra rutene rundt (${v0.toFixed(2)} → ${v3.toFixed(2)} etter 3 døgn, naboen ${nb.toFixed(2)}, ${v14.toFixed(2)} etter 14)`); }
  }
  // 4. the layer comes all the way back, and does not spread without end (it is saved with the game)
  clean(); for (let h = 1; h <= 24 * 60; h++){ if (h <= 24 * 30) K.takeStock(p, 10, 'krabbe'); K.stockHour(H0 + h); if (h === 24 * 30) t.ok(Object.keys(S.cstk).length < 400, `krabbelaget etter 30 døgns fiske på ett sted: ${Object.keys(S.cstk).length} ruter`); }
  t.ok(K.stockAt(p, 'krabbe', H0) > 0.95, `krabben er tilbake 30 døgn etter (${K.stockAt(p, 'krabbe', H0).toFixed(3)})`);

  // 5. the catch: a week, hauled every day, at the density of the best places along the coast (the median of tests/teineuke.py's), with the
  // brown crab that comes in the same pots and shares the layer: few, middling and the most pots the boats have, on one place and moved 1 km a day. før: the
  // same runs on the code before the change (29.12.2026), kg. The mean of the six is what KC, TK, KR, HU and LPQ are set by
  const FOR = {krabbe:[{krabbe:0.6}, [6, 12, 30], {}, [1114, 2100, 1862, 3199, 4128, 5458]], taskekrabbe:[{taskekrabbe:0.45}, [6, 12, 30], {}, [792, 1765, 1128, 2623, 2177, 3835]], sjokreps:[{sjokreps:0.65, taskekrabbe:0.05}, [6, 12, 30], {kr:1}, [132, 152, 223, 290, 359, 639]], hummer:[{hummer:0.53, taskekrabbe:0.16}, [6, 12, 30], {hu:1}, [41, 67, 50, 113, 75, 179]], leppefisk:[{leppefisk:0.5}, [60, 120, 300], {pot:'lep', bait:'krabbe'}, [261, 283, 469, 551, 874, 1277]]};
  const d0 = K.get('density'), l0 = K.get('luck'), o0 = K.get('lepOpen'), h0 = K.get('hummerOpen');
  try { K.set('luck', () => 1); K.set('lepOpen', () => true); K.set('hummerOpen', () => true);
    for (const sp of FEM){ const [den, N, x, for0] = FOR[sp], na = []; K.set('density', (s, q, H) => den[s] ? den[s] * K.stockAt(q, s, H) : 0);
      const day = (d, n, a) => { const s = Object.assign({id:'q', kind:'teine', pot:'big', n, a, b:a, depth:6, tSet:(H0 + d * 24) * 60, acc:{}, dead:0, bait:'makrell', cond:1}, x); for (let h = 1; h <= 24; h++){ const H = H0 + d * 24 + h; S.t = H * 60; K.soakHour(s, H); K.stockHour(H); } return s.acc[sp].kg; };
      for (const n of N) for (const step of [0, 0.7]){ clean(); let kg = 0;
        for (let d = 0; d < 7; d++) kg += day(d, n, {x:p.x + step * d, y:p.y + step * d});
        na.push(Math.round(kg)); }
      const q = Math.exp(na.reduce((a, v, i) => a + Math.log(v / for0[i]), 0) / na.length);
      t.ok(q > 0.85 && q < 1.2, `${sp}: ukefangsten er ${q.toFixed(2)} av den før (kg nå ${na.join(', ')}; før ${for0.join(', ')})`);
      // the most pots a week on one place: how much of the sea round them is under half of the usual (before: the whole cell, 4.0 km², for all but the wrasse)
      clean(); for (let d = 0; d < 7; d++) day(d, N[2], p); let n = 0, lo = 1; for (let i = -60; i <= 60; i++) for (let j = -60; j <= 60; j++){ const v = K.stockAt({x:p.x + i / 10, y:p.y + j / 10}, sp, H0); lo = Math.min(lo, v); if (v < 0.5) n++; }
      t.ok(n / 100 < 0.5, `${sp}: under halvparten igjen etter en uke med ${N[2]} teiner: ${(n / 100).toFixed(1)} km² (lavest ${lo.toFixed(2)})`); }
  } finally { K.set('density', d0); K.set('luck', l0); K.set('lepOpen', o0); K.set('hummerOpen', h0); S.t = 0; }

  // 5b. what the string has taken since it was set thins out what is within its reach (KC.near), without the haill: the crabs thin out
  // all of it, the Norway lobster only itself (kreps.test.mjs: the crab still comes at KR.crab), and never under a tenth
  try {
    const time = (sp, acc, lk) => { clean(); K.set('density', q => q === sp ? 0.5 : 0); K.set('luck', () => lk || 1); const s = {id:'q', kind:'teine', pot:'big', n:30, a:p, b:p, depth:6, tSet:H0 * 60, acc:JSON.parse(JSON.stringify(acc)), dead:0, bait:'makrell', cond:1, kr:1}, k0 = (s.acc[sp] || {kg:0}).kg; S.t = (H0 + 5) * 60; K.soakHour(s, H0 + 5); return (s.acc[sp].kg - k0) / (lk || 1); };
    const kg = (sp, v) => ({[sp]:{kg:v, n:0, ts:0}}), N0 = K.KC.near, tom = time('krabbe', {}), tomK = time('sjokreps', {});
    for (const [vil, sp, acc, lk, hva] of [[0.5, 'krabbe', kg('krabbe', N0 / 2), 1, 'lenka har tatt halvparten av det den når'], [0.1, 'krabbe', kg('krabbe', N0 * 3), 1, 'aldri under en tidel'], [0.5, 'krabbe', kg('krabbe', N0), 2, 'det hailla ga ekstra, tynner ikke ut'],
      [0.5, 'krabbe', kg('taskekrabbe', N0 / 2), 1, 'taskekrabben tynner ut kongekrabben'], [0.5, 'sjokreps', kg('krabbe', N0 / 2), 1, 'krabben tynner ut krepsen'], [1, 'krabbe', kg('sjokreps', N0 / 2), 1, 'krepsen tynner ikke ut krabben']]){
      const v = time(sp, acc, lk) / (sp === 'krabbe' ? tom : tomK); t.ok(Math.abs(v - vil) < 0.01, `${hva}: timen gir ${v.toFixed(2)} (${vil})`); }
  } finally { K.set('density', d0); K.set('luck', l0); S.t = 0; }

  // 5c. the haill that weakens, runs out or comes on while the string stands: what was caught with it counts as it did when it was caught,
  // and does not turn into a take of what is near when the haill goes (Codex on #1139: a double catch of 650 kg is 325 kg of the sea's, and
  // the hour after the haill ended it was reckoned as 650). vil: from every hour's catch divided by that hour's luck, kept by the test.
  // fikk: the hour's catch against the same hour on a string as full that has taken nothing. After two days the crab dies in the pots, and
  // the string's share without the haill (s.fx) does not see that what was caught first dies most: a looser limit there, where little is caught
  try { K.set('luck', l0); K.set('hummerOpen', () => true);
    const FISK = {torsk:0.3, brosme:0.3, steinbit:0.3}, HAILLER = [['takk', 1], ['haill', 1], ['luksus', 1], ['takk', 21], ['luksus', 21]];
    for (const [sp, den, x] of [['krabbe', {krabbe:0.6}, {}], ['taskekrabbe', {taskekrabbe:0.45}, {}], ['krabbe', {krabbe:0.4, taskekrabbe:0.3, ...FISK}, {}], ['sjokreps', {sjokreps:0.65, taskekrabbe:0.3, ...FISK}, {kr:1}], ['hummer', {hummer:0.53, taskekrabbe:0.3, ...FISK}, {hu:1}]]){
      K.set('density', q => den[q] || 0); const tar = [...new Set(['krabbe', 'taskekrabbe', sp])], av = [0, 0], hvor = ['', '']; let skift = 0, feilKg = 0, sumKg = 0;
      for (const [type, h0] of HAILLER) for (const n of [12, 30]){ clean(); S.haill = null; let lk0 = 1, f0 = 1; const uten = {};
        const s = {id:'q', kind:'teine', pot:'big', n, a:p, b:p, depth:6, tSet:H0 * 60, acc:{}, dead:0, bait:'makrell', cond:1, ...x};
        for (let h = 1; h <= 110; h++){ const H = H0 + h; S.t = H * 60; if (h === h0) S.haill = {type, t0:S.t, how:'inv'};
          const lk = K.luck(sp), lever = 1 - K.soakDie(h), tom = JSON.parse(JSON.stringify(s)), was = {}; delete tom.fx; for (const k in tom.acc) tom.acc[k].kg = tom.acc[k].ts = 0;
          for (const k of tar) was[k] = (s.acc[k] || {kg:0}).kg; K.soakHour(tom, H); K.soakHour(s, H);
          const tok = k => (s.acc[k] || {kg:0}).kg / lever - was[k], tokTom = k => (tom.acc[k] || {kg:0}).kg / lever, sum = f => tar.reduce((q, k) => q + f(k), 0), full = tokTom(sp);
          // (the crabs of the same hour come up before the species and count too)
          const foer = f => tar.slice(0, tar.indexOf(sp)).reduce((q, k) => q + f(k) / lk, 0) / K.KC.near, vil = Math.max(0.1, 1 - sum(k => uten[k] || 0) / K.KC.near - foer(tok)), i = h > 48 ? 1 : 0;
          if (full > 1e-6){ const fikk = tok(sp) / full * Math.max(0.1, 1 - foer(tokTom)), d = Math.abs(fikk - vil); if (d > av[i]){ av[i] = d; hvor[i] = `${type} fra time ${h0}, ${n} teiner, time ${h}: ${fikk.toFixed(3)} mot ${vil.toFixed(3)}`; }
            if (lk < lk0) skift = Math.max(skift, Math.abs(fikk - f0)); f0 = fikk; sumKg += tok(sp); feilKg += d / fikk * tok(sp); }
          lk0 = lk; for (const k of tar) uten[k] = ((uten[k] || 0) + tok(k) / lk) * lever; } }
      t.ok(sumKg > 100 && av[0] < 0.02 && av[1] < 0.1 && feilKg / sumKg < 0.01 && skift < 0.1, `${sp} (${Object.keys(den).join(', ')}): hailla skifter trinn mens lenka står, og uttaket regnes uten den hailla det ble fanget med (nærfaktoren høyst ${av[0].toFixed(3)} feil de to første døgnene, ${hvor[0]}; ${av[1].toFixed(3)} etter, ${hvor[1]}; ${(feilKg / sumKg * 100).toFixed(2)} % av kiloene; sprang når hailla skifter ${skift.toFixed(3)})`); }
  } finally { S.haill = null; K.set('density', d0); K.set('luck', l0); K.set('hummerOpen', h0); S.t = 0; }

  // 6. the snow crab keeps one value per cell, with no crab from round it but its own regrowth (its calibration rests on it, and no map shows it)
  clean(); K.takeStock(p, 500, 'snokrabbe'); t.ok(Object.keys(S.sstk).length === 1, 'snøkrabben trekkes fra én rute som før');
  { const D = K.STK.K * K.SPECIES.snokrabbe.stkK; t.near(K.stockAt(p, 'snokrabbe', H0), 1 - 500 / D, 1e-9, 'snøkrabben: ruta tåler det den gjorde'); K.stockHour(H0); t.ok(Object.keys(S.sstk).length === 1, 'snøkrabben sprer seg ikke til naboruta'); }
}
