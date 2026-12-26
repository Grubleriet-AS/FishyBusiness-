  // ---------- sea ----------
  const HALF = 300, PIN_R = 32, PIN_C = 2 / 3; let NP = 150, curFov = 0.96, PIN = null;   // the wave patch: 600 m, 150 cells a side (4 m), 300 on ultra (2 m)
  function buildPatch(){
    if (PATCH){ gl.deleteBuffer(PATCH.pb); gl.deleteBuffer(PATCH.ib); if (PATCH.ibH) gl.deleteBuffer(PATCH.ibH); }
    const v = new Float32Array((NP + 1) * (NP + 1) * 2); let k = 0;
    for (let j = 0; j <= NP; j++) for (let i = 0; i <= NP; i++){ v[k++] = -HALF + i * 2 * HALF / NP; v[k++] = -HALF + j * 2 * HALF / NP; }
    const big = (NP + 1) * (NP + 1) > 65536, idx = big ? new Uint32Array(NP * NP * 6) : new Uint16Array(NP * NP * 6); k = 0;
    for (let j = 0; j < NP; j++) for (let i = 0; i < NP; i++){ const a = j * (NP + 1) + i, b = a + 1, c = a + NP + 1, d = c + 1; idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d; }
    PATCH = {pb:buf(v), ib:buf(idx, gl.ELEMENT_ARRAY_BUFFER), n:idx.length, i32:big, np:NP};
    // the fine patch round the boat (PIN, 12.11.2026): PIN_R a side from her grid point, PIN_C cells, which divide the grid's so its
    // corners lie on the same world lattice as the grid moves (no swimming); the grid has a hole one of its cells short of the fine
    // patch's edge, and the fine patch has blended its cell to the grid's before it (uInner, 01-shaders.js), so the two overlap by a
    // cell. The blend is over two of the grid's cells reckoned from the boat herself, not from the patch's origin, which moves a whole
    // cell at a time: so a corner's cell changes smoothly as she moves, never in one frame (the kontroll 12.11.2026); she is at most
    // half a cell from the origin, so it is done half a cell inside the hole's edge
    if (PIN){ gl.deleteBuffer(PIN.pb); gl.deleteBuffer(PIN.ib); }
    const st = 2 * HALF / NP, n = Math.round(2 * PIN_R / PIN_C), pv = new Float32Array((n + 1) * (n + 1) * 2), pi = new Uint16Array(n * n * 6); k = 0;
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++){ pv[k++] = -PIN_R + i * PIN_C; pv[k++] = -PIN_R + j * PIN_C; }
    k = 0; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++){ const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; pi[k++] = a; pi[k++] = c; pi[k++] = b; pi[k++] = b; pi[k++] = c; pi[k++] = d; }
    PIN = {pb:buf(pv), ib:buf(pi, gl.ELEMENT_ARRAY_BUFFER), n:pi.length, b0:PIN_R - 3.5 * st, b1:PIN_R - 1.5 * st};
    // (the grid less the cells wholly inside PIN_R less one cell: the hole)
    const hr = PIN_R - st, hi = new (big ? Uint32Array : Uint16Array)(NP * NP * 6); let m = 0;
    for (let j = 0; j < NP; j++) for (let i = 0; i < NP; i++){ const x0 = -HALF + i * st, z0 = -HALF + j * st; if (x0 >= -hr - 1e-6 && x0 + st <= hr + 1e-6 && z0 >= -hr - 1e-6 && z0 + st <= hr + 1e-6) continue;
      const a = j * (NP + 1) + i, b = a + 1, c = a + NP + 1, d = c + 1; hi[m++] = a; hi[m++] = c; hi[m++] = b; hi[m++] = b; hi[m++] = c; hi[m++] = d; }
    PATCH.ibH = buf(hi.subarray(0, m), gl.ELEMENT_ARRAY_BUFFER); PATCH.nH = m;
  }
  // the cell the sea is drawn with at (x, z) and how far it has blended to the grid's (the vertex shader's cl and fl), for seaH
  // (on the full sea only: the lite one draws none of waves 4-9, so the boat would roll on waves not drawn; #pin0: the grid alone, as before)
  const PIN0 = /pin0/.test(location.hash), PIN_ON = () => !!(PIN && PS && !PS.basic && !PS.lite && QUAL.lvl >= 1 && !PIN0);
  // SEA_OUTER: the grid's own cell everywhere, for what is laid on the sea in the grid's points (the skerries' foam, the trail strips)
  let SEA_OUTER = false; const SCELL = [4, 1];
  function seaCell(x, z){
    const st = 2 * HALF / NP; SCELL[0] = st; SCELL[1] = 1; if (SEA_OUTER || !PIN_ON()) return SCELL;
    const f = sstep(PIN.b0, PIN.b1, Math.max(Math.abs(x - bv.x), Math.abs(z - bv.z)));
    SCELL[0] = lerp(PIN_C, st, f); SCELL[1] = f; return SCELL;
  }
  function buildSea(){
    buildPatch(); let k = 0;
    const NG = 48, g = new Float32Array((NG + 1) * (NG + 1) * 2); k = 0;
    for (let j = 0; j <= NG; j++) for (let i = 0; i <= NG; i++){ g[k++] = -1 + 2 * i / NG; g[k++] = -1 + 2 * j / NG; }
    const gi = new Uint16Array(NG * NG * 6); k = 0;
    for (let j = 0; j < NG; j++) for (let i = 0; i < NG; i++){ const a = j * (NG + 1) + i, b = a + 1, c = a + NG + 1, d = c + 1; gi[k++] = a; gi[k++] = c; gi[k++] = b; gi[k++] = b; gi[k++] = c; gi[k++] = d; }
    FARQ = {pb:buf(g), ib:buf(gi, gl.ELEMENT_ARRAY_BUFFER), n:gi.length};
    SKYQ = buf(new Float32Array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1]));
    foamInit();
  }
  // ---------- the waves: wind sea and swell from the sea model (03b-sea.js) ----------
  // WOFF: where each wind wave lies in the spread of directions round the wind, in standard deviations of the spread (Fysikk 4, F3:
  // before, fixed angles of up to 64 degrees, the same for a young sea and a grown one)
  const WL = [96, 67, 49, 36.5, 27.5, 20.5, 15.3, 11.4, 8.6, 6.4], WOFF = [0, -0.75, 0.8, -1.2, 0.45, 1.25, -0.4, 1.4, -1.0, 0.6], WPH = [0, 2.1, 4.4, 1.3, 5.6, 3.2, 0.7, 4.9, 2.6, 5.9];
  // the swell: three long waves around its peak wavelength (deep water L = 1.56 T^2), from its own direction
  const SWL = [0.8, 1.0, 1.25], SWW = [0.55, 1, 0.6], SWOFF = [-0.14, 0, 0.17], SWPH = [1.7, 4.2, 0.4];
  const WV = {G:new Float64Array(13), GU:new Float64Array(13), GV:new Float64Array(13), GS:new Float64Array(13), dT:0, dTi:false, A:[0, 0], hs:0.3, W:5, dir:0, swHs:0, swDir:0, swTp:10, init:false, list:[], ph:[], kd:[], ua:new Float32Array(52), ub:new Float32Array(52), C:0, cap:0, lnFcap:1, dot:1, steep:0.3, KO:0, KY:0, ia:1, loc:[0.3, 0, 1, 1]};
  // The wind sea's spectrum (Fysikk 4, F3, 07.11.2026; before, a log-normal bump 0.75 wide in ln L with a floor of 0.06 for the short
  // waves): JONSWAP (Hasselmann et al. 1973), S(w) ~ w^-5 exp(-5/4 (wp/w)^4) gamma^r, r = exp(-(w - wp)^2 / (2 sig^2 wp^2)), gamma
  // 3.3, sig 0.07 below the peak and 0.09 above. Each component carries the energy of its own band, a = sqrt(2 S(w) dw), dw from its
  // neighbours, worked in logs so a peak far from the components never underflows. Past the peak the w^-5 tail gives every band the
  // same slope (k a), which is what the short sea looks like; the floor made the short waves some six times too steep against the long
  // ones in a grown sea, and the bands between 10 and 40 m too weak. Sum of squares 1/8, so Hs = 1.
  const JW = WL.map(L => Math.sqrt(2 * Math.PI * 9.81 / L)), JDW = JW.map((w, i) => ((JW[Math.min(9, i + 1)] - JW[Math.max(0, i - 1)]) / (i === 0 || i === 9 ? 1 : 2)));
  function specW(L0){
    const wp = Math.sqrt(2 * Math.PI * 9.81 / L0), lg = JW.map((w, i) => { const sg = w <= wp ? 0.07 : 0.09; return -5 * Math.log(w) - 1.25 * (wp / w) ** 4 + Math.log(3.3) * Math.exp(-((w - wp) ** 2) / (2 * sg * sg * wp * wp)) + Math.log(JDW[i]); });
    const m = Math.max(...lg), w = lg.map(v => Math.exp(0.5 * (v - m))), n = Math.sqrt(w.reduce((a, c) => a + c * c, 0)) * 2.828; return w.map(v => v / n); }
  // The spread of directions (cos^2s of half the angle, Hasselmann et al. 1980, the JONSWAP measurements): s = 6.97 (f/fp)^4.06 below
  // 1.05 fp and 9.77 (f/fp)^mu above, mu = -2.33 - 1.45 (U/cp - 1.17), so the waves near the peak keep close to the wind and the shorter
  // and the longer ones spread wider, the more so the younger the sea (U/cp, the inverse wave age at the boat). Mitsuyasu et al. 1975
  // (s_max = 11.5 (U/cp)^-2.5) points the same way. The standard deviation of that spread is sqrt(2 / (s + 1)) (Kuik et al. 1988).
  function spreadSd(f, ia){ const s = f < 1.05 ? 6.97 * Math.pow(f, 4.06) : 9.77 * Math.pow(f, -2.33 - 1.45 * (clamp(ia, 0.6, 4) - 1.17)); return Math.sqrt(2 / (s + 1)); }
  const CURV = {on:!/cur0/.test(location.hash), t:-9, to:[0, 0], u:[0, 0], r:1, fix:null};   // (fix: [x, z] m/s everywhere, for sea3d)
  WV.cur = CURV;
  // the world's clock in real seconds for the waves (B4): the view's seconds (t, from T0) plus WV.dT, eased toward the shared clock so
  // that a correction bends the waves' time by at most 5 % for a moment instead of jumping it (a first offset, or one over 30 s, is
  // taken at once). The shared clock is the real-time relay's (RT.off, 10h-world.js: its own clock less the smallest delay seen, some
  // tens of ms between devices) where it is connected; else worldNow(), the page's Date header, good to a second or two (the kontroll
  // 12.11.2026: a second is a radian or more for the short waves)
  function waveDTStep(dt){
    const tl = (performance.now() - T0) / 1000, rt = typeof RT !== 'undefined' && RT && RT.off != null;
    const tg = (rt ? performance.now() + RT.off : typeof worldNow === 'function' ? worldNow() : Date.now()) / 1000 - tl;
    if (!WV.dTi || Math.abs(tg - WV.dT) > 30){ WV.dT = tg; WV.dTi = true; } else WV.dT += clamp(tg - WV.dT, -0.05 * dt, 0.05 * dt);
  }
  const waveT = () => (performance.now() - T0) / 1000 + WV.dT;
  function updateWaves(dt, H){
    waveDTStep(dt);
    const t0 = performance.now() / 1000;
    const p = {x:bv.x / 1000, y:bv.z / 1000}, gT = gridGamma(p), hsT = hsAt(p, H), WT = windAt(H, p), wdT = windDir(H, p) - gT, dirT = (wdT + 180) * DEG, SW = swellOpen(H, p), swDirT = (SW.dir - gT + 180) * DEG;   // the world is drawn on the grid: true directions turn by -gamma
    const fresh = !WV.init; if (fresh){ WV.hs = hsT; WV.W = WT; WV.dir = dirT; WV.swHs = SW.hs; WV.swDir = swDirT; WV.swTp = SW.tp; WV.init = true; }
    // the sea answers the wind over a few seconds (a sudden change, as after skipping time, never snaps the waves)
    const k = 1 - Math.exp(-dt / 4); WV.hs = lerp(WV.hs, hsT, k); WV.W = lerp(WV.W, WT, k); WV.swHs = lerp(WV.swHs, SW.hs, k); WV.swTp = lerp(WV.swTp, SW.tp, k * 0.2);
    WV.dir += angDiff(WV.dir, dirT) * Math.min(1, dt / 12); WV.swDir += angDiff(WV.swDir, swDirT) * Math.min(1, dt / 30);
    // the wind sea grows over the fetch to WMO's open-sea height; its spectrum goes from a young sea (1 km of fetch) to the grown one
    const U = Math.max(0.3, WV.W), Fc = Math.max(1.01, fetchCap(U)), L0 = T => 9.81 * T * T / (2 * Math.PI);
    WV.C = 0.0016 * U * Math.sqrt(1000 / 9.81); WV.cap = hsWMO(U); WV.lnFcap = Math.log(Fc);
    WV.L0o = L0(Math.max(0.5, tpWind(U, Fc))); WV.L0y = L0(Math.max(0.5, tpWind(U, 1)));   // (the two peaks, for the FFT tiles, 14b-fft.js)
    const wo = specW(WV.L0o), wy = specW(WV.L0y);
    // the Gerstner sharpness (F3): one Q for all the wind waves at a place, so their summed compression sum(Q k a) never passes the
    // limit, which is near the cusp (0.85) in a young sea in a stiff wind and 0.6 of it in a grown one (the shaders' qOf, seaDisp);
    // KO and KY: sum(k w) of the grown and the young spectrum, for that sum where the wave heights are known
    WV.dot = 8 * wo.reduce((a, v, i) => a + v * wy[i], 0); WV.steep = 0.3 + 0.55 * sstep(4, 14, U);
    WV.KO = WL.reduce((a, Lw, i) => a + 2 * Math.PI / Lw * wo[i], 0); WV.KY = WL.reduce((a, Lw, i) => a + 2 * Math.PI / Lw * wy[i], 0);
    const f = (((wdT % 360) + 360) % 360) / FETCH.sec; SSK = [Math.floor(f) % 36, (Math.floor(f) + 1) % 36]; SSU = f - Math.floor(f);
    // the inverse wave age at the boat, U / cp from the peak her fetch gives, for the spread (it eases over the same seconds as the sea)
    const q = hsParts(p, H), rF = Math.sqrt(q.F), Tb = Math.max(0.5, tpWind(U, Math.max(q.F, 0.05))), iaT = U * 2 * Math.PI / (9.81 * Tb);
    // (Tb eases too, by its logarithm (a period is a factor): by the shore the fetch at the boat changed from one 30 m to the next, Tb
    // between 0.5 and 5.7 s, and the FFT tiles and the bands' spread snapped between a ripple and a grown sea up to twice a second, «many
    // small tiny waves» and «big more proper waves» back and forth, Magnus 08.12.2026)
    WV.ia = fresh ? iaT : lerp(WV.ia, iaT, k); WV.Tb = fresh || !(WV.Tb > 0) ? Tb : Math.exp(lerp(Math.log(WV.Tb), Math.log(Tb), k)); const wpB = 2 * Math.PI / WV.Tb;   // (Tb: the wind sea's peak period at the boat, for the surf, F4, and the FFT tiles)
    const L = [];
    WL.forEach((Lw, i) => { const kk = 2 * Math.PI / Lw, ang = WV.dir + clamp(WOFF[i] * spreadSd(JW[i] / wpB, WV.ia), -1.25, 1.25); L.push({Dx:Math.sin(ang), Dz:-Math.cos(ang), k:kk, wo:wo[i], wy:wy[i], swell:0, om:Math.sqrt(9.81 * kk), ph0:WPH[i]}); });
    const sn = Math.sqrt(SWW.reduce((a, c) => a + c * c, 0)) * 2.828, Tq = Math.max(1, Math.round(WV.swTp * 100) / 100), Ls = 1.56 * Tq * Tq;   // (B4: the swell's period in steps of 0.01 s, so its frequency is the same for everyone between the steps; a step moves a crest 500 m off by some 0.04 rad)
    SWL.forEach((m, j) => { const kk = 2 * Math.PI / (Ls * m), ang = WV.swDir + SWOFF[j]; L.push({Dx:Math.sin(ang), Dz:-Math.cos(ang), k:kk, wo:SWW[j] / sn, wy:SWW[j] / sn, swell:1, om:Math.sqrt(9.81 * kk), ph0:SWPH[j]}); });
    // The stream on the waves (Fysikk 4, F8b, 11.11.2026): each wave keeps its frequency and takes the wavenumber and the height the
    // stream along its way gives it (curWave, 03b-sea.js: (om - k U)^2 = g k and the wave action), so a sea against the stream is shorter
    // and steeper and breaks more, and one with it longer and slacker. The stream is the one where the boat is (curAt as she feels it,
    // read twice a second and eased over the seconds the sea takes), the same over the whole wave patch and the far sea: a wavenumber
    // that changed from place to place would tear the waves' phases apart at the stream's edge. Everything that reads the waves (the
    // shaders' uWa and uWb, seaH, the hull, the foam) follows, as they are the same list. The sharpness's limit goes with the
    // compression the stream adds (so the crests reach the cusp and F3's Jacobian foam breaks them), held under 0.95. «#cur0» turns it off.
    if (CURV.on){
      if (t0 - CURV.t > 0.5 || t0 < CURV.t){ CURV.t = t0; let C = null; try { C = typeof curAt === 'function' ? curEff(curAt(p, H)) : null; } catch (e){} CURV.to = C ? [C.x, C.y] : [0, 0]; if (CURV.fix) CURV.to = CURV.fix; }
      const kc = fresh || CURV.fix ? 1 : k; CURV.u[0] = lerp(CURV.u[0], CURV.to[0], kc); CURV.u[1] = lerp(CURV.u[1], CURV.to[1], kc);
      if (Math.hypot(CURV.u[0], CURV.u[1]) > 0.02){ let ko = 0, ky = 0;
        // (a wave the stream has shortened to under half its length is at or near blocking: it breaks and is spent, it does not run on as
        // a ripple a quarter as long. Drawn, those were fine straight ridges all over the sea, 11.11.2026: its wavenumber is held at
        // twice, and its height fades to 0.3 of what the formula gives as k / k0 goes from 2 to 4; the foam shows where it went)
        for (const c of L){ const cw = curWave(c.om, CURV.u[0] * c.Dx + CURV.u[1] * c.Dz), af = cw.af * (1 - 0.7 * sstep(2, 4, cw.kf)); c.k *= Math.min(cw.kf, 2); c.wo *= af; c.wy *= af; if (!c.swell){ ko += c.k * c.wo; ky += c.k * c.wy; } }
        const r = clamp((ko + ky) / (WV.KO + WV.KY), 0.5, 2.2); WV.steep = Math.min(0.95, WV.steep * r); WV.KO = ko; WV.KY = ky; CURV.r = r; } else CURV.r = 1;
    }
    // (and the crests that break: Monahan's cover goes as U^3.41, and the shaders and capAt take it from the wind, so the sea programs
    // get the wind that gives the cover the steeper sea has, U r^0.6: about r^2 of the cover, 2.6 times at a knot or two against a
    // fresh breeze, and less than before with the stream; env.wind itself, the flags, the rain and the spray are not touched)
    env.seaWind = WV.W * (CURV.on ? Math.pow(CURV.r, 0.6) : 1);
    // as a wave turns or lengthens, its phase is held where the boat is, so the sea does not slide past her (the map is 80 km across)
    // B4 (Bølgene, 12.11.2026): the same sea for everyone. Each wave's phase is G - w tw + k.x with tw the world's clock in real seconds
    // (waveDT: the world's seconds less the view's), and its groups' are GU, GV (grpW, the wind waves) or GS (grpOf, the swell) the same
    // way. The shared rule puts each at its value for the corner A of the 2 km cell the boat is in (G* = ph0 - k.A, and so on). Each is
    // held where the boat is when the wave turns or its frequency changes (against the world's clock), so nothing jumps there, and glides
    // to the shared rule the short way, no faster than 0.3 m/s or a tenth of the wave's speed, and only as she slows (NF.gl, nfStep): in
    // full way she keeps her own sea, lying still she is in everyone's; crossing into a new cell moves the rule, never the sea. The near
    // field's offsets of the frame (NF.ph, NF.gu, NF.gv, NF.gp: this frame's step under way) are folded in first, so one glide moves the
    // whole of her own sea (the kontroll 12.11.2026: two glides on one phase could add up to 0.6 m/s and go the long way round).
    // c.ph is what the shaders and seaDisp add to k.x - w t (t, the view's seconds): G - w waveDT, worked out in doubles modulo 2 pi.
    const A = WV.A = [Math.round(bv.x / 2000) * 2000, Math.round(bv.z / 2000) * 2000], tw = waveT(), TAU = 2 * Math.PI, md = (v, P = TAU) => ((v % P) + P) % P;
    const glide = (v, tg, P, st) => { let d = md(tg - v, P); if (d > P / 2) d -= P; return md(v + clamp(d, -st, st), P); };
    // (a jump, a teleport or the first frame at a place: the shared sea at once, as nothing she saw is carried over)
    const jump = !WV.lb || Math.hypot(bv.x - WV.lb[0], bv.z - WV.lb[1]) > 300; WV.lb = [bv.x, bv.z];
    const pn = performance.now() / 1000, rdt = WV.lt ? clamp(pn - WV.lt, 0, 30) : 0; WV.lt = pn;   // (the glide in real seconds: a slow frame glides as far as its time)
    if (jump){ NF.ph.fill(0); NF.gp.fill(0); NF.gu.fill(0); NF.gv.fill(0); NF.O.fill(0); NF.OA.fill(0); NF.OB.fill(0); NF.rp.fill(0); }
    L.forEach((c, i) => { const kx = c.k * c.Dx, kz = c.k * c.Dz, ra = c.Dx * A[0] + c.Dz * A[1], rg = c.Dz * A[0] - c.Dx * A[1];
      const Gs = md(c.ph0 - c.k * ra), GUs = md(-0.09 * c.k * ra + 1.7 * i, 2 * TAU), GVs = md(-0.19 * c.k * rg + 2.3 * i, 2 * TAU), GSs = md(-c.k * (0.083 * ra + 0.041 * rg) + 2.59 * i);
      const K = WV.kd[i];
      if (K && !jump){ const ax = K[0] - kx, az = K[1] - kz, dw = c.om - K[2], along = ax * bv.x + az * bv.z, across = az * bv.x - ax * bv.z;
        WV.G[i] = md(WV.G[i] + along + dw * tw - NF.ph[i]);
        WV.GU[i] = md(WV.GU[i] + 0.09 * along + 0.045 * dw * tw + NF.gu[i], 2 * TAU); WV.GV[i] = md(WV.GV[i] + 0.19 * across + NF.gv[i], 2 * TAU);
        WV.GS[i] = md(WV.GS[i] + 0.083 * along + 0.041 * across + 0.0415 * dw * tw - NF.gp[i]);
        const vm = Math.min(0.3, 0.1 * c.om / c.k) * rdt * (NF.gl || 0);
        WV.G[i] = glide(WV.G[i], Gs, TAU, c.k * vm); WV.GU[i] = glide(WV.GU[i], GUs, 2 * TAU, 0.09 * c.k * vm); WV.GV[i] = glide(WV.GV[i], GVs, 2 * TAU, 0.19 * c.k * vm); WV.GS[i] = glide(WV.GS[i], GSs, TAU, 0.1 * c.k * vm); }
      else { WV.G[i] = Gs; WV.GU[i] = GUs; WV.GV[i] = GVs; WV.GS[i] = GSs; }
      NF.ph[i] = NF.gu[i] = NF.gv[i] = NF.gp[i] = 0;
      WV.kd[i] = [kx, kz, c.om]; c.ph = md(WV.G[i] - c.om * WV.dT); WV.ph[i] = c.ph; WV.ua.set([c.Dx, c.Dz, c.k, c.wo], i * 4); WV.ub.set([c.swell, c.om, c.ph, c.wy], i * 4); });
    WV.list = L;
    // the same at the boat: for the vertex shader on a GPU that cannot read textures there, and until the textures are ready
    WV.loc = [Math.min(WV.cap, WV.C * rF), WV.swHs * swellFactor(p), clamp(2 * Math.log(Math.max(rF, 1)) / WV.lnFcap, 0, 1), rF];
    env.windDir = [Math.sin(dirT), -Math.cos(dirT)]; env.wind = WV.W;
    brvStep();   // the breaking sea (Ø9 F7)
  }

  // ---------- the near field: the short sea rides with the boat ----------
  // The game's clock runs 6x real time, so the boat covers six times the ground a real boat would while the waves move at their real
  // speed; the water then raced past the hull and she skipped the chop (Jonas 19.10.2026: «hva ser best ut?»). The short wind waves
  // (4-9), the ripples and the foam's mottle are therefore carried along with the boat at 1 - 1/rate of her movement over the ground
  // (5/6 at 6x; nothing at real time), as a phase offset per wave (exact, kept within a turn) and a shifted position for the ripples and
  // the foam (wrapped at 64 km, when she is slow). The long waves and the swell stand in the world, so land, buoys and other boats
  // still pass at the game's speed, and what passes the hull passes at her real speed through the water. Off since 13.11.2026 (5.20x,
  // Jonas: «La havet også ligge fast i verden ... Båten skal gå i 6x over havet»): the wake lies in the world and streamed aft six times
  // faster than the sea round it. The whole sea now stands in the world and she crosses it at the game's speed; «#nf1» in the address
  // turns the near field on again, for the comparison.
  const NF = {on:/nf1/.test(location.hash), ph:new Float64Array(13), gp:new Float64Array(13), gu:new Float64Array(13), gv:new Float64Array(13), O:new Float64Array(4), OA:new Float64Array(2), OB:new Float64Array(2), rp:new Float64Array(8), gl:1, lt:0, D:new Float64Array(2), lx:null, lz:null, R:0};
  function nfStep(){
    const TAU = 2 * Math.PI, now = performance.now() / 1000, dtr = NF.lt ? Math.max(0, now - NF.lt) : 0, dtn = Math.min(dtr, 0.25); NF.lt = now;
    const dx = NF.lx == null ? 0 : bv.px - NF.lx, dz = NF.lz == null ? 0 : bv.pz - NF.lz; NF.lx = bv.px; NF.lz = bv.pz;
    const rate = typeof boatRate === 'function' ? boatRate() : 6;
    NF.R = NF.on ? clamp(1 - 1 / rate, 0, 1) : 0;
    // B4: how much of the sea round her glides back to the shared one: all of it lying still, none of it under way (her real speed
    // through the water, 0.5 to 2.5 m/s), smoothly between, so there is never a moment the sea «changes»
    const vr = dtr > 0 && Math.hypot(dx, dz) < 300 ? Math.hypot(dx, dz) / dtr / Math.max(rate, 1) : 0; NF.gl = 1 - sstep(0.5, 2.5, vr);
    if (NF.R && Math.hypot(dx, dz) <= 300){   // (off, real time, or a jump (a teleport, a new place): the field stays)
      // (B4: the near field only as she has way on, by the same smooth measure as the glide: a boat lying still and drifting with the wind
      // and the stream is carried through the shared sea, else her drift, six times the real one, would push her own sea away from it
      // faster than it glides back; the fresh test 12.11.2026)
      const ex = dx * NF.R * (1 - NF.gl), ez = dz * NF.R * (1 - NF.gl);
      // the long waves (0-3) and the swell (10-12) too (09.11.2026: before, they stood in the world, so she met the swell six times too
      // fast, pitching every 4 s instead of 8 in a 150 m head swell and running away from it in a following one), but only away from
      // land: within 0.4 km of the shore they stand still in the world, from 1.5 km they go with the boat, so the surf on a beach never
      // slides along it while you sail past (coastDist, looked up twice a second)
      if (!(NF.ldT > 0)){ NF.ldT = 30; try { NF.lf = typeof coastDist === 'function' ? sstep(0.4, 1.5, coastDist({x:bv.x / 1000, y:bv.z / 1000})) : 1; } catch (e){ NF.lf = 0; } } NF.ldT--;
      const lf = NF.lf == null ? 0 : NF.lf;
      for (let i = 0; i < 13; i++){ const c = WV.list[i]; if (!c) continue; const f = i >= 4 && i < 10 ? 1 : lf; if (!f) continue;
        const a = (c.Dx * ex + c.Dz * ez) * f, g = (c.Dz * ex - c.Dx * ez) * f;
        NF.ph[i] = (NF.ph[i] + c.k * a) % TAU; NF.gp[i] = (NF.gp[i] + c.k * (0.083 * a + 0.041 * g)) % TAU;
        // (the wind waves' groups, grpW: the same shift in their own two coordinates, folded modulo 4 pi)
        NF.gu[i] = (NF.gu[i] - 0.09 * c.k * a) % (2 * TAU); NF.gv[i] = (NF.gv[i] - 0.19 * c.k * g) % (2 * TAU); }
      NF.D[0] += ex; NF.D[1] += ez;
      nfShift(ex, ez);
      for (let k = 0; k < 2; k++) if (Math.abs(NF.D[k]) > 65536 && (bv.spd < 1 || Math.abs(NF.D[k]) > 120000)) NF.D[k] -= Math.sign(NF.D[k]) * 65536;
    }
    // B4: the glide back to the shared sea, the short way, no faster than 0.3 m/s and a tenth of each wave's speed (0.15 m/s for the short
    // tile, whose waves are slow): a wave's phase, its group's two offsets, the swell's groups and the tiles' offsets
    // (the waves' and groups' own offsets are folded into WV.G and the rest each frame and glide there, updateWaves; here the tiles')
    if (NF.gl > 0 && dtr > 0){ const g = NF.gl * Math.min(dtr, 30);
      const glide = (A, i, vm) => { const ox = A[i], oz = A[i + 1], d = Math.hypot(ox, oz); if (d > 0){ const s = Math.max(0, d - vm) / d; A[i] = ox * s; A[i + 1] = oz * s; } };
      glide(NF.O, 0, 0.3 * g); glide(NF.OA, 0, 0.15 * g); glide(NF.OB, 0, 0.15 * g);
      // (the ripples' phases the short way to none, at the short tile's 0.15 m/s along each)
      for (let j = 0; j < 8; j++){ const k = RIP[j].k, v = NF.rp[j], d = Math.min(Math.abs(v), 0.15 * g * k); NF.rp[j] = v - Math.sign(v) * d; } }
  }
  // The short sea's own offsets as she moves (ex, ez metres in the world). The long tile's in the world, folded by whole tiles (a tile
  // repeats along x and z). The short tile is read twice turned +-HFFT.mix.rot (B6), and a whole tile along x or z is no whole tile in
  // either read's frame: folded in the world, its pattern jumped some 6 m every second or so under way (the kontroll 12.11.2026). So each
  // read keeps its own offset in its own frame (OA, OB), folded there by whole tiles; and the ripples their phases, folded by 2 pi (they
  // rode on NF.O[2..3] and jumped at the same folds).
  function nfShift(ex, ez){
    const L1 = HFFT.tiles[0].L, L2 = HFFT.tiles[1].L, r = hfftRot(ex, ez, HFFT.mix), f = (A, i, L) => { A[i] -= L * Math.round(A[i] / L); };
    NF.O[0] += ex; NF.O[1] += ez; f(NF.O, 0, L1); f(NF.O, 1, L1);
    NF.OA[0] += r[0]; NF.OA[1] += r[1]; NF.OB[0] += r[2]; NF.OB[1] += r[3]; for (let i = 0; i < 2; i++){ f(NF.OA, i, L2); f(NF.OB, i, L2); }
    const w = env.windDir || [0, 1], wp = [-w[1], w[0]];
    for (let j = 0; j < 8; j++){ const q = RIP[j], dx = w[0] * Math.cos(q.ang) + wp[0] * Math.sin(q.ang), dz = w[1] * Math.cos(q.ang) + wp[1] * Math.sin(q.ang);
      let v = NF.rp[j] + q.k * (dx * ex + dz * ez); v -= 2 * Math.PI * Math.round(v / (2 * Math.PI)); NF.rp[j] = v; }
  }


  // ---------- the boat's own waves (the uniforms of WAKE_GLSL) ----------
  // The regime follows the Froude number Fr = v / sqrt(g L) with the hull's length from VESSELS: below about 0.4 a displacement hull
  // makes transverse and divergent waves and a stern wave that breaks near hull speed; a planing hull (Fr > 1) leaves mostly divergent
  // waves and a flat white wash. v is the boat's real speed (the scene runs faster than real time, the waves are drawn for the real speed).
  const WK = {u0:new Float64Array(4), u1:new Float32Array(4), u2:new Float32Array(4), u3:new Float32Array(4), u4:new Float32Array([1, 30, 0, 0]), Fr:0, T:new Float64Array(14), D:new Float64Array(4), E:new Float32Array(4), Ed:0, F:new Float32Array(4), G:new Float32Array([3, 3, 1.1, 0]), Hs:new Float32Array([52.25, 40.5, 0, 0]), mv:0, wy:null, R:new Float32Array(4), B:new Float32Array(4), S:new Float32Array(4), H:[], astern:false};
  // the source's track (WAKE_GLSL uWkT): where the pattern's source (the stern going ahead, the bow going astern) has been, a point each
  // 1.5 m it moves over the ground, and from it the seven points ds apart along the way back (straight on past its end)
  function wakeTrack(x, z, fx, fz, ds){
    const H = WK.H, last = H[H.length - 1];
    // (a jump of 300 m, or back against her way by 5 m, is a teleport (leaving port, the matrix's states), not a track: the old
    // points would lie along the new centreline and the wake's frame would pick the wrong of two overlapping pieces)
    if (!last || Math.hypot(x - last[0], z - last[1]) > 300 || (x - last[0]) * fx + (z - last[1]) * fz < -5 || WK.flip){ H.length = 0; H.push([x, z]); WK.flip = false; }
    else if (Math.hypot(x - last[0], z - last[1]) > 1.5){ H.push([x, z]); if (H.length > 400) H.splice(0, H.length - 400); }
    let k = H.length - 1, px = x, pz = z, acc = 0;
    for (let j = 0; j < 7; j++){
      let need = ds;
      while (need > 0){
        const q = k >= 0 ? H[k] : null;
        if (!q){ px -= fx * need; pz -= fz * need; need = 0; break; }   // past the track's end: straight on back
        const d = Math.hypot(q[0] - px, q[1] - pz);
        if (d >= need){ px += (q[0] - px) * need / d; pz += (q[1] - pz) * need / d; need = 0; } else { px = q[0]; pz = q[1]; need -= d; k--; }
      }
      WK.T[j * 2] = px; WK.T[j * 2 + 1] = pz; acc += ds;
    }
    WK.S[0] = ds; WK.S[1] = 1;
  }
  // the track's points for a shader whose frame is the world less (ox, oz)
  const WKT4 = new Float32Array(16);
  function wakeTU(u, ox, oz){ if (u.uWkT == null) return; for (let j = 0; j < 7; j++){ WKT4[j * 2] = WK.T[j * 2] - ox; WKT4[j * 2 + 1] = WK.T[j * 2 + 1] - oz; } WKT4[14] = WKT4[12]; WKT4[15] = WKT4[13]; gl.uniform4fv(u.uWkT, WKT4); gl.uniform4fv(u.uWkS, WK.S); if (u.uWkD != null){ gl.uniform4f(u.uWkD, WK.D[0] - ox, WK.D[1] - oz, WK.D[2], WK.D[3]); gl.uniform4fv(u.uWkE, WK.E); } if (u.uWkF != null){ gl.uniform4fv(u.uWkF, WK.F); gl.uniform4fv(u.uWkG, WK.G); gl.uniform4fv(u.uWkH, WK.Hs); } if (u.uWkR != null) gl.uniform4fv(u.uWkR, WK.R); if (u.uWkB != null) gl.uniform4fv(u.uWkB, WK.B); }
  // the water a slow hull leaves (core slowWater): the lane behind her and the eddies by her trailing side, eased in and out over a
  // couple of seconds; its way is kept while it fades (it follows her middle), so it does not swing round with the last minute's way
  // (WK.D: her middle and her way in the world; WK.E: how plain, its half width, its length, her middle to her trailing side)
  function slowStep(VG, way, dtw){
    const fx = Math.sin(bv.head), fz = -Math.cos(bv.head), sw = slowWater({len:(VG.stern - VG.bow) || BOAT.len, beam:VG.beam || BOAT.beam}, way, way ? way.dx * fx + way.dy * fz : 1), k = 1 - Math.exp(-dtw * 1.5);
    const zc = ((VG.bow || -2.2) + (VG.stern || 3.1)) / 2; WK.D[0] = bv.x - fx * zc; WK.D[1] = bv.z - fz * zc;   // (her middle, every frame; the slick, the eddies and restStep reckon from it)
    if (way && sw.str > 0){ WK.D[2] = way.dx; WK.D[3] = way.dy; WK.E[1] = sw.hw; WK.E[2] = sw.len; WK.E[3] = sw.hb; WK.ek = sw.eddy / sw.str; }
    WK.E[0] += (sw.str - WK.E[0]) * k; if (WK.E[0] < 0.002) WK.E[0] = 0; WK.Ed = WK.E[0] * (WK.ek || 0);
  }
  // her waterline from the model (Magnus 13.12.2026: on the trebåt the line stood a metre out past the stem and the sternpost and off
  // her sides, as GEO's ends and beam are the gunwale's): where the model's triangles cross a level (all of them: the rudder, the tiller and the outboard are parts of their own, and what
  // stands inside her lies inside the line; the paint zones do not tell, as the trebåt's planking is not her hull's zone),
  // on the near model, the one drawn when she is close (the far one, lod1, has the trebåt's stern 40 cm longer and leaner), at WLN levels 5 cm apart from 0.4 m
  // under her origin. The model is read once per type, each level fitted when first asked (below)
  const WLN = 15, WLINE = {};
  function wlOf(type){
    if (WLINE[type]) return WLINE[type];
    let G = null, P = null, n = 0;
    try { G = typeof glbHas === 'function' && glbHas(type) ? glbLoad(type) : null; const m = G ? null : vesselModel(type); P = G ? glbPeek(G, 'lod0') || glbPeek(G, 'lodm') || glbPeek(G, 'lod1') : m && m.o; n = G ? P && P.p.length : m && m.hullN; } catch (e){ return null; }
    if (!P || !n) return null;
    const p = P.p, lv = []; for (let k = 0; k < WLN; k++) lv.push([]);
    for (let v = 0; v * 3 + 9 <= n; v += 3){
      for (let e = 0; e < 3; e++){ const i = (v + e) * 3, j = (v + (e + 1) % 3) * 3, ya = p[i + 1], yb = p[j + 1]; if (ya === yb) continue;
        const k0 = Math.max(0, Math.ceil((Math.min(ya, yb) + 0.4) / 0.05 - 1e-9)), k1 = Math.min(WLN - 1, Math.floor((Math.max(ya, yb) + 0.4) / 0.05));
        for (let k = k0; k <= k1; k++){ const t = (-0.4 + 0.05 * k - ya) / (yb - ya); lv[k].push(p[i] + t * (p[j] - p[i]), p[i + 2] + t * (p[j + 2] - p[i + 2])); } } }
    // her half beam along her in 48 slices; the widest is her middle here (zc, not halfway between the ends), and each end is fitted as
    // hb ((1 - k)(1 - t^p)^q + k), t from the widest point (0) to the stem or the stern (1), k the end's own width (the last slice's: 0
    // for a stem or a sternpost, most of the beam for a transom): the trebåt's long lean ends, a sjark's full quarters and a transom alike
    // (Magnus 13.12.2026: one bow curve for all left the line off the trebåt's ends). err: the worst miss outside her, in metres (tests)
    // (fitted only for the level she floats at, when first asked: a coarse search and a fine one round its best, some 2 ms; a miss outside
    // her counts four times one inside, as foam off her shows in open water and foam under her is hidden: the big hulls' shoulders do
    // not fit two numbers, and they then lie 10-20 cm inside rather than out)
    const NB = 48, shp = (t, pe, qe, k) => (1 - k) * Math.pow(Math.max(1 - Math.pow(t, pe), 0), qe) + k, err = (S, hb, pe, qe, k) => { let e = 0; for (const [t, w] of S){ const d = w - hb * shp(t, pe, qe, k); e += d < 0 ? 4 * d * d : d * d; } return e; };
    const fit = (S, hb, k) => { let b = [2, 0.5, 1e9];
      for (let pe = 1; pe <= 16.01; pe += 0.5) for (let qe = 0.2; qe <= 1.61; qe += 0.1){ const e = err(S, hb, pe, qe, k); if (e < b[2]) b = [pe, qe, e]; }
      const [p0, q0] = b; for (let pe = p0 - 0.4; pe <= p0 + 0.41; pe += 0.05) for (let qe = q0 - 0.08; qe <= q0 + 0.081; qe += 0.02){ if (pe < 0.5 || qe < 0.1) continue; const e = err(S, hb, pe, qe, k); if (e < b[2]) b = [pe, qe, e]; }
      return b; };
    const one = q => { if (q.length < 16) return null; let z0 = 1e9, z1 = -1e9;
      for (let k = 0; k < q.length; k += 2){ z0 = Math.min(z0, q[k + 1]); z1 = Math.max(z1, q[k + 1]); }
      const L = z1 - z0, W = new Float64Array(NB).fill(-1); if (L < 1) return null;
      for (let k = 0; k < q.length; k += 2){ const i = Math.min(NB - 1, Math.floor((q[k + 1] - z0) / L * NB)); W[i] = Math.max(W[i], Math.abs(q[k])); }
      // (her beam and middle from the slices inside her ends: the skiff's transom has a lip 20 cm wider than her at -0.1 m, and taken as
      // her beam it set the curve that much wide of her all along)
      let hb = 0; for (let i = 1; i < NB - 1; i++) hb = Math.max(hb, W[i]);
      let s0 = 0, sn = 0; for (let i = 1; i < NB - 1; i++) if (W[i] > 0.985 * hb){ s0 += i; sn++; } const im = Math.round(s0 / sn); let zc = z0 + (s0 / sn + 0.5) / NB * L;
      // (her ends: out from the widest point to the last slice still 15 % of her beam wide; a stem or a sternpost run on thin past the
      // hull (the trebåt's 0.5 m at 4 cm), and an outboard's bracket stands off a snekke's stern past a gap: counted in, they stretched
      // the curve 15 to 50 cm wide of her)
      let i0 = im, i1 = im; while (i0 > 0 && W[i0 - 1] >= 0.15 * hb) i0--; while (i1 < NB - 1 && W[i1 + 1] >= 0.15 * hb) i1++;
      // (a skiff is widest at her transom: her middle then stands 30 cm in from it)
      const za = z0 + i0 / NB * L, zb = z0 + (i1 + 1) / NB * L; zc = clamp(zc, za + 0.31, zb - 0.31); const Lb = zc - za, Ls = zb - zc;
      if (hb < 0.2 || Lb < 0.3 || Ls < 0.3) return null;
      const B = [[0, hb]], St = [[0, hb]];
      for (let i = i0; i <= i1; i++){ const z = z0 + (i + 0.5) / NB * L; if (z < zc) B.push([(zc - z) / Lb, W[i]]); else St.push([(z - zc) / Ls, W[i]]); }
      const kb = clamp(W[i0] / hb, 0, 0.95), ks = clamp(W[i1] / hb, 0, 0.95), fb = fit(B, hb, kb), fs = fit(St, hb, ks); let worst = 0;
      for (const [S, f, k] of [[B, fb, kb], [St, fs, ks]]) for (const [t, w] of S) worst = Math.max(worst, hb * shp(t, f[0], f[1], k) - w);
      return {zc, Lb, Ls, hb, pb:fb[0], qb:fb[1], ps:fs[0], qs:fs[1], kb, ks, err:worst}; };
    const done = []; return WLINE[type] = k => done[k] !== undefined ? done[k] : (done[k] = one(lv[k]));
  }
  // the water by a hull that lies still or barely moves (Magnus 13.12.2026: «it doesnt look like the boat is just sat on top of the
  // water»): a broken white line where the sea meets her sides, and small rings run out as she heaves, rolls and pitches. uWkF: her
  // heading (x, z), the rings' slope and the line's strength; uWkG and uWkH her waterline (wlOf: its lengths, half beam and the two ends'
  // shapes) at the level the sea stands on her (the hull's rest under the section model, HSEA.X.y; else 6 cm under her origin, as
  // 16-motion.js floats her), its middle in uWkD (x, y). Both give way to the hull's own foam and the Kelvin wake from 0.8 to 2 m/s through
  // the water, and to nothing as she dries out on a slip
  function restStep(VG, vw, dtw){
    // (her mean draft: X.y rises and falls with her on the waves, the hull with the surface, so it is followed over some 20 s; a new
    // boat, and the section model built anew for her a frame later, start at her own, kept within -0.2 to 0.1 m as a snap may land on a
    // crest or in a trough. Followed over 2 s, the plastsjark's line shrank to her keel's width in a 2 m sea)
    const ty = vtype(), yw = HSEA.on && HSEA.X ? clamp(-HSEA.X.y, -0.2, 0.1) : -0.06; const X = HSEA.on ? HSEA.X : null; WK.wy = WK.wy == null || WK.wt !== ty || WK.wx !== X ? yw : WK.wy + (yw - WK.wy) * (1 - Math.exp(-dtw * 0.05)); WK.wt = ty; WK.wx = X;
    const at = wlOf(ty), k0 = clamp(Math.round((WK.wy + 0.4) / 0.05), 0, WLN - 1); let Wl = null; for (let j = 0; at && !Wl && j < WLN; j++) Wl = (k0 + j < WLN && at(k0 + j)) || (k0 - j >= 0 && at(k0 - j)) || null;
    const fx = Math.sin(bv.head), fz = -Math.cos(bv.head);
    // (a level with no line of its own, below a skiff's chine, takes the nearest one that has)
    // (uWkG: from her widest point to the stem and to the stern, her half beam, and the ends' own widths packed (the bow's in hundredths,
    // the stern's as the fraction); uWkH the bow's (p, q) and the stern's packed (p in twentieths, q / 2 as the fraction), and how far
    // her widest point lies astern of the middle the slick uses (uWkD, slowStep); with no model measured, GEO's ends and beam, a fine bow
    // and a full stern as before. Moving uWkD to her widest point instead shifted the slick and the eddies sideways when she drifts beam on)
    const pk = (pe, qe) => Math.round(pe * 20) + qe / 2, zm = ((VG.bow || -2.2) + (VG.stern || 3.1)) / 2;
    WK.wl = Wl; if (Wl){ WK.G[0] = Wl.Lb; WK.G[1] = Wl.Ls; WK.G[2] = Wl.hb; WK.G[3] = Math.floor(Wl.kb * 100) + Wl.ks * 0.999; WK.Hs[0] = pk(Wl.pb, Wl.qb); WK.Hs[1] = pk(Wl.ps, Wl.qs); WK.Hs[2] = Wl.zc - zm; }
    else { WK.G[0] = WK.G[1] = ((VG.stern - VG.bow) || 6) / 2; WK.G[2] = (VG.beam || 2.4) / 2; WK.G[3] = 0.6; WK.Hs[0] = pk(2.6, 0.5); WK.Hs[1] = pk(2, 1); WK.Hs[2] = 0; }
    const hb = WK.G[2], m = Math.hypot(bv.vy || 0, (bv.vr || 0) * hb, (bv.vp || 0) * 0.5 * (WK.G[0] + WK.G[1])); WK.mv += (m - WK.mv) * (1 - Math.exp(-dtw * 2));
    const c = (1 - sstep(0.8, 2, vw)) * (1 - clamp(bv.dry || 0, 0, 1));
    // (the rings and the line have a floor: on calm water by a quay she still stirs it, Magnus 13.12.2026)
    WK.F[0] = fx; WK.F[1] = fz; WK.F[2] = c * clamp(0.07 + 0.5 * WK.mv, 0, 0.25); WK.F[3] = c * clamp(0.3 + 1.0 * WK.mv, 0, 0.8);
  }
  function updateWake(){
    // the boat's speed through the water from the simulation (the drawn speed also catches up on lag, which is not the hull's speed)
    // (under the manoeuvring model, by hand: its speed through the water, ahead or astern)
    // (otherwise her way through the water from the minute's move, core hullWay (Magnus 10.12.2026): setting and hauling along the
    // string, and the engine's run back up over the ground, drew no wake. Off a route the wake eases off as she coasts to a stop, as
    // the hull's own way does in 16-motion.js, instead of going out in one frame)
    const VG = GEO(vtype()), b = S.boat, dl = typeof dynLive === 'function' && dynLive(), sail = b.status === 'sailing', way = !dl && !sail ? hullWay(b) : null, Lb = BOAT.len || 6;
    const tw = performance.now() / 1000, dtw = clamp(tw - (WK.tw || tw), 0, 0.5); WK.tw = tw;
    let kn = dl ? Math.abs(b.dyn.u || 0) / 0.5144 : sail ? Math.abs(b.v || 0) : way && way.eng ? way.v / 0.5144 : 0;
    // (only where she lies and drifts, and not across a jump: into port, a teleport or another boat the wake stops at once, as before)
    const cp = WK.cp, jump = !cp || Math.hypot(bv.x - cp[0], bv.z - cp[1]) > 300; WK.cp = [bv.x, bv.z];
    if (!dl && !sail && !jump && ['fishing', 'idle', 'adrift'].includes(b.status)) kn = Math.max(kn, (WK.knW || 0) * Math.exp(-dtw * 1.2)); WK.knW = kn;
    slowStep(VG, way, dtw); restStep(VG, Math.max(kn * 0.5144, way ? way.v : 0), dtw);
    const WP = wakeProfile(BOAT, kn, {hs:Math.hypot(WV.hs || 0, WV.swHs || 0), wind:WV.W || 0}, {lvl:QUAL.lvl}, kn * 0.5144 * Math.abs(bv.yr || 0) / Math.max(bv.spd || 0, 0.1)), v = WP.v, Fr = WP.Fr; WK.Fr = Fr; WK.kn = kn; WK.P = WP;
    // (5.20x: how much foam and spray the bow throws for the speed the water passes her on the screen, bowFoam in 01-shaders.js and
    // drawEffects: nothing at a real boat's pace, by hand; a sjark at 7 knots under the game's clock a quarter, 20 knots and over most of it)
    WK.bowG = NF.on || v < 0.8 ? 0 : 0.85 * sstep(10, 45, bv.spd || 0);
    if (v < 0.8){ WK.u3[3] = 0; WK.pf = 0; return; }
    const fx = Math.sin(bv.head), fz = -Math.cos(bv.head), k0 = WP.k0, lam = WP.lam, A = WP.A;
    // how far astern the pattern is drawn: some 18 lengths, 60 to 350 m (a Kelvin wake is seen hundreds of metres astern; it was 40 to
    // 120 m); it follows the track (wakeTrack), so a turn shortens it less than when it was straight (then it ended where it left the
    // track by a few metres)
    const R = bv.spd / Math.max(Math.abs(bv.yr || 0), 1e-3), smax = Math.min(clamp(18 * Lb, 60, 350), 3 * Math.sqrt(6 * R) + 20);
    // on the plane the forebody is out of the water and the bow wave with it: the spray sheet from the root amidships takes over (the
    // foam map's wings, the spray in drawEffects). WK.pf: how far up on the plane, 0 for a displacement hull at any speed
    const pf = WP.pf; WK.pf = pf;
    const Ab = WP.Ab;
    // going astern (the way over the ground against the heading) the pattern comes off the bow and lies ahead of her, along the way she backed
    // (from her own way over the ground between frames: under the manoeuvring model the course is drawn as the heading)
    const lp = WK.lp || [bv.x, bv.z], mx = bv.x - lp[0], mz = bv.z - lp[1]; WK.lp = [bv.x, bv.z];
    const mv = Math.hypot(mx, mz); if (mv > 0.02 && mv < 50) WK.ad = (WK.ad || 0) * 0.8 + ((mx * fx + mz * fz) / mv) * 0.2;
    const ast = (WK.ad || 0) < -0.3; if (ast !== WK.astern){ WK.astern = ast; WK.flip = true; }
    const ux = ast ? -fx : fx, uz = ast ? -fz : fz, sx0 = ast ? bv.x - fx * VG.bow : bv.x - fx * VG.stern, sz0 = ast ? bv.z - fz * VG.bow : bv.z - fz * VG.stern;
    // (#461) the pattern's axis is the way the stern moves, from her own track half a length back, not her heading: in a turn the
    // two differ by the drift, and the hull's frame and the track's frame (wakeTrack) drew a dark lens and loops where they met
    let cx = ux, cz = uz;
    if (!ast){ const H = WK.H, need = Math.max(3, 0.5 * Lb); let k = H.length - 1, d = 0;
      while (k >= 0 && (d = Math.hypot(sx0 - H[k][0], sz0 - H[k][1])) < need) k--;
      if (k >= 0 && d < 3 * need){ const tx = (sx0 - H[k][0]) / d, tz = (sz0 - H[k][1]) / d; if (tx * ux + tz * uz > 0.5){ cx = tx; cz = tz; } } }
    WK.u0.set([sx0, sz0, cx, cz]); WK.S[2] = (performance.now() / 1000) % 6283.19; WK.S[3] = WP.jitter; WK.u1.set([k0, A, WP.trans, smax]); WK.u2.set([VG.stern - VG.bow, Ab, (VG.beam || 2.4) / 2, Fr]);
    wakeTrack(sx0, sz0, cx, cz, Math.max(2, Math.min((smax + 10) / 7, 0.4 * R)));   // (finer in a tight turn, so the track bends by the stern)
    // (R.w: the angle from the course to her heading, for the hull's own frame, wkHull)
    WK.B.set([WP.bowSys, WP.strip, 0, 0]);
    WK.R.set([WP.turn, 0.8 * WP.turn, WP.turn, Math.atan2(WK.u0[2] * uz - WK.u0[3] * ux, WK.u0[2] * ux + WK.u0[3] * uz)]); WK.u3.set([WP.bowBreak, WP.armBreak, sstep(2.5, 5, lam / (2 * HALF / NP)), 1]); WK.u4.set([WP.slopeGain, Math.min(0.5, Lb / R) * Math.sign(bv.yr || 0), ast ? 0 : WP.streakLen, pf]);   // (y: the drift in a turn, + when its outer side is the frame's +q)
  }
  // the long wake waves as the vertex shader lifts them (for what lies on the water, like the foam trail)
  function wakeHFast(x, z){
    const wa = WK.u3[2]; if (WK.u3[3] < 0.5 || wa <= 0) return 0;
    const rx = x - WK.u0[0], rz = z - WK.u0[1], s = -(rx * WK.u0[2] + rz * WK.u0[3]), L = WK.u2[0], k = WK.u1[0], wm = WK.S[3] * Math.min(0.4 + 0.02 * Math.max(s, 0), 4), t = WK.S[2];
    const q = Math.max(Math.abs(rx * WK.u0[3] - rz * WK.u0[2]) + wm * (0.4 * Math.sin(0.071 * s + 0.35 * t) + 0.3 * Math.sin(0.173 * s - 0.6 * t + 1.7) + 0.2 * Math.sin(0.41 * s + 1.1 * t + 0.4) + 0.1 * Math.sin(0.97 * s - 1.7 * t + 2.2)), 0);   // (wkWarp)
    if (s <= 0 || s > WK.u1[3] || q > s * 0.42 + L * 0.6 + 7) return 0;
    const edge = 1 - sstep(s * 0.42 + L * 0.6 + 4, s * 0.42 + L * 0.6 + 7, q);   // (as wakeHq: a soft edge, not a cut)
    // as wakeH (01-shaders.js): the Kelvin pattern by stationary phase, the two waves and the cusp, along a straight line astern
    const far = 1 - sstep(WK.u1[3] * 0.55, WK.u1[3], s), a = WK.u1[1] * (1 - 0.7 * WK.R[2]) * far * sstep(0, 1.2, s) * (1 - 0.6 * WK.S[3] * (0.5 + 0.3 * Math.sin(0.047 * s + 2 * Math.sin(0.019 * s) - 0.2 * WK.S[2]) + 0.2 * Math.sin(0.23 * s + 0.7 * WK.S[2] + 1.1))) * (1 + WK.S[3] * (0.25 + 0.75 * sstep(-0.2, 0.6, Math.sin(0.55 * s + 2.5 * Math.sin(0.12 * s) + 0.9 * Math.sin(0.31 * q) - 0.4 * WK.S[2])) - 1));   // (no step at the stern)
    const qn = q * 0.3536 / Math.min(0.3536, Math.tan(0.2 / Math.max(WK.u2[3], 0.2))), d2 = s * s - 8 * qn * qn, sq = Math.sqrt(Math.max(d2, 0)), qq = Math.max(qn, 1e-3);
    const tt = (s - sq) / (4 * qq), td = (s + sq) / (4 * qq), pt = k * Math.sqrt(1 + tt * tt) * (s + qn * tt), pd = k * Math.sqrt(1 + td * td) * (s + qn * td);
    const cb = Math.pow(s * s / (Math.max(d2, 0) + 0.8 * s * s), 0.25), ow = d2 < 0 ? Math.exp(d2 / (0.35 * s * s + 30)) : 1;
    // (and the bow's own diverging system on a long hull at speed, WK.B[0], as wakeHq's: it reaches 0.6 a on the pelagisk)
    const sb = s + L, d2b = sb * sb - 8 * qn * qn, tdb = (sb + Math.sqrt(Math.max(d2b, 0))) / (4 * qq), pdb = k * Math.sqrt(1 + tdb * tdb) * (sb + qn * tdb) + 1.3;
    const bw = WK.B[0] > 0 ? WK.B[0] * 0.6 * a * Math.pow(1 + sb / L, -0.333) * Math.cos(pdb) * Math.pow(sb * sb / (Math.max(d2b, 0) + 0.8 * sb * sb), 0.25) * (d2b < 0 ? Math.exp(d2b / (0.35 * sb * sb + 30)) : 1) * (1 - sstep(0.9, 1.3, tdb)) * 0.5 : 0;
    return (WK.u1[2] * a / Math.sqrt(1 + s / L) * Math.cos(pt) * cb * ow * 0.6 + a * Math.pow(1 + s / L, -0.333) * Math.cos(pd) * cb * ow * (1 - sstep(0.9, 1.3, td)) * 0.5 + bw) * wa * edge;
  }


  // ---------- the foam map: the foam the boat and the sea leave in the water (Fysikk 4, F1, 27.10.2026) ----------
  // The sea's foam used to be only what each frame made: the crests over the threshold and the wake breaking by the hull, and the trail
  // two thin strips (TRAIL, 24-cinema.js). In the water foam stays: the wash a hull leaves is white for tens of seconds and hundreds of
  // metres, and a crest's foam lies and streaks downwind (the chillboats videos Jonas showed 27.10.2026, docs/planer/fysikk-4-sjo-og-skrog.md).
  // So a map of it: two textures (ping-pong) of FOAM.N texels over FOAM.M metres round the boat in the water's frame (Pb = P - NF.D, the
  // frame the short sea and the foam's mottle ride in, 5.20b; so the wake is left behind at her real speed through the water, not the
  // screen's 6x). Every frame foamStep draws the old map into the new one shifted by the whole texels the window has moved (nothing blurs,
  // 8 bits hold it), rolls the birth windows, and FOAM_FS adds the foam made this frame; the sea shader reads it (foamBind, unit 7) and
  // ages it as exp(-age / tau). «#foam0» in the address turns it off (the sea as before, for the comparison); it is off too on the lite
  // and the basic sea, on the low quality (the far shader draws the near sea there), and when no framebuffer can be made.
  // How long the wake's foam lasts follows the boat (Magnus 07.12.2026: «Should differ between boats based on length, width,
  // displacement»): the air a hull and her screw drive down rises out in a time that grows with how deep it went, so with the draft,
  // and a planing hull throws far more of it. T, the sea's seconds to gone (20 s for the trebat's 0.62 m, start values). Under way the
  // foam lies still in the world, which she crosses at the game's clock (rate), so its life on the screen is T / rate and the trail
  // her speed times T, as on the real sea (14 s for every boat drew hundreds of metres of white behind the trebat at 5 knots); lying
  // still, nothing is stretched and the foam (a slam's, the wash) keeps T itself: rate is the caller's, 1 at rest. 2.81 = ln(1 / 0.06),
  // the amount where the trail's foam is gone; at most 12 s on the screen, under the 12.5 s a roll of the birth window keeps ((0.95 - 128/255) · win[0]).
  const wakeFoamTau = (draft, pf, rate) => Math.min(12, 20 * Math.sqrt(Math.max(draft || 0.62, 0.2) / 0.62) * (1 + pf) / Math.max(rate, 1)) / 2.81;
  const FOAM = {on:!/foam0/.test(location.hash) && !PGFX.off.foam, ok:false, N:0, M:600, tex:[null, null], fb:[null, null], r:0, ox:0, oz:0, t0:[0, 0], win:[28, 32], tau:[1.2, 6], now:[0, 0], prog:null, pB:null, fresh:true, why:'', ms:0, sh:[0, 0], n:0, G:[0, 0], C:[0, 0], gs:[0, 0], cur:{x:0, y:0}, curT:-1e9, Cw:[0, 0], CwT:[0, 0], cs:[0, 0], spq:new Float32Array(256), spc:0, spl:new Float32Array(16), spv:null, spn:0};
  FOAM.spv = [0, 1, 2, 3].map(k => FOAM.spl.subarray(k * 4, k * 4 + 4));   // (the four patches' views, made once)
  const foamLive = () => FOAM.on && FOAM.ok;
  const foamSize = () => QUAL.lvl >= 2 ? 1024 : 512;
  function foamFree(){ for (let k = 0; k < 2; k++){ if (FOAM.fb[k]) gl.deleteFramebuffer(FOAM.fb[k]); if (FOAM.tex[k]) gl.deleteTexture(FOAM.tex[k]); FOAM.fb[k] = FOAM.tex[k] = null; } if (FOAM.lace) gl.deleteTexture(FOAM.lace); FOAM.lace = null; FOAM.ok = false; }
  // the foam's lace (#461, 08.12.2026): a tileable cellular (Worley) texture made once. Foam is a raft of bubbles that drains into the
  // borders between them, so as it ages the cells open from their middles and the borders stay: R the distance to the nearest border
  // (F2 - F1, 0 on it), G the distance to the cell's point (F1), B the cell's own random, A noise to dither the edge. Read by the sea
  // shader at two scales and thresholded by the foam's coverage (Crest; Yingst, Alford and Parberry 2011); the ridged value noise it
  // replaces drew worms, not cells (the scoring against the reference photos, 08.12.2026)
  let LACE_PX = null;
  function laceBake(N, C){
    const px = new Uint8Array(N * N * 4), cs = N / C, pts = new Float32Array(C * C * 3);
    let h = 0x9e3779b9; const rnd = () => { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return (h >>> 0) / 4294967296; };
    for (let i = 0; i < C * C; i++){ pts[i * 3] = 0.12 + 0.76 * rnd(); pts[i * 3 + 1] = 0.12 + 0.76 * rnd(); pts[i * 3 + 2] = rnd(); }
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++){
      const fx = (x + 0.5) / cs, fy = (y + 0.5) / cs, cx = Math.floor(fx), cy = Math.floor(fy); let d1 = 9, d2 = 9, r1 = 0;
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++){
        const gx = cx + i, gy = cy + j, k = ((gy + C) % C) * C + ((gx + C) % C), dx = gx + pts[k * 3] - fx, dy = gy + pts[k * 3 + 1] - fy, d = Math.sqrt(dx * dx + dy * dy);
        if (d < d1){ d2 = d1; d1 = d; r1 = pts[k * 3 + 2]; } else if (d < d2) d2 = d;
      }
      const o = (y * N + x) * 4; px[o] = Math.min(255, (d2 - d1) * 2 * 255); px[o + 1] = Math.min(255, d1 * 255); px[o + 2] = r1 * 255; px[o + 3] = rnd() * 255;
    }
    return px;
  }
  function laceTex(){
    LACE_PX = LACE_PX || laceBake(256, 16);
    const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 256, 0, gl.RGBA, gl.UNSIGNED_BYTE, LACE_PX);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.generateMipmap(gl.TEXTURE_2D);
    return tx;
  }
  function foamInit(){
    foamFree(); if (!FOAM.on || !PS || PS.basic || (PS.lite && !PS.mid)) return;   // (the middle sea on level 1 has the foam: its fragment shader is the full one)
    // (the lace is on unit 11, foamBind; WebGL 1 promises only 8 units, and on a device with fewer than 12 the bind would land on the
    // foam map's own unit: such a device keeps the old strips in drawEffects, #461 kontroll 09.12.2026)
    if (gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS) < 12){ FOAM.why = 'under 12 teksturenheter'; FOAM.on = false; return; }
    try {
      if (!FOAM.prog) FOAM.prog = program(FOAM_VS, FOAM_FS, ['aXZ'], 'skumkart');
      const N = foamSize();
      for (let k = 0; k < 2; k++){
        const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, N, N, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tx, 0);
        const st = gl.checkFramebufferStatus(gl.FRAMEBUFFER); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
        FOAM.tex[k] = tx; FOAM.fb[k] = fb; if (st !== gl.FRAMEBUFFER_COMPLETE) throw new Error('rammebuffer ' + st);
      }
      FOAM.lace = laceTex(); FOAM.N = N; FOAM.ok = true; FOAM.fresh = true; FOAM.r = 0;
    } catch (e){ foamFree(); FOAM.why = String(e && e.message || e); FOAM.on = false; if (typeof cloudErr === 'function') cloudErr('3D skumkart av: ' + FOAM.why + ' · ' + GPU, 'view3d foam', ''); }
  }
  // the waves' phases and their groups' phases at the render origin (doubles, then wrapped), so the shaders work near zero
  // (B4: and the groups' offsets in the world's frame from the shared anchor and the world's clock, with the boat's own near-field
  // offsets: gp is the wind waves' grpW first offset, or the swell's whole group phase; gq the wind waves' second offset, 0 for the swell)
  function wavePh(){
    const ub = WV.ub.slice(), gp = new Float32Array(13), gq = new Float32Array(13), TAU = 2 * Math.PI, dT = WV.dT;
    for (let i = 0; i < 13; i++){ const c = WV.list[i]; if (!c) continue; const a = c.Dx * RO.x + c.Dz * RO.z, g = c.Dz * RO.x - c.Dx * RO.z;
      ub[i * 4 + 2] = (c.ph + c.k * a) % TAU;
      if (i < 10){ gp[i] = (0.09 * (c.k * a - 0.5 * c.om * dT) + WV.GU[i] + NF.gu[i]) % (2 * TAU); gq[i] = (0.19 * c.k * g + WV.GV[i] + NF.gv[i]) % (2 * TAU); }
      else gp[i] = (c.k * (0.083 * a + 0.041 * g) - 0.0415 * c.om * dT + WV.GS[i] - NF.gp[i]) % TAU; }
    return {ub, gp, gq};
  }

  // one frame of the map: the window after the boat, the birth windows rolled, the old map shifted in and this frame's foam added
  function foamStep(dt, t){
    if (!FOAM.on) return; if (FOAM.ok && foamSize() !== FOAM.N) foamInit(); if (!FOAM.ok || !WV.list.length){ FOAM.spc = 0; return; }   // (no landings kept for later)
    const t1 = performance.now(), N = FOAM.N, M = FOAM.M, px = M / N, Dx = NF.D[0], Dz = NF.D[1];
    // the window: the boat's place in the water's frame, the map's origin snapped to whole texels round it (a jump or the first frame clears it)
    const qx = bv.x - Dx, qz = bv.z - Dz, tx = qx - M / 2, tz = qz - M / 2;
    let sx = Math.round((tx - FOAM.ox) / px), sz = Math.round((tz - FOAM.oz) / px);
    if (FOAM.fresh || Math.abs(sx) >= N || Math.abs(sz) >= N){ FOAM.ox = tx; FOAM.oz = tz; sx = sz = N; FOAM.fresh = false; FOAM.pB = null; FOAM.t0[0] = FOAM.t0[1] = t; FOAM.G[0] = Dx; FOAM.G[1] = Dz; FOAM.C[0] = FOAM.C[1] = 0; }
    else { FOAM.ox += sx * px; FOAM.oz += sz * px; }
    // the wake's foam (r, g) lies still in the water where the boat made it, not in the near field's frame (it slid with the boat's way,
    // straight through a breakwater when she turned into a harbour, Jonas 29.10.2026): its frame is the map's plus G, kept within half a
    // texel of the near field's D by shifting its content by whole texels (gs) each frame; the water itself drifts with the current
    // (curAt, the tide's stream and the wind's drift, along the shore near land), at the rate it carries the boat (boatRate). FOAM_FS drops what drifts onto land.
    if (t - FOAM.curT > 0.5 && typeof curAt === 'function'){ try { FOAM.cur = curAt({x:bv.x / 1000, y:bv.z / 1000}, S.t / 60); } catch (e){ FOAM.cur = {x:0, y:0}; } FOAM.curT = t; }
    const rate = typeof boatRate === 'function' ? boatRate() : 6, cdx = (FOAM.cur.x || 0) * dt * rate, cdz = (FOAM.cur.y || 0) * dt * rate;
    FOAM.C[0] += cdx; FOAM.C[1] += cdz;
    for (let k = 0; k < 2; k++){ const d = (k ? Dz : Dx) - FOAM.G[k]; if (Math.abs(d) > 30000) FOAM.G[k] += Math.round(d / 65536) * 65536; }   // (nfStep folds D by 65 536 m)
    const gsx = Math.round((Dx - FOAM.G[0] - cdx) / px), gsz = Math.round((Dz - FOAM.G[1] - cdz) / px);
    FOAM.G[0] += gsx * px + cdx; FOAM.G[1] += gsz * px + cdz; FOAM.gs[0] = gsx; FOAM.gs[1] = gsz;
    // the whitecaps' foam (b, a) drifts downwind with the wind's drift on the water, some 3.5 % of the wind (F3), in real time as the
    // waves run: shifted by whole texels as the drift adds up (cs), and CwT is all it has drifted, the frame its grain is drawn in
    // and it lasts longer from bigger breakers (the decay time of whitecap foam grows with the breaking wave's scale, Callaghan, Deane
    // and Stokes 2013): tau 3 s in a fresh breeze to 7 s from a gale, so the small crests of 8 m/s leave short tails
    FOAM.tau[1] = FOAM.tauC || 3 + 4 * sstep(6, 20, env.wind || 0);   // (tauC: tests only, a long tail so SwiftShader's slow frames show it)
    // (eased over some 2 s: one tau ages the whole map, so a step, off the plane or stopping, would cut or stretch all the trail at once)
    { const v = WK.u3[3] > 0.5 ? (WK.kn || 0) * 0.5144 : 0, want = wakeFoamTau(BOAT.draft, WK.pf || 0, 1 + (rate - 1) * sstep(0.5, 2, v)) * (WK.P ? WK.P.foamLife : 1); FOAM.tau[0] += (want - FOAM.tau[0]) * Math.min(1, dt / 2); }
    const wdv = env.windDir || [0, 1], dv = 0.035 * (env.wind || 0) * Math.min(dt, 0.5);
    for (let k = 0; k < 2; k++){ FOAM.Cw[k] += wdv[k] * dv; const n = Math.round(FOAM.Cw[k] / px); FOAM.Cw[k] -= n * px; FOAM.cs[k] = n; FOAM.CwT[k] = (FOAM.CwT[k] + n * px) % 16384; }   // (the grain jumps once at the fold: some 4.5 hours at 1 m/s)
    // the birth windows roll on: by 128/255 of the window each time the frame's time passes 0.95 of it (a long frame may need several
    // rolls; the foam born before the rolled t0 is dropped, which only an age past half the window is); the clock set back clears
    const reb = [0, 0];
    for (let k = 0; k < 2; k++){ let f = (t - FOAM.t0[k]) / FOAM.win[k], n = 0; while (f > 0.95 && n < 4){ FOAM.t0[k] += FOAM.win[k] * 128 / 255; f = (t - FOAM.t0[k]) / FOAM.win[k]; n++; }
      if (f > 0.95 || f < 0){ reb[k] = 1; FOAM.t0[k] = t; f = 0; } else reb[k] = n * 128 / 255; FOAM.now[k] = f; }
    // the hull this frame and last, in the map's metres (the way she came since the last frame is swept; after a jump, just here)
    const VG = GEO(vtype()), fx = Math.sin(bv.head), fz = -Math.cos(bv.head), pb = FOAM.pB && Math.hypot(FOAM.pB[0] - qx, FOAM.pB[1] - qz) < 300 ? FOAM.pB : [qx, qz, fx, fz];
    const w = 1 - FOAM.r, P = FOAM.prog, u = P.u;
    gl.bindFramebuffer(gl.FRAMEBUFFER, FOAM.fb[w]); gl.viewport(0, 0, N, N); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.useProgram(P.p);
    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, FOAM.tex[FOAM.r]); gl.uniform1i(u.uPrev, 7);
    for (const L of [SSL.n, SSL.w]){ gl.activeTexture(gl.TEXTURE0 + L.unit); gl.bindTexture(gl.TEXTURE_2D, L.on ? L.tex : SSDUMMY); gl.uniform1i(L === SSL.n ? u.uSSTn : u.uSSTw, L.unit); gl.uniform4fv(L === SSL.n ? u.uSSN : u.uSSW, L.on ? [L.rect[0] - RO.x, L.rect[1] - RO.z, 1 / L.rect[2], 1] : [0, 0, 1, 0]); }
    gl.activeTexture(gl.TEXTURE0);
    gl.uniform2f(u.uShift, sx, sz); gl.uniform2f(u.uShiftG, sx === N ? 0 : gsx, sz === N ? 0 : gsz); if (u.uShiftC != null) gl.uniform2f(u.uShiftC, sx === N ? 0 : FOAM.cs[0], sz === N ? 0 : FOAM.cs[1]); gl.uniform2f(u.uFoamG, Dx - FOAM.G[0], Dz - FOAM.G[1]); gl.uniform1f(u.uN, N); gl.uniform2f(u.uRebase, reb[0], reb[1]);
    // the land the wake's foam may not lie on: the shore texture (buildLandMask, the foreshore's height), as the sea shader reads it
    const lon = !!(LMTEX && LMON && LRECT); gl.uniform1f(u.uLSOn, lon ? 1 : 0); gl.uniform1f(u.uTideL, env.tide || 0);
    // (the sampler is always on unit 6, a stand-in when the shore is not in: left on unit 0 it read the map being drawn, GL error 1282)
    gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, lon ? LMTEX : SSDUMMY); gl.uniform1i(u.uLandS, 6); gl.activeTexture(gl.TEXTURE0);
    if (lon) gl.uniform4fv(u.uLRect, [LRECT[0] - RO.x, LRECT[1] - RO.z, LRECT[2], LRECT[3]]);
    gl.uniform4fv(u.uFoamRect, [FOAM.ox - RO.x, FOAM.oz - RO.z, 1 / M, M]); gl.uniform4fv(u.uFoamT, [FOAM.now[0], FOAM.win[0], FOAM.tau[0], 0]); gl.uniform4fv(u.uFoamTc, [FOAM.now[1], FOAM.win[1], FOAM.tau[1], 0]);
    gl.uniform1f(u.uTime, t); gl.uniform2f(u.uNFD, Dx, Dz); gl.uniform1f(u.uWind, env.seaWind || env.wind || 0); gl.uniform2fv(u.uWindDir, env.windDir || [0, 1]);
    gl.uniform4fv(u.uSea, [WV.C, WV.cap, WV.lnFcap, WV.swHs]); gl.uniform4fv(u.uSea2, [WV.dot, WV.steep, ssBlend(SSL.n), ssBlend(SSL.w)]); gl.uniform4fv(u.uLocal, WV.loc);
    if (u.uSeaK != null) gl.uniform2f(u.uSeaK, WV.KO, WV.KY);
    if (typeof fftBind === 'function') fftBind(u, [bv.x, 0, bv.z]);   // (B3: the tiles for the crests that break)
    const ph = wavePh(); gl.uniform4fv(u.uWa, WV.ua); gl.uniform4fv(u.uWb, ph.ub); gl.uniform1fv(u.uGp, ph.gp); gl.uniform1fv(u.uNFp, new Float32Array(NF.ph)); gl.uniform1fv(u.uNFg, ph.gq); brvSet(u);
    gl.uniform4fv(u.uWk0, [WK.u0[0] - Dx - FOAM.ox, WK.u0[1] - Dz - FOAM.oz, WK.u0[2], WK.u0[3]]); gl.uniform4fv(u.uWk1, WK.u1); gl.uniform4fv(u.uWk2, WK.u2); gl.uniform4fv(u.uWk3, WK.u3); if (u.uWk4 != null) gl.uniform4fv(u.uWk4, WK.u4); wakeTU(u, Dx + FOAM.ox, Dz + FOAM.oz);
    gl.uniform4f(u.uFB, pb[0] - FOAM.ox, pb[1] - FOAM.oz, qx - FOAM.ox, qz - FOAM.oz); gl.uniform4f(u.uFH, pb[2], pb[3], fx, fz);
    foamSplash(Dx, Dz); if (u.uSp0 != null){ const V = FOAM.spv; gl.uniform4fv(u.uSp0, V[0]); gl.uniform4fv(u.uSp1, V[1]); gl.uniform4fv(u.uSp2, V[2]); gl.uniform4fv(u.uSp3, V[3]); }
    gl.uniform4f(u.uHull, (VG.stern - VG.bow) || 6, (VG.beam || 2.4) / 2, -(VG.bow || -2.2), VG.stern || 3.1); gl.uniform4f(u.uFSp, (WK.kn || 0) * 0.5144, WK.Fr || 0, BOAT.planing ? 1 : 0, dt); if (u.uBowG != null) gl.uniform1f(u.uBowG, WK.bowG || 0); if (u.uWkEd != null) gl.uniform1f(u.uWkEd, WK.Ed || 0);
    attr(0, SKYQ, 2); gl.drawArrays(gl.TRIANGLES, 0, 6);
    foamNPC(qx, qz, Dx, Dz, Dx - FOAM.G[0], Dz - FOAM.G[1]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); FOAM.r = w; FOAM.pB = [qx, qz, fx, fz]; FOAM.ms = FOAM.ms * 0.9 + (performance.now() - t1) * 0.1; FOAM.sh = [sx, sz]; FOAM.n++;
    if (FOAM.log && FOAM.log.length < 400){   // (a trace for the tests: G3._debug.foam.log = []; counts the foam in a 64 x 64 block round the boat and its distinct births)
      const i = Math.max(0, Math.min(N - 64, Math.floor((qx - FOAM.ox) / px) - 32)), j = Math.max(0, Math.min(N - 64, Math.floor((qz - FOAM.oz) / px) - 32)), b4 = new Uint8Array(64 * 64 * 4);
      gl.bindFramebuffer(gl.FRAMEBUFFER, FOAM.fb[FOAM.r]); gl.readPixels(i, j, 64, 64, gl.RGBA, gl.UNSIGNED_BYTE, b4); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      let cnt = 0, cc = 0; const g = new Set(); for (let k = 0; k < 64 * 64; k++){ if (b4[k * 4] > 64){ cnt++; g.add(Math.round(b4[k * 4 + 1] / b4[k * 4] * 255)); } if (b4[k * 4 + 2] > 64) cc++; }
      FOAM.log.push([+t.toFixed(2), sx, sz, +reb[0].toFixed(3), +FOAM.now[0].toFixed(3), cnt, g.size, Math.min(...g), Math.max(...g), cc]); }   // (cc: texels with the whitecaps' foam)
  }
  // The foam where the slam and the spray land (F3b): what drawEffects queued last frame (FOAM.spq, a ring of FOAM.spc landings of
  // four numbers: world metres x and z, radius, amount; 24-cinema.js splashFoam) gathered into four patches (FOAM.spl: x, z in the
  // map's metres in the wake's frame as hullFoam has them, radius, amount; amount 0 is none), which FOAM_FS lays as four uniforms with
  // fixed names (no loop over a uniform array, Adreno 642L, 5.20). Each drop goes into the nearest patch it lies in or beside (the
  // patch grows round it, to 4 m at most; at 65 % of the drop's amount, so a patch is lace and not a white disc, #461), else into a new one while there are four; one that would grow a patch past 6 m takes a free
  // slot, and only when none is free is it let go (the next frame has room again, and a slam's sheet falls over a second).
  function foamSplash(Dx, Dz){
    const SP = FOAM.spl, Q = FOAM.spq, nq = FOAM.spc; SP.fill(0); let n = 0;
    const put = (x, z, r, a) => { SP[n * 4] = x; SP[n * 4 + 1] = z; SP[n * 4 + 2] = r; SP[n * 4 + 3] = a * 0.65; n++; };
    for (let i = 0; i < nq; i++){
      const x = Q[i * 4] - Dx - FOAM.ox, z = Q[i * 4 + 1] - Dz - FOAM.oz, r = Q[i * 4 + 2], a = Q[i * 4 + 3]; let bi = -1, bd = 1e9;
      for (let k = 0; k < n; k++){ const d = Math.hypot(x - SP[k * 4], z - SP[k * 4 + 1]) - SP[k * 4 + 2]; if (d < bd){ bd = d; bi = k; } }
      if (bi < 0 || (bd > 1 && n < 4)){ put(x, z, r, a); continue; }
      const o = bi * 4, d = Math.hypot(x - SP[o], z - SP[o + 1]), r1 = SP[o + 2];
      if (d + r <= r1){ SP[o + 3] = Math.max(SP[o + 3], a * 0.65); continue; }
      const R = (d + r1 + r) / 2; if (R > 4){ if (n < 4) put(x, z, r, a); continue; }
      const f = (R - r1) / Math.max(d, 1e-6); SP[o] += (x - SP[o]) * f; SP[o + 1] += (z - SP[o + 1]) * f; SP[o + 2] = R; SP[o + 3] = Math.max(SP[o + 3], a * 0.65); }
    FOAM.spn += nq; FOAM.spc = 0;
  }
  // The other boats' foam (04.11.2026: the fleet sailed with no wake at all): the six nearest with way on within the map, each swept
  // from where she was last frame as your own hull is (HULLFOAM), by her length, beam and speed through the water (n.v, knots) and
  // whether her kind planes, so a sjark at 7 knots leaves a small wash and a fast boat on the plane her wings and her channel. Her
  // origin is taken as amidships; the coastal route and the ferry, with no length in their state, are given 35 and 70 m. Each is drawn
  // into the map just written, over a quad round her way (NPCF_VS/FS, MAX blending), so a sea with no boats near costs nothing: in the
  // map's own pass six more hulls per texel made SwiftShader's frames slow enough to time wakeshot out. Off with «#npcfoam0», and where
  // MAX blending is missing (WebGL 1 without EXT_blend_minmax).
  const NPCFOAM_OFF = /npcfoam0/.test(location.hash) || !!PGFX.off.foam, NPF = new Map(), NFO = {prog:null, buf:null, max:0, why:'', last:[]};
  function foamNPC(qx, qz, Dx, Dz, gx, gz){
    if (NPCFOAM_OFF || NFO.why) return;
    let L0 = []; try { L0 = typeof npcNow !== 'undefined' ? npcNow : []; } catch (e){ L0 = []; }
    const R = FOAM.M / 2 - 40, cand = [];
    for (const n of L0){
      if (!n || !n.p || n.st === 'port' || n.st === 'fishing' || !(n.v > 1.5) || (n.tur && n.st === 'tow') || n.ptow) continue;
      const x = n.p.x * 1000 - Dx, z = n.p.y * 1000 - Dz, d = Math.hypot(x - qx, z - qz); if (d > R) continue;
      cand.push([d, n, x, z]); }
    cand.sort((a, b) => a[0] - b[0]);
    const now = performance.now(), seen = new Set(), todo = []; NFO.last = [];
    for (let i = 0; i < Math.min(6, cand.length); i++){
      const [, n, x, z] = cand[i], fx = Math.sin(n.hd || 0), fz = -Math.cos(n.hd || 0), Ln = n.L || (n.type === 'ferry' ? 70 : n.type === 'coastal' ? 35 : 10), Bn = n.B || Ln * 0.3;
      let t = null; try { t = npcType(n); } catch (e){ t = null; }
      const V = (t && VESSELS[t]) || {}, v = n.v * 0.5144, Fr = v / Math.sqrt(9.81 * Ln), pl = V.planing ? 1 : 0;
      const pp = NPF.get(n.id), ok = pp && Math.hypot(pp[0] - x, pp[1] - z) < 300; seen.add(n.id);
      const ox = FOAM.ox, oz = FOAM.oz, B = [(ok ? pp[0] : x) - ox, (ok ? pp[1] : z) - oz, x - ox, z - oz];
      todo.push({B, H:[ok ? pp[2] : fx, ok ? pp[3] : fz, fx, fz], G:[Ln, Bn / 2, Ln / 2, Ln / 2], V:[v, Fr, pl, 1]});
      NPF.set(n.id, [x, z, fx, fz, now]); NFO.last.push({id:n.id, B, L:Ln, v:+n.v.toFixed(1), Fr:+Fr.toFixed(2), pl}); }
    for (const [id, e] of NPF) if (!seen.has(id) && now - e[4] > 5000) NPF.delete(id);
    if (!todo.length) return;
    try {
      if (!NFO.prog){
        NFO.max = GL2 ? gl.MAX : ((gl.getExtension('EXT_blend_minmax') || {}).MAX_EXT || 0); if (!NFO.max){ NFO.why = 'ingen MAX-blanding'; return; }
        NFO.prog = program(NPCF_VS, NPCF_FS, ['aXZ'], 'skumkart-baater'); NFO.buf = gl.createBuffer(); }
    } catch (e){ NFO.why = String(e.message || e).slice(0, 120); return; }
    const P = NFO.prog, u = P.u, M = FOAM.M, set4 = (k, a) => { if (u[k] != null) gl.uniform4fv(u[k], a); };
    gl.useProgram(P.p); gl.enable(gl.BLEND); gl.blendEquation(NFO.max); gl.blendFunc(gl.ONE, gl.ONE);
    if (u.uMm != null) gl.uniform1f(u.uMm, M); if (u.uFoamG != null) gl.uniform2f(u.uFoamG, gx, gz);
    set4('uFoamRect', [FOAM.ox - RO.x, FOAM.oz - RO.z, 1 / M, M]); set4('uFoamT', [FOAM.now[0], FOAM.win[0], FOAM.tau[0], 0]);
    const Q = new Float32Array(12);
    for (const o of todo){
      // the quad: her way since the last frame and her reach round it (the transom band, the wings a hull length aft), in the map's metres
      const r = 2 * o.G[3] + o.G[2] + 9 * o.G[1] + 12, x0 = Math.max(0, Math.min(o.B[0], o.B[2]) - r + gx), x1 = Math.min(M, Math.max(o.B[0], o.B[2]) + r + gx), z0 = Math.max(0, Math.min(o.B[1], o.B[3]) - r + gz), z1 = Math.min(M, Math.max(o.B[1], o.B[3]) + r + gz);
      if (x1 <= x0 || z1 <= z0) continue;
      Q.set([x0, z0, x1, z0, x1, z1, x0, z0, x1, z1, x0, z1]); gl.bindBuffer(gl.ARRAY_BUFFER, NFO.buf); gl.bufferData(gl.ARRAY_BUFFER, Q, gl.DYNAMIC_DRAW);
      set4('uNB', o.B); set4('uNH', o.H); set4('uNG', o.G); set4('uNV', o.V);
      attr(0, NFO.buf, 2); gl.drawArrays(gl.TRIANGLES, 0, 6); }
    gl.blendEquation(gl.FUNC_ADD); gl.disable(gl.BLEND);
  }
  // the sea shader reads the map (unit 7) where it is on
  function foamBind(u, t){
    if (u.uSeaK != null) gl.uniform2f(u.uSeaK, WV.KO, WV.KY);   // (every sea program, near and far: qOf's sum(k w), F3)
    if (t != null) shoalBind(u, t);   // (the sea by the shore, F4)
    if (u.uFoamOn == null) return; const on = foamLive(); gl.uniform1f(u.uFoamOn, on ? 1 : 0); if (!on) return;
    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, FOAM.tex[FOAM.r]); gl.uniform1i(u.uFoam, 7);
    if (u.uLace != null){ gl.activeTexture(gl.TEXTURE11); gl.bindTexture(gl.TEXTURE_2D, FOAM.lace); gl.uniform1i(u.uLace, 11); } gl.activeTexture(gl.TEXTURE0);
    if (u.uFoamN != null) gl.uniform1f(u.uFoamN, FOAM.N); gl.uniform4fv(u.uFoamRect, [FOAM.ox - RO.x, FOAM.oz - RO.z, 1 / FOAM.M, FOAM.M]); gl.uniform4fv(u.uFoamT, [FOAM.now[0], FOAM.win[0], FOAM.tau[0], 0]); gl.uniform4fv(u.uFoamTc, [FOAM.now[1], FOAM.win[1], FOAM.tau[1], 0]);
    gl.uniform2f(u.uFoamG, NF.D[0] - FOAM.G[0], NF.D[1] - FOAM.G[1]); gl.uniform2f(u.uFoamW, NF.D[0] - FOAM.C[0], NF.D[1] - FOAM.C[1]); if (u.uFoamCw != null) gl.uniform2f(u.uFoamCw, FOAM.CwT[0], FOAM.CwT[1]);
  }
  // The whitecaps as the near sea shader finds them close by (WCAPS in 01-shaders.js, F3), on the CPU: at the rest point (x, z) at
  // time t, fv and the threshold th (a cap where fv > th), the compression 1 - J in standard deviations (jn) and J. As close by: every
  // wave whole (the shaders fade a wave shorter than a few pixels, att) and the open sea's fetch (S[3]; the shaders also look upwind in
  // the shore texture, fetchW). fine, mid: the grain's finest and middle octave (1 close by; the foam map has fine 0). kk: the crests'
  // share of Monahan's cover (WCAP.k). For the tests (sea3d's share against Monahan) and for spray from the breaking crests.
  const FRC = x => x - Math.floor(x), HS3 = (x, y) => { let a = FRC(x * 0.1031), b = FRC(y * 0.1031), c = FRC(x * 0.1031); const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33); a += d; b += d; c += d; return FRC((a + b) * c); };
  const NS3 = (x, y) => { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy); return (HS3(ix, iy) * (1 - ux) + HS3(ix + 1, iy) * ux) * (1 - uy) + (HS3(ix, iy + 1) * (1 - ux) + HS3(ix + 1, iy + 1) * ux) * uy; };
  FOAM.wcap = WCAP; Object.defineProperty(FOAM, 'capK', {get:() => typeof fftFoam === 'function' && fftFoam() ? WCAP.F.k : WCAP.k});   // (capK: the crests' share of Monahan in use, the tiles' with them on)   // (WCAP for the tests: sea3d's share, and a threshold set wrong on purpose to see it red)
  // the wind waves' groups (grpW in 01-shaders.js) and the swell's (grpOf), as the shaders have them
  function grpAt(i, c, x, z, t){
    const a = c.Dx * x + c.Dz * z, g = c.Dz * x - c.Dx * z, tw = t + WV.dT;
    let gr;
    if (i >= 10) gr = 0.62 + 0.38 * Math.sin(c.k * (0.083 * a + 0.041 * g) - c.om * tw * 0.0415 + WV.GS[i] - NF.gp[i]);
    else { const u = 0.09 * (c.k * a - 0.5 * c.om * tw) + WV.GU[i] + NF.gu[i], v = 0.19 * c.k * g + WV.GV[i] + NF.gv[i];
      gr = 1.352 * Math.sin(u + 1.3 * Math.sin(0.5 * v + 0.9 * i + 1.1)) * Math.sin(v + 1.2 * Math.sin(0.5 * u + 2.1 * i)); }
    if (BRV.f > 0 && BRV.i === i) gr += (BRV.G - gr) * brvE(x, z);   // (the breaking sea, as the shaders' BR_GR)
    return gr;
  }
  // ---- The breaking sea in the view (Ø9 F7, 03b-sea.js): the group the core's rule has on the water near her (brottNear), drawn as one
  // long wave lifted to about twice the significant height inside an envelope that runs with the group: the long wind wave (0-3, 96 to
  // 36.5 m) nearest the group's length, or the swell's main one (11), carries it, whichever sea the group came from. Where it is on the water and when come from the
  // core (the place, the time, the weather), so everyone who sees the place sees the same group pass, and it passes her when the minute
  // step says it hits her. Its height: Hs as the wave's amplitude, held under k a 0.42 (where a wave breaks: its crest at the cusp, and
  // the Jacobian foam, F3, whitens it). Looked up once a second; the group's place and height every frame from the game's clock.
  // «#brott0» in the address: off (for the comparison). BRV.fix: a group given by hand (tests/brottshot.py).
  const BRV = {on:!/brott0/.test(location.hash) && !PGFX.off.foam, t:-9, list:[], e:null, c:[0, 0], D:[0, 1], s:0, ia:0, iw:0, f:0, i:-1, G:1, A:0, gmax:8, fix:null};
  WV.brott = BRV;
  function brvE(x, z){ const qx = x - BRV.c[0], qz = z - BRV.c[1], a = (qx * BRV.D[0] + qz * BRV.D[1] - BRV.s) * BRV.ia, c = (-qx * BRV.D[1] + qz * BRV.D[0]) * BRV.iw; return BRV.f * Math.exp(-a * a - c * c); }
  function brvStep(){
    BRV.f = 0; BRV.e = null; if (!BRV.on || typeof brottNear !== 'function' || !WV.list.length) return;
    const now = performance.now() / 1000, T = S.t + currentFrac(), p = {x:bv.x / 1000, y:bv.z / 1000};
    if (BRV.fix) BRV.list = [BRV.fix];
    else if (now - BRV.t > 1 || now < BRV.t){ BRV.t = now; try { BRV.list = brottNear(p, T); } catch (e){ BRV.list = []; } }
    let best = null, bw = 0, br = null;
    for (const e of BRV.list){ const r = brottRel(e, p, T), w = r.f * Math.exp(-((r.x / (2 * e.sw)) ** 2) - (r.d / 3000) ** 2); if (w > bw){ bw = w; best = e; br = r; } }
    if (!best) return;
    // (the carrier: the swell's 11, or the wind wave of 0-3 nearest the group's own length; the gain from the sea where the group's
    // middle is, so in a lee or a harbour its waves are lifted by the same share as out there, not to the open sea's height; held at
    // BRV.gmax, the most an extreme wave stands over its share of the spectrum here)
    let i = 11; if (best.sys === 'w'){ i = 0; for (let j = 1; j < 4; j++) if (WV.list[j] && Math.abs(Math.log(2 * Math.PI / WV.list[j].k / best.L)) < Math.abs(Math.log(2 * Math.PI / WV.list[i].k / best.L))) i = j; }
    const c = WV.list[i]; if (!c) return;
    const mx = best.x * 1000 + best.dx * br.s, mz = best.y * 1000 + best.dy * br.s, Sx = ssAt(mx, mz), ren = 1 / Math.sqrt(Math.max(1 - 2 * Sx[2] * (1 - Sx[2]) * (1 - WV.dot), 0.05));
    const am0 = c.swell ? Sx[1] * c.wo : Sx[0] * (Sx[2] * c.wo + (1 - Sx[2]) * c.wy) * ren;
    BRV.A = Math.min(best.hs, 0.42 / c.k); BRV.G = am0 > 0.02 ? Math.min(BRV.gmax, BRV.A / am0) : 1; BRV.i = i; BRV.e = best;
    BRV.c[0] = best.x * 1000; BRV.c[1] = best.y * 1000; BRV.D[0] = best.dx; BRV.D[1] = best.dy; BRV.s = br.s; BRV.ia = 1 / best.sa; BRV.iw = 1 / best.sw; BRV.f = br.f;
  }
  function brvSet(u){
    if (u.uBr == null) return;
    gl.uniform4f(u.uBr, BRV.c[0] - RO.x, BRV.c[1] - RO.z, BRV.D[0], BRV.D[1]); gl.uniform4f(u.uBr2, BRV.s, BRV.ia, BRV.iw, BRV.f);
    gl.uniform4f(u.uBr3, BRV.G, BRV.i, 0, 0);
  }


  FOAM.capAt = (x, z, t, fine = 1, U = env.seaWind || env.wind || 0, kk = WCAP.k, mid = 1) => {
    const S = ssAt(x, z), dv = S[2], ren = 1 / Math.sqrt(Math.max(1 - 2 * dv * (1 - dv) * (1 - WV.dot), 0.05)), Qw = seaQ(S, ren);
    let y = 0, sa = 1e-6, jxx = 0, jxz = 0, jtr = 0, jv = 1e-8, jsc = 0, jsv = 1e-8, yL = 0, saL = 1e-6, fe2 = 0;
    for (let i = 0; i < 10; i++){ const c = WV.list[i]; if (!c) continue; const am = S[0] * (dv * c.wo + (1 - dv) * c.wy) * ren;
      const gr = grpAt(i, c, x, z, t);
      const sn = Math.sin(c.k * (c.Dx * x + c.Dz * z) - c.om * t + c.ph - NF.ph[i]), wa = c.k * am * gr, jw = Qw * wa * sn;
      if (i === 4){ yL = y; saL = sa; } if (i >= 4) fe2 += am * am;
      y += am * gr * sn; sa += am * am * 0.228; jxx += jw * c.Dx * c.Dx; jxz += jw * c.Dx * c.Dz; jtr += jw; jv += (Qw * c.k * am) ** 2 * 0.228; if (i >= 4){ jsc += jw; jsv += (Qw * c.k * am) ** 2 * 0.228; } }
    const jzz = jtr - jxx, J = (1 - jxx) * (1 - jzz) - jxz * jxz, jn = (1 - J) / Math.sqrt(jv), crest = y / Math.sqrt(sa);
    const w = env.windDir || [0, 1], px = x - RO.x - NF.D[0], pz = z - RO.z - NF.D[1], a = px * w[0] + pz * w[1], b = px * -w[1] + pz * w[0];
    // (capBr in 01-shaders.js: the breakers' own field, travelling downwind at a breaking wave's pace)
    const cb = clamp(0.35 * U, 2.5, 7), ab = a - cb * t;
    const g = NS3(ab * 0.4 + 1.7, b * 0.11 + 4.2) * 0.5 + NS3((a - 0.7 * cb * t) * 0.16 + 8.3, b * 0.06 + 2.6) * 0.2 + (0.5 + (NS3(ab * 0.9 + 3.9, b * 1.1 + 0.8) - 0.5) * mid) * 0.18 + (0.5 + (NS3(ab * 2.8 + t * 0.8, b * 3.4 + 1.7) - 0.5) * fine) * 0.12;
    const dws = sstep(0.45, 1.73, S[3]), Wc = clamp(3.84e-6 * Math.pow(Math.max(U, 0.3), 3.41) * dws, 1e-5, 0.5), gate = 1, W = clamp(Wc * kk, 1e-5, 0.5);   // (no gate since capBr, 12.11.2026)
    let zt = Math.sqrt(-2 * Math.log(W)); zt -= (2.515517 + 0.802853 * zt + 0.010328 * zt * zt) / (1 + 1.432788 * zt + 0.189269 * zt * zt + 0.001308 * zt * zt * zt);
    const js = jsc / Math.sqrt(jsv);
    // B3 (14b-fft.js): with the FFT tiles on, the crests break where the tiles' surface is compressed most, as the shaders have it (capFf)
    if (typeof fftFoam === 'function' && fftFoam()){ const fs = Math.sqrt(fe2 / fftA0()), T = fftTrH(x, z), sq = FFT.st, sz = fftCapSd();
      const crS = (yL + fs * T[1]) / Math.sqrt(saL + (sq[0][2] + sq[1][2]) * fs * fs), F = WCAP.F, fz = T[0] / sz;
      // (the tiles' crests are the share F.k of Monahan's cover: a crest that runs on with the waves leaves a longer tail than the old ones did)
      const Wf = clamp(Wc * (kk === WCAP.k ? F.k : kk), 1e-5, 0.5); let zf = Math.sqrt(-2 * Math.log(Wf)); zf -= (2.515517 + 0.802853 * zf + 0.010328 * zf * zf) / (1 + 1.432788 * zf + 0.189269 * zf * zf + 0.001308 * zf * zf * zf);
      return {fv:fz * F.a + crS * F.c + (g - 0.5) * F.g, gate, js:fz, th:(FFT.cq || [0, 1, 0])[0] + (FFT.cq || [0, 1, 0])[1] * zf + (FFT.cq || [0, 1, 0])[2] * zf * zf, jn:fz, J, crest:crS, g, Wc, fft:1}; }
    return {fv:jn * WCAP.j + js * WCAP.s + crest * WCAP.c + (g - 0.5) * WCAP.g - (1 - gate) * 1.5, gate, js, th:WCAP.th[0] + WCAP.th[1] * zt + WCAP.th[2] * zt * zt, jn, J, crest, g, Wc};
  };

  // ---------- the sea by the shore (Fysikk 4, F4, 09.11.2026) ----------
  // The shoal texture (SHOAL in 01-shaders.js) is made with the near terrain's shore layer (17-draw.js groundStep, GJOB): per texel the
  // game's depth (depthF) and the land, then the travel time from the shore by a weighted distance transform (shoalSweep: three passes
  // each way over the 16 neighbours that reach a knight's move, so the fronts round a point are near round and not octagons), with
  // the shallow-water speed sqrt(g h) (0.5-60 m). SHC is the CPU's copy, read as the GPU reads it (linear, clamped), so seaH stands
  // where the picture does. SURF: the surf's frequency (the swell's peak where the swell is more than half the wind sea at the boat,
  // else the wind sea's; it eases over 20 s, the phase held where it is: p0) and its phase w t + p0. «#shoal0» in the address turns it
  // all off (the sea as before, for the comparison), as #nf0 and #foam0 do theirs.
  const SURF = {on:!/shoal0/.test(location.hash), w:0, p0:0, t:-1, fix:null};   // (fix: [h, T, nx, nz] everywhere on the CPU, for sea3d)
  const SHC = {d:null, n:0, R:null}, SHO = [200, 0, 0, 0], SHA = [0, 0, 0, 0], SHG = [1, 1, 0];
  let SHT_VS = true;   // (a third texture unit in the vertex shader for the shoal texture: 18-setup.js; NOSHT without)
  const shoalLive = () => SURF.on && SURF.w > 0 && !!SHC.d && !!STEX;
  // whether the drawn surface has it: the vertex shader reads the shoal texture (not NOSST, not NOSHT); seaH follows what is drawn
  const shoalVS = () => SST_VS && SHT_VS;
  // the travel time's work on the shore layer's job: arrays, the passes (true when done) and the bytes
  function shoalPrep(J){ const n = J.S2; J.T = new Float32Array(n * n); J.sl = new Float32Array(n * n); J.dep = new Float32Array(n * n); J.sw = 0; J.sj = 0; }
  // (under 0 in J.dep is land alone: a flat that dries, with the chart's own depths, steg 288, is water of 0 m and no shore of its own)
  // (wall: the depth outside, for a cell under a quay's front, wallDepth: the shore is where it was, the shoal in front of it is not there)
  function shoalCell(J, k, land, dd, wall = NaN){ J.dep[k] = land ? -1 : Math.max(0, dd); J.dat[k * 4 + 2] = wall > 0 ? Math.round(Math.sqrt(clamp(wall / 80, 0, 1)) * 255) : land ? 0 : Math.round(Math.sqrt(clamp(dd / 80, 0, 1)) * 255); }
  const SHNB = [[-1, 0, 1], [0, -1, 1], [-1, -1, Math.SQRT2], [1, -1, Math.SQRT2], [-2, -1, Math.sqrt(5)], [-1, -2, Math.sqrt(5)], [1, -2, Math.sqrt(5)], [2, -1, Math.sqrt(5)]];
  // (a pass at a time, cut between rows when the frame's time is up, end; true when all six are done; code review 09.11.2026: a whole
  // pass at once is half a million relaxations, a hitch on the tablet each time the near terrain moves)
  function shoalSweep(J, end){
    const n = J.S2, T = J.T, sl = J.sl, st = J.st, NB = SHNB.length;
    if (J.sw === 0 && J.sj === 0) for (let k = 0; k < n * n; k++){ const d = J.dep[k]; if (d < 0){ T[k] = 0; sl[k] = 0; } else { T[k] = 1e9; sl[k] = 1 / Math.sqrt(9.81 * clamp(d, 0.5, 60)); } }
    while (J.sw < 6){
      const back = J.sw & 1, sg = back ? -1 : 1;
      while (J.sj < n){ const jj = J.sj++, j = back ? n - 1 - jj : jj;
        for (let ii = 0; ii < n; ii++){ const i = back ? n - 1 - ii : ii, k = j * n + i; if (!sl[k]) continue; let best = T[k];
          for (let m = 0; m < NB; m++){ const N = SHNB[m], a = i + N[0] * sg, b = j + N[1] * sg; if (a < 0 || b < 0 || a >= n || b >= n) continue; const q = b * n + a, v = T[q] + st * N[2] * (sl[k] + sl[q]) * 0.5; if (v < best) best = v; }
          T[k] = best; }
        if (end && performance.now() > end && J.sj < n) return false; }
      J.sw++; J.sj = 0;
    }
    return true;
  }
  function shoalPut(J){
    const n = J.S2, T = J.T, d = J.dat;
    for (let k = 0; k < n * n; k++){ const q = Math.round(clamp(T[k] / SHT_TMAX, 0, 1) * 65535); d[k * 4] = q >> 8; d[k * 4 + 1] = q & 255; }
    SHC.d = d; SHC.n = n; SHC.R = [J.x0, J.z0, J.sx]; J.T = J.sl = J.dep = null;
  }
  // the texture as the GPU reads it at (u, v), 0-1 per channel, and the travel time from its two bytes
  function shTex(u, v, out){
    const n = SHC.n, D = SHC.d, gx = clamp(u * n - 0.5, 0, n - 1), gy = clamp(v * n - 0.5, 0, n - 1), i = Math.min(n - 2, Math.floor(gx)), j = Math.min(n - 2, Math.floor(gy)), fx = gx - i, fy = gy - j;
    for (let c = 0; c < 4; c++){ const a = (j * n + i) * 4 + c, b = a + n * 4; out[c] = ((D[a] * (1 - fx) + D[a + 4] * fx) * (1 - fy) + (D[b] * (1 - fx) + D[b + 4] * fx) * fy) / 255; }
    return out;
  }
  const shTv = c => (c[0] * 65280 + c[1] * 255) * SHT_TMAX / 65535;
  // shoalAt in the shaders: the depth with the tide, the travel time, the way to the shore (200, 0, 0, 0 in deep water)
  function shoalAt(x, z){
    const D = SHO; D[0] = 200; D[1] = D[2] = D[3] = 0; if (SURF.fix && SURF.on && SURF.w > 0){ for (let k = 0; k < 4; k++) D[k] = SURF.fix[k]; return D; }   // (a test's bottom: sea3d)
    if (!shoalLive()) return D;
    const R = SHC.R, u = (x - R[0]) / R[2], v = (z - R[1]) / R[2], ef = sstep(0, 0.06, Math.min(u, v, 1 - u, 1 - v)); if (ef <= 0) return D;
    const c = shTex(u, v, SHA); if (c[2] > 0.995) return D;
    const h = lerp(200, Math.max(c[2] * c[2] * 80 + (env.tide || 0), 0.05), ef); if (h >= 78) return D;
    // (the travel time from the four texel centres and interpolated, as SHOAL does: exact on every GPU; the gradient from the same four)
    const n = SHC.n, qx = u * n - 0.5, qz = v * n - 0.5, ix = Math.floor(qx), iz = Math.floor(qz), fx = qx - ix, fz = qz - iz, cT = (a, b) => shTv(shTex((clamp(a, 0, n - 1) + 0.5) / n, (clamp(b, 0, n - 1) + 0.5) / n, SHA));
    const t00 = cT(ix, iz), t10 = cT(ix + 1, iz), t01 = cT(ix, iz + 1), t11 = cT(ix + 1, iz + 1), T = lerp(lerp(t00, t10, fx), lerp(t01, t11, fx), fz);
    const gx = lerp(t10 - t00, t11 - t01, fz) * n / R[2], gz = lerp(t01 - t00, t11 - t10, fx) * n / R[2], gm = Math.hypot(gx, gz), w = gm > 1e-5 ? sstep(0.01, 0.03, gm) * ef / gm : 0;
    D[0] = h; D[1] = T; D[2] = -gx * w; D[3] = -gz * w; return D;
  }
  // shW and surfK in the shaders (SHOAL): the shoaling (linear theory), k_h / k and the share that turns into the surf; the surf's wavenumber
  const tanhG = x => 1 - 2 / (Math.exp(2 * Math.min(x, 8)) + 1);
  function shW(c, SH, out){
    if (SH[0] >= 78 || c.k * SH[0] > 3.1416){ out[0] = out[1] = 1; out[2] = 0; return out; }   // (shorter than twice the depth: as in deep water, SHOAL)
    const kh = Math.max(c.k * SH[0], 1e-3), w = Math.hypot(SH[2], SH[3]), r = 1 / Math.sqrt(Math.max(tanhG(kh), 0.02)), x = kh * r, e = Math.exp(2 * Math.min(x, 8));
    out[0] = Math.max(Math.min(1 / Math.sqrt(Math.max(tanhG(x) * (1 + 4 * x / Math.max(e - 1 / e, 1e-4)), 1e-3)), 2.5), 1); out[1] = 1 + (r - 1) * (1 - sstep(55, 78, SH[0]));
    out[2] = w > 1e-4 ? (1 - sstep(0.08, 0.22, kh * 0.15915)) * (1 - sstep(40, 70, SH[0])) * clamp((c.Dx * SH[2] + c.Dz * SH[3]) / w * 1.4 + 0.42, 0, 1) * Math.min(w, 1) : 0; return out;
  }
  function surfK(h){ const k0 = SURF.w * SURF.w / 9.81; return k0 / Math.sqrt(Math.max(tanhG(k0 * h), 0.02)); }
  // the surf's frequency for this frame (once per frame time)
  function surfStep(t){
    if (SURF.t === t) return; const dt = SURF.t < 0 ? 1e9 : clamp(t - SURF.t, 0, 1); SURF.t = t;
    const L = WV.loc || [0, 0], wt = 2 * Math.PI / Math.max(L[1] > 0.5 * L[0] ? WV.swTp || 10 : WV.Tb || 4, 1.5), wn = SURF.w ? SURF.w + (wt - SURF.w) * Math.min(1, dt / 20) : wt;
    SURF.p0 += (SURF.w - wn) * t; SURF.w = wn;
  }
  // the uniforms (every sea program and the foam map's pass): the texture on unit 1 (a stand-in when it is off)
  function shoalBind(u, t){
    if (u.uSurf == null) return; surfStep(t); const on = shoalLive(), TAU = 2 * Math.PI;
    gl.uniform4f(u.uSurf, (((SURF.w * t + SURF.p0) % TAU) + TAU) % TAU, SURF.w, on ? 1 : 0, env.tide || 0);
    if (u.uSHR != null) gl.uniform4fv(u.uSHR, on ? [SHC.R[0] - RO.x, SHC.R[1] - RO.z, 1 / SHC.R[2], 1 / SHC.n] : [0, 0, 1, 1]);
    if (u.uSHT != null){ gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, on ? STEX : SSDUMMY); gl.uniform1i(u.uSHT, 1); gl.activeTexture(gl.TEXTURE0); }
  }
  WV.shoal = {SURF, SHC, shoalAt, surfK, live:shoalLive};   // (for the tests: G3._debug.WV.shoal)

  // ---------- the sea state over the near terrain and the whole map ----------
  // Two textures, as SEA_STATE reads them: n (32 x 32 over the near terrain) and w (128 x 128 over the map). Each holds the root of the
  // fetch for a 10 degree sector per pixel, worked out a slice per frame and kept per sector, so a turning wind needs only the new sector.
  const SSRT = Math.sqrt(FETCH.open);
  let SSK = [0, 1], SSU = 0;   // the sectors either side of the wind, and the blend between them
  // brect, sec, sw, job: what is being worked out; rect, tex, cpu, k: what is shown. The shown texture stays until the new one is ready,
  // so when the near terrain moves the sea never falls back to the coarse map for a moment (no sudden change in the waves)
  function ssLevel(n, unit){ return {n, unit, brect:null, rect:null, sec:new Map(), sw:null, tex:null, cpu:null, k:[-1, -1], job:null, on:false}; }
  const SSL = {n:ssLevel(32, 4), w:ssLevel(128, 5)};
  function ssRect(L){ return L === SSL.n ? (NEARM ? [NEARM.x0, NEARM.z0, NEARM.sx] : null) : TERR ? [TERR.x0, TERR.z0, TERR.sx] : null; }   // the wide one follows the far terrain
  function ssWork(L, until){
    const R = ssRect(L); if (!R) return;
    let fresh = false; if (!L.brect || L.brect[0] !== R[0] || L.brect[1] !== R[1] || L.brect[2] !== R[2]){ L.brect = R; L.sec.clear(); L.sw = null; L.job = null; fresh = true; }
    const n = L.n, px = R[2] / n, at = i => ({x:(R[0] + (i % n + 0.5) * px) / 1000, y:(R[1] + (Math.floor(i / n) + 0.5) * px) / 1000});
    if (!L.sw){ L.sw = new Uint8Array(n * n); for (let i = 0; i < n * n; i++) L.sw[i] = Math.round(clamp(swellFactor(at(i)), 0, 1) * 255); }
    while (performance.now() < until){
      if (!L.job){ const k = SSK.find(q => !L.sec.has(q)); if (k === undefined) break; L.job = {k, i:0, a:new Uint8Array(n * n)}; }
      const J = L.job, p = at(J.i), r = L === SSL.n ? fetchSector(p, J.k) : Math.sqrt(fetchAt(p, J.k * FETCH.sec));
      J.a[J.i] = Math.round(clamp(r / SSRT, 0, 1) * 255);
      if (++J.i >= n * n){ L.sec.set(J.k, J.a); L.job = null; for (const q of L.sec.keys()) if (L.sec.size > 6 && !SSK.includes(q)) L.sec.delete(q); }
    }
    if (fresh) L.fresh = true;
    if (L.sec.has(SSK[0]) && L.sec.has(SSK[1]) && (L.k[0] !== SSK[0] || L.k[1] !== SSK[1] || L.fresh)){
      const A = L.sec.get(SSK[0]), B = L.sec.get(SSK[1]), px4 = new Uint8Array(n * n * 4);
      for (let i = 0; i < n * n; i++){ px4[i * 4] = A[i]; px4[i * 4 + 1] = B[i]; px4[i * 4 + 2] = L.sw[i]; px4[i * 4 + 3] = 255; }
      L.tex = L.tex || gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + L.unit); gl.bindTexture(gl.TEXTURE_2D, L.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, px4);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.activeTexture(gl.TEXTURE0);
      L.cpu = px4; L.k = [SSK[0], SSK[1]]; L.rect = L.brect; L.fresh = false; L.on = true;
    }
  }
  // a slice per frame, more when frames are slow (so a slow machine is not left waiting for many frames)
  function ssStep(rdt){ const until = performance.now() + clamp(rdt * 60, 1.5, 25); ssWork(SSL.n, until); ssWork(SSL.w, until); }
  // the blend between a texture's two sectors: while a new sector is worked out, hold the one it shares with the old pair
  function ssBlend(L){ return L.k[0] === SSK[0] && L.k[1] === SSK[1] ? SSU : L.k[1] === SSK[0] ? 1 : L.k[0] === SSK[1] ? 0 : SSU; }
  // a texture as the GPU reads it (linear, clamped to the edge), 0-1 per channel
  function ssTex(L, x, z, out){
    const n = L.n, R = L.rect, gx = clamp((x - R[0]) / R[2] * n - 0.5, 0, n - 1), gy = clamp((z - R[1]) / R[2] * n - 0.5, 0, n - 1), i = Math.min(n - 2, Math.floor(gx)), j = Math.min(n - 2, Math.floor(gy)), fx = gx - i, fy = gy - j, T = L.cpu;
    for (let c = 0; c < 3; c++){ const a = (j * n + i) * 4 + c, b = a + n * 4; out[c] = ((T[a] * (1 - fx) + T[a + 4] * fx) * (1 - fy) + (T[b] * (1 - fx) + T[b + 4] * fx) * fy) / 255; }
    return out;
  }
  // the local sea at (x, z), as seaAt in the shaders: wind sea height, swell height, how grown the sea is, the root of the fetch
  const SST_A = [0, 0, 0], SST_B = [0, 0, 0];
  function ssAt(x, z){
    if (!SSL.w.on) return WV.loc;
    const W = ssTex(SSL.w, x, z, SST_A); let r = lerp(W[0], W[1], ssBlend(SSL.w)), sf = W[2];
    const N = SSL.n; if (N.on){ const R = N.rect, ux = (x - R[0]) / R[2], uz = (z - R[1]) / R[2], e = sstep(0, 0.06, Math.min(ux, uz, 1 - ux, 1 - uz)); if (e > 0){ const T = ssTex(N, x, z, SST_B); r = lerp(r, lerp(T[0], T[1], ssBlend(N)), e); sf = lerp(sf, T[2], e); } }
    r *= SSRT; return [Math.min(WV.cap, WV.C * r), WV.swHs * sf, clamp(2 * Math.log(Math.max(r, 1)) / WV.lnFcap, 0, 1), r];
  }
  // the sea's height at (x, z) as the wave patch draws it: the same waves with the local heights, groups, fading and the Gerstner shift
  // undone (two steps back to the rest point that moved there). seaHFast skips the undoing (the wake, which lies across the waves anyway).
  const SEA_D = [0, 0, 0, 0];
  // the wind waves' Q where the local sea is S (qOf in the shaders, F3): their summed compression sum(Q k a) held to the limit
  function seaQ(S, ren){ const ka = S[0] * ren * (S[2] * WV.KO + (1 - S[2]) * WV.KY); return Math.min(WV.steep * (1 - 0.4 * S[2]) / (ka + 1e-4), 1); }
  const SH_DEEP = [200, 0, 0, 0], SHQ = [200, 0, 0, 0];
  // (SH: the sea by the shore at the point, F4, as SEA_VS_WAVE and SEA_VS_SURF have it; seaH looks it up once for its three calls)
  function seaDisp(x, z, t, S, fade, SH){
    let dx = 0, dy = 0, dz = 0, dn = 0, Et = 0, Eu = 0, Es = 0; const ren = 1 / Math.sqrt(Math.max(1 - 2 * S[2] * (1 - S[2]) * (1 - WV.dot), 0.05)), SC = seaCell(x, z), cell = SC[0], fl = SC[1], Qw = seaQ(S, ren);
    if (!SH) SH = shoalHere(x, z); const sg = SHG, fsh = typeof fftShape === 'function' && fftShape(); let fe2 = 0;
    for (let i = 0; i < WV.list.length; i++){
      const c = WV.list[i], att = sstep(2.5, 5, 2 * Math.PI / (c.k * cell));
      const am0 = c.swell ? S[1] * c.wo : S[0] * (S[2] * c.wo + (1 - S[2]) * c.wy) * ren, Q = c.swell ? 0.3 : Qw;
      const grp = grpAt(i, c, x, z, t);
      shW(c, SH, sg); const e2 = (am0 * sg[0] * grp) ** 2; if (c.swell) Eu += e2; else Et += e2; Es += e2 * sg[2];
      if (fsh && i >= 4 && i < 10){ const a1 = am0 * sg[0] * Math.sqrt(Math.max(1 - sg[2], 0)); fe2 += a1 * a1; continue; }   // (B2: the FFT tile, below)
      if (att <= 0) continue;
      const am = am0 * sg[0] * Math.sqrt(Math.max(1 - sg[2], 0)) * grp * att * fade, f = c.k * (c.Dx * x + c.Dz * z) - c.om * t + c.ph - NF.ph[i], co = Math.cos(f), h = am * Math.sin(f);
      dx += Q * sg[1] * am * c.Dx * co; dz += Q * sg[1] * am * c.Dz * co; dy += h; if (i >= 4 && i < 10) dn += h;
    }
    // B2 (14b-fft.js): waves 4-9's shape from the first FFT tile, as the vertex shader draws it (scaled to the sea here as fe2 / A0,
    // sharpened by the place's Q held under the tile's limit), and counted with the short waves that ride with her (dn)
    if (fsh && fe2 > 0){ const fs = Math.sqrt(fe2 / fftA0()), lam = Math.min(Qw, 0.27 / Math.max(fs * Math.hypot(FFT.st[0][1], FFT.st[1][1]), 1e-4)), D = fftAt(x, z, lerp(0, fvLod(), fl)), k = fs * fade;
      dx -= lam * k * D[0]; dz -= lam * k * D[1]; dy += k * D[2]; dn += k * D[2]; }
    if (SH[0] < 78){
      if (Es > 1e-8 && SURF.w > 0){ const As = Math.sqrt(Es), ks = surfK(SH[0]), f = -(SURF.w * t + SURF.p0) - SURF.w * SH[1], w = Math.hypot(SH[2], SH[3]), att = sstep(2.5, 5, 2 * Math.PI / (ks * cell)), a = As * att * fade, Qs = Math.min(0.6, 0.6 / (ks * As + 1e-4)), co = Math.cos(f);
        dx += Qs * a * SH[2] / w * co; dz += Qs * a * SH[3] / w * co; dy += a * Math.sin(f); }
      const cap = Math.min(1, 0.78 * SH[0] / Math.max(2.83 * Math.sqrt(Et + Eu), 1e-4)); dx *= cap; dy *= cap; dz *= cap; dn *= cap;
    }
    SEA_D[0] = dx; SEA_D[1] = dy; SEA_D[2] = dz; SEA_D[3] = dn; return SEA_D;   // (dn: the short wind waves that ride with her, the near field)
  }
  function seaFade(x, z){ const st = 2 * HALF / NP, ox = Math.round(bv.x / st) * st, oz = Math.round(bv.z / st) * st; return 1 - sstep(0.6, 1, Math.max(Math.abs(x - ox), Math.abs(z - oz)) / HALF); }
  function seaH(x, z, t){
    const tide = env.tide || 0, fade = seaFade(x, z); if (fade <= 0 || !WV.list.length){ SEA_D[3] = 0; return tide; }
    const S = ssAt(x, z), SH = shoalHere(x, z); let px = x, pz = z;
    for (let it = 0; it < 2; it++){ const D = seaDisp(px, pz, t, S, fade, SH); px = x - D[0]; pz = z - D[2]; }
    return tide + seaDisp(px, pz, t, S, fade, SH)[1];
  }
  function seaHFast(x, z, t){ const tide = env.tide || 0, fade = seaFade(x, z); return fade <= 0 || !WV.list.length ? tide : tide + seaDisp(x, z, t, ssAt(x, z), fade)[1]; }
  // the sea by the shore as the drawn surface has it (shoalVS), copied (shoalAt's array is shared)
  function shoalHere(x, z){ if (!shoalVS() && !SURF.fix) return SH_DEEP; const a = shoalAt(x, z); for (let k = 0; k < 4; k++) SHQ[k] = a[k]; return SHQ; }

