  // D5: where the big phone stands on a tablet, and how wide it is. It leaves the status box and the small chart in sight: beside them
  // lying down, under them standing (the stylesheet reads --ph-hr and --ph-hb). When that would leave it less than 620 x 640, it takes
  // the screen instead (.ph-full) rather than lie half over the box: this is the one place that rule is. The home screen and the apps
  // follow the surface's own width, not the screen's: two columns from 640 px (.ph-w2), what matters now beside the apps from 880
  // (.ph-wide). Measured when it opens, when the screen turns, and when the box changes size or place. Nothing is done in a phone
  const BIGMQ = window.matchMedia('(min-width:561px) and (min-height:521px)');
  function place(){
    if (!BIGMQ.matches) return;
    let r = 0, b = 0;
    for (const id of ['hud', 'miniPlot', 'gps3d']){ const e = $(id); if (!e || e.hidden) continue;
      const q = e.getBoundingClientRect(), c = getComputedStyle(e); if (!q.width || !q.height || c.display === 'none' || c.visibility === 'hidden') continue;
      if (q.left < innerWidth / 2) r = Math.max(r, q.right); if (q.top < innerHeight / 2) b = Math.max(b, q.bottom); }
    const land = innerWidth > innerHeight, hr = land && innerWidth - r - 26 >= 620 ? Math.round(r) : 0, hb = !land && innerHeight - b - 28 >= 640 ? Math.round(b) : 0;
    const set = (k, v) => { if (el.style.getPropertyValue(k) !== v) el.style.setProperty(k, v); };
    set('--ph-hr', hr + 'px'); set('--ph-hb', hb + 'px'); el.classList.toggle('ph-full', land ? r > 0 && !hr : b > 0 && !hb);
    const w = el.getBoundingClientRect().width, w2 = el.classList.contains('ph-w2'); el.classList.toggle('ph-w2', w >= 640); el.classList.toggle('ph-wide', w >= 880);
    if (w2 !== el.classList.contains('ph-w2')) pairCards();
  }
  // (the box settles a moment after the screen has changed size, and grows, shrinks and moves with what the boat does and with the
  // body's classes: measured again then)
  window.addEventListener('resize', () => { if (isOpen){ place(); setTimeout(() => { if (isOpen) place(); }, 400); } });
  if (typeof ResizeObserver === 'function'){ const ro = new ResizeObserver(() => { if (isOpen) place(); }); for (const id of ['hud', 'miniPlot', 'gps3d']) if ($(id)) ro.observe($(id)); }
  if (typeof MutationObserver === 'function') new MutationObserver(() => { if (isOpen) place(); }).observe(document.body, {attributes:true, attributeFilter:['class']});
  let PSPOR = null;   // (steg 139: the page last put in the trace, errtrap.js DSB_ERRTRAP.spor)
  function show(on, a){ const was = isOpen, from = app; isOpen = on; if (!on && was){ PSPOR = null; try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('telefon-lukk'); } catch (e){} } if (a === 'kaiboden') a = kbFirst();
    if (a && a.indexOf(':') > 0){ sub[a.slice(0, a.indexOf(':'))] = a.slice(a.indexOf(':') + 1); a = a.slice(0, a.indexOf(':')); }   // ('innst:grafikk': the app on that tab)
    if (KBT.includes(a)){ const iv = haillStock(S.haillInv, S.haillSrv, S.haillUsed); sub.kaiboden = a === 'haill' && (iv.haill || iv.luksus || iv.takk) ? 'mine' : 'boost'; }   /* (Kaiboden in one window: «Bruk haill» opens what is in store) */ if (a) app = a === 'admin' && !adminOk() ? 'home' : a; else if (on && !was) app = 'home'; /* a closed phone opens on the home screen, not on the last app */ if (on && !was) navHist.length = 0; else if (on && app !== from && !(KBT.includes(app) && KBT.includes(from))) navPush(from); document.body.classList.toggle('ph-on', !!on); if (on) place();   /* (D5: the big phone on a tablet is a surface of its own, and the dock is hidden under it; the stylesheet reads this) */ if (on){ el.hidden = false; void el.offsetWidth; el.classList.remove('off'); render(); } else { el.classList.add('off'); setTimeout(() => { if (!isOpen) el.hidden = true; }, 300); } }
  function status(){
    const H = (S.t + liveFrac()) / 60, bars = S.boat.status === 'port' ? 4 : coverage(S.boat.pos);
    tEl.textContent = hm(H);
    nEl.innerHTML = '<span>' + (bars ? 'Kystnett' : L('Ingen dekning', 'No service')) + '</span><span class="bars">' + [4, 6, 8, 10].map((h, i) => '<i style="height:' + h + 'px" class="' + (i < bars ? '' : 'off') + '"></i>').join('') + '</span><span class="bat"></span>';
  }
  // live bits of the home screen are updated in place, so icons never move under a finger
  function tickHome(){
    jobTick();   // (FN1: the work on the boat counts down in the phone and in the drawer, ui/phone/01-haill-fiske-service.js)
    if (!isOpen || app !== 'home') return; const H = S.t / 60, q = c => view.querySelector(c);
    const a = q('.ph-clock'), d = q('.ph-date'), w1 = q('.w1'), w2 = q('.w2'); if (!a) return;
    a.textContent = hm(H); d.textContent = dayStr(H); w1.textContent = dirName(windDir(H)) + ' ' + fmt(windAt(H), 0) + ' m/s · ' + fmt(Math.round(airTemp(H)) || 0, 0) + ' °C'; w2.textContent = kr(S.cash);
  }
  let shown = '', shownHtml = '';
  // D5, after Jonas saw it on the tablet (13.11.2026: «mye luft i mellom mange av boksene», «symmetrien og plassutnyttelsen er på en måte
  // dårlig», «det fremstår litt rotete»): the cards in rows, not in two free columns that left a hole beside a short card and one card
  // alone before every heading. Two cards share a row only when they are about as tall (the shorter at least 60 % of the taller), and
  // then they are as tall as each other; a card alone, or beside one much taller, takes the whole row. Measured at half width each time
  // the page is drawn and when the surface changes width. The pages that are read keep one column (the stylesheet)
  function pairCards(){
    for (const e of view.querySelectorAll('.ph-half')) e.classList.remove('ph-half');
    if (!isOpen || !el.classList.contains('ph-w2')) return;
    const runs = [];
    for (const c of view.querySelectorAll('.ph-appv > .ph-c')){
      let run = [];
      for (const x of [...c.children].flatMap(x => x.classList.contains('ph-c') ? [...x.children] : [x])){
        if (x.matches('.ph-card, .gd-row') && x.getClientRects().length) run.push(x); else { if (run.length > 1) runs.push(run); run = []; } }
      if (run.length > 1) runs.push(run);
    }
    if (!runs.length) return;
    view.classList.add('ph-meas'); for (const r of runs) for (const x of r) x.classList.add('ph-half');
    const hs = runs.map(r => r.map(x => x.getBoundingClientRect().height)); view.classList.remove('ph-meas');
    runs.forEach((r, k) => { const h = hs[k]; let i = 0;
      while (i < r.length){ if (i + 1 < r.length && Math.min(h[i], h[i + 1]) >= 0.6 * Math.max(h[i], h[i + 1])) i += 2; else r[i++].classList.remove('ph-half'); } });
  }
  // A link deep in the handbook or fish guide opens the new card at its heading. Going back restores the
  // previous page's scroll. A different month on the same card keeps its position.
  let pageWay = [];
  function pageKey(){
    if (app === 'handbok' && typeof HBUI !== 'undefined') return '|' + (HBUI.side || HBUI.vis || '');
    if (app === 'guide' && typeof GUIDE !== 'undefined'){
      const {tab, sp, g} = GUIDE.st;
      return '|' + tab + '|' + (g || '') + '|' + (sp || '');
    }
    return '';
  }
  function pageTop(key){
    if ((app !== 'handbok' && app !== 'guide') || !String(shown).startsWith(app + '|')){ pageWay = []; return 0; }
    const was = pageWay[pageWay.length - 1];
    if (was && was[0] === key){ pageWay.pop(); return was[1]; }
    if (app === 'guide' && !GUIDE.st.sp && !GUIDE.st.g) pageWay = [];
    else pageWay.push([shown, view.scrollTop]);
    return 0;
  }
  // quiet: an answer from the server in the background (the lag, the friends): the page is written again only when it would come out
  // different (issue #1085: every answer wrote the whole app again, with the word pass and the cards measured, a field's scroll and an
  // open <details> lost). A tap draws in full, as before: a click handler may have changed the page by hand and wants it drawn anew
  function render(quiet){ status(); setBadge(); if (!isOpen) return; if (app !== PSPOR){ PSPOR = app; try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('telefon:' + String(app).split(':')[0]); } catch (e){} } if (app === 'patch' && S.settings.patchSeen !== PATCH[0][0]){ S.settings.patchLast = S.settings.patchSeen; S.settings.patchSeen = PATCH[0][0]; } const key = app + '|' + (sub[app] || '') + pageKey(), html = app === 'home' ? home() : shell(app); if (quiet && key === shown && html === shownHtml) return; const y = key === shown ? view.scrollTop : pageTop(key); view.innerHTML = shownHtml = html; if (app !== 'home'){ ordbok(view); jobTick(view, true); } pairCards(); shown = key; view.scrollTop = y; }
  // every page by name: the phone apps, and the pages that open in the dock's drawer instead (DRAWER)
  const PAGES = () => ({profil:() => PROF.page(), social:fellesskap, vaer, post, salg, kvote, regler, redning, rederi, meld, haill:kbShopFrom('haill'), skip:kbShopFrom('skip'), kaiboden:kbShop, logg, merker, naustp:() => NOTEBOOK.page(), sesong:() => SEASONAPP.page(), guide:() => GUIDE.page(), folk:() => FRIENDS.page(), lag:() => LAG2.page(), gbook:() => GBOOK.page(), trim:kbShopFrom('trim'), patch, handbok:() => HBUI.page(), tilbake:() => FEEDBACK.page(), innst, admin,
    ordl, rigg, arbeid:() => WORK.page() + PLAN2UI.line(), drift:() => PLAN2UI.page(), fiske, service, nett, fartoy:() => fartoy('marked'), maler:() => PAINT.page(), utstyr:() => utstyr('verft'), utstyrb:() => utstyr('butikk'), redskap, mannskap, bors, bank, verksted, havn, last, lever, is:isApp, agn, oppdrag, beholdning});
  // the pages that open in the phone without being an app on the home screen: their name, the bar's colour and the icon (D5: the bar said
  // «naustp» and «gbook», and the naust's list had lost its paper when the notebook's page changed name from «notat»)
  const PAGE_HEAD = {naustp:['naustp', 'Naustet', 'The boathouse', '#7a5a2c', 'notat'], gbook:['gbook', 'Gjesteboka', 'The guest book', '#8a5a2b', 'notat'], logg:['logg', 'Logg', 'Log', '#28507f', 'logg']};
  function shell(a){ const kb = KBT.includes(a); if (kb) kbLast = a; const h = kb ? 'kaiboden' : a, d = APPS.find(x => x[0] === h) || PAGE_HEAD[a] || [a, a, a, '#28507f'], f = jobPage(a, PAGES()[a]); return '<div class="ph-appv' + (a === 'post' || a === 'naustp' ? ' ph-paper' : '') + '" data-app="' + a + '" data-sub="' + (sub[a] || '') + '"><div class="ph-top" style="background:' + d[3] + '"><span class="ic">' + (IC[d[4] || h] || '') + '</span>' + L(d[1], d[2]) + (typeof HJQ !== 'undefined' ? HJQ.knapp(h, APPS.some(x => x[0] === h)) : '') + '</div>' + (kb ? kbTabs(a) : '') + (SEL_APPS.includes(a) ? selRow() + withSel(f) : f()) + '</div>'; }
  // a page for the drawer, and an action tapped there: it runs as if that page were the open app, and says which page shows next
  // (FN1: the pages that make jobs, and Om bord, have the work on the boat at the top, for the boat the page is about: inside withSel)
  const jobPage = (a, f) => { const me = S.cur; return f && JOB_PAGES.includes(a) ? () => jobStrip(me) + f() : f; };   // (me: the boat you are aboard, before withSel binds the chosen one)
  function page(a){ const f = jobPage(a, PAGES()[a]); return f ? (SEL_APPS.includes(a) ? selRow() + withSel(f) : f()) : ''; }
  function dact(cur, a, d){
    const keep = app; let done; app = cur;
    try { done = SEL_APPS.includes(app) && !NAV.has(a) ? withSel(() => act0(a, d)) : act0(a, d); } finally { cur = app; app = keep; }
    if (done){ save(); renderHud(); renderClock(); panelDirty = true; render(); }
    return cur;
  }
  // --- Trim: more speed for the boat you are aboard for a while (core BOOSTS; Jonas 05.10.2026: sold for real money, the time in game
  // hours, one at a time); a test without payment until the shop is in, diesel engines only
  const TRIM_SELL = {pump:['En rask start: +50 % fart i et helt døgn. Du er tidligere ute på feltet og tidligere inne med fersk fisk.', 'A quick start: +50% speed for a whole day. Out on the grounds sooner, and in sooner with fresh fish.'],
    ic:['+75 % fart i to døgn. Rekk flere turer før været snur, og lever mens prisen er god.', '+75% speed for two days. Fit in more trips before the weather turns, and land while the price is good.'],
    turbo:['Dobbel fart i tre døgn! Nå de fjerne feltene og vær hjemme før de andre.', 'Double speed for three days! Reach the far grounds and be home before the others.']};
  function trim(){
    const b = S.boat, V = VESSELS[b.type], on = trimOn(b), h = ['<div class="ph-c">'], hrs = x => fmt(x, 0) + L(' timer', ' hours');
    h.push('<div class="ph-card"><h4>«' + S.boatName + '» · ' + V.name[S.lang] + '</h4>' + kv(L('Toppfart', 'Top speed'), fmt(BOAT.vmax, 1) + ' kn') + kv(L('Med lasten og skroget nå', 'With the load and hull now'), fmt(speedCap(0.3), 1) + ' kn') +
      (on ? kv(L('På nå', 'On now'), '<b>' + on[S.lang] + ' +' + Math.round((on.x - 1) * 100) + ' %</b>') + kv(L('Går ut om', 'Ends in'), hrs(trimLeft(b))) : '') + '</div>');
    // (on every boat, also one with an outboard: Jonas 11.11.2026, core canBoost)
    for (const [k, B] of Object.entries(BOOSTS)){ const v1 = trimVmax(k);   // (the sum with the propeller and the engine, OPP3: what the trim gives)
      h.push('<div class="ph-card haillc">' + kbPic(k) + '<h4>' + B[S.lang] + ' · +' + Math.round((B.x - 1) * 100) + ' % ' + L('fart', 'speed') + (k === 'turbo' ? kbBest() : '') + '</h4><p>' + TRIM_SELL[k][S.lang === 'en' ? 1 : 0] + '</p>' +
        kv(L('Toppfart med den', 'Top speed with it'), '<b>' + fmt(v1, 1) + ' kn</b>') + kv(L('Varer', 'Lasts'), hrs(B.h)) + (shopMode() !== 'live' ? kv(L('Pris', 'Price'), realKr(B.nok)) : '') +   // live, the buy button shows the price (tilbakemelding #17)
        // (the same kind adds its hours; another takes the place and the rest of the one on, asked first: trimPend, 14-act.js)
        (!on ? '' : on === B ? '<p class="ph-note">' + L('Legger ' + B.h + ' timer til den som er på: ' + hrs(trimLeft(b) + B.h) + ' i alt.', 'Adds ' + B.h + ' hours to the one on: ' + hrs(trimLeft(b) + B.h) + ' in all.') + '</p>'
          : '<p class="ph-note' + (trimPend === k ? ' bad' : '') + '">' + L('Erstatter ' + on.no.toLowerCase() + ', som har ' + hrs(trimLeft(b)) + ' igjen.' + (trimPend === k ? ' Den tida faller bort. Trykk «Kjøp» igjen for å bytte.' : ''), 'Replaces the ' + on.en.toLowerCase() + ', which has ' + hrs(trimLeft(b)) + ' left.' + (trimPend === k ? ' That time is lost. Tap «Buy» again to switch.' : '')) + '</p>') +
        '<button class="ph-btn p" data-pa="trimbuy" data-k="' + k + '">' + shopLabel(B.nok) + '</button>' + (trimPend === k ? '<button class="ph-btn alt" data-pa="trim0">' + L('Avbryt', 'Cancel') + '</button>' : '') + shopFine() + '</div>'); }
    h.push('<p class="ph-note">' + L('Trim gjelder båten du er om bord i. Tida er spilltid: 24 timer i spillet er ' + fmt(24 / GAME_RATE, 0) + ' timer i virkeligheten. Mer fart bruker mer diesel.',
      'Tuning goes with the boat you are aboard. The time is game time: 24 hours in the game is ' + fmt(24 / GAME_RATE, 0) + ' hours in real life. More speed burns more diesel.') + '</p></div>');
    return h.join('');
  }
  // --- Skippertak (core/15-energy.js SKIP): an energy drink for real money only, for you and the crews of the whole fleet
  const SKIP_SELL = {light:['En boks og et døgn uten hvile. Du og mannskapet holder dere uthvilt hele døgnet, også på driftsplanen.', 'One can and a day without rest. You and the crew stay rested all day, on the operations plan too.'],
    std:['To døgn i strekk. Rekk flere turer mens fisken står, uten å gå inn for å hvile.', 'Two days on end. Fit in more trips while the fish are there, without going in to rest.'],
    max:['Fire døgn uten hvile for hele flåten. Driftsplanene går døgnet rundt.', 'Four days without rest for the whole fleet. The operations plans run round the clock.']};
  function skipApp(){
    const h = ['<div class="ph-c">'], hrs = x => x >= 48 ? fmt(x / 24, 1) + L(' døgn', ' days') : fmt(x, 0) + L(' timer', ' hours'), nv = (S.fleet || []).length || 1;
    if (skipOn()){ const X = SKIP[S.skip.k] || SKIP.std, tot = (S.skip.until - S.skip.t0) / 60;
      h.push('<div class="ph-card haillc"><h4>' + X[S.lang] + ' ' + L('virker', 'is working') + '</h4>' + kv(L('Går ut om', 'Ends in'), hrs(skipLeft())) + '<div class="qbar"><i style="width:' + (skipLeft() / Math.max(1, tot) * 100).toFixed(0) + '%;background:#2f8f5b"></i></div>' +
        kv(L('Gjelder', 'For'), nv > 1 ? L('deg og mannskapet på ' + nv + ' båter', 'you and the crews of ' + nv + ' boats') : L('deg og mannskapet', 'you and the crew')) + '</div>'); }
    else h.push('<div class="ph-card"><h4>' + L('Skippertak', 'Skippertak') + '</h4>' + kv(L('Din energi', 'Your energy'), energyOff() ? L('av', 'off') : asleep() ? L('sover', 'asleep') : fmt(S.energy == null ? 100 : S.energy) + ' %') +
      '<p class="ph-note">' + L('Energidrikken som holder deg og mannskapet på hele flåten uthvilt. Ingen hvile på rorbua, og driftsplanen går uten å vente på at mannskapet blir uthvilt.', 'The energy drink that keeps you and the crews of the whole fleet rested. No rest at the rorbu, and the operations plan goes on without waiting for the crew to rest.') + '</p></div>');
    for (const [k, X] of Object.entries(SKIP)){
      h.push('<div class="ph-card haillc">' + kbPic('sk_' + k) + '<h4>' + X[S.lang] + (X.best ? kbBest() : '') + '</h4><p>' + SKIP_SELL[k][S.lang === 'en' ? 1 : 0] + '</p>' + kv(L('Varer', 'Lasts'), hrs(X.h)) + (shopMode() !== 'live' ? kv(L('Pris', 'Price'), realKr(X.nok)) : '') +
        (skipOn() ? '<p class="ph-note">' + L('Legges til tida du har igjen.', 'Added to the time you have left.') + '</p>' : '') +
        '<button class="ph-btn p" data-pa="skipbuy" data-k="' + k + '">' + shopLabel(X.nok) + '</button>' + shopFine() + '</div>'); }
    h.push('<p class="ph-note">' + L('Skippertak gjelder deg og mannskapet på alle båtene i flåten. Tida er spilltid, og den går også når spillet er lukket: 24 timer i spillet er ' + fmt(24 / GAME_RATE, 0) + ' timer i virkeligheten. Når den går ut, er alle uthvilt. Hvile i naustet og på rorbuene er gratis som før.',
      'Skippertak goes for you and the crews of every boat in the fleet. The time is game time, and it runs while the game is closed too: 24 hours in the game is ' + fmt(24 / GAME_RATE, 0) + ' hours in real life. When it runs out, everyone is rested. Rest in the boathouse and at the rorbuer is free as before.') + '</p></div>');
    return h.join('');
  }
