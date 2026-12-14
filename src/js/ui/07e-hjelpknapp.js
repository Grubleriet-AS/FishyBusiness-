// ===== «?» i hver meny (steg 244, OV5 i docs/planer/handbok-oppslagsverk.md, sak #629; Magnus 14.12.2026) =====
// Every phone app and every drawer page has a «?» in its head. It is active when a handbook page (src/handbok/, ui/07d-oppslag.js)
// names the menu in its field «flater», and opens that page; otherwise it is greyed out, and a tap says there is no page yet. The two
// taps are counted apart (hjelp {s, a} and hjelp_mangler {s}), so the menus players want explained show before their pages exist
// (Magnus: «grey it out if a wiki does not yet exist, and maybe even track that as a separate analytics»). The pages are fetched the
// first time a «?» is drawn, not at the start; the buttons on screen change when they come.
const HJQ = (() => {
  const UTEN = ['handbok', 'admin'];   // (Håndboka would point at itself; the admin is not a player's menu)
  let ventet = false;
  const L = (no, en) => S.lang === 'en' ? en : no;
  const flate = s => String(s || '').split(':')[0];
  // a menu that gets a «?»: a phone app (app: the title bar knows it is one, ui/phone/06-render.js shell) or a drawer page
  const har = (s, app) => { const k = flate(s); return !!k && !UTEN.includes(k) && (!!app || PHONE.DRAWER.has(k)); };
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
  // opens a page in the handbook from a menu, with ‹ back to the menu. The one place that knows how; OV2's new app changes it here
  function apne(id){ HBUI.side = id; HBUI.sideQ = true; PHONE.open('handbok'); }
  // a tap on a phone app's «?» (with the pages still coming: only while the player is still in that app when they come)
  function trykk(s){ const k = flate(s); medSider(() => { if (!PHONE.isOpen() || flate(PHONE.app) !== k) return; const id = side(k); if (!id) return mangler(k); ev('hjelp', {s:k, a:id}); apne(id); }); }
  return {har, side, graa, knapp, trykk, medSider, mangler, ev, oppdater, hent, etikett, flate};
})();
