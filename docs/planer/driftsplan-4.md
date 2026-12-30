# Driftsplan 4: skipperen driver båten, du driver rederiet (plan 30.12.2026)

Status: **forslag, venter på Jonas.** Ingenting er bygd. Andre utgave 30.12.2026, etter innspill fra Codex (videresendt av Jonas) og en ny kontroll av tallene, som rettet «glemt ror» (kapittel 3).

## 1. Hva Jonas ba om

Jonas 30.12.2026, etter gjennomgangen av de mest ønskede endringene fra spillerne (driftsplanen lå øverst):

> «Ja, oss legge en skikkelig plan for hva vi ønsker at driftsplan skal bli for noe, og hva som er mulig. Kom gjerne med forslag»

> «Det vi må huske er at driftsplanen skal være idle-elementet av spillet og at et stort element av spillet er at spillere bygger rederier med flere båter, så at driftsplanen fungerer sømløst med alle båter, antall båter, alle redskap, alle arter og alt sånt er essensielt tenker jeg.»

Det er det samme som visjonen (`docs/systemer/visjon.md`): «Hver båt har skipper og driftsplan. Flåten fisker, leverer og fyller drivstoff og is mens spilleren er borte.»

## 2. Målet

**Skipperen driver båten, du driver rederiet.** Du sier hvor og med hva, og båten går til du sier noe annet. Du kan gi en ordre om det du bryr deg om, og resten gjør skipperen. Kommer du tilbake etter en natt, har alle båtene arbeidet, og du ser hva hver av dem gjorde og hva som trenger deg.

Spilleren skal kunne være **fisker** (kjøre båten selv), **skipper** (bestemme hvordan én båt drives) og **reder** (styre flåten), og gå mellom dem når som helst (Codex' inndeling).

Seks regler for alt som bygges her:

1. **To valg er nok.** Sted, redskap, Start. Ingenting nytt må besvares før start.
2. **En båt står aldri uten grunn.** Enten går hun, eller så står det hva som mangler, med en knapp som ordner det.
3. **Det som gjelder én båt, må tåle fem.** Med fem båter og åtte innstillinger er det førti ting å holde styr på. Rederiet viser derfor unntakene, og et oppsett kan kopieres.
4. **Den som kan fiske, tjener mer enn den som bare trykker Start** (designmålet i `docs/planer/balanse-redskap.md`). Ordrene er der kunnskapen gir uttelling.
5. **Skipperen følger ordren, han legger ikke strategien.** Han finner fisken i ringen, bedre jo mer erfaring og jo bedre ekkolodd (finnes: `DRP3.sok.sig`, `plan3Reader`). Han velger ikke ringen, arten eller mottaket som betaler best, og han foreslår aldri et bedre sted.
6. **Redskap i sjøen har alltid en plan.** Ingen endring, pause eller sletting får skipperen til å glemme det som står ute.

## 3. Hvordan det er i dag

### Tallene

Bruksdata fra spillere med samtykke, 23.–30.12.2026 (`events`: `plan_day`, `plan_stop`, `plan_wait`), og `players`:

| Hva | Tall |
|---|---|
| Spillere med en driftsplan i gang | 435 av 691 |
| Hele plandager der planen selv hadde båten under en halv time på sjøen | 2 023 av 10 013 (20 %) |
| … mest fordi spilleren kjørte sin egen rute | 1 531 dager hos 208 spillere |
| **… da sto båten virkelig, av andre grunner** | **492 dager (5 %)** |
| … mest fordi hun ventet på været | 235 dager hos 143 spillere |
| … mest fordi planen ikke fant noe å gjøre | 115 dager hos 45 spillere |
| Pauser, og hvor mange som startet igjen innen to minutter | 8 529, og 5 024 (59 %) |
| Aktive spillere med mer enn én båt | 63 av 1 455 |
| … som bruker planen, og som til vanlig har alle båtene på den | 60, og 10 |

Tre ting følger av dette:

- **Planen er mer pålitelig enn første utgave sa.** «Tatt over» er i alle 3 658 tilfellene at spilleren la sin egen rute, ingen tok roret for hånd. Hos spillere med én båt varte 425 av dem over ett spilldøgn, til sammen 45 703 spilltimer. I 82 (65 spillere, 8 967 timer, 20 %) hadde båten verken levert eller gått ut det siste døgnet eller mer. **Resten er for det meste folk som spiller selv.** Den glemte tida er omtrent like stor som ventingen på været.
- **Folk stopper planen for å endre den.** Ringen og redskapet er låst mens den går, og hver stopp avbryter turen der båten er.
- **Rederiene kjører ikke alle båtene på plan.** Tallene sier ikke hvorfor. De er få, så det må ses på båt for båt.

### Det spillerne ber om

Spillere som har skrevet det i spillet (39 ulike til sammen, 24 av dem siden 16.12.2026). I tillegg har seks skrevet om driftsplanen på Discord, mest om mottaket og vaktene:

| Ønske | Spillere | I motoren i dag |
|---|---|---|
| Fisk bedre i ringen, tegn eller gjør den større | 11 | Ringen er fast per redskap, båten søker med ekkoloddet |
| Velg fiskemottak (#784) | 11 | Finnes (`o.land.port`), men planen velger |
| Velg hvor lenge redskapet står | 7 | Finnes per felt (`q.soak`), fast 8 t line, 24 t garn, 48 t teiner |
| Flytt ringen eller velg neste felt uten å stoppe, flere ringer | 4 | Mangler. To ringer bare med juksa |
| Velg når den leverer | 4 | Finnes (hver tur, hvert N. døgn, full last), men planen velger |
| Velg avgang, dagdrift eller døgndrift | 4 | Finnes (`o.dep`, `o.rhythm`), men planen velger |
| Gå ut i mer sjø med de større båtene | 3 | Fast tak på 2,5 m (`P3_SEAMAX`), også for kystbåtene på 15 og 21 m |
| Fisk etter en bestemt art, sjøkreps eller leppefisk | 2 | Bare gjennom redskap, agn og utstyr |

**Det meste er altså mulig uten ny motor.** Driftsplan 2 hadde valgene, og Driftsplan 3 fyller dem ut selv.

### Hva planen dekker

| | Virker | Virker ikke, eller ikke sett |
|---|---|---|
| **Redskap** | Juksa, line, garn, teiner, autoline, snøkrabbeteiner | Leppefiskteiner (planen teller dem ikke, `ownedUnits`). Snurrevad kommer med S5 i `snurrevad.md`; trål og not er ikke til salgs |
| **Flere redskap** | Ett, og juksa ved siden av | Line og garn i samme plan (`rigBlock` krever tom sjø før omrigging) |
| **Arter** | Alt redskapet tar | Å velge målart. Sjøkreps og hummer er med i søket, men er ikke prøvd over flere døgn |
| **Båter** | Fra skiff til havbåtene | Båter med plass til én går bare med deg om bord |
| **Flere båter** | Hver båt har sin plan, og Rederi viser «Nå» og varslene | Ingen felles oversikt over planene, ingen kopiering. `fleet2test` går en uke med to båter; jeg fant ingen test der flere enn to går på plan sammen |
| **Båtbytte** | Planen advarer når båten mister fisket uten deg (`06g-plan2.js`, kontrollen) | «Ta roret» på Rederi bytter båt uten å si hva den du forlater, mister (`vboard` i `14-act.js`; `access()`, `openVesselId`, `S.tripOwner`) |
| **Penger** | Is og diesel kjøpes av seg selv | Kjøpene kan bruke kassakreditten (`spendable`), uten noen reserve |
| **Stell** | Diesel, is, agn, egning, bøting ved kai | **Motorservice:** må bestilles for hånd på verftet for hver båt |
| **Borte lenge** | Inntil 14 spilldøgn (56 ekte timer) spilles av | Er du borte lenger, hoppes resten over (`WORLD_SIM_MAX`). 176 av 716 spillere hadde minst ett opphold over 56 timer 19.–30.12. (målt på sidelastinger, så omtrentlig) |

## 4. Fasene

Hver fase er én økt om ikke annet står, og hver er nyttig alene. **Alle fasene prøves på flere båter, alt redskapet planen støtter, og i sør, midt og nord.**

### D4-1: Båten går alltid (to til tre økter)

- **Først steg 267** (klart i køen, valgene tatt 16.12.2026): lik fangst åpent og lukket. I et konstruert forsøk der hvert veisøk svarte 25 sekunder for sent, mistet båten en hel tur (429 mot 1 535 kg, `docs/planer/fangst-lik.md`, `lukketvt`). Punkt 1 av 5 er ferdig.
- **Dekningstesten** (ny `tests/plandekning.py`): hver båt til salgs med hvert redskap hun kan ha, tre steder, sju spilldøgn, åpent og lukket. Én linje per kombinasjon: leveringer, timer stille og hvorfor. Tabellen er fasiten for «virker med alt». Den går om natta, ikke ved hver endring.
- **Rederier på 1, 2, 5 og 10 båter,** borte i 8, 24 og 56 timer: hvor lang tid det tar å spille av fraværet på en strupet prosessor. Tallet avgjør V6.
- **Hvorfor rederiene har båter uten plan,** båt for båt: mannskap, adgang, redskap eller valg.
- **To rettinger som alt er laget, tas inn:** #1149 (planen langt til havs stoppet på «Velg hvor båten skal ligge hjemme», et valg siden ikke har; 141 ganger hos 8 spillere på en uke) og #1054 (båten går ut og snur for sjøen flere ganger på rad).
- **Meldingene om redskap som ikke trekkes og båter som ikke går ut** gjenskapes og rettes: #2021, #1998, #1957, #1728, #1726, #1674, #1473, #1370, #1333, #1237, #1146, og sak #1112.
- **«Ingen garn om bord» dag etter dag:** planen sier det én gang, med knappen til det som ordner det.
- Filer: `core/06d`, `06g`, `06h`, `06k`. Ferdig når alle kombinasjonene leverer eller sier hvorfor de ikke kan, og åpent og lukket gir samme landinger.

### D4-2: Roret, båtbyttet og redskapet i sjøen (valg V2)

- **Skipperen overtar når ruta di er ferdig** og båten har ligget stille i seks spilltimer. Meldingen når du tar over, sier det og har knappen «Jeg beholder roret». En pause du har satt selv, røres aldri.
- **Båtbyttet sier hva det koster før du går:** «Går du om bord i «Nordlys», kan «Sjøbris» bare levere torsk, hyse og sei som bifangst», med «Gå om bord» og «Bli her».
- **Tre ordre når redskap står ute:** «Trekk og flytt», «Trekk, lever og stopp» og «Pause nå». Å trekke og sette på nytt er det planen gjør til vanlig.
- Filer: `core/06h` (`plan2Resume`), `ui/05d-plan2.js`, `ui/phone/14-act.js` (`vboard`). Prøves på båter i åpen og lukket gruppe.

### D4-3: Ordre til skipperen (valg V1 og V5)

- Hver rad under «Planen valgte» får «Endre»: **mottak, ståtid, levering, avgang, rytme og sjøgrense**. En rad du ikke rører, velger planen som før. En rad du har endret, er merket «Din ordre» og kan gis tilbake.
- **Mottaket har to grader:** «Helst her» (skipperen tar et annet når dette ikke går, og sier fra) og «Bare her» (han venter og varsler). De andre ordrene har én grad, ellers blir det for mye å holde styr på.
- **Når kvoten er tatt:** fortsett som nå, lever og vent på ny ordre, eller bytt til et redskap eller sted du har valgt på forhånd (det siste etter D4-6).
- **Virker mens planen går.** Ståtid, levering, avgang og sjøgrense gjelder fra neste gang det betyr noe; nytt mottak når leia dit er funnet.
- **Sjøgrensen følger båten:** høyst fem prosent under det Vær-appen viser rødt for båten, som i dag for de små. Standarden for kystbåten på 15 m blir 3,3 m og på 21 m 3,8 m (der gult begynner), mot 2,5 i dag. De andre er som før, eller 0,1 m høyere.
- Ett nytt felt i planen (`o.valg`), tomt på alle planer som finnes. Det lagres, så PR-en får Jonas' ja. Døgndrift krever fortsatt fire om bord.

### D4-4: Rederiet på én side (valg V4)

- **Alle båtene i én liste:** hva hver gjør nå og neste gang noe skjer, i går (kilo, kroner, timer på sjøen) og om hun trenger deg. De som trenger deg, står øverst med knappen som ordner det.
- **Kopier oppsettet:** ny båt kan få planen fra en annen, med redskapet hun selv har.
- **Start klare båter og pause alle.**
- **Skipperen steller motoren,** og **rederiet har en reserve:** ett beløp på kontoen som ingen båt handler under, og kassakreditten brukes ikke av planen med mindre du sier det. Trenger flere båter penger samtidig, går diesel og agn foran service.
- Filer: `ui/phone/11-rederi.js`, `ui/05d-plan2.js`, `core/06h`, `core/06-services.js` (`autoRestock`). Fem og ti båter i dekningstesten, skjermbilder i begge formater.

### D4-5: Alle redskapene og artene

- Leppefiskteiner i planen, med eget naust når kvoten er tatt (#1657, #2017, #2084).
- «Fisk etter»: velg en art, så søker båten etter den i ringen. Krever et ekkolodd som skiller artene (CHIRP eller sonar).
- Sjøkreps og hummer prøvd over en sesong, og det dekningstesten ellers viser.

### D4-6: Steder i rekkefølge (valg V3)

- **Flytt ringen mens planen går:** båten trekker det som står, flytter seg og setter der.
- **Neste sted:** en liste med inntil fire ringer, for alt redskap. Båten drar videre når fangsten faller, feltet stenger eller kvoten er tatt, eller når du trykker «Gå til neste nå».
- **Ringen kan gjøres større eller mindre** innenfor det ekkoloddet rekker å søke, og kartet viser hvor båten satte redskapet.
- Siden sier aldri at et sted er nedfisket, bare at skipperen flytter. Tiden planen bruker på å lages med fire ringer, må måles på telefon.

### D4-7: Mens du var borte, per båt (valg V6)

- Skjermen etter fraværet får én linje per båt: levert, tjent, og hva hun tapte tid på («ventet 9 timer på været», «lå til service»).
- **Skipperen sier hva som skjedde, med en knapp når ordren kan endres:** «Garna sto 31 timer, og noe av fisken ble dårlig. Trekke etter 18?» Aldri et forslag om et bedre sted eller en bedre art.
- Ingen forventet fangst (Jonas 09.10.2026), og ingenting om at et felt er tomt.

**Senere, egne planer:** et fiskeriår per båt (torsk om vinteren, så hyse, sei og andre etter sesong, utstyr og adgang; Codex' idé, bygger på lista i D4-6), skipperens erfaring gjort viktigere, flere redskap på samme båt til samme tid (krever ny regel for omrigging), snurrevad (S5 i `snurrevad.md`), hvem som går hvilken vakt (`mannskapsstyring.md`), og planen knyttet til en bestilling.

## 5. Valgene

**V1. Hvordan spilleren styrer mer**
- **A (anbefalt): «Endre» på hver rad under «Planen valgte».** Nye spillere ser det samme som i dag, og den som vil styre, finner valget der svaret alt står.
- B: En bryter mellom «Enkel» og «Avansert» med hver sin side. Tydeligere skille, men to sider å holde like og et valg nye spillere må forstå.
- C: Ingen flere valg, bare bedre automatikk. Enklest, men da får de fleste av de 39 nei på det de har bedt om.

A endrer det du valgte 16.11.2026 (planen velger hjem og mottak uten «Endre»). Hjemmet foreslås fortsatt som planens valg.

**V2. Når du har kjørt din egen rute med planen på**
- **A (anbefalt): skipperen overtar når ruta er ferdig** og båten har ligget stille i seks spilltimer. «Jeg beholder roret» er ett trykk.
- B: Spilleren velger mellom fire måter hver gang (Codex' forslag). Mest kontroll, men et spørsmål ved hver av rundt 3 600 overtakelser i uka.
- C: Som i dag: båten venter til du gir den tilbake.

Første utgave ville ta båten tilbake også midt i spillerens egen drift, på et tall som var feil. Det er tatt ut.

**V3. Flere steder**
- **A (anbefalt): en liste båten går gjennom,** med det som får henne videre: fangsten faller, feltet stenger, kvoten er tatt. Ett søk om gangen, så det virker for alt redskap.
- B: Båten søker i alle ringene hver gang, som juksa gjør med to i dag. For line og garn ble søket regnet til 30 km mot 7.

**V4. Motorservice i planen**
- **A (anbefalt): skipperen tar båten til verftet og betaler fra kassa, over reserven rederiet har satt.** Et rederi må kunne gå uten deg.
- B: Bare varsel, som i dag.

A er et nytt unntak fra «ingen kjøp fra planen» (i dag bare agn, is og diesel). Kjøpet skjer fortsatt på verftet, så `docs/handelssteder.md` holder. Beløpstak per service trengs ikke: prisen er fast per båt (`svcCostOf`).

**V5. Når kvoten er tatt**
- **A (anbefalt): en ordre du kan gi, og ellers som i dag.** Planen fisker videre og sier fra hver dag, slik Jonas bestemte 27.10.2026 (en tatt torskekvote stoppet en kveiteplan).
- B: Planen leverer og venter med en gang en målart er tatt. Ingen fisk inndratt, men båter står uten at spilleren har bedt om det.

**V6. Borte i mer enn 56 timer: avgjøres etter målingen i D4-1**
- Å spille av alt er mest riktig, men en uke er 42 spilldøgn, og oppstarten kan bli treg. Alternativet er at skipperen gjør opp for resten etter snittet av de siste døgnene. Ingen anbefaling før tiden er målt.

## 6. Hva spilleren får å gjøre

- **Nå:** gi en ordre og se dagen endre seg.
- **I dag:** åpne spillet, se hva båtene tjente, ordne den ene som trenger deg.
- **Denne uka:** prøve ståtid, mottak og steder mot hverandre, og sette båt nummer to i drift.

**Hvordan vi ser om det virker** (samme spørringer som i kapittel 3, en uke før og etter):

| Mål | I dag | Etter |
|---|---|---|
| Hele plandager der båten står, og spilleren ikke kjører selv | 5 % | under 2 % |
| Egne ruter der båten til slutt står over et døgn | 82 i uka | under 20 |
| Pauser per spiller i uka | 21 | under 10 |
| Rederier som har alle båtene på plan | 10 av 63 | over halvparten |

Målene er mine startverdier. I tillegg leses av (Codex' liste): hvor mange som tar i bruk båt nummer to, inngrep per rederi og døgn, nettoinntekt per spilldøgn, og tiden det tar å spille av en natt.

## 7. Antatt eller usikkert

- Tallene gjelder bare spillere med samtykke og én uke i jula.
- `plan_day` teller bare det planen selv gjør. En dag på egen rute ser derfor stille ut, og det var feilen i første utgave. De 5 prosentene er dager der hovedgrunnen var noe annet enn egen rute.
- Når båten sist leverte eller gikk ut, er lest av hendelsene `sale` og `depart` hos spillere med én båt. En lang tur uten levering kan telle som stillstand, og drift som spilles av i ettertid, får for sent klokkeslett.
- Hvorfor rederiene ikke har alle båtene på plan, er ikke undersøkt. Adgangen som følger deg når du bytter båt, er en mulig grunn (Codex), sammen med mannskap og båter med plass til én. D4-1 skal finne det.
- Hvor lang tid fem og ti båter bruker på å spille av en natt på en vanlig telefon, er ikke målt.
- Magnus sa 11.12.2026 at han går gjennom koden til driftsplanen, og #782 og #784 er hans saker. Ingen endring under hans navn ligger i planens filer siden. Det må avklares med ham før D4-1.
- #1054 holder `core/06h-plan2-engine.js` til den er flettet.

## 8. Hva planen ikke gjør

- Ingen nye spørsmål før Start.
- Ingen ny motor, og ingen endring i hvor mye fisk det er eller hva den er verdt.
- Ingen ekte penger, og ikke noe av dette låses bak kjøp.
- Ingen forventet fangst, og ingenting som røper at et sted er nedfisket.

## Status

- 30.12.2026: planen skrevet (Jonas' økt, grenen `claude/beautiful-brahmagupta-o9lo5m`). Venter på valgene og klarsignal.
- 30.12.2026, andre utgave: Codex' innspill vurdert mot koden og tallene. Nytt: rollene, båtbyttet, ordre for redskapet i sjøen, reserven, kvoteordren (V5), langt fravær (V6), steg 267 først, og leppefisk og arter flyttet fram. Ikke tatt inn: tre grader på alle ordrer, og spørsmål ved hver overtakelse. Rettet: «glemt ror».
