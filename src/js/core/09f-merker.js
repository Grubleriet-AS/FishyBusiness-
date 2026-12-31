// ===== Merker: «Første uke på sjøen» and the long badges (Jonas 07.10.2026; docs/engasjement.md, arbeidslista 1.5 and 3) =====
// Three chapters of seven milestones, set from what the first real players did and when (OVERLEVERING 4.25): the first hours, the
// first days and the rest of the week. Each milestone teaches one part of the game and gives a small gift from someone in the world
// (a «drypp»), drawn in three tiers so one never quite knows what comes, and fitted to what the player has: bait to one with lines,
// mended nets to one with nets, ice, diesel, money, a cleaned hull, an engine service, now and then a piece of equipment. A chapter
// opens the next when five of its seven are taken (no one is stuck on the one they will not do), and gives its own reward when all
// seven are: a pennant others see, a luck, a hull colour. After the week the long badges go on (the landings up to a million, the
// tonnes, the sea time, the plants, the species, the miles), so the card never just ends. Nothing runs out and nothing is lost.
// Milestones reached in a chapter not yet open count from when it opens, already ticked. A game that has been played gets ticked for
// what it has done, with the gifts. The gifts wait during the first trip and come on the quay after it.
// Also here: the first tow and the first repair are free, with a word on how to avoid the next (Jonas 07.10.2026: «slik at spillerne
// lærer, men ikke får konsekvenser»).
const ACH_OPEN = 5;
// the first chapter's reward (Jonas 09.11.2026, after the pennant went), and its amount as text in each language
const ACH_CH1_KR = 5000;
const achKr = en => en ? 'NOK ' + String(ACH_CH1_KR).replace(/\B(?=(\d{3})+$)/g, ',') : String(ACH_CH1_KR).replace(/\B(?=(\d{3})+$)/g, ' ') + ' kr';
const ACH_CH = [['Fars båt', 'Father\'s boat'], ['Egen skipper', 'Own skipper'], ['Kjent på kysten', 'Known on the coast']];
const achBest = () => Math.max((S.ach && S.ach.best) || 0, 0, ...(S.sales || []).map(s => s.total || 0));
const achPorts = () => { const s = new Set((S.sales || []).map(x => x.port).filter(Boolean)); for (const k in ((S.tat && S.tat.plant) || {})) s.add(k); return s.size; };
const achFleet = f => (S.fleet || []).some(v => { try { return f(v); } catch (e){ return false; } });
const achC = k => (S.ach && S.ach.c && S.ach.c[k]) || 0;
const achKg = () => (S.stats && S.stats.kg) || 0;
// the places moored at (Jonas 09.10.2026: «milepæler for antall fiskemottak, verft, utstyrsbutikker og sånt»): the harbours in S.ach.v,
// seeded the first time with the plants sold to and where the boat lies, and the pubs sat in (S.ach.pub)
function achVisits(){ const A = achState(); if (!A.vSeed){ A.vSeed = 1; for (const s of S.sales || []) if (s.port) A.v[s.port] = 1; if (S.boat && S.boat.status === 'port' && S.boat.port) A.v[S.boat.port] = 1; } return A.v; }
function achVisitPort(pid){ if (pid) achVisits()[pid] = 1; }
const achVisitN = f => Object.keys(achVisits()).filter(id => { const pt = portById(id); return pt && f(pt); }).length;
// the fish taken, one by one (addCatch); a game from before is seeded from the kilos landed, at about 3 kg a fish
const achFish = () => { const A = achState(); if (A.c.fishn == null) A.c.fishn = Math.round(achKg() / 3); return A.c.fishn; };
const ACH = [
  // the first hours
  {id:'took', ch:0, n:['Tok over båten', 'Took over the boat'], p:() => !!S.intro},
  {id:'fish', ch:0, n:['Første fisk over ripa', 'First fish over the rail'], p:() => achKg() > 0 || holdTotal() > 0.01},
  {id:'land', ch:0, n:['Første levering', 'First landing'], p:() => (S.landN || 0) >= 1 || (S.sales || []).length > 0},
  {id:'own', ch:0, n:['Første tur på egen hånd', 'First trip of your own'], p:() => (S.landN || 0) >= 2 || (S.sales || []).length >= 2},
  {id:'l10', ch:0, n:['Én levering over 10 000 kr', 'A landing worth over NOK 10,000'], p:() => [achBest(), 10000]},
  {id:'reg', ch:0, get n(){ return kvNorsk() ? ['Ført i fiskermanntallet, båten døpt', 'In the fishermen\'s register, the boat named'] : ['Eget navn, og båten døpt', 'Your own name, and the boat named']; }, p:() => !!S.intro && !S.unnamed && !(typeof isGuest === 'function' && isGuest())},
  {id:'sleep', ch:0, n:['Første natt i køya', 'First night in the bunk'], p:() => !!achC('sleep')},
  // the first days
  {id:'equip', ch:1, n:['Første utstyrskjøp', 'First equipment bought'], p:() => !!achC('equip') || achFleet(v => Object.values(vget(v, 'equip') || {}).some(Boolean))},
  {id:'l20', ch:1, n:['Én levering over 20 000 kr', 'A landing worth over NOK 20,000'], p:() => [achBest(), 20000]},
  {id:'t1', ch:1, n:['Ett tonn levert', 'A tonne landed'], p:() => [achKg(), 1000]},
  {id:'yard', ch:1, n:['Første oppgradering på verftet', 'First upgrade at the yard'], p:() => achFleet(v => ((vget(v, 'boat').holdLv || 0) + (vget(v, 'boat').engLv || 0) + (vget(v, 'boat').propLv || 0) + Object.keys(vget(v, 'boat').upg || {}).length) > 0)},
  {id:'crew', ch:1, n:['Første mann hyret', 'First hand hired'], p:() => !!achC('crew') || achFleet(v => (vget(v, 'crew') || []).length > 0)},
  {id:'plant2', ch:1, n:['Levert til et nytt mottak', 'Landed at a new plant'], p:() => [achPorts(), 2]},
  {id:'storm', ch:1, hid:true, n:['Første uvær', 'First rough weather'], h:['Ute i kuling og hjem uten slep.', 'Out in a gale and home without a tow.'], p:() => !!achC('storm')},
  // the rest of the week
  {id:'l25', ch:2, n:['Én levering over 25 000 kr', 'A landing worth over NOK 25,000'], p:() => [achBest(), 25000]},
  {id:'gear', ch:2, n:['Garn eller line satt og trukket', 'Nets or lines set and hauled'], p:() => !!achC('haul')},
  {id:'boat', ch:2, n:['Første båtbytte', 'First new boat'], p:() => !!achC('boat') || achFleet(v => (VESSELS[vget(v, 'boat').type] || {}).price > 100000)},
  {id:'l50', ch:2, n:['Én levering over 50 000 kr', 'A landing worth over NOK 50,000'], p:() => [achBest(), 50000]},
  {id:'t5', ch:2, n:['Fem tonn levert', 'Five tonnes landed'], p:() => [achKg(), 5000]},
  {id:'fs5', ch:2, n:['5 år fartstid', '5 years at sea'], p:() => [fsOf(fsState().p).y, 5]},
  {id:'big', ch:2, hid:true, n:['Storfisken', 'The big one'], h:['En torsk over 9 kg.', 'A cod over 9 kg.'], p:() => !!achC('big') || (recState().torsk || {kg:0}).kg >= 9}
];
// the long badges: tiers, each with a gift (the first three landing sizes are in the week's card)
const ACHL = [
  {id:'lev', n:['Største levering', 'Biggest landing'], tiers:[100000, 250000, 500000, 1000000], unit:'kr', v:() => achBest()},
  {id:'tonn', n:['Levert i alt', 'Landed in all'], tiers:[10, 25, 50, 100, 250, 500, 1000], unit:'t', v:() => achKg() / 1000},
  {id:'fs', n:['Fartstid', 'Sea time'], tiers:[10, 20, 30, 40], unit:'år', v:() => fsOf(fsState().p).y},
  {id:'mottak', n:['Mottak langs kysten', 'Plants along the coast'], tiers:[3, 5, 10, 25, 50, 100], unit:'', v:() => achPorts()},
  // Kystkartet's steps (core/09m-kystkart.js, docs/planer/oppdrag-2.md K2): the lighthouses photographed and the statistical areas fished in
  {id:'fyr', n:['Kystkartet: fyr fotografert', 'The coast map: lighthouses photographed'], tiers:[1, 5, 10, 25, 50, 100], unit:'', v:() => typeof kkCount === 'function' ? kkCount().fyr[0] : 0},
  {id:'omr', n:['Kystkartet: statistikkområder fisket i', 'The coast map: statistical areas fished in'], tiers:[3, 5, 10, 20, 40], unit:'', v:() => typeof kkCount === 'function' ? kkCount().omr[0] : 0},
  {id:'fisk', n:['Fisk tatt', 'Fish caught'], tiers:[100, 1000, 5000, 10000, 50000, 100000], unit:'', v:() => achFish()},
  {id:'turer', n:['Turer fullført', 'Trips completed'], tiers:[10, 50, 100, 250, 500], unit:'', v:() => (S.stats && S.stats.trips) || 0},
  {id:'lete', n:['Letefisker: leteoppdrag', 'Searcher: search missions'], tiers:[1, 5, 10, 25], unit:'', v:() => achC('lete')},
  {id:'kjede', n:['Fast leverandør: tre oppdrag på rad', 'Regular supplier: three missions in a row'], tiers:[1, 3, 10], unit:'', v:() => achC('kjede')},
  {id:'kv', n:['Rent skip: kontroller uten merknad', 'Clean ship: inspections without remarks'], tiers:[1, 5, 10], unit:'', v:() => achC('kv')},   // (core/09j-kystvakt.js kvFinish, docs/planer/oppdrag-2.md V1)   // (core/09g-turer.js turChainEnd, docs/planer/oppdrag-2.md K1)   // (core/09g-turer.js turLeteAnswer, docs/planer/oppdrag-2.md L2)
  {id:'havner', n:['Havner besøkt', 'Harbours visited'], tiers:[5, 10, 25, 50, 100], unit:'', v:() => achVisitN(() => true)},
  {id:'verft', n:['Verft besøkt', 'Yards visited'], tiers:[1, 3, 5, 10, 20], unit:'', v:() => achVisitN(pt => /verft/.test(pt.sted || ''))},
  {id:'butikk', n:['Utstyrsbutikker besøkt', 'Tackle shops visited'], tiers:[1, 3, 5, 10, 20], unit:'', v:() => achVisitN(pt => /butikk/.test(pt.sted || ''))},
  {id:'rorbu', n:['Rorbuer besøkt', 'Rorbuer visited'], tiers:[1, 3, 5, 10, 20], unit:'', v:() => achVisitN(pt => !!pt.rorbu)},
  {id:'pub', n:['Puber besøkt', 'Pubs visited'], tiers:[1, 3, 5, 10, 20], unit:'', v:() => Object.keys(achState().pub).length},
  {id:'kyst', n:['Kystfareren: gjestebøker', 'Coastfarer: guestbooks'], tiers:[1, 5, 10, 25, 50, 100, 250], unit:'', v:() => Object.keys(S.gb || {}).length},
  {id:'ptow', n:['Slept andre spillere', 'Towed other players'], tiers:[1, 5, 20], unit:'', v:() => achC('ptow')},
  {id:'tut', n:['Tutet på andre båter', 'Horns sounded at other boats'], tiers:[1, 10, 50, 200], unit:'', v:() => achC('horn')},
  {id:'mob', n:['Mann over bord: tatt opp i tide', 'Man overboard: picked up in time'], tiers:[1, 3, 10], unit:'', v:() => achC('mob')},   // (core/14b-sikkerhet.js mobEnd, Ø11.6)
  // Ø11.7 (core/14b-sikkerhet.js): help in distress near by answered on channel 16 (§ 135; honour only, no gift: nogift), and the trips with
  // you aboard that ended with nobody hurt and the hull whole (a count that only grows, never set back by absence)
  {id:'sos', n:['Hjelp i havsnød', 'Help in distress'], tiers:[1, 3, 10], unit:'', nogift:true, v:() => achC('sos')},
  {id:'safe', n:['Turer uten skade', 'Trips without harm'], tiers:[1, 10, 50, 100, 250], unit:'', v:() => achC('safe')},
  {id:'venner', n:['Venner', 'Friends'], tiers:[1, 5, 10, 25], unit:'', v:() => typeof FRIENDS !== 'undefined' ? FRIENDS.count() : 0},
  {id:'arter', n:['Arter levert', 'Species landed'], tiers:[3, 5, 8, 10, 11, 12, 13, 14, 15, 16], unit:'', v:() => Object.keys((S.ach && S.ach.sp) || {}).length},   // (the species a coastal boat can land: the last step is all of them, Kystkartet K2; 11 with the mackerel from MK1 and 12 with the brown crab from MK2, 13 with the Norway lobster from S6, 14 with the lobster from S4, 15 with the anglerfish from steg 192 and 16 with the wrasse from S5, a step added each time so no step reached is lost)
  {id:'nm', n:['Nautiske mil om bord', 'Nautical miles aboard'], tiers:[250, 1000, 2500, 5000, 10000], unit:'nm', v:() => (S.tat && S.tat.nm) || 0},
  {id:'natt', n:['Nattfiske', 'Night fishing'], tiers:[1, 10, 50], unit:'', v:() => achC('night')},
  {id:'peer', n:['Andre spillere møtt på sjøen', 'Other players met at sea'], tiers:[1, 10, 50], unit:'', v:() => Object.keys((S.ach && S.ach.peers) || {}).length},
  // the pub (ui/09c-pubsoc.js): the week's quiz with every answer right, and the weeks the fiskarlag reached its goal
  {id:'quiz', n:['Quizmester på puben', 'Pub quiz master'], tiers:[1, 5, 20], unit:'', v:() => achC('quiz')},
  {id:'lag', n:['Fiskarlagets ukemål', 'The fishing club\'s weekly goals'], tiers:[1, 5, 20], unit:'', v:() => achC('lag')},
  // «Læremester» (core/14-crewlife.js laerDone, docs/planer/oppdrag-2.md punkt 8, steg 45b): apprentices who went from your deck to a boat of their own
  {id:'laer', n:['Læremester: lærlinger med egen båt', 'Master of the trade: apprentices with a boat of their own'], tiers:[1, 3, 10], unit:'', v:() => achC('laer')},
  // «Hjelpsom» (ui/10x-lag.js «Be laget», steg 205): the parts given to members of the fiskarlag who asked. Honour only (nogift): a gift for
  // giving would be kroner made by two accounts
  {id:'hjelp', n:['Hjelpsom: gitt til laget', 'Helpful: given to the club'], tiers:[1, 10, 50, 200], unit:'', nogift:true, v:() => achC('hjelp')},
  // FL8 (ui/10x-lag.js, steg 206): the chapters of «Første uke på sjøen» completed by the apprentices one is fadder for in the fiskarlag, and
  // the new players who came into the lag by one's link and landed fish. Both counted by the server; honour only (nogift), as «Hjelpsom».
  // (The name «Læremester» alone is the badge above, for the apprentices from one's own deck.)
  {id:'fadder', n:['Læremester i laget: lærlingers kapitler', 'Master in the club: apprentices\' chapters'], tiers:[1, 3, 10], unit:'', nogift:true, v:() => achC('fadder')},
  {id:'lverv', n:['Verver: nye i laget med lenka di', 'Recruiter: new in the club by your link'], tiers:[1, 5, 20], unit:'', nogift:true, v:() => achC('lverv')},
  {id:'lagw', n:['Fiskarlaget: uker med levering', 'The fishing club: weeks with a landing'], tiers:[1, 4, 12, 26, 52], unit:'', v:() => Object.keys((S.pubSoc || {}).lagWk || {}).length}   // (ui/09c-pubsoc.js lagWeek, docs/planer/oppdrag-2.md F2)
];
const achOf = id => ACH.find(a => a.id === id);
function achState(){
  if (!S.ach) S.ach = {d:{}, g:{}, ch:{}, l:{}, c:{}, sp:{}, owe:[], seed:(Math.random() * 1e9) | 0, best:0};
  // the long badges this game has known from its start (a badge added later is taken up quietly where the game is, achCheck)
  if (!S.ach.lk){ S.ach.lk = {}; if (!Object.keys(S.ach.l).length) for (const L0 of ACHL) S.ach.lk[L0.id] = 1; }
  const A = S.ach; for (const k of ['d', 'g', 'ch', 'l', 'c', 'sp', 'peers', 'v', 'pub']) A[k] = A[k] || {}; A.owe = A.owe || []; return A;
}
const achHave = a => { const r = a.p(); return Array.isArray(r) ? r[0] >= r[1] : !!r; };
const achProg = a => { const r = a.p(); return Array.isArray(r) ? clamp(r[0] / r[1], 0, 1) : r ? 1 : 0; };
const achDone = id => !!(S.ach && S.ach.d[id]);
const achInCh = ch => ACH.filter(a => a.ch === ch);
const achNDone = ch => achInCh(ch).filter(a => achDone(a.id)).length;
// a chapter is open from the start (the first), or when five of the one before are taken
const achOpen = ch => ch === 0 || achNDone(ch - 1) >= ACH_OPEN;
// the gifts are paid where the game is played (not in the automated tests, #notut, unless they ask)
const achLive = () => !(typeof NOTUT !== 'undefined' && NOTUT) || (typeof window !== 'undefined' && window.__achOn);
// a counter or a flag from the game (core/05-vessels.js, ui/05-phone.js, ui/08-actions.js)
function achAdd(k, n){ const A = achState(); A.c[k] = (A.c[k] || 0) + (n == null ? 1 : n); }
function achSale(total, sps){ const A = achState(); A.best = Math.max(A.best || 0, total || 0); for (const sp of sps || []) A.sp[sp] = 1; achCheck(); }
function achCatch(sp, cls){ achFish(); achAdd('fishn'); if (sp === 'torsk' && cls === 0 && meAboard()) achAdd('big'); }
// each game minute: rough weather with you aboard (a gale, Beaufort 6 and up), night fishing, and another player's boat near
function achMinute(){
  if (S.t % 10 === 0) achCheck();
  if (typeof kkMinute === 'function') kkMinute();   // Kystkartet: the statistical areas fished in (09m-kystkart.js)
  harbourNote();   // the first time a boat fishes in a harbour basin (03-simulation.js, Ø8b S3)
  const b = S.boat; if (!meAboard() || b.status === 'port') return;
  const A = achState(), H = S.t / 60;
  if (!A.stormT && beaufort(windAt(H)) >= 6) A.stormT = 1;
  const hr = ((H % 24) + 24) % 24; if (b.status === 'fishing' && (hr >= 23 || hr < 4) && A.nightD !== Math.floor((H + 1) / 24)){ A.nightD = Math.floor((H + 1) / 24); achAdd('night'); }
  if (typeof PEERS !== 'undefined') for (const q of PEERS) if (q && q.id && !q.bench && !A.peers[q.id] && dist(b.pos, {x:q.x, y:q.y}) < 3.7) A.peers[q.id] = Math.max(1, S.t);   // (not the measuring run's stand-ins, view3d/25-controls.js benchPeers)
}
// the end of a trip with you aboard: a gale weathered without a tow counts
function achTripEnd(bad){ const A = achState(); if (A.stormT && !bad) achAdd('storm'); A.stormT = 0;
  if (typeof mobSafeTrip === 'function' && mobSafeTrip(S.boat.tripT0 != null ? S.boat.tripT0 : A.safeT)) achAdd('safe'); A.safeT = S.t;   // «Turer uten skade» (Ø11.7, 14b-sikkerhet.js): harm since this boat cast off
  // (not the tattoo's count of trips home without a tow, 09-tattoos.js tatAdd('safe'): this one asks that nobody was hurt and the hull is whole)
  achCheck(); }

// ---- the gifts: what fits the player now, in three tiers (seven in ten common, two good, one rare), bigger in later chapters ----
const achRnd = (key, k) => (hashStr(String(achState().seed) + '|' + key + '|' + k) % 100000) / 100000;
function achPool(scale){
  const b = S.boat, pg = S.pgear || {}, out = [], L = (no, en) => [no, en];
  const add = (tier, w, f) => out.push({tier, w, f}), sc = v => Math.round(v * scale);
  const lines = pg.lines ? (pg.lines.hyse ? pg.lines.hyse.n : 0) + (pg.lines.bank ? pg.lines.bank.n : 0) : 0, pots = pg.pots ? (pg.pots.big || 0) : 0;
  const nets = pg.nets || [], iceRoom = (BOAT.iceCap || 0) - (b.ice || 0), fuelRoom = (BOAT.fuelCap || 0) - (b.fuel || 0);
  const money = (lo, hi, who) => r => { const v = Math.round((lo + (hi - lo) * r) * scale / 100) * 100;
    return {apply:() => { book('annet', v, who[0], who[1]); }, t:L(who[0] + ' ' + kr(v) + '.', who[1] + ' ' + kr(v) + '.')}; };
  if (lines + pots > 0) add(0, 3, () => { const kg = sc(15); return {apply:() => { const B = baitOf(pg); B.makrell = (B.makrell || 0) + kg; }, t:L('Butikken gir deg ' + kg + ' kg makrell til agn.', 'The shop gives you ' + kg + ' kg of mackerel for bait.')}; });
  if (iceRoom > 20) add(0, 2, () => { const kg = Math.round(Math.min(iceRoom, sc(120))); return {apply:() => { b.ice = (b.ice || 0) + kg; }, t:L('Mottaket gir deg ' + kg + ' kg is.', 'The plant gives you ' + kg + ' kg of ice.')}; });
  if (fuelRoom > 5) add(0, 2, () => { const l = Math.round(Math.min(fuelRoom, Math.max(10, sc(BOAT.fuelCap * 0.25)))); return {apply:() => { fuelAdd(b, l, 0); }, t:L('Bunkerskaia fyller ' + l + ' liter på tanken.', 'The bunker quay puts ' + l + ' litres in the tank.')}; });
  add(0, 2, money(1000, 3000, [(kvNorsk() ? 'Salgslaget' : ordC(ORD.salgslag[0])) + ' sender en premie for leveringene:', ordC(ORD.salgslag[1]) + ' sends a prize for your landings:']));
  if (fuelRoom > 10) add(1, 2, () => { const l = Math.round(fuelRoom); return {apply:() => { fuelAdd(b, BOAT.fuelCap - (b.fuel || 0), 0); }, t:L('Full tank fra bunkerskaia, ' + l + ' liter.', 'A full tank from the bunker quay, ' + l + ' litres.')}; });
  if (nets.some(n => (n.cond == null ? 1 : n.cond) < 0.95)) add(1, 3, () => ({apply:() => { for (const n of nets) n.cond = 1; }, t:L('Bøteriet bøter garna dine gratis.', 'The net loft mends your nets for free.')}));
  if ((b.foul || 0) > 0.1) add(1, 2, () => ({apply:() => { b.foul = 0; }, t:L('Dykkeren renser skroget gratis.', 'The diver cleans the hull for free.')}));
  if ((b.engH || 0) - (b.svcAt || 0) > (BOAT.svcH || 200) * 0.3) add(1, 2, () => ({apply:() => { b.svcAt = b.engH || 0; }, t:L('Mekanikeren går over motoren gratis.', 'The mechanic services the engine for free.')}));
  add(1, 2, money(5000, 10000, [(kvNorsk() ? 'Salgslaget' : ordC(ORD.salgslag[0])) + ' sender en premie:', ordC(ORD.salgslag[1]) + ' sends a prize:']));
  const eq = Object.keys(EQUIP).filter(q => !EQUIP[q].multi && !(S.equip || {})[q] && equipFits(q, b.type) && EQUIP[q].price <= 25000 * scale && !(S.jobs || []).some(j => j.k === q));
  if (eq.length) add(2, 2, r => { const q = eq[Math.floor(r * eq.length) % eq.length], E = EQUIP[q];
    // a gift is fitted at once, with no wait (Jonas 09.10.2026: «Gaver skal aldri ha ventetid»)
    return {apply:() => { S.equip[q] = true; applyVessel(); if (hooks.onEquip) hooks.onEquip(); },
      t:L('Verkstedet gir deg ' + E.name.no.toLowerCase() + '. Det er montert.', 'The yard gives you the ' + E.name.en + '. It is fitted.')}; });
  add(2, 1, money(15000, 25000, ['En gammel kar på kaia har lagt igjen en konvolutt til deg:', 'An old man on the quay has left an envelope for you:']));
  return out;
}
function achDraw(key, scale){
  const pool = achPool(scale), r1 = achRnd(key, 1), tier = r1 < 0.7 ? 0 : r1 < 0.9 ? 1 : 2;
  for (let t = tier; t >= 0; t--){ const c = pool.filter(x => x.tier === t); if (!c.length) continue;
    const sum = c.reduce((a, x) => a + x.w, 0); let r = achRnd(key, 2) * sum, pick = c[c.length - 1]; for (const x of c){ r -= x.w; if (r <= 0){ pick = x; break; } }
    const g = pick.f(achRnd(key, 3)); g.tier = t; return g; }
  return null;
}
// a gift: given now, or kept for the quay while the first trip is on
// the long badges' gifts by step (Jonas 17.11.2026, valg A): ×1 for the first step, ×1.5 the second, ×2.5 the third, ×3 from the fourth.
// Before, every step was ×3, and a first step is often «once» (a trip without harm, a night, a player met): a new game took ten to
// seventeen in its first hours and the gifts paid three to five times what the fishing did. The money given before stays where it is.
const ACHL_SCALE = [1, 1.5, 2.5, 3];
const achLScale = i => ACHL_SCALE[Math.min(Math.max(i, 0), ACHL_SCALE.length - 1)];
// a gift kept from the first trip (S.ach.owe) has its scale in the save: a long badge's step is given at the step's scale now
function achOweScale(key, scale){
  if (achOf(key)) return scale;   // a chapter's milestone first (fs5 reads like the step 5 of «fs»)
  for (const L0 of ACHL) for (let i = 0; i < L0.tiers.length; i++) if (key === L0.id + i) return achLScale(i);
  return scale;
}
function achGive(key, scale, title){
  const A = achState();
  if (typeof tutOn === 'function' && tutOn()){ A.owe.push([key, scale, title]); return null; }
  const g = achDraw(key, scale); if (!g) return null;
  g.apply(); A.g[key] = [g.t[0], g.t[1], g.tier];
  log('Gave for «' + title[0] + '»: ' + g.t[0], 'Gift for «' + title[1] + '»: ' + g.t[1]);
  return g;
}

// ---- checking: each milestone in an open chapter, the chapters' own rewards, and the long badges ----
let ACH_BUSY = false;
function achCheck(quiet){
  if (!S || ACH_BUSY) return; ACH_BUSY = true;
  try {
    const A = achState(), fresh = [];
    const now = Math.max(1, S.t);   // when (a game's first minute is 0)
    for (const a of ACH){ if (A.d[a.id] || !achHave(a)) continue; A.d[a.id] = now; }
    for (let ch = 0; ch < ACH_CH.length; ch++){
      if (!achOpen(ch)) continue;
      for (const a of achInCh(ch)) if (A.d[a.id] && !A.g[a.id] && !A.owe.some(o => o[0] === a.id)){
        if (!achLive()){ A.g[a.id] = ['', '', -1]; continue; }
        const g = achGive(a.id, [1, 1.5, 2.5][ch], a.n); fresh.push({a, g});
        if (typeof cloudEv === 'function') cloudEv('ach', {id:a.id, ch, n:Object.keys(A.d).length});
      }
      if (!A.ch[ch] && achNDone(ch) === achInCh(ch).length && achLive() && !(typeof tutOn === 'function' && tutOn())){ A.ch[ch] = now; achChapter(ch); fresh.push({ch}); if (typeof cloudEv === 'function') cloudEv('ach_ch', {ch}); }
    }
    // the gifts kept from the first trip
    if (A.owe.length && !(typeof tutOn === 'function' && tutOn())){ const owe = A.owe; A.owe = []; for (const [key, scale, title] of owe){ const g = achGive(key, achOweScale(key, scale), title); const a = achOf(key); if (a) fresh.push({a, g}); } }
    for (const L0 of ACHL){ const v = L0.v();
      if (!A.lk[L0.id]){ A.lk[L0.id] = 1; if (!A.l[L0.id]){ let k0 = 0; while (k0 < L0.tiers.length && v >= L0.tiers[k0]) k0++; A.l[L0.id] = k0; continue; } }
      const got = A.l[L0.id] || 0; let k = got;
      while (k < L0.tiers.length && v >= L0.tiers[k]) k++;
      if (k > got){ A.l[L0.id] = k; if (!achLive() || A.seeding) continue;
        for (let i = got; i < k; i++){ const g = L0.nogift ? null : achGive(L0.id + i, achLScale(i), L0.n); fresh.push({long:L0, tier:i, g}); } } }   // (nogift: honour only, «Hjelp i havsnød»)
    if (fresh.length && !quiet && typeof achShow === 'function') achShow(fresh);
  } finally { ACH_BUSY = false; }
}
// a chapter's own reward: 5 000 kr after the first, a luck after the second, a hull colour after the third (the first's pennant at the
// masthead went 09.11.2026, Jonas: «fjerne vimplene fra båtene. Jeg liker de ikke», and the money came in its place; A.pen is still kept)
function achChapter(ch){
  const A = achState(); A.pen = Math.max(A.pen || 0, ch + 1);
  if (ch === 0) book('annet', ACH_CH1_KR, 'Kapittelet «' + ACH_CH[0][0] + '» fullført', 'The chapter «' + ACH_CH[0][1] + '» complete');
  // (HS4 11.11.2026: with the cloud the haill is a grant, once per account, asked for from the server, ui/10i-shop.js achHaillAsk;
  // without it, the artifact and the tests, into the game's own numbers as before)
  if (ch === 1 && typeof giveHaill === 'function' && !(typeof achHaillAsk === 'function' && achHaillAsk())) giveHaill('haill', 'gift');
  if (ch === 2){ A.colour = 1; }
  const what = [achKr() + ' er satt inn på kontoen din.', 'En haill ligger om bord.', 'Skrogfargen «Kystfisker» er din i Malerverkstedet.'][ch],
    whatEn = [achKr(true) + ' has been paid into your account.', 'A luck is aboard.', 'The hull colour «Kystfisker» is yours in the paint shop.'][ch];
  msg('Kystposten', 'Kapittel «' + ACH_CH[ch][0] + '» er fullført. ' + what, 'Chapter «' + ACH_CH[ch][1] + '» is complete. ' + whatEn);
  pressPut('ach', {ch});   // in the paper for the others (09h-press.js)
}
// a game played before the badges came: ticked for what it has done, quietly, the gifts with them (shown together once)
function achSeed(){
  if (S.ach) return;
  const A = achState(); A.seeding = true;
  A.best = achBest();
  for (const s of S.sales || []) for (const r of (s.det && s.det.ln) || []) A.sp[r[0]] = 1;
  if ((S.log || []).some(l => /våknet|hviler|Hvilte|sov /.test(l.no || ''))) A.c.sleep = 1;
  if ((S.gearLog || []).some(e => e.tHaul != null && (e.kind === 'line' || e.kind === 'garn'))) A.c.haul = 1;
  for (const L0 of ACHL){ const v = L0.v(); let k = 0; while (k < L0.tiers.length && v >= L0.tiers[k]) k++; A.l[L0.id] = k; }
  delete A.seeding;
}

// ---- the first tow and the first repair are free (core/05-vessels.js rescue, hullRepair) ----
function freeFirst(k){ S.free = S.free || {}; if (S.free[k]) return false; S.free[k] = Math.max(1, S.t); return true; }
