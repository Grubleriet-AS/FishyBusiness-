# Driftsplan 4: skipperen driver båten, du driver rederiet (plan 30.12.2026)

Status: **forslag, venter på Jonas.** Ingenting er bygd.

## 1. Hva Jonas ba om

Jonas 30.12.2026, etter gjennomgangen av de mest ønskede endringene fra spillerne (driftsplanen lå øverst):

> «Ja, oss legge en skikkelig plan for hva vi ønsker at driftsplan skal bli for noe, og hva som er mulig. Kom gjerne med forslag»

> «Det vi må huske er at driftsplanen skal være idle-elementet av spillet og at et stort element av spillet er at spillere bygger rederier med flere båter, så at driftsplanen fungerer sømløst med alle båter, antall båter, alle redskap, alle arter og alt sånt er essensielt tenker jeg.»

Det er det samme som visjonen (`docs/systemer/visjon.md`): «Hver båt har skipper og driftsplan. Flåten fisker, leverer og fyller drivstoff og is mens spilleren er borte.»

## 2. Målet

**Skipperen driver båten, du driver rederiet.** Du sier hvor og med hva, og båten går til du sier noe annet. Du kan gi en ordre om det du bryr deg om, og resten gjør skipperen. Kommer du tilbake etter en natt, har alle båtene arbeidet, og du ser hva hver av dem gjorde og hva som trenger deg.

Fire regler for alt som bygges her:

1. **To valg er nok.** Sted, redskap, Start. Ingenting nytt må besvares før start.
2. **En båt står aldri uten grunn.** Enten går hun, eller så står det hva som mangler, med en knapp som ordner det.
3. **Det som gjelder én båt, må tåle fem.** Med fem båter og åtte innstillinger er det førti ting å holde styr på. Rederiet viser derfor unntakene, og et oppsett kan kopieres.
4. **Den som kan fiske, tjener mer enn den som bare trykker Start** (designmålet i `docs/planer/balanse-redskap.md`). Ordrene er der kunnskapen gir uttelling.

## 3. Hvordan det er i dag

### Tallene

Bruksdata fra spillere med samtykke, 23.–30.12.2026 (`events`: `plan_day`, `plan_stop`, `plan_wait`), og `players`:

| Hva | Tall |
|---|---|
| Spillere med en driftsplan i gang | 435 av 691 |
| Hele plandager der planen aldri sendte båten på sjøen | 2 023 av 10 013 (20 %) |
| … mest fordi spilleren hadde tatt over båten | 1 531 dager hos 208 spillere |
| … mest fordi hun ventet på været | 235 dager hos 143 spillere |
| … mest fordi planen ikke fant noe å gjøre | 115 dager hos 45 spillere |
| Pauser, og hvor mange som startet igjen innen to minutter | 8 529, og 5 024 (59 %) |
| Aktive spillere med mer enn én båt | 63 av 1 455 |
| … som bruker planen, og som til vanlig har alle båtene på den | 60, og 10 |

Tre ting følger av dette:

- **Glemt ror er den største grunnen til stillstand,** større enn været og feilene til sammen. Du tar roret, og planen venter til du trykker «Gi båten tilbake». Etter tre spilltimer lå båten ved kai eller stille i 450 av 1 150 tilfeller. I resten fisket eller seilte hun, og der spiller mange selv, så ikke alle dagene er tapt.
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
| **Stell** | Diesel, is, agn, egning, bøting ved kai | **Motorservice:** må bestilles for hånd på verftet for hver båt |
| **Borte lenge** | Inntil 14 spilldøgn (vel to ekte døgn) spilles av | Er du borte lenger, hoppes resten over (`WORLD_SIM_MAX`) |

## 4. Fasene

Hver fase er én økt, og hver er nyttig alene. Rekkefølgen er etter hvor mange som merker den. **Alle fasene prøves på flere båter, alt redskapet planen støtter, og i sør, midt og nord.**

### D4-1: Båten går alltid

- **Dekningstesten** (ny `tests/plandekning.py`): hver båt til salgs med hvert redskap hun kan ha, tre steder langs kysten, sju spilldøgn, åpent og lukket, og et rederi med fem båter samtidig. Den skriver én linje per kombinasjon: leveringer, timer stille og hvorfor. Tabellen er fasiten for «virker med alt», og den viser hva som må rettes.
- **To rettinger som alt er laget, tas inn:** #1149 (planen langt til havs stoppet på «Velg hvor båten skal ligge hjemme», et valg siden ikke har; 141 ganger hos 8 spillere på en uke; lukket 30.12. etter 24 timer uten klikk) og #1054 (båten går ut og snur for sjøen flere ganger på rad).
- **Meldingene om redskap som ikke trekkes og båter som ikke går ut** gjenskapes og rettes: #2021, #1998, #1957, #1728, #1726, #1674, #1473, #1370, #1333, #1237, #1146, og sak #1112 (lukket spill ga andre landinger enn åpent).
- **«Ingen garn om bord» dag etter dag:** planen sier det én gang, med knappen til det som ordner det.
- Filer: `core/06g`, `06h`, `06k`. Tester: `driftsplan2test`, `driftsplan3test`, `driftsplan2kyst`, `fleet2test`.
- Ferdig når: alle kombinasjonene i tabellen leverer eller sier hvorfor de ikke kan, og åpent og lukket gir samme landinger.
- Kan bli to økter hvis tabellen viser mye rødt.

### D4-2: Glemt ror (valg V2)

- Planen tar båten tilbake når du er ute av spillet og hun har ligget stille i seks spilltimer (én ekte time). En tur du har lagt selv, seiles ferdig først. Loggen sier når det skjedde, og det kan slås av per båt.
- Er du i spillet, kommer knappen «Gi båten tilbake til planen» fram på skjermen når hun ligger stille, ikke bare på Driftsplan-siden.
- Filer: `core/06h` (`plan2Minute`, `plan2Resume`), `ui/05d-plan2.js`. Test: ny enhetstest, og lukket spill i `driftsplan3test`.

### D4-3: Ordre til skipperen (valg V1)

- Hver rad under «Planen valgte» får «Endre»: **mottak, ståtid, levering, avgang, rytme og sjøgrense**. En rad du ikke rører, velger planen som før. En rad du har endret, er merket «Din ordre» og kan gis tilbake til skipperen.
- **Virker mens planen går.** Ståtid, levering, avgang og sjøgrense gjelder fra neste gang det betyr noe; nytt mottak når leia dit er funnet.
- **Sjøgrensen følger båten:** høyst fem prosent under det Vær-appen viser rødt for båten, som i dag for de små. Standarden for kystbåten på 15 m blir 3,3 m og på 21 m 3,8 m (der gult begynner), mot 2,5 i dag. De andre er som før, eller 0,1 m høyere.
- Siden sier fra når en ordre koster, for eksempel at fisken i garn begynner å bli dårligere etter et døgn.
- Ett nytt felt i planen (`o.valg`), tomt på alle planer som finnes. Det lagres, så PR-en får Jonas' ja.
- Døgndrift krever fortsatt fire om bord; ordren kan velge den bort, ikke omgå kravet.

### D4-4: Rederiet på én side (valg V4)

- **Alle båtene i én liste:** hva hver gjør nå, i går (kilo, kroner, timer på sjøen) og om hun trenger deg. De som trenger deg, står øverst med knappen som ordner det.
- **Kopier oppsettet:** ny båt kan få planen fra en annen, med redskapet hun selv har, så båt nummer to starter med et forslag og ikke et tomt ark.
- **Start alle og pause alle.**
- **Skipperen steller motoren:** når service er forfalt, går hun til nærmeste verft, tar den og fortsetter. Betales fra kassa og står i regnskapet.
- Filer: `ui/phone/11-rederi.js`, `ui/05d-plan2.js`, `core/06h`. Test: `fleet2test`, `fleet3test`, fem båter i dekningstesten, skjermbilder i begge formater.

### D4-5: Steder i rekkefølge (valg V3)

- **Flytt ringen mens planen går:** båten trekker det som står, flytter seg og setter der.
- **Neste sted:** en liste med inntil fire ringer, for alt redskap. Når fangsten faller, drar båten til neste, og siden begynner lista på nytt. Du kan også trykke «Gå til neste nå».
- **Ringen kan gjøres større eller mindre** innenfor det ekkoloddet rekker å søke, og kartet viser hvor båten satte redskapet.
- Siden sier aldri at et sted er nedfisket, bare at skipperen flytter.
- Må måles på telefon: hvor lang tid planen bruker på å lages med fire ringer.

### D4-6: Mens du var borte, per båt

- Skjermen etter fraværet får én linje per båt: levert, tjent, og hva hun tapte tid på («ventet 9 timer på været», «lå til service»).
- **Ett forslag fra skipperen** når det finnes et tydelig et, med knapp: «Garna sto 31 timer. Skal jeg trekke etter 18?»
- Ingen forventet fangst (Jonas 09.10.2026), og ingenting om at et felt er tomt.

### D4-7: De siste redskapene og artene

- Leppefiskteiner i planen, med eget naust når kvoten er tatt (#1657, #2017, #2084).
- «Fisk etter»: velg en art, så søker båten etter den. Krever et ekkolodd som skiller artene (CHIRP eller sonar), så det gir også en grunn til å oppgradere.
- Sjøkreps og hummer prøvd over en sesong.

**Egne planer, ikke her:** flere redskap på samme båt til samme tid (krever ny regel for omrigging, og hører sammen med ønsket om lager), snurrevad (S5 i `snurrevad.md`), hvem som går hvilken vakt (`mannskapsstyring.md`), og planen knyttet til en bestilling.

## 5. Valgene

**V1. Hvordan spilleren styrer mer**
- **A (anbefalt): «Endre» på hver rad under «Planen valgte».** Nye spillere ser det samme som i dag, og den som vil styre, finner valget der svaret alt står.
- B: En bryter mellom «Enkel» og «Avansert» med hver sin side. Tydeligere skille, men to sider å holde like og et valg nye spillere må forstå.
- C: Ingen flere valg, bare bedre automatikk. Enklest, men da får de fleste av de 39 nei på det de har bedt om.

A endrer det du valgte 16.11.2026 (planen velger hjem og mottak uten «Endre»). Hjemmet foreslås fortsatt som planens valg.

**V2. Når du har tatt over båten og glemt det**
- **A (anbefalt): planen tar henne tilbake** når du er ute av spillet og hun har ligget stille i seks spilltimer. Kan slås av per båt.
- B: Bare et varsel. Du bestemmer alltid, men båten står til du ser det.
- C: Som i dag.

**V3. Flere steder**
- **A (anbefalt): en liste båten går gjennom.** Ett søk om gangen, så det virker for alt redskap.
- B: Båten søker i alle ringene hver gang, som juksa gjør med to i dag. Finner best plass, men for line og garn ble søket regnet til 30 km mot 7.

**V4. Motorservice i planen**
- **A (anbefalt): skipperen tar båten til verftet og betaler fra kassa.** Et rederi må kunne gå uten deg.
- B: Bare varsel, som i dag. Du har kontroll på hver krone, men må innom hver båt.

A er et nytt unntak fra «ingen kjøp fra planen» (i dag bare agn, is og diesel). Kjøpet skjer fortsatt på verftet, så `docs/handelssteder.md` holder.

## 6. Hva spilleren får å gjøre

- **Nå:** gi en ordre og se dagen endre seg.
- **I dag:** åpne spillet, se hva båtene tjente, ordne den ene som trenger deg.
- **Denne uka:** prøve ståtid, mottak og steder mot hverandre, og sette båt nummer to i drift.

**Hvordan vi ser om det virker** (samme spørringer som i kapittel 3, en uke før og etter):

| Mål | I dag | Etter |
|---|---|---|
| Hele plandager uten sjø | 20 % | under 10 % |
| Pauser per spiller i uka | 21 | under 10 |
| Rederier som har alle båtene på plan | 10 av 63 | over halvparten |

Målene er mine startverdier.

## 7. Antatt eller usikkert

- Tallene gjelder bare spillere med samtykke og én uke i jula.
- «Tatt over» rommer også dem som spiller selv med planen på. Hvor stor del som er glemt, er ikke målt; 450 av 1 150 er det nærmeste.
- Hvorfor rederiene ikke har alle båtene på plan, er ikke undersøkt. Mannskap, kvote og båter med plass til én er mulige grunner. D4-1 skal finne det.
- Hvor lang tid fem båter bruker på å spille av en natt på en vanlig telefon, er ikke målt. Det måles i D4-1, for rask oppstart går foran.
- Magnus sa 11.12.2026 at han går gjennom koden til driftsplanen, og #782 og #784 er hans saker. Ingen endring under hans navn ligger i planens filer siden. Det må avklares med ham før D4-1.
- #1054 holder `core/06h-plan2-engine.js` til den er flettet.
- Grensen på to ekte døgn borte er ikke foreslått endret. Er målet at en spiller skal kunne være borte en uke, er det et eget spørsmål om lastetid.

## 8. Hva planen ikke gjør

- Ingen nye spørsmål før Start.
- Ingen ny motor, og ingen endring i hvor mye fisk det er eller hva den er verdt.
- Ingen ekte penger, og ikke noe av dette låses bak kjøp.
- Ingen forventet fangst, og ingenting som røper at et sted er nedfisket.

## Status

- 30.12.2026: planen skrevet (Jonas' økt, grenen `claude/beautiful-brahmagupta-o9lo5m`). Venter på valgene og klarsignal.
