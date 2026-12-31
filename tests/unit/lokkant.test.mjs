// Tilbakemelding #2144 (31.12.2026): what a place has of a species comes from its statistical location (denAv, feltWl) and the fleet's
// pressure there (baseAt), looked up per 2 km cell. Read one cell at a time, the fish went in steps along the cells at the border
// between two locations: north of Magerøya (04-26 and 03-10) the sounder showed straight edges and square holes. density() now reads the
// four nearest cells by stockW's weights there. The land, the depth and the grounds are held even here, so only the locations differ.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.haill = null; S.stock = {}; S.tut = null;
  K.set('isLand', () => false); K.set('depthF', () => 120); K.set('exposure', () => 0.8); K.set('slopeAt', () => 4); K.set('feltAt', () => null);
  const H = m => (Date.UTC(2027, m, 31 - (m === 1 ? 3 : 0), 12) - K.EPOCH) / 3.6e6, lok = p => { const l = K.lokOfCell(p).l; return l < 0 ? '-' : K.RU.lok[l].c; };
  // the borders along the coast: a cell edge west-east or north-south with a location on each side, the first few near each place
  const STED = {'Magerøya':[71.25, 25.9], 'Båtsfjord':[70.75, 30], 'Lofoten':[68.1, 14], 'Ålesund':[62.6, 5.8], 'Egersund':[58.3, 5.8]};
  for (const [navn, [la, lo]] of Object.entries(STED)){
    const c = K.natP(la, lo), x0 = Math.floor(c.x / 2) * 2, y0 = Math.floor(c.y / 2) * 2, B = [];
    for (let r = 0; r < 60 && B.length < 6; r++) for (let j = -r; j <= r && B.length < 6; j++) for (const [i, k] of [[-r, j], [r, j], [j, -r], [j, r]]){ const p = {x:x0 + i * 2 + 1, y:y0 + k * 2 + 1};
      for (const [dx, dy] of [[1, 0], [0, 1]]) if (B.length < 6 && lok(p) !== lok({x:p.x + 2 * dx, y:p.y + 2 * dy})) B.push([p, dx, dy]); }
    let big = 0, far = 0, at = '';
    for (const m of [1, 6, 11]) for (const sp of ['torsk', 'hyse', 'sei', 'brosme', 'uer', 'taskekrabbe']) for (const [p, dx, dy] of B){
      const v = d => K.density(sp, {x:p.x + dx * (1 + d), y:p.y + dy * (1 + d)}, H(m)), a = v(-0.005), b = v(0.005), q = Math.abs(a - b) / Math.max(a, b, 0.02);
      if (q > big){ big = q; at = sp + ' ' + lok(p); }
      // in the middle of a cell with the same location all round, nothing has moved
      const u = K.denPlace(p); if (!u.m) far++; }
    t.ok(B.length === 6, `${navn}: ${B.length} grenser mellom to lokasjoner (${[...new Set(B.map(([p, dx, dy]) => lok(p) + '/' + lok({x:p.x + 2 * dx, y:p.y + 2 * dy})))].join(', ')})`);
    t.ok(big < 0.06, `${navn}: fisken går uten sprang over grensa (største sprang på 10 m ${(big * 100).toFixed(1)} %, ${at})`);
  }
  // away from the borders one cell is read, as before
  { const p = K.natP(71.3, 25.4), q = K.denPlace(p); t.ok(lok(p) === '04-26' && q.m === null, 'inne i en lokasjon leses én rute, som før'); }
  // and the point's own cell is back on q after a reading at a border
  { const p = K.natP(71.3, 25.4); let e = null; for (let i = 0; i < 400 && !e; i++){ const q = K.denPlace({x:p.x + i / 10, y:p.y}); if (q.m) e = q; } const c = e.c, T = K.denTime(H(1)); K.denSp('torsk', e, H(1), T); t.ok(e.c === c, 'punktets egen rute står på q etterpå'); }
}
