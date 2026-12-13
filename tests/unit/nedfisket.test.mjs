// #611 (tilbakemelding #1182, #593): «vanskelig å finne torsk», «Endrer sted på sted». The player had no way to know that a place was
// fished down by the boats there (S.stock, also the other players' through the shared world). fishedDown says how far down it is
// against the usual, about when it is back to 0.9 if nobody fishes it (stockHour's own rates), and the Fiskeguiden shows it
// (ui/06f-fishguide.js fdTxt). A new function: there is no red to see before it, so the checks are on what it gives.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), P = K.P, stkSet = K.get('stkSet'), gk = K.get('gridKey');
  const H = (Date.UTC(2028, 5, 15, 12) - K.EPOCH) / 36e5, p = P(69.4, 17.2), c = K.stockIdx(p), x0 = K.get('gridKeyX')(c), y0 = K.get('gridKeyY')(c);
  S.stock = {}; t.eq(K.fishedDown(p, H), null, 'urørt sjø: ikke nedfisket');
  // a ground of 3 x 3 cells fished to half (as a plan does in a few days on one place)
  S.stock = {}; for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) stkSet(S.stock, gk(x0 + x, y0 + y), 0.5);
  const f = K.fishedDown(p, H);
  t.ok(f && Math.abs(f.dev - 0.5) < 0.01, `et felt fisket ned til halvparten sier rundt 50 % (fikk ${f ? Math.round(f.dev * 100) : '-'} %)`);
  // what stockHour does with the same cells, hour by hour, is the answer: run it and see that it is back to 0.9 then, and not before
  const back = h => { S.stock = {}; for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) stkSet(S.stock, gk(x0 + x, y0 + y), 0.5); for (let i = 0; i < h; i++) K.stockHour(H + i); return K.stockDev(p); };
  t.ok(f && f.hours > 24 && f.hours < 24 * 10, `tiden til den er tilbake er noen spilldøgn (fikk ${f ? f.hours : '-'} t)`);
  t.ok(f && back(f.hours) >= 0.9 && back(f.hours - 6) < 0.9, `stockHour er tilbake på 0,9 etter så mange timer, ikke seks timer før`);
  S.stock = {}; stkSet(S.stock, c, 0.9); t.eq(K.fishedDown(p, H + 1), null, 'litt fisket (0,9 i én rute): ikke nedfisket');
  S.stock = {};
}
