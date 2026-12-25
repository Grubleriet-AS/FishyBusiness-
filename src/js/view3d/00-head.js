'use strict';
// ===== 3D VIEW (plain WebGL, no dependencies) =====
const G3 = (() => {
  const wrap = document.getElementById('mapwrap'), canvas = document.getElementById('gl'), labelsEl = document.getElementById('labels');
  let gl = null, ready = false, failed = false, active = false, raf = 0, lastF = 0;
  let PL, PS, PSF, PK, PP, SST_VS = false, SSDUMMY = null, SEADBG = false;
  let TERR, STAT, BOATM, CAPM, RODM, FLAGM, SKYQ, PATCH, FARQ, DYNP, DYNA;
  const GLN = {b:0, t:0, t0:0, hid:0, vis:0};   // the GPU's buffers and textures alive, when the view began, when the page was last hidden and shown
  const glDiag = () => { const now = Date.now(), m = performance.memory;
    return (document.hidden ? 'skjult' : 'synlig') + (GLN.hid ? ', sist skjult for ' + Math.round((now - GLN.hid) / 1000) + ' s siden' + (GLN.vis > GLN.hid ? ' i ' + Math.round((GLN.vis - GLN.hid) / 1000) + ' s' : '') : ', ikke skjult') +
      ', 3D i ' + Math.round((performance.now() - GLN.t0) / 60000) + ' min, buffere ' + GLN.b + ', teksturer ' + GLN.t + ', nivå ' + QUAL.lvl + (QM.cap < 3 ? ' (tak ' + QM.cap + ' etter ' + QM.last + ')' : '') + ', biter ' + CH.size + (m ? ', JS ' + Math.round(m.usedJSHeapSize / 1048576) + ' MB' : ''); };
  let HG = null, NEARM = null, MIDM = null, FINEM = null, loading = false, LIGHTS = [], snowNow = null, grassAt = null;   // the snow line in use (m; below 0 in winter), null before the first frame
  // Quality (phase K8 of the coast plan): 0 low, 1 medium, 2 high, 3 ultra (Jonas 05.10.2026: «en ultra grafikk setting ... finne ut
  // hvor grensa ligger for flagship-modeller»; only where 32-bit indices are there: UINT; when chosen, and since F1 of the boat models
  // also by auto on a device that measures fast enough: qualTick).
  // 'auto' (the setting S.settings.q3d) steps down a level when the
  // frames have been slower than 28 a second for 4 s, and up when faster than 50 for 12 s, but not back up to a level it left within
  // the last two minutes. «#qfix» in the address (the tests) keeps it at high. Per level: the drawing's pixels (dpr), the near
  // terrain's reach, the terrain's shadows, the full sea shader beyond the wave patch, and the spray in the air.
  // Ultra: the screen's own pixels (up to 3 a CSS pixel), the near terrain 9-18 km at 384 points a side (256 below) with a land mask
  // of 4096 (2048), the fine ground 2.7 m apart, the middle terrain denser, the far terrain 160 km wide at 511 points (100 km at 255),
  // the camera's far plane at 260 km (170) and the clearest air 90 km (50), the sea's wave patch 2 m apart (4 m below), buildings and
  // trees out to 2.2 km (1.3 km), the plants, the naust and the boats in full 1.8 times further out, and the meshes and the shadows
  // given twice the time a frame.
  // the measuring run for the boat models (docs/planer/grafikk-batmodeller.md F0, 30.10.2026): your boat drawn k times over (the same
  // outline, k times the vertex work, as a k times finer model would give) and n more of her round about at today's detail, as the other
  // boats in a harbour (Jonas 30.10.2026: the NPC boats need not have the detail of the boats players steer); the frame
  // times of each set-up are summed in the frame loop (24-cinema.js) and the run (G3.bench, 25-controls.js) shows them in a table
  const BENCH = {on:false, k:1, n:0, rec:false, sum:0, cnt:0, slow:0, tris:0};
  // the profile (#prof, docs/planer/grafikk-batmodeller.md F1, 30.10.2026): where a frame's time goes, the main thread's per part of the
  // frame against the GPU's (EXT_disjoint_timer_query where the browser has it), and what the frame costs with one part left out at a
  // time or at another pixel density (G3.prof, 25-controls.js); PMK(k) marks where part k of the frame begins (24-cinema.js), and does
  // nothing while it is off. skip: the parts left out ({all, terr, sea, trees, boats}), dpr: the drawing's pixels a CSS pixel (9 = the
  // screen's own), sync: read a pixel back at each mark (the GPU's time per part where there is no timer), wait: read one back at the end
  const PROF = {on:false, rec:false, skip:{}, dpr:0, sync:false, wait:false, acc:null, cur:null, t0:0, f0:0};
  const PMK = k => { if (PROF.on) profMark(k); };
  // Low also draws at most px0 pixels (about 1920 x 1080) and lets the browser stretch them, so a big desktop screen on a weak GPU
  // gets the frames back (Iris Xe on 3440 x 1440 held 17 a second at low, 5 million pixels a frame); smaller screens are untouched.
  const GLMEM = {b:0, t:0};   // (the GPU's bytes of ours, 18-setup.js initGL: buffers and textures, for the crash report)
  const QUAL = {lvl:2, capT:0, fix:/qfix/.test(location.hash), dpr:[1, 1.25, 1.5, 3], px0:2.1e6, near:[[3000, 6000], [6000, 12000], [6000, 12000], [9000, 18000]],
    nearN:[256, 256, 256, 384], midN:[256, 256, 256, 384], farN:[255, 255, 255, 511], chunkR:[1300, 1300, 1300, 2200], lodK:[1, 1, 1, 1.8],
    // your boat's versions by her length in the drawing's pixels (F1, 30.10.2026, 19-wildlife-npc.js ownTier): near over the first, middle over
    // the second, far under it; ultra keeps the near one 1.8 times further out, like everything else there
    blod:[[300, 75], [270, 68], [240, 60], [135, 34]]};
  // Low on a big screen that still cannot keep up: fewer pixels, a step at a time (tilbakemelding #112 and #113, 04.11.2026: an iMac
  // with a Radeon HD 6970M held 21 frames a second on High and 26 on Low at 1868 x 1251, since Low drew nearly as many pixels). Only
  // at the lowest level and under px0, so nothing changes where the frames are there. Each step is a trial: if the frame rate does not
  // rise by 8 % within 6 s, the pixels were not what held it back (the processor or the driver), the step is taken back and no more
  // are tried this session. pxK goes back up a step after 10 s well over 45 frames a second.
  QUAL.pxK = 1; QUAL.pxMin = 0.5;
  // the player's own graphics settings (Jonas 16.11.2026: «godt med grafikk-innstillinger slik at spillere kan prøve å justere selv og
  // kanskje finne ut hva som er best på deres enhet»; Innstillinger → Grafikk, ui/phone/05-rigg-innst-admin.js): kept per device in
  // localStorage, not in the shared save, since a tablet and a phone want different ones, and read before the save is. Live: res (the
  // share of the level's pixels, 0.5–1), fps (a cap on the frames a second, 0 none; it saves the battery), dist (how far out buildings and
  // harbours are drawn in full detail), shadow. After «Bruk» (the 3D view starts again): off.trees, off.life, off.foam, off.fft, off.shore,
  // off.sun, as the tests' #trees0 and its kin
  const PGFX_KEY = 'kystfiske_gfx';
  const PGFX = (() => { let g = {}; try { g = JSON.parse(localStorage.getItem(PGFX_KEY) || '{}') || {}; } catch (e){}
    return Object.assign({res:1, fps:0, dist:1, shadow:true}, g, {off:Object.assign({}, g.off || {})}); })();
  const PGF = {last:0};
  const PXS = {bad:0, good:0, tryAt:0, fps0:0, prev:1, no:false};
  function pxTick(dt, fps, now){
    if (QUAL.lvl !== 0 || QUAL.fix || !fps) { PXS.bad = PXS.good = 0; PXS.tryAt = 0; return; }   // (a trial left off Low is not judged later against another frame rate)
    if (PXS.tryAt){ if (now - PXS.tryAt < 6000) return; if (fps < PXS.fps0 * 1.08){ QUAL.pxK = PXS.prev; PXS.no = true; } PXS.tryAt = 0; PXS.bad = PXS.good = 0; return; }
    if (fps < 26){ PXS.bad += dt; PXS.good = 0; if (PXS.bad > 5 && !PXS.no && QUAL.pxK > QUAL.pxMin){ PXS.prev = QUAL.pxK; QUAL.pxK = Math.max(QUAL.pxMin, QUAL.pxK * 0.75); PXS.fps0 = fps; PXS.tryAt = now; PXS.bad = 0; } }
    else if (fps > 45){ PXS.good += dt; PXS.bad = 0; if (PXS.good > 10 && QUAL.pxK < 1){ QUAL.pxK = Math.min(1, QUAL.pxK / 0.75); PXS.good = 0; } }
    else PXS.bad = PXS.good = 0;
  }
  // Then your boat's model: a big ship's near version is 150,000-223,000 triangles (the ocean fleet, 24.12.2026) and is drawn however low the
  // level is as long as she fills the picture. Where the pixels were not what held Low back, or are down at the floor, and the frame rate is
  // still under 26 for 5 s, she wears her middle version (lodm, at most 40,000) close up too, as others see her. A trial like the pixels':
  // not 8 % faster within 6 s, and the near one is back and is not tried again for this boat. A boat with no middle version is light enough.
  // want: she would be drawn near now, and has a middle version (19-wildlife-npc.js ownTier)
  const OMID = {on:false, no:false, tryAt:0, fps0:0, bad:0, want:false, t:''};
  function midTick(dt, fps, now){
    if (QUAL.lvl !== 0 || QUAL.fix || !fps || !OMID.want || SHOW){ if (OMID.tryAt) OMID.on = false; OMID.bad = 0; OMID.tryAt = 0; return; }   // (a trial cut short is not judged; in the showroom it is not her that is drawn)
    if (OMID.tryAt){ if (now - OMID.tryAt < 6000) return; if (fps < OMID.fps0 * 1.08){ OMID.on = false; OMID.no = true; } OMID.tryAt = 0; OMID.bad = 0; return; }
    if (OMID.on || OMID.no || PXS.tryAt || !(PXS.no || QUAL.pxK <= QUAL.pxMin) || fps >= 26){ OMID.bad = 0; return; }
    OMID.bad += dt; if (OMID.bad > 5){ OMID.on = true; OMID.fps0 = fps; OMID.tryAt = now; OMID.bad = 0; }
  }
  let UINT = false;
  function qualSet(){ const v = S.settings.q3d || 'auto'; if (QUAL.fix) QUAL.lvl = 2; else if (v !== 'auto') QUAL.lvl = v === 'ultra' && !UINT && gl ? 2 : {low:0, mid:1, high:2, ultra:3}[v]; return v; }
  // one frame's step of the automatic quality (dt s, fps the frame rate); returns the level
  // ultra by the measured frame time (docs/planer/grafikk-batmodeller.md F1, valg 2 A, 30.10.2026; before, ultra came only when chosen):
  // 'auto' tries it on a device with 32-bit indices that has drawn high at over 80 frames a second for 20 s (over 55 once ultra has held
  // there); it goes back to high after 3 s under AQ_LO (45 before 16.12.2026), and the device remembers how it went (ULTRA_KEY, for this version of the levels:
  // ULTRA_VER), so it does not go up and down. QUAL.autoU false keeps auto from it.
  const ULTRA_KEY = 'dsb_ultra', ULTRA_VER = 'a', QU = {good:0, bad:0, held:0, st:null};
  const ultraSt = () => { if (QU.st === null){ QU.st = ''; try { const v = localStorage.getItem(ULTRA_KEY) || ''; if (v.endsWith(':' + ULTRA_VER)) QU.st = v.split(':')[0]; } catch (e){} } return QU.st; };
  const ultraSet = v => { QU.st = v; try { localStorage.setItem(ULTRA_KEY, v + ':' + ULTRA_VER); } catch (e){} };
  QUAL.autoU = true;
  // The level a device has shown it cannot hold (Jonas 04.11.2026: «3d nivå skal senkes automatisk om det må det»). The frame rate
  // alone did not see it: the lost contexts, the crash and the hangs in 3D on Adreno 642L and 830 that week came at level 2 with good
  // frames and the JS memory anywhere from 176 to 817 MB, so it goes by what the device did, not by a memory line. A context lost in
  // play, a page that stopped while it drew 3D on the screen (QM_ALIVE: a beat every 5 s while it does, taken away when it stops), or
  // two hangs of 5 s or more within ten minutes take auto one level down, and the device remembers the level it fell to (QM_KEY) for
  // QM_DAYS, so the reload after a lost context does not start where it fell; after that auto may try higher again. Auto only: a level
  // chosen by hand and «#qfix» stay as they are.
  const QM_KEY = 'dsb_qdown', QM_ALIVE = 'dsb_q3d_alive', QM_DAYS = 7, QM = {cap:3, hang:[], beat:0, chk:false, id:'q' + Math.random().toString(36).slice(2, 10), last:''};
  try { const v = JSON.parse(localStorage.getItem(QM_KEY) || 'null'); if (v && Date.now() - v.t < QM_DAYS * 864e5 && v.lvl >= 0 && v.lvl < 3){ QM.cap = v.lvl; QM.last = v.why || ''; } } catch (e){}
  // auto aims at 60 frames a second (Magnus 16.12.2026: a Pixel 10 Pro XL sat at about 40 with stutter on High, since auto stepped down
  // only under 28): under AQ_LO it tries the levels below (aqTrial), up only at AQ_UP into a level not struck. What a trial finds is a
  // strike: miss, a level that missed AQ_LO; nog, a level that Low did not beat. One strike holds for the session, two within AQ_DAYS
  // hold on the device (Magnus 16.12.2026: one slow spell in a busy harbour should not cost a week of High)
  const AQ_KEY = 'dsb_qauto', AQ_VER = 'b', AQ_DAYS = 7, AQ_LO = 50, AQ_UP = 57;
  const AQ = {hit:{miss:{}, nog:{}}, ses:{miss:{}, nog:{}}, tr:null, bad:0, good:0, sf:0, set:null};
  try { const v = JSON.parse(localStorage.getItem(AQ_KEY) || 'null');
    if (v && v.v === AQ_VER) for (const k of ['miss', 'nog']) for (const l in v[k] || {}){ const ts = (v[k][l] || []).filter(t => Date.now() - t < 2 * AQ_DAYS * 864e5); if (ts.length) AQ.hit[k][l] = ts; } } catch (e){}
  function aqSave(){ try { localStorage.setItem(AQ_KEY, JSON.stringify({v:AQ_VER, miss:AQ.hit.miss, nog:AQ.hit.nog})); } catch (e){} }
  // (two strikes within AQ_DAYS hold for AQ_DAYS from the second)
  const aqStruck = (k, l) => { const t = AQ.hit[k][l] || []; return !!AQ.ses[k][l] || (t.length >= 2 && t[1] - t[0] < AQ_DAYS * 864e5 && Date.now() - t[1] < AQ_DAYS * 864e5); };
  function aqStrike(k, l){ AQ.ses[k][l] = true; AQ.hit[k][l] = (AQ.hit[k][l] || []).concat(Date.now()).slice(-2); }
  // (Magnus 16.12.2026: the player is told, and where to choose a level of their own)
  function aqTell(lvl){
    if (typeof toastAsk !== 'function' || QUAL.lvl !== lvl || (S.settings.q3d || 'auto') !== 'auto') return;
    if ((typeof booting === 'function' && booting()) || (typeof awayQuiet === 'function' && awayQuiet())) return void setTimeout(() => aqTell(lvl), 5000);
    const en = S.lang === 'en', name = (en ? ['Low', 'Medium', 'High'] : ['Lav', 'Middels', 'Høy'])[lvl];
    toastAsk(en ? 'Graphics on Auto set to ' + name + ' for a smoother picture. Prefer another level? Choose it under Settings → Graphics.'
      : 'Auto har satt grafikken til ' + name + ' for et jevnere bilde. Vil du ha et annet nivå, velg det under Innstillinger → Grafikk.',
      en ? 'Settings' : 'Innstillinger', () => { PHONE.show(true); PHONE.open('innst:grafikk'); });
  }
  function aqTop(){ let l = 0; while (l < 2 && !aqStruck('miss', l + 1)) l++; return l; }
  QUAL.lvl = Math.min(QUAL.lvl, aqTop());
  function qmDown(why){
    if (QUAL.fix || qualSet() !== 'auto') return false;
    if (AQ.tr) QUAL.lvl = AQ.tr.from;   // (a crash in a trial counts from the level the trial left, not one more down)
    const lvl = Math.max(0, Math.min(QM.cap, QUAL.lvl) - 1);
    QM.cap = lvl; QM.last = why; QUAL.lvl = Math.min(QUAL.lvl, lvl); QUAL.capT = performance.now(); QU.good = QU.bad = 0; AQ.tr = null; AQ.bad = AQ.good = AQ.sf = 0;
    try { localStorage.setItem(QM_KEY, JSON.stringify({lvl, t:Date.now(), why})); } catch (e){}
    return true;
  }
  const qmAliveRead = () => { try { const a = JSON.parse(localStorage.getItem(QM_ALIVE) || '{}'); return a && typeof a === 'object' ? a : {}; } catch (e){ return {}; } };
  function qmAlive(on){
    try { const a = qmAliveRead(); if (on) a[QM.id] = Date.now(); else if (!(QM.id in a)) return; else delete a[QM.id]; localStorage.setItem(QM_ALIVE, JSON.stringify(a)); } catch (e){}
    QM.beat = on ? performance.now() : 0;
  }
  // another page's beat 25 s old or more: it stopped while it drew 3D on the screen (a page hidden, left for the map or closed takes its beat away)
  function qmCrashCheck(){
    const a = qmAliveRead(), now = Date.now(); let crash = false, changed = false;
    for (const id of Object.keys(a)){ if (id === QM.id || now - a[id] < 25000) continue; if (now - a[id] < QM_DAYS * 864e5) crash = true; delete a[id]; changed = true; }
    if (changed) try { localStorage.setItem(QM_ALIVE, JSON.stringify(a)); } catch (e){}
    if (crash) qmDown('krasj');
  }
  if (typeof document !== 'undefined'){ document.addEventListener('visibilitychange', () => { if (document.hidden) qmAlive(false); }); addEventListener('pagehide', () => qmAlive(false)); }
  // each frame drawn on the screen (rdt s since the one before): the beat, and a hang when the frames stopped 5-120 s with the page in sight
  function qmFrame(rdt, now){
    if (!QM.beat || now - QM.beat > 5000) qmAlive(true);
    if (rdt < 5 || rdt > 120 || document.hidden || Date.now() - (GLN.vis || 0) < rdt * 1000 + 500) return;
    QM.hang = QM.hang.filter(t => now - t < 600000); QM.hang.push(now);
    if (QM.hang.length >= 2 && qmDown('heng')) QM.hang = [];
  }
  function qualTick(dt, fps, now){
    if (PGFX.fps && fps >= PGFX.fps * 0.85) fps = 60;   // (frames held back by the player's cap are not a slow device)
    if (!QM.chk){ QM.chk = true; qmCrashCheck(); }
    pxTick(dt, fps, now); midTick(dt, fps, now);
    const set = qualSet(); if (set !== AQ.set){ AQ.set = set; AQ.tr = null; AQ.bad = AQ.good = AQ.sf = 0; }   // (any change of the setting, however it was made, starts the counting over)
    if (set !== 'auto' || QUAL.fix || !fps){ AQ.tr = null; return QUAL.lvl; }
    if (QUAL.lvl > QM.cap) QUAL.lvl = QM.cap;
    if (!AQ.tr && QUAL.lvl < 3 && QUAL.lvl > aqTop()) QUAL.lvl = aqTop();
    if (QUAL.lvl === 3){
      if (fps < AQ_LO){ QU.bad += dt; QU.held = 0; if (QU.bad > 3){ if (ultraSt() !== 'ok') ultraSet('no'); QUAL.lvl = 2; QUAL.capT = now; QU.bad = QU.good = 0; } }
      else { QU.bad = 0; if (fps >= 55){ QU.held += dt; if (QU.held > 15 && ultraSt() !== 'ok') ultraSet('ok'); } }
      return QUAL.lvl;
    }
    if (QUAL.lvl === 2 && QM.cap >= 3 && QUAL.autoU && UINT && ultraSt() !== 'no' && now - QUAL.capT > 120000){
      if (fps > (ultraSt() === 'ok' ? 55 : 80)){ QU.good += dt; if (QU.good > 20){ QUAL.lvl = 3; QU.good = QU.bad = QU.held = 0; AQ.good = AQ.bad = 0; return 3; } } else QU.good = 0; }
    if (AQ.tr) return aqTrial(dt, fps, now);
    const slowFor = fps < 28 ? 4 : fps < AQ_LO && !aqStruck('nog', QUAL.lvl) ? 5 : 0;
    if (slowFor && QUAL.lvl > 0){ AQ.good = 0; AQ.bad += dt; AQ.sf += fps * dt;
      if (AQ.bad > slowFor){ AQ.tr = {from:QUAL.lvl, fps0:AQ.sf / AQ.bad, el:0, sf:0, st:0}; AQ.bad = AQ.sf = 0; QUAL.lvl--; } return QUAL.lvl; }
    AQ.bad = AQ.sf = 0;
    if (fps >= AQ_UP && QUAL.lvl < Math.min(2, QM.cap) && !aqStruck('miss', QUAL.lvl + 1) && now - QUAL.capT > 120000){ AQ.good += dt; if (AQ.good > 20){ QUAL.lvl++; AQ.good = 0; } }
    else AQ.good = 0;
    return QUAL.lvl;
  }
  // a step down is a trial (8 s of drawn frames at each level, judged on the mean of the last 5, after the level's rebuild): the first
  // level at AQ_LO or over is kept; Low and still under is kept only if it is 8 % faster than where it started (or the start was under
  // 28, the old floor), else auto goes back and does not try from there again (iPhones drew about 41 frames a second on every level)
  function aqTrial(dt, fps, now){
    const T = AQ.tr, d = Math.min(dt, 0.25); T.el += d; if (T.el > 3){ T.sf += fps * d; T.st += d; }
    if (T.el < 8) return QUAL.lvl;
    const mean = T.sf / T.st; T.el = T.sf = T.st = 0;
    if (mean < AQ_LO && QUAL.lvl > 0){ QUAL.lvl--; return QUAL.lvl; }
    if (mean >= AQ_LO || mean >= T.fps0 * 1.08 || T.fps0 < 28){ for (let l = QUAL.lvl + 1; l <= T.from; l++) aqStrike('miss', l); aqTell(QUAL.lvl); }
    else { QUAL.lvl = T.from; aqStrike('nog', T.from); }
    AQ.tr = null; QUAL.capT = now; aqSave(); return QUAL.lvl;
  }
  const T0 = performance.now(), DEG = Math.PI / 180;
  // «#no3d» in the address (the tests that do not look at 3D): everything runs as before, but no frame is drawn
  const NO3D = /no3d/.test(location.hash);
  const cam = {yaw:0.55, pitch:0.26, dist:21, helm:false, hy:0, hp:-0.07, fov:55, zoom:1};
  // the binoculars in the bridge view (two fingers apart, the user's list 04.10.2026): the zoom, 1 to 8; what is drawn in detail
  // goes by the distance it looks to be at (distance / zoom), and the point lights grow with it
  const ZF = () => cam.helm ? cam.zoom || 1 : 1;
  // the lanterns' glow at the size it has on a tablet, in the world and not in pixels: a point sprite is sized in the framebuffer's pixels,
  // so on a small canvas (a phone in landscape, 400-500 px high with the dpr cap) the white light's glow was half a metre round and up to
  // 48 px, dancing on its staff (tilbakemelding #145, 17.11.2026, «Hvit/grå stor prikk danser rundt på skjermen»). 1 from 1200 px up
  const LANT_K = () => Math.min(1, (canvas.height || 1200) / 1200);
  const binoc = document.createElement('div'); binoc.id = 'binoc'; binoc.hidden = true; binoc.innerHTML = '<span></span>'; wrap.appendChild(binoc);
  // the bound vessel's type when it has a model (vessel3d.js), else the skiff; GEO(t) is where things sit on it
  const vtype = () => (S.boat.type && VESSELS[S.boat.type] && (VGEO[S.boat.type] || vesselSpec(S.boat.type))) ? S.boat.type : 'skiff';
  const GEO = t => VGEO[t] || (glbDue(t) ? geoOf(t) : (VGEO[t] = geoOf(t))) || VGEO.skiff;   // (kept once her model is in, not before: vessel3d.js glbDue)
  let PERSONM = null, WILDM = null, NPCM = null, CREW2M = null, PT = null, GTEX = null, GRECT = null, STEX = null, SRECT = null, gcv = null, LMTEX = null, lcv = null, HTEX = null;
  // where things sit on each vessel (boat-local metres, bow towards -z)
  const VGEO = {skiff:{hand:true, open:true, beam:2.2, crewSpots:[[0.26, 0.32, 1.16, 0]], pl:2.4, rl:1.0, eye:[0, 1.86, 0.9], hp:-0.3, fov:62, pole:[-0.8, 1.95, 2.42], stern:3.1, bow:-2.2, side:0.75, gw:0.95, deck:{y:0.2, z:2.0}, lights:[[[-0.08, 1.04, -2.7], [1, 0.12, 0.1]], [[0.08, 1.04, -2.7], [0.1, 1, 0.35]], [[-0.8, 1.95, 2.42], [1, 0.95, 0.85]]]}};
  if (glbHas('skiff')){ const g = geoOf('skiff'); if (g && g.hand) VGEO.skiff = g; }      // the detailed starter boat (tools/boats/skiff59.py) brings its own places
  const bv = {x:0, y:0, z:0, head:0, pitch:0, roll:0, init:false};
  const env = {};
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const angDiff = (a, b) => ((b - a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;

  // ---------- math ----------
  function persp(fovy, asp, n, f){ const t = 1 / Math.tan(fovy / 2), nf = 1 / (n - f); return new Float32Array([t / asp,0,0,0, 0,t,0,0, 0,0,(f + n) * nf,-1, 0,0,2 * f * n * nf,0]); }
  function viewDir(f, up){
    const l = Math.hypot(f[0], f[1], f[2]), zx = -f[0] / l, zy = -f[1] / l, zz = -f[2] / l;
    up = up || [0, 1, 0];
    let xx = up[1] * zz - up[2] * zy, xy = up[2] * zx - up[0] * zz, xz = up[0] * zy - up[1] * zx; const lx = Math.hypot(xx, xy, xz) || 1; xx /= lx; xy /= lx; xz /= lx;
    const yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
    return {m:new Float32Array([xx,yx,zx,0, xy,yy,zy,0, xz,yz,zz,0, 0,0,0,1]), R:[xx,xy,xz], U:[yx,yy,yz], F:[-zx,-zy,-zz]};
  }
  function mul(a, b){ const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++){ let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; }
  function model(px, py, pz, yaw, pitch, roll){
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
    return new Float32Array([cy * cr + sy * sp * sr, cp * sr, -sy * cr + cy * sp * sr, 0,
      -cy * sr + sy * sp * cr, cp * cr, sy * sr + cy * sp * cr, 0,
      sy * cp, -sp, cy * cp, 0, px, py, pz, 1]);
  }
  const xf = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];

  // ---------- noise ----------
  function vn2(x, y, s){
    const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
    return (vnh(ix, iy, s) * (1 - ux) + vnh(ix + 1, iy, s) * ux) * (1 - uy) + (vnh(ix, iy + 1, s) * (1 - ux) + vnh(ix + 1, iy + 1, s) * ux) * uy;
  }
  function vnh(a, b, s){ return hash(Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(s, 1274126177)); }   // (not a closure a call: garbage, 05.11.2026)
  function fbm(x, y, o, s){ let v = 0, a = 0.5, f = 1, t = 0; for (let i = 0; i < o; i++){ v += a * vn2(x * f, y * f, s + i); t += a; a *= 0.5; f *= 2.03; } return v / t; }
  function ridged(x, y){ let v = 0, a = 0.5, f = 1, t = 0; for (let i = 0; i < 4; i++){ const n = 1 - Math.abs(2 * vn2(x * f, y * f, 40 + i) - 1); v += a * n * n; t += a; a *= 0.5; f *= 2.1; } return v / t; }
  function rng(seed){ return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

