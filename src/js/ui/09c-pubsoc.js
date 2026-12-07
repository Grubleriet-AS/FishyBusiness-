// ---------- the pub's social side (ui/09b-pub.js; supabase/migrations/20261009120000_pub.sql) ----------
// Who is in the harbour tonight (the other players' boats lying here, from the shared positions), greetings between them (a few preset
// lines, never free text: players from 13 years), the harbour's fiskarlag with a shared goal for the game week (counted from the members
// who fished, so one who stays away takes nothing from the others), and the week's quiz on the chalkboard (game money and a badge).
const PUBSOC = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const cloudOn = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user && !(typeof isGuest === 'function' && isGuest());
  const btn = (q, label, dis, cls) => '<button data-q="' + q + '"' + (dis ? ' disabled' : '') + (cls ? ' class="' + cls + '"' : '') + '>' + label + '</button>';
  const H_ = () => S.t / 60, wk = () => weekOf(H_());

  // ---------- who is here tonight: the players' boats lying in this harbour ----------
  function here(){
    const pt = portById(S.boat.port); if (!pt || typeof peerStates !== 'function') return [];
    // (those sitting in the pub first, Puben 2 P2: ui/10h-world.js rtPubIds; then the boats in the harbour as before)
    const inPub = typeof rtPubIds === 'function' ? rtPubIds(pt) : [];
    return peerStates().filter(n => n.st === 'port' && dist(n.p, pt.p) < 2).map(n => ({id:n.id.slice(1), user:n.user, boat:n.name, pub:inPub.includes(n.id.slice(1))}))
      .sort((a, b) => (b.pub ? 1 : 0) - (a.pub ? 1 : 0));
  }
  const GREET = [['Skål!', 'Cheers!'], ['God fangst i dag?', 'Good catch today?'], ['Takk for sist!', 'Good to see you again!'], ['Lykke til i morra!', 'Good luck tomorrow!'],
    ['Godt levert!', 'Well landed!'], ['Ses på feltet!', 'See you on the grounds!']];
  const G = {got:[], at:0, busy:false, sent:{}};
  function greetFetch(cb){
    if (!cloudOn() || G.busy || Date.now() - G.at < 20000) return; G.busy = true;
    cloudRpc('pub_greets_get', {}).then(r => { G.got = Array.isArray(r) ? r : []; G.at = Date.now(); seen(); if (cb) cb(); }).catch(() => { G.at = Date.now(); }).finally(() => { G.busy = false; });
  }
  // a greeting heard for the first time goes to the messages too
  function seen(){
    const P = S.pubSoc || (S.pubSoc = {}), last = P.gAt || 0; let top = last;
    for (const g of G.got){ const at = Date.now() - (g.age || 0) * 1000; if (at <= last + 1000) continue; top = Math.max(top, at);
      const who = g.from ? peerName(g.from) : L('En spiller', 'A player');
      if (g.k === ROUND_K){ msg('Puben', who + ' spanderte en runde på alle i puben.', who + ' bought everyone in the pub a round.'); continue; }   // (Puben 2 P5: the round)
      const ln = GREET[g.k]; if (!ln) continue;
      msg('Puben', who + ': «' + ln[0] + '»', who + ': «' + ln[1] + '»'); }
    P.gAt = top;
  }
  function whoHtml(){
    const H = here(), pt = portById(S.boat.port), h = [];
    if (!H.length) h.push('<p>' + L('Ingen andre spillere ligger i havna i kveld. Folka ved bordene er fra bygda.', 'No other players lie in the harbour tonight. The people at the tables are from the bygd.') + '</p>');
    else {
      h.push('<p>' + L('Spillere med båten i ' + (pt ? pt.name : 'havna') + ' i kveld:', 'Players with their boat in ' + (pt ? pt.name : 'the harbour') + ' tonight:') + '</p><ul class="pb-who">');
      for (const p of H){
        const nm = p.user ? esc(p.user) : L('Ukjent', 'Unknown'), wait = G.sent[p.id] && Date.now() - G.sent[p.id] < 300000;
        h.push('<li' + (p.pub ? ' class="in"' : '') + '><b>' + nm + '</b> <small>«' + esc(p.boat) + '»</small>' + (p.pub ? ' <i>' + L('i puben', 'in the pub') + '</i>' : '') + (typeof FRIENDS !== 'undefined' ? ' ' + FRIENDS.chip(p.id) : '') + (cloudOn() ? '<div class="pb-gr">' + GREET.map((g, i) => btn('g:' + p.id + ':' + i, esc(L(g[0], g[1])), wait)).join('') + '</div>' : '') + '</li>');
      }
      h.push('</ul>');
      if (!cloudOn()) h.push('<p class="pb-why">' + L('Logg inn for å hilse på de andre.', 'Sign in to greet the others.') + '</p>');
      else if (H.some(p => p.pub)) h.push(roundHtml());   // (Puben 2 P5: a round on those sitting here)
    }
    if (G.got.length){
      h.push('<h5>' + L('Hilsener til deg', 'Greetings to you') + '</h5><ul class="pb-got">' + G.got.slice(0, 8).map(g => { const ln = g.k === ROUND_K ? ROUND_LINE : GREET[g.k]; if (!ln) return ''; const m = Math.round((g.age || 0) / 60);
        return '<li><b>' + esc(g.from ? peerName(g.from) : L('En spiller', 'A player')) + '</b>' + (g.k === ROUND_K ? ' ' + esc(L(ln[0], ln[1])) : ': «' + esc(L(ln[0], ln[1])) + '»') + ' <small>' + (m < 1 ? L('nå', 'now') : L(m + ' min siden', m + ' min ago')) + '</small></li>'; }).join('') + '</ul>');
    }
    // the pub's guestbook (ui/10m-guestbook.js)
    if (typeof GBOOK !== 'undefined' && S.boat.port) h.push('<div class="pb-gb">' + GBOOK.html(String(S.boat.port), (q, label) => btn(q, label)) + '</div>');
    return h.join('');
  }
  function greet(id, k){
    if (!cloudOn() || !GREET[k]) return; G.sent[id] = Date.now();
    cloudRpc('pub_greet', {target:id, k, port:String(S.boat.port || '')}).then(r => { toast(r === 'ok' ? L('Hilsenen er sendt.', 'Greeting sent.') : r === 'wait' ? L('Vent litt før du hilser igjen.', 'Wait a little before greeting again.') : L('Hilsenen kom ikke fram.', 'The greeting did not get through.')); })
      .catch(() => toast(L('Hilsenen kom ikke fram.', 'The greeting did not get through.')));
  }

  // ---------- a round on everyone in the pub (Puben 2 P5, punkt 2, steg 195; docs/planer/puben-2.md «P5») ----------
  // Game money from the spending account: 120 kr for each other player sitting in this pub now (the relay's rtPubIds, as the figures),
  // once a pub evening. Nobody gets money or things: each of them hears it as a greeting («Måken spanderte en runde på alle i puben»),
  // the fixed line k 6 through pub_greet, as the other greetings (a game from before shows nothing for it). Never haill, never bought.
  // (One greeted in the last five minutes does not hear it: pub_greet takes one greeting to the same player in five minutes.)
  const ROUND_K = 6, ROUND_ALL = 120, ROUND_LINE = ['spanderte en runde på alle i puben.', 'bought everyone in the pub a round.'];
  const pubIds = () => { const pt = portById(S.boat.port); return pt && typeof rtPubIds === 'function' ? rtPubIds(pt) : []; };
  function roundState(){
    const ids = pubIds(), cost = ROUND_ALL * ids.length, had = (S.pubSoc || {}).roundE === pubEvening(H_());
    return {ids, cost, had, can:cloudOn() && ids.length > 0 && !had && spendable() >= cost};
  }
  function roundHtml(){
    const R = roundState();
    const why = !cloudOn() ? L('Logg inn for å spandere på de andre spillerne.', 'Sign in to buy the other players a round.')
      : R.had ? L('Du har spandert en runde på alle i kveld.', 'You have bought everyone a round tonight.')
      : !R.ids.length ? L('Ingen andre spillere sitter i puben akkurat nå.', 'No other players sit in the pub just now.')
      : spendable() < R.cost ? L('Du har ikke nok penger til en runde.', 'You do not have enough money for a round.')
      : L('Alle som sitter her nå, får høre at runden er på deg.', 'Everyone sitting here now hears the round is on you.');
    return '<div class="pb-card pb-round"><h5>' + L('En runde på alle', 'A round on everyone') + '</h5><div class="pb-bt">' +
      btn('roundall', L('Spander en runde på alle', 'Buy everyone a round') + (R.ids.length ? ' · ' + kr(R.cost) : ''), !R.can, 'pri') + '</div><p class="pb-why">' + why + ' ' +
      L(kr(ROUND_ALL) + ' per person, én gang i kvelden.', kr(ROUND_ALL) + ' a person, once an evening.') + '</p></div>';
  }
  function roundAll(){
    const R = roundState(); if (!R.can) return;
    const P = S.pubSoc || (S.pubSoc = {}), port = String(S.boat.port || ''); P.roundE = pubEvening(H_());
    book('land', -R.cost, 'En runde på alle i puben', 'A round on everyone in the pub');
    for (const id of R.ids){ G.sent[id] = Date.now(); cloudRpc('pub_greet', {target:id, k:ROUND_K, port}).catch(() => {}); }
    msg('Puben', 'Du spanderte en runde på alle i puben (' + R.ids.length + ').', 'You bought everyone in the pub a round (' + R.ids.length + ').');
    if (typeof cloudEv === 'function') cloudEv('pub_round_all', {n:R.ids.length});
    toast(L('Skål! Runden er på deg.', 'Cheers! The round is on you.'));
    save();
  }

  // ---------- «Kveldens skrøne» (Puben 2 P5, punkt 1, steg 195; 20261204140000_pub_midtpunkt.sql) ----------
  // The week's biggest fish from each boat that has landed in this harbour hangs on the wall behind the bar (ui/09b-pub.js draws it)
  // with the boat's name, and the others can raise a glass to it: «Skål», once a fish and week. Status only, no money and no things.
  // The game sends its own (core/09n-ukas.js S.uke.big, from recCatch) when it enters a pub and when its landings have gone up; the
  // server shows a fish only when the landings bear it out (the boat landed here this week, and at least that much of the species).
  const BR = {d:null, at:0, busy:false, err:false, key:'', sent:''};
  // the pub's receivers: the harbour and those in the same place within 3 km (as the relay's «in the pub», pubPlace), at most 12
  function bragPorts(){
    const pt = portById(S.boat.port); if (!pt) return [];
    const key = typeof pubPlace === 'function' ? pubPlace(pt) : null;
    return [pt.id, ...PORTS.filter(q => q.id !== pt.id && key && dist(q.p, pt.p) < 3 && pubPlace(q) === key).map(q => q.id)].map(String).slice(0, 12);
  }
  function bragPut(){
    if (!cloudOn()) return; const U = S.uke && S.uke.big, w = wk(); if (!U || U.w !== w || !SPECIES[U.sp] || !(U.kg > 0)) return;
    const boat = String(S.boatName || '').slice(0, 24), k = w + ':' + U.sp + ':' + U.kg + ':' + boat; if (BR.sent === k) return; BR.sent = k;
    cloudRpc('pub_brag_put', {wk:w, fish:U.sp, weight:U.kg, boatname:boat}).then(r => { if (r === 'ok') BR.at = 0; else BR.sent = ''; }).catch(() => { BR.sent = ''; });
  }
  function bragFetch(cb){
    if (!cloudOn() || BR.busy) return; const ports = bragPorts(), w = wk(), key = w + '|' + ports.join(',');
    if (!ports.length || (key === BR.key && Date.now() - BR.at < 30000)) return; BR.busy = true;
    cloudRpc('pub_brag_get', {ports, wk:w}).then(r => { BR.d = Array.isArray(r) ? r : []; BR.key = key; BR.err = false; bragSeen(); })
      .catch(() => { BR.err = true; }).finally(() => { BR.at = Date.now(); BR.busy = false; if (cb) cb(); });
  }
  // the glasses raised to my own fish: a word when more have come since the last (once a count)
  function bragSeen(){
    const me = (BR.d || []).find(x => x.me); if (!me || !(me.sk > 0)) return;
    const P = S.pubSoc || (S.pubSoc = {}), w = wk(), was = P.bragSk && P.bragSk.w === w ? P.bragSk.n : 0; if (me.sk <= was) return;
    P.bragSk = {w, n:me.sk}; const sp = SPECIES[me.sp] || {no:me.sp, en:me.sp};
    msg('Puben', me.sk + ' har skålt for fisken din på veggen (' + sp.no.toLowerCase() + ', ' + fmt(me.kg, 1) + ' kg).', me.sk + (me.sk === 1 ? ' has' : ' have') + ' raised a glass to your fish on the wall (' + sp.en.toLowerCase() + ', ' + fmt(me.kg, 1) + ' kg).');
  }
  function bragToast(id){
    const x = (BR.d || []).find(r => r.id === id); if (!cloudOn() || !x || x.me || x.mine) return;
    x.mine = true; x.sk = (x.sk || 0) + 1;
    const redraw = () => { if (typeof PUB3 !== 'undefined' && PUB3.panel === 'brag') PUB3.refresh(); };
    cloudRpc('pub_brag_toast', {target:id, wk:wk()}).then(r => {
      if (r === 'ok'){ toast(L('Skål for «' + peerName(x.boat) + '»!', 'Cheers to «' + peerName(x.boat) + '»!')); if (typeof cloudEv === 'function') cloudEv('pub_brag_toast', {sp:x.sp}); }
      else if (r !== 'again'){ x.mine = false; x.sk = Math.max(0, x.sk - 1); toast(L('Det gikk ikke nå.', 'That did not work now.')); }
      redraw();
    }).catch(() => { x.mine = false; x.sk = Math.max(0, x.sk - 1); toast(L('Det gikk ikke nå.', 'That did not work now.')); redraw(); });
  }
  const spName = sp => SPECIES[sp] ? L(SPECIES[sp].no, SPECIES[sp].en) : String(sp || '');
  // the wall's rows for the picture and the panel: [{id, sp, name, kg, boat, user, sk, me, mine}], the biggest first
  const bragRows = () => (BR.d || []).map(x => ({id:x.id, sp:x.sp, name:spName(x.sp), kg:+x.kg || 0, boat:peerName(x.boat || ''), user:x.user ? peerName(x.user) : '', sk:+x.sk || 0, me:!!x.me, mine:!!x.mine}));
  function bragHtml(){
    const h = ['<p>' + L('Ukas største fisk fra hver båt som har levert i havna, henger på veggen bak disken. Bare fisk som stemmer med leveringene, kommer opp.',
      'The week\'s biggest fish from each boat that has landed in the harbour hangs on the wall behind the bar. Only fish the landings bear out go up.') + '</p>'];
    if (!cloudOn()) return h.join('') + '<p class="pb-why">' + L('Logg inn for å se veggen og skåle.', 'Sign in to see the wall and raise a glass.') + '</p>';
    if (!BR.d) return h.join('') + '<p class="pb-why">' + (BR.err ? L('Fikk ikke tak i veggen nå.', 'Could not reach the wall now.') : L('Henter veggen …', 'Fetching the wall …')) + '</p>';
    const R = bragRows();
    if (!R.length) h.push('<p class="pb-why">' + L('Ingen fisk på veggen ennå denne uka.', 'No fish on the wall yet this week.') + '</p>');
    else h.push('<ul class="pb-who pb-brag">' + R.map(x => '<li' + (x.me ? ' class="in"' : '') + '><b>' + esc(x.name) + ' · ' + fmt(x.kg, 1) + ' kg</b> <small>«' + esc(x.boat || '–') + '»' + (x.user ? ' · ' + esc(x.user) : '') + '</small> <i>' +
      L('skål ×' + x.sk, 'cheers ×' + x.sk) + '</i>' + (x.me ? '' : ' ' + btn('sk:' + x.id, x.mine ? L('Skålt', 'Cheered') : L('🍺 Skål', '🍺 Cheers'), x.mine)) + '</li>').join('') + '</ul>');
    if (R.length) h.push('<p class="pb-why">' + L('Skål er gratis: et nikk til fangsten, én gang per fisk og uke. Din egen fisk kan du ikke skåle for.', 'A cheer is free: a nod to the catch, once a fish and week. You cannot cheer your own fish.') + '</p>');
    const U = S.uke && S.uke.big;
    if (U && U.w === wk() && SPECIES[U.sp] && !R.some(x => x.me)) h.push('<p class="pb-why">' + L('Din største fisk denne uka er ' + spName(U.sp).toLowerCase() + ' på ' + fmt(U.kg, 1) + ' kg. Den kommer på veggen når den er levert og båten har levert i havna denne uka.',
      'Your biggest fish this week is a ' + spName(U.sp).toLowerCase() + ' of ' + fmt(U.kg, 1) + ' kg. It goes on the wall once it is landed and the boat has landed in this harbour this week.') + '</p>');
    return h.join('');
  }

  // ---------- the harbour's fiskarlag ----------
  const LAG_PER = 1500, LAG_PAY = 3000;
  const LG = {d:null, at:0, busy:false, err:false};
  function lagFetch(cb){
    if (!cloudOn() || LG.busy || Date.now() - LG.at < 30000) return; LG.busy = true;
    // (the club's harbour's place goes along, for the story in Kystposten when the goal is reached; 20261030140000_lag_goal.sql)
    const q = LG.d && LG.d.port ? portById(LG.d.port) : null, pp = q ? q.p : S.boat.pos, at = {x:+pp.x.toFixed(3), y:+pp.y.toFixed(3)};   // (the boat's place until the club is known this session)
    cloudRpc('lag_get', Object.assign({w:wk()}, at)).then(d => { LG.d = d; LG.err = false; lagHit(d); lagWeek(d); }).catch(() => { LG.err = true; }).finally(() => { LG.at = Date.now(); LG.busy = false; if (cb) cb(); });
  }
  // the goal reached, as the server says it (once a week for this player): a word from the club, and the event
  // a week with a landing as a member counts for the badge «Fiskarlaget: uker med levering» (core/09f-merker.js lagw; F2)
  function lagWeek(d){
    if (!d || !d.port) return; const me = (d.members || []).find(m => m.me); if (!me || !(me.kg > 0)) return;
    const P = S.pubSoc || (S.pubSoc = {}), W = P.lagWk || (P.lagWk = {}), w = wk(); if (W[w]) return; W[w] = 1;
    if (typeof achCheck === 'function') try { achCheck(); } catch (e){}
  }
  // ---------- the club's notice board: fixed lines, never free text (F2, 20261030160000_lag_board.sql) ----------
  // {sp} is the species the boat last landed or holds most of, {place} where she last fished (the nearest harbour and the miles from it)
  const LAG_LINES = [['Jeg går ut i morgen tidlig.', 'I go out early tomorrow.'], ['Jeg blir i havn i morgen.', 'I stay in harbour tomorrow.'],
    ['{Sp}en står {place}.', 'The {sp} stands {place}.'], ['Tynt med {sp} {place}.', 'Thin on {sp} {place}.'],
    ['Noen som vil dele garn?', 'Anyone want to share nets?'], ['Noen som vil slå følge ut?', 'Anyone want to go out together?'],
    ['God pris på {sp} hos mottaket.', 'Good price for {sp} at the plant.'], ['Kuling i vente, jeg blir hjemme.', 'A gale is coming, I stay home.'],
    ['Takk for hjelpa i dag!', 'Thanks for the help today!'], ['Full last i dag!', 'Full hold today!']];
  const LAG_MAX_DAY = 3, LB = {got:[], at:0, busy:false, err:false, sent:0};
  // what the boat would say: the species and the place from her own day
  function lagMine(){
    const last = (S.sales || [])[S.sales.length - 1], hold = {}; for (const x of S.hold || []) hold[x.sp] = (hold[x.sp] || 0) + x.kg;
    let sp = null; if (last && last.sp && last.sp.length) sp = last.sp.slice().sort((a, b) => b[1] - a[1])[0][0]; else for (const k in hold) if (!sp || hold[k] > hold[sp]) sp = k;
    const mk = (S.marks || [])[S.marks.length - 1]; let place = null, nm = null;
    if (mk){ const np = PORTS.filter(q => q.mottak || !q.sted).sort((a, b) => dist(a.p, mk) - dist(b.p, mk))[0]; if (np){ place = np.id; nm = Math.round(dist(np.p, mk) / NM * 10) / 10; } }
    return {sp, place, nm};
  }
  const lagPlace = (place, nm) => { const q = place && portById(place); if (!q) return L('på feltet', 'on the grounds'); return nm != null && nm >= 1.5 ? fmt(nm, 1) + ' nm ' + L('fra', 'from') + ' ' + q.name : L('ved', 'off') + ' ' + q.name; };
  function lagLine(x){
    const ln = LAG_LINES[x.k]; if (!ln) return ''; const sp = x.sp && SPECIES[x.sp] ? L(SPECIES[x.sp].no, SPECIES[x.sp].en).toLowerCase() : L('fisken', 'the fish');
    return L(ln[0], ln[1]).replace('{Sp}', sp[0].toUpperCase() + sp.slice(1)).replace('{sp}', sp).replace('{place}', lagPlace(x.place, x.nm));
  }
  function lagBoardFetch(cb){
    if (!cloudOn() || LB.busy || Date.now() - LB.at < 15000) return; LB.busy = true;
    cloudRpc('lag_board', {}).then(r => { LB.got = Array.isArray(r) ? r : []; LB.err = false; }).catch(() => { LB.err = true; }).finally(() => { LB.at = Date.now(); LB.busy = false; if (cb) cb(); });
  }
  function lagPost(k){
    if (!cloudOn() || !LAG_LINES[k]) return; const m = lagMine(), needs = /\{sp\}|\{Sp\}|\{place\}/.test(LAG_LINES[k][0]);
    cloudRpc('lag_post', {k, sp:needs ? m.sp : null, place:needs ? m.place : null, nm:needs ? m.nm : null, boat:String(S.boatName || '').slice(0, 24)}).then(r => {
      if (r === 'ok'){ LB.sent++; toast(L('Lappen henger på tavla.', 'The note is on the board.')); if (typeof cloudEv === 'function') cloudEv('lag_post', {k}); LB.at = 0; lagBoardFetch(() => { if (PUB3.panel === 'lag') PUB3.openSpot('lag'); }); }
      else if (r === 'wait') toast(L('Tre lapper om dagen holder. Mer i morgen.', 'Three notes a day is enough. More tomorrow.'));
      else toast(L('Det gikk ikke nå.', 'That did not work now.')); }).catch(() => toast(L('Det gikk ikke nå.', 'That did not work now.')));
  }
  // the board's lines, newest first (n of them), and the buttons to leave one
  function lagBoardHtml(n, withBtns){
    const h = [], got = LB.got.slice(0, n || 30);
    if (!got.length) h.push('<p class="pb-why">' + (LB.err ? L('Fikk ikke tak i tavla nå.', 'Could not reach the board now.') : L('Ingen lapper på tavla de siste to døgnene.', 'No notes on the board in the last two days.')) + '</p>');
    else h.push('<ul class="pb-got pb-board">' + got.map(x => { const m = Math.round((x.age || 0) / 60), when = m < 1 ? L('nå', 'now') : m < 60 ? L(m + ' min siden', m + ' min ago') : L(Math.round(m / 60) + ' t siden', Math.round(m / 60) + ' h ago');
      return '<li><b>' + (x.me ? L('Deg', 'You') : esc(x.user ? peerName(x.user) : L('Ukjent', 'Unknown'))) + '</b>' + (x.boat ? ' <small>«' + esc(x.boat) + '»</small>' : '') + ': ' + esc(lagLine(x)) + ' <small>' + when + '</small></li>'; }).join('') + '</ul>');
    if (withBtns){ const mine = LB.got.filter(x => x.me && (x.age || 0) < 86400).length, full = mine >= LAG_MAX_DAY, m = lagMine();
      h.push('<p class="pb-why">' + (full ? L('Du har hengt opp tre lapper i dag. Mer i morgen.', 'You have put up three notes today. More tomorrow.') : L('Heng opp en lapp (høyst tre om dagen, henger i to døgn):', 'Put up a note (at most three a day, stays two days):')) + '</p>');
      h.push('<div class="pb-gr">' + LAG_LINES.map((ln, i) => btn('lp:' + i, esc(lagLine({k:i, sp:m.sp, place:m.place, nm:m.nm})), full)).join('') + '</div>'); }
    return h.join('');
  }
  function lagHit(d){
    if (!d || !d.port || !d.hit) return; const w = wk(), P = S.pubSoc || (S.pubSoc = {}); if (P.lagHitW === w) return; P.lagHitW = w;
    const q = portById(d.port), nm = q ? q.name : d.port;
    msg('Fiskarlaget i ' + nm, 'Ukas mål er nådd: ' + fmt(d.kg, 0) + ' kg fra ' + d.active + ' båter. Hent din del i puben, og Kystposten skriver om laget.', 'This week\'s goal is reached: ' + fmt(d.kg, 0) + ' kg from ' + d.active + ' boats. Collect your share in the pub, and Kystposten writes about the club.');
    if (typeof cloudEv === 'function') cloudEv('lag_goal_hit', {port:d.port, w, kg:d.kg, n:d.active, me:(d.members || []).some(m => m.me && m.kg > 0)});
  }
  // the week's goal: 1 500 kg for each member who has landed this week (at least one)
  // (the server's goal and sum when it has them, 20261030140000_lag_goal.sql; the same rule counted here for a server from before)
  const lagGoal = d => d.goal > 0 ? d.goal : LAG_PER * Math.max(1, (d.members || []).filter(m => m.kg > 0).length);
  const lagSum = d => d.kg != null ? d.kg : (d.members || []).reduce((a, m) => a + (m.kg || 0), 0);
  function lagHtml(){
    const pt = portById(S.boat.port), nm = pt ? pt.name : '', h = [];
    if (typeof LAG2 !== 'undefined') h.push(LAG2.pubHtml() + '<div class="pb-bt">' + btn('o:lag', L('Åpne Fiskarlag-appen', 'Open the Fiskarlag app'), false, 'pri') + '</div><h5>' + L('Laget i havna', 'The harbour club') + '</h5>');   // (Fiskarlag 2 FL1: ui/10x-lag.js)
    h.push('<p>' + L('Fiskarlaget i ' + nm + ' samler fiskerne som hører til her. Hver uke har laget et felles mål: 1 500 kg for hver som har levert. Når laget når det, får alle som er med ' + kr(LAG_PAY) + '. Den som ikke har fisket, trekker ikke målet opp.',
      'The fishing club of ' + nm + ' gathers the fishers who belong here. Every week the club has a shared goal: 1,500 kg for each who has landed. When the club reaches it, everyone in it gets ' + kr(LAG_PAY) + '. One who has not fished does not raise the goal.') + '</p>');
    if (!cloudOn()) return h.join('') + '<p class="pb-why">' + L('Fiskarlaget krever at du er logget inn.', 'The fishing club needs you to be signed in.') + '</p>';
    const d = LG.d;
    if (!d) return h.join('') + '<p class="pb-why">' + (LG.err ? L('Fikk ikke kontakt med laget nå.', 'Could not reach the club now.') : L('Henter laget …', 'Fetching the club …')) + '</p>';
    if (!d.port) return h.join('') + '<div class="pb-bt">' + btn('lagjoin', L('Bli med i fiskarlaget', 'Join the fishing club'), false, 'pri') + '</div>';
    if (d.port !== S.boat.port){ const q = portById(d.port);
      return h.join('') + '<p>' + L('Du er med i fiskarlaget i ' + (q ? q.name : d.port) + '.', 'You are in the fishing club of ' + (q ? q.name : d.port) + '.') + '</p><div class="pb-bt">' + btn('lagjoin', L('Bytt til laget her', 'Switch to the club here'), false, 'pri') + '</div>'; }
    const goal = lagGoal(d), sum = lagSum(d), pc = Math.min(100, Math.round(sum / goal * 100)), w = wk(), P = S.pubSoc || {};
    h.push('<div class="pb-goal"><div style="width:' + pc + '%"></div></div><p><b>' + fmt(sum, 0) + ' / ' + fmt(goal, 0) + ' kg</b> ' + L('denne uka', 'this week') + '</p>');
    if (sum >= goal) h.push(P.lagW === w ? '<p class="pb-why">' + L('Ukas mål er nådd, og du har fått din del. Nytt mål neste uke.', 'This week\'s goal is reached and you have had your share. A new goal next week.') + '</p>' : '<div class="pb-bt">' + btn('lagpay', L('Hent din del', 'Collect your share') + ' · ' + kr(LAG_PAY), false, 'pri') + '</div>');
    h.push('<ul class="pb-who">' + (d.members || []).map(m => '<li>' + (m.me ? '<b>' + L('Deg', 'You') + '</b>' : esc(m.user ? peerName(m.user) : L('Ukjent', 'Unknown'))) + ' · ' + fmt(m.kg, 0) + ' kg</li>').join('') + '</ul>');
    h.push('<h5>' + L('Tavla', 'The board') + '</h5>' + lagBoardHtml(30, true));
    if (!LB.at) lagBoardFetch(() => { if (PUB3.panel === 'lag') PUB3.openSpot('lag'); });
    h.push('<div class="pb-bt">' + btn('lagleave', L('Gå ut av laget', 'Leave the club')) + '</div>');
    return h.join('');
  }
  function lagJoin(port){
    cloudRpc('lag_join', {port, w:wk()}).then(r => { if (r === 'wait') toast(L('Du kan bytte lag når uka er over.', 'You can change club when the week is over.')); else if (r !== 'ok') toast(L('Det gikk ikke nå.', 'That did not work now.')); LG.at = 0; lagFetch(() => { if (PUB3.panel === 'lag') PUB3.openSpot('lag'); }); })
      .catch(() => toast(L('Det gikk ikke nå.', 'That did not work now.')));
  }
  function lagPay(){
    const d = LG.d, w = wk(), P = S.pubSoc || (S.pubSoc = {}); if (!d || !d.port || P.lagW === w || lagSum(d) < lagGoal(d)) return;
    P.lagW = w; book('annet', LAG_PAY, 'Fiskarlagets premie', 'The fishing team\'s prize'); if (typeof achAdd === 'function'){ achAdd('lag'); if (typeof achCheck === 'function') achCheck(); }
    msg('Fiskarlaget', L('Laget nådde ukas mål. Du fikk ' + kr(LAG_PAY) + '.', 'The club reached the week\'s goal. You got ' + kr(LAG_PAY) + '.'), 'The club reached the week\'s goal. You got ' + kr(LAG_PAY) + '.'); save();
  }

  // ---------- the week's quiz: five questions from the bank, the same for everyone in a game week ----------
  // [question, [three answers], the right one's index], each in Norwegian and English
  const QUIZ = [
    [['Hvor gyter mesteparten av skreien?', 'Where does most of the skrei spawn?'], [['Lofoten', 'Lofoten'], ['Oslofjorden', 'The Oslofjord'], ['Skagerrak', 'Skagerrak']], 0],
    [['Hva er skrei?', 'What is skrei?'], [['Kjønnsmoden torsk som vandrer fra Barentshavet for å gyte', 'Mature cod that migrates from the Barents Sea to spawn'], ['Ung sei langs land', 'Young saithe near the shore'], ['Tørket hyse', 'Dried haddock']], 0],
    [['Hvilken fisk er verdens største flatfisk?', 'Which fish is the world\'s largest flatfish?'], [['Rødspette', 'Plaice'], ['Kveite', 'Atlantic halibut'], ['Flyndre', 'Flounder']], 1],
    [['Hvilken farge har lanternen på styrbord side?', 'What colour is the starboard sidelight?'], [['Rød', 'Red'], ['Grønn', 'Green'], ['Hvit', 'White']], 1],
    [['Hvilken farge har lanternen på babord side?', 'What colour is the port sidelight?'], [['Rød', 'Red'], ['Grønn', 'Green'], ['Gul', 'Yellow']], 0],
    [['Hvor langt er en nautisk mil?', 'How long is a nautical mile?'], [['1 609 meter', '1,609 metres'], ['1 852 meter', '1,852 metres'], ['2 000 meter', '2,000 metres']], 1],
    [['Hva er en knop?', 'What is a knot?'], [['Én nautisk mil i timen', 'One nautical mile an hour'], ['Én kilometer i timen', 'One kilometre an hour'], ['Én meter i sekundet', 'One metre a second']], 0],
    [['Hva kalles dokumentet som fylles ut når fisken leveres?', 'What is the document filled in when the fish is landed?'], [['Sluttseddel', 'Landing note (sluttseddel)'], ['Fangstdagbok', 'Catch log'], ['Kvotebrev', 'Quota letter']], 0],
    [['Hvem selger førstehåndsfisken fra Nordmøre til Finnmark?', 'Who sells the first-hand fish from Nordmøre to Finnmark?'], [['Kystens Fiskesalgslag', 'Kystens Fiskesalgslag'], ['Kystverket', 'The Coastal Administration'], ['Havinstituttet', 'The Ocean Institute']], 0],
    [['Hvem fastsetter reguleringene for fisket i Norge?', 'Who sets the rules for fishing in Norway?'], [['Kystverket', 'The Coastal Administration'], ['Fiskeridirektoratet', 'The Directorate of Fisheries'], ['Sjøfartsdirektoratet', 'The Maritime Authority']], 1],
    [['Hva betyr blad B i fiskermanntallet?', 'What does sheet B in the fishermen\'s register mean?'], [['Fiske som hovedyrke', 'Fishing as the main occupation'], ['Fiske som biyrke', 'Fishing on the side'], ['Fritidsfisker', 'Recreational fisher']], 0],
    [['Hvordan kjenner du igjen en hyse?', 'How do you tell a haddock?'], [['En svart flekk over brystfinnen', 'A black spot above the pectoral fin'], ['Rød farge', 'A red colour'], ['Ingen sidelinje', 'No lateral line']], 0],
    [['Hva er tørrfisk?', 'What is stockfish (tørrfisk)?'], [['Torsk tørket på hjell uten salt', 'Cod dried on racks without salt'], ['Saltet og tørket torsk', 'Salted and dried cod'], ['Røkt laks', 'Smoked salmon']], 0],
    [['Hva er klippfisk?', 'What is klippfisk?'], [['Saltet og tørket torsk', 'Salted and dried cod'], ['Fersk sei', 'Fresh saithe'], ['Torsk tørket uten salt', 'Cod dried without salt']], 0],
    [['Hvordan kom kongekrabben til Barentshavet?', 'How did the red king crab come to the Barents Sea?'], [['Sovjetiske forskere satte den ut på 1960-tallet', 'Soviet scientists released it in the 1960s'], ['Den fulgte Golfstrømmen fra Karibia', 'It followed the Gulf Stream from the Caribbean'], ['Den kom med ballastvann fra Japan i 2000', 'It came in ballast water from Japan in 2000']], 0],
    [['Hvor står blåkveita?', 'Where is Greenland halibut found?'], [['Dypt, langs eggakanten', 'Deep, along the continental slope'], ['I fjæra', 'On the foreshore'], ['I elvene', 'In the rivers']], 0],
    [['Hva er en juksa?', 'What is a juksa?'], [['Et snøre med pilk og kroker som rykkes opp og ned', 'A line with a jig and hooks worked up and down'], ['Et garn med store masker', 'A net with a wide mesh'], ['En teine for krabbe', 'A pot for crab']], 0],
    [['Hva var en rorbu?', 'What was a rorbu?'], [['Et hus der tilreisende fiskere bodde under fisket', 'A house where visiting fishers lived during the season'], ['Et lager for salt', 'A store for salt'], ['Et fyr', 'A lighthouse']], 0],
    [['Hva er bifangst?', 'What is bycatch?'], [['Fisk av andre arter enn den du fisker etter', 'Fish of other species than the one you fish for'], ['Fisk under minstemål', 'Fish under the minimum size'], ['Fisk som selges direkte', 'Fish sold directly']], 0],
    [['Hva står AIS for?', 'What does AIS stand for?'], [['Automatic Identification System', 'Automatic Identification System'], ['Arctic Ice Service', 'Arctic Ice Service'], ['Anchor Information Signal', 'Anchor Information Signal']], 0],
    [['Hvor mye vind er liten kuling?', 'How much wind is a strong breeze (liten kuling)?'], [['22–27 knop', '22–27 knots'], ['8–12 knop', '8–12 knots'], ['48–55 knop', '48–55 knots']], 0],
    [['Hvilken styrke på Beaufort-skalaen er storm?', 'Which Beaufort force is a storm?'], [['6', '6'], ['8', '8'], ['10', '10']], 2],
    [['Hvilket år fikk Norge sin økonomiske sone på 200 nautiske mil?', 'In which year did Norway get its 200 nautical mile economic zone?'], [['1977', '1977'], ['1952', '1952'], ['1994', '1994']], 0],
    [['Hvem har ansvaret for fyr og sjømerker langs kysten?', 'Who looks after the lighthouses and sea marks?'], [['Kystverket', 'The Coastal Administration'], ['Forsvaret', 'The Armed Forces'], ['Kommunen', 'The municipality']], 0],
    [['Hva er mareld?', 'What is mareld?'], [['Plankton som lyser i sjøen', 'Plankton that glows in the sea'], ['Nordlys over havet', 'Northern lights over the sea'], ['Varme fra havbunnen', 'Heat from the sea floor']], 0],
    [['Hvilken familie hører seien til?', 'Which family does the saithe belong to?'], [['Torskefamilien', 'The cod family'], ['Laksefamilien', 'The salmon family'], ['Sildefamilien', 'The herring family']], 0],
    [['Hvilken side er babord?', 'Which side is port?'], [['Venstre når du ser forover', 'Left when looking forward'], ['Høyre når du ser forover', 'Right when looking forward'], ['Akterenden', 'The stern']], 0],
    [['Hva kalles torsken som holder seg langs kysten hele året?', 'What is the cod that stays along the coast all year called?'], [['Kysttorsk', 'Coastal cod'], ['Skrei', 'Skrei'], ['Polartorsk', 'Polar cod']], 0],
    [['Hva bruker steinbiten de kraftige tennene til?', 'What does the wolffish use its strong teeth for?'], [['Å knuse skjell og kråkeboller', 'To crush shells and sea urchins'], ['Å grave huler', 'To dig burrows'], ['Å jage sild', 'To chase herring']], 0],
    [['Hvilken farge har uer?', 'What colour is the redfish (uer)?'], [['Rød', 'Red'], ['Grønn', 'Green'], ['Svart', 'Black']], 0]
  ];
  const QUIZ_N = 5, QUIZ_PAY = 400;
  function quizSet(w){
    // the same five for everyone in the week: a shuffle seeded by the week
    let s = (w * 2654435761) >>> 0; const r = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296, ix = QUIZ.map((_, i) => i);
    for (let i = ix.length - 1; i > 0; i--){ const j = Math.floor(r() * (i + 1)); [ix[i], ix[j]] = [ix[j], ix[i]]; }
    return ix.slice(0, QUIZ_N);
  }
  function quizState(){ const w = wk(), P = S.pubSoc || (S.pubSoc = {}); if (!P.quiz || P.quiz.w !== w) P.quiz = {w, a:[]}; return P.quiz; }
  function quizHtml(){
    // (on the evening the week's quiz stands behind a button, so the live one fits the panel in landscape)
    const N = liveNow(); if (N && !LV.week) return liveHtml(N) + '<div class="pb-bt">' + btn('qweek', L('Ukas quiz', 'This week\'s quiz')) + '</div>';
    return (N ? liveHtml(N) + '<h5>' + L('Ukas quiz', 'This week\'s quiz') + '</h5>' : '') + weekHtml() +
      (N ? '' : '<p class="pb-why">' + L('Hver fredag kl. 20:00 går live-quizen på tavla for alle som er i puben.', 'Every Friday at 20:00 the live quiz goes on the board for everyone in the pub.') + '</p>');
  }
  function weekHtml(){
    const Q = quizState(), set = quizSet(Q.w), i = Q.a.length, right = Q.a.filter((a, k) => a === QUIZ[set[k]][2]).length;
    if (i >= QUIZ_N) return '<p>' + L('Du har tatt ukas quiz: ' + right + ' av ' + QUIZ_N + ' riktige, og fikk ' + kr(right * QUIZ_PAY) + '.', 'You have done this week\'s quiz: ' + right + ' of ' + QUIZ_N + ' right, and got ' + kr(right * QUIZ_PAY) + '.') + '</p><p class="pb-why">' + L('Ny quiz neste uke.', 'A new quiz next week.') + '</p>' +
      set.map((qi, k) => { const q = QUIZ[qi], ok = Q.a[k] === q[2]; return '<p class="pb-qa">' + (ok ? '✔ ' : '✘ ') + esc(L(...q[0])) + ' <small>' + esc(L(...q[1][q[2]])) + '</small></p>'; }).join('');
    const q = QUIZ[set[i]];
    return '<p class="pb-why">' + L('Spørsmål ' + (i + 1) + ' av ' + QUIZ_N + ' · ' + kr(QUIZ_PAY) + ' for hvert riktige svar', 'Question ' + (i + 1) + ' of ' + QUIZ_N + ' · ' + kr(QUIZ_PAY) + ' for each right answer') + '</p><p class="pb-say">' + esc(L(...q[0])) + '</p>' +
      '<div class="pb-qs">' + q[1].map((a, k) => btn('qz:' + k, esc(L(...a)))).join('') + '</div>';
  }
  function quizAnswer(k){
    const Q = quizState(), set = quizSet(Q.w), i = Q.a.length; if (i >= QUIZ_N) return;
    const q = QUIZ[set[i]], ok = k === q[2]; Q.a.push(k);
    if (ok){ book('annet', QUIZ_PAY, 'Pubquiz', 'Pub quiz'); }
    toast(ok ? L('Riktig! +' + kr(QUIZ_PAY), 'Right! +' + kr(QUIZ_PAY)) : L('Feil. Riktig svar: ', 'Wrong. The answer: ') + L(...q[1][q[2]]));
    if (Q.a.length >= QUIZ_N){ const right = Q.a.filter((a, j) => a === QUIZ[set[j]][2]).length;
      if (right === QUIZ_N && typeof achAdd === 'function'){ achAdd('quiz'); if (typeof achCheck === 'function') achCheck(); }
      msg('Puben', L('Ukas quiz: ' + right + ' av ' + QUIZ_N + ' riktige.', 'This week\'s quiz: ' + right + ' of ' + QUIZ_N + ' right.'), 'This week\'s quiz: ' + right + ' of ' + QUIZ_N + ' right.'); }
    save();
  }

  // ---------- the live quiz on Friday evening (Puben 2 P5, punkt 3, steg 195; 20261204140000_pub_midtpunkt.sql) ----------
  // Once a game week, Friday 20:00 game time (hour 110 of the week: the same moment for everyone in the shared world, WCLOCK), five
  // questions go on the chalkboard (ui/09b-pub.js draws them), one a game slot of 6 minutes (1 real minute): 4.5 game minutes (45 s)
  // to answer, then the right one stands for the rest. Everyone in the same pub (the chat's room) answers on the server, which takes an
  // answer only while its question is open by its own clock; the answers of the others come in every 3 s, and the game counts who was
  // right from its bank (QUIZ): 400 kr for each right answer, as the week's quiz, paid when the question has closed. The questions are
  // five from the bank that are not the week's own; the week's quiz stands as before for those who do not come. Two game hours before,
  // the board says when; an hour after, the evening's best stand on it. A guest watches and cannot answer.
  const LQ = {H:110, N:5, slot:0.1, open:0.075, pre:2, post:1, rs:600};   // (rs: real seconds in a game hour, GAME_RATE 6)
  function liveSet(w){
    const own = new Set(quizSet(w)); let s = ((w + 7919) * 2246822519) >>> 0; const r = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
    const ix = QUIZ.map((_, i) => i).filter(i => !own.has(i));
    for (let i = ix.length - 1; i > 0; i--){ const j = Math.floor(r() * (i + 1)); [ix[i], ix[j]] = [ix[j], ix[i]]; }
    return ix.slice(0, LQ.N);
  }
  // the game hour to the second: the shared world's clock (worldTf) where there is one, else the game's minute and its fraction. S.t
  // steps in whole game minutes (10 real s), so the clock jumped 10 s at a time and the client held a question open 50 s while the
  // server closes it after 48.6 (kontrollen 04.12.2026)
  const liveH = () => typeof WCLOCK !== 'undefined' && WCLOCK.on && typeof worldTf === 'function' ? worldTf() / 60 : (S.t + (typeof currentFrac === 'function' ? currentFrac() : 0)) / 60;
  // where the evening is at game hour H: null outside it, else {w, ph ('pre', 'q' or 'post'), i (the question), open, left (real s)}
  function liveNow(H){
    H = H == null ? liveH() : H; const w = weekOf(H), t = H - (w * 168 + LQ.H), end = LQ.N * LQ.slot;
    if (t < -LQ.pre || t >= end + LQ.post) return null;
    if (t < 0) return {w, ph:'pre', i:-1, open:false, left:Math.ceil(-t * LQ.rs)};
    if (t >= end) return {w, ph:'post', i:LQ.N, open:false, left:0};
    const i = Math.min(LQ.N - 1, Math.floor(t / LQ.slot)), into = t - i * LQ.slot, open = into < LQ.open;
    return {w, ph:'q', i, open, left:Math.max(0, Math.ceil(((open ? LQ.open : LQ.slot) - into) * LQ.rs))};
  }
  const liveClosed = (w, i, H) => (H == null ? liveH() : H) >= w * 168 + LQ.H + i * LQ.slot + LQ.open;
  const LV = {d:[], at:0, busy:false, key:'', sent:{}, week:false};
  function liveState(w){ const P = S.pubSoc || (S.pubSoc = {}); if (!P.live || P.live.w !== w) P.live = {w, a:{}, paid:{}}; return P.live; }
  function liveFetch(cb){
    const N = liveNow(), room = chatRoom(); if (!cloudOn() || LV.busy || !N || N.ph === 'pre' || !room) return;
    const key = N.w + '|' + room; if (key !== LV.key){ LV.key = key; LV.d = []; }
    LV.busy = true;
    cloudRpc('pub_live_get', {room, wk:N.w}).then(r => {
      if (LV.key !== key || !Array.isArray(r)) return; LV.d = r;
      // (my own answers, also from another device or an answer the server had before: 'again')
      const Q = liveState(N.w); for (const x of r) if (x.me && Q.a[x.q] == null) Q.a[x.q] = x.k;
    }).catch(() => {}).finally(() => { LV.busy = false; LV.at = Date.now(); if (cb) cb(); });
  }
  // the kroner for my right answers once their question has closed, once each (also when the pub is opened again after)
  function livePay(){
    const Q = (S.pubSoc || {}).live; if (!Q) return; const set = liveSet(Q.w); let n = 0;
    for (let i = 0; i < LQ.N; i++){ if (Q.paid[i] || Q.a[i] == null || !liveClosed(Q.w, i)) continue; Q.paid[i] = 1;
      if (Q.a[i] === QUIZ[set[i]][2]){ book('annet', QUIZ_PAY, 'Live-quiz i puben', 'Live quiz in the pub'); n++; } }
    if (n){ toast(L('Riktig! +' + kr(n * QUIZ_PAY), 'Right! +' + kr(n * QUIZ_PAY))); save(); }
  }
  // once a second from the pub's tick: true while the evening runs (the panel and the board are drawn again)
  function liveTick(cb){
    const N = liveNow(); livePay(); if (!N) return false;
    if (N.ph !== 'pre' && Date.now() - LV.at >= 3000) liveFetch(cb);
    return true;
  }
  function liveAnswer(k){
    const N = liveNow(); if (!N || N.ph !== 'q' || !N.open || !cloudOn() || !(k >= 0 && k <= 2)) return;
    const Q = liveState(N.w), i = N.i, key = N.w + ':' + i; if (Q.a[i] != null || LV.sent[key]) return; LV.sent[key] = 1;
    const redraw = () => { if (typeof PUB3 !== 'undefined' && PUB3.panel === 'quiz') PUB3.refresh(); };
    cloudRpc('pub_live_answer', {room:chatRoom(), wk:N.w, q:i, k}).then(r => {
      if (r === 'ok'){ Q.a[i] = k; save(); toast(L('Svaret ditt er med.', 'Your answer is in.')); LV.at = 0; liveFetch(redraw); }
      else if (r === 'again'){ LV.at = 0; liveFetch(redraw); }
      else { LV.sent[key] = 0; toast(r === 'late' ? L('For sent: spørsmålet er stengt.', 'Too late: the question is closed.') : L('Svaret kom ikke fram.', 'The answer did not get through.')); }
      redraw();
    }).catch(() => { LV.sent[key] = 0; toast(L('Svaret kom ikke fram.', 'The answer did not get through.')); redraw(); });
  }
  // the evening's scores so far: [{id, user, n, me}], the most right answers first (only the questions that have closed count)
  function liveScores(w){
    const set = liveSet(w), by = new Map();
    for (const x of LV.d){ if (!(x.q >= 0 && x.q < LQ.N)) continue; const e = by.get(x.id) || {id:x.id, user:x.me ? L('Deg', 'You') : peerName(x.user || ''), n:0, me:!!x.me}; by.set(x.id, e);
      if (liveClosed(w, x.q) && x.k === QUIZ[set[x.q]][2]) e.n++; }
    return [...by.values()].sort((a, b) => b.n - a.n || (a.me ? -1 : 1));
  }
  // how many answered question i, and each answer's count
  function liveCount(i){ const c = [0, 0, 0]; let n = 0; for (const x of LV.d) if (x.q === i && x.k >= 0 && x.k <= 2){ c[x.k]++; n++; } return {n, c}; }
  const mmss = s => Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  const ABC = ['A', 'B', 'C'];
  // what the quiz panel shows apart from the clock: the panel is drawn again only when this changes, the clock in place every second
  // (a panel drawn again every second took a tap that fell between the finger down and up: kontrollen 04.12.2026)
  function liveSig(){ const N = liveNow(); if (!N) return ''; const Q = liveState(N.w);
    return [N.w, N.ph, N.i, N.open, JSON.stringify(Q.a), LV.d.length, LV.week, cloudOn(), S.lang].join('|'); }
  const liveLeft = () => { const N = liveNow(); return N ? mmss(N.left) : ''; };
  // what the chalkboard shows now (ui/09b-pub.js liveBoard draws it), or null outside the evening
  function liveBoard(){
    const N = liveNow(); if (!N) return null;
    if (N.ph === 'pre') return {ph:'pre', title:L('LIVE-QUIZ', 'LIVE QUIZ'), lines:[L('Fredag kl. 20:00', 'Friday at 20:00'), L('om ' + mmss(N.left), 'in ' + mmss(N.left)), L('Alle i puben er med', 'Everyone in the pub plays')]};
    if (N.ph === 'post'){ const top = liveScores(N.w).slice(0, 3);
      return {ph:'post', title:L('KVELDENS QUIZ', 'TONIGHT\'S QUIZ'), lines:top.length ? top.map((e, k) => (k + 1) + '. ' + e.user + '  ' + e.n + '/' + LQ.N) : [L('Ingen svarte i kveld', 'No one answered tonight')]}; }
    const q = QUIZ[liveSet(N.w)[N.i]], c = liveCount(N.i);
    return {ph:'q', title:L('Spørsmål ', 'Question ') + (N.i + 1) + '/' + LQ.N, q:L(...q[0]), a:q[1].map((x, k) => ABC[k] + '  ' + L(...x)), right:N.open ? -1 : q[2],
      foot:N.open ? mmss(N.left) + '  ·  ' + L(c.n + ' har svart', c.n + ' answered') : L('Riktig svar: ', 'The answer: ') + ABC[q[2]]};
  }
  function liveHtml(N){
    const Q = liveState(N.w), h = ['<div class="pb-card pb-live"><h5>' + L('Live-quiz i puben', 'Live quiz in the pub') + '</h5>'];
    const left = '<span class="pb-lq-left">' + mmss(N.left) + '</span>';
    if (N.ph === 'pre') h.push('<p>' + L('Fredag kl. 20:00 går quizen på tavla, om ' + left + '. Fem spørsmål, ett i minuttet, for alle som er i puben. ' + kr(QUIZ_PAY) + ' for hvert riktige svar.',
      'On Friday at 20:00 the quiz goes on the board, in ' + left + '. Five questions, one a minute, for everyone in the pub. ' + kr(QUIZ_PAY) + ' for each right answer.') + '</p>');
    else if (N.ph === 'q'){
      const q = QUIZ[liveSet(N.w)[N.i]], mine = Q.a[N.i], c = liveCount(N.i);
      h.push('<p class="pb-why">' + L('Spørsmål ' + (N.i + 1) + ' av ' + LQ.N, 'Question ' + (N.i + 1) + ' of ' + LQ.N) + ' · ' + (N.open ? '<span class="pb-lq-left">' + mmss(N.left) + '</span>' + L(' igjen', ' left') : L('stengt', 'closed')) + ' · ' + L(c.n + ' har svart', c.n + ' answered') + '</p>' +
        '<p class="pb-say">' + esc(L(...q[0])) + '</p><div class="pb-qs">' + q[1].map((a, k) => {
          const cls = !N.open && k === q[2] ? 'pri' : mine === k ? 'on' : '';
          return btn('lq:' + k, ABC[k] + ' · ' + esc(L(...a)) + (!N.open ? ' (' + c.c[k] + ')' : ''), !N.open || mine != null || !cloudOn(), cls); }).join('') + '</div>');
      if (!cloudOn()) h.push('<p class="pb-why">' + L('Logg inn for å svare.', 'Sign in to answer.') + '</p>');
      else if (!N.open) h.push('<p class="pb-why">' + (mine == null ? L('Du svarte ikke på dette.', 'You did not answer this one.') : mine === q[2] ? L('Riktig! +' + kr(QUIZ_PAY), 'Right! +' + kr(QUIZ_PAY)) : L('Feil. Riktig svar: ', 'Wrong. The answer: ') + esc(L(...q[1][q[2]]))) + ' ' + L('Neste spørsmål om ', 'Next question in ') + '<span class="pb-lq-left">' + mmss(N.left) + '</span>.' + '</p>');
    } else h.push('<p>' + L('Kveldens quiz er ferdig. Ny quiz neste fredag kl. 20:00.', 'Tonight\'s quiz is over. A new one next Friday at 20:00.') + '</p>');
    const sc = N.ph === 'pre' ? [] : liveScores(N.w);
    if (sc.length) h.push('<ol class="pb-live-top">' + sc.slice(0, 8).map(e => '<li' + (e.me ? ' class="here"' : '') + '>' + esc(e.user || '–') + ' · ' + e.n + '/' + LQ.N + '</li>').join('') + '</ol>');
    return h.join('') + '</div>';
  }

  // ---------- the pub's chat (Jonas 03.12.2026: «Tenker puben må ha en fysisk chat der spillere kan snakke sammen», «Fritekst nå»;
  // supabase/migrations/20261203100000_pub_chat.sql). The lines in the pub's room come every 3 s while someone else sits here or the
  // panel is open, else every 10 s; a line from one sitting in the pub stands as a bubble over her figure for 8 s (ui/09b-pub.js).
  // The filter, the pace, the reports, the blocking and who may write are the server's; the game says what the server answered.
  // A guest reads and cannot write (as greetings). Everything from the players goes through esc().
  const CH = {room:'', after:0, lines:[], busy:false, at:0, unread:0, sending:false, rep:null, blocks:null};
  const CH_KEEP = 15 * 60e3, CH_MAX = 140;
  // the room: the pub's place in plain letters, as the relay's «in the pub» (ui/10h-world.js pubPlace): two receivers in one town share it
  function chatRoom(){
    const pt = portById(S.boat.port), p = typeof pubPlace === 'function' ? pubPlace(pt) : String(pt ? pt.place || pt.name || '' : '').toLowerCase();
    return p.replace(/æ/g, 'ae').replace(/ø/g, 'o').replace(/å/g, 'a').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);
  }
  const chatCan = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user;
  function chatFetch(cb){
    const room = chatRoom(); if (!chatCan() || !room || CH.busy) return;
    if (room !== CH.room){ CH.room = room; CH.after = 0; CH.lines = []; CH.unread = 0; }
    CH.busy = true;
    cloudRpc('pub_chat_get', {room, after:CH.after}).then(r => {
      if (CH.room !== room || !r || !Array.isArray(r.lines)) return; const now = Date.now();
      // (the lines hidden since by reports or the admin, or from a writer silenced, banned or blocked, go from the list too)
      if (Array.isArray(r.gone) && r.gone.length){ const g = new Set(r.gone); CH.lines = CH.lines.filter(x => !g.has(x.id)); }
      for (const x of r.lines){ if (!x || !(x.id > CH.after)) continue; CH.after = x.id;
        CH.lines.push({id:x.id, from:String(x.from || ''), user:peerName(x.user || ''), body:String(x.body || '').slice(0, CH_MAX), me:!!x.me, at:now - (+x.age || 0) * 1000});
        if (!x.me && (+x.age || 0) < 30) CH.unread++; }
      CH.lines = CH.lines.filter(x => now - x.at < CH_KEEP).slice(-60);
      if (cb) cb();
    }).catch(() => {}).finally(() => { CH.busy = false; CH.at = Date.now(); });
  }
  // once a second from the pub's tick: fetch when it is time (3 s with others here or the panel open, else 10 s)
  function chatTick(busy, cb){ if (Date.now() - CH.at >= (busy ? 3000 : 10000)) chatFetch(cb); }
  // the newest line from a player (her id as the relay's) the last 8 s, for the bubble over her figure
  function chatBubble(id){ const now = Date.now(); for (let i = CH.lines.length - 1; i >= 0; i--){ const x = CH.lines[i]; if (now - x.at > 8000) return ''; if (x.from === id) return x.body; } return ''; }
  const CH_WHY = {guest:['Logg inn for å skrive i puben.', 'Sign in to write in the pub.'], name:['Velg et brukernavn under Innstillinger for å skrive i puben.', 'Choose a player name in Settings to write in the pub.'],
    banned:['Kontoen er stengt.', 'The account is closed.'], wait:['Vent litt før du skriver igjen.', 'Wait a little before writing again.'], bad:['Meldingen kom ikke fram.', 'The message did not get through.'],
    no:['Meldingen kom ikke fram.', 'The message did not get through.']};
  const CH_FILTER = {word:['Meldingen har et ord som ikke er lov her.', 'The message has a word that is not allowed here.'],
    link:['Lenker og e-postadresser er ikke lov i puben.', 'Links and e-mail addresses are not allowed in the pub.'],
    contact:['Telefonnummer, brukernavn i andre apper og invitasjoner dit er ikke lov i puben.', 'Phone numbers, handles in other apps and invitations there are not allowed in the pub.']};
  function chatSay(input){
    const t = String(input && input.value || '').replace(/\s+/g, ' ').trim().slice(0, CH_MAX); if (!t || CH.sending) return;
    if (!cloudOn()){ toast(L(...CH_WHY.guest)); return; }
    const room = chatRoom(); if (!room) return; CH.sending = true;
    cloudRpc('pub_say', {room, body:t}).then(r => {
      if (r && r.ok){ if (input) input.value = ''; CH.at = 0; chatFetch(() => { if (typeof PUB3 !== 'undefined') PUB3.chatRefresh(); }); return; }
      const why = r && r.why, w = why === 'filter' ? CH_FILTER[r.what] || CH_FILTER.word : why === 'muted' ? [L('Du kan ikke skrive i puben før ', 'You cannot write in the pub until ') + new Date(r.until).toLocaleString(S.lang === 'no' ? 'nb-NO' : 'en-GB'), ''] : CH_WHY[why] || CH_WHY.no;
      toast(why === 'muted' ? w[0] : L(w[0], w[1]));
    }).catch(() => toast(L(...CH_WHY.no))).finally(() => { CH.sending = false; });
  }
  const REP_WHY = [['Plaging', 'Bullying'], ['Stygt språk', 'Foul language'], ['Seksuelt', 'Sexual'], ['Annet', 'Other']];
  function chatReport(id, why){
    CH.rep = null; if (!cloudOn()) return;
    cloudRpc('pub_chat_report', {line:id, why}).then(r => toast(r === 'ok' ? L('Takk. Meldingen er rapportert.', 'Thank you. The message is reported.') : r === 'again' ? L('Du har rapportert den før.', 'You have reported it before.') : L(...CH_WHY.no))).catch(() => toast(L(...CH_WHY.no)));
  }
  function chatBlock(who){
    CH.rep = null; if (!cloudOn()) return;
    cloudRpc('pub_block', {who, on_:true}).then(r => { if (r === 'ok'){ CH.lines = CH.lines.filter(x => x.from !== who); chatBlocksFetch(() => { if (typeof PUB3 !== 'undefined') PUB3.chatRefresh(); }); if (typeof PUB3 !== 'undefined') PUB3.chatRefresh(); toast(L('Spilleren er blokkert. Du ser ikke meldingene hennes lenger.', 'The player is blocked. You no longer see her messages.')); } else toast(L(...CH_WHY.no)); })
      .catch(() => toast(L(...CH_WHY.no)));
  }
  // the players I have blocked, with «Opphev» (fetched when the panel opens)
  function chatBlocksFetch(cb){ if (!cloudOn()) return; cloudRpc('pub_blocks', {}).then(r => { CH.blocks = Array.isArray(r) ? r : []; if (cb) cb(); }).catch(() => {}); }
  function chatUnblock(who){ cloudRpc('pub_block', {who, on_:false}).then(() => { CH.at = 0; CH.after = 0; CH.lines = []; chatBlocksFetch(() => { if (typeof PUB3 !== 'undefined') PUB3.chatRefresh(); }); chatFetch(() => { if (typeof PUB3 !== 'undefined') PUB3.chatRefresh(); }); }).catch(() => toast(L(...CH_WHY.no))); }
  // the panel's list (redrawn alone, so what is being written stays in the field)
  function chatList(){
    const now = Date.now(), ago = x => { const m = Math.round((now - x.at) / 60000); return m < 1 ? L('nå', 'now') : L(m + ' min', m + ' min'); };
    const bl = CH.blocks && CH.blocks.length ? '<p class="pb-why">' + L('Blokkert: ', 'Blocked: ') + CH.blocks.map(b => esc(b.user || '–') + ' ' + btn('cub:' + b.who, L('Opphev', 'Unblock'))).join(' ') + '</p>' : '';
    if (!CH.lines.length) return '<p class="pb-why">' + L('Ingen har sagt noe her de siste 15 minuttene.', 'Nobody has said anything here in the last 15 minutes.') + '</p>' + bl;
    return bl + '<ul class="pb-chat">' + CH.lines.map(x => '<li' + (x.me ? ' class="me"' : '') + '><b>' + esc(x.me ? L('Deg', 'You') : x.user || '–') + '</b> ' + esc(x.body) + ' <small>' + ago(x) + '</small>' +
      (!x.me && cloudOn() ? (CH.rep === x.id ? '<div class="pb-rep">' + REP_WHY.map((w, i) => btn('crw:' + x.id + ':' + i, esc(L(w[0], w[1])))).join('') + btn('cb:' + x.from, esc(L('Blokker ' + (x.user || ''), 'Block ' + (x.user || ''))), false, 'warn') + btn('crx', '✕') + '</div>'
        : ' ' + btn('cr:' + x.id, '⚑', false, 'pb-flag')) : '') + '</li>').join('') + '</ul>';
  }
  function chatHtml(){
    CH.unread = 0;
    return '<div class="pb-chat-list">' + chatList() + '</div>' +
      (cloudOn() ? '<div class="pb-chat-f"><input class="pb-chat-in" type="text" maxlength="' + CH_MAX + '" enterkeyhint="send" autocomplete="off" placeholder="' + esc(L('Si noe til de andre i puben …', 'Say something to the others in the pub …')) + '">' + btn('cs', L('Send', 'Send'), false, 'pri') + '</div>'
        : '<p class="pb-why">' + L(...CH_WHY.guest) + '</p>') +
      '<p class="pb-why">' + L('Vær grei. Del aldri telefonnummer, adresse eller brukernavn i andre apper. Trykk ⚑ for å rapportere eller blokkere. Meldingene slettes etter 30 dager.',
        'Be kind. Never share a phone number, address or handle in other apps. Tap ⚑ to report or block. Messages are deleted after 30 days.') + '</p>';
  }

  // the buttons in the pub's panels that are the social side's: true when one was handled
  function act(q, b){
    if (q === 'cs'){ chatSay(b && b.closest('.pb-chat-f') ? b.closest('.pb-chat-f').querySelector('.pb-chat-in') : null); return false; }
    if (q.startsWith('cr:')){ CH.rep = +q.slice(3); return 'chat'; }
    if (q === 'crx'){ CH.rep = null; return 'chat'; }
    if (q.startsWith('crw:')){ const [, id, w] = q.split(':'); chatReport(+id, +w); return 'chat'; }
    if (q.startsWith('cb:')){ chatBlock(q.slice(3)); return 'chat'; }
    if (q.startsWith('cub:')){ chatUnblock(q.slice(4)); return 'chat'; }
    if (q.startsWith('g:')){ const [, id, k] = q.split(':'); greet(id, +k); return true; }
    if (q.startsWith('gbSign:') && typeof GBOOK !== 'undefined'){ GBOOK.sign(String(S.boat.port || ''), +q.slice(7)); return true; }   // the guestbook (ui/10m-guestbook.js)
    if (q === 'lagjoin'){ lagJoin(String(S.boat.port || '')); return true; }
    if (q === 'lagleave'){ lagJoin(null); return true; }
    if (q === 'lagpay'){ lagPay(); return true; }
    if (q.startsWith('lp:')){ lagPost(+q.slice(3)); return true; }
    if (q.startsWith('qz:')){ quizAnswer(+q.slice(3)); return true; }
    if (q.startsWith('lq:')){ liveAnswer(+q.slice(3)); return true; }
    if (q === 'qweek'){ LV.week = true; return true; }
    if (q.startsWith('sk:')){ bragToast(q.slice(3)); return true; }
    if (q === 'roundall'){ roundAll(); return true; }
    return false;
  }
  function enter(){ greetFetch(); LG.at = 0; lagFetch(); LB.at = 0; lagBoardFetch(); bragPut(); BR.at = 0; bragFetch(); livePay(); }
  // the club's card for the Sesong app (ui/06d-season-folk.js): the week's goal and the boats, or where to join
  function lagCard(){
    if (!cloudOn()) return '';
    if (!LB.at) lagBoardFetch(() => { if (PHONE.isOpen() && PHONE.app === 'sesong') PHONE.render(); });
    const d = LG.d; if (!d) { lagFetch(() => { if (PHONE.isOpen() && PHONE.app === 'sesong') PHONE.render(); }); return '<div class="ph-card"><h4>' + L('Fiskarlaget', 'The fishing club') + '</h4><p class="ph-note">' + (LG.err ? L('Fikk ikke kontakt med laget nå.', 'Could not reach the club now.') : L('Henter laget …', 'Fetching the club …')) + '</p></div>'; }
    if (!d.port) return '<div class="ph-card"><h4>' + L('Fiskarlaget', 'The fishing club') + '</h4><p class="ph-note">' + L('Du er ikke med i et fiskarlag. Bli med i puben i havna di: laget har et felles mål hver uke, og den som er borte, trekker ingen ned.', 'You are not in a fishing club. Join in the pub in your harbour: the club has a shared goal every week, and one who is away pulls nobody down.') + '</p></div>';
    const q = portById(d.port), nm = q ? q.name : d.port, goal = lagGoal(d), sum = lagSum(d), pc = Math.min(100, Math.round(sum / goal * 100)), me = (d.members || []).find(m => m.me), act = d.active != null ? d.active : (d.members || []).filter(m => m.kg > 0).length;
    return '<div class="ph-card sn-fest"><h4>' + L('Fiskarlaget i ' + nm, 'The fishing club of ' + nm) + '</h4><div class="pb-goal"><div style="width:' + pc + '%"></div></div>' +
      '<p><b>' + fmt(sum / 1000, 1) + ' / ' + fmt(goal / 1000, 1) + ' ' + L('tonn denne uka', 'tonnes this week') + '</b> · ' + act + ' ' + L('båter har levert', 'boats have landed') + (me ? ' · ' + L('du: ', 'you: ') + fmt(me.kg || 0, 0) + ' kg' : '') + '</p>' +
      (d.hit || sum >= goal ? '<p class="ph-note">' + L('Ukas mål er nådd. Hent din del i puben.', 'This week\'s goal is reached. Collect your share in the pub.') + '</p>' : '<p class="ph-note">' + L('Målet er 1 500 kg for hver som har levert. Den som ikke har fisket, trekker det ikke opp.', 'The goal is 1,500 kg for each who has landed. One who has not fished does not raise it.') + '</p>') +
      ((d.members || []).length ? '<table class="ph-tbl"><tr><th>' + L('Båt', 'Boat') + '</th><th>kg</th></tr>' + (d.members || []).slice(0, 8).map(m => '<tr' + (m.me ? ' class="here"' : '') + '><td>' + (m.me ? L('Deg', 'You') : esc(m.user ? peerName(m.user) : L('Ukjent', 'Unknown'))) + '</td><td>' + fmt(m.kg || 0, 0) + '</td></tr>').join('') + '</table>' : '') +
      (LB.got.length ? '<p class="ph-note" style="margin-top:6px"><b>' + L('Tavla', 'The board') + '</b></p>' + lagBoardHtml(3, false) : '') + '</div>';
  }
  return {roundHtml, roundState, ROUND_ALL, ROUND_K, bragHtml, bragFetch, bragPut, bragRows, bragPorts, liveNow, liveSet, liveBoard, liveTick, liveSig, liveLeft, liveScores, LQ, _br:BR, _lv:LV,
    here, whoHtml, greetFetch, lagHtml, lagFetch, lagCard, lagBoardFetch, lagLine, lagMine, quizHtml, act, enter, GREET, QUIZ, LAG_LINES, quizSet, _lg:LG, _lb:LB, _g:G,
    chatRoom, chatFetch, chatTick, chatBubble, chatHtml, chatList, chatBlocksFetch, chatSeen(){ CH.unread = 0; }, get chatUnread(){ return CH.unread; }, _ch:CH};
})();
