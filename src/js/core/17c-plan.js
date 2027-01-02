// ===== PLANLEGGEREN: THE WAY FOUND ON THE FIELD, AND CHECKED ON THE MAP (Autonav 2.0 F2, steg 142, 24.11.2026) =====
// Jonas 23.11.2026: «null kollisjoner og grunnstøtinger, rene og naturlige ruter uten omveier». The old planner is a chain of eleven
// repairs (A* in three window sizes, a corridor, the fairway net, lanes, a pocket search, a split, a reversal, mending, straightening,
// pulling and detours), each of them checking a line without a width. This one is two steps:
//  1. the search (planMake, in a worker): A* over the cells of the field (17-farbar.js: the distance to what nobody can pass, the
//     least water, the lowest deck; cells of 2 m near the ends and where it is narrow, 4 m elsewhere), open to her where the distance is over half her beam and the margin, the water deep enough at
//     the lowest tide of the trip and no deck too low. The cost is the way's length, a little more near the land where there is room
//     to keep off it. The way is then pulled straight wherever the cells between two of its points are as open as the way itself was.
//     It asks for the field's tiles as it comes to them, so only the water it looks at is worked out;
//  2. the check (planBane, here): the way as a bane (17b-bane.js: arcs she can turn) with her whole hull swept along it on the
//     geometry (farbSweep), which is exact where the field is a floor. Where the sweep touches something, that place is shut and the
//     search goes again, a few times at most.
// Within a length and a half of the two ends her own quay does not count (the bench's rule for her own berth, tools/autonav/benk.js).
// (dry: the most places planDry lays her down in, at an end at sea.) Where there is no way, the answer says why and where. Nothing calls this but the bench (--autonav ny) and the flag (planOn).
const PLAN = {on:null, realAir:false, softK:8, ver:'', sent:0, cell:2, co:100, fineR:350, k:1, w8:1.15, tries:6, boatTries:16, aside:{most:4, mark:1}, shoal:100, room:3, roomExp:3.5e6, hope:1.5e6, just:3, dry:400, maxExp:6e6, w:null, id:0, wait:new Map(), n:{plans:0, ms:0, tiles:0}};
// The search: self-contained (it runs in the worker, and in Node for the unit tests). start(J) begins one; run() goes on till it has a
// way {path, exp}, has none {why, at, cause}, or needs tiles {need:[[cell, fx, fz] ...]}, which put() gives it; block() shuts a disc.
// Two sizes of cell on one lattice: the fine one (J.c2 m; a tile of it is a block) within J.fineR of the two ends and where a search
// that came to nothing found water behind something narrow or shallow (the field's water is the least within a cell and a half,
// so a harbour's mouth of 20 m is shut on cells of 4 m and open on cells of 2), and cells twice as big everywhere else. A place is a
// pair of whole numbers on the fine lattice; a big cell is come to at its even ones.
// J: {c2, N, q (metres a step of d), a, b ([X, Z] metres), clr (metres she needs to the side: half her beam and the margin), needD2,
// needD4 (steps of q: clr and half a cell), rb2, rb4 (cells to the side a wide hull asks the water of), needZ (dm: the water she
// needs to float over a place slowly), needZf (with her squat at full speed), slow (how much longer the way takes where she must go
// slowly), needU (quarter metres, including fractions),
// turnR (her turning radius, m: finish's gentle; left out, a jog is left as it is),
// soft (the second search: water too shallow for her on the field's coarse floor does not shut a cell, the way over it costs this many
// times as much, and the check on the geometry has the last word), side (with soft: the water to her sides shuts a cell all the same), cap (the search gives up past this many cells),
// pref (metres off the land she keeps where there is room), k (how much longer a way she takes for that), w (the weight on what is
// left), endR (metres round the ends where only what is solid shuts a cell), fineR, maxExp}
function planMake(){
  const T2 = new Map(), T4 = new Map(), R2 = Math.SQRT2, DX = [1, 1, 0, -1, -1, -1, 0, 1], DZ = [0, 1, 1, 1, 0, -1, -1, -1];
  let J = null, N = 0, c2 = 0, HF = new Float64Array(1024), HX = new Int32Array(1024), HZ = new Int32Array(1024), hn = 0, blocks = [], best = null, exp = 0, gx = 0, gz = 0, sx = 0, sz = 0, fine = new Set(), refined = 0, behind = null, far = false, lim = 0, pre = 2, fineN = 0, decks = 0, h0 = 0;   // (h0: how long the way is where only what is solid shuts a cell, m: preDone)
  let cT = null, cK = 0, cS = 1, cX = 0, cZ = 0, cFx = 0, cFz = 0;   // (the cell last looked up: its tile, its place in it, its size in fine cells, its middle, the tile's own place)
  const key = (a, b) => a * 100003 + b;
  // The squares (steg 142, the waiting time): PQ fine places wide (20 m), each with one node for every piece of open water in it that hangs together (its cells' labels, lb), and what
  // the node's cheapest cell costs. Two nodes have a way between them where two of their cells lie side by side, so there is a way over the nodes just where
  // there is one over the cells. The search goes over the nodes (squares), and over the cells only along the way they found (tube)
  let PQ = 10, nn = 0, cap = 2048, QX = new Int32Array(cap), QZ = new Int32Array(cap), QF = new Float32Array(cap), QN = new Uint8Array(cap), QA = new Uint8Array(cap), QU = new Int32Array(cap), QV = new Int32Array(cap), QD = new Float64Array(cap), QS = new Uint8Array(cap), QP = new Int32Array(cap), QE = new Int32Array(cap * 4), QL = [], fD = new Float32Array(256), fZ = new Float32Array(256), stage = 0, fresh = [];   // (QX, QZ: the square; QF the least factor; QN cells; QA all of the square; QU, QV the cell nearest its middle; QD the way's cost; QS 1 come to, 2 done with; QP from which; QE the nodes beside it to the east, south, west and north: -3 not looked up, -1 none, else one, or a list: -10 - its place in QL)
  const grow = () => { const n2 = cap * 2, g = (A, T, m = 1) => { const a = new T(n2 * m); a.set(A); return a; }; QX = g(QX, Int32Array); QZ = g(QZ, Int32Array); QF = g(QF, Float32Array); QN = g(QN, Uint8Array); QA = g(QA, Uint8Array); QU = g(QU, Int32Array); QV = g(QV, Int32Array); QD = g(QD, Float64Array); QS = g(QS, Uint8Array); QP = g(QP, Int32Array); QE = g(QE, Int32Array, 4); cap = n2; };
  const at = (ix, iz) => { const bx = Math.floor(ix / N), bz = Math.floor(iz / N);
    if (fine.has(key(bx, bz))){ cT = T2.get(key(bx, bz)); cK = (iz - bz * N) * N + ix - bx * N; cS = 1; cX = (ix + 0.5) * c2; cZ = (iz + 0.5) * c2; cFx = bx; cFz = bz; }
    else { const jx = Math.floor(ix / 2), jz = Math.floor(iz / 2), fx = Math.floor(jx / N), fz = Math.floor(jz / N); cT = T4.get(key(fx, fz)); cK = (jz - fz * N) * N + jx - fx * N; cS = 2; cX = (jx + 0.5) * c2 * 2; cZ = (jz + 0.5) * c2 * 2; cFx = fx; cFz = fz; }
    return cT; };
  const push = (f, x, z) => { if (hn === HF.length){ const n2 = hn * 2, a = new Float64Array(n2), b = new Int32Array(n2), c = new Int32Array(n2); a.set(HF); b.set(HX); c.set(HZ); HF = a; HX = b; HZ = c; }
    let i = hn++; while (i > 0){ const p = (i - 1) >> 1; if (HF[p] <= f) break; HF[i] = HF[p]; HX[i] = HX[p]; HZ[i] = HZ[p]; i = p; } HF[i] = f; HX[i] = x; HZ[i] = z; };
  let pf = 0, px = 0, pz = 0;   // (what was popped)
  const pop = () => { pf = HF[0]; px = HX[0]; pz = HZ[0]; hn--; if (hn > 0){ const lf = HF[hn], lx = HX[hn], lz = HZ[hn]; let i = 0;
      for (;;){ let c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && HF[c + 1] < HF[c]) c++; if (HF[c] >= lf) break; HF[i] = HF[c]; HX[i] = HX[c]; HZ[i] = HZ[c]; i = c; } HF[i] = lf; HX[i] = lx; HZ[i] = lz; } };
  // (what is left to the goal at least, as the cells are walked: straight and diagonal steps; J.w a little over 1 makes the search
  // go for the goal over open water instead of widening evenly, for a way that is at most that much longer before it is pulled straight)
  // And where the chart's own cells are given (J.co: {x0, z0, c, W, H, v: 1 water, 0 land, 2 not known}), the way to the goal over
  // them (CD, metres from each cell): round an island the straight line says nothing of how far it is, and the search would widen
  // over all the water nearer the goal than the way round. It is counted as the search itself counts (straight and diagonal steps),
  // less a cell and a half, so it is seldom more than what is truly left; in a sound the chart's cells shut, the straight line is
  // what there is.
  let CO = null, CD = null;
  const coarse = () => { CO = J.co || null; CD = null; if (!CO) return; const W = CO.W, H = CO.H, c = CO.c, v = CO.v, n = W * H, wt = new Uint8Array(n);
    for (let k = 0; k < n; k++) wt[k] = v[k] ? 1 : 0;
    const D = new Float64Array(n).fill(Infinity), hf = [], hi = [], put = (f, k) => { let i = hf.length; hf.push(f); hi.push(k); while (i > 0){ const p = (i - 1) >> 1; if (hf[p] <= f) break; hf[i] = hf[p]; hi[i] = hi[p]; i = p; } hf[i] = f; hi[i] = k; };
    const take = () => { const k = hi[0], lf = hf.pop(), lk = hi.pop(), m = hf.length; if (m){ let i = 0; for (;;){ let q = 2 * i + 1; if (q >= m) break; if (q + 1 < m && hf[q + 1] < hf[q]) q++; if (hf[q] >= lf) break; hf[i] = hf[q]; hi[i] = hi[q]; i = q; } hf[i] = lf; hi[i] = lk; } return k; };
    const gi = Math.floor((J.b[0] - CO.x0) / c), gj = Math.floor((J.b[1] - CO.z0) / c);
    for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++){ const x = gi + a, z = gj + b; if (x < 0 || z < 0 || x >= W || z >= H) continue; const d = Math.hypot((x + 0.5) * c + CO.x0 - J.b[0], (z + 0.5) * c + CO.z0 - J.b[1]); D[z * W + x] = d; put(d, z * W + x); }   // (the goal may lie on a quay the chart calls land)
    while (hf.length){ const f = hf[0], k = take(); if (f > D[k]) continue; const i = k % W, j = (k - i) / W;
      for (let q = 0; q < 8; q++){ const x = i + DX[q], z = j + DZ[q]; if (x < 0 || z < 0 || x >= W || z >= H) continue; const k2 = z * W + x; if (!wt[k2]) continue;
        if (LT && LT.length === n && ((LC[k] && !LT[k2]) || (LC[k2] && !LT[k]))) continue;   // (what the search has seen: learn)
        const nd = f + c * (q & 1 ? R2 : 1); if (nd < D[k2]){ D[k2] = nd; put(nd, k2); } } }
    CD = D; };
  // (what is left to the goal at least, as the cells are walked: straight and diagonal steps; J.w a little over 1 makes the search
  // go for the goal over open water instead of widening evenly, for a way that is at most that much longer before it is pulled straight)
  const hh = (ix, iz) => { const a = Math.abs(gx - ix), b = Math.abs(gz - iz); let h = (a > b ? a + b * (R2 - 1) : b + a * (R2 - 1)) * c2;
    if (CD){ const c = CO.c, W = CO.W, fx = ((ix + 0.5) * c2 - CO.x0) / c - 0.5, fz = ((iz + 0.5) * c2 - CO.z0) / c - 0.5, i = Math.floor(fx), j = Math.floor(fz);
      if (i >= 0 && j >= 0 && i < W - 1 && j < CO.H - 1){ const k = j * W + i, p = CD[k], q = CD[k + 1], r = CD[k + W], t = CD[k + W + 1];
        const u = fx - i, w = fz - j, wp = p < Infinity ? (1 - u) * (1 - w) : 0, wq = q < Infinity ? u * (1 - w) : 0, wr = r < Infinity ? (1 - u) * w : 0, wt = t < Infinity ? u * w : 0, ws = wp + wq + wr + wt;   // (between the four cells round her that have a way; a cell of land has none)
        if (ws > 1e-6){ const cd = ((wp ? p * wp : 0) + (wq ? q * wq : 0) + (wr ? r * wr : 0) + (wt ? t * wt : 0)) / ws - c * 1.5; if (cd > h) h = cd; } } }
    return h * (J.w || 1); };
  // the water she needs at a place (dm) to float over it slowly; where there is less than she needs at full speed (J.needZf, with her
  // squat), she goes slowly and the way there costs J.slow times as much (the cost is the time it takes). And half as much again within J.just dm of the least she needs: the check asks her whole hull and is a few
  // centimetres stricter than a cell, so where there is deeper water beside it the way is laid there (a sound by Vega with the 15 m vessel, 2 cm short on one line and free on another 8 m off, 29.12.2026). fZ: by the dm
  const zNeed = (x, z) => J.needZ;
  const nearEnd = (x, z) => { const e = J.endR; return (x - J.a[0]) * (x - J.a[0]) + (z - J.a[1]) * (z - J.a[1]) < e * e || (x - J.b[0]) * (x - J.b[0]) + (z - J.b[1]) * (z - J.b[1]) < e * e; };
  // whether the cell last looked up is open to her (-1 its tile is not in, 0 shut, 1 open); why: counts what shut it
  const deck = (t, k) => t.u[k] + (t.du ? t.du[k] / 16 : 0);
  const openC = why => { const t = cT; if (!t) return -1; if (t.none){ if (why) why.ukjent++; return 0; } const zz = t.z[cK], u = deck(t, cK), d = t.d[cK], x = cX, z = cZ;
    if (pre === 1){ if (zz === 255 || d < 1 || (u !== 255 && u < J.needU && !nearEnd(x, z))) return 0; for (const b of blocks) if ((x - b[0]) * (x - b[0]) + (z - b[1]) * (z - b[1]) < b[2] * b[2]) return 0; return 1; }
    if (zz === 255){ if (why) why.ukjent++; return 0; } if (zz < zNeed(x, z) && !(J.soft && d > 0 && !(t.m && t.m[cK] < zNeed(x, z)))){ if (why && d > 0) why.grunt++; else if (why) why.land++; return 0; }   // (J.soft: water too shallow costs instead of shutting; but for a breakwater's foot, the tile's m, which is stone)
    const ne = nearEnd(x, z);   // (at her own berth a quay's deck over her is the quay she lies at: the check on the geometry has the rule)
    if (u !== 255 && u < J.needU && !ne){ if (why) why.bru++; return 0; }
    if (d < (ne ? 1 : cS === 1 ? J.needD2 : J.needD4)){ if (why){ if (d === 0) why.land++; else why.trangt++; } return 0; }
    for (const b of blocks) if ((x - b[0]) * (x - b[0]) + (z - b[1]) * (z - b[1]) < b[2] * b[2]){ if (why) why.trangt++; return 0; }
    return 1; };
  // The cell at a place, open or not (kept per cell till the search is begun again). The field's water is the least within a cell and a
  // half of the cell's middle: a hull wider than that asks the cells rb out on every side too, so a shoal under her side shuts the
  // cell as one under her keel does
  const okAt = (ix, iz, why) => { at(ix, iz); const t = cT, k = cK; if (pre !== 0 && t && t.op && !why){ const v = t.op[k]; if (v) return v === 1 ? 1 : 0; }
    let o = openC(why); if (o === 1 && pre !== 1 && (!J.soft || J.side) && !sideOk(ix, iz)){ if (why) why.grunt++; o = 0; }
    if (pre !== 0 && t && t.op && o >= 0) t.op[k] = o === 1 ? 1 : 2; return o; };
  // (the water under her side: the cells rb out from the one at a place, whose size is the last looked up)
  const sideOk = (ix, iz) => { const rb = cS === 1 ? J.rb2 : J.rb4; if (!rb) return true; const s = cS * rb;
    for (let i = 0; i < 8; i++){ at(ix + DX[i] * s, iz + DZ[i] * s); const t2 = cT; if (!t2 || t2.none) continue; const zz = t2.z[cK]; if (zz !== 255 && t2.d[cK] > 0 && zz < zNeed(cX, cZ)) return false; } return true; };
  // the tiles that are not in round a place, mg fine cells out: [[cell, fx, fz] ...]
  const missing = (ix, iz, mg) => { const out = []; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++){ if (at(ix + a * mg, iz + b * mg)) continue; const c = cS * c2, fx = cFx, fz = cFz; if (!out.some(q => q[0] === c && q[1] === fx && q[2] === fz)) out.push([c, fx, fz]); } return out; };
  // the nearest open cell to a place within the ends' reach (a port's point may lie on the quay)
  const nearest = (ix, iz) => { if (okAt(ix, iz) === 1) return [ix, iz]; const m = Math.ceil(J.endR / c2) + 2; let bd = Infinity, out = null;
    for (let b = -m; b <= m; b++) for (let a = -m; a <= m; a++){ const d = a * a + b * b; if (d < bd && okAt(ix + a, iz + b) === 1){ bd = d; out = [ix + a, iz + b]; } } return out; };
  // A goal in a small enclosed basin can send the search across the whole sea outside (Urangsvåg).
  // Try to exhaust its connected component on one fine tile. Four neighbours suffice: a diagonal
  // requires both sides open. Keep even a two-cell step from a coarse tile and the beam checks
  // inside the margin. Reaching the margin, the start or the work limit proves nothing: search as usual.
  function closedBasin(s, g){
    const tile = at(g[0], g[1]);
    if (cS !== 1 || !tile || tile.none) return null;
    const x0 = cFx * N, z0 = cFz * N, edge = Math.max(2, 1 + (J.rb2 || 0)), limit = 2048;
    const seen = new Uint8Array(N * N), cells = [cK];
    seen[cK] = 1;
    let near = Infinity, bx, bz;
    for (let h = 0; h < cells.length; h++){
      const k = cells[h], x = k % N, z = (k - x) / N, ix = x0 + x, iz = z0 + z;
      if (x < edge || z < edge || x >= N - edge || z >= N - edge || (ix === s[0] && iz === s[1])) return null;
      const d = (ix - s[0]) ** 2 + (iz - s[1]) ** 2;
      if (d < near){ near = d; bx = ix; bz = iz; }
      for (let i = 0; i < 8; i += 2){
        const n = k + DX[i] + DZ[i] * N;
        if (seen[n]) continue;
        seen[n] = 1;
        if (okAt(ix + DX[i], iz + DZ[i]) === 1) cells.push(n);
      }
      if (cells.length > limit) return null;
    }
    // Only now mark the inside as explored for the usual diagnosis. The caller still retries
    // a narrow or shallow entrance with its less conservative field and the full hull check.
    tile.bas = new Set(cells);
    const cs = cause(bx, bz, true);
    tile.bas = null;
    if (cs && cs.need) return cs;
    // Other diagnoses would skip the less conservative passes. Let the full search decide those.
    if (cs !== 'grunt' && cs !== 'trangt') return null;
    return {why:'ingen vei', at:[(bx + 0.5) * c2, (bz + 0.5) * c2], cause:cs, exp:exp + cells.length, decks, refined, fineN};
  }
  const reset = () => { for (const M of [T2, T4]) for (const t of M.values()) if (t.op){ if (t.g){ t.g.fill(Infinity); t.st.fill(0); } t.op.fill(0); t.f0.fill(0); } hn = 0; nn = 0; QL = []; fresh = []; stage = 0; best = null; far = false; J.ready = false; };
  // (the same water searched again: what is open is known, but for round the places shut since)
  const rewind = () => { for (const [x, z, r] of fresh) for (const [M, sz] of [[T2, c2], [T4, c2 * 2]]){ const Tb = N * sz, e = r + PQ * c2, n = PQ * c2 / sz, nq = N / n; for (let fz = Math.floor((z - e) / Tb); fz <= Math.floor((z + e) / Tb); fz++) for (let fx = Math.floor((x - e) / Tb); fx <= Math.floor((x + e) / Tb); fx++){ const t = M.get(key(fx, fz)); if (!t || !t.op) continue;
        const lo = (v, o) => Math.max(0, Math.floor((v - e - o * Tb) / (PQ * c2))), hi = (v, o) => Math.min(nq - 1, Math.floor((v + e - o * Tb) / (PQ * c2)));
        for (let j = lo(z, fz); j <= hi(z, fz); j++) for (let i = lo(x, fx); i <= hi(x, fx); i++){ t.f0[j * nq + i] = 0; for (let b = 0; b < n; b++) t.op.fill(0, (j * n + b) * N + i * n, (j * n + b) * N + i * n + n); } } }
    for (const M of [T2, T4]) for (const t of M.values()) if (t.g && t.us){ t.g.fill(Infinity); t.st.fill(0); t.us = false; } QS.fill(0, 0, nn); QE.fill(-3, 0, nn * 4); QL = []; fresh = []; hn = 0; stage = 0; best = null; far = false; J.ready = false; };
  const fineAt = (x, z, r) => { const Tb = N * c2; for (let bz = Math.floor((z - r) / Tb); bz <= Math.floor((z + r) / Tb); bz++) for (let bx = Math.floor((x - r) / Tb); bx <= Math.floor((x + r) / Tb); bx++) fine.add(key(bx, bz)); };
  function start(job){ J = job; N = J.N; c2 = J.c2; PQ = N % 10 ? 8 : 10; for (let i = 0; i < 256; i++){ const dm = i * J.q; fD[i] = 1 + (dm >= J.pref ? 0 : J.k * (1 - dm / J.pref)); fZ[i] = (i < J.needZf ? J.slow : 1) * (i < J.needZ ? J.soft || 1 : i < J.needZ + (J.just || 0) ? 1.5 : 1); } fine = new Set(); told = false; fineAt(J.a[0], J.a[1], J.fineR); fineAt(J.b[0], J.b[1], J.fineR); for (const f of J.fine || []) fineAt(f[0], f[1], f[2]); exp = 0; refined = 0; fineN = 0; decks = 0; h0 = 0; LT = null; LC = null; pre = J.pre === false ? 2 : 1; coarse(); reset(); }
  function put(c, fx, fz, t){ const Y = t && !t.none ? {d:t.d, z:t.z, u:t.u, du:t.du, m:t.m || null, g:null, par:null, st:null, us:false, op:new Uint8Array(N * N), lb:new Uint8Array(N * N), f0:new Int32Array((N * c / c2 / PQ) ** 2), x0:fx * N * c / c2, z0:fz * N * c / c2, s:c / c2, sea:false} : {none:true};
    if (Y.op){ let d = 255, z = 255, u = 255; for (let k = 0; k < N * N; k++){ if (Y.d[k] < d) d = Y.d[k]; if (Y.z[k] < z) z = Y.z[k] ; else if (Y.z[k] === 255) z = 0; if (Y.u[k] < u) u = Y.u[k]; } Y.sea = z > 0 && u === 255 && !Y.m ? [d, z] : null; }   // (sea: nothing in it but water, how far from land and how deep at least)
    (c === c2 ? T2 : T4).set(key(fx, fz), Y); }
  function block(x, z, r){ blocks.push([x, z, r]); fresh.push([x, z, r]); }
  // What the search has seen, for the chart's cells: LT a cell of theirs the search has been in (one of its own cells there was come
  // to), LC one it is done with (been in, and nothing there left to look at). From a cell it is done with there is no way into a
  // neighbour it was never in, whatever the chart says: had there been, it would have been in it. Kept from one search to the next;
  // true when something new was learnt
  let LT = null, LC = null;
  const learn = () => { const c = CO.c, W = CO.W, H = CO.H, n = W * H; if (!LT || LT.length !== n){ LT = new Uint8Array(n); LC = new Uint8Array(n); } const tn = new Uint8Array(n), pn = new Uint8Array(n);
    for (let q = 0; q < nn; q++){ if (!QS[q]) continue; const i = Math.floor(((QX[q] + 0.5) * PQ * c2 - CO.x0) / c), j = Math.floor(((QZ[q] + 0.5) * PQ * c2 - CO.z0) / c); if (i < 0 || j < 0 || i >= W || j >= H) continue; tn[j * W + i] = 1; if (QS[q] !== 2) pn[j * W + i] = 1; }
    let ch = 0; for (let q = 0; q < n; q++) if (tn[q]){ if (!LT[q]){ LT[q] = 1; ch++; } if (!pn[q] && !LC[q]){ LC[q] = 1; ch++; } } return ch; };
  // Reflect the goal across each edge: the shortest distance via any edge is
  // a lower bound for a trip outside the chart. If the learned detour is longer,
  // ask for more chart now, before a second full search. This only guides the
  // search. It never closes water, shortens its budget or replaces the hull check.
  function viaEdge(){
    const x = J.a[0] + J.b[0] - 2 * CO.x0, z = J.a[1] + J.b[1] - 2 * CO.z0;
    const dx = Math.min(x, 2 * CO.W * CO.c - x), dz = Math.min(z, 2 * CO.H * CO.c - z);
    return hh(sx, sz) / (J.w || 1) > Math.min(Math.hypot(dx, J.b[1] - J.a[1]), Math.hypot(dz, J.b[0] - J.a[0]));
  }
  // (wider cells of the chart's, given when the way round was not within the first: what the search has seen is put on them as on
  // those before; none to give, and the search goes on with what it has)
  function co(c){ if (c){ J.co = c; CO = c; LT = null; learn(); coarse(); } else J.coDone = true; reset(); }
  function again(){ exp = 0; refined = 0; if (pre === 2 && nn) rewind(); else { pre = 2; reset(); } }   // (the same search once more, after a place was shut: the fine cells it had stay)
  function clear(){ blocks = []; fresh = []; }
  // ---- the squares and the tube ----
  let need1 = null;   // (the tiles that were not in, when nodeAt or beside gave -2)
  const miss = () => { const need = need1; need1 = null; return {need}; };
  // The square PX, PZ worked out: its cells opened or shut, its nodes made. false where a tile it lies on, or one its cells ask the water of, is not in
  const make = (PX, PZ) => { const ix0 = PX * PQ, iz0 = PZ * PQ, t = at(ix0, iz0), k0 = cK, s = cS; if (!t){ need1 = missing(ix0, iz0, 0); return false; } const n = PQ / s, nq = N / n, i0 = k0 % N / n, j0 = Math.floor(k0 / N) / n, q0 = j0 * nq + i0; if (t.none) return true;
    if (pre !== 1 && (J.rb2 || J.rb4)){ const m = Math.max(J.rb2 || 0, 2 * (J.rb4 || 0)); if (i0 * PQ < m || j0 * PQ < m || (nq - i0 - 1) * PQ < m || (nq - j0 - 1) * PQ < m){ const h = PQ >> 1, w = missing(ix0 + h, iz0 + h, h + m); if (w.length){ need1 = w; return false; } } }
    const x0 = ix0 * c2, z0 = iz0 * c2, w = PQ * c2; let clear = !!t.sea && t.sea[0] >= J.needD4 && t.sea[1] >= J.needZf && t.sea[0] * J.q >= J.pref; if (clear) for (const b of blocks) if (b[0] + b[2] > x0 && b[0] - b[2] < x0 + w && b[1] + b[2] > z0 && b[1] - b[2] < z0 + w){ clear = false; break; }
    if (nn + 60 > cap) grow(); const base = nn, node = () => { const q = nn++; QX[q] = PX; QZ[q] = PZ; QF[q] = Infinity; QN[q] = 0; QA[q] = 0; QS[q] = 0; QE[q * 4] = QE[q * 4 + 1] = QE[q * 4 + 2] = QE[q * 4 + 3] = -3; return q; };
    const op = t.op, lb = t.lb;
    if (clear){ for (let j = 0; j < n; j++){ const k = k0 + j * N; op.fill(1, k, k + n); lb.fill(1, k, k + n); } const q = node(); QF[q] = 1; QN[q] = n * n; QA[q] = 1; const h = (n >> 1) * s; QU[q] = ix0 + h; QV[q] = iz0 + h; t.f0[q0] = q + 1; return true; }
    let no = 0; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++){ const k = k0 + j * N + i; lb[k] = 0; if ((op[k] || (okAt(ix0 + i * s, iz0 + j * s), op[k])) === 1) no++; }
    if (!no){ t.f0[q0] = -1; return true; }
    const mid = (n - 1) / 2; let l = 0;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++){ const k = k0 + j * N + i; if (op[k] !== 1 || lb[k]) continue; const q = node(); l++; let bd = Infinity; SK[0] = j * n + i; lb[k] = l;
      for (let sn = 1; sn > 0;){ const e = SK[--sn], a = e % n, b = (e - a) / n, k2 = k0 + b * N + a, z = t.z[k2], f = fD[t.d[k2]] * fZ[z], d = (a - mid) * (a - mid) + (b - mid) * (b - mid); QN[q]++; if (f < QF[q]) QF[q] = f; if (d < bd){ bd = d; QU[q] = ix0 + a * s; QV[q] = iz0 + b * s; }
        if (a > 0 && op[k2 - 1] === 1 && !lb[k2 - 1]){ lb[k2 - 1] = l; SK[sn++] = e - 1; } if (a < n - 1 && op[k2 + 1] === 1 && !lb[k2 + 1]){ lb[k2 + 1] = l; SK[sn++] = e + 1; }
        if (b > 0 && op[k2 - N] === 1 && !lb[k2 - N]){ lb[k2 - N] = l; SK[sn++] = e - n; } if (b < n - 1 && op[k2 + N] === 1 && !lb[k2 + N]){ lb[k2 + N] = l; SK[sn++] = e + n; } }
      if (QN[q] === n * n) QA[q] = 1; }
    t.f0[q0] = base + 1; return true; };
  const SK = new Int32Array(128);
  // the node of the cell at a place: -1 where it is shut, -2 where a tile is not in (need1)
  const nodeAt = (ix, iz) => { const t = at(ix, iz); if (t && t.none) return -1; const k = cK, n = PQ / cS, nq = N / n; let f = 0; if (t){ const lx = k % N; f = t.f0[Math.floor((k - lx) / N / n) * nq + Math.floor(lx / n)]; }
    if (!t || !f){ if (!make(Math.floor(ix / PQ), Math.floor(iz / PQ))) return -2; const lx = k % N; f = t.f0[Math.floor((k - lx) / N / n) * nq + Math.floor(lx / n)]; at(ix, iz); }
    return f < 1 || t.op[k] !== 1 ? -1 : f - 2 + t.lb[k]; };
  // the nodes beside the node q to the east, south, west and north (0 to 3): as QE has it, or -2
  const beside = (q, i) => { const e = QE[q * 4 + i]; if (e !== -3) return e; const dx = i === 0 ? 1 : i === 2 ? -1 : 0, dz = i === 1 ? 1 : i === 3 ? -1 : 0, x0 = QX[q] * PQ, z0 = QZ[q] * PQ; let r = -1, L = null;
    const bx = dx > 0 ? x0 + PQ : dx < 0 ? x0 - 1 : x0, bz = dz > 0 ? z0 + PQ : dz < 0 ? z0 - 1 : z0; let m = nodeAt(bx, bz); if (m === -2) return -2;
    if (m >= 0 && QA[m] && QA[q]) r = m;
    else for (let u = 0; u < PQ; u++){ if (!QA[q]){ const o = nodeAt(dx ? bx - dx : x0 + u, dz ? bz - dz : z0 + u); if (o !== q) continue; } m = nodeAt(dx ? bx : x0 + u, dz ? bz : z0 + u); if (m < 0 || m === r) continue; if (r < 0) r = m; else if (!L) L = [r, m]; else if (!L.includes(m)) L.push(m); if (L) r = m; }
    if (L){ QL.push(L); r = -9 - QL.length; } QE[q * 4 + i] = r; return r; };
  // The search over the nodes, from the start to the goal: how far each lies from the start (QD). null when the way is there (stage 2) or there is none (stage 1 still)
  function squares(){ const gn = nodeAt(gx, gz); if (gn === -2) return miss(); const S1 = PQ * c2 / 2, S2 = S1 * R2;
    const step = (q, m, l) => { if (QS[m] === 2) return; const nd = QD[q] + l * (QF[q] + QF[m]); if (!QS[m] || nd < QD[m]){ QS[m] = 1; QD[m] = nd; QP[m] = q; push(nd + hh(QU[m], QV[m]), m, 0); } }, B = [0, 0, 0, 0], one = [0];
    const list = e => { if (e >= 0){ one[0] = e; return one; } return e < -9 ? QL[-10 - e] : NONE; };
    while (hn){ pop(); const q = px, f = pf; if (QS[q] === 2) continue; if (J.most && f > J.most) return {why:'for langt', at:J.b, cause:'ukjent', exp};   // (a way is known, and all that is left to look at costs more than it is worth beating)
      for (let i = 0; i < 4; i++){ B[i] = beside(q, i); if (B[i] === -2){ push(f, q, 0); return miss(); } }
      if (q !== gn) for (let i = 0; i < 4; i++) if (B[i] >= 0){ if (beside(B[i], (i + 1) & 3) === -2 || beside(B[i], (i + 3) & 3) === -2){ push(f, q, 0); return miss(); } } else if (B[i] < -9) for (const m of QL[-10 - B[i]]) if (beside(m, (i + 1) & 3) === -2 || beside(m, (i + 3) & 3) === -2){ push(f, q, 0); return miss(); }
      QS[q] = 2; exp += QN[q]; if (q === gn){ stage = 2; hn = 0; tubeAt(); return null; }
      const h = hh(QU[q], QV[q]); if (!best || h < best[0]) best = [h, QU[q], QV[q]];
      if (exp > lim){ hn = 0; far = true; break; }
      for (let i = 0; i < 4; i++){ const e = B[i]; if (e === -1) continue; if (e >= 0){ step(q, e, S1); for (const j of [(i + 1) & 3, (i + 3) & 3]){ const d = beside(e, j); if (d >= 0) step(q, d, S2); else if (d < -9) for (const m of QL[-10 - d]) step(q, m, S2); } }
        else for (const o of QL[-10 - e]){ step(q, o, S1); for (const j of [(i + 1) & 3, (i + 3) & 3]){ const d = beside(o, j); if (d >= 0) step(q, d, S2); else if (d < -9) for (const m of QL[-10 - d]) step(q, m, S2); } } } }
    return null; }
  const NONE = [];
  // Then over the cells, from the goal back to the start, in the nodes the first has come to and with its answer for how far it is: hardly more than the way itself is looked at
  const togo = (q, ix, iz) => { const oc = (m) => { const a = Math.abs((QX[m] + 0.5) * PQ - ix), b = Math.abs((QZ[m] + 0.5) * PQ - iz); return QD[m] + (a > b ? a + b * (R2 - 1) : b + a * (R2 - 1)) * c2 * QF[m]; }; let h = oc(q);
    for (let i = 0; i < 4; i++){ const e = QE[q * 4 + i]; if (e >= 0){ if (QS[e]){ const v = oc(e); if (v < h) h = v; } } else if (e < -9) for (const m of QL[-10 - e]) if (QS[m]){ const v = oc(m); if (v < h) h = v; } } return h * W2; };
  const W2 = 1.02, use = t => { if (!t.g){ t.g = new Float32Array(N * N).fill(Infinity); t.par = new Int8Array(N * N); t.st = new Uint8Array(N * N); } t.us = true; };
  const tubeAt = () => { const q = nodeAt(gx, gz); use(cT); cT.g[cK] = 0; push(togo(q, gx, gz), gx, gz); };
  function tube(){ while (hn){ pop(); const ix = px, iz = pz, t = at(ix, iz), k = cK, s = cS; if (t.st[k] === 2) continue; t.st[k] = 2; exp++; if (ix === sx && iz === sz) return null;
      const g0 = t.g[k], put = (nx, nz, l) => { const q = nodeAt(nx, nz); if (q < 0 || !QS[q]) return q === -2 ? -2 : 0; const n = cT, k2 = cK; if (cS === 2){ nx -= nx & 1; nz -= nz & 1; } use(n); if (n.st[k2] === 2) return cS; const z = n.z[k2], ng = g0 + l * fD[n.d[k2]] * fZ[z]; if (ng < n.g[k2]){ n.g[k2] = ng; n.par[k2] = (ix - nx + 2) * 5 + iz - nz + 2; push(ng + togo(q, nx, nz), nx, nz); } return cS; };
      let ok = 0;
      for (let i = 0; i < 8; i += 2){ const dx = DX[i], dz = DZ[i], nx = dx < 0 ? ix - 1 : ix + dx * s, nz = dz < 0 ? iz - 1 : iz + dz * s; let r = put(nx, nz, s * c2); if (r === -2) continue; if (r === s) ok |= 1 << i; if (s === 2){ at(nx, nz); if (cS === 1) put(dx ? nx : nx + 1, dz ? nz : nz + 1, s * c2); } }
      for (let i = 1; i < 8; i += 2) if (ok & (1 << (i - 1)) && ok & (1 << ((i + 1) & 7))){ const nx = ix + DX[i] * s, nz = iz + DZ[i] * s; if (at(nx, nz) && cS === s) put(nx, nz, s * c2 * R2); } }
    return {why:'ingen vei', at:J.a, cause:'ukjent', exp}; }
  // whether the search has been at the cell at a place, for what shut her out (cause) and the pictures
  const seenAt = (ix, iz) => { const t = at(ix, iz); if (!t || t.none) return 0; if (t.bas) return t.bas.has(cK) ? 2 : 0; const n = PQ / cS, lx = cK % N, f = t.f0[Math.floor((cK - lx) / N / n) * (N / n) + Math.floor(lx / n)]; return f > 0 && t.op[cK] === 1 && QS[f - 2 + t.lb[cK]] === 2 ? 2 : 0; };
  function run(){ for (;;){ const r = search(); if (r.again) continue; if (r.need && !told){ told = true; r.soon = soon(); } return r; } }
  // The tiles the way over the chart's cells goes through (CD, downhill from the start), in the order she comes to them from both ends: the search will ask for most of them,
  // one after the other, so they are built ahead of it, several at a time (planBane)
  let told = false;
  const soon = () => { const out = [], seen = new Set(), add = (x, z) => { const ix = Math.floor(x / c2), iz = Math.floor(z / c2); if (at(ix, iz)) return; const q = [cS * c2, cFx, cFz], k = q.join(); if (!seen.has(k)){ seen.add(k); out.push(q); } }; if (!CD) return out;
    const c = CO.c, W = CO.W, H = CO.H; let i = Math.floor((J.a[0] - CO.x0) / c), j = Math.floor((J.a[1] - CO.z0) / c); if (i < 0 || j < 0 || i >= W || j >= H) return out; const P = []; let bd = CD[j * W + i];
    for (let b = -2; b <= 2 && bd === Infinity; b++) for (let a = -2; a <= 2; a++){ const x = i + a, z = j + b; if (x >= 0 && z >= 0 && x < W && z < H && CD[z * W + x] < bd){ bd = CD[z * W + x]; i = x; j = z; } }
    for (let g = 0; g < 4000 && bd < Infinity; g++){ P.push([(i + 0.5) * c + CO.x0, (j + 0.5) * c + CO.z0]); let bx = i, bz = j; for (let q = 0; q < 8; q++){ const x = i + DX[q], z = j + DZ[q]; if (x < 0 || z < 0 || x >= W || z >= H) continue; const d = CD[z * W + x]; if (d < bd){ bd = d; bx = x; bz = z; } } if (bx === i && bz === j) break; i = bx; j = bz; }
    for (let k = 0; k < P.length / 2; k++) for (const p of [P[k], P[P.length - 1 - k]]) add(p[0], p[1]); return out; };
  function search(){
    if (!J.ready){ const ax = Math.floor(J.a[0] / c2), az = Math.floor(J.a[1] / c2), bx = Math.floor(J.b[0] / c2), bz = Math.floor(J.b[1] / c2), m = Math.min(N - 1, Math.ceil(J.endR / c2) + 3 + 2 * (J.rb2 || 0)), need = [];
      for (const [cx, cz] of [[ax, az], [bx, bz]]) for (const q of missing(cx, cz, m)) if (!need.some(v => v[0] === q[0] && v[1] === q[1] && v[2] === q[2])) need.push(q);
      if (need.length) return {need};
      // Before the preliminary pass (which ignores depth), try both ends under the actual
      // field rules. Stage 0 neither reads nor writes the preliminary pass's open-cell cache.
      if (pre === 1 && !J.cap && J.fineR >= J.endR + 3 * c2){
        pre = 0;
        const a = nearest(ax, az), b = nearest(bx, bz);
        const closed = a && b && (closedBasin(a, b) || closedBasin(b, a));
        pre = 1;
        if (closed) return closed;
      }
      const s = nearest(ax, az), g = nearest(bx, bz); if (!s) return {why:'start', at:J.a, cause:cause(ax, az)}; if (!g) return {why:'mål', at:J.b, cause:cause(bx, bz)};
      sx = s[0]; sz = s[1]; gx = g[0]; gz = g[1]; J.ready = true; stage = 1;
      lim = exp + Math.min(J.maxExp, (J.room || 1) * (5e5 + 600 * hh(sx, sz) / (c2 * 2))); if (J.cap) lim = Math.min(lim, J.cap); if (J.all) lim = Math.min(lim, J.all);   // (a search that finds no way stops when it has looked at 600 cells for each one of the way it took to be left: the way round a bridge too low for her, which the chart's cells know nothing of, is found by filling the water this side of it. J.room: this many times as many)
      const n0 = nodeAt(sx, sz); if (n0 < 0) return miss(); QS[n0] = 1; QD[n0] = 0; QP[n0] = -1; push(hh(sx, sz), n0, 0); }
    if (stage === 1){ const r = squares(); if (r) return r; }
    if (stage === 2){ const r = tube(); return r || (pre === 1 ? preDone(true) : finish()); }
    if (pre === 1) return preDone(false);
    if (far && J.cap) return {why:'for langt', at:J.b, cause:'ukjent', exp};   // (a search with a cap of its own, the second one for a shorter way: it gives up there, the way it is held against stands)
    if (!best) return {why:'ingen vei', at:J.a, cause:'ukjent', exp};
    // Nothing more to try. What shut her out, and where the water goes on behind it; where that is behind something narrow or
    // shallow on the big cells, the same is searched again on the fine ones there (three times at most)
    at(best[1], best[2]); const bxm = cX, bzm = cZ, cs = cause(best[1], best[2], true); if (cs && cs.need) return cs;
    // What the chart's cells do not know: a bridge too low for her, a causeway thinner than a cell. The way they showed went through
    // it, and the search filled the water on this side. What the search has now seen is given to the chart's cells (learn), the way
    // over them is counted again, and the search goes once more with the way round as its sense of how far it is (four times at most)
    if (far && CO && decks < 4 && learn()){ decks++; coarse();
      // (and where that leaves her no way to the goal over the cells she was given, the way round lies outside them: wider ones are asked for)
      const i = Math.floor((J.a[0] - CO.x0) / CO.c), j = Math.floor((J.a[1] - CO.z0) / CO.c); let ok = false; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++){ const x = i + a, z = j + b; if (x >= 0 && z >= 0 && x < CO.W && z < CO.H && CD[z * CO.W + x] < Infinity) ok = true; }
      if (!J.coDone && (!ok || (far && decks === 1 && !(J.soft && !J.side) && viaEdge()))) return {needCo:true};
      rewind(); return {again:true}; }
    if (far) return {why:'for langt', at:[bxm, bzm], cause:cs, exp, decks, refined, fineN};
    if (behind && (cs === 'grunt' || cs === 'trangt') && refined < 3 && behind.some(q => q[2] === 2)){ refined++; for (const q of behind) fineAt(q[0], q[1], 60); fineAt(bxm, bzm, 60); reset(); return {again:true}; }
    return {why:'ingen vei', at:[bxm, bzm], cause:cs, exp, decks, refined, fineN}; }
  // What shuts her out. At an end (no water for her within reach of the place): what the cells round it are shut by. For a search
  // that came to nothing (wall): what she would have to be without to come on from where it came nearest the goal: under a deck
  // too low, over water too shallow, or through a gap too narrow; else it is land (or a chart that is not in). behind: the cells
  // the way through went over that were shut to her ([x, z, their size]), for the search on finer cells
  function cause(ix, iz, wall){ const w = {grunt:0, bru:0, trangt:0, land:0, ukjent:0}; behind = null; for (let b = -4; b <= 4; b++) for (let a = -4; a <= 4; a++) if (okAt(ix + a * 2, iz + b * 2, w) === -1 && !wall) w.ukjent++;
    if (!wall) return w.ukjent > 40 ? 'ukjent' : w.grunt ? 'grunt' : w.bru ? 'bru' : 'land';
    const reach = Math.ceil(300 / c2), need = [];   // (the way through is looked for within 300 m; the tiles it comes to that are not in are asked for first)
    // whether she could be at a place were she without what the kind names (-1: the tile is not in, and is asked for)
    const pass = (nx, nz, kind) => { const t = at(nx, nz); if (!t){ const c = cS * c2, fx = cFx, fz = cFz; if (!need.some(v => v[0] === c && v[1] === fx && v[2] === fz)) need.push([c, fx, fz]); return -1; } if (t.none) return 0;
      const k = cK, zz = t.z[k], u = deck(t, k), d = t.d[k]; if (zz === 255 || d < 1) return 0;
      if (kind === 'bru' && zz < zNeed(cX, cZ)) return 0;   // (through a gap too narrow the water is not asked for either: a cell's water is the least a cell and a half round it, land too)
      if (kind !== 'bru' && u !== 255 && u < J.needU) return 0; if (kind !== 'trangt' && d < (cS === 1 ? J.needD2 : J.needD4)) return 0;
      // (and were she without a deck's height, the water under her side still shuts the cell as the search has it: asked last, for it looks up the cells round this one)
      if (kind === 'bru'){ const ok = sideOk(nx, nz); at(nx, nz); if (!ok) return 0; } return 1; };
    for (const kind of ['bru', 'grunt', 'trangt']){ const seen = new Map([[key(ix, iz), -1]]), qx = [ix], qz = [iz], shut = [0];
      for (let h = 0; h < qx.length && h < 40000; h++){ at(qx[h], qz[h]); const s = cS; for (let i = 0; i < 8; i += 2){ let nx = qx[h] + DX[i] * s, nz = qz[h] + DZ[i] * s; at(nx, nz); if (cS === 2){ nx -= nx & 1; nz -= nz & 1; } const kk = key(nx, nz); if (seen.has(kk)) continue; seen.set(kk, h);
        if (Math.abs(nx - ix) > reach || Math.abs(nz - iz) > reach) continue;
        if (pass(nx, nz, kind) !== 1) continue; const st = seenAt(nx, nz), sz2 = cS, mx = cX, mz = cZ;
        if (sz2 === 1 && s === 2 && pass(qx[h] + DX[i], qz[h] + DZ[i], kind) !== 1) continue;   // (the fine cell stepped over, as in the search)
        const o = okAt(nx, nz);
        if (st !== 2 && o === 1 && (sz2 === 2 || s === 1 || okAt(qx[h] + DX[i], qz[h] + DZ[i]) === 1)){ behind = []; for (let q = h; q >= 0; q = seen.get(key(qx[q], qz[q]))){ if (shut[q]) behind.push([shut[q][0], shut[q][1], shut[q][2]]); if (behind.length > 200) break; } if (behind.length) return kind; behind = null; }   // (open water come to over nothing that was shut is no answer)
        qx.push(nx); qz.push(nz); shut.push(o === 1 ? 0 : [mx, mz, sz2]); } }
      if (need.length) return {need}; }
    return w.ukjent > 8 ? 'ukjent' : 'land'; }
  // what the straight way between two points costs (as the search counts: its length, more near the land); -1 where a cell on it is shut
  const los = (ax, az, bx, bz) => { const L = Math.hypot(bx - ax, bz - az); let c = 0, u = 0;
    for (let guard = 0; guard < 1e6; guard++){ const x = ax + (bx - ax) * (L ? u / L : 0), z = az + (bz - az) * (L ? u / L : 0), ix = Math.floor(x / c2), iz = Math.floor(z / c2); if (okAt(ix, iz) !== 1) return -1;
      at(ix, iz); const dm = cT.d[cK] * J.q, st = Math.min(cS * c2 * 0.5, Math.max(L - u, 1e-9));
      if (dm - Math.hypot(x - cX, z - cZ) < J.clr + cS * c2 * 0.25 && !nearEnd(x, z)) return -1;   // (the distance is from the cell's middle: no nearer than that less the way from the middle)
      if (u >= L) break; c += st * (1 + (dm >= J.pref ? 0 : J.k * (1 - dm / J.pref))) * fZ[cT.z[cK]]; u = Math.min(L, u + st); }
    return c; };
  // The first time round (pre 1) only what is solid shuts a cell: the way then found shows where she would go were the big cells not
  // too coarse for a narrow sound or a harbour's mouth, and the big cells on it that are shut to her are made fine before the search
  // proper (16 blocks at most). So a sound of 13 m is tried also where a longer way round is open on the big cells
  // And that way's own length, pulled straight where the cells between two of its points are open (h0): what the way proper is held
  // against, to tell a clear detour without a reference (planOmvei)
  const seeP = (ax, az, bx, bz) => { const L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(L / c2)); for (let i = 0; i <= n; i++) if (okAt(Math.floor((ax + (bx - ax) * i / n) / c2), Math.floor((az + (bz - az) * i / n) / c2)) !== 1) return false; return true; };
  const preLen = C => { const P = []; for (let q = 0; q < C.length; q += 2){ at(C[q], C[q + 1]); P.push([cX, cZ]); } const n = P.length; let i = 0, len = 0;
    while (i < n - 1){ let k = i + 1; for (;;){ if (k === n - 1) break; const nx = Math.min(n - 1, k + Math.max(1, k - i)); if (seeP(P[i][0], P[i][1], P[nx][0], P[nx][1])){ k = nx; continue; }
        let a = k, b = nx; while (b - a > 1){ const mid = (a + b) >> 1; if (seeP(P[i][0], P[i][1], P[mid][0], P[mid][1])) a = mid; else b = mid; } k = a; break; }
      len += Math.hypot(P[k][0] - P[i][0], P[k][1] - P[i][1]); i = k; } return len; };
  function preDone(found){ const C = []; if (found){ let ix = sx, iz = sz; for (let guard = 0; guard < 4e6; guard++){ at(ix, iz); C.push(ix, iz); if (ix === gx && iz === gz) break; const p = cT.par[cK]; ix += Math.floor(p / 5) - 2; iz += p % 5 - 2; } }
    if (C.length && !h0) h0 = preLen(C);
    pre = 2; reset(); const n0 = fine.size; // (and where the water costs instead of shutting, J.soft, a big cell with too little of it is not shut but is as coarse: its water
    // is the least within 6 m, the foreshore's on both sides of a sound that has enough down its middle. Left big, the sound cost
    // J.soft and J.slow times its length in the second search, and the way round won: Stamsund with kyst21, steg 142)
    for (let q = 0; q < C.length && fine.size - n0 < 16; q += 2){ const o = okAt(C[q], C[q + 1]); at(C[q], C[q + 1]); if (cS === 2 && (o === 0 || (J.soft && cT && !cT.none && cT.z[cK] < J.needZ))) fineAt(cX, cZ, 30); }
    fineN += fine.size - n0; reset(); return {again:true}; }
  function finish(){ const C = []; let ix = sx, iz = sz; at(ix, iz); const all = cT.g[cK];   // (the cells were searched from the goal's end)
    for (let guard = 0; guard < 4e6; guard++){ at(ix, iz); C.push([cX, cZ, all - cT.g[cK]]); if (ix === gx && iz === gz) break; const p = cT.par[cK]; ix += Math.floor(p / 5) - 2; iz += p % 5 - 2; }
    const n = C.length, out = [C[0]]; let i = 0;
    // Pulled straight: from each point the farthest one the straight way to is open and costs no more than the way found between
    // them did (so where she kept off the land because there was room, she still does)
    const see = (a, b) => { const c = los(C[a][0], C[a][1], C[b][0], C[b][1]); return c >= 0 && c <= (C[b][2] - C[a][2]) * 1.002 + 0.01; };
    while (i < n - 1){ let k = i + 1;
      for (;;){ if (k === n - 1) break; const nx = Math.min(n - 1, k + Math.max(1, k - i));
        if (see(i, nx)){ k = nx; continue; }
        let a = k, b = nx; while (b - a > 1){ const mid = (a + b) >> 1; if (see(i, mid)) a = mid; else b = mid; }
        k = a; break; }
      out.push(C[k]); i = k; }
    const path = out.map(q => [q[0], q[1]]);
    // (the ends as they were given: the first and the last cell's middle give way to them where they are in the same cell)
    if (Math.hypot(path[0][0] - J.a[0], path[0][1] - J.a[1]) < c2 * 1.5) path[0] = J.a.slice(); else path.unshift(J.a.slice());
    const e = path.length - 1; if (Math.hypot(path[e][0] - J.b[0], path[e][1] - J.b[1]) < c2 * 1.5 && e > 0) path[e] = J.b.slice(); else path.push(J.b.slice());
    return {path:gentle(path), exp, cells:n, refined, fineN, decks, h0}; }
  // A jog she cannot sail (her turning radius given, J.turnR): a leg between two corners that is shorter than the two turns need
  // (the radius times the tangents of the half angles). The way stepped a few metres to the side past a bridge's pier over a leg
  // of 8 m, and a 75 m ship turned 45 degrees on the spot there, her bow sweeping 26 m to the side (the bench, steg 142,
  // bru-karmsund). The two corners are slid apart along the legs before and after them, by half the radius and then double that
  // each time, till the straight way between them is open; the cost is not asked, for the leg is no way at all as it is. The first
  // and the last leg are left: by her berth she manoeuvres
  const gentle = path => { const R = J.turnR; if (!(R > 0)) return path; const D = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1]);
    const tn = (P, i) => { const a = Math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0]), b = Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]); let d = Math.abs(b - a); if (d > Math.PI) d = 2 * Math.PI - d; return Math.tan(Math.min(d, 3) / 2); };
    for (let round = 0; round < 60; round++){ let moved = false;
      for (let i = 1; i + 2 < path.length && !moved; i++){ const A1 = path[i], B1 = path[i + 1]; if (D(A1, B1) >= R * (tn(path, i) + tn(path, i + 1))) continue;
        const A0 = path[i - 1], B0 = path[i + 2], la = D(A0, A1), lb = D(B1, B0);
        for (let s = R / 2; ; s *= 2){ const sa = Math.min(s, la), sb = Math.min(s, lb), A = sa > la - 1 ? A0 : [A1[0] + (A0[0] - A1[0]) * sa / la, A1[1] + (A0[1] - A1[1]) * sa / la], B = sb > lb - 1 ? B0 : [B1[0] + (B0[0] - B1[0]) * sb / lb, B1[1] + (B0[1] - B1[1]) * sb / lb];
          if (los(A[0], A[1], B[0], B[1]) >= 0){ const mid = []; if (A !== A0) mid.push(A); if (B !== B0) mid.push(B); path.splice(i, 2, ...mid); moved = true; break; }
          if (sa >= la && sb >= lb) break; } }
      if (!moved) break; }
    return path; };
  // (for the bench's pictures and the tests: whether the cell at a place is open to her, whether the search has been there, and its size)
  const peek = (x, z) => { const ix = Math.floor(x / c2), iz = Math.floor(z / c2); const c = at(ix, iz), s = cS; return c ? [okAt(ix, iz), seenAt(ix, iz) ? 2 : 0, s] : [-1, 0, s]; };   // (-1: its tile was never asked for)
  const left = (x, z) => hh(Math.floor(x / c2), Math.floor(z / c2));   // (what the search takes to be left to the goal from a place, metres)
  return {start, put, run, block, again, co, clear, peek, left, gentle:p => gentle(p)};
}
// the worker (false where one cannot start): the search and its tiles live there
function planWorker(){ if (PLAN.w !== null) return PLAN.w;
  try { const src = 'const MK = ' + planMake.toString() + '; let PL = MK();\nonmessage = e => { const m = e.data; try { if (m.op === "reset"){ PL = MK(); postMessage({id:m.id, ok:1}); return; } if (m.op === "start"){ PL.clear(); PL.start(m.J); } else if (m.op === "tiles"){ for (const t of m.tiles) PL.put(t.c, t.fx, t.fz, t.none ? null : t); } else if (m.op === "co"){ PL.co(m.co); } else if (m.op === "block"){ for (const b of m.list || [[m.x, m.z, m.r]]) PL.block(b[0], b[1], b[2]); PL.again(); } postMessage(Object.assign({id:m.id}, PL.run())); } catch (err){ postMessage({id:m.id, why:"feil", err:String(err)}); } };';
    const w = new Worker(URL.createObjectURL(new Blob([src], {type:'text/javascript'})));
    w.onmessage = e => { const res = PLAN.wait.get(e.data.id); if (res){ PLAN.wait.delete(e.data.id); res(e.data); } };
    w.onerror = () => { PLAN.w = false; for (const res of PLAN.wait.values()) res({why:'feil', err:'the planner worker failed'}); PLAN.wait.clear(); };
    PLAN.w = w; } catch (e){ PLAN.w = false; }
  return PLAN.w; }
// why there is no way, in words (Norwegian, English)
function planWhy(r){ const c = {grunt:['for grunt for båten', 'too shallow for the boat'], bru:['brua er for lav for båten', 'the bridge is too low for the boat'], trangt:['for trangt for båten', 'too narrow for the boat'], land:['land i veien', 'land in the way'], båt:['et fartøy som ligger stille, stenger veien', 'a vessel lying still blocks the way'], ukjent:['kartet er ikke lastet der', 'the chart is not loaded there']}[r.cause] || ['ingen vei', 'no way'];
  const p = r.at ? natLL({x:r.at[0] / 1000, y:r.at[1] / 1000}) : null, at = p ? ' (' + p.lat.toFixed(4) + '° N, ' + p.lon.toFixed(4) + '° Ø)' : '', atE = at.replace('Ø', 'E');
  return r.why === 'for langt' && r.cause !== 'båt' ? ['Fant ingen bane: søket ble for stort' + at, 'Found no way: the search grew too large' + atE] : ['Fant ingen bane: ' + c[0] + at, 'Found no way: ' + c[1] + atE]; }
// The chart's own cells over the water between the two ends and a way round them, for the search's sense of how far it is (planMake,
// J.co): cells of PLAN.co m, each 1 where one of the depth layer's cells in it is water, 0 land, 2 where the chart is not in.
// null where it would be too big, or the layer is not there. In slices
function planCoarseM(ax, az, bx, bz, grow){ return Math.min(30000, Math.max(4000, Math.min(10000, Math.hypot(bx - ax, bz - az) + 3000)) * Math.pow(2.5, grow || 0)); }   // (how far round the two ends the chart's cells are taken, m: wider each time the way round was not in them)
function* planCoarseG(ax, az, bx, bz, grow){ const L = MAPD.L && MAPD.L.depth; if (!L) return null; const c = L.c * 1000, M = planCoarseM(ax, az, bx, bz, grow), span = Math.max(Math.abs(bx - ax), Math.abs(bz - az)) + 2 * M, m = Math.max(1, Math.round(PLAN.co / c)) * (span > 60000 ? 4 : span > 30000 ? 2 : 1), C = c * m;
  const i0 = Math.floor((Math.min(ax, bx) - M) / C), j0 = Math.floor((Math.min(az, bz) - M) / C), W = Math.floor((Math.max(ax, bx) + M) / C) - i0 + 1, H = Math.floor((Math.max(az, bz) + M) / C) - j0 + 1; if (W * H > 400000) return null;
  const v = new Uint8Array(W * H), r0 = L.ix0 + 1, r1 = L.ix0 + L.nx - 2, s0 = L.iy0 + 1, s1 = L.iy0 + L.ny - 2; if (FARB.F) FARB.F.at = 'plan:kart';
  for (let j = 0; j < H; j++){ for (let i = 0; i < W; i++){ let o = 0; for (let b = 0; b < m && o !== 1; b++) for (let a = 0; a < m; a++){ const ri = (i0 + i) * m + a, rj = (j0 + j) * m + b; if (ri < r0 || ri > r1 || rj < s0 || rj > s1 || !mapPackOf(L, Math.floor(ri / L.n), Math.floor(rj / L.n))){ o = 2; continue; }
        let q; try { q = rcell(L, ri, rj); } catch (e){ o = 2; continue; } if (q > 0){ o = 1; break; } } v[j * W + i] = o; if (!(i & 63)) yield; } yield; }
  return {x0:i0 * C, z0:j0 * C, c:C, W, H, v}; }
// What the search needs of the field for her (planMake's J): clr (m to the side: half her beam and the margin), needD2, needD4 (the
// same and half a cell, in the field's steps of F.q), rb2, rb4 (cells to the side a wide hull asks the water of), needZ (the water
// she needs to float over a place slowly, in the field's steps of 1 / F.zs m: her draught and FARB.keel, less the lowest tide lv) and
// needZf (with her squat sq at full speed). Half a metre under her keel is what a harbour is dredged to for the deepest boat it
// takes (07-harbours.js HARB_DRAFT, SITE_DRAFT, a unit's basin), so nothing is put on top of it here: FARB.eps is the map's own
// tolerance where the question is whether she touches, and the check asks with planKeel(), which takes it off again
function planNeeds(boat, sq, lv, side, F, c2){ const clr = boat.B / 2 + side, nd = c => Math.ceil((clr + c * 0.5) / F.q), rb = c => clr > c * 1.5 ? Math.ceil((clr - c * 1.5) / c) : 0, nz = m => Math.max(1, Math.min(254, Math.ceil(m * F.zs - 1e-6)));
  // Compare the same hull and overhead margin as farbPose. Rounding this
  // up to a whole quarter metre closed the centre of Storvalen bridge.
  return {clr, needU:(boat.air + FARB.airOver) * 4, needD2:nd(c2), needD4:nd(c2 * 2), rb2:rb(c2), rb4:rb(c2 * 2), needZ:nz(boat.T + FARB.keel - lv), needZf:nz(boat.T + sq + FARB.keel - lv)}; }
const planKeel = () => FARB.keel - FARB.eps - 1e-6;
// Her squat at the speed v for the check (sqV: hers by the speed). At BANE.vSlow and under it is counted as nothing: it is under
// 7 cm for every boat at 3 knots (16b-dyn.js dynSquat: Cb v² / 100, v in knots), and a harbour dredged to her draught and half a
// metre is water she is to pass slowly, not water that is shut. (Jonas' choice 4 says «dypgang + squat + 0,5 m»: this is the one
// place less is asked, and one line turns it.)
function planSquat(sqV, v){ return v <= BANE.vSlow + 1e-6 ? 0 : sqV(v); }
// What is shut after the check on the geometry found a touch, {x, z, r}: round the touch where that is known (the land's and the
// water's, and a vessel lying still), a cell wider for each time; round where she stood for a thing, whose touch is its middle;
// and round where she stood when the same touch comes again (seen: a Map kept through one planning). Her bow or her stern reaches
// 37 m from her middle on a 75 m ship: the touch then lies off the way itself, and shutting the cells round it changes nothing
// (the bench, steg 142: the same touch seven times over at eight places)
const planTouchP = h => /^-?\d+,-?\d+$/.test(h.id);
// A vessel lying still (hit.box: her axis, half her length and half her beam) is shut as her own box widened by the margins: circles
// along her axis (a list), not one circle round her middle as wide as she is long, which shut the only way past a boat lying along a
// floating dock (Urangsvåg with the skiff, steg 142)
// A shoal along the way need not be at the waypoint. Check the hull again at the requested point, on the last
// approach heading at the search's low water, even at rest. A missing chart or an obstruction elsewhere is no verdict.
function planShallowEnd(B, x, z, boat, H, hit, opt){
  if (hit.what !== 'grunn' || (opt && opt.to)) return false;
  const q = baneAt(B, B.len);
  if (!q || Math.hypot(q.X - x, q.Z - z) > 0.01) return false;   // the bane rounds to centimetres
  const h = farbPose(x, z, q.psi, boat, H, {keel:planKeel()});
  return !!h && h.what === 'grunn' && Number.isFinite(h.keel);
}
// Whether the search gives up after what the check found (hit): n counts the tries, {tries, boats}, and is moved on. A vessel lying
// still has a count of its own (PLAN.boatTries): each try learns one, and ten lay at anchor in the basin at Varangerbotn, so the way
// in was given up after six though the way out went between them (the bench, 10.12.2026). What the map does not know, at once
function planGiveUp(hit, n, max){ if (hit.what === 'ukjent') return true; return hit.what === 'båt' ? ++n.boats > PLAN.boatTries : ++n.tries > max; }
// (the same shoal touched again within PLAN.shoal m: what is shut there grows to twice as much for each time, up to 15 cells more. With a cell more each time the ways
// crept along it ten metres at a time, and six of them were all there are: the skiff by Nesna gave up in 1.5 m of water with a way 100 m off)
function planBlockOf(hit, boat, side, c2, tries, seen){ const key = hit.what + ':' + hit.id, n = seen.get(key) || 0; seen.set(key, n + 1);
  if (hit.what === 'grunn'){ const G = seen.get('grunner') || []; seen.set('grunner', G); const k = Math.min(4, G.filter(q => Math.hypot(q[0] - hit.x, q[1] - hit.z) < PLAN.shoal).length); G.push([hit.x, hit.z]); tries += 2 ** k - 1; }
  const tp = (hit.R || planTouchP(hit) || hit.px == null) && !n, half = boat.B / 2 + side;
  if (tp && hit.box){ const [ux, uz, l, w] = hit.box, r = w + half + c2 * (1 + tries), k = Math.max(1, Math.ceil(2 * l / r)), list = [];
    for (let i = 0; i <= k; i++){ const s = -l + 2 * l * i / k; list.push([hit.x + ux * s, hit.z + uz * s, r]); }
    return {x:hit.x, z:hit.z, r:Math.hypot(l, r), list}; }
  return tp ? {x:hit.x, z:hit.z, r:(hit.R || 0) + half + c2 * (1 + tries)} : {x:hit.px != null ? hit.px : hit.x, z:hit.pz != null ? hit.pz : hit.z, r:half / 2 + c2 * (1 + tries)}; }
// Whether a touch at X, Z (her middle) is her own berth (the bench's rule, tools/autonav/benk.js), a and b the ends ([x, z] m), own
// how far from them (m), L her length. The water by where it is; a vessel
// lying still (her box) by her middle, as the observer counts her (Sandshamn with the autoliner, steg 142: a ship of 75 m whose middle
// lay 97 m from the quay was let pass by her nearest point, and touched); a boat on a mooring buoy by the edge of the circle she swings
// on; a touch with a place of its own (the land's, by its id) where it is; a thing, whose touch is its middle, by where she is
// zn: an end she manoeuvres at with her heading (planBane's opt.from and opt.to, G2), {side, a:{r, n0}, b:{r, n0}} (a or b null:
// that end as above). There the land, a quay and a thing are not let through whole: she may be nearer them than the margin, as a
// boat by her quay is, but not in them. How near by how far her middle is from the berth: n0 m (what she has at the berth itself,
// 0.3 m at most) within half her length, then evenly more out to the margin (side) at r m. Evenly, so the search for the manoeuvre
// and the check of the bane ask the same of the same place: with the whole berth let through within 0.9 of her length and the full
// margin asked from there, the check found the manoeuvre «in the quay» a metre past that line, and it was thrown away at 66 of 77
// harbours for the skiff on the way in (--alle, 28.11.2026); and within the line her stern could swing through the quay
// At an ordinary point at sea she has no berth. The two ends are independent, including on
// a way from a quay to a fishing ground. The local harbour search only asks about one berth
// (both points are that same berth).
// The water by her own berth (steg 146): less than the margin under her is let pass there, for a quay may have no more, but not the ground itself: never less than z.k0, which
// is none, or what she has lying at the berth where that is less (a naust's slip is dry under her). Until then every shoal within own of the berth was let pass, and the manoeuvre
// in to Lesund with the 21 m boat went over a rock that dries 2.5 m, 20 m off the quay (--alle, 02.01.2027)
// What is less than none is for where she lies alone, her hull there and PLAN.havn.lie m round it (z.lie): at a rorbu or a naust her side lies in over the edge of the shore behind the quay's
// face, 2 m of ground over her keel, and with that let pass within the whole of own she came in over the beach beside the pit dug for her (Kvalvik in Lyngen with the boat of 15 m, --hjem, 02.01.2027)
function planLies(h, l){ const dx = h.x - l.x, dz = h.z - l.z, s = Math.sin(l.hd), c = Math.cos(l.hd), m = PLAN.havn.lie; return Math.abs(dx * s - dz * c) <= l.L / 2 + m && Math.abs(dx * c + dz * s) <= l.B / 2 + m; }
function planBed(h, a, b, own, zn, atA, atB){ if (!zn || h.keel == null) return true; let in_ = false, ok = false;
  for (const [on, E, z] of [[atA, a, zn.a], [atB, b, zn.b]]) if (on && z && z.k0 != null && Math.hypot(h.x - E[0], h.z - E[1]) < own){ in_ = true; if (h.keel >= (!z.lie || planLies(h, z.lie) ? z.k0 : Math.max(z.k0, z.kn)) - 1e-9) ok = true; }
  return ok || !in_; }
// The vessels by her berth (steg 146): one that touches her, or is nearer than the margin m, as she lies there is let pass, as near as it is then, for no way in keeps clear of it. Any other
// is in her way as it is anywhere. Until then every vessel within own of the berth was let pass, 50 m for the boat of 38, and she went in to Finnøy through two fast ferries at their quay
// 45 m from hers (--alle, 02.01.2027). The vessels are the game's own, and none of them lies in her berth (berthKeep, 07-harbours.js) but by the timetable
function planBeside(x, z, hd, boat, H, m){ const by = new Map(); try { farbPose(x, z, hd, boat, H, {m:m + 2 * PLAN.havn.strict, boats:true, trafficOnly:true, skip:h => { by.set(h.id, h.d || 0); return true; }}); } catch (e){} return by; }
function planBoatBy(h, z){ return !z || !z.by || z.by.has(h.id) && (h.d || 0) >= z.by.get(h.id) - (z.bt || 0.05 + PLAN.havn.strict); }   // (bt: for the search, which asks PLAN.havn.strict more than the check)
function planSkip(h, X, Z, a, b, own, L, zn, ends){
  const atA = !ends || (!!ends.from && !(ends.seaA && (h.box || h.R)));
  const atB = !ends || !!ends.to;
  if (!atA && !atB) return false;
  const nearE = (x, z, r) => (atA && Math.hypot(x - a[0], z - a[1]) < r) || (atB && Math.hypot(x - b[0], z - b[1]) < r);
  if (h.what === 'grunn') return nearE(h.x, h.z, own) && planBed(h, a, b, own, zn, atA, atB); if (h.box || h.R){ const r = own + (h.box ? 0 : h.R); return atA && Math.hypot(h.x - a[0], h.z - a[1]) < r && planBoatBy(h, zn && zn.a) || atB && Math.hypot(h.x - b[0], h.z - b[1]) < r && planBoatBy(h, zn && zn.b); }
  if (!zn || (!zn.a && !zn.b)) return planTouchP(h) ? nearE(h.x, h.z, own) : nearE(X, Z, 0.9 * L);
  for (const [E, z] of [[a, zn.a], [b, zn.b]]){ if (!z) continue; const D = Math.hypot(X - E[0], Z - E[1]), f0 = 0.5 * L; if (D >= z.r) continue;
    return (h.d || 0) >= (D <= f0 ? z.n0 : z.n0 + (zn.side - z.n0) * (D - f0) / Math.max(1e-6, z.r - f0)) - 1e-9; }
  const o1 = (x, z, r) => (atA && !zn.a && Math.hypot(x - a[0], z - a[1]) < r) || (atB && !zn.b && Math.hypot(x - b[0], z - b[1]) < r);
  return planTouchP(h) ? o1(h.x, h.z, own) : o1(X, Z, 0.9 * L); }
// Whether a bane of len m is a clear detour, held against the way the search first found with only what is solid shutting a cell
// (h0 m, planMake's preDone: land and a deck too low for her, on the field's own cells, pulled straight). No reference is asked,
// and that way is never longer than the shortest she can sail with her margins. (The way over the chart's cells of 100 m was tried
// first and is too loose: it called most trips detours, each then searched twice.)
// Over PLAN.omvei times as long and PLAN.omveiM m more (a short trip out of a harbour is not searched twice for some metres), the
// second search is tried too (planBane, opt.soft), and the shorter bane that the check lets through is taken. The bench, steg 142,
// point 4: Stamsund, 1.25 times the reference, where the field's water (the least within a cell and a half) shut a sound the
// geometry has water enough in
PLAN.omvei = 1.1; PLAN.omveiM = 80; PLAN.omveiWin = 0.97; PLAN.omveiCap = [30000, 3, 3];   // (omveiCap: the second search looks at no more cells than this and this many times what the first did, and the check shuts and searches again this many times at most: where the first way was the shortest there is, the second is not to cost many times as much)
// How many places the second search may look at: a part of what the first did; where the caller has said how much there is to look at in all (o.ask), what is left of that, or as much again when it is known that the
// way could be clearly shorter than the first one's len m (o.least): a skiff's 5.2 km by Mandal were 11.4 without
function planAgainCap(exp, len, o){ const own = PLAN.omveiCap[0] + PLAN.omveiCap[1] * exp; return Math.round(Math.min(own, o && o.ask ? Math.max(1, o.ask * (o.least > 0 && o.least < len * 0.9 ? 2 : 1) - exp) : Infinity)); }
function planOmvei(len, h0){ return h0 > 0 && len > h0 * PLAN.omvei + PLAN.omveiM; }
// The boat as the planner asks the map for her. Till the bridges have their real clearances (steg 141b, Jonas' choice 6) her height
// under them is counted as the game counts it today (11b-obstacles.js obsAir and obsBridge): 0.35 of her length (2 to 16 m), held
// against the deck's height by the old rule with no tide. The map has two things ahead of that: the model's own height with its
// aerials (VESSELS.air: the sjark's 8.6 m, where the rule gives 3.7), and the deck measured from the highest tide. Both together
// shut bridges every boat passes today (the bench, 24.11.2026: Hønebrua, Storvalen, Reine), so here she gets the rule's height less
// the highest tide where she sails (x, z, m). PLAN.realAir turns it when the bridges are real too
function planBoat(type, x, z){ const b = farbBoat(type); if (!PLAN.realAir){ let hat = 0; try { hat = x != null ? farbHat(x, z) || 0 : 0; } catch (e){} b.air = Math.max(0.5, Math.min(16, Math.max(2, b.L * 0.35)) - hat); } return b; }
// Of the harbour manoeuvres kept ([{H:{x, z, psi}, R}]), the one whose place on the way is nearest H, within a tenth of her length (2 m at least) and a quarter of a radian; else null
function planHavnNear(kept, H, L){ let best = null, bd = Math.max(2, 0.1 * L); for (const q of kept || []){ const d = Math.hypot(q.H.x - H.x, q.H.z - H.z), a = Math.abs(Math.atan2(Math.sin(q.H.psi - H.psi), Math.cos(q.H.psi - H.psi))); if (d <= bd && a <= 0.25){ bd = d; best = q.R; } } return best; }
// The vessels lying still, listed afresh for a plan: fixBoats (11b-obstacles.js) keeps its list for the game minute, and the list is
// those within AIS range of where she was when it was made. A plan made in the same minute from another place (another of her boats,
// and the bench, which puts the clock back for every trip) then had the vessels round the place before: Senjahopen out, steg 142,
// planned past nothing and sailed at 5 knots through two ships lying 262 m from the quay
function planFresh(part){ try { FIX.boats = null; } catch (e){} PLAN.hvMemo = new Map(); PLAN.hvOk = new Map(); PLAN.hvBig = 0; if (!part || !(performance.now() - PLAN.hvT < 60000)){ PLAN.hvPose = new Map(); PLAN.hvShut = new Map(); PLAN.hvT = performance.now(); } }   // (and the harbour manoeuvres found for the plan before: the vessels may lie otherwise)
// Shared by the search and the last check of the actual plotted geometry at departure.
function planLowWater(H0, hrs, ax, az){
  let Hmin = H0, lv = Infinity; for (let h = 0; h <= hrs + 1e-9; h += 1 / 6){ const v = farbTide(H0 + h, ax, az); if (v < lv){ lv = v; Hmin = H0 + h; } }
  return {Hmin, lv};
}
function planZones(boat, Hmin, side, own, ax, az, bx, bz, opt, dep, arr){
  // (what she has to the land, the quay and the things at the berth itself, PLAN.havn.fend at most: n0 for the check, n0s for the
  // search, which asks PLAN.havn.strict more of every place so that what it finds stands in the check)
  const zn = dep || arr ? {side, a:null, b:null} : null;
  if (zn){ const HV = PLAN.havn, at0 = (x, z, hd) => { let m = HV.fend, k = HV.bed; try { farbPose(x, z, hd, boat, Hmin, {m:HV.fend, keel:planKeel(), skip:h => { if (h.what === 'grunn'){ if (h.keel < k) k = h.keel; } else if (!h.box && !h.R && (h.d || 0) < m) m = h.d || 0; return true; }}); } catch (e){} const n0s = Math.max(0, m - 0.05); return {r:own, n0:Math.max(0, n0s - HV.strict), n0s, k0:k - HV.bed, k0s:k, kn:0, lie:{x, z, hd, L:boat.L, B:boat.B}, by:opt && opt.past ? null : planBeside(x, z, hd, boat, Hmin, side)}; };   // (k0, k0s: the water, planBed, for the check and for the search; by: the vessels)
    if (dep) zn.a = at0(ax, az, opt.from.hd); if (arr) zn.b = at0(bx, bz, opt.to.hd); }
  return zn;
}
function planSweepOpt(boat, side, sq, P, skip){ return {m:side, keel:planKeel(), squat:sq, sqV:P ? v => planSquat(u => dynSquat(P, u, false), v) : null, boats:true, skip}; }
// Her squat for a part that is to be joined to others: the most of it at the speeds within one step of the speed's own places (baneSpeed, BANE.ds). They are counted from the start of the bane, so the
// last hundred metres of a long way have them elsewhere than the same metres alone: 4.1 m/s and 4.8 at one place by the quay at Kabelvåg, 29.12.2026
function planJoined(sqV, o){ return v => { if (v <= BANE.vSlow + 1e-6) return 0; const d = baneBefore(o, v, BANE.ds) - v; return Math.max(sqV(v - d), sqV(v), sqV(v + d)); }; }
// The parts of a bane her hull is swept along, [[from, to] ...] m along: all of it, or what is not known already. K: {d, a (m of it at its two ends that are ready ways, swept when they were laid: the
// first and last HLED.swept m only, for the vessels lying there today), at(x, z) (whether nothing is there for her to touch)}. What lies still by the way today is looked over as well
function planShore(B, K, ax, az){ if (!K) return [[0, B.len]]; const out = [], add = (u, v) => { u = Math.max(0, u); v = Math.min(B.len, v); const l = out[out.length - 1]; if (l && u <= l[1]) l[1] = Math.max(l[1], v); else out.push([u, v]); }, W = [], w = HLED.swept, D = 25; try { fixBoats(ax, az); for (const o of FIX.boats.all) W.push(o); } catch (e){}
  for (let s = 0;; s = Math.min(B.len, s + D)){ const g = baneAt(B, s), e = B.len - s, end = K.d && s < w || K.a && e < w, laid = K.d && s < K.d - 100 || K.a && e < K.a - 100; if (end || !laid && !K.at(g.X, g.Z) || W.some(o => Math.abs(o.x - g.X) < 150 && Math.abs(o.z - g.Z) < 150 && Math.hypot(o.x - g.X, o.z - g.Z) < o.l + 80)) add(s - D, s + D); if (s >= B.len) return out; } }
// Reserve a straight join and one metre of the original path per manoeuvre. Each end needs at least
// one join length for the harbour search itself. Split a short berth-to-berth trip before either end is built.
function planHavnReach(total, ends, join){
  const reach = total / ends - join - 1;
  return reach >= join ? reach : 0;
}
// The bane from a to b (km) for a boat of the type (hers when left out): {bane, pts (for a plan, each with s), nm, ms, tiles, tries,
// exp, Hmin} or {why (words), cause, at ([X, Z] m), ms}. opt: {kn (the speed she is sent at), end (false: she does not stop at b),
// side (the margin to the side, m), hour and hrs (when she sails and for how long the tide is asked, game hours), near (the way is
// one of a longer one's ends), net:false (never over the net of fairways, 17e-hovedled.js), brief (no more places looked at than
// a way the net has as well is worth, HLED.exp, or ask), under (m: how long the way is that she has already; longer ones are not looked for),
// turn (searched from the other end than it would be: from the first it grew too large), way (the way as it is laid beforehand,
// [[X, Z, the corner's radius, the speed] ...] from a to b: nothing is searched, the manoeuvre is made and her hull swept along the HLED.swept m nearest the
// berth; {why:'way'} where that does not hold, 17e-hovedled.js hledReady), man (and its manoeuvres, {d, a}, out of the first berth and into the last,
// each {k, mv}: how many half lengths past PLAN.havn's own distance it meets the way, and its moves, planHavnPts: searched only where it does not hold today, a vessel in the way),
// whole (with way: swept from end to end, not only by the berth), known (what of it need not be, planShore), memo (the pieces already swept)}. Asynchronous: the tiles are built as the search asks for them
// A vessel that lies in the way close by her berth now (planBeside) is gone round where that can be done, and where it cannot she has her way all the same and waits for it outside, as she does for
// one that has come since (17d-styr.js styrTraffic): in to the yard in Lurøy the autoliner was told it is too narrow, and it is not, a fast ferry lay there for the night (steg 146). So the way is
// found first without asking about those (past true), and only where it goes through one is it asked for a way round (past false): at once for a route that is to be shown now (later), behind it
async function planBane(a, b, type, opt){ const e = opt && (opt.from && opt.from.hd != null || opt.to && opt.to.hd != null); if (!e || opt.past != null || opt.near || opt.soft || opt.keep || opt.way || opt.net === false) return planBaneA(a, b, type, opt);
  const ask = o => planBaneA(a, b, type, Object.assign({}, opt, o)), P = await ask({past:true}); if (!P || !P.bane || !planMeets(P.bane, type || S.boat.type, opt)) return P;
  const round = async off => { const R = await ask({past:false, later:false, off:off || opt.off}); return R && R.bane ? R : P; }; if (!opt.later) return round(); P.more = round; return P; }
// whether the bane B goes through a vessel that lies within own of one of her berths and is not by her hull there
function planMeets(B, ty, opt){ try { const boat = planBoat(ty, B.Q[0][0], B.Q[0][1]), own = BANE.own * boat.L, H = S.t / 60, step = Math.max(0.5, Math.min(2, boat.L / 2));
  for (const [e, u] of [[opt.from, 0], [opt.to, 1]]){ if (!e || e.hd == null) continue; const X = e.x * 1000, Z = e.y * 1000, by = planBeside(X, Z, e.hd, boat, H, FARB.side), far = Math.min(B.len, 2 * own + boat.L);
    for (let k = 0; k <= far; k += step){ const q = baneAt(B, u ? B.len - k : k); if (farbPose(q.X, q.Z, q.psi, boat, H, {m:FARB.side - 0.05, boats:true, trafficOnly:true, skip:h => Math.hypot(h.x - X, h.z - Z) >= own + (h.box ? 0 : h.R || 0) || planBoatBy(h, {by})})) return true; } } } catch (e){} return false; }
async function planBaneA(a, b, type, opt){ if (!(opt && (opt.near || opt.soft || opt.keep || opt.net === false))){ planFresh(); const D = !(opt && opt.way) && await planDry(a, b, type || S.boat.type, opt); if (D) return D; } if (hledWant(a, b, opt)){ const R = await hledBane(a, b, type, opt); if (R) return R; opt = Object.assign({}, opt, {net:false}); } else if (hledQuick(a, b, opt)){ opt = Object.assign({}, opt, {hope:{none:false}}); const R = await hledFast(a, b, type, opt); if (R) return R; }   // (a long way: over the net of fairways, 17e-hovedled.js; it has none: the whole search, and the net is not asked again)
  const t0 = performance.now(), ty = type || S.boat.type, boat = planBoat(ty, a.x * 1000, a.y * 1000), bb = baneBoat(ty, opt && opt.kn), F = FARB.F, c2 = PLAN.cell, H0 = opt && opt.hour != null ? opt.hour : S.t / 60;
  const ax = a.x * 1000, az = a.y * 1000, bx = b.x * 1000, bz = b.y * 1000, fail = (r, extra) => Object.assign({why:planWhy(r), cause:r.cause || r.why, at:r.at || null, decks:r.decks, refined:r.refined, fineN:r.fineN, ms:Math.round(performance.now() - t0)}, r.why === 'for langt' ? {far:true} : {}, extra || {});
  const w = planWorker(); if (!w) return fail({why:'feil', cause:'ukjent'});
  if (!(opt && (opt.soft || opt.keep))) planFresh(true);
  // the lowest water while she is on the way (the tide where she starts: it is the same within a trip of this length)
  const {Hmin, lv} = planLowWater(H0, opt && opt.hrs || Math.hypot(bx - ax, bz - az) / bb.vmax / 3600 * 1.5 + 0.25, ax, az);
  let sq = 0, P = null; try { P = dynCal(ty).P; sq = dynSquat(P, bb.vmax, false); } catch (e){}
  const side = opt && opt.side != null ? opt.side : FARB.side, own = BANE.own * boat.L;
  const J = Object.assign({c2, just:PLAN.just, N:F.N, q:F.q, a:[ax, az], b:[bx, bz], turnR:bb.R, slow:Math.max(1.5, Math.min(4, bb.vmax / BANE.vSlow)),
    pref:Math.min(F.cap - 1, Math.max(25, boat.B * 3)), k:PLAN.k, w:PLAN.w8, endR:own + c2 * 2, fineR:PLAN.fineR, maxExp:PLAN.maxExp}, planNeeds(boat, sq, lv, side, F, c2));
  // (a way that is long to sail though the places lie near, round a peninsula, grew past the search: where the net can be asked it is stopped sooner, and the net takes it, below)
  // (hope.none: nor is there one over the chart's cells, not even where only the coast's mask has water, 17e-hovedled.js. Then one search is enough, and not one that looks at everything:
  // those after it said no each time, and were more than half of the wait for the answer)
  const none = !!(opt && opt.hope && opt.hope.none); if (none) J.all = PLAN.hope;
  const led = hledMay(a, b, opt); if (led || opt && opt.brief) J.maxExp = Math.min(J.maxExp, HLED.exp, opt && opt.ask || Infinity);
  // (first: a longer trip that is to be shown at once. The search stops much sooner and the net is asked; all of it is made behind that way, or at once where the net has none)
  const first = led && opt && opt.later && !opt.ask && Math.hypot(bx - ax, bz - az) > HLED.first[0] ? HLED.first[1] : 0, whole = o => planBane(a, b, type, Object.assign({}, opt, {later:false}, o)); if (first) J.maxExp = Math.min(J.maxExp, first);
  if (opt && opt.soft) J.soft = PLAN.softK; if (opt && opt.room){ J.room = opt.room; J.maxExp = Math.min(J.maxExp, PLAN.roomExp); } if (opt && opt.under) J.most = opt.under * HLED.most;
  // (and the distance on the fine cells without the half cell the field's rounding is given: a mouth of 15 m is open to a hull that needs 11.2 with her margins, and shut where 13.5 is asked. The check has the last word)
  // (the water to her sides is still asked, a cell nearer than the first search asks it: the ring rb2 cells out and the cell and a half
  // each cell's water is the least within reach 3 m past her half beam and margin; one cell in, they reach what she needs. With no
  // ring at all a hull of 7 m was sent down a sound with her side over the foreshore, the check shut the place, and the search came
  // back with the same a few metres on: Stamsund with kyst21, steg 142)
  if (opt && opt.soft){ J.needD2 = Math.ceil(J.clr / F.q); J.rb2 = opt.bare ? 0 : Math.max(0, J.rb2 - 1); J.side = !opt.bare; if (opt.cap) J.cap = opt.cap; }
  // (the chart's cells for the way round: the packs over the box are waited for as a tap in the chart waits for them, the blocks warmed)
  const chart = async grow => { try { const M = planCoarseM(ax, az, bx, bz, grow), x0 = Math.min(ax, bx) - M, x1 = Math.max(ax, bx) + M, z0 = Math.min(az, bz) - M, z1 = Math.max(az, bz) + M;
      for (let z = z0; z < z1 + 6000; z += 6000) for (let x = x0; x < x1 + 6000; x += 6000) await mapNeed({x:Math.min(x, x1) / 1000, y:Math.min(z, z1) / 1000}, 4.5);
      await farbBlocks(x0, z0, x1, z1); return await farbRunA(planCoarseG(ax, az, bx, bz, grow)); } catch (e){ return null; } };
  // (shut in at a berth, planHavnG found when it was asked for another way of this same plan, with as much water as now or more: held says how far off she could be met (m). Where that is short of
  // where any way of hers is met, there is none, and it is not looked for again)
  const heldK = (k, x, z, hd) => [k, ty, x, z, hd, side].join(), held = (k, x, z, e) => { const v = e && e.hd != null && PLAN.hvShut && PLAN.hvShut.get(heldK(k, x, z, e.hd)); return v && v[1] >= lv - 0.01 ? v[0] : Infinity; };
  const way = opt && opt.way || null; if (!way && opt && opt.exact) for (const [k, x, z, e] of [['d', ax, az, opt.from], ['a', bx, bz, opt.to]]) if (held(k, x, z, e) < 0.6 * Math.max(PLAN.havn.dMin, PLAN.havn.d * boat.L)){ PLAN.n.plans++; return fail({why:'ingen vei', cause:'trangt', at:[x, z]}, {tiles:0, tries:0, exp:0, shut:[], hvWhy:[k + ':stengt']}); }
  if (!way) J.co = await chart(0); let grow = 0;
  // (searched from the end that lies more shut in, and the way turned round after: from a harbour the search has a few cells to
  // look at till it is out, and from open water towards a harbour it floods the sea round the mouth first. --alle 28.11.2026: out
  // of Smøla nord and Varangerbotn with the skiff a bane, in to them «the search grew too large» after 30 s; and where there is no
  // way, in said so after 14 to 70 s with no reason, out after 2 to 6 with one. How shut in: the coast's distance at the end)
  let rev = false; if (!way) try { await farbNeed([a], 0.45); await farbNeed([b], 0.45); const ca = farbCoast(ax, az, 400, true), cb = farbCoast(bx, bz, 400, true); rev = ca === ca && cb === cb && cb < ca - PLAN.revM; } catch (e){}
  if (none && opt.hope.rev != null) rev = opt.hope.rev;   // (a berth that no ready way was found from, when they were made, lies shut in: from there the search is soon out of water, and says what shut her in. From Engenes to the rorbu at Straumen it filled the fjord outside, and «the search grew too large» was the answer)
  if (opt && opt.turn) rev = !rev;
  if (rev){ J.a = [bx, bz]; J.b = [ax, az]; }
  PLAN.J = J;
  // (it had ways and gave up on what it touched on each, and the net has none: the whole search once more from the other end, with as much to look at. In to the yard
  // on Bokn with the autoliner there is a way from the quay out, and none that is found from the sea in)
  const turned = async () => { if (none) return null; const R = await planBane(a, b, type, Object.assign({}, opt || {}, {net:false, room:PLAN.room, turn:true})); return R.bane ? R : null; };
  const send = msg => new Promise(res => { const id = ++PLAN.id; PLAN.wait.set(id, res); w.postMessage(Object.assign({id}, msg)); });
  // Her own berth (the bench's rule, tools/autonav/benk.js: a touch within a length and a half of the ends is the quay she lies at). The land's touch is where it is; a thing's is the thing's middle, which says nothing of where along a
  // long quay she is, so a thing counts by where she herself is (within 0.9 of her length: her far end then within 1.4), and a vessel
  // lying there by her middle (planSkip)
  const seen = new Map();
  // (the water under her counts the same way, by where it is: a naust's slip is dry under her for some metres. The bench has the same
  // rule for what its observer sees of the water; what the game itself calls a grounding always counts there)
  // (opt.seaA: she starts where she lies at sea, styrLeg: no vessel by that end is her own berth's, so one she stopped for is gone round, not through)
  const ends = opt || {}, endA = [ax, az], endB = [bx, bz];
  const skip = (h, X, Z) => planSkip(h, X, Z, endA, endB, own, boat.L, zn, ends);
  // (the worker keeps the tiles it was given: thrown when the map has changed since, more of it come in, and when they are many)
  if (!way){ const fv = farbFieldVer(); if (PLAN.ver !== fv || PLAN.sent > 300){ await send({op:'reset'}); PLAN.ver = fv; PLAN.sent = 0; } }
  const aside = {n:0, last:null}; let r = way ? {path:way} : await send({op:'start', J}), tiles = 0, tries = 0, exp = 0, boatShut = null; const shut = [], gv = {tries:0, boats:0};   // (shut: what the check on the geometry found and shut, for the answer)
  const o = Object.assign({}, bb, {end:!(opt && opt.end === false)}), memo = opt && opt.memo || new Map(), rMin = Math.max(boat.B / 2, bb.R / 16);
  // (the harbour manoeuvres at the ends, where the caller gave her berths, opt.from and opt.to: planEnd's)
  const r2 = v => Math.round(v * 100) / 100;
  const hv = {dep:!!(opt && opt.from && opt.from.hd != null), arr:!!(opt && opt.to && opt.to.hd != null), Dh:Math.max(PLAN.havn.dMin, PLAN.havn.d * boat.L), join:Math.max(8, PLAN.havn.join * boat.L), n:0, drop:(opt && opt.hvDrop || []).slice(), why:(opt && opt.hvWhy || []).slice(), ban:{d:[], a:[]}, man:{d:null, a:null}, w2:0};
  const exact = opt && (opt.exact || way), nBerths = Number(hv.dep) + Number(hv.arr);
  if (hv.dep || hv.arr) try { await farbNeed([a, b], (hv.Dh + 3 * boat.L + 60) / 1000); } catch (e){}
  await planMoor();
  const zn = planZones(boat, Hmin, side, own, ax, az, bx, bz, opt, hv.dep, hv.arr);
  const sw = planSweepOpt(boat, side, sq, P, skip), atB = way && !hv.dep && hv.arr; if (way && P) sw.sqV = planJoined(sw.sqV, bb);   // (a way laid beforehand: the part of it that is swept, from her berth)
  // (the tiles the search will come to by the chart, built while it goes: one more than there are workers for them at a time, so what it asks for now is not kept waiting)
  let soon = [], going = 0; const ahead = () => { while (soon.length && going <= F.pool.length){ const [cell, fx, fz] = soon.shift(), Tf = F.N * cell; if (farbFieldTile(cell, fx, fz)) continue; going++; farbFieldNeed(fx * Tf + 1, fz * Tf + 1, (fx + 1) * Tf - 1, (fz + 1) * Tf - 1, cell).then(() => { going--; ahead(); }); } };
  for (;;){
    if (opt && opt.off && opt.off()){ soon = []; return fail({why:'ingen vei', cause:'ukjent', at:[ax, az]}, {tiles, tries, exp, shut, hvWhy:[]}); }   // (nobody waits for it any more: the route was changed, or she cast off)
    if (r.need){ const out = [], tr = []; if (r.soon) soon = r.soon; tiles += r.need.length;
      const get = async (cell, fx, fz) => { const Tf = F.N * cell; let Y = farbFieldTile(cell, fx, fz);
        for (let k = 0; k < 5 && !Y; k++){ await farbFieldNeed(fx * Tf + 1, fz * Tf + 1, (fx + 1) * Tf - 1, (fz + 1) * Tf - 1, cell); Y = farbFieldTile(cell, fx, fz); } return Y; };   // (a tile is asked for again where the map changed under it: more of it came in)
      const Q = r.need.map(q => get(q[0], q[1], q[2])); ahead();
      (await Promise.all(Q)).forEach((Y, i) => { const [cell, fx, fz] = r.need[i];
        if (Y && !Y.none){ const d = Y.d.slice(), z = Y.z.slice(), u = Y.u.slice(), du = Y.du ? Y.du.slice() : null, m = Y.m ? Y.m.slice() : null; out.push({c:cell, fx, fz, d, z, u, du, m}); tr.push(d.buffer, z.buffer, u.buffer); if (du) tr.push(du.buffer); if (m) tr.push(m.buffer); } else out.push({c:cell, fx, fz, none:true}); });
      PLAN.sent += out.length; r = await new Promise(res => { const id = ++PLAN.id; PLAN.wait.set(id, res); w.postMessage({id, op:'tiles', tiles:out}, tr); }); continue; }
    soon = [];
    // (the way round a bridge too low for her was not within the chart's cells it was given: wider ones, twice at most)
    if (r.needCo){ const co = grow < 2 ? await chart(++grow) : null; r = await send({op:'co', co}); continue; }
    // (the field's water is the least within a cell and a half, and a wide hull asks the cells to her side too: a way with water
    // enough for her on the geometry can be shut on the field. So where the search says «too shallow», it goes once more with the
    // water costing instead of shutting (as when a channel is looked for, but for a breakwater's foot), and the check on the
    // geometry, which asks her keel's own points, says whether she floats there. The same where it says «too narrow»: the
    // distance then without the half cell of rounding. The bench, steg 142: the skiff out of Øksfjord. And where a place has been shut
    // round a touch on the way: what is left then can be a low bridge, but it was the shut place that sent her there, 26.12.2026: the
    // 21 m vessel in through the gap in Husøy's breakwater at the lowest tide)
    // (far: this search or one of the two after it was not done when it stopped, so there may be a way yet: the net is asked. The 15 m vessel from the south
    // side of Moskenesøya to Ramberg: «too narrow» at once by the quay, and the second search, which gets out, grew too large, steg 144)
    // (a search with a limit that came to it is not done over with the water costing, and then once more without the ring: each took as long, 45 s and
    // 33, Skrova to Ramberg. The net is asked at once, or another place on it where this is an end of a long way. The last search of all, PLAN.room, is one with a limit too: 11 s
    // of the three of them for a purse seiner by a bridge where none had a way, 29.12.2026)
    if (r.why){ let far = r.why === 'for langt', gave = false; const stop = far && (led || opt && (opt.brief || opt.under || opt.room)); if (stop && !led) return fail(r, {far});
      if (!stop && !(none && far) && (r.cause === 'grunt' || r.cause === 'trangt' || r.cause === 'bru' && shut.length) && !(opt && opt.soft)){ const R2 = await planBane(a, b, type, Object.assign({}, opt || {}, {soft:true}, led ? {brief:true} : {}, first ? {ask:first} : {})); if (R2.bane){ R2.soft = true; return R2; } far = far || !!R2.far; gave = !!R2.gave; }
      // (and where the second search with its ring to the side has none either, once more with no ring at all, as it was before 27.11.2026: a 75 m hull out of a basin whose own dredged water the ring reaches past, Sandshamn verft)
      if ((r.cause === 'grunt' || r.cause === 'trangt') && opt && opt.soft && !opt.bare && !opt.cap){ const R3 = await planBane(a, b, type, Object.assign({}, opt, {bare:true})); if (R3.bane){ R3.soft = true; return R3; } far = far || !!R3.far; gave = !!R3.gave; }
      // (a vessel lying still was shut on the way and then there was none: she is what stands in the way, not the place the search
      // gave up at. Urangsvåg with the skiff, steg 142: «the bridge is too low» where a boat lay along a floating dock)
      if (boatShut) r = Object.assign({}, r, {cause:'båt', at:boatShut});
      // (gave: one of them had ways and gave up on what the check found on them, one after the other: a shallow sound by Stavanger, with the autoliner. The net knows how deep it is)
      if (led && (far || gave)){ const R4 = await hledBane(a, b, type, opt, true); if (first && far && R4 && R4.bane) R4.more = async off => { const S = await whole({off}); return S.bane && S.bane.len < R4.bane.len && !(S.bane.time > R4.bane.time) ? S : R4; }; if (R4 && R4.bane) return R4; if (first && far) return whole();
        // (nor the net: there is nothing more to ask, so the last search looks at more before it gives up, PLAN.room. By Hitra 4 km as the crow flies is 12 km by sea,
        // and the chart's cells, which say 4, stopped the search a little short of the way)
        if (far && !none) return planBane(a, b, type, Object.assign({}, opt || {}, {net:false, room:PLAN.room})); const R5 = await turned(); if (R5) return R5; }
      PLAN.n.plans++; return fail(r, {tiles, tries, exp:exp + (r.exp || 0), shut, far, gave}); }
    exp += r.exp || 0;
    // The way as a bane she can sail, her hull swept along it on the geometry at the lowest water. An arc that touches is made
    // tighter (she goes slower round it) till it is free or as tight as she can be turned; what touches then shuts the place
    let Q = null, B = null, hit = null, head = null, tail = null, raw = null;
    for (let pass = 0; pass < 3 + 2 * PLAN.havn.retry; pass++){ let redo = false; hit = null; const man = pass === 0 && opt && opt.man || null;
    // (the first and the last of the way with her heading in it, planHavnG: from her berth to the place she has Dh m along the way
    // the search found, and the same at the other end, sailed backwards. Where there is none, or the sweep below finds a touch within
    // it, that end is as before: the way as it came)
    { const P = rev ? r.path.slice().reverse() : r.path, cum = [0]; for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const tot = cum[P.length - 1];
      const along = d => { let i = 1; while (i < P.length - 1 && cum[i] < d) i++; const l = cum[i] - cum[i - 1], u = l > 0 ? Math.max(0, Math.min(1, (d - cum[i - 1]) / l)) : 0; return {x:P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u, z:P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u, psi:Math.atan2(P[i][0] - P[i - 1][0], -(P[i][1] - P[i - 1][1])), i}; };
      const freeH = (e0, z0, ban) => { const zs = {side:side + PLAN.havn.strict, a:{r:z0.r, n0:z0.n0s, k0:z0.k0s, kn:PLAN.havn.bed, lie:z0.lie, by:z0.by, bt:0.05}, b:null}, rB = Math.max(1, 0.12 * boat.L), K = PLAN.hvPose || (PLAN.hvPose = new Map()), k0 = [ty, e0[0], e0[1], z0.r, z0.n0s, z0.k0s, Hmin, side].join(); let seen = K.get(k0); if (!seen) K.set(k0, seen = {at:new Map(), wet:new Map()});
        return (x, z, psi) => { for (const q of ban) if (Math.hypot(x - q[0], z - q[1]) < rB) return false; const k = Math.round((x - e0[0]) * 50) + ',' + Math.round((z - e0[1]) * 50) + ',' + Math.round(psi * 200); let ok = seen.at.get(k); if (ok !== undefined) return ok;
          try { ok = !farbPose(x, z, psi, boat, Hmin, {m:side + 2 * PLAN.havn.strict, keel:planKeel(), squat:0, boats:true, wet:seen.wet, skip:(h, X, Z) => planSkip(h, X, Z, e0, e0, own, boat.L, zs)}); } catch (e){ ok = false; } seen.at.set(k, ok); return ok; }; };
      // (what was asked of a place is kept through the plan too, for the searches with something new shut: PLAN.hvPose)
      // (a manoeuvre found is kept through the plan, PLAN.hvMemo: the second search and each new try come to the same berth and
      // mostly the same place on the way, and searching it again each time took a plan from 6 s to 57)
      const havn = async (k, bp, H, fr, oo) => { const M = PLAN.hvMemo || (PLAN.hvMemo = new Map()), ban = hv.ban[k].map(q => Math.round(q[0] * 2) + ',' + Math.round(q[1] * 2)).join(';'), key = k + ty + '|' + [bp.x, bp.z, H.x, H.z].map(v => Math.round(v / 2)).join(',') + '|' + Math.round(H.psi * 8) + '|' + ban; if (M.has(key)){ const R0 = M.get(key); if (!R0) hv.why.push(k + ':' + (M.get(key + '?') || '')); return R0; }
        // (found for another part of the trip a moment ago, with no more water than now: the way out of the berth is tried first, planWarm, and is the same in the whole. Kept when a plan is begun, for it is swept with the rest whatever lies there now)
        const K1 = PLAN.hvKept && PLAN.hvKept.get(key + side); if (K1 && K1[1] <= lv + 0.01){ M.set(key, K1[0]); return K1[0]; }
        // (every place she can come to from that berth was looked at, for another way of the same plan, and this one meets her farther off than any of them: PLAN.hvShut)
        if (Math.hypot(H.x - bp.x, H.z - bp.z) > held(k, bp.x, bp.z, bp)){ M.set(key, null); M.set(key + '?', 'stengt'); hv.why.push(k + ':stengt'); return null; } PLAN.hvWhy = ''; PLAN.hvIn = 0; let R = await farbRunA(planHavnG(bp, H, boat.L, boat.B, fr, oo)); if (!R && PLAN.hvIn && !hv.ban[k].length) (PLAN.hvShut || (PLAN.hvShut = new Map())).set(heldK(k, bp.x, bp.z, bp.hd), [PLAN.hvIn, lv]);
        // (the way was searched again for a place shut far out, and comes in some metres beside where it did: the manoeuvre found for it then will do, planHavnNear. It is swept
        // with the rest. The autoliner in to the quay in Alta, 28.12.2026: one was found, the way moved 2 m, and for that there was none, nor with six times the places)
        const own2 = k + ty + '|' + Math.round(bp.x) + ',' + Math.round(bp.z) + '|' + ban, kept = PLAN.hvOk || (PLAN.hvOk = new Map()); if (!R){ const K0 = planHavnNear(kept.get(own2), H, boat.L); if (K0){ M.set(key, K0); return K0; } }
        // (the search came to its cap: once more, greedier, the way left weighing PLAN.havn.w2 times and twice the places. A longer manoeuvre than the best is still a manoeuvre: the big boats at 25 of 372 berths, --alle 28.11.2026)
        // (and for a plotted trip, which has no other end to go to: greedier still, and then over eight times the places, PLAN.havn.big of
        // those in a plan at most, for they take seconds each. 43 of the 52 the big boats lacked came to the cap, --alle 22.12.2026)
        // (and last with ahead and astern weighing the same. From the yard in Lebesby the 38 m purse seiner, who must be swung round, came to the cap at 12 000 places, and so finds it in 1 571)
        const HV = PLAN.havn; for (const [w, f, even] of exact ? [[HV.w2, 2], [HV.w3, 2], [HV.w2, 8], [HV.w3, 2, true]] : [[HV.w2, 2]]){ if (R || !/^taket/.test(PLAN.hvWhy) || f > 2 && (PLAN.hvBig = (PLAN.hvBig || 0) + 1) > HV.big) break;
          PLAN.hvWhy = ''; R = await farbRunA(planHavnG(bp, H, boat.L, boat.B, fr, Object.assign({}, even ? {kAhead:1, kAstern:1} : oo || {}, {w, maxN:f * HV.maxN}))); if (R) hv.w2++; }
        M.set(key, R); if (R){ if (!PLAN.hvKept || PLAN.hvKept.size > 200) PLAN.hvKept = new Map(); PLAN.hvKept.set(key + side, [R, lv]); } if (R) kept.set(own2, (kept.get(own2) || []).concat([{H:{x:H.x, z:H.z, psi:H.psi}, R}])); if (!R){ M.set(key + '?', PLAN.hvWhy); hv.why.push(k + ':' + PLAN.hvWhy); } return R; };
      head = null; tail = null; let d0 = 0, d1 = tot; const laid = (bp, m) => Object.assign(planHavnPts(bp, boat.L, boat.B, m.mv), {n:0}), kept = (dd, R) => ({k:Math.round((dd - target) / (boat.L / 2)), mv:R.mv});
      // (where on the way the manoeuvre meets it: Dh along, or up to two lengths farther where the search's own rule, which asks
      // a little more room than the way was found with, has her shut there: a mouth of the margin's own width, mNT92 with the
      // 21 m boat, --alle 28.11.2026: «the place on the way is shut», and no manoeuvre. A plotted trip, which must have one, up to five lengths)
      const reach = exact && nBerths ? planHavnReach(tot, nBerths, hv.join) : Infinity;
      const target = Math.min(reach, hv.Dh);
      const meet = (fr, back) => { let dd = target; const m = man && (back ? man.a : man.d); if (m) return target + m.k * boat.L / 2; for (let k = 0; k <= (exact ? 10 : 4); k++){ const d2 = target + k * boat.L / 2; if (k && d2 > Math.min(reach, tot * 0.45)) break; const H = along(back ? tot - d2 : d2); if (fr(H.x, H.z, H.psi)){ dd = d2; break; } } return dd; };
      if (hv.dep && (exact ? reach > 0 : tot > hv.Dh * (hv.arr ? 2.6 : 1.4))){ const fr = freeH([ax, az], zn.a, hv.ban.d), dd = meet(fr, false), H = along(dd), be = {x:ax, z:az, hd:opt.from.hd}, R = man && man.d ? laid(be, man.d) : await havn('d', be, H, fr, null); if (R){ hv.man.d = kept(dd, R); head = R.pts; d0 = dd + hv.join; hv.n += R.n; hv.dD = dd; } else hv.dep = false; }
      if (hv.arr && (exact ? reach > 0 : tot > hv.Dh * (hv.dep ? 2.6 : 1.4))){ const fr = freeH([bx, bz], zn.b, hv.ban.a), dd = meet(fr, true), H = along(tot - dd), be = {x:bx, z:bz, hd:opt.to.hd}, R = man && man.a ? laid(be, man.a) : await havn('a', be, H, fr, {kAhead:3, kAstern:1}); if (R){ hv.man.a = kept(dd, R); tail = planHavnRev(R.pts); d1 = tot - dd - hv.join; hv.n += R.n; hv.dA = dd; } else hv.arr = false; }
      // A plotted trip must sail from and to the actual berths, including in the shorter alternative search.
      if (exact && ((opt.from && !head) || (opt.to && !tail))){
        PLAN.n.plans++;
        return fail({why:'ingen vei', cause:'trangt', at:opt.from && !head ? [ax, az] : [bx, bz]}, {tiles, tries, exp, shut, drop:hv.drop, hvWhy:hv.why});   // (drop, hvWhy: what the manoeuvre touched and why there was none, for the bench)
      }
      // (an end with no manoeuvre goes to the harbour's own point as before the manoeuvres, opt.from.px: a bane that came to the
      // berth itself «as it came» swung her into the quay, and the check then shut the berth: Ålesund with kyst21, «no way»)
      { const na = opt && opt.from && opt.from.px != null && !head, nb = opt && opt.to && opt.to.px != null && !tail;
        if (na || nb) return planBane(na ? {x:opt.from.px, y:opt.from.py} : a, nb ? {x:opt.to.px, y:opt.to.py} : b, type, Object.assign({}, opt, {from:na ? null : opt.from, to:nb ? null : opt.to, keep:true, hvWhy:hv.why, hvDrop:hv.drop})); }
      // The join drops path samples within one metre. Extend it to a nearby sea endpoint so that
      // the selected stop survives that filter and does not get a second, metre-long final turn.
      if (exact && head && !tail && tot - d0 < 2) d0 = tot;
      if (exact && tail && !head && d1 < 2) d1 = 0;
      const mid = []; if (head){ const J = along(d0); mid.push([J.x, J.z, 0]); } for (let i = 0; i < P.length; i++) if ((!head || cum[i] > d0 + 1) && (!tail || cum[i] < d1 - 1)) mid.push(way ? P[i] : [P[i][0], P[i][1], 0]); if (tail){ const J = along(d1); mid.push([J.x, J.z, 0]); }
      // (to the centimetre, as the plan keeps them, planInto: the bane the minute step builds again from the plan is then the very
      // one that is checked here. With the manoeuvres' corners, whose legs are made for their radius, a bane built from the rounded
      // numbers had other pieces than the one that was checked, baneOf gave none, and the trip was sailed from point to point as
      // before the bane: Averøy with the skiff over land at 15 knots, the bench 27.11.2026)
      raw = {P, cum, d0, n:(head || []).length};   // (the search's own way and how much of it the manoeuvre took the place of: tools/leia/havn.js)
      Q = (head || []).concat(mid, tail || []).map(q => [r2(q[0]), r2(q[1]), r2(q[2] || 0), r2(q[3] || 0), r2(q[4] || 0), q[5] || 0]); }
    // (a way laid beforehand is swept by the berth only, so the map is asked for there: a box round the first of it)
    if (way && opt.whole){ const B0 = baneBuild(Q.map(q => q.slice()), o); for (const [u, v] of planShore(B0, opt.known, ax, az)) for (let s = Math.max(0, u); s < Math.min(v, B0.len); s += 500){ const p = baneAt(B0, s), q = baneAt(B0, Math.min(B0.len, v, s + 500)); if (!await farbNeed([{x:p.X / 1000, y:p.Z / 1000}, {x:q.X / 1000, y:q.Z / 1000}], 0.25)) return fail({why:'way', cause:'ukjent', at:[p.X, p.Z]}, {}); } }
    else if (way){ const W = atB ? Q.slice().reverse() : Q, box = [{x:W[0][0] / 1000, y:W[0][1] / 1000}]; let l = 0; for (let i = 1; i < W.length && l < HLED.swept; i++){ const d = Math.hypot(W[i][0] - W[i - 1][0], W[i][1] - W[i - 1][1]), u = d > 0 ? Math.min(1, (HLED.swept - l) / d) : 0; box.push({x:(W[i - 1][0] + (W[i][0] - W[i - 1][0]) * u) / 1000, y:(W[i - 1][1] + (W[i][1] - W[i - 1][1]) * u) / 1000}); l += d; }
      if (!await farbNeed(box, 0.25)) return fail({why:'way', cause:'ukjent', at:[W[0][0], W[0][1]]}, {}); }
    else for (let i = 0; i + 1 < Q.length; i++){ const n = Math.max(1, Math.ceil(Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]) / 2000));
      for (let j = 0; j < n; j++) if (!await farbNeed([{x:(Q[i][0] + (Q[i + 1][0] - Q[i][0]) * j / n) / 1000, y:(Q[i][1] + (Q[i + 1][1] - Q[i][1]) * j / n) / 1000}, {x:(Q[i][0] + (Q[i + 1][0] - Q[i][0]) * (j + 1) / n) / 1000, y:(Q[i][1] + (Q[i + 1][1] - Q[i][1]) * (j + 1) / n) / 1000}], 0.4)) return fail({why:'ingen vei', cause:'ukjent', at:[Q[i][0], Q[i][1]]}, {tiles, tries, exp}); }
    await planMoor(); for (let guard = 0; guard < 400; guard++){ B = baneBuild(Q, o); Q = B.Q; if (way) sw.part = opt.whole ? planShore(B, opt.known, ax, az) : atB ? [[B.len - HLED.swept, B.len]] : [[0, HLED.swept]]; hit = await farbRunA(baneFriG(B, boat, Hmin, sw, memo)); if (!hit || hit.what === 'ukjent') break;
      if (head || tail){ const hx = hit.px != null ? hit.px : hit.x, hz = hit.pz != null ? hit.pz : hit.z, zr = hv.join + boat.L, inD = head && Math.hypot(hx - ax, hz - az) < (hv.dD || hv.Dh) + zr, inA = tail && Math.hypot(hx - bx, hz - bz) < (hv.dA || hv.Dh) + zr;
        // (a touch within the manoeuvre itself: the place she stood at is shut to the harbour search and the manoeuvre found again,
        // PLAN.havn.retry times; the search asks her hull at its places and half way between, the check every 0.3 m. Past that, or
        // on the way beyond the manoeuvre, the manoeuvre is given up as before and the end goes to the harbour's point)
        if (inD || inA){ const kk = inD ? 'd' : 'a', bn = hv.ban[kk], dE = Math.hypot(hx - (inD ? ax : bx), hz - (inD ? az : bz)); if (bn.length < PLAN.havn.retry && dE < ((inD ? hv.dD : hv.dA) || hv.Dh) + 2){ bn.push([hx, hz]); redo = true; break; } }
        // (a plotted trip keeps its berths, opt.exact: there is no harbour's point to give the end to, so a touch past the manoeuvre,
        // or one left when it has been found again those times, is a touch on the way like any other: its arc is made tighter, the
        // place is shut and the way searched again round it. Until 22.12.2026 the plan was given up there, and places had a way in
        // and none out, most of them for a vessel lying still 30 to 50 m from the berth, --alle)
        if ((inD || inA) && !exact){ if (inD) hv.dep = false; if (inA) hv.arr = false; hv.drop.push((inD ? 'd:' : 'a:') + hit.what + ':' + hit.id + '@' + Math.round(hit.x) + ',' + Math.round(hit.z) + ' s' + Math.round(hit.s) + '/' + Math.round(B.len) + ' ' + Math.round(Math.hypot(hx - (inD ? ax : bx), hz - (inD ? az : bz))) + 'm'); redo = true; break; } }
      const p = B.P[hit.i];
      // (a vessel lies in the way that was given: round her, and on along it)
      if (way){ const A = planAside(Q, B, hit, aside, boat, side); if (A){ Q = A; continue; } if (aside.last && aside.last.k >= 4){ hit = aside.last.hit; break; } }
      // (water too shallow for her squat at the speed she has there: she goes slower over it, down to BANE.vSlow, before it is shut)
      if (hit.what === 'grunn' && p.vl > BANE.vSlow + 1e-6){ const v2 = r2(Math.max(BANE.vSlow, p.vl / 2));
        if (p.k === 'a'){ Q[p.c][4] = v2; continue; }
        const c0 = Q[p.c][3] || 0, u0 = hit.s - p.s0 - 15, u1 = hit.s - p.s0 + BANE.piece + 15, dx = (p.bx - p.ax) / p.len, dz = (p.bz - p.az) / p.len, ins = [];
        const m5 = (Q[p.c][5] || 0) & 3; if (u0 > 2) ins.push([r2(p.ax + dx * u0), r2(p.az + dz * u0), 0, c0, 0, m5]); if (u1 < p.len - 2) ins.push([r2(p.ax + dx * u1), r2(p.az + dz * u1), 0, v2, 0, m5]); else Q[p.c][3] = v2;
        if (ins.length){ if (!(u1 < p.len - 2)) ins[ins.length - 1][3] = c0; Q.splice(p.c, 0, ...ins); } continue; }
      if (p.k !== 'a' || p.r / 2 < rMin) break; Q[p.c][2] = r2(p.r / 2); }
    // (the manoeuvre given does not hold today: it is searched for. What she touches farther out has nothing to do with it)
    if (man && hit && hit.what !== 'ukjent'){ const hx = hit.px != null ? hit.px : hit.x, hz = hit.pz != null ? hit.pz : hit.z, by = (m, x, z, d) => m && Math.hypot(hx - x, hz - z) < (d || hv.Dh) + hv.join + boat.L; if (!way || by(man.d, ax, az, hv.dD) || by(man.a, bx, bz, hv.dA)) redo = true; }
    if (!redo) break; }
    if (!hit){ PLAN.n.plans++; PLAN.n.tiles += tiles; const R1 = {bane:B, pts:banePts(B), nm:B.len / 1852, ms:0, tiles, tries, exp, Hmin, need:J, shut, way:raw, h0:r.h0 || 0, havn:{dep:!!head, arr:!!tail, man:hv.man, n:hv.n, drop:hv.drop, why:hv.why, ban:hv.ban.d.length + hv.ban.a.length, n0:zn ? [zn.a ? zn.a.n0s : null, zn.b ? zn.b.n0s : null] : null}, ends:{a:{x:a.x, y:a.y}, b:{x:b.x, y:b.y}}};
      // (a clear detour: the second search too, and the shorter of the two that the check let through. Only then, so a trip that goes
      // nearly straight is searched once)
      if (!(opt && (opt.soft || opt.alt === false)) && planOmvei(B.len, r.h0)){ const again = async off => { let R2 = null; if (opt && opt.later) planFresh(true); try { R2 = await planBane(a, b, type, Object.assign({}, opt || {}, {soft:true, cap:planAgainCap(exp, B.len, opt), tries:PLAN.omveiCap[2], off})); } catch (e){}
        R1.alt = R2 && R2.bane ? +(R2.bane.len / B.len).toFixed(3) : 0;
        if (R2 && R2.bane && R2.bane.len < B.len * PLAN.omveiWin){ R2.soft = true; R2.alt = R1.alt; R2.ms = Math.round(performance.now() - t0); R2.tiles += tiles; R2.exp += exp; return R2; } return R1; };
        if (opt && opt.later && !opt.near) R1.more = again; else { const R2 = await again(opt && opt.off); if (R2 !== R1) return R2; } }
      R1.ms = Math.round(performance.now() - t0); PLAN.n.ms += R1.ms; return R1; }
    if (way) return fail({why:'way', cause:hit.what === 'grunn' ? 'grunt' : 'trangt', at:[hit.x, hit.z]}, {hit});
    const cs = hit.what === 'ukjent' ? 'ukjent' : hit.what === 'grunn' ? 'grunt' : hit.what === 'brudekke' ? 'bru' : 'trangt';
    if (planGiveUp(hit, gv, opt && opt.tries || PLAN.tries)){ if (led && hit.what !== 'ukjent'){ const R4 = await hledBane(a, b, type, opt, true); if (R4 && R4.bane) return R4; const R5 = await turned(); if (R5) return R5; } tries = gv.tries; PLAN.n.plans++; return fail({why:'ingen vei', cause:cs, at:[hit.x, hit.z]}, {tiles, tries, exp, shallowEnd:planShallowEnd(B, bx, bz, boat, Hmin, hit, opt), hit:hit.what + ':' + hit.id, shut, path:r.path, gave:hit.what !== 'ukjent'}); }   // (path: the last way the search gave, for the bench's pictures)
    // shut round what she touched, a cell wider for each time, and search again
    shut.push(hit.what + ':' + hit.id + '@' + Math.round(hit.x) + ',' + Math.round(hit.z) + (B.P[hit.i].k === 'a' ? ' (bue r ' + B.P[hit.i].r.toFixed(1) + ')' : ''));
    // (round the touch where that is known, the land's and the water's; round where she stood for a thing, whose touch is its middle)
    tries = gv.tries; const bl = planBlockOf(hit, boat, side, c2, tries, seen); if (hit.what === 'båt') boatShut = [hit.x, hit.z];
    r = await send({op:'block', x:bl.x, z:bl.z, r:bl.r, list:bl.list}); } }
// An end at sea where she lies on the ground or in the land whichever way she heads, at the lowest water of the trip and with no margin at all: every way is swept with her hull till it is there, so there is none, and it
// is said at once. Till 29.12.2026 it was searched for from both ends and with the water costing first, half a minute on a slow machine for a big vessel in a narrow sound (24 of the 43 trips on the bench's list that have no way).
// null: she floats there one way or other, or it is not known. For a trip the water of which is one tide's
// (each of 64 headings stands for all up to half a step to either side of it: the hull laid down is one so much smaller that it lies within hers on every one of those, a point R from her middle moving R times
// the half step, and half her beam being the least from her middle to her side. Where it floats and she does not, the step is halved and both halves looked at, PLAN.dry places in all. With her own hull on the
// 64 alone a boat in a channel hardly wider than she is was told no, though she fits on a heading between two of them; the independent control, 30.12.2026)
async function planDry(a, b, ty, opt){ const km = Math.hypot(b.x - a.x, b.y - a.y), o = opt || {}, A = [a.x * 1000, a.y * 1000], Z = [b.x * 1000, b.y * 1000]; if (km > HLED.direct) return null; const t0 = performance.now();
  try { const boat = planBoat(ty, A[0], A[1]), H0 = o.hour != null ? o.hour : S.t / 60, own = BANE.own * boat.L, {Hmin} = planLowWater(H0, o.hrs || km * 1000 / baneBoat(ty, o.kn).vmax / 3600 * 1.5 + 0.25, A[0], A[1]), hulls = new Map(), core = N => { let c = hulls.get(N); if (!c){ const k = 1 / (1 + Math.hypot(boat.L, boat.B) / boat.B * Math.PI / N); hulls.set(N, c = Object.assign({}, boat, {L:boat.L * k, B:boat.B * k})); } return c; }, sw = {m:0, keel:planKeel(), squat:0, boats:false, skip:(h, X, Y) => planSkip(h, X, Y, A, Z, own, boat.L, null, o)};
    for (const [E, p, to] of [[Z, b, true], [A, a, false]]){ if (to ? o.to : o.from) continue; if (!await farbNeed([p], 0.3)) continue; let n = 0, deep = 0, afloat = false; const Q = Array.from({length:64}, (_, i) => [i * Math.PI / 32, 64]);
      const lies = (psi, B) => { const h = farbPose(E[0], E[1], psi, B, Hmin, sw); n++; if (!h || h.what !== 'grunn' && h.what !== 'land') return true; if (h.what === 'grunn') deep++; return false; };
      while (Q.length && !afloat){ const [psi, N] = Q.pop(); if (!lies(psi, core(N))) continue; if (n >= PLAN.dry || lies(psi, boat)) afloat = true; else Q.push([psi - Math.PI / N / 2, 2 * N], [psi + Math.PI / N / 2, 2 * N]); }
      if (!afloat){ PLAN.n.plans++; const r = {why:'ingen vei', cause:deep ? 'grunt' : 'land', at:E.slice()}; return {why:planWhy(r), cause:r.cause, at:r.at, ms:Math.round(performance.now() - t0), tiles:0, tries:0, exp:0, shut:[], dry:to ? 'b' : 'a', shallowEnd:to && deep > 0}; } } } catch (e){} return null; }
// The boats of a harbour are laid at their quays and buoys the first time they are looked at with its map in (05-vessels.js moorHarbour), and a plan that has fetched the map to a place looked at all the
// harbours on the way at once: up to a second without a breath. Here one at a time, before the plan looks
async function planMoor(){ const p = S && S.boat && S.boat.pos; if (!p || !MAPD.man) return; try { for (const t of VEC.tiles.values()) for (const h of t && t.npc || []){ const b = h.boats && h.boats[0]; if (!b || dist(h, p) - (h.reach || 5) > AIS_KM || h.moorVer === VEC.ver * 1000 + COAST.built) continue; b.h = h; const t0 = performance.now(); coastMoor(b); if (performance.now() - t0 > 4) await farbBreath(); } } catch (e){} }
// A way laid beforehand and a vessel that lies in it today, at a quay or on her buoy: the way steps out round her and goes on as it was, instead of a search of the whole harbour for three metres' difference
// (steg 142, 29.12.2026: 0.6 to 1 s of the wait, four times that on a slow machine). st {n (vessels gone round), last {Q (the points before it), p (the piece), hit, x, z, r (how far round her a touch is this
// step's own), k (which of the steps is tried)}}. The steps: as far as she needs to pass, half a length's swing more, and the same on her other side; in a bend its corner is moved, towards the bend's middle
// or from it. A touch by the step is the next one's turn. Gives the points with the step in them, null where there is none (left); PLAN.aside.most vessels on one way
// (a sea mark the same, most of them PLAN.aside.mark m from the middle out: the short way by the chart's cells, 17f-kortvei.js, knows none of them. 02.01.2027)
function planAside(Q, B, hit, st, boat, m){ const hx = hit.px != null ? hit.px : hit.x, hz = hit.pz != null ? hit.pz : hit.z, r2 = v => Math.round(v * 100) / 100; let s = st.last;
  if (s && Math.hypot(hx - s.x, hz - s.z) < s.r) s.k++; else { const R = hit.what === 'merke' ? PLAN.aside.mark : hit.what === 'båt' ? hit.R : 0; if (!(R > 0) || st.n >= PLAN.aside.most) return null; st.n++; s = st.last = {Q:Q.map(q => q.slice()), p:B.P[hit.i], hit:R === hit.R ? hit : Object.assign({}, hit, {R}), x:hit.x, z:hit.z, r:R + 3 * boat.L + 20, k:0}; }
  const p = s.p, c = p.c, q = s.Q[c]; if (!q || q[5]) return null; const free = boat.B / 2 + m + 0.5, more = Math.max(1.5, boat.L * 0.1), O = s.Q.map(q => q.slice());
  if (p.k === 'a'){ const d = Math.hypot(s.x - p.cx, s.z - p.cz) - p.r, sg = d > 0 ? 1 : -1, l = Math.hypot(p.cx - q[0], p.cz - q[1]) || 1, need = s.hit.R + free - Math.abs(d); if (s.k > 3) return null;
    const off = [need * 1.1, need * 1.4 + 2 * more, -(need + 2 * Math.abs(d)) * 1.1, -(need + 2 * Math.abs(d)) * 1.4 - 2 * more][s.k] * sg; s.r = Math.max(s.r, Math.abs(off) * 4 + boat.L); O[c][0] = r2(q[0] + (p.cx - q[0]) / l * off); O[c][1] = r2(q[1] + (p.cz - q[1]) / l * off); return O; }
  // (how far she reaches to the sides of the leg and along it: a box by its corners, a circle by its radius)
  const ux = (p.bx - p.ax) / p.len, uz = (p.bz - p.az) / p.len, lat = -(s.x - p.ax) * uz + (s.z - p.az) * ux, t = (s.x - p.ax) * ux + (s.z - p.az) * uz, sg = lat > 0 ? -1 : 1, X = s.hit.box, cs = X ? Math.abs(X[0] * ux + X[1] * uz) : 1, sn = X ? Math.abs(X[0] * uz - X[1] * ux) : 0;
  const wide = X ? X[2] * sn + X[3] * cs : s.hit.R, long = X ? X[2] * cs + X[3] * sn : s.hit.R, F = Math.max(0.3, wide + free - Math.abs(lat));
  for (; s.k < 4; s.k++){ const off = [F, F + more, -F - 2 * Math.abs(lat), -F - 2 * Math.abs(lat) - more][s.k] * sg, b = long + boat.L * 0.8, a = b + Math.max(boat.L, 4 * Math.abs(off)), ins = []; s.r = Math.max(s.r, a + boat.L);
    for (const [v, o] of [[t - a, 0], [t - b, off], [t + b, off], [t + a, 0]]) if (v > 1 && v < p.len - 1) ins.push([r2(p.ax + ux * v - uz * o), r2(p.az + uz * v + ux * o), 0, q[3] || 0, 0, 0]); if (!ins.length) continue; O.splice(c, 0, ...ins); return O; }
  return null; }
// Where a bane to or from a place ends: at her berth there (07-harbours.js berthPose: where her middle lies by the quay, {x, y} km and
// her heading hd), not at the harbour's point. The simulation keeps her at the harbour's point while she is in port and the views
// draw her at the berth, so a bane to the point ended some tens of metres from where she lies, and the last of the way was a jump
// across whatever stood between (the bench's observer: a floating dock at Stø, a vessel at Urangsvåg, steg 142). null where the
// place has no berth to find (the map not in, a point at sea): the harbour's point then. The search with her heading at the berth
// (G2: back out, turn, go) is not here yet: the bane comes to the berth from the way it came
function planEnd(pid, type, kind){ if (!pid) return null; try { const bp = berthPose(pid, type || S.boat.type, kind || 'main'); if (!bp) return null; let pt = null; try { pt = portById(pid).p; } catch (e){} return {x:bp.x, y:bp.y, hd:bp.hd, px:pt ? pt.x : null, py:pt ? pt.y : null, id:kind && kind !== 'main' ? pid + '~' + kind : pid}; } catch (e){ return null; } }   // (px, py: the harbour's own point, where the bane ends when no manoeuvre to the berth is found; id: whose ready ways out it has, 17e-hovedled.js)
// ---- the harbour search with her heading (G2, steg 142, 27.11.2026) ----
// By a quay the way has her heading in it: she lies along the quay, 0.4 m off it, and a way that leaves the berth «as it came»
// swings her stern into the quay (two tries at a lead along the quay, fifth session). So the first and the last of a bane is found
// here: from the berth (bp: {x, z (m), hd}) to a place on the way and the heading she has there (goal: {x, z, psi}), over where she
// is (a lattice of g m) and how she lies (16 headings from the berth's own). From each she may go ahead or astern, straight (step m)
// or a sixteenth of a turn on the radius she is turned on by a quay (PLAN.havn.r of her length, less than she turns under way), and
// within PLAN.havn.near of her length from the berth be warped sideways (as a boat is sprung off a quay: the one way a hull that
// lies along a wall comes off it without a corner through the wall). free(x, z, psi): whether her hull may be there (planBane asks
// the map with the planner's margins and her own berth's rule; the unit tests a wall). The cost is the way's length, o.kAhead times
// ahead (1) and o.kAstern astern (3), PLAN.havn.kSide sideways, and PLAN.havn.cusp of her length each time she stops and changes.
// The way in to a berth is the way out of it sailed backwards (planHavnRev), so it is searched from the berth too, with ahead and
// astern changed (kAhead 3, kAstern 1). A generator (a yield every 32 places looked at): {pts (for baneBuild: [X, Z, the corner's
// radius, the speed, 0, how she lies on the leg and 4 where the radius stands]), len, n} or null where there is none within
// o.maxN places or o.reach m of the berth
PLAN.revM = 20;   // (m: the goal is searched from when the coast is this much nearer it than the start)
PLAN.havn = {r:0.8, rMin:5, maxN:2000, cusp:0.5, kSide:4, near:1.0, tol:3, v0:0.5, v1:1.5, d:2.5, dMin:30, join:1.0, bed:0.1, lie:1.5, fend:0.3, strict:0.15, retry:6, w2:1.5, w3:4, big:2};   // (w2: 1.5 looked at 3 to 12 times fewer places than 1 in the unit test's slot, for a way 5 % longer; 2.5 and 4 dive into the dead ends and are no better than 1. w3, big: planBane's further tries for a plotted trip)
function* planHavnG(bp, goal, L, B, free, o){ o = o || {}; const HV = PLAN.havn, NB = 16, {dphi, tt, arc, step, g, sl} = planHavnMoves(L, B);
  const near = HV.near * L, D0 = Math.hypot(goal.x - bp.x, goal.z - bp.z), reach = o.reach || D0 + 3 * L + 20, tol = Math.max(1.5 * g, HV.tol), maxN = o.maxN || HV.maxN;
  const kA = o.kAhead || 1, kS = o.kAstern || 3, kMin = Math.min(kA, kS) * (o.w || 1), cuspC = HV.cusp * L, hg = ((Math.round((goal.psi - bp.hd) / dphi) % NB) + NB) % NB;
  const X = [bp.x], Z = [bp.z], Hh = [0], G = [0], GL = [0], par = [-1], MC = [-1], MD = [-1], best = new Map(), key = (x, z, h) => Math.round((x - bp.x) / g) + ',' + Math.round((z - bp.z) / g) + ',' + h;
  const hf = [], hi = [], put = (f, k) => { let i = hf.length; hf.push(f); hi.push(k); while (i > 0){ const q = (i - 1) >> 1; if (hf[q] <= f) break; hf[i] = hf[q]; hi[i] = hi[q]; i = q; } hf[i] = f; hi[i] = k; };
  const take = () => { const k = hi[0], lf = hf.pop(), lk = hi.pop(), m = hf.length; if (m){ let i = 0; for (;;){ let q = 2 * i + 1; if (q >= m) break; if (q + 1 < m && hf[q + 1] < hf[q]) q++; if (hf[q] >= lf) break; hf[i] = hf[q]; hi[i] = hi[q]; i = q; } hf[i] = lf; hi[i] = lk; } return k; };
  const hh = (x, z) => Math.max(0, Math.hypot(goal.x - x, goal.z - z) - tol) * kMin;
  best.set(key(bp.x, bp.z, 0), 0); put(hh(bp.x, bp.z), 0); let n = 0, found = -1, out = false;
  const add = (k, x, z, h, cost, len, mc, md, clear) => { if (Math.hypot(x - bp.x, z - bp.z) > reach){ out = true; return; } const kk = key(x, z, h), ng = G[k] + cost + (MD[k] !== -1 && MD[k] !== md ? cuspC : 0), b = best.get(kk); if (b !== undefined && b <= ng + 1e-9) return;
    // Only test a move that can improve the queue. A rejected or blocked
    // move must not set best: another approach to this pose may be clear.
    if (!clear()) return;
    best.set(kk, ng); const i = X.length; X.push(x); Z.push(z); Hh.push(h); G.push(ng); GL.push(GL[k] + len); par.push(k); MC.push(mc); MD.push(md); put(ng + hh(x, z), i); };
  while (hf.length){ const k = take(), x = X[k], z = Z[k], h = Hh[k]; if (G[k] > best.get(key(x, z, h)) + 1e-9) continue;
    if (h === hg && Math.hypot(goal.x - x, goal.z - z) <= tol){ found = k; break; }
    if (++n > maxN) break; if (!(n & 31)) yield;
    const psi = bp.hd + h * dphi, sn = Math.sin(psi), cs = Math.cos(psi);
    for (const dir of [1, -1]){ const md = dir > 0 ? 0 : 1, kc = dir > 0 ? kA : kS;
      { const nx = x + dir * step * sn, nz = z - dir * step * cs; add(k, nx, nz, h, step * kc, step, 3 * md, md,
          () => free(nx, nz, psi) && free((x + nx) / 2, (z + nz) / 2, psi)); }   // (and half way: a corner she slides past between the two)
      for (const sg of [1, -1]){ const h2 = (h + sg + NB) % NB, p2 = bp.hd + h2 * dphi, cx = x + dir * tt * sn, cz = z - dir * tt * cs, ex = cx + dir * tt * Math.sin(p2), ez = cz - dir * tt * Math.cos(p2);
        add(k, ex, ez, h2, arc * kc * 1.15, arc, 3 * md + (sg > 0 ? 1 : 2), md,
          () => free(((x + ex) / 2 + cx) / 2, ((z + ez) / 2 + cz) / 2, psi + sg * dphi / 2) && free(ex, ez, p2)); } }
    if (Math.hypot(x - bp.x, z - bp.z) <= near) for (const sd of [1, -1]){ const nx = x + sd * sl * cs, nz = z + sd * sl * sn; add(k, nx, nz, h, sl * HV.kSide, sl, sd > 0 ? 6 : 7, sd > 0 ? 3 : 2, () => free(nx, nz, psi)); } }
  // (hvIn: how far off (m) she could be met at all, where every place she can come to was looked at and none was past the reach asked for, so another goal farther off has none either)
  // (why there is none, for the plan's own account and the bench: her berth itself is shut to her, the place on the way is, the
  // search came to its cap, or there is no way between them within reach)
  if (found < 0){ let w = 'stengt'; try { w = !free(bp.x, bp.z, bp.hd) ? 'plassen' : !free(goal.x, goal.z, goal.psi) ? 'målet' : n > maxN ? 'taket' : 'stengt'; } catch (e){} PLAN.hvWhy = w + ':' + n; PLAN.hvIn = 0; if (!out && n <= maxN) for (let i = 0; i < X.length; i++) PLAN.hvIn = Math.max(PLAN.hvIn, Math.hypot(X[i] - bp.x, Z[i] - bp.z) + tol); return null; }
  const mv = []; for (let k = found; k > 0; k = par[k]) mv.push(MC[k]); return Object.assign(planHavnPts(bp, L, B, mv.reverse()), {n}); }
// The moves the search makes, for a hull L long and B broad: how far she goes straight (step), the turn's radius, its corner (tt) and its length, the cells' size and how far she is warped
function planHavnMoves(L, B){ const HV = PLAN.havn, dphi = Math.PI / 8, r = Math.max(HV.rMin, HV.r * L), chord = 2 * r * Math.sin(dphi / 2), step = Math.max(2.5, Math.min(8, 0.3 * L));
  return {dphi, r, tt:r * Math.tan(dphi / 2), arc:r * dphi, step, g:Math.max(0.75, Math.min(2, 0.5 * Math.min(step, chord))), sl:Math.max(1.5, Math.min(4, B / 2))}; }
// A manoeuvre from its moves alone, from her berth bp ({x, z (m), hd}): 0 ahead, 1 and 2 ahead and turning to starboard and to port, 3 to 5 the same astern, 6 and 7 warped
// to starboard and to port. So one found once is laid again without being searched (the ready ways' own, 17e-hovedled.js): {pts, len, psi (the heading it ends with), mv}
function planHavnPts(bp, L, B, mv){ const HV = PLAN.havn, {dphi, r, tt, arc, step, sl} = planHavnMoves(L, B), vAt = (x, z) => Math.hypot(x - bp.x, z - bp.z) < 1.5 * L ? HV.v0 : HV.v1, pts = [[bp.x, bp.z, 0, 0, 0, 0]]; let x = bp.x, z = bp.z, h = 0, cm = -1, len = 0;
  for (const c of mv){ const md = c > 5 ? 9 - c : c > 2 ? 1 : 0, dir = md ? -1 : 1, psi = bp.hd + h * dphi, sn = Math.sin(psi), cs = Math.cos(psi); if (cm !== -1 && md !== cm) pts.push([x, z, 0, vAt(x, z), 0, cm]); cm = md;
    if (c > 5){ const sd = c === 6 ? 1 : -1; x += sd * sl * cs; z += sd * sl * sn; len += sl; continue; }
    if (c % 3 === 0){ x += dir * step * sn; z -= dir * step * cs; len += step; continue; }
    h = (h + (c % 3 === 1 ? 1 : 15)) % 16; const p2 = bp.hd + h * dphi, cx = x + dir * tt * sn, cz = z - dir * tt * cs; pts.push([cx, cz, r, vAt(cx, cz), 0, md | 4]); x = cx + dir * tt * Math.sin(p2); z = cz - dir * tt * Math.cos(p2); len += arc; }
  pts.push([x, z, 0, vAt(x, z), 0, cm === -1 ? 0 : cm]); return {pts, len, psi:bp.hd + h * dphi, mv}; }
function planHavn(bp, goal, L, B, free, o){ const g = planHavnG(bp, goal, L, B, free, o); let r; while (!(r = g.next()).done); return r.value; }   // (all at once: the unit tests)
// the same way sailed backwards (the way in to the berth from the way out of it): the points turned round, each leg's ahead and
// astern changed, and its sideways the other side (her heading is as it was; the way she goes is turned round)
function planHavnRev(P){ const n = P.length, sw = m => m ^ 1, out = []; for (let k = 0; k < n; k++){ const a = P[n - 1 - k], l = k > 0 ? P[n - k] : null; out.push([a[0], a[1], a[2] || 0, l ? l[3] || 0 : 0, 0, (l ? sw((l[5] || 0) & 3) : 0) | ((a[5] || 0) & 4)]); } return out; }
// A bane into a plan (the bench, and the flag): the plan's points i0 .. i1 - 1 (the way to the stop at i1 - 1, which is kept as it is:
// the harbour she docks in, the fishing there) replaced by the bane's own, and the leg written in pl.b2 (17b-bane.js baneLeg).
// A plan's legs are put in from the last to the first, so the places of those before stand
function planInto(pl, R, i0, i1){ const last = pl.wps[i1 - 1], n = R.pts.length, B = R.bane;
  const pts = R.pts.map((q, i) => i === n - 1 ? Object.assign({}, last, {x:q.x, y:q.y}) : {x:q.x, y:q.y, port:null, fish:0, leia:true, bane:true});
  // (pl.unsafe is kept beside the points, as everything else that puts points into a plan keeps it: the control 28.11.2026, a later way without a bane read another leg's mark)
  if (pl.unsafe){ const u = pl.unsafe[i1 - 1]; pl.unsafe.splice(i0, i1 - i0, ...pts.map((q, i) => i === n - 1 ? !!u && !R.bane : false)); }
  pl.wps.splice(i0, i1 - i0, ...pts); const Y = pl.b2 || (pl.b2 = {legs:[], at:-1, s:0}); for (const g of Y.legs) if (g.i0 >= i1) g.i0 += n - (i1 - i0); if (pl.sok >= i1) pl.sok += n - (i1 - i0);   // (sok: where the plan's search for the fish begins, 06h-plan2-engine.js)
  Y.legs.push({i0, n, q:B.Q.map(q => [+q[0].toFixed(2), +q[1].toFixed(2), +(q[2] || 0).toFixed(2), +(q[3] || 0).toFixed(2), +(q[4] || 0).toFixed(2), q[5] || 0]), kn:+(B.o.vmax / KN_MS).toFixed(2), end:B.o.end !== false, type:B.o.type}); const g = Y.legs[Y.legs.length - 1]; if (B.net) g.net = B.net;
  // (pin: where the harbour stood when the bane was found, 17b-bane.js baneBerth)
  if (last.port) try { const p = portById(last.port).p; g.pin = [+p.x.toFixed(4), +p.y.toFixed(4)]; } catch (e){} Y.len = pl.wps.length; return pl; }
// Stops ahead struck out of a plan under way (the day cut short, 06h-plan2-engine.js plan2MeIn, plan2Cut): keep(w) gives a point ahead of her as it is to stand, null, or the points in its place. With the new
// Autonav on she gets a new way from where she is (17d-styr.js styrAsk). Taken out under way nothing is searched, and the ways she has are sailed to their end: a stop that ends one
// of them stays as a point to go by, and the ways after it follow the points they belong to (Codex on #1245, 02.01.2027: she lost them all, and the berths round her were asked of a point that was gone)
function planStrike(pl, keep){ const W = pl.wps, u = pl.unsafe, Y = pl.b2, hold = !planOn() && !!Y && Y.len === W.length, end = new Set(hold ? Y.legs.map(g => g.i0 + g.n - 1) : []), at = [], out = [], un = [];
  W.forEach((w, i) => { let q = i < pl.idx ? w : keep(w); if (!q && end.has(i)) q = {x:w.x, y:w.y, port:null, fish:0, leia:true}; at[i] = q ? out.length : -1; for (const z of q ? [].concat(q) : []){ out.push(z); un.push(!!(u && u[i])); } });
  pl.wps = out; if (u) pl.unsafe = un;
  if (hold){ Y.legs = Y.legs.filter(g => at[g.i0] >= 0 && at[g.i0 + g.n - 1] - at[g.i0] === g.n - 1); for (const g of Y.legs) g.i0 = at[g.i0]; Y.len = out.length; } }
// The lock (Jonas 22.12.2026: «vi må passe på at det ikke slippes ut til spillerne før autonav 2.0 er helt ferdig og trygt»;
// docs/planer/autonav-2-0.md, valg 13): the new Autonav can be tried in the test edition (the channel build.mjs writes in the page) and
// in a build opened on one's own machine. Every other page is the players' and is shut whatever its address says, also when the
// edition is not known. Opened only with Jonas' yes (steg 146); tests/unit/autonavlaas.test.mjs holds it.
function planEdition(host, ch){ return ch === 'test' || host === '127.0.0.1' || host === 'localhost'; }
function planChannel(){ const m = document.querySelector('meta[name=dsb-channel]'); return m ? m.content : ''; }
// whether the new Autonav is the one that sails: #autonav2 in the address, where the lock is open (and what the bench sets)
function planOn(){ if (PLAN.on == null){ PLAN.on = false; try { PLAN.on = /[#&,]autonav2\b/.test(location.hash) && planEdition(location.hostname, planChannel()); } catch (e){} planShareStart(); } return PLAN.on || ANDEL.on; }
// ---- the players' share (valg 7, steg 146: 0, 10, 50, then 100 %) ----
// The lock above is the address's, and stays shut to the players. They are let in by the share alone: a number the database has (autonav_share,
// supabase/migrations/20270102150000_autonav_andel.sql), 0 until Jonas sets another in /admin, so it is changed with no new build. Every browser has a
// place from 0 to 99, and has the new Autonav where its place is under the share, so one that is in at 10 % is in at 50 % as well. A signed-in player's
// place is the account's, worked out by the server: the same on the phone and the tablet, and the one /admin counts the two groups by. One who has no account (the cloud down) asks nothing; an answer with no place in it: she draws one, once.
// What was last told (ui/10p-install.js UPDATE asks at the start and every half hour) is kept in a key of its own, outside the save: {b: the place, p: the share}. Nothing there, or nothing that can be read: the old Autonav.
//   in    from the next time the game is opened (the chart's own depths have to be there from the start, 01b-mapdata.js sjoOpenHere)
//   out   at once, for the ways found from then on, as soon as no way is being searched and none lies drawn in the chart plotter (planShareSet): the way
//         back from a fault. A trip already begun is sailed to its end along the way that was checked for it (17b-bane.js), whatever the share is
const ANDEL = {key:'dsb_autonav', on:false, out:false, steps:[0, 10, 50, 100]};
function planShare(o){ const ok = o && Number.isInteger(o.b) && o.b >= 0 && o.b < 100 && ANDEL.steps.includes(o.p); return !!ok && o.b < o.p; }
function planShareRead(){ try { return JSON.parse(localStorage.getItem(ANDEL.key) || 'null'); } catch (e){ return null; } }
// once, when the page first asks which one sails (the map's start, 01b-mapdata.js)
function planShareStart(){ ANDEL.out = false; ANDEL.on = planShare(planShareRead()); return ANDEL.on; }
// what the server said: {p, b}. An answer that is not one is no answer, and what was told before stands
function planShareTold(r){ if (!r || !ANDEL.steps.includes(r.p)) return false; const had = planShareRead(), drawn = had && Number.isInteger(had.b) && had.b >= 0 && had.b < 100 ? had.b : Math.floor(Math.random() * 100);
  const o = {b:Number.isInteger(r.b) && r.b >= 0 && r.b < 100 ? r.b : drawn, p:r.p}; try { localStorage.setItem(ANDEL.key, JSON.stringify(o)); } catch (e){ try { localStorage.removeItem(ANDEL.key); } catch (e2){} }   // (a full storage: what was told before is not left to stand against this)
  ANDEL.out = ANDEL.on && !planShare(o); planShareSet(); return true; }
// out, when nothing of the new one's is half done; looked at again every five seconds until then
function planShareSet(){ if (!ANDEL.out) return; const busy = STYR_PENDING.size > 0 || typeof LEIA_BUSY !== 'undefined' && LEIA_BUSY || (S && S.draft || []).some(w => w.bane); if (!busy){ ANDEL.on = false; ANDEL.out = false; } else setTimeout(planShareSet, 5000); }
// What the new one changes on the coast itself: none of the game's own boats lies in a berth of hers or the way in to it (07-harbours.js berthKeep), and no ferry lies over in the only way in
// to a place (05b-ferje.js ferjeAway). Taken out under way, that must not come back into the way she was given: at Lurøy the ferry would have lain in it for hours (Codex on #1245, 02.01.2027).
// So it stands for as long as the page does (the chart's depths and the berths are the new one's until the next start, SJO.on), and after that while a boat of yours is on a way found by it
function planCoast(){ return planOn() || SJO.on || planTrips().length > 0; }
// the ways found by it that boats of yours are on or have before them: [{pl, g}]. Only while the plan's points are the ones the ways were put in with (17b-bane.js baneLeg asks the same)
function planTrips(){ const out = []; if (!S) return out; for (const pl of S.fleet && S.fleet.length ? S.fleet.map(v => vget(v, 'plan')) : [S.plan])
    if (pl && pl.b2 && pl.b2.legs && pl.wps && pl.b2.len === pl.wps.length) for (const g of pl.b2.legs) if (pl.idx < g.i0 + g.n) out.push({pl, g});
  return out; }
