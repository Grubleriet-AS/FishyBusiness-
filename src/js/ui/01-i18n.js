// the logo (src/brand/logo.svg, the user's anchor of 03.11.2026), filled with currentColor: the sign-in's gate (ui/10f-cloud.js) and the
// week's catch picture (ui/05i-ukas.js) put it in; the loading screen has it in the page (index.html). The Cold Blue's anchor
// (src/brand/logo-en.svg, the user's of 11.12.2026, steg 233) goes where the language is English, as the name does (gameName)
const DSB_LOGO = /*@text(brand/logo.svg)*/null, DSB_LOGO_EN = /*@text(brand/logo-en.svg)*/null;
const gameLogo = lang => lang === 'en' ? DSB_LOGO_EN : DSB_LOGO;
// The pages beside the game (src/legal/) in the player's language (steg 235): the Norwegian page's name in, the English page's out in
// English (terms, privacy, sources, contact), so a player in English never lands on Norwegian terms
const LEGAL_EN = {vilkar:'terms', personvern:'privacy', kilder:'sources', kontakt:'contact'};
const legalHref = (f, en) => (en && LEGAL_EN[f] || f) + '.html';
// ---------- i18n ----------
const T = {
no:{title:'Det Store Blå', proto:'Prototype, steg 1', pace:'Tempo', pace1:'6× (normalt)',
 tab_route:'Rute', tab_fish:'Fiske', tab_hold:'Last', tab_wx:'Vær', tab_port:'Havn', tab_log:'Logg',
 st_port:'I havn i {0}', st_sailing:'Underveis, {0} kn', st_returning:'Returnerer, {0} kn', st_fishing:'Fisker', st_idle:'Ligger stille', st_adrift:'Drivende uten drivstoff', st_ptow:'På slep etter en annen båt', st_tow_muster:'Venter på redningsskøyta', st_tow_come:'Redningsskøyta er på vei', st_tow_hook:'Slepet settes', st_tow_tow:'Under slep, {0} kn', st_engine:'Motorstopp', st_unmooring:'Kaster loss', st_landing:'Losser i {0}', st_shift:'Forhaler i {0}', st_fueling:'Bunkrer i {0}',
 fuel:'Drivstoff', ice:'Is', hold:'Last', wind:'Vind', waves:'Bølger',
 risk0:'trygt', risk1:'krevende', risk2:'farlig',
 route_hint:'Trykk på kartet for å sette veipunkter, og dra et punkt for å flytte det. Trykk nær en havn for å avslutte ruten der. Legg inn fisketid på veipunktene, så kjører båten hele turen selv, også når du er borte. Hold fingeren stille på kartet for å sette et eget merke.',
 route_empty:'Ingen veipunkter ennå. Trykk på sjøen i kartet for å legge inn det første.', route_empty_fs:'Ingen veipunkter ennå. Start med å trykke på sjøen nord i Gisundet.',
 fish_h:'{0} t fiske', no_fish:'ingen fiske', speed:'Marsjfart', lpnm:'{0} L per nm',
 dist:'Distanse', sail_time:'Seilingstid', fish_time:'Fisketid', fuel_est:'Drivstoff, estimat', real:'ca. {0} i ekte tid', onboard:'{0} L om bord',
 undo:'Angre', clear:'Tøm', start:'Kast loss', stop:'Stopp båten', retrace:'Returner samme vei',
 crosses:'Etappe {0} krysser land. Dra punktet ut på sjøen, sett inn et punkt med + midt på etappen, eller fjern det.',
 nofuel:'Ikke nok drivstoff for ruten. Fyll på, velg lavere fart eller kort ned ruten.',
 lowres:'Mindre enn 20 % reserve ved ankomst.',
 noback:'Dieselen rekker dit, men ikke tilbake til nærmeste bunkring ({0}, rundt {1} nm unna).',
 ends_port:'Ruten slutter i havn. Fjern havnen for å legge til flere punkter.',
 on_land:'Det er land. Velg et punkt på sjøen.', cant_plan:'Stopp båten før du planlegger en ny rute.', already_here:'Du ligger allerede her.',
 active:'Aktiv rute', ret_active:'På vei hjem samme vei som ut', wp_left:'{0} veipunkt igjen', speed_live:'Fart nå',
 adrift_msg:'Båten er tom for drivstoff og driver. Tilkall slep for å komme i havn.', tow:'Tilkall slep ({0})',
 echo:'Ekkolodd', depth:'Dyp {0} m', echo0:'Ingen ekko', echo1:'Svake ekko', echo2:'Middels ekko', echo3:'Gode ekko', echo_off:'Ekkoloddet viser bunnen og fiskeekko når du er på sjøen.',
 handling:'Håndtering av fangst', icing:'Is fangsten', icing_n:'Ising er arbeid på dekk, rundt 800 kg i timen per person. Bruker 0,3 kg is per kg fisk og bremser kvalitetstapet.', deck_first:'Ta unna fangsten før du går fra feltet', deck_first_n:'Alene om bord kan du ikke sløye mens du kjører. Da blir du liggende til karet er tomt.',
 fishing:'Fiske', start_fish:'Start fiske', stop_fish:'Avslutt fiske', fish_left:'{0} igjen av fisket',
 fish_where:'Du må ligge stille på sjøen for å fiske. Sett et veipunkt med fisketid, eller stopp båten der du vil fiske.',
 gear:'Juksa', gear_ok:'i orden', gear_lost:'ingen, kjøp i Fiskeutstyr i havn',
 hold_empty:'Ingen fangst om bord.', species:'Art', kg:'Kg', quality:'Kvalitet', value:'Verdi ca.', load:'Lastet', total:'Sum',
 grade_E:'Ekstra', grade_A:'A', grade_B:'B', grade_X:'Skadd', grade_V:'Vrak', gut:'Sløy fangsten', gut_n:'Sløying er arbeid på dekk, rundt 300 kg i timen per person. Du leverer sløyd uten hode, beholder lever og rogn og slipper sløyetrekket.',
 hold_n:'Kvaliteten faller over tid. Blødd og iset fisk holder seg best.',
 now:'Nå', here:'Ved båten', open:'Åpent hav', fc:'Varsel neste 48 timer', fc_n:'Varselet oppdateres hver 6. time og er mer usikkert jo lenger frem det gjelder.',
 time:'Tid', ms:'m/s', auto:'Søk ly automatisk ved vind over', auto_n:'Båten går til nærmeste kai med Autonav, eller hjem samme vei som den kom, etter valget under. Gjelder også når du er borte.', auto_to:'Ved for mye vind', auto_near:'Nærmeste kai', auto_home:'Hjem samme vei',
 limits:'Denne båten: krevende over 1,0 m bølger eller 10,8 m/s, farlig over 1,8 m bølger. Vinden alene gjør det ikke farlig på kystbåtene.',
 prices:'Priser hos mottakene i dag', prices_n:'Kr per kg for kvalitet A. Ekstra gir 12 % mer, B gir 28 % mindre.', port_col:'Mottak',
 not_port:'Du er ikke i havn. Prislisten under gjelder i dag, så du kan velge hvor du leverer.',
 services:'Her finnes', svc_fuel:'drivstoff', svc_ice:'is', svc_mottak:'fiskemottak',
 no_mottak:'Ingen fiskemottak her. Se prislisten under for nærmeste mottak.',
 sell:'Lever fangst ({0} kg)', fill_fuel:'Fyll drivstoff, {0} L ({1})', buy_ice:'Kjøp {0} kg is · {1}', shop_open:'Fiskeutstyr: juksa, is og kveiteutstyr', no_cash:'Ikke nok penger.',
 slip:'Sluttseddel fra {0}', stats:'Regnskap', rev:'Omsetning', costs:'Kostnader', trips:'Turer', landed:'Levert', net:'Resultat',

 reset:'Start på nytt', reset_q:'Slette lagret spill og starte på nytt?',
 away:'Mens du var borte', away_n:'{0} spilltid ble simulert.', ok:'Greit',
 intro_h:'Velkommen om bord',
 intro1:'Du starter i Finnsnes med en 19 fots åpen aluminiumsbåt med 60 hk påhengsmotor, 60 liter bensin og 15 000 kr.',
 intro2:'Trykk på GPS-en nede til venstre for å åpne kartplotteren og tegne en rute ut til et fiskefelt. Fisk med juksa og lever fangsten på et mottak. Telefonen nede til høyre har vær, priser, redning og mer. Sjekk været først. Båten tåler lite på åpent hav, men fisket er ofte best ytterst.',
 intro3:'Tiden går seks ganger så fort som i virkeligheten, også når siden er lukket. Tempo for testing finner du under Innstillinger på telefonen.',
 view_chart:'Kart', st_aground:'På grunn!', dep_now:'Nå', departure:'Avgang', dep_planned:'Planlagt avgang', st_waiting:'Avgang kl. {0}', yard_busy:'Verkstedet jobber til kl. {0}.', crew_busy:'Mannskapet jobber til kl. {0}.', dep_go:'Kast loss nå', dep_cancel:'Avbryt avgang', marks_n:'Fargede prikker er dine egne fangster (kg per time) de siste 12 timene. Fisker mange på samme sted, blir det tynnere.', need_plotter:'Plottervisning krever kartplotter. Kjøp under Verft, Oppgraderinger.', mode_plot:'Plotter', mode_chart:'Sjøkart', cam_helm:'Førerplass', cam_follow:'Følg båt', loading3d:'Laster 3D-terreng …', no3d:'3D-visning støttes ikke på denne enheten.', plan_in_chart:'Bytt til kart for å legge inn veipunkter.', temp:'Lufttemperatur', precip:'Nedbør', p_none:'opphold', p_rain:'regn', p_snow:'snø', p_light:'lett', p_heavy:'kraftig', vis:'Sikt',
 intro_go:'Gå om bord', today:'I dag', zin:'Zoom inn', zout:'Zoom ut', zboat:'Vis båten', empty_log:'Loggboka er tom.'},
en:{title:'The Cold Blue', proto:'Prototype, step 1', pace:'Pace', pace1:'6× (normal)',
 tab_route:'Route', tab_fish:'Fishing', tab_hold:'Hold', tab_wx:'Weather', tab_port:'Harbour', tab_log:'Log',
 st_port:'In harbour at {0}', st_sailing:'Under way, {0} kn', st_returning:'Returning, {0} kn', st_fishing:'Fishing', st_idle:'Stopped', st_adrift:'Adrift, out of fuel', st_ptow:'In tow behind another boat', st_tow_muster:'Waiting for the rescue boat', st_tow_come:'The rescue boat is on its way', st_tow_hook:'Making the tow fast', st_tow_tow:'Under tow, {0} kn', st_engine:'Engine failure', st_unmooring:'Casting off', st_landing:'Landing at {0}', st_shift:'Moving along the quay at {0}', st_fueling:'Filling fuel at {0}',
 fuel:'Fuel', ice:'Ice', hold:'Hold', wind:'Wind', waves:'Waves',
 risk0:'safe', risk1:'rough', risk2:'dangerous',
 route_hint:'Tap the chart to set waypoints, and drag a point to move it. Tap near a harbour to end the route there. Add fishing time to waypoints and the boat runs the whole trip on its own, even while you are away. Hold a finger still on the chart to set a mark of your own.',
 route_empty:'No waypoints yet. Tap the sea on the chart to add the first one.', route_empty_fs:'No waypoints yet. Start by tapping the sea north in Gisundet.',
 fish_h:'{0} h fishing', no_fish:'no fishing', speed:'Cruising speed', lpnm:'{0} L per nm',
 dist:'Distance', sail_time:'Sailing time', fish_time:'Fishing time', fuel_est:'Fuel, estimate', real:'≈ {0} real time', onboard:'{0} L on board',
 undo:'Undo', clear:'Clear', start:'Cast off', stop:'Stop the boat', retrace:'Return the same way',
 crosses:'Leg {0} crosses land. Drag the point out to sea, insert one with the + in the middle of the leg, or remove it.',
 nofuel:'Not enough fuel for this route. Refuel, slow down or shorten the route.',
 lowres:'Less than 20% reserve on arrival.',
 noback:'The fuel reaches there, but not back to the nearest bunker ({0}, about {1} nm away).',
 ends_port:'The route ends in harbour. Remove the harbour to add more points.',
 on_land:'That is land. Pick a point at sea.', cant_plan:'Stop the boat before planning a new route.', already_here:'You are already here.',
 active:'Active route', ret_active:'Heading home the way you came', wp_left:'{0} waypoints left', speed_live:'Speed now',
 adrift_msg:'The boat is out of fuel and adrift. Call a tow to get into harbour.', tow:'Call a tow ({0})',
 echo:'Echo sounder', depth:'Depth {0} m', echo0:'No marks', echo1:'Weak marks', echo2:'Moderate marks', echo3:'Strong marks', echo_off:'The echo sounder shows the bottom and fish marks when you are at sea.',
 handling:'Catch handling', icing:'Ice the catch', icing_n:'Icing is deck work, about 800 kg an hour per person. Uses 0.3 kg of ice per kg of fish and slows the loss of quality.', deck_first:'See to the catch before leaving the grounds', deck_first_n:'Alone aboard you cannot gut while you steer, so you stay until the tub is empty.',
 fishing:'Fishing', start_fish:'Start fishing', stop_fish:'Stop fishing', fish_left:'{0} of fishing left',
 fish_where:'You must be stopped at sea to fish. Set a waypoint with fishing time, or stop the boat where you want to fish.',
 gear:'Jig line', gear_ok:'OK', gear_lost:'none, buy one in the tackle shop in port',
 hold_empty:'No catch aboard.', species:'Species', kg:'Kg', quality:'Grade', value:'Value ≈', load:'Loaded', total:'Total',
 grade_E:'Extra', grade_A:'A', grade_B:'B', grade_X:'Damaged', grade_V:'Reject', gut:'Gut the catch', gut_n:'Gutting is deck work, about 300 kg an hour per person. You land gutted without head, keep the liver and roe and avoid the gutting charge.',
 hold_n:'Quality drops over time. Bled and iced fish keeps best.',
 now:'Now', here:'At the boat', open:'Open sea', fc:'Forecast, next 48 hours', fc_n:'The forecast updates every 6 hours and is less certain further ahead.',
 time:'Time', ms:'m/s', auto:'Seek shelter automatically when wind exceeds', auto_n:'The boat goes to the nearest quay by Autonav, or home the way it came, as chosen below. This also applies while you are away.', auto_to:'In too much wind', auto_near:'Nearest quay', auto_home:'Home the same way',
 limits:'This boat: rough above 1.0 m waves or 10.8 m/s, dangerous above 1.8 m waves. On the coastal boats the wind alone does not make it dangerous.',
 prices:'Fish buyer prices today', prices_n:'NOK per kg for grade A. Extra pays 12% more, B pays 28% less.', port_col:'Buyer',
 not_port:'You are not in harbour. The prices below apply today, so you can choose where to land.',
 services:'Available here', svc_fuel:'fuel', svc_ice:'ice', svc_mottak:'fish buyer',
 no_mottak:'No fish buyer here. See the price list below for the nearest one.',
 sell:'Land the catch ({0} kg)', fill_fuel:'Fill fuel, {0} L ({1})', buy_ice:'Buy {0} kg of ice · {1}', shop_open:'Tackle shop: jig, ice and halibut gear', no_cash:'Not enough money.',
 slip:'Landing note from {0}', stats:'Accounts', rev:'Revenue', costs:'Costs', trips:'Trips', landed:'Landed', net:'Result',

 reset:'Restart', reset_q:'Delete the saved game and start over?',
 away:'While you were away', away_n:'{0} of game time was simulated.', ok:'OK',
 intro_h:'Welcome aboard',
 intro1:'You start in Finnsnes with a 19 ft open aluminium boat, a 60 hp outboard, 60 litres of petrol and NOK 15,000.',
 intro2:'Tap the GPS bottom left to open the chart plotter and plot a route to a fishing ground. Jig for fish and land your catch at a fish buyer. The phone bottom right has weather, prices, rescue and more. Check the weather first. The boat can take little on the open sea, but the fishing is often best furthest out.',
 intro3:'Time runs six times as fast as real life, even when the page is closed. A faster pace for testing is under Settings on the phone.',
 view_chart:'Chart', st_aground:'Aground!', dep_now:'Now', departure:'Departure', dep_planned:'Planned departure', st_waiting:'Departs at {0}', yard_busy:'The yard is busy until {0}.', crew_busy:'The crew is working until {0}.', dep_go:'Cast off now', dep_cancel:'Cancel departure', marks_n:'Coloured dots are your own catches (kg per hour) over the last 12 hours. Heavily fished spots get thinner.', need_plotter:'Plotter view needs a chart plotter. Buy one under Yard, Upgrades.', mode_plot:'Plotter', mode_chart:'Chart', cam_helm:'Helm', cam_follow:'Follow', loading3d:'Loading 3D terrain…', no3d:'3D view is not supported on this device.', plan_in_chart:'Switch to the chart to add waypoints.', temp:'Air temperature', precip:'Precipitation', p_none:'none', p_rain:'rain', p_snow:'snow', p_light:'light', p_heavy:'heavy', vis:'Visibility',
 intro_go:'Go aboard', today:'Today', zin:'Zoom in', zout:'Zoom out', zboat:'Show the boat', empty_log:'The logbook is empty.'}
};
const BFN = {
  no:['stille','flau vind','svak vind','lett bris','laber bris','frisk bris','liten kuling','stiv kuling','sterk kuling','liten storm','full storm','sterk storm','orkan'],
  en:['calm','light air','light breeze','gentle breeze','moderate breeze','fresh breeze','strong breeze','near gale','gale','strong gale','storm','violent storm','hurricane']
};
// what the open sea looks like at each Beaufort force (after SNL «Beauforts vindskala», which gives WMO's descriptions)
const BFS = {
  no:['Sjøen er speilblank.', 'Små krusninger uten skumtopper.', 'Små, korte bølger. Toppene er glassaktige og brekker ikke.', 'Store krusninger. Toppene begynner å brekke, med spredte skumtopper.',
    'Små bølger som blir lengre, og ganske mange skumtopper.', 'Middelstore bølger med mer langstrakt form og mange skumtopper. Noe sjøsprøyt.', 'Store bølger begynner å danne seg. Skumtopper overalt, gjerne noe sjøsprøyt.',
    'Sjøen hoper seg opp, og hvitt skum fra brytende topper begynner å blåse i striper med vinden.', 'Middels høye, lengre bølger. Kammene brekker til sjørokk som driver i tydelige striper med vinden.',
    'Høye bølger og tette skumstriper. Sjøen begynner å rulle, og sjørokket kan minske sikten.', 'Svært høye bølger med lange, overhengende kammer. Skummet driver i tette hvite striper, og sjøen blir hvitaktig. Sikten er nedsatt.',
    'Usedvanlig høye bølger, og sjøen er dekket av lange hvite skumflak. Sikten er nedsatt.', 'Lufta er full av skum og sjørokk, og sjøen er helt hvit. Sikten er svært nedsatt.'],
  en:['The sea is like a mirror.', 'Ripples without crests.', 'Small wavelets. The crests look glassy and do not break.', 'Large wavelets. The crests begin to break, with scattered whitecaps.',
    'Small waves becoming longer, and fairly frequent whitecaps.', 'Moderate waves of a more pronounced long form and many whitecaps. Some spray.', 'Large waves begin to form. White foam crests everywhere, probably some spray.',
    'The sea heaps up, and white foam from breaking waves begins to blow in streaks along the wind.', 'Moderately high waves of greater length. The crests break into spindrift, blown in well-marked streaks.',
    'High waves and dense streaks of foam. The sea begins to roll, and spray may reduce visibility.', 'Very high waves with long overhanging crests. The foam blows in dense white streaks and the sea looks white. Visibility is reduced.',
    'Exceptionally high waves, and the sea is covered with long white patches of foam. Visibility is reduced.', 'The air is filled with foam and spray, and the sea is completely white. Visibility is very much reduced.']
};
// the sea state by its significant wave height (the Douglas scale, as met.no names it), seaCode() gives the number
const SEAN = {
  no:['havblikk', 'småkruset sjø', 'smul sjø', 'svak sjø', 'moderat sjø', 'røff sjø', 'veldig røff sjø', 'opprørt hav', 'veldig opprørt hav', 'ekstremt opprørt hav'],
  en:['calm (glassy)', 'calm (rippled)', 'smooth sea', 'slight sea', 'moderate sea', 'rough sea', 'very rough sea', 'high sea', 'very high sea', 'phenomenal sea']
};
function t(k, ...a){ let s = (T[S.lang] && T[S.lang][k]) || T.no[k] || k; a.forEach((v, i) => { s = s.replace('{' + i + '}', v); }); return s; }


// who a message is from, in English (steg 234, The Cold Blue): msg() keeps the Norwegian sender in the save, and this names it where the
// player reads it (the toast, the phone's messages, the deck log). The coast's own papers and the public bodies keep their Norwegian
// names in English, as the coast's places do; a sender not here is shown as it is
const MSG_FROM_EN = {'Kaia':'The quay', 'Puben':'The pub', 'Slep':'Towing', 'Verkstedet':'The workshop', 'Verftet':'The yard',
  'Malerverkstedet':'The paint shop', 'Kystmegleren':'The broker', 'Kvotemarkedet':'The quota market', 'Kystbanken':'The bank',
  'Sjøen':'At sea', 'Regler':'Rules', 'Om bord':'Aboard', 'Værvarsel':'Weather forecast', 'Kystradio':'Coast radio', 'Venner':'Friends',
  'Trofeveggen':'The trophy wall', 'Sjømann':'Seaman', 'Mannskapsbørsen':'The crew exchange', 'Mannskap':'Crew',
  'Forsikringsselskapet':'The insurer', 'Fiskarlaget':'The fishing club', 'Skreifestivalen':'The skrei festival',
  'Kystvakta':'The coast guard', 'Kystvakten':'The coast guard', 'Havinstituttet':'Marine research'};
// (a plant's manager writes as «Astrid på mottaket i Botnhamn», core/09d-folk.js and turManager in core/09g-turer.js)
const msgFrom = f => S.lang !== 'en' || typeof f !== 'string' ? f : MSG_FROM_EN[f] || ordFra(f) || f.replace(/^Bestyreren\b/, 'The manager').replace(' på mottaket i ', ' at the fish plant in ');
