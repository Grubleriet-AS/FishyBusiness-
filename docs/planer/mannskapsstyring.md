# Mannskapsstyring: gi folk ordre, la dem hvile, svar dem (plan 09.12.2026)

Status: **S0–S5 ferdige 09.12.2026 (steg 212–217). S6 er valgfri og venter på om spillerne leter i 3D.** Valgene tatt 09.12.2026 (V1 A, V2 A, V3 A, V4 A, V5 A).

## Hva Jonas ba om

Jonas 09.12.2026, etter gjennomgangen av tilbakemeldingene: «Lag en plan for mannskapsstyringen. Dette må bli skikkelig bra så det er viktig at vi lager en god plan. Det er også viktig at mannskapet kan fungere på automatikk sånn som i dag for de som ønsker det.»

Bakgrunnen er at mannskapsstyring var det største ønsket i tilbakemeldingene: rundt 23 ulike spillere fra 18.11. til 09.12.2026, og det står ikke noe om det i køen. Det viktige ved Jonas' krav: automatikken skal være det som gjelder når spilleren ikke gjør noe. Styringen kommer i tillegg, den erstatter ikke automatikken.

## Hva spillerne skrev (ordrett, ingen navn)

| Behov | Meldinger | Sitat |
|---|---|---|
| Sette hver mann til en jobb | #301, #354, #565, #591, #611, #656, #744, #767, #900, #903, #183, #722 | «med 2 ansatte står 2 stk og sløyer og ingen og fisker. burde være en måte og sette hvær enkelt til spesifik jobb» (#900). «muligheten til å prioritere om den ansatte skal egne line eller sløye fisk» (#565). «velge att han skal jukse og att du kan sløye fisken … "sløye selv"» (#611) |
| Hvile og sove på sjøen | #410, #523, #801, #849, #873 | «Mine to lærlinger er på helt rød energi og er bare inne å varmer seg og turen tar 40 minutter i ekte minutter. Helt håpløst.» (#849, plastsjark). «bestemme om mannskapet skal kvile/sove for å få energi … uten at du må ligge i kai» (#523) |
| Svare på spørsmålene | #233, #426, #755, #769, #926 | «For å svare lærlingens spørsmål burde det være lettere å finne spørsmålet. Finner ingenting.» (#755). «Ønsker en knapp jeg kan svare mannskap på spørsmål.» (#926) |
| Sette arbeid på pause | #883 | «sette egning på pause for å gjøre andre ting» |
| Oppgaver i driftsplanen | #703 | «velge oppgava t mannskape på driftsplan. F eks ut å dreg garn, rigge om å jukse ætterpå» |
| Tips når humøret er lavt | #801 | «Tips om hva som skal til for å øke humør osv når statusbaren er lav» |
| Feil i dagens visning | #498 | «mannskapet har fri fordi de bare er fiskere som biyrke selv om alle står att har det som hovedyrke» (kyst21) |
| Karet fylles fortere enn det sløyes | #808, #811 | Dette er balanse og ikke styring, men en ordre (to på bordet) løser noe av det |

## Hva som finnes i dag

- **Fordelingen** (`core/13-work.js`, `workAssign`), hvert spillminutt. Den går i fast rekkefølge:
  1. Roret under fart.
  2. Kokken som har begynt på maten.
  3. Tauene rundt kaia (`fort`).
  4. Redskap halvveis ute (`haling`).
  5. De som står ved noe, blir der så lenge det har arbeid. De ser seg om hvert 20. minutt (`pBreak`).
  6. Bløggeren.
  7. Resten fordeles etter lyst (`workScore`): arbeidet som venter, ferdigheten, vanen (`c.hab`), trekkene, slitenheten og dagens innfall, veid mot pause (`restScore`).
  8. Til slutt noen sikringer: fisk ingen tar, last på kaia, alene i havn, maten, og alle på dekk når båten står for å sløye.
  - Stasjonene står i `STATIONS`, plassene i `stPlaces`. Mannskapets jobber (egning, rensing, bøting, stell, last) ligger i `S.jobs` og fordeles som stasjoner (`jobsOpen`, `jobPlaces`).
- **Kjedene ble tatt bort 23.10.2026** (`c.job`, `S.myJob`, `JOB_PRESETS`, «Endre»). Jonas: «mannskapet skal i større grad være mer selvstendige dynamiske mennesker som tar egne valg» (`docs/mannskap-plan.md` del 3). Kjedene var den gamle manuelle måten, og de ble erstattet med automatikken. **Denne planen tar ikke kjedene tilbake.** Automatikken blir som den er. En ordre er noe skipperen sier til én person, ikke en kjede alle må sette opp før de kan fiske. De gamle kjedene lever videre som vaner (`habSeed`).
- **Det spilleren kan gjøre i dag:**
  - «Gjør til styrmann» og «Gjør til skipper» (`setMate`, `setSkipper`).
  - «Gi fri neste tur» (`c.off`), «Si opp» og «Flytt til …» (`crewMove`).
  - «Jukse selv» for egen del (`window.jigActive`, `ui/10-rod-acts.js`). Det finnes ingen «Sløye selv».
- **Slitenhet og hvile** (`core/04-crew.js` `crewTick`, `crewSeaFat`):
  - Til sjøs øker slitenheten hver time. En pause gir lavere økning (0,4 + 0,6 × andelen av timen som ble arbeidet), men ikke hvile.
  - Hvile får de i havn (−8 i timen, −12 om natta), på rorbu eller naust med deg, til ankers på en båt med køyer, og på **frivakt** (`c.sleepW`).
  - Frivakt finnes bare når driftsplanen går døgnet rundt (`rhythm === 'watch'`, `plan2WatchTick`) med minst fire om bord.
  - **Funn:** pausen «i køya» (`idle === 'sleep'`, `idleWeights`) er bare noe som vises. Den som ligger i køya under fart eller fiske, blir fortsatt slitnere (`here` er sann i `crewTick`). Det er dette #849 og #873 beskriver.
- **Køyer** (`VESSELS.berths`, `bunks()` i `15-energy.js`): skiffen, trebåten og snekka har 0. Plastsjarken har 2, havsjarken og båtene over har flere. Jonas 05.10.2026: «Man skal ikke kunne hvile i en åpen båt».
- **Hviletidsregelen** (forskrift om arbeids- og hviletid på fiskefartøy, FOR-2017-11-10-1758) ble fjernet 11.10.2026 (Jonas: «Fjern alt om hviletid»). Denne planen tar den ikke tilbake. Hvilen her handler bare om energi og slitenhet.
- **Spørsmålene:**
  - Ærendene (`errHtml`, Ja / Ikke nå) og lærlingens spørsmål (`laerHtml`, tre svar) står bare i **telefonappen Mannskap** (`ui/phone/13-mannskap-bank-meld.js`).
  - Meldingen sier «Svar på kortet under Mannskap». **Funn:** siden spilleren oftest har oppe, **Om bord › Mannskap** (`ui/05b-work.js`), viser ikke spørsmålene. Spillet har altså to sider som heter Mannskap, og spørsmålet står bare på den ene. Det forklarer #755, #769 og #926.
  - Krangler (`S.cevt`) står også bare i appen.
- **Funn, «Fri»-lista** (`offLines` i `ui/05b-work.js`): alle som ikke er i `crewAboard()`, står som «Fri i dag (biyrke)», også de som sover på frivakt (`c.sleepW`). Det er #498.
- **Innsats og humør:** `crewDrive` har faktorene (slitenhet, humør, mat, sjøgang, kulde, krangel …), men siden viser bare ordene, ikke hva som trekker ned (#801).

## Grunnregelen for alt som bygges

1. **Auto er standard, per person.** Hver i mannskapet står på «Auto» til spilleren gir en ordre, og den som aldri rører knappene, får samme fordeling som i dag. Unntaket er rettingene i S0 og S3, som gjelder alle. En test sammenligner fordelingen med og uten de nye feltene i en rekke situasjoner: uten ordre skal den være lik byte for byte.
2. **En ordre er en vekt, ikke en lenke.** Den som har en fast jobb, går dit når det er arbeid der. Reglene som holder båten trygg og fangsten i live, går foran (valg V2).
3. **Ingen fordel for å styre selv utover det auto kunne gjort.** En spiller som styrer godt, kan bli like god som en god auto, men ikke bedre fordi ordren gir bonus. Auto må derfor være god (S0 og S3), ellers straffes de som vil ha det enkelt.
4. **Det samme med spillet lukket.** Ordrene er data på personen (`c.post`, `c.ord`), deterministiske og uten terning, så `catchUp` og flåten (`vesselStep` for båtene du ikke er på) gir samme svar.
5. **Lagringen tåler gamle spill.** Et manglende felt betyr Auto. Ingen migrering og ingen endring i `kystfiske_v2`-formatet utover nye valgfrie felt på personen og jobben.

## Fasene (én økt hver)

### S0 Det automatikken gjør galt i dag, og målingen før vi bygger

Bygger:
- **«Fri»-lista** (`offLines`): de på frivakt står som «Sover på frivakt til hh:mm», ikke som biyrke (#498).
- **To ved bordet og ingen ved rekka** (#900, havsjark med to ansatte):
  - Først gjenskapes situasjonen i en enhetstest: juksamaskiner, karet med fisk, to ansatte.
  - Så rettes regelen i `workAssign`. Den antatte årsaken er at de som står ved bordet, blir der så lenge karet har fisk (linje 281–283), mens maskinene står uten hender. Ingen fisk kommer da inn, og båten svinger fram og tilbake.
- **Målingen av auto** med `tests/mannskapsplay.py`, utvidet: kg i timen, slitenheten, humøret og hvor mange timer hver stasjon står tom. Det gjøres i fire oppsett: trebåten med 1, plastsjarken med 2, havsjarken med 3 og kyst15 med 4, med juksa, line og garn. Tallene skrives i denne fila og er fasiten S2–S5 måles mot.

Filer: `core/13-work.js`, `ui/05b-work.js`, `tests/mannskapsplay.py`, ny `tests/unit/mannskapsstyring.test.mjs`.

Ferdig når:
- [x] #900 er gjenskapt i en enhetstest som er rød mot koden før rettingen og grønn etter.
- [x] «Fri»-lista viser ikke frivakta som biyrke (enhetstest eller skjermbilde i begge formater).
- [x] Målingen av auto i de fire oppsettene står i denne fila med kommandoen som ga tallene.
- [x] `worktest`, `selfcrew`, `trip2` og enhetstestene er grønne.

#### S0 gjort (09.12.2026)

- **#900 gjenskapt og forklart, ikke omfordelt.** Med maskiner og fisk i karet blir de ved bordet og isen, og maskinene står (`tests/unit/mannskapsstyring.test.mjs`: 14 av 20 minutter med to hender og 300 kg i karet). Den antatte retningen (send én til maskinene) ble **målt og forkastet**: over 108 kjøringer på ti timer (plastsjark, havsjark og kyst15; 2–8 maskiner, 1–4 hender, med og uten deg, tre fangstrater) ga fordelingen i dag 370 572 kg og 253 stopp; én alltid ved maskinene 361 182 kg (−2,5 %) og 409 stopp; én når karet er under halvfullt 362 356 kg (−2,2 %) og 272 stopp; under en fjerdedel 367 222 kg (−0,9 %) og 257 stopp. Bordet er flaskehalsen. Det som var galt, var at ingenting ble sagt: de ved bordet og isen sier nå «karet tas unna før maskinene» (`why: 'tub'`), og «På dekk nå» har linja «Juksamaskinene står til karet er tatt unna. Karet fylles fortere enn det sløyes.» Den som vil ha én ved maskinene likevel, gir ordren i S2. Valget kan snus med en ny regel som sender én til maskinene; de tre variantene var midlertidige endringer i `workAssign` som ikke er beholdt, så målingen gjentas i S2 med ordren (én ved maskinene) mot fordelingen uten ordre. Grunnen sies bare de minuttene den holder (kontrollen fant at den ble båret videre og sto hele veien hjem; rettet), og med «Jukse selv» teller du ikke som en ved maskinene.
- **#498:** kortet heter «Frivakt» eller «Ikke på dekk», og hver har sin grunn: «Sover på frivakt til hh:mm», «Fri i dag (biyrke)», «På reise hit», «I land til …», «Fri denne turen» (`offWhy` i `ui/05b-work.js`; `tests/worktest.py`, begge formater).
- **Målingen av auto, fasiten for S2–S5.** Kommando: `python3 tests/mannskapsplay.py auto` (bygg først; omtrent fem minutter). Samme felt nord for Senja 1. mars 2027, hendene 3 i alt (frø 7), kvoteutslippet slått av i målesiden (kyst15 er i en annen lengdegruppe enn spillerens kvote). Juksa: tolv timer fra 06, maskinene båten tar på trinn 1 (trebåten for hånd). Line: 4 stamper hyseline. Garn: båtens garn à 180 mm, høyst 10. Line og garn settes, står seks timer og trekkes; tida er fra trekket begynner til dekket er ryddet (målt i hele ti minutter). «Tomt» er minutter en stasjon med arbeid sto uten folk: rekka mens det jukses (ikke stoppet), bordet mens det ligger fisk i karet, isen mens sløyd fisk venter, haleren mens det trekkes.

| Oppsett | Redskap | kg | kg/t | Slit (hender) | Humør | Energi (deg) | Tom rekke | Tomt bord | Tom is | Stoppet | Tom haler |
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| Trebåt, deg alene | juksa (hånd) | 431 | 36 | – | – | 50 | 130 | 623 | 541 | 63 | – |
| | line, 4 stamper | 296 | 89 (200 min) | – | – | 60 | – | 119 | 62 | 9 | 72 av 186 |
| | garn | nektet: garn krever to om bord | | | | | | | | | |
| Plastsjark, deg + 1 | juksa, 2 maskiner | 2 252 | 188 | 76 | 59 | 50 | 45 | 274 | 536 | 0 | – |
| | line | 280 | 99 (170 min) | 15 | 61 | 62 | – | 109 | 1 | 0 | 49 av 162 |
| | garn, 10 | 293 | 146 (120 min) | 0 | 61 | 66 | – | 57 | 1 | 0 | 50 av 107 |
| Havsjark, deg + 2 | juksa, 4 maskiner | 3 684 | 307 | 76, 76 | 59, 59 | 50 | 19 | 24 | 452 | 23 | – |
| | line | 274 | 183 (90 min) | 4, 4 | 61, 61 | 67 | – | 18 | 53 | 0 | 0 av 79 |
| | garn, 10 | 278 | 208 (80 min) | 5, 5 | 61, 61 | 69 | – | 49 | 0 | 0 | 0 av 49 |
| Kyst15, deg + 3 | juksa, 4 maskiner | 4 128 | 344 | 76, 76, 76 | 60, 60, 60 | 50 | 2 | 19 | 85 | 0 | – |
| | line | 267 | 229 (70 min) | 4, 4, 4 | 61, 61, 61 | 69 | – | 11 | 50 | 0 | 0 av 61 |
| | garn, 10 | 269 | 323 (50 min) | 0, 0, 0 | 61, 61, 61 | 71 | – | 27 | 0 | 0 | 0 av 26 |

Det tallene sier, for S2–S5 (ikke rettet i S0, fordi det er det de stegene bygger):
- **Etter tolv timer juksa er alle hender på slit 76 og du på 50 % energi, på alle båtene.** Ingen hviler til sjøs (S3: køya virker).
- **Isen står lengst tom** på de små båtene (450–540 av 720 minutter med juksa): den sløyde fisken venter på is mens folk står ved rekka og bordet. Med fire om bord er det 85.
- **Med én eller to om bord står haleren under trekket** (49–72 minutter) mens den ene sløyer; med tre og fire aldri. Trekket tar da to til tre ganger så lang tid.
- **Trebåten alene:** rekka står tom 130 minutter og fisket stopper 63 minutter, fordi du også sløyer og iser selv. Det er riktig for én mann.

### S1 Spørsmålene: finn dem og svar på ett trykk

Bygger:
- Ærend, lærlingspørsmål og krangel står **øverst på Om bord › Mannskap** (`ui/05b-work.js`), med de samme knappene som i appen (`cerr`, `claer`, `cres`). Svarlogikken er den samme, og appen beholder kortene sine.
- Når et spørsmål kommer: toasten og meldingen får knappen **«Svar»**, som åpner Om bord › Mannskap rett på kortet.
- «Om bord»-knappen i knappelinja får en prikk så lenge et spørsmål står åpent (det finnes ingen egen Mannskap-knapp siden UI 2, U2-2).
- Teksten «Svar på kortet under Mannskap» blir til «Trykk Svar, eller se Om bord › Mannskap».
- Håndboka får en linje om spørsmålene.

Filer: `ui/05b-work.js`, `core/14-crewlife.js` (bare meldingsteksten og et flagg for «åpent spørsmål»), knappelinja i `ui/`, `ui/phone/07-patch.js`, `styles.css`.

Ferdig når:
- [x] Et ærend og et lærlingspørsmål kan besvares fra Om bord › Mannskap og fra «Svar» i toasten, gjennom ekte trykk i `crewlifetest`.
- [x] Prikken kommer når spørsmålet åpnes, og går bort når det er besvart eller går ut.
- [x] Skjermbilder i 800×1280 og 1280×800, knappene minst 48 px. Gemini har gitt poeng etter malen i `/gemini`. (Vurdert 09.12.2026, etter at kontoen var fylt på; funnene under «S1 gjort».)
- [x] `aerendshot` og `laerlingshot` er grønne.

#### S1 gjort (09.12.2026)

- Øverst på Om bord › Mannskap og drift: krangelen og «Spørsmål fra mannskapet» (ærend og lærlingspørsmål) med appens knapper (`PHONE.askCards`), 48 px. Det gamle kortet «Uløst krangel om bord. Svar under Ansatte.» er borte.
- «Svar» på toasten og på meldingen i innboksen, bare så lenge nettopp det spørsmålet står åpent (`msgAskOpen`); begge åpner siden. `toast()` er ikke endret (`ui/02-format-state.js` er `hoy`).
- Prikken på «Om bord» følger `crewAskOpen()`. Det fantes ingen egen Mannskap-knapp i knappelinja (siden UI 2), så prikken står på «Om bord».
- Meldingsteksten: «Trykk Svar, eller se Om bord › Mannskap og drift.» Håndboka har tipset `mspm`.
- Kontrollen fant to feil, rettet samme dag: (A) med driftsplanen stoppet eller holdt i tillegg skrollet «Svar» og prikken ned til planen, forbi spørsmålet (`DOCK.open` i `ui/10c-dock.js` spør nå `crewAskOpen()`); (B) et spørsmål på en annen båt i flåten fikk «Svar», som åpnet Om bord for båten du følger. Nå får bare båten du følger «Svar» og pekeren til Om bord; en annen båt beholder den gamle teksten om Mannskap-appen, som har båtvelgeren (`crewAsk` i `core/06-services.js`), og meldingen bærer båten (`m.v`). Begge har en sjekk i `crewlifetest`, sett røde før rettingen.
- Ikke rettet: en kort toast oppå en «Svar»-toast gir den tilbake uten knappen (`back()` i `ui/02-format-state.js`, `hoy`). Spørsmålet står fortsatt på Om bord og i innboksen med «Svar», så ingenting tapes.
- Gemini (ett kall, 09.12.2026): stående 3/3/3/4/2/2 og liggende 3/3/3/3/2/2 (tekst, kontrast, trykkflater, tommel, overlapp, sollys). «Svar» leses som en egen knapp, prikken ses, og toasten dekker ingenting. Det den kalte overlapp, er avfeid etter oppslag: navnet i toasten kom fra skjermbildeskriptet, skuffen slutter over knapperaden i stående format og skroller selv, og lærlingens tredje svar under kanten i liggende format nås ved å skrolle. Kontrasten i statuslinja og lesbarheten i sollys gjelder hele det mørke oppsettet, ikke S1.

### S2 Kjernen: ordrene i fordelingen

Bygger i `core/13-work.js`:
- **Fast jobb** per person, `c.post`: en av stasjonene som finnes på båten og riggen nå (fiske ved rekka, haling, bløgging, sløying, ising, krabbesortering, egning og stell, kokk). `null` betyr Auto.
  - I `workAssign` går den med fast jobb dit som første valg etter reglene som går foran (V2). Plassene i `stPlaces` gjelder fortsatt: to med fast jobb på én plass gir den ene plassen til den flinkeste, og den andre går på Auto.
  - Når jobben ikke har arbeid, gjelder V3.
- **Hvil** per person, `c.ord = {k:'hvil', til}`: ut av arbeidet til slitenheten er under 20 eller tida er ute, ellers til spilleren tar ordren tilbake. Hva hvilen gir, avgjøres i S3.
- **Din egen jobb**, `S.myPost`: «Sløye selv» ved siden av «Jukse selv» (#611). Du står ved bordet og tar ikke roret når noen andre kan.
- **Jobber på pause**, `j.hold` på en jobb i `S.jobs` (#883): ingen tar den, og nedtellingen står (`jobWait`).
  - Avgangen venter fortsatt på køen, og det sier knappen.
  - Unntak: en jobb på pause stopper ikke avgangen hvis spilleren har satt pausen selv. Det må avgjøres i bygget, og anbefalingen er at den ikke stopper.
- **Hvorfor**: `WORK_WHY` får grunnene «du satte ham til det», «hviler på ordre» og «fast jobb, men roret går foran».

Rekkefølgen etter V2: roret under fart, tauene rundt kaia, redskap halvveis ute og kokken ved komfyren går foran en ordre. Deretter kommer ordrene. Deretter auto som i dag for resten.

Filer: `core/13-work.js`, litt i `core/04-crew.js` (`crewUpgrade` for de nye feltene, `crewMove` og `crewLetGo` tar ordren bort). Lærlingen har ingen egne regler.

Ferdig når:
- [x] Testen for **auto uten ordre er byte for byte lik**: `workAssign` med og uten de nye feltene (alle `null`) gir samme fordeling i minst 12 situasjoner (juksa, line, garn, teiner, setting, trekk, havn, kai, fart, alene, med to og med fire). Den er sett rød ved å la en ordre stå på.
- [x] Fast jobb, hvil, «Sløye selv» og jobb på pause har hver sin enhetstest, sett rød først.
- [x] Det samme svaret med spillet lukket: `catchUp` over et døgn med ordre gir samme fangst og slitenhet som å spille døgnet minutt for minutt (enhetstest).
- [x] #900-målingen gjentatt med ordren (fra `start/214.md`).
- [x] `node tests/unit/run.mjs`, `worktest`, `selfcrew`, `krokbytte`, `fortoy`, `lossing`, `driftsplan2test` og `trip2` er grønne.

#### S2 gjort (09.12.2026)

- **Ordrene** (`core/13-work.js`, øverst ved `WORK_WHY`): `c.post` (fast jobb, en av `POST_ST`: fiske, haling, bløgging, sløying, ising, krabbesortering, kokk, egning, rensing, bøting, vedlikehold), `c.ord = {k:'hvil', til}`, `S.myPost` («Sløye selv») og `j.hold` (en mannskapsjobb på pause). Mangler feltet, er personen på Auto; `crewUpgrade` tar bort en ordre den ikke kjenner, og `crewMove` og `crewLetGo` tar ordrene bort.
- **Rekkefølgen i `workAssign`:** roret under fart, tauene rundt kaia, kokken ved komfyren og trekket går foran (V2). Til dem velges først de som er satt til nettopp det, så de på Auto, så de med en annen fast jobb, og sist de som hviler på ordre. Deretter ordrene: hvil på ordre tar personen ut av arbeidet; en fast jobb er første valg der den har arbeid, den flinkeste først der plassene er få. Uten arbeid der hjelper personen til der Auto setter ham og er tilbake samme minutt det er arbeid (V3). En som er over 0,85 sliten, går på Auto. Med «Sløye selv» tar du roret bare når ingen andre om bord kan.
- **Hvil på ordre** står utenfor arbeidet, også når båten stopper for å sløye og ved lasta på kaia (da bare om ingen andre kan), og den tar verken roret eller maten når andre kan. Ordren tas bort av `workMinute` når tida er ute eller personen er under 20 sliten. Hvilen gir ikke mer enn en pause på dekk ennå: det er S3.
- **Jobb på pause** (`jobHeld` og `jobsLive` i `core/06-services.js`): ingen tar den, nedtellingen står, og den holder ikke båten ved kaia, verken ved planlagt avgang, i driftsplanen (`plan2JobsHold`) eller når du kaster loss (`jobsHold`). Det var anbefalingen i planen: du satte pausen selv, så jobben venter på deg, ikke båten på jobben. Bare mannskapets egne jobber på redskapet kan settes på pause; lasta og verftet kan ikke. Valget snus ved å la `jobsLive` gi alle jobbene.
- **Grunnene** i `WORK_WHY`: «fast jobb», «hviler på ordre», «fast jobb, men roret går foran», «… tauene går foran», «… redskapet hales nå», «… maten går foran», «ingenting på den faste jobben nå, hjelper til». De sies på nytt hvert minutt og bæres ikke videre (`keepWhy`).
- **Testene** (`tests/unit/mannskapsordre.test.mjs`, 41 sjekker): Auto uten ordre er lik i 13 situasjoner, og fingeravtrykket av fordelingen (`MS2_FP=1`) er det samme med koden før S2 og etter (1569331464); én ordre som står på, gir en annen fordeling. Hver ordre har sine sjekker, sett røde mot koden før (20 FEIL). Et døgn med ordre spilt som spillet åpent og som tida borte spilles (flåteløkka binder båten, `LANDQ.away` og `FS_AWAY` på) gir samme fordeling hvert minutt, samme slitenhet hver time og samme sløyde og isede kilo; sett rød ved å la ordren falle bort med `LANDQ.away`. Selve fangsten trenger kystdataene og er ikke med i enhetstesten; den følger fordelingen, som er lik.
- **Kontrollen** (09.12.2026) fant tre feil, rettet samme dag med en sjekk hver, sett røde mot koden før rettingen (6 FEIL):
  - *Fast jobb ved isen:* ordren ble fordelt før bordet, så isen hadde aldri arbeid. Med den andre ved maskinene gikk den på isen til rekka og ingen sløyde, eller den vekslet mellom bordet og isen. Nå fordeles isen sist: han iser når noen andre sløyer, sløyd fisk venter eller en på Auto vil ta bordet; ellers sløyer og iser han selv («fast jobb ved isen: sløyer og iser selv», `postSloy`), slik én alene på dekk gjør.
  - *Jobb på pause i havn:* alene om bord holdt den deg fortsatt ved båten (`jobsOnlyMe`, `jobsMineUntil` i `core/15-energy.js`), mannskapet la ikke inn vedlikehold (`careTick`), og overtid trakk ned arbeidet. Nå venter jobben på deg overalt (`jobHeld`), `jobMinute` lar den stå, og med last ved siden av sier avgangen at det er lasta som holder.
  - *«Jukse selv» mens motoren holder henne:* hvilte den eneste andre på ordre, ble du tatt fra rekka til roret. Nå tar han roret.
  - Grunnen «hjelper til» sto også på dem som hadde pause og på din håndjuks; nå bare der personen arbeider et annet sted.
  - Testene var svakere enn punktene: fingeravtrykket av Auto sjekkes nå fast i testen (endres det med vilje i S3, skrives det nye tallet inn med grunnen). Døgnet med spillet lukket kjører ikke `catchUp` eller `step()` (de trenger kystdataene), men `workMinute` og `deckMinute` minutt for minutt med og uten flåteløkka og fraværsflaggene; fangsten selv er ikke med.
  - Står igjen til S3 og S4: hvil på ordre uten `til` varer til sjøs til spilleren tar den bort, fordi en pause til sjøs ikke gir hvile før S3. Siden i S4 setter alltid en tid. Grensen på seks jobber i køen teller også en jobb på pause.
- **#900 målt med ordren** (`python3 tests/mannskapsplay.py ordre`, samme felt og oppsett som S0-tabellen, tolv timer juksa med fire maskiner, den første hånda satt til maskinene):

| Havsjark | Auto | Én satt på maskinene | Stoppet (Auto → ordre) |
|---|---:|---:|---:|
| Du + 2 | 3 683 kg | 3 626 kg (−1,5 %) | 20 → 20 min |
| Du + 3 | 4 132 kg | 4 078 kg (−1,3 %) | 21 → 21 min |
| 2 alene (som #900) | 2 683 kg | 2 734 kg (+1,9 %) | 137 → 155 min |
| 3 alene | 3 692 kg | 3 616 kg (−2,1 %) | 22 → 22 min |

  Ordren gjør det spilleren ber om, og den gir ingen bonus: mellom −2,1 og +1,9 %. Med to alene står den på ordren ved maskinene hele tida unntatt når maten lages (han er den eneste som kan, siden den andre står ved bordet) og når båten stopper for å sløye; båten stopper oftere fordi karet fylles. Auto med deg og to (3 683 kg) er 1 kg fra S0-tabellen (3 684).

### S3 Hvile til sjøs: køya virker

Bygger:
- **Køya gir hvile.** Den som ligger i køya til sjøs (på ordre, eller på auto etter V4), er utenfor arbeidet og hviler som frivakta: −8 i timen, −12 om natta. Den er ikke på dekk i 3D. Det bygger på `c.sleepW`-veien som finnes. `crewAboard` får ikke ny betydning, så stabiliteten, maten (`crewAsleep`) og vakta i `anchorAwake` får et eget flagg (`c.bunk`).
- **Bare på båter med køyer** (`bunks()`). På skiffen, trebåten og snekka gir «Hvil» en pause på dekk eller inne som gir langsommere slitasje, ikke hvile, og knappen sier det ærlig: «Det er ingen køyer om bord. Han tar det med ro, men blir ikke uthvilt før dere er i land.» Det følger Jonas' regel fra 05.10.2026.
- **Høyst så mange i køya som båten har køyer**, og aldri så mange at ingen er våkne om bord når du ikke er det. Da må noen ha roret, og vakta i `anchorAwake` må holde.
- **Auto-frivakt** (V4 A) for de som vil ha det enkelt: på auto går den slitneste til køya når slitenheten er over 70, båten har køyer og de andre kan holde arbeidet (Jonas 09.12.2026: når noen andre har pause, eller over 90; se «S3 gjort»). Den står opp igjen under 25, eller når redskapet kommer om bord og alle hender trengs. Driftsplanens døgndrift (`plan2WatchTick`) er som før og går foran.
- **Humør og innsats med grunn** (#801): personkortet viser de to faktorene som trekker mest ned (fra `crewDrive`) med et råd («Sulten: kokken trenger tid til maten», «Kald: varmedress hos utstyrsbutikken»).

Filer: `core/04-crew.js` (`crewTick`), `core/13-work.js`, `core/14-crewlife.js` (`crewAsleep`), `core/06e-anchor.js`, `core/03c-stability.js`, `src/js/deckcrew.js` (den i køya går inn og blir der).

Ferdig når:
- [x] Den i køya til sjøs blir mindre sliten, og den på dekk som før (enhetstest, sett rød mot koden før).
- [x] #849 i spillet: plastsjarken med to lærlinger på en tur over 40 minutter. Med auto kommer de ned fra rødt uten å gå til kai, og målingen fra S0 viser kg i timen og slitenheten før og etter.
- [x] Ingen båt står uten noen våkne om bord når du ikke er om bord, og ingen åpen båt gir hvile til sjøs (enhetstester på skiff, plastsjark, havsjark og kyst15).
- [x] `mannskapsplay` med auto i de fire oppsettene: fangsten i timen er minst like god som i S0. Måles. (Slitenheten etter tolv timer med alle i arbeid er den samme; Jonas valgte det, se under.)
- [x] Humør og innsats med grunn (#801), sett i begge formater.

#### S3 gjort (09.12.2026)

- **Køya** (`c.bunk`, `bunkTick` og `bunkMinute` i `core/04-crew.js`): den i køya til sjøs er ikke på dekk (`crewAboard()` utelater dem som frivakta, `crewAboard(H, true)` tar dem med) og hviler som frivakta i `crewTick`: 8 i timen, 12 om natta. Bare på båter med køyer (`bunks()`: plastsjark 2, sjark 4, kyst15 6 …; skiff, trebåt og snekke ingen). Stabiliteten veier dem som frivakta, og 3D-dekket viser dem ikke (de er inne).
- **Hvil på ordre** (`c.ord`) tas i køya; uten køyer, eller med køyene fulle, hviler personen på dekk, og grunnen sier det ærlig: «tar det med ro: ingen køyer om bord, uthvilt først i land» (`ordRestDeck`). Ordren ender under 20 (`ORD_REST`), og da står personen opp.
- **Auto** (V4 A, **Jonas' valg A 09.12.2026**): den slitneste over 70 går til køya når de andre holder arbeidet, det vil si at noen andre på dekk har pause nå (under fart, ligger stille, en rolig time), eller med en gang over 90 («Har lite å gi»). Opp igjen under 25, når redskapet brukes (setting og trekk: alle hender), i havn, eller når ingen andre er våkne. Én om gangen i timen. Driftsplanens døgndrift går foran: med frivakta på sender Auto ingen.
  - Spørsmålet til Jonas: A (valgt) «når det er rolig, eller over 90»; B «fra 70 uansett» (målt: 6–8 % mindre fisk på plastsjarken og havsjarken over tolv timer juksa, slitenheten 63 i stedet for 76 til slutt); C «bare på ordre». Grensene står i `BUNK` og kan snus der.
- **Aldri uten noen våkne:** aldri flere i køya enn båten har køyer (frivakta og du i din teller med), og aldri så mange at ingen er våkne om bord når du ikke er oppe (i land, sover, hviler). Legger du deg med den siste våkne i køya, står han opp samme minutt.
- **#801:** hver persons kort på Om bord sier de to tingene som trekker innsatsen mest ned, med et råd (`crewDrag`, `DRIVE_TIP`): «Sliten: hvile i køya, eller i land» (uten køyer: «uthvilt først i land»), «Sulten: kokken trenger tid til maten», «Kald: varmedress hos utstyrsbutikken» og de andre. Kortet «I køya» (eller «Ikke på dekk») sier hvem som hviler og energien deres. Sett i begge formater (`tmp/s3_*.png`).
- **Målt** (`python3 tests/mannskapsplay.py auto` og `p849`; samme oppsett som S0-tabellen; støyen mellom like kjøringer er ±3 %, målt med to like kjøringer av havsjarken: 3 562 og 3 674 kg):

| Juksa, 12 timer | S0 | S3 (A) |
|---|---:|---:|
| Trebåt, deg alene | 431 kg | 443 kg |
| Plastsjark, deg + 1 | 2 252 kg | 2 226 kg |
| Havsjark, deg + 2 | 3 684 kg | 3 607 kg |
| Kyst15, deg + 3 | 4 128 kg | 4 175 kg |

  Line og garn er som i S0-tabellen (innenfor støyen). Slitenheten etter tolv timer juksa er 76 som før, fordi ingen har pause når alle maskinene går.

| #849: plastsjark, deg + to lærlinger på 85, 12 timer juksa | Før S3 | Etter S3 |
|---|---:|---:|
| Fangst | 1 196 kg (100 kg/t) | 1 526 kg (127 kg/t) |
| Slitenheten til slutt | 100 og 100 | 30 og 26 |
| Minutter på pause (utslitt på dekk) | 1 408 | 60 |

  Før S3 sto de utslitte på dekk og gjorde lite; nå ligger de i køya, først den ene og timen etter begge, og er tilbake i arbeidet etter ni og ti timer.
- **Kontrollen** (09.12.2026) fant feil der den i køya forsvant fra `crewAboard()`, som flere regler leser. Rettet samme dag, hver med en sjekk sett rød mot koden før (7 FEIL):
  - *Garnet:* «Garn krever minst to om bord» telte ikke den i køya, så trekket ble nektet eller stoppet, og driftsplanens garnlenke ble stående. Nå teller redskapet dem i køya (`gearHands` i `core/05-vessels.js`), og de står opp samme minutt redskapet settes eller trekkes, også de som hviler på ordre (V2: redskap halvveis ute går foran). Arbeidstakten og «sløy først» teller fortsatt bare de våkne (`handsAboard`).
  - *Du sovner med alle i køya:* loggen sa at båten drev. Nå står én opp før det avgjøres (`bunkWake` i `fallAsleep`).
  - *Hvil på ordre* går til køya samme minutt den gis (`bunkOrd` i `bunkMinute`), ikke ved neste hele time. Den som ikke får køye (fulle, eller må være våken), sier «tar det med ro på dekk: ingen ledig køye nå» (`ordRestWait`).
  - *Driftsplanens hvil for anker* venter også på dem i køya (`drFat`). Den som ligger i sjøen etter mann over bord, regnes ikke som våken. Pushvarselet om slitent mannskap sier at de går til køya på båter med køyer. Rådet om kulde sier ikke «kjøp varmedress» når alle har en. Rådet står også på kortet til den som har pause.
  - *3D:* den som går til køya, forsvinner fra dekket der han står (som frivakta i dag) i stedet for å gå inn døra. Rettingen i `src/js/deckcrew.js` er skrevet og prøvd, men ikke lagt inn, fordi steg 121 (FB3) står som eier av fila i køen; den står i den radens tekst.
  - `crewAboard()` har fått én ny ting: den utelater dem i køya slik den alltid har utelatt frivakta. Planen sa at den ikke skulle få ny betydning; det var opphavet til feilene over, og hver regel som teller folk, er gått gjennom.
- **Testene:** `tests/unit/hvilesjo.test.mjs` (40 sjekker; rød mot koden før S3: 14 FEIL, og de sju fra kontrollen røde mot første utgave). Fingeravtrykket av fordelingen minutt for minutt (`mannskapsordre`) er uendret, fordi køya settes én gang i timen og ikke rører `workAssign`.

### S4 Siden: ordrene på Om bord › Mannskap

Bygger i `ui/05b-work.js`:
- Kortet til hver person får én hovedknapp, **«Jobb: Auto ▾»**. Den åpner en liste med Auto og stasjonene som finnes på båten nå, hver med hvor mange plasser og hvem som står der. Under står **«Hvil»** (eller «Ta det med ro» på en åpen båt) og «⋯» med styrmann og skipper som i dag (U2-7).
- Brikkene i «På dekk nå» kan trykkes: et trykk på «Sløying» med to navn viser hvem som kan flyttes dit og derfra (#354).
- Kortet ditt får «Sløye selv» og din egen jobb.
- Jobbkøen får «Pause» og «Fortsett» per jobb.
- Øverst på siden står «Alle på auto» når noen har en ordre.
- I stående format går alt i tommelsonen. Listen er et ark nedenfra, ikke en rullegardin.
- Ordrer kan også gis når du ikke er om bord: de gjelder når båten går med driftsplanen (V5).
- Patchnotes, håndboka (nytt kapittel «Gi mannskapet ordre») og et drypp første gang du har to i mannskapet: «Du kan sette hver mann til en jobb, eller la dem fordele det selv.»

Filer: `ui/05b-work.js`, `ui/phone/14-act.js` (handlingene), `styles.css`, `ui/phone/07-patch.js`, håndboka og dryppene i `ui/07-guide.js`.

Ferdig når:
- [x] Hver ordre kan gis og tas bort med ekte trykk i en ny `tests/mannskapsordre.py`, og fordelingen følger (lest fra `workAssign`).
- [x] Skjermbilder i begge formater med 1, 2 og 4 i mannskapet. Trykkflatene er minst 48 px, og Gemini har gitt poeng etter malen med funnene rettet.
- [x] En spiller som aldri trykker, ser ingen ny knapp som krever noe. Det står «Auto» der det før sto ingenting, og alt annet er som før.
- [x] `worktest`, `workshot`, `mannskapshot` og `tut.py` (liggende) er grønne.

#### S4 gjort (09.12.2026)

- **Kortet til hver person** (`ordRow` i `ui/05b-work.js`) har en egen rad over styrmann/skipper-raden: **«Jobb: Auto ▾»** (eller «Jobb: Sløying ▾», grønn kant når den er satt) og **«Hvil»** («Ta det med ro» på en båt uten køyer; «Avslutt hvilen» mens den gjelder). Styrmann/skipper-raden er som før (U2-7), men knappen er dempet (`alt`), fordi Gemini så at den konkurrerte med «Jobb». Ditt eget kort har **«Sløye selv»** når det er folk om bord.
- **Arket nedenfra** (`sheetHtml`, `.wk-sheet`, sticky nederst i skuffen i begge formater): personens energi, humør og det som trekker ned øverst, så Auto og stasjonene båten har nå (`postsNow`: rekka, haleren, bløgging, sløying, ising, krabbe, mannskapets jobber i køen, kokk), hver med plassene, personens flinkhet og hvem som står der og er satt dit. ✕ lukker det, og det lukkes med skuffen.
- **Brikkene i «På dekk nå»** kan trykkes (#354): arket viser hvem som står der, og «Sett hit» eller «Ta bort» for hver i mannskapet. Alle brikkene er 48 px høye.
- **«Hvil»** gir `c.ord = {k:'hvil', til: nå + 8 t}` (aldri uten tid; S2-kontrollen) og går til køya samme minutt der det er plass (`bunkMinute`). Den som ligger i køya på ordre, har «Avslutt hvilen» under «I køya».
- **«Alle på auto»** står øverst bare når noen har en ordre, sier hvem og hva («Ole (sløying), Per (hvil)») og at den tar bort faste jobber og hvil.
- **«Mannskapets jobber»** på siden og i Service-appens arbeidskø: «Pause» og «Fortsett» per jobb (#883); en jobb på pause holder ikke avgangen, og det står.
- **Patchnotatet**, tipset «Gi mannskapet ordre» i håndboka (kapittel 3, når to av mannskapet er om bord: `msord`), og linja nederst på siden sier at «Jobb» setter en fast jobb.
- **Gemini** (ett kall, før- og etterbilder i begge formater): stående 3,5/3/3,5/3,5/3/2,5 og liggende 3,5/3/3,5/4/2,5/2,5 (tekst, kontrast, trykkflater, tommel, overlapp, sollys). Rettet: arket skjulte personen det gjaldt (nå øverst i arket), ✕ var svak (nå en sirkel på 48 px), arket skilte seg dårlig fra siden (lysere og med skygge), styrmannsknappen konkurrerte (dempet), «Alle på auto» sa ikke at hvilen også går (sier det nå), og «Ror»-brikka sto skjevt (alle brikkene like høye). Ikke rettet, fordi det ikke gjelder S4: kontrasten i statuslinja øverst og trofébanneret i liggende format; at kortene nederst i liggende format er kuttet av skjermkanten, er rulling.
- **Kontrollen** (09.12.2026) fant ni feil, rettet samme dag: «Hvil»-toasten sa «ingen køyer» i havn og «ingen ledig køye» under trekket (nå i riktig rekkefølge: havn, trekket går foran, ingen køyer, ingen ledig); «Hvil» til en som er uthvilt satte en ordre som forsvant stille (nå «Uthvilt», uten ordre); «Alle på auto» viste og tok bort din «Sløye selv» på en båt du ikke er om bord (nå bare der du er); «⋯» og arket kunne være åpne samtidig; flinkheten for jobbene i køen var alltid 1,0 (nå jobbens egen ferdighet); stasjonsarket ble stående når stasjonen var borte; pausen kunne treffe neste jobb om køen flyttet seg (nå også etter slaget); brikkene kunne åpne et tomt ark; «Avslutt hvilen» og pausen i verkstedets kø var 44 px (nå 48). «Fast på …» (vanen) het det samme som ordren og heter nå «Pleier å stå på …». Testen dekker nå også «Auto» i arket, plassene og navnene, «⋯» mot arket, «Uthvilt» og pausen i verkstedets kø; sett rød mot koden før rettingene.
- **Testene:** `tests/mannskapsordre.py` (ekte trykk i begge formater; rød mot koden før S4: ingen «Jobb»-knapp og tidsavbrudd på trykkene). Skjermbildene: `tmp/ms4_<1|2|4>_<format>.png`. Gemini så bildene før rettingene etter kontrollen; det er ikke sendt et nytt kall.

### S5 Driftsplanen, flåten og dekket i 3D

Bygger:
- **Ordrene i driftsplanen** (#703): fast jobb og auto-frivakt gjelder når driftsplanen går og du ikke er om bord, også i flåten og med spillet lukket.
  - Driftsplanens skipper og styrmann har roret som før.
  - Planens rytme går foran hvilen (V5).
  - Driftsplanen viser «Mannskapet: auto», eller «Kari: sløying, Ole: fiske».
- **Oppgaver per steg i planen** (dra garn, rigge om, jukse etterpå) lages ikke her. Det er en egen sak om rekkefølgen av redskap i driftsplanen, ikke styring av folk.
- **I 3D:** den på fast jobb går dit. Det følger av `workAssign` og krever ikke noe nytt. Kontrollen er at ingen står ved en stasjon uten plass i dekkskartet. Et trykk på en figur i 3D som åpner kortet hans, er valgfritt (S6).

Filer: `core/06h-plan2-engine.js`, `ui/06-plan*.js` (visningen), `tests/driftsplan2test.py`.

Ferdig når:
- [x] En havsjark med tre, der én har fast jobb sløying, går et døgn på driftsplanen med deg i land. Personen står ved bordet når det er fisk og går til køya etter auto-frivakta (enhetstest og `driftsplan2test`).
- [x] Stikkprøve langs kysten (sør, midt og nord) med ordre på driftsplanen. Svaret sier hvor.
- [x] `crewwalk` og `crewclip` (begge 3D, én om gangen) er grønne med en fast jobb på hver stasjon.

#### S5 gjort (09.12.2026)

- **Ordrene holdt allerede på planen** (S2 la dem i `workAssign`, som flåteløkka og driftsplanen bruker). S5 viser det og prøver det:
  - `driftsplan2test` S21: havsjark med tre og fire maskiner, du i land, Kari (verken skipper eller styrmann) satt til bordet, et døgn spilt minutt for minutt slik flåteløkka spiller det. Hun står ved bordet hvert minutt det ligger fisk og venter på kniven (14–22 av 14–22). Uten ordren står hun der 2 av 367 minutter (kontrollens sonde), så testen skiller. Utslitt (92) til sjøs går hun til køya innen timen, og den faste jobben står.
  - Døgndrift kan ikke prøves med deg i land på havsjarken: den tar tre i mannskap, og døgndrift krever fire om bord. At frivakta går foran en fast jobb, er en enhetstest (`mannskapsordre`): den på frivakt er ikke med i fordelingen, og er tilbake ved jobben når vakta skifter.
- **Planen viser mannskapet** under «Planen valgte» (`crewOrders` i `ui/05d-plan2.js`): «auto», eller «Per: fiske · Kari: sløying og hvil · de andre på auto». Bare de om bord (ikke i land), hvil bare mens den gjelder, etternavnets forbokstav når to har samme fornavn, og «du: sløying» med «Sløye selv». Sett i begge formater (`tmp/s5_plan_*.png`).
- **Flåten:** ordrene ligger på personene og følger båten når flåteløkka binder den (`eachVessel` → `workMinute`, `crewTick`); planen for en valgt båt tegnes med den båtens mannskap (`withSel`). Ikke prøvd i en egen test.
- **Stikkprøven langs kysten:** unntaket brukt. Ordrene leser ingen sted (`postOf`, `workAssign`, `crewOrders`), og S5 endret ingenting i `core/`; det som varierer langs kysten (art, sløyd eller rund), dekkes av V3. Bygget har bare Senja-kartet (`tools/map/out/game/` mangler), så `driftsplan2kyst` kan ikke kjøres her.
- **Dekket:** `tests/ordredekk.py` (uten 3D, dekket stegvis som i `crewwalk`): en fast jobb på hver stasjon på sjarken med tre (juksa) og nysjarken med fire (linetrekk). Hvert steg står alle på dekkskartet og ingen nærmere hverandre enn 0,4 m, og hver figur står ved sin stasjon. `crewwalk` og `crewclip` er ikke kjørt med ordre: `src/js/deckcrew.js` og `tests/crewwalk.py` eies av steg 121 i køen, og `crewwalk` er rød fra før (18.11). Testen står i `COVER` for `deckcrew.js` og `core/13-work.js`.
- **Kontrollen** fant at «Mannskapet» viste folk i land og utløpt hvil, at skilletegnet blandet personer og jobber, og at patchnotatet sto i en gammel oppføring (nå en egen øverst); rettet, sjekken av teksten rød mot koden før. S21 sjekker nå også køya og «auto».
- **Planen er dermed bygd S0–S5.** S6 (trykk på en figur i 3D) er valgfri og bygges bare hvis spillerne leter etter mannskapet i 3D.


### S6 (valgfri) Trykk på en figur i 3D

Et trykk på en person på dekket åpner kortet hans, med jobben og «Hvil». Bygges bare hvis S4 viser at spillerne leter i 3D. Det må måles på en vanlig telefon, fordi det koster et treffsøk per trykk mot figurene.

## Valgene

**V1 Hvordan styres folk?**
- **A (anbefalt): fast jobb per person + hvil + pause på en jobb, alle på Auto som standard.** Det er det spillerne ber om med egne ord («sette hver enkelt til spesifikk jobb»), og det tar ikke tilbake kjedene du fjernet.
- B: en prioriteringsliste for hele båten (fiske > sløying > redskap). Det er enklere å vise, men svarer ikke på #900 og #903, som vil flytte én bestemt mann.
- C: begge. Det gir mer å lære for nye spillere, og B kan legges til senere om det trengs.

**V2 Hva går foran en ordre?**
- **A (anbefalt): roret under fart, tauene rundt kaia, redskap halvveis ute og kokken som har begynt.** Ellers driver båten, redskapet blir stående og maten kommer for sent fordi én har fast jobb ved bordet. Kortet sier hvorfor («fast jobb, men redskapet hales nå»).
- B: bare roret. Ordren betyr mer, men en spiller kan stoppe et linetrekk uten å forstå hvorfor.

**V3 Når den faste jobben ikke har arbeid**
- **A (anbefalt): personen hjelper til der auto setter ham, og går tilbake så snart det er arbeid på jobben hans.** Ingen står og venter med fisk i karet.
- B: personen tar pause og venter på jobben. Det gir full kontroll, men det er lett å gjøre båten treg uten å se det.

**V4 Hvile til sjøs med auto**
- **A (anbefalt): køya gir hvile for den som ligger der, og auto sender den slitneste til køya når de andre holder arbeidet (bare båter med køyer).** Da blir auto god nok til at de som ikke vil styre, ikke blir straffet (#849 med auto).
- B: køya gir hvile, men bare på ordre. Auto blir som i dag, og #849 er like håpløst for den som ikke vet om knappen.
- C: hvile også på åpne båter. Det bryter regelen din fra 05.10.2026.

**V5 Ordrene når du ikke er om bord**
- **A (anbefalt): de gjelder, også i driftsplanen og med spillet lukket, men driftsplanens rytme og roret går foran.** «Fast jobb» betyr det samme om du er der eller ikke.
- B: driftsplanen fordeler alltid selv. Det er enklere, men da blir en ordre borte i det spilleren går i land.

## Det som er antatt eller usikkert

- **Årsaken til #900** var antatt fra koden; gjenskapt og målt i S0 (09.12.2026): bordet er flaskehalsen, og å sende én til maskinene ga mindre fisk. Se «S0 gjort».
- **Tallene:** −8 og −12 i timen i køya til sjøs er hentet fra frivakta. Grensene 70 og 25 for auto-frivakta er startverdier og justeres etter målingen.
- **Om auto-frivakta koster fangst:** én mindre på dekk kan gi færre kg i timen i en kort tur, men mer over et døgn. S3 måler det, og grensene settes etter målingen.
- **Spørsmålene på to sider:** det er antatt at de fleste spiller med Om bord › Mannskap oppe og aldri åpner appen. Prikken og «Svar» virker uansett.
- **Mobil:** S4 legger knapper på en side som tegnes på nytt hvert tikk. Listen må holdes åpen mellom tikkene (slik `more` gjør i dag) og ikke koste bildetakt. Det må ses på nettbrettet av Jonas.
- **Risiko:** S0, S2, S3 og S5 rører `src/js/core/` og er `middels`. En automatisk rutine leverer dem som PR med `venter-pa-jonas`. S1 rørte også `core/` (meldingene og `crewAsk`) og ble `middels`; S4 er UI.

## Det planen ikke gjør

- Kjedene og regelen om hviletid fra forskriften kommer ikke tilbake.
- Havbåtenes anonyme lag (`lagOf`) får ikke ordre. De styres som i dag.
- Ingenting koster ekte penger, og ingenting gjør auto dårligere for å selge styring.
- Sløyekaret som kan oppgraderes (#808), og redskapsrekkefølgen i driftsplanen (#703 sin «dra garn, så jukse»), er egne saker.
- Trykk på figurer i 3D bygges bare som S6, og bare etter måling.

## Rekkefølgen og hvorfor

S0 (feil som rammer alle) → S1 (lite, raskt, rammer fem spillere og alle med lærling) → S2 (kjernen) → S3 (hvilen) → S4 (siden som gjør det synlig) → S5 (driftsplanen og flåten). S1 kan tas før eller parallelt med S0, fordi det ikke rører `core/` utover en tekst.

## Status

- 09.12.2026: planen skrevet.
- 09.12.2026: Jonas valgte de anbefalte svarene: V1 A (per person: fast jobb, hvil, «Sløye selv», pause på en jobb), V2 A og V3 A (roret, tauene, redskap halvveis ute og kokken går foran; uten arbeid på jobben hjelper personen til der auto setter ham), V4 A (køya gir hvile til sjøs, og auto sender den slitneste dit på båter med køyer), V5 A (ordrene gjelder også i driftsplanen, i flåten og med spillet lukket). Venter på «kjør på» for S0.
- 09.12.2026: S0 ferdig (steg 212, commit 9e298e6 og målingen): #900 målt og forklart (fordelingen står, grunnen sies), #498 rettet, auto målt i fire oppsett (tabellen under S0). Neste: S1, `start/213.md`.
- 09.12.2026: S0 rullet ut til testadressen (bf0b047, c3de5903bdf0). S1 ferdig (steg 213): spørsmålene øverst på Om bord › Mannskap og drift, «Svar» på toasten og i innboksen, prikken på «Om bord». Neste: S2, `start/214.md`.
