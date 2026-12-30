  // ---------- life in the harbour (steg 331, L3 of docs/planer/bygg-2.md) ----------
  // On the buildings the player uses: smoke from the chimneys (PIPE below, the coordinates of byggdel.pipe in tools/harbour/) when it is
  // under 10 °C, the flag on the shops' poles (FLAGGST, butikker.py flaggstang) in the wind and only in the flag's hours (core/03-simulation.js
  // flagUp), and gulls on the ridges by day: most on the plants, where the fish is, few on the rorbuer. Where they stand is read out of the
  // model itself (moneSpots: where the roof is highest to both sides), who stands there is the day's hash, and each takes a round over the
  // quay now and then, up against the wind and down again on the same spot; all of it from the clocks everyone shares, nothing kept or sent.
  // #life0 (and «Dyreliv» off) turns it off. On «Lav» the smoke and the flags, and the nearest gulls only.
  const HLIV = {on:LIFE.on, S:new Map(), nG:0, nR:0, nF:0, fly:0, tex:null, L:null, spots:null};
  const PIPE = {'harbour-b':[[-20.4, 13.3, -18.5], [-3.0, 12.8, -17.0]], 'harbour-v':[[-8.4, 13.4, -24.6]], 'harbour-t':[[-17.0, 14.0, -16.3], [-8.4, 14.0, -16.3]], 'harbour-u':[[-1.6, 10.6, -17.7]],
    'rorbu':[[-1.0, 9.45, -10.2]], 'rorbu-d':[[-2.5, 9.45, -9.35], [2.5, 9.45, -9.35]], 'rorbu-g':[[-1.8, 8.35, -7.9]], 'rorbu-h':[[-0.1, 12.9, -10.4]]};
  const FLAGGST = {'harbour-t':[-23.6, QTOP + 9.0, -12.4], 'harbour-u':[-24.6, QTOP + 9.5, -12.0], 'shop':[-18.3, QTOP + 9.0, -10.6]};
  // where a gull can stand on a building: the simple model's roofs on a net of half metres, the points more than 0.2 m over the roof a
  // metre away to both sides along one axis and level with it along the other (a ridge), 2.5 m apart, at most twelve
  function moneSpots(P){
    const G = 0.5, H = new Map(), key = (i, j) => i * 4096 + j, p = P.p;
    for (let k = 0; k < p.length; k += 9){
      const ax = p[k], ay = p[k + 1], az = p[k + 2], bx = p[k + 3], by = p[k + 4], bz = p[k + 5], cx = p[k + 6], cy = p[k + 7], cz = p[k + 8], D = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(D) < 1e-6 || Math.max(ay, by, cy) < QTOP + 3) continue;
      const i1 = Math.floor(Math.max(ax, bx, cx) / G), j1 = Math.floor(Math.max(az, bz, cz) / G);
      for (let i = Math.ceil(Math.min(ax, bx, cx) / G); i <= i1; i++) for (let j = Math.ceil(Math.min(az, bz, cz) / G); j <= j1; j++){
        const x = i * G, z = j * G, u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / D, v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / D; if (u < -1e-4 || v < -1e-4 || u + v > 1.0001) continue;
        const y = u * ay + v * by + (1 - u - v) * cy, q = key(i, j), o = H.get(q); if (o === undefined || y > o) H.set(q, y); } }
    const out = [], at = (i, j) => { const v = H.get(key(i, j)); return v === undefined ? -1e9 : v; };
    for (const [q, y] of H){ const j = ((q % 4096) + 4096 + 2048) % 4096 - 2048, i = Math.round((q - j) / 4096); if (y < QTOP + 3) continue;
      const over = (di, dj) => y - at(i + di * 2, j + dj * 2) > 0.2 && y - at(i - di * 2, j - dj * 2) > 0.2 && y - at(i + di * 2, j + dj * 2) < 3 && y - at(i - di * 2, j - dj * 2) < 3, flat = (di, dj) => Math.abs(at(i + di, j + dj) - y) < 0.06 && Math.abs(at(i - di, j - dj) - y) < 0.06;
      if (over(1, 0) && flat(0, 1) || over(0, 1) && flat(1, 0)) out.push([i * G, y, j * G]); }
    out.sort((a, b) => b[1] - a[1] || a[0] - b[0] || a[2] - b[2]); const pick = [];
    for (const s of out) if (pick.length < 12 && !pick.some(r => Math.hypot(r[0] - s[0], r[2] - s[2]) < 2.5)) pick.push(s);
    return pick;
  }
  // ---------- the stockfish racks (hjell) ----------
  // Cod dried in the wind on racks behind the plants from Lofoten to the North Cape: racks like a saddle roof (a ridge pole on trestles, poles
  // down both sides, 24 m long and 5.4 m to the ridge), two or three side by side on the flattest open ground within 200 m behind the
  // plant, clear of the map's houses and roads (occ, addTrees' own 25 m squares, where the wood then keeps off too). The cod hangs from
  // February to May and is taken down by the middle of June (snl.no «tørrfisk»: two to four months; SINTEF, «Optimal lagring av
  // tørrfisk»: in by the turn of May and June); the racks stand empty the rest of the year. No fish of the player's is meant by it.
  const HJELL = {lat:[67.4, 71.3], n:0};
  // how much of the year's fish hangs (0-1) and how dry it is, by the day of the year
  const hjellMengde = d => [sstep(36, 84, d) * (1 - sstep(135, 164, d)), sstep(60, 130, d)];
  const hjellDag = H => { const g = gDate(H); return Math.floor((g - Date.UTC(g.getUTCFullYear(), 0, 1)) / 864e5) + 1; };
  // the plants with racks, once: [the plant's place, the way inland]
  function hjellVed(){ if (HJELL.l && HJELL.u === UNITA) return HJELL.l; HJELL.u = UNITA; HJELL.l = [];
    for (const U of UNITA){ if (U.sb || U.y || U.vs) continue; const ll = natLL({x:U.o[0] / 1000, y:U.o[1] / 1000}); if (ll.lat < HJELL.lat[0] || ll.lat > HJELL.lat[1] || (ll.lat < 68.7 && ll.lon < 15.2 ? 0.9 : 0.45) < hash(hashStr(U.id) * 0.37)) continue; HJELL.l.push([U.o, [U.u[1], -U.u[0]], U.id]); }
    return HJELL.l; }
  // the racks of the chunk key (addTrees, 06-buildings-lights.js): only the chunk the middle of a plant's back ground lies in looks for a place
  function hjellIn(c, key, occ){
    if (!HLIV.on || !UNITA) return; const x0 = gridKeyX(key) * 1000, z0 = gridKeyY(key) * 1000;
    for (const [o, e, id] of hjellVed()){ const mx = o[0] + e[0] * 120, mz = o[1] + e[1] * 120; if (mx < x0 || mz < z0 || mx >= x0 + 1000 || mz >= z0 + 1000) continue;
      let best = null, bs = 1e9;
      for (let j = 1; j < 39; j++) for (let i = 1; i < 39; i++){ if (occ[j * 40 + i]) continue; const x = x0 + i * 25 + 12.5, z = z0 + j * 25 + 12.5, d = Math.hypot(x - o[0], z - o[1]); if (d > 230 || d < 45 || onUnit(x, z, 22) || onSite(x, z)) continue;
        const h = terrH(x, z); if (h < 2 || h > 22) continue; let lo = h, hi = h; for (const [a, b] of [[-14, -14], [14, -14], [-14, 14], [14, 14]]){ const q = terrH(x + a, z + b); lo = Math.min(lo, q); hi = Math.max(hi, q); } if (lo < 1.6 || hi - lo > 5) continue;
        const v = (hi - lo) * 30 + d * 0.5 + 25 * hash(i * 7 + j * 91); if (v < bs){ bs = v; best = [x, z, i, j]; } }
      if (!best) continue; const [x, z, bi, bj] = best; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (bj + a >= 0 && bj + a < 40 && bi + b >= 0 && bi + b < 40) occ[(bj + a) * 40 + bi + b] = 1;
      const W = MB(), F = MB(), s = hashStr(id), an = hash(s * 0.11) * Math.PI, n = 2 + (hash(s * 0.23) < 0.5 ? 1 : 0); for (let k = 0; k < n; k++){ const f = (k - (n - 1) / 2) * 9.6; hjellBygg(W, F, x - Math.sin(an) * f, z + Math.cos(an) * f, an, s + k); }
      c.hj = W.mesh([x0, z0]); c.hjf = F.mesh([x0, z0]); c.hjp = [x, z]; return; }
  }
  // one rack: its middle, the way of its ridge a, the seed s
  function hjellBygg(W, F, x, z, a, s){
    const LN = 24, HR = 5.4, B = 3.5, ca = Math.cos(a), sa = Math.sin(a), y0 = terrH(x, z), P = (l, y, w) => [x + ca * l - sa * w, y0 + y, z + sa * l + ca * w], T = [[0.33, 0.31, 0.29], [0.4, 0.38, 0.35], [0.27, 0.25, 0.23]];
    const nf = 8; for (let i = 0; i <= nf; i++){ const l = (i / nf - 0.5) * LN, j = (hash(s + i * 3.7) - 0.5) * 0.3, k = T[i % 3]; W.beam(P(l, -1.4, -B - 0.9), P(l + j, HR + 0.35, 0.18), 0.09, k); W.beam(P(l, -1.4, B + 0.9), P(l + j, HR + 0.35, -0.18), 0.09, k); if (i % 2 === 0) W.beam(P(l, 1.9, -B * 0.66), P(l, 1.9, B * 0.66), 0.06, k); }
    const nr = 7, st = QUAL.lvl > 0 ? 0.24 : 0.5, wd = QUAL.lvl > 0 ? 1 : 1.8, C0 = [0.6, 0.56, 0.47], C1 = [0.43, 0.38, 0.3]; W.beam(P(-LN / 2 - 0.5, HR, 0), P(LN / 2 + 0.5, HR, 0), 0.08, T[1]);
    for (let r = 0; r < nr; r++) for (const sd of [-1, 1]){ const y = 1.55 + (HR - 1.75) * r / (nr - 1), w = sd * B * (1 - (y - 0.4) / (HR - 0.4)); W.beam(P(-LN / 2 - 0.4, y, w), P(LN / 2 + 0.4, y, w), 0.045, T[(r + 1) % 3]);
      // the cod, two and two tied by the tail over the pole, the neck down
      for (let l = -LN / 2 + 0.3; l < LN / 2 - 0.2; l += st){ const h = hash(s * 1.7 + r * 311 + l * 47 + sd * 5), t = (h - 0.5) * 1.1, L = 0.52 + 0.16 * hash(h * 1e4), m = 0.86 + 0.28 * hash(h * 3e4), k0 = C0.map(v => v * m), k1 = C1.map(v => v * m), dx = Math.cos(t) * 0.075 * wd, dw = Math.sin(t) * 0.075 * wd, o = (hash(h * 7e4) - 0.5) * 0.12;
        const a0 = P(l - dx * 0.35, y + 0.02, w - dw * 0.35), b0 = P(l + dx * 0.35, y + 0.02, w + dw * 0.35), a1 = P(l - dx, y - L, w - dw + o), b1 = P(l + dx, y - L, w + dw + o); F.p.push(...a0, ...b0, ...b1, ...a0, ...b1, ...a1); F.c.push(...k1, ...k1, ...k0, ...k1, ...k0, ...k0); } }
  }
  // the buildings near the eye: their type, place (o), way (u) and height, and the share of the ridge's spots that are taken
  function hlivHus(eye, R){
    const L = [], add = (t, id, o, u, y, k) => { const d = Math.hypot(o[0] - eye[0], o[1] - eye[2]); if (d < R) L.push({t, id, o, u, y, k, d}); };
    for (const U of UNITA) add(unitModel(U.v) && unitModel(U.v).t || '', U.id, U.o, U.u, 0, U.sb ? 0.25 : U.y || U.vs ? 0.25 : 0.55);
    for (const s of sitesNow()) add((s.v || s.k).split(':')[0], s.k + Math.round(s.o[0]), s.o, s.u, s.lev !== undefined ? s.lev - (QTOP - 0.1) : s.lift || 0, 0.18);
    return L.sort((a, b) => a.d - b.d);
  }
  const hlivFyr = h => hash(hashStr(h.id) + Math.floor(S.t / 1440) * 17) <= 0.7;   // is there a fire in the house today?
  const hlivW = (h, p) => [h.o[0] + h.u[0] * p[0] - h.u[1] * p[2] * 1, h.y + p[1], h.o[1] + h.u[1] * p[0] + h.u[0] * p[2]];   // (unitMat's own turn: x along the quay, z in toward the sea)
  // one gull at t: [x, y, z, heading, roll, a1, a2, folded, in the air]; s its spot in the world, h its own number, wd the wind's way
  function maakePose(s, h, t, wd){
    const P = 80 + 160 * h, F = 11 + 6 * hash(h * 1e4), c = (t + h * 977) % P, into = Math.atan2(-wd[0], wd[1]);
    if (c > F) return [s[0], s[1], s[2], into + (hash(h * 3e4) - 0.5) * 1.1 + 0.25 * Math.sin(t * 0.13 + h * 40), 0, -0.05, -0.3, 1.45, false];
    // the round: out against the wind (e), a circle to one side (d), back to the spot against the wind again
    const u = c / F, a = 2 * Math.PI * u, r = 9 + 10 * hash(h * 2e4), sd = hash(h * 5e4) < 0.5 ? 1 : -1, e = [-wd[0], -wd[1]], d = [-e[1] * sd, e[0] * sd], k = Math.min(1, u * 18, (1 - u) * 18), W = flkWings(t, h, 2.6, 0.55, u < 0.3 || u > 0.93 ? 1 : 0.35, hash(h * 6e4));
    const vx = d[0] * Math.sin(a) + e[0] * Math.cos(a), vz = d[1] * Math.sin(a) + e[1] * Math.cos(a);
    return [s[0] + d[0] * r * (1 - Math.cos(a)) + e[0] * r * Math.sin(a), s[1] + (2.5 + 3 * hash(h * 7e4)) * Math.sin(Math.PI * u) + 0.1 * k, s[2] + d[1] * r * (1 - Math.cos(a)) + e[1] * r * Math.sin(a), Math.atan2(vx, -vz), -0.4 * sd * k, W[0] * k - 0.05 * (1 - k), W[1] * k - 0.3 * (1 - k), 1.45 * (1 - k), true];
  }
  function drawHavneliv(eye, t, VP, H){
    HLIV.nG = HLIV.nR = HLIV.nF = HLIV.fly = 0; if (!HLIV.on || !UNITA) return;
    const L = HLIV.L = hlivHus(eye, 1500); if (!L.length){ HJELL.n = 0; return; }
    const wd = env.windDir || [0, -1], wind = env.wind || 0, day = Math.floor(H / 24);
    // the gulls, those within 350 m (150 on «Lav»); in a gale they are down on the ground in the lee
    if (WILDM && WILDM.G && WILDM.gullG && env.day > 0.15 && wind < 15){
      const far = QUAL.lvl > 0 ? 350 : 150; let on = false;
      for (const h of L){ if (h.d > far + 40) break; if (!h.t || !byggEx(h.t)) continue; let S0 = HLIV.S.get(h.t); if (!S0){ const P = byggPart(h.t, 'lod1'); if (!P) continue; HLIV.S.set(h.t, S0 = moneSpots(P)); }
        const id = hashStr(h.id) + day * 31;
        for (let i = 0; i < S0.length; i++){ const n = hash(id + i * 7.3); if (n > h.k) continue; const q = maakePose(hlivW(h, S0[i]), hash(id + i * 3.1), t, wd), dx = q[0] - eye[0], dy = q[1] - eye[1], dz = q[2] - eye[2]; if (dx * dx + dy * dy + dz * dz > far * far || HLIV.nG > 24) continue;
          if (!on){ litSetup(VP); on = true; if (!HLIV.leg){ const m = MB(); for (const s of [-0.035, 0.035]){ m.box(s, -0.13, 0.03, 0.012, 0.13, 0.012, [0.72, 0.52, 0.4], 0); m.box(s, -0.13, 0.005, 0.045, 0.012, 0.06, [0.72, 0.52, 0.4], 0); } HLIV.leg = m.mesh(); } }
          const blk = hash(id + i * 5.7) < 0.25, sc = blk ? 1.15 : 1, Mb = mul(model(dx, dy + (q[8] ? 0.13 : 0.13) * sc, dz, -q[3], q[8] ? 0 : 0.12, q[4]), M4.S(sc));
          flkBird(blk ? WILDM.gullB : WILDM.gullG, WILDM.G, Mb, q[5], q[6], q[7]); if (!q[8]) drawLit(HLIV.leg, Mb); else HLIV.fly++; HLIV.nG++; } } }
    // the racks and the year's fish on them, as far off as a pole is a fifth of a pixel wide (they glittered beyond that) (the first of it hangs before the rest: the mesh drawn as far as it has come)
    HJELL.n = 0; { const [m, dry] = hjellMengde(hjellDag(H)); litSetup(VP); const TM = model(-eye[0], -eye[1], -eye[2], 0, 0, 0);
      for (const c of CH.values()) if (c.hj && Math.hypot(c.hjp[0] - eye[0], c.hjp[1] - eye[2]) < (QUAL.lvl > 0 ? 900 : 350)){ drawLit(c.hj, TM); HJELL.n++; const f = c.hjf, n0 = f.n; if (m > 0.01 && !f.parts){ f.n = Math.floor(n0 / 6 * m) * 6; gl.uniform4fv(PL.u.uOver, [0.36, 0.27, 0.16, 0.45 * dry]); drawLit(f, TM); gl.uniform4fv(PL.u.uOver, [0, 0, 0, 0]); f.n = n0; } } }
    // the flags: Norway's, 2.3 x 1.7 m, the cloth the sponsors' flag has (signFlag), turned downwind; within 900 m
    for (const h of L){ const p = FLAGGST[h.t]; if (!p || h.d > 900 || !flagUp(H, {x:h.o[0] / 1000, y:h.o[1] / 1000})) continue;
      if (!HLIV.tex){ const cv = document.createElement('canvas'); cv.width = 256; cv.height = 188; flagCanvas(cv, 'NO', 'rekt', null); HLIV.tex = mkTex(); upTex(HLIV.tex, cv); }
      const w = hlivW(h, p), FM = mul(model(w[0] - eye[0], w[1] - 0.08 - eye[1], w[2] - eye[2], Math.PI / 2 - Math.atan2(wd[0], -wd[1]), 0, 0), new Float32Array([1.28, 0, 0, 0, 0, 1.42, 0, 0, 0, 0, 1.28, 0, 0, 0, 0, 1])), fm = signFlag(performance.now() / 1000);
      fm.ub = FM[8] * FM[12] + FM[9] * FM[13] + FM[10] * FM[14] > 0 ? fm.ubB : fm.ubF; drawTexQuad(fm, HLIV.tex, FM, VP, true, [0, 0.6, 0]); HLIV.nF++; }
    // the smoke: one soft plume from a chimney, not a string of dots (29.12.2026): the puffs so close that they lie over each other, 0.9 m
    // across at the chimney and 4 m where they thin out, some 30 m downwind; drawn in three sizes (a point has one size a draw), within 900 m
    let n = 0;
    if ((env.temp || 0) < 10){
      const str = clamp((12 - env.temp) / 14, 0.35, 1), lift = 1.4 / (1 + wind * 0.15), T = clamp(30 / (wind * 0.6 + 1), 5, 16), K = QUAL.lvl > 0 ? 36 : 20, px = (canvas.height || 1200) / 2 * Math.hypot(VP[1], VP[5], VP[9]) / ZF(), col = [0, 1, 2].map(i => Math.min(1, env.amb[i] * 1.6 + env.sunCol[i] * 0.5));
      for (const [a0, a1, D] of [[0, 0.16, 1.2], [0.16, 0.45, 2.4], [0.45, 1, 4.2]]){ let m = 0;
        for (const h of L){ const PI = PIPE[h.t]; if (!PI || h.d > 900 || m > 1200 || !hlivFyr(h)) continue;
          for (const p of PI){ const w = hlivW(h, p), hh = hash(w[0] + w[2]);
            for (let k = 0; k < K; k++){ const a = (t / T + k / K + hh) % 1; if (a < a0 || a >= a1) continue; const s = a * T, r = 0.12 * s, q = hash(hh * 91 + k * 3.7) * 6.28;   // (each puff its own way out of the plume's middle, the same for its whole life)
              PB[m * 3] = w[0] - eye[0] + wd[0] * wind * s * 0.6 + Math.sin(q) * r + Math.sin(s * 0.9 + hh * 9) * 0.08 * s; PB[m * 3 + 1] = w[1] - eye[1] + lift * Math.pow(s, 0.8) * 1.6 + Math.cos(q * 1.7) * r * 0.6; PB[m * 3 + 2] = w[2] - eye[2] + wd[1] * wind * s * 0.6 + Math.cos(q) * r + Math.cos(s * 0.8 + hh * 7) * 0.08 * s;
              PA[m] = Math.min(1, a * 14) * Math.pow(1 - a, 1.4) * (K < 30 ? 0.42 : 0.3) * str; m++; } } }
        if (!m) continue; gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); drawPts(m, gl.POINTS, VP, col, D * 1.5 * px, 2, null, 220); gl.depthMask(true); gl.disable(gl.BLEND); n += m; } }
    HLIV.nR = n; gl.useProgram(PL.p);
  }
  window.HAVNELIV = {stand(){ return {on:HLIV.on, nG:HLIV.nG, nR:HLIV.nR, nF:HLIV.nF, fly:HLIV.fly, hjell:HJELL.n, hjp:[...CH.values()].filter(c => c.hj).map(c => c.hjp), hus:(HLIV.L || []).map(h => [h.t, Math.round(h.d)]), spots:[...HLIV.S].map(([k, v]) => [k, v.length])}; }, hjeller:() => hjellVed().map(q => q[2]), mengde:hjellMengde, piper(){ return (HLIV.L || []).filter(h => PIPE[h.t] && h.d <= 900 && hlivFyr(h)).map(h => h.t); }};   // for the tests (tests/havnelivtest.py)
