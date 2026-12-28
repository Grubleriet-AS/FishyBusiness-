// The fairway net measured on the map for every size of boat (Autonav 2.0 F4, steg 144), the page's half of led.py. Everything here is
// asked of the planner's own map (src/js/core/17-farbar.js: the field, and the geometry for the last word), so what a leg is said to
// be is what the planner itself would find there.
// LED.D: the depths (m at chart datum, her draught, the keel's half metre and the squat) a leg's width is kept for.
// A measure is {w:[one per depth: metres from the leg's line to the nearest thing nobody can pass or water shallower than that depth,
// LED.R at most], d (m: the least water on the line, 12.7 at most), u (m: the lowest deck over it, the highest tide under; 99 none)}
window.LED = {near:new Set(), D:[1.2, 1.7, 2.6, 3.5, 4.5, 5.2, 6.5, 8, 9.4], R:60, piece:250, fine:30, side:2, n:{pieces:0, fine:0, unk:0, tiles:0}};
// (the field's tiles are kept here as they were built: the field calls every tile old when more of the map comes in anywhere, and each is
// built with the map round it in, so a strip's first tiles were built over and over as the map along it came)
LED.T = new Map(); LED.max = 500;
LED.tile = (cell, x, z) => { const T = FARB.F.N * cell, fx = Math.floor(x / T), fz = Math.floor(z / T), k = cell + '|' + fx + '|' + fz; if (LED.tk !== k){ LED.tk = k; LED.tt = LED.T.get(k) || null; LED.tx = fx * T; LED.tz = fz * T; } return LED.tt; };
// the tiles of a strip R m to each side of a leg
LED.need = async (ax, az, bx, bz, cell, R) => { const T = FARB.F.N * cell, L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(L / R)), seen = new Set();
  for (let i = 0; i <= n; i++){ const x = ax + (bx - ax) * i / n, z = az + (bz - az) * i / n; for (const [u, v] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]]){ const fx = Math.floor((x + u * R) / T), fz = Math.floor((z + v * R) / T), k = cell + '|' + fx + '|' + fz; if (seen.has(k)) continue; seen.add(k);
      let t = LED.T.get(k); if (t){ LED.T.delete(k); LED.T.set(k, t); continue; }
      for (let q = 0; q < 8 && !t; q++){ await farbFieldNeed(fx * T + 1, fz * T + 1, (fx + 1) * T - 1, (fz + 1) * T - 1, cell); t = farbFieldTile(cell, fx, fz); }
      if (!t) throw new Error('no tile ' + k); LED.T.set(k, t); LED.n.tiles++; } }
  for (const k of LED.T.keys()){ if (LED.T.size <= LED.max) break; if (!seen.has(k)) LED.T.delete(k); }
  LED.tk = ''; };
// one straight piece on cells of a size (the tiles are in): never more room than there is. A cell's water is the least within a cell and
// a half of its middle, so what is shallow counts as a cell nearer than it lies; the distance is the field's, less how far the line is
// from the middle it was asked at
LED.piece1 = (ax, az, bx, bz, cell) => { const K = LED.D.length, w = new Array(K).fill(LED.R), F = FARB.F, N = F.N, R = LED.R, dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1e-9, ux = dx / L, uz = dz / L; let d = 12.7, u = 99, unk = 0;
  const lo = (p, q) => Math.floor(p / cell), x0 = Math.min(ax, bx) - R, x1 = Math.max(ax, bx) + R, z0 = Math.min(az, bz) - R, z1 = Math.max(az, bz) + R, steep = Math.abs(dz) >= Math.abs(dx), hw = R * L / Math.max(1e-6, steep ? Math.abs(dz) : Math.abs(dx));
  const cellAt = (X, Z) => { const t = LED.tile(cell, X, Z), a = (X - ax) * ux + (Z - az) * uz, c = a < 0 ? 0 : a > L ? L : a, s = Math.hypot(X - ax - ux * c, Z - az - uz * c); if (s > R) return;
    if (!t || t.none){ unk++; for (let k = 0; k < K; k++) if (s < w[k]) w[k] = s; d = 0; return; }
    const k = Math.floor((Z - LED.tz) / cell) * N + Math.floor((X - LED.tx) / cell), zz = t.z[k]; let dep = zz === 255 ? 0 : zz / F.zs; if (zz === 255) unk++;
    if (dep < LED.D[K - 1] && zz !== 254) for (let j = K - 1; j >= 0 && dep < LED.D[j]; j--) if (s < w[j]) w[j] = s;
    if (s <= cell && dep < d) d = dep;
    if (s <= 14 && t.u[k] !== 255){ const uu = t.u[k] * 0.25 + (t.du ? t.du[k] / 64 : 0); if (uu < u) u = uu; } };
  if (steep) for (let j = lo(z0); j <= lo(z1); j++){ const Z = (j + 0.5) * cell, xc = ax + dx * Math.max(0, Math.min(1, (Z - az) / dz)); for (let i = lo(xc - hw); i <= lo(xc + hw); i++) cellAt((i + 0.5) * cell, Z); }
  else for (let i = lo(x0); i <= lo(x1); i++){ const X = (i + 0.5) * cell, zc = az + dz * Math.max(0, Math.min(1, (X - ax) / dx)); for (let j = lo(zc - hw); j <= lo(zc + hw); j++) cellAt(X, (j + 0.5) * cell); }
  // (what nobody can pass, along the line: a distance falls at most as fast as she goes)
  let ws = R; for (let s = 0; ; ){ const X = ax + ux * s, Z = az + uz * s, i0 = Math.floor(X / cell - 0.5), j0 = Math.floor(Z / cell - 0.5); let b = 0;
    for (let q = 0; q < 4; q++){ const cx = (i0 + (q & 1) + 0.5) * cell, cz = (j0 + (q >> 1) + 0.5) * cell, t = LED.tile(cell, cx, cz); if (!t || t.none) continue; const v = t.d[Math.floor((cz - LED.tz) / cell) * N + Math.floor((cx - LED.tx) / cell)] * F.q - Math.hypot(cx - X, cz - Z); if (v > b) b = v; }
    const st = Math.max(1, b * 0.1); if (b - (s < L ? st / 2 : 0) < ws) ws = Math.max(0, b - (s < L ? st / 2 : 0)); if (s >= L) break; s = Math.min(L, s + st); }
  // (capped at 60 the field says 57 in the middle of open water, the line being off the cells' middles: that is all the room there is)
  if (ws < F.cap - cell * 1.6) for (let k = 0; k < K; k++) if (ws < w[k]) w[k] = ws;
  if (unk) LED.n.unk++; return {w, d, u, unk}; };
// a leg in pieces of LED.piece m, each on cells of 4 m, and of 2 m where it is narrow
LED.pieces = async (ax, az, bx, bz) => { const L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(L / LED.piece)), out = [], P = i => [ax + (bx - ax) * i / n, az + (bz - az) * i / n];
  for (let g = 0; g < n; g += 16){ const m = Math.min(n, g + 16), a = P(g), b = P(m); await LED.need(a[0], a[1], b[0], b[1], 4, LED.R + 8);
    for (let i = g; i < m; i++){ const p = P(i), q = P(i + 1); LED.n.pieces++; let r = LED.piece1(p[0], p[1], q[0], q[1], 4);
      if (Math.min(...r.w) < LED.fine){ LED.n.fine++; await LED.need(p[0], p[1], q[0], q[1], 2, LED.R + 6); const f = LED.piece1(p[0], p[1], q[0], q[1], 2); r = {w:f.w.map((v, k) => Math.max(v, r.w[k])), d:Math.max(f.d, r.d), u:f.u === 99 ? r.u : f.u, unk:f.unk}; }
      out.push([r.w.map(v => Math.floor(v)), +r.d.toFixed(1), +r.u.toFixed(2)]); } }
  return out; };
// ---- the quays far from the net (led.py quays) ----
// How far it is by water, over the chart's cells as the game goes by them (17e-hovedled.js reach), from the place `id` to each of the net's places
// Q ([[x, z] ...]): {c:[[number, m] ...], s:[x, z] (open water by the quay, where the ways of its own begin: the nearest from half a kilometre out,
// deep and wide for the biggest where there is such), t:[the boats the place takes, the longest first]}
LED.quay = async (id, Q) => { const P = PORTS.find(p => p.id === id), x = P.p.x * 1000, z = P.p.y * 1000, out = {c:[], s:null, t:[]};
  // (as the game does, 10 and 25 km round it, and then 50 km: from the outer side of Sørøya there is no fairway nearer)
  for (const g of [...HLED.grow, 0]){ const o = g ? 0 : 46000, M = g ? planCoarseM(x, z, x, z, g) : 50000; for (let v = z - M; v < z + M + 6000; v += 6000) for (let u = x - M; u < x + M + 6000; u += 6000) await mapNeed({x:Math.min(u, x + M) / 1000, y:Math.min(v, z + M) / 1000}, 4.5);
    await farbBlocks(x - M, z - M, x + M, z + M); const co = farbRun(planCoarseG(x - o, z - o, x + o, z + o, g)); if (!co) continue;
    for (const m of HLED.pond){ const F = farbRun(hledFieldG(co, x, z, m)); out.c = []; Q.forEach((q, i) => { const d = F.at(q[0], q[1]); if (d < Infinity) out.c.push([i, Math.round(d * 0.96)]); }); if (!out.c.length) continue;
      const S = []; for (let k = 0; k < F.D.length; k++) if (F.D[k] >= 500 && F.D[k] <= 3000) S.push([F.D[k], (k % co.W + 0.5) * co.c + co.x0, (Math.floor(k / co.W) + 0.5) * co.c + co.z0]); S.sort((a, b) => a[0] - b[0]);
      const free = (X, Z, r) => { for (let a = 0; a < 16; a++) for (const f of [0.5, 1]) if (isLand({x:(X + Math.cos(a * Math.PI / 8) * r * f) / 1000, y:(Z + Math.sin(a * Math.PI / 8) * r * f) / 1000})) return false; return true; };
      for (const [dp, r] of [[14, 200], [8, 120], [5, 80], [3, 50]]){ const s = S.find(s => { const p = {x:s[1] / 1000, y:s[2] / 1000}; try { return !isLand(p) && depthAt(p) >= dp && free(s[1], s[2], r); } catch (e){ return false; } }); if (s){ out.s = [Math.round(s[1]), Math.round(s[2])]; break; } }
      out.t = Object.keys(VESSELS).filter(k => { try { return !placeWhy(P, k); } catch (e){ return false; } }).sort((a, b) => VESSELS[b].len - VESSELS[a].len); return out; } }
  return out; };
// ---- the check (led.py sveip) ----
// The baked net as the game sails it, turn by turn: for each of the boats, every turn she may make between leg i and a leg of a higher
// number, where either has less than `near` m of room for her, her whole hull swept on the geometry at the lowest water of a
// fortnight's tides, from the middle of the one leg to the middle of the other. The way is laid by the game's own hledPts, with the
// legs she may come from before them and go to after them as far as her hull reaches (every way there is, SW.most at most), since on
// short legs her ends lie over the next ones. No vessel is looked at. Gives what she touches: [[type, i, j, what, x, z] ...]
LED.low = new Map(); LED.SW = {most:24};
LED.lowAt = (x, z) => { const k = Math.floor(x / 40000) + ',' + Math.floor(z / 40000); let v = LED.low.get(k); if (v == null) LED.low.set(k, v = planLowWater(S.t / 60, 360, x, z).Hmin); return v; };
// a boat on the net: what she asks of it, the legs open to her, and how her hull is swept
LED.boat = (N, type) => { if (!LED.B) LED.B = {}; let b = LED.B[type]; if (b) return b; const bb = baneBoat(type), P = dynCal(type).P, sq = dynSquat(P, bb.vmax, false), boat = planBoat(type, N.X[0], N.Y[0]), q = hledNeeds(N.D, boat, sq, FARB.side, bb.R, Math.max(1.5, bb.vmax / BANE.vSlow));
  q.t = hledTurns(N, q, boat, sq); const opt = planSweepOpt(boat, FARB.side, sq, P, null); opt.boats = false; return LED.B[type] = {type, boat, q, sq, opt, open:hledOpen(N, q, (x, z) => planBoat(type, x, z).air + FARB.airOver), o:Object.assign({}, bb, {end:false}), half:boat.L / 2 + 15}; };
// the turns from leg i, sailed d, to the next: [[j, d, radians] ...]
LED.next = (N, b, i, d, all) => { const {q, open} = b, h = d ? N.A[i] : N.B[i], t = d ? N.B[i] : N.A[i], out = [], ux = (N.X[h] - N.X[t]) / N.len[i], uz = (N.Y[h] - N.Y[t]) / N.len[i];
  for (let a = N.off[h]; a < N.off[h + 1]; a++){ const j = N.adj[a]; if (j === i || !open[j]) continue; const d2 = N.A[j] === h ? 0 : 1, h2 = d2 ? N.A[j] : N.B[j];
    const f = Math.acos(Math.max(-1, Math.min(1, (ux * (N.X[h2] - N.X[h]) + uz * (N.Y[h2] - N.Y[h])) / N.len[j]))); if (all || hledTurnAt(N, q, open, i, j, f, Math.min(N.len[i], N.len[j]) / 2)) out.push([j, d2, f]); }
  return out; };
// every way on from the end of leg i, sailed d, that is `need` m long or stops where the net does: [[[j, d] ...] ...]
LED.on = (N, b, i, d, need, most) => { const out = []; const go = (i, d, left, way) => { if (out.length >= most) return; const nx = left > 0 && way.length < 12 ? LED.next(N, b, i, d).filter(([j]) => !way.some(w => w[0] === j)) : []; if (!nx.length){ out.push(way); return; } for (const [j, d2] of nx) go(j, d2, left - N.len[j], way.concat([[j, d2]])); }; go(i, d, need, []); return out; };
// one turn, from the middle of leg i to the middle of leg j, on every way she may come to it and go from it: {n (sweeps), t (the first touch)}
LED.turn = async (N, b, i, d, j, d2) => { const {q, open, o, half} = b, p = k => [N.X[k], N.Y[k]], [ax, az] = p(N.A[i]), boat = planBoat(b.type, ax, az), H = LED.lowAt(ax, az), opt = Object.assign({}, b.opt); let n = 0, m = 0;
  // (the way before i is the way on from it turned round)
  const bk = LED.on(N, b, i, 1 - d, half - N.len[i] / 2, 6).map(W => W.map(([k, e]) => [k, 1 - e]).reverse()), fw = LED.on(N, b, j, d2, half - N.len[j] / 2, 6);
  for (const X of bk) for (const Y of fw){ if (X.some(a => Y.some(b => a[0] === b[0]) || a[0] === j) || Y.some(b => b[0] === i)) continue; if (++m > LED.SW.most) return {n};
    const legs = X.concat([[i, d], [j, d2]], Y), f = legs[0], g = legs[legs.length - 1], s = p(f[1] ? N.B[f[0]] : N.A[f[0]]), e = p(g[1] ? N.A[g[0]] : N.B[g[0]]), Q = hledPts(N, q, open, {s:{x:s[0], z:s[1]}, g:{x:e[0], z:e[1]}, legs}).map(v => [v[0], v[1], v[2], v[3], 0, 0]);
    for (const v of Q) await farbNeed([{x:v[0] / 1000, y:v[1] / 1000}], 1.7); for (let k = 1; k < Q.length; k++) if (Math.hypot(Q[k][0] - Q[k - 1][0], Q[k][1] - Q[k - 1][1]) > 2000) await farbNeed([{x:Q[k - 1][0] / 1000, y:Q[k - 1][1] / 1000}, {x:Q[k][0] / 1000, y:Q[k][1] / 1000}], 1.7);
    const B = baneBuild(Q, o), l0 = X.reduce((a, b) => a + N.len[b[0]], 0) + N.len[i] / 2, l1 = Y.reduce((a, b) => a + N.len[b[0]], 0) + N.len[j] / 2;
    opt.part = [[Math.max(half, Math.min(l0, B.len - half)) - 15, Math.min(B.len - half, Math.max(half, B.len - l1)) + 15]]; if (opt.part[0][1] <= opt.part[0][0]) continue; n++;
    const t = await farbRunA(baneFriG(B, boat, H, opt)); if (t) return {n, t}; }
  return {n}; };
LED.sweep = async (i, types, near = 45) => { const N = await hledGet(), out = []; let n = 0; fixBoats = () => [];
  for (const type of types){ const b = LED.boat(N, type), {q, open} = b; if (!open[i]) continue; const w = hledW(N, q, i, open[i]);
    go: for (const d of [0, 1]) for (const [j, d2] of LED.next(N, b, i, d)){ if (j < i || Math.min(w, hledW(N, q, j, open[j])) >= near) continue;
      const r = await LED.turn(N, b, i, d, j, d2), t = r.t; n += r.n; if (t){ out.push([type, i, j, t.what, Math.round(t.x), Math.round(t.z), t.keel == null ? null : +t.keel.toFixed(2)]); break go; } } }
  return {n, hit:out}; };
// ---- the turns the widths shut (led.py bygg) ----
// Between two legs open to her, at most LED.SW.f radians, where hledTurn says no: the most of her own radius, halved up to four times, that her whole
// hull goes round free with (how many halvings). The turns next to it are taken as she would sail them had she them: those that are shut too, if no
// sharper than LED.SW.on, at the radius their legs have room for. Gives [[type, i, j, halvings] ...]
LED.SW.f = 1.5; LED.SW.on = 0.9;
LED.shut = (N, b, i) => { const out = [], {q, open} = b; if (open[i]) for (const d of [0, 1]) for (const [j, d2, f] of LED.next(N, b, i, d, true)) if (j > i && f <= LED.SW.f && !hledTurn(q, f, Math.min(hledW(N, q, i, open[i]), hledW(N, q, j, open[j])), Math.min(N.len[i], N.len[j]) / 2)) out.push([j, d, d2, f]); return out; };
LED.turns = async (i, types) => { const N = await hledGet(), out = []; let n = 0; fixBoats = () => [];
  for (const type of types){ const b = LED.boat(N, type), {q, open, boat} = b;
    for (const [j, d, d2, f] of LED.shut(N, b, i)){ const l = Math.min(N.len[i], N.len[j]) / 2 / Math.tan(f / 2), key = hledKey(N, i, j); if (l < q.rMin) continue;
      for (let k = 0; k <= 4 && q.R / (1 << k) >= q.rMin - 1e-9; k++){ const R = q.R / (1 << k); if (R > 2 * l) continue;   // (the legs have room for less: the next is the same arc)
        const was = q.t; q.t = {get:x => x === key ? R : LED.near.has(x) ? q.R : 0}; LED.near = new Set();
        for (const [a, e] of [[i, 1 - d], [j, d2]]){ let c = a, ce = e, s = 0; while (s < b.half){ const nx = LED.next(N, b, c, ce, true).filter(v => v[2] < LED.SW.on).sort((u, v) => u[2] - v[2])[0]; if (!nx) break; LED.near.add(hledKey(N, c, nx[0])); [c, ce] = nx; s += N.len[c]; } }
        let r; try { r = await LED.turn(N, b, i, d, j, d2); } finally { q.t = was; } n += r.n; if (!r.t && r.n){ out.push([type, i, j, k]); break; } } } }
  return {n, t:out}; };
