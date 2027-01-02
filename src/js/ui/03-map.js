// ---------- map ----------
function followChart(){
  if (!chartCv.dataset.v) return; const [cx0, cy0, z0, w0, h0] = chartCv.dataset.v.split(',').map(Number), r = svg.getBoundingClientRect(); if (!r.width) return;
  const hh0 = MAP_H / z0, ww0 = hh0 * (w0 / h0), hh1 = MAP_H / view.z, ww1 = hh1 * (r.width / r.height), p1 = r.width / ww1, sc = p1 / (w0 / ww0);
  const tx = ((cx0 - ww0 / 2) - (view.cx - ww1 / 2)) * p1, ty = ((cy0 - hh0 / 2) - (view.cy - hh1 / 2)) * p1;
  chartCv.style.transformOrigin = '0 0'; chartCv.style.transform = 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + sc.toFixed(4) + ')';
}
// the gear being drawn out on the chart before it is set (ui/03d-setmode.js), or null
let SETM = null;
let heatT = 0;
function applyView(){
  const r = svg.getBoundingClientRect(); if (!r.width || !r.height) return;
  const h = MAP_H / view.z, w = h * (r.width / r.height);
  view.cx = clamp(view.cx, MAPB.x0, MAPB.x1); view.cy = clamp(view.cy, MAPB.y0, MAPB.y1);
  svg.setAttribute('viewBox', (view.cx - w / 2) + ' ' + (view.cy - h / 2) + ' ' + w + ' ' + h);
  if (window.chartReady && document.body.classList.contains('vplot')){ CT.moved = performance.now(); if (!chartPan()) followChart(); clearTimeout(chartTimer); chartTimer = setTimeout(() => paintChart(1), 160);
    // The scheduled paint includes the rule layer. Its old timer can otherwise trigger
    // another full paint every 60 ms during a wheel zoom or a pan without a pointer down.
    clearTimeout(CT.ruT);
    // chartPump checks the new bounds when a slot opens. Never scan the queue on a pointer move.
    if (CHQ.q.length) CHQ.ww = w;
    // a long drag or pinch: painted anew when the picture has moved a seventh of the screen or been scaled a sixth, at most every 350 ms,
    // so the coast does not end at the edge of the last paint (the grey band in the video of 09.10.2026)
    const V = CT.v;
    if (V && CT.moved - (CT.paintT || 0) > 350){
      // Zooming in around the same centre, the finished picture still covers the screen.
      // Up to 4x it is at least as sharp as a new coarse tile. The timer paints it fine.
      const reuse = V.lv && V.lv === chartLevel(h) && !CT.job.length && view.z > V.z && view.z < 4 * V.z &&
        V.cx === view.cx && V.cy === view.cy && V.r.width === r.width && V.r.height === r.height;
      if (!reuse && (Math.hypot(view.cx - V.cx, view.cy - V.cy) * view.px > 0.15 * Math.min(r.width, r.height) || Math.abs(Math.log(view.z / V.z)) > 0.18)){
        clearTimeout(chartTimer); paintChart(1);
      }
    }
  }
  view.px = r.height / h;
  // ui/03c-heat.js, loaded after this file: at most every 100 ms while the view moves (it was drawn with a blur at every move)
  if (window.heatReady && !heatT) heatT = setTimeout(() => { heatT = 0; heatPaint(); }, 100);
}
function toMap(cx, cy){ const pt = svg.createSVGPoint(); pt.x = cx; pt.y = cy; const q = pt.matrixTransform(svg.getScreenCTM().inverse()); return {x:q.x, y:q.y}; }
const ptsStr = poly => poly.map(p => p.x.toFixed(3) + ',' + p.y.toFixed(3)).join(' ');
function txt(p, s, cls, size, extra = ''){ return '<text x="' + p.x.toFixed(3) + '" y="' + p.y.toFixed(3) + '" class="' + cls + '" font-size="' + size.toFixed(3) + '" ' + extra + '>' + s + '</text>'; }

let CONT_D = null;
// the chart's zoom: from the whole country (the frame is 1 720 km tall) to a harbour (half a kilometre)
// (ZMAX 320, Jonas 11.11.2026: «Gjør gjerne også sånn at man kan zoome inn litt»: twice as close as before, 160)
const ZMIN = MAP_H / 1800, ZMAX = 320;
// the places (the fish receivers, the yards, the shops, the rorbuer and the naust) stand on the chart only from PLACE_Z (Jonas
// 11.11.2026: «når man zoomer langt ut så vises ikke fiskemottak, verft, utstyrbutikker, rorbuer og naust på kartet, slik at disse bare
// vises når man starter å zoome litt nærmere inn»); further out only the player's own: where the boats of the fleet lie, the home
// harbour, and the harbours of the routes and the plan (placeOwnIds; drawn in the static layer, so one that becomes the player's own
// far out gets its icon at the next pan or zoom). The view the game opens with (view.z 0.8 at least, 11-boot.js) has them.
const PLACE_Z = 0.75;
function placeOwnIds(){ const ids = new Set(), add = id => { if (id) ids.add(id); }, wps = L => { for (const w of L || []) add(w.port); };
  // (the boat and the rest of the fleet, each with its route, a route laid by while hove to and its plan's home and plant; and the draft)
  add(S.home); wps(S.draft); for (const v of [S.boat].concat(Array.isArray(S.fleet) ? S.fleet : [])){ if (!v) continue; add(v.port); if (v.hove) wps(v.hove.plan && v.hove.plan.wps); if (v.ops){ add(v.ops.home); add(v.ops.M); } }
  wps(S.plan && S.plan.wps); if (S.ops){ add(S.ops.home); add(S.ops.M); } return ids; }
function placeOwn(p, ids){ return !!p && (ids || placeOwnIds()).has(p.id); }
const PLOT_STOPS = [[0,[230,60,40]],[5,[245,140,40]],[15,[250,215,60]],[30,[120,210,80]],[60,[60,200,190]],[120,[40,140,230]],[250,[30,70,200]],[500,[60,30,150]],[1000,[30,10,70]]];
function plotCol(d){ for (let i = 1; i < PLOT_STOPS.length; i++){ const [b, cb] = PLOT_STOPS[i]; if (d < b){ const [a, ca] = PLOT_STOPS[i - 1], u = (d - a) / (b - a); return [ca[0] + (cb[0] - ca[0]) * u, ca[1] + (cb[1] - ca[1]) * u, ca[2] + (cb[2] - ca[2]) * u]; } } return PLOT_STOPS[PLOT_STOPS.length - 1][1]; }
function cssRGB(name){ const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim().replace('#', ''); return [parseInt(v.slice(0, 2), 16), parseInt(v.slice(2, 4), 16), parseInt(v.slice(4, 6), 16)]; }
// ---------- chart painted at screen resolution for the current view (crisp at any zoom, like a real chart plotter) ----------
const chartCv = document.createElement('canvas'); chartCv.id = 'chartcv'; svg.parentNode.insertBefore(chartCv, svg);
let chartTimer = 0; window.chartReady = true;
// The chart is painted in tiles of 256 x 256 raster pixels fixed to the map at the zoom (03.10.2026: the whole view was painted pixel
// by pixel at every move, seconds on the tablet, and it stayed dark until the packs had come). A tile is painted coarse at once (a
// quarter of the resolution, scaled up) and fine a few at a time between frames, the middle first; the tiles kept from before are
// drawn again as they are when the chart moves, also while it is dragged. What the packs do not cover yet is painted from the national
// core and painted again when they come. The raster is at most 1.5 pixels a CSS pixel (it is smooth; the coast over it is drawn at the
// screen's own resolution). The coast, the graticule and the fjord line are drawn over the tiles once per view (CT.vec).
// A tile leaves through CT.drop, which gives its canvas' pixels back at once (0 x 0): dropped as it was, it kept them until the browser
// collected garbage, which Safari puts off, and a few seconds of zooming left hundreds (klynge:730786ec, tests/kartfliser.py).
const CT = {key:'', tiles:new Map(), job:[], raf:0, vec:null, vsh:[0, 0], v:null, want:new Set(), came:0, TS:256, whole:null,
  drop(tk){ const t = CT.tiles.get(tk); if (t){ CT.tiles.delete(tk); t.cv.width = t.cv.height = 0; } }};
function chartView(scale){
  const r = svg.getBoundingClientRect(), mr = svg.parentNode.getBoundingClientRect(); if (!r.width || !r.height) return null;
  const dpr = Math.min(2, window.devicePixelRatio || 1) * scale, W = Math.max(2, Math.round(r.width * dpr)), H = Math.max(2, Math.round(r.height * dpr));
  const hh = MAP_H / view.z, ww = hh * (r.width / r.height), x0 = view.cx - ww / 2, y0 = view.cy - hh / 2, k = hh / H, rd = Math.min(dpr, 1.5 * scale);
  return {r, mr, dpr, W, H, hh, ww, x0, y0, k, cx:view.cx, cy:view.cy, z:view.z, kr:k * dpr / rd, kx:ww / W, ky:k, lv:chartLevel(hh), fish:chartMode() === 'fish', night:chartMode() !== 'fish' && chartNight(), sd:safeDepth()};
}
function paintChart(scale){
  if (!DEPTH || !document.body.classList.contains('vplot')) return;
  const V = chartView(scale); if (!V) return;
  const {r, mr, W, H, hh, ww, x0, y0, lv} = V;
  chartCv.style.left = (r.left - mr.left) + 'px'; chartCv.style.top = (r.top - mr.top) + 'px'; chartCv.style.width = r.width + 'px'; chartCv.style.height = r.height + 'px';
  if (chartCv.width !== W) chartCv.width = W; if (chartCv.height !== H) chartCv.height = H;
  CT.v = V;
  // the packs under the view and half a view round it are asked for, each once; the chart is painted again when they come
  chartWant(V);
  if (!lv) chartWhole(V);
  else { const key = [V.kr.toPrecision(10), lv, V.fish, V.night, V.sd].join('|'); if (key !== CT.key){ CT.key = key; for (const tk of [...CT.tiles.keys()]) CT.drop(tk); CT.job = []; } }
  chartVectors(V);
  chartCompose(V, lv > 0, 40);
}
// dragged at the same zoom: the tiles kept are drawn where they now are, and the coast of the last paint shifted, until it is painted
function chartPan(){
  const V0 = CT.v; if (!V0 || !V0.lv || !document.body.classList.contains('vplot')) return false;
  const V = chartView(1); if (!V || V.k !== V0.k || V.W !== V0.W || V.H !== V0.H || V.lv !== V0.lv || V.fish !== V0.fish || V.night !== V0.night) return false;
  CT.vsh = [CT.vsh[0] + (V0.x0 - V.x0) / V.k, CT.vsh[1] + (V0.y0 - V.y0) / V.k]; CT.v = V; chartCompose(V, true, 6); return true;
}
// the whole country (level 0): coarse from the core, at most CHARTV.px samples, scaled up (no tiles: the view is quick)
function chartWhole(V){
  const {W, H, x0, y0, kx, ky} = V, f = Math.min(1, Math.sqrt(CHARTV.px / (W * H))), PW = Math.max(2, Math.round(W * f)), PH = Math.max(2, Math.round(H * f));
  // Late packs and overlay updates can repaint the same overview. Reuse its existing canvas
  // only for the same raster inputs. The coast, ice and other overlays are drawn separately.
  const key = [W, H, x0, y0, kx, ky, V.fish, V.night, V.sd, MAPD.gen].join('|');
  if (CT.wholeKey === key) return;
  const img = new ImageData(PW, PH); chartRaster(img.data, PW, PH, x0, y0, W * kx / PW, H * ky / PH, V, null);
  const oc = CT.whole || (CT.whole = document.createElement('canvas')); oc.width = PW; oc.height = PH; oc.getContext('2d').putImageData(img, 0, 0);
  CT.wholeKey = key;
}
// the tiles over the view: those kept are drawn, those missing painted coarse now (within budget ms) and the rest queued, coarse first
function chartCompose(V, tiles, budget){
  const ctx = chartCv.getContext('2d'), {W, H, x0, y0, k, kr} = V;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = true;
  if (!tiles) ctx.drawImage(CT.whole, 0, 0, W, H);
  else {
    ctx.fillStyle = V.fish || V.night ? '#05090d' : '#dde3e5'; ctx.fillRect(0, 0, W, H);
    const TS = CT.TS, tw = TS * kr, i0 = Math.floor(x0 / tw), j0 = Math.floor(y0 / tw), i1 = Math.floor((x0 + W * k) / tw), j1 = Math.floor((y0 + H * k) / tw);
    const until = performance.now() + (budget || 0), cx = (i0 + i1) / 2, cy = (j0 + j1) / 2, need = [], X = i => Math.round((i * tw - x0) / k), Y = j => Math.round((j * tw - y0) / k);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){
      const tk = i + ',' + j; let t = CT.tiles.get(tk);
      if (!t && performance.now() < until){ t = chartTile(V, i, j, 4); CT.tiles.set(tk, t); }
      const dd = Math.hypot(i - cx, j - cy);
      if (!t){ need.push([dd - 1e3, i, j]); continue; }
      if (t.q > 1) need.push([dd, i, j]);   // (a tile painted before its packs came is painted again when they come: chartCame)
      // and when they came some other way (the simulation, the 3D view, the little chart in 3D, mapPreload): chartCame never heard of
      // them, and the plotter, opening at the same zoom each time, kept the land-core tile until the player zoomed out (01.11.2026:
      // «for å få inn kartet må brukeren zoome langt ut»). It stays on screen until the new one is painted.
      else if (t.prov && (t.stale || t.wait.every(pk => pk.buf))){ t.stale = true; need.push([dd - 500, i, j]); }
      ctx.drawImage(t.cv, X(i), Y(j), X(i + 1) - X(i), Y(j + 1) - Y(j));
      CT.tiles.delete(tk); CT.tiles.set(tk, t);   // the least recently used goes first
    }
    const keep = Math.max(120, (i1 - i0 + 1) * (j1 - j0 + 1) * 2.5); while (CT.tiles.size > keep) CT.drop(CT.tiles.keys().next().value);
    need.sort((a, b) => a[0] - b[0]); CT.job = need.map(n => [n[1], n[2]]);
    if (CT.job.length && !CT.raf) CT.raf = requestAnimationFrame(chartWork);
  }
  if (CT.vec) ctx.drawImage(CT.vec, Math.round(CT.vsh[0]), Math.round(CT.vsh[1]));
  // stamped with the view it was painted for (not the view of now: a paint for an earlier view, as the rule layer's, was shown as if it
  // were for the dragged one, the land standing still under the names, feedback 09.10.2026), then moved to where the view is now
  chartCv.style.transform = ''; chartCv.dataset.v = [V.cx, V.cy, V.z, V.r.width, V.r.height].join(',');
  if (V.cx !== view.cx || V.cy !== view.cy || V.z !== view.z) followChart();
  CT.paintT = performance.now(); svg.parentNode.dataset.cbg = V.fish || V.night ? 'dark' : 'day';   // what shows beyond the picture while it is dragged
}
// the queued tiles, about 8 ms a frame while the chart is moved and 16 ms when it lies still (feedback #55: the chart came slowly; nothing
// else is drawn while it is up) (a missing one coarse, a coarse one fine); then the view is composed again
function chartWork(){
  CT.raf = 0; const V = CT.v; if (!V || !V.lv || !CT.job.length || !document.body.classList.contains('vplot')) return;
  const now = performance.now(), age = now - (CT.moved || 0), until = now + (age < 400 ? 8 : 16); let did = 0;
  while (CT.job.length && (performance.now() < until || !did)){
    const [i, j] = CT.job[0], tk = i + ',' + j, t = CT.tiles.get(tk);
    // Fill gaps during a drag, but let the fingers stop before refining a tile. A single
    // fine tile drawn from the offshore model while its pack is missing can take several frames.
    if (age < 160 && (V.z !== view.z || (t && ptrs.size))) break;
    CT.job.shift(); if (t && t.q === 1 && !t.stale) continue;
    const nt = chartTile(V, i, j, t ? 1 : 4); CT.drop(tk); CT.tiles.set(tk, nt); did++;
  }
  if (did) chartCompose(V, true, 0);
  if (CT.job.length && !CT.raf) CT.raf = requestAnimationFrame(chartWork);
}
// for the tests: every tile of the view fine at once
function chartFlush(){
  const V = CT.v; if (!V || !V.lv) return; let n = 0;
  while (CT.job.length && n++ < 1e4){ const [i, j] = CT.job.shift(), nt = chartTile(V, i, j, 1); CT.drop(i + ',' + j); CT.tiles.set(i + ',' + j, nt); if (!CT.job.length) chartCompose(V, true, 0); }
  chartCompose(V, true, 0);
}
// one tile: its raster at 1/q of the resolution (q = 4 coarse, 1 fine) on its own canvas; prov when some of its packs had not come
function chartTile(V, i, j, q){
  // (a fine tile is painted m samples wider on each side and cut: the depth lines ask their neighbours, and broke at every tile's edge)
  const TS = CT.TS, n = TS / q, k = V.kr * q, m = q > 1 ? 0 : 3, img = new ImageData(n + 2 * m, n + 2 * m), st = {prov:false};
  chartRaster(img.data, n + 2 * m, n + 2 * m, i * TS * V.kr - m * k, j * TS * V.kr - m * k, k, k, V, st);
  const cv = document.createElement('canvas'); cv.width = cv.height = n; cv.getContext('2d').putImageData(img, -m, -m);
  // the packs it waited for (its box and a kilometre round it): it is painted again when they have all come, not at every pack that
  // comes (feedback #55); a tile at the edge of the detail, with no pack to wait for, is not painted again
  const e = TS * V.kr, wait = st.prov ? mapPacksIn('sim', i * e - 1, j * e - 1, (i + 1) * e + 1, (j + 1) * e + 1).filter(pk => !pk.buf) : null;
  return {cv, q, prov:!!(wait && wait.length), wait};
}
// The packs a view needs (under it and half a view round it), each asked for once; when they come the tiles painted without them go,
// and the chart is painted again. Feedback #55 (09.10.2026, «kartet laster tregt»): on a first open of a region all its packs (38 at
// 50 km, 0.2-0.4 MB each) were asked for at once and came late together, 27 s with the CPU slowed 4x against 7 s of painting. Now they are
// fetched a few at a time, those under the view first and the nearest its middle first, so the chart under the eyes fills in first; a
// small line on the chart says how far it has come. A route's packs are fetched to the device beforehand when the chart has nothing to
// fetch (chartWarm), so the chart along it comes from the device.
const CHQ = {q:[], n:0, max:6, tot:0, done:0, warm:[], el:null, ww:0};
function chartWant(V){
  // Rebuild just the waiting list. A load in flight may be shared with the simulation;
  // keep it in CT.want until it settles. The route has its own warm-up queue.
  for (const pk of CHQ.q) CT.want.delete(pk);
  CHQ.tot -= CHQ.q.length; CHQ.q.length = 0; CHQ.ww = 0;
  if (!V || !V.lv){ if (CHQ.el) CHQ.el.hidden = true; return; }
  const {x0, y0, ww, hh} = V, cx = x0 + ww / 2, cy = y0 + hh / 2, T = MAPD.man.tile;
  for (const kind of ['sim', 'chart']) for (const pk of mapPacksIn(kind, x0 - ww / 2, y0 - hh / 2, x0 + ww * 1.5, y0 + hh * 1.5)){
    if (pk.buf || CT.want.has(pk)) continue; CT.want.add(pk); CHQ.q.push(pk); CHQ.tot++;
  }
  const pr = pk => { const mx = (pk.tile[0] + 0.5) * T, my = (pk.tile[1] + 0.5) * T, see = mx + T / 2 > x0 && mx - T / 2 < x0 + ww && my + T / 2 > y0 && my - T / 2 < y0 + hh; return (see ? 0 : 1e6) + Math.hypot(mx - cx, my - cy) - (pk.kind === 'chart' ? 1 : 0); };
  CHQ.q.sort((a, b) => pr(a) - pr(b)); chartPump();
}
function chartPump(){
  while (CHQ.n < CHQ.max && CHQ.q.length){
    const pk = CHQ.q.shift();
    // A drag or pinch since the last paint: skip tiles outside mapPacksIn's inclusive bounds
    // even during the 160 ms before the next paint. Only the width needs saving from applyView.
    if (CHQ.ww){
      const hh = MAP_H / view.z, T = MAPD.man.tile, [x, y] = pk.tile;
      if (!chartLevel(hh) || x < Math.floor((view.cx - CHQ.ww) / T) || x > Math.floor((view.cx + CHQ.ww) / T) ||
          y < Math.floor((view.cy - hh) / T) || y > Math.floor((view.cy + hh) / T)){
        CT.want.delete(pk); CHQ.tot--; continue;
      }
    }
    CHQ.n++;
    mapLoad(pk).then(() => { CT.want.delete(pk); chartCame(pk); }, e => { CT.want.delete(pk); console.error(e);
      // a pack that did not come is asked for again after a while (a view that stays as it is would otherwise stay without it): up to 5 times
      if ((pk.fails = (pk.fails || 0) + 1) <= 5) setTimeout(() => { if (document.body.classList.contains('vplot')) chartWant(chartView(1)); }, 3000 * pk.fails);
    }).finally(() => { CHQ.n--; CHQ.done++; chartPump(); });
  }
  if (!CHQ.q.length && !CHQ.n){ CHQ.tot = CHQ.done = 0; chartWarmNext(); }
  chartLoadLine();
}
function chartLoadLine(){
  const el = CHQ.el || (CHQ.el = Object.assign(document.createElement('div'), {id:'chload'})); if (!el.parentNode) svg.parentNode.appendChild(el);
  const on = CHQ.done < CHQ.tot && document.body.classList.contains('vplot') && chartLevel(MAP_H / view.z) > 0; el.hidden = !on;
  if (on) el.textContent = gL('Laster sjøkart · ', 'Loading the chart · ') + CHQ.done + gL(' av ', ' of ') + CHQ.tot;
}
// the packs along a route (03b-route.js routeChanged), fetched to the device one at a time while the chart has nothing else to fetch
function chartWarm(wps){
  if (!MAPD.man || !wps || wps.length < 2) return; const seen = new Set(CHQ.warm);
  for (let i = 1; i < wps.length; i++){ const a = wps[i - 1], b = wps[i], n = Math.ceil(dist(a, b) / 10);
    for (let k = 0; k <= n; k++){ const x = a.x + (b.x - a.x) * k / n, y = a.y + (b.y - a.y) * k / n;
      for (const kind of ['chart', 'sim']) for (const pk of mapPacksIn(kind, x - 3, y - 3, x + 3, y + 3)){ const f = pk.of || pk; if (!f.buf && !seen.has(f)){ seen.add(f); CHQ.warm.push(f); } } } }
  if (!CHQ.q.length && !CHQ.n) chartWarmNext();
}
function chartWarmNext(){
  if (CHQ.warmOn) return; const pk = CHQ.warm.shift(); if (!pk) return; CHQ.warmOn = true;
  idbDo('readonly', s => s.count(pk.hash)).then(n => n || pk.buf ? null : mapFetch(pk)).catch(() => {}).then(() => { CHQ.warmOn = false; if (!CHQ.q.length && !CHQ.n) chartWarmNext(); });
}
function chartCame(pk){
  // a pack in the margin round the view changes nothing on the screen: the chart is painted again only for one under the view
  const V = CT.v, T = MAPD.man.tile;
  if (pk && pk.tile && V && ((pk.tile[0] + 1) * T < V.x0 || pk.tile[0] * T > V.x0 + V.ww || (pk.tile[1] + 1) * T < V.y0 || pk.tile[1] * T > V.y0 + V.hh)) return;
  // while the packs come one after another, the chart is painted again at most every 400 ms (each paint draws the coast anew)
  // A depth pack (sim) changes only the tiles that waited for it; a chart pack (the coast and the names) the whole paint
  if (!pk || pk.kind !== 'sim') CT.cameAll = true;
  if (CT.came) return; const wait = Math.max(120, (CT.cameT || 0) + 400 - performance.now());
  CT.came = setTimeout(() => { CT.came = 0; CT.cameT = performance.now(); const all = CT.cameAll; CT.cameAll = false;
    for (const [tk, t] of CT.tiles) if (t.prov && t.wait.every(pk => pk.buf)) CT.drop(tk);
    if (!document.body.classList.contains('vplot')) return;
    if (all || !CT.v || !CT.v.lv){ paintChart(1); scheduleStatic(); } else chartCompose(CT.v, true, 40); }, wait);
}
// a block of the rule layer as a 40 x 40 picture (null when it has nothing to show), kept with the block
const RU_CV = new WeakMap();
function ruLayerCanvas(A){
  if (RU_CV.has(A)) return RU_CV.get(A);
  let any = false; const cv = document.createElement('canvas'); cv.width = cv.height = 40; const c = cv.getContext('2d'), im = c.createImageData(40, 40), d = im.data;
  for (let k = 0; k < 1600; k++){ const v = A[k]; if (v === 2){ d[k * 4] = 190; d[k * 4 + 1] = 32; d[k * 4 + 2] = 32; d[k * 4 + 3] = 92; any = true; } else if (v === 1){ d[k * 4] = 222; d[k * 4 + 1] = 150; d[k * 4 + 2] = 20; d[k * 4 + 3] = 50; any = true; } }
  c.putImageData(im, 0, 0); const out = any ? cv : null; RU_CV.set(A, out); return out;
}
// the coast, the graticule and the fjord line for the view, on their own canvas
// (again: the coast and graticule of the last paint of the same view are kept, on CT.cb, and only the rule layer and the fjord lines are
// drawn over them anew: the rule layer's blocks come over several paints, and the region's coast took 130 ms a paint, feedback #55)
function chartVectors(V, again){
  const {W, H, x0, y0, kx, ky, dpr} = V, fish = V.fish || V.night;
  const cv = CT.vec || (CT.vec = document.createElement('canvas')); if (cv.width !== W) cv.width = W; if (cv.height !== H) cv.height = H; CT.vsh = [0, 0];
  const cb = CT.cb || (CT.cb = document.createElement('canvas'));
  if (!again || cb.width !== W || cb.height !== H){ if (cb.width !== W) cb.width = W; if (cb.height !== H) cb.height = H;
    const bc = cb.getContext('2d'); bc.setTransform(1, 0, 0, 1, 0, 0); bc.clearRect(0, 0, W, H);
    chartCoast(bc, x0, y0, kx, ky, W, H, dpr, fish);
    chartGrid(bc, x0, y0, kx, ky, W, H, dpr, fish); }
  const ctx = cv.getContext('2d'); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H); ctx.drawImage(cb, 0, 0);
  // the rule layer (R3, 03e-rules.js ruLayerBlock): red where your boat may not fish with her gear today, yellow where there are
  // limits, from a 250 m grid drawn soft over the sea; the blocks not worked out yet (25 ms a paint) come in the next paints
  const xb = x0 + W * kx, yb = y0 + H * ky;
  if (S.settings.ruleLayer !== false && RU.ok){
    const q = ruCtx(), budget = {end:performance.now() + 25, over:false}, tail = ruLayerTail(q); let miss = false;   // (the key's tail once a paint, Ø3c)
    ctx.save(); ctx.imageSmoothingEnabled = true;
    for (let by = Math.floor(y0 / 10); by <= Math.floor(yb / 10); by++) for (let bx = Math.floor(x0 / 10); bx <= Math.floor(xb / 10); bx++){
      const A = ruLayerBlock(bx, by, q, budget, tail); if (!A){ miss = true; continue; }
      const cv = ruLayerCanvas(A); if (cv) ctx.drawImage(cv, (bx * 10 - x0) / kx, (by * 10 - y0) / ky, 10 / kx, 10 / ky); }
    ctx.restore();
    if (miss){ clearTimeout(CT.ruT); CT.ruT = setTimeout(() => { if (!document.body.classList.contains('vplot')) return; if (CT.v === V && V.cx === view.cx && V.cy === view.cy && V.z === view.z){ chartVectors(V, true); chartCompose(V, V.lv > 0, 0); } else if (!ptrs.size) paintChart(1); }, 60); }
  }
  // the drift ice (H1b R5, 03h-is.js): white over the sea where it shuts the sea to this boat (4/10 without an ice class, her class'
  // limit with one, seaIceLim, H3c), and faint where there
  // is some ice under the limit, as the ice charts draw open and very open drift ice; sampled every 6 pixels and smoothed, so the edge
  // is soft. Only where the month's ice can be (SEA_ICE.any), so the coast pays nothing
  if (typeof SEA_ICE !== 'undefined' && SEA_ICE){ const I = SEA_ICE, IL = seaIceLim(), gx0 = (I.ix0 - 1) * I.c, gy0 = (I.iy0 - 1) * I.c, gx1 = (I.ix0 + I.nx + 1) * I.c, gy1 = (I.iy0 + I.ny + 1) * I.c;
    if (xb > gx0 && x0 < gx1 && yb > gy0 && y0 < gy1){ const st = 6 * dpr, nx = Math.ceil(W / st) + 1, ny = Math.ceil(H / st) + 1, H0 = S.t / 60;
      const ic = CT.ice || (CT.ice = document.createElement('canvas')); ic.width = nx; ic.height = ny; const c2 = ic.getContext('2d'), im = c2.createImageData(nx, ny), d = im.data; let any = false;
      const V = new Float32Array(nx * ny), L = new Uint8Array(nx * ny);
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++){ const q = {x:x0 + i * st * kx, y:y0 + j * st * ky}, v = seaIceAt(q, H0); V[j * nx + i] = v; if (v < 10) continue; let l = true; try { l = isLandFar(q); } catch (e){} L[j * nx + i] = l ? 1 : 0; }
      // blue-grey over the shut sea and a faint tint under the limit; the edge at 4/10 as a smooth line (marching squares over the samples)
      for (let n = 0; n < nx * ny; n++){ const v = V[n]; if (v < 10 || L[n]) continue; const k = n * 4; d[k] = 178; d[k + 1] = 198; d[k + 2] = 218; d[k + 3] = v >= IL ? 200 : 20 + v * 2; any = true; }
      if (any){ c2.putImageData(im, 0, 0); ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(ic, 0, 0, nx * st, ny * st);
        ctx.strokeStyle = 'rgba(60,95,135,0.9)'; ctx.lineWidth = 1.6 * dpr; ctx.beginPath(); const T = IL;
        const cut = (a, b) => (T - a) / (b - a);
        for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++){ const n = j * nx + i, a = V[n], b = V[n + 1], c = V[n + nx + 1], e = V[n + nx];
          if (L[n] || L[n + 1] || L[n + nx] || L[n + nx + 1]) continue;
          const pts = [];
          if ((a >= T) !== (b >= T)) pts.push([(i + cut(a, b)) * st, j * st]);
          if ((b >= T) !== (c >= T)) pts.push([(i + 1) * st, (j + cut(b, c)) * st]);
          if ((e >= T) !== (c >= T)) pts.push([(i + cut(e, c)) * st, (j + 1) * st]);
          if ((a >= T) !== (e >= T)) pts.push([i * st, (j + cut(a, e)) * st]);
          for (let k = 0; k + 1 < pts.length; k += 2){ ctx.moveTo(pts[k][0], pts[k][1]); ctx.lineTo(pts[k + 1][0], pts[k + 1][1]); } }
        ctx.stroke(); ctx.restore(); } } }
  // the fjord lines for coastal cod along the coast (høstingsforskriften vedlegg 4, rules.json): dashed violet, as regulation lines
  // are drawn on official charts, named when zoomed in
  const FL = RU.L[2]; if (!FL) return;
  ctx.save(); ctx.strokeStyle = 'rgba(150,40,170,0.85)'; ctx.lineWidth = 1.6 * dpr; ctx.setLineDash([7 * dpr, 5 * dpr]);
  ctx.font = 'italic ' + Math.round(11 * dpr) + 'px sans-serif'; ctx.fillStyle = 'rgba(130,30,150,0.9)';
  for (const f of FL.f){ const b = f.bb; if (b[2] < x0 || b[0] > xb || b[3] < y0 || b[1] > yb) continue;
    for (const l of f.ls){ ctx.beginPath(); for (let i = 0; i < l.length; i += 2){ const X = (l[i] - x0) / kx, Y = (l[i + 1] - y0) / ky; i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); } ctx.stroke();
      if (view.z > 1.6 && l.length >= 4){ const m = (l.length >> 2) << 1, X = (l[m] - x0) / kx, Y = (l[m + 1] - y0) / ky; ctx.fillText(S.lang === 'no' ? 'Fjordlinje' : 'Fjord line', X + 6 * dpr, Y); } } }
  ctx.setLineDash([]); ctx.restore();
}
// The raster under the coast: PW x PH samples from (x0, y0) km, pkx/pky km apart, into d (RGBA). Off the tiles with detail (or before
// their pack has come: st.prov) the national core's land and the depth model; on them the depth (a B-spline where a sample is finer
// than its 50 m cells). The land is the vector coast drawn over it (chartCoast), which is what the route check takes as land since
// 04.10.2026 (01d-coast.js); the 25 m mask is no longer drawn as foreshore beside it (the user: «Jeg vil ha bort det som er i
// magenta»). Only a harbour unit's block and fill are painted here, at level 2, as land.
function chartRaster(d, PW, PH, x0, y0, pkx, pky, V, st){ const step = chartRasterJob(d, PW, PH, x0, y0, pkx, pky, V, st, null); while (step()); }
// The same, a step at a time: chartRasterJob sets it up and gives a step, which does a row (of the coarse grid, of the samples, or 16 of
// the depth lines) a call and says whether there is more, so the little chart in 3D (03e-miniplot.js) can paint its background over many
// frames (05.11.2026: 70-255 ms at once on a PC). A row needs the one above (the edge of the safe depth), so the rows are not split up,
// only spread out; the picture is the same. (Not a generator: as one the whole chart was 13 % slower, its loops less optimised.)
// scr: arrays kept between calls (the little chart's, so a background leaves no garbage); without it they are new
const CRS = {};   // chartRasterJob's arrays for the rasters without scr of their own (chartRaster: one at a time, to the end)
function chartRasterJob(d, PW, PH, x0, y0, pkx, pky, V, st, scr){
  const {lv, fish, night, sd} = V, LD = MAPD.L.depth, c = LD.c, X0 = LD.ix0, Y0 = LD.iy0, X1 = LD.ix0 + LD.nx - 1, Y1 = LD.iy0 + LD.ny - 1, D = (ix, iy) => rcell(LD, ix, iy);
  const s2 = sd > 2.5 ? Math.min(2, sd / 2) : -1;
  // the night colours: dark sea in blues, dim land, as a chart plotter's night mode (the fishing chart is dark already)
  const OFF = fish || night ? [5, 9, 13] : [221, 227, 229], WHITE = night ? [9, 20, 33] : [249, 251, 252], U1 = night ? [16, 38, 62] : [167, 203, 235], U2 = night ? [22, 52, 84] : [134, 180, 223], SC = night ? [74, 112, 150] : [59, 106, 165], FS = fish ? [46, 54, 40] : night ? [38, 42, 33] : [204, 214, 172], LAND = fish ? [38, 43, 35] : night ? [42, 38, 30] : [232, 215, 166], FAR = fish || night ? [42, 38, 30] : [224, 206, 150], UG = fish || night ? [38, 43, 35] : [232, 215, 166];
  // the depth lines along the whole coast, down to 1000 m (Jonas 08.10.2026, tilbakemelding #43: «samme dybdelinjer som rundt senja langs
  // hele kysten ned til 1000 meter»): a pixel is a line where its depth falls in another class than its left or upper neighbour's. The
  // classes are Senja's own levels (CONTOUR_LEVELS and 1000), fewer the further out the view is, so the lines do not run together
  const CL = pkx > 0.6 ? [200, 500, 1000] : pkx > 0.25 ? [50, 100, 200, 500, 1000] : pkx > 0.08 ? [20, 50, 100, 200, 300, 500, 800, 1000] : [5, 10, 20, 30, 50, 100, 150, 200, 300, 500, 800, 1000];
  const LVT = new Uint8Array(1101); for (let z = 0; z < 1101; z++){ let n = 0; for (const l of CL) if (z >= l) n++; LVT[z] = n; }
  const CC = night ? [78, 118, 160] : [112, 150, 188], cls = z => LVT[z < 0 ? 0 : z > 1100 ? 1100 : z | 0];
  const N = PW * PH, R = scr && scr.N === N && scr.PW === PW ? scr : scr ? Object.assign(scr, {N, PW, prev:new Float32Array(PW), VV:new Float32Array(N), SV:new Uint8Array(N), MK:new Uint8Array(N), CK:new Uint8Array(N), CX:new Int32Array(PW * 4), CW:new Float32Array(PW * 4), G:null}) : null;
  const prev = R ? R.prev.fill(NaN) : new Float32Array(PW).fill(NaN), VV = R ? R.VV : new Float32Array(N), SV = R ? R.SV : new Uint8Array(N), MK = R ? R.MK.fill(0) : new Uint8Array(N), CK = R ? R.CK : new Uint8Array(N), sh = 1 / (Math.max(pkx, 0.0005) * 10), smooth = lv > 0 && pkx < LD.c;
  const pocket = lv === 2 ? pocketsIn(x0, y0, x0 + PW * pkx, y0 + PH * pky) : null, T = MAPD.man.tile, LM = MAPD.L.mask, lc = LM.c;
  // deep inside the 25 m mask's land (the cell and its four neighbours) the vector coast's fill covers the pixel anyway: it is painted
  // in that fill's colour and its depth is not worked out (the B-spline's 16 cells a pixel for the land made the fjord's view 3x slower);
  // at the mask's edge, where it and the coast differ, the depth is drawn and the coast's fill decides
  // rcell leaves the block of the first cell on the layer. Read neighbouring cells in
  // that block directly. At a boundary use rcell as usual, including its missing-pack error.
  const deepC = (mx, my) => {
    if (rcell(LM, mx, my) !== 1) return false;
    const x = mx - LM.ox, y = my - LM.oy, n = LM.n;
    if (x > 0 && x + 1 < n && y > 0 && y + 1 < n){
      const a = LM.b, o = y * n + x;
      return a[o + 1] === 1 && a[o - 1] === 1 && a[o + n] === 1 && a[o - n] === 1;
    }
    return rcell(LM, mx + 1, my) === 1 && rcell(LM, mx - 1, my) === 1 && rcell(LM, mx, my + 1) === 1 && rcell(LM, mx, my - 1) === 1;
  };
  const bilinear = (ix, iy, fx, fy) => {
    const v = D(ix, iy), x = ix - LD.ox, y = iy - LD.oy, n = LD.n;
    if (x + 1 < n && y + 1 < n){
      const a = LD.b, o = y * n + x;
      return (v * (1 - fx) + a[o + 1] * fx) * (1 - fy) + (a[o + n] * (1 - fx) + a[o + n + 1] * fx) * fy;
    }
    return (v * (1 - fx) + D(ix + 1, iy) * fx) * (1 - fy) + (D(ix, iy + 1) * (1 - fx) + D(ix + 1, iy + 1) * fx) * fy;
  };
  let ltx = NaN, lty = NaN, lsim = false;
  const simT = (tx, ty) => { if (tx !== ltx || ty !== lty){ ltx = tx; lty = ty; const pk = lv > 0 ? MAPD.byTile.get('sim:' + tx + ':' + ty) : null; lsim = !!(pk && pk.buf); if (pk && !pk.buf && st) st.prov = true; } return lsim; };
  const simAt = (x, y) => simT(Math.floor(x / T), Math.floor(y / T));
  // What a sample asks of the map that is the same along its column or its row, or for its cell, is asked once (Ø3a, 07.11.2026:
  // the fjord's view standing took 2.5 s with the CPU slowed 4x, most of it in these): whether it is in the frame (inFrame: the frame and
  // the far land layers' extent, per column and per row), the tile it is in (simAt), the land deep in the mask (deep, per 25 m cell
  // where a cell has more than one sample), and the B-spline's sum along a row of depth cells (per row of cells and column of samples,
  // where a cell has more than one sample). The same numbers in the same order, so the picture is the same byte for byte; a cell whose
  // block is not in throws as before, each time it is asked for (its pack may have come between two steps of a job), and is not kept.
  // (kept between calls in scr, or in CRS for the big chart's tiles, which chartRaster paints one at a time to the end: new ones for
  // every tile were some 5 MB of garbage a paint)
  const own = (k, A, n) => { const O = R || CRS; return O[k] && O[k].length >= n ? O[k] : (O[k] = new A(n)); };
  const LA = MAPD.L[FARL.land[0]], LB = MAPD.L[FARL.land[1]], inL = (L, v, o, n) => { const k = Math.floor(v / L.c); return k >= o && k < o + n; };
  const ifl = (v, lo, hi, a, b) => (v >= lo && v < hi ? 1 : 0) | (LA && inL(LA, v, LA[a], LA[b]) ? 2 : 0) | (LB && inL(LB, v, LB[a], LB[b]) ? 4 : 0);
  const IFX = own('IFX', Uint8Array, PW), TXC = own('TXC', Int32Array, PW), MXC = own('MXC', Int32Array, PW);
  for (let i = 0; i < PW; i++){ const x = x0 + (i + 0.5) * pkx; IFX[i] = ifl(x, MAPB.x0, MAPB.x1, 'ix0', 'nx'); TXC[i] = Math.floor(x / T); MXC[i] = Math.floor(x / lc); }
  const inFr = (fx, fy) => (fx & fy & 1) !== 0 && (fx & fy & 6) !== 0;   // (in the frame, and in the fine or the coarse land layer on both axes: inFrame's and farL's rule)
  const dmx = MXC[0], dnx = MXC[PW - 1] - dmx + 1, dmy = Math.floor((y0 + 0.5 * pky) / lc), dny = Math.floor((y0 + (PH - 0.5) * pky) / lc) - dmy + 1;
  const DM = lv > 0 && pkx < lc && pky < lc && dnx * dny <= 4e6 ? own('DM', Uint8Array, dnx * dny).fill(0, 0, dnx * dny) : null;   // 0 not asked, 1 no, 2 yes
  const deepI = (i, my) => { const mx = MXC[i], k = (my - dmy) * dnx + mx - dmx; let r = DM[k]; if (!r) DM[k] = r = deepC(mx, my) ? 2 : 1; return r === 2; };
  const bw = (t, o) => { const t2 = t * t, t3 = t2 * t; o[0] = (1 - t) * (1 - t) * (1 - t) / 6; o[1] = (3 * t3 - 6 * t2 + 4) / 6; o[2] = (-3 * t3 + 3 * t2 + 3 * t + 1) / 6; o[3] = t3 / 6; };
  const CX = R ? R.CX : new Int32Array(PW * 4), CW = R ? R.CW : new Float32Array(PW * 4), tmp = [0, 0, 0, 0];
  if (smooth) for (let i = 0; i < PW; i++){ const x = x0 + (i + 0.5) * pkx, gx = x / c - 0.5, ix = Math.floor(gx); bw(gx - ix, tmp); for (let k = 0; k < 4; k++){ CX[i * 4 + k] = clamp(ix - 1 + k, X0, X1); CW[i * 4 + k] = tmp[k]; } }
  // the B-spline's sums along the depth rows (HC, kept where HOK says so): the rows of cells the samples' rows reach, by column
  const iyrOf = j => Math.floor((y0 + (j + 0.5) * pky) / c - 0.5), hro = smooth ? clamp(iyrOf(0) - 1, Y0, Y1) : 0, hn = smooth ? clamp(iyrOf(PH - 1) + 2, Y0, Y1) - hro + 1 : 0;
  const HOK = smooth && hn * PW <= 4e6 ? own('HOK', Uint8Array, hn * PW).fill(0, 0, hn * PW) : null, HC = HOK ? own('HC', Float64Array, hn * PW) : null;
  const RW = [0, 0, 0, 0], RO = [0, 0, 0, 0], col = [0, 0, 0], pt = {x:0, y:0}, put = (o, k) => { d[o] = k[0]; d[o + 1] = k[1]; d[o + 2] = k[2]; d[o + 3] = 255; };
  // near in (a sample under an eighth of a cell) the B-spline every GS samples and between them bilinear: the depth is smooth there,
  // and the 16 cells a sample made the harbour's tiles slow; NaN where a corner is off the packs (the sample is then its own)
  const GS = 4, GN = (Math.ceil(PW / GS) + 1) * (Math.ceil(PH / GS) + 1), G = smooth && pkx < c / 8 ? (R ? (R.G && R.G.length === GN ? R.G : (R.G = new Float32Array(GN))) : new Float32Array(GN)) : null, GW = Math.ceil(PW / GS) + 1;
  const w = [0, 0, 0, 0], u = [0, 0, 0, 0];
  const gridRow = gj => {
    for (let gi = 0; gi < GW; gi++){
      const x = x0 + (gi * GS + 0.5) * pkx, y = y0 + (gj * GS + 0.5) * pky; let v = NaN;
      if (simAt(x, y) && x >= X0 * c && y >= Y0 * c && x < (X1 + 1) * c && y < (Y1 + 1) * c) try {
        const gx = x / c - 0.5, ix = Math.floor(gx), gy = y / c - 0.5, iy = Math.floor(gy); bw(gx - ix, w); bw(gy - iy, u); v = 0;
        for (let a = 0; a < 4; a++){ const ro = clamp(iy - 1 + a, Y0, Y1); let r = 0; for (let b = 0; b < 4; b++) r += w[b] * D(clamp(ix - 1 + b, X0, X1), ro); v += u[a] * r; }
      } catch (e){ v = NaN; }
      G[gj * GW + gi] = v;
    }
  };
  const pixRow = j => {
    const y = y0 + (j + 0.5) * pky, gy = clamp(y / c - 0.5, Y0, Y1 - 0.001), iy = Math.floor(gy), fy = gy - iy;
    if (smooth){ const gyr = y / c - 0.5, iyr = Math.floor(gyr); bw(gyr - iyr, RW); for (let k = 0; k < 4; k++) RO[k] = clamp(iyr - 1 + k, Y0, Y1); }
    const fyr = ifl(y, MAPB.y0, MAPB.y1, 'iy0', 'ny'), tyr = Math.floor(y / T), myr = Math.floor(y / lc), dok = DM && myr >= dmy && myr < dmy + dny;
    // A row often crosses hundreds of samples of one pack. Check the pack and its
    // optional coast index at the start of the run instead of searching for each pixel.
    let left = NaN, tx = NaN, hasSim = false, hasCoast = false;
    for (let i = 0; i < PW; i++){
      const x = x0 + (i + 0.5) * pkx, o = (j * PW + i) * 4;
      pt.x = x; pt.y = y;   // (one point for every sample: an object a sample was most of the garbage it left)
      if (!inFr(IFX[i], fyr)){ put(o, OFF); prev[i] = NaN; left = NaN; continue; }   // (inFrame(pt))
      const gx = clamp(x / c - 0.5, X0, X1 - 0.001), ix = Math.floor(gx), fx = gx - ix;
      let v, land = 0, sv = 0;   // sv: the depth is the tiles' (1) or the offshore layer's (0): no line where they meet (their floors differ)
      if (lv && tx !== TXC[i]){ tx = TXC[i]; hasSim = simT(tx, tyr); hasCoast = hasSim && !!coastIndexAt(pt, false); }
      if (!hasSim || !(x >= X0 * c && y >= Y0 * c && x < (X1 + 1) * c && y < (Y1 + 1) * c)){
        const q = pt; if (lv && isLandFar(q)){ put(o, FAR); prev[i] = NaN; left = NaN; continue; }
        v = offDepth(q); }
      else try {
        sv = 1; { const pk = pocket ? pocket(x, y) : 0; if (pk === 2 || (!pk && lv && ((dok ? deepI(i, myr) : deepC(MXC[i], myr)) || (hasCoast && coastAtIf(pt) > 0)))) land = 1; }   // (the coast's index where it is in: 01d-coast.js)
        if (land >= 1){ put(o, UG); prev[i] = NaN; left = NaN; continue; }
        const gi = Math.floor(i / GS), gj = Math.floor(j / GS), go = gj * GW + gi;
        if (G && !isNaN(v = ((G[go] * (GS - i % GS) + G[go + 1] * (i % GS)) * (GS - j % GS) + (G[go + GW] * (GS - i % GS) + G[go + GW + 1] * (i % GS)) * (j % GS)) / (GS * GS))){ }
        else if (smooth){ const q = i * 4; v = 0;
          for (let a = 0; a < 4; a++){ const ro = RO[a], hk = (ro - hro) * PW + i; let h;
            if (HOK && HOK[hk]) h = HC[hk];
            else { h = D(CX[q], ro) * CW[q] + D(CX[q + 1], ro) * CW[q + 1] + D(CX[q + 2], ro) * CW[q + 2] + D(CX[q + 3], ro) * CW[q + 3]; if (HOK){ HC[hk] = h; HOK[hk] = 1; } }
            v += RW[a] * h; } }
        else v = bilinear(ix, iy, fx, fy);
        // the game's own depth: where the tile has the model's filling in place of soundings, the sea floor offshore (tileDepth asks only
        // from 150 m, within 8 m of the model, and the model is never over 260 m: the rest of the deep is not asked, which took half the time)
        if (v >= 150 && v <= 268) v = tileDepth(pt, v);
      } catch (e){
        // a cell across the edge of a tile whose pack has not come (or has none): the depth model here, painted again when it comes
        if (st) st.prov = true; land = 0; sv = 0; const q = pt; if (isLandFar(q)){ put(o, FAR); prev[i] = NaN; left = NaN; continue; } v = offDepth(q);
      }
      if (fish){
        const dxv = isNaN(left) ? 0 : v - left, dyv = isNaN(prev[i]) ? 0 : v - prev[i], hs = clamp(0.8 + (dxv + dyv) * sh * 0.004, 0.45, 1.25), pc = plotCol(Math.max(v, 0.5));
        col[0] = pc[0] * hs; col[1] = pc[1] * hs; col[2] = pc[2] * hs;
      } else {
        const edge = (v >= sd && ((left < sd) || (prev[i] < sd))) || (v < sd && ((left >= sd) || (prev[i] >= sd)));
        const k = edge ? SC : v < s2 ? U2 : v < sd ? U1 : WHITE; col[0] = k[0]; col[1] = k[1]; col[2] = k[2];
      }
      if (lv && land < 1 && v >= 0){ const o2 = j * PW + i; VV[o2] = v; SV[o2] = sv + 1; MK[o2] = 1; if (lv !== 1) CK[o2] = cls(v); }
      if (land > 0){ col[0] += (FS[0] - col[0]) * land; col[1] += (FS[1] - col[1]) * land; col[2] += (FS[2] - col[2]) * land; }
      put(o, col); prev[i] = v; left = v;
    }
  };
  // the depth lines, in a pass over the finished depth (Jonas 08.10.2026, tilbakemelding #43: «samme dybdelinjer som rundt senja langs
  // hele kysten ned til 1000 meter»): a pixel is a line where its depth falls in another class than its left or upper neighbour's, from the
  // same source (the tiles' or the offshore layer's). Not where the stored depth steps steeper than a sea floor can (10 pixels across), as
  // where the sources were joined (600 m a km; at 150 the lines broke into dashes down every fjord side, tilbakemelding #2216)
  const lim = (3 + 600 * pkx) * 10, at = (i, j) => (i < 0 || j < 0 || i >= PW || j >= PH || !MK[j * PW + i]) ? NaN : VV[j * PW + i];
  const lineRow = j => {
    for (let i = 1; i < PW; i++){
      const o = j * PW + i; if (!MK[o]) continue; const a = CK[o], l = MK[o - 1] && SV[o - 1] === SV[o] && CK[o - 1] !== a, u = MK[o - PW] && SV[o - PW] === SV[o] && CK[o - PW] !== a;
      if (!l && !u) continue;
      const gx = Math.max(Math.abs(at(i + 5, j) - at(i - 5, j)), Math.abs(at(i + 2, j) - at(i - 2, j)) * 2.5), gy = Math.max(Math.abs(at(i, j + 5) - at(i, j - 5)), Math.abs(at(i, j + 2) - at(i, j - 2)) * 2.5);
      if (gx > lim || gy > lim) continue;
      const p = o * 4;
      if (fish){ d[p] *= 0.5; d[p + 1] *= 0.5; d[p + 2] *= 0.5; } else { d[p] = CC[0]; d[p + 1] = CC[1]; d[p + 2] = CC[2]; }
    }
  };
  // At level 1 a sample is as coarse as the depth's cells or coarser, and rough ground gave a speck or a dash for every cell: the lines
  // follow the depth smoothed over BR samples to each side (the same source's water only); the colours keep the depth as it is
  // (tilbakemelding #2216, tests/dybdekart.py)
  const BR = 2, smoothLines = () => {
    const A1 = own('LS1', Float32Array, N);
    // (running sums, one for each source: a sample comes in BR ahead and goes out BR behind)
    const pass = (A, B, s, len, rows, rs) => { for (let q = 0; q < rows; q++){
      const o0 = q * rs; let far = 0, tile = 0, nf = 0, nt = 0;
      for (let p = -BR; p < len; p++){
        const i = p + BR, h = p - BR - 1, o = o0 + p * s;
        if (i < len){ const z = o0 + i * s; if (MK[z]){ if (SV[z] === 1){ far += A[z]; nf++; } else { tile += A[z]; nt++; } } }
        if (h >= 0){ const z = o0 + h * s; if (MK[z]){ if (SV[z] === 1){ far -= A[z]; nf--; } else { tile -= A[z]; nt--; } } }
        if (p >= 0 && MK[o]){
          const mean = SV[o] === 1 ? far / nf : tile / nt;
          // Classify only the final pass, with the same rounding as the former Float32 buffer.
          if (B) B[o] = mean; else CK[o] = cls(Math.fround(mean));
        }
      } } };
    pass(VV, A1, 1, PW, PH, PW); pass(A1, null, PW, PH, PW, 1);
  };
  // the steps: the coarse grid's rows (when there is one), the samples' rows, the depth lines 16 rows a step (at levels over 0)
  let ph = G ? 0 : 1, k = 0;
  return () => {
    if (ph === 0){ if (k * GS < PH + GS){ gridRow(k++); return true; } ltx = NaN; ph = 1; k = 0; }
    if (ph === 1){ if (k < PH){ pixRow(k++); return true; } ph = 2; k = 1; if (!lv) return false; if (lv === 1) smoothLines(); }
    const e = Math.min(PH, k + 16); while (k < e) lineRow(k++); return k < PH;
  };
}
function scheduleChart(){ followChart(); clearTimeout(chartTimer); chartTimer = setTimeout(() => paintChart(1), 140); }
window.addEventListener('resize', () => { if (S && document.body.classList.contains('vplot')) scheduleChart(); });
const CHN = {v:false};   // the night colours the base was last drawn with (tick() draws it again when the sun changes them)
function renderBase(){
  // the night colours take the fishing chart's dark overlay (labels, ports, AIS)
  const fishM = chartMode() === 'fish', night = !fishM && chartNight(), plot = fishM || night; svg.classList.toggle('plot', plot); svg.classList.toggle('nav', !plot); svg.classList.toggle('night', night); CHN.v = night;
  if (!CONT_D && DEPTH) CONT_D = decodeContours(); scheduleChart();
  const g = [], ns = ' vector-effect="non-scaling-stroke"';
  g.push('<rect x="' + (MAPB.x0 - 400) + '" y="' + (MAPB.y0 - 400) + '" width="' + (MAPB.x1 - MAPB.x0 + 800) + '" height="' + (MAPB.y1 - MAPB.y0 + 800) + '" class="offmap"/>');
  g.push('<rect x="' + MAPB.x0 + '" y="' + MAPB.y0 + '" width="' + (MAPB.x1 - MAPB.x0) + '" height="' + (MAPB.y1 - MAPB.y0) + '" class="sea"/>');
  // the graticule, the coast and the names are the chart's (03a-chart.js): drawn for the view, by its level of detail
  if (CONT_D) CONT_D.forEach((d, i) => { const lv = CONTOUR_LEVELS[i]; if (!d || (!plot && lv > 50)) return; g.push('<path d="' + d + '" class="depc' + (lv >= 50 ? ' deep' : '') + '"' + ns + '/>'); });
  $('gBase').innerHTML = g.join('');
  const lg = $('legend'); lg.hidden = !plot || !document.body.classList.contains('vplot') || (typeof G3 !== 'undefined' && G3.isActive());
  if (plot && !lg.innerHTML){ const marks = [0, 10, 30, 60, 120, 250, 500]; lg.innerHTML = '<div class="bar" style="background:linear-gradient(90deg,' + marks.map((m, i) => { const c = plotCol(m); return 'rgb(' + c.map(Math.round).join(',') + ') ' + (i / (marks.length - 1) * 100).toFixed(0) + '%'; }).join(',') + ')"></div><div class="lab">' + marks.map(m => '<span>' + m + '</span>').join('') + '</div>'; }
  updateMapButtons();
}
function updateMapButtons(){
  const g3 = typeof G3 !== 'undefined' && G3.isActive();
  $('modeBtn').textContent = g3 ? (G3.isHelm() ? t('cam_follow') : t('cam_helm')) : (S.settings.plotter ? t('mode_chart') : t('mode_plot'));
  $('instrBtn').classList.toggle('on', S.settings.instr !== false);
  $('modeBtn').classList.toggle('locked', !g3 && !S.equip.plotter);
  { const st = document.querySelector('#sideTab .st-t'); if (st){ st.dataset.o = S.lang === 'no' ? 'ÅPNE' : 'OPEN'; st.dataset.c = S.lang === 'no' ? 'LUKK' : 'CLOSE'; } }
  $('ecRoute').textContent = S.lang === 'no' ? 'Rute' : 'Route'; $('ecSet').textContent = S.lang === 'no' ? 'Innstillinger' : 'Settings'; $('ecClose').textContent = S.lang === 'no' ? 'Lukk' : 'Close'; $('plotStyle').classList.toggle('locked', !S.equip.plotter);
  $('camBtn').classList.toggle('on', g3 && G3.isHelm()); $('camBtn').setAttribute('aria-label', g3 && G3.isHelm() ? t('cam_follow') : t('cam_helm'));
}
const MARK_LIFE = 12 * 60, markLive = mk => S.t - mk.t < MARK_LIFE;
let markEnd = Infinity;
// a tap on an icon whose name the chart left out (E2): its name for a moment; the tap goes on to do what it did (the route). Else a tap
// on a ground's name, or by a ground whose name was left out (F4): the whole name and what kind of place it is, with the source; never
// its species, months or fish (Jonas 07.11.2026, V4 C)
const FELT_KIND = {f:['Fiskeplass', 'Fishing ground'], g:['Gyteområde', 'Spawning ground'], o:['Oppvekst- og beiteområde', 'Nursery and feeding ground'],
  s:['Stedsnavn i sjøen', 'Place name in the sea']};   // (s: Kartverket's names, Ø14 F5; CC BY 4.0, so the source is named)
function tapName(mp, rr){ let best = null, bd = rr; for (const q of LBLHID){ const d = dist(q, mp); if (d < bd){ bd = d; best = q; } }
  // (the drawn name under the finger, the nearest of them when two padded boxes meet; else a left-out ground within 0.6 of the radius,
  // so a tap on open sea where the grounds lie thick seldom gives a bubble)
  if (!best){ const pad = 4 / view.px; for (const e of LBLFELT){ const b = e.box; if (!b || mp.x < b[0] - pad || mp.x > b[2] + pad || mp.y < b[1] - pad || mp.y > b[3] + pad) continue;
      const d = Math.hypot(Math.max(b[0] - mp.x, 0, mp.x - b[2]), Math.max(b[1] - mp.y, 0, mp.y - b[3])) + dist(e, mp) * 1e-3; if (d < bd){ bd = d; best = e; } }
    if (!best){ bd = rr * 0.6; for (const e of LBLFELT){ if (e.box) continue; const d = dist(e, mp); if (d < bd){ bd = d; best = e; } } }
    if (best){ const f = best.f, en = S.lang === 'en' ? 1 : 0; best = {x:best.x, y:best.y, n:f.nf || f.n, s:(FELT_KIND[f.k] || FELT_KIND.f)[en] + ' · ' + (f.k === 's' ? (en ? 'Norwegian Mapping Authority' : 'Kartverket') : en ? 'Directorate of Fisheries' : 'Fiskeridirektoratet')}; } }
  if (!best) return false; TAPNAME = {x:best.x, y:best.y, n:best.n, s:best.s, until:performance.now() + 2500}; renderDyn(); setTimeout(() => { if (TAPNAME && performance.now() >= TAPNAME.until) renderDyn(); }, 2600); return true; }
// the labels the static layer placed (boxes, map km) and the icons it left without a name (E2 of docs/planer/kart-etiketter.md); the
// ground names in the view, with their boxes where drawn (F4)
const LBLBOX = [], LBLHID = [], LBLFELT = [];
// the ground names' cells (pixels: one name per cell) and how many at most: one per FELT_PX square pixels of the chart, never more than
// FELT_MAX (Ø14 F4, set after tests/etikett.py: with one per cell alone a phone at view.z 2 by Bodø had 35 names over 6 % of the screen)
const FELT_CW = 110, FELT_CH = 22, FELT_PX = 13000, FELT_MAX = 80;
// Kartverket's names in the sea (the kind s, Ø14 F5) only far in (Jonas 11.11.2026: «Om kartplotteren blir rotete må det være sånn at
// navnene først kommer opp om man zoomer svært langt inn»; by Hammerfest at view.z 2 they were 36 of 74 names): from view.z 6, about
// 17 km of the coast in the height of the chart
const FELT_S_Z = 6;
let TAPNAME = null;
function renderStatic(){
  if (document.body.classList.contains('vplot')) scheduleChart();
  const u = 1 / view.px, g = [], LB = [], havnSeen = [];
  // a label to be placed in the order of its priority (pri), with the box it takes (its icon of half size s too) and the icon it names
  const lbl = (pri, p, nm, cls, size, extra, at, s = 0) => { const w = String(nm).length * size * 0.56; LB.push({pri, at, svg:txt(p, nm, cls, size, extra), box:[p.x - s - 2 * u, p.y - size * 0.8, p.x + w, p.y + size * 0.3]}); };
  LBLHID.length = 0;
  // what is inside the view (with a margin)
  const vr = svg.getBoundingClientRect(), vhh = MAP_H / view.z / 2 + 0.5, vww = vhh * (vr.width / (vr.height || 1)) + 0.5, vx0 = view.cx - vww, vx1 = view.cx + vww, vy0 = view.cy - vhh, vy1 = view.cy + vhh, inV = (x, y) => x > vx0 && x < vx1 && y > vy0 && y < vy1;
  // roads and bridges: Senja's and those of the coast's packs (01c-vec.js), asked for when the view is near enough to show them
  if (view.z > 2.5){ vecWant(vx0, vy0, vx1, vy1, () => scheduleStatic()); vecPrune([{x:view.cx, y:view.cy}, S.boat.pos]); }
  if (view.z > 3){ const d = []; for (const r of roadsIn(vx0 * 1000, vy0 * 1000, vx1 * 1000, vy1 * 1000)){ if (r.c > 3 && view.z < 6) continue; d.push('M' + Array.from(r.xs, (x, j) => (x / 1000).toFixed(3) + ',' + (r.zs[j] / 1000).toFixed(3)).join('L')); } if (d.length) g.push('<path d="' + d.join('') + '" class="road" stroke-width="' + (1.1 * u) + '"/>'); }
  if (view.z > 2.5) for (const br of BRIDGES.concat(bridgesIn(vx0 * 1000, vy0 * 1000, vx1 * 1000, vy1 * 1000))){ const n = (br.length - 4) / 2; let d = ''; for (let k = 0; k < n; k++) d += (k ? 'L' : 'M') + (br[4 + k * 2] / 1000).toFixed(3) + ',' + (br[5 + k * 2] / 1000).toFixed(3); g.push('<path d="' + d + '" class="bridge" stroke-width="' + (2.6 * u) + '"/>'); }
  if (view.z > 5){ const pr = []; for (const q of rocksIn(vx0, vy0, vx1, vy1)) if (inV(q[0], q[1])) pr.push('M' + (q[0] - 2.2 * u).toFixed(3) + ',' + q[1].toFixed(3) + 'h' + (4.4 * u).toFixed(3) + 'M' + q[0].toFixed(3) + ',' + (q[1] - 2.2 * u).toFixed(3) + 'v' + (4.4 * u).toFixed(3)); if (pr.length) g.push('<path d="' + pr.join('') + '" class="rock" stroke-width="' + (1 * u) + '"/>'); }
  const mR = Math.max(vx1 - vx0, vy1 - vy0) / 2 + 1, mX = (vx0 + vx1) / 2, mY = (vy0 + vy1) / 2;   // the coast's marks too (01e-marks.js)
  const mkU = u * Math.min(3, Math.max(1, view.z / 60)); if (view.z > 3.5) for (const mk of marksNear('marks', mX, mY, mR)){ if (!inV(mk[0], mk[1]) || mk[2] === 'M' || mk[2] === 'm') continue; g.push(markSvg(mk, mkU)); }   // the colours and the topmark after IALA region A (01e-marks.js, Ø13 K3), larger far in so the cones read
  if (view.z > 2) for (const L of marksNear('lights', mX, mY, mR)){ if (!inV(L[0], L[1])) continue; const s0 = (L[6] === 'M' ? 9 : 6.5) * u; g.push('<path d="M' + L[0] + ',' + L[1] + 'q' + (s0 * 0.35) + ',' + (-s0 * 0.5) + ' ' + (s0 * 0.12) + ',' + (-s0) + 'q' + (-s0 * 0.5) + ',' + (s0 * 0.3) + ' ' + (-s0 * 0.12) + ',' + s0 + 'z" class="lightsym"/><circle cx="' + L[0] + '" cy="' + L[1] + '" r="' + (1.3 * u) + '" class="lightdot" stroke-width="' + (0.8 * u) + '"/>'); }
  // the power lines over the sea as the chart's dashed magenta overhead line, the wind turbines as its three-armed symbol (G7)
  if (VIND && view.z > 2.5){ let d = ''; for (const q of VIND.s){ const x1 = q[0] / 1000, y1 = q[1] / 1000, x2 = q[2] / 1000, y2 = q[3] / 1000; if (!inV(x1, y1) && !inV(x2, y2) && !inV((x1 + x2) / 2, (y1 + y2) / 2)) continue; d += 'M' + x1.toFixed(3) + ',' + y1.toFixed(3) + 'L' + x2.toFixed(3) + ',' + y2.toFixed(3); }
    if (d) g.push('<path d="' + d + '" fill="none" stroke="#a3268f" stroke-width="' + (1.4 * u) + '" stroke-dasharray="' + (5 * u) + ',' + (3 * u) + '"/>'); }
  if (VIND && view.z > 2){ let d = ''; const r = (view.z > 5 ? 5 : 3.6) * u; for (const q of VIND.t){ const x = q[0] / 1000, y = q[1] / 1000; if (!inV(x, y)) continue;
      for (let k = 0; k < 3; k++){ const a = k * 2.0944; d += 'M' + x.toFixed(3) + ',' + y.toFixed(3) + 'l' + (Math.sin(a) * r).toFixed(4) + ',' + (-Math.cos(a) * r).toFixed(4); } }
    if (d) g.push('<path d="' + d + '" fill="none" stroke="#a3268f" stroke-width="' + (1.1 * u) + '" stroke-linecap="round"/>'); }
  // (#611) the sea fished down by the boats, yours and the others' (S.stock below 0.85): a soft patch inside each 2 km cell whose middle is
  // at sea, redder the further down. Only for the developers (adminOk), as a tool to keep an eye on the stock: a player is never told
  // that a place is fished down, only the sounder shows it (Jonas 14.12.2026; the players saw up to 300 red circles over the chart on
  // 14.12.2026, PR #658). Patches touch and do not overlap; at most 300 in view, the furthest down first. And only with the Admin app's
  // switch on (S.adm.fdown, off by default: Jonas 14.12.2026, so an admin sees the chart as the players do until he asks for them)
  if (S.stock && view.z > 2 && S.adm && S.adm.fdown && typeof adminOk === 'function' && adminOk()){ const c = STK.c, R = 0.5 * c, F = [], MAX = 300;
    for (const k in S.stock){ const v = S.stock[k]; if (!(v < 0.85)) continue; const K = +k, x = (gridKeyX(K) + 0.5) * c, y = (gridKeyY(K) + 0.5) * c; if (inV(x, y)) F.push([v, x, y]); }
    if (F.length > MAX) F.sort((a, b) => a[0] - b[0]).length = MAX;
    const lv = [[], [], []]; for (const [v, x, y] of F){ let land = true; try { land = isLand({x, y}); } catch (e){} if (!land) lv[v < 0.45 ? 2 : v < 0.65 ? 1 : 0].push('<circle cx="' + x + '" cy="' + y + '" r="' + R + '"/>'); }
    lv.forEach((a, i) => { if (a.length) g.push('<g class="fdown" fill="#d0452c" fill-opacity="' + [0.14, 0.22, 0.32][i] + '">' + a.join('') + '</g>'); }); }
  // own catch marks, coloured by kilos per hour; each is gone from the chart 12 game hours after it was made (Jonas 05.10.2026: «Prikkene
  // med fangst-rate skal forsvinne etter 12 in-game timer»), and renderDyn redraws when the next one runs out
  markEnd = Infinity;
  // a hauled set's mark says kilos per line, net or pot (core/10-gear.js finishHaul), coloured by the haul against a fair one
  const GU = {line:['stamp', 'tub'], garn:['garn', 'net'], teine:['teine', 'pot']};
  for (const mk of S.marks){ if (!markLive(mk)) continue; markEnd = Math.min(markEnd, mk.t + MARK_LIFE); const gu = mk.g && mk.kgu != null && GU[mk.g];
    const col = mk.q != null ? (mk.q >= 1.4 ? '#d7301f' : mk.q >= 1 ? '#f08a24' : mk.q >= 0.6 ? '#e5c12b' : '#5b8db8') : mk.kgph >= 40 ? '#d7301f' : mk.kgph >= 20 ? '#f08a24' : mk.kgph >= 8 ? '#e5c12b' : '#5b8db8';
    g.push('<circle cx="' + mk.x + '" cy="' + mk.y + '" r="' + (4.2 * u) + '" fill="' + col + '" stroke="#fff" stroke-width="' + (1.2 * u) + '"/>');
    // (a pin of the plan on the mark has its own name there: the mark's label gives way, GUI review P2)
    if (view.z > 3.5 && !(typeof PLANMAP !== 'undefined' && PLANMAP.covers(mk, 14 * u))){ const nm = gu ? fmt(mk.kgu, mk.kgu < 10 ? 1 : 0) + ' kg/' + gu[S.lang === 'en' ? 1 : 0] + (mk.soak ? ' · ' + mk.soak + (S.lang === 'en' ? ' h' : ' t') : '') : mk.kgph + (S.lang === 'en' ? ' kg/h' : ' kg/t');
      lbl(3, {x:mk.x + 6 * u, y:mk.y + 3.5 * u}, nm, 'lbl-ground', 9.5 * u, 'stroke-width="' + (2.5 * u) + '"'); } }
  // your own marks: a flag with its name, set by holding a finger on the chart (Jonas 06.10.2026); they stay until you delete them
  for (const pn of S.pins || []){ if (!inV(pn.x, pn.y) || (pn.until && pn.until <= S.t)) continue; const s = 6 * u;
    g.push('<path d="M' + pn.x + ',' + pn.y + 'v' + (-2.2 * s) + 'l' + (1.3 * s) + ',' + (0.45 * s) + 'l' + (-1.3 * s) + ',' + (0.45 * s) + '" class="pinflag' + (pn.id === PINSEL ? ' sel' : '') + '" stroke-width="' + (1.4 * u) + '"/><circle cx="' + pn.x + '" cy="' + pn.y + '" r="' + (1.8 * u) + '" class="pinfoot"/>');
    if (view.z > 1.2 && pn.name) lbl(3, {x:pn.x + 4 * u, y:pn.y + 4 * u}, pinEsc(pn.name), 'lbl-pin', 11 * u, 'stroke-width="' + (2.5 * u) + '"', {x:pn.x, y:pn.y, n:pn.name}); }
  if (typeof srchSvg === 'function') g.push(srchSvg(u));   // the place found by search (ui/03f-search.js)
  // Father's naust (ui/06c-notebook.js)
  g.push(NOTEBOOK.svg(u, inV));
  if (typeof lopSvg === 'function') g.push(lopSvg(u, inV));   // the race's course while she is registered (ui/05l-kapplop.js, KL2)
  g.push(turSvg(u, inV));   // where the missions go and the race's tasks (ui/05f-turer.js)
  if (typeof kkSvg === 'function') g.push(kkSvg(u, inV));   // Kystkartet, when it is laid over the chart (ui/05h-kystkart.js)
  // the rank-0 place names first (the big towns, fjords and islands: always shown, 03a-chart.js), then the ports, their names when the
  // view is closer than the whole region, each label kept only where it does not cover a rank-0 name (the icon stands anyway); the other
  // place names keep clear of the labels
  const taken = [], pl = view.z >= PLACE_Z, own = pl ? null : placeOwnIds(), over = b => taken.some(t => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1]);
  for (const p of PORTS){
    // (Jonas 02.11.2026: «Kan du gjøre iconer litt større slik at de er lettere å se»: half as big again, 19 px across close in)
    const s = (pl ? 9.5 : 5) * u; if (!inV(p.p.x, p.p.y) || (!pl && !own.has(p.id))) continue;
    // (a place an ocean vessel is not sent to, by its quay or by the way in to it, 06b-coastports.js placeWhy: toned down, so it
    // is seen before it is tapped; the tap says why. Jonas 28.11.2026)
    const no = pl && (SJO.on || BOAT.cls === 'hav') && placeNoGo(p);   // (a coast boat only by the chart's own depths, innWhy)
    g.push(no ? '<g opacity="0.4">' + portIcon(p, s, u) + '</g>' : portIcon(p, s, u));
    if (pl) lbl(2, {x:p.p.x + s + 5 * u, y:p.p.y + 4.5 * u}, portLabel(p), 'lbl-port', 13 * u, 'stroke-width="' + (3 * u) + '"' + (no ? ' opacity="0.5"' : ''), {x:p.p.x, y:p.p.y, n:portLabel(p)}, s);
  }
  // the rorbuer (07d-rorbu.js): a little red house, the name when near
  if (pl) for (const R of rorbuIn(vx0 - 1, vy0 - 1, vx1 + 1, vy1 + 1)){
    if (R.site === null) continue;   // no straight shore there: no rorbu
    const q = R.site ? R.p : R.cand, s = (view.z >= 2 ? 8 : 5.5) * u;
    // a red cabin on its piles over the water (the rorbu's own shape: gable, door, the piles under)
    g.push('<path d="M' + (q.x - s) + ',' + (q.y + s * 0.35) + 'v' + (-s * 0.75) + 'l' + s + ',' + (-s * 0.8) + 'l' + s + ',' + (s * 0.8) + 'v' + (s * 0.75) + 'z" class="rorbu" stroke-width="' + (1.3 * u) + '"/>' +
      '<path d="M' + (q.x - s * 0.7) + ',' + (q.y + s * 0.35) + 'v' + (s * 0.6) + 'M' + q.x + ',' + (q.y + s * 0.35) + 'v' + (s * 0.6) + 'M' + (q.x + s * 0.7) + ',' + (q.y + s * 0.35) + 'v' + (s * 0.6) + '" class="rorbu-p" stroke-width="' + (1.6 * u) + '"/>' +
      '<rect x="' + (q.x - s * 0.18) + '" y="' + (q.y - s * 0.15) + '" width="' + (s * 0.36) + '" height="' + (s * 0.5) + '" class="rorbu-d"/>');
    if (view.z >= 2){ const nm = 'Rorbu ' + R.name; lbl(4, {x:q.x + s + 5 * u, y:q.y + 4 * u}, nm, 'lbl-ground', 11 * u, 'stroke-width="' + (2.5 * u) + '"', {x:q.x, y:q.y, n:nm}, s); }
  }
  // the coast's harbours (07e-havn.js), where a boat can lie at a quay or a floating dock: a teal ring with a hull, the name when near.
  // Not while they are shut to the players (HAVN.shut; Jonas 24.12.2026: «Ja, fjern alle ankrene»): the sign said «moor here» where
  // none may, and lay on the sign of 83 of the 130 yards, 115 of the 161 plants and 53 of the 65 shops
  if (!HAVN.shut && view.z >= 2.5) for (const H of havnsNear({x:mX, y:mY}, mR)){
    if (!inV(H.x, H.y)) continue; const s = (view.z >= 4 ? 7.5 : 6) * u;
    // the harbour's sign: an anchor on a teal disc (where a boat can lie: a quay or a floating dock)
    g.push('<circle cx="' + H.x + '" cy="' + H.y + '" r="' + s + '" class="havn" stroke-width="' + (1.3 * u) + '"/>' + anchorPath(H.x, H.y, s, u));
    if (view.z >= 4){ const nm = havnNm(H), w0 = String(nm).split(' ')[0];
      // (3A: no name that repeats a trading place or another harbour of the same place near by: the icon stands, a tap gives the name)
      const rep = PORTS.some(p => dist(p.p, H) < 1 && String(portLabel(p)).split(' ')[0] === w0) || havnSeen.some(o => o.n === nm && dist(o, H) < 1.5);
      havnSeen.push({x:H.x, y:H.y, n:nm});
      if (rep) LBLHID.push({x:H.x, y:H.y, n:nm}); else lbl(5, {x:H.x + s + 5 * u, y:H.y + 4 * u}, nm, 'lbl-ground', 11 * u, 'stroke-width="' + (2.5 * u) + '"', {x:H.x, y:H.y, n:nm}, s); }
  }
  // the labels in their order (Jonas 02.11.2026, choice 2A: the trading places, then your own marks, the rorbuer, the harbours; the
  // place and ground names and the soundings after them keep clear): each only where it covers none before it, else its icon stands
  // alone and a tap on it gives the name (LBLHID, E2)
  // (the rank-0 names, the largest islands, towns and fjords, go first as before: few, and what one finds one's way by; charttest)
  g.push(chartNamesSvg(vx0, vy0, vx1, vy1, u, taken, 'first'));
  LB.sort((a, b) => a.pri - b.pri);
  for (const e of LB){ if (over(e.box)){ if (e.at) LBLHID.push(e.at); continue; } taken.push(e.box); g.push(e.svg); }
  // the ground names (Ø14 F4, docs/planer/fangstfelt.md; Jonas 07.11.2026: «navnet på feltet kan stå men aldri tettheten på fisken»): the
  // name only, no circle (Jonas 28.10.2026), Fiskeridirektoratet's fishing grounds along the whole coast (01e-marks.js feltIn) with
  // Senja's as all the others (Jonas 08.11.2026: GROUNDS no longer drawn for themselves), the largest first, then the spawning and
  // nursery grounds in the same type; only from view.z 2, none where a name already stands (cells of FELT_CW × FELT_CH pixels), at most
  // FELT_MAX, and nothing after the season or the fish. A tap on one, or where one was left out, gives the whole name and its kind (tapName);
  // Kartverket's sea names (k = s) neither drawn nor tapped under FELT_S_Z
  LBLFELT.length = 0;
  if (view.z >= 2){ const cells = new Set(), cw = FELT_CW * u, ch = FELT_CH * u, nMax = Math.min(FELT_MAX, Math.round(vr.width * vr.height / FELT_PX)); let n = 0;
    for (const f of feltIn(vx0, vy0, vx1, vy1, true)){ if (f.k === 's' && view.z < FELT_S_Z) continue;
      if (n < nMax){ const k = Math.floor(f.x / cw) + ':' + Math.floor(f.y / ch), k2 = Math.floor((f.x + cw / 2) / cw) + ':' + Math.floor(f.y / ch);
        // (the box from 8 px over the point: the names over it hang their descenders under their own boxes, Knappskog over Kolltveitosen)
        const fw = f.n.length * 5.6 * u, fb = [f.x - fw / 2, f.y - 8 * u, f.x + fw / 2, f.y + 6 * u];
        if (!cells.has(k) && !cells.has(k2) && !over(fb)){ cells.add(k); cells.add(k2); taken.push(fb); n++; LBLFELT.push({f, x:f.x, y:f.y, box:fb});
          g.push(txt({x:f.x, y:f.y + 3.4 * u}, pinEsc(f.n), 'lbl-ground lbl-felt', 10 * u, 'text-anchor="middle" data-k="' + f.k + '" stroke-width="' + (3 * u) + '"')); continue; } }
      LBLFELT.push({f, x:f.x, y:f.y}); } }

  LBLBOX.length = 0; for (const b of taken) LBLBOX.push(b);   // what the AIS names keep clear of (renderDyn)
  g.push(soundingsSvg(vx0, vy0, vx1, vy1, u, taken));
  g.push(chartNamesSvg(vx0, vy0, vx1, vy1, u, taken, 'rest'));
  gStatic.innerHTML = g.join('');
}
// each kind of place its own sign on the chart (Jonas 08.10.2026: «forskjellige ikoner på kartene for de forskjellige forhandlerne»):
// the plant a fish in a round blue sign, the tackle shop a hook in an orange square, the yard a hull on a lift in a green sign, Father's
// naust a little house; any other harbour the old diamond. s is the sign's half width (chart units). The yards are two signs since steg 326
// the trading places' signs (Jonas 08.10.2026: each kind its own; 02.11.2026: «større ... relevante for hva de står for»): the plant a
// fish on a blue disc, the shop a hook on an orange square, the yard a boat on its slipway on a green disc, Father's naust a brown
// boathouse with its doors; anything else the old diamond
// whether the boat sailed is not sent to a place (placeWhy), kept five seconds per boat type: the chart asks it for every place in
// view on every draw, and the room to turn is found once the map round the place is in
const PLACE_NOGO = {ty:'', at:0, m:new Map()};
function placeNoGo(p){ const ty = S.boat.type, now = Date.now(), C = PLACE_NOGO; if (C.ty !== ty || now - C.at > 5000){ C.ty = ty; C.at = now; C.m.clear(); }
  let v = C.m.get(p.id); if (v === undefined){ v = false; try { v = !!((p.mottak || p.havOnly || p.sted || SJO.on) && placeWhy(p, ty)); } catch (e){} C.m.set(p.id, v); } return v; }
function portIcon(p, s, u){
  const k = portKind(p), x = p.p.x, y = p.p.y, sw = 'stroke-width="' + (1.4 * u) + '"', f = v => v.toFixed(3);
  if (k === 'mottak') return '<circle cx="' + f(x) + '" cy="' + f(y) + '" r="' + f(s) + '" class="pi pi-m" ' + sw + '/>' +
    // a fish: the body, the tail and the eye
    '<path d="M' + f(x - s * 0.62) + ',' + f(y) + 'q' + f(s * 0.5) + ',' + f(-s * 0.48) + ' ' + f(s * 1.0) + ',0q' + f(-s * 0.5) + ',' + f(s * 0.48) + ' ' + f(-s * 1.0) + ',0zM' + f(x + s * 0.34) + ',' + f(y) + 'l' + f(s * 0.36) + ',' + f(-s * 0.32) + 'v' + f(s * 0.64) + 'z" class="pi-g"/>' +
    '<circle cx="' + f(x - s * 0.36) + '" cy="' + f(y - s * 0.06) + '" r="' + f(s * 0.07) + '" class="pi-e"/>';
  if (k === 'butikk') return '<rect x="' + f(x - s) + '" y="' + f(y - s) + '" width="' + f(2 * s) + '" height="' + f(2 * s) + '" rx="' + f(s * 0.3) + '" class="pi pi-b" ' + sw + '/>' +
    // a hook with its eye and barb
    '<circle cx="' + f(x + s * 0.12) + '" cy="' + f(y - s * 0.62) + '" r="' + f(s * 0.12) + '" class="pi-l" stroke-width="' + f(s * 0.13) + '"/>' +
    '<path d="M' + f(x + s * 0.12) + ',' + f(y - s * 0.5) + 'v' + f(s * 0.85) + 'a' + f(s * 0.34) + ',' + f(s * 0.34) + ' 0 0 1 ' + f(-s * 0.68) + ',0v' + f(-s * 0.22) + 'l' + f(s * 0.16) + ',' + f(s * 0.12) + '" class="pi-l" stroke-width="' + f(s * 0.17) + '"/>';
  // the big yard (steg 326, core/06c-steder.js: it takes every boat): a square sign, a fifth larger, a ship with her deckhouse aft under a tower crane
  if (k === 'verft' && p.stor){ const S1 = s * 1.2; return '<rect x="' + f(x - S1) + '" y="' + f(y - S1) + '" width="' + f(2 * S1) + '" height="' + f(2 * S1) + '" rx="' + f(s * 0.22) + '" class="pi pi-v" ' + sw + '/>' +
    '<path d="M' + f(x - s * 0.92) + ',' + f(y + s * 0.12) + 'h' + f(s * 0.12) + 'v' + f(-s * 0.36) + 'h' + f(s * 0.5) + 'v' + f(s * 0.36) + 'h' + f(s * 1.24) + 'l' + f(-s * 0.3) + ',' + f(s * 0.52) + 'h' + f(-s * 1.4) + 'z" class="pi-g"/>' +
    '<path d="M' + f(x + s * 0.36) + ',' + f(y + s * 0.1) + 'v' + f(-s * 0.92) + 'M' + f(x - s * 0.62) + ',' + f(y - s * 0.72) + 'h' + f(s * 1.44) + 'M' + f(x - s * 0.5) + ',' + f(y - s * 0.72) + 'v' + f(s * 0.26) + '" class="pi-l" stroke-width="' + f(s * 0.13) + '"/>' +
    '<path d="M' + f(x - s * 0.9) + ',' + f(y + s * 0.9) + 'h' + f(s * 1.8) + '" class="pi-l" stroke-width="' + f(s * 0.13) + '"/>'; }
  // the small yard (it takes boats of up to 21 m): the round sign, a small boat with her wheelhouse on a cradle on the slipway that runs down into the sea
  if (k === 'verft') return '<circle cx="' + f(x) + '" cy="' + f(y) + '" r="' + f(s) + '" class="pi pi-v" ' + sw + '/>' +
    '<g transform="rotate(-16 ' + f(x) + ' ' + f(y) + ')"><path d="M' + f(x - s * 0.58) + ',' + f(y - s * 0.16) + 'h' + f(s * 0.2) + 'v' + f(-s * 0.36) + 'h' + f(s * 0.36) + 'v' + f(s * 0.36) + 'h' + f(s * 0.6) + 'l' + f(-s * 0.24) + ',' + f(s * 0.36) + 'h' + f(-s * 0.72) + 'z" class="pi-g"/>' +
    '<path d="M' + f(x - s * 0.8) + ',' + f(y + s * 0.44) + 'h' + f(s * 1.6) + 'M' + f(x - s * 0.34) + ',' + f(y + s * 0.2) + 'v' + f(s * 0.24) + 'M' + f(x + s * 0.3) + ',' + f(y + s * 0.2) + 'v' + f(s * 0.24) + '" class="pi-l" stroke-width="' + f(s * 0.13) + '"/></g>';
  if (k === 'naust') return '<path d="M' + f(x - s) + ',' + f(y + s * 0.8) + 'v' + f(-s * 0.9) + 'l' + f(s) + ',' + f(-s * 0.9) + 'l' + f(s) + ',' + f(s * 0.9) + 'v' + f(s * 0.9) + 'z" class="pi pi-n" ' + sw + '/>' +
    // the boathouse's wide doors to the sea
    '<path d="M' + f(x - s * 0.42) + ',' + f(y + s * 0.8) + 'v' + f(-s * 0.72) + 'h' + f(s * 0.84) + 'v' + f(s * 0.72) + 'M' + f(x) + ',' + f(y + s * 0.08) + 'v' + f(s * 0.72) + '" class="pi-l" stroke-width="' + f(s * 0.11) + '"/>';
  return '<rect x="' + f(x - s * 0.8) + '" y="' + f(y - s * 0.8) + '" width="' + f(1.6 * s) + '" height="' + f(1.6 * s) + '" class="port' + (p.home ? ' home' : '') + '" stroke-width="' + (1.5 * u) + '" transform="rotate(45 ' + x + ' ' + y + ')"/>';
}
// an anchor in white on a disc of radius s at (x, y): the ring, the stock, the shank and the arms with their flukes
function anchorPath(x, y, s, u){
  const f = v => v.toFixed(3), w = f(s * 0.14);
  return '<circle cx="' + f(x) + '" cy="' + f(y - s * 0.52) + '" r="' + f(s * 0.13) + '" class="havn-l" stroke-width="' + w + '"/>' +
    '<path d="M' + f(x) + ',' + f(y - s * 0.38) + 'v' + f(s * 0.92) + 'M' + f(x - s * 0.3) + ',' + f(y - s * 0.22) + 'h' + f(s * 0.6) + 'M' + f(x - s * 0.55) + ',' + f(y + s * 0.12) + 'q' + f(s * 0.1) + ',' + f(s * 0.45) + ' ' + f(s * 0.55) + ',' + f(s * 0.42) + 'q' + f(s * 0.45) + ',' + f(s * 0.03) + ' ' + f(s * 0.55) + ',' + f(-s * 0.42) + '" class="havn-l" stroke-width="' + w + '"/>';
}
// the depth in figures here and there (Jonas 08.10.2026, #43: «det skal stå tall noen steder så man kan se i kartet hvor dypt der er»): the
// water at the points of a grid that stays put as the view is dragged, about every 150 px, in whole metres (one decimal under 10), where
// the depth is known (the tiles' and the offshore layer's) and nothing else is written
function soundingsSvg(vx0, vy0, vx1, vy1, u, taken){
  if (!DEPTH || !document.body.classList.contains('vplot') || vy1 - vy0 > 90 || view.z < 1.2) return '';
  const sp = Math.max(0.12, 150 * u), out = [], pad = sp * 0.1;
  const i0 = Math.floor(vx0 / sp), i1 = Math.ceil(vx1 / sp), j0 = Math.floor(vy0 / sp), j1 = Math.ceil(vy1 / sp);
  if ((i1 - i0 + 1) * (j1 - j0 + 1) > 400) return '';
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){
    const hsh = Math.sin(i * 127.1 + j * 311.7) * 43758.5453, fr = hsh - Math.floor(hsh), p = {x:(i + 0.5 + (j & 1 ? 0.25 : -0.25) + (fr - 0.5) * 0.3) * sp, y:(j + 0.5) * sp};
    if (p.x < vx0 + pad || p.x > vx1 - pad || p.y < vy0 + pad || p.y > vy1 - pad) continue;
    let d; try { if (isLand(p) || coastDistFar(p) < 0.12) continue; d = depthF(p); } catch (e){ continue; }
    if (!(d >= 2)) continue;
    const s = d < 10 ? d.toFixed(1).replace('.', ',') : String(Math.round(d)), w = s.length * 6 * u, bx = [p.x - w / 2, p.y - 7 * u, p.x + w / 2, p.y + 3 * u];
    if (taken.some(t => bx[0] < t[2] && bx[2] > t[0] && bx[1] < t[3] && bx[3] > t[1])) continue;
    out.push(txt({x:p.x, y:p.y + 3 * u}, s, 'lbl-depth', 9.5 * u, 'text-anchor="middle" stroke-width="' + (2.2 * u) + '"'));
  }
  return out.join('');
}
let staticQueued = false;
// a tile of the coast's packs decoded (01c-vec.js): its roads and bridges are drawn when the chart is near enough to show them
VEC.came.push(() => { if (view.z > 2.5) scheduleStatic(); });
function scheduleStatic(){ if (staticQueued) return; staticQueued = true; requestAnimationFrame(() => { staticQueued = false; renderStatic(); renderDyn(); }); }

let AISNOW = [], AISSEL = null;
// where a vessel has been over the last 24 hours (the schedule is deterministic, so it can be replayed)
let trackCache = {k:'', v:[]};
function aisTrack(id, H){ const ck = id + '|' + Math.floor(H * 30); if (trackCache.k === ck) return trackCache.v; const out = []; trackCache = {k:ck, v:out}; const fi = id[0] === 'f' ? +id.slice(1) : -1; if (id === 'rs') return out;   // the rescue boat's way is in the moment only
  for (let k = 1440; k >= 0; k--){ const t = H - k / 60; let p; if (fi >= 0) p = fleetState(fi, t).p; else if (k % 2 === 0){ const q = npcStates(t, id)[0]; p = q && q.p; } if (p) out.push(p); }
  return out; }
// the ocean fleet's gear on the AIS card (05d-hav.js)
const HAVGN = {tral:['Trål', 'Trawl'], not:['Ringnot', 'Purse seine'], snurrevad:['Snurrevad', 'Danish seine'], line:['Autoline', 'Autoline'], teine:['Teiner (snøkrabbe)', 'Pots (snow crab)'], garn:['Garn', 'Nets']};
function aisInfo(n){
  const L = (no, en) => S.lang === 'no' ? no : en, f = n.fleet ? FLEET[n.fi] : null;
  const st = n.rs ? (n.st === 'port' ? L('Mønstrer på stasjonen', 'Mustering at the station') : n.st === 'come' ? L('På vei til deg', 'On the way to you') : n.st === 'hook' ? L('Setter slepet', 'Making the tow fast') : L('Sleper deg til ', 'Towing you to ') + ((portById(n.to) || {}).name || '')) : n.lev === 'land' ? L('Leverer fangsten', 'Landing the catch') : n.lev === 'go' ? L('På vei til mottaket for å levere', 'Heading to the plant to land') : n.st === 'port' || n.v === 0 ? L('Fortøyd', 'Moored') : n.st === 'fishing' && n.hav ? (n.trawl ? L('Tråler', 'Trawling') : n.seine ? L('Kaster nota', 'Setting the seine') : n.hav === 'line' ? L('Setter og drar line', 'Setting and hauling line') : n.hav === 'not' || n.hav === 'snurrevad' ? L('Leter etter fisk', 'Searching for fish') : L('Drar og setter redskapet', 'Hauling and setting the gear')) : n.st === 'fishing' ? (n.v > 2.5 ? L('Fisker, går opp for ny drift', 'Fishing, steaming back for a new drift') : L('Fisker, driver over grunnen', 'Fishing, drifting over the bank')) : n.st === 'out' ? L('På vei til feltet', 'Heading to the grounds') : n.st === 'in' ? L('På vei hjem', 'Heading home') : L('Underveis', 'Under way');
  // another player's boat (the shared world V3): the owner's player name and sea time (Jonas 07.10.2026), the type and size
  const VP = n.player ? VESSELS[n.vtype] : null;
  const rows = n.rs ? [[L('Rederi', 'Owner'), L(...rsOrg(n.org).org)], [L('Stasjon', 'Station'), n.base]] : VP ? [[L('Eier', 'Owner'), n.user || '–'], [L('Fartstid', 'Sea time'), n.fs ? fsText(n.fs, true).replace(/ (fartstid|at sea)$/, '') : '–'],
      [L('Båttype', 'Boat type'), String(L(VP.name.no, VP.name.en)).split(' (')[0]], [L('Størrelse', 'Size'), fmt(VP.len, 1) + ' × ' + fmt(VP.beam || VP.len / 3, 1) + ' m']] : f ? [[L('Kallesignal', 'Call sign'), f.cs], [L('Fiskerimerke', 'Registration'), f.reg], [L('Rederi', 'Owner'), f.own], [L('Størrelse', 'Size'), fmt(f.L, 2) + ' × ' + fmt(f.B, 1) + ' m'], [L('Dypgående', 'Draught'), fmt(f.T, 1) + ' m'], [L('Hjemmehavn', 'Home port'), f.homeName]]
    : n.hav ? [[L('Båttype', 'Boat type'), String(L(VESSELS[n.vtype].name.no, VESSELS[n.vtype].name.en)).split(' (')[0]], [L('Redskap', 'Gear'), L(HAVGN[n.hav][0], HAVGN[n.hav][1])], [L('Størrelse', 'Size'), fmt(n.L, 1) + ' × ' + fmt(n.B, 1) + ' m'], [L('Dypgående', 'Draught'), fmt(n.T, 1) + ' m']]
    : n.coast ? [[L('Størrelse', 'Size'), fmt(n.L, 1) + ' × ' + fmt(n.B, 1) + ' m'], [L('Dypgående', 'Draught'), fmt(n.T, 1) + ' m']]
    : (n.cs ? [[L('Kallesignal', 'Call sign'), n.cs], [L('Rederi', 'Owner'), n.own]] : []).concat([[L('Størrelse', 'Size'), fmt(n.L, 1) + ' × ' + fmt(n.B, 1) + ' m'], [L('Dypgående', 'Draught'), fmt(n.T, 1) + ' m']]);   // a coastal route's ship, a ferry, an express boat: her own made-up call sign and owner where she has them, and her size (05b-ferje.js)
  const dg = r => String(Math.round(((r * 180 / Math.PI) % 360 + 360) % 360) % 360).padStart(3, '0') + '°';
  // the navigational status as the AIS has it (N8, core/05e-sjovei.js colregAisSt), and who gives way when she is the one warned for (Ø11.1)
  const sw = typeof sjvWarn === 'function' ? sjvWarn() : null;
  if (sw && sw.id === n.id) rows.push([L('Vikeplikt', 'Right of way'), sjvSay(sw, 'strip') + ' · CPA ' + sw.cpa + ' m ' + sjvWhen(sw)]);
  rows.push([L('Status', 'Status'), st], [L('Navigasjonsstatus', 'Navigational status'), L(...colregAisSt(n))], [L('Fart (SOG)', 'Speed (SOG)'), fmt(n.v, 1) + ' kn'], [L('Kurs (COG)', 'Course (COG)'), n.v > 0.15 ? dg(n.cog !== undefined ? n.cog : n.hd) : '–'], [L('Styrekurs (HDG)', 'Heading (HDG)'), dg(n.hd)]);
  return '<div class="ai-h"><b>' + n.name + '</b><button type="button" id="aisX" aria-label="Lukk">✕</button></div><div class="ai-t">' + (n.player ? L('Spiller', 'Player') : n.rs ? L('Redningsfartøy', 'Rescue vessel') : n.fleet || n.coast || n.hav ? L('Fiskefartøy', 'Fishing vessel') : n.type === 'coastal' ? L('Passasjerskip', 'Passenger ship') : n.ex === 1 ? L('Hurtigbåt', 'Express boat') : n.ex === 2 ? L('Passasjerbåt', 'Passenger ferry') : L('Ferje', 'Ferry')) + '</div>' + rows.map(r => '<div class="ai-r"><span>' + r[0] + '</span><span>' + r[1] + '</span></div>').join('') + (n.player && typeof FRIENDS !== 'undefined' ? FRIENDS.chip(String(n.id).slice(1)) : '') + (n.player && typeof LAG2 !== 'undefined' ? LAG2.chip(String(n.id).slice(1)) : '') + (n.player && typeof PROF !== 'undefined' && CLOUD.on && CLOUD.user ? '<button type="button" class="ph-btn pf-ais" data-pfo="' + String(n.id).slice(1).replace(/[^a-f0-9]/g, '') + '">' + L('Se profilen', 'See the profile') + '</button>' : '') + (n.player && typeof HAIL !== 'undefined' ? HAIL.card(n) : '') + (n.player ? '' : '<div class="ai-n">' + L('Stiplet linje: sporet siste 24 timer', 'Dashed line: track over the last 24 hours') + '</div>');
}
// the warning of the rules of the road on the chart (Ø11.1, core/05e-sjovei.js): a ring round the other vessel, her vector and yours on to
// the CPA, the line between the two there, and the CPA with the time to it; red when you give way, yellow when you hold on
function sjvChartSvg(u, bp){
  const w = sjvWarn(); if (!w || !w.p) return '';
  const A = sjvOwn(); if (bp) A.p = bp; const m = clamp(w.tcpa, 0, SJV.TW) / 60, gs = gridScale(w.p), c = w.sev === 'r2' ? '#e5383b' : '#f0a202';
  const fwd = (p, cg, v) => ({x:p.x + Math.sin(cg) * v * NM * gs * m, y:p.y - Math.cos(cg) * v * NM * gs * m}), ta = fwd(A.p, A.cog, A.v), tb = fwd(w.p, w.cog, w.v);
  const ln = (a, b, sw, da) => '<line x1="' + a.x + '" y1="' + a.y + '" x2="' + b.x + '" y2="' + b.y + '" stroke="' + c + '" stroke-width="' + sw + '"' + (da ? ' stroke-dasharray="' + da + '"' : '') + ' stroke-linecap="round"/>';
  return '<g class="sjv" pointer-events="none">' + ln(A.p, ta, 1.6 * u, (5 * u) + ' ' + (3 * u)) + ln(w.p, tb, 2.4 * u) + ln(ta, tb, 1.1 * u, (2 * u) + ' ' + (2 * u)) +
    '<circle cx="' + w.p.x + '" cy="' + w.p.y + '" r="' + (14 * u) + '" fill="none" stroke="' + c + '" stroke-width="' + (2.4 * u) + '"/>' +
    '<circle cx="' + w.p.x + '" cy="' + w.p.y + '" r="' + (18 * u) + '" fill="none" stroke="' + c + '" stroke-opacity=".45" stroke-width="' + (1.2 * u) + '"/>' +
    txt({x:w.p.x + 20 * u, y:w.p.y + 16 * u}, 'CPA ' + w.cpa + ' m · ' + sjvWhen(w), 'lbl-ais pl', 10.5 * u, 'stroke-width="' + (3 * u) + '" style="fill:' + c + '"') + '</g>';
}
// the drift vector lying still (core/16b-dyn.js driftVec): where she will be in half an hour, at least long enough to show which way and
// never past the edge of the view, with the knots at its tip; {svg, box} (the label's box, which the names keep clear of)
function driftSvg(u, bp){
  const v = driftVec(); if (!v) return {svg:'', box:null};
  const vr = svg.getBoundingClientRect(), hh = MAP_H / view.z / 2, ww = hh * (vr.width / (vr.height || 1));
  const lo = {x:view.cx - ww + 90 * u, y:view.cy - hh + 60 * u}, hi = {x:view.cx + ww - 90 * u, y:view.cy + hh - 60 * u};
  let f = Math.max(1, 28 * u / Math.hypot(v.x, v.y));
  for (const k of ['x', 'y']) if (v[k]){ const m = ((v[k] > 0 ? hi[k] : lo[k]) - bp[k]) / v[k]; if (m > 0) f = Math.min(f, m); }
  const tip = {x:bp.x + v.x * f, y:bp.y + v.y * f}, hd = 6 * u, dg = v.cog * 180 / Math.PI;
  const shape = da => '<line x1="' + bp.x + '" y1="' + bp.y + '" x2="' + tip.x + '" y2="' + tip.y + '"' + da + '/><path transform="translate(' + tip.x + ' ' + tip.y + ') rotate(' + dg.toFixed(1) + ')" d="M' + (-hd * 0.7) + ',' + hd + 'L0,0L' + (hd * 0.7) + ',' + hd + '"/>';
  const t = 'Drift ' + fmt(v.kn, 1) + ' kn', sz = 11.5 * u, left = v.x < 0, x = tip.x + (left ? -6 : 6) * u, y = tip.y + (v.y >= 0 ? 13 : -6) * u, w = t.length * sz * 0.56;
  return {svg:'<g class="drift" pointer-events="none"><g class="h" stroke-width="' + (4 * u) + '">' + shape('') + '</g><g stroke-width="' + (2 * u) + '">' + shape(' stroke-dasharray="' + (5 * u) + ' ' + (3 * u) + '"') + '</g></g>'
    + txt({x, y}, t, 'lbl-drift', sz, 'stroke-width="' + (3 * u) + '"' + (left ? ' text-anchor="end"' : '')), box:[left ? x - w : x - 2 * u, y - sz * 0.8, left ? x + 2 * u : x + w, y + sz * 0.3]};
}
function renderAisCard(){ const el = $('aisCard'); if (!AISSEL){ el.hidden = true; return; } const n = AISNOW.find(q => q.id === AISSEL); if (!n){ el.hidden = true; return; } el.innerHTML = aisInfo(n); el.hidden = false; $('aisX').onclick = () => { AISSEL = null; renderAisCard(); renderDyn(); }; }
// the stream through the sounds (Fysikk 4 F8a, 10.11.2026; core/06e-anchor.js stromSum, src/data/strom.json): an arrow where a sound's own
// stream runs at half a knot or more, along each sound in the view (the coastal current and the tide's stream along the coast, together
// about half a knot at most, get none), longer and warmer the stronger it runs (blue under 2 knots, orange to 4, red over), the knots
// by the middle one when near. Only when the chart is under 60 km tall. Each sound's arrows are made once for the zoom, five game
// minutes and the chart's colours, and kept: a pan or the view following the boat only joins what is made (renderDyn runs five times a
// second)
const CURARR = {k:'', made:new Map(), kn:0.5, px:46, maxKm:60, near:15, boxes:[]};
function curArrowsOf(q, u, H, lab, halo){
  const KN = 3600 / 1852, at = {x:q.x, y:q.y}, dh = (tideH(H + 0.25, at) - tideH(H - 0.25, at)) / 0.5, g = []; let L0 = null;
  const step = Math.max(0.8 * q.w / 1000, CURARR.px * u), n = Math.ceil(1.3 * Math.max(q.ro, q.ri) / step);
  for (let k = -n; k <= n; k++){
    const sAl = k * step; if (sAl < -1.3 * q.ro || sAl > 1.3 * q.ri) continue;
    const p = {x:q.x + q.ax * sAl, y:q.y + q.ay * sAl}, c = stromSum(p, dh), v = Math.hypot(c.x, c.y) * KN; if (v < CURARR.kn) continue;
    const L = (12 + 4 * Math.min(v, 8)) * u, hd = 4.2 * u, col = v < 2 ? '#2f7fd0' : v < 4 ? '#e8891c' : '#d23b2e', dg = Math.atan2(c.x, -c.y) * 180 / Math.PI;
    const d = 'M0,' + (L / 2).toFixed(4) + 'V' + (-L / 2 + hd).toFixed(4) + 'M' + (-hd * 0.7).toFixed(4) + ',' + (-L / 2 + hd).toFixed(4) + 'L0,' + (-L / 2).toFixed(4) + 'L' + (hd * 0.7).toFixed(4) + ',' + (-L / 2 + hd).toFixed(4);
    g.push('<g transform="translate(' + p.x.toFixed(3) + ' ' + p.y.toFixed(3) + ') rotate(' + dg.toFixed(1) + ')"><path d="' + d + '" fill="none" stroke="' + halo + '" stroke-opacity=".85" stroke-width="' + (3.6 * u) + '" stroke-linecap="round" stroke-linejoin="round"/><path d="' + d + '" fill="none" stroke="' + col + '" stroke-width="' + (1.8 * u) + '" stroke-linecap="round" stroke-linejoin="round"/></g>');
    if (lab && k === 0){ const t = fmt(v, 1) + ' kn', sz = 10.5 * u, x = p.x + 9 * u, y = p.y + 4 * u; L0 = {svg:txt({x, y}, t, 'lbl-ground', sz, 'stroke-width="' + (2.5 * u) + '"'), box:[x - 2 * u, y - sz * 0.8, x + t.length * sz * 0.56, y + sz * 0.3]}; }
  }
  return {svg:g.join(''), lab:L0};
}
function curArrowsSvg(u){
  CURARR.boxes = []; if (typeof STROM === 'undefined' || !STROM.s.length) return '';
  const vr = svg.getBoundingClientRect(), hh = MAP_H / view.z / 2, ww = hh * (vr.width / (vr.height || 1)); if (2 * hh > CURARR.maxKm) return '';
  const plot = svg.classList.contains('plot'), key = view.z.toFixed(4) + ':' + Math.floor(S.t / 5) + ':' + S.lang + ':' + plot;
  if (CURARR.k !== key){ CURARR.k = key; CURARR.made.clear(); }
  const vx0 = view.cx - ww, vx1 = view.cx + ww, vy0 = view.cy - hh, vy1 = view.cy + hh, H = Math.floor(S.t / 5) * 5 / 60, lab = 2 * hh < CURARR.near, C = CUR.cell, out = [], seen = new Set();
  // (the knots only where they cover no name of the static layer; the AIS names keep clear of them, renderDyn)
  const over = b => LBLBOX.some(t => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1]);
  const halo = plot ? '#0b1a2a' : '#fff';   // (the dark plotter: a dark edge, as its other marks)
  for (let i = Math.floor(vx0 / C); i <= Math.floor(vx1 / C); i++) for (let j = Math.floor(vy0 / C); j <= Math.floor(vy1 / C); j++) for (const q of STROM.idx.get(i * 100000 + j) || []){
    if (seen.has(q)) continue; seen.add(q);
    const R = 1.3 * Math.max(q.ro, q.ri) + 0.1; if (q.x + R < vx0 || q.x - R > vx1 || q.y + R < vy0 || q.y - R > vy1) continue;
    let m = CURARR.made.get(q); if (m === undefined){ m = curArrowsOf(q, u, H, lab, halo); CURARR.made.set(q, m); }
    if (m.svg) out.push(m.svg);
    if (m.lab && !over(m.lab.box) && !CURARR.boxes.some(t => m.lab.box[0] < t[2] && m.lab.box[2] > t[0] && m.lab.box[1] < t[3] && m.lab.box[3] > t[1])){ out.push(m.lab.svg); CURARR.boxes.push(m.lab.box); }
  }
  return out.join('');
}
function renderDyn(){
  // the boat where she is between the simulation's minutes (livePose), so she moves on the chart at every redraw (5 a second), not
  // every game minute (Jonas 06.10.2026: «posisjonen til eget fartøy oppdateres oftere i kartplotteren»)
  const u = 1 / view.px, b = S.boat, g = [], lp = b.status === 'port' ? {p:quayPos(b), hd:b.heading} : livePose(), bp = lp.p;
  if (S.t >= markEnd){ markEnd = Infinity; scheduleStatic(); }
  renderRouteTools();
  g.push(curArrowsSvg(u));   // the stream through the sounds, under everything else that moves
  // trail
  if (b.status !== 'port' && S.trail.length){
    const pts = S.trail.concat([bp]);
    g.push('<polyline points="' + ptsStr(pts) + '" class="trail" stroke-width="' + (1.5 * u) + '" stroke-dasharray="' + (1 * u) + ' ' + (4 * u) + '"/>');
  }
  // active plan
  if (S.plan){
    const i0 = Math.max(S.plan.idx, lp.idx || 0), pts = [bp].concat(S.plan.wps.slice(i0)), uz = S.plan.unsafe || [];
    for (let i = 1; i < pts.length; i++) g.push('<line x1="' + pts[i - 1].x + '" y1="' + pts[i - 1].y + '" x2="' + pts[i].x + '" y2="' + pts[i].y + '" class="route' + (uz[i0 + i - 1] ? ' unsafe' : '') + '" stroke-width="' + (2.5 * u) + '"/>');
    const nos = wpNos(S.plan.wps);
    S.plan.wps.slice(i0).forEach((w, k) => { if (wpMid(w, i0 + k, S.plan.wps)) return; if (!w.port) g.push('<circle cx="' + w.x + '" cy="' + w.y + '" r="' + ((w.auto ? 3.5 : 5) * u) + '" class="wp' + (w.fish > 0 ? ' fish' : '') + (w.auto ? ' auto' : '') + '" stroke-width="' + (2 * u) + '"/>'); if (view.z > 3) g.push(txt({x:w.x + 7 * u, y:w.y - 6 * u}, wpName(nos[i0 + k]), 'wpn' + (w.auto ? ' auto' : ''), 10 * u, 'stroke-width="' + (3 * u) + '"')); });
  }
  // draft: the legs, the «+» handle on each long leg, the points named WP1 … and the start WP0
  if (S.draft.length){
    const a0 = draftOrigin(); let a = a0;
    const hz = draftHazards();
    S.draft.forEach((w, i) => {
      const ok = legClearMemo(a, w), un = hz[i] && hz[i].unsafe;   // (remembered per leg: this runs five times a second, core/01-world.js)
      g.push('<line x1="' + a.x + '" y1="' + a.y + '" x2="' + w.x + '" y2="' + w.y + '" class="route' + (ok ? (un ? ' unsafe' : '') : ' bad') + '" stroke-width="' + (2.5 * u) + '" stroke-dasharray="' + (7 * u) + ' ' + (5 * u) + '"/>');
      a = w;
    });
    if (!RDRAG) for (const hd of insHandles()) g.push('<g class="wpins"><circle cx="' + hd.p.x + '" cy="' + hd.p.y + '" r="' + (8 * u) + '" stroke-width="' + (1.5 * u) + '"/><path d="M' + (hd.p.x - 4 * u) + ',' + hd.p.y + 'h' + (8 * u) + 'M' + hd.p.x + ',' + (hd.p.y - 4 * u) + 'v' + (8 * u) + '" stroke-width="' + (1.8 * u) + '"/></g>');
    g.push(txt({x:a0.x + 9 * u, y:a0.y + 16 * u}, wpName(0), 'wpn wp0', 11 * u, 'stroke-width="' + (3 * u) + '"'));
    const nos = wpNos(S.draft);
    S.draft.forEach((w, i) => {
      if (wpMid(w, i, S.draft)) return;   // (the bane's own points: 03b-route.js wpNos)
      const drg = RDRAG && RDRAG.i === i, cls = 'wp' + (w.fish > 0 ? ' fish' : '') + (w.auto ? ' auto' : '') + (drg ? ' drag' + (RDRAG.land ? ' landed' : '') : '');
      if (!w.port) g.push('<circle cx="' + w.x + '" cy="' + w.y + '" r="' + ((drg ? 9 : w.auto ? 4.5 : 6) * u) + '" class="' + cls + '" stroke-width="' + (2 * u) + '"/>');
      g.push(txt({x:w.x + 8 * u, y:w.y - 7 * u}, wpName(nos[i]), 'wpn' + (w.auto ? ' auto' : ''), (w.auto ? 10 : 12) * u, 'stroke-width="' + (3 * u) + '"'));
    });
  }
  // passive gear in the sea
  g.push(gearSvg(u));
  if (typeof PLANMAP !== 'undefined') g.push(PLANMAP.svg(u));   // the operations plan's ring and fields (ui/03g-planmap.js)
  // other vessels (AIS)
  const Hn = (S.t + liveFrac()) / 60;
  AISNOW = npcStates(Hn).filter(aisShown);
  if (AISSEL){ const tr = aisTrack(AISSEL, Hn); if (tr.length > 1) g.push('<polyline points="' + tr.map(q => q.x.toFixed(3) + ',' + q.y.toFixed(3)).join(' ') + '" class="aistrack" stroke-width="' + (1.6 * u) + '" stroke-dasharray="' + (4 * u) + ' ' + (3 * u) + '"/>'); }
  // names (Jonas 02.11.2026, choice 1A): the fishing boats' only while they are out, not in port, and only when the chart is under 4 km
  // tall; the other players' always; none on top of another or of the static layer's labels (LBLBOX), the players' first
  const lblBox = CURARR.boxes.slice(), coastLbl = MAP_H / view.z < 4, lblOver = b => LBLBOX.some(t => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1]) || lblBox.some(t => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1]);
  // the other players last, on top, with a ring, a larger mark and their names from further out (they come first among the names)
  const aisOrd = AISNOW.filter(n => !n.player).concat(AISNOW.filter(n => n.player)), plLbl = [], aisLbl = [];
  for (const n of aisOrd){
    const pl = n.player, fr = pl && typeof FRIENDS !== 'undefined' && FRIENDS.is(String(n.id).slice(1)), cls = pl ? 'ais player' + (fr ? ' friend' : '') : n.rs ? 'ais rs' : n.fleet || n.coast ? 'ais fish' : 'ais pass', sel = AISSEL === n.id ? ' sel' : '', moored = n.st === 'port' || (!n.fleet && !n.coast && n.v === 0);
    const sw = (sel ? 2.4 : pl ? 1.6 : 1.1) * u;
    if (pl) g.push('<circle cx="' + n.p.x + '" cy="' + n.p.y + '" r="' + ((moored ? 7 : 12) * u) + '" class="ais-halo' + (fr ? ' friend' : '') + '" stroke-width="' + (1.4 * u) + '"/>');
    // (a boat of the player's own fiskarlag: a ring in the lag's colour outside the halo, Fiskarlag 2 FL2)
    if (pl && typeof LAG2 !== 'undefined' && LAG2.is && LAG2.is(String(n.id).slice(1))) { const rr = (moored ? 12.5 : 18) * u;   // (a dark edge under it, so the lag's colour stands out on land, sea and the yellow halo alike)
      g.push('<circle cx="' + n.p.x + '" cy="' + n.p.y + '" r="' + rr + '" class="ais-halo lagm0" stroke-width="' + (5.6 * u) + '"/><circle cx="' + n.p.x + '" cy="' + n.p.y + '" r="' + rr + '" class="ais-halo lagm" style="stroke:' + LAG2.col() + '" stroke-width="' + (3.4 * u) + '"/>'); }
    if (moored) g.push('<circle cx="' + n.p.x + '" cy="' + n.p.y + '" r="' + ((pl ? 4.4 : 3.2) * u) + '" class="' + cls + sel + ' moor" stroke-width="' + sw + '"/>');
    else { const k = (n.type === 'coastal' ? 10 : n.type === 'ferry' ? 8.5 : pl ? 8.2 : n.fleet || n.coast ? 5.2 + n.L * 0.13 : 6.5) * u, dg = (n.cog !== undefined ? n.cog : n.hd) * 180 / Math.PI;
      g.push('<g transform="translate(' + n.p.x + ' ' + n.p.y + ') rotate(' + dg.toFixed(1) + ')"><path d="M0,' + (-k * 1.25) + ' L' + (0.55 * k) + ',' + (k * 0.8) + ' L0,' + (k * 0.45) + ' L' + (-0.55 * k) + ',' + (k * 0.8) + ' Z" class="' + cls + sel + '" stroke-width="' + sw + '"/></g>'); }
    if (pl || n.rs ? sel || view.z > 1.5 || n.rs : sel || (view.z > 5 && !moored && coastLbl)) (pl || n.rs ? plLbl : aisLbl).push(n);
  }
  g.push(sjvChartSvg(u, bp));   // the rules of the road (Ø11.1)
  const drift = driftSvg(u, bp); if (drift.box) lblBox.push(drift.box); g.push(drift.svg);
  for (const n of plLbl.concat(aisLbl)){
    const sel = AISSEL === n.id, sz = (n.player ? 11 : 10) * u, p = {x:n.p.x + (n.player ? 11 : 8) * u, y:n.p.y - (n.player ? 9 : 6) * u}, bx = [p.x - 2 * u, p.y - sz * 0.8, p.x + String(n.name).length * sz * 0.56, p.y + sz * 0.3];
    // (the players and the one picked always, over what stands; the fishing boats only where nothing is)
    if (!sel && !n.player && !n.rs && lblOver(bx)) continue;
    lblBox.push(bx); g.push(txt(p, n.name, 'lbl-ais' + (n.player ? ' pl' : ''), sz, 'stroke-width="' + (3 * u) + '"'));
  }
  // the name of an icon tapped that stands without one (E2): two and a half seconds, in a box over everything
  // (a ground's kind and source on a second, smaller line; the box kept inside the view)
  if (TAPNAME && performance.now() < TAPNAME.until){ const q = TAPNAME, sz = 12 * u, s2 = 10 * u, h2 = q.s ? s2 + 4 * u : 0, w = Math.max(String(q.n).length * sz * 0.56, q.s ? String(q.s).length * s2 * 0.54 : 0) + 10 * u;
    const vr = svg.getBoundingClientRect(), xr = view.cx + vr.width / 2 * u - 4 * u, xl = view.cx - vr.width / 2 * u + 4 * u, x = Math.max(xl, Math.min(q.x + 8 * u, xr - w)), y = Math.max(view.cy - vr.height / 2 * u + 4 * u, q.y - 20 * u - h2);
    g.push('<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + (sz + 8 * u + h2) + '" rx="' + (4 * u) + '" class="tapname" stroke-width="' + u + '"/>' + txt({x:x + 5 * u, y:y + sz + 1 * u}, pinEsc(q.n), 'lbl-tapname', sz)
      + (q.s ? txt({x:x + 5 * u, y:y + sz + 1 * u + h2}, pinEsc(q.s), 'lbl-tapname', s2, 'style="font-weight:400;opacity:.8"') : '')); }
  else if (TAPNAME){ TAPNAME = null; }
  if (typeof FRIENDS !== 'undefined') g.push(FRIENDS.svg(u, AISNOW));
  if (typeof LAG2 !== 'undefined' && LAG2.svg) g.push(LAG2.svg(u, AISNOW));   // (the members of my fiskarlag whose game is closed, steg 208)
  if (typeof SHARE !== 'undefined') g.push(SHARE.svg(u));
  if (typeof MOBUI !== 'undefined') g.push(MOBUI.svg(u, bp));   // man overboard: the MOB mark, the line to it, the lifebuoy and the person (ui/10s-mob.js, Ø11.6)
  if (typeof PTOW !== 'undefined') g.push(PTOW.svg(u));   // players who need a tow (ui/10o-ptow.js)   // catch marks shared with you (ui/10l-share.js)   // friends whose game is closed, where they were last (ui/10k-friends.js)
  g.push(JULUI.svg(u));   // Santa's parcels in the sea (ui/06d-season-folk.js, steg 296)
  // the company's other boats, each a smaller boat mark with her name where she lies (Discord 10.12.2026: «Har kjøpt en båt nr 2, er det
  // meningen at man ikke ser den andre båten på kartet?»; tilbakemelding #1100); the one you follow is drawn below
  if (S.fleet && S.fleet.length > 1) for (const v of S.fleet){
    if (v.id === S.cur) continue; const vb = vget(v, 'boat'); if (!vb || !vb.pos) continue;
    const q = vb.status === 'port' ? quayPos(vb) : vb.pos, s2 = 7 * u, d2 = (vb.heading || 0) * 180 / Math.PI; if (!q) continue;
    g.push('<g transform="translate(' + q.x + ' ' + q.y + ') rotate(' + d2.toFixed(1) + ')"><path d="M0,' + (-s2) + ' L' + (0.62 * s2) + ',' + s2 + ' L0,' + (0.5 * s2) + ' L' + (-0.62 * s2) + ',' + s2 + ' Z" class="boat own2" stroke-width="' + (1.2 * u) + '"/></g>');
    g.push(txt({x:q.x + 9 * u, y:q.y - 7 * u}, pinEsc(vget(v, 'boatName') || ''), 'lbl-ais own2', 11 * u, 'stroke-width="' + (3 * u) + '"'));
  }
  // the trawl's tow under way (ui/03i-trawl.js)
  if (b.slep) g.push(trwSvg(u));
  // gear being drawn out
  if (SETM) g.push(setSvg(u));
  // boat
  const s = 9 * u, deg = lp.hd * 180 / Math.PI;
  if (b.status === 'port'){ g.push('<circle cx="' + bp.x + '" cy="' + bp.y + '" r="' + (11 * u) + '" class="fishring" stroke-width="' + (2.5 * u) + '"/>'); gDyn.innerHTML = g.join(''); return; }
  if (b.status === 'fishing') g.push('<circle cx="' + b.pos.x + '" cy="' + b.pos.y + '" r="' + (15 * u) + '" class="fishring" stroke-width="' + (1.5 * u) + '" stroke-dasharray="' + (3 * u) + ' ' + (3 * u) + '"/>');
  g.push('<g transform="translate(' + bp.x + ' ' + bp.y + ') rotate(' + deg.toFixed(1) + ')"><path d="M0,' + (-s) + ' L' + (0.62 * s) + ',' + s + ' L0,' + (0.5 * s) + ' L' + (-0.62 * s) + ',' + s + ' Z" class="boat" stroke-width="' + (1.5 * u) + '"/></g>');
  gDyn.innerHTML = g.join('');
}

// your own marks on the chart (S.pins, kept with the game and not per vessel): hold a finger still to set one, tap it to name it,
// lay a route to it or delete it
const PIN_HOLD = 550, PIN_MAX = 60; let PINSEL = null;
const pinEsc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
const pinCard = document.createElement('div'); pinCard.id = 'pinCard'; pinCard.hidden = true; $('aisCard').after(pinCard);
function pinAdd(mp){
  const P = S.pins = S.pins || []; if (P.length >= PIN_MAX) P.shift();
  const id = (S.pinN = (S.pinN || 0) + 1), pn = {id, x:Math.round(mp.x * 1000) / 1000, y:Math.round(mp.y * 1000) / 1000, name:(S.lang === 'no' ? 'Merke ' : 'Mark ') + id, t:S.t};
  P.push(pn); try { navigator.vibrate && navigator.vibrate(25); } catch (e) {} save(); pinOpen(id, true);
}
function pinOpen(id, fresh){
  const pn = (S.pins || []).find(q => q.id === id); PINSEL = pn ? id : null; scheduleStatic();
  if (!pn){ pinCard.hidden = true; return; }
  if (AISSEL){ AISSEL = null; renderAisCard(); }
  const no = S.lang === 'no', ll = natLL(pn), deg = (v, h) => { const a = Math.abs(v), d = Math.floor(a); return d + '\u00b0' + ((a - d) * 60).toFixed(3).replace('.', no ? ',' : '.') + '\u2032' + h; };
  pinCard.innerHTML = '<div class="ai-h"><b>' + (no ? 'Eget merke' : 'Your mark') + '</b><button type="button" data-p="x" aria-label="' + (no ? 'Lukk' : 'Close') + '">\u00d7</button></div>' +
    '<input type="text" maxlength="28" value="' + pinEsc(pn.name) + '" aria-label="' + (no ? 'Navn' : 'Name') + '">' +
    '<div class="ai-t">' + deg(ll.lat, 'N') + ' ' + deg(ll.lon, ll.lon < 0 ? 'V' : no ? '\u00d8' : 'E') + ' \u00b7 ' + (kmTrue(S.boat.pos, pn) / NM).toFixed(1).replace('.', no ? ',' : '.') + ' nm</div>' +
    '<div class="pin-b"><button type="button" data-p="go">' + (no ? 'Rute hit' : 'Route here') + '</button><button type="button" data-p="del">' + (no ? 'Slett' : 'Delete') + '</button></div>';
  pinCard.hidden = false; const inp = pinCard.querySelector('input');
  inp.oninput = () => { pn.name = inp.value.slice(0, 28); scheduleStatic(); }; inp.onchange = () => save();
  pinCard.querySelector('[data-p=x]').onclick = () => { PINSEL = null; pinCard.hidden = true; save(); scheduleStatic(); };
  pinCard.querySelector('[data-p=go]').onclick = () => { PINSEL = null; pinCard.hidden = true; save(); addWaypoint({x:pn.x, y:pn.y}); };
  pinCard.querySelector('[data-p=del]').onclick = () => { S.pins = S.pins.filter(q => q.id !== id); PINSEL = null; pinCard.hidden = true; save(); scheduleStatic(); };
  inp.onfocus = () => setTimeout(pinKb, 300); inp.onblur = () => setTimeout(pinKb, 300);
  pinKb();
  if (fresh) setTimeout(() => { try { inp.focus(); inp.select(); } catch (e) {} }, 30);
}
// the on-screen keyboard covered the card at the bottom of the chart (tablet PWA): while it is up, lift the card into the part of
// the screen that is still visible (visualViewport), and let it fall back when the keyboard goes
function pinKb(){
  pinCard.style.transform = '';
  const vv = window.visualViewport; if (pinCard.hidden || !vv || document.activeElement !== pinCard.querySelector('input')) return;
  const r = pinCard.getBoundingClientRect(), bot = vv.offsetTop + vv.height - 8;
  if (r.bottom > bot) pinCard.style.transform = 'translateY(' + Math.round(Math.max(bot - r.bottom, vv.offsetTop + 8 - r.top)) + 'px)';
}
if (window.visualViewport){ visualViewport.addEventListener('resize', pinKb); visualViewport.addEventListener('scroll', pinKb); }

// pointer: pan, pinch, tap
const ptrs = new Map(); let drag = null, pinch = null;
svg.addEventListener('pointerdown', e => {
  // a first finger (isPrimary: no other touch is on the screen) clears what an earlier touch left behind: a lift that never reached
  // the chart (iOS: a system gesture, the app sent away) kept its finger in ptrs, and every new finger was counted as the second, so
  // the chart neither panned nor pinched until the game was started again (tilbakemelding #330, like #277)
  if (e.isPrimary && ptrs.size){ if (drag && drag.wp) routeDragCancel(drag.wp); if (drag && drag.pm) PLANMAP.dragCancel(drag.pm); ptrs.clear(); pinch = null; drag = null; }
  svg.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, {x:e.clientX, y:e.clientY});
  if (ptrs.size === 1){ drag = {sx:e.clientX, sy:e.clientY, cx:view.cx, cy:view.cy, moved:false}; const mp = toMap(e.clientX, e.clientY); drag.set = setGrab(mp); drag.pm = !drag.set && typeof PLANMAP !== 'undefined' ? PLANMAP.grab(mp) : null; drag.wp = drag.set || drag.pm ? null : routeGrab(mp);   // (PLANMAP.grab has nothing to drag since Driftsplan 3, ui/03g-planmap.js)
    // a finger held still sets your own mark: told at the lift by the events' own times, not by a timer, which on a slow frame ran
    // before the lift of a plain tap and turned a waypoint into a mark (tut.py, 06.10.2026)
    drag.t0 = e.timeStamp; drag.pin = !drag.set && !drag.wp && !drag.pm && !SETM; }
  else if (ptrs.size === 2){ const [a, c] = [...ptrs.values()]; pinch = {d:Math.hypot(a.x - c.x, a.y - c.y) || 1, z:view.z}; if (drag){ drag.moved = true; if (drag.wp){ routeDragCancel(drag.wp); drag.wp = null; drag.cx = view.cx; drag.cy = view.cy; } if (drag.pm){ PLANMAP.dragCancel(drag.pm); drag.pm = null; drag.cx = view.cx; drag.cy = view.cy; } } }
});
svg.addEventListener('pointermove', e => {
  if (!ptrs.has(e.pointerId)) return;
  ptrs.set(e.pointerId, {x:e.clientX, y:e.clientY});
  if (ptrs.size === 2 && pinch){ const [a, c] = [...ptrs.values()]; view.z = clamp(pinch.z * Math.hypot(a.x - c.x, a.y - c.y) / pinch.d, ZMIN, ZMAX); applyView(); scheduleStatic(); }
  else if (drag && ptrs.size === 1){
    const dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
    if (drag.set){ drag.moved = true; setAim(toMap(e.clientX, e.clientY)); return; }
    if (drag.pm){ if (drag.pm.moved || Math.hypot(dx, dy) > 5) PLANMAP.dragMove(drag.pm, toMap(e.clientX, e.clientY)); return; }
    if (drag.wp){ if (drag.wp.moved || Math.hypot(dx, dy) > 5) routeDragMove(drag.wp, toMap(e.clientX, e.clientY)); return; }
    if (Math.hypot(dx, dy) > 7) drag.moved = true;
    if (drag.moved){ view.cx = drag.cx - dx / view.px; view.cy = drag.cy - dy / view.px; applyView(); }
  }
});
function ptrUp(e){
  if (drag && drag.set){ ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; if (ptrs.size === 0) drag = null; return; }
  if (drag && drag.pm){ const g = drag.pm; drag.pm = null; ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; if (ptrs.size === 0) drag = null; if (e.type === 'pointerup') PLANMAP.dragEnd(g); else PLANMAP.dragCancel(g); return; }
  if (drag && drag.wp){ const g = drag.wp; drag.wp = null; ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; if (ptrs.size === 0) drag = null; if (e.type === 'pointerup') routeDragEnd(g); else routeDragCancel(g); return; }
  const tap = drag && !drag.moved && ptrs.size === 1 && e.type === 'pointerup';
  ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null;
  if (tap && typeof PLANMAP !== 'undefined' && PLANMAP.isOn()){ PLANMAP.tap(toMap(e.clientX, e.clientY), 16 / view.px); if (ptrs.size === 0) drag = null; return; }   // plan mode: every tap sets or moves the plan's ring (ui/03g-planmap.js)
  if (tap && drag.pin && e.timeStamp - drag.t0 >= PIN_HOLD){ pinAdd(toMap(e.clientX, e.clientY)); if (ptrs.size === 0) drag = null; return; }
  if (tap && SETM){ setAim(toMap(e.clientX, e.clientY)); if (ptrs.size === 0) drag = null; return; }
  if (tap){ const mp = toMap(e.clientX, e.clientY), rr = 16 / view.px; const ph = (S.pins || []).find(q => dist(q, mp) < rr && !(q.until && q.until <= S.t)); if (ph){ pinOpen(ph.id); return; } if (typeof SHARE !== 'undefined' && SHARE.tap(mp, rr)) return; if (typeof PTOW !== 'undefined' && PTOW.tap(mp, rr)) return; const gh = gearHit(mp, rr * 0.8); if (gh){ gearTap(gh); renderDyn(); return; } const jp = JULUI.tap(mp, rr); let hit = null, bd = jp ? dist(jp, mp) : 1e9; for (const n of AISNOW){ const d = dist(n.p, mp); if (d < rr && d < bd){ bd = d; hit = n; } } if (hit && (hit.st === 'port' || hit.v === 0) && PORTS.some(q => dist(q.p, mp) < rr * 1.6)) hit = null; if (hit){ AISSEL = hit.id; renderDyn(); renderAisCard(); return; } const og = !jp && otherGearHit(mp, rr * 0.8); if (og){ otherGearCard(og); return; } if (!jp) tapName(mp, rr); addWaypoint(jp ? {x:jp.x, y:jp.y} : mp, !!jp); }
  if (ptrs.size === 0) drag = null;
  else { const [p] = [...ptrs.values()]; drag = {sx:p.x, sy:p.y, cx:view.cx, cy:view.cy, moved:true}; }
}
svg.addEventListener('pointerup', ptrUp); svg.addEventListener('pointercancel', ptrUp);
svg.addEventListener('wheel', e => {
  e.preventDefault();
  const before = toMap(e.clientX, e.clientY);
  view.z = clamp(view.z * Math.exp(-e.deltaY * 0.0015), ZMIN, ZMAX); applyView();
  const after = toMap(e.clientX, e.clientY);
  view.cx += before.x - after.x; view.cy += before.y - after.y; applyView(); scheduleStatic();
}, {passive:false});
if ($('zin')) $('zin').onclick = () => { if (G3.isActive()) return G3.zoom(1 / 1.4); view.z = clamp(view.z * 1.4, ZMIN, ZMAX); applyView(); scheduleStatic(); };
if ($('zout')) $('zout').onclick = () => { if (G3.isActive()) return G3.zoom(1.4); view.z = clamp(view.z / 1.4, ZMIN, ZMAX); applyView(); scheduleStatic(); };
$('zboat').onclick = () => { if (G3.isActive()) return G3.reset(); view.cx = S.boat.pos.x; view.cy = S.boat.pos.y; applyView(); scheduleStatic(); };
window.addEventListener('resize', () => { if (!S) return; applyView(); scheduleStatic(); });   // (not before the game is read: the sign-in gate can be turned)
// the page never zooms (#78): iOS lets a pinch zoom the page whatever the viewport says, and a zoomed page left the buttons dead in
// portrait and the chart gone after a turn to landscape. The pinch on the chart and in 3D is the game's own (pointer events, untouched);
// the browser's is stopped, and a page that got zoomed anyway is set back when the phone turns. iOS gives the new size late, so the
// layout is done again a moment after the turn.
for (const ev of ['gesturestart', 'gesturechange', 'gestureend']) document.addEventListener(ev, e => e.preventDefault(), {passive:false});
function unzoom(){ const vv = window.visualViewport, m = document.querySelector('meta[name=viewport]'); if (!vv || !m || vv.scale <= 1.01) return;
  const c = m.getAttribute('content'); m.setAttribute('content', c + ', minimum-scale=1'); setTimeout(() => m.setAttribute('content', c), 50); }
// a browser set to force zoom (Samsung Internet, Chrome on Android) pinches the page whatever the viewport and `touch-action` say, and
// unzoom() cannot set it back: two fingers on the chart or in 3D are kept from it (tilbakemelding #2179). A page zoomed already keeps the
// browser's pinch, which is the only way back out.
for (const id of ['map', 'gl']) for (const ev of ['touchstart', 'touchmove']) $(id).addEventListener(ev, e => {
  const vv = window.visualViewport; if (e.touches.length > 1 && e.cancelable && !(vv && vv.scale > 1.01)) e.preventDefault(); }, {passive:false});
window.addEventListener('orientationchange', () => { unzoom(); setTimeout(() => window.dispatchEvent(new Event('resize')), 350); });
if (window.visualViewport) visualViewport.addEventListener('resize', () => { if (visualViewport.scale > 1.01) unzoom(); });

// a port tapped on its name in the chart (drawn right of the point from PLACE_Z, as renderStatic places it), when no place nearer took
// the tap (spilltest 2: a tap on the name of the harbour you set out from gave «Det er land»)
function portByLabel(pt){
  if (view.z < PLACE_Z) return null; const u = 1 / view.px;
  for (const p of PORTS){ const nm = portLabel(p); if (pt.x >= p.p.x + 8 * u && pt.x <= p.p.x + 10 * u + nm.length * 7.5 * u && pt.y >= p.p.y - 9 * u && pt.y <= p.p.y + 6 * u) return p; }
  return null;
}
// (exact: the point itself, never a harbour near it on a chart far out: Santa's parcels, steg 296)
function addWaypoint(pt, exact){
  const b = S.boat;
  if (!tutAllow('waypoint')) return;
  if (LEIA_ARM){ if (exact && 22 / view.px > 3.5){ view.z *= 22 / view.px / 3.5; view.cx = pt.x; view.cy = pt.y; applyView(); scheduleStatic(); } leiaTo(pt); return; }   // (Autonav takes a harbour within 22 px: near enough in, none is, for a parcel lies 4 km from them all)
  if (!['port', 'idle'].includes(b.status) && !(b.status === 'fishing' && !S.plan)){ toast(t('cant_plan')); return; }   // (fishing with no plan: the route for after it can be drawn, Discord 12.12.2026)
  if (S.draft.length && S.draft[S.draft.length - 1].port){ toast(t('ends_port')); return; }
  const r = 22 / view.px; let near = null, bd = 1e9;
  const ownT = view.z < PLACE_Z ? placeOwnIds() : null;
  for (const p of PORTS){ if (ownT && !ownT.has(p.id)) continue; const d = dist(p.p, pt); if (d < r && d < bd){ bd = d; near = p; } }   // (only the places the chart shows)
  // a rorbu's quay (07d-rorbu.js), when the chart is close enough to show its name and not in «Første tur» (a tap in the field's ring
  // went to a rorbu by it)
  let sillR = null;   // (a rorbu the boat does not get out from at any tide, SITE_SILL: not a place to go; a tap on its shore says why)
  if (view.z >= 2 && !tutOn() && siteFits(S.boat.type)) for (const R of rorbuSites(pt, r + 0.05)){ const d = dist(R.p, pt); if (d < r && d < bd){ if (!siteFits(S.boat.type, R.id)){ sillR = sillR || R; continue; } bd = d; near = R; } }
  // a harbour of the coast's packs: the route ends at a free berth there (07e-havn.js), when no place of the game is nearer
  if (view.z >= 2 && !tutOn() && !near){ const B = havnTapNear(pt, r); if (B) near = B; }
  // Father's naust: a route can end there (you sail to it; 07c-naust.js naustTarget), not in «Første tur», whose way in goes to the
  // plant's quay (tilbakemelding #439: where the plant is the home harbour, a tap by the naust ended the first landing at the naust)
  if (exact) near = sillR = null;
  const nt = tutOn() || exact ? null : naustTarget(pt, r), atN = b.status === 'port' && berthKind(b) === 'naust';
  if (!near && !nt && !exact) near = portByLabel(pt);
  // (an ocean vessel is not sent to a place that does not take her, by its quay or by the way in, 06b-coastports.js placeWhy: a
  // point of the route set by hand on the place is refused with the reason, as Autonav's tap is, ui/03b-route.js leiaTo. Before
  // 28.11.2026 only Autonav's tap asked, and a route drawn by hand ended at any quay)
  if (near && !nt && (near.mottak || near.havOnly || near.sted || SJO.on) && placeNei(near, b.type)) return;
  if (nt && atN && !S.draft.length){ toast(t('already_here')); return; }
  if (!nt && near && draftPort() === near.id && !S.draft.length && !atN){ toast(t('already_here')); return; }
  // (a tap by one of the coast's harbours, shut to the players: says why, and a tap on its water is a point of the route as before)
  if (!near && !nt && view.z >= 2 && havnShutAt(pt)){ HJQ.toastHvorfor(S.lang === 'en' ? HAVN_WHY[1] : HAVN_WHY[0], 'autonav'); if (isLandUI(pt)) return; }
  if (!near && !nt && sillR && isLandUI(pt)){ const why = siteWhy(S.boat.type, sillR.id); HJQ.toastHvorfor(S.lang === 'en' ? why[1] : why[0], 'autonav'); return; }   // («Hvorfor?», OV5: the same refusals as Autonav's, ui/03b-route.js)
  if (!near && !nt && isLandUI(pt)){ toast(t('on_land')); return; }
  draftEdit(() => {
    const wp = (q, auto) => S.draft.push({x:q.x, y:q.y, port:null, fish:0, auto});
    // out of the harbour first, the way the boats go, when the first leg would cut across a breakwater or a point
    if (!S.draft.length && draftPort() && !(nt && draftPort() === nt.port)) exitWps(portById(draftPort()), nt || (near ? near.p : pt)).forEach(q => wp(q, 'out'));
    if (nt) S.draft.push({x:nt.x, y:nt.y, port:nt.port, berth:'naust', fish:0});
    else if (near){
      const prev = S.draft.length ? S.draft[S.draft.length - 1] : draftOrigin();
      entryWps(near, prev).forEach(q => wp(q, 'in'));
      S.draft.push({x:near.p.x, y:near.p.y, port:near.id, fish:0});
      if (window.innerWidth <= 700) document.body.classList.add('drawer');
    } else S.draft.push({x:pt.x, y:pt.y, port:null, fish:0});
  });
  if (tab !== 'route') setTab('route'); else panelDirty = true;
  renderDyn(); renderRouteTools();
}
$('rUndo').onclick = () => routeUndoRedo(false);
$('rClear').onclick = () => { if (canEditDraft() && S.draft.length) draftEdit(() => { S.draft = []; }); };   // deletes the route made (the draft)
$('rAuto').onclick = () => leiaArm(!LEIA_ARM);
$('rPlay').onclick = () => routePlay();
$('rRedo').onclick = () => routeUndoRedo(true);

