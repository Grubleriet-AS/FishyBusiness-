// Steg 125f (crewclip): a link of the walking map (vessel3d.js deckMap: a step, a ladder, a stair the model names, a squeeze past a bar)
// has its head on the floor it was made for. Where the head of a stair lies over a lower deck, the map holds the lower floor in that
// cell, and the way went on along the lower deck under the stair, through it: the snow crab boat's stair to the shelter deck, 4.4 m of
// deck walked through its treads. Every link of every boat: the two ends' heights in the map differ by the link's own rise (within 0.3 m).
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;

export default function (t){
  const K = t.K, {VESSELS, deckMap} = K, bad = [];
  let n = 0;
  for (const vt of Object.keys(VESSELS)){ const M = deckMap(vt); if (!M) continue;
    for (const [a, b, dy] of M.links){ n++; const ya = M.at(a)[1], yb = M.at(b)[1]; if (a === b || !(Math.abs(yb - ya - dy) <= 0.3)) bad.push(vt + ' ' + [ya, yb, dy].map(v => +(+v).toFixed(2)).join('/')); } }
  t.ok(n > 10 && !bad.length, 'dekkskartet: hver lenke ender på dørken den ble laget for (' + n + ' lenker)', bad.slice(0, 6));
  // (24.12.2026, the new ocean fleet) and there is a way to every cell of the map from the deck the work is on: a link that fell away for
  // want of a head left the shelter deck over it on the map, with doors and places on it nobody could walk to; and the crew's door is on its own floor
  const {deckPoints, geoOf} = K, cut = [], far = [], door = []; let boats = 0;
  for (const vt of Object.keys(VESSELS)){ const M = deckMap(vt); if (!M) continue; boats++; const N = M.nx * M.nz, seen = new Uint8Array(N); let most = 0;
    for (let k0 = 0; k0 < N; k0++){ if (!M.ok(k0) || seen[k0] || Math.abs(M.h[k0] - M.yDeck) > 0.45) continue; const at = new Uint8Array(N), st = [k0]; at[k0] = 1; let c = 0;
      while (st.length){ const k = st.pop(), i = k % M.nx, j = (k - i) / M.nx; c++; const go = (q, step) => { if (M.ok(q) && !at[q] && (!step || Math.abs(M.h[q] - M.h[k]) <= 0.45)){ at[q] = 1; st.push(q); } };
        for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (i + di >= 0 && j + dj >= 0 && i + di < M.nx && j + dj < M.nz) go((j + dj) * M.nx + i + di, true);
        for (const q of M.LINK[k] || []) go(q, false); }
      if (c > most){ most = c; seen.set(at); } }
    let all = 0; for (let k = 0; k < N; k++) if (M.ok(k)) all++;
    if (all !== most) cut.push(vt + ' ' + (all - most) + ' av ' + all);
    const P = deckPoints(vt) || {}; for (const k in P) if (P[k] && P[k].k != null && !seen[P[k].k]) far.push(vt + ' ' + k);
    const D = (geoOf(vt).doors || [])[0]; if (D && D.at && P.door && Math.abs(M.at(P.door.k)[1] - D.at[1]) > 0.6) door.push(vt + ' ' + M.at(P.door.k)[1].toFixed(1) + ' mot ' + D.at[1].toFixed(1)); }
  t.ok(boats > 15 && !cut.length, 'dekkskartet: det går en vei til hver dørk på kartet fra arbeidsdekket (' + boats + ' båter)', cut);
  t.ok(!far.length, 'dekkskartet: det går en vei til hver plass mannskapet får', far);
  t.ok(!door.length, 'dekkskartet: plassen ved døra ligger på dørken døra står på', door);
}
