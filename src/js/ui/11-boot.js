// ---------- boot ----------
// The map comes first (01b-mapdata.js): the manifest, the core layers, and the sim packs round every vessel and its plan. Then the
// saved game is read and the page built. The clock waits for SIMREADY (08-actions.js tick), and later for each vessel's waters.
let awayMs = 0, AWAY = 0, SIMREADY = false;
const BOOT_T = Date.now();
const g3Live = () => typeof G3 !== 'undefined' && G3.isActive();
// The start timed (02.11.2026, the error trap; ui/10f-cloud.js cloudErr): a player who waits 40 s for the game does not tell us, he
// goes. From the navigation (performance.now() counts from it, so the download of the page is in) to the game built, less the time
// at the sign-in gate (the player's own) and in the background (a tab loads slowly there). Over 30 s is sent as «Treg oppstart» with
// the time of each step; a start still not done after 90 s on the screen as «Oppstarten står fast», with the step it stands in, and
// at once (errStart: the game it waits for may never come). The times go as the event 'boot' too (cloudBegin), with the consent.
const BOOTW = {stage:'kart og data', steps:{}, gate:0, gateAt:0, hid:0, hidAt:document.hidden ? performance.now() : 0, frz:0, tick:performance.now(), away0:0, done:false, stuck:false, res:null};
// Two kinds of time away were counted as the start's own (07.12.2026, klynge:fa51a4c9: 260 «Treg oppstart» in a week, one with 941 s
// and hid_s 0, and none of those over 120 s had said «står fast» first, so the page was not running in that time):
//   the background before this script ran (the page is 6 MB: a phone put away while it came in). The error trap, the first script on
//   the page, writes the screen hidden and shown in its trace (errtrap.js T.spor: seconds since the page began, from its first bytes,
//   responseStart); that time is taken out here, never more than the time before this script;
//   a page frozen or a device asleep while on the screen (no visibilitychange): frz, from the start's own timer (BOOT_WATCH below).
{ let sp = null, o = 0; try { sp = window.DSB_ERRTRAP && DSB_ERRTRAP.spor && DSB_ERRTRAP.spor(); } catch (e){}
  try { const e = performance.getEntriesByType('navigation')[0]; if (e && e.responseStart > 0) o = e.responseStart; } catch (e){}
  if (Array.isArray(sp)){
    const n = performance.now(); let at = null, h = 0, seen = false;
    for (const e of sp){ if (e[1] === 'skjult'){ seen = true; if (at === null) at = o + e[0] * 1000; } else if (e[1] === 'synlig'){ seen = true; if (at !== null){ h += o + e[0] * 1000 - at; at = null; } } }
    if (document.hidden && at === null && !seen) at = o;   // (hidden from the first bytes on: opened in the background)
    if (document.hidden && at !== null) h += n - at;   // (and on from here: hidAt)
    BOOTW.hid = BOOTW.away0 = Math.min(Math.max(h, 0), n);
  } }
function bootStep(next){ const n = performance.now(); BOOTW.steps[BOOTW.stage] = Math.round(n - (BOOTW.last || 0)); BOOTW.last = n; BOOTW.stage = next; }
function bootAway(){ const n = performance.now(); return BOOTW.gate + (BOOTW.gateAt ? n - BOOTW.gateAt : 0) + BOOTW.hid + (BOOTW.hidAt ? n - BOOTW.hidAt : 0) + BOOTW.frz; }
function bootGate(on){ const n = performance.now(); if (on && !BOOTW.gateAt) BOOTW.gateAt = n; else if (!on && BOOTW.gateAt){ BOOTW.gate += n - BOOTW.gateAt; BOOTW.gateAt = 0; } }
document.addEventListener('visibilitychange', () => { if (BOOTW.done) return; const n = performance.now(); if (document.hidden){ if (!BOOTW.hidAt) BOOTW.hidAt = n; } else if (BOOTW.hidAt){ BOOTW.hid += n - BOOTW.hidAt; BOOTW.hidAt = 0; } });
function bootInfo(){ return {s:Math.round((performance.now() - bootAway()) / 100) / 10, stage:BOOTW.stage, steps:BOOTW.steps, gate_s:Math.round(BOOTW.gate / 1000), hid_s:Math.round(BOOTW.hid / 1000), frz_s:Math.round(BOOTW.frz / 1000),
  net:(navigator.connection && navigator.connection.effectiveType) || null, mem:navigator.deviceMemory || null}; }
function bootDone(){
  if (BOOTW.done) return; bootStep('ferdig'); BOOTW.done = true;
  const r = BOOTW.res = bootInfo(); delete r.stage;
  bootgArm();   // (BOOTG below: when the start has got through)
  if (r.s > 30 && typeof cloudErr === 'function') cloudErr('Treg oppstart: ' + (r.s < 60 ? '30–60' : r.s < 120 ? '60–120' : 'over 120') + ' s', 'boot', JSON.stringify(r), 'slow');
}
const BOOT_WATCH = setInterval(() => {
  if (BOOTW.done){ clearInterval(BOOT_WATCH); return; }
  // (30 s or more between two of its 5 s ticks, on the screen and away from the gate all the while: the timer stood still with the
  // page, as the watchdog's own does, 11b-watchdog.js; a main thread that stands that long is told by the watchdog as a hang)
  { const n = performance.now(), a = BOOTW.hid + BOOTW.gate;
    if (n - BOOTW.tick > 30000 && !BOOTW.hidAt && !BOOTW.gateAt && a === BOOTW.away0) BOOTW.frz += n - BOOTW.tick - 5000;
    BOOTW.tick = n; BOOTW.away0 = a; }
  if (BOOTW.stuck || BOOTW.gateAt || document.hidden || performance.now() - bootAway() < 90000) return;
  BOOTW.stuck = true;
  try { if (typeof cloudErr === 'function') cloudErr('Oppstarten står fast: ' + BOOTW.stage, 'boot', JSON.stringify(bootInfo()), 'slow'); if (typeof errStart === 'function') errStart(); } catch (e){}
}, 5000);
// A start that locks the page (06.11.2026; Adrian on the iPhone app: «Står bare å laste», eight starts in five hours after Autonav was
// set in Bodø and the app closed). A page caught in an endless loop, or ended by the phone while on the screen, says nothing: no
// error, no «står fast» (BOOT_WATCH is a timer on the same thread), and the errors wait for a game that never comes (errStart). And the
// next start reads the same save and locks the same way. So each start writes on the device how far it came (BOOTG_KEY): «in» when the
// game is built from the save (bootGame with the time away), «ok» once it has run 20 s after that with the loading screen gone for 10 s
// of them, or gone to the background or closed after it (bootgArm), and whether the page was on the screen. The next start reads it:
// a start that got into building the game, never got through and was on the screen locked; the locks in a row are counted (fails),
// and a start that got through counts them from nothing again.
//   1+  «Oppstarten står fast: siden låste seg …» goes to the error list at once, at the sign-in (bootgReport, before the game is built),
//       with what the save had going (the boats, the routes), and the admin gets the push (err_alert)
//   2   the account's copy of this device's game, when this device has played past it (ui/10f-cloud.js cloudSync: a minute or so
//       before; the newest is kept under Tidligere lagringer); with nothing older on the account, the safe start
//   3   the safe start (bootgSafe): every Autonav route stops where the boat is and goes back to the draft, and the time away is
//       played with the boats lying still
//   4+  the game is not built: «Spillet startet ikke» with try again, safe mode and the save before (bootFail), each of which starts
//       the count again
// A start that ends in bootFail (an error, not a lock) is not counted: the dialog is the way on.
const BOOTG_KEY = 'dsb_bootg';
const BOOTG = (() => {
  let p = null; try { p = JSON.parse(localStorage.getItem(BOOTG_KEY) || 'null'); } catch (e){}
  if (!p || typeof p !== 'object') p = null;
  const locked = !!(p && p.in && !p.ok && p.vis), fails = !p || p.ok ? 0 : (p.fails || 0) + (locked ? 1 : 0);
  // (took: the start before took the account's copy and loaded the page again, so this one tries that game as it is first;
  // safe: the dialog's «sikker modus» asked for the safe start)
  return {prev:p, fails, said:false, safe:false, save:null, rec:{fails, at:Date.now(), v:(document.querySelector('meta[name=dsb-version]') || {}).content || 'dev',
    in:false, ok:false, vis:!document.hidden, took:!!(p && p.took && !p.in && !p.ok), safe:!!(p && p.safeAsk && !p.in)}};
})();
function bootgWrite(){ if (BOOTG.off) return; try { localStorage.setItem(BOOTG_KEY, JSON.stringify(BOOTG.rec)); } catch (e){} }
bootgWrite();
function bootgOk(){ const r = BOOTG.rec; if (r.ok || !r.in) return; r.ok = true; r.fails = 0; bootgWrite(); }
// through: 20 s after the game was built, and the loading screen gone for 10 s of it (the first ticks, the time away left over and the
// first 3D picture come after bootDone, and a lock there leaves the loading screen standing too: «Står bare å laste»)
function bootgArm(){
  const t0 = performance.now(); let up = 0;
  const iv = setInterval(() => { const n = performance.now(); if (!up && !document.body.classList.contains('booting')) up = n;
    if (BOOTG.rec.ok){ clearInterval(iv); return; } if (n - t0 >= 20000 && up && n - up >= 10000){ clearInterval(iv); bootgOk(); } }, 1000);
}
document.addEventListener('visibilitychange', () => { const r = BOOTG.rec; if (r.ok) return; if (document.hidden && BOOTW.done && r.in){ bootgOk(); return; } r.vis = !document.hidden; bootgWrite(); });
// (a page closed or left the ordinary way did not lock, also where the browser sends no visibilitychange first)
addEventListener('pagehide', () => { const r = BOOTG.rec; if (r.ok) return; if (BOOTW.done && r.in){ bootgOk(); return; } r.vis = false; bootgWrite(); });
// what the save has going, for the report (bootMapLoad has it read): each boat's type, status, harbour, position and route
function bootgNote(s){
  try {
    const vs = !s ? [] : s.fleet && s.fleet.length ? s.fleet : [s], r3 = v => Math.round(v * 1000) / 1000, pt = w => w ? (w.port || [r3(w.x), r3(w.y)]) : null;
    BOOTG.save = {seq:s ? s.seq || 0 : null, t:s ? Math.round(s.t || 0) : null, n:vs.length, b:vs.slice(0, 4).map(v => { const b = v.boat || {}, pl = v.plan, W = pl && pl.wps || [];
      return {ty:b.type || null, st:b.status || null, port:b.port || null, p:b.pos ? [r3(b.pos.x), r3(b.pos.y)] : null, wps:W.length, idx:pl ? pl.idx : null, to:pt(W[W.length - 1]),
        next:pt(W[pl ? pl.idx : 0]), rp:!!(pl && pl.replan), ops:!!v.ops}; })};
  } catch (e){}
}
// the game is about to be built from the save: from here a lock counts
function bootgIn(){
  const g = BOOTG, r = g.rec;
  if (g.fails >= 4 && !r.safe){ bootgWrite(); const l = (navigator.language || 'no').toLowerCase(), en = !/^no|^nb|^nn/.test(l) || gameLang() === 'en';   // (as bootFail says it)
    throw new Error(en ? 'The game has stopped while starting ' + g.fails + ' times in a row.' : 'Spillet har stoppet under oppstarten ' + g.fails + ' ganger på rad.'); }
  g.safe = r.safe || g.fails >= 3 || (g.fails === 2 && !r.took);
  r.in = true; r.vis = !document.hidden; r.at = Date.now(); r.act = g.safe ? 'safe' : r.took ? 'cloud' : null; r.save = g.save; r.safe = false; bootgWrite();
}
function bootgOut(){ const r = BOOTG.rec; r.in = false; bootgWrite(); }
// the dialog's buttons: the count from nothing (over: what the next start is to do); this page writes no more, so its own record does not
// come back over it as the page goes hidden on the way to the reload
function bootgClear(over){ BOOTG.off = true; try { if (over) localStorage.setItem(BOOTG_KEY, JSON.stringify(over)); else localStorage.removeItem(BOOTG_KEY); } catch (e){} }
// the start before locked: told at once, while the cloud is there (ui/10f-cloud.js cloudGate, after tm_hello), with what waited from it
function bootgReport(){
  const g = BOOTG; if (g.said || g.fails < 1 || typeof cloudRpc !== 'function') return; g.said = true;
  const p = g.prev || {}, meta = {}; try { Object.assign(meta, cloudMeta()); } catch (e){} try { Object.assign(meta, cloudDev()); } catch (e){}
  const info = {fails:g.fails, version:p.v || null, min_ago:p.at ? Math.round((Date.now() - p.at) / 60000) : null, act:p.act || null, save:p.save || null};
  cloudRpc('tm_error', {msg:'Oppstarten står fast: siden låste seg mens spillet ble bygd', src:'boot', stack:JSON.stringify(info).slice(0, 2000), meta}).catch(() => {});
  // (the crash note the locked page left, ui/10f-cloud.js aliveCheck, and the errors kept on the device go now too, not when the game is up)
  try { if (!ERR.ready && ERR.pend.length) for (const e of ERR.pend.splice(0)) cloudRpc('tm_error', e).catch(() => errKeep([e])); errFlush(); } catch (e){}
}
// the second lock: the account's copy of this device's game, when this device has played past it (ui/10f-cloud.js cloudSync)
function bootgRescue(){ const g = BOOTG, r = g.rec; if (g.fails < 2 || g.fails >= 4 || r.took) return false; r.took = true; r.act = 'cloud'; bootgWrite(); return true; }
// the safe start (bootGame): every route stops where her boat is and goes back to the draft, as «Pause» does (ui/03b-route.js)
function bootgSafe(){
  let n = 0;
  const stop = () => { const pl = S.plan, b = S.boat; if (!pl) return; n++;
    if (pl.wps && pl.idx < pl.wps.length){ S.draft = pl.wps.slice(pl.idx).map(w => ({...w})); if (pl.speed) S.draftSpeed = pl.speed; }
    S.plan = null; if (b && b.status === 'sailing'){ b.status = 'idle'; b.v = 0; } };
  try { if (S.fleet && S.fleet.length){ for (const v of S.fleet) withVessel(v, stop); storeVessel(curVessel()); } else stop(); } catch (e){ console.error(e); }
  const no = n ? 'Spillet stoppet under oppstarten. For å slippe deg inn igjen er Autonav stoppet der båten er, og ruta ligger som utkast i kartet.' : 'Spillet stoppet under oppstarten, og startes nå forsiktig.',
    en = n ? 'The game stopped while starting. To let you in again, Autonav was stopped where the boat is, and the route is kept as a draft on the chart.' : 'The game stopped while starting, and now starts carefully.';
  BOOTG.say = [no, en]; try { sessionStorage.setItem('dsb_note', S.lang === 'en' ? en : no); } catch (e){}
}
// (the log's line when the player is back, after the time away: bootGame)
function bootgSay(){ const s = BOOTG.say; if (!s) return; BOOTG.say = null; try { log(s[0], s[1], 'nav'); } catch (e){ console.error(e); } }
async function bootMap(){ await Promise.all([(async () => { await Promise.all([mapStart(), coastGet()]); await bootMapLoad(); })(), bootData()]); }
// The data elements (the boat models, the pictures, Senja's buildings: src/data/*.b64) are out of the page from 29.10.2026 (build.mjs,
// Jonas: the page need not be one file when that is better for the players): each empty <script type="application/octet-stream"
// data-src="data/<id>-<hash>.bin"> gets its bytes fetched here beside the map and kept (DATAB below, bytes from 04.11.2026; the pictures as base64 in textContent), so the readers
// (vessel3d.js glbData, 08b-letter.js letterPic, view3d/06 bld) see what they always saw. The files are named by their hash, so the
// browser and the service worker keep them, and a build changes only what changed. A file that does not come in four tries stops the
// boot, like a pack. A one-file build (KYST_ONE=1) has no data-src and nothing to do here.
// Two parts from 04.11.2026 (Jonas: the first minutes decide whether a new player stays): the boot waits only for what the game needs
// before the 3D view (the pictures: the letter and the yard's side views; the worker for the wardrobe; the boat types of the saved
// fleet, or Father's wooden boat for a new game, for the paint shop), about 8 MB of the 66. The rest (the other boat types, the
// harbours, the pub, Senja's buildings) comes in the background behind the letter (bootDataLate, a few at a time, low priority, so
// the map's packs go first), and the 3D view waits for it (MODELS, view3d/25-controls.js show): every reader there sees the models
// as before, and none keeps a «no model» for good. A first start on 20 Mbit/s had the letter after 35 s; now it is the page and the map.
const MODELS = {done:false, near:false, wait:[], total:0, got:0, failed:[], come:{}, later:[], ask:[], busy:new Set(), need:new Set(), counted:new Set()};
const LDBAR = {a:0, b:12, fade:false, p:0, dw:0, dg:0, base:null, t:0, moved:0, tip:-1, tipAt:-1e9, tips:null, timer:0};   // (ldBar below)
// The 3D view's first picture timed (04.11.2026, the first start): the boot event above ends when the game is built, before the
// letter and the 3D view, so the wait after «Start» never reached the error list. ask: when the 3D view was first asked for (the letter
// and the start place are off the screen), shown: two frames after it came up (loaderGone). Sent once as the event 'first3d' with the seconds from
// the ask (wait_s, of it the models' part models_s), from the navigation less the gate and the background (total_s), and whether this
// device had the app's worker already (warm: false is a first visit or a browser without it). letter_s (Ø3a, 07.11.2026): from the
// navigation to Father's letter on the screen, less the gate and the background (the wait before the letter, the first start's own;
// null when no letter came: a saved game); read_s: from the letter to the ask, less the background (the player's own time with the letter
// and the start place)
const B3D = {ask:0, models:0, sent:false, res:null, warm:!!(navigator.serviceWorker && navigator.serviceWorker.controller), hid:0, hidAt:0, lt:0, lh:0, lhAt:0};
// (the time in the background between the ask and the picture is left out, as the boot's is: a player who put the tablet away on
// the start place gave «wait_s» 984 and «total_s» -968, 04.11.2026; BOOTW stops counting the background once the game is built)
function boot3dAsk(){ if (!B3D.ask){ B3D.ask = performance.now(); if (document.hidden) B3D.hidAt = B3D.ask; if (B3D.lhAt){ B3D.lh += B3D.ask - B3D.lhAt; B3D.lhAt = 0; } } }
document.addEventListener('visibilitychange', () => { const n = performance.now();
  // (read_s leaves out the time in the background between the letter and the ask, lh, as wait_s leaves out the time after the ask)
  if (B3D.ltAt && !B3D.ask){ if (document.hidden){ if (!B3D.lhAt) B3D.lhAt = n; } else if (B3D.lhAt){ B3D.lh += n - B3D.lhAt; B3D.lhAt = 0; } }
  if (!B3D.ask || B3D.res) return; if (document.hidden){ if (!B3D.hidAt) B3D.hidAt = n; } else if (B3D.hidAt){ B3D.hid += n - B3D.hidAt; B3D.hidAt = 0; } });
function boot3dShown(){
  if (B3D.res || B3D.wait3 || !B3D.ask || !BOOTW.done) return; B3D.wait3 = true;
  // (two frames on: the 3D view's own first frame, the heavy one, has been drawn by then)
  const shown = performance.now();
  requestAnimationFrame(() => requestAnimationFrame(() => {
  const n = performance.now(), away = B3D.hid + (B3D.hidAt ? n - B3D.hidAt : 0);
  B3D.res = {wait_s:Math.round((n - B3D.ask - away) / 100) / 10, models_s:Math.round(B3D.models / 100) / 10, total_s:Math.round((n - bootAway() - away) / 100) / 10, hid_s:Math.round(away / 1000), warm:B3D.warm,
    letter_s:B3D.lt ? Math.round(B3D.lt / 100) / 10 : null, read_s:B3D.lt ? Math.round((B3D.ask - B3D.ltAt - B3D.lh) / 100) / 10 : null,
    net:(navigator.connection && navigator.connection.effectiveType) || null, mem:navigator.deviceMemory || null, t3d:boot3dParts(shown, n)};
  boot3dSend(); }));
}
// where wait_s went (O6 of docs/planer/oppstart.md), ms: pre from the ask to the 3D view's start (the models, modelsReady), its stages
// (view3d/18-setup.js init: gl, bygg, terreng …), vis from its end to the loading screen gone, and f1 the two frames after. The
// background is not taken out of the parts (hid_s says when there was any)
function boot3dParts(shown, n){
  try { const T = typeof G3 !== 'undefined' && G3.initT ? G3.initT() : null; if (!T || !T.t0 || !T.t1) return null;
    const o = {pre:Math.round(T.t0 - B3D.ask)}; for (const k in T) if (k !== 't0' && k !== 't1') o[k] = T[k];
    o.vis = Math.round(shown - T.t1); o.f1 = Math.round(n - shown); return o; } catch (e){ return null; }
}
function boot3dSend(){ if (!B3D.res || B3D.sent || typeof CLOUD === 'undefined' || !CLOUD.sid) return; B3D.sent = true; cloudEv('first3d', B3D.res); }
function modelsReady(){ boot3dAsk(); bootDataLate(); const t = performance.now(), want = nearTypes().filter(glbWaits).map(k => { MODELS.need.add(k); modelsCount(k); return glbWant(k); });
  if (MODELS.near && !want.length) return Promise.resolve();
  modelsLabel(); return (MODELS.near ? Promise.resolve() : new Promise(r => MODELS.wait.push(r))).then(() => Promise.all(want)).then(() => { B3D.models = performance.now() - t; }); }
// a type wanted round the start counted into the loading bar once, when it is still in the later queue (the near queue's are counted)
function modelsCount(k){ if (MODELS.counted.has(k)) return; const el = [...MODELS.later, ...MODELS.ask].find(e => e.id === 'glb-' + k); if (!el) return; MODELS.counted.add(k); MODELS.total += +el.dataset.b || 1; }
// (data-ask: fetched when its reader asks for it, never at the start: the net of fairways, core/17e-hovedled.js)
function dataEls(){ return [...document.querySelectorAll('script[type="application/octet-stream"][data-src]:not([data-ask]):not([data-coast])')]; }
function dataEarly(){
  const ty = new Set(['trebat']);
  try { const s = load(); for (const v of s && s.fleet && s.fleet.length ? s.fleet : s ? [s] : []) if (v.boat && v.boat.type) ty.add(v.boat.type); } catch (e){}
  // (and the fishing grounds' shapes, Ø14 F2: the fish on the grounds are the same from the first hour, 03j-felt.js; and the speed
  // limits' areas, Ø11.8: Autonav holds them in the time away played before the game opens, 05e-sjovei.js fartRuns)
  return el => (/^pic-/.test(el.id) && el.id !== 'pic-items' && el.id !== 'pic-tat') || el.id === 'glb-worker' || el.id === 'felt-s' || el.id === 'fart-r' || [...ty].some(t => el.id === 'glb-' + t);
}
// The models' bytes as they came (04.11.2026, the memory: two crashes on Android that day with 462 and 647 MB of JS heap): kept here as
// a Uint8Array per element id and read by glbData (vessel3d.js), the pub's and the naust's parse and the buildings' loader, instead of
// base64 in the element's text (88 MB of strings, each turned back to bytes when read). The pictures (pic-*) stay base64: the letter
// and the yard's cards put them in a data: URL.
const DATAB = new Map();
async function dataGet(el, opt){
  const src = el.dataset.src, pic = /^pic-/.test(el.id); let b, v;
  // the body is read inside the tries too (06.11.2026): Safari on iOS can drop the body after the headers came, and the blob then
  // threw «Load failed» once, without the retries, so the model was left out. And the blob's bytes too (26.11.2026, klynge:64227db9):
  // Safari keeps a large body as a file on disk, and reading it can fail with «The I/O read operation failed.», which stopped the start
  for (let t = 0; ; t++){
    try { const r = await fetch(src, Object.assign(t ? {cache:'reload'} : {}, opt)); if (!r.ok) throw new Error('HTTP ' + r.status); b = await r.blob(); if (el.dataset.coast !== undefined && b.size !== +el.dataset.b){ await coastDrop(src); throw new Error(b.size + ' bytes, not ' + el.dataset.b); }
      v = pic ? await new Promise((res, rej) => { const f = new FileReader(); f.onload = () => res(String(f.result)); f.onerror = () => rej(f.error); f.readAsDataURL(b); }) : new Uint8Array(await b.arrayBuffer()); break; }
    catch (e){ if (t >= 3) throw new Error('data ' + src + ': ' + (e && e.message || e)); await new Promise(res => setTimeout(res, 700 * (t + 1))); }
  }
  if (pic) el.textContent = v.slice(v.indexOf(',') + 1);
  else DATAB.set(el.id, v);
  el.removeAttribute('data-src'); LDBAR.dg += +el.dataset.b || 0;
  return b.size;
}
// The coast's data (VK2, steg 341, core/01-world.js): two packs out of the page, the coast's own and what every coast shares, asked for in
// the page's head (preload) and put in here before anything reads a harbour. Whole or not at all: an answer of another size than the
// build's is fetched again like one that failed (dataGet), coastStart takes no pack with a name missing, and when it does not come the
// start stops with «Prøv igjen» (bootFail). Nothing is saved before the game is built, so the save lies as it was.
// A one-file build has no such elements, and its coast is in already.
// (a wrong answer with a right status, a hotel's sign-in page: the service worker keeps every answer to a data file for good and gives it
// first, src/pwa/sw.js, so it goes out of there before the next try, or no start on this device would get past it)
async function coastDrop(src){ try { await (await caches.open('kyst-data')).delete(src); } catch (e){} }
const coastEls = () => [...document.querySelectorAll('script[data-coast][data-src]')];
async function coastGet(){
  const els = coastEls(); if (!els.length) return;
  await Promise.all(els.map(el => dataGet(el)));
  const read = id => { const t = new TextDecoder().decode(DATAB.get(id)); DATAB.delete(id); return JSON.parse(t); };
  coastStart(read('kyst-' + COAST_PACK.id), read('kyst-ramme')); kystHavner();
}
async function bootData(){
  const early = dataEarly(), els = dataEls().filter(early);
  LDBAR.dw = [...els, ...coastEls()].reduce((n, el) => n + (+el.dataset.b || 0), 0);   // (the coast's packs are fetched beside these: coastGet)
  if (!dataEls().length){ MODELS.done = MODELS.near = true; return; }   // (a one-file build: everything is in the page)
  // (the fishing grounds' shapes are not needed to play: a file that does not come is left out, and the grounds are circles, 03j-felt.js)
  await Promise.all(els.map(el => el.id === 'felt-s' || el.id === 'fart-r' ? dataGet(el).catch(e => { MODELS.failed.push(el.id); try { if (typeof cloudErr === 'function') cloudErr('data: ' + (e && e.message || e), 'boot', '', 'slow'); } catch (e2){} }) : dataGet(el)));
}
// the rest, after the map's first packs: three at a time; a file that does not come in four tries is told to the error list and left
// out (its readers draw what they drew without it), so a bad connection never keeps the 3D view from coming.
// The 3D view waits for the near ones only (O0 of docs/planer/oppstart.md, 14.12.2026; before: all 26 MB): everything but the other boat
// types' models, and of those the player's own (the fleet's), the skiff (the 3D view builds her kit once, as it starts, 12-skiff.js) and
// the types of the boats round the start when the 3D view is asked for, after the start place is chosen (nearTypes, modelsReady). The
// rest come after; until one has come its boats are drawn as the far box, as beyond 1.5 km, never built without it (glbWaits,
// view3d/20-trawl-seine.js npcMesh). One wanted now goes first (glbWant): the showroom's, and a boat of the player's own of a type on its
// way (bought, delivered: ownWait), for which the loading screen covers the game and the 3D view draws no frame till it is in, so
// nothing of hers (her deck, her paint, the purchase moment) is ever built from the stand-in.
const ownTypes = () => { const o = new Set(['trebat', 'skiff']); for (const v of S && S.fleet && S.fleet.length ? S.fleet : S ? [S] : []) if (v.boat && v.boat.type) o.add(v.boat.type); return o; };
function nearTypes(){
  const o = ownTypes(), p = S && S.boat && S.boat.pos;
  // (the boats in sight of the start, as the 3D view's fleet takes its type, npcType: a player's, the ocean fleet's and the coast guard's own,
  // the rest by size; those it draws as ships or by their gear have models that are not boat types, never held back)
  try { if (p) for (const n of npcStates(S.t / 60)) if (n.p && dist(n.p, p) < 4) o.add((n.player || n.hav || n.kv) && n.vtype ? n.vtype : typeof npcKit === 'function' && n.L ? npcKit(n.L, n.B) : null); } catch (e){}
  return [...o].filter(k => k && VESSELS[k]);
}
function dataLate(){ const own = ownTypes(); return el => { const m = /^glb-(.+)$/.exec(el.id); return !!(m && VESSELS[m[1]] && !own.has(m[1])); }; }
const glbBytes0 = k => { const el = document.getElementById('glb-' + k); return el && el.dataset.src ? +el.dataset.b || 1 : 0; };
// The types only their owners have (vessel3d.js SPEC3D npc:false, the boats made for certain species; steg 272, 22.12.2026): the local
// fleet never wears them, so their models (5 MB each, kept in memory once in) are not fetched with the rest but when one is asked for:
// the player's own, one in sight of the start (nearTypes), another player's coming near (glbAsk, view3d/20-trawl-seine.js), the showroom
const askOnly = k => typeof SPEC3D !== 'undefined' && !!SPEC3D[k] && SPEC3D[k].npc === false;
// a boat model still on its way, or not asked for yet (the 3D view draws her boats as the far box till it comes); one that failed is not
// (the kit, as before)
function glbWaits(type){ const el = document.getElementById('glb-' + type); return !!(el && el.dataset.src && !MODELS.failed.includes(el.id)); }
function glbAsk(type){ if (MODELS.ask.some(el => el.id === 'glb-' + type)) glbWant(type); }
// a boat model wanted now: fetched before the rest (in the near queue if that is still going), the promise kept when it is in (or failed)
function glbWant(type){
  if (!glbWaits(type)) return Promise.resolve();
  return new Promise(r => { (MODELS.come[type] = MODELS.come[type] || []).push(r);
    const a = MODELS.ask.findIndex(el => el.id === 'glb-' + type); if (a >= 0){ modelGet(MODELS.ask.splice(a, 1)[0]); return; }
    for (const q of [MODELS.nearQ, MODELS.later]){ const i = (q || []).findIndex(el => el.id === 'glb-' + type); if (i < 0) continue; const [el] = q.splice(i, 1); (MODELS.nearQ && MODELS.nearQ.length ? MODELS.nearQ : MODELS.later).unshift(el); break; } });
}
// the player's own boat of a type on its way (ownWait every 300 ms once the 3D view is asked for): «Henter båten …» over the game till
// her model is in (the 3D view draws no frame meanwhile, view3d/24-cinema.js frame0); the showroom of a type on its way the same
// (showroomWait)
// (one cover, two reasons: it goes when neither waits. A model that has not come in a minute is let go as failed: the old kit is drawn,
// as for one that failed, so a fetch that stalls never holds the game behind it)
const OWNW = {on:false, t:null, show:0, since:0};
function ldCover(on){
  const ld = document.getElementById('loader'); if (!ld) return;
  if (on){ ld.classList.remove('gone'); ld.classList.add('ldp'); ld.style.setProperty('--ldp', '60%'); const s = ld.querySelector('.ld-s'); if (s) s.textContent = ldEn() ? 'Fetching the boat …' : 'Henter båten …'; }
  else ld.classList.add('gone');
}
function ownWait(){
  if (!B3D.ask || !S || !S.boat || booting()) return;
  const t = S.boat.type, own = !!(t && glbWaits(t) && typeof G3 !== 'undefined' && G3.isActive && G3.isActive());
  if (own && OWNW.t !== t){ OWNW.t = t; glbWant(t); }
  if (!own) OWNW.t = null;
  const on = own || OWNW.show > 0, now = performance.now();
  if (on && !OWNW.on){ OWNW.on = true; OWNW.since = now; ldCover(true); }
  else if (!on && OWNW.on){ OWNW.on = false; if (!CATCHS.on) ldCover(false); }
  else if (on && now - OWNW.since > 60000 && own){ MODELS.failed.push('glb-' + t); modelIn(t); }
}
function showroomWait(type){
  OWNW.show++; ownWait(); const t0 = performance.now();
  const stall = new Promise(r => setTimeout(r, 60000));
  return Promise.race([glbWant(type), stall]).then(() => { if (glbWaits(type) && performance.now() - t0 >= 60000){ MODELS.failed.push('glb-' + type); modelIn(type); } OWNW.show--; ownWait(); });
}
// one model in: its bytes, the loading bar (the near queue's, and those counted), and those who wait for it
async function modelGet(el, near){
  const n = +el.dataset.b || 1, t = el.id.slice(4); let late = false; MODELS.busy.add(t);
  try { await dataGet(el, {priority:MODELS.come[t] ? 'high' : 'low'}); late = MODELS.failed.includes(el.id); }   // (late: given up already, and drawn as the kit since)
  catch (e){ MODELS.failed.push(el.id); try { if (typeof cloudErr === 'function') cloudErr('data: ' + (e && e.message || e), 'boot', '', 'slow'); } catch (e2){} }
  MODELS.busy.delete(t);
  if (near || MODELS.counted.has(t)){ MODELS.got += n; modelsLabel(); }
  if (!late) modelIn(t);
}
// her model is in, or given up: nothing worked out while it was on its way is kept (vessel3d.js vesselFresh; the crew find her deck
// anew), and those who wait for it go on
function modelIn(t){
  if (VESSELS[t] && typeof vesselFresh === 'function'){ vesselFresh(t); if (typeof CREW3D !== 'undefined' && S && S.boat && S.boat.type === t) CREW3D.reset(); }
  for (const r of (MODELS.come[t] || []).splice(0)) r();
}
function bootDataLate(){
  if (MODELS.done || MODELS.started) return; MODELS.started = true; setInterval(ownWait, 300);
  // (one wanted before the queues were made goes with the rest, so her promise is kept)
  const late = dataLate(), ask = el => late(el) && askOnly(el.id.slice(4)) && !MODELS.come[el.id.slice(4)], els = dataEls();
  MODELS.nearQ = els.filter(el => !late(el)); MODELS.later = els.filter(el => late(el) && !ask(el)); MODELS.ask = els.filter(ask).concat([...document.querySelectorAll('script[data-src][data-ask][id^="glb-"]')]);
  MODELS.total += MODELS.nearQ.reduce((a, el) => a + (+el.dataset.b || 1), 0);
  const next = async q => { for (let el; (el = q.shift()); ) await modelGet(el, q === MODELS.nearQ); };
  const nq = MODELS.nearQ;
  Promise.all([next(nq), next(nq), next(nq)]).then(() => { MODELS.near = true; modelsLabel(); for (const r of MODELS.wait.splice(0)) r();
    return Promise.all([next(MODELS.later), next(MODELS.later), next(MODELS.later)]); }).then(() => { MODELS.done = true; for (const t in MODELS.come) if (!MODELS.busy.has(t)) for (const r of MODELS.come[t].splice(0)) r(); });
}
// the loading screen says how far the models are once the 3D view waits for them (the letter and the start place are off it)
function modelsLabel(){ ldBar(); }
// The time away played in behind the loading screen (O5 of docs/planer/oppstart.md, Magnus 14.12.2026: «it's a bit jarring for some
// players to watch the game jump around while the client catches up»). The time the game was closed is played in bits of 250 ms
// (ui/08-actions.js catchUp, CATCH_LEFT); while some is left after the first bit, the loading screen stands over the game with what is
// played: at the start it stays up after the 3D view is ready (hooks.onView, ui/10-rod-acts.js, asks catchHold), and when a tab or a
// phone that slept comes back it comes up again. Nothing in the game waits for it: it only covers what is played.
const CATCHS = {on:false, left0:0, away:0, timer:0, then:null, boot:false, last:0, moved:0, quit:false};
// (it gave up, the waters that did not come: not again for this time away, or it would come and go every half minute; what calls it
// asks again when all is played. On a wake, only when more is left than the next bit plays, so it never flashes)
function catchWatch(){ if (!CATCH_LEFT){ CATCHS.quit = false; return; } if (!booting() && !CATCHS.on && !CATCHS.quit && CATCH_LEFT > 3000) catchShow(); }
function catchHold(then){ if (typeof CATCH_LEFT !== 'undefined' && CATCH_LEFT > 0 && !CATCHS.quit){ CATCHS.then = then; catchShow(); } else then(); }
function catchShow(){
  const ld = document.getElementById('loader'); if (!ld) return;
  if (!CATCHS.on){ CATCHS.on = true; CATCHS.left0 = Math.max(CATCH_LEFT, 1); CATCHS.away = typeof AWAYR !== 'undefined' && AWAYR ? AWAYR.realMs : CATCH_LEFT / GAME_RATE * 60000;
    CATCHS.boot = booting(); CATCHS.last = CATCH_LEFT; CATCHS.moved = performance.now();
    // (on a wake at once, not faded in over the game's first jump: the fade back when it goes)
    if (ld.classList.contains('gone')){ ld.style.transition = 'none'; ld.classList.remove('gone'); void ld.offsetWidth; requestAnimationFrame(() => { ld.style.transition = ''; }); }
    ld.classList.add('ldp'); }
  clearInterval(CATCHS.timer); CATCHS.timer = setInterval(catchTick, 200); catchTick();
}
function catchText(ms, pct, en){
  const h = ms / 3600000, n = h >= 36 ? Math.round(h / 24) : Math.max(1, Math.round(h)), d = h >= 36;
  const span = en ? (d ? n + ' days' : n === 1 ? 'hour' : n + ' hours') : (d ? 'de siste ' + n + ' dagene' : n === 1 ? 'den siste timen' : 'de siste ' + n + ' timene');
  return (en ? 'Playing the last ' + span + ' you were away … ' : 'Spiller av ' + span + ' du var borte … ') + pct + ' %';
}
function catchTick(){
  const ld = document.getElementById('loader'), left = typeof CATCH_LEFT !== 'undefined' ? CATCH_LEFT : 0;
  // (the last minute is played: one turn more, so the 3D view draws her where she is now before the screen goes; nothing was drawn under it)
  if (!left && CATCHS.last && CATCHS.on && !document.hidden && typeof G3 !== 'undefined' && G3.isActive()){ CATCHS.last = 0; setTimeout(catchTick, 40); return; }
  // (no minute played for 30 s, the waters of a boat that do not come: the screen goes and the game shows, as before, so it never stands
  // for good; longer than Autonav's own wait, 20 s, sailWaiting. A page out of sight plays nothing, so that time does not count; nor does
  // the search for a plan's way, which has its own end, drWaiting)
  if (left !== CATCHS.last || document.hidden){ CATCHS.last = left; CATCHS.moved = performance.now(); }
  const still = performance.now() - CATCHS.moved, way = still > 3000 && typeof drWaiting === 'function' && drWaiting();
  if (!ld || !left || (still > 30000 && !way)){ if (left) CATCHS.quit = true; clearInterval(CATCHS.timer); CATCHS.timer = 0; if (!CATCHS.on) return; CATCHS.on = false;
    const then = CATCHS.then; CATCHS.then = null; if (then) then(); else if (!OWNW.on) ld.classList.add('gone'); if (OWNW.on) ldCover(true); return; }
  const f = Math.min(1, Math.max(0, 1 - left / CATCHS.left0)), pct = Math.round(f * 100), now = performance.now();
  // (at the start the bar is near its end already and only goes forward: the last 5 %; a tab that woke has the whole bar)
  const p = CATCHS.boot ? Math.max(LDBAR.p, 95 + 5 * f) : Math.max(4, 100 * f); if (CATCHS.boot) LDBAR.p = p;
  ld.style.setProperty('--ldp', p.toFixed(1) + '%');
  const s = ld.querySelector('.ld-s'), tx = typeof simAreaReady === 'function' && !simAreaReady() ? (ldEn() ? 'Loading the map round the boat …' : 'Laster kartet rundt båten …') : way ? (ldEn() ? 'Finding the way for your boats …' : 'Finner veien for båtene dine …') : catchText(CATCHS.away, pct, ldEn());
  if (s && s.textContent !== tx) s.textContent = tx;
  if (LDBAR.tips) ldTip(ld, now);
}
// The loading screen's bar (O3 of docs/planer/oppstart.md, #519): one bar from 0 to 100 over both waits, moved by the bytes that have
// come, never back. 0-12: the page itself (styles.css creeps it; no script runs yet); 12-45: the map's packs and the data the start
// waits for, to Father's letter; 45-95: the models the 3D view waits for (MODELS) and the packs round the start place; 95-100: the 3D
// view being built. The weights are the 7.9 s and 10.8 s measured on good 4G (docs/planer/oppstart.md). A part with nothing new
// creeps a little towards its end, so the bar never stands still, and never past it.
const LD_STAGE = {'kart og data':['Laster kysten …', 'Loading the coast …'], 'innlogging og skyen':['Logger inn …', 'Signing in …'],
  'kartet rundt lagringen':['Laster kartet rundt båten …', 'Loading the map round the boat …'], 'spillet bygges':['Gjør klar spillet …', 'Getting the game ready …']};
function ldBarAt(){
  const m = typeof MAPD !== 'undefined' ? MAPD : {}, mw = m.want || 0, mg = m.got || 0;
  if (!BOOTW.done){ const w = mw + LDBAR.dw, g = mg + Math.min(LDBAR.dg, LDBAR.dw); return [12, 45, w ? g / w : 0]; }
  if (!LDBAR.base) LDBAR.base = {w:mw, g:mg};   // (the packs asked for after the letter: round the start place)
  if (MODELS.near && ![...MODELS.need].some(glbWaits)) return [95, 100, 0];   // (the near ones and those round the start place in; 3D's own packs keep coming after: they are not the wait, and one that never comes must not hold the bar)
  const w = MODELS.total + mw - LDBAR.base.w, g = MODELS.got + mg - LDBAR.base.g;
  return [45, 95, w ? g / w : 0];
}
function ldBar(){
  const ld = document.getElementById('loader'); if (!ld) return;
  if (ld.classList.contains('gone')){ clearInterval(LDBAR.timer); LDBAR.timer = 0; return; }
  if (CATCHS.on || OWNW.on) return;   // (the time away played in behind it writes the bar and the status, O5; and «Henter båten …» is ldCover's own)
  let [a, b, f] = ldBarAt(); const now = performance.now();
  if (a < LDBAR.a){ [a, b, f] = [LDBAR.a, LDBAR.b, 0]; } else { LDBAR.a = a; LDBAR.b = b; }   // (a part never goes back: a pack asked for late does not turn the status back)
  const want = a + (b - a) * Math.min(1, Math.max(0, f));
  if (!LDBAR.p){   // (where the page's own creep had come to: from there, never back)
    const bar = ld.querySelector('.ld-bar'), w = bar && bar.getBoundingClientRect().width, c = w ? parseFloat(getComputedStyle(bar, '::after').width) / w * 100 : 0;
    LDBAR.p = Math.max(1, Math.min(12, c || 0)); ld.classList.add('ldp');
  }
  if (want > LDBAR.p + 0.1){ LDBAR.p = want; LDBAR.moved = now; }
  else if (now - LDBAR.moved > 1500) LDBAR.p += (b - 1 - LDBAR.p) * 0.01 * (LDBAR.p < b - 1 ? 1 : 0);
  LDBAR.p = Math.min(100, LDBAR.p); ld.style.setProperty('--ldp', LDBAR.p.toFixed(1) + '%');
  const s = ld.querySelector('.ld-s'), st = BOOTW.done ? (a < 95 ? ['Laster båter og havner …', 'Loading boats and harbours …'] : ['Gjør klar 3D-bildet …', 'Getting the 3D view ready …']) : LD_STAGE[BOOTW.stage];
  ldTip(ld, now);
  if (s && st && s.textContent !== st[ldEn() ? 1 : 0]) s.textContent = st[ldEn() ? 1 : 0];
}
// The loader can tick while the map is still on its way. Use the same language as sign-in until bootGame loads the player's choice.
function ldEn(){ return cloudLang() === 'en'; }
// The hints under the bar (#519 part 2): one list, Norwegian and English. A new player gets the first group, a player with a game saved
// on this device the second. Each says only what the game does (the source after it), and none needs the game's state.
const LD_TIPS = [
  [['Klokka i spillet går seks ganger så fort som den ekte: en spilltime er ti minutter.', 'The game\'s clock runs six times as fast as the real one: a game hour is ten minutes.'],   // core/01-world.js GAME_RATE
   ['Du handler tre steder: i utstyrsbutikken, på fiskemottaket og på verftet.', 'You trade in three places: the tackle shop, the fish plant and the yard.'],   // docs/handelssteder.md
   ['Autonav seiler ruta for deg og finner veien rundt grunner og skjær.', 'Autonav sails the route for you and finds the way round shallows and rocks.'],   // core/05-vessels.js sailWaiting
   ['Lina fisker mest de første timene. Etter seks til åtte spilltimer har den nesten alt den kan få.', 'A longline fishes most in its first hours. After six to eight game hours it has nearly all it will get.'],   // src/handbok/line-staatid.json
   ['Levende fisk over kvoten på juksa og line slippes ut igjen av seg selv.', 'Live fish over the quota on the jig and the line is released by itself.']],   // core/02-species-gear.js REL_RULE, relLive
  [['Redskapet fisker videre mens spillet er lukket. Tida går for alle i den samme verdenen.', 'Your gear keeps fishing while the game is closed. Time runs for everyone in the same world.'],   // ui/08-actions.js catchUp, WCLOCK
   ['Kystvakta kan komme langs siden for kontroll. Hold fangsten innenfor kvoten og bifangstreglene.', 'The coast guard may come alongside for an inspection. Keep the catch within the quota and the bycatch rules.'],   // core/03e-rules.js kvCheck
   ['Et spilldøgn er fire ekte timer.', 'A game day is four real hours.'],   // core/01-world.js GAME_RATE
   ['Lina fisker mest de første timene. Etter seks til åtte spilltimer har den nesten alt den kan få.', 'A longline fishes most in its first hours. After six to eight game hours it has nearly all it will get.']]];
const LD_TIP_MS = 7000;
function ldTip(ld, now){
  if (!LDBAR.tips){
    let back = false; try { back = localStorage.getItem(KEY) !== null; } catch (e){}   // (a game saved on this device: only whether there is one)
    LDBAR.tips = LD_TIPS[back ? 1 : 0];
    const el = document.createElement('p'); el.className = 'ld-tip'; el.setAttribute('aria-live', 'polite');
    const bot = ld.querySelector('.ld-bot'); if (!bot) return; bot.appendChild(el);
  }
  const el = ld.querySelector('.ld-tip'); if (!el) return;
  const cur = () => LDBAR.tips[LDBAR.tip][ldEn() ? 1 : 0];
  if (LDBAR.fade) return;
  if (now - LDBAR.tipAt < LD_TIP_MS){ if (LDBAR.tip >= 0 && el.textContent && el.textContent !== cur()) el.textContent = cur(); return; }   // (a save in the other language came in: at once)
  LDBAR.tip = LDBAR.tip < 0 ? Math.floor(Math.random() * LDBAR.tips.length) : (LDBAR.tip + 1) % LDBAR.tips.length; LDBAR.tipAt = now;
  if (!el.textContent){ el.textContent = cur(); return; }
  LDBAR.fade = true; el.classList.add('out'); setTimeout(() => { el.textContent = cur(); el.classList.remove('out'); LDBAR.fade = false; }, 350);
}
// The packs round everything the saved game holds. It runs again after the cloud gate (08.10.2026, a player on a new PC: the cloud save
// is put in place only then, and its boat may lie in a tile the first round never asked for: «mask block 105,20 is not loaded»).
async function bootMapLoad(){
  const saved = load(), pts = [], ways = []; bootgNote(saved);
  for (const v of saved && saved.fleet && saved.fleet.length ? saved.fleet : saved ? [saved] : []){
    const b = v.boat; if (b && b.pos) pts.push(b.pos); for (const w of [...((v.plan && v.plan.wps) || []), ...((v.ops && v.ops.wps) || []), ...(v.draft || [])]) pts.push(w);
    // and the way along the plan still ahead and the draft (07.11.2026): the start's check of the plan (legClear in bootGame) and the
    // chart's drawing of the draft (renderDyn) read the whole leg, and the packs round its ends left out the middle of a long one
    // (Adrian 05.11.2026: «mask block … is not loaded», and the page loaded again for it). The same pieces as the route finder and the
    // draft's hazards (lnetLoad, core/11c-leinett.js: 5 km of the leg at a time, half a kilometre round it)
    if (b && b.pos){ const i0 = v.plan ? v.plan.idx || 0 : 0;
      if (v.plan && v.plan.wps && v.plan.wps.length > i0) ways.push([b.pos].concat(v.plan.wps.slice(i0)));
      if (v.draft && v.draft.length) ways.push([b.pos].concat(v.draft)); } }
  for (const s of (saved && saved.sets) || []) if (s.a && s.b) pts.push(setMid(s));
  // Senja's harbours (a new game starts in Finnsnes before the player picks a place, ui/08c-start.js), the saved home and the grounds
  // (the talk on the quay weighs them all); not the coast's receivers, which would be the whole coast's packs
  for (const q of PORTS) if (!q.coastal) pts.push(q.p); for (const g of GROUNDS) pts.push(g.p);
  { const h = saved && saved.home && portById(saved.home); if (h) pts.push(h.p); }
  // a read that lands in a pack not in yet (the coast reader looks a little beyond the radius, 08.10.2026: «mask block 105,20 is not loaded»)
  // loads that pack and goes again; a pack that does not come is tried again by mapFetch before it gets here
  for (let t = 0; ; t++){
    // packs the last start found missing too late (the catch at the bottom remembers them for this tab and loads the page again)
    let late = []; try { const L = JSON.parse(sessionStorage.getItem('dsb_needpk') || '[]'); late = [...MAPD.byTile.values()].filter(pk => L.includes(pk.file)); } catch (e){}
    try { await Promise.all([mapLoad(MAPD.core), ...pts.map(p => mapNeed(p, MAPD.simR)), ...ways.map(P => lnetLoad(P)), ...late.map(mapLoad)]); break; }
    catch (e){ if (t >= 8) throw e; if (e && e.pk) await mapLoad(e.pk); else await new Promise(res => setTimeout(res, 1000)); }
  }
  DEPTH = true;
  // the chart's coast over the whole frame (H1b R2) comes after the start, so the start waits no longer for it
  if (MAPD.chart0) setTimeout(chart0Load, 4000);
}
// (the chart is told when it comes: a chart painted while this load was under way asked for no load of its own, chartPath0 in
// 03a-chart.js, so nothing painted it again, and the whole country stood without land until the view was moved; charttest saw it as
// «Hardangervidda er sjø», 12.11.2026)
function chart0Load(){ return mapLoad(MAPD.chart0).then(() => { if (typeof chartCame === 'function') chartCame(null); }, e => console.error(e)); }
function bootGame(){
S = load(); tabMark();   // this page has the game now (an older page left open stops: tabMine, 02-format-state.js)
// the fish plants' morning price messages (gone 13.10.2026) leave the phone's message list too
if (S && S.msgs) S.msgs = S.msgs.filter(m => !/^God morgen! Vi betaler /.test(m.no || ''));
// the coast radio is no longer kept among the messages (21.10.2026): what it has sent moves to the deck log's list
if (S && S.msgs && S.msgs.some(m => m.from === 'Kystradio')){ S.radio = (S.radio || []).concat(S.msgs.filter(m => m.from === 'Kystradio').map(({t, from, no, en}) => ({t, from, no, en}))).slice(-40); S.msgs = S.msgs.filter(m => m.from !== 'Kystradio'); }
// told once, when the save's years moved with the calendar (calMigrate)
if (S && S.calTell){ delete S.calTell; if (Array.isArray(S.msgs)) S.msgs.push({t:S.t || 0, from:gameName(S.lang), read:false,
  no:'Kalenderen i spillet er stilt: året er nå 2026, med årets ekte kvoter og regler. Alt du eier, er som før: penger, båter, redskap, mannskap og lån. Det du har fisket og tjent til nå, står som 2025 i regnskapet og i skatten. Regnskapsåret 2025 avsluttes som ved et vanlig nyttår, og du starter 2026 med nye kvoter.',
  en:'The game\'s calendar has been set: the year is now 2026, with the year\'s real quotas and rules. Everything you own is as before: money, boats, gear, crew and loans. What you have fished and earned so far stands as 2025 in the books and for the tax. The financial year 2025 is closed as at any new year, and you start 2026 with new quotas.'}); }
if (S){ awayMs = Date.now() - (S.lastReal || Date.now()); } else S = newState();
if (BOOTG.safe) bootgSafe();   // the starts before locked (BOOTG above): the routes stop before the time away is played
// the skiff is only bought at the yard (05.10.2026, Jonas: «Den båten der skal kun være tilgjengelig for kjøp i verftet … For alle
// brukere»): a save that still sails the free aluminium skiff it started with (the start boat until 04.10.2026: the first vessel, never
// traded, S.owned just ['skiff'] or not kept yet) gets Father's old wooden boat instead, and what does not fit her (the 90 hp outboard)
// is paid back at its price. A skiff bought at the yard stays: S.owned is only this migration's mark, ['trebat'] in every save begun
// after 04.10.2026 (newState), and nothing else reads it, so a purchase no longer adds to it (Ø7; the add in core/03-simulation.js
// addVessel goes when havsteget H2 is out). (A save migration about one old type by name, which the rule against branching on type
// names in game logic, vesseltest, does not cover.)
{ const v0 = S.fleet && S.fleet.length ? S.fleet[0] : null, on = fn => v0 ? withVessel(v0, fn) : fn(), OLD = 'skiff', isOld = t => !t || t === OLD;
  if ((!S.owned || (S.owned.length === 1 && isOld(S.owned[0]))) && on(() => isOld(S.boat.type))){
    let back = 0;
    on(() => { const b = S.boat; b.type = 'trebat'; b.fuel = Math.min(b.fuel || 0, VESSELS.trebat.fuelCap); b.engH = 0; b.svcAt = 0;
      for (const q of Object.keys(EQUIP)) if (S.equip && S.equip[q] && !equipFits(q, 'trebat')){ back += EQUIP[q].price * (EQUIP[q].multi ? S.equip[q] : 1); S.equip[q] = EQUIP[q].multi ? 0 : false; } });
    S.owned = ['trebat']; book('redskap', back, 'Utstyr tilbakebetalt', 'Equipment paid back');
    log('Aluminiumsskiffen kan nå bare kjøpes på verftet. Du har fått fars gamle trebåt i stedet' + (back ? ', og ' + kr(back) + ' tilbake for utstyr som ikke passer i henne' : '') + '.',
      'The aluminium skiff can now only be bought at the yard. You have Father’s old wooden boat instead' + (back ? ', and ' + kr(back) + ' back for gear that does not fit her' : '') + '.');
  } }
{ const fixW = w => { if (w && w.port){ const q = portById(w.port); if (q){ w.x = q.p.x; w.y = q.p.y; } } };
  // (a harbour that is no longer there, a place moved before its id was kept, 13.11.2026: the nearest one, as for a boat on land)
  if (S.home && !portById(S.home)) S.home = (nearestPort(S.boat.pos && isFinite(S.boat.pos.x) ? S.boat.pos : PORTS[0].p) || {}).id || null;
  if (S.boat.status === 'port'){ let q = portById(S.boat.port); if (!q){ q = nearestPort(S.boat.pos && isFinite(S.boat.pos.x) ? S.boat.pos : PORTS[0].p, S.boat.type); S.boat.port = q.id; } S.boat.pos = {x:q.p.x, y:q.p.y}; S.trail = [{x:q.p.x, y:q.p.y, port:q.id}]; }
  (S.draft || []).forEach(fixW); if (S.plan) S.plan.wps.forEach(fixW); S.trail.forEach(fixW);
  // real coastline: anything that now sits on land is brought back to a harbour
  if ((S.draft || []).some(w => isLand(w))) S.draft = [];
  // (the route's legs ahead of her, by the route panel's rule: legClearMemo, which lets a leg over a sealed harbour's own fill through,
  // quayLandLeg. Not the line from where she is to the next point: that is no leg of the route, and the sailing keeps her off land on
  // it by itself (groundCheck, the way out of a harbour, the track round a corner). With that line, a page loaded again while she left
  // her berth or rounded a point close to land put her back in the nearest harbour and took the route away; a hop paid for at Stripe
  // meanwhile could then not be made, and was refunded. Measured 27.11.2026: 5 of 41 harbours along the coast, for 1 to 28 s after the
  // cast-off, Stø among them, where one of the refunded hops was bought 17 s after the departure. tests/hoppskytest.py)
  const legOk = (a, w) => legClear(a, w) || (typeof quayLandLeg === 'function' && !!quayLandLeg(a, w));
  // (the leg she is on is checked only while she lies moored, from the harbour's point, where it is the route's own first leg. Under
  // way it is the sailing's: the point before hers is not always the leg's start (Autonav's ways round, sailReplan, obsSail and
  // landSail, put their points in from where she is), and the part behind her is not among the packs the start loads, bootMapLoad:
  // «mask block … is not loaded» would stop the start; the independent check 27.11.2026)
  const bb = S.boat, onLand = bb.status !== 'port' && isLand(bb.pos), pl0 = S.plan, moored = bb.status === 'port' || bb.status === 'unmooring';
  const badPlan = pl0 && pl0.wps.slice(pl0.idx).some((w, i, a) => { const p = i ? a[i - 1] : moored ? bb.pos : null; return isLand(w) || !!p && !legOk(p, w); });
  if (onLand || badPlan){
    const q = PORTS.slice().sort((a, b) => dist(a.p, bb.pos) - dist(b.p, bb.pos))[0];
    // (told, so it can be seen how often and from what: before, nothing said that a start had moved a boat; 27.11.2026)
    if (typeof cloudEvLater === 'function') cloudEvLater('boot_land', {land:!!onLand, plan:!!badPlan, st:bb.status, to:q.id, held:!!bb.hopHold});
    S.plan = null; bb.status = 'port'; bb.port = q.id; bb.pos = {x:q.p.x, y:q.p.y}; bb.v = 0; S.trail = [{x:q.p.x, y:q.p.y, port:q.id}];
    // (into the vessel's own copy too, as bootgSafe above: ensureFleet below binds the game to it again, and the route and the track
    // came back with it, so she lay moored in the harbour with the route over land still on her; 27.11.2026)
    if (S.fleet && S.fleet.length) storeVessel(curVessel());
    log('Kartet eller en kai er endret, og ruta gikk over land. Båten er flyttet til ' + q.name + '.', 'The chart or a quay has changed, and the route crossed land. The boat was moved to ' + q.name + '.');
  } }
{ const d = newState(); for (const k of ['equip', 'crew', 'loan', 'member', 'msgs', 'sales', 'order', 'owned', 'stock', 'marks', 'jobs', 'prep', 'tripBuff', 'draftDep', 'navrows', 'company', 'boatName', 'tut', 'incidents', 'lore', 'tattoos', 'tat', 'sets', 'gseq', 'ops', 'lic', 'qseed', 'haill', 'pubE', 'target', 'streak', 'clothes', 'orders', 'rep', 'bors', 'cevt', 'workLog']) if (S[k] === undefined || (k === 'stock' && !S[k])) S[k] = d[k];
  if (!S.fm) S.fm = fmInit();   // blad B from the landing notes kept, and at once for a company that already has a closed-group right
  if (!adminOk()){ S.mult = 1; if (S.settings) S.settings.manual = false;   /* (no manual helm for players, Jonas 16.11.2026: routes in the chart plotter only) */ if (S.adm){ S.adm.noEnergy = false; S.adm.hopp = false; } }   // (the fast-forward test switch too, HO2)
  // one clock for everyone (core/01-world.js): no pace of one's own, and the world's seed for the quota years, stocks and sellers
  if (WCLOCK.on){ S.mult = 1; S.qseed = WORLD_SEED; }   // the Admin app's pace and energy are only Jonas's (cloud adminOk)
  if (!S.boat.type) S.boat.type = 'trebat'; if (S.boat.engH === undefined){ S.boat.engH = 0; S.boat.svcAt = 0; }
  delete S.settings.bleed;   // never used; the fish is always bled at the rail
  if (typeof S.tut === 'number') S.tut = 0;   // saves from before «Første tur» are not sent through it
  // 06.11.2026 (Ø11.5, V6 A, Jonas 28.10.2026): what the rules ask for follows the boat; a save from before gets what is missing, free
  // (applyVessel keeps it so from here on: core/02-species-gear.js reqFill)
  { const got = new Set(), fill = (eq, b) => { if (eq && b && b.type) for (const k of reqFill(eq, b.type)) got.add(k); };
    fill(S.equip, S.boat); for (const v of S.fleet || []) if (v.equip && v.boat) fill(v.equip, v.boat);
    if (got.size){ const nm = l => [...got].map(k => EQUIP[k].name[l]).join(', ');
      log('Påbudt utstyr følger nå båten, og det som manglet, er montert gratis: ' + nm('no') + '.', 'Required equipment now comes with the boat, and what was missing has been fitted free: ' + nm('en') + '.'); } }
  karRefund(); applyVessel(); if (!S.settings.chart) S.settings.chart = S.settings.plotter && S.equip.plotter ? 'fish' : 'nav'; if (S.settings.heatSp && !HEAT.sp.includes(S.settings.heatSp)) delete S.settings.heatSp;
  if (S.boat.status === 'port' && portById(S.boat.port)){ const pp = portById(S.boat.port).p; S.boat.pos = {x:pp.x, y:pp.y}; }
  // a boat over 15 m at a rorbu (from before SITE_MAXLEN, 13.11.2026: the 21 m coastal vessel lay there with too little water to get out):
  // at the nearest harbour that takes her, told in the log
  const siteOut = () => { const b = S.boat; if (b.status !== 'port' || siteFits(b.type, b.port) || !isRorbu(b.port)) return; const R = portById(b.port), at = R ? R.p : b.pos;
    const q = PORTS.filter(p => !p.rorbu && portFits(p, b.type)).sort((x, y) => dist(x.p, at) - dist(y.p, at))[0]; if (!q) return;
    b.port = q.id; b.berth = 'main'; b.pos = {x:q.p.x, y:q.p.y}; b.dyn = null; if (b === S.boat) S.trail = [{x:q.p.x, y:q.p.y, port:q.id}];
    const w = siteWhy(b.type, R ? R.id : b.port) || ['', '']; log(w[0] + ' «' + (S.boatName || '') + '» er flyttet til ' + q.name + '.', w[1] + ' «' + (S.boatName || '') + '» was moved to ' + q.name + '.'); };
  // (a standing plan whose home is gone: a Driftsplan 3 plan stops, and finds a new home when it is started again, plan3Make; an old v4
  // plan is left as it is, so plan2Ops → plan3Retire winds it up with its own message: a running one hauls, lands at its plant and lies
  // there, which it could not if it were switched off here, the code review of steg 133)
  const planHomeGone = (o, w) => { if (o.v !== DRV3) return; o.on = false; o.home = null;
    log(w[0] + ' Driftsplanen er stoppet; start den igjen, så finner den et nytt hjem.', w[1] + ' The operating plan is stopped; start it again, and it finds a new home.'); };
  // (a route that ends at a rorbu taken away, siteGone: she stops where the route ends instead, told in the log; steg 126, 15.11.2026)
  const goneWay = () => { for (const L of [S.plan && S.plan.wps, S.draft]){ const e = L && L.length ? L[L.length - 1] : null; if (!e || !e.port || !siteGone(e.port)) continue;
    const w = siteWhy(S.boat.type, e.port) || ['', '']; e.port = null; e.leia = true; delete e.berth; if (L === S.draft) continue; log(w[0] + ' Ruta ender der den gikk, utenfor.', w[1] + ' The route ends where it went, off the shore.'); }
    // (and a standing plan with that rorbu as home: stopped, said why; its trips home went there while the game was closed, the kontroll
    // of steg 126; planHomeGone)
    const o = S.ops; if (o && o.home && siteGone(o.home)) planHomeGone(o, siteWhy(S.boat.type, o.home) || ['', '']); };
  // (a boat, a route or a standing plan's home at a berth in one of the coast's harbours, shut to the players since 15.11.2026, Jonas: «de
  // 3300 kaiene skal ikke være tilgjengelige for ekte brukere», 07e-havn.js HAVN.shut: the boat moved to the nearest place that takes
  // her, the route ending off the shore, the plan stopped for a new home; the berth let go, each told in the log)
  const berthOut = () => { if (!HAVN.shut) return; const b = S.boat, held = new Set();
    if (b.status === 'port' && isBerth(b.port)){ const B = portById(b.port), at = B ? B.p : b.pos, old = b.port;
      const q = PORTS.filter(p => !p.rorbu && portFits(p, b.type)).sort((x, y) => dist(x.p, at) - dist(y.p, at))[0];
      if (q){ b.port = q.id; b.berth = 'main'; b.pos = {x:q.p.x, y:q.p.y}; b.dyn = null; b.anch = null; if (b === S.boat) S.trail = [{x:q.p.x, y:q.p.y, port:q.id}]; held.add(old);
        log(HAVN_WHY[0] + ' «' + (S.boatName || '') + '» er flyttet til ' + q.name + '.', HAVN_WHY[1] + ' «' + (S.boatName || '') + '» was moved to ' + q.name + '.'); } }
    // (every point of the route, not only its end: a standing plan's day can have its home before the grounds, the kontroll of steg 126)
    for (const L of [S.plan && S.plan.wps, S.draft]){ let n = 0; for (const e of L || []){ if (!e || !isBerth(e.port)) continue;
      held.add(e.port); e.port = null; e.leia = true; delete e.berth; n++; } if (n && L !== S.draft) log(HAVN_WHY[0] + ' Ruta går forbi der, uten å legge til.', HAVN_WHY[1] + ' The route passes there without mooring.'); }
    // (and the trail: the way home along it, startReturn, ended at the berth she left from)
    for (const q of S.trail || []) if (q && isBerth(q.port)){ held.add(q.port); q.port = null; }
    const o = S.ops; if (o && isBerth(o.home)){ held.add(o.home); planHomeGone(o, HAVN_WHY); }
    for (const id of held) havnFree(id); };
  // (a boat over 21 m at a yard that is a small one since steg 326: at the nearest yard that takes her; a route that ends there stops off it, and a plan
  // with it as home is stopped, each told in the log)
  const yardOut = () => { const b = S.boat, at = b.port, w = b.status === 'port' && yardSmall(portById(at), b.type) ? placeWhy(portById(at), b.type) : null, q = yardMove();
    if (q) log(w[0].split('. ')[0] + '. «' + (S.boatName || '') + '» er flyttet til ' + q.name + '.', w[1].split('. ')[0] + '. «' + (S.boatName || '') + '» was moved to ' + q.name + '.');
    for (const L of [S.plan && S.plan.wps, S.draft]) for (const e of L || []) if (e && e.port && yardSmall(portById(e.port), b.type)){ const y = placeWhy(portById(e.port), b.type); e.port = null; e.leia = true; delete e.berth; if (L !== S.draft) log(y[0], y[1]); }
    const o = S.ops; if (o && o.home && yardSmall(portById(o.home), b.type)) planHomeGone(o, placeWhy(portById(o.home), b.type)); };
  if (!(S.fleet && S.fleet.length)){ siteOut(); goneWay(); berthOut(); shallowOut(); yardOut(); }
  if (S.fleet && S.fleet.length){ ensureFleet(); for (const v of S.fleet) withVessel(v, () => { siteOut(); goneWay(); berthOut(); shallowOut(); yardOut(); if (S.boat.status === 'port' && !portById(S.boat.port)) S.boat.port = nearestPort(S.boat.pos && isFinite(S.boat.pos.x) ? S.boat.pos : PORTS[0].p, S.boat.type).id;   /* (the fleet's other vessels as the boat above, 13.11.2026) */ if (S.boat.status === 'port' && portById(S.boat.port)){ const pp = portById(S.boat.port).p; S.boat.pos = {x:pp.x, y:pp.y}; } }); mktYardFix(); } else ensureFleet(); }
// every vessel gets its gear locker (saves from before passive gear have none, also on vessels that are not bound)
for (const v of S.fleet) withVessel(v, () => { if (!S.pgear) S.pgear = newPGear(); });
// 08.10.2026: one pot only, the big one («Krabbeteiner»); small pots aboard and in the sea become big ones
// 08.10.2026: gear care (core/10b-gearcare.js): the line's condition and hooks, the pots' condition, hooks in the store and the jig sets
for (const v of S.fleet) withVessel(v, () => { if (S.pgear) careInit(S.pgear); });
// 08.10.2026: the electric hauler is gone; whoever had one gets a line hauler and a pot hauler instead (the same jobs)
if (S.equip && S.equip.elhaler){ S.equip.linehaler = true; S.equip.teinehaler = true; }
if (S.equip) delete S.equip.elhaler;
// 08.10.2026: the yard's «Klargjøring til neste tur» jobs are gone; one still queued in an old save is dropped
for (const v of S.fleet) withVessel(v, () => { if (S.jobs) S.jobs = S.jobs.filter(j => j.kind !== 'prep'); S.prep = {}; S.tripBuff = null; });
for (const v of S.fleet) withVessel(v, () => { const p = S.pgear.pots; if (p.small){ p.big = (p.big || 0) + p.small; } delete p.small; if (!p.big) p.big = 0; });
// (tilbakemelding #1622, 20.12.2026: only the old small pots; this turned the wrasse strings and the snow crab strings in the sea into crab
// pots on every load, and the wrasse pots could then not be hauled without a pot hauler. A wrasse string it already turned is known by
// having no bait, which every crab pot set has, startSet; S5)
for (const s of S.sets || []) if (s.kind === 'teine'){ if (!POTS[s.pot]) s.pot = 'big'; else if (s.pot === 'big' && !s.bait) s.pot = 'lep'; }
// 09.11.2026 (OB1, Jonas: «Jeg tror ikke den trebåten skal kunne holde på med krabbeteiner. Det har den åpenbart ikke plass til»): the wooden
// boat and the skiff have no pots in their datasheet any more; what a save has of them goes ashore and is paid back (core/10-gear.js
// potsUnfit: the pots in port once none are in the sea, the pot hauler and the crab tank at the next yard; every game hour after this too)
for (const v of S.fleet) withVessel(v, potsUnfit);
// 09.11.2026 (OB6, Jonas: «Jeg tenker denne båten maks skal kunne ha 2 juksamaskiner og 2 mann ombord»): a boat whose datasheet now
// takes fewer jigging machines or hands than a save has aboard (the snekke: two machines, you and one more): the machines over go ashore
// and are paid back at what they cost, and the hands over sign off, as when changing boats (phone/13-mannskap-bank-meld.js)
for (const v of S.fleet) withVessel(v, () => { const V = S.boat && VESSELS[S.boat.type]; if (!V) return;
  // (valg 31 A, Jonas 10.11.2026: «Valg A»: the used hurtigsjark takes three reels, where the tiers give nothing, EQUIP.jukseLv fit.jig 4:
  // the tier bought for her reels is paid back at what it cost, before the reels over go ashore at the plain price)
  const lv = Math.round(+S.equip.jukseLv || 1);
  if (lv > 1 && !equipFits('jukseLv', S.boat.type)){ let kr0 = 0; for (let i = 1; i < lv; i++) kr0 += EQUIP.jukseLv.tiers[i].kr * Math.max(0, S.equip.jukse || 0);
    delete S.equip.jukseLv; if (kr0 > 0){ book('redskap', kr0, 'Trinnet på juksamaskinene kjøpt tilbake', 'The reels\' tier bought back');
      log('«' + S.boatName + '» har plass til ' + V.jukseMax + ' juksamaskiner, og én person passer dem uten ' + lc1(EQUIP.jukseLv.tiers[lv - 1].no.replace(/^Juksamaskiner med /, '')) + '. Trinnet er kjøpt tilbake for ' + kr(kr0) + '.', 'The «' + S.boatName + '» has room for ' + V.jukseMax + ' reels, and one person tends them without ' + EQUIP.jukseLv.tiers[lv - 1].en.replace(/^Reels with /, '') + '. The tier was bought back for ' + kr(kr0) + '.'); } }
  // (OB12, the kyst15 from eight reels to four: a tier that gives nothing at the new count is paid back for every reel, and the tiers
  // she keeps for the reels that go ashore, core/10-gear.js jigTierBack; before only a tier that did not fit the boat at all was)
  // (and the reels over at their plain price, core/10-gear.js jigAshore: their tiers are in B.kr already, 02.12.2026)
  const A = jigAshore(S.boat.type, S.equip.jukse || 0, Math.round(+S.equip.jukseLv || 1));
  { const B = {lv:A.lv, kr:A.tierKr};
    if (B.kr > 0){ if (B.lv > 1) S.equip.jukseLv = B.lv; else delete S.equip.jukseLv; book('redskap', B.kr, 'Trinnet på juksamaskinene kjøpt tilbake', 'The reels\' tier bought back');
      log('«' + S.boatName + '» har plass til ' + V.jukseMax + ' juksamaskiner. Det du betalte for trinn på maskinene som ikke gir noe med så mange, er kjøpt tilbake for ' + kr(B.kr) + '.', 'The «' + S.boatName + '» has room for ' + V.jukseMax + ' jigging reels. What you paid for tiers on the reels that give nothing with that many was bought back for ' + kr(B.kr) + '.'); } }
  const over = A.over;
  if (over > 0){ const kr0 = A.reelKr; S.equip.jukse -= over; book('redskap', kr0, 'Juksamaskiner tatt i land', 'Jigging reels taken ashore');
    log('«' + S.boatName + '» har plass til ' + V.jukseMax + ' juksamaskiner. ' + over + ' er tatt i land og kjøpt tilbake for ' + kr(kr0) + '.', 'The «' + S.boatName + '» has room for ' + V.jukseMax + ' jigging reels. ' + over + ' were taken ashore and bought back for ' + kr(kr0) + '.'); }
  while (S.crew && S.crew.length > (V.crewMax || 0)){ const c = S.crew.pop(); log(c.name + ' har mønstret av «' + S.boatName + '»: båten har plass til ' + (V.crewMax || 0) + ' i mannskapet.', c.name + ' has signed off the «' + S.boatName + '»: the boat has room for ' + (V.crewMax || 0) + ' crew.'); } });
// «Kaffe på kaia» was replaced by the daily login bonus on 01.10.2026: unused free pub rounds are paid out, borrowed deck tubs
// and the clean-hull bonus are gone, and the bonus starts at zero
if (S.daily){ const v = S.daily.pubV || 0; if (v > 0){ book('annet', v * PUB_COST, 'Ubrukte pubrunder', 'Unused pub rounds'); log('Kaffe på kaia er lagt ned. Du fikk ' + kr(v * PUB_COST) + ' for ' + v + (v > 1 ? ' ubrukte pubrunder.' : ' ubrukt pubrunde.'), '«Coffee on the quay» is gone. You got ' + kr(v * PUB_COST) + ' for ' + v + ' unused pub round' + (v > 1 ? 's.' : '.')); } delete S.daily; }
// trim was for good and free to try until 05.10.2026; now it is for a while and bought (core BOOSTS): the old fittings go
for (const v of S.fleet || []) if (v.boat) delete v.boat.boost; if (S.boat) delete S.boat.boost;
haillInit();   // (HS2 10.11.2026: an old save gets the copy of the server's haill empty, and what it was given before as S.haillOld, core haillInit)
if (S.haill && !HAILL[S.haill.type]) S.haill.type = 'haill';   // the halibut luck is gone (04.10.2026)
// brown crab is out of the game (04.10.2026): what an old save has in its holds goes, and the key now means king crab
if (!S.kc){ S.kc = 1; let kg = 0;
  for (const v of S.fleet) withVessel(v, () => { kg += S.hold.reduce((a, x) => a + (x.sp === 'krabbe' ? x.kg : 0), 0); S.hold = S.hold.filter(x => x.sp !== 'krabbe'); });
  if (kg > 0.05) log('Taskekrabben er tatt ut av spillet. ' + fmt(kg, 1) + ' kg i lasten er fjernet. Teinene fisker nå kongekrabbe.', 'Brown crab is out of the game. ' + fmt(kg, 1) + ' kg in the hold has gone. The pots now fish king crab.'); }
delete S.tubs; delete S.clean; delete S.rodN; delete S.rodBest; for (const v of S.fleet || []){ delete v.tubs; delete v.clean; }
// before 01.10.2026 a hauler fitting had no length and never finished (until NaN, saved as null), which kept the boat in port
for (const v of S.fleet) withVessel(v, () => { for (const j of S.jobs || []) jobOk(j); if (S.plan && S.plan.depAt != null && !Number.isFinite(S.plan.depAt)) S.plan.depAt = S.t; });
// a way round shallow water that was being found when the game was closed is never answered: the next minute finds it again (#97)
for (const v of S.fleet) withVessel(v, () => { if (S.plan && S.plan.replan) S.plan.replan = null; });
// before 30.09.2026 a standing-plan trip with you aboard counted as the hired skipper's, and the landing lost its access
for (const v of S.fleet) withVessel(v, () => { const b = S.boat; if (S.plan && S.plan.ops && (b.status !== 'port' || b.land) && meAboard()) S.tripOwner = true; });
view.cx = HOME.x0 + MAP_W * 0.56; view.cy = HOME.y0 + MAP_H * 0.5;
{ const bp = S.boat.pos; if (bp.x < HOME.x0 || bp.x > HOME.x1 || bp.y < HOME.y0 || bp.y > HOME.y1){ view.cx = bp.x; view.cy = bp.y; } }   // a boat away from Senja: the chart round her
{ const r = svg.getBoundingClientRect(); const asp = (r.width / r.height) || 1; view.z = clamp(MAP_H * asp / MAP_W, 0.8, 1.6); }
refreshAll();
if (!S.intro) showIntro();
else if (!S.boatName) showIntro(true);
else { S.opens = (S.opens || 0) + 1; setTimeout(nameNudge, 8000); }   // the openings of a started game (registering, naming the boat: ui/10f-cloud.js)
// the badges: a game played before them is ticked for what it has done, and the gifts come once the screen is free (core/09f-merker.js)
achSeed(); setTimeout(() => achCheck(), 6000);
// the catch-up waits for the simulation's data (simReady below), so the time away is played with the real depths
AWAY = !S.intro || !S.boatName ? 0 : awayMs > 6000 ? awayMs : 0;
if (WCLOCK.on && S.intro && S.boatName && worldT() - S.t > 1) AWAY = Math.max(AWAY, 6001);   // behind the world's clock: catchUp plays the gap
lastWall = Date.now();
streakTouch();
refreshAll();
// (19.12.2026, the check of PR #847: a page woken a new day saved the bonus at once, before the loop asked the account whether another
// device had the game, and lost its exact receipt; a passed tablet then got a choice between two saves it did not need. A page held,
// waiting or back from sleep, lastWall more than 8 s old as tick reckons a wake, keeps the bonus for the loop's next save)
document.addEventListener('visibilitychange', () => { if (!document.hidden && streakTouch()){ if (!TAB.held && !TAB.wait && Date.now() - lastWall <= 8000) save(); refreshAll(); } });
INSTR.show(); tab = 'route'; setBodyView(true);
// G3 comes from a later <script> (view3d.js): the clock starts when the whole page is read (it may be read already)
// the 3D view starts after Father's letter is put down: building it takes the main thread for seconds, and the letter's animation
// stood still meanwhile (ui/08b-letter.js)
// (the letter's time for first3d: when it is first seen here, within the 0.4 s of the look)
mapOnReady(() => { setInterval(tick, 200); const go3d = () => { const lt = document.getElementById('letter'); if (lt && !B3D.lt){ B3D.ltAt = performance.now(); B3D.lt = B3D.ltAt - bootAway(); if (document.hidden) B3D.lhAt = B3D.ltAt; }
  // (Ø3c, 09.11.2026: 2.5 s into the letter, when it has come in, G3.prep makes the context, and with KHR_parallel_shader_compile the
  // shaders, while it is read: view3d/18-setup.js prep)
  if (lt || document.getElementById('startPick')){ if (B3D.ltAt && performance.now() - B3D.ltAt > 2500 && G3.prep) G3.prep(); setTimeout(go3d, 400); } else G3.show(true, true); }; go3d(); });
// the simulation's data are in (bootMap), so the clock may run, and the time away is played
SIMREADY = true; CONT_D = null; renderBase(); panelDirty = true;
// the fish the gear took while the game was closed is reported to the shared world like any other (WSH.rec, core takeStock): the cloud is
// known since cloudGate, and worldStart, which also sets it, comes only after the game is built. Before 03.12.2026 the time away was
// played with it off, so a player who set nets, closed the game and came back to haul landed fish the server never heard was caught, and
// the cheat check (cheat_land, why: catch) marked him (tests/fangstboot.py)
if (typeof CLOUD !== 'undefined' && CLOUD.on) WSH.rec = true;
// (in bits of 250 ms, as the tick does, klynge:38184905: two weeks away played in one stretch here held a phone's page 14.5 s at the
// start, «Heng: spillet sto stille · kart»; what is left waits in CATCH_LEFT and the tick plays it, tests/hengboot.py)
if (AWAY){ catchUp(AWAY + Date.now() - BOOT_T, 250); AWAY = 0; refreshAll(); } lastWall = Date.now();
bootgSay();   // the safe start's line in the log (BOOTG above), at the time the player is back
loadRoads().then(r => { ROADS = r; scheduleStatic(); if (g3Live()) G3.roadsReady(); }).catch(e => console.error(e));
loadFine().then(f => { FINE = f; if (g3Live()) G3.fineReady(); }).catch(e => console.error(e));
}
// «Åpne i spillet» on the handbook's web pages (OV4, steg 243; tools/handbok/nett.mjs): ?hb=<id> opens the handbook on that page once the
// game is built. Only a game that has started: a new player meets the letter and the first trip first, and the link is let go (the
// handbook's own pages are a press away after). The address is cleaned at once, as ?verv and ?lag are (ui/10f-cloud.js), so a reload
// or a sign-in does not open it again. Counted as hblink {id, ok} (ok: the game was started, so it opened)
// (kept in the tab's sessionStorage until it is used: the start reloads itself for a map pack it lacked, dsb_needpk below, and the address
// is clean by then; the kontroll 14.12.2026)
const HB_LINK = (() => { const ok = id => /^[a-z0-9][a-z0-9-]{0,59}$/.test(id) ? id : null;
  try { const q = new URLSearchParams(typeof location !== 'undefined' && location.search || '');
    if (!q.has('hb')) return ok(String(sessionStorage.getItem('dsb_hb') || ''));
    const id = ok(String(q.get('hb') || '')); q.delete('hb'); history.replaceState(history.state, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash);
    if (id) sessionStorage.setItem('dsb_hb', id); return id; } catch (e){ return null; } })();
function hbLinkOpen(){
  if (!HB_LINK) return; try { sessionStorage.removeItem('dsb_hb'); } catch (e){}
  const ok = !!(S.intro && S.boatName);
  if (typeof cloudEvAny === 'function') try { cloudEvAny('hblink', {id:HB_LINK, ok}); } catch (e){}
  if (ok){ HBUI.side = HB_LINK; PHONE.open('handbok'); }
}
LDBAR.timer = setInterval(ldBar, 250);   // (the loading screen's bar: here, where every name above is in; its first tick after the map's first request)
bootMap().then(() => { bootDataLate(); bootStep('innlogging og skyen'); return cloudGate(); }).then(() => { bootStep('kartet rundt lagringen'); return bootMapLoad(); }).then(() => { bootStep('spillet bygges'); bootgIn(); bootGame(); bootDone(); try { hbLinkOpen(); } catch (e){ console.error(e); } cloudHooks(); cloudStart(); try { INSTALL.start(); } catch (e){} try { UPDATE.start(); } catch (e){} try { sessionStorage.removeItem('dsb_needpk'); } catch (e){} }).catch(e => { console.error(e);
  // a read in a pack that is not in: remember the pack and start again with it, a few times at most, before the player sees the error
  try { if (e && e.pk && e.pk.file){ const L = JSON.parse(sessionStorage.getItem('dsb_needpk') || '[]'); if (L.length < 8 && !L.includes(e.pk.file)){ L.push(e.pk.file); sessionStorage.setItem('dsb_needpk', JSON.stringify(L)); location.reload(); return; } } } catch (e2){} bootFail(e); });
// A start that fails never leaves the player stuck (Jonas 08.10.2026): what went wrong goes to the admin's error list, and the player can try
// again, start in safe mode (no 3D) or take back the game this device had before (the one now is kept as the one before, so it can be
// had again the same way)
function bootFail(e){
  const msg = String(e && e.message || e), en = (!/^no/.test((navigator.language || 'no').toLowerCase()) && !/^nb|^nn/.test((navigator.language || '').toLowerCase())) || (typeof gameLang === 'function' && gameLang() === 'en'), L = (no, eng) => en ? eng : no;
  BOOTW.done = true;   // (not stuck: it stopped, and says so)
  bootgOut();   // (an error with the dialog, not a lock: BOOTG does not count it; each button below starts its count again)
  try { if (typeof cloudErr === 'function') cloudErr('boot: ' + msg, 'boot', e && e.stack); if (typeof errStart === 'function') errStart(); } catch (e2){}   // (the game is not coming: what waited for it goes now)
  const safe = /safe/.test(location.hash), prev = (() => { try { return !!localStorage.getItem(KEY_PREV); } catch (e2){ return false; } })();
  loaderGone();   // the loading screen lies over the dialog otherwise
  const m = document.getElementById('modal'); if (!m) return; m.hidden = false;
  // a save this version cannot open (saveFremmed, core/01f-land.js; steg 345): a page from before its coast came, or the version the
  // emergency brake put back. The save lies as it was, so all there is to do is to get the newest version; the save before is not offered (a
  // forced start with it would go over the newer game on the account), nor the safe start, which opens the same save
  if (e && e.fremmed) m.innerHTML = '<div class="box"><h2>' + L('Spillet må oppdateres', 'The game needs an update') + '</h2><p>' +
    (/^v\d/.test(e.fremmed) ? L('Spillet ditt er lagret i en nyere utgave av spillet enn denne.', 'Your game was saved in a newer version of the game than this one.')
      : L('Spillet ditt er på en kyst som ikke er med i denne utgaven.', 'Your game is on a coast that is not in this version.')) + '</p><p>' +
    L('Last siden på nytt for å få den nyeste utgaven. Hjelper ikke det, så prøv igjen om en stund. Lagringen din er trygg, og ingenting er endret.',
      'Load the page again to get the newest version. If that does not help, try again in a while. Your save is safe, and nothing has been changed.') +
    '</p><div class="btns"><button id="bfRetry" class="btn">' + L('Last på nytt', 'Load again') + '</button></div></div>';
  else m.innerHTML = '<div class="box"><h2>' + L('Spillet startet ikke', 'The game did not start') + '</h2><p class="note">' + msg.replace(/</g, '&lt;') + '</p>' +
    '<p>' + L('Feilen er sendt til oss. Lagringen din er trygg.', 'The error has been sent to us. Your save is safe.') + '</p><div class="btns">' +
    '<button id="bfRetry" class="btn">' + L('Prøv igjen', 'Try again') + '</button>' +
    (safe ? '' : '<button id="bfSafe" class="btn">' + L('Start i sikker modus (uten 3D)', 'Start in safe mode (no 3D)') + '</button>') +
    (prev ? '<button id="bfPrev" class="btn">' + L('Hent forrige lagring', 'Take back the save before') + '</button>' : '') + '</div></div>';
  const on = (id, f) => { const b = document.getElementById(id); if (b) b.onclick = f; };
  on('bfRetry', () => { bootgClear(); try { sessionStorage.removeItem('dsb_needpk'); } catch (e2){} location.reload(); });
  on('bfSafe', () => { bootgClear({fails:0, safeAsk:true}); location.hash = (location.hash ? location.hash + ',' : '#') + 'safe,no3d'; location.reload(); });
  on('bfPrev', () => { bootgClear(); try { const cur = localStorage.getItem(KEY), pv = localStorage.getItem(KEY_PREV); if (pv){ localStorage.setItem(KEY, pv); if (cur) localStorage.setItem(KEY_PREV, cur); tabMark(); sessionStorage.setItem('dsb_force', '1'); } } catch (e2){} location.reload(); });   // (dsb_force: a forced start; when the account is read at that start, the mark «the account is ahead» goes with it, 10f-cloud.js aheadSet. Not when the start does not reach the account)
}
