// ===== the phone's Sesong and Folk apps (05.10.2026; the rules are in core/09c-seasons.js and core/09d-folk.js) =====
// Sesong: the season on now, the skrei festival's board around its weekend, what comes next (the seasons and the rules' dates), and a
// calendar of when each kind of fish is best. Folk: Edvard, the plants' managers you sell to (how far to the next step as a regular
// supplier) and Solveig in the shop.
const SEASONAPP = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en;
  const MON = [['jan', 'feb', 'mar', 'apr', 'mai', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'des'], ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']];
  // the village contest (docs/planer/oppdrag-2.md F3; ui/10h-world.js bygdeTop): which plant in your part of the coast got most landed
  // this week, your own plant's place and the three above it. No prize: the honour, and Kystposten on Sunday evening
  function bygdeCard(H){
    if (typeof bygdeTop !== 'function' || typeof landsdel !== 'function' || typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user) return '';
    const q = portById(S.boat.port) || portById(S.home || ''); if (!q) return ''; const reg = landsdel(q.p), rn = L(LANDSDEL[reg][0], LANDSDEL[reg][1]), w = weekOf(H), t = bygdeTop(w), d = t && t.data && t.data[reg];
    const head = '<div class="ph-card"><h4>' + L('Bygdekampen i ' + rn, 'The village contest in ' + rn) + '</h4>';
    if (!t || t.err || !t.data) return head + '<p class="ph-note">' + (t && t.err ? L('Tavla er ikke å få tak i nå.', 'The board cannot be reached now.') : L('Henter tavla …', 'Fetching the board …')) + '</p></div>';
    if (!d || !d.rows || !d.rows.length) return head + '<p class="ph-note">' + L('Ingen leveringer i ' + rn + ' denne uka ennå. Hvert mottak teller alt som leveres til det, og det med mest står øverst søndag kveld.', 'No landings in ' + rn + ' this week yet. Every plant counts all that is landed to it, and the one with most stands top on Sunday evening.') + '</p></div>';
    const pn = id => portById(id) ? portById(id).name : id, mine = d.mine, rows = mine && mine.rank > 4 ? d.rows.slice(0, 3).concat(d.rows.filter(r => r.port === mine.port)) : d.rows.slice(0, 4);
    return head + '<p class="ph-note">' + L('Mottakene i ' + rn + ' etter det som er levert denne uka. ', 'The plants of ' + rn + ' by what was landed this week. ') + (mine ? L('Ditt mottak, ' + pn(mine.port) + ', er nummer ' + mine.rank + ' av ' + (d.n || d.rows.length) + '.', 'Your plant, ' + pn(mine.port) + ', is number ' + mine.rank + ' of ' + (d.n || d.rows.length) + '.') : L('Lever, så teller mottaket ditt.', 'Land, and your plant counts.')) + '</p>' +
      '<table class="ph-tbl"><tr><th>#</th><th>' + L('Mottak', 'Plant') + '</th><th>kg</th><th>' + L('båter', 'boats') + '</th></tr>' + rows.map(r => '<tr' + (r.me ? ' class="here"' : '') + '><td>' + r.rank + '</td><td>' + pn(r.port) + '</td><td>' + fmt(r.kg, 0) + '</td><td>' + (r.n || 0) + '</td></tr>').join('') + '</table></div>';
  }
  function page(){
    const H = S.t / 60, e = seasonNow(H), y = yearH(H), F = festDays(y), h = ['<div class="ph-c">'], mon = gDate(H).getUTCMonth();
    if (typeof ukeSesongCard === 'function') h.push(ukeSesongCard(H));   // the week so far and the Sunday card (ui/05i-ukas.js)
    // the shared events (core/09c-seasons.js EVENTS): the board for everyone, from a week before to two weeks after
    for (const ev of EVENTS){ const D = evDays(ev, y); if (!(H > D.H0 - 24 * 7 && H < D.H1 + 24 * 14)) continue;
      const on = H >= D.H0 && H < D.H1, over = H >= D.H1, t = typeof evTop === 'function' ? evTop(ev.id, y) : null, d = t && t.data, B = evBadges()[ev.id + y];
      const name = L(ev.no, ev.en) + ' ' + y, pl = d && d.plants && d.plants[0], plName = pl && portById(pl.port) ? portById(pl.port).name : (pl ? pl.port : '');
      const evSp = typeof spOf === 'function' ? spOf('event', ev.id) : null, evSpL = evSp && evSp.data && evSp.data.prize ? '<p class="sp-ev"><span class="ic-sp-tag">' + L('Samarbeid', 'Partnership') + '</span> ' + L('Ekstra premie fra ', 'An extra prize from ') + turEsc(evSp.sponsor.name) + ': ' + turEsc(String(evSp.data.prize).slice(0, 120)) + '.</p>' : '';   // (M8, F3)
      h.push('<div class="ph-card sn-fest"><h4>' + name + '</h4>' + evSpL + '<p class="ph-note">' + (on ? L('Dag ' + evDayN(ev, H) + ' av ' + D.days + '. ', 'Day ' + evDayN(ev, H) + ' of ' + D.days + '. ') : over ? L('Over. ', 'Over. ') : L('Begynner ' + dayStr(D.H0).replace(/^\S+ /, '') + '. ', 'Begins ' + dayStr(D.H0).replace(/^\S+ /, '') + '. ')) +
        L('Alt som leveres i ' + ev.area[0] + ' teller', 'Everything landed in ' + ev.area[1] + ' counts') + ' (' + ev.sp.map(s => SPECIES[s] ? SPECIES[s][S.lang === 'en' ? 'en' : 'no'].toLowerCase() : s).join(', ') + '). ' +
        L('Tre fulle lastrom av båten din (' + fmt(evBadgeNeed(BOAT.holdCap), 0) + ' kg) gir merket «' + ev.badge[0] + ' ' + y + '». De tre beste får ' + EV_PRIZE.map(p => fmt(p, 0)).join(', ') + ' kr.', 'Three full holds of your boat (' + fmt(evBadgeNeed(BOAT.holdCap), 0) + ' kg) give the badge «' + ev.badge[1] + ' ' + y + '». The top three get ' + EV_PRIZE.map(p => fmt(p, 0)).join(', ') + ' kr.') + '</p>' +
        (d ? '<p>' + L(fmt(d.kg / 1000, 1) + ' tonn levert av ' + d.n + ' båter.', fmt(d.kg / 1000, 1) + ' tonnes landed by ' + d.n + ' boats.') + (d.mine ? ' ' + L('Du: ' + fmt(d.mine.kg, 0) + ' kg, plass ' + d.mine.rank + '.', 'You: ' + fmt(d.mine.kg, 0) + ' kg, place ' + d.mine.rank + '.') : ' ' + L('Du har ikke levert der ennå.', 'You have not landed there yet.')) + (plName ? ' ' + L(plName + ' leder med ' + fmt(pl.kg / 1000, 1) + ' tonn.', plName + ' leads with ' + fmt(pl.kg / 1000, 1) + ' tonnes.') : '') + '</p>' +
          (d.rows && d.rows.length ? '<table class="ph-tbl"><tr><th>#</th><th>' + L('Båt', 'Boat') + '</th><th>kg</th></tr>' + d.rows.slice(0, 8).map(r => '<tr' + (r.me ? ' class="here"' : '') + '><td>' + r.rank + '</td><td>' + peerBoat(r.boat) + (r.port && portById(r.port) ? ' <small>' + portById(r.port).name + '</small>' : '') + '</td><td>' + fmt(r.kg, 0) + '</td></tr>').join('') + '</table>' : '<p class="ph-note">' + L('Ingen båter har levert der ennå.', 'No boats have landed there yet.') + '</p>')
          : t && t.err ? '<p class="ph-note">' + L('Tavla er ikke å få tak i nå.', 'The board cannot be reached now.') + '</p>' : t ? '<p class="ph-note">' + L('Henter tavla …', 'Fetching the board …') + '</p>' : '<p class="ph-note">' + L('Tavla trenger nett og innlogging.', 'The board needs the net and a sign-in.') + '</p>') +
        (typeof LAG2 !== 'undefined' && LAG2.evHtml ? LAG2.evHtml(ev.id, y) : '') +   // (Fiskarlag 2 FL5: the lags' board of the event, ui/10x-lag.js)
        (B && B.badge ? '<p><b>' + L('Merket «' + ev.badge[0] + ' ' + y + '» er ditt', 'The badge «' + ev.badge[1] + ' ' + y + '» is yours') + (B.rank ? ' · ' + L('nummer ', 'number ') + B.rank : '') + '</b></p>' : '') + '</div>'); }
    // the fiskarlag's week (ui/09c-pubsoc.js PUBSOC.lagCard; docs/planer/oppdrag-2.md F1)
    if (typeof LAG2 !== 'undefined') h.push(LAG2.seasonCard());   // (Fiskarlag 2 FL1: the players' own lag, ui/10x-lag.js)
    if (typeof PUBSOC !== 'undefined' && PUBSOC.lagCard) h.push(PUBSOC.lagCard());
    h.push(bygdeCard(H));
    if (typeof lopSeasonCard === 'function') h.push(lopSeasonCard());   // the race this week (ui/05l-kapplop.js, KL2)
    if (e) h.push('<div class="ph-card sn-now"><small>' + L('Nå', 'Now') + '</small><h4>' + L(e.post[0][0], e.post[0][1]) + '</h4><p>' + L(e.post[1][0], e.post[1][1]) + '</p></div>');
    // the festival from a week before to three days after
    if (H > F.H0 - 24 * 7 && H < F.H1 + 24 * 3){
      const B = festBoard(y), on = H >= F.H0 && H < F.H1, done = H >= F.H1;
      h.push('<div class="ph-card sn-fest"><h4>' + L('Skreifestivalen', 'The skrei festival') + '</h4><p class="ph-note">' + (on ? L('I gang til søndag kl. 18. Største torsk landet av en av båtene dine teller.', 'On until Sunday 18:00. The biggest cod landed by one of your boats counts.') : done ? L('Ferdig. Premiene er delt ut.', 'Over. The prizes are given out.') : L('Lørdag ' + dayStr(F.H0).replace(/^\S+ /, '') + ' til søndag kl. 18. Premier: 15 000, 7 500 og 3 000 kr.', 'Saturday ' + dayStr(F.H0).replace(/^\S+ /, '') + ' to Sunday 18:00. Prizes: NOK 15,000, 7,500 and 3,000.')) + '</p>' +
        '<table class="ph-tbl"><tr><th>#</th><th>' + L('Båt', 'Boat') + '</th><th>kg</th></tr>' + (on || done ? B : B.filter(r => !r.me)).slice(0, 8).map((r, i) => '<tr' + (r.me ? ' class="here"' : '') + '><td>' + (i + 1) + '</td><td>' + r.name + (r.port ? ' <small>' + r.port + '</small>' : '') + '</td><td>' + (on || done || r.me ? fmt(r.kg, 1) : '–') + '</td></tr>').join('') + '</table></div>');
    }
    h.push('<div class="ph-card"><h4>' + L('Kommer', 'Coming') + '</h4>' + seasonNext(H, 8).map(x => '<div class="ph-kv"><span>' + L(x.no, x.en) + '</span><span>' + dayStr(x.H).replace(/^\S+ /, '') + '</span></div>').join('') + '</div>');
    // when each kind is best
    const G = seasonGrid();
    h.push('<div class="ph-card"><h4>' + L('Fiskekalender', 'Fish calendar') + '</h4><div class="sn-grid"><span></span>' + MON[S.lang === 'no' ? 0 : 1].map((m, i) => '<span class="sn-m' + (i === mon ? ' on' : '') + '">' + m.slice(0, 1) + '</span>').join('') +
      Object.entries(G).map(([sp, v]) => '<span class="sn-sp">' + SPECIES[sp][S.lang] + '</span>' + v.map((x, i) => '<i class="' + (i === mon ? 'on' : '') + '" style="background:rgba(30,140,110,' + (0.08 + 0.92 * x).toFixed(2) + ')" title="' + MON[S.lang === 'no' ? 0 : 1][i] + '"></i>').join('')).join('') + '</div>' +
      '<p class="ph-note">' + L('Mørkere farge: mer fisk den måneden. For torsk er skreien med.', 'Darker: more fish that month. For cod, the skrei is included.') + '</p>' +
      '<button class="ph-btn" data-pa="open" data-a="guide">' + L('Hvor skal jeg lete? Åpne Fiskeguiden', 'Where should I look? Open the Fish guide') + '</button></div>');
    h.push('</div>'); return h.join('');
  }
  return {page};
})();
// The regulars at the plants and the shop; Edvard and the app itself are gone (ui/10k-friends.js has the Folk app's place)
const FOLKAPP = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en;
  const day = t => dayStr(t / 60).replace(/^\S+ /, '');
  // the plants' and the shop's regulars (core/09d-folk.js): shown in Salgslaget since the Folk app became Venner (Jonas 09.10.2026)
  function page(){
    const F = folkState(), h = [];
    const P = Object.entries(F.plants).sort((a, b) => b[1].kg - a[1].kg);
    if (!P.length) h.push('<div class="ph-card fk"><h4>' + L('Mottakene', 'The plants') + '</h4><p class="ph-note">' + L('Lever fisk, så blir du kjent med folka på mottaket. Faste leverandører får bedre pris: 1 % ekstra etter 2 tonn, 2 % etter 10 og 3 % etter 30 tonn.', 'Land fish and you get to know the people at the plant. Regular suppliers get a better price: 1 % more after 2 tonnes, 2 % after 10 and 3 % after 30.') + '</p></div>');
    for (const [id, x] of P.slice(0, 6)){
      const pt = portById(id), lv = folkLevel(x.kg), nx = FOLK_LV[lv], pr = nx ? (x.kg - (FOLK_LV[lv - 1] || 0)) / (nx - (FOLK_LV[lv - 1] || 0)) : 1, nm = folkPlantName(id);
      h.push('<div class="ph-card fk"><div class="fk-h"><span class="fk-av p">' + nm[0] + '</span><div><h4>' + nm + '</h4><small>' + L('Mottaket i ', 'The plant in ') + (pt ? pt.name : id) + '</small></div></div>' +
        '<div class="ph-kv"><span>' + L('Levert', 'Landed') + '</span><span>' + fmt(x.kg / 1000, 1) + ' t</span></div><div class="ph-kv"><span>' + L('Ekstra på prisen', 'On top of the price') + '</span><span><b>' + lv + ' %</b></span></div>' +
        '<div class="qbar"><i style="width:' + (pr * 100).toFixed(0) + '%"></i></div><small>' + (nx ? L(fmt((nx - x.kg) / 1000, 1) + ' t til neste trinn', fmt((nx - x.kg) / 1000, 1) + ' t to the next step') : L('Du er blant de beste leverandørene her.', 'You are among the best suppliers here.')) + '</small></div>');
    }
    const n = F.shop.n;
    h.push('<div class="ph-card fk"><div class="fk-h"><span class="fk-av s">S</span><div><h4>' + FOLK_NAMES.shop + '</h4><small>' + L('Butikken på kaia', 'The shop on the quay') + '</small></div></div><div class="ph-kv"><span>' + L('Handlet', 'Purchases') + '</span><span>' + n + '</span></div>' +
      '<small>' + (n >= 15 ? L('10 % på isen og gratis kaffe.', '10 % off the ice and free coffee.') : n >= 5 ? L('Gratis kaffe. 10 % på isen fra 15 handler.', 'Free coffee. 10 % off the ice from 15 purchases.') : L('Kaffen er gratis fra 5 handler, og isen 10 % billigere fra 15.', 'Coffee is free from 5 purchases, and ice 10 % cheaper from 15.')) + '</small></div>');
    return h.join('');
  }
  return {page};
})();
// Christmas (steg 277; core/05c-air.js JULA_VHF): the coast radio's two messages on Christmas Eve, said once by a page that is open then
{ let last = NaN; setInterval(() => { try { if (!SIMREADY) return; const now = julaMs(); if (!tutOn()) for (const q of julaVhf(last, now)) radio(q[2], q[3]); last = now; JULUI.tick(now); } catch (e){ console.warn('jul', e); } }, 1000); }
// The parcels and the nisse (steg 296; core/05c-air.js JULP): once a second the boat's way since the last one is held against the parcels near her, and
// the one she has come to is taken aboard, and so is it for all the game plays (minutt, 08-actions.js tick and simMin), the time away too; the radio says once a trip that there are parcels in the sea, and once a day where the nisse has been
// seen when she is by a harbour. The parcels on the chart (svg, tap: 03-map.js), and the tap on the nisse in the 3D view (found: view3d/22-docks-air.js)
const JULUI = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, TALL = [['første', 'first'], ['andre', 'second'], ['tredje', 'third'], ['fjerde', 'fourth'], ['femte', 'fifth'], ['sjette', 'sixth'], ['sjuende', 'seventh'], ['åttende', 'eighth'], ['niende', 'ninth'], ['tiende', 'tenth'], ['ellevte', 'eleventh'], ['tolvte', 'twelfth'], ['trettende', 'thirteenth']];
  const PAPIR = [['#c8232c', '#f2c14e'], ['#1f7a4a', '#f4f1e6'], ['#f0b429', '#b3202a']];
  let at = null, sagt = -1e9;
  // (a page that does not have the game takes nothing and says nothing)
  const held = () => tutOn() || typeof TAB !== 'undefined' && (TAB.held || TAB.lost || TAB.wait), here = () => S.boat.status === 'port' ? quayPos(S.boat) : livePose().p;
  const navn = id => { const p = portById(id); return p ? p.place || p.name : ''; };
  const si = (now, no, en) => { sagt = now; radio(no, en); save(); };
  // those on the way W, one after the other (at most JULP.max: ta says no then)
  function samle(ms, W){ const L = BOAT.len || (VESSELS[S.boat.type] || {}).len || 10; for (let n = 0; n < JULP.max; n++){ const q = julaPaa(ms, W, L); if (!q || !ta(q, ms)) return; } }
  // a stretch of the game played, a minute of the time away or a tick's: from (fra, before it) to where she is now; left: the minutes still to be played till
  // now, so what lay in the sea is asked of the time it was then. The second's own look (tick, for a hop) begins again from here
  const fra = () => !JULA.off && S && S.boat && S.boat.pos && S.boat.status !== 'port' ? julaFra(S.boat.pos) : null;
  function minutt(a, left){ if (left > 1) at = null; if (!a || held()) return; const ms = julaMs() - Math.max(0, left) * 60000 / GAME_RATE; if (julaTur(ms) < 0 || !S.boat.pos) return; samle(ms, julaVei(a, S.boat.pos)); }
  function tick(now){
    if (!S || !S.boat || !julaOn(now) || held()){ at = null; return; }
    const p = here(); sett(now); samle(now, julaVei(at, p)); at = julaFra(p);   // (sett: with the 3D view up too)
    if (now - sagt < 25000) return;
    const i = julaTur(now); if (i >= 0 && now >= JULA.trips[i].ms + (JULA.lead + JULP.spread) * 1000 && (S.jul || {}).r !== i && (S.jul || {}).i !== i){ julaSt().r = i;
      return si(now, 'Nissen har mistet pakker i sjøen langs hele kysten. Trykk på en i kartet, så går ruta dit, og du tar den om bord når du er framme.', 'Santa has dropped parcels in the sea along the whole coast. Tap one on the chart to set your route there, and you take it aboard when you arrive.'); }
    const day = julaDag(now); if ((S.jul || {}).h === day || (S.jul || {}).d === day) return; const U = julaHavn(p), N = U && julaNisse(U.id, {x:U.o[0] / 1000, y:U.o[1] / 1000}, now); if (!N) return;
    const G = JULA.nis && JULA.nis.id === N.id && JULA.nis.day === day ? JULA.nis : null; if (!G && now - (tick.t0 && tick.id === N.id ? tick.t0 : (tick.id = N.id, tick.t0 = now)) < 20000) return;   // (the 3D view says which kind of place it became; without it, only the harbour)
    const hvor = G && G.k === 'fyr' ? ['øverst på ' + fyr(G.f), 'at the top of ' + fyr(G.f)] : G && G.k === 'tak' ? ['på et tak', 'on a roof'] : G ? ['på en brygge', 'on a quay'] : null, nm = navn(N.id); julaSt().h = day;
    si(now, 'Nissen er sett ved ' + nm + ' i dag' + (hvor ? ', ' + hvor[0] : '') + '. Finner du ham i 3D, så trykk på ham.', 'The nisse has been seen by ' + nm + ' today' + (hvor ? ', ' + hvor[1] : '') + '. If you find him in 3D, tap him.');
  }
  const fyr = f => /fyr/i.test(f[3]) ? f[3] : f[3] + ' fyr';
  const lyd = () => { try { SND.jingle(); } catch (e){} };
  function ta(q, ms){
    const g = julaTa(q, ms), stille = awayQuiet(); if (!g) return false; const n = julaHar(q.i).length; if (!stille){ JULA.opp = {q, t0:performance.now()}; lyd(); }   // (the time away: only the log's line, as all else)
    const no = 'Pakke fra nissen: ' + g.t[0] + '. ' + (n < JULP.max ? 'Det er ' + n + ' av ' + JULP.max + '.' : 'Det var den siste av tre. Resten får ligge til de andre.'), en = 'A parcel from Santa: ' + g.t[1] + '. ' + (n < JULP.max ? 'That is ' + n + ' of ' + JULP.max + '.' : 'That was the last of three. The rest are for the others.');
    log(no, en); toast('🎁 ' + L(no, en), 7000); if (typeof cloudEv === 'function') cloudEv('action', {app:'jul:pakke', i:q.i, n, k:g.k}); if (!stille) ferdig(); return true;
  }
  // a tap on him: the first of the day gives the day's gift, and one more says where the next will be. True when it was for him
  function found(N){
    if (held() || !N) return false; if (N.found){ toast(L('Du har funnet nissen i dag. I morgen gjemmer han seg et nytt sted.', 'You have found the nisse today. Tomorrow he hides in a new place.')); return true; }
    const g = julaFant(N); if (!g) return false; const n = S.jul.n, T = TALL[n - 1]; lyd();
    const no = 'Du fant nissen! Han gir deg ' + g.t[0] + '.' + (n > 1 && T ? ' Det er ' + T[0] + ' gangen i jula.' : '') + ' I morgen gjemmer han seg et nytt sted.', en = 'You found the nisse! He gives you ' + g.t[1] + '.' + (n > 1 && T ? ' It is the ' + T[1] + ' time this Christmas.' : '') + ' Tomorrow he hides in a new place.';
    log(no, en); toast('🎅 ' + L(no, en), 8000); if (typeof cloudEv === 'function') cloudEv('action', {app:'jul:nisse', n, k:N.k, g:g.k}); ferdig(); return true;
  }
  // (the events are 'action' ones, which the admin dashboard counts by their app: «Appene og knappene som brukes», jul:pakke and jul:nisse)
  const ferdig = () => { save(); if (typeof refreshAll === 'function') refreshAll(); };
  // the chart: a parcel's mark by each that has been within JULP.see km of the boat since the trip, once they are down, and it stays there till it is
  // taken or the next trip's are out (discord:31: only those near her now were drawn, so one she sailed to by a way round the land, and the other
  // two while she took the first, were gone from the chart before she came). kjent = {s: the game, i: the trip, m: the parcels by id, a: where she was (julaFra)}:
  // begun anew for another vessel or a boat moved by hand (julaVei), and at sea, where the page may have been loaded on the way, filled from her track and her route
  let kjent = null;
  function sett(now){
    const i = julaTur(now), p = here(), got = julaHar(i), se = (w, R) => { for (const q of julaPakker(now, w, R)) kjent.m.set(q.id, q); }; if (i < 0 || !farL('land', p)) return [];
    if (!kjent || kjent.s !== S || kjent.i !== i || julaVei(kjent.a, p).length < 2){ kjent = {s:S, i, m:new Map()};
      if (S.boat.status !== 'port'){ for (const w of S.trail || []) se(w, JULP.see); for (const w of (S.plan ? S.plan.wps : []).concat(S.draft || [])) se(w, 0.1); } }
    kjent.a = julaFra(p); se(p, JULP.see); return got.length >= JULP.max ? [] : [...kjent.m.values()].filter(q => now >= q.land && !got.includes(q.id));
  }
  const pa = () => !S || !S.boat || held() ? [] : sett(julaMs());
  function svg(u){ return pa().map(q => { const s = 7 * u, [a, b] = PAPIR[q.k], x = q.p.x - s, y = q.p.y - s; return '<g class="julpk"><rect x="' + x + '" y="' + y + '" width="' + 2 * s + '" height="' + 2 * s + '" rx="' + 1.5 * u + '" fill="' + a + '" stroke="#fff" stroke-width="' + 1.6 * u + '"/><path d="M' + q.p.x + ',' + y + 'v' + 2 * s + 'M' + x + ',' + q.p.y + 'h' + 2 * s + '" stroke="' + b + '" stroke-width="' + 2.6 * u + '" fill="none"/><path d="M' + q.p.x + ',' + y + 'l' + -4 * u + ',' + -4 * u + 'M' + q.p.x + ',' + y + 'l' + 4 * u + ',' + -4 * u + '" stroke="' + b + '" stroke-width="' + 2 * u + '" stroke-linecap="round" fill="none"/></g>'; }).join(''); }
  // the parcel a tap on the chart is on: the route's point is then set right at it
  const tap = (mp, r) => { let b = null, bd = r; for (const q of pa()){ const d = dist(q.p, mp); if (d < bd){ bd = d; b = q.p; } } return b; };
  return {tick, fra, minutt, svg, tap, found};
})();
