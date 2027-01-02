// The weather, the climate, the tide and the sun at a place are the same whoever asked before (F4, docs/planer/fangst-lik.md, 31.12.2026).
// Each keeps its last answer for a cell (5 km, the tide 1 km), and measured it at the first place asked about in the cell: the same boat at
// the same place and hour had a little other wind and stream by who had asked near by before her, and two runs of the same three days gave
// another catch (1 764 and 1 802 kg at Finnsnes). Here two places in one cell are asked about in both orders, along the coast.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), H = 8904.4, far = K.P(58.0, 7.2), far2 = K.P(70.9, 29.0);
  const all = p => ({vind:K.windAt(H, p), retning:K.windDir(H, p), luft:K.airTemp(H, p), byger:K.precipAt(H, p), flo:K.tideH(H, p), nivaa:K.tideCD(H, p), sol:K.sunAt(H, p).alt});
  const places = {Lista:[58.05, 6.6], Bergen:[60.4, 5.0], Smøla:[63.4, 7.9], Vestfjorden:[68.0, 14.6], Senja:[69.4, 17.2], Vardø:[70.4, 31.2]};
  let n = 0; const bad = new Set();
  for (const [name, [la, lo]] of Object.entries(places)){
    const m = K.P(la, lo);
    // (5 km: two corners of the cell; 1 km: the same for the tide's)
    for (const c of [5, 1]){ const cx = Math.round(m.x / c) * c, cy = Math.round(m.y / c) * c, a = {x:cx - 0.45 * c, y:cy + 0.4 * c}, b = {x:cx + 0.45 * c, y:cy - 0.45 * c};
      const o = [far, far2]; for (const f of o) all(f); const first = all(b); for (const f of o) all(f); all(a); const after = all(b); n++;
      for (const k in first){ if (c === 1 && !/flo|nivaa/.test(k)) continue; if (first[k] !== after[k]) bad.add(name + ' ' + k); } }
  }
  t.eq([...bad], [], 'samme sted og time: samme vind, retning, luft, byger, flo og sol, uansett hvem som spurte først i ruta (' + n + ' ruter fra Lista til Vardø)');
  // at a measuring point of the climate the weather is that point's own, whole: at Senja, which the game was calibrated on, no difference at all
  // (from #1205, the same day, the middle of the cell gave the neighbours a part: 0.007 °C at Senja, tests/climtest.py)
  const C = K.get('CLIM'), own = []; for (const c of C.pts) for (let m = 0; m < 12; m++) for (const k of ['t', 'sst', 'cloud']){ if (!c[k] || c[k].some(x => x == null)) continue; const Hm = (Date.UTC(2027, m, 15) - +K.gDate(0)) / 36e5; if (Math.abs(K.climV(k, Hm, c.at) - K.seasonal(c[k], Hm)) > 1e-9) own.push(c.n + ' ' + k); }
  t.eq([...new Set(own)].slice(0, 5), [], 'ved hvert målepunkt er klimaet punktets eget, hver måned (' + C.pts.length + ' punkter)');
  // the sea the minute step reckons with is that of the place itself, not of the first asked about within 100 m
  const p = K.P(69.4, 17.2), a = {x:p.x + 0.01, y:p.y}, b = {x:p.x + 0.04, y:p.y}; for (const n of ['expoFar', 'fetchHere']) K.set(n, n === 'expoFar' ? q => 100 + 100 * (q.x - p.x) : q => 5 + 20 * (q.x - p.x));
  const parts = q => JSON.stringify(K.hsParts(q, H)); K.hsPartsAt(a, H);
  t.eq(JSON.stringify(K.hsPartsAt(b, H)), parts(b), 'sjøen der båten ligger regnes ut for stedet selv');
  t.eq(K.hsAt(b, H), Math.max(0.05, Math.hypot(K.hsParts(b, H).w, K.hsParts(b, H).sw)), 'og bølgehøyden er den samme sjøens');
  K.hsPartsAt(a, H); const d1 = K.dynDrift('sjark', b, H); K.hsPartsAt(far, H); const d2 = K.dynDrift('sjark', b, H);
  t.eq(JSON.stringify(d1), JSON.stringify(d2), 'driften ved redskapet er den samme, uansett hvem som spurte om sjøen like ved');
}
