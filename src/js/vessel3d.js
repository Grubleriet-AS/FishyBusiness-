'use strict';
// ===== VESSEL MODELS =====
// The vessels in 3D, built from one spec per type out of a kit of lofted hulls and fittings. Nothing here touches WebGL: the builders
// return arrays that the 3D view uploads, and the market draws its side views from the same specs.
// Boat-local metres: bow towards -z, starboard +x, the waterline at y = 0.
// the geometry builder with normals and gloss in the colour's alpha (view3d.js NB() adds the GL buffers)
function VB(){
  const p = [], n = [], c = [];
  const o = {p, n, c, lod:1,
    v(a, nn, k){ p.push(a[0], a[1], a[2]); n.push(nn[0], nn[1], nn[2]); c.push(k[0], k[1], k[2], k[3] === undefined ? 0.2 : k[3]); },
    tri(a, b, d, k){ const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], nn = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(nn[0], nn[1], nn[2]) || 1; const q = [nn[0] / l, nn[1] / l, nn[2] / l]; o.v(a, q, k); o.v(b, q, k); o.v(d, q, k); },
    quad(a, b, d, e, k){ o.tri(a, b, d, k); o.tri(a, d, e, k); },
    // a grid of points G[i][j] with smooth normals; colour per cell from kf(i, j)
    grid(G, kf){
      const R = G.length, C = G[0].length, N = [];
      for (let i = 0; i < R; i++){ N.push([]); for (let j = 0; j < C; j++){
        const a = G[Math.min(R - 1, i + 1)][j], b = G[Math.max(0, i - 1)][j], d = G[i][Math.min(C - 1, j + 1)], e = G[i][Math.max(0, j - 1)];
        const u = [a[0] - b[0], a[1] - b[1], a[2] - b[2]], w = [d[0] - e[0], d[1] - e[1], d[2] - e[2]], nn = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(nn[0], nn[1], nn[2]) || 1;
        N[i].push([nn[0] / l, nn[1] / l, nn[2] / l]); } }
      for (let i = 0; i < R - 1; i++) for (let j = 0; j < C - 1; j++){ const k = kf(i, j); o.v(G[i][j], N[i][j], k); o.v(G[i + 1][j], N[i + 1][j], k); o.v(G[i + 1][j + 1], N[i + 1][j + 1], k); o.v(G[i][j], N[i][j], k); o.v(G[i + 1][j + 1], N[i + 1][j + 1], k); o.v(G[i][j + 1], N[i][j + 1], k); }
    },
    // a tube along a polyline (stainless rails, handles)
    tube(P, r, k, sides){
      sides = sides || 8; const G = [];
      for (let i = 0; i < P.length; i++){
        const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; let t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; const tl = Math.hypot(t[0], t[1], t[2]) || 1; t = t.map(x => x / tl);
        let up = Math.abs(t[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]; let s = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]]; const sl = Math.hypot(s[0], s[1], s[2]); s = s.map(x => x / sl);
        const u = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]], row = [];
        for (let j = 0; j <= sides; j++){ const an = j / sides * Math.PI * 2, ca = Math.cos(an), sa = Math.sin(an); row.push([P[i][0] + (s[0] * ca + u[0] * sa) * r, P[i][1] + (s[1] * ca + u[1] * sa) * r, P[i][2] + (s[2] * ca + u[2] * sa) * r]); }
        G.push(row);
      }
      o.grid(G, () => k);
      if (r >= 0.03) for (const i of [0, P.length - 1]){ const R = G[i]; for (let j = 0; j < sides; j++) o.tri(P[i], R[j], R[j + 1], k); }
    },
    box(cx, cy, cz, sx, sy, sz, k, kTop){ const x0 = cx - sx / 2, x1 = cx + sx / 2, z0 = cz - sz / 2, z1 = cz + sz / 2, y1 = cy + sy;
      o.quad([x0, cy, z1], [x1, cy, z1], [x1, y1, z1], [x0, y1, z1], k); o.quad([x1, cy, z0], [x0, cy, z0], [x0, y1, z0], [x1, y1, z0], k);
      o.quad([x0, cy, z0], [x0, cy, z1], [x0, y1, z1], [x0, y1, z0], k); o.quad([x1, cy, z1], [x1, cy, z0], [x1, y1, z0], [x1, y1, z1], k);
      o.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], kTop || k); o.quad([x0, cy, z0], [x1, cy, z0], [x1, cy, z1], [x0, cy, z1], k); },
    // a box with rounded vertical and top edges, lofted along z (cowlings, cushions, pods)
    rbox(cx, cy, cz, w, h, d, r, k, taper){
      taper = taper || 0; const G = [], NZ = Math.max(3, Math.round(10 * o.lod)), NA = Math.max(8, Math.round(20 * o.lod / 4) * 4);
      for (let i = 0; i <= NZ; i++){
        const t = i / NZ, zz = cz - d / 2 + d * t, e = Math.min(1, Math.sin(Math.PI * t) * 1.25), sc = 1 - taper * t, hw = (w / 2) * sc * (0.5 + 0.5 * e), hh = h * (0.55 + 0.45 * e), row = [];
        for (let j = 0; j <= NA; j++){ const an = j / NA * Math.PI * 2, ca = Math.cos(an), sa = Math.sin(an), px = Math.sign(ca) * Math.max(0, Math.abs(ca) * (hw) - 0) , py = sa;
          // rounded rectangle via superellipse
          const ex = Math.sign(ca) * Math.pow(Math.abs(ca), 0.35), ey = Math.sign(sa) * Math.pow(Math.abs(sa), 0.35);
          row.push([cx + ex * hw, cy + hh / 2 + ey * hh / 2, zz]); }
        G.push(row);
      }
      o.grid(G, () => k);
      // close both ends
      for (const i of [0, NZ]){ const R = G[i], c = R.slice(0, NA).reduce((a, q) => [a[0] + q[0] / NA, a[1] + q[1] / NA, a[2] + q[2] / NA], [0, 0, 0]); for (let j = 0; j < NA; j++) o.tri(c, R[j], R[j + 1], k); }
    },
    disc(c0, nrm, r, k, seg){ seg = seg || 16; const up = Math.abs(nrm[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]; let s = [nrm[1] * up[2] - nrm[2] * up[1], nrm[2] * up[0] - nrm[0] * up[2], nrm[0] * up[1] - nrm[1] * up[0]]; const sl = Math.hypot(...s); s = s.map(x => x / sl); const u = [s[1] * nrm[2] - s[2] * nrm[1], s[2] * nrm[0] - s[0] * nrm[2], s[0] * nrm[1] - s[1] * nrm[0]];
      for (let j = 0; j < seg; j++){ const a0 = j / seg * Math.PI * 2, a1 = (j + 1) / seg * Math.PI * 2, P0 = [c0[0] + (s[0] * Math.cos(a0) + u[0] * Math.sin(a0)) * r, c0[1] + (s[1] * Math.cos(a0) + u[1] * Math.sin(a0)) * r, c0[2] + (s[2] * Math.cos(a0) + u[2] * Math.sin(a0)) * r], P1 = [c0[0] + (s[0] * Math.cos(a1) + u[0] * Math.sin(a1)) * r, c0[1] + (s[1] * Math.cos(a1) + u[1] * Math.sin(a1)) * r, c0[2] + (s[2] * Math.cos(a1) + u[2] * Math.sin(a1)) * r]; o.v(c0, nrm, k); o.v(P0, nrm, k); o.v(P1, nrm, k); } },
  };
  return o;
}

// ---------- palette (rgb and gloss) ----------
const VC = {
  white:[0.93, 0.94, 0.93, 0.6], cream:[0.92, 0.9, 0.82, 0.55], navy:[0.08, 0.16, 0.3, 0.65], red:[0.7, 0.12, 0.1, 0.55], blue:[0.12, 0.28, 0.52, 0.55],
  green:[0.1, 0.3, 0.2, 0.5], teal:[0.06, 0.32, 0.36, 0.55], black:[0.08, 0.09, 0.1, 0.4], grey:[0.55, 0.58, 0.6, 0.35], yellow:[0.95, 0.74, 0.12, 0.45],
  orange:[0.95, 0.42, 0.08, 0.4], afRed:[0.48, 0.12, 0.1, 0.12], afBlack:[0.1, 0.1, 0.11, 0.12], deck:[0.4, 0.45, 0.42, 0.1], deckRed:[0.5, 0.2, 0.16, 0.1],
  wood:[0.55, 0.4, 0.25, 0.15], teak:[0.6, 0.46, 0.3, 0.2], steel:[0.76, 0.78, 0.8, 0.85], galv:[0.6, 0.62, 0.63, 0.4], dark:[0.13, 0.14, 0.16, 0.3],
  rubber:[0.06, 0.06, 0.07, 0.2], inner:[0.86, 0.87, 0.85, 0.3], glassTint:[0.25, 0.32, 0.38, 0.95], lifeRaft:[0.92, 0.92, 0.9, 0.5], tub:[0.16, 0.42, 0.72, 0.45]
};

// ---------- the hull: lofted from stations (s = 0 at the transom or stern post, 1 at the stem) ----------
// H: L, B (beam), T (greatest draft, keel included), F (freeboard at the lowest point of the sheer), fr / ar (sheer rise at the bow /
// stern), rake / srake (stem rake and stern overhang, m), tw (transom half-width at the sheer as a share of the beam; 0 = double-ended),
// smax (station of greatest beam), entry / run (fineness of the bow and the stern), Tc (depth of the hull body; the rest is keel or
// skeg), n (bilge fullness: 2 round, 3 boxy, 1.6 slack), flare, form 'round' or 'chine' (dr / drF: deadrise aft and forward, degrees),
// trise (how far the bottom rises at the transom, 0–1), bulH (bulwark height above the deck), soleY (open boats: the floor), col.
function hullShape(H){
  const L = H.L, B = H.B, T = H.T, Tc = H.Tc || T * 0.7, rake = H.rake || 0, srake = H.srake || 0, Lb = L - rake - Math.max(0, srake);
  const smax = H.smax || 0.45, tw = H.tw || 0, entry = H.entry || 2, run = H.run || 2;
  const hbS = s => {
    let f;
    if (s >= smax){ const u = (s - smax) / (1 - smax); f = Math.pow(Math.max(0, 1 - Math.pow(u, entry)), 0.62); }
    else { const u = (smax - s) / smax; f = tw > 0 ? 1 - (1 - tw) * Math.pow(u, run) : Math.pow(Math.max(0, 1 - Math.pow(u, run)), 0.62); }
    return Math.max(0.025, B / 2 * f);
  };
  const flareAt = s => (H.flare || 0.05) + (H.flareFwd || 0.08) * sstep(0.55, 1, s);
  const hbW = s => Math.max(0.02, hbS(s) * (1 - flareAt(s)));
  const sh = s => H.F + (H.fr || 0) * Math.pow(sstep(0.4, 1, s), 1.6) + (H.ar || 0) * Math.pow(sstep(0.55, 0, s), 2);
  // depth of the hull body at the centreline: the forefoot rises to the stem, the bottom rises at the transom (or to the stern post)
  const kb = s => { let d = Tc;
    d *= 1 - 0.88 * sstep(H.ff || 0.72, 1, s);
    d *= tw > 0 ? 1 - (1 - (H.trise == null ? 0.4 : H.trise)) * sstep(0.4, 0, s) : 1 - 0.85 * sstep(0.32, 0, s);
    return Math.max(0.04, d); };
  const keelD = s => Math.max(0, T - Tc) * sstep(0.04, 0.16, s) * (1 - sstep(0.62, 0.8, s));
  const nAt = s => (H.n || 2.2) * (1 - 0.4 * sstep(0.55, 1, s)) * (tw > 0 ? 1 : 1 - 0.3 * sstep(0.35, 0, s));
  // z of a point at station s and height share hf (0 at the keel, 1 at the sheer): the stem rakes forward and the stern overhangs
  const c0 = -L / 2 + Lb / 2 + rake;
  const zAt = (s, hf) => c0 + Lb / 2 - s * Lb - rake * hf * sstep(0.5, 1, s) + srake * hf * sstep(0.5, 0, s);
  // half-section (x >= 0) as rows of [x, y] from the keel to the sheer
  const section = (s, NJ) => {
    const out = [], k = kb(s), W = hbW(s), Sb = hbS(s), Y = sh(s);
    if (H.form === 'chine'){
      const dr = ((H.dr || 14) + ((H.drF || 36) - (H.dr || 14)) * sstep(0.25, 1, s)) * Math.PI / 180, cx = W * 0.94, cy = Math.min(Y - 0.15, -k + cx * Math.tan(dr) * 0.92);
      const nb = Math.max(3, Math.round(NJ * 0.45)), ns = Math.max(3, NJ - nb);
      for (let j = 0; j <= nb; j++){ const t = j / nb, x = cx * t; out.push([x, -k + (cy + k) * (t * 0.85 + 0.15 * Math.sin(t * Math.PI / 2)), 'b']); }
      for (let j = 1; j <= ns; j++){ const t = j / ns; out.push([cx + (Sb - cx) * Math.pow(t, 0.85), cy + (Y - cy) * t, 's']); }
      return out;
    }
    const nl = Math.max(3, Math.round(NJ * 0.62)), nu = Math.max(2, NJ - nl), nn = nAt(s);
    for (let j = 0; j <= nl; j++){ const ph = j / nl * Math.PI / 2, x = W * Math.pow(Math.sin(ph), 2 / nn), y = -k + k * (1 - Math.pow(Math.cos(ph), 2 / nn)); out.push([x, y]); }
    for (let j = 1; j <= nu; j++){ const t = j / nu; out.push([W + (Sb - W) * Math.pow(t, 1.25), Y * t]); }
    return out;
  };
  // half-breadth of the inside of the hull at height y (for the deck and the bulwarks)
  const xAt = (s, y) => { const sec = section(s, 16); for (let j = 1; j < sec.length; j++){ const a = sec[j - 1], b = sec[j]; if (b[1] >= y){ const t = (y - a[1]) / Math.max(1e-6, b[1] - a[1]); return a[0] + (b[0] - a[0]) * Math.max(0, Math.min(1, t)); } } return hbS(s); };
  const deckY = s => H.soleY != null ? H.soleY : sh(s) - (H.bulH || 0) - (H.fcs && s > H.fcs.s ? -H.fcs.h * sstep(H.fcs.s, H.fcs.s + 0.02, s) : 0);
  // station at a z (inverse of zAt at mid height, close enough for placing fittings)
  const sOf = z => Math.max(0, Math.min(1, (c0 + Lb / 2 - z) / Lb));
  return {H, L, B, hbS, hbW, sh, kb, keelD, zAt, section, xAt, deckY, sOf};
}
// the hull surface, keel, transom, deck and bulwarks into builder o; lod 1 near, lower further away
function hullBuild(o, hs, lod){
  const H = hs.H, col = H.col || {}, NS = Math.max(10, Math.round((H.NS || 40) * lod)), NJ = Math.max(5, Math.round(14 * lod));
  const hullC = col.hull || VC.white, botC = col.bottom || VC.afRed, bootC = col.boot || VC.black, stripeC = col.stripe, sheerY = s => hs.sh(s);
  const rows = []; for (let i = 0; i <= NS; i++){ const s = i / NS, Y = hs.sh(s), k = hs.kb(s); rows.push(hs.section(s, NJ).map(q => [q[0], q[1], hs.zAt(s, (q[1] + k) / Math.max(0.05, Y + k)), q[2]])); }
  const lowC = col.lower, bandY = H.bandY || 0;
  const colAt = (y, s) => y < -0.02 ? botC : y < 0.1 ? bootC : (stripeC && y > sheerY(s) - (H.stripeW || 0.14)) ? stripeC : (lowC && y < bandY) ? lowC : hullC;
  const side = (sg, from, to) => {
    const G = rows.map(r => { const sl = r.slice(from, to + 1).map(q => [sg * q[0], q[1], q[2]]); return sg > 0 ? sl : sl.reverse(); });
    o.grid(G, (i, j) => { const a = G[i][j], b = G[i + 1][j + 1]; return colAt((a[1] + b[1]) / 2, i / NS); });
  };
  if (H.form === 'chine'){ const nb = rows[0].findIndex(q => q[3] === 's') - 1; for (const sg of [1, -1]){ side(sg, 0, nb); side(sg, nb, rows[0].length - 1); } }
  else for (const sg of [1, -1]) side(sg, 0, rows[0].length - 1);
  // transom: a fan over the aft section
  if ((H.tw || 0) > 0){ const r = rows[0], cy = (hs.sh(0) - hs.kb(0)) / 2, c = [0, cy, r[r.length - 1][2] * 0.5 + r[0][2] * 0.5];
    for (const sg of [1, -1]) for (let j = 0; j < r.length - 1; j++){ const a = [sg * r[j][0], r[j][1], r[j][2]], b = [sg * r[j + 1][0], r[j + 1][1], r[j + 1][2]]; const k = colAt((a[1] + b[1]) / 2, 0); if (sg > 0) o.tri(c, b, a, k); else o.tri(c, a, b, k); } }
  // keel or skeg, and a rudder aft
  { const KS = Math.max(6, Math.round(14 * lod)), kw = H.kw || Math.max(0.05, H.B * 0.025), G = [];
    for (let i = 0; i <= KS; i++){ const s = 0.03 + 0.8 * i / KS, d = hs.keelD(s), y0 = -hs.kb(s) + 0.02, z = hs.zAt(s, 0); G.push([[kw, y0, z], [kw, y0 - d, z], [-kw, y0 - d, z], [-kw, y0, z]]); }
    if (H.T - (H.Tc || H.T * 0.7) > 0.08) o.grid(G, () => botC);
    if (!H.noRudder){ const z = hs.zAt(0, 0) - (H.tw ? 0.25 : 0.05), y0 = -hs.kb(0.04) * 0.8, rh = Math.max(0.35, H.T * 0.55); o.box(0, y0 - rh, z, 0.05, rh, Math.max(0.3, H.L * 0.045), botC); }
  }
  // deck (or the floor of an open boat), the inside of the bulwarks, and the rail along the sheer
  { const DS = Math.max(8, Math.round(NS * 0.6)), G = [], IN = [[], []], deckC = col.deck || VC.deck, inC = col.inner || VC.inner;
    for (let i = 0; i <= DS; i++){ const s = 0.005 + 0.985 * i / DS, y = hs.deckY(s), xd = Math.max(0.02, hs.xAt(s, y) - 0.05), z = hs.zAt(s, 0.95), row = [];
      for (let j = 0; j <= 4; j++){ const u = -1 + j / 2; row.push([u * xd, y + 0.03 * (1 - u * u) * (H.soleY != null ? 0 : 1), z]); } G.push(row);
      const Y = hs.sh(s), xs = Math.max(xd, hs.hbS(s) - 0.06); IN[0].push([[xd, y, z], [xs, Y, z]]); IN[1].push([[-xs, Y, z], [-xd, y, z]]); }
    o.grid(G, () => deckC); for (const g of IN) o.grid(g, () => inC);
    if (!H.noRail){ for (const sg of [1, -1]){ const P = []; for (let i = 0; i <= DS; i++){ const s = 0.005 + 0.985 * i / DS; P.push([sg * (hs.hbS(s) - 0.02), hs.sh(s) + 0.02, hs.zAt(s, 1)]); } o.tube(P, H.railR || 0.045, col.rail || VC.dark, Math.max(4, Math.round(6 * lod))); } }
  }
  // a bulbous bow below the waterline (ocean vessels)
  if (H.bulb){ const z = hs.zAt(1, 0) - H.bulb * 0.4; o.rbox(0, -hs.H.Tc * 0.75, z + H.bulb * 0.6, H.bulb * 0.9, H.bulb * 0.9, H.bulb * 2.6, H.bulb * 0.45, botC, 0.35); }
}
// a cap at the height of the sheer over the inside of the hull, drawn into the depth buffer only so the sea is not drawn inside an open hull
function hullCap(hs){
  const out = [], N = 24;
  for (let i = 0; i < N; i++){ const s0 = 0.005 + 0.99 * i / N, s1 = 0.005 + 0.99 * (i + 1) / N, a = [hs.hbS(s0) - 0.03, hs.sh(s0) - 0.02, hs.zAt(s0, 1)], b = [hs.hbS(s1) - 0.03, hs.sh(s1) - 0.02, hs.zAt(s1, 1)];
    out.push([[-a[0], a[1], a[2]], [a[0], a[1], a[2]], [b[0], b[1], b[2]]], [[-a[0], a[1], a[2]], [b[0], b[1], b[2]], [-b[0], b[1], b[2]]]); }
  return out;
}

// ---------- fittings ----------
// a wall between two corners at the deck (A, B) up to the matching top corners, with a band of windows: glass goes to the glass builder
function wallWin(o, gb, A0, B0, A1, B1, sill, top, nwin, wallC, frameC, mull){
  const at = (P0, P1, f) => [P0[0] + (P1[0] - P0[0]) * f, P0[1] + (P1[1] - P0[1]) * f, P0[2] + (P1[2] - P0[2]) * f];
  const h = A1[1] - A0[1], fs = sill / h, ft = top / h, a0 = A0, b0 = B0, as = at(A0, A1, fs), bs = at(B0, B1, fs), at_ = at(A0, A1, ft), bt = at(B0, B1, ft);
  o.quad(a0, b0, bs, as, wallC); o.quad(at_, bt, B1, A1, wallC);
  if (!nwin){ o.quad(as, bs, bt, at_, wallC); return; }
  const m = mull || 0.07, L = Math.hypot(B0[0] - A0[0], B0[2] - A0[2]), mf = m / Math.max(0.1, L);
  for (let k = 0; k <= nwin; k++){ const f = k / nwin, f0 = Math.max(0, f - mf / 2), f1 = Math.min(1, f + mf / 2);
    o.quad(at(as, bs, f0), at(as, bs, f1), at(at_, bt, f1), at(at_, bt, f0), frameC);
    if (k < nwin && gb){ const g0 = f1, g1 = (k + 1) / nwin - mf / 2; gb.quad(at(as, bs, g0), at(as, bs, g1), at(at_, bt, g1), at(at_, bt, g0), VC.glassTint); } }
}
// a wheelhouse: footprint at deck height y0 from zf (front) to za (aft), width w, height hgt; rake moves the top of the front wall aft
// (negative: leans forward, as on most northern fishing boats); returns where the helm, the roof and the side lights are
function partHouse(o, gb, p, y0, hs){
  const w = hs ? Math.min(p.w, 2 * (Math.min(hs.xAt(hs.sOf(p.zf), Math.min(y0, hs.sh(hs.sOf(p.zf)))), hs.xAt(hs.sOf(p.za), Math.min(y0, hs.sh(hs.sOf(p.za))))) - 0.12)) : p.w, hw = w / 2, hgt = p.h, zf = p.zf, za = p.za, rk = p.rake || 0, tm = p.tumble == null ? 0.06 : p.tumble, y1 = y0 + hgt, c = p.col || VC.white, fc = p.frame || VC.dark;
  const FL0 = [-hw, y0, zf], FR0 = [hw, y0, zf], AL0 = [-hw, y0, za], AR0 = [hw, y0, za], FL1 = [-hw + tm, y1, zf + rk], FR1 = [hw - tm, y1, zf + rk], AL1 = [-hw + tm, y1, za], AR1 = [hw - tm, y1, za];
  const sill = p.sill || hgt * 0.5, top = hgt - (p.band || 0.18), nw = p.nwin || 3, ns = p.nside || Math.max(1, Math.round((za - zf) / 1.1));
  wallWin(o, gb, FL0, FR0, FL1, FR1, sill, top, nw, c, fc);                        // front
  wallWin(o, gb, FR0, AR0, FR1, AR1, sill, top, ns, c, fc);                        // starboard
  wallWin(o, gb, AR0, AL0, AR1, AL1, p.aftWin ? sill : hgt * 0.98, top, p.aftWin ? 2 : 0, c, fc);   // aft
  wallWin(o, gb, AL0, FL0, AL1, FL1, sill, top, ns, c, fc);                        // port
  // roof with a little overhang and a visor over the front windows
  const rc = p.roof || c, ov = p.over == null ? 0.12 : p.over;
  o.box(0, y1, (zf + rk + za) / 2, w - 2 * tm + 2 * ov, 0.09, za - zf - rk + 2 * ov, rc);
  if (p.visor !== false) o.quad([-hw + tm - ov, y1, zf + rk - ov], [hw - tm + ov, y1, zf + rk - ov], [hw - tm + ov, y1 - 0.06, zf + rk - ov - 0.28], [-hw + tm - ov, y1 - 0.06, zf + rk - ov - 0.28], rc);
  // door aft on the starboard side
  const dz0 = za - Math.min(0.95, (za - zf) * 0.45), dz1 = za - 0.15; o.quad([hw + 0.012, y0 + 0.08, dz0], [hw + 0.012, y0 + 0.08, dz1], [hw - tm * 0.85 + 0.012, y1 - 0.25, dz1], [hw - tm * 0.85 + 0.012, y1 - 0.25, dz0], p.door || VC.grey);
  // inside: console under the front windows, the wheel and a seat
  const hx = p.helmX || 0, zc = zf + Math.max(0, rk) * 0.45 + 0.28;
  o.box(hx, y0, zc, Math.min(w * 0.75, 1.6), 0.95, 0.45, VC.dark, VC.black);
  const wz = zc + 0.32; o.disc([hx, y0 + 1.06, wz], [0, 0.35, 0.94], 0.2, VC.wood, Math.max(8, Math.round(14 * o.lod)));
  o.tube([[hx, y0 + 1.0, wz - 0.02], [hx, y0 + 0.92, zc + 0.15]], 0.025, VC.steel, 6);
  if (o.lod > 0.5) o.rbox(hx, y0 + 0.5, wz + 0.75, 0.48, 0.5, 0.45, 0.1, VC.black);
  return {roofY:y1 + 0.09, zf, za, rk, helm:[hx, y0, wz + 0.42], eye:[hx, y0 + 1.66, wz + 0.4], sideL:[[-hw - 0.04, y1 - 0.22, zf + 0.25], [hw + 0.04, y1 - 0.22, zf + 0.25]], top:[0, y1 + 0.09, (zf + za) / 2]};
}
function partMast(o, p, base){
  const x = p.x || 0, z = p.z, y0 = base, h = p.h || 2.4, sc = VC.steel, out = {};
  o.tube([[x, y0, z], [x, y0 + h, z]], p.r || 0.05, p.col || VC.white, 8);
  o.tube([[x - (p.span || 0.6), y0 + h * 0.72, z], [x + (p.span || 0.6), y0 + h * 0.72, z]], 0.03, p.col || VC.white, 6);
  if (p.radar === 'open'){ o.box(x, y0 + h * 0.5, z - 0.35, 0.22, 0.2, 0.22, VC.dark); o.box(x, y0 + h * 0.5 + 0.2, z - 0.35, p.radarL || 1.8, 0.12, 0.12, VC.white); }
  if (p.radar === 'dome') o.rbox(x, y0 + h * 0.5, z - 0.35, 0.6, 0.24, 0.6, 0.12, VC.white);
  for (const ax of [-0.25, 0.25]) o.tube([[x + ax, y0 + h * 0.72, z], [x + ax * 1.1, y0 + h * 0.72 + 0.9, z]], 0.008, VC.dark, 4);
  out.top = [x, y0 + h + 0.1, z]; return out;
}
function partExhaust(o, p, base){ o.tube([[p.x, base, p.z], [p.x, base + p.h, p.z]], p.r || 0.07, VC.black, 8); }
// stainless rails on stanchions along the sheer, from station s0 to s1
function partRails(o, hs, p){
  for (const sg of [1, -1]){ const P = [], N = 10; for (let i = 0; i <= N; i++){ const s = p.s0 + (p.s1 - p.s0) * i / N, y = hs.sh(s) + (p.h || 0.65); P.push([sg * (hs.hbS(s) - 0.05), y, hs.zAt(s, 1)]); if (i % 2 === 0) o.tube([[sg * (hs.hbS(s) - 0.05), hs.sh(s), hs.zAt(s, 1)], [sg * (hs.hbS(s) - 0.05), y, hs.zAt(s, 1)]], 0.018, VC.steel, 5); }
    o.tube(P, 0.022, VC.steel, 6); }
}
// an A-frame gallows (galge) at the stern
function partGallows(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s), x = hs.xAt(s, y) - 0.15, h = p.h || 2.6, c = p.col || VC.yellow;
  for (const sg of [1, -1]) o.tube([[sg * x, y, p.z], [sg * x * 0.55, y + h, p.z - 0.15]], 0.06, c, 8);
  o.tube([[-x * 0.55, y + h, p.z - 0.15], [x * 0.55, y + h, p.z - 0.15]], 0.06, c, 8); o.disc([0, y + h - 0.25, p.z - 0.15], [1, 0, 0], 0.16, VC.dark, 10); }
// line or net hauler on the starboard rail, a davit with block for the pots
function partHauler(o, hs, p){ const s = hs.sOf(p.z), y = hs.sh(s), x = hs.hbS(s) - 0.15, c = p.col || VC.orange;
  o.tube([[x - 0.2, hs.deckY(s), p.z], [x - 0.2, y + 0.35, p.z]], 0.07, VC.galv, 8);
  if (p.kind === 'garn'){ o.tube([[x - 0.45, y + 0.5, p.z], [x + 0.15, y + 0.5, p.z]], 0.22, c, 14); o.disc([x - 0.45, y + 0.5, p.z], [-1, 0, 0], 0.3, c, 14); o.disc([x + 0.15, y + 0.5, p.z], [1, 0, 0], 0.3, c, 14); }
  else { o.disc([x - 0.08, y + 0.48, p.z], [0.9, 0.3, 0], 0.26, c, 16); o.tube([[x - 0.14, y + 0.46, p.z], [x - 0.02, y + 0.5, p.z]], 0.27, c, 16); o.tube([[x + 0.12, y + 0.08, p.z - 0.25], [x + 0.12, y + 0.08, p.z + 0.25]], 0.05, VC.steel, 8); }
}
function partDavit(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s), x = hs.hbS(s) - 0.2, h = p.h || 2.2;
  o.tube([[x, y, p.z], [x, y + h, p.z], [x + 0.9, y + h + 0.15, p.z]], 0.06, p.col || VC.yellow, 8); o.disc([x + 0.9, y + h, p.z], [0, 0, 1], 0.12, VC.dark, 10); }
// fish tubs on deck, a stack of pots, a liferaft canister on the roof
// A tub (0.85 m) whose outer edge would stand outside the hull where it narrows (the snekke's stern: tilbakemelding #36, «kassen som går
// igjennom båten») is pulled in, and moved towards amidships when there is no room for two side by side.
function partTubs(o, hs, p){
  for (let i = 0; i < (p.n || 2); i++){
    const sg = i % 2 ? -1 : 1; let z = p.z + Math.floor(i / 2) * 1.0, s = hs.sOf(z), y = hs.deckY(s), x = Math.min(0.7, hs.xAt(s, y) * 0.45);
    const room = zz => { const s0 = hs.sOf(zz), y0 = hs.deckY(s0); return Math.min(hs.xAt(hs.sOf(zz - 0.43), y0), hs.xAt(hs.sOf(zz + 0.43), y0), hs.xAt(s0, y0)) - 0.5; };   // the half-width left for the tub's centre
    for (let k = 0; k < 14 && x > room(z); k++){ x = Math.min(x, room(z)); if (x >= 0.36 || (p.n || 2) < 2) break; z -= Math.sign(z || 1) * 0.15; s = hs.sOf(z); y = hs.deckY(s); x = Math.min(0.7, hs.xAt(s, y) * 0.45); }
    x = Math.max(0.05, Math.min(x, room(z)));
    o.rbox(sg * x, y, z, 0.85, 0.55, 0.85, 0.06, p.col || VC.tub);
  }
}
function partPots(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s), xs = hs.xAt(s, y) * 0.5, rows = p.rows || 2, cols = p.cols || 3, lay = p.lay || 2;
  for (let l = 0; l < lay; l++) for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++){ const x = -xs + (2 * xs) * (k + 0.5) / cols, z = p.z + r * 0.75, yy = y + l * 0.42;
    o.box(x, yy, z, 0.68, 0.4, 0.68, p.col || [0.15, 0.25, 0.2, 0.15]); } }
function partRaft(o, p, base){ o.tube([[p.x - 0.45, base + 0.22, p.z], [p.x + 0.45, base + 0.22, p.z]], 0.22, VC.lifeRaft, 10); o.box(p.x, base, p.z, 0.9, 0.06, 0.5, VC.galv); }
function partFenders(o, hs, p){ for (const s of p.at || [0.25, 0.5, 0.75]) for (const sg of [1, -1]){ const y = hs.sh(s) - 0.25, x = sg * (hs.hbS(s) + 0.12), z = hs.zAt(s, 0.9); o.tube([[x, y - 0.45, z], [x, y, z]], 0.11, VC.blue, 8); } }
// an engine box (motorkasse) and thwarts in an open boat
function partEngineBox(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s); o.rbox(0, y, p.z, p.w || 0.8, p.h || 0.6, p.l || 1.0, 0.06, p.col || VC.teak); }
function partThwart(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s) + (p.h || 0.38), x = hs.xAt(s, y) - 0.04; o.box(0, y, p.z, 2 * x, 0.05, 0.28, p.col || VC.wood); }
// a tiller from the rudder head forward (open boats), jigging reels on the rails, and a hauling port in a shelter deck
function partTiller(o, hs, p){ const z0 = hs.zAt(0, 1) - 0.1, y = hs.sh(0.03) + 0.05; o.tube([[0, y - 0.3, z0], [0, y, z0 - 0.15], [0, y + 0.12, z0 - 1.1]], 0.035, VC.wood, 6); }
function partJukse(o, hs, p){ for (const z of p.at) for (const sg of p.sides || [1, -1]){ const s = hs.sOf(z), x = sg * (hs.hbS(s) - 0.12), y = hs.sh(s);
  o.box(x, y, z, 0.24, 0.32, 0.32, VC.yellow); o.tube([[x - sg * 0.04, y + 0.2, z - 0.2], [x - sg * 0.04, y + 0.2, z + 0.2]], 0.11, VC.dark, 10); o.tube([[x, y + 0.3, z], [x + sg * 0.75, y + 0.75, z]], 0.018, VC.dark, 4); } }
function partPort(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s) + 0.15, x = hs.xAt(s, y + p.h / 2) + 0.03; o.quad([x, y, p.z - p.l / 2], [x, y, p.z + p.l / 2], [x, y + p.h, p.z + p.l / 2], [x, y + p.h, p.z - p.l / 2], VC.black); }
// a drum across the deck (net drum, trawl winch), with flanges
function partDrum(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s) + p.r + 0.35, x = hs.xAt(s, y) * (p.wf || 0.55); o.tube([[-x, y, p.z], [x, y, p.z]], p.r, p.col || [0.12, 0.2, 0.3, 0.2], 16);
  for (const sg of [1, -1]){ o.disc([sg * x, y, p.z], [sg, 0, 0], p.r * 1.3, p.col2 || VC.yellow, 16); o.box(sg * x, y - p.r - 0.35, p.z, 0.3, p.r + 0.35, p.r * 1.6, VC.galv); } }
// a shelter deck flush with the hull sides: the bulwarks go up to the roof, which runs at the height of the sheer from zf to za
function partShelter(o, hs, p){ const N = 16, G = []; for (let i = 0; i <= N; i++){ const z = p.zf + (p.za - p.zf) * i / N, s = hs.sOf(z), y = hs.sh(s) + 0.02, x = hs.hbS(s) - 0.02; G.push([[-x, y, z], [0, y + 0.06, z], [x, y, z]]); }
  o.grid(G.map(r => r.slice().reverse()), () => p.col || VC.deck);
  for (const z of [p.zf, p.za]){ const s = hs.sOf(z), y0 = hs.deckY(s), y1 = hs.sh(s), x = hs.xAt(s, y0) - 0.04, xt = hs.hbS(s) - 0.06; if (z === p.za) o.quad([-x, y0, z], [x, y0, z], [xt, y1, z], [-xt, y1, z], VC.inner); }
  return hs.sh(hs.sOf((p.zf + p.za) / 2)) + 0.08; }
// a superstructure deck with windows (ocean vessels and the bigger coastal boats)
function partBlock(o, gb, p, y0, hs){ const w = hs ? Math.min(p.w, 2 * (Math.min(hs.xAt(hs.sOf(p.zf), y0), hs.xAt(hs.sOf(p.za), y0)) - 0.1)) : p.w; p = Object.assign({}, p, {w}); const hw = p.w / 2, A0 = [-hw, y0, p.zf], B0 = [hw, y0, p.zf], C0 = [hw, y0, p.za], D0 = [-hw, y0, p.za], y1 = y0 + p.h, up = q => [q[0], y1, q[2]], c = p.col || VC.white, fc = p.frame || VC.dark;
  const nw = p.nwin || 0, ns = p.nside || 0, sill = p.h * 0.45, top = p.h - 0.25;
  wallWin(o, gb, A0, B0, up(A0), up(B0), sill, top, nw, c, fc); wallWin(o, gb, B0, C0, up(B0), up(C0), sill, top, ns, c, fc);
  wallWin(o, gb, C0, D0, up(C0), up(D0), sill, top, 0, c, fc); wallWin(o, gb, D0, A0, up(D0), up(A0), sill, top, ns, c, fc);
  o.box(0, y1, (p.zf + p.za) / 2, p.w + 0.2, 0.1, p.za - p.zf + 0.2, p.roof || c); return y1 + 0.1; }
function partFunnel(o, p, base){ o.rbox(p.x || 0, base, p.z, p.w || 1.2, p.h || 2.5, p.l || 1.8, 0.25, p.col || VC.navy, 0.15); o.box(p.x || 0, base + (p.h || 2.5) - 0.05, p.z, (p.w || 1.2) * 0.85, 0.12, (p.l || 1.8) * 0.85, VC.black); }
function partGantry(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s), x = hs.xAt(s, y) - 0.3, h = p.h || 6, c = p.col || VC.yellow;
  for (const sg of [1, -1]) o.box(sg * x, y, p.z, 0.45, h, 0.45, c); o.box(0, y + h - 0.5, p.z, 2 * x + 0.45, 0.5, 0.5, c);
  for (const sg of [1, -1]) o.disc([sg * x * 0.6, y + h - 0.7, p.z + 0.26], [0, 0, 1], 0.35, VC.dark, 12); }
function partRamp(o, hs, p){ const z0 = hs.zAt(0, 1), y0 = 0.15, z1 = z0 - p.l, y1 = hs.deckY(hs.sOf(z1)); o.quad([-p.w / 2, y0, z0], [p.w / 2, y0, z0], [p.w / 2, y1, z1], [-p.w / 2, y1, z1], VC.dark); }
function partDoors(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s); for (const sg of [1, -1]){ const x = sg * (hs.hbS(s) + 0.05); o.box(x, y - 0.4, p.z, 0.2, 2.2, 3.2, VC.orange); } }
function partCrane(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s), x = p.x || 0, h = p.h || 3; o.tube([[x, y, p.z], [x, y + h, p.z]], 0.25, p.col || VC.yellow, 10); o.tube([[x, y + h, p.z], [x + (p.reach || 4) * 0.7, y + h + (p.reach || 4) * 0.6, p.z + (p.dz || 0)]], 0.16, p.col || VC.yellow, 8); }
function partBlockP(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s); o.tube([[0, y, p.z], [0, y + p.h, p.z - p.l]], 0.14, VC.yellow, 8); o.tube([[-0.5, y + p.h, p.z - p.l], [0.5, y + p.h, p.z - p.l]], 0.45, VC.dark, 14); }
function partNetBin(o, hs, p){ const s = hs.sOf(p.z), y = hs.deckY(s), x = hs.xAt(s, y) - 0.4; o.box(0, y, p.z, 2 * x, p.h || 1.6, p.l || 6, [0.22, 0.24, 0.26, 0.15]); o.box(0, y + (p.h || 1.6), p.z, 2 * x - 0.4, 0.4, (p.l || 6) - 0.4, [0.1, 0.2, 0.35, 0.1]); }

// ---------- one spec per type: the hull and the fittings. The skiff is hand-built in view3d.js ----------
const SPEC3D = {
  skiff:{hand:true, hull:{form:'chine', F:0.92, fr:0.22, ar:0.02, rake:0.55, srake:0, tw:0.86, smax:0.55, entry:1.8, run:1.2, Tc:0.42, dr:16, drF:40, flare:0.1, trise:0.9, soleY:0.2, NS:30,
      col:{hull:VC.cream, bottom:VC.navy, boot:VC.navy, deck:VC.inner}}, open:true, parts:[['block', {zf:-0.1, za:0.55, w:0.8, h:0.85, col:VC.white}]], work:{z:1.6}, crew:[]},
  snekke:{hull:{form:'round', F:0.72, fr:0.34, ar:0.24, rake:0.45, srake:0.4, tw:0, smax:0.5, entry:2.0, run:1.8, Tc:0.62, n:2.0, flare:0.06, soleY:0.32, bulH:0, NS:36,
      col:{hull:VC.cream, stripe:VC.green, bottom:VC.afRed, boot:VC.green, deck:VC.wood, inner:VC.cream, rail:VC.teak}, stripeW:0.12, railR:0.05},
    open:true, parts:[['house', {zf:-1.15, za:0.55, w:1.55, h:1.85, rake:0.25, sill:0.82, nwin:2, nside:1, col:VC.white, roof:VC.green, deckY:0.32}], ['mast', {z:0.3, h:1.4, radar:'dome', on:'house'}],
      ['engine', {z:1.3, w:0.7, l:0.9, h:0.5}], ['tubs', {z:2.4, n:2}], ['fenders', {at:[0.35, 0.6]}]],
    work:{z:2.3}, crew:[[0.55, 2.2, -1.7], [-0.55, 2.8, 1.6]]},
  // the 31 ft fibreglass sjark (tools/boats/plast31.py is the detailed model): the kit stands in for the NPC boats of 8–9.99 m and at a distance
  plastsjark:{hull:{form:'round', F:0.9, fr:0.5, ar:0.2, rake:0.8, srake:0.25, tw:0.6, smax:0.48, entry:2.0, run:2.0, Tc:0.95, n:2.3, flare:0.07, trise:0.15, bulH:0.5, NS:36,
      col:{hull:VC.white, stripe:VC.navy, bottom:VC.afRed, boot:VC.black, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.14},
    parts:[['house', {zf:0.98, za:3.78, w:2.5, h:1.95, rake:-0.12, sill:0.95, nwin:3, nside:2, col:VC.cream, roof:VC.white}], ['mast', {z:3.2, h:2.6, radar:'dome', on:'house'}],
      ['exhaust', {x:0.55, z:3.5, h:1.5}], ['raft', {x:0.7, z:2.0, on:'house'}], ['hauler', {z:-1.22, kind:'line'}],
      ['rails', {s0:0.86, s1:0.99, h:0.55}], ['tubs', {z:-0.4, n:1}], ['fenders', {at:[0.3, 0.55, 0.78]}]]},
  sjark:{hull:{form:'round', F:0.95, fr:0.55, ar:0.22, rake:0.95, srake:0.3, tw:0.68, smax:0.46, entry:2.2, run:2.2, Tc:1.0, n:2.4, flare:0.08, trise:0.2, bulH:0.55, NS:40,
      col:{hull:VC.white, stripe:VC.red, bottom:VC.afRed, boot:VC.black, deck:VC.deck, inner:VC.inner, rail:VC.red}, stripeW:0.16},
    parts:[['house', {zf:1.15, za:3.75, w:2.3, h:1.95, rake:-0.18, sill:1.0, nwin:3, nside:2, col:VC.white, roof:VC.red}], ['mast', {z:3.1, h:2.4, radar:'open', radarL:1.4, on:'house'}],
      ['exhaust', {x:0.75, z:3.6, h:2.5}], ['raft', {x:-0.55, z:2.6, on:'house'}], ['hauler', {z:-0.3, kind:'line'}], ['gallows', {z:4.75, h:2.4}],
      ['rails', {s0:0.84, s1:0.99, h:0.6}], ['tubs', {z:-1.4, n:2}], ['fenders', {at:[0.3, 0.55, 0.75]}]],
    work:{z:-0.9}, crew:[[0.7, -0.6, -1.5], [-0.7, -1.4, 1.6], [0, 0.2, 3.14]]},
  trebat:{hull:{form:'round', F:0.6, fr:0.32, ar:0.26, rake:0.3, srake:0.32, tw:0, smax:0.5, entry:1.9, run:1.9, Tc:0.52, n:1.8, flare:0.08, soleY:0.2, NS:34,
      col:{hull:[0.9, 0.91, 0.9, 0.45], stripe:VC.red, bottom:VC.afBlack, boot:VC.black, deck:VC.wood, inner:VC.wood, rail:VC.teak}, stripeW:0.09, railR:0.05},
    open:true, parts:[['engine', {z:0.35, w:0.62, l:0.85, h:0.55}], ['thwart', {z:-1.5}], ['thwart', {z:1.45, h:0.3}], ['tiller', {}], ['tubs', {z:-0.6, n:1, col:VC.tub}]],
    work:{z:-0.6}, crew:[[0.35, -1.2, 1.5]]},
  hurtigsjark:{hull:{form:'chine', F:1.1, fr:0.42, ar:0.08, rake:0.8, srake:-0.1, tw:0.92, smax:0.56, entry:1.9, run:1.4, Tc:0.8, dr:15, drF:40, flare:0.1, flareFwd:0.12, trise:0.85, bulH:0.55, NS:40,
      col:{hull:VC.white, stripe:VC.blue, bottom:VC.afRed, boot:VC.blue, deck:VC.deck, inner:VC.inner, rail:VC.blue}, stripeW:0.16},
    parts:[['house', {zf:-2.4, za:0.6, w:3.0, h:2.0, rake:0.4, sill:1.0, nwin:3, nside:2, col:VC.white, roof:VC.white, frame:VC.black}], ['mast', {z:0.1, h:1.7, radar:'open', radarL:1.5, on:'house'}],
      ['raft', {x:-0.8, z:-0.5, on:'house'}], ['hauler', {z:1.4, kind:'line'}], ['gallows', {z:5.1, h:2.4, col:VC.white}], ['rails', {s0:0.82, s1:0.99, h:0.7}], ['tubs', {z:2.6, n:2}], ['fenders', {at:[0.3, 0.5, 0.7]}]],
    work:{z:2.8}, crew:[[0.8, 2.2, -1.6], [-0.8, 3.4, 1.6], [0.2, 4.2, 3.14]]},
  // three boats made for certain species (steg 272, 22.12.2026; tools/boats/teinekat.py, juksebat.py, garnsjark.py are the detailed models).
  // npc:false: npcKit does not give them to the local fleet, whose boats are the common ones
  // (and the ocean fleet from 24.12.2026: npcKit never picks one, so the big models are fetched when one of them is your own or in sight)
  teinekat:{npc:false, hull:{form:'chine', F:1.05, fr:0.4, ar:0, rake:0.5, srake:0, tw:0.97, smax:0.6, entry:2.4, run:1.2, Tc:0.45, dr:10, drF:30, flare:0.03, flareFwd:0.05, trise:0.6, bulH:0.5, NS:36,
      col:{hull:[0.22, 0.3, 0.37, 0.6], stripe:VC.white, bottom:VC.afBlack, boot:VC.black, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.29, noRudder:true},
    parts:[['house', {zf:-2.95, za:-0.85, w:2.12, h:2.0, rake:0.4, sill:1.0, nwin:3, nside:2, col:VC.white, roof:VC.white, frame:VC.black}], ['mast', {z:-1.26, h:1.6, radar:'dome', on:'house'}],
      ['hauler', {z:-0.02, kind:'line'}], ['rails', {s0:0.8, s1:0.99, h:0.42}], ['tubs', {z:1.0, n:2}]],
    work:{z:1.6}, crew:[[1.08, 0.05, -1.6]]},
  juksebat:{npc:false, hull:{form:'chine', F:0.92, fr:0.54, ar:0, rake:0.7, srake:0, tw:0.94, smax:0.55, entry:1.8, run:1.4, Tc:0.6, dr:17, drF:42, flare:0.1, flareFwd:0.14, trise:0.85, bulH:0.55, NS:38,
      col:{hull:[0.045, 0.30, 0.20, 0.75], stripe:[0.66, 0.80, 0.16, 0.6], bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.12},
    parts:[['house', {zf:-2.82, za:-0.06, w:1.96, h:2.0, rake:0.62, sill:1.1, nwin:3, nside:2, col:VC.white, roof:VC.white, frame:VC.black}], ['mast', {z:0.3, h:1.9, radar:'dome', on:'house'}],
      ['hauler', {z:0.66, kind:'line'}], ['rails', {s0:0.5, s1:0.99, h:0.5}], ['tubs', {z:2.0, n:1}]],
    work:{z:2.4}, crew:[[0.92, 0.7, -1.6], [0.72, 3.3, -1.6]]},
  garnsjark:{npc:false, hull:{form:'round', F:0.98, fr:0.9, ar:0.6, rake:0.85, srake:0, tw:0.72, smax:0.48, entry:2.0, run:2.0, Tc:1.0, n:2.2, flare:0.08, trise:0.2, bulH:0.6, NS:38,
      col:{hull:[0.80, 0.25, 0.05, 0.55], stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:[0.40, 0.47, 0.44, 0.2], inner:VC.cream, rail:VC.teak}, stripeW:0.36},
    parts:[['house', {zf:-2.06, za:-0.12, w:2.2, h:2.0, rake:0.2, sill:1.0, nwin:3, nside:2, col:VC.white, roof:VC.white}], ['mast', {z:-0.32, h:2.4, radar:'dome', on:'house'}],
      ['exhaust', {x:-0.74, z:-0.62, h:0.8}], ['hauler', {z:0.5, kind:'line'}], ['rails', {s0:0.02, s1:0.2, h:0.4}], ['tubs', {z:1.6, n:1}]],
    work:{z:2.4}, crew:[[1.2, 0.55, -1.6], [0.86, 2.49, -1.6]]},
  sjarkny:{hull:{form:'chine', F:1.2, fr:0.45, ar:0.08, rake:0.85, srake:-0.12, tw:0.94, smax:0.56, entry:1.9, run:1.4, Tc:0.85, dr:15, drF:40, flare:0.1, flareFwd:0.12, trise:0.85, bulH:0.6, NS:40,
      col:{hull:VC.navy, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.1, noRudder:false},
    parts:[['house', {zf:-2.7, za:0.5, w:3.3, h:2.1, rake:0.45, sill:1.0, nwin:3, nside:2, col:VC.white, roof:VC.white, frame:VC.black}], ['mast', {z:0.0, h:1.8, radar:'open', radarL:1.8, on:'house'}],
      ['raft', {x:-0.9, z:-0.6, on:'house'}], ['hauler', {z:1.4, kind:'line'}], ['gallows', {z:5.15, h:2.6, col:VC.white}], ['rails', {s0:0.82, s1:0.99, h:0.7}], ['tubs', {z:2.6, n:4}], ['fenders', {at:[0.3, 0.5, 0.7]}]],
    work:{z:2.9}, crew:[[0.9, 2.2, -1.6], [-0.9, 3.4, 1.6], [0.2, 4.2, 3.14]]},
  breisjark:{hull:{form:'round', F:1.3, fr:0.6, ar:0.18, rake:0.7, srake:0, tw:0.9, smax:0.5, entry:2.0, run:1.2, Tc:1.65, n:3.0, flare:0.06, trise:0.35, bulH:0.9, NS:40,
      col:{hull:VC.red, stripe:VC.white, bottom:VC.afBlack, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.12},
    parts:[['house', {zf:-3.9, za:-0.7, w:4.6, h:2.3, rake:-0.25, sill:1.1, nwin:4, nside:2, col:VC.white, roof:VC.white, frame:VC.black}], ['mast', {z:-1.3, h:2.6, radar:'open', radarL:2.0, on:'house'}],
      ['exhaust', {x:1.6, z:-0.9, h:2.8}], ['raft', {x:-1.3, z:-1.6, on:'house'}], ['hauler', {z:0.6, kind:'garn'}], ['davit', {z:2.2}], ['gallows', {z:5.15, h:2.8, col:VC.yellow}],
      ['rails', {s0:0.86, s1:0.99, h:0.5}], ['tubs', {z:2.0, n:4}], ['fenders', {at:[0.3, 0.55, 0.75]}]],
    work:{z:2.6}, crew:[[1.4, 1.6, -1.6], [-1.4, 2.6, 1.6], [0.4, 3.6, 3.14], [-0.6, 1.2, 0]]},
  kyst15:{hull:{form:'round', F:3.1, fr:0.55, ar:0.1, rake:1.5, srake:0, tw:0.86, smax:0.48, entry:2.2, run:1.5, Tc:2.15, n:2.8, flare:0.05, flareFwd:0.05, trise:0.3, bulH:2.15, NS:44, bandY:1.25,
      col:{hull:VC.white, lower:VC.blue, stripe:VC.blue, bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.blue}, stripeW:0.12},
    parts:[['shelter', {zf:-6.2, za:4.6}], ['port', {z:-3.4, l:1.6, h:1.5}],
      ['house', {zf:-4.6, za:-1.4, w:4.4, h:2.2, rake:-0.3, sill:1.05, nwin:4, nside:2, on:'block', col:VC.white, roof:VC.white, frame:VC.black}],
      ['mast', {z:-2.1, h:3.0, radar:'open', radarL:2.4, on:'house'}], ['exhaust', {x:1.5, z:0.1, h:2.0, on:'block'}], ['raft', {x:-1.8, z:0.6, on:'block'}], ['raft', {x:1.8, z:2.0, on:'block'}],
      ['crane', {z:3.6, x:-1.7, h:1.4, reach:3.2, on:'block'}], ['rails', {s0:0.0, s1:0.12, h:0.6}], ['tubs', {z:6.0, n:2}], ['fenders', {at:[0.3, 0.55, 0.75]}]],
    work:{z:6.0}, crew:[[1.6, 5.8, -1.6], [-1.6, 6.4, 1.6], [0.6, 6.7, 3.14], [-0.6, 5.6, 0], [2.2, -3.4, -1.57]]},
  // the small Danish seiner (steg 285b, 23.12.2026; tools/boats/snurrevad11.py is the detailed model)
  snurrevad11:{npc:false, hull:{form:'round', F:1.2, fr:0.95, ar:0, rake:0.9, srake:0, tw:0.74, smax:0.44, entry:2.3, run:1.8, Tc:1.15, n:2.6, flare:0.09, flareFwd:0.1, trise:0.3, bulH:0.67, NS:44, bandY:0.72,
      col:{hull:VC.white, lower:VC.blue, stripe:VC.blue, bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.1},
    parts:[['house', {zf:-3.2, za:-0.65, w:2.6, h:2.0, rake:-0.25, sill:0.98, nwin:3, nside:2, col:VC.white, roof:VC.blue, frame:VC.black}], ['mast', {z:-1.1, h:3.0, radar:'open', radarL:1.2, on:'house'}],
      ['exhaust', {x:-1.0, z:-1.2, h:3.6}], ['raft', {x:0, z:-2.0, on:'house'}], ['drum', {z:3.4, r:0.575}], ['gallows', {z:4.23, h:2.2, col:VC.white}], ['rails', {s0:0.62, s1:0.99, h:0.6}], ['fenders', {at:[0.3, 0.55, 0.75]}]],
    work:{z:1.0}, crew:[[0.15, 2.05, 1.57], [0.9, 1.05, 1.57], [1.04, -0.02, 1.57], [-0.6, 4.26, 3.14]]},
  // the Danish seiner (steg 285a, 23.12.2026; tools/boats/snurrevad15.py is the detailed model)
  snurrevad15:{npc:false, hull:{form:'round', F:1.9, fr:2.05, ar:0, rake:1.4, srake:0, tw:0.74, smax:0.44, entry:2.3, run:1.8, Tc:2.35, n:2.6, flare:0.09, flareFwd:0.1, trise:0.3, bulH:1.05, NS:44, bandY:1.2,
      col:{hull:VC.white, lower:VC.navy, stripe:VC.navy, bottom:VC.afRed, boot:VC.white, deck:VC.deckRed, inner:VC.inner, rail:VC.white}, stripeW:0.12},
    parts:[['house', {zf:-4.5, za:-0.7, w:3.7, h:2.4, rake:-0.3, sill:1.1, nwin:4, nside:2, deckY:3.1, col:VC.white, roof:VC.white, frame:VC.black}], ['mast', {z:-2.0, h:3.0, radar:'dome', on:'house'}], ['mast', {z:-5.2, h:3.2, r:0.09, span:0.9}],
      ['exhaust', {x:1.44, z:-0.6, h:5.2}], ['raft', {x:-0.9, z:-1.5, on:'house'}], ['drum', {z:5.95, r:0.9}], ['gallows', {z:6.95, h:3.8, col:VC.white}], ['rails', {s0:0.86, s1:0.99, h:0.6}], ['tubs', {z:3.4, n:2}], ['fenders', {at:[0.3, 0.55, 0.75]}]],
    work:{z:3.2}, crew:[[1.36, 2.82, 1.57], [1.92, 1.31, 1.57], [-2.1, 5.52, 3.14], [-0.35, 4.1, 1.57]]},
  kyst21:{hull:{form:'round', F:1.25, fr:1.6, ar:0.55, rake:2.2, srake:1.6, tw:0, smax:0.45, entry:2.3, run:1.6, Tc:2.5, n:2.4, flare:0.1, bulH:0.95, NS:48,
      col:{hull:VC.teal, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deckRed, inner:VC.inner, rail:VC.white}, stripeW:0.16},
    parts:[['block', {zf:2.0, za:7.0, w:5.6, h:2.0, nwin:0, nside:4, col:VC.white, roof:VC.deck}],
      ['house', {zf:2.4, za:5.6, w:4.4, h:2.2, rake:-0.25, sill:1.05, nwin:4, nside:2, on:'block', col:VC.white, roof:VC.white, frame:VC.black}],
      ['mast', {z:4.6, h:3.0, radar:'open', radarL:2.2, on:'house'}], ['mast', {z:-6.0, h:6.5, r:0.12, span:1.2}], ['funnel', {z:6.5, w:0.7, l:0.95, h:1.7, col:VC.black, on:'block'}],
      ['raft', {x:-1.8, z:6.4, on:'block'}], ['hauler', {z:0.5, kind:'garn'}], ['gallows', {z:8.6, h:3.4, col:VC.yellow}], ['tubs', {z:-2.0, n:4}], ['fenders', {at:[0.3, 0.55, 0.72]}]],
    work:{z:-1.8}, crew:[[1.8, -1.2, -1.6], [-1.8, -2.6, 1.6], [0.6, -3.6, 3.14], [-0.6, -0.4, 0], [2.4, 0.5, -1.57]]},
  // the ocean fleet: high bow, bulb, superstructure decks forward and working deck aft
  snokrabbe:{npc:false, hull:{form:'round', F:3.3, fr:2.2, ar:0.4, rake:3.4, srake:0, tw:0.84, smax:0.45, entry:2.4, run:1.4, Tc:5.6, n:3.2, flare:0.05, flareFwd:0.06, bulb:1.6, bulH:1.2, trise:0.4, NS:52, railR:0.08,
      col:{hull:VC.blue, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deckRed, inner:VC.inner, rail:VC.white}, stripeW:0.35},
    parts:[['block', {zf:-19, za:-8, w:9.6, h:2.6, nwin:3, nside:5, col:VC.white, roof:VC.deck}], ['house', {zf:-17.6, za:-11, w:8.2, h:2.6, rake:-0.35, sill:1.15, nwin:6, nside:3, on:'block', col:VC.white, roof:VC.white, frame:VC.black, aftWin:true}],
      ['mast', {z:-12, h:5, radar:'open', radarL:3.2, r:0.12, span:1.6, on:'house'}], ['funnel', {z:-8.8, w:1.6, l:2.2, h:3.4, col:VC.blue, on:'block'}], ['raft', {x:-3.6, z:-9.5, on:'block'}], ['raft', {x:3.6, z:-9.5, on:'block'}],
      ['crane', {z:-4, x:2.5, h:4, reach:9, dz:4}], ['pots', {z:2, rows:4, cols:5, lay:3, col:[0.15, 0.25, 0.32, 0.15]}], ['pots', {z:9, rows:4, cols:5, lay:3, col:[0.15, 0.25, 0.32, 0.15]}], ['port', {z:-3, l:2.4, h:1.6}], ['rails', {s0:0, s1:0.08, h:1}]],
    work:{z:6}, crew:[[3, 5, -1.6], [-3, 7, 1.6], [1, 12, 3.14], [-1, 3, 0]]},
  autoliner:{npc:false, hull:{form:'round', F:3.1, fr:2.0, ar:0.3, rake:3.2, srake:0, tw:0.86, smax:0.45, entry:2.4, run:1.3, Tc:5.6, n:3.0, flare:0.05, flareFwd:0.06, bulb:1.5, bulH:1.2, trise:0.4, NS:52, railR:0.08,
      col:{hull:VC.blue, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.3},
    parts:[['shelter', {zf:-19, za:17}], ['port', {z:-12, l:2.2, h:1.7}], ['block', {zf:-17, za:-8, w:9, h:2.5, nwin:3, nside:4, on:'block', col:VC.white, roof:VC.deck}],
      ['house', {zf:-16, za:-10.5, w:7.6, h:2.5, rake:-0.35, sill:1.1, nwin:6, nside:3, on:'block', col:VC.white, roof:VC.white, frame:VC.black, aftWin:true}], ['mast', {z:-11.5, h:5, radar:'open', radarL:3, r:0.12, span:1.5, on:'house'}],
      ['funnel', {z:-7, w:1.4, l:2.0, h:3.2, col:VC.blue, on:'block'}], ['raft', {x:-3.4, z:-6, on:'block'}], ['raft', {x:3.4, z:-6, on:'block'}], ['crane', {z:4, x:-2.8, h:2, reach:6, on:'block'}], ['rails', {s0:0, s1:0.06, h:1}]],
    work:{z:19}, crew:[[3, 19.5, -1.6], [-3, 20.5, 1.6], [3.6, -12, -1.57]]},
  bunntral:{npc:false, hull:{form:'round', F:3.6, fr:2.4, ar:0.7, rake:4, srake:0, tw:0.9, smax:0.45, entry:2.5, run:1.2, Tc:6.2, n:3.4, flare:0.05, flareFwd:0.06, bulb:2.0, bulH:1.3, trise:0.45, NS:56, railR:0.09,
      col:{hull:VC.navy, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deckRed, inner:VC.inner, rail:VC.white}, stripeW:0.4},
    parts:[['shelter', {zf:-27, za:8}], ['block', {zf:-25, za:-12, w:12.4, h:2.7, nwin:3, nside:6, on:'block', col:VC.white, roof:VC.deck}],
      ['house', {zf:-23.5, za:-15.5, w:10.4, h:2.8, rake:-0.4, sill:1.15, nwin:7, nside:3, on:'block', col:VC.white, roof:VC.white, frame:VC.black, aftWin:true}], ['mast', {z:-17, h:6, radar:'open', radarL:3.6, r:0.14, span:2, on:'house'}],
      ['funnel', {z:-10.5, w:2.2, l:3.2, h:4.2, col:VC.navy, on:'block'}], ['raft', {x:-5, z:-12, on:'block'}], ['raft', {x:5, z:-12, on:'block'}], ['drum', {z:14, r:1.1, wf:0.5}], ['drum', {z:19, r:0.9, wf:0.5, col:VC.dark}],
      ['ramp', {l:9, w:4.4}], ['gantry', {z:27, h:8, col:VC.yellow}], ['doors', {z:25.5}], ['crane', {z:9, x:4.5, h:3, reach:8}], ['rails', {s0:0.8, s1:0.97, h:1}]],
    work:{z:16}, crew:[[4, 15, -1.6], [-4, 17, 1.6], [2, 22, 3.14], [-2, 12, 0]]},
  pelagisk:{npc:false, hull:{form:'round', F:4.0, fr:2.6, ar:0.5, rake:4.5, srake:0, tw:0.9, smax:0.45, entry:2.6, run:1.2, Tc:7.2, n:3.4, flare:0.05, flareFwd:0.06, bulb:2.4, bulH:1.3, trise:0.45, NS:58, railR:0.1,
      col:{hull:VC.green, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.45},
    parts:[['block', {zf:-34, za:-17, w:14, h:2.8, nwin:4, nside:6, col:VC.white, roof:VC.deck}], ['house', {zf:-32, za:-21, w:12, h:2.8, rake:-0.4, sill:1.15, nwin:7, nside:4, on:'block', col:VC.white, roof:VC.white, frame:VC.black, aftWin:true}],
      ['mast', {z:-22.5, h:6.5, radar:'open', radarL:4, r:0.15, span:2.2, on:'house'}], ['funnel', {z:-15.5, w:2.4, l:3.4, h:4.6, col:VC.green, on:'block'}], ['raft', {x:-5.6, z:-18, on:'block'}], ['raft', {x:5.6, z:-18, on:'block'}],
      ['pblock', {z:6, h:9, l:4}], ['netbin', {z:24, l:18, h:2.2}], ['drum', {z:12, r:1.3, wf:0.5}], ['gantry', {z:35, h:9, col:VC.yellow}], ['crane', {z:-6, x:5, h:3, reach:9}], ['rails', {s0:0.84, s1:0.97, h:1}]],
    work:{z:12}, crew:[[4.5, 10, -1.6], [-4.5, 14, 1.6], [2, 18, 3.14]]},
  // the pilot boat (tools/boats/ringnot38.py): the detailed GLB is what the game draws; this is the parametric stand-in should the GLB be missing
  ringnot38:{npc:false, hull:{form:'round', F:3.9, fr:2.4, ar:0.5, rake:3.8, srake:0, tw:0.9, smax:0.45, entry:2.6, run:1.2, Tc:3.85, n:3.4, flare:0.05, flareFwd:0.06, bulb:1.9, bulH:1.0, trise:0.4, NS:52, railR:0.08,
      col:{hull:VC.blue, stripe:VC.white, bottom:VC.afRed, boot:VC.white, deck:VC.deck, inner:VC.inner, rail:VC.white}, stripeW:0.33},
    parts:[['block', {zf:-9, za:-0.5, w:8.4, h:2.0, nwin:4, nside:4, col:VC.white, roof:VC.deck}], ['house', {zf:-7.5, za:-1.5, w:7.8, h:2.1, rake:-0.3, sill:0.9, nwin:8, nside:4, on:'block', col:VC.white, roof:VC.white, frame:VC.black, aftWin:true}],
      ['mast', {z:-5.5, h:5.5, radar:'open', radarL:4.4, r:0.12, span:1.8, on:'house'}], ['funnel', {z:14, w:1.5, l:2.9, h:2.3, col:VC.blue, on:'block'}], ['raft', {x:3.5, z:9.5, on:'block'}],
      ['pblock', {z:9, h:8, l:3}], ['netbin', {z:16, l:6, h:2.9}], ['crane', {z:-7.5, x:-1.8, h:2, reach:7}], ['rails', {s0:0.84, s1:0.97, h:1}]],
    work:{z:-4}, crew:[[-3.5, -4, 1.57], [-2, -2.5, 0], [-1.5, -5.5, 3.14], [0.2, 9.5, 3.14]], open:true}
};
// ---------- detailed models from GLB files (tools/boats, built in Blender from the yards' drawings) ----------
// The GLB holds the near model (lod0), the glass and the simple model for the fleet at a distance (lod1), in the game's frame,
// positions as 16-bit integers scaled by the node, normals and colours as bytes (KHR_mesh_quantization); colour alpha is gloss,
// _PAINT carries the paint zone (1 = hull, 2 = the stripe, 3 = the superstructure, 4 = the decks) and the baked occlusion, so a livery can repaint the hull. The scene's extras hold the
// places the 3D view needs (helm, eye, crew, lights, hauler, flag). Read the first time a type is shown.
// The data sits in non-running <script id="glb-TYPE"> and <script id="pic-TYPE"> elements in the page (src/index.html), so the big
// strings never pass through the script parser and the clock's first ticks are not held up by them.
// (the bytes from bootData's DATAB first, 04.11.2026; base64 in the element in a one-file build and for the pictures)
const glbBytes = b64 => { if (typeof b64 !== 'string') return b64; const bin = atob(b64), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); return u8; };
const GLBM = {}, glbData = (k, type) => { const id = k + '-' + type; if (typeof DATAB !== 'undefined' && DATAB.has(id)){ const u = DATAB.get(id); return u.length > 100 ? u : null; }
  const el = typeof document !== 'undefined' && document.getElementById(id), s = el ? el.textContent.trim() : ''; return s.length > 100 ? s : null; };
// (only a yes is kept: the models are fetched at boot (ui/11-boot.js bootData), and a no asked before they came in was kept for good, so
// the player's own skiff was drawn with the old hand-made kit and never with its Blender model, 31.10.2026)
const GLBHAS = {}; function glbHas(type){ if (!GLBHAS[type]) GLBHAS[type] = !!glbData('glb', type); return GLBHAS[type]; }
// a part held weakly by glbParse (its own class, so a part can never be taken for one)
class PartRef { constructor(v){ this.r = new WeakRef(v); } }
function glbParse(b64){
  const u8 = glbBytes(b64); let dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength); if (dv.getUint32(0, true) !== 0x46546C67) return null;
  const jl = dv.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(u8.subarray(20, 20 + jl))), bo = 20 + jl + 8;
  const NC = {SCALAR:1, VEC2:2, VEC3:3, VEC4:4}, SZ = {5120:1, 5121:1, 5122:2, 5123:2, 5125:4, 5126:4};
  // (only: the corners that are wanted, a part's list of them. A middle version is a list into the near model's corners, tools/boats/mellom.mjs)
  const acc = (i, only) => { const A = J.accessors[i], BV = J.bufferViews[A.bufferView], n = NC[A.type], ct = A.componentType, sz = SZ[ct], st = BV.byteStride || n * sz, off = bo + (BV.byteOffset || 0) + (A.byteOffset || 0), out = new Float32Array(A.count * n), nk = only ? only.length : A.count;
    for (let m = 0; m < nk; m++){ const k = only ? only[m] : m; for (let c = 0; c < n; c++){ const o = off + k * st + c * sz;
      let v = ct === 5120 ? dv.getInt8(o) : ct === 5121 ? dv.getUint8(o) : ct === 5122 ? dv.getInt16(o, true) : ct === 5123 ? dv.getUint16(o, true) : ct === 5125 ? dv.getUint32(o, true) : dv.getFloat32(o, true);
      if (A.normalized) v = ct === 5120 ? Math.max(v / 127, -1) : ct === 5121 ? v / 255 : ct === 5122 ? Math.max(v / 32767, -1) : ct === 5123 ? v / 65535 : v;
      out[k * n + c] = v; } }
    // (a list of corners told as how far each is under the next new one, in two bytes: tools/boats/mellom.mjs tight. A tenth of the list over the net)
    if (A.extras && A.extras.hi) for (let k = 0, hi = 0; k < out.length; k++){ const x = out[k] = hi - out[k]; if (x >= hi) hi = x + 1; }
    return out; };
  const read = nd => {
    const pr = J.meshes[nd.mesh].primitives[0]; if (pr.attributes.NORMAL == null) return bare(nd, acc(pr.attributes.POSITION), acc(pr.indices));
    const I = acc(pr.indices), some = I.length < J.accessors[pr.attributes.POSITION].count ? I : null, get = i => acc(i, some), P = get(pr.attributes.POSITION), N = get(pr.attributes.NORMAL), Cc = get(pr.attributes.COLOR_0), Q = pr.attributes._PAINT != null ? get(pr.attributes._PAINT) : null;
    const t = nd.translation || [0, 0, 0], s = nd.scale || [1, 1, 1], nI = I.length, o = {p:new Float32Array(nI * 3), n:new Float32Array(nI * 3), c:new Float32Array(nI * 4), zone:Q ? new Uint8Array(nI) : [], ao:Q ? new Float64Array(nI) : []};
    // (typed arrays, Ø3d 10.11.2026: 4 bytes a number for the positions, normals and colours, which go to the GPU as float32 anyway, a byte
    // for the paint zone, and the shade (ao) kept as a double so a repaint (col × ao) gives the GPU the same float32 as before; about half
    // of the plain arrays' 8 bytes a number. A reader that needs concat or push makes its own (f32cat); slice and subarray give typed
    // arrays; tests/unit/glbm.test.mjs builds every model both ways and compares them float32 for float32)
    for (let k = 0; k < nI; k++){ const i = I[k], k3 = k * 3, k4 = k * 4, i3 = i * 3, i4 = i * 4;
      o.p[k3] = P[i3] * s[0] + t[0]; o.p[k3 + 1] = P[i3 + 1] * s[1] + t[1]; o.p[k3 + 2] = P[i3 + 2] * s[2] + t[2];
      o.n[k3] = N[i3]; o.n[k3 + 1] = N[i3 + 1]; o.n[k3 + 2] = N[i3 + 2];
      o.c[k4] = Cc[i4]; o.c[k4 + 1] = Cc[i4 + 1]; o.c[k4 + 2] = Cc[i4 + 2]; o.c[k4 + 3] = Cc[i4 + 3];
      if (Q){ o.zone[k] = Q[i4]; o.ao[k] = Q[i4 + 1] / 255; } }
    // a skinned part (the new people, folk2.b64; FB6, 13.11.2026): the four bones of each corner and their weights as bytes (255 = all),
    // the positions in the rest pose (float32 in the file, no scale on the node). A part that is a piece of another's vertices (its
    // own range of the same indices) comes out as its own corners here, as every part does.
    const aj = pr.attributes.JOINTS_0, aw = pr.attributes.WEIGHTS_0;
    if (aj != null && aw != null){ const Jn = acc(aj), W = acc(aw); o.j = new Uint8Array(nI * 4); o.w = new Uint8Array(nI * 4); o.skin = nd.skin == null ? 0 : nd.skin;
      for (let k = 0; k < nI; k++){ const i4 = I[k] * 4, k4 = k * 4; for (let c = 0; c < 4; c++){ o.j[k4 + c] = Jn[i4 + c]; o.w[k4 + c] = Math.round(W[i4 + c] * 255); } } }
    return o;
  };
  // a part that is only a shape (walk, tools/boats/mellom.mjs): its places, and the way each triangle faces
  const bare = (nd, P, I) => { const t = nd.translation || [0, 0, 0], s = nd.scale || [1, 1, 1], nI = I.length, p = new Float32Array(nI * 3), n = new Float32Array(nI * 3);
    for (let k = 0; k < nI; k++) for (let c = 0; c < 3; c++) p[k * 3 + c] = P[I[k] * 3 + c] * s[c] + t[c];
    for (let o = 0; o < nI * 3; o += 9){ const ux = p[o + 3] - p[o], uy = p[o + 4] - p[o + 1], uz = p[o + 5] - p[o + 2], vx = p[o + 6] - p[o], vy = p[o + 7] - p[o + 1], vz = p[o + 8] - p[o + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1;
      for (let q = 0; q < 9; q += 3){ n[o + q] = x / l; n[o + q + 1] = y / l; n[o + q + 2] = z / l; } }
    return {p, n}; };
  // the skeletons of a file that has them (skins): the bones by name in the first skin's order, each bone's parent (an index, -1 at the
  // root) from the nodes' children, where each joint rests (the nodes' translations added up from the root: the file's nodes hold the
  // man's places, the woman's are in the extras' rest.f), each skin's inverse bind matrices (16 floats a bone, column by column), and
  // for a part that hangs on a bone, the bone's name (the hair, the beards and the hats on the head). Null for a file without skins.
  const skel = () => {
    if (!J.skins || !J.skins.length) return null;
    const par = new Map(); J.nodes.forEach((nd, i) => { for (const c of nd.children || []) par.set(c, i); });
    const jn = J.skins[0].joints, at = new Map(jn.map((ni, b) => [ni, b])), bones = jn.map(ni => J.nodes[ni].name), parent = jn.map(ni => par.has(ni) && at.has(par.get(ni)) ? at.get(par.get(ni)) : -1);
    const rest = jn.map(() => [0, 0, 0]); const place = b => { const t = J.nodes[jn[b]].translation || [0, 0, 0], p = parent[b] < 0 ? [0, 0, 0] : place(parent[b]); return [p[0] + t[0], p[1] + t[1], p[2] + t[2]]; };
    for (let b = 0; b < jn.length; b++) rest[b] = place(b);
    const on = {}; J.nodes.forEach((nd, i) => { if (nd.mesh != null && par.has(i) && at.has(par.get(i))) on[nd.name] = bones[at.get(par.get(i))]; });
    return {bones, parent, rest, on, skins:J.skins.map(sk => ({name:sk.name, ibm:sk.inverseBindMatrices != null ? accRaw(sk.inverseBindMatrices) : null}))};
  };
  const accRaw = i => { const A = J.accessors[i], BV = J.bufferViews[A.bufferView], off = bo + (BV.byteOffset || 0) + (A.byteOffset || 0), out = new Float32Array(A.count * 16); for (let k = 0; k < out.length; k++) out[k] = dv.getFloat32(off + k * 4, true); return out; };
  const sk = skel();
  // Each part is read out the first time it is asked for (05.11.2026, the lag on 04.11: the JS heap was 390 MB after the start against
  // 240 MB on 30.10 and grew towards 650-820 MB, when Android ended the page). A part read out was then plain arrays of 8 bytes a number, a
  // corner per triangle: a revised boat was 27-47 MB so, its near model (lod0) the most, 17-33 MB (typed arrays since Ø3d, about half). The fleet and the other players' boats
  // wear only the middle (lodm) and far (lod1) versions, so their lod0 is now never read out; the GLB's own bytes (4-6 MB) are kept until
  // every part has been read, and then let go (since 17.11.2026 they are kept: see take below). Unread parts are still keys of parts (Object.keys, in), and a part that fails to read is null.
  // parts.peek(name) (not enumerable) reads a part without keeping it, for what only measures the near model once a type (glbPeek).
  const parts = {}, node = new Map(), got = new Map();
  for (const nd of J.nodes) node.set(nd.name, nd);
  // Since 17.11.2026 (the crashes on the iPhone the day the game opened, Jonas: «Kjør på»): a big part read out is held weakly (a
  // WeakRef), so once the code that asked for it has made its GPU buffers or its own copy and let it go, the browser may take it back;
  // asked for again, it is read out again from the GLB's bytes, which are now kept (they are 4-6 MB a type against the parts' 60 MB
  // measured after the start; the readers make copies and never change a part, so a part read again is the same). A small part
  // (under PART_WEAK bytes), a part that failed (null), and a page without WeakRef keep it as before.
  const PART_WEAK = 65536, weak = typeof WeakRef === 'function';
  const size = v => v && v.p ? (v.p.byteLength || 0) + (v.n && v.n.byteLength || 0) + (v.c && v.c.byteLength || 0) : 0;
  const take = (nm, keep) => {
    if (got.has(nm)){ const g = got.get(nm); if (!(g instanceof PartRef)) return g; const v = g.r.deref(); if (v) return v; }
    let v = null; if (dv) try { v = read(node.get(nm)); } catch (e){ v = null; }
    if (keep) got.set(nm, weak && size(v) >= PART_WEAK ? new PartRef(v) : v);
    return v; };
  for (const nm of node.keys()) Object.defineProperty(parts, nm, {enumerable:true, configurable:true, get:() => take(nm, true)});
  Object.defineProperty(parts, 'peek', {value:nm => node.has(nm) ? take(nm, false) : undefined});
  return {parts, ex:(J.scenes[0] && J.scenes[0].extras) || {}, sk};
}
function glbLoad(type){
  if (!(type in GLBM)){ const src = glbData('glb', type); if (!src) return null; try { GLBM[type] = glbParse(src); } catch (e){ GLBM[type] = null; }
    // (read once and kept in GLBM, so its bytes are not wanted again: let them go, the yes for glbHas kept, 04.11.2026)
    if (GLBM[type]){ GLBHAS[type] = true; if (typeof DATAB !== 'undefined') DATAB.delete('glb-' + type); } }
  return GLBM[type];
}
// one part of a type's GLB ({p, n, c}): the starter boat's hull, glass, lid, outboard and propeller are drawn by view3d.js one by one
function glbPart(type, name){ const G = glbLoad(type); return (G && G.parts[name]) || null; }
// a part read for a measurement only: the one kept if it has been read out, else read now and let go after (glbParse's parts.peek)
function glbPeek(G, name){ return !G ? null : G.parts.peek ? G.parts.peek(name) : G.parts[name]; }
// arrays of numbers (plain or typed) one after the other in a new Float32Array: a typed array has no concat or push, and a plain array's
// concat would take a typed one as a single element (view3d's harbour unit and sites, glbModel)
// (an argument that is null is left out)
function f32cat(...A){ let n = 0; for (const a of A) if (a) n += a.length; const o = new Float32Array(n); let k = 0; for (const a of A) if (a){ o.set(a, k); k += a.length; } return o; }
// positions after positions (the boat's), each further part moved by its own at (the outboard, the tiller and the propeller carried to
// their places), into one Float32Array; [part, at] pairs, a null pair left out
function f32moved(p0, ...M){ let n = p0.length; for (const m of M) if (m) n += m[0].length; const o = new Float32Array(n); o.set(p0); let k = p0.length;
  for (const m of M){ if (!m) continue; const [p, at] = m; for (let i = 0; i < p.length; i += 3, k += 3){ o[k] = p[i] + at[0]; o[k + 1] = p[i + 1] + at[1]; o[k + 2] = p[i + 2] + at[2]; } } return o; }
// a Float32Array for the GPU: the part's own when it is one (the GLB's parts are, Ø3d), else a copy (gl.bufferData copies it anyway)
const asF32 = a => a instanceof Float32Array ? a : new Float32Array(a);
// the paint of the boat's own stripes and brims (zone 2): the stripe colour the player has chosen, else the hull's on a model whose brims
// came in the hull's paint and says so (anchors.brim 'hull', the breisjark, 29.12.2026: a red hull under blue brims is not a boat anyone
// painted), else null, the model's own
function brimPaint(type, liv){ if (!liv) return null; if (liv.stripe) return liv.stripe; const G = liv.hull && glbHas(type) ? glbLoad(type) : null; return G && G.ex.anchors && G.ex.anchors.brim === 'hull' ? liv.hull : null; }   // (read off the file's anchors, not the near model: the fleet never reads that)
// a detailed model's part painted: paint zone 1 (the hull) takes liv.hull, zone 2 (the brims) brimPaint, zone 3 (the superstructure)
// liv.house and zone 4 (the decks) liv.deck, with the shade baked into them (ao) kept
function glbPaint(part, liv, type){
  if (!liv || !(liv.hull || liv.house || liv.deck) || !part.zone) return part;
  const Z = [null, liv.hull || null, brimPaint(type, liv), liv.house || null, liv.deck || null], c = part.c.slice();
  for (let i = 0; i < part.zone.length; i++){ const col = Z[part.zone[i]]; if (!col) continue; const a = part.ao[i]; c[i * 4] = col[0] * a; c[i * 4 + 1] = col[1] * a; c[i * 4 + 2] = col[2] * a; }
  return {p:part.p, n:part.n, c};
}
// which paint zones a type's model has ({1:1, 3:1, ...}): the paint shop offers the superstructure and the decks only where they exist
const GLBZ = {};
function glbZones(type){
  if (type in GLBZ) return GLBZ[type]; glbDue(type); const G = glbHas(type) ? glbLoad(type) : null, P = G && G.parts.lod0, z = {};
  if (P && P.zone) for (let i = 0; i < P.zone.length; i++) z[P.zone[i]] = 1;
  return GLBZ[type] = z;
}
// lod: 2 near (lod0, your own boat close by: up to some 300 000 triangles), 1 middle (lodm where the model has one, else lod0: the
// local fleet near by and your boat further off, today's level), under 1 far (lod1); docs/planer/grafikk-batmodeller.md F1
function glbModel(type, lod, liv){
  const G = glbLoad(type); if (!G || !('lod0' in G.parts)) return null;   // (asked by name, not read: the fleet never reads its lod0)
  const part = lod >= 2 ? G.parts.lod0 : lod >= 1 ? (G.parts.lodm || G.parts.lod0) : (G.parts.lod1 || G.parts.lod0); let o = part;
  if (liv && DESIGNS.some(k => liv[k])) o = glbDesign(type, part, liv); else if (liv && (liv.hull || liv.house || liv.deck)) o = glbPaint(part, liv, type);
  // an outboard and its propeller are parts of their own, in their own frames (they turn in the game): the whole boat carries them in place
  const sk = G.ex.anchors && G.ex.anchors.skiff;
  if (lod >= 1 && sk && G.parts.outboard){
    const M = G.parts.outboard, Pr = G.parts.prop, pa = Pr ? sk.motor.map((v, i) => v + sk.prop[i]) : null;
    o = {p:f32moved(o.p, [M.p, sk.motor], Pr && [Pr.p, pa]), n:f32cat(o.n, M.n, Pr && Pr.n), c:f32cat(o.c, M.c, Pr && Pr.c)};
  }
  // an inboard boat steered by a tiller: the tiller with its rudder (they swing about the rudder head) and the propeller, in place
  else if (lod >= 1 && sk && sk.tiller && G.parts.tiller){
    const T = liv ? glbPaint(G.parts.tiller, liv) : G.parts.tiller, Pr = G.parts.prop && sk.prop ? G.parts.prop : null;   // (a wooden boat's rudder takes the hull's paint)
    o = {p:f32moved(o.p, [T.p, sk.tiller.post], Pr && [Pr.p, sk.prop]), n:f32cat(o.n, T.n, Pr && Pr.n), c:f32cat(o.c, T.c, Pr && Pr.c)};
  }
  // the Danish seiner's net drum and her two rope drums, each about its own axle (they turn when she casts, steg 281): in place on the whole boat
  const DR = G.ex.anchors && G.ex.anchors.ropes && [['drum', G.ex.anchors.drum], ['ropep', G.ex.anchors.ropes[0]], ['ropes', G.ex.anchors.ropes[1]]].filter(q => G.parts[q[0]]);
  if (lod >= 1 && DR && DR.length){ const M = DR.map(q => G.parts[q[0]]); o = {p:f32moved(o.p, ...DR.map((q, i) => [M[i].p, q[1]])), n:f32cat(o.n, ...M.map(m => m.n)), c:f32cat(o.c, ...M.map(m => m.c))}; }
  // the lid inside an open boat's gunwales, as triangles (drawn into depth only, so the sea does not show inside)
  let cap = null; const L = G.parts.cap;
  if (L){ cap = []; for (let i = 0; i < L.p.length; i += 9) cap.push([[L.p[i], L.p[i + 1], L.p[i + 2]], [L.p[i + 3], L.p[i + 4], L.p[i + 5]], [L.p[i + 6], L.p[i + 7], L.p[i + 8]]]); }
  const geo = Object.assign({gw:1, open:false, hand:false}, G.ex.anchors), add = KITADD[type];
  if (add){ geo.kit = Object.assign({}, geo.kit || {}); for (const k in add) if (!(k in geo.kit)) geo.kit[k] = add[k]; }   // (the model's own places first)
  { const bw = lod >= 1 && geo.bower; if (bw && bw.kind === 'plog' && bw.fair && !bw.pipe && !bw.stow) geo.bower = Object.assign({}, bw, {stow:ANCSEAT[type] || (ANCSEAT[type] = anchorSeat(part, bw))}); }   // (the anchor in its roller, clear of the stem)
  return {o, glass:lod >= 1 && G.parts.glass ? G.parts.glass : {p:[], n:[], c:[]}, cap, geo, hs:null, glb:true};
}
// ---- the places a model does not carry in its own anchors (kit), added to them when it is read (glbModel): the ladder aft and the line
// setter, below. Keyed by type like HELM_KIT: data about the models, not a choice made by the type's name. The ocean fleet's lifebuoys,
// liferafts and rescue boats stood here too, and MOBCUT cut the rescue boats baked into their old hulls, until the five were built anew
// with places of their own (tools/boats/{al45,tral60,not75,krabbe50,ringnot38}.py kit, 24.12.2026)
const KITADD = {};
// ---- the ladder aft (FOR-2013-11-22-1404 § 63, read on Lovdata 06.11.2026: «På fartøyets aktre del skal det være montert fast leider med
// håndrekker. Leiderens nederste trinn skal nå minst 300 millimeter under vannlinjen», every boat under 15 m; Ø11.5). Checked on each model
// with rays: the plastic snekke's meets it (its lowest rung 0.32 m under, the stiles hooked over the transom's top to hold); the skiff's
// folded one on the port pod gets a rung more and a handrail up to the transom's top. The plastic sjark's, the havsjark's, both fast
// sjarks', the breisjark's and the 15 m boat's stand in the models since 28. and 29.12.2026 (anchors.ladder). The double-ended wooden boat has none (Jonas 09.11.2026: a bare boat,
// VESSELS.trebat.bare; the one in the water comes in over her low gunwale, 14b-sikkerhet.js mobLiftOpts). Until Ø4
// gives the models their own: each piece is the stiles' centre line (top down, the game's frame), the way across it (a), the stiles'
// spacing (w) and the rungs' heights (r, over the waterline). Drawn in stainless tube by the deck kit (view3d drawSafety)
const LADDERS = {
  skiff:[{c:[[-0.74, -0.24, 3.03], [-0.74, -0.42, 3.03]], a:[1, 0, 0], w:0.24, r:[-0.36], ext:1},
    {c:[[-0.74, 0.32, 2.45], [-0.74, 1.05, 2.45], [-0.74, 1.05, 2.3], [-0.74, 0.79, 2.3]], a:[1, 0, 0], w:0.24, r:[]}],
  // (steg 272: the catamaran's between the two motors, over the platform's edge; under the juksebåt's and the garnsjark's own folded ones)
  teinekat:[{c:[[0, 0.52, 3.62], [0, 0.52, 3.86], [0, -0.42, 3.86]], a:[1, 0, 0], w:0.4, r:[-0.35, -0.07, 0.21]}],
  juksebat:[{c:[[-1.04, 0.03, 4.87], [-1.04, -0.42, 4.87]], a:[1, 0, 0], w:0.28, r:[-0.36, -0.14], ext:1}],
  garnsjark:[{c:[[-0.42, 0.03, 5.5], [-0.42, -0.42, 5.5]], a:[1, 0, 0], w:0.28, r:[-0.36, -0.14], ext:1}]};
for (const k in LADDERS){ (KITADD[k] = KITADD[k] || {}).ladder = LADDERS[k]; }
// ---- the place over the stern for the line setter or the net chute (OPP5, 10.11.2026; tools/deck/oppgr.py): [x, y, z, ry, mag], the
// middle of the stern rail's top at its outer edge, the part's +z turned ry from dead aft (to starboard positive), and mag 0 where the
// deck inside it has no room for the setter's tub magazine (the open boats, whose fish tubs stand there). Measured on each model with
// rays down the stern (the rail's top and where it ends aft), clear of the ladder, the outboard and what stands on the rail; until the
// models carry kit.setter themselves. Only the place: the setter and the chute are the gear's own models
const SETTERS = {
  skiff:[0.62, 0.84, 2.40, 0, 0],            // (the transom to starboard of the outboard, out over the pod)
  snekke:[0.01, 1.04, 3.95, 0, 0],           // (between the pulpit rail to port and the flagstaff to starboard: the net chute just fits)
  // (steg 272: on the catamaran's after bulwark, over the juksebåt's transom rail, on the roller in the garnsjark's transom)
  teinekat:[0, 1.03, 3.21, 0, 1], juksebat:[0, 1.2, 4.775, 0, 1], garnsjark:[0, 1.33, 5.38, 0, 1]};
  // (the 15 m boat carries the place herself, kyst15.py kit.setter: the sill of the setting port in her stern, OB12 11.11.2026; and
  // the 21 m one, kyst21.py kit.setter: the roller in her round stern's bulwark, OB13 11.11.2026; and the wooden boat, snekke23.py
  // setter_place(): double-ended, over the starboard quarter, 28.12.2026; the plastic sjark and the havsjark, plast31.py and havsjark35.py
  // kit_places(): the middle of the round stern, 28.12.2026; the used speed sjark, hurtig11.py: over the roller of her port quarter; and
  // the breisjark, malo36.py: over the roller in the port between the high corners of her stern bulwark, OB11 valg 32)
for (const k in SETTERS){ (KITADD[k] = KITADD[k] || {}).setter = SETTERS[k]; }
// a model for a type: the hull with its fittings (near: lod 1, a detailed model's own near version at 2), the glass, the depth cap for open hulls, and where things are
const VMODEL = {};
function vesselSpec(type){ return SPEC3D[type] || null; }
function buildVesselModel(type, lod, liv){
  lod = lod || 1; const V = VESSELS[type], sp = vesselSpec(type); if (!V || !sp) return null;
  { const g = glbModel(type, lod, liv); if (g) return g; }       // a detailed model, also for the hand-steered starter boat
  if (sp.hand) return null;
  lod = Math.min(lod, 1);   // (the kit models have no level over near)
  const H = Object.assign({L:V.len, B:V.beam, T:V.draft}, sp.hull, liv ? {col:Object.assign({}, sp.hull.col, kitLiv(liv))} : null), hs = hullShape(H), o = VB(), gb = VB(); o.lod = lod; gb.lod = lod;
  hullBuild(o, hs, lod); const hullN = o.p.length;   // the hull's own triangles come first (nameStrips reads them)
  let house = null, roofY = null; const anch = {};
  for (const [kind, p] of sp.parts){
    const base = p.on === 'house' && house ? house.roofY : p.on === 'block' && anch.top ? anch.top : null;
    if (kind === 'house'){ const y0 = p.deckY != null ? p.deckY : p.on === 'block' && anch.top ? anch.top : hs.deckY(hs.sOf((p.zf + p.za) / 2)); house = partHouse(o, gb, p, y0, p.on === 'block' ? null : hs); roofY = house.roofY; }
    else if (kind === 'mast'){ anch.mast = partMast(o, p, base != null ? base : hs.deckY(hs.sOf(p.z))); }
    else if (kind === 'exhaust') partExhaust(o, p, base != null ? base : hs.deckY(hs.sOf(p.z)));
    else if (kind === 'raft') partRaft(o, p, base != null ? base : hs.deckY(hs.sOf(p.z)));
    else if (kind === 'rails') partRails(o, hs, p);
    else if (kind === 'gallows') partGallows(o, hs, p);
    else if (kind === 'hauler'){ partHauler(o, hs, p); anch.hauler = [hs.hbS(hs.sOf(p.z)) - 0.15, hs.sh(hs.sOf(p.z)) + 0.35, p.z]; }
    else if (kind === 'davit') partDavit(o, hs, p);
    else if (kind === 'tubs') partTubs(o, hs, p);
    else if (kind === 'pots') partPots(o, hs, p);
    else if (kind === 'fenders') partFenders(o, hs, p);
    else if (kind === 'engine') partEngineBox(o, hs, p);
    else if (kind === 'thwart') partThwart(o, hs, p);
    else if (kind === 'block'){ const top = partBlock(o, gb, p, p.y0 != null ? p.y0 : (base != null ? base : hs.deckY(hs.sOf((p.zf + p.za) / 2))), hs); if (p.bridge) house = {roofY:top, helm:[0, top - p.h - 0.1, p.zf + 0.9], eye:[0, top - p.h + 1.56, p.zf + 0.8], sideL:[[-p.w / 2 - 0.05, top - 0.4, p.zf + 0.3], [p.w / 2 + 0.05, top - 0.4, p.zf + 0.3]], zf:p.zf, za:p.za}; anch.top = top; }
    else if (kind === 'funnel') partFunnel(o, p, base != null ? base : (anch.top || hs.deckY(hs.sOf(p.z))));
    else if (kind === 'gantry') partGantry(o, hs, p);
    else if (kind === 'ramp') partRamp(o, hs, p);
    else if (kind === 'doors') partDoors(o, hs, p);
    else if (kind === 'crane') partCrane(o, hs, p);
    else if (kind === 'pblock') partBlockP(o, hs, p);
    else if (kind === 'netbin') partNetBin(o, hs, p);
    else if (kind === 'tiller') partTiller(o, hs, p);
    else if (kind === 'shelter'){ anch.top = partShelter(o, hs, p); }
    else if (kind === 'jukse') partJukse(o, hs, p);
    else if (kind === 'port') partPort(o, hs, p);
    else if (kind === 'drum') partDrum(o, hs, p);
  }
  const geo = vesselGeo(type, hs, sp, house, anch);
  return {o, glass:gb, cap:sp.open ? hullCap(hs) : null, geo, hs, hullN};
}
// where things sit on the boat for the 3D view (what view3d.js calls VGEO): helm and eye, deck work area, lights, flag, hauler, crew
function vesselGeo(type, hs, sp, house, anch){
  const V = VESSELS[type], L = V.len, B = V.beam, wz = sp.work ? sp.work.z : 0, ws = hs.sOf(wz), dY = hs.deckY(ws), gw = hs.sh(ws);
  const lights = [];
  if (house){ lights.push([house.sideL[0], [1, 0.12, 0.1]], [house.sideL[1], [0.1, 1, 0.35]]); }
  if (anch.mast) lights.push([anch.mast.top, [1, 0.95, 0.85]]);
  lights.push([[0, hs.sh(0.02) + 0.6, hs.zAt(0.02, 1)], [1, 0.95, 0.85]]);
  const sx = B / 2;
  return {gw, deck:{y:dY, z:wz}, pl:L * 0.4, rl:B * 0.38, eye:house ? house.eye : [0, dY + 1.62, L * 0.3], hp:-0.07, fov:55,
    pole:[-hs.hbS(0.03) * 0.6, hs.sh(0.03) + 1.4, hs.zAt(0.03, 1) - 0.2], stern:L / 2 + 0.2, bow:hs.zAt(0.92, 1), side:B * 0.45, lights, open:!!sp.open,
    skipperAt:house ? house.helm : [0, dY, L * 0.3], crewSpots:(sp.crew || []).map(c => [c[0], dY, c[1], c[2]]),
    hauler:anch.hauler || [sx * 0.92, gw + 0.35, wz - 1.3], filler:[sx * 0.85, gw + 0.15, hs.zAt(0.3, 1)], beam:B, hand:false};
}
// Her Blender model still on its way, or not asked for yet: she is asked for here, and what is worked out meanwhile is the kit's and lasts
// till she is in (vesselFresh below, ui/11-boot.js modelIn). It was kept for good: the gillnetter's net tub stood by the hauler and not in
// her bin, and the paint shop found no zones on a boat just bought (steg 272, 22.12.2026)
const glbDue = type => typeof glbWaits === 'function' && glbWaits(type) && (glbAsk(type), true);
// (the lists of a model from a file, o and glass, are held weakly, as glbParse's parts: what is measured on them is measured once a type and
// kept by itself, and held here they were 5 MB for every type met; klynge:161ab007, tests/skrogminne.py. Asked for again, they are made again)
function vesselModel(type){
  if (!(type in VMODEL)){ glbDue(type); const m = VMODEL[type] = buildVesselModel(type, 1);
    if (m && m.glb && typeof WeakRef === 'function') for (const k of ['o', 'glass']){ let q = new PartRef(m[k]);
      Object.defineProperty(m, k, {configurable:true, enumerable:true, get:() => { let v = q.r.deref(); if (!v) q = new PartRef(v = glbModel(type, 1)[k]); return v; }}); } }
  return VMODEL[type];
}
function geoOf(type){ const m = vesselModel(type); return m ? m.geo : null; }
// the steel gutting bench (1.6 m) from 10 m, else the plastic table (1.15 m); work.bord: the plastic table on a bigger boat where the rail between
// the hauler and the crane is short (the used fast sjark, steg 125d, Jonas 15.11.2026 «Kortere bord»)
const benkOf = (V, W) => !!(V && V.len >= 10) && !(W && W.bord);
// the local fleet in 3D: each boat gets the decked coastal model nearest her in length and beam (view3d.js scales it to her own
// size), in one of four liveries for the hull and its stripe; near at lod 1, at middle distance at lod 0.3
const LIVERY = [null, {hull:VC.navy, stripe:VC.white}, {hull:VC.red, stripe:VC.white, rail:VC.white}, {hull:VC.teal, stripe:VC.yellow}];
// ---- the paint shop (ui/10j-paint.js; Jonas 06.10.2026): the hull colours a player can paint their own boat in, in VC's scale. A boat's
// paint is b.liv = {hull:key}; hullLiv gives what the models take ({hull:[r, g, b, gloss]}), and PAINTPRE (the colour being tried in
// the paint shop) shows on the boat you are aboard before it is paid for. 'orig' is the colour the boat came with. ----
const HULLPAL = [
  ['orig', 'Original', 'Original', null],
  ['hvit', 'Hvit', 'White', [0.93, 0.94, 0.93]], ['krem', 'Kremhvit', 'Cream', [0.92, 0.9, 0.82]], ['lysgra', 'Lys grå', 'Light grey', [0.7, 0.73, 0.75]],
  ['antrasitt', 'Antrasitt', 'Anthracite', [0.19, 0.21, 0.23]], ['sort', 'Sort', 'Black', [0.07, 0.08, 0.09]], ['marine', 'Marineblå', 'Navy', [0.08, 0.16, 0.3]],
  ['kobolt', 'Koboltblå', 'Cobalt', [0.1, 0.25, 0.55]], ['himmel', 'Himmelblå', 'Sky blue', [0.42, 0.62, 0.8]], ['petrol', 'Petrol', 'Petrol', [0.06, 0.32, 0.36]],
  ['flaske', 'Flaskegrønn', 'Bottle green', [0.08, 0.26, 0.16]], ['mose', 'Mosegrønn', 'Moss green', [0.32, 0.4, 0.24]], ['oksblod', 'Oksblodrød', 'Oxblood', [0.42, 0.08, 0.07]],
  ['rod', 'Rød', 'Red', [0.7, 0.12, 0.1]], ['oransje', 'Oransje', 'Orange', [0.95, 0.42, 0.08]], ['gul', 'Gul', 'Yellow', [0.95, 0.74, 0.12]], ['oker', 'Okergul', 'Ochre', [0.78, 0.56, 0.18]],
  // earned, not bought: «Kystfisker» comes with the third chapter of «Første uke på sjøen» (core/09f-merker.js), free to paint
  ['kystfisker', 'Kystfisker', 'Coast fisher', [0.03, 0.29, 0.4], 'ach']];
const palOk = x => x[4] !== 'ach' || !!(typeof S !== 'undefined' && S.ach && S.ach.colour);
// A boat's paint (b.liv): {hull:<colour>, d:{ripe, totone, vann, stripe: <colour>, lakk:1}}; what the models take (modelLiv):
// {hull:[r, g, b, gloss], ripe:[r, g, b], ..., lakk:true}. PAINTPRE is the paint being tried in the paint shop on the boat you are aboard.
let PAINTPRE = null;
const DESIGNS = ['ripe', 'totone', 'vann', 'stripe', 'lakk'], COS = [...DESIGNS, 'flagg', 'reg', 'logo', 'navn'];   // (navn: the name's lettering, TP2)
// what is won and never sold (steg 271): the Christmas flag, the account's when it has opened six of the calendar's hatches (the server
// gives it: supabase/migrations/20261222100000_juleflagg.sql). The account's like the things in COS, with no price and no purchase
const COSWON = ['julflagg'];
const COSOWN = k => !!((typeof S !== 'undefined' && S.cos && S.cos[k]) || (typeof CLOUD !== 'undefined' && (CLOUD.owned || []).includes('des_' + k)));   // a paint shop thing is the player's   // COS: what the paint shop sells (ui/10j-paint.js)
const palRGB = k => { const e = k && HULLPAL.find(x => x[0] === k); return e && e[3] ? e[3].slice() : null; };
function modelLiv(L){
  if (!L) return null; const o = {}, h = palRGB(L.hull); let any = false;
  if (h){ o.hull = [h[0], h[1], h[2], 0.6]; any = true; }
  for (const k of ['house', 'deck']){ const c = palRGB(L[k]); if (c){ o[k] = c; any = true; } }   // the superstructure and the decks (paint zones 3 and 4)
  for (const k of DESIGNS){ const v = L.d && L.d[k]; if (!v) continue; if (k === 'lakk'){ o.lakk = true; any = true; } else { const c = palRGB(v); if (c){ o[k] = c; any = true; } } }
  return any ? o : null;
}
// (a partner's design worn over her own paint, core/09l-sponsor.js spWorn: the paint is the design's while its agreement is active)
// (a design that gives this type nothing leaves her in her own paint)
function hullLiv(b){ const L = PAINTPRE && typeof S !== 'undefined' && b === S.boat ? PAINTPRE : b && b.liv, W = typeof spWorn === 'function' ? spWorn(L) : null; return (W && modelLiv(spPaintLiv(W, b.type))) || modelLiv(L); }
function livKey(liv){ return liv ? ['hull', 'house', 'deck', ...DESIGNS].map(k => liv[k] ? (liv[k] === true ? 1 : liv[k].join(',')) : '').join('|') : ''; }
// the designs that cut the hull's triangles (a change of these is a new shape; the others are only colours)
function livGeo(liv){ return liv ? ['ripe', 'totone', 'vann'].filter(k => liv[k]).join(',') : ''; }
// the paint as it goes to the other players with the position (ui/10h-world.js pos_put, supabase/migrations/20261007090000_livery.sql):
// 'h:<colour>;o:<overbygg>;d:<dekk>;r:..;t:..;v:..;s:..;g:1'; and back again. Only colours in HULLPAL count, so nothing else can be painted on a boat.
// (TP2, steg 109: 'n:<font>.<ink>' the name's lettering, paid with des_navn, and 'k:<harbour id>' the home port under the name on the
// transom, free; neither changes the model, so both stay out of livPaint)
const LIVS = {hull:'h', house:'o', deck:'d', ripe:'r', totone:'t', vann:'v', stripe:'s', lakk:'g', flag:'f', mark:'m', logo:'l', name:'n', port:'k'};
const MARKENC = s => String(s).replace(/Æ/g, '1').replace(/Ø/g, '2').replace(/Å/g, '3'), MARKDEC = s => String(s).replace(/1/g, 'Æ').replace(/2/g, 'Ø').replace(/3/g, 'Å');
function livStr(b){
  const L0 = (b && b.liv) || {}, W0 = typeof spWorn === 'function' ? spWorn(L0) : null, W = W0 && modelLiv(spPaintLiv(W0, b.type)) ? W0 : null, L = W ? Object.assign(spPaintLiv(W, b.type), {flag:L0.flag}) : L0, out = [];   // (a partner's design: its colours for a game from before it, and 'x:<id>' for the rest)
  if (L.hull && L.hull !== 'orig' && palRGB(L.hull)) out.push('h:' + L.hull);
  for (const k of ['house', 'deck']) if (L[k] && L[k] !== 'orig' && palRGB(L[k])) out.push(LIVS[k] + ':' + L[k]);
  for (const k of DESIGNS){ const v = L.d && L.d[k]; if (k === 'lakk' ? v : v && palRGB(v)) out.push(LIVS[k] + ':' + (k === 'lakk' ? 1 : v)); }
  if (L.flag && /^[A-Z]{2,4}$/.test(L.flag.c || '') && /^[a-z]+$/.test(L.flag.s || '')) out.push('f:' + L.flag.c + '.' + L.flag.s);
  const r = typeof regOf === 'function' && b === S.boat ? regOf(b) : b.reg; if (r && r.f) out.push('m:' + MARKENC(r.f) + '.' + r.n + '.' + MARKENC(r.k));   // the registration mark (core/06b-coastports.js)
  if (W) out.push('x:' + W.id);
  // the company's logo (all its boats), also under a partner's design with a mark of its own: the others draw the design's mark on her
  // hull (view3d/13-instruments.js drawNPCNames) and her logo in her house flag (drawPeerFlags, TP1). After 'x:', so a code cut at 160
  // loses the logo before the design
  const lg = typeof S !== 'undefined' && b === S.boat && S.logo && COSOWN('logo') ? logoStr(S.logo) : ''; if (lg) out.push('l:' + lg);
  // TP2: the home port under her name on her transom, the harbour's id, which every game knows (PORTS: the plants of the whole coast,
  // Senja's harbours and Father's naust; the same as her own transom shows, ownPort), and the name's lettering (her own, also under a
  // partner's design). Last, so a server that still cuts at 160 cuts these and not the logo
  const hm = typeof S !== 'undefined' && b === S.boat ? S.home || (typeof HOME0 !== 'undefined' ? HOME0 : '') : ''; if (hm && /^[A-Za-z0-9_]{1,24}$/.test(hm)) out.push('k:' + hm);   // (the plants' ids have capitals: 'mVA94')
  { const ns = nameStyle(L0); if (ns.f !== 'b' || ns.c !== 'auto') out.push('n:' + ns.f + '.' + ns.c); }
  return out.join(';');
}
// another player's pennants from her paint code ('p:2', from before 09.11.2026): read, no longer drawn (Jonas 09.11.2026: no pennants)
function livPen(s){ const m = /(?:^|;)p:([1-3])(?:;|$)/.exec(String(s || '')); return m ? +m[1] : 0; }
// another player's registration mark from her paint code ('m:T.112.LK'), as text
function livMark(s){ const m = /(?:^|;)m:([A-Z0-9]{1,3})\.(\d{1,4})\.([A-Z0-9]{1,3})(?:;|$)/.exec(String(s || '')); return m ? MARKDEC(m[1]) + '-' + m[2] + '-' + MARKDEC(m[3]) : ''; }
// the part of another player's paint code that changes her model (TP1, steg 108): the colours, the designs and a partner's design
// (h o d r t v s g from LIVS, and x), in that order; the flag, the registration mark and the logo are drawn over the model, so boats painted alike
// share one model and its buffers (view3d/20-trawl-seine.js npcKB). '' when nothing in it changes the model
const LIVPAINT = Object.keys(LIVS).filter(k => !['flag', 'mark', 'logo', 'name', 'port'].includes(k)).map(k => LIVS[k]).concat('x');
function livPaint(s){
  if (typeof s !== 'string') return s; const by = {};
  for (const part of s.split(';')){ const i = part.indexOf(':'), k = i > 0 ? part.slice(0, i) : ''; if (LIVPAINT.includes(k) && i < part.length - 1) by[k] = part; }   // (the last of a key twice, as livParse reads it)
  return LIVPAINT.filter(k => k in by).map(k => by[k]).join(';');
}
// another player's ensign from her paint code ('f:SE.vimpel'; 'f:LOGO.rekt' is her house flag): what she bought, else Norway in a
// rectangle as the own boat flies (flagOf)
function livFlag(s){ const m = /(?:^|;)f:([A-Z]{2,4})\.([a-z]+)(?:;|$)/.exec(String(s || '')); return flagOf(m ? {flag:{c:m[1], s:m[2]}} : null); }
function livParse(s, type){
  const W = typeof spPaintIn === 'function' ? spPaintIn(s) : null, WL = W && modelLiv(spPaintLiv(W, type)); if (WL) return WL;   // a partner's design, from the list of the active ones, as her type wears it
  const L = {d:{}}; for (const part of String(s || '').split(';')){ const [a, v] = part.split(':'), k = Object.keys(LIVS).find(q => LIVS[q] === a); if (!k || !v) continue;
    if (k === 'hull') L.hull = v; else if (k === 'house' || k === 'deck') L[k] = v; else if (k === 'flag'){ const [c, sh] = v.split('.'); L.flag = {c, s:sh}; } else if (k === 'mark' || k === 'logo' || k === 'name' || k === 'port') continue; else L.d[k] = k === 'lakk' ? 1 : v; }
  return modelLiv(L);
}
// ---- paint designs (Malerverkstedet): a stripe under the sheer (ripe), a second colour on the lower topsides (totone), a stripe at the
// waterline (vann), the model's own stripe zone in a colour of one's choice (stripe) and fresh gloss (lakk). The lines are cut into the
// hull's own triangles (a detailed model's paint zone 1) along the topsides' profile, so their edges are sharp whatever the mesh. ----
const TOPS = {};
function topsides(type){
  if (type in TOPS) return TOPS[type];
  const T = hullTris(type); if (T.length < 8) return TOPS[type] = null;
  let z0 = Infinity, z1 = -Infinity; for (const t of T) for (const k of [2, 5, 8]){ if (t[k] < z0) z0 = t[k]; if (t[k] > z1) z1 = t[k]; }
  const N = 96, top = new Array(N + 1).fill(-Infinity), bot = new Array(N + 1).fill(Infinity), st = i => z0 + (z1 - z0) * i / N, cut = Array.from({length:N + 1}, () => []);
  for (const t of T){
    const za = Math.min(t[2], t[5], t[8]), zb = Math.max(t[2], t[5], t[8]);
    for (let i = Math.max(0, Math.ceil((za - z0) / (z1 - z0) * N)); i <= N && st(i) <= zb; i++){ const z = st(i);
      for (const [a, b] of [[0, 3], [3, 6], [6, 0]]){ const zA = t[a + 2], zB = t[b + 2]; if ((zA - z) * (zB - z) > 0) continue;
        const ys = zA === zB ? [t[a + 1], t[b + 1]] : [t[a + 1] + (t[b + 1] - t[a + 1]) * (z - zA) / (zB - zA)];
        cut[i].push([Math.min(...ys), Math.max(...ys)]); } }
  }
  // a piece in the hull's paint that stands clear over the side (1.5 m of nothing under it) and over the sheer before and abaft it is no part of
  // the side: the band round a funnel, abreast of which the second colour ran up over the bulwark (kyst21, 29.12.2026). An opening in the side
  // is as high on the big ships, and there the sheer goes on over it
  const low = cut.map((C, i) => { let h = -Infinity, c = false; for (const [a, b] of C.sort((p, q) => p[0] - q[0])){ if (a < bot[i]) bot[i] = a; if (b > top[i]) top[i] = b; if (a > h + 1.5 && isFinite(h)) c = true; if (!c && b > h) h = b; } return h; });
  for (let i = 1; i < N; i++) if (top[i] > low[i]){ let j = i; while (j < N && top[j] > low[j]) j++; if (Math.min(...top.slice(i, j)) > Math.max(top[i - 1], top[j]) + 1) for (let k = i; k < j; k++) top[k] = low[k]; i = j; }
  for (let i = 0; i <= N; i++) if (!isFinite(top[i])){ let j = 1; while (j <= N && !(i - j >= 0 && isFinite(top[i - j])) && !(i + j <= N && isFinite(top[i + j]))) j++;
    const k = i - j >= 0 && isFinite(top[i - j]) ? i - j : i + j; if (k >= 0 && k <= N && isFinite(top[k])){ top[i] = top[k]; bot[i] = bot[k]; } }
  // a model whose hull paint goes on over the fender says where the hull ends, geo.fendY [[z, y] ...] (29.12.2026: the new fast sjark's sweep
  // forward and her stripes aft lifted the second colour's line under them)
  const g = geoOf(type) || {}, mid = top[N >> 1] - bot[N >> 1];
  if (g.fendY) for (let i = 0; i <= N; i++){ const F = g.fendY, z = st(i); let j = 0; while (j < F.length - 2 && z > F[j + 1][0]) j++; const u = Math.max(0, Math.min(1, (z - F[j][0]) / (F[j + 1][0] - F[j][0]))); top[i] = Math.min(top[i], F[j][1] * (1 - u) + F[j + 1][1] * u); }
  // (the last stations hold a sliver of a leaning transom: the edges go on over it as they lay)
  for (let i = N - 1; i <= N; i++) if (top[i] < top[i - 1] - 0.12 * mid) top[i] = top[i - 1];
  // the topsides' lower edge as the lines take it, lo: on past the stem and the transom as it lay, and not up along them (29.12.2026: the
  // second colour stopped short of the stem and the waterline's stripe climbed it, and both went up in a wedge on the quarter, on every boat)
  const lo = bot.slice(); for (const [e, d] of [[0, 1], [N, -1]]){ let i = e; const up = q => Math.max(0, Math.min(0.06 * mid, top[q] - top[q + d])); while (i !== N >> 1 && bot[i] - bot[i + d] > up(i) + 0.02 * mid) i += d;
    while (i !== e){ i -= d; lo[i] = lo[i + d] + up(i); } }
  // an open boat's sheer carried on over the platforms abaft her transom (28.12.2026: the second colour's line fell with them and left a
  // wedge on the aluminium boat's quarter); every other hull's is her top as it is (a break in a decked boat's bulwark moves the line)
  const sh = top.slice(); if (g.hand) for (let i = Math.ceil(N * 0.6); i <= N; i++) if (sh[i] < sh[i - 1] - 0.12 * (top[N >> 1] - bot[N >> 1])) sh[i] = sh[i - 1];
  return TOPS[type] = {z0, z1, N, top, bot, sh, lo};
}
// the lines of the designs as heights along the hull: under the sheer a stripe (about 8 % of the freeboard, 4 to 40 cm, a little down
// from the top), the second colour below 42 % of the topsides, the waterline stripe at the bottom of them (about 7 %, 4 to 30 cm)
function designLines(TS, liv){
  const at = (arr, z) => { const f = Math.max(0, Math.min(1, (z - TS.z0) / ((TS.z1 - TS.z0) || 1))) * TS.N, i = Math.min(TS.N - 1, Math.floor(f)), u = f - i; return arr[i] * (1 - u) + arr[i + 1] * u; };
  const top = z => at(TS.top, z), bot = z => at(TS.lo, z), fb = z => Math.max(0.05, top(z) - bot(z)), cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const L = {};
  if (liv.ripe){ L.r1 = z => top(z) - Math.max(0.03, 0.05 * fb(z)); L.r2 = z => L.r1(z) - cl(0.08 * fb(z), 0.04, 0.4); }
  if (liv.totone) L.t = z => bot(z) + 0.42 * Math.max(0.05, at(TS.sh, z) - bot(z));
  if (liv.vann) L.v = z => bot(z) + cl(0.07 * fb(z), 0.04, 0.3);
  return L;
}
// the colour at a height y abreast of z on the hull's own paint under the designs' lines L (null: neither the player's paint nor a design there)
const designAt = (L, liv) => (y, z) => { let c = liv.hull ? liv.hull : null;
  if (L.t && y < L.t(z)) c = liv.totone; if (L.v && y < L.v(z)) c = liv.vann; if (L.r1 && y < L.r1(z) && y > L.r2(z)) c = liv.ripe; return c; };
function glbDesign(type, part, liv){
  const TS = topsides(type), L = TS ? designLines(TS, liv) : {}, cuts = Object.values(L), Z = part.zone, A = part.ao;
  const P = part.p, Nn = part.n, C = part.c, op = [], on = [], oc = [];
  // the colour of a piece by where its middle is; null keeps the model's own
  const brim = brimPaint(type, liv), colAt = designAt(L, liv);
  const emit = (v, col, gloss) => { op.push(v.p[0], v.p[1], v.p[2]); on.push(v.n[0], v.n[1], v.n[2]);
    if (col) oc.push(col[0] * v.a, col[1] * v.a, col[2] * v.a, gloss); else oc.push(v.c[0], v.c[1], v.c[2], gloss); };
  const lerp = (u, w, t) => ({p:u.p.map((x, i) => x + (w.p[i] - x) * t), n:u.n.map((x, i) => x + (w.n[i] - x) * t), c:u.c.map((x, i) => x + (w.c[i] - x) * t), a:u.a + (w.a - u.a) * t});
  for (let v = 0; v + 2 < P.length / 3; v += 3){
    const z0 = Z ? Z[v] : 0, all1 = Z && Z[v] === 1 && Z[v + 1] === 1 && Z[v + 2] === 1, all2 = Z && Z[v] === 2 && Z[v + 1] === 2 && Z[v + 2] === 2;
    const V = [0, 1, 2].map(k => { const i = v + k; return {p:[P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], n:[Nn[i * 3], Nn[i * 3 + 1], Nn[i * 3 + 2]], c:[C[i * 4], C[i * 4 + 1], C[i * 4 + 2], C[i * 4 + 3]], a:A ? A[i] : 1}; });
    if (all2 && brim){ for (const q of V) emit(q, brim, q.c[3]); continue; }
    if (Z && liv.house && z0 === 3 && Z[v + 1] === 3 && Z[v + 2] === 3){ for (const q of V) emit(q, liv.house, q.c[3]); continue; }   // the superstructure and the decks: colours only, no lines
    if (Z && liv.deck && z0 === 4 && Z[v + 1] === 4 && Z[v + 2] === 4){ for (const q of V) emit(q, liv.deck, q.c[3]); continue; }
    if (!all1){ for (const q of V) emit(q, null, q.c[3]); continue; }
    const gloss = liv.lakk ? Math.max(V[0].c[3], 0.85) : V[0].c[3];
    // cut the triangle by each line in turn (Sutherland–Hodgman on both sides), then each piece takes its colour
    let polys = [V];
    for (const h of cuts){ const next = [];
      for (const poly of polys){ const d = poly.map(q => q.p[1] - h(q.p[2])); if (d.every(x => x >= 0) || d.every(x => x <= 0)){ next.push(poly); continue; }
        const up = [], dn = [];
        for (let i = 0; i < poly.length; i++){ const a = poly[i], b = poly[(i + 1) % poly.length], da = d[i], db = d[(i + 1) % poly.length];
          (da >= 0 ? up : dn).push(a); if ((da > 0 && db < 0) || (da < 0 && db > 0)){ const m = lerp(a, b, da / (da - db)); up.push(m); dn.push(m); } }
        if (up.length >= 3) next.push(up); if (dn.length >= 3) next.push(dn); }
      polys = next; }
    for (const poly of polys){ let cy = 0, cz = 0; for (const q of poly){ cy += q.p[1]; cz += q.p[2]; } cy /= poly.length; cz /= poly.length;
      const col = colAt(cy, cz);
      for (let i = 1; i + 1 < poly.length; i++){ emit(poly[0], col, gloss); emit(poly[i], col, gloss); emit(poly[i + 1], col, gloss); } }
  }
  return {p:op, n:on, c:oc};
}
// which designs a type can wear: a detailed model with topsides has the lines and gloss, the stripe colour where it has a stripe zone;
// a kit model its own stripe (col.stripe) and boot stripe (col.boot)
function designFits(type, k){
  const G = glbHas(type) ? glbLoad(type) : null;
  if (G && G.parts.lod0){ if (k === 'lakk') return true; if (k === 'stripe') return !!(G.parts.lod0.zone && G.parts.lod0.zone.includes(2)); return !!topsides(type); }
  const sp = vesselSpec(type), col = sp && sp.hull && sp.hull.col; if (!col) return false;
  return k === 'ripe' ? !!col.stripe : k === 'vann' ? !!col.boot : false;
}
// a kit model's colours from the paint: the hull, the sheer stripe and the boot stripe (and what a fleet livery sets as it is)
function kitLiv(liv){ const o = {}; if (liv.hull) o.hull = liv.hull; if (liv.ripe) o.stripe = liv.ripe.concat([0.5]); if (liv.vann) o.boot = liv.vann.concat([0.5]);
  for (const k of ['stripe', 'rail', 'boot']) if (liv[k] && !o[k] && Array.isArray(liv[k]) && liv[k].length === 4) o[k] = liv[k]; return o; }
// ---- flags (Malerverkstedet, 07.10.2026): the ensign at the stern as a picture, so any nation and shape can fly. Each flag is drawn here
// from a few shapes (Nordic crosses, stripes, and the few that need their own), the same on every device. Norway's swallow-tailed flag
// is the state's flag (lov om Norges flagg, 1898; regjeringen.no) and is not offered; the Sámi and the Kven flags are. ----
const FLAGS = (() => {
  const nordic = (bg, c1, c2) => (g, W, H) => { g.fillStyle = bg; g.fillRect(0, 0, W, H); const x = W * 0.36, w = H * 0.25; g.fillStyle = c1; g.fillRect(x - w / 2, 0, w, H); g.fillRect(0, H / 2 - w / 2, W, w);
    if (c2){ const w2 = w * 0.5; g.fillStyle = c2; g.fillRect(x - w2 / 2, 0, w2, H); g.fillRect(0, H / 2 - w2 / 2, W, w2); } };
  const hs = (cs, ws) => (g, W, H) => { const t = (ws || cs.map(() => 1)).reduce((a, b) => a + b, 0); let y = 0; cs.forEach((c, i) => { const h = H * (ws ? ws[i] : 1) / t; g.fillStyle = c; g.fillRect(0, y, W, h + 1); y += h; }); };
  const vs = (cs, ws) => (g, W, H) => { const t = (ws || cs.map(() => 1)).reduce((a, b) => a + b, 0); let x = 0; cs.forEach((c, i) => { const w = W * (ws ? ws[i] : 1) / t; g.fillStyle = c; g.fillRect(x, 0, w + 1, H); x += w; }); };
  const disc = (bg, c, r, cx) => (g, W, H) => { g.fillStyle = bg; g.fillRect(0, 0, W, H); g.fillStyle = c; g.beginPath(); g.arc(W * (cx || 0.5), H / 2, H * r, 0, 7); g.fill(); };
  const star = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 10; i++){ const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * 0.4 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.fill(); };
  // the nisse of the Christmas flag, clear outside his figure. Drawn upright, 100 wide and 220 tall, his hands at the top, and laid on his
  // side: his height is the flag's length, so the hands are at the hoist and the boots at the fly (the cloth: view3d/13-instruments.js
  // clothNisse, 1.26 x 0.57 m). Every part has a thin dark edge, so the white of him reads against a light sky too
  const nisse = (g, W, H) => {
    const RED = '#CC1730', DARK = '#8C0F20', FUR = '#F8F5EE', SHADE = '#CFCBC0', EDGE = '#4A0A14';
    g.save(); g.transform(0, H / 100, W / 220, 0, 0, 0); g.lineJoin = 'round';   // (x across him is down the flag, y down him is out along it)
    const part = (c, draw, e) => { g.beginPath(); draw(); g.closePath(); if (e !== 0){ g.lineWidth = e || 3; g.strokeStyle = EDGE; g.stroke(); } g.fillStyle = c; g.fill(); };
    const line = (c, w, draw, cap) => { g.beginPath(); draw(); g.strokeStyle = c; g.lineWidth = w; g.lineCap = cap || 'butt'; g.stroke(); };
    const two = f => { f(x => x); f(x => 100 - x); };   // (the same on both sides of him)
    // trousers and boots
    two(m => { part(RED, () => { g.moveTo(m(49), 146); g.lineTo(m(42), 196); g.lineTo(m(21), 196); g.lineTo(m(22), 140); g.lineTo(m(49), 140); });
      part('#84532E', () => { g.moveTo(m(40), 198); g.lineTo(m(41), 212); g.quadraticCurveTo(m(40), 218, m(33), 218); g.lineTo(m(12), 218); g.quadraticCurveTo(m(3), 216.5, m(5), 209); g.quadraticCurveTo(m(10), 204, m(21), 203); g.lineTo(m(21), 198); });
      part(FUR, () => { g.moveTo(m(45), 190); g.lineTo(m(44), 201); g.lineTo(m(17.5), 201); g.lineTo(m(18), 190); }); });
    // arms, from the shoulders out and up to the pole, the cuffs and the mittens closed round it
    two(m => { const arm = () => { g.moveTo(m(36), 88); g.quadraticCurveTo(m(17), 76, m(15), 46); g.lineTo(m(14), 20); };
      line(EDGE, 21, arm); line(RED, 18, arm); line(DARK, 2, () => { g.moveTo(m(30), 78); g.quadraticCurveTo(m(24), 70, m(22), 56); });
      part('#0E6B41', () => { g.moveTo(m(3), 16); g.lineTo(m(2), 2); g.quadraticCurveTo(m(3), 0, m(6), 0); g.lineTo(m(18), 0); g.quadraticCurveTo(m(24), 1, m(26), 7); g.quadraticCurveTo(m(24), 12, m(20), 11); g.lineTo(m(20), 16); }, 2);
      part(FUR, () => { g.moveTo(m(2), 14); g.lineTo(m(26), 14); g.lineTo(m(26.5), 25); g.lineTo(m(2.5), 25); }); });
    // the coat with its hem, the belt with the buckle
    part(RED, () => { g.moveTo(30, 80); g.quadraticCurveTo(50, 72, 70, 80); g.quadraticCurveTo(79, 104, 80, 140); g.lineTo(20, 140); g.quadraticCurveTo(21, 104, 30, 80); });
    line(DARK, 2, () => { g.moveTo(50, 100); g.lineTo(50, 136); });
    part('#1C1B20', () => { g.moveTo(22, 116); g.lineTo(78, 116); g.lineTo(79, 127); g.lineTo(21, 127); }, 0);
    part('#F2C230', () => { g.rect(42, 113.5, 16, 16); }, 2); part('#1C1B20', () => { g.rect(46, 117.5, 8, 8); }, 0);
    part(FUR, () => { g.moveTo(17, 137); g.lineTo(83, 137); g.quadraticCurveTo(86, 143, 83, 150); g.lineTo(17, 150); g.quadraticCurveTo(14, 143, 17, 137); });
    // the hat between his arms, its tip hanging over to one side with the tassel
    part(RED, () => { g.moveTo(31, 53); g.quadraticCurveTo(32, 28, 47, 19); g.quadraticCurveTo(62, 14, 72, 30); g.lineTo(68, 35); g.quadraticCurveTo(64, 32, 62, 34); g.quadraticCurveTo(68, 42, 69, 53); });
    line(DARK, 2, () => { g.moveTo(62, 34); g.quadraticCurveTo(57, 30, 52, 31); });
    part(FUR, () => { g.arc(70, 36, 6.5, 0, 7); });
    // the face, the beard down over the chest, the moustache and the nose
    part('#F3C39C', () => { g.arc(50, 64, 17, 0, 7); });
    part('#FFFFFF', () => { g.moveTo(32, 62); g.quadraticCurveTo(28, 82, 36, 94); g.quadraticCurveTo(41, 99, 42, 103); g.quadraticCurveTo(47, 104, 50, 110); g.quadraticCurveTo(53, 104, 58, 103); g.quadraticCurveTo(59, 99, 64, 94); g.quadraticCurveTo(72, 82, 68, 62); g.quadraticCurveTo(63, 73, 50, 72); g.quadraticCurveTo(37, 73, 32, 62); });
    two(m => { line(SHADE, 1.8, () => { g.moveTo(m(41), 82); g.quadraticCurveTo(m(42), 92, m(46), 99); }); part('#1C1B20', () => { g.arc(m(43.5), 62, 2.5, 0, 7); }, 0);
      part('#FFFFFF', () => { g.moveTo(50, 71); g.quadraticCurveTo(m(42), 67, m(34), 75); g.quadraticCurveTo(m(42), 81, 50, 76); }, 1.2); });
    part('#E77F6B', () => { g.arc(50, 69, 4.6, 0, 7); }, 1.2);
    part(FUR, () => { g.moveTo(31, 46); g.quadraticCurveTo(50, 41, 69, 46); g.quadraticCurveTo(73, 51, 69, 57); g.quadraticCurveTo(50, 52, 31, 57); g.quadraticCurveTo(27, 51, 31, 46); });
    g.restore(); };
  const uk = (g, W, H) => { g.fillStyle = '#012169'; g.fillRect(0, 0, W, H); g.lineCap = 'butt';
    g.strokeStyle = '#fff'; g.lineWidth = H * 0.2; g.beginPath(); g.moveTo(0, 0); g.lineTo(W, H); g.moveTo(W, 0); g.lineTo(0, H); g.stroke();
    g.strokeStyle = '#C8102E'; g.lineWidth = H * 0.067; g.beginPath(); g.moveTo(0, 0); g.lineTo(W, H); g.moveTo(W, 0); g.lineTo(0, H); g.stroke();
    g.fillStyle = '#fff'; g.fillRect(W / 2 - H * 0.167, 0, H * 0.333, H); g.fillRect(0, H / 2 - H * 0.167, W, H * 0.333);
    g.fillStyle = '#C8102E'; g.fillRect(W / 2 - H * 0.1, 0, H * 0.2, H); g.fillRect(0, H / 2 - H * 0.1, W, H * 0.2); };
  const ensign = (bg, stars) => (g, W, H) => { g.fillStyle = bg; g.fillRect(0, 0, W, H); g.save(); g.beginPath(); g.rect(0, 0, W / 2, H / 2); g.clip(); g.scale(0.5, 0.5); uk(g, W, H); g.restore(); for (const [x, y, r, c] of stars) star(g, W * x, H * y, H * r, c); };
  return {
    NO:['Norge', 'Norway', nordic('#BA0C2F', '#fff', '#00205B')], SE:['Sverige', 'Sweden', nordic('#006AA7', '#FECC00')], DK:['Danmark', 'Denmark', nordic('#C8102E', '#fff')],
    FI:['Finland', 'Finland', nordic('#fff', '#002F6C')], IS:['Island', 'Iceland', nordic('#02529C', '#fff', '#DC1E35')], FO:['Færøyene', 'Faroe Islands', nordic('#fff', '#0065BD', '#EF303E')],
    AX:['Åland', 'Åland', nordic('#0064AD', '#FFD300', '#DA0E15')],
    SAMI:['Sápmi', 'Sápmi', (g, W, H) => { vs(['#D30000', '#007229', '#FFCE00', '#0035AD'], [7, 1, 1, 9])(g, W, H); g.lineWidth = H * 0.07; g.beginPath(); g.arc(W * 0.4, H / 2, H * 0.3, Math.PI / 2, Math.PI * 1.5); g.strokeStyle = '#0035AD'; g.stroke(); g.beginPath(); g.arc(W * 0.4, H / 2, H * 0.3, -Math.PI / 2, Math.PI / 2); g.strokeStyle = '#D30000'; g.stroke(); }],
    KVEN:['Kvener', 'Kvens', (g, W, H) => { hs(['#0058A8', '#fff', '#0058A8'])(g, W, H); g.fillStyle = '#FECB00'; g.beginPath(); g.arc(W * 0.33, H / 2, H * 0.22, 0, 7); g.fill(); }],
    GL:['Grønland', 'Greenland', (g, W, H) => { hs(['#fff', '#C8102E'])(g, W, H); const cx = W * 0.37, r = H * 0.33; g.fillStyle = '#C8102E'; g.beginPath(); g.arc(cx, H / 2, r, Math.PI, 0); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(cx, H / 2, r, 0, Math.PI); g.fill(); }],
    GB:['Storbritannia', 'United Kingdom', uk], IE:['Irland', 'Ireland', vs(['#169B62', '#fff', '#FF883E'])], DE:['Tyskland', 'Germany', hs(['#000', '#DD0000', '#FFCE00'])],
    NL:['Nederland', 'Netherlands', hs(['#AE1C28', '#fff', '#21468B'])], BE:['Belgia', 'Belgium', vs(['#000', '#FAE042', '#ED2939'])], FR:['Frankrike', 'France', vs(['#002395', '#fff', '#ED2939'])],
    ES:['Spania', 'Spain', hs(['#AA151B', '#F1BF00', '#AA151B'], [1, 2, 1])], PT:['Portugal', 'Portugal', (g, W, H) => { vs(['#006600', '#FF0000'], [2, 3])(g, W, H); g.fillStyle = '#FFCC00'; g.beginPath(); g.arc(W * 0.4, H / 2, H * 0.2, 0, 7); g.fill(); }],
    IT:['Italia', 'Italy', vs(['#009246', '#fff', '#CE2B37'])], AT:['Østerrike', 'Austria', hs(['#ED2939', '#fff', '#ED2939'])], CH:['Sveits', 'Switzerland', (g, W, H) => { g.fillStyle = '#D52B1E'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.fillRect(W / 2 - H * 0.09, H * 0.2, H * 0.18, H * 0.6); g.fillRect(W / 2 - H * 0.3, H / 2 - H * 0.09, H * 0.6, H * 0.18); }],
    PL:['Polen', 'Poland', hs(['#fff', '#DC143C'])], EE:['Estland', 'Estonia', hs(['#0072CE', '#000', '#fff'])], LV:['Latvia', 'Latvia', hs(['#9E3039', '#fff', '#9E3039'], [2, 1, 2])], LT:['Litauen', 'Lithuania', hs(['#FDB913', '#006A44', '#C1272D'])],
    UA:['Ukraina', 'Ukraine', hs(['#0057B7', '#FFD700'])], CZ:['Tsjekkia', 'Czechia', (g, W, H) => { hs(['#fff', '#D7141A'])(g, W, H); g.fillStyle = '#11457E'; g.beginPath(); g.moveTo(0, 0); g.lineTo(W * 0.5, H / 2); g.lineTo(0, H); g.fill(); }],
    HU:['Ungarn', 'Hungary', hs(['#CE2939', '#fff', '#477050'])], HR:['Kroatia', 'Croatia', hs(['#FF0000', '#fff', '#171796'])], GR:['Hellas', 'Greece', (g, W, H) => { hs(['#0D5EAF', '#fff', '#0D5EAF', '#fff', '#0D5EAF', '#fff', '#0D5EAF', '#fff', '#0D5EAF'])(g, W, H); g.fillStyle = '#0D5EAF'; g.fillRect(0, 0, H * 5 / 9, H * 5 / 9); g.fillStyle = '#fff'; g.fillRect(H * 2 / 9, 0, H / 9, H * 5 / 9); g.fillRect(0, H * 2 / 9, H * 5 / 9, H / 9); }],
    US:['USA', 'United States', (g, W, H) => { hs(Array.from({length:13}, (_, i) => i % 2 ? '#fff' : '#B22234'))(g, W, H); g.fillStyle = '#3C3B6E'; g.fillRect(0, 0, W * 0.4, H * 7 / 13); for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) star(g, W * 0.4 * (c + 0.5) / 6, H * 7 / 13 * (r + 0.5) / 5, H * 0.03, '#fff'); }],
    CA:['Canada', 'Canada', (g, W, H) => { vs(['#D80621', '#fff', '#D80621'], [1, 2, 1])(g, W, H); g.fillStyle = '#D80621'; const x = W / 2, y = H / 2, s = H * 0.3; g.beginPath(); [[0, -1], [0.18, -0.62], [0.42, -0.72], [0.36, -0.28], [0.72, -0.4], [0.62, -0.1], [0.82, 0.04], [0.42, 0.32], [0.48, 0.5], [0.06, 0.44], [0.06, 0.9], [-0.06, 0.9], [-0.06, 0.44], [-0.48, 0.5], [-0.42, 0.32], [-0.82, 0.04], [-0.62, -0.1], [-0.72, -0.4], [-0.36, -0.28], [-0.42, -0.72], [-0.18, -0.62]].forEach(([a, b]) => g.lineTo(x + a * s, y + b * s)); g.fill(); }],
    JP:['Japan', 'Japan', disc('#fff', '#BC002D', 0.3)], AU:['Australia', 'Australia', ensign('#012169', [[0.25, 0.75, 0.13, '#fff'], [0.75, 0.25, 0.06, '#fff'], [0.85, 0.45, 0.06, '#fff'], [0.75, 0.8, 0.06, '#fff'], [0.65, 0.42, 0.06, '#fff']])],
    NZ:['New Zealand', 'New Zealand', ensign('#012169', [[0.75, 0.25, 0.07, '#C8102E'], [0.85, 0.45, 0.07, '#C8102E'], [0.75, 0.75, 0.07, '#C8102E'], [0.65, 0.48, 0.07, '#C8102E']])],
    CL:['Chile', 'Chile', (g, W, H) => { hs(['#fff', '#D52B1E'])(g, W, H); g.fillStyle = '#0039A6'; g.fillRect(0, 0, H / 2, H / 2); star(g, H / 4, H / 4, H * 0.12, '#fff'); }],
    AR:['Argentina', 'Argentina', (g, W, H) => { hs(['#74ACDF', '#fff', '#74ACDF'])(g, W, H); g.fillStyle = '#F6B40E'; g.beginPath(); g.arc(W / 2, H / 2, H * 0.1, 0, 7); g.fill(); }],
    BR:['Brasil', 'Brazil', (g, W, H) => { g.fillStyle = '#009C3B'; g.fillRect(0, 0, W, H); g.fillStyle = '#FFDF00'; g.beginPath(); g.moveTo(W / 2, H * 0.1); g.lineTo(W * 0.92, H / 2); g.lineTo(W / 2, H * 0.9); g.lineTo(W * 0.08, H / 2); g.fill(); g.fillStyle = '#002776'; g.beginPath(); g.arc(W / 2, H / 2, H * 0.22, 0, 7); g.fill(); }],
    ZA:['Sør-Afrika', 'South Africa', (g, W, H) => { hs(['#E03C31', '#001489'])(g, W, H); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, 0); g.lineTo(W * 0.45, H * 0.42); g.lineTo(W, H * 0.42); g.lineTo(W, H * 0.58); g.lineTo(W * 0.45, H * 0.58); g.lineTo(0, H); g.fill(); g.fillStyle = '#007749'; g.beginPath(); g.moveTo(0, H * 0.1); g.lineTo(W * 0.4, H * 0.45); g.lineTo(W, H * 0.45); g.lineTo(W, H * 0.55); g.lineTo(W * 0.4, H * 0.55); g.lineTo(0, H * 0.9); g.fill(); g.fillStyle = '#000'; g.beginPath(); g.moveTo(0, H * 0.22); g.lineTo(W * 0.3, H / 2); g.lineTo(0, H * 0.78); g.fill(); }],
    KR:['Sør-Korea', 'South Korea', (g, W, H) => { g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.fillStyle = '#CD2E3A'; g.beginPath(); g.arc(W / 2, H / 2, H * 0.25, Math.PI, 0); g.fill(); g.fillStyle = '#0047A0'; g.beginPath(); g.arc(W / 2, H / 2, H * 0.25, 0, Math.PI); g.fill(); }],
    IN:['India', 'India', (g, W, H) => { hs(['#FF9933', '#fff', '#138808'])(g, W, H); g.strokeStyle = '#000080'; g.lineWidth = H * 0.02; g.beginPath(); g.arc(W / 2, H / 2, H * 0.12, 0, 7); g.stroke(); }],
    PH:['Filippinene', 'Philippines', (g, W, H) => { hs(['#0038A8', '#CE1126'])(g, W, H); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, 0); g.lineTo(W * 0.43, H / 2); g.lineTo(0, H); g.fill(); g.fillStyle = '#FCD116'; g.beginPath(); g.arc(W * 0.15, H / 2, H * 0.08, 0, 7); g.fill(); }],
    TH:['Thailand', 'Thailand', hs(['#A51931', '#F4F5F8', '#2D2A4A', '#F4F5F8', '#A51931'], [1, 1, 2, 1, 1])], VN:['Vietnam', 'Vietnam', (g, W, H) => { g.fillStyle = '#DA251D'; g.fillRect(0, 0, W, H); star(g, W / 2, H / 2, H * 0.3, '#FFFF00'); }],
    TR:['Tyrkia', 'Türkiye', (g, W, H) => { g.fillStyle = '#E30A17'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.beginPath(); g.arc(W * 0.38, H / 2, H * 0.25, 0, 7); g.fill(); g.fillStyle = '#E30A17'; g.beginPath(); g.arc(W * 0.42, H / 2, H * 0.2, 0, 7); g.fill(); star(g, W * 0.56, H / 2, H * 0.1, '#fff'); }],
    SO:['Somalia', 'Somalia', (g, W, H) => { g.fillStyle = '#4189DD'; g.fillRect(0, 0, W, H); star(g, W / 2, H / 2, H * 0.25, '#fff'); }],
    ER:['Eritrea', 'Eritrea', (g, W, H) => { hs(['#12AD2B', '#4189DD'])(g, W, H); g.fillStyle = '#EA0437'; g.beginPath(); g.moveTo(0, 0); g.lineTo(W, H / 2); g.lineTo(0, H); g.fill(); }],
    SY:['Syria', 'Syria', (g, W, H) => { hs(['#CE1126', '#fff', '#000'])(g, W, H); star(g, W * 0.38, H / 2, H * 0.1, '#007A3D'); star(g, W * 0.62, H / 2, H * 0.1, '#007A3D'); }],
    PK:['Pakistan', 'Pakistan', (g, W, H) => { vs(['#fff', '#01411C'], [1, 3])(g, W, H); g.fillStyle = '#fff'; g.beginPath(); g.arc(W * 0.6, H / 2, H * 0.24, 0, 7); g.fill(); g.fillStyle = '#01411C'; g.beginPath(); g.arc(W * 0.64, H * 0.45, H * 0.2, 0, 7); g.fill(); }],
    CN:['Kina', 'China', (g, W, H) => { g.fillStyle = '#EE1C25'; g.fillRect(0, 0, W, H); star(g, W * 0.17, H * 0.27, H * 0.15, '#FFFF00'); for (const [x, y] of [[0.33, 0.1], [0.4, 0.2], [0.4, 0.35], [0.33, 0.45]]) star(g, W * x, H * y, H * 0.05, '#FFFF00'); }],
    // the Christmas flag (steg 271): no nation's, won in the calendar and never sold. A fourth part says what is its own: the thing the
    // account must have to fly it (flagOwn; not the flags, des_flagg) and the one shape it has (flagOf). A nisse cut out of the cloth
    // (Jonas 22.12.2026: «et flagg som er formet som en nisse som henger med bare hendene i flaggstang og flagrer i vinden … en utklipt
    // nisse»; a pennant before that), hanging on to the pole by his hands
    JUL:['Juleflagget', 'The Christmas flag', nisse, {own:'julflagg', shape:'nisse'}]};
})();
// ---- the company logo (Malerverkstedet, 07.10.2026): made here from a sign, initials and two colours, or the player's own picture
// (ui/10j-paint.js, supabase/migrations/20261007110000_logos.sql). On the hull midships, and on the house flag ('LOGO'). ----
const LOGOSYM = {
  anker:(g, c) => { g.strokeStyle = c; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(128, 50); g.lineTo(128, 200); g.moveTo(90, 80); g.lineTo(166, 80);
    g.moveTo(60, 150); g.quadraticCurveTo(70, 205, 128, 205); g.quadraticCurveTo(186, 205, 196, 150); g.stroke(); g.beginPath(); g.arc(128, 40, 14, 0, 7); g.stroke(); },
  fisk:(g, c) => { g.fillStyle = c; g.beginPath(); g.moveTo(40, 128); g.quadraticCurveTo(110, 60, 180, 128); g.quadraticCurveTo(110, 196, 40, 128); g.fill(); g.beginPath(); g.moveTo(170, 128); g.lineTo(220, 92); g.lineTo(220, 164); g.fill(); },
  bolge:(g, c) => { g.strokeStyle = c; g.lineWidth = 16; g.lineCap = 'round'; for (const y of [96, 136, 176]){ g.beginPath(); g.moveTo(36, y); for (let x = 36; x <= 220; x += 46) g.quadraticCurveTo(x + 11, y - 22, x + 23, y), g.quadraticCurveTo(x + 34, y + 22, x + 46, y); g.stroke(); } },
  stjerne:(g, c) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 10; i++){ const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 40 : 96; g.lineTo(128 + Math.cos(a) * r, 132 + Math.sin(a) * r); } g.fill(); },
  ring:(g, c) => { g.strokeStyle = c; g.lineWidth = 22; g.beginPath(); g.arc(128, 128, 82, 0, 7); g.stroke(); },
  kompass:(g, c) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 8; i++){ const a = -Math.PI / 2 + i * Math.PI / 4, r = i % 2 ? 34 : 104; g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.fill(); }};
// a logo on a 256 × 256 canvas: the made one (sign, letters, colours) or the picture (an Image)
function logoCanvas(cv, L, img){
  const g = cv.getContext('2d'), W = cv.width; g.clearRect(0, 0, W, W); if (!L) return; g.save(); g.scale(W / 256, W / 256);
  if (L.kind === 'u'){ if (img && img.complete && img.naturalWidth){ const k = Math.min(256 / img.naturalWidth, 256 / img.naturalHeight), w = img.naturalWidth * k, h = img.naturalHeight * k; g.drawImage(img, (256 - w) / 2, (256 - h) / 2, w, h); } g.restore(); return; }
  const c1 = palRGB(L.c1) || [0.08, 0.16, 0.3], c2 = palRGB(L.c2) || [0.93, 0.94, 0.93], css = c => 'rgb(' + c.map(v => Math.round(v * 255)).join(',') + ')';
  g.fillStyle = css(c1); g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill();
  (LOGOSYM[L.sym] || LOGOSYM.anker)(g, css(c2));
  const t = String(L.txt || '').slice(0, 3); if (t){ g.fillStyle = css(c2); g.strokeStyle = css(c1); g.lineWidth = 8; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 ' + (t.length > 2 ? 64 : 80) + 'px Georgia, serif'; g.strokeText(t, 128, 136); g.fillText(t, 128, 136); }
  g.restore();
}
// the logo's place on the hull: a square midships, as tall as the topsides allow (at most 0.06 L + 0.3 m, 1.6 m). Where that finds no
// place (07.11.2026: on the ringnotbåt the hull's blue also runs along the rails and the lists on the house, so the top at midships was
// the house's and the logo was never drawn on her), the square stands on the band of hull paint itself (sideStrip's band), on each side
// in the middle of the stretch nearest midships (within 0.35–0.65 of the length) where the hull is bare a quarter of its height round it
// (stripBare: her portholes and outlets are real holes, and not the same on both sides), the paint under it is the hull's own and even,
// and it is clear of the name, the registration mark and the call sign
const LOGOSTRIP = {};
function logoStrips(type){
  if (type in LOGOSTRIP) return LOGOSTRIP[type];
  const V = VESSELS[type] || {len:10}, h = Math.min(1.6, 0.06 * V.len + 0.3);
  // (a model that says where the logo stands, geo.logos: [starboard, port] as below. The snow crab boat's side has a bare place only between
  // her two rubbing strakes, 24.12.2026)
  { const own = vesselModel(type) && vesselModel(type).geo.logos; if (own) return LOGOSTRIP[type] = own; }
  const st = sideStrip(type, 0.5, h, 1) || sideStrip(type, 0.42, h, 1); if (!vesselModel(type) || st && !glbHas(type)) return LOGOSTRIP[type] = st;
  const box = s => { const P = s[0].concat(s[1]), z = P.map(p => p[2]), y = P.map(p => p[1]); return [Math.min(...z), Math.max(...z), Math.min(...y), Math.max(...y)]; };
  const others = [nameStrips(type), markStrips(type), callStrips(type)].filter(Boolean).flat().map(box);
  const ok = s => { const a = box(s); if (others.some(b => a[0] < b[1] + 0.1 && a[1] > b[0] - 0.1 && a[2] < b[3] && a[3] > b[2])) return false;
    if (!glbHas(type)) return true; if (stripBare(type, s)) return false; const p = stripPaint(type, s); return !!p && p.even >= 0.9 && p.zone1 >= 0.6; };
  // (24.12.2026: a first place across a stripe or over an outlet gives way to the band too, where the band has room for a logo of 0.9 m:
  // the ringnotbåt's white stripe runs through the square; a lower band keeps the bigger logo it had)
  const tall = s => { const a = box(s); return a[3] - a[2] >= 0.9; };
  if (st && st.every(ok)) return LOGOSTRIP[type] = st;
  // (in hundredths of the length) the bare place nearest midships on each side, then the middle of the bare stretch it lies in, so the
  // logo stands as far from the portholes on either hand (the first try stood 0.5 m from one group and 1.6 m from the next)
  const S = {}, at = j => j in S ? S[j] : (S[j] = sideStrip(type, j / 100, h, 1, 0, true));
  const out = [0, 1].map(i => { const good = j => j >= 35 && j <= 65 && !!at(j) && (!st || tall(at(j)[i])) && ok(at(j)[i]);
    let j0 = null; for (let d = 0; d <= 15 && j0 === null; d++) for (const j of d ? [50 + d, 50 - d] : [50]) if (j0 === null && good(j)) j0 = j;
    if (j0 === null) return null; let a = j0, b = j0; while (good(a - 1)) a--; while (good(b + 1)) b++;
    return at(Math.round((a + b) / 2))[i]; });
  return LOGOSTRIP[type] = out[0] && out[1] ? out : st;
}
// how many of a detailed model's triangles lie off the bare hull under a strip or within a quarter of its height round it: sunk into the
// hull (a porthole's glass and frame, an outlet: the openings are real holes in the models) or standing out from it (a strake, a
// fitting), from 2 cm to 40 cm in or 50 cm out. One side's strip, its rows [B, T] as stripProud takes them
const BARE = {};
function stripBare(type, st){
  if (!(type in BARE)){ const G = glbHas(type) ? glbLoad(type) : null, P = G && G.parts.lod0, c = [], w = 0.25 * ((VESSELS[type] || {}).beam || 2);
    if (P) for (let q = 0; q + 9 <= P.p.length; q += 9){ const x = (P.p[q] + P.p[q + 3] + P.p[q + 6]) / 3; if (Math.abs(x) > w) c.push(x, (P.p[q + 1] + P.p[q + 4] + P.p[q + 7]) / 3, (P.p[q + 2] + P.p[q + 5] + P.p[q + 8]) / 3); }
    BARE[type] = c; }
  const c = BARE[type], [B, T] = st, sx = B[0][0] < 0 ? -1 : 1, N = B.length - 1, za = B[0][2], zb = B[N][2], m = (T[0][1] - B[0][1]) / 4;
  const off = 0.01 + 0.0006 * (VESSELS[type] || {len:10}).len, z0 = Math.min(za, zb) - m, z1 = Math.max(za, zb) + m; let n = 0;
  for (let k = 0; k < c.length; k += 3){
    const x = sx * c[k], z = c[k + 2]; if (x <= 0 || z < z0 || z > z1) continue;
    const i = Math.max(0, Math.min(N, Math.round((z - za) / (zb - za) * N))), b = B[i], t = T[i], y = c[k + 1]; if (y < b[1] - m || y > t[1] + m) continue;
    const f = Math.max(0, Math.min(1, (y - b[1]) / (t[1] - b[1]))), d = sx * (b[0] + (t[0] - b[0]) * f) - off - x;   // how far in from the hull
    if ((d > 0.02 && d < 0.4) || (d < -0.02 && d > -0.5)) n++;
  }
  return n;
}
// the logo as it goes to the others: 'g.anker.JH.marine.hvit' (made) or 'u.3' (a picture, fetched by the player's id and version)
function logoStr(L){ if (!L) return ''; if (L.kind === 'u') return L.ver ? 'u.' + (L.ver | 0) : ''; return 'g.' + (LOGOSYM[L.sym] ? L.sym : 'anker') + '.' + MARKENC(String(L.txt || '').toUpperCase().replace(/[^A-ZÆØÅ]/g, '').slice(0, 3)) + '.' + (palRGB(L.c1) ? L.c1 : 'marine') + '.' + (palRGB(L.c2) ? L.c2 : 'hvit'); }
function logoParse(s){ const m = /(?:^|;)l:([^;]+)/.exec(String(s || '')); if (!m) return null; const a = m[1].split('.');
  if (a[0] === 'u') return {kind:'u', ver:+a[1] || 0}; if (a[0] !== 'g') return null; return {kind:'g', sym:LOGOSYM[a[1]] ? a[1] : 'anker', txt:MARKDEC(a[2] || ''), c1:a[3], c2:a[4]}; }
const FLAGSHAPES = ['rekt', 'vimpel', 'splitt'];
// a flag on a canvas: its picture in the shape (outside the shape stays clear, which the 3D view leaves out)
function flagCanvas(cv, code, shape, logo){
  if (code === 'LOGO' && logo){ const g = cv.getContext('2d'), W = cv.width, H = cv.height; g.clearRect(0, 0, W, H); g.save(); g.beginPath();
    if (shape === 'vimpel'){ g.moveTo(0, 0); g.lineTo(W, H * 0.42); g.lineTo(W, H * 0.58); g.lineTo(0, H); } else if (shape === 'splitt'){ g.moveTo(0, 0); g.lineTo(W, 0); g.lineTo(W * 0.72, H / 2); g.lineTo(W, H); g.lineTo(0, H); } else g.rect(0, 0, W, H);
    g.closePath(); g.clip(); g.fillStyle = '#f4f4f0'; g.fillRect(0, 0, W, H); const sz = H * 0.86; g.drawImage(logo, (shape === 'vimpel' ? W * 0.08 : W / 2 - sz / 2), (H - sz) / 2, sz, sz); g.restore(); return; }   // the house flag
  const F = FLAGS[code] || FLAGS.NO, g = cv.getContext('2d'), W = cv.width, H = cv.height; g.clearRect(0, 0, W, H);
  if (code === 'NO' && shape === 'splitt') shape = 'rekt';   // the state's flag is not for others (lov om Norges flagg)
  g.save(); g.beginPath();
  if (shape === 'vimpel'){ g.moveTo(0, 0); g.lineTo(W, H * 0.42); g.lineTo(W, H * 0.58); g.lineTo(0, H); }
  else if (shape === 'splitt'){ g.moveTo(0, 0); g.lineTo(W, 0); g.lineTo(W * 0.72, H / 2); g.lineTo(W, H); g.lineTo(0, H); }
  else g.rect(0, 0, W, H);
  g.closePath(); g.clip(); F[2](g, W, H); g.restore();
}
function flagOf(L){ const f = L && L.flag || {}, c = FLAGS[f.c] || f.c === 'LOGO' ? f.c : 'NO', X = FLAGS[c] && FLAGS[c][3]; return {code:c, shape:(X && X.shape) || (FLAGSHAPES.includes(f.s) ? f.s : 'rekt')}; }   // (a flag with one shape of its own flies in that)
// what the account must have to fly a flag: the logo for the house flag, a won flag's own thing (the Christmas flag), else the flags
const flagOwn = c => c === 'LOGO' ? 'logo' : (FLAGS[c] && FLAGS[c][3] && FLAGS[c][3].own) || 'flagg';
// ---- the boat's name on her hull (Jonas 07.10.2026: «Pass på at båtnavnet vises godt på skroget på alle båtene»): a strip on each side
// forward, on the hull's own surface, found from the model: the hull's triangles (a detailed model's paint zone 1, a kit model's hull)
// that face out to starboard are cut at each station, which gives the topsides' top and bottom there and the hull's breadth at any
// height. The strip is as tall as the topsides allow (at most 0.025 L + 5 cm, 16 cm to 90 cm), a quarter of it below the top, and four
// times as long as it is tall, so the 512 × 128 name reads undistorted; its middle is a quarter of the hull's length from the stem
// (the registration mark gets the stem's end). Like the skiff's anchors (texStrip): stern to bow on starboard, bow to stern on port.
// A model with its own name anchors (tools/boats) keeps them. ----
const NAMESTRIP = {};
// the hull's triangles that face out to starboard (their normals' sideways part over 0.35; the inside of a bulwark faces the other way)
function hullTris(type){
  const G = glbHas(type) ? glbLoad(type) : null, out = [], m = G ? null : vesselModel(type);
  // (the near model peeked, not kept: the fleet's liveries ask for the topsides of a type it never draws near, glbDesign, 05.11.2026)
  const P = G ? glbPeek(G, 'lod0') : m ? m.o : null, n = G ? (P && P.p.length) : m && m.hullN; if (!P || !n || (G && !P.zone)) return out;
  for (let v = 0; v * 3 + 9 <= n; v += 3){
    if (G && !(P.zone[v] === 1 && P.zone[v + 1] === 1 && P.zone[v + 2] === 1)) continue;
    const t = Array.prototype.slice.call(P.p, v * 3, v * 3 + 9); if (t[0] + t[3] + t[6] <= 0) continue;   // (plain: HULLT keeps them)
    const nx = (P.n[v * 3] + P.n[v * 3 + 3] + P.n[v * 3 + 6]) / 3, nl = Math.hypot(nx, (P.n[v * 3 + 1] + P.n[v * 3 + 4] + P.n[v * 3 + 7]) / 3, (P.n[v * 3 + 2] + P.n[v * 3 + 5] + P.n[v * 3 + 8]) / 3) || 1;
    if (nx / nl > 0.35) out.push(t);
  }
  return out;
}
const HULLT = {};
// a strip on each side at a share of the length from the stem (frac), at most hMax tall, aspect times as long as tall, its top a quarter
// of its height under the hull's top (and drop metres lower). With band, the top and the bottom are those of the band of hull paint the
// strip stands on, unbroken (gaps under 2 cm closed): the tallest at frac, then at each station the one round its middle there. Where
// the hull's paint also runs along the rails and the lists high up on the house (the ringnotbåt's blue), the plain top is the house's
function sideStrip(type, frac, hMax, aspect, drop, band){
  const m = vesselModel(type); if (!m) return null;
  // the hull's triangles once a type: the name's search tries many strips (nameStrips)
  const T = HULLT[type] || hullTris(type); if (T.length < 8) return null; HULLT[type] = T;
  let z0 = Infinity, z1 = -Infinity; for (const t of T) for (const k of [2, 5, 8]){ z0 = Math.min(z0, t[k]); z1 = Math.max(z1, t[k]); }
  // the hull cut at station z: segments [y, x, y, x]
  const cut = (z, U) => { const seg = [];
    for (const t of U || T){ const pts = [];
      for (const [a, b] of [[0, 3], [3, 6], [6, 0]]){ const za = t[a + 2], zb = t[b + 2]; if ((za - z) * (zb - z) > 0 || za === zb) continue; const f = (z - za) / (zb - za); pts.push(t[a + 1] + (t[b + 1] - t[a + 1]) * f, t[a] + (t[b] - t[a]) * f); }
      if (pts.length >= 4) seg.push(pts.slice(0, 4)); }
    return seg; };
  const top = sg => Math.max(...sg.map(q => Math.max(q[0], q[2]))), bot = sg => Math.min(...sg.map(q => Math.min(q[0], q[2])));
  // the breadth at height y; across a small gap in the surface (a scupper, a port) the nearest edge within 40 cm stands in
  const xAt = (sg, y) => { let x = -1, gd = 0.4, gx = -1;
    for (const q of sg){ const lo = Math.min(q[0], q[2]), hi = Math.max(q[0], q[2]);
      if (y < lo - 1e-4 || y > hi + 1e-4){ for (const k of [0, 2]){ const d = Math.abs(q[k] - y); if (d < gd){ gd = d; gx = q[k + 1]; } } continue; }
      const f = hi - lo < 1e-6 ? 0.5 : (y - q[0]) / (q[2] - q[0]); x = Math.max(x, q[1] + (q[3] - q[1]) * f); }
    return x >= 0 ? x : gx; };
  // (band) the cut's runs of paint up the side [bottom, top]
  const runs = sg => { const r = sg.map(q => [Math.min(q[0], q[2]), Math.max(q[0], q[2])]).sort((a, b) => a[0] - b[0]), out = [];
    for (const q of r){ const l = out[out.length - 1]; if (l && q[0] <= l[1] + 0.02) l[1] = Math.max(l[1], q[1]); else out.push(q); } return out; };
  const L = z1 - z0, V = VESSELS[type] || {len:L}, mid = z0 + frac * L;
  const s0 = cut(mid); if (!s0.length) return null;
  let lim = sg => [bot(sg), top(sg)];
  if (band){ const r0 = runs(s0).reduce((a, q) => q[1] - q[0] > a[1] - a[0] ? q : a), yc = (r0[0] + r0[1]) / 2; lim = sg => runs(sg).find(q => q[0] <= yc && q[1] >= yc); }
  const l0 = lim(s0), h = Math.min(hMax, (l0[1] - Math.max(0.05, l0[0])) * 0.6); if (h < 0.08) return null;
  const len = aspect * h, off = 0.01 + 0.0006 * V.len, N = 12, B = [], Tp = [];
  // the stations cut only the triangles along the strip (the same segments in the same order, in a fraction of the time: the name's and
  // the logo's searches cut hundreds of strips)
  const Ts = T.filter(t => Math.max(t[2], t[5], t[8]) >= mid - len / 2 - 1e-3 && Math.min(t[2], t[5], t[8]) <= mid + len / 2 + 1e-3);
  const S = [];
  for (let i = 0; i <= N; i++){ const z = mid - len / 2 + len * i / N, sg = cut(z, Ts); if (!sg.length) return null; const l = lim(sg); if (!l) return null; S.push({z, sg, bot:l[0], top:l[1]}); }
  // where the side's top leaps between two stations, at a shelter's or a wheelhouse's end, letters go on along the lower rail: the aft end of
  // the mark was drawn three metres up the wall on the 15 m coastal boat and the new fast sjark (28.12.2026)
  if (aspect > 1) for (const d of [1, -1]) for (let i = d > 0 ? 1 : N - 1; i >= 0 && i <= N; i += d){
    const a = S[i - d].top, b = S[i - 2 * d]; if (S[i].top - a > len / N + 0.02) S[i].top = a + (b ? a - b.top : 0); }
  for (const s of S){
    const yT = s.top - h * 0.25 - (drop || 0), yB = yT - h, xT = xAt(s.sg, yT), xB = xAt(s.sg, yB); if (xT < 0 || xB < 0 || yB < s.bot - 1e-3) return null;
    B.push([xB + off, yB, s.z]); Tp.push([xT + off, yT, s.z]);
  }
  // the bow is at -z and starboard at +x: seen from starboard the bow is on the right, so the text runs stern to bow there and bow to
  // stern on port (the rows ran the other way, and the mark, the name and the logo read mirrored on both sides: tilbakemelding #26)
  const port = a => a.map(p => [-p[0], p[1], p[2]]);
  return [[B.slice().reverse(), Tp.slice().reverse()], [port(B), port(Tp)]];
}
function nameStrips(type){
  if (type in NAMESTRIP) return NAMESTRIP[type];
  const m = vesselModel(type); if (!m) return NAMESTRIP[type] = null;
  const zr = st => { const z = st[0][0].map(p => p[2]); return [Math.min(...z), Math.max(...z)]; }, mk = markStrips(type), mz = mk && zr(mk);
  // a strip's box on its side of the hull, and whether it lies on the registration mark (along the hull and in height, the same side)
  const box = s => { const P = s[0].concat(s[1]); return {sd:Math.sign(P.reduce((a, p) => a + p[0], 0)), y0:Math.min(...P.map(p => p[1])), y1:Math.max(...P.map(p => p[1])), z0:Math.min(...P.map(p => p[2])), z1:Math.max(...P.map(p => p[2]))}; };
  const onMark = st => !!mk && st.some(s => { const a = box(s); return mk.some(k => { const b = box(k); return a.sd === b.sd && a.z0 < b.z1 + 0.05 && a.z1 > b.z0 - 0.05 && Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) > 0.08; }); });   // (strips that only touch at their margins keep their places)
  // a model's own name boards, unless those along the bows lie where the mark must stand (on both bows, as the marking rules ask):
  // then the name takes a place aft of it as on the other boats, and the transom keeps the model's board (tilbakemelding #76: on the
  // havsjark the name and the mark were painted over each other)
  const own = m.geo && m.geo.names;
  if (own && !onMark(own)) return NAMESTRIP[type] = own;
  const V = VESSELS[type] || {len:10}, h = Math.min(0.9, Math.max(0.16, 0.025 * V.len + 0.05)), keep = own ? own.filter(s => { const b = box(s); return b.z1 - b.z0 < 0.05; }) : [];
  // a quarter of the length from the stem, or the nearest place along the side where nothing stands proud of the hull in front of the
  // letters, smaller if it must (down to six tenths), and clear of the registration mark (the aft porthole of the Havsjark sat in the middle of the
  // name, tilbakemelding #51); where no place is clear, the quarter as before
  const first = sideStrip(type, 0.25, h, 4); if (!first) return NAMESTRIP[type] = own || null;
  if (!stripProud(type, first[0]) && !onMark(first)) return NAMESTRIP[type] = first.concat(keep);
  // a strip's stretch along the hull is known before it is cut (sideStrip's mid and len): the places where something stands out at the
  // name's height anyway are skipped without cutting (the wooden boat's strakes run her whole length)
  const T = HULLT[type]; let z0 = Infinity, z1 = -Infinity; for (const t of T) for (const k of [2, 5, 8]){ z0 = Math.min(z0, t[k]); z1 = Math.max(z1, t[k]); }
  const [B0, T0] = first[0], y0 = Math.min(...B0.map(p => p[1])) - 0.1, y1 = Math.max(...T0.map(p => p[1])) + 0.1, x0 = 0.5 * Math.min(...B0.map(p => p[0]));
  const pc = PROUD[type], busy = []; for (let k = 0; k < pc.length; k += 3) if (pc[k] > x0 && pc[k + 1] > y0 && pc[k + 1] < y1) busy.push(pc[k + 2]);
  for (const hh of [h, h * 0.8, h * 0.6]) for (let d = 0.01; d <= 0.25; d += 0.01) for (const f of [0.25 + d, 0.25 - d]){
    const a = z0 + f * (z1 - z0) - 2 * hh, b = a + 4 * hh; if (mz && a < mz[1] + 0.1 && b > mz[0] - 0.1) continue;
    let n = 0; for (const z of busy) if (z > a && z < b) n++; if (n > 40) continue;
    const st = sideStrip(type, f, hh, 4); if (!st) continue;
    const z = zr(st); if (mz && z[0] < mz[1] + 0.1 && z[1] > mz[0] - 0.1) continue;
    if (!stripProud(type, st[0])) return NAMESTRIP[type] = st.concat(keep);
  }
  return NAMESTRIP[type] = own || first;
}
// how many of a detailed model's triangles that face out to its side stand proud of the hull under a strip (a porthole's rim, a
// fender, a step, a hawse pipe's rim; the strip floats off above the hull by sideStrip's off): the strip's rows [B, T] from sideStrip,
// starboard or port (the port side's candidates are kept mirrored to starboard); a kit's hull has nothing on its side
const PROUD = {}, PROUDB = {};
function stripProud(type, st){
  if (!(type in PROUD)){
    // the candidates once a type: the centres of the triangles off the hull's paint zone that face out to a side
    const G = glbHas(type) ? glbLoad(type) : null, P = G && G.parts.lod0, c = [], cb = [];
    if (P && P.zone) for (let v = 0; v * 3 + 9 <= P.p.length; v += 3){
      if (P.zone[v] === 1) continue; const q = v * 3, x = (P.p[q] + P.p[q + 3] + P.p[q + 6]) / 3, nx = P.n[q] + P.n[q + 3] + P.n[q + 6];
      if (x > 0 && nx >= 0.9) c.push(x, (P.p[q + 1] + P.p[q + 4] + P.p[q + 7]) / 3, (P.p[q + 2] + P.p[q + 5] + P.p[q + 8]) / 3);
      else if (x < 0 && nx <= -0.9) cb.push(-x, (P.p[q + 1] + P.p[q + 4] + P.p[q + 7]) / 3, (P.p[q + 2] + P.p[q + 5] + P.p[q + 8]) / 3);
    }
    PROUD[type] = c; PROUDB[type] = cb;
  }
  const port = st[0][0][0] < 0, c = port ? PROUDB[type] : PROUD[type], [B, T] = port ? st.map(r => r.map(p => [-p[0], p[1], p[2]])) : st;
  const off = 0.01 + 0.0006 * (VESSELS[type] || {len:10}).len, N = B.length - 1, za = B[0][2], zb = B[N][2], z0 = Math.min(za, zb), z1 = Math.max(za, zb); let n = 0;
  for (let k = 0; k < c.length; k += 3){
    const x = c[k], y = c[k + 1], z = c[k + 2]; if (z < z0 || z > z1) continue;
    const i = Math.round((z - za) / (zb - za) * N), b = B[i], t = T[i]; if (y < b[1] || y > t[1]) continue;
    if (x > b[0] + (t[0] - b[0]) * (y - b[1]) / (t[1] - b[1]) - off + 0.004) n++;
  }
  return n;
}
// the paint under a strip on one side: the mean colour of the model's triangles there, how much of it is the hull's own paint (zone
// 1, the colour the player paints) and how even it is (the share on the same side of mid-grey as the mean: a strip across a dark stripe
// on a white hull is uneven, tilbakemelding: the mark half on the plastsjark's blue band and wholly on the snekke's)
function stripPaint(type, st){
  const G = glbHas(type) ? glbLoad(type) : null, P = G && G.parts.lod0; if (!P || !P.zone || !P.c) return null;
  const port = st[0][0][0] < 0, [B, T] = port ? st.map(r => r.map(p => [-p[0], p[1], p[2]])) : st, N = B.length - 1, za = B[0][2], zb = B[N][2], z0 = Math.min(za, zb), z1 = Math.max(za, zb);
  // each face counts by its area (28.12.2026): four screw heads have as many triangles as the plate they hold, and the plastic sjark's black
  // plate read as half grey
  const L = [], a = [0, 0, 0], E = (q, i, j) => P.p[q + i + 3 * j] - P.p[q + i]; let z1n = 0, z2n = 0, z3n = 0, W = 0;
  for (let v = 0; v * 3 + 9 <= P.p.length; v += 3){
    const q = v * 3, sx = port ? -1 : 1, x = sx * (P.p[q] + P.p[q + 3] + P.p[q + 6]) / 3, nx = sx * (P.n[q] + P.n[q + 3] + P.n[q + 6]) / 3; if (x <= 0 || nx < 0.4) continue;
    const y = (P.p[q + 1] + P.p[q + 4] + P.p[q + 7]) / 3, z = (P.p[q + 2] + P.p[q + 5] + P.p[q + 8]) / 3; if (z < z0 || z > z1) continue;
    const i = Math.round((z - za) / (zb - za) * N), b = B[i], t = T[i]; if (y < b[1] || y > t[1] || x < b[0] - 0.2) continue;
    const ao = Math.max(0.05, P.ao[v]), c = [0, 1, 2].map(k => P.c[v * 4 + k] / ao), lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2];
    const w = Math.hypot(E(q, 1, 1) * E(q, 2, 2) - E(q, 2, 1) * E(q, 1, 2), E(q, 2, 1) * E(q, 0, 2) - E(q, 0, 1) * E(q, 2, 2), E(q, 0, 1) * E(q, 1, 2) - E(q, 1, 1) * E(q, 0, 2)) / 2;
    for (let k = 0; k < 3; k++) a[k] += c[k] * w; W += w; L.push([lum, w]); if (P.zone[v] === 1) z1n += w; else if (P.zone[v] === 2) z2n += w; else if (P.zone[v] === 3) z3n += w;
  }
  // (29.12.2026) a strip inside a big face has no face's middle in it (the 15 m boat's mark on her white topside; the letters then came
  // out light on white, by the hull's red): the outermost face behind fifteen points of the strip says it
  if (L.length < 3){ L.length = 0; a.fill(0); W = z1n = z2n = z3n = 0; const mix = (p, q, k) => p + (q - p) * k;
    for (const f of [0, 0.25, 0.5, 0.75, 1]) for (const g of [0.2, 0.5, 0.8]){
      const i = Math.min(N - 1, Math.floor(f * N)), k = f * N - i, m = j => mix(mix(B[i][j], B[i + 1][j], k), mix(T[i][j], T[i + 1][j], k), g), x = m(0), y = m(1), z = m(2); let at = -1, ax = x - 0.2;
      for (let v = 0; v * 3 + 9 <= P.p.length; v += 3){
        const q = v * 3, sx = port ? -1 : 1; if (Math.min(P.p[q + 2], P.p[q + 5], P.p[q + 8]) > z || Math.max(P.p[q + 2], P.p[q + 5], P.p[q + 8]) < z || Math.min(P.p[q + 1], P.p[q + 4], P.p[q + 7]) > y || Math.max(P.p[q + 1], P.p[q + 4], P.p[q + 7]) < y) continue;
        const y1 = E(q, 1, 1), z1 = E(q, 2, 1), y2 = E(q, 1, 2), z2 = E(q, 2, 2), d = y1 * z2 - y2 * z1; if (Math.abs(d) < 1e-9 || sx * (P.n[q] + P.n[q + 3] + P.n[q + 6]) / 3 < 0.4) continue;
        const py = y - P.p[q + 1], pz = z - P.p[q + 2], u = (py * z2 - y2 * pz) / d, w = (y1 * pz - py * z1) / d; if (u < 0 || w < 0 || u + w > 1) continue;
        const h = sx * (P.p[q] + u * E(q, 0, 1) + w * E(q, 0, 2)); if (h > ax && h < x + 0.05){ ax = h; at = v; }
      }
      if (at < 0) continue;
      const ao = Math.max(0.05, P.ao[at]), c = [0, 1, 2].map(k => P.c[at * 4 + k] / ao); for (let k = 0; k < 3; k++) a[k] += c[k];
      W++; L.push([0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2], 1]); if (P.zone[at] === 1) z1n++; else if (P.zone[at] === 2) z2n++; else if (P.zone[at] === 3) z3n++; } }
  if (L.length < 3 || !(W > 0)) return null;
  const rgb = a.map(v => v / W), m = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2], even = L.reduce((e, [l, w]) => (l < 0.5) === (m < 0.5) ? e + w : e, 0) / W;
  return {rgb, zone1:z1n / W, zone2:z2n / W, zone3:z3n / W, even, n:L.length};
}
// the registration mark's strip near the stem: the letters as tall as § 23 asks by the boat's length (45 cm from 15 m, 25 cm from 9 m,
// else 15 cm), the strip a little taller round them; a tenth of the length from the stem, ahead of the name. It finds a place of its own
// (Jonas 21.10.2026, «A»): along the bow from there, a little lower, or smaller, where nothing stands proud of the hull under it on either
// side (the hawse pipes, tilbakemelding: on the 15 m coastal boat the anchor plates hid a part of it), clear of the anchor stowed in its
// roller or hawse (geo.bower), and on one even paint; the letters then take their colour from the paint under them (markRGB)
const MARKSTRIP = {}, MARKPAINT = {};
function markStrips(type){
  if (type in MARKSTRIP) return MARKSTRIP[type];
  // (a model that says where its mark stands, geo.marks: [[bottom row, top row] starboard, the same to port], as sideStrip's. The
  // breisjark, Jonas 11.11.2026: «Det andre nummeret kan gjøres mindre og plasseres høyere opp på det hvite»: the search below only
  // knows the hull's own paint and never finds the white bulwark over the strake)
  { const m = vesselModel(type), own = m && m.geo && m.geo.marks;
    if (own && own.length === 2){ MARKPAINT[type] = own.map(s => stripPaint(type, s)); return MARKSTRIP[type] = own; } }
  const V = VESSELS[type] || {len:10}, lh = V.len >= 15 ? 0.45 : V.len >= 9 ? 0.25 : 0.15;
  return MARKSTRIP[type] = stripSearch(type, lh, [0.11, 0.14], [0.11, 0.13, 0.09, 0.15, 0.17, 0.07, 0.19], MARKPAINT);
}
// a strip for painted letters lh tall on both sides (first: the shares of the length from the stem tried for the plain place; fr: those
// tried for one clear of what stands proud, of the anchors and on one even paint, at heights down to 1.75 strips under the sheer); the
// paint under it into PAINT[type]. The registration mark's and the call sign's
function stripSearch(type, lh, first0, fr, PAINT, avoid){
  const h = lh * 1.35;
  let first = null; for (const f of first0){ first = sideStrip(type, f, h, 4); if (first) break; } PAINT[type] = null;
  if (!first || !glbHas(type)) return first;
  // the anchors stowed at the bow, and how far from their fairlead they reach
  const bw = (typeof geoOf === 'function' ? geoOf(type) : {}).bower, anc = [];
  if (bw && bw.fair){ const r = anchorLen(bw) * 0.75 + 0.15; anc.push([bw.fair, r]); if (bw.spare && bw.spare.fair) anc.push([bw.spare.fair, r]); }
  const nearAnc = st => st.some(([B, T]) => anc.some(([f, r]) => B.concat(T).some(p => Math.hypot(p[0] - f[0], p[1] - f[1], p[2] - f[2]) < r)));
  // (and clear of another strip's, avoid: the registration mark's where the call sign looks)
  const near = st => !!avoid && st.some(([B, T], i) => avoid[i] && B.concat(T).some(p => avoid[i][0].concat(avoid[i][1]).some(q => Math.abs(p[2] - q[2]) < 0.15 && Math.abs(p[1] - q[1]) < h)));
  const ok = st => { if (stripProud(type, st[0]) || stripProud(type, st[1]) || nearAnc(st) || near(st)) return null;
    const P = st.map(s => stripPaint(type, s)); if (P.some(p => !p || p.even < 0.9)) return null; return P; };
  // (down to 1.75 heights under the sheer since 01.11.2026: on the havsjark the fender strake runs 0.35 m under the sheer at the bow, so the
  // mark goes under it; only a boat where every place higher up failed gets a lower one)
  for (const dr of [0, 0.35, 0.7, 1.05, 1.4, 1.75]) for (const f of fr) for (const k of [1, 0.85]){
    const st = sideStrip(type, f, h * k, 4, dr * h * k); if (!st) continue; const P = ok(st);
    if (P){ PAINT[type] = P; return st; }
  }
  PAINT[type] = [stripPaint(type, first[0]), stripPaint(type, first[1])];
  return first;
}
// the call sign's strip (Ø11.5; FOR-2002-06-27-754 § 9: painted on the outside of the hull under 15 m, letters of at least 6 cm; from 15 m
// marked for good, and painted here too): aft of the registration mark on both sides, a quarter to a third of the length from the stem,
// 12 cm letters under 15 m and 30 cm from 15 m
const CALLSTRIP = {}, CALLPAINT = {};
function callStrips(type){
  if (type in CALLSTRIP) return CALLSTRIP[type];
  // (a model that says where it stands, geo.calls, as geo.marks: the clinker boat's, on a whole plank)
  { const m = vesselModel(type), own = m && m.geo && m.geo.calls; if (own && own.length === 2){ CALLPAINT[type] = own.map(s => stripPaint(type, s)); return CALLSTRIP[type] = own; } }
  const V = VESSELS[type] || {len:10};
  return CALLSTRIP[type] = stripSearch(type, V.len >= 15 ? 0.3 : 0.12, [0.26, 0.3], [0.26, 0.29, 0.23, 0.32, 0.21, 0.35], CALLPAINT, markStrips(type));
}
// the paint under a strip (B its lower row, T its upper, pt what stripPaint found there) as she is painted (liv): the colour the player has
// given the zone it lies on (the hull, the brims, the superstructure), else what is there. On the hull the designs count too, each by its
// share of the strip (29.12.2026: the call sign stayed black on a superstructure painted black on three boats, and the mark on a black
// stripe under the sheer on seven). The mark, the call sign and the name all ask here. The colour carries .parts, [[colour, share] ...],
// where the letters stand across more than one (inkEdge). STRIPRGB: the answers by the strip and the paint, since they are asked every frame
const STRIPRGB = new WeakMap();
function paintUnder(type, B, T, pt, liv){
  if (!liv) return pt.rgb;
  if (pt.zone3 >= 0.5) return liv.house ? liv.house.slice(0, 3) : pt.rgb;
  if (pt.zone2 >= 0.5){ const c = brimPaint(type, liv); return c ? c.slice(0, 3) : pt.rgb; }
  if (pt.zone1 < 0.5) return pt.rgb;
  const own = liv.hull ? liv.hull.slice(0, 3) : pt.rgb, TS = (liv.ripe || liv.totone || liv.vann) && glbHas(type) ? topsides(type) : null; if (!TS) return own;
  const key = [liv.hull, liv.ripe, liv.totone, liv.vann].map(c => c ? c.slice(0, 3).join() : '').join('|'); let M = STRIPRGB.get(B); if (!M) STRIPRGB.set(B, M = new Map());
  let a = M.get(key); if (a) return a; if (M.size >= 24) M.clear();
  // (the letters themselves: the middle three quarters of the strip's height)
  const at = designAt(designLines(TS, liv), liv), parts = new Map(); let n = 0; a = [0, 0, 0];
  for (let i = 0; i < B.length; i++) for (let q = 0; q < 16; q++){ const g = 0.125 + 0.75 * (q + 0.5) / 16, c = at(B[i][1] + (T[i][1] - B[i][1]) * g, B[i][2] + (T[i][2] - B[i][2]) * g) || own;
    for (let k = 0; k < 3; k++) a[k] += c[k]; parts.set(c, (parts.get(c) || 0) + 1); n++; }
  a = a.map(v => v / n); if (parts.size > 1) a.parts = [...parts].map(([c, m]) => [c, m / n]); M.set(key, a); return a;
}
// letters across two paints of which one hides them (a twentieth of them or more against less than NAMEMIN) get a thin edge in the other
// of black and white, as names are edged on real boats (29.12.2026: a black mark half on a black stripe on a white hull)
function inkEdge(under, ink){ return !!under.parts && under.parts.some(([c, m]) => m >= 0.05 && contrastOf(ink, c) < NAMEMIN); }
const sideRGB = (type, st, P, liv) => { const i = !P ? -1 : P[0] ? 0 : P[1] ? 1 : -1; return i < 0 ? hullRGB(type, liv) : paintUnder(type, st[i][0], st[i][1], P[i], liv); };
// the colour under the call sign, as markRGB has it for the mark
function callRGB(type, liv){ return sideRGB(type, callStrips(type), CALLPAINT[type], liv); }
// the anchor's length over all from its kind and mass (tools/deck/anker.py: the plough 1.00 m for 20 kg, the Hall 1.49 m for 1000 kg,
// the grapnel 0.56 m), by the cube root of the mass
function anchorLen(bw){ const kg = bw.kg || 10; return bw.kind === 'hall' ? 1.49 * Math.cbrt(kg / 1000) : bw.kind === 'dregg' ? 0.56 : 1.0 * Math.cbrt(kg / 20); }
// where a plough anchor lies stowed in an open bow roller, for a model that says no place of its own for it (bower.stow) and has no hawse
// pipe: the shank level on the roller, and so far forward that the fluke under it hangs clear of the stem. It lay at one fixed place for
// all of them, and the toe stood 4 to 46 cm inside the bow of all thirteen boats that carry one; on the 15 m boat it came out through the
// bulwark before the wheel (29.12.2026). The fluke's shape is tools/deck/anker.py plog's, in lengths of the anchor. P the near or the
// middle model's mesh, read once a type (ANCSEAT)
const ANCSEAT = {};
function anchorFluke(L){ const o = []; for (let i = 0; i <= 12; i++){ const v = i / 12, w = Math.max(0.012, 0.25 * v ** 0.8), th = 0.016 + 0.045 * (1 - v) ** 3;
  for (const u of [0.02, 0.5, 1]){ const y = -0.36 + 0.26 * v - 0.55 * w * u ** 1.3; for (const sg of [1, -1]) for (const k of [0, 1]) o.push([sg * u * w * L, (y - k * th) * L, (0.36 + 0.6 * v) * L]); } } return o; }
function anchorSeat(P, bw){
  const L = anchorLen(bw), F = bw.fair, p = P.p, y1 = F[1] - 0.12 * L, y0 = F[1] - 0.8 * L, T = [];
  // (what stands under the roller, near the middle: the roller's own shoe and cheeks are over y1)
  for (let q = 0; q + 9 <= p.length; q += 9) if (Math.min(p[q + 2], p[q + 5], p[q + 8]) < F[2] + L && Math.min(p[q + 1], p[q + 4], p[q + 7]) < y1 && Math.max(p[q + 1], p[q + 4], p[q + 7]) > y0 && Math.min(p[q], p[q + 3], p[q + 6]) < F[0] + 0.3 * L && Math.max(p[q], p[q + 3], p[q + 6]) > F[0] - 0.3 * L) T.push(q);
  // the shank's underside on the roller, at e lengths from the eye
  const rest = e => (0.05 * (e / 0.8) ** 2 + (0.085 + 0.075 * e) / 2) * L; let e = 0.62;
  for (const [dx, dy, dz] of anchorFluke(L)){ const x = F[0] + dx, y = F[1] + rest(0.45) + dy; if (y > y1) continue; let z = Infinity;
    for (const q of T){ const ax = p[q + 3] - p[q], ay = p[q + 4] - p[q + 1], bx = p[q + 6] - p[q], by = p[q + 7] - p[q + 1], d = ax * by - bx * ay; if (Math.abs(d) < 1e-9) continue;
      const u = ((x - p[q]) * by - (y - p[q + 1]) * bx) / d, w = ((y - p[q + 1]) * ax - (x - p[q]) * ay) / d; if (u < 0 || w < 0 || u + w > 1) continue;
      z = Math.min(z, p[q + 2] + u * (p[q + 5] - p[q + 2]) + w * (p[q + 8] - p[q + 2])); }
    if (z < Infinity) e = Math.min(e, (z - 0.03 - F[2] + dz) / L); }
  e = Math.max(0.2, e); const y = F[1] + rest(e); return {eye:[F[0], y, F[2] + e * L], crown:[F[0], y, F[2] + (e - 0.92) * L]};
}
// the colour under the registration mark: the hull's own paint (as she is painted, liv) where it lies on it, else the paint that is
// there (a stripe, a band that is not the player's to paint)
function markRGB(type, liv){ return sideRGB(type, markStrips(type), MARKPAINT[type], liv); }
// the hull's colour as it is painted (liv) or as she came (a detailed model's paint zone 1 on average, a kit's hull colour): the name
// is written light on a dark hull and dark on a light one
const HULLRGB = {};
function hullRGB(type, liv){
  if (liv && liv.hull) return liv.hull.slice(0, 3);
  if (type in HULLRGB) return HULLRGB[type];
  const G = glbHas(type) ? glbLoad(type) : null; let c = [0.5, 0.5, 0.5];
  if (G && G.parts.lod0 && G.parts.lod0.zone){ const P = G.parts.lod0; let n = 0; const a = [0, 0, 0];
    for (let i = 0; i < P.zone.length; i++) if (P.zone[i] === 1 && P.ao[i] > 0.05){ for (let k = 0; k < 3; k++) a[k] += P.c[i * 4 + k] / P.ao[i]; n++; }
    if (n) c = a.map(v => v / n); }
  else { const sp = vesselSpec(type); if (sp && sp.hull && sp.hull.col && sp.hull.col.hull) c = sp.hull.col.hull.slice(0, 3); }
  return HULLRGB[type] = c;
}
// ---- where the name is painted (Jonas 04.11.2026: «Det som er mest vanlig er at navnet på båten skrives i blokkbokstaver på kanten av
// styrhustaket foran, men også på hekken. På hekken står som regel også hjemmehavnen til båten under navnet, men med litt mindre størrelse»):
// the places are found from the model's own surface by casting rays at it, one strip per line of text:
// - 'house': across the front of the wheelhouse roof's edge, the band of the house front over the windows (the glass part's top);
// - 'name' and 'port': across the transom, the name with the home port under it at six tenths of its height, moved up or down until each
//   line sits on one even paint (a white upper transom over a dark lower one gets the name on the white and the port on the dark);
// - 'side': the old strips along the bows (nameStrips), only on a boat where no wheelhouse front was found (the open boats).
// Each place carries the paint under it (its mean colour and how much of it is the hull's or the house's paint, which the player can
// repaint), and the letters are black or white by which reads best against it (nameInk). Built once a type. ----
const NAMEPLC = {};
// the way out of a strip of lettering, in the model's own axes: along its rows, read from the reader's left, times up. The light on the
// letters is reckoned from it (view3d/12-skiff.js drawTexQuad), so they stand in the sun or in the shade with the side they are on
function stripOut(B, T){ const n = B.length - 1, a = [0, 1, 2].map(k => B[n][k] - B[0][k] + T[n][k] - T[0][k]), u = [0, 1, 2].map(k => T[0][k] - B[0][k] + T[n][k] - B[n][k]);
  const o = [a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0]], l = Math.hypot(...o) || 1; return o.map(v => v / l); }
// the model's triangles that face one way (dir: -1 forward, +1 aft), as flat arrays for the ray casts, with their paint
function facingTris(P, dir, keep){
  const T = [], C = 0.2, grid = new Map();
  for (let v = 0; v * 3 + 9 <= P.p.length; v += 3){
    const q = v * 3, nz = (P.n[q + 2] + P.n[q + 5] + P.n[q + 8]) / 3; if (nz * dir < 0.45) continue;
    if (keep && !keep(v, q)) continue;
    const ao = P.ao && P.ao.length ? Math.max(0.05, P.ao[v]) : 1, c = P.c ? [0, 1, 2].map(k => P.c[v * 4 + k] / ao) : [0.5, 0.5, 0.5];
    const t = {p:Array.prototype.slice.call(P.p, q, q + 9), zone:P.zone && P.zone.length ? P.zone[v] : 1, c}; T.push(t);
    // (in a grid over x and y, so a ray asks only the triangles in its cell)
    const p = t.p, i0 = Math.floor(Math.min(p[0], p[3], p[6]) / C), i1 = Math.floor(Math.max(p[0], p[3], p[6]) / C), j0 = Math.floor(Math.min(p[1], p[4], p[7]) / C), j1 = Math.floor(Math.max(p[1], p[4], p[7]) / C);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++){ const k = i * 4096 + j; let a = grid.get(k); if (!a) grid.set(k, a = []); a.push(t); }
  }
  T.grid = grid; T.C = C; return T;
}
// the first surface a ray along z meets at (x, y), coming from ahead (dir -1) or from astern (dir +1), only between za and zb if they are
// given (a mast or a winch in front of the house front is passed by): {z, t} or null
function rayZ(T, x, y, dir, za, zb){
  let best = null; const cell = T.grid.get(Math.floor(x / T.C) * 4096 + Math.floor(y / T.C)); if (!cell) return null;
  for (const t of cell){ const p = t.p;
    const x0 = p[0], y0 = p[1], x1 = p[3], y1 = p[4], x2 = p[6], y2 = p[7], d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2); if (Math.abs(d) < 1e-9) continue;
    const a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d, b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d, c = 1 - a - b; if (a < -1e-4 || b < -1e-4 || c < -1e-4) continue;
    const z = a * p[2] + b * p[5] + c * p[8]; if (za !== undefined && (z < za || z > zb)) continue; if (!best || (dir < 0 ? z < best.z : z > best.z)) best = {z, t};
  }
  return best;
}
// a strip across the boat at heights y0..y1 over x from xa to xb (the text's left to right as seen), on the surface the rays meet within
// zw of z0, lifted off it by off towards the viewer; null where a station finds no surface
function crossStrip(T, xa, xb, y0, y1, z0, zw, dir, off){
  const N = 12, B = [], Tp = [];
  for (let i = 0; i <= N; i++){
    const x = xa + (xb - xa) * i / N, row = [];
    for (const y of [y0, y1]){ const h = rayZ(T, x, y, dir, z0 - zw, z0 + zw) || rayZ(T, x * 0.97, y, dir, z0 - zw, z0 + zw); if (!h) return null; row.push([x, y, h.z + dir * off]); }
    B.push(row[0]); Tp.push(row[1]);
  }
  return [B, Tp];
}
// a strip's two rows moved out together until nothing between them stands through it (planks with laps: the lower edge of each cut through the
// name on the snekke's round stern, 28.12.2026). More than 4 cm is not a lap, and the strip stays where it was
function clearStrip(T, B, Tp, z0, zw, dir){
  let d = 0; B.forEach((p, i) => { const q = Tp[i], n = Math.max(2, Math.ceil((q[1] - p[1]) / 0.003));
    for (let j = 1; j < n; j++){ const y = p[1] + (q[1] - p[1]) * j / n, h = rayZ(T, p[0], y, dir, z0 - zw, z0 + zw); if (h) d = Math.max(d, dir * (h.z - p[2] - (q[2] - p[2]) * j / n) + 0.004); } });
  if (d < 0.04) for (const r of [B, Tp]) for (const p of r) p[2] += dir * d;
}
// the paint under a strip: the colours the rays meet on a grid over it, the share on the hull's paint (zone 1) and the house's (3), and
// how even it is (the share on the same side of mid-grey as the mean)
function crossPaint(T, xa, xb, y0, y1, dir, za, zb){
  const L = [], a = [0, 0, 0], zc = {};
  for (let i = 0; i <= 10; i++) for (let j = 0; j <= 3; j++){
    const h = rayZ(T, xa + (xb - xa) * i / 10, y0 + (y1 - y0) * (0.1 + 0.8 * j / 3), dir, za, zb); if (!h) continue;
    const c = h.t.c, lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]; for (let k = 0; k < 3; k++) a[k] += c[k]; L.push(lum); zc[h.t.zone] = (zc[h.t.zone] || 0) + 1;
  }
  if (L.length < 6) return null;
  const rgb = a.map(v => v / L.length), m = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2];
  return {rgb, zone1:(zc[1] || 0) / L.length, zone2:(zc[2] || 0) / L.length, zone3:(zc[3] || 0) / L.length, even:L.filter(l => (l < 0.5) === (m < 0.5)).length / L.length};
}
// how far out from the middle the surface goes at height y (the half width), staying within zw of the middle's z
function halfWidth(T, y, z0, zw, dir, wmax){
  let w = 0; for (let x = 0.05; x < wmax; x += 0.05){ const h = rayZ(T, x, y, dir, z0 - zw, z0 + zw), g = rayZ(T, -x, y, dir, z0 - zw, z0 + zw); if (!h || !g) break; w = x; }
  return w;
}
// the letters' cap height by the boat's length: 20 cm on a 7 m boat, 30 cm at 15 m, 60 cm on the big ones
const nameCap = len => Math.max(0.15, Math.min(0.6, 0.0125 * len + 0.11));
// on the transom smaller (Jonas 04.11.2026: «Lager du de voldsomt store?», and again: «Gjør teksten enda mindre … På mange båter dekker
// det jo nesten hele hekkens bredde»): 8.5 cm on a 7 m boat, 10 cm at 10 m, 12.5 cm at 15 m, at most 30 cm
const sternCap = len => Math.max(0.08, Math.min(0.3, 0.005 * len + 0.05));
// a strip is as tall as the caps over 0.74 (nameCanvas: room for the ring over Å)
const CAPK = 0.74;
function houseFront(type, P, Gl, V){
  const m = vesselModel(type), e = m && m.geo && m.geo.eye; if (!e || !Gl) return null;
  // the wheelhouse's front windows: the glass facing forward ahead of the skipper's eye, their top and their front
  let gy1 = -Infinity, gz = Infinity, gw = 0;
  for (let v = 0; v * 3 + 9 <= Gl.p.length; v += 3){ const q = v * 3, nz = (Gl.n[q + 2] + Gl.n[q + 5] + Gl.n[q + 8]) / 3; if (nz > -0.45) continue;
    const y = (Gl.p[q + 1] + Gl.p[q + 4] + Gl.p[q + 7]) / 3, z = (Gl.p[q + 2] + Gl.p[q + 5] + Gl.p[q + 8]) / 3, x = (Gl.p[q] + Gl.p[q + 3] + Gl.p[q + 6]) / 3;
    if (z > e[2] + 0.2 || z < e[2] - 5 || Math.abs(y - e[1]) > 1.6) continue;
    gy1 = Math.max(gy1, Gl.p[q + 1], Gl.p[q + 4], Gl.p[q + 7]); gz = Math.min(gz, z); gw = Math.max(gw, Math.abs(x)); }
  if (!isFinite(gy1) || gw < 0.3) return null;
  // the band over the windows: what faces forward near the windows' front, up from their top as long as the rays at the middle meet it
  const T = facingTris(P, -1, (v, q) => { const y = (P.p[q + 1] + P.p[q + 4] + P.p[q + 7]) / 3, z = (P.p[q + 2] + P.p[q + 5] + P.p[q + 8]) / 3; return y > gy1 - 0.3 && y < gy1 + 2 && Math.abs(z - gz) < 1.5; });
  // (a model that says where the name stands on its house, geo.nameHouse: [bottom row, top row] from the reader's left. The breisjark,
  // Jonas 11.11.2026: «Navnet på båten skal bare være over styrhusvinduet på bremen og på akterspeilet»: the search below took the thin
  // white band under her roof's brim, in its shadow)
  { const own = m.geo.nameHouse;
    const B = own && own[0], Tp = own && own[1], n = B ? B.length - 1 : 0, sh = B && Tp && n > 0 && Tp.length === B.length ? Math.hypot(Tp[0][1] - B[0][1], Tp[0][2] - B[0][2]) : 0;
    if (sh >= 0.08){ const zs = B.concat(Tp).map(p => p[2]);   // (a strip too low for letters of 6 cm is not used: the search below)
      return [{kind:'house', line:'name', B, T:Tp, aspect:Math.abs(B[0][0] - B[n][0]) / sh, paint:crossPaint(T, B[0][0], B[n][0], B[0][1], Tp[0][1], -1, Math.min(...zs) - 0.15, Math.max(...zs) + 0.15)}]; } }
  // the band over the windows: heights where rays across the front (nine, out to six tenths of the windows' breadth) meet one surface near
  // the windows' front, without a step; the lowest such band at least 10 cm tall (or the tallest of 7), up from the windows' top
  const runs = []; let run = null;
  for (let y = gy1 - 0.03; y < gy1 + 1.4; y += 0.01){
    const zs = []; for (let i = 0; i <= 8; i++){ const h = rayZ(T, gw * 0.6 * (i / 4 - 1), y, -1, gz - 0.8, gz + 0.6); if (h) zs.push(h.z); }
    const zm = zs.length >= 7 ? zs.sort((p, q) => p - q)[zs.length >> 1] : null;
    if (zm !== null && run && Math.abs(zm - run.zl) < 0.03 && run.y1 > y - 0.015){ run.y1 = y; run.zl = zm; continue; }
    if (run) runs.push(run); run = zm === null ? null : {y0:y, y1:y, z0:zm, zl:zm};
    if (runs.length && runs[runs.length - 1].y0 > gy1 + 0.6) break;
  }
  if (run) runs.push(run);
  const R = runs.filter(r => r.y0 < gy1 + 0.25).find(r => r.y1 - r.y0 >= 0.1) || runs.filter(r => r.y0 < gy1 + 0.25 && r.y1 - r.y0 >= 0.07).sort((p, q) => (q.y1 - q.y0) - (p.y1 - p.y0))[0];
  if (!R) return null;
  const ya = R.y0, band = R.y1 - R.y0, z0 = (R.z0 + R.zl) / 2;
  // the caps as the length asks, but within the band (a roof edge of 20 cm gets letters of 13), and the strip in its middle
  const cap = Math.min(nameCap(V.len) * 0.85, band * CAPK * 0.88), sh = cap / CAPK, ym = ya + band * (band > 2.2 * sh ? 0.35 : 0.5), y0 = ym - sh / 2, y1 = ym + sh / 2;
  // (a roof edge too thin for letters of 8 cm leaves the name on the bows, as on the small boats that have one)
  if (cap < 0.08) return null;
  let w = Math.min(halfWidth(T, ym, z0, 0.1 + Math.abs(R.zl - R.z0), -1, gw + 1), gw + 0.3) * 0.94; if (w < 4 * cap) return null;
  // (a brim slanting out over the windows turns its corners away from ahead, H3d1 07.11.2026: the letters a little narrower until the
  // strip lies on it from end to end)
  let st = null; for (let k = 1; k > 0.55 && !st; k -= 0.075){ if (w * k < 4 * cap) break; st = crossStrip(T, w * k, -w * k, y0, y1, z0, 0.15 + Math.abs(R.zl - R.z0), -1, 0.012); if (st) w *= k; }
  if (!st) return null;
  return [{kind:'house', line:'name', B:st[0], T:st[1], aspect:2 * w / sh, paint:crossPaint(T, w, -w, y0, y1, -1, z0 - 0.15 - Math.abs(R.zl - R.z0), z0 + 0.15 + Math.abs(R.zl - R.z0))}];
}
function transom(type, P, V){
  let portMin = V.len >= 15 ? 0.15 : 0;   // (the home port's letters from 15 m, § 9)
  // the aft-facing surface near the stern on the hull's, the stripe's and the house's paint (not the fittings, the ladder, the rails)
  // (the hull's own aft end: a rail or a gantry further aft is not the stern)
  let zA = -Infinity; for (let v = 0; v < P.zone.length; v++) if (P.zone[v] === 1) zA = Math.max(zA, P.p[v * 3 + 2]);
  const T = facingTris(P, 1, (v, q) => { const z = (P.p[q + 2] + P.p[q + 5] + P.p[q + 8]) / 3; return z > zA - Math.max(1.5, 0.08 * V.len) && P.zone && [1, 2, 3].includes(P.zone[v]); });
  if (T.length < 4) return null;
  // up the middle from the waterline: the transom's top and bottom
  let yt = null, yb = null, z0 = null;
  for (let y = 0.1; y < 0.5 * V.len; y += 0.02){ const h = rayZ(T, 0, y, 1); if (h && (z0 === null || Math.abs(h.z - z0) < 0.6)){ if (yb === null) yb = y; yt = y; z0 = h.z; } else if (yb !== null){ if (yt - yb >= 0.2) break; yb = yt = z0 = null; } }   // (a narrow band of the hull's paint between the stripes at the waterline is not the transom: on past it)
  if (yb === null || yt - yb < 0.2) return null; yb = Math.max(yb, 0.12 + 0.012 * V.len);
  // how much of a line something unpainted stands before, from right astern or a little above: the fender round the stern hid the top of the
  // letters on both snurrevad boats and the ladder the ends of them on the havsjark, for it is not in T (29.12.2026)
  const F = facingTris(P, 1, (v, q) => P.zone[v] === 0 && P.p[q + 2] > zA - Math.max(1.5, 0.08 * V.len));
  const hid = (B, Tp) => { let n = 0, c = 0; B.forEach((p, i) => { const q = Tp[i]; for (let j = 0; j <= 6; j++){ const f = 0.13 + 0.74 * j / 6, y = p[1] + (q[1] - p[1]) * f, z = p[2] + (q[2] - p[2]) * f; n++;
    if ([0, 0.02, 0.04].some(d => { const h = rayZ(F, p[0], y + d, 1); return h && h.z > z + 0.01 + Math.max(0, d - 0.02) * 3; })) c++; } }); return c / n; };
  const fit = (cap, two) => {
    const nh = cap / CAPK, ph = Math.max(0.55 * nh, portMin / CAPK), gap = 0.12 * nh, H = nh + (two ? gap + ph : 0), mg = Math.max(0.04, 0.2 * cap); let first = null, even = null;
    for (let top = yt - mg; top - H >= yb; top -= 0.04){
      const ln = [[top - nh, top, 'name']]; if (two) ln.push([top - nh - gap - ph, top - nh - gap, 'port']);
      // a line and the one under it, at nw of their breadth; null where the stern has no room for them
      const lines = nw => { const out = [];
        for (const [a, b, line] of ln){ const zm = rayZ(T, 0, (a + b) / 2, 1); if (!zm) return null;
          // (the text never wider than half the transom there: a long name is drawn narrower)
          const w = Math.min(halfWidth(T, a + 0.01, zm.z, 0.4, 1, V.beam), halfWidth(T, b - 0.01, zm.z, 0.4, 1, V.beam)) * 0.5 * nw; if (w < (line === 'name' ? Math.max(0.3, 2.6 * cap) : 2 * cap)) return null;
          const st = crossStrip(T, -w, w, a, b, zm.z, 0.5, 1, 0.012); if (!st || stripOut(st[0], st[1])[2] < 0.5) return null;   // (a line whose top row met something far inside her lay as a slanting sheet: the teinekat's, 28.12.2026)
          out.push({kind:'stern', line, B:st[0], T:st[1], aspect:2 * w / (b - a), paint:crossPaint(T, -w, w, a, b, 1, zm.z - 0.5, zm.z + 0.5)}); }
        return out; };
      const free = o => o && o.every(l => hid(l.B, l.T) <= 0.02), full = lines(1); if (!full) continue;
      // (narrower where something stands before the ends of it; lower down where that does not help)
      const out = free(full) ? full : [0.85, 0.7].map(lines).find(free);
      if (!first) first = full;
      if ((out || full).every(o => o.paint && o.paint.even >= 0.88)){ if (!even) even = full; if (out){ even = out; break; } }
    }
    first = even || first;
    if (first) for (const o of first) clearStrip(T, o.B, o.T, z0, 0.6, 1);
    return first;
  };
  // (the marking rules, FOR-2002-06-27-754 § 9, Ø11.5: from 15 m the name aft and the home port under it in letters of at least 15 cm,
  // under 15 m the name in letters of at least 6 cm; smaller only where the hull has no room for that)
  const cap = sternCap(V.len), big = V.len >= 15, min = big ? 0.15 : 0.06, ks = [1, 0.8, 0.65].filter(k => cap * k >= min - 1e-9);
  for (const k of ks){ const r = fit(cap * k, true); if (r) return r; }
  for (const k of ks){ const r = fit(cap * k, false); if (r) return r; }
  portMin = 0; for (const k of [1, 0.8, 0.65]){ const r = fit(cap * k, true) || fit(cap * k, false); if (r) return r; }
  return null;
}
function namePlaces(type){
  if (type in NAMEPLC) return NAMEPLC[type];
  const V = VESSELS[type] || {len:10, beam:3}, G = glbHas(type) ? glbLoad(type) : null, P = G && G.parts.lod0; let out = [];
  if (P && P.zone && !(geoOf(type) || {}).hand){ out = (houseFront(type, P, G.parts.glass, V) || []).concat(transom(type, P, V) || []); }   // (an open boat worked by hand has no house: the skiff's console, paintable since 28.12.2026, was taken for one)
  // no name on the bows any more (Jonas 04.11.2026: «Fjern også navnet som står i baugen, det ser malplassert ut»): a boat with neither a
  // wheelhouse front nor a transom for it (the skiff with her outboard in the middle of it, the double-ended wooden boat) carries it small
  // on her quarters, aft on each side under the sheer, as the small open boats do
  // (a model that says where the name stands on her quarters, geo.names on both sides aft of midships: there, on whole planks, no
  // further off the hull than the model says; the old wooden boat's, on the laps before, floated 4 cm off them, 28.12.2026)
  { const own = !out.length && P && (geoOf(type) || {}).names, len = r => r.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - r[i][0], p[1] - r[i][1], p[2] - r[i][2]), 0);
    if (own && own.length === 2 && own.every(s => s[0].every(p => p[2] > 0))) for (const sd of own){ const a = sd[0][0], b = sd[1][0];
      out.push({kind:'quarter', line:'name', B:sd[0], T:sd[1], aspect:len(sd[0]) / Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), paint:stripPaint(type, sd)}); } }
  if (!out.length){
    const cap = sternCap(V.len), h = cap / CAPK;
    // (where nothing stands proud of the hull under it if such a place is there; the wooden boat's strakes run her whole length)
    const F = [0.8, 0.76, 0.84, 0.72].map(f => sideStrip(type, f, h, 5.5)).filter(Boolean), st = F.find(q => !stripProud(type, q[0]) && !stripProud(type, q[1])) || F[0];
    // (lifted 3 cm more off the hull, so a clinker boat's laps do not cover the letters)
    const out3 = r => r.map(q => [q[0] + Math.sign(q[0]) * 0.03, q[1], q[2]]);
    if (st) for (const sd of st) out.push({kind:'quarter', line:'name', B:out3(sd[0]), T:out3(sd[1]), aspect:5.5, paint:P ? stripPaint(type, sd) : null});
  }
  // (one ink for the name on both her quarters, by the paint under the two of them together: on bare metal, midway between light and
  // dark, it came out black to starboard and white to port, 28.12.2026)
  { const q = out.filter(p => p.kind === 'quarter' && p.paint); if (q.length === 2){ const rgb = q[0].paint.rgb.map((v, i) => (v + q[1].paint.rgb[i]) / 2); for (const p of q) p.paint = Object.assign({}, p.paint, {rgb}); } }
  return NAMEPLC[type] = out;
}
// the paint under a place as she is painted (liv): the hull's or the house's colour where the place lies on it, else what is there
function placeRGB(type, p, liv){ return p.paint ? paintUnder(type, p.B, p.T, p.paint, liv) : hullRGB(type, liv); }   // (as she came: the paint that is there, not the hull's mean, 28.12.2026)
// white or black letters, whichever has the higher contrast against the paint (WCAG's relative luminance; the colours are sRGB)
function nameInkLight(rgb){
  const lin = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4), L = 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]);
  return 1.05 / (L + 0.05) >= (L + 0.05) / 0.05;
}
// ---- the name's lettering (TP2, steg 109; Jonas 12.11.2026, V4 B: «Tre skrifter og farge»): three letterings real boats carry, block
// (the game's Archivo a little narrow, as it always was), narrow block (Archivo condensed) and antiqua (Source Serif 4, semibold), all in
// the page already; and the ink: automatic (white or black by the paint, nameInkLight), white, black, gold or a colour of the palette.
// A boat's choice is b.liv.nf and b.liv.nc, bought once for all boats (des_navn), tried before. The house front's and the transom's
// letters (and the home port under them) take it; the registration mark and the call sign keep § 9's white or black. ----
const NAMEFONT = {b:['Blokk', 'Block'], s:['Smal blokk', 'Narrow block'], a:['Antikva', 'Antiqua']};
const NAMEINK = {hvit:['Hvit', 'White', [0.969, 0.969, 0.957]], sort:['Svart', 'Black', [0.067, 0.071, 0.078]], gull:['Gull', 'Gold', [0.95, 0.78, 0.32]]};
const NAMEMIN = 3;   // the contrast a chosen ink must have against the paint under it (WCAG's 3:1 for large text), else automatic
const wcagLum = rgb => { const lin = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]); };
function contrastOf(a, b){ const x = wcagLum(a), y = wcagLum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
const inkRGB = c => NAMEINK[c] ? NAMEINK[c][2].slice() : palRGB(c);
// a boat's lettering from her paint ({nf, nc}): what is unknown is the default (block, automatic)
function nameStyle(L){ return {f:L && NAMEFONT[L.nf] ? L.nf : 'b', c:L && L.nc && L.nc !== 'auto' && inkRGB(L.nc) ? L.nc : 'auto'}; }
// another player's lettering and home port from her paint code ('n:a.gull', 'k:m1234')
function livName(s){ const m = /(?:^|;)n:([a-z])\.([a-z]+)(?:;|$)/.exec(String(s || '')); return nameStyle(m ? {nf:m[1], nc:m[2]} : null); }
function livHome(s){ const m = /(?:^|;)k:([A-Za-z0-9_]{1,24})(?:;|$)/.exec(String(s || '')); return m ? m[1] : ''; }
// the ink of the name over the paint under it (rgb): the chosen colour where it reads, 3:1 or more, else white or black, whichever reads best
function nameInk(under, c){
  const k = c && c !== 'auto' ? inkRGB(c) : null; if (k && contrastOf(k, under) >= NAMEMIN) return k;
  return nameInkLight(under) ? NAMEINK.hvit[2].slice() : NAMEINK.sort[2].slice();
}
function npcKit(L, B){ let best = null, bd = 1e9; for (const t in SPEC3D){ const V = VESSELS[t], sp = SPEC3D[t]; if (!V || sp.hand || sp.open || sp.npc === false || V.cls === 'hav') continue; const d = Math.abs(Math.log(V.len / L)) + 0.7 * Math.abs(Math.log(V.beam / B)); if (d < bd){ bd = d; best = t; } } return best; }
const NPCMOD = {};
// liv: one of LIVERY for the local fleet, or another player's paint as it came with her position (livStr)
// (a paint code with a partner's design, 'x:<id>', is read against the list of active agreements, so the model is kept apart by whether it was found: a list that comes later, or an agreement that ends, gives a new model)
// (a player's code by its paint only, livPaint: her flag, mark and logo are drawn over the model; view3d/20-trawl-seine.js npcKB lets the
// painted ones go again past its cap, npcModelDrop)
function npcModelKey(type, lod, liv){ const str = typeof liv === 'string', lp = str ? livPaint(liv) : liv; return type + '|' + lod + '|' + lp + (str && typeof spPaintIn === 'function' && spPaintIn(lp) ? '|x' : ''); }
// (near by she carries her model's own simple rafts, lifebuoys and rescue boat, the part lsa of tools/boats/havkit.py: on another's ship
// only, for your own has the real ones, view3d drawSafety, and they are no floor or wall of the deck the crew walk, deckMap below)
function npcModel(type, lod, liv){ const str = typeof liv === 'string', k = npcModelKey(type, lod, liv); if (k in NPCMOD) return NPCMOD[k];
  const m = NPCMOD[k] = buildVesselModel(type, lod, str ? livParse(livPaint(liv), type) : LIVERY[liv % LIVERY.length]), S = m && lod >= 1 && glbHas(type) ? glbPart(type, 'lsa') : null;
  if (S) m.o = {p:f32cat(m.o.p, S.p), n:f32cat(m.o.n, S.n), c:f32cat(m.o.c, S.c)};
  return m; }
function npcModelDrop(k){ delete NPCMOD[k]; }
// ---------- the people: one skinned figure per look, from src/data/folk2.b64 (Folk 2, steg 124 and 125; the page's glb-worker) ----------
// The file has a body for the man and one for the woman on a skeleton of 58 bones, the clothes, the hats and the hair
// (tools/harbour/kropp_bygg.py; docs/systemer/folk-om-bord.md 5.33b). A figure is one mesh in the rest pose with four bones and weights
// a corner; the shader bends it by the bones' matrices (figpose.js figPose, figGL), and a device whose driver cannot link that
// program gets the same figure bent on the processor (figWeld; view3d/12-skiff.js). They are the only people there are: the figure in
// loose parts (worker.b64) and the one in boxes before it are gone (25.12.2026, Jonas: «Jeg vil at du sletter de gamle for godt»).
// ---- the kits
// The jacket (paint zone 1) and the trousers (zone 3) take the kit's colours, and each kit has its torso and its hat: the harbour
// worker in a blue coverall and a yellow hard hat, the skipper in a navy sweater and a skipper's cap (so you see who is who), the
// fishermen in orange oilskins and a red knitted cap.
const WKIT = {hw:{top:[0.13, 0.29, 0.62], legs:[0.13, 0.29, 0.62], torso:'torso', hat:'hardhat', hairP:'hair_short_h', shoe:'boot'},
  skipper:{top:[0.11, 0.15, 0.30], legs:[0.20, 0.21, 0.24], torso:'sweater', hat:'skippercap', hairP:'hair_short_h', shoe:'boot'},
  crew:{top:[0.95, 0.42, 0.07], legs:[0.95, 0.42, 0.07], torso:'torso', hat:'beanie', hairP:'hair_short_h', shoe:'boot'}};
const WK_S = 0.95;      // on board a little smaller than on the quay (1.73 m with the cap), as the wheelhouses were made for people of that height
const WK_SH = 1.42 * WK_S;      // the shoulders' height on board, for the arms the 3D view draws live
// a figure's kit: one of the three above by name, or a look (core/09i-look.js: an object, or lookKit's result); a look with v set
// wears the life jacket (vestKit)
const wkKitOf = kit => typeof kit === 'string' ? WKIT[kit] : kit && kit.top ? kit : kit && kit.v ? vestKit(lookKit(kit)) : lookKit(kit);
// the inflatable life jacket over the jacket (Ø11.4, Ø11.5, Jonas 28.10.2026: worn on deck at sea, not in port
// or on the quay): the vest part that goes with the jacket (the file's extras vest: jacket part -> vest part), and long hair, a
// ponytail and a braid put up in a bun under it (extras vestHair; under a sou'wester lookKit has made them a plain medium cut already).
// A kit of its own (key + 'V'), so the parts are painted and kept apart from the same look without it. No vest over a flotation suit,
// which is a buoyancy garment of its own (there is none in the wardrobe yet: docs/karaktersystem.md)
const VESTK = {};
function vestKit(K){
  if (!K || K.vest !== undefined) return K; if (VESTK[K.key]) return VESTK[K.key];
  const X = glbHas('worker') ? (glbLoad('worker').ex || {}) : {}, vp = (X.vest || {})[K.torso] || null; if (!vp || /flyte/.test(K.torso)) return K;
  let hairP = K.hairP; const hs = K.look && K.look.hs, to0 = hs && (X.vestHair || {})[hs], to = to0 === 'bun' && K.look.ht === 'bucket' ? 'mid' : to0;   // (a bun under a sou'wester is a medium cut, as lookKit has it)
  if (to && hairP) hairP = 'hair_' + to + (/_h$/.test(hairP) ? '_h' : '');
  if (Object.keys(VESTK).length > 200) for (const q in VESTK) delete VESTK[q];
  return VESTK[K.key] = Object.assign({}, K, {key:K.key + 'V', vest:vp, hairP});
}
// a look with the life jacket on (or as it was: a kit name, nothing, or already on)
const lookVest = l => !l || typeof l === 'string' || l.v ? l : Object.assign({}, l, {v:1});
const wkKeyOf = kit => typeof kit === 'string' ? kit : wkKitOf(kit).key;
const FIGSK = {}, FIGPC = {};
function figSkelOf(sex){ const k = sex === 'f' ? 'f' : 'm'; if (FIGSK[k]) return FIGSK[k]; const G = glbLoad('worker'); return G && G.sk ? FIGSK[k] = figSkel(G.ex, k) : null; }
// a part of the file painted by the kit's zones (1 jacket, 3 trousers, 4 skin, 5 hair, beard and
// eyebrows, 6 hat, 7 shoes; zone 0 keeps its own colour: the eyes, the gloves, the soles), with its bones and weights. A part that
// hangs on a bone (the hair, the beards and the hats on the head) is measured from that bone's joint and is shared by both bodies:
// it gets the joint's place for this sex (the woman's from the extras' rest.f, never from the file's nodes, which are the man's)
// and all its weight on that bone.
function figPart(name, kit, sex){
  const K = wkKitOf(kit); if (!K) return null; sex = sex === 'f' ? 'f' : 'm';
  const k = name + '|' + sex + '|' + wkKeyOf(kit); if (k in FIGPC) return FIGPC[k];
  if (Object.keys(FIGPC).length > 400) for (const q in FIGPC) delete FIGPC[q];
  const G = glbLoad('worker'), o = G && G.parts[name]; if (!o) return FIGPC[k] = null;
  const c = o.c.slice(), zc = {1:K.top, 3:K.legs, 4:K.skin || null, 5:K.hair || null, 6:K.hatc || null, 7:K.shoec || null}, nC = o.p.length / 3;
  for (let i = 0; i < o.zone.length; i++){ const col = zc[o.zone[i]]; if (col){ const a = o.ao[i]; c[i * 4] = col[0] * a; c[i * 4 + 1] = col[1] * a; c[i * 4 + 2] = col[2] * a; } }
  if (o.j) return FIGPC[k] = {p:o.p, n:o.n, c, j:o.j, w:o.w};
  const bone = G.sk.on[name], sk = figSkelOf(sex), bi = bone != null ? sk.ix[bone] : null; if (bi == null) return FIGPC[k] = null;
  const at = sk.rest[bi], p = new Float32Array(nC * 3), j = new Uint8Array(nC * 4), w = new Uint8Array(nC * 4);
  for (let i = 0; i < nC; i++){ p[i * 3] = o.p[i * 3] + at[0]; p[i * 3 + 1] = o.p[i * 3 + 1] + at[1]; p[i * 3 + 2] = o.p[i * 3 + 2] + at[2]; j[i * 4] = bi; w[i * 4] = 255; }
  return FIGPC[k] = {p, n:o.n, c, j, w};
}
// The parts of a look on the body: [name, range], range the corners [first, count] of the part that are drawn (nothing: all of it).
// Under the clothes only what the file's extras cover say is drawn of the skin: the head with the neck, and the hands when the figure
// wears no gloves (opt.bare); the arms, the torso, the legs and the feet of the skin are never drawn under clothes.
function figParts(kit, opt){
  const G = glbHas('worker') ? glbLoad('worker') : null, K = wkKitOf(kit); if (!G || !G.sk || !K) return null;
  const X = G.ex, F = K.f ? 'F' : '', body = 'body' + F, cov = (X.cover || {})[body] || {}, L = [[K.torso]];
  for (const n of ['uarm', 'farm', 'thigh', 'shin']) L.push([n + F]);
  L.push([(K.shoe || 'boot') + F]);
  if (K.vest && (X.vest || {})[K.torso]) L.push([X.vest[K.torso]]);
  if (cov.head) L.push([body, cov.head]);
  if (opt && opt.bare){ if (cov.hands) L.push([body, cov.hands]); } else L.push(['glove' + F]);
  for (const n of [K.hat, K.hairP, K.beard]) if (n) L.push([n]);
  return L;
}
// the whole figure of a look in the rest pose: {p, n, c (Float32Array), j, w (Uint8Array, 4 a corner), cnt corners, sex, parts
// [[name, first corner, corners]], miss: the names the file did not have}
function figMesh(kit, opt){
  const L = figParts(kit, opt); if (!L) return null; const K = wkKitOf(kit), sex = K.f ? 'f' : 'm', got = [], miss = []; let n = 0;
  for (const [name, range] of L){ const o = figPart(name, kit, sex); if (!o){ miss.push(name); continue; }
    const a = range ? range[0] : 0, cnt = range ? range[1] : o.p.length / 3; got.push([name, o, a, cnt]); n += cnt; }
  const M = {p:new Float32Array(n * 3), n:new Float32Array(n * 3), c:new Float32Array(n * 4), j:new Uint8Array(n * 4), w:new Uint8Array(n * 4), cnt:n, sex, parts:[], miss}; let at = 0;
  for (const [name, o, a, cnt] of got){
    M.p.set(o.p.subarray(a * 3, (a + cnt) * 3), at * 3); M.n.set(o.n.subarray(a * 3, (a + cnt) * 3), at * 3); M.c.set(o.c.subarray(a * 4, (a + cnt) * 4), at * 4);
    M.j.set(o.j.subarray(a * 4, (a + cnt) * 4), at * 4); M.w.set(o.w.subarray(a * 4, (a + cnt) * 4), at * 4); M.parts.push([name, at, cnt]); at += cnt; }
  return M;
}
// the trunk's profile of a body in what it wears (figpose.js figProfile): the body's garment over the trunk (torso: the part's
// name), the trousers' top under its hem, and the life jacket over it when one is worn (vest: its part's name). Measured once for
// each. And the head's measures for a body (figHead).
const FIGPROF = {}, FIGHEAD = {};
function figProfOf(sex, torso, vest){
  const k = (sex === 'f' ? 'f' : 'm') + '|' + torso + '|' + (vest || ''); if (k in FIGPROF) return FIGPROF[k];
  const G = glbHas('worker') ? glbLoad('worker') : null, sk = G && G.sk ? figSkelOf(sex) : null; if (!sk) return null;
  return FIGPROF[k] = figProfile([glbPeek(G, sex === 'f' ? 'thighF' : 'thigh'), glbPeek(G, torso), vest ? glbPeek(G, vest) : null], sk);
}
function figHeadOf(sex){
  const k = sex === 'f' ? 'f' : 'm'; if (k in FIGHEAD) return FIGHEAD[k];
  const G = glbHas('worker') ? glbLoad('worker') : null, sk = G && G.sk ? figSkelOf(sex) : null, o = sk ? glbPeek(G, k === 'f' ? 'headF' : 'head') : null; if (!o) return FIGHEAD[k] = null;
  const H = figHead(o, sk); H.P = figProfile([o], sk, FIG_HEADP); return FIGHEAD[k] = H;   // (P: the head's own profile, the face's front by height and side)
}
// The figure built once into a mesh (FB7: the people in the skiff and on boats seen from outside): posed standing or seated on the
// processor (figpose.js figStand, figFromJoints, figSkin) and added to the builder B with its feet at (x, y, z), facing -z, at the size
// people have on board (WK_S). hands: [left, right] where given (nothing: down by the sides, or on the knees seated). False when the
// model is not there.
function figBake(B, x, y, z, seated, hands, kit){
  if (!glbHas('worker')) return false; const M = figMesh(kit, {}); if (!M || !M.cnt) return false;
  const sk = figSkelOf(M.sex), S = WK_S, ex = glbLoad('worker').ex, o = figFromJoints(sk, figStand(sk, seated, hands ? hands.map(h => [(h[0] - x) / S, (h[1] - y) / S, (h[2] - z) / S]) : null, S));
  figGrip(ex, M.sex, 'relax', o.local); const Q = figSkin(M.p, M.n, M.j, M.w, figPose(sk, o.local, o.root).M);
  for (let i = 0; i < M.cnt; i++) B.v([x + Q.p[i * 3] * S, y + Q.p[i * 3 + 1] * S, z + Q.p[i * 3 + 2] * S], [Q.n[i * 3], Q.n[i * 3 + 1], Q.n[i * 3 + 2]], [M.c[i * 4], M.c[i * 4 + 1], M.c[i * 4 + 2], M.c[i * 4 + 3]]);
  return true;
}
// a figure's mesh as draw calls of at most maxB bones each (figpose.js figSplit): [{p, n, c, j, w, cnt, bones}], j counted in the draw
// call's own palette (bones: which of the skeleton's bones it holds, in order). One draw call, the mesh itself, when maxB holds all.
function figDraws(M, maxB){
  const G = figSplit(M.j, M.w, maxB, FIG_BONES); if (G.length === 1 && !G[0].tris) return [Object.assign({bones:G[0].bones}, M)];
  return G.map(g => { const n = g.tris.length * 3, D = {p:new Float32Array(n * 3), n:new Float32Array(n * 3), c:new Float32Array(n * 4), j:new Uint8Array(n * 4), w:new Uint8Array(n * 4), cnt:n, bones:g.bones}, slot = {};
    g.bones.forEach((b, i) => { slot[b] = i; });
    g.tris.forEach((t, q) => { const a = t * 3, b = q * 3; D.p.set(M.p.subarray(a * 3, a * 3 + 9), b * 3); D.n.set(M.n.subarray(a * 3, a * 3 + 9), b * 3); D.c.set(M.c.subarray(a * 4, a * 4 + 12), b * 4); D.w.set(M.w.subarray(a * 4, a * 4 + 12), b * 4);
      for (let k = 0; k < 12; k++) D.j[b * 4 + k] = M.w[a * 4 + k] > 0 ? slot[M.j[a * 4 + k]] : 0; });
    return D; });
}
// the bones of a draw call out of a pose's matrices (figPose's M): what goes to the shader's uB
function figPal(M, bones){ if (bones.length * 12 === M.length) return M; const o = new Float32Array(bones.length * 12); bones.forEach((b, i) => { o.set(M.subarray(b * 12, b * 12 + 12), i * 12); }); return o; }
// a figure's mesh for a device that bends it on the processor (view3d/12-skiff.js): the corners that are the same in every way (place,
// normal, colour, bones and weights) made one, and the triangles by index. The mesh has its triangles' corners one by one, some 27 000;
// welded they are a quarter of that, and the reckoning with them. {p, n, c, j, w, cnt, ix (Uint16Array), sex}
function figWeld(M){
  const at = new Map(), keep = [], ix = new Uint16Array(M.cnt), P = new Int32Array(M.p.buffer, M.p.byteOffset, M.cnt * 3), N = new Int32Array(M.n.buffer, M.n.byteOffset, M.cnt * 3), C = new Int32Array(M.c.buffer, M.c.byteOffset, M.cnt * 4);
  for (let i = 0; i < M.cnt; i++){ const a = i * 3, b = i * 4, k = P[a] + ',' + P[a + 1] + ',' + P[a + 2] + ',' + N[a] + ',' + N[a + 1] + ',' + N[a + 2] + ',' + C[b] + ',' + C[b + 1] + ',' + C[b + 2] + ',' + C[b + 3] + ',' + M.j[b] + ',' + M.j[b + 1] + ',' + M.j[b + 2] + ',' + M.j[b + 3] + ',' + M.w[b] + ',' + M.w[b + 1] + ',' + M.w[b + 2] + ',' + M.w[b + 3];
    let q = at.get(k); if (q === undefined){ if (keep.length > 65535) return null; at.set(k, q = keep.length); keep.push(i); } ix[i] = q; }
  const n = keep.length, D = {p:new Float32Array(n * 3), n:new Float32Array(n * 3), c:new Float32Array(n * 4), j:new Uint8Array(n * 4), w:new Uint8Array(n * 4), cnt:n, ix, sex:M.sex};
  keep.forEach((i, q) => { for (let k = 0; k < 3; k++){ D.p[q * 3 + k] = M.p[i * 3 + k]; D.n[q * 3 + k] = M.n[i * 3 + k]; } for (let k = 0; k < 4; k++){ D.c[q * 4 + k] = M.c[i * 4 + k]; D.j[q * 4 + k] = M.j[i * 4 + k]; D.w[q * 4 + k] = M.w[i * 4 + k]; } });
  return D;
}
// a side view of a type as SVG (bow to the right), from the same spec as the 3D model: the market draws it on every card, with or
// without WebGL. Colours from the spec; the hull below the waterline in bottom paint.
function vesselSVG(type, w, h){
  const pic = glbData('pic', type); if (pic) return '<img class="vimg" alt="" src="data:image/webp;base64,' + pic + '">';   // the rendered side view of a detailed model
  const V = VESSELS[type], sp = vesselSpec(type); if (!V || !sp) return '';
  const H = Object.assign({L:V.len, B:V.beam, T:V.draft}, sp.hull), hs = hullShape(H), col = H.col || {};
  const rgb = c => 'rgb(' + c.slice(0, 3).map(v => Math.round(v * 255)).join(',') + ')';
  const N = 40, top = [], bot = [];
  for (let i = 0; i <= N; i++){ const s = i / N; top.push([-hs.zAt(s, 1), hs.sh(s)]); }
  for (let i = N; i >= 0; i--){ const s = i / N; bot.push([-hs.zAt(s, 0), -hs.kb(s) - hs.keelD(s)]); }
  const hull = top.concat(bot), parts = [];
  let roof = null, maxY = Math.max(...top.map(q => q[1])), blockTop = null;
  for (const [kind, p] of sp.parts){
    const base = p.on === 'house' && roof != null ? roof : p.on === 'block' && blockTop != null ? blockTop : null;
    if (kind === 'house'){ const y0 = p.deckY != null ? p.deckY : p.on === 'block' && blockTop != null ? blockTop : hs.deckY(hs.sOf((p.zf + p.za) / 2)), y1 = y0 + p.h, rk = p.rake || 0;
      parts.push(['poly', [[-p.zf, y0], [-p.za, y0], [-p.za, y1], [-(p.zf + rk), y1]], rgb(p.col || VC.white)]);
      parts.push(['poly', [[-p.zf - rk * (p.sill / p.h), y0 + p.sill], [-p.za + 0.15, y0 + p.sill], [-p.za + 0.15, y1 - 0.18], [-(p.zf + rk * ((p.h - 0.18) / p.h)), y1 - 0.18]], '#27323b']);
      parts.push(['poly', [[-(p.zf + rk) + 0.12, y1], [-p.za - 0.12, y1], [-p.za - 0.12, y1 + 0.09], [-(p.zf + rk) + 0.12, y1 + 0.09]], rgb(p.roof || p.col || VC.white)]); roof = y1 + 0.09; maxY = Math.max(maxY, roof); }
    else if (kind === 'block'){ const y0 = hs.deckY(hs.sOf((p.zf + p.za) / 2)), y1 = y0 + p.h; parts.push(['poly', [[-p.zf, y0], [-p.za, y0], [-p.za, y1], [-p.zf, y1]], rgb(p.col || VC.white)]); blockTop = y1 + 0.1; maxY = Math.max(maxY, blockTop); }
    else if (kind === 'shelter'){ blockTop = hs.sh(hs.sOf((p.zf + p.za) / 2)) + 0.08; }
    else if (kind === 'mast'){ const b0 = base != null ? base : hs.deckY(hs.sOf(p.z)), y1 = b0 + (p.h || 2.4); parts.push(['line', [[-p.z, b0], [-p.z, y1]], '#d9dde0', 0.09]); parts.push(['line', [[-p.z - 0.35, b0 + (p.h || 2.4) * 0.72], [-p.z + 0.35, b0 + (p.h || 2.4) * 0.72]], '#d9dde0', 0.06]); maxY = Math.max(maxY, y1); }
    else if (kind === 'gallows'){ const s = hs.sOf(p.z), y0 = hs.deckY(s), y1 = y0 + (p.h || 2.6); parts.push(['line', [[-p.z, y0], [-p.z + 0.15, y1]], rgb(p.col || VC.yellow), 0.12]); maxY = Math.max(maxY, y1); }
    else if (kind === 'exhaust' || kind === 'funnel'){ const b0 = base != null ? base : hs.deckY(hs.sOf(p.z)), y1 = b0 + (p.h || 2); parts.push(['line', [[-p.z, b0], [-p.z, y1]], kind === 'funnel' ? rgb(p.col || VC.navy) : '#1c1f22', kind === 'funnel' ? (p.l || 1.5) : 0.14]); maxY = Math.max(maxY, y1); }
    else if (kind === 'gantry'){ const y0 = hs.deckY(hs.sOf(p.z)), y1 = y0 + (p.h || 6); parts.push(['line', [[-p.z, y0], [-p.z, y1]], rgb(p.col || VC.yellow), 0.45]); maxY = Math.max(maxY, y1); }
    else if (kind === 'crane'){ const b0 = base != null ? base : hs.deckY(hs.sOf(p.z)), y1 = b0 + (p.h || 3); parts.push(['line', [[-p.z, b0], [-p.z, y1], [-p.z + (p.reach || 4) * 0.5, y1 + (p.reach || 4) * 0.6]], rgb(p.col || VC.yellow), 0.16]); maxY = Math.max(maxY, y1 + (p.reach || 4) * 0.6); }
  }
  const x0 = -V.len / 2 - 0.6, x1 = V.len / 2 + 0.6, yMin = -V.draft - 0.3, yMax = maxY + 0.4, f = q => q.map(([x, y]) => x.toFixed(2) + ',' + (-y).toFixed(2)).join(' ');
  const id = 'vs' + type, wl = '<clipPath id="' + id + '"><polygon points="' + f(hull) + '"/></clipPath>';
  let svg = '<svg class="vsvg" viewBox="' + x0.toFixed(2) + ' ' + (-yMax).toFixed(2) + ' ' + (x1 - x0).toFixed(2) + ' ' + (yMax - yMin).toFixed(2) + '"' + (w ? ' width="' + w + '"' : '') + (h ? ' height="' + h + '"' : '') + ' preserveAspectRatio="xMidYMid meet"><defs>' + wl + '</defs>';
  for (const pt of parts.filter(q => q[0] === 'line' && q[1][0][1] < 0.5)) svg += '<polyline points="' + f(pt[1]) + '" fill="none" stroke="' + pt[2] + '" stroke-width="' + pt[3] + '"/>';
  svg += '<polygon points="' + f(hull) + '" fill="' + rgb(col.hull || VC.white) + '"/>';
  if (col.lower && H.bandY) svg += '<rect x="' + x0 + '" y="' + (-H.bandY) + '" width="' + (x1 - x0) + '" height="' + (H.bandY + 0.1) + '" fill="' + rgb(col.lower) + '" clip-path="url(#' + id + ')"/>';
  svg += '<rect x="' + x0 + '" y="-0.1" width="' + (x1 - x0) + '" height="0.2" fill="' + rgb(col.boot || VC.black) + '" clip-path="url(#' + id + ')"/>';
  svg += '<rect x="' + x0 + '" y="0.02" width="' + (x1 - x0) + '" height="' + (V.draft + 1) + '" fill="' + rgb(col.bottom || VC.afRed) + '" clip-path="url(#' + id + ')"/>';
  if (col.stripe) svg += '<polyline points="' + f(top.map(([x, y]) => [x, y - (H.stripeW || 0.14) / 2])) + '" fill="none" stroke="' + rgb(col.stripe) + '" stroke-width="' + (H.stripeW || 0.14) + '" clip-path="url(#' + id + ')"/>';
  for (const pt of parts) svg += pt[0] === 'poly' ? '<polygon points="' + f(pt[1]) + '" fill="' + pt[2] + '"/>' : pt[1][0][1] < 0.5 ? '' : '<polyline points="' + f(pt[1]) + '" fill="none" stroke="' + pt[2] + '" stroke-width="' + pt[3] + '"/>';
  svg += '<line x1="' + x0 + '" y1="0" x2="' + x1 + '" y2="0" stroke="rgba(30,90,140,.45)" stroke-width="0.05"/></svg>';
  return svg;
}

// ===== the deck map: where people can walk on each type (the crew plan, docs/mannskap-plan.md) =====
// Read straight off the model's triangles, so it follows every model (Blender or built here) without a hand-drawn plan: a grid of
// DM_C m cells over the boat; a cell is a floor where an upward face lies under its centre with nothing over it for 1.85 m, and it is
// barred where anything stands in a person's body (0.25 to 1.7 m over the floor) within the cell. From the deck's work places the
// floors are joined where a step is at most DM_STEP, so a roof, the gunwale cap and the bleeding tub are not deck, but a hatch is.
// Walls, bulwarks and the house's sides bar the cells they pass through, and a door is where they do not. Nothing here touches WebGL.
// (29.12.2026: where a model has the part walk, the boat without her small fittings, it is read off that: vesselModel is what others see
// of her, and there a batten over the hatch or a hinge a few centimetres high barred its cell; tools/boats/mellom.mjs)
const DM_C = 0.2, DM_STEP = 0.45, DM_HEAD = 1.85, DM_BODY = [0.25, 1.7], DECKMAP = {};
function deckMap(type){
  if (type in DECKMAP) return DECKMAP[type];
  const m = vesselModel(type), G = m && m.geo; if (!m || !G){ DECKMAP[type] = null; return null; }
  const w = glbPart(type, 'walk') || m.o, P = Array.from(w.p), NN = Array.from(w.n), nSolid = P.length / 9, gl = m.glass && m.glass.p ? m.glass.p : [], gn = m.glass && m.glass.n ? m.glass.n : [];
  for (let i = 0; i < gl.length; i++){ P.push(gl[i]); NN.push(gn[i] != null ? gn[i] : 0); }
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < P.length; i += 3){ if (P[i] < x0) x0 = P[i]; if (P[i] > x1) x1 = P[i]; if (P[i + 2] < z0) z0 = P[i + 2]; if (P[i + 2] > z1) z1 = P[i + 2]; }
  x0 = Math.floor(x0 / DM_C) * DM_C; z0 = Math.floor(z0 / DM_C) * DM_C; const nx = Math.ceil((x1 - x0) / DM_C) + 1, nz = Math.ceil((z1 - z0) / DM_C) + 1, N = nx * nz;
  if (N > 60000){ DECKMAP[type] = null; return null; }
  // the triangles by the cells their footprint covers
  const bins = new Array(N); for (let k = 0; k < N; k++) bins[k] = null;
  const nt = P.length / 9, tri = new Float32Array(nt * 12);   // ax ay az bx by bz cx cy cz ny, and the face's slopes dy/dx dy/dz (NaN when it stands on end)
  for (let t = 0; t < nt; t++){ const o = t * 9, ax = P[o], ay = P[o + 1], az = P[o + 2], bx = P[o + 3], by = P[o + 4], bz = P[o + 5], cx = P[o + 6], cy = P[o + 7], cz = P[o + 8];
    const nY = (NN[o + 1] + NN[o + 4] + NN[o + 7]) / 3;   // the model's own normals (the winding is not to be trusted in every builder)
    const ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az, wX = uy * vz - uz * vy, wY = uz * vx - ux * vz, wZ = ux * vy - uy * vx, wl = Math.hypot(wX, wY, wZ) || 1;
    const steep = Math.abs(wY / wl) < 0.25;
    tri.set([ax, ay, az, bx, by, bz, cx, cy, cz, nY, steep ? NaN : -wX / wY, steep ? NaN : -wZ / wY], t * 12);
    const i0 = Math.max(0, Math.floor((Math.min(ax, bx, cx) - x0) / DM_C)), i1 = Math.min(nx - 1, Math.floor((Math.max(ax, bx, cx) - x0) / DM_C));
    const j0 = Math.max(0, Math.floor((Math.min(az, bz, cz) - z0) / DM_C)), j1 = Math.min(nz - 1, Math.floor((Math.max(az, bz, cz) - z0) / DM_C));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){ const k = j * nx + i; (bins[k] || (bins[k] = [])).push(t); } }
  // the height of triangle t over (x, z), or NaN when it does not cover the point
  const yAt = (t, x, z) => { const o = t * 12, ax = tri[o], az = tri[o + 2], bx = tri[o + 3], bz = tri[o + 5], cx = tri[o + 6], cz = tri[o + 8];
    const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (Math.abs(d) < 1e-9) return NaN;
    const l0 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, l1 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, l2 = 1 - l0 - l1;
    return l0 >= -1e-6 && l1 >= -1e-6 && l2 >= -1e-6 ? l0 * tri[o + 1] + l1 * tri[o + 4] + l2 * tri[o + 7] : NaN; };
  // whether triangle t (its footprint) touches the cell square [sx0, sx1] × [sz0, sz1] (separating axes in the plan)
  const touches = (t, sx0, sx1, sz0, sz1) => { const o = t * 12, X = [tri[o], tri[o + 3], tri[o + 6]], Z = [tri[o + 2], tri[o + 5], tri[o + 8]];
    if (Math.max(...X) < sx0 || Math.min(...X) > sx1 || Math.max(...Z) < sz0 || Math.min(...Z) > sz1) return false;
    for (let e = 0; e < 3; e++){ const f = (e + 1) % 3, ex = X[f] - X[e], ez = Z[f] - Z[e], nx_ = -ez, nz_ = ex;   // the edge normal as an axis
      let tmin = 1e9, tmax = -1e9; for (let q = 0; q < 3; q++){ const v = X[q] * nx_ + Z[q] * nz_; if (v < tmin) tmin = v; if (v > tmax) tmax = v; }
      let smin = 1e9, smax = -1e9; for (const [px, pz] of [[sx0, sz0], [sx1, sz0], [sx0, sz1], [sx1, sz1]]){ const v = px * nx_ + pz * nz_; if (v < smin) smin = v; if (v > smax) smax = v; }
      if (tmax < smin || tmin > smax) return false; }
    return true; };
  // every cell: its candidate floors (upward faces with head room), and the floors barred by something in the body
  const floors = new Array(N), H = new Float32Array(N).fill(NaN), bar = new Uint8Array(N);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++){ const k = j * nx + i, B = bins[k]; if (!B) continue; const x = x0 + (i + 0.5) * DM_C, z = z0 + (j + 0.5) * DM_C, hits = [];
    for (const t of B){ const y = yAt(t, x, z); if (y === y) hits.push([y, t < nSolid ? tri[t * 12 + 9] : 0]); }   // (glass bars, but is never a floor: the new snekke's raked windscreen joined the deck to the coach roof and the hard top, 29.12.2026)
    const pane = hits.filter(h => h[1] === 0).map(h => h[0]); if (pane.length) for (const h of hits) if (pane.some(y => Math.abs(h[0] - y) < 0.02)) h[1] = 0;   // (nor is the frame that lies against the pane: the juksebat's, under her raked front windows)
    hits.sort((a, b) => a[0] - b[0]); const F = [];
    for (let h = 0; h < hits.length; h++){ if (Math.abs(hits[h][1]) < 0.55) continue; const y = hits[h][0]; let clear = true;   // |n|: the kit's deck grids carry their normals turned down
      for (let q = h + 1; q < hits.length; q++){ if (hits[q][0] > y + DM_HEAD) break; if (hits[q][0] > y + 0.05){ clear = false; break; } }
      if (!clear) continue;
      // anything standing in the body over this floor bars it: a wall, a rail post, a tub, the house's side (the footprint test catches the vertical faces the point test cannot)
      let barred = false; const sx0 = x - DM_C / 2, sx1 = x + DM_C / 2, sz0 = z - DM_C / 2, sz1 = z + DM_C / 2;
      for (const t of B){ const o = t * 12; let ymin = Math.min(tri[o + 1], tri[o + 4], tri[o + 7]), ymax = Math.max(tri[o + 1], tri[o + 4], tri[o + 7]);
        if (tri[o + 10] === tri[o + 10]){   // a sloping face: its height inside this cell, from the plane through its corners
          const yc = tri[o + 1] + tri[o + 10] * (x - tri[o]) + tri[o + 11] * (z - tri[o + 2]), sp = (Math.abs(tri[o + 10]) + Math.abs(tri[o + 11])) * DM_C / 2;
          ymin = Math.max(ymin, yc - sp); ymax = Math.min(ymax, yc + sp); if (ymin > ymax) continue; }
        if (ymax < y + DM_BODY[0] || ymin > y + DM_BODY[1]) continue; if (touches(t, sx0, sx1, sz0, sz1)){ barred = true; break; } }
      F.push([y, barred]); }
    if (F.length) floors[k] = F; }
  // the deck's heights: the anchors' deck.y, and where the crew stand today (crewSpots, 4 cm over their deck); nothing more than 0.8 m
  // under the lowest of them is deck (the hold's floor, the bilge)
  const levels = []; if (G.deck) levels.push(G.deck.y); for (const c of G.crewSpots || []) levels.push(c[1] - 0.04); if (G.work) levels.push(G.work.table[1]);
  const yLow = levels.length ? Math.min(...levels) : 0;
  for (let k = 0; k < N; k++) if (floors[k]){ const F = floors[k].filter(f => f[0] >= yLow - 0.8); floors[k] = F.length ? F : null; }
  // joined into parts, floor by floor (a cell can carry two levels, the working deck and the shelter deck over it): a neighbour's
  // floor within a step joins the part. The deck is the biggest part at the anchors' deck height, else at a crew spot's height, else
  // the biggest of all. A roof, the gunwale cap and the bleeding tub are not deck; a platform or a foredeck up a ladder is joined by a
  // link (deckPoints), not by the fill.
  const cellOf = (x, z) => { const i = Math.floor((x - x0) / DM_C), j = Math.floor((z - z0) / DM_C); return i >= 0 && j >= 0 && i < nx && j < nz ? j * nx + i : -1; };
  const lab = new Array(N), size = [], hitDeck = [], hitSpot = [], ys = []; let nl = 0;
  for (let k = 0; k < N; k++) lab[k] = floors[k] ? floors[k].map(() => -1) : null;
  const nearAny = (y, L) => L.some(v => Math.abs(v - y) <= 0.45);
  const spotLv = (G.crewSpots || []).map(c => c[1] - 0.04), deckLv = G.deck ? [G.deck.y] : [];
  for (let k0 = 0; k0 < N; k0++){ if (!floors[k0]) continue; for (let f0 = 0; f0 < floors[k0].length; f0++){ if (lab[k0][f0] >= 0 || floors[k0][f0][1]) continue;
    const L = nl++; size.push(0); hitDeck.push(0); hitSpot.push(0); ys.push(0); lab[k0][f0] = L; const stack = [[k0, f0]];
    while (stack.length){ const [k, fi] = stack.pop(), y = floors[k][fi][0], i = k % nx, j = (k - i) / nx; size[L]++; ys[L] += y; if (nearAny(y, deckLv)) hitDeck[L]++; if (nearAny(y, spotLv)) hitSpot[L]++;
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue; const q = jj * nx + ii, Fq = floors[q]; if (!Fq) continue;
        let pick = -1; for (let g = 0; g < Fq.length; g++) if (Math.abs(Fq[g][0] - y) <= DM_STEP && (pick < 0 || Math.abs(Fq[g][0] - y) < Math.abs(Fq[pick][0] - y))) pick = g;
        if (pick < 0 || lab[q][pick] >= 0) continue; if (Fq[pick][1]){ bar[q] = 1; continue; } lab[q][pick] = L; stack.push([q, pick]); } } } }
  // the deck: the part with most cells at the anchors' deck height (a chain of steps can tie the gunwale cap to the sole of an open
  // boat, so a part is weighed by its cells at the level, not its size), else at a crew spot's height, else the biggest part
  let main = -1, best = 0; const choose = w => { for (let L = 0; L < nl; L++){ const v = w(L); if (v > best){ best = v; main = L; } } return main >= 0; };
  choose(L => hitDeck[L]) || choose(L => hitSpot[L]) || choose(L => size[L]);
  const yDeck = main >= 0 ? ys[main] / size[main] : yLow;
  // the other parts one can get to: a part of some size whose edge comes within 0.6 m of the deck's (or of a part already joined),
  // up to 1.6 m higher (the foredeck, a step up to the house's side deck) or 1.2 m lower (the stern platform), or at the same level
  // past a bar (a gate in the bulwark, the squeeze past the engine box): the nearest pair of cells becomes a link, a ladder or a
  // step the way goes over (deckPath), slower than the deck. Chained three times, so a part up a part is reached too.
  const onDeck = new Set([main]), links = [], cellsOf = L => { const out = []; for (let k = 0; k < N; k++){ const lb = lab[k]; if (lb) for (let g = 0; g < lb.length; g++) if (lb[g] === L) out.push([k, g]); } return out; };
  // a cell under two levels that are both deck (the working deck and the shelter deck over it) stands for the deck itself, else for the bigger part
  const inDeck = new Int32Array(N).fill(-1); const refresh = () => { for (let k = 0; k < N; k++){ inDeck[k] = -1; const lb = lab[k]; if (!lb) continue;
    for (let g = 0; g < lb.length; g++) if (onDeck.has(lb[g]) && (inDeck[k] < 0 || lb[g] === main || (lb[inDeck[k]] !== main && size[lb[g]] > size[lb[inDeck[k]]]))) inDeck[k] = g; } };
  // a roof over a room with a floor of its own (the havsjark's wheelhouse amidships, 1.3 m over the forecastle's walkway beside it) is
  // no deck: a part most of whose cells lie DM_HEAD or more over another floor within two cells, with no crew spot or deck anchor on
  // it, is not linked (01.11.2026; a shelter deck one walks on is reached by a hand-set link or carries the crew's places)
  const roofOver = L => { if (hitDeck[L] || hitSpot[L]) return false; let over = 0;
    const room = (q, y, near) => floors[q] && floors[q].some((f, h) => f[0] <= y - DM_HEAD + 0.05 && f[0] >= yLow - 0.3 && (f[1] || size[lab[q][h]] >= 20) && !(near && lab[q][h] === main));
    for (const [k, g] of cellsOf(L)){ const y = floors[k][g][0], i = k % nx, j = (k - i) / nx; let hit = false;   // (within two cells a room's floor that is not the deck itself: the visor over the front windows, the lip)
      for (let dj = -2; dj <= 2 && !hit; dj++) for (let di = -2; di <= 2 && !hit; di++){ const ii = i + di, jj = j + dj; if (ii >= 0 && jj >= 0 && ii < nx && jj < nz && room(jj * nx + ii, y, di || dj)) hit = true; }
      if (hit) over++; }   // (a room's floor, its furniture's cells too: not below the deck and not a scrap; the hull's bottom under a forecastle is no room)
    return over > size[L] / 2; };
  for (let round = 0; round < 3; round++){ refresh(); let added = false;
    for (let L = 0; L < nl; L++){ if (onDeck.has(L) || size[L] < 20 || roofOver(L)) continue; let best = null;
      for (const [k, g] of cellsOf(L)){ if (inDeck[k] >= 0) continue; const y = floors[k][g][0], i = k % nx, j = (k - i) / nx;   // (a cell the deck already stands for cannot be the part's end of the link)
        for (let dj = -3; dj <= 3; dj++) for (let di = -3; di <= 3; di++){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue; const q = jj * nx + ii, gq = inDeck[q]; if (gq < 0) continue;
          const d = Math.hypot(di, dj) * DM_C, dy = y - floors[q][gq][0]; if (d > 0.6 || dy > 1.6 || dy < -1.2) continue;   // (a roof lies higher than 1.6 m; a stair to a shelter deck is a hand-set link) if (Math.abs(dy) < DM_STEP && d <= DM_C * 1.5) continue;   // a step this small the fill would have taken: it is barred, so a gap stays a gap unless something lies between
          const sc = d + Math.abs(dy) * 0.2; if (!best || sc < best.sc) best = {sc, a:q, b:k, g, dy}; } }
      if (best){ onDeck.add(L); links.push([best.a, best.b, Math.round(best.dy * 100) / 100]); added = true; } }
    // the stairs the model names (anchors.stairs: [{from, to}], points in the game's frame on the two floors; kyst15's stair to the
    // shelter deck, the havsjark's steps up to the forecastle beside the wheelhouse, 01.11.2026): a link from the deck's floor at the
    // foot to the part at the head. The foot is on the floor it names: where the map holds a lower deck there, the stair is no way from it
    // (the trawler's stair to the bridge deck went five metres straight up from her trawl deck, 24.12.2026)
    refresh();
    for (const st of Array.isArray(G.stairs) ? G.stairs : []){ const a = st && st.from, b = st && st.to; if (!a || !b) continue; const ka = cellOf(a[0], a[2]), kb = cellOf(b[0], b[2]); if (ka < 0 || kb < 0 || inDeck[ka] < 0 || !floors[kb] || Math.abs(floors[ka][inDeck[ka]][0] - a[1]) > 0.6) continue;
      let g = -1; for (let h = 0; h < floors[kb].length; h++) if (lab[kb][h] >= 0 && Math.abs(floors[kb][h][0] - b[1]) < 0.3 && (g < 0 || Math.abs(floors[kb][h][0] - b[1]) < Math.abs(floors[kb][g][0] - b[1]))) g = h;
      if (g < 0) continue; if (!onDeck.has(lab[kb][g])){ onDeck.add(lab[kb][g]); added = true; } if (!links.some(l => l[0] === ka && l[1] === kb)) links.push([ka, kb, Math.round((floors[kb][g][0] - floors[ka][inDeck[ka]][0]) * 100) / 100]); }
    if (!added) break; }
  refresh();
  // what the deck cannot reach on foot or by a link (a part that lies over deck cells keeps only the cells of its own) is dropped
  const prune = () => { const seen = new Uint8Array(N), LK = {}; for (const [a, b] of links){ (LK[a] || (LK[a] = [])).push(b); (LK[b] || (LK[b] = [])).push(a); }
    const yOf = k => floors[k][inDeck[k]][0]; let k0 = -1; for (let k = 0; k < N && k0 < 0; k++) if (inDeck[k] >= 0 && lab[k][inDeck[k]] === main) k0 = k;
    if (k0 >= 0){ const st = [k0]; seen[k0] = 1;
      while (st.length){ const k = st.pop(), i = k % nx, j = (k - i) / nx, y = yOf(k);
        for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue; const q = jj * nx + ii; if (seen[q] || inDeck[q] < 0 || Math.abs(yOf(q) - y) > DM_STEP) continue; seen[q] = 1; st.push(q); }
        for (const q of LK[k] || []) if (!seen[q] && inDeck[q] >= 0){ seen[q] = 1; st.push(q); } }
      for (let k = 0; k < N; k++) if (!seen[k]) inDeck[k] = -1; } };
  prune();
  for (let i = links.length - 1; i >= 0; i--){ const [a, b] = links[i]; if (inDeck[a] < 0 || inDeck[b] < 0 || links.findIndex(l => l[0] === a && l[1] === b) !== i) links.splice(i, 1); }
  const parts = []; for (let L = 0; L < nl; L++) if (size[L] >= 8) parts.push({n:size[L], y:Math.round(ys[L] / size[L] * 100) / 100, main:L === main, on:onDeck.has(L)}); parts.sort((a, b) => b.n - a.n);
  for (let k = 0; k < N; k++) H[k] = inDeck[k] >= 0 ? floors[k][inDeck[k]][0] : NaN;
  // (a link's head on the floor it was made for: where the head lies over a lower deck the map holds the lower floor in that cell, and the
  // way went on along the lower deck under the stair, through it: the snow crab boat's stair to the shelter deck, crewclip 125f. The
  // head moves to the nearest cell with that floor, four cells (0.8 m) each way at most; none, or only its own foot, and the link is no way)
  for (let i = links.length - 1; i >= 0; i--){ const l = links[i], [a, b, dy] = l, yb = H[a] + dy; if (Math.abs(H[b] - yb) <= 0.3) continue;
    const bi = b % nx, bj = (b - bi) / nx; let best = -1, bd = Infinity;
    for (let dj = -4; dj <= 4; dj++) for (let di = -4; di <= 4; di++){ const ii = bi + di, jj = bj + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue; const q = jj * nx + ii;
      if (!(H[q] === H[q]) || Math.abs(H[q] - yb) > 0.3) continue; const d = Math.hypot(di, dj); if (d < bd){ bd = d; best = q; } }
    if (best >= 0 && best !== a && !links.some(m => m !== l && m[0] === a && m[1] === best)) l[1] = best; else links.splice(i, 1); }
  // (a deck whose only way up was a link that fell away here is not on the map either: the deck houses of the big boats, 24.12.2026, where
  // the shelter deck over the working deck kept its cells and gave the hands doors and places nobody could walk to)
  prune(); for (let k = 0; k < N; k++) if (inDeck[k] < 0) H[k] = NaN;
  for (let i = links.length - 1; i >= 0; i--) if (H[links[i][0]] !== H[links[i][0]] || H[links[i][1]] !== H[links[i][1]]) links.splice(i, 1);
  const LINK = {}; for (const [a, b] of links){ (LINK[a] || (LINK[a] = [])).push(b); (LINK[b] || (LINK[b] = [])).push(a); }
  let n = 0; for (let k = 0; k < N; k++) if (H[k] === H[k]) n++;
  const M = {type, c:DM_C, x0, z0, nx, nz, h:H, bar, n, parts, yDeck, links, LINK, cellOf, _floors:floors, _lab:lab, at(k){ const i = k % nx; return [x0 + (i + 0.5) * DM_C, H[k], z0 + ((k - i) / nx + 0.5) * DM_C]; },
    ok(k){ return k >= 0 && H[k] === H[k]; }, floorAt(x, z){ const k = cellOf(x, z); return k >= 0 && H[k] === H[k] ? H[k] : NaN; }};
  // where the segment a-b (the boat's frame) first passes through the model's surface, as a share of the way (0..1), or -1: the crew's
  // limbs are kept out of the walls, the rail and the kit with it (deckcrew.js poseClear; Jonas 23.10.2026: «Sørg også for at mannskapet
  // aldri "clipper" gjennom vegger, rekka eller andre ting»)
  M.hit = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], seen = new Set(); let best = -1;
    const i0 = Math.max(0, Math.floor((Math.min(a[0], b[0]) - x0) / DM_C)), i1 = Math.min(nx - 1, Math.floor((Math.max(a[0], b[0]) - x0) / DM_C));
    const j0 = Math.max(0, Math.floor((Math.min(a[2], b[2]) - z0) / DM_C)), j1 = Math.min(nz - 1, Math.floor((Math.max(a[2], b[2]) - z0) / DM_C));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){ const B = bins[j * nx + i]; if (!B) continue;
      for (const t of B){ if (seen.has(t)) continue; seen.add(t); const o = t * 12, ax = tri[o], ay = tri[o + 1], az = tri[o + 2];
        const e1x = tri[o + 3] - ax, e1y = tri[o + 4] - ay, e1z = tri[o + 5] - az, e2x = tri[o + 6] - ax, e2y = tri[o + 7] - ay, e2z = tri[o + 8] - az;
        const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-12) continue;
        const inv = 1 / det, sx = a[0] - ax, sy = a[1] - ay, sz = a[2] - az, u = (sx * px + sy * py + sz * pz) * inv; if (u < 0 || u > 1) continue;
        const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, v = (dx * qx + dy * qy + dz * qz) * inv; if (v < 0 || u + v > 1) continue;
        const tt = (e2x * qx + e2y * qy + e2z * qz) * inv; if (tt > 1e-4 && tt < 1 - 1e-4 && (best < 0 || tt < best)) best = tt; } }
    return best; };
  // the nearest deck cell to a point (within r m), for the places the anchors name
  M.near = (x, z, r = 1.5) => { let best = -1, bd = r * r; for (let k = 0; k < N; k++){ if (H[k] !== H[k]) continue; const p = M.at(k), d = (p[0] - x) ** 2 + (p[2] - z) ** 2; if (d < bd){ bd = d; best = k; } } return best; };
  DECKMAP[type] = M; return M;
}
// Where the wrasse pots stand in stacks on her deck (leppefiskteiner, 23.12.2026; tools/gear/lepteine.py: 0.8 by 0.4 m, 0.28 high), as
// [x, y, z, ry] each, the first ones used first: on the deck map, where a pot's whole foot stands on one floor (the deck, a hatch, the
// thwarts and the forepeak of an open boat) with nothing in the way as high as h pots, clear of the hauler, the crew's places, the tubs
// and the hatch, and with a way over the deck left between the people's places that had one. Aft of the hauler and along the sides
// first. An open boat has its gear's own place (the hand anchors' stack) for the first. Worked out once per boat type
// (his heading on the thwart at a tiller, from his seat K to the grip at rest: turned 0.75 rad off the way to it, to the side that leaves
// the grip at his right hand, RY(th) facing (-sin th, -cos th), his right (cos th, -sin th). The one rule: drawn so in 13-instruments.js
// drawSkiff, and his knees are kept clear of the pots below)
function tillerSit(K, grip){ const vx = grip[0] - K[0], vz = grip[2] - K[2], tv = Math.atan2(-vx, -vz), SKEW = 0.75; return [tv + SKEW, tv - SKEW].find(q => Math.cos(q) * vx - Math.sin(q) * vz > 0) || tv; }
const POTSPOTS = {}, POT_HX = 0.41, POT_HZ = 0.21, POT_PITCH = 0.292;
function potSpots(type, h = 5, max = 12){
  if (type in POTSPOTS) return POTSPOTS[type];
  const M = deckMap(type), m = vesselModel(type), G = m && m.geo, V = VESSELS[type]; if (!M || !G || !V) return null;
  const d = G.deck || {y:G.gw, z:2}, top = h * POT_PITCH, W = G.work || {}, A = G.skiff || {}, obs = [], men = [], at = [];
  const put = (q, r, man) => { if (!q) return; obs.push([q[0], q[2], r]); if (man) men.push([q[0], q[2]]); };
  if (G.hauler) put([G.hauler[0] - Math.sign(G.hauler[0]) * 0.45, 0, G.hauler[2]], 0.4, true);
  if (!G.hand) for (const q of G.crewSpots || []) put(q, 0.26, true);
  for (const k of ['gut', 'bleed', 'drop', 'mate']) put(W[k], 0.26, true); put(W.table, W.own ? 0.1 : 0.42);
  for (const k of ['fisher', 'skipper', 'seat']) put(A[k], 0.24, k !== 'seat'); if (A.sit && A.skipper){ const th = A.tiller && !A.wheel ? tillerSit(A.skipper, A.tiller.grip) : 0; put([A.skipper[0] - Math.sin(th) * 0.4, 0, A.skipper[2] - Math.cos(th) * 0.4], th ? 0.24 : 0.14); } if (!G.hand && G.skipperAt && Math.abs(G.skipperAt[1] - d.y) < 1) put(G.skipperAt, 0.3);
  if (G.hatch) put(Array.isArray(G.hatch) ? G.hatch : G.hatch.at, 0.45);
  // (the tubs as boxes: half their sides across and along, turned)
  const box = ((G.kit || {}).tubs || []).map(q => [q[0], q[2], q[3] || 0, 0.52, 0.62]); if (W.tub) box.push([W.tub[0], W.tub[2], W.ry || 0, 0.5 * (W.s || 1), 0.6 * (W.s || 1)]);
  const boxOff = (x, z, hx, hz) => box.every(([bx, bz, ry, qx, qz]) => { const c = Math.abs(Math.cos(ry)), s = Math.abs(Math.sin(ry)); return Math.abs(x - bx) >= hx + qx * c + qz * s || Math.abs(z - bz) >= hz + qx * s + qz * c; });
  // the floors under the foot of a pot at x, z (turned: its length fore and aft). An open boat's boards, thwarts and boxes are taken as
  // they are, also where nobody can stand: a pot spans the gaps between the boards, but rests on both its ends
  const low = (x, z) => { if (!G.hand) return M.floorAt(x, z); const k = M.cellOf(x, z), F = k >= 0 && M._floors[k]; if (F) for (const f of F) if (f[0] < d.y + 0.75) return Math.max(f[0], d.y - 0.5); return NaN; };
  const U = [-0.93, -0.5, 0, 0.5, 0.93];
  // the height a pot stands at there, or null where it does not: nothing in the way as high as the stack goes (not looked for when cheap),
  // clear of the rest, and not up on an open boat's gunwale
  const yMax = d.y + (G.hand ? 0.48 : 0.75), foot = (x, z, turned, cheap) => { const hx = turned ? POT_HZ : POT_HX, hz = turned ? POT_HX : POT_HZ, Y = []; let hi = -1e9;
    for (const [ox, oz, r] of obs){ const dx = Math.max(0, Math.abs(ox - x) - hx), dz = Math.max(0, Math.abs(oz - z) - hz); if (dx * dx + dz * dz < r * r) return null; }
    if (!boxOff(x, z, hx, hz)) return null;
    for (const q of at){ const qx = q[3] ? POT_HZ : POT_HX, qz = q[3] ? POT_HX : POT_HZ; if (Math.abs(q[0] - x) < hx + qx - 1e-6 && Math.abs(q[2] - z) < hz + qz - 1e-6) return null; }
    for (const ux of U) for (const uz of U){ const f = low(x + ux * hx, z + uz * hz); if (!(f === f)) return null; Y.push([f, turned ? uz : ux]); if (f > hi) hi = f; }
    if (hi > yMax || hi < d.y - 0.3) return null; const on = Y.filter(q => q[0] > hi - 0.09);
    if (G.hand ? on.length < 12 || !on.some(q => q[1] < -0.4) || !on.some(q => q[1] > 0.4) : on.length < Y.length) return null;
    if (cheap) return hi;
    for (const ux of U) for (const uz of U) if (M.hit([x + ux * hx, hi + top, z + uz * hz], [x + ux * hx * 0.98, hi + 0.07, z + uz * hz * 0.98]) >= 0) return null;
    // (across her closer than an oar's thickness, 4 cm: the wooden boat's oars lay between the rays above and went through a stack, 28.12.2026)
    for (let i = 0, n = Math.ceil(hx * 1.9 / 0.035); i <= n; i++) for (const uz of [-0.7, -0.25, 0.25, 0.7]){ const px = x + hx * 0.95 * (2 * i / n - 1); if (M.hit([px, hi + top, z + uz * hz], [px, hi + 0.09, z + uz * hz]) >= 0) return null; }
    for (const y of [0.12, 0.45, top - 0.1]) for (const u of U) if (M.hit([x - hx, hi + y, z + u * hz], [x + hx, hi + y, z + u * hz]) >= 0 || M.hit([x + u * hx, hi + y, z - hz], [x + u * hx, hi + y, z + hz]) >= 0) return null;
    return hi; };
  // the people's places joined by a way over the deck still, with the stacks standing: a flood from one of them
  const need = men.map(q => M.near(q[0], q[1], 0.6)).filter(k => k >= 0), flood = from => { const shut = new Uint8Array(M.nx * M.nz), seen = new Uint8Array(M.nx * M.nz), Q = [from];
    for (const q of at){ const hx = q[3] ? POT_HZ : POT_HX, hz = q[3] ? POT_HX : POT_HZ; for (let k = 0; k < shut.length; k++){ if (!M.ok(k)) continue; const p = M.at(k); if (Math.abs(p[0] - q[0]) < hx + 0.04 && Math.abs(p[2] - q[2]) < hz + 0.04) shut[k] = 1; } }
    seen[from] = 1; while (Q.length){ const k = Q.pop(), i = k % M.nx; for (const n of [i > 0 ? k - 1 : -1, i < M.nx - 1 ? k + 1 : -1, k - M.nx, k + M.nx]) if (n >= 0 && n < seen.length && !seen[n] && !shut[n] && M.ok(n) && Math.abs(M.h[n] - M.h[k]) < 0.45){ seen[n] = 1; Q.push(n); } }
    return seen; };
  const all0 = !G.hand && need.length ? flood(need[0]) : null, held = need.filter(k => all0 && all0[k]);
  const hz0 = G.hand && A.stack ? A.stack[2] : G.hauler ? G.hauler[2] + 1.6 : d.z, st = V.len < 9 ? 0.05 : 0.1, C = [], x1 = M.x0 + M.nx * M.c, z1 = M.z0 + M.nz * M.c; let best = [];
  for (let j = 0; M.z0 + j * st <= z1; j++) for (let i = 0; M.x0 + i * st <= x1; i++){ const x = +(M.x0 + i * st).toFixed(3), z = +(M.z0 + j * st).toFixed(3); for (const turned of [true, false]) if (foot(x, z, turned, true) != null) C.push([x, z, turned]); }
  // filled from the first place on, in three orders where the deck is small (turned first, athwart first, and by the fore side), the fullest kept
  for (const cost of [q => (q[2] ? 0 : 0.2), q => (q[2] ? 0.3 : 0), q => (q[2] ? 0 : 0.2) + 0.8 * q[1]]){
    const val = q => Math.abs(q[1] - hz0) * 0.5 - Math.abs(q[0]) * 1.2 + cost(q); at.length = 0;
    for (const [x, z, turned] of C.map(q => [val(q), q]).sort((a, b) => a[0] - b[0]).map(q => q[1])){ if (at.length >= max) break; const y = foot(x, z, turned); if (y == null) continue; at.push([x, y, z, turned ? Math.PI / 2 : 0]);
      if (held.length){ const F = flood(held[0]); if (held.some(k => !F[k])) at.pop(); } }
    if (at.length > best.length) best = at.slice(); if (best.length >= max) break; }
  return POTSPOTS[type] = best;
}
// Where a pot is set down on the rail as it is worked (its middle, its length along the rail, a little inboard of it): by the hand's right
// side on an open boat, aft of the hauler on the others, and clear of the stacks (potSpots: the place nearest that with no stack under it)
function potRail(type, at){
  const m = vesselModel(type), G = m && m.geo; if (!G) return null; const A = G.skiff && G.hand ? G.skiff : null, HP = G.hauler || [G.beam / 2, 0, (G.deck || {z:1}).z - 1.3], z0 = A && A.fisher ? A.fisher[2] + 0.5 : HP[2] + 0.85;
  const sg = HP[0] < 0 ? -1 : 1, x = (A && A.rail ? A.rail[0] : G.beam / 2 * sg) - sg * 0.16, y = (A && A.rail ? A.rail[1] : G.gw != null ? G.gw : (G.deck || {y:0}).y + 0.9) + 0.02;
  const free = z => (at || []).every(q => Math.abs(q[0] - x) >= 0.2 + (q[3] ? POT_HZ : POT_HX) || Math.abs(q[2] - z) >= 0.4 + (q[3] ? POT_HX : POT_HZ));
  for (let k = 0; k <= 30; k++) for (const s of k ? [-1, 1] : [1]){ const z = z0 + s * k * 0.05; if (free(z) && (!A || z >= A.fisher[2])) return [x, y, z]; }
  return [x, y, z0];
}
// a way over the deck from a to b (cells), as cells; eight neighbours, a diagonal only past two free sides, and the cells by a bar or
// an edge cost a little more, so the way keeps off the walls and the rail. Then pulled straight where the deck between is free.
// can a body step from cell k to its neighbour q? Not where something crosses between them at the knees, the hips or the chest (a rail
// across the stern, a boom, a tube between the house and the bulwark: the floor goes on under it, the person does not). Cached per map.
const DM_PASS = [0.6, 1.0, 1.45];
function deckPass(M, k, q){
  const N = M.nx * M.nz; if (!M.pc || M.pc.length !== N * 9) M.pc = new Uint8Array(N * 9);
  const d = (q - k) + M.nx + 1, di = d % M.nx, slot = di <= 2 && d >= 0 ? (d - di) / M.nx * 3 + di : -1;
  if (slot < 0 || slot > 8) return passLine(M, M.at(k), M.at(q));
  const c = M.pc[k * 9 + slot]; if (c) return c === 1; const ok = passLine(M, M.at(k), M.at(q)); M.pc[k * 9 + slot] = ok ? 1 : 2; return ok; }
function passLine(M, A, B){ for (const h of DM_PASS) if (M.hit([A[0], A[1] + h, A[2]], [B[0], B[1] + h, B[2]]) >= 0) return false; return true; }
// and over a link (a step, a ladder, a gate past a bar): level with the higher end, so a link the map made through a wall is no way
function linkPass(M, k, q){ const c = M.lp || (M.lp = {}), key = k < q ? k + ',' + q : q + ',' + k; if (c[key] != null) return c[key];
  const A = M.at(k), B = M.at(q), y = Math.max(A[1], B[1]); return (c[key] = passLine(M, [A[0], y, A[2]], [B[0], y, B[2]])); }
// the parts of a deck one can walk between (the same steps as deckPath): on the big boats the deck fore and aft of the house are two,
// and the crew go through the house between them (deckcrew.js). Cached on the map.
function deckComp(M){
  if (M.comp) return M.comp; const {nx, nz, h:H} = M, N = nx * nz, C = new Int32Array(N).fill(-1); let n = 0;
  for (let s = 0; s < N; s++){ if (!M.ok(s) || C[s] >= 0) continue; const st = [s]; C[s] = n;
    while (st.length){ const k = st.pop(), i = k % nx, j = (k - i) / nx;
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue; const q = jj * nx + ii;
        if (C[q] >= 0 || !M.ok(q) || di && dj && !(M.ok(j * nx + ii) && M.ok(jj * nx + i)) || Math.abs(H[q] - H[k]) > DM_STEP || !deckPass(M, k, q)) continue; C[q] = n; st.push(q); }
      for (const q of M.LINK[k] || []) if (C[q] < 0 && linkPass(M, k, q)){ C[q] = n; st.push(q); } }
    n++; }
  return (M.comp = C); }
// (busy: cells where somebody stands, a cost each on top, so the way goes round them where there is another way; deckcrew.js crowd)
function deckPath(M, a, b, busy){
  if (!M || !M.ok(a) || !M.ok(b)) return null; if (a === b) return [a];
  const {nx, nz, h:H} = M, N = nx * nz, g = new Float32Array(N).fill(Infinity), came = new Int32Array(N).fill(-1), open = [a]; g[a] = 0;
  const edge = k => { const i = k % nx, j = (k - i) / nx; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz || !M.ok(jj * nx + ii)) return true; } return false; };
  // (and a cell where a body would touch something within 0.2 m, a wall or the rail at shoulder height, costs more again, so the way keeps
  // the shoulders off them where there is room: Jonas 23.10.2026, «aldri "clipper" gjennom vegger, rekka eller andre ting»)
  if (!M.tight){ const TT = new Uint8Array(N); for (let k = 0; k < N; k++){ if (!M.ok(k)) continue; const p = M.at(k);
      for (const [dx, dz] of [[0.2, 0], [-0.2, 0], [0, 0.2], [0, -0.2]]) if (M.hit([p[0] + dx, p[1] + 0.35, p[2] + dz], [p[0] + dx, p[1] + 1.55, p[2] + dz]) >= 0){ TT[k] = 1; break; } } M.tight = TT; }
  // (M.avoid: cells the crew keep off where they can, the stools that stand on deck, deckcrew.js stools; costed as a tight cell)
  const EC = new Float32Array(N); for (let k = 0; k < N; k++) if (M.ok(k)) EC[k] = (edge(k) ? 0.6 : 0) + (M.tight[k] || (M.avoid && M.avoid[k]) ? 2.5 : 0) + (busy && busy[k] || 0);
  const hx = b % nx, hz = (b - hx) / nx, heur = k => { const i = k % nx, j = (k - i) / nx; return Math.hypot(i - hx, j - hz); };
  const closed = new Uint8Array(N);
  while (open.length){
    let bi = 0, bf = Infinity; for (let q = 0; q < open.length; q++){ const f = g[open[q]] + heur(open[q]); if (f < bf){ bf = f; bi = q; } }
    const k = open[bi]; open[bi] = open[open.length - 1]; open.pop(); if (k === b) break; if (closed[k]) continue; closed[k] = 1;
    const i = k % nx, j = (k - i) / nx;
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue; const q = jj * nx + ii; if (!M.ok(q) || closed[q]) continue;
      if (di && dj && !(M.ok(j * nx + ii) && M.ok(jj * nx + i))) continue; if (Math.abs(H[q] - H[k]) > DM_STEP || !deckPass(M, k, q)) continue;
      const c = g[k] + (di && dj ? 1.414 : 1) + EC[q] + Math.abs(H[q] - H[k]) * 3; if (c < g[q]){ g[q] = c; came[q] = k; if (!open.includes(q)) open.push(q); } }
    // a ladder, a step or a gate: the link's other end, at the cost of the climb
    for (const q of M.LINK[k] || []){ if (closed[q] || !linkPass(M, k, q)) continue; const c = g[k] + 3 + Math.abs(H[q] - H[k]) * 4; if (c < g[q]){ g[q] = c; came[q] = k; if (!open.includes(q)) open.push(q); } } }
  if (came[b] < 0 && b !== a) return null;
  const path = []; for (let k = b; k >= 0; k = came[k]){ path.push(k); if (k === a) break; } path.reverse(); if (path[0] !== a) return null;
  // pulled straight: skip to the furthest cell seen over free deck (sampled every half cell)
  const free = (p, q) => { const A = M.at(p), B = M.at(q), n = Math.ceil(Math.hypot(B[0] - A[0], B[2] - A[2]) / (DM_C / 2)) + 1; let last = A[1];
    for (let s = 0; s <= n; s++){ const t = s / n, k = M.cellOf(A[0] + (B[0] - A[0]) * t, A[2] + (B[2] - A[2]) * t); if (!M.ok(k) || EC[k] > 0 && s > 0 && s < n || Math.abs(H[k] - last) > DM_STEP) return false; last = H[k]; } return passLine(M, A, B); };
  const out = [path[0]]; let i = 0; while (i < path.length - 1){ let j = path.length - 1; while (j > i + 1 && !free(path[i], path[j])) j--; out.push(path[j]); i = j; }
  return out;
}
// the places on a type's deck, from the model's anchors: where the work is done and where one stands when free. Cells of the map.
// the models whose wheelhouse has no wheel and chair of its own (the Malo, the havsjark, the snekke and the hand boats have theirs
// from Blender): the view draws a simple helm kit at skipperAt for these, so the one steering has something to hold (Jonas 17.10.2026)
// ---- the lanterns after Sjøveisreglene (FOR-1975-12-01-5, rules 22–30, read on Lovdata 17.10.2026; docs/batplan.md del 11) ----
// A model's lights (G.lights: [[x, y, z], colour]) are told apart by colour and place: red and green are the side lights, the highest
// white the masthead light, a white further aft among the rest the stern light, any other white a second masthead light. What is lit
// follows the boat and what she does; nothing in port (the deck lights are another matter):
// - under way with the engine (rule 23): masthead, sides and stern; 50 m and over a second masthead light higher up; under 7 m with
//   at most 7 knots one all-round white alone (under 12 m one all-round white and the sides would do; the models carry the full set)
// - fishing (rule 26): red over white all-round, trawling green over white, no masthead light; the sides and stern only when she
//   makes way through the water; a trawler of 50 m and over also a masthead light abaft of and higher than the green one
// - at anchor (rule 30): one all-round white; 50 m and over one aft and lower as well. Aground: the anchor lights and two reds
//   one over the other (not under 12 m)
// - not under command (rule 27: engine failure, adrift): two reds one over the other, the sides and stern only when making way
// Returns [[x, y, z], colour, kind]. The day shapes (two cones point to point, the ball) are not drawn yet.
const LANT_C = {w:[1, 0.97, 0.88], r:[1, 0.12, 0.1], g:[0.1, 1, 0.35]};
function lanterns(G, V, st){
  const L = (G && G.lights) || [], isR = c => c[0] > 0.8 && c[1] < 0.4, isG = c => c[1] > 0.8 && c[0] < 0.4, out = [];
  if (!st || st.port) return out;
  // a model from the Blender round names its lanterns ([pos, colour, type]: port, stbd, masthead, allround, stern, masthead2; 'work' is a floodlight and no lantern); older ones are told apart by colour and place
  const typed = L.some(l => typeof l[2] === 'string'), T = t => L.filter(l => l[2] === t);
  const W = typed ? T('masthead').concat(T('allround')) : L.filter(l => !isR(l[1]) && !isG(l[1])).slice().sort((a, b) => b[0][1] - a[0][1]), mast = W[0] || null;
  const stern = typed ? T('stern')[0] || null : W.length > 1 ? W.slice(1).sort((a, b) => b[0][2] - a[0][2])[0] : null;
  const extra = typed ? T('masthead2') : W.filter(l => l !== mast && l !== stern), sides = typed ? T('port').concat(T('stbd')) : L.filter(l => isR(l[1]) || isG(l[1]));
  const len = (V && V.len) || 8, mt = mast ? mast[0] : [0, 3.4, 0], up = (p, dy) => [p[0], p[1] + dy, p[2]], push = (p, c, k) => out.push([p, LANT_C[c] || c, k]);
  // lights one over the other at least 2 m apart from 20 m, 1 m under (FOR-1975-12-01-5 vedlegg I 2(i), read on Lovdata 30.10.2026;
  // it was 1 m on every boat)
  const sp = len >= 20 ? 2.0 : 1.0, moving = (st.v || 0) > 0.5, sideStern = () => { for (const s of sides) push(s[0], s[1], 'side'); if (stern) push(stern[0], 'w', 'stern'); };
  // a model that carries its fishing lights on their own ('fishR' over 'fishW') has all-round lamps one over the other on the mast;
  // the two reds of rule 27 (and of the aground) hang there, not a spacing and two over the masthead in the air (OB10 round 3: the new
  // speed sjark adrift showed them floating over her mast). Without them, a spacing and two over the masthead's place as before
  const fR = typed ? T('fishR')[0] : null, fW = typed ? T('fishW')[0] : null, twoReds = k => {
    if (fR && fW && Math.abs(fR[0][1] - fW[0][1]) >= sp){ push(fW[0], 'r', k); push(fR[0], 'r', k); } else { push(up(mt, sp), 'r', k); push(up(mt, 2 * sp), 'r', k); } };
  if (st.aground || (st.anch && !st.fishing)){
    push(mt, 'w', 'anchor'); if (len >= 50 && stern) push(stern[0], 'w', 'anchor2');
    if (st.aground && len >= 12) twoReds('nuc');
    return out; }
  // a bare boat shows no fishing lights (Jonas 09.11.2026, VESSELS.trebat.bare): she jigs and draws her few nets and pots by hand,
  // and a boat fishing with what does not restrict her manoeuvrability is no vessel engaged in fishing (rule 3 d), as the NPC jiggers
  // (05e-sjovei.js sjvLanternSt); she shows her all-round white and the sides as under way. Nor two reds not under command: rule 27 g
  // excuses a boat under 12 m (at anchor and aground she is handled above)
  if (V && V.bare){ push(mt, 'w', 'allround'); sideStern(); return out; }
  if (st.fishing){
    // a model that carries its fishing lights on their own ('fishR' over 'fishW', the havsjark's red over white on arms forward of the
    // mast) lights them where they are; else the white at the masthead's place and the red (the green) a spacing over it
    if (fR && fW && !st.trawl){ push(fW[0], 'w', 'fishW'); push(fR[0], 'r', 'fishR'); }
    else { push(mt, 'w', 'fishW'); push(up(mt, sp), st.trawl ? 'g' : 'r', st.trawl ? 'trawlG' : 'fishR'); }
    if (st.trawl && len >= 50) push(extra.length && extra[0][0][1] > mt[1] + sp ? extra[0][0] : up(mt, 2 * sp), 'w', 'masthead2');
    if (moving) sideStern();
    return out; }
  if (st.nuc){ twoReds('nuc'); if (moving) sideStern(); return out; }
  push(mt, 'w', len < 12 ? 'allround' : 'masthead');
  if (len < 7 && (V && V.vmax || 99) <= 7) return out;
  sideStern();
  if (len >= 50) push(extra.length ? extra[0][0] : up(mt, 1.5), 'w', 'masthead2');
  return out;
}
const HELM_KIT = {autoliner:1, bunntral:1, pelagisk:1, ringnot38:1};   // the coastal models from the Blender round (sjarkny, hurtigsjark, kyst15, kyst21) and the snow crab vessel (krabbe50.py, H3d1) have their console, wheel and chair in the model (tools/boats)
const DECKPTS = {};
function deckPoints(type){
  if (type in DECKPTS) return DECKPTS[type]; const M = deckMap(type), G = geoOf(type); if (!M || !G){ DECKPTS[type] = null; return null; }
  const pt = {}, W = G.work, Bm = G.beam || 3, d = G.deck || {y:G.gw, z:0}, far = Math.max(6, (VESSELS[type] ? VESSELS[type].len : 10) / 6), put = (k, x, z, h, r) => { const c = M.near(x, z, r || 1.2); if (c >= 0) pt[k] = {k:c, h:h == null ? null : h}; };
  // the gutting table and the bleeding tub, where drawDeck stands people (view3d.js): inboard of the table, inboard of the tub
  const tx = W ? W.table[0] : -(Bm / 2 - 0.42), tz = W ? W.table[2] : d.z, ux = W ? W.tub[0] : Bm / 2 - 0.62, uz = W ? W.tub[2] : d.z + 0.35;
  // (within far: on a shelter-decker the table's default place can lie where the model has no floor, and the work moves to the deck)
  // (work.stand: the side of the table one stands at, 1 to starboard of it, -1 to port; by default toward the middle of the boat, as at a
  // table on the bulwark. The 15 m shelter-decker's table stands along the hauling station's inboard wall, so she stands outboard of it)
  const sd = W && W.stand ? Math.sign(W.stand) : (tx < 0 ? 1 : -1);
  if (W && W.gut) put('sloy', W.gut[0], W.gut[2], W.gut[3] != null ? W.gut[3] : 0, far); else put('sloy', tx + sd * 0.62, tz, sd > 0 ? -Math.PI / 2 : Math.PI / 2, far);   // (work.gut: the model's own place for the gutter, steg 125d)
  // (work.nopack, steg 125d: nobody ices on this deck, the hold is iced below: no packer's place)
  if (W && W.nopack){} else if (W && W.pack) put('is', W.pack[0], W.pack[2], W.pack[3] != null ? W.pack[3] : 0, far); else put('is', ux + (ux > tx ? -0.62 : 0.62), uz, ux > tx ? Math.PI / 2 : -Math.PI / 2, far);   // (work.pack: the model's own place for the one who ices, 04.11.2026)
  if (G.hauler) put('haling', G.hauler[0] * 0.7, G.hauler[2], G.hauler[0] > 0 ? Math.PI / 2 : -Math.PI / 2, 1.6);
  // the helm, or the door when the house has no floor in the model. Not a cell over the wheel: the house's roof is deck in the map (joined
  // by the links), so the nearest cell over the wheel was the roof and the skipper steered from up there (the sjark and the havsjark,
  // tilbakemelding #77 and #80); the door is then the nearest cell no higher than the wheel. A bridge the map has no floor for stays as it was
  const nearLow = (x, y, z, r) => { let best = -1, bd = r * r; for (let k = 0; k < M.nx * M.nz; k++){ if (!M.ok(k)) continue; const p = M.at(k), q = (p[0] - x) ** 2 + (p[2] - z) ** 2; if (p[1] <= y + 0.6 && q < bd){ bd = q; best = k; } } return best; };
  // (and not a cell under the wheel: the kyst21's wheelhouse stands out over the deck forward of the deckhouse, and the deck under it, 2.2 m
  // down, was taken for the place at the wheel, 29.12.2026)
  if (G.skipperAt){ const [sx, sy, sz] = G.skipperAt, c = nearLow(sx, sy, sz, 0.5); if (c >= 0 && Math.abs(M.at(c)[1] - sy) < 0.6) pt.ror = {k:c, h:0}; else { const dc = nearLow(sx, sy, sz, 40); if (dc >= 0) pt.door = {k:dc, h:0}; } }
  // a model from the Blender round names its real doors (anchors.doors: [{at, w, h, in, to}], the sill in the game's frame): the crew go in and out there
  // (on the door's own floor where it has one within reach: the snow crab boat's door stands under the edge of her shelter deck, and the
  // nearest cell was the deck over it, 24.12.2026)
  if (G.doors && G.doors.length && G.doors[0].at){ const [x, y, z] = G.doors[0].at; let c = -1, bd = 1.5 * 1.5;
    for (let k = 0; k < M.nx * M.nz; k++){ if (!M.ok(k)) continue; const p = M.at(k), q = (p[0] - x) ** 2 + (p[2] - z) ** 2; if (q < bd && Math.abs(p[1] - y) < 0.6){ bd = q; c = k; } }
    if (c >= 0) pt.door = {k:c, h:0}; else put('door', x, z, 0, 1.5); }
  (G.crewSpots || []).forEach((c, i) => put('spot' + i, c[0], c[2], c[3] || 0, 1.0));
  if (G.filler) put('filler', G.filler[0] * 0.8, G.filler[2], G.filler[0] > 0 ? Math.PI / 2 : -Math.PI / 2, 1.4);
  // the rail: deck cells at the edge with the outside beyond them, spread along both sides and the stern, facing out. The outside is the
  // open air off the hull within two cells (the bulwark and its cap between): a cell with no surface at all over or under it. A wall, a
  // locker or the house beyond is no rail (Jonas 21.10.2026, #83 and #85: arms through the wheelhouse wall; on the new fast sjark the house
  // runs out to the port side, so beyond its starboard wall there is no deck either). And the deck inboard of the place is at its height
  // (no place on top of the bulwark or a locker, #82: one stood on the bulwark with both feet)
  const lean = [], inG = (ii, jj) => ii >= 0 && jj >= 0 && ii < M.nx && jj < M.nz, okAt = (ii, jj) => inG(ii, jj) && M.ok(jj * M.nx + ii);
  // (open air all the way out to the model's edge: an open hatch or a well with no floor near is not the outside)
  const air = (ii, jj, di, dj) => { for (; inG(ii, jj); ii += di, jj += dj){ const F = M._floors[jj * M.nx + ii]; if (F && F.length) return false; } return true; };
  for (let k = 0; k < M.nx * M.nz; k++){ if (!M.ok(k)) continue; const i = k % M.nx, j = (k - i) / M.nx, p = M.at(k);
    for (const [di, dj, hd] of [[1, 0, Math.PI / 2], [-1, 0, -Math.PI / 2], [0, 1, Math.PI]]){ if (okAt(i + di, j + dj)) continue;
      if (!(air(i + di, j + dj, di, dj) || air(i + 2 * di, j + 2 * dj, di, dj) || air(i + 3 * di, j + 3 * dj, di, dj))) continue;
      if (!okAt(i - di, j - dj) || Math.abs(M.at((j - dj) * M.nx + (i - di))[1] - p[1]) > 0.25) continue;
      lean.push({k, h:hd}); break; } }
  // on the working deck where she has room there (not on the house's roof or a locker's top: the wide sjark's roof edge), else where the
  // map has her rail (the shelter-deckers, whose working deck under the shelter the map does not hold)
  // (OB12: a model whose working deck lies under a deck says which deck her rail is on, anchors.leanY: the kyst15's working deck runs aft to
  // the transom now, and the cells along the transom's inside counted as a rail, so the idle hands stood facing the wall under the shelter deck)
  // (steg 125d: not by the fish hold's hatch, open while she fishes: on the kyst15 it lies at the side under the opening)
  const Hh = G.hatch && (Array.isArray(G.hatch) ? G.hatch : G.hatch.at), HS = W && W.nopack && Hh && G.hatchSize, byHatch = l => { if (!HS) return false; const p = M.at(l.k); return Math.abs(p[0] - Hh[0]) < HS[0] / 2 + 0.35 && Math.abs(p[2] - Hh[2]) < HS[1] / 2 + 0.35; };
  const ly = typeof G.leanY === 'number' ? G.leanY : d.y, low = lean.filter(l => Math.abs(M.at(l.k)[1] - ly) < 0.6), rail = low.length >= 4 ? low : lean;
  // ten of them, evenly round her: aft along the port rail, across the stern, forward along the starboard one (29.12.2026: every second or
  // third of a list from forward to aft, in which port and starboard stand by turns, put them on one side: all ten to port on the teinekat,
  // and on the new snekke by the fish tubs, where nobody can stand and eat). Not where her own fish tubs stand (anchors.kit.tubs [x, y, z,
  // turned]: 1.2 x 1.0 m, and a body beside them), not at her ice box, which is his who takes the ice, and not where the gear goes over
  // the stern (kit.setter, and 0.45 m to starboard of the middle: deckcrew.js setOver): the tub it is set from stands there. In each tenth
  // of the way round the place with the most room for him as she rolls (M.hit: the head and the shoulders 0.42 m to every side from the hip, nothing
  // within 0.34 m of his legs beside or behind him), the nearest to the middle of it among equals
  const KT = (G.kit && G.kit.tubs) || [], IB = G.kit && G.kit.iskasse, rim = l => { const p = M.at(l.k); return l.h > 3 ? 1000 + p[0] : l.h < 0 ? p[2] : 2000 - p[2]; };
  const SO = [[0.45, 0, G.stern || 4]].concat(G.kit && G.kit.setter ? [G.kit.setter] : []), byKit = l => { const p = M.at(l.k); return (IB && Math.hypot(p[0] - IB[0], p[2] - IB[2]) < 0.5) || SO.some(q => Math.hypot(p[0] - q[0], p[2] - q[2]) < 0.9) || KT.some(q => { const dx = p[0] - q[0], dz = p[2] - q[2], c = Math.cos(q[3] || 0), n = Math.sin(q[3] || 0); return Math.abs(dx * c - dz * n) < 0.7 && Math.abs(dx * n + dz * c) < 0.8; }); };
  const tight = l => { const p = M.at(l.k), F = [Math.sin(l.h), -Math.cos(l.h)], W = (y, a, s) => [p[0] + F[0] * a - F[1] * s, p[1] + y, p[2] + F[1] * a + F[0] * s]; let n = 0;
    for (const d of [0, 0.12, 0.25]) for (const [a, s] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (M.hit(W(0.95, d, 0), W(1.65, d + a * 0.42, s * 0.42)) >= 0) n++;
    for (const [a, s] of [[-1, 0], [0, 1], [0, -1], [-0.7, 0.7], [-0.7, -0.7]]) for (const y of [0.08, 0.3, 0.6, 0.92]) if (M.hit(W(y, 0, 0), W(y, a * 0.34, s * 0.34)) >= 0) n++;
    return n; };
  const ring = rail.filter(l => !byHatch(l) && !byKit(l)).sort((a, b) => rim(a) - rim(b)), nl = Math.min(10, ring.length), T = ring.map(tight), pick = [], apart = j => { const p = M.at(ring[j].k); let d = 9; for (const q of pick){ const o = M.at(ring[q].k); d = Math.min(d, Math.hypot(p[0] - o[0], p[2] - o[2])); } return d; };
  for (let i = 0; i < nl; i++){ const a = Math.floor(i * ring.length / nl), b = Math.floor((i + 1) * ring.length / nl), m = (a + b - 1) / 2; let best = a; for (let j = a; j < b; j++) if (T[j] + Math.abs(j - m) / 1000 < T[best] + Math.abs(best - m) / 1000) best = j; pick.push(best); }
  // (a tenth with no room anywhere in it, a narrow side deck past a house: the place with room furthest from the others instead)
  for (let i = 0; i < nl; i++) if (T[pick[i]] >= 4){ let best = -1, bd = 0.7; for (let j = 0; j < ring.length; j++) if (T[j] < 4 && !pick.includes(j)){ const d = apart(j); if (d > bd){ bd = d; best = j; } } if (best >= 0) pick[i] = best; }
  // (and never two closer than two people can stand, 0.55 m: on a small boat the second of them is nobody's place, and an idle man there
  // stood in the way of the one who takes the ice)
  pt.lean = []; for (const j of pick.sort((a, b) => a - b)){ const p = M.at(ring[j].k); if (!pt.lean.some(l => { const o = M.at(l.k); return Math.hypot(p[0] - o[0], p[2] - o[2]) < 0.55; })) pt.lean.push(ring[j]); }
  // (the first of them, where the idle man goes, the furthest from her ice box: the one at rest stood where the signals to the quay are
  // given, the one with the signals then stood at the ice, and nobody took it: the new snekke with her port side to, 29.12.2026)
  if (IB){ const far = l => { const p = M.at(l.k); return -Math.hypot(p[0] - IB[0], p[2] - IB[2]); }; pt.lean.sort((a, b) => far(a) - far(b)); }
  rail.sort((a, b) => M.at(a.k)[2] - M.at(b.k)[2]);
  Object.defineProperty(pt, 'leanFree', {value:ring, enumerable:false});   // (every place on the rail a break may be had at, in order round her: what the ten are chosen from)
  Object.defineProperty(pt, 'leanAll', {value:rail, enumerable:false});   // (not among the places others go through; every place along her rail: the one who gives the crane signs looks for a free one there, steg 125d: on the breisjark the ten were all by the tub, the hauler and the table)
  DECKPTS[type] = pt; return pt;
}
// a type's model has come in after something was asked about her: what was worked out without it is dropped, and read again from the model
function vesselFresh(type){ for (const C of [VMODEL, GLBZ, TOPS, LOGOSTRIP, BARE, NAMESTRIP, HULLT, PROUD, PROUDB, MARKSTRIP, MARKPAINT, CALLSTRIP, CALLPAINT, HULLRGB, NAMEPLC, DECKMAP, DECKPTS]) delete C[type]; }
