// ================= put the game on the home screen (Jonas 11.10.2026: «Det er viktig at brukerne laster ned spillet») =================
// The app keeps the game and the chart on the device and runs full screen; in the browser tab iOS clears what a site stores after a week
// without a visit, and on an iPhone the boat's notifications (ui/10g-push.js) come only from the app. So the game recommends it: once
// after the first landing (and at most three times, two days apart), as a card on the phone's home screen («Nå») and in Settings for as
// long as the game runs in a tab. Android (Chrome, Samsung): the browser's own install dialog when it offers one (beforeinstallprompt),
// else the menu steps; iPhone and iPad: a drawing of where to tap and the steps (there is no dialog to call).
// Steg PWA1 (Jonas 15.12.2026, «Ja, bygg alt»; production 15.12.2026: of the players who came back three times, 52 % on Android and 36 %
// on iPhone had the app, and on an iPhone only 6 of 51 asked three times put it there): Safari 26 keeps «Del» behind «···» beside the
// address field, so an iPhone on iOS 26 or later is shown that way first; the reason says what the player gets (the notifications);
// an iPhone guest is asked too, with «Registrer meg» first (the app keeps its own storage there, so the guest's game comes along through
// the account, ui/10f-cloud.js guestRegister); «Senere» is counted (install_later), and so is the first start from the icon on a device
// (install_app, also on an iPhone, which has no appinstalled event); the first start from the icon gives the game APP_GIFT kr once.
const APP_GIFT = 5000;
const INSTALL = (() => {
  const KEY = 'dsb_install', ua = navigator.userAgent, L = (no, en) => cloudL(no, en);
  let ev = null;
  const os = () => /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1) ? 'ios' : /Android/.test(ua) ? 'android' : null;
  const ipad = () => /iPad/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  // iOS 26 and later: «Del» behind «···». Safari 26 keeps the OS in its user agent frozen at 18_6 (WebKit bug 298473), so its own
  // «Version/26.x» counts; another browser on an iPhone (CriOS, FxiOS) has no Version/ and its OS version counts
  const ios26 = () => { const v = /Version\/(\d+)/.exec(ua), m = /OS (\d+)_/.exec(ua); return Math.max(v ? +v[1] : 0, m ? +m[1] : 0) >= 26; };
  const standalone = () => !!(navigator.standalone || (window.matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || matchMedia('(display-mode: minimal-ui)').matches)));
  const hasApp = () => !!document.querySelector('link[rel=manifest]');   // the build with a manifest and a service worker (the artifact has none)
  const st = () => { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e){ return {}; } };
  const keep = o => { try { localStorage.setItem(KEY, JSON.stringify(Object.assign(st(), o))); } catch (e){} };
  // (before the cloud has a session, a guest's consent still on its way, the event waits in the page's queue: cloudEvAny)
  const ev1 = (k, d) => { try { const f = typeof cloudEvAny === 'function' ? cloudEvAny : typeof cloudEv === 'function' ? cloudEv : null; if (f) f(k, Object.assign({os:os()}, d)); } catch (e){} };
  document.addEventListener('click', e => { const f = e.target && e.target.closest && e.target.closest('.inst .inst-fr'); if (f){ toast(where(), 5000); ev1('install_pic', {}); } });
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); ev = e; });
  addEventListener('appinstalled', () => { keep({done:1}); ev = null; ev1('install_done', {}); const m = document.getElementById('modal'); if (m && !m.hidden && m.querySelector('.ob.inst')) m.hidden = true; });
  // an iPhone guest registers first: the app keeps its own storage there, and the account brings the game along (Android's app shares the
  // browser's storage)
  const regFirst = () => os() === 'ios' && typeof isGuest === 'function' && isGuest();
  // can it be offered here: a phone or tablet (or a browser that has an install dialog) in a tab, not already the app
  const can = () => hasApp() && !standalone() && !st().done && (!!os() || !!ev);
  const SHARE = '<svg viewBox="0 0 24 24" width="22" height="22" style="vertical-align:-5px" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3M8 7l4-4 4 4"/><path d="M5 11v9h14v-9"/></svg>';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  // the drawings: Safari's bar with the button to tap ringed and pointed at, and the row to choose in the share sheet
  const HI = '#ffb020', host = () => esc((location.host || gameHome(gameLang()).slice(8)).replace(/^www\./, ''));
  const arrow = x => '<path d="M' + x + ' 2v16" stroke="' + HI + '" stroke-width="3" stroke-linecap="round"/><path d="M' + (x - 7) + ' 12l7 8 7-8" fill="none" stroke="' + HI + '" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>';
  const ring = x => '<circle cx="' + x + '" cy="47" r="17" fill="none" stroke="' + HI + '" stroke-width="3"/>';
  const shareIc = (x, y, s) => '<g transform="translate(' + (x - 12 * s) + ' ' + (y - 12 * s) + ') scale(' + s + ')" fill="none" stroke="#e8eef2" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3M8 7l4-4 4 4"/><path d="M5 11v9h14v-9"/></g>';
  function barPic(){
    const lbl = L('Trykk her', 'Tap here');
    let body;
    if (ios26() && !ipad()) body = '<rect x="4" y="30" width="34" height="34" rx="17" fill="#3a3a3c"/><path d="M24 39l-7 8 7 8" fill="none" stroke="#e8eef2" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<rect x="46" y="30" width="186" height="34" rx="17" fill="#3a3a3c"/><text x="139" y="52" text-anchor="middle" fill="#e8eef2" font-size="14" font-family="system-ui,sans-serif">' + host() + '</text>' +
      '<rect x="240" y="30" width="34" height="34" rx="17" fill="#3a3a3c"/><circle cx="249" cy="47" r="2.2" fill="#e8eef2"/><circle cx="257" cy="47" r="2.2" fill="#e8eef2"/><circle cx="265" cy="47" r="2.2" fill="#e8eef2"/>' +
      ring(257) + arrow(257) + '<text x="236" y="14" text-anchor="end" fill="' + HI + '" font-size="13" font-weight="700" font-family="system-ui,sans-serif">' + lbl + '</text>';
    else if (ipad()) body = '<rect x="4" y="30" width="190" height="34" rx="9" fill="#3a3a3c"/><text x="99" y="52" text-anchor="middle" fill="#e8eef2" font-size="14" font-family="system-ui,sans-serif">' + host() + '</text>' +
      shareIc(220, 47, 1) + '<g fill="none" stroke="#e8eef2" stroke-width="2" stroke-linecap="round"><path d="M250 40v14M243 47h14"/><rect x="264" y="40" width="12" height="12" rx="2"/><path d="M268 36h11v11"/></g>' + ring(220) + arrow(220) +
      '<text x="200" y="14" text-anchor="end" fill="' + HI + '" font-size="13" font-weight="700" font-family="system-ui,sans-serif">' + lbl + '</text>';
    else body = '<rect x="0" y="30" width="278" height="34" rx="8" fill="#2c2c2e"/><path d="M28 40l-7 7 7 7M76 40l7 7-7 7" fill="none" stroke="#e8eef2" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' + shareIc(139, 47, 1) +
      '<g fill="none" stroke="#e8eef2" stroke-width="2" stroke-linejoin="round"><path d="M188 40c5-2 8-1 10 1 2-2 5-3 10-1v14c-5-2-8-1-10 1-2-2-5-3-10-1z"/><rect x="238" y="39" width="14" height="14" rx="2"/><path d="M243 36h12v12"/></g>' +
      ring(139) + arrow(139) + '<text x="120" y="14" text-anchor="end" fill="' + HI + '" font-size="13" font-weight="700" font-family="system-ui,sans-serif">' + lbl + '</text>';
    return '<svg class="inst-pic" viewBox="0 0 280 68" role="img" aria-label="' + esc(lbl) + '">' + body + '</svg>';
  }
  const rowPic = () => '<svg class="inst-pic" viewBox="0 0 280 44" role="img" aria-label="' + esc(L('Legg til på Hjem-skjerm', 'Add to Home Screen')) + '"><rect x="2" y="2" width="276" height="40" rx="10" fill="#2c2c2e" stroke="' + HI + '" stroke-width="3"/>' +
    '<text x="16" y="27" fill="#e8eef2" font-size="14" font-family="system-ui,sans-serif">' + esc(L('Legg til på Hjem-skjerm', 'Add to Home Screen')) + '</text>' +
    '<g fill="none" stroke="#e8eef2" stroke-width="2" stroke-linecap="round"><rect x="247" y="12" width="20" height="20" rx="5"/><path d="M257 17v10M252 22h10"/></g></svg>';
  // Jonas 15.12.2026: «spillere er naturlig kjappe å trykke noe bort som de ikke gidder å lese ... det må være intuitivt». So the card is
  // a title, three short gains with icons, and the drawings numbered 1 and 2 with a few words each; the rest is behind «Hjelp».
  const ICO = {
    bell:'<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
    full:'<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    gift:'<rect x="3" y="9" width="18" height="11" rx="1"/><path d="M12 9v11M3 13h18M12 9c-2-4-6-4-6-1s6 1 6 1c2-4 6-4 6-1s-6 1-6 1"/>'};
  const ic = k => '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICO[k] + '</svg>';
  // what the player gets: on an iPhone the notifications come only from the app (Safari's tab has no push)
  const gains = () => '<ul class="inst-gains"><li>' + ic('bell') + L('Varsel når båten trenger deg', 'Alerts when the boat needs you') + '</li><li>' + ic('full') + L('Fullskjerm og rask start', 'Full screen and quick start') + '</li><li>' + ic('gift') + L(kr(APP_GIFT) + ' i gave', kr(APP_GIFT) + ' as a gift') + '</li></ul>';
  // a drawing sits in a dashed frame marked «Safari» (Gemini 15.12.2026: the ringed «···» looked like a button in the card); a tap on it
  // says where the real button is
  const num = (n, t, pic) => '<div class="inst-do"><div class="inst-n"><i>' + n + '</i><span>' + t + '</span></div>' + (pic ? '<div class="inst-fr" data-tag="Safari">' + pic + '</div>' : '') + '</div>';
  const where = () => ipad() ? L('Knappen ligger i Safari, øverst til høyre på skjermen, ikke her i spillet.', 'The button is in Safari, at the top right of the screen, not here in the game.')
    : L('Knappen ligger i Safari, i linja nederst (eller øverst) på skjermen, ikke her i spillet.', 'The button is in Safari, in the bar at the bottom (or top) of the screen, not here in the game.');
  const steps = () => {
    if (os() === 'ios'){
      const one = ipad() ? L('Trykk <b>Del</b> øverst til høyre', 'Tap <b>Share</b> at the top right') : ios26() ? L('Trykk <b>···</b> og så <b>Del</b>', 'Tap <b>···</b> then <b>Share</b>') : L('Trykk <b>Del</b>', 'Tap <b>Share</b>');
      const alt = ipad() ? L('Ser du ikke <b>Del</b>, trykk <b>···</b> ved adressefeltet og så <b>Del</b>.', 'If you do not see <b>Share</b>, tap <b>···</b> beside the address field, then <b>Share</b>.')
        : ios26() ? L('Ser du ikke <b>···</b>, ligger <b>Del</b> rett i linja.', 'If you see no <b>···</b>, <b>Share</b> sits right in the bar.') : L('På iOS 26 ligger <b>Del</b> bak <b>···</b> ved adressefeltet.', 'On iOS 26 <b>Share</b> is behind <b>···</b> beside the address field.');
      return num(1, one, barPic()) + num(2, L('Velg <b>Legg til på Hjem-skjerm</b>', 'Choose <b>Add to Home Screen</b>'), rowPic()) +
        help('<p>' + alt + '</p><p>' + L('Finner du det ikke, kan det stå under «Mer». I en annen nettleser enn Safari ligger «Del» i menyen.', 'If it is not there, it may be under «More». In a browser other than Safari, «Share» is in its menu.') + '</p><p>' +
          L('Appen har sin egen lagring på ' + dev() + ': trykk «Logg inn» første gang du åpner den, så blir spillet ditt med.', 'On an ' + dev() + ' the app keeps its own storage: tap «Sign in» the first time you open it, and your game comes along.') + '</p>');
    }
    return num(1, L('Åpne menyen <b>⋮</b> i nettleseren', 'Open the browser menu <b>⋮</b>')) + num(2, L('Velg <b>Installer app</b>', 'Choose <b>Install app</b>')) +
      help('<p>' + L('Står det ikke der, heter det «Legg til på startskjermen». Åpne spillet fra ikonet etterpå.', 'If it is not there, it is called «Add to Home screen». Open the game from the icon afterwards.') + '</p>');
  };
  const help = h => '<details class="inst-help"><summary>' + L('Hjelp', 'Help') + '</summary>' + h + '</details>';
  const dev = () => ipad() ? 'iPad' : 'iPhone';
  const TITLE = () => L('Bruk spillet som app', 'Play the game as an app');
  const H2 = () => '<h2>' + TITLE() + '</h2>';
  // an iPhone guest: «Registrer meg» first, then the steps (the card comes again once back from the registration)
  const regText = () => L('Registrer deg først, så blir spillet ditt med inn i appen.', 'Register first, so your game comes along into the app.');
  function reg(src){ ev1('install_reg', {src}); keep({reg:1}); const m = document.getElementById('modal'); if (m) m.hidden = true; if (typeof guestRegister === 'function') guestRegister(false); }
  function wire(src){
    const b = document.getElementById('instGo'); if (b) b.onclick = () => go('modal');
    const r = document.getElementById('instReg'); if (r) r.onclick = () => reg(src || 'modal');
    const l = document.getElementById('instLater'); if (l) l.onclick = () => { ev1('install_later', {n:st().n || 0, reg:regFirst() ? 1 : 0}); document.getElementById('modal').hidden = true; };
  }
  // the body: the gains, then registering (an iPhone guest), one tap (the browser's dialog) or the numbered drawings
  const body = () => gains() + (regFirst() ? '<p class="inst-reg">' + regText() + '</p>' : ev ? '' : steps());
  const btn = (later) => '<div class="btns">' + later + (regFirst() ? '<button class="btn primary" id="instReg">' + L('Registrer meg', 'Register') + '</button>'
    : ev ? '<button class="btn primary" id="instGo">' + L('Installer appen', 'Install the app') + '</button>' : '<button class="btn primary" data-close>' + L('Jeg gjør det nå', 'I\'ll do it now') + '</button>') + '</div>';
  function ask(src){
    if (!can()) return false;
    const n = st().n || 0; keep({n:n + 1, t:Date.now()});
    modal('<div class="ob inst">' + H2() + body() + btn('<button class="btn" id="instLater">' + L('Senere', 'Later') + '</button>') + '</div>');
    wire();
    ev1('install_ask', {src, n:n + 1, dialog:!!ev, reg:regFirst() ? 1 : 0});
    return true;
  }
  // the install button: the browser's dialog when it has one, else the steps (an iPhone guest: registering first)
  async function go(src){
    ev1('install_go', {src, dialog:!!ev, reg:regFirst() ? 1 : 0});
    if (regFirst() || !ev){ modal('<div class="ob inst">' + H2() + body() + btn('<button class="btn" id="instLater">' + L('Senere', 'Later') + '</button>') + '</div>'); wire(src); return; }
    const m = document.getElementById('modal'); if (m && m.querySelector('.ob.inst')) m.hidden = true;
    try { ev.prompt(); const r = await ev.userChoice; if (r && r.outcome === 'accepted') keep({done:1}); ev1('install_choice', {src, ok:r && r.outcome === 'accepted' ? 1 : 0}); } catch (e){}
    ev = null;
  }
  // the card in Settings
  function card(){
    if (!can()) return '';
    return '<div class="ph-card inst"><h4>' + TITLE() + '</h4>' + body() +
      (regFirst() ? '<button class="ph-btn p" data-pa="installGo" data-src="settings">' + L('Registrer meg', 'Register') + '</button>'
        : ev ? '<button class="ph-btn p" data-pa="installGo" data-src="settings">' + L('Installer appen', 'Install the app') + '</button>' : '') + '</div>';
  }
  // the card on the phone's home screen, among «Nå», from the first session (a tap: the dialog or the steps)
  function homeCard(){
    if (!can()) return '';
    return '<button class="ph-now r1 ph-inst" data-pa="installGo" data-src="home"><span>' + L('Bruk spillet som app', 'Play it as an app') + '</span><b>' + L('Installer appen · få ' + kr(APP_GIFT), 'Install the app · get ' + kr(APP_GIFT)) + ' ›</b></button>';
  }
  // the first start from the icon: counted once per device, and APP_GIFT kr once per game (S.appGift) when the screen is free
  function appStart(){
    if (!standalone()) return;
    if (!st().app){ keep({app:1, done:1}); ev1('install_app', {}); }
    const iv = setInterval(() => {
      if (S.appGift){ clearInterval(iv); return; }
      if (typeof tutOn === 'function' && tutOn()) return;
      if (typeof booting === 'function' && booting()) return;
      const m = document.getElementById('modal'); if (m && !m.hidden) return;
      clearInterval(iv); S.appGift = 1;
      book('annet', APP_GIFT, 'Velkommen til appen', 'Welcome to the app');
      ev1('install_gift', {kr:APP_GIFT});
      toast(L('Takk for at du spiller fra appen! ' + kr(APP_GIFT) + ' er satt inn på konto.', 'Thanks for playing from the app! ' + kr(APP_GIFT) + ' has been paid into your account.'), 6000);
      try { save(); } catch (e){}
    }, 5000);
  }
  // after the first landing, when the screen is free and the registration card (a guest's) has had its turn; three times at most, two days apart.
  // Back from registering from the card (an iPhone guest): asked again at once, with the steps this time
  function start(){
    appStart();
    if (!can()) return;
    const back = !!st().reg && !regFirst(); if (back) keep({reg:0});
    const iv = setInterval(() => {
      if (!can()){ clearInterval(iv); return; }
      const s = st(); if ((s.n || 0) >= 3 && !back){ clearInterval(iv); return; }
      if (typeof tutOn === 'function' && tutOn()) return;
      if (!back && (S.landN || 0) < 1 && (S.opens || 0) < 2) return;
      if (!back && s.t && Date.now() - s.t < 2 * 864e5) { clearInterval(iv); return; }
      if (!back && typeof isGuest === 'function' && isGuest() && !(S.regAsk > 0)) return;
      const m = document.getElementById('modal'); if (m && !m.hidden) return;
      const ph = document.getElementById('phone'); if (ph && !ph.hidden) return;
      ask(back ? 'reg' : 'auto'); clearInterval(iv);
    }, back ? 3000 : 20000);
  }
  return {can, card, homeCard, ask, go, start, standalone};
})();

// ================= a new build is out: «Oppdater nå» (Jonas 06.11.2026: «Varsel ved oppdatering for å kjøre refresh på appen») =================
// The build's version stands in the page (<meta name="dsb-version">, build.mjs) and in version.json beside it. An open game asks for
// version.json every ten minutes and when the tab comes back, and when it differs a bar comes at the top with «Oppdater nå», which
// saves and loads the page again; ✕ puts it off half an hour. In the app the service worker takes over as soon as it is installed
// (sw.js skipWaiting and clients.claim), so a controllerchange on a page that had a worker says the same. Nothing reloads by itself:
// a player in the middle of a haul decides when.
// Since 17.11.2026 (Jonas: «Kan du fjerne det varselet om ny versjon som kommer opp på skjermen? Jeg kommer til å kjøre en del
// oppdateringer og vil ikke plage spillerne med varsler») a new version gives no bar: the player has it the next time the game is
// opened (the service worker still fetches it in the background). Only a map pack that is gone (force) brings the bar, since the
// page cannot load the map ahead without a reload.
const UPDATE = (() => {
  const L = (no, en) => cloudL(no, en), mine = () => (document.querySelector('meta[name=dsb-version]') || {}).content || 'dev';
  let el = null, snooze = 0, had = false, seen = null;
  // force (a map pack that is gone, 01b-mapdata.js mapStale): the page cannot load the map ahead any more, so the bar comes even when
  // it was put off; the version is then whatever the server has now
  function bar(force){
    if (force){ snooze = 0; seen = seen || 'map'; }
    if (el || Date.now() < snooze || (typeof booting === 'function' && booting())) return;
    el = document.createElement('div'); el.id = 'updBar';
    el.innerHTML = '<span>' + L('En ny versjon av spillet er klar.', 'A new version of the game is ready.') + '</span><button type="button" id="updGo">' + L('Oppdater nå', 'Update now') + '</button><button type="button" id="updX" aria-label="' + L('Senere', 'Later') + '">✕</button>';
    document.getElementById('app').appendChild(el);
    el.querySelector('#updGo').onclick = () => { try { if (typeof cloudEv === 'function') cloudEv('update_go', {from:mine(), to:seen}); } catch (e){} try { save(); } catch (e){} location.reload(); };
    el.querySelector('#updX').onclick = () => { el.remove(); el = null; snooze = Date.now() + 30 * 60e3; };
    try { if (typeof cloudEv === 'function') cloudEv('update_ask', {from:mine(), to:seen}); } catch (e){}
  }
  async function check(){
    if (mine() === 'dev' || document.hidden || Date.now() < snooze || el) return;
    try { const r = await fetch('version.json?t=' + Date.now(), {cache:'no-store'}); if (!r.ok) return; const j = await r.json(); if (j && j.v && j.v !== mine()){ seen = j.v; bar(); } } catch (e){}
  }
  // Which share of the players have the new Autonav (steg 146, core/17c-plan.js planShareTold), asked with the build's own news: as the game starts and every
  // half hour while it is looked at, so a share taken back reaches a game that is left open. No answer (no network, a server without the function): what was told before stands.
  // The place is the account's (a guest has one too), so the sign-in is waited for, two minutes at most (n: how many times five seconds), and without one nothing is asked
  async function share(n){
    if (typeof cloudRpc !== 'function' || typeof CLOUD_CFG === 'undefined' || !CLOUD_CFG || !CLOUD_CFG.supabaseUrl || document.hidden) return;
    if (CLOUD.on && !CLOUD.ready && (n || 0) < 24){ setTimeout(() => share((n || 0) + 1), 5000); return; }
    if (!CLOUD.user) return;
    try { planShareTold(await cloudRpc('autonav_share', {})); } catch (e){}
  }
  function start(){
    share(); setInterval(share, 30 * 60e3);
    // a map pack found gone while the page was starting (01b-mapdata.js mapStale): the bar was held back by booting(), so it comes now
    try { if (typeof MAPD !== 'undefined' && MAPD.stale) bar(true); } catch (e){}
    if (mine() === 'dev') return;
    // (no polling of version.json and no bar on controllerchange any more: see above)
    if ('serviceWorker' in navigator){
      navigator.serviceWorker.getRegistration().then(reg => { if (reg) setInterval(() => reg.update().catch(() => {}), 30 * 60e3); }).catch(() => {});
    }
  }
  return {start, check, bar, mine, share};
})();

// ================= the test edition's label (L1a, 10.11.2026, docs/planer/lansering-plan.md) =================
// A build with the channel test (KYST_CHANNEL=test, test.detstorebla.no) says so with a small fixed label at the top left, so a
// picture or a report from it is never taken for the game the players have. It takes no touch and lies above no button: the corner
// itself is the small plotter's (its canvas opens the chart, and its minimise button lies on the corner), so the label stands just
// to the right of the plotter while that is there, and in the corner when it is not (the loading screen, the plotter minimised).
const CHANNEL_TAG = (() => {
  const ch = typeof cloudChannel === 'function' ? cloudChannel() : '';
  let el = null;
  // (before the save is read, the address's language: the one a new game starts in, core/00b-game-site.js, steg 233)
  const lang = () => { const s = typeof cloudS === 'function' ? cloudS() : null; return s && s.lang ? s.lang : gameLang(); };
  function place(){
    if (!el) return;
    const t = lang() === 'en' ? 'Test build' : 'Testutgave'; if (el.textContent !== t) el.textContent = t;   // the language is known once the save is read
    let x = 2;
    for (const id of ['miniPlot', 'plotMin']){
      const m = document.getElementById(id), r = m && m.getClientRects().length ? m.getBoundingClientRect() : null;
      if (r && r.width > 0 && r.top < 40 && r.left < 40 && getComputedStyle(m).visibility !== 'hidden') x = Math.max(x, Math.round(r.right) + 6);
    }
    const l = 'calc(env(safe-area-inset-left,0px) + ' + x + 'px)'; if (el.dataset.l !== l){ el.dataset.l = l; el.style.left = l; }
  }
  function show(){
    if (ch !== 'test' || el) return false;
    el = document.createElement('div'); el.id = 'chTag'; el.setAttribute('aria-hidden', 'true');
    el.style.cssText = 'position:fixed;top:calc(env(safe-area-inset-top,0px) + 2px);z-index:2147483000;pointer-events:none;' +
      'padding:1px 5px;border-radius:4px;background:rgba(180,40,30,.82);color:#fff;font:700 9px/1.3 system-ui,sans-serif;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap';
    document.body.appendChild(el); place(); setInterval(place, 1000); addEventListener('resize', place);
    return true;
  }
  return {ch, show, place};
})();
try { CHANNEL_TAG.show(); } catch (e){}

// ================= the browser card on the loading screen (Jonas 03.11.2026, after tilbakemelding #107-#109) =================
// Firefox and Opera on Android drew the 3D view at 27-35 frames a second on a tablet that has 60 in Chrome, even on the lowest 3D
// level, so the browser and not the drawing held it back. Those browsers get a small card on the loading screen: the game runs
// smoothest in Chrome, or as the app installed from Chrome. Once a day at most; it stays till it is closed. Another browser keeps a
// storage of its own, so a guest is told to register first (the account brings the game along). Firefox asking for the desktop site
// on Android says Linux, so a Linux Firefox with a touch screen counts too. #brwtip in the address shows it anywhere (the tests).
const BRWTIP = (() => {
  const KEY = 'dsb_brwtip', ua = navigator.userAgent, force = /brwtip/.test(location.hash);
  const which = () => force ? 'Firefox' : /OPR\/|OPX\/|OPT\//.test(ua) && /Android/.test(ua) ? 'Opera'
    : /Firefox\//.test(ua) && (/Android/.test(ua) || (/Linux/.test(ua) && navigator.maxTouchPoints > 0)) ? 'Firefox' : null;
  const L = (no, en) => { const s = typeof cloudS === 'function' ? cloudS() : null; const lang = s && s.lang ? s.lang : gameLang(); return lang === 'en' ? en : no; };
  function show(){
    const b = which(); if (!b) return false;
    try { if (!force && Date.now() - (+localStorage.getItem(KEY) || 0) < 864e5) return false; localStorage.setItem(KEY, String(Date.now())); } catch (e){}
    const host = location.host || gameHome(gameLang()).slice(8), path = location.pathname || '/';
    const el = document.createElement('div'); el.id = 'brwTip'; el.setAttribute('role', 'dialog');
    el.innerHTML = '<b>' + L('Spillet går jevnest i Chrome', 'The game runs smoothest in Chrome') + '</b><p>' +
      L(b + ' på Android tegner 3D-bildet tregere enn Chrome, så det kan hakke. Åpne spillet i Chrome, eller installer det som app fra Chrome (menyen ⋮, «Installer app»).',
        b + ' on Android draws the 3D view more slowly than Chrome, so it may stutter. Open the game in Chrome, or install it as an app from Chrome (the ⋮ menu, «Install app»).') +
      '</p><p class="bt-n">' + L('Er du gjest, registrerer du deg først, så blir spillet med deg til Chrome.', 'If you play as a guest, register first so your game comes along to Chrome.') + '</p>' +
      '<div class="bt-b"><button type="button" class="bt-x">' + L('Lukk', 'Close') + '</button><a class="bt-go" href="intent://' + host + path + '#Intent;scheme=https;package=com.android.chrome;end">' + L('Åpne i Chrome', 'Open in Chrome') + '</a></div>';
    el.querySelector('.bt-x').onclick = () => el.remove();
    el.querySelector('.bt-go').onclick = () => { try { if (typeof cloudEv === 'function') cloudEv('brwtip_go', {b}); } catch (e){} };
    document.body.appendChild(el);
    setTimeout(() => { try { if (typeof cloudEv === 'function') cloudEv('brwtip_show', {b}); } catch (e){} }, 30000);   // once the cloud has a session
    return true;
  }
  return {show, which};
})();
try { BRWTIP.show(); } catch (e){}
