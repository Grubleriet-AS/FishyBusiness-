// The boat's wake as one profile (issue #461, 08.12.2026): what the sea shader and the foam map draw behind her follows from the
// boat's own fields, her speed through the water, the sea and the graphics level, here in one pure function that the 3D view turns
// into its uniforms (updateWake in view3d/14-sea.js) and tests/unit/kjolvannprofil.test.mjs pins. Never the boat type's name.
// b: {len, beam, draft, planing}; kn: speed through the water; sea: {hs: the significant wave height at the boat (m), wind (m/s)};
// gfx: {lvl: QUAL.lvl, 0 to 3}.
// A: the Kelvin waves' height, about 4.5 % of the length at the hump of the wave-making (Fr 0.38), less on the plane, capped at 2 m,
// so a 75 m trawler draws a wake her size (it was capped at 0.6 m for every hull, and her V vanished).
// armBreak: the diverging waves break along the cusp from Fr 0.2 and when they are tall enough to break (a 7 m boat at 5 knots
// hardly does), less on the plane, where the hull leaves the water.
// slope: the wake's normals are drawn steeper than its geometry (gain), capped at 0.4 in the shader and roughened by noise (a smooth ridge drew as a glass rod) (it was 0.18, which flattened the V); a big
// sea swallows a small boat's waves (seaVis, the wake's share of the energy), so the gain falls there but the foam stays.
// foamLife: wind breaks up the wake's foam faster (a factor on its lifetime). streakLen: how far astern the white streak down the
// middle reaches (its e-folding length), from 4 lengths at a working pace to some 26 on the plane. jitter: how much the sea
// unsettles the pattern (the arms waver and swell, wkWarp), never none (Magnus 08.12.2026: «The ocean is not a perfectly still
// pool of water»), full in a 2 m sea.
// turn: how hard she turns for her speed, 0 to 1 (Magnus 09.12.2026), from the radius in lengths (L / R = L yr / v; a radius of
// two lengths is hard) and her speed (Fr); yr her turn rate (rad/s). A hard turn at speed: the stern skids out and the rudder throws
// the screw's wash sideways, white water by the stern on the outer side, a smooth slick inside, and the Kelvin arms hardly form. A
// gentle or slow turn keeps the ordinary wake.
// strip: the smooth water along the hull, between it and the bow wave's foam band (the boundary layer; the band itself is thrown out
// with the beam in hullFoam, 01-shaders.js, which the fleet's boats share). bowSys: the bow's own diverging waves beside the
// stern's, on a long hull at speed; on a short one they merge into one V (Magnus' Figure 5, 09.12.2026).
function wakeProfile(b, kn, sea, gfx, yr){
  const L = Math.max(b.len || 6, 1), v = Math.max(kn, 0) * 0.5144, Fr = v / Math.sqrt(9.81 * L), k0 = 9.81 / Math.max(v * v, 1e-3);
  const pf = b.planing ? sstep(0.6, 1.2, Fr) : 0;
  const A = Math.min(0.045 * L * sstep(0.12, 0.38, Fr) * (1 - 0.55 * sstep(0.6, 1.5, Fr)), 2);
  const Ab = Math.min(0.6, 0.12 * v * v / (2 * 9.81)) * sstep(0.1, 0.35, Fr) * (1 - 0.5 * sstep(0.9, 1.6, Fr)) * (1 - 0.85 * pf);
  const hs = Math.max((sea && sea.hs) || 0, 0), seaVis = A * A / (A * A + 0.5 * hs * hs + 1e-6), lvl = clamp((gfx && gfx.lvl) || 0, 0, 3);
  return {
    Fr, v, k0, lam:2 * Math.PI / k0, pf, A, Ab,
    trans:1 - sstep(0.55, 1.0, Fr),
    bowBreak:sstep(0.28, 0.5, Fr) * (1 - pf),
    armBreak:sstep(0.2, 0.38, Fr) * sstep(0.15, 0.6, A) * (1 - 0.65 * sstep(0.9, 1.2, Fr)),
    slopeGain:[1, 1.1, 1.25, 1.25][lvl] * (0.35 + 0.65 * seaVis), seaVis,
    foamLife:1 - 0.4 * sstep(8, 16, (sea && sea.wind) || 0),
    jitter:0.35 + 0.65 * sstep(0.2, 2, hs),
    streakLen:L * (4 + 22 * sstep(0.3, 1, Fr)) * sstep(0.08, 0.25, Fr),
    turn:sstep(0.12, 0.45, L * Math.abs(yr || 0) / Math.max(v, 0.3)) * sstep(0.12, 0.32, Fr),
    strip:sstep(0.15, 0.3, Fr),
    bowSys:sstep(0.18, 0.32, Fr) * sstep(15, 40, L) * (1 - pf),
  };
}
