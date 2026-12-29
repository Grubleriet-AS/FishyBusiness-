// The second colour's line along the hull (vessel3d.js topsides, designLines; 28.12.2026): it follows the sheer, and where the topsides step
// down at an end (the platforms abaft the aluminium boat's transom) it goes on as it lay, so no wedge of the first colour hangs into the second.
// 29.12.2026: at the stem and the transom too it goes on as it lay, where the hull's own lower edge runs up along them, and where the hull's
// paint goes on over the fender (geo.fendY) it follows the fender.
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, vesselSpec, glbHas, topsides, designLines, geoOf} = t.K, moved = {}, ends = {}, stripe = {}, hump = {};
  for (const k of Object.keys(VESSELS).filter(k => vesselSpec(k) && glbHas(k))){
    const TS = topsides(k); if (!TS) continue;
    const L = designLines(TS, {totone:[1, 1, 1], vann:[1, 1, 1]}), at = L.t, fb = TS.top[TS.N >> 1] - TS.bot[TS.N >> 1], N = TS.N, st = i => TS.z0 + (TS.z1 - TS.z0) * i / N, h = [];
    for (let i = Math.round(0.2 * N); i <= 0.8 * N; i++) h.push(at(st(i)) - (TS.bot[i] + 0.42 * Math.max(0.05, TS.top[i] - TS.bot[i])));
    const worst = Math.max(...h.map(Math.abs)); if (worst > 0.01) moved[k] = +worst.toFixed(3);
    // on the last sixteenth at each end the line rises no more than her own sheer does, from one station to the next (11 cm on an 11 m boat)
    for (const [nm, ln, out] of [['t', at, ends], ['v', L.v, stripe]]){ let w = 0;
      for (let i = 0; i < N; i++) if (i < N / 16 || i >= N - N / 16){ const s = Math.abs(ln(st(i + 1)) - ln(st(i))) - Math.abs(TS.sh[i + 1] - TS.sh[i]); w = Math.max(w, s); }
      if (w > 0.02 * fb) out[k] = +(w / fb).toFixed(2); }
    // (29.12.2026, steg 308) nowhere a hump: over any stretch the line lies no more than 0.35 of the side over what it is on both sides of it. The
    // band round the kyst21's funnel is in the hull's paint, was taken for the top of her side, and the second colour ran up over the bulwark there
    // (seen red against that: 1.7 m; the checks above took the hump for her own sheer)
    { const Y = Array.from({length:N + 1}, (_, i) => at(st(i))), q = Math.round(N / 8); let w = 0; for (let i = 0; i <= N; i++) w = Math.max(w, Y[i] - Math.max(Math.min(...Y.slice(Math.max(0, i - q), i + 1)), Math.min(...Y.slice(i, i + q + 1)))); if (w > 0.35 * fb) hump[k] = +w.toFixed(2); }
    if (k !== 'skiff') continue;
    // the line's own step from one station to the next, against the bottom edge's: aft of the transom it was 16 cm
    let hop = 0; for (let i = Math.round(TS.N * 0.6); i < TS.N; i++) hop = Math.max(hop, Math.abs((at(st(i + 1)) - TS.bot[i + 1]) - (at(st(i)) - TS.bot[i])));
    t.ok(hop < 0.05 * fb, `skiff: tofargelinja hopper ikke der sida trapper ned til plattingene (største hopp ${(hop * 100).toFixed(1)} cm av ${(fb * 100).toFixed(0)} cm side)`);
  }
  t.ok(Object.keys(moved).every(k => k === 'skiff'), 'midtskips ligger linja på 42 % av sidas egen høyde på hver båt (' + JSON.stringify(moved) + ')');
  t.ok(!Object.keys(ends).length, 'skillet går fram til stevnen og rundt hekken uten å klatre langs dem (stigning per stasjon som andel av sida: ' + JSON.stringify(ends) + ')');
  t.ok(!Object.keys(hump).length, 'skillet har ingen pukkel opp i skansen noe sted (' + JSON.stringify(hump) + ')');
  t.ok(!Object.keys(stripe).length, 'vannlinjestripa også (' + JSON.stringify(stripe) + ')');
  // the new fast sjark's colour sweeps up over the fender forward: the line under it follows the fender
  const S = topsides('sjarkny'), F = geoOf('sjarkny').fendY;
  t.ok(!!F && F.length > 4 && S.sh.every((y, i) => y <= Math.max(...F.map(p => p[1])) + 1e-6), 'sjarkny: skroget slutter ved fenderlista, og buen over den løfter ikke skillet');
}
