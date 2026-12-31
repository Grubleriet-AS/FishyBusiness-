// ===== Kystposten: the coast's paper (07.10.2026) =====
// Jonas: «båtnavn eller rederiene til andre brukere må komme offentlig i avisen. Det må også være varselprikk på appen og varsel i
// spillet. Jeg ønsker at spillere skal kunne trykke på en nyhetssak å lese litt mer», «Uhell burde havne i avisen. Det er realistisk»,
// no other players' lighthouse pictures, a national front page and a local tab.
// A story is made where it happens (pressPut): a kind, where (km), the boat's name (and the company's in the closed group, as on the
// leaderboard) and a few numbers and keys. It is the player's own at once (S.press.own) and goes to the cloud for the others (ui/10h-
// world.js pressSend; supabase/migrations/20261007170000_news.sql), never from a guest and never with anything of haill. The others'
// stories and the biggest landings of the last day come down (PRESS.remote, PRESS.land). The words are written here (pressStory) in
// the same way for one's own and the others': a headline, an ingress and a body to read on, with the place names the reader's game
// knows. Kinds:
//   boat     a boat bought (used, a new build ordered, or with a place in the closed group)   name     a boat named
//   aground  run aground                rescue   towed in by the rescue service              salv     a boat with engine trouble saved
//   foto     a lighthouse picture (the picture only in one's own paper)                         fish     a big fish
//   fs       ten, twenty ... years of sea time      ach   a badge chapter done      as   a company made a limited company (AS)
//   tur      a long trip or the season's move done (turoppdrag, 09g-turer.js)          kvote    a structure quota bought
//   sos      a person from another boat picked up after her MAYDAY (core/14b-sikkerhet.js sosMobEnd, sjøloven § 135); a tow after a PAN-PAN is
//            the 'salv' story with sos:1
// The week's top boats come from the shared leaderboard (ui/10h-world.js worldTop), and the day's biggest landing tells its lander in
// the game (no push: Kystposten sends none, 20261008000000_push_ops.sql). A record price (the highest in a
// year) is reckoned in every game alike (pressRecords), and the year's first skrei comes from the shared landings (pressSkrei).
const PRESS = {R:150, keep:40, remote:[], land:[], at:0, told:{}, toldAt:0, skrei:null};
const PRESS_KINDS = ['boat', 'name', 'aground', 'rescue', 'salv', 'foto', 'fish', 'fs', 'ach', 'as', 'tur', 'kvote', 'lag', 'kv', 'sos'];   // (sos: help in distress, Ø11.7; supabase/migrations/20261108190000_news_sos.sql)
function pressState(){ const P = S.press || (S.press = {own:[], seen:0, n:0, q:[]}); P.q = P.q || []; return P; }
const pressCompany = () => (typeof access === 'function' && access() === 'lukket') ? String(S.company || '').slice(0, 40) : '';
// a story of the player's own; loc holds what stays on this device (a picture's id)
function pressPut(kind, d, loc){
  if (typeof PRESS === 'undefined' || !PRESS_KINDS.includes(kind) || !S || !S.boat || !S.boat.pos) return null;
  if (typeof tutOn === 'function' && tutOn()) return null;   // not in «Første tur»
  const P = pressState(), b = S.boat, it = {id:'o' + (++P.n), t:S.t, kind, d:d || {}, x:+b.pos.x.toFixed(3), y:+b.pos.y.toFixed(3),
    boat:String(S.boatName || '').slice(0, 24), company:kind === 'as' ? String(S.company || '').slice(0, 40) : pressCompany(), me:true, ...(loc || {})};
  P.own.push(it); while (P.own.length > PRESS.keep) P.own.shift();
  P.q.push(it.id); while (P.q.length > 20) P.q.shift();
  // the paper never stops what made the story (a grounding, a purchase): its words and its word in the game are tried
  try { if (typeof pressFlush === 'function') pressFlush(); if (typeof pressNotify === 'function') pressNotify(pressStory(it)); } catch (e){ console.warn('press', e); }
  return it;
}
// ---- the words ----
const pressHome = () => { const q = portById(S.home || '') || portById('finnsnes') || PORTS[0]; return q ? q.p : S.boat.pos; };
const pressPort = id => { const q = id && portById(id); return q ? q.name : null; };
const pressFyr = i => typeof FYR !== 'undefined' && FYR && FYR[i] ? FYR[i] : null;
function pressWho(it){ const b = it.boat ? '«' + it.boat + '»' : null;
  if (it.company && b) return [it.company + ' med ' + b, it.company + ' with ' + b];
  if (b) return [b, b];
  return it.company ? [it.company, it.company] : ['En båt', 'A boat']; }
// a story as the paper prints it: {key, t (game minutes), kind, h, ing, body (pairs no/en), img, x, y, me, big}, or null when its
// keys are not ones this game knows
function pressStory(it){
  const where = (it.x != null && it.y != null) ? nearestPlace({x:it.x, y:it.y}) : {no:'langs kysten', en:'along the coast'}, w = pressWho(it), d = it.d || {};
  const s = {key:(it.me ? 'o' : 'r') + it.id, t:it.t != null ? it.t : Math.round((it.gh || 0) * 60), kind:it.kind, x:it.x, y:it.y, me:!!it.me, img:null, body:[], big:false};
  const P2 = (no, en) => [no, en];
  if (it.kind === 'boat'){ const V = VESSELS[d.type]; if (!V) return null; const vn = V.name.no.split(' (')[0], ve = V.name.en.split(' (')[0];
    s.h = d.nb ? P2('Nybygg bestilt: ' + vn.toLowerCase(), 'New build ordered: ' + ve.toLowerCase()) : d.lic ? P2('Kjøper båt med kvote', 'Buys a boat with a quota') : P2('Ny båt til ' + w[0], 'A new boat for ' + w[1]);
    s.ing = d.nb ? P2(w[0] + ' har fått en ny ' + vn.toLowerCase() + ' fra verftet.', w[1] + ' has taken delivery of a new ' + ve.toLowerCase() + ' from the yard.')
      : P2(w[0] + ' har kjøpt en ' + vn.toLowerCase() + (d.lic ? ' med plass i lukket gruppe' : '') + '.', w[1] + ' has bought a ' + ve.toLowerCase() + (d.lic ? ' with a place in the closed group' : '') + '.');
    s.body.push(P2('Båten er ' + fmt(V.len, 1) + ' meter lang, tar ' + fmt(V.holdCap, 0) + ' kg i lasterommet og går ' + fmt(V.vcruise || 0, 0) + ' knop i marsjfart.', 'She is ' + fmt(V.len, 1) + ' metres long, takes ' + fmt(V.holdCap, 0) + ' kg in the hold and cruises at ' + fmt(V.vcruise || 0, 0) + ' knots.'));
    if (d.price > 0) s.body.push(P2('Prisen skal ha ligget rundt ' + kr(Math.round(d.price / 10000) * 10000) + '.', 'The price is said to have been about ' + kr(Math.round(d.price / 10000) * 10000) + '.'));
    s.body.push(P2('Kystposten ønsker lykke til og god fangst.', 'Kystposten wishes good luck and good catches.'));
    s.img = typeof vesselSVG === 'function' ? {svg:d.type} : null; s.big = d.price >= 1e6; }
  else if (it.kind === 'name'){ if (!it.boat) return null;
    s.h = P2('Båtdåp: «' + it.boat + '»', 'Christening: the «' + it.boat + '»');
    s.ing = P2((it.company ? it.company + ' har' : 'En skipper har') + ' døpt båten sin «' + it.boat + '». Navnet er malt på skroget.', (it.company ? it.company + ' has' : 'A skipper has') + ' named the boat the «' + it.boat + '». The name is painted on the hull.');
    s.body.push(P2('Etter gammel skikk skåles det for båten og havet når hun får navn. Mange mener det bringer ulykke å døpe om en båt uten en ordentlig dåp.', 'By old custom, the boat and the sea are toasted when she gets her name. Many hold it is bad luck to rename a boat without a proper christening.')); }
  else if (it.kind === 'aground'){
    s.h = P2(w[0] + ' gikk på grunn', w[1] + ' ran aground'); s.big = true;
    s.ing = P2(w[0] + ' gikk på grunn ' + where.no + '. Skroget ble skadet, men ingen ble skadet om bord.', w[1] + ' ran aground ' + where.en + '. The hull was damaged, but nobody aboard was hurt.');
    s.body.push(P2('Båten må på verftet før hun kan fiske igjen.', 'The boat must go to the yard before she can fish again.'),
      P2('Kystposten minner om å følge med på sjøkartet og ekkoloddet i trange farvann, særlig i mørket.', 'Kystposten reminds skippers to watch the chart and the echo sounder in narrow waters, above all in the dark.')); }
  else if (it.kind === 'rescue'){ const port = pressPort(d.port), base = pressPort(d.base);
    s.h = P2('Redningsskøyta slepte ' + w[0] + ' inn' + (port ? ' til ' + port : ''), 'The rescue boat towed ' + w[1] + ' in' + (port ? ' to ' + port : '')); s.big = true;
    s.ing = P2('Redningsskøyta' + (base ? ' fra ' + base : '') + ' rykket ut og tok ' + w[0] + ' på slep ' + where.no + '.', 'The rescue boat' + (base ? ' from ' + base : '') + ' turned out and took ' + w[1] + ' in tow ' + where.en + '.');
    s.body.push(P2('Båten ble levert trygt ved kai' + (port ? ' i ' + port : '') + '.', 'The boat was brought safely to the quay' + (port ? ' at ' + port : '') + '.'),
      P2('Kystredningen minner om å sjekke diesel og værmelding før man går ut.', 'The rescue service reminds skippers to check the diesel and the forecast before going out.')); }
  else if (it.kind === 'salv'){ const tw = typeof TUR_BOATS !== 'undefined' && TUR_BOATS[d.towed] || null, port = pressPort(d.port); if (!tw) return null;
    s.h = P2(w[0] + ' berget «' + tw + '»', w[1] + ' saved the «' + tw + '»'); s.big = true;
    s.ing = P2('«' + tw + '» hadde motorstopp og drev mot land ' + where.no + '. ' + w[0] + ' tok henne på slep' + (port ? ' inn til ' + port : '') + '.', 'The «' + tw + '» had engine trouble and drifted toward land ' + where.en + '. ' + w[1] + ' took her in tow' + (port ? ' to ' + port : '') + '.');
    if (d.pay > 0) s.body.push(P2('Bergelønnen ble ' + kr(d.pay) + ', avtalt med eierens forsikring' + (d.val > 0 ? ' etter båtens verdi på ' + kr(d.val) : '') + '.', 'The salvage reward was ' + kr(d.pay) + ', agreed with the owner\'s insurer' + (d.val > 0 ? ' by the boat\'s value of ' + kr(d.val) : '') + '.'));
    if (d.sos) s.body.push(P2('Båten meldte motorstopp med PAN-PAN på kanal 16, og ' + w[0] + ' var nærmest og svarte.', 'The boat reported engine failure with a PAN-PAN on channel 16, and ' + w[1] + ' was nearest and answered.'));
    s.body.push(P2('Etter sjøloven har den som berger en båt i fare krav på bergelønn, men bare når bergingen lykkes.', 'Under the Maritime Code, whoever saves a boat in danger is owed a salvage reward, but only when the salvage succeeds.')); }
  else if (it.kind === 'foto'){ const f = pressFyr(d.fyr); if (!f) return null; const nm = /fyr/i.test(f[3]) ? f[3] : f[3] + ' fyr', L = typeof TUR_LYS !== 'undefined' && TUR_LYS[d.lys];
    s.h = P2(nm + (L ? ' ' + L.no : ''), nm + (L ? ' ' + L.en : ''));
    s.ing = P2('Foto: ' + w[0] + '.', 'Photo: ' + w[1] + '.');
    const fw = nearestPlace({x:f[0], y:f[1]});
    s.body.push(P2('Fyret står ' + fw.no + ', og lyset står ' + fmt(f[2], 0) + ' meter over havet.', 'The lighthouse stands ' + fw.en + ', and its light is ' + fmt(f[2], 0) + ' metres over the sea.'),
      P2('Kystposten tar gjerne imot flere bilder fra fyrene langs kysten.', 'Kystposten is glad of more pictures from the lighthouses along the coast.'));
    if (it.me && it.img != null) s.img = {foto:it.img}; }
  else if (it.kind === 'fish'){ const sp = SPECIES[d.sp]; if (!sp || !(d.kg > 0)) return null;
    s.h = P2('Storfisk: ' + sp.no.toLowerCase() + ' på ' + fmt(d.kg, 0) + ' kg', 'Big fish: a ' + sp.en.toLowerCase() + ' of ' + fmt(d.kg, 0) + ' kg'); s.big = true;
    s.ing = P2(w[0] + ' fikk en ' + sp.no.toLowerCase() + ' på ' + fmt(d.kg, 0) + ' kg på juksa ' + where.no + '.', w[1] + ' landed a ' + sp.en.toLowerCase() + ' of ' + fmt(d.kg, 0) + ' kg on the jig ' + where.en + '.');
    s.body.push(P2('Det er ikke hver dag en slik fisk kommer over ripa. Den ble veid på kaia.', 'It is not every day a fish like that comes over the rail. It was weighed on the quay.'), P2('Kystposten gratulerer.', 'Congratulations from Kystposten.')); }
  else if (it.kind === 'fs'){ if (!(d.y > 0)) return null;
    s.h = P2(fmt(d.y, 0) + ' år på havet', fmt(d.y, 0) + ' years at sea');
    s.ing = P2('Kystposten gratulerer ' + w[0] + ' med ' + fmt(d.y, 0) + ' år fartstid.', 'Kystposten congratulates ' + w[1] + ' on ' + fmt(d.y, 0) + ' years of sea time.');
    s.body.push(P2('Fartstid er tida en sjømann har vært om bord. Det er ikke mange forunt å nå ' + fmt(d.y, 0) + ' år.', 'Sea time is the time a seaman has spent aboard. Not many reach ' + fmt(d.y, 0) + ' years.')); }
  else if (it.kind === 'ach'){ const ch = typeof ACH_CH !== 'undefined' && ACH_CH[d.ch]; if (!ch) return null;
    s.h = P2(w[0] + ' fullførte «' + ch[0] + '»', w[1] + ' completed «' + ch[1] + '»');
    s.ing = P2(w[0] + ' har fullført kapittelet «' + ch[0] + '» i «Første uke på sjøen».', w[1] + ' has completed the chapter «' + ch[1] + '» of «The first week at sea».');
    s.body.push(P2('Uka har tre kapitler med sju milepæler i hvert.', 'The week has three chapters of seven milestones each.')); }
  else if (it.kind === 'as'){ if (!it.company) return null;
    s.h = P2('Nytt aksjeselskap: ' + it.company, 'New limited company: ' + it.company);
    s.ing = P2(it.company + ' er registrert som aksjeselskap' + (it.boat ? ' og driver «' + it.boat + '»' : '') + '.', it.company + ' is registered as a limited company' + (it.boat ? ' and runs the «' + it.boat + '»' : '') + '.');
    s.body.push(P2('Rederiet har skilt driften fra skipperens egen økonomi.', 'The company has parted the business from the skipper\'s own money.')); }
  else if (it.kind === 'tur'){ const port = pressPort(d.to), sp = SPECIES[d.sp];
    if (d.k === 'sesong'){ if (!port || !sp || !(d.kg > 0)) return null;
      s.h = P2('Sesongfiske: ' + w[0] + ' leverte ' + fmt(d.kg, 0) + ' kg i ' + port, 'Following the season: ' + w[1] + ' landed ' + fmt(d.kg, 0) + ' kg at ' + port);
      s.ing = P2(w[0] + ' fulgte ' + sp.no.toLowerCase() + 'en og leverte ' + fmt(d.kg, 0) + ' kg ved mottakene rundt ' + port + '.', w[1] + ' followed the ' + sp.en.toLowerCase() + ' and landed ' + fmt(d.kg, 0) + ' kg at the plants round ' + port + '.');
      s.body.push(P2('Mange følger fisken langs kysten gjennom året, slik fiskere alltid har gjort.', 'Many follow the fish along the coast through the year, as fishers always have.')); s.big = true; }
    else if (d.k === 'best'){ if (!port || !sp) return null;
      s.h = P2(w[0] + ' kom med ' + sp.no.toLowerCase() + ' til ' + port, w[1] + ' brought ' + sp.en.toLowerCase() + ' to ' + port);
      s.ing = P2('Mottaket i ' + port + ' hadde bestilt ' + fmt(d.kg || 0, 0) + ' kg ' + sp.no.toLowerCase() + ', og ' + w[0] + ' leverte' + (d.nm > 0 ? ' etter ' + fmt(d.nm, 0) + ' nautiske mil' : '') + '.', 'The plant at ' + port + ' had ordered ' + fmt(d.kg || 0, 0) + ' kg of ' + sp.en.toLowerCase() + ', and ' + w[1] + ' delivered' + (d.nm > 0 ? ' after ' + fmt(d.nm, 0) + ' nautical miles' : '') + '.'); }
    else if (d.k === 'kjede'){ if (!port) return null;   // three missions in a row for one plant (09g-turer.js turChainEnd)
      s.h = P2(w[0] + ' er fast leverandør i ' + port, w[1] + ' is a regular supplier at ' + port);
      s.ing = P2(w[0] + ' har gjort tre oppdrag på rad for mottaket i ' + port + (sp ? ', sist ' + fmt(d.kg || 0, 0) + ' kg ' + sp.no.toLowerCase() : '') + '. Bestyreren kaller båten fast leverandør.', w[1] + ' has done three missions in a row for the plant at ' + port + (sp ? ', last ' + fmt(d.kg || 0, 0) + ' kg of ' + sp.en.toLowerCase() : '') + '. The manager calls the boat a regular supplier.');
      s.body.push(P2('Mottakene langs kysten holder seg med faste båter de kan ringe til først når det er noe å hente.', 'The plants along the coast keep regular boats they call first when there is something to fetch.')); s.big = true; }
    else if (d.k === 'frakt'){ if (!port) return null;
      s.h = P2(w[0] + ' fraktet varer til ' + port, w[1] + ' carried goods to ' + port);
      s.ing = P2(w[0] + ' kom til ' + port + ' med ' + fmt(d.kg || 0, 0) + ' kg last' + (pressPort(d.from) ? ' fra ' + pressPort(d.from) : '') + '.', w[1] + ' came to ' + port + ' with ' + fmt(d.kg || 0, 0) + ' kg of freight' + (pressPort(d.from) ? ' from ' + pressPort(d.from) : '') + '.'); }
    else return null;
    if (d.k !== 'kjede') s.body.push(P2('Turen var på rundt ' + fmt(d.nm || 0, 0) + ' nautiske mil.', 'The trip was about ' + fmt(d.nm || 0, 0) + ' nautical miles.')); }
  else if (it.kind === 'lag'){ const port = pressPort(d.port); if (!port || !(d.kg > 0)) return null;   // (written by the server, 20261030140000_lag_goal.sql: no names)
    s.h = P2('Fiskarlaget i ' + port + ' nådde ukemålet', 'The fishing club of ' + port + ' reached its weekly goal');
    s.ing = P2(fmt(d.kg, 0) + ' kg levert av ' + (d.n || 0) + ' båter denne uka. Laget setter målet etter hvor mange som har levert, så ingen trekker de andre ned.', fmt(d.kg, 0) + ' kg landed by ' + (d.n || 0) + ' boats this week. The club sets its goal by how many have landed, so nobody pulls the others down.');
    s.body.push(P2('Fiskarlagene samler fiskerne som hører til i hver havn. Medlemskapet tegnes i puben.', 'The fishing clubs gather the fishers who belong in each harbour. Membership is taken in the pub.')); s.big = (d.kg || 0) >= 20000; }
  else if (it.kind === 'avt'){ const port = pressPort(d.port), sp = SPECIES[d.sp], nm = String(d.lag || '').replace(/[<>&"'`\\]/g, '').trim().slice(0, 24); if (!port || !sp || !nm || !(d.kg > 0)) return null;   // (a lag filled a large agreement with a plant; written by the server, 20261207230000_lag2_avtale.sql: the lag's name, no players' names)
    s.h = P2('Fiskarlaget ' + nm + ' fylte avtalen med mottaket i ' + port, 'Fiskarlaget ' + nm + ' filled its agreement with the plant at ' + port);
    s.ing = P2((d.n || 0) + ' medlemmer leverte ' + fmt(d.kg / 1000, 0) + ' tonn ' + sp.no.toLowerCase() + ' til mottaket i ' + port + ' på under ei uke.', (d.n || 0) + ' members landed ' + fmt(d.kg / 1000, 0) + ' tonnes of ' + sp.en.toLowerCase() + ' at the plant at ' + port + ' in under a week.');
    s.body.push(P2('Fiskarlagene tegner avtaler med mottakene uke for uke. Når laget fyller en avtale, får hvert medlem et tillegg på det hun selv leverte.', 'The fishing clubs sign agreements with the plants week by week. When the club fills one, each member gets a bonus on what she landed herself.')); s.big = true; }
  else if (it.kind === 'lagu'){ const nm = String(d.lag || '').replace(/[<>&"'`\\]/g, '').trim().slice(0, 24), rg = typeof LANDSDEL !== 'undefined' && LANDSDEL[d.reg]; if (!nm || !rg || !(d.pts > 0)) return null;   // (the fiskarlag of the week in a part of the coast; written by the server when the week is over, 20261207235000_lag2_uke.sql: the lag's name, no players' names)
    s.h = P2('Fiskarlaget ' + nm + ' ble ukas fiskarlag i ' + rg[0], 'Fiskarlaget ' + nm + ' was the fishing club of the week in ' + rg[1]);
    s.ing = P2((d.n || 0) + ' medlemmer leverte, og laget fikk ' + fmt(d.pts, 0) + ' poeng' + (d.step ? ' og nådde trinn ' + (+d.step) : '') + '.', (d.n || 0) + ' members landed, and the club got ' + fmt(d.pts, 0) + ' points' + (d.step ? ' and reached step ' + (+d.step) : '') + '.');
    s.body.push(P2('Hvert medlem gir laget poeng for det hun leverer, målt mot sin egen båt, så en sjark teller like mye som en tråler. Topplista for lag står i Fiskarlag-appen.', 'Each member gives the club points for what she lands, measured against her own boat, so a small boat counts as much as a trawler. The clubs’ leaderboard is in the Fiskarlag app.')); s.big = true; }
  else if (it.kind === 'ligs'){ const nm = String(d.lag || '').replace(/[<>&"'`\\]/g, '').trim().slice(0, 24), dv = Math.round(+d.div); if (!nm || !(dv >= 1) || !(d.pts > 0)) return null;   // (the winner of a division of the league; written by the server when the season is closed, 20261208030000_lag2_liga.sql: the lag's name, no players' names)
    s.h = P2('Fiskarlaget ' + nm + ' vant ' + dv + '. divisjon i lagligaen', 'Fiskarlaget ' + nm + ' won division ' + dv + ' of the league');
    s.ing = P2('Laget samlet ' + fmt(d.pts, 0) + ' poeng på sesongens fire uker' + (dv > 1 ? ' og rykker opp.' : '.'), 'The club gathered ' + fmt(d.pts, 0) + ' points in the four weeks of the season' + (dv > 1 ? ' and goes up.' : '.'));
    s.body.push(P2('I lagligaen teller de ti medlemmene med flest poeng hver uke, og avtalene laget fyller. De tre beste i hver divisjon rykker opp. Tabellen står i Fiskarlag-appen.', 'In the league the ten members with most points count each week, and the agreements the club fills. The three best of each division go up. The table is in the Fiskarlag app.')); s.big = true; }
  else if (it.kind === 'kv'){ const port = pressPort(d.port), refs = [...new Set(String(d.k || '').split('-').map(c => (typeof KV_REF !== 'undefined' && KV_REF[c]) || null).filter(Boolean))]; if (!refs.length) return null;   // a remark from the coast guard (09j-kystvakt.js kvFinish): the codes, read as their sources
    s.h = P2(ordC(ORD.vakt[0]) + ' kontrollerte ' + w[0] + (port ? ' ved ' + port : ''), ordC(ORD.vakt[1]) + ' inspected ' + w[1] + (port ? ' off ' + port : ''));
    s.ing = P2('Kontrollen ga ' + (refs.length === 1 ? 'én merknad' : refs.length + ' merknader') + ', etter ' + refs.join(' og ') + '. Fangst utover regelen inndras ved levering.', 'The inspection gave ' + (refs.length === 1 ? 'one remark' : refs.length + ' remarks') + ', under ' + refs.join(' and ') + '. Catch beyond the rule is confiscated at the landing.');
    s.body.push(P2(ordC(ORD.vakt[0]) + ' kontrollerer fiskebåter langs hele kysten, ved kai og på feltet. Reglene for stedet står i Regler-appen.', ordC(ORD.vakt[1]) + ' inspects fishing boats along the whole coast, at the quay and on the field. The rules of the place are in the Rules app.')); }
  else if (it.kind === 'sos'){ const tw = typeof TUR_BOATS !== 'undefined' && TUR_BOATS[d.b] || null; if (d.k !== 'mob' || !tw) return null;   // help in distress (Ø11.7, sjøloven § 135)
    s.h = P2(w[0] + ' reddet en fisker fra «' + tw + '»', w[1] + ' saved a fisher from the «' + tw + '»'); s.big = true;
    s.ing = P2('En fisker gikk over bord fra «' + tw + '» ' + where.no + ' i grov sjø. ' + w[0] + ' hørte MAYDAY-en på kanal 16, svarte og fikk personen opp' + (d.min > 0 ? ' etter ' + fmt(d.min, 0) + ' minutter i sjøen' : '') + '.',
      'A fisher went overboard from the «' + tw + '» ' + where.en + ' in a rough sea. ' + w[1] + ' heard the MAYDAY on channel 16, answered and got the person up' + (d.min > 0 ? ' after ' + fmt(d.min, 0) + ' minutes in the water' : '') + '.');
    s.body.push(P2('Etter sjøloven skal skipsføreren hjelpe den som er i havsnød, så langt det kan skje uten særlig fare for eget skip og folk om bord.', 'Under the Maritime Code the master is to help anyone in distress at sea, as far as it can be done without serious danger to her own ship and people aboard.'),
      P2('For å redde folk gis det ingen bergelønn. Kystposten takker.', 'Saving people earns no salvage reward. Kystposten says thank you.')); }
  else if (it.kind === 'kvote'){ if (!(d.kf > 0)) return null;
    s.h = P2(w[0] + ' kjøper strukturkvote', w[1] + ' buys a structure quota');
    s.ing = P2(w[0] + ' har kjøpt strukturkvote og får kvotefaktor ' + fmt(d.kf / 10000, 2) + ' mer i 20 år.', w[1] + ' has bought a structure quota and gets ' + fmt(d.kf / 10000, 2) + ' more in quota factor for 20 years.');
    s.body.push(P2('Strukturkvote betyr at en annen båt tas ut av fisket, og kvoten følger med til kjøperen, med et trekk.', 'A structure quota means another boat leaves the fishery, and its quota goes to the buyer, less a cut.')); s.big = true; }
  else return null;
  return s;
}
// the week's top boats in the open and the closed group, from the shared leaderboard (ui/10h-world.js worldTop: it fetches as asked)
function pressTop(){
  const out = [], wk = typeof weekOf === 'function' ? weekOf(S.t / 60) - 1 : -1; if (wk < 0 || typeof worldTop !== 'function') return out;
  for (const g of ['open', 'lukket']){ const e = worldTop(wk, g), rows = e && e.data && e.data.rows || []; if (!rows.length) continue;
    const a = rows[0], w = pressWho(a), q = pressPort(a.port), gn = g === 'lukket' ? ['lukket', 'closed'] : ['åpen', 'open'];
    out.push({key:'w' + wk + g, t:Math.min(S.t, (wk + 1) * 168 * 60), kind:'top', x:null, y:null, me:!!a.me, big:true, img:null,
      h:['Ukas toppfisker i ' + gn[0] + ' gruppe: ' + w[0], 'Top boat of the week in the ' + gn[1] + ' group: ' + w[1]],
      ing:[w[0] + ' landet ' + fmt(a.kg, 0) + ' kg forrige uke' + (q ? ', mest til ' + q : '') + '.', w[1] + ' landed ' + fmt(a.kg, 0) + ' kg last week' + (q ? ', mostly at ' + q : '') + '.'],
      body:[rows.length > 1 ? ['Bak fulgte ' + rows.slice(1, 3).map(r => pressWho(r)[0] + ' med ' + fmt(r.kg, 0) + ' kg').join(' og ') + '.', 'Behind came ' + rows.slice(1, 3).map(r => pressWho(r)[1] + ' with ' + fmt(r.kg, 0) + ' kg').join(' and ') + '.'] : null,
        ['Hele topplista for kysten står i Toppliste-appen.', 'The whole leaderboard for the coast is in the Leaderboard app.']].filter(Boolean)}); }
  return out;
}
// the village contest (docs/planer/oppdrag-2.md F3): last week's plant with most landed in each part of the coast (ui/10h-world.js bygdeTop)
function pressBygde(){
  const out = [], wk = typeof weekOf === 'function' ? weekOf(S.t / 60) - 1 : -1; if (wk < 0 || typeof bygdeTop !== 'function' || typeof LANDSDEL === 'undefined') return out;
  const e = bygdeTop(wk), D = e && e.data; if (!D) return out;
  for (const reg in LANDSDEL){ const d = D[reg], rows = d && d.rows || []; if (!rows.length) continue;
    const a = rows[0], q = portById(a.port); if (!q) continue; const rn = LANDSDEL[reg], rest = rows.slice(1, 3).filter(r => portById(r.port));
    out.push({key:'b' + wk + reg, t:Math.min(S.t, (wk + 1) * 168 * 60), kind:'bygde', x:q.p.x, y:q.p.y, me:!!a.me, big:false, img:null,
      h:['Ukas mottak i ' + rn[0] + ': ' + q.name, 'Plant of the week in ' + rn[1] + ': ' + q.name],
      ing:[q.name + ' fikk mest levert i ' + rn[0] + ' forrige uke: ' + fmt(a.kg, 0) + ' kg fra ' + (a.n || 0) + ' båter.', q.name + ' had most landed in ' + rn[1] + ' last week: ' + fmt(a.kg, 0) + ' kg from ' + (a.n || 0) + ' boats.'],
      body:[rest.length ? ['Bak fulgte ' + rest.map(r => portById(r.port).name + ' med ' + fmt(r.kg, 0) + ' kg').join(' og ') + '.', 'Behind came ' + rest.map(r => portById(r.port).name + ' with ' + fmt(r.kg, 0) + ' kg').join(' and ') + '.'] : null,
        ['Bygdekampen står i Sesong-appen: hvert mottak teller alt som leveres til det, uke for uke.', 'The village contest is in the Season app: every plant counts all that is landed to it, week by week.']].filter(Boolean)}); }
  return out;
}
// the biggest landings of the last day: along the whole coast, and near home
function pressLand(local){
  const home = pressHome(), out = [], L = PRESS.land.filter(l => portById(l.port) && (!local || dist(portById(l.port).p, home) <= PRESS.R));
  if (!L.length) return out;
  const a = L[0], q = portById(a.port), sp = SPECIES[a.sp], w = pressWho(a), rest = L.slice(1, 4);
  out.push({key:'l' + (local ? 'L' : 'N') + a.gh + a.port, t:Math.round(a.gh * 60), kind:'land', x:q.p.x, y:q.p.y, me:!!a.me, big:!local, img:null,
    h:[(local ? 'Største landing i distriktet: ' : 'Dagens største landing: ') + fmt(a.kg, 0) + ' kg', (local ? 'Biggest landing in the district: ' : 'The day\'s biggest landing: ') + fmt(a.kg, 0) + ' kg'],
    ing:[w[0] + ' leverte ' + fmt(a.kg, 0) + ' kg' + (sp ? ', mest ' + sp.no.toLowerCase() + ',' : '') + ' til ' + q.name + '.', w[1] + ' landed ' + fmt(a.kg, 0) + ' kg' + (sp ? ', mostly ' + sp.en.toLowerCase() + ',' : '') + ' at ' + q.name + '.'],
    body:rest.length ? [['Også store landinger det siste døgnet: ' + rest.map(l => pressWho(l)[0] + ' med ' + fmt(l.kg, 0) + ' kg til ' + portById(l.port).name).join(', ') + '.', 'Other big landings in the last day: ' + rest.map(l => pressWho(l)[1] + ' with ' + fmt(l.kg, 0) + ' kg at ' + portById(l.port).name).join(', ') + '.']] : []});
  return out;
}
// ---- «Kvoteprisen denne uka» (KM5, steg 64): once a game week on the front page, the quota price (kpkAt in 03d-quota.js, the same
// in every game) and where it went since last week, and from the server last week's quota sales between players: how many and the
// median against the takst (ui/05g-press.js pressKvoteFetch, km_week; numbers, never who). Without a sale, or without the cloud, only the price
function pressKvote(){
  const H = S.t / 60, wk = typeof weekOf === 'function' ? weekOf(H) : -1; if (wk < 1 || typeof kpkAt !== 'function' || !kvNorsk()) return [];
  const H0 = wk * 168, k = kpkAt(H0), k1 = kpkAt(H0 - 168), ch = Math.round((k / k1 - 1) * 1000) / 10, R = PRESS.kq && PRESS.kq.wk === wk - 1 ? PRESS.kq.r : null;
  const mv = k === k1 ? ['uendret fra forrige uke', 'unchanged from last week'] : ch > 0 ? ['opp ' + fmt(ch, 1) + ' % fra forrige uke', 'up ' + fmt(ch, 1) + '% from last week'] : ['ned ' + fmt(-ch, 1) + ' % fra forrige uke', 'down ' + fmt(-ch, 1) + '% from last week'];
  const body = [];
  // (the numbers up to ten in words, as the paper writes them)
  const nw = (n, lg) => n <= 10 ? (lg ? ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'] : ['', 'én', 'to', 'tre', 'fire', 'fem', 'seks', 'sju', 'åtte', 'ni', 'ti'])[n] : String(n);
  if (R && R.n > 0 && R.med != null){ const pc = Math.round(R.med * 100), w = [R.right ? nw(R.right) + (R.right === 1 ? ' hjemmel' : ' hjemler') : null, R.struct ? nw(R.struct) + (R.struct === 1 ? ' strukturkvote' : ' strukturkvoter') : null].filter(Boolean),
      we = [R.right ? nw(R.right, 1) + (R.right === 1 ? ' right' : ' rights') : null, R.struct ? nw(R.struct, 1) + (R.struct === 1 ? ' structure quota' : ' structure quotas') : null].filter(Boolean);
    body.push(['I Kvotemarkedet ble det solgt ' + w.join(' og ') + ' forrige uke. Mediansalget lå på ' + pc + ' % av taksten.', 'In the quota market, ' + we.join(' and ') + ' sold last week. The median sale was ' + pc + '% of the valuation.']); }
  body.push(['Taksten følger torskeprisen og kvoteutsiktene: kvoterådet for neste år kommer i juni og totalkvoten i oktober.', 'The valuation follows the cod price and the quota outlook: the advice for next year comes in June and the total quota in October.']);
  body.push(['Registeret selger hjemler til taksten og kjøper dem tilbake til 90 % av den. Hjemlene og strukturkvotene til salgs står under Kvote → Marked.', 'The register sells rights at the valuation and buys them back at 90% of it. The rights and structure quotas for sale are under Quota → Market.']);
  return [{key:'kq' + wk, t:Math.min(S.t, H0 * 60), kind:'kvotepris', x:null, y:null, me:false, big:false, img:null,
    h:['Kvoteprisen denne uka: ' + k + ' kr/kg', 'The quota price this week: NOK ' + k + '/kg'],
    ing:['Taksten for torskekvote i lukket gruppe er ' + k + ' kr/kg, ' + mv[0] + '.', 'The valuation of cod quota in the closed group is NOK ' + k + '/kg, ' + mv[1] + '.'], body}];
}
// ---- the market: a record price, the highest in a year (Jonas 07.10.2026: «Ta rekordpriser») ----
// The coast's price index for a species on a day is the market price and the supply of 03-simulation.js (marketPrice, supplyFactor),
// the same in every game on the shared clock, so a record comes on the same day for everyone; the kroner are those of the plants near
// the reader's home. A record is a day above every day of the year before, printed when the species had none in the six days before.
const PRESS_SP = ['torsk', 'hyse', 'sei'], PRESS_IX = {}, PRESS_HI = {};
function pressIx(sp, d){ const k = sp + d; if (PRESS_IX[k] == null){ const H = d * 24 + 2; PRESS_IX[k] = marketPrice(sp, H) * supplyFactor(H); } return PRESS_IX[k]; }
function pressHigh(sp, d){ const k = sp + d; if (PRESS_HI[k] == null){ const v = pressIx(sp, d); let m = 0; for (let i = 1; i <= 365; i++) m = Math.max(m, pressIx(sp, d - i)); PRESS_HI[k] = v > m * 1.002; } return PRESS_HI[k]; }
function pressRecords(d){ return PRESS_SP.filter(sp => pressHigh(sp, d) && ![1, 2, 3, 4, 5, 6].some(i => pressHigh(sp, d - i))); }
function pressPrice(sp, d){
  const sx = SPECIES[sp], H = d * 24 + 2, hp = portById(S.home || '') || null, near = plantsNear(pressHome(), 10).map(x => x.pt); if (!sx || !near.length) return null;
  const px = near.map(q => [q, price(q, sp, H)]).sort((a, b) => b[1] - a[1]), avg = px.reduce((s, a) => s + a[1], 0) / px.length;
  const ch = Math.round((pressIx(sp, d) / pressIx(sp, d - 30) - 1) * 100), no = sx.no.toLowerCase(), en = sx.en.toLowerCase(), hn = hp ? hp.name : null;
  const body = [['Best betalt i distriktet er ' + px[0][0].name + ' med ' + fmt(px[0][1], 2) + ' kr/kg.', 'The best price in the district is at ' + px[0][0].name + ', NOK ' + fmt(px[0][1], 2) + '/kg.']];
  if (ch > 0) body.push(['Prisen er ' + ch + ' % høyere enn for en måned siden.', 'The price is ' + ch + '% higher than a month ago.']);
  body.push(supplyFactor(H) >= 1.02 ? ['Vind og sjø har holdt mange båter i havn, så det kommer lite fisk inn til mottakene.', 'Wind and sea have kept many boats in port, so little fish comes in to the plants.']
    : ['Kjøperne melder om god etterspørsel i markedene ute.', 'The buyers report good demand in the markets abroad.']);
  body.push(['Prisen settes hver dag og kan snu fort.', 'The price is set every day and can turn quickly.']);
  return {key:'p' + sp + d, t:Math.min(d * 1440 + 60, S.t), kind:'pris', x:null, y:null, me:false, big:sp === 'torsk', img:null, body,
    h:['Rekordpris på ' + no + ': ' + fmt(avg, 2) + ' kr/kg', 'Record price for ' + en + ': NOK ' + fmt(avg, 2) + '/kg'],
    ing:[sx.no + ' betales nå bedre enn på et helt år. Snittet hos mottakene rundt ' + (hn || 'hjemhavna') + ' er ' + fmt(avg, 2) + ' kr/kg.',
      sx.en + ' is paid better now than at any time in a year. The average at the plants round ' + (hn || 'home') + ' is NOK ' + fmt(avg, 2) + '/kg.']};
}
// the day's records told in the game once (hourly from 05-vessels.js)
function pressDay(H){
  if (typeof tutOn === 'function' && tutOn()) return; const d = Math.floor(H / 24), P = pressState(); P.told = P.told || {};
  for (const sp of pressRecords(d)){ const k = 'p' + sp + d; if (P.told[k]) continue; P.told[k] = 1; try { if (typeof pressNotify === 'function') pressNotify(pressPrice(sp, d)); } catch (e){ console.warn('press', e); } }
}
// ---- the year's first skrei: the first cod landing north of Stad (62° N) after the skrei season begins (09c-seasons.js), from the
// shared landings (ui/05g-press.js pressSkreiFetch; supabase/migrations/20261007190000_news_skrei.sql news_first), the same for all ----
function pressSkreiH(y){ const e = SEASON_EV.find(x => x.id === 'skrei'); if (!e) return Infinity; return Math.round((Date.UTC(y, 0, 1) + seasonDoy(e, y) * 864e5 - EPOCH) / 36e5); }
const pressSkreiPick = rows => (Array.isArray(rows) ? rows : []).find(r => { const q = r && portById(r.port); return q && natLL(q.p).lat >= 62; }) || null;
function pressSkrei(){
  const K = PRESS.skrei, a = K && K.first, q = a && portById(a.port), H = S.t / 60; if (!q || H - a.gh > 168 || a.gh > H + 1) return [];
  const w = pressWho(a);
  return [{key:'s' + K.y, t:Math.round(a.gh * 60), kind:'skrei', x:q.p.x, y:q.p.y, me:!!a.me, big:true, img:null,
    h:['Årets første skrei er landet', 'The year\'s first skrei is landed'],
    ing:[w[0] + ' leverte ' + fmt(a.kg, 0) + ' kg skrei til ' + q.name + '. Dermed er skreisesongen i gang.', w[1] + ' landed ' + fmt(a.kg, 0) + ' kg of skrei at ' + q.name + '. The skrei season is on.'],
    body:[['Skreien er den kjønnsmodne torsken som vandrer fra Barentshavet for å gyte langs kysten fra januar til april, mest i Lofoten og Vesterålen.', 'The skrei is the mature cod that migrates from the Barents Sea to spawn along the coast from January to April, most of it in Lofoten and Vesterålen.'],
      ['Kystposten gratulerer.', 'Congratulations from Kystposten.']]}];
}
// Christmas on the coast (steg 277; core/05c-air.js JULA): the snow in the middle of the game's August, and Santa's sleigh. Written here for
// everyone from the shared clock; seven days of the game on the front page
function pressJul(){
  if (typeof JULA === 'undefined' || JULA.off) return []; const now = julaMs(), at = ms => S.t - (now - ms) * GAME_RATE / 60000, out = [];
  const add = (k, ms, h, ing, body) => { const t = Math.round(at(ms)); if (now >= ms && S.t - t <= 7 * 1440 && now < JULA.to) out.push({key:'jul' + k, t, kind:'jul', x:null, y:null, me:false, big:true, img:null, h, ing, body}); };
  add('sno', JULA.snow[0], ['Snø til sjøen midt i august', 'Snow down to the sea in the middle of August'],
    ['Hele kysten våknet til hvite kaier. Meteorologene står uten svar.', 'The whole coast woke to white quays. The meteorologists have no answer.'],
    [['Temperaturen er som den skal være i august, vinden også, og fisken står der den sto i går. Det er bare det at det snør.', 'The temperature is what it should be in August, so is the wind, and the fish is where it was yesterday. It just happens to be snowing.'],
      ['«Vi har sjekket målerne to ganger», sier vakthavende. Han venter at snøen er borte igjen om noen dager.', '"We have checked the gauges twice," says the forecaster on duty. He expects the snow to be gone again in a few days.'],
      ['På kaiene har noen alt satt opp juletrær. Ingen vil si hvem.', 'On the quays someone has already put up Christmas trees. Nobody will say who.']]);
  add('nisse', JULA.trips[0].ms + (JULA.lead + JULA.END) * 1000, ['Nissen sett langs hele kysten, i feil måned', 'Santa seen along the whole coast, in the wrong month'],
    ['Like etter midnatt passerte en slede med ni reinsdyr over havnene. Den ble sett overalt i samme minutt.', 'Just after midnight a sleigh with nine reindeer passed over the harbours. It was seen everywhere in the same minute.'],
    [['Kystradioen fulgte ekkoet i 480 knop. «Én rød lanterne i baugen, ellers riktig ført», melder vakta.', 'The coast radio followed the echo at 480 knots. "One red light at the bow, otherwise correctly lit," the watch reports.'],
      ['Det er over fire måneder til jul. Kystposten har ikke fått kontakt med føreren for en kommentar.', 'It is more than four months to Christmas. Kystposten has not been able to reach the driver for a comment.'],
      ['Flere mener de så ham snu lenger sør. Følg med på himmelen de nærmeste nettene.', 'Several say they saw him turn further south. Keep an eye on the sky the next few nights.']]);
  return out;
}
// the paper: the front page (the whole coast) or the local tab (within 150 km of home), newest first; the player's own stories with the
// others', the landings, and the day's news of 06-services.js newsForDay (the quota and regulation news on the front page, the rest local)
function pressList(local){
  const P = pressState(), home = pressHome(), near = s => s.x != null && dist({x:s.x, y:s.y}, home) <= PRESS.R, out = [];
  const seen = new Set();
  for (const it of P.own){ const s = pressStory(it); if (s && (!local || near(s))){ out.push(s); seen.add(it.kind + '|' + Math.round(it.t / 6)); } }
  for (const it of PRESS.remote){ if (it.me && seen.has(it.kind + '|' + Math.round(it.gh * 10))) continue; const s = pressStory(it); if (s && (!local || near(s))) out.push(s); }
  for (const s of pressLand(local)) out.push(s);
  for (const s of pressSkrei()) if (!local || near(s)) out.push(s);
  const top = local ? [] : pressTop(); for (const s of top) out.push(s);
  if (!local) for (const s of pressKvote().concat(pressJul())) out.push(s);
  for (const s of pressBygde()) if (!local || near(s)) out.push(s);
  const day = Math.floor(S.t / 1440);
  // a partner's advertisement (M8, F4; docs/planer/butikker-og-sponsorer.md): one in each day's paper at the most, on the front page,
  // marked «Annonse» (mfl. § 3), from the sponsors' data (core/09l-sponsor.js spOf('press', 'kystposten')); never a push, never unread
  if (!local && typeof spOf === 'function'){ const A = spOf('press', 'kystposten'), D = A && A.data;
    if (D && D.h && D.text) out.push({key:'ad' + day + '_' + A.id, t:Math.min(day * 1440 + 7 * 60, S.t), kind:'annonse', x:null, y:null, me:false, big:false, img:null,
      h:[String(D.h).slice(0, 90), String(D.h_en || D.h).slice(0, 90)], ing:[String(D.text).slice(0, 400), String(D.text_en || D.text).slice(0, 400)], body:[], ad:{name:A.sponsor.name, url:spUrl(A.sponsor.site), pl:A.id}}); }
  if (!local) for (let dd = day; dd >= Math.max(0, day - 6); dd--) for (const sp of pressRecords(dd)){ const s = pressPrice(sp, dd); if (s) out.push(s); }
  for (let dd = day; dd >= Math.max(0, day - 6); dd--) newsForDay(dd).forEach((a, i) => { if (!kvNorsk() && (a.nat || NYTT_NO.test(a.h.no))) return;   // (the quota and regulation news is Norway's, and so is the year)
    if (top.length && /^Ukas toppfisker/.test(a.h.no)) return;   // the shared leaderboard's, not the local fleet's
    if (!!a.nat === !local || (!local && dd === day && !a.nat && i < 2))
    out.push({key:'g' + dd + '_' + i + (local ? 'L' : 'N'), t:Math.min(dd * 1440 + 6 * 60, S.t), kind:'gen', me:false, big:false, img:a.img != null ? {foto:a.img} : null, h:[a.h.no, a.h.en], ing:[a.b.no, a.b.en], body:[]}); });
  return out.sort((a, b) => Math.floor(b.t / 1440) - Math.floor(a.t / 1440) || (b.kind !== 'gen') - (a.kind !== 'gen') || b.t - a.t);
}
// what newsForDay tells of the year by the month and by Norway's own map of the grounds, by its headline (as «Ukas toppfisker» above): it is
// Norway's, and another coast's paper leaves it out. The weather, the prices, the poor grounds, the groundings and the landings are every coast's
const NYTT_NO = /^(Skreia |Travle dager på mottakene|Rognkjeksen |Midnattssol |Fellesferie |Seien står tett|Hysa biter|Silda er |Hvalen er |Mørketid |Fergesambandet |Sesongen for |Finnsnes-skipper )/;
// unread: stories newer than when the paper was last opened (the day's general news counts once a day)
function pressUnread(){ const P = pressState(); return pressList(false).concat(pressList(true)).filter((s, i, a) => s.kind !== 'gen' && s.kind !== 'annonse' && s.t > P.seen && a.findIndex(x => x.key === s.key) === i).length; }
function pressSeen(){ pressState().seen = S.t; }
