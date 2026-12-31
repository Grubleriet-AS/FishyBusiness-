// ---------- Turoppdrag in the Oppdrag app (core/09g-turer.js): the board made from where the boat is, and the missions taken ----------
// Each card says what it is, how far, about how long it takes to sail in real time, what it pays and by when. «Kjør dit» finds the way
// as Autonav does and sets off (from the quay too); the chart rings the places the missions go to.
const turEsc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
const TUR_CLS = {kort:['Kort', 'Short'], mid:['Middels', 'Medium'], lang:['Lang', 'Long'], sesong:['Sesong', 'Season']};
const TUR_KIND = {best:['Bestilling', 'Order'], frakt:['Frakt', 'Freight'], garn:['Hjelp på sjøen', 'Help at sea'], slep:['Hjelp på sjøen', 'Help at sea'], sesong:['Sesongflytting', 'Following the season'], prove:['Havinstituttet', 'Marine research'], foto:['Kystposten', 'Kystposten'], lete:['Leteoppdrag', 'Search']};
function turCard(m, act, det){
  const L0 = (no, en) => S.lang === 'en' ? en : no, w = turWhat(m), kv0 = (k, v) => '<div class="kv"><span>' + k + '</span><b>' + v + '</b></div>';
  let extra = '';
  if (m.k === 'best' && act){ const o = ordState().active.find(x => x.tur === m.id); if (o) extra = kv0(L0('Levert', 'Delivered'), fmt(o.kg - o.left, 0) + ' / ' + fmt(o.kg, 0) + L0(' kg rund vekt', ' kg round weight')); }
  if (m.k === 'best' && act && m.extra) extra += kv0(L0('Ekstra', 'Extra'), '+' + fmt(m.extra.kg, 0) + ' kg · ' + Math.round(m.extra.prem * 100) + ' % ' + L0('over prisen', 'over the price'));
  if (act && m.wx) extra += kv0(L0('Varselet', 'The forecast'), fmt(m.wx.hs, 1) + ' m ' + L0('kl. ', 'at ') + hm(m.wx.at) + ' · ' + L0('havnetid i kuling teller ikke', 'harbour time in a gale does not count'));
  if (act && m.tip) extra += kv0(L0('Tips på VHF', 'Tip on the VHF'), coordStr(m.tip.p));
  if (m.k === 'best') extra += (act ? '' : kv0(L0('Kiloene', 'The kilos'), L0('rund vekt, som kvoten', 'round weight, as the quota'))) + kv0(L0('Kvalitet', 'Quality'), QN[m.q][S.lang === 'en' ? 'en' : 'no']) + (turRepN(m.to) >= 3 ? kv0(L0('Kjenner deg', 'Knows you'), L0('ja, fra bestillinger før', 'yes, from orders before')) : '');
  if (m.k === 'sesong'){ const st = turStages(m), i = Math.min(st.n - 1, m.stage || 0);
    extra = kv0(L0('Levert der', 'Landed there'), fmt(m.got || 0, 0) + ' / ' + fmt(m.kg, 0) + L0(' kg rund vekt', ' kg round weight')) + kv0(act ? L0('Etappe', 'Stage') : L0('Etapper', 'Stages'), act ? Math.min(st.n, (m.stage || 0) + 1) + L0(' av ', ' of ') + st.n + ' · ' + L0('til ', 'to ') + fmt(st.at[i], 0) + ' kg · ' + kr(st.part[i]) : st.n + L0(' · ca. ', ' · about ') + fmt(st.at[0], 0) + L0(' kg og ', ' kg and ') + kr(st.part[0]) + L0(' hver', ' each')) +
      (act && (m.paid || 0) > 0 ? kv0(L0('Betalt så langt', 'Paid so far'), kr(m.paid)) : '') + kv0(L0('Mottak innen', 'Plants within'), TUR.sesongR + ' km'); }
  // (the freight has its room from the tap, but is aboard only when the crew's job is done: the card said «om bord» while she still loaded;
  // and a departure waiting for it is said with its time, issue #777)
  const atQuay = act && m.k === 'frakt' && m.stage === 'go' && m.vid === S.cur && S.boat.status === 'port', lding = atQuay && jobsLive().some(j => j.kind === 'last' && !j.out), dep = atQuay && S.plan && S.plan.depAt;
  if (m.k === 'frakt') extra = kv0(L0('Hentes i', 'Picked up at'), portById(m.from).name + (act ? ' · ' + (m.stage !== 'go' ? L0('venter på kaia', 'waits on the quay') : lding ? L0('lasting pågår', 'loading') : L0('om bord', 'aboard')) : '')) + (m.first ? kv0(L0('Om fristen går ut', 'If the deadline passes'), L0('ingenting skjer', 'nothing happens')) : '');
  if (m.k === 'slep'){ let cd = null; try { cd = coastDistFar(m.p); } catch (e){}
    extra = kv0(L0('Båten', 'The boat'), '«' + turEsc(m.boat) + '», ' + fmt(m.L, 1) + ' m · ' + kr(m.value)) + kv0(L0(m.stage === 'tow' ? 'På slep til' : 'Driver ved', m.stage === 'tow' ? 'In tow to' : 'Drifting at'), m.stage === 'tow' ? turEsc(portById(m.to).name) : coordStr(m.p)) +
      (m.stage !== 'tow' && cd != null ? kv0(L0('Til land', 'To land'), fmt(cd, 1) + ' km') : ''); }
  if (m.k === 'prove' && m.kind === 'stasjon') extra = kv0(L0('Stasjon', 'Station'), coordStr(m.p)) + kv0(L0('Fisket der', 'Fished there'), turMinR((m.min || 0) / 60) + ' / ' + turMinR(m.need / 60) + ' min') + (m.stage === 'measure' ? kv0(L0('Målt', 'Measured'), ((m.meas || []).length) + ' / 10') : '');
  if (m.k === 'prove' && m.kind === 'ekko') extra = kv0(L0('Linja', 'The line'), L0('punkt ', 'point ') + Math.min(3, (m.at || 0) + 1) + L0(' av 3', ' of 3') + ' · ' + coordStr(m.pts[Math.min(2, m.at || 0)])) + kv0(L0('Fart', 'Speed'), L0('høyst ', 'at most ') + TUR.ekkoMax + L0(' knop', ' knots'));
  if (m.k === 'foto'){ const t = act && m.lys ? turLysNext(m, S.t / 60) : null;
    extra = kv0(L0('Fyret', 'The lighthouse'), turEsc(turFyrName(m)) + ' · ' + coordStr(m.fyr)) + kv0(L0('Lys', 'Light'), m.lys ? L0(TUR_LYS[m.lys].no, TUR_LYS[m.lys].en) + (t != null && t > S.t / 60 + 0.1 ? ' · ' + L0('ca. kl. ', 'about ') + hm(t) : '') : L0('når som helst', 'any time')); }
  if (m.k === 'lete'){ const SIDE = {N:['nord', 'north'], E:['øst', 'east'], S:['sør', 'south'], W:['vest', 'west']}, qtxt = q => q.k === 'side' ? L0('Hvor i området står den tettest?', 'Where in the area does it stand thickest?') : q.k === 'dyp' ? L0('Grunnere eller dypere enn ' + q.m + ' m?', 'Shallower or deeper than ' + q.m + ' m?') : L0('Ut mot åpent hav, eller inne i ly?', 'Out toward the open sea, or in the lee?');
    const otxt = (q, o) => q.k === 'side' ? L0(SIDE[o][0], SIDE[o][1]) : o === 'grunt' ? L0('grunnere', 'shallower') : o === 'dyp' ? L0('dypere', 'deeper') : o === 'ut' ? L0('ut mot havet', 'out at sea') : L0('i ly', 'in the lee');
    extra = kv0(L0('Området', 'The area'), coordStr(m.p) + ' · ' + m.r + ' nm') + kv0(L0('Spør', 'Asks'), turEsc(turLeteWho(m))) + (act ? kv0(L0('Plasser fisket', 'Places fished'), (m.seen || []).length + ' / ' + TUR_LETE.spots + (m.stage === 'fish' && m.spot ? ' · ' + turMinR(m.min / 60) + '/' + turMinR(TUR_LETE.need / 60) + ' min' : '')) : kv0(L0('Spørsmål', 'Questions'), m.qs.length)) +
      (act && m.stage === 'answer' ? m.qs.map((q, i) => '<div class="kv tur-q"><span>' + qtxt(q) + '</span><b>' + (m.ans && m.ans[i] ? otxt(q, m.ans[i]) : q.opts.map(o => '<button class="ph-btn sm" data-pa="turans" data-id="' + m.id + '" data-q="' + i + '" data-o="' + o + '">' + otxt(q, o) + '</button>').join(' ')) + '</b></div>').join('') : ''); }
  if (m.k === 'garn') extra = kv0(L0('Sist sett', 'Last seen'), coordStr(m.p)) + kv0(L0('Om bord', 'Aboard'), m.kind === 'garn' ? L0('to til å trekke garn', 'two to haul nets') : L0('én kan trekke lina', 'one can haul the line'));
  const desc = {best:m.ask ? [turEsc(folkPlantName(m.to)) + ' kjenner båten din og har lagt denne til deg: ' + Math.round((m.prem || 0.1) * 100) + ' % over markedsprisen, ' + kr(m.pay) + ' for turen, og god tid.', turEsc(folkPlantName(m.to)) + ' knows your boat and has laid this for you: ' + Math.round((m.prem || 0.1) * 100) + ' % over the market price, ' + kr(m.pay) + ' for the trip, and good time.'] : ['Mottaket betaler ' + kr(m.pay) + ' i bonus for turen, i tillegg til fisken.', 'The plant pays a bonus of ' + kr(m.pay) + ' for the trip, on top of the fish.'],
    frakt:m.first ? ['Ditt første oppdrag, lagt klart for deg: litt post til nabohavna, på veien din. Hent den på kaia, lever den på kaia der, og pengene er dine. Ingen hast, og går uka ut, skjer ingenting.', 'Your first mission, laid ready for you: a little mail for the next harbour, on your way. Pick it up at the quay, land it at the quay there, and the money is yours. No hurry, and if the week runs out, nothing happens.'] : ['Lasta tar plass i lasterommet til den er levert.', 'The freight takes room in the hold until it is delivered.'],
    garn:['Fisken i redskapet er din. Eieren betaler finnerlønn når det er trukket.', 'The fish in the gear is yours. The owner pays a finder\'s fee when it is hauled.'],
    sesong:['Fisken står der nå. Lever ved mottakene der innen fristen. Betales i tre etapper etter hvert som fisken leveres; går uka ut, beholder du det som er tjent.', 'The fish is there now. Land at the plants there before the deadline. Paid in three stages as the fish is landed; if the week runs out, you keep what is earned.'],
    prove:m.kind === 'ekko' ? ['Havinstituttet vil ha en ekkoloddlinje herfra. Kjør gjennom de tre punktene i rekkefølge, høyst 8 knop. Instituttet betaler for tida.', 'The Ocean Institute wants an echo line from here. Run through the three points in order, at 8 knots at most. The institute pays for the time.']
      : ['Havinstituttet vil ha prøver herfra, slik Referanseflåten tar dem langs hele kysten. Begynn å fiske innen ' + fmt(TUR.stasjonR, 0) + ' km fra stasjonen, fisk en stund og mål ti fisk på målebrettet. Instituttet betaler for tida og litt til for nøyaktige mål, og fangsten er din.', 'The Ocean Institute wants samples from here, as the coastal reference fleet takes them along the whole coast. Start fishing within ' + fmt(TUR.stasjonR, 0) + ' km of the station, fish a while and measure ten fish on the board. The institute pays for the time and a little more for careful measuring, and the catch is yours.'],
    lete:m.k !== 'lete' ? null : [(m.chain ? 'Hun' : turEsc(turLeteWho(m))) + ' vil vite hvor ' + SPECIES[m.sp].no.toLowerCase() + 'en står nå. Fisk på tre plasser du velger selv i området, en time hver og minst ' + fmt(TUR_LETE.apart, 1) + ' km fra hverandre, se på ekkoloddet og kartet, og svar på spørsmålene. Fangsten er din, tida betales, og inntil 20 % mer når svarene stemmer med det havet viser. Det du finner ut, blir stående i Fiskeguiden.', (m.chain ? 'She' : turEsc(turLeteWho(m))) + ' wants to know where the ' + SPECIES[m.sp].en.toLowerCase() + ' stands now. Fish at three places of your own choosing in the area, an hour each and at least ' + fmt(TUR_LETE.apart, 1) + ' km apart, watch the sounder and the chart, and answer the questions. The catch is yours, the time is paid, and up to 20 % more when the answers match what the sea shows. What you find out stays in the fish guide.'],
    foto:['Kystposten vil ha et bilde av fyret til avisa. Gå innen 3 km, snu kameraet mot fyret og trykk på utløseren.', 'Kystposten wants a picture of the lighthouse for the paper. Go within 3 km, turn the camera to the lighthouse and press the shutter.'],
    slep:['Motorstopp, og hun driver mot land. Legg deg stille ved siden av henne, så går slepet over (høyst 5,5 knop). Ingen avtale på forhånd: berger du henne, har du krav på bergelønn etter sjøloven, etter båtens verdi, faren og tiden. Driver hun på land først, blir det ingen.', 'Engine trouble, and she is drifting toward land. Lie still beside her and the tow line goes over (5.5 knots at most). No agreement beforehand: if you save her, you are owed a salvage reward under the Maritime Code, by the boat\'s value, the danger and the time. If she drifts ashore first, there is none.']}[m.k];
  const mail = m.k === 'frakt' && m.jul ? L0('Kystens julepost', 'Coastal Christmas mail') : '';
  const quay = mail && portById(m.to);
  return '<div class="ph-card tur ' + m.cls + (mail ? ' tur-jul' : '') + '"><div class="tur-h"><span class="tur-c">' + (m.first ? L0('Første oppdrag', 'First mission') : m.chain ? L0('Ledd ' + m.chain.n + ' av ' + TUR_CHAIN.n, 'Link ' + m.chain.n + ' of ' + TUR_CHAIN.n) : m.ask ? L0('Til deg', 'For you') : L0(TUR_CLS[m.cls][0], TUR_CLS[m.cls][1])) + '</span><small>' + (m.k === 'best' ? L0('Bestilling fra ', 'Order from ') + turEsc(typeof folkPlantName === 'function' ? folkPlantName(m.to) : 'mottaket') : mail || L0(TUR_KIND[m.k][0], TUR_KIND[m.k][1])) + '</small></div>' +
    '<h4>' + turEsc(L0(w[0], w[1])) + '</h4><p class="ph-note">' + (m.chain ? L0('For ' + turEsc(folkPlantName(m.chain.to)) + ' på mottaket i ' + turEsc(portById(m.chain.to) ? portById(m.chain.to).name : '') + ', ledd ' + m.chain.n + ' av ' + TUR_CHAIN.n + '. ', 'For ' + turEsc(folkPlantName(m.chain.to)) + ' at the plant in ' + turEsc(portById(m.chain.to) ? portById(m.chain.to).name : '') + ', link ' + m.chain.n + ' of ' + TUR_CHAIN.n + '. ') : '') +
      (quay ? L0('Folk på kaia i ', 'People at the quay in ') + turEsc(quay.name) + L0(' venter på sendingen. ', ' are waiting for the delivery. ') : '') +
      L0(desc[0], desc[1]) + '</p>' +
    kv0(L0('Avstand', 'Distance'), fmt(m.nm, 0) + ' nm') + kv0(L0('Seiling', 'Sailing'), L0('ca. ', 'about ') + turDur(m.h)) +
    (det != null ? kv0(L0('Omvei', 'Detour'), det <= 5 ? L0('på veien din', 'on your way') : '+' + turDur(det * GAME_RATE / 60)) : '') + extra +
    kv0(m.k === 'slep' ? L0('Bergelønn', 'Salvage') : L0('Belønning', 'Reward'), m.k === 'slep' && m.stage !== 'tow' ? kr(m.payLo) + ' – ' + kr(m.payHi) : kr(m.k === 'slep' ? turSalvage(m, m.danger || 0) : m.pay) + ((m.k === 'prove' || m.k === 'lete') && m.bonusMax ? L0(' + inntil ', ' + up to ') + kr(m.bonusMax) : '')) + (act ? kv0(L0('Frist', 'Deadline'), dayStr(m.due / 60) + ' ' + hm(m.due / 60) + ' · ' + inReal(m.due - S.t)) : kv0(L0('Tid til rådighet', 'Time allowed'), L0('ca. ', 'about ') + turDur(m.hTot))) +
    (dep ? '<p class="ph-note" role="status">' + L0('Avgang kl. ' + hm(dep / 60) + ', når lasta er på plass.', 'Departs at ' + hm(dep / 60) + ', when the freight is in place.') + '</p>' : '') +
    '<div class="tur-b">' + (act ? (m.k === 'prove' && m.stage === 'measure' ? '<button class="ph-btn p" data-pa="turmeas" data-id="' + m.id + '">' + L0('Mål fisken', 'Measure the fish') + '</button>' : '') +
      (m.k === 'foto' && !turG3() && dist(S.boat.pos, m.fyr) <= TUR.fotoR ? '<button class="ph-btn p" data-pa="turfoto" data-id="' + m.id + '">' + L0('Ta bilde', 'Take the picture') + '</button>' : '') +
      (m.k === 'prove' && m.stage === 'measure' ? '' : '<button class="ph-btn' + (m.k === 'foto' && dist(S.boat.pos, m.fyr) <= TUR.fotoR ? '' : ' p') + '" data-pa="turgo" data-id="' + m.id + '">' + L0('Kjør dit', 'Go there') + '</button>') + '<button class="ph-btn alt" data-pa="turdrop" data-id="' + m.id + '">' + L0('Gi fra deg', 'Give up') + '</button>'
      : '<button class="ph-btn p" data-pa="turtake" data-id="' + m.id + '">' + L0('Ta oppdraget', 'Take the mission') + '</button>') + '</div></div>';
}
// the asks for a tow from other players near (ui/10o-ptow.js, within 30 nm), on the board too (30.10.2026, gap-analysen 3.5: the missions were
// all solo): the same ask as the chart's mark, with «Hjelp»; the tow one has taken stands first with the way there and «Gi fra deg»
function turAskCards(){
  if (typeof PTOW === 'undefined' || !PTOW._P) return '';
  const L0 = (no, en) => S.lang === 'en' ? en : no, kv0 = (k, v) => '<div class="kv"><span>' + k + '</span><b>' + v + '</b></div>', H = S.ptowH, h = [];
  const who = o => turEsc((o.user ? peerName(o.user) : L0('en spiller', 'a player')) + (o.boat ? ' «' + peerName(o.boat) + '»' : ''));
  if (H && H.st === 'come') h.push('<div class="ph-card tur ptow"><div class="tur-h"><span class="tur-c">' + L0('Ditt slep', 'Your tow') + '</span><small>' + L0('Hjelp på sjøen', 'Help at sea') + '</small></div><h4>' + who(H) + '</h4>' +
    '<p class="ph-note">' + L0('Gå dit, ligg stille nær båten og trykk «Ta slep». Kommer du ikke innen 20 minutter, tilkalles redningsskøyta.', 'Go there, lie still near the boat and tap «Take the tow». If you have not come within 20 minutes, the rescue boat is called.') + '</p>' +
    kv0(L0('Avstand', 'Distance'), fmt(dist(S.boat.pos, {x:H.x, y:H.y}) / NM, 1) + ' nm') + kv0(L0('Belønning', 'Reward'), L0('opptil ', 'up to ') + kr(PTOW_PAY) + ' (' + kr(PTOW_NM) + L0(' per nautisk mil)', ' a nautical mile)')) +
    '<div class="tur-b"><button class="ph-btn p" data-pa="ptgo">' + L0('Rute dit', 'Route there') + '</button><button class="ph-btn" data-pa="ptdrop">' + L0('Gi fra deg', 'Give up') + '</button></div></div>');
  for (const o of PTOW._P.open || []){ if (H && H.id === o.id) continue;
    h.push('<div class="ph-card tur ptow"><div class="tur-h"><span class="tur-c">' + L0('Nødanrop', 'Mayday') + '</span><small>' + L0('Hjelp på sjøen', 'Help at sea') + '</small></div><h4>' + L0('Trenger slep: ', 'Needs a tow: ') + who(o) + '</h4>' +
      '<p class="ph-note">' + L0('En annen spiller ligger med motorstopp og spør om slep. Ta det, gå dit og ligg stille ved båten, så går tauet over. Belønningen betales når hun ligger ved kai. Tar ingen det innen 20 minutter, kommer redningsskøyta.', 'Another player lies with engine trouble and asks for a tow. Take it, go there and lie still by the boat, and the line goes over. The reward is paid when she lies at a quay. If nobody takes it within 20 minutes, the rescue boat comes.') + '</p>' +
      kv0(L0('Avstand', 'Distance'), fmt(dist(S.boat.pos, o) / NM, 1) + ' nm') + kv0(L0('Belønning', 'Reward'), L0('opptil ', 'up to ') + kr(PTOW_PAY) + ' (' + kr(PTOW_NM) + L0(' per nautisk mil)', ' a nautical mile)')) +
      '<div class="tur-b"><button class="ph-btn p" data-pa="pttake" data-id="' + o.id + '"' + (H ? ' disabled' : '') + '>' + L0('Hjelp', 'Help') + '</button></div></div>'); }
  return h.length ? '<h4 class="tur-sec">' + L0('Nødanrop', 'Mayday') + '</h4>' + h.join('') : '';
}
function turPage(){
  const T = turEnsure(), L0 = (no, en) => S.lang === 'en' ? en : no, h = [];
  h.push(turAskCards());
  if (T.act.length){ h.push('<h4 class="tur-sec">' + L0('Dine oppdrag', 'Your missions') + '</h4>'); for (const m of T.act) h.push(turCard(m, true)); }
  h.push('<h4 class="tur-sec">' + L0('Tavla', 'The board') + '</h4><p class="ph-note tur-n">' + L0('Laget fra der båten er nå. Nye oppdrag kommer etter hvert, høyst fire på tavla, og du kan ha to om gangen. Det som ligger på veien din, står først.', 'Made from where the boat is now. New missions come as time goes, at most four on the board, and you can have two at a time. What lies on your way comes first.') + '</p>');
  // the next one: when the next place on the board comes (core turEnsure)
  const next = T.board.length >= TUR.boardMax ? null : turDur((1 - ((T.slots || 0) % 1)) * TUR.refillH * (turSlow() ? TUR.slowF : 1));
  if (!T.board.length) h.push('<div class="ph-card"><p class="ph-note">' + L0('Ingen oppdrag på tavla akkurat nå.', 'No missions on the board just now.') + (next ? L0(' Det neste kommer om ca. ', ' The next comes in about ') + next + '.' : '') + '</p></div>');
  const way = turWay(), o = turHere(), B = T.board.map(m => ({m, d:turDetour(m, way, o)})).sort((a, c) => (a.d == null ? 1e9 : a.d) - (c.d == null ? 1e9 : c.d));
  const post = turJulepost(T.board);
  for (const {m, d} of B) h.push(turCard(post && m.id === post.id ? post : m, false, d));
  // the board seen (the measurement, 30.10.2026): once for each set of missions shown, so a board looked at and left alone can be counted
  const sig = T.board.map(m => m.id).join(',') + (post ? ':jul' + post.id : '');
  if (sig && T.shown !== sig){ T.shown = sig; if (typeof cloudEv === 'function') cloudEv('tur_show', Object.assign({n:T.board.length, k:T.board.map(m => m.k), cls:T.board.map(m => m.cls), act:T.act.length}, post ? {jul:1, jul_id:post.id} : {}, T.board.some(m => m.first) ? {first:1} : {})); }
  if (T.board.length && next) h.push('<p class="ph-note tur-n">' + L0('Neste oppdrag kommer om ca. ', 'The next mission comes in about ') + next + '.</p>');
  const old = T.done.slice(0, 6);
  if (old.length) h.push('<h4 class="tur-sec">' + L0('Tidligere', 'Earlier') + '</h4><div class="ph-card">' + old.map(d => '<div class="kv"><span>' + turEsc(L0(d.what[0], d.what[1])) + '</span><b>' + (d.ok ? kr(d.pay) : d.part ? kr(d.pay) + ' <span class="r2">' + L0('delvis', 'in part') + '</span>' : '<span class="r2">' + L0('ikke fullført', 'not done') + '</span>') + '</b></div>').join('') + '</div>');
  return h.join('');
}
// «Kjør dit»: the way there as Autonav finds it (to the pick-up first for freight), and off she goes, from the quay too. id: a
// mission's number or a race task's text id ('lnk-1:2f', KL2), so they are compared as text
async function turGo(id){
  const m = turActs().find(x => String(x.id) === String(id)); if (!m) return;
  const sea = m.k === 'garn' || m.k === 'prove' || m.k === 'foto' || m.k === 'lete' || (m.k === 'slep' && m.stage !== 'tow'), ekko = m.k === 'prove' && m.kind === 'ekko';
  const toPort = m.k === 'frakt' && m.stage === 'pick' ? m.from : sea ? null : m.to; if (toPort && !portById(toPort)) return;   // (a harbour no longer there: nothing, as before)
  const end = toPort ? portById(toPort).p : ekko ? m.pts[m.at || 0] : m.k === 'prove' || m.k === 'foto' || m.k === 'lete' ? m.p : {x:m.p.x + (m.k === 'slep' ? 0.06 : 0.12), y:m.p.y};
  // at a station she starts fishing as she comes (the time it still needs); an echo line goes on through its other points
  const fish = m.k === 'prove' && m.kind === 'stasjon' ? Math.round(((m.need - (m.min || 0)) / 60 + 0.1) * 10) / 10 : 0;
  await turSail(end, toPort, {fish, more:ekko ? m.pts.slice((m.at || 0) + 1) : null, atSea:turDepart, tur:m.k === 'frakt' ? m.id : null});
}
// the way to end (a point, or the harbour toPort's) as Autonav finds it, and off she goes, from the quay too: «Kjør dit» for a mission
// and the race's way to the next checkpoint (05l-kapplop.js lopGo). o.fish: game hours fished at the end; o.more: points after it; o.atSea:
// called when she sets off from the sea. True when she went, or goes by herself when the freight is in place
// (while the freight goes aboard or ashore the departure is stored, as a planned one (05-vessels.js vesselStep casts off when the queue
// is done, and holds her for the weather as before): the tap was refused with a toast and stored nothing, issue #777)
async function turSail(end, toPort, o = {}){
  const b = S.boat, L0 = (no, en) => S.lang === 'en' ? en : no, q = toPort ? portById(toPort) : null;
  const loading = () => b.status === 'port' && jobsLive().length > 0 && jobsFreight();
  if (S.plan && S.plan.b2g && b.status === 'port'){ toast(L0('Autonav finner veien. Båten kaster loss når den er klar.', 'Autonav is finding the way. The boat casts off when it is ready.')); return false; }
  if (S.plan && S.plan.depAt && b.status === 'port'){ toast(L0('Avgangen er bestilt til kl. ' + hm(S.plan.depAt / 60) + '.', 'Departure is set for ' + hm(S.plan.depAt / 60) + '.')); return false; }
  if (!['idle', 'port'].includes(b.status) || (S.plan && S.plan.depAt)){ toast(L0('Båten er opptatt. Stopp det den holder på med først.', 'The boat is busy. Stop what it is doing first.')); return false; }
  if (!meAboard() && !crewAboard().length){ toast(L0(...noCrewText())); return false; }
  if (!loading() && jobsHold()) return false;   // (the crew's work and the yard's in the queue first, as «Start», 08-actions.js)
  const aPort = b.status === 'port' ? b.port : null;
  if (q && aPort === toPort){ toast(L0('Du er allerede der.', 'You are there already.')); return false; }
  toast(L0('Finner veien …', 'Finding the way …'));
  if (planOn()) return turStyr(b, {x:q ? q.p.x : end.x, y:q ? q.p.y : end.y, port:toPort || null, fish:o.fish || 0}, o, loading(), L0);
  let res; try { res = await leiaRoute({x:b.pos.x, y:b.pos.y}, end, aPort, toPort); } catch (e){ console.error(e); res = {why:['Fant ingen vei dit.', 'Found no way there.']}; }
  if (res.why){ toast(L0(res.why[0], res.why[1])); return false; }
  if (!['idle', 'port'].includes(b.status) || (S.plan && S.plan.depAt) || (!loading() && jobsHold())) return false;   // something else started while the way was found (a job queued too)
  if (S.draft && S.draft.length) S.draft = [];
  const wps = res.wps.map((p, i) => i === res.wps.length - 1 ? {x:q ? q.p.x : p.x, y:q ? q.p.y : p.y, port:toPort, fish:o.fish || 0} : {x:p.x, y:p.y, port:null, fish:0, leia:true});
  for (const p of o.more || []) wps.push({x:p.x, y:p.y, port:null, fish:0});
  S.plan = {wps, idx:0, speed:S.draftSpeed || BOAT.vcruise || 6, full:!!S.draftFull, returning:false};
  if (loading()) turLater(S.plan, o, L0);
  else if (b.status === 'port') depart(); else { b.status = 'sailing'; if (o.atSea) o.atSea(); }
  save(); if (typeof refreshAll === 'function') refreshAll(); return true;
}
// The same with Autonav 2.0 (#autonav2): the plan is the places alone, and she goes when all of it is on checked banes (17d-styr.js styrTur), or not at all. With
// the freight still to come aboard the way is searched when it is in place and she is to go (06-services.js depart, styrFirst)
async function turStyr(b, goal, o, wait, L0){
  if (S.draft && S.draft.length) S.draft = [];
  const pl = S.plan = {wps:[goal].concat((o.more || []).map(p => ({x:p.x, y:p.y, port:null, fish:0}))), idx:0, speed:S.draftSpeed || BOAT.vcruise || 6, full:!!S.draftFull, returning:false};
  if (wait){ turLater(pl, o, L0); save(); if (typeof refreshAll === 'function') refreshAll(); return true; }
  const port = b.status === 'port'; if (!port) b.status = 'sailing';
  const why = await styrTur(pl); if (why){ if (why.length) toast(L0(why[0], why[1])); if (typeof refreshAll === 'function') refreshAll(); return false; }
  if (port){ if (b.status === 'port') depart(); } else if (o.atSea) o.atSea();
  save(); if (typeof refreshAll === 'function') refreshAll(); return true;
}
// the departure booked for when the freight is in place (o.tur: the mission that booked it: given up, it takes the departure with it, #829)
function turLater(pl, o, L0){ const at = hm((pl.depAt = Math.max(S.t, jobsDone() || S.t) + 1) / 60); if (o.tur != null) pl.depTur = o.tur;
  log('Går når lasta er på plass, kl. ' + at + '.', 'Leaving when the freight is in place, at ' + at + '.'); toast(L0('Går når lasta er på plass, kl. ' + at + '.', 'Leaving when the freight is in place, at ' + at + '.')); }
// the chart: a ring where each mission goes (and where freight waits), with its name when the chart is close enough
function turSvg(u, inV){
  const g = [];
  // what a search found, a day on the chart (S.lete; docs/planer/oppdrag-2.md L2): a ring where the species stood, with its name
  for (const sp in (S.lete || {})) for (const x of S.lete[sp]){ if (S.t - x.t > 1440 || !x.p || !inV(x.p.x, x.p.y)) continue;
    g.push('<circle cx="' + x.p.x + '" cy="' + x.p.y + '" r="' + (TUR_LETE.R * NM) + '" class="turmk lete" fill="none" stroke-width="' + (1.5 * u) + '" stroke-dasharray="' + (3 * u) + ' ' + (3 * u) + '"/>');
    if (view.z > 0.5) g.push(txt({x:x.p.x + 6 * u, y:x.p.y - 6 * u}, turEsc((S.lang === 'en' ? 'Found: ' : 'Funnet: ') + SPECIES[sp][S.lang === 'en' ? 'en' : 'no'].toLowerCase()), 'lbl-tur', 10.5 * u, 'stroke-width="' + (2.5 * u) + '"')); }
  const A = turActs(); if (!A.length) return g.join('');   // (the race's tasks have their rings too, KL2)
  for (const m of A){ const ekko = m.k === 'prove' && m.kind === 'ekko';
    if (ekko && m.at < 3) g.push('<polyline points="' + m.pts.slice(m.at).map(q => q.x + ',' + q.y).join(' ') + '" class="turmk" fill="none" stroke-width="' + (1.5 * u) + '" stroke-dasharray="' + (2 * u) + ' ' + (3 * u) + '"/>');
    const p = m.k === 'frakt' && m.stage === 'pick' ? portById(m.from).p : m.k === 'slep' && m.stage === 'tow' ? portById(m.to).p : ekko ? m.pts[Math.min(2, m.at || 0)] : m.k === 'foto' ? m.fyr : m.p; if (!p || !inV(p.x, p.y)) continue;
    g.push('<circle cx="' + p.x + '" cy="' + p.y + '" r="' + (11 * u) + '" class="turmk" stroke-width="' + (2 * u) + '" stroke-dasharray="' + (4 * u) + ' ' + (3 * u) + '"/>');
    if (view.z > 0.8){ const w = m.lop ? lopTaskWhat(m) : turWhat(m); g.push(txt({x:p.x + 13 * u, y:p.y - 9 * u}, turEsc(S.lang === 'en' ? w[1] : w[0]), 'lbl-tur', 10.5 * u, 'stroke-width="' + (2.5 * u) + '"')); } }
  return g.join('');
}
// ---- the measuring board (Havforskningsinstituttet's sample, core turProveFish): each fish lies with its snout against the board's
// stop, and the board shows the 24 cm round the tail. Put the line at the tail's outermost point; the length is read in whole
// centimetres, total length (the reference fleet measures the whole catch so). The fish's colour by species, a forked tail where it
// has one.
// 07.12.2026 (a player's question on Discord, Jonas: «Er måling av fisk for vanskelig eller for lite intuitivt?», «Kjør på»): the text
// said «Trykk der halen slutter», which on a forked tail (TUR_FORK) is the tips or the fork, a centimetre apart; the word after a
// reading gave the right length for a second without showing where it lay; and on a phone a centimetre is some 14 px under a finger,
// with a tap as the only way to move the line. Now the text names the outermost point (the tips, on a forked tail), the line is
// dragged as well as tapped, the right length stands as a green line while the word shows, and the average miss of each station is
// sent as an event (tur_maal: by tail, the taps and whether the line was dragged), so the funnel shows whether it is too hard.
// Found while testing it: the word about a reading was shown over the next fish (draw), which no reading of the code had seen.
// The same day, Jonas on the first picture of it: «Den grønne streken bommer jo på den faktiske lengden på fisken da?». The fish has
// its length to a tenth (81.6) and the line jumped to whole centimetres, so «right» was 82, past the tail. His choice («Jevn strek, én
// desimal»): the line follows the finger without jumping, the reading has one decimal, a reading within half a centimetre of the
// tail's end is right, and the green line stands on that end. The core is as it was: it takes the mean distance from each reading to
// the fish's length, whatever decimals they have (a careful hand now comes near 0, where the whole centimetres gave some 0.25).
// From the independent check: the timer after «Registrer» lived on when the board was closed, so the board opened itself again, and
// in a narrow window a second «Send» paid the mission twice (older than this; TUR_MEAS_RUN and the guard in «Send» close it).
let TUR_MEAS_RUN = 0;   // (each opening and each closing of the board takes a new number: a timer of an older one does nothing)
const TUR_MEAS_N = {};   // (the taps and drags of a station while the page lives, for the event: by the mission's id, never in the save)
const TUR_FISHC = {torsk:'#8b7d55', hyse:'#7f8892', sei:'#4f5e5b', lange:'#7a6b4b', brosme:'#8d6c3e', kveite:'#6b5b47', blakveite:'#3f3b37', uer:'#c2553d', steinbit:'#6f7375', makrell:'#3f7290', lysing:'#8e9599', breiflabb:'#6a5a44'};
const TUR_FORK = ['sei', 'makrell', 'hyse', 'sild', 'lysing'];
function turMeasure(id){
  const m = turActs().find(x => String(x.id) === String(id)); if (!m || m.stage !== 'measure') return;   // (the race's station too, its id text: KL2)
  turProveFish(m);
  let el = $('turMeas'); if (!el){ el = document.createElement('div'); el.id = 'turMeas'; document.body.appendChild(el); }
  const L0 = (no, en) => S.lang === 'en' ? en : no, PX = 15;
  let read = null, fb = null, right = null, sent = false;
  const N = TUR_MEAS_N[m.id] = TUR_MEAS_N[m.id] || {taps:0, drags:0, w:0};
  const run = ++TUR_MEAS_RUN, cmS = v => fmt(v, 1) + ' cm';
  const close = () => { if (run === TUR_MEAS_RUN) TUR_MEAS_RUN++; el.hidden = true; el.innerHTML = ''; };
  const draw = () => {
    // (while the word about a reading shows, the fish it is about stays on the board: until 07.12.2026 the next fish was drawn under
    // «riktig er 60 cm», with the line on its scale, and the tenth fish got no word at all, the summary came at once)
    if (run !== TUR_MEAS_RUN) return;   // (closed, or opened anew, since this was asked for)
    const i = fb ? m.meas.length - 1 : m.meas.length;
    if (i >= m.fish.length){
      const err = m.fish.reduce((a, f, k) => a + Math.abs(m.meas[k] - f.cm), 0) / m.fish.length;
      el.innerHTML = '<div class="tm-box"><h4>' + L0('Ti fisk er målt', 'Ten fish measured') + '</h4><p>' + L0('I snitt ', 'On average ') + fmt(err, 1) + L0(' cm fra riktig lengde.', ' cm from the right length.') + '</p><div class="tm-b"><button class="ph-btn p" data-x="send">' + L0('Send til instituttet', 'Send to the institute') + '</button></div></div>';
      el.querySelector('[data-x=send]').onclick = () => {
        if (sent || m.stage !== 'measure'){ close(); return; }   // (sent already: never paid twice)
        sent = true;
        // (the event, before the mission is paid and gone: the miss by tail, the taps it took and the width the board had on the screen)
        const part = fk => { const ix = m.fish.map((f, k) => k).filter(k => TUR_FORK.includes(m.fish[k].sp) === fk); return [ix.length, ix.length ? Math.round(ix.reduce((a, k) => a + Math.abs(m.meas[k] - m.fish[k].cm), 0) / ix.length * 100) / 100 : 0]; };
        // (taps, drag and w are counted while the page lives, not kept in the mission: after a reload they count from there, and
        // w 0 means no fish was read since)
        if (typeof cloudEv === 'function') cloudEv('tur_maal', {id:m.id, err:Math.round(err * 100) / 100, klo:part(true), rund:part(false), taps:N.taps, drag:N.drags, w:N.w, lop:m.lop ? 1 : 0});
        delete TUR_MEAS_N[m.id];
        turProveDone(m); close(); save(); if (typeof refreshAll === 'function') refreshAll(); };
      el.hidden = false; return;
    }
    const f = m.fish[i], x = cm => (cm - f.c0) * PX, tip = x(f.cm), y0 = 104, pd = tip - 36, col = TUR_FISHC[f.sp] || '#7a7f80', fork = TUR_FORK.includes(f.sp);
    let tk = '';
    for (let c = f.c0; c <= f.c0 + 24; c++){ const X = x(c), big = c % 5 === 0; tk += '<line x1="' + X + '" y1="40" x2="' + X + '" y2="' + (big ? 62 : 52) + '" stroke="#2b2416" stroke-width="' + (big ? 1.6 : 1) + '"/>' + (big ? '<text x="' + X + '" y="34" font-size="12" text-anchor="middle" fill="#2b2416">' + c + '</text>' : ''); }
    const tail = fork ? ' L' + tip + ',' + (y0 - 30) + ' L' + (tip - 15) + ',' + y0 + ' L' + tip + ',' + (y0 + 30) : ' L' + (tip - 4) + ',' + (y0 - 28) + ' Q' + (tip + 4) + ',' + y0 + ' ' + (tip - 4) + ',' + (y0 + 28);
    const fish = '<path d="M-20,' + (y0 - 36) + ' C' + (pd * 0.55) + ',' + (y0 - 36) + ' ' + (pd - 34) + ',' + (y0 - 10) + ' ' + pd + ',' + (y0 - 8) + tail + ' L' + pd + ',' + (y0 + 8) + ' C' + (pd - 34) + ',' + (y0 + 10) + ' ' + (pd * 0.55) + ',' + (y0 + 36) + ' -20,' + (y0 + 36) + ' Z" fill="' + col + '" stroke="rgba(0,0,0,.45)" stroke-width="1"/>' +
      '<path d="M-20,' + (y0 + 4) + ' C' + (pd * 0.5) + ',' + (y0 + 2) + ' ' + (pd - 20) + ',' + y0 + ' ' + pd + ',' + y0 + '" stroke="rgba(255,255,255,.35)" stroke-width="1.4" fill="none"/>';
    // the lines: the player's reading in red; once it is recorded the fish's own length stands in green on the tail's end, with a
    // small arrowhead at the top (not told from the red by colour alone), and a right reading turns green itself
    const hit = right != null && Math.abs(read - right) <= 0.5;
    const mk = '<line class="tm-read" x1="' + x(read || 0) + '" y1="38" x2="' + x(read || 0) + '" y2="148" stroke="' + (hit ? '#1f8a4c' : '#d0281e') + '" stroke-width="2"' + (read == null ? ' visibility="hidden"' : '') + '/>' +
      (right != null ? '<g class="tm-right" data-cm="' + right + '"><line x1="' + x(right) + '" y1="38" x2="' + x(right) + '" y2="148" stroke="#1f8a4c" stroke-width="2.5"/><path d="M' + (x(right) - 6) + ',38 L' + (x(right) + 6) + ',38 L' + x(right) + ',48 Z" fill="#1f8a4c"/></g>' : '');
    const hint = fork ? L0('Sett streken på halespissene.', 'Put the line at the tips of the tail.') : L0('Sett streken ytterst på halen.', 'Put the line at the very end of the tail.');
    el.innerHTML = '<div class="tm-box"><h4>' + L0('Målebrettet · fisk ', 'The board · fish ') + (i + 1) + L0(' av 10', ' of 10') + '</h4><p>' + spName(f.sp) + '. ' + hint + '</p>' +
      '<svg class="tm-svg" viewBox="0 0 360 150"><rect x="0" y="0" width="360" height="150" fill="#e9d9a8"/><rect x="0" y="0" width="360" height="64" fill="#f3e6bd"/>' + fish + tk + mk + '</svg>' +
      '<div class="tm-r">' + (fb || (read != null ? L0('Lest: ', 'Read: ') + cmS(read) : L0('Trykk på brettet, eller dra.', 'Tap the board, or drag.'))) + '</div>' +
      '<div class="tm-b"><button class="ph-btn" data-x="later">' + L0('Senere', 'Later') + '</button><button class="ph-btn p" data-x="ok"' + (read == null || fb ? ' disabled' : '') + '>' + L0('Registrer', 'Record') + '</button></div></div>';
    const sv = el.querySelector('svg'), ln = sv.querySelector('.tm-read'), rd = el.querySelector('.tm-r'), okB = el.querySelector('[data-x=ok]');
    // (a tap puts the line, a drag moves it, and it follows the finger to a tenth of a centimetre: only the line and the reading are
    // changed while the finger is down, so the board is not drawn anew under it and the drag is not lost; the reading stays inside
    // the 24 cm the board shows)
    const put = e => { const r = sv.getBoundingClientRect(), v = clamp(Math.round((f.c0 + (e.clientX - r.left) / r.width * 360 / PX) * 10) / 10, f.c0, f.c0 + 24);
      N.w = Math.round(r.width); if (v === read) return false;
      read = v; ln.setAttribute('x1', x(v)); ln.setAttribute('x2', x(v)); ln.removeAttribute('visibility'); rd.textContent = L0('Lest: ', 'Read: ') + cmS(v); okB.disabled = false; return true; };
    let down = false, moved = false;
    sv.onpointerdown = e => { if (fb) return; down = true; moved = false; N.taps++; try { sv.setPointerCapture(e.pointerId); } catch (_e){} put(e); };
    sv.onpointermove = e => { if (down && !fb && put(e) && !moved){ moved = true; N.drags++; } };   // (drags: the gestures that moved the line, not the steps)
    sv.onpointerup = sv.onpointercancel = () => { down = false; };
    el.querySelector('[data-x=later]').onclick = close;
    okB.onclick = () => { if (read == null || fb) return; const ok = Math.abs(read - f.cm) <= 0.5;
      right = f.cm;
      fb = ok ? L0('Riktig: fisken er ', 'Right: the fish is ') + cmS(f.cm) : L0('Du leste ', 'You read ') + cmS(read) + L0(', fisken er ', ', the fish is ') + cmS(f.cm);
      m.meas.push(read); save(); draw(); setTimeout(() => { if (run !== TUR_MEAS_RUN) return; fb = null; read = null; right = null; draw(); }, ok ? 1100 : 1900); };
    el.hidden = false;
  };
  draw();
}
// ---- the lighthouse picture: the shutter shows within 3 km of the lighthouse while the 3D view is up; without it the card's button
// takes it by the distance alone. The pictures are kept on this device (a few, for Kystposten), not in the save
const turG3 = () => typeof G3 !== 'undefined' && G3.isActive && G3.isActive() && !!G3.seen;
const TUR_FOTO_KEY = 'kystfiske_v2_foto';
function turFotoKeep(id, img){ try { const a = JSON.parse(localStorage.getItem(TUR_FOTO_KEY) || '[]').filter(x => x.id !== id); a.push({id, img}); while (a.length > 6) a.shift(); localStorage.setItem(TUR_FOTO_KEY, JSON.stringify(a)); } catch (e){} }
function turFotoSrc(id){ try { const x = JSON.parse(localStorage.getItem(TUR_FOTO_KEY) || '[]').find(q => q.id === id); return x ? x.img : null; } catch (e){ return null; } }
function turFotoUi(){
  const btn = $('fotoBtn'); if (!btn) return;
  // (any of the company's boats takes it: the missions are the company's and the card sends whichever is bound; turFotoAt, the
  // core's, asks for the boat that took it, so the shutter never came on another, tilbakemelding #353)
  const on = turG3() && turActs().some(m => m.k === 'foto' && dist(S.boat.pos, m.fyr) <= TUR.fotoR); if (btn.hidden === on) btn.hidden = !on;
}
async function turFotoShoot(id){
  const m = turActs().find(x => (id == null || String(x.id) === String(id)) && x.k === 'foto' && dist(S.boat.pos, x.fyr) <= TUR.fotoR); if (!m) return;   // (the race's picture too, KL2; from any of the boats, as turFotoUi)
  let seen = null, img = null;
  if (turG3()){ seen = G3.seen(m.fyr.x, m.fyr.y, m.fyr.h);
    if (seen && seen.front && seen.clear){ const fl = $('fotoFlash'); if (fl){ fl.classList.remove('go'); void fl.offsetWidth; fl.classList.add('go'); } try { img = await G3.snap(720); } catch (e){ console.error(e); } } }
  const why = turFotoTake(m, seen, img);
  toast(why || (S.lang === 'en' ? 'The picture is sent to Kystposten.' : 'Bildet er sendt til Kystposten.'));
  if (!why){ save(); if (typeof refreshAll === 'function') refreshAll(); }
}
