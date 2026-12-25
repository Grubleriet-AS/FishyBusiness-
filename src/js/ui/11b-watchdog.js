// ===== THE WATCHDOG (L1d, 10.11.2026, docs/planer/lansering-plan.md; Jonas, valg 16 V4 B: a push when the game is down or hangs) =====
// A page whose main thread stands still cannot say so itself: hangWatch (10f-cloud.js) tells of a hang only when the page is back, and
// «Oppstarten står fast» of a locked start only at the next start (11-boot.js). So a small Web Worker, made from a blob: as the game's
// other workers, gets a sign of life from the page every second. When the page was on the screen and the signs stop for WD_LIMIT
// seconds, the worker itself sends «Spillet hang i N s · where» to tm_error with fetch (the worker does not hang), with the version,
// the channel and where in the start or the game it was; when the page answers again it sends «Spillet hang i N s, kom tilbake».
// err_alert pushes the first to the admin (supabase/migrations/20261110190000_err_kanal_uptime.sql).
// Never a hang: the page in the background or the screen off (the page says so first, and the signs then mean nothing), the device
// asleep or the page frozen (the worker's own timer comes late then too, and that time is taken out), another device having the game
// (TAB.lost, TAB.held), and the browser's own confirm/prompt/alert, which hold the main thread until the player answers. Nothing here
// stops the game's time or its work: the watchdog only listens. At most one message for each hang (and the one when it came back),
// and WD_MAX hangs a page. The cost on the main thread is one postMessage a second. Only where the cloud is (not the tests without
// it, not the artifact); #nowd turns it off.
const WD = {w:null, quiet:false, metaAt:0, tokAt:0};
const WD_LIMIT = 15, WD_MAX = 5;
const WD_SRC = `
let cfg = null, meta = {}, tok = null, where = '?', spor = null, on = false, last = Date.now(), tick = Date.now(), hang = null, sent = 0;
function send(msg, extra){
  if (!cfg) return;
  const body = {msg:msg, src:'watchdog', stack:JSON.stringify(extra), meta:meta};
  const go = t => fetch(cfg.url + '/rest/v1/rpc/tm_error', {method:'POST',
    headers:Object.assign({'Content-Type':'application/json', apikey:cfg.key}, t ? {Authorization:'Bearer ' + t} : {}), body:JSON.stringify(body)});
  // (a token that has run out while the page stood still: once more without it; what cannot be sent goes back to the page to keep)
  go(tok || cfg.bearer).then(r => r.ok || !tok || (r.status !== 401 && r.status !== 403) ? r : go(cfg.bearer)).then(r => { if (!r.ok) throw 0; }).catch(() => postMessage({keep:body}));
}
const info = s => ({s:s, where:hang.where, version:meta.version || '', ch:meta.ch || '', spor:hang.spor || undefined});
onmessage = e => {
  const d = e.data || {}, n = Date.now();
  if (d.cfg) cfg = d.cfg;
  if (d.meta) meta = d.meta;
  if ('tok' in d) tok = d.tok;
  if (!('on' in d)) return;
  if (hang){ const s = Math.round((n - hang.t0) / 1000); send('Spillet hang i ' + s + ' s, kom tilbake · ' + hang.where, info(s)); hang = null; }
  last = n; on = !!d.on; if (d.w) where = d.w; if (Array.isArray(d.spor)) spor = d.spor;
};
setInterval(() => {
  const n = Date.now(), gap = n - tick; tick = n;
  if (gap > 5000){ last += gap; if (hang) hang.t0 += gap; }   // the worker stood still too (the device slept, the page was frozen): not the page's hang
  if (!cfg || !on || hang || sent >= cfg.max || n - last < cfg.limit * 1000) return;
  hang = {t0:last, where:where, spor:spor}; sent++;
  const s = Math.round((n - last) / 1000);
  send('Spillet hang i ' + s + ' s · ' + where, info(s));
}, 1000);`;
function wdWhere(){
  try {
    if (typeof BOOTW !== 'undefined' && !BOOTW.done) return 'oppstart: ' + BOOTW.stage;
    const g = typeof G3 !== 'undefined' ? G3 : null, s = cloudS();
    return (g && g.isActive && g.isActive() ? '3d' : 'kart') + (s && s.boat && s.boat.status ? ' · ' + s.boat.status : '');
  } catch (e){ return '?'; }
}
function wdBeat(off){
  const w = WD.w; if (!w) return;
  try {
    const now = Date.now(), m = {on:!off && !WD.quiet && !document.hidden && !(typeof TAB !== 'undefined' && (TAB.lost || TAB.held)), w:wdWhere()};
    // (steg 139: the trace as it was at the last sign of life, so the worker's hang message has what came before it)
    try { if (window.DSB_ERRTRAP && DSB_ERRTRAP.spor) m.spor = DSB_ERRTRAP.spor(); } catch (e){}
    if (now - WD.metaAt > 30000){
      WD.metaAt = now;
      // (the device only when it has been asked for already: asking makes a WebGL context, and the start is not the time for that)
      const meta = {}; try { Object.assign(meta, cloudMeta()); } catch (e){} try { if (CLOUD_GPU !== null) Object.assign(meta, cloudDev()); } catch (e){}
      m.meta = meta;
    }
    if (now - WD.tokAt > 240000 && CLOUD.on){ WD.tokAt = now; cloudToken().then(t => { try { w.postMessage({tok:t || null}); } catch (e){} }); }
    w.postMessage(m);
  } catch (e){}
}
(function wdStart(){
  if (typeof Worker === 'undefined' || typeof document === 'undefined' || !cloudOn() || /nowd/.test(location.hash)) return;
  try {
    const c = CLOUD_CFG, w = new Worker(URL.createObjectURL(new Blob([WD_SRC], {type:'text/javascript'})));
    // no network: kept and sent later (errFlush), marked so that an old hang is not told as one that happens now (err_alert)
    w.onmessage = e => { const d = e.data; if (d && d.keep) errKeep([{...d.keep, msg:'Sendt sent · ' + d.keep.msg}]); };
    w.onerror = () => { WD.w = null; };
    w.postMessage({cfg:{url:c.supabaseUrl.replace(/\/$/, ''), key:c.supabaseAnon, bearer:/^eyJ/.test(c.supabaseAnon) ? c.supabaseAnon : null, limit:WD_LIMIT, max:WD_MAX}});
    WD.w = w;
  } catch (e){ return; }
  wdBeat(); setInterval(wdBeat, 1000);
  // (on the window in the capture phase: before the game's own listeners, which play the time away when the page is back and are
  // where a hang is most likely)
  addEventListener('visibilitychange', () => wdBeat(), true);
  addEventListener('pagehide', () => wdBeat(true));
  addEventListener('pageshow', () => wdBeat());
  document.addEventListener('freeze', () => wdBeat(true));
  document.addEventListener('resume', () => wdBeat());
  // the browser's own dialogs hold the main thread until the player answers: the watchdog is told before, and again after
  for (const k of ['confirm', 'prompt', 'alert']){
    const f = window[k]; if (typeof f !== 'function') continue;
    window[k] = function(){ WD.quiet = true; wdBeat(); try { return f.apply(window, arguments); } finally { WD.quiet = false; wdBeat(); } };
  }
})();

// ===== THE BROWSER WITHOUT THE GRAPHICS CARD (25.12.2026, tilbakemelding #1804; Jonas: «Jeg vil bare at brukeropplevelsen skal være så
// smooth som mulig») =====
// After a failure in the graphics Chrome and Edge on Windows can draw on the processor («Microsoft Basic Render Driver») until they are
// started again: 1-3 frames a second on Ultra, about 8 on Low (14 set-ups in 21 days, all Windows). The page cannot get the card back, but
// it can be light while it lasts and say what helps. So while the card is away the game draws at Low with at most SOFTG.px0 pixels, also
// when the player has chosen a higher level (auto cannot step a chosen one down). It is held in memory only: the player's choice in the save
// is never touched (the save goes to the other devices too), and the next page with the card has nothing to put back. A level the player
// chooses while the card is away is theirs, for that page. Measured in SwiftShader at 1920 x 1080: 4.0 s a frame on Ultra, 0.9 so. The
// tests draw without a card and keep their level («#qfix»); «#soft1» asks all the same (gfxtest.py)
const SOFTG = {on:false, hand:false, q:'', px0:960 * 540, max:3};
const softGpu = g => /Basic Render|SwiftShader|llvmpipe|softpipe/i.test(g || '');
const softSet = () => S.settings.q3d || 'auto';
// the graphics for the card as it is now (gpu: its name); returns 'soft', 'back' (the card is here again, and the player was told) or null
function softApply(gpu){
  const Q = typeof G3 !== 'undefined' && G3.gfx && G3._debug ? G3._debug.QUAL : null; if (!gpu || !Q) return null;
  if (!softGpu(gpu)){ if (!G3.gfx().soft) return null; G3.gfx({soft:null}); return 'back'; }
  if (SOFTG.on) return 'soft';
  // (a crash the page before left behind is judged first, against the level it had: 00-head.js qmCrashCheck, once a page. Judged against
  // the held Low it kept Auto on Low for a week with the card back, Codex on #1041)
  G3._debug.qualTick(0, 0, performance.now());
  let lvl = Q.lvl, fix = Q.fix; SOFTG.on = true; SOFTG.q = softSet(); Q.px0 = SOFTG.px0;
  // (the 3D view sets the level from the setting every frame: what it sets is kept, and it reads Low until the player chooses another. So
  // long it is a held level too, as «#qfix»: a hang on the processor says nothing about the card, and nothing is kept for the days after)
  const held = () => { if (!SOFTG.hand && softSet() !== SOFTG.q) SOFTG.hand = true; return !SOFTG.hand; }, own = {configurable:true, enumerable:true};
  Object.defineProperties(Q, {lvl:{...own, get:() => held() ? 0 : lvl, set:v => { lvl = v; }}, fix:{...own, get:() => held() || fix, set:v => { fix = v; }}});
  return 'soft';
}
// told quietly, at most once a day and SOFTG.max times (a computer with no card at all hears no more of it), when the screen is free; when
// it was told is kept with the device's own graphics settings (G3.gfx). The button opens the steps (Innstillinger → Grafikk)
function softTell(){
  const en = S.lang === 'en', m = document.getElementById('modal');
  if ((m && !m.hidden) || tutOn() || (typeof booting === 'function' && booting()) || (typeof awayQuiet === 'function' && awayQuiet())) return void setTimeout(softTell, 4000);
  const k = G3.gfx().soft || {n:0}, d = dayKey(); if (k.d === d || k.n >= SOFTG.max) return;
  G3.gfx({soft:{d, n:k.n + 1}});
  toastAsk(en ? 'The browser is not using your graphics card, so the game draws simply for now. Restarting the browser usually helps.'
    : 'Nettleseren bruker ikke skjermkortet ditt, så spillet tegner enkelt så lenge. Det hjelper som regel å starte nettleseren på nytt.',
    en ? 'What to do' : 'Se hva du kan gjøre', () => { PHONE.show(true); PHONE.open('innst:grafikk'); });
}
// the steps, first on the graphics page while the card is away
function softCard(){
  if (!SOFTG.on) return '';
  const L = (no, en) => S.lang === 'en' ? en : no, q = {low:['Lav', 'Low'], mid:['Middels', 'Medium'], high:['Høy', 'High'], ultra:['Ultra', 'Ultra']}[SOFTG.hand ? '' : softSet()] || ['', ''];
  return '<div class="ph-card st-card" id="softCard"><h4>' + L('Skjermkortet er ikke i bruk', 'The graphics card is not in use') + '</h4><p class="ph-note">' +
    L('Nettleseren tegner spillet uten skjermkortet. Det skjer gjerne etter en feil i grafikken, og da hakker bildet.', 'The browser draws the game without the graphics card. It often happens after a graphics failure, and the picture stutters.') +
    (SOFTG.hand ? '' : L(' Spillet bruker enkel grafikk så lenge', ' The game uses simple graphics for now') + (q[0] && q[0] !== 'Lav' ? L(', og går tilbake til ' + q[0] + ' når skjermkortet er i bruk igjen.', ', and goes back to ' + q[1] + ' when the card is in use again.') : '.')) + '</p><ol class="ph-note">' +
    [['Lukk alle vinduene i nettleseren, og åpne den igjen.', 'Close all the browser\'s windows and open it again.'],
      ['Hjelper det ikke, start maskinen på nytt.', 'If that does not help, restart the computer.'],
      ['Sjekk at grafikkakselerasjon er på, under System i nettleserens innstillinger.', 'Check that graphics acceleration is on, under System in the browser\'s settings.'],
      ['Oppdater driveren til skjermkortet.', 'Update the graphics card\'s driver.']].map(([no, en]) => '<li>' + L(no, en) + '</li>').join('') + '</ol></div>';
}
// asked once the game is built, before the 3D view has made its first meshes. Only on Windows: the question makes a small WebGL context,
// and a phone's start is not the time for that
(function softStart(){
  if (!SIMREADY || typeof G3 === 'undefined') return void setTimeout(softStart, 100);
  const h = location.hash; if (/no3d/.test(h) || /qfix/.test(h) && !/soft1/.test(h) || !/Windows/.test(navigator.userAgent) && !/soft1/.test(h)) return;
  const how = softApply(cloudGpu()); if (!how) return;
  try { cloudEvAny('soft_gfx', {on:how === 'soft' ? 1 : 0, was:softSet()}); } catch (e){}
  if (how === 'soft') setTimeout(softTell, 8000);
})();
