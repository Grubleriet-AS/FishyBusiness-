// ---------- Fiskarlag 2, FL1: the fiskarlag the players found themselves (steg 198; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:
// «det må være synlig og enkelt å starte, feks med en egen app i telefonen»; supabase/migrations/20261207200000_lag2.sql) ----------
// The Fiskarlag app on the phone. Without a lag: the invitations to you, the lags you can join (the ones that land where you land
// first) with one tap, and «Stift et lag» with a name and a colour. In a lag: the lag with who is at sea now, the ones who ask for a
// place (the formann and the board answer), the settings, and the members with their rank. The formann makes the board (three at the
// most), hands the lag over and takes a member out; the board invites and takes a member out. A lag has no harbour, no pennant and no
// logo (Jonas 07.12.2026): a name and one colour. The lag's name stands on the AIS card of a player's boat, with «Bli med», «Søk om
// plass» or «Inviter til laget», and the Venner app invites a friend. Guests and players without the cloud get a line on how to sign
// in; a database without the functions (404) is left alone. The old harbour club in the pub (ui/09c-pubsoc.js) goes on as it was
// until the lag's week comes (FL4).
// Fetched when the app opens and every other minute while it is open, else every ten minutes (an invitation is heard then).
const LAG2 = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, esc = v => String(v == null ? '' : v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const cloudOn = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user && !(typeof isGuest === 'function' && isGuest());
  // the twelve colours a lag can have (lag2.col): far apart, and readable as a dot on the phone's cards in both palettes
  const COLS = ['#1f6f8c', '#b8402f', '#2e7d4f', '#c9971c', '#5a4fa3', '#d0672f', '#12909c', '#8a5a2b', '#b5227a', '#4a5560', '#6a8f1f', '#0f4c81'];
  const CAP = 30, OF_TTL = 300000;
  const G = {d:null, at:0, busy:false, off:false, tab:'lag', find:null, findAt:0, findBusy:false, findAgain:false, q:'', col:0, sel:null, arm:null, armAt:0, set:false, of:{}, ofAt:{}, ofBusy:false, sent:{},
    draft:{lgName:'', lgNew:'', lgQ:''}};
  const ARM_MS = 8000;   // a second tap (leave, hand over, take out) must come within this
  const held = () => typeof TAB !== 'undefined' && (TAB.held || TAB.lost || TAB.wait);   // (a page that does not have the game sends nothing)
  const RANK = [['Medlem', 'Member'], ['Styret', 'Board'], ['Formann', 'Chair']];
  const nm = m => m.user ? peerName(m.user) : L('Ukjent spiller', 'Unknown player');
  const full = n => 'Fiskarlaget ' + n;   // (the name stands the same in both languages)
  const lag = () => G.d && G.d.lag || null, rank = () => lag() ? G.d.rank || 0 : -1;
  const col = c => COLS[c >= 0 && c < COLS.length ? c : 0];
  const dot = c => '<i class="lg-dot" style="background:' + col(c) + '"></i>';
  const regTxt = r => r && typeof LANDSDEL !== 'undefined' && LANDSDEL[r] ? L(LANDSDEL[r][0], LANDSDEL[r][1]) : '';
  const btn = (a, label, cls, extra) => '<button class="ph-btn' + (cls ? ' ' + cls : '') + '" data-pa="' + a + '"' + (extra || '') + '>' + label + '</button>';
  const appOpen = () => typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'lag';
  // what is typed in the app's three fields is kept across a redraw (the page is drawn again when the server answers), and the page is
  // not drawn under a field being typed in. A tap on a button lets go of the field first (blurField): on a phone the field keeps the
  // focus after a tap, and the page would stand as it was after the lag was founded (the kontroll 07.12.2026)
  const FIELDS = ['lgName', 'lgNew', 'lgQ'];
  function keep(){ for (const id of FIELDS){ const el = document.getElementById(id); if (el) G.draft[id] = el.value; } }
  function blurField(){ const ae = document.activeElement; if (ae && FIELDS.includes(ae.id)){ keep(); ae.blur(); } }
  function rerender(){
    const ae = document.activeElement;
    if (appOpen() && !(ae && FIELDS.includes(ae.id))){ keep(); PHONE.render(); }
  }
  function fetch(force){
    if (!cloudOn() || held() || G.busy || G.off || (!force && Date.now() - G.at < (appOpen() ? 120000 : 600000))) return;
    G.busy = true;
    cloudRpc('lag2_get', {}).then(d => { G.d = d && typeof d === 'object' ? d : {lag:null, inv:[], asked:[]}; G.at = Date.now(); news(); rerender(); })
      .catch(e => { G.at = Date.now(); if (/ 404$/.test(e.message)) G.off = true; rerender(); })
      .finally(() => { G.busy = false; });
  }
  function findFetch(force){
    if (!cloudOn() || held() || G.off) return;
    if (G.findBusy){ if (force) G.findAgain = true; return; }   // (a search while the last one is on its way is asked when that one is back)
    if (!force && G.find && Date.now() - G.findAt < 120000) return;
    G.findBusy = true; const q = G.q;
    cloudRpc('lag2_find', {p_q:q || null}).then(r => { if (q === G.q){ G.find = Array.isArray(r) ? r : []; G.findErr = false; } G.findAt = Date.now(); })
      .catch(() => { if (q === G.q){ G.find = G.find || []; G.findErr = true; } G.findAt = Date.now(); })
      .finally(() => { G.findBusy = false; if (G.findAgain || q !== G.q){ G.findAgain = false; findFetch(true); } else rerender(); });
  }
  // what is heard for the first time goes to the messages, once each (kept in the save): that the fiskarlag are here, an invitation
  // to you, and (for the formann and the board) a player who asks for a place
  function news(){
    const d = G.d; if (!d || d.guest) return;
    const seen = S.lgSeen || (S.lgSeen = {});
    if (!seen.hint){ seen.hint = 1;
      if (!d.lag){ if (typeof appUnlock === 'function') appUnlock('lag');
        msg('Fiskarlag', 'Kysten har fått fiskarlag som spillerne stifter selv. Finn et lag, eller stift ditt eget, i Fiskarlag-appen på telefonen.', 'The coast has fishing clubs (fiskarlag) founded by the players themselves. Find one, or found your own, in the Fiskarlag app on the phone.'); } }
    for (const r of (d.inv || [])) if (!seen['i' + r.id]){ seen['i' + r.id] = 1; if (typeof appUnlock === 'function') appUnlock('lag');
      const n = peerName(r.name); msg('Fiskarlag', full(n) + ' vil ha deg med. Svar i Fiskarlag-appen.', full(n) + ' wants you to join. Answer in the Fiskarlag app.'); }
    for (const r of (d.asks || [])) if (!seen['a' + r.id]){ seen['a' + r.id] = 1; const who = nm(r);
      msg('Fiskarlag', who + ' vil bli med i laget. Svar i Fiskarlag-appen.', who + ' wants to join the club. Answer in the Fiskarlag app.'); }
    const keys = Object.keys(seen); if (keys.length > 200) for (const k of keys.slice(0, keys.length - 150)) if (k !== 'hint') delete seen[k];
  }
  const WHY = {
    no:['Det gikk ikke nå.', 'That did not work now.'], guest:['Registrer deg for å være med i et fiskarlag.', 'Sign up to be in a fishing club.'],
    banned:['Kontoen kan ikke være med i et fiskarlag nå.', 'The account cannot be in a fishing club now.'], in:['Du er allerede med i et fiskarlag.', 'You are already in a fishing club.'],
    bad:['Navnet må ha 3 til 24 tegn: bokstaver, tall, mellomrom og bindestrek.', 'The name must have 3 to 24 characters: letters, digits, spaces and hyphens.'],
    org:['Laget kan ikke hete det samme som en ekte organisasjon. Velg et annet navn.', 'The club cannot have the name of a real organisation. Choose another name.'],
    place:['Laget kan ikke hete det samme som et sted, en kommune eller en landsdel. Velg et annet navn.', 'The club cannot have the name of a place, a municipality or a region. Choose another name.'],
    word:['Det navnet kan ikke brukes. Velg et annet.', 'That name cannot be used. Choose another.'], taken:['Det navnet er tatt. Velg et annet.', 'That name is taken. Choose another.'],
    wait:['Du har gjort dette mange ganger nå. Vent litt.', 'You have done this many times now. Wait a little.'], full:['Laget er fullt.', 'The club is full.'],
    closed:['Laget tar bare inn dem det inviterer.', 'The club only takes those it invites.']};
  const why = k => L(...(WHY[k] || WHY.no));
  // the name as the server will read it, and why the game refuses it before asking: the form, a real organisation (the same words
  // as lag2_name_bad), or a place on the coast (which would read as a real local fiskarlag: «Fiskarlaget Vardø»)
  const clean = v => String(v || '').trim().replace(/\s+/g, ' ');
  function nameWhy(v){
    const n = clean(v), l = n.toLowerCase();
    if (!/^[A-Za-zÆØÅæøå0-9][A-Za-zÆØÅæøå0-9 -]{1,22}[A-Za-zÆØÅæøå0-9]$/.test(n) || /--/.test(n)) return 'bad';
    if (/(fiskarlag|fiskerlag|fiskarsamlag|fiskarfylking|fiskeb[åa]t|fisklag|sildelag|salg?slag|forbund|forening|kystvakt|direktorat|havforskning|redningsselskap|sj[øo]mat)/.test(l) || /(^|[ -])(norges|noregs|norsk|norske|norwegian)($|[ -])/.test(l) || /^(nord|s[øo]r|vest|[øo]st|midt)$/.test(l)) return 'org';
    // (the game's own harbours here; the server has the municipalities, the counties and the regions too: lag2_place)
    const pl = l.replace(/-/g, ' ').replace(/ (kommune|fylke|fylkeslag|krets|lokallag|region|distrikt|og omegn|omegn)$/, '');
    if (/^(norge|noreg|norway)$/.test(pl) || /^(nord|s[øo]r|vest|[øo]st|midt) norge$/.test(pl) || (typeof PORTS !== 'undefined' && PORTS.some(p => p && p.name && String(p.name).toLowerCase().replace(/-/g, ' ') === pl))) return 'place';
    return null;
  }
  function rpc(name, args, after, fail){
    if (!cloudOn()) return;
    blurField();
    cloudRpc(name, args).then(r => { after(r); fetch(true); }).catch(() => { if (fail) fail(); toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')); });
  }
  const ev = (k, d) => { if (typeof cloudEv === 'function') cloudEv(k, d || {}); };
  function create(){
    const el = document.getElementById('lgName'), n = clean(el ? el.value : ''), bad = nameWhy(n);
    if (bad){ toast(why(bad)); return; }
    rpc('lag2_create', {p_name:n, p_col:G.col, p_mode:'open', p_lang:S.lang === 'en' ? 'en' : 'no'}, r => {
      if (r && r.ok){ ev('lag2_create', {col:G.col}); G.tab = 'lag'; G.find = null; G.draft.lgName = ''; toast(L(full(n) + ' er stiftet. Du er formann.', full(n) + ' is founded. You are the chair.')); }
      else toast(why(r && r.why)); });
  }
  function join(id, how){
    id = +id; if (!id) return;
    rpc('lag2_join', {p_lag:id}, r => {
      if (r === 'ok'){ ev('lag2_join', {how:how || 'find'}); G.tab = 'lag'; G.find = null; G.of = {}; G.ofAt = {}; toast(L('Du er med i laget.', 'You are in the club.')); }
      else if (r === 'asked'){ ev('lag2_ask', {how:how || 'find'}); toast(L('Du har søkt om plass. Formannen eller styret svarer.', 'You have asked for a place. The chair or the board answers.')); }
      else toast(why(r)); });
  }
  function invite(hid, undo){
    if (!hid) return; if (!undo) G.sent[hid] = Date.now(); else delete G.sent[hid];
    const back = () => { delete G.sent[hid]; if (typeof renderAisCard === 'function' && typeof AISSEL !== 'undefined' && AISSEL) renderAisCard(); if (typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'folk') PHONE.render(); };
    rpc('lag2_invite', {p_target:hid, p_undo:!!undo}, r => { if (!undo && (r === 'ok' || r === 'joined')) ev('lag2_invite', {}); else if (!undo) back();
      toast(undo ? L('Invitasjonen er trukket tilbake.', 'The invitation is withdrawn.') : r === 'ok' ? L('Invitasjonen er sendt.', 'The invitation is sent.') : r === 'joined' ? L('Spilleren er med i laget nå.', 'The player is in the club now.')
        : r === 'in' ? L('Spilleren er allerede med i et fiskarlag.', 'The player is already in a fishing club.') : why(r)); if (r === 'in' || r === 'joined'){ delete G.ofAt[hid]; } }, undo ? null : back);
  }
  // the lag of the players with these hashed ids (the AIS card, the Venner app): asked for once and kept five minutes; null is «no lag»
  function need(ids){
    if (!cloudOn() || held() || G.off || G.ofBusy) return;
    const now = Date.now(), ask = [...new Set(ids)].filter(h => /^[0-9a-f]{10}$/.test(h) && !(G.ofAt[h] && now - G.ofAt[h] < OF_TTL)).slice(0, 50);
    if (!ask.length) return;
    G.ofBusy = true;
    cloudRpc('lag2_of', {p_ids:ask}).then(r => { const t = Date.now(); for (const h of ask){ G.of[h] = r && r[h] ? r[h] : null; G.ofAt[h] = t; }
        if (typeof renderAisCard === 'function' && typeof AISSEL !== 'undefined' && AISSEL && ask.includes(String(AISSEL).slice(1))) renderAisCard();
        if (typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'folk') PHONE.render(); })
      .catch(e => { const t = Date.now(); for (const h of ask) G.ofAt[h] = t; if (/ 404$/.test(e.message)) G.off = true; })
      .finally(() => { G.ofBusy = false; });
  }
  const known = hid => !!(G.ofAt[hid] && Date.now() - G.ofAt[hid] < OF_TTL);
  const invited = hid => (G.sent[hid] && Date.now() - G.sent[hid] < 600000) || !!(G.d && (G.d.invs || []).some(r => r.id === hid));
  // the AIS card of a player's boat: her lag, and the way in (for one without a lag) or the invitation (from the formann and the board)
  function chip(hid){
    if (!cloudOn() || G.off || !hid) return '';
    if (!G.d) fetch(false);
    if (!known(hid)){ need([hid]); return ''; }
    const o = G.of[hid], mine = lag(), h = [];
    if (o) h.push('<div class="lg-ais">' + dot(o.col) + esc(full(peerName(o.name))) + '<small>' + (o.mode === 'open' ? L('Åpent for alle', 'Open to all') : o.mode === 'ask' ? L('Tar inn etter søknad', 'Takes in by request') : L('Tar bare inn inviterte', 'Takes in the invited only')) + '</small></div>');
    if (o && G.d && !mine && o.mode === 'ask' && (G.d.asked || []).some(r => r.id === o.id)) h.push('<span class="fr-chip">' + L('Du har søkt om plass', 'You have asked for a place') + '</span>');
    else if (o && G.d && !mine && o.mode !== 'closed') h.push('<button type="button" class="ph-btn lg-ask" data-lgj="' + (+o.id) + '">' + (o.mode === 'open' ? L('Bli med i laget', 'Join the club') : L('Søk om plass i laget', 'Ask for a place in the club')) + '</button>');
    if (!o && mine && rank() >= 1) h.push(invited(hid) ? '<span class="fr-chip">' + L('Invitert til laget', 'Invited to the club') + '</span>' : '<button type="button" class="ph-btn lg-ask" data-lgi="' + esc(hid) + '">' + L('Inviter til laget', 'Invite to the club') + '</button>');
    return h.length ? '<div class="lg-aisbox">' + h.join('') + '</div>' : '';
  }
  // the Venner app: a friend without a lag can be invited by the formann and the board
  function frBtn(hid){
    if (!cloudOn() || G.off || !lag() || rank() < 1 || !known(hid) || G.of[hid]) return '';
    return invited(hid) ? '<span class="fr-chip">' + L('Invitert til laget', 'Invited to the club') + '</span>' : '<button type="button" class="ph-btn lg-ask" data-lgi="' + esc(hid) + '">' + L('Inviter til laget', 'Invite to the club') + '</button>';
  }
  if (typeof document !== 'undefined') document.addEventListener('click', e => {
    const t = e.target.closest && e.target.closest('[data-lgj],[data-lgi]'); if (!t) return;
    e.preventDefault(); e.stopPropagation();
    if (t.dataset.lgj){ join(t.dataset.lgj, 'ais'); t.disabled = true; }
    else { const hid = t.dataset.lgi; t.outerHTML = '<span class="fr-chip">' + L('Invitert til laget', 'Invited to the club') + '</span>'; invite(hid); }
  }, true);

  // ---------- the pages ----------
  const swatches = (cur, a) => '<div class="lg-cols">' + COLS.map((c, i) => '<button type="button" class="lg-sw' + (i === cur ? ' on' : '') + '" data-pa="' + a + '" data-c="' + i + '" style="background:' + c + '" aria-label="' + L('Farge ', 'Colour ') + (i + 1) + '"' + (i === cur ? ' aria-pressed="true"' : '') + '>' + (i === cur ? '✓' : '') + '</button>').join('') + '</div>';
  const modeTxt = m => m === 'open' ? L('Åpent for alle', 'Open to all') : m === 'ask' ? L('Søknad', 'By request') : L('Bare inviterte', 'Invited only');
  const stTxt = m => m.land ? L('På land (borte i over 30 døgn)', 'Ashore (away for over 30 days)') : m.on ? (m.st === 'port' ? L('I havn nå', 'In port now') : m.st === 'fishing' ? L('Fisker nå', 'Fishing now') : L('På sjøen nå', 'At sea now'))
    : !(m.days > 0) ? L('I spillet det siste døgnet', 'In the game the last day') : m.days === 1 ? L('Sist i spillet i går', 'Last in the game yesterday') : L('Sist i spillet for ' + m.days + ' døgn siden', 'Last in the game ' + m.days + ' days ago');
  function findCard(r){
    const sub = [r.mode === 'open' ? L('Åpent for alle', 'Open to all') : L('Formannen eller styret tar inn', 'The chair or the board lets you in'), r.n + ' ' + (r.n === 1 ? L('medlem', 'member') : L('medlemmer', 'members')), r.act + ' ' + L('i spillet siste uke', 'in the game the last week')];
    if (r.reg) sub.push(L('leverer mest i ', 'lands most in ') + regTxt(r.reg));
    if (r.lang === 'en') sub.push('English');
    return '<div class="ph-card lg-row' + (r.near ? ' near' : '') + '"><div class="fr-row"><b>' + dot(r.col) + esc(full(peerName(r.name))) + '</b><span>' +
      btn('lgJoin', r.mode === 'open' ? L('Bli med', 'Join') : L('Søk om plass', 'Ask for a place'), 'p', ' data-id="' + (+r.id) + '"') + '</span></div>' +
      '<p class="ph-note">' + esc(sub.join(' · ')) + (r.near ? '<br><b>' + L('Leverer der du leverer', 'Lands where you land') + '</b>' : '') + '</p></div>';
  }
  function pageNone(d){
    const h = [];
    if (d.old){ const q = typeof portById === 'function' ? portById(d.old) : null;
      h.push('<div class="ph-card lg-new"><h4>' + L('Fiskarlaget er nytt', 'The fishing clubs are new') + '</h4><p class="ph-note">' +
        L('Nå stifter spillerne egne fiskarlag for hele kysten, med navn, formann og styre. Laget i puben' + (q ? ' i ' + q.name : '') + ' går som før inntil videre, og ukene du har levert der, teller med.',
          'The players now found their own fishing clubs for the whole coast, with a name, a chair and a board. The harbour club in the pub' + (q ? ' in ' + q.name : '') + ' goes on as before for now, and the weeks you have landed there still count.') + '</p></div>'); }
    for (const r of (d.inv || [])) h.push('<div class="ph-card lg-inv"><h4>' + dot(r.col) + esc(full(peerName(r.name))) + '</h4><p class="ph-note">' +
      (r.by ? esc(peerName(r.by)) + ' ' + L('har invitert deg', 'has invited you') : L('Laget har invitert deg', 'The club has invited you')) + ' · ' + r.n + ' ' + L('medlemmer', 'members') + '</p><div class="fr-row"><span>' +
      btn('lgJoin', L('Bli med', 'Join'), 'p', ' data-id="' + (+r.id) + '" data-how="inv"') + btn('lgNo', L('Nei takk', 'No thanks'), 'alt', ' data-id="' + (+r.id) + '"') + '</span></div></div>');
    for (const r of (d.asked || [])) h.push('<div class="ph-card"><div class="fr-row"><b>' + dot(r.col) + esc(full(peerName(r.name))) + '</b><span>' + btn('lgNo', L('Angre søknaden', 'Withdraw'), 'alt', ' data-id="' + (+r.id) + '"') + '</span></div><p class="ph-note">' + L('Du har søkt om plass. Formannen eller styret svarer.', 'You have asked for a place. The chair or the board answers.') + '</p></div>');
    // found a lag: a name and a colour
    h.push('<div class="ph-card lg-make"><h4>' + L('Stift et lag', 'Found a club') + '</h4><p class="ph-note">' + L('Gi laget et navn og velg en farge. Det er gratis, og du blir formann. Laget gjelder hele kysten.', 'Give the club a name and choose a colour. It is free, and you become the chair. The club is for the whole coast.') + '</p>' +
      '<div class="lg-name"><span>Fiskarlaget</span><input id="lgName" aria-label="' + L('Lagets navn', 'The club’s name') + '" maxlength="24" autocomplete="off" spellcheck="false" placeholder="' + L('Navn', 'Name') + '" value="' + esc(G.draft.lgName) + '"></div><p class="ph-note lg-lbl">' + L('Lagets farge', 'The club’s colour') + '</p>' + swatches(G.col, 'lgCol') +
      btn('lgMake', L('Stift laget', 'Found the club'), 'p') + '</div>');
    // the lags to join
    findFetch(false);
    h.push('<h4 class="fr-h">' + L('Finn et lag', 'Find a club') + '</h4><div class="fr-add lg-find"><input id="lgQ" maxlength="24" autocomplete="off" spellcheck="false" placeholder="' + L('Søk på navn', 'Search by name') + '" value="' + esc(G.draft.lgQ) + '">' + btn('lgFind', L('Søk', 'Search')) + '</div>');
    if (!G.find) h.push('<p class="ph-note">' + L('Henter …', 'Loading …') + '</p>');
    else if (G.findErr && !G.find.length) h.push('<p class="ph-note">' + L('Fikk ikke hentet lagene nå. Prøv «Søk» igjen.', 'Could not fetch the clubs now. Try «Search» again.') + '</p>');
    else if (!G.find.length) h.push('<p class="ph-note">' + (G.q ? L('Fant ingen lag med det navnet.', 'No club with that name.') : L('Ingen lag å bli med i ennå. Stift det første.', 'No clubs to join yet. Found the first.')) + '</p>');
    else { const mine = new Set([...(d.inv || []), ...(d.asked || [])].map(r => r.id)); for (const r of G.find) if (!mine.has(r.id)) h.push(findCard(r)); }
    return h.join('');
  }
  function pageLag(d){
    const g = d.lag, r = d.rank || 0, ms = d.members || [], on = ms.filter(m => m.on && !m.me), h = [];
    h.push('<div class="ph-card lg-head" style="border-top:6px solid ' + col(g.col) + '"><h4>' + esc(full(peerName(g.name))) + '</h4>' +
      '<p class="ph-note">' + g.n + ' ' + L('av', 'of') + ' ' + (g.cap || CAP) + ' ' + L('medlemmer', 'members') + (g.reg ? ' · ' + L('leverer mest i ', 'lands most in ') + esc(regTxt(g.reg)) : '') + ' · ' + modeTxt(g.mode) + '</p>' +
      '<p class="ph-note">' + (r === 2 ? L('Du er formann.', 'You are the chair.') : r === 1 ? L('Du sitter i styret.', 'You are on the board.') : L('Du er medlem.', 'You are a member.')) + '</p></div>');
    for (const q of (d.asks || [])) h.push('<div class="ph-card lg-inv"><div class="fr-row"><b>' + esc(nm(q)) + '</b><span>' + btn('lgYes', L('Ta inn', 'Let in'), 'p', ' data-id="' + esc(q.id) + '"') + btn('lgNay', L('Avslå', 'Decline'), 'alt', ' data-id="' + esc(q.id) + '"') + '</span></div><p class="ph-note">' + L('Vil bli med i laget', 'Wants to join the club') + '</p></div>');
    h.push('<div class="ph-card"><h4>' + L('På sjøen og i havn nå', 'At sea and in port now') + '</h4>' + (on.length ? '<ul class="lg-on">' + on.slice(0, 12).map(m => '<li><i class="fr-dot on"></i><b>' + esc(nm(m)) + '</b>' + (m.boat ? ' <small>«' + esc(peerName(m.boat)) + '»</small>' : '') + ' · ' + stTxt(m) + '</li>').join('') + '</ul>'
      : '<p class="ph-note">' + (ms.length > 1 ? L('Ingen andre i laget er i spillet akkurat nå.', 'Nobody else in the club is in the game right now.') : L('Du er alene i laget ennå. Inviter noen fra båten deres i kartet, eller fra Venner.', 'You are alone in the club so far. Invite someone from their boat on the chart, or from Friends.')) + '</p>') + '</div>');
    if (r >= 1){
      const iv = d.invs || [];
      h.push('<div class="ph-card"><h4>' + L('Få med flere', 'Get more to join') + '</h4><p class="ph-note">' + L('Trykk på båten til en spiller i kartet og velg «Inviter til laget», eller inviter en venn fra Venner-appen.', 'Tap a player’s boat on the chart and choose «Invite to the club», or invite a friend from the Friends app.') + '</p>' +
        iv.map(q => '<div class="fr-row lg-ivr"><span>' + esc(nm(q)) + ' · ' + L('invitert', 'invited') + '</span><span>' + btn('lgUnInv', L('Angre', 'Withdraw'), 'alt', ' data-id="' + esc(q.id) + '"') + '</span></div>').join('') + '</div>');
      h.push('<div class="ph-card"><div class="fr-row"><h4>' + L('Lagets innstillinger', 'The club’s settings') + '</h4><span>' + btn('lgSet', G.set ? L('Lukk', 'Close') : L('Endre', 'Change'), 'alt') + '</span></div>' + (G.set ?
        '<p class="ph-note">' + L('Farge', 'Colour') + '</p>' + swatches(g.col, 'lgSetCol') +
        '<p class="ph-note">' + L('Hvem kan bli med', 'Who can join') + '</p><div class="ph-sub lg-mode">' + ['open', 'ask', 'closed'].map(m => '<button class="' + (g.mode === m ? 'on' : '') + '" data-pa="lgMode" data-m="' + m + '">' + modeTxt(m) + '</button>').join('') + '</div>' +
        '<p class="ph-note">' + L('Språk i laget', 'The club’s language') + '</p><div class="ph-sub lg-mode">' + [['no', 'Norsk'], ['en', 'English']].map(([k, t]) => '<button class="' + (g.lang === k ? 'on' : '') + '" data-pa="lgLang" data-l="' + k + '">' + t + '</button>').join('') + '</div>' +
        (r === 2 ? '<p class="ph-note">' + L('Nytt navn', 'New name') + '</p><div class="fr-add lg-find"><input id="lgNew" maxlength="24" autocomplete="off" spellcheck="false" placeholder="' + esc(peerName(g.name)) + '" value="' + esc(G.draft.lgNew) + '">' + btn('lgRename', L('Bytt navn', 'Rename')) + '</div>' : '')
        : '') + '</div>');
    }
    h.push('<p class="ph-note lg-soon">' + L('Kommer: lagets kanal, avtaler med fiskemottakene og liga mellom lagene.', 'Coming: the club’s channel, agreements with the fish plants and a league between the clubs.') + '</p>');
    if (G.arm && Date.now() - G.armAt > ARM_MS) G.arm = null;
    const arm = G.arm === 'leave';
    h.push('<div class="ph-btncol">' + btn('lgLeave', arm ? L('Trykk igjen for å gå ut av laget', 'Tap again to leave the club') : L('Gå ut av laget', 'Leave the club'), arm ? 'red' : 'alt') + '</div>' +
      (arm ? '<p class="ph-note">' + (ms.length < 2 ? L('Du er den siste i laget. Går du ut, legges laget ned.', 'You are the last one in the club. If you leave, the club ends.') : r === 2 ? L('Formannsvervet går videre til den i styret som har vært lengst med.', 'The chair goes on to the one of the board who has been in the club longest.') : '') + '</p>' : ''));
    return h.join('');
  }
  function pageMembers(d){
    const r = d.rank || 0, ms = d.members || [], h = [], board = ms.filter(m => m.rank === 1).length;
    if (G.arm && Date.now() - G.armAt > ARM_MS) G.arm = null;
    for (const m of ms){
      const on = !!m.on && !m.land, sel = G.sel === m.id, can = !m.me && (r === 2 || (r === 1 && m.rank === 0)), b = [];
      if (sel && can){
        if (r === 2 && m.rank === 0) b.push(board < 3 ? btn('lgRank', L('Ta inn i styret', 'Put on the board'), '', ' data-id="' + esc(m.id) + '" data-r="1"') : '<p class="ph-note">' + L('Styret har tre medlemmer.', 'The board has three members.') + '</p>');
        if (r === 2 && m.rank === 1) b.push(btn('lgRank', L('Ta ut av styret', 'Take off the board'), '', ' data-id="' + esc(m.id) + '" data-r="0"'));
        if (r === 2){ const a = G.arm === 'give' + m.id; b.push(btn('lgGive', a ? L('Trykk igjen for å gi fra deg formannsvervet', 'Tap again to hand over the chair') : L('Gjør til formann', 'Make chair'), a ? 'red' : 'alt', ' data-id="' + esc(m.id) + '"')); }
        const a = G.arm === 'kick' + m.id; b.push(btn('lgKick', a ? L('Trykk igjen for å ta ut av laget', 'Tap again to take out of the club') : L('Ta ut av laget', 'Take out of the club'), a ? 'red' : 'alt', ' data-id="' + esc(m.id) + '"'));
      }
      h.push('<div class="ph-card fr lg-mem' + (on ? ' on' : '') + (m.land ? ' land' : '') + '"><div class="fr-row"><b><i class="fr-dot"></i>' + esc(m.me ? L('Deg', 'You') : nm(m)) + '</b><small>' + L(...RANK[m.rank] || RANK[0]) + '</small></div>' +
        '<p class="ph-note">' + (m.boat ? '«' + esc(peerName(m.boat)) + '» · ' : '') + (m.me ? L('I spillet nå', 'In the game now') : stTxt(m)) + '</p>' +
        (can ? (sel ? '<div class="ph-btncol">' + b.join('') + '</div>' : '<div class="ph-btncol">' + btn('lgSel', L('Verv og medlemskap', 'Rank and membership'), 'alt', ' data-id="' + esc(m.id) + '"') + '</div>') : '') + '</div>');
    }
    return h.join('');
  }
  function page(){
    fetch(false);
    const card = t => '<div class="ph-c"><div class="ph-card"><h4>' + L('Fiskarlag', 'Fiskarlag') + '</h4><p class="ph-note">' + t + '</p></div></div>';
    if (!cloudOn()) return card(L('Et fiskarlag er et lag spillerne stifter selv, med navn, formann og styre, for hele kysten. Registrer deg under Innstillinger for å finne et lag eller stifte ditt eget.', 'A fiskarlag is a fishing club the players found themselves, with a name, a chair and a board, for the whole coast. Sign up under Settings to find one or found your own.'));
    if (G.off) return card(L('Fiskarlagene er ikke klare på serveren ennå. Prøv igjen senere.', 'The fishing clubs are not ready on the server yet. Try again later.'));
    const d = G.d; if (!d) return card(L('Henter …', 'Loading …'));
    if (!d.lag) return '<div class="ph-c lg">' + pageNone(d) + '</div>';
    const n = (d.members || []).length, tab = G.tab === 'med' ? 'med' : 'lag';
    return '<div class="ph-sub lg-tabs">' + [['lag', L('Laget', 'The club')], ['med', L('Medlemmer', 'Members') + ' (' + n + ')']].map(([k, t]) => '<button class="' + (tab === k ? 'on' : '') + '" data-pa="lgTab" data-t="' + k + '">' + t + '</button>').join('') + '</div>' +
      '<div class="ph-c lg">' + (tab === 'med' ? pageMembers(d) : pageLag(d)) + '</div>';
  }
  // a tap in the app: true draws the page again
  function act(a, d){
    const arm = k => { if (G.arm !== k || Date.now() - G.armAt > ARM_MS){ G.arm = k; G.armAt = Date.now(); return false; } G.arm = null; return true; };
    if (a !== 'lgLeave' && a !== 'lgGive' && a !== 'lgKick') G.arm = null;
    keep();
    if (a === 'lgTab'){ G.tab = d.t === 'med' ? 'med' : 'lag'; G.sel = null; return true; }
    if (a === 'lgCol'){ G.col = clamp(+d.c || 0, 0, COLS.length - 1); return true; }
    if (a === 'lgMake'){ create(); return false; }
    if (a === 'lgFind'){ blurField(); G.q = clean(G.draft.lgQ).slice(0, 24); G.find = null; findFetch(true); return true; }
    if (a === 'lgJoin'){ join(d.id, d.how); return false; }
    if (a === 'lgNo'){ rpc('lag2_decline', {p_lag:+d.id}, () => {}); return false; }
    if (a === 'lgYes' || a === 'lgNay'){ const yes = a === 'lgYes'; rpc('lag2_answer', {p_target:d.id, p_yes:yes}, r => { if (yes && r === 'ok') ev('lag2_take', {});
      toast(r === 'ok' ? (yes ? L('Spilleren er med i laget.', 'The player is in the club.') : L('Søknaden er avslått.', 'The request is declined.')) : r === 'in' ? L('Spilleren er blitt med i et annet lag.', 'The player has joined another club.') : why(r)); }); return false; }
    if (a === 'lgUnInv'){ invite(d.id, true); return false; }
    if (a === 'lgSet'){ G.set = !G.set; return true; }
    if (a === 'lgSetCol'){ rpc('lag2_set', {p_col:+d.c}, () => {}); return false; }
    if (a === 'lgMode'){ rpc('lag2_set', {p_mode:d.m}, () => {}); return false; }
    if (a === 'lgLang'){ rpc('lag2_set', {p_lang:d.l}, () => {}); return false; }
    if (a === 'lgRename'){ const el = document.getElementById('lgNew'), n = clean(el ? el.value : ''), bad = nameWhy(n); if (bad){ toast(why(bad)); return false; }
      rpc('lag2_set', {p_name:n}, r => { if (r === 'ok') G.draft.lgNew = ''; toast(r === 'ok' ? L('Laget heter nå ' + full(n) + '.', 'The club is now called ' + full(n) + '.') : why(r)); }); return false; }
    if (a === 'lgSel'){ G.sel = G.sel === d.id ? null : d.id; return true; }
    if (a === 'lgRank'){ rpc('lag2_rank', {p_target:d.id, p_rank:+d.r}, r => toast(r === 'ok' ? L('Vervet er endret.', 'The rank is changed.') : r === 'full' ? L('Styret har tre medlemmer.', 'The board has three members.') : why(r))); return false; }
    if (a === 'lgGive'){ if (!arm('give' + d.id)) return true; G.sel = null; rpc('lag2_rank', {p_target:d.id, p_rank:2}, r => toast(r === 'ok' ? L('Formannsvervet er gitt videre.', 'The chair is handed over.') : why(r))); return false; }
    if (a === 'lgKick'){ if (!arm('kick' + d.id)) return true; G.sel = null; rpc('lag2_kick', {p_target:d.id}, r => toast(r === 'ok' ? L('Medlemmet er tatt ut av laget.', 'The member is taken out of the club.') : why(r))); return false; }
    if (a === 'lgLeave'){ if (!arm('leave')) return true; rpc('lag2_leave', {}, r => { if (r === 'ok'){ ev('lag2_leave', {}); G.tab = 'lag'; G.set = false; G.find = null; G.of = {}; G.ofAt = {}; toast(L('Du har gått ut av laget.', 'You have left the club.')); } else toast(why(r)); }); return false; }
    return false;
  }
  // the pub's long table and the Sesong app point to the app (ui/09c-pubsoc.js lagHtml, ui/06d-season-folk.js)
  function pubHtml(){
    const g = lag();
    return '<p class="pb-lag2"><b>' + L('Fiskarlagene har fått egen app på telefonen.', 'The fishing clubs have their own app on the phone.') + '</b> ' + (g ? L('Du er med i ', 'You are in ') + esc(full(peerName(g.name))) + '.' : L('Der stifter spillerne egne lag for hele kysten, med navn, formann og styre.', 'There the players found their own clubs for the whole coast, with a name, a chair and a board.')) + '</p>';
  }
  function seasonCard(){
    if (!cloudOn() || G.off) return '';
    const g = lag();
    return '<div class="ph-card lg-s"><div class="fr-row"><h4>' + (g ? dot(g.col) + esc(full(peerName(g.name))) : L('Fiskarlag', 'Fiskarlag')) + '</h4><span>' + btn('open', L('Åpne', 'Open'), 'alt', ' data-a="lag"') + '</span></div><p class="ph-note">' +
      (g ? g.n + ' ' + L('medlemmer', 'members') : L('Finn et lag eller stift ditt eget: spillernes egne lag for hele kysten.', 'Find a club or found your own: the players’ own clubs for the whole coast.')) + '</p></div>';
  }
  setInterval(() => fetch(false), 30000);
  if (typeof setTimeout === 'function') setTimeout(() => fetch(false), 8000);
  return {page, act, chip, frBtn, need, fetch, pubHtml, seasonCard, nameWhy, COLS, mine:() => lag(), rank, _G:G};
})();
