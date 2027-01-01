// ===== THE CLOUD (04.10.2026; docs/lansering.md E and F) =====
// In the app on detstorebla.no, with src/data/cloud.json filled in and the page on one of its hosts: sign-in with WorkOS (AuthKit,
// required, the user's choice), the save kept in Supabase as well (cloudSync: never one game over another without the player's word), and the usage measurements the player has
// consented to (asked once; under 13 a yes does not count). Without the keys, or on another host (the artifact, the tests), all of it
// is off and the game starts as before. Supabase is reached by fetch on its REST API, only through the functions in
// supabase/migrations/ (security definer: each checks the player and the consent); the tables themselves are the admin's to read.
// The test edition (L1a, 10.11.2026, docs/planer/lansering-plan.md V3 A): cloud.json's block «test» (the test project in Supabase, WorkOS
// Staging, its own hosts) is laid over the rest when the page was built with the channel test (<meta name="dsb-channel">, build.mjs)
// or lies on one of the block's hosts, so a test build never talks to the players' cloud wherever it lies, and nothing on the test
// address does whatever build lies there. pubHost(), shopMode() and rtUrl() then see the test host as the production sees its own.
function cloudChannel(){ try { return (document.querySelector('meta[name=dsb-channel]') || {}).content || ''; } catch (e){ return ''; } }
function cloudCfg(raw, host, ch){
  if (!raw || !raw.test) return raw || null;
  const {test, ...base} = raw;
  return ch === 'test' || (test.hosts || []).includes(host) ? {...base, ...test} : base;
}
const CLOUD_CFG = cloudCfg((typeof window !== 'undefined' && window.DSB_CLOUD) || /*@include(data/cloud.json)*/null, typeof location !== 'undefined' ? location.hostname : '', cloudChannel());
const CLOUD = {on:false, ready:false, unsure:null, ak:null, user:null, consent:null, sid:null, q:[], active:0, sent:0, lastSave:0, neg:null, trip:null, errs:0, errSeen:{}, fps:[], owned:[], admin:false};
const CLOUD_SIGNED = 'dsb_signed';   // keep returning players at sign-in instead of starting a new guest
function cloudOn(){
  const c = CLOUD_CFG; if (!c || !c.supabaseUrl || !c.supabaseAnon || !c.workosClientId || typeof location === 'undefined') return false;
  return (c.hosts || []).includes(location.hostname) && !/nocloud/.test(location.hash);
}
// the game's Admin app (ui/05-phone.js) only on Jonas's account (05.10.2026, «admin-appen på telefonen skal kun være tilgjengelig på
// min konto»): on the cloud's hosts only for the account flagged in the database (players.game_admin, told by tm_hello; hidden there
// also with #nocloud and offline), never on the public copy on GitHub Pages; the artifact (his own, private) and local test builds
// keep it. The game runs in the browser, so this hides the tools from players; what must hold in a shared world is checked on the server.
function adminOk(){ return !pubHost() || CLOUD.admin === true; }
// the game's public sites: the cloud's hosts (cloud.json) and the copy on GitHub Pages; not the artifact or a local test server
function pubHost(){
  const h = typeof location !== 'undefined' ? location.hostname : '';
  return /\.github\.io$/i.test(h) || !!(CLOUD_CFG && (CLOUD_CFG.hosts || []).includes(h));
}
function cloudS(){ try { return S; } catch (e){ return null; } }
// (before there is a game, the gate and the first screens speak the address's language: English on thecoldbluegame.com, steg 233)
const cloudLang = () => { const s = cloudS(); return s && s.lang ? s.lang : gameLang(); };
const cloudL = (no, en) => cloudLang() === 'en' ? en : no;
// (a link to the game: the game's address the player is on, the test edition's too, else the language's; gameUrlOf, steg 233)
const gameUrlHere = () => typeof location !== 'undefined' && location ? gameUrlOf(location.protocol, location.hostname, cloudLang()) : gameHome(cloudLang());
// the device, for the frame rate and the errors (supabase/migrations/20261006160000_device_data.sql; Jonas 06.10.2026: «optimalisere
// spillet for så mange enheter som mulig»): the graphics chip, asked once of a small WebGL context that is let go at once (so it is known
// also where the 3D view failed), the cores and memory the browser tells, the screen, and the 3D level and view now. Never who.
let CLOUD_GPU = null;
function cloudGpu(){
  if (CLOUD_GPU !== null) return CLOUD_GPU; CLOUD_GPU = '';
  try { const c = document.createElement('canvas'), gl = c.getContext('webgl') || c.getContext('experimental-webgl');
    if (gl){ const d = gl.getExtension('WEBGL_debug_renderer_info'); CLOUD_GPU = String((d && gl.getParameter(d.UNMASKED_RENDERER_WEBGL)) || gl.getParameter(gl.RENDERER) || '').slice(0, 80);
      const l = gl.getExtension('WEBGL_lose_context'); if (l) l.loseContext(); } } catch (e){}
  return CLOUD_GPU;
}
function cloudDev(){
  // (the quality reads the settings, which are not there before the game is loaded: an error at the start then had no device with it)
  const g = typeof G3 !== 'undefined' ? G3 : null, s = window.screen || {}; let q = {}; try { q = (g && g.quality ? g.quality() : {}) || {}; } catch (e){}
  return {gpu:cloudGpu(), cores:navigator.hardwareConcurrency || null, mem:navigator.deviceMemory || null,
    scr:Math.round(s.width || innerWidth) + 'x' + Math.round(s.height || innerHeight) + '@' + Math.round((devicePixelRatio || 1) * 10) / 10,
    lvl:q.lvl == null ? null : q.lvl, view:g && g.isActive && g.isActive() ? '3d' : 'kart', gl:g && g.glMB ? g.glMB() : null, js:g && g._debug && g._debug.jsms ? Math.round(g._debug.jsms * 10) / 10 : null};
}
function cloudMeta(){
  // at the gate the game is not loaded yet (S comes in bootGame)
  const S = cloudS() || {}, ua = navigator.userAgent, b = S.boat || {};
  // Opera is told apart from Chrome (it is Chromium and says Chrome/ too), so its frame rate shows on its own (tilbakemelding #109)
  const browser = /SamsungBrowser/.test(ua) ? 'samsung' : /OPR\/|OPX\/|OPT\//.test(ua) ? 'opera' : /Edg\//.test(ua) ? 'edge' : /Firefox\//.test(ua) ? 'firefox' : /Chrome\//.test(ua) ? 'chrome' : /Safari\//.test(ua) ? 'safari' : 'other';
  const platform = /Android/.test(ua) ? 'android' : /iPhone|iPad|iPod/.test(ua) ? 'ios' : /Windows/.test(ua) ? 'windows' : /Mac OS X/.test(ua) ? 'mac' : /Linux/.test(ua) ? 'linux' : 'other';
  const pwa = !!(window.matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches));
  const fleet = S.fleet || [], VES = typeof VESSELS !== 'undefined' ? VESSELS : {};
  return {version:(document.querySelector('meta[name=dsb-version]') || {}).content || 'dev', browser, platform, pwa, lang:S.lang, tz:(Intl.DateTimeFormat().resolvedOptions() || {}).timeZone,
    quality:(S.settings && S.settings.q3d) || 'auto', boat:b.type, home:b.port || null, cash:Math.round(S.cash || 0), fleet:fleet.length || 1,
    fleetValue:(() => { try { return Math.round(fleet.length ? fleet.reduce((a, v) => a + (((VES[(vget(v, 'boat') || {}).type] || {}).price) || 0), 0) : ((VES[b.type] || {}).price || 0)); } catch (e){ return null; } })(),
    streak:(S.streak && S.streak.days) || 0, gameDays:Math.floor((S.t || 0) / 1440), sid:CLOUD.sid,
    // the edition (L1d, 10.11.2026): 'test' on the test edition, nothing on the production; tm_error keeps it with the error (errors.ch),
    // so the alert says «[test]» (an older tm_error never reads it)
    ch:cloudChannel() || undefined};
}

// ---------- talking to Supabase ----------
// force: a 401 with this token (cloudRpc) asks for a new one, at most once a minute, so a refused token cannot set off a storm of refreshes
async function cloudToken(force){ if (force){ if (Date.now() - (CLOUD.forceAt || 0) < 60000) force = false; else CLOUD.forceAt = Date.now(); } CLOUD.tokErr = null; try { return CLOUD.guest ? await guestToken(force) : CLOUD.ak ? await CLOUD.ak.getAccessToken(force ? {forceRefresh:true} : undefined) : null; }
  catch (e){ CLOUD.tokErr = e; if (!CLOUD.guest && CLOUD.ak && /No access token available/.test(String(e && e.message))) cloudLost('token'); return null; } }
// ---------- the sign-in lost while the game runs (02.12.2026) ----------
// WorkOS turned down a refresh of the session (AuthKit's onRefreshFailure; or a LoginRequiredError from getAccessToken, which is what
// is left once it has): AuthKit then drops the session for good, and every call after went without a token, as anon, refused with
// 401 («permission denied for function save_put4», some 1 300 a day, 88 % from iPhones and iPads), and nothing told the player that
// the game no longer reached the account, for hours on end. The game on the device is untouched; signing in again brings it along
// (cloudSync: the account still has the save this device last had answered, so the game here goes on). The player is told once,
// and again each time the page comes back on the screen while it lasts; the saves to the account wait meanwhile (cloudSaveSoon).
// The error says what we know of why (a refresh or a token asked for; the app or a tab; how long since the page came on the screen
// and since the last save reached the account), in a few fixed steps so the errors group.
// (kept on the device: a game played here while the sign-in was gone, and the account saved from another device since, is the player's
// to pick at the next sign-in, cloudSync; the clock says nothing then, as every save here set it to now and no beat told this one
// that the other had taken the game)
const lostKey = () => 'dsb_lost_' + ((CLOUD.user && CLOUD.user.id) || '');
const secStep = s => s < 0 ? '?' : s < 30 ? '<30 s' : s < 300 ? '<5 min' : s < 3600 ? '<1 t' : '>1 t';
function cloudLost(why){
  if (CLOUD.lost || CLOUD.out || CLOUD.guest || !CLOUD.on || !CLOUD.user || CLOUD.user.guest) return;
  CLOUD.lost = {why, at:Date.now()}; try { localStorage.setItem(lostKey(), String(CLOUD.lost.at)); } catch (e){}
  if (CLOUD.starting) return;   // The startup gate owns sign-in until a game has been selected.
  const s = t => t ? Math.round((Date.now() - t) / 1000) : -1;
  console.error(new Error('Innloggingen gikk ut midt i spillet (' + why + ', ' + (appMode() ? 'app' : 'fane') + ', synlig ' + secStep(s(CLOUD.visAt)) + ', lagret ' + secStep(s(CLOUD.okAt)) + ')'));
  cloudStatus('lost'); cloudLostShow();
}
function cloudLostShow(){
  if (CLOUD.starting || !CLOUD.lost || document.getElementById('cloudGate')) return;
  cloudGateShow('<p class="cg-lead">' + cloudL('Innloggingen har gått ut', 'Your sign-in has run out') + '</p><p class="cg-small">' +
    (typeof SAVEFULL !== 'undefined' && SAVEFULL.at   // (the device would not take the save either, steg 227: never «safe on this device» then)
      ? cloudL('Enheten har ikke plass til å lagre spillet, så det du har spilt siden sist, er ikke lagret noe sted. Logger du inn nå, blir det ikke med. Rydd plass i nettleseren først hvis du kan.',
        'This device has no room to save the game, so what you have played since the last save is not saved anywhere. If you sign in now, it does not come along. Free up space in the browser first if you can.')
      : cloudL('Spillet ditt er trygt på denne enheten, men det lagres ikke på kontoen før du logger inn igjen. Logg inn nå, så fortsetter du der du er.',
        'Your game is safe on this device, but it is not saved to your account until you sign in again. Sign in now, and you go on where you are.')) + '</p>' +
    '<div class="cg-btns">' + cloudBtn('cgIn', cloudL('Logg inn', 'Sign in'), true) + cloudBtn('cgLater', cloudL('Senere', 'Later')) + '</div>');
  document.getElementById('cgIn').onclick = cloudRelog;
  document.getElementById('cgLater').onclick = () => cloudGateHide();
}
// the game saved on the device first; back from WorkOS, cloudGate and cloudSync take it from there
function cloudRelog(){ try { if (typeof save === 'function') save(); } catch (e){} try { CLOUD.ak.signIn(); } catch (e){ console.error(e); } }
document.addEventListener('visibilitychange', () => { cloudBehindClock(); if (document.hidden) return; CLOUD.visAt = Date.now(); if (CLOUD.lost) cloudLostShow(); });
addEventListener('offline', cloudBehindClock);
addEventListener('online', cloudBehindClock);
// ---------- guests (06.10.2026; Jonas: «nye brukere ikke trenger å logge inn til å starte med», the account after the third landing) ----------
// A new player starts at the envelope with no sign-in: a Supabase anonymous sign-in in the background (supabase/migrations/
// 20261006180000_guest.sql), so the guest is in the shared world like everyone else and the game is kept in the cloud too. Registering
// (WorkOS) takes it all along: guest_claim() gives a one-time code here, kept on the device over the sign-in, and guest_merge(code) moves
// everything to the account. A device that has been signed in before (CLOUD_SIGNED) meets the gate as before.
const GUEST_KEY = 'dsb_guest', GUEST_CODE = 'dsb_guest_code', REG_GIFT = 'dsb_reg_gift', GUEST_LANDS = 2, NAMES_KEY = 'dsb_names';
// the invite link (tilbakemelding #132, Jonas 17.11.2026; supabase/migrations/20261117180000_verv.sql): ?verv=<code> is kept on the
// device (REF_KEY) over the guest's play and the sign-in, and handed in once the friend is registered (refClaim); the one who invited
// gets a takk-haill from the server when the friend has landed fish, at most five a month
const REF_KEY = 'dsb_ref', REF_RE = /^[0-9a-f]{8}$/;
(() => { try { if (typeof location === 'undefined' || !location.search) return; const q = new URLSearchParams(location.search), c = String(q.get('verv') || '').trim().toLowerCase(); if (!q.has('verv')) return;
  if (REF_RE.test(c) && !localStorage.getItem(REF_KEY)) localStorage.setItem(REF_KEY, c);
  q.delete('verv'); history.replaceState(history.state, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash); } catch (e){} })();
async function refClaim(){
  let c = null; try { c = localStorage.getItem(REF_KEY); } catch (e){}
  if (!c || !CLOUD.user || CLOUD.guest) return;
  try { const r = await cloudRpc('ref_claim', {code:c}); try { localStorage.removeItem(REF_KEY); } catch (e){} cloudEv('ref_claim', {r:String(r)}); }
  catch (e){ if (!/ 404$/.test(String(e && e.message))) console.warn('ref_claim', e); }   // (kept: tried again at the next start)
}
// the link into a fiskarlag (Fiskarlag 2 FL8, steg 206; supabase/migrations/20261208080000_lag2_fadder.sql; ui/10x-lag.js shares it):
// ?lag=<code> is kept on the device (LAGL_KEY) over the first trip and the sign-up, and handed in when the player is registered and
// the first trip is over (lagLinkClaim, asked by the Fiskarlag app's clock). A guest is never put in a lag, and a player who is in
// one stays where she is: the server answers, and the code is forgotten on every answer but 'guest'. Thirty days at the most.
const LAGL_KEY = 'dsb_lag', LAGL_RE = /^[0-9a-f]{10}$/;
(() => { try { if (typeof location === 'undefined' || !location.search) return; const q = new URLSearchParams(location.search), c = String(q.get('lag') || '').trim().toLowerCase(); if (!q.has('lag')) return;
  if (LAGL_RE.test(c)) localStorage.setItem(LAGL_KEY, JSON.stringify({c, at:Date.now()}));
  q.delete('lag'); history.replaceState(history.state, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash); } catch (e){} })();
const lagLinkUrl = code => gameUrlHere() + '/?lag=' + code;
const LAGL_SAY = {
  ok:['Du er med i fiskarlaget du fikk lenke til. Se laget i Fiskarlag-appen på telefonen.', 'You are in the fishing club you got a link to. See the club in the Fiskarlag app on the phone.'],
  asked:['Laget du fikk lenke til, tar inn etter søknad. Søknaden din er sendt, og formannen eller styret svarer.', 'The club you got a link to takes members by request. Your request is sent, and the chair or the board answers.'],
  full:['Laget du fikk lenke til, er fullt. Finn et annet lag i Fiskarlag-appen.', 'The club you got a link to is full. Find another club in the Fiskarlag app.'],
  closed:['Laget du fikk lenke til, tar bare inn dem formannen eller styret inviterer. Be om en lenke fra en av dem.', 'The club you got a link to only takes those the chair or the board invites. Ask one of them for a link.'],
  gone:['Lenka til fiskarlaget gjelder ikke lenger. Finn laget i Fiskarlag-appen.', 'The link to the fishing club is no longer valid. Find the club in the Fiskarlag app.']};
LAGL_SAY.unknown = LAGL_SAY.gone;
let LAGL_BUSY = false;
async function lagLinkClaim(){
  let o = null; try { o = JSON.parse(localStorage.getItem(LAGL_KEY) || 'null'); } catch (e){}
  if (!o || !o.c) return;
  const drop = () => { try { localStorage.removeItem(LAGL_KEY); } catch (e){} };
  if (!LAGL_RE.test(String(o.c)) || !(Date.now() - (+o.at || 0) < 30 * 864e5)){ drop(); return; }
  // (not a guest, not during the first trip, and not from a page that does not have the game)
  if (LAGL_BUSY || typeof S === 'undefined' || !S || !S.boat || !S.msgs || !CLOUD.on || !CLOUD.user || (typeof isGuest === 'function' && isGuest()) || (typeof tutOn === 'function' && tutOn()) || (typeof TAB !== 'undefined' && (TAB.held || TAB.lost || TAB.wait))) return;
  LAGL_BUSY = true;
  try {
    const r = String(await cloudRpc('lag2_lenke_claim', {p_code:o.c}));
    if (r === 'guest') return;
    drop(); cloudEv('lag2_lenke', {r});
    if (LAGL_SAY[r] && typeof msg === 'function') msg('Fiskarlag', LAGL_SAY[r][0], LAGL_SAY[r][1]);
    if (r === 'ok' || r === 'asked'){ if (typeof appUnlock === 'function') appUnlock('lag'); if (typeof LAG2 !== 'undefined') LAG2.fetch(true); }
  } catch (e){ if (!/ 404$/.test(String(e && e.message))) console.warn('lag2_lenke_claim', e); }   // (kept: tried again later)
  finally { LAGL_BUSY = false; }
}
async function refLoad(){
  // (a server without the migration answers 404: the row stays away until it has it)
  try { CLOUD.ref = await cloudRpc('ref_mine', {}); } catch (e){ CLOUD.ref = / 404$/.test(String(e && e.message)) ? {none:true} : {err:true}; }
  if (typeof PHONE !== 'undefined' && PHONE.isOpen()) PHONE.render();
}
const refUrl = code => gameUrlHere() + '/?verv=' + code;
async function refShare(){
  const R = CLOUD.ref; if (!R || !R.code) return;
  const url = refUrl(R.code), text = cloudL('Bli med og fisk langs kysten i Det Store Blå.', 'Come fishing along the coast in The Cold Blue.');
  cloudEv('ref_share', {});
  try { if (navigator.share){ await navigator.share({title:gameName(cloudLang()), text, url}); return; } } catch (e){ if (e && e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(url); toast(cloudL('Lenka er kopiert.', 'The link is copied.')); }
  catch (e){ const i = document.getElementById('accRef'); if (i){ i.focus(); i.select(); } toast(cloudL('Kopier lenka i feltet.', 'Copy the link in the field.')); }
}
// in the account card: the link, and how it has gone this month (fetched the first time the card is shown)
function refRow(){
  const L2 = cloudL, R = CLOUD.ref;
  if (CLOUD.ref === undefined){ CLOUD.ref = null; refLoad(); }
  if (R && R.none) return '';
  const head = '<div class="acc-ref"><b>' + L2('Inviter en venn', 'Invite a friend') + '</b><p class="ph-note">' +
    L2('Når en venn du inviterer, har registrert seg og levert fisk, får du takk-haill: 12 timer med fullt haill. Inntil 5 i måneden.', 'When a friend you invite has registered and landed fish, you get a thank-you luck: 12 hours of full luck. Up to 5 a month.') + '</p>';
  if (!R) return head + '<p class="ph-note">' + L2('Henter lenka …', 'Getting the link …') + '</p></div>';
  if (R.err || !R.code) return head + '<p class="ph-note">' + L2('Lenka kan ikke hentes nå.', 'The link cannot be had now.') + '</p><button class="ph-btn alt" data-pa="cloudRefLoad">' + L2('Prøv igjen', 'Try again') + '</button></div>';
  return head + '<input id="accRef" readonly value="' + gEsc(refUrl(R.code)) + '"><button class="ph-btn p" data-pa="cloudRefShare">' + L2('Del lenka', 'Share the link') + '</button>' +
    '<p class="ph-note">' + L2('Denne måneden: ' + R.month + ' av ' + R.max + '.', 'This month: ' + R.month + ' of ' + R.max + '.') + (R.waiting ? ' ' + L2('Venter på at ' + R.waiting + (R.waiting > 1 ? ' venner' : ' venn') + ' leverer fisk.', 'Waiting for ' + R.waiting + (R.waiting > 1 ? ' friends' : ' friend') + ' to land fish.') : '') + '</p></div>';
}
function guestGet(){ try { return JSON.parse(localStorage.getItem(GUEST_KEY) || 'null'); } catch (e){ return null; } }
async function guestAuth(path, body){
  const c = CLOUD_CFG, r = await fetch(c.supabaseUrl.replace(/\/$/, '') + '/auth/v1/' + path, {method:'POST', headers:{'Content-Type':'application/json', apikey:c.supabaseAnon}, body:JSON.stringify(body)});
  if (!r.ok){ const e = new Error('guest ' + r.status); e.status = r.status; throw e; }
  const j = await r.json(), g = {at:j.access_token, rt:j.refresh_token, exp:j.expires_at || Math.round(Date.now() / 1000 + (j.expires_in || 3600)), id:(j.user || {}).id};
  if (!g.at || !g.id) throw new Error('guest token');
  try { localStorage.setItem(GUEST_KEY, JSON.stringify(g)); } catch (e){}
  return g;
}
async function guestToken(force){
  let g = guestGet(); if (!g) return null;
  if (force || g.exp - Date.now() / 1000 < 90){
    try { g = await guestAuth('token?grant_type=refresh_token', {refresh_token:g.rt}); }
    catch (e){ if (e.status >= 400 && e.status < 500 && e.status !== 429){ g = await guestAuth('signup', {data:{}}); CLOUD.user = {id:g.id, guest:true, email:''}; } else return g.at; }   // the refresh gone: a new guest (the game is on the device)
  }
  return g.at;
}
async function guestStart(){
  let g = guestGet();
  if (!g) g = await guestAuth('signup', {data:{}}); else { await guestToken(); g = guestGet(); }
  CLOUD.guest = true; CLOUD.user = {id:g.id, guest:true, email:''};
}
const isGuest = () => !!(CLOUD.on && CLOUD.guest);
// Each call has a time limit, and the calls the game makes by itself on a timer back off when the database is down (17.11.2026, Supabase
// hung for half an hour: docs/planer/drift-billig-og-stabil.md D2): after a 5xx, a time-out or no network, that function waits 5 s, then
// twice as long each time, up to 2 minutes, and the first answer that goes through clears it. What the player does (buying, sending, the
// last save as the page closes) is never held back. A 401 gets a fresh token and one more go; a second 401 is a failure like a 5xx, so a
// lapsed sign-in does not go round every few seconds (1 400 such in a day before this).
const RPC_BG = new Set(['save_beat', 'save_head', 'save_put4', 'pos_put', 'pos_world', 'pos_near', 'gear_put', 'gear_near', 'gear_near2', 'hails_get',
  'tm_batch', 'tm_perf', 'tm_error', 'marks_get', 'friends_get', 'news_get', 'tow_open', 'top_list', 'broker_pending', 'world_get', 'bygde_top', 'km_week', 'push_claim', 'pk_state', 'pk_here', 'pk_pending', 'lag2_get', 'lag2_of', 'lag2_avtale_get', 'lag2_mottak_top', 'lag2_top', 'lag2_liga_get', 'lag2_ev_top', 'lag2_rec_get', 'lag2_rec_put', 'lag2_chat_get', 'lag2_chat_n']);   // (pk_*: the card table, Puben 2 P4; lag2_*: what the Fiskarlag app fetches by itself)
const RPC_SLOW = new Set(['save_put4', 'save_get', 'save_claim', 'guest_merge']);   // a whole game up or down: a slow line needs longer
const RPC_ANON = new Set(['tm_error', 'tm_perf']);   // granted to anon too (the rest of the game's functions only to authenticated)
const RPCB = new Map();   // fn -> {n: failures in a row, until: ms}
const RPC_B0 = 5000, RPC_BMAX = 120000;
// save_beat (cloudBeat): the limits in cloudClaim and cloudPassed (prev_age, active_age, fresh) go with it, each the beat and some 20 s more
const BEAT_MS = 15000;
const NO_CLAIM_RPC = Symbol('legacy server without save_claim');
function rpcFail(fn){ const b = RPCB.get(fn) || {n:0, until:0}; b.n++; b.until = Date.now() + Math.min(RPC_BMAX, RPC_B0 * Math.pow(2, b.n - 1)); RPCB.set(fn, b); }
async function cloudRpc(fn, args, opt){
  // (opt.now: a timed call that must be asked now all the same: the player's own save, the handover, the question after the page slept)
  const keep = !!(opt && opt.keep), bg = RPC_BG.has(fn) && !keep && !(opt && opt.now), b = RPCB.get(fn);
  if (bg && b && Date.now() < b.until) throw new Error(fn + ' wait');
  // (steg 260 FS3: the game up to the account, the account's game fetched, a copy kept on the server, each in the trace when it starts,
  // when it is done and when it fails; once a call, not again for the second go with a fresh token. Never what goes or comes back)
  const T = window.DSB_ERRTRAP, so = !T || opt && opt.spor ? '' : /^save_put\d?$/.test(fn) ? 'sky-lagring' : fn === 'save_get' ? 'sky-henting' : fn === 'save_side_put' || fn === 'save_keep_cloud' ? 'sikkerhetskopi' : '';
  if (so){ T.spor(so + '-start');
    try { const v = await cloudRpc(fn, args, {...(opt || {}), spor:1}); T.spor(so + '-ferdig'); return v; } catch (e){ T.spor(so + '-feilet'); throw e; } }
  const c = CLOUD_CFG, tok = opt && opt.anon ? null : await cloudToken(opt && opt.fresh);
  // without a token the game's functions but RPC_ANON are refused (401, or 400 «not signed in»), so such a call is never sent: not when the sign-in is lost (cloudLost), nor
  // when a refresh fails for a moment (the network as the phone wakes; 1 500 refused calls a day in production's logs, 10.12.2026), where
  // one more token is asked for and the call is otherwise left to its own retry
  if (!tok && !(opt && opt.anon) && !RPC_ANON.has(fn)){
    if (!CLOUD.lost && !(opt && opt.fresh)) return cloudRpc(fn, args, {...(opt || {}), fresh:true});
    if (!CLOUD.lost) rpcFail(fn);
    // (a refresh the network let down is the network, as the call itself would have been: not a sign-in to tell the player about)
    const te = CLOUD.tokErr;
    if (!CLOUD.lost && te instanceof TypeError && /fetch|network|load failed/i.test(String(te.message))) throw te;
    throw new Error(fn + ' 401');
  }
  // a publishable key (sb_publishable_…) is not a JWT and goes only as apikey; the old anon key (a JWT) also as the bearer
  const bearer = tok || (/^eyJ/.test(c.supabaseAnon) ? c.supabaseAnon : null);
  // a request sent as the page closes (keepalive) is never cut off: it has to outlive the page
  const ac = !keep && typeof AbortController === 'function' ? new AbortController() : null;
  const tm = ac ? setTimeout(() => ac.abort(), RPC_SLOW.has(fn) ? 60000 : 15000) : 0;
  let r;
  try { r = await fetch(c.supabaseUrl.replace(/\/$/, '') + '/rest/v1/rpc/' + fn, {method:'POST', keepalive:keep, ...(ac ? {signal:ac.signal} : {}),
    headers:{'Content-Type':'application/json', apikey:c.supabaseAnon, ...(bearer ? {Authorization:'Bearer ' + bearer} : {})}, body:JSON.stringify(args || {})}); }
  catch (e){ rpcFail(fn); if (ac && ac.signal.aborted) throw new Error(fn + ' timeout'); throw e; }
  finally { clearTimeout(tm); }
  // (a token the database turned down, expired on the way: once more with a fresh one)
  if (r.status === 401 && !(opt && (opt.fresh || opt.anon))) return cloudRpc(fn, args, {...(opt || {}), fresh:true});
  if (fn === 'save_claim' && r.status === 404){
    const missing = await r.json().catch(() => null);
    if (missing && missing.code === 'PGRST202') return NO_CLAIM_RPC;
  }
  if (!r.ok){ if (r.status >= 500 || r.status === 401 || r.status === 408 || r.status === 429) rpcFail(fn); throw new Error(fn + ' ' + r.status); }
  RPCB.delete(fn);
  const t = await r.text(); return t ? JSON.parse(t) : null;
}

// started from the icon on the home screen (the installed app), not in a browser tab
const appMode = () => { try { return !!(navigator.standalone || (window.matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches))); } catch (e){ return false; } };
// ---------- the gate: before the game starts ----------
function cloudGateShow(html){
  // the same picture and type as the loading screen (styles.css): the name over the sky, the text and the buttons in a card over the water
  let g = document.getElementById('cloudGate');
  if (!g){ g = document.createElement('div'); g.id = 'cloudGate'; g.className = 'dsb-bg'; document.body.appendChild(g); }
  if (typeof bootGate === 'function') bootGate(true);   // the time at the gate is the player's, not the start's (11-boot.js)
  g.innerHTML = '<div class="ld-top"><span class="ld-k">' + cloudL('Kystfiske langs norskekysten', 'Coastal fishing in Norway') + '</span><h1 class="ld-t">' + gameLogo(cloudLang()) + '</h1></div><div class="cg-card">' + html + '</div>';
  return g;
}
function cloudGateHide(){ const g = document.getElementById('cloudGate'); if (g) g.remove(); if (typeof bootGate === 'function') bootGate(false); }
const cloudBtn = (id, label, primary) => '<button id="' + id + '" type="button" class="cg-btn' + (primary ? ' pri' : '') + '">' + label + '</button>';
// the world's clock from the page's own server (core/01-world.js): the Date of a fresh HEAD of the page, to the second, against the
// middle of the round trip, so a device with a wrong clock is on the same minute as everyone else; offline the device's own clock
async function worldSync(){
  if (!WCLOCK.on || typeof fetch === 'undefined' || !/^https?:/.test(location.protocol)) return;
  try { const t0 = Date.now(), r = await fetch(location.origin + location.pathname + '?clock=' + t0, {method:'HEAD', cache:'no-store'}), t1 = Date.now(), d = Date.parse(r.headers.get('Date') || '');
    if (d && t1 - t0 < 5000) WCLOCK.off = d + 500 - (t0 + t1) / 2; } catch (e){}
}
// ---------- the sign-in and the account asked beside the map (25.12.2026; docs/systemer/skyen-og-felles-verden.md) ----------
// The start did one thing at a time: the map, then the clock, the sign-in, the hello, the claim and the account's game, each a round
// trip; 1.0 s of some 3.2 s in the median (6 700 starts in two days). What changes nothing goes beside the map as the page loads: the
// sign-in, the hello, and the account's game read (save_get). The claim does not: it takes the game from the device that has it, and a
// start whose map never comes must not. It goes when the map is in, and the game read early goes on only if the account still has that
// revision when it is claimed (every write of the save, the player's or the admin's, adds one to it); else it is read again (cloudReceive).
// Nothing here shows anything or stops the start: what failed is met in the gate, as before.
const CWARM = {ak:null, hello:null, row:null};
async function cloudAuth(){
  const c = CLOUD_CFG, AK = window.DSB_AUTHKIT || (typeof AuthKit !== 'undefined' ? AuthKit : null);   // DSB_AUTHKIT: a stand-in for tests
  if (!AK) throw new Error('AuthKit missing');
  return AK.createClient(c.workosClientId, {redirectUri:location.origin + location.pathname, apiHostname:c.workosApiHostname || undefined,
    devMode:c.workosApiHostname ? false : c.workosDevMode !== false, onRedirectCallback:() => history.replaceState(null, '', location.pathname),
    onRefreshFailure:() => cloudLost('refresh')});
}
async function cloudWarm(){
  if (!cloudOn() || navigator.onLine === false) return;
  try {
    CWARM.ak = cloudAuth(); const ak = await CWARM.ak;
    // (a guest back from registering: guest_merge moves the game and the consent to the account first, in the gate)
    if (!ak.getUser() || localStorage.getItem(GUEST_CODE)) return;
    CLOUD.ak = ak;   // (cloudToken asks it)
    CWARM.hello = cloudRpc('tm_hello', {meta:cloudMeta()}); CWARM.row = cloudRpc('save_get', {});
    CWARM.hello.catch(() => {}); CWARM.row.catch(() => {});
  } catch (e){}
}
Promise.resolve().then(cloudWarm);   // (once the whole script has run: 11-boot.js has read the save and the address, and asked for the map)
// the clock beside the rest: nothing in the gate reads it, the game built after does
async function cloudGate(){ await Promise.all([worldSync(), cloudGateGo()]); }
async function cloudGateGo(){
  CLOUD.visAt = Date.now();   // (the page is on the screen as it starts: cloudLost tells how long since)
  if (!cloudOn()) return;
  CLOUD.on = true;
  if (navigator.onLine === false) return cloudStartFail(new TypeError('Network offline'));
  try {
    CLOUD.ak = await (CWARM.ak ? CWARM.ak.catch(() => cloudAuth()) : cloudAuth());   // (the early try failed: once more, now the map is in)
    CLOUD.user = CLOUD.ak.getUser();
  } catch (e){
    console.error(e);
    cloudGateShow('<p>' + cloudL('Innloggingen svarer ikke. Sjekk nettet og prøv igjen.', 'Sign-in is not answering. Check the network and try again.') + '</p><div class="cg-btns">' + cloudBtn('cgRetry', cloudL('Prøv igjen', 'Try again'), true) + '</div>');
    document.getElementById('cgRetry').onclick = () => location.reload();
    return new Promise(() => {});
  }
  // a new player: the envelope at once, as a guest (a device signed in before meets the gate below)
  if (!CLOUD.user && !localStorage.getItem(CLOUD_SIGNED)){
    // the app on the home screen keeps its own storage (an iPhone keeps it apart from Safari's; Adrian 13.10.2026: «når æ starte appen så
    // begynne æ med far sitt brev»): with nothing on it yet, the player is asked first whether they have played before
    if (appMode() && !localStorage.getItem(KEY) && !localStorage.getItem(GUEST_KEY)){
      await new Promise(res => {
        cloudGateShow('<p class="cg-lead">' + cloudL('Har du spilt før?', 'Have you played before?') + '</p><p class="cg-small">' +
          cloudL('Appen har sin egen lagring. Logg inn med den samme kontoen som i nettleseren, så fortsetter du der du slapp.', 'The app keeps its own storage. Sign in with the same account as in the browser, and you go on where you left off.') + '</p>' +
          '<div class="cg-btns">' + cloudBtn('cgIn', cloudL('Logg inn', 'Sign in'), true) + cloudBtn('cgNew', cloudL('Start et nytt spill', 'Start a new game')) + '</div>');
        document.getElementById('cgIn').onclick = () => CLOUD.ak.signIn();
        document.getElementById('cgNew').onclick = () => { cloudGateHide(); res(); };
      });
    }
    try { await guestStart(); CLOUD.ready = true; }
    catch (e){ console.error(e); return cloudStartFail(e); }
    // (steg 254, docs/planer/forste-uka.md: the hello is not waited for here. It holds only the guest's consent, which nothing asks before
    // the letter, the start and the boat's name are done (cloudStart waits for CLOUD.hello); waited for, a slow line held the letter back
    // up to the call's 15 s: «tm_hello timeout» 265 times from 118 players in four days of December. save_put4 makes the player's row itself)
    CLOUD.hello = (async () => cloudRpc('tm_hello', {meta:cloudMeta()}))().then(h => { CLOUD.consent = h ? h.consent : null; }, e => { console.error(e); });
    if (typeof bootgReport === 'function') bootgReport();   // a start before that locked: told now (11-boot.js BOOTG)
    return;
  }
  if (!CLOUD.user){
    cloudGateShow('<p class="cg-lead">' + cloudL('Fars gamle naust venter. Båten ligger fortøyd.', 'Father’s old boathouse is waiting. The boat lies moored.') + '</p><p class="cg-small">' +
      cloudL('Logg inn med Google, Apple eller e-post for å spille. Spillet lagres på kontoen din, så du kan fortsette på en annen enhet.', 'Sign in with Google, Apple or e-mail to play. The game is saved to your account, so you can go on from another device.') + '</p>' +
      '<div class="cg-btns">' + cloudBtn('cgIn', cloudL('Logg inn', 'Sign in'), true) + cloudBtn('cgUp', cloudL('Lag konto', 'Create account')) + '</div>' +
      '<p class="cg-fine">' + cloudL('Når du lager konto, godtar du <a href="vilkar.html">vilkårene</a>. Les hvordan vi behandler opplysninger i <a href="personvern.html">personvernerklæringen</a>.',
        'By creating an account you accept the <a href="terms.html">terms</a>. Read how we handle your data in the <a href="privacy.html">privacy policy</a>.') + '</p>');
    document.getElementById('cgIn').onclick = () => CLOUD.ak.signIn();
    document.getElementById('cgUp').onclick = () => CLOUD.ak.signUp();
    return new Promise(() => {});
  }
  CLOUD.starting = true;
  try { localStorage.setItem(CLOUD_SIGNED, '1'); } catch (e){}   // (a full storage must not stop the start, steg 227)
  // back from registering as a guest: what the guest had moves to the account first, so the save below is the guest's game
  const gc = (() => { try { return JSON.parse(localStorage.getItem(GUEST_CODE) || 'null'); } catch (e){ return null; } })();
  if (gc && gc.code){
    // (whose the game here is, before the server moves it: guest_merge cannot be undone, and it moves the landings and the catches too.
    // The code is kept, so the right account gets it all; #1041's «Logg inn» sends a guest with an account's game here)
    const lo = (() => { try { return JSON.parse(saveRaw() || 'null'); } catch (e){ return null; } })();
    try { await acctCheck(lo, syncGet()); } catch (e){ return cloudStartFail(e); }
    try { const m = await cloudRpc('guest_merge', {code:gc.code});
      if (m && m.merged && m.save){ const gs = localStorage.getItem('dsb_sync_' + gc.gid); if (gs) localStorage.setItem(syncKey(), gs); } } catch (e){ errOp(e, 'SAVE_MERGE_FAILED: gjestespillet kunne ikke flyttes', 'cloud', 'merge', 'unknown', 'failed'); }
    try { cloudEv('reg_done', {merged:true}); } catch (e){}
    try { localStorage.setItem(REG_GIFT, '1'); localStorage.removeItem(GUEST_CODE); localStorage.removeItem(GUEST_KEY); if (gc.gid){ localStorage.removeItem('dsb_sync_' + gc.gid); localStorage.removeItem('dsb_ahead_' + gc.gid); } } catch (e){}
  }
  // (what the account knows of the player: its consent, the purchases, the admin flag; not the save, so a failure here waits for later)
  try {
    const hello = () => cloudRpc('tm_hello', {meta:cloudMeta()}), h = await (CWARM.hello ? CWARM.hello.catch(hello) : hello()); CLOUD.consent = h ? h.consent : null; CLOUD.owned = (h && h.owned) || []; CLOUD.admin = !!(h && h.admin === true); CLOUD.shopOff = !!(h && h.shop === false);   // (shopOff: the shop closed for accounts made after the switch, P5 10.11.2026, 20261110170000_shop_gate.sql)
    if (typeof bootgReport === 'function') bootgReport();   // a start before that locked: told now, before this one builds the game (11-boot.js BOOTG)
    refClaim();   // a friend's invite code, once registered (no wait: the start does not hang on it)
  } catch (e){ console.error(e); }
  // the save: which of the game here and the account's goes on (cloudSync). Nothing goes to the account before this has gone through
  // (CLOUD.ready, cloudSaveSoon): until 06.12.2026 a failure here (a time-out, a 5xx, a 401) skipped the choice, the game on the device
  // was played signed in, and its first save wrote it over the account, in silence when the device's record matched, or behind two
  // like buttons when it did not (issue #379: «the account's last save is a new game»). Now the player can retry without starting on stale data
  let fail = null;
  try {
    if (sessionStorage.getItem('dsb_force')) CLOUD.forceNext = true;   // a game taken back (cloudRestore); the mark goes once the account is read, so «Prøv igjen» keeps it
    const cs = await cloudReceive(false, false);
    if (CLOUD.lost) throw new Error('sign-in lost');
    // A verified closed account has device play and appeals, never a claim or a cloud save.
    // Keep ready false even if the closure is lifted mid-session. A fresh start must claim first.
    if (CLOUD.banned){ CLOUD.starting = false; cloudGateHide(); return; }
    // (a game the player took back on purpose goes on, whatever the account has: its first save replaces the account's, kept in the history)
    if (typeof banCheck === 'function') banCheck(true);   // a closed account (steg 180): asked beside the start, not waited for (the first save is minutes away, and a save refused asks again)
    if (!CLOUD.forceNext) await cloudSync(cs); else if (cs && cs.data){ syncSet(cs.saved_at, 0); aheadSet(false); }   // (an account with no game too: whose the game here is, cloudSync)
    if (CLOUD.lost) throw new Error('sign-in lost');
    try { sessionStorage.removeItem('dsb_force'); } catch (e){}
    CLOUD.ready = true;
  } catch (e){ fail = e; }
  if (fail) return cloudStartFail(fail);
  CLOUD.starting = false;
  cloudGateHide();
}

// ---------- the account could not be read (steg 197, issue #379) ----------
// why, in a few fixed words: the card and the strip say it, and the error and the events group by it
function cloudWhy(e){
  const m = String(e && e.message || e || '');
  if (navigator.onLine === false || e instanceof TypeError && /fetch|network|load failed/i.test(m)) return 'nett';   // (any other TypeError is a fault in the code, and logged)
  if (/ timeout$/.test(m)) return 'tid';
  if (/ 401$/.test(m) || CLOUD.lost) return 'innlogging';
  if (/ (5\d\d|408|429)$/.test(m)) return 'server';
  return 'annet';
}
const SYNC_WHY = {
  nett:['Enheten har ikke nett akkurat nå.', 'This device has no network right now.'],
  tid:['Kontoen svarte ikke i tide.', 'The account did not answer in time.'],
  innlogging:['Innloggingen må fornyes.', 'The sign-in needs renewing.'],
  server:['Serveren har problemer akkurat nå.', 'The server is having trouble right now.'],
  annet:['Noe gikk galt da spillet ditt skulle hentes.', 'Something went wrong fetching your game.']
};
const syncWhyText = w => cloudL(...(SYNC_WHY[w] || SYNC_WHY.annet));
const cloudEvAny = (k, d) => { if (CLOUD.sid) cloudEv(k, d); else cloudEvLater(k, d); };
// A held transfer, like startup, must not call cloudRelog (which saves before leaving).
// Keep the gate closed until the new page has checked the account and the device again.
function cloudRenewGate(){
  cloudGateShow('<p class="cg-lead">' + syncWhyText('innlogging') + '</p><div class="cg-btns">' +
    cloudBtn('cgIn', cloudL('Logg inn', 'Sign in'), true) + cloudBtn('cgRetry', cloudL('Prøv igjen', 'Try again')) + '</div>');
  document.getElementById('cgIn').onclick = () => { if (tabMine()) CLOUD.ak.signIn(); };
  document.getElementById('cgRetry').onclick = () => { if (tabMine()) location.reload(); };
  return new Promise(() => {});
}
// Retrying or opening support must never bypass the account check.
function cloudStartFail(e){
  const why = CLOUD.lost ? 'innlogging' : cloudWhy(e);
  cloudEvLater('sync_fail', {why, at:'start'});
  if (why === 'innlogging' && CLOUD.ak && !CLOUD.guest && CLOUD.user) return cloudRenewGate();
  if (why !== 'nett') errOp(e, 'SAVE_START_FAILED: oppstarten fikk ikke lest kontoen', 'cloud', 'start', 'skipped', 'failed');
  cloudGateShow('<p class="cg-lead">' + cloudL('Får ikke kontakt med kontoen', 'Cannot reach your account') + '</p><p class="cg-small">' + syncWhyText(why) + ' ' +
    cloudL('Du trenger nett for å spille. Prøv igjen når du har kontakt. Ikke slett lagrede data på enheten.',
      'You need an internet connection to play. Try again when connected. Keep your saved data on this device.') +
    '</p><div class="cg-btns">' + cloudBtn('cgRetry', cloudL('Prøv igjen', 'Try again'), true) +
    '<a class="cg-btn" id="cgFb" target="_blank" rel="noopener noreferrer" href="' + cloudL('kontakt.html', 'contact.html') + '">' +
    cloudL('Send tilbakemelding', 'Send feedback') + '</a></div>');
  document.getElementById('cgRetry').onclick = () => location.reload();
  return new Promise(() => {});
}
// while the game is played without the account: a strip says so until the account has answered; it folds to a tab, never away
function syncBanner(){
  let b = document.getElementById('syncBanner');
  const behind = !CLOUD.banned && CLOUD.behind;   // (a closed account has its own status line, and no save that could clear the strip)
  // (full: the device's storage would not take the save, ui/02-format-state.js SAVEFULL; said before the rest, which calls the device safe)
  const full = typeof SAVEFULL !== 'undefined' && !!SAVEFULL.at;
  if (!CLOUD.unsure && !behind && !full){ if (b) b.remove(); return; }
  if (!b){
    b = document.createElement('div'); b.id = 'syncBanner'; b.className = 'sync-banner'; b.setAttribute('role', 'status'); document.body.appendChild(b);
    b.addEventListener('click', e => {
      if (e.target.id === 'sbIn'){ cloudRelog(); return; }
      if (e.target.id === 'sbReg'){ guestRegister(false); return; }
      if (e.target.id === 'sbFold' || CLOUD.bannerFold){ CLOUD.bannerFold = !CLOUD.bannerFold; syncBanner(); } });
    addEventListener('resize', () => { const x = document.getElementById('syncBanner'); if (x) syncBannerPlace(x); });
  }
  b.classList.toggle('fold', !!CLOUD.bannerFold);
  syncBannerPlace(b);
  const html = CLOUD.bannerFold
    ? '<span class="sb-dot"></span><span>' + (full ? cloudL('Ikke lagret på enheten', 'Not saved on this device') : cloudL('Ikke lagret på kontoen', 'Not saved to your account')) + '</span><button type="button" id="sbFold" aria-label="' + cloudL('Vis mer', 'Show more') + '">▾</button>'
    : full ? syncFullText(behind)
    : CLOUD.unsure
    ? '<span><b>' + cloudL('Uten kontakt med kontoen.', 'No contact with your account.') + '</b> ' + syncWhyText(CLOUD.unsure.why) + ' ' +
      cloudL('Spillet ditt er trygt på enheten. La spillet stå åpent med nett til denne stripa forsvinner, før du bytter enhet. Ikke logg ut eller slett informasjonskapsler før det.',
        'Your game is safe on this device. Keep the game open with a network until this strip goes away, before you switch device. Do not sign out or clear cookies before then.') +
      '</span><button type="button" id="sbFold" aria-label="' + cloudL('Gjør mindre', 'Make smaller') + '">▴</button>'
    : '<span><b>' + cloudL('Ikke lagret på kontoen de siste ti minuttene.', 'Not saved to your account for over ten minutes.') + '</b> ' +
      cloudL('Spillet ditt er trygt på denne enheten. La spillet stå åpent med nett til denne stripa forsvinner, og ikke bytt enhet, logg ut eller slett informasjonskapsler før det.',
        'Your game is safe on this device. Keep the game open with a network until this strip goes away, and do not switch device, sign out or clear cookies before then.') +
      ((CLOUD.lost || behind.why === 'innlogging') && !CLOUD.guest ? ' <button type="button" id="sbIn" class="sb-in">' + cloudL('Logg inn på nytt', 'Sign in again') + '</button>' : '') +
      '</span><button type="button" id="sbFold" aria-label="' + cloudL('Gjør mindre', 'Make smaller') + '">▴</button>';
  if (b._html !== html){ b.innerHTML = html; b._html = html; }   // (asked for at every failed save, steg 227: only a changed text is written)
}
// the device's storage would not take the save (steg 227): where the game is now, in plain words, and what the player can do. The
// account takes the game from the page while it answers (saveCode, saveRaw); with no account answering, the game is only on the page
function syncFullText(behind){
  // (a guest's game goes to the cloud too, but a guest's start never fetches it back, cloudGate: for a guest it is safe only on an account)
  const acct = CLOUD.on && CLOUD.ready && !!CLOUD.user && !CLOUD.guest && !CLOUD.lost && !CLOUD.banned && !CLOUD.unsure && !behind && CLOUD.stat !== 'error' && CLOUD.stat !== 'offline' && navigator.onLine !== false;
  const lead = '<span><b>' + (SAVEFULL.quota ? cloudL('Enheten har ikke plass til å lagre spillet.', 'This device has no room to save the game.') : cloudL('Spillet får ikke lagret på denne enheten.', 'The game cannot be saved on this device.')) + '</b> ';
  const fold = '</span><button type="button" id="sbFold" aria-label="' + cloudL('Gjør mindre', 'Make smaller') + '">▴</button>';
  const btn = (id, no, en) => ' <button type="button" id="' + id + '" class="sb-in">' + cloudL(no, en) + '</button>';
  if (acct) return lead + cloudL('Spillet ditt lagres på kontoen i stedet, så lenge du har nett. Hold spillet åpent med nett et par minutter før du lukker det. Rydder du plass i nettleseren, lagres det på enheten igjen.',
      'Your game is saved to your account instead, as long as you are online. Keep the game open with a network for a couple of minutes before you close it. If you free up space in the browser, it is saved on the device again.') + fold;
  const nowhere = cloudL('Akkurat nå er spillet ikke lagret noe sted: det du har spilt siden sist, blir borte hvis du lukker spillet. ', 'Right now the game is not saved anywhere: what you have played since the last save is gone if you close the game. ');
  if (CLOUD.on && CLOUD.guest && CLOUD.ready) return lead + nowhere + cloudL('Lag en konto, så lagres spillet på kontoen.', 'Make an account, and the game is saved to your account.') + btn('sbReg', 'Lag konto', 'Make an account') + fold;
  if (CLOUD.on && CLOUD.banned) return lead + nowhere + cloudL('Rydd plass i nettleseren, så lagres det på enheten igjen.', 'Free up space in the browser, and it is saved on the device again.') + fold;
  if (CLOUD.on && (CLOUD.lost || (behind && behind.why === 'innlogging')) && !CLOUD.guest) return lead + nowhere +
    cloudL('Innloggingen har gått ut. Logger du inn på nytt, lastes spillet på nytt fra det som sist ble lagret, og det du har spilt siden, blir ikke med. Rydder du plass i nettleseren først, lagres det på enheten.',
      'Your sign-in has run out. If you sign in again, the game is loaded again from what was last saved, and what you have played since does not come along. If you free up space in the browser first, it is saved on the device.') + btn('sbIn', 'Logg inn på nytt', 'Sign in again') + fold;
  return lead + nowhere + (CLOUD.on ? cloudL('Hold spillet åpent med nett til det lagres på kontoen, eller rydd plass i nettleseren.', 'Keep the game open with a network until it is saved to your account, or free up space in the browser.')
      : cloudL('Rydd plass i nettleseren, så lagres det på enheten igjen.', 'Free up space in the browser, and it is saved on the device again.')) + fold;
}
// the account stopped answering in the middle of a choice: the same strip as at the start, and the account asked again until it answers
function cloudUnsureNow(e, at){
  const why = cloudWhy(e); CLOUD.ready = false; CLOUD.unsure = {why, at:Date.now()};
  cloudEvAny('sync_fail', {why, at}); if (why !== 'nett') errOp(e, 'SAVE_CONFLICT_FAILED: kontoen sviktet under valg av spill', 'cloud', 'conflict', 'skipped', 'failed');
  syncBanner(); cloudRecheckLoop();
}
function cloudRecheckLoop(){
  if (CLOUD.recheckOn) return; CLOUD.recheckOn = true;
  setInterval(cloudRecheck, 30000); addEventListener('online', () => setTimeout(cloudRecheck, 1500));
  document.addEventListener('visibilitychange', () => { if (!document.hidden) cloudRecheck(); });
}
// where the strip goes: in the lane at the top between the chart plotter and the buttons on the right, or, where that lane is too narrow
// (a phone held upright: 127 px), across the screen just under the column of the plotter and the status card; it never covers them
function syncBannerPlace(b){
  const r = id => { const e = document.getElementById(id), x = e && e.getBoundingClientRect(); return x && x.width ? x : null; };
  const plot = r('miniPlot'), hud = r('hud'), btn = [...document.querySelectorAll('.ov')].map(e => e.getBoundingClientRect()).filter(x => x.width && x.left > innerWidth / 2 && x.top < 200);
  const L = plot ? plot.right + 8 : 8, R = btn.length ? Math.min(...btn.map(x => x.left)) - 8 : innerWidth - 8;
  const lane = R - L >= 300, under = Math.max(plot ? plot.bottom : 0, hud ? hud.bottom : 0) + 8;
  Object.assign(b.style, lane ? {left:L + 'px', right:(innerWidth - R) + 'px', top:'', transform:'none', width:'auto'} : {left:'8px', right:'8px', top:under + 'px', transform:'none', width:'auto'});
  if (CLOUD.bannerFold) b.style.right = 'auto';
}
// the account asked again (every half minute, online again, the page shown again): the same choice as at the start (cloudSync), with
// the game here saved first; only then does anything go to the account
async function cloudRecheck(){
  // (only the page the player is on: a hidden one would take the game from the device in use, cloudClaim)
  if (!CLOUD.on || CLOUD.ready || !CLOUD.unsure || CLOUD.rechecking || cloudChoosing() || navigator.onLine === false || document.hidden || TAB.held || TAB.lost) return;
  CLOUD.rechecking = true; TAB.held = true;
  try {
    try { save(); } catch (e){}
    // (as at the start: a device that had the game just now sends its last state first, else that state is read over here; kontrollen 08.12.2026)
    const cs = await cloudReceive(false, true); cloudGateHide();
    // (a closed account found on the way, cloudReceive: the game goes on here without the account, as after a start)
    if (CLOUD.banned){ CLOUD.unsure = null; syncBanner(); cloudStatus('banned'); return; }
    if (cs && cs.data && !CLOUD.forceNext) await cloudSync(cs); else if (cs && cs.data){ syncSet(cs.saved_at, 0); aheadSet(false); }   // (a game taken back goes on: its first save replaces the account's)
    try { sessionStorage.removeItem('dsb_force'); } catch (e){}
    const u = CLOUD.unsure; CLOUD.ready = true; CLOUD.unsure = null;
    cloudEvAny('sync_ok', {why:u.why, s:Math.round((Date.now() - u.at) / 1000)});
    { const sy = syncGet(); if (sy && sy.rv != null) TAB.rv = sy.rv; }
    CLOUD.fp0 = cloudFp(); CLOUD.beatAt = Date.now(); syncBanner(); cloudStatus('ok'); setTimeout(cloudSaveSoon, 50);
  } catch (e){ if (CLOUD.unsure){ CLOUD.unsure.why = cloudWhy(e); syncBanner(); } }
  finally { CLOUD.rechecking = false; TAB.held = false; lastWall = Date.now(); }
}
// the game on this device that the account did not take: kept on the server for 30 days (save_side), so the player, or support, can
// have it back. A game not begun is nothing to keep; a server without the table (404) keeps nothing, and the game goes on all the same
async function cloudSide(raw, kind){
  // No copy needed for an untouched game. A real conflict must never pass as an acknowledged backup.
  let o = null; try { o = raw ? JSON.parse(raw) : null; } catch (e){}
  if (!o || CLOUD.guest) return kind === 'conflict' ? {archived:false, raw:null, kind} : undefined;
  if (kind !== 'conflict' && (o.t || 0) < 1 && !o.boatName) return;
  let packed = false;
  try {
    const data = await rawCode(raw); packed = true;
    const r = await cloudRpc('save_side_put', {data, saved_at:new Date(o.lastReal || Date.now()).toISOString(), game_t:Math.round(o.t || 0), summary:saveSum(o), kind, device_name:deviceName()}, {now:true});
    if (!r || r.ok !== true || !Number.isSafeInteger(r.id) || r.id < 1) throw new Error('save_side_put ' + (r && r.why || 'unconfirmed'));
    cloudEvAny('side_put', {kind});
    return {archived:true};
  } catch (e){
    const local = SAVEFULL.raw === raw ? 'failed' : 'ok';
    if (!packed) errOp(e, 'BACKUP_COMPRESS_FAILED: kopien kunne ikke pakkes', 'backup', 'compress', local, 'skipped', raw.length);
    else if (!/ 404$/.test(e.message)) errOp(e, 'BACKUP_UPLOAD_FAILED: kopien kunne ikke sendes', 'backup', 'upload', local, 'failed', raw.length);
    return {archived:false, raw, kind, limit:e.message === 'save_side_put many'};
  }
}
// the account's game, kept on the server as 'conflict' for 30 days before the player's chosen game here is forced over it
async function cloudKeepCloud(){
  if (CLOUD.guest) return;   // (as cloudSide)
  try { const r = await cloudRpc('save_keep_cloud', {}, {now:true}); if (r && r.ok === false && r.why) throw new Error('save_keep_cloud ' + r.why); }
  catch (e){ if (!/ 404$/.test(e.message)) errOp(e, 'BACKUP_KEEP_FAILED: kontoens utgave kunne ikke sikres', 'backup', 'keep', 'skipped', 'failed'); }   // (the forced save keeps it among the ten all the same)
}
// how far a game has come, in kroner: the cash and the accounts, less the loans, with the rights and the boats at their price
const sumWorth = m => !m ? 0 : (m.cash || 0) + (m.bank || 0) - (m.debt || 0) + (m.licv || 0) +
  (m.types || [m.type]).reduce((a, t) => a + ((typeof VESSELS !== 'undefined' && VESSELS[t] && VESSELS[t].price) || 0), 0);
// two versions that really went apart: the player picks, guided (each with what it is, the one clearly further along marked, and once
// more asked when the one behind is picked; Magnus 06.12.2026: «Spilleren velger, med advarsel … tydelig veilede de gjennom prosessen
// slik at de velger riktig»). Resolves 'here' or 'cloud'; the caller keeps the other (cloudSide, cloudKeepCloud)
function cloudPick(here, cloud, opt){
  const dev = gEsc(opt.dev || cloudL('den andre enheten', 'the other device'));
  const tm = new Date(opt.when).toLocaleString(cloudL('nb-NO', 'en-GB'), {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'});
  const wh = sumWorth(here), wc = sumWorth(cloud), clear = Math.abs(wh - wc) > Math.max(1000, 0.05 * Math.max(Math.abs(wh), Math.abs(wc)));
  const best = !clear || !here || !cloud ? null : wc > wh ? 'cloud' : 'here';   // (one summary not read: neither is marked)
  const tag = k => best === k ? '<em class="pick-best">' + cloudL('Har kommet lengst', 'Furthest along') + '</em>' : '';
  CLOUD.picking = true; cloudEvAny('conflict_show', {how:opt.how, best:best || 'lik'});
  return new Promise(res => {
    const done = k => { CLOUD.picking = false; cloudEvAny('sync_pick', {pick:k, how:opt.how, best:best || 'lik'}); res(k); };
    const ask = () => {
      cloudGateShow('<div class="handoff"><p class="cg-lead">' + cloudL('Hvilket spill vil du fortsette med?', 'Which game do you go on with?') + '</p>' +
        // (own: the account's game came from this same device, which had no room for it, steg 227: «the game from <this device>» would name both)
        '<p class="cg-small">' + (opt.own ? cloudL('Spillet på kontoen din er lagret fra denne enheten, men enheten hadde ikke plass til det, og spillet som ligger her, er spilt videre etterpå. Nå finnes det to utgaver. Se på dag, penger og båt, og velg den du kjenner igjen som din siste.',
          'The game on your account was saved from this device, but the device had no room for it, and the game kept here has been played on since. There are two versions now. Look at the day, the money and the boat, and pick the one you know as your latest.')
          : cloudL('Spillet er spilt videre både på ' + dev + ' og her, så nå finnes det to utgaver. Se på dag, penger og båt, og velg den du kjenner igjen som din siste.',
          'The game was played on both ' + dev + ' and here, so there are two versions now. Look at the day, the money and the boat, and pick the one you know as your latest.')) + '</p>' +
        '<button class="cg-btn pick' + (best !== 'here' ? ' pri' : '') + '" id="cgCloud"><b>' + (opt.own ? cloudL('Spillet på kontoen', 'The game on your account') : cloudL('Spillet fra ', 'The game from ') + dev) + ' · ' + cloudL('lagret ', 'saved ') + tm + '</b><span>' + sumText(cloud) + '</span>' + tag('cloud') + '</button>' +
        '<button class="cg-btn pick' + (best === 'here' ? ' pri' : '') + '" id="cgHere"><b>' + cloudL('Spillet på denne enheten', 'The game on this device') + ' (' + gEsc(deviceName()) + ')' + (opt.hereAt ? ' · ' + cloudL('lagret ', 'saved ') + new Date(opt.hereAt).toLocaleString(cloudL('nb-NO', 'en-GB'), {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}) : '') + '</b><span>' + sumText(here) + '</span>' + tag('here') + '</button>' +
        '<p class="cg-fine">' + cloudL('Vi prøver å lagre en kopi av det andre spillet på kontoen. Bekreftede kopier finner du under Innstillinger › Tidligere lagringer i 30 dager.',
          'We will try to back up the other game to your account. Confirmed copies are available under Settings › Earlier saves for 30 days.') + '</p></div>');
      const go = k => () => { if (best && k !== best) sure(k); else done(k); };
      document.getElementById('cgCloud').onclick = go('cloud'); document.getElementById('cgHere').onclick = go('here');
    };
    const sure = k => {
      const mine = k === 'here' ? here : cloud, other = k === 'here' ? cloud : here;
      cloudGateShow('<div class="handoff"><p class="cg-lead">' + cloudL('Er du sikker?', 'Are you sure?') + '</p><p class="cg-small">' +
        cloudL('Utgaven du valgte, har kommet kortest: ', 'The version you picked has come the shortest way: ') + sumText(mine) + '. ' + cloudL('Den andre: ', 'The other: ') + sumText(other) + '.</p>' +
        '<p class="cg-small">' + cloudL('Vi prøver å ta vare på den andre utgaven under Tidligere lagringer.', 'We will try to keep the other version under Earlier saves.') + '</p>' +
        '<div class="cg-btns">' + cloudBtn('cgBack', cloudL('Tilbake', 'Back'), true) + cloudBtn('cgSure', cloudL('Ja, fortsett med denne', 'Yes, go on with this one')) + '</div></div>');
      document.getElementById('cgBack').onclick = ask; document.getElementById('cgSure').onclick = () => done(k);
    };
    ask();
  });
}

// ---------- after the start: hooks, measurements, the save ----------
function cloudStart(){
  if (CLOUD.banned && typeof banShow === 'function') banShow();
  // what the start chose between two games, told once the game is up (cloudKeptNote)
  try { const n = sessionStorage.getItem('dsb_note'); if (n){ sessionStorage.removeItem('dsb_note'); setTimeout(() => toast(n), 1500); } } catch (e){}
  try { const w = sessionStorage.getItem('dsb_warn'); if (w){ sessionStorage.removeItem('dsb_warn'); setTimeout(() => strikeShow(w), 1500); } } catch (e){}   // (steg 180: ui/10w-fix.js)
  try { const i = sessionStorage.getItem('dsb_info'); if (i){ sessionStorage.removeItem('dsb_info'); setTimeout(() => strikeShow(i, 0, cloudL('Fra support', 'From support')), 1500); } } catch (e){}   // (steg 197: fixBack, why 'admin')
  errStart();   // the errors that waited for the game go now, and the hangs are watched (also without the cloud this time: they wait on the device)
  if (!CLOUD.on) return;
  // the changes to the terms and the privacy policy, told once each (termsNote); not in the automated tests (#notut, served from this machine only),
  // whose signed-in stand-ins would otherwise find a dialog they did not open (sportest's start waits for the dialog to close)
  if (!(typeof NOTUT !== 'undefined' && NOTUT)) setTimeout(termsNote, 25000);
  { const sy = syncGet(); if (sy && sy.rv != null) TAB.rv = sy.rv; }   // the revision this page's game comes from (cloudSaveSoon sends from it)
  // the question waits until the first-start dialog (company and boat names) is done and no other dialog is open
  // (a guest's consent comes with the hello, which the start did not wait for: CLOUD.hello, cloudGate)
  const consentGo = () => {
    if (CLOUD.consent == null){ const iv = setInterval(() => { const m = document.getElementById('modal'); if (S.intro && S.boatName && m && m.hidden){ clearInterval(iv); setTimeout(cloudAsk, 1500); } }, 2000); }
    else if (CLOUD.consent) cloudBegin();
  };
  if (CLOUD.hello) CLOUD.hello.then(consentGo); else consentGo();
  guestOldStart();
  setTimeout(() => { if (typeof logoCheck === 'function') logoCheck(); }, 5000);   // a logo the admin took away (ui/10j-paint.js)
  // each minute when the game has changed (Jonas 05.10.2026: «Kan progresjon lastes opp oftere til database?»; was three), and when the app
  // goes to the background: Android often ends a page in the background without a pagehide
  // (a half minute since 13.10.2026: what goes up is what another device starts from; since 25.12.2026 only when something has happened,
  // else every five minutes: cloudTick, K1 in docs/planer/database-last.md)
  setInterval(cloudTick, 30000);
  // the berths the company holds in the harbours are told the server again (07e-havn.js), so a home berth does not lapse while the plan runs
  setTimeout(() => { if (typeof havnRenew === 'function') havnRenew(); }, 20000); setInterval(() => { if (typeof havnRenew === 'function') havnRenew(); }, 6 * 3600e3);
  CLOUD.fp0 = cloudFp(); CLOUD.beatAt = Date.now();
  document.addEventListener('visibilitychange', () => { if (document.hidden) cloudSaveSoon(true); else { cloudWake(); if (CLOUD.noBeat) cloudCheckHead(); } });
  addEventListener('online', () => { RPCB.clear(); cloudStatus('error'); cloudSaveSoon(); cloudBeat(); if (CLOUD.noBeat) cloudCheckHead(); }); addEventListener('offline', () => cloudStatus('offline'));
  // one device at a time: the beat every 15 seconds while the game is on the screen (cloudBeat; five until 17.11.2026, a third of all the
  // calls to the database: docs/planer/drift-billig-og-stabil.md V1 A); a database without it: the head
  setInterval(() => { if (!document.hidden) cloudBeat(); }, BEAT_MS);
  setInterval(() => { if (!document.hidden && CLOUD.noBeat) cloudCheckHead(); }, 120000); setTimeout(() => { if (CLOUD.noBeat) cloudCheckHead(); }, 20000);
  // (a new guest's row in players is made by the hello, which the start no longer waits for, CLOUD.hello: the shared world's ticket and
  // position (rt_ticket, pos_put) refuse a player without it, and a refused ticket keeps the relay off for ten minutes, so these wait for it)
  const worldGo = () => { pushStart(); worldStart(); shopStart(); try { MBC.start(); } catch (e){ console.error(e); } guestGift(); namesApply(); setTimeout(nameCheck, 6000); guestOpenAsk(); };
  if (CLOUD.hello) CLOUD.hello.then(worldGo); else worldGo();
  window.addEventListener('pagehide', () => { cloudSaveSoon(true); if (CLOUD.sid) cloudFlush(true); });
}
// Material changes to the terms and the privacy policy, told in the game (the terms' § 13 and the policy's last section promise it).
// Each is told once per account on this device (localStorage, or once per page when it cannot be had), to a signed-in account only
// (not a guest: the terms are accepted when the account is made; nor an account made after the change), one per start, and only
// when nothing else is in the way: no other dialog, not while booting or playing in the time away, the first trip and the statistics
// question done. It waits up to a quarter of an hour on the page, then leaves it to the next start; not after `end`.
//   terms27: § 5, § 10 and «Juks og utestenging» from 15 January 2027 (steg 180 U4, docs/planer/utestenging.md), 30 days ahead by § 13
//   lag26: «Fiskarlaget ditt» and «Vennene dine» in the privacy policy, 8 December 2026 (PR #441), told as the release brings them
const NOTES = [
  // steg 235 (15.12.2026): Link (Stripe) sells, the pages in English, the age for the statistics by country; told from the release on
  {key:'dsb_terms_link_2026', from:Date.UTC(2026, 11, 15, 23), end:Date.UTC(2027, 1, 15), made:Date.UTC(2026, 11, 15, 23), title:['Nytt i vilkårene', 'Terms updated'],
    text: () => ['Vilkårene og personvernerklæringen er oppdatert. Kjøp betales nå gjennom Link fra Stripe, som viser prisen i din valuta. Aldersgrensen for å dele statistikk følger landet du bor i. Sidene finnes også på engelsk.',
      'The terms and the privacy policy have been updated. Purchases are now paid through Link from Stripe, which shows the price in your currency. The age for sharing statistics follows the country you live in. The pages are in English too.'],
    pages:[['vilkar', 'Vilkårene', 'Terms', 's6', 's6'], ['personvern', 'Personvern', 'Privacy', 'barn', 'children']]},
  {key:'dsb_terms_2027', from:Date.UTC(2027, 0, 14, 23), end:Date.UTC(2027, 1, 15), made:Infinity, title:['Nye vilkår', 'New terms'],
    text: now => [(now ? 'Vilkårene og personvernerklæringen er endret fra 15. januar 2027.' : 'Vilkårene og personvernerklæringen endres fra 15. januar 2027.') +
      ' Det nye gjelder advarsler og stengning når lagringen er endret utenfor spillet, og hvordan du klager.',
      (now ? 'The terms and the privacy policy have changed from 15 January 2027.' : 'The terms and the privacy policy change from 15 January 2027.') +
      ' The changes cover warnings and closing an account when the save has been changed outside the game, and how to appeal.'],
    pages:[['vilkar', 'Vilkårene', 'Terms', 'endringer-2027', 'changes-2027'], ['personvern', 'Personvern', 'Privacy', 'endringer-2027', 'changes-2027']]},
  {key:'dsb_priv_lag_2026', from:Date.UTC(2026, 11, 7, 23), end:Date.UTC(2027, 1, 8), made:Date.UTC(2026, 11, 7, 23), title:['Nytt i personvernerklæringen', 'Privacy policy updated'],
    text: () => ['Personvernerklæringen har to nye deler fra 8. desember 2026: hva medlemmene i et fiskarlag og vennene dine i spillet ser om deg, og hva du selv velger å dele. Du bestemmer selv om du er med i et lag og hvem du er venn med.',
      'The privacy policy has two new sections from 8 December 2026: what the members of a fishing crew and your friends in the game see about you, and what you choose to share. You decide whether to join a crew and who your friends are.'],
    pages:[['personvern', 'Personvern', 'Privacy', 'endringer-fiskarlag', 'team']]},
];
let noteShown = false;
function termsNote(tries){
  if (noteShown || !CLOUD.on || !CLOUD.user || CLOUD.guest || CLOUD.banned) return;
  const made = Date.parse(CLOUD.user.createdAt || '') || 0, seen = k => { try { return localStorage.getItem(k); } catch (e){ return null; } };
  const n = NOTES.find(n => Date.now() < n.end && made < n.made && !seen(n.key + ':' + (CLOUD.user.id || '')));   // (per account: another account on the same device is told too)
  if (!n) return;
  const s = cloudS(), m = document.getElementById('modal');
  const wait = !s || !s.intro || !s.boatName || CLOUD.consent == null || !m || !m.hidden || (typeof booting === 'function' && booting()) ||
    (typeof awayQuiet === 'function' && awayQuiet()) || (typeof tutOn === 'function' && tutOn());
  if (wait){ if ((tries || 0) < 45) setTimeout(() => termsNote((tries || 0) + 1), 20000); return; }
  noteShown = true;
  try { localStorage.setItem(n.key + ':' + (CLOUD.user.id || ''), String(Date.now())); } catch (e){}
  // (the pages as buttons, so they are as easy to hit as the dialog's own; in a tab of their own, as in Settings, so the game stays)
  // (in English the English page and its own anchor, p[4]: steg 235)
  const en = cloudLang() === 'en', a = p => '<a class="btn" style="display:inline-flex;align-items:center;text-decoration:none" href="' + legalHref(p[0], en) + '#' + (en ? p[4] : p[3]) + '" target="_blank" rel="noopener">' + cloudL(p[1], p[2]) + '</a>';
  const t = n.text(Date.now() >= n.from);
  modal('<div class="ob"><h2>' + cloudL(n.title[0], n.title[1]) + '</h2><p>' + cloudL(t[0], t[1]) +
    '</p><div class="btns">' + n.pages.map(a).join('') + '<button class="btn primary" data-close>' + cloudL('OK', 'OK') + '</button></div></div>');
}
function cloudAsk(){
  const y = new Date().getFullYear();
  modal('<div class="ob"><h2>' + cloudL('Bruksstatistikk', 'Usage statistics') + '</h2><p>' +
    cloudL('Vil du dele hvordan du spiller, for å gjøre spillet bedre? Det gjelder spilletid, hvilke deler av spillet du bruker, feil og bildetakt. Vi lagrer ikke IP-adressen din eller hvor du er, og du kan ombestemme deg i Innstillinger.', 'Will you share how you play, to make the game better? That is play time, which parts of the game you use, errors and frame rate. We do not store your IP address or where you are, and you can change your mind in Settings.') +
    '</p><label for="cgYear">' + cloudL('Fødselsår', 'Year of birth') + '</label><input id="cgYear" type="number" inputmode="numeric" min="' + (y - 100) + '" max="' + y + '" placeholder="' + (y - 30) + '">' +
    '<label for="cgLand">' + cloudL('Hvor bor du?', 'Where do you live?') + '</label><select id="cgLand">' + cloudLands() + '</select>' +
    '<p class="note" id="cgNote">' + cloudL('Er du yngre enn grensen der du bor (13–16 år), kan du ikke samtykke selv, og da deles ingenting.', 'If you are younger than the age where you live (13 to 16), you cannot consent yourself, and then nothing is shared.') + ' <a href="' + legalHref('personvern', cloudLang() === 'en') + '#' + (cloudLang() === 'en' ? 'children' : 'barn') + '" target="_blank">' + cloudL('Personvern', 'Privacy') + '</a></p>' +
    '<div class="btns"><button class="btn" id="cgNo" data-close>' + cloudL('Nei takk', 'No thanks') + '</button><button class="btn primary" id="cgYes">' + cloudL('Ja, del', 'Yes, share') + '</button></div></div>');
  const val = () => ({by:+(document.getElementById('cgYear') || {}).value || null, cc:(document.getElementById('cgLand') || {}).value || ''});
  // (a yes needs the year of birth: without it the age cannot be known, GDPR art. 8 nr. 2; steg 235)
  document.getElementById('cgYes').addEventListener('click', () => {
    const v = val();
    if (!v.by){ const n = document.getElementById('cgNote'); if (n) n.textContent = cloudL('Skriv fødselsåret ditt for å dele.', 'Enter your year of birth to share.'); const i = document.getElementById('cgYear'); if (i) i.focus(); return; }
    const m = document.getElementById('modal'); if (m) m.hidden = true; cloudConsent(true, v.by, v.cc);
  });
  document.getElementById('cgNo').addEventListener('click', () => cloudConsent(false, null, ''));
}
// The countries for «Hvor bor du?» (steg 235): the EEA's 30, Norway first and the rest by name in the player's language, and «a country
// outside the EU and EEA» last. In Norwegian Norway is chosen to start with; in English none is, and none chosen counts as the strictest
// age (consentAge, core/00b-game-site.js)
function cloudLands(){
  const en = cloudLang() === 'en'; let dn = null;
  try { dn = new Intl.DisplayNames([en ? 'en' : 'nb'], {type:'region'}); } catch (e){}
  const nm = c => (dn && dn.of(c)) || c;
  const cs = Object.keys(CONSENT_AGE).filter(c => c !== 'XX' && c !== 'NO').sort((a, b) => nm(a).localeCompare(nm(b), en ? 'en' : 'nb'));
  const o = (c, t, sel) => '<option value="' + c + '"' + (sel ? ' selected' : '') + '>' + t + '</option>';
  return (en ? o('', 'Choose', true) : '') + o('NO', nm('NO'), !en) + cs.map(c => o(c, nm(c), false)).join('') +
    o('XX', cloudL('Et land utenfor EU og EØS', 'A country outside the EU and EEA'), false);
}
// the answer: a yes from someone under the age where they live (consentOk, core/00b-game-site.js) is sent as a no, so nothing is gathered
// and the server keeps no year of birth (tm_consent keeps it only with consent; its own floor of 13 stands)
async function cloudConsent(yes, by, cc){
  const ok = !!yes && consentOk(by, cc, new Date().getFullYear());
  // (a no stops the gathering here at once, before the server has answered or if it never does; a yes waits for the server)
  if (!ok){ CLOUD.consent = false; CLOUD.sid = null; CLOUD.q = []; }
  try { await cloudRpc('tm_consent', {yes:ok, birth_year:ok ? by : null}); } catch (e){ console.error(e); return; }
  CLOUD.consent = ok;
  if (CLOUD.consent) cloudBegin(); else { CLOUD.sid = null; CLOUD.q = []; }
}
function cloudBegin(){
  if (CLOUD.sid) return;
  CLOUD.sid = (crypto.randomUUID && crypto.randomUUID()) || ('10000000-1000-4000-8000-100000000000').replace(/[018]/g, c => (c ^ Math.random() * 16 >> c / 4).toString(16));
  CLOUD.sent = Date.now();
  setInterval(() => { if (!document.hidden) CLOUD.active += 5; if (typeof G3 !== 'undefined' && G3._debug && !document.hidden){ const f = G3._debug.fps; if (f > 0) CLOUD.fps.push(f); } }, 5000);
  setInterval(() => cloudFlush(false), 60000);
  // the address the game came by and the language it is in, for the funnel per address and language in /admin (CB4, steg 236;
  // admin_funnel_split): 'com' on thecoldbluegame.com (or ?site=com), 'no' on detstorebla.no, as gameLang reads the address
  cloudEv('start', {site:gameLang() === 'en' ? 'com' : 'no', lang:(cloudS() || {}).lang || gameLang()});
  try { const q = JSON.parse(sessionStorage.getItem('dsb_evq') || '[]'); sessionStorage.removeItem('dsb_evq'); for (const e of q) cloudEv(e[0], e[1]); } catch (e){}   // (cloudEvLater)
  if (typeof BOOTW !== 'undefined' && BOOTW.res) cloudEv('boot', BOOTW.res);   // how long the start took, step by step (11-boot.js bootDone)
  if (typeof boot3dSend === 'function') boot3dSend();   // and the 3D view's first picture, if it came before the cloud (11-boot.js)
}
function cloudEv(k, d){ if (!CLOUD.sid) return; if (CLOUD.q.length < 500) CLOUD.q.push({k, t:Date.now(), d:d || {}}); }
async function cloudFlush(end){
  if (!CLOUD.sid) return;
  let reason = null;
  if (end){ reason = CLOUD.neg && Date.now() - CLOUD.neg.t < 60000 ? 'rage' : 'close'; if (reason === 'rage') cloudEv('rage', {after:CLOUD.neg.k, x:CLOUD.neg.x, y:CLOUD.neg.y}); }
  const evs = CLOUD.q.splice(0, 400), act = CLOUD.active; CLOUD.active = 0;
  try { await cloudRpc('tm_batch', {sid:CLOUD.sid, meta:cloudMeta(), active_s:act, evs, ended:!!end, reason}, {keep:end});
    if (CLOUD.fps.length >= 3){ const f = CLOUD.fps.splice(0); cloudRpc('tm_perf', {fps:f.reduce((a, v) => a + v, 0) / f.length, low:Math.min(...f), drops:f.filter(v => v < 20).length, meta:{...cloudMeta(), ...cloudDev()}}, {anon:true}).catch(() => {}); }
  } catch (e){ CLOUD.q = evs.concat(CLOUD.q).slice(0, 500); CLOUD.active += act; }
}
// ---------- the errors (04.10.2026; caught everywhere since 02.11.2026, js/errtrap.js) ----------
// Jonas 02.11.2026: «det viktigste er at vi klarer å fange opp så mange feil automatisk som mulig slik at vi slipper at brukere må
// rapportere alt de opplever». What the trap catches (thrown, rejected, files that did not load, console.error), what the page itself
// sees (a crash: the page that stopped while it was on the screen, found at the next start; a hang: the page that stood still for
// seconds while on the screen) and what other code reports (cloudErr) all go to tm_error, each message once a session and at most
// ERR_MAX of them. The places in the stack are turned into the source files and lines (srcMapStr, the build's DSB_SRCMAP). Until the
// game is up (errStart in cloudStart) the errors wait, so the start and the sign-in send nothing first; what cannot be sent (no
// network, no cloud this time) waits on the device (ERRQ_KEY, at most 25, a week) and goes with the next start or when the net is back.
// The server keeps who sent an error only with the player's consent (tm_error); without the cloud (the tests, the artifact) nothing is sent.
const ERRQ_KEY = 'dsb_errq', ERR_MAX = 25;
const ERR = {ready:false, pend:[], sending:false, mem:[]};   // mem: the reports the storage had no room for (steg 227), sent with the queue
function srcMapStr(s){
  s = String(s || ''); const M = typeof window !== 'undefined' && window.DSB_SRCMAP; if (!M || !M.m || !s) return s;
  const here = location.origin + location.pathname;
  return s.replace(/((?:https?|file):\/\/[^\s@()]+?):(\d+)(?::(\d+))?(?=$|[\s)\n])/g, (m, u, l, c) => {
    if (u.split(/[?#]/)[0] !== here) return m;
    const n = +l, a = M.m; let lo = 0, hi = a.length / 3 - 1, k = -1;
    while (lo <= hi){ const mid = (lo + hi) >> 1; if (a[mid * 3] <= n){ k = mid; lo = mid + 1; } else hi = mid - 1; }
    if (k < 0) return m;
    return M.f[a[k * 3 + 1]] + ':' + (a[k * 3 + 2] + n - a[k * 3]) + (c ? ':' + c : '');
  });
}
// not the game's fault, or nothing to go on: the phone's audio taken or no tap yet (10e-sound.js tries again at the next tap), the
// browser's own ResizeObserver note, a script from another site that tells nothing, a fetch stopped on purpose, the network gone
function errNoise(msg){
  msg = String(msg);
  // (a fetch the network let down says so in the browser's words and nothing more: the save and the cloud try again by themselves)
  return /Failed to start the audio device|The AudioContext was not allowed to start|ResizeObserver loop|^Script error\.?$|AbortError|The user aborted a request|Failed to fetch|NetworkError when attempting|^(TypeError: )?Load failed$|net::ERR_/i.test(msg);
}
// the trace (steg 139, errtrap.js DSB_ERRTRAP.spor) goes with a crash, a hang and the severe 3D faults (the ones the weekly report
// counts, supabase/migrations/20261118220000_agent_uke.sql), and with the save's faults with a fixed code (errOp, steg 260 FS3: what
// the save, the account and the player did just before), never with the others: they stay small
const ERR_SEVERE3D = /^3D (svart skjerm|bildet er én farge|NaN i )/;
function errSporOf(kind, msg){
  if (kind !== 'hang' && !(kind === 'gfx' && ERR_SEVERE3D.test(msg)) && !(kind === 'save' && /^[A-Z][A-Z0-9_]+: /.test(msg))) return null;
  try { return window.DSB_ERRTRAP && DSB_ERRTRAP.spor ? DSB_ERRTRAP.spor() : null; } catch (e){ return null; }
}
// into the stack (tm_error keeps the stack up to 2000 characters and lets only the fields it knows through meta, so the trace goes
// here): into its JSON when it is that (after its own fields, so a crash's starts with its version: brems_tall2.sql), after it
// otherwise; when it would not fit, the oldest of the less important entries go first, then the oldest (steg 260 FS3, errtrap.js T.viktig)
function errWithSpor(stack, spor){
  stack = String(stack || ''); if (!Array.isArray(spor) || !spor.length) return stack;
  let o = null; try { o = JSON.parse(stack); } catch (e){}
  const sp = spor.slice(), vk = e => { try { return !!(window.DSB_ERRTRAP && DSB_ERRTRAP.viktig && DSB_ERRTRAP.viktig(e)); } catch (x){ return false; } };
  for (;;){
    const s = o && typeof o === 'object' && !Array.isArray(o) ? JSON.stringify(Object.assign({}, o, {spor:sp})) : stack + (stack ? '\n' : '') + 'spor ' + JSON.stringify(sp);
    if (s.length <= 2000 || !sp.length) return s;
    const i = sp.findIndex(e => !vk(e)); sp.splice(i < 0 ? 0 : i, 1);
  }
}
// Filter the original failure before the fixed message hides it. Only safe categories reach the report.
function errOp(e, msg, op, step, local = 'unknown', cloud = 'unknown', size){
  try {
    // Manual import reads memory only. Its error text cannot identify a network failure or HTTP status.
    const reason = op === 'import' ? '' : String(e?.message ?? e ?? '');
    if (op !== 'import' && (errNoise(reason) || errNoise(e?.name) || e?.name === 'NetworkError' || reason === 'NetworkError')) return;
    const name = ['Error', 'TypeError', 'RangeError', 'ReferenceError', 'SyntaxError', 'QuotaExceededError',
      'NotReadableError', 'InvalidStateError', 'SecurityError', 'DataError', 'NotSupportedError'].find(n => n === e?.name);
    const http = /^(?:save_[a-z0-9_]+|guest_merge) ([45]\d\d)$/.exec(reason);
    const status = http ? Number(http[1]) : undefined;
    const why = step === 'start' || step === 'conflict' ? cloudWhy(e) : undefined;
    const last = Math.max(SAVEFULL.savedAt || 0, CLOUD.putAt || 0);
    const since = last ? secStep((Date.now() - last) / 1000) : '?';
    const kb = Math.round((size ?? (saveRaw() || '').length) / 1024);
    cloudErr(msg, 'save', JSON.stringify({system:'save', op, step, local, cloud, name, status, why, since, kb, online:navigator.onLine !== false}), 'save');
    console.error(msg);   // same key: cloudErr already recorded the structured report
  } catch (e){}   // reporting must never interrupt recovery
}
const ERR_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
// opt (steg 139): {sid, spor} of another page, the one that crashed (aliveCheck): its session and its trace go before this page's
function cloudErr(msg, src, stack, kind, opt){
  if (!msg || !cloudOn()) return;   // no cloud for this page (the tests, the artifact, another host): nothing to send to
  msg = String(msg); if (errNoise(msg)) return;
  const key = msg.slice(0, 160);
  if (CLOUD.errs >= ERR_MAX || CLOUD.errSeen[key]) return;
  CLOUD.errSeen[key] = 1; CLOUD.errs++;
  // (each half alone: while the page loads, one of them may not be able to say its part yet)
  const meta = {}; try { Object.assign(meta, cloudMeta()); } catch (e){} try { Object.assign(meta, cloudDev()); } catch (e){}
  if (kind === 'save') for (const key of ['home', 'boat', 'cash', 'fleet', 'fleetValue', 'streak', 'gameDays']) delete meta[key];
  if (opt && typeof opt.sid === 'string' && ERR_UUID.test(opt.sid)) meta.sid = opt.sid;
  const spor = opt && Array.isArray(opt.spor) ? opt.spor : errSporOf(kind, msg);
  errSend({msg:srcMapStr(msg).slice(0, 400), src:srcMapStr(src).slice(0, 200), stack:errWithSpor(srcMapStr(stack), spor).slice(0, 2000), meta});
  if (kind === 'throw' && CLOUD.on && ERR.ready && typeof FEEDBACK !== 'undefined') setTimeout(() => { try { FEEDBACK.nudge('err'); } catch (e){} }, 2000);   // what the player saw helps (06e-feedback.js)
}
function errSend(e){
  if (!ERR.ready){ ERR.pend.push(e); return; }
  cloudRpc('tm_error', e).catch(() => errKeep([e]));
}
const errOk = e => !!e && typeof e === 'object';
function errStored(){ try { const q = JSON.parse(localStorage.getItem(ERRQ_KEY) || '[]'); return Array.isArray(q) ? q.filter(errOk) : []; } catch (e){ return []; } }
function errQueue(){ return errStored().concat(ERR.mem); }
function errKeep(list){
  try { const now = Date.now(), add = (list || []).filter(errOk).map(e => ({...e, at:e.at || now})), fresh = e => now - (e.at || 0) < 7 * 864e5;
    try { localStorage.setItem(ERRQ_KEY, JSON.stringify(errStored().concat(ERR.mem, add).filter(fresh).slice(-25))); ERR.mem = []; }
    catch (e){ ERR.mem = ERR.mem.concat(add).filter(fresh).slice(-25); }   // (no room: the new ones wait on the page, steg 227)
  } catch (e){}
}
async function errFlush(){
  if (ERR.sending || !cloudOn() || navigator.onLine === false) return;
  const q = errQueue(); if (!q.length) return;
  ERR.sending = true; ERR.mem = [];
  try { localStorage.removeItem(ERRQ_KEY); } catch (e){}
  for (let i = 0; i < q.length; i++){
    const e = q[i], age = Math.round((Date.now() - (e.at || Date.now())) / 60000);
    const meta = {...(e.meta || {}), late_min:age};
    try { await cloudRpc('tm_error', {msg:e.msg, src:e.src, stack:e.stack, meta}); }
    catch (x){ errKeep(q.slice(i)); break; }
  }
  ERR.sending = false;
}
// what the trap caught goes here from now on, and what it caught before the cloud was loaded comes now
(function errTake(){
  const T = typeof window !== 'undefined' && window.DSB_ERRTRAP; if (!T) return;
  T.to = (m, s, st, k) => cloudErr(m, s, st, k);
  addEventListener('pagehide', () => { if (!ERR.ready && ERR.pend.length) errKeep(ERR.pend.splice(0)); });   // a page closed at the gate or the loading: next time
  // the service worker's errors come as a message (src/pwa/sw.js swErr)
  try { if (navigator.serviceWorker) navigator.serviceWorker.addEventListener('message', e => { const d = e.data;
    if (d && Array.isArray(d.dsbErr)) for (const q of d.dsbErr) cloudErr(q.msg, 'sw', q.stack + (q.v ? '\nsw ' + q.v : ''), 'sw'); }); } catch (e){}
  const q = T.q.splice(0); for (const [m, s, st, k] of q) cloudErr(m, s, st, k);
})();
// the game is up (cloudStart) or did not start (bootFail): what waited goes now, and the page starts watching for hangs and crashes
function errStart(){
  if (ERR.ready) return;
  ERR.ready = true;
  const p = ERR.pend.splice(0); for (const e of p) errSend(e);
  errFlush(); addEventListener('online', () => setTimeout(errFlush, 3000));
  setTimeout(errFlush, 60000);
  // (and again every 2.5 minutes: an error kept while the cloud said no is held back by cloudRpc's pause after a failure (RPCB, at
  // most RPC_BMAX), and until 18.11.2026 nothing asked again after the pause before the next start; errtest. Cheap when nothing waits)
  setInterval(errFlush, 150000);
  try { if (navigator.serviceWorker && navigator.serviceWorker.controller) navigator.serviceWorker.controller.postMessage({dsbErrPull:1}); } catch (e){}   // what the worker kept
  hangWatch();
}
// ---------- a page that stops or stands still while it is on the screen ----------
// Android ends a page that uses too much memory, a GPU driver can take the browser with it, and a page in an endless loop can only be
// closed: none of it gives an error. Each page writes how it is every five seconds (ALIVE_KEY: on the screen or not, the view, the
// quality, how long it has been up, the JS memory) and takes it away at pagehide. A page that finds another one's note, five beats
// old and written while that page was on the screen, knows that page stopped without closing: a crash (or the battery), sent as
// «Krasj». A page in the background is often ended by the phone without a pagehide; that is not a fault and is not sent.
// A stale note is looked for every five seconds, not only at the start (13.12.2026): Safari reloads a crashed page within the 25 s, so
// the new page skipped the note and the crash was told first at some later start. And it is told only when it has stood still
// ALIVE_WAIT more while this page ran: in production 66 of 212 «crashes» on Windows (14 days to 13.12.2026) were pages that beat on
// after the computer woke. A page that itself stood still starts the wait over.
// Only a page found soon after it stopped is a «Krasj» (14.12.2026): the browser or the player opened the game again at once (Safari
// reloads a crashed page by itself, Android's «Aw, Snap!» has a button). In production in December 2026 only a small part of the
// «crashes» were found within a minute; most were found hours or days later, by the next start, from pages the phone ended without
// telling the page it was hidden (an app swiped away in the app switcher). Those cannot be told from a crash, so they go as «Ukjent slutt» (src
// 'borte'), which the brake, the push and the triage do not count. When a page first found the note is kept in it (f), so a page that
// found it and closed before it could tell does not make it late for the next. The beat also says whether the page had the focus (fo).
const ALIVE_KEY = 'dsb_alive', ALIVE = {id:'p' + Math.random().toString(36).slice(2, 10), t0:Date.now(), seen:{}, last:0}, ALIVE_STALE = 25000, ALIVE_WAIT = 15000, ALIVE_SOON = 180000;
function aliveRead(){ try { const a = JSON.parse(localStorage.getItem(ALIVE_KEY) || '{}'); return a && typeof a === 'object' ? a : {}; } catch (e){ return {}; } }
function aliveBeat(gone){
  try {
    const a = aliveRead();
    if (gone) delete a[ALIVE.id];
    else { let d = {}; try { d = cloudDev(); } catch (e){}
      const mem = performance && performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null;
      // (steg 139: the session and the trace too, for it is the next page that tells of a crash: CLOUD.sid is gone with this one)
      let spor = null; try { spor = window.DSB_ERRTRAP && DSB_ERRTRAP.spor ? DSB_ERRTRAP.spor() : null; } catch (e){}
      a[ALIVE.id] = {t:Date.now(), vis:!document.hidden, fo:typeof document.hasFocus === 'function' ? document.hasFocus() : null, up:Math.round((Date.now() - ALIVE.t0) / 1000), view:d.view, lvl:d.lvl, mem, gl:d.gl, ready:typeof SIMREADY !== 'undefined' && !!SIMREADY,
        v:(document.querySelector('meta[name=dsb-version]') || {}).content || 'dev', sid:CLOUD.sid || null, spor}; }
    localStorage.setItem(ALIVE_KEY, JSON.stringify(a));
  } catch (e){}
}
function aliveCheck(){
  const a = aliveRead(), now = Date.now(); let changed = false;
  if (now - ALIVE.last > 12000) ALIVE.seen = {};
  ALIVE.last = now;
  for (const id of Object.keys(a)){
    if (id === ALIVE.id) continue;
    const b = a[id] || {};
    if (now - (b.t || 0) < ALIVE_STALE){ delete ALIVE.seen[id]; continue; }   // another page of the game, still beating
    if (b.vis){
      const s = ALIVE.seen[id];
      if (!s || s.t !== b.t){ ALIVE.seen[id] = {t:b.t, at:now}; if (!b.f){ b.f = now; changed = true; } continue; }
      if (now - s.at < ALIVE_WAIT || !ERR.ready) continue;   // (kept until this page can send: a page that dies while it loads leaves it for the next)
    }
    delete ALIVE.seen[id]; delete a[id]; changed = true;
    if (!b.vis) continue;
    const where = !b.ready ? 'under lasting' : b.view === '3d' ? '3d' : 'kart', mins = Math.round((now - b.t) / 60000);
    const found = Math.max(0, Math.round(((b.f || now) - b.t) / 1000)), soon = found * 1000 <= ALIVE_SOON;
    const msg = (soon ? 'Krasj: siden stoppet mens den var på skjermen · ' : 'Ukjent slutt: siden ble borte mens den var på skjermen · ') + where;
    delete CLOUD.errSeen[msg.slice(0, 160)];   // (each dead page is its own crash, not «the same error once»)
    cloudErr(msg, soon ? 'crash' : 'borte',
      JSON.stringify({version:b.v, up_s:b.up, view:b.view, lvl:b.lvl, js_mb:b.mem, gl_mb:b.gl == null ? null : b.gl, min_ago:mins, found_s:found, fo:b.fo == null ? null : b.fo}), 'crash',
      {sid:b.sid, spor:Array.isArray(b.spor) ? b.spor : null});
  }
  if (changed) try { localStorage.setItem(ALIVE_KEY, JSON.stringify(a)); } catch (e){}
}
(function aliveStart(){
  if (typeof document === 'undefined' || typeof localStorage === 'undefined') return;
  aliveCheck(); aliveBeat();
  setInterval(() => { aliveCheck(); aliveBeat(); }, 5000);
  document.addEventListener('visibilitychange', () => aliveBeat());
  addEventListener('blur', () => aliveBeat()); addEventListener('focus', () => aliveBeat());   // (fo: the app switcher, another window)
  addEventListener('pagehide', () => aliveBeat(true));
  addEventListener('pageshow', e => { if (e.persisted) aliveBeat(); });   // back from the browser's cache
})();
// a hang: a timer every second that comes late by seconds while the page is on the screen (a long task: the time away played at
// once, a big build, a loop). Over two minutes is a computer that slept, not a hang. Each bucket once a session (cloudErr).
function hangWatch(){
  let last = performance.now(), vis = !document.hidden;
  document.addEventListener('visibilitychange', () => { last = performance.now(); vis = !document.hidden; });
  setInterval(() => {
    const n = performance.now(), gap = (n - last) / 1000; last = n;
    if (!vis || document.hidden || gap < 5 || gap > 120) return;
    const b = gap < 10 ? '5–10' : gap < 30 ? '10–30' : '30–120';
    let d = {}; try { d = cloudDev(); } catch (e){}
    // (steg 139: in 3D, whether it was the first frames, how long the view had been up, the longest frame since the last message and,
    // when the profile is on, the part of the frame that took the most; view3d/24-cinema.js HFR)
    let f = null; try { f = typeof G3 !== 'undefined' && G3.hangInfo ? G3.hangInfo() : null; } catch (e){}
    cloudErr('Heng: spillet sto stille i ' + b + ' s · ' + (d.view || '?'), 'hang', JSON.stringify(Object.assign({s:Math.round(gap * 10) / 10, view:d.view, lvl:d.lvl, js_ms:d.js,
      js_mb:performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null}, f ? {g3:f} : {})), 'hang');
  }, 1000);
}
// the save goes up when it has changed (every three minutes and when the page closes); an older one than the cloud's is refused,
// and then the player chooses
// ---------- the save between devices (05.10.2026; supabase/migrations/20261005200000_save_sync.sql) ----------
// Jonas lost a game: a phone left open with an old one saved it every three minutes, always «newest» by the clock, and the tablet pulled
// it over his. Now each device keeps which cloud save its game comes from (dsb_sync_<user>: the cloud's saved_at, and the time of the
// local save then). The cloud refuses a save from a device that has not met its newest one, and nothing is pulled over a game that has
// been played since it was last in step: then the player chooses, seeing what each game is (day, money, boat). Whatever is replaced is
// kept: on this device (KEY_PREV) and in the cloud's history, and both can be taken back under Settings («Tidligere lagringer»).
const syncKey = () => 'dsb_sync_' + ((CLOUD.user && CLOUD.user.id) || '');
function syncGet(){ try { return JSON.parse(localStorage.getItem(syncKey()) || 'null'); } catch (e){ return null; } }
// (the game was taken by another device while this page had it, cloudPassed: kept on the device until it has the game again, so a
// page loaded again after that takes the account's game, whatever time its own old one says, cloudSync; tilbakemelding 376, 23.11.2026)
const passKey = () => 'dsb_passed_' + ((CLOUD.user && CLOUD.user.id) || '');
// the account is ahead of the storage on this device: set when a save reached the account from the page while the storage would not
// take it (cloudSaveSoon), gone when the device has the game again (save, cloudTake)
// (the key is always there, '0', written with the sync record while there is room, and the mark is the same key as '1': a value of the
// same length fits a storage with not one character free, where a new key of some 40 characters did not)
const aheadKey = () => 'dsb_ahead_' + ((CLOUD.user && CLOUD.user.id) || '');
const aheadUser = () => !!(CLOUD.user && CLOUD.user.id);   // (no user, no mark: the key would be shared by whoever signs in here)
function aheadGet(){ try { return aheadUser() && localStorage.getItem(aheadKey()) === '1'; } catch (e){ return false; } }
function aheadSet(on){ if (!aheadUser()) return; try { localStorage.setItem(aheadKey(), on ? '1' : '0'); } catch (e){ if (!on) try { localStorage.removeItem(aheadKey()); } catch (e2){} } }
// If writing the mark runs out of space, also try the current tab's storage for reloads.
function transferMark(key, value){
  if (value === undefined){
    try { const v = sessionStorage.getItem(key); if (v) return v; } catch (e){}
    try { return localStorage.getItem(key); } catch (e){ return null; }
  }
  try { sessionStorage.removeItem(key); } catch (e){}
  try { if (value) localStorage.setItem(key, value); else localStorage.removeItem(key); }
  catch (e){ if (value) try { sessionStorage.setItem(key, value); } catch (e2){} }
}
// Older pages stored '1' before attempting the upload. Only a new receipt can mean success.
// Keep the in-memory API (1 confirmed, 2 unresolved), treating unknown stored values as unresolved.
function passState(){
  const mark = transferMark(passKey());
  if (CLOUD.pass === '2' || (mark && mark !== 'ack')) return '2';
  // A previous full-storage fallback in this tab must not hide a later legacy write.
  if (mark === 'ack'){
    try { const disk = localStorage.getItem(passKey()); if (disk && disk !== 'ack') return '2'; } catch (e){ return '2'; }
  }
  return CLOUD.pass || (mark === 'ack' ? '1' : '');
}
function passSet(on, unsafe){
  CLOUD.pass = on ? (unsafe ? '2' : '1') : '';
  transferMark(passKey(), CLOUD.pass === '1' ? 'ack' : CLOUD.pass);
}
// (what the start chose between two games, told when the session has begun: cloudEv has nowhere to put it before, and a game taken
// loads the page again)
function cloudEvLater(k, d){ try { const q = JSON.parse(sessionStorage.getItem('dsb_evq') || '[]'); if (q.length < 20) q.push([k, d || {}]); sessionStorage.setItem('dsb_evq', JSON.stringify(q)); } catch (e){} }
function syncSet(rev, at, rv, sq, mk){ try { if (aheadUser() && localStorage.getItem(aheadKey()) == null) localStorage.setItem(aheadKey(), '0'); } catch (e){} try { localStorage.setItem(syncKey(), JSON.stringify({rev, at, rv:rv == null ? null : rv, sq:sq == null ? null : sq, ...(mk ? {mk} : {})})); } catch (e){} }
// (mk: what the game sent had come to, cloudMark, so the next start knows whether anything has happened here since: cloudSync)
// (sq: the save count, S.seq, of the game sent; a game on the device with a lower count than that is older than what this device sent,
// written back over it by a page left open since: cloudSync takes the account's then. rv is also kept by the page itself, TAB.rv, so a
// page that is behind never sends from the revision another page of this device has come to.)
// which device a save comes from (11.10.2026, supabase/migrations/20261011120000_sync.sql): a random id kept on the device, and a name for
// the dialogs. The server counts the saves (rev); the device keeps the revision its game comes from (sync.rv).
function deviceId(){
  try { let d = localStorage.getItem('dsb_device'); if (!d){ d = 'd' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36); localStorage.setItem('dsb_device', d); } return d; }
  catch (e){ return CLOUD.dev || (CLOUD.dev = 'd' + Math.random().toString(36).slice(2, 12)); }
}
function deviceName(){
  const ua = navigator.userAgent;
  return /iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'iPad' : /iPhone|iPod/.test(ua) ? 'iPhone' : /Android/.test(ua) ? (/Mobile/.test(ua) ? 'Android' : 'Android-nettbrett') : /Windows/.test(ua) ? 'PC' : /Macintosh/.test(ua) ? 'Mac' : 'Annen enhet';
}
// A clock tick can contain several saves. Only the exact acknowledged local generation may be skipped.
function cloudCurrent(){
  return !!S && !!S.lastReal && S.lastReal === CLOUD.lastSave && S.seq === CLOUD.lastSeq && !CLOUD.forceNext;
}
function cloudRefreshStatus(){
  if (CLOUD.receipt && !cloudCurrent()) CLOUD.receipt = null;
  const el = document.getElementById('syncNote'), t = CLOUD.saveToast && document.getElementById('toast');
  const visible = t && t.classList.contains('on') && t.textContent === CLOUD.saveToast;
  if (!visible) CLOUD.saveToast = null;
  if (!el && !visible) return;
  const text = cloudStatusText();
  if (el) el.textContent = text;
  if (visible) t.textContent = CLOUD.saveToast = text;
}
function cloudStatus(s){ CLOUD.stat = s; if (s === 'ok') CLOUD.okAt = Date.now(); cloudRefreshStatus(); }
function cloudStatusText(){
  const L2 = cloudL;
  // (the device's storage would not take the save, steg 227: said first, since the lines under call the device safe)
  if (typeof SAVEFULL !== 'undefined' && SAVEFULL.at){
    const okNow = CLOUD.on && CLOUD.ready && !CLOUD.guest && !CLOUD.lost && !CLOUD.banned && navigator.onLine !== false && CLOUD.stat !== 'error' && CLOUD.stat !== 'offline';
    return L2('Enheten har ikke plass til å lagre spillet. ', 'This device has no room to save the game. ') + (okNow
      // (not `pending`: every save moves S.lastReal, and the one sent is never the last, so the wait never ended)
      // (putAt: a save that reached the account; okAt is also set when the account merely answers, cloudRecheck)
      ? (CLOUD.putAt ? L2('Lagret på kontoen kl. ', 'Saved to your account at ') + new Date(CLOUD.putAt).toLocaleTimeString(L2('nb-NO', 'en-GB'), {hour:'2-digit', minute:'2-digit'}) + L2('. Det som skjer etterpå, lagres på kontoen hvert halve minutt så lenge du har nett.', '. What happens after is saved to your account every half minute as long as you are online.')
        : L2('Det lagres på kontoen i stedet, hvert halve minutt så lenge du har nett. Klokkeslettet for siste lagring kommer her.', 'It is saved to your account instead, every half minute as long as you are online. The time of the last save will show here.'))
      : L2('Spillet er ikke lagret noe sted akkurat nå. Ikke lukk spillet.', 'The game is not saved anywhere right now. Do not close the game.'));
  }
  if (CLOUD.guest && CLOUD.pausedGuest) return L2('Gjestespillet kan bare lagres på denne enheten nå.', 'Your guest game can only be saved on this device now.');
  if (navigator.onLine === false || CLOUD.stat === 'offline') return L2('Ikke lagret i skyen ennå: ingen nett. Spillet lagres på kontoen så snart du er på nett igjen. Vent med å bytte enhet til det står «Lagret».', 'Not saved to the cloud yet: no network. The game is saved to the account as soon as you are online again. Wait with switching devices until it says «Saved».');
  if (CLOUD.stat === 'banned' || CLOUD.banned) return L2('Kontoen er stengt: spillet lagres bare på denne enheten.', 'The account is closed: the game is saved on this device only.');
  if (CLOUD.on && !CLOUD.ready && !CLOUD.guest) return L2('Uten kontakt med kontoen: spillet lagres bare på denne enheten til kontoen svarer igjen. Vent med å bytte enhet til det står «Lagret».', 'No contact with your account: the game is saved on this device only until the account answers again. Wait to switch device until it says «Saved».');
  if (CLOUD.lost) return L2('Innloggingen har gått ut: spillet lagres bare på denne enheten til du logger inn igjen.', 'Your sign-in has run out: the game is saved on this device only until you sign in again.');
  if (CLOUD.stat === 'error'){
    const local = typeof SAVEFULL !== 'undefined' && SAVEFULL.savedAt && S && SAVEFULL.savedSeq === S.seq;
    return (local ? L2('Siste endring er lagret på denne enheten. ', 'Your latest change is saved on this device. ') : '') +
      L2('Lagringen til kontoen feilet. Vent med å bytte enhet. Vi prøver igjen om litt.', 'Saving to the account failed. Wait before switching devices. We’ll try again soon.');
  }
  if (CLOUD.stat === 'saving') return L2('Lagrer …', 'Saving …');
  if (CLOUD.putAt){
    const t = new Date(CLOUD.putAt).toLocaleTimeString(L2('nb-NO', 'en-GB'), {hour:'2-digit', minute:'2-digit'});
    return L2('Lagret på kontoen kl. ', 'Saved to your account at ') + t +
      (cloudCurrent() && !TAB.held && !TAB.lost && !cloudChoosing() && !SAVE_OFF
        ? L2('. Du kan bytte enhet.', '. You can switch devices.')
        : L2('. Vent med å bytte enhet til siste endring er lagret.', '. Wait until the latest change is saved before switching devices.'));
  }
  return L2('Lagring på kontoen er ikke bekreftet ennå. Vent med å bytte enhet.', 'Saving to your account is not confirmed yet. Wait before switching devices.');
}
// what a game is: its day, money and boat (sent with every save, shown when two games meet)
function saveSum(o){
  if (!o) return null;
  // save() stores the bound vessel's fields in her fleet row. During play the live fields take precedence, even an empty name or a cleared licence.
  const fleet = Array.isArray(o.fleet) ? o.fleet : [];
  const cur = fleet.find(v => v && v.id === o.cur) || fleet[0] || {};
  const b = o.boat || cur.boat || {}, name = o.boatName !== undefined ? o.boatName : cur.boatName;
  const m = {t:Math.round(o.t || 0), day:Math.floor((o.t || 0) / 1440) + 1, cash:Math.round(o.cash || 0), boat:name || '', type:b.type || '', tut:!!(o.tut && o.tut.v), fleet:fleet.length || 1};
  // (HS5b, 27.11.2026: the accounts beside the cash, the loans, every vessel's type and the rights' value, for the server's check of the
  // kroner, core/03-simulation.js saveWorth. A summary without them is one the check cannot read: the kroner are not checked on it, and
  // from 6.12.2026 the account is out of the lists until a save has them again, 20261130120000_cheat_shared.sql)
  try { if (typeof saveWorth === 'function' && (o.fleet || []).length) Object.assign(m, saveWorth(o)); } catch (e){}
  // (07.12.2026: the fleet's quota lengths, for the quota cooperation between members, 20261208010000_lag2_coop.sql: who can lend or take)
  try {
    // The server checks membership, so count a length only once before limiting the list.
    const rights = new Set();
    for (const v of fleet){
      const lic = v && v.id === o.cur && o.lic !== undefined ? o.lic : v && v.lic;
      if (lic && lic.id) rights.add(String(lic.id).slice(0, 8));
    }
    m.hj = [...rights].slice(0, 12);
  } catch (e){}
  // (01.12.2026: how far a new game has come in the opening, for the server's funnel, core/05-vessels.js openSum; Jonas «Tell fra lagringene»)
  try { const op = typeof openSum === 'function' ? openSum(o, typeof TSTEPS !== 'undefined' ? TSTEPS.map(s => s.id) : []) : null; if (op) m.op = op; } catch (e){}
  return m;
}
function sumText(m, clock, plain = false){
  if (!m) return cloudL('ukjent', 'unknown');
  const V = typeof VESSELS !== 'undefined' && VESSELS[m.type], vn = V ? String(cloudL(V.name.no, V.name.en)).split(' (')[0] : '';
  const n = Math.round(m.cash || 0), cash = (n < 0 ? '−' : '') + String(Math.abs(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return cloudL('Dag ', 'Day ') + m.day + (clock ? ' ' + clock : '') + ' · ' + cloudL(cash + ' kr', 'NOK ' + cash) + (m.boat ? ' · «' + (plain ? String(m.boat) : gEsc(m.boat)) + '»' : '') + (vn ? ' (' + vn + ')' : '') + (m.fleet > 1 ? ' · ' + m.fleet + cloudL(' båter', ' boats') : '') + (m.tut ? cloudL(' · i første tur', ' · on the first trip') : '');
}
// One game per account (Jonas 08.10.2026: «Det skulle bare vært sånn at det var EN lagring … Men alle må kunne stole på dette»): when
// this device and the account have both been played since they were last in step, the one saved last (11.10.2026; before it was the one furthest in game time) goes on by
// itself, and the other is kept (the account's in its history, this device's as the save before), to be had back under Innstillinger
// › Tidligere lagringer. The player is only told. (Old summaries without t: their day.)
const sumT = s => !s ? -1 : s.t != null ? s.t : ((s.day || 1) - 1) * 1440;
function cloudKeptNote(where){ const m = where === 'cloud' ? cloudL('Vi fortsetter fra den nyere lagringen på kontoen din.', 'Continuing from the newer save on your account.') : cloudL('Vi fortsetter fra den nyere lagringen på denne enheten.', 'Continuing from the newer save on this device.');
  if (typeof toast === 'function' && typeof S !== 'undefined' && S) toast(m); else try { sessionStorage.setItem('dsb_note', m); } catch (e){} }
// the choice is open (or its summary on the way): no save goes to the account meanwhile; another dialog over it lets the next try ask again
const cloudChoosing = () => CLOUD.transferring || CLOUD.choosing || CLOUD.picking || !!document.getElementById('cgHere');
// A previous local save is replaceable (loadCode may even evict it for space). Check the exact bytes again after loading.
function cloudLocalCopy(raw, prepare){
  if (!raw) return false;
  try {
    if (prepare && localStorage.getItem(KEY_PREV) == null) localStorage.setItem(KEY_PREV, raw);
    return localStorage.getItem(KEY_PREV) === raw;
  } catch (e){ return false; }
}
// The account game has already been chosen. Keep the original, including an in-memory-only save, throughout retries.
async function cloudSideRetry(copy){
  const off = SAVE_OFF;
  SAVE_OFF = true; CLOUD.picking = true;
  try {
    while (copy.archived !== true){
      if (!tabMine()) return new Promise(() => {});
      const local = cloudLocalCopy(copy.raw, true);
      cloudGateShow('<p class="cg-lead">' + cloudL('Kopien er ikke bekreftet på kontoen', 'Backup not confirmed on your account') + '</p><p class="cg-small">' +
        cloudL('Spillet fra kontoen vil erstatte spillet her. ', 'The account save will replace the game here. ') +
        (local ? cloudL('Lokal kopi av spillet her er lagret. Den kan forsvinne hvis enheten går tom for plass.',
          'A local copy of this game is saved. It may be lost if this device runs out of space.')
        : cloudL('Ingen sikkerhetskopi av spillet her er bekreftet. Fortsetter du nå, kan du miste det for godt.',
          'No backup of the game on this device is confirmed. If you continue now, you may lose it permanently.')) +
        '</p><div class="cg-btns">' + cloudBtn('cgSideRetry', cloudL('Prøv igjen', 'Try again'), true) +
        cloudBtn('cgSideContinue', cloudL('Fortsett uten bekreftet kopi på kontoen', 'Continue without a confirmed account backup')) + '</div>');
      const retry = await new Promise(resolve => {
        document.getElementById('cgSideRetry').onclick = () => resolve(true);
        document.getElementById('cgSideContinue').onclick = () => resolve(false);
      });
      if (!tabMine()) return new Promise(() => {});
      cloudGateShow('<p>' + (retry ? cloudL('Lagrer sikkerhetskopi …', 'Saving backup …') : cloudL('Henter spillet ditt …', 'Fetching your game …')) + '</p>');
      if (!retry) break;
      copy = await cloudSide(copy.raw, copy.kind) || copy;
    }
    return copy;
  } finally { CLOUD.picking = false; SAVE_OFF = off || !!TAB.lost; }
}
// The account's game onto this device, and start again with it.
async function cloudTake(cs, copy, decoded){
  if (copy && !copy.file && copy.archived !== true) copy = await cloudSideRetry(copy);
  if ((copy || decoded) && !tabMine()) return new Promise(() => {});   // another tab took over while the choice or the upload was pending
  const o = decoded ? await loadDecoded(decoded, true) : await loadCode(cs.data, true); passSet(false); aheadSet(false); syncSet(cs.saved_at, o.lastReal || Date.parse(cs.saved_at), cs.rev, o.seq); sessionStorage.setItem('dsb_pulled', cs.saved_at);
  const other = cs.device && cs.device !== deviceId();
  if (other || copy){
    const notes = [other ? cloudL('Fortsetter der du slapp på ' + (cs.device_name || 'en annen enhet') + '. ', 'Going on where you left off on ' + (cs.device_name || 'another device') + '. ') + sumText(cs.summary || saveSum(o), null, true) + '.'
      : cloudL('Fortsetter med spillet fra kontoen.', 'Continuing with the game from your account.')];
    if (copy && copy.archived === true) notes.push(cloudL('Det andre spillet er lagret på kontoen i 30 dager under Innstillinger › Tidligere lagringer.', 'The other game is saved on your account for 30 days under Settings › Earlier saves.'));
    else if (copy && copy.file) notes.push(cloudL('Du har bekreftet en kopi av det andre spillet i filen du lagret.', 'You verified a copy of the other game in the file you saved.'));
    else if (copy) notes.push(cloudLocalCopy(copy.raw, false)
      ? cloudL('Lokal kopi finnes under Innstillinger › Tidligere lagringer på denne enheten.', 'A local copy is available under Settings › Earlier saves on this device.')
      : cloudL('Ingen sikkerhetskopi av det andre spillet er bekreftet.', 'No backup of the other game is confirmed.'));
    try { sessionStorage.setItem('dsb_note', notes.join(' ')); } catch (e){}
  }
  location.reload(); return new Promise(() => {});
}
// at the start: the account has a game; which goes on
// signed in with another account than the one the game here (lo) belongs to (tilbakemelding #1607, 22.12.2026): the game bears a player
// name (only a registered account has one) that the server does not hold for this account, and this device was never in step with it
// (sync). The sign-in ran out, and the next was made another way (Google, Apple, e-mail): the game went on and was saved to the new
// account without a word, and the friends and the fiskarlag, kept by account on the server, seemed gone. Asked before either game goes
// on, once a page; the one here is not touched. No answer about the name fails the start, as the account's save does; a server without
// names (404) asks nothing
async function acctCheck(lo, sync){
  if (!lo || !lo.user || sync || CLOUD.acctOk) return;
  let nm = null; try { nm = await cloudRpc('name_mine', {}) || {}; } catch (e){ if (!/ 404$/.test(e.message)) throw e; }
  if (nm && !nm.removed && nm.name !== lo.user){   // (removed: a name the admin took away was this account's all the same)
    const other = await new Promise(res => {
      cloudGateShow('<p class="cg-lead">' + cloudL('Er dette riktig konto?', 'Is this the right account?') + '</p><p class="cg-small">' +
        (CLOUD.user.email ? cloudL('Du er logget inn som ', 'You are signed in as ') + '<b>' + gEsc(CLOUD.user.email) + '</b>. ' : '') +
        cloudL('Spillet på denne enheten hører til kontoen ', 'The game on this device belongs to the account ') + '<b>' + gEsc(lo.user) + '</b>. ' +
        cloudL('Vennene og fiskarlaget ditt følger kontoen, så logg inn på samme måte som før (Google, Apple eller e-post) for å ha dem med.',
          'Your friends and your fishing club follow the account, so sign in the same way as before (Google, Apple or e-mail) to have them with you.') + '</p>' +
        '<div class="cg-btns">' + cloudBtn('cgOther', cloudL('Bytt konto', 'Switch account'), true) + cloudBtn('cgKeep', cloudL('Fortsett med denne', 'Go on with this one')) + '</div>');
      document.getElementById('cgOther').onclick = () => res(true); document.getElementById('cgKeep').onclick = () => res(false);
    });
    cloudEvLater('sync_pick', {pick:other ? 'other' : 'here', how:'account'});
    if (other){   // (signed out at WorkOS too, or its page signs the same account in again; the start after it is the sign-in)
      CLOUD.out = true;
      try { await CLOUD.ak.signOut({returnTo:location.origin + location.pathname}); } catch (e){ console.error(e); location.reload(); }
      return new Promise(() => {});
    }
    cloudGateHide();
  }
  CLOUD.acctOk = true;
}
async function cloudSync(cs){
  // (saveRaw: the game that is played, also when the storage would not take it and still holds an older one, steg 227: asked again in
  // the middle of a session, cloudRecheck, the older one in the storage read as «behind the account» and the page was swapped for it)
  const rev = cs && cs.saved_at, localRaw = saveRaw(), lo = (() => { try { return localRaw ? JSON.parse(localRaw) : null; } catch (e){ return null; } })(), local = lo ? (lo.lastReal || 0) : 0, sync = syncGet();
  await acctCheck(lo, sync);
  if (!cs || !cs.data) return;   // the account has no game: the one here goes on
  // this device lost the game to another one and has not had it since: the account's game goes on, and the one here is kept (Tidligere
  // lagringer). The time of the game here says nothing then: every save on the page that was passed, the one as it is hidden or closed
  // too, sets it to now, so a PC left open since the day before read as «played here since», was the last by the clock, and wrote its
  // day-old game over the one played on the phone all day (tilbakemelding 376, 23.11.2026)
  // Never let a concurrently written legacy mark enter the old automatic replacement path.
  const passed = passState();
  if (passed === '2' && localRaw != null && cs.data){
    const decoded = await codeRead(cs.data);
    await transferHead(cs.rev);
    if (localRaw !== decoded.raw) return transferResolve(cs, decoded, localRaw);
  }
  passSet(false);
  const lostAt = (() => { try { const v = +localStorage.getItem(lostKey()) || 0; localStorage.removeItem(lostKey()); return v; } catch (e){ return 0; } })();
  if (passed && lo && cs.device && cs.device !== deviceId() && sessionStorage.getItem('dsb_pulled') !== rev){
    cloudEvLater('sync_pick', {pick:'cloud', how:'passed'}); cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs); }
  // the account has a game from this device that the storage here never got (aheadSet: the storage was full and the game went up from
  // the page), and this page did not send it: it started from the older game in the storage. Its count says nothing then (a lower
  // count is only fewer saves: half an hour played without a network from the older game is still behind the account's), so the time
  // does: a game here saved after this device was last in step has been played, both have, and the player picks, guided (cloudPick),
  // the other one kept; one not saved since is untouched, and the account's game goes on by itself, the one here kept all the same
  const marked = !!lo && aheadGet() && !SAVEFULL.ahead;
  // the game here is older than the one this device sent (a page left open wrote its game back over it): the account's, whatever else
  // (after taking it the counts are the same, so this never goes round)
  if (!marked && lo && sync && Date.parse(sync.rev) === Date.parse(rev) && sync.sq != null && (lo.seq || 0) < sync.sq){
    cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs); }
  if (marked){
    if (local <= ((sync && sync.at) || 0) + 150000){
      cloudEvLater('sync_pick', {pick:'cloud', how:'ahead'}); cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs, await cloudSide(localRaw, 'local')); }
    const k = await cloudPick(saveSum(lo), cs.summary, {dev:cs.device_name, own:!!cs.device && cs.device === deviceId(), when:cs.updated_at || rev, hereAt:local, how:'ahead'});
    if (k === 'cloud'){ cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs, await cloudSide(localRaw, 'conflict')); }
    await cloudKeepCloud(); cloudGateHide(); aheadSet(false);
    CLOUD.forceNext = true; syncSet(rev, 0, cs.rev); return;
  }
  if (sessionStorage.getItem('dsb_pulled') === rev) return;                                        // just loaded it (never in a loop)
  // the game here locked the page twice in a row as it was built (11-boot.js BOOTG; Adrian 06.11.2026: Autonav set just before the app
  // was closed, the route never sent): the account's copy of this device's game, from before what was played here since, goes on, and
  // the one here is kept (Tidligere lagringer). Once: the start after it tries that game, and the safe start comes after that
  // (own: the account's game is this device's own and no later than the game here, a save whose answer never came back; see below)
  // (never a game here that is behind the one this device last had answered, sync.sq: a page left open that wrote its game back)
  const own = !!(lo && sync && cs.device && cs.device === deviceId() && Date.parse(sync.rev) !== Date.parse(rev) && local >= Date.parse(rev) && (sync.sq == null || (lo.seq || 0) >= sync.sq));
  // (nor one with a lower count than the account's game itself: that was sent by another page of this device, and the time of the game
  // here is only when the older page last saved, which is now on any page that lives. The account's goes on, the one here is kept;
  // tilbakemelding #1976, as in cloudConflict)
  if (own && (lo.seq || 0) < await codeRead(cs.data).then(d => d.o.seq || 0, () => 0)){
    cloudEvLater('sync_pick', {pick:'cloud', how:'behind'}); cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs, CLOUD.guest ? undefined : await cloudSide(localRaw, 'conflict')); }   // (a guest: KEY_PREV, as there)
  // (only a copy a few minutes before, as the saves go up at least every five minutes, cloudTick: one more than ten minutes behind the game here is from
  // saves that never reached the account, played on without a network or with the sign-in run out, or a game the player chose against
  // (at 0), and taking it set the game back hours; the safe start comes instead, with the game here. Tilbakemelding #989)
  const behind = local - (own ? Date.parse(rev) : (sync && sync.at) || 0);
  if (lo && sync && (Date.parse(sync.rev) === Date.parse(rev) && local > (sync.at || 0) + 1000 || own && local > Date.parse(rev) + 1000) && behind <= SYNC_BEHIND_MS && typeof bootgRescue === 'function' && bootgRescue()){
    try { sessionStorage.setItem('dsb_note', cloudL('Spillet stoppet under oppstarten. Vi fortsetter fra den siste lagringen på kontoen din, litt før. Se etter en lokal kopi under Innstillinger › Tidligere lagringer.',
      'The game stopped while starting. We go on from the last save on your account, a little earlier. Check Settings › Earlier saves for a local copy.')); } catch (e){}
    cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs); }
  if (!lo || (lo.t || 0) < 1 && !lo.boatName){ cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs); }   // nothing here yet
  if (sync && Date.parse(sync.rev) === Date.parse(rev)){
    // the account has this device's game: on with it
    if (cs.rev != null && sync.rv !== cs.rev) syncSet(sync.rev, sync.at, cs.rev, sync.sq, sync.mk); return; }
  // the account's game is this device's own, and the game here is that one or later: a save that reached the account as the page went
  // (to the payment, the app closed, the tab ended) and whose answer never came back, so this device still counts from the save before
  // it. The game here goes on, counted from the account's revision. Before, it was taken for «the newer one from elsewhere» just below
  // and the game here was swapped for the older one: a boat held for a hop paid for was held no more when the page came back from
  // Stripe, and the hop was marked for a refund (ten of 276 paid hops, Jonas 27.11.2026; tests/hoppskytest.py). saved_at is this
  // device's own clock (S.lastReal of the save sent), as `local` is, so the two are compared on one clock
  if (own){ syncSet(rev, Date.parse(rev), cs.rev, sync.sq); cloudEvLater('sync_pick', {pick:'here', how:'own'}); return; }
  // (not played here since it was last in step, but for the last minute that may not have reached the account as the page closed; or for
  // the five minutes the account may go without a save while nothing happens, cloudTick: then the game here has to have come to just
  // what the one sent had, so a landing, a purchase or gear set here still makes it a choice)
  if (sync && (local <= sync.at + 150000 || sync.mk && local <= sync.at + CLOUD_CALM_MS + 90000 && sync.mk === cloudMark(lo))){ cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs); }   // not played here since: the newer one from elsewhere
  if (!sync && Math.abs(local - Date.parse(rev)) < 3000){ syncSet(rev, local, cs.rev); return; }            // the same save, from before devices kept count
  // a device that has never been in step with this account (signing in from a guest's game, or from the app on the home screen, which
  // keeps storage of its own): the account's game goes on, and the one here is kept (Tidligere lagringer). Before, the newest by the
  // clock went on, and a game just begun could pass a long-played one (13.10.2026)
  if (!sync){ cloudEvLater('sync_pick', {pick:'cloud', how:'never'}); cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs, await cloudSide(localRaw, 'local')); }
  // both have been played since they were last in step: the player picks, guided (cloudPick; Magnus 06.12.2026, «Spilleren velger, med
  // advarsel»; before, the last save went on by itself, Jonas 11.10.2026: «alltid den siste lagringen»), and the other is kept on the
  // server for 30 days. The sign-in that ran out here while another device saved (lostAt) is told as the same choice
  const k = await cloudPick(saveSum(lo), cs.summary, {dev:cs.device_name, when:cs.updated_at || rev, hereAt:local, how:lostAt && cs.device && cs.device !== deviceId() && Date.parse(cs.updated_at || rev) > lostAt ? 'lost' : 'start'});
  if (k === 'cloud'){ cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); return cloudTake(cs, await cloudSide(localRaw, 'conflict')); }
  await cloudKeepCloud(); cloudGateHide();
  CLOUD.forceNext = true; syncSet(rev, 0, cs.rev);   // the game here goes on; its first save replaces the account's (kept 30 days as 'conflict')
}
// saves that have not reached the account for ten minutes while online, short of the sign-in lost or no contact (those have their own
// prompt and strip): the strip tells the player, with a sign-in when the database refuses the one we have (#515)
const SYNC_BEHIND_MS = 10 * 60000;
// Pause once for the union of hidden and offline intervals. Coming back is not a successful save (#604).
function cloudBehindClock(){
  if (!CLOUD.behindSince) return;
  if (document.hidden || navigator.onLine === false){
    CLOUD.behindPaused = CLOUD.behindPaused || Date.now();
  } else if (CLOUD.behindPaused){
    CLOUD.behindSince += Math.max(0, Date.now() - CLOUD.behindPaused);
    CLOUD.behindPaused = 0;
  }
}
function cloudBehind(failed, e){
  const now = Date.now();
  if (!failed){
    if (CLOUD.behind){ cloudEvAny('sync_behind_ok', {why:CLOUD.behind.why, min:Math.round((now - CLOUD.behind.at) / 60000)}); CLOUD.behind = null; syncBanner(); }
    CLOUD.behindSince = CLOUD.behindPaused = 0; return;
  }
  CLOUD.behindSince = CLOUD.behindSince || now;
  cloudBehindClock();
  if (CLOUD.behindPaused || now - CLOUD.behindSince < SYNC_BEHIND_MS) return;
  const why = CLOUD.e401 ? 'innlogging' : cloudWhy(e);
  if (!CLOUD.behind){ CLOUD.behind = {why, at:now}; CLOUD.bannerFold = false; syncBanner(); cloudEvAny('sync_behind', {why, min:Math.round((now - CLOUD.behindSince) / 60000)}); }
  else if (CLOUD.behind.why !== why){ CLOUD.behind.why = why; syncBanner(); }
}
async function cloudSaveSoon(closing, manual){
  // A guest cannot take control from another device. Only resume ordinary, revision-checked
  // writes if the server already has this same guest, device and unchanged revision again.
  if (CLOUD.guest && CLOUD.pausedGuest && !closing && !TAB.held && !CLOUD.saving && tabMine() &&
      !SAVE_OFF && !CLOUD.banned && !CLOUD.forceNext && !CLOUD.noPut4 && !CLOUD.noPut3 &&
      Number.isSafeInteger(TAB.rv) && navigator.onLine !== false && !document.hidden){
    CLOUD.saving = true;
    try {
      const h = await cloudRpc('save_head', {});
      if (h && h.active_dev === deviceId() && h.rev === TAB.rv && CLOUD.guest &&
          CLOUD.user && CLOUD.user.id === CLOUD.pausedGuest && (guestGet() || {}).id === CLOUD.pausedGuest && tabMine()){
        CLOUD.pausedGuest = null;
        CLOUD.ready = true;
      }
    } catch (e){ /* Keep the device copy and retry on the next save. */ }
    finally { CLOUD.saving = false; }
  }
  if ((CLOUD.lost || CLOUD.on && !CLOUD.ready) && manual){ save(); cloudStatus(CLOUD.lost ? 'lost' : 'unsure'); return; }   // (the sign-in ran out: «Lagre nå» saves on the device, and says why not on the account)
  if (!CLOUD.on || !CLOUD.ready || !CLOUD.user || !S.lastReal || CLOUD.saving || cloudChoosing() || TAB.lost || TAB.held || SAVE_OFF || CLOUD.banned || CLOUD.lost) return;   // (CLOUD.lost: the sign-in ran out, cloudLost; SAVE_OFF: another game is about to be loaded here; CLOUD.banned: the account is closed, ui/10w-fix.js banCheck)
  if (manual) save();
  if (cloudCurrent()){ cloudBehind(false); return; }
  CLOUD.saving = true; if (!closing) cloudStatus('saving');
  const attempt = {};
  try {
    const fp = cloudFp(), mk = cloudMark(), data = await saveCode(attempt);
    if (!data){ cloudStatus('error'); return; }
    const {at, seq, summary} = attempt;
    const iso = new Date(at).toISOString(), keep = {keep:closing && data.length < 60000, now:!!(closing || manual)};
    let r;
    // the server counts the saves (save_put3): the game says which revision it comes from, and the cloud having moved on is refused.
    // A device from before the revisions (or a new one) asks first which revision its game is from. (A database without it: the older puts.)
    if (!CLOUD.noPut3){
      let base = TAB.rv !== undefined ? TAB.rv : (syncGet() || {}).rv; if (base === undefined) base = null;
      if (base == null && !CLOUD.forceNext){
        let head = null;
        try { head = await cloudRpc('save_head', {}); } catch (e){ if (/ 404$/.test(e.message)) CLOUD.noPut3 = true; else throw e; }
        if (!CLOUD.noPut3 && head){
          const sy = syncGet();
          if (sy && Date.parse(sy.rev) === Date.parse(head.saved_at)) base = head.rev;
          else { CLOUD.saving = false; if (!closing) cloudConflict(head); return; }
        }
      }
      if (!CLOUD.noPut3){
        const a = {data, saved_at:iso, game_t:summary.t, base_rev:base, force:!!CLOUD.forceNext, summary, device:deviceId(), device_name:deviceName()};
        if (!CLOUD.noPut4){ try { r = await cloudRpc('save_put4', {...a, handoff:false}, keep); } catch (e){ if (/ 404$/.test(e.message)) CLOUD.noPut4 = true; else throw e; } }
        if (CLOUD.noPut4){ try { r = await cloudRpc('save_put3', a, keep); } catch (e){ if (/ 404$/.test(e.message)) CLOUD.noPut3 = true; else throw e; } }
      }
    }
    if (CLOUD.noPut3){
      const sync = syncGet();
      // (a database without the migration yet: the old put, the newest by the clock)
      if (!CLOUD.oldPut){ try { r = await cloudRpc('save_put2', {data, saved_at:iso, game_t:summary.t, base:sync ? sync.rev : null, force:!!CLOUD.forceNext, summary}, keep); } catch (e){ if (!/ 404$/.test(e.message)) throw e; CLOUD.oldPut = true; } }
      if (CLOUD.oldPut) r = await cloudRpc('save_put', {data, saved_at:iso, game_t:summary.t, force:!!CLOUD.forceNext}, keep);
    }
    if (r && r.ok === true && (CLOUD.noPut3 || (Number.isSafeInteger(r.rev) && r.rev > 0))){
      CLOUD.putAt = Date.now(); CLOUD.putN = (CLOUD.putN || 0) + 1;
      if (SAVEFULL.raw != null){ SAVEFULL.ahead = true; aheadSet(true); }
      if (!TAB.held) passSet(false);
      CLOUD.e401 = 0; cloudBehind(false); CLOUD.lastSave = at; CLOUD.lastSeq = seq;
      CLOUD.receipt = S.seq === seq ? {raw:attempt.raw, rev:r.rev} : null;
      CLOUD.forceNext = false; TAB.rv = r.rev; CLOUD.fp0 = fp; CLOUD.mk0 = mk;
      syncSet(r.saved_at || iso, at, r.rev, seq, mk); cloudStatus('ok');
    }
    else if (r && r.taken && r.cloud && r.cloud.active_dev && r.cloud.active_dev !== deviceId()){ CLOUD.saving = false; cloudPassed(r.cloud); }
    else if (r && r.cloud && !closing) cloudConflict(r.cloud, r.moved);
    else { cloudBehind(true, new Error('save unconfirmed')); cloudStatus('error'); }
    // (the server or the network let it down: a time-out, a 5xx, a 408 or 429, a 401 a fresh token did not mend. The game stays on the
    // device and goes with the next round, the status says so, and it is not a fault of the game for the error log; klynge:471787f3.
    // A 401 that comes back three rounds in a row is the sign-in that has run out, and the save no longer reaches the account: that one
    // is logged, once per streak, so it stays in sight; Jonas 18.11.2026)
  } catch (e){
    const m = e.message || '';
    if (/ 401$/.test(m)){ CLOUD.e401 = (CLOUD.e401 || 0) + 1; if (CLOUD.e401 === 3) errOp(e, 'SAVE_AUTH_FAILED: save_put4 401 tre ganger på rad', 'cloud', 'upload', attempt.local, 'failed', attempt.size); }
    else if (!/ wait$/.test(m)) CLOUD.e401 = 0;
    cloudBehind(true, e);
    // (a closed account's save is refused, steg 180: asked, and logged only when that is not why)
    if (/^save_put4 400$/.test(m) && typeof banCheck === 'function'){ try { await banCheck(true); } catch (e2){} if (!CLOUD.banned) errOp(e, 'SAVE_REFUSED: save_put4 avviste lagringen', 'cloud', 'upload', attempt.local, 'failed', attempt.size); }
    else if (!attempt.reported && !/ (wait|timeout|401|408|429|5\d\d)$/.test(m)) errOp(e, 'SAVE_UPLOAD_FAILED: skylagringen feilet', 'cloud', 'upload', attempt.local, 'failed', attempt.size);
    cloudStatus(navigator.onLine === false ? 'offline' : 'error');
  } finally { CLOUD.saving = false; }
}
// ---------- a save when something has happened (25.12.2026; K1 in docs/planer/database-last.md, V1 A Jonas 06.12.2026) ----------
// Every half minute the whole game went up, some 300 KB of it, also with the boat only under way: 228 000 saves a day, 98 % of what the
// database wrote. Now the half minute asks whether anything has happened that another device must have (cloudMark), and sends then; else
// the game goes up every five minutes. What the player does at once still goes at once (cloudSaveSoon's and cloudSoon's callers: the page
// hidden or closed, a purchase, a landing, casting off, «Lagre nå»), and the device has its own copy every five seconds as before.
// The half minute stands while the account has something to wait for: the last try failed, the device's own storage is full (the account
// is the only copy, and its text promises the half minute), a guest held back, a game to be forced, and the account's card open on the
// phone (#syncNote tells when it is safe to change device).
const CLOUD_CALM_MS = 5 * 60000;
function cloudTick(){
  const age = Date.now() - (CLOUD.putAt || 0);
  if (SAVEFULL.at || CLOUD.forceNext || CLOUD.pausedGuest || CLOUD.behindSince || CLOUD.stat === 'error' || age < 0 || age >= CLOUD_CALM_MS - 1000 ||
      CLOUD.mk0 !== cloudMark() || document.getElementById('syncNote')) return cloudSaveSoon();
  // (out of sight there is no beat, cloudStart, and the save told the page when another device had taken the game: a beat does it now)
  if (document.hidden) return cloudBeat();
}
// what a game has come to in the things another device must have: the money, the landings, the boats, the rights, the gear in the sea and
// the way given on the boat in use, the missions taken, the luck, and how far the first trip has come. Not the catch aboard, the place or
// the clock: they move all the time, and the world plays them on from the last save. The other boats of a company count by what they land.
// o: a saved game (the boat in use has its fields in her row, as save() leaves them), else the game here
function cloudMark(o){
  o = o || S;
  try {
    const F = o.fleet || [], cur = F.find(v => v && v.id === o.cur) || F[0] || {}, own = (v, k) => v === cur && o[k] !== undefined ? o[k] : v[k];
    const B = o.bank || {}, P = own(cur, 'plan'), end = P && P.wps && P.wps[P.wps.length - 1], T = o.turer || {}, h = o.haill, tut = o.tut;
    return hashStr(JSON.stringify([Math.round(o.cash || 0), Math.round((B.skatt || 0) + (B.spare || 0)), o.loan ? 1 : 0, o.loanIN ? 1 : 0, o.landN || 0, o.cur || '', o.order ? 1 : 0,
      F.map(v => [v.id, (own(v, 'boat') || {}).type, own(v, 'boatName') || '', (own(v, 'lic') || {}).id || '', (own(v, 'crew') || []).length]), (o.licFree || []).length,
      (o.sets || []).filter(s => s.vid == null || s.vid === o.cur).map(s => s.id), end ? [Math.round(end.x * 100), Math.round(end.y * 100)] : 0,
      (T.act || []).map(m => m.id), h ? [h.type, h.id || 0] : 0, o.haillInv || 0, tut ? Object.keys(tut.m || {}).length : 0, o.tutDone ? 1 : 0, o.intro ? 1 : 0,
      // (the opening's steps, which the server counts from the saves: saveSum, core/05-vessels.js openSum)
      typeof openSum === 'function' ? openSum(o, typeof TSTEPS !== 'undefined' ? TSTEPS.map(s => s.id) : []) : 0]));
  } catch (e){ return 0; }
}
// a save soon after what matters (a landing, casting off), not only on the minute: what a player does just before switching device
function cloudSoon(ms){ if (!CLOUD.on) return; clearTimeout(CLOUD.soonT); CLOUD.soonT = setTimeout(() => { try { save(); } catch (e){} cloudSaveSoon(); }, ms || 8000); }
// ---------- one device at a time (13.10.2026, supabase/migrations/20261013120000_active.sql) ----------
// Jonas: «Det skal ikke kunne være mulig å spille på to enheter samtidig … Lagringen mellom enhetene må være 100% bulletproof og
// oppdatert til enhver tid». The account has one active device. A device that starts the game takes it (save_claim); while the game is
// on the screen it says so every 15 seconds (save_beat, BEAT_MS), and learns at once when another device has taken it: then it stops playing
// (TAB.held, the tick waits) and shows who has the game, and if it was playing up to the moment it was taken, its very last state goes
// up first (the hand-over, save_put4 handoff), which the device that took it waits for. A page that slept asks before it plays again
// (cloudWake). A device that has the game and finds a newer save from the one it took it from takes that save (if nothing has happened
// here since). Saves from a device that does not have the game are refused by the server.
const cloudSleep = ms => new Promise(res => setTimeout(res, ms));
// what a game has come to, in the things that matter (money, landings, the catch aboard, the boats): has anything happened here since
function cloudFp(){ try { return [Math.round(S.cash || 0), S.landN || 0, Math.round(typeof holdTotal === 'function' ? holdTotal() : 0), (S.fleet || []).length].join('|'); } catch (e){ return ''; } }
async function cloudClaim(wait){
  const cl = await cloudRpc('save_claim', {device:deviceId(), device_name:deviceName()}, {now:true});
  if (cl === NO_CLAIM_RPC){ CLOUD.noBeat = true; return cl; }
  CLOUD.noBeat = false;
  // Only the explicit no-row reply from save_claim means a new account.
  if (cl && cl.ok === false && !cl.why && Number.isFinite(Date.parse(cl.now))) return cl;
  if (!cl || cl.ok !== true || !Number.isSafeInteger(cl.rev) || cl.rev < 0) throw new Error('save_claim unconfirmed');
  if (!wait || !cl.prev_dev || cl.prev_dev === deviceId() || cl.prev_age == null || cl.prev_age > BEAT_MS / 1000 + 20) return cl;
  transferRevision(cl.rev);
  // the device that had the game was heard from just now: it is open, and sends its last state within a few seconds
  const nm = cl.prev_name || cloudL('den andre enheten', 'the other device');
  cloudGateShow('<p class="cg-lead">' + cloudL('Henter spillet fra ' + gEsc(nm) + ' …', 'Fetching the game from ' + gEsc(nm) + ' …') + '</p><p class="cg-small">' +
    cloudL('Vi venter på den siste lagringen derfra.', 'Waiting for the last save from that device.') + '</p>');
  // (as long as the other device may take to hear it has lost the game, one beat, and to send its last state)
  const waitMs = BEAT_MS + 15000, end = Date.now() + waitMs;
  for (let i = 0; i < waitMs / 500 && Date.now() < end; i++){
    await cloudSleep(500);
    if (!tabMine()) break;
    try {
      const h = await cloudRpc('save_head', {}, {now:true});
      if (h && h.rev > cl.rev){ cl.handed = true; break; }
    } catch (e){ if (CLOUD.lost || cloudWhy(e) === 'innlogging') throw e; }
  }
  cloudEv('claim_wait', {handed:!!cl.handed});
  return cl;
}
async function cloudBeat(now){
  if (!CLOUD.on || !CLOUD.ready || !CLOUD.user || CLOUD.guest || CLOUD.noBeat || CLOUD.banned || TAB.lost || TAB.held || CLOUD.beating || navigator.onLine === false || !S || !S.lastReal){ TAB.wait = false; return; }
  CLOUD.beating = true;
  try {
    const h = await cloudRpc('save_beat', {device:deviceId()}, now ? {now:true} : undefined);
    if (!h) return;   // nothing on the account yet: the first save takes it
    if (h.active_dev && h.active_dev !== deviceId()){ TAB.wait = false; return void cloudPassed(h); }
    CLOUD.beatAt = Date.parse(h.now) || Date.now();
    // the device this one took the game from sent its last state after it: the game goes on from there, unless it has moved on here
    if (TAB.rv != null && h.rev > TAB.rv && h.device && h.device !== deviceId() && !cloudChoosing()){
      if (cloudFp() === CLOUD.fp0){ const cs = await cloudRpc('save_get', {}); if (cs && cs.data){ SAVE_OFF = true; await cloudTake(cs); } }
      else cloudConflict(h, true);
    }
  } catch (e){ if (/ 404$/.test(e.message)) CLOUD.noBeat = true; } finally { CLOUD.beating = false; TAB.wait = false; }
}
// a page that has slept: nothing plays until the account has said who has the game (eight seconds at most; offline it plays on)
function cloudWake(){
  if (!CLOUD.on || !CLOUD.user || CLOUD.guest || CLOUD.noBeat || TAB.lost || TAB.held || navigator.onLine === false) return;
  TAB.wait = true; clearTimeout(CLOUD.waitT); CLOUD.waitT = setTimeout(() => { TAB.wait = false; }, 8000);
  if (!CLOUD.beating) cloudBeat(true);
}
// another device has the game: this one stops, hands over its last state if it was playing until then, and says so
// A handoff is safe to discard only after the server has acknowledged this snapshot.
async function sendHandoff(h){
  if (!tabMine() || !CLOUD.ready || CLOUD.noPut4 || TAB.rv == null || h.rev !== TAB.rv || SAVE_OFF) return;
  const attempt = {};
  try {
    const data = await saveCode(attempt), {at, seq, summary} = attempt;
    if (!data || !tabMine()) return;
    const r = await cloudRpc('save_put4', {data, saved_at:new Date(at).toISOString(), game_t:summary.t, base_rev:h.rev, force:false, summary,
      device:deviceId(), device_name:deviceName(), handoff:true}, {now:true});
    if (r && r.ok === true && Number.isSafeInteger(r.rev) && r.rev > h.rev && tabMine()){
      if (S.seq === seq) passSet(true);
      TAB.rv = r.rev; CLOUD.putAt = Date.now(); CLOUD.lastSave = at; CLOUD.lastSeq = seq;
      CLOUD.receipt = S.seq === seq ? {raw:attempt.raw, rev:r.rev} : null;
      syncSet(r.saved_at, at, r.rev, seq); cloudEv('handoff', {});
    }
  } catch (e){ if (!attempt.reported) errOp(e, 'SAVE_HANDOFF_FAILED: overleveringen feilet', 'cloud', 'handoff', attempt.local, 'failed', attempt.size); }
}
async function cloudPassed(h){
  if (TAB.held || TAB.lost) return;
  TAB.held = true;
  // A guest has no account archive or transferable claim. Never replace the device game.
  if (CLOUD.guest){
    CLOUD.ready = false;
    CLOUD.pausedGuest = CLOUD.user.id;
    cloudGateShow('<p>' + cloudL('Gjestespillet kan bare lagres på denne enheten nå.', 'Your guest game can only be saved on this device now.') + '</p>' +
      cloudBtn('cgGuestStay', cloudL('Fortsett på denne enheten', 'Continue on this device'), true));
    document.getElementById('cgGuestStay').onclick = () => { if (tabMine()){ TAB.held = false; lastWall = Date.now(); cloudGateHide(); } };
    return;
  }
  // A sleeping device may already have sent this exact snapshot. A later revision on the
  // phone does not invalidate that receipt. Never promote a legacy or unresolved mark.
  const receipt = CLOUD.receipt;
  const confirmed = receipt && cloudCurrent() && receipt.rev === TAB.rv && Number.isSafeInteger(TAB.rv) &&
    Number.isSafeInteger(h.rev) && h.rev >= TAB.rv && passState() !== '2' && receipt.raw === saveRaw();
  const since = Date.parse(h.active_since || '') || 0, fresh = since && CLOUD.beatAt && since - CLOUD.beatAt < BEAT_MS + 20000;
  const silent = h.active_age != null && h.active_age > BEAT_MS / 1000 + 30;
  const send = !silent && fresh && CLOUD.ready && TAB.rv != null && h.rev === TAB.rv && !SAVE_OFF && !CLOUD.noPut4;
  passSet(true, send || !confirmed);
  cloudEv('passed', {dev:h.active_name || null});
  if (send) await sendHandoff(h);
  else if (!cloudCurrent()) save();
  if (!tabMine()) return;
  if (silent) return cloudPlayHere();
  cloudHeldShow(h);
}
function cloudHeldShow(h, result, changed){
  const dev = gEsc(h.active_name || cloudL('en annen enhet', 'another device'));
  const unsafe = passState() === '2';
  const retry = !changed && unsafe && CLOUD.ready && !CLOUD.noPut4 && TAB.rv != null && h.rev === TAB.rv && !SAVE_OFF;
  cloudGateShow('<p class="cg-lead">' + cloudL('Spillet er åpent på ' + dev, 'The game is open on ' + dev) + '</p><p class="cg-small">' +
    cloudL('Spillet styres fra én enhet om gangen.', 'Only one device can control the game at a time.') + '</p>' +
    (unsafe ? '<p class="cg-small">' + cloudL('Siste overføring er ikke bekreftet. Spillet her kan ha nyere endringer. Velg «Spill her i stedet» for å sammenligne lagringene.',
      'Last transfer not confirmed. This device may have newer changes. Choose “Play here instead” to compare saves.') + '</p>' : '') +
    (result ? '<p class="cg-small" id="cgSendResult" role="status">' + result + '</p>' : '') +
    '<div class="cg-btns">' + (retry ? cloudBtn('cgSendAgain', cloudL('Send på nytt', 'Send again')) : '') +
    cloudBtn('cgPlay', cloudL('Spill her i stedet', 'Play here instead'), true) + '</div>');
  document.getElementById('cgPlay').onclick = cloudPlayHere;
  if (retry) document.getElementById('cgSendAgain').onclick = async () => {
    if (!tabMine() || CLOUD.transferring || CLOUD.resending) return;
    CLOUD.resending = true;
    let changed = false;
    cloudGateShow('<p>' + cloudL('Sjekker lagringen …', 'Checking the save …') + '</p>');
    try {
      const head = await cloudRpc('save_head', {}, {now:true});
      // A receiver waiting at the gate has no heartbeat. Pin this retry to the original claim.
      if (head && h.active_dev && h.active_since && head.active_dev === h.active_dev &&
          head.active_dev !== deviceId() && head.active_since === h.active_since && head.rev === h.rev){
        await sendHandoff(head);
      } else if (head) changed = true;
    } catch (e){ /* No acknowledgement. Keep the original target and the local game. */ }
    finally {
      CLOUD.resending = false;
      const note = passState() === '1'
        ? cloudL('Overføringen er bekreftet. Trykk «Prøv igjen» på den andre enheten.', 'Transfer confirmed. Tap “Try again” on the other device.')
        : changed ? cloudL('Enheten eller lagringen har endret seg. Sendingen ble stoppet. Sammenlign lagringene før du fortsetter.',
          'The device or save changed. Sending stopped. Compare saves before continuing.')
        : cloudL('Sendingen ble ikke bekreftet. Sjekk nettet og prøv igjen.', 'Delivery was not confirmed. Check your connection and try again.');
      if (tabMine()) cloudHeldShow(h, note, changed);
    }
  };
}
// «Spill her i stedet»: this device takes the game back, with the newest save if it has moved on elsewhere
// A second claim may already name this device. Remember the revision we waited on across retries and reloads.
function transferRevision(rev){
  const key = 'dsb_transfer_' + (CLOUD.user && CLOUD.user.id || '');
  if (rev !== undefined){
    CLOUD.waitRev = rev;
    transferMark(key, rev == null ? '' : String(rev));
  }
  // Old accounts may start at revision zero. Only a missing mark means no pending handover.
  if (CLOUD.waitRev === undefined){
    const mark = transferMark(key);
    CLOUD.waitRev = mark == null ? null : Number(mark);
  }
  return CLOUD.waitRev;
}
function transferChoice(title, detail, allow, compare){
  cloudGateShow('<p class="cg-lead">' + title + '</p><p class="cg-small">' + detail + '</p><div class="cg-btns">' +
    cloudBtn('cgTransferRetry', cloudL('Prøv igjen', 'Try again'), true) +
    (allow ? cloudBtn('cgVerified', compare ? cloudL('Sammenlign lagringene', 'Compare saves') : cloudL('Bruk siste bekreftede lagring', 'Use last confirmed save')) : '') + '</div>');
  return new Promise(resolve => {
    document.getElementById('cgTransferRetry').onclick = () => resolve(false);
    if (allow) document.getElementById('cgVerified').onclick = () => resolve(true);
  });
}
async function transferHead(rev){
  const h = await cloudRpc('save_head', {}, {now:true});
  if (!h || h.active_dev !== deviceId() || h.rev !== rev || !tabMine()) throw new Error('save_head changed');
}
// Verify the actual payload. save_get does not say who controls the game. Never drop the gate on a failed transfer.
// A sequence number, wall clock or balance cannot establish ancestry across devices.
function transferSummary(o, at){
  const sum = saveSum(o);
  const minutes = Math.max(0, sum.t), pad = n => String(n).padStart(2, '0');
  const time = new Date(at);
  const stamp = Number.isFinite(time.getTime()) ? time.toLocaleString(cloudL('nb-NO','en-GB'), {dateStyle:'short',timeStyle:'short'}) : cloudL('ukjent tid','unknown time');
  return cloudL('Lagret ', 'Saved ') + gEsc(stamp) + '<br>' + sumText(sum, pad(Math.floor(minutes / 60) % 24) + ':' + pad(minutes % 60)) +
    (sum.boat ? '' : ' · ' + gEsc(sum.type || cloudL('Uten navn', 'Unnamed boat')));
}
function transferPick(local, account, cs){
  const button = (id, label, text) => '<button type="button" class="cg-btn pick" id="' + id + '"><b>' + label + '</b><br>' + text + '</button>';
  cloudGateShow('<div class="handoff"><p class="cg-lead">' + cloudL('Hvilket spill vil du fortsette med?', 'Which save do you want to use?') + '</p>' +
    '<p class="cg-small">' + cloudL('Overføringen er ikke bekreftet. Velg spillet der du kjenner igjen den siste turen din. Klokkeslett og saldo alene kan være misvisende.',
      'Transfer not confirmed. Choose the game where you recognize your last trip. Time and balance alone can be misleading.') + '</p>' +
    button('cgHere', cloudL('Denne enheten', 'This device'), transferSummary(local, local.lastReal)) +
    button('cgCloud', cloudL('Kontoen', 'Account'), transferSummary(account, cs.saved_at)) +
    '<p class="cg-fine">' + cloudL('Vi sikrer den andre lagringen før vi bytter.', 'We back up the other game before switching.') + '</p></div>');
  return new Promise(resolve => {
    document.getElementById('cgHere').onclick = () => resolve(true);
    document.getElementById('cgCloud').onclick = () => resolve(false);
  });
}
// A download request is not a receipt. Require the exact save back from a file before accepting it as the backup.
async function transferBackup(raw, damaged = false, signedOut = false){
  for (;;){
    const copy = damaged || signedOut ? {archived:false} : await cloudSide(raw, 'conflict');
    if (copy.archived || !tabMine()) return copy;
    // Preserve the exact JS string, even malformed text. This is not an importable game code.
    const code = damaged ? JSON.stringify({raw}) : await rawCode(raw);
    const details = signedOut ? '<p class="cg-lead">' + syncWhyText('innlogging') + '</p><p class="cg-small">' +
      cloudL('Enheten er full. Last ned spillet og velg filen igjen for å sikre endringene før du logger inn. Filen kan leses inn under Innstillinger.',
        'Your device is full. Download your game and select the file again to protect your changes before signing in. You can import the file in Settings.')
      : damaged ? '<p class="cg-lead" id="cgDamaged">' + cloudL('Kan ikke lese spillet på enheten', 'Cannot read the game on this device') +
      '</p><p class="cg-small">' + cloudL('Ta vare på den skadde lagringen som en privat fil før du åpner kontolagringen. Velg filen igjen for å kontrollere den. Den kan kanskje repareres av support.',
        'Keep the damaged save in a private file before opening the account game. Select the file again to verify it. Support may be able to repair it.')
      : '<p class="cg-lead">' + cloudL('Kopien er ikke sikret ennå', 'Backup not confirmed') + '</p><p class="cg-small">' +
      (copy.limit ? cloudL('Du har nådd grensen for kopier på kontoen. ', 'You reached the account backup limit. ') : '') +
      cloudL('Prøv igjen senere, eller lagre den andre lagringen som en privat fil. Velg filen igjen for å bekrefte den. Du kan lese inn koden under Innstillinger.',
        'Retry later or save the other game as a private file. Select it again to verify it. You can import the code in Settings.');
    cloudGateShow(details + '</p><div class="cg-btns">' + (damaged || signedOut ? '' : cloudBtn('cgTransferRetry', cloudL('Prøv igjen','Try again'), true)) +
      cloudBtn('cgExport', cloudL('Last ned kopi','Download backup')) + cloudBtn('cgVerify', cloudL('Kontroller fil','Verify file')) +
      '</div><p class="cg-small" id="cgFileError" role="alert"></p>');
    const verified = await new Promise(resolve => {
      const file = document.createElement('input'); file.type = 'file';
      if (!damaged && !signedOut) document.getElementById('cgTransferRetry').onclick = () => resolve(false);
      document.getElementById('cgExport').onclick = () => {
        const a = document.createElement('a'), url = URL.createObjectURL(new Blob([code], {type:'text/plain'}));
        a.href = url; a.download = damaged ? 'recovery-' + Date.now() + '.json' : 'backup-' + Date.now() + '.txt'; a.click(); setTimeout(() => URL.revokeObjectURL(url), 60000);
      };
      document.getElementById('cgVerify').onclick = () => file.click();
      file.onchange = async () => {
        const f = file.files[0], err = document.getElementById('cgFileError');
        try { if (f && f.size === new Blob([code]).size && await f.text() === code) return resolve(true); } catch (e){}
        file.value = '';
        if (err) err.textContent = cloudL('Filen stemmer ikke. Velg kopien du nettopp lagret.', 'File mismatch. Select the backup you just saved.');
      };
    });
    if (verified) return {file:true};
    if (!tabMine()) return copy;
    cloudGateShow('<p>' + cloudL('Sikrer kopi …','Backing up …') + '</p>');
  }
}
async function transferResolve(cs, decoded, raw){
  let local;
  try { local = JSON.parse(raw); } catch (e){ /* Preserve the original bytes below. */ }
  if (!local || local.v !== 2 || !(local.boat || Array.isArray(local.fleet) && local.fleet.length) ||
      (local.fleet != null && (!Array.isArray(local.fleet) || local.fleet.some(v => !v)))){
    await transferHead(cs.rev);
    const copy = await transferBackup(raw, true);
    if (!copy.file || !tabMine()) throw new Error('recovery unconfirmed');
    cloudGateShow('<p class="cg-lead">' + cloudL('Filen stemmer med den skadde lagringen', 'File matches the damaged save') +
      '</p><p class="cg-small">' + cloudL('Behold filen. Du kan nå erstatte spillet på enheten med kontolagringen.',
        'Keep the file. You can now replace the local game with the account save.') +
      '<br>' + transferSummary(decoded.o, cs.saved_at) + '</p><div class="cg-btns">' +
      cloudBtn('cgUseAccount', cloudL('Bruk kontolagringen','Use account save'), true) + '</div>');
    await new Promise(resolve => { document.getElementById('cgUseAccount').onclick = resolve; });
    await transferHead(cs.rev);
    if (saveRaw() !== raw) throw new Error('transfer changed');
    transferRevision(null);
    return cloudTake(cs, copy, decoded);
  }
  const here = await transferPick(local, decoded.o, cs);
  cloudGateShow('<p>' + cloudL('Sikrer kopi …','Backing up …') + '</p>');
  await transferHead(cs.rev);
  const copy = await transferBackup(here ? decoded.raw : raw);
  await transferHead(cs.rev);
  if (saveRaw() !== raw || !(copy.archived || copy.file)) throw new Error('transfer changed');
  if (here){
    const data = await rawCode(raw), summary = saveSum(local);
    if (!tabMine() || saveRaw() !== raw) throw new Error('transfer changed');
    // The server checks both active device and base revision atomically. Never force this choice.
    const r = await cloudRpc('save_put4', {data, saved_at:new Date(local.lastReal || Date.now()).toISOString(), game_t:summary.t, summary,
      base_rev:cs.rev, force:false, handoff:false, device:deviceId(), device_name:deviceName()}, {now:true});
    if (!r || r.ok !== true || !Number.isSafeInteger(r.rev) || r.rev <= cs.rev) throw new Error('transfer write unconfirmed');
    cs = {data, saved_at:r.saved_at, rev:r.rev, device:deviceId()};
    decoded = {raw, o:local};
  }
  transferRevision(null);
  return cloudTake(cs, copy, decoded);
}
async function cloudReceive(live, now){
  const startup = CLOUD.starting;
  let strict = live || transferRevision() != null || !!passState(), own = false;
  for (;;){
    if (!tabMine()) return new Promise(() => {});
    const rv0 = TAB.rv;
    let claiming = true;
    if (strict) cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>');
    try {
      if (CLOUD.lost) throw new Error('sign-in lost');
      if (strict) CLOUD.noBeat = false;
      const cl = await cloudClaim(true);
      claiming = false;
      const waiting = transferRevision();
      strict = strict || waiting != null;
      if (!strict){
        // (the game read beside the map, cloudWarm: the same one, when the account has not been written to since)
        const early = CWARM.row; CWARM.row = null;
        let row = early && cl.ok === true ? await early.catch(() => null) : null;
        if (!row || row.rev !== cl.rev) row = await cloudRpc('save_get', {}, {now});
        if (cl === NO_CLAIM_RPC || (cl.ok === false && row == null)) return row;
        if (cl.ok === true && row && row.data && Number.isSafeInteger(row.rev) && row.rev >= cl.rev) return row;
        strict = true;
        throw new Error('save_get inconsistent with claim');
      }
      if (!cl || cl.ok !== true || !Number.isSafeInteger(cl.rev) || cl.rev < 0) throw new Error('save_claim unconfirmed');
      const cs = await cloudRpc('save_get', {}, {now:true});
      if (!cs || !cs.data || !Number.isSafeInteger(cs.rev) || cs.rev < cl.rev || (waiting != null && cs.rev < waiting) ||
          (live && cs.rev < TAB.rv) || !Number.isFinite(Date.parse(cs.saved_at))) throw new Error('save_get invalid');
      const decoded = await codeRead(cs.data);
      await transferHead(cs.rev);
      const missing = cs.rev === waiting;
      // (own: the account has exactly what this page sent during the take, and the game here goes on from it: nothing to choose between)
      const protect = !(own && !missing && cs.rev === TAB.rv) && passState() === '2' || (missing && !live && saveRaw() != null && !CLOUD.forceNext);
      const local = protect ? saveRaw() : null;
      const compare = local != null && local !== decoded.raw;
      if (missing){
        const use = await transferChoice(cloudL('Siste overføring er ikke bekreftet', 'Last transfer not confirmed'),
          compare ? cloudL('Den andre enheten kan ha nyere fremdrift. Prøv igjen eller sammenlign kopiene før du velger.',
            'The other device may have newer progress. Retry or compare the saves before choosing.') :
          cloudL('Den andre enheten kan ha nyere fremdrift. Prøv igjen, eller fortsett fra siste bekreftede lagring på kontoen. Nyere endringer følger da ikke med.',
            'The other device may have newer progress. Try again or use the last confirmed account save. More recent changes will not be included.') +
          '<br>' + gEsc(sumText(saveSum(decoded.o), null, true)), true, compare);
        if (!use) continue;
        cloudGateShow('<p>' + cloudL('Sjekker lagringen …', 'Checking the save …') + '</p>');
        await transferHead(cs.rev);
      }
      if (compare) return await transferResolve(cs, decoded, local);
      if (!tabMine()) return new Promise(() => {});
      transferRevision(null);
      if ((live && (cs.rev !== TAB.rv || missing)) || (protect && !live)){
        SAVE_OFF = true;
        return cloudTake(cs, null, decoded);
      }
      return cs;
    } catch (e){
      if (!tabMine()) return new Promise(() => {});
      if (CLOUD.lost || cloudWhy(e) === 'innlogging'){
        if (startup || !CLOUD.ak || CLOUD.guest || !CLOUD.user) throw e;
        // cloudPlayHere already froze writes. Also freeze a background recheck before leaving.
        SAVE_OFF = true;
        if (SAVEFULL.raw != null && (!cloudCurrent() || passState() === '2')){
          const copy = await transferBackup(SAVEFULL.raw, false, true);
          if (!copy.file || !tabMine()) return new Promise(() => {});
        }
        return cloudRenewGate();
      }
      // ban_block can refuse the UPDATE in save_claim. A 400 alone proves nothing.
      if (claiming && e && e.message === 'save_claim 400' && typeof banCheck === 'function'){
        if (startup){
          await banCheck(true, true);
          if (!tabMine()) return new Promise(() => {});
          if (CLOUD.lost) throw e;
          if (CLOUD.banned) return null;
        } else {
          // (19.12.2026, the check of d61919edb: closed while held or on the background recheck, the account looped on «Sjekk
          // nettet»). As the start leaves a closed account (cloudStart): the card with feedback, no claim and no cloud save
          // (cloudSaveSoon and cloudBeat stop on CLOUD.banned), and this page's game goes on. In place, not by a reload: on a full
          // device the newest progress is only in memory (SAVEFULL.raw), and a reload read the older save from storage (Codex
          // 19.12.2026: 9 800 kr in memory, 3 100 kr after the reload)
          try { await banCheck(true, true); } catch (e2){}
          if (!tabMine()) return new Promise(() => {});
          if (CLOUD.banned){ CLOUD.ready = false; cloudStatus('banned'); if (typeof banShow === 'function') banShow(); return null; }
        }
      }
      // (19.12.2026, Driftens kontroll av d61919edb, funn 1: the account asked again mid-session, cloudRecheck, is no switch: a failed
      // claim there goes back to it, which keeps the strip and the game, as before the PR. The start and «Spill her i stedet» keep the gate)
      if (!strict && (!claiming || !startup)) throw e;
      // (funn 2: the other device's late handoff landing while the warning shows is an expected race, not a fault: no SAVE_FETCH_FAILED
      // for the error list, and the card says what happened)
      const race = !!e && (e.message === 'save_head changed' || e.message === 'transfer changed');
      // (klynge:ec3115b7, 01.01.2027: this page's own save was on its way as it woke, and the claim let it through after the account's game
      // was read: that answer is one revision behind our own, no fault and no other device. Once the save is answered, ask again)
      if (live && (race || e && e.message === 'save_get invalid')){
        while (CLOUD.saving && tabMine()) await cloudSleep(100);
        if (!tabMine()) return new Promise(() => {});
        if (TAB.rv !== rv0){ own = true; continue; }
      }
      // Transport outages keep the gate shut. Report malformed replies and unexpected failures.
      if (!race && !['nett', 'tid', 'server'].includes(cloudWhy(e))) errOp(e, 'SAVE_FETCH_FAILED: spillet kunne ikke hentes fra kontoen', 'cloud', 'fetch', 'skipped', 'failed');
      await transferChoice(cloudL('Fikk ikke hentet spillet', 'Could not get your game'),
        race ? cloudL('Den andre enheten lagret nettopp. Spillet er satt på pause. Prøv igjen for å hente det nyeste.',
          'The other device just saved. The game is paused. Try again to fetch the latest.') :
        cloudL('Byttet er ikke bekreftet. Spillet er satt på pause. Sjekk nettet og prøv igjen.',
          'The switch is not confirmed. The game is paused. Check your connection and try again.'), false);
    }
  }
}
async function cloudPlayHere(){
  if (!TAB.held || CLOUD.transferring || CLOUD.resending || !tabMine()) return;
  CLOUD.transferring = true;
  cloudEv('play_here', {});
  try {
    const off = SAVE_OFF; SAVE_OFF = true;
    await cloudReceive(true, true);
    SAVE_OFF = off || !!TAB.lost;
    if (!tabMine()) return;
    TAB.held = false; passSet(false); CLOUD.beatAt = Date.now(); CLOUD.fp0 = cloudFp(); lastWall = Date.now(); cloudGateHide();
  } finally { CLOUD.transferring = false; }
}

// back in the foreground (or online again): has another device saved meanwhile? Asked of the cloud without the game, before anything is saved
async function cloudCheckHead(){
  if (!CLOUD.on || !CLOUD.ready || !CLOUD.user || CLOUD.noPut3 || CLOUD.saving || cloudChoosing() || navigator.onLine === false || Date.now() - (CLOUD.headT || 0) < 15000) return;
  CLOUD.headT = Date.now();
  try {
    if (!tabMine()) return;
    const h = await cloudRpc('save_head', {}), sy = syncGet(), rv = TAB.rv !== undefined ? TAB.rv : sy && sy.rv;
    if (h && sy && rv != null && h.rev > rv && h.device && h.device !== deviceId()) cloudConflict(h, true);
  } catch (e){ if (/ 404$/.test(e.message)) CLOUD.noPut3 = true; }
}
async function cloudConflict(cl, moved){
  // (steg 176: the server put the account's last whole save back, ui/10w-fix.js: that one is loaded, with no choice)
  if (cloudChoosing()) return; CLOUD.choosing = true;   // (from the first moment: «Logg ut» and the saves wait for it)
  let back = false; try { back = typeof fixBackNow === 'function' && await fixBackNow(); } catch (e){ errOp(e, 'RESTORE_CHECK_FAILED: gjenopprettingen kunne ikke sjekkes', 'restore', 'check', 'skipped', 'failed'); }
  CLOUD.choosing = false; if (back) return;
  // this device was never in step with the account (cookies cleared, a guest who signed in, a page with older code): the account's game
  // is the player's, so it is loaded without asking, and the game here is kept on the server (steg 197, Magnus 06.12.2026: «en nylig
  // innlogget enhet med en eksisterende save laste inn fra serveren foran å bruke en ev. gjestesave eller tom save»)
  if (!syncGet() && !CLOUD.forceNext && !(cl.device && cl.device === deviceId())){   // (not this device's own first save, whose answer never came)
    CLOUD.choosing = true; save(); const raw = saveRaw(); SAVE_OFF = true;
    cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>');
    try {
      const copy = await cloudSide(raw, 'local');
      const cs = await cloudRpc('save_get', {}, {now:true});
      if (cs && cs.data){ cloudEvAny('sync_pick', {pick:'cloud', how:'never'}); return cloudTake(cs, copy); }
      throw new Error('save_get empty');
    } catch (e){ SAVE_OFF = false; CLOUD.choosing = false; cloudGateHide(); cloudUnsureNow(e, 'conflict'); }
    return;
  }
  CLOUD.choosing = true;
  const other = moved != null ? !!moved : !!(cl.device && cl.device !== deviceId());
  cloudEv('save_conflict', {moved:other, dev:cl.device_name || null});
  let sum = cl.summary, cs = null;
  try { if (!sum){ cs = await cloudRpc('save_get', {}); sum = cs && cs.data ? saveSum((await codeRead(cs.data)).o) : null; } } catch (e){ errOp(e, 'SAVE_SUMMARY_FAILED: sammendraget kunne ikke leses', 'cloud', 'summary', 'skipped', 'failed'); }
  CLOUD.choosing = false;
  const take = async copy => {
    cs = cs || await cloudRpc('save_get', {});
    if (cs && cs.data){ save(); await cloudTake(cs, copy); }
    else if (copy) throw new Error('save_get empty');
  };
  if (!other){
    // An older page of this device (tilbakemelding #1976): a page left open since the morning wakes before it is told another page has
    // the game (tabMine: a write to localStorage reaches another page a moment late), and the account has what that other page sent.
    // S.lastReal says nothing then, it is now on any page that lives, and the morning was forced over the day without a word. The count
    // of the saves does: the account's game with a higher one than here did not come from this page. It goes on, and the one here is
    // kept on the server for 30 days. An answer that never came (below) has a count this page has already passed
    CLOUD.choosing = true;
    try {
      cs = cs || await cloudRpc('save_get', {}, {now:true});
      if (cs && cs.data && await codeRead(cs.data).then(d => d.o.seq || 0, () => 0) > (S.seq || 0)){
        save(); const raw = saveRaw(); SAVE_OFF = true;
        cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>');
        cloudEv('sync_pick', {pick:'cloud', how:'behind'});
        return await cloudTake(cs, CLOUD.guest ? undefined : await cloudSide(raw, 'conflict'));   // (a guest has no copies on the account: KEY_PREV)
      }
    } catch (e){ SAVE_OFF = !!TAB.lost; CLOUD.choosing = false; cloudGateHide(); cloudUnsureNow(e, 'conflict'); return; }
    CLOUD.choosing = false;
    // (a second tab, or a page with older code: no other device to ask about) the last save goes on, and the other is kept
    // (the account's save is this device's own, one whose answer never came back: its saved_at and the game's time here are one clock,
    // the device's. The server's time of it against the device's clock made a device whose clock is behind take its own older game
    // back; 27.11.2026, tests/hoppskytest.py)
    const mine = !!(cl.device && cl.device === deviceId() && cl.saved_at);
    const pick = Date.parse(mine ? cl.saved_at : cl.updated_at || cl.saved_at) > (S.lastReal || 0) ? 'cloud' : 'here'; cloudKeptNote(pick);
    cloudEv('sync_pick', {pick, how:'auto'});
    if (pick === 'cloud') await take(); else { CLOUD.forceNext = true; CLOUD.lastSave = 0; setTimeout(cloudSaveSoon, 50); }
    return;
  }
  // another device has played and saved while this one played too (offline, or before the beat): the game stops here and the player
  // picks, guided (cloudPick); the one not picked is kept on the server for 30 days
  TAB.held = true; save();
  const raw = saveRaw();
  const k = await cloudPick(saveSum(S), sum, {dev:cl.device_name, when:cl.updated_at || cl.saved_at, hereAt:S.lastReal, how:'asked'});
  try {
    if (k === 'cloud'){
      cloudGateShow('<p>' + cloudL('Henter spillet ditt …', 'Fetching your game …') + '</p>'); SAVE_OFF = true;
      const copy = await cloudSide(raw, 'conflict'); await take(copy);
      SAVE_OFF = false; cloudGateHide(); TAB.held = false; return;
    }
    await cloudKeepCloud();
  } catch (e){ SAVE_OFF = false; cloudGateHide(); TAB.held = false; cloudUnsureNow(e, 'conflict'); return; }
  cloudGateHide(); TAB.held = false; lastWall = Date.now(); CLOUD.forceNext = true; CLOUD.lastSave = 0; setTimeout(cloudSaveSoon, 50);
}
// «Logg ut» (steg 197): the game goes to the account first, and only then is the device cleared, since the account is where the game
// lives (Magnus 06.12.2026: «Logg ut rydder enhet … Spilldata kan trygt ryddes siden det er serveren som skal være autoriteten»).
// Not saved: the player is asked, loudly, before anything goes. Before 06.12.2026 the game and the device's record stayed, the page
// started again as a guest, and signing in again from there played the old game over the account (issue #379)
async function cloudLogout(anyway){
  if (CLOUD.outBusy) return;
  if (cloudChoosing()) return toast(cloudL('Velg spill først, så kan du logge ut.', 'Pick a game first, then you can sign out.'));
  if (!anyway){
    if (!CLOUD.ready || CLOUD.lost) return cloudOutAsk();
    CLOUD.outBusy = true; let t0 = 0;
    try {
      for (let i = 0; CLOUD.saving && i < 50; i++) await new Promise(r => setTimeout(r, 100));
      t0 = Date.now(); await cloudSaveSoon(false, true);
    } catch (e){ errOp(e, 'SAVE_LOGOUT_FAILED: lagring før utlogging feilet', 'cloud', 'logout', 'unknown', 'failed'); } finally { CLOUD.outBusy = false; }
    if (cloudChoosing()) return;   // (the account had moved on: the choice first, and the player signs out after it)
    if (!(CLOUD.lastSave >= t0)) return cloudOutAsk();
  }
  CLOUD.out = true; SAVE_OFF = true; cloudGateHide();
  cloudEvAny('logout', {saved:!anyway});
  try { await cloudFlush(true); } catch (e){}
  cloudWipe();
  try { await CLOUD.ak.signOut({returnTo:location.origin + location.pathname}); } catch (e){ console.error(e); location.reload(); }
}
// what goes from the device at «Logg ut»: the games, the device's record of the account, the guest. Kept: the device's id, the consent
// and the statistics queue, the errors waiting, the settings, the terms seen, and that this device has signed in (the next start is the
// sign-in, not a new guest game)
function cloudWipe(){
  const gone = [KEY, KEY_V1, KEY_PREV, KEY_OWN, 'dsb_bootg', GUEST_KEY, GUEST_CODE, REG_GIFT, NAMES_KEY], pre = ['dsb_sync_', 'dsb_transfer_', 'dsb_passed_', 'dsb_lost_', 'dsb_ahead_'];
  try {
    for (const k of Object.keys(localStorage)) if (gone.includes(k) || pre.some(p => k.startsWith(p))) localStorage.removeItem(k);
    localStorage.setItem(CLOUD_SIGNED, '1');
  } catch (e){ errOp(e, 'SAVE_CLEAR_FAILED: lagringen kunne ikke fjernes ved utlogging', 'cloud', 'clear', 'failed', 'skipped'); }
  try { for (const k of Object.keys(sessionStorage)) if (k.startsWith('dsb_transfer_') || k.startsWith('dsb_passed_')) sessionStorage.removeItem(k); } catch (e){}
  for (const k of ['dsb_pulled', 'dsb_force', 'dsb_note', 'dsb_warn', 'dsb_info']) try { sessionStorage.removeItem(k); } catch (e){}
}
// the last of the game did not reach the account: said plainly, and the player picks
function cloudOutAsk(){
  const lost = CLOUD.lost, why = lost ? syncWhyText('innlogging') : CLOUD.unsure ? syncWhyText(CLOUD.unsure.why) : cloudL('Lagringen på kontoen gikk ikke gjennom.', 'Saving to the account did not go through.');
  cloudEvAny('sync_fail', {why:lost ? 'innlogging' : CLOUD.unsure ? CLOUD.unsure.why : 'lagring', at:'logout'});
  cloudGateShow('<p class="cg-lead">' + cloudL('Det siste du spilte, er ikke lagret på kontoen', 'What you played last is not saved to your account') + '</p><p class="cg-small">' + why + ' ' +
    cloudL('Logger du ut nå, forsvinner det fra denne enheten, og kontoen har bare det som ble lagret før. Prøv igjen først. Går det ikke, send oss en tilbakemelding.',
      'If you sign out now, it goes from this device, and the account keeps only what was saved before. Try again first. If it does not work, send us feedback.') + '</p>' +
    '<div class="cg-btns">' + cloudBtn('cgRetry', lost ? cloudL('Logg inn igjen', 'Sign in again') : cloudL('Prøv igjen', 'Try again'), true) + cloudBtn('cgCancel', cloudL('Avbryt', 'Cancel')) + cloudBtn('cgOutAnyway', cloudL('Logg ut likevel', 'Sign out anyway')) + '</div>');
  document.getElementById('cgRetry').onclick = async () => { cloudGateHide(); if (lost) return cloudRelog(); if (CLOUD.unsure) await cloudRecheck(); cloudLogout(false); };
  document.getElementById('cgCancel').onclick = () => cloudGateHide();
  document.getElementById('cgOutAnyway').onclick = () => cloudLogout(true);
}
// «Tidligere lagringer» in Settings: the cloud's last ten, the versions kept for 30 days (steg 197: the one not chosen, a device's game
// the account replaced) and the one this device had before; each can be taken back. A server without save_list2: the history as before
async function cloudHist(){
  let list = [];
  try { list = (await cloudRpc('save_list2', {}) || []).map(h => ({...h, id:h.src + ':' + h.id})); }
  catch (e){ if (!/ 404$/.test(e.message)) errOp(e, 'RESTORE_LIST_FAILED: listen over lagringer kunne ikke hentes', 'restore', 'list', 'skipped', 'failed');
    try { list = (await cloudRpc('save_hist_list', {}) || []).map(h => ({...h, id:'hist:' + h.id, kind:'auto'})); } catch (e2){ if (!/ 404$/.test(e2.message)) errOp(e2, 'RESTORE_HISTORY_FAILED: historikken kunne ikke hentes', 'restore', 'history', 'skipped', 'failed'); } }
  let prev = null; try { const r = localStorage.getItem(KEY_PREV); if (r){ const o = JSON.parse(r); prev = {at:o.lastReal || 0, summary:saveSum(o)}; } } catch (e){}
  CLOUD.hist = {list, prev}; if (PHONE.isOpen()) PHONE.render();
}
async function cloudRestore(id){
  // (steg 260 FS3: in the trace, started when the player has said yes and the game is written, done just before the page loads it;
  // failed also when the earlier game could not be had)
  let raw = null; const T = window.DSB_ERRTRAP, sp = k => { if (T) T.spor('gjenoppretting-' + k); };
  if (id === 'local'){
    try { raw = localStorage.getItem(KEY_PREV); }
    catch (e){ sp('feilet'); errOp(e, 'RESTORE_LOCAL_FAILED: forrige spill kunne ikke leses', 'restore', 'read', 'failed', 'skipped'); return; }
  }
  else {
    const [src, n] = String(id).includes(':') ? String(id).split(':') : ['hist', id];
    try {
      const h = src === 'side' ? await cloudRpc('save_side_get', {sid:+n}) : await cloudRpc('save_hist_get', {hid:+n});
      if (h && h.data) raw = (await codeRead(h.data)).raw;
    } catch (e){ sp('feilet'); errOp(e, 'RESTORE_FETCH_FAILED: tidligere lagring kunne ikke hentes', 'restore', 'fetch', 'skipped', 'failed'); return; }
  }
  if (!raw){ sp('feilet'); return toast(cloudL('Fant ikke lagringen.', 'Could not find the save.')); }
  // (steg 345: a game this version cannot open, on a coast that is not in it, does not take the place of the one here: the start would stop on it)
  let fr = ''; try { fr = saveFremmed(JSON.parse(raw)); } catch (e){}
  if (fr){ sp('feilet'); return toast(cloudL('Dette spillet kan ikke åpnes i denne utgaven. Det er trygt der det ligger.', 'That game cannot be opened in this version. It is safe where it is.'), 8000); }
  if (!confirm(cloudL('Hente dette spillet? Spillet du har nå, blir tatt vare på og kan hentes igjen.', 'Take this game back? The game you have now is kept and can be had again.'))) return;
  sp('start'); save(); const cur = saveRaw(); SAVE_OFF = true;
  try { localStorage.setItem(KEY_PREV, cur); } catch (e){}
  // (no room for it, steg 227: the game here stays and goes on being saved, and the player is told; before, the write threw with SAVE_OFF set)
  try { localStorage.setItem(KEY, raw); } catch (e){ try { localStorage.removeItem(KEY_PREV); localStorage.setItem(KEY, raw); } catch (e2){
    sp('feilet'); errOp(e2, 'RESTORE_WRITE_FAILED: tidligere lagring fikk ikke plass', 'restore', 'write', 'failed', id === 'local' ? 'skipped' : 'ok', raw.length);
    SAVE_OFF = false; save();
    return toast(cloudL('Enheten har ikke plass til dette spillet. Spillet du har nå, står som det var, men det forrige spillet som lå på denne enheten, er slettet i forsøket.', 'This device has no room for that game. The game you have now is as it was, but the earlier game kept on this device was deleted in the attempt.'), 10000); } }
  SAVEFULL.raw = null; aheadSet(false); tabMark(); sp('ferdig');
  sessionStorage.setItem('dsb_force', '1'); location.reload();
}

// ---------- what is measured: the game's own functions, wrapped once they are all defined ----------
function cloudHooks(){
  if (!CLOUD.on) return;
  const wrap = (name, after) => { const f = window[name]; if (typeof f !== 'function') return; window[name] = function(){ const r = f.apply(this, arguments); try { after.call(this, r, arguments); } catch (e){} return r; }; };
  wrap('depart', () => { CLOUD.trip = S.t; cloudEv('depart', {port:(S.boat || {}).port || null}); });
  // a guest after the third landing: casting off waits for registering (the letter, at most every half minute; offline nothing waits)
  { const f = window.depart; if (typeof f === 'function') window.depart = function(){
    if (guestDue() && navigator.onLine !== false){ const m = document.getElementById('modal'); if ((!m || m.hidden) && Date.now() - (CLOUD.regT || 0) > 30000){ CLOUD.regT = Date.now(); guestAsk('cast'); } return false; }
    return f.apply(this, arguments); }; }
  wrap('tutFinish', () => { guestNudge(1); cloudSoon(5000); });
  wrap('sell', () => cloudSoon(8000));
  wrap('depart', () => cloudSoon(20000));
  wrap('sell', () => { const s = S.lastSale; if (!s || s.t !== S.t || !isGuest()) return; const n = S.landN || 0; if (n >= GUEST_LANDS) guestNudge(3); else if (n === GUEST_LANDS - 1) guestNudge(2); });
  wrap('sell', () => { const s = S.lastSale; if (!s || s.t !== S.t) return; const kg = (s.lines || []).reduce((a, r) => a + (r.kg || 0), 0);
    cloudEv('sale', {kr:Math.round(s.total || 0), kg:Math.round(kg), port:s.port, field:s.field || null, tripMin:CLOUD.trip != null ? Math.round(S.t - CLOUD.trip) : null, acc:s.acc});
    if ((s.confKg || 0) > 0.5 || (s.crabDead || 0) > 0.05) CLOUD.neg = {t:Date.now(), k:'sale', x:(S.boat.pos || {}).x, y:(S.boat.pos || {}).y}; CLOUD.trip = null; });
  wrap('runAground', (r, a) => { const p = a[0] || S.boat.pos || {}, inc = (S.incidents || [])[(S.incidents || []).length - 1] || {}; cloudEv('aground', {x:+(p.x || 0).toFixed(3), y:+(p.y || 0).toFixed(3), boat:S.boat.type, v:+(inc.v != null ? inc.v : S.boat.v || 0).toFixed(1), how:inc.how || ''}); CLOUD.neg = {t:Date.now(), k:'aground', x:p.x, y:p.y}; });
  // the blows, as the groundings (17.11.2026, Jonas: how many have run aground or collided, and where): a blow against a quay, a pier, a
  // breakwater or a fixed thing (hullHit, 16c-hull.js; the vessels' own go by sjvBlow) and a collision with another vessel, a player's
  // or an NPC's (sjvBlow, 05e-sjovei.js; harmless in the first weeks, so hullHit is not called for it). Where, how hard, the boat, and
  // who steered: Autonav (leia), a drawn route, by hand (helm) or drifting; nothing about the other vessel's owner
  const hitHow = () => { const w = S.plan && S.plan.wps[S.plan.idx]; return S.plan ? (w && (w.leia || w.obs || w.auto) ? 'leia' : S.plan.returning ? 'return' : S.plan.ops ? 'ops' : 'route') : (typeof helmOn === 'function' && helmOn()) ? 'helm' : 'drift'; };
  const hitAt = (b = S.boat) => { const p = b.pos || {}; return {x:+(p.x || 0).toFixed(3), y:+(p.y || 0).toFixed(3), boat:b.type, how:b === S.boat ? hitHow() : 'flåte'}; };
  wrap('hullHit', (r, a) => { if (a[2] === 'båt' || !(a[0] >= 1)) return; cloudEv('hit', {k:String(a[2] || ''), kn:+(+a[0]).toFixed(1), ...hitAt(a[3] || S.boat)}); });
  wrap('sjvBlow', (r, a) => { if (!r || r.t !== S.t || r.kn !== +(+a[1]).toFixed(1)) return; cloudEv('clash', {k:r.peer ? 'spiller' : 'npc', kn:r.kn, ...hitAt()}); });
  wrap('startSet', (r, a) => { if (!r) cloudEv('gear', {gear:a[0], op:'set'}); });
  wrap('startHaul', (r) => { const g = S.boat.gop; if (!r && g) cloudEv('gear', {gear:g.kind, op:'haul'}); });
  if (typeof PHONE !== 'undefined' && PHONE.open){ const o = PHONE.open; PHONE.open = function(app){ cloudEv('app', {app:String(app || '')}); return o.apply(this, arguments); }; }
  // every button with an action in the phone and the drawer, by name only
  document.addEventListener('click', e => { const el = e.target && e.target.closest && e.target.closest('[data-pa],[data-act]'); if (el) cloudEv('action', {app:'pa:' + (el.dataset.pa || el.dataset.act)}); }, true);
}

// ---------- the account card in Settings ----------
function cloudCard(){
  const L2 = cloudL;
  // the account is not there: the game says so and where to go (Jonas 11.10.2026: registering from Settings, Account)
  if (!CLOUD.on) return '<div class="ph-card"><h4>' + L2('Konto', 'Account') + '</h4><p class="ph-note">' + L2('Du spiller uten konto her. Registrer deg og logg inn på ', 'You play without an account here. Register and sign in at ') + gameHome(cloudLang()).slice(8) + L2(', så ligger spillet på kontoen din og følger deg mellom enhetene.', ', and the game is kept on your account and follows you between devices.') + '</p><a class="ph-btn" href="' + gameHome(cloudLang()) + '" target="_blank" rel="noopener" style="text-decoration:none">' + gameHome(cloudLang()).slice(8) + '</a></div>';
  if (!CLOUD.user) return '<div class="ph-card"><h4>' + L2('Konto', 'Account') + '</h4><p class="ph-note">' + L2('Kobler til kontoen … Er du uten nett, kommer den når du er på nett igjen.', 'Connecting to the account … Without a network it comes when you are back online.') + '</p></div>';
  const u = CLOUD.user;
  if (CLOUD.guest) return '<div class="ph-card"><h4>' + L2('Konto', 'Account') + '</h4><p class="ph-note">' + L2('Du spiller som gjest. Spillet ligger bare i denne nettleseren til du registrerer deg.', 'You play as a guest. The game lives only in this browser until you register.') + '</p>' +
    '<button class="ph-btn p" data-pa="cloudReg">' + L2('Registrer meg', 'Register') + '</button>' +
    '<button class="ph-btn alt" data-pa="cloudSignIn">' + L2('Har du konto? Logg inn', 'Have an account? Sign in') + '</button>' +
    '<label><span>' + L2('Del bruksstatistikk', 'Share usage statistics') + '</span><input type="checkbox" data-pa="cloudStat"' + (CLOUD.consent ? ' checked' : '') + '></label>' +
    '<p class="ph-note">' + [['vilkar', 'Vilkår', 'Terms'], ['personvern', 'Personvern', 'Privacy'], ['kilder', 'Kilder', 'Sources'], ['kontakt', 'Kontakt', 'Contact']]
      .map(([f, no, en]) => '<a href="' + legalHref(f, cloudLang() === 'en') + '" target="_blank" rel="noopener">' + L2(no, en) + '</a>').join(' · ') + '</p></div>';
  return '<div class="ph-card"><h4>' + L2('Konto', 'Account') + '</h4><p class="ph-note">' + (CLOUD.lost ? L2('Kontoen: ', 'Account: ') : L2('Logget inn som ', 'Signed in as ')) + (u.email || '').replace(/</g, '&lt;') + '.' +
    '</p><p class="ph-note" id="syncNote">' + cloudStatusText() + '</p>' +
    (CLOUD.lost ? '<button class="ph-btn p" data-pa="cloudRelog">' + L2('Logg inn igjen', 'Sign in again') + '</button>' : '') +
    '<button class="ph-btn alt" data-pa="cloudSaveNow">' + L2('Lagre nå', 'Save now') + '</button>' + histRows() +
    '<label><span>' + L2('Del bruksstatistikk', 'Share usage statistics') + '</span><input type="checkbox" data-pa="cloudStat"' + (CLOUD.consent ? ' checked' : '') + '></label>' + pushCardRow() + refRow() +
    '<div class="acc-name"><label for="accUser">' + L2('Brukernavn', 'Player name') + (S.user ? ': <b>' + gEsc(S.user) + '</b>' : '') + '</label><input id="accUser" maxlength="20" autocomplete="off" placeholder="' + L2('Vises ved båten din', 'Shown beside your boat') + '"><button class="ph-btn alt" data-pa="cloudName">' + L2('Lagre', 'Save') + '</button></div><p class="ph-note" id="accUserNote">' + L2('Ett ord, 3–20 tegn: bokstaver, tall, punktum, bindestrek eller understrek.', 'One word, 3–20 characters: letters, digits, dots, hyphens or underscores.') + '</p>' +
    (S.unnamed ? '<div class="acc-name"><label for="accBoat">' + L2('Døp båten', 'Name the boat') + '</label><input id="accBoat" maxlength="20" autocomplete="off" placeholder="' + L2('F.eks. Havbris', 'e.g. Havbris') + '"><button class="ph-btn alt" data-pa="cloudBoat">' + L2('Døp', 'Name') + '</button></div>' : '') +
    '<button class="ph-btn alt" data-pa="cloudOut">' + L2('Logg ut', 'Sign out') + '</button><button class="ph-btn alt" data-pa="cloudDel">' + L2('Slett kontoen', 'Delete the account') + '</button>' +
    // the pages beside the game (src/legal/), in a tab of their own so the game stays where it is
    '<p class="ph-note">' + [['vilkar', 'Vilkår', 'Terms'], ['personvern', 'Personvern', 'Privacy'], ['kilder', 'Kilder', 'Sources'], ['kontakt', 'Kontakt', 'Contact']]
      .map(([f, no, en]) => '<a href="' + legalHref(f, cloudLang() === 'en') + '" target="_blank" rel="noopener">' + L2(no, en) + '</a>').join(' · ') + '</p></div>';
}
// the earlier saves, once asked for: the one this device had before, and the account's last ten
function histRows(){
  const L2 = cloudL, H = CLOUD.hist;
  if (!H) return '<button class="ph-btn alt" data-pa="cloudHist">' + L2('Tidligere lagringer', 'Earlier saves') + '</button>';
  const fmtT = t => new Date(t).toLocaleString(L2('nb-NO', 'en-GB'), {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'});
  const row = (id, t, sum, src) => '<div class="ph-kv hrow"><span>' + fmtT(t) + ' · ' + src + '<br><small>' + sumText(sum) + '</small></span><button class="ph-btn alt" data-pa="cloudRestore" data-id="' + id + '">' + L2('Hent', 'Restore') + '</button></div>';
  const days = g => Math.max(0, Math.ceil((Date.parse(g) - Date.now()) / 864e5));
  const what = h => {
    const dev = h.device_name ? gEsc(h.device_name) : '';
    const k = h.kind === 'conflict' ? L2('utgaven du ikke valgte', 'the version you did not pick') : h.kind === 'local' ? L2('spillet som lå på ', 'the game that was on ') + (dev || L2('en enhet', 'a device')) : L2('kontoen', 'account');
    return k + (h.gone ? ' · ' + L2('slettes om ' + days(h.gone) + ' d', 'deleted in ' + days(h.gone) + ' d') : '');
  };
  const rows = (H.prev ? [row('local', H.prev.at, H.prev.summary, L2('denne enheten', 'this device'))] : []).concat(H.list.map(h => row(h.id, h.saved_at, h.summary, what(h))));
  return '<h4>' + L2('Tidligere lagringer', 'Earlier saves') + '</h4>' + (rows.length ? rows.join('') : '<p class="ph-note">' + L2('Ingen ennå.', 'None yet.') + '</p>');
}
// the player's own feedback videos out of the Storage bucket (supabase/migrations/20261006010000_feedback_media.sql); quietly nothing
// where the database does not have the list yet
// the account, then the sign-in at WorkOS: one call to the Edge Function account-delete (the key for WorkOS lives there). Not set up (503)
// or not reachable: the database deletion alone, as before, so deleting never stops on it
async function cloudAccountDel(){
  try {
    const tok = await cloudToken();
    if (tok){
      const r = await fetch(CLOUD_CFG.supabaseUrl.replace(/\/$/, '') + '/functions/v1/account-delete', {method:'POST', headers:{'Content-Type':'application/json', apikey:CLOUD_CFG.supabaseAnon, Authorization:'Bearer ' + tok}, body:'{}'});
      if (r.ok) return;
      if (r.status !== 503 && r.status !== 404) throw new Error('account-delete ' + r.status);
    }
  } catch (e){ if (e && /^account-delete/.test(e.message)) throw e; }
  await cloudRpc('delete_me', {});
}
async function cloudMediaDel(){
  try { const l = await cloudRpc('fb_media_list', {}); if (!l || !l.length) return;
    const tok = await cloudToken(), c = CLOUD_CFG;
    await fetch(c.supabaseUrl.replace(/\/$/, '') + '/storage/v1/object/feedback-media', {method:'DELETE', headers:{'Content-Type':'application/json', apikey:c.supabaseAnon, ...(tok ? {Authorization:'Bearer ' + tok} : {})}, body:JSON.stringify({prefixes:l})});
  } catch (e){ console.warn('feedback media', e); }
}
function cloudAct(a, d){
  if (a === 'cloudSaveNow'){ cloudSaveSoon(false, true).then(() => { CLOUD.saveToast = cloudStatusText(); toast(CLOUD.saveToast); }); return true; }
  if (a === 'cloudSignIn'){ if (isGuest()) guestRegister(true); return true; }
  if (a === 'cloudReg'){ guestAsk(guestDue() ? 'due' : 'soft'); return true; }
  if (a === 'cloudHist'){ cloudHist(); return true; }
  if (a === 'cloudRefShare'){ refShare(); return true; }
  if (a === 'cloudRefLoad'){ CLOUD.ref = null; refLoad(); return true; }
  if (a === 'cloudName'){ const v = String(($('accUser') || {}).value || '').trim(); const w = v ? nameWhy(v) : cloudL('Skriv et brukernavn først.', 'Type a player name first.'); if (w){ toast(w, 6000); const n = $('accUserNote'); if (n){ n.textContent = w; n.classList.add('bad'); } return false; } nameTake(v); return true; }
  if (a === 'cloudBoat'){ const v = String(($('accBoat') || {}).value || '').trim(); if (!v) return false; boatChristenAsk(v); return true; }
  if (a === 'cloudRestore'){ cloudRestore(d && d.id); return true; }
  // (turning it on asks the year of birth and the country, as at the start; before, the switch gave consent without either: steg 235)
  if (a === 'cloudStat'){ if (CLOUD.consent) cloudConsent(false, null, ''); else cloudAsk(); return true; }
  if (a === 'cloudPush'){ pushToggle(); return true; }
  if (a === 'cloudPushCat'){ pushCatToggle(d && d.k); return true; }
  if (a === 'cloudRelog'){ cloudRelog(); return true; }
  if (a === 'cloudOut'){ cloudLogout(false); return true; }
  if (a === 'cloudDel'){
    // the game on this device goes too (Jonas 05.10.2026: deleting the account to begin again kept the old game here, and the new
    // account went on with it, without Father's letter or the boathouse); the next sign-in starts a new game with the letter
    if (!confirm(cloudL('Slette kontoen? Spillet på kontoen og på denne enheten, statistikken og innloggingen slettes. Kjøp beholdes uten navn i regnskapet. Neste gang begynner du på nytt.', 'Delete the account? The game on the account and on this device, the statistics and the sign-in are deleted. Purchases are kept without a name for the books. Next time you begin again.'))) return true;
    // the videos sent with feedback go first, through Storage (which does not take deletes made in the database)
    cloudMediaDel().then(cloudAccountDel).then(() => {
      SAVE_OFF = true;   // nothing saved again on the way out
      for (const k of [KEY, KEY_V1, KEY_PREV, CLOUD_SIGNED, syncKey(), aheadKey()]) try { localStorage.removeItem(k); } catch (e){}
      try { sessionStorage.removeItem('dsb_pulled'); sessionStorage.removeItem('dsb_force'); } catch (e){}
      // the user is gone at WorkOS too, so no trip to its sign-out page (it shows a blank page for a user that no longer exists): the session
      // here is cleared and the game says it in its own words, with a way back to the start
      CLOUD.out = true; Promise.resolve().then(() => CLOUD.ak.signOut({navigate:false})).catch(() => {}).then(() => {
        cloudGateShow('<p class="cg-lead">' + cloudL('Kontoen er slettet.', 'The account is deleted.') + '</p><p class="cg-small">' +
          cloudL('Spillet, statistikken og innloggingen din er fjernet. Kjøp beholdes uten navn i regnskapet. Du kan begynne på nytt når du vil.', 'Your game, statistics and sign-in are removed. Purchases are kept without a name for the books. You can begin again whenever you like.') + '</p>' +
          '<div class="cg-btns">' + cloudBtn('cgDone', cloudL('Til forsiden', 'To the start'), true) + '</div>');
        document.getElementById('cgDone').onclick = () => { location.href = location.origin + location.pathname; }; }); })
      .catch(e => toast(cloudL('Kunne ikke slette kontoen nå. Prøv igjen.', 'Could not delete the account now. Try again.')));
    return true;
  }
  return false;
}

// ---------- registering, for a guest: in the game's own words, never a wall before the third landing ----------
// Jonas 06.10.2026: «krev innlogging etter 3 landing … vær svært bevist i måten det gjøres på slik at spilleren ikke bare lukker spillet».
// So: the first trip and two more landings are on Father's papers. After the first trip a quiet card, after the second landing
// one that says a landing is left, and after the third a letter from Fiskeridirektoratet: to sell fish in your own name you must be in
// fiskermanntallet. It shows what is the player's now (the boat, the money, the fish), says honestly that a guest's game lives only in
// this browser, and gives a luxury luck for registering. «Ikke nå» always closes it: the player can look round, rest and sell what is
// aboard; only casting off waits (and offline nothing waits). Registering takes about ten seconds, and the game comes along.
const gEsc = v => String(v == null ? '' : v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
const guestDue = () => isGuest() && !tutOn() && ((S.landN || 0) >= GUEST_LANDS || (S.opens || 0) >= 2);
// A guest whose game is an account's (25.12.2026, tilbakemelding #1804): the browser's storage was cleared or the app put in anew, and the
// game read in again from its code. The device then knows no account, so the game starts as a guest's, and the card asked a player with
// 19 landings to «Registrer meg»: the new account got the game, but the player name was taken (by his own old account) and the top list
// stood there. In the 30 days before, 22 players met it: 17 found the small «Logg inn», 4 made a second account, 1 never came back. A
// guest has no player name (S.user is set only on an account, nameTake), and casting off waits after GUEST_LANDS landings, so a name in the
// save, or far more landings than a guest gets, says an account has it: the card then leads to the sign-in
const guestOld = () => isGuest() && (!!S.user || (S.landN || 0) >= 10);
function guestHave(){
  const n = x => String(Math.round(x || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return '<div class="reg-have"><div><b>' + (S.unnamed ? gEsc(S.boatName) : '«' + gEsc(S.boatName || 'Havbris') + '»') + '</b><span>' + cloudL('båten din', 'your boat') + '</span></div>' +
    '<div><b>' + n(S.cash) + ' kr</b><span>' + cloudL('på konto', 'in the bank') + '</span></div>' +
    '<div><b>' + n((S.stats && S.stats.kg) || 0) + ' kg</b><span>' + cloudL('fisk levert', 'fish landed') + '</span></div></div>';
}
function guestAsk(why){
  if (!isGuest()) return false;
  if (guestOld()) return guestAskOld(why);
  const due = why === 'due' || why === 'cast', left = Math.max(0, GUEST_LANDS - (S.landN || 0));
  const bn = S.unnamed ? cloudL('båten', 'the boat') : '«' + gEsc(S.boatName || 'Havbris') + '»';
  const head = due ? cloudL('Fiskermanntallet', 'The fishermen’s register') : why === 'shop' ? cloudL('Kjøp krever registrering', 'Buying needs registering') : why === 'jul' ? cloudL('Romjulskalenderen', 'The Christmas calendar') : cloudL('Ta vare på ' + bn, 'Keep ' + bn + ' safe');
  const lead = due ? cloudL('Du har levert ' + (S.landN || 0) + ' ganger på fars papirer. For å selge fisk i eget navn må du føres i fiskermanntallet. Det tar ti sekunder.', 'You have landed ' + (S.landN || 0) + ' times on Father’s papers. To sell fish in your own name you must be in the fishermen’s register. It takes ten seconds.')
    : why === 'shop' ? cloudL('Et kjøp må knyttes til en konto, så du har kvitteringen og får det du kjøper på alle enhetene dine.', 'A purchase must be tied to an account, so you have the receipt and get what you buy on all your devices.')
    : why === 'jul' ? cloudL('Lukene åpnes på en konto, så gavene følger deg på alle enhetene dine. Dagens luke venter på deg når du er tilbake.', 'The hatches are opened on an account, so the gifts follow you to all your devices. Today’s hatch waits for you when you are back.')
    : left === 1 ? cloudL('Én landing til på fars papirer. Etter den må du føres i fiskermanntallet for å selge fisk i eget navn.', 'One more landing on Father’s papers. After it you must be in the fishermen’s register to sell fish in your own name.')
    : cloudL('Godt levert! Nå har du noe å ta vare på.', 'Well landed! Now you have something to keep.');
  modal('<div class="ob reg"><p class="reg-from">' + (due ? cloudL('Fiskeridirektoratet', 'The Directorate of Fisheries') : gameName(cloudLang())) + '</p><h2>' + head + '</h2><p>' + lead + '</p>' + guestHave() +
    '<p class="reg-next">' + cloudL('Det tar ti sekunder. Brukernavn og båtnavn velger du etterpå, og du kommer rett tilbake hit.', 'It takes ten seconds. You choose a player name and a boat name afterwards, and you come straight back here.') + '</p>' +
    '<p class="reg-warn">' + cloudL('Nå ligger alt dette bare i denne nettleseren. Nettlesere sletter slikt, på iPhone etter en uke uten besøk, og da er det borte for godt.', 'Right now all this lives only in this browser. Browsers clear such things, an iPhone after a week without a visit, and then it is gone for good.') + '</p>' +
    '<ul class="reg-get"><li>' + cloudL('Båten, pengene og fangsten blir med deg', 'The boat, the money and the catch come with you') + '</li><li>' + cloudL('Spill videre på mobil, nettbrett og PC', 'Play on from phone, tablet and PC') + '</li><li>' + cloudL('<b>Luksushaill</b> om bord som velkomstgave', 'A <b>luxury luck</b> aboard as a welcome gift') + '</li></ul>' +
    '<div class="btns"><button class="btn" id="regLater" data-close>' + (due ? cloudL('Ikke nå', 'Not now') : cloudL('Senere', 'Later')) + '</button><button class="btn primary" id="regGo">' + cloudL('Registrer meg', 'Register') + '</button></div>' +
    '<p class="note">' + cloudL('Med Google, Apple eller e-post. ', 'With Google, Apple or e-mail. ') + '<a href="#" id="regIn">' + cloudL('Har du konto? Logg inn', 'Have an account? Sign in') + '</a>' +
    (due ? '<br>' + cloudL('Til da kan du se deg rundt, hvile og levere det som er om bord, men båten går ikke ut.', 'Until then you can look round, rest and land what is aboard, but the boat does not go out.') : '') +
    ' · <a href="' + legalHref('personvern', cloudLang() === 'en') + '" target="_blank" rel="noopener">' + cloudL('Personvern', 'Privacy') + '</a></p></div>');
  document.getElementById('regGo').onclick = () => guestRegister(false);
  document.getElementById('regIn').onclick = e => { e.preventDefault(); guestRegister(true); };
  cloudEv('reg_ask', {why, lands:S.landN || 0});
  return true;
}
// the card for a game that has an account (guestOld): «Logg inn» is the button, a new account the small link, with what it means
function guestAskOld(why){
  const who = S.user ? ' <b>' + gEsc(S.user) + '</b>' : '';
  const wait = why === 'jul' ? cloudL('Lukene i romjulskalenderen åpnes på kontoen din.', 'The hatches of the Christmas calendar are opened on your account.')
    : why === 'shop' ? cloudL('Et kjøp må knyttes til kontoen din.', 'A purchase must be tied to your account.')
    : why === 'due' || why === 'cast' ? cloudL('Båten går ut igjen så snart du er logget inn.', 'The boat goes out again as soon as you are signed in.') : '';
  modal('<div class="ob reg"><p class="reg-from">' + gameName(cloudLang()) + '</p><h2>' + cloudL('Logg inn på kontoen din', 'Sign in to your account') + '</h2><p>' +
    (who ? cloudL('Dette spillet hører til kontoen' + who + ', men du er ikke logget inn her.', 'This game belongs to the account' + who + ', but you are not signed in here.')
      : cloudL('Dette spillet ser ut til å høre til en konto, men du er ikke logget inn her.', 'This game seems to belong to an account, but you are not signed in here.')) + (wait ? ' ' + wait : '') + '</p>' + guestHave() +
    '<p class="reg-next">' + cloudL('Logg inn på samme måte som sist: Google, Apple eller e-post. Da fortsetter du med samme brukernavn og samme plass på topplista.', 'Sign in the same way as last time: Google, Apple or e-mail. You then go on with the same player name and the same place on the top list.') + '</p>' +
    '<p class="reg-warn">' + cloudL('Du fortsetter med spillet på kontoen. Er det et annet enn dette, finner du dette under Innstillinger › Tidligere lagringer.', 'You go on with the game on the account. If it is another than this one, you find this one under Settings › Earlier saves.') + '</p>' +
    '<div class="btns"><button class="btn" id="regLater" data-close>' + cloudL('Ikke nå', 'Not now') + '</button><button class="btn primary" id="regIn">' + cloudL('Logg inn', 'Sign in') + '</button></div>' +
    '<p class="note"><a href="#" id="regGo">' + cloudL('Lag en ny konto i stedet', 'Make a new account instead') + '</a>' + cloudL(' (nytt brukernavn, og topplista starter på nytt)', ' (a new player name, and the top list starts over)') +
    ' · <a href="' + legalHref('personvern', cloudLang() === 'en') + '" target="_blank" rel="noopener">' + cloudL('Personvern', 'Privacy') + '</a></p></div>');
  document.getElementById('regIn').onclick = () => guestRegister(true);
  document.getElementById('regGo').onclick = e => { e.preventDefault(); guestRegister(false); };
  cloudEv('reg_ask', {why, lands:S.landN || 0, old:1});
  return true;
}
// told at the start too, once a page, when the screen is free: the next save on the wrong account is what makes it hard to undo
function guestOldStart(){
  if (!guestOld()) return;
  const go = () => { if (!guestOld()) return; const m = document.getElementById('modal'); if ((m && !m.hidden) || tutOn()) return void setTimeout(go, 4000); guestAsk('start'); };
  setTimeout(go, 6000);
}
// the names kept on the device until the account is there (the boat is named and the player's name taken once back from WorkOS)
const NAME_RE = /^[A-Za-zÆØÅæøå0-9_.-]{3,20}$/;
// why a name is not taken, in words, with a name that would be (Tony 06.11.2026: he typed first name and surname with a space, and nothing
// said why «Lagre» did nothing): null when it is fine
function nameWhy(v){
  v = String(v || '');
  if (!v.trim()) return null;
  const fix = v.trim().replace(/\s+/g, '_').replace(/[^A-Za-zÆØÅæøå0-9_.-]/g, '').slice(0, 20), sug = fix.length >= 3 ? cloudL(' Prøv for eksempel «' + fix + '».', ' Try «' + fix + '», for example.') : '';
  if (/\s/.test(v.trim())) return cloudL('Mellomrom går ikke: brukernavnet er ett ord.', 'No spaces: the player name is one word.') + sug;
  if (v.trim().length < 3) return cloudL('Minst 3 tegn.', 'At least 3 characters.');
  if (v.trim().length > 20) return cloudL('Høyst 20 tegn.', 'At most 20 characters.');
  if (!NAME_RE.test(v.trim())) return cloudL('Bare bokstaver, tall, punktum, bindestrek og understrek.', 'Only letters, digits, dots, hyphens and underscores.') + sug;
  return null;
}
// the note under a name field follows what is typed (one listener for both fields: the phone and the card render their HTML anew)
const NAME_NOTE = {accUser:'accUserNote', nmUser:'nmUserNote'};
document.addEventListener('input', ev => {
  const e = ev.target, nid = e && NAME_NOTE[e.id], n = nid && document.getElementById(nid); if (!n) return;
  if (!n.dataset.idle) n.dataset.idle = n.textContent;
  const w = nameWhy(e.value); n.textContent = w || (e.value.trim() ? cloudL('Det navnet kan du bruke.', 'That name will do.') : n.dataset.idle); n.classList.toggle('bad', !!w);
});
function namesKept(){ try { return JSON.parse(localStorage.getItem(NAMES_KEY) || '{}') || {}; } catch (e){ return {}; } }
function namesKeep(o){ try { localStorage.setItem(NAMES_KEY, JSON.stringify(o)); } catch (e){} }
// on the account: the boat is named and the player's name is taken; a name another has, or one the server does not have yet (404), waits
async function namesApply(){
  if (!CLOUD.on || !CLOUD.user || CLOUD.guest) return;
  const k = namesKept(); if (!k.boat && !k.user) return;
  if (k.boat && S.unnamed) boatChristenAsk(k.boat, () => {}); delete k.boat;   // (a name the filter refuses is dropped: nameNudge asks again)
  let r = null; if (k.user){ r = await nameTake(k.user, true); if (r === 'ok' || r === 'taken' || r === 'bad') delete k.user; }
  if (k.user) namesKeep(k); else try { localStorage.removeItem(NAMES_KEY); } catch (e){}
  if (r === 'taken' || r === 'bad') nameAsk(r);
}
async function nameTake(n, quiet){
  let r = null; try { r = await cloudRpc('name_claim', {name:n}); } catch (e){ return /404$/.test(e.message) ? 'wait' : 'err'; }
  r = String(r || '').replace(/"/g, '');
  if (r === 'ok'){ S.user = n; save(); toast(cloudL('Brukernavnet ditt er ' + n + '.', 'Your player name is ' + n + '.')); }
  else if (r === 'taken' && !quiet) toast(cloudL('Brukernavnet «' + n + '» er tatt. Velg et annet.', 'The player name «' + n + '» is taken. Choose another.'));
  if (typeof PHONE !== 'undefined' && PHONE.isOpen && PHONE.isOpen()) PHONE.render();
  return r;
}
// on start: an account without a name here gets the one it took on another device; a name the admin has taken away is gone, and the
// player is told why; an account without a name is asked for one (nameAsk)
async function nameCheck(){
  if (!CLOUD.on || !CLOUD.user || CLOUD.guest) return;
  let r = null; try { r = await cloudRpc('name_mine', {}); } catch (e){ return; }   // offline, or a server without names (404): the next start
  if (r && r.removed){ const had = S.user; S.user = null; save();
    if (had) msg(gameName(cloudLang()), 'Brukernavnet ditt er tatt bort' + (r.reason ? ': ' + r.reason : '.') + ' Velg et nytt.', 'Your player name has been taken away' + (r.reason ? ': ' + r.reason : '.') + ' Choose a new one.');
    if (!NOTUT) nameAsk('removed', r.reason); return; }
  if (r && r.name){ if (S.user !== r.name){ S.user = r.name; save(); } return; }
  // a name in the save that the server does not hold for this account (16.11.2026: a save pasted in or carried over from another
  // account showed its name in Settings while the profile and everyone else saw none): it is claimed now; when another account has
  // it, or it is not a name, it leaves the save and the player is asked for a new one. A server that does not answer is tried again
  if (S.user){ const had = S.user, t = await nameTake(had, true);
    if (t === 'taken' || t === 'bad'){ S.user = null; save(); nameAsk(t); }
    return; }
  if (!namesKept().user && !NOTUT) nameAsk();   // the tests (#notut) ask for it themselves
}
// Every account has a player name (Jonas 07.10.2026: «Alle registrerte brukere må ha et brukernavn. Det skal ikke være valgfritt»). An
// account without one (registered before the names came, a name the admin took away, one another took first) is asked until it has
// one: the card has no «Later», waits for another dialog to close, and comes back if one takes its place. Only a server that cannot take
// names now (offline, or before the migration) lets the game go on, and it asks again at the next start.
// a name to start from, so the card is one tap: a nautical word and two digits, one that is free (name_free), else the first
const NAME_WORDS = ['Havfisker', 'Kystfarer', 'Skjærgutt', 'Fjordfisker', 'Nordlys', 'Båtfører', 'Sjarkfører', 'Lofotfisker', 'Brisen', 'Storsjø', 'Fyrvokter', 'Skreifisker'];
async function nameSuggest(){
  let first = null;
  for (let i = 0; i < 4; i++){
    const n = NAME_WORDS[Math.floor(Math.random() * NAME_WORDS.length)] + (10 + Math.floor(Math.random() * 90)); if (!first) first = n;
    try { if ((await cloudRpc('name_free', {name:n})) !== false) return n; } catch (e){ return first; }
  }
  return first;
}
let NAME_ASK = null;
function nameAsk(why, reason){
  if (NAME_ASK) return;
  const lead = why === 'removed' ? cloudL('Brukernavnet ditt er tatt bort' + (reason ? ': ' + gEsc(reason) : '.') + ' Velg et nytt.', 'Your player name has been taken away' + (reason ? ': ' + gEsc(reason) : '.') + ' Choose a new one.')
    : why === 'taken' ? cloudL('Brukernavnet du valgte, ble tatt av en annen før kontoen var klar. Velg et annet.', 'The player name you chose was taken by another before the account was ready. Choose another.')
    : cloudL('Alle registrerte spillere har et brukernavn. Andre spillere ser det ved båten din, sammen med fartstiden din.', 'Every registered player has a player name. Other players see it beside your boat, with your sea time.');
  const stop = () => { clearInterval(NAME_ASK.iv); NAME_ASK = null; };
  const show = () => {
    modal('<div class="ob"><h2>' + cloudL('Velg et brukernavn', 'Choose a player name') + '</h2><p>' + lead + '</p>' +
      '<label for="nmUser">' + cloudL('Brukernavn', 'Player name') + '</label><input id="nmUser" maxlength="20" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="' + cloudL('F.eks. Havfisker88', 'e.g. Seafarer88') + '">' +
      '<p class="note" id="nmUserNote">' + cloudL('Vi har foreslått et navn. Bruk ikke fullt navn. Du kan endre det senere under Innstillinger, Konto.', 'We have suggested a name. Do not use your full name. You can change it later in Settings, Account.') + '</p>' +
      (S.unnamed ? '<label for="nmBoat2">' + cloudL('Døp båten', 'Name the boat') + '</label><input id="nmBoat2" maxlength="20" autocomplete="off" placeholder="' + cloudL('F.eks. Havbris', 'e.g. Havbris') + '"><p class="note" id="nmBoat2Note"></p>' : '') +
      '<div class="btns"><button class="btn primary" id="nmUserGo">' + cloudL('Lagre', 'Save') + '</button></div></div>');
    const note = document.getElementById('nmUserNote'), go = document.getElementById('nmUserGo');
    nameSuggest().then(v => { const e = document.getElementById('nmUser'); if (e && !e.value && v) e.value = v; });
    go.onclick = async () => { const v = String(document.getElementById('nmUser').value || '').trim();
      const w = v ? nameWhy(v) : cloudL('Skriv et brukernavn, ett ord på 3–20 tegn.', 'Type a player name, one word of 3–20 characters.'); if (w){ note.textContent = w; note.classList.add('bad'); return; }
      // (the boat's name is asked of the word filter before the player's name is taken, so a name it refuses keeps the card open; CB5)
      const bn = String((document.getElementById('nmBoat2') || {}).value || '').trim(), bnote = document.getElementById('nmBoat2Note');
      go.disabled = true; if (bn && S.unnamed && !(await boatNameOk(bn))){ go.disabled = false; if (bnote){ bnote.textContent = boatNameBad(); bnote.classList.add('bad'); } return; }
      if (bnote){ bnote.textContent = ''; bnote.classList.remove('bad'); }
      const r = await nameTake(v, true); go.disabled = false;
      if (r === 'ok'){ if (bn && S.unnamed) boatChristen(bn); document.getElementById('modal').hidden = true; stop(); }
      else if (r === 'taken') note.textContent = cloudL('«' + v + '» er tatt. Velg et annet.', '«' + v + '» is taken. Choose another.');
      else if (r === 'bad') note.textContent = cloudL('Det navnet går ikke. Velg et annet.', 'That name will not do. Choose another.');
      else { document.getElementById('modal').hidden = true; stop(); toast(cloudL('Kunne ikke lagre brukernavnet nå. Du blir spurt igjen neste gang.', 'Could not save the player name now. You will be asked again next time.')); } };
  };
  NAME_ASK = {iv:setInterval(() => { if (S.user || !CLOUD.on || CLOUD.guest){ stop(); return; } if (tutOn()) return; const m = document.getElementById('modal'); if (m && m.hidden) show(); }, 4000)};
}
// the second opening of the game as a guest: the letter, once a session, when the screen is free
function guestOpenAsk(){
  // (also a guest who has landed once and was never shown the card, whatever took its place: it comes at the next opening)
  if (!isGuest() || CLOUD.openAsked || ((S.opens || 0) < 2 && !((S.landN || 0) >= 1 && (S.regAsk || 0) < 2))) return;
  const go = () => { if (tutOn()) return; const m = document.getElementById('modal'); if (m && !m.hidden){ setTimeout(go, 4000); return; } if (CLOUD.openAsked) return; CLOUD.openAsked = true; guestAsk(guestDue() ? 'due' : 'soft'); };
  setTimeout(go, 6000);
}
// CB5 (steg 250): the server's word filter is asked before the boat is named (boat_name_check, supabase/migrations/20261215120000_cb5_batnavn.sql;
// the same test as the player's name). Without the cloud, offline, or a server without the function (404) or that says 'wait' (asked too
// often), the name goes through: the server washes it for the others where it is read anyway («Ukjent båt»), and the player keeps it.
// ok() at once without the cloud (the artifact, the tests), else when the server has answered; bad(why) when it said no
function boatNameAsk(nm, ok, bad){
  nm = String(nm || '').trim(); if (!nm) return;
  if (typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user){ ok(); return; }
  cloudRpc('boat_name_check', {name:nm}).then(r => String(r || '').replace(/"/g, '') === 'bad' ? bad(boatNameBad()) : ok(), () => ok());
}
const boatNameOk = nm => new Promise(r => { if (!String(nm || '').trim()) r(false); else boatNameAsk(nm, () => r(true), () => r(false)); });
const boatNameBad = () => cloudL('Det navnet går ikke. Andre spillere ser navnet, så velg et annet.', 'That name will not do. Other players see the name, so choose another.');
// without the cloud (the artifact, the tests) there is no registering: the boat is named at the same point, after the second landing or
// from the second opening (the tests, #notut, land many times and get it only when they ask). A registered player whose boat still goes
// by her mark (the name was optional when the account was made; Jonas 17.11.2026: «mange spillere ikke har døpt båtene sine, så kanskje
// vi må gi de en liten "heads-up"») is asked the same way after a landing, once a session and at most NUDGE_MAX times in all; a guest
// names her when registering (guestAsk)
const NUDGE_MAX = 3;
function nameNudge(force){
  const cloud = typeof CLOUD !== 'undefined' && CLOUD.on;
  if (!S.unnamed || NAME_ASKED || tutOn() || (NOTUT && !force)) return;
  if (cloud && (isGuest() || !CLOUD.user || (S.nameNudgeN || 0) >= NUDGE_MAX)) return;
  if ((S.landN || 0) < GUEST_LANDS && (S.opens || 0) < 2) return;
  NAME_ASKED = true; if (cloud) S.nameNudgeN = (S.nameNudgeN || 0) + 1;
  const go = () => { const m = document.getElementById('modal'); if (m && !m.hidden){ setTimeout(go, 4000); return; } if (!S.unnamed) return;
    modal('<div class="ob"><h2>' + cloudL('Døp båten', 'Name the boat') + '</h2><p>' + cloudL('Båten har gått på registreringsmerket lenge nok. Hva skal hun hete?', 'The boat has gone by her registration mark long enough. What will she be called?') + (cloud ? ' ' + cloudL('Navnet males på skroget, og andre spillere ser det ved båten din.', 'The name is painted on the hull, and other players see it beside your boat.') : '') + '</p>' +
      '<label for="nmBoat">' + cloudL('Båtens navn', 'Boat name') + '</label><input id="nmBoat" maxlength="20" autocomplete="off" placeholder="' + cloudL('F.eks. Havbris', 'e.g. Havbris') + '"><p class="note" id="nmBoatNote"></p>' +
      '<div class="btns"><button class="btn" data-close>' + cloudL('Senere', 'Later') + '</button><button class="btn primary" id="nmGo">' + cloudL('Døp båten', 'Name her') + '</button></div></div>');
    // (the card stays open until the name is painted on: a name the word filter refuses is said under the field; CB5, steg 250)
    const go2 = document.getElementById('nmGo'), note = document.getElementById('nmBoatNote');
    go2.addEventListener('click', () => { const v = String(document.getElementById('nmBoat').value || '').trim(); if (!v || go2.disabled) return;
      go2.disabled = true; boatChristenAsk(v, w => { go2.disabled = false; note.textContent = w; note.classList.add('bad'); }, () => { go2.disabled = false; document.getElementById('modal').hidden = true; }); }); };
  setTimeout(go, 2500);
}
let NAME_ASKED = false;
// a card waits for the screen to be free (no dialog, the tutorial over) and is shown once per step
function guestNudge(step){
  if (!isGuest() || tutOn() || (S.regAsk || 0) >= step) return;
  // the step counts as asked only once the card is really on the screen: another dialog (a badge, the landing note) that opens just
  // after it would otherwise take its place and the player never saw it (Jonas 11.10.2026); it is tried again a few times
  let tries = 0;
  const go = () => { const m = document.getElementById('modal'); if (m && !m.hidden){ setTimeout(go, 4000); return; } if ((S.regAsk || 0) >= step || !isGuest()) return;
    guestAsk(step >= 3 ? 'due' : 'soft');
    setTimeout(() => { const mm = document.getElementById('modal'); if (mm && !mm.hidden && mm.querySelector('.ob.reg')){ S.regAsk = step; save(); } else if (++tries < 6) setTimeout(go, 6000); }, 1500); };
  setTimeout(go, step === 1 ? 8000 : 2500);   // after the first trip the push question comes first (tutFinish)
}
// «Har du spilt før? Logg inn», from the opening letter: the account's game comes instead of the new one (a game not played is never
// taken over a played one: cloudSync). If the sign-in does not open (a blocked pop-up, no network), the player is told.
function guestLogin(src){
  if (!CLOUD.on || !CLOUD.ak) return;
  cloudEv('login_go', {src});
  try { CLOUD.ak.signIn(); } catch (e){ console.error(e); toast(cloudL('Kunne ikke åpne innloggingen. Sjekk nettet og prøv igjen.', 'Could not open the sign-in. Check the network and try again.')); return; }
  setTimeout(() => { if (!document.hidden) toast(cloudL('Åpner ikke innloggingen? Sjekk nettet, og at nettleseren ikke blokkerer den, og prøv igjen.', 'Does the sign-in not open? Check the network and that the browser is not blocking it, and try again.')); }, 9000);
}
async function guestRegister(signIn){
  toast(signIn ? cloudL('Åpner innloggingen …', 'Opening the sign-in …') : cloudL('Åpner registreringen …', 'Opening the registration …'));
  try {
    const sent0 = CLOUD.lastSave;
    save(); await cloudSaveSoon(true);   // the guest's game up first, so it is on the account at once after
    // (the storage would not take the save, steg 227: the game is only on the page, so the page is not left before it is in the cloud)
    if (SAVEFULL.raw != null && CLOUD.lastSave === sent0){ toast(cloudL('Spillet kom ikke fram til skyen nå, og enheten har ikke plass til det. Vent litt med nett, og prøv igjen.', 'The game did not reach the cloud just now, and this device has no room for it. Wait a little with a network, and try again.'), 10000); return; }
    const code = await cloudRpc('guest_claim', {});
    try { localStorage.setItem(GUEST_CODE, JSON.stringify({code, gid:CLOUD.user && CLOUD.user.id})); }
    catch (e){ toast(cloudL('Enheten har ikke plass til å gjøre klar registreringen. Rydd plass i nettleseren, og prøv igjen.', 'This device has no room to prepare the registration. Free up space in the browser, and try again.'), 10000); return; }
    cloudEv('reg_go', signIn ? {lands:S.landN || 0, inn:1} : {lands:S.landN || 0}); if (CLOUD.sid) await cloudFlush(true);
    if (signIn) CLOUD.ak.signIn(); else CLOUD.ak.signUp();
    setTimeout(() => { if (!document.hidden) toast(cloudL('Åpner ikke ' + (signIn ? 'innloggingen' : 'registreringen') + '? Sjekk nettet, og at nettleseren ikke blokkerer den, og prøv igjen.' + (typeof SAVEFULL !== 'undefined' && SAVEFULL.at ? '' : ' Spillet ditt ligger trygt her.'), 'Does the ' + (signIn ? 'sign-in' : 'registration') + ' not open? Check the network and that the browser is not blocking it, and try again.' + (typeof SAVEFULL !== 'undefined' && SAVEFULL.at ? '' : ' Your game is safe here.'))); }, 9000);
  } catch (e){ console.error(e); toast(cloudL('Kunne ikke åpne ' + (signIn ? 'innloggingen' : 'registreringen') + ' nå. Sjekk nettet og prøv igjen.', 'Could not open the ' + (signIn ? 'sign-in' : 'registration') + ' now. Check the network and try again.')); }
}
// once back from registering: the welcome gift. The game gives nothing itself (HS1 10.11.2026; the key on the device used to be the
// gift, so a key set by hand gave a new one at every start): the gift is a grant the server makes once per account (tm_hello,
// supabase/migrations/20261110150000_reg_gift.sql) and the shop gives like the rest (ui/10i-shop.js shopClaim, data.gift). The key
// only asks for it at once, and once more should the first ask have been lost
function guestGift(){
  if (!CLOUD.on || CLOUD.guest || !localStorage.getItem(REG_GIFT)) return;
  try { localStorage.removeItem(REG_GIFT); } catch (e){}
  if (typeof shopClaim !== 'function') return;
  shopClaim(); setTimeout(shopClaim, 5000);
}
