  // ---------- the coast's packs (01c-vec.js, part 4 of the coast-wide plan): buildings, roads, bridges, piers and breakwaters ----------
  // When a tile comes in (decoded in the worker), the 1 km chunks on it are built again with its buildings and roads. Its bridges, piers
  // and breakwaters go into a mesh of its own once its heights are in (a deck must start from the real ground), a few at a time in each
  // frame's spare milliseconds (tileStep; Tromsø's tile was half a second at once). All of it goes when the tile is let go (vecPrune).
  const TST = new Map(); let TJOB = null;
  const tileOf = key => { const T = MAPD.man ? MAPD.man.tile : 50; return Math.floor(gridKeyX(key) / T) + ':' + Math.floor(gridKeyY(key) / T); };
  VEC.came.push(t => { for (const [k, c] of CH) if (tileOf(k) === t.k){ freeChunk(c); CH.delete(k); } });
  function tileStatics(){
    if (TJOB) return;
    for (const t of VEC.tiles.values()){
      if (TST.has(t.k)) continue;
      const vp = MAPD.byTile.get('view:' + t.k); if (vp && !vp.buf) continue;
      // the pack's piers and slabs under a harbour unit or a rorbu/naust site are left out (a pier through the quay at Engenes, Lauksletta)
      // and breakwaters that reach onto a unit's ground or into its basin go too, as do piers that reach into the basin (tilbakemelding #45,
      // #46, #50); a slab only partly under the quay keeps the rest (slabInto's cut)
      const under = (x, z) => unitCovers(x, z, 3) || onSite(x, z), slabUnder = pts => { let cx = 0, cz = 0; for (const [x, z] of pts){ if (under(x, z)) return true; cx += x; cz += z; } return under(cx / pts.length, cz / pts.length); };
      const UN = UNITA.filter(U => U.o[0] > t.x0 - 300 && U.o[0] < t.x0 + MAPD.man.tile * 1000 + 300 && U.o[1] > t.z0 - 300 && U.o[1] < t.z0 + MAPD.man.tile * 1000 + 300);
      const onU = (x, z) => UN.some(U => { const [lx, lz] = unitL(U, x, z), g = ugeo(U); return groundOut(U, lx, lz) <= 2 || (Math.abs(lx) <= g.basinX && lz >= 0 && lz <= g.basinZ); });
      const lineOnU = pts => { for (let k = 0; k < pts.length; k++){ const [ax, az] = pts[k], [bx, bz] = pts[Math.min(k + 1, pts.length - 1)], n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / 3)); for (let s = 0; s <= n; s++) if (onU(ax + (bx - ax) * s / n, az + (bz - az) * s / n)) return true; } return false; };
      const boxOnU = q => { const ax = Math.sin(q.ang), az = Math.cos(q.ang), nx = Math.cos(q.ang), nz = -Math.sin(q.ang); for (let s = -1; s <= 1; s += 0.25) for (const k of [-1, 0, 1]) if (onU(q.x + ax * s * q.l / 2 + nx * k * q.w / 2, q.z + az * s * q.l / 2 + nz * k * q.w / 2)) return true; return false; };
      const molos = t.molos.map((pts, i) => [pts, i]).filter(([pts]) => !UN.length || !lineOnU(pts));
      // the floating docks among the piers (01c-vec.js flyteTile, by the pier's middle) are built of pontoons, not as piers (floatJob)
      // (and the floating docks and open piers where a trade place's boats lie and back out: taken away, core vecGone, so the boat and the
      // view have the same; Jonas 18.11.2026)
      const GN = vecGone(t), FD = flyteTile(t.tx, t.ty).filter(d => !under(d.mx, d.mz) && !GN.fd.has(Math.round(d.mx) + ':' + Math.round(d.mz))), FK = new Set(FD.map(d => Math.round(d.mx) + ':' + Math.round(d.mz)));
      const isF = (x, z) => { if (!FK.size) return false; const rx = Math.round(x), rz = Math.round(z); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (FK.has((rx + a) + ':' + (rz + b))) return true; return false; };
      const slabF = pts => { let cx = 0, cz = 0; for (const [x, z] of pts){ cx += x; cz += z; } return isF(cx / pts.length, cz / pts.length); };
      const piers = t.piers.filter(q => !GN.piers.has(q) && !(q.fm && isF(q.fm[0], q.fm[1])));
      const inBox = (q, x, z) => { const dx = x - q.x, dz = z - q.z, sa = Math.sin(q.ang), ca = Math.cos(q.ang); return Math.abs(dx * sa + dz * ca) <= q.l / 2 && Math.abs(dx * ca - dz * sa) <= q.w / 2; };
      floatFree(t.k); let FJ = null;
      if (FD.length){ const PG = new Map(), pk = (x, z) => Math.floor(x / 100) + ':' + Math.floor(z / 100);   // the fixed piers in 100 m cells
        for (const q of piers) if (!q.bw){ const r = Math.hypot(q.w, q.l) / 2; for (let gx = Math.floor((q.x - r) / 100); gx <= Math.floor((q.x + r) / 100); gx++) for (let gz = Math.floor((q.z - r) / 100); gz <= Math.floor((q.z + r) / 100); gz++){ const k = gx + ':' + gz; let a = PG.get(k); if (!a) PG.set(k, a = []); a.push(q); } }
        FJ = floatJob(t, FD, (x, z) => (PG.get(pk(x, z)) || []).some(q => inBox(q, x, z)) || terrRaw(x, z) > 0.4); }
      const items = [...piers.filter(q => !under(q.x, q.z) && !(UN.length && boxOnU(q))).map(q => m => pierInto(m, q, t.k)), ...t.slabs.filter(pts => !slabUnder(pts) && !slabF(pts) && !vecGoneSlab(GN, pts)).map(pts => m => slabInto(m, pts, t.k, pts.some(([x, z]) => harbourNear(x, z)) ? (x, z) => unitCovers(x, z, 1) || onSite(x, z) : null)), ...molos.map(([pts, i]) => m => stonesOf(TJOB.stones, sm => moundInto(m, pts, (t.tx * 31 + t.ty) * 7919 + i * 104729, false, t.k, sm))), ...t.bridges.filter(br => !bridgeUnderUnit(br, onSite)).map(br => m => bridgeInto(m, br, t.k))];
      if (FJ) items.push(...FJ.items);
      TJOB = {t, m:MB(), items, i:0, ms:0, stones:[], FJ}; return;
    }
  }
  function tileStep(){
    const J = TJOB; if (!J) return;
    if (!VEC.tiles.has(J.t.k)){ TJOB = null; return; }   // let go meanwhile
    const t0 = performance.now(), end = t0 + MESHMS[QUAL.lvl];
    while (J.i < J.items.length && performance.now() < end) J.items[J.i++](J.m);
    J.ms += performance.now() - t0;
    if (J.i < J.items.length) return;
    const m = J.m, t = J.t; TJOB = null;
    TST.set(t.k, {mesh:m.p.length ? m.mesh([t.x0 + 25000, t.z0 + 25000]) : null, stones:J.stones, ms:J.ms, tris:m.p.length / 9});
    if (J.FJ) FLT.set(t.k, J.FJ.done());
    // the roads on its breakwaters' crests: the chunks under them built again
    for (const [k, l] of MOLOH) if (CH.has(k) && l.some(M => M.tag === t.k)){ freeChunk(CH.get(k)); CH.delete(k); }
  }
  VEC.drop.push(t => {
    const s = TST.get(t.k); if (s && gl){ if (s.mesh) freeMesh(s.mesh); for (const q of s.stones) freeMesh(q.mesh); } TST.delete(t.k); floatFree(t.k); fitDrop(t.k);
    if (TJOB && TJOB.t === t && gl) for (const q of TJOB.stones) freeMesh(q.mesh); if (TJOB && TJOB.t === t) TJOB = null; camDropTag(t.k);
    for (const [k, l] of MOLOH){ const b = l.filter(M => M.tag !== t.k); if (b.length) MOLOH.set(k, b); else MOLOH.delete(k); }
    for (const k of [...CAMBLD]) if (typeof k === 'string' && tileOf(+k.slice(1)) === t.k) CAMBLD.delete(k);
    for (const [k, c] of CH) if (tileOf(k) === t.k){ freeChunk(c); CH.delete(k); }
  });
  function drawTileStatics(TM, eye){ drawStones(STONES, TM, eye); for (const s of TST.values()){ if (s.mesh) drawLit(s.mesh, TM); drawStones(s.stones, TM, eye); } for (const mm of MKM.values()) if (mm) drawLit(mm, TM);
    const tide = env.tide || 0; for (const F of FLT.values()) if (F.mesh){ if (F.mesh.parts) for (const q of F.mesh.parts) q.oy = tide; F.mesh.oy = tide; drawLit(F.mesh, TM); } }
  // The terrain meshes are rebuilt a few milliseconds a frame (MESHMS; the near, middle and far meshes were each built in one frame,
  // all three whenever a pack came anywhere, 03.10.2026): the old mesh is drawn until the new one is done. One job per kind (MJOBS),
  // one stepped a frame: the one whose mesh has its edge nearest the boat (a larger slice when she is about to leave it); the others
  // wait where they are. Only a mesh with none before it, or one the boat has jumped well off (a teleport), is built at once.
  // (05.11.2026: with one job at a time the fine mesh waited behind the middle or far one until the boat had left it, and was then
  // built at once, 150-300 ms on a PC.)
  const MJOBS = new Map(), TJN = {st:{near:0, fine:0, mid:0, far:0}, near:0, fine:0, mid:0, far:0, now:0, ground:0, shore:0, water:0, rc:0};   // TJN: the jobs done (G3._debug.tjobs)
  const MESHMS = [3, 4, 5, 9];
  const boatIn = (o, m) => bv.x > o.x0 + m && bv.x < o.x0 + o.sx - m && bv.z > o.z0 + m && bv.z < o.z0 + o.sz - m;
  function meshTask(kind, cur, x0, z0, span, n, hf, done){
    const J = MJOBS.get(kind);
    if (!cur || !boatIn(cur, -Math.max(cur.sx * 0.25, 2000))){ if (J) MJOBS.delete(kind); TJN.now++; done(makeMesh(x0, z0, span, span, n, hf), false); return; }
    if (J && J.B.x0 === x0 && J.B.z0 === z0 && J.B.sx === span) return;   // on its way
    // one on its way that will still have the boat well inside is let finish (started again at every new spot of a moving boat it
    // never finished, and the mesh then jumped kilometres at once when she left the old one, and the sea map with it)
    // (and one past half way while the boat is still on it: started again it lost what it had done, and at slow frames never got done)
    if (J){ const B = J.B; if (B.sx === span && (boatIn(B, span * 0.2) || ((J.g || B.j > B.n / 2) && boatIn(B, span * 0.05)))) return; }
    TJN.st[kind]++; MJOBS.set(kind, {kind, cur, t0:performance.now(), B:meshBegin(x0, z0, span, span, n, hf), g:null, done, dirty:false});
  }
  let FRAMEMS = 16;
  // the frame's slice for the terrain's jobs: when the frames are slow anyway the meshes keep pace with the boat (at most 30 % of a
  // frame, 60 ms)
  const meshSlice = () => Math.max(MESHMS[QUAL.lvl], Math.min(60, 0.3 * FRAMEMS));
  // one slice a frame for all the terrain's jobs (SLICE_END, set in updateNear): the shore layer of the near mesh that is done
  // (groundStep: it is begun again with every new near mesh, so it must get done), then the meshes, the season's colours, the shore's and the fresh water's tiles (17h-shore.js, 17b-inland-water.js) get what is left, each at least a
  // little so it gets on (half of MESHMS, a tenth of a slow frame up to 20 ms) (they each had a slice of their own, and a frame with three of them was over 100 ms)
  let SLICE_END = 0;
  const sliceEnd = () => Math.max(SLICE_END, performance.now() + Math.max(MESHMS[QUAL.lvl] / 2, Math.min(20, 0.1 * FRAMEMS)));   // (a quarter of MESHMS left a beach tile undone after half a minute at SwiftShader's frame a second, havnshot)
  function meshStep(){
    // the job whose mesh has its edge nearest the boat (the fine mesh's is a few hundred metres off, the far one's tens of kilometres)
    // the oldest instead once it has waited 8 s, unless one is urgent: the far mesh waited for ever behind the others while new tiles
    // kept coming round the boat after a jump (teleport3d; taking turns every other frame was not enough at SwiftShader's slow frames)
    let J = null, best = Infinity, old = null;
    for (const Q of MJOBS.values()){ const o = Q.cur, d = Math.min(bv.x - o.x0, o.x0 + o.sx - bv.x, bv.z - o.z0, o.z0 + o.sz - bv.z); if (d < best){ best = d; J = Q; } if (!old || Q.t0 < old.t0) old = Q; }
    if (!J) return;
    let urgent = best < J.cur.sx * 0.12;
    if (!urgent && performance.now() - old.t0 > 8000) J = old;
    const end = urgent ? Math.max(SLICE_END, performance.now() + 2 * MESHMS[QUAL.lvl]) : sliceEnd();
    if (!J.g){ if (!meshRows(J.B, end)) return; J.g = meshEndG(J.B); }
    const M = sliceRun(J, end); if (!J.fin) return;
    MJOBS.delete(J.kind); TJN[J.kind]++; J.done(M, J.dirty);
    if (J.reseason && !M.freed) RCQ.push({m:M, g:recolorG(M, snowNow == null ? 0 : snowNow, true)});   // (the season turned while it was built)
  }
  // a new colour for the season (the snow line, the grass, ruska: 15-env-mooring.js) on every mesh, a slice a frame (all four meshes and
  // the units' patches at once were ~100 ms); a mesh being built takes the new season when it is done (meshDone)
  const RCQ = [];
  function recolorAll(sn){ RCQ.length = 0; for (const m of [TERR, MIDM, NEARM, FINEM, ...UPATCH]) if (m) RCQ.push({m, g:recolorG(m, sn, true)}); for (const J of MJOBS.values()) J.reseason = true; }
  function recolorStep(){
    const end = sliceEnd();
    while (RCQ.length && performance.now() < end){ const J = RCQ[0]; if (J.m.freed){ RCQ.shift(); continue; } sliceRun(J, end); if (J.fin){ RCQ.shift(); TJN.rc++; } }
  }
  // a pack has come: the meshes over its tile are built again (one being built over it goes again when it is done)
  function staleMesh(kind){ const m = kind === 'near' ? NEARM : kind === 'fine' ? FINEM : kind === 'mid' ? MIDM : TERR; if (m) m.stale = true; const J = MJOBS.get(kind); if (J) J.dirty = true; }
  function staleOver(pk){
    if (pk.kind === 'view' || pk.kind === 'fin'){ staleWater(pk); staleShore(pk); }   // the fresh water lies on the tile's ground (17b-inland-water.js)
    const bx = pk.kind === 'sjo' ? pk.box : null, T = bx ? (bx[2] - bx[0]) * 1000 : MAPD.man.tile * 1000, x0 = bx ? bx[0] * 1000 : pk.tile[0] * T, z0 = bx ? bx[1] * 1000 : pk.tile[1] * T;   // (a window of the chart's depths has its own box)
    for (const [m, kind] of [[NEARM, 'near'], [FINEM, 'fine'], [MIDM, 'mid'], [TERR, 'far']]){
      const J = MJOBS.get(kind); if (J){ const B = J.B; if (B.x0 < x0 + T && B.x0 + B.sx > x0 && B.z0 < z0 + T && B.z0 + B.sz > z0) J.dirty = true; }
      if (m && m.x0 < x0 + T && m.x0 + m.sx > x0 && m.z0 < z0 + T && m.z0 + m.sz > z0) m.stale = true;
    }
    // the buildings over the tile stood on the heights there were before: they are built again on the new ground (the houses
    // stood in the snow, sunk into the ground they were built over)
    const tk = pk.tile[0] + ':' + pk.tile[1];
    for (const [k, c] of CH) if (tileOf(k) === tk){ freeChunk(c); CH.delete(k); }
  }
  function updateFar(){
    if (TERR && !TERR.stale && TERR.sx === TERRW.spans[QUAL.lvl] && TERR.gn === QUAL.farN[QUAL.lvl] && Math.abs(bv.x - TERR.cx) < TERRW.move && Math.abs(bv.z - TERR.cz) < TERRW.move) return;
    TERRW.span = TERRW.spans[QUAL.lvl];
    const cx = Math.round(bv.x / TERRW.snap) * TERRW.snap, cz = Math.round(bv.z / TERRW.snap) * TERRW.snap;
    meshTask('far', TERR && TERR.sx === TERRW.span && TERR.gn === QUAL.farN[QUAL.lvl] ? TERR : null, cx - TERRW.span / 2, cz - TERRW.span / 2, TERRW.span, QUAL.farN[QUAL.lvl], terrNoFin, (M, dirty) => { const old = TERR; TERR = M; TERR.cx = cx; TERR.cz = cz; TERR.stale = dirty; shSeed(TERR, old); if (old) freeMesh(old); });
  }
  // sharp terrain in a 6 km corridor around the boat, rebuilt as it moves. The shadows are marched towards the sun in time slices
  // (SHMS ms a frame: 7 000 points a frame stalled the user's tablet for a third of a second, 03.10.2026): the fine ground near the
  // point, farther out the middle and far meshes' own heights, which are already in memory; ground under the sea is not marched.
  let shT = 0;
  const SHMS = [2, 3, 4, 8];
  function meshH(m, x, z){
    const n = m.gn, d = m.sx / (n - 1), gx = (x - m.x0) / d, gz = (z - m.z0) / d; if (!(gx >= 0 && gz >= 0 && gx < n - 1 && gz < n - 1)) return NaN;
    const i = gx | 0, j = gz | 0, fx = gx - i, fz = gz - j, h = m.h, k = j * n + i;
    return (h[k] * (1 - fx) + h[k + 1] * fx) * (1 - fz) + (h[k + n] * (1 - fx) + h[k + n + 1] * fx) * fz;
  }
  function shadeH(x, z, dd){ if (dd < 400) return terrH(x, z); let h = MIDM && !MIDM.stale ? meshH(MIDM, x, z) : NaN; if (h !== h && TERR) h = meshH(TERR, x, z); return h === h ? h : terrH(x, z); }
  // a new mesh starts with the shadows of the one it replaces where they overlap, so they do not flash while they are worked out
  function shSeed(m, old){
    if (!old || !old.sh || typeof old.x0 !== 'number' || old.gn === undefined) return;
    const n = m.gn, d = m.sx / (n - 1), on = old.gn, od = old.sx / (on - 1);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++){
      const gx = (m.x0 + i * d - old.x0) / od, gz = (m.z0 + j * d - old.z0) / od; if (!(gx >= 0 && gz >= 0 && gx <= on - 1 && gz <= on - 1)) continue;
      m.sh[j * n + i] = old.sh[Math.round(gz) * on + Math.round(gx)];
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, m.sb); gl.bufferData(gl.ARRAY_BUFFER, m.sh, gl.DYNAMIC_DRAW);
  }
  function updateShadows(){
    // the sun's direction in steps of 0.03 (it moved 0.01 every 20 s of play at 6x time, and each step started all the meshes again)
    const d = QUAL.lvl && PGFX.shadow !== false ? env.shadowDir : null, key = d ? d.map(v => (Math.round(v / 0.03) * 0.03).toFixed(2)).join(',') : 'flat';   // no shadows on low quality
    sunGridStep(key, d);
    const until = performance.now() + SHMS[QUAL.lvl];
    for (const m of [NEARM, FINEM, ...UPATCH, MIDM, TERR]){
      if (!m) continue;
      if (m.shKey !== key && !m.shJob && performance.now() - shT > 1500){ m.shJob = {i:0, key, d}; shT = performance.now(); }
      if (!m.shJob) continue;
      const J = m.shJob, N = m.h.length;
      if (!J.d || J.d[1] <= 0.005){ m.sh.fill(J.d ? 0 : 1, J.i, N); J.i = N; }
      else {
        const hl = Math.hypot(J.d[0], J.d[2]) || 1e-6, dx = J.d[0] / hl, dz = J.d[2] / hl, tE = J.d[1] / hl, far = m === TERR ? 25000 : 9000, st0 = m === TERR ? 160 : m === MIDM ? 60 : 25;
        let k = J.i;
        while (k < N){
          const end = Math.min(N, k + 24);
          for (; k < end; k++){
            const y0 = m.pos[k * 3 + 1]; if (y0 < -1){ m.sh[k] = 1; continue; }
            const x = m.o[0] + m.pos[k * 3], z = m.o[1] + m.pos[k * 3 + 2], y = Math.max(y0, 0) + 2; let lit = 1, dd = st0;
            while (dd < far){ const over = shadeH(x + dx * dd, z + dz * dd, dd) - (y + dd * tE); if (over > 0){ lit = over > 8 ? 0 : 0.35; if (!lit) break; } dd += st0 + dd * 0.07; }
            m.sh[k] = lit;
          }
          if (performance.now() > until) break;
        }
        J.i = k;
      }
      if (J.i >= N){ gl.bindBuffer(gl.ARRAY_BUFFER, m.sb); gl.bufferData(gl.ARRAY_BUFFER, m.sh, gl.DYNAMIC_DRAW); m.shKey = J.key; m.shJob = null; }
      break;   // one mesh per frame
    }
  }
  // The land's shadow for everything that is not the terrain's mesh (04.11.2026, Jonas: «Kjør på»): a boat, a house, a quay, the trees and
  // the sea in a fell's shadow were lit as in full sun, because only the terrain's own vertices had the shadow. SG is a grid round the
  // boat (256 x 256 over 3-6 km, about 12-16 m a cell) marched towards the light as the meshes are, from 2 m over the ground or the sea,
  // into a texture the lit shaders read (sunV in AIR, airSet). Each cell keeps the least clearance of its ray over the land (the tangent
  // of the angle), so the edge of the shadow is soft over about the sun's own width and the texture's own blend, not the meshes' three
  // steps. Worked out in time slices (SGW.ms a frame) into a new array while the last one is used, and done again when the light has
  // moved a step (the meshes' key) or the boat a quarter of the span; off on low quality, as the terrain's shadows are.
  const SG = {tex:null, on:false, x0:0, z0:0, span:1, cx:0, cz:0, key:'', lvl:-1, job:null, t:0};
  const SGW = {span:[0, 3072, 4096, 6144], n:[0, 256, 256, 384], ms:[0, 1.5, 2, 4], top:2300};
  function sunGridStep(key, d){
    const L = QUAL.lvl;
    if (!L || !d){ SG.on = false; SG.job = null; SG.key = ''; return; }
    if (!SG.job){
      const span = SGW.span[L], moved = Math.abs(bv.x - SG.cx) > span / 4 || Math.abs(bv.z - SG.cz) > span / 4;
      if (SG.key === key && SG.lvl === L && !moved) return;
      const now = performance.now(); if (now < SG.t) return; SG.t = now + 1000;
      const n = SGW.n[L], snap = span / 8, cx = Math.round(bv.x / snap) * snap, cz = Math.round(bv.z / snap) * snap;
      SG.job = {key, d, L, n, span, cx, cz, x0:cx - span / 2, z0:cz - span / 2, a:new Uint8Array(n * n), i:0};
    }
    const J = SG.job, N = J.n * J.n, until = performance.now() + SGW.ms[L];
    if (J.d[1] <= 0.005){ J.a.fill(0); J.i = N; }
    else {
      const hl = Math.hypot(J.d[0], J.d[2]) || 1e-6, dx = J.d[0] / hl, dz = J.d[2] / hl, tE = J.d[1] / hl, cell = J.span / J.n;
      let k = J.i;
      try {
        while (k < N){
          const end = Math.min(N, k + 32);
          for (; k < end; k++){
            const x = J.x0 + (k % J.n + 0.5) * cell, z = J.z0 + (((k / J.n) | 0) + 0.5) * cell, y = Math.max(terrH(x, z), 0) + 2;
            let m = 1, dd = 20;
            while (dd < 16000 && y + dd * tE < SGW.top){ const c = (y + dd * tE - shadeH(x + dx * dd, z + dz * dd, dd)) / dd; if (c < m){ m = c; if (m < -0.006) break; } dd += 20 + dd * 0.07; }
            J.a[k] = Math.round(255 * clamp(0.5 + m / 0.012, 0, 1));
          }
          if (performance.now() > until) break;
        }
      } catch (e){ SG.job = null; SG.t = performance.now() + 4000; return; }   // a block of the map not in yet: again in a while
      J.i = k;
    }
    if (J.i < N) return;
    sgUpload(J);
  }
  // the grid J into the texture and into use (also G3._debug.sunSet: a made-up grid for the tests)
  function sgUpload(J){
    if (!SG.tex) SG.tex = gl.createTexture();
    gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, SG.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, J.n, J.n, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, J.a);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.activeTexture(gl.TEXTURE0);
    Object.assign(SG, {on:true, a:J.a, x0:J.x0, z0:J.z0, span:J.span, cx:J.cx, cz:J.cz, key:J.key, lvl:J.L, job:null});
  }
  function updateMid(){
    const span = 22000, snap = 2000, cx = Math.round(bv.x / snap) * snap, cz = Math.round(bv.z / snap) * snap;
    if (MIDM && !MIDM.stale && MIDM.gn === QUAL.midN[QUAL.lvl] && Math.abs(cx - MIDM.cx) < 3000 && Math.abs(cz - MIDM.cz) < 3000) return;
    meshTask('mid', MIDM && MIDM.gn === QUAL.midN[QUAL.lvl] ? MIDM : null, cx - span / 2, cz - span / 2, span, QUAL.midN[QUAL.lvl], terrNoFin, (M, dirty) => { const old = MIDM; MIDM = M; MIDM.cx = cx; MIDM.cz = cz; MIDM.stale = dirty; shSeed(MIDM, old); if (old) freeMesh(old); });
  }
  // The fine ground's packs (Ø13 K1, 11.11.2026; 'fin', one a tile, 0.3-1.4 MB on Senja): asked for round the boat on High and Ultra
  // only, so Low and Middle fetch and unpack nothing new. A level chosen by hand (or «#qfix») counts at once; 'auto' must have held
  // High for 30 s of drawing first (the 3D behind the start screen counts, and that alone was over 10 s: fintest saw Low fetch
  // the pack), so a phone that starts at High and steps down never fetches them. When the level falls under High the layer is no
  // longer read, its unpacked blocks leave the map buffer at once (the packs themselves, 0.3-1.4 MB, stay), and the meshes and what
  // stands on the ground are built again, as when a pack comes. Asked every 2 s, as stream3d.
  let finT = -1e9, finHeld = 0;
  function finStream(){
    const now = performance.now(); if (now - finT < 2000) return; const dt = Math.min(4, (now - finT) / 1000); finT = now;
    if (FIN0 || !HG || !MAPD.L.fin) return;
    const hand = qualSet() !== 'auto' || QUAL.fix;   // (qualSet first: a level just chosen is in QUAL.lvl before it is read here; fintest saw Low fetch the pack)
    finHeld = QUAL.lvl >= 2 ? finHeld + dt : 0;
    const on = QUAL.lvl >= 2 && (finHeld >= 30 || hand), x = bv.x / 1000, z = bv.z / 1000, V = 7;
    if (on !== FINU){ FINU = on; for (const pk of mapPacksIn('fin', x - 30, z - 30, x + 30, z + 30)) if (pk.buf) staleOver(pk);
      if (!on){ const L = MAPD.L.fin; for (const [k, a] of MAPD.blk) if (k % 64 === L.id){ MAPD.blk.delete(k); MAPD.bytes -= a.byteLength; } L.b = null; L.bx = L.by = L.ox = L.oy = NaN; } }
    if (!on) return;
    for (const pk of mapPacksIn('fin', x - V, z - V, x + V, z + V)){
      if (pk.buf || pk.want3d) continue; pk.want3d = true;
      mapLoad(pk).then(() => { pk.want3d = false; if (FINU) staleOver(pk); }, e => { pk.want3d = false; console.error(e); });
    }
  }
  // The detail map's packs (DTM D2, steg 186, 02.12.2026; 'dtm', one a 10 km block, 0.7 MB on the median): asked for within DTMV km
  // of the boat on High and Ultra only (Jonas' choice B1), on the same terms as the fine ground: a level chosen by hand counts at once,
  // 'auto' must have held High for 30 s. Nothing is unpacked here (the 3D window of D3 does that). A pack farther than DTMDROP km is let
  // go (its bytes and any block of it in the map buffer): the browser's cache keeps it (the packs are immutable, and are not put in
  // IndexedDB, mapFetch), so a long trip on High does not gather them in memory. A pack that does not come is told once (console.error,
  // which the error trap sends) and asked for again after DTMWAIT ms, not every 2 s (the app without net). «#dtm0» asks for none
  const DTM0 = /dtm0/.test(location.hash), DTMV = 6, DTMDROP = 15, DTMWAIT = 120000, DTMIN = new Set();
  let dtmT = -1e9, dtmHeld = 0;
  function dtmStream(){
    const now = performance.now(); if (now - dtmT < 2000) return; const dt = Math.min(4, (now - dtmT) / 1000); dtmT = now;
    if (DTM0 || !MAPD.L.dtm) return;
    const x = bv.x / 1000, z = bv.z / 1000, L = MAPD.L.dtm;
    for (const pk of DTMIN){ const b = pk.block, dx = Math.max(0, Math.abs(x - b[0] * 10 - 5) - 5), dz = Math.max(0, Math.abs(z - b[1] * 10 - 5) - 5);
      if (dx > DTMDROP || dz > DTMDROP || !pk.buf){ DTMIN.delete(pk); if (!pk.buf) continue;
        const k = gridKey(b[0], b[1]) * 64 + L.id, a = MAPD.blk.get(k); if (a){ MAPD.blk.delete(k); MAPD.bytes -= a.byteLength; if (L.bx === b[0] && L.by === b[1]){ L.b = null; L.bx = L.by = L.ox = L.oy = NaN; } }
        pk.buf = null; pk.idx = null; pk.load = null; } }
    const hand = qualSet() !== 'auto' || QUAL.fix;   // (qualSet first, as finStream: a level just chosen is in QUAL.lvl before it is read)
    dtmHeld = QUAL.lvl >= 2 ? dtmHeld + dt : 0;
    if (!(QUAL.lvl >= 2 && (dtmHeld >= 30 || hand))) return;
    for (const pk of mapPacksIn('dtm', x - DTMV, z - DTMV, x + DTMV, z + DTMV)){
      if (pk.buf || pk.want3d || now - (pk.failT || -1e9) < DTMWAIT) continue; pk.want3d = true;
      mapLoad(pk).then(() => { pk.want3d = false; DTMIN.add(pk); }, e => { pk.want3d = false; if (!pk.failT) console.error(e); pk.failT = performance.now(); });
    }
  }
  function updateNear(){
    SLICE_END = performance.now() + meshSlice();
    berthPits(); npcPits(); stream3d(); finStream(); dtmStream(); dtmStep(); nearWanted(); if (picStop(2)) return true; fineWanted(); if (picStop(3)) return true; updateMid(); if (picStop(4)) return true; updateFar(); if (GJOB) groundStep(); meshStep(); if (RCQ.length) recolorStep(); tileStep(); if (LMJOB) lmStep();   // the near mesh first when more than one is due
  }
  function nearWanted(){
    const span = QUAL.near[QUAL.lvl][cam.dist > 1200 ? 1 : 0], snap = span / 10, cx = Math.round(bv.x / snap) * snap, cz = Math.round(bv.z / snap) * snap;
    const nn = QUAL.nearN[QUAL.lvl];
    if (NEARM && !NEARM.stale && NEARM.sx === span && NEARM.gn === nn && Math.abs(cx - NEARM.cx) < span / 5 && Math.abs(cz - NEARM.cz) < span / 5) return;
    meshTask('near', NEARM && NEARM.sx === span && NEARM.gn === nn ? NEARM : null, cx - span / 2, cz - span / 2, span, nn, (x, z) => terrCoarse(x, z, span / (nn - 1)), (M, dirty) => { const old = NEARM; NEARM = M; NEARM.cx = cx; NEARM.cz = cz; NEARM.stale = dirty; shSeed(NEARM, old); if (old) freeMesh(old); buildPatches(); buildGround(); });
  }
  // The fine ground round the boat (04.10.2026, the user: the 3D world is to follow the vector coast, so breakwaters, harbours and quays
  // come out right): about 4 m between the points over a kilometre, where the near mesh has 12-47 m, so a breakwater 8 m wide or a skerry
  // gets its shape from the fine coast (terrRaw); the near mesh has a hole under it. Built like the others, a few rows a frame.
  const FINEW = {span:[768, 1024, 1024, 1024], n:[192, 256, 256, 384]};
  function fineWanted(){
    if (!NEARM) return;
    const span = FINEW.span[QUAL.lvl], n = FINEW.n[QUAL.lvl], snap = span / 8, cx = Math.round(bv.x / snap) * snap, cz = Math.round(bv.z / snap) * snap;
    if (FINEM && !FINEM.stale && FINEM.sx === span && FINEM.gn === n && Math.abs(cx - FINEM.cx) < span / 5 && Math.abs(cz - FINEM.cz) < span / 5) return;
    meshTask('fine', FINEM && FINEM.sx === span && FINEM.gn === n ? FINEM : null, cx - span / 2, cz - span / 2, span, n, (x, z) => terrCoarse(x, z, span / (n - 1)), (M, dirty) => { const old = FINEM; FINEM = M; FINEM.cx = cx; FINEM.cz = cz; FINEM.stale = dirty; shSeed(FINEM, old); if (old) freeMesh(old); buildPatches(); });   // (its colours are this season's already: meshEndG)
  }
  const WEED = [0.27, 0.24, 0.13], WEED2 = [0.22, 0.2, 0.12], BARN = [0.5, 0.49, 0.45];   // rockweed and barnacles in the tidal zone
  // the land cover's own ground (G1, coverAt): the heaths of crowberry, heather and dwarf birch (ESA's 'shrub', most of the fells along
  // the coast), the lichen and the sparse grass of the high ground ('moss'), the bogs, the fields, bare rock and gravel, and the town's
  // ground; each from its straw colour (late autumn to spring) to its summer one by grassNow
  const COVC = {heath:[[0.43, 0.36, 0.27], [0.33, 0.37, 0.22]], lichen:[[0.6, 0.59, 0.51], [0.55, 0.56, 0.44]], bog:[[0.6, 0.5, 0.31], [0.45, 0.47, 0.25]],
    field:[[0.52, 0.45, 0.32], [0.37, 0.46, 0.23]], meadow:[[0.55, 0.5, 0.34], [0.38, 0.47, 0.25]], gravel:[0.46, 0.45, 0.42], town:[0.42, 0.43, 0.38],
    sand:[0.76, 0.73, 0.62], scree:[0.52, 0.51, 0.48], shingle:[0.56, 0.55, 0.51]};
  // the satellites' summer colour (G3) in the game's colours: Sentinel-2's true colour (TCI, a linear stretch of the reflectance) to the
  // albedo the palette is set in, per channel (SATK, SATG fitted on Senja against the classes' summer colours); #sat0 in the address
  // leaves it out (for comparison)
  const SATON = !/sat0/.test(location.hash), SATW = 0.85, SATK = [0.8, 0.8, 1.02], SATG = [0.455, 0.455, 0.667];   // (fitted on the Finnsnes tile 29.10.2026: forest, heath, field, bog, lichen fell, bare ground)
  const satCol = (r, g, b) => [SATK[0] * Math.pow(r / 255, SATG[0]), SATK[1] * Math.pow(g / 255, SATG[1]), SATK[2] * Math.pow(b / 255, SATG[2])];
  const birch0S = () => [0.25, 0.33, 0.22];
  // a mesh's colours and materials for the season (snow line, grass, ruska); recolorG does it a slice at a time (it yields when the
  // frame's slice is spent, sliceDue) and puts the arrays into the mesh's buffers at the end when 'upload' (a mesh being built is given
  // its buffers by meshEndG); one freed meanwhile is left
  function recolor(m, snow){ runAll(recolorG(m, snow, true)); }
  function* recolorG(m, snow, upload){
    const {slope, nz, col, h, fo, mat, cv, ck} = m;
    if (cv && !m.cov) m.cov = new Float32Array(h.length * 4);
    if (upload && m.cov && !m.vb) m.vb = buf(m.cov, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW);
    const cov = m.cov, gs = grassNow(), cc = k => mix3(COVC[k][0], COVC[k][1], gs), [ry, rl] = ruskNow();
    // ruska: the heath's bilberry, crowberry and dwarf birch red-brown, the bog's sedge rust, the birch woods yellow while the leaves hang
    const heath = mix3(cc('heath'), [0.5, 0.26, 0.15], ry * 0.85), lichen = cc('lichen'), bogc = mix3(cc('bog'), [0.6, 0.42, 0.22], ry * 0.6), field = cc('field'), meadow = cc('meadow');
    const gr = grassNow(), grass = mix3([0.5, 0.46, 0.33], [0.36, 0.43, 0.28], gr), birch = mix3([0.33, 0.3, 0.26], [0.25, 0.33, 0.22], gr), shore = [0.5, 0.49, 0.44], bed = [0.3, 0.3, 0.27];
    const woodC = mix3(birch, [0.52, 0.44, 0.14], ry * rl * 0.8);   // the birch woods yellow in ruska while the leaves hang
    // the classes' colours in the cover layer's order (03-berths-naust.js coverAt), flat, so the sum per point allocates nothing
    const FR = new Float32Array(12);
    const CP = [woodC, heath, meadow, field, bogc, lichen, COVC.gravel, lichen, mix3(COVC.town, meadow, 0.5), COVC.sand, COVC.scree, COVC.shingle], PT = new Float32Array(36);
    for (let k = 0; k < 12; k++){ PT[k * 3] = CP[k][0]; PT[k * 3 + 1] = CP[k][1]; PT[k * 3 + 2] = CP[k][2]; }
    // the classes' colours in summer (full green, no ruska): what the satellites' colour is measured against (G3)
    const ccS = k => COVC[k][1], CPS = [birch0S(), ccS('heath'), ccS('meadow'), ccS('field'), ccS('bog'), ccS('lichen'), COVC.gravel, ccS('lichen'), mix3(COVC.town, ccS('meadow'), 0.5), COVC.sand, COVC.scree, COVC.shingle], PTS = new Float32Array(36);
    for (let k = 0; k < 12; k++){ PTS[k * 3] = CPS[k][0]; PTS[k * 3 + 1] = CPS[k][1]; PTS[k * 3 + 2] = CPS[k][2]; }
    const asph = [0.3, 0.31, 0.32], gravel = [0.47, 0.45, 0.41], pv = m.pv;   // a harbour unit's fill and the flat land by it (unitPatch)
    // the high Arctic (H1b R3, 04.11.2026): north of 71.5° N the glaciers come down towards the sea (on Svalbard they calve into it) and
    // the bare rock starts lower; the mainland (f = 0) is as before
    const llA = m.o ? natLL({x:m.o[0] / 1000, y:m.o[1] / 1000}) : null, fA = llA ? sstep(71.5, 74.5, llA.lat) : 0;
    const glLo = 120 - 118 * fA, glHi = 220 - 208 * fA, rkLo = 280 - 180 * fA, rkHi = 420 - 220 * fA;
    // the rock (0.33, 0.35, 0.37) and the snow (0.9, 0.92, 0.95) are laid on in the fragment shader (terFS) by the weights in mat, so their
    // edges can be sharpened per pixel; the colour here is the ground under them
    for (let i = 0; i < h.length; i++){
      const y = h[i], n = nz[i]; let c, R = 0, wood = 0, sn = 0, p = 0, satHere = 0;
      if (y < 0) c = bed;
      else {
        const alt = y < rkLo ? 1 : sstep(rkHi, rkLo, y);   // bare rock above the vegetation
        c = mix3(grass, birch, n);
        if (y < 3.5) c = mix3(shore, c, y / 3.5);
        // the tidal zone along the whole coast, as under Father's naust (Jonas 07.10.2026: «det ser litt dumt ut når den eneste plassen det
        // er tang og rur i verden er rundt stolpene til naustet»): rockweed up to about the high water, a pale band of barnacles above it
        const tw = 1 - sstep(0.9, 1.5, y), tb = sstep(0.9, 1.4, y) * (1 - sstep(1.7, 2.3, y));
        if (tw > 0 || tb > 0){ c = mix3(c, mix3(WEED, WEED2, sstep(0.4, 0.7, n)), tw * (1 - sstep(0.5, 0.85, slope[i]) * 0.5)); c = mix3(c, BARN, tb * 0.55); }
        // birch woods below the tree line stay dark through the snow; steep faces show bare rock
        const rs = sstep(0.32, 0.7, slope[i]); wood = Math.max(y < 320 ? sstep(0.42, 0.62, n) * sstep(320, 200, y) : 0, fo ? fo[i] * sstep(420, 260, y) * 0.9 : 0) * (1 - rs);
        R = 1 - alt * (1 - rs * 0.75);
        let gl0 = 0;
        if (cv){
          // a point without the land cover within 500 m (coverAt looks out in rings; a tile without the layer) gets heath in the same
          // style, split by the height below; a mesh with both styles stretched a corner's colour over its coarse triangles (a light wedge
          // and a dark band at Hammerfest, 28.10.2026)
          let src = cv, o = i * COVS;
          if (!ck[i]){ FR.fill(0); FR[1] = 255; src = FR; o = 0; }   // (heath, split by the height below; no wood: the old rule's wood made dark patches on bare fells)
          // the land cover where it is known: the ground's colour from the classes' shares, the wood from the forest (and a little from the
          // heaths' dwarf birch), the rock from bare ground and the lichen fells besides the steepness and the height (the summits are
          // stonier than ESA's 10 m classes show: the heath on Senja's tops reads as green to the top otherwise)
          const F = src[o] / 255, SH = src[o + 1] / 255, GR = src[o + 2] / 255, CR = src[o + 3] / 255, WE = src[o + 4] / 255, MO = src[o + 5] / 255, BA = src[o + 6] / 255, SN = src[o + 7] / 255, UR = src[o + 8] / 255, SA = src[o + 9] / 255, SC = src[o + 10] / 255, SG = src[o + 11] / 255;
          // ESA's heath ('shrub') and lichen fell ('moss') are one share here, split by the height (heath low, lichen and stone over 150-450 m)
          // with a little noise: ESA draws the line between them differently on each side of its 3 x 3 degree squares (a straight line
          // across Kvaløya at Hammerfest, 24° E, 28.10.2026), so its own split would draw that line in the game
          const HM = SH + MO, lam = clamp(0.12 + 0.8 * sstep(150, 450, y + (n - 0.5) * 140), 0, 1), SHn = HM * (1 - lam), MOn = HM * lam;
          let r = (SHn * PT[3] + MOn * PT[15]) * 255, g = (SHn * PT[4] + MOn * PT[16]) * 255, b = (SHn * PT[5] + MOn * PT[17]) * 255;
          for (let k = 0; k < 12; k++){ if (k === 1 || k === 5) continue; const w = src[o + k]; if (w){ r += w * PT[k * 3]; g += w * PT[k * 3 + 1]; b += w * PT[k * 3 + 2]; } }
          const v = (0.93 + 0.14 * n) / 255, cg = [r * v, g * v, b * v];   // (a town's ground is half gardens: its colour in CP)
          // the satellites' summer colour where it is known (G3, satAt): the ground as Sentinel-2 saw it from mid June to August, in the
          // game's colours (SATK), with the season laid on as the classes' colour now over their colour in summer, so the ruska, the
          // straw of spring and autumn and the snow come as before; the classes' own colour keeps a little of the say (SATW)
          const s0 = ck[i] && SATON ? cv[i * COVS + 12] : 0;
          if (s0){
            let rS = (SHn * PTS[3] + MOn * PTS[15]) * 255, gS = (SHn * PTS[4] + MOn * PTS[16]) * 255, bS = (SHn * PTS[5] + MOn * PTS[17]) * 255;
            for (let k = 0; k < 12; k++){ if (k === 1 || k === 5) continue; const w = src[o + k]; if (w){ rS += w * PTS[k * 3]; gS += w * PTS[k * 3 + 1]; bS += w * PTS[k * 3 + 2]; } }
            const sat = satCol(s0, cv[i * COVS + 13], cv[i * COVS + 14]), rr = [r / Math.max(rS, 1), g / Math.max(gS, 1), b / Math.max(bS, 1)];
            // (in a town the satellites see roofs and asphalt the game draws itself: there the gardens keep more of the say)
            const sw = SATW * (1 - 0.3 * src[o + 8] / 255);   // (0.55 drew the towns' straight edges as a lighter square, Hammerfest 29.10.2026)
            // (roofs, asphalt and concrete are nearly white from above: a town's ground, and the bare ground low by the sea, is held to a dull grey, steg 330)
            const tk = Math.min(1, UR + BA * sstep(30, 8, y)), lum = 0.3 * sat[0] + 0.59 * sat[1] + 0.11 * sat[2]; if (tk > 0 && lum > 0.47){ const f = 1 - tk * (1 - 0.47 / lum); sat[0] *= f; sat[1] *= f; sat[2] *= f; }
            for (let q = 0; q < 3; q++) cg[q] = cg[q] * (1 - sw) + sat[q] * clamp(rr[q], 0.5, 2) * (0.96 + 0.08 * n) * sw;
            satHere = 1;
          }
          c = y < 3.5 ? mix3(shore, cg, y / 3.5) : cg;
          if (tw > 0 || tb > 0){ c = mix3(c, mix3(WEED, WEED2, sstep(0.4, 0.7, n)), tw * (1 - sstep(0.5, 0.85, slope[i]) * 0.5)); c = mix3(c, BARN, tb * 0.55); }
          wood = (F * 0.95 + SHn * 0.12) * sstep(440, 260, y) * (1 - rs);
          R = Math.max(R, BA * 0.95, MOn * 0.45, SC * 0.85, SG * 0.5);   // the rock above the vegetation (280-420 m) and on the steep faces as before
          gl0 = SN * sstep(glLo, glHi, y);   // snow fields and glaciers that lie through the summer (ESA's 'snow', seen in August)
          // the high Arctic where the satellites see the ground (H1b R3): the mainland's pale lichen carpet is laid on less (Svalbard's
          // 'moss' is dark moss and gravel tundra; with the carpet in full the flats at Longyearbyen read as frost-white). Less of the
          // shader's grey rock as well was tried and made the fells whiter, not more natural (the gravel is light in the satellites' colour)
          if (cov){ cov[i * 4] = WE; cov[i * 4 + 1] = CR; cov[i * 4 + 2] = SHn; cov[i * 4 + 3] = 1 + MOn * (1 - 0.8 * fA * satHere); }
        } else if (cov){ cov[i * 4] = cov[i * 4 + 1] = cov[i * 4 + 2] = cov[i * 4 + 3] = 0; }
        p = pv ? pv[i] : 0; sn = Math.max(sstep(snow - 60, snow + 60, y + n * 90) * (1 - rs * 0.85) * (1 - wood * 0.55), gl0 * (1 - rs * 0.6)) * (1 - p * 0.6) * sstep(1.5, 2.3, y);   // no snow where the tide comes
        R *= 1 - p;
        c = mix3(c, birch, wood * 0.6 * (satHere ? 1 - SATW * 0.85 : 1));   // (the satellites see the woods' darkness already)
        if (p) c = mix3(c, mix3(asph, gravel, sstep(0.4, 0.75, n) * 0.7 + (1 - p) * 0.3), p);
      }
      col[i * 3] = c[0]; col[i * 3 + 1] = c[1]; col[i * 3 + 2] = c[2];
      mat[i * 4] = R; mat[i * 4 + 1] = wood; mat[i * 4 + 2] = sn; mat[i * 4 + 3] = p;
      if ((i & 511) === 511 && sliceDue()){ yield; if (m.freed) return; }
    }
    if (!upload || m.freed) return;
    gl.bindBuffer(gl.ARRAY_BUFFER, m.mb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, mat);
    if (m.vb){ gl.bindBuffer(gl.ARRAY_BUFFER, m.vb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, cov); }
    gl.bindBuffer(gl.ARRAY_BUFFER, m.cb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, col);
  }

  // ---------- the breakwaters' armour stones: a mesh a breakwater, drawn only within STONE_R of the eye (beyond it a stone is less than a
  // pixel; the faces' normals come from the pixels' derivatives, and thousands of stones too small to see stalled SwiftShader for seconds
  // a frame, 03.10.2026) ----------
  const STONES = [], STONE_R = 1500;
  function stonesOf(list, build){
    const sm = MB(); build(sm); if (!sm.p.length) return;
    let x0 = 1e18, z0 = 1e18, x1 = -1e18, z1 = -1e18; for (let i = 0; i < sm.p.length; i += 3){ x0 = Math.min(x0, sm.p[i]); z0 = Math.min(z0, sm.p[i + 2]); x1 = Math.max(x1, sm.p[i]); z1 = Math.max(z1, sm.p[i + 2]); }
    list.push({mesh:sm.mesh([(x0 + x1) / 2, (z0 + z1) / 2]), x0, z0, x1, z1});
  }
  function drawStones(list, TM, eye){
    for (const q of list){ const dx = Math.max(q.x0 - eye[0], 0, eye[0] - q.x1), dz = Math.max(q.z0 - eye[2], 0, eye[2] - q.z1); if (dx * dx + dz * dz < STONE_R * STONE_R) drawLit(q.mesh, TM); }
  }
