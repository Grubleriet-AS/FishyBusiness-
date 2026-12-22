// Romjula 2026 (Jonas 21.12.2026, docs/planer/romjul.md; steg 270): the calendar's window and card, the starter pack's and the
// Christmas edition's cards, and what the server says about them (tilbud_state, jul_luke: supabase/migrations/20261221150000_romjul.sql).
// The data and the pure functions are in core/03t-tilbud.js.
//
// The server is the truth: which hatches the account has opened, and whether it can buy the starter pack (an account that has never
// paid). Until it has answered, neither the calendar nor the starter pack shows, and the Christmas edition does not take the place of
// Sjøværspakken; a server from before the migration answers 404 and nothing of this shows at all. Where there is no cloud (the
// tests, the artifact) the game keeps the hatches on the device and gives the gifts itself, as the shop does (ui/10i-shop.js srvOnly).
// Nothing here is shared with other players.
const TILBUD = {srv:null, start:null, luker:[], at:0, asking:null, busy:false, vist:null};
const JUL_KEY = 'kyst_jul_luker', JUL_SETT = 'kyst_jul_sett';
const tilbudL = (no, en) => S.lang === 'en' ? en : no;
// may the offers show here? With the cloud: when the server has answered. Without it: where the game gives things itself (not on the
// game's own sites with the cloud off, where nothing new is won)
function tilbudOk(){ return CLOUD.on ? TILBUD.srv === true && !!CLOUD.user : !pubHost(); }
// the server asked: at the start, every ten minutes while the page is seen, and after a hatch or a purchase
function tilbudAsk(){
  if (!CLOUD.on || !CLOUD.user || TILBUD.srv === false) return Promise.resolve(null);
  if (TILBUD.asking) return TILBUD.asking;
  return TILBUD.asking = cloudRpc('tilbud_state', {}).then(r => {
    if (!r || r.v !== 1 || !Array.isArray(r.luker)) return null;
    const was = JSON.stringify([TILBUD.srv, TILBUD.start, TILBUD.luker]);
    TILBUD.srv = true; TILBUD.start = r.start === true; TILBUD.luker = r.luker.slice(); TILBUD.at = Date.now();
    if (JSON.stringify([TILBUD.srv, TILBUD.start, TILBUD.luker]) !== was && typeof PHONE !== 'undefined' && PHONE.isOpen()) PHONE.render();
    return r;
  }).catch(e => { if (/ 404$/.test(String(e && e.message))) TILBUD.srv = false; return null; }).finally(() => { TILBUD.asking = null; });
}
// ---- the starter pack and the Christmas edition ----
// is the starter pack offered to this player? An account the server says has never paid, where the shop is open; in a test with no
// cloud only when the test has put it on (TILBUD.start), so the tests' Kaiboden is as before
function startOn(){ return shopMode() !== 'off' && TILBUD.start === true && tilbudOk(); }
// is the Christmas edition sold now (and Sjøværspakken's card hidden)?
function julPakkeOn(){ return packOn(PACKS.jul, worldNow()) && shopMode() !== 'off' && tilbudOk(); }
const TILBUD_PIC = {start:'startpakke', jul:'julpakke'};
// the big card of an offer in Kaiboden (as the packs' hero card, ui/phone/01-haill-fiske-service.js): what is saved is reckoned from
// the real prices of the parts (tilbudWorth), the condition or the last day stands on the card before the purchase, and the bonus of
// the Christmas edition is a line of its own
function tilbudKort(key, pend){
  const P = PACKS[key], L = tilbudL, worth = tilbudWorth(P), live = shopMode() === 'live', pic = icHas(TILBUD_PIC[key]) ? TILBUD_PIC[key] : 'pakke';
  const txt = key === 'start' ? L('Turbotrim og Skippertak i 8 timer, 2 haill og én «Ferdig nå» på verftet. Dobbel fart og uthvilt mannskap på hele flåten.', 'Turbo tune and Skippertak for 8 hours, 2 luck and one «Done now» at the yard. Double speed and rested crews on the whole fleet.')
    : L((P.haill - P.bonus) + ' haill, Turbotrim og Skippertak i 24 timer. Alt du trenger for en lang økt på feltet.', (P.haill - P.bonus) + ' luck, Turbo tune and Skippertak for 24 hours. All you need for a long run on the grounds.');
  return '<div class="kbs-hero tilbud ' + key + '"><span class="kbs-hpic">' + kbPic(pic) + '</span><div>' +
    '<span class="kbs-tag hero">' + L('Spar ' + tilbudSave(P) + ' %', 'Save ' + tilbudSave(P) + ' %') + '</span><h4>' + L(P.no, P.en) + '</h4>' +
    // (the condition right under the name, before the content and the button: seen before the purchase)
    (P.first ? '<p class="kbs-til">' + L('Tilbud på første kjøp, én gang per konto', 'An offer on your first purchase, once per account') + '</p>' : '') + '<p>' + txt + '</p>' +
    // (the bonus as a line of its own, with the sum, so nobody wonders whether it is in the four: «5 haill i alt»)
    (P.bonus ? '<p class="kbs-bonus">' + L('+' + P.bonus + ' haill i julegave: ' + P.haill + ' haill i alt', '+' + P.bonus + ' luck as a Christmas gift: ' + P.haill + ' luck in all') + '</p>' : '') +
    '<p class="ph-note">' + L('Koster ellers: ', 'Costs otherwise: ') + fmt(worth, 0) + ' kr</p>' +
    (P.first ? '' : '<p class="kbs-til">' + L('Selges til og med ' + P.day[0], 'On sale through ' + P.day[1]) + '</p>') +
    '</div><button class="ph-btn p kbs-buy" data-pa="kbbuy" data-k="pk_' + key + '">' + (live ? L('Kjøp · ', 'Buy · ') + realKr(P.nok) : shopLabel(P.nok)) + '</button></div>' +
    // (the line of consent right under this card's own button, not only at the foot of the shop: seen before the tap)
    shopFine().replace('shop-fine', 'shop-fine tilbud-fine') + (pend || '');
}
// the starter pack beside «Ferdig nå» at the yard: the pack has the yard done now in it, so it finishes the job at once too
function startVerft(){
  if (!startOn()) return ''; const P = PACKS.start, L = tilbudL;
  return '<div class="start-rad"><button class="ph-btn p start-y" data-pa="kbbuy" data-k="pk_start">' + L(P.no + ' med «Ferdig nå»', P.en + ' with «Done now»') + ' · ' + (shopMode() === 'live' ? realKr(P.nok) : shopLabel(P.nok)) + '</button>' +
    '<span class="js-k">' + L('Tilbud på første kjøp: «Ferdig nå» med én gang, og Turbotrim og Skippertak i 8 timer og 2 haill i tillegg. Koster ellers ' + tilbudWorth(P) + ' kr.', 'An offer on your first purchase: «Done now» at once, with Turbo tune and Skippertak for 8 hours and 2 luck as well. Costs ' + tilbudWorth(P) + ' kr otherwise.') + '</span></div>';
}
// one quiet line on the hop's card: where the pack is, and that the hop is not in it. Bought in Kaiboden, never here
function startHopp(){
  if (!startOn()) return ''; const P = PACKS.start, L = tilbudL;
  return '<p class="note start-hop">' + L('Første kjøp? ', 'Your first purchase? ') + '<a href="#" id="startSe">' + L(P.no + ' til ', P.en + ' at ') + realKr(P.nok) + '</a>' +
    L(' har Turbotrim og Skippertak i 8 timer, 2 haill og én «Ferdig nå». Den inneholder ikke hoppet.', ' has Turbo tune and Skippertak for 8 hours, 2 luck and one «Done now». The hop is not in it.') + '</p>';
}
function startHoppBind(){ const a = document.getElementById('startSe'); if (a) a.onclick = e => { e.preventDefault(); document.getElementById('modal').hidden = true; if (typeof cloudEv === 'function') cloudEv('shop_view', {pg:'start_hopp'}); PHONE.open('trim'); }; }   // (the shop's tab itself: «kaiboden» opens the app used last, and that is «Mine» for one with haill in store outside the calendar's days)
// ---- the calendar ----
function julApnet(){ if (CLOUD.on) return TILBUD.luker; try { const a = JSON.parse(localStorage.getItem(JUL_KEY) || '[]'); return Array.isArray(a) ? a : []; } catch (e){ return []; } }
const julIdag = () => julOn(worldNow()) ? julLuke(julDag(worldNow())) : null;
// today's hatch, when it is there and not opened (the gold dot on the Kaiboden button, the window at the start)
function julVenter(){ const l = tilbudOk() ? julIdag() : null; return l && !julApnet().includes(l.d) ? l : null; }
// should Kaiboden open on the shop's first tab, where the calendar stands? While the calendar runs
function julForst(){ return tilbudOk() && !!julIdag(); }
const julDato = (d, lang) => { const t = new Date(d + 'T12:00:00Z'), dn = t.getUTCDate(), m = t.getUTCMonth();
  return lang === 'en' ? dn + (m === 11 ? ' Dec' : ' Jan') : dn + '.' + (m + 1) + '.'; };
// ---- the Christmas flag (steg 271): the account's when JUL.flagg hatches are opened. The server counts and gives it (an entitlement,
// supabase/migrations/20261222100000_juleflagg.sql), and the game hears of it with what the account owns: shop_state's owned at the
// claim after a hatch, tm_hello's at the start. Nothing of it is saved with the game: with no cloud it is the player's when the
// calendar's own hatches say so (julFlaggLokal, asked by the paint shop's owned) ----
const julFlaggLokal = k => k === 'julflagg' && !CLOUD.on && !julFlagg(julApnet(), julDag(worldNow())).mangler;
let JULPIC = null; const julFlaggPic = () => { if (!JULPIC){ const cv = document.createElement('canvas'); cv.width = 264; cv.height = 120; flagCanvas(cv, 'JUL', 'nisse'); JULPIC = cv.toDataURL(); } return JULPIC; };
const julFlaggHar = () => typeof PAINT !== 'undefined' && PAINT.owned('julflagg');
// the calendar's line about the flag: yours, how many hatches are missing, or nothing when the days left cannot give it
function julFlaggLinje(ap, d){
  const L = tilbudL, F = julFlagg(ap, d), har = julFlaggHar(); let t = '';
  if (har) t = L('Juleflagget er ditt. Du heiser det i Malerverkstedet på verftet.', 'The Christmas flag is yours. You hoist it in the paint shop at the yard.');
  else if (!F.mangler) t = L('Du har åpnet ' + JUL.flagg + ' luker: juleflagget er på vei til Malerverkstedet.', 'You have opened ' + JUL.flagg + ' hatches: the Christmas flag is on its way to the paint shop.');
  else if (F.kan) t = L('Åpne ' + JUL.flagg + ' luker, så er juleflagget ditt: en nisse som henger i flaggstanga på båten, og som de andre på sjøen ser. ' + (F.mangler === 1 ? 'Du mangler én luke.' : 'Du mangler ' + F.mangler + ' luker.'),
    'Open ' + JUL.flagg + ' hatches and the Christmas flag is yours: a nisse who hangs on your boat\'s flagpole, and whom the others at sea see. ' + (F.mangler === 1 ? 'One hatch to go.' : F.mangler + ' hatches to go.'));
  return t ? '<p class="jul-flagg' + (har ? ' har' : '') + '"><img alt="" src="' + julFlaggPic() + '"><span>' + t + '</span></p>' : '';
}
// said when the hatch just opened made the flag the account's (julApne: not hers before it, hers after): in Meldinger, and a line on
// the screen. Nothing is stored for it: an account that has the flag already is told by the calendar's card and the paint shop
function julFlaggSi(){
  msg(gameName(S.lang), 'Du har åpnet ' + JUL.flagg + ' luker i romjulskalenderen, og juleflagget er ditt. Det er en nisse som holder seg fast i flaggstanga. Du heiser den i Malerverkstedet på verftet, på alle båtene dine, og de andre på sjøen ser den.',
    'You have opened ' + JUL.flagg + ' hatches in the Christmas calendar, and the Christmas flag is yours. It is a nisse holding on to the flagpole. You hoist him in the paint shop at the yard, on all your boats, and the others at sea see him.');
  toast(tilbudL('Juleflagget er ditt! Du finner det i Malerverkstedet.', 'The Christmas flag is yours! You find it in the paint shop.'));
}
// today's hatch opened: the server gives the gift and the shop delivers it with its own confirmation («En gave fra Det Store Blå»,
// shopClaim); with no cloud the game gives it itself. A guest is asked to register
async function julApne(){
  const l = julVenter(); if (!l || TILBUD.busy) return;
  if (typeof isGuest === 'function' && isGuest()){ guestAsk('jul'); return; }
  const L = tilbudL, draw = () => { if (typeof PHONE !== 'undefined' && PHONE.isOpen()) PHONE.render(); };
  const har0 = julFlaggHar();
  if (!CLOUD.on){
    const a = julApnet(); a.push(l.d); try { localStorage.setItem(JUL_KEY, JSON.stringify(a)); } catch (e){}
    SHOP.rc = []; shopGive({id:'jul' + l.d, product:l.p, data:Object.assign({comp:true, jul:l.d}, l.gi)}); save();
    if (SHOP.rc.length) shopThanks(SHOP.rc); if (!har0 && julFlaggHar()) julFlaggSi(); draw(); return; }
  TILBUD.busy = true; draw();
  try { const r = await cloudRpc('jul_luke', {});
    if (r && r.ok){ if (!TILBUD.luker.includes(r.dag)) TILBUD.luker.push(r.dag); if (typeof cloudEv === 'function') cloudEv('jul_luke', {d:r.dag}); await shopClaim(); if (!har0 && julFlaggHar()) julFlaggSi(); }
    else if (r && r.why === 'open'){ if (!TILBUD.luker.includes(l.d)) TILBUD.luker.push(l.d); toast(L('Dagens luke er alt åpnet.', 'Today\'s hatch is opened already.')); tilbudAsk(); }
    else if (r && r.why === 'guest') guestAsk('jul');
    else { toast(L('Luka kan ikke åpnes akkurat nå.', 'The hatch cannot be opened just now.')); tilbudAsk(); } }
  catch (e){ toast(L('Fikk ikke åpnet luka. Sjekk nettet og prøv igjen.', 'Could not open the hatch. Check the network and try again.')); }
  finally { TILBUD.busy = false; draw(); }
}
// the card at the top of Kaiboden: the nine hatches, those opened ticked off, today's with the day's line and the button
function julKort(){
  if (!tilbudOk() || !julIdag()) return '';
  const L = tilbudL, en = S.lang === 'en', ap = julApnet(), idag = julIdag(), n = JUL.luker.filter(l => ap.includes(l.d)).length, open = ap.includes(idag.d);
  const cell = l => { const is = l.d === idag.d, got = ap.includes(l.d), past = l.d < idag.d;
    return '<div class="jul-l' + (got ? ' apen' : is ? ' idag' : past ? ' gatt' : '') + '"' + (got ? ' title="' + L(l.no, l.en).replace(/"/g, '') + '"' : is && !TILBUD.busy ? ' data-pa="julopen" role="button"' : '') + '><b>' + julDato(l.d, S.lang) + '</b><span>' + (got ? '\u2713' : is ? L('I dag', 'Today') : past ? '\u2013' : '?') + '</span></div>'; };
  return '<div class="jul-kort"><h4>' + L('Romjulskalenderen', 'The Christmas calendar') + '</h4>' +
    '<p class="ph-note">' + L('En gratis luke hver dag til og med fredag 1.1. Du har åpnet ' + n + ' av ' + JUL.luker.length + '.', 'A free hatch every day through Friday 1 Jan. You have opened ' + n + ' of ' + JUL.luker.length + '.') + '</p>' +
    '<div class="jul-row">' + JUL.luker.map(cell).join('') + '</div>' + julFlaggLinje(ap, idag.d) +
    (open ? '<p class="jul-do">' + L('Dagens luke er åpnet: ' + idag.no + '. ', 'Today\'s hatch is opened: ' + idag.en + '. ') + (idag.d < JUL.luker[JUL.luker.length - 1].d ? L('Ny luke i morgen.', 'A new hatch tomorrow.') : '') + '</p>'
      : '<p class="jul-do">' + (en ? idag.doEn : idag.doNo) + '</p><button class="ph-btn p jul-go" data-pa="julopen"' + (TILBUD.busy ? ' disabled' : '') + '>' + L('Åpne dagens luke', 'Open today\'s hatch') + '</button>') + '</div>';
}
// the window, once per date on this device, when the game is open: it waits for another window and for the first trip's guide, as the
// shop's confirmation does (shopThanks), and is not shown again that day whatever is answered: the card in Kaiboden is there
function julVindu(){
  const l = julVenter(); if (!l || TILBUD.vist === l.d) return;
  try { if (localStorage.getItem(JUL_SETT) === l.d){ TILBUD.vist = l.d; return; } } catch (e){}
  const m = document.getElementById('modal'); if (!m || !m.hidden || (typeof tutOn === 'function' && tutOn()) || !S.intro) return;   // (asked again at the next tick)
  TILBUD.vist = l.d; try { localStorage.setItem(JUL_SETT, l.d); } catch (e){}
  const L = tilbudL, i = JUL.luker.indexOf(l) + 1;
  modal('<div class="ob julv"><p class="reg-from">' + gameName(S.lang) + '</p><h2>' + L('Romjulskalenderen', 'The Christmas calendar') + '</h2>' +
    '<p class="julv-n">' + L('Luke ' + i + ' av ' + JUL.luker.length + ' · ' + julDato(l.d, 'no'), 'Hatch ' + i + ' of ' + JUL.luker.length + ' · ' + julDato(l.d, 'en')) + '</p>' +
    '<p>' + (S.lang === 'en' ? l.doEn : l.doNo) + '</p>' +
    '<p class="note">' + L('En gratis luke hver dag til og med fredag 1.1. Kalenderen står øverst i Kaiboden.', 'A free hatch every day through Friday 1 Jan. The calendar stands at the top of Kaiboden.') +
      (!julFlaggHar() && julFlagg(julApnet(), l.d).kan ? L(' Åpner du ' + JUL.flagg + ' luker, er juleflagget ditt.', ' Open ' + JUL.flagg + ' hatches and the Christmas flag is yours.') : '') + '</p>' +
    '<div class="btns"><button class="btn" data-close>' + L('Senere', 'Later') + '</button><button class="btn primary" id="julGo">' + L('Åpne luka', 'Open the hatch') + '</button></div></div>');
  if (typeof cloudEv === 'function') cloudEv('shop_view', {pg:'jul_vindu'});
  document.getElementById('julGo').onclick = () => { m.hidden = true; julApne(); };
}
// the clock of it all: the server asked when the account is there and then every ten minutes, and the window tried every few seconds
// (the date changes at midnight with the game open)
function tilbudTick(){
  if (typeof S === 'undefined' || !S || !S.boat) return;
  if (CLOUD.on && CLOUD.user && TILBUD.srv !== false && Date.now() - TILBUD.at > 10 * 60000 && document.visibilityState === 'visible'){ TILBUD.at = Date.now() - 10 * 60000 + 20000; tilbudAsk(); }   // (a failed ask is tried again in 20 s)
  julVindu();
}
setInterval(tilbudTick, 4000);
