# Lik fangst uansett enhet (FM1 og FM2)

Spørsmålet (Jonas 16.12.2026, ordene skrevet av Codex og sendt videre av Jonas): «Første fase skal kartlegge og bevise årsaken til forskjellene i fangst ved samme forutsetninger, inkludert ulik hastighet på innlasting av kartdata, prosessorkapasitet og åpent/lukket spill. Ingen endringer i fiskerimodellens balanse før vi har gjennomgått resultatene.»

Bakgrunnen: verden er felles, og tiden går når spillet er lukket (`CLAUDE.md`). En spiller med en treg telefon skal ha samme fiske som en med en rask maskin, og et spill som står åpent, skal fiske som et som er lukket og tatt igjen.

## Fase 1 (FM1, steg 266, 16.12.2026): det som er målt

Sjekken er `tests/fangstlik.py`. Den spiller samme plan med samme båt, plass, redskap, tid og frø: S9 i `driftsplan2test`, en sjark i Finnsnes med line 2 + 2 i 6 timer og én juksaplass, tre døgn, frø 39. Hver måte går i en egen side, først én kjøring som ikke telles, så N kjøringer. `lukket`, `lukketl`, `lukketvs` og de første fem `lukketv` gikk med en første versjon av innhentingen (50 ms mellom hver tur, uten grensa på 250 ms); den siste versjonen gjør som spillets klokke (250 ms om gangen, hvert 200. ms). Uten et veisøk som venter, gir de samme resultat. Hver kjøring starter fra nøyaktig samme tilstand (hele `S` satt tilbake, som når en lagring lastes). Hvert spillminutt gir en linje i et spor: tilfeldige trekk så langt, rommet, båtens plass og status, kartpakkene som er inne, planens steg og hva den venter på. To kjøringer sammenlignes minutt for minutt. `python3 tests/fangstlik.py [måte …] [--n N]` med `KYST_LITE=1`. Loggene ligger i `tests/out/logs/fangstlik*.txt`.

Tallene er fangst i kg (landet pluss det som er i rommet) etter tre døgn, én verdi per kjøring:

| Måte | Hva | Fangst, kg | Avvik |
|---|---|---|---|
| `rask` | Kartpakkene rundt hele planen inne først, minuttene i ett strekk | 1 535 · 1 535 · 1 535 · 1 535 · 1 535 | grunnlinja |
| `aapen` | Som `rask`, men sidens egne bilder slippes til hvert tiende minutt (åpent spill) | 1 535 × 5 | ingen |
| `kald` | Bare pakkene oppstarten la inn, åpent, uten sperre | 1 535 × 5 | ingen |
| `langsom` | Sim- og kartpakkene tatt bort og hentet på nytt med 1,5 s forsinkelse hver; minuttene spilles bare når `simAreaReady()` sier ja, som i spillets egen klokke | 1 535 × 5 | ingen (ventet 61–62 ganger, 3,1 s per kjøring) |
| `strupet` | Som `aapen`, prosessoren strupet 6 ganger (CDP `Emulation.setCPUThrottlingRate`) | 1 535 × 5 | ingen (25–34 s per kjøring mot 4,5) |
| `lukket` | Åpent ett døgn, 30 timer tatt igjen som `catchUp` gjør det (`playMinutes(n, true)`), så åpent | 1 536 · 1 535 · 1 535 · 1 535 · 1 535 | 1 kg i én kjøring |
| `lukketl` | Som `lukket`, men pakkene tatt bort og hentet sakte rett før de 30 timene | 1 536 · 1 535 · 1 535 · 1 535 · 1 535 | 1 kg i én kjøring |
| `lukketv` | Som `lukket`, men planens etapper (`o.legs`) glemt rett før de 30 timene, så avgangen må finne veiene mens tiden tas igjen | 1 520 · 1 500 · 1 500 · 1 500 · 1 500; med sjekkens siste versjon 1 520 · 1 508 · 1 498 | −15 til −37 kg (planen ventet 20 spillminutter på veiene) |
| `lukketvs` | `lukketv` med prosessoren strupet 6 ganger (veisøkene tok 0,16–1,5 s mot 0,01–0,2 s) | 1 520 · 1 500 · 1 500 · 1 500 · 1 500 | som `lukketv`: ventetida er den samme |
| `lukketvt` | `lukketv` der hvert veisøk svarer 25 s etter at det er ferdig, som på en telefon der en lang vei tar så lang tid | 429 × 3 (ingen tur dag 2) | se F3 |
| `utennull` | Som `rask`, men tilstanden settes ikke tilbake mellom kjøringene, bare `D2.reset` og `D2.boat`, slik S9 gjør | 1 552 · 1 575 · 1 570 · 1 561 · 1 550 | +15 til +40 kg, spenn 25 kg (1,6 %) |
| `sanntid` | Spillets egen klokke (manøvreringsmodellen `DYN` på) fra 04:55 til ti minutter etter at fisket starter, mot minuttsteget over samme strekk | fisker fra 05:19 (minutt 139) mot 05:21 (141); etter 10 min ligger båten 1,5 km fra der minuttsteget har henne | se F1 |
| `sanntids` | `sanntid` med prosessoren strupet 6 ganger | fisker fra minutt 139, plassen 1 m fra `sanntid` | ingen mot `sanntid` |
| `sanntidf` | Spillets egen klokke 04:55–05:23 (ut og starten på første setting), så minuttsteget resten av de tre døgnene | 1 529 · 1 542 (minuttsteget hele veien: 1 535) | lina i en annen retning (F1) |
| `sanntidfs` | `sanntidf` med prosessoren strupet 6 ganger | 1 533 · 1 522 | samme retning som `sanntidf` |

### Stikkprøvene langs kysten

Samme plan rundt tre andre hjemhavner, med hele kysten i bygget (`KYST_DIST=dist-kyst`, kart-31, 266 fliser), `FL_HOME=<havn>`:

| Havn | Breddegrad | `rask` | `langsom` | `lukketl` |
|---|---|---|---|---|
| mR129 (sør) | 58,5° N | 1 996 · 1 964 · 1 972 · 1 987 · 1 972 · 1 987 | 1 996 · 1 964 | 1 996 · 1 964 · 1 972 · 1 987 · 1 972 · 1 987 (og 1 996 · 1 964 i en kjøring til) |
| mM96 (midt) | 63,3° N | 1 354 × 3 | 1 354 × 3 | 1 354 × 3 |
| mF377 (nord) | 71,0° N | 1 814 · 1 803 | 1 814 · 1 803 | 1 814 · 1 803 |

Kjøring nr. *n* gir samme kilo på alle tre måtene: innlastingen endrer ikke fangsten noe sted. Forskjellene mellom kjøringene på samme sted er F4. Én gang av ti ga `lukketl` i sør 1 979 og 1 987 kg i stedet for 1 996 og 1 964 (første innhentede minutt, D2 03:01, trakk 3 tall mer mens 1 av 9 kartpakker var inne); det kom ikke igjen i åtte nye kjøringer med stakklogg (`FL_STACK`), og kilden er ikke funnet. mM317 (62,5° N) kunne ikke brukes: planen ble avvist fordi feltet var stengt (Borgundfjorden 1.3–31.5).

## Funnene

**Hypotesen holdt ikke i dette scenarioet.** At innlastingen av kartdataene endrer fangsten (Codex 16.12.2026), viste seg ikke: rask, kald og langsom innlasting, også med spillet lukket og tatt igjen mens pakkene kom sakte, gir 1 535 kg hver gang, minutt for minutt likt. Sperren i spillet (`simAreaReady`, `core/01b-mapdata.js:338`) holder klokka til pakkene er inne, og ingen leser i fisket valgte en annen vei mens de manglet. Det samme gjelder strupet prosessor, både med minuttsteget og med manøvreringsmodellen i sanntid.

Det som gir ulik fangst ved samme forutsetninger, er:

**F1. Åpent spill setter lina i en annen retning enn lukket (målt).** Når planen ikke har en fast retning for lina (`hdg` er tom, som i de fleste planer), settes den langs båtens kurs i det øyeblikket settingen starter: `startSet` i `src/js/core/10-gear.js:598`, `setGeom(b.pos, b.heading || 0, km)`. Med spillet åpent kjører manøvreringsmodellen (`dynTick`, `src/js/core/16b-dyn.js:607`) båten inn med autopiloten og kommer fram to minutter tidligere og med en annen kurs enn minuttsteget, som et lukket spill bruker (`catchUp`). De går fra kaia i samme minutt (05:00, målt i sanntid og med minuttsteget); settingen starter 05:19 åpent og 05:21 lukket, og ti minutter senere ligger båten 1,5 km fra der minuttsteget har henne (869,62 / 371,26 mot 871,10 / 370,66 km). Med prosessoren strupet 6 ganger er tallene de samme innenfor 1 m: det er åpent mot lukket som gir forskjellen, ikke hvor fort enheten er. Hva det betyr for fangsten (`sanntidf`: spillets egen klokke 04:55–05:23, så minuttsteget resten av de tre døgnene): lina settes fra samme punkt (869,81 / 369,62 km), men mot nord-nordvest (til 869,61 / 371,41) i stedet for mot nordøst (til 871,21 / 370,75), og fangsten blir 1 529 og 1 542 kg mot 1 535; dag 1 gir 441 kg mot 429 (+2,8 %), dag 2 495 og 513 mot 516. Retningen er den samme i begge kjøringene åpent; at kiloene likevel skiller, er F5. Med prosessoren strupet 6 ganger (`sanntidfs`) settes lina i samme retning (endene innen 5 m av `sanntidf`), og fangsten blir 1 533 og 1 522 kg: hvor fort enheten er, endrer ikke retningen.

**F2. En vei som mangler, koster ti spillminutter, uansett hvor fort den finnes (målt).** Når planen trenger en etappe den ikke har, venter den til `H + 10 / 60` og ber om veien i bakgrunnen (`plan2Wait(o, 'route', …)` og `drFetch` i `src/js/core/06h-plan2-engine.js:594` og `:310`); `o.hold` holder planen til da (`:366`), også når veien kom etter 30 ms. I `lukketv` ventet planen 20 spillminutter på tre veier som tok 0,01–0,2 s, og fangsten ble 1 500 kg mot 1 535 (−2,3 %), fordi dag 2 fisket kortere (496 mot 516 kg). Første spillminutt de skiller lag fra grunnlinja: D2 05:00, avgangen. Strupet 6 ganger tok søkene 0,16–1,5 s, og ventetida og fangsten var den samme. Dette rammer åpent og lukket spill likt; det gjør ingen forskjell mellom enhetene så lenge søket tar under ti spillminutter (100 s).

**F3. På en treg enhet kan et lukket spill miste resten av tida mens planen leter etter veien (målt med kunstig treg søk).** Når tiden tas igjen, holder `playMinutes` klokka mens planen leter, men høyst 20 s (`drWaiting`, `src/js/core/06d-plan-felles.js:54`; det samme for veien rundt grunner, `sailWaiting`, `src/js/core/05-vessels.js:932`). Tar søket lenger, spilles minuttene videre med full fart, og planen venter «Finner veien …» i ti minutters steg til søket svarer: på en innhenting som går med 250 ms om gangen, er det tusenvis av spillminutter. Med et søk som svarer etter 25 s (`lukketvt`, tre kjøringer, like minutt for minutt): innhentingen holdt klokka i 20,4–23,6 s (20,4–20,7 s etter at sjekken venter på søkene fra kjøringen før, se T2 c), så ble resten av de 30 timene spilt med båten ved kaia, og dag 2 fikk ingen tur (0 kg mot 496–516). Etter de 30 timene går målingens åpne del ikke i sanntid, så søket var ennå ikke ferdig da kjøringen sluttet (429 kg i alt); det tapet teller ikke her, bare dag 2. Det er samme mekanisme som Adrians melding 24.11.2026 («Sto på i en dag på ordentlig. Han gikk ikke ut å fiska en gang»), som ble rettet ved at planen finner veiene når den lages (`06h-plan2-engine.js:83–90`). Den rettingen dekker ikke en etappe som mangler senere: en vei som ikke ble funnet (prøves igjen etter en time, `drLegsStale`), flere etapper enn `DRP.legsMax`, ly for været, et annet mottak. Hvor lang tid et ekte veisøk tar på en telefon for en lang etappe, er ikke målt her: søkene i dette scenarioet er korte (Senja, under 15 km).

**F4. Kjøringene i samme side gir ulik fangst med nøyaktig samme `S` (målt, kilden ikke funnet).** Ved Finnsnes gir første kjøring i en ny side 1 524 kg og de neste 1 535 (dag 1: 439 mot 429 kg); i sør (mR129) gir seks kjøringer på rad 1 996, 1 964, 1 972, 1 987, 1 972 og 1 987 kg, den samme rekka hver gang og på alle måtene (spenn 32 kg, 1,6 %); midt (mM96) er alle like. Noe utenfor lagringen bygges første gang og gir et litt annet svar senere. I `rask` og `lukketv` er første synlige forskjell en meter i båtens plass mens hun fisker (D2 08:58 og D2 08:28), og den vokser til 20 kg (4 %) den dagen. For spillerne betyr det at fangsten kan avhenge av hva sida har regnet ut før, for eksempel om den nettopp er åpnet. Kilden er ikke funnet i denne økta.

**Kilden til F4 funnet 31.12.2026** (økta for hvilen på driftsplanen, grenen `claude/uvaersnu-179823588514143`; **rettet samme dag med #1205** fra økta for Driftsplan 4, D4-1b, sammen med floa, sola og sjøen ved redskapet). `wxPlace` i `src/js/core/03-simulation.js` husker været for en rute på 5 × 5 km (`WXPQ`), men måler det (`wxMeasure(q)`) fra det nøyaktige punktet til den som spurte **først** i ruta. I en ny side, eller når skjermen spør før båten i åpent spill, er det et annet punkt, og vinden på samme sted og samme tid blir rundt 0,02 m/s annerledes; F5 gjør resten. Rettingen er én linje: mål fra midten av ruta, det samme punktet som `q` i svaret alt er: `const c = {x:Math.round(q.x / 5) * 5, y:Math.round(q.y / 5) * 5}, m = wxMeasure(c), v = {s:m.s, c:m.c, dt:(m.s - T.ref.s) / WX_SYN, q:c};`. Prøvd i en kastekopi: `fangstlik.py rask` gir likt hvert minutt ved Finnsnes (4 av 4) og i sør (`FL_HOME=mR129`, 5 av 5; uten rettingen 2 468 og 2 492 kg i de to første kjøringene og 2 340 i de tre neste), og hele `driftsplan2test` S9 gir samme kilo og kroner åpent og lukket (1 786 kg, 33 129 kr; uten: 1 795 mot 1 792). Vinden flytter seg litt for alle steder (rundt fem minutter i tid på det meste), så forventede kilo i `fangstlik.py` må føres på nytt.

**F5. Små forskjeller forsterkes (målt).** Under én meter i båtens plass blir 20 kg på en dag (F4), og 1 m forskjell i kursen ved ankomst gir en annen retning på lina (F1). Fangsten er derfor følsom for alt som flytter båten litt; et avvik på 1–2 % mellom to kjøringer betyr ikke at noe er galt med fisket, bare at de ikke var like helt fram.

**T1. `driftsplan2test` S9 er ustabil fordi testen ikke starter likt (målt).** `D2.boat` (`tests/driftsplan2test.py:25`) setter båtens plass og redskap, men lar resten stå slik kjøringen før la den: begroingen (`foul`), motortimene, turen, kursen og farten, og 50 andre nøkler i `S` (statistikken, markedet, flåtens oppføringer). S9 sammenligner kjøring A (etter oppvarmingen) med B (etter A) (`fresh`, `tests/driftsplan2test.py:470`). Første spillminutt de skiller lag: D1 05:07, båtens plass (1 m), fordi begroingen var 0,0122 mot 0,0127 og hun gikk litt saktere. `utennull` gjenskaper det: 1 552, 1 575, 1 570, 1 561 og 1 550 kg på rad (spenn 1,6 %), mot 1 535 hver gang med tilstanden satt tilbake; S9 tillater 2 % og var rød med 2,2 %.

**T2. Testoppsettets egne feller (målt, rettet i `fangstlik.py`).** (a) Den første kjøringen i en side lager arbeidsmarkedets folk (`borsTick` → `genCrew`, `src/js/core/04-crew.js:672`) og trekker 58 tilfeldige tall ekstra i første minutt. (b) Venter testen med spillets frø aktivt (`Math.random` byttet), trekker sidens egne bilder fra kjøringens tall; den første versjonen av `langsom` gjorde det og ga 1 520–1 534 kg, rettet ga den 1 535 × 5. `D2.run` gjør det riktig. (c) Et veisøk som ikke er ferdig, henger igjen i `DRBUSY` utenfor `S` og får neste kjøring til å vente på et søk som ikke er dens; og blir det ferdig mens neste kjøring går, tar `finally` i `drFetch` (`src/js/core/06d-plan-felles.js`) den nye kjøringens søk ut av `DRBUSY` og `DRBUSY_T` (Codex på PR #768). Sjekken venter nå på søkene som står ute før hver kjøring (`FL.settle`); `lukketvt` ga det samme etterpå (429 kg × 3, like minutt for minutt). Dette er trolig det som ga 1 393 mot 1 221 kg i backloggen (05.11.2026, «da en annen test gikk ved siden av»); det er ikke gjenskapt.

**T3. S2 og S4 i `driftsplan2test`, røde fra kjøring til kjøring på samme bygg (16.12.2026), er ikke gjenskapt her.** Spillets minuttsteg er deterministisk når tilstanden er lik: fire kjøringer med alle 13 767 trekk sammenlignet ett for ett var like. Det som gjenstår, er at `D2.run` i åpen modus slipper til bilder, og at et veisøk eller en annen bakgrunnsjobb (F2, T2c) da blir ferdig etter et antall spillminutter som avhenger av lasten. S2 (garn) og S4 (været, ly) bruker slike søk; S9 gjør det ikke. **Årsaken til S2 funnet 21.12.2026** («Fjerde runde» i `docs/planer/balanse-redskap.md`): mellom `D2.reset` og `D2.run` venter selen på kartet og planen, og sidens egne bilder trekker i mellomtiden 49–79 tall fra den frøstyrte generatoren, så døgnene starter på ulikt sted i tallrekka. S2e setter nå frøet på nytt rett før kjøringen; S4 og de andre testene med `D2` gjør det ikke ennå (steg 267). **25.12.2026:** frøet settes nå i `D2.run` for alle, og V4 A er bygd (#904).

### Det som ikke er målt

- **Hele kysten:** stikkprøvene over (sør, midt, nord) gikk med `rask`, `langsom` og `lukketl`; de andre måtene gikk bare ved Finnsnes. En plan med lange etapper over mange fliser er ikke prøvd.
- **3D-visningen:** alt gikk uten 3D (`KYST_LITE=1`). Manøvreringsmodellen går likt med og uten 3D, men 3D-en legger på bildetid.
- **Sanntid over et helt døgn:** bare utseilingen og starten på første setting (manøvreringsmodellen går med `GAME_RATE` 6, ti sekunder per spillminutt).
- **Et stopp i bildene på over 20 s** (en telefon som fryser): manøvreringsmodellen kaster det som er over 20 s (`src/js/core/16b-dyn.js:617`) mens minuttene går videre. Bare lest i koden.
- **iPhone:** ikke prøvd.

## Fase 2 (FM2): valgene for rettingen

V1 er bygd 31.12.2026 (D4-1b, `docs/planer/start/D4-1b.md`). V2 og V3 er bygd og testet, men venter på fila `06d-plan-felles.js` (#1188); V5 følger i samme fase. Jonas valgte 16.12.2026 i økta for steg 266, med spørsmålsverktøyet: **V1 A** (planen husker retningen på lina), **V2 A** (planen går når veien er funnet), **V3 A** (innhentingen venter til veien er funnet, med et tak og en melding etterpå), **V4 A og V5 A** (S9 rettes og kilden til F4 finnes først).

**V1. Retningen på lina når planen ikke har en (F1).**
- **A (anbefalt):** planen lagrer retningen for hver plass når den lages eller endres: retningen på den siste etappen inn til plassen, eller langs dybdekotene der. Åpent og lukket spill setter da likt, og spilleren kan fortsatt velge retning på kortet. Endrer ikke fisket, bare hvor lina står.
- **B:** lina settes alltid langs dybdekotene på plassen, uansett kurs. Mer realistisk, men endrer fangsten for alle planer (balanse).
- **C:** la det være; skipperen setter lina der båten peker.

**V2. Ventetida på en vei som mangler (F2).**
- **A (anbefalt):** planen går videre i det minuttet veien er funnet (`drFetch(…).then` slipper `o.hold`), med de ti minuttene bare som tak. Ingen ventetid i spillet når veien finnes på et øyeblikk.
- **B:** ventetida settes ned fra ti til ett minutt.
- **C:** la det være.

**V3. Taket på 20 s når tiden tas igjen (F3).**
- **A (anbefalt):** innhentingen holder klokka til planens veisøk svarer, med lasteskjermen for innhentingen over (`catchWatch`, `src/js/ui/11-boot.js:307`), og et tak høyt nok for en telefon (for eksempel 120 s), deretter stopper planen med en melding i stedet for å vente gjennom resten av tida.
- **B:** taket heves fra 20 til 60 s, ellers som før.
- **C:** la det være.

**V4. Testoppsettet i `driftsplan2test` (T1, T2).**
- **A (anbefalt):** S9 setter hele `S` tilbake mellom kjøringene, som `fangstlik.py` gjør, og tømmer `DRBUSY`. Bare testen endres (risiko `lav`).
- **B:** grensa i S9 heves fra 2 til 3 %.
- **C:** la det være.

**V5. Kilden til at første kjøring i en side fisker annerledes (F4).**
- **A (anbefalt):** finn den i fase 2 med samme spor (minutt for minutt, full presisjon) før noe annet rettes, fordi den kan ligge bak flere av de andre.
- **B:** godta den som en del av F5.

Rekkefølgen i fase 2, med anbefalingene: V4 og V5 først (de gjør målingene til å stole på), så V2 og V3 (tid som går tapt), så V1. `tests/fangstlik.py` er sjekken for hver av dem: en retting skal gi likt resultat mellom måtene den gjelder.

## Status

- **FM1 (steg 266):** ferdig 16.12.2026 (`4afe940`, PR #768 mot arbeidsgrenen). Ingenting i spillet er endret.
- **Utenom valgene, 31.12.2026:** stimenes retning kom an på hvilken art det ble spurt om først (`migNode`, «Stimenes retning» i `docs/planer/start/D4-1b.md`): åpent spill, som også tegner kartet og sonaren, fikk andre stimer enn lukket.
- **FM2 (steg 267):** klar; valgene er tatt (A i alle fem, 16.12.2026); startmeldingen er `docs/planer/start/267.md`.
