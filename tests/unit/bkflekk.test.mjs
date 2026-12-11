// Tilbakemelding #1071 (11.12.2026): the Greenland halibut's own stock layer (S.bstk) was read and taken one 2 km cell at a time, so a
// net or a line of Greenland halibut nets fished down one cell, and the sonar's Greenland halibut layer (and the catch) showed a sharp
// 2 km square of low values in the red field. The layer is now read and taken between the four nearest cell centres by the same weights,
// as the common stock is (stockW in 03-simulation.js): the dip has no hard edges, and what is taken is what the picture shows.
// The snow crab and the wrasse keep one value per cell (the pots work the cell as a patch, and their calibration rests on it).
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.haill = null;
  const p = {x:300.4, y:400.7}, H = 1000, kg = 300, D = K.STK.K * (K.SPECIES.blakveite.stkK || 0.4);
  S.bstk = {}; K.takeStock(p, kg, 'blakveite');
  // a line across the boat's cell and its neighbours, 10 m between the points
  let jump = 0, low = 1; for (let x = 296.5; x < 304.5; x += 0.01){ const a = K.stockAt({x, y:p.y}, 'blakveite', H), b = K.stockAt({x:x + 0.01, y:p.y}, 'blakveite', H); jump = Math.max(jump, Math.abs(a - b)); low = Math.min(low, a); }
  t.ok(low < 0.95, `blåkveita er fisket ned der garna sto (lavest ${low.toFixed(3)})`);
  t.ok(jump < 0.01, `ingen skarp kant i blåkveitelaget: største sprang på 10 m er ${jump.toFixed(4)} (under 0,01)`);
  // what was taken is the catch, spread over the cells
  const taken = Object.values(S.bstk).reduce((a, v) => a + (1 - v), 0) * D;
  t.near(taken, kg / K.luck('blakveite'), 1e-6, `det som er trukket fra blåkveitelaget, er fangsten (${taken.toFixed(1)} kg)`);
  // the snow crab's layer stays one cell
  S.sstk = {}; K.takeStock(p, 50, 'snokrabbe'); t.eq(Object.keys(S.sstk).length, 1, 'snøkrabben trekkes fortsatt fra én rute');
}
