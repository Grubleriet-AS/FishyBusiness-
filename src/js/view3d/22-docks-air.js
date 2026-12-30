  // ---------- the coast harbours' floating docks and mooring buoys (core/05-vessels.js moorHarbour, tools/harbour/brygge.py) ----------
  // The landing block on the shore at the dock's root, the aluminium gangway hinged on it and resting on the first pontoon with its
  // rollers (steeper at low water), the concrete pontoons riding the tide, the last with its ladder and life ring; the buoys on the swell.
  let DKM = null;
  function buildDocks(){
    DKM = false; if (typeof glbHas !== 'function' || !glbHas('brygge')) return;
    const up = nm => { const o = glbPart('brygge', nm); return o ? {pb:buf(asF32(o.p)), nb:buf(asF32(o.n)), cb:buf(asF32(o.c)), n:o.p.length / 3} : null; };
    DKM = {kar:up('landkar'), gang:up('landgang'), pon:up('ponton'), end:up('ponton_end'), fin:up('finger'), boye:up('boye'), kaib:up('kai_betong'), ktre:up('kai_tre')};
    if (!DKM.pon || !DKM.gang) DKM = false; else DKM.fill = quayFill();
  }
  // the fill behind a quay built out over the shore (core/07-harbours.js quayOut): a unit box, x -0.5..0.5 along the face, y 0..1 up,
  // z -1..0 in towards the land, in kai_betong's own concrete (its deck and its wall, read from the model), scaled to the bays' length,
  // from 3 m under mean sea level to the deck and from the back of the quay's deck in onto the shore
  function quayFill(){
    const o = glbPart('brygge', 'kai_betong'); let top = [0.56, 0.56, 0.54, 0.2], side = [0.5, 0.5, 0.48, 0.2], ty = -1e9;
    if (o) for (let i = 0; i < o.p.length / 3; i++){ const c = [o.c[i * 4], o.c[i * 4 + 1], o.c[i * 4 + 2], o.c[i * 4 + 3]], y = o.p[i * 3 + 1];
      if (o.n[i * 3 + 1] > 0.9 && y < 2.45 && y > ty && o.p[i * 3 + 2] < -1){ ty = y; top = c; }
      if (Math.abs(o.n[i * 3]) > 0.9 && Math.abs(o.p[i * 3]) > 2.95 && y > 0.6 && y < 2.0) side = c; }
    const B = VB(), q = (a, b, c, d, k) => B.quad(a, b, c, d, k);
    q([-0.5, 1, 0], [0.5, 1, 0], [0.5, 1, -1], [-0.5, 1, -1], top);
    q([-0.5, 0, -1], [0.5, 0, -1], [0.5, 1, -1], [-0.5, 1, -1], side); q([0.5, 0, 0], [-0.5, 0, 0], [-0.5, 1, 0], [0.5, 1, 0], side);
    q([-0.5, 0, 0], [-0.5, 0, -1], [-0.5, 1, -1], [-0.5, 1, 0], side); q([0.5, 0, -1], [0.5, 0, 0], [0.5, 1, 0], [0.5, 1, -1], side);
    return upA(B);
  }
  function drawDocks(eye, t, VP){
    if (typeof MOOR === 'undefined') return;
    const R = 1500, H = [];
    for (const tl of vecTilesIn(eye[0] - R, eye[2] - R, eye[0] + R, eye[2] + R)) for (const h of tl.npc || []) if (h.moorVer === MOOR.ver && Math.hypot(h.x * 1000 - eye[0], h.y * 1000 - eye[2]) < R + 500) H.push(h);
    if (DKM === null) buildDocks(); if (!DKM) return;   // (on with no harbour of the coast's boats near: the player's quays below)
    nSetup(VP); const tide = env.tide || 0;
    // the berths the company holds along a quay face or the shore of a harbour (core/07e-havn.js): a quay front where she lies, in 6 m
    // bays, its top 2.4 m over mean sea level: concrete at a quay (kai_betong: the face at z = 0, the deck back to z = -5), and a timber
    // pier on piles along the shore for a boat under 15 m (kai_tre: 4.2 m wide about z = 0, so its middle 2.3 m in from the face); the
    // piers are drawn already
    // (quayMod: n bays of 6 m along the face about the berth's middle, their front f.out out from the face where the quay is built out
    // over the 3D shore (quayOut, 03.11.2026), and behind the quay's deck the fill in onto the shore (3 m in from a coast face, 1.5 m in
    // under a pier's or a quay's own deck, kinds 0 and 2, which are drawn a centimetre lower there so their decks do not fight). A timber
    // pier for a boat under 15 m by the shore when one bay of it reaches the land; else concrete.)
    // The naust's and a rorbu's own pile quay (f.tre) is met by timber: rows of kai_tre side by side from her out to it.
    const quayMod = (f, L) => { let yaw = Math.atan2(-f.uz, f.ux); if (-f.uz * f.nx + f.ux * f.nz < 0) yaw += Math.PI;
      const out = f.out || 0, inl = f.kind === 3 ? 3 : f.tre ? 0.5 : 1.5, y0 = f.kind === 3 ? 0 : -0.012;
      const tre = DKM.ktre && (f.tre || f.kind === 3 && L < 15 && out <= 2.2), M = tre ? DKM.ktre : DKM.kaib, n = Math.ceil((L + 4) / 6);
      // (timber: the row along her where she lies, and a gangway one bay wide in to the pile quay behind, as a jetty is built: before
      // 14.11.2026 every row went her whole length, a 17 by 24 m deck of timber at the naust on Kvitsøy, 16 m out; Jonas: «Hvorfor er det
      // bygget 4 kaier utpå hverandre? det ser jo helt sykt ut»)
      const rows = tre ? Math.max(1, Math.ceil((out + inl) / 4.2)) : 1;
      for (let r = 0; r < rows; r++){ const bk = (tre ? 2.3 + 4.2 * r : 0) - out;
        for (let k = 0; k < n; k++){ const a = r ? 0 : (k - (n - 1) / 2) * 6; if (r && k) break; drawN(M, model(f.x + f.ux * a - f.nx * bk - eye[0], y0 - eye[1], f.z + f.uz * a - f.nz * bk - eye[2], yaw, 0, 0)); } }
      const D = out + inl - 5; if (tre || D <= 0.05 || !DKM.fill) return;
      const sx = n * 6, sy = FDOCK.QTOP + 3;   // (M4.S is uniform: the box is scaled on its own axes here)
      drawN(DKM.fill, chain(model(f.x + f.nx * (out - 5) - eye[0], y0 - 3 - eye[1], f.z + f.nz * (out - 5) - eye[2], yaw, 0, 0), new Float32Array([sx,0,0,0, 0,sy,0,0, 0,0,D,0, 0,0,0,1]))); };
    // (a berth of the harbour's own boats with a quay of the game's: at a fish plant's coast face, or built out over the shore)
    const ownQuay = f => f && !f.dock && (f.mod || (f.out || 0) > 0.3);
    if (DKM.kaib && typeof havnStore === 'function'){ const st = havnStore();
      for (const id in st.s){ const s = st.s[id], f = s.face; if (!s.vid || !f || f.dock || !(f.kind === 2 || f.kind === 3 || (f.out || 0) > 0.3) || Math.hypot(f.x - eye[0], f.z - eye[2]) > R) continue;
        const bp = f.out === undefined && typeof berthPose === 'function' ? berthPose(id, s.vtype) : null; quayMod(bp ? Object.assign({}, f, {out:bp.face.out}) : f, s.L); } }
    // where the boat lies at a harbour's quay, the naust or a rorbu with the quay built out to her over the shore (berthPose face.out;
    // the held berths are above)
    if (DKM.kaib && typeof berthNow === 'function'){ const bp = berthNow(), f = bp && bp.face; if (f && !f.unit && (f.out || 0) > 0.3 && !(typeof isBerth === 'function' && isBerth(S.boat.port)) && Math.hypot(f.x - eye[0], f.z - eye[2]) <= R) quayMod(f, bp.Lb); }
    // the harbours' own boats and Senja's fleet where the game sets a quay along the berth (a fish plant's quay mapped as the coastline
    // alone: 07-harbours.js quayReal, face.mod; L1, choice 1)
    if (DKM.kaib){
      for (const h of H) for (const b of h.boats){ const f = b.moored && b.moored.face; if (ownQuay(f) && Math.hypot(f.x - eye[0], f.z - eye[2]) <= R) quayMod(f, b.L); }
      if (typeof FLEET !== 'undefined' && typeof fleetBerth === 'function') FLEET.forEach((f, i) => { if (Math.hypot(f.hp[0] * 1000 - eye[0], f.hp[1] * 1000 - eye[2]) > R + 600) return; const m = fleetBerth(i); if (m && ownQuay(m.face)) quayMod(m.face, f.L); });
    }
    for (const h of H){
      for (const d of h.docks || []){ const [ox, oz] = d.o, [nx, nz] = d.n; if (Math.hypot(ox - eye[0], oz - eye[2]) > R) continue;
        const yaw = Math.atan2(-nz, nx), fl = tide + FDOCK.FB, top = FDOCK.QTOP + 0.16, dh = top - fl, run = Math.sqrt(Math.max(1, FDOCK.GL * FDOCK.GL - dh * dh));
        if (DKM.kar) drawN(DKM.kar, model(ox - eye[0], -eye[1], oz - eye[2], yaw, 0, 0));
        // the pontoons heave a little with the swell where they lie, the whole string as one
        const sm = d.s0 + d.np * FDOCK.PL / 2, wx = ox + nx * sm, wz = oz + nz * sm, y = tide + (seaH(wx, wz, t) - tide) * 0.3;
        for (let k = 0; k < d.np; k++){ const s = d.s0 + FDOCK.PL * (k + 0.5);
          drawN(k === d.np - 1 && DKM.end ? DKM.end : DKM.pon, model(ox + nx * s - eye[0], y - eye[1], oz + nz * s - eye[2], yaw, 0, 0)); }
        drawN(DKM.gang, model(ox - eye[0], top - eye[1], oz - eye[2], yaw, 0, -Math.atan2(dh - (y - tide), run)));
      }
      if (DKM.boye) for (const b of h.boats){ const q = b.moored && b.moored.buoy; if (!q) continue; const x = q.x * 1000, z = q.y * 1000;
        if (Math.hypot(x - eye[0], z - eye[2]) > R) continue;
        const y = seaH(x, z, t), sx = (seaH(x + 0.5, z, t) - seaH(x - 0.5, z, t)), sz = (seaH(x, z + 0.5, t) - seaH(x, z - 0.5, t));
        drawN(DKM.boye, model(x - eye[0], y - eye[1], z - eye[2], 0, -sz * 0.8, sx * 0.8)); }
    }
    gl.useProgram(PL.p);
  }
  // ---------- the floating docks among the packs' piers (01c-vec.js flyteTile, tools/harbour/brygge.py; tilbakemelding #94) ----------
  // (built a dock a step in the tile's statics job, tileStatics: floatJob)
  // Each dock's lines become the harbour's modules: pontoons of 12 m along a line of 1.6 m and wider (scaled along to fit each leg and
  // across to its width), the end pontoon with its ladder and life ring at an open end, fingers of 8 m from the end where they join; at
  // an end with land or a pier within 10 m beyond it, the abutment there and the gangway down onto the dock (one a dock, the nearest).
  // Within FLNEAR of the eye (by the quality level) the modules in sight are drawn (800 to 1 600 triangles each, one draw each; the
  // densest marinas, round Oslo, have some 300 within 350 m); the whole tile as low boxes in one mesh, a little
  // inside the modules so they cover them near. Both ride the tide, the modules heaving a little with the swell. The camera's solids
  // are the decks from below the water to over the rails.
  const FLT = new Map(), FLNEAR = [150, 250, 350, 450];   // by QUAL.lvl
  const distPL = (x, z, p) => { let b = 1e9; for (let i = 0; i + 1 < p.length; i++){ const [ax, az] = p[i], [bx, bz] = p[i + 1], dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz || 1e-9, u = clamp(((x - ax) * dx + (z - az) * dz) / L2, 0, 1); b = Math.min(b, Math.hypot(ax + dx * u - x, az + dz * u - z)); } return b; };
  // a module's matrix but for its place: turned to (ux, uz) and scaled sx along, sz across (the place is set as it is drawn)
  const flM = (ux, uz, sx, sz) => new Float32Array([ux * sx, 0, uz * sx, 0, 0, 1, 0, 0, -uz * sz, 0, ux * sz, 0, 0, 0, 0, 1]);
  function floatFree(k){ const F = FLT.get(k); if (F && F.mesh && gl) freeMesh(F.mesh); FLT.delete(k); }
  function floatJob(t, FD, solid){
    const far = MB(), docks = [], DK = [0.42, 0.36, 0.3], SD = [0.6, 0.6, 0.58], P = FDOCK;
    const box = (x, z, ux, uz, w, l) => far.box(x, -0.35, z, w, 0.77, l, SD, Math.atan2(ux, uz), DK);
    // the tile's lines with their boxes: an end within 1.5 m of another line, of this dock or another (OpenStreetMap often has each arm
    // of a dock as a pier of its own), is joined there
    const LS = []; for (const d of FD) for (const L of d.L){ let x0 = 1e18, z0 = 1e18, x1 = -1e18, z1 = -1e18; for (const [x, z] of L.p){ x0 = Math.min(x0, x); z0 = Math.min(z0, z); x1 = Math.max(x1, x); z1 = Math.max(z1, z); } LS.push({L, x0, z0, x1, z1}); }
    const joinedAt = (x, z, self) => LS.some(o => o.L !== self && x > o.x0 - 2 && x < o.x1 + 2 && z > o.z0 - 2 && z < o.z1 + 2 && distPL(x, z, o.L.p) < 1.5);
    const dock = d => {
      const D = {mx:d.mx, mz:d.mz, r:0, mods:[]};
      // the open ends of its pontoon lines, each with how far beyond it land or a pier is (within 10 m): the nearest has the dock's one
      // gangway, one that lies against land (3 m) nothing, the others the end pontoon
      const LP = [], ends = [];
      for (const L of d.L){
        const p = L.p.slice(), n = p.length; if (n < 2) continue;
        const fin = L.w < 1.6, j0 = joinedAt(p[0][0], p[0][1], L), j1 = joinedAt(p[n - 1][0], p[n - 1][1], L);
        if (fin && !j0 && j1) p.reverse();   // a finger from where it joins
        const E = {L, p, fin, e:[null, null]}; LP.push(E); if (fin) continue;
        for (const [k, e, f] of [[0, p[0], p[1]], [1, p[n - 1], p[n - 2]]]){ if (k ? j1 : j0) continue;
          const dx = e[0] - f[0], dz = e[1] - f[1], l = Math.hypot(dx, dz) || 1, ox = dx / l, oz = dz / l; let sd = null;
          for (let s = 1; s <= 10 && sd === null; s++) if (solid(e[0] + ox * s, e[1] + oz * s)) sd = s;
          ends.push({E, k, e, ox, oz, sd}); E.e[k] = 'end'; }
      }
      const g = ends.filter(q => q.sd !== null).sort((a, b) => a.sd - b.sd)[0];
      for (const q of ends){
        if (q === g){ const x = q.e[0] + q.ox * q.sd, z = q.e[1] + q.oz * q.sd; q.E.e[q.k] = 'gang';
          D.mods.push({M:'kar', x, z, m:flM(-q.ox, -q.oz, 1, 1)}, {M:'gang', x, z, ux:-q.ox, uz:-q.oz}); box(x - q.ox * 1.6, z - q.oz * 1.6, q.ox, q.oz, 3.2, 3.2); }
        else if (q.sd !== null && q.sd <= 3) q.E.e[q.k] = null; }
      for (const {L, p, fin, e:[e0, e1]} of LP){
        const n = p.length;
        for (let i = 0; i + 1 < n; i++){
          const [ax, az] = p[i], [bx, bz] = p[i + 1], len = Math.hypot(bx - ax, bz - az); if (len < 0.5) continue;
          const ux = (bx - ax) / len, uz = (bz - az) / len;
          D.r = Math.max(D.r, Math.hypot(ax - d.mx, az - d.mz), Math.hypot(bx - d.mx, bz - d.mz));
          camSolid((ax + bx) / 2, (az + bz) / 2, L.w, len, Math.atan2(ux, uz), -1, 1.3, t.k);
          if (fin){ const k = Math.max(1, Math.round(len / 8)), sx = len / (k * 8), sz = clamp(L.w / 0.8, 0.7, 2);
            for (let j = 0; j < k; j++) D.mods.push({M:'fin', x:ax + ux * len * j / k, z:az + uz * len * j / k, m:flM(ux, uz, sx, sz)});
            box((ax + bx) / 2, (az + bz) / 2, ux, uz, L.w * 0.9, len); continue; }
          const k = Math.max(1, Math.round(len / P.PL)), sx = len / (k * P.PL), sz = clamp(L.w / P.PW, 0.7, 1.6);
          for (let j = 0; j < k; j++){ const s = len * (j + 0.5) / k, x = ax + ux * s, z = az + uz * s;
            if (e0 === 'end' && i === 0 && j === 0) D.mods.push({M:'end', x, z, m:flM(-ux, -uz, sx, sz)});
            else if (e1 === 'end' && i === n - 2 && j === k - 1) D.mods.push({M:'end', x, z, m:flM(ux, uz, sx, sz)});
            else D.mods.push({M:'pon', x, z, m:flM(ux, uz, sx, sz)}); }
          box((ax + bx) / 2, (az + bz) / 2, ux, uz, P.PW * sz * 0.92, len);
        }
      }
      if (D.mods.length) docks.push(D);
    };
    // a dock a step of the tile's job (tileStep, a few milliseconds a frame: Bergen's 339 docks were 150 ms in one), the mesh at its end
    return {items:FD.map(d => () => dock(d)), done:() => ({docks, mesh:far.p.length ? far.mesh([t.x0 + 25000, t.z0 + 25000]) : null})};
  }
  const FLN = {n:0};
  function drawFloats(eye, t, VP){
    FLN.n = 0; if (!FLT.size) return; let on = false;
    const tide = env.tide || 0, top = FDOCK.QTOP + 0.16, R = FLNEAR[QUAL.lvl] || 350;
    // in front of the eye and near the picture (clip space, with a margin for a module's size)
    const vis = (x, y, z) => { const w = VP[3] * x + VP[7] * y + VP[11] * z + VP[15]; if (w < -10) return false; const cx = VP[0] * x + VP[4] * y + VP[8] * z + VP[12]; return Math.abs(cx) <= w * 1.3 + 10; };
    for (const F of FLT.values()) for (const D of F.docks){
      if (Math.hypot(D.mx - eye[0], D.mz - eye[2]) > R + D.r) continue;
      if (!on){ if (DKM === null) buildDocks(); if (!DKM || !DKM.fin) return; nSetup(VP); on = true; }
      const y = tide + (seaH(D.mx, D.mz, t) - tide) * 0.3;
      for (const q of D.mods){
        if (Math.abs(q.x - eye[0]) > R || Math.abs(q.z - eye[2]) > R || !vis(q.x - eye[0], y - eye[1], q.z - eye[2])) continue; FLN.n++;
        if (q.M === 'gang'){ const dh = top - (y + FDOCK.FB), run = Math.sqrt(Math.max(1, FDOCK.GL * FDOCK.GL - dh * dh));
          drawN(DKM.gang, model(q.x - eye[0], top - eye[1], q.z - eye[2], Math.atan2(-q.uz, q.ux), 0, -Math.atan2(dh, run))); continue; }
        const M = q.m; M[12] = q.x - eye[0]; M[13] = (q.M === 'kar' ? 0 : y) - eye[1]; M[14] = q.z - eye[2]; drawN(DKM[q.M], M);
      }
    }
    if (on) gl.useProgram(PL.p);
  }
  // ---------- aircraft (tools/air/fly.py) where core/05c-air.js airStates puts them, within about 15 km of the eye ----------
  let AIRM = null, airNow = [];
  function buildAir(){
    if (typeof glbHas !== 'function' || !glbHas('air')) return;
    const G = glbLoad('air'), up = nm => { const o = glbPart('air', nm); return o ? {pb:buf(asF32(o.p)), nb:buf(asF32(o.n)), cb:buf(asF32(o.c)), n:o.p.length / 3} : null; };
    AIRM = {plane:up('plane'), prop:up('prop'), heli:up('heli'), rotor:up('rotor'), trotor:up('trotor'), ex:(G && G.ex) || {}};
  }
  function drawAir(eye, t, H, VP){
    airNow = []; if (!AIRM || !AIRM.plane || typeof airStates !== 'function') return;
    for (const a of airStates(H, {x:eye[0] / 1000, y:eye[2] / 1000}, 15)){
      const x = a.p.x * 1000, z = a.p.y * 1000, y = a.alt;
      a.w = [x, y, z]; a.M = model(x - eye[0], y - eye[1], z - eye[2], -a.hd, a.pitch, 0); airNow.push(a);
    }
    if (!airNow.length) return;
    nSetup(VP); const ex = AIRM.ex;
    for (const a of airNow){
      if (a.kind === 'plane'){ drawN(AIRM.plane, a.M); for (const h of ex.props || []) drawN(AIRM.prop, chain(a.M, M4.T(h[0], h[1], h[2]), M4.RZ(t * 31 + h[0]))); }
      else { const r = ex.rotor || [0, 2.75, 0], tr = ex.trotor || [-0.32, 2.75, 9]; drawN(AIRM.heli, a.M); drawN(AIRM.rotor, chain(a.M, M4.T(r[0], r[1], r[2]), M4.RY(t * 27))); drawN(AIRM.trotor, chain(a.M, M4.T(tr[0], tr[1], tr[2]), M4.RX(t * 70))); }
    }
  }
  // their lights: red to port, green to starboard and white aft at night; the red beacons and the white strobes flash day and night
  function drawAirLights(VP, t){
    if (!airNow.length) return;
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE); gl.depthMask(false);
    const beac = (t % 1) < 0.12, strobe = (t % 1.3) < 0.06 || ((t % 1.3) > 0.16 && (t % 1.3) < 0.22), BCOL = [1, 0.1, 0.06], SCOL = [1, 1, 1];
    for (const a of airNow){ for (const [lx, ly, lz, c] of (a.kind === 'plane' ? AIRM.ex.planeLights : AIRM.ex.heliLights) || []){
      const fl = c === 'B' || c === 'S'; if (fl ? !(c === 'B' ? beac : strobe) : env.night < 0.05) continue;
      const q = xf(a.M, [lx, ly, lz]); PB[0] = q[0]; PB[1] = q[1]; PB[2] = q[2]; PA[0] = fl ? Math.max(0.55, env.night) : env.night;
      drawPts(1, gl.POINTS, VP, c === 'B' ? BCOL : c === 'S' ? SCOL : NLC[c], fl ? 2600 : 1400, true); } }
    gl.depthMask(true); gl.disable(gl.BLEND);
  }
  // ---------- Christmas (steg 277; core/05c-air.js JULA): the trees on the quays and at the mastheads, and Santa's sleigh ----------
  // One spruce (7 m, its foot at 0) for them all: on each harbour unit's quay and by the shop, on a free place of the deck (julaSpot), and
  // small at the masthead of your boat and the nearest of the others. The lights are points, drawn with the lanterns (drawJulaLights);
  // beyond 450 m a quay's tree is one warm glow. The sleigh is drawn six times its size, so it can be made out on a phone at the kilometre it passes
  // at, and nearer than it is when it is further off than the near pass reaches (JUD), as large as it would look.
  let JUM = null; const JUV = {trees:[], at:-9, near:new Set(), nearAt:-9, L:[], sl:null, sg:0, see:1, seeAt:0, last:0, pk:[], pkAt:-9, PL:[], ni:null, niAt:-9, nl:null}, JUD = 2500, JUS = 6;
  function buildJula(){
    const T = MB(), ring = (y, r, h, k, k2) => { for (let i = 0; i < 9; i++){ const a = i * Math.PI * 2 / 9, b = (i + 1) * Math.PI * 2 / 9, A = [Math.cos(a) * r, y, Math.sin(a) * r], B = [Math.cos(b) * r, y, Math.sin(b) * r]; T.tri(A, [0, y + h, 0], B, i % 2 ? k : k2); T.tri(A, B, [0, y + 0.25, 0], k2); } };
    T.box(0, 0, 0, 1.1, 0.45, 1.1, [0.42, 0.42, 0.4]); T.box(0, 0.45, 0, 0.26, 0.9, 0.26, [0.3, 0.2, 0.13]);
    for (const [y, r, h] of [[0.95, 1.75, 2.3], [2.1, 1.46, 2.1], [3.25, 1.14, 1.9], [4.3, 0.82, 1.7], [5.3, 0.52, 1.6]]) ring(y, r, h, [0.075, 0.2, 0.1], [0.055, 0.155, 0.08]);
    const bulbs = []; for (let i = 0; i < 54; i++){ const u = Math.pow(i / 53, 1.25), y = 1.15 + u * 5.2, r = 1.72 * (1 - (y - 0.95) / 6.3) + 0.06, a = i * 2.39996; bulbs.push([Math.cos(a) * r, y, Math.sin(a) * r]); }
    // the sleigh and nine reindeer, forward along -z (as the aircraft), in four steps of the gallop
    const HIDE = [0.4, 0.27, 0.17], HID2 = [0.52, 0.4, 0.28], HORN = [0.72, 0.62, 0.48], RED = [0.62, 0.05, 0.05], GOLD = [0.8, 0.6, 0.2], team = [[0, -12.4]]; for (let k = 0; k < 4; k++) team.push([-0.75, -9.9 + k * 2.5], [0.75, -9.9 + k * 2.5]);
    const pose = f => { const m = MB();
      team.forEach(([x, z], i) => { const p = f * Math.PI / 2 + i * 1.3, y = 0.16 * Math.sin(p);
        m.box(x, y + 0.95, z, 0.46, 0.56, 1.35, i % 2 ? HIDE : HID2); m.beam([x, y + 1.4, z - 0.55], [x, y + 1.95, z - 0.95], 0.17, HIDE); m.box(x, y + 1.85, z - 1.2, 0.26, 0.28, 0.55, HIDE);
        for (const s of [-1, 1]){ const a = [x + s * 0.12, y + 2.1, z - 1.0], b = [x + s * 0.42, y + 2.65, z - 0.8]; m.beam(a, b, 0.045, HORN); m.beam(b, [x + s * 0.5, y + 3.0, z - 1.05], 0.035, HORN); m.beam([x + s * 0.28, y + 2.4, z - 0.88], [x + s * 0.3, y + 2.72, z - 1.2], 0.03, HORN);
          const g = Math.sin(p + (s > 0 ? 0.5 : 0)) * 0.55; m.beam([x + s * 0.15, y + 1.05, z - 0.5], [x + s * 0.15, y + 0.2, z - 0.5 - g], 0.07, HIDE); m.beam([x + s * 0.15, y + 1.05, z + 0.5], [x + s * 0.15, y + 0.2, z + 0.5 + g], 0.07, HIDE); } });
      for (const s of [-1, 1]){ m.beam([s * 0.36, 1.2, -12.2], [s * 0.5, 1.0, 1.4], 0.035, [0.35, 0.1, 0.06]); m.beam([s * 0.62, 0.05, 1.2], [s * 0.62, 0.05, 4.7], 0.07, GOLD); m.beam([s * 0.62, 0.05, 1.2], [s * 0.62, 0.75, 0.55], 0.07, GOLD); m.beam([s * 0.62, 0.05, 2.2], [s * 0.55, 0.5, 2.2], 0.05, GOLD); m.beam([s * 0.62, 0.05, 4.0], [s * 0.55, 0.5, 4.0], 0.05, GOLD); }
      m.box(0, 0.45, 2.9, 1.35, 0.55, 2.9, RED); m.box(0, 1.0, 4.2, 1.35, 0.75, 0.22, RED); m.box(0, 1.0, 1.5, 1.35, 0.35, 0.18, GOLD);
      m.box(0, 1.0, 3.75, 1.15, 1.0, 0.8, [0.42, 0.3, 0.17]); m.spire(0, 2.0, 3.75, 0.55, 0.5, [0.42, 0.3, 0.17]);   // the sack
      m.box(0, 1.0, 2.6, 0.72, 0.95, 0.6, RED); m.box(0, 1.72, 2.36, 0.4, 0.42, 0.2, [0.92, 0.92, 0.9]); m.box(0, 1.95, 2.6, 0.38, 0.32, 0.38, [0.85, 0.62, 0.5]); m.box(0, 2.24, 2.6, 0.48, 0.1, 0.48, [0.92, 0.92, 0.9]); m.spire(0, 2.32, 2.6, 0.2, 0.5, RED);
      for (const s of [-1, 1]) m.beam([s * 0.36, 1.75, 2.55], [s * 0.3, 1.35, 1.9], 0.1, RED);
      return m.mesh(); };
    // the parcels (steg 296): a cube of 1 m with ribbons and a bow, in three papers; and the nisse, 1 m tall with his hat, his face to -z, a lantern in his right hand:
    // standing still, and with his left arm up
    const paper = (k, b) => { const m = MB(); m.box(0, 0, 0, 1, 0.82, 1, k); m.box(0, -0.01, 0, 0.17, 0.85, 1.03, b); m.box(0, -0.01, 0, 1.03, 0.85, 0.17, b); for (const q of [1, -1]) for (const [x, z] of [[1, 0], [0, 1]]){ m.beam([0, 0.84, 0], [x * q * 0.24, 1.06, z * q * 0.24], 0.05, b); m.beam([x * q * 0.24, 1.06, z * q * 0.24], [x * q * 0.3, 0.85, z * q * 0.3], 0.05, b); } return m.mesh(); };
    const nisse = up => { const m = MB(), RD = [0.68, 0.05, 0.05], WH = [0.92, 0.91, 0.87], SK = [0.88, 0.63, 0.5], GR = [0.36, 0.37, 0.4], DK = [0.1, 0.08, 0.07];
      const turn = (P, k, N = 9) => { for (let i = 1; i < P.length; i++) for (let j = 0; j < N; j++){ const a = j / N * Math.PI * 2, b = (j + 1) / N * Math.PI * 2, q = (c, t) => [(c[2] || 0) + Math.cos(t) * c[0], c[1], (c[3] || 0) + Math.sin(t) * c[0]]; m.quad(q(P[i - 1], a), q(P[i], a), q(P[i], b), q(P[i - 1], b), k); } };
      for (const s of [-1, 1]) m.box(s * 0.1, 0, -0.03, 0.14, 0.15, 0.24, DK);
      turn([[0.02, 0.12], [0.21, 0.13], [0.24, 0.24], [0.2, 0.42], [0.13, 0.58], [0.02, 0.6]], GR); turn([[0.236, 0.29], [0.245, 0.31], [0.23, 0.34]], DK);
      turn([[0.01, 0.6], [0.11, 0.6], [0.125, 0.67], [0.1, 0.75]], SK); turn([[0.015, 0.28, 0, -0.2], [0.07, 0.4, 0, -0.17], [0.12, 0.54, 0, -0.09], [0.13, 0.62, 0, -0.03], [0.1, 0.64, 0, -0.03]], WH); m.box(0, 0.65, -0.145, 0.055, 0.055, 0.06, [0.86, 0.45, 0.38]); for (const s of [-1, 1]) m.box(s * 0.045, 0.705, -0.112, 0.024, 0.024, 0.02, DK);
      turn([[0.13, 0.72], [0.155, 0.735], [0.155, 0.765], [0.12, 0.785]], WH); turn([[0.14, 0.77], [0.115, 0.86], [0.075, 0.95, 0.01, 0.02], [0.045, 1.02, 0.04, 0.06], [0.025, 1.02, 0.09, 0.1], [0.012, 0.96, 0.125, 0.12]], RD); turn([[0.005, 0.9, 0.13, 0.12], [0.04, 0.925, 0.13, 0.12], [0.04, 0.955, 0.13, 0.12], [0.005, 0.98, 0.13, 0.12]], WH, 6);
      const arm = (a, b) => { m.beam(a, b, 0.055, GR); m.box(b[0], b[1] - 0.04, b[2], 0.09, 0.09, 0.09, RD); }; arm([0.14, 0.52, 0], [0.29, 0.4, -0.14]); arm([-0.14, 0.52, 0], up ? [-0.32, 0.82, -0.05] : [-0.25, 0.32, -0.06]);
      m.beam([0.29, 0.38, -0.14], [0.29, 0.31, -0.14], 0.012, DK); m.box(0.29, 0.14, -0.14, 0.13, 0.03, 0.13, DK); m.box(0.29, 0.17, -0.14, 0.09, 0.12, 0.09, [1, 0.85, 0.45]); m.box(0.29, 0.28, -0.14, 0.13, 0.03, 0.13, DK); return m.mesh(); };
    JUM = {tree:T.mesh(), bulbs, star:[0, 7.05, 0], pakke:[paper([0.72, 0.05, 0.07], [0.95, 0.72, 0.2]), paper([0.07, 0.5, 0.22], [0.95, 0.93, 0.86]), paper([0.93, 0.66, 0.12], [0.68, 0.05, 0.07])], nisse:[nisse(false), nisse(true)], sleigh:[0, 1, 2, 3].map(pose), nose:[0, 1.95, -13.95], lamps:[[-0.72, 1.35, 1.35], [0.72, 1.35, 1.35], [0, 2.0, 4.35]], team};
  }
  // the free place on a unit's deck for the tree, in its frame: clear of the plant, the silo with its chute (at rest along the quay), the pump and the tank, forward where it
  // is seen from the sea (the crane, the forklift and the ice chute work west of the middle, x < 5); kept on the model
  function julaSpot(U){
    const A = unitModel(U.v) && unitModel(U.v).A; if (!A) return null; if (A.jul !== undefined) return A.jul; const g = ugeo(U), sol = (A.solids || []).filter(s => s[5] > QTOP + 0.5).concat(A.silo ? [[A.silo.axis[0] + A.silo.chute / 2, A.silo.axis[2], A.silo.chute + 1, 1], [17.5, -1.7, 1.6, 1.6]] : []); let best = null;
    for (let x = 5; x <= g.E - 3; x++) for (let z = -5; z >= -(g.B - 4); z--){ let c = 9; for (const [cx, cz, sx, sz] of sol) c = Math.min(c, Math.hypot(Math.max(0, Math.abs(x - cx) - sx / 2), Math.max(0, Math.abs(z - cz) - sz / 2)));
      if (c < 2.6) continue; const w = Math.min(c, 4) - 0.12 * Math.abs(z + 8) - 0.05 * Math.abs(x - 14); if (!best || w > best[2]) best = [x, z, w]; }
    return A.jul = best;
  }
  // the top lantern of a boat's model: the highest that is no work light, where the tree stands
  const julaTop = G => { if (!G || !G.lights || !G.lights.length) return null; if (G.jul === undefined){ let q = null; for (const l of G.lights) if (l[2] !== 'work' && (!q || l[0][1] > q[1])) q = l[0]; G.jul = q; } return G.jul; };
  // «#julmaal» on a test address (Jonas 22.12.2026: measured on the phone before the players have it): the profile's table (25-controls.js) with and
  // without all of Christmas, twice, the clock held where the sleigh is near. The houses are built anew between, so those rows are not to be read
  if (JULA.maal) setTimeout(function go(){ const W = {skip:{jul:1}}, B = '(bytter)';
    if (active && S.boat) setTimeout(() => prof([[B, {}], ['MED jul', {}], [B, W], ['UTEN jul', W], [B, {}], ['MED jul', {}], [B, W], ['UTEN jul', W]]), 8000); else setTimeout(go, 1000); }, 1000);
  // ---- the parcels in the sea and the nisse in the harbour (steg 296; core/05c-air.js JULP, ui/06d-season-folk.js JULUI) ----
  // The parcels near the boat are asked for once a second. One comes down out of the dark as the sleigh passes, floats with the waves, and is drawn
  // larger the further off it is, so it is a few pixels on a phone within the kilometre; the one just taken goes up in an arc to the deck
  function drawPakker(eye, t, ms, Z){
    if (Math.abs(t - JUV.pkAt) > 1){ JUV.pkAt = t; JUV.pk = tutOn() ? [] : julaPakker(ms, {x:bv.x / 1000, y:bv.z / 1000}, 2.4 * Math.min(2, Z)); }
    JUV.PL.length = 0; const put = (q, x, y, z, s, a) => { const M = chain(model(x - eye[0], y - eye[1], z - eye[2], h2(q.k + 1, Math.round(q.p.x * 1000)) * 6 + a, 0.12 * Math.sin(t * 1.1 + q.p.x * 900), 0.1 * Math.sin(t * 0.9 + q.p.y * 700)), M4.S(s)); drawLit(JUM.pakke[q.k], M); JUV.PL.push([M, Math.hypot(M[12], M[13], M[14]) / Z]); };
    for (const q of JUV.pk){ const up = (q.land - ms) / 1000; if (up > 7) continue; const x = q.p.x * 1000, z = q.p.y * 1000, d = Math.hypot(x - eye[0], z - eye[2]) / Z, s = clamp(d / 95, 1.6, 7);
      put(q, x, up > 0 ? up * 24 : seaH(x, z, t) - 0.38 * s, z, s, up > 0 ? up * 2 : 0); }
    const O = JULA.opp, u = O ? (performance.now() - O.t0) / 1100 : 1; if (u < 1){ JUV.pk = JUV.pk.filter(q => q.id !== O.q.id); const x0 = O.q.p.x * 1000, z0 = O.q.p.y * 1000, e = u * u * (3 - 2 * u); put(O.q, x0 + (bv.x - x0) * e, bv.y + 1.5 * e + 14 * u * (1 - u), z0 + (bv.z - z0) * e, 1.6 - 0.9 * e, u * 5); }
  }
  // where he hides at the unit U: [x, y, z (m), his height (m)], or null while the houses round are not built yet (nok: he has waited long enough, the map's pack is not coming). Seen from the water in front of the
  // quay: the line there from a camera 9 m up is held against the ground, the houses and the unit's own buildings, and the day draws among the
  // places seen from most sides. A harbour without a roof that is seen has him on the quay
  function julaPlass(N, U, nok){
    if (N.k === 'fyr'){ const f = N.f, x = f[0] * 1000, z = f[1] * 1000, g = Math.max(terrH(x, z), 0.2); return [x, g + Math.max(2.5, Math.min(40, lightY(f, x, z) - g - 1.45)) + 3.85, z, 3]; }
    const g = U.q ? {E:U.q.hl, B:U.q.depth + 5} : ugeo(U), A = !U.q && unitModel(U.v) && unitModel(U.v).A, sol = A && A.solids || [], T = [], R = 170;
    // (the squares are first built without the coast's houses, and again when their pack is in: vecTile)
    if (!nok) for (const dx of [-R, R]) for (const dz of [-R, R]){ const k = gridKey(Math.floor((U.o[0] + dx) / 1000), Math.floor((U.o[1] + dz) / 1000)), q = tileOf(k).split(':'); if (!CH.has(k) || vecHas(+q[0], +q[1]) && !vecTile(+q[0], +q[1])) return null; }
    for (const c of CH.values()) for (let i = 0, a = c.tak || []; i < a.length; i += 8) if (Math.hypot(a[i] - U.o[0], a[i + 2] - U.o[1]) < R + 40) T.push(a.slice(i, i + 8));
    const eyes = [[-22, 16], [0, 24], [22, 16]].map(q => unitW(U, q[0], q[1])), sees = (x, y, z, me) => eyes.reduce((n, e) => { for (let k = 1; k < 25; k++){ const u = k / 25, px = e[0] + (x - e[0]) * u, py = 9 + (y - 9) * u, pz = e[1] + (z - e[1]) * u; if (terrH(px, pz) > py) return n;
      for (const h of T) if (h !== me && py < h[1] && Math.abs((px - h[0]) * h[3] + (pz - h[2]) * h[4]) < h[5] / 2 && Math.abs((pz - h[2]) * h[3] - (px - h[0]) * h[4]) < h[6] / 2) return n;
      const l = unitL(U, px, pz); for (const s of sol) if (py < s[5] && Math.abs(l[0] - s[0]) < s[2] / 2 && Math.abs(l[1] - s[1]) < s[3] / 2) return n; } return n + 1; }, 0);
    const pick = L => { const m = L.reduce((a, q) => Math.max(a, q[4]), 0), B = m > 0 ? L.filter(q => q[4] === m) : []; return B.length ? B.sort((a, b) => a[5] - b[5])[0].slice(0, 4) : null; }, dr = (x, z) => h2(N.r, Math.round(x) * 7 + Math.round(z));
    if (N.k === 'tak'){ const L = [];
      for (const h of T){ if (!h[7] || Math.hypot(h[0] - U.o[0], h[2] - U.o[1]) > R) continue; const e = h[5] / 2 - 0.7, s = Math.hypot(h[0] + h[3] * e - U.o[0], h[2] + h[4] * e - U.o[1]) < Math.hypot(h[0] - h[3] * e - U.o[0], h[2] - h[4] * e - U.o[1]) ? 1 : -1, x = h[0] + h[3] * e * s, z = h[2] + h[4] * e * s; L.push([x, h[1] - 0.05, z, 2.2, sees(x, h[1] + 1, z, h) - (h[1] > 0.08 * (20 + Math.hypot(x - U.o[0], z - U.o[1])) ? 1.5 : 0), dr(x, z)]); }   // (a roof so high that he is over the top of the picture from the boat, only when no lower one is seen)
      const q = pick(L); if (q) return q; N.k = 'brygge'; }
    const L = [], tr = !U.q && julaSpot(U) || [1e3, 1e3];
    for (let x = 6 - g.E; x <= g.E - 1.5; x += 1.5) for (let z = -1.2; z >= -(g.B - 5); z -= 1.5){ let c = 9; for (const s of sol) if (s[5] > QTOP + 0.4) c = Math.min(c, Math.hypot(Math.max(0, Math.abs(x - s[0]) - s[2] / 2), Math.max(0, Math.abs(z - s[1]) - s[3] / 2)));
      if (c < 0.9 || c > 3 && z < -3 || Math.hypot(x - tr[0], z - tr[1]) < 3.5) continue; const w = unitW(U, x, z); L.push([w[0], QTOP, w[1], 1.4, sees(w[0], QTOP + 1, w[1]), dr(w[0], w[1])]); }   // (by something he can stand behind, or at the edge)
    const w = unitW(U, Math.min(8, g.E - 2), -2); return pick(L) || [w[0], QTOP, w[1], 1.4];
  }
  function drawNisse(eye, t, ms, Z, VP){
    if (Math.abs(t - JUV.niAt) > 1){ JUV.niAt = t; const U = julaHavn({x:bv.x / 1000, y:bv.z / 1000}, 6000);
      const N = U && !tutOn() ? julaNisse(U.id, {x:U.o[0] / 1000, y:U.o[1] / 1000}, ms) : null, W = JUV.ni;
      if (!N) JUV.ni = null; else if (W && W.id === N.id && W.day === N.day){ if (N.found && !W.found) W.t0 = t; W.found = N.found; } else JUV.ni = N; const M = JUV.ni; if (M && !M.p){ if (M.t1 == null) M.t1 = t; M.p = julaPlass(M, U, t - M.t1 > 45); } JULA.nis = M && M.p ? M : null; }
    const N = JUV.ni; JUV.nl = null; if (!N || !N.p) return; const [x, y, z, h] = N.p, d = Math.hypot(x - eye[0], y - eye[1], z - eye[2]) / Z; if (d > (N.k === 'fyr' ? 2500 : 900)){ N.s = null; return; }
    // (he turns to the boat; found, he jumps and waves for some seconds, and waves now and then after)
    const dt = N.found && N.t0 != null ? t - N.t0 : 99, wave = N.found && (dt < 6 || t % 9 < 1.6) && t % 0.6 < 0.3, hd = Math.atan2(bv.x - x, -(bv.z - z)), M = chain(model(x - eye[0], y - eye[1] + (dt < 4 ? 0.5 * h * Math.abs(Math.sin(t * 5)) : 0), z - eye[2], -hd, 0, 0.05 * Math.sin(t * 1.3)), M4.S(h * clamp(d / 130, 1, 5)));
    drawLit(JUM.nisse[wave ? 1 : 0], M); JUV.nl = xf(M, [0.29, 0.23, -0.14]);
    // where he is on the screen (parts of the picture from the upper left corner, and his height), for the tap
    const sc = q => { const w = VP[3] * q[0] + VP[7] * q[1] + VP[11] * q[2] + VP[15]; return w > 0.1 ? [(VP[0] * q[0] + VP[4] * q[1] + VP[8] * q[2] + VP[12]) / w * 0.5 + 0.5, 0.5 - (VP[1] * q[0] + VP[5] * q[1] + VP[9] * q[2] + VP[13]) / w * 0.5] : null; };
    const a = sc(xf(M, [0, 0, 0])), b = sc(xf(M, [0, 1, 0])); let ok = !!a && !!b; for (let u = 0.1; ok && u < 0.95; u += 0.1) if (terrH(eye[0] + (x - eye[0]) * u, eye[2] + (z - eye[2]) * u) > eye[1] + (y + h - eye[1]) * u) ok = false; N.s = ok ? [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.abs(a[1] - b[1])] : null;
  }
  // a tap (no drag, one finger, under half a second) on him or within a finger's width of him
  { let dn = null; canvas.addEventListener('pointerdown', e => { dn = e.isPrimary ? {x:e.clientX, y:e.clientY, t:performance.now()} : null; });
    canvas.addEventListener('pointerup', e => { const D = dn, N = JUV.ni; dn = null; if (!D || !N || !N.s || !julaOn() || Math.hypot(e.clientX - D.x, e.clientY - D.y) > 9 || performance.now() - D.t > 500) return;
      const r = canvas.getBoundingClientRect(); if (Math.hypot(r.left + N.s[0] * r.width - e.clientX, r.top + N.s[1] * r.height - e.clientY) <= Math.max(30, N.s[2] * r.height * 0.7)) JULUI.found(N); }); }
  function drawJula(eye, t, VP){
    JULA.skip = !!PROF.skip.jul; if (JULA.maal) JULA.at0 = Date.now();
    JUV.L.length = 0; JUV.PL.length = 0; JUV.nl = null; JUV.sl = null; JULA.snd = null; if (!julaOn()){ JUV.trees.length = 0; JUV.at = -9; JUV.ni = JULA.nis = null; return; }
    if (!JUM) buildJula(); JULA.snd = {kirke:julaKirke(), jul:null};
    if (Math.abs(t - JUV.at) > 2){ JUV.at = t; const L = JUV.trees = [];
      for (const U of UNITA){ if (Math.abs(U.o[0] - eye[0]) > 5000 || Math.abs(U.o[1] - eye[2]) > 5000) continue; const s = julaSpot(U); if (s){ const w = unitW(U, s[0], s[1]); L.push([w[0], QTOP, w[1]]); } }
      for (const s of sitesNow()){ const q = s.k === 'shop' ? [17.8, 8.2] : s.k === 'naust' ? [9, 8] : null; if (!q) continue; const x = s.o[0] + s.u[0] * q[0] - s.n[0] * q[1], z = s.o[1] + s.u[1] * q[0] - s.n[1] * q[1]; L.push([x, s.k === 'shop' && s.lev === undefined ? QTOP : terrH(x, z), z]); }
      // (the bulbs of the trees that stand still, in the world, so nothing is reckoned for them each frame)
      for (const q of L){ const c = Math.cos(q[0] % 6), n = Math.sin(q[0] % 6); q.b = JUM.bulbs.map(b => [q[0] + c * b[0] + n * b[2], q[1] + b[1], q[2] - n * b[0] + c * b[2]]); } }
    litSetup(VP); const Z = ZF(), far = 900 * QUAL.lodK[QUAL.lvl];
    for (const q of JUV.trees){ const M = model(q[0] - eye[0], q[1] - eye[1], q[2] - eye[2], q[0] % 6, 0, 0), d = Math.hypot(M[12], M[13], M[14]) / Z; if (d < far) drawLit(JUM.tree, M); JUV.L.push([M, d, 1, q.b]); }
    const mast = (G, M, len, d) => { const p = julaTop(G); if (!p) return; const T = chain(M, M4.T(p[0], p[1] + 0.12, p[2]), M4.S(clamp(len * 0.085, 0.8, 2.4) / 7)); drawLit(JUM.tree, T); JUV.L.push([T, d, 0]); };
    if (!PAINTV && !SHOW) mast(GEO(vtype()), model(bv.x - eye[0], bv.y - eye[1], bv.z - eye[2], -bv.head, bv.pitch, bv.roll), (VESSELS[vtype()] || {}).len || 8, Math.hypot(bv.x - eye[0], bv.z - eye[2]) / Z);
    // (the nearest others: picked once a second, kept by their ids, for the boats themselves are made anew each frame)
    if (Math.abs(t - JUV.nearAt) > 1){ JUV.nearAt = t; const D = n => Math.hypot(n.M[12], n.M[14]); JUV.near = new Set(npcNow.filter(n => n.K && n.K.geo && n.M && D(n) < 600 * Z).sort((a, b) => D(a) - D(b)).slice(0, QUAL.lvl === 0 ? 4 : 14).map(n => n.id)); }
    for (const n of npcNow){ if (JUV.near.has(n.id) && n.K && n.K.geo && n.M) mast(n.K.geo, n.rev ? chain(n.M, n.K.S, M4.RY(Math.PI)) : chain(n.M, n.K.S), n.L || 10, Math.hypot(n.M[12], n.M[14]) / Z); }
    const ms = julaMs(); if (!PAINTV && !SHOW){ drawPakker(eye, t, ms, Z); drawNisse(eye, t, ms, Z, VP); }
    // the sleigh
    const R = julaRun(ms, {x:bv.x / 1000, y:bv.z / 1000}), s = R && julaSleigh(ms, julaAim(R, terrRaw)); if (!s){ JUV.last = 0; return; }
    const x = s.p.x * 1000, z = s.p.y * 1000, fx = Math.sin(s.hd), fz = -Math.cos(s.hd), g = Math.max(terrRaw(x, z), terrRaw(x + fx * 700, z + fz * 700), 0) + 100, dt = JUV.last ? Math.min(1, t - JUV.last) : 9; JUV.last = t;
    JUV.sg += (Math.max(0, g - s.alt) - JUV.sg) * Math.min(1, dt); const y = s.alt + JUV.sg + 6 * Math.sin(t * 0.9), d = Math.hypot(x - eye[0], y - eye[1], z - eye[2]), f = Math.min(1, JUD / d);
    // behind the fells, looked for four times a second along the line of sight; and the air's sight
    if (t - JUV.seeAt > 0.25 || t < JUV.seeAt){ JUV.seeAt = t; let ok = 1; for (let u = 0.06; u < 0.97; u += 0.05) if (terrRaw(eye[0] + (x - eye[0]) * u, eye[2] + (z - eye[2]) * u) > eye[1] + (y - eye[1]) * u){ ok = 0; break; } JUV.want = ok; }
    JUV.see += ((JUV.want == null ? 1 : JUV.want) - JUV.see) * Math.min(1, dt * 4);
    JUV.sl = {w:[x, y, z], d, f, ms, R, dy:y - s.alt, a:JUV.see * Math.exp(-0.9 * d / Math.max(500, (env.vis || 20) * 1000)), v:s.v}; if (d < 9000) JULA.snd.jul = JUV.sl.w;
    if (JUV.sl.a > 0.05 && d < 9000){ const M = JUV.sl.M = chain(model((x - eye[0]) * f, (y - eye[1]) * f, (z - eye[2]) * f, -s.hd, 0.04 * Math.sin(t * 0.7), 0.03 * Math.sin(t * 0.5)), M4.S(JUS * f)); gl.uniform1f(PL.u.uEmis, 0.9 * env.night); drawLit(JUM.sleigh[Math.floor(t * 9) % 4], M); gl.uniform1f(PL.u.uEmis, 0); }
    else JUV.sl.M = chain(model((x - eye[0]) * f, (y - eye[1]) * f, (z - eye[2]) * f, -s.hd, 0, 0), M4.S(JUS * f));
  }
  function drawJulaLights(VP, eye, t){
    if (!JUV.L.length && !JUV.sl && !JUV.PL.length && !JUV.nl) return;
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE); gl.depthMask(false); const A = 0.22 + 0.78 * env.night, W = [1, 0.76, 0.42]; let n = 0;
    const put = (q, a) => { if (n < 3900){ PB[n * 3] = q[0]; PB[n * 3 + 1] = q[1]; PB[n * 3 + 2] = q[2]; PA[n++] = a; } }, draw = (c, sz, mx) => { if (n) drawPts(n, gl.POINTS, VP, c, sz, true, null, mx); n = 0; };
    // the quays' trees near by, the small ones at the mastheads, the far ones as a glow, and the stars on top
    for (const [, d, big, B] of JUV.L) if (big && d < 450) for (let i = 0; i < B.length && n < 3900; i++){ PB[n * 3] = B[i][0] - eye[0]; PB[n * 3 + 1] = B[i][1] - eye[1]; PB[n * 3 + 2] = B[i][2] - eye[2]; PA[n++] = A * (0.8 + 0.2 * Math.sin(t * 1.6 + i * 2.1)); } draw(W, 260, 9);
    for (const [M, d, big] of JUV.L) if (!big && d < 260) for (let i = 0; i < JUM.bulbs.length; i += 3) put(xf(M, JUM.bulbs[i]), A * (0.8 + 0.2 * Math.sin(t * 1.6 + i))); draw(W, 95, 6);
    for (const [M, d, big] of JUV.L) if (big && d >= 450) put(xf(M, [0, 3.6, 0]), A); draw(W, 3600, 30);
    for (const [M, d, big] of JUV.L) if (big) put(xf(M, JUM.star), A); draw([1, 0.88, 0.5], 900, 22);
    for (const [M, d, big] of JUV.L) if (!big) put(xf(M, JUM.star), A); draw([1, 0.88, 0.5], 330, 12);
    // a light on each parcel, slowly on and off, and the nisse's lantern
    for (const [M, d] of JUV.PL) if (d < 2600) put(xf(M, [0, 1.12, 0]), A * (0.55 + 0.45 * Math.sin(t * 2.2 + M[12] * 0.01))); draw([1, 0.62, 0.3], 1500, 20);
    if (JUV.nl){ put(JUV.nl, 0.25 + env.night * (0.6 + 0.15 * Math.sin(t * 1.7))); draw(W, 420 + 900 * env.night, 14 + 6 * env.night); }
    const s = JUV.sl;
    if (s && s.a > 0.02){ const M = s.M, k = Math.max(0.35, env.night), a = s.a;
      // the glitter behind him: where he was, a tenth of a second apart, falling and going out
      for (let i = 1; i < 46; i++){ const q = julaSleigh(s.ms - i * 95, s.R); if (!q) break; const h = hash(i * 7 + Math.floor(t * 5 + i * 0.37)), rx = q.p.x * 1000 - eye[0] + (h - 0.5) * i * 0.7, ry = q.alt + s.dy - eye[1] - i * i * 0.02 + (hash(i * 13) - 0.5) * i * 0.5, rz = q.p.y * 1000 - eye[2] + (hash(i * 5 + 1) - 0.5) * i * 0.7, d = Math.hypot(rx, ry, rz), f = Math.min(1, JUD / d);
        put([rx * f, ry * f, rz * f], a * k * (1 - i / 46) * (0.55 + 0.45 * h)); } draw([1, 0.86, 0.5], 6500, 16);
      for (const q of JUM.lamps) put(xf(M, q), a * k); for (const [x, z] of JUM.team) put(xf(M, [x * 0.5, 1.3, z]), a * k * 0.3); draw(W, 6000, 20);
      put(xf(M, JUM.nose), a * (0.8 + 0.2 * Math.sin(t * 5))); draw([1, 0.12, 0.06], 9500, 40); }
    gl.depthMask(true); gl.disable(gl.BLEND);
  }
  function drawNPCGlass(VP){ for (const n of npcNow) if (n.K && n.K.glass) drawGlass(n.K.glass, chain(n.M, n.K.S), VP); }
  // ---- the lanterns in thick weather (Ø11.2; sjøveisreglene rule 20 c and vedlegg I, read 06.11.2026) ----
  // By day in restricted visibility they are lit too (20 c: «skal hvis de føres, også vises fra soloppgang til solnedgang under nedsatt
  // sikt»), fainter than at night; and far off in it a lantern fades out at the range it is seen at in this visibility (vedlegg I 8,
  // core/05e-sjovei.js sjvLightNm), blended in with the fog so in clear weather they stand as before. The visibility is the one the view
  // draws (env.fogD: the fog reaches 18 % there)
  const LRC = {vis:-1, m:{}};
  function lanternFog(){ const vis = 1.73 / Math.max(1e-7, env.fogD || 1e-7) / 1000; return {vis, a:clamp((SJV.FOG - vis) / 2.5, 0, 0.6), w:sstep(SJV.FOG * 1.6, SJV.FOG, vis)}; }
  function lampFade(d, kind, L, LF){
    if (LF.w <= 0) return 1;
    if (Math.abs(LF.vis - LRC.vis) > 0.02){ LRC.vis = LF.vis; LRC.m = {}; }
    const D0 = sjvLampNm(kind, L), R = LRC.m[D0] || (LRC.m[D0] = sjvLightNm(D0, LF.vis) * NM * 1000);
    return 1 - LF.w + LF.w * clamp((R - d) / (0.3 * R), 0, 1);
  }
  // a side light or the stern light only within its arc (rule 21: the sides «fra rett forover til 22,5 grader aktenfor tvers», the stern
  // «67,5 grader på hver side av fartøyet fra rett akterover»; vedlegg I 9 a). M is the boat's frame relative to the eye (her bow to -z, her
  // starboard to +x); lp the light in it. The glow drew them all round, so the green showed from the port bow through the wheelhouse
  // How much of it shows (0 to 1), not just whether: at the edge of an arc a boat that rolls and yaws a degree or two swung the light
  // fully on and off, so the others' lanterns blinked from every angle (tilbakemelding #116, 06.11.2026). Vedlegg I 9 a: the sides'
  // light falls to a practical cut-off between 1 and 3 degrees outside their arcs forward, so a side fades out from 1 to 3 degrees
  // across the bow, and the sides aft and the stern light over 3 degrees beyond the edges of their arcs.
  // The masthead light the same (rule 21 a: «en bue av horisonten på 225 grader … fra rett forover til 22,5 grader aktenfor tvers på hver
  // side», read on Lovdata 29.12.2026): it was drawn all round, so a boat of 12 m or more seen from right aft showed two or three white
  // lights and not the one stern light. The all-round white of a boat under 12 m (allround) still shows all round
  function lampArc(M, lp, lk){
    const top = lk === 'masthead' || lk === 'masthead2'; if (!top && lk !== 'side' && lk !== 'stern') return 1;
    const q = xf(M, lp), f = xf(M, [lp[0], lp[1], lp[2] - 1]), r = xf(M, [lp[0] + 1, lp[1], lp[2]]);
    const fw = -((f[0] - q[0]) * q[0] + (f[1] - q[1]) * q[1] + (f[2] - q[2]) * q[2]), sb = -((r[0] - q[0]) * q[0] + (r[1] - q[1]) * q[1] + (r[2] - q[2]) * q[2]);
    const ang = Math.atan2(Math.abs(sb), fw) * 180 / Math.PI;
    if (top) return clamp((115.5 - ang) / 3, 0, 1);
    if (lk === 'side'){ const across = lp[0] < 0 ? sb > 0 : sb < 0;   // (the eye on the other side of her: a port light seen from starboard)
      return across ? clamp((3 - ang) / 2, 0, 1) : clamp((115.5 - ang) / 3, 0, 1); }
    return clamp((ang - 109.5) / 3, 0, 1);
  }
  // the lights over the rest that the view adds to vessel3d.js lanterns: restricted in her ability to manoeuvre red, white, red (27 b i),
  // constrained by her draught three reds (28), and the coast guard's blue all-round light on her highest masthead while she is on her
  // inspection (kap. II 53 d: «en blå lanterne … på høyeste mastetopp … ubrutt, blått lys i 360 grader»), over the highest of her lights
  const KV_BLUE = [0.18, 0.4, 1];
  function lampsMore(L3, st, len){
    if (!L3.length || !(st.ram || st.cbd || st.kv)) return L3;
    const top = L3.reduce((a, l) => l[0][1] > a[0][1] ? l : a, L3[0])[0], sp = len >= 20 ? 2 : 1, out = L3.slice(), up = k => [top[0], top[1] + k, top[2]];
    if (st.ram){ out.push([up(sp), LANT_C.r, 'ram'], [up(2 * sp), LANT_C.w, 'ram'], [up(3 * sp), LANT_C.r, 'ram']); }
    else if (st.cbd){ out.push([up(sp), LANT_C.r, 'cbd'], [up(2 * sp), LANT_C.r, 'cbd'], [up(3 * sp), LANT_C.r, 'cbd']); }
    if (st.kv) out.push([up(st.ram || st.cbd ? 3 * sp + 0.8 : 0.8), KV_BLUE, 'kv']);
    return out;
  }
  // a lantern's light a hand's breadth towards the eye, out in front of its own lens: the model's lens stands round the light's point (some
  // 0.1 m, a ship's side light), and hid all but the rim of the glow, so the bigger boats showed hardly any lanterns at night (24.12.2026).
  // The mast and the house still hide it. q is in the eye's frame.
  function lampOut(q){ const k = 1 - Math.min(0.5, 0.16 / Math.max(1e-3, Math.hypot(q[0], q[1], q[2]))); return [q[0] * k, q[1] * k, q[2] * k]; }
  function drawNPCLights(VP){
    const LF = lanternFog(), A0 = Math.max(env.night, LF.a); ANCHAL.npcLit = 0; ANCHAL.kvLit = 0; ANCHAL.winLit = 0;   // (what was lit, for the tests: G3._debug.anchl)
    if (A0 < 0.05 || !npcNow.length) return;
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE); gl.depthMask(false);
    for (const n of npcNow){
      // the same rules as the own boat (vessel3d.js lanterns), from what she is doing (N8, Ø11.2; 05e-sjovei.js sjvLanternSt): her class
      // and her real speed, so a boat jigging shows the lights of one under way, a trawler towing green over white, one at anchor the
      // anchor light, one not under command two reds; at the quay none
      const stN = sjvLanternSt(n), len = n.L || (n.K ? 8 : 20);
      const M = n.K ? (n.rev ? chain(n.M, n.K.S, M4.RY(Math.PI)) : chain(n.M, n.K.S)) : n.M, px = n.K ? (n.K.geo && n.K.geo.ship ? 900 : n.L < 14 ? 260 : 600) : NPCM.lightPx[n.type] || 900;
      const G = n.K ? n.K.geo : (() => { const LG = NPCM.lanG || (NPCM.lanG = {}); return LG[n.type] || (LG[n.type] = {lights:(NPCM.lights[n.type] || (SHIPTY[n.type] ? NPCM.lights.ferry : LEISM[n.type] ? NPCM.lights.sjark : null) || []).map(([lx, ly, lz, c]) => [[lx, ly, lz], NLC[c]])}); })();
      for (const [p, col, lk] of lampsMore(lanterns(G, {len, vmax:n.K ? 10 : 12}, stN), stN, len)){
        const arc = lampArc(M, p, lk); if (!arc) continue;
        const q = lampOut(xf(M, p)), a = A0 * arc * lampFade(Math.hypot(q[0], q[1], q[2]), lk === 'side' || lk === 'stern' || lk === 'kv' ? lk : lk === 'masthead' || lk === 'masthead2' ? 'masthead' : 'allround', len, LF);
        if (a < 0.01) continue;
        ANCHAL.npcLit++; if (lk === 'kv') ANCHAL.kvLit++;
        PB[0] = q[0]; PB[1] = q[1]; PB[2] = q[2]; PA[0] = a; drawPts(1, gl.POINTS, VP, col, px * LANT_K(), true, null, 48 * LANT_K()); } }
    // the lit windows of the ships at night: a ship model's own (its GLB's anchors.win, the windows' middles, tools/ships/), every one on
    // a ferry and some two in three on the coastal ship (the cabins' curtains; fixed per window; a model's anchors.winLit, the share lit,
    // where it has one: the merchant ships' and the cruise ship's); the old box's rows on a coastal ship drawn as the box (beyond 1.5 km)
    if (env.night > 0.05) for (const n of npcNow){
      if (!SHIPTY[n.type]) continue; const W = n.K && n.K.geo && n.K.geo.win;
      let k = 0;
      if (W){ const M = chain(n.M, n.K.S), dark = n.K.geo.winLit != null ? 1 - n.K.geo.winLit : n.type === 'coastal' ? 0.35 : 0;
        for (let i = 0; i < W.length && k < 4000; i++){ if (dark && hash(i * 13 + 7) < dark) continue; const q = xf(M, W[i]); PB[k * 3] = q[0]; PB[k * 3 + 1] = q[1]; PB[k * 3 + 2] = q[2]; PA[k] = env.night * 0.9; k++; } }
      else if (n.type === 'coastal'){ for (let r = 0; r < 4; r++) for (let i = 0; i < 18; i++) for (const sx of [-1, 1]){ if (hash(r * 97 + i * 13 + (sx > 0 ? 5 : 0)) < 0.35) continue; const q = xf(n.M, [sx * 8.95, 8.5 + r * 3.2, -24 + i * 3.4]); PB[k * 3] = q[0]; PB[k * 3 + 1] = q[1]; PB[k * 3 + 2] = q[2]; PA[k] = env.night * 0.9; k++; } }
      if (k){ ANCHAL.winLit += k; drawPts(k, gl.POINTS, VP, [1, 0.8, 0.5], W ? 300 : 420, true); } }
    gl.depthMask(true); gl.disable(gl.BLEND);
  }

