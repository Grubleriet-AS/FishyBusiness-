// ---------- the heat map on the chart plotter (cells: core/12-heat.js) ----------
// A canvas between the depth chart (#chartcv) and the vector chart (svg#map): land, coast, contours, names, route and boat lie
// crisply on top, so the heat never covers land. Only the fish shows (the user's wish 02.10.2026): no disk or ring for the range,
// and the colours run from clear where there is next to no fish (the chart's white) through blue and green to red where it is densest,
// on a log scale (the simple sounder shows four steps), over the afterglow of what the boat has passed. The player never sees a
// number for the fish: the map shows where it is dense, not how much a boat would take. Nothing here runs at load except making
// the canvas, and other files call heatPaint() only through window.heatReady, so the `let`s below are always set up first.
const heatCv = document.createElement('canvas'); heatCv.id = 'heatcv'; svg.parentNode.insertBefore(heatCv, svg);
const HEATPAL = (() => {
  // 256 colours: index 0 is under 3 kg/h (nothing), then a log ramp from 4.5 to 150 kg/h (HEAT_TOP)
  // five steps as an echo sounder (Jonas 05.10.2026: «hvit, blått, grønt, gult, rødt», and «første trinn må være hvit, eller så blir
  // hele ekkoloddringen farget»): clear under 10 kg/h, so the chart's white shows, then blue, green, yellow and red from the steps in
  // HEAT_STEPS; the better sounders blend between them, the simple one shows the steps as they are
  const T0 = Math.log(10 / 4.5) / Math.log(150 / 4.5);   // where 10 kg/h, the first step (HEAT_STEPS, set below), sits on the scale
  // each colour pure where its step begins (10, 20, 40 and 80 kg/h sit at 0.23, 0.43, 0.62 and 0.82 on the scale)
  const stops = [[0.26, [38, 104, 232]], [0.43, [22, 178, 70]], [0.63, [244, 204, 28]], [0.83, [214, 22, 30]], [1, [170, 10, 22]]], out = new Uint8ClampedArray(256 * 4);
  for (let i = 1; i < 256; i++){
    const t = (i - 1) / 254, k = i * 4; let j = 0; while (j < stops.length - 2 && t > stops[j + 1][0]) j++;
    const [ta, a] = stops[j], [tb, c] = stops[j + 1], u = Math.min(1, Math.max(0, (t - ta) / (tb - ta)));
    for (let q = 0; q < 3; q++) out[k + q] = a[q] + (c[q] - a[q]) * u;
    out[k + 3] = 255 * Math.min(1, Math.max(0, (t - T0 + 0.02) / 0.06));   // white under the first step, a soft edge, then solid
  }
  out[7] = 0;   // the faintest trace: clear
  return out;
})();
// the scale's top, the steps (kg/h) where blue, green, yellow and red begin (under the first: white), and where on the colours each
// step of the simple sounder sits
const HEAT_TOP = 150, HEAT_STEPS = [10, 20, 40, 80], HEAT_STEP_POS = [0.27, 0.43, 0.63, 0.83];
function heatIndex(v, steps){
  if (!(v >= 3)) return 0;
  if (v < 4.5) return 1;   // the faint edge of anything worth a look
  // the simple sounder: white, blue, green, yellow and red (Jonas 05.10.2026)
  if (steps){ if (v < HEAT_STEPS[0]) return 0; let s = 0; for (let i = 0; i < HEAT_STEPS.length; i++) if (v >= HEAT_STEPS[i]) s = i; return 1 + Math.round(HEAT_STEP_POS[s] * 254); }
  return 1 + Math.round(heatPos(v) * 254);
}
// the cells as one small picture, one pixel a cell, with the afterglow faded in its alpha; rebuilt when the cells, the species or
// the game minute change
const HP = {rev:-1, t:-1, sp:'', tier:'', off:document.createElement('canvas'), ix0:0, iy0:0, w:0, h:0, last:0, box:''};
function heatImage(){
  const sp = heatSpecies(), tier = HEATC.tier;
  if (HP.rev === HEATC.rev && HP.t === S.t && HP.sp === sp && HP.tier === tier) return HP.w > 0;
  HP.rev = HEATC.rev; HP.t = S.t; HP.sp = sp; HP.tier = tier;
  const cs = HEATC.cs; let ix0 = 1e9, iy0 = 1e9, ix1 = -1e9, iy1 = -1e9;
  for (const c of HEATC.cells.values()){ if (!c.v) continue; const ix = Math.floor(c.x / cs), iy = Math.floor(c.y / cs); if (ix < ix0) ix0 = ix; if (iy < iy0) iy0 = iy; if (ix > ix1) ix1 = ix; if (iy > iy1) iy1 = iy; }
  if (ix1 < ix0){ HP.w = 0; return false; }
  const w = ix1 - ix0 + 1, h = iy1 - iy0 + 1, off = HP.off; if (off.width !== w) off.width = w; if (off.height !== h) off.height = h;
  const g = off.getContext('2d'), img = g.createImageData(w, h), d = img.data, steps = tier === 'basic';
  for (const c of HEATC.cells.values()){
    if (!c.v) continue;
    // the edge: full from the middle out to 55 % of the radius, then softly out to nothing at the ring (the user's wish 02.10.2026)
    const age = S.t - c.seen, e = Math.min(1, Math.max(0, (1 - c.near) / 0.45)), fade = (age <= 0 ? 1 : 0.6 * Math.max(0, 1 - age / HEAT.glow)) * e * e * (3 - 2 * e); if (fade <= 0) continue;
    const i = heatIndex(heatShown(c.v, sp), steps); if (!i) continue;
    const k = ((Math.floor(c.y / cs) - iy0) * w + Math.floor(c.x / cs) - ix0) * 4;
    d[k] = HEATPAL[i * 4]; d[k + 1] = HEATPAL[i * 4 + 1]; d[k + 2] = HEATPAL[i * 4 + 2]; d[k + 3] = HEATPAL[i * 4 + 3] * fade;
  }
  g.putImageData(img, 0, 0); HP.ix0 = ix0; HP.iy0 = iy0; HP.w = w; HP.h = h;
  return true;
}
function heatPaint(force){
  if (!window.heatReady) return;
  const on2d = document.body.classList.contains('vplot') && !G3.isActive(), tier = heatTier(), b = S.boat;
  const show = on2d && tier && b.status !== 'port' && DEPTH;
  heatBox(on2d && tier);
  const ctx = heatCv.getContext('2d');
  if (!show){ if (heatCv.width) ctx.clearRect(0, 0, heatCv.width, heatCv.height); heatCv.dataset.on = ''; return; }
  const r = svg.getBoundingClientRect(), mr = svg.parentNode.getBoundingClientRect(); if (!r.width || !r.height) return;
  heatCv.style.left = (r.left - mr.left) + 'px'; heatCv.style.top = (r.top - mr.top) + 'px'; heatCv.style.width = r.width + 'px'; heatCv.style.height = r.height + 'px';
  const dpr = Math.min(2, window.devicePixelRatio || 1), W = Math.max(2, Math.round(r.width * dpr)), H = Math.max(2, Math.round(r.height * dpr));
  if (heatCv.width !== W) heatCv.width = W; if (heatCv.height !== H) heatCv.height = H;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H);
  const hh = MAP_H / view.z, ww = hh * (r.width / r.height), x0 = view.cx - ww / 2, y0 = view.cy - hh / 2, k = W / ww;   // screen pixels a km
  const X = x => (x - x0) * k, Y = y => (y - y0) * k, T = HEAT.tiers[tier], pose = livePose(), cx = X(pose.p.x), cy = Y(pose.p.y), rad = T.r * k;
  if (heatImage()){
    // softened, so the fish fades out towards the ring's edge instead of stopping at the cells' hard border (the user's wish 02.10.2026)
    const cs = HEATC.cs, bl = Math.max(2, rad * 0.05), c = cs * k, CPX = tier === 'basic' ? 24 : 12; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    // The smaller basic disk has hard colour steps. Keep more samples across those edges (#1420).
    // zoomed far in a cell is hundreds of pixels and the blur as wide, painted again at every move (tilbakemelding #1420: the chart
    // froze when zoomed out and in while fishing; the sonar at ZMAX took 0.4 s a paint on a PC): over CPX pixels a cell the picture is
    // blurred once at CPX pixels a cell, with a margin for the blur, kept until the cells change, and scaled up. The blur is the same
    // share of a cell either way, so it looks the same
    if (c > CPX){ const f = CPX / c, m = Math.ceil(3 * bl * f), key = [HP.rev, HP.t, HP.sp, HP.tier, (bl * f).toFixed(2)].join('|'), bc = HP.big || (HP.big = document.createElement('canvas'));
      if (HP.bk !== key){ HP.bk = key; bc.width = HP.w * CPX + 2 * m; bc.height = HP.h * CPX + 2 * m; const g = bc.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
        g.filter = 'blur(' + (bl * f).toFixed(2) + 'px)'; g.drawImage(HP.off, m, m, HP.w * CPX, HP.h * CPX); g.filter = 'none'; }
      // At eightfold magnification and above, interpolate the already softened sonar image directly.
      // Retain high-quality sampling for the sharp steps of the basic sounder and at smaller scales.
      if (tier === 'sonar' && f <= 1 / 8) ctx.imageSmoothingQuality = 'low';
      ctx.drawImage(bc, X(HP.ix0 * cs) - m / f, Y(HP.iy0 * cs) - m / f, bc.width / f, bc.height / f); }
    else { ctx.filter = 'blur(' + bl.toFixed(1) + 'px)'; ctx.drawImage(HP.off, X(HP.ix0 * cs), Y(HP.iy0 * cs), HP.w * c, HP.h * c); ctx.filter = 'none'; }
  }
  heatCv.dataset.on = tier; heatCv.dataset.r = (rad / dpr).toFixed(1);
}
// the same heat on the skiff's console screen in 3D (view3d.js paintPlotter) and the little chart: g its 2D context, p the boat (km), (ox, oy) the boat
// on the screen, k pixels a km; plain: no blur (over the 3D view a canvas filter costs a software GPU dearly; the cells' own edge fade
// and the smoothing are enough on a small screen)
function heatDrawInto(g, p, ox, oy, k, plain){
  const tier = heatTier(); if (!tier || S.boat.status === 'port' || !DEPTH) return;
  if (heatImage()){ const cs = HEATC.cs, sm = g.imageSmoothingEnabled, rad = HEAT.tiers[tier].r * k; g.imageSmoothingEnabled = true; if (!plain) g.filter = 'blur(' + Math.max(1.5, rad * 0.05).toFixed(1) + 'px)'; g.drawImage(HP.off, (HP.ix0 * cs - p.x) * k + ox, (HP.iy0 * cs - p.y) * k + oy, HP.w * cs * k, HP.h * cs * k); if (!plain) g.filter = 'none'; g.imageSmoothingEnabled = sm; }
}

// ---------- the box with the instrument, its range, the species and the scale ----------
const COMPASS = {no:['N', 'NØ', 'Ø', 'SØ', 'S', 'SV', 'V', 'NV'], en:['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']};
const compassOf = a => COMPASS[S.lang === 'no' ? 'no' : 'en'][Math.round((((a * 180 / Math.PI) % 360) + 360) % 360 / 45) % 8];
const SPNAME = new Proxy({all:['all fisk', 'all fish']}, {get:(o, k) => o[k] || (SPECIES[k] ? [SPECIES[k].no.toLowerCase(), SPECIES[k].en.toLowerCase()] : o.all)});   // the picker's names, from the species
// what the box says besides the scale: never a number for the fish, only the guide's promise and where the schools are heading
function heatReadout(){
  const L = (no, en) => S.lang === 'no' ? no : en;
  if (S.boat.status === 'port') return '<p class="hr-note">' + t('echo_off') + '</p>';
  let h = '';
  if (S.tut && S.tut.catch) h += '<p class="hr-note">' + L('Første tur: full last er garantert.', 'First trip: a full hold is guaranteed.') + '</p>';
  if (HEATC.tier === 'sonar' && !(SPECIES[heatSpecies()] || {}).shell){ const sp = heatSpecies(), s2 = sp === 'all' ? 'torsk' : sp, nm = {torsk:['Torskestimene', 'The cod schools'], hyse:['Hysestimene', 'The haddock schools'], sei:['Seistimene', 'The saithe schools'], blakveite:['Blåkveita', 'The Greenland halibut']}[s2] || [SPECIES[s2].no.replace(/^./, c => c.toUpperCase()) + 'stimene', 'The ' + SPECIES[s2].en.toLowerCase() + ' schools'];
    h += '<p class="hr-note">' + nm[S.lang === 'no' ? 0 : 1] + L(' trekker mot ', ' are heading ') + compassOf(schoolDrift(s2, S.boat.pos, S.t / 60).a) + '.</p>'; }
  return h;
}
// the warning where the boat lies still or fishes (core/05-vessels.js tiHere, tiWarn): [no, en] or null; not while she sails or lies in port
function heatTi(){ const b = S.boat; if (b.status !== 'idle' && b.status !== 'fishing') return null; return tiWarn(tiHere(b.pos, S.t / 60)); }
// where a value sits on the scale (0–1), and the scale as a CSS gradient in the same colours as the map
const heatPos = v => clamp(Math.log(v / 4.5) / Math.log(HEAT_TOP / 4.5), 0, 1);
function heatBar(steps){
  const col = i => 'rgba(' + HEATPAL[i * 4] + ',' + HEATPAL[i * 4 + 1] + ',' + HEATPAL[i * 4 + 2] + ',' + (HEATPAL[i * 4 + 3] / 255).toFixed(2) + ')';
  // white first, as the chart where there is little or no fish (Jonas 05.10.2026), then the steps or the colours as they blend
  const w0 = (heatPos(HEAT_STEPS[0]) * 100).toFixed(1) + '%', white = '#ffffff 0%,#ffffff ' + w0;
  if (steps){ const st = HEAT_STEPS.map((v, i) => [heatPos(v), heatPos(HEAT_STEPS[i + 1] || HEAT_TOP), col(heatIndex(v, true)).replace(/,[\d.]+\)$/, ',1)')]); return 'linear-gradient(90deg,' + white + ',' + st.map(([a, c, k]) => k + ' ' + (a * 100).toFixed(1) + '%,' + k + ' ' + (c * 100).toFixed(1) + '%').join(',') + ')'; }
  return 'linear-gradient(90deg,' + white + ',' + [0.27, 0.43, 0.63, 0.83, 1].map(f => col(1 + Math.round(f * 254)).replace(/,[\d.]+\)$/, ',1)') + ' ' + (f * 100).toFixed(1) + '%').join(',') + ')';
}
// the echo sounder's field in the chart plotter's top bar (the user's wish 02.10.2026): its name and range, the scale from clear to
// red over the sea's colour, and the species button; what it says besides (heatReadout) is its tooltip and under «Innstillinger»
function heatBox(on){
  const el = $('heatBox'); if (!el) return;
  if (!on){ if (!el.hidden) el.hidden = true; HP.menu = false; return; }
  // (steg 162: where a catch now would be taken on purpose over the quota, the field says so in words, whatever the sounder can tell apart)
  const tw = heatTi();
  const now = performance.now(), tier = heatTier(), sp = heatSpecies(), key = [tier, sp, S.lang, S.boat.status, HP.menu ? 1 : 0, tw ? tw[0] : ''].join('|');
  if (!el.hidden && key === HP.box && now - HP.last < 1000) return; HP.last = now; HP.box = key; el.hidden = false;
  const L = (no, en) => S.lang === 'no' ? no : en, pick = HEAT.tiers[tier].pick, nm = k => SPNAME[k][S.lang === 'no' ? 0 : 1].replace(/^./, c => c.toUpperCase());
  const title = tier === 'sonar' ? L('Sonar', 'Sonar') : tier === 'chirp' ? L('CHIRP-ekkolodd', 'CHIRP echo sounder') : L('Ekkolodd', 'Echo sounder');
  const range = fmt(HEAT.tiers[tier].r * 2 / NM, 1) + ' nm';
  // the box shows the scale and the species, never a number for the fish (Jonas 09.10.2026: «Den skal ikke vise estimert fangstrate»);
  // the species button opens a small list to pick from
  el.innerHTML = '<small>' + title.toUpperCase() + ' · ' + range + '</small><span class="hb-row"><span class="hb-lab">' + L('lite', 'few') + '</span><span class="hb-bar" style="background-image:' + heatBar(tier === 'basic') + '"></span><span class="hb-lab">' + L('mye fisk', 'lots of fish') + '</span>' +
    (pick ? '<button type="button" class="hb-sp" data-hm="1" aria-expanded="' + !!HP.menu + '">' + nm(sp) + ' ' + (HP.menu ? '▴' : '▾') + '</button>' : '') + '</span>' +
    // (the note, 07.12.2026: a player read white as «null sei» and landed 248 kg of it; each species is drawn against its own level,
    // HEATSC in core/12-heat.js, and white is the scale's «lite», not an empty sea)
    (pick && HP.menu ? '<div class="hb-menu"><p class="hb-note">' + L('Hver art vises mot sitt eget nivå. Hvitt betyr lite fisk, ikke tomt.', 'Each species is shown against its own level. White means little fish, not none.') + '</p>' + ['all'].concat(HEAT.sp).map(k => '<button type="button" data-act="hsp" data-s="' + k + '"' + (k === sp ? ' class="on"' : '') + '>' + nm(k) + '</button>').join('') + '</div>' : '') +
    (tw && !HP.menu ? '<p class="hb-ti" role="status">' + L(tw[0], tw[1]) + '</p>' : '');
  el.title = '';
}
$('heatBox').addEventListener('click', e => {
  if (e.target.closest('[data-hm]')){ HP.menu = !HP.menu; HP.box = ''; heatBox(true); return; }
  const el = e.target.closest('[data-act]'); if (el && !el.disabled){ HP.menu = false; HP.box = ''; doAct(el); heatBox(true); } });
hooks.onHeat = () => heatPaint();
window.heatReady = true;
