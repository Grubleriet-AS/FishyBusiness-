// The ready ways out of the harbours (Autonav 2.0, steg 142, the waiting time), worked out in the page by havn.py. From a place's berth, for a boat of a
// type, to where the fairway net's ways part: the planner's own search and check (17c-plan.js planBane) with the water at chart datum, with the manoeuvre
// off the quay, and at the joint her whole hull swept round the turn on to the leg, each way. 17e-hovedled.js hledReady uses them.
//
// Where on the net: every place on the legs open to her within `reach` m of the berth by the chart's cells (m, straight and diagonal steps) might do. The fewest are
// taken that give every place of the net round there a way hardly longer than the best (LED.HV.t times and LED.HV.m m): a short trip leaves the
// harbour's mouth one way and a long one another, and both want the net from where it is natural. What the chart takes for a way and the planner does
// not, or finds longer, is counted as what it is, and the choice made again.
LED.HV = {reach:4000, wide:12000, t:1.01, m:80, step:200, most:12, on:8000};
LED.pull = (h, f, s) => { let i = h.length; h.push([f, s]); while (i > 0){ const p = (i - 1) >> 1; if (h[p][0] <= f) break; h[i] = h[p]; i = p; } h[i] = [f, s]; };
LED.pop = h => { const r = h[0], l = h.pop(), n = h.length; if (n){ let i = 0; for (;;){ let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && h[c + 1][0] < h[c][0]) c++; if (h[c][0] >= l[0]) break; h[i] = h[c]; i = c; } h[i] = l; } return r; };
// how far (m, a slow leg counts as the net's search counts it) every place of the net is from a place on leg i, k of the way from its A: {place: m}, within lim
LED.from = (N, b, i, k, lim) => { const {open, q} = b, cost = j => N.len[j] * (open[j] === 2 ? q.slow : 1), D = new Map(), h = [], c = cost(i); LED.pull(h, c * k, N.A[i]); LED.pull(h, c * (1 - k), N.B[i]);
  while (h.length){ const [f, p] = LED.pop(h); if (D.has(p)) continue; D.set(p, f); for (let a = N.off[p]; a < N.off[p + 1]; a++){ const j = N.adj[a]; if (!open[j]) continue; const o = N.A[j] === p ? N.B[j] : N.A[j], e = f + cost(j); if (e <= lim && !D.has(o)) LED.pull(h, e, o); } } return D; };
// (the water at chart datum the whole time: a way laid at the least of the next fortnight held by 2 cm less water than it needs on the lowest day of the year)
tideH = (H, p) => -tideZC(p);
// (a place's own berth, and id~naust the boathouse's)
LED.berth = (id, type) => { const [p, k] = id.split('~'); return planEnd(p, type, k || 'main'); };
// the circles the coast's own boats swing on at their mooring buoys round a place (05-vessels.js moorHarbour: the same every day, whether the boat is home or not), as fixBoats has them: a way through one was
// searched anew on every trip (7 of the first 81 places, 29.12.2026). Boats at the quays none of them went through; what else lies there is the day's own, and is swept for then
LED.buoys = async p => { const X = p.x * 1000, Z = p.y * 1000, Q = [], R = 6000, C = new Map(); for (const t of vecTilesIn(X - R, Z - R, X + R, Z + R)) for (const h of t.npc || []) if (dist(h, p) < R / 1000){ await mapNeed(h, 1); for (const b of h.boats){ b.h = h; coastMoor(b); const m = b.moored && b.moored.buoy; if (m) Q.push({t:0, x:m.x * 1000, z:m.y * 1000, r:b.L + MOOR.PEN, k:'båt', boat:true}); } }
  const f = Q.length ? (x, z) => { const i = Math.floor(x / 1000), j = Math.floor(z / 1000), k = i * 65536 + j; let l = C.get(k); if (!l) C.set(k, l = Q.filter(o => Math.hypot(o.x - (i + 0.5) * 1000, o.z - (j + 0.5) * 1000) < 1500)); return l; } : () => []; f.any = Q.length; return f; };
LED.leads = async (id, type, bare) => { fixBoats = () => []; const N = await hledGet(), b = LED.boat(N, type), {q, open} = b, bb = baneBoat(type), HV = LED.HV, L = b.boat.L; const P0 = PORTS.find(p => p.id === id.split('~')[0]); await mapNeed(P0.p, 3); await farbNeed([P0.p], 1.7);
  const e = LED.berth(id, type); if (!e || e.hd == null) return {why:'ingen kaiplass'}; if (!bare) fixBoats = await LED.buoys(P0.p); const X = e.x * 1000, Z = e.y * 1000, H = LED.lowAt(X, Z), boat = planBoat(type, X, Z), M = planCoarseM(X, Z, X, Z, 1); let n = 0;
  for (let v = Z - M; v < Z + M + 6000; v += 6000) for (let u = X - M; u < X + M + 6000; u += 6000) await mapNeed({x:Math.min(u, X + M) / 1000, y:Math.min(v, Z + M) / 1000}, 4.5); await farbBlocks(X - M, Z - M, X + M, Z + M);
  const co = await farbRunA(planCoarseG(X, Z, X, Z, 1)); if (!co) return {why:'ingen dybde'}; let S = [], F = null; const near = Math.max(120, 6 * L);
  for (const pond of HLED.pond){ F = await farbRunA(hledFieldG(co, X, Z, pond)); for (const reach of [HV.reach, HV.wide]){ if (S.length) break;
    for (let i = 0; i < N.m; i++){ if (!open[i]) continue; const ax = N.X[N.A[i]], az = N.Y[N.A[i]], bx = N.X[N.B[i]], bz = N.Y[N.B[i]]; if (farbSegD(X, Z, ax, az, bx, bz) > reach) continue; const m = Math.max(2, Math.ceil(N.len[i] / HV.step));
      for (let k = 1; k < m; k++){ const x = ax + (bx - ax) * k / m, z = az + (bz - az) * k / m, c = F.at(x, z) * 0.96; if (c <= reach && Math.hypot(x - X, z - Z) >= near) S.push({i, k:k / m, x, z, c, c0:c}); } } } if (S.length) break; }
  if (!S.length) return {why:'ikke noe nett', n:0};
  // (at most 240 to choose among: the nearest of every hundred metres' square first)
  if (S.length > 240){ const g = new Map(); for (const s of S){ const k = Math.floor(s.x / 300) + ',' + Math.floor(s.z / 300), o = g.get(k); if (!o || s.c < o.c) g.set(k, s); } S = [...g.values()]; if (S.length > 240) S = S.filter((s, i) => i % Math.ceil(S.length / 240) === 0); }
  const lim = Math.min(...S.map(s => s.c)) + HV.on; for (const s of S) s.D = LED.from(N, b, s.i, s.k, lim);
  const pick = L => { const best = new Map(); for (const s of L) if (s.c < Infinity) for (const [p, d] of s.D){ const c = s.c + d; if (c <= lim && !(best.get(p) <= c)) best.set(p, c); }
    const left = new Set(best.keys()), out = []; while (left.size){ let bs = null, bn = 0; for (const s of L){ if (!(s.c < Infinity) || out.includes(s)) continue; let k = 0; for (const p of left){ const d = s.D.get(p); if (d !== undefined && s.c + d <= best.get(p) * HV.t + HV.m) k++; } if (k > bn || k === bn && k && s.c < bs.c){ bs = s; bn = k; } }
      if (!bs || bn < Math.max(1, best.size * 0.02)) break; out.push(bs); for (const p of [...left]){ const d = bs.D.get(p); if (d !== undefined && bs.c + d <= best.get(p) * HV.t + HV.m) left.delete(p); } } return out; };
  let W = null, kk = Infinity; const why = [];
  for (;;){ W = pick(S); const s = W.find(s => !s.r); if (!s || n >= HV.most) break; n++;
    const R = await planBane({x:e.x, y:e.y}, {x:s.x / 1000, y:s.z / 1000}, type, {from:e, to:null, end:false, near:true, exact:true, hour:H, hrs:0, brief:true}); s.r = 1; const was = s.c;
    if (R.bane) await LED.havnOn(N, b, s, R, H, boat, bb); else why.push(R.cause);
    if (!R.bane || !(s.q[0] || s.q[1])){ s.c = Infinity; if (R.bane) why.push('svingen'); for (const t of S) if (!t.r && Math.hypot(t.x - s.x, t.z - s.z) < 300) t.c = t.c + 1000; continue; }
    s.c = R.bane.len; kk = Math.min(kk, s.c / s.c0); if (kk > 1) for (const t of S) if (!t.r) t.c = Math.max(t.c, t.c0 * kk);   // (no way is shorter by the chart than the one it guessed best)
    const d = s.c - was; if (d > was * 0.15 + 100) for (const t of S) if (!t.r && (Math.hypot(t.x - s.x, t.z - s.z) < 1000 || was + Math.hypot(t.x - s.x, t.z - s.z) <= t.c0 * 1.1)) t.c = Math.max(t.c, t.c0 + d); }
  W = pick(S.filter(s => s.r && s.c < Infinity)); if (!W.length && !bare && fixBoats.any) return LED.leads(id, type, true); return {n, of:S.length, why, e, H, w:W.map(s => ({i:s.i, len:Math.round(s.c), r:s.q, p:s.p}))}; };
// The way found, as it is kept: the search's own points as far as the manoeuvre goes and the checked ones after it, with their radii and speeds (p), and the
// radius she can turn on to the leg with at its end, towards the leg's B and its A (q: 0 none, 255 her own)
LED.havnOn = async (N, b, s, R, H, boat, bb) => { const w = R.way, r1 = v => Math.round(v * 4) / 4; s.p = []; for (let k = 0; k < w.P.length && w.cum[k] <= w.d0 + 1; k++) s.p.push([r1(w.P[k][0]), r1(w.P[k][1]), 0, 0]); for (const p of R.bane.Q.slice(w.n)) s.p.push([r1(p[0]), r1(p[1]), Math.round(p[2] || 0), Math.round((p[3] || 0) * 10) / 10]);
  const Q0 = R.bane.Q.map(p => p.slice()), m = Q0.length, a = Q0[m - 2], c = Q0[m - 1], l0 = Math.hypot(c[0] - a[0], c[1] - a[1]), i = s.i; s.q = [];
  for (const d of [0, 1]){ const h = d ? N.A[i] : N.B[i], dx = N.X[h] - c[0], dz = N.Y[h] - c[1], dh = Math.hypot(dx, dz), f = Math.acos(Math.max(-1, Math.min(1, ((c[0] - a[0]) * dx + (c[1] - a[1]) * dz) / (l0 * dh)))), on = Math.min(dh, 500); let ok = 0; if (f > HLED.uTurn){ s.q.push(0); continue; }
    await farbNeed([{x:c[0] / 1000, y:c[1] / 1000}, {x:(c[0] + dx * on / dh) / 1000, y:(c[1] + dz * on / dh) / 1000}], 1.7);
    for (let r = bb.R; r >= b.q.rMin - 1e-9 && !ok; r /= 2){ const e = Math.min(r, Math.min(l0, dh) / 2 / Math.max(1e-6, Math.tan(f / 2))); if (e < b.q.rMin - 1e-9) break;
      const Q = Q0.map(p => p.slice()); Q[m - 1][2] = Math.floor(e); Q.push([c[0] + dx * on / dh, c[1] + dz * on / dh, 0, b.open[i] === 2 ? BANE.vSlow : 0, 0, 0]); const B = baneBuild(Q, b.o), opt = Object.assign({}, b.opt); opt.part = [[Math.max(0, B.len - on - Math.min(l0, 300)), B.len - Math.min(b.half, on / 2)]];
      if (!await farbRunA(baneFriG(B, boat, H, opt))) ok = e >= bb.R - 1e-9 || f < 0.02 ? 255 : Math.min(254, Math.floor(e)); }
    s.q.push(ok); } };
// ---- the manoeuvres ----
// A place's boats of one class (types), each with the ways of the biggest of them that has any (those no broader, deeper or longer than she is go where she goes),
// and for every one of them the manoeuvre out of her own berth and into it, planHavnG's, as its moves. The ways of one boat that leave the berth alike share it: a gate.
// A way takes the first part of the one before it where that is as short and as free, so there are few gates. Gives [{type, w:[{i, len, r, p, g (the gate)}],
// m:[[type, gate, 0 out or 1 in, k, moves] ...], why}]
LED.fits = (a, b) => { const A = farbBoat(a), B = farbBoat(b); return A.L <= B.L + 1e-6 && A.B <= B.B + 1e-6 && A.T <= B.T + 1e-6; };
LED.try = async (id, type, H, p, inn, man) => { const e = LED.berth(id, type); if (!e || e.hd == null) return null; const w = p.map(q => q.slice()), n = w.length; w[0] = [e.x * 1000, e.y * 1000, 0, 0]; const z = {x:w[n - 1][0] / 1000, y:w[n - 1][1] / 1000}, o = {end:inn, near:true, exact:true, hour:H, hrs:0, man:man && (inn ? {a:man} : {d:man})};
  const R = inn ? await planBane(z, e, type, Object.assign(o, {to:e, seaA:true, way:w.map((_, i) => { const j = n - 1 - i; return [w[j][0], w[j][1], w[j][2], j + 1 < n ? w[j + 1][3] : 0]; })})) : await planBane(e, z, type, Object.assign(o, {from:e, way:w})); const m = R.bane && (inn ? R.havn.man.a : R.havn.man.d); return m && (!man || !R.havn.n) ? m : null; };
// (a way's length, the part of it from d0 to d1 m, and whether two are the same as far as d: within 2 m and 15 degrees)
LED.len = P => P.reduce((c, q, i) => i ? c + Math.hypot(q[0] - P[i - 1][0], q[1] - P[i - 1][1]) : 0, 0);
LED.at = (P, d) => { for (let i = 1; i < P.length; i++){ const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (d <= l || i === P.length - 1){ const u = l ? Math.min(1, d / l) : 0; return {x:P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u, z:P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u, psi:Math.atan2(P[i][0] - P[i - 1][0], -(P[i][1] - P[i - 1][1])), v:P[i][3]}; } d -= l; } };
LED.cut = (P, d0, d1) => { const o = [], r = v => Math.round(v * 4) / 4, put = d => { const q = LED.at(P, d); o.push([r(q.x), r(q.z), 0, q.v]); }; let c = 0; if (d0 > 0) put(d0); for (let i = 0; i < P.length; i++){ if (i) c += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (c >= d0 + (d0 > 0 ? 1 : 0) && c <= d1 - (d1 < Infinity ? 1 : 0)) o.push(P[i].slice()); } if (d1 < Infinity) put(d1); return o; };
LED.alike = (A, B, d) => { for (let k = 10; k <= d; k += 5){ const a = LED.at(A, k), b = LED.at(B, k); if (Math.hypot(a.x - b.x, a.z - b.z) > 2 || Math.abs(Math.atan2(Math.sin(a.psi - b.psi), Math.cos(a.psi - b.psi))) > 0.25) return false; } return true; };
LED.havn = async (id, types) => { const out = []; let todo = types.slice().sort((a, b) => farbBoat(b).T - farbBoat(a).T || farbBoat(b).B - farbBoat(a).B || farbBoat(b).L - farbBoat(a).L);
  while (todo.length){ const type = todo[0], of = todo.filter(t => LED.fits(t, type)), r = await LED.leads(id, type), G = [], m = [], L = farbBoat(type).L, Dh = Math.max(PLAN.havn.dMin, PLAN.havn.d * L); let n = r.n || 0;
    for (const s of (r.w || []).sort((a, b) => a.len - b.len)){ s.g = -1;
      for (const g of G){ const Dg = Dh + (1 + Math.max(...g.m.map(v => v ? v.k : 0)) / 2) * L + 2, p = LED.cut(g.p, 0, Dg).concat(LED.cut(s.p, Dg + 2 * L, Infinity)), l = LED.len(s.p), P = [LED.alike(g.p, s.p, Dg) && s.p, LED.len(p) < l * 1.004 + 15 && p].filter(Boolean);
        for (const q of P){ let ok = true; for (const d of [0, 1]) if (g.m[d] && ok){ n++; ok = !!await LED.try(id, type, r.H, q, d, g.m[d]); } if (ok){ s.g = g.n; s.p = q; s.len = Math.round(LED.len(q)); break; } } if (s.g >= 0) break; }
      if (s.g >= 0) continue; const g = {n:G.length, p:s.p, m:[null, null]}; for (const d of [0, 1]){ n++; g.m[d] = await LED.try(id, type, r.H, s.p, d); } if (!g.m[0] && !g.m[1]) continue; G.push(g); s.g = g.n; }
    for (const g of G) for (const t of of) for (const d of [0, 1]){ if (t !== type) n++; const v = t === type ? g.m[d] : await LED.try(id, t, LED.lowAt(r.e.x * 1000, r.e.y * 1000), g.p, d); if (v) m.push([t, g.n, d, v.k, v.mv.join('')]); }
    const w = (r.w || []).filter(s => s.g >= 0), had = new Set(m.map(q => q[0])); out.push({type, w, m, n, why:r.why}); todo = todo.filter(t => t !== type && !(w.length && had.has(t))); }
  return out; };
// ---- the sea the coast's tiles do not reach ----
// The whole frame of the sea floor's layer by its own squares of 1 km, for havn.py aapent: 50 rows from ty * 50 km, in each the runs of squares outside the coast's tiles where the game has water of 12 m or
// more ([from, how many, ...] from the frame's west side), and of those a tile has (the chart's cells say what is there)
LED.hav = async ty => { await mapNeed({x:300, y:900}, 1); const L = MAPD.L.deep, wet = [], til = []; for (let j = ty * 50; j < ty * 50 + 50; j++){ const W = [], T = []; for (let k = 0; k < L.nx; k++){ const p = {x:(L.ix0 + k + 0.5) * L.c, y:(L.iy0 + j + 0.5) * L.c}, t = mapSimAt(p), Q = t ? T : j < L.ny && !isLand(p) && depthF(p) >= 12 ? W : null; if (Q){ const n = Q.length; if (n && Q[n - 2] + Q[n - 1] === k) Q[n - 1]++; else Q.push(k, 1); } } wet.push(W); til.push(T); await farbBreath(); }
  return {wet, til, x0:L.ix0 * L.c, y0:L.iy0 * L.c, w:L.nx, h:L.ny}; };
// ---- what the chart's cells do not show ----
// The squares of LED.sk.c m in a tile of the map where the planner's quick rule for open water (17e-hovedled.js hledDeep: the chart's depth cells in the square and
// half a square round it all deep enough, and no land there in the coast's mask) would be wrong, for havn.py skjult: something she cannot pass within LED.sk.r m of the square's middle (an islet, a rock, a pier, a sea mark, a bridge's
// deck too low for some boat), or a harbour's own depths (01b-mapdata.js SJO) less than the cells say. Gives [i, j, i, j ...], the squares' numbers from the frame's origin
LED.sk = {c:100, r:95, most:40};
LED.skjult = async (tx, ty) => { const T = MAPD.man.tile, C = LED.sk.c, m = T * 1000, x0 = tx * m, z0 = ty * m, n = m / C, L = MAPD.L.depth, out = []; await mapNeed({x:(tx + 0.5) * T, y:(ty + 0.5) * T}, T / 2 + 2); if (!await farbNeed([{x:tx * T + 0.001, y:ty * T + 0.001}, {x:(tx + 1) * T - 0.001, y:(ty + 1) * T - 0.001}], 0.2)) throw Error('ikke inne: ' + tx + ',' + ty);
  const any = {air:16, T:0}, W = sjoIn(x0 / 1000 - 0.1, z0 / 1000 - 0.1, x0 / 1000 + T + 0.1, z0 / 1000 + T + 0.1), i0 = x0 / C, j0 = z0 / C, q = LED.sk; for (const pk of W) if (!pk.buf) throw Error('uten dybde: ' + pk.hash); let k = 0;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++){ const I = i0 + i, J = j0 + j, lo = hledDeep(I, J); if (!(lo >= HLED.deep)) continue; if (!(++k & 4095)) await farbBreath(); const x = (I + 0.5) * C, z = (J + 0.5) * C, o = farbNearest(x, z, q.r, any); if (o){ if (o.what === 'ukjent') throw Error('ukjent ' + x + ',' + z); out.push(I, J); continue; }
    if (!W.some(p => x > p.box[0] * 1000 - C && x < p.box[2] * 1000 + C && z > p.box[1] * 1000 - C && z < p.box[3] * 1000 + C)) continue;
    let bad = false; for (let b = -75; b <= 75 && !bad; b += 10) for (let a = -75; a <= 75; a += 10){ const d = farbDepth(x + a, z + b); if (!(d >= Math.min(lo, q.most) / 2 - 1e-6)){ bad = true; break; } } if (bad) out.push(I, J); }
  return out; };
