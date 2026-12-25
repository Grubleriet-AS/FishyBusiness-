// ---------- the radar picture on the chart plotter (steg 181; the radar itself: core/12r-radar.js, docs/planer/radar.md) ----------
// A canvas over the heat map and under the vector chart (svg#map), so names, the route and the boat stay crisp on top. The picture
// is built as a real one is: the sweep goes round at RADAR.rpm, and each bearing it passes is looked at anew: the face of the coast
// echoes (radarSpoke) and what lies behind it is in its shadow, and the vessels it sees (radarTargets) are painted where they are as
// the sweep passes them, with a fading trail of their last echoes. The beam smears an echo across its width, so the dome (3.9°) draws
// wider and softer than the open array (1.9°). A target with a risk of collision gets the ARPA's red ring, its course vector for six
// game minutes and its CPA. Only while the 2D plotter is shown, the radar is on («Radar På/Av» under Innstillinger, S.settings.radar;
// on by default) and the boat is out of port: otherwise nothing runs, not even a timer beyond the one-second check. At most 20 frames a
// second, the land looked at a few bearings a frame, and drawn as one picture (an offscreen canvas in the chart's scale).
const radCv = document.createElement('canvas'); radCv.id = 'radcv'; svg.parentNode.insertBefore(radCv, svg);
const RADV = {
  run:false, t:0, last:0, ang:0, kind:null,
  sp:[],                  // per bearing: {e (the land's echo per step), sh (the shadow, km), p (where she was), k (the scale, km)}
  shown:new Uint8Array(0),// the bearings drawn in the picture since its last rebuild
  off:document.createElement('canvas'), oc:null, opx:0, ok:'', // the land picture, its centre (km), pixels a km, and what it was built for
  fl:new Map(), F:[], fT:0, // the seabird flocks the radar sees (steg 182): id -> {dots, t (painted), f}
  bo:new Map(), B:[], bT:0, // the pole buoys of the company's gear (steg 183): id:end -> {p, t (painted), q}
  tg:new Map(),           // the vessels: id -> {trail [{x, y, t}], t (the last plot), a (the last bearing it was painted at)}
  T:[], tT:0,             // the targets of the last plot, and when (performance.now)
  ms:0, n:0,              // the time the last frame took (ms), frames since the page opened (tests/radartest.py reads them)
  // (steg 184) the precipitation: the field (radarWxField, rebuilt every few seconds or when the clock or the boat has moved), what the
  // picture shows of it per cell (painted when the sweep passes, so a shower moves on the screen as the sweep finds it), and the small
  // canvas it is drawn from, stretched over the scale with smoothing
  wx:{F:null, tR:0, disp:new Float32Array(0), cv:document.createElement('canvas'), id:null},
  // (the land drawn opaque in its own picture and laid over the chart at LANDA, so the rounded strokes that merge the bearings do not
  // add up where they overlap; a deep orange that stands apart from the chart's tan land, Gemini's review 01.12.2026). The seabirds magenta
  // (Discord 10.12.2026: their amber was lost in the orange land, and they are what the radar gives the jig; not green, the sounder's fish)
  COL:{rain:[255, 200, 70], rainDay:[195, 125, 15], land:'#ff7a00', echo:'rgba(255,150,0,0.95)', bird:'#e05cff', ring:'rgba(220,100,0,0.62)', buoyEdge:'rgba(150,60,0,0.9)', sweep:'rgba(240,120,0,0.85)', danger:'#e0322b'}, LANDA:0.62,
};
// (steg 183) and the pole buoys at the ends of the gear in the sea, the company's own, with their radar reflectors: small point echoes
// where they stand, also a set adrift where it has drifted (the core finds it, radarGearScan in 12r-radar.js)
// the radar the picture is for now, or null (the boat's radar, on, out of port, the 2D plotter shown)
function radarShown(){
  const k = radarKind(); if (!k) return null;
  if (S.settings && S.settings.radar === false) return null;
  if (!document.body.classList.contains('vplot') || (typeof G3 !== 'undefined' && G3.isActive()) || document.hidden) return null;
  if (!S.boat || S.boat.status === 'port') return null;
  return k;
}
// land or water for the picture: the coast with detail where its pack is in, else the national core's 200 m (never asks for a pack:
// the radar must not load the coast for 15 km round the boat)
const radarLand = radarLandCore;
// one bearing of the picture: looked at anew (radarSpoke) where the boat is now
function radarLook(i, p, k){
  const n = RADAR.spokes, rk = radarRangeKm(k), a = (i + 0.5) / n * 2 * Math.PI;
  const s = radarSpoke(p, a, rk, radarLand); RADV.sp[i] = {e:s.e, sh:s.sh, p:{x:p.x, y:p.y}, k:rk};
}
// where the land's shadow begins on bearing b (radians, grid): the nearest of the bearings under the beam
function radarShadow(b){
  const n = RADAR.spokes, i = Math.floor(((b / (2 * Math.PI)) % 1 + 1) % 1 * n), s = RADV.sp[i];
  return s ? s.sh : Infinity;
}
// the beam's half width in bearings: the dome smears an echo over more of them than the open array
function radarHalf(k){ return Math.max(1, Math.round(RADAR.kinds[k].beam / 2 / (360 / RADAR.spokes))); }
// draw bearing i into a land picture T ({cv, oc, opx}; the one shown by default): its own step under the beam's smear (an echo in any
// bearing within half the beam), from where the boat was when it was looked at
function radarDrawSpoke(i, k, T){
  T = T || {cv:RADV.off, oc:RADV.oc, opx:RADV.opx};
  const g = T.cv.getContext('2d'), n = RADAR.spokes, w = radarHalf(k), s = RADV.sp[i]; if (!s) return;
  const da = 2 * Math.PI / n, a0 = i * da - Math.PI / 2, a1 = a0 + da, px = T.opx, C = T.cv.width / 2;
  const cx = C + (s.p.x - T.oc.x) * px, cy = C + (s.p.y - T.oc.y) * px, step = s.k / RADAR.bins * px;
  // clear the bearing's wedge (what it showed a turn ago), then the echoes in it
  g.save(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, RADAR.bins * step + 2, a0 - 0.002, a1 + 0.002); g.closePath(); g.fill(); g.restore();
  const e = new Uint8Array(RADAR.bins);
  for (let j = -w; j <= w; j++){ const q = RADV.sp[(i + j + n) % n]; if (!q || Math.abs(q.k - s.k) > 1e-6) continue; for (let b = 0; b < RADAR.bins; b++) if (q.e[b]) e[b] = 1; }
  g.fillStyle = RADV.COL.land; g.strokeStyle = RADV.COL.land; g.beginPath(); let any = false;
  for (let b = 0; b < RADAR.bins; b++){
    if (!e[b]) continue; let b1 = b; while (b1 + 1 < RADAR.bins && e[b1 + 1]) b1++;
    const r0 = b * step, r1 = (b1 + 1) * step; g.moveTo(cx + Math.cos(a0) * r1, cy + Math.sin(a0) * r1); g.arc(cx, cy, r1, a0, a1); g.arc(cx, cy, r0, a1, a0, true); g.closePath(); any = true; b = b1;
  }
  // (filled, and stroked with round joins half a step wide, so the steps of the bearings and the bins merge into a rounded echo instead of
  // a staircase: Gemini's review 01.12.2026 read the hard steps as a rendering fault)
  if (any){ g.fill(); g.lineJoin = 'round'; g.lineWidth = Math.max(1.5, step * 0.7); g.stroke(); }
  if (T.cv === RADV.off) RADV.shown[i] = 1;
}
// (re)build the land picture: centred on the boat, in the chart's scale (at most 1 600 px across, else scaled down and stretched). The
// first one at once; after that a new one is drawn in a second canvas RADAR_RB bearings a frame while the old one is shown scaled, and
// they swap when it is done (all 360 at once took 34 ms in one frame during a pinch, the kontroll of steg 181)
const RADAR_RB = 60;
function radarRebuild(p, k, pxk){
  const rk = radarRangeKm(k), S0 = Math.max(64, Math.min(1600, Math.ceil(2 * rk * pxk)));
  RADV.rb = (RADV.rb || 0) + 1;   // (rebuilds since the page opened, tests/radartest.py)
  const T = {cv:RADV.spare || document.createElement('canvas'), oc:{x:p.x, y:p.y}, opx:S0 / (2 * rk), ok:k + ':' + pxk.toFixed(4), rk, i:0};
  RADV.spare = null; T.cv.width = S0; T.cv.height = S0;   // (setting the size clears it)
  RADV.nx = T;
  if (!RADV.oc){ radarRebuildStep(k, RADAR.spokes); }
}
// draw up to m more bearings into the picture being built, and swap it in when all are drawn
function radarRebuildStep(k, m){
  const T = RADV.nx; if (!T) return;
  for (let c = 0; c < m && T.i < RADAR.spokes; c++, T.i++) if (RADV.sp[T.i] && Math.abs(RADV.sp[T.i].k - T.rk) < 1e-6) radarDrawSpoke(T.i, k, T);
  if (T.i < RADAR.spokes) return;
  RADV.spare = RADV.off; RADV.off = T.cv; RADV.oc = T.oc; RADV.opx = T.opx; RADV.ok = T.ok; RADV.nx = null;
  RADV.shown = new Uint8Array(RADAR.spokes).fill(1);
}
// (steg 184) the precipitation field for the picture: rebuilt where the boat is now when it is three seconds old, the world clock has
// moved two game minutes, the boat a cell, or the radar changed; what the picture showed is carried over cell by cell
function radarWxNeed(p, k, now){
  const W = RADV.wx, F = W.F, H = (S.t + liveFrac()) / 60, rk = radarRangeKm(k), gs = gridScale(p);
  if (F && F.k === k && now - W.tR < 3000 && Math.abs(H - F.H) < 2 / 60 && Math.hypot(p.x - F.p.x, p.y - F.p.y) / gs < F.cell) return F;
  // (each window of the showers keeps the wind it began with where it was first asked for, so the pattern does not jump when the boat
  // crosses into another stretch of weather: the kontroll's review of steg 184)
  const hw = RADAR.wx.win / 2, wc = W.wc || (W.wc = new Map());
  const wf = h => { const own = () => ({w:windAt(h, p), dir:windDir(h, p) - gridGamma(p)}); if (Math.abs(h / hw - Math.round(h / hw)) > 1e-6) return own();
    const key = Math.round(h / hw); let v = wc.get(key); if (!v){ v = own(); wc.set(key, v); if (wc.size > 8) wc.delete(wc.keys().next().value); } return v; };
  let N = null; try { N = radarWxField(p, H, rk, gs, {wf}); } catch (e){ N = null; }
  if (!N){ W.F = null; return null; }
  N.k = k; N.H = H; N.p = {x:p.x, y:p.y};
  const G = N.G, d = new Float32Array(G * G);
  if (F && F.k === k && F.G === G && Math.abs(H - F.H) < 5 / 60){ const c = F.cell * F.gs, ox = Math.round((N.x0 - F.x0) / c), oy = Math.round((N.y0 - F.y0) / c);
    // (what has come outside the scale's ring round the boat's new place is dropped: the sweep never paints there, so it would stand)
    const h = G / 2 - 0.5;
    for (let j = 0; j < G; j++){ const j0 = j + oy; if (j0 < 0 || j0 >= G) continue; for (let i = 0; i < G; i++){ const i0 = i + ox;
      if (i0 >= 0 && i0 < G && Math.hypot(i - h, j - h) <= G / 2) d[j * G + i] = W.disp[j0 * G + i0]; } } }
  W.F = N; W.tR = now; W.disp = d;
  if (W.cv.width !== G){ W.cv.width = G; W.cv.height = G; W.id = null; }
  return N;
}
// (steg 184) bearing i of the precipitation, looked at as the sweep passes: out along it a half cell at a time, each cell's echo as the
// radar sees it there: weaker the further off (rain fills the beam: the echo falls as the square of the range, radarRainKm), less what
// the rain on the way has taken (ITU-R P.838), nothing beyond the land's face (its shadow, as the other echoes), and a little grain
function radarWxSpoke(i, p, k){
  const W = RADV.wx, F = W.F; if (!F) return;
  const G = F.G, gs = F.gs, rk = radarRangeKm(k), a = (i + 0.5) / RADAR.spokes * 2 * Math.PI, dx = Math.sin(a), dy = -Math.cos(a);
  const sp = RADV.sp[i]; if (!sp) return;   // (not looked at yet, after a change of radar: its land's shadow is not known)
  const sh = sp.sh, h = F.cell / 2, X = RADAR.wx, rr = RADAR.kinds[k].rain * NM, c = F.cell * gs;
  let dB = 0;
  for (let r = h / 2; r < rk; r += h){
    const qx = p.x + dx * r * gs, qy = p.y + dy * r * gs, ci = Math.floor((qx - F.x0) / c), cj = Math.floor((qy - F.y0) / c);
    if (ci < 0 || cj < 0 || ci >= G || cj >= G) continue;
    const e = F.v[cj * G + ci]; let al = 0;
    if (e > 0 && r <= sh){ const s = e * Math.pow(10, -dB / 10) * (rr / Math.max(0.2, r)) ** 2 / 0.5;
      al = (0.35 + 0.65 * e) * sstep(0.6, 1.4, s) * (0.75 + 0.25 * h2(cj * G + ci, W.turn | 0)); }   // (the grain once a turn per cell: the cells near the boat lie under many bearings)
    if (e > 0) dB += 2 * X.at[0] * Math.pow(X.R * e * e, X.at[1]) * h;
    W.disp[cj * G + ci] = al;
  }
}
// (steg 184) the precipitation's colour and its opacity at the strongest: a pale amber on the dark charts (the night and the fishing
// chart), a deeper ochre on the day chart, where the pale amber was lost against the chart's tan land and the white sea in sunlight
// (Gemini's review 15.12.2026: contrast 2 of 5 on the day chart, 4 of 5 at night)
function radarRainCol(){ const day = svg.parentNode.dataset.cbg !== 'dark'; return {c:day ? RADV.COL.rainDay : RADV.COL.rain, a:day ? 0.55 : 0.7}; }
// (steg 184) the precipitation's small picture: a cell of colour per cell of the field, its opacity what the picture shows there
function radarWxPaint(){
  const W = RADV.wx, F = W.F; if (!F) return 0;
  const G = F.G, g = W.cv.getContext('2d'); if (!W.id) W.id = g.createImageData(G, G);
  const D = W.id.data, RC = radarRainCol(), C = RC.c, A = 255 * RC.a; let n = 0;
  for (let q = 0; q < G * G; q++){ const a = W.disp[q], o = q * 4; D[o] = C[0]; D[o + 1] = C[1]; D[o + 2] = C[2]; D[o + 3] = Math.round(A * a); if (a > 0.05) n++; }
  g.putImageData(W.id, 0, 0); return n;
}
function radarClear(){ const g = radCv.getContext('2d'); if (radCv.width) g.clearRect(0, 0, radCv.width, radCv.height); radCv.dataset.on = ''; }
// one frame: the sweep on from where it was, the bearings it passed looked at and drawn, the vessels it passed painted, and the whole
// drawn over the chart
function radarFrame(now){
  RADV.t = 0;
  const k = radarShown(); if (!k){ RADV.run = false; RADV.kind = null; radarClear(); return; }
  const t0 = performance.now();
  if (k !== RADV.kind){ RADV.kind = k; RADV.sp = []; RADV.ok = ''; RADV.oc = null; RADV.nx = null; RADV.tg.clear(); RADV.fl.clear(); RADV.fT = 0; RADV.bo.clear(); RADV.bT = 0; RADV.wx.F = null; RADV.last = now; }
  const r = svg.getBoundingClientRect(), mr = svg.parentNode.getBoundingClientRect();
  if (r.width && r.height){
    radCv.style.left = (r.left - mr.left) + 'px'; radCv.style.top = (r.top - mr.top) + 'px'; radCv.style.width = r.width + 'px'; radCv.style.height = r.height + 'px';
    const dpr = Math.min(2, window.devicePixelRatio || 1), W = Math.max(2, Math.round(r.width * dpr)), H = Math.max(2, Math.round(r.height * dpr));
    if (radCv.width !== W) radCv.width = W; if (radCv.height !== H) radCv.height = H;
    const hh = MAP_H / view.z, ww = hh * (r.width / r.height), x0 = view.cx - ww / 2, y0 = view.cy - hh / 2, kp = W / ww;   // device pixels a km
    const pose = livePose(), p = pose.p, rk = radarRangeKm(k), n = RADAR.spokes;
    // the sweep: RADAR.rpm turns a real minute; the bearings it passed since the last frame (all of them after a long pause)
    const dt = Math.min(2000, Math.max(0, now - (RADV.last || now))); RADV.last = now;
    const a0 = RADV.ang, a1 = a0 + dt / 60000 * RADAR.rpm * 2 * Math.PI; RADV.ang = a1 % (2 * Math.PI); RADV.wx.turn = (RADV.wx.turn || 0) + Math.floor(a1 / (2 * Math.PI));
    const i0 = Math.floor(a0 / (2 * Math.PI) * n), i1 = Math.floor(a1 / (2 * Math.PI) * n), w = radarHalf(k);
    // the land picture: rebuilt when the scale changed, or the boat is a fiftieth of the range from its centre
    // (while a pinch changes the scale the old picture is drawn scaled, and rebuilt only when it is a quarter off or the scale has stood
    // still for 300 ms: a rebuild redraws all 360 bearings, the kontroll of steg 181)
    if (kp !== RADV.kpL){ RADV.kpL = kp; RADV.kpT = now; }
    const off = !RADV.oc || !RADV.ok.startsWith(k + ':') ? Infinity : Math.abs(Math.log(kp / Math.max(1e-9, +RADV.ok.split(':')[1])));
    if (!RADV.nx && (off > 0.25 || (off > 1e-4 && now - RADV.kpT > 300) || !RADV.oc || Math.hypot(p.x - RADV.oc.x, p.y - RADV.oc.y) > rk / 50)) radarRebuild(p, k, kp);
    radarRebuildStep(k, RADAR_RB);
    // look half a beam ahead of the sweep, so the smear has its neighbours, and draw the bearings it passed
    // (into the picture being built too, if it is past that bearing already)
    const WF = radarWxNeed(p, k, now);
    for (let j = i0 + 1; j <= i1; j++){ const q = ((j % n) + n) % n; radarLook((j + w + n * 4) % n, p, k); radarDrawSpoke(q, k); if (RADV.nx && q < RADV.nx.i) radarDrawSpoke(q, k, RADV.nx); radarWxSpoke(q, p, k); }
    const nW = radarWxPaint();
    // the vessels: the plot a few times a second, each painted when the sweep passes its bearing
    if (now - RADV.tT > 250){ RADV.tT = now; const A = sjvOwn(), gs = gridScale(A.p);
      RADV.T = radarTargets(A, typeof AISNOW !== 'undefined' && AISNOW ? AISNOW : [], k, radarShadow, gs, WF);
      const J = julaEcho(julaMs(), A.p, rk, gs); if (J) RADV.T.push(J); }   // (Santa's sleigh: core/05c-air.js)
    // the seabird flocks (steg 182): looked for every two seconds, each painted anew as a scatter of small echoes when the sweep passes it,
    // so it flickers as a flock does on a real radar's bird mode
    if (now - (RADV.fT || 0) > 2000){ RADV.fT = now; let F = []; try { F = fuglFlocks(p, (S.t + liveFrac()) / 60, rk); } catch (e){ F = []; }
      RADV.F = radarFlocks(k, p, F, radarShadow, gridScale(p), WF); }
    for (const f of RADV.F || []){
      let o = RADV.fl.get(f.id); if (!o){ o = {dots:[], t:0}; RADV.fl.set(f.id, o); } o.f = f; o.seen = now;
      const b = ((f.brg % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), d = (((b - a0) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
      if ((a1 - a0) >= 2 * Math.PI || (d > 0 && d <= a1 - a0) || !o.dots.length){
        const m = Math.max(3, Math.min(14, Math.round(f.n / 6))), sp = 0.06 + 0.002 * f.n; o.dots = []; o.t = now;
        for (let q = 0; q < m; q++){ const u = Math.random() * 2 * Math.PI, v = Math.sqrt(Math.random()) * sp; o.dots.push({x:f.p.x + Math.cos(u) * v, y:f.p.y + Math.sin(u) * v, a:0.35 + 0.5 * Math.random()}); }
      }
    }
    for (const [id, o] of RADV.fl) if (now - o.seen > 5000) RADV.fl.delete(id);
    // the pole buoys of the company's gear (steg 183): looked for every second (the sea's clutter where the boat is), each a small point
    // echo painted where it stands when the sweep passes it; a set adrift shows where it has drifted (the core finds it: radarGearScan)
    if (now - (RADV.bT || 0) > 1000){ RADV.bT = now; let hs = 0; try { hs = hsAt(p, S.t / 60); } catch (e){ hs = 0; }
      RADV.B = radarBuoys(k, p, S.sets, radarShadow, gridScale(p), hs, WF); }
    { const seenB = new Set();
      for (const q of RADV.B || []){
        const id = q.id + ':' + q.end; seenB.add(id); let o = RADV.bo.get(id); if (!o){ o = {t:0}; RADV.bo.set(id, o); } o.q = q;
        const b = ((q.brg % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), d = (((b - a0) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
        if ((a1 - a0) >= 2 * Math.PI || (d > 0 && d <= a1 - a0)){ o.p = {x:q.p.x, y:q.p.y}; o.t = now; } }
      for (const [id, o] of RADV.bo) if (!seenB.has(id) && now - o.t > 60000 / RADAR.rpm) RADV.bo.delete(id); }
    const seen = new Set();
    for (const q of RADV.T){
      seen.add(q.id); let o = RADV.tg.get(q.id); if (!o){ o = {trail:[], a:null}; RADV.tg.set(q.id, o); }
      o.q = q; const b = ((q.brg % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
      // passed by the sweep this frame (or never painted yet and the sweep is past it): a new echo
      const d = (((b - a0) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), passed = (a1 - a0) >= 2 * Math.PI || (d > 0 && d <= a1 - a0);
      if (passed){ o.trail.push({x:q.p.x, y:q.p.y, t:now}); if (o.trail.length > 6) o.trail.shift(); }
    }
    for (const [id, o] of RADV.tg) if (!seen.has(id) && (!o.trail.length || now - o.trail[o.trail.length - 1].t > 60000 / RADAR.rpm)) RADV.tg.delete(id);
    // draw
    const g = radCv.getContext('2d'), X = x => (x - x0) * kp, Y = y => (y - y0) * kp, cx = X(p.x), cy = Y(p.y), R0 = rk * kp;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
    if (R0 >= 24){
      // the precipitation under everything else (steg 184), its cells stretched over the scale and smoothed into soft patches
      if (WF && nW){ const c = WF.cell * WF.gs * kp; g.save(); g.beginPath(); g.arc(cx, cy, R0, 0, 2 * Math.PI); g.clip();
        g.imageSmoothingEnabled = true; g.drawImage(RADV.wx.cv, X(WF.x0), Y(WF.y0), WF.G * c, WF.G * c);
        // (tilbakemelding #1594) the rain is taken away where the sounder's heat map shows fish (it lies under this canvas in the same
        // place and pixels), so a shower never hides the fish
        if (heatCv.dataset.on && heatCv.width === W && heatCv.height === H){ g.globalCompositeOperation = 'destination-out'; g.drawImage(heatCv, 0, 0); }
        g.restore(); }
      const C = RADV.off.width / 2, sc = kp / RADV.opx;
      g.imageSmoothingEnabled = true; g.globalAlpha = RADV.COL.LANDA; g.drawImage(RADV.off, X(RADV.oc.x) - C * sc, Y(RADV.oc.y) - C * sc, RADV.off.width * sc, RADV.off.height * sc); g.globalAlpha = 1;
      // the range rings: the scale and half of it
      g.strokeStyle = RADV.COL.ring; g.lineWidth = 1.5 * dpr; g.setLineDash([6 * dpr, 5 * dpr]);
      g.beginPath(); g.arc(cx, cy, R0, 0, 2 * Math.PI); g.moveTo(cx + R0 / 2, cy); g.arc(cx, cy, R0 / 2, 0, 2 * Math.PI); g.stroke(); g.setLineDash([]);
      // the sweep: a line and the glow behind it
      const sa = RADV.ang - Math.PI / 2;
      if (typeof g.createConicGradient === 'function'){
        const cg = g.createConicGradient(sa - 0.6, cx, cy); cg.addColorStop(0, 'rgba(250,150,30,0)'); cg.addColorStop(0.6 / (2 * Math.PI), 'rgba(250,150,30,0.24)'); cg.addColorStop(0.6 / (2 * Math.PI) + 0.0005, 'rgba(250,150,30,0)'); cg.addColorStop(1, 'rgba(250,150,30,0)');
        g.fillStyle = cg; g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, R0, sa - 0.6, sa); g.closePath(); g.fill();
      }
      g.strokeStyle = RADV.COL.sweep; g.lineWidth = 1.5 * dpr; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(sa) * R0, cy + Math.sin(sa) * R0); g.stroke();
      // the vessels' echoes: the beam's width across, a little deep, the trail fading behind; the ARPA's ring, vector and CPA on a risk
      const half = RADAR.kinds[k].beam / 2 * Math.PI / 180, rot = 60000 / RADAR.rpm, win = SJV.fog ? SJV.TWF : SJV.TW;
      // the flocks: small soft echoes, fading through the turn
      for (const o of RADV.fl.values()){
        const age = (now - o.t) / rot; if (age > 1.2) continue;
        g.fillStyle = RADV.COL.bird;
        for (const e of o.dots){ g.globalAlpha = e.a * Math.max(0.15, 1 - age * 0.7); g.beginPath(); g.arc(X(e.x), Y(e.y), 2.2 * dpr, 0, 2 * Math.PI); g.fill(); }
        g.globalAlpha = 1;
      }
      // the pole buoys: a point echo smeared across the beam and a little deep (at least about 22 × 10 px, so it stands out round the
      // chart's own buoy marks of the same orange on top of it, and with a darker edge so it holds on the pale sea in sunlight: Gemini's
      // review 02.12.2026 could not tell a 10 × 6 px echo from the marks), fading through the turn
      for (const o of RADV.bo.values()){
        if (!o.p) continue; const age = (now - o.t) / rot; if (age > 1.2) continue;
        const ex = X(o.p.x), ey = Y(o.p.y), d = Math.max(1, Math.hypot(ex - cx, ey - cy)), ba = Math.atan2(ey - cy, ex - cx), dep = 10 * dpr, hw = Math.min(0.4, Math.max(half, 11 * dpr / d));
        g.globalAlpha = 0.8 * Math.max(0.2, 1 - age * 0.6); g.fillStyle = RADV.COL.echo; g.strokeStyle = RADV.COL.buoyEdge; g.lineWidth = 1.5 * dpr;
        g.beginPath(); g.arc(cx, cy, d + dep / 2, ba - hw, ba + hw); g.arc(cx, cy, Math.max(0, d - dep / 2), ba + hw, ba - hw, true); g.closePath(); g.fill(); g.stroke();
      }
      g.globalAlpha = 1;
      for (const o of RADV.tg.values()){
        const L = o.trail.length; if (!L) continue;
        for (let m = 0; m < L; m++){
          const e = o.trail[m], age = (now - e.t) / rot, al = (m === L - 1 ? Math.max(0.35, 1 - age * 0.5) : 0.35 * (m + 1) / L) * (age > 2 ? 0 : 1); if (al <= 0) continue;
          // (at least about 12 × 6 px, so the echo stands as a glow round the chart's AIS mark on top of it, not hidden under it)
          const ex = X(e.x), ey = Y(e.y), d = Math.max(1, Math.hypot(ex - cx, ey - cy)), ba = Math.atan2(ey - cy, ex - cx), dep = Math.max(6 * dpr, Math.min(10 * dpr, (o.q.L / 1000) * kp * 1.5 + 2 * dpr)), hw = Math.min(0.5, Math.max(half, 6 * dpr / d));
          g.globalAlpha = al; g.fillStyle = RADV.COL.echo; g.beginPath(); g.arc(cx, cy, d + dep / 2, ba - hw, ba + hw); g.arc(cx, cy, Math.max(0, d - dep / 2), ba + hw, ba - hw, true); g.closePath(); g.fill();
        }
        g.globalAlpha = 1;
        if (o.q.air){ const e = o.trail[L - 1], ex = X(e.x) + 14 * dpr, ey = Y(e.y) - 10 * dpr, txt = fmt(o.q.v, 0) + (S.lang === 'no' ? ' knop' : ' knots');   // the sleigh's speed by its echo
          g.font = '600 ' + Math.round(13 * dpr) + 'px system-ui, sans-serif'; g.lineWidth = 3 * dpr; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.strokeText(txt, ex, ey); g.fillStyle = RADV.COL.danger; g.fillText(txt, ex, ey); }
        if (radarDanger(o.q, win)){
          const e = o.trail[L - 1], ex = X(e.x), ey = Y(e.y), gs = gridScale(e), vk = o.q.v * NM * gs * 0.1 * kp;   // six game minutes of her course
          g.strokeStyle = RADV.COL.danger; g.lineWidth = 2 * dpr; g.beginPath(); g.arc(ex, ey, 13 * dpr, 0, 2 * Math.PI); g.moveTo(ex, ey); g.lineTo(ex + Math.sin(o.q.cog) * vk, ey - Math.cos(o.q.cog) * vk); g.stroke();
          const txt = 'CPA ' + Math.round(o.q.cpa) + ' m · ' + Math.max(0, Math.round(o.q.tcpa)) + ' min';
          g.font = '600 ' + Math.round(13 * dpr) + 'px system-ui, sans-serif'; g.lineWidth = 3 * dpr; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.strokeText(txt, ex + 16 * dpr, ey - 12 * dpr); g.fillStyle = RADV.COL.danger; g.fillText(txt, ex + 16 * dpr, ey - 12 * dpr);
        }
      }
    }
    radCv.dataset.on = k; radCv.dataset.r = (R0 / dpr).toFixed(1); radCv.dataset.n = String(RADV.tg.size); radCv.dataset.f = String(RADV.fl.size); radCv.dataset.b = String([...RADV.bo.values()].filter(o => o.p).length); radCv.dataset.w = String(nW);
    radCv.dataset.d = String([...RADV.tg.values()].filter(o => o.q && radarDanger(o.q, SJV.fog ? SJV.TWF : SJV.TW)).length);
  }
  RADV.ms = performance.now() - t0; RADV.n++;
  RADV.t = setTimeout(() => requestAnimationFrame(radarFrame), 45);
}
// start the picture if it should run and does not (the chart's moves, the settings, the one-second check below call it)
function radarPaint(){
  if (radarShown()){ if (!RADV.run){ RADV.run = true; RADV.last = 0; requestAnimationFrame(radarFrame); } }
  else if (!RADV.run) radarClear();
}
setInterval(radarPaint, 1000);
document.addEventListener('visibilitychange', radarPaint);
