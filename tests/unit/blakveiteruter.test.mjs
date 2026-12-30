// Tilbakemelding #1197 (13.12.2026): a sjark's nets on the shelf edge off Vesterålen emptied a large square with sharp edges round the
// nets on the echo sounder's map. The Greenland halibut has a stock layer of its own (S.bstk), and it was read and fished one 2 km cell
// at a time, so all a net took came off the one cell it stood in and the map showed that cell as a hard-edged square. The common stock
// (S.stock) is read between the four nearest cells and fished from the same four by the same weights (stockW), so it has no hard
// 2 km edges; the Greenland halibut's layer now does the same, and since #1137 the crabs', the lobsters' and the wrasse's
// (teineruter.test.mjs). Only the snow crab's stays one value per cell: no map shows it, and its calibration rests on it.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S);
  const p = {x:300.4, y:400.7}, kK = K.STK.K * (K.SPECIES.blakveite.stkK || 0.4);
  const clean = () => { S.stock = {}; S.bstk = {}; S.sstk = {}; S.cstk = {}; S.lstk = {}; S.wq = null; };
  const taken = m => Object.values(m).reduce((a, v) => a + (1 - v), 0);

  // 1. no step at a cell's edge: just either side of the 2 km line at x = 300 the stock reads the same
  clean(); K.takeStock(p, 300, 'blakveite');
  const a = K.stockAt({x:299.995, y:p.y}, 'blakveite'), b = K.stockAt({x:300.005, y:p.y}, 'blakveite');
  t.ok(Math.abs(a - b) < 0.005, `blåkveita: ingen kant ved rutegrensa (${a.toFixed(3)} og ${b.toFixed(3)} 10 m fra hverandre)`);
  // nor along the other axis (the line at y = 400)
  const c = K.stockAt({x:p.x, y:399.995}, 'blakveite'), d = K.stockAt({x:p.x, y:400.005}, 'blakveite');
  t.ok(Math.abs(c - d) < 0.005, `blåkveita: ingen kant ved rutegrensa nord-sør (${c.toFixed(3)} og ${d.toFixed(3)})`);
  // the stock falls off smoothly away from the nets: no step over 5 % between points 100 m apart along a line through them
  { let worst = 0, prev = K.stockAt({x:p.x - 4, y:p.y}, 'blakveite'); for (let i = 1; i <= 80; i++){ const v = K.stockAt({x:p.x - 4 + i * 0.1, y:p.y}, 'blakveite'); worst = Math.max(worst, Math.abs(v - prev)); prev = v; }
    t.ok(worst < 0.05, `blåkveita: bestanden faller jevnt mot garna (største sprang per 100 m ${worst.toFixed(3)})`); }
  // the same fish is taken as before: what the layer lost is the catch, spread over the four cells by their weights
  t.near(taken(S.bstk) * kK, 300, 1e-6, 'blåkveita: laget mister det samme som fangsten (300 kg)');
  t.ok(Object.keys(S.bstk).length === 4, `blåkveita: trekket fordeles på de fire nærmeste rutene (${Object.keys(S.bstk).length})`);
  // where the nets stand the stock reads what was taken there: the weighted read of the four cells
  { let v = 0; for (const [k, w] of K.stockW(p)) v += (S.bstk[k] === undefined ? 1 : S.bstk[k]) * w; t.near(K.stockAt(p, 'blakveite'), v, 1e-12, 'blåkveita: lest mellom de fire rutene med vektene til stockW'); }
  // a cell is never fished under the floor (0.1)
  clean(); for (let i = 0; i < 200; i++) K.takeStock(p, 500, 'blakveite');
  t.ok(Object.values(S.bstk).every(v => v >= 0.1 - 1e-12), 'blåkveita: ingen rute under gulvet 0,1');

  // 2. the snow crab's layer is as before: one cell, read one cell at a time, holding what it did. The crabs, the lobsters and the wrasse
  // are taken from the four cells since #1137 (teineruter.test.mjs), each cell by stockW's weight and all of it the catch (until then this
  // test asked for one cell of the wrasse and the king crab as well)
  { clean(); K.takeStock(p, 50, 'snokrabbe'); const m = S.sstk; t.ok(Object.keys(m).length === 1, 'snokrabbe: tas fra én rute som før');
    t.near(m[K.stockIdx(p)], 1 - 50 / (K.STK.K * K.SPECIES.snokrabbe.stkK), 1e-9, 'snokrabbe: hele fangsten av den ruta teinene står i');
    t.ok(K.stockAt({x:p.x, y:399.995}, 'snokrabbe') === 1 && K.stockAt({x:p.x, y:400.005}, 'snokrabbe') === m[K.stockIdx(p)], 'snokrabbe: leses én rute om gangen'); }
  for (const sp of ['leppefisk', 'krabbe']){ clean(); K.takeStock(p, 50, sp); const m = sp === 'krabbe' ? S.cstk : S[K.SPECIES[sp].stk], kS = K.STK.K * (K.SPECIES[sp].stkK || 0.25);
    t.ok(Object.keys(m).length === 4 && K.stockW(p).every(([k, w]) => Math.abs((1 - m[k]) * kS - 50 * w) < 1e-6), `${sp}: hele fangsten tas fra de fire nærmeste rutene, med vektene til stockW`); }
}
