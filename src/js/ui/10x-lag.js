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
  const CAP = 30, OF_TTL = 300000, TABS = ['lag', 'kan', 'avt', 'med', 'top', 'lig'];
  const G = {lt:{w:0, reg:'', c:{}}, lg:{div:0, c:{}}, evt:{}, rc:{d:null, at:0, busy:false, sent:null, off:false}, d:null, at:0, busy:false, off:false, tab:'lag', find:null, findAt:0, findBusy:false, findAgain:false, q:'', col:0, sel:null, arm:null, armAt:0, set:false, of:{}, ofAt:{}, ofBusy:false, sent:{},
    draft:{lgName:'', lgNew:'', lgQ:'', lgAQ:''}, av:{d:null, at:0, busy:false}, aq:'', top:{}, topAt:{}, topBusy:{}, topOpen:null};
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
  const FIELDS = ['lgName', 'lgNew', 'lgQ', 'lgAQ', 'lgC'];
  function keep(){ for (const id of FIELDS){ const el = document.getElementById(id); if (el) G.draft[id] = el.value; } }
  function blurField(){ const ae = document.activeElement; if (ae && FIELDS.includes(ae.id)){ keep(); ae.blur(); } }
  function rerender(){
    const ae = document.activeElement;
    if (appOpen() && !(ae && FIELDS.includes(ae.id))){ keep(); PHONE.renderQuiet(); }   // (written again only when the page changed, issue #1085)
    sbRedraw();   // (Stambordet in the pub, when it is open: the lag, the week and the records have come)
  }
  function fetch(force){
    if (!cloudOn() || held() || G.busy || G.off || (!force && Date.now() - G.at < (appOpen() ? 120000 : 600000))) return;
    G.busy = true;
    cloudRpc('lag2_get', {}).then(d => { G.d = d && typeof d === 'object' ? d : {lag:null, inv:[], asked:[]}; G.at = Date.now();
        { const id = G.d.lag ? +G.d.lag.id : 0; if (id !== G.lagId){ G.lagId = id; G.av.at = 0; } }   // (in a lag, or another one, since the last answer: the week and the agreements are asked for now, not in half an hour)
        news(); if (Date.now() - G.av.at > 1800000) avFetch(false); coFetch(false); hpFetch(false); fdFetch(false); kvFetch(false); posFetch(); chCount(); rerender(); })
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
    const keys = Object.keys(seen); if (keys.length > 200) for (const k of keys.slice(0, keys.length - 150)) if (k !== 'hint' && k !== 'rep0') delete seen[k];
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
      if (r === 'ok'){ ev('lag2_join', {how:how || 'find'}); FD.at = 0; FD.link = null; G.tab = 'lag'; G.find = null; G.of = {}; G.ofAt = {}; ligaReset(); toast(L('Du er med i laget.', 'You are in the club.')); }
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
    if (o) h.push('<div class="lg-ais">' + dot(o.col) + esc(full(peerName(o.name))) + '<small>' + (o.liga ? esc(ligaTxt(o.liga)) + ' · ' : '') + (o.place > 0 ? L('Nr. ', 'No. ') + (+o.place) + L(' blant lagene denne uka', ' among the clubs this week') + ' · ' : '') + (o.mode === 'open' ? L('Åpent for alle', 'Open to all') : o.mode === 'ask' ? L('Tar inn etter søknad', 'Takes in by request') : L('Tar bare inn inviterte', 'Takes in the invited only')) + '</small></div>');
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
    if (otherOn()) h.push('<div class="ph-card lg-kv"><p class="ph-note">' + L('Et fiskarlag tegner avtaler med mottakene, også på hyse, sei og andre arter enn torsk, og medlemmene får et tillegg når laget fyller dem. Bli med i et lag under, eller stift ditt eget.', 'A fishing club signs agreements with the plants, on haddock, saithe and other species than cod too, and the members get a bonus when the club fills them. Join a club below, or found your own.') + '</p></div>');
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
    h.push(ukeCard());
    h.push(hpCard());
    h.push(fdCard());
    h.push(recCard());
    h.push(coCard());
    h.push(kvCard());
    for (const q of (d.asks || [])) h.push('<div class="ph-card lg-inv"><div class="fr-row"><b>' + esc(nm(q)) + '</b><span>' + btn('lgYes', L('Ta inn', 'Let in'), 'p', ' data-id="' + esc(q.id) + '"') + btn('lgNay', L('Avslå', 'Decline'), 'alt', ' data-id="' + esc(q.id) + '"') + '</span></div><p class="ph-note">' + L('Vil bli med i laget', 'Wants to join the club') + '</p></div>');
    h.push('<div class="ph-card"><h4>' + L('På sjøen og i havn nå', 'At sea and in port now') + '</h4>' + (on.length ? '<ul class="lg-on">' + on.slice(0, 12).map(m => '<li><i class="fr-dot on"></i><b>' + esc(nm(m)) + '</b>' + (m.boat ? ' <small>«' + esc(peerName(m.boat)) + '»</small>' : '') + ' · ' + stTxt(m) + '</li>').join('') + '</ul>'
      : '<p class="ph-note">' + (ms.length > 1 ? L('Ingen andre i laget er i spillet akkurat nå.', 'Nobody else in the club is in the game right now.') : L('Du er alene i laget ennå. Inviter noen fra båten deres i kartet, eller fra Venner.', 'You are alone in the club so far. Invite someone from their boat on the chart, or from Friends.')) + '</p>') + '</div>');
    h.push(vervCard(g, r, d.invs || []));
    if (r >= 1){
      h.push('<div class="ph-card"><div class="fr-row"><h4>' + L('Lagets innstillinger', 'The club’s settings') + '</h4><span>' + btn('lgSet', G.set ? L('Lukk', 'Close') : L('Endre', 'Change'), 'alt') + '</span></div>' + (G.set ?
        '<p class="ph-note">' + L('Farge', 'Colour') + '</p>' + swatches(g.col, 'lgSetCol') +
        '<p class="ph-note">' + L('Hvem kan bli med', 'Who can join') + '</p><div class="ph-sub lg-mode">' + ['open', 'ask', 'closed'].map(m => '<button class="' + (g.mode === m ? 'on' : '') + '" data-pa="lgMode" data-m="' + m + '">' + modeTxt(m) + '</button>').join('') + '</div>' +
        '<p class="ph-note">' + L('Språk i laget', 'The club’s language') + '</p><div class="ph-sub lg-mode">' + [['no', 'Norsk'], ['en', 'English']].map(([k, t]) => '<button class="' + (g.lang === k ? 'on' : '') + '" data-pa="lgLang" data-l="' + k + '">' + t + '</button>').join('') + '</div>' +
        (r === 2 ? '<p class="ph-note">' + L('Nytt navn', 'New name') + '</p><div class="fr-add lg-find"><input id="lgNew" maxlength="24" autocomplete="off" spellcheck="false" placeholder="' + esc(peerName(g.name)) + '" value="' + esc(G.draft.lgNew) + '">' + btn('lgRename', L('Bytt navn', 'Rename')) + '</div>' : '')
        : '') + '</div>');
    }
    if (G.arm && Date.now() - G.armAt > ARM_MS) G.arm = null;
    const arm = G.arm === 'leave';
    h.push('<div class="ph-btncol">' + btn('lgLeave', arm ? L('Trykk igjen for å gå ut av laget', 'Tap again to leave the club') : L('Gå ut av laget', 'Leave the club'), arm ? 'red' : 'alt') + '</div>' +
      (arm ? '<p class="ph-note">' + (ms.length < 2 ? L('Du er den siste i laget. Går du ut, legges laget ned.', 'You are the last one in the club. If you leave, the club ends.') : r === 2 ? L('Formannsvervet går videre til den i styret som har vært lengst med.', 'The chair goes on to the one of the board who has been in the club longest.') : '') + '</p>' : ''));
    return h.join('');
  }
  function pageMembers(d){
    const r = d.rank || 0, ms = d.members || [], h = [], board = ms.filter(m => m.rank === 1).length, U = avU(), up = {};
    for (const x of (U && U.members || [])) up[x.id] = x.pts;
    const hg = {}; for (const x of (HP.d && HP.d.members || [])) if (x.gitt > 0 || x.fatt > 0) hg[x.id] = x; hpFetch(false);
    h.push('<p class="ph-note lg-mnote">' + L('Medlemmene i laget ser hverandre i kartet, også der båten sist lå når spillet er lukket.', 'The members of the club see each other on the chart, also where the boat last lay when the game is closed.') + '</p>');
    if (U) h.push('<p class="ph-note lg-mnote">' + L('Poengene er ukas: inntil 100 per medlem, for fem ganger båttypens lasterom levert.', 'The points are the week’s: up to 100 a member, for five times the boat type’s hold landed.') + '</p>');
    if (G.arm && Date.now() - G.armAt > ARM_MS) G.arm = null;
    for (const m of ms){
      const on = !!m.on && !m.land, sel = G.sel === m.id, can = !m.me && (r === 2 || (r === 1 && m.rank === 0)), b = [];
      if (sel && can){
        if (r === 2 && m.rank === 0) b.push(board < 3 ? btn('lgRank', L('Ta inn i styret', 'Put on the board'), '', ' data-id="' + esc(m.id) + '" data-r="1"') : '<p class="ph-note">' + L('Styret har tre medlemmer.', 'The board has three members.') + '</p>');
        if (r === 2 && m.rank === 1) b.push(btn('lgRank', L('Ta ut av styret', 'Take off the board'), '', ' data-id="' + esc(m.id) + '" data-r="0"'));
        if (r === 2){ const a = G.arm === 'give' + m.id; b.push(btn('lgGive', a ? L('Trykk igjen for å gi fra deg formannsvervet', 'Tap again to hand over the chair') : L('Gjør til formann', 'Make chair'), a ? 'red' : 'alt', ' data-id="' + esc(m.id) + '"')); }
        const a = G.arm === 'kick' + m.id; b.push(btn('lgKick', a ? L('Trykk igjen for å ta ut av laget', 'Tap again to take out of the club') : L('Ta ut av laget', 'Take out of the club'), a ? 'red' : 'alt', ' data-id="' + esc(m.id) + '"'));
      }
      h.push('<div class="ph-card fr lg-mem' + (on ? ' on' : '') + (m.land ? ' land' : '') + '"><div class="fr-row"><b><i class="fr-dot"></i>' + esc(m.me ? L('Deg', 'You') : nm(m)) + '</b><small>' + L(...RANK[m.rank] || RANK[0]) + (up[m.id] != null ? ' · <b class="lg-pts">' + (+up[m.id]) + ' ' + L('poeng', 'points') + '</b>' : '') + '</small></div>' +
        '<p class="ph-note">' + (m.boat ? '«' + esc(peerName(m.boat)) + '» · ' : '') + (m.me ? L('I spillet nå', 'In the game now') : stTxt(m)) + (hg[m.id] ? ' · ' + L('Be laget denne uka: gitt ', 'Ask the club this week: given ') + (+hg[m.id].gitt) + L(', fått ', ', got ') + (+hg[m.id].fatt) : '') + '</p>' +
        (can ? (sel ? '<div class="ph-btncol">' + b.join('') + '</div>' : '<div class="ph-btncol">' + btn('lgSel', L('Verv og medlemskap', 'Rank and membership'), 'alt', ' data-id="' + esc(m.id) + '"') + '</div>') : '') + '</div>');
    }
    return h.join('');
  }

  // ---------- FL3: the agreements with the fish plants (steg 200; core/09r-lag.js, supabase/migrations/20261207230000_lag2_avtale.sql) ----------
  // The tab «Avtaler»: the bonus to fetch from the weeks that are over, this week's agreements with how far they are and what the
  // member's own share gives, and what the plants offer: where the boat lies, where the lag lands most, and the nearest ones, or the
  // ones searched for. The formann and the board sign (two taps: a signed agreement stands the week out), a member wishes. Each
  // plant's board (the lags by kilos this week, the plant's fast leverandør first) opens under it. The landing page at a plant says how
  // far the lag's agreement there is, who is the plant's fast leverandør and who leads its board (dockLine), and after the landing
  // what went on the agreement (slipLine). The lag's standing with the plants (FL6) has its own card, and stands by each plant's offers.
  // Fetched when the tab is open (every other minute), at a plant's landing page (when a minute old), and every half hour else.
  const spNm = sp => SPECIES[sp] ? L(SPECIES[sp].no, SPECIES[sp].en) : String(sp);
  // (the landing page at a plant is drawn again when the lag's numbers come: the panel, and the phone's own page of it)
  const redock = () => { try { if (typeof renderPanel === 'function' && !(typeof panelBusy === 'function' && panelBusy())) renderPanel(); } catch (e){} if (typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'lever') PHONE.render(); };
  const portNm = id => { const q = typeof portById === 'function' ? portById(id) : null; return q ? q.name : String(id); };
  const tonn = kg => fmt(kg / 1000, kg < 100000 && Math.round(kg / 100) % 10 ? 1 : 0) + ' ' + L('tonn', 't');   // (one decimal under 100 tonnes when there is one)
  const SIZE = [['Liten', 'Small'], ['Middels', 'Middle'], ['Stor', 'Large'], ['Hovedleverandør', 'Main supplier']];
  // FL6 (steg 204; core/09r-lag.js LAG_REP, supabase/migrations/20261208060000_lag2_rep.sql): the lag's standing with a plant, from the
  // server's answer (rep: the plants the lag has an agreement with; a plant not on it is level 1), and the line that says it
  const repOf = (A, port) => (A && A.rep || []).find(r => r.port === port) || null;
  const lvlOf = (A, port) => { const r = repOf(A, port); return r ? Math.max(1, +r.lvl || 1) : 1; };
  const LVLS = LAG_REP.at.length + 1;
  const repTxt = r => { const n = +r.n || 0, lv = Math.max(1, +r.lvl || lagRepLvl(n)), nx = r.next != null ? +r.next : lagRepNext(n), ad = lagRepAdd(lv);
    return L('Nivå ', 'Level ') + lv + L(' av ', ' of ') + LVLS + (ad ? ' · +' + ad + ' ' + L('prosentpoeng', ad === 1 ? 'percentage point' : 'percentage points') : '') +
      (nx != null ? ' · ' + (nx - n) + ' ' + (nx - n === 1 ? L('fylt avtale', 'filled agreement') : L('fylte avtaler', 'filled agreements')) + L(' til nivå ', ' to level ') + (lv + 1) : ' · ' + L('høyeste nivå', 'the highest level')); };
  function repCard(A){
    const rs = (A.rep || []).filter(r => r.n > 0 || r.fast), h = [];
    h.push('<div class="ph-card lg-omd"><h4>' + L('Lagets omdømme hos mottakene', 'The club’s standing with the plants') + '</h4><p class="ph-note">' +
      L('Hver avtale laget fyller hos et mottak, bygger omdømmet der. Hvert nivå gir ett prosentpoeng mer i tillegg på nye avtaler hos det mottaket (høyst +' + LAG_REP.max + '), og fra nivå ' + LAG_REP.hoved + ' kan laget tegne «Hovedleverandør». Omdømmet synker aldri.',
        'Each agreement the club fills with a plant builds its standing there. Each level gives one percentage point more bonus on new agreements with that plant (+' + LAG_REP.max + ' at the most), and from level ' + LAG_REP.hoved + ' the club can sign «Main supplier». The standing never sinks.') + '</p>');
    if (!rs.length) h.push('<p class="ph-note"><b>' + L('Nivå 1 av ', 'Level 1 of ') + LVLS + L(' hos alle mottak.', ' with every plant.') + '</b> ' + L(LAG_REP.at[0] + ' fylte avtaler hos samme mottak gir nivå 2.', LAG_REP.at[0] + ' filled agreements with the same plant give level 2.') + '</p>');
    for (const r of rs){ const n = +r.n || 0, lv = Math.max(1, +r.lvl || 1), nx = r.next != null ? +r.next : null, lo = lv > 1 ? LAG_REP.at[lv - 2] : 0;
      // (the bar is the way to the next level, not the level: the line under it says so in numbers; Gemini 08.12.2026 read a longer bar on level 1 than on level 3 as the wrong way round)
      const ad = lagRepAdd(lv), way = nx != null ? L('Mot nivå ', 'Towards level ') + (lv + 1) + ': ' + (n - lo) + L(' av ', ' of ') + (nx - lo) + ' ' + L('fylte avtaler', 'filled agreements') : L('Høyeste nivå', 'The highest level');
      h.push('<div class="lg-omdr"><div class="fr-row"><b>' + esc(portNm(r.port)) + '</b><small>' + L('Nivå ', 'Level ') + lv + L(' av ', ' of ') + LVLS + (ad ? ' · +' + ad + ' ' + L('prosentpoeng', ad === 1 ? 'percentage point' : 'percentage points') : '') + '</small></div>' +
        (r.fast ? '<p class="ph-note"><span class="fr-chip lg-fast">' + L('Fast leverandør denne sesongen', 'Regular supplier this season') + '</span></p>' : '') +
        bar(nx != null ? n - lo : 1, nx != null ? nx - lo : 1) + '<p class="ph-note">' + way + ' · ' + n + ' ' + L('fylt i alt', 'filled in all') + '</p></div>'); }
    h.push('</div>'); return h.join('');
  }
  const avOff = () => !!(G.av.offAt && Date.now() - G.av.offAt < 600000);   // (a database without the agreements is asked again after ten minutes)
  const avA = () => G.av.d && G.av.d.lag ? G.av.d : null;                   // (the lag's agreements; without a lag the answer has only the bonus to fetch)
  function avFetch(force){
    if (!cloudOn() || held() || G.off || avOff() || G.av.busy || (!force && Date.now() - G.av.at < (appOpen() ? 120000 : 60000))) return;
    const club = G.lagId, user = CLOUD.user.id;
    G.av.busy = true;
    cloudRpc('lag2_avtale_get', {}).then(d => { G.av.d = d && typeof d === 'object' ? d : null; G.av.at = Date.now(); G.av.offAt = 0;
      G.av.club = club; G.av.user = user; G.av.received = G.av.at; avNews(); rerender(); redock(); })
      .catch(e => { G.av.at = Date.now(); if (/ 404$/.test(e.message)) G.av.offAt = Date.now(); })
      .finally(() => { G.av.busy = false; });
  }
  // an agreement the lag has filled, and a bonus to fetch, are said once each. A bonus the game has booked but not got said to the
  // server (the line fell out between the two), is said now
  function avNews(){
    const D = G.av.d; if (!D) return; const seen = S.lgSeen || (S.lgSeen = {}), paid = S.lgPaid || {};
    for (const x of (D.cur || [])) if (x.hit && !seen['h' + x.id]){ seen['h' + x.id] = 1;
      msg('Fiskarlag', 'Laget har fylt avtalen: ' + SPECIES_NO(x.sp) + ' til ' + portNm(x.port) + '. Tillegget kan hentes når uka er omme.', 'The club has filled the agreement: ' + SPECIES_EN(x.sp) + ' to ' + portNm(x.port) + '. The bonus can be fetched when the week is over.'); }
    const U = D.uke; if (U && U.step > 0 && D.w != null && !seen['u' + D.w + '-' + U.step]){ for (let i = 1; i <= U.step; i++) seen['u' + D.w + '-' + i] = 1;
      msg('Fiskarlag', 'Laget har nådd trinn ' + U.step + ' denne uka (' + fmt(U.pts, 0) + ' poeng). Premien kan hentes når uka er omme, av alle med minst ' + (U.min || LAG_UKE.min) + ' poeng.', 'The club has reached step ' + U.step + ' this week (' + fmt(U.pts, 0) + ' points). The prize can be fetched when the week is over, by everyone with at least ' + (U.min || LAG_UKE.min) + ' points.'); }
    // (the first time this game sees the lag's standing, what it has already is not news: one who joins a lag with a long history gets
    // no row of messages, and the keys the list above has tidied away do not come again as news; the independent control 08.12.2026)
    const lid = lag() ? lag().id : 0, first = !!(D.rep && lid) && seen.rep0 !== lid; if (first) seen.rep0 = lid;
    for (const r of (D.rep || [])){
      if (first){ for (let i = 2; i <= r.lvl; i++) seen['r' + r.port + ':' + i] = 1; if (r.fast && D.w != null) seen['f' + r.port + ':' + lagLigaSesong(D.w)] = 1; continue; }
      if (r.lvl >= 2 && !seen['r' + r.port + ':' + r.lvl]){ for (let i = 2; i <= r.lvl; i++) seen['r' + r.port + ':' + i] = 1;
        msg('Fiskarlag', 'Laget har nådd nivå ' + (+r.lvl) + ' hos ' + portNm(r.port) + ': nye avtaler der gir ' + lagRepAdd(+r.lvl) + ' prosentpoeng mer i tillegg' + (+r.lvl === LAG_REP.hoved ? ', og laget kan tegne «Hovedleverandør».' : '.'),
          'The club has reached level ' + (+r.lvl) + ' with ' + portNm(r.port) + ': new agreements there give ' + lagRepAdd(+r.lvl) + ' percentage ' + (lagRepAdd(+r.lvl) === 1 ? 'point' : 'points') + ' more bonus' + (+r.lvl === LAG_REP.hoved ? ', and the club can sign «Main supplier».' : '.')); }
      if (r.fast && D.w != null && !seen['f' + r.port + ':' + lagLigaSesong(D.w)]){ seen['f' + r.port + ':' + lagLigaSesong(D.w)] = 1;
        msg('Fiskarlag', 'Laget er fast leverandør hos ' + portNm(r.port) + ' denne sesongen. Navnet står øverst på mottakets tavle.', 'The club is the regular supplier at ' + portNm(r.port) + ' this season. Its name stands at the top of the plant’s board.'); } }
    for (const x of (D.due || [])){
      if (paid[x.id]){ cloudRpc('lag2_avtale_done', {p_id:+x.id}).catch(() => {}); continue; }
      if (!seen['k' + x.id] && x.liga != null){ seen['k' + x.id] = 1; if (typeof appUnlock === 'function') appUnlock('lag');
        msg('Fiskarlag', 'Sesongen i lagligaen er over, og laget ble nr. ' + (+x.place) + ' i ' + (+x.div) + '. divisjon. Premien din kan hentes i Fiskarlag-appen.', 'The season of the league is over, and the club came no. ' + (+x.place) + ' in division ' + (+x.div) + '. Your prize can be fetched in the Fiskarlag app.'); }
      if (!seen['k' + x.id] && x.step > 0){ seen['k' + x.id] = 1; if (typeof appUnlock === 'function') appUnlock('lag');
        msg('Fiskarlag', 'Uka er omme, og laget nådde trinn ' + (+x.step) + '. Premien din kan hentes i Fiskarlag-appen.', 'The week is over, and the club reached step ' + (+x.step) + '. Your prize can be fetched in the Fiskarlag app.'); }
      if (!seen['k' + x.id]){ seen['k' + x.id] = 1; if (typeof appUnlock === 'function') appUnlock('lag');
        msg('Fiskarlag', 'Tillegget fra lagets avtale (' + SPECIES_NO(x.sp) + ' til ' + portNm(x.port) + ') kan hentes i Fiskarlag-appen.', 'The bonus from the club’s agreement (' + SPECIES_EN(x.sp) + ' to ' + portNm(x.port) + ') can be fetched in the Fiskarlag app.'); } }
  }
  const SPECIES_NO = sp => SPECIES[sp] ? SPECIES[sp].no.toLowerCase() : String(sp), SPECIES_EN = sp => SPECIES[sp] ? SPECIES[sp].en.toLowerCase() : String(sp);
  function topFetch(port){
    if (!cloudOn() || held() || G.off || avOff() || !port || G.topBusy[port] || (G.topAt[port] && Date.now() - G.topAt[port] < 300000)) return;
    G.topBusy[port] = true;
    cloudRpc('lag2_mottak_top', {p_port:port}).then(r => { G.top[port] = Array.isArray(r) ? r : []; G.topAt[port] = Date.now(); rerender(); redock(); })
      .catch(e => { G.topAt[port] = Date.now(); if (/ 404$/.test(e.message)) G.av.offAt = Date.now(); })
      .finally(() => { G.topBusy[port] = false; });
  }
  const topHtml = port => { const t = G.top[port]; if (!t) return '<p class="ph-note">' + L('Henter tavla …', 'Fetching the board …') + '</p>';
    if (!t.length) return '<p class="ph-note">' + L('Ingen lag har levert her denne uka ennå.', 'No club has landed here this week yet.') + '</p>';
    // (the plant's fast leverandør stands first, also when it has not landed this week; the supplier of the week is the one with most kilos)
    const lead = topLead(t);
    return '<ol class="lg-top">' + t.map(r => '<li class="' + (r.mine ? 'me' : '') + (r.fast ? ' fast' : '') + '">' + dot(r.col) + '<b>' + esc(full(peerName(r.name))) + '</b>' + (r.fast ? ' <span class="fr-chip lg-fast">' + L('fast leverandør', 'regular supplier') + '</span>' : '') + (r === lead ? ' <small>' + L('ukas leverandør', 'supplier of the week') + '</small>' : '') + (r.liga ? ' <small class="lg-dv">' + esc(ligaTxt(r.liga)) + '</small>' : '') +
      '<span>' + (r.kg > 0 ? tonn(r.kg) + ' · ' + r.n + ' ' + (r.n === 1 ? L('båt', 'boat') : L('båter', 'boats')) : L('ikke levert denne uka', 'not landed this week')) + '</span></li>').join('') + '</ol>' +
      (t.some(r => r.fast) ? '<p class="ph-note lg-fastn">' + L('Fast leverandør er laget som fylte flest avtaler her forrige sesong. Ukas leverandør har levert mest denne uka.', 'The regular supplier is the club that filled most agreements here last season. The supplier of the week has landed most this week.') + '</p>' : ''); };
  const topLead = t => (t || []).reduce((b, r) => r.kg > 0 && (!b || r.kg > b.kg) ? r : b, null);
  // how long the week's agreements have left, from the server's clock
  function leftTxt(A){
    const s = A.to - (A.now + (Date.now() - G.av.at) / 1000);
    if (s <= 0) return L('Ukas avtaler er stengt. Ny uke mandag kl. 06.', 'This week’s agreements are closed. A new week Monday at 06.');
    const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600);
    return L('Uka går til søndag kl. 20: ', 'The week runs to Sunday at 20: ') + (d > 0 ? d + ' ' + L('døgn og ', 'days and ') : '') + h + ' ' + L('timer igjen', 'hours left');
  }
  const bar = (got, kg) => '<div class="lg-bar"><div style="width:' + Math.max(0, Math.min(100, Math.round(got / kg * 100))) + '%"></div></div>';
  // the plants whose offers are listed: the ones searched for, else where the boat lies, where the lag lands most, and the nearest
  function avPorts(A){
    if (typeof PORTS === 'undefined') return [];
    if (G.aq){ const q = G.aq.toLowerCase(), ms = lagMonths(A.gh || 0), ld = p => typeof landsdel === 'function' && typeof LANDSDEL !== 'undefined' && LANDSDEL[landsdel(p.p)] ? L(...LANDSDEL[landsdel(p.p)]).toLowerCase() : '';
      const hit = p => String(p.name).toLowerCase().includes(q) || ld(p).includes(q) || lagTilbud(p, A.w, ms).some(o => spNm(o.sp).toLowerCase().includes(q));
      const b = S.boat; return PORTS.filter(p => p.mottak && hit(p)).sort((x, y) => b && b.pos ? dist(x.p, b.pos) - dist(y.p, b.pos) : 0).slice(0, 8); }
    const out = [], add = p => { if (p && p.mottak && !out.includes(p)) out.push(p); }, b = S.boat;
    if (b && b.status === 'port') add(portById(b.port));
    for (const x of (A.cur || [])) add(portById(x.port));
    for (const x of (A.ports || []).slice(0, 3)) add(portById(x.port));
    if (typeof plantsNear === 'function' && b && b.pos) for (const x of plantsNear(b.pos, otherOn() ? 10 : 4)) add(x.pt);
    if (otherOn()){ const ms = lagMonths(A.gh || 0); return out.filter(p => lagTilbud(p, A.w, ms).some(o => o.sp !== 'torsk' || !n62(p))).slice(0, 8); }
    return out.slice(0, 8);
  }
  // ---------- FL4b A (steg 202): from a cod quota that is full to the lag's agreements on other species ----------
  // The card «Torskekvoten er full» in the Kvote app (ui/phone/04-kvote.js) has a button that opens «Avtaler» with the cod set
  // aside: the lag's agreements on other species first, and the plants that offer other species. No quota is made and nothing new
  // is counted: the rule is the game's own, asked as the card asks it (codQuotaNow, core/03d-quota.js, and quotaState; the same
  // «25 kg left» as the card's «landed»). It is the cod north of 62° N only: south of it the cod counts on other caps (the North Sea
  // and the Skagerrak, core/03d-quota.js), so a plant there keeps its cod, and the other species' quotas are not marked (kontrollen
  // 07.12.2026). The view lasts ten minutes, or until a tab is chosen, so it never hides the cod after the reason is gone.
  const codFull = () => { try { const lim = codQuotaNow(S.t / 60), q = quotaState(); return isFinite(lim) && lim > 0 && lim - (q.torsk || 0) <= 25; } catch (e){ return false; } };
  // (the other species she has a quota of, from the same meters as the quota card: haddock and saithe north of 62° N, the snow crab anywhere)
  // (the meters are read once for a drawing of the page, not once an offer)
  const fullSet = () => { if (!KV.full || Date.now() - KV.fullAt > 2000){ KV.full = {}; KV.fullAt = Date.now(); for (const sp of ['hyse', 'sei', 'snokrabbe', 'blakveite', 'snabeluer']) try { KV.full[sp] = lagKvFull(sp, S.t / 60); } catch (e){ KV.full[sp] = false; } } return KV.full; };
  const spFull = (sp, p) => !!fullSet()[sp] && (sp === 'snokrabbe' || n62(p));
  const n62 = p => { try { return !kvNorsk() || LL(p.p).lat >= 62; } catch (e){ return true; } };
  const otherOn = () => { if (G.other && Date.now() - (G.otherAt || 0) > 600000) G.other = false; return !!G.other; };
  const noCod = p => otherOn() && !G.aq && n62(p);   // (the cod set aside at this plant; a search shows everything)
  function kvBtn(){
    if (!cloudOn() || G.off || avOff()) return '';
    return '<button class="ph-btn lg-kvb" data-pa="lgKv">' + (lag() ? L('Lagets avtaler på andre arter', 'The club’s agreements on other species') : G.d ? L('Fiskarlagenes avtaler på andre arter', 'The clubs’ agreements on other species') : L('Fiskarlagets avtaler på andre arter', 'The club’s agreements on other species')) + '</button>';
  }
  function offerCard(p, A){
    const r = rank(), can = r >= 1 && A.open && A.left > 0, full = codFull(), rp = repOf(A, p.id), lvl = lvlOf(A, p.id), offers = lagTilbud(p, A.w, lagMonths(A.gh || 0), lvl).filter(o => !(o.sp === 'torsk' && noCod(p))), b = S.boat, nm = b && b.pos ? dist(b.pos, p.p) / NM : null, h = [];
    h.push('<div class="ph-card lg-offer"><div class="fr-row"><b>' + esc(p.name) + '</b><small>' + (nm != null ? (nm < 0.3 ? L('du ligger her', 'you lie here') : fmt(nm, nm < 10 ? 1 : 0) + ' nm ' + L('unna', 'away')) : '') + (typeof landsdel === 'function' && typeof LANDSDEL !== 'undefined' && LANDSDEL[landsdel(p.p)] ? ' · ' + L(...LANDSDEL[landsdel(p.p)]) : '') + '</small></div>');
    if (rp && (rp.n > 0 || rp.fast)) h.push('<p class="ph-note lg-repl">' + L('Lagets omdømme her: ', 'The club’s standing here: ') + '<b>' + repTxt(rp) + '</b>' + (rp.fast ? ' · <span class="fr-chip lg-fast">' + L('Fast leverandør', 'Regular supplier') + '</span>' : '') + '</p>');
    if (!offers.length) h.push('<p class="ph-note">' + L('Mottaket har ingen tilbud denne uka.', 'The plant has no offers this week.') + '</p>');
    for (const o of offers){
      const have = (A.cur || []).find(x => x.port === p.id && x.sp === o.sp);
      h.push('<p class="ph-note lg-sp"><b>' + esc(spNm(o.sp)) + '</b>' + (have ? ' · <span class="fr-chip">' + L('Tegnet: ', 'Signed: ') + tonn(have.kg) + '</span>' : '') + (full && o.sp === 'torsk' && n62(p) ? ' · <small class="lg-kvf">' + L('torskekvoten din er full', 'your cod quota is full') + '</small>'
          : o.sp !== 'torsk' && spFull(o.sp, p) ? ' · <small class="lg-kvf">' + L('kvoten din på ' + spNm(o.sp).toLowerCase() + ' er full', 'your quota of ' + spNm(o.sp).toLowerCase() + ' is full') + '</small>' : '') + kvSumTxt(o.sp, p) + '</p>');
      if (!have) h.push('<div class="lg-sizes' + (o.sizes.length > 3 ? ' four' : '') + '">' + o.sizes.map(z => { const key = p.id + '|' + o.sp + '|' + z.size, w = (A.wishes || []).find(x => x.port === p.id && x.sp === o.sp && x.size === z.size), arm = G.arm === 'sign' + key && Date.now() - G.armAt <= ARM_MS;
        const lbl = (z.size === 4 ? '<small class="lg-hov">' + L(...SIZE[3]) + '</small>' : '') + '<b>' + tonn(z.kg) + '</b><small>+' + z.pct + ' %' + (w ? ' · ' + w.n + ' ' + (w.n === 1 ? L('ønske', 'wish') : L('ønsker', 'wishes')) : '') + '</small>';
        return can ? '<button class="ph-btn lg-size act' + (arm ? ' red' : '') + '" data-pa="lgSign" data-port="' + esc(p.id) + '" data-sp="' + esc(o.sp) + '" data-z="' + z.size + '">' + (arm ? L('Trykk igjen: står uka ut', 'Tap again: stands the week out') : lbl) + '</button>'
          : r < 1 && A.open ? '<button class="ph-btn lg-size alt act' + (w && w.mine ? ' on' : '') + '" data-pa="lgWish" data-port="' + esc(p.id) + '" data-sp="' + esc(o.sp) + '" data-z="' + z.size + '"' + (w && w.mine ? ' aria-pressed="true"' : '') + '>' + lbl + '</button>'
          : '<button class="ph-btn lg-size alt" disabled>' + lbl + '</button>'; }).join('') + '</div>');
    }
    const open = G.topOpen === p.id;
    h.push('<div class="ph-btncol">' + btn('lgTop', open ? L('Skjul lagene', 'Hide the clubs') : L('Lagene som leverer her denne uka', 'The clubs landing here this week'), 'alt', ' data-port="' + esc(p.id) + '"') + '</div>' + (open ? topHtml(p.id) : '') + '</div>');
    return h.join('');
  }
  // the bonus to fetch: each agreement's own card, also for one who has left the lag
  const dueHtml = D => (D && D.due || []).map(x => x.liga != null ? '<div class="ph-card lg-inv lg-due"><h4>' + L('Lagligaen: nr. ', 'The league: no. ') + (+x.place) + L(' i ', ' in ') + divTxt(x.div) + '</h4><p class="ph-note">' +
      L('Premien din for sesongen', 'Your prize for the season') + (x.name ? ' (' + esc(full(peerName(x.name))) + ')' : '') + L(': etter båten din og poengene du ga laget i de fire ukene.', ': by your boat and the points you gave the club in the four weeks.') + '</p>' +
      btn('lgClaim', L('Hent premien', 'Fetch the prize') + ' · <span class="lg-nw">' + kr(x.kr) + '</span>', 'p', ' data-id="' + (+x.id) + '"') + '</div>'
    : x.step > 0 ? '<div class="ph-card lg-inv lg-due"><h4>' + L('Lagets uke: trinn ', 'The club’s week: step ') + (+x.step) + L(' nådd', ' reached') + '</h4><p class="ph-note">' +
      L('Premien din for uka', 'Your prize for the week') + (x.name ? ' (' + esc(full(peerName(x.name))) + ')' : '') + L(': etter båten din og poengene du ga laget.', ': by your boat and the points you gave the club.') + '</p>' +
      btn('lgClaim', L('Hent premien', 'Fetch the prize') + ' · <span class="lg-nw">' + kr(x.kr) + '</span>', 'p', ' data-id="' + (+x.id) + '"') + '</div>'
    : '<div class="ph-card lg-inv lg-due"><h4>' + esc(spNm(x.sp)) + ' ' + L('til', 'to') + ' ' + esc(portNm(x.port)) + '</h4><p class="ph-note">' +
      L('Tillegg fra avtalen', 'Bonus from the agreement') + (x.name ? ' (' + esc(full(peerName(x.name))) + ')' : '') + ': ' + (+x.pct) + ' % ' + L('av det du leverte på den.', 'of what you landed on it.') + '</p>' +
      btn('lgClaim', L('Hent tillegget', 'Fetch the bonus') + ' · <span class="lg-nw">' + kr(x.kr) + '</span>', 'p', ' data-id="' + (+x.id) + '"') + '</div>').join('');
  // (in a lag the agreements' bonus stands on «Avtaler» and the week's prize on «Laget»; without a lag both stand on the one page)
  const isPrize = x => x.step > 0 || x.liga != null;
  const dueA = D => dueHtml({due:(D && D.due || []).filter(x => !isPrize(x))}), dueU = D => dueHtml({due:(D && D.due || []).filter(isPrize)});
  // ---------- FL4: the lag's week and the leaderboard of the lags (steg 201; core/09r-lag.js LAG_UKE, supabase/migrations/
  // 20261207235000_lag2_uke.sql) ----------
  // The week's card on «Laget»: the lag's points against the three steps, what is missing to the next, the member's own points and
  // the prize they give, and the lag's place. The numbers come with the agreements (lag2_avtale_get, uke). The tab «Topplista»: the
  // lags by points this week or the last, the whole coast or one part of it (lag2_top), also for a player in no lag.
  const avU = () => { const A = avA(); return A && A.uke ? A.uke : null; };
  const pts = n => fmt(n || 0, 0) + ' ' + L('poeng', 'points');
  // A temporary picture on the week card. Never a prize, a step or a change to the leaderboard.
  function julekort(A, p){
    const av = G.av;
    if (!cloudOn() || !av.club || av.club !== G.lagId || av.user !== CLOUD.user.id || !julKamp(A, Date.now() - av.received)) return '';
    const left = 200 - p;
    const line = left > 0 ? L('Laget mangler ' + left + ' poeng til julemotivet.',
      'Your club needs ' + left + (left === 1 ? ' more point' : ' more points') + ' for the holiday scene.') :
      L('Laget har låst opp julemotivet!', 'Your club unlocked the holiday scene!');
    // Winter harbour under the northern lights. No external image or shared SVG ids.
    const art = left > 0 ? '' : '<svg viewBox="0 0 320 75" aria-hidden="true">' +
      '<path fill="#18566a" d="M0 0h320v36H0z"/><path fill="#328887" d="M0 19Q70 35 148 0H0M169 0q68 35 151 10V0"/>' +
      '<path fill="#74d6ae" d="M0 9Q64 31 137 0h-16Q61 24 0 6M184 0q62 29 136 6V1Q251 25 198 0"/>' +
      '<path fill="#93bcca" d="M0 28l35-10 22 13 32-19 22 15 13-6 16 11 31-14 36 14 41-20 14 6 16-9 42 17v20H0z"/>' +
      '<path fill="#edf9fa" d="M53 34l36-22 22 15-19-6-6 4-5-3zm160-5 35-17 14 6 16-9 33 14-32-8-17 11-15-6-12 6 3-5z"/>' +
      '<path fill="#163e53" d="M0 31l34-7 73 18 53-14 58 10 63-15 39 9v20H0z"/>' +
      '<path fill="#23738a" d="M0 46h320v29H0z"/><path fill="#112f42" d="M0 41l86 3 25 7L0 59zm320 1-103 2-33 6 136 6z"/>' +
      '<path fill="#b83e38" d="M9 50V35l10-8 10 8v15zm24-2V34l12-10 12 10v14zm27 0V37l9-7 9 7v11zm165 0V36l9-8 9 8v12zm22 1V33l12-10 12 10v16z"/>' +
      '<path fill="none" stroke="#f2fbff" stroke-width="3" d="M6 37l13-11 12 10 14-13 14 12m-1 3 11-9 11 9m142-1 12-10 11 10m0-3 14-12 14 12"/>' +
      '<path stroke="#ffe39c" stroke-width="5" stroke-dasharray="4 5" d="M13 41h14m14-2h13m12 3h7m157 0h11m14-3h13"/>' +
      '<path fill="#f6f6ea" d="M285 47l4-30h9l4 30z"/><path fill="#d74332" d="M287 34l1-7h11l1 7zm0-15v-8l6-5 7 5v8z"/>' +
      '<path fill="#ffe498" d="M289 12h9v5h-9z"/><path fill="#ffe498" opacity=".38" d="M289 13l-80-9v13l80-2z"/>' +
      '<path fill="#ffedb5" d="M150 4l2 6 5 2-5 1-2 7-2-7-5-1 5-2zM39 9h2v2h-2zm163 11h2v2h-2zm-84-9h2v2h-2z"/>' +
      '<path fill="none" stroke="#96d4de" d="M0 61h69m33-3h22m68 1h49m15 7h64M88 70h101m-58-21h49m-42 3h15"/>' +
      '<path stroke="#ffda87" stroke-width="2" d="M12 59h16m6-4h20m-15 9h9m10-6h16m152-3h13m11 3h16m21 1h19m-13 4h6"/>' +
      '<path fill="#f5fcff" d="M142 50v-9h13v-6h-10v-2h13v8h6l5 9zm9-19V20h2v11z"/>' +
      '<path fill="#092636" d="M144 43h9v4h-9zm15 0h4l2 4h-6zm-24 6h43l-10 8h-27z"/><path stroke="#ff7359" stroke-width="2" d="M141 56h29"/></svg>';
    return '<div class="lg-jul">' + art + '<div><b>' + L('Romjulskampen', 'Holiday challenge') + '</b> · ' + line + '</div></div>';
  }
  function ukeCard(){
    avFetch(false); lagwSync();
    const A = avA(), U = avU(); if (!U) return '';
    const st = U.steps || LAG_UKE.steps, top = st[st.length - 1], gp = U.gp || 0, p = (U.pts || 0) + gp, step = U.step || 0, next = st[step], me = U.me || null, over = !!U.done || !A.open, h = [];
    h.push('<div class="ph-card lg-uke"><div class="fr-row"><h4>' + L('Lagets uke', 'The club’s week') + '</h4><small>' + (over ? L('uka er omme', 'the week is over') : step ? L('trinn ', 'step ') + step + L(' nådd', ' reached') : L('mot trinn 1', 'towards step 1')) + '</small></div>');
    h.push(julekort(A, p));
    h.push('<div class="lg-bar lg-ubar"><div style="width:' + Math.max(0, Math.min(100, Math.round(p / top * 100))) + '%"></div>' + st.slice(0, -1).map(v => '<i style="left:' + Math.round(v / top * 100) + '%"></i>').join('') + '</div>' +
      '<div class="lg-ustep">' + st.map((v, i) => '<span class="' + (step > i ? 'on' : '') + '" style="left:' + Math.round(v / top * 100) + '%">' + fmt(v, 0) + '</span>').join('') + '</div>');
    // (the week is over, Sunday 20:00 to Monday 06:00: the result as it was fixed, and when the next week begins)
    if (over) h.push('<p><b>' + pts(p) + '</b> · ' + (step ? L('laget nådde trinn ', 'the club reached step ') + step : L('laget nådde ikke trinn 1', 'the club did not reach step 1')) + '</p><p class="ph-note">' +
      L('Ny uke begynner mandag kl. 06. Det som leveres før det, teller ikke i noen uke.', 'A new week begins Monday 06:00. What is landed before that counts in no week.') + (step && me && me.pts >= (U.min || LAG_UKE.min) ? ' ' + L('Premien din står øverst på denne siden når den er klar.', 'Your prize stands at the top of this page when it is ready.') : '') + '</p>');
    else h.push('<p><b>' + pts(p) + '</b>' + (next ? ' · ' + L('mangler ', 'needs ') + fmt(next - p, 0) + L(' til trinn ', ' for step ') + (step + 1) : ' · ' + L('alle tre trinnene er nådd', 'all three steps are reached')) + '</p>');
    if (me && !over){ const full = (U.loads || LAG_UKE.loads) * (me.hold || LAG_UKE.holdMin), mk = me.kr || [], min = U.min || LAG_UKE.min, show = Math.max(step, 1);
      h.push('<p class="ph-note">' + L('Du har gitt ', 'You have given ') + pts(me.pts) + ': ' + fmt(me.kg || 0, 0) + ' kg ' + L('levert, og ', 'landed, and ') + fmt(full, 0) + ' kg ' + L('gir 100 poeng for båten din.', 'gives 100 points for your boat.') +
        (me.pts >= min ? ' ' + (step ? L('Premien din når uka er omme: ', 'Your prize when the week is over: ') : L('Premien din om laget når trinn 1: ', 'Your prize if the club reaches step 1: ')) + '<b class="lg-nw">' + kr(mk[show - 1] || 0) + '</b>' + (next && step ? L(', og ', ', and ') + '<span class="lg-nw">' + kr(mk[step] || 0) + '</span>' + L(' på trinn ', ' at step ') + (step + 1) : '') + '.'
          : ' ' + L('Med ', 'With ') + min + L(' poeng eller mer får du premie når laget når et trinn.', ' points or more you get a prize when the club reaches a step.')) + '</p>'); }
    if (gp > 0) h.push('<p class="ph-note">' + L(fmt(gp, 0) + ' av poengene er for gaver i «Be laget», verving og lærlinger. De teller i trinnet, ikke på topplista eller i ligaen.', fmt(gp, 0) + ' of the points are for gifts in «Ask the club», recruiting and apprentices. They count in the step, not on the leaderboard or in the league.') + '</p>');
    if (!over) h.push('<p class="ph-note">' + UKE_RULE() + ' ' + L('Uka går til søndag kl. 20 norsk tid.', 'The week runs to Sunday 20:00 Norwegian time.') + '</p>');
    h.push('<div class="fr-row lg-urow"><span>' + (U.place > 0 ? L('Nr. ', 'No. ') + (+U.place) + L(' av ', ' of ') + Math.max(+U.of || 0, +U.place) + L(' lag denne uka', ' clubs this week') : L('Ingen poeng ennå denne uka', 'No points yet this week')) + (U.prev ? ' · ' + L('forrige uke: ', 'last week: ') + pts((U.prev.pts || 0) + (U.prev.gp || 0)) + (U.prev.step ? L(', trinn ', ', step ') + U.prev.step : '') : '') + '</span><span>' +
      btn('lgTab', L('Topplista', 'The leaderboard'), 'alt', ' data-t="top"') + '</span></div>' +
      (A.liga ? '<div class="fr-row lg-urow"><span>' + L('Lagligaen: ', 'The league: ') + esc(ligaTxt(A.liga)) + '</span><span>' + btn('lgTab', L('Liga', 'League'), 'alt', ' data-t="lig"') + '</span></div>' : '') + '</div>');
    return h.join('');
  }
  // (the rule in one line: the hold is the boat type's own, as the server knows it, without what the yard has built on)
  const UKE_RULE = () => L('Hvert kilo teller: fem ganger båttypens lasterom gir 100 poeng, som er det meste et medlem kan gi i uka. Det er likt for alle båter, og uansett hvor på kysten du leverer.', 'Every kilo counts: five times the boat type’s hold gives 100 points, the most a member can give in a week. It is the same for every boat, wherever on the coast you land.');
  // the Sunday card (ui/05i-ukas.js): the lag's week in one line
  function ukeLine(){ const g = lag(), U = avU(); if (!g || !U) return null;
    return [esc(full(peerName(g.name))), pts(U.pts) + L(' denne uka', ' this week') + (U.step ? L(', trinn ', ', step ') + U.step + L(' nådd', ' reached') : '') + (U.place > 0 ? L(', nr. ', ', no. ') + (+U.place) + L(' blant lagene', ' among the clubs') : '') + (avA().liga ? ', ' + ligaTxt(avA().liga) : '')]; }
  const ltKey = () => G.lt.w + '|' + G.lt.reg;
  function ltFetch(force){
    const k = ltKey(), e = G.lt.c[k] || (G.lt.c[k] = {d:null, at:0, busy:false});
    if (!cloudOn() || held() || G.off || avOff() || e.busy || (!force && Date.now() - e.at < 120000)) return e;
    e.busy = true;
    cloudRpc('lag2_top', {p_w:G.lt.w, p_reg:G.lt.reg}).then(d => { e.d = d && typeof d === 'object' ? d : null; e.at = Date.now(); rerender(); })
      .catch(() => { e.at = Date.now() - 90000; }).finally(() => { e.busy = false; });
    return e;
  }
  function ltList(limit){
    const e = ltFetch(false), d = e.d;
    if (!d) return '<p class="ph-note">' + (e.busy || !e.at ? L('Henter topplista …', 'Fetching the leaderboard …') : L('Fikk ikke hentet topplista nå.', 'Could not fetch the leaderboard now.')) + '</p>';
    const rows = (d.rows || []).filter(r => !limit || r.place <= limit || r.mine);
    if (!rows.length) return '<p class="ph-note">' + (G.lt.w ? L('Ingen lag fikk poeng den uka.', 'No club got points that week.') : L('Ingen lag har poeng ennå denne uka. Det første lasterommet som leveres, teller.', 'No club has points yet this week. The first hold landed counts.')) + '</p>';
    return '<ol class="lg-lt">' + rows.map(r => '<li' + (r.mine ? ' class="me"' : '') + '><span class="lg-pl">' + (+r.place) + '</span><div><b>' + dot(r.col) + esc(full(peerName(r.name))) + '</b><small>' +
      [r.mine ? L('Ditt lag', 'Your club') : '', r.div ? divTxt(r.div) : '', regTxt(r.reg), (+r.m) + ' ' + (r.m === 1 ? L('medlem leverte', 'member landed') : L('medlemmer leverte', 'members landed')), r.fyl ? (+r.fyl) + ' ' + (r.fyl === 1 ? L('avtale fylt', 'agreement filled') : L('avtaler fylt', 'agreements filled')) : '', r.step ? L('trinn ', 'step ') + (+r.step) : ''].filter(Boolean).map(esc).join(' · ') +
      '</small></div><b class="lg-nw">' + fmt(r.pts, 0) + ' p</b></li>').join('') + '</ol>' + (d.n > rows.length ? '<p class="ph-note">' + (+d.n) + ' ' + L('lag har poeng.', 'clubs have points.') : '');
  }
  function pageTop(limit){
    const regs = [['', L('Hele kysten', 'The whole coast')]].concat(Object.keys(typeof LANDSDEL !== 'undefined' ? LANDSDEL : {}).map(k => [k, regTxt(k)]));
    return '<div class="ph-sub lg-mode lg-ltw">' + [[0, L('Denne uka', 'This week')], [-1, L('Forrige uke', 'Last week')]].map(([w, t]) => '<button class="' + (G.lt.w === w ? 'on' : '') + '" data-pa="lgLtW" data-w="' + w + '">' + t + '</button>').join('') + '</div>' +
      '<div class="ph-sub lg-mode lg-ltr">' + regs.map(([k, t]) => '<button class="' + (G.lt.reg === k ? 'on' : '') + '" data-pa="lgLtR" data-r="' + k + '">' + esc(t) + '</button>').join('') + '</div>' +
      '<div class="ph-card">' + ltList(limit || 0) + '</div><p class="ph-note">' + L('Lagene etter ukas poeng: inntil 100 per medlem, for fem ganger båttypens lasterom levert. Lag med like mange poeng deler plass. Uka går fra mandag kl. 06 til søndag kl. 20 norsk tid.', 'The clubs by the week’s points: up to 100 a member, for five times the boat type’s hold landed. Clubs with the same points share a place. The week runs from Monday 06:00 to Sunday 20:00 Norwegian time.') + '</p>';
  }
  // for a player in no lag: the first ten, with the same choices of week and part of the coast, under the lags to join
  const topHere = () => avOff() ? '' : '<h4 class="fr-h">' + L('Topplista for lag', 'The clubs’ leaderboard') + '</h4>' + pageTop(10);
  // ---------- FL5: the lag's records (steg 203; core/09r-lag.js lagRecCap, supabase/migrations/20261208050000_lag2_rec.sql) ----------
  // The largest fish of each species among the members. The game tells the server its own records (core/09b-records.js) when it is in a
  // lag and one of them has grown since it last told (once a session at the least), and reads the lag's every tenth minute while the
  // app is open. A weight over the species' ceiling is not sent: the server would not take it.
  // (another lag or another account in the same page begins from nothing: the old lag's records and table are not shown, and the
  // records are told again)
  const ligaReset = () => { G.rc.d = null; G.rc.at = 0; G.rc.sent = null; G.rc.fail = 0; G.lg.c = {}; G.lg.div = 0; };
  function recSync(force){
    const R = G.rc, u = CLOUD.user && CLOUD.user.id; if (R.u !== u){ R.u = u; ligaReset(); }
    if (!cloudOn() || held() || G.off || R.off || !lag() || R.busy || (R.fail && Date.now() - R.fail < 120000)) return;
    const mine = {}; try { for (const r of Object.values(recState())) if (r && r.kg > 0 && lagRecCap(r.sp) && r.kg <= lagRecCap(r.sp)) mine[r.sp] = Math.round(r.kg * 10) / 10; } catch (e){}
    const news = Object.keys(mine).filter(k => !R.sent || !(R.sent[k] >= mine[k])).map(k => ({sp:k, kg:mine[k]}));
    const read = () => { if (!force && R.d && Date.now() - R.at < 600000) return; R.busy = true;
      cloudRpc('lag2_rec_get', {}).then(d => { R.d = Array.isArray(d) ? d : []; R.at = Date.now(); R.fail = 0; rerender(); }).catch(e => { R.fail = Date.now(); if (/ 404$/.test(e.message)) R.off = true; }).finally(() => { R.busy = false; }); };
    if (!news.length){ read(); return; }
    R.busy = true;
    cloudRpc('lag2_rec_put', {p_recs:news.slice(0, 40)}).then(() => { R.sent = Object.assign(R.sent || {}, mine); R.at = 0; R.busy = false; read(); }).catch(e => { R.busy = false; R.fail = Date.now(); if (/ 404$/.test(e.message)) R.off = true; });
  }
  function recCard(){
    const R = G.rc; if (R.off) return ''; recSync(false);
    const d = (R.d || []).filter(r => SPECIES[r.sp] && r.kg > 0);
    return '<div class="ph-card lg-rec"><h4>' + L('Lagets rekorder', 'The club’s records') + '</h4>' + (!R.d ? '<p class="ph-note">' + L('Henter …', 'Loading …') + '</p>'
      : !d.length ? '<p class="ph-note">' + L('Ingen rekorder ennå. Den største fisken hvert medlem får om bord av hver art, kommer hit.', 'No records yet. The largest fish of each species a member gets aboard comes here.') + '</p>'
      : '<table class="ph-tbl">' + d.map(r => '<tr' + (r.me ? ' class="here"' : '') + '><td>' + esc(spNm(r.sp)) + '</td><td class="lg-nw">' + fmt(r.kg, 1) + ' kg</td><td>' + (r.me ? L('Deg', 'You') : esc(r.user ? peerName(r.user) : L('Ukjent spiller', 'Unknown player'))) + '</td></tr>').join('') + '</table>' +
        '<p class="ph-note">' + L('Den største fisken av hver art blant medlemmene nå.', 'The largest fish of each species among the members now.') + '</p>') + '</div>';
  }
  // ---------- FL5: the league of the lags (steg 203; core/09r-lag.js LAG_LIGA, supabase/migrations/20261208030000_lag2_liga.sql) ----------
  // The tab «Liga»: the division's table (lag2_liga_get), with the line the three best go up over and the line the three last go down
  // under, each week's points, my lag marked, what my own points give, and last season's result. The division and the place stand by
  // the lag's name on the AIS card, on the plant's board and on the leaderboard (ligaTxt).
  const divTxt = n => L((+n) + '. divisjon', 'Division ' + (+n));
  const ligaTxt = o => !o || !(o.div > 0) ? '' : divTxt(o.div) + (o.pts > 0 && o.place > 0 ? L(', nr. ', ', no. ') + (+o.place) : '');
  function lgFetch(force){
    const k = String(G.lg.div || 0), e = G.lg.c[k] || (G.lg.c[k] = {d:null, at:0, busy:false});
    if (!cloudOn() || held() || G.off || G.lg.off || e.busy || (!force && Date.now() - e.at < 120000)) return e;
    e.busy = true;
    cloudRpc('lag2_liga_get', {p_div:G.lg.div || null}).then(d => { e.d = d && typeof d === 'object' ? d : null; e.at = Date.now(); rerender(); })
      .catch(x => { e.at = Date.now() - 90000; if (/ 404$/.test(x.message)){ G.lg.off = true; rerender(); } }).finally(() => { e.busy = false; });
    return e;
  }
  function pageLiga(){
    const e = lgFetch(false), d = e.d, h = [];
    if (G.lg.off) return '<div class="ph-card"><p class="ph-note">' + L('Ligaen er ikke klar på serveren ennå. Prøv igjen senere.', 'The league is not ready on the server yet. Try again later.') + '</p></div>';
    if (!d) return '<div class="ph-card"><p class="ph-note">' + (e.busy || !e.at ? L('Henter ligaen …', 'Fetching the league …') : L('Fikk ikke hentet ligaen nå.', 'Could not fetch the league now.')) + '</p></div>';
    const rows = d.rows || [], up = d.up || LAG_LIGA.move, dn = d.down || LAG_LIGA.move, nd = d.divs || 0, my = d.my, me = d.me, wn = Math.max(1, Math.min(LAG_LIGA.weeks, +d.wn || 1)), over = !d.open;
    h.push('<div class="ph-card lg-uke"><div class="fr-row"><h4>' + L('Lagligaen', 'The league') + '</h4><small>' + (over ? L('sesongen er over', 'the season is over') : L('uke ', 'week ') + wn + L(' av ', ' of ') + LAG_LIGA.weeks) + '</small></div>' +
      (my ? '<p><b>' + esc(ligaTxt(my) || divTxt(my.div)) + '</b> · ' + pts(my.pts) + L(' i sesongen', ' in the season') + '</p>' : '<p class="ph-note">' + L('Laget kommer inn i ligaen, i nederste divisjon, den første uka det har poeng.', 'The club enters the league, in the lowest division, the first week it has points.') + '</p>'));
    if (my && my.div === d.div && my.pts > 0){ const above = rows.find(r => r.place === my.place - 1);
      if (above && !over) h.push('<p class="ph-note">' + L('Mangler ', 'Needs ') + pts(Math.max(1, above.pts - my.pts + 1)) + L(' for å gå forbi ', ' to pass ') + esc(full(peerName(above.name))) + '.</p>'); }
    if (me && my){ const min = d.min || LAG_LIGA.min, k = me.kr || [], pz = my.prizes != null ? +my.prizes : d.prizes == null || my.div !== d.div ? LAG_LIGA.move : +d.prizes, best = pz === 1 ? L('vinner divisjonen', 'wins the division') : L('ender blant de ', 'ends among the ') + (pz === 2 ? L('to', 'two') : L('tre', 'three')) + L(' beste i divisjonen', ' best of the division');
      h.push('<p class="ph-note">' + L('Du har gitt ', 'You have given ') + pts(me.pts) + L(' i sesongen. ', ' in the season. ') + (!pz ? L('Divisjonen har for få lag til premie denne sesongen: det trengs minst tre.', 'The division has too few clubs for a prize this season: it takes three at least.')
        : me.pts >= min ? L('Premien din om laget ', 'Your prize if the club ') + best + ': ' + [0, 1, 2].slice(0, pz).map(i => '<span class="lg-nw">' + L('nr. ', 'no. ') + (i + 1) + ' ' + kr(k[i] || 0) + '</span>').join(', ') + '.'
        : L('Med ', 'With ') + min + L(' poeng eller mer får du premie om laget ', ' points or more you get a prize if the club ') + best + '.') + '</p>'); }
    if (d.prev) h.push('<p class="ph-note">' + L('Forrige sesong: nr. ', 'Last season: no. ') + (+d.prev.place) + L(' i ', ' in ') + divTxt(d.prev.div) + (d.prev.mv > 0 ? L(', og laget rykket opp.', ', and the club went up.') : d.prev.mv < 0 ? L(', og laget rykket ned.', ', and the club went down.') : '.') + '</p>');
    h.push('</div>');
    if (nd > 1) h.push('<div class="lg-divnav">' + btn('lgDiv', '‹ ' + (d.div > 1 ? divTxt(d.div - 1) : ''), 'alt', ' data-d="' + (d.div - 1) + '"' + (d.div > 1 ? '' : ' disabled')) + '<b>' + divTxt(d.div) + '</b>' +
      btn('lgDiv', (d.div < nd ? divTxt(d.div + 1) : '') + ' ›', 'alt', ' data-d="' + (d.div + 1) + '"' + (d.div < nd ? '' : ' disabled')) + '</div>');
    else h.push('<h4 class="fr-h">' + divTxt(d.div || 1) + '</h4>');
    if (!rows.length) h.push('<div class="ph-card"><p class="ph-note">' + L('Ingen lag er i ligaen ennå. Det første lasterommet som leveres, teller.', 'No club is in the league yet. The first hold landed counts.') + '</p></div>');
    else { const n = rows.length, li = [];
      for (const r of rows){
        const goUp = d.div > 1 && r.place <= up && r.pts > 0, goDn = d.div < nd && r.place > up && r.place > n - dn, moved = d.done ? r.mv : 0;
        const tag = d.done ? (moved > 0 ? L('rykker opp', 'goes up') : moved < 0 ? L('rykker ned', 'goes down') : '') : goUp ? L('opprykksplass', 'going up') : goDn ? L('nedrykksplass', 'going down') : '';
        li.push('<li class="' + [r.mine ? 'me' : '', (d.done ? moved > 0 : goUp) ? 'up' : (d.done ? moved < 0 : goDn) ? 'dn' : ''].filter(Boolean).join(' ') + '"><span class="lg-pl">' + (+r.place) + '</span><div><b>' + dot(r.col) + esc(full(peerName(r.name))) + '</b><small>' +
          [r.mine ? L('Ditt lag', 'Your club') : '', tag, (r.wk || []).slice(0, over ? LAG_LIGA.weeks : wn).map((v, i) => L('uke ', 'week ') + (i + 1) + ': ' + fmt(v, 0)).join(' · ')].filter(Boolean).map(esc).join(' · ') + '</small></div><b class="lg-nw">' + fmt(r.pts, 0) + ' p</b></li>'); }
      h.push('<div class="ph-card"><ol class="lg-lt lg-liga">' + li.join('') + '</ol></div>'); }
    h.push('<p class="ph-note">' + L('Ligapoengene en uke er summen av de ti medlemmene med flest poeng, høyst 1 000, pluss 100, 200 eller 300 for hver avtale laget fyller, etter størrelsen. Et lite lag kan derfor måle seg med et stort. Sesongen er fire uker. De tre beste i hver divisjon rykker opp og de tre siste ned; ingenting annet går tapt. Medlemmene i de tre beste lagene får en premie etter båten sin og poengene de ga i ukene som er omme, også den som har gått ut av laget siden; i en divisjon med få lag er det én premieplass for hvert tredje lag.',
      'The league points of a week are the sum of the ten members with most points, 1 000 at the most, plus 100, 200 or 300 for each agreement the club fills, by its size. So a small club can measure itself against a large one. The season is four weeks. The three best of each division go up and the three last go down; nothing else is lost. The members of the three best clubs get a prize by their boat and the points they gave in the weeks that are over, also one who has left the club since; in a division with few clubs there is one prize place for each three clubs.') + '</p>');
    return h.join('');
  }
  // the season events' board for the lags (lag2_ev_top; the Sesong app's card, ui/06d-season-folk.js): the lags by what their members
  // have landed in the event, fetched at most once a minute; a server without it is asked no more this session
  function evHtml(evId, y){
    if (!cloudOn() || G.off || G.evt.off) return '';
    const k = evId + '|' + y, e = G.evt[k] || (G.evt[k] = {d:null, at:0, busy:false});
    if (!e.busy && !held() && Date.now() - e.at > 60000){ e.busy = true;
      cloudRpc('lag2_ev_top', {p_ev:evId, p_y:y}).then(d => { e.d = Array.isArray(d) ? d : []; }).catch(x => { if (/ 404$/.test(x.message)) G.evt.off = true; })
        .finally(() => { e.busy = false; e.at = Date.now(); if (typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'sesong') PHONE.render(); }); }
    if (!e.d || !e.d.length) return '';
    return '<p class="ph-note lg-evh">' + L('Fiskarlagene i sesongen', 'The fishing clubs in the season') + '</p><table class="ph-tbl"><tr><th>#</th><th>' + L('Lag', 'Club') + '</th><th>kg</th><th>' + L('båter', 'boats') + '</th></tr>' +
      e.d.slice(0, 6).map(r => '<tr' + (r.mine ? ' class="here"' : '') + '><td>' + (+r.rank) + '</td><td>' + dot(r.col) + esc(peerName(r.name)) + '</td><td>' + fmt(r.kg, 0) + '</td><td>' + (+r.n || 0) + '</td></tr>').join('') + '</table>';
  }
  function pageAvt(d){
    avFetch(false);
    const D = G.av.d, A = avA(), r = d.rank || 0, h = [];
    if (avOff()) return '<div class="ph-card"><p class="ph-note">' + L('Avtalene er ikke klare på serveren ennå. Prøv igjen senere.', 'The agreements are not ready on the server yet. Try again later.') + '</p></div>';
    if (!A) return dueA(D) + '<div class="ph-card"><p class="ph-note">' + L('Henter …', 'Loading …') + '</p></div>';
    h.push(dueA(D));
    // last week's agreements: how they ended
    for (const x of (A.prev || [])) h.push('<div class="ph-card"><div class="fr-row"><b>' + esc(spNm(x.sp)) + ' ' + L('til', 'to') + ' ' + esc(portNm(x.port)) + '</b><small>' + L('forrige uke', 'last week') + '</small></div><p class="ph-note">' +
      (x.f >= 1 ? L('Avtalen ble fylt: ', 'The agreement was filled: ') + tonn(x.got || 0) + ' ' + L('av', 'of') + ' ' + tonn(x.kg) + L('. De som leverte på den, har fått tillegget sitt.', '. Those who landed on it have got their bonus.')
        : x.f > 0 ? L('Avtalen ble mer enn 60 % fylt (', 'The agreement was more than 60 % filled (') + tonn(x.got || 0) + ' ' + L('av', 'of') + ' ' + tonn(x.kg) + L(') og ga halvt tillegg.', ') and gave half the bonus.')
        : (x.n || 0) < 3 && (x.got || 0) >= 0.6 * x.kg ? L('Færre enn tre medlemmer leverte sin del, så avtalen ga ikke tillegg. Ingenting er tapt.', 'Fewer than three members landed their share, so the agreement gave no bonus. Nothing is lost.')
        : L('Avtalen ble ikke fylt: ', 'The agreement was not filled: ') + tonn(x.got || 0) + ' ' + L('av', 'of') + ' ' + tonn(x.kg) + L('. Ingenting er tapt.', '. Nothing is lost.')) + '</p></div>');
    h.push('<div class="ph-card lg-week"><h4>' + L('Ukas avtaler', 'This week’s agreements') + '</h4><p class="ph-note">' + leftTxt(A) + '</p><p class="ph-note">' +
      L('Laget tegner inntil tre avtaler i uka. En avtale er fylt når kiloene er levert og minst tre medlemmer har levert sin del. Da får hver et tillegg på kiloene sine som fylte avtalen. Fra 60 % gis halvt tillegg.', 'The club signs up to three agreements a week. An agreement is filled when the kilos are landed and at least three members have landed their share. Then each gets a bonus on her kilos that filled it. From 60 % half the bonus is given.') + '</p></div>');
    const other = otherOn(), codAt = x => x.sp === 'torsk' && n62(portById(x.port) || {p:null}), cur = other ? (A.cur || []).filter(x => !codAt(x)) : (A.cur || []), cod = other ? (A.cur || []).length - cur.length : 0;
    if (other) h.unshift('<div class="ph-card lg-kv"><h4>' + L('Avtaler på andre arter enn torsk', 'Agreements on other species than cod') + '</h4><p class="ph-note">' +
      (codFull() ? L('Torskekvoten din er full. ', 'Your cod quota is full. ') : '') + L('Det du leverer av arten til mottaket i en avtale, gir tillegg når laget fyller den.', 'What you land of the species at the plant of an agreement gives a bonus when the club fills it.') +
      (cod ? ' ' + L('Laget har også ', 'The club also has ') + cod + (cod === 1 ? L(' avtale på torsk.', ' agreement on cod.') : L(' avtaler på torsk.', ' agreements on cod.')) : '') + '</p><div class="ph-btncol">' + btn('lgKvAll', L('Vis alle avtaler og tilbud', 'Show all agreements and offers'), 'alt') + '</div></div>');
    for (const x of cur){
      const got = x.got || 0, n = x.n || 0, min = x.min || lagAvtMin(x.kg), half = lagAvtF(got, n, x.kg) === 0.5, mine = lagAvtTillegg(x.me_kr || 0, x.pct, 1);
      h.push('<div class="ph-card lg-avt' + (x.hit ? ' hit' : '') + '"><div class="fr-row"><b>' + esc(spNm(x.sp)) + ' ' + L('til', 'to') + ' ' + esc(portNm(x.port)) + '</b><small>' + L(...SIZE[x.size - 1] || SIZE[0]) + ' · +' + (+x.pct) + ' %</small></div>' + bar(got, x.kg) +
        '<p class="ph-note"><b>' + tonn(got) + ' ' + L('av', 'of') + ' ' + tonn(x.kg) + '</b> · ' + (x.hit ? '<b>' + L('fylt', 'filled') + '</b>'
          : (got < x.kg ? L('mangler ', 'missing ') + tonn(x.kg - got) : L('kiloene er levert', 'the kilos are landed')) + (half ? L(' (halvt tillegg er nådd)', ' (half the bonus is reached)') : '')) + '</p>' +
        '<p class="ph-note">' + n + ' ' + L('av minst tre medlemmer har levert sin del (', 'of at least three members have landed their share (') + fmt(min, 0) + ' kg ' + L('hver).', 'each).') + '</p>' +
        '<p class="ph-note">' + (x.me_kg > 0 ? L('Du har levert ', 'You have landed ') + tonn(x.me_kg) + L('. Tillegget ditt når avtalen er fylt: ', '. Your bonus when the agreement is filled: ') + '<b class="lg-nw">' + kr(mine) + '</b>' +
            (x.hit ? L('. Avtalen er fylt, så det som leveres nå, gir ikke mer tillegg.', '. The agreement is filled, so what is landed now gives no more bonus.') : A.open ? L(', og mer for hvert kilo du leverer til den er fylt.', ', and more for each kilo you land until it is filled.') : '.')
          : x.hit ? L('Avtalen er fylt. Du leverte ikke på den.', 'The agreement is filled. You did not land on it.') : L('Du har ikke levert på denne ennå.', 'You have not landed on this one yet.')) + (x.auto ? ' ' + L('Laget fikk avtalen av seg selv, der det leverte mest forrige uke.', 'The club got the agreement by itself, where it landed most last week.') : '') + '</p>' +
        '<div class="ph-btncol">' + btn('lgPort', L('Vis mottaket i kartet', 'Show the plant on the chart'), 'alt', ' data-port="' + esc(x.port) + '"') + '</div></div>');
    }
    if (other && !cur.length) h.push('<p class="ph-note lg-soon">' + (r >= 1 ? L('Laget har ingen avtale på andre arter denne uka. Tegn en hos et mottak under.', 'The club has no agreement on other species this week. Sign one at a plant below.') : L('Laget har ingen avtale på andre arter denne uka. Ønsk en under, så ser styret det.', 'The club has no agreement on other species this week. Wish for one below, and the board sees it.')) + '</p>');
    else if (!(A.cur || []).length) h.push('<p class="ph-note lg-soon">' + (r >= 1 ? L('Laget har ingen avtale denne uka. Tegn en hos et mottak under.', 'The club has no agreement this week. Sign one at a plant below.') : L('Laget har ingen avtale denne uka. Formannen eller styret tegner dem; ønsk en under.', 'The club has no agreement this week. The chair or the board signs them; wish for one below.')) + '</p>');
    h.push(repCard(A));
    // the offers
    h.push('<h4 class="fr-h">' + L('Tilbud fra mottakene', 'Offers from the plants') + '</h4><p class="ph-note lg-soon">' + (r >= 1 ? (A.open ? (A.left > 0 ? L('Du kan tegne ' + A.left + ' til denne uka. Trykk på en størrelse for å tegne den: større avtale, høyere tillegg. En tegnet avtale står uka ut og kan ikke angres.', 'You can sign ' + A.left + ' more this week. Tap a size to sign it: a larger agreement, a higher bonus. A signed agreement stands the week out and cannot be undone.') : L('Laget har tegnet tre avtaler denne uka.', 'The club has signed three agreements this week.')) : L('Nye avtaler kan tegnes fra mandag kl. 06.', 'New agreements can be signed from Monday at 06.'))
      : A.open ? L('Trykk på en størrelse for å ønske den. Styret ser ønskene.', 'Tap a size to wish for it. The board sees the wishes.') : L('Nye avtaler kan tegnes fra mandag kl. 06.', 'New agreements can be signed from Monday at 06.')) + '</p>' +
      '<div class="fr-add lg-find"><input id="lgAQ" maxlength="24" autocomplete="off" spellcheck="false" placeholder="' + L('Søk på mottak, art eller landsdel', 'Search by plant, species or region') + '" value="' + esc(G.draft.lgAQ) + '">' + btn('lgAFind', L('Søk', 'Search')) + '</div>');
    const ps = avPorts(A);
    if (!ps.length) h.push('<p class="ph-note">' + (G.aq ? L('Fant ingen mottak for det søket.', 'No plant for that search.') : L('Ingen mottak i nærheten.', 'No plants nearby.')) + '</p>');
    for (const p of ps) h.push(offerCard(p, A));
    return h.join('');
  }
  function sign(port, sp, size){
    const p = typeof portById === 'function' ? portById(port) : null; if (!p) return;
    rpc('lag2_avtale_sign', {p_port:port, p_sp:sp, p_size:size, p_x:p.p ? p.p.x : null, p_y:p.p ? p.p.y : null}, r => { if (r === 'ok') ev('lag2_sign', {size, sp}); G.av.at = 0; avFetch(true);
      toast(r === 'ok' ? L('Avtalen er tegnet: ' + SPECIES_NO(sp) + ' til ' + p.name + '.', 'The agreement is signed: ' + SPECIES_EN(sp) + ' to ' + p.name + '.') : r === 'have' ? L('Laget har alt den avtalen.', 'The club has that agreement already.')
        : r === 'full' ? L('Laget har tegnet tre avtaler denne uka.', 'The club has signed three agreements this week.') : r === 'late' ? L('Ukas avtaler er stengt. Ny uke mandag kl. 06.', 'This week’s agreements are closed. A new week Monday at 06.')
        : r === 'lvl' ? L('«Hovedleverandør» krever nivå ' + LAG_REP.hoved + ' hos mottaket.', '«Main supplier» takes level ' + LAG_REP.hoved + ' with the plant.')
        : r === 'bad' ? L('Den avtalen finnes ikke.', 'There is no such agreement.') : why(r)); });
  }
  // the bonus is fetched in two steps, so a lost answer loses nothing: the server says the kroner (the same answer until it is told
  // they are booked), the game books them once (S.lgPaid, in the save beside the cash) and says so
  function claim(id){
    if (!cloudOn()) return; id = +id;
    const row = (G.av.d && G.av.d.due || []).find(q => +q.id === id), step = row && row.step > 0 ? +row.step : 0, lig = !!(row && row.liga != null);
    cloudRpc('lag2_avtale_claim', {p_id:id}).then(r => {
      const paid = S.lgPaid || (S.lgPaid = {});
      if (r && r.ok && r.kr > 0){
        if (!paid[id]){ paid[id] = r.kr; const ks = Object.keys(paid); if (ks.length > 80) for (const k of ks.slice(0, ks.length - 60)) delete paid[k];
          if (step && !lig && typeof achAdd === 'function') achAdd('lag');   // (the badge «Fiskarlagets ukemål» goes on with the lag's week, steg 210)
          if (lig) book('annet', r.kr, 'Premie fra lagligaen', 'Prize from the league'); else if (step) book('annet', r.kr, 'Premie fra fiskarlagets uke', 'Prize from the club’s week'); else book('annet', r.kr, 'Tillegg fra fiskarlagets avtale', 'Bonus from the club’s agreement');
          if (typeof bankAfterIncome === 'function') bankAfterIncome(r.kr);
          // (the second and the third step: a gift from the coast with the prize, drawn as the badges' gifts are, core/09f-merker.js)
          let g = null; if (step >= 2 && typeof achGive === 'function'){ try { g = achGive('lagu' + id, step === 3 ? 1.5 : 1, ['Lagets uke', 'The club’s week']); } catch (e){ g = null; } }
          if (step) msg('Fiskarlag', 'Premien fra lagets uke er utbetalt: ' + kr(r.kr) + '.' + (g && g.t ? ' Med den fulgte en gave fra kysten: ' + String(g.t[0]).replace(/\.$/, '') + '.' : ''), 'The prize from the club’s week is paid: ' + kr(r.kr) + '.' + (g && g.t ? ' With it came a gift from the coast: ' + String(g.t[1]).replace(/\.$/, '') + '.' : ''));
          else if (lig) msg('Fiskarlag', 'Premien fra lagligaen er utbetalt: ' + kr(r.kr) + '.', 'The prize from the league is paid: ' + kr(r.kr) + '.');
          else msg('Fiskarlag', 'Tillegget fra lagets avtale er utbetalt: ' + kr(r.kr) + '.', 'The bonus from the club’s agreement is paid: ' + kr(r.kr) + '.');
          ev(lig ? 'lag2_liga_premie' : step ? 'lag2_premie' : 'lag2_claim', {kr:r.kr, step}); if (typeof save === 'function') save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true);
          try { if (typeof SND !== 'undefined' && SND.coin) SND.coin(0.6); } catch (e){}
          toast((step || lig ? L('Premien er utbetalt: ', 'The prize is paid: ') : L('Tillegget er utbetalt: ', 'The bonus is paid: ')) + kr(r.kr)); }
        return cloudRpc('lag2_avtale_done', {p_id:id}).catch(() => {}); }
      toast(r && r.why === 'paid' ? (step || lig ? L('Premien er alt hentet.', 'The prize is fetched already.') : L('Tillegget er alt hentet.', 'The bonus is fetched already.')) : why('no'));
    }).then(() => { G.av.at = 0; avFetch(true); }).catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  // the landing page at a plant (ui/07-guide.js): how far the lag's agreement there is, and who leads the plant's board this week.
  // Nothing on the first trip, and nothing of the agreement when the week's agreements are closed (what is landed then counts on none)
  function dockLine(p){
    if (!p || !p.mottak || !cloudOn() || G.off || avOff() || (typeof tutOn === 'function' && tutOn())) return '';
    const h = []; topFetch(p.id);
    if (lag()){ avFetch(false); const A = avA();
      for (const x of (A && A.open && A.cur || [])) if (x.port === p.id){ const ab = (S.hold || []).reduce((a, q) => a + (q.sp === x.sp ? q.kg : 0), 0);
        h.push('<p class="note lg-dock"><b>' + L('På lagets avtale: ', 'On the club’s agreement: ') + '</b>' + esc(spNm(x.sp)) + ', ' + tonn(x.got || 0) + ' ' + L('av', 'of') + ' ' + tonn(x.kg) +
          (x.hit ? L('. Avtalen er fylt.', '. The agreement is filled.') : ', +' + (+x.pct) + ' % ' + L('når den er fylt', 'when it is filled') + (ab > 0.5 ? L('. Du har ', '. You have ') + fmt(ab, 0) + ' kg ' + L('om bord.', 'aboard.') : '.')) + '</p>'); } }
    const t = G.top[p.id], fl = (t || []).find(r => r.fast), ld = topLead(t);
    if (fl) h.push('<p class="note lg-dock">' + L('Fast leverandør her: ', 'Regular supplier here: ') + dot(fl.col) + '<b>' + esc(full(peerName(fl.name))) + '</b>' + (fl.mine ? L(' (laget ditt)', ' (your club)') : '') + (ld || lag() ? '' : L('. Lagene står i Fiskarlag-appen på telefonen.', '. The clubs are in the Fiskarlag app on the phone.')) + '</p>');
    if (ld) h.push('<p class="note lg-dock">' + L('Ukas leverandør her: ', 'Supplier of the week here: ') + dot(ld.col) + '<b>' + esc(full(peerName(ld.name))) + '</b> (' + tonn(ld.kg) + ')' + (lag() ? '' : L('. Lagene står i Fiskarlag-appen på telefonen.', '. The clubs are in the Fiskarlag app on the phone.')) + '</p>');
    return h.join('');
  }
  // after a landing: what of it went on the lag's agreement at this plant (while the week's agreements are open and it is not filled).
  // The lag's sum is fetched again a little later, with the landing in it
  function slipLine(){
    const ls = S.lastSale, b = S.boat, A = avA();
    if (!ls || !b || ls.port !== b.port || !(S.t - ls.t < 240) || !lag() || !A || !A.open) return '';
    const h = [];
    for (const x of (A.cur || [])) if (x.port === ls.port && !x.hit){ const k = (ls.lines || []).reduce((a, q) => a + (q.sp === x.sp ? q.kg || 0 : 0), 0);
      if (k > 0.5) h.push('<p class="note lg-dock"><b>' + L('Levert på lagets avtale: ', 'Landed on the club’s agreement: ') + '</b>' + fmt(k, 0) + ' kg ' + esc(L(SPECIES_NO(x.sp), SPECIES_EN(x.sp))) + L('. Tillegget på ', '. The bonus of ') + (+x.pct) + ' % ' + L('kommer når avtalen er fylt og uka er omme.', 'comes when the agreement is filled and the week is over.') + '</p>'); }
    if (h.length && G.av.slipT !== ls.t){ G.av.slipT = ls.t; setTimeout(() => avFetch(true), 8000); }
    return h.join('');
  }
  // the lags that land at the plant the boat lies at, for a player in no lag
  // ---------- FL2: the lag's channel (steg 199; supabase/migrations/20261208000000_lag2_kanal.sql; Jonas 07.12.2026: «Fritekst på opp til
  // 420 tegn. Trenger ikke moderering.», and «Behold det automatiske vernet») ----------
  // The tab «Kanal»: the day's word from the formann or the board at the top, the lines of the last seven days, a field of 420 signs,
  // and five lines to send with one tap. Nobody reads or approves the lines, but the pub's filter stands on the server, a member can
  // report a line (⚑, two accounts hide it) and block a writer (the same list as in the pub). Fetched every 12 seconds while the tab
  // is open, and not else; the number of lines not read comes with the lag (lag2_chat_n) and stands on the app and the tab.
  const CH = {lines:[], after:0, at:0, busy:false, notice:null, rep:null, sending:false, note:false, n:0, timer:null, off:false, got:false, lag:0, blocks:[], low:false};
  const CH_MAX = 420, CH_QUICK = [['Jeg går ut i morgen tidlig.', 'I go out early tomorrow.'], ['Noen som vil slå følge ut?', 'Anyone want to go out together?'], ['Full last i dag!', 'Full hold today!'],
    ['Kuling i vente, jeg blir i havn.', 'A gale is coming, I stay in harbour.'], ['Takk for hjelpa i dag!', 'Thanks for the help today!']];
  const CH_WHY = {no:['Fikk ikke sendt nå. Prøv igjen.', 'Could not send now. Try again.'], guest:['Registrer deg for å skrive i kanalen.', 'Sign up to write in the channel.'],
    name:['Velg et spillernavn under Profil før du skriver i kanalen.', 'Choose a player name under Profile before you write in the channel.'], banned:['Kontoen kan ikke skrive nå.', 'The account cannot write now.'],
    lag:['Du er ikke med i et lag.', 'You are in no club.'], rank:['Dagens beskjed skrives av formannen og styret.', 'The day’s word is written by the chair and the board.'],
    wait:['Vent litt før du skriver igjen.', 'Wait a little before you write again.'], bad:['Den linja kan ikke sendes.', 'That line cannot be sent.'],
    word:['Den linja kan ikke sendes: hold språket greit.', 'That line cannot be sent: keep the language decent.'], link:['Lenker og e-postadresser kan ikke deles i kanalen.', 'Links and e-mail addresses cannot be shared in the channel.'],
    contact:['Telefonnumre og brukernavn i andre apper kan ikke deles i kanalen.', 'Phone numbers and handles in other apps cannot be shared in the channel.']};
  const CH_REP = [['Plaging', 'Bullying'], ['Stygt språk', 'Foul language'], ['Seksuelt', 'Sexual'], ['Annet', 'Other']];
  const chOpen = () => appOpen() && G.tab === 'kan' && !!lag() && !(typeof document !== 'undefined' && document.hidden);   // (a page nobody looks at fetches nothing and reads nothing)
  // the channel is one lag's: another lag (taken out of one and into another in the same sitting) starts from nothing
  const chLag = () => { const g = lag(), id = g ? +g.id : 0; if (id !== CH.lag){ CH.lag = id; CH.lines = []; CH.after = 0; CH.notice = null; CH.n = 0; CH.got = false; CH.rep = null; CH.at = 0; } };
  const chSeen = () => { if (CH.after > (S.lgChat || 0)) S.lgChat = CH.after; CH.n = 0; };
  function chFetch(cb){
    if (!cloudOn() || held() || G.off || CH.off || CH.busy) return;
    chLag(); CH.busy = true; const first = !CH.got;
    cloudRpc('lag2_chat_get', {p_after:CH.after}).then(d => {
      CH.at = Date.now(); CH.got = true; if (!d || !d.lag){ CH.lines = []; CH.notice = null; CH.after = 0; if (lag()){ G.at = 0; fetch(true); } return; }   // (taken out of the lag while the tab was open: the lag is asked for again)
      const gone = new Set(d.gone || []), have = new Set(CH.lines.map(x => x.id));
      if (gone.size) CH.lines = CH.lines.filter(x => !gone.has(x.id));
      for (const x of (d.lines || [])) if (!have.has(x.id)) CH.lines.push({id:x.id, from:x.from, user:x.user, body:x.body, me:!!x.me, kind:x.kind || 0, at:Date.now() - (x.age || 0) * 1000});
      if (CH.lines.length > 200) CH.lines = CH.lines.slice(-200);
      for (const x of CH.lines) if (x.id > CH.after) CH.after = x.id;
      CH.notice = d.notice || null; if (CH.notice && gone.has(CH.notice.id)) CH.notice = null;
      if (chOpen()) chSeen();
    }).catch(e => { CH.at = Date.now(); if (/ 404$/.test(e.message)) CH.off = true; })
      .finally(() => { CH.busy = false; if (first) CH.low = true; chRefresh(); if (cb) cb(); });
  }
  // (the lines not read, for the number on the app: asked for when the lag is fetched, never while the tab is open)
  function chCount(){
    if (!cloudOn() || held() || G.off || CH.off || !lag() || chOpen()) return;
    chLag();
    cloudRpc('lag2_chat_n', {p_after:Math.max(S.lgChat || 0, CH.after)}).then(n => { const v = Math.max(0, Math.min(99, +n || 0)); if (v !== CH.n){ CH.n = v; if (typeof PHONE !== 'undefined' && PHONE.isOpen()) rerender(); } })
      .catch(e => { if (/ 404$/.test(e.message)) CH.off = true; });
  }
  const chAgo = x => { const m = Math.round((Date.now() - x.at) / 60000); return m < 1 ? L('nå', 'now') : m < 60 ? m + ' min' : m < 1440 ? Math.round(m / 60) + ' ' + L('t', 'h') : Math.round(m / 1440) + ' ' + L('d', 'd'); };
  const chRep = x => '<div class="lg-rep"><small>' + L('Rapporter linja:', 'Report the line:') + '</small>' + CH_REP.map((w, i) => btn('lgCWhy', L(w[0], w[1]), 'alt', ' data-id="' + (+x.id) + '" data-i="' + i + '"')).join('') +
    btn('lgCBlock', G.arm === 'blk' + x.from ? L('Trykk igjen for å blokkere', 'Tap again to block') : L('Blokker ', 'Block ') + esc(x.user ? peerName(x.user) : ''), 'red', ' data-who="' + esc(x.from) + '"') + btn('lgCRep', L('Lukk', 'Close'), 'alt', ' data-id="0"') + '</div>';
  const chFlag = x => '<button type="button" class="lg-flag" data-pa="lgCRep" data-id="' + (+x.id) + '" aria-label="' + L('Rapporter eller blokker', 'Report or block') + '">⚑</button>';
  function chList(){
    const h = [], N = CH.notice, old = Date.now() - 7 * 864e5;
    if (CH.lines.length && CH.lines[0].at < old) CH.lines = CH.lines.filter(x => x.at >= old);   // (a page that lives long lets go of what is over seven days)
    // (the day's word stands once, at the top while it is the notice, and can be reported and its writer blocked there as any line)
    if (N) h.push('<div class="lg-note"><div><small>' + L('Dagens beskjed fra ', 'The day’s word from ') + esc(N.me ? L('deg', 'you') : N.user ? peerName(N.user) : '–') + '</small>' + (!N.me && N.from ? chFlag(N) : '') + '</div><p>' + esc(N.body) + '</p>' + (CH.rep === N.id && !N.me && N.from ? chRep(N) : '') + '</div>');
    const rows = N ? CH.lines.filter(x => x.id !== N.id) : CH.lines;
    if (!rows.length && N){}
    else if (!rows.length) h.push('<p class="ph-note">' + (CH.got ? L('Ingen har skrevet i kanalen siden du ble med, eller de siste sju døgnene. Skriv den første linja.', 'Nobody has written in the channel since you joined, or in the last seven days. Write the first line.') : L('Henter …', 'Loading …')) + '</p>');
    else h.push('<ul class="lg-chat">' + rows.map(x => '<li class="' + (x.me ? 'me' : '') + (x.kind ? ' note' : '') + '"><div><b>' + esc(x.me ? L('Deg', 'You') : x.user ? peerName(x.user) : '–') + '</b><small>' + (x.kind ? L('dagens beskjed', 'the day’s word') + ' · ' : '') + chAgo(x) + '</small>' +
        (!x.me ? chFlag(x) : '') + '</div><p>' + esc(x.body) + '</p>' + (CH.rep === x.id && !x.me ? chRep(x) : '') + '</li>').join('') + '</ul>');
    if (CH.blocks.length) h.push('<p class="ph-note lg-blk">' + L('Blokkert: ', 'Blocked: ') + CH.blocks.map(b => esc(b.user ? peerName(b.user) : '–') + ' ' + btn('lgCUnblock', L('Opphev', 'Unblock'), 'alt', ' data-who="' + esc(b.who) + '"')).join(' ') + '</p>');
    return h.join('');
  }
  // the players I have blocked (the pub's own list), fetched when the tab is opened and after a block
  function chBlocks(){ if (!cloudOn() || held()) return; cloudRpc('pub_blocks', {}).then(r => { CH.blocks = Array.isArray(r) ? r.slice(0, 20) : []; chRefresh(); }).catch(() => {}); }
  // the list alone is drawn again when lines come, so what is being written stays in the field; it follows the newest line when it
  // stood at the bottom
  function chRefresh(){
    const el = document.getElementById('lgChat'); if (!el || !chOpen()) return;
    const v = document.getElementById('phView'), low = CH.low || (v ? v.scrollHeight - v.scrollTop - v.clientHeight < 80 : false); CH.low = false;
    // (each written only when it changed: the list of up to 200 lines was written again every 12 s, issue #1085)
    const tw = document.getElementById('lgTow'), th = tw && towHtml(); if (tw && tw._h !== th){ tw.innerHTML = th; tw._h = th; }
    const h = chList(); if (el._h !== h){ el.innerHTML = h; el._h = h; } if (v && low) v.scrollTop = v.scrollHeight;
  }
  function pageKanal(d){
    if (CH.off) return '<div class="ph-card"><p class="ph-note">' + L('Kanalen er ikke klar på serveren ennå.', 'The channel is not ready on the server yet.') + '</p></div>';
    chLag(); const seen = !(typeof document !== 'undefined' && document.hidden); if (Date.now() - CH.at > 12000){ if (seen) chFetch(); } else if (seen) chSeen();
    if (!CH.timer) CH.timer = setInterval(() => { if (chOpen()){ chFetch(); towFetch(); } else if (!(appOpen() && G.tab === 'kan' && lag())){ clearInterval(CH.timer); CH.timer = null; } }, 12000);   // (a hidden page waits; a closed tab ends it)
    const r = d.rank || 0;
    towFetch();
    return '<div id="lgTow">' + towHtml() + '</div><div id="lgChat">' + chList() + '</div>' +
      '<div class="lg-cin"><textarea id="lgC" rows="2" maxlength="' + CH_MAX + '" enterkeyhint="send" autocomplete="off" aria-label="' + L('Skriv til laget', 'Write to the club') + '" placeholder="' + (CH.note ? L('Dagens beskjed til laget …', 'The day’s word to the club …') : L('Skriv til laget …', 'Write to the club …')) + '">' + esc(G.draft.lgC || '') + '</textarea>' +
        btn('lgCSend', CH.note ? L('Send beskjeden', 'Send the word') : L('Send', 'Send'), 'p') + '</div>' +
      (r >= 1 ? '<div class="ph-sub lg-mode"><button class="' + (CH.note ? 'on' : '') + '" data-pa="lgCNote">' + L('Skriv som dagens beskjed', 'Write as the day’s word') + '</button></div>' : '') +
      '<p class="ph-note lg-lbl">' + L('Send med ett trykk:', 'Send with one tap:') + '</p><div class="lg-quick">' + CH_QUICK.map((q, i) => btn('lgCQuick', L(q[0], q[1]), 'alt', ' data-i="' + i + '"')).join('') + '</div>' +
      '<p class="ph-note">' + L('Bare medlemmene i laget ser kanalen, og et nytt medlem ser linjene fra hun ble med. Vær grei, og del aldri telefonnummer, adresse eller brukernavn i andre apper. Trykk ⚑ for å rapportere en linje eller blokkere den som skrev. Linjene kan leses i sju døgn.',
        'Only the members of the club see the channel, and a new member sees the lines from when she joined. Be kind, and never share a phone number, an address or a handle in other apps. Tap ⚑ to report a line or block the one who wrote it. The lines can be read for seven days.') + '</p>';
  }
  function chSay(text, kind){
    const t = String(text || '').replace(/\s+/g, ' ').trim().slice(0, CH_MAX); if (!t || CH.sending) return;
    if (!cloudOn()){ toast(L(...CH_WHY.guest)); return; }
    if (held()) return;
    CH.sending = true;
    cloudRpc('lag2_chat_send', {p_body:t, p_kind:kind ? 1 : 0}).then(r => {
      if (r && r.ok){ if (!text.quick){ G.draft.lgC = ''; const el = document.getElementById('lgC'); if (el) el.value = ''; } if (kind){ CH.note = false; blurField(); } ev('lag2_chat', {kind:kind ? 1 : 0}); chFetch(() => { if (kind) rerender(); const v = document.getElementById('phView'); if (v && chOpen()) v.scrollTop = v.scrollHeight; }); return; }
      const why = r && r.why;
      toast(why === 'muted' ? L('Du kan ikke skrive før ', 'You cannot write until ') + new Date(r.until).toLocaleString(S.lang === 'no' ? 'nb-NO' : 'en-GB') : L(...(why === 'filter' ? CH_WHY[r.what] || CH_WHY.word : CH_WHY[why] || CH_WHY.no)));
    }).catch(() => toast(L(...CH_WHY.no))).finally(() => { CH.sending = false; });
  }
  // (the send key of the phone's keyboard sends the line; Shift and Enter is a new line on a keyboard with one)
  if (typeof document !== 'undefined') document.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey && e.target && e.target.id === 'lgC'){ e.preventDefault(); keep(); chSay(e.target.value, CH.note); } });
  // the chart: a boat of my own lag (ui/03-map.js rings it in the lag's colour)
  // the members whose game is closed, where their boat last lay (steg 208, lag2_pos; Jonas 08.12.2026: «Ja, i alle lag»): fetched with
  // the lag, drawn on the chart as a dashed ring in the lag's colour. One whose boat the chart has now is drawn as a boat, and a friend
  // as a friend. A member in the game too far off for the chart to have her boat stands where the server last had her
  const POS = {d:[], busy:false, offAt:0};
  function posFetch(){
    if (!cloudOn() || held() || G.off || POS.busy || !lag() || (POS.offAt && Date.now() - POS.offAt < 600000)){ if (!lag()) POS.d = []; return; }
    POS.busy = true;
    cloudRpc('lag2_pos', {}).then(r => { POS.d = Array.isArray(r) ? r : []; POS.offAt = 0; })   // (the chart draws itself five times a second)
      .catch(e => { if (/ 404$/.test(e.message)) POS.offAt = Date.now(); }).finally(() => { POS.busy = false; });
  }
  // (whole days, never the hour: what the members see of each other, lag2.sql and the privacy statement)
  const posAgo = f => f.on ? L('i spillet nå', 'in the game now') : !(f.days > 0) ? L('siste døgn', 'the last day') : f.days === 1 ? L('i går', 'yesterday') : L('for ' + f.days + ' døgn siden', f.days + ' days ago');
  function posSvg(u, live){
    const g0 = lag(); if (!g0 || !POS.d.length) return '';
    const on = new Set((live || []).filter(n => n.player).map(n => String(n.id).slice(1))), g = [], c = col(g0.col);
    for (const f of POS.d){
      if (f.x == null || f.y == null || on.has(f.id) || !isMember(f.id) || (typeof FRIENDS !== 'undefined' && FRIENDS.is(f.id))) continue;
      g.push('<circle cx="' + f.x + '" cy="' + f.y + '" r="' + (5 * u) + '" class="ais player lagoff" style="stroke:' + c + '" stroke-width="' + (1.6 * u) + '"/>');
      if (view.z > 1.2) g.push(txt({x:f.x + 8 * u, y:f.y - 6 * u}, esc(peerName(f.boat || f.user || '')) + ' · ' + esc(posAgo(f)), 'lbl-ais pl off', 10 * u, 'stroke-width="' + (3 * u) + '"'));
    }
    return g.join('');
  }
  const isMember = hid => { const d = G.d; return !!(d && d.lag && (d.members || []).some(m => m.id === hid && !m.me)); };

  // ---------- FL4b part B (steg 202; docs/planer/fiskarlag-2-kvotesamarbeid.md; 20261208010000_lag2_coop.sql): quota cooperation between
  // two members (§ 31, core/03d-quota.js COOP). The owner offers her right's cod quota for the year to the lag, and her boat with the
  // right lies in port while it lasts; a member with a quota length under 11 m takes it and fishes it, and half the value of the cod
  // landed on the owner's quota is the owner's. The server works out the kilos and the kroner from the landings; the game holds the
  // two sides in the save (lic.lent, lic.coop) and brings them in line with the server each time it has asked (coSync). The owner's
  // half is fetched by itself, in two steps as the lag's bonus: the server says the kroner after the last row booked (S.lgCo.upto),
  // the game books them once and says so; an answer lost on the way loses nothing and doubles nothing. ----------
  const CO = {d:null, at:0, busy:false, offAt:0, claiming:false};
  const coOff = () => CO.offAt > 0 && Date.now() - CO.offAt < 600000;
  const coY = () => yearH(S.t / 60);
  const coLics = () => (S.fleet || []).map(v => ({v, l:vget(v, 'lic')})).filter(x => x.l && HJ[x.l.id]);
  const coTonn = kg => fmt(Math.round(kg / 100) / 10, 1) + ' t';
  const coNm = n => n ? peerName(n) : L('et medlem', 'a member');
  function coFetch(force){
    if (!cloudOn() || held() || G.off || coOff() || CO.busy || !(lag() || S.lgCoOn) || (!force && Date.now() - CO.at < (appOpen() ? 120000 : 600000))) return;
    CO.busy = true;
    cloudRpc('lag2_coop_get', {}).then(d => { CO.d = d && typeof d === 'object' ? d : null; CO.at = Date.now(); CO.offAt = 0; if (CO.d) coSync(CO.d); rerender(); })
      .catch(e => { CO.at = Date.now(); if (/ 404$/.test(e.message)) CO.offAt = Date.now(); })
      .finally(() => { CO.busy = false; });
  }
  function coCrewOff(l, v){ const cr = vget(v, 'crew') || [], i = l.coop && l.coop.crew != null ? cr.findIndex(c => c.id === l.coop.crew) : -1; if (i >= 0) cr.splice(i, 1); }
  // the save brought in line with the server's rows for this quota year
  function coSync(D){
    const y = coY(), rows = (D.mine || []).filter(r => r.y === y), ls = coLics(); let ch = false;
    for (const r of rows){
      if (r.role === 'owner'){
        let x = ls.find(q => q.l.lent && q.l.lent.y === y && q.l.lent.srv === r.id) || ls.find(q => q.l.lent && q.l.lent.y === y && q.l.lent.srv == null) || ls.find(q => q.l.id === r.hj && !q.l.lent && !(q.l.coop && q.l.coop.y === y));
        if (!x) continue; const t = x.l.lent || (x.l.lent = {y, srv:r.id, q:r.q, used:0, name:''}), was = JSON.stringify(t);
        t.srv = r.id; t.q = r.q; t.used = r.used || 0; t.name = r.user || t.name || '';
        if (r.taken && !t.taken){ t.taken = true; msg('Fiskarlag', coNm(t.name) + ' fisker nå torskekvoten din (' + coTonn(r.q) + ') i kvotesamarbeid. Du får halvparten av verdien av torsken som landes på den, også når spillet er lukket. Båten med hjemmelen ligger til kai så lenge det varer.', coNm(t.name) + ' now fishes your cod quota (' + coTonn(r.q) + ') in a quota cooperation. You get half the value of the cod landed on it, also with the game closed. The boat with the right lies in port while it lasts.'); }
        if (r.ended && !t.end){ t.end = true; msg('Fiskarlag', 'Kvotesamarbeidet med ' + coNm(t.name) + ' er avsluttet. ' + fmt(t.used, 0) + ' kg torsk ble fisket på kvoten din; resten er din igjen, og båten kan gå ut. Hjemmelen kan ikke inngå i et nytt samarbeid i år.', 'The quota cooperation with ' + coNm(t.name) + ' is over. ' + fmt(t.used, 0) + ' kg of cod were fished on your quota; the rest is yours again, and the boat can go out. The right cannot enter a new cooperation this year.'); }
        if (JSON.stringify(t) !== was) ch = true;
      } else {
        const x = ls.find(q => q.l.coop && q.l.coop.y === y && q.l.coop.srv === r.id) || (S.lic && HJ[S.lic.id] && coopWhy(S.lic, y) == null ? {v:(S.fleet || []).find(v => v.id === S.cur), l:S.lic} : null);
        if (!x || !x.v) continue; const t = x.l.coop || (x.l.coop = {y, id:r.hj, name:r.user || '', srv:r.id, kg:r.q}), was = JSON.stringify(t);
        t.srv = r.id; t.used = r.used || 0; if (r.user) t.name = r.user;
        if (r.ended){ if (!t.end){ t.end = true; coCrewOff(x.l, x.v); msg('Fiskarlag', 'Kvotesamarbeidet med ' + coNm(t.name) + ' er avsluttet. ' + fmt(t.used, 0) + ' kg torsk ble fisket på kvoten. Hjemmelen din kan ikke inngå i et nytt samarbeid i år.', 'The quota cooperation with ' + coNm(t.name) + ' is over. ' + fmt(t.used, 0) + ' kg of cod were fished on the quota. Your right cannot enter a new cooperation this year.'); } t.kg = t.used; }
        else t.kg = r.q;
        if (JSON.stringify(t) !== was) ch = true;
      }
    }
    // what the save has and the server no longer has: an offer taken back elsewhere, or the other's account is gone
    for (const q of ls){
      const t = q.l.lent; if (t && t.y === y && t.srv != null && !t.end && !rows.some(r => r.role === 'owner' && r.id === t.srv)){ if (t.taken) t.end = true; else q.l.lent = null; ch = true; }
      const c = q.l.coop; if (c && c.y === y && c.srv != null && !c.end && !rows.some(r => r.role === 'fisher' && r.id === c.srv)){ c.end = true; c.kg = c.used || 0; coCrewOff(q.l, q.v); ch = true; }
    }
    if (ch){ if (typeof save === 'function') save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true); }
    coClaim(D);
  }
  function coClaim(D){
    const due = D && D.due; if (!due || !(due.n > 0) || CO.claiming || !cloudOn()) return;
    // (the last row booked is this account's: a save that came from another account starts from none)
    const me = String(CLOUD.user && CLOUD.user.id || ''); if (!S.lgCo || (S.lgCo.u && S.lgCo.u !== me)) S.lgCo = {upto:0}; S.lgCo.u = me;
    const st = S.lgCo, after = +st.upto || 0;
    if (due.upto <= after){ cloudRpc('lag2_coop_done', {p_upto:after}).catch(() => {}); return; }   // (booked, but the server was not told: said now)
    CO.claiming = true;
    cloudRpc('lag2_coop_claim', {p_after:after}).then(r => {
      if (!(r && r.ok && r.upto > (+st.upto || 0))) return null;
      st.upto = r.upto; S.lgCoOn = 1;
      if (r.kr > 0){ book('annet', r.kr, 'Kvotesamarbeid: din del av torsken', 'Quota cooperation: your share of the cod'); if (typeof bankAfterIncome === 'function') bankAfterIncome(r.kr); }
      const who = (coLics().map(q => q.l.lent).find(t => t && t.name) || {}).name;
      msg('Fiskarlag', coNm(who) + ' har landet ' + fmt(r.kg, 0) + ' kg torsk på kvoten din. Din halvdel, ' + kr(r.kr) + ', er utbetalt.', coNm(who) + ' has landed ' + fmt(r.kg, 0) + ' kg of cod on your quota. Your half, ' + kr(r.kr) + ', is paid.');
      ev('lag2_coop_pay', {kr:r.kr, kg:r.kg}); if (typeof save === 'function') save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true);
      return cloudRpc('lag2_coop_done', {p_upto:r.upto}).catch(() => {});
    }).catch(() => {}).finally(() => { CO.claiming = false; });
  }
  // why the boat you are aboard cannot offer or take now (a text), or null
  function coNow(){
    const b = S.boat, w = coopWhy(S.lic, coY());
    if (w) return L(...COOP_WHY[w]);
    if (!b || b.status !== 'port') return L('Båten må ligge i havn.', 'The boat must lie in port.');
    if (b.sale) return L('Båten ligger til salgs.', 'The boat is for sale.');
    return null;
  }
  // what stands in the way of offering the quota now, beside coNow (a text pair), or null: the boat will lie in port, so the catch is
  // landed, the gear is aboard and her plan is off first
  function coHold(){
    if ((S.hold || []).some(x => x.kg > 0.5)) return ['Lever fangsten om bord først.', 'Land the catch aboard first.'];
    if ((S.sets || []).some(s => s.vid === S.cur && !s.lost)) return ['Ta inn redskapen som står i sjøen først: båten blir liggende til kai.', 'Take in the gear in the sea first: the boat will lie in port.'];
    try { const o = typeof plan2Ops === 'function' ? plan2Ops() : null; if (o && o.on) return ['Slå av driftsplanen hennes først.', 'Turn her plan off first.']; } catch (e){}
    return null;
  }
  const coSrc = () => '<p class="ph-note lg-soon">' + L('Kilde: forskrift om regulering av fisket etter torsk, hyse og sei nord for 62° N i 2026, § 31 (' + COOP.law.replace(' § 31', '') + ').', 'Source: the regulation of the fishery for cod, haddock and saithe north of 62° N in 2026, § 31 (' + COOP.law.replace(' § 31', '') + ').') + '</p>';
  function coCard(){
    if (!cloudOn() || G.off || coOff()) return '';
    coFetch(false);
    const y = coY(), D = CO.d, ls = coLics(), lent = (ls.find(q => q.l.lent && q.l.lent.y === y) || {}).l, mine = (ls.find(q => q.l.coop && q.l.coop.y === y && q.l.coop.srv != null) || {}).l, h = [];
    if (!lag() && !lent && !mine) return '';   // (one who has left the lag sees her cooperation, and can end it; nothing to offer or take)
    const armed = k => G.arm === k && Date.now() - G.armAt <= ARM_MS;
    h.push('<div class="ph-card lg-co"><h4>' + L('Kvotesamarbeid i laget (§ 31)', 'Quota cooperation in the club (§ 31)') + '</h4>');
    if (lent && lent.lent.end) h.push('<p class="ph-note">' + L('Årets kvotesamarbeid med ', 'This year’s quota cooperation with ') + esc(coNm(lent.lent.name)) + L(' er avsluttet. ', ' is over. ') + fmt(lent.lent.used || 0, 0) + L(' kg torsk ble fisket på kvoten din.', ' kg of cod were fished on your quota.') + '</p>');
    else if (lent){ const t = lent.lent, a = armed('coEnd');
      h.push('<p class="ph-note">' + (t.taken ? '<b>' + esc(coNm(t.name)) + '</b>' + L(' fisker torskekvoten din: ', ' fishes your cod quota: ') + '<b>' + fmt(t.used || 0, 0) + ' ' + L('av', 'of') + ' ' + fmt(t.q, 0) + ' kg</b>' + L('. Du får halvparten av verdien av torsken som landes på den, også når spillet er lukket.', '. You get half the value of the cod landed on it, also with the game closed.')
          : L('Du har tilbudt laget torskekvoten din for i år: ', 'You have offered the club your cod quota for this year: ') + '<b>' + coTonn(t.q) + '</b>' + L('. Ingen har tatt den ennå.', '. Nobody has taken it yet.')) + '</p>' +
        '<p class="ph-note">' + L('Båten med hjemmelen ligger til kai så lenge det varer.', 'The boat with the right lies in port while it lasts.') + '</p>' +
        (t.srv != null ? '<div class="ph-btncol">' + btn('lgCoEnd', a ? L('Trykk igjen for å bekrefte', 'Tap again to confirm') : t.taken ? L('Avslutt samarbeidet', 'End the cooperation') : L('Trekk tilbudet tilbake', 'Take the offer back'), a ? 'red' : 'alt', ' data-id="' + (+t.srv) + '"') + '</div>' +
          (a && t.taken ? '<p class="ph-note">' + L('Resten av kvoten blir din igjen. Hjemmelen kan ikke inngå i et nytt samarbeid i år.', 'The rest of the quota is yours again. The right cannot enter a new cooperation this year.') + '</p>' : '') : '')); }
    else if (mine && mine.coop.end) h.push('<p class="ph-note">' + L('Årets kvotesamarbeid med ', 'This year’s quota cooperation with ') + esc(coNm(mine.coop.name)) + L(' er avsluttet. Du fisket ', ' is over. You fished ') + fmt(mine.coop.used || 0, 0) + L(' kg torsk på kvoten.', ' kg of cod on the quota.') + '</p>');
    else if (mine){ const t = mine.coop, a = armed('coEnd');
      h.push('<p class="ph-note">' + L('Du fisker torskekvoten til ', 'You fish the cod quota of ') + '<b>' + esc(coNm(t.name)) + '</b>: <b>' + fmt(t.used || 0, 0) + ' ' + L('av', 'of') + ' ' + fmt(t.kg || 0, 0) + ' kg</b>' + L('. Torsk ut over din egen kvote går på den, og halvparten av verdien går til eieren.', '. Cod beyond your own quota goes on it, and half its value goes to the owner.') + '</p>' +
        '<div class="ph-btncol">' + btn('lgCoEnd', a ? L('Trykk igjen for å bekrefte', 'Tap again to confirm') : L('Avslutt samarbeidet', 'End the cooperation'), a ? 'red' : 'alt', ' data-id="' + (+t.srv) + '"') + '</div>' +
        (a ? '<p class="ph-note">' + L('Det som er igjen av kvoten, går tilbake til eieren. Hjemmelen din kan ikke inngå i et nytt samarbeid i år.', 'What is left of the quota goes back to the owner. Your right cannot enter a new cooperation this year.') + '</p>' : '')); }
    else {
      const why = coNow(), offers = D ? (D.offers || []).filter(o => o.y === y) : [];
      h.push('<p class="ph-note">' + L('To medlemmer i lukket gruppe med hjemmelslengde under 11 m kan samarbeide om kvoten: den ene fisker den andres torskekvote, og de deler verdien av den torsken likt. Eierens båt ligger til kai så lenge det varer. Ett samarbeid per hjemmel per år.', 'Two members in the closed group with quota lengths under 11 m can cooperate on the quota: one fishes the other’s cod quota, and they split the value of that cod evenly. The owner’s boat lies in port while it lasts. One cooperation per right per year.') + '</p>');
      for (const o of offers){ const a = armed('coTake' + o.id);
        h.push('<div class="fr-row lg-ivr"><span><b>' + esc(coNm(o.user)) + '</b> · ' + coTonn(o.q) + ' ' + L('torsk', 'cod') + ' · ' + esc(HJ[o.hj] ? HJ[o.hj].hl : '') + '</span><span>' + btn('lgCoTake', a ? L('Trykk igjen', 'Tap again') : L('Fisk kvoten', 'Fish the quota'), a ? 'p' : '', ' data-id="' + (+o.id) + '"' + (why ? ' disabled' : '')) + '</span></div>'); }
      if (!offers.length) h.push('<p class="ph-note">' + (D ? L('Ingen i laget tilbyr kvoten sin nå.', 'Nobody in the club offers their quota now.') : L('Henter …', 'Loading …')) + '</p>');
      if (why) h.push('<p class="ph-note"><b>' + why + '</b></p>');
      else { const q = coopLend(S.lic, S.t / 60, quotaState().torsk), a = armed('coOffer'), hold = coHold();
        h.push('<div class="ph-btncol">' + btn('lgCoOffer', a ? L('Trykk igjen for å tilby ' + coTonn(q), 'Tap again to offer ' + coTonn(q)) : L('Tilby torskekvoten min til laget', 'Offer my cod quota to the club'), a ? 'p' : 'alt', q < COOP.min || hold ? ' disabled' : '') + '</div>' +
          (hold ? '<p class="ph-note">' + L(...hold) + '</p>' : q < COOP.min ? '<p class="ph-note">' + L('Du har under 500 kg igjen av torskekvoten: det er ingenting å tilby.', 'You have under 500 kg left of the cod quota: there is nothing to offer.') + '</p>'
            : a ? '<p class="ph-note">' + L('«' + S.boatName + '» blir liggende til kai til du trekker tilbudet eller samarbeidet er over. Hjemmelen kan bare være i ett samarbeid i år.', 'The «' + S.boatName + '» will lie in port until you take the offer back or the cooperation is over. The right can be in only one cooperation this year.') + '</p>' : '')); }
    }
    h.push(coSrc() + '</div>');
    return h.join('');
  }
  const CO_WHY = {grp:['Serveren har ikke fått med seg hjemmelen din ennå. Prøv igjen om et minutt.', 'The server has not got your right yet. Try again in a minute.'], have:['Du har alt vært i et kvotesamarbeid i år.', 'You have been in a quota cooperation this year already.'],
    empty:['Det er under 500 kg igjen å tilby.', 'There is under 500 kg left to offer.'], taken:['Et annet medlem tok kvoten først.', 'Another member took the quota first.'], gone:['Tilbudet er trukket tilbake.', 'The offer has been taken back.'], bad:['Det gikk ikke. Prøv igjen.', 'That did not work. Try again.']};
  const coSay = r => toast(CO_WHY[r] ? L(...CO_WHY[r]) : why(r));
  function coOffer(){
    if (coNow() || coHold()) return; const y = coY(), l = S.lic, H = S.t / 60, full = coopFull(l, H), q = coopLend(l, H, quotaState().torsk);
    rpc('lag2_coop_offer', {p_hj:l.id, p_y:y, p_q:Math.round(full)}, r => {
      if (r !== 'ok'){ if (r === 'grp' && typeof cloudSaveSoon === 'function') cloudSaveSoon(true); coSay(r); return; }
      l.lent = {y, srv:null, q:Math.round(q), used:0, name:''}; S.lgCoOn = 1; if (S.plan) S.plan = null; ev('lag2_coop_offer', {kg:Math.round(q)});
      if (typeof save === 'function') save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true); CO.at = 0; coFetch(true);
      toast(L('Kvoten er tilbudt laget.', 'The quota is offered to the club.')); });
  }
  function coTake(id){
    const o = CO.d && (CO.d.offers || []).find(q => +q.id === +id); if (!o || coNow()) return; const y = coY(), l = S.lic, H = S.t / 60, left = Math.max(0, Math.round(licQ({...l, coop:null, lent:null}, H).torsk + codCarry(l, H) - (quotaState().torsk || 0)));
    rpc('lag2_coop_take', {p_id:+id, p_hj:l.id, p_own_left:left}, r => {
      if (r !== 'ok'){ if (r === 'grp' && typeof cloudSaveSoon === 'function') cloudSaveSoon(true); CO.at = 0; coFetch(true); coSay(r); return; }
      // the owner counts as signed on (Jonas 07.12.2026): aboard as the NPC owner is, when there is room, without a share of the lot
      let c = null; if (S.crew.length + 1 < BOAT.crewMax){ c = Object.assign(genCrew(), {name:coNm(o.user), share:0, ask:0, morale:70, fatigue:10, traits:[], known:[true, true], coop:true}); S.crew.push(c); }
      l.coop = {y, id:o.hj, name:o.user || '', crew:c ? c.id : null, srv:+id, kg:o.q, used:0}; S.lgCoOn = 1; ev('lag2_coop_take', {kg:o.q});
      msg('Fiskarlag', 'Du fisker nå torskekvoten til ' + coNm(o.user) + ' (' + coTonn(o.q) + ') i kvotesamarbeid. Torsk ut over din egen kvote går på den, og halvparten av verdien går til eieren. Samarbeidet varer ut kvoteåret, eller til en av dere avslutter.', 'You now fish the cod quota of ' + coNm(o.user) + ' (' + coTonn(o.q) + ') in a quota cooperation. Cod beyond your own quota goes on it, and half its value goes to the owner. It lasts the quota year out, or until one of you ends it.');
      if (typeof save === 'function') save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true); CO.at = 0; coFetch(true); });
  }
  function coEnd(id){
    rpc('lag2_coop_end', {p_id:+id}, r => { if (r !== 'ok'){ coSay(r); return; }
      // (an offer nobody had taken is gone at once; one that was taken is over when the server's row says so, coSync)
      for (const q of coLics()){ const t = q.l.lent; if (t && t.srv === +id && !t.taken) q.l.lent = null; }
      ev('lag2_coop_end', {}); if (typeof save === 'function') save(); CO.at = 0; coFetch(true); });
  }
  // ---------- FL7: «Be laget» (steg 205; core/09r-lag.js LAG_HELP, supabase/migrations/20261208070000_lag2_help.sql; Jonas 08.12.2026:
  // «Det dobbelte», «Bare eget lager», «Bare ukas trinn») ----------
  // A member asks her lag for ice, bait or the mending of nets, and up to three others give one part each. The server holds every
  // ceiling and says the amounts; the stocks lie in the saves, so the giver's part is taken out of hers before the server is asked
  // (S.lgHp.out) and put back if it says no, or if the game was cut off and the server never got it (hpSync reads the asks she has
  // given to). The one who asked fetches her parts in two steps (S.lgHp.upto); what does not fit aboard waits (S.lgHp.pend).
  const HP = {d:null, at:0, busy:false, offAt:0, claiming:false, giving:false, tows:[], towAt:0, towBusy:false};
  const hpOff = () => HP.offAt > 0 && Date.now() - HP.offAt < 600000;
  const HP_K = {is:['is', 'ice'], agn:['agn', 'bait'], bot:['bøting av garn', 'net mending']};
  const hpBait = k => BAITS[k] ? L(BAITS[k].no.toLowerCase(), BAITS[k].en.toLowerCase()) : L('agn', 'bait');
  const hpQty = (kind, sub) => kind === 'is' ? LAG_HELP.qty.is + ' kg ' + L('is', 'ice') : kind === 'agn' ? LAG_HELP.qty.agn + ' kg ' + (sub ? hpBait(sub) : L('agn', 'bait')) : L('bøting av garn', 'net mending');
  const hpSave = () => { if (typeof save === 'function') save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true); };
  function hpFetch(force){
    if (!cloudOn() || held() || G.off || hpOff() || HP.busy || !(lag() || S.lgHp) || (!force && Date.now() - HP.at < (appOpen() ? 60000 : 600000))) return;
    HP.busy = true;
    cloudRpc('lag2_help_get', {}).then(d => { HP.d = d && typeof d === 'object' ? d : null; HP.at = Date.now(); HP.offAt = 0; if (HP.d) hpSync(HP.d); rerender(); })
      .catch(e => { HP.at = Date.now(); if (/ 404$/.test(e.message)) HP.offAt = Date.now(); })
      .finally(() => { HP.busy = false; });
  }
  // what went aboard, said once
  function hpPutMsg(o, from){
    const no = [], en = [];
    if (o.is > 0){ no.push(fmt(o.is, 0) + ' kg is'); en.push(fmt(o.is, 0) + ' kg of ice'); }
    if (o.agn > 0){ no.push(fmt(o.agn, 0) + ' kg agn'); en.push(fmt(o.agn, 0) + ' kg of bait'); }
    if (o.bot > 0){ no.push('bøting av ' + o.nets + ' garn'); en.push('mending of ' + o.nets + ' nets'); }
    if (!no.length) return;
    const P = lagHelpState().pend, wait = P.is > 0 || P.bot > 0;
    msg('Fiskarlag', (from ? from + ' i laget har gitt deg en hjelpende hånd. ' : '') + 'Om bord nå: ' + no.join(', ') + '.' + (wait ? ' Resten venter til det er plass om bord, eller garn som trenger bøting.' : ''),
      (from ? from + ' in the club gave you a hand. ' : '') + 'Aboard now: ' + en.join(', ') + '.' + (wait ? ' The rest waits until there is room aboard, or nets that need mending.' : ''));
  }
  function hpSync(D){
    const me = String(CLOUD.user && CLOUD.user.id || ''), H = lagHelpState(); let ch = false;
    if (H.u && H.u !== me){ H.upto = 0; H.out = []; ch = true; }   // (a save that came from another account starts from none)
    H.u = me;
    // a part of hers that was on its way when the game was cut off: given, if the server has it; else back in her stock
    if (!HP.giving && Array.isArray(D.gave)){
      for (const o of H.out.slice()){ if (Date.now() - (o.at || 0) < 20000) continue;
        if (D.gave.includes(o.h)){ if (typeof achAdd === 'function') achAdd('hjelp'); } else lagHelpMove(o.k, o.s, 1);
        H.out.splice(H.out.indexOf(o), 1); ch = true; }
    }
    const put = lagHelpPut(); if (put.is || put.agn || put.bot){ ch = true; hpPutMsg(put, ''); }
    if (ch) hpSave();
    hpClaim(D);
  }
  function hpClaim(D){
    const due = D && D.due; if (!due || !(due.n > 0) || HP.claiming || !cloudOn()) return;
    const H = lagHelpState(), after = H.upto;
    if (due.upto <= after){ cloudRpc('lag2_help_done', {p_upto:after}).catch(() => {}); return; }   // (in the save, but the server was not told: said now)
    HP.claiming = true;
    cloudRpc('lag2_help_claim', {p_after:after}).then(r => {
      if (!(r && r.ok && r.upto > H.upto)) return null;
      lagHelpGot(r.rows); H.upto = r.upto;
      const who = [...new Set((r.rows || []).map(x => coNm(x.user)))].slice(0, 3).join(', '), put = lagHelpPut();
      if (put.is || put.agn || put.bot) hpPutMsg(put, who);
      else msg('Fiskarlag', who + ' i laget har gitt deg en hjelpende hånd. Det venter til det er plass om bord, eller garn som trenger bøting.', who + ' in the club gave you a hand. It waits until there is room aboard, or nets that need mending.');
      ev('lag2_fatt', {n:(r.rows || []).length}); hpSave(); if (typeof refreshAll === 'function') refreshAll();
      return cloudRpc('lag2_help_done', {p_upto:r.upto}).catch(() => {});
    }).catch(() => {}).finally(() => { HP.claiming = false; });
  }
  const HP_WHY = {open:['Du har alt et spørsmål om det samme ute.', 'You already have an ask for the same out.'], max:['Du har spurt tre ganger det siste døgnet. Prøv igjen senere.', 'You have asked three times in the last day. Try again later.'],
    lag:['Du er ikke med i et fiskarlag.', 'You are not in a fishing club.'], bad:['Det kan ikke gis.', 'That cannot be given.'], gone:['Spørsmålet er ikke lenger åpent.', 'The ask is no longer open.'],
    self:['Du kan ikke gi til ditt eget spørsmål.', 'You cannot give to your own ask.'], full:['Tre medlemmer har alt gitt.', 'Three members have already given.'], again:['Du har alt gitt til dette spørsmålet.', 'You have already given to this ask.'],
    cap:['Medlemmet har fått det laget kan gi på ett døgn.', 'The member has got what the club can give in a day.']};
  HP_WHY.gmax = ['Du har gitt ti ganger det siste døgnet. Takk! Prøv igjen senere.', 'You have given ten times in the last day. Thank you! Try again later.'];
  const hpSay = (r, give) => toast(give && r === 'max' ? L(...HP_WHY.gmax) : HP_WHY[r] ? L(...HP_WHY[r]) : why(r));
  function hpAsk(kind){
    if (!cloudOn() || !LAG_HELP.qty[kind]) return;
    cloudRpc('lag2_help_ask', {p_kind:kind}).then(r => { if (r === 'ok'){ ev('lag2_be', {k:kind}); toast(L('Spørsmålet står i laget et døgn, eller til tre har gitt.', 'The ask stands in the club for a day, or until three have given.')); } else hpSay(r, false); hpFetch(true); })
      .catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  // why she cannot give to this ask now (a text), or null
  function hpNo(a){
    if (lagHelpHave(a.kind)) return null;
    return a.kind === 'is' ? L('Du har ikke ' + LAG_HELP.qty.is + ' kg is om bord.', 'You do not have ' + LAG_HELP.qty.is + ' kg of ice aboard.') : L('Du har ikke ' + LAG_HELP.qty.agn + ' kg av ett agn om bord.', 'You do not have ' + LAG_HELP.qty.agn + ' kg of one bait aboard.');
  }
  function hpGive(id){
    const a = HP.d && (HP.d.asks || []).find(x => +x.id === +id); if (!a || a.me || HP.giving || !cloudOn()) return;
    const sub = lagHelpHave(a.kind); if (!sub){ toast(hpNo(a)); return; }
    const H = lagHelpState(), o = {h:+a.id, k:a.kind, s:a.kind === 'agn' ? sub : '', at:Date.now()};
    if (!lagHelpMove(o.k, o.s, -1)) return;
    H.out.push(o); hpSave(); HP.giving = true;
    cloudRpc('lag2_help_give', {p_id:o.h, p_sub:o.s}).then(r => {
      const i = H.out.indexOf(o); if (i >= 0) H.out.splice(i, 1);
      if (r === 'ok'){ if (typeof achAdd === 'function') achAdd('hjelp'); ev('lag2_gi', {k:o.k});
        toast(L('Du ga ' + hpQty(o.k, o.s) + ' til ' + coNm(a.user) + '. 2 poeng til lagets uke.', 'You gave ' + hpQty(o.k, o.s) + ' to ' + coNm(a.user) + '. 2 points to the club’s week.')); G.av.at = 0; }
      else { lagHelpMove(o.k, o.s, 1); hpSay(r, true); }
      hpSave(); if (typeof refreshAll === 'function') refreshAll();
    }).catch(() => toast(L('Fikk ikke kontakt. Spillet sjekker om gaven kom fram.', 'No connection. The game checks whether the gift got through.')))   // (hpSync settles it)
      .finally(() => { HP.giving = false; o.at = 0; hpFetch(true); });
  }
  function hpThank(id){ cloudRpc('lag2_help_thank', {p_id:+id}).then(r => { if (r === 'ok'){ ev('lag2_takk', {}); const g = HP.d && (HP.d.got || []).find(x => +x.id === +id); if (g) g.thanked = true; rerender(); } }).catch(() => {}); }
  const hpAge = s => { const m = Math.round((+s || 0) / 60); return m < 1 ? L('nå', 'now') : m < 60 ? m + ' min' : Math.round(m / 60) + ' ' + L('t', 'h'); };
  function hpCard(){
    hpFetch(false);
    if (hpOff() || !lag()) return '';
    const D = HP.d, h = ['<div class="ph-card lg-hp"><div class="fr-row"><h4>' + L('Be laget', 'Ask the club') + '</h4><small>' + L('is, agn eller bøting', 'ice, bait or mending') + '</small></div>'];
    lagHelpState();   // (one who has asked has the state in her save, so her parts are fetched also after she has left the lag)
    if (!D || !D.lag){ h.push('<p class="ph-note">' + L('Henter …', 'Loading …') + '</p></div>'); return h.join(''); }
    const asks = D.asks || [], mine = asks.filter(a => a.me), left = D.left || {}, P = lagHelpState().pend;
    h.push('<div class="lg-hpb">' + ['is', 'agn', 'bot'].map(k => btn('lgHpAsk', L('Be om ' + HP_K[k][0], 'Ask for ' + HP_K[k][1]), 'alt', ' data-k="' + k + '"' + (mine.some(a => a.kind === k) || !(left.asks > 0) ? ' disabled' : ''))).join('') + '</div>');
    h.push('<p class="ph-note">' + (left.asks > 0 ? L('Du kan spørre ' + left.asks + (left.asks === 1 ? ' gang' : ' ganger') + ' til det neste døgnet.', 'You can ask ' + left.asks + (left.asks === 1 ? ' more time' : ' more times') + ' in the next day.') : L('Du har spurt tre ganger det siste døgnet.', 'You have asked three times in the last day.')) + '</p>');
    { const B = S.pgear ? baitOf(S.pgear) : {}, bk = Object.keys(B).filter(k => BAITS[k] && B[k] >= 1).sort((x, y) => B[y] - B[x])[0];   // (what a gift is taken from, said before she taps)
      h.push('<p class="ph-note">' + L('Om bord nå: ', 'Aboard now: ') + fmt(S.boat.ice || 0, 0) + ' kg ' + L('is', 'ice') + (bk ? L(' og ', ' and ') + fmt(B[bk], 0) + ' kg ' + hpBait(bk) : L(', ikke noe agn', ', no bait')) + '.</p>'); }
    for (const a of asks){
      const no = a.me || a.mine ? null : hpNo(a), what = HP_K[a.kind] ? L(...HP_K[a.kind]) : esc(a.kind);
      h.push('<div class="fr-row lg-hpr"><span><b>' + (a.me ? L('Du', 'You') : esc(nm(a))) + '</b> ' + L('ber om ', a.me ? 'ask for ' : 'asks for ') + what + ' · ' + (+a.n) + L(' av ', ' of ') + (+a.per || LAG_HELP.per) + L(' gaver gitt', ' gifts given') + ' · ' + hpAge(a.age) + '</span><span>' +
        (a.me ? '' : a.mine ? '<small>' + L('Du har gitt', 'You have given') + '</small>' : btn('lgHpGive', L('Gi ', 'Give ') + hpQty(a.kind, a.kind === 'agn' ? lagHelpHave('agn') : ''), 'p', ' data-id="' + (+a.id) + '"' + (no || !(left.gifts > 0) || HP.giving ? ' disabled' : ''))) + '</span></div>' +
        (no ? '<p class="ph-note lg-hpn">' + no + '</p>' : ''));
    }
    if (!asks.length) h.push('<p class="ph-note">' + L('Ingen i laget ber om noe nå.', 'Nobody in the club is asking for anything now.') + '</p>');
    for (const g of (D.got || []).slice(0, 6)) h.push('<div class="fr-row lg-hpr lg-hpg"><span><b>' + esc(coNm(g.user)) + '</b> ' + L('ga deg ', 'gave you ') + hpQty(g.kind, g.sub) + ' · ' + hpAge(g.age) + '</span><span>' +
      (g.thanked ? '<small>' + L('Takket', 'Thanked') + '</small>' : btn('lgHpThank', L('Takk', 'Thanks'), '', ' data-id="' + (+g.id) + '"')) + '</span></div>');
    for (const g of (D.thanks || []).slice(0, 4)) h.push('<p class="ph-note lg-hpt"><b>' + esc(coNm(g.user)) + '</b> ' + L('takker for ', 'says thanks for the ') + (HP_K[g.kind] ? L(...HP_K[g.kind]) : '') + '.</p>');
    const pa = Object.values(P.agn).reduce((a, v) => a + (+v || 0), 0);
    if (P.is > 0 || P.bot > 0 || pa > 0) h.push('<p class="ph-note">' + L('Venter på plass om bord: ', 'Waiting for room aboard: ') + [P.is > 0 ? fmt(P.is, 0) + ' kg ' + L('is', 'ice') : '', pa > 0 ? fmt(pa, 0) + ' kg ' + L('agn', 'bait') : '', P.bot > 0 ? L('bøting av garn', 'net mending') : ''].filter(Boolean).join(', ') + '.</p>');
    h.push('<p class="ph-note">' + L('Én gave er ' + LAG_HELP.qty.is + ' kg is eller ' + LAG_HELP.qty.agn + ' kg agn fra det du har om bord, eller bøting av garn, som er arbeid og ikke koster deg noe. Inntil tre medlemmer gir til hvert spørsmål. Hver gave gir ' + LAG_HELP.pts + ' poeng til lagets uke, høyst ' + LAG_HELP.ptsMax + ' i uka.',
      'One gift is ' + LAG_HELP.qty.is + ' kg of ice or ' + LAG_HELP.qty.agn + ' kg of bait from what you have aboard, or net mending, which is work and costs you nothing. Up to three members give to each ask. Each gift gives ' + LAG_HELP.pts + ' points to the club’s week, ' + LAG_HELP.ptsMax + ' a week at the most.') +
      (D.gp > 0 ? ' ' + L('Du har gitt ' + D.gp + ' poeng denne uka.', 'You have given ' + D.gp + ' points this week.') : '') + '</p></div>');
    return h.join('');
  }
  // ---------- the rest of FL4b: the lag's quotas (steg 209; core/09r-lag.js lagKvRows, supabase/migrations/20261208100000_lag2_kvote.sql;
  // Jonas 08.12.2026: «Medlemmet slår det på») ----------
  // A member who chooses to shows the lag how much she has left of each species. Nothing is sent before she has tapped «Vis kvotene
  // mine til laget», and turning it off forgets it on the server at once. While it is on her game says the rows again when they have
  // changed (to the nearest ten kilos). The card lists the members who show theirs and the lag's sum, and «Avtaler» says the sum by
  // each offer, so the formann sees what the lag has quota for when he signs.
  const KV = {d:null, at:0, busy:false, offAt:0, putting:false, gen:0, full:null, fullAt:0};   // (gen: counted up at each tap, so an answer asked for before the tap never turns it on or off)
  const kvOff = () => KV.offAt > 0 && Date.now() - KV.offAt < 600000;
  const kvKey = rows => rows.map(r => r.sp + ':' + Math.round(r.left / 10) + ':' + Math.round(r.limit / 10)).join(',');
  function kvFetch(force){
    if (!cloudOn() || held() || G.off || kvOff() || KV.busy || !lag() || (!force && Date.now() - KV.at < (appOpen() ? 120000 : 600000))) return;
    KV.busy = true; const gen = KV.gen;
    cloudRpc('lag2_kvote_get', {}).then(d => { if (gen !== KV.gen) return;   // (she tapped while it was on its way: asked again below)
        KV.d = d && typeof d === 'object' ? d : null; KV.at = Date.now(); KV.offAt = 0; if (KV.d && KV.d.lag) kvSync(KV.d); rerender(); })
      .catch(e => { KV.at = Date.now(); if (/ 404$/.test(e.message)) KV.offAt = Date.now(); })
      .finally(() => { KV.busy = false; if (gen !== KV.gen){ KV.at = 0; kvFetch(true); } });
  }
  // the server's «on» is the truth (another device may have turned it on or off); mine are said again when they have changed
  function kvSync(D){
    const K = lagKvState(), me = String(CLOUD.user && CLOUD.user.id || '');
    if (K.u && K.u !== me){ K.on = false; K.sent = ''; }
    K.u = me;
    if (!!D.on !== K.on){ K.on = !!D.on; if (!K.on) K.sent = ''; }
    // (said again when they have changed, and once a day while they have not, so one whose numbers stand still is not dropped as old)
    if (K.on){ const mine = (D.rows || []).find(x => x.me); kvPut(!mine || mine.days > 0); }
  }
  function kvPut(force, done){
    const K = lagKvState(); if (!K.on || KV.putting || !cloudOn() || held()){ if (done) done(null); return; }
    const rows = lagKvRows(S.t / 60), key = kvKey(rows); if (!force && key === K.sent) return;
    KV.putting = true; const gen = KV.gen;
    cloudRpc('lag2_kvote_put', {p_q:rows}).then(r => {
      // (turned off while this was on its way: what it wrote is taken away again)
      if (gen !== KV.gen && !K.on){ cloudRpc('lag2_kvote_off', {}).catch(() => {}); return; }
      if (r === 'ok') K.sent = key; else { K.on = false; K.sent = ''; }
      if (done) done(r); }).catch(() => { if (done) done(null); }).finally(() => { KV.putting = false; });
  }
  function kvSet(on){
    if (!cloudOn() || held()) return; const K = lagKvState(); KV.gen++;
    // (on: said to her when the server has it, not before)
    if (on){ if (KV.putting){ toast(L('Vent litt og prøv igjen.', 'Wait a moment and try again.')); return; } K.on = true; K.sent = '';
      kvPut(true, r => { if (r === 'ok'){ ev('lag2_kvote', {on:1}); toast(L('Laget ser nå hvor mye kvote du har igjen.', 'The club now sees how much quota you have left.')); }
        else { K.on = false; K.sent = ''; toast(r ? why(r) : L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')); }
        hpSave(); KV.at = 0; kvFetch(true); rerender(); }); return; }
    K.on = false; K.sent = '';
    cloudRpc('lag2_kvote_off', {}).then(r => { if (r === 'ok'){ K.on = false; K.sent = ''; ev('lag2_kvote', {on:0}); if (KV.d){ KV.d.on = false; KV.d.rows = (KV.d.rows || []).filter(x => !x.me); } hpSave();
        toast(L('Laget ser ikke kvotene dine lenger.', 'The club no longer sees your quotas.')); KV.at = 0; kvFetch(true); } else toast(why(r)); rerender(); })
      .catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  const kvKg = kg => kg >= 10000 ? tonn(kg) : fmt(kg, 0) + ' kg';
  // by an offer on «Avtaler»: what the members who show their quotas have left of the species
  // (only where the quota is: the cod, the haddock and the saithe of the members are quotas north of 62° N)
  function kvSumTxt(sp, p){
    const s = KV.d && KV.d.lag && KV.d.sum && KV.d.sum[sp]; if (!s || !(s.n > 0) || (sp !== 'snokrabbe' && p && !n62(p))) return '';
    return ' · <small class="lg-kvs">' + L('laget har ' + kvKg(s.left) + ' kvote igjen (' + s.n + (s.n === 1 ? ' medlem' : ' medlemmer') + ' viser)', 'the club has ' + kvKg(s.left) + ' of quota left (' + s.n + (s.n === 1 ? ' member' : ' members') + ' showing)') + '</small>';
  }
  function kvCard(){
    kvFetch(false);
    if (kvOff() || !lag()) return '';
    const D = KV.d, K = lagKvState(), on = D ? !!D.on : K.on, h = ['<div class="ph-card lg-kvl"><div class="fr-row"><h4>' + L('Lagets kvoter', 'The club’s quotas') + '</h4><small>' + (on ? L('du viser dine', 'you show yours') : L('du viser ikke dine', 'you do not show yours')) + '</small></div>'];
    if (D && !D.lag) return '';   // (the server says she has no lag to show them to: an account that cannot be in one now)
    if (!D){ h.push('<p class="ph-note">' + L('Henter …', 'Loading …') + '</p></div>'); return h.join(''); }
    const rows = D.rows || [], sum = D.sum || {}, sps = Object.keys(sum).sort((a, b) => (sum[b].left || 0) - (sum[a].left || 0));
    if (sps.length) h.push('<p><b>' + L('Laget har igjen: ', 'The club has left: ') + '</b>' + sps.map(sp => esc(spNm(sp).toLowerCase()) + ' ' + kvKg(sum[sp].left)).join(' · ') + '</p>');
    for (const x of rows) h.push('<p class="ph-note lg-kvr"><b>' + esc(x.me ? L('Deg', 'You') : coNm(x.user)) + '</b>: ' +
      ((x.q || []).length ? (x.q || []).map(r => esc(spNm(r.sp).toLowerCase()) + ' ' + kvKg(r.left) + L(' av ', ' of ') + kvKg(r.limit)).join(' · ') : L('ingen kvote på båten nå', 'no quota on the boat now')) +
      (x.days > 0 ? ' <small>(' + (x.days === 1 ? L('i går', 'yesterday') : L('for ' + x.days + ' døgn siden', x.days + ' days ago')) + ')</small>' : '') + '</p>');
    if (!rows.length) h.push('<p class="ph-note">' + L('Ingen i laget viser kvotene sine ennå.', 'Nobody in the club shows their quotas yet.') + '</p>');
    h.push('<p class="ph-note">' + (on ? L('Laget ser hvor mye du har igjen av hver art på båten du følger, og kvoten den har. Ingenting annet. Slår du det av, glemmes det med en gang.', 'The club sees how much you have left of each species on the boat you follow, and the quota it has. Nothing else. If you turn it off, it is forgotten at once.')
      : L('Vil du vise laget hvor mye kvote du har igjen av hver art? Da ser formannen hva laget har kvote til når han tegner avtaler. Ingenting deles før du trykker, og du kan slå det av når som helst.', 'Do you want to show the club how much quota you have left of each species? Then the chair sees what the club has quota for when he signs agreements. Nothing is shared before you tap, and you can turn it off at any time.')) + '</p>' +
      '<div class="ph-btncol">' + btn('lgKvOn', on ? L('Slutt å vise kvotene mine', 'Stop showing my quotas') : L('Vis kvotene mine til laget', 'Show my quotas to the club'), on ? 'alt' : 'p', ' data-on="' + (on ? 0 : 1) + '"') + '</div></div>');
    return h.join('');
  }
  // ---------- FL8: fadder and recruitment (steg 206; core/09r-lag.js LAG_FAD, supabase/migrations/20261208080000_lag2_fadder.sql; Jonas
  // 08.12.2026: «Heder og ukepoeng», «Alle deler, modus styrer», «Bare haker, med beskjed») ----------
  // Every member shares a link into the lag (ui/10f-cloud.js keeps the code and hands it in). A member with ten years of sea time
  // takes apprentices: she sees the ticks of «Første uke på sjøen» of the new members she is fadder for, and gives the first ice and
  // bait from her own stock (taken out before the server is asked, S.lgFad.out, and put back if it says no or never got it; the
  // apprentice fetches it as every part of «Be laget»). The apprentice is told who her fadder is before her game says anything
  // (S.lgSeen), and can turn it off. The server counts what gives honour: the badges read its numbers.
  const FD = {d:null, at:0, busy:false, offAt:0, giving:false, putting:false, link:null, linkBusy:false, linkAt:0};
  const fdOff = () => FD.offAt > 0 && Date.now() - FD.offAt < 600000;
  function fdFetch(force){
    if (!cloudOn() || held() || G.off || fdOff() || FD.busy || !lag() || (!force && Date.now() - FD.at < (appOpen() ? 60000 : 600000))) return;
    FD.busy = true;
    cloudRpc('lag2_fadder_get', {}).then(d => { FD.d = d && typeof d === 'object' ? d : null; FD.at = Date.now(); FD.offAt = 0; if (FD.d) fdSync(FD.d); rerender(); })
      .catch(e => { FD.at = Date.now(); if (/ 404$/.test(e.message)) FD.offAt = Date.now(); })
      .finally(() => { FD.busy = false; });
  }
  function fdLink(force){
    if (!cloudOn() || held() || G.off || fdOff() || FD.linkBusy || !lag() || (!force && Date.now() - FD.linkAt < (FD.link ? 600000 : 60000))) return;   // (no link, or a call that failed: asked again in a minute, not at every drawing)
    FD.linkBusy = true;
    cloudRpc('lag2_lenke_get', {}).then(r => { FD.link = r && r.ok ? r : null; FD.linkAt = Date.now(); rerender(); })
      .catch(e => { FD.linkAt = Date.now(); if (/ 404$/.test(e.message)) FD.offAt = Date.now(); })
      .finally(() => { FD.linkBusy = false; });
  }
  function fdSync(D){
    const me = String(CLOUD.user && CLOUD.user.id || ''), F = lagFadState(), seen = S.lgSeen || (S.lgSeen = {}), M = D.max || LAG_FAD; let ch = false;
    if (F.u && F.u !== me){ F.out = []; F.sent = ''; F.to = ''; for (const k of Object.keys(seen)) if (/^[flcv][0-9a-f]{10}/.test(k)) delete seen[k]; ch = true; }   // (a save that came from another account starts from none, and is told of its fadder anew)
    F.u = me;
    // the honour: the server's counts, never lower than what the save has
    if (typeof achState === 'function'){ const A = achState(), n = +D.n || 0, v = +(D.verv && D.verv.total) || 0;
      if (n > (A.c.fadder || 0)){ A.c.fadder = n; ch = true; } if (v > (A.c.lverv || 0)){ A.c.lverv = v; ch = true; } }
    // the first ice and bait that was on its way when the game was cut off: given, if the server has it; else back in her stock
    if (!FD.giving && Array.isArray(D.gave)){
      for (const o of F.out.slice()){ if (Date.now() - (o.at || 0) < 20000) continue;
        if (D.gave.includes(o.t)){ if (typeof achAdd === 'function') achAdd('hjelp', 2); } else lagFadMove(o.s, 1);
        F.out.splice(F.out.indexOf(o), 1); ch = true; }
    }
    // the ones who came by my link, said once each
    for (const v of (D.verv && D.verv.rows || [])){ if (v.st === 'wait' || seen['v' + v.id]) continue; seen['v' + v.id] = 1; ch = true; const who = coNm(v.user);
      if (v.st === 'ok') msg('Fiskarlag', who + ' kom inn i laget med lenka di og har levert fisk. ' + M.vpts + ' poeng til lagets uke.', who + ' came into the club by your link and has landed fish. ' + M.vpts + ' points to the club’s week.');
      else msg('Fiskarlag', who + ' kom inn i laget med lenka di. Du har alt fått poeng for ' + M.vweek + ' nye denne uka, så denne gir ingen.', who + ' came into the club by your link. You already have points for ' + M.vweek + ' new members this week, so this one gives none.'); }
    // my apprentices: a new one, and a chapter one of them has completed
    for (const x of (D.laer || [])){ const who = coNm(x.user);
      if (!seen['l' + x.id]){ seen['l' + x.id] = 1; ch = true; msg('Fiskarlag', who + ' er ny i laget, og du er fadderen. Se kortet «Lærlinger» i Fiskarlag-appen: der kan du gi første is og agn.', who + ' is new in the club, and you are the mentor. See the card «Apprentices» in the Fiskarlag app: there you can give the first ice and bait.'); }
      for (const c of (x.ch || [])) if (ACH_CH[c] && !seen['c' + x.id + c]){ seen['c' + x.id + c] = 1; ch = true;
        msg('Fiskarlag', 'Lærlingen din ' + who + ' har fullført kapittelet «' + ACH_CH[c][0] + '».', 'Your apprentice ' + who + ' has completed the chapter «' + ACH_CH[c][1] + '».'); } }
    // my fadder: told first, and only after that does my game say which milestones are taken
    const f = D.fadder;
    if (f && !seen['f' + f.id]){ seen['f' + f.id] = 1; ch = true;
      msg('Fiskarlag', coNm(f.user) + ' i laget er fadderen din. Fadderen ser hvilke milepæler i «Første uke på sjøen» du har tatt, bare hakene og ingen tall. Du kan slå det av i Fiskarlag-appen.',
        coNm(f.user) + ' in the club is your mentor. The mentor sees which milestones of «First week at sea» you have taken, the ticks only and no numbers. You can turn it off in the Fiskarlag app.'); }
    else if (f && f.vis && !FD.putting){ const t = lagFadTicks(), key = t.join(',');
      if (key !== F.sent || F.to !== f.id){ FD.putting = true;
        cloudRpc('lag2_laer_put', {p_d:t, p_to:f.id}).then(r => { if (r && r.ok){ F.sent = key; F.to = f.id; hpSave(); } }).catch(() => {}).finally(() => { FD.putting = false; }); } }
    if (ch){ hpSave(); if (typeof achCheck === 'function') achCheck(); }
  }
  const FD_WHY = {years:['Du trenger ti års fartstid for å ta imot lærlinger.', 'You need ten years of sea time to take apprentices.'], lag:['Du er ikke med i et fiskarlag.', 'You are not in a fishing club.'],
    gone:['Spilleren er ikke lærlingen din i laget nå.', 'The player is not your apprentice in the club now.'], again:['Lærlingen har alt fått første is og agn.', 'The apprentice has already got the first ice and bait.'],
    max:['Du har gitt ti ganger det siste døgnet. Prøv igjen senere.', 'You have given ten times in the last day. Try again later.'], cap:['Lærlingen har fått det laget kan gi på ett døgn. Prøv igjen i morgen.', 'The apprentice has got what the club can give in a day. Try again tomorrow.'],
    bad:['Det agnet kan ikke gis.', 'That bait cannot be given.']};
  const fdSay = r => toast(FD_WHY[r] ? L(...FD_WHY[r]) : why(r));
  function fdSet(on){
    if (!cloudOn()) return;
    cloudRpc('lag2_fadder_set', {p_on:!!on}).then(r => { if (r === 'ok'){ ev('lag2_fadder', {on:on ? 1 : 0}); if (FD.d) FD.d.on = !!on;
        toast(on ? L('Du tar imot lærlinger. Nye i laget kan få deg som fadder.', 'You take apprentices. New members can get you as their mentor.') : L('Du tar ikke imot nye lærlinger.', 'You take no new apprentices.')); } else fdSay(r); fdFetch(true); rerender(); })
      .catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  function fdVis(on){
    if (!cloudOn()) return;
    cloudRpc('lag2_laer_vis', {p_on:!!on}).then(r => { if (r === 'ok'){ ev('lag2_laer_vis', {on:on ? 1 : 0}); const F = lagFadState(); F.sent = ''; if (FD.d && FD.d.fadder) FD.d.fadder.vis = !!on; hpSave();
        toast(on ? L('Fadderen ser hvilke milepæler du har tatt.', 'The mentor sees which milestones you have taken.') : L('Fadderen ser ikke milepælene dine lenger.', 'The mentor no longer sees your milestones.')); } else toast(why(r)); fdFetch(true); rerender(); })
      .catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  const fdNeed = () => L('Du trenger ' + LAG_HELP.qty.is + ' kg is og ' + LAG_HELP.qty.agn + ' kg av ett agn om bord.', 'You need ' + LAG_HELP.qty.is + ' kg of ice and ' + LAG_HELP.qty.agn + ' kg of one bait aboard.');
  function fdGift(hid){
    const x = FD.d && (FD.d.laer || []).find(q => q.id === hid); if (!x || x.gift || FD.giving || !cloudOn()) return;
    const sub = lagFadHave(); if (!sub){ toast(fdNeed()); return; }
    const F = lagFadState(), o = {t:hid, s:sub, at:Date.now()};
    if (!lagFadMove(sub, -1)) return;
    F.out.push(o); hpSave(); FD.giving = true;
    cloudRpc('lag2_fadder_gift', {p_target:hid, p_sub:sub}).then(r => {
      const i = F.out.indexOf(o); if (i >= 0) F.out.splice(i, 1);
      if (r === 'ok'){ if (typeof achAdd === 'function') achAdd('hjelp', 2); ev('lag2_fadder_gi', {}); x.gift = true; G.av.at = 0;
        toast(L('Du ga ' + coNm(x.user) + ' ' + LAG_HELP.qty.is + ' kg is og ' + LAG_HELP.qty.agn + ' kg ' + hpBait(sub) + '.', 'You gave ' + coNm(x.user) + ' ' + LAG_HELP.qty.is + ' kg of ice and ' + LAG_HELP.qty.agn + ' kg of ' + hpBait(sub) + '.')); }
      else { lagFadMove(sub, 1); fdSay(r); }
      hpSave(); if (typeof refreshAll === 'function') refreshAll();
    }).catch(() => toast(L('Fikk ikke kontakt. Spillet sjekker om gaven kom fram.', 'No connection. The game checks whether the gift got through.')))   // (fdSync settles it)
      .finally(() => { FD.giving = false; o.at = 0; fdFetch(true); });
  }
  async function fdShare(){
    const K = FD.link, g = lag(); if (!g) return;
    if (!K || !K.code){ fdLink(true); toast(L('Henter lenka. Trykk igjen om litt.', 'Fetching the link. Tap again in a moment.')); return; }
    const url = lagLinkUrl(K.code), text = L('Bli med i ' + full(peerName(g.name)) + ' i Det Store Blå.', 'Join ' + full(peerName(g.name)) + ' in The Cold Blue.');
    ev('lag2_lenke_del', {});
    try { if (navigator.share){ await navigator.share({title:gameName(S.lang), text, url}); return; } } catch (e){ if (e && e.name === 'AbortError') return; }
    try { await navigator.clipboard.writeText(url); toast(L('Lenka er kopiert.', 'The link is copied.')); }
    catch (e){ const i = document.getElementById('lgLink'); if (i){ i.focus(); i.select(); } toast(L('Kopier lenka i feltet.', 'Copy the link in the field.')); }
  }
  // «Få med flere»: the link for every member, and what it does in this lag for her; the formann's and the board's invitations under it
  function vervCard(g, r, iv){
    if (!fdOff()) fdLink(false);
    const K = FD.link, V = FD.d && FD.d.verv, M = (FD.d && FD.d.max) || LAG_FAD, dead = g.mode === 'closed' && r < 1, h = ['<div class="ph-card lg-verv"><h4>' + L('Få med flere', 'Get more to join') + '</h4>'];
    if (!fdOff()){
      h.push('<p class="ph-note">' + (g.mode === 'open' ? L('Del lenka til laget. Den som åpner den og registrerer seg, blir med i laget etter første tur.', 'Share the link to the club. Whoever opens it and signs up joins the club after the first trip.')
        : r >= 1 ? L('Del lenka til laget. Lenka di er en invitasjon: den som åpner den og registrerer seg, blir med i laget.', 'Share the link to the club. Your link is an invitation: whoever opens it and signs up joins the club.')
        : g.mode === 'ask' ? L('Del lenka til laget. Laget tar inn etter søknad, så den som åpner lenka di, søker om plass. Lenker fra formannen og styret slipper rett inn.', 'Share the link to the club. The club takes members by request, so whoever opens your link asks for a place. Links from the chair and the board let them straight in.')
        : L('Laget tar bare inn inviterte. Bare lenker fra formannen og styret slipper noen inn.', 'The club takes the invited only. Only links from the chair and the board let anyone in.')) + '</p>');
      if (!dead){
        h.push('<div class="ph-btncol">' + btn('lgShare', L('Del lenka til laget', 'Share the link to the club'), 'p') + '</div>');
        if (K && K.code) h.push('<div class="fr-add lg-find" style="margin-top:8px"><input id="lgLink" readonly aria-label="' + L('Lenka til laget', 'The link to the club') + '" value="' + esc(lagLinkUrl(K.code)) + '"></div>');
        h.push('<p class="ph-note">' + L('En ny spiller som kommer inn med lenka di og leverer fisk, gir ' + M.vpts + ' poeng til lagets uke. Høyst ' + M.vweek + ' i uka teller.', 'A new player who comes in by your link and lands fish gives ' + M.vpts + ' points to the club’s week. ' + M.vweek + ' a week count at the most.') +
          (V ? ' ' + L('Denne uka: ' + (+V.week || 0) + ' av ' + M.vweek + '.', 'This week: ' + (+V.week || 0) + ' of ' + M.vweek + '.') : '') + '</p>');
      }
    }
    if (r >= 1) h.push('<p class="ph-note">' + L('Du kan også trykke på båten til en spiller i kartet og velge «Inviter til laget», eller invitere en venn fra Venner-appen.', 'You can also tap a player’s boat on the chart and choose «Invite to the club», or invite a friend from the Friends app.') + '</p>' +
      iv.map(q => '<div class="fr-row lg-ivr"><span>' + esc(nm(q)) + ' · ' + L('invitert', 'invited') + '</span><span>' + btn('lgUnInv', L('Angre', 'Withdraw'), 'alt', ' data-id="' + esc(q.id) + '"') + '</span></div>').join(''));
    else if (fdOff()) return '';
    h.push('</div>'); return h.join('');
  }
  // the fadder's card on «Laget»: my fadder (for an apprentice), and my apprentices with their ticks (for a fadder)
  function fdCard(){
    fdFetch(false);
    if (fdOff() || !lag()) return '';
    const D = FD.d; if (!D || !D.lag) return '';
    const M = D.max || LAG_FAD, h = [], f = D.fadder, laer = D.laer || [];
    if (f) h.push('<div class="ph-card lg-fad"><h4>' + L('Fadderen din', 'Your mentor') + '</h4><p><b>' + esc(coNm(f.user)) + '</b> ' + L('er fadderen din i laget.', 'is your mentor in the club.') + '</p><p class="ph-note">' +
      (f.vis ? L('Fadderen ser hvilke milepæler i «Første uke på sjøen» du har tatt: bare hakene, ingen tall, kroner eller hvor du er.', 'The mentor sees which milestones of «First week at sea» you have taken: the ticks only, no numbers, money or where you are.')
        : L('Fadderen ser ikke milepælene dine nå.', 'The mentor does not see your milestones now.')) + (f.gift ? ' ' + L('Første is og agn fra fadderen står under «Be laget».', 'The first ice and bait from the mentor is under «Ask the club».') : '') + '</p>' +
      '<div class="ph-btncol">' + btn('lgFdVis', f.vis ? L('Ikke vis milepælene mine', 'Do not show my milestones') : L('Vis milepælene mine til fadderen', 'Show my milestones to the mentor'), 'alt', ' data-on="' + (f.vis ? 0 : 1) + '"') + '</div></div>');
    if (D.on || D.years >= M.years || laer.length){
      h.push('<div class="ph-card lg-fad"><div class="fr-row"><h4>' + L('Lærlinger', 'Apprentices') + '</h4><small>' + (D.on ? L('du tar imot', 'you take them') : L('du tar ikke imot', 'you take none')) + '</small></div>' +
        '<p class="ph-note">' + L('Med ' + M.years + ' års fartstid kan du være fadder for nye i laget. Du ser hvilke milepæler lærlingen har tatt, og gir første is og agn fra det du har om bord. Hvert kapittel en lærling fullfører, gir ' + M.fpts + ' poeng til lagets uke, høyst ' + M.fweek + ' i uka.',
          'With ' + M.years + ' years of sea time you can be the mentor of new members. You see which milestones the apprentice has taken, and give the first ice and bait from what you have aboard. Each chapter an apprentice completes gives ' + M.fpts + ' points to the club’s week, ' + M.fweek + ' a week at the most.') + '</p>');
      for (const x of laer){
        const rows = !x.vis ? '<p class="ph-note">' + L('Har slått av visningen av milepæler.', 'Has turned off the showing of milestones.') + '</p>'
          : lagFadCh(x.d).map(c => { const left = c.left.map(a => a ? L(a.n[0], a.n[1]) : L('en skjult milepæl', 'a hidden milestone'));
              return '<p class="ph-note lg-fadc"><b>' + L(ACH_CH[c.ch][0], ACH_CH[c.ch][1]) + '</b> · ' + c.n + L(' av ', ' of ') + c.of + (c.n >= c.of ? ' ✓' : '') + (left.length ? '<br>' + L('Gjenstår: ', 'Left: ') + esc(left.join(', ')) : '') + '</p>'; }).join('');
        h.push('<div class="lg-fadl"><div class="fr-row lg-hpr"><span><b>' + esc(coNm(x.user)) + '</b></span><span>' +
          (x.gift ? '<small>' + L('Første is og agn gitt', 'First ice and bait given') + '</small>' : btn('lgFdGift', L('Gi første is og agn', 'Give the first ice and bait'), 'p', ' data-id="' + esc(x.id) + '"' + (!lagFadHave() || FD.giving ? ' disabled' : ''))) + '</span></div>' +
          (!x.gift && !lagFadHave() ? '<p class="ph-note lg-hpn">' + fdNeed() + '</p>' : '') + rows + '</div>');
      }
      if (!laer.length) h.push('<p class="ph-note">' + (D.on ? L('Ingen lærlinger ennå. Nye spillere som blir med i laget, kan få deg som fadder.', 'No apprentices yet. New players who join the club can get you as their mentor.') : '') + '</p>');
      if (D.on || D.years >= M.years) h.push('<div class="ph-btncol">' + btn('lgFdOn', D.on ? L('Slutt å ta imot lærlinger', 'Stop taking apprentices') : L('Jeg tar imot lærlinger', 'I take apprentices'), D.on ? 'alt' : 'p', ' data-on="' + (D.on ? 0 : 1) + '"') + '</div>');
      h.push('</div>');
    }
    return h.join('');
  }
  // a member's call for a tow (ui/10o-ptow.js marks them «Fra laget» in the chart; the channel says them): the open asks of my lag
  function towFetch(cb){
    if (!cloudOn() || held() || G.off || hpOff() || !lag()){ HP.tows = []; if (cb) cb([]); return; }
    if (HP.towBusy || Date.now() - HP.towAt < 25000){ if (cb) cb(HP.tows.map(t => t.id)); return; }
    HP.towBusy = true;
    cloudRpc('lag2_tows', {}).then(r => { const had = HP.tows.length; HP.tows = Array.isArray(r) ? r : []; HP.towAt = Date.now(); if (cb) cb(HP.tows.map(t => t.id)); if ((had || HP.tows.length) && appOpen() && G.tab === 'kan') chRefresh(); })
      .catch(e => { HP.towAt = Date.now(); if (/ 404$/.test(e.message)) HP.offAt = Date.now(); if (cb) cb([]); }).finally(() => { HP.towBusy = false; });
  }
  const towHtml = () => HP.tows.map(t => '<div class="ph-card lg-inv lg-tow"><p><b class="lg-fra">' + L('Fra laget', 'From the club') + '</b> ' + esc(coNm(t.user)) + (t.boat ? ' «' + esc(peerName(t.boat)) + '»' : '') + ' ' +
    L('roper om slep. Se merket i kartet eller tavla i Oppdrag-appen.', 'is calling for a tow. See the mark on the chart or the board in the Orders app.') + '</p></div>').join('');
  function boardHere(){
    const b = S.boat, p = b && b.status === 'port' && typeof portById === 'function' ? portById(b.port) : null;
    if (!p || !p.mottak || avOff()) return '';
    topFetch(p.id);
    return '<h4 class="fr-h">' + L('Lagene som leverer i ', 'The clubs landing at ') + esc(p.name) + L(' denne uka', ' this week') + '</h4><div class="ph-card">' + topHtml(p.id) + '</div>';
  }
  function page(){
    fetch(false);
    const card = t => '<div class="ph-c"><div class="ph-card"><h4>' + L('Fiskarlag', 'Fiskarlag') + '</h4><p class="ph-note">' + t + '</p></div></div>';
    if (!cloudOn()) return card(L('Et fiskarlag er et lag spillerne stifter selv, med navn, formann og styre, for hele kysten. Registrer deg under Innstillinger for å finne et lag eller stifte ditt eget.', 'A fiskarlag is a fishing club the players found themselves, with a name, a chair and a board, for the whole coast. Sign up under Settings to find one or found your own.'));
    if (G.off) return card(L('Fiskarlagene er ikke klare på serveren ennå. Prøv igjen senere.', 'The fishing clubs are not ready on the server yet. Try again later.'));
    const d = G.d; if (!d) return card(L('Henter …', 'Loading …'));
    if (!d.lag){ avFetch(false); return '<div class="ph-c lg">' + dueHtml(G.av.d) + coCard() + pageNone(d) + topHere() + boardHere() + '</div>'; }
    const n = (d.members || []).length, tab = TABS.includes(G.tab) ? G.tab : 'lag', due = G.av.d ? (G.av.d.due || []).filter(x => !isPrize(x)).length : 0, prize = G.av.d ? (G.av.d.due || []).filter(isPrize).length : 0;
    return '<div class="ph-sub lg-tabs">' + [['lag', L('Laget', 'The club') + (prize ? ' · ' + prize : '')], ['kan', L('Kanal', 'Channel') + (CH.n && tab !== 'kan' ? ' · ' + CH.n : '')], ['avt', L('Avtaler', 'Agreements') + (due ? ' · ' + due : '')], ['med', L('Medlemmer', 'Members') + ' (' + n + ')'], ['top', L('Topplista', 'Leaderboard')], ['lig', L('Liga', 'League')]].map(([k, t]) => '<button class="' + (tab === k ? 'on' : '') + '" data-pa="lgTab" data-t="' + k + '">' + t + '</button>').join('') + '</div>' +
      '<div class="ph-c lg">' + (tab === 'med' ? pageMembers(d) : tab === 'avt' ? pageAvt(d) : tab === 'top' ? pageTop() : tab === 'lig' ? pageLiga() : tab === 'kan' ? pageKanal(d) : dueU(G.av.d) + pageLag(d)) + '</div>';
  }
  // a tap in the app: true draws the page again
  function act(a, d){
    const arm = k => { if (G.arm !== k || Date.now() - G.armAt > ARM_MS){ G.arm = k; G.armAt = Date.now(); return false; } G.arm = null; return true; };
    if (a !== 'lgLeave' && a !== 'lgGive' && a !== 'lgKick' && a !== 'lgSign' && a !== 'lgCBlock' && a !== 'lgCoOffer' && a !== 'lgCoTake' && a !== 'lgCoEnd') G.arm = null;
    keep();
    if (a === 'lgTab'){ G.tab = TABS.includes(d.t) ? d.t : 'lag'; G.sel = null; G.other = false; if (G.tab === 'avt') avFetch(false); if (G.tab === 'top') ltFetch(false); if (G.tab === 'lig'){ G.lg.div = 0; lgFetch(false); } if (G.tab === 'kan'){ CH.low = true; chBlocks(); setTimeout(() => { const v = document.getElementById('phView'); if (v && chOpen()) v.scrollTop = v.scrollHeight; }, 0); }
      if (G.tab === 'top' || G.tab === 'lig'){ const v = document.getElementById('phView'); if (v) v.scrollTop = 0; } return true; }
    if (a === 'lgCSend'){ const el = document.getElementById('lgC'); chSay(el ? el.value : G.draft.lgC, CH.note); return false; }
    if (a === 'lgCQuick'){ const q = CH_QUICK[+d.i]; if (q){ const t = new String(L(q[0], q[1])); t.quick = true; chSay(t, false); } return false; }
    if (a === 'lgCNote'){ CH.note = !CH.note; return true; }
    if (a === 'lgCRep'){ CH.rep = CH.rep === +d.id || !+d.id ? null : +d.id; chRefresh(); return false; }
    if (a === 'lgCWhy'){ CH.rep = null; cloudRpc('lag2_chat_report', {p_line:+d.id, p_why:+d.i}).then(r => { toast(r === 'ok' ? L('Takk. Linja er rapportert.', 'Thank you. The line is reported.') : r === 'again' ? L('Du har rapportert den før.', 'You have reported it before.') : L(...CH_WHY.no)); chFetch(); }).catch(() => toast(L(...CH_WHY.no))); chRefresh(); return false; }
    if (a === 'lgCBlock'){ if (!arm('blk' + d.who)){ chRefresh(); return false; } CH.rep = null;
      cloudRpc('pub_block', {who:d.who, on_:true}).then(r => { if (r === 'ok'){ CH.lines = CH.lines.filter(x => x.from !== d.who); if (CH.notice && CH.notice.from === d.who) CH.notice = null; chBlocks();
        toast(L('Spilleren er blokkert. Du ser ikke linjene hennes lenger, her eller i puben. «Opphev» står nederst i kanalen.', 'The player is blocked. You no longer see her lines, here or in the pub. «Unblock» is at the bottom of the channel.')); } else toast(L(...CH_WHY.no)); chRefresh(); }).catch(() => toast(L(...CH_WHY.no))); return false; }
    if (a === 'lgCUnblock'){ cloudRpc('pub_block', {who:d.who, on_:false}).then(() => { CH.lines = []; CH.after = 0; CH.notice = null; CH.got = false; chBlocks(); chFetch(); }).catch(() => toast(L(...CH_WHY.no))); return false; }
    if (a === 'lgDiv'){ G.lg.div = Math.max(0, +d.d | 0); lgFetch(false); return true; }
    if (a === 'lgLtW'){ G.lt.w = +d.w === -1 ? -1 : 0; ltFetch(false); return true; }
    if (a === 'lgLtR'){ G.lt.reg = typeof LANDSDEL !== 'undefined' && LANDSDEL[d.r] ? d.r : ''; ltFetch(false); return true; }
    if (a === 'lgKv'){ G.other = true; G.otherAt = Date.now(); G.aq = ''; G.draft.lgAQ = ''; G.tab = 'avt'; G.sel = null; ev('lag2_kv', {lag:lag() ? 1 : 0}); PHONE.show(true); PHONE.open('lag'); avFetch(false); return false; }
    if (a === 'lgKvAll'){ G.other = false; return true; }
    if (a === 'lgCoOffer'){ if (!arm('coOffer')) return true; coOffer(); return false; }
    if (a === 'lgCoTake'){ if (!arm('coTake' + (+d.id))) return true; coTake(+d.id); return false; }
    if (a === 'lgCoEnd'){ if (!arm('coEnd')) return true; coEnd(+d.id); return false; }
    if (a === 'lgHpAsk'){ hpAsk(d.k); return false; }
    if (a === 'lgHpGive'){ hpGive(+d.id); return true; }
    if (a === 'lgHpThank'){ hpThank(+d.id); return false; }
    if (a === 'lgKvOn'){ kvSet(d.on === '1'); return false; }
    if (a === 'lgShare'){ fdShare(); return false; }
    if (a === 'lgFdOn'){ fdSet(d.on === '1'); return false; }
    if (a === 'lgFdVis'){ fdVis(d.on === '1'); return false; }
    if (a === 'lgFdGift'){ fdGift(d.id); return true; }
    if (a === 'lgCo'){ G.tab = 'lag'; G.sel = null; G.other = false; PHONE.show(true); PHONE.open('lag'); coFetch(true); return false; }
    if (a === 'lgAFind'){ blurField(); G.aq = clean(G.draft.lgAQ).slice(0, 24); return true; }
    if (a === 'lgSign'){ if (!arm('sign' + d.port + '|' + d.sp + '|' + d.z)) return true; sign(d.port, d.sp, +d.z); return false; }
    if (a === 'lgWish'){ const A = avA(), w = A && (A.wishes || []).find(x => x.mine), same = w && w.port === d.port && w.sp === d.sp && w.size === +d.z;
      rpc('lag2_avtale_wish', same ? {p_port:null} : {p_port:d.port, p_sp:d.sp, p_size:+d.z}, r => { if (r === 'ok' && !same) ev('lag2_wish', {}); G.av.at = 0; avFetch(true); toast(r === 'ok' ? (same ? L('Ønsket er tatt bort.', 'The wish is taken away.') : L('Ønsket er sendt til styret.', 'The wish is sent to the board.')) : why(r)); }); return false; }
    if (a === 'lgClaim'){ claim(d.id); return false; }
    if (a === 'lgTop'){ G.topOpen = G.topOpen === d.port ? null : d.port; if (G.topOpen) topFetch(d.port); return true; }
    if (a === 'lgPort'){ const q = typeof portById === 'function' ? portById(d.port) : null; if (!q) return false;
      PHONE.show(false); if (typeof DOCK !== 'undefined' && DOCK.close) DOCK.close(); openPlotter(); view.cx = q.p.x; view.cy = q.p.y; view.z = clamp(MAP_H / 12, ZMIN, ZMAX); applyView(); scheduleStatic(); return false; }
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
    if (a === 'lgLeave'){ if (!arm('leave')) return true; rpc('lag2_leave', {}, r => { if (r === 'ok'){ ev('lag2_leave', {}); ligaReset(); HP.d = null; HP.at = 0; HP.tows = []; FD.d = null; FD.at = 0; FD.link = null; POS.d = []; KV.d = null; KV.at = 0; KV.gen++; if (lagKvState().on) cloudRpc('lag2_kvote_off', {}).catch(() => {}); lagKvState().on = false; lagKvState().sent = ''; G.tab = 'lag'; G.set = false; G.find = null; G.of = {}; G.ofAt = {}; CH.lines = []; CH.after = 0; CH.notice = null; CH.n = 0; CH.got = false; toast(L('Du har gått ut av laget.', 'You have left the club.')); } else toast(why(r)); }); return false; }
    return false;
  }
  // ---------- FL9: Stambordet, the lag's table in every pub (steg 210; docs/planer/fiskarlag-2-samlingssted.md; Jonas 08.12.2026: «et
  // samlingsted og sosial arena for fiskarlaget», V1 «Stambordet», V2 the old harbour club's weekly goal goes, V3 the table and what
  // happens at it, V4 a round costs 120 kr a member) ----------
  // The pub's long table is the lag's own, wherever the boat lies (a lag has no home harbour): who of the lag sits here and lies in
  // this harbour now, the lag's week, the channel's last lines with the quick lines to tap, a toast when the lag has reached a step
  // or filled an agreement, a round on the members at the table, and the lag's records on the wall. Nothing new is kept on the
  // server: the toast and the round are fixed lines in the lag's channel, and the round's kroner go to the game, never to a member.
  // The buttons are the pub's (data-q="sb:…", ui/09c-pubsoc.js act hands them here).
  const SB_ROUND = 120;
  let SB_DRAW = null;   // (how the pub draws the table again, set by the pub when the table is opened)
  function sbRedraw(){ try { if (SB_DRAW) SB_DRAW(); } catch (e){} }
  const sbBtn = (q, label, dis, cls) => '<button data-q="sb:' + q + '"' + (dis ? ' disabled' : '') + (cls ? ' class="' + cls + '"' : '') + '>' + label + '</button>';
  const sbPort = () => { const p = typeof portById === 'function' ? portById(S.boat.port) : null; return p ? p.name : ''; };
  // the members here: at the table (sitting in this pub) and in the harbour (hereList: the pub's own list, PUBSOC.here)
  function sbHere(hereList){ const d = G.d, ids = new Set(((d && d.members) || []).filter(m => !m.me).map(m => m.id)), at = (hereList || []).filter(x => ids.has(x.id)); return {sit:at.filter(x => x.pub), port:at.filter(x => !x.pub)}; }
  // what there is to toast now, each once a player: the step the lag has reached this week, and the agreements it has filled
  function sbToasts(){
    const A = avA(), U = avU(), T = S.lgSkal || (S.lgSkal = {}), out = [];
    if (A && U && U.step > 0 && !T['s' + A.w + '-' + U.step]) out.push({k:'s' + A.w + '-' + U.step, no:'Skål! Laget har nådd trinn ' + U.step + ' denne uka.', en:'Cheers! The club has reached step ' + U.step + ' this week.'});
    for (const x of (A && A.cur || [])) if (x.hit && !T['a' + x.id]) out.push({k:'a' + x.id, no:'Skål! Laget har fylt avtalen på ' + spNm(x.sp).toLowerCase() + ' til ' + portNm(x.port) + '.', en:'Cheers! The club has filled the agreement on ' + spNm(x.sp).toLowerCase() + ' to ' + portNm(x.port) + '.'});
    return out.slice(0, 2);
  }
  function sbRound(hereList){ const sit = sbHere(hereList).sit, cost = SB_ROUND * sit.length, had = (S.pubSoc || {}).roundLagE === pubEvening(S.t / 60); return {sit, cost, had, can:cloudOn() && !CH.off && sit.length > 0 && !had && spendable() >= cost}; }
  function bordHtml(hereList){
    const h = [], lead = '<p>' + L('Stambordet er fiskarlagets faste bord. Det står i hver pub langs kysten, og her møter du laget ditt der du er.', 'Stambordet is the fishing club’s own table. It stands in every pub along the coast, and here you meet your club wherever you are.') + '</p>';
    if (!cloudOn()) return lead + '<p class="pb-why">' + L('Registrer deg for å være med i et fiskarlag.', 'Sign up to be in a fishing club.') + '</p>';
    fetch(false);
    if (G.off) return lead + '<p class="pb-why">' + L('Fiskarlagene er ikke klare på serveren ennå. Prøv igjen senere.', 'The fishing clubs are not ready on the server yet. Try again later.') + '</p>';
    const d = G.d; if (!d) return lead + '<p class="pb-why">' + L('Henter laget …', 'Fetching the club …') + '</p>';
    const g = lag();
    if (!g) return '<div class="pb-sb">' + lead + '<p>' + L('Du er ikke med i et fiskarlag ennå. Finn et lag eller stift ditt eget, så er bordet ditt.', 'You are not in a fishing club yet. Find one or found your own, and the table is yours.') + '</p><div class="pb-bt">' + sbBtn('app', L('Finn et lag eller stift ditt eget', 'Find a club or found your own'), false, 'pri') + '</div></div>';
    chLag(); avFetch(false); recSync(false); lagwSync(); if (!CH.busy && Date.now() - CH.at > 20000) chFetch(sbRedraw);
    const W = sbHere(hereList), ms = d.members || [], on = ms.filter(m => m.on && !m.me).length, U = avU(), A = avA(), names = a => a.map(x => esc(x.user ? peerName(x.user) : L('et medlem', 'a member'))).join(', ');
    h.push('<div class="pb-sb"><p class="pb-sbh">' + dot(g.col) + '<b>' + esc(full(peerName(g.name))) + '</b></p>');
    h.push('<p>' + (W.sit.length ? L('Ved bordet nå: ', 'At the table now: ') + '<b>' + names(W.sit) + '</b>' : L('Ingen andre fra laget sitter ved bordet akkurat nå.', 'Nobody else from the club sits at the table just now.')) + (W.port.length ? ' ' + L('I havna: ', 'In the harbour: ') + names(W.port) + '.' : '') +
      ' <small>' + (on ? on + ' ' + (on === 1 ? L('medlem er i spillet nå.', 'member is in the game now.') : L('medlemmer er i spillet nå.', 'members are in the game now.')) : L('Ingen andre i laget er i spillet nå.', 'Nobody else in the club is in the game now.')) + '</small></p>');
    if (U){ const st = U.steps || LAG_UKE.steps, top = st[st.length - 1], p = (U.pts || 0) + (U.gp || 0), fy = (A && A.cur || []).filter(x => x.hit).length, n = (A && A.cur || []).length;
      h.push('<div class="pb-goal"><div style="width:' + Math.max(0, Math.min(100, Math.round(p / top * 100))) + '%"></div></div><p><b>' + pts(p) + '</b> ' + L('denne uka', 'this week') + (U.step ? ' · ' + L('trinn ', 'step ') + U.step + L(' nådd', ' reached') : ' · ' + L('mot trinn 1', 'towards step 1')) +
        (U.place > 0 ? ' · ' + L('nr. ', 'no. ') + (+U.place) + L(' blant lagene', ' among the clubs') : '') + (n ? ' · ' + fy + L(' av ', ' of ') + n + ' ' + (n === 1 ? L('avtale fylt', 'agreement filled') : L('avtaler fylt', 'agreements filled')) : '') + (A && A.liga ? ' · ' + esc(ligaTxt(A.liga)) : '') + '</p>'); }
    // the toast: one tap, a fixed line in the lag's channel
    if (!CH.off) for (const t of sbToasts()) h.push('<div class="pb-bt">' + sbBtn('skal:' + esc(t.k), '🍻 ' + esc(L(t.no, t.en)), sbBusy(), 'pri') + '</div>');
    // the round on the lag
    { const R = sbRound(hereList);
      h.push('<h5>' + L('En runde på laget', 'A round on the club') + '</h5><div class="pb-bt">' + sbBtn('runde', L('Spander en runde på laget', 'Buy the club a round') + (R.sit.length ? ' · ' + kr(R.cost) : ''), !R.can || sbBusy()) + '</div><p class="pb-why">' +
        (R.had ? L('Du har spandert en runde på laget i kveld.', 'You have bought the club a round tonight.') : !R.sit.length ? L('Ingen andre fra laget sitter ved bordet akkurat nå.', 'Nobody else from the club sits at the table just now.')
          : spendable() < R.cost ? L('Du har ikke nok penger til en runde.', 'You do not have enough money for a round.') : L('Medlemmene ved bordet får høre det i lagets kanal.', 'The members at the table hear it in the club’s channel.')) + ' ' + L(kr(SB_ROUND) + ' per medlem ved bordet, én gang i kvelden.', kr(SB_ROUND) + ' a member at the table, once an evening.') + '</p>'); }
    // the channel: the last lines, and the quick lines to tap
    h.push('<h5>' + L('Lagets kanal', 'The club’s channel') + '</h5>');
    { const last = CH.lines.slice(-4);
      h.push(last.length ? '<ul class="pb-got pb-sbc">' + last.map(x => '<li><b>' + (x.me ? L('Deg', 'You') : esc(x.user ? peerName(x.user) : L('Ukjent', 'Unknown'))) + '</b>: ' + esc(x.body) + ' <small>' + esc(hpAge((Date.now() - x.at) / 1000)) + '</small></li>').join('') + '</ul>'
        : '<p class="pb-why">' + (CH.off ? L('Kanalen er ikke klar på serveren ennå.', 'The channel is not ready on the server yet.') : CH.got ? L('Ingen har skrevet i kanalen de siste sju døgnene.', 'Nobody has written in the channel in the last seven days.') : L('Henter kanalen …', 'Fetching the channel …')) + '</p>');
      if (!CH.off) h.push('<div class="pb-gr">' + CH_QUICK.map((q, i) => sbBtn('q:' + i, esc(L(q[0], q[1])), sbBusy())).join('') + '</div><div class="pb-bt">' + sbBtn('kan', L('Skriv i kanalen', 'Write in the channel')) + '</div>'); }
    // the lag's records on the wall by the table
    { const rc = (G.rc.d || []).filter(r => SPECIES[r.sp] && r.kg > 0).slice(0, 5);
      if (rc.length) h.push('<h5>' + L('Lagets rekorder på veggen', 'The club’s records on the wall') + '</h5><ul class="pb-who">' + rc.map(r => '<li>' + esc(spNm(r.sp)) + ' · <b>' + fmt(r.kg, 1) + ' kg</b> · ' + (r.me ? L('deg', 'you') : esc(r.user ? peerName(r.user) : L('ukjent', 'unknown'))) + '</li>').join('') + '</ul>'); }
    h.push('<div class="pb-bt">' + sbBtn('app', L('Åpne Fiskarlag-appen', 'Open the Fiskarlag app')) + '</div></div>');
    return h.join('');
  }
  // a week with points in the lag counts for the badge «Fiskarlaget: uker med levering» (core/09f-merker.js lagw), as a week with a
  // landing in the old harbour club did
  function lagwSync(){ const A = avA(), U = avU(); if (!A || !U || !U.me || !(U.me.pts > 0)) return; const P = S.pubSoc || (S.pubSoc = {}), W = P.lagWk || (P.lagWk = {}), k = 'l' + A.w; if (W[k]) return;
    if (typeof weekOf === 'function' && W[weekOf(S.t / 60)]) return;   // (a game week the old harbour club counted is not counted once more)
    W[k] = 1; if (typeof achCheck === 'function') try { achCheck(); } catch (e){} }
  // a fixed line said from the table. The server takes one line every two seconds from a player and may refuse it (the pace, the
  // filter, a muted account): nothing is paid and nothing is ticked off before it has said yes (done(true)), and the table's buttons
  // rest for the two seconds
  const SB = {last:0};
  const sbBusy = () => CH.sending || Date.now() - SB.last < 2200;
  function sbSay(text, done){
    if (sbBusy() || CH.off || !cloudOn() || held()) return false;
    CH.sending = true; SB.last = Date.now(); sbRedraw();
    cloudRpc('lag2_chat_send', {p_body:String(text).slice(0, CH_MAX), p_kind:0}).then(r => {
      if (r && r.ok){ ev('lag2_chat', {kind:0, bord:1}); done(true); return; }
      const why = r && r.why;
      toast(why === 'muted' ? L('Du kan ikke skrive før ', 'You cannot write until ') + new Date(r.until).toLocaleString(S.lang === 'no' ? 'nb-NO' : 'en-GB') : L(...(why === 'filter' ? CH_WHY[r.what] || CH_WHY.word : CH_WHY[why] || CH_WHY.no)));
      done(false);
    }).catch(() => { toast(L(...CH_WHY.no)); done(false); })
      .finally(() => { CH.sending = false; CH.at = 0; if (!CH.busy) chFetch(sbRedraw); sbRedraw(); setTimeout(sbRedraw, 2300); });
    return true;
  }
  // a tap at the table (q without «sb:»): true draws the table again
  function bordAct(q, hereList){
    if (q === 'app' || q === 'kan'){ if (q === 'kan' && lag()){ G.tab = 'kan'; CH.low = true; } PHONE.show(true); PHONE.open('lag'); return false; }
    if (!lag() || !cloudOn() || held() || sbBusy()) return false;
    if (q.startsWith('q:')){ const ql = CH_QUICK[+q.slice(2)]; if (ql) sbSay(L(ql[0], ql[1]), () => {}); return true; }
    if (q.startsWith('skal:')){ const k = q.slice(5), t = sbToasts().find(x => x.k === k); if (!t) return false;
      sbSay(L(t.no, t.en), ok => { if (!ok) return; const T = S.lgSkal || (S.lgSkal = {}); T[k] = 1; const ks = Object.keys(T); if (ks.length > 60) for (const o of ks.slice(0, ks.length - 40)) delete T[o]; ev('lag2_skal', {}); hpSave(); });
      return true; }
    if (q === 'runde'){ const R = sbRound(hereList); if (!R.can) return false;
      const pn = sbPort(), n = R.sit.length, cost = R.cost, eve = pubEvening(S.t / 60);
      sbSay(L('Runden er på meg ved Stambordet' + (pn ? ' i ' + pn : '') + '!', 'The round is on me at Stambordet' + (pn ? ' in ' + pn : '') + '!'), ok => {
        const P = S.pubSoc || (S.pubSoc = {}); if (!ok || P.roundLagE === eve) return;   // (said in the channel first: the kroner go when the lag has heard it)
        P.roundLagE = eve; book('land', -cost, 'En runde på laget ved Stambordet', 'A round on the club at Stambordet');
        msg('Fiskarlag', 'Du spanderte en runde på laget ved Stambordet (' + n + ').', 'You bought the club a round at Stambordet (' + n + ').');
        ev('lag2_runde', {n}); toast(L('Skål! Runden er på deg.', 'Cheers! The round is on you.')); hpSave(); });
      return true; }
    return false;
  }
  // the pub's long table and the Sesong app point to the app (ui/09c-pubsoc.js lagHtml, ui/06d-season-folk.js)
  function seasonCard(){
    if (!cloudOn() || G.off) return '';
    const g = lag();
    return '<div class="ph-card lg-s"><div class="fr-row"><h4>' + (g ? dot(g.col) + esc(full(peerName(g.name))) : L('Fiskarlag', 'Fiskarlag')) + '</h4><span>' + btn('open', L('Åpne', 'Open'), 'alt', ' data-a="lag"') + '</span></div><p class="ph-note">' +
      (g ? g.n + ' ' + L('medlemmer', 'members') : L('Finn et lag eller stift ditt eget: spillernes egne lag for hele kysten.', 'Find a club or found your own: the players’ own clubs for the whole coast.')) + '</p></div>';
  }
  const tick = () => { fetch(false); sbRedraw(); if (typeof lagLinkClaim === 'function') lagLinkClaim(); };   // (the link into a lag, FL8: handed in when the player is registered and the first trip is over)
  setInterval(tick, 30000);
  if (typeof setTimeout === 'function') setTimeout(tick, 8000);
  return {page, act, chip, frBtn, need, fetch, coFetch, inLag:() => !!lag(), others:() => lag() ? ((G.d && G.d.members) || []).filter(m => !m.me).length : 0, _CO:CO, _coSync:coSync, _HP:HP, hpFetch, _FD:FD, fdFetch, _POS:POS, posFetch, svg:posSvg, _KV:KV, kvFetch, bordHtml, bordAct, bordDraw:f => { SB_DRAW = f; }, _kvSumTxt:kvSumTxt, _spFull:spFull, towFetch, towIds:() => HP.tows.map(t => t.id), seasonCard, evHtml, recSync, nameWhy, dockLine, slipLine, avFetch, ukeLine, kvBtn, codFull, is:isMember, col:() => lag() ? col(lag().col) : '', unread:() => lag() ? CH.n : 0, _CH:CH, COLS, mine:() => lag(), rank, _G:G};
})();
