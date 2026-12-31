  // ---------- controls ----------
  const ptr = new Map(); let drag = null, pinch = null;
  // the eye turned as by a drag of dx, dy pixels (a finger, the mouse; a controller's right stick, ui/10z-kontroll.js)
  function camLook(dx, dy){ if (ownSee() && !cam.helm){ OWN.auto = false; const z = cam.zoom || 1, y = cam.hy - dx * 0.005 / z; cam.hy = y - 2 * Math.PI * Math.round(y / (2 * Math.PI)); cam.hp = clamp(cam.hp - dy * 0.004 / z, -1.35, 0.9); } else if (cam.helm){ const z = cam.zoom || 1; cam.hy = clamp(cam.hy - dx * 0.005 / z, -2.6, 2.6); cam.hp = clamp(cam.hp - dy * 0.004 / z, -0.6, 0.5); } else { cam.yaw -= dx * 0.006; cam.pitch = clamp(cam.pitch + dy * 0.004, 0.02, 1.4); } }
  canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); ptr.set(e.pointerId, {x:e.clientX, y:e.clientY}); if (ptr.size === 1) drag = {x:e.clientX, y:e.clientY}; else if (ptr.size === 2){ const [a, b] = [...ptr.values()]; pinch = {d:Math.hypot(a.x - b.x, a.y - b.y) || 1, dist:cam.dist, zoom:cam.zoom}; } });
  canvas.addEventListener('pointermove', e => {
    if (!ptr.has(e.pointerId)) return; ptr.set(e.pointerId, {x:e.clientX, y:e.clientY});
    if (ptr.size === 2 && pinch){ const [a, b] = [...ptr.values()], dd = Math.hypot(a.x - b.x, a.y - b.y) || 1; if (cam.helm || ownSee()) cam.zoom = clamp(pinch.zoom * dd / pinch.d, 1, cam.helm ? 8 : 3); else cam.dist = clamp(pinch.dist * pinch.d / dd, cam.who != null ? 1.6 : 7, 8000); }
    // on the bridge a drag down looks down, as a drag to the right looks right (tilbakemelding #40)
    else if (drag && ptr.size === 1){ camLook((e.clientX - drag.x) * camTurnSign(e), e.clientY - drag.y); drag = {x:e.clientX, y:e.clientY}; }
  });
  function ownAhead(){ OWN.auto = true; cam.zoom = 1; }   // (your own eyes: the way he goes and at his work again)
  const up = e => { ptr.delete(e.pointerId); if (ptr.size < 2) pinch = null; if (ptr.size === 1){ const [p] = [...ptr.values()]; drag = {x:p.x, y:p.y}; } else if (!ptr.size) drag = null; };
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('dblclick', () => { if (ownSee() && !cam.helm) ownAhead(); else if (cam.helm){ const G = GEO(vtype()); cam.zoom = 1; cam.hy = 0; cam.hp = G.hp !== undefined ? G.hp : -0.07; cam.fov = G.fov || 55; } else { cam.yaw = 0.55; cam.pitch = 0.26; cam.dist = 21; } }); canvas.addEventListener('pointercancel', up);
  // (in the white room nothing of the page lies over the picture: all but the canvas and what holds it is hidden; Jonas 14.11.2026: «Du kan også fjerne HUD i utviklingsmiljøet»)
  function studioHud(){ const hide = el => { for (const c of el.children){ if (c === canvas) continue; if (c.contains(canvas)) hide(c); else if (STUDIO){ if (c.dataset.stv == null){ c.dataset.stv = c.style.visibility || ''; c.style.visibility = 'hidden'; } } else if (c.dataset.stv != null){ c.style.visibility = c.dataset.stv; delete c.dataset.stv; } } }; if (typeof document !== 'undefined' && document.body) hide(document.body); }
  if (STUDIO) setTimeout(studioHud, 3000);
  // («#se=2», «#se=coffee» in the address: the eye on one of the people on deck from the start, cam.who in 24-cinema.js)
  { const m = /[#,]se=([\w-]+)/.exec((typeof location !== 'undefined' && location.hash) || ''); if (m){ cam.who = /^\d+$/.test(m[1]) ? +m[1] : m[1]; cam.dist = 3; cam.pitch = 0.12; cam.solo = /[#,]alene/.test(location.hash); } }
  canvas.addEventListener('wheel', e => { e.preventDefault(); if (cam.helm || ownSee()) cam.zoom = clamp(cam.zoom * Math.exp(-e.deltaY * 0.0015), 1, cam.helm ? 8 : 3); else cam.dist = clamp(cam.dist * Math.exp(e.deltaY * 0.0012), cam.who != null ? 1.6 : 7, 8000); }, {passive:false});

  // the paint shop (ui/10j-paint.js): the camera turns slowly round your own boat, and she sits in the middle of what the drawer leaves
  // free (left of it lying down, above it standing up), so the colour being tried is seen as it is chosen
  // (standing up the view is narrow: the camera goes further out, so all of her shows)
  let PAINTV = null;
  function paintView(on){
    if (on){ if (PAINTV) return; PAINTV = {was:active, yaw:cam.yaw, pitch:cam.pitch, dist:cam.dist, el:document.getElementById('drawer'), port:innerHeight > innerWidth};
      const V = VESSELS[vtype()]; cam.pitch = 0.2; cam.dist = Math.max(11, V.len * 1.6) * (innerHeight > innerWidth ? 1.7 : 1); cam.yaw = 1.1; if (!active) show(true, true); }
    else if (PAINTV){ const P = PAINTV; PAINTV = null; cam.yaw = P.yaw; cam.pitch = P.pitch; cam.dist = P.dist; if (!P.was) show(false); }
  }
  function paintAim(C, yawW){
    const port = innerHeight > innerWidth; if (port !== PAINTV.port){ PAINTV.port = port; cam.dist *= port ? 1.7 : 1 / 1.7; }   // the screen turned
    const el = PAINTV.el; if (!el || el.hidden) return; const r = el.getBoundingClientRect(), W = innerWidth || 1, Hh = innerHeight || 1, tf = Math.tan(27.5 * DEG) * cam.dist;
    if (r.left > W * 0.3){ const k = (W - r.left) / W * tf * (W / Hh); C[0] += Math.cos(yawW) * k; C[2] += Math.sin(yawW) * k; }
    else C[1] -= Math.max(0, Hh - r.top) / Hh * tf;
  }
  // trying gear on before it is bought (M3, docs/planer/butikker-og-sponsorer.md): the item tried, one just bought being lifted aboard
  // (HOIST, 10 s) and those waiting to be fitted are drawn on your own boat as if they were hers, the camera turning round her as in the
  // paint shop. Drawing only: frame() (24-cinema.js) swaps S.equip for the frame and puts it back before anything else runs
  let TRYK = null, HOIST = null, HOISTTM = 0;
  const TRY3D = ['linehaler', 'garnhaler', 'teinehaler', 'jukse', 'krabbekar', 'radar', 'radarA', 'linesetter', 'garnrenne'];
  function tryView(k){ k = TRY3D.includes(k) ? k : null; if (k === TRYK) return; TRYK = k; if (k) paintView(true); else if (!HOIST) paintView(false); }
  function hoist(k){ if (!TRY3D.includes(k) || !S.boat || S.boat.status !== 'port') return; HOIST = {k, t0:performance.now()}; paintView(true); clearTimeout(HOISTTM);
    HOISTTM = setTimeout(() => { HOIST = null; if (!TRYK) paintView(false); }, 10000); }
  function tryEq(){
    if (!S.equip) return null; const ks = (S.jobs || []).filter(j => j.kind === 'fit' && TRY3D.includes(j.k)).map(j => j.k);
    if (TRYK) ks.push(TRYK); if (HOIST && !ks.includes(HOIST.k)) ks.push(HOIST.k); if (!ks.length) return null;
    const E = Object.assign({}, S.equip); for (const k of ks) E[k] = k === 'jukse' ? (E.jukse || 0) + 1 : true; return E;
  }
  // how high above its place the item being lifted aboard hangs: down from 5 m over the first 6 s, eased in
  function liftY(k){ if (!HOIST || HOIST.k !== k) return 0; const u = clamp((performance.now() - HOIST.t0) / 6000, 0, 1), s = u * u * (3 - 2 * u); return 5 * (1 - s); }
  const tryLive = k => TRYK === k || !!(HOIST && HOIST.k === k);
  // the market's showroom: a vessel type drawn afloat off the harbour you are in, the camera turning round it; null ends it
  let SHOW = null, SHOWWANT = null;
  function showroom(type){
    if (!type){ SHOWWANT = null; if (SHOW){ const was = SHOW.was; SHOW = null; cam.yaw = 0.55; cam.pitch = 0.26; cam.dist = 21; if (!was) show(false); } if (hooks.onShowroom) hooks.onShowroom(null); return; }
    const V = VESSELS[type]; if (!V || !vesselSpec(type)) return;
    // (her model still on its way, O0: «Henter båten …» over the game while it is fetched first, and the showroom opens when it is in,
    // unless another was asked for meanwhile; nothing of hers is drawn from the stand-in, ui/11-boot.js showroomWait)
    if (typeof glbWaits === 'function' && glbWaits(type)){ SHOWWANT = type; showroomWait(type).then(() => { if (SHOWWANT === type){ SHOWWANT = null; showroom(type); } }); return; }
    SHOWWANT = null;
    const b = S.boat, pt = (b.port && portById(b.port)) || nearestPort(b.pos), a = approachPath(pt), q = a.length ? [a[0], a[a.length - 1]].sort((u, w) => dist(w, pt.p) - dist(u, pt.p))[0] : b.pos;
    SHOW = {t:type, x:q.x * 1000, z:q.y * 1000, h:Math.atan2(pt.p.x - q.x, -(pt.p.y - q.y)) + 1.2, was:active};
    cam.helm = false; cam.pitch = 0.18; cam.dist = Math.max(13, V.len * 1.7); cam.yaw = 1.1;
    if (!active) show(true);
    if (hooks.onShowroom) hooks.onShowroom(type);
  }
  function show(on, auto){
    if (on && !ready){ ASK3D = true;
      const no3d = () => toast(t('no3d') + (failWhy ? ' (' + failWhy + ')' : ''));
      if (failed){ if (!auto) no3d(); return false; }
      // (the models that come behind the letter first, ui/11-boot.js bootDataLate: every reader below sees them as it always did)
      if (!loading){ loading = true; toast(t('loading3d')); (typeof modelsReady === 'function' ? modelsReady() : Promise.resolve()).then(init).then(ok => { loading = false; if (ok) show(true, auto); else { if (hooks.on3dFail) hooks.on3dFail(); if (!auto) no3d(); } }); }
      return false;
    }
    if (!!on !== active){ try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor(on ? '3d' : 'kart'); } catch (e){} if (on){ HFR.t0 = performance.now(); HFR.n = 0; HFR.max = 0; HFR.i = 0; HFR.part = null; } }   // (steg 139)
    active = !!on; canvas.hidden = !active; labelsEl.hidden = !active;
    document.getElementById('map').style.visibility = active ? 'hidden' : 'visible';
    // (behind the chart the hidden canvas let go of its drawing buffer, 1 x 1: at full size, with the antialiasing's samples and the
    // depth, it was tens of MB on a phone that nothing showed, on pages that stopped after half an hour on the chart, mostly iPhones;
    // klynge:730786ec, tests/kartminne.py. resize() gives it its size again as the view comes back, before the first frame)
    if (active){ resize(); bv.init = false; lastF = 0; if (!raf) raf = requestAnimationFrame(frame); } else { qmAlive(false); canvas.width = canvas.height = 1; }
    // (till the first picture has come to its end, 24-cinema.js picStop, the page stays as it was: behind the loading screen, or on the
    // chart; G3.isActive says no and G3.pending yes. Left before that, the loading screen is let go, and the page is told of the chart alone)
    if (active && PIC1.k !== PIC1.end && !NO3D && !STUDIO && !(typeof glbWaits === 'function' && glbWaits(S.boat.type))){ if (!PIC1.wait){ PIC1.r = ROADS; PIC1.f = FINE; } PIC1.wait = true; picShow(false); return true; }
    if (!active) picView(true);
    if (hooks.onView) hooks.onView(active);
    return true;
  }
  // the measuring run (F0): every set-up of k (the model's work over) and n (more boats round her) for 2.5 s to settle and 4 s
  // measured, the camera off her quarter so the group is in view; the table goes on the screen and into window.BENCHR
  async function bench(ks, ns){
    ks = ks || [1, 2, 4, 8]; ns = ns || [0, 5, 10, 20]; const wait = ms => new Promise(r => setTimeout(r, ms)), out = [], c = cam, keep = {yaw:c.yaw, pitch:c.pitch, dist:c.dist, helm:c.helm};
    const el = document.createElement('div'); el.id = 'benchOut'; el.style.cssText = 'position:fixed;left:8px;top:8px;z-index:99999;background:rgba(0,0,0,0.82);color:#fff;font:13px/1.35 monospace;padding:10px 12px;border-radius:8px;max-width:94vw;white-space:pre;pointer-events:auto';
    document.body.appendChild(el); const G = GEO(vtype()) || {}, L = (G.stern || 5) * 2;
    const head = 'Måling F0 · ' + vtype() + ' · ' + (GPU || 'ukjent GPU') + ' · nivå ' + QUAL.lvl + ' · ' + innerWidth + '×' + innerHeight + ' @' + (window.devicePixelRatio || 1) + '\n k  båter   trekanter     ms   bilder/s  over 20 ms\n';
    BENCH.on = true; c.helm = false; c.yaw = 0.7; c.pitch = 0.35; c.dist = Math.max(30, L * 3.2);
    try {
      for (const n of ns) for (const k of ks){
        BENCH.k = k; BENCH.n = n; BENCH.rec = false; el.textContent = head + out.map(r => r.line).join('\n') + '\n… k=' + k + ' n=' + n; await wait(2500);
        BENCH.sum = BENCH.cnt = BENCH.slow = 0; BENCH.rec = true; await wait(4000); BENCH.rec = false;
        const ms = BENCH.cnt ? BENCH.sum * 1000 / BENCH.cnt : 0, r = {k, n, tris:BENCH.tris, ms:Math.round(ms * 10) / 10, fps:Math.round(ms ? 1000 / ms : 0), slow:BENCH.cnt ? Math.round(100 * BENCH.slow / BENCH.cnt) : 0};
        r.line = String(k).padStart(2) + String(n + 1).padStart(7) + String(r.tris).padStart(12) + String(r.ms).padStart(7) + String(r.fps).padStart(10) + String(r.slow + ' %').padStart(11); out.push(r);
      }
    } finally { BENCH.on = false; BENCH.k = 1; BENCH.n = 0; Object.assign(c, keep); }
    el.textContent = head + out.map(r => r.line).join('\n') + '\n\nTa et skjermbilde og send det. Trykk her for å lukke.'; el.onclick = () => el.remove();
    window.BENCHR = {gpu:GPU, lvl:QUAL.lvl, type:vtype(), rows:out.map(({line, ...r}) => r)}; return window.BENCHR;
  }
  // the measuring run for the other players' boats (TP1, steg 108; #benchpeer): n stand-in players of her type round her (40 to 130 m,
  // within the names' and the flags' 250 m), each with her own registration mark and flag, first each in her own paint ('ulik'), then
  // all in the same ('lik'). 6 s to settle (the models are made), then 4 s timed. The painted models' buffers (how many, MB sent to the
  // GPU, vessel3d.js livPaint and 20-trawl-seine.js npcKB: per set-up the painted models made and the MB sent in it, and those alive),
  // the flags drawn and the frame time go on the screen and into window.BENCHP; the stand-ins are taken away after. Lie still for it:
  // the stand-ins are other boats to everything that looks at PEERS for those 20 s (only the badges leave them out, bench:true). docs/systemer/baater.md 4.23 has the numbers
  async function benchPeers(n){
    n = n || 20; const wait = ms => new Promise(r => setTimeout(r, ms)), b = S.boat, c = cam, kc = {yaw:c.yaw, pitch:c.pitch, dist:c.dist, helm:c.helm}, out = [];
    // (the stand-ins are put back in every quarter second: the cloud's list of players, ui/10h-world.js, takes PEERS anew every 15 s)
    let stand = []; const drop = () => { for (let i = PEERS.length - 1; i >= 0; i--) if (stand.includes(PEERS[i])) PEERS.splice(i, 1); }, keepIn = setInterval(() => { for (const q of stand) if (!PEERS.includes(q)) PEERS.push(q); }, 250);
    const pal = HULLPAL.map(e => e[0]).filter(k => k !== 'orig' && palRGB(k)), fl = Object.keys(FLAGS);
    const el = document.createElement('div'); el.id = 'benchOut'; el.style.cssText = 'position:fixed;left:8px;top:8px;z-index:99999;background:rgba(0,0,0,0.82);color:#fff;font:13px/1.35 monospace;padding:10px 12px;border-radius:8px;max-width:94vw;white-space:pre;pointer-events:auto';
    document.body.appendChild(el);
    const head = 'Måling TP1 · ' + n + ' spillerbåter (' + vtype() + ') · ' + (GPU || 'ukjent GPU') + ' · nivå ' + QUAL.lvl + ' · ' + innerWidth + '×' + innerHeight + ' @' + (window.devicePixelRatio || 1) + '\n maling   laget    i live      MB     ms  bilder/s  flagg\n';
    BENCH.on = true; BENCH.k = 1; BENCH.n = 0; c.helm = false; c.yaw = 0.7; c.pitch = 0.5; c.dist = 170;
    try {
      for (const mode of ['ulik', 'lik']){
        drop(); stand = [];
        for (let i = 0; i < n; i++){ const a = i / n * Math.PI * 2, r = 0.04 + 0.09 * ((i * 7) % n) / n, paint = mode === 'ulik' ? 'h:' + pal[i % pal.length] + (i >= pal.length ? ';r:hvit' : '') : 'h:kobolt;r:hvit';
          stand.push({id:'bench' + String(i).padStart(5, '0'), boat:'Måling ' + (i + 1), vtype:b.type, x:b.pos.x + Math.cos(a) * r, y:b.pos.y + Math.sin(a) * r, hd:a, v:0, st:'fishing', at:Date.now() + 36e5, bench:true,
            liv:paint + ';f:' + fl[i % fl.length] + '.rekt;m:T.' + (100 + i) + '.LK'}); }
        PEERS.push(...stand);
        const m0 = NKBP.made, u0 = NKBP.up; el.textContent = head + out.map(r => r.line).join('\n') + '\n… ' + mode; await wait(6000);
        BENCH.sum = BENCH.cnt = BENCH.slow = 0; BENCH.rec = true; let fl0 = 0, fk = 0; const tk = setInterval(() => { fl0 = Math.max(fl0, PFLAG.drawn); fk++; }, 250); await wait(4000); BENCH.rec = false; clearInterval(tk);
        const ms = BENCH.cnt ? BENCH.sum * 1000 / BENCH.cnt : 0, r = {mode, n, models:NKBP.made - m0, alive:NKBP.n, mb:+((NKBP.up - u0) / 1048576).toFixed(2), ms:Math.round(ms * 10) / 10, fps:Math.round(ms ? 1000 / ms : 0), flags:fl0};
        r.line = mode.padStart(7) + String(r.models).padStart(10) + String(r.alive).padStart(9) + String(r.mb).padStart(8) + String(r.ms).padStart(7) + String(r.fps).padStart(10) + String(r.flags).padStart(7); out.push(r);
      }
    } finally { BENCH.on = false; clearInterval(keepIn); drop(); Object.assign(c, kc); }
    el.textContent = head + out.map(r => r.line).join('\n') + '\n\nTa et skjermbilde og send det. Trykk her for å lukke.'; el.onclick = () => el.remove();
    window.BENCHP = {gpu:GPU, lvl:QUAL.lvl, type:vtype(), cap:NKBP.cap, rows:out.map(({line, ...r}) => r)}; return window.BENCHP;
  }
  if (/benchpeer/.test(location.hash)) (function go(){ if (active && S.boat) setTimeout(() => benchPeers(), 6000); else setTimeout(go, 1000); })();
  else if (/bench/.test(location.hash)) (function go(){ if (active && S.boat) setTimeout(() => bench(), 6000); else setTimeout(go, 1000); })();
  // ---------- the profile (#prof, F1) ----------
  // The parts of a frame as PMK marks them in frame0: the updates before drawing (the boat, the waves, the foam texture, the chunks, the
  // camera), the sky, the far pass's land, statics and boats, its wind turbines and sea, the near pass's land, statics, trees and the near
  // field, your boat with her people and deck and the plant she lies at, the other things (the fleet, the air, the gear in the sea, the
  // docks, the wildlife), the flags and the near sea, and the lights, glass and effects last.
  const PSEC = ['upd', 'sky', 'farT', 'farSea', 'nearT', 'boat', 'obj', 'nearSea', 'fx'];
  const PSNAME = {upd:'oppdatering', sky:'himmel', farT:'fjernt land', farSea:'fjern sjø', nearT:'nært land, trær', boat:'egen båt', obj:'flåten, ting', nearSea:'nær sjø', fx:'lys og glass'};
  // the GPU's timer: one TIME_ELAPSED query per part per frame, read some frames later, all dropped when the GPU says the times were
  // disjoint (a power state change); WebGL 2 has it as EXT_disjoint_timer_query_webgl2, WebGL 1 as EXT_disjoint_timer_query
  const PQ = {tried:false, x:null, v2:false, free:[], cur:null, frame:[], pend:[]}, PX1 = new Uint8Array(4);
  function pqInit(){ if (PQ.tried) return PQ.x; PQ.tried = true;
    try { PQ.x = (GL2 && gl.getExtension('EXT_disjoint_timer_query_webgl2')) || null; PQ.v2 = !!PQ.x; if (!PQ.x) PQ.x = gl.getExtension('EXT_disjoint_timer_query') || null; } catch (e){ PQ.x = null; }
    return PQ.x; }
  const pqNew = () => PQ.free.pop() || (PQ.v2 ? gl.createQuery() : PQ.x.createQueryEXT());
  const pqBegin = q => PQ.v2 ? gl.beginQuery(PQ.x.TIME_ELAPSED_EXT, q) : PQ.x.beginQueryEXT(PQ.x.TIME_ELAPSED_EXT, q);
  const pqEnd = () => PQ.v2 ? gl.endQuery(PQ.x.TIME_ELAPSED_EXT) : PQ.x.endQueryEXT(PQ.x.TIME_ELAPSED_EXT);
  const pqReady = q => PQ.v2 ? gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE) : PQ.x.getQueryObjectEXT(q, PQ.x.QUERY_RESULT_AVAILABLE_EXT);
  const pqVal = q => PQ.v2 ? gl.getQueryParameter(q, gl.QUERY_RESULT) : PQ.x.getQueryObjectEXT(q, PQ.x.QUERY_RESULT_EXT);
  function pqPoll(){
    const dis = gl.getParameter(PQ.x.GPU_DISJOINT_EXT);
    while (PQ.pend.length){ const F = PQ.pend[0], last = F.q[F.q.length - 1]; if (!dis && last && !pqReady(last[1])) break; PQ.pend.shift();
      if (!dis){ let s = 0; for (const [k, q] of F.q){ const ms = pqVal(q) / 1e6; F.acc.gpu[k] = (F.acc.gpu[k] || 0) + ms; s += ms; } F.acc.gpuN++; F.acc.gpuSum += s; }
      for (const [, q] of F.q) if (dis) PQ.v2 ? gl.deleteQuery(q) : PQ.x.deleteQueryEXT(q); else PQ.free.push(q); }
  }
  const pAcc = () => ({n:0, sum:0, slow:0, js:0, cpu:{}, gpu:{}, gpuN:0, gpuSum:0, wait:0, hist:new Array(8).fill(0), lt:0, ltN:0});
  const PHIST = [9, 12, 15, 18, 22, 28, 36];   // the frame intervals' bins (ms): 144, 120, 90/72, 60, 50, 40, 30 Hz and slower
  // a frame begins (from frame0, with the interval since the last one and when frame() began)
  function profBegin(rdt, j0){ const P = PROF, A = P.acc; P.f0 = j0; P.cur = 'upd'; P.t0 = j0;
    if (P.rec && A){ A.n++; A.sum += rdt; if (rdt > 1 / 50) A.slow++; const ms = rdt * 1000; let b = 0; while (b < PHIST.length && ms >= PHIST[b]) b++; A.hist[b]++; }
    if (PQ.x && A){ PQ.frame = []; const q = pqNew(); pqBegin(q); PQ.frame.push(['upd', q]); PQ.cur = q; } }
  function profMark(k){ const P = PROF, A = P.acc; if (!A || !P.cur) return;
    if (P.sync) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, PX1);
    const n = performance.now(); if (P.rec) A.cpu[P.cur] = (A.cpu[P.cur] || 0) + n - P.t0; P.cur = k; P.t0 = n;
    if (PQ.x && PQ.cur){ pqEnd(); PQ.cur = null; if (k){ const q = pqNew(); pqBegin(q); PQ.frame.push([k, q]); PQ.cur = q; } } }
  function profEnd(){ const P = PROF, A = P.acc; profMark(null); if (!A) return;
    if (P.wait){ const w0 = performance.now(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, PX1); if (P.rec) A.wait += performance.now() - w0; }
    if (P.rec) A.js += performance.now() - P.f0;
    if (PQ.x){ if (PQ.frame.length) PQ.pend.push({acc:A, q:PQ.frame}); PQ.frame = []; pqPoll(); } }
  // the run: each set-up 2.5 s to settle and 4 s measured, from where the camera is (put the boat where the frame is slow first); then the
  // parts of the frame live, every half second, until the table is tapped. The rows: the frame interval (ms and frames a second), the
  // share over 20 ms, the main thread's time in the frame (JS), the GPU's (where it has a timer) and the wait for the GPU at the end.
  const PSET = [['som nå', {}], ['tomt bilde', {skip:{all:1}}], ['tetthet 0,75', {dpr:0.75}], ['tetthet 1', {dpr:1}], ['tetthet full', {dpr:9}],
    ['uten terreng', {skip:{terr:1}}], ['uten sjø', {skip:{sea:1}}], ['uten trær/nær', {skip:{trees:1}}], ['uten båter', {skip:{boats:1}}], ['uten redskap under vann', {skip:{gear:1}}],
    ['vent på GPU', {wait:true}], ['synk per del', {sync:true}]];
  async function prof(sets){
    sets = sets || PSET; const wait = ms => new Promise(r => setTimeout(r, ms)), out = [], P = PROF; let live = null, lt = null;
    const old = document.getElementById('profOut'); if (old) old.remove();
    const el = document.createElement('div'); el.id = 'profOut'; el.style.cssText = 'position:fixed;left:8px;top:8px;z-index:99999;background:rgba(0,0,0,0.84);color:#fff;font:12px/1.3 monospace;padding:10px 12px;border-radius:8px;max-width:96vw;max-height:96vh;overflow:auto;white-space:pre;pointer-events:auto';
    document.body.appendChild(el); pqInit();
    const f1 = v => (Math.round(v * 10) / 10).toFixed(1);
    const head = () => 'Profil F1 · ' + vtype() + ' · ' + (GPU || 'ukjent GPU') + '\nWebGL ' + (GL2 ? 2 : 1) + ' · GPU-tid ' + (PQ.x ? 'ja' : 'nei (nettleseren gir ikke tidtakeren)') + ' · nivå ' + QUAL.lvl + ' · vindu ' + innerWidth + '×' + innerHeight + ' @' + (window.devicePixelRatio || 1) + ' · tegnes ' + canvas.width + '×' + canvas.height + '\n';
    const rowHead = 'oppsett             ms   b/s  >20ms     JS    GPU   vent  tegnes\n';
    const row = (nm, A, px) => { const n = Math.max(1, A.n), ms = A.sum * 1000 / n;
      return nm.padEnd(15) + f1(ms).padStart(7) + String(Math.round(ms ? 1000 / ms : 0)).padStart(6) + (Math.round(100 * A.slow / n) + ' %').padStart(7) + f1(A.js / n).padStart(7) + (A.gpuN ? f1(A.gpuSum / A.gpuN) : '-').padStart(7) + (A.wait ? f1(A.wait / n) : '-').padStart(7) + '  ' + px; };
    const hist = A => 'bildeintervall (ms): ' + ['<9', '9-12', '12-15', '15-18', '18-22', '22-28', '28-36', '>36'].map((b, i) => b + ':' + Math.round(100 * A.hist[i] / Math.max(1, A.n)) + '%').join(' ');
    const secs = (A, S) => 'del               JS ms  GPU ms  synk ms\n' + PSEC.map(k => PSNAME[k].padEnd(16) + f1((A.cpu[k] || 0) / Math.max(1, A.n)).padStart(7) + (A.gpuN ? f1((A.gpu[k] || 0) / A.gpuN) : '-').padStart(8) + (S ? f1((S.cpu[k] || 0) / Math.max(1, S.n)) : '-').padStart(9)).join('\n');
    const longTasks = A => { try { lt = new PerformanceObserver(l => { for (const e of l.getEntries()){ A.ltN++; A.lt += e.duration; } }); lt.observe({type:'longtask'}); } catch (e){ lt = null; } };
    let base = null, syncA = null;
    P.on = true;
    try {
      for (const [nm, o] of sets){
        Object.assign(P, {skip:o.skip || {}, dpr:o.dpr || 0, sync:!!o.sync, wait:!!o.wait, rec:false, acc:pAcc()});
        el.textContent = head() + rowHead + out.map(r => r.line).join('\n') + '\n… ' + nm; await wait(2500);
        const A = P.acc = pAcc(); if (lt) lt.disconnect(); longTasks(A); P.rec = true; await wait(4000); P.rec = false; await wait(150);
        const r = {set:nm, ms:Math.round(A.sum * 10000 / Math.max(1, A.n)) / 10, js:Math.round(A.js * 10 / Math.max(1, A.n)) / 10, gpu:A.gpuN ? Math.round(A.gpuSum * 10 / A.gpuN) / 10 : null, wait:Math.round(A.wait * 10 / Math.max(1, A.n)) / 10, slow:Math.round(100 * A.slow / Math.max(1, A.n)), px:canvas.width + '×' + canvas.height, lt:A.ltN, ltMs:Math.round(A.lt), hist:A.hist.slice()};
        r.line = row(nm, A, r.px); out.push(r); if (!base) base = A; if (o.sync) syncA = A;
      }
    } finally { Object.assign(P, {skip:{}, dpr:0, sync:false, wait:false, rec:false}); if (lt){ lt.disconnect(); lt = null; } }
    // what stays on the screen: the table, the first set-up's intervals and long tasks, and the parts of the frame now, live
    const sum = head() + rowHead + out.map(r => r.line).join('\n') + '\n\n' + (base ? hist(base) + '\nlange oppgaver (over 50 ms) i 4 s: ' + out[0].lt + ', ' + out[0].ltMs + ' ms\n\n' : '');
    window.PROFR = {gpu:GPU, gl:GL2 ? 2 : 1, timer:!!PQ.x, lvl:QUAL.lvl, type:vtype(), dpr:window.devicePixelRatio || 1, rows:out.map(({line, ...r}) => r), secs:base ? Object.fromEntries(PSEC.map(k => [k, {js:Math.round((base.cpu[k] || 0) * 100 / Math.max(1, base.n)) / 100, gpu:base.gpuN ? Math.round((base.gpu[k] || 0) * 100 / base.gpuN) / 100 : null, sync:syncA ? Math.round((syncA.cpu[k] || 0) * 100 / Math.max(1, syncA.n)) / 100 : null}])) : {}};
    let liveA = P.acc = pAcc(); P.rec = true;
    const show = () => { el.textContent = sum + 'Nå (siste 2 s):\n' + secs(liveA, syncA) + '\n' + row('nå', liveA, canvas.width + '×' + canvas.height) + '\n\nTa et skjermbilde og send det. Trykk her for å lukke.'; };
    show(); let tick = 0;
    live = setInterval(() => { if (!document.body.contains(el)){ clearInterval(live); P.on = false; P.acc = null; return; } if (++tick % 4 === 0){ show(); liveA = P.acc = pAcc(); } }, 500);
    el.onclick = () => { clearInterval(live); P.on = false; P.rec = false; P.acc = null; el.remove(); };
    return window.PROFR;
  }
  if (/prof/.test(location.hash)) (function go(){ if (active && S.boat) setTimeout(() => prof(), 6000); else setTimeout(go, 1000); })();
  return {
    bench, benchPeers, prof, prep,
    // the quality: with a setting ('auto', 'low', 'mid', 'high') it applies it; returns the level now and the frame rate
    // the player's graphics settings (PGFX, 00-head.js): with an object, the live ones apply at once and all are kept on the device
    gfx(set){ if (set){ Object.assign(PGFX, set, {off:Object.assign({}, PGFX.off, set.off || {})}); try { localStorage.setItem(PGFX_KEY, JSON.stringify(PGFX)); } catch (e){} if (active) resize(); } return JSON.parse(JSON.stringify(PGFX)); },
    // (down: a marker from a failure is stored, which the button can forget; not what the device simply lacks, as WebGL 2 or a GPU)
    learned(){ const ls = k => { try { return localStorage.getItem(k) || ''; } catch (e){ return ''; } }; let ss = false; try { ss = !!sessionStorage.getItem(GL1_SESSION); } catch (e){}
      const g1 = ls(GL1_KEY); return {down:g1 === GL1_VER || g1 === GL1_VER + ':1' || ss || +ls(SEA_KEY) > 0 || ls(SEA_MID) === SEA_VER + ':no2' || !!seaOkGet() || QM.cap < 3, auto:aqTop() < 2}; },
    unlearn(){ for (const k of LEARNED()) try { localStorage.removeItem(k); } catch (e){} for (const k of [GL1_SESSION, 'dsb_gl1_reload']) try { sessionStorage.removeItem(k); } catch (e){} },
    quality(v){ if (v){ if (v !== AQ.set){ AQ.set = v; AQ.tr = null; AQ.bad = AQ.good = AQ.sf = 0; } S.settings.q3d = v; qualSet(); } return {lvl:QUAL.lvl, set:S.settings.q3d || 'auto', fps:FPS.v, ultra:UINT}; },
    show, toggle(){ return show(!active); },
    // (steg 139, ui/10f-cloud.js hangWatch: f1 the longest frame was the first drawn since the view was shown; the longest is reset)
    hangInfo(){ const o = {on:active, up_s:active && HFR.t0 ? Math.round((performance.now() - HFR.t0) / 1000) : null, n:HFR.n, max_ms:Math.round(HFR.max), f1:HFR.max > 0 && HFR.i <= 1, part:HFR.part}; HFR.max = 0; HFR.i = 0; HFR.part = null; return o; }, hold(on){ HOLD = !!on; if (!on) lastF = 0; else qmAlive(false); }, isActive:() => active && !PIC1.wait, pending:() => active && PIC1.wait, say:say3d, crewFx:crewFx3d, sayWorker, sayBoat, anchorAlarm:anchorAlarm3d, haltNeed:() => dynLive() ? dynHaltNeed() : active ? trkHaltNeed() : 0, get failWhy(){ return failWhy; },
    // the next frame as a JPEG data URL (or null when no frame comes within 2 s)
    // whether a point (km, and metres above the ground) is in the picture the camera shows now: in front within the picture's width,
    // and no ground between (Kystposten's lighthouse pictures, ui/05f-turer.js)
    seen(xk, yk, hm){ if (!active || NO3D || !canvas) return null; const e = lastEye, x = xk * 1000, z = yk * 1000, y = Math.max(terrH(x, z), 0.2) + (hm || 10), dx = x - e[0], dz = z - e[2], d = Math.hypot(dx, dz) || 1;
      const asp = canvas.width / Math.max(1, canvas.height), half = Math.atan(Math.tan(curFov / 2) * asp), fl = Math.hypot(camFwd[0], camFwd[1]) || 1, ang = Math.acos(Math.max(-1, Math.min(1, (dx * camFwd[0] + dz * camFwd[1]) / (d * fl))));
      let clear = true; for (let i = 1; i < 32 && clear; i++){ const f = i / 32; if (d * (1 - f) < 150) break; if (terrH(e[0] + dx * f, e[2] + dz * f) > e[1] + (y - e[1]) * f + 2) clear = false; }
      return {d:Math.round(d), ang:Math.round(ang * 180 / Math.PI), half:Math.round(half * 180 / Math.PI), front:ang < half * 0.9, clear}; },
    snap(w){ return new Promise(res => { if (!active || NO3D || !canvas){ res(null); return; } if (SNAP) SNAP.res(null); const me = SNAP = {w:w || 1600, res};
      setTimeout(() => { if (SNAP === me){ SNAP = null; res(null); } }, 2000); }); },
    // for the sound (ui/10e-sound.js): the ear is the camera of the last frame drawn (metres; x east, z south; its direction on the
    // level), and where the sounds are: your boat, the crane and the ice chute of the plant she lies at, its pump, and the fleet near by
    ear(){ return active && performance.now() - earT < 2000 ? {x:lastEye[0], y:lastEye[1], z:lastEye[2], fx:camFwd[0], fz:camFwd[1]} : null; },
    sndSrc(){ const b = S.boat, P = b.port ? PLANTS.find(q => q.id === b.port) : null, B = b.port ? BUNKERS.find(q => q.id === b.port) : null;
      const AN = airNow.length ? airNow.reduce((a, c) => Math.hypot(c.w[0] - bv.x, c.w[1], c.w[2] - bv.z) < Math.hypot(a.w[0] - bv.x, a.w[1], a.w[2] - bv.z) ? c : a) : null;
      return {air:AN ? [AN.w[0], AN.w[1], AN.w[2], AN.kind === 'heli'] : null, boat:[bv.x, (bv.y || 0) + 1, bv.z], crane:P ? [P.crane[0], 9, P.crane[1]] : null, chute:P ? [P.drop[0], 4, P.drop[1]] : null, pump:B ? [B.pump[0], 2, B.pump[1]] : null,
        npc:npcNow.map(n => ({x:n.p.x * 1000, z:n.p.y * 1000, v:n.v || 0, st:n.st, big:n.type === 'coastal' || n.type === 'ferry'})).concat(RB && RB.q ? [{x:RB.q.r.p.x * 1000, z:RB.q.r.p.y * 1000, v:RB.q.r.v * 1.4, st:'sailing', big:true}] : [])}; },
    // down over the deck, so the bleeding tub shows (UI-redesign U4, the first fish): from above and closer, in a short glide; not
    // from the bridge or in the cinema, where the player has chosen the view
    lookDeck(){ if (cam.helm || OWN.on || KINO.on) return false; const V = VESSELS[S.boat.type] || {}, d1 = clamp((V.len || 7) * 1.3 + 3, 9, 40), p1 = 0.62, d0 = cam.dist, p0 = cam.pitch, t0 = performance.now();
      const step = now => { const u = Math.min(1, (now - t0) / 1100), e = u * u * (3 - 2 * u); cam.dist = d0 + (d1 - d0) * e; cam.pitch = p0 + (p1 - p0) * e; if (u < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step); return true; },
    zoom(f){ if (cam.helm) cam.fov = clamp(cam.fov * f, 12, 75); else if (ownSee()) cam.zoom = clamp((cam.zoom || 1) / f, 1, 3); else cam.dist = clamp(cam.dist * f, cam.who != null ? 1.6 : 7, 8000); }, reset(){ if (ownSee() && !cam.helm) ownAhead(); else if (cam.helm){ cam.hy = 0; cam.hp = -0.07; cam.fov = 55; } else { cam.yaw = 0.55; cam.pitch = 0.26; cam.dist = 21; } },
    vesselChanged(){ bv.init = false; bv.st = null; TRAIL.length = 0; },
    showroom, get showing(){ return SHOW ? SHOW.t : null; }, paintView, get painting(){ return !!PAINTV; }, buyShow, buyFix(s){ if (BUYR) BUYR.fix = s == null ? null : +s; }, get buying(){ const q = buyAt(); return q && {s:q.s, n:q.n, p:q.p, f:q.f, drawn:BUYR.drawn, fy:BUYR.fy, len:[...BUYR.nm.toUpperCase()].length, frame:FRAMEN}; }, signUnits(){ const o = {s:[], y:[], p:[]}; for (const U of UNITA) (U.v === 's' ? o.s : U.v === 'y' ? o.y : o.p).push(U.id); return o; },
    signAtUnit(id, dist){ const U = UNITA.find(q => q.id === id); if (!U) return null; const k = U.v === 's' ? 's' : U.v === 'y' ? 'y' : 'mottak', F = signF(unitModel(U.v), k), ry = Math.atan2(-U.u[1], U.u[0]);
      const R = (x, z) => [U.o[0] + Math.cos(ry) * x + Math.sin(ry) * z, U.o[1] - Math.sin(ry) * x + Math.cos(ry) * z], P = R((F.x0 + F.x1) / 2, F.z), Q = R((F.x0 + F.x1) / 2, F.z + 10);
      SIGNV.look = [P[0], (F.y0 + F.y1) / 2, P[1]]; cam.helm = false; cam.yaw = Math.atan2(-(Q[0] - P[0]), Q[1] - P[1]) - bv.head; cam.pitch = 0.12; cam.dist = dist || 16; return {k, F}; }, signAt(side, dist){ if (side == null){ SIGNV.look = null; return null; } const s = (SITES || sitesNow()).find(q => q.k === 'shop' && !q.near); if (!s) return null; const F = signF(siteModel('shop'), 'shop'), ry = Math.atan2(-s.u[1], s.u[0]);
      // a test camera aimed at the banner's middle: side 'front' from the quay, 'back' from behind the shop (the shop is in the way)
      const R = (x, z) => [s.o[0] + Math.cos(ry) * x + Math.sin(ry) * z, s.o[1] - Math.sin(ry) * x + Math.cos(ry) * z], P = R((F.x0 + F.x1) / 2, F.z), Q = R((F.x0 + F.x1) / 2, side === 'back' ? F.z - 10 : F.z + 10);
      SIGNV.look = [P[0], (F.y0 + F.y1) / 2 + (s.lift || 0), P[1]]; cam.helm = false; cam.yaw = Math.atan2(-(Q[0] - P[0]), Q[1] - P[1]) - bv.head; cam.pitch = 0.05; cam.dist = dist || 10; return {P, Q}; }, signLook(off, dist, pitch){ const s = (SITES || sitesNow()).find(q => q.k === 'shop' && !q.near); if (!s) return null; const F = signF(siteModel('shop'), 'shop'), ry = Math.atan2(-s.u[1], s.u[0]), cx = (F.x0 + F.x1) / 2;
      // the banner's middle in the world (the model's x along u, its z out to sea along -n), then the camera on the far side of the boat from it, low and near
      const R = (x, z) => [s.o[0] + Math.cos(ry) * x + Math.sin(ry) * z, s.o[1] - Math.sin(ry) * x + Math.cos(ry) * z], P = R(cx, F.z), yawW = Math.atan2(P[0] - bv.x, -(P[1] - bv.z));
      cam.helm = false; cam.yaw = yawW - bv.head + (off || 0); cam.pitch = pitch != null ? pitch : 0.08; cam.dist = dist || 4; return {d:Math.hypot(P[0] - bv.x, P[1] - bv.z), P}; }, signTake, get signs(){ return {pl:JSON.parse(JSON.stringify(SIGNV.pl, (k, v) => k === 'q' || k === 'pend' ? undefined : v)), seen:SIGNV.seen, tex:Object.keys(SIGNV.tex).length, drawn:SIGNV.drawn || [], flags:SIGNV.flags || 0, flag:{droop:+SFL.droop.toFixed(3), amp:+SFL.amp.toFixed(3), wind:+(env.wind || 0).toFixed(1), z:SFL.m ? Math.max(...SFL.m.pos.filter((v, i) => i % 3 === 2).map(Math.abs)) : 0, tip:SFL.m ? +SFL.m.pos[SFL.m.pos.length - 1].toFixed(4) : 0, ph:+SFL.ph.toFixed(3)}, ensign:{ph:+((FLAGM && FLAGM.ph) || 0).toFixed(3)}, logos:[...LTX.keys()].map(k => k.slice(0, 2)), anchors:{shop:!!((siteModel('shop') || {}).A || {}).sign, s:!!((unitModel('s') || {}).A || {}).sign, y:!!((unitModel('y') || {}).A || {}).sign, a:!!((unitModel('a') || {}).A || {}).sign}}; }, tryView, hoist, get trying(){ return TRYK; }, get hoisting(){ return HOIST ? HOIST.k : null; }, TRY3D,
    // a test camera behind a boat of the fleet (task 4, 03.11.2026): aimed at her, from astern along her heading (off turns it round her)
    npcLook(id, dist, pitch, off){ if (id == null){ SIGNV.look = null; SIGNV.npc = null; return null; } const n = npcNow.find(q => q.id === id); if (!n) return null; SIGNV.npc = {id, off:off || 0};
      SIGNV.look = [n.p.x * 1000, (env.tide || 0) + 3, n.p.y * 1000]; cam.helm = false; cam.yaw = n.hd + (off || 0) - bv.head; cam.pitch = pitch != null ? pitch : 0.2; cam.dist = dist || 120;
      return {x:n.p.x, y:n.p.y, hd:n.hd, st:n.st, trawl:!!n.trawl, seine:n.seine || null, kit:!!n.K}; },
    roadsReady(){ if (NEARM) buildGround(); for (const c of CH.values()) freeChunk(c); CH.clear(); },
    fineReady(){ if (FINEM){ freeMesh(FINEM); FINEM = null; } if (NEARM){ freeMesh(NEARM); NEARM = null; updateNear(); } },
    fishCam(){ cam.helm = false; cam.dist = 7; cam.pitch = 0.22; cam.yaw = -0.85; },
    // the cinema: on or off (the HUD is the page's: body.kino-clean)
    kino(on){ if (on !== undefined){ KINO.on = !!on; KINO.shot = null; } return KINO.on; }, intro:introStart, introOn:() => !!INTRO, get kinoShot(){ return KINO.shot ? KINO.shot.type : null; },
    film(o){ FILM = o || null; return !!FILM; }, look:(dx, dy) => camLook(dx * camTurnSign(null), dy), isHelm:() => cam.helm && !OWN.on, setHelm(on){ const G = GEO(vtype()); OWN.on = false; if (on && !cam.helm) OWN.tH = performance.now(); cam.helm = !!on; cam.zoom = 1; cam.hy = 0; cam.hp = G.hp !== undefined ? G.hp : -0.07; cam.fov = G.fov || 55; },
    // your own eyes (24-cinema.js OWN): on or off, whether they are on, whether you are on deck in them now, and the stations to have on the screen (hooks.onOwnEyes)
    setOwn(on){ OWN.on = !!on; OWN.e = OWN.j = null; cam.helm = false; cam.zoom = 1; cam.dist = Math.min(cam.dist, 21); }, ownMay(v){ OWN.may = !!v; }, isOwn:() => OWN.on, ownSee, ownDeck:() => ownSee() && !!OWN.e, ownAhead, ownWant(L){ OWN.want = L || []; },
    // (Ø3c: a terrain mesh's heights, forest and land cover worked out round the eye as buildTerrain does, timed, with a hash of what
    // came out, so a change in meshRows can be shown to give the same mesh)
    glMB:() => Math.round((GLMEM.b + GLMEM.t) / 1048576),
    initT:() => INITT,   // (O6: ms per stage of the 3D view's start, with t0 and t1 its start and end; ui/11-boot.js boot3dShown)
    _debug:{get bv(){ return bv; }, get own(){ return OWN; }, ownPlace, get flk(){ return FLK; }, wlOf, cloth(shape, ph, w){ const a = new Float32Array(FW * FH * 18); (shape === 'nisse' ? clothNisse : clothInto)(a, ph, w); return Array.from(a); },
      // (O0, tests/modellnaer.py: the own boat's type drawn, and the near boats' types with whether each has her model or the far box)
      get vt(){ return vtype(); }, get npcK(){ return npcNow.map(n => [npcType(n), !!n.K, n.M ? Math.round(Math.hypot(n.M[12], n.M[14])) : null]); },
      // (steg 182, tests/fugletest.py: the camera on a point, P [x, y, z] world metres, from yaw (radians, grid, absolute); null lets go)
      flkLook(P, dist, pitch, yaw){ if (!P){ SIGNV.look = null; return null; } SIGNV.look = P; cam.helm = false; cam.yaw = yaw - bv.head; cam.pitch = pitch; cam.dist = dist; return 1; },
      // the ground drawn round a unit's back and sides (tests/enhetshot.py, 13.11.2026): points on the block's back and sides (where its
      // fine patch has a row of points) and 0.5 to 6 m out from them
      // (the front 6 m left out, where the quay meets the water), on land the map has at 0.5 m and up; low counts those where the
      // ground drawn lies more than 0.3 m under the deck (the trench by the wall where the sea showed)
      unitEdge(id){ const U = UNITS[id]; if (!U) return null; const g = ugeo(U), out = {n:0, low:0, min:Infinity, at:[]};
        const look = (lx, lz) => { const w = unitW(U, lx, lz), h0 = terrRaw(w[0], w[1]); if (!(h0 >= 0.5)) return; const h = unitTerr(w[0], w[1], h0); out.n++;
          out.min = Math.min(out.min, h - UNIT_TOP); if (h < UNIT_TOP - 0.3){ out.low++; if (out.at.length < 6) out.at.push([Math.round(lx), Math.round(lz), +h.toFixed(2)]); } };
        for (const d of [0, 0.5, 1.5, 3, 6]){ for (let lx = -g.E; lx <= g.E; lx += 2) look(lx, -g.B - d); for (let lz = -g.B; lz <= -6; lz += 2){ look(-g.E - d, lz); look(g.E + d, lz); } }
        out.min = +out.min.toFixed(2); return out; },
      meshBench(n, span, ox, oz){ const x0 = lastEye[0] + (ox || 0) - span / 2, z0 = lastEye[2] + (oz || 0) - span / 2, B = meshBegin(x0, z0, span, span, n), t0 = performance.now(); meshRows(B, Infinity); const ms = performance.now() - t0;
      let hsh = 2166136261; for (const a of [B.pos, B.h, B.fo, B.cv, B.ck]){ const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < u.length; i++) hsh = Math.imul(hsh ^ u[i], 16777619) >>> 0; }
      return {ms:Math.round(ms), hash:hsh.toString(16), land:B.ck.reduce((a, v) => a + v, 0)}; },
      nwarm:NWARM, dryOff(bed, sky){ DRYS.off = !!bed; SKYMASK.off = !!sky; }, get dry(){ const o = {n:DRYS.n, off:DRYS.off, mask:SKYMASK.P ? SKYMASK.n : SKYMASK.P, maskOff:SKYMASK.off}; for (const [k, m] of [['TERR', TERR], ['MIDM', MIDM], ['NEARM', NEARM], ['FINEM', FINEM]]) o[k] = m && m.dry ? {thr:m.dry.thr, tri:m.dry.n / 3, all:m.n / 3} : null; return o; }, get tjobs(){ return Object.assign({jobs:[...MJOBS.keys()], g:!!GJOB, sh:!!SHJOB, w:!!WJOB, rcq:RCQ.length, frame:+FRAMEMS.toFixed(1)}, TJN); },get look(){ return {x:lastEye[0], z:lastEye[2], fx:camFwd[0], fz:camFwd[1]}; }, get qm(){ return {cap:QM.cap, last:QM.last, hang:QM.hang.length, beat:QM.beat > 0}; }, qmDown, get npcFoam(){ return {why:NFO.why, prog:!!NFO.prog, last:NFO.last, npc:(typeof npcNow !== 'undefined' ? npcNow : []).map(n => [n.id, n.v, n.st])}; }, hl:HL, sun:SG, sunW:SGW, sunSet:a => sgUpload({key:SG.key, d:null, L:SG.lvl, n:Math.round(Math.sqrt(a.length)), span:SG.span, cx:SG.cx, cz:SG.cz, x0:SG.x0, z0:SG.z0, a}), wets:WETS, scw:SCW, get cones(){ return WCN_; }, get gearU(){ return {ms:UNDER_MS, n:UNDER_N, cache:UNDER.size}; }, matp:MATP, nf:NF, foam:FOAM, fft:FFT, wv:WV, capAtF(x, z, t, U, tf){ if (tf) fftSyncAt(tf); return FOAM.capAt(x, z, t, 1, U); }, get fftShape(){ return !!fftShape(); }, fftTrH:(x, z, only2) => Array.from(fftTrH(x, z, only2)), nfShift,
      // (tests only: the short tile's reads' own offsets folded in the world, as before the kontroll 12.11.2026, so monster sees its jump measure red)
      nfShiftOld(ex, ez){ const O = NF.O2W || (NF.O2W = [0, 0]), L2 = HFFT.tiles[1].L; O[0] += ex; O[1] += ez; O[0] -= L2 * Math.round(O[0] / L2); O[1] -= L2 * Math.round(O[1] / L2); const r = hfftRot(O[0], O[1], HFFT.mix); NF.OA[0] = r[0]; NF.OA[1] = r[1]; NF.OB[0] = r[2]; NF.OB[1] = r[3]; }, rollRun(n, dt){ const out = [], H = (S.t + currentFrac()) / 60; let t = (performance.now() - T0) / 1000; for (let i = 0; i < n; i++){ t += dt; if (i % 3 === 0) fftSyncAt(t + WV.dT); updateBoat(dt, t, currentFrac(), dt); updateWaves(dt, H); nfStep(); const rx = Math.cos(bv.head), rz = Math.sin(bv.head); out.push([bv.roll, bv.pitch, bv.y, (seaH(bv.x + rx, bv.z + rz, t) - seaH(bv.x - rx, bv.z - rz, t)) / 2]); } return out; }, seaHW(x, z, tw){ const tl = tw - (worldNow() - performance.now() + T0) / 1000; fftSyncAt(tl + WV.dT); return seaH(x, z, tl); }, cld:CLD, cfx:CFX, get fln(){ return FLN.n; }, get flt(){ return [...FLT].map(([k, F]) => ({k, docks:F.docks.length, mods:F.docks.reduce((a, D) => a + D.mods.length, 0), kinds:F.docks.reduce((a, D) => { for (const q of D.mods) a[q.M] = (a[q.M] || 0) + 1; return a; }, {}), tris:F.mesh ? Math.round(F.mesh.n / 3) : 0})); }, get gln(){ return Object.assign({diag:glDiag()}, GLN); }, get kitStat(){ return KST; }, hatchK:() => hatchOpenK(), almFix(e){ ALM.fix = e == null ? null : +e; return ALM.fix; }, almReset(){ ALM.key = null; ALM.M = null; ALM.drops.length = 0; }, landFix(j, u){ LANDFIX.j = j == null ? null : j; LANDFIX.u = u || 0; return LANDFIX.j; }, get shipCr(){ return {tip:SHIPCR.tip && SHIPCR.tip.map(v => +v.toFixed(2)), pose:SHIPCR.pose, fresh:FRAMEN - SHIPCR.f <= 2, parts:!!shipCraneOf('autoliner')}; }, get almDbg(){ const r = v => v && v.map(x => +x.toFixed(2)); return {C:r(ALM.C), A:ALM.M && r(ALM.M.A), u:ALM.M && [ALM.M.ux, ALM.M.uz].map(x => +x.toFixed(3)), eye:r(lastEye), bv:[bv.x, bv.y, bv.z].map(x => +x.toFixed(1)), dr:ALM.drops.map(d => ({id:d.m.id, W:r(d.W), age:+((ALM.fix != null ? ALM.fix : (performance.now() - T0) / 1000 - d.t0)).toFixed(2), t0:+d.t0.toFixed(1)})), fly:KST.aFly, havV:!!(GB && GB.havV)}; }, get alm(){ return {on:!!ALM.key, out:ALM.out.size, drops:ALM.drops.length, gone:ALM.drops.map(d => [d.m.id, d.t0 + (d.m.dl || 0)]), sC:+ALM.sC.toFixed(1), marks:ALM.M ? ALM.M.list.length : 0, L:ALM.M ? Math.round(ALM.M.L) : 0, haul:!!ALM.haul, slides:ASLIDE.length}; }, get landHatch(){ const P = PLANTS.find(q => q.scene); return P && P.scene && P.scene.hatch ? P.scene.hatch.map(q => q.task) : null; }, tankPlace(t){ if (!GB) buildGear(); const G = GEO(t), d = G.deck || {y:G.gw, z:2}, sx = G.beam / 2; return potDeck(G, G.hauler || [sx * 0.92, d.y + 1, d.z - 1.3], sx, d, ((GB.px || {}).pot || {}).half || 0.7, t).tank; }, get dk(){ const now = performance.now() / 1000; return {ev:DKEV.map(e => ({kind:e.kind, who:e.who, for:e.for || null, age:+(now - e.t0).toFixed(2), chained:!!e.chained})), deck:DKDECK.length, waits:dkWaits(), ft:+(now - DKF.t).toFixed(1), lay:Object.keys(DKLAY).length, n:Object.assign({}, DKN), fv:Object.assign(FISKVEI.where(DKFV, now), {n:Object.assign({}, DKFV.n), g:Object.fromEntries(Object.entries(DKFV.gut).map(([k, v]) => [k, +(now - v.t0).toFixed(2)]))})}; }, kitPart:(f, nm) => !!kit(f, nm), kitX, get anchl(){ return ANCHAL; }, get anc3(){ return {mode:ANC3.mode, Lg:+ANC3.Lg.toFixed(2), links:ANC3.links, splash:ANC3.splash}; }, jigRail:t => jigRail(t, GEO(t)), get jsms(){ return JSMS; }, get gl2(){ return GL2; }, QU, progs(){ const L = {lit:[LIT_VS, LIT_FS], terreng0:[TER_VS, terFS(0)], terreng1:[TER_VS, terFS(1)], terreng2:[TER_VS, terFS(2)], modell:[LITN_VS, LITN_FS], modellbein:[LITN_SKIN_VS(figNB()), LITN_FS], modellbein37:[LITN_SKIN_VS(37), LITN_FS], tekstur:[TEX_VS, TEX_FS], kjolvann:[WK_VS, WK_FS],
      sjo:[SEA_VS, SEAF(SEA_FS)], sjoNosst:['#define NOSST\n' + SEA_VS, SEAF(SEA_FS)], sjoFar:['#define NOSST\n' + SEA_VS, SEAF('#define FAR\n' + SEA_FS)], sjoLite:['#define NOSST\n' + SEA_VS_LITE, SEAF('#define FAR\n' + SEA_FS)], enkelSjo:[BASIC_VS, BASIC_FS],
      himmel:[SKY_VS, SKY_FS], punkter:[PT_VS, PT_FS], skumkart:[FOAM_VS, FOAM_FS], draaper:[LITN_VS, DROP_FS], vann:[WATER_VS, WATER_FS], traer:[TREE_VS, TREE_FS], vind:[VD_VS, VD_FS], vindl:[VD_LVS, VD_LFS], naer:[NEAR_VS, NEAR_FS], lyskjegle:[WC_VS, WC_FS]}, out = {};
      for (const k in L){ try { const P = program(L[k][0], L[k][1], ['a0'], k); gl.deleteProgram(P.p); out[k] = 'ok'; } catch (e){ out[k] = String(e.message || e).slice(0, 200); } } return out; }, get ownLod(){ return {tier:OWNL.tier, px:Math.round(OWNL.px)}; }, pvmHull, lift:LIFT, bv, pota:POTA, get fps(){ return FPS.v; }, get cam(){ return cam; }, trawl(mode, at, hold){ TRAWL.mode = mode || null; TRAWL.t0 = performance.now() / 1000 - (at || 0); TRAWL.hold = hold ? at || 0 : null; return mode; }, seine(mode, at, hold){ SEINE.mode = mode || null; SEINE.t0 = performance.now() / 1000 - (at || 0); SEINE.hold = hold ? at || 0 : null; return mode; }, get seineNow(){ return seineState(performance.now() / 1000); }, get trawlNow(){ const st = trawlState(performance.now() / 1000); return TRAWL.mode ? Object.assign({mode:TRAWL.mode}, st) : null; }, get trk(){ const D = dynTrackView(); if (D) return D; return TRK && {s:TRK.s, v:TRK.v, vc:TRK.vc, end:TRK.end, sIn:TRK.sIn, back:TRK.back, turnL:TRK.turnL, done:TRK.done, stops:TRK.stops.map(q => q.s), P:TRK.P}; }, get peers(){ return npcNow.filter(n => n.player).map(n => ({id:n.id, vtype:n.vtype, t:n.K ? n.K.t : null, glass:!!(n.K && n.K.glass)})); }, get npcBufs(){ return Object.assign({all:Object.keys(NKB).length, models:NKBP.n, mb:+(NKBP.bytes / 1048576).toFixed(2)}, NKBP); }, get peerFlags(){ return {drawn:PFLAG.drawn, near:PFLAG.near, out:PFLAG.out, at:PFLAG.at.slice(), codes:PFLAG.codes.slice(), made:PFLAG.made, tex:PFT.size, cloth:PFC.size}; },
      // the names drawn (TP2: set [] and the next frames add what they letter), and the name textures alive and the first lettering's milliseconds
      get names(){ return NAMESEEN; }, set names(v){ NAMESEEN = v; }, get nameTex(){ return {n:NTX.size, ms:Object.assign({}, NAMEMS)}; }, get ships(){ return npcNow.filter(n => SHIPTY[n.type] || LEISM[n.type] || (n.coast && npcGearT(n))).map(n => ({id:n.id, type:n.type, ex:n.ex || 0, gear:n.coast ? npcGear(n) : null, L:n.L, B:n.B, v:n.v, p:{x:n.p.x, y:n.p.y}, t:n.K ? n.K.t : null, lod:n.K ? n.K.lod : null, tris:n.K ? Math.round(n.K.hull.n / 3) : 0, d:Math.round(Math.hypot(n.p.x * 1000 - lastEye[0], n.p.y * 1000 - lastEye[2]) / ZF())})); }, get winLit(){ return ANCHAL.winLit || 0; }, get wild(){ return WILD.ev.map(e => e.type); }, get air(){ return airNow.map(a => ({kind:a.kind, w:a.w.map(Math.round)})); }, get airM(){ return !!(AIRM && AIRM.plane); }, get curFov(){ return curFov; }, cam, moundTop, bridgeInto, markInto, get statTris(){ return STAT ? STAT.n / 3 : 0; }, get vec(){ return {tiles:[...VEC.tiles.values()].map(t => ({k:t.k, bld:t.bld ? t.bld.n : 0, roads:t.roads.length, bridges:t.bridges.length, piers:t.piers.length, molos:t.molos.length, quays:t.quays.length, ms:Math.round(t.ms)})), statics:[...TST].map(([k, s]) => ({k, tris:s.tris, ms:Math.round(s.ms)})), chunks:CH.size}; }, moundInto, MB, haulModel, get haulA(){ return HAULA; }, gopHands:() => typeof workAssign === 'function' ? workAssign().filter(p => p.st === 'haling').length : 0, kinoNext(type){ KINO.shot = null; KINO.want = type || null; }, kinoTypes:KTYPES, get kinoLog(){ return KINO.log; }, get kinoLand(){ return KINO.land; }, get kino(){ const k = KINO.shot, e = KINO.eye, g = KINO.tgt; if (!k || !e) return null; const t = (performance.now() - T0) / 1000; return {type:k.type, n:KINO.n, fov:KINO.fov, up:e[1] - Math.max(terrH(e[0], e[2]), seaH(e[0], e[2], t)), free:camFree(g, e), d:Math.hypot(e[0] - bv.x, e[2] - bv.z)}; }, get PLA(){ return PLA; }, get PCA(){ return PCA; }, set noPL(v){ NOPL = !!v; }, get beams(){ return BMN; }, thingClip(tol){ return thingClip(tol); }, thingBox(){ return thingBox(); }, studio(on){ STUDIO = on === 2 ? 2 : !!on;   /* (2: the boat and her deck stay in the white room, for the clips: whether a hand is on the table or the rail must be seen, steg 125e) */ studioSkip(); studioHud(); }, camOn(who, dist, pitch, face, solo){ cam.who = who == null ? null : who; cam.solo = !!solo; if (who == null){ cam.at = null; cam.face = null; cam.whoId = null; return; } cam.helm = false; cam.dist = dist || 2.8; cam.pitch = pitch == null ? 0.12 : pitch; cam.face = face == null ? null : face; }, figStat(reset){ const o = Object.assign({nb:FIGNB, prog:!!PRGS, maxV:gl ? gl.getParameter(gl.MAX_VERTEX_UNIFORM_VECTORS) : 0}, FIGST); if (reset){ FIGST.figs = FIGST.calls = FIGST.tris = FIGST.bent = 0; FIGST.ms = 0; } return o; }, glErr(){ return gl ? gl.getError() : -1; }, mastTop:t => mastTop(geoOf(t)), QUAL, qualTick, AQ, get pxs(){ return PXS; }, get omid(){ return OMID; }, lampArc, TERRW, get TERR(){ return TERR; }, get MIDM(){ return MIDM; }, RO, SSL, WV, WK, ssAt, seaH, waves:(dt, H) => updateWaves(dt, H), get sstVS(){ return SST_VS; }, get seaLvl(){ return seaLvl; }, get seaWait(){ return SEAWAIT; }, get seaBasic(){ return !!(PS && PS.basic); }, get seaOne(){ return PSF === PS; }, get seaLite(){ return !!(PS && PS.lite); }, get seaMid(){ return !!(PS && PS.mid); }, set seaDbg(v){ SEADBG = v; }, get drift(){ let c = 0; for (let i = 0; i < SDN; i++) if (SD.age[i] < SD.life[i]) c++; return c; }, get eye(){ return lastEye; }, camInside, camFree, get camPull(){ return camPull; }, get camLift(){ return camLift; }, get SK(){ return SK; }, vhfPaint:cv => paintVhfOn(cv), get MO(){ return MO; }, PLANTS, BUNKERS, nearestPlant, fkRun, legAt, terrH, terrRaw, unitModel, get UPATCH(){ return UPATCH; }, sitesNow, siteModel, onSite, deckSlots, stepBoat:(dt, t, f, rdt) => updateBoat(dt, t, f, rdt), TRAIL, get wk(){ return wk; }, cam, bv, env, WILD, CH, lightsSeen(t){ const e = [bv.x, bv.y, bv.z]; let inR = 0, on = 0, sec = 0; lightsHere(e, 50).forEach(L => { const x = L[0] * 1000, z = L[1] * 1000, d = Math.hypot(x - e[0], z - e[2]); if (d > L[3] * 1852 * 1.3 + 500) return; inR++; if (!lightOn(L, t)) return; on++; const brg = ((Math.atan2(x - e[0], -(z - e[2])) * 180 / Math.PI) + 360) % 360; if (L[5].find(q => q[0] <= q[1] ? brg >= q[0] && brg <= q[1] : brg >= q[0] || brg <= q[1])) sec++; }); return {inR, on, sec}; }, treeTest(key){ const m = MB(); addTrees(m, key, BLD.cells.get(key) || [], false); return m.p.length; }, spawnWild(type, ahead){ const a = ahead !== undefined ? bv.head + cam.yaw + ahead : Math.random() * 6.28, dm = type === 'porpoise' ? 50 : 200; WILD.ev.push({type, t0:(performance.now() - T0) / 1000, x:bv.x + Math.sin(a) * dm, z:bv.z - Math.cos(a) * dm, hd:a + 1.6, n:type === 'humpback' ? 1 : 3, blown:{}}); }, get BLD(){ return BLD; }, CH, get NEARM(){ return NEARM; }, get landMask(){ return LMON ? lcv : null; }, get maskMs(){ return LMMS; }, get dtmWin(){ const J = DTMW.job; return {on:dtmOn(), tex:!!DTMW.tex, r:DTMW.r ? [DTMW.r[0], DTMW.r[1]] : null, cx:DTMW.cx, cz:DTMW.cz, builds:DTMW.builds, last:DTMW.last, maxSlice:Math.round(DTMW.maxSlice * 100) / 100, job:J ? {slices:J.slices, ms:Math.round(J.ms)} : null, miss:DTMW.miss.length, fade:DTMW.oldR ? Math.min(1, (performance.now() - DTMW.fadeT0) / DTMFADE) : 1, mb:DTMW.tex ? Math.round(DTMN * DTMN * 4 * 4 / 3 / 1e4) / 100 : 0, cpu:DTMW.lv ? Math.round((DTMW.lv.reduce((a, b) => a + b.length, 0) + (DTMW.dv ? DTMW.dv.byteLength : 0)) / 1e4) / 100 : 0}; }, dtmMaxReset(){ DTMW.maxSlice = 0; }, set dtmHide(v){ DTMW.hide = !!v; }, dtmRebuild(){ DTMW.force = true; DTMW.t = -1e9; }, get coast3(){ return COAST3; }, meshH(x, z){ const M = FINEM && x > FINEM.x0 + 8 && x < FINEM.x0 + FINEM.sx - 8 && z > FINEM.z0 + 8 && z < FINEM.z0 + FINEM.sz - 8 ? FINEM : NEARM; return M ? nearSurf(M, x, z) : NaN; }, seaU(){ if (!PS) return null; gl.useProgram(PS.p); const g = n => PS.u[n] == null ? 'none' : gl.getUniform(PS.p, PS.u[n]); return {ls:g('uLSOn'), land:g('uLandS'), rect:g('uLRect') && Array.from(g('uLRect')), hOn:g('uHOn'), sOn:g('uSOn'), lmon:LMON, gr:!!GRECT, lt:!!LMTEX}; },  get FINEM(){ return FINEM; }, get water(){ return WATER; }, get trees(){ return {n:TREE.n, ext:!!TREE.ext, M:!!TREE.M, P:!!TREE.P, chunks:[...CH.values()].filter(c => c.tr).length}; }, rocks:rocksInfo, rockShape, rocksOff(v){ ROCKS.off = !!v; }, get shore(){ const V = [...SHORE.values()].filter(S => S && S.mesh); return {tiles:SHORE.size, meshes:V.length, cliffs:V.reduce((a, S) => a + (S.cliffs || 0), 0), faces:V.reduce((a, S) => a + (S.faces || 0), 0)}; }, get marina(){ return {near:MAR.near.length, n:MAR.n}; }, get near(){ return {n:NEAR.n, ms:Math.round(NEAR.ms), sq:NEAR.sq.size, M:!!NEAR.M, P:!!NEAR.P}; }, get life(){ return {M:!!LIFE.M, eag:LIFE.nEag, cor:LIFE.nCor, eid:LIFE.nEid, shp:LIFE.nShp, car:LIFE.nCar, lamp:LIFE.nLamp, smoke:LIFE.nSmoke, cliff:LIFE.nCliff, roads:LIFE.cars.length, lamps:LIFE.lamps.length / 3, smk:[...CH.values()].reduce((a, c) => a + (c.smk ? c.smk.length / 3 : 0), 0), whales:!!(WILDM && WILDM.g9)}; }, get glFirst(){ return GLFIRST; }, get gfx(){ return GFX; }, gfxJudge, gfxPix, get wet(){ return {wet:env.wet, snowC:env.snowC, drops:!!PDROP}; }, get vind(){ return {M:!!VD.M, P:!!VD.P, nT:VD.nT, nP:VD.nP, nH:VD.nH, nW:VD.nW, ang:VD.ang, wetT:VD.wetT, wetM:VD.wetM}; }, get seaNP(){ return NP; }, get dpr(){ return canvas ? canvas.width / Math.max(1, canvas.getBoundingClientRect().width) : 0; }}
  };
})();
