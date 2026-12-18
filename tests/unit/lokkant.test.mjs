// tilbakemelding #1498: the heat map stopped in a straight north-south edge off Smøla/Frøya. The location's level from the landing notes
// (denAv over the grounds' mean lift, feltWl) was one figure per 2 km cell, so where two locations meet (here 07-24 west and 07-08 east
// of x = 402 km, y = 985 km), the fish jumped by up to three times over a few metres. denSp now blends the level between the four
// nearest cells' centres where they are not all in one location: 40 m either side of the edge the fish is nearly the same, and inside
// one location nothing has changed.
export default function (t){
  const K = t.K, at = (y, m) => (Date.UTC(y, m, 15, 12) - K.EPOCH) / 36e5;
  const q = (x, y) => { const p = {x, y}; return {p, d:80, E:0.5, edge:0.5, h:1, skr:-1, c:K.lokOfCell(p), fl:K.feltAt(p)}; };
  t.ok(K.lokOfCell({x:401.98, y:985}).l !== K.lokOfCell({x:402.02, y:985}).l, 'to lokasjoner møtes ved x = 402 km (Smøla/Frøya)');
  let worst = 1, at1 = '';
  for (const m of [0, 2, 5, 9, 11]){ const H = at(2027, m), T = K.denTime(H);
    for (const sp of ['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme']){
      const a = K.denSp(sp, q(401.98, 985), H, T), b = K.denSp(sp, q(402.02, 985), H, T), r = Math.max(a, b) / Math.max(1e-12, Math.min(a, b));
      if (r > worst){ worst = r; at1 = sp + ' i måned ' + (m + 1); } } }
  t.ok(worst < 1.1, 'ingen kant i fisken der lokasjonene møtes: største sprang over 40 m er ' + worst.toFixed(2) + ' ganger (' + at1 + ')');
  // the same along the coast (/stikkprove): the first edge between two locations west or east of Bergen, Bodø and Hammerfest
  for (const [nm, lat, lon] of [['Bergen', 60.39, 5.05], ['Bodø', 67.28, 14.2], ['Hammerfest', 70.66, 23.5]]){
    const o = K.natP(lat, lon), y = (Math.floor(o.y / 2) + 0.5) * 2; let e = null;
    for (let k = -15; k < 15 && !e; k++){ const x = (Math.floor(o.x / 2) + k) * 2; if (K.lokOfCell({x:x - 1, y}).l !== K.lokOfCell({x:x + 1, y}).l) e = x; }
    t.ok(e !== null, nm + ': en kant mellom to lokasjoner innen 30 km'); if (e === null) continue;
    let w = 1; for (const m of [0, 5, 9]){ const H = at(2027, m), T = K.denTime(H);
      for (const sp of ['torsk', 'hyse', 'sei', 'lange']){ const a = K.denSp(sp, q(e - 0.02, y), H, T), b = K.denSp(sp, q(e + 0.02, y), H, T); w = Math.max(w, Math.max(a, b) / Math.max(1e-12, Math.min(a, b))); } }
    t.ok(w < 1.1, nm + ': største sprang over 40 m ved x = ' + e + ' km er ' + w.toFixed(2) + ' ganger');
  }
  // inside one location (all four nearest cells in it) the fish is what the cell's own level gives, as before
  const H = at(2027, 9), T = K.denTime(H), qi = q(397, 985); K.denSp('sei', qi, H, T);
  t.ok(qi.cb === null, 'midt i én lokasjon (alle fire nærmeste celler i 07-24) blandes ingenting: fisken er som før');
}
