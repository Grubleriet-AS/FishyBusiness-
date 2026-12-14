// #611 (tilbakemelding #329, #332, #1182): «Er jo ikke fisk igjen». The stock in a fished cell grows back and fills from the cells round
// it (stockHour); Magnus 13.12.2026: «it's safe to let the fish replenish a bit faster, as it does not take a lot for a field to get
// emptied out». The Greenland halibut's own layer (S.bstk) had no inflow from round it at all.
// Seen red 13.12.2026 against the working branch before the fix: the lone cell at 0.81 after three game days (0.9 wanted), the ground
// of 5 x 5 at 0.78 after eight game days, and the halibut's lone cell at 0.54.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), P = K.P;
  const H0 = (Date.UTC(2028, 5, 15, 12) - K.EPOCH) / 36e5, c = K.stockIdx(P(69.4, 17.2)), gk = K.get('gridKey'), x0 = K.get('gridKeyX')(c), y0 = K.get('gridKeyY')(c);
  const run = (layer, cells, hours) => { S.stock = {}; S.bstk = {}; for (const [x, y] of cells) K.get('stkSet')(S[layer], gk(x0 + x, y0 + y), 0.5);
    for (let h = 0; h < hours; h++) K.stockHour(H0 + h); return K.get('stkGet')(S[layer], c); };
  const lone = run('stock', [[0, 0]], 72);
  t.ok(lone >= 0.9, `en ensom nedfisket rute (0,5) er tilbake på 0,9 innen tre spilldøgn (fikk ${lone.toFixed(2)})`);
  const blk = []; for (let x = -2; x <= 2; x++) for (let y = -2; y <= 2; y++) blk.push([x, y]);
  const ground = run('stock', blk, 192), groundEarly = run('stock', blk, 72);
  t.ok(ground >= 0.9, `et nedfisket felt på 5 x 5 ruter er tilbake på 0,9 innen åtte spilldøgn (fikk ${ground.toFixed(2)})`);
  t.ok(groundEarly < lone - 0.1, `et helt felt tar lenger tid enn én rute: etter tre spilldøgn ${groundEarly.toFixed(2)} mot ${lone.toFixed(2)}`);
  const bk = run('bstk', [[0, 0]], 72);
  t.ok(bk >= 0.75, `blåkveitas ensomme rute fylles fra rutene rundt langs kanten (fikk ${bk.toFixed(2)} etter tre spilldøgn)`);
  S.stock = {}; S.bstk = {};
}
