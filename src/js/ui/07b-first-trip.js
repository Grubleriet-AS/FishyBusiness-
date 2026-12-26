// ---------- «Første tur»: the guided first trip every new player goes through ----------
// A new game, also after a reset, starts with S.tut = {v:2, m:{}, catch:true, pAt}: the milestones reached (m, game minute), whether
// the first catch is still guaranteed (core: fish(), risk(), the jig game), and when the player last got further (real ms). It cannot be
// skipped (Jonas 05.10.2026: «Spillere skal ikke kunne hoppe over tutorial»; the skip button after 20 minutes without progress is gone). The step shown is the first one not yet done, and «done» is read from
// the game state as well as the milestones, so the guide survives reloads and surprises. Saves from before it are not sent through.
// While it runs, a dimmed layer with a hole and a pulsing ring shows where to tap (z-index 61–62, over the phone), with the tip above.
const tutOn = () => !!(S.tut && S.tut.v === 2);
const tutNew = () => ({v:2, m:{}, catch:true, pAt:Date.now(), t0:Date.now(), T:S && S.tutT ? {...S.tutT} : {}, ...(S && S.tutStart ? S.tutStart : {})});   // a start along the coast brings its patch and plant (ui/08c-start.js)
const tutField = () => tutFieldAt();   // Gisundet nord, or near a start along the coast (core: the skrei patch while the catch is guaranteed)
// where the first catch is landed: Botnhamn from Vangshamn (and the old Finnsnes start), the start's own plant elsewhere (ui/08c-start.js); the field's name for the tips
const tutLand = () => (S.tut && S.tut.land) || 'botnhamn', tutLandN = () => (portById(tutLand()) || {name:'Botnhamn'}).name;
// where the patch is, in words: what the start gave («utenfor <havn>», ui/08c-start.js chooseStart, every start along the coast and Senja's
// too); a game without it (from before the starts) gets the fishing ground the patch lies on, else «utenfor» the home harbour (Ø14 F3:
// no longer «ved Gisundet nord», one of Senja's six names of the game's own)
const TUT_AT = {k:'', v:null};
function tutAt(){
  if (S.tut && S.tut.f && S.tut.f.at) return S.tut.f.at;
  const p = tutFieldAt().p, k = p.x + ',' + p.y + ',' + (typeof FELTW !== 'undefined' ? FELTW.key : 0) + ',' + (S.home || ''); if (TUT_AT.k === k) return TUT_AT.v;
  const fg = feltNameAt(p, 0), hp = portById(S.home || HOME0) || portById(S.boat.port);
  TUT_AT.k = k; return TUT_AT.v = fg && fg.on ? feltPa(fg.n) : {no:'utenfor ' + (hp ? hp.name : 'havna'), en:'off ' + (hp ? hp.name : 'the harbour')};
}
const tutHome = () => portById(S.home || HOME0) || PORTS[0];
// a step done (the guide's funnel, docs/onboarding.md point 6): the real seconds it took since the step before go to the cloud as
// tut_step; a step settled by a later one (settle) took no time of its own
function tutEv(k, settle){ if (typeof cloudEv !== 'function') return; const s = settle ? 0 : Math.round((Date.now() - (S.tut.pAt || Date.now())) / 1000), r = S.tut.reg || null; cloudEv('tut_step', settle ? {id:k, s:0, settled:true, r} : {id:k, s:Math.max(0, Math.min(s, 86400)), r}); }
// the time to the first fish (Onboarding 2, O0, docs/planer/onboarding-2.md): the real seconds between two moments of the opening
// (S.tut.T: take, the letter's «Ta over»; pick, «Start her»; map, the start's map in), null where one is missing (a game begun before)
const tutSec = (a, b) => a && b && b >= a ? Math.min(Math.round((b - a) / 1000), 86400) : null;
// once: how long the start's map and the naust took after the place was picked (naust null without the room: no 3D, given up)
function tutLoadEv(room){ if (S.tut.m.loadEv) return; S.tut.m.loadEv = 1; if (typeof cloudEv !== 'function') return; const T = S.tut.T || {}, now = Date.now();
  cloudEv('tut_load', {r:S.tut.reg || null, home:S.home || null, letter:tutSec(T.take, T.pick), map:tutSec(T.pick, T.map), naust:room ? tutSec(T.pick, now) : null}); }
// once: the first fish aboard, the real seconds from the letter's «Ta over» (s) and from taking over the boat (sBoat)
function tutFishEv(){ if (S.tut.m.fish1) return; S.tut.m.fish1 = S.t || 1; if (typeof cloudEv !== 'function') return; const T = S.tut.T || {}, now = Date.now();
  cloudEv('tut_fish', {r:S.tut.reg || null, home:S.home || null, s:tutSec(T.take, now), sBoat:tutSec(S.tut.t0, now)}); }
function tutMark(k){ if (!tutOn() || S.tut.m[k]) return; tutEv(k); S.tut.m[k] = S.t || 1; S.tut.pAt = Date.now(); save(); }
function tutSettle(k){ if (S.tut.m[k]) return; tutEv(k, true); S.tut.m[k] = S.t || 1; }
// free the first time: the ice (the first fill, up to 150 kg, on the plant after the first landing) and one luxury luck. The hand jig is
// mounted from the start (Jonas 07.10.2026); there is no ice on the first fishing
// (the first trip is short and the catch guaranteed), the plant teaches it after the first landing
const tutFree = k => k === 'ice' ? (tutOn() && !S.tut.m.free_ice) || !!S.iceFree : k !== 'haill' && tutOn() && !S.tut.m['free_' + k];   // (no free luck in the first trip any more, O3; the first ice waits for trip 2, O4)
// the waypoint inside the ring at Gisundet nord, in the draft or the plan
function tutFieldWp(list){ const g = tutField(); return (list || []).findIndex(w => !w.port && dist(w, g.p) <= g.r); }
const tutFieldFish = () => { const d = tutFieldWp(S.draft), p = S.plan ? tutFieldWp(S.plan.wps) : -1; return Math.max(d >= 0 ? S.draft[d].fish || 0 : 0, p >= 0 ? S.plan.wps[p].fish || 0 : 0); };
const vis = sel => { for (const s of [].concat(sel)){ const el = document.querySelector(s); if (el && el.offsetParent !== null && !el.hidden){ const r = el.getBoundingClientRect(); if (r.width && r.height) return el; } } return null; };
const inPlot = () => document.body.classList.contains('vplot');
// «Kast loss»: the route panel's button while it stands whole on the screen. With the panel shut on an upright phone it lies below the
// screen's edge, and the tip and its ring went with it (#935): then the chart's play button (#rPlay, routePlay) casts off the same way,
// and the words name it. The tip's own sentence follows (rest)
function tutCast(o, rest){ const p = vis('#panel .rbar [data-act=start]'), r = p && p.getBoundingClientRect(), el = r && r.top >= 0 && r.bottom <= innerHeight ? p : vis('#rPlay') || p, play = el && el.id === 'rPlay';
  return Object.assign({el, no:(play ? 'Trykk ▶ for å kaste loss.' : 'Trykk «Kast loss».') + (rest ? ' ' + rest[0] : ''), en:(play ? 'Tap ▶ to cast off.' : 'Tap «Cast off».') + (rest ? ' ' + rest[1] : '')}, o); }
const planEnds = id => !!(S.plan && S.plan.wps.length && S.plan.wps[S.plan.wps.length - 1].port === id);
const draftEnds = id => !!(S.draft.length && S.draft[S.draft.length - 1].port === id);
// open the phone: the button on the chart in 3D; from the plotter, back to 3D first
const phoneTarget = () => inPlot() ? {el:vis('#ecClose'), no:'Trykk «Lukk» for å gå tilbake til 3D først.', en:'Tap «Close» to go back to 3D first.'} : {el:vis(['#phoneFab', '#phoneBtn'])};
// open a page in the dock's drawer: the button, then the item in its fan (ui/10c-dock.js)
function dockApp(menu, item, page, inner){
  if (DOCK.page === page) return {el:inner ? vis(inner) : null, scroll:true};
  if (inPlot()) return {el:vis('#ecClose'), no:'Trykk «Lukk» for å gå tilbake til 3D først.', en:'Tap «Close» to go back to 3D first.'};
  return {el:DOCK.menuOpen === menu ? vis('#dockFan [data-dk=' + item + ']') : vis('#dock [data-dk=' + menu + ']')};
}
function phoneApp(app, inner){
  if (!PHONE.isOpen()) return phoneTarget();
  // (Haill and Trim are tabs of Kaiboden, ui/05-phone.js: the grid has Kaiboden, and inside it the tab is tapped)
  const kb = ['haill', 'trim', 'skip'].includes(app);
  if (PHONE.app !== app && kb && ['haill', 'trim', 'skip'].includes(PHONE.app)) return {el:vis('#phone .kb-tabs [data-a="' + app + '"]'), scroll:false};
  if (PHONE.app !== app) return {el:vis(PHONE.app === 'home' ? '#phone [data-a="' + (kb ? 'kaiboden' : app) + '"]' : ['#phone .ph-nav [data-pa=home]', '#phone .ph-nav [data-pa=back]']), scroll:PHONE.app === 'home'};
  return {el:inner ? vis(inner) : null, scroll:true};
}
// the naust (docs/onboarding.md B, Jonas 09.10.2026: «Starter inne i naustet med noen tekstlinjer»): the room opens of itself at the
// start, once its site is found (07c-naust.js, a few seconds after the map is in); three lines, one at a time, and «Gå ut» closes it.
// Without the room (no WebGL, the tests without 3D, the site not found within 25 s) the lines go by on their own
const naustOpen = () => typeof NAUST3D !== 'undefined' && NAUST3D.isOpen();
function tutNaustTry(){
  if (S.tut.m.naustOpened || S.tut.m.naustGaveUp) return;
  if (typeof NAUST3D === 'undefined' || Date.now() - (S.tut.t0 || 0) > 25000 || /no3d/.test(location.hash)){ S.tut.m.naustGaveUp = 1; tutLoadEv(false); return; }
  if (!(typeof NOTEBOOK !== 'undefined' && NOTEBOOK.atNaust()) || !NAUST3D.ready()) return;
  if (NAUST3D.open()){ S.tut.m.naustOpened = 1; tutLoadEv(true); } else { S.tut.m.naustGaveUp = 1; tutLoadEv(false); }
}
// out of the naust: the camera glides from the quay back to its place behind the boat (view3d.js intro), once
function tutIntroGo(){ if (S.tut.m.introGo) return; S.tut.m.introGo = 1; if (S.tut.m.naustOpened && typeof G3 !== 'undefined' && G3.intro && G3.isActive()) G3.intro(5); }
// the way out: the cameras are tried until the boat is at the grounds; in the chart plotter the 3D view comes first
const arrived = () => S.boat.status === 'fishing' || holdTotal() > 1;
const no3dv = () => typeof G3 === 'undefined' || !!G3.failWhy || !G3.isActive();
const to3d = () => inPlot() ? {el:vis('#ecClose'), noOk:true, no:'Trykk «Lukk» for å gå tilbake til 3D først.', en:'Tap «Close» to go back to 3D first.'} : null;
const TSTEPS = [
  // the naust in one line (Onboarding 2, O2, docs/planer/onboarding-2.md: the three lines were tapped away in a second or two each),
  // pointing at Father's cod on the wall
  {id:'n1', ok:true, done:() => false,
    tip:() => ({rect:() => naustOpen() ? NAUST3D.farRect() : null, no:'Fars naust, nå ditt. Torsken på veggen er hans, ' + fmt(FAR_REC.kg, 1) + ' kg. Den største du selv får av hver art, kommer til å henge under den.', en:'Father’s boathouse, yours now. The cod on the wall is his, ' + fmt(FAR_REC.kg, 1) + ' kg. The biggest you land of each species will hang below it.'})},
  {id:'nout', done:() => !naustOpen(),
    tip:() => ({el:vis('#naust3 [data-q=out]'), no:'Gå ut og se båten.', en:'Go out and see the boat.'})},
  {id:'intro', ok:true, done:() => false,
    tip:() => { tutIntroGo(); return {no:'Der ligger hun, fars gamle båt. Sliten, men hun flyter, og juksa ligger om bord.', en:'There she lies, Father’s old boat. Worn, but she floats, and the jig is aboard.'}; }},
  {id:'gps', done:() => inPlot() || !!S.plan || S.boat.status !== 'port',
    tip:() => PHONE.isOpen() ? {el:vis('#phone .ph-nav [data-pa=close]'), no:'Lukk telefonen. Nå skal du planlegge turen.', en:'Close the phone. Now you plan the trip.'} : DOCK.page ? {el:vis('#drawerClose'), no:'Lukk Fiskeutstyr. Nå skal du planlegge turen.', en:'Close the tackle shop. Now you plan the trip.'} : {el:vis('#miniPlot'), no:'Trykk på det lille kartet for å åpne kartplotteren.', en:'Tap the small chart to open the chart plotter.'}},
  {id:'route1', live:true, view:() => [tutHome().p, tutField().p], done:() => tutFieldWp(S.draft) >= 0 || (S.plan && tutFieldWp(S.plan.wps) >= 0) || S.boat.status === 'fishing',
    tip:() => { if (!inPlot()) return {el:vis('#miniPlot'), no:'Åpne kartplotteren igjen.', en:'Open the chart plotter again.'};
      const g = tutField();
      if (LEIA_ARM || LEIA_BUSY) return {map:{p:g.p, r:g.r}, no:'Trykk i kartet innenfor ringen ' + tutAt().no + '. Der står fisken nå.', en:'Tap the chart inside the ring ' + tutAt().en + '. That is where the fish are.'};
      return {el:vis('#rAuto'), no:'Fisken står ' + tutAt().no + '. Trykk «Autonav», og så i ringen der, så finner båten en trygg vei.', en:'The fish are ' + tutAt().en + '. Tap «Autonav», then inside the ring there, and the boat finds a safe way.'}; }},
  // the point in the ring gets its hour of fishing of itself (tutUpdate); this step only shows when that did not happen
  {id:'fish2', live:true, done:() => tutFieldFish() >= TUT_FISH_H || S.boat.status === 'fishing',
    tip:() => { const k = tutFieldWp(S.draft); if (k < 0) return {no:'Legg et punkt innenfor ringen igjen.', en:'Put a point inside the ring again.'};
      if (window.innerWidth <= 700) document.body.classList.add('drawer');
      return {el:vis('#panel .wpc[data-i="' + k + '"] [data-act=fp]'), scroll:true, no:'Gi punktet minst én time fisketid med +. Båten fisker der til tida er ute.', en:'Give the point at least an hour of fishing time with +. The boat fishes there until the time is up.'}; }},
  {id:'cast1', done:() => !!S.plan || ['unmooring', 'sailing', 'fishing'].includes(S.boat.status),
    tip:() => { const e = estimate();
      if (e.bad >= 0) return {el:vis(['#rUndo', '#panel [data-act=clear]']), no:'Etappe ' + legName(e.bad) + ' krysser land. Trykk angre, og bruk «Autonav», eller dra punktet ut på sjøen.', en:'Leg ' + legName(e.bad) + ' crosses land. Tap undo and use «Autonav», or drag the point out to sea.'};
      if (e.fuel > S.boat.fuel) return {el:vis('#panel [data-act=clear]'), no:'Turen bruker mer drivstoff enn du har. Gjør ruta kortere.', en:'The trip needs more fuel than you have. Make the route shorter.'};
      return tutCast({}, ['Båten kjører selv ut til feltet. Punktet har fått en time fisketid.', 'The boat runs out to the grounds on her own. The point has an hour of fishing time.']); }},
  // on the way out (Onboarding 2, O2, V4 A): one small tip that needs no answer, and goes by itself; the chip, the cinema and the bridge
  // are named in it, not taught step by step (the players who left, left here, 11.-13.10.2026)
  {id:'sail', done:() => arrived(),
    tip:() => ({el:vis('#hud .st.nx'), small:true, no:'Båten går selv ut til feltet ' + tutAt().no + '. «Neste» viser når hun er framme. Imens kan du trykke Kino, eller kameraknappen for å stå på broa.', en:'The boat runs out to the grounds ' + tutAt().en + ' on her own. «Next» shows when she gets there. Meanwhile you can tap Cinema, or the camera button to stand on the bridge.'})},
  // the luck (haill) is not in the first trip any more (Onboarding 2, O3, V1 A, 27.10.2026; Jonas 05.10.2026 had it just before the
  // first fishing): the guaranteed patch hid what it does, and the boat waited on the grounds for it before the first bite. It comes as a
  // drip after the first landing (07c-handbook.js), and the luxury luck stays the gift at the registration (CLAUDE.md)
  {id:'fish', done:() => S.tut.m.jigOn || (S.fsess && S.t - S.fsess.t0 >= 20) || (S.tut.m.cast1 && S.boat.status === 'idle' && holdTotal() > 1),
    tip:() => { if (S.boat.status !== 'fishing') return {no:'Båten er på vei ut. Den begynner å fiske når den er fremme.', en:'The boat is on her way out. She starts fishing when she gets there.', small:true};
      if (inPlot()) return {el:vis('#ecClose'), no:'Nå fisker juksa. Trykk «Lukk» for å se fisket i 3D.', en:'The jig is fishing now. Tap «Close» to watch in 3D.'};
      return {el:vis('#dock [data-act=jigg]'), no:'Nå fisker juksa for deg. Trykk «Jukse selv» for å jukse selv: når det napper, trykk «Rykk» mens nåla er midt på. Knappen blir rød når det napper, og midt på gir to fisk på kroken.', en:'The jig fishes for you now. Tap «Jig yourself» to take the line: when a fish bites, tap «Strike» while the needle is in the middle. The button turns red on a bite, and a strike in the middle puts two fish on the hooks.'}; }},
  {id:'deck', ok:true, done:() => false,
    tip:() => { if (holdTotal() > 0 && !S.tut.deckCam && G3.isActive()){ S.tut.deckCam = true; G3.lookDeck(); } return holdTotal() <= 0 ? {el:vis('#dock [data-act=jigg]'), small:true, noOk:true, no:'Rykk når det napper.', en:'Strike when it bites.'} : ({el:vis(['#hud .st.nx', '#hud']), no:'Fisken blør i bløggekaret idet den kommer over ripa, og legges rund i karene. Denne gangen leverer du den rund, og mottaket sløyer den. Godt bløgget fisk gir bedre pris.', en:'Each fish is bled in the bleeding tub as it comes over the rail, then goes into the tubs whole, ungutted. This time you land it like that, and the plant guts it. Well-bled fish fetches a better price.'}); }},
  // a full hold (Ø8b S0, V3 C, Jonas 06.11.2026: «brukeren skal jo selv få lov til å bestemme hvor lenge de ønsker å fiske før de leverer»):
  // the step is done when the fishing ends, whether the hold is full, the time is out or the player tapped «Stopp» (08-actions.js stopfish)
  // (or on the way in to the plant with the catch from a harbour the boat was towed to, tutAdrift: tilbakemelding #222)
  {id:'full', done:() => (S.boat.status === 'idle' && holdTotal() > 1 && !S.boat.fishUntil) || !!S.lastSale || (holdTotal() > 1 && planEnds(tutLand()) && S.boat.status !== 'port'),
    // the starting boat has no hold, only a white tub on deck (07f-kar.js, BOAT.kar): the text says what she has
    tip:() => { const n = BOAT.kar ? (BOAT.karN || 1) : 0, w = n > 1 ? ['fiskekarene er fulle', 'the fish tubs are full'] : n ? ['fiskekaret er fullt', 'the fish tub is full'] : ['lasterommet er fullt', 'the hold is full'];
      return {el:vis('#hud .st.nx'), no:'Båten fisker til ' + w[0] + '. Vil du levere før, trykker du «Stopp». Så går du til ' + tutLandN() + ' og leverer.', en:'The boat fishes until ' + w[1] + '. To land sooner, tap «Stop». Then you go to ' + tutLandN() + ' and land the catch.', small:true}; }},
  {id:'route2', live:true, view:() => [S.boat.pos, portById(tutLand()).p], done:() => draftEnds(tutLand()) || planEnds(tutLand()) || (S.boat.status === 'port' && S.boat.port === tutLand()),
    tip:() => { if (!inPlot()) return {el:vis('#miniPlot'), no:tutLand() !== tutHome().id ? 'God fangst! Åpne kartplotteren. ' + tutHome().name + ' har ikke fiskemottak, så fisken skal til ' + tutLandN() + '.' : 'God fangst! Åpne kartplotteren. Fisken skal inn til mottaket i ' + tutLandN() + '.', en:tutLand() !== tutHome().id ? 'A good catch! Open the chart plotter. ' + tutHome().name + ' has no fish plant, so the catch goes to ' + tutLandN() + '.' : 'A good catch! Open the chart plotter. The catch goes to the plant at ' + tutLandN() + '.'};
      if (LEIA_ARM || LEIA_BUSY) return {map:{p:portById(tutLand()).p, r:0.5}, no:'Trykk på ' + tutLandN() + ' i kartet.', en:'Tap ' + tutLandN() + ' on the chart.'};
      return {el:vis('#rAuto'), no:'Trykk «Autonav», og så på ' + tutLandN() + ' i kartet. Båten finner en trygg vei dit.', en:'Tap «Autonav», then ' + tutLandN() + ' on the chart. The boat finds a safe way there.'}; }},
  {id:'cast2', done:() => (planEnds(tutLand()) && S.boat.status !== 'idle') || (S.boat.status === 'port' && S.boat.port === tutLand()),
    tip:() => { const e = estimate(); if (e.bad >= 0) return {el:vis(['#rUndo', '#panel [data-act=clear]']), no:'Etappe ' + legName(e.bad) + ' krysser land. Trykk angre, og bruk «Autonav».', en:'Leg ' + legName(e.bad) + ' crosses land. Tap undo and use «Autonav».'};
      return tutCast({}); }},
  // the way home and the plant are lean (Onboarding 2, O4): the course list, the look round the game (status box, phone, weather, sales,
  // rules, rescue), the deck log, the ice, the inventory and the hand on the quay are drips now (07c-handbook.js), each when it matters
  {id:'land', done:() => !!S.boat.land || !!(S.lastSale && S.lastSale.port === tutLand()),
    tip:() => { if (!(S.boat.status === 'port' && S.boat.port === tutLand())) return {el:vis('#hud .st.nx'), no:'Båten er på vei til ' + tutLandN() + '.', en:'The boat is on her way to ' + tutLandN() + '.', small:true};
      if (inPlot()) return {el:vis('#ecClose'), no:'Fremme! Trykk «Lukk» og lever i 3D.', en:'Arrived! Tap «Close» and land the catch in 3D.'};
      return {...dockApp('marked', 'lever', 'lever', '#drawerBody [data-act=sell]'), no:'Fremme i ' + tutLandN() + '. Trykk Mottak, så Lever, og «Lever» for å levere fisken.', en:'Arrived at ' + tutLandN() + '. Tap Plant, then Land, and «Land» to land the catch.'}; }},
  // done of itself when there is no landing note here to show (the boat has left the plant), so the guide can never hang on it
  {id:'slip', ok:true, done:() => !S.boat.land && !(S.lastSale && S.lastSale.port === S.boat.port),
    tip:() => { if (S.boat.land) return {el:vis('#hud .st.nx'), no:'Kranen løfter fisken på land. Sluttseddelen kommer når lossingen er ferdig.', en:'The crane lifts the catch ashore. The landing note comes when the landing is done.', small:true, noOk:true};
      if (DOCK.page !== 'lever' || !vis('#drawerBody .slipt')) return {okText:['Vis sluttseddelen', 'Show the landing note'], okAct:() => { DOCK.open('lever'); setTimeout(() => { tutScrollSlip(); if (!vis('#drawerBody .slipt')) tutMark('slip'); }, 350); }, no:'Fisken er levert. Sluttseddelen viser hva du fikk betalt.', en:'The catch is landed. The landing note shows what you were paid.'};
      return {el:vis('#drawerBody .slipt'), no:'Her er prisen per kilo for hver størrelse og kvalitet, og innloggingsbonusen din. Hver dag du åpner spillet, gir 1 % mer på fisken.', en:'Here is the price per kilo for each size and grade, and your login bonus. Each day you open the game adds 1 % to the price of the fish.'}; }},
  // the register, at the first landing note (docs/onboarding.md F17, Jonas 09.10.2026): «skriv under seddelen i ditt navn»; a guest can
  // say later, and is asked again at the third landing as before (ui/10f-cloud.js)
  {id:'reg', done:() => typeof isGuest !== 'function' || !isGuest() || !!S.tut.m.regLater,
    tip:() => ({okText:['Registrer meg', 'Register'], okAct:() => { if (typeof guestAsk === 'function') guestAsk('tut'); }, alt:['Senere', 'Later'], altAct:() => tutMark('regLater'),
      no:'Sluttseddelen er skrevet på fars papirer. Skriv den i ditt navn: da døper du båten, alt følger deg på alle enheter, og en luksushaill ligger klar om bord.', en:'The landing note is still made out on Father’s papers. Sign up in your own name: you name the boat, your game follows you on every device, and a luxury luck is waiting aboard.'})},
  {id:'goal', ok:true, done:() => false,
    tip:() => { if (DOCK.page) DOCK.close();
      // one small task left open for the next time (Onboarding 2, O4, V5 A): the ice before trip 2, the first fill on the plant
      if (!(PHONE.isOpen() && PHONE.app === 'home')) return {okText:['Vis neste mål', 'Show the next goal'], okAct:() => PHONE.open('home'), no:'Godt levert! Nå er du din egen skipper. Før tur 2: fyll iskassa på mottaket (Mottak, så Is). Den første fyllingen tar mottaket. Feltet velger du selv.', en:'Good landing! Now you are your own skipper. Before trip 2, take on ice at the plant (Plant, then Ice): the first load is on the plant. You choose the grounds yourself.'};
      return {el:vis('#phone .ph-goal'), okText:['Ferdig', 'Done'], no:'Neste mål står her og øverst i Båthandel på verftet. Første mål er en juksamaskin: den fisker som to håndjukser. God tur!', en:'The next goal is here and at the top of the boat market at the yard. The first goal is a jigging machine: it fishes like two hand jigs. Good fishing!'}; }}
];
// adrift (Jonas 05.10.2026: «Båten stoppet midt i ruta og nå kommer jeg ingen vei fordi jeg er låst i tutorialen og kan ikke lage ny rute
// til botnhamn»): «Stopp» stops the route as well, and the guide waited for a boat that would never come. Lying still at sea without a
// route on the way out to the grounds ('out') or in to the plant ('in'), the guide leads to a new route there and «Kast loss», whatever
// step it is on, and lets the chart and the cast-off through.
function tutAdrift(){
  if (!tutOn()) return null; const b = S.boat, m = S.tut.m;
  // at Father's naust in the plant's own harbour with the catch (tilbakemelding #439): the naust has no plant, so the way goes on by water
  // to the plant's quay, as from a boat lying still
  if (m.cast2 && !m.land && b.status === 'port' && b.port === tutLand() && berthKind(b) === 'naust' && !S.plan && !b.land && !b.landQ && !b.shift) return 'in';
  // moored in another harbour after the first cast-off (tilbakemelding #222): towed to the nearest yard (core/05-vessels.js rescue), or
  // moved there by a start that found the route over land (ui/11-boot.js). The steps waited for the boat at sea, with the chart and
  // «Kast loss» shut; the way goes on from the quay, out to the grounds before the catch, in to the plant with it
  if (m.cast1 && !m.land && b.status === 'port' && b.port !== tutLand() && !S.plan && !b.land && !b.landQ && !b.shift) return holdTotal() > 1 ? 'in' : 'out';
  if (b.status !== 'idle' || S.plan || b.tutWait || b.land) return null;
  if (m.cast2 && !m.land) return 'in';
  if (m.cast1 && !m.luck && !m.haill && !m.fish && holdTotal() <= 1) return 'out';
  return null;
}
const tutDriftReady = d => d === 'in' ? draftEnds(tutLand()) : tutFieldFish() >= TUT_FISH_H && tutFieldWp(S.draft) >= 0;
function tutDriftTip(d){
  const into = d === 'in', where = into ? {no:'til ' + tutLandN(), en:'to ' + tutLandN()} : {no:'ut til feltet ' + tutAt().no, en:'out to the grounds ' + tutAt().en};
  const pn = S.boat.status === 'port' && S.boat.port !== tutLand() ? (portById(S.boat.port) || {name:''}).name : null;
  if (!inPlot() && pn != null) return {el:vis('#miniPlot'), noOk:true, no:'Båten ligger i ' + pn + '. Åpne kartplotteren og lag ruta ' + where.no + '.', en:'The boat lies at ' + pn + '. Open the chart plotter and make the route ' + where.en + '.'};
  if (!inPlot()) return S.boat.status === 'port' ? {el:vis('#miniPlot'), noOk:true, no:'Båten ligger ved naustet, og fisken leveres på mottakskaia. Åpne kartplotteren og lag ruta ' + where.no + '.', en:'The boat lies at the boathouse, and the catch is landed at the plant’s quay. Open the chart plotter and make the route ' + where.en + '.'}
    : {el:vis('#miniPlot'), noOk:true, no:'Båten ligger stille. Åpne kartplotteren og lag ruta ' + where.no + ' på nytt.', en:'The boat lies still. Open the chart plotter and make the route ' + where.en + ' again.'};
  if (tutDriftReady(d)){ const e = estimate();
    if (e.bad >= 0) return {el:vis(['#rUndo', '#panel [data-act=clear]']), noOk:true, no:'Etappe ' + legName(e.bad) + ' krysser land. Trykk angre, og bruk «Autonav».', en:'Leg ' + legName(e.bad) + ' crosses land. Tap undo and use «Autonav».'};
    return tutCast({noOk:true}); }
  if (!into){ const k = tutFieldWp(S.draft);
    if (k >= 0){ if (window.innerWidth <= 700) document.body.classList.add('drawer'); return {el:vis('#panel .wpc[data-i="' + k + '"] [data-act=fp]'), scroll:true, noOk:true, no:'Gi punktet minst én time fisketid med +.', en:'Give the point at least an hour of fishing time with +.'}; } }
  const g = into ? {p:portById(tutLand()).p, r:0.5} : {p:tutField().p, r:tutField().r};
  if (LEIA_ARM || LEIA_BUSY) return {map:g, noOk:true, no:into ? 'Trykk på ' + tutLandN() + ' i kartet.' : 'Trykk i kartet innenfor ringen ' + tutAt().no + '.', en:into ? 'Tap ' + tutLandN() + ' on the chart.' : 'Tap the chart inside the ring ' + tutAt().en + '.'};
  return {el:vis('#rAuto'), noOk:true, no:'Trykk «Autonav», og så på ' + (into ? tutLandN() : 'ringen ' + tutAt().no) + ' i kartet. Båten finner en trygg vei.', en:'Tap «Autonav», then ' + (into ? tutLandN() : 'the ring ' + tutAt().en) + ' on the chart. The boat finds a safe way.'};
}
// why «Kast loss» waits on the guide's steps (Onboarding 2, O2, V3 A: the button says it itself, greyed, instead of a toast after the tap);
// null when it can be tapped
function tutStartWhy(){
  if (!tutOn()) return null; const drift = tutAdrift(), st = tutStep(), id = st ? st.id : '', L = (no, en) => S.lang === 'no' ? no : en;
  const field = () => L('Legg et punkt i ringen ' + tutAt().no + ' først.', 'Put a point in the ring ' + tutAt().en + ' first.'), land = () => L('Ruta skal ende i ' + tutLandN() + '.', 'The route should end at ' + tutLandN() + '.');
  if (drift) return tutDriftReady(drift) ? null : drift === 'in' ? land() : field();
  if (id === 'route1' || (id === 'cast1' && !(tutFieldFish() >= TUT_FISH_H && tutFieldWp(S.draft) >= 0))) return field();
  if (id === 'route2' || (id === 'cast2' && !draftEnds(tutLand()))) return land();
  return null;
}
let tutCur = null;
// a small tip only tells what is going on (the boat is on its way, the hold is filling): it goes after nine seconds, or at a tap on it,
// and comes back when the text changes (a player 05.10.2026: «Den teksten der går ikke bort, den e litt irriterende»)
const TUTSM = {txt:'', t0:0, hid:false};
// the step's tip; when it points at something outside the phone while the phone is open, close the phone first
function tutTip(st){
  const drift = tutAdrift(), T0 = drift ? tutDriftTip(drift) : st.tip() || {};
  // a small tip only tells what is going on (the boat on her way, the hold filling): there is nothing to do outside the phone, so it does
  // not ask for the phone to be closed, and loses its ring outside it. Before, «Lukk telefonen først» stood over the phone for the whole
  // sail out, the hour on the grounds and the way in, and did not go by itself as the small tip does (Ø7, UI review 04.11.2026 F1)
  if (PHONE.isOpen() && T0.small) return Object.assign({}, T0, {el:null, map:null, rect:null});
  if (PHONE.isOpen() && ((T0.el && !T0.el.closest('#phone')) || T0.map)) return {el:vis('#phone .ph-nav [data-pa=close]'), no:'Lukk telefonen først.', en:'Close the phone first.'};
  // the drawer left open from an earlier step (the inventory from the fishing) lay over «Autonav» on the way in, and the ring pointed at
  // the drawer's text under it: the guide hung for good (UI review 04.11.2026, docs/planer/ui-redesign.md F1). A target the open drawer
  // covers closes the drawer first
  if (DOCK.page && T0.el && !T0.el.closest('#drawer')){ const d = $('drawer'), a = d && !d.hidden ? d.getBoundingClientRect() : null, q = T0.el.getBoundingClientRect();
    if (a && a.width && Math.min(a.right, q.right) - Math.max(a.left, q.left) > 2 && Math.min(a.bottom, q.bottom) - Math.max(a.top, q.top) > 2) DOCK.close(); }
  if (DOCK.page && T0.map && inPlot()){ const d = $('drawer'), a = d && !d.hidden ? d.getBoundingClientRect() : null, c = mapToClient(T0.map.p);
    if (a && a.width && c.x >= a.left && c.x <= a.right && c.y >= a.top && c.y <= a.bottom) DOCK.close(); }
  // the status box open as a card over the little chart (U2-1 hudCardOpen; upright, a tap on the strip opens it, and the ring of a small
  // tip on the strip's third line invites that tap): a target outside the box closes the card first, else the ring stood round the
  // little chart hidden under it, and the first trip hung on «Åpne kartplotteren» (tut.py upright, 06.11.2026)
  if (T0.el && typeof hudCardOpen === 'function' && document.body.classList.contains('hudcard') && !T0.el.closest('#hud')) hudCardOpen(false);
  return T0;
}
// «Logg inn» on the guide's tips for a guest, until the first landing (#831): a player with an account who went past the letter had only
// Settings. The plain sign-in, not guestRegister: that one moves the guest's landings into the account. From the first landing on there
// is something to move, and the step «reg» asks. The words say who it is for: on most tips it is the only button, and a bare «Logg inn»
// read as the next step (Jonas on #927)
function tutLogin(T0){
  if (T0.alt || S.landN > 0 || typeof isGuest !== 'function' || !isGuest()) return T0;
  return Object.assign({}, T0, {login:true, alt:['Har du konto? Logg inn', 'Have an account? Sign in'], altAct:() => guestLoginSaved('tut')});
}
// the sign-in from inside the game leaves the page, and what comes back is read from the device: with the storage full the newest game is
// only on the page (SAVEFULL, ui/02-format-state.js) and would be gone, so the player stays, is told, and tries again (Jonas on #927)
function guestLoginSaved(src){
  save();
  if (SAVEFULL.raw == null){ guestLogin(src); return; }
  const L = (no, en) => S.lang === 'en' ? en : no;
  toast(SAVEFULL.quota ? L('Enheten har ikke plass til å lagre spillet, så innloggingen venter. Frigjør plass på enheten, for eksempel ved å slette filer eller data fra andre nettsteder (ikke fra spillet), og trykk «Logg inn» igjen. La denne siden stå åpen imens.', 'This device has no room to save the game, so the sign-in waits. Free up space on the device, for example by deleting files or data from other sites (not from the game), and tap «Sign in» again. Keep this page open meanwhile.')
    : L('Nettleseren lar ikke spillet lagre, så innloggingen venter. Tillat lagring for siden, og trykk «Logg inn» igjen. La denne siden stå åpen imens.', 'The browser does not let the game save, so the sign-in waits. Allow storage for the site, and tap «Sign in» again. Keep this page open meanwhile.'), 12000);
}
// «Logg inn» under the status box for as long as the player is a guest, in 3D and in the chart plotter, also after the first trip (#831:
// inside the game without an account, the only way in was deep in Settings). Away while the tip has its own, and wherever the status box
// is. After the first landing it opens the register's card (guestAsk), which has both ways: a new account must take the landings along
const GUEST_IN = {at:0};
function guestInTick(){
  const now = performance.now(); if (now - GUEST_IN.at < 400) return; GUEST_IN.at = now;
  let b = $('guestIn'); const hud = $('hud'), B = document.body.classList;
  if (typeof isGuest !== 'function' || !isGuest() || !S.intro){ if (b) b.remove(); return; }
  const q = hud.getBoundingClientRect(), a = $('tipAlt').getBoundingClientRect(),
    tipHas = !$('tip').hidden && !$('tipAlt').hidden && tutCur && tutCur.T0.login && a.top >= 0 && a.bottom <= innerHeight;   // (a tip below the screen's edge leaves the button its place)
  const show = q.width > 0 && getComputedStyle(hud).visibility !== 'hidden' && !B.contains('hudcard') && !window.jigActive && !tipHas;
  if (!b){ if (!show) return;
    b = document.createElement('button'); b.id = 'guestIn'; b.type = 'button';
    b.style.cssText = 'position:absolute;z-index:5;min-height:48px;padding:0 18px;border-radius:12px;border:1px solid rgba(242,214,160,.8);background:rgba(11,23,32,.92);color:#f3e6c8;font:600 15px var(--sans);cursor:pointer';
    b.onclick = () => { if (S.landN > 0) guestAsk('soft'); else guestLoginSaved('hud'); };
    hud.parentElement.appendChild(b); }
  b.hidden = !show; if (!show) return;
  const tx = S.lang === 'en' ? 'Sign in' : 'Logg inn'; if (b.textContent !== tx) b.textContent = tx;
  // (below the strip that tells of a save that did not get there, where it lies under the status box on a narrow screen: it covered the button)
  const sb = $('syncBanner'), z = sb && sb.getBoundingClientRect(), y = z && z.left < q.left + b.offsetWidth && z.bottom > q.bottom ? z.bottom : q.bottom;
  const p = hud.parentElement.getBoundingClientRect(); b.style.left = (q.left - p.left) + 'px'; b.style.top = (y - p.top + 8) + 'px';
}
// where the guide points: the hole in the dimmed layer and the ring, round a button or round a place on the chart
// scroll a button into view, and clear of the sticky bar at the foot of its list (the route's «Tøm»/«Kast loss», .btns.rbar), which
// would otherwise lie over it and take the tap
function tutReveal(el){
  el.scrollIntoView({block:'nearest'});
  const bar = !el.closest('.rbar') && [...document.querySelectorAll('.btns.rbar')].find(b => b.offsetParent && b.parentElement.contains(el)); if (!bar) return;
  const over = el.getBoundingClientRect().bottom - bar.getBoundingClientRect().top + 8; if (over <= 0) return;
  for (let p = el.parentElement; p; p = p.parentElement) if (p.scrollHeight > p.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(p).overflowY)){ p.scrollTop += over; return; }
}
function tutRect(T0){
  if (T0.rect){ const R = T0.rect(); return R && R.w > 0 ? {R:{x:R.x - 6, y:R.y - 6, w:R.w + 12, h:R.h + 12}, round:false} : {R:null, round:false}; }
  if (T0.el){ if (T0.scroll) tutReveal(T0.el); const q = T0.el.getBoundingClientRect(); return {R:{x:q.left - 6, y:q.top - 6, w:q.width + 12, h:q.height + 12}, round:false}; }
  if (T0.map && inPlot()){ const c = mapToClient(T0.map.p), rp = Math.max(28, T0.map.r * view.px); return {R:{x:c.x - rp, y:c.y - rp, w:rp * 2, h:rp * 2}, round:true}; }
  return {R:null, round:false};
}
function tutStep(){
  if (!tutOn()) return null;
  // a step done for good settles the live ones before it (a route is only a draft until the boat casts off)
  for (let i = 0; i < TSTEPS.length; i++){ const st = TSTEPS[i]; if (S.tut.m[st.id]) continue; if (TSTEPS.slice(i + 1).some(q => S.tut.m[q.id])){ tutSettle(st.id); continue; } if (st.done()){ if (!st.live){ for (const q of TSTEPS){ if (q === st) break; tutSettle(q.id); } tutMark(st.id); } continue; } return st; }
  return null;
}
// what ordinary fishing gives where the first trip fished (Ø8b S1 and S0): the landed catch times the stock's own share of the density on
// the field (S.tut.fk, summed in fish(), core/05-vessels.js) per hour jigged (F.m), without the guarantee's top-up (F.top), rounded to 10 kg.
// It is not shown to the player any more, neither on the landing note nor in the deck log (Jonas 09.11.2026: «En fisker skal på bakgrunn
// av erfaring og tid finne ut hva som er gode fiskeplasser, ikke få servert data-potensiale rett i fanget»); it goes to the cloud as
// tut_norm with tut_done, so the admin can read the first trip against ordinary fishing. null when it is not known
function tutNormKg(sale){
  const F = S.tut && S.tut.fk, ls = sale || S.lastSale;   // the sale the slip shows (portSlip), else the last one
  if (!F || !(F.d > 0) || !ls || !Array.isArray(ls.lines)) return null;
  const kg = Math.max(0, ls.lines.reduce((a, r) => a + (r.kg || 0), 0) - (F.top || 0)), h = F.m >= 1 ? F.m / 60 : TUT_FISH_H;
  return Math.round(kg * Math.max(0, (F.d - F.t) / F.d) / h / 10) * 10;
}
function tutFinish(){ if (S.tut && S.tut.m && !S.tut.m.free_ice) S.iceFree = 1; if (typeof cloudEv === 'function' && S.tut && S.tut.t0) cloudEv('tut_done', {s:Math.round((Date.now() - S.tut.t0) / 1000), r:S.tut.reg || null, home:S.home || null}); try { const n = tutNormKg(); if (n != null && typeof cloudEv === 'function') cloudEv('tut_norm', {n}); } catch (e){ console.error(e); } S.tutDone = S.t || 1; if (S.tut && S.tut.m && S.tut.m.naustGaveUp) S.tutNo3d = 1; S.tut = 0; log('Første tur er fullført. Nå er du din egen skipper.', 'The first trip is done. Now you are your own skipper.'); save(); tutUpdate(); if (typeof refreshAll === 'function') refreshAll(); S.pushWait = 1; }
function tutScrollSlip(){ const v = $('drawerBody'), t = v && v.querySelector('.slipt'); if (t) v.scrollTop = Math.max(0, t.offsetTop - 60); }
// what the guide lets the player do on each step; the rest waits until the first trip is done
const TUT_ALLOW = {start:['cast1', 'cast2'], waypoint:['route1', 'fish2', 'route2'], sell:['land']};
function tutAllow(what){
  if (!tutOn()) return true;
  const st = tutStep(), id = st ? st.id : '', L = (no, en) => S.lang === 'no' ? no : en;
  const drift = tutAdrift();
  if (drift && (what === 'waypoint' || what === 'start')){
    if (what === 'start' && !tutDriftReady(drift)){ toast(drift === 'in' ? L('Ruta skal ende i ' + tutLandN() + '.', 'The route should end at ' + tutLandN() + '.') : L('Ruta må ha et punkt i ringen ' + tutAt().no + ' med minst én time fisketid.', 'The route needs a point in the ring ' + tutAt().en + ' with at least an hour of fishing.')); return false; }
    return true;
  }
  if (!TUT_ALLOW[what]) return false;
  if (TUT_ALLOW[what].includes(id)){
    if (what === 'start' && id === 'cast1' && !(tutFieldFish() >= TUT_FISH_H && tutFieldWp(S.draft) >= 0)){ toast(L('Ruta må ha et punkt i ringen ' + tutAt().no + ' med minst én time fisketid.', 'The route needs a point in the ring ' + tutAt().en + ' with at least an hour of fishing.')); return false; }
    if (what === 'start' && id === 'cast2' && !draftEnds(tutLand())){ toast(L('Ruta skal ende i ' + tutLandN() + '.', 'The route should end at ' + tutLandN() + '.')); return false; }
    return true;
  }
  const t = st && tutTip(st); toast(L('Følg veiledningen først: ', 'Follow the guide first: ') + (t ? L(t.no, t.en) : ''));
  return false;
}
// the view that shows what a route step needs, once per step
function tutView(st){
  if (!st.view || S.tut.m['view_' + st.id] || !inPlot()) return;
  const [a, c] = st.view(), r = svg.getBoundingClientRect(); if (!r.width) return;
  // framed in the part of the chart nothing lies over: the status box (cut off the side it costs least to give up), and the top bar
  // and the side panel where they lie over the chart (in the chart plotter today they do not: #plotTop is hidden, #side is beside
  // the chart, so only the status box is cut). Framed on the whole chart, Botnhamn lay under the status box at 1280 × 800 on the way home, and the tap on it never
  // reached the chart: the first trip stood still (route2, steg 234, 14.12.2026)
  const f = {l:r.left, t:r.top, r:r.right, b:r.bottom}, box = id => { const e = $(id), q = e && !e.hidden && e.offsetParent !== null ? e.getBoundingClientRect() : null; return q && q.width && q.height ? q : null; };
  { const q = box('plotTop'); if (q && q.top <= f.t + 4 && q.width > r.width / 2) f.t = Math.max(f.t, q.bottom); }
  { const q = box('panel'); if (q && q.left > r.left + r.width / 2) f.r = Math.min(f.r, q.left); }
  { const q = box('hud'); if (q && q.left < r.left + r.width / 2 && q.right > f.l && q.bottom > f.t){
    if ((q.right - f.l) / (f.r - f.l) < (q.bottom - f.t) / (f.b - f.t)) f.l = Math.max(f.l, q.right); else f.t = Math.max(f.t, q.bottom); } }
  const fw = Math.max(120, f.r - f.l), fh = Math.max(120, f.b - f.t);
  const px = Math.min(fw / Math.max(Math.abs(a.x - c.x), 1e-6), fh / Math.max(Math.abs(a.y - c.y), 1e-6), r.height / 2) / 1.5;
  view.z = clamp(px * MAP_H / r.height, 0.8, 160); const p = r.height * view.z / MAP_H;
  view.cx = (a.x + c.x) / 2 - ((f.l + f.r) / 2 - (r.left + r.right) / 2) / p; view.cy = (a.y + c.y) / 2 - ((f.t + f.b) / 2 - (r.top + r.bottom) / 2) / p;
  applyView(); scheduleStatic(); renderDyn(); S.tut.m['view_' + st.id] = 1;
}
function tutUpdate(){
  guestInTick();
  if (tutOn() && S.boat && !S.boat.gear && !S.tut.m.free_jig) S.boat.gear = true;   // a first trip begun before the jig came with the boat
  if (tutOn() && !S.tut.m.nout) tutNaustTry();
  if (tutOn() && !S.apps && !S.tut.m.gps) S.apps = {};   // a new game: the phone shows what the first trip uses (07c-handbook.js appShown, O5)
  // the push question at the first real wait after the first trip, the boat out on her own (O5; was three seconds after the trip)
  if (!tutOn() && S.pushWait && ['sailing', 'fishing'].includes(S.boat.status)){ S.pushWait = 0; if (typeof pushAsk === 'function') setTimeout(pushAsk, 3000); }
  if (tutOn() && !S.tut.m.fish1 && holdTotal() > 0) tutFishEv();
  // the point in the ring gets its hour of fishing of itself (the first trip teaches the route, not the fishing time)
  if (tutOn() && !S.tut.m.cast1){ const k = tutFieldWp(S.draft); if (k >= 0 && !(S.draft[k].fish >= TUT_FISH_H)){ S.draft[k].fish = TUT_FISH_H; if (typeof panelDirty !== 'undefined') panelDirty = true; } }
  const tip = $('tip'), dim = $('tutDim'), ring = $('tutRing'), hide = () => { tip.hidden = true; dim.hidden = true; ring.hidden = true; tutCur = null; };
  if (tutOn() && BOOK.isOpen()){ const st = tutStep(); if (st && st.id === 'book') tutMark('book'); }
  if (!tutOn()){ if (!$('modal').hidden || BOOK.isOpen() || JIG_OPEN() || typeof hbUpdate !== 'function' || !hbUpdate()) hide(); return; }   // after the first trip the box is the handbook's (07c-handbook.js)
  if (!$('modal').hidden || BOOK.isOpen()){ hide(); return; }
  const st = tutStep(); if (!st){ tutFinish(); return; }
  tutView(st);
  if (window.jigActive) tutMark('jigOn');
  const T0 = tutLogin(tutTip(st)), txt = S.lang === 'no' ? T0.no : T0.en; tutCur = {st, T0};
  if (JIG_OPEN()){ hide(); return; }   // the jig game has its own controls on screen
  if (T0.small){ if (TUTSM.txt !== txt){ TUTSM.txt = txt; TUTSM.t0 = Date.now(); TUTSM.hid = false; } if (TUTSM.hid || Date.now() - TUTSM.t0 > 9000){ hide(); return; } }
  tipPlace(txt, T0, {ok:(st.ok && !T0.noOk) || T0.okAct});
}
// the box itself: its text and buttons, the hole in the dimmed layer and the ring round the target, and where the box goes (above the
// target when the target is low on the screen, else below; in the middle of the screen without a target). Shared with the handbook.
function tipPlace(txt, T0, o){
  const tip = $('tip'), dim = $('tutDim'), ring = $('tutRing');
  // one voice at a time (U5, docs/planer/ui-redesign.md): a new tip takes away a toast left from the step before (one raised by the tap
  // that brought this tip, under 1.2 s old, stays: it is the answer to that tap)
  if ($('tipText').textContent !== txt){ $('tipText').textContent = txt || ''; if (Date.now() - (toast._at || 0) > 1200){ clearTimeout(toast._t); toast._keep = null; $('toast').classList.remove('on'); } }
  $('tipOk').hidden = !o.ok;
  const okText = o.okText || T0.okText; $('tipOk').textContent = okText ? (S.lang === 'no' ? okText[0] : okText[1]) : (S.lang === 'no' ? 'Skjønner' : 'Got it');
  $('tipSkip').hidden = true;   // no skipping: every step is done (Jonas 05.10.2026)
  const alt = $('tipAlt'); alt.hidden = !T0.alt; if (T0.alt) alt.textContent = S.lang === 'no' ? T0.alt[0] : T0.alt[1];
  tip.hidden = false; tip.classList.toggle('small', !!T0.small);
  const {R, round} = tutRect(T0);
  const place = (el, cls) => { el.hidden = !R; if (!R) return; el.style.left = R.x + 'px'; el.style.top = R.y + 'px'; el.style.width = R.w + 'px'; el.style.height = R.h + 'px'; el.classList.toggle('round', round); };
  place(ring); dim.hidden = true; if (T0.nodim && !R) ring.hidden = true;   // no dimmed layer (Onboarding 2, V3 A): the ring shows the way
  const tw = tip.offsetWidth, th = tip.offsetHeight, ar = tip.querySelector('.tip-arrow'), vw = window.innerWidth, vh = window.innerHeight;
  if (!R){ tip.style.left = Math.max(8, (vw - tw) / 2) + 'px'; tip.style.top = '72px'; ar.style.display = 'none'; return; }
  const above = R.y > th + 24 && (R.y + R.h > vh * 0.45), x = clamp(R.x + R.w / 2 - tw / 2, 8, vw - tw - 8), y = above ? R.y - th - 12 : Math.min(vh - th - 8, R.y + R.h + 12);
  // a target in the status box: the box beside it, to the right, so the tip never lies over the rows it is about (U5; the tip below the
  // next-event line covered the status box's rows)
  const hb = T0.el && T0.el.closest && T0.el.closest('#hud') ? $('hud').getBoundingClientRect() : null;
  if (hb && hb.right + tw + 16 <= vw){ tip.style.left = (hb.right + 12) + 'px'; tip.style.top = clamp(R.y + R.h / 2 - th / 2, 8, vh - th - 8) + 'px'; ar.style.display = 'none'; tipToast(); return; }
  tip.style.left = x + 'px'; tip.style.top = y + 'px'; ar.style.display = '';
  ar.style.left = clamp(R.x + R.w / 2 - x - 7, 12, tw - 26) + 'px'; ar.style.top = above ? (th - 7) + 'px' : '-7px';
  tipToast();
}
// a toast that would lie on the tip goes to the top of the screen while the tip stands (U5)
function tipToast(){ const t = $('toast'), a = $('tip').getBoundingClientRect(); t.classList.remove('up'); if (!t.classList.contains('on') || $('tip').hidden) return; const b = t.getBoundingClientRect(); if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) t.classList.add('up'); }
const JIG_OPEN = () => !!window.jigActive && !$('jigUI').hidden;
$('tip').addEventListener('click', e => { if (!e.target.closest('#tipOk') && tutCur && tutCur.T0.small){ TUTSM.hid = true; tutUpdate(); } });
$('tipAlt').onclick = () => { if (!tutCur || !tutCur.T0.altAct) return; tutCur.T0.altAct(); tutUpdate(); };
$('tipOk').onclick = () => { if (!tutCur) return; const {st, T0} = tutCur; if (T0.okAct){ T0.okAct(); tutUpdate(); return; } if (st.id === 'goal'){ tutMark('goal'); tutFinish(); return; } tutMark(st.id); tutUpdate(); };

