// The plough anchor in its bow roller hangs clear of the bow (29.12.2026): the shank lies on the roller, the fluke under it before the
// stem. It lay at one fixed place for all the boats (view3d/21-rescue-anchor.js ancStow), and its toe stood 4 to 46 cm inside the hull; on
// the 15 m boat it came out through the bulwark before the wheel. Measured on each near model with rays along the boat through points of
// the fluke (tools/deck/anker.py plog). Seen red against that code on all thirteen boats that carry one.
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, glbHas, glbPeek, glbLoad, vesselModel, anchorLen} = t.K;
  const bad = [], far = [], had = [];
  for (const k of Object.keys(VESSELS)){
    if (!glbHas(k)) continue; const m = vesselModel(k), bw = m && m.geo && m.geo.bower; if (!bw || bw.kind !== 'plog' || bw.pipe) continue; had.push(k);
    const L = anchorLen(bw), F = bw.fair, p = glbPeek(glbLoad(k), 'lod0').p, a = 12 * Math.PI / 180;
    // (no place given: as ancStow lays it, 12 degrees down over the roller with the eye 0.62 lengths aft of it)
    const eye = bw.stow ? bw.stow.eye : [F[0], F[1] + 0.03 * L, F[2] + 0.62 * L], c = bw.stow ? 1 : Math.cos(a), s = bw.stow ? 0 : Math.sin(a);
    if (bw.stow && Math.abs(bw.stow.crown[1] - eye[1]) > 1e-6) bad.push(k + ' skaftet er ikke vannrett');
    const near = []; for (let q = 0; q + 9 <= p.length; q += 9) if (Math.min(p[q + 2], p[q + 5], p[q + 8]) < F[2] + L && Math.min(p[q + 1], p[q + 4], p[q + 7]) < F[1]) near.push(q);
    const stem = (x, y) => { let z = Infinity; for (const q of near){ const ax = p[q + 3] - p[q], ay = p[q + 4] - p[q + 1], bx = p[q + 6] - p[q], by = p[q + 7] - p[q + 1], d = ax * by - bx * ay; if (Math.abs(d) < 1e-9) continue;
      const u = ((x - p[q]) * by - (y - p[q + 1]) * bx) / d, w = ((y - p[q + 1]) * ax - (x - p[q]) * ay) / d; if (u < 0 || w < 0 || u + w > 1) continue; z = Math.min(z, p[q + 2] + u * (p[q + 5] - p[q + 2]) + w * (p[q + 8] - p[q + 2])); } return z; };
    let deep = -9; for (let i = 0; i <= 8; i++) for (const u of [-1, -0.5, 0.03, 0.5, 1]){ const v = i / 8, w = Math.max(0.012, 0.25 * v ** 0.8), y = (-0.36 + 0.26 * v - 0.55 * w * Math.abs(u) ** 1.3) * L, z = (0.36 + 0.6 * v) * L;
      const gy = eye[1] + y * c - z * s; if (gy > F[1] - 0.13 * L) continue; const st = stem(F[0] + u * w * L, gy); if (st < Infinity) deep = Math.max(deep, eye[2] - z * c - y * s - st); }
    if (deep > -0.002) bad.push(`${k} ${(deep * 100).toFixed(0)} cm`);
    // the shank still lies over the roller, its eye aft of it and the fluke forward of it
    const e = (eye[2] - F[2]) / L; if (e < 0.15 || e > 0.63 || eye[1] < F[1]) far.push(`${k} ${e.toFixed(2)}`);
  }
  t.ok(had.length >= 13, `båtene med plogankeret i en rull: ${had.length}`);
  t.ok(!bad.length, 'plogankeret i rullen henger foran baugen og ikke inn i den' + (bad.length ? ': ' + bad.join(', ') : ''));
  t.ok(!far.length, 'skaftet ligger over rullen, øyet akter for den' + (far.length ? ': ' + far.join(', ') : ''));
}
