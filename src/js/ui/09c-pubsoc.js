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
      const ln = GREET[g.k]; if (!ln) continue; const who = g.from ? peerName(g.from) : L('En spiller', 'A player');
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
    }
    if (G.got.length){
      h.push('<h5>' + L('Hilsener til deg', 'Greetings to you') + '</h5><ul class="pb-got">' + G.got.slice(0, 8).map(g => { const ln = GREET[g.k]; if (!ln) return ''; const m = Math.round((g.age || 0) / 60);
        return '<li><b>' + esc(g.from ? peerName(g.from) : L('En spiller', 'A player')) + '</b>: «' + esc(L(ln[0], ln[1])) + '» <small>' + (m < 1 ? L('nå', 'now') : L(m + ' min siden', m + ' min ago')) + '</small></li>'; }).join('') + '</ul>');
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
    return false;
  }
  function enter(){ greetFetch(); LG.at = 0; lagFetch(); LB.at = 0; lagBoardFetch(); }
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
  return {here, whoHtml, greetFetch, lagHtml, lagFetch, lagCard, lagBoardFetch, lagLine, lagMine, quizHtml, act, enter, GREET, QUIZ, LAG_LINES, quizSet, _lg:LG, _lb:LB, _g:G,
    chatRoom, chatFetch, chatTick, chatBubble, chatHtml, chatList, chatBlocksFetch, chatSeen(){ CH.unread = 0; }, get chatUnread(){ return CH.unread; }, _ch:CH};
})();
