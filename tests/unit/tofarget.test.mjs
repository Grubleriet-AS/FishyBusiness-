// The second colour's line along the hull (vessel3d.js topsides, designLines; 28.12.2026): it follows the sheer, and where the topsides step
// down at an end (the platforms abaft the aluminium boat's transom) it goes on as it lay, so no wedge of the first colour hangs into the second.
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, vesselSpec, glbHas, topsides, designLines} = t.K, moved = {};
  for (const k of Object.keys(VESSELS).filter(k => vesselSpec(k) && glbHas(k))){
    const TS = topsides(k); if (!TS) continue;
    const at = designLines(TS, {totone:[1, 1, 1]}).t, fb = TS.top[TS.N >> 1] - TS.bot[TS.N >> 1], st = i => TS.z0 + (TS.z1 - TS.z0) * i / TS.N, h = [];
    for (let i = 0; i <= TS.N; i++) h.push(at(st(i)) - (TS.bot[i] + 0.42 * Math.max(0.05, TS.top[i] - TS.bot[i])));
    const worst = Math.max(...h.map(Math.abs)); if (worst > 0.01) moved[k] = +worst.toFixed(3);
    if (k !== 'skiff') continue;
    // the line's own step from one station to the next, against the bottom edge's: aft of the transom it was 16 cm
    let hop = 0; for (let i = Math.round(TS.N * 0.6); i < TS.N; i++) hop = Math.max(hop, Math.abs((at(st(i + 1)) - TS.bot[i + 1]) - (at(st(i)) - TS.bot[i])));
    t.ok(hop < 0.05 * fb, `skiff: tofargelinja hopper ikke der sida trapper ned til plattingene (største hopp ${(hop * 100).toFixed(1)} cm av ${(fb * 100).toFixed(0)} cm side)`);
  }
  t.ok(Object.keys(moved).every(k => k === 'skiff'), 'på alle andre båter ligger linja der den lå, etter sidas egen høyde (' + JSON.stringify(moved) + ')');
}
