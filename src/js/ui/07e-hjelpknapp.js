// ===== «?» i hver meny (steg 244, OV5 i docs/planer/handbok-oppslagsverk.md, sak #629; Magnus 14.12.2026) =====
// Every phone app and every drawer page has a «?» in its head. It is active when a handbook page (src/handbok/, ui/07d-oppslag.js)
// names the menu in its field «flater», and opens that page; otherwise it is greyed out, and a tap says there is no page yet. The two
// taps are counted apart (hjelp {s, a} and hjelp_mangler {s}), so the menus players want explained show before their pages exist
// (Magnus: «grey it out if a wiki does not yet exist, and maybe even track that as a separate analytics»). The pages are fetched the
// first time a «?» is drawn, not at the start; the buttons on screen change when they come.
const HJQ = (() => {
  const UTEN = ['handbok', 'admin'];   // (Håndboka would point at itself; the admin is not a player's menu)
  // the surfaces without a head (OV8, steg 249): the strip with its card and the whole box, the chart plotter, the deck log and the two
  // rooms in 3D. Their «?» stands beside the surface's own close button (flateKnapp, feste); the build reads this list with APPS and DRAWER
  const FLATER = ['stripa', 'kartplotter', 'dekksdagbok', 'naust', 'pub'];
  let ventet = false;
  const L = (no, en) => S.lang === 'en' ? en : no;
  const flate = s => String(s || '').split(':')[0];
  // a menu that gets a «?»: a phone app (app: the title bar knows it is one, ui/phone/06-render.js shell) or a drawer page
  const har = (s, app) => { const k = flate(s); return !!k && !UTEN.includes(k) && (!!app || PHONE.DRAWER.has(k) || FLATER.includes(k)); };
  const klar = () => typeof OPPSLAG !== 'undefined' && OPPSLAG.klar();
  // grey: the pages are here and none names this menu (while they come, or when they did not, it is not known, and the «?» is not grey)
  const graa = s => klar() && !side(s);
  // the page that names this menu, or null (also while the pages are not here yet)
  function side(s){
    if (typeof OPPSLAG === 'undefined' || !OPPSLAG.klar()) return null;
    const k = flate(s), p = OPPSLAG.finn('').find(x => Array.isArray(x.flater) && x.flater.includes(k));
    return p ? p.id : null;
  }
  // the «?» buttons on screen, set to what is known now
  function oppdater(){
    for (const b of document.querySelectorAll('.hj-q[data-hjs]')){ const m = graa(b.dataset.hjs); b.classList.toggle('mangler', m); b.setAttribute('aria-label', etikett(m)); }
    for (const b of document.querySelectorAll('.hj-why[data-hjid]')) b.classList.toggle('mangler', klar() && !OPPSLAG.side(b.dataset.hjid));   // («Hvorfor?», OV5)
  }
  const etikett = mangler => L('Hjelp om denne menyen', 'Help on this menu') + (mangler ? L(' (ingen side ennå)', ' (no page yet)') : '');
  // the pages asked for once, the first time a «?» is drawn; after a failed fetch only a tap asks again (medSider), not every redraw
  function hent(){
    if (ventet || typeof OPPSLAG === 'undefined' || OPPSLAG.klar() || OPPSLAG.feilet()) return;
    ventet = true; OPPSLAG.hent().then(() => { ventet = false; oppdater(); });
  }
  // the «?» for a phone app's title bar ('' for a menu without one)
  function knapp(s, app){
    if (!har(s, app)) return ''; hent();
    const k = flate(s), m = graa(k);
    return '<button type="button" class="hj-q' + (m ? ' mangler' : '') + '" data-pa="hjq" data-hjs="' + k + '" aria-label="' + etikett(m) + '">?</button>';
  }
  function ev(k, d){ if (typeof cloudEv === 'function') cloudEv(k, d); }
  // with the pages here: f(). A tap fetches them when they are not (again, after a failed fetch); when they still do not come, it says
  // so, and is not counted as a menu without a page
  function medSider(f){
    if (klar()) return f();
    if (typeof OPPSLAG === 'undefined') return;
    OPPSLAG.hent().then(() => { oppdater(); if (klar()) f(); else toast(L('Håndboka kom ikke fram. Prøv igjen når du har nett.', 'The handbook did not come. Try again when you are online.')); });
  }
  function mangler(s){ ev('hjelp_mangler', {s:flate(s)}); toast(L('Det finnes ingen side i Håndboka om dette ennå.', 'There is no handbook page about this yet.')); }
  // opens a page in the handbook from a menu, with ‹ back to the menu. The one place that knows how; OV2's new app changes it here.
  // lukk: opened from outside the phone (the chart, a toast, the drawer), so ‹ closes the phone and the player is where he was (OV5)
  function apne(id, lukk){ HBUI.side = id; HBUI.sideQ = lukk ? 'lukk' : true; PHONE.open('handbok'); }
  // a tap on a phone app's «?» (with the pages still coming: only while the player is still in that app when they come)
  function trykk(s){ const k = flate(s); medSider(() => { if (!PHONE.isOpen() || flate(PHONE.app) !== k) return; const id = side(k); if (!id) return mangler(k); ev('hjelp', {s:k, a:id}); apne(id); }); }

  // ---- the surfaces without a head (OV8, steg 249). The «?» for one of FLATER ('' for anything else): the same button as a menu's,
  // marked data-hjf, so the one tap below opens its page whatever surface it stands on. The pages are fetched when the surface opens,
  // as a menu's are, but not for the status box (lat): it is drawn from the start, and the handbook (230 KB) is no part of the start; its
  // «?» is not grey until they have come, and a tap fetches them
  function flateKnapp(s, lat){
    const k = flate(s); if (!FLATER.includes(k)) return ''; if (!lat) hent();
    const m = graa(k);
    return '<button type="button" class="hj-q hj-f' + (m ? ' mangler' : '') + '" data-hjs="' + k + '" data-hjf aria-label="' + etikett(m) + '">?</button>';
  }
  // the «?» set anew just before el (the surface's own close button), for a surface whose head is markup of its own: the deck log, the plotter, the rooms
  function feste(el, s){
    if (!el || !el.parentNode) return; const o = el.parentNode.querySelector(':scope > [data-hjf]'); if (o) o.remove();
    el.insertAdjacentHTML('beforebegin', flateKnapp(s));
  }
  // a tap: the page in Håndboka over the surface, and ‹ closes the phone so the player is where he was (with the pages still coming: only
  // while the surface's «?» is still on screen when they come; the box draws its own anew while they come, so the surface's, not the one tapped)
  const paSkjerm = k => [...document.querySelectorAll('.hj-f[data-hjs="' + k + '"]')].some(x => x.getClientRects().length);
  function trykkFlate(b){
    const k = flate(b.dataset.hjs);
    medSider(() => { if (!paSkjerm(k)) return; const id = side(k); if (!id) return mangler(k); ev('hjelp', {s:k, a:id}); apne(id, true); });
  }
  // (capture, before the card's, the room's and the book's own taps: the button belongs to none of them)
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.hj-q[data-hjf]'); if (!b) return;
    e.stopPropagation(); e.preventDefault(); trykkFlate(b);
  }, true);

  // ---- «Hvorfor?» by the refusals and the deductions, and «Les mer» in Ordboka (OV5, steg 244, 14.12.2026; docs/planer/handbok-oppslagsverk.md,
  // «Hvorfor? (OV5)» in docs/systemer/opning-og-veiledning.md). Where the game says no or takes something off, one tap opens the page that
  // explains it (Jonas 14.12.2026, the goal's point 6: «hvert nei og hvert trekk lenker til forklaringen»). The places and their pages
  // stand here and only here: the build stops a page that is not there (tools/handbok/sider.mjs henvisninger), as it stops a menu's.
  // A tap is counted as Magnus' «?» is, hjelp {s:'hvorfor:<place>', a:page} or {s:'ord:<word>', a:page}, so OV7 can show which are used.
  const HVORFOR = {autonav:'autonav-nei', drift:'driftsplanen-stopper', kvotefull:'kvota-er-full', inndratt:'inndratt', levering:'levere-fisken', bolge:'vaeret-og-bolgene'};
  // the button: grey while the pages are here and none has that id (as the «?»); tekst for another word than «Hvorfor?» (Ordboka's «Les mer»)
  function lenke(s, id, tekst, cls){
    if (!id || !/^[a-z0-9-]+$/.test(id)) return ''; hent();
    const m = klar() && !OPPSLAG.side(id), t = tekst || L('Hvorfor?', 'Why?');
    return '<button type="button" class="hj-why' + (m ? ' mangler' : '') + (cls ? ' ' + cls : '') + '" data-hjs="' + String(s).replace(/[^\p{L}\p{N} :-]/gu, '') + '" data-hjid="' + id + '">' + t + '</button>';
  }
  const hvorfor = (sted, cls) => lenke('hvorfor:' + sted, HVORFOR[sted], null, cls);
  // (none for the word on the page that is open: a page of the handbook is marked by Ordboka too, and «kvote» on «torskekvoten» pointed at itself)
  const iBoka = () => typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'handbok';
  const lesMer = (ord, id) => iBoka() && HBUI.side === id ? '' : lenke('ord:' + ord, id, L('Les mer ›', 'Read more ›'), 'hj-mer');
  // a refusal said in a toast (Autonav in the chart plotter, the plant): the toast with «Hvorfor?» in it, as «Svar» in toastAsk
  // (ui/10-rod-acts.js): #toast.act lets it be pressed while it shows; the next toast writes its text over the button
  let tw = null;
  function toastHvorfor(msg, sted){
    toast(msg, 8000); const el = document.getElementById('toast'); if (!el || !el.classList.contains('on') || el.textContent !== msg) return;
    if (!tw){ tw = new MutationObserver(() => { if (!el.querySelector('.tst-btn')) el.classList.remove('act'); }); tw.observe(el, {childList:true}); }
    el.insertAdjacentHTML('beforeend', hvorfor(sted, 'tst-btn')); el.classList.add('act');
  }
  function apneLenke(s, id){
    medSider(() => {
      if (!OPPSLAG.side(id)){ ev('hjelp_mangler', {s}); toast(L('Det finnes ingen side i Håndboka om dette ennå.', 'There is no handbook page about this yet.')); return; }
      ev('hjelp', {s, a:id});
      // (from a word on a page of the handbook: the page opened on top of it, so ‹ goes back to the page read; HJQ.apne would start over)
      if (iBoka()){ HBUI.aapne(id); PHONE.render(); return; }
      apne(id, !PHONE.isOpen());
    });
  }
  // (capture, before the phone's, the drawer's and the chart's own taps: the button belongs to none of them)
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.hj-why[data-hjid]'); if (!b) return;
    e.stopPropagation(); e.preventDefault(); if (b.closest('#toast')) toastClear();
    apneLenke(b.dataset.hjs, b.dataset.hjid);
  }, true);
  return {har, side, graa, knapp, trykk, flateKnapp, feste, FLATER, medSider, mangler, ev, oppdater, hent, etikett, flate, apne, HVORFOR, hvorfor, lesMer, toastHvorfor};
})();
