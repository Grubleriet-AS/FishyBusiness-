// ===== THE ERROR TRAP (02.11.2026; Jonas: «det viktigste er at vi klarer å fange opp så mange feil automatisk som mulig slik at vi
// slipper at brukere må rapportere alt de opplever») =====
// The first script on the page, before the fonts, the data and the game: everything that goes wrong from here on is caught, also while
// the page loads and before the sign-in, when ui/10f-cloud.js is not up yet. Until the cloud takes over (errTake sets DSB_ERRTRAP.to),
// the errors wait in DSB_ERRTRAP.q. Caught: errors thrown and not caught (window 'error'), promises rejected and not handled
// ('unhandledrejection'), files the page could not load (a script, a picture or a style: an 'error' on the element, seen in the capture
// phase), and console.error: the game's own catch blocks write there what they caught and go on (51 places on 02.11.2026), so those
// faults never stopped anything and were never seen. console.error still writes to the console as before.
(function(){
  var T = window.DSB_ERRTRAP = {q:[], to:null, busy:false};
  function put(msg, src, stack, kind){
    if (T.busy) return;   // an error while one is being handed on (the cloud's own console.error) is not caught again
    T.busy = true;
    try { if (T.to) T.to(msg, src, stack, kind); else if (T.q.length < 40) T.q.push([msg, src, stack, kind, Date.now()]); } catch (e){}
    T.busy = false;
  }
  T.put = put;
  // ===== THE TRACE (steg 139, DIAG1, 18.11.2026; Jonas: «den sirkulære loggbufferen skal fange opp de siste 8–10 abstrakte
  // tilstandsovergangene … fortsatt strengt uten fritekst fra spiller eller posisjonsdata») =====
  // A crash or a hang told nothing of what came before it (issue #124: the hangs in 3D could not be fixed for that). The last SPOR_N
  // changes of state are kept here, each [seconds since the page began, code, a number or two]: the view and the
  // phone's page and the dock's drawer (the shop, the yard, the plant), the network, the screen hidden or shown, the time away played (catchUp: ms and game minutes), the WebGL context lost
  // and back, and a button pressed (its id or action, never its text). Only codes from KODER, or «telefon:» / «dokk:» / «k:» with a short code
  // name after; anything else is kept as «?». Never what the player wrote, never where the boat is. It goes with a crash (in the pulse,
  // 10f-cloud.js aliveBeat), a hang (hangWatch, the watchdog), the severe 3D faults and the save's faults with a fixed code (cloudErr), in the error's stack.
  // FS3 (steg 260, 16.12.2026, docs/planer/feilsporing-og-samarbeid.md): the save on the device, to and from the account, the backup,
  // the import and taking an earlier game back, each started, done (ferdig) and failed (feilet); a plan laid and stopped; a haul and a
  // landing begun. So many come and go (the save every five seconds) that the trace would hold nothing else, so:
  //   - the same code with no numbers right after itself is one entry that counts: [t, code, n], t the last time (as a button pressed
  //     again and again was before);
  //   - a start told by its end (its start: the latest entry of the same work, when that is a start): «ferdig» takes its place (the
  //     start alone tells nothing more); «feilet» keeps it, so the trace shows that it began and failed;
  //   - an end that comes back takes the earlier one's place and count, with that one's start, over what came between (a save on the
  //     device), but never over an important entry: twenty saves to the account that fail are [start, feilet, 20], not sixty entries;
  //   - when the buffer is full, the oldest of the less important goes first; the important (VIKTIG: a failure, the WebGL context
  //     lost, offline, the time away played) stay, but never more than half of the buffer.
  // The codes that carry numbers (NUMK) are never counted together: their third place is a number, not how many. What each entry costs
  // and how SPOR_N was set: «Sporet» in docs/systemer/tilbakemelding-og-admin.md.
  var SPOR_N = 40, SPOR = [], ST0 = Date.now();
  var KODER = {start:1, kart:1, '3d':1, 'telefon-lukk':1, pub:1, 'pub-lukk':1, naust:1, 'naust-lukk':1, 'dokk-lukk':1,
    online:1, offline:1, skjult:1, synlig:1, catchup:1, 'gl-mistet':1, 'gl-tilbake':1, 'pub-gl-mistet':1, 'pub-gl-tilbake':1, 'naust-gl-mistet':1,
    'naust-gl-tilbake':1, 'plan-lagt':1, 'plan-avbrutt':1, 'hal-start':1, 'levering-start':1, 'autonav-start':1, 'autonav-stopp':1,
    '?':1, 'k:?':1, 'telefon:?':1, 'dokk:?':1};
  ['lagring', 'sky-lagring', 'sky-henting', 'sikkerhetskopi', 'import', 'gjenoppretting'].forEach(function(o){ KODER[o + '-start'] = KODER[o + '-ferdig'] = KODER[o + '-feilet'] = 1; });
  var DEL = /^(telefon|dokk|k):([a-zA-Z][a-zA-Z0-9_+-]{0,23})$/, END = /^(.+)-(ferdig|feilet)$/, VIKTIG = /-feilet$|gl-mistet$|^offline$|^catchup$/;
  var NUMK = {catchup:1, 'gl-mistet':1};
  function num(x){ return typeof x === 'number' && isFinite(x) ? Math.round(x) : undefined; }
  function bare(e){ return !!e && !NUMK[e[1]] && (e.length === 2 || (e.length === 3 && typeof e[2] === 'number')); }
  function cnt(e){ return e.length === 3 ? e[2] : 1; }
  // (two entries next to each other with the same code and no numbers: one, with both counts and the later time)
  function join(i){ var a = SPOR[i - 1], b = SPOR[i]; if (a && b && a[1] === b[1] && bare(a) && bare(b)){ a[0] = b[0]; a[2] = cnt(a) + cnt(b); SPOR.splice(i, 1); } }
  function cut(i){ SPOR.splice(i, 1); if (i > 0) join(i); }
  T.viktig = function(e){ return !!e && VIKTIG.test(String(e[1])); };
  T.spor = function(k, a, b){
    if (!arguments.length) return SPOR.map(function(e){ return e.slice(); });
    try {
      k = String(k); if (!KODER[k] && !DEL.test(k)) k = /^(telefon|dokk|k):/.test(k) ? k.split(':')[0] + ':?' : '?';
      var t = Math.round((Date.now() - ST0) / 100) / 10, e = [t, k], na = num(a), nb = num(b), c = 1, m = END.exec(k), i, j, n;
      if (na !== undefined) e.push(na); if (nb !== undefined){ if (na === undefined) e.push(null); e.push(nb); }
      if (m && e.length === 2){
        // (its start: the latest entry of the same work, when that is a start; a save to the account can take seconds, and the player
        // does other things meanwhile)
        var s = m[1] + '-start', si = -1;
        for (i = SPOR.length - 1; i >= 0; i--){ var ki = SPOR[i][1]; if (ki === s || ki === m[1] + '-ferdig' || ki === m[1] + '-feilet'){ if (ki === s) si = i; break; } }
        if (si >= 0 && m[2] === 'ferdig'){ cut(si); si = -1; }
        n = SPOR.length;
        for (j = (si >= 0 ? si : n) - 1; j >= 0 && j >= n - 5; j--){
          // (its start first, without joining: else the newest start, next after the old failure, would be joined with it and go too)
          if (SPOR[j][1] === k && bare(SPOR[j])){ if (j > 0 && SPOR[j - 1][1] === s){ SPOR.splice(j - 1, 1); j--; } c += cnt(SPOR[j]); cut(j); break; }
          if (VIKTIG.test(SPOR[j][1])) break;
        }
      }
      var l = SPOR[SPOR.length - 1];
      if (e.length === 2 && l && l[1] === k && bare(l)){ l[0] = t; l[2] = cnt(l) + c; return; }
      if (c > 1) e.push(c);
      SPOR.push(e);
      while (SPOR.length > SPOR_N){
        var v = 0, o = -1;
        for (i = 0; i < SPOR.length; i++){ if (VIKTIG.test(SPOR[i][1])) v++; else if (o < 0) o = i; }
        SPOR.splice(o < 0 || v * 2 > SPOR_N ? 0 : o, 1);
      }
    } catch (x){}
  };
  T.spor.n = SPOR_N;
  T.spor('start');
  addEventListener('online', function(){ T.spor('online'); });
  addEventListener('offline', function(){ T.spor('offline'); });
  document.addEventListener('visibilitychange', function(){ T.spor(document.hidden ? 'skjult' : 'synlig'); });
  // a button pressed: its data-spor, data-pa (the phone), data-act (the panels), data-dk (the dock's buttons) or id, never what it
  // says; a field to write in is never read (pointerup only, nothing of the keys). (The drawer's tabs, data-pg, are «dokk:<side>».)
  addEventListener('pointerup', function(e){
    try {
      var el = e.target && e.target.closest ? e.target.closest('[data-spor],[data-pa],[data-act],[data-dk],button,[role=button]') : null;
      if (!el || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) || el.isContentEditable) return;
      var c = el.getAttribute('data-spor') || el.getAttribute('data-pa') || el.getAttribute('data-act') || el.getAttribute('data-dk') || el.id || '?';
      T.spor('k:' + c);
    } catch (x){}
  }, true);
  // a script a browser extension put into the page (klynge:9010219f, 09.12.2026: «e is not iterable» from chrome-extension://…/base.js,
  // Windows only, 71 times) throws and lets its promises fall on the page's window as if it were the game: when every place in the
  // stack is an extension's (or, with no place, the file is), it is not the game's and is left out, as for the CSP below. A stack
  // with one place of the page's own, or none at all, is still the game's.
  var EXT = /^[a-z-]*extension:\/\//i, URL_AT = /[a-z][a-z0-9+.-]*:\/\/[^\s)]+/ig;
  function extOnly(stack, file){
    var us = String(stack || '').match(URL_AT) || [];
    if (!us.length) return EXT.test(String(file || ''));
    for (var i = 0; i < us.length; i++) if (!EXT.test(us[i])) return false;
    return true;
  }
  addEventListener('error', function(e){
    var t = e.target;
    if (t && t !== window && t.tagName){   // a file the page could not load: what and from where, without its query
      var u = String(t.src || t.href || t.currentSrc || '').split(/[?#]/)[0];
      if (u) put('resource: ' + t.tagName.toLowerCase() + ' ' + u.slice(0, 160), 'resource', '', 'resource');
      return;
    }
    try { if (extOnly(e.error && e.error.stack, e.filename)) return; } catch (x){}
    put(e.message || 'error', (e.filename || '') + ':' + (e.lineno || '') + ':' + (e.colno || ''), e.error && e.error.stack, e.error ? 'throw' : 'error');
  }, true);
  addEventListener('unhandledrejection', function(e){
    var r = e.reason;
    try { if (r && extOnly(r.stack, '')) return; } catch (x){}
    // the dark-mode extension Dark Reader (Safari on iOS and the Mac too) rejects its own picture loads with a bare string and no stack
    // («Unable to load image data:image/svg+xml;base64,…», the logo; klynge:74be896e, 19.12.2026); the game never rejects with it
    if (typeof r === 'string' && r.indexOf('Unable to load image ') === 0) return;
    put(r && r.message ? (r.name && r.name !== 'Error' ? r.name + ': ' : '') + r.message : String(r), 'promise', r && r.stack, 'promise');
  });
  // something the page's Content-Security-Policy stopped (L1e, 11.11.2026, build.mjs CSP_OF): the policy is made from what a first
  // trip, the phone, the plotter and three places along the coast do, so a thing that happens rarely (a worker, a blob: address, a
  // sound) may be stopped at a player's and nowhere else. It is told here: which directive, and what was stopped (an address without
  // its query, or «inline», «eval»). What a browser extension put into the page is not the game's and is left out, and so is what a
  // script an app's own browser put in on the page's line 1 asked for (klynge:16329545, 14.12.2026: on iOS connect.facebook.net/…/pcm.js
  // from «https://detstorebla.no/:1:339»; the game has nothing on line 1, see foreign() below; PAGE is set before any event comes), and what a
  // user script asked for (klynge:a7a4444c, 25.12.2026: an inline script from «user-script:1:80670»; the game has no such file).
  addEventListener('securitypolicyviolation', function(e){
    var b = String(e.blockedURI || ''), f = String(e.sourceFile || '');
    if (/^[a-z-]*extension/i.test(b) || /^([a-z-]*extension|user-script(:|$))/i.test(f)) return;
    if (PAGE && e.lineNumber === 1 && f.split(/[?#]/)[0] === PAGE) return;
    put('csp: ' + (e.effectiveDirective || e.violatedDirective || '') + ' ' + b.split(/[?#]/)[0].slice(0, 160), f.split(/[?#]/)[0] + ':' + (e.lineNumber || '') + ':' + (e.columnNumber || ''), '', 'csp');
  });
  // console.warn too, but only when it is handed an Error: the catches that go on after a fault (the missions, the coast guard, the
  // plan's builder, a 3D layer that falls back) write it there; a warning in words alone is a note, not a fault
  var cw = console.warn;
  console.warn = function(){
    cw.apply(console, arguments);
    if (T.busy) return;
    try {
      var err = null, parts = [];
      for (var i = 0; i < arguments.length; i++){ var a = arguments[i]; if (a instanceof Error && !err) err = a; parts.push(a instanceof Error ? String(a) : typeof a === 'string' ? a : ''); }
      if (err) put(parts.join(' ').trim(), 'warn', err.stack, 'warn');
    } catch (e){}
  };
  // a script an app or the browser put into the page (on iOS an app's own browser; klynge:c889025a, 05.12.2026) runs as if it were on
  // the page's first line, where the game has nothing (line 1 is <!doctype html>): a console.error whose every place is there is not
  // the game's and is left out, as the extensions are for the CSP above
  var PAGE = ''; try { PAGE = String(location.href).split(/[?#]/)[0]; } catch (e){}
  function foreign(stack){
    var ls = String(stack || '').split('\n').filter(function(l){ return /\S/.test(l); });
    return !!PAGE && ls.length > 0 && ls.every(function(l){ var m = /(?:@|\bat\s+(?:.*\()?)(\S+?):1:\d+\)?\s*$/.exec(l); return !!m && m[1].split(/[?#]/)[0] === PAGE; });
  }
  var ce = console.error;
  console.error = function(){
    ce.apply(console, arguments);
    if (T.busy) return;
    try {
      var parts = [], err = null;
      for (var i = 0; i < arguments.length; i++){
        var a = arguments[i];
        if (a instanceof Error){ if (!err) err = a; parts.push(String(a)); }
        else if (typeof a === 'string') parts.push(a);
        else { try { parts.push(JSON.stringify(a).slice(0, 200)); } catch (e){ parts.push(String(a)); } }
      }
      // with no Error, where console.error was called from: the stack of a new one (its first line is this function)
      var st = err ? err.stack : String(new Error('console.error').stack || '').split('\n').slice(2).join('\n');
      if (foreign(st)) return;
      put(parts.join(' '), 'console', st, 'console');
    } catch (e){}
  };
})();
