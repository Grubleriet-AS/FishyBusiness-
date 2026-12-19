// No hard edge in the fish where one fishing location meets the next (tilbakemelding #1498, 19.12.2026). The level from the landing
// notes (fkAvail), the grounds' mean lift (feltWl), the fleet's pressure (baseAt) and whether the grounds lift at all (feltLiftP) were
// read from one 2 km cell at a time, and the cell has its location (lokOfCell), so the density stepped along a straight cell edge where
// two locations met: on the chart plotter a vertical line where the heat stopped (off Smøla, 07-24 against 07-08 along x = 402 km,
// «all fish» 28.7 -> 7.8 kg an hour in August). They are now read between the four nearest cells round a point moved by a smooth noise.
// The same check with the real map is tests/lokkant.py; here Node has no map, so the sea is made up as in havn.test.mjs, the same depth
// and exposure everywhere, and only what the cell and its location give can differ across 20 m.
// Seen red before the fix (19.12.2026): the three core files at origin/ccr-5e1ba2f4-pusvyd gave 116 % across 20 m (the saithe in
// August off Smøla, 07-24 against 07-08: 11.6 and 3.1 kg an hour); with only 03j-felt.js from before, 113 % off Bergen (the haddock
// in February, 28-41 against the sea outside every location: 17.7 and 4.9).
const HOUR = (y, m, d, h) => (Date.UTC(y, m - 1, d, h) - Date.UTC(2027, 2, 1, 6)) / 3.6e6;

export default function (t){
  const K = t.K;
  K.set('S', K.newState());
  const keep = {}; for (const n of ['isLand', 'isLandFar', 'depthF', 'offDepth', 'expoFar']) keep[n] = K.get(n);
  K.set('isLand', () => false); K.set('isLandFar', () => false); K.set('depthF', () => 120); K.set('offDepth', () => 120); K.set('expoFar', () => 150);
  try {
    const RU = K.get('RU'), lok = p => K.lokOfCell(p).l, code = l => l >= 0 ? RU.lok[l].c : '-';
    // the 2 km cell edges where two locations meet, round Smøla (where the player saw it), Bergen, Senja and Hammerfest; the edge off
    // Smøla at x = 402 km is the one in the report
    const edges = [];
    // (and off Bergen where location 28-02 meets the sea outside every location by a fishing ground, x 202 y 1299: the grounds' lift
    // stopped there, feltLiftP)
    for (const c of [K.P(63.54, 7.96), K.P(60.30, 5.0), {x:202, y:1299}, K.P(69.30, 17.2), K.P(70.70, 23.4)]){
      let n = 0;
      for (let e = Math.ceil((c.x - 16) / 2) * 2; e <= c.x + 16; e += 2) for (let m = Math.floor((c.y - 16) / 2) * 2 + 1; m <= c.y + 16 && n < 25; m += 2){
        const a = {x:e - 0.01, y:m}, b = {x:e + 0.01, y:m}; if (lok(a) !== lok(b)){ edges.push([a, b]); n++; } }
      for (let e = Math.ceil((c.y - 16) / 2) * 2; e <= c.y + 16; e += 2) for (let m = Math.floor((c.x - 16) / 2) * 2 + 1; m <= c.x + 16 && n < 40; m += 2){
        const a = {x:m, y:e - 0.01}, b = {x:m, y:e + 0.01}; if (lok(a) !== lok(b)){ edges.push([a, b]); n++; } }
    }
    const smola = edges.some(([a, b]) => code(lok(a)) === '07-24' && code(lok(b)) === '07-08');
    t.ok(edges.length >= 60 && smola, `${edges.length} rutekanter mellom to lokasjoner å prøve, med 07-24 mot 07-08 ved Smøla`);
    // the heat as the sounder shows it ('all' and the cod, haddock and saithe), each side of every edge, in four months
    const rel = (u, v) => Math.abs(u - v) / Math.max(1, (u + v) / 2);
    let worst = 0, at = '';
    for (const mo of [2, 5, 8, 11]){ const H = HOUR(2027, mo, 15, 10);
      for (const [a, b] of edges){ const va = K.heatSample(a, H), vb = K.heatSample(b, H);
        for (const sp of ['all', 'torsk', 'hyse', 'sei']){ const u = K.heatShown(va, sp), v = K.heatShown(vb, sp), d = rel(u, v);
          if (d > worst){ worst = d; at = `${sp} i måned ${mo}, ${code(lok(a))} mot ${code(lok(b))} ved (${a.x.toFixed(2)}, ${a.y.toFixed(2)}): ${u.toFixed(2)} mot ${v.toFixed(2)}`; } } } }
    t.ok(worst <= 0.04, `varmen har ingen brå kant der to lokasjoner møtes: høyst ${(100 * worst).toFixed(1)} % over 20 m (grensa 4 %; verst ${at})`);
    // and 20 m inside one location is as smooth, for scale
    let inside = 0; const H = HOUR(2027, 8, 15, 10);
    for (const [a] of edges.slice(0, 40)){ const q = {x:a.x - 0.9, y:a.y - 0.9}, q2 = {x:q.x + 0.02, y:q.y}; if (lok(q) !== lok(q2)) continue;
      inside = Math.max(inside, rel(K.heatShown(K.heatSample(q, H), 'all'), K.heatShown(K.heatSample(q2, H), 'all'))); }
    t.ok(inside <= 0.04, `20 m inne i en lokasjon er like jevnt: høyst ${(100 * inside).toFixed(1)} %`);
  } finally { for (const n in keep) K.set(n, keep[n]); }
}
