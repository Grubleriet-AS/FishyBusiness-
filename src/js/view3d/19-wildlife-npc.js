  // ---------- wildlife ----------
  function bodyLoft(m, L, R, prof, col, belly, y0){
    const NS = 12, NA = 8, ring = s => { const r = R * prof(s), z = -L / 2 + s * L; return Array.from({length:NA}, (_, k) => { const a = k / NA * Math.PI * 2; return [Math.sin(a) * r, (y0 || 0) + Math.cos(a) * r * 0.85, z]; }); };
    for (let i = 0; i < NS; i++){ const A = ring(i / NS), B2 = ring((i + 1) / NS); for (let k = 0; k < NA; k++){ const k2 = (k + 1) % NA, lowr = k >= 2 && k <= 5; m.quad(A[k], A[k2], B2[k2], B2[k], lowr && belly ? belly : col); } }
  }
  function buildWild(){
    const W = {};
    let m = MB(); m.box(0, -0.05, 0, 0.12, 0.11, 0.42, [0.95, 0.95, 0.94], 0); m.box(0, -0.02, -0.26, 0.09, 0.09, 0.1, [0.97, 0.97, 0.96], 0); m.box(0, -0.01, -0.33, 0.03, 0.03, 0.06, [0.95, 0.75, 0.2], 0); m.box(0, -0.04, 0.24, 0.14, 0.03, 0.12, [0.85, 0.86, 0.87], 0); W.gull = m.mesh();
    const wing = sx => { const w = MB(), g = [0.62, 0.66, 0.7], k = [0.1, 0.1, 0.1]; w.quad([0.05 * sx, 0, -0.1], [0.5 * sx, 0, -0.05], [0.5 * sx, 0, 0.1], [0.05 * sx, 0, 0.12], g); w.quad([0.5 * sx, 0, -0.05], [0.72 * sx, 0, 0], [0.72 * sx, 0, 0.07], [0.5 * sx, 0, 0.1], k); return w.mesh(); };
    W.wingR = wing(1); W.wingL = wing(-1);
    // the gulls from Blender (tools/wild/maake.py, the user's wish 03.10.2026): a herring gull, and a great black-backed gull from the
    // same parts with the mantle and the upper wing (zone 1) painted black-grey; the wings beat at the shoulder and the wrist
    if (typeof glbHas === 'function' && glbHas('gull')){
      const G = glbLoad('gull'), ex = (G && G.ex) || {}, mk = (nm, zc) => { const o = glbPart('gull', nm); if (!o) return null; const n = o.p.length / 3, c = new Float32Array(n * 3);
        for (let i = 0; i < n; i++){ const z = zc && o.zone[i] === 1; for (let k = 0; k < 3; k++) c[i * 3 + k] = z ? zc[k] * (o.ao[i] || 1) : o.c[i * 4 + k]; }
        return {pb:buf(asF32(o.p)), cb:buf(c), n}; };
      if (ex.shoulder && ex.wrist){
        W.G = {sh:ex.shoulder, wr:ex.wrist};
        for (const [k, zc] of [['gullG', null], ['gullB', [0.16, 0.17, 0.19]]]) W[k] = {body:mk('body', zc), armR:mk('armR', zc), handR:mk('handR', zc), armL:mk('armL', zc), handL:mk('handL', zc)};
      }
    }
    // the northern gannet from Blender (tools/wild/sule.py, steg 182), its parts as the gull's
    if (typeof glbHas === 'function' && glbHas('sule')){
      const G = glbLoad('sule'), ex = (G && G.ex) || {}, mk = nm => { const o = glbPart('sule', nm); if (!o) return null; const n = o.p.length / 3, c = new Float32Array(n * 3);
        for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) c[i * 3 + k] = o.c[i * 4 + k];
        return {pb:buf(asF32(o.p)), cb:buf(c), n}; };
      if (ex.shoulder && ex.wrist){ W.S = {sh:ex.shoulder, wr:ex.wrist}; W.sule = {body:mk('body'), armR:mk('armR'), handR:mk('handR'), armL:mk('armL'), handL:mk('handL')}; }
    }
    // the tern (tools/wild/terne.py, steg 182), the same parts
    if (typeof glbHas === 'function' && glbHas('terne')){
      const G = glbLoad('terne'), ex = (G && G.ex) || {}, mk = nm => { const o = glbPart('terne', nm); if (!o) return null; const n = o.p.length / 3, c = new Float32Array(n * 3);
        for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) c[i * 3 + k] = o.c[i * 4 + k];
        return {pb:buf(asF32(o.p)), cb:buf(c), n}; };
      if (ex.shoulder && ex.wrist){ W.T = {sh:ex.shoulder, wr:ex.wrist}; W.terne = {body:mk('body'), armR:mk('armR'), handR:mk('handR'), armL:mk('armL'), handL:mk('handL')}; }
    }
    const prof = s => Math.sin(Math.min(1, s * 1.15) * Math.PI) ** 0.6 * (s > 0.85 ? 1 - (s - 0.85) * 4 : 1) + 0.05;
    m = MB(); bodyLoft(m, 1.7, 0.28, prof, [0.2, 0.22, 0.25], [0.55, 0.57, 0.6]); m.tri([0, 0.2, -0.02], [0, 0.45, 0.14], [0, 0.2, 0.28], [0.18, 0.2, 0.22]); W.porpoise = m.mesh();
    m = MB(); bodyLoft(m, 7, 0.95, prof, [0.05, 0.05, 0.06], [0.92, 0.92, 0.9]); m.tri([0, 0.75, -0.5], [0, 2.4, 0.35], [0, 0.75, 0.6], [0.05, 0.05, 0.06]); m.box(0.55, 0.35, -2.4, 0.08, 0.35, 0.7, [0.95, 0.95, 0.93], 0); m.box(-0.55, 0.35, -2.4, 0.08, 0.35, 0.7, [0.95, 0.95, 0.93], 0); W.orca = m.mesh();
    m = MB(); bodyLoft(m, 13, 1.6, prof, [0.13, 0.14, 0.16], [0.4, 0.42, 0.45]); m.tri([0, 1.3, 1.6], [0, 1.75, 2.3], [0, 1.3, 2.7], [0.13, 0.14, 0.16]); W.humpback = m.mesh();
    m = MB(); const d = [0.13, 0.14, 0.16], wht = [0.85, 0.85, 0.83];
    m.tri([0, 0, 0], [-2.3, 0, 1.1], [-0.4, 0, 1.3], wht); m.tri([0, 0, 0], [2.3, 0, 1.1], [0.4, 0, 1.3], wht); m.tri([0, 0.02, 0], [-0.4, 0.02, 1.3], [0.4, 0.02, 1.3], d); m.box(0, -0.3, -1.4, 0.5, 0.6, 2.6, d, 0); W.fluke = m.mesh();
    WILDM = W;
  }
  const GULLS = Array.from({length:6}, (_, i) => ({ph:i * 1.13, r:9 + i * 3.2, w:0.32 + (i % 3) * 0.1, h:6 + (i * 2.3) % 8, dir:i % 2 ? 1 : -1, blk:i % 3 === 1}));
  const WILD = {ev:[], next:8};
  const SPEC = {porpoise:{T:1.3, I:4.5, K:4, v:2.4, sp:4, n:[1, 3], r:0.28}, orca:{T:2.2, I:7, K:4, v:3, sp:9, n:[3, 5], r:0.95}, humpback:{T:3.6, I:14, K:4, v:1.4, sp:14, n:[1, 2], r:1.6}};
  function wildSpawn(t){
    if (t < WILD.next) return; WILD.next = t + 16 + Math.random() * 28;
    if (S.boat.status === 'port' || WV.hs > 1.6) return;
    // (only where the map is in, as far out as an animal can come up (420 m) and the cells the depth reads there: a block not loaded
    // throws, and the frame is lost with it)
    const p = {x:bv.x / 1000, y:bv.z / 1000}; if (!mapReadyAt(p, 0.6)) return;
    const dd = depthF(p), mo = gDate(S.t / 60).getUTCMonth(), winter = (mo >= 10 || mo <= 1) ? 1 : (mo === 2 || mo === 9) ? 0.35 : 0.08;
    let type = null; const r = Math.random();
    if (dd > 40 && r < 0.4 * winter) type = Math.random() < 0.55 ? 'orca' : 'humpback'; else if (dd > 6 && r < 0.7) type = 'porpoise';
    if (!type) return;
    const a = Math.random() * Math.PI * 2, dm = type === 'porpoise' ? 45 + Math.random() * 90 : 160 + Math.random() * 260, x = bv.x + Math.sin(a) * dm, z = bv.z - Math.cos(a) * dm;
    if (isLand({x:x / 1000, y:z / 1000}) || depthF({x:x / 1000, y:z / 1000}) < 5) return;
    const sp = SPEC[type], n = sp.n[0] + Math.floor(Math.random() * (sp.n[1] - sp.n[0] + 1));
    WILD.ev.push({type, t0:t, x, z, hd:Math.random() * Math.PI * 2, n, blown:{}});
    if (WILD.ev.length > 4) WILD.ev.shift();
  }
  const BLOW = {x:new Float64Array(160), y:new Float64Array(160), z:new Float64Array(160), vx:new Float64Array(160), vy:new Float64Array(160), vz:new Float64Array(160), age:new Float64Array(160).fill(99), life:new Float64Array(160).fill(1), n:0};
  function blow(x, y, z){ for (let i = 0; i < 26; i++){ const k = BLOW.n = (BLOW.n + 1) % 160; BLOW.x[k] = x; BLOW.y[k] = y; BLOW.z[k] = z; BLOW.vx[k] = (Math.random() - 0.5) * 1.2 + env.windDir[0] * 1.5; BLOW.vz[k] = (Math.random() - 0.5) * 1.2 + env.windDir[1] * 1.5; BLOW.vy[k] = 3 + Math.random() * 4.5; BLOW.age[k] = 0; BLOW.life[k] = 1.6 + Math.random() * 1.4; } }
  function drawWild(eye, t, dt, M0){
    if (!WILDM) return;
    const night = env.night > 0.85;
    // gulls follow the boat in daylight
    if (!night && !cam.helm || !night && cam.helm){
      const st = S.boat.status, gut = (DECKACT.on && DECKACT.task === 'gut' && DECKACT.pt) || DKGULL, n = gut ? 6 : st === 'port' ? 3 : st === 'fishing' ? 6 : 4, fx = Math.sin(bv.head), fz = -Math.cos(bv.head);
      for (let i = 0; i < n; i++){
        const g = GULLS[i], ang = t * g.w * g.dir + g.ph, cx = bv.x - fx * 8, cz = bv.z - fz * 8;
        let x = cx + Math.cos(ang) * g.r, z = cz + Math.sin(ang) * g.r, y = bv.y + (st === 'fishing' ? 2.5 + g.h * 0.4 : g.h) + Math.sin(t * 0.7 + g.ph) * 1.2;
        if (gut && i < 4){ const q = (t * 0.22 + i * 0.27) % 1; if (q < 0.35){ const k = Math.sin(q / 0.35 * Math.PI), P0 = gut; x += (P0[0] + Math.cos(i * 2.1) * 1.2 - x) * k; z += (P0[2] + Math.sin(i * 2.1) * 1.2 - z) * k; y += (P0[1] + 0.25 - y) * k; } }
        const vx = -Math.sin(ang) * g.dir, vz = Math.cos(ang) * g.dir, hd = Math.atan2(vx, -vz);
        // a few beats, then a glide (more beats and faster when it goes down for the offal)
        const diving = gut && i < 4, beating = diving || Math.sin(t * 0.5 + g.ph * 3) > 0.35, flap = beating ? Math.sin(t * 9 + g.ph) * 0.6 : 0.1 + Math.sin(t * 1.3 + g.ph) * 0.05;
        const ph = t * (diving ? 21 : 15.7) + g.ph * 7, pw = ph + 0.3 * Math.sin(ph);   // the downstroke quicker than the upstroke
        if (beating) y -= 0.05 * Math.sin(pw);   // the body rises as the wings come down
        const Mb = model(x - eye[0], y - eye[1], z - eye[2], -hd, beating ? 0.04 * Math.cos(pw) : 0, -g.dir * 0.35);
        if (WILDM.G){
          // two in six are great black-backed gulls, a little larger; the beat about 2.5 a second, the hand a little after the arm (the
          // whip of a real wing beat); gliding, the arms raised a little and the hands drooped (a gull's shallow M)
          const K = g.blk ? WILDM.gullB : WILDM.gullG, Ms = g.blk ? mul(Mb, M4.S(1.15)) : Mb, S0 = WILDM.G.sh, W0 = WILDM.G.wr, amp = diving ? 0.7 : 0.55;
          const a1 = beating ? 0.1 + amp * Math.sin(pw) : 0.08 + Math.sin(t * 1.3 + g.ph) * 0.04, a2 = beating ? 0.45 * Math.sin(pw - 0.8) : -0.16 + Math.sin(t * 1.1 + g.ph) * 0.03 + 0.05 * Math.sin(t * 0.37 + g.ph * 2);
          drawLit(K.body, Ms);
          for (const sd of [1, -1]){
            const Ma = chain(Ms, M4.T(S0[0] * sd, S0[1], S0[2]), M4.RZ(a1 * sd)); drawLit(sd > 0 ? K.armR : K.armL, Ma);
            drawLit(sd > 0 ? K.handR : K.handL, chain(Ma, M4.T((W0[0] - S0[0]) * sd, W0[1] - S0[1], W0[2] - S0[2]), M4.RZ(a2 * sd)));
          }
        }
        else { drawLit(WILDM.gull, Mb); drawLit(WILDM.wingR, mul(Mb, model(0, 0, 0, 0, 0, flap))); drawLit(WILDM.wingL, mul(Mb, model(0, 0, 0, 0, 0, -flap))); }
      }
    }
    // porpoises and whales surfacing
    for (let e = WILD.ev.length - 1; e >= 0; e--){
      const ev = WILD.ev[e], sp = SPEC[ev.type], age = t - ev.t0;
      if (age > sp.K * sp.I + (ev.type === 'humpback' ? 8 : 3)){ WILD.ev.splice(e, 1); continue; }
      const dx = Math.sin(ev.hd), dz = -Math.cos(ev.hd), px = -dz, pz = dx;
      for (let j = 0; j < ev.n; j++){
        const off = (j - (ev.n - 1) / 2) * sp.sp, lag = j * 0.7;
        for (let k = 0; k < sp.K; k++){
          const lt = age - k * sp.I - lag, T = sp.T; if (lt < 0 || lt > T + (ev.type === 'humpback' && k === sp.K - 1 ? 4 : 0)) continue;
          const along = sp.v * (age - lag), x = ev.x + dx * along + px * off, z = ev.z + dz * along + pz * off;
          if (Math.hypot(x - eye[0], z - eye[2]) > 2500) continue;
          const key = j * 10 + k;
          if (ev.type === 'humpback' && !ev.blown[key] && lt > 0.1){ ev.blown[key] = 1; blow(x + dx * 4.5, 0.6, z + dz * 4.5); }
          if (ev.type === 'orca' && !ev.blown[key] && lt > 0.3){ ev.blown[key] = 1; blow(x + dx * 2.5, 0.3, z + dz * 2.5); }
          const u = Math.min(1, lt / T), y = -sp.r * 1.25 + Math.sin(Math.PI * u) * (sp.r * 1.3 + 0.12), pitch = Math.cos(Math.PI * u) * 0.35;
          if (u < 1) drawLit(WILDM[ev.type], model(x - eye[0], y - eye[1], z - eye[2], -ev.hd, pitch, 0));
          if (ev.type === 'humpback' && k === sp.K - 1 && lt > T * 0.55){
            const f = Math.min(1, (lt - T * 0.55) / 1.5) * (lt > T + 2.5 ? Math.max(0, 1 - (lt - T - 2.5) / 1.5) : 1);
            drawLit(WILDM.fluke, model(x - dx * 5.5 - eye[0], -2.6 + f * 3.6 - eye[1], z - dz * 5.5 - eye[2], -ev.hd, -1.35 * f, 0));
          }
        }
      }
    }
  }
  // ---------- the seabird feeding flocks (steg 182; core/12s-fugl.js says where and when, this draws the birds) ----------
  // Jonas 01.12.2026: «fugler må vises på en realistisk måte i 3d visningen med gode animasjoner og oppførsel som virker ekte basert på den
  // virkelige verden». The behaviour from the sources (docs/planer/radar.md, «Kildene for fuglene»):
  //   gannet: searches 12-27 m up with a few beats (3.9 a second) and a glide, tips over and plunges near vertically from 11-60 m (37 on
  //     average), the wings swept back and folded flat at the entry, at about 24 m/s from 30 m (free fall), under for about 6 s at a
  //     mackerel school, then on the surface, and off again with a short run on the water into the wind;
  //   kittiwake: low, about 4 beats a second, hovers into the wind and dips or plunges shallowly at the surface;
  //   gulls: circle and glide (2.5 beats a second), seize at the surface, and sit on the water;
  //   terns (common and arctic): hover 1-6 m up and plunge shallowly (to half a metre), 3 beats a second (tools/wild/terne.py).
  // Not found in the sources, so set here: how long a gannet sits after a dive (4-12 s), the run's length (about 15 m), the share of gulls
  // sitting (a third). The whole bird only within FLK.near m of the eye (at most FLK.max of them), a white point further out to FLK.far.
  const FLK = {sp:{}, on:!/life0/.test(location.hash) && !(typeof PGFX !== 'undefined' && PGFX.off.life), near:240, far:2600, max:26, F:[], at:-1e9, pts:0, drawn:0, ms:0};
  const FSPL = {x:new Float64Array(240), y:new Float64Array(240), z:new Float64Array(240), vx:new Float64Array(240), vy:new Float64Array(240), vz:new Float64Array(240), age:new Float64Array(240).fill(99), life:new Float64Array(240).fill(1), n:0};
  function flkSplash(x, y, z, k, up){ for (let i = 0; i < k; i++){ const j = FSPL.n = (FSPL.n + 1) % 240; FSPL.x[j] = x + (Math.random() - 0.5) * 0.3; FSPL.y[j] = y; FSPL.z[j] = z + (Math.random() - 0.5) * 0.3; FSPL.vx[j] = (Math.random() - 0.5) * 0.7; FSPL.vz[j] = (Math.random() - 0.5) * 0.7; FSPL.vy[j] = up * (0.35 + Math.random() * 0.65); FSPL.age[j] = 0; FSPL.life[j] = 0.25 + Math.random() * 0.45; } }
  const flkH = (a, b) => hash((a * 2654435761) ^ (b * 40503) ^ 0x9e37);
  // a bird's wings: the arm's beat a1 and the hand's a2 about the body's long axis (as the gull's), and how far both are swept back
  // (sw, 0 open to 1.5 folded along the body)
  function flkBird(K, R, Mb, a1, a2, sw){
    drawLit(K.body, Mb);
    for (const sd of [1, -1]){
      const Ma = chain(Mb, M4.T(R.sh[0] * sd, R.sh[1], R.sh[2]), M4.RY(-sw * sd), M4.RZ(a1 * sd)); drawLit(sd > 0 ? K.armR : K.armL, Ma);
      drawLit(sd > 0 ? K.handR : K.handL, chain(Ma, M4.T((R.wr[0] - R.sh[0]) * sd, R.wr[1] - R.sh[1], R.wr[2] - R.sh[2]), M4.RY(-sw * 0.9 * sd), M4.RZ(a2 * sd)));
    }
  }
  // flap-and-glide: the beat a share of the time (on), the rest gliding with the wings held a little up
  function flkWings(t, f, hz, amp, on, ph){
    const cyc = 3.2 + 2.4 * f, c = ((t + ph * 7) % cyc) / cyc, beating = c < on, pw = t * hz * 2 * Math.PI + ph * 9, w = pw + 0.3 * Math.sin(pw);
    return beating ? [0.1 + amp * Math.sin(w), 0.45 * Math.sin(w - 0.8), Math.cos(w)] : [0.06 + 0.03 * Math.sin(t * 1.3 + ph), -0.12 + 0.03 * Math.sin(t * 1.1 + ph), 0];
  }
  // an angle from a to b by u (0-1) the short way round
  const flkLerpA = (a, b, u) => { let d = ((b - a) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI; return a + d * u; };
  // the pose of one bird of a flock at t: {x, y, z, hd (heading, grid), pitch, roll, a1, a2, sw, vis, on (on the water)} in world metres
  function flkPose(sp, f, i, c, R, t){
    const h = q => flkH(i * 31 + q, f.seed), wd = env.windDir || [1, 0], into = Math.atan2(-wd[0], wd[1]);
    const ang0 = h(1) * 2 * Math.PI, dir = h(2) < 0.5 ? 1 : -1;
    // (the heading as the gulls': atan2(vx, -vz), the model facing -z; atan2(vx, vz) flew half the round sideways or backwards, the kontroll of steg 182)
    const circ = (tt, r, hgt, w) => { const a = ang0 + dir * w * tt; return {x:c[0] + Math.cos(a) * r, z:c[2] + Math.sin(a) * r, hd:Math.atan2(-Math.sin(a) * dir, -Math.cos(a) * dir), y:hgt}; };
    if (sp === 'sule'){
      const hs = 14 + 13 * h(3), hd0 = Math.max(hs + 2, 20 + 30 * h(4)), r = R * (0.4 + 0.6 * h(5)), w = 7.5 / r;   // (about 7.5 m/s along the circle while it searches; the plunge from 20-50 m, the dives' 11-60 with 37 on average)
      const Tt = 0.9, Td = Math.sqrt(2 * (hd0 + 1.5) / 9.81), Tu = 4.5 + 3.5 * h(6), Ts = 4 + 8 * h(7), Tk = 2.2, Tc = 7, Tsr = 10 + 14 * h(8), P = Tsr + Tt + Td + Tu + Ts + Tk + Tc;
      const tc = (t + h(9) * P) % P, k = Math.floor((t + h(9) * P) / P);
      const e = circ(k * P + Tsr, r, hs, w);   // where it tips over
      let q = tc;
      // (the last 4 s of the search it climbs to the height it plunges from, beating harder; a pull-up before the plunge, assumed)
      if (q < Tsr){ const a = circ(k * P + q, r, hs, w), up = Math.max(0, Math.min(1, (q - (Tsr - 4)) / 4)), su = up * up * (3 - 2 * up), W = flkWings(t, h(10), 3.9, up > 0 ? 0.65 : 0.5, up > 0 ? 0.9 : 0.45, h(11));
        return {x:a.x, y:hs + (hd0 - hs) * su + W[2] * -0.06, z:a.z, hd:a.hd, pitch:0.02 + 0.25 * Math.sin(Math.PI * up), roll:-dir * 0.28 * (1 - su), a1:W[0], a2:W[1], sw:0, vis:true}; }
      q -= Tsr;
      if (q < Tt){ const u = q / Tt; return {x:e.x, y:hd0 + 1.5 * u, z:e.z, hd:e.hd, pitch:-1.35 * u * u, roll:0, a1:0.25 * (1 - u), a2:-0.2 * u, sw:0.7 * u, vis:true}; }
      q -= Tt;
      const top = hd0 + 1.5;   // (the fall from there takes about Td: free fall, so it enters at about sqrt(2 g h), 24 m/s from 30 m)
      if (q < Td){ const u = q / Td, y = top - (top / (Td * Td)) * q * q; return {x:e.x + Math.sin(e.hd) * 3 * u, y:Math.max(0, y), z:e.z - Math.cos(e.hd) * 3 * u, hd:e.hd, pitch:-1.42, roll:0, a1:0.05, a2:-0.15, sw:0.7 + 0.8 * Math.min(1, u * 1.4), vis:true, dive:true}; }
      q -= Td;
      const ex = e.x + Math.sin(e.hd) * 3, ez = e.z - Math.cos(e.hd) * 3;
      if (q < Tu) return {x:ex, y:-2, z:ez, hd:e.hd, vis:false, under:true, uq:q};
      q -= Tu;
      if (q < Ts) return {x:ex, y:0, z:ez, hd:into + 0.3 * Math.sin(q * 0.3 + h(12)), pitch:0.05, roll:0, a1:-0.1, a2:-0.25, sw:1.45, vis:true, on:true, pop:q < 0.4};
      q -= Ts;
      if (q < Tk){ const u = q / Tk, d = 16 * u * u, W = [0.1 + 0.85 * Math.sin(t * 4.6 * 2 * Math.PI), 0.5 * Math.sin(t * 4.6 * 2 * Math.PI - 0.8)];
        return {x:ex + Math.sin(into) * d, y:Math.max(0, 3.2 * (u - 0.45) / 0.55) * (u > 0.45 ? 1 : 0), z:ez - Math.cos(into) * d, hd:into, pitch:0.12, roll:0, a1:W[0], a2:W[1], sw:0, vis:true, run:u < 0.55}; }
      q -= Tk;
      const u = q / Tc, s3 = u * u * (3 - 2 * u), x0 = ex + Math.sin(into) * 16, z0 = ez - Math.cos(into) * 16, a = circ((k + 1) * P, r, hs, w), W = flkWings(t, h(10), 3.9, 0.55, 0.8, h(11));
      // (the heading from where it goes, turned smoothly from into the wind at the end of the run: no jump between the run and the climb)
      const u2 = Math.min(1, (q + 0.15) / Tc), s4 = u2 * u2 * (3 - 2 * u2), a2p = circ((k + 1) * P, r, hs, w), mv = Math.atan2((x0 + (a2p.x - x0) * s4) - (x0 + (a.x - x0) * s3), -((z0 + (a2p.z - z0) * s4) - (z0 + (a.z - z0) * s3)));
      return {x:x0 + (a.x - x0) * s3, y:3.2 + (hs - 3.2) * s3, z:z0 + (a.z - z0) * s3, hd:flkLerpA(into, mv, Math.min(1, u / 0.25)), pitch:0.15 * (1 - s3), roll:0, a1:W[0], a2:W[1], sw:0, vis:true};
    }
    if (sp === 'krykkje'){
      // low over the flock: around and into the wind, hovering, then a dip to the surface and up
      const r = R * (0.2 + 0.6 * h(3)), hs = 4 + 6 * h(4), P = 8 + 6 * h(5), tc = (t + h(6) * P) % P, k = Math.floor((t + h(6) * P) / P), w = 6.5 / Math.max(8, r);
      // (the circle's clock runs only while it flies round, so the next round starts where the last dip ended: no jump)
      const a = circ(k * P * 0.55 + Math.min(tc, P * 0.55), r, hs, w), W = flkWings(t, h(7), 4.0, 0.5, 0.85, h(8));
      if (tc < P * 0.55) return {x:a.x, y:hs + 0.6 * Math.sin(t * 0.9 + i), z:a.z, hd:a.hd, pitch:0, roll:-dir * 0.25, a1:W[0], a2:W[1], sw:0, vis:true};
      const q = (tc - P * 0.55) / (P * 0.45), Wh = [0.15 + 0.6 * Math.sin(t * 5 * 2 * Math.PI + i), 0.4 * Math.sin(t * 5 * 2 * Math.PI + i - 0.8)];
      if (q < 0.4) return {x:a.x, y:hs + 0.6 * Math.sin(t * 0.9 + i) * Math.max(0, 1 - q / 0.15), z:a.z, hd:flkLerpA(a.hd, into, Math.min(1, q / 0.15)), pitch:0.25 * Math.min(1, q / 0.15), roll:-dir * 0.25 * Math.max(0, 1 - q / 0.15), a1:Wh[0], a2:Wh[1], sw:0, vis:true};   // turning into the wind and hovering
      const u = (q - 0.4) / 0.6, y = hs * (1 - Math.sin(Math.min(1, u * 1.6) * Math.PI / 2)) + (u > 0.62 ? hs * (u - 0.62) / 0.38 : 0), o = 4 * Math.sin(Math.PI * u);
      return {x:a.x + Math.sin(into) * o, y:Math.max(0.05, y), z:a.z - Math.cos(into) * o, hd:into, pitch:u < 0.6 ? -0.7 : 0.4, roll:0, a1:u < 0.6 ? 0.9 : Wh[0], a2:u < 0.6 ? 0.2 : Wh[1], sw:u < 0.6 ? 0.35 : 0, vis:true, dip:u > 0.58 && u < 0.64};
    }
    if (sp === 'terne'){
      // cruising low with an easy beat (3 a second), then hovering into the wind with quick beats 3-8 m up, a plunge to the surface with
      // the wings half closed, under a moment (to half a metre), and up again beating
      const r = R * (0.2 + 0.7 * h(3)), hs = 3 + 5 * h(4), P = 9 + 6 * h(5), tc = (t + h(6) * P) % P, k = Math.floor((t + h(6) * P) / P), w = 6 / Math.max(8, r);
      const a = circ(k * P * 0.5 + Math.min(tc, P * 0.5), r, hs, w);
      if (tc < P * 0.5){ const W = flkWings(t, h(7), 3.0, 0.55, 0.9, h(8)); return {x:a.x, y:hs + 0.5 * Math.sin(t * 1.1 + i), z:a.z, hd:a.hd, pitch:0, roll:-dir * 0.3, a1:W[0], a2:W[1], sw:0, vis:true}; }
      const q = (tc - P * 0.5) / (P * 0.5), Th = 0.45, Wh = [0.2 + 0.7 * Math.sin(t * 4.5 * 2 * Math.PI + i), 0.35 * Math.sin(t * 4.5 * 2 * Math.PI + i - 0.8)];
      if (q < Th) return {x:a.x, y:hs + 0.5 * Math.sin(t * 1.1 + i) * Math.max(0, 1 - q / 0.15) + 0.15 * Math.sin(t * 3 + i) * Math.min(1, q / 0.15), z:a.z, hd:flkLerpA(a.hd, into, Math.min(1, q / 0.15)), pitch:0.35 * Math.min(1, q / 0.15), roll:-dir * 0.3 * Math.max(0, 1 - q / 0.15), a1:Wh[0], a2:Wh[1], sw:0, vis:true};
      const u = (q - Th) / (1 - Th), dv = 0.12, un = 0.2;
      if (u < dv) return {x:a.x, y:hs * (1 - u / dv), z:a.z, hd:into, pitch:-1.2, roll:0, a1:0.5, a2:-0.1, sw:0.6, vis:true, dip:u > dv * 0.8};
      if (u < dv + un) return {x:a.x, y:-0.3, z:a.z, hd:into, vis:false};
      const v2 = (u - dv - un) / (1 - dv - un), W = flkWings(t, h(7), 3.6, 0.7, 1, h(8));
      const o = 6 * Math.sin(Math.PI * v2);
      return {x:a.x + Math.sin(into) * o, y:hs * Math.sin(Math.min(1, v2 * 1.4) * Math.PI / 2), z:a.z - Math.cos(into) * o, hd:into, pitch:0.3 * (1 - v2), roll:0, a1:W[0], a2:W[1], sw:0, vis:true, pop:v2 < 0.05};
    }
    // gulls: a third sit on the water near the middle, the rest circle and glide, now and then dropping to seize at the surface
    if (h(3) < 0.34){ const rr = R * 0.5 * Math.sqrt(h(4)), a = h(5) * 2 * Math.PI, x = c[0] + Math.cos(a) * rr + Math.sin(t * 0.05 + i) * 1.5, z = c[2] + Math.sin(a) * rr;
      const lunge = ((t + h(6) * 20) % 20) < 0.9, Wl = lunge ? [0.2 + 0.7 * Math.sin(t * 6 * 2 * Math.PI), 0.4 * Math.sin(t * 6 * 2 * Math.PI - 0.8)] : [-0.05, -0.3];
      return {x, y:0, z, hd:h(7) * 6.28 + 0.2 * Math.sin(t * 0.2 + i), pitch:lunge ? 0.2 : 0.05, roll:0, a1:Wl[0], a2:Wl[1], sw:lunge ? 0 : 1.4, vis:true, on:true}; }
    const r = R * (0.3 + 0.8 * h(4)), hs = 6 + 14 * h(5), w = 7 / r, P = 18 + 10 * h(6), tc = (t + h(7) * P) % P;
    const a = circ(t, r, hs, w), W = flkWings(t, h(8), 2.5, 0.55, 0.3, h(9));
    let y = hs + Math.sin(t * 0.7 + i) * 1.2, dp = false; if (tc < 2.4){ const u = tc / 2.4; y = hs * (1 - Math.sin(u * Math.PI) * 0.97); dp = u > 0.45 && u < 0.55; }
    return {x:a.x, y, z:a.z, hd:a.hd, pitch:tc < 2.4 ? -0.3 * Math.cos(tc / 2.4 * Math.PI) : 0, roll:-dir * 0.35, a1:W[0], a2:W[1], sw:0, vis:true, dip:dp, blk:h(10) < 0.33};
  }
  // (a near bird past FLK.max is left out, not drawn as a big point at the eye: only the birds beyond FLK.near are points)
  function drawFlocks(eye, t, dt, H, VP){
    if (!FLK.on || !WILDM || typeof fuglFlocks !== 'function' || env.night > 0.85) { FLK.pts = 0; return; }
    const t0 = performance.now();
    if (t - FLK.at > 2 || t < FLK.at){ FLK.at = t; try { FLK.F = fuglFlocks({x:eye[0] / 1000, y:eye[2] / 1000}, H, FLK.far / 1000); } catch (e){ FLK.F = []; } }
    let full = 0, np = 0; const ST = FLK.st = {dive:0, on:0, run:0, scr:null};   // (what the birds do this frame, and where on the screen a diving gannet is: tests/fugletest.py --stup)
    const order = FLK.F.map(f => ({f, d:Math.hypot(f.p.x * 1000 - eye[0], f.p.y * 1000 - eye[2])})).sort((a, b) => a.d - b.d);
    for (const {f} of order){
      f.seed = f.seed || hashStr(f.id); const cnt = fuglCount(f), R = 30 + 0.8 * f.n, c = [f.p.x * 1000, 0, f.p.y * 1000];
      // (fading in over the first and out over the last tenth of its life)
      const life = Math.min(1, f.age / 0.1, (1 - f.age) / 0.1);
      let i = 0;
      for (const sp of ['sule', 'krykkje', 'maake', 'terne']){
        // (each bird keeps its number while the flock fades in and out: the whole count is numbered, the ones past m are not drawn)
        const all = cnt[sp] || 0, m = Math.round(all * life); if (sp === 'terne' && !WILDM.terne) { i += all; continue; }
        for (let j = 0; j < all; j++, i++){ if (j >= m) continue;
          const P = flkPose(sp, f, i, c, R, t); if (!P.vis) continue;
          const wy = (P.on || P.y < 0.4) ? seaHFast(P.x, P.z, t) : (env.tide || 0), y = (P.on ? wy + 0.04 : P.y + wy);
          const d = Math.hypot(P.x - eye[0], y - eye[1], P.z - eye[2]);
          // the splashes: a column at the gannet's entry, a little one at a dip or a running step
          if (P.dive && P.y < 1.0 && !FLK.sp[i + '_' + f.id + '_' + Math.floor(t / 20)] && d < 900){ FLK.sp[i + '_' + f.id + '_' + Math.floor(t / 20)] = 1; flkSplash(P.x, wy, P.z, 40, 4.5); }
          // (each once: a dip, a running step every quarter second, the pop up after the dive)
          const once = k2 => { const key = i + '_' + f.id + '_' + k2; if (FLK.sp[key]) return false; FLK.sp[key] = 1; return true; };
          if (P.dip && d < 600 && once('d' + Math.floor(t / 3))) flkSplash(P.x, wy, P.z, 6, 1.6);
          if (P.run && d < 600 && once('r' + Math.floor(t * 4))) flkSplash(P.x, wy, P.z, 3, 1.1);
          if (P.pop && d < 600 && once('p' + Math.floor(t / 20))) flkSplash(P.x, wy, P.z, 5, 1.2);
          if (P.dive) ST.dive++; if (P.on) ST.on++; if (P.run) ST.run++;
          if (P.dive && sp === 'sule' && d < FLK.near && !ST.scr){ const v = [P.x - eye[0], y - eye[1], P.z - eye[2]], cw = VP[3] * v[0] + VP[7] * v[1] + VP[11] * v[2] + VP[15];
            if (cw > 0) ST.scr = [((VP[0] * v[0] + VP[4] * v[1] + VP[8] * v[2] + VP[12]) / cw + 1) / 2, (1 - (VP[1] * v[0] + VP[5] * v[1] + VP[9] * v[2] + VP[13]) / cw) / 2, Math.round(d), +y.toFixed(1)]; }
          if (d < FLK.near && full < FLK.max && (sp === 'sule' ? WILDM.sule : sp === 'terne' ? WILDM.terne : WILDM.G)){
            const Mb0 = model(P.x - eye[0], y - eye[1], P.z - eye[2], -P.hd, P.pitch || 0, P.roll || 0);
            if (sp === 'sule') flkBird(WILDM.sule, WILDM.S, Mb0, P.a1, P.a2, P.sw);
            else if (sp === 'terne') flkBird(WILDM.terne, WILDM.T, Mb0, P.a1, P.a2, P.sw);
            else { const K = sp === 'maake' && P.blk ? WILDM.gullB : WILDM.gullG, sc = sp === 'krykkje' ? 0.7 : sp === 'maake' && P.blk ? 1.15 : 1; flkBird(K, WILDM.G, sc !== 1 ? mul(Mb0, M4.S(sc)) : Mb0, P.a1, P.a2, P.sw); }
            full++;
          } else if (d >= FLK.near && d < FLK.far && np < 600){ PB[np * 3] = P.x - eye[0]; PB[np * 3 + 1] = y - eye[1]; PB[np * 3 + 2] = P.z - eye[2]; PA[np] = (sp === 'sule' ? 0.95 : 0.8) * (0.7 + 0.3 * Math.abs(Math.sin(t * 8 + i))); np++; }
        }
      }
    }
    FLK.drawn = full; FLK.pts = np; if (Object.keys(FLK.sp).length > 400) FLK.sp = {};
    // the far birds: white points, a little brighter when the wings catch the light
    if (np){ gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); const c0 = Math.min(1, env.amb[0] * 1.2 + env.sunCol[0] * 0.9); drawPts(np, gl.POINTS, VP, [c0, c0, Math.min(1, c0 * 1.02)], 260, true); gl.disable(gl.BLEND); gl.useProgram(PL.p); }
    FLK.ms = performance.now() - t0;
  }
  function drawFlockSplash(VP, eye, dt){
    let n = 0;
    for (let i = 0; i < 240; i++){
      if (FSPL.age[i] >= FSPL.life[i]) continue;
      FSPL.age[i] += dt; FSPL.vy[i] -= 9.81 * dt; FSPL.x[i] += FSPL.vx[i] * dt; FSPL.y[i] += FSPL.vy[i] * dt; FSPL.z[i] += FSPL.vz[i] * dt;
      PB[n * 3] = FSPL.x[i] - eye[0]; PB[n * 3 + 1] = FSPL.y[i] - eye[1]; PB[n * 3 + 2] = FSPL.z[i] - eye[2]; PA[n] = Math.max(0, 1 - FSPL.age[i] / FSPL.life[i]) * 0.55; n++;
    }
    if (n){ gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const c = Math.min(1, env.amb[0] * 1.3 + env.sunCol[0] * 0.8); drawPts(n, gl.POINTS, VP, [c, c, Math.min(1, c * 1.03)], 24, true); gl.depthMask(true); gl.disable(gl.BLEND); }
  }
  function drawBlows(VP, eye, dt){
    let n = 0;
    for (let i = 0; i < 160; i++){
      if (BLOW.age[i] >= BLOW.life[i]) continue;
      BLOW.age[i] += dt; BLOW.vy[i] -= 2.2 * dt; BLOW.x[i] += BLOW.vx[i] * dt; BLOW.y[i] += BLOW.vy[i] * dt; BLOW.z[i] += BLOW.vz[i] * dt;
      PB[n * 3] = BLOW.x[i] - eye[0]; PB[n * 3 + 1] = BLOW.y[i] - eye[1]; PB[n * 3 + 2] = BLOW.z[i] - eye[2]; PA[n] = Math.max(0, 1 - BLOW.age[i] / BLOW.life[i]) * 0.55; n++;
    }
    if (n){ gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); const c = Math.min(1, env.amb[0] * 1.3 + env.sunCol[0] * 0.8); drawPts(n, gl.POINTS, VP, [c, c, Math.min(1, c * 1.03)], 1600, true); gl.depthMask(true); gl.disable(gl.BLEND); }
  }

  // ---------- other vessels ----------
  function shipHull(m, L, B, D, F, hull, bottom, deck){
    const NS = 14, hw = s => (B / 2) * (s < 0.62 ? 0.94 + 0.06 * s / 0.62 : Math.sqrt(Math.max(0, 1 - ((s - 0.62) / 0.38) ** 2))), zs = s => L / 2 - s * L, fs = s => F + 0.25 * F * s * s;
    const prof = s => { const w = hw(s), f = fs(s), z = zs(s); return [[-w, f, z], [-w * 0.98, 0, z], [-w * 0.8, -D * 0.85, z], [0, -D, z], [w * 0.8, -D * 0.85, z], [w * 0.98, 0, z], [w, f, z]]; };
    const cols = [hull, bottom, bottom, bottom, bottom, hull];
    for (let i = 0; i < NS; i++){ const A = prof(i / NS), B2 = prof((i + 1) / NS); for (let j = 0; j < 6; j++) m.quad(A[j], A[j + 1], B2[j + 1], B2[j], cols[j]); m.quad([-hw(i / NS), fs(i / NS), zs(i / NS)], [hw(i / NS), fs(i / NS), zs(i / NS)], [hw((i + 1) / NS), fs((i + 1) / NS), zs((i + 1) / NS)], [-hw((i + 1) / NS), fs((i + 1) / NS), zs((i + 1) / NS)], deck); }
    const T = prof(0), c = [0, (F - D) / 2, L / 2]; for (let j = 0; j < 6; j++) m.tri(c, T[j], T[j + 1], hull); m.tri(c, T[6], T[0], hull);
  }
  function windows(m, x0, x1, y, z, h, col, sideX){ for (const sx of [-1, 1]) m.box(sideX * sx, y, (x0 + x1) / 2, 0.08, h, Math.abs(x1 - x0), col, 0); }
  function buildNPC(){
    const N = {}, WHT = [0.92, 0.93, 0.92], DK = [0.1, 0.12, 0.15], RB = [0.5, 0.12, 0.1];
    let m = MB(); shipHull(m, 10.5, 3.8, 1.1, 1.2, [0.88, 0.9, 0.92], RB, [0.62, 0.6, 0.55]);
    m.box(0, 1.2, 1.4, 2.4, 2.0, 2.8, WHT, 0, [0.3, 0.32, 0.35]); m.box(0, 2.35, 0.02, 2.46, 0.6, 0.06, DK, 0); windows(m, 0.2, 2.6, 2.35, 0, 0.6, DK, 1.23);
    m.box(0, 3.2, 0.3, 0.12, 3.2, 0.12, [0.3, 0.3, 0.3], 0); m.box(0, 1.2, -3.2, 1.6, 0.35, 1.2, [0.35, 0.37, 0.4], 0); N.sjark = m.mesh();
    m = MB(); shipHull(m, 52, 13, 2.8, 3.2, [0.12, 0.25, 0.45], RB, [0.4, 0.4, 0.42]);
    m.box(4.8, 3.2, 2, 3.2, 5.5, 34, WHT, 0); windows(m, -12, 16, 6.2, 2, 1.1, DK, 3.25 + 1.6);
    m.box(4.8, 8.7, -6, 5, 3, 6, WHT, 0, [0.3, 0.3, 0.3]); m.box(4.8, 10.2, -9.05, 5.1, 1.1, 0.1, DK, 0);
    m.box(-5.5, 3.2, 0, 1.2, 1.1, 44, [0.85, 0.85, 0.8], 0); m.box(0, 3.3, 0, 8, 0.1, 44, [0.35, 0.35, 0.36], 0); N.ferry = m.mesh();
    m = MB(); shipHull(m, 112, 19, 5.5, 6.5, [0.07, 0.07, 0.08], RB, [0.5, 0.5, 0.5]);
    m.box(0, 6.5, 6, 17.6, 14, 70, WHT, 0, [0.7, 0.72, 0.73]);
    for (let r = 0; r < 4; r++) windows(m, -26, 38, 8 + r * 3.2, 6, 1.1, DK, 8.85);
    m.box(0, 20.5, -24, 14, 3.5, 10, WHT, 0); m.box(0, 22.2, -29.1, 14.2, 1.3, 0.2, DK, 0);
    m.box(0, 20.5, 20, 3.2, 7, 5, [0.1, 0.1, 0.1], 0, [0.1, 0.1, 0.1]); m.box(0, 26.2, 20, 3.3, 1.2, 5.1, [0.7, 0.12, 0.1], 0);
    m.box(0, 20.5, -12, 0.3, 9, 0.3, [0.85, 0.85, 0.85], 0); N.coastal = m.mesh();
    m = MB(); shipHull(m, 16, 5.8, 2.4, 2.0, [0.72, 0.16, 0.12], [0.3, 0.3, 0.32], [0.55, 0.55, 0.52]);
    m.box(0, 2.0, -2.2, 3.6, 2.6, 3.8, WHT, 0, [0.3, 0.32, 0.35]); m.box(0, 3.9, -4.12, 3.66, 0.7, 0.06, DK, 0); windows(m, -4.0, -0.4, 3.9, -2.2, 0.7, DK, 1.83);
    m.box(0, 4.6, -1.2, 0.18, 5.5, 0.18, [0.85, 0.85, 0.85], 0); m.box(0, 2.0, 4.2, 1.2, 2.2, 1.2, [0.85, 0.7, 0.15], 0); m.box(0, 4.1, 5.2, 0.25, 0.25, 2.8, [0.85, 0.7, 0.15], 0.3);
    N.kyst = m.mesh();
    N.lights = {kyst:[[0, 10.2, -1.2, 'w'], [-1.9, 5.3, -2.2, 'r'], [1.9, 5.3, -2.2, 'g'], [0, 2.8, 7.8, 'w']], sjark:[[0, 6.4, 0.3, 'w'], [-1.25, 3.4, 0.2, 'r'], [1.25, 3.4, 0.2, 'g'], [0, 1.6, 5.3, 'w']],
      ferry:[[4.8, 13.5, -6, 'w'], [2, 11, -8, 'r'], [7.6, 11, -8, 'g'], [0, 4, 26, 'w']],
      coastal:[[0, 30, -12, 'w'], [-7.2, 23.5, -26, 'r'], [7.2, 23.5, -26, 'g'], [0, 13, 55, 'w']]};
    N.lightPx = {sjark:260};   // the small boats' lights are smaller
    NPCM = N;
  }
  const NLC = {w:[1, 0.95, 0.85], r:[1, 0.12, 0.1], g:[0.1, 1, 0.35]};
  // the player's vessels other than the skiff: meshes from the vessel kit (vessel3d.js), built the first time each type is shown
  const PVM = {}; let PERS = null;
  // a vessel's buffers by type; your own painted boat (liv, vessel3d.js hullLiv) has buffers of its own, whose colours are uploaded
  // again when the paint changes (the shape is the same), so trying colours in the paint shop builds nothing new
  function pvm(t, liv){
    const key = liv ? t + '|own' : t; let E = PVM[key];
    // a design that cuts the hull (vessel3d.js livGeo) is a new shape: the own buffers are built again
    if (E && liv && E.geoK !== livGeo(liv)){ for (const H of [E.hull, E.h1, E.h0]) if (H) for (const b of [H.pb, H.nb, H.cb]) gl.deleteBuffer(b); E = PVM[key] = null; }
    if (!E){ const m = buildVesselModel(t, 2, liv); if (!m) return null;
      const up = o => ({pb:buf(asF32(o.p)), nb:buf(asF32(o.n)), cb:buf(asF32(o.c)), n:o.p.length / 3});
      let cap = null; if (m.cap){ const c = MB(); for (const tr of m.cap) c.tri(tr[0], tr[1], tr[2], [0, 0, 0]); cap = c.mesh(); }
      E = PVM[key] = {hull:up(m.o), glass:up(m.glass), cap, livK:livKey(liv), geoK:livGeo(liv)}; }
    if (liv){ const k = livKey(liv); if (E.livK !== k){ E.livK = k; const m = buildVesselModel(t, 2, liv);
      if (m && m.o.c.length === E.hull.n * 4){ gl.bindBuffer(gl.ARRAY_BUFFER, E.hull.cb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(m.o.c), gl.STATIC_DRAW); } } }
    return E;
  }
  // your boat's middle (1) and far (0) versions (docs/planer/grafikk-batmodeller.md F1, 30.10.2026), built the first time they are
  // wanted and again when the paint or the shape has changed; a model with no such version (lodm, lod1) wears the near one (2) there
  function pvmHull(t, liv, tier){
    const E = pvm(t, liv); if (!E) return null; if (tier >= 2 || !glbPart(t, tier ? 'lodm' : 'lod1')) return E.hull;
    const k = 'h' + tier, want = E.livK + '|' + E.geoK; let H = E[k];
    if (H && H.key !== want){ for (const b of [H.pb, H.nb, H.cb]) gl.deleteBuffer(b); H = E[k] = null; }
    if (!H){ const m = buildVesselModel(t, tier ? 1 : 0.3, liv); if (!m) return E.hull; H = E[k] = {pb:buf(asF32(m.o.p)), nb:buf(asF32(m.o.n)), cb:buf(asF32(m.o.c)), n:m.o.p.length / 3, key:want}; }
    return H;
  }
  // which version of your boat is drawn: by how long she looks in the drawing, in its pixels (her length over the distance, times the
  // drawing's height over the view's height there, so the zoom and the pixel density are in it). QUAL.blod holds [near, middle] in pixels
  // per level, [0, 0] keeps her near at every distance (the level's LOD off); 15 % either way before she changes, so she does not flicker
  const OWNL = {tier:2, px:0};
  function ownTier(t, M){
    const B = QUAL.blod[QUAL.lvl], V = VESSELS[t] || {len:8}; if (!B || !B[0]) return OWNL.tier = 2;
    const d = Math.max(0.1, Math.hypot(M[12], M[13], M[14])), px = OWNL.px = V.len / d * canvas.height / (2 * Math.tan(curFov / 2)), T = OWNL.tier;
    const want = px > B[0] * (T >= 2 ? 0.87 : 1.15) ? 2 : px > B[1] * (T >= 1 ? 0.87 : 1.15) ? 1 : 0;
    // (a device that cannot draw the near one on Low gets the middle one here too: 00-head.js midTick)
    if (OMID.t !== t){ OMID.t = t; OMID.on = OMID.no = false; OMID.tryAt = OMID.bad = 0; }
    OMID.want = want === 2 && !!glbPart(t, 'lodm');
    return OWNL.tier = want === 2 && OMID.on && QUAL.lvl === 0 ? 1 : want;
  }
  // the people on the boats seen from outside: the own boat's skipper and crew by their looks, each local boat's by a look from her id (a dozen
  // in all), made once and kept (kind: 'skip' at the wheel, 'skipDeck' on deck, 'crew')
  const PV = {};
  function personMesh(kind, look, key){
    if (PV[key]) return PV[key];
    const ks = Object.keys(PV); if (ks.length > 160){ for (const q of ks){ const m = PV[q]; gl.deleteBuffer(m.pb); gl.deleteBuffer(m.nb); gl.deleteBuffer(m.cb); delete PV[q]; } }
    const b = VB(); b.lod = 0.6; figBake(b, 0, 0, 0, false, kind === 'skip' ? [[-0.16, 1.08, -0.42], [0.16, 1.08, -0.42]] : null, look);
    return PV[key] = {pb:buf(asF32(b.p)), nb:buf(asF32(b.n)), cb:buf(asF32(b.c)), n:b.p.length / 3};
  }
  const ownPerson = (kind, i) => { const l = seaLook(kind === 'crew' ? lookCrew(i) : lookLead(), kind === 'skip'); if (!l) return null; const key = 'o|' + kind + '|' + lookSig(l); return PV[key] || personMesh(kind, l, key); };
  // a boat of another player: her skipper's and crew's looks as she sent them (lk, ck); the local boats' from a look made from the id
  const npcPerson = (kind, n, i) => {
    const J = julaOn() && (S.settings || {}).jlue !== false ? 'j' : '';   // (in Christmas they wear the red hat, meshes of their own: julaHatt, 12-skiff.js)
    if (n.lk){ const code = kind === 'crew' ? String(n.ck || '').split(';')[i || 0] : n.lk, key = 'p' + J + '|' + kind + '|' + code, look = !PV[key] && lookFromKey(code); if (PV[key]) return PV[key]; if (look) return personMesh(kind, julaHatt(look), key); }
    const h = lookHash(String(n.id)) % 12, key = 'n' + J + '|' + kind + '|' + h; return PV[key] || personMesh(kind, julaHatt(lookFromSeed('npc' + kind + h, kind === 'crew' && h % 5 === 0 ? 'f' : 'm', 24 + (h * 5) % 40, 'sea')), key);
  };
  function people(){
    if (PERS) return PERS; const mk = (hands, kit) => { const b = VB(); b.lod = 0.6; figBake(b, 0, 0, 0, false, hands, kit); return {pb:buf(asF32(b.p)), nb:buf(asF32(b.n)), cb:buf(asF32(b.c)), n:b.p.length / 3}; };
    return PERS = {skip:mk([[-0.16, 1.08, -0.42], [0.16, 1.08, -0.42]], 'skipper'), skipDeck:mk(null, 'skipper'), crew:mk(null, 'crew')};
  }
