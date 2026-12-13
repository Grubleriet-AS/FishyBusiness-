// #611 (tilbakemelding #1198): «satt lina der det var rødt med blåkveite på ekkoloddet og får fortsatt bare 50-80 kg pr stamp». A string
// of nets or line read the fish only at its middle (soakHour, setMid), so ten tubs of bankline set from the red spot (4.5 km) fished
// 2.25 km away from it, and the Greenland halibut it took came out of one 2 km cell of its own layer (S.bstk). Now the string fishes
// at points along its whole length (setPts) and takes the stock where each part stands.
// Seen red 13.12.2026 against the working branch before the fix: 0 kg on a string whose fish stand only at its first end, and the
// halibut taken from 1 cell.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, P = K.P;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.port = null;
  S.t = Math.round((Date.UTC(2028, 5, 15, 6) - K.EPOCH) / 6e4);
  const H = S.t / 60, a = P(69.40, 17.00), L = 4.5, dir = {x:1, y:0}, z = {x:a.x + dir.x * L, y:a.y + dir.y * L};
  const near = q => Math.hypot(q.x - a.x, q.y - a.y) < 1;   // the fish stand within a kilometre of the end she set from
  const keep = {denPlace:K.get('denPlace'), denSp:K.get('denSp'), gearVertF:K.get('gearVertF'), luck:K.get('luck')};
  const den = f => { K.set('denPlace', q => ({p:q})); K.set('denSp', (sp, Q) => f(sp, Q.p)); };   // (soakHour reads the place once a point, then each species)
  den((sp, q) => sp === 'blakveite' && near(q) ? 0.5 : 0); K.set('gearVertF', () => 1); K.set('luck', () => 1);
  try {
    const mk = () => ({id:'x', vid:S.cur, kind:'line', lk:'bank', n:10, hooks:3000, a:{...a}, b:{...z}, tSet:S.t - 60, depth:700, acc:{}, dead:0, baitW:{makrell:10}});
    // the same string fished at one point all along: what a whole string on the fish takes in the hour
    den(sp => sp === 'blakveite' ? 0.5 : 0); S.bstk = {}; const full = mk(); K.soakHour(full, H);
    const kgFull = (full.acc.blakveite || {}).kg || 0;
    den((sp, q) => sp === 'blakveite' && near(q) ? 0.5 : 0); S.bstk = {}; const s = mk(); K.soakHour(s, H);
    const kg = (s.acc.blakveite || {}).kg || 0, cells = Object.keys(S.bstk).filter(k => S.bstk[k] < 1).length;
    t.ok(kgFull > 0, `(en hel lenke på fisken tar ${kgFull.toFixed(1)} kg blåkveite den første timen)`);
    t.near(kg / kgFull, 1 / 5, 0.05, `lenka der fisken bare står den første kilometeren, tar en femtedel av en hel lenke (fikk ${(kg / kgFull).toFixed(2)})`);
    t.ok(cells >= 3, `blåkveita tas fra rutene langs lenka, ikke fra én (fikk ${cells})`);
    const pts = K.setPts(s); t.eq(pts.length, 5, 'en lenke på 4,5 km fisker på fem punkter');
  } finally { for (const k in keep) K.set(k, keep[k]); }
}
