# Kartplotteren (2D)

> Flyttet ordrett fra `docs/OVERLEVERING.md` 26.10.2026 (`docs/utviklingsplan.md`, fase A). Tallene i overskriftene er de gamle kapittelnumrene; `docs/systemer/gamle-numre.md` viser hvor hvert nummer havnet. Nytt skrives inn her, under det systemet det gjelder.

## Kast loss på smal skjerm (steg 293, 22.12.2026)

På skjermbredder til og med 700 piksler åpner `renderRouteTools` rutepanelet når veiledningen skal vise «Kast loss» på tur ut eller hjem. Panelet kan lukkes igjen. I 3D finnes ikke panelet (`setBodyView` lukker det), så det åpnes når spilleren går til kartet etterpå (25.12.2026). Forhåndsvisning av setting bruker samme retning som settingen. Se [redskap](redskap.md) om fjordgrensa.

## 4.10 Sjøkartet i 2D (kystplanen, fase K7, 02.10.2026)

- **Zoom:** fra hele landet (`ZMIN = MAP_H / 1800`, utsnittet 1 800 km høyt) til en havn (`ZMAX = 320` fra 11.11.2026, før 160, en halv kilometer). `view.z` er fortsatt målt mot `MAP_H` (Senja-boksen).
- **Kartpakkene får vektorer** (`tools/map/chart.py`, som `region.py` legger ved):

  | Oppføring | Hvor | Innhold |
  |---|---|---|
  | `coast0` | kjernen | land i hele rammen forenklet til 300 m, polygoner over 0,2 km² (10 167 ringer, 294 kB pakket) |
  | `names0` | kjernen | navnene som vises fra hele landet: byer og tettsteder over 20 000 i Norge, over 150 000 i utlandet; hav, fjorder og sund som spenner over 40 km; øyer som spenner over 25 km (115 navn) |
  | `coast1` | `chart`-pakke per flis | land forenklet til 25 m, polygoner over 2 000 m² |
  | `coast2` | `chart`-pakke per flis | land forenklet til 3 m, polygoner over 50 m² |
  | `names` | `chart`-pakke per flis | steder, vann, øyer og topper/nes med rang 0–3, og vinkelen navnet dreies |

  - Vektoroppføringene ligger ved flisens første blokk med antallet som sjette felt, og leses med `mapVec(pk, navn)`.
  - Ringene er pakket som i `vectors.py` (klasse, antall punkter, sikksakk-steg). De ytre ringene og hullene går hver sin vei, så spillet fyller med `nonzero` og overlappende polygoner blir land.
  - Overture deler landet i biter. Spillet streker derfor ringene dobbelt så bredt og fyller over etterpå, så sømmene mellom bitene dekkes og bare stranda beholder streken (halvparten, på sjøsiden).
  - **Rangen:**
    - Steder går etter Overtures klasse og folketall.
    - Vann er stort sett punkter eller linjer langs fjorden i OpenStreetMap (`place=bay`). Det rangeres etter hvor langt det er til land fra punktet (200 m-masken), etter lengden på linja og etter arealet. Navn på -vika, -bukta, -hamna, -pollen og lignende kommer nær inne.
    - En fjord som er tegnet som linje, får navnet dreid langs linja (Malangen, Gisundet, Andfjorden).
    - Innen hver rang står det viktigste først, og spillet beholder den rekkefølgen.
  - Navnene har bokmål, norsk eller nynorsk der Overture har det, ellers første form av hovednavnet («Porsangerfjorden», ikke «Porsáŋgguvuotna»).
  - `names0` går etter avgrensningsboksene uten geometri (geometrien for hele rammen ville vært flere GB). Hvert navn plasseres i boksen der det er lengst fra land (vann) eller sjø (øyer), regnet på 200 m-masken.
- **Tre detaljnivåer etter høyden på utsnittet** (`chartLevel`, `src/js/ui/03a-chart.js`):

  | Nivå | Utsnitt | Kyst | Dybde |
  |---|---|---|---|
  | 0 | over 150 km | `coast0` | grovt: dybdemodellen uten skråningen mot land, høyst 160 000 punkter skalert opp; ingen flispakker hentes |
  | 1 | 8–150 km | `coast1` der flisen har kartpakke, `coast0` ellers | som før: detaljflisene, ellers kjernens land og dybdemodellen |
  | 2 | under 8 km | `coast2` | som nivå 1; landet er bare vektorkysten, med moloene (fra 04.10.2026, 4.19) |

  - På nivå 2 viser kartet det `legClear` regner som land: vektorkysten med moloene, havnelommene og mottakenes fyllinger (4.19). `charttest` krever at minst 99,5 % av punktene i et havneutsnitt stemmer (100 % målt 04.10.2026, mot 99,5–99,8 % med masken).
  - B-splinen for dybden brukes bare der en piksel er finere enn dybdecellene (50 m). Lenger ute gir bilineær like glatt kart for en femtedel av arbeidet.
  - **Tegnetid** i `charttest` (1 280 × 800, CPU strupet 4×): hele landet 0,1 s, regionen 0,35 s, fjorden (20 km) 1,5 s, havna 0,5 s. Fjordnivået er det tyngste: B-splinen med 16 oppslag per piksel. Det er det samme som før K7, og en kandidat for finpussen.
  - Stiene ligger som `Path2D` i km, flisene fra sitt eget hjørne, så tallene holder seg små ved største zoom. Hver flis tegnes innenfor sin rute, så kantene der polygonene er kuttet, ikke blir streket opp.
- **Gradnettet** tegnes i lerretet med et steg som gir minst tre paralleller over utsnittet (fra 10° ned til 15″). Meridianene får omtrent samme avstand på bakken. Breddene står ved venstre kant og lengdene ved nedre kant (`69°20'N`, `17°30'Ø`).
- **Stedsnavnene** står i SVG-en (`chartNamesSvg`):
  - Rang 0 vises alltid og kommer fra `names0` i kjernen, også over flisene. Fra 26.10.2026 (E4) plasseres rang 0 før havneetikettene (`chartNamesSvg(…, 'first')` i `renderStatic`), og en havneetikett som ville dekke et slikt navn, droppes på det nivået (ikonet står; etiketten kommer igjen nærmere inne). Før sto havneetikettene først, og «Kaldfarnes fiskebruk» (18 km bred på 100 km-nivået) tok «Senja» av regionkartet. Rang 1 vises under 140 km, rang 2 under 30 km og rang 3 under 9 km, alle fra flisene. Et flisnavn som `names0` alt har innen 60 km, droppes.
  - Det viktigste kommer først, og et navn som dekker et navn som alt står (eller en havns navn), droppes.
  - Et sted med samme navn som en havn innen 3 km droppes.
  - De håndplasserte navnene og Senja-kysten (`geo-coast.b64`, `COAST_D`) er borte. Havnenavnene og feltnavnene vises først fra `view.z ≥ 0,5`.
- **`charttest.py`** (uten 3D, måler tid, så den kjører alene til slutt), liggende og stående:
  - zoomer fra hele landet via regionen og fjorden til havna og sjekker detaljnivået på hvert trinn
  - sjekker land og sjø i pikslene, byene og fjordnavnene, gradnettet og at havnekartet stemmer med `isLand`
  - drar kartet med én finger og knipser det ut med to (berøring over CDP), forbi den gamle grensen på 0,8
  - måler tegnetiden med CPU strupet 4× (`Emulation.setCPUThrottlingRate`); grensen er 2,5 s på hvert nivå
  - skjermbilder: `chart_land.png`, `chart_region.png`, `chart_harbour.png`, `chart_pinch.png`
- **Ikke ennå:**
  - Kartpakkene finnes bare for Senja-flisene. Ellers tegnes `coast0`, også nær inne, over kjernens land på 200 m.
  - Navnene står vannrett (de gamle fjordnavnene var rotert langs fjorden).
  - `FINE` (den gamle 12,5 m-kysten) brukes fortsatt av plotteren i 3D.

- **Fliser (03.10.2026, etter spilltesten):** Bakgrunnen (dybde, fjære og land) tegnes nå i fliser på 256 × 256 piksler (`CT`, `chartTile`, `chartCompose`, `chartWork`). Kyst, gradnett og fjordlinje ligger på et eget lerret over (`CT.vec`).
  - En ny flis kommer først grovt (¼ oppløsning) med en gang. Så tegnes den fint, 8 ms per bilde, fra midten og ut.
  - Når kartet dras, tegnes flisene som finnes der de nå er (`chartPan`), så det blir aldri mørke felt.
  - Mangler pakkene, tegnes flisene fra kjernen (`prov`) og på nytt når pakkene kommer (`chartCame`).
  - Kom pakkene en annen vei enn plotterens egen bestilling (simuleringen, 3D, det lille kartet, `mapPreload`), hørte `chartCame` aldri om dem, og plotteren, som åpner på samme zoom hver gang (`PLOT_KM`), viste kjerneflisene til spilleren zoomet langt ut (01.11.2026, flere spillere). `chartCompose` ser nå selv etter: en `prov`-flis der pakkene den ventet på er inne, merkes `stale` og tegnes på nytt først i køen (`chartWork`); den gamle står til den nye er klar.
  - Fjæra leses bilineært fra masken med kantutjevning.
  - Kystlinja forenkles etter pikselstørrelsen (`pathStep`) og strekes som tre hårstreker under fyllet. En bred strek kostet 0,7 s rundt hele landet med CPU strupet 4×.
  - Dybden nær inne regnes med B-spline i hver 4. piksel og interpoleres imellom.
  - **Tidene med CPU strupet 4× (`charttest`):** første bilde 0,06–0,36 s og alt fint innen 1,6 s, mot 1,5–2,6 s før.

## Zoom og steder, 11.11.2026

Jonas 11.11.2026: «Gjør gjerne også sånn at man kan zoome inn litt. Gjør gjerne også sånn at når man zoomer langt ut så vises ikke fiskemottak, verft, utstyrbutikker, rorbuer og naust på kartet, slik at disse bare vises når man starter å zoome litt nærmere inn og det blir aktuelt å se sånt.»

- **Zoomtaket** er `ZMAX = 320` (før 160): utsnittet kan bli halvparten så høyt som før.
- **Stedene først fra `PLACE_Z = 0,75`** (`ui/03-map.js`): mottakene, verftene, butikkene, naustet (alt i `PORTS`) og rorbuene tegnes med ikon og navn fra `view.z` 0,75. Før sto ikonene, små og uten navn, helt ut til hele landet, og navnene fra 0,5. Lenger ute står bare spillerens egne steder (`placeOwnIds`: der båtene i flåten ligger, hjemmehavna, havnene i rutene og driftsplanens hjem og mottak), små og uten navn. Kartet spillet åpner med, har `view.z` minst 0,8, så det viser stedene. Et trykk langt ute går ikke til et sted som ikke vises (`addWaypoint`, `portByLabel`, og Autonav i `leiaTo`, `03b-route.js`), og bynavnet står når havnas navn ikke gjør det (`chartNamesSvg` i `03a-chart.js` bruker samme terskel).
- **Kartverkets sjønavn først fra `FELT_S_Z = 6`** (Ø14 F5, `docs/planer/fangstfelt.md`): feltnavnene ellers fra `view.z` 2.
- **Målt** (800×1280 og 1280×800, Tromsø, Hammerfest, Båtsfjord, Bodø, Bergen): ved `view.z` 0,6 ingen steder (ved Tromsø ett: hjemmehavna Finnsnes), ved 0,75 6–18 steder stående og 12–38 liggende. `charttest` har sjekkene. Tallet 0,75 er satt etter skjermbildene, ikke på nettbrettet.

## 5.43 Kartplotteren laster raskere (tilbakemelding #55, 09.10.2026)

Målt først i Playwright, med CPU-en strupet 4× og nettet strupet til 10 Mbit/s og 40 ms. Måleskriptet ligger ikke i repoet.
- Første åpning av en region (120 km høy) tok 32–35 s. Det meste var ikke nedlastingen (38 pakker, rett under 0,9 MB den største), men hovedtråden:
  - Hver pakke som kom, tegnet hele kartet på nytt, også kysten (`chartVectors`, 130–350 ms i regionen i programvare).
  - Regellaget tegnet hele kartet på nytt hvert 60. ms til alle blokkene var regnet ut.
- **Endret** (`ui/03-map.js`):
  - Pakkene hentes seks om gangen, de under bildet først og nærmest midten først (`CHQ`, `chartWant`, `chartPump`).
  - En pakke i margen tegner ingenting på nytt. En dybdepakke (`sim`) tegner bare flisene som ventet på den (`t.wait`). En kartpakke (kysten) tegner hele bildet, høyst hvert 400. ms.
  - Regellaget tegnes over en lagret kopi av kysten og rutenettet (`CT.cb`, `chartVectors(V, true)`), så kysten tegnes ikke på nytt for hver runde.
  - Flisene får 16 ms per bilde når kartet ligger i ro (8 ms mens det flyttes).
  - Linja «Laster sjøkart · n av m» øverst i kartet (`#chload`) viser hvor langt hentingen er kommet.
  - En rute (`routeChanged`) henter pakkene langs seg til enheten (IndexedDB) én om gangen når kartet ikke henter noe annet (`chartWarm`). De holdes ikke i minnet.
- **Etter endringen**, samme måling:
  - Det synlige bildet hadde alle pakkene sine etter 21–26 s, mot 25–26 s før.
  - Kysten ble tegnet 10 ganger, mot 46.
  - Hele regionen var ferdig etter 30–45 s. Variasjonen fra kjøring til kjøring er stor, så forskjellen fra før er usikker. Seks pakker om gangen kan gjøre selve nedlastingen litt tregere enn alt på én gang.
- **Rettet samme dag (video fra Jonas):** Når kartet ble dratt, sto landet igjen mens navnene og båtene fulgte fingeren. `chartCompose` stemplet bildet med visningen slik den var *nå* (`view`), ikke visningen bildet var tegnet for. Regellagets nye runde (`chartVectors(V, true)`, fra endringen over) tegnet derfor et bilde av den gamle visningen og viste det som om det var den nye.
  - Nå får `V` visningen den ble laget for (`V.cx`, `V.cy`, `V.z`), bildet stemples med den, og `followChart` flytter det dit visningen er nå.
  - Regellagets runde tegner bare når visningen er den samme, og ellers ikke mens en finger er nede.
  - Under et langt drag eller en klyping tegnes kartet på nytt når bildet har flyttet seg en sjuendedel av skjermen eller blitt skalert en sjettedel, høyst hvert 350. ms. Det som ligger utenfor bildet, har kartets bakgrunnsfarge (`#mapwrap[data-cbg]`), ikke den mørke.
- **Svakt:**
  - Testmaskinen tegner lerretet i programvare. Der koster `drawImage` og kysten langt mer enn på et nettbrett med GPU, så tallene sier lite om nettbrettet.
  - Fliser i en Web Worker og lagring av ferdige fliser er ikke gjort:
    - `chartRaster` leser kartpakkene gjennom globale lesere, så en Worker måtte fått sine egne kopier av pakkene.
    - Flisene er knyttet til zoomen, som varierer fritt, så lagrede fliser ville sjelden blitt brukt igjen.

### Kartkøen følger utsnittet (steg 352, 02.01.2027)

Jonas 02.01.2027 ville unngå at plotteren ble treg. Når kartet flyttes, lagrer `applyView` bare den nye kartbredden for køen. Så snart en plass blir ledig, sjekker `chartPump` om neste pakke fortsatt ligger i utsnittet med den vanlige margen på et halvt skjermbilde. Dermed starter ingen gamle hentinger i de 160 millisekundene før neste tegning. Ved tegning lager `chartWant` ventelista på nytt. Etter en feil spør den på nytt om utsnittet spilleren ser nå. Landsoversikten og overgangen til 3D i `setBodyView` tømmer ventelista.

Når kartplotteren stryker en ventende pakke fra `CHQ.q`, tar den også pakken ut av `CT.want` og senker totalen i `CHQ.tot`. Da kan pakken hentes igjen ved retur, og telleren blir ferdig. Pakkene som allerede er på vei, får fullføre siden simuleringen kan vente på samme fil. Kart langs en rute ligger i en egen kø, `CHQ.warm`. `tests/charttest.py` prøver flytting, oversikt, lukking og retur med en rute i kø.

Målt i Chromium med 430 × 932 skjermpunkter, tomt lokalt kartlager for hvert sted og kart fra lokal testserver. De første seks hentingene ble holdt igjen mens spilleren zoomet fra 140 til 6 km rundt samme havn. Tabellen teller bare nye forespørsler etterpå for filer som var utenfor det nye utsnittet og margen. Én fil kan dekke flere kartfliser.

| Sted | Filer før | Datamengde før | Filer etter |
|---|---:|---:|---:|
| Bergen | 23 | 7,81 MB | 0 |
| Kristiansand | 14 | 4,18 MB | 0 |
| Rørvik | 16 | 5,81 MB | 0 |
| Hammerfest | 14 | 4,11 MB | 0 |

Alle fire havnene fikk alle kartpakkene sine. Tallene gjelder denne zoomingen på forsinket nett. De sier ikke hvor mye data en typisk tur bruker.

Ved kartbevegelse avbryter `applyView` også den ventende tegningen av det gamle regellaget. Den neste tegningen av kartet tar med reglene. `chartWork` fyller tomrom mens fingeren drar og venter med fintegning til spilleren slipper eller holder fingeren i ro i 160 ms. Når man zoomer inn mot samme midtpunkt og holder seg på samme detaljnivå, kan det ferdige bildet forstørres mens fingrene beveger seg. Ved fire ganger forstørrelse har det samme oppløsning som en ny grov flis. Da tegnes det på nytt. Ved zoom ut gjelder de vanlige grensene for å unngå tomme kanter.

På én rad i `chartRasterJob` deler nabopiksler i samme pakke oppslaget av om dybdedata og kystindeks finnes. Når nabocellene for landmasken eller dybden ligger i samme blokk, leses de direkte fra blokken som `rcell` slo opp. Ved blokkgrensen leser `rcell` hver celle som før. På regionkartet beregner `smoothLines` dybdeklassen én gang, når den siste utjevningen er klar. `Math.fround` gir samme avrunding som mellomlagringen i `Float32Array` gjorde.

Landsoversikten gjenbruker det siste dybdebildet ved likt utsnitt, oppløsning, fargevalg, sikker dybde og kartgenerasjon. Kyst, is og regler tegnes fortsatt for seg. Med regellaget av var kartet piksel for piksel likt før og etter ved 1800, 100, 20 og 2,2 km i Chromium.

På samme maskin i Chromium, med fire ganger tregere CPU og vanlig oppvarming av kartdata i `charttest.py`, gikk full regiontegning fra 3149 til 2374 ms liggende og fra 2340 til 1983 ms stående. Lengste tid til første bilde var 415 ms i siste kjøring. Grensene på 2500 og 600 ms er uendret. Dette er den beste av to tegninger per nivå. Landsoversikten kan gjenbruke sitt siste dybdebilde.

I en egen prøve i Chromium med mobilvisning (430 × 932, pikselforhold 3) sto seks nedlastinger på vent ved Bergen. Tre runder med 80 bilder hver flyttet kartet i en bue og zoomet inn fra 140 til 56 km og ut igjen. Prøven satte berøringsstatus og endret utsnittet én gang per animasjonsbilde. 95-persentilen for tiden mellom bilder gikk fra 33,3 til 16,7 ms ved draing og fra 50,0 til 16,8 ms ved zoom. Tallene er fra en simulert bevegelse på denne maskinen. `charttest.py` sjekker også berøring med én og to fingre via nettleseren.

## 5.44 Bunnen i den lille kartplotteren (Jonas 09.10.2026)

«Ser så tomt ut når man ikke kan se bunnen i den.» `miniBg` (`ui/03e-miniplot.js`) tegnet 64 × 64 punkter i to blåtoner etter sikker dybde. Nå bruker den den store kartplotterens `chartRaster`, når pakkene er lastet (`dok`):
- Den tegner dybden i kartfargene og dybdelinjene, med høyst 560 punkter i bredden, skalert opp.
- Dybdetall (`miniSoundings`) står omtrent hver 70. CSS-piksel i et rutenett som ligger fast i kartet, slik som `soundingsSvg`.
- Før pakkene har kommet, brukes det gamle grove bildet.
- Det koster rundt 150 ms per bakgrunn i testmaskinen. Bakgrunnen tegnes bare når båten har flyttet seg en femtedel av radien, eller hvert 20. sekund.
- **I tidsbiter** (05.11.2026, laggen 04.11 i backloggen; Jonas: «Det største som står igjen er minikartets bakgrunn i 3D»). En bakgrunn var 70–255 ms i ett strekk på en PC hver gang båten hadde flyttet seg en femdel av radien (3–4 ganger så lenge på telefonen). Raden i `chartRaster` trenger raden over (kanten mot sikker dybde, `prev`/`left`), så radene deles ikke opp, men spres over bildene:
  - `chartRasterJob` (`ui/03-map.js`) setter opp `chartRaster` og gir et steg som gjør én rad i det grove B-spline-gitteret, én bilderad eller 16 rader med dybdelinjer per kall. `chartRaster` kjører stegene ferdig med én gang, så det store kartet (flisene, `chartWhole`) er som før. Med `scr` gjenbrukes tabellene (`VV`, `SV`, `MK`, `CK`, `G` osv.) mellom kallene; minikartet har sine egne (`MINIP.scr`), det store kartet lager nye som før.
  - `miniBg` lager en jobb (`MINIP.job`, `miniGen`: rastret, så kysten og dybdetallene) som tegner på et eget lerret (`MINIP.bg2`). `miniFrame` gir den en bit hvert bilde (15 % av bildet, 4–20 ms; har den stått over 4 s, inntil 30 % og 60 ms), og når den er ferdig, byttes lerretene (`miniStep`). Til da tegnes den gamle bakgrunnen forskjøvet etter båten; den er dobbelt så stor som boksen, så den dekker boksen til båten er en hel radius fra midten av den. Den første bakgrunnen, en ny størrelse, radius eller natt og et hopp over en radius tegnes med én gang som før. Er båten mer enn en radius fra den gamle mens jobben går, gjøres den ferdig med én gang.
  - Som generator ble hele `chartRaster` rundt 13 % tregere (målt med 16 bilder, varmet opp: 788–816 → 899–922 ms), fordi løkkene ble dårligere optimert; med radene som vanlige funksjoner er den som før (gammelt 789–898, nytt 831–877 ms, samme støy), og charttest gir de samme tegnetidene i begge byggene. Bare `miniGen` er en generator rundt stegene.
  - Bildet er det samme: `chartRasterJob` gir de samme bytene som `chartRaster` i det gamle bygget (sjekket med hash for fire steder, dag, natt og fiskekart, også med tabellene gjenbrukt). `MINIP.n2` teller bakgrunnene som er byttet inn.
  - Målt på PC med hele kysten (kart-31), sjarkny med fullt pådrag i 150 s, 800 × 1280, uten 3D-tegning (`#no3d`: i SwiftShader kom det bare et bilde hvert tredje sekund med 3D, og sidens tidtakere sultet, så båten hoppet et spillminutt om gangen og bakgrunnen ble tegnet med én gang), `tick` og `miniPaint` drevet fra bildene. Tallene er hvert sammenhengende kall i minikartet (`miniPaint` og bitene):

  | Sted | Over 50 ms før → etter | Over 100 ms | Lengste |
  |---|---|---|---|
  | Skjervøy (69,96° N 20,02° Ø) | 45 → 1 | 26 → 0 | 235 → 78 ms (fiskeekkoet, `heatDrawInto`; den lengste biten er 45 ms) |
  | Bodø (67,29° N 14,30° Ø) | 40 → 0 | 18 → 0 | 255 → 23 ms (med den endelige koden; 33 ms med generatoren) |
  | Stavanger (58,98° N 5,55° Ø) | 23 → 0 | 19 → 0 | 231 → 29 ms |
  | Kristiansand (58,05° N 8,05° Ø) | 32 → 0 | 24 → 0 | 220 → 24 ms |

  Skjervøy, Stavanger og Kristiansand er målt med `chartRaster` som generator (samme oppdeling og samme bilder, før radene ble vanlige funksjoner). Det som står igjen over 20 ms, er en rad der en kartblokk pakkes ut første gang (`mapBlock`), og fiskeekkoets bilde (`heatDrawInto` → `heatShown`, 78 ms én gang ved Skjervøy).

Rederi-appen har også fått regnskap med lånene (tilbakemelding #9): resultat, hvert lån (restgjeld, rente, terminbeløp, neste trekk, betalte renter i `L.intPaid`, telles fra 09.10.2026) og en balanse med flåtens verdi (`vesselValue`), konto, gjeld og egenkapital.

## 5.44b Tegnetiden (Ø3a, 07.11.2026)

Startmeldingen for Ø3a i `docs/planer/koen.md` (steg 21): «`charttest` tegnetiden i fjordutsnittet: 2,7 s mot grensen 2,5 s (`chartRaster` er flaskehalsen); finn hva som koster, rett det, og se testen grønn i begge formater.» Med hele kysten i bygget (kart-31) tok fjordutsnittet stående 2 508 ms med CPU-en strupet 4×, rødt mot grensen 2,5 s. Profilen (CDP, stående 800 × 1280, CPU 4×): `pixRow` 868 ms, `deep` 418 ms (fem oppslag i 25 m-masken per piksel), `mapBlock` 227 ms og `inFrame` 202 ms av rundt 1,9 s i JavaScript; i regionen også `simAt` 294 ms og `rcell` 309 ms.

- **`chartRasterJob` (`ui/03-map.js`) spør kartet én gang** for det som er det samme langs en kolonne, en rad eller i en celle: om punktet er i rammen (`inFrame`: rammen og de to landlagenes utstrekning, per kolonne og per rad), flisa (`simAt`, per kolonne og rad), landet dypt inne i masken (`deep`, per 25 m-celle der en celle har flere piksler), og B-splinens sum langs en rad av dybdeceller (per rad av celler og kolonne av piksler, der en celle har flere piksler). Samme tall i samme rekkefølge. En celle som ikke er inne, kaster som før hver gang den blir spurt etter, og holdes ikke (pakken kan ha kommet mellom to steg i minikartets jobb). Med `scr` gjenbrukes også de nye tabellene (`IFX`, `TXC`, `MXC`, `DM`, `HC`, `HOK`).
- **`rcell` (`core/01b-mapdata.js`) leser en celle i blokka den har fra før uten divisjonene:** blokkas første celle (`ox`, `oy`) holdes ved siden av `bx` og `by`. Gjelder alle leserne av rasterne. Enhetstest `tests/unit/rcell.test.mjs`.
- **`coast0` i full oppløsning bare innenfor utsnittet** (`chartPath0In`, `ui/03a-chart.js`): når et lite utsnitt (minikartet i 3D, plotteren der flisene mangler kartpakke, Svalbard) tegnet `coast0` med `b = 0`, ble hele rammens kyst bygd som én `Path2D` første gang. Nå leses ringene én gang (`C0R`), og stien lages av ringene som når inn i en boks rundt utsnittet, i et utsnitt opptil `CHARTV.far` (150 km) der hele stien ikke alt er laget. Boksen er utsnittet og minst en halv utsnittsstørrelse rundt, festet til et rutenett av et halvt utsnitt, så den lages på nytt bare når utsnittet har flyttet seg så langt (gjennomgangen fant at en ny boks for hvert drag kostet 13 ms ved 100 km og 65 ms ved 300 km med CPU-en strupet, mot under 1 ms for å tegne den hele stien når den først er laget; over 150 km og når hele stien finnes, er det som før). Stien huskes med `coast0`-vektoren den er laget av. Hver side som kan krysse boksen, står som den var; et løp av sider som ligger helt bak én kant, går i stedet langs en litt større boks, så viklingen og landet inne er det samme. Den første utgaven klippet med Sutherland–Hodgman og flyttet endepunktene: opptil 5/255 i noen hundre kantpiksler, derfor denne.
- **Målt, CPU 4×, stående 800 × 1280, hele kysten, hele kartet fint (tre malinger):**

  | Nivå | Før | Etter |
  |---|---|---|
  | Regionen (100 km) | 1 837–2 189 ms | 1 454–1 565 ms |
  | Fjorden (20 km) | 1 817–1 872 ms (charttest: 2 508) | 859–1 004 ms |
  | Havna (2,2 km) | 1 446–1 615 ms | 810–904 ms |

  charttest med hele kysten (beste av to malinger, CPU 4×, hele kartet fint): stående fjorden 2 508 → 824 ms, regionen 2 041 → 1 632, havna 1 270 → 906, hele landet 604 → 590; liggende fjorden 2 136 → 1 033, regionen 2 021 → 1 698, havna 1 935 → 1 088, hele landet 728 → 671. Med `scr` eller i `CRS` (flisene i det store kartet, som `chartRaster` tegner én om gangen til slutt) gjenbrukes de nye tabellene, så flisene ikke lager mer søppel enn før.

  Minikartets kyst der kartpakkene ikke er inne (600 × 600, 4 m per piksel), kaldt og varmt: Bergen 7 343 → 154 ms og 0 → 0 ms, Svalbard 4 008 → 123 og 0 → 1, Bergen flyttet 300 m 7 214 → 144 og 0 → 1.
- **Bildet er det samme:** hash av pikslene i 48 utsnitt (hele landet, regionen, fjorden og havna ved Senja; regionen, fjorden og havna ved Bergen, Bodø, Hammerfest og Svalbard; dag, natt og fiskekart; hele lerretet, rasteret alene og som jobb i steg med gjenbrukte tabeller) er byte for byte lik det gamle bygget, med klokka holdt fast og regellaget av (det avhenger av tiden og et budsjett på 25 ms). Minikartets kyst: byte for byte lik ved Bergen og Svalbard, 4 piksler av 360 000 med høyst 2/255 ved Bergen flyttet 300 m (linjene i bildet er de samme; trolig Skias valg av kantutjevning for en annen sti).
- **Står igjen:** «hele landet» i charttest (det første bildet innen 0,6 s) var rødt også før, 604–728 ms. Det meste er regellaget: `chartVectors` tegner 22 198 av 55 567 blokker på 10 km som egne 40 × 40-lerreter (rundt 4 × 4 piksler hver), og `ruLayerBlock` (`core/03e-rules.js`) bygger nøkkelen med `ruZlicKey()` og `ruMD()` for hver blokk; `RU_LAYER` holder bare 400 blokker, så hele landet regnes på nytt over flere malinger. `chartVectors` (Ø11.6 eier `ui/03-map.js`) og `03e-rules.js` (Ø10) var ikke Ø3a sine; se backloggen.
- **Regellaget på «hele landet» (Ø3c, 09.11.2026):** nøkkelens hale (båten, redskapet, sonelisensene, bladet og datoen) lages én gang per maling (`ruLayerTail`), og blokkene holdes etter tall under den (`RU_LAYER`, en ny hale tømmer lageret); før ble halen laget for hver av 55 567 blokker, med `ZLIC.filter(zoneLic)` og `gDate`. Budsjettet på 25 ms spør klokka bare til det er brukt opp. Bildet er det samme (de samme blokkene med de samme verdiene). charttest med hele kysten, CPU 4×, det første bildet av «hele landet»: liggende 636 → 475 ms, stående 590 → 476 ms; grønn i begge formater. Blokkene tegnes fortsatt som egne 40 × 40-lerreter; det trengtes ikke for grensen.

## 5.45 Søk i kartplotteren (Jonas 09.10.2026)

`ui/03f-search.js`. Forstørrelsesglasset (`#zsearch`) over båtknappen åpner et søkefelt (`#srch`).
- **Hva som finnes:**
  - Spillets steder: mottak, verft, butikker, rorbuer og naustet.
  - Sjøkartets navn: tettsteder, fjorder/sund/bukter, øyer, topper/nes. Det gjelder kjernens `names0` overalt og kartpakkenes `names` per flis.
  - En posisjon i desimalgrader («70.99 24.87»).
- **Navnene kommer fra én liten pakke** (issue #1082, 26.12.2026). Bygget trekker ut navneavsnittet fra hver sjøkartpakke byte for byte (`tools/map/navnpakke.mjs`, kalt fra `build.mjs`) til `map/navn-<hash>.wasm`, ført i manifestet som `kind:'navn'` med flisene den dekker.
  - Søket leser hver flis derfra med samme `mapVec` og `chartNamesOf` som fra flisens egen sjøkartpakke (`srchNavn`, `srchTiles`).
  - Før hentet feltet alle sjøkartpakkene for kysten, 62 pakker og 12,1 MB. På Senja er navnepakken 20,7 KB mot 204 KB; for hele kysten er den målt på kartutgaven kart-31 (27.12.2026, `navnPakke` kjørt på `tools/map/out/release/kart-31/game`): 839 KB for 266 sjøkartruter på til sammen 9,5 MB, gzip sparer nesten ingenting (navnene er alt komprimert). Mens navnepakken ikke er kommet, eller om den feilet, søkes sjøkartpakkene som alt er lastet (`srchItems`).
  - Et bygg uten navnepakke henter sjøkartpakkene som før, tre om gangen, og listen sier hvor langt den har kommet.
  - Listen tegnes når skrivingen tar en pause på 120 ms; Enter tegner med en gang.
  - Tester: `tests/unit/navnpakke.test.mjs` (de samme bytene per flis) og `tests/navnsok.py` (å åpne feltet henter navnepakken og ingen sjøkartpakker, og søket kjenner de samme navnene).
- **Rekkefølge:**
  1. Navnet selv. Det gjelder også med bestemt form, så «mefjord» finner Mefjorden.
  2. Navnet begynner på det som er skrevet.
  3. Et ord i navnet begynner på det.
  4. Navnet inneholder det.
  
  Innenfor hvert trinn kommer spillets steder foran kartnavnene, og nærmeste foran.
- **Valgt sted:** kartet går dit, med en ring (`srchSvg`) og et kort med «Autonav hit» og «Lagre merke».
  - «Autonav hit» går til stedets kai. For et tettsted eller en øy går den til nærmeste kai innen 4 km, ellers til punktet (`leiaTo`).
- Test: `tests/searchtest.py`.
- Svakt: like navn langs kysten skilles bare ved avstanden fra båten og typen.

## 5.46 Veiene blinket i kartplotteren (video fra Jonas 09.10.2026)

Tromsøyas gater kom og gikk i kartplotteren. `vecPrune` slapp vec-flisene som lå langt fra punktene den fikk. Båten ber om det med bare sin egen posisjon (`05-vessels.js`, 120 km), og 3D-visningen med øyet. Med båten på vei mot Båtsfjord ble flisene under kartet sluppet. Kartet ba om dem igjen (`vecWant`), de kom, og så ble de sluppet på nytt.

Nå tar `vecPrune` alltid med midten av kartplotteren når den er åpen. Kontroll: med kartet over Tromsø og båten ved Båtsfjord sto 3 666 veier igjen etter en runde med `vecPrune`, mot 0 uten. Det er målt med `KYST_VEC=1`, fordi vec-pakkene bare er med i bygget da.

- **Fangstfeltene uten sirkel** (Jonas 28.10.2026: «Fjern sirklene for fangstfelt langs hele kysten. Bare navn på felt langs hele kysten er ok, men det skal ikke vises som en definert sirkel»): `renderStatic` i `ui/03-map.js` tegner bare feltets navn. Fra Ø14 F4 (08.11.2026) gjelder det alle feltene langs kysten likt, fra `view.z ≥ 2` (5.47b).

## 5.47 Mindre støy i kartet: navnene med prioritet og navnet ved trykk (E1–E2, Jonas 02.11.2026)

Jonas, med et bilde fra Hammerfest: «Vi må passe på at ikke blir alt for mye info og navn på kartet som overlapper hverandre slik at det bare blir støy.» Valgene 1A, 2A og 3A i `docs/planer/kart-etiketter.md`.

- **Én runde for navnene (E1, `renderStatic` i `ui/03-map.js`):** navnene samles (`lbl`) og settes i prioritetsrekkefølge:
  0. stedsnavnene av rang 0 (de største øyene, byene og fjordene), som før: de er få, og de er det man finner fram etter. Uten dem forsvant «Senja» under et mottaksnavn i regionkartet (`charttest`). Det er et avvik fra 2A, der stedsnavnene kom etter havnene.
  1. handelsstedene (mottak, butikk, verft, naust)
  2. dine merker og fangstmerkene
  3. rorbuene
  4. havnene
  5. de navngitte feltene (fra Ø14 F4 08.11.2026 bare fra `view.z ≥ 2`, med taket i 5.47b)
  6. dybdetallene og resten av stedsnavnene

  Et navn som ville dekke et annet, tegnes ikke. Ikonet står, og navnet går i `LBLHID`.
- **Havnene (3A):** en havn får ikke navn når et handelssted innen 1 km har samme stedsnavn først, eller når en havn med samme navn står innen 1,5 km.
- **AIS-navnene (`renderDyn`, 1A):** fiskebåtene (kystflåten, Senja-flåten og havflåten) får navn bare når de er ute, ikke i havn, og bare når kartet er under 4 km høyt. Navnene viker for alt det statiske laget satte (`LBLBOX`) og for hverandre. Spillerne og den valgte båten får alltid navn.
- **Navnet ved trykk (E2, `tapName`):** et trykk på et ikon som står uten navn, viser navnet i en mørk boble i 2,5 sekunder. Trykket gjør ellers det det gjorde før (ruta). Trykk på en båt gir AIS-kortet, og trykk på en annens redskap gir redskapskortet.
- **Test:** `tests/etikett.py` (med vec-pakkene): Hammerfest, Bergen og Tromsø i begge formater. Ingen navn overlapper, fiskebåtene i havn står uten navn, og trykket viser navnet og tar det bort igjen.
- **Større ikoner som viser hva stedet er** (Jonas 02.11.2026: «Kan du gjøre iconer litt større slik at de er lettere å se for brukerne? Lag det gjerne også slik at ikonene er relevante for hva de står for»): handelsstedene er 19 px tvers over nær inne (før 12,5), havnene 15 px (før 10) og rorbuene 16 px (før 11).
  - Mottaket: fisk med øye på blå sirkel.
  - Butikken: krok med øye og mothake på oransje firkant.
  - Verftet: båt på slipp med styrehus på grønn sirkel.
  - Naustet: brunt naust med de brede portene.
  - Havna: anker (`anchorPath`) på grønnblå sirkel.
  - Rorbua: rødt hus med dør på tre pæler.
  - Navnene står ett ikon og 5 px til høyre for ikonet.

## 5.47b Feltnavnene i kartet: bare navnet, og først når du er nær (Ø14 F4, 08.11.2026)

Jonas 07.11.2026 (V4 C i `docs/planer/fangstfelt.md`): «navnet på feltet kan stå men aldri tettheten på fisken.» Jonas 08.11.2026: «Senja sine felt skal fungere akkurat likt som alle de andre fiskefeltene i landet og ikke være en fast sirkel.»

- **Hva som tegnes** (`renderStatic` i `ui/03-map.js`, etter handelsstedene, merkene, rorbuene og havnene, før dybdetallene og resten av stedsnavnene): Fiskeridirektoratets fiskeplasser (`k = f`) de største først, så gyteområdene og oppvekst- og beiteområdene (`k = g`, `o`) med lavest prioritet, i samme skrift (`lbl-felt`, kursiv, 10 px, `data-k` med slaget). `feltIn(…, true)` i `core/01e-marks.js` gir dem i den rekkefølgen. Navnet er kartets (`f.n`, kortet ved skråstrek eller etter 28 tegn med «…»); de fire uten navn tegnes ikke.
- **Først fra `view.z ≥ 2`** (før 1). Senjas seks navn (`GROUNDS`, før fra `view.z ≥ 0,5` med forrang og større skrift) tegnes ikke lenger for seg; fiskeplassene på Senja følger regelen over.
- **Taket** (`FELT_CW`, `FELT_CH`, `FELT_PX`, `FELT_MAX`): ett navn per celle på 110 × 22 piksler, høyst ett per 13 000 kvadratpiksler av kartet (25 på en telefon i 390 × 844, 79–80 i 1280 × 800) og aldri over 80, og aldri over et navn som alt står. Boksen et feltnavn tar, går fra 8 px over punktet til 6 px under, fordi stedsnavnene over henger nedstrekene sine under sin egen boks (Knappskog over Kolltveitosen i Bergen). Ingen merking etter sesong, fisk eller arter.
- **Trykket** (`tapName`, `LBLFELT`): et trykk på et feltnavn som står, eller innen 10 px av et felt som ikke fikk plass (0,6 av ikonenes 16 px, så et trykk på åpen sjø der feltene ligger tett sjelden gir en boble), viser hele navnet (`f.nf`) og slaget med kilden på en linje til i boblen: «Fiskeplass», «Gyteområde» eller «Oppvekst- og beiteområde» · «Fiskeridirektoratet» (`FELT_KIND`). Ikonene uten navn (`LBLHID`) går foran, og når to navn ligger inntil hverandre, vinner det nærmeste. Aldri arter, måneder eller tall. Boblen holdes inne i kartet. Trykket setter også et rutepunkt, som for ikonene (E2).
- **Målt** (`tests/etikett.py`, med `dist-vec` og hele kysten, 08.11.2026): se tabellen i `docs/planer/fangstfelt.md` F4. Ingen feltnavn under `view.z` 2 noe sted, heller ikke på Senja.
- **Står igjen til Jonas:** tettheten på Pad 3 (backloggen 10.5 «Feltnavnene (B2)»).

## 5.48 Vikeplikten i kartplotteren og det lille kartet (Ø11.1, 06.11.2026)

Ved fare for sammenstøt (CPA under grensa, TCPA under 6 spillminutter) tegner kartplotteren en ring rundt den andre båten, hennes vektor og din fram til CPA, en stiplet linje mellom de to punktene der, og «CPA 80 m · om 40 s» ved ringen (`sjvChartSvg` i `renderDyn`, med farger i SVG-en selv, rødt når du viker og gult når den andre viker). Det lille kartet tegner det samme (`miniSjv`), med ringen på kanten når båten er utenfor kartet, over GPS-feltet nederst. AIS-kortet har raden «Navigasjonsstatus» (underveis med motor, driver fiske, til ankers, fortøyd, ikke under kommando) og «Vikeplikt» øverst for den båten som er varslet. Reglene står i `docs/systemer/sjofart-og-lover.md`.

- **Kysten for hele rammen sier fra når den kommer (12.11.2026).** `chart0` hentes fire sekunder etter oppstart (`chart0Load` i `ui/11-boot.js`). Et kart som ble malt mens den hentingen gikk, ba ikke om noen egen (`chartPath0`), så ingenting malte det på nytt da pakka kom, og hele landet sto uten land til kartet ble flyttet. `chart0Load` kaller nå `chartCame`. `charttest` har sjekken («hele rammens kyst (chart0) som kommer mens kartet står oppe, males inn av seg selv»).

## En rute som står fast ved kaia, tas bort (25.11.2026)

- **Det spillerne meldte** (tilbakemeldingene 262, 307, 341, 375, 386 og 406, 20.–24.11.2026): «får ikke slettet waypoints», «hele ruta har låst seg», «får meg ikke ut av havna». Fem spillere trykket «Sitter båten fast?» med båten i havn og en rute i gang (hendelsen `unstuck` med `st: port` og `plan: true`, uten jobber, lossing, bunkring eller skift).
- **Hvorfor de satt fast:** med en plan på en fortøyd båt kan ruta verken endres eller slettes i kartplotteren (`canEditDraft` i `ui/03b-route.js`), og dokken viser «Kast loss» og «Avbryt» bare når planen har en avgangstid (`depAt`). Uten avgangstid seiler ingenting ruta, og ingen knapp tar den bort.
- **Sikkerhetsnettet** (`core/05-vessels.js`): `planPortStuck()` er sann når båten ligger i havn med en plan uten `depAt` og kaia ikke er opptatt (`portBusy`). Minuttsteget kaller da `planPortFree()`: ruta tas bort (ingen utkast lages av den), loggen sier det, og hendelsen `plan_port` sendes med det ruta var (`idx`, antall punkter, `ops`, `ret`, `halt`, `mob`, `p2`, om den endte i havna hun ligger i, og om `depAt` var null eller manglet). Driftsplanens rute (`ops`) røres ikke, bare meldes én gang.
- **Årsaken er ikke funnet.** Alle veier fra kaia ender i `depart()`, som kaster loss, setter `depAt` eller tar planen bort, og `dock()` nuller planen. `plan_port` skal vise hvilken rute som blir stående; da rettes årsaken og nettet blir stående som vakt.
- Enhetstesten er `tests/unit/ruteikai.test.mjs`.

## Radarbildet (steg 181, 01.12.2026)

Jonas 01.12.2026: «Det må være mulig å skru av og på radarbildet i kartplotteren.» Plan: `docs/planer/radar.md`; sjøveisreglene med radar: `sjofart-og-lover.md` 4.3b.

- **Laget** (`ui/03h-radar.js`): et lerret `#radcv` over varmekartet (`#heatcv`) og under vektorkartet, så navn, rute og båt står skarpt over. Bare når 2D-plotteren vises, båten har radar (`radarKind`), den er ute av havn, fanen er synlig og `S.settings.radar` ikke er `false` (på som standard). Ellers går ingenting, bare sjekken hvert sekund (`radarPaint`).
- **Sveipen** går 24 omdreininger i minuttet i ekte tid (antennen er en ting om bord, ikke en klokke i verden). Hver av de 360 peilingene den passerer, ses på nytt: kysten forut gir ekko høyst fire steg (av 80) dypt, og alt bak ligger i skyggen (`radarSpoke`; fjellene bak som en ekte radar ser over, er utelatt). Landet leses med kysten med detalj der pakken er inne, ellers kjernens 200 m; radaren ber aldri om en pakke (`radarLand`).
- **Utseendet** etter Geminis vurdering 01.12.2026: landet tegnes ugjennomsiktig i sitt eget bilde, fylt og strøket med runde hjørner (halvt steg bredt), så trappetrinnene flyter sammen, og legges over kartet med 62 % dekning i dyp oransje (`#ff7a00`), som skiller seg fra kartets brune land. Ringene er sterkere (62 %, 1,5 px), gløden bak sveipen 24 %, CPA-teksten 13 px. Knappene i plotterens innstillinger er 48 px høye (`#plotSet .seg button`).
- **Strålebredden** smører ekkoet: kuppelen 3,9° (±2 peilinger), den åpne antennen 1,9° (±1). Kuppelen viser 6 nm, den åpne antennen og skipets 8 nm. Ringene på skalaen og halve.
- **Båtene** (`radarTargets` på kartets AIS-liste `AISNOW`, fire ganger i sekundet): innen det radaren ser av en båt så lang, ikke bak landets skygge, males når sveipen passerer, med de seks siste ekkoene som et spor som blekner.
- **ARPA:** fare for sammenstøt (CPA under grensa, TCPA innen varselvinduet, `SJV.TW` eller `SJV.TWF` i tåke; `radarDanger`) gir rød ring, kursvektor for seks spillminutter og «CPA … m · … min».
- **Bryteren** «Radarbilde · 6 nm På/Av» under Innstillinger (`echoSettings` i `ui/07-guide.js`, `act === 'radar'` i `ui/08-actions.js`).
- **Kostnaden:** høyst 20 bilder i sekundet (45 ms mellom), landet som ett bilde (et lerret utenfor skjermen i kartets mål, høyst 1 600 px, bygd på nytt når skalaen endres eller båten er en femtidel av skalaen fra midten), noen peilinger per bilde. Målt i `tests/radartest.py` (SwiftShader, 1280×800): median 0,8 ms per bilde, p90 1,1 ms, høyst 1,5 ms; med CPU ×4 median 4,2 ms, p90 9,2 ms, høyst 15 ms; 19 bilder i sekundet. Under zoom (skalaen 2 % hvert 50. ms i 2 s) bygges landbildet på nytt bare 3 ganger på 29 steg, og et nytt bilde tegnes 60 peilinger per bilde i et eget lerret mens det gamle vises skalert, så det verste bildet er 4,9 ms (før: alle 360 på én gang, 33,6 ms; funnet av kontrollen). Ikke målt på en ekte telefon (`docs/spill-dette/181-radar.md`).
- - **Stikkprøve** 01.12.2026 (`/stikkprove`): Bergen, Hitra og Hammerfest (nattkart) viser alle 360 peilinger med landekko, under 3 ms per bilde, ingen sidefeil. Bygget hadde bare Senja med detalj, så de tre stedene brukte kjernens 200 m-land, og ekkoet treffer kysten grovere der enn der kystpakken er inne.
- **Fugleflokkene** (steg 182, `radarFlocks` i `core/12r-radar.js`, `RADV.fl` i `ui/03h-radar.js`): sjøfuglflokkene (`fuglFlocks`, `core/12s-fugl.js`) innen fuglemodusens rekkevidde, kuppelen 2,5 nm og den åpne antennen og skipets 6 nm (kildene: radomer 1,5–3 nm, åpne antenner 5–8 nm; `docs/planer/radar.md`), litt lenger for store flokker og ikke bak land, står som 3–14 små ekko som males på nytt med tilfeldig spredning hver gang sveipen passerer og blekner gjennom omdreiningen (Raymarine: fugleekko kommer og går med korte spor). Bryteren «Radarbilde» gjelder dem også. Flokkene ses hvert annet sekund.
- **Er de verdt å gå til?** Målt ved Senja (`tests/fugletest.py`, 02.12.2026): overflatefisken der en flokk står, er 1,54–1,67 ganger tilfeldige sjøpunkter innen 9 km, og juksa tar 1,37–1,56 ganger så mye om sommeren og høsten (i januar står flokkene over silda, som juksa ikke tar) (`docs/planer/radar.md`, «Målingen i R2»).
- **Bøyestengene** (steg 183, 02.12.2026; `radarBuoys` i `core/12r-radar.js`, `RADV.bo` i `ui/03h-radar.js`): begge endene av rederiets eget redskap i sjøen (alle båtene, `S.sets`) og av et sett som driver, der det har drevet (`s.drift`), står som punktekko som males når sveipen passerer og blekner gjennom runden: minst rundt 22×10 px (strålebredden på tvers når den er bredere), 80 % dekning og en mørkere kant, så ekkoet stikker ut rundt kartets egne bøyemerker i samme oransje og holder seg på den lyse sjøen i sollys. Geminis vurdering 02.12.2026 kunne ikke skille et ekko på 10×6 px fra merkene. Ikke det som er tapt for godt, ikke bak land, ikke andres redskap. Rekkevidden er radarreflektorens: `radarReflKm`, kuppelen rundt 1,7 nm og den åpne antennen rundt 2,3 nm i rolig sjø, kortere i grov sjø (sjøekkoet, regel 6 b iii og iv). Uavhengig av sikt og lys, så de står også i tåke og mørke; bryteren skjuler dem med resten av bildet. Redskapet som driver, og funnet med radar: `redskap.md`, «Redskap som driver».
- **Nedbøren** (steg 184, 15.12.2026; `radarWxField`, `radarWxAt`, `radarWxPath`, `radarWxHide`, `radarRainKm` i `core/12r-radar.js`, `radarWxNeed`, `radarWxSpoke`, `radarWxPaint` og `RADV.wx` i `ui/03h-radar.js`): byger, regn og snø står som myke, flekkete ekko under landet og de andre ekkoene: lys gul på de mørke kartene (natt og fiskekart; `RADV.COL.rain`, 255/200/70, høyst 70 % dekning) og mørkere oker på dagkartet (`RADV.COL.rainDay`, 195/125/15, høyst 55 %; `radarRainCol`). Fargen står i linja under Innstillinger. Geminis vurdering 15.12.2026 ga den lyse fargen 2 av 5 i kontrast på dagkartet (den lignet kartets lyse land og forsvant mot den hvite sjøen i sol) og 4 av 5 om natta; oker var dens forslag innenfor radarens varme farger (den foreslo også stålblå, som ikke ble valgt fordi ekkoloddets svake ekko og kartets dybdekurver er blå). Feltet er et rutenett på 48 × 48 celler over skalaen (kuppelen rundt 460 m per celle, den åpne antennen rundt 620 m), bygd på nytt hvert tredje sekund, når klokka har gått to spillminutter eller båten har flyttet seg en celle. Hver peiling ses på nytt når sveipen passerer, som landet: ekkoet blir svakere jo lenger unna (regnet fyller strålen, så ekkoet faller med kvadratet av avstanden), regnet på veien demper det bak, og ingenting bak landets forside (skyggen). Uavhengig av sikt og lys; bryteren skjuler det med resten. Hvordan feltet lages av været: `vaer-og-hav.md`, «Nedbøren på radaren».
  - **Hvor langt:** moderat regn (feltet 0,5) ser kuppelen til 5 nm, den åpne antennen til 8 nm og skipets egen til 9 nm (skalaen er grensa); kraftig nedbør lenger, med roten av ekkoet, lett nedbør kortere (`radarRainKm`). Anslått fra radarlikningen for regn som fyller strålen (den mottatte effekten som sendeeffekt × antennevinning × Z / r²): den åpne antennen har mer effekt og vinning.
  - **Det regnet skjuler** (regel 6 b iii, Lovdata FOR-1975-12-01-5, lest 15.12.2026: «Virkning av sjø, værforhold og andre forstyrrelseskilder på radarobservasjoner.»): en båt, en bøyestang eller en fugleflokk males ikke når regnekkoet rundt den er sterkere enn det som kommer tilbake av ekkoet dens (`radarWxHide`: 1,1 × feltet × km² × strålens grader mot målets m², en båt på 10 m 10 m², stanga 2, flokken 1), eller når regnet på veien har tatt så mye at den er utenfor rekkevidden (rekkevidden går med fjerderota av effekten). Regnekkoet vokser med volumet strålen lyser opp, så kuppelens brede stråle har mer av det enn den åpne antennen (Port Technology, «Effects of rain on performance of maritime radars», lest i søkemotorens sammendrag 15.12.2026; nettstedet svarte ikke fra økta). Dempingen på veien: ITU-R P.838-3 ved 10 GHz, horisontal polarisasjon, γ = 0,01217 R^1,2571 dB/km hver vei, med feltets 1 som 30 mm/t. Slik blir det: kuppelen mister en stang rundt én km inn i moderat regn og en båt på 10 m rundt 2 km inn i kraftig regn; den åpne antennen ser båten nærmere gjennom regnet.
  - **Bare bildet:** en båt regnet skjuler, males ikke, og da står heller ikke ARPA-ringen og CPA-teksten for henne i bildet. Autonav og vikeplikten (`radarSeesTarget` i `sjvEval`) og funnet av redskap som driver (`radarGearScan`) er som før og leser ikke nedbøren (valgt i steg 184; snus ved å gi `radarSeesTarget` og `radarSeesBuoy` feltet). Autonav kjenner båtene i tåka også uten radar (valget fra R1), så det endrer ingenting der.
  - **Bygene sklir ikke:** hvert vindu av bygemønsteret beholder vinden det startet med, så bygene går jevnt også når vinden snur under dem (kontrollen i steg 184; før fulgte hele mønsteret vinden nå og gled sidelengs). Det som havner utenfor ringen når båten flytter seg, tas bort, og regnet klippes til ringen. En peiling som ikke er sett ennå etter bytte av radar, tegner ikke regn (skyggen er ikke kjent). Hvert vindu henter vinden der båten var da bildet først spurte (`RADV.wx.wc`), så mønsteret hopper ikke når båten krysser til et annet værsted. Har kartet vært lukket mer enn fem spillminutter, starter bildet tomt i stedet for å flytte gamle byger. Kornet i ekkoet trekkes én gang per celle per omdreining (`h2`), så cellene nær båten, som ligger under mange peilinger, ikke flimrer (`/code-review` 15.12.2026).
  - **Kostnaden:** målt i `tests/radartest.py` med kraftig regn over hele bildet (se «Målingen i R4» i `docs/planer/radar.md`).
- Ikke med ennå: radarbildet i den lille plotteren og på skjermen i styrhuset i 3D, andre spilleres redskap i bildet.
- **Hva fargene betyr, og fuglen i magenta (Discord 10.12.2026, Jonas' valg 12.12.2026):** spillerne skjønte ikke hva det oransje feltet var. Under Innstillinger, ved «Radarbilde», står nå en linje med fargene (land, båter, rød ring for fare for sammenstøt, sjøfugl over fisk, egne bøyer; `ui/07-guide.js`, `.rdleg`). Varekortene (`ui/05a-itemcard.js`) og håndboka (`lex_elektronikk`) sier hva radaren gir. Fugleekkoet var ravgult og druknet i landets oransje; det er nå magenta (`RADV.COL.bird`), ikke grønt, som er ekkoloddets fisk. Landets dekning (`LANDA` 0,62) er uendret.
- **Esc (Discord 10.12.2026):** én lytter på vinduet i `ui/08-actions.js` lukker det øverste laget: Innstillinger, telefonen, dagboka, skuffen, rutelista og til sist kartplotteren (som «Lukk», ikke når 3D ikke kunne starte). Tekstfelt og søket beholder sine egne; med en dialog åpen lukker Esc ingenting under den, og kortet over det lille kartet lukkes alene (etter den uavhengige kontrollen samme dag). `tests/esctest.py`.

## Ønskene fra Discord, andre runde (12.12.2026, Jonas: «Kjør på med de små ønskene fra Discord»)

- **Redskapsnavnene på det lyse kartet:** line-, garn- og teinenavnene (`lbl-gear`, `gearSvg` i `ui/10-gear-ui.js`) får mørk tekst med lys kant på dagkartet (`#map.nav .lbl-gear` i `styles.css`), som havnenavnene og de egne merkene (#462); nattkartet og fiskekartet beholder den lyse teksten.
- **Ruta mens båten fisker:** `canEditDraft` (`ui/03b-route.js`) og `addWaypoint` (`ui/03-map.js`) slipper også gjennom `fishing` uten en plan i gang. Fisker båten på et punkt i en rute, også det siste, har panelet knappen «Endre ruta» (`planedit` i `ui/08-actions.js`): resten av ruta blir utkast med `routeRest`/`routeKeep`, planen tas bort, og hun fisker videre med de samme timene. «Kast loss» er sperret mens hun fisker, med en linje om hvorfor; etter fisket ligger hun stille med ruta klar. `tests/rutestopp.py` del 6.
- **Linesettingen** (`setModeStart` i `ui/03d-setmode.js`): en line starter på én stamp (ikke autolina, ikke teinene), og + legger til. Kartet rammes inn på nytt bare når enden av lina har gått ut av bildet (`setCount`). `tests/docktest.py`.
- **Rederiets andre båter** (`renderDyn` i `ui/03-map.js`): hver av dem står med et mindre båtmerke i rederiets blå (`.boat.own2`) og navnet sitt, ved kaia eller til sjøs. Å trykke på merket for å følge båten er ikke bygd; det gjøres som før under Om bord › Mannskap og drift. `tests/flatefangst.py`.

## Driftvektoren (13.12.2026, Magnus: «Show boat drift vector while laying still / fishing. Based on wind, current, upgrades, etc.»)

- Når båten ligger stille (ligger, fisker, tom for drivstoff) og driver minst 0,05 knop, tegner kartplotteren en stiplet pil fra båten dit hun er om en halvtime, med «Drift 0,6 kn» ved spissen (`driftSvg` i `ui/03-map.js`, klassene `.drift` og `.lbl-drift`, lyse i plottermodus). Det lille kartet over 3D tegner samme pil uten tekst; farten står i GPS-linja (`miniDrift` i `ui/03e-miniplot.js`). Pila er minst 28 px (22 px i det lille kartet), så retningen synes også i svak drift, og spissen holdes inne i utsnittet (i det lille kartet over GPS-linja, som `miniSjv`); lengden er da ikke lenger en halvtime. Teksten er en boks de andre navnene i `renderDyn` holder seg unna, og på det lyse kartet har den faste farger (`#map.nav`), så den ikke blir lys på hvitt med telefonen i mørk modus. Kontrollen 13.12.2026 fant de tre.
- Pila viser retningen og farten, ikke hvor hun er om en halvtime: med noen ved roret kjøres hun opp igjen over feltet etter 400 m. Den leser driften kjernen faktisk flytter båten med (`driftVec` i `core/16b-dyn.js`: minuttets `b.drv` fra `lieDrift`, ganget med `DRIFTV.min` = 30): vinden, bølgedriften, tidevannsstrømmen (ikke kyststrømmen, som ikke bærer en båt i ro) og drivankeret. Ingen pil til ankers, i havn, under seiling, mens redskapet settes eller dras (`b.gop`, sjekket i `driftVec` selv, så pila går samme øyeblikk), mens motoren kjører henne opp over feltet (`b.drv.up`), når hun holdes unna land eller ligger mot det, og i veiledningen (der driver hun ikke).
- **COG i det lille kartet** (samme dag, Magnus): GPS-linja under det lille kartet og den minimerte stripa viste farten over grunn med styrekursen, så det sto «0,6 kn 331°» under en pil som pekte 210°. `GPS3D.cog` (`cogUi`, F8b) ble regnet ut, men bare tekstboksen `#gps3d` leste den. Nå står «COG 210°» ved siden av når kursen over grunn er minst 3° fra styrekursen ved minst en halv knop, som i kartplotteren; på egen linje når det ikke er plass.
- Sjekken er `tests/unit/driftvektor.test.mjs` (sett rød før: `DRIFTV` fantes ikke).
