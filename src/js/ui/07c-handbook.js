// ===== Håndboka: chapters 2–6 of the on-boarding as drips, and the app that keeps every tip (docs/onboarding.md 3–4, Jonas 09–10.10.2026) =====
// A drip is one tip, shown the first time something happens after the first trip: the guide's own box, pointing at the button when
// there is one, with «Skjønner» and «Jeg kan dette» (which puts the rest of its chapter to rest). Nothing stops the game, one drip
// at a time and at least a minute and a half between them, never in the first trip, in a window, in the book, in the jig game or in
// a room. What was skipped or never came stays in the Håndboka app with a dot, and «Vis meg» shows it again, pointing. A game that
// has landed five times when the book arrives has every chapter at rest from the start (the app has them all; nothing drips over an
// old hand). S.hb = {seen:{id:t}, skip:{ch:1}, cur, at}. Each drip sends hb {id, how} to the cloud (seen or skip), for the funnel.
const HB_CH = [[2, 'Tur 2 og 3', 'Trips 2 and 3'], [3, 'Kvelden og natta', 'The evening and the night'], [4, 'Rutinen', 'The routine'], [5, 'Utstyr og båt', 'Gear and boat'], [6, 'Sosialt og økonomi', 'Social and money'], [7, 'Økonomien', 'The money']];
const HB_GAP = 90000;   // real ms between two drips
function hbState(){
  if (!S.hb){ S.hb = {seen:{}, skip:{}, cur:null, at:0}; if ((S.landN || 0) >= 5) for (const [c] of HB_CH) S.hb.skip[c] = 1; }
  return S.hb;
}
const hbL = (no, en) => S.lang === 'no' ? no : en;
const hbPort = () => S.boat.status === 'port';
const hbSea = () => ['sailing', 'fishing', 'idle'].includes(S.boat.status);
const hbLand = () => S.landN || 0;
const hbTry = f => { try { return !!f(); } catch (e){ return false; } };
// at a place that offers this (core/06c-steder.js portServices): 'mottak', 'butikk', 'verft'; Father's naust is a home
const hbSvc = k => hbTry(() => hbPort() && berthKind(S.boat) !== 'naust' && portServices(portById(S.boat.port), berthKind(S.boat))[k]);
const hbDock = ids => inPlot() ? to3d() : {el:vis([].concat(ids).map(k => '#dock [data-dk=' + k + ']'))};
// the nearest rorbu from the sea, as a sentence (15-energy.js rorbuTip; nothing in port, where the dock's «Hvil» is the answer)
let HB_RB = {t:-1, v:['', '']};   // (once a game minute: the handbook's search reads the text for every key)
const hbRb = () => { if (HB_RB.t === S.t) return HB_RB.v; let r = null; if (!hbPort()) try { r = rorbuTip(S.boat.pos); } catch (e){ r = null; } const l = r ? rorbuLine(r) : null; HB_RB = {t:S.t, v:l ? [' ' + l[0], ' ' + l[1]] : ['', '']}; return HB_RB.v; };
// the tips: id, chapter, a short name, the text, when it drips (first time true), and where it points while shown
const HB = [
  // 2: trips 2 and 3, the same day
  // what the first trip used to teach on the way home and at the plant (Onboarding 2, O4): each drips when it matters. The ice first: the
  // task the first trip leaves open (the first fill is on the plant, S.iceFree)
  {id:'is', ch:2, t:['Is før turen', 'Ice before the trip'], when:() => hbPort() && hbLand() >= 1 && S.boat.ice < 50 && hbSvc('mottak'), show:() => dockApp('marked', 'is', 'is', '#drawerBody [data-pa=shop][data-k=ice][data-fill]'),
    get no(){ return 'Is holder fisken fersk og gir bedre pris. Fyll iskassa før du går ut: Mottak, så Is.' + (S.iceFree ? ' Den første fyllingen tar mottaket.' : ''); }, get en(){ return 'Ice keeps the fish fresh and gets a better price. Fill the ice box before you go out: Plant, then Ice.' + (S.iceFree ? ' The plant covers the first fill.' : ''); }},
  {id:'bok', ch:2, t:['Dekksdagboka', 'The deck log'], when:() => hbLand() >= 1 && !hbSea(), show:() => ({el:vis('#logbook')}),
    no:'Dekksdagboka: det som skjer om bord, føres her av seg selv: seilingen og driften dag for dag under Dagbok, og sluttseddelen for hver levering under Salg.', en:'The deck log: what happens aboard is written here by itself: the sailing and the work day by day under Log, and the landing note for each delivery under Sales.'},
  {id:'status', ch:2, t:['Statusboksen', 'The status box'], when:() => hbLand() >= 1 && hbSea(), show:() => ({el:vis('#hud')}),
    no:'Statusboksen: klokka og dagen, hva båten gjør, pengene, drivstoffet, lasten og energien din. Et trykk på stripa viser hele boksen, og «?» i den forklarer alt som står der.', en:'The status box: the clock and the day, what the boat is doing, your money, the fuel, the hold and your energy. A tap on the strip shows the whole box, and «?» in it explains all that stands there.'},
  {id:'beh', ch:2, t:['Om bord', 'Aboard'], when:() => hbPort() && hbLand() >= 1, show:() => hbDock('beh'),
    no:'Om bord: lasterommet, isen, drivstoffet, redskapet og mannskapet. Her ser du hva du har med deg før du går ut.', en:'Aboard: the hold, the ice, the diesel, the gear and the crew. Here you see what you have with you before you go out.'},
  {id:'rute', ch:2, t:['Egen rute', 'Your own route'], when:() => inPlot() && hbPort() && !S.plan && hbLand() >= 1 && !(S.tutDone && hbLand() === 1),
    no:'Velg et punkt i sjøen. Trykk på rutepunktet og legg inn fisketid hvis båten skal fiske der. Uten fisketid seiler den bare. Autonav finner leia for deg.',
    en:'Choose a point at sea. Tap the waypoint and set a fishing time to fish there. With no fishing time, the boat just sails. Autonav finds the way for you.'},
  {id:'guide', ch:2, t:['Fiskeguiden', 'The fish guide'], when:() => hbLand() >= 1 && (hbSea() || hbPort()), show:() => phoneApp('guide'),
    no:'Fiskeguiden viser hvor hver art står, på hvilket dyp og når på året. Se i den før du velger felt.', en:'The fish guide shows where each species stands, at what depth and when in the year. Look there before you choose a ground.'},
  // the luck, out of the first trip (Onboarding 2, O3, V1 A): the first time the boat fishes after the first landing
  {id:'lykke', ch:2, t:['Fiskelykke og haill', 'Luck and haill'], when:() => hbLand() >= 1 && S.boat.status === 'fishing', show:() => phoneApp('haill'),
    no:'Hvor mye som biter, kommer an på hvor tett fisken står, redskapet, været, årstida og fiskelykka. Fiskerne langs kysten har alltid hatt troen på haill, lykke på havet. En haill gir mer fiskelykke en stund, og den ser du i Haill-appen.',
    en:'How much bites depends on how dense the fish stand, the gear, the weather, the season and your luck. Fishermen along the coast have always believed in haill, luck at sea. A haill gives more luck for a while, and you find it in the Luck app.'},
  {id:'ekko', ch:2, t:['Ekkoloddet', 'The echo sounder'], when:() => inPlot() && hbSea(), show:() => ({el:vis('#heatBox [data-hm]')}),
    no:'Ekkoloddet viser fisken under båten. Trykk på arten for å bytte hva det leter etter.', en:'The echo sounder shows the fish under the boat. Tap the species to change what it looks for.'},
  {id:'tide', ch:2, t:['Flo og fjære', 'The tide'], when:() => inPlot() && hbLand() >= 1, show:() => ({el:vis('#ecTide')}),
    no:'Flo og fjære står her, for stedet båten er. Grunne sund og fjæra ved kaia følger tidevannet.', en:'The tide stands here, for where the boat is. Shallow sounds and the shore by the quay follow it.'},
  {id:'regler', ch:2, t:['Kan jeg fiske her?', 'May I fish here?'], when:() => hbSea() && hbLand() >= 2, show:() => phoneApp('regler'),
    no:'«Kan jeg fiske her?» i Regler-appen svarer for stedet båten er: fjordlinjer, stengte felt og minstemål, med kilden.', en:'«May I fish here?» in the Rules app answers for where the boat is: fjord lines, closed areas and minimum sizes, with the source.'},
  {id:'sesong', ch:2, t:['Sesongen', 'The season'], when:() => hbLand() >= 2, show:() => phoneApp('sesong'),
    no:'Sesong-appen forteller hva som skjer på kysten nå, og når skreien kommer.', en:'The Season app tells what is happening on the coast now, and when the skrei comes.'},
  {id:'post', ch:2, t:['Kystposten', 'The Coast Post'], when:() => hbLand() >= 1 && hbTry(() => pressUnread() > 0), show:() => phoneApp('post'),
    no:'Kystposten kommer med saker fra hele kysten: rekordpriser, de største landingene og årets første skrei.', en:'The Coast Post brings stories from the whole coast: record prices, the biggest landings and the first skrei of the year.'},
  // the first trip landed round (core/13-work.js catchGut): the first time the jigging stops for the knife, what gutting is and gives
  {id:'sloy', ch:2, t:['Sløying', 'Gutting'], when:() => hbLand() >= 1 && !!S.boat.deckStop && deckPending() > 0.5, show:() => hbDock(['deckgo', 'deckstop']),
    no:'Nå sløyer du selv. Første tur leverte du rund fisk, og mottaket sløyde den. Sløyd om bord får du betalt for lever og rogn, og hyse og sei slipper sløyetrekket. Alene stopper fisket når bløggekaret er fullt, til fisken er sløyd. Med en mann til om bord sløyer han mens du fisker.', en:'Now you gut the catch yourself. On the first trip you landed it round, and the plant gutted it. Gutted aboard, you are paid for the liver and the roe, and haddock and saithe avoid the gutting charge. Alone, fishing stops when the bleeding tub is full, until the fish are gutted. With one more hand aboard, he guts while you fish.'},
  {id:'meld', ch:2, t:['Meldinger', 'Messages'], when:() => hbLand() >= 1 && S.msgs.length > 0, show:() => phoneApp('meld'),
    no:'Meldinger fra mottaket, Salgslaget og folk langs kysten havner her.', en:'Messages from the plant, the sales organisation and people along the coast land here.'},
  // 3: the evening and the night
  {id:'mannskap', ch:3, t:['Mannskap', 'Crew'], when:() => hbLand() >= 1 && !S.crew.length && BOAT.crewMax > 0 && (deckPending() > tubCap() * 0.5 || hbLand() >= 2), show:() => dockApp('bygd', 'mannskap', 'bors', null),
    no:'Fisken hoper seg opp på dekk? Med en mann til går sløyinga dobbelt så fort. Mannskap får lott, en del av fangsten, så det koster ingenting før du leverer. Se Bygd, så Ansett.', en:'Fish piling up on deck? With one more hand the gutting goes twice as fast. The crew gets a share of the catch, so it costs nothing until you land. See Village, then Hire.'},
  // (Mannskapsstyring S1: the questions from the crew are answered on top of Om bord › Mannskap og drift, or with «Svar» on the message)
  {id:'mspm', ch:3, t:['Spørsmål fra mannskapet', 'Questions from the crew'], when:() => typeof crewAskOpen === 'function' && crewAskOpen(), show:() => hbDock('beh'),
    no:'Noen i mannskapet spør om noe: et ærend, et spørsmål fra lærlingen eller en krangel. Trykk Svar på meldingen, eller se øverst under Om bord, Mannskap og drift. Prikken på Om bord står til det er besvart.', en:'Someone in the crew is asking: an errand, a question from the apprentice or a quarrel. Tap Answer on the message, or see the top of Aboard, Crew and plan. The dot on Aboard stays until it is answered.'},
  // (Mannskapsstyring S4: the orders, the first time two of the crew are aboard)
  {id:'msord', ch:3, t:['Gi mannskapet ordre', 'Orders to the crew'], when:() => hbLand() >= 1 && crewAboard().filter(c => !c.anon).length >= 2, show:() => hbDock('beh'),
    no:'Mannskapet fordeler arbeidet selv, men du kan sette hver enkelt til en jobb. Trykk «Jobb: Auto» på kortet under Om bord, Mannskap og drift. «Hvil» sender en sliten til køya, og «Alle på auto» tar ordrene bort igjen.', en:'The crew share the work out by themselves, but you can set each one to a job. Tap «Job: Auto» on the card under Aboard, Crew and plan. «Rest» sends a tired one to the bunk, and «All on auto» takes the orders away again.'},
  {id:'vaer', ch:3, t:['Været', 'The weather'], when:() => hbLand() >= 1 && hbTry(() => hsAt(S.boat.pos, S.t / 60) > (VESSELS[S.boat.type] || VESSELS.skiff).risk[0] * 0.8), show:() => phoneApp('vaer'),
    no:'Sjøen øker. Vær-appen har varselet for to døgn, farget etter hva båten din tåler. Blir det rødt, snur båten av seg selv eller blir liggende ved kai.', en:'The sea is building. The Weather app has the forecast for two days, coloured for what your boat can take. When it turns red, the boat turns back on her own or stays at the quay.'},
  {id:'redning', ch:3, t:['Redning', 'Rescue'], when:() => S.boat.status === 'engine', show:() => phoneApp('redning'),
    no:'Motoren har stoppet. Starter den ikke igjen, eller går du på grunn, ber du om hjelp i Redning-appen. Første gang er gratis.', en:'The engine has stopped. If it does not start again, or you run aground, you ask for help in the Rescue app. The first time is free.'},
  {id:'lekk', ch:3, t:['Vann i båten', 'Water in the boat'], when:() => hbTry(() => !!(S.boat.dmg && (S.boat.dmg.A > 0 || S.boat.dmg.w > 0))),
    no:'Skroget er skadet og tar inn vann. Lensepumpa går av seg selv. Står det «Lekkasje» gult på stripa, holder pumpa unna: gå til nærmeste verft og få skroget reparert. Står det «Vann i båten» rødt med minutter igjen, klarer ikke pumpa det: trykk «Verft ›» eller ring redningsskøyta i Redning-appen. Blir motorrommet fullt, stopper motoren, og mannskapet ringer skøyta selv. Fangsten beholdes.', en:'The hull is damaged and taking in water. The bilge pump runs by itself. A yellow «Leak» on the strip means the pump keeps up: make for the nearest yard and have the hull mended. A red «Water in the boat» with minutes left means it cannot: tap «Yard ›» or call the rescue boat in the Rescue app. If the engine room fills, the engine stops and the crew call the boat themselves. The catch is kept.'},
  // man overboard (Ø11.6, core/14b-sikkerhet.js): after the first near miss or fall; the drill, and the sources (FOR-2013-11-22-1404 §§ 43 and 63, sjøloven § 475)
  {id:'mob', ch:3, t:['Mann over bord', 'Man overboard'], when:() => hbTry(() => (S.mobs || []).length > 0),
    no:'Går noen over bord, trykk MOB med én gang, så kartplotteren har stedet, og kast livbøya. Hold øye med personen, snu med Williamson-svingen (60° ut, så hardt over den andre veien og tilbake i eget kjølvann) eller med «Autonav: MOB», stopp til lo og la båten drive ned på personen. Innen 30 m (lina på bøya) tar du personen opp med leideren akter, eller med løftestroppen når kreftene er borte; de største båtene setter ut MOB-båten. Vesten holder personen oppe, men kald sjø tar kreftene fort: ved 5 °C rundt en halvtime. Kilde: forskrift om fiskefartøy under 15 meter § 43 (livbøyene) og § 63 (leideren akter), sjøloven § 475 (meldeplikten).',
    en:'If someone goes over the side, press MOB at once so the plotter has the place, and throw the lifebuoy. Keep your eyes on the person, turn with the Williamson turn (60° out, then hard over the other way and back in your own wake) or with «Autonav: MOB», stop to windward and let the boat drift down onto the person. Within 30 m (the buoy\'s line) you take the person up the ladder aft, or with the lifting sling when their strength is gone; the largest boats launch the rescue boat. The life jacket keeps the person up, but cold sea takes the strength fast: at 5 °C about half an hour. Source: the regulation on fishing vessels under 15 metres § 43 (the lifebuoys) and § 63 (the ladder aft), the Maritime Code § 475 (the duty to report).'},
  // (Ø11.8: the fixed limit in the harbours, V4 A; the duty of care and the bathing places, FOR-2021-04-19-1214 §§ 2 and 3, read on
  // Lovdata 11.11.2026; the cardinal marks, IALA region A)
  {id:'fart', ch:3, t:['Fart og merker', 'Speed and marks'], when:() => hbLand() >= 2 && hbSea() && hbTry(() => !!fartAt(S.boat.pos, S.t / 60) || (S.farv || []).length > 0),
    no:'Der Kystverket har satt en fartsgrense (mest langs Sørlandet og i Oslofjorden, men også i Bergen, Stavanger, Molde, Bodø og Harstad, noen steder bare om sommeren), gjelder den. Ellers er grensa 5 knop i havnene, innen en halv kilometer fra kaia. Autonav holder grensa selv; styrer du selv, sier statuslinja fra når du går for fort, og en passering godt over grensa står i dagboka og på Sikkerhet-kortet. Ingen bøter. Overalt gjelder aktsomhetsregelen: farten skal avpasses etter sikten og farvannet, så bølgene dine ikke skader folk, båter og kaier, og aldri over 5 knop nærmere enn 50 meter fra der folk bader. Kardinalmerkene (gule og svarte) sier hvor det er trygt: nord for et nordmerke, øst for et østmerke, sør for et sørmerke og vest for et vestmerke. Kilde: forskrift om statlige fartsgrenser på sjøen og Kystverkets kartdata over dem (NLOD 2.0), forskrift om fartsgrenser på sjøen § 2 (aktsomheten) og § 3 (badeplassene), IALA region A.',
    en:'Where the Coastal Administration has set a speed limit (mostly along the south coast and in the Oslo fjord, but also in Bergen, Stavanger, Molde, Bodø and Harstad, some places only in summer), that one holds. Elsewhere the limit is 5 knots in the harbours, within half a kilometre of the quay. Autonav keeps the limit itself; when you steer yourself, the status line tells you when you go too fast, and a passage well over the limit goes into the log and onto the Safety card. No fines. Everywhere the duty of care holds: the speed is to suit the visibility and the waters, so that your wash harms neither people, boats nor quays, and never over 5 knots closer than 50 metres to where people bathe. The cardinal marks (yellow and black) name the safe side: north of a north mark, east of an east mark, south of a south mark and west of a west mark. Source: the regulation on state speed limits at sea and the Coastal Administration map data of them (NLOD 2.0), the regulation on speed limits at sea § 2 (the duty of care) and § 3 (the bathing places), IALA region A.'},
  // (also at sea, Ø8b M1 06.11.2026: on a boat without bunks the player must know before the night that there is no sleep aboard; the
  // text is the boat's, and at sea the bunk's button or nothing to point at)
  {id:'energi', ch:3, t:['Hvile', 'Rest'], when:() => typeof S.energy === 'number' && S.energy < 45 && (hbPort() || hbSea()), show:() => hbPort() || restWhere(S.boat) ? hbDock('rest') : null,
    get no(){ return 'Du er trøtt. ' + (bunks(S.boat) ? 'Båten har køyer: gå ned i køya til ankers, eller til sjøs når noen av mannskapet har vakta. Ved kai sover du i køya, i naustet eller på en rorbu.' : 'Båten har ingen køyer, så du sover i land: i naustet i hjemhavna eller på en rorbu.' + hbRb()[0]) + ' En trøtt skipper jobber saktere og døser på vakt.'; },
    get en(){ return 'You are tired. ' + (bunks(S.boat) ? 'The boat has bunks: go down to the bunk at anchor, or at sea when someone of the crew has the watch. At the quay you sleep in the bunk, the boathouse or a rorbu.' : 'The boat has no bunks, so you sleep ashore: in the boathouse in your home harbour or at a rorbu.' + hbRb()[1]) + ' A tired skipper works slower and dozes on watch.'; }},
  {id:'kulde', ch:3, t:['Kulda', 'The cold'], when:() => hbSea() && hbTry(() => airTemp(S.t / 60, S.boat.pos) < 0),
    no:'Kalde og våte hender fisker dårligere, mest i vind: juksa og trekket går saktere, og kulda står i statusboksen. Klær fra utstyrsbutikken hjelper.', en:'Cold, wet hands fish worse, most in a wind: the jig and the hauling go slower, and the cold stands in the status box. Clothing from the tackle shop helps.'},
  {id:'diesel', ch:3, t:['Diesel', 'Diesel'], when:() => S.boat.fuel < 0.3 * ((typeof BOAT !== 'undefined' && (BOAT.fuel || BOAT.tank)) || 60),
    no:'Tanken er under en tredel. Diesel fylles på bunkerskaia ved mottak og verft, under Bunkers i menyen. Tom tank, og båten driver.', en:'The tank is under a third. Diesel is filled at the bunker quay at plants and yards, under Bunkers in the menu. An empty tank, and the boat drifts.'},
  {id:'rorbu', ch:3, t:['Rorbua', 'The rorbu'], when:() => hbPort() && hbTry(() => portById(S.boat.port).rorbu && dist(S.boat.pos, portById(S.home || HOME0).p) > 30), show:() => hbDock('rest'),
    no:'Langt hjemmefra kan du leie rorbu for natta: hvil der, så ligger båten trygt ved kaia til i morgen.', en:'Far from home you can rent a rorbu for the night: rest there, and the boat lies safe at the quay until morning.'},
  // 4: the routine, after the third landing
  {id:'drift', ch:4, t:['Driftsplanen', 'The operations plan'], when:() => hbLand() >= 3 && S.crew.length > 0, show:() => phoneApp('drift'),
    no:'Driftsplanen står under Om bord › Mannskap og drift, og Driftsplan i telefonen åpner den samme. Den lar båten fiske, levere og hvile på egen hånd, også når spillet er lukket. Du velger to ting: et sted, en ring du setter med ett trykk i kartplotteren, og et redskap fra det som er om bord. Trykk Start, så finner planen resten selv: hjem, mottak, vær og rytme. Den kan startes fra hvor som helst. Uten deg om bord trenger den en skipper og en styrmann.', en:'The operations plan is under Aboard › Crew and plan, and Operations plan on the phone opens the same. It lets the boat fish, land and rest on her own, also while the game is closed. You choose two things: a place, a ring you set with one tap on the chart plotter, and a gear from what is aboard. Tap Start, and the plan finds the rest itself: the home, the plant, the weather and the rhythm. It can be started from anywhere. Without you aboard it needs a skipper and a mate.'},
  {id:'topp', ch:4, t:['Topplista', 'The leaderboard'], when:() => hbLand() >= 1 && hbPort(),   // right after the first landing (Onboarding 2, O4: the others on the coast)
 show:() => phoneApp('salg'),
    no:'Toppliste viser de beste langs hele kysten: kilo og kroner denne uka, totalt siden start og fartstid. Prisene i dag og det du har levert, står i Kvote.', en:'Leaderboard shows the best along the whole coast: kilos and kroner this week, the total since the start and sea time. Today’s prices and what you have landed are in Kvote.'},
  {id:'merker', ch:4, t:['Milepæler', 'Milestones'], when:() => hbLand() >= 3, show:() => phoneApp('merker'),
    no:'Milepæler samler alt du har oppnådd, og hvert merke gir en gave fra noen på kysten.', en:'Milestones gather everything you have achieved, and each badge gives a gift from someone on the coast.'},
  // the level and your own skills (RANK1, docs/planer/rank1.md, 16.11.2026)
  {id:'niva', ch:4, t:['Nivå og ferdigheter', 'Level and skills'], when:() => hbLand() >= 3, show:() => phoneApp('merker'),
    no:'Fartstida er nivået ditt: hvert år er et nivå. Du har egne ferdigheter i juksa, line, garn, teiner, sløying, ising og krabbesortering, og de vokser med jobben du gjør om bord, opp til et tak som stiger med årene. Erfaringen din leser ekkoloddet når driftsplanen søker med deg om bord. Se Milepæler › Merker.',
    en:'Your sea time is your level: each year is a level. You have skills of your own in jigging, longline, nets, pots, gutting, icing and crab sorting, and they grow with the work you do aboard, up to a ceiling that rises with the years. Your experience reads the echo sounder when the plan searches with you aboard. See Milestones › Badges.'},
  {id:'tilbake', ch:4, t:['Si fra', 'Speak up'], when:() => hbLand() >= 3, show:() => phoneApp('tilbake'),
    no:'Noe rart? Si fra i Tilbakemelding, det er lov å være ærlig. Nyttige meldinger takkes med en haill.', en:'Something odd? Say so in Feedback; honesty is welcome. Useful reports are thanked with a luck.'},
  {id:'patch', ch:4, t:['Patchnotes', 'Patch notes'], when:() => hbLand() >= 4, show:() => phoneApp('patch'),
    no:'Patchnotes forteller hva som er nytt i spillet. Prikken på appen betyr at noe er kommet.', en:'Patch notes tell what is new in the game. The dot on the app means something has arrived.'},
  // 5: gear and boat, the first week
  {id:'oppdrag', ch:5, t:['Oppdrag', 'Orders'], when:() => (hbLand() >= 4 && hbTry(() => ordState().offers.length > 0)) || hbTry(() => S.turer.board.some(m => m.first) || S.turer.act.some(m => m.first)), show:() => phoneApp('ordl'),
    no:'Oppdragstavla: turer med god betaling ut fra der du er. Det første ligger klart: litt post til nabohavna, uten hast. Lang tur, god lønn. Med trim går båten fortere, så turen tar kortere tid.', en:'The order board: well-paid trips from where you are. The first lies ready: a little mail for the next harbour, no hurry. Long trip, good pay. With tuning the boat goes faster, so the trip takes less time.'},
  {id:'kystvakt', ch:5, t:['Kystvakta', 'The coast guard'], when:() => hbTry(() => S.kv && S.kv.n > 0), show:() => phoneApp('regler'),
    no:'Kystvakta kom langs siden. Den spør om det Regler-appen alt kan si deg: redskapen i sjøen, fangsten om bord og reglene der du er. Se «Kan jeg fiske her?» før du setter, så er kontrollen bare en hilsen. Papirene i Kvote-appen viser kontrollene.', en:'The coast guard came alongside. She asks what the Rules app can already tell you: the gear in the sea, the catch aboard and the rules where you are. Check «Can I fish here?» before you set, and the inspection is only a greeting. The papers in the Quota app show the inspections.'},
  {id:'butikk', ch:5, t:['Utstyrsbutikken', 'The tackle shop'], when:() => hbSvc('butikk'), show:() => hbDock(['butikk', 'fiskeutstyr']),
    no:'Utstyrsbutikken: line, garn og teiner trenger hver sin haler, og kroker, blåser og agn hører til redskapet. Det som ikke passer båten, kan du ikke kjøpe.', en:'The tackle shop: lines, nets and pots each need their hauler, and hooks, floats and bait belong to the gear. What does not fit the boat cannot be bought.'},
  {id:'nett', ch:5, t:['Nettet', 'The Net'], when:() => hbLand() >= 2 && !hbSvc('butikk'), show:() => phoneApp('nett'),
    no:'Nettet på telefonen har nettbutikken til utstyrsbutikkene langs kysten. Bestill det du trenger hvor du er, så ligger det klart i butikken du velger. Du betaler og får det montert når du henter.', en:'The Net on the phone has the web shop of the tackle shops along the coast. Order what you need wherever you are, and it is ready at the shop you choose. You pay and have it fitted when you fetch it.'},
  {id:'verft', ch:5, t:['Verftet', 'The yard'], when:() => hbSvc('verft'), show:() => hbDock(['vedlikehold', 'oppgr', 'batmarked']),
    no:'Verftet: vedlikehold, begroing på skroget, maling og større båter. Jobbene tar ekte tid, og båten ligger der imens.', en:'The yard: maintenance, fouling on the hull, paint and bigger boats. The jobs take real time, and the boat lies there meanwhile.'},
  {id:'neste', ch:5, t:['Neste båt', 'The next boat'], when:() => S.cash >= 150000, show:() => phoneApp('fartoy'),
    no:'Neste båt: Båthandelen på verftet viser hva du har råd til, og hva som følger med av lasterom, køyer og mannskap.', en:'The next boat: the boat dealer at the yard shows what you can afford, and what comes with it in hold, bunks and crew.'},
  // 6: social and money
  {id:'venner', ch:6, t:['Venner', 'Friends'], when:() => hbLand() >= 3 && typeof isGuest === 'function' && !isGuest(), show:() => phoneApp('folk'),
    no:'Venner: del fiskeposisjoner og fangstmerker, og se hvor de er på kysten.', en:'Friends: share fishing positions and catch marks, and see where they are on the coast.'},
  {id:'ais', ch:6, t:['Andre båter', 'Other boats'], when:() => hbLand() >= 4 && hbSea(),
    no:'Båtene rundt deg i kartplotteren er ekte spillere og kystflåten. Trykk på en for å se hvem det er.', en:'The boats around you in the chart plotter are real players and the coastal fleet. Tap one to see who it is.'},
  {id:'pub', ch:6, t:['Puben', 'The pub'], when:() => hbPort() && !!document.querySelector('#dock [data-dk=pub]'), show:() => hbDock('pub'),
    no:'På puben treffer du folk, kjentmannen selger rapporten sin, og du kan spandere en runde på mannskapet.', en:'At the pub you meet people, the old hand sells his report, and you can stand the crew a round.'},
  {id:'rederi', ch:6, t:['Rederiet', 'The company'], when:() => S.cash >= 50000 && hbLand() >= 4, show:() => phoneApp('rederi'),
    no:'Rederi-appen: hele flåten på én skjerm, med papirene og årets regnskap. Den åpnes når du har mannskap, flere båter eller et AS. Over 50 000 kr i omsetning blir du enkeltpersonforetak med MVA.', en:'The Company app: the whole fleet on one screen, with the papers and the year\'s accounts. It opens when you have crew, more vessels or a company. Past NOK 50,000 in turnover you become a sole proprietorship with VAT.'},
  {id:'kvote', ch:6, t:['Kvoten', 'The quota'], when:() => hbLand() >= 4, show:() => phoneApp('kvote'),
    no:'Kvote: appen viser torskekvoten din i år og hvor mye som er igjen. Uten kvoterett fisker du på felleskvoten for småbåter (åpen gruppe), der båten har et tak.', en:'Quota: the app shows your cod quota this year and how much is left. Without a quota right you fish on the small boats\' shared quota (the open group), where the boat has a cap.'},
  // (steg 152, K4) the quota, each the first time it matters: half of it used, something aboard that would be confiscated, the stop
  // announced, and blad B reached. In the plain words of RM_TERMS (core/03l-room.js), the trade's own in brackets
  {id:'kvhalv', ch:6, t:['Halve torskekvoten', 'Half the cod quota'], when:() => hbSea() && hbTry(() => { const r = rmCod(); return r && r.kind === 'open' && isFinite(r.limit) && (r.used + r.aboard) / r.limit >= RM.half; }), show:() => ({el:vis('#hud')}),
    no:'Du har brukt halvparten av torskekvoten for i år. Statusboksen viser den fra nå: det som er levert, det som er om bord, og hvor mye som er igjen.', en:'You have used half of this year\'s cod quota. The status box shows it from now on: what is landed, what is aboard, and how much is left.'},
  {id:'kvover', ch:6, t:['Over kvoten', 'Over the quota'], when:() => hbSea() && hbTry(() => { const r = rmCod(); return r && r.conf > 0.5; }), show:() => ({el:vis('#hud')}),
    no:'Noe av torsken om bord er over kvoten. Den får du bare 20 % av verdien for når du leverer (den blir inndratt). Fisk heller hyse, sei eller noe annet resten av turen.', en:'Some of the cod aboard is over the quota. For that you get only 20% of its value when you land it (it is confiscated). Fish haddock, saithe or something else for the rest of the trip.'},
  {id:'kvstopp', ch:6, t:['Fisket på taket stoppes', 'The fishing on the cap stops'], when:() => hbLand() >= 2 && hbTry(() => { const H = S.t / 60, sd = codStopDoy(yearH(H)); return access() === 'open' && sd != null && doyH(H) <= sd + 7; }), show:() => phoneApp('kvote'),   // (from the notice to a week after the stop, for the boat on the shared quota: never months later)
    no:'Småbåtene har snart fisket felleskvoten, og Fiskeridirektoratet stopper fisket på taket (maksimalkvoten). Etter stoppen har du bare det du har uansett (garantert kvote). Kvote-appen viser datoen.', en:'The small boats have nearly fished the shared quota, and the Directorate stops the fishing on the cap (the maximum quota). After the stop you have only what you have in any case (the guaranteed quota). The Quota app shows the date.'},
  {id:'egenkvote', ch:6, t:['Egen kvote', 'A quota of your own'], when:() => bladB() && !S.fleet.some(v => vget(v, 'lic')) && hbLand() >= 3, show:() => phoneApp('kvote'),
    no:'Du er yrkesfisker (blad B) og kan kjøpe en båt med kvoterett (hjemmel). Da får båten egen kvote (lukket gruppe): den er mye større, den er din hele året, og båten kan fiske på den uten at du er om bord. Verftet selger dem under «Med kvoterett».', en:'You are a professional fisher (blad B) and can buy a boat with a quota right. Then the boat has a quota of its own (the closed group): it is much larger, it is yours all year, and the boat may fish on it without you aboard. The yard sells them under «With a quota right».'},
  // 7: the money (Økonomi 2, Ø5, Jonas 27.10.2026: «legg gjerne til en økonomi-del i håndboka-appen»), each the first time it happens
  {id:'okseddel', ch:7, t:['Sluttseddelen', 'The landing note'], when:() => hbLand() >= 1 && !!(S.lastSale && S.lastSale.tk),
    no:'Sluttseddelen: fangstverdien, så Fiskesalgslagets trekk (rundt 4 %: lagsavgift, pensjon, produktavgift, forskning og ressursavgift). Det som er igjen, er ditt, minus mannskapets lott.', en:'The landing note: the catch value, then the sales organisation\'s levies (about 4 %: its levy, pension, product, research and resource levies). What is left is yours, less the crew\'s shares.'},
  {id:'oklott', ch:7, t:['Lotten', 'The shares'], when:() => !!(S.lastSale && S.lastSale.ls && S.lastSale.ls.per && S.lastSale.ls.per.length),
    no:'Lotten: fra netto trekkes turens felleskostnader: drivstoff, is, agn og egning, havneavgift, juksautstyr og tapt redskap. Det som er igjen, delingsfangsten, deles mellom båten og mannskapet etter oppgjørsavtalene i Fiskarforbundet: etter fisket, båtens lengde og hvor mange som er om bord, og på juksa etter antall juksamaskiner. En mann har 1 lott, en lærling 40–75 %. Din egen lott og båtens del blir i kassa, og rederiet betaler skippertillegget når du er i land.', en:'The shares: the trip\'s common costs come off the net: fuel, ice, bait and baiting, harbour dues, jig tackle and gear lost. What is left, the shared catch, is split between the boat and the crew by the settlement agreements of Fiskarforbundet: by the fishery, the length and how many are aboard, and on the jig by the jigging machines. A hand has 1 share, an apprentice 40-75 %. Your own share and the boat\'s part stay in the cash box, and the company pays the skipper\'s extra while you are ashore.'},
  {id:'okmva', ch:7, t:['MVA', 'VAT'], when:() => !!S.mva,
    no:'MVA: når salget har passert 50 000 kr på tolv måneder, er fisket et enkeltpersonforetak i Merverdiavgiftsregisteret. Fiskesalgslaget legger 11,11 % MVA på oppgjøret, og du betaler den samme summen videre til staten. Den står på sluttseddelen, men koster deg ingenting.', en:'VAT: once the sales pass NOK 50,000 in twelve months, the fishing is a sole proprietorship in the VAT register. The sales organisation adds 11.11 % VAT to the settlement, and you pass the same sum on to the state. It stands on the note, but costs you nothing.'},
  {id:'okskatt', ch:7, t:['Skatten', 'The tax'], when:() => hbTry(() => taxOwed() > 0), show:() => hbDock('bank'),
    no:'Skatten: som enkeltpersonforetak er overskuddet din inntekt. Forskuddsskatten betales 15. mars, juni, september og desember, og skatteoppgjøret kommer i juni året etter. Med minst 130 dager på fiske får du fiskerfradrag: 30 % av overskuddet, høyst 160 000 kr. Hver dag du selv er ute med båten, teller.', en:'The tax: as a sole proprietor the profit is your income. The advance tax is paid 15 March, June, September and December, and the settlement comes in June the year after. With at least 130 days fishing you get the fisherman\'s deduction: 30 % of the profit, at most NOK 160,000. Every day you are out in the boat yourself counts.'},
  {id:'okskattekonto', ch:7, t:['Skattekontoen', 'The tax account'], when:() => !!(S.bank && S.bank.skatt >= 1), show:() => hbDock('bank'),
    no:'Skattekontoen: etter hver levering setter banken av det skatten på årets overskudd blir. Terminene betales derfra først, så skatten aldri kommer som en overraskelse. Du kan velge en fast prosent i stedet.', en:'The tax account: after each landing the bank sets aside what the tax on the year\'s profit comes to. The terms are paid from it first, so the tax never comes as a surprise. You can pick a fixed share instead.'},
  {id:'okspare', ch:7, t:['Sparekontoen', 'The savings account'], when:() => hbLand() >= 6, show:() => hbDock('bank'),
    no:'Sparekontoen gir 3,5 % rente, og pengene der regnes som egenkapital når du kjøper neste båt. Du kan spare en fast del av hver levering.', en:'The savings account pays 3.5 % interest, and the money there counts as equity when you buy the next boat. You can save a fixed part of each landing.'},
  {id:'okkk', ch:7, t:['Kassekreditten', 'The overdraft'], when:() => S.cash < 0, show:() => hbDock('bank'),
    no:'Kassekreditten: med ' + BANK.kkFsY + ' års fartstid (eller som AS) kan kontoen gå i minus inntil rammen, 10 % av flåtens verdi og minst 20 000 kr, men det koster 10 % rente. Over rammen, eller i minus uten kassekreditt, kan du ikke kjøpe noe.', en:'The overdraft: with ' + BANK.kkFsY + ' years of sea time (or as a limited company) the account can go below zero to the limit, 10 % of the fleet\'s value and at least NOK 20,000, but it costs 10 % interest. Over the limit, or below zero with no overdraft, nothing can be bought.'},
  {id:'okregnskap', ch:7, t:['Regnskapet', 'The accounts'], when:() => hbLand() >= 5, show:() => hbDock('bank'),
    no:'Regnskapet i banken viser året: inntekter og kostnader per post, avskrivningen på båtene, resultatet før og etter skatt, og pengene som går utenom resultatet, som lån, avdrag og båtkjøp.', en:'The accounts in the bank show the year: income and costs by kind, the depreciation of the vessels, the result before and after tax, and the money outside the result, such as loans, instalments and vessels bought.'},
  {id:'okas', ch:7, t:['ENK eller AS', 'ENK or AS'], when:() => hbTry(() => S.form !== 'AS' && S.tx && txProfit(S.t / 60) > 500000), show:() => hbDock('bank'),
    no:'ENK eller AS: et aksjeselskap betaler 22 % av overskuddet, og alt blir i selskapet. Som ENK blir personskatten høyere enn det når overskuddet vokser. Skattekortet i banken regner ut begge.', en:'ENK or AS: a limited company pays 22 % of the profit, and it all stays in the company. As ENK the personal tax rises above that as the profit grows. The tax card in the bank reckons both.'}];
// VHF talk (steg 209, ui/10y-vhf.js; out for everyone 10.12.2026): it drips once the boat she follows has a VHF and she has landed once
HB.push({id:'vhftale', ch:6, t:['VHF-tale', 'VHF talk'], when:() => hbLand() >= 1 && !!(S.equip && S.equip.vhf), show:() => ({el:vis('#vhfBtn')}),
  no:'VHF-tale (med konto, fra 13 år): snakk med andre båter. Trykk på VHF-knappen over telefonen, slå på talen og velg kanal: 16, 06, 72 og 77 når båter innen 20–30 nautiske mil, lagets kanal når fiskarlaget langs hele kysten. Hold PTT mens du snakker, høyst 30 sekunder om gangen. Under «Lytt også på» lytter du på en kanal til (16 går foran), og volumet står over kanalene i panelet. Ved navnet til den som snakker kan du dempe, blokkere eller rapportere med ett eller to trykk; det samme under «Hørt nylig» i panelet. Uten VHF på båten kjøpes den i utstyrsbutikken.',
  en:'VHF talk (with an account, from 13): talk with other boats. Tap the VHF button above the phone, turn the talk on and pick a channel: 16, 06, 72 and 77 reach boats within 20–30 nautical miles, the club’s channel reaches the fishing club along the whole coast. Hold PTT while you talk, 30 seconds at the most. Under «Also listen on» you listen on one more channel (16 comes first), and the volume is above the channels in the panel. By the name of the one talking you can mute, block or report with one or two taps; the same under «Heard lately» in the panel. A boat without a VHF gets one at the tackle shop.'});
const hbById = id => HB.find(t => t.id === id);
// the drip to show now: the one under way, else the first whose moment has come
function hbPick(){
  const H = hbState();
  if (H.cur){ const t = hbById(H.cur); if (t && (!H.seen[t.id] || H.force)) return t; H.cur = null; H.force = 0; }
  if (Date.now() - (H.at || 0) < HB_GAP) return null;
  const t = HB.find(x => !H.seen[x.id] && !H.skip[x.ch] && hbTry(x.when)); if (!t) return null;
  H.cur = t.id; H.at = Date.now(); return t;
}
function hbEv(id, how){ if (typeof cloudEv === 'function') cloudEv('hb', {id, how}); }
function hbDone(id){ const H = hbState(); if (!H.seen[id]) hbEv(id, 'seen'); H.seen[id] = S.t || 1; H.cur = null; H.force = 0; H.at = Date.now(); save(); }
function hbSkip(ch, id){ const H = hbState(); H.skip[ch] = 1; if (id){ H.seen[id] = S.t || 1; hbEv(id, 'skip'); } H.cur = null; H.force = 0; H.at = Date.now(); save(); }
// the tips whose moment has come and that have not been seen: the dot on the app
function hbReady(){ const H = hbState(); return HB.filter(x => !H.seen[x.id] && !H.skip[x.ch] && hbTry(x.when)).length; }
// the drip's box, drawn by the guide's code (tipPlace in 07b-first-trip.js); true when something is shown
// ---------- what the phone shows (Onboarding 2, O5, V7 A, 27.10.2026) ----------
// The first trip shows only what it uses; after it each app comes out, marked «ny», when its drip comes (or its chapter is put to rest), and
// from the third landing everything is out, so nobody is kept from anything for long. S.apps: {id:'ny' | 1}; a game from before has none
// and sees everything as it did
const APP_ALWAYS = ['vaer', 'meld', 'redning', 'handbok', 'tilbake', 'innst', 'admin'];
const HB_APP = {nett:'nett', guide:'guide', lykke:'kaiboden', regler:'regler', kystvakt:'regler', sesong:'sesong', post:'post', meld:'meld', drift:'drift', topp:'salg', merker:'merker', patch:'patch', oppdrag:'ordl', venner:'folk', rederi:'rederi', kvote:'kvote', vaer:'vaer', redning:'redning'};
// Jonas 16.11.2026, before the launch: «Gi tilgang til alle apper fra start»: every app is on the phone from the first minute (APPS_ALL);
// the handbook's tips still mark an app «ny» when they first point at it. false gives the staggered start back
const APPS_ALL = true;
function appShown(id){
  if (APPS_ALL || !S.apps || APP_ALWAYS.includes(id) || S.apps[id]) return true;
  // Venner is out as soon as the player is registered (Tony 06.11.2026: a friend request came with «Svar i Venner-appen», and the app was
  // not on the phone before the third landing); a guest sees it with the rest from the third landing
  if (id === 'folk' && !tutOn() && typeof isGuest === 'function' && !isGuest()) return true;
  return !tutOn() && hbLand() >= 3;
}
function appUnlock(id){ if (id && S.apps && !S.apps[id]) S.apps[id] = 'ny'; }
const appNew = id => !!(S.apps && S.apps[id] === 'ny');
function appSeen(id){ if (S.apps && S.apps[id] === 'ny') S.apps[id] = 1; }
// After the guided hour, offer the same +1 as the route editor, once, at the selected
// end of the route. This is a choice while editing, never an automatic change or departure.
function hbFishingPoint(){
  if (!inPlot() || !hbPort() || S.plan || S.ops?.on || S.draftDep || !S.draft.length) return null;
  if (LEIA_BUSY || LEIA_ARM || RDRAG || SETM || $('wpChip') || PHONE.isOpen() || !$('modal').hidden) return null;
  const w = S.draft[S.draft.length - 1];
  if (w.auto || S.draft.some(p => p.port || p.act || p.anchor || p.fish) || S.turer?.act?.length) return null;
  if (!(S.boat.gear || S.equip?.jukse > 0) || !vesselJigs() || !rigJig() || holdLoad() >= capHold() - 0.01) return null;
  if (!RU.ok || !Number.isFinite(w.x) || !Number.isFinite(w.y) || !mapReadyAt(w, 0)) return null;   // (past the detailed tiles the national chart answers, and nothing is waited for)
  if (isLandUI(w) || ruWpMsg({...w, fish:1})) return null;
  return w;
}
function hbRouteChoice(w){
  const {x,y} = w, i = S.draft.length - 1;
  function choose(fish){
    // A waypoint can move or be replaced while the tip is up. Recheck the rule and the job too.
    const H = hbState();
    if (H.seen.rute || H.skip[2] || H.force || hbLand() !== 1 || tutOn()) return;
    if (S.draft[i] !== w || w.x !== x || w.y !== y || hbFishingPoint() !== w) return;
    if (fish) doAct({dataset:{act:'fp', i}});
    hbDone('rute');
  }
  const T0 = {nodim:true, okText:['Fisk her i 1 t', 'Fish here for 1 h'], alt:['Bare seil', 'Just sail'],
    okAct:() => choose(true), altAct:() => choose(false)};
  // Point at the actual waypoint, unless the player has panned it off the chart.
  const p = mapToClient(w), el = document.elementFromPoint(p.x, p.y);
  if (el && (el === svg || svg.contains(el))) T0.map = {p:w, r:0};
  tutCur = {st:{id:'hb:rute', ok:true}, T0};
  for (const b of [$('tipOk'), $('tipAlt')]) if (!b.style.minHeight) b.style.minHeight = '48px';
  tipPlace(hbL('Vil du fiske på siste punkt? Én time i spillet tar ti minutter.', 'Fish at the last waypoint? One game hour takes ten minutes.'), T0, {ok:true});
  return true;
}
function hbUpdate(){
  if (typeof NOTUT !== 'undefined' && NOTUT && !/hb/.test(location.hash)) return false;   // #hb turns tips on for hbtest
  if (typeof NAUST3D !== 'undefined' && NAUST3D.isOpen()) return false;
  if (typeof PUB3D !== 'undefined' && PUB3D.isOpen && PUB3D.isOpen()) return false;
  // Leave the newly funded goal readable: no new tip over the front page. A tip requested in the handbook still takes priority, and one
  // already up goes on, its ring moving from the phone button to the app.
  if (S.tutDone && hbLand() === 1 && !S.hb?.force){
    if (PHONE.isOpen() && PHONE.app === 'home' && !S.hb?.cur) return false;
    if (!S.hb?.skip[2] && !S.hb?.seen.rute){
      const w = hbFishingPoint(); if (w) return hbRouteChoice(w);
    }
  }
  const t = hbPick(); if (!t) return false;
  if ($('tipOk').style.minHeight === '48px') $('tipAlt').style.minHeight = $('tipOk').style.minHeight = '';
  appUnlock(HB_APP[t.id]);   // its app comes out with it (O5)
  let T0 = {}; if (t.show){ try { T0 = t.show() || {}; } catch (e){ T0 = {}; } }
  if (PHONE.isOpen() && T0.el && !T0.el.closest('#phone')) T0 = {el:vis('#phone .ph-nav [data-pa=close]'), no:'Lukk telefonen først.', en:'Close the phone first.'};
  const txt = T0.no ? hbL(T0.no, T0.en) : hbL(t.no, t.en);
  T0 = Object.assign({}, T0, {nodim:true, okAct:() => hbDone(t.id), alt:[hbL('Jeg kan dette', 'I know this'), 'I know this'], altAct:() => hbSkip(t.ch, t.id)});
  tutCur = {st:{id:'hb:' + t.id, ok:true}, T0};
  tipPlace(txt, T0, {ok:!T0.no});   // an instruction on the way (close the phone first) has no «Skjønner»
  return true;
}
// the app (OV2, 14.12.2026, docs/planer/handbok-oppslagsverk.md): a front page with «Vanlige spørsmål» and the subjects, the pages
// (ui/07d-oppslag.js), one search over everything the game explains, and the drips as a part of their own, «Tips underveis»: every tip
// by chapter, a dot by what is not seen, «Vis meg» (points again), and the chapter's drips on or off, as before (S.hb is the same)
const HBUI = (() => {
  // what is shown (not saved): the search; a page (with the pages it was opened from, for the way back); one tip opened from an item
  // card's «Mer» (ui/05a-itemcard.js); and the part of the app: null the front page, 'tips', or 'emne:<subject>'
  let q = '', side = null, sideQ = false, vis = null, venter = false, tomT = 0, tomQ = null;   // sideQ: a page opened from a menu's «?» (ui/07e-hjelpknapp.js HJQ.apne, Magnus' steg 244): ‹ goes back to that menu; 'lukk' when opened from outside the phone (a «Hvorfor?» in the chart, a toast or the drawer, OV5): ‹ closes the phone
  const stabel = [], svart = {}, tomSendt = new Set();
  const esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const opp = (no, en) => '<button class="hb-up" data-pa="hball" data-up>‹ ' + esc(hbL(no, en)) + '</button>';
  const oh = (no, en) => '<div class="hb-oh"><b>' + esc(hbL(no, en)) + '</b></div>';
  const tipKort = (t, H) => '<div class="ph-card hb-t' + (H.seen[t.id] ? ' seen' : '') + '" id="hb-' + t.id + '"><h4>' + (H.seen[t.id] ? '' : '<span class="hb-dot"></span>') + esc(hbL(t.t[0], t.t[1])) + '</h4><p>' + esc(hbL(t.no, t.en)) + '</p>' +
    (t.show ? '<button class="ph-btn" data-pa="hbshow" data-id="' + t.id + '">' + esc(hbL('Vis meg', 'Show me')) + '</button>' : '') + '</div>';
  // «Tips underveis»: the drips, chapter by chapter, as the app had them before OV2
  function tips(){
    const H = hbState(), n = Object.keys(H.seen).length, all = HB.length, h = [opp('Håndboka', 'The handbook'), '<p class="ph-note">' + esc(hbL('Alt veiledningen har å si etter første tur, kapittel for kapittel. Tipsene kommer av seg selv første gang noe skjer; her kan du lese dem igjen og la dem peke.', 'Everything the guide has to say after the first trip, chapter by chapter. The tips come by themselves the first time something happens; here you can read them again and let them point.')) + ' ' + n + ' / ' + all + '</p>'];
    for (const [c, no, en] of HB_CH){
      const T = HB.filter(t => t.ch === c); if (!T.length) continue;
      const s = T.filter(t => H.seen[t.id]).length;
      h.push('<div class="hb-ch"><b>' + esc(hbL(no, en)) + ' <small>' + s + ' / ' + T.length + '</small>' + '</b>' + '<button class="ph-btn sm" data-pa="hbskip" data-ch="' + c + '">' + (H.skip[c] ? esc(hbL('Vis tipsene', 'Show the tips')) : esc(hbL('Jeg kan dette', 'I know this'))) + '</button>' + '</div>');
      for (const t of T) h.push(tipKort(t, H));
    }
    return h.join('');
  }
  // the front page: the common questions, the subjects, and the tips
  function forside(){
    const H = hbState(), n = HB.filter(t => !H.seen[t.id]).length;
    return (OPPSLAG.klar() ? oh('Vanlige spørsmål', 'Common questions') + OPPSLAG.vanlige() + oh('Emner', 'Subjects') + OPPSLAG.emner() : OPPSLAG.venter()) +
      '<button class="hb-s hb-e" data-pa="hbtips"><span>' + esc(hbL('Tips underveis', 'Tips along the way')) + '<span class="hb-und">' + esc(hbL('Veiledningens tips fra turene, med «Vis meg»', 'The guide\'s tips from the trips, with «Show me»')) + '</span></span><small>' + (n ? n + ' ' + esc(hbL('ikke lest', 'not read')) : esc(hbL('alle lest', 'all read'))) + '</small></button>';
  }
  // the hits of a search: the pages, the other places in the game, the tips; or none, with the way to ask us
  function treff(){
    const r = OPPSLAG.sok(q), H = hbState(), h = [];
    if (r.sider.length) h.push(oh('Oppslag', 'Reference') + r.sider.map(x => OPPSLAG.sideRad(OPPSLAG.side(x.d.id))).join(''));
    if (r.andre.length) h.push(oh('Andre steder i spillet', 'Elsewhere in the game') + r.andre.map(x => OPPSLAG.andreRad(x.d)).join(''));
    if (r.tips.length) h.push(oh('Tips underveis', 'Tips along the way') + r.tips.map(x => tipKort(hbById(x.d.id), H)).join(''));
    if (!OPPSLAG.klar()) h.unshift(OPPSLAG.venter());
    // (counted once a search, when the player has stopped writing: a search no page answers, OV7 shows it; n is the number of pages
    // that matched it at all, 0 for none. No page answers it when none has more than half the words of the search: the kontroll 14.12.2026
    // found that one word in common with a page, or a hit elsewhere, made nearly every question «answered»)
    // (the timer is set once a search text, not again each time the phone is drawn: the clock draws it often enough that it never ran
    // out; and not before the pages are here, so a search that stood while they came is counted when they have come)
    const qq = q.trim();
    if (OPPSLAG.klar() && qq !== tomQ){ clearTimeout(tomT); tomQ = qq; if (qq.length >= 3 && r.ubesvart) tomT = setTimeout(() => { tomQ = null; const k = qq.toLowerCase(); if (q.trim() !== qq || tomSendt.has(k)) return; tomSendt.add(k); if (typeof cloudEv === 'function') try { cloudEv('hbq', {q:qq.slice(0, 60), n:r.sider.length}); } catch (e){} }, 2000); }
    if (!r.tom) return h.join('') + (r.ubesvart && qq.length >= 3 && OPPSLAG.klar() ? '<div class="hb-svarb"><span>' + esc(hbL('Fant du ikke svaret?', 'Did not find the answer?')) + '</span><button class="ph-btn sm" data-pa="hbsend">' + esc(hbL('Send spørsmålet', 'Send the question')) + '</button></div>' : '');
    return h.join('') + '<div class="ph-card hb-tom"><p>' + esc(hbL('Ingen treff på «' + qq + '».', 'Nothing found for «' + qq + '».')) + '</p><p class="ph-note">' + esc(hbL('Send spørsmålet til oss, så ser vi hva Håndboka mangler.', 'Send us the question, and we will see what the handbook is missing.')) + '</p>' +
      '<button class="ph-btn" data-pa="hbsend">' + esc(hbL('Send spørsmålet', 'Send the question')) + '</button></div>';
  }
  function list(){
    // the reference pages: fetched the first time the app is opened (asked for once, however often the list is drawn meanwhile)
    if (!OPPSLAG.klar() && !OPPSLAG.feilet() && !venter){ venter = true; OPPSLAG.hent().then(() => { venter = false; if (typeof PHONE !== 'undefined' && PHONE.isOpen() && PHONE.app === 'handbok') PHONE.render(); }); }
    if (side && OPPSLAG.side(side)) return (sideQ && !stabel.length ? '<button class="hb-up" data-pa="' + (sideQ === 'lukk' ? 'close" data-up="1' : 'back') + '">‹ ' + esc(hbL('Tilbake', 'Back')) + '</button>' : opp(stabel.length ? 'Tilbake' : 'Håndboka', stabel.length ? 'Back' : 'The handbook')) + OPPSLAG.html(side, svart[side]);
    if (q.trim()) return treff();
    if (vis === 'tips') return tips();
    if (vis && OPPSLAG.EMNE[vis.slice(5)]){ const k = vis.slice(5); return opp('Håndboka', 'The handbook') + '<div class="hb-oh"><b>' + esc(OPPSLAG.emneNavn(k)) + '</b></div>' + (OPPSLAG.klar() ? OPPSLAG.emneSider(k) : OPPSLAG.venter()); }
    return forside();
  }
  function page(){
    return '<div class="ph-c hb"><input id="hbQ" type="search" placeholder="' + esc(hbL('Søk: skriv spørsmålet ditt', 'Search: type your question')) + '" value="' + esc(q) + '" autocomplete="off" enterkeyhint="search"><div class="hb-list">' + list() + '</div></div>';
  }
  // «Vis meg»: close the phone and let the tip point until «Skjønner»
  function show(id){ const H = hbState(); if (!hbById(id)) return; H.cur = id; H.force = 1; H.at = 0; PHONE.show(false); tutUpdate(); }
  function toggle(ch){ const H = hbState(); if (H.skip[ch]) delete H.skip[ch]; else H.skip[ch] = 1; H.at = Date.now(); save(); }
  // a page opened (from the list, a hit, «Se også» or a link in a text): the page it was opened from is the way back
  function aapne(id){ if (side && side !== id) stabel.push(side); side = id; if (typeof cloudEv === 'function') try { cloudEv('hbs', {id:String(id)}); } catch (e){} }
  // ‹: a page goes back to the page before it or to the list it was opened from; the tips or a subject go back to the front page
  function opp1(){ if (side){ side = stabel.pop() || null; if (!side) sideQ = false; } else vis = null; }
  // «Fant du svaret?»: once a page a session
  function svar(id, ja){ if (svart[id]) return; svart[id] = ja ? 'ja' : 'nei'; if (typeof cloudEv === 'function') try { cloudEv('hbsvar', {id:String(id), ja:!!ja}); } catch (e){} }
  return {page, list, show, toggle, aapne, opp:opp1, svar, set q(v){ q = v || ''; side = null; stabel.length = 0; }, get q(){ return q; },
    set side(v){ side = v || null; sideQ = false; stabel.length = 0; }, get side(){ return side; }, set sideQ(v){ sideQ = v === 'lukk' ? v : !!v; }, get sideQ(){ return sideQ; }, set vis(v){ vis = v || null; side = null; stabel.length = 0; }, get vis(){ return vis; }};
})();
