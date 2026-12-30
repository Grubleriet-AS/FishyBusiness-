// Sak #1137 (29.12.2026, spillere på Discord: «etter setting av teiner så kommer firkanten»): the shellfish layers (S.cstk of the king
// crab, the brown crab, the Norway lobster and the lobster, S.lstk of the wrasse) were read and fished one 2 km cell at a time, a cell
// held 650 kg, and no crab came in from round it. 30 pots on a good place took more than that in a day, so the cell went to the floor
// (0.1) and the sounder's map showed it as an empty square with sharp edges. The layers are now read and taken between the four nearest
// cells by the same weights as the fish (stockW) and fill from the cells round them; the map sinks by a quarter of what is missing
// (STK.soft), and the pots fish on what is within their reach (stockNear), so that the catch is about what it was, for few pots as for many.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.haill = null;
  const FEM = ['krabbe', 'taskekrabbe', 'sjokreps', 'hummer', 'leppefisk'], p = {x:300.4, y:400.7}, H0 = 1000;
  const lag = sp => K.SPECIES[sp].stk || 'cstk', clean = () => { S.stock = {}; S.bstk = {}; S.sstk = {}; S.cstk = {}; S.lstk = {}; S.wq = null; };
  // the largest step between points 10 m apart along a line through (p.x, y), both ways
  const sprang = (f, q) => { let j = 0; for (const [dx, dy] of [[1, 0], [0, 1]]){ let prev = null; for (let i = -300; i <= 300; i++){ const v = f({x:q.x + dx * i / 100, y:q.y + dy * i / 100}); if (prev !== null) j = Math.max(j, Math.abs(v - prev)); prev = v; } } return j; };
  const kart = sp => q => K.stockAt(q, sp, H0), fangst = sp => q => K.stockAt(q, sp, H0) * K.stockNear(q, sp);

  for (const sp of FEM){
    // 1. no hard edge and nothing black, however hard the place is fished (every cell down to the floor), on the map or in the catch
    clean(); for (let i = 0; i < 40; i++) K.takeStock(p, 500, sp);
    const j = sprang(kart(sp), p), jf = sprang(fangst(sp), p), lo = K.stockAt(p, sp, H0);
    t.ok(lo > 0.75 && lo < 0.8 && j < 0.01, `${sp}: kartet viser ${lo.toFixed(2)} der teinene har tatt alt de når, uten skarp kant (største sprang på 10 m ${j.toFixed(4)})`);
    t.ok(Math.abs(fangst(sp)(p) - 0.1) < 1e-9 && jf < 0.03, `${sp}: fangsten der er ${fangst(sp)(p).toFixed(2)} av den på en urørt plass, og går uten sprang (${jf.toFixed(4)} på 10 m)`);
    t.ok(Object.values(S[lag(sp)]).every(v => v >= 0.1 - 1e-12), `${sp}: ingen rute under gulvet 0,1`);
    // 2. what is taken comes off the four nearest cells by the weights it is read with, all of it, and a cell holds what it did (650 kg:
    // the saved cells mean the same in the game before and after)
    clean(); K.takeStock(p, 20, sp); { const m = S[lag(sp)], W = K.stockW(p);
      t.ok(Object.keys(m).length === 4 && W.every(([k, w]) => Math.abs((1 - m[k]) * 650 - w * 20) < 1e-6), `${sp}: uttaket fordeles på de fire nærmeste rutene med vektene til stockW, og ruta tåler 650 kg som før`); }
    // 3. a square from an old save (one cell at the floor): soft and not black at once, the pots standing in it get what they got, and it
    // fills from round it, faster than it did (0.19 of the untouched after 3 days, 0.46 after 14)
    { const mid = {x:301, y:401}; clean(); S[lag(sp)][K.stockIdx(mid)] = 0.1; const f0 = fangst(sp)(mid);
      t.ok(sprang(kart(sp), mid) < 0.01 && K.stockAt(mid, sp, H0) > 0.75 && Math.abs(f0 - 0.1) < 1e-9, `${sp}: en firkant fra en gammel lagring er ${K.stockAt(mid, sp, H0).toFixed(2)} på kartet, uten skarp kant, og fangsten der er som før (${f0.toFixed(2)})`);
      for (let h = 1; h <= 72; h++) K.stockHour(H0 + h); const f3 = fangst(sp)(mid), nb = K.stkGet(S[lag(sp)], K.stockIdx({x:303, y:401})); for (let h = 73; h <= 336; h++) K.stockHour(H0 + h); const f14 = fangst(sp)(mid);
      t.ok(f3 > 0.3 && nb < 1 && nb > 0.8 && f14 > 0.7, `${sp}: det siger inn fra rutene rundt (fangsten ${f0.toFixed(2)} → ${f3.toFixed(2)} etter 3 døgn og ${f14.toFixed(2)} etter 14, naboruta ${nb.toFixed(2)})`); }
    // a cell half fished in an old save, too: never less than it gave
    { const mid = {x:301, y:401}; for (const v of [0.3, 0.5, 0.8]){ clean(); S[lag(sp)][K.stockIdx(mid)] = v; t.near(fangst(sp)(mid), v, 1e-9, `${sp}: en rute på ${v} fra en gammel lagring gir teinene i midten det den ga`); } }
  }
  // 4. the layer comes all the way back, and does not spread without end (it is saved with the game)
  clean(); for (let h = 1; h <= 24 * 60; h++){ if (h <= 24 * 30) K.takeStock(p, 10, 'krabbe'); K.stockHour(H0 + h); if (h === 24 * 30) t.ok(Object.keys(S.cstk).length < 400, `krabbelaget etter 30 døgns fiske på ett sted: ${Object.keys(S.cstk).length} ruter`); }
  t.ok(fangst('krabbe')(p) > 0.8, `krabben er på vei tilbake 30 døgn etter (${fangst('krabbe')(p).toFixed(3)} av fangsten)`);

  // 5. the catch, before and now: one string of 1, 3, 6, 12 and 30 pots (the most the boats have; ten times as many of the wrasse's), hauled
  // every day for a week, on one place and moved 1 km a day, at the density of the best places along the coast (the median of
  // tests/teineuke.py's) with the brown crab that comes in the same pots. FOR: [the first haul, the week] in kg on the code before the
  // change (29.12.2026). A player with a few pots on an untouched place gets what he got (Codex on #1139: with the pots' rates halved
  // to hold the week for 6-30 pots, the first haul with a few was 14-41 % less)
  const FOR = {krabbe:[[58.27,384.8],[58.27,406.5],[171.4,752.6],[171.4,1175.3],[327.0,1113.7],[327.0,2100.0],[548.2,1861.6],[548.2,3199.1],[874.7,4128.1],[874.7,5458.2]], taskekrabbe:[[54.34,324.5],[54.34,374.8],[153.6,633.9],[153.6,1024.5],[279.6,791.6],[279.6,1765.3],[457.8,1128.4],[457.8,2623.1],[666.4,2177.2],[666.4,3835.4]], sjokreps:[[3.76,25.73],[3.76,26.24],[11.16,72.41],[11.16,77.55],[22.0,132.3],[22.0,151.7],[42.75,223.1],[42.75,290.2],[98.25,358.5],[98.25,639.4]], hummer:[[1.87,11.88],[1.87,12.95],[5.39,28.27],[5.39,36.63],[10.16,40.9],[10.16,67.16],[18.07,49.77],[18.07,113.2],[32.02,75.13],[32.02,179.1]], leppefisk:[[6.88,47.71],[6.88,48.14],[20.54,137.7],[20.54,143.2],[40.73,260.6],[40.73,282.6],[80.14,469.2],[80.14,550.9],[190.8,874.2],[190.8,1277.1]]};
  const FELT = {krabbe:[{krabbe:0.6}, 1, {}], taskekrabbe:[{taskekrabbe:0.45}, 1, {}], sjokreps:[{sjokreps:0.65, taskekrabbe:0.05}, 1, {kr:1}], hummer:[{hummer:0.53, taskekrabbe:0.16}, 1, {hu:1}], leppefisk:[{leppefisk:0.5}, 10, {pot:'lep', bait:'krabbe'}]};
  const d0 = K.get('density'), l0 = K.get('luck'), o0 = K.get('lepOpen'), h0 = K.get('hummerOpen'), gm = L => Math.exp(L.reduce((a, v) => a + Math.log(v), 0) / L.length), to = v => v.toFixed(2);
  try { K.set('luck', () => 1); K.set('lepOpen', () => true); K.set('hummerOpen', () => true);
    for (const sp of FEM){ const [den, k, x] = FELT[sp], N = [1, 3, 6, 12, 30].map(n => n * k); K.set('density', (s, q, H) => den[s] ? den[s] * K.stockAt(q, s, H) : 0);
      const day = (d, n, a) => { const s = Object.assign({id:'q', kind:'teine', pot:'big', n, a, b:a, depth:6, tSet:(H0 + d * 24) * 60, acc:{}, dead:0, bait:'makrell', cond:1}, x); for (let h = 1; h <= 24; h++){ const H = H0 + d * 24 + h; S.t = H * 60; K.soakHour(s, H); K.stockHour(H); } return s.acc[sp].kg; };
      const Q = []; for (const n of N) for (const step of [0, 0.7]){ clean(); const L = []; for (let d = 0; d < 7; d++) L.push(day(d, n, {x:p.x + step * d, y:p.y + step * d})); const f = FOR[sp][Q.length]; Q.push([L[0] / f[0], L.reduce((a, v) => a + v, 0) / f[1]]); }
      const F1 = Q.map(q => q[0]), U = Q.map(q => q[1]), faa = Q.slice(0, 4).flat();
      t.ok(Math.min(...faa) >= 0.97, `${sp}: med ${N[0]} og ${N[1]} teiner gir både første drag og uka det de ga eller mer, på 3 % nær (${faa.map(to).join(', ')})`);
      t.ok(Math.min(...F1) > 0.98 && Math.max(...F1) < 1.25, `${sp}: første drag på en urørt plass er som før, uansett antall (${F1.filter((v, i) => !(i % 2)).map(to).join(', ')} med ${N.join(', ')} teiner)`);
      t.ok(Math.min(...U) > 0.84 && gm(U) > 0.98 && gm(U) < 1.15, `${sp}: ukefangsten er ${to(gm(U))} av den før i snitt (samme plass ${U.filter((v, i) => !(i % 2)).map(to).join(', ')}; flyttet ${U.filter((v, i) => i % 2).map(to).join(', ')})`);
      // the most pots a week on one place: the map does not go black (before: the whole cell, 4.0 km², under half for all but the wrasse)
      clean(); for (let d = 0; d < 7; d++) day(d, N[4], p); let n = 0, lo = 1; for (let i = -60; i <= 60; i++) for (let j = -60; j <= 60; j++){ const v = K.stockAt({x:p.x + i / 10, y:p.y + j / 10}, sp, H0); lo = Math.min(lo, v); if (v < 0.5) n++; }
      t.ok(!n && lo < 0.99, `${sp}: etter en uke med ${N[4]} teiner er kartet lavest ${to(lo)} av det vanlige, og ingen steder under halvparten`); }
  } finally { K.set('density', d0); K.set('luck', l0); K.set('lepOpen', o0); K.set('hummerOpen', h0); S.t = 0; }

  // 5b. the haill gives more fish and does not thin out what the pots fish on, also when it runs out while the string stands (Codex on
  // #1139, of a version that reckoned the string's own catch by the luck of the hour after): hour by hour it is what it is without it.
  // Many pots where there is little, so none of them fills up: the haill gives room for more in a pot too (haillCap)
  try { K.set('hummerOpen', () => true); K.set('density', (s, q, H) => ['krabbe', 'taskekrabbe', 'sjokreps', 'hummer'].includes(s) ? 0.004 * K.stockAt(q, s, H) : 0);
    for (const [sp, x] of [['krabbe', {}], ['sjokreps', {kr:1}], ['hummer', {hu:1}]]){ const run = type => { clean(); S.haill = null; const s = {id:'q', kind:'teine', pot:'big', n:300, a:p, b:p, depth:6, tSet:H0 * 60, acc:{}, dead:0, bait:'makrell', cond:1, ...x}, near = []; let lk = 1;
        for (let h = 1; h <= 60; h++){ const H = H0 + h; S.t = H * 60; if (h === 3 && type) S.haill = {type, t0:S.t, how:'inv'}; if (h === 20) S.haill = null; if (h > 3) lk = Math.max(lk, K.luck(sp)); K.soakHour(s, H); near.push(K.stockNear(p, sp)); K.stockHour(H); } return {near, lk, slutt:K.luck(sp), kg:s.acc[sp].kg}; };
      const uten = run(null), med = run('haill'), av = Math.max(...med.near.map((v, i) => Math.abs(v - uten.near[i])));
      t.ok(med.lk > 1.3 && med.slutt === 1 && med.kg > uten.kg * 1.2 && Math.min(...uten.near) < 0.8 && av < 0.01, `${sp}: hailla (×${to(med.lk)}) kommer og går ut mens lenka står, og havet rundt teinene tynnes ut som uten (til ${to(Math.min(...uten.near))}, høyst ${av.toFixed(3)} fra), men fangsten er større (${to(med.kg)} mot ${to(uten.kg)} kg)`); }
  } finally { S.haill = null; K.set('density', d0); K.set('hummerOpen', h0); S.t = 0; }

  // 5c. whoever reads what the pots have to fish on, reads what the haul counts, not what the map shows: the operations plan's search (else it
  // goes back to where the pots have stood) and the trip's line (the part of a poor trip that is the fishing down)
  for (const sp of FEM){ clean(); K.takeStock(p, 400, sp); const f = fangst(sp)(p), kv = K.stockAt(p, sp, H0);
    t.ok(f < 0.6 && kv > 0.8, `${sp}: der teinene har stått, er fangsten ${to(f)} av den vanlige og kartet ${to(kv)}`);
    t.near(K.plan3Truth(p, H0, {[sp]:1}, (s, q, H) => K.stockAt(q, s, H)), f, 1e-9, `${sp}: driftsplanens søk leser det teinene fisker på`);
    const d1 = K.get('density'), o1 = K.get('lepOpen'), h1 = K.get('hummerOpen'), [, k, x] = {krabbe:[0, 1, {}], taskekrabbe:[0, 1, {}], sjokreps:[0, 1, {kr:1}], hummer:[0, 1, {hu:1}], leppefisk:[0, 10, {pot:'lep', bait:'krabbe'}]}[sp];
    try { K.set('lepOpen', () => true); K.set('hummerOpen', () => true); K.set('density', (s, q, H) => s === sp ? 0.5 * K.stockAt(q, s, H) : 0); const s = Object.assign({id:'q', kind:'teine', pot:'big', n:6 * k, a:p, b:p, depth:6, tSet:H0 * 60, acc:{}, dead:0, bait:'makrell', cond:1}, x); S.t = (H0 + 5) * 60; K.soakHour(s, H0 + 5);
      t.near(s.fx[1] / s.fx[2], f, 1e-9, `${sp}: turens linje regner med det samme`); } finally { K.set('density', d1); K.set('lepOpen', o1); K.set('hummerOpen', h1); S.t = 0; } }

  // 6. the snow crab keeps one value per cell, with no crab from round it but its own regrowth (its calibration rests on it, and no map shows it)
  clean(); K.takeStock(p, 500, 'snokrabbe'); t.ok(Object.keys(S.sstk).length === 1, 'snøkrabben trekkes fra én rute som før');
  { const D = K.STK.K * K.SPECIES.snokrabbe.stkK; t.near(K.stockAt(p, 'snokrabbe', H0), 1 - 500 / D, 1e-9, 'snøkrabben: ruta tåler det den gjorde'); t.ok(K.stockNear(p, 'snokrabbe') === 1, 'snøkrabben: laget er alt fangsten regner med'); K.stockHour(H0); t.ok(Object.keys(S.sstk).length === 1, 'snøkrabben sprer seg ikke til naboruta'); }
}
