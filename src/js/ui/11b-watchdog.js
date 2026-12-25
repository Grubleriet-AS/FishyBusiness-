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
// it can be light while it lasts and say what helps. So while the card is away the game draws at Low with SOFTG.res of the pixels, also when
// the player has chosen a higher level (auto cannot step a chosen one down). The choice waits in the save (S.settings.q3dWas, so it comes
// back too when the game is next opened on another device), the resolution in the device's own mark (SOFT_KEY), and both are put back at the
// first start with the card. A level the player chooses in Settings while the card is away holds for that page, and is the one that comes back. Measured in SwiftShader at
// 1920 x 1080: 4.9 s a frame on Ultra, 2.8 on Low, 0.7 on Low with fewer pixels. The tests draw without a card and keep their level
// («#qfix»); «#soft1» asks all the same (pikseltest.py)
const SOFT_KEY = 'dsb_soft', SOFTG = {on:false, res:0.5, every:20 * 3600e3, max:3};
const softGpu = g => /Basic Render|SwiftShader|llvmpipe|softpipe/i.test(g || '');
const softMark = () => { try { const v = JSON.parse(localStorage.getItem(SOFT_KEY) || 'null'); return v && typeof v === 'object' ? v : null; } catch (e){ return null; } };
const softKeep = v => { try { if (v) localStorage.setItem(SOFT_KEY, JSON.stringify(v)); else localStorage.removeItem(SOFT_KEY); } catch (e){} };
const softName = q => ({auto:['Auto', 'Auto'], low:['Lav', 'Low'], mid:['Middels', 'Medium'], high:['Høy', 'High'], ultra:['Ultra', 'Ultra']}[q] || ['Auto', 'Auto'])[S.lang === 'en' ? 1 : 0];
// the settings for the card as it is now (gpu: its name); returns 'soft', 'back' (the card is here again) or null
function softApply(gpu){
  if (!gpu || typeof G3 === 'undefined' || !G3.quality || !G3.gfx) return null;
  const st = S.settings, m = softMark();
  if (softGpu(gpu)){
    SOFTG.on = true;
    if ((st.q3d || 'auto') !== 'low'){ st.q3dWas = st.q3d || 'auto'; G3.quality('low'); }   // (auto too: its trials would else be remembered for a week)
    if (!m || m.res == null){ const res = +G3.gfx().res || 1; softKeep({...(m || {}), res}); if (res > SOFTG.res) G3.gfx({res:SOFTG.res}); }
    return 'soft';
  }
  SOFTG.on = false; let back = null;
  if (st.q3dWas){ if (st.q3d === 'low') G3.quality(st.q3dWas); delete st.q3dWas; back = 'back'; }   // (another level: the player's own since)
  if (m){ if (m.res != null) G3.gfx({res:m.res}); softKeep(null); back = 'back'; }
  return back;
}
// told quietly, at most once a day and SOFTG.max times (a computer with no card at all hears no more of it), when the screen is free; the
// button opens the steps (Innstillinger → Grafikk)
function softTell(how){
  const en = S.lang === 'en', m = document.getElementById('modal');
  if ((m && !m.hidden) || tutOn() || (typeof booting === 'function' && booting()) || (typeof awayQuiet === 'function' && awayQuiet())) return void setTimeout(() => softTell(how), 4000);
  if (how === 'back') return void toast(en ? 'The graphics card is in use again. The graphics are back to ' + softName(S.settings.q3d) + '.' : 'Skjermkortet er i bruk igjen. Grafikken er tilbake på ' + softName(S.settings.q3d) + '.', 6000);
  const k = softMark() || {}; if (Date.now() - (k.at || 0) < SOFTG.every || (k.n || 0) >= SOFTG.max) return;
  softKeep({...k, at:Date.now(), n:(k.n || 0) + 1});
  toastAsk(en ? 'The browser is not using your graphics card, so the game draws simply for now. Restarting the browser usually helps.'
    : 'Nettleseren bruker ikke skjermkortet ditt, så spillet tegner enkelt så lenge. Det hjelper som regel å starte nettleseren på nytt.',
    en ? 'What to do' : 'Se hva du kan gjøre', () => { PHONE.show(true); PHONE.open('innst:grafikk'); });
}
// the steps, first on the graphics page while the card is away
function softCard(){
  if (!SOFTG.on) return '';
  const L = (no, en) => S.lang === 'en' ? en : no, was = S.settings.q3d === 'low' && S.settings.q3dWas;
  return '<div class="ph-card st-card" id="softCard"><h4>' + L('Skjermkortet er ikke i bruk', 'The graphics card is not in use') + '</h4><p class="ph-note">' +
    L('Nettleseren tegner spillet uten skjermkortet. Det skjer gjerne etter en feil i grafikken, og da hakker bildet. Spillet bruker enkel grafikk så lenge', 'The browser draws the game without the graphics card. It often happens after a graphics failure, and the picture stutters. The game uses simple graphics for now') +
    (was ? L(', og går tilbake til ', ', and goes back to ') + softName(was) + L(' av seg selv.', ' by itself.') : '.') + '</p><ol class="ph-note">' +
    [['Lukk alle vinduene i nettleseren, og åpne den igjen.', 'Close all the browser\'s windows and open it again.'],
      ['Hjelper det ikke, start maskinen på nytt.', 'If that does not help, restart the computer.'],
      ['Sjekk at grafikkakselerasjon er på, under System i nettleserens innstillinger.', 'Check that graphics acceleration is on, under System in the browser\'s settings.'],
      ['Oppdater driveren til skjermkortet.', 'Update the graphics card\'s driver.']].map(([no, en]) => '<li>' + L(no, en) + '</li>').join('') + '</ol></div>';
}
// asked once the game is built, before the 3D view has made its first meshes. Only on Windows, or with a mark to put back: the question
// makes a small WebGL context, and a phone's start is not the time for that. A game that comes from a device without its card gets its own
// level back on the others without being asked
(function softStart(){
  if (!SIMREADY || typeof G3 === 'undefined') return void setTimeout(softStart, 100);
  const h = location.hash; if (/no3d/.test(h) || /qfix/.test(h) && !/soft1/.test(h)) return;
  const ask = /Windows/.test(navigator.userAgent) || !!softMark() || /soft1/.test(h);
  if (!ask && !S.settings.q3dWas) return;
  const was = S.settings.q3d || 'auto', how = softApply(ask ? cloudGpu() : 'another device');
  if (!how || !ask) return;   // (the settings go with the next save; until then the next start does the same again)
  try { cloudEvAny('soft_gfx', {on:how === 'soft' ? 1 : 0, was}); } catch (e){}
  setTimeout(() => softTell(how), 8000);
})();
