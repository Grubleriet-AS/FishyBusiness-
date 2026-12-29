// discord:54 (29.12.2026): hard-edged squares on the echo sounder's map. The landing notes' level is one value a 2 km cell (lokOfCell),
// and so are the shellfish layers the pots work, so the picture stepped at the cells' edges where two locations meet, and round the
// pots. The picture now reads between the four nearest cells; the catch (density) and the stock are as they were.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.tut = 0;
  // the same sea everywhere (no map in Node), so only the location and the stock can make a step
  K.set('isLand', () => false); K.set('depthF', () => 120); K.set('exposure', () => 0.6); K.set('feltAt', () => null);
  const H = m => (Date.UTC(2027, m - 1, 15, 12) - K.EPOCH) / 36e5, sh = (p, h, sp) => K.heatShown(K.heatSample(p, h), sp);
  // the largest step over 20 m across a cell's edge, among the edges within 30 km of a place where the location changes
  const worst = (lat, lon, h, sp) => { const o = K.P(lat, lon), X = Math.floor(o.x / 2) * 2, Y = Math.floor(o.y / 2) * 2; let w = 1, n = 0, den = 1;
    for (let x = X - 30; x <= X + 30; x += 2) for (let y = Y - 30; y <= Y + 30; y += 2){ const a = {x:x - 0.01, y:y + 0.7}, b = {x:x + 0.01, y:y + 0.7};
      if (K.lokOfCell(a).l === K.lokOfCell(b).l) continue; const u = sh(a, h, sp), v = sh(b, h, sp); if (Math.max(u, v) < 10) continue; n++; w = Math.max(w, Math.max(u, v) / Math.max(0.01, Math.min(u, v)));
      const s = sp === 'all' ? 'torsk' : sp, da = K.density(s, a, h), db = K.density(s, b, h); den = Math.max(den, Math.max(da, db) / Math.max(1e-6, Math.min(da, db))); }
    return {w, n, den}; };
  for (const [name, lat, lon, m, sp] of [['Bergen', 59.99, 5.34, 9, 'sei'], ['Haltenbanken', 65.5, 6.43, 1, 'all'], ['Senja', 69.42, 17.69, 2, 'sei'], ['Lofoten', 68.19, 13, 4, 'hyse'], ['Øst-Finnmark', 70.91, 28.18, 8, 'uer'], ['Helgeland, taskekrabbe', 66.98, 13.83, 11, 'taskekrabbe']]){
    const r = worst(lat, lon, H(m), sp);
    t.ok(r.n > 0 && r.w < 1.08, `${name}: ingen kant der to lokasjoner møtes (${sp}, ${r.n} rutegrenser, største sprang ${r.w.toFixed(2)} ganger; fangsten ${r.den.toFixed(2)} som før)`); }
  // pots: a cell the pots have worked fades into the sea round it
  { const o = K.P(71, 26.5), p = {x:Math.floor(o.x / 2) * 2 + 1, y:Math.floor(o.y / 2) * 2 + 1}, h = H(10); K.takeStock(p, 500, 'krabbe', true);
    const s0 = K.stockAt(p, 'krabbe', h); let w = 0, pr = null; for (let i = -40; i <= 40; i++){ const v = sh({x:p.x + i * 0.1 + 0.05, y:p.y}, h, 'krabbe'); if (pr !== null) w = Math.max(w, Math.abs(v - pr) / Math.max(v, pr)); pr = v; }
    t.ok(s0 < 0.5 && w < 0.2, `kongekrabben: ingen skarp firkant rundt teinene (igjen i ruta ${s0.toFixed(2)}, største sprang per 100 m ${(w * 100).toFixed(0)} %)`);
    t.ok(sh({x:p.x, y:p.y}, h, 'krabbe') < 0.5 * sh({x:p.x + 3, y:p.y}, h, 'krabbe'), 'midt i ruta vises det fortsatt at det er lite igjen');
    t.ok(Object.keys(S.cstk).length === 1, 'uttaket er som før: én rute'); }
  // inside a location, with nothing taken: exactly the density
  { S.cstk = {}; const o = K.P(69.4, 17.2), p = {x:Math.floor(o.x / 2) * 2 + 1.3, y:Math.floor(o.y / 2) * 2 + 0.9}, h = H(3), v = K.heatSample(p, h);
    t.near(v[0], 30 * K.density('torsk', p, h), 1e-9, 'inne i en lokasjon er bildet nøyaktig tettheten'); }
}
