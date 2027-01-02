# Backloggens arkiv: det som er strøket

Flyttet hit fra `docs/BACKLOG.md` 12.11.2026, så backloggen bare har det som er åpent. Nye «Strøket»-avsnitt skrives øverst her (dato, steg, gren, commit). Les med `grep`; fila leses aldri hel.

## Strøket 31.12.2026 (Jonas' økt, gren `claude/uvaersnu-179823588514143`)

- **Hvile ute på driftsplanen: nærmeste rorbu, og hvile på kreditt uten penger** (26.12.2026). Ved kai ble det bygd i #1186. Nå går en åpen båt til nærmeste seng også fra sjøen, og uten 150 kr er natta på kreditt (brukskontoen i minus, intet nytt lagret felt). `docs/systemer/driftsplan.md`, «Hvile når hun ligger ute, og natta på kreditt».

## Opprydding 31122026

31. desember 2026. B-numrene viser til [linjene før ryddingen](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/BACKLOG.md). Eldre beskrivelser og logger ligger her for oppslag. [Arbeidsoversikt](ARBEID.md) · [Åpne punkter](BACKLOG.md).

### B20

Tidligere beskrivelse. Det som gjenstår står i backloggen.

- **Regnskapet i lagringene leses på serveren, lag 1 (steg 176, 30.11.2026, Jonas' økt, grenen `ccr-26223d0c-yhvnxv`; `docs/planer/bokrevisjon.md`).** Bygd og testet. **Åpent fordi:** Jonas: PR-en må flettes (`hoy`), Edge Function `save-audit` må ut i produksjon, og bryteren står av til han har sett merkene (`docs/spill-dette/176-bokrevisjon.md`).

### B31

Reglene ble flettet i #221.

  - **Ikke på arbeidsgrenen.** Økta får bare pushe til sin egen gren. **Åpent fordi:** Jonas: grenen må flettes inn i arbeidsgrenen (PR eller hans ord) før noe ruller ut til testutgaven.

### B34

admin_regler finnes i test og produksjon.

  - **Migreringen `20261125120000_regler.sql` er ikke kjørt** (steg 153; én ny funksjon, `admin_regler`). **Åpent fordi:** Jonas: `supabase/` er `hoy`; den kjøres på testprosjektet når grenen er flettet, og kortet i admin sier fra til da.

### B45

De doble radene for 91 og 92 ble rettet i samme økt.

  - **Køen hadde doble rader for 91 og 92** etter en fletting i denne økta (konfliktmerkene ble tatt bort uten å velge side); rettet i samme økt.

### B46

Samlet med B48

- **Ø13 K1, `hgt10` i spillet på Senja (steg 33b, 11.11.2026, Jonas' økt, grenen `claude/zen-curie-qoa35d`; **lagt bort**, Jonas 11.11.2026 «V37: A»; grenen flettes ikke; `docs/planer/kartrelease-o13.md` kap. 5 «K1», `kart-og-terreng.md` 4.6f, `3d-verden.md` 4.11a2):** laget `fin` er bygd og virker, men bildene fra Husøy, Finnsnes, Bøvær og Vangshamn viser ingen forskjell fra båten (`docs/okter/2026-11-11-33b/`).
  - **Ikke prøvd:** lavt sollys og snø (små former synes best der), et nettbrett eller en telefon (alt er målt på PC med programvare-GPU), Ultra, og et bygg med hele kysten (`game.py` skal ta Senjas `fin` som den er, lest i koden, ikke kjørt).

### B95

Tidligere beskrivelse. Det som gjenstår står i backloggen.

- **HS4, serveren er fasiten for haill og alt som er kjøpt (steg 98, 11.11.2026, arbeidsrutinen, grenen `plan/2026-11-11-98`, PR #61; «Serveren er fasiten» i `docs/systemer/haill-pub-og-bonus.md` 5.10, statusen i `docs/planer/haill-saldo.md`):** bygd, ikke kjørt og ikke rullet ut. Ekte penger: PR-en står til Jonas har sett den. Det som står igjen eller er antatt:

### B96

#61 er flettet. Steg 98 dokumenterer kjøringen på test. Se også valg 36.

  - **Venter på Jonas:** se PR #61, avgjør taket under, og kjør `supabase/migrations/20261111140000_haill_srv.sql` for hånd på testprosjektet (SQL Editor, «Run without RLS»). Først da flettes grenen til arbeidsgrenen. I produksjon kjøres migreringen rett før slippet som tar med koden.

### B97

Valg 36 er besvart og den nye grensen er dokumentert.

  - **Taket i importen er antatt** (2 haill og 1 luksushaill fra lagringens egne tall, pluss det serveren selv leverte inn i lagringen før den holdt dem). Lagringene er ikke slått opp: rutinen har ikke Supabase-verktøyene og leser ikke spillerdata. En spiller med mer fra puben mister resten ved første start etter HS4. En økt med Jonas kan telle haillen i lagringene først (bare antall per spiller, ingen navn) og sette tallet i `haill_import`.

### B100

Logg fra økten 11. november. Dagens filreservasjoner må leses på nytt.

  - **`unmerged.py` hang** i rutinens økt 11.11.2026 (ingen utskrift på 30 minutter), så grener med urullet kode i de samme filene er ikke sjekket med den, bare mot «Øktene som kjører» i køen (OB4 rører ingen av filene).

### B102

Testresultater fra 11. november.

  - **Testene som er kjørt** (11.11.2026): enhetstestene 3038 OK, `sqltest` 199 OK, `kjoptest` 27 OK, `fasittest` 18 OK, `boottest`, `hailltest` (lest: som før), `boostklokke`, `skiptest`, `skipdrift`, `guesttest`, `maletest`, `haillplass`, `merketest`, `yardupgtest`, `fixtest`, `pubtest` (3D), `trip2`, `simday` (lest), `hooktest` grønne. Røde, og røde på arbeidsgrenen også (10.6): `vesseltest`, `worktest`. **Ikke kjørt** av lista fra `tools/plan/tester.py` (de dekker `core/03-simulation.js` og `core/05-vessels.js`, men endringen der er nye rene funksjoner, ID-en på haillen om bord og ett kall bak `typeof` som ikke finnes uten sky): `tutfull`, `skattetest`, `lotttest`, `boktest`, `keeptest`, `heattest`, `decktest`, `calib`, `fuelcal`, `unittest`, `tidetest`, `climtest`, `bktest`, `krabbefabrikktest`, `colregtest`, `autonavtest`, `turtest`, `vectest`, `npctest`, `towtest`, `tattest`, `peergear`, `mobtest`, `turlinjetest`, `fartstidtest`, `regnrtest`. Ingen stikkprøver langs kysten: ingenting i endringen leser stedet.

### B104

Samlet med B113

- **OB4, lossingen, isen og båtens egen kran med mannskapet (steg 82, 11.11.2026, Jonas' økt, grenen `ccr-309f2cf5-w71mxh`; 5.19e i `docs/systemer/folk-om-bord.md`, «Liggeplassen» i `docs/systemer/havner-og-mottak.md`, 4.14 i `docs/planer/om-bord.md`):** F10, F11, F22 og F23 rettet for båtene med mannskap på dekk. **Rullet ut til testutgaven 11.11.2026 (versjon 6a98d456e2b8); produksjonen får det ved et slipp.** Det som står igjen og er antatt:

### B216

Samlet med B217

- **HS2, kjøpt haill talt fra `grants` (steg 96, 10.11.2026, Jonas' økt, grenen `ccr-0d64d46d-7ojp1d`; `docs/planer/haill-saldo.md` HS2, `docs/systemer/haill-pub-og-bonus.md` 5.10):** bygd og testet, **ikke kjørt og ikke rullet ut**: ekte penger, så PR-en står til Jonas har sett den. Det som står igjen eller er antatt:

### B217

Tidligere beskrivelse. Det som gjenstår står i backloggen.

- **HS2, kjøpt haill talt fra `grants` (steg 96, 10.11.2026, Jonas' økt, grenen `ccr-0d64d46d-7ojp1d`; `docs/planer/haill-saldo.md` HS2, `docs/systemer/haill-pub-og-bonus.md` 5.10):** bygd, testet og **rullet ut til testutgaven 10.11.2026** (7ce0002d, versjon b18a3a234b83; Jonas: «Rull ut på testgrenen når du mener du er ferdig med arbeidet»). Migreringen er ikke kjørt noe sted, og spillerne på detstorebla.no har ikke koden før et slipp. Det som står igjen eller er antatt:

### B218

haill_use finnes i test og produksjon.

  - **Etter L1a (10.11.2026 kveld) er rekkefølgen:** Jonas kjører `20261110180000_haill_use.sql` for hånd i SQL Editor på testprosjektet (`xlrjbqdhdymcdjkqkulx`; øktenes Supabase-verktøy går mot produksjonen) før PR-en flettes til arbeidsgrenen og HS2 prøves på `test.detstorebla.no`. I produksjon kjøres migreringen først rett før slippet som tar med koden, aldri før: spillerne har til da koden fra forrige slipp, som ikke kjenner `held`, og et nytt spill eller en eldre lagring uten ID-en ville fått en levert, ubrukt haill på nytt ved hver start (lest av L1a-økta mot koden, og sett i `kjoptest` uten rettingen).

### B224

Overgangen til HS4 er gjennomført. Kontrollpunktene står under HS4.

  - **Puben og kapitlene** ligger fortsatt bare i lagringen (`S.haillInv`) og kan redigeres; det er HS4 (steg 98).

### B244

Første slipp er dokumentert i L1b og det har vært flere slipp siden.

  - **Spillerne får ingen oppdateringer mellom L1a og første slipp.** L1b (11.11.2026) har veien (slipp-PR-en, hastefeil), men det første slippet venter på Jonas, og hvem som flytter `main`, er valg 33.

### B327

Samlet med B344

- **Revisjonen om bord (OB0, 09.11.2026, Jonas' økt, grenen `ccr-59f8e7e6-m00yni`; `docs/planer/om-bord.md`):** de ti kystbåtene båt for båt og operasjon for operasjon med `tests/ombord.py` (nytt opptaksverktøy, ikke i `run.py`). Funnene som gjelder alle (F1–F18 i kap. 3): tauene går av og på uten folk, mannskapet går inn under kastingen, skipperen forlater roret før hun ligger, ingen akter under setting, stampene og garnet i feil antall, ingen setterenne, mannskapet uten arbeid under lossingen, spyling bare som pause, mat og kulde usynlig, sprutpartiklene som store hvite flekker (`drawPts` størrelse 90, sett i SwiftShader, sjekkes på nettbrettet), teinene satt ned gjennom skrog, hus, kar og folk på alle båtene (`potDeck`), to på samme punkt ved bordet og karet (`deckAt`), redskapet satt gjennom styrhuset (`drawSetting`), og **ingen ved haleren eller blødekaret på breisjarken og kyst15** og kyst21 (grensen på 1,2 m i `deckcrew.js:190`; haleren står 1,25–1,30 m over dekket). Karakterene etter klippene: kyst15 71 (var 76, under grensen), breisjark 68, sjarkny 66, plastsjark 63, havsjark 61, hurtigsjark 59; forslag snekke 67, trebåt 63, skiff 57; kyst21 grovt anslag 48. Ingen er over 75. Funnet i opptakene, utenfor OB: en snakkeboble fra mannskapet presses sammen til en smal stripe med loddrett tekst i høyre kant ved 640×360 liggende (`docs/okter/2026-11-09-ob0/plastsjark/felles_loss.jpg`, `breisjark/felles_loss.jpg`); ikke sett i andre formater, ikke undersøkt i koden. Båten i sjøen (kap. 5): lasten trimmer henne ikke, ingen slagside, mannskapet veier ingenting. Karakterene og funnene per båt i kap. 4; fasene OB1–OB15 i køen (steg 70 og 80–93); valg 17–23 venter på Jonas. Ingenting i `src/` er endret. **Jonas 09.11.2026: trebåten skal ikke kunne holde på med krabbeteiner** («Det har den åpenbart ikke plass til. Det må i så fall oppdateres i databladet til båten og gjøres slik at spillere ikke kan kjøpe det til den båten heller»): bygges først i OB1 (steg 70), med lagringene som alt har teiner på trebåten; skiffen likt (valg 23 A). **Valgene 17–23 besvart samme dag** (skalaen skrog 20, detaljer 20, lanterner 5, styrhus 10, arbeidsflyt 25, dekk 20; `disp` tom båt; garn for hånd på trebåten og skiffen; offentlige bilder oppgitt til Jonas; kyst15 åpning i hekken og garnbinge; plastsjarken frie tøyler); OB1, OB2 og OB15 er klare.

### B365

Planleggingen av H3 er gjennomført. Restpunktene står per delsteg.

- **Havsteget H3 (snøkrabbe) er planlagt 06.11.2026** (Jonas: «Neste økt i havsteget: H3, snøkrabbe … spør Jonas før noe rulles ut»; planen i `docs/planer/havsteget-h3-snokrabbe.md` på grenen `ccr-016e1586-atu94e`): seks økter H3a–H3e med utrulling etter hver, regelverket lest mot kildene, sedlene for 2024–2026 regnet ut og driftstallene søkt opp. **Valgene tatt samme dag** (Jonas: «V1: A», «V2: C», «V3: B», «V4: Gjør det som blir mest riktig, og passer spillet i et fremtidsperspektiv.», «V5: A», «V6: B»): kombinasjonsfartøy, alle mottak der kaia passer, isklasse, reglene per år med kvoten etter 2027 fra bestanden, seks økter, tillatelsen priset etter driften. Planen er flettet inn i arbeidsgrenen i 784debb5 (Jonas: «Ja, flett inn»). **Neste: H3a** i en ny økt. Ingenting i `src/` er endret. Det som ble funnet før byggingen, står i lista «Havsteget H3, funnet i planen» under.

### B744

Tidligere beskrivelse. Det som gjenstår står i backloggen.

- **Låsen ved oppstart hos Adrian (06.11.2026), funnet og rettet samme kveld** (iPhone-appen, sjark i Bodø, Autonav til Husøy ×2, en havn ved Andenes og Engenes; fire låser): `draftHazards` (`core/01-world.js`) fant en etappe som «ikke var klar» (`legReady` sjekket alle pakkene i etappens boks), ventet på `lnetLoad` (som siden 05.11.2026 bare laster 5 km-biter ±0,5 km langs linja) og kalte `routeChanged` → `draftHazards` igjen → samme etappe, ny venting som løste seg med en gang → en evig kjede av mikrooppgaver uten en eneste tidtaker: ingen feil, ingen livstegn, og utkastet lå alt i lagringen (`routeChanged(); save();` i `leiaTo`), så hver start låste seg på nytt. Gjenskapt med Adrians skylagring (agent 06.11.2026, stakken `routeChanged < Promise.all.then` i `draftHazards`, `scratchpad/FINDINGS.md` den kvelden). Rettet: `legReady` ser på de samme bitene som `lnetLoad` henter, og `.then` kaller `routeChanged` bare når etappene er klare (ellers `fail|`). Test `draftlooptest` (Senja-flisene, rød før). Rettet 07.11.2026: `renderDyn` og `estimate` husker `legClear` per etappe (`legClearMemo`, test `legmemotest`), og oppstarten laster korridoren langs planen og utkastet (`bootMapLoad`, test `kartkorridortest`). Plotterens `chartPump` laster kartpakker med `mapLoad`, ikke `coastEnsure`, så de ligger uten kystindeks til noe spør.  Vinkelløkkene `while (dh > Math.PI)` i `view3d/08-plants.js` (109, 150), `view3d/20-trawl-seine.js` (160) og `deckcrew.js` (398, 408) går fortsatt for alltid med en uendelig kurs (ikke rettet).

### B765

Tidligere beskrivelse. Det som gjenstår står i backloggen.

- **De navngitte fangstfeltene finnes bare på Senja** (spilltest 1: «fangstfeltene har liten vekt»). **F2 bygd og rullet ut 08.11.2026 i c199ab8a** (gren `claude/o14-f2-fiske-flate-nv6aqz`): fiskeplassene langs hele kysten løfter de gode flekkene i sin egen form og sesong (`core/03j-felt.js`), summen per lokasjon står, flåten følger fisken (grunnlinja er den samme på og ved feltet: Henningsvær i mars 0,75 / 0,75, før 0,68 / 0,82), og Senjas sirkler er ute av fisket. Målt: feltet gir 1,56 ganger så mye som 4–6 km unna og er best 75 % av dagene (planen F2). F3 (tekstene) og F5 er igjen. Resten av kysten har varmekartet og ekkoloddet. **Planlagt i `docs/planer/fangstfelt.md` (Ø14, 07.11.2026)**, fasene F1–F5 er steg 31a–31e i køen. **F1 bygd 08.11.2026** (art, redskap, måneder og form per fiskeplass, gyte- og oppvekstområdene som navn, navnene vasket, Senjas fiskeplasser som resten); F2 (fisken), F4 (kartet) og F5 (Kartverket) er klare. **Jonas svarte 07.11.2026** («… vi må være forsiktig med å definere en fast boks eller sirkel der det står mer fisk bare fordi det er et fiskefelt. Ja det skal være mye fisk på feltene men vi må løse dette på en intuitiv måte», V2 A, V3 «det mest realistiske», V4 C «navnet på feltet kan stå men aldri tettheten på fisken»): F2 lar feltet trekke de gode flekkene i sin egen form og sesong, uten fast boks eller sirkel; F1 (31a) er klar. Jonas 08.11.2026: «Senja sine felt skal fungere akkurat likt som alle de andre fiskefeltene i landet og ikke være en fast sirkel.» Fiskeridirektoratet har ekte felt på alle seks stedene (planen 2.8), så `GROUNDS` blir bare faste punkter for kalibreringen og testene. Målt i planen (2.3): utenfor Senja har feltet ingen vekt i fangsten, og grunnlinja for torsk er *lavere* på feltet enn like ved, fordi flåtens trykk ×3 (`trkCellW`) ligger der uten at fisken står tettere: Henningsvær i mars 0,68 mot 0,85, Røst 0,77 mot 0,90, Båtsfjord i juli 0,89 mot 0,96; Bergen og Bodø merker det ikke.

### B542

Oppdatert 01.01.2027. Rettet i [D4-1b](planer/start/D4-1b.md). Borgundfjorden er prøvd i driftsplan2kyst G, også fra lagring med garn ute.

  - **Garna står i et stengt felt når planen stopper** (funnet 07.11.2026, ikke rettet): i `driftsplan2kyst` G stopper planen 1.3. når Borgundfjorden stenger for alt fiske (lenger enn planen venter), og begge garnlenkene, også den i fjorden, blir stående i sjøen til spilleren henter dem. Planen burde trekke det som står i en plass som stenges, før stengingen (`plan2RulesWhy` med datoen, som ståtida i `planDay`), eller sende «Hent redskapet» av seg selv. `06g-plan2.js` `planDay` og `06h-plan2-engine.js`; sjekken finnes alt (G skriver `INFO` med lenkene som står).

### B749

Oppdatert 01.01.2027. Steg 267 er bygd. Se [målingen i D4-1b](planer/start/D4-1b.md) og [valgene i fangst-lik](planer/fangst-lik.md). S9 er grønn i den dokumenterte sluttprøven.

- **Fangsten kan avhenge av når simflisene kommer inn (funnet i Ø2 05.11.2026, `driftsplan2test` S9; undersøkt i FM1, steg 266, 16.12.2026):** målt med `tests/fangstlik.py`: innlastingen av kartdataene (rask, kald, langsom bak sperren, også mens spillet tas igjen) og strupet prosessor endret ikke fangsten (1 535 kg hver gang). Det som ga ulik fangst ved samme forutsetninger: åpent spill setter lina i en annen retning enn lukket (`core/10-gear.js:598`), en manglende vei koster ti spillminutter (`core/06h-plan2-engine.js:366`), taket på 20 s for veisøk når tiden tas igjen (`core/06d-plan-felles.js:54`), og første kjøring i en side fisker annerledes (kilden funnet 31.12.2026: `wxPlace` i `core/03-simulation.js`, rettet med #1205). Tallene og valgene V1–V5 står i `docs/planer/fangst-lik.md`. **Åpent fordi:** annen økt: fase 2 er steg 267 (FM2), klar med Jonas' valg (A i V1–V5, 16.12.2026); lukkes når 267 er ferdig.

### B863

Bevisst valg i spillet

- **Turen går videre når du sover:** med mannskap om bord tar styrmannen eller den mest sjøvante roret. Det følger regelen om én felles klokke.

### B864

Bevisst valg i spillet

- **Kranen er ikke med i kamerahindringene** (`camSolid`/`camFree` i `view3d.js`; kaier, bruer, fyr, siloer, bygninger og båtene i nærheten er med). Søyla er rundt 1 m tykk og står 2 m fra landingsplassen, så som hindring ville den dratt følgekameraet helt inn hver gang den kom mellom båten og kameraet under levering. Bommen svinger (vurdert 24.10.2026).

### B865

Bevisst valg i spillet

- **Tempo 1:6** (`GAME_RATE`): farten ser høy ut i 3D, men de korte bølgene følger båten med 5/6 av farten, så vannet passerer skroget i ekte fart (Jonas 19.10.2026).

### B866

Bevisst valg i spillet

- **Lån:** et nytt lån legges til restgjelda og betales over nye 10 eller 15 år (120 måneder ved båtkjøp, 180 ved strukturkjøp og kjøp med hjemmel). Lånet innfris ved salg og innbytte.

### B867

Bevisst valg i spillet

- **Båtmodellene viser bare utsiden** (Jonas 06.10.2026): ingen innredning, og fra rattet på Malo ses konsollen og en enkel stol.

### B868

Bevisst valg i spillet

- **Fingrene på flytebryggene er ikke i bruk:** båtene ligger langs bryggene, slik havnas egne båter gjør (4.16c).

### B869

Bevisst valg i spillet

- **Riggen:** trekking sjekker ikke riggen, men utsetting gjør det, og omrigging er sperret så lenge redskap står i sjøen. Blandet redskap kan bare komme fra lagringer fra før 07.10.2026, og det er ufarlig.

### B921

Allerede strøket i kilden

- ~~**Vesten mot armene i spillet (Ø11.4, målt i Ø11.5 06.11.2026):** 47, 88 og 227 kryss igjen etter at skulderen ble flyttet ut, og en tynnere krage på parkaen som neste grep.~~ **Falt bort 25.12.2026 (#1021):** tallene var den gamle figurens, og den, `vestarm.py`, `arbeider.py` og `VEST_SH` er slettet. På figuren nå er vesten bygd på nytt og hendene holdes klar av kroppen med vesten på; vesten mot armene er ikke målt i arbeidsstillingene der (5.33 i `folk-om-bord.md`).

### B922

Tidligere beskrivelse. Det som gjenstår står i backloggen.

- **Datamengden ved oppstart (Ø11.4, 06.11.2026; rettet 25.12.2026):** `deck-mob.b64` er på 1,21 MB (0,88 MB binært) og hentes etter oppstarten for alle (`bootDataLate`), også for dem som ikke har en båt fra 45 m. Se «Førstegangsstarten» øverst; kan hentes først når typen trengs, slik modellene leses (`glbData`). Vestene, som sto her før, legger ikke lenger til noe: `worker.b64` (1,96 MB) er slettet (#1021), og de ligger i `folk2.b64`.

### B934

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 19.11.2026 (uten 3D, arbeidsgrenen edf871b, bygget 42dde895eb65, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-19/full.txt`, balansen i `balanse.md`):** **Åpent fordi:** annen økt: regresjonsrutinen retter ingenting (`tools/regresjon/RUTINE.md`). Det røde lukkes av øktene og arbeidsrutinen som eier testene og filene, og punktet lukkes når en senere regresjon har dem grønne. Enhetstestene: 5 140 OK. 198 tester kjørt: 184 OK, 14 FEIL (13 etter at `tut` ble grønn alene), 6 å lese. Containeren ble startet på nytt midt i del 2; resten av del 2 ble kjørt som del 3 (samme bygg).
  - **Rød andre natt på rad (18. og 19.11.2026), samme sjekk, ustabile i historikken:** `rttest` (båten glir ikke over på reléet, hopper), `markettest` (3D-delen av kjøpsøyeblikket: navnet males ikke på skroget), `errtest` (en feil skyen ikke tok, blir på enheten og sendes aldri). Kandidatene står i punktet for 18.11.2026. Loggene: `docs/regresjon/2026-11-19/<test>.txt`.
  - **Grønne siden 18.11.2026:** `cloudtest` (navnekortet; ustabil i historikken, 17 røde av 36) og `rorbutest` (rorbuene innen 1,4 km av et mottak).
  - **Kronisk, sju netter på rad (11., 13., 14., 15., 17., 18. og 19.11.2026), samme sjekk:** `havtur` (søvnen på autolinerturen fra Båtsfjord), `dyntest` (ringnot38) og `walktest` (autolineren). **Kronisk, gikk ut på tid fem netter på rad (14., 15., 17., 18. og 19.11.2026): `allesteder`** (5 400 s; kom til sted 775 av 1 041).
  - **Fortsatt rødt, tre netter på rad (17., 18. og 19.11.2026), samme sjekk:** `hulltest` 7a/7f (ferja tar ingen skade), `crewwalk` («me» går for fort på dekk), `ptowtest` (slepet betaler 5 800 kr, ikke 25 000), `yardupgtest` (Trim-appen viser ingen toppfart), `placetest` (rorbusjekken og avstandene mellom stedene) og `crewclip` FB3 (en fot i en ting på pelagisk). Kandidatene står i punktene for 17.11.2026 og 18.11.2026.
  - **Balansen:** uendret fra i går bortsett fra kveiten i `fiskeplay` (41 mot 18 kg; tilfeldig spredning, 41 også 15.11.2026). `simday`, `calib`, `kvtest` og `progweek` er like (302/304/303 kg per tur; blad B etter 12 turer i alle tre). Finnmark gir fortsatt 0 kg fordi båten går i ly (0e2baaf, antatt, ikke undersøkt).
  - **Ikke kjørt:** 3D-testene og de som måler tid, tas natt til mandag. Testene skrev om bildene i `docs/okter/2026-11-13-124/` mens de gikk. De er satt tilbake og ikke med i commiten.

### B941

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 18.11.2026 (uten 3D, arbeidsgrenen dd98e0c, bygget 90eacee38120, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-18/full.txt`, balansen i `balanse.md`):** **Åpent fordi:** annen økt: regresjonsrutinen retter ingenting (`tools/regresjon/RUTINE.md`). Det røde lukkes av øktene og arbeidsrutinen som eier testene og filene, og punktet lukkes når en senere regresjon har dem grønne. Enhetstestene: 5 083 OK. 202 tester kjørt: 181 OK, 15 FEIL, 6 å lese (del 1: 90 OK, 11 FEIL; del 2: 91 OK, 4 FEIL, 6 å lese). Containeren startet på nytt midt i del 2. De 77 testene som var ferdige, står, og de 14 som ikke rakk å gå, ble kjørt etterpå (13 grønne og `allesteder`). **Fem nye røde, og én gammel rød test med en ny sjekk som feiler.** Alle seks var røde også alene etterpå (frø 1). Commitene er talt fra forrige natts rapport (f698d75).
  - **Nytt rødt: `rttest`** «she glides onto the relay from the 15 s track over 2 s, slowing for a moment, with no jump»: båten hopper i stedet for å gli over (`[0.0, 1.01]`). Kandidater (COVER): steg 137, driften (8ed8566 «cloudRpc som tåler nedetid» og 441cf5d). 3 røde av 16 kjøringer. Loggen: `docs/regresjon/2026-11-18/rttest.txt`.
  - **Nytt rødt: `markettest`**, 3D-delen av kjøpsøyeblikket: navnet males ikke på skroget, og flagget kommer ikke opp, i begge formater (`name: null`, `letters: 0`; liggende har heller ingen tegning, `b: null`). Kortet og «Hopp over» er grønne. Kandidater: bd184cb (Rederi-appen: «Døp båten» fremme for en navnløs båt, bytt navn på rederiet), og etter COVER f9979c2 (lanternenes glød) og 3339cb0 (grafikkminnet i krasjrapporten). 4 røde av 19 kjøringer. Loggen: `docs/regresjon/2026-11-18/markettest.txt`.
  - **Nytt rødt: `cloudtest`** stopper på tid etter 20 OK: kortet som spør om spillernavnet (`nmUser`), kommer ikke fram på 15 s. Kandidater: af6441d (vervelenka i Konto), bd184cb (bytt navn på rederiet) og steg 137 (8ed8566, 441cf5d). 17 røde av 34 kjøringer (ustabil i historikken), men grønn forrige natt. Loggen: `docs/regresjon/2026-11-18/cloudtest.txt`.
  - **Nytt rødt: `errtest`** «an error the cloud did not take waits on the device and goes when it answers again»: feilen blir liggende på enheten og sendes aldri (`sent: []`). Alene var også «a page that stopped on the screen is sent once as a crash …» rød. Kandidater: 8ed8566 og 441cf5d (steg 137, «cloudRpc som tåler nedetid») og 3339cb0 (krasjrapporten får `gl_mb`). 4 røde av 28 kjøringer. Loggen: `docs/regresjon/2026-11-18/errtest.txt`. **Rettet i steg 139 (6fadb77, 18.11.2026):** det var pausen etter en feil i `cloudRpc` (steg 137, `RPCB`) som avviste `errFlush` rett etter 503; testen tar pausen som gått, og `errFlush` prøver nå igjen hvert 2,5 min. Grønn alene; krasjsjekken var grønn i samme kjøring.
  - **Nytt rødt: `rorbutest`** «no rorbu stands within 1.4 km of a plant, shop or yard»: den nærmeste står 1,31 km unna (148 rorbuer). Kandidat: **4fa9d0d** (17.11.2026, «Fiskemottaket i Austafjord … kommer med»). Den tok fire nye mottak inn i `src/data/mottak.json`: R63 (Tysvær), T1068 (Nordreisa), T222 (Tromsø) og TL37 (Nærøysund). `mottak.json` står ikke i COVER for testen. 3 røde av 32 kjøringer. Loggen: `docs/regresjon/2026-11-18/rorbutest.txt`.
  - **Ny sjekk rød i `placetest`:** «no two places … nearer than 1.5 km … the plants among themselves aside»: seks par står for nær, blant dem `mottak:mT222` 0,46 km fra en utstyrsbutikk (de andre: mF260, mAA61, mAG20, mVA90 og mF343 ved en butikk eller et verft, 0,61–0,83 km). Rorbusjekken (1,5–4 km fra mottaket) har nå 2 utenfor (1). Kandidat: 4fa9d0d (de fire nye mottakene, over). Loggen: `docs/regresjon/2026-11-18/placetest.txt`.
  - **Fortsatt rødt, to netter på rad (17. og 18.11.2026), samme sjekk:** `hulltest` 7a/7f (ferja tar ingen skade), `crewwalk` («me» går for fort på dekk, 3,07), `ptowtest` (slepet betaler 5 800 kr, ikke 25 000), `yardupgtest` (Trim-appen viser ingen toppfart, `[]`), `placetest` (rorbusjekken), `walktest` («MISSING is» på åtte båter) og `crewclip` FB3 (en fot i en ting på pelagisk). Loggene ligger i `docs/regresjon/2026-11-18/<test>.txt`, og kandidatene står i punktet for 17.11.2026 under.
  - **Kronisk, seks netter på rad (11., 13., 14., 15., 17. og 18.11.2026), samme sjekk:** `havtur` (søvnen på autolinerturen fra Båtsfjord), `dyntest` (ringnot38: den taktiske diameteren og stoppet fra marsjfart) og `walktest` (autolineren, 152 ruter, rail 0).
  - **Kronisk, gikk ut på tid fire netter på rad (14., 15., 17. og 18.11.2026): `allesteder`.** Den kom til sted 775 av 1 041 på 5 400 s. Loggen: `docs/regresjon/2026-11-18/allesteder.txt`.
  - **Grønne siden 17.11.2026:** `hopptest` 3c (trimmen som går ut underveis), etter 47617d7 (#101).
  - **Balansen:** spilleren får igjen like mye fisk som 15.11.2026, mens fiskemodellen er den samme (`simday`, `calib` og `kvtest` er like til kiloet).
    - `progweek`, kiloene per tur: 302 mot 142, 304 mot 161 og 302 mot 201. Kronene per tur: 14 532 mot 6 546, 12 896 mot 7 522 og 9 211 mot 7 489. Kassen etter 56 dager hver dag: 230 107 mot 184 972 kr.
    - **Blad B etter 12 turer i alle tre løpene** (dag 38, 32 og 18). Det er én tur før 13–16, innenfor grensen.
    - `fiskeplay`: maskin mars 506 mot 371 kg, mark 328 mot 163, kveite 18 mot 23, Lofoten 62 mot 46, Vestlandet 30 mot 30. **Finnmark 0 mot 25 kg**: juksingen stopper med en gang, og båten går i ly («Sjøen er 3,0 m, nær det båten tåler»). Juksescenarioet solgte for 10 436 mot 7 627 kr. Ingen sidefeil, og teinene ga 0 kg som før.
    - Det som ligner mest på oppgangen, er **8c87779** (alene på feltet kjører du opp igjen selv). Finnmark ligner på **0e2baaf** (kystbåtene går i ly når sjøen nærmer seg 95 % av det de tåler). Begge er antatt, ikke undersøkt. Antakelsen fra forrige natt (e770ec4) står ikke lenger.
  - **Ikke kjørt:** 3D-testene og de som måler tid, tas natt til mandag. Testene skrev om bildene i `docs/okter/2026-11-13-124/` mens de gikk. De er satt tilbake og ikke med i commiten.

### B958

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 17.11.2026 (uten 3D, arbeidsgrenen 4be02cf, bygget d41a34c424a6, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-17/full.txt`, balansen i `balanse.md`):** **Åpent fordi:** annen økt: regresjonsrutinen retter ingenting (`tools/regresjon/RUTINE.md`). Det røde lukkes av øktene og arbeidsrutinen som eier testene og filene, og punktet lukkes når en senere regresjon har dem grønne. Enhetstestene: 5 024 OK. 196 tester kjørt: 179 OK, 11 FEIL, 6 å lese (del 1: 89 OK, 9 FEIL; del 2: 90 OK, 2 FEIL, 6 å lese). Natt til 16.11.2026 (den ukentlige) la ingen rapport i arbeidsgrenen, så det er sammenlignet med 15.11.2026. **Sju nye røde, og to gamle røde tester med en ny sjekk som feiler.** Alle var røde også alene etterpå (frø 1). Commitene er talt fra commit-tida etter forrige natt (1958099/d323ce3 tok inn en commit uten forelder, c115afa, og det gjør `55ca193..` ubrukelig; fletteresultatet er sjekket og skiller seg bare med Instagram-endringen).
  - **Nytt rødt: `hulltest`** 7a og 7f («by hand into the ferry»): du kjører på «MF Senjasund» i 15,8 knop, og ferja tar ingen skade (`fb: 0`), selv om slaget hennes er 1,7 knop. Sjekken krever skade på henne når slaget er en knop eller mer. Derfor betaler du heller ingenting for skaden hennes (7f). 4 røde av 31 kjøringer (2 i natt; 2 enkeltvise tidligere, så den er merket ustabil i historikken), og grønn 16.11.2026 på `ccr-as1-alle` (1e9bd16a). Ingen commit siden forrige natt rører `05b-ferje.js`, `05e-sjovei.js`, `16c-hull.js` eller testen, så årsaken ligger i noe de leser. Ikke undersøkt. Loggen: `docs/regresjon/2026-11-17/hulltest.txt`.
  - **Nytt rødt: `crewwalk`** «twenty seconds later everyone has arrived at their place»: «me» (spilleren) går for fort på dekk (`"too fast", 3.07`). Kandidater: **e770ec4 (RANK1-a: «farten på dekk» med ferdighetene)** og 125d/125e/125f i `deckcrew.js` (6688088, bbb3b72, d7dca69, 1acdc4f, 407e601, 0804601, 9bf2c58, dc8bf44, f3aa842, 9f2cbcf), og 005c057 (folk2 standard). 2 røde av 24 kjøringer, de 22 før er grønne. Loggen: `docs/regresjon/2026-11-17/crewwalk.txt`.
  - **Nytt rødt: `ptowtest`** «moored: the game pays 25 000 kr and the badge counts»: spillet betalte 5 800 kr for slepet inn i stedet for 25 000. Merket telles. Ingen commit siden forrige natt rører `ui/10o-ptow.js` eller testen. Kandidater: prisstigen (e142d32, 333ccf8, 2682819). Ikke undersøkt. 2 røde av 7 kjøringer, de 5 før er grønne. Loggen: `docs/regresjon/2026-11-17/ptowtest.txt`.
  - **Nytt rødt: `yardupgtest`** «the Trim app promises the top speed each trim gives, on the speed sjark»: lista over toppfarten trimmen gir, er tom (`[]`). Kandidater: **e142d32 og 333ccf8 («trim for hele flåten», flåtetrimmen)** og 2682819 (prisene). 3 røde av 21 kjøringer (én rød 13.11.2026, grønn etterpå). Loggen: `docs/regresjon/2026-11-17/yardupgtest.txt`.
  - **Nytt rødt: `hopptest`** 3c («trimmen går ut underveis»): hoppet regnet 87 minutter, seilingen tok 117, og dieselen er urørt (`trimMin: 40`). Kandidater: flåtetrimmen (e142d32, 333ccf8). Ingen commit siden forrige natt rører `tests/hopptest.py`. 5 røde av 26 kjøringer, de 18 før i natt er grønne. Loggen: `docs/regresjon/2026-11-17/hopptest.txt`.
  - **Nytt rødt: `placetest`** «the rorbuer by the harbours stand 1.5-4 km from the plant»: én rorbu ved en havn står utenfor 1,5–4 km fra mottaket. Kandidater: steg 126 flyttet og tok bort rorbuer etter forrige natt (f1e3c5e, e8b925c, 03f4fab, d218d3a, e8e7fd1, 208d42f, 112a457, d02ab6d). 2 røde av 26 kjøringer, de 24 før er grønne. Loggen: `docs/regresjon/2026-11-17/placetest.txt`.
  - **Ny sjekk rød i `walktest`:** «MISSING is»: plassen ved isen mangler i gangkartet på snekka, plastsjarken, sjarken, hurtigsjarken, sjarkny, breisjarken, kyst15 og kyst21. Kandidater: 125d (6688088, bbb3b72, 1acdc4f: «de åtte dekkene lagt om i modellene»), f3aa842 og 510b8ba/005c057 (folk2 standard). Autolineren er rød som før (under). Loggen: `docs/regresjon/2026-11-17/walktest.txt`.
  - **Ny sjekk rød i `crewclip`:** FB3 «no foot walking put down in a wall, a tub or the kit»: én fot satt ned i en ting på pelagisk (`me:i ting:-6.63,26.90:uten dekk:walk`). Snøkrabbefartøyet (FB-sjekken «nor a body on the way», rød 11.–15.11.2026) er grønt nå. Kandidater: 125d/125e/125f i `deckcrew.js` (lista under `crewwalk`) og 5beadfc og 825c729 (125e, skipperen på trebåten). Rød i 42 av 42 kjøringer, men med en annen sjekk før. Loggen: `docs/regresjon/2026-11-17/crewclip.txt`.
  - **Kronisk, fem netter på rad (11., 13., 14., 15. og 17.11.2026), samme sjekk:**
    - `havtur`: søvnen på autolinerturen fra Båtsfjord. «Båten ligger og driver» står i loggen ved siden av «Vakta på broa tar over». 25 av 25 røde.
    - `dyntest`: ringnot38, den taktiske diameteren og stoppet fra marsjfart. 25 av 25 røde.
    - `walktest`: autolineren, 152 ruter, 6,1 av 474,4 m², rail 0. 30 av 30 røde.
    - Loggene ligger i `docs/regresjon/2026-11-17/<test>.txt`.
  - **Kronisk, gikk ut på tid tre netter på rad (14., 15. og 17.11.2026): `allesteder`.** Med `LONG['allesteder'] = 5400`, som nå står i `tests/run.py`, kom den til sted 825 av 1 035 på 5 400 s (15.11.2026: 275 av 1 045 på 900 s). Den rekker ikke de 1 035 stedene i tidsgrensen. Loggen: `docs/regresjon/2026-11-17/allesteder.txt`.
  - **Grønne siden 15.11.2026:** `boktest` (banken i skuffen), `pushtest` («Lasten er full» mens du jukser), `havplantest` (lasten på 95 %), `driftsplan2gui` (s02, s15, s17b, s19), `cloudtest` (navnekortet), `synctest` (telefonen med skjermen av) og `driftsplan2kyst` (var ustabil). `mobtest` er grønn i del 2 (20 s, ved siden av en annen test). Punktet for `mobtest` over lukkes av sin egen økt.
  - **Balansen:** spilleren får 35–69 % mindre fisk, mens fiskemodellen er den samme (`simday`, `calib` og `kvtest` er like til kiloet).
    - `progweek`, kiloene per tur: 142 mot 326 kg, 161 mot 314 kg og 201 mot 309 kg. Kronene per tur: 6 546 mot 15 121, 7 522 mot 12 988 og 7 489 mot 9 508.
    - **Blad B: hver tredje dag ikke nådd på 56 dager (11 turer); annenhver dag etter 19 turer (12); hver dag etter 15 turer (11).** De to første er mer enn to turer senere enn 13–16.
    - `fiskeplay`: maskin mars 371 mot 580 kg, mark 163 mot 364 kg, kveite 23 mot 41 kg, Lofoten 46 mot 70 kg, Vestlandet 30 mot 97 kg og Finnmark 25 mot 56 kg. Kanter «full» brukte 3,6 mot 1,9 t på de samme 16 kiloene. Ingen sidefeil, og teinene ga 0 kg som før.
    - Den som ligner mest, er **e770ec4 (RANK1-a, ferdighetene som starter på 1,5)**. Det er antatt, ikke undersøkt.
  - **Ikke kjørt:** 3D-testene og de som måler tid, tas natt til mandag. Testene skrev om bildene i `docs/okter/2026-11-13-124/` mens de gikk. De er satt tilbake og ikke med i commiten.

### B980

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 15.11.2026 (uten 3D, arbeidsgrenen 55ca193, bygget 6467957e5d66, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-15/full.txt`, balansen i `balanse.md`):** **Åpent fordi:** annen økt: regresjonsrutinen retter ingenting (`tools/regresjon/RUTINE.md`); det røde lukkes av øktene og arbeidsrutinen som eier testene og filene, og punktet lukkes når en senere regresjon har dem grønne. Enhetstestene 4 495 OK; 189 kjørt: 171 OK, 12 FEIL, 6 å lese (del 1: 86 OK, 9 FEIL; del 2: 85 OK, 3 FEIL, 6 å lese). **To nye røde.**
  - **Nytt rødt: `boktest`** «the bank shows the statement and the year's accounts» (stående og liggende): banken i skuffen viser ikke lenger alle ordene testen leter etter («Kontoutskrift», «Levering», «Resultat før skatt», «Fisk levert», «Avdrag på lån»). De sju sjekkene av selve bøkene er grønne. Rød også alene etterpå (frø 1); 2 røde av 27 kjøringer, de 25 før er grønne. Commiter siden forrige natt som rører filene testen dekker (`13-mannskap-bank-meld.js`, `11-rederi.js`, `08-actions.js`, `03-simulation.js`): **ee540b7 (D4: «regnskapet har tre tall først»)** er den som endrer regnskapssida; ellers b906fea og f9defa6 (D4), 03c66e8 og 8cb129c (D3), 568ae64 (D1), 2a60354 (D2). Ikke undersøkt om det er testen som leser det gamle oppsettet, eller en linje som er borte fra spillet. Loggen: `docs/regresjon/2026-11-15/boktest.txt`.
  - **Nytt rødt: `pushtest`** «the hold full while jigging: the push comes when the session's rate fills it» (`{"f": {}, "want": 66.7}`): `pushItems` gir ikke varselet «Lasten er full» når båten jukser med 60 kg siste time og plass igjen. De 17 andre sjekkene er grønne. Rød også alene etterpå (frø 1); 2 røde av 16 kjøringer, de 14 før er grønne. Ingen commit siden forrige natt rører `ui/10g-push.js`, `ui/10f-cloud.js` eller `tests/pushtest.py`; vilkåret i `10g-push.js` linje 126 leser `b.status`, `onPlan`, `S.fsess`, `rigJig()` og `capHold()`, så årsaken ligger i noe av det de leser. Ikke undersøkt videre. Loggen: `docs/regresjon/2026-11-15/pushtest.txt`.
  - **Gikk ut på tid, som forrige natt:** `allesteder` kom til sted 275 av 1 045 på 900 s og ble stoppet (forrige natt 200 av 4 356). Linja `LONG['allesteder'] = 5400` i `tests/run.py` venter fortsatt (står i punktet for 14.11.2026 under).
  - **Fortsatt rødt, samme sjekk som 14.11.2026** (loggene i `docs/regresjon/2026-11-15/<test>.txt`): `havtur` (søvnen på autolinerturen fra Båtsfjord), `havplantest` (lasten på 95 %), `driftsplan2gui` (s02, s15, s17b, s19), `crewclip` (snøkrabbefartøyet), `dyntest` (ringnot38), `walktest` (autolineren), `cloudtest` (navnekortet), `synctest` (telefonen med skjermen av, nettbrettet tar spillet tilbake; 7 røde av 13).
  - **Ustabil:** `driftsplan2kyst` T («landed, and the plan still on after four days»: teinene ved Bodø, ingen levering de fire dagene) rød i del 1 og grønn alene etterpå (49 OK, `driftsplan2kyst-alene.txt`), akkurat som forrige natt; 2 røde av 15, begge ved siden av andre tester.
  - **Grønne siden 14.11.2026:** `autonavtest` (9c skrevet om i 224de5c, steg 126), `obstest` (ruta under Gisundbrua), `geartest`.
  - **Balansen:** over 15 %: `fiskeplay` Finnmark 56 kg mot 2 (tilbake der den sto 13.11.2026; motorstoppet som stoppet juksinga forrige natt kom ikke); `simday` juli Husøy torsk 47 mot 59 kg (−20 %), ellers bare enkeltfisk (lange og brosme); `fiskeplay` «full» brukte 1,9 t mot 1,4 på de samme 16 kiloene. Blad B med en tur hver tredje dag etter 11 turer (11), to tidligere enn 13–16; annenhver dag 12 og hver dag 11 som før. Kronene per tur uendret (15 121, 12 988, 9 508). `fiskeplay`: ingen sidefeil; teinescenarioene ga 0 kg som de tre forrige nettene.
  - **Ikke kjørt:** 3D-testene og de som måler tid tas natt til mandag. Testene skrev om bildene i `docs/okter/2026-11-13-124/` mens de gikk; de er satt tilbake og ikke med i commiten.

### B989

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 14.11.2026 (uten 3D, arbeidsgrenen d5facb9, bygget a16a5abba093, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-14/full.txt`, balansen i `balanse.md`):** **Åpent fordi:** annen økt: regresjonsrutinen retter ingenting (`tools/regresjon/RUTINE.md`); det røde lukkes av øktene og arbeidsrutinen som eier testene og filene, og punktet lukkes når en senere regresjon har dem grønne. Enhetstestene 4 368 OK; 188 kjørt: 169 OK, 13 FEIL, 6 å lese (del 1: 85 OK, 9 FEIL; del 2: 84 OK, 4 FEIL, 6 å lese). Kartpakken ble brutt midt i nedlastingen første gang (proxyen), og hentet på nytt.
  - **Nytt rødt, kjent av steg 126 AS1:** `autonavtest` 9c («det grunneste på veien som mål, med dypgangen like over: nektet uten tidevann, nådd med vannstanden over turen»), rød også alene og med `KYST_SEED=2` (`autonavtest-alene.txt`). Rød siden 064b14f/118fdf5 (rorbuer og naust opp til 15 m, margin til merker): rorbua ved Havøysund er flyttet, og `docs/planer/allesteder.md` punkt 6 og `start/126.md` sier at 9c skal skrives om der. Steg 126 (`ccr-as1-alle`) eier `tests/autonavtest.py`. **Grønn på grenen `ccr-as1-alle` 14.11.2026** (9c skrevet om i 224de5c3, `autonavtest` 25 OK i porten for steg 126); grønn på arbeidsgrenen når steget er rullet ut.
  - **Nytt, gikk ut på tid:** `allesteder` (ny 13.11.2026, steg 126) kom til sted 200 av 4 356 på 900 s og ble stoppet. Den har ingen linje i `LONG` i `tests/run.py` (ventet rundt 80 min etter `docs/systemer/testing.md`), så den kan ikke bli ferdig i regresjonen slik den står. Funnene før stoppet (ingen rute, skadet skrog, ingen framdrift) er av samme slag som de 136 i `docs/planer/allesteder.md`. Eies av steg 126. **14.11.2026 (steg 126, tredje del):** standarden er nå havnene, rorbuene og naustet (1 045 steder, 45–70 min; NPC-havnene bare med `KYST_ALLE=havn`). Linja `LONG['allesteder'] = 5400` i `tests/run.py` venter på steg 118, som eier fila (står i raden dens i køen).
  - **Fortsatt rødt, samme sjekk som 13.11.2026** (loggene i `docs/regresjon/2026-11-14/<test>.txt`): `havtur` (søvnen på autolinerturen fra Båtsfjord), `havplantest` (lasten på 95 %), `driftsplan2gui` (s02, s15, s17b, s19, s20 «8 t»), `crewclip` (snøkrabbefartøyet), `dyntest` (ringnot38), `walktest` (autolineren), `cloudtest` (navnekortet), `obstest` (ruta under Gisundbrua), `synctest` (telefonen med skjermen av, nettbrettet tar spillet tilbake; 6 røde av 12).
  - **Ustabil:** `driftsplan2kyst` T («landed, and the plan still on after four days»: teinene ved Bodø, ingen levering de fire dagene), grønn alene etterpå; 1 rød av 13. `geartest` (««standing plan: the net station is hauled and set again every day, and the catch is landed»), grønn alene etterpå; 25 røde av 70.
  - **Grønne siden 13.11.2026:** `nettest`, `itemcardtest`, `mobtest`.
  - **Balansen:** over 15 %: `fiskeplay` Finnmark 2 mot 53 kg, fordi juksinga stoppet etter 13 min med «Motorstopp i grov sjø» (ikke undersøkt); `simday` juli Husøy torsk 59 mot 47 kg (+26 %), ellers bare enkeltfisk (lange og brosme). Blad B med en tur hver tredje dag etter 11 turer (10), to tidligere enn 13–16; annenhver dag 12 og hver dag 11 som før. Kronene per tur når du ror hver dag 9 507 (9 420). `fiskeplay`: ingen sidefeil; teinescenarioene ga 0 kg som de to forrige nettene.
  - **Ikke kjørt:** 3D-testene og de som måler tid tas natt til mandag.
  - **`dyntest`, `ringnot38` (sett 14.11.2026 av steg 126):** «the tactical diameter is under 7.5 lengths and the advance under 7» (advance 7,3 L, diameter 8,4 L) og «she stops gently from cruising speed within 12 lengths» (18 L), like rød på arbeidsgrenens bygg (cc715a00e804) og rød i alle 13 kjøringene i testhistorikken. Det er skrogtallene for havbåten (`dynCal`, rorarealet 2,5 % av L × T), ikke Autonav. **Åpent fordi:** annen økt: havsteget H5 (not og snurrevad, steg 52) kalibrerer ringnotbåten; lukkes når `dyntest` er grønn for `ringnot38`.

### B998

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 13.11.2026 (uten 3D, arbeidsgrenen 3571f69, bygget 1f024258ffb7, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-13/full.txt`, balansen i `balanse.md`):** **Åpent fordi:** annen økt: regresjonsrutinen retter ingenting (`tools/regresjon/RUTINE.md`); det røde lukkes av øktene og arbeidsrutinen som eier testene og filene, og punktet lukkes når en senere regresjon har dem grønne. Enhetstestene 4 087 OK; 181 kjørt: 163 OK, 12 FEIL, 6 å lese (del 1: 82 OK, 9 FEIL; del 2: 81 OK, 3 FEIL, 6 å lese). Natt til 12.11.2026 har ingen rapport, så det sammenlignes med 11.11.2026. **Ingen nye røde.**
  - **Fortsatt rødt, samme sjekk som 11.11.2026** (loggene i `docs/regresjon/2026-11-13/<test>.txt`): `havtur` (søvnen på autolinerturen fra Båtsfjord), `havplantest` (lasten på 95 %), `nettest` («halerne først …»: Teinehaler og Krabbekar på snekka; **rettet 13.11.2026 i D3**: snekka rigges ikke for teiner lenger, og sjekken spør nå etter teinehaleren under «Passer ikke»), `itemcardtest` (Elektronikk og haler), `driftsplan2gui` (s02, s15, s17b, s19, s20 «8 t»), `crewclip` (snøkrabbefartøyet), `dyntest` (ringnot38), `walktest` (autolineren), `cloudtest` (navnekortet), `obstest` (ruta under Gisundbrua).
  - **`synctest` rød igjen**, også alene etterpå (frø 1), på samme sjekk som punktet fra 10.11.2026 under («with the phone silent (screen off), the tablet takes the game back by itself, without a card»; `active: iPhone`). Grønn 11.11.2026; mønsteret i historikken er FOOOFFOOOFF (5 røde av 11).
  - **Ustabil:** `mobtest` 5a/5b (rød i del 2: «Kari Berg … rakk nødstoppen selv» i stedet for at en annen stoppet haleren), grønn alene etterpå (1 OK). 2 røde av 28 kjøringer, begge ved siden av en annen test.
  - **Grønne siden 11.11.2026:** `booktest`, `fleet2test`, `worktest`, `opptest`.
  - **Balansen:** over 15 %: kronene per tur når du ror hver dag, 9 420 mot 8 033 kr (+17 %, fangsten lik); `fiskeplay` juni kveite 40 mot 16 kg (+150 %, kveita selv 16 kg som før, resten bifangst); i `simday` bare enkeltfisk (juli Husøy lange 5/7 kg og brosme 6/5 kg, Gryllefjord lyr 6/5 kg). **Blad B etter 10 turer med en tur hver tredje dag (11), tre turer tidligere enn 13–16**; annenhver dag 12 og hver dag 11 som før. `fiskeplay`: ingen sidefeil; teinescenarioene ga 0 kg i lasten som forrige natt.
  - **Ikke kjørt:** `dist-vec` ble ikke bygd (ingen av testene i nattens to deler bruker den); 3D-testene og de som måler tid tas natt til mandag.

### B1005

Eldre testlogg. Oppfølging skjer i GitHub.

- **Nattlig regresjon 11.11.2026 (uten 3D, arbeidsgrenen dfc504b, hele kysten med `kart-31`, frø 1; `docs/regresjon/2026-11-11/full.txt`, balansen i `balanse.md`):** enhetstestene grønne; 166 kjørt: 146 OK, 14 FEIL, 6 å lese. Containeren ble startet på nytt midt i del 1; de 57 som var ferdige, står, og de 28 som ikke rakk å gå, ble kjørt etterpå (alle grønne). **Ingen nye røde:** alle 14 var røde forrige natt (PR #54) med samme sjekk, og er ikke kjørt alene på nytt (rød to netter på rad med samme frø).
  - **Fortsatt rødt** (loggene i `docs/regresjon/2026-11-11/<test>.txt`): `havtur` (søvnen på autolinerturen fra Båtsfjord), `havplantest` (lasten på 95 %), `nettest` («halerne først …»: Teinehaler og Krabbekar på snekka), `itemcardtest` (Elektronikk og haler; `Cannot read properties of null (reading 'click')`), `driftsplan2gui` (s02, s15, s17b, s19), `crewclip` (snøkrabbefartøyet), `dyntest` (ringnot38), `walktest` (autolineren), `cloudtest` (navnekortet), `obstest` (ruta under Gisundbrua), `booktest` (sluttseddelen 17 292 mot 17 280), `fleet2test` (begge båtene ut samtidig, kvotene), `worktest` (søvnskjermen), `opptest` (nettbutikken har halerne; havsjarkens trinn).
  - **Grønne siden forrige natt:** `fabrikktest`, `tabtest`, `fartstidtest`, `kjoptest` (gikk ut på tid sist), `worldtest`, `geartest`, `timetest`, `tut` (begge formater, 32 OK).
  - **Balansen:** blad B etter 12 turer annenhver dag og 11 hver dag (10 og 10 forrige natt; 13–16 ventet); over 15 % bare juli Husøy torsk (53 mot 66 kg) og mai Malangsgapet lyr (31 mot 26 kg). `fiskeplay`: ingen sidefeil; teinescenarioene ga 0 kg i lasten (ikke undersøkt).

### B1009

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 10.11.2026 (U2-9, steg 40, grenen `ccr-adaac755-n9bghe`; arbeidsgrenen slik den sto ved 2d4381db, hele kysten med `kart-31`, frø 1):** enhetstestene 2 856 OK. Alle 165 uten 3D ble kjørt (to om gangen): 138 grønne, 6 å lese, 21 røde. Av de 58 med 3D rakk tre å gå før kjøringen ble stoppet (`seabedtest`, `sunshot`, `havshot`, alle grønne); se «Ikke kjørt» under. De ti første testene uten 3D gikk ved siden av en `uiplay` som ble startet ved en feil (alle ti grønne likevel). De røde, sortert:
  - **UI 2 sine, rettet i testene (spillet ikke rørt), røde i regresjonen og grønne alene etterpå:** `timetest` (leste pilla over knappene, `#dockInfo`, som gikk ut i U2-1, og ventet «kl.» foran klokkeslettet på neste-linja; 9 OK), `fartstidtest` (ventet fartstiden på hjemskjermen; etter U2-6 står den i Første ukes plass først når uka er over, så testen setter uka som over; 7 OK), `fabrikktest` (leste `.gauges` i stående, som etter U2-1 står i kortet bak stripa; testen åpner kortet; 26 OK).
  - **UI 2 sin, ikke rettet:** `driftsplan2gui` s02 og s19 leter etter Mannskap-knappen i dokka (`[data-dk="arbeid"]`, `DOCK.page === 'arbeid'`); siden U2-2 er Mannskap en fane i Om bord. Sto her fra 07.11.2026 («testen er eldre enn UI 2»). Den har også s15 (`Cannot read properties of undefined (reading 'x')`) og s17b («Hent redskapet»), som ikke er UI 2; 94 OK ellers. Å skrive om scenarioene er en egen jobb.
  - **Kjent rødt, står her fra før med samme linje:** `havtur` (søvnen på autolinerturen fra Båtsfjord), `havplantest` (lasten på 95 %), `crewclip` (snøkrabbefartøyet), `dyntest` (ringnot38), `walktest` (autolineren), `itemcardtest` (Elektronikk og haler), `fleet2test` (begge båtene ut samtidig, kvotene; rød alene også), `cloudtest` (navnekortet; rød alene også), `worktest` (søvnskjermen; rød alene også).
  - **Rød også alene, ikke UI 2, ikke undersøkt:** `booktest` «sluttseddelen i salget summerer seg: fisk + bonus − inndratt = total» ([17292, 17280], 12 kr fra; første gang rød i historikken, 19 grønne før), `obstest` «a drawn route under Gisundbrua and back» (`{"st": "port", "det": 7, "dp": 3, "clr": 7.13}`; sto som «tid under last», men er nå rød alene med frø 1), `geartest` «a haddock-line tub of 600 hooks comes aboard in six slices», `nettest` «halerne først, og det som ikke passer snekka, er lukket nederst» (lista har fått `linesetter`), og `opptest` (nettbutikken har `linesetter` og `garnrenne`; havsjarkens trinn). De tre siste ser ut til å høre til oppgraderingene (OPP2/OPP4); OPP5 (steg 57) rullet ut underveis og er ikke prøvd her.
  - **Ustabile, grønne alene på samme bygg:** `synctest` (13 OK alene), `docktest` «et trykk på det grå Ta opp i vifta sier hvor langt det er til blåsa» (rød i regresjonen, 116 OK alene, og rød igjen alene på bygget med patchnotatet, 115 OK; samme sjekk som under, tid).
  - **`kjoptest`** gikk ut på tid i regresjonen (`#obGo`, 391 s) og igjen alene (531 s, 8 OK før). HS2 (steg 96) endrer testen samtidig; ikke undersøkt her.
  - **Ikke kjørt (55 av 58 med 3D og de 5 som måler tid):** 3D-delen tar mange timer under SwiftShader (05.11.2026: rundt 10 t), og U2-9 endrer ingen kode utenom én oppføring i patchnotene. I stedet: `uiplay.py` med 3D spilte hele første tur i 800×1280 (`n1` til `goal`, 125 bilder, sidefeil `[]`) og fram til `cast1` i 390×844 (funnet øverst i backloggen). `tut.py` ble ikke kjørt (ingenting veiledningen peker på, er flyttet siden U2-7s kjøring i begge formater).

### B1020

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for OB1 (09.11.2026, grenen `ccr-e474ac41-zlir5x`, flettet med arbeidsgrenen 374159e3, bare Senja i bygget):** `tools/plan/tester.py` ga 40; uten 3D 31 kjørt, 29 grønne; med 3D kjørt for trebåten: `vessel3d trebat`, `jigshot`, `brotest`, `workshot`, `haultest`, `dbg23o` og `deckshot` (`KYST_DECK=trebat`) grønne, unntatt to sjekker i `deckshot` som teller andre båter (krabbekaret rigget for teiner: trebåten har ikke teiner lenger, og havbåtene fra 45 m: ingen med i utvalget). Røde og ikke OB1: `itemcardtest` (vhf mangler som varekort) og `animshot` (`mode` null i alle tre) er like røde på bygget fra før (41e489c, `KYST_DIST`); `autonavtest` trenger hele kysten (grønn 08.11.2026 med kart-31); `potshot` gikk ut på tid i et skjermbilde (120 s) alene, som 08.11.2026, og bruker bare sjarken og breisjarken. `tut` ikke kjørt (Jonas 09.11.2026: «Om du selv mener en test ikke er relevant … har du min tillatelse til å ikke gjennomføre testen»): førstegangsturen er ikke endret, og tegningen av trebåten ga ingen sidefeil i de 24 operasjonene i `ombord.py` i begge formater. Ingen stikkprøver langs kysten: endringene gjelder båten, ikke stedet (Jonas samme dag).

### B1021

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 09.11.2026 (ufullstendig, ingen PR):** 151 OK, 19 FEIL. **Nytt rødt: `timetest`**, rød også alene. `kjoptest` ustabil (rød i regresjonen, grønn alene). Resten av det røde sto alt her. Om lag 50 av de 58 3D-testene ble ikke kjørt (`run.py full` og oppfølgingen gikk begge ut på tidsgrensen på to timer), blant dem `trackfollow`, `tral3d`, `camtest`, `vectest`, `h2dshot`, `tut`, `charttest` og `routetest`. Økta fikk ikke pushet (repoet var ikke en kilde i den), så loggene ligger ikke i `docs/regresjon/`; tallene er fra svaret dens. Rettet i rutinen samme dag: regresjonen i deler (`tools/regresjon/deler.py`) og hver natt uten 3D (`tools/regresjon/RUTINE.md`).

### B1024

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for Ø3d (10.11.2026, grenen `ccr-07d61e23-19971d`, bare Senja i bygget):** grønne: enhetstestene (2 694 OK, med `glbm` og `vessel3d`), `docktest`, `vesseltest`, `lanterntest`, `maletest`, `regmarktest`, `boottest`, `dbg23o`, `yardtest`, `f1test`. Røde også på arbeidsgrenens bygg (3a81cce, samme frø): `walktest` (autolineren, samme utskrift), `crewclip` (snøkrabbefartøyet; tallet skifter fra kjøring til kjøring på arbeidsgrenen også, 5343 og 5170), `unittest` (7 OK, så `Page.screenshot` over 90 s under SwiftShader, som linja om tid under SwiftShader under). Droppet: `vessel3d` i 3D (tallene er i enhetstesten, bildene av båtene tatt før og etter i begge formater), `signtest` (skiltplassene i `ex.anchors` er ikke endret; enhetens nett tegnes i `yardtest`, `unittest` og bildene), `npctest` (NPC-trafikken i kjernen, ikke modellene, og trenger hele kysten).

### B1025

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for OB2 (09.11.2026, grenen `ccr-a9ccd5ec-it307t`, bare Senja i bygget):** 24 uten 3D kjørt; røde også på bygget fra før OB2 (`KYST_DIST` av arbeidsgrenen f1c7118, samme frø): `crewclip` (bunntråleren og snøkrabbefartøyet), `walktest` (autolineren), `worktest` (søvnskjermen), `autonavtest` (8b og dem som trenger hele kysten), `npctest` (hele kysten). `mobtest` var rød (12 sjekker, nødstoppen og PAN-PAN) én gang ved siden av en 3D-opptaker og en annen test, og grønn alene på OB2-bygget og på bygget fra før (45 OK): ustabil under last.

### B1026

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for Ø14 F4 (08.11.2026, grenen `claude/o14-f4-feltnavnene-kart-htpg70`, hele kysten fra kart-31):** `tools/plan/tester.py` ga 17; 15 grønne (`unit`, `marktest`, `lighttest`, `colregtest`, `driftsplan2map`, `routetest`, `charttest`, `vectest`, `npctest`, `placetest`, `sidetab`, `vindshot`, `etikett`, `legmemotest`, `mobtest`), og `boottest`. Røde, og røde på arbeidsgrenens bygg også (`dist-base` fra en worktree av `origin/ccr-5e1ba2f4-pusvyd`): `obstest` («a drawn route under Gisundbrua and back (trip2's)», `dp` 3 og 6, også alene). `docktest` («et trykk på det grå Ta opp i vifta sier hvor langt det er til blåsa») rød én gang ved siden av en annen test og én gang alene, grønn to ganger alene på grenen; på arbeidsgrenens bygg rød én av to. Ustabil, som historikken sier (16 av 92).

### B1027

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for Ø11.7 (08.11.2026, grenen `ccr-c27822e7-1y3qn3`, bare Senja i `dist/` for de første, hele kysten fra kart-31 for stikkprøvene):** `tools/plan/tester.py` ga 22; 20 grønne. Røde, og like røde på arbeidsgrenens bygg (`dist-base` fra `git stash`): `autonavtest` (6, 8b, 9b–9d, 10: rutene i Finnmark og over havet trenger hele kysten i bygget) og `fartstidtest` («the phone's home shows the years and days, and the Merker app explains how sea time is earned»). `sqltest`: havbåtenes konsesjoner i det felles registeret (35 trålkonsesjoner etter kjøpet, `bad`) er rød på arbeidsgrenen også (worktree av `origin/ccr-5e1ba2f4-pusvyd`). `mobtest` i Hammerfest del 2 (Ø11.6: trykket på leideren kom da han var 32 m unna, over 30 m) var rød én gang av tre, tidsavhengig i testen.

### B1028

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for Ø9 F3 (07.11.2026, grenen `ccr-9a3530e8-3tup0j`, flettet med arbeidsgrenen 01477bef, bare Senja i bygget):** `tools/plan/tester.py` ga ti; med `boottest` 9 grønne (`lighttest`, `dbg23o`, `wetshot`, `f1test`, `gfxtest`, `sunshot`, `seatrytest`, `wakeshot`, `boottest`), og `docktest` for patchnotatet. (1) **`skytest` rød én gang:** vinduet på 10 s tok 66 s, og ett bilde over 30 s ble kappet av `cloudStep` (`Math.min(30, rdt)`), så skyene drev for kort; grønn på arbeidsgrenens bygg uten F3 (33 s) og grønn på F3-bygget i neste kjøring (35 s). Ustabil i SwiftShader når et bilde henger; ikke en feil i spillet. (2) **`sea3d` går over `run.py` sin tidsgrense** (3000 s) på denne maskinen: sjøen oppe etter 293 s (med det lille vinduet fra F3; uten det kom den aldri opp på 600 s), rampen 954 s, skummet 1 498 s, Beaufort-bildene 2 220 s, le-bildene 2 812 s, så ut på tid i kjølvannsbildene. Sjekkene skrives nå når hver del er ferdig, siden for «uten teksturer i hjørneskyggeren» har det lille vinduet også (den gikk ut på 300 s), og grensen i `run.py` er 4 500 s. Kjørt til ende uten grensen på F3-bygget: alle 14 sjekkene grønne (sjøen 169 s, skummet 1 445 s, rullingen 2 993 s, reservesjøene for seg etterpå).

### B1029

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for Ø11.6 (07.11.2026, grenen `ccr-73ea871d-9b5rz6`, hele kysten med `kart-31` i bygget):** `tools/plan/tester.py` ga 46; de 38 uten 3D og `dbg23o`, `anchor3d` og `mobshot` med 3D kjørt (`run.py smoke`): 34 grønne. Røde likt på arbeidsgrenens bygg uten Ø11.6 (`fc335230`, `KYST_DIST=dist-base` fra en worktree, samme kart): `fabrikktest` (stående status, som før), `worktest` (søvnskjermen, som før), `fartstidtest` (telefonens hjem: fartstiden og Merker-forklaringen), `crewclip` (bunntrålen og ringnotbåten), `itemcardtest` (Elektronikk og haler), `anchor3d` (ankeret kommer aldri tilbake på plass etter hivingen: spillets klokke står mens det hives, 240 s). `docktest` var rød én gang ved siden av en annen test (vifta, «Ta opp» og avstanden til blåsa) og grønn alene to ganger (116 OK). Ikke kjørt: `heattest`, `vectest`, `vindshot`, `jigshot` og `workshot` (3D); det de dekker av Ø11.6 (linja i `renderDyn`, den som peker i `deckcrew.js`), gjør ingenting uten noen i sjøen (`S.mob`).

### B1032

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for Ø9 F2 (07.11.2026, grenen `ccr-c01d562d-pf9kca`):** `tools/plan/tester.py` ga 17 tester, og startmeldingen la til `moortest`; alle kjørt på bygget flettet med arbeidsgrenen. Grønne: `unit` (2 023), `stabtest`, `trip2`, `hull3d` (ny, 6 OK), `helmjit`, `wetshot`, `kinotest`, `moortest`, `benchshot`, `profshot`; `calib`, `simday` og `progweek` leses (ingen feil; kjernen fikk bare nye funksjoner). Røde som ikke er F2: `worktest` (søvnsjekken, rød også på arbeidsgrenens bygg, som under H3b og OPP1); `gfxtest` (GL-feilrapporten var ikke ute innen 30 s én gang, grønn alene rett etter: ustabil); `trackfollow` (9,37 m fra linja i et hjørne mot grensen 9, grønn alene på F2-bygget med 0,78 m og på arbeidsgrenens bygg med 6,4 m: SwiftShaders trege bilder i hjørnet, F2 rører ikke sporpunktet); `routetest` (Autonav langs hele kysten trenger hele kysten i bygget, grønn med kart-31, 47 OK). `sea3d` gikk ut på tid i `run.py` (3 000 s, etter lebildene) og ble kjørt alene med 6 900 s: kjølvannsbildene og bevegelsene ble ferdige (3 263 s), men siden `#novtf` gikk ut på sin egen ventetid på 300 s for sjøtilstandsteksturen (`SSL.w.on`; den første siden får 600 s, og kommentaren der sier 225–450 s under SwiftShader), og skriptet skriver sjekkene først til slutt. **Til F3 (eier `sea3d.py`):** ventetiden for `#novtf` bør bli 600 s som for den første siden. Rullesjekken fra `sea3d` (avsnitt 9, kopiert ordrett) kjørt alene på F2-bygget: grønn (skiffen 1,5 s fri rulling mot Tr 1,5, kyst21 5,7 mot 6,1, 7° signifikant i sjø). Stikkprøver langs kysten med hele kysten bygget: i havna i Bergen, Bodø og Hammerfest ligger sjarken 0,06 m over tidevannet med begge modellene (tidevannet 0,56, 0,85 og −0,07 m); på åpent hav i 18 m/s vestlig (vest av Øygarden 6,5 m, Vestfjorden 5,4 m, nord av Sørøya 5,2 m) ruller og hiver hun som før innenfor 2 % (17–22° og 3,4–5,0 m), ingen NaN og ingen sidefeil.

### B1033

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for OPP1 (07.11.2026, grenen `plan/2026-11-07-opp1`):** `tools/plan/tester.py` ga 37 tester; de 33 uten 3D kjørt med `run.py smoke` (de fire med 3D, `heattest`, `vectest`, `saytest` og `tut`, ikke kjørt etter Jonas' «ikke 3D»: OPP1 endrer ingenting på trinn 1, terningene i `crewSlip` og juksespillet er de samme): 30 grønne. Røde også på arbeidsgrenens bygg (8ea9ad41, `KYST_DIST=dist-base`, samme frø): `worktest` og `itemcardtest`, de samme sjekkene som under H3b. `docktest` «et trykk på det grå Ta opp i vifta sier hvor langt det er til blåsa» var rød to ganger på OPP1-bygget (én gang alene) og grønn tre ganger alene etterpå; toasten hadde riktig tekst. Den er den ustabile sjekken over (punktet øverst), ikke OPP1.

### B1034

Eldre testlogg. Oppfølging skjer i GitHub.

- **Testene for H3c (07.11.2026, grenen `ccr-5c109e47-twgn6s`):** `run.py smoke` med de 50 testene som dekker H3c-filene (LITE og `bunkertest`; de andre 3D-testene i `COVER` ser på kaier og kart for båter uten isklasse og kan ikke endres av H3c): 44 OK. Røde: `istest` (ventet isklasse som fri gange; rettet, 6 OK), `fabrikktest` og `worktest` (de samme sjekkene som var røde før H3b), `havtur` (de to sjekkene som var røde før H3a: kyst15 i 16 m/s og «Båtsfjord: sovner du om bord»), `charttest` («Norskehavet er sjø» ga `None` med to tester samtidig; 34 OK alene både på H3c-bygget og på grunnlaget f7cc23d9, så ustabil under last). `selltest` skriver bare data (`errors: []`). Enhetstestene 1 666 OK. Alene: `driftsplan2test` 62 OK, `driftsplan2ui` 22 OK, `havplantest` 33 OK med del 4 (rød før H3c, over) og turen i del 8 (nå en måling, over); del 9: fryst 458 t på 7 landinger (74,5 t, 22,0 døgn), levende 420 t på 20 (22,8 t, 8,7 døgn).

### B1035

Eldre testlogg. Oppfølging skjer i GitHub.

- **Røde i `run.py changed` for H3b (06.11.2026, grenen `ccr-2f1306ed-u6tdgs`; 69 tester, 61 grønne):** røde også på bygget før H3b (b63df02b, kjørt alene): `fabrikktest` «status: lasten i tonn produkt og rund vekt (staaende)» leser `.gauges`, som stående format ikke har etter UI 2 (stripa, U2-1); `worktest` «asleep the screen is black with a countdown» (søvnskjermen viser brovaktalarmens «Trykk ACK for å kvittere», trolig fra Ø11.5); `itemcardtest` «Elektronikk og haler … varekort med bilde og pris» (finner ikke et kort å trykke på, trolig brovakt eller AIS fra Ø11.5). Rød før H3a: `havtur` «Båtsfjord: sovner du om bord …» (står under). Rettet i H3b: `snokrabbetest` sjekket at krabben var hel (23 OK etter rettingen). Ustabil: `geartest` (kongekrabben kom ikke opp med to tester samtidig; 46 OK alene og i ny kjøring). 3D på tid, ikke prøvd på bygget før og ikke rørt av H3b: `unittest` (skjermbildet gikk ut på 90 s, som i H3a) og `kaishot` (900 s, tre av fem havner sett, alle OK). `heattest` og `landtest` (målingene til slutt) ble stoppet av tidsgrensen på kjøringen og var grønne i en ny kjøring (66 og 8 OK).

### B1036

Eldre testlogg. Oppfølging skjer i GitHub.

- **`docktest` og `anchorlight3d` er røde med hele kysten i bygget (funnet i Ø11.2, 06.11.2026, ikke undersøkt):** på det flettede treet 23556f43 med `kart-31` fra `tools/map/release.py` og `game.py` i bygget: `docktest` 111 OK og FEIL «et trykk på det grå Ta opp i vifta sier hvor langt det er til blåsa», `anchorlight3d` gikk ut på tid (20 s) mens den ventet på ankeralarmens banner ved Husøy. Med bare Senja i bygget (som `run.py` vanligvis kjøres) er begge grønne på samme tre (112 OK og 5 OK). Trolig dybden eller kysten ved Husøy i de nasjonale pakkene (ankerplassen, blåsas avstand); viktig for regresjonen, som kjøres med hele kysten.

### B1038

Eldre testlogg. Oppfølging skjer i GitHub.

- **`walktest` er rød på autolineren (funnet 07.11.2026, ikke undersøkt):** «autoliner 152 cells 6.1 m2 of 474.4, places sloy,is,haling,door, rail 0 … 6 ways (longest 4)» med `{"fail": 0}`, 15 OK ellers. Like rød på arbeidsgrenen b8aaaa50 bygd uten endringen for rederilogoen (`KYST_DIST`), så den kommer ikke derfra. Ikke undersøkt hvilken av tallene sjekken stopper på.

### B1039

Eldre testlogg. Oppfølging skjer i GitHub.

- **`docktest` «et trykk på det grå Ta opp i vifta sier hvor langt det er til blåsa» rød én gang (07.11.2026, ikke rettet):** i `run.py smoke` to om gangen på det flettede bygget e0300e6a (115 OK, 1 FEIL i det andre formatet); grønn alene på samme bygg og på arbeidsgrenens tupp 52d095f3. Sjekken venter 1,5 s på at toasten har «nm unna» (`toast_has`), og en annen melding kan ta toasten først når maskinen er travel. Trolig ustabil, ikke en feil i spillet; et lengre vindu eller å lese `data-why` i stedet for toasten ville gjøre den stødig.

### B1040

Eldre testlogg. Oppfølging skjer i GitHub.

- **`docktest` og `anchorlight3d` er røde med hele kysten i bygget (funnet i Ø11.2, 06.11.2026, ikke undersøkt):** på det flettede treet 23556f43 med `kart-31` fra `tools/map/release.py` og `game.py` i bygget: `docktest` 111 OK og FEIL «et trykk på det grå Ta opp i vifta sier hvor langt det er til blåsa», `anchorlight3d` gikk ut på tid (20 s) mens den ventet på ankeralarmens banner ved Husøy. Med bare Senja i bygget (som `run.py` vanligvis kjøres) er begge grønne på samme tre (112 OK og 5 OK). Trolig dybden eller kysten ved Husøy i de nasjonale pakkene (ankerplassen, blåsas avstand); viktig for regresjonen, som kjøres med hele kysten. **Ø8 06.11.2026:** med hele kysten i bygget (731e4792 og Ø8s R1) var `docktest` rød på samme linje i `run.py changed` ved siden av en annen test, og grønn alene (112 OK); historikken viser det samme for Ø11.2 (18:04 samtidig rød, 18:07 alene grønn). For `docktest` er det trolig tida under last, ikke kysten. **U2-4 07.11.2026:** rød på samme linje med bare Senja i bygget ved siden av `hbtest` i `run.py smoke` (115 OK), og grønn alene på bygget etter (116 OK). Det samme mønsteret tre ganger nå: sjekken venter 1,5 s på toasten og taper for en annen toast eller et tregere bilde under last. Rød én gang til **alene** samme dag (stripa i liggende, 115 OK) og grønn alene rett etter (116), så den er ustabil også uten last.

### B1043

Eldre testlogg. Oppfølging skjer i GitHub.

- **Røde i `run.py changed` for H3a (06.11.2026), alle røde også på bygget før H3a (3e259a14) og derfor ikke fra snøkrabben:** `drifttest` «a long trip rests aboard away from home and goes home at its end» (alene: [False, False, 3, None]; før H3a [True, False, 4, None]); `havtur` «kyst15 ved kysten i 16 m/s … til nærmeste kai som før» ([None, 'tow']) og «Båtsfjord: sovner du om bord, tar vakta på broa over …» (første melding sier fortsatt «Båten ligger og driver»), begge kjørt alene på begge byggene. Ikke undersøkt videre. **Ikke prøvd på bygget før:** `sea3d` «sailing 3 km the near sea map is rebuilt …» og `unittest` (skjermbildet gikk ut på 90 s), begge 3D med andre tester ferdige før dem; resten av 3D-lista (fra `trackfollow`) ble stoppet, fordi H3a ikke rører 3D. `vesseltest` var rød fordi snøkrabbefartøyet nå er låst opp; testen er rettet (HAV_OPEN).

### B1044

Eldre testlogg. Oppfølging skjer i GitHub.

- **Ø2 05.11.2026: årsaken til hver rød i regresjonene 03.–05.11.2026** (hele kysten med `kart-31`; testene rettet, spillet ikke rørt). På bygget etter spilltest 3 (d663638a) er alle de rettede uten 3D grønne to om gangen: docktest 96, ordtest 7, tabtest 17, cloudtest 33, kjoptest 8, quotatest 17, drifttest 15, maptest 5, synctest 13, driftsplan2ui 22, driftsplan2test 62 OK (alene).
  - **Testens feil, rettet** (står under «Strøket 05.11.2026 (Ø2)»): tabtest, crewwalk, boottest, fleet2test, streaktest, mig2test (testserverens `BrokenPipeError`/`ConnectionResetError`), cloudtest (`sp_now` uten konto, spillets egen `worldTick`), kjoptest (oppstartens butikksvar, toasten byttet ut), quotatest (leste tre logglinjer), docktest (modalen over dokka), drifttest scenario 6 og maptest (spillets `tick` mellom testens steg), driftsplan2ui (samme, og fristen), synctest (omlastingen i `cloudTake`), ordtest (utdatert).
  - **Tid under last, ikke rettet:** turtest, worldtest, obstest, opsowntest, sleeptest, havtur og driftsplan2test S9 er grønne alene og var røde bare ved siden av en annen test. S9 går nå alene (`SOLO`); for de andre teller historikken (`python3 tests/run.py historikk`) heretter hvor ofte. charttest «det første bildet innen 0,6 s» ligger i støyen med CPU-en strupet 4× (Ø3 eier tegnetiden).
  - **Tid under SwiftShader** (rundt 0,3 bilder i sekundet i skymaskinen): kaishot, trytest, unittest og profshot (`Page.screenshot` over 120 s), tral3d og trackfollow (over 1 800 s), signtest (et skjermbilde over 150 s; 6 OK i Ø2), deckshot (2 400 s). Ingen sjekk feiler i dem; de trenger en maskin med GPU eller lengre frister. teleport3d fikk 3 600 s og 240 s per sted. trytest var rød igjen 06.11.2026 (U2-1, tre kjøringer, to av dem alene), og like rød på bygget fra før endringen (110e4b7f): samme skjermbilde under kameraturen rundt båten, samme 120 s; ikke U2-1.
  - **Spillets feil, i 10.1 eller hos eieren:** gfxtest (lyden får tall som ikke er endelige, `ui/10e-sound.js:65`/`:73`, Ø7), deckshot-kranen (`CRN.p` felles for alle båttyper, `view3d/09`, H2), crewclip og dyntest (ringnot38, H6), driftsplan2gui (med vilje, U6/U7), og gfxtest er ellers grønn (7 OK, alle sjekkene; bare sidefeilen fra lyden).
  - **Grønne i Ø2 med 3D:** penshot (4 OK, ingen GL-feil fra starten eller vimplene), treeshot (4 OK, trærne er inne), sitetest (12 OK), signtest (6 OK), teleport3d for Hvaler og Bergen (8 OK, Hvaler 372 m med `stale: false` etter at ventetiden ble 240 s; med 90 s var Hvaler flat, 3 m, fordi fjernnettet ikke var bygd på nytt ennå ved 0,4 bilder i sekundet: tid i testen, ikke pakken).

### B1051

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 05.11.2026 (spilltest 3 og Jonas' valg flettet med utrullingsgrenen 6dad229, hele kysten med `kart-31`):** alle 139 uten 3D ble kjørt; 3D-delen ble stoppet (rundt 10 t under SwiftShader), og i stedet ble trackfollow (10 OK), heattest (66 OK) og tut (14 OK, liggende) kjørt alene, alle grønne. **Våre, rettet:** driftsplan2test S1 (F4 endte minuttet etter trekket, som planen gjør om til juksing mens den venter; nå `gopAfter`, bare skjermen) og S9 (en følge av samme rekkefølge). **Kjent rødt:** driftsplan2gui (med vilje), crewclip og dyntest (ringnot38), cloudtest, kjoptest, quotatest, docktest (viftene), vesseltest (snøkrabbe, rettet i H2a etter flettingen), maptest (kappløpet). **Ustabile, grønne alene:** streaktest (13 OK), mig2test (4 OK; `ConnectionResetError` i testens egen server to ganger på rad, grønn tredje gang og på grunnbygget), driftsplan2test S3 (rød én gang med frø 1, grønn med frø 1 og 2 etterpå). Etter den andre flettingen (H2a, Ø1, PR #42): autolinetest (15 OK), geartest, shoptest, itemcardtest, vesseltest (33 OK) og heatgeartest grønne.

### B1053

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 05.11.2026 (laggrenen `ccr-8bf5f693-wdoko7` flettet med utrullingsgrenen e389e38, hele kysten med `kart-31`):** alle 138 uten 3D ble kjørt: 117 grønne, 17 røde. Ingen rød kom av laggrenen. **Røde på utrullingsgrenen også** (e389e38 bygd for seg og kjørt med de samme testene): tabtest (Python-feil), synctest («the tablet takes the game back by itself»), cloudtest (porten og innloggingen), kjoptest («a cancelled payment»), quotatest (paid False), docktest (viftene), towtest (oppmøtet og redningsstasjonene), vesseltest (snøkrabbe), maptest (kappløpet), crewclip og dyntest (ringnot38), driftsplan2gui (med vilje, U6/U7) og drifttest scenario 6 (grønn én av to på utrullingsgrenen, rød to av to på flettet: ustabil). **Grønne alene på flettet:** turtest (27 OK), worldtest (7 OK), obstest (8 OK), opsowntest (6 OK); røde bare i regresjonen, ved siden av en annen test. **3D ble ikke kjørt ferdig:** sunshot grønn, kaishot gikk ut på 900 s; i denne maskinen ga SwiftShader rundt ett bilde hvert tredje sekund, så de 52 3D-testene ville tatt over ti timer. Før flettingen var de som dekker laggrenens filer, kjørt: dbg23o grønn; teleport3d (Kirkenes og Reine) og sitetest (tidsavbrudd for et skjermbilde) røde, teleport3d også i det gamle bygget.

### B1054

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 05.11.2026 (H1b R8, gren `h1b-r8`, hele kysten med `kart-31`):** alle 138 uten 3D ble kjørt: 122 grønne. Den fulle kjøringen ble stoppet etter 1 t 12 min i 3D-delen (3 av 53, sunshot grønn, havshot, kaishot avbrutt); i stedet ble de 3D-testene som dekker endringene kjørt alene: camtest (6 OK), dbg23o, havshot (alle tre stedene i begge formater), tut liggende (14 OK) og kinotest (6 OK, men over tidsgrensen på 900 s i `run.py`, nå 1 500 s i `LONG`). Ikke kjørt: de andre 3D-testene (trackfollow, svalbardtest, sea3d, vectest og resten), som ikke dekker filene som er endret.
  - **Kjent rødt:** dyntest (ringnot38), drifttest (scenario 6), cloudtest, kjoptest (avbrutt betaling), quotatest (paid False), vesseltest (`sp === 'snokrabbe'` i `03e-rules.js`, arten).
  - **Etter flettingen med Driftsplan 2 del 2:** driftsplan2test (S3 og S9) og havtur var røde med to tester samtidig, og grønne alene (62 og 73 OK); driftsplan2test er grønn på arbeidsgrenen uten R8 også. drifttest scenario 6 som før.
  - **Ustabile, grønne alene:** crewwalk, boottest, fleet2test og streaktest var røde på `BrokenPipeError`/`ConnectionResetError` i testenes egen HTTP-server (siden lastes på nytt mens en kartpakke hentes), med alle sjekkene grønne og ingen sidefeil; grønne alene (fleet2test og streaktest etter én rød til). driftsplan2test S3 var rød én gang (teinene på felt 1 «gikk tapt i været», bare én lenke trukket) og grønn alene (58 OK).
  - **Rettet, rødt fra R7:** **towtest** «rescue stations along the whole coast … max ≤ 110 km»: Longyearbyen verft og utstyrsbutikk lå 850 km fra nærmeste redningsstasjon (Tromsø); rødt også på grunnbygget cc90d7b. Jonas 05.11.2026: «Kystvakten skal slepe båter ved svalbard». Nå sleper Kystvakten fra Longyearbyen (`RSTATIONS`, `RSORG` i `core/05-vessels.js`); towtest 11 OK, med en ny sjekk for Svalbard.

### B1059

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 04.11.2026 (UI-redesignet U0–U10 flettet med arbeidsgrenen, hele kysten med `kart-31`):** `run.py full` stoppet på tidsgrensen etter 115 tester (alle uten 3D unntatt charttest, routetest og tut; 10 med 3D). Kjent: crewclip og dyntest (ringnot38), cloudtest, gfxtest (`setTargetAtTime`), trytest og kaishot (tid under SwiftShader). Ustabile under last, grønne alene: driftsplan2test (S9, kronene 3,1 % fra hverandre mot grensen 3 %; 58 OK alene), selfcrew (18 OK alene). **crewlifetest** var testens feil: spillet setter taket på sparingen til `Math.round(0,7 × mål)`, og testen sammenlignet med `0,7 * 690000` = 482 999,99… i flyttall; rettet i testen, 10 OK. **signtest** («tellingen leveres som {pl, imp, sec}», `[[], []]`) dekker skiltene (`ui/10r-sponsor.js`), som UI-redesignet ikke rører; ikke prøvd mot grunnbygget. Etterpå alene for det redesignet dekker: tut liggende (14 OK, `"tut": 0`), helmjit (3 OK), heattest (66 OK), uishots på bygget etter den andre flettingen (45 OK). **teleport3d** 16 OK og ingen sidefeil, men «fjernhøydene er inne» rød ved Hvaler (`hmax 3`, like rød på grunnbygget 63a775a4^) og ved Kirkenes (grønn i første kjøring, rød i de to neste; grønn på grunnbygget én gang): fjernhøydene kommer ikke inn innen 90 s med 0,3–3 bilder/s under SwiftShader. Ikke rørt av redesignet; bør få en GPU-maskin eller lengre frist. Ikke kjørt (Jonas: «Du trenger ikke teste det du mener ikke er relevant»): resten av 3D-lista, charttest og routetest (tid og ruter, ikke rørt).

### B1060

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 04.11.2026 (H1b R3, Svalbard og Jan Mayen, hele kysten med `kart-31`):** Jonas: «Ta kun de testene du mener er relevante». 129 uten 3D ble kjørt før den fulle regresjonen ble stoppet: 122 grønne, og de 7 røde er kjent fra før (crewclip ringnot38, dyntest ringnot38, drifttest scenario 6, cloudtest, quotatest, maptest) eller gjelder ikke kartet (kjoptest gikk ut på tid på å vente 20 s; ikke prøvd alene). Grønne med R3 for kartet: boottest, trip2, marktest, npctest, havntest, tidetest, autonavtest, kystkarttest, hudtest, routetest, og med 3D svalbardtest, teleport3d (med Longyearbyen og Jan Mayen), vectest, coast3d og landtest. **charttest** er rød på «det første bildet … innen 0,6 s» for hele landet (608–653 ms), men like rød på `kart-29` (680 og 568 ms): grensen ligger i støyen med CPU-en strupet 4×, ikke en følge av R3. 3D-testene som ikke dekker kartet, ble ikke kjørt.

### B1061

Eldre testlogg. Oppfølging skjer i GitHub.

- **Regresjonen 04.11.2026 (H1b R1+R2, hele kysten med `kart-29`):** alle 134 uten 3D ble kjørt. Kjent: dyntest (ringnot38), drifttest (scenario 6), quotatest (paid False), maptest (kappløpet). Ustabile under last, grønne alene: sleeptest (9 OK), obstest (8 OK). **Røde også på grunnbygget a135b4f** (altså ikke R2): cloudtest (3 linjer: porten klar, innlogget, utseende), kjoptest («en avbrutt betaling sier at kjøpet ble avbrutt»), gfxtest (sidefeil: `setTargetAtTime` får et tall som ikke er endelig etter at testen gir kameraet NaN, lyden i `ui/10e-sound.js` sjekker ikke verdien). Med 3D rakk 9 av 49 å gå før tidsgrensen. Deretter ble de som dekker R2 kjørt alene, og disse er grønne: treeshot, coast3d, landtest, vectest, dbg23o, heattest, routetest, teleport3d, charttest. **Går ut på tid under SwiftShader uten at en sjekk feiler:** trytest, unittest (`Page.screenshot` over 120 s). kaishot er ustabil (5 OK mot 3 på grunnbygget, kysten ved Bergen, Bodø og Båtsfjord kom ikke inn innen 2 min). sea3d: le-sjekken ved Husøy var testens feil (den ventet ikke på bølgekartet for den nye vindretningen), og det første bølgekartet tar lenger tid etter R2 (10.3). Begge er rettet i testen, og sea3d er grønn etterpå (14 OK, le 0,73 m mot 4,65 m på vindsiden, 2 895 s).

### B1063

Eldre testlogg. Oppfølging skjer i GitHub.

- **Kjøringen 03.11.2026 (havflåten: nota, levering, garnet under vann, juksa; 48 tester med hele kysten):** 40 grønne. Grønne alene etterpå: docktest (96 OK), vectest (16 OK), kinotest (6 OK). Kjent: charttest (fjorden 3,3 s). **Går ut på tid under SwiftShader uten at en sjekk feiler:** tral3d (15 OK før 1 800 s, notdelen grønn), trackfollow (9 OK før 1 800 s), trytest og profshot (`Page.screenshot` over 120 s). Ikke prøvd mot grunnbygget (avbrutt, tok over to timer); bør få lengre frist eller kjøres på maskin med GPU.

### B1067

Eldre testlogg. Oppfølging skjer i GitHub.

- **Krever hele kysten i bygget** (`tools/map/out/game` finnes ikke i testmiljøet): autonavtest (rutene Vannareid–Honningsvåg, Skjervøy–Hammerfest, Tromsø–Vannareid, Havøysund, 8b nærmeste kai ved Vannareid), npctest, havntest, marktest (sjømerkene rundt Tromsø).

### B1068

Eldre testlogg. Oppfølging skjer i GitHub.

- **Ustabile uten frø** (grønne alene samme dag): anchortest (6 av 9 i regresjonen, 9 av 9 alene to ganger), fleet2test («no vessel on land», 16 OK alene), drifttest scenario 6.
  - **Med frø (29.10.2026):** testene kjører nå med `seed=1` (`_env.py`), og anchortest (9 OK), fleet2test (16 OK), drifttest (15 OK), driftsplan2ui (19 OK), turtest (21 OK), selfcrew (18 OK) og driftsplan2test (58 OK) var grønne i én kjøring to om gangen, sammen med boottest og trip2. Én kjøring beviser ikke stabilitet, men det samme kastet kommer nå igjen hver gang, så en rød er en feil og ikke uflaks. Første fulle regresjon med frø sier mer.
  - **maptest er en tidsrace, ikke et kast** (29.10.2026): «the trip ends exactly as the one with every pack at hand» var rød og grønn om hverandre både med og uten frø (seks kjøringer: med `KYST_SEED=0` grønn, rød; med 1 rød, rød, grønn; med 12345 rød). Utfallet er alltid ett av to: 68,4 kg eller 61,69 kg i lasten, og i én kjøring endte klokka på 540 601 i stedet for 540 600, altså ett minutt for mye. Testen bytter `Math.random` bare inne i `step()`, så det er ikke trekkene; det er hvor mange minutter som spilles og når (`tick()` ved siden av `catchUp` mens pakken holdes tilbake). Testen bør stoppe `tick` (eller alt spilles i én `playMinutes`) mens den sammenligner.

### B1071

Eldre testlogg. Oppfølging skjer i GitHub.

- **Røde også på grunnbygget uten Driftsplan 2** (prøvd mot `origin/ccr-5e1ba2f4-pusvyd` bygd for seg, 27.10.2026): sidetab («a tap slides the list off … the map is as wide as the screen»), starttest (`wait_for_function` 25 s), pwatest (service workeren tar over, `packs: 0`). Ikke rørt av Driftsplan 2; må tas for seg.

### B1072

Eldre testlogg. Oppfølging skjer i GitHub.

- **saytest** var rød på bygget med Driftsplan 2 og grønn på grunnbygget én gang: bobla i 3D kommer med neste bilde, som under SwiftShader tar 0,8–6 s. Testen venter nå på bobla (inntil 5 s) i stedet for 800 ms fast, og er grønn to ganger på rad (0efca3c og senere). Om bygget med Driftsplan 2 er tregere i 3D, er ikke målt.

### B1073

Eldre testlogg. Oppfølging skjer i GitHub.

- **anchor3d, anchorlight3d:** `wait_for_function` gikk ut (240 s og 20 s); kjent svake under SwiftShader (se «Ytelse sett i testene» under).

### B1074

Eldre testlogg. Oppfølging skjer i GitHub.

- selltest, hailltest, simday, calib, kvtest, progweek skriver bare tall (ingen feil-linjer, `errors: []`).

E4 (`docs/utviklingsplan.md`) tok de røde testene én om gangen 26.10.2026, i to økter. Åtte av ni er grønne (se «Strøket 26.10.2026»). Det som står igjen:

### B1080

Eldre testlogg. Oppfølging skjer i GitHub.

- ~~**charttest, hele landet (07.11.2026, Ø3a):** «det første bildet (grove fliser) kommer innen 0,6 s på hvert nivå» er rød med hele kysten i bygget, også på arbeidsgrenen før Ø3a: «hele landet» 604 ms stående og 728 ms liggende. Det meste er regellaget: `chartVectors` (`ui/03-map.js`) tegner 22 198 av 55 567 blokker på 10 km som egne 40 × 40-lerreter (rundt 4 × 4 piksler), og `ruLayerBlock` (`core/03e-rules.js`) bygger nøkkelen med `ruZlicKey()` og `ruMD()` for hver blokk; `RU_LAYER` holder bare 400 blokker, så hele landet regnes på nytt over flere malinger. Ø11.6 og Ø10 eide filene mens Ø3a gikk; står i Ø3c (køen, steg 21b). Fjordens tegnetid (linja som sto her, 3,0 s) er rettet, se «Strøket 07.11.2026 (Ø3a …)».~~ **Rettet i Ø3c 09.11.2026:** nøkkelens hale én gang per maling (`ruLayerTail`) og blokkene etter tall; det første bildet liggende 636 → 475 ms, stående 590 → 476 ms, grønn i begge formater (`docs/systemer/kartplotter.md` 5.44b).

### B1085

Eldre testlogg. Oppfølging skjer i GitHub.

- Ikke kjørt i siste regresjon (tidsgrensen): heattest, sea3d, teleport3d, lighttest, kinotest, haultest, potshot, aurorashot, penshot, deckshot, workshot, brotest og tut. De dekker ingen filer som ble endret i D2 og D3.

**Regresjonen 02.11.2026 (butikkgrenen M0–M2 flettet inn i arbeidsgrenen, bare Senja i bygget):** 136 av 173 rakk å gå før tidsgrensen på 7000 s; 35 3D-tester ble ikke kjørt (anchor3d til brotest). 116 grønne. Ingen rød kom av flettingen; de som var nye i lista, ble kjørt på grunnbygget (arbeidsgrenen på 6721a17) og var røde der også:

### B1088

Eldre testlogg. Oppfølging skjer i GitHub.

- **Røde også på grunnbygget:** dyntest (ringnot38: taktisk diameter og stopplengde; fortsatt rød 03.11.2026, også før H1b R1. Trolig fordi `dynPar` regner skyvet av effekten alene, mens forbildet har en stor, langsom propell (749 kW ved rundt 200 o/min) og to tunnelthrustere, som gir mye mer skyv bakover og i svingen. Tas når ringnotbåten blir spillbar i H6. Med F5s skrogfartskneik 09.11.2026 er stoppveien 18,0 L mot grensen 15 for havfartøyene, før 15,0 mot 12), quotatest (kvotesamarbeidet: eieren får ikke betalt, `paid: False`), treeshot (trærne og programmet deres kommer ikke inn, `n: 0`), shot23 (`#modeBtn` er ikke synlig; testen står ikke i noen liste i `run.py` og er trolig utdatert).

### B1089

Eldre testlogg. Oppfølging skjer i GitHub.

- **Krever hele kysten** (som før): autonavtest, npctest, havntest, marktest, og nå også havnshot (strendene ved Bergen, `tiles: 0`) og lifeshot (Bodø om natta, røyk i Hammerfest).

### B1090

Eldre testlogg. Oppfølging skjer i GitHub.

- **Varierer mellom kjøringer også med frø:** (drifttest er tatt ut i Ø12 C 08.11.2026, så punktet gjelder ikke lenger for den) drifttest scenario 6 («a long trip rests aboard away from home») var rød to ganger og grønn to ganger på samme bygg med `seed=1`, og `rep2` er 4 eller 5 også på grunnbygget. Altså tid, ikke kast; testen bør spille minuttene uten `tick` ved siden av (som maptest). `gfxtest` (05.11.2026, PR #42): «a camera that is not a number is sent once …» var rød én gang med skumrettingen og grønn i neste kjøring av samme bygg. Meldingen kom etter 0,5 s når den var grønn, men var ikke kommet innen 30 s da den var rød, selv om den var sendt da testen sluttet. PR-økta så det samme (`k` 3 mot 1). Testen bør vente på meldingen etter at kameraet er satt tilbake, eller sette NaN på nytt hvert bilde til meldingen kommer.

### B1091

Eldre testlogg. Oppfølging skjer i GitHub.

- docktest: «Ta opp er grått … 50 m fra blåsa» var rød på flettebygget også alene, fordi testen la blåsa 2 km øst for båten, og uten besøket på Service-siden (M2) gikk klokka og tidevannet annerledes, så punktet 50 m utenfor ble for grunt. Rettet i testen 02.11.2026 (M3): blåsa legges der det er minst 10 m både ved blåsa, på stubben og 50 m utenfor; grønn alene med 96 OK. sidetab, pwatest, maptest som før.

### B1092

Eldre testlogg. Oppfølging skjer i GitHub.

- Kjørt for seg etterpå fordi de dekker butikkene: tut (28 OK, `"tut": 0`), heattest (66 OK), dbg23o (stille).

### B1101

Allerede strøket i kilden

- ~~**`lanterntest` og `anchorlight3d` står ikke i `COVER` for filene Ø11.2 endret (06.11.2026):**~~ rettet i Ø11.3 07.11.2026 (se «Strøket 07.11.2026 (Ø11.3 …)»).

### B1114

Testen venter nå på flåten etter innlasting.

- **fleet2test ventet fast 1,8 s etter reload** og ble rød da oppstarten ble tregere (lasteskjermen); venter nå på `S.fleet` (02.11.2026).

### B1130

Allerede strøket i kilden

- ~~Rederilogoen vises ikke på skroget til kystnotbåten 38,55 m~~ (07.11.2026, uten å endre modellen): logoen står på det blå båndet midtskips, på hver side der det ikke er koøyer eller utløp; se «Strøket 07.11.2026 (rederilogoen på ringnotbåten)».

### B1131

Allerede strøket i kilden

- ~~Ønskenummer i registreringsmerket sluttet å virke etter ti numre, og et nummer en annen hadde, ble avvist først etter betalingen~~ (07.11.2026): Jonas valgte at to spillere, og to egne båter, kan ha samme nummer («det er jo egentlig bare kosmetisk»), så spillet spør ikke serveren lenger, og begge feilene er borte. Bare en ekte båts nummer avvises. Nummeret spillet gir, trekkes nå tilfeldig blant 100–999 («etterstrebe å skape variasjon»); før fikk alle med samme hjemhavn, båttype og navn samme merke (`baater.md`, registreringsmerket). Migreringen med `reg_check` fra samme dag ble aldri kjørt og er tatt ut av repoet. `tests/regnrtest.py`, `tests/unit/regmerke.test.mjs`.

### B1132

Allerede strøket i kilden

- ~~Innbytte med kvote i lukket gruppe ga ikke rettigheten tilbake til registeret~~ (07.11.2026 fra 01:13 til neste utrulling, rettet samme natt): ønskenummerets `regFree` i `ui/10j-paint.js` (b8aaaa50) tok plassen til `regFree` i `core/03d-quota.js`, fordi kjernen og UI-et deler skript. Ingen skade: `reg_held` var tom i produksjonen (sjekket 07.11.2026), så ingen spiller holdt en rettighet som kunne bli stående. `tests/unit/navneklash.test.mjs` passer nå på at ingen to navn er like.

### B1137

Allerede strøket i kilden

- ~~Haill lover «alt redskapet ditt fanger dobbelt så mye», men garn og line fylles opp~~: Jonas valgte mer plass i redskapet; `haillCap` (`haill-pub-og-bonus.md` 5.10), `tests/haillplass.py`. Juksa alene: se under.

### B1138

Allerede strøket i kilden

- ~~Glidebryteren for farten på full fart som standard~~: «Full fart» følger toppfarten, også driftsplanene (`fysikk-og-styring.md` 5.58).

### B1139

Allerede strøket i kilden

- ~~Skippertak virket ikke på driftsplanene~~ (plan2 fra 27.10): Jonas valgte «Døgnet rundt»; `haill-pub-og-bonus.md` 5.40, `tests/skipdrift.py`. Kjent: når ankeret drar, får mannskapet +6 slitasje og du −3 energi også med drikken (`06e-anchor.js:161`), nullstilt innen timen.

### B1140

Allerede strøket i kilden

- ~~`shopClaim` markerte også tildelinger klienten ikke kjenner, som levert~~ (07.11.2026): de blir liggende på serveren til spillet kjenner dem.

### B1141

Allerede strøket i kilden

- ~~En ny trim slettet resttida på den som gikk, uten advarsel~~ (07.11.2026): samme type legger til, en annen spør først.

### B1142

Allerede strøket i kilden

- ~~Kjøpsbekreftelsen var bare en kort melding~~ (07.11.2026): vindu fra Det Store Blå og en melding i Meldinger (`haill-pub-og-bonus.md` 5.40).

### B1143

Allerede strøket i kilden

- ~~`BOAT.cruise` finnes ikke~~ (07.11.2026): «Kjør opp til blåsa» går som andre ruter (full fart om ikke glidebryteren sier mindre). Vinduet for tidevannet og isen langs ruta regnes fortsatt ved 6 kn, nå med vilje (`LEIA_KN` i `11-route.js`): med båtens marsjfart ble vinduet kortere og ruta under Gisundbrua gikk nærmere skjærene (`obstest`).

### B1144

Allerede strøket i kilden

- ~~Skippertak og trim ble spist av tid som spilles inn~~ (07.11.2026): et kjøp levert mens tid fra et lukket spill eller en sovende fane ennå spilles inn (en kartpakke som kommer sent, en fane som våkner), regnet fra den gamle spilltida; lukket 24 t mistet hele Skippertak (48 t) og turbotrim (72 t). Nå fra verdensklokka (`boostT` i `01-world.js`; også haill som slås på). `tests/boostklokke.py`.

### B1145

Allerede strøket i kilden

- ~~«Verftet ferdig nå» kunne ta betalt for ingenting~~ (07.11.2026): kortet vises bare med minst 30 spillminutter igjen (`YARD_NOW_MIN`), og et kjøp som ikke fant noe å gjøre ferdig, blir en kreditt som gjør neste verftsjobb ferdig (`S.yardCredit`). Teksten sier «verftsjobbene», ikke «alle jobbene» (utstyrsbutikkens og mannskapets går som før).

### B1146

Allerede strøket i kilden

- ~~Husflagget prøvd med rederilogoen gikk tapt ved betalingen~~, og ~~et design ble lagt på båten du er om bord i, ikke den det ble prøvd på~~ (07.11.2026, `10j-paint.js`, `10i-shop.js`).

### B1147

Allerede strøket i kilden

- ~~Haill på juksa alene~~: målt, fangsten per juksetime ×1,95 og ×2,80; resten er sløyingen (mannskapets), ingen endring (`haill-pub-og-bonus.md` 5.10).

## Strøket 29.12.2026 (steg 308, Jonas' økt, gren `claude/pensive-sagan-wdhb2j`)

- **OB13 kyst21: «Antatt (C)» om akterdekket og garnkarene, og de skjeve normalene i `qa/flatnorm.py`** (11.11.2026). Modellen er bygd på nytt etter foto av båten Jonas viste (`docs/skipsmodeller/kyst21-grunnlag.md` kap. 13). Plassen til garnet akter er fortsatt spillets valg, og grunnen står i 13.3. `flatnorm.py` er kjørt på det nye skriptet.

## Strøket 25.12.2026 (Jonas' økt, #904, gren `claude/modest-cori-5rq70k`)

- **`driftsplan2test` S9 ustabil** (siden 05.11.2026; V4 A i `docs/planer/fangst-lik.md`). Hvert løp starter nå fra samme lagring og samme tallrekke, og S9 ga 1 814 kg både åpent og lukket fem ganger på rad på samme bygg. S2 i samme test og S21 ble rettet samtidig («Fjerde runde» i `docs/planer/balanse-redskap.md`).

## Strøket 23.12.2026 (steg 32a, Jonas' økt, gren `claude/busy-albattani-u9qe8r`)

- **`havtur` søvnen på autolinerturen** (rød siden 07.11.2026, kronisk i regresjonen). Meldingen «Båten ligger og driver» kom fra seilasene alene før autolinerturen, og testen leste de to siste søvnmeldingene i hele loggen. Nå tas de gamle bort ved kjøpet, og alle søvnmeldingene på turen leses. Klokka settes tilbake mellom delene, så timen kan ikke skille dem. 117 OK.

## Strøket 22.12.2026 (steg 293, gren `codex/spilltest-293`, 9cf0458e2, #959)

- **Første tur på telefon stående, «Kast loss» under skjermen** (U2-9, 10.11.2026, `docs/planer/ui-2/kartlegging.md` 7.4). Rutepanelet åpnes ved begge avgangene. Ved 390 × 844 kom ringen innenfor skjermen på både ut- og hjemturen. Trykk på den markerte knappen startet seilasen begge ganger i Chromium. Også prøvd med skjermrotasjon og på nettbrettbredder.

## Strøket 22.12.2026 (Jonas' økt, gren `claude/serene-goldberg-0yyn7f`; «Ja, slipp rettingen for været for seg selv»)

- **To båter i flåten som snudde for været i samme minutt, delte ett søk etter ly** (funnet i steg 143, tatt ut av #800 og sluppet for seg selv). Bare den siste fikk rute til kai; den første ble liggende i sjøen uten. Nå har hver båt sitt eget søk (`SHELTER.run` i `core/06-services.js`, `shelterBusy` og `drWaiting` i `06d-plan-felles.js`, `sosAnswer` i `14b-sikkerhet.js`). `tests/unit/lyflagg.test.mjs`: tre av de nye sjekkene røde med koden fra før. Prøvd i spillet med det ekte veisøket ved Egersund, Ålesund og Båtsfjord: uten rettingen lå den ene igjen alle tre stedene, med den kom begge til kai.

## Strøket 14.12.2026 (steg 234, Jonas' økt, gren `ccr-5e1ba2f4-pusvyd`)

- **`tut` rød på «kaia sier hva sløying om bord gir ved første levering»** (fra regresjonen 19.11.2026, 7 røde av 51). Kaia snakket, men 900 ms etter salget, inn i `PSAYLOG`, som bare ligger i minnet; testen laster siden på nytt på sluttseddelen og leste lista etterpå (sett rød tre ganger liggende i steg 234, også på bygget fra før, `a9c35af`; loggen hadde «Åse på mottaket: «Den her sløye vi for dæ i dag …»»). Rettet i testen: det som er sagt, tas vare på før omlastingen. Spillet var riktig.

## Strøket 05.12.2026 (steg 161, Jonas' økt, gren `ccr-5e1ba2f4-pusvyd`)

- **Vederlaget for inndratt fangst lønnet seg mer enn lovlig fiske** (funnet 27.11.2026, steg 154). Rettet med V1 av `docs/planer/vederlag-tilsiktet.md`: fangst over kvoten som var tilsiktet (kvoten full og arten minst 50 % av fisken der redskapet ble satt eller juksa gikk), inndras uten vederlag, også på driftsplan; bare det som ikke var tilsiktet, gir 20 %. Makrell over kvoten gir ikke vederlag lenger (§ 3 tredje ledd). Står i «Vederlaget bare for det som ikke var tilsiktet» i `docs/systemer/kvoter-og-regler.md`. Varslene i klartekst før fangsten er V2 (steg 162), målingen i admin V3 (steg 163). Opprinnelig punkt:
  **Vederlaget for inndratt fangst lønner seg mer enn lovlig fiske (funnet 27.11.2026, steg 154; `CONF_PAY` i `core/03l-room.js`, `sell` i `ui/08-actions.js`, `fine:0`).** Spillet betaler 20 % av verdien av alt som inndras, uten tak og uten bot. Én konto fisket med en 21-meter uten hjemmel og fikk 5,38 mill. kr i vederlag for 26,9 mill. kr inndratt på de siste 60 sluttsedlene (250 tonn inndratt på båten i år; serverens landinger viser rundt 618 av 748 tonn levert til under halv pris). Flere har det i mindre skala (15 til 59 tonn). Det er ikke juks i lagringen, men en strategi reglene tillater. Jonas valgte anbefalingen på V-A, V-B og V-C 29.11.2026. **Åpent fordi:** annen økt: stegene 161 til 163 i køen bygger planen `docs/planer/vederlag-tilsiktet.md` (27.11.2026). § 3 i forskriften er lest i Lovdata (vederlag bare når merfangsten «ikkje var tilsikta»); regelen som foreslås, leser kvoten og artsblandingen ekkoloddet måler på stedet, etter Jonas' spørsmål samme dag. Lukkes av fasene V1 til V3.

## Strøket 30.11.2026 (steg 159, Jonas' økt, gren `ccr-a5594d95-86ut9u`, 90df40e)

- **En falsk landing telte i prisene på mottakene også fra en merket konto** (`world_get`, `mkt`; kjent fra HS5). Jonas 29.11.2026: «Merkede kontoer ute av prisene». Med bryteren på teller ikke en merket kontos landinger i prisene, og ikke fangsten i cellene; sluppet 30.11.2026.
- **Havbåtene sto med høyst 60 tonn av en rad på topplista.** Jonas: «Taket følger båten nå». `land_capp` og `landings.kgc`; Norges beste, totalen og gjesteflettingen følger båten.

## Strøket 29.11.2026 (steg 158, Jonas' økt, gren `ccr-a5594d95-86ut9u`)

- **HS5b ventet på fletting og på at de tolv feilmerkene ble fjernet** (steg 154). PR #238 ble flettet 27.11.2026 og kom i produksjon 28.11.2026. De 13 åpne merkene (alle fra regelen før HS5b) ble fjernet 29.11.2026 med tellerne sine, og bryteren «Ute av topplistene» ble slått på, etter Jonas' «Fjern og slå på».

## Strøket 27.11.2026 (steg 155, Jonas' økt, gren `ccr-26223d0c-yhvnxv`)

- **Oppdragene betalte etter båtens kapasitet, uansett last** (funnet 27.11.2026 i steg 154: en 21-meter fikk 908 600 og 787 800 kr for fraktoppdrag, det siste 400 kg tomme fiskekasser). Jonas valgte «Frakt betaler etter lasten»: `turFraktPay` og `turTowHold` i `core/09g-turer.js`, to større varer i `TUR_GOODS` for båter på 11 m og over, båtene under 11 m unntatt, og tavla omprises ved oppdatering (`turReprice`). Den uavhengige kontrollen fant at første utgave ikke regnet med verftets større lasterom; rettet i samme steg. `tests/unit/fraktpris.test.mjs`. Foto og ekkolinje følger fortsatt båtens egen kurve; det står som eget valg i backloggen.

## Strøket 16.11.2026 (steg 132, Jonas' økt, gren `claude/blissful-cannon-ctb8e9`)

- **`havplantest` «the hold at 95 %»** (rød siden 07.11.2026, i regresjonen 11., 13., 14. og 15.11.2026): meldingen om å trekke lenkene inn på magasinene kom bare når lasten passerte 95 % midt i en tur. Nå sier `plan2NewDay` den også når lasten er full når dagen legges, én gang per full last (`o.fullSaid`, `core/06h-plan2-engine.js`). Grønn i steg 132.
- **`havplantest`, stikkprøven Egersund** (rød 06.11.2026, «Fant ingen vei mellom Egersund og felt 1»): grønn i steg 132 (del 7 og del 11 med ringen og søket fra Egersund).

## Strøket 16.11.2026 (steg 131, Jonas' økt, gren `claude/blissful-cannon-ctb8e9`)

- **Slippjobben og Ubuntus pakkespeil** (fra steg 102): `autonav.yml`, `ferje.yml`, `fly.yml` og `autofix.yml` bruker Playwright 1.63.0 og går videre når systempakkene ikke kommer, som `deploy.yml`. «Autonav langs hele kysten» stoppet 16.11.2026 fordi `ubuntu-latest` ble Ubuntu 26.04, som Playwright 1.56 ikke støtter.
- **`csptest` og `docktest`** (røde på arbeidsgrenen 16.11.2026): `csptest` leste kanalen fra en kommentar i `vessel3d.js`; `docktest` kjente ikke Profil-appen og at alle apper står på telefonen fra start (`APPS_ALL`).

## Strøket 15.11.2026 (testeffektiviseringen, gren `claude/test-effektivisering`)

Testskriptene utenfor listene er gått gjennom (Jonas valgte «Alt, også reglene» 15.11.2026): `shot2`–`shot51`, `shore_*.py`, `dbg23`, `animshot_o`, `fleet2`, `fleetcheck`, `misstest` og `progtest` er slettet; `kartkorridortest` og `legmemotest` står i `LITE`; resten er verktøy som kjøres for hånd og står i `HAND` i `tests/run.py`, så `python3 tests/run.py utenfor` er tom.

- **Rundt hundre testskript står utenfor listene i `run.py`** (Ø2 05.11.2026): `shot.py`, `shot2`–`shot51`, `shore_*.py`, `*shot.py` for enkeltbåter (`hs11shot`, `ky15shot`, `r38shot` …), `animshot`, `fasit`, `misstest`, `motiontest`, `progtest`, `leiaprobe` og flere, og de kjøres aldri. De fleste er engangsbilder fra da en modell eller kysten ble laget. `shot23.py` var utdatert (`#modeBtn`, salg i telefonen) og er slettet. Forslag: gå gjennom resten i én økt, ta ut det som ikke kjøres mot dagens spill, og legg det som skal bli, i `D3` eller `LITE`. Lista: `python3 tests/run.py utenfor` (`tutcoast` står utenfor med vilje).

## Strøket 13.11.2026 (kaiene ut av de lukkede bassengene, gren `ccr-432150cd-kkjoez`)

Ingen havn er forseglet lenger (`tools/steder/lukkflytt.py`, `tests/lukket.py`), så oppstartens sjekk møter ikke fyllingen.

- **Oppstartens sjekk av planen kjenner ikke de forseglede havnenes fylling** (`ui/11-boot.js`, `badPlan` med `legClear`): en plan som går ut over fyllingen i Ålesund, Fosnavåg, Laukvik eller Vengsøy kan bli strøket og båten flyttet til nærmeste havn ved oppstart. Ikke sett i testen (en avgang lagret og startet på nytt i Ålesund beholdt planen, trolig fordi kartet ikke var inne da sjekken gikk), derfor ikke endret; `quayLandLeg` er det som trengs der.

## Strøket 13.11.2026 (steg 36 Ø15 N7, gren `ccr-013bxxid-n7rest`, commit cdc23e9)

- ~~**Kaia bygd ut over en annen båtplass i kystflåtens havner (funnet i steg 36 Ø15 N7, andre økt, 13.11.2026, Jonas' økt, grenen `ccr-013bxxid-n7rest`).** Sett to steder: i havna på kartflis 25:2 ved Vardø (70°51,46′N 29°05,47′Ø, havn 0) ligger tre båtplasser 12–25 m fra hverandre utenfor samme strandkai (slag 3, 140 m lang), og betongkaia som bygges ut til de ytre båtene (`quayOut`, 4.16b-K), tegnes over den indre: snurrevadbåten på plass `c25:2.0.1` står inne i kaidekket med bare styrhuset og galgen over (bildet var `tests/out/npc3d_snurrevad_kai_dag_liggende.png` før testen valgte en annen havn). Det gjelder modellen uansett (spillerens sjark lå der før), og plassene deler dessuten id (åtte båter på `c25:2.0.2`, «shared» i `flaate.json`), så båter i havn kan ligge oppå hverandre; og ved 60°01′N 5°04′Ø (sør for Bergen) sto en notbåt oppå kaidekket (kontrollen 13.11.2026, bildet `npc3d_not_kai_dag_liggende.png` fra en kjøring før testen hoppet over slike havner). `npcshot` hopper nå over plasser med en annen plass innen 30 m, så den viser ikke feilen. **Åpent fordi:** Jonas: startmeldingen for steg 36 sier «Hold deg unna … `core/`», og rettingen er i `core/07-harbours.js` (`npcBerths`, `quayOut`: kaia som hinder for båtene som legges etter, som `placed` i `moorHarbour`) og `tools/map/npc.py`; ingen annen økt eier filene nå. Lukkes når Jonas sier hvilket steg tar det (eller lar dette steget røre `core/07-harbours.js`). Samme grunn for én linje i `core/05-vessels.js`: kystflåtens oppføring i `npcStates` bør ta med `gear` (båten `bt` har det), så 3D-visningen ikke må slå det opp etter id-en (`npcGear`, 4.18c-2) og to båter med samme plass og lengde får hvert sitt redskap. Lukkes når et steg på kaiene (4.16b-K) har rettet det og `tests/kaishot.py` viser Vardø-havna uten båt under kaidekket.~~ **Rettet 13.11.2026** (Jonas: «vi kan ikke ha det sånn at det er kaier på innsiden av andre kaier»): `quayClear` i `moorHarbour` (`core/05-vessels.js`), og `mainGear` i kystflåtens oppføring i `npcStates`; `tests/kaiover.py` rød før og grønn etter, `tests/unit/kaiover.test.mjs`.

## Strøket 12.11.2026 (steg 45b, lærlingen om bord, gren `plan/2026-11-12-45b`, PR #72)

- ~~**Oppdrag 2**~~ (`docs/planer/oppdrag-2.md`, gren `claude/quest-mechanics-engagement-u12mlw` slått inn i `ccr-5e1ba2f4-pusvyd`, 30.–31.10.2026; Jonas: «Gjør det du mener er riktig for spillet»): gjort F1 (lagets felles uke), L1–L2 (leteoppdrag og det som ble funnet), K1 (kjedene), V1 (Kystvakta om bord, `core/09j-kystvakt.js`), F2 (lagets oppslagstavle), F3 (bygdekampen), K2 Kystkartet (kartet og trinnene, 03.11.2026) og U1 Ukas fangst (søndagskortet og pushen søndag kveld, 03.11.2026; migreringen `20261103120000_push_ukas.sql` er kjørt 03.11.2026). De fire migreringene fra 30.10 (`lag_goal`, `news_kv`, `lag_board`, `bygde`) er kjørt (sjekket i databasen 02.11.2026). Mannskapets ærender bygd 12.11.2026 (steg 45a, PR #71; 5.6 «Ærendene» i `docs/systemer/folk-om-bord.md`). Lærlingen bygd 12.11.2026 (steg 45b, PR #72; 5.6 «Lærlingen» i `docs/systemer/folk-om-bord.md`): hele planen er bygd. Måles: `kv_check` (hyppigheten 50 %/25 % per uke), `lag_post`, `lag_goal_hit`, `tur_lete`/`tur_chain`, `crew_errand` (spurt, ja, nei, gjort, løpt ut), `crew_laer` (mønstret, spurt, svart riktig og galt, løpt ut, egen båt).

## Strøket 12.11.2026 (steg 55, OPP3: propellen på verftet, gren `ccr-013bxxie-opp3`, rullet ut i `bf058fb7`)

Fra punktet om OPP2 i `docs/BACKLOG.md`:

- ~~«Båten og utstyret» viste ikke OPP2s trinn~~ (lukket i OPP3, 12.11.2026: én linje per trinnvare med `tierLad` og gevinsten fra `icTierLine`; linesetteren og garnrenna som før med `oneLad`).
- ~~Juksamaskinens pris på siden og i Neste mål~~ (lukket i OPP3, 12.11.2026: siden, Neste mål og bekreftelsen i handlingen `equip` bruker `equipKr`, prisen butikken tar).
- ~~Avbestilt montering betalte tilbake `EQUIP[j.k].price`~~ (lukket i OPP3, 12.11.2026: `jobx` betaler `j.kr` for montering og propell).

## Strøket 12.11.2026 (steg 107, «feil side av staken», gren `ccr-013bxxie-s107`)

- **Varselet for lateralmerkene og stakene (fra Ø13 K3, steg 33d, 12.11.2026, grenen `claude/k3-sjomerker-33d`; 9.2 og 9.3 i `docs/systemer/sjofart-og-lover.md`).** «Feil side av merket» gjelder bare kardinalmerkene. **Merkeretningen for lateralmerkene kan ikke hentes:** OpenStreetMap har den ikke per merke, leinettet har ingen retning, og Kystverkets navigasjonsinstallasjoner (WFS, NLOD 2.0, lagene `Fast_sjømerke` og `Flytende_merke`, feltene lest 12.11.2026) har ingen retning per lateralmerke, bare `toppmerke_retning` (viseren). Kystverkets «Referanseruter for navigasjon» (Geonorge `25b83fc1-…`, åpne data, API på `kystverket.avadaptive.no`) er ikke prøvd og kan gi leias retning. **Det som finnes:** viseren på 6 905 staker i `sjomerker-8` (femte felt, sann peiling mot seilbart farvann), som et varsel «feil side av staken» kan bygge på med samme regel som kardinalmerkene. Ikke bygd (startmeldingen: «ikke bygg varselet her»). Jonas 12.11.2026: «A: Nytt steg (Recommended)». **Åpent fordi:** annen økt: steg 107 etter lanseringslinja (hel startmelding i `start/107.md`) bygger varselet for stakene og slår opp referanserutene for lateralmerkene; lukkes av den. **Lukket 12.11.2026 i steg 107:** varselet for stakene ble bygd og tatt ut igjen samme dag; Jonas: «Nei, det skal ikke komme noe varsel om man går på feil side av staken.» Autonav endres ikke: «Nå lenge ruten autonav lager er trygg og tilpasset båtens størrelse, dypgående og andre relevante faktorer kan båten gå på hvilken som helst side av merker og staker.» Dobbel viser finnes ikke i kilden, og referanserutene gir ikke merkeretningen (9.2 i `docs/systemer/sjofart-og-lover.md`).

## Strøket 12.11.2026 (steg 33d, Ø13 K3: sjømerkene mot IALA region A, gren `claude/k3-sjomerker-33d`)

- ~~**Sjømerkene mot IALA region A (tabellen i 9.3).** **Åpent fordi:** annen økt: Ø13 K3, steg 33d, eier `tools/map/sjomerker.py` og `markInto`; lukkes av den (hel startmelding i `start/33d.md`). kardinalmerkene tegnes alle som sørmerket i 3D (svart nederst, gult øverst) og uten toppmerker, og som en gul prikk uten kvadrant i kartet; 696 bøyer for isolert fare, trygt farvann og spesialmerke tegnes røde som babord; 2 075 lateralstaker med indirekte belysning får en gul lyssektor (flomlyset lest som lys); lateralmerkene har ingen toppmerker; 21 lateralstaker uten kategori tegnes røde. Lateralfargene og lysene (rødt babord, grønt styrbord) og kardinalmerkenes hvite lys med riktig rytme stemmer.~~ Rettet i steg 33d 12.11.2026 (`sjomerker-8`, `markInto`, `markSvg`; tallene før og etter i 9.3 i `sjofart-og-lover.md`; `marktest`).
## Strøket 12.11.2026 (steg 105, HO2 hopp over ruta, lukkerunden; gren `ccr-e7efd74c-rioki0`)

Verftet nærmest Båtsfjord (`sv1305146_156500`, uten poststed i Kartverkets adresseregister) heter nå «Båtsfjord verft»: et sted uten poststed får navn etter nærmeste mottak (`core/06c-steder.js` `nearTown`), og `src/data/port-regions.json` er skrevet på nytt av `KYST_WRITE=1 node tests/unit/run.mjs regions`. Testen er `tests/unit/stedsnavn.test.mjs` (sett rød før rettingen). De tre punktene som sto:

- ~~**Verftet nærmest Båtsfjord heter «Verft verft»:** raden (1305,146, 156,5) i `src/data/steder.json` er den eneste av 194 uten stedsnavn, og `06c-steder.js` setter da «Verft» + «verft». Rettes i rørledningen for stedene (`docs/systemer/datarorledninger.md`), ikke for hånd.~~
- ~~**Funnet:** verftet ved 70,52° N 30,05° Ø (nærmest Båtsfjord) heter «Verft verft» i spillet (stedet har intet navn); ikke undersøkt.~~
- ~~**Funnet i stikkprøven 07.11.2026:** verftet nærmest Båtsfjord (9,3 nm, id `sv1305146_156500`) heter «Verft verft»: stedet mangler poststed i `src/data/steder.json`, og `core/06c-steder.js` setter da «Verft» foran. Bodø har verft (0,9 nm fra mottaket), men nærmeste utstyrsbutikk er Givær, 15,1 nm. Ikke rettet (data, `tools/steder/`).~~

## Strøket 12.11.2026 (engangsrunden mot testutgaven, gren `ccr-a2be6984-8sygjs`)

- ~~**`fleet2test` (to linjer) og `vesseltest` (trim på skiffen) er røde på arbeidsgrenens bygg også** (kjørt mot `origin/ccr-5e1ba2f4-pusvyd` 11.11.2026), ikke av KM4: `fleet2test` «both vessels went out, at the same time» og «quotas kept apart» har vært røde de fem siste kjøringene i `tests/historikk.tsv`; `vesseltest` venter at skiffen ikke tar trim, og trim virker på alle båter fra 11.11.2026.~~ Grønne igjen: begge ble rettet i steg 18b (`3b52223+` i `tests/historikk.tsv`), og 12.11.2026 var `fleet2test` 16 OK og `vesseltest` 37 OK mot testutgaven (versjon `97b13cec726d`; «Engangsrunden mot testutgaven» i `docs/systemer/testing.md`).

## Strøket 12.11.2026 (steg 28, Ø5 rest a: M5-resten og M9-resten, gren `ccr-5e1ba2f4-pusvyd`, b5138622; kortet i PR #68)

- ~~**M9 står igjen** (03.11.2026): hjemhavn per fylke i mediekortet (nå per landsdel), og bilder av formatene i mediekortet (tas nå for hånd fra demobygget).~~ Gjort i steg 28 12.11.2026 (fylkene fra Kartverket, `tools/regions/fylke.py`; bildene av `tests/mediekortshot.py`; «M9-resten» i `docs/systemer/handel-og-steder.md`).
- ~~**M5 står igjen** (02.11.2026): navnet malt og flagget heist i selve 3D-modellen (nå et kort over bildet).~~ Gjort i steg 28 12.11.2026 («M5-resten» i `docs/systemer/handel-og-steder.md`; `ui/10q-buymoment.js` som PR til Jonas).

## Strøket 12.11.2026 (steg 18b, Ø12 D, gren `ccr-013bxxid-18b`)

Videresendingene og `DRIFT2` ute i 1b8a63d (kallene går rett til `plan2Step`, `plan2Landed`, `plan2Wx`; `opsSkipper` heter `actingSkipper` i `13-work.js`; `driftStock` borte); garnplanen med deg alene venter i havna (12403bb); den svelgede linja i `plan2Ops` (fd323cd); havbåten hjem til ankers prøvd (f923c4c); bøtingen til ankers: `plan2Go` venter på jobben (12403bb); garnsjekken stopper ikke hjemturen (funnet av `/kontroll`, b16b070); `driftsplan2test` S1 og S5 tåler en tapt line (0c95442) og S9 sammenligner redskapet innenfor fem minutter som stegene (018c9ab; rød også på arbeidsgrenens bygg før); `fleet2test` har et oppsett som stemmer (3cc10c6). Se «Ø12 D» i `docs/systemer/driftsplan.md`.

- **Ø12 C (ryddingen av den gamle driftsplanen), det som står igjen** (rullet ut 08.11.2026 i a068f169; punktene 1–3 er steg 18b i `docs/planer/koen.md`; gren `ccr-864d9913-u29rne`; «Ø12 C: ryddingen» i `docs/systemer/driftsplan.md`). Filene var eid av andre økter den dagen:
  - **Fem videresendinger i `core/06d-plan-felles.js`** gjøres om til rene kall og tas ut: `opsStep` → `plan2Step`, `opsLanded` → `plan2Landed` og `driftWx` → `plan2Wx` i `05-vessels.js`; `opsSkipper` i `03-simulation.js`, `13-work.js` og `phone/11-rederi.js`; `driftStock` i `10-gear.js` og `06-services.js` (svarer alltid alt).
  - **`DRIFT2`** tas ut av `06g-plan2.js` (`let DRIFT2 = true`, `plan2Ops` sin `if (!DRIFT2)`) og `05-vessels.js` (`!port.rorbu || DRIFT2` i `dock`), og av `tests/unit/havplan.test.mjs`.
  - **Kommentarer som nevner `06d-drift.js`** i `05-vessels.js` (linje 756, 1139), `10-gear.js` (644), `13-work.js` (48, 54) og `06g-plan2.js` (7, 9, 112, 312).
  - **Funnet: en garnplan med én om bord går ut og får ikke trukket** (`geartest`, sjark, du alene): v4-planen sier «Gikk ut på driftsplanen», så «Kunne ikke trekke redskapet: Garn krever minst to om bord». Den gamle planen gikk ikke ut (`opsGearNeeds`). `plan2Check` stopper bare når båten ikke har plass til to (`crewMax < 1`); den burde også advare eller vente når det er færre enn to om bord (`handsAboard`). `06g-plan2.js` `plan2Check` eller `06h-plan2-engine.js`.
  - **Antatt: bøtingen av garn på en v4-plan** (`10b-gearcare.js`): mannskapet bøter ikke et garn ute når planen går (`S.plan.ops`), men mens båten hviler til ankers på en flerdøgnstur, er `S.plan` ikke planens, og et garn planen skal sette, kan tas av båten. Slik var det også før ryddingen (den gamle `driftOps()` ga aldri en v4-plan). Ikke prøvd.
  - **`driftsplan2test` S1 med motoren ustabil:** rød én gang av tre på samme bygg 08.11.2026 («the line is set on both fields and hauled after 6-7.5 h each day» og «home at Finnsnes each day»), grønn de to andre; S1 kjøres i åpen modus med pauser til siden. Ikke undersøkt.
  - **«Til ankers nær havna» for båtene fra 24 m** (`o.anchor`, `homeA`): Drift-siden lar en havbåt velge det, men havbåtene går bare døgndrift og kommer hjem bare ved turens slutt; om `homeA` da brukes, er ikke prøvd (`anchortest` del 3 prøvde det på den gamle planen og er tatt ut).
- **`driftsplan2test` S1 og S5 tåler ikke en line som går tapt i været** (07.11.2026): én av tre kjøringer på det flettede treet i Ø12 mistet en line kl. 08:00 dag 1 (`gearHour`, sjøen over 2,5 m), og S1 («satt og trukket på begge felt hver dag», «hjem hver dag») og S5 ble røde; de to andre kjøringene var grønne (62 OK alene). De åpne kjøringene trekker med de ekte tilfeldighetstallene mellom bildene, så samme frø gir ikke alltid samme vær for redskapet. S3 tåler det siden Ø12 (en tapt lenke telles); S1 og S5 kan gjøres likedan. S9 (2 %-grensen) var rød like over grensen tre ganger i Ø12 (2,2, 2,4 og 2,5 %), også på arbeidsgrenens bygg.
- **`fleet2test` rød på arbeidsgrenens bygg** (sett i KM3 10.11.2026, steg 62: «both vessels went out, at the same time» og «quotas kept apart»; snekka med Driftsplan 2 går aldri ut på en uke, og trebåten gjør én tur). Rød også med `KYST_DIST=dist-base` bygd fra `origin/ccr-5e1ba2f4-pusvyd` (686a658 og senere), så den er ikke KM3s; sist grønn i historikken 08.11.2026. Ikke undersøkt videre (Driftsplan 2 eller noe som holder båtene i havn).

## Strøket 12.11.2026 (TB1, sammenstøtet med tråleren under Autonav, gren `ccr-5e1ba2f4-pusvyd`)

- **Sammenstøt med en tråler under Autonav (tilbakemelding #1 fra testutgaven, 11.11.2026):** spilt av med hele kysten ved 69,545 N 18,642 Ø på verdens klokke (t 317277): «Bankhavet» (bunntråler, 60 m, 12 knop på vei inn). NPC-en og Autonav gikk tilbake til kursen så snart TCPA var null sett midt i svingen, og svingte tilbake mot den andre (35–84 m); Autonav begynte for sent mot et raskt skip. Rettet med `sjvBackClear` (regel 8 d), `sjvLead` (8 a) og avslakking når avviket ikke holder (8 e); `colregtest` har møtet. Kap. 5.10 i `docs/systemer/sjofart-og-lover.md`.
## Strøket 11.11.2026 (steg 44, Ø5 rest c: M7/M8-resten, gren `ccr-360badbd-1zzqz7`)

- **M7 og M8 står igjen** (02.11.2026): sponsede design i Malerverkstedet, et flagg som vaier (nå en stiv plate), CSV-import av meglerens oppføringer (`tools/broker/import.py`), og at byggene eksporteres med `anchors.sign` (står i skriptene; bpy 4.5.4 finnes ikke for Python 3.13 her). IAB-tersklene er sjekket mot IAB UK og AdExchanger, og utkastet fra juni 2022 ble lest 07.11.2026; målingen og rapporten etter det ble bygd i steg 66 08.11.2026 (over). **Gjort 11.11.2026 i steg 44:** sponsede design i Malerverkstedet (plasseringen `look` på `paint`), flagget som vaier, og byggene eksportert på nytt med `anchors.sign`. CSV-importen er lagt bort til Jonas vil ha meglerbåter igjen (planen 10.6). Det som var antatt, er lukket i økta (`docs/systemer/handel-og-steder.md`, «M7/M8-resten (steg 44)»); Jonas svarte 12.11.2026 på de tre valgene (gratis, merket på skroget, fargene blir).

## Strøket 11.11.2026 (Ø14 F3, feltnavnene i teksten)

- **Pubens rykte og Kystpostens «Tynt fiske» gjelder bare Senja** (funnet 07.11.2026 i Ø14-planen, `docs/planer/fangstfelt.md` 2.2): `rumour` i `ui/09-hand-fishing.js` (linje 13) velger alltid blant Senjas seks felt (`GROUNDS`) med prisen på Husøy, også når båten ligger i Bergen eller Båtsfjord; `newsForDay` i `core/06-services.js` (linje 121) bare blant Senjas fire. Rettes i Ø14 F3 (steg 31c). Sjekk: puben i Bergen nevner et felt nær Bergen. **Rettet 11.11.2026 i Ø14 F3 (steg 31c):** ryktet velger blant fiskeplassene innen 20 km av havna båten ligger i (`rumourAt`), og «Tynt fiske på» blant dem innen 20 km av hjemmehavna.

## Strøket 10.11.2026 (KM3, kvotemarkedet i Kvote-appen, gren `ccr-09c0a3db-nj4fwz`)

- **Kvote-appen sa at båten «hogges»** ved strukturering (`ui/phone/04-kvote.js`): teksten sier nå at båten meldes ut av registeret (kvoteforskriften § 8).
- **`pressPut('kvote', …)` ved strukturering kjørte aldri** (`ui/phone/14-act.js`, kallet sto bak `//` på linja over): det står på egen linje, så Kystposten får saken.
- **Valg 15 (driftskravet):** Jonas 10.11.2026: A, det står av, som i virkeligheten.

## Strøket 10.11.2026 (PR #53, motorrommet fullt igjen, gren `claude/admiring-cray-vqmpdo`, rullet ut i a21990dc)

- **Motorrommet fullt igjen ga ingen redning** (tilbakemelding #117): **rettet og rullet ut 10.11.2026** (flettet i 9f9ee9c5 med Jonas' ja, ute med a21990dc, Hetzner og Pages grønne): `hullMinute` i `core/16c-hull.js` stopper motoren og ringer etter skøyta hver gang motorrommet er fullt under veis, ikke bare når `d.flood` er nytt (5.x i `fysikk-og-styring.md`). `hulltest` 30 OK (sett rød før rettingen i PR-en), towtest, trip2 og docktest OK.

## Strøket 09.11.2026 (Ø8b M5, «Tom for is» én gang og så én gang per døgn, gren `ccr-2fe3f16c-xpzvdg`)

- **«Tom for is. Fangsten ises ikke.» hver andre time** (spilltest 4, 06.11.2026; Jonas valgte M5 A samme dag): **rettet 09.11.2026** (steg 8b Ø8b M5, gren `ccr-2fe3f16c-xpzvdg`): én linje når isen tar slutt, så én per døgn så lenge den er tom (`iceOut` i `core/05-vessels.js`); `mannskapsplay.py utenkokk` gir 3 linjer på tre døgn, mot 12–15. Antatt i byggingen (står i `folk-om-bord.md` 5.19b): tom-perioden er over når dekket har iset det det kan og minst 5 % av isrommet (minst 1 kg) står igjen, så ismaskinens drypp på en havbåt ikke starter den på nytt hvert minutt; med fryserom kommer meldingen aldri (før kunne den komme når fryserne var fulle for minuttet).

## Strøket 08.11.2026 (UI 2, U2-8: nettbrett og PC arver, gren `ccr-510fd7d5-2eum2h`)

- ~~**Skuffen i kartplotteren (2D) i stående ligger litt over stripa** (UI 2, U2-7, 08.11.2026): i 3D-visningen står stripa over arket, men i kartplotteren (`body.vplot`, uten knappelinja) står stripa på 54–114 px og arket fra 12 % (101 px på telefonen), så arket dekker stripas nederste 13 px, slik skjemasidene gjorde før U2-7. Skuffen åpnes sjelden fra plotteren. Rettes i U2-8 med plotterens egne mål.~~ Rettet i U2-8: arket starter under stripa (`--ecH` + 8 + 60 + 6 px), `hudtest` sjekker det på 390×844, 412×915 og 800×1280.

## Strøket 08.11.2026 (UI 2, U2-7: skuffen og sidene, gren `ccr-b4ccfe0e-t6qjnp`)

- ~~**Ansatte-siden (`mannskap`) åpner på 55 % i stående** med 4,6 skjermer innhold på telefonen (UI 2, U2-0, 06.11.2026): den står ikke i `TALL` i `ui/10c-dock.js`. Tas i U2-7 (ett ark for alle sider), eller legges i `TALL` før det. Fra U2-2 nås den også fra kortet Ansatte på fanen Mannskap i Om bord.~~ Gjort 08.11.2026 i U2-7: alle sidene står på samme ark i stående; Ansatte har 3,8 skjermer innhold på telefonen (`docs/systemer/ui-og-telefon.md`, «UI 2, U2-7»).
## Strøket 08.11.2026 (KM2, kvotemarkedet på serveren, gren `claude/km2-kvotemarkedet-migrering-3pat3t`)

- **`sqltest` ventet 34 snøkrabbetillatelser** (funnet 07.11.2026): sjekken venter nå 30, som `20261106120000_snokrabbe_30.sql` setter (338e176). Sett rød før og grønn etter; `sqltest` 146 OK.

## Strøket 08.11.2026 (KM1, kvotemarkedet i kjernen, gren `ccr-5588e999-w5pry1`, rullet ut i bdb092d3)

- **Kvotetaket for strukturkvote var for lavt** (3 og 4 ganger): nå 5 og 6 etter kvoteforskriften § 12 (`STRUCT.cap`), sett rød i `kvotemarked.test.mjs` og `quotatest`.
- **Hver strukturering tok to eiere ut av registeret** (`structIn` kalte `regTake`, og kjøpet i `14-act.js` gjorde det igjen): `structIn` tar ingen nå. Funnet i KM1, sett rød i enhetstesten.

## Strøket 08.11.2026 (Ø12 C, ryddingen av den gamle driftsplanen, gren `ccr-864d9913-u29rne`)

- ~~**Driftsplan 2, del 8 (rydding)**~~ Gjort 08.11.2026 i Ø12 C (3eb0e01, 99ac9d6): (27.10.2026; **Jonas 05.11.2026: «Ja, rydd bort den gamle»**, tas i Ø12 etter H2c, når autolineren er i Driftsplan 2): delene 1–7 er bygd og bryteren på (7f817c3). Del 8 fjerner `core/06d-drift.js` og `ui/05c-drift.js`, bytter `drifttest.py`/`driftuitest.py` ut med `driftsplan2test.py`/`driftsplan2ui.py`/`driftsplan2map.py`, og flytter `tutdrift.py` og `opsowntest.py` over; til da setter de gamle testene `DRIFT2 = false`. `DRIFTCTX` på rutepanelet (`07-guide.js`, `03-map.js`, `08-actions.js`) hører til den gamle siden og går samme vei. Oppdraget, kravene R0–R10 og scenariene står i `docs/planer/driftsplan-2/00-oppdrag.md`, status i `02-design.md`. Går foran sikkerheten SK1–SK6.

## Strøket 08.11.2026 (vrak i lasterommet, PR #50, gren `claude/admiring-cray-klfggd`)

- **Lasterommet viste 0 kr for vrak** (tilbakemelding #118 og trolig #115): `valueEst` (`ui/07-guide.js`) ganget med `GM.V` = 0, mens `sell()`, `landWarn` og mannskapets anslag betaler 1 kr/kg. Rettet 08.11.2026; sjekken (409 kg sei og 38 kg torsk som vrak, summen i `panelHold()`) var rød på commiten før (0 kr) og grønn etter (447 kr). At fangsten råtner mens spillet er lukket, står med vilje (Jonas 08.11.2026, `docs/systemer/priser-og-salg.md`).

## Strøket 08.11.2026 (ut fra kaia med Autonav, gren `ccr-4946b87f-2gakv1`, rullet ut i 98a182bc)

- **Første tur kom ikke fra kaia fordi Autonav ikke fant vei** (Jonas 08.11.2026: «Noen spillere opplever å ikke kunne forlate kaien ved første oppdrag fordi Autonav ikke fungerer», «Dette er svært alvorlig»): alle 162 startsteder prøvd med det spilleren gjør på `route1` og «Kast loss», ved testklokka og verdens klokke og fire tidevannsfaser. Averøy (naustet i en bukt stengt bak en tange) og Sleneset (naustet i en lagune med et utløp på 12 m) ga «Fant ingen trygg rute dit.» ved alle tidevann; Fosnavåg 17.09.2027 ga en første etappe over fyllingen (grå «Kast loss») og en time senere et felt Autonav ikke nådde selv fra mottakskaia. Rettet: naustet plasseres der båten kommer seg ut på vann (`naustWay`, versjon 3; gamle naust uten vei ut flyttes én gang), Autonav går fra naustet via havna når søket ikke finner vei, og feltet på første tur må kunne nås fra havna. Alt i `docs/systemer/autonav.md` 4.12m. Test `utfrakai` (ny, hele kysten, sett rød før).
- **«Kast loss» grå fra mottakskaia i Ålesund, Fosnavåg, Laukvik og Vengsøy** (funnet i samme sveip): de forseglede havnenes vei ut går over egen fylling med vilje (`approachPath` `pt.free`), men rutepanelets landsjekk (`legClear`) kjente ikke til det, så hver Autonav-rute ut hadde første etappe «over land». Rettet med `quayLandLeg` (`core/07-harbours.js`) i `legClearMemo`. Test `utfrakai` del 2 (sett rød før).

## Strøket 07.11.2026 (Ø3a ytelse, det som kan måles her, gren `ccr-7538447c-xt5b4p`)

- **`charttest` tegnetiden i fjordutsnittet** (02.11.2026: 2,7 s mot grensen 2,5 s; SOLO-linja i 10.6: 3,0 s stående): `chartRasterJob` (`ui/03-map.js`) spør kartet én gang per kolonne, rad eller celle (`inFrame`, flisa, `deep` per 25 m-celle, B-splinens radsummer), og `rcell` (`core/01b-mapdata.js`) leser en celle i blokka den har fra før uten divisjonene. charttest med hele kysten, CPU 4×, hele kartet fint: stående fjorden 2 508 → 824 ms, regionen 2 041 → 1 632, havna 1 270 → 906; liggende fjorden 2 136 → 1 033, regionen 2 021 → 1 698, havna 1 935 → 1 088. Pikslene byte for byte like i 48 utsnitt (`docs/systemer/kartplotter.md` 5.44b). «Hele landet»s første bilde liggende (671 ms mot 0,6 s) er fortsatt rødt, men av regellaget (10.6, «charttest, hele landet»).
- **Minikartet bygget hele `coast0` i full oppløsning** når utsnittet var lite og kartpakkene ikke inne («Førstegangsstarten, resten» (b) og (c)): `chartPath0In` (`ui/03a-chart.js`) lager stien av ringene som når inn i en boks rundt utsnittet, med sidene som kan krysse den som de var. 600 × 600 med 4 m per piksel, CPU 4×, kaldt: Bergen 7 343 → 154 ms, Svalbard 4 008 → 123, Bergen flyttet 7 214 → 144. 4 piksler av 360 000 med høyst 2/255 ved Bergen flyttet, ellers byte for byte likt.
- **`boot` til første 3D-bilde** («Førstegangsstarten, resten» (d)): `first3d` har fått `letter_s` og `read_s` (`docs/systemer/publisering.md`).
- **Bølgekartet over fjernterrenget** (10.3) og **NPC-modellenes byggetid** (10.5) er målt på nytt; tallene står i punktene selv og i `docs/systemer/3d-verden.md` 4.11o. `fetchRay` slår opp lagene én gang per stråle (samme verdier, om lag 13 % raskere varmt).
- **Ikke gjort, til Ø3c (køen, steg 21b):** `KHR_parallel_shader_compile` og 3D forberedt mens brevet leses (`view3d/01-shaders.js`, F3), terrengnettene ved første 3D-bilde (`view3d/03-berths-naust.js`), NPC-typene i tidsbiter, `GLBM` som typede tabeller (F2, H3d1), regellaget over hele landet (Ø11.6, Ø10). Laggen (2)–(4) ble tatt i Ø3b (steg 46) 10.11.2026 (`docs/systemer/3d-verden.md` 4.11r); før det: båtenes tegnedeler i SwiftShader med hele kysten var 0,5–1,2 ms (egen båt) og 4–5 ms (flåten og tingene) per bilde, men der tar et bilde 22–44 s.

## Strøket 08.11.2026 (Jonas' svar A på leveringen på en flerdøgnstur, gren `ccr-2040aa61-qgig5a`)

- **Levering hvert N. døgn på en flerdøgnstur** (spørsmål fra Ø12 A+B): Jonas 08.11.2026: «Svar på valget: A». Når N er like lang som turen, leverer båten turens siste dag, før hun går hjem (`p2LandsToday`, `p2TripLast` i `core/06g-plan2.js`, 154372dc og d048761b). En tur på tre døgn med levering hvert 3. døgn leverer nå dag 3 og 6, ikke dag 1 og 4 (`driftsplan2kyst` M: 1 707 kg dag 3 i Forsøl, så hjem). Når N ikke er turens lengde: Jonas 08.11.2026, valg 14: «Svar på valg: A»: alltid turens siste dag, og hvert N. døgn fra turens første dag når N er kortere (c87ed5c5, Levering-raden og patchnotatet i 9d608c4b; M2 i `driftsplan2kyst`).

## Strøket 07.11.2026 (Ø12 A+B, Driftsplan 2 langs kysten, gren `ccr-2040aa61-qgig5a`)

- **Driftsplan 2: stikkprøver langs kysten mangler** (27.10.2026): prøvd i Bergen (Bøvågen), Bodø og Hammerfest (Forsøl) med hele kysten og vec-pakkene: en hel plan lagd fra siden, startet og spilt ett døgn i hver by (satt, juksa, trukket, levert, hjem), rorbu og havneplass som hjem i to døgn, hjem-lista (U14), Pause med anker der det går og driving der det er for dypt. Feilen som fantes, var Drift-siden som veltet ved Hammerfest (under). `tests/driftsplan2kyst.py`.
- **Driftsplan 2: GUI-gjennomgangen, det som sto igjen og kunne prøves her:** havneplass som hjem (`havnOptions` utenfor Senja), planer utenfor Senja og stikkprøvene for F2, U14 og Pause med anker; skuffen over 3D-sjøen (bildene i `docs/okter/2026-11-07-o12ab/`); garn, teiner og flerdøgnstur over flere døgn med ekte stengt felt (Borgundfjorden), kvote og vær, lukket spill og push i samme kjøring (G, T, M i `driftsplan2kyst`). Nettbrettet står igjen (over).
- **Drift-siden veltet ved Hammerfest** (funnet 07.11.2026): hjem-lista leste landet ved en havn 15–25 km unna på en kartblokk som ikke var lastet (`MAPD.simR` er 4 km), og kastet. `havnOptions` hopper over en slik havn til kartet er inne (`core/07e-havn.js`).
- **«Feltet er åpent igjen» kom neste dag** (funnet 07.11.2026): push-varselet for et stengt felt sto på planens neste titt (i morgen), ikke på åpningsdagen. Ventingen har nå `open`, og push bruker den (`06h-plan2-engine.js`, `ui/10g-push.js`).
- **Stopp-varselet for Driftsplan 2** (funnet 07.11.2026): «har stoppet» og «stopper: felt N er stengt etter reglene fra i dag» gjaldt bare den gamle planen (v3). Nå v4 også (`ui/10g-push.js`).
- **`driftsplan2test` S19 rød på arbeidsgrenen** (07.11.2026): testens feil. `D2.boat` lot kaiskiftet (`b.shift`), fyllingen og lossekøen fra scenarioet før stå mens `D2.reset` satte klokka tilbake, og planen ventet på kaiskiftet i to døgn. Rettet i testen (62 OK).
- **`driftsplan2ui` hang på værets frø:** testen spiller til lina står (opptil 20 t) siden Ø2 05.11.2026 (d663638a), ikke et fast antall steg.
- **`driftsplan2test` tar rundt 35 min:** 85–127 s siden Ø2 05.11.2026 (`tests/historikk.tsv`); målet fra 05.11 var før Ø2 holdt løkka.

## Strøket 07.11.2026 (Ø8b S1: første tur i dekksdagboka, gren `ccr-dc24762d-iyuakj`, rullet ut i 91cc422a)

- Linja om vanlig fiske etter første tur sto bare på første sluttseddel, som forlater skuffen fire spilltimer etter salget. Nå står den også i dekksdagboka (Drift) med samme N (`tutNormKg` i `ui/07b-first-trip.js`, 4310a20f; V1 A i `docs/planer/spillbarhet-fangst.md`). Resten av punktet «Fangsten er uforklart» (S0, S2, S3) står over i 10.2.

## Strøket 07.11.2026 (Ø10 Skagerrak i regelmotoren, gren `ccr-68a96e99-8x1jh1`, PR #49, rullet ut i f4e2a8c0)

- ~~**Regelmotoren mangler Skagerrak**~~ (funnet 27.10.2026 i Onboarding 2): `rulesAt` stenger torsk for norske fartøy utenfor grunnlinjen i Skagerrak øst for linja Lindesnes–Hanstholm (`skag`, FOR-2025-12-19-2805 § 1, lest på Lovdata 07.11.2026; 2023-forskriften FOR-2022-12-16-2281 sa det samme), med unntaket for juksa under 11 m på blad B 1.4–30.6, høyst 3 tonn (`skag4`, § 4), og 5 % bifangst for andre arter (`skag5`, § 5). Flata er ICES 3.a.20 fra Fiskeridirektoratet, bygd inn av `tools/rules/regler.py --skag`. 2026-forskriften er lest (52 tonn norsk kvote, § 2). Første tur leser regelen (`tutSkagOut` tatt ut), og Kystvakta tar den med (`KV_REF.skag`). Commitene 3024043a, 39820d6f og f4dd4df2. Det som står igjen, står i «Regelmotoren sør for 62° N, det som står igjen etter Ø10».

## Strøket 07.11.2026 (OPP4, gren `plan/2026-11-07-opp4`)
- ~~Bekreftelsen i knappen gjelder ikke trinnene~~ (OPP1): `14-act.js` spør `tierKr` for et trinn, og kortet i Fiskeutstyr viser «Bekreft · 13 500 kr» for kniv trinn 3 på kystbåtene (741215ba).
- ~~Kvitteringen sier «Kjøpt: Sløyekniver» uten trinnet~~: «Kjøpt: Sløyekniver, trinn 3: …» og «trinn 3 / 3 om bord» (741215ba).
- ~~Innbytte på verftet beholder knivtrinnet~~: kniv og høtt blir med den gamle båten (prinsipp 5), den nye står på trinn 1, loggen og båtbladet sier det (741215ba).
- ~~Salg mellom spillere gjør trinn 3 til trinn 2~~: `mbPack`/`mbUnpack` tar trinnet som tall (dce739d7).
- ~~`10-fartoy.js` lister «Sløyekniver» uten trinnet~~, ~~totalen for tapt over ripa uten side~~, ~~resten av Håndboka kap. 8 for siden~~ (`lex_oppgrad`): siden «Båten og utstyret» (9bb7663c).

## Strøket 07.11.2026 (minikartet på telefon liggende, gren `ccr-fc7a11b2-nl5jor`, rullet ut i 8d9d1d76)

- ~~Telefon liggende hadde ikke noe minikart, og kartets «–» sto alene under statusboksen~~ (Jonas: «Telefon liggende må jo ha minikartet på samme måte som stående, nettbrett og pc, hvis ikke er jo spillet ubrukelig … Fiks det asap! Og det skal være likt i alle formater. Kart øverst, statusboksen under uten pluss og minus»): telefonen liggende (høyst 520 px høy) er nå som telefonen stående, med kartet øverst og stripa under, og et trykk gir kortet. Den store GPS-boksen er borte overalt (foten på minikartet sier det samme).

## Strøket 07.11.2026 (stripa, kartet og lasteikonet i liggende, gren `ccr-fc7a11b2-nl5jor`, rullet ut i 4f5f6d91)

- Jonas med bilder fra nettbrettet: plusset på den foldede statusboksen sto oppå sjøtallet, minustegnet på den hele boksen sto på motsatt side av kartets, lasteikonet (kassen) var det samme som Om bord, og kartet sto under boksen i liggende (B 06.11.2026 var bygd bare for stående). Nå: ingen «+» eller «–» på statusboksen, et trykk folder den sammen og ut; en fisk som lasteikon; kartet øverst også på nettbrett liggende og PC (`docs/systemer/ui-og-telefon.md`, under U2-6).
- **Pages-publiseringen hang to ganger samme dag** (GitHubs `deploy-pages` ga opp etter 10 min for c62047f0, kjøring 436; byggejobben med enhetstestene og boottest var grønn, og neste kjøring 437 publiserte). Hetzner (detstorebla.no) var grønn begge gangene. Følg med; startes for hånd med `workflow_dispatch` på `pwa.yml` om den blir stående.
## Strøket 07.11.2026 (havsteget H3d1, gren `ccr-287cbb81-whkbel`, rullet ut 08.11.2026 i 00a46c3e)

- Teinedekket på snøkrabbefartøyet var tomt (M1 i `kartlegging-spillet.md`): 70 stableplasser i modellen, og spillet tegner teinene om bord fra `potsAboard()` (leste `pots.big`, fartøyet bærer `pots.sno`). 5ab3abd9.
- Den forreste topplanterna sto 16,5 m fra baugen (M21(2)): masta på styrhustaket, 11,4 m fra stevnen (vedlegg I 3(a)). `krabbe50.py`.
- MOB-båten bakt inn i `krabbe50` (`MOBCUT`), bøyene og flåtene fra `KITADD`, konsollen fra `HELM_KIT`: modellens egne plasser og egen pult.
- En kam av innfoldede stasjoner på babord baug (`pchip` bufret på `id(tab)`): rettet i e7687c78, med kontroll av sidene i `check()`.

## Strøket 07.11.2026 (UI 2, U2-4: Roen, gren `ccr-fc7a11b2-nl5jor`, rullet ut i c62047f0)

- U2-4 i `docs/planer/ui-2-staaende.md` (4.5, V8 A): roen bygd, med `roetest.py` og `ro0` for de andre testene. U2-0 hadde «roen» som ikke målt (lest i koden, `ui-2/kartlegging.md`); den er nå målt i `roetest`.

## Strøket 06.11.2026 (havsteget H3b, gren `ccr-2f1306ed-u6tdgs`, ikke rullet ut)

- **Prisen for snøkrabbe** var prisen for fryste klør i 2025, og levende krabbe hadde ingen pris (H3, funnet i planen): nå klør og levende per måned fra sedlene 2024–2026, levende etter størrelse med Råfisklagets minstepriser som gulv, død krabbe 1 kr/kg (5.69 i `redskap.md`).
- **Omregningsfaktoren for klør** (1,49 fra 2026, 1,61 før; H3a): i spillet per år (`snoUh`), og krabben deles og fryses som klør i stedet for hel.
- **Kvote › Mine kvoter viste torskekvoten for snøkrabbetillatelsen** (funnet i H3b): kortet viser nå fartøykvoten med fleksen og tilleggskvoten for snøkrabbe.
- **Lagene-kortet sa «bytter ved hver levering … etter § 6»** også på snøkrabbefartøyet: sier nå fem uker på og § 20 der det gjelder.

## Strøket 07.11.2026 (trackfollow rød siden full fart, gren `ccr-f981c5f0-ezb7x7`)

- ~~«She keeps to the line … and never goes back along it» rød (back 205,7 m, 00:32)~~: et ekte hopp, ikke målingen. Et tregt bilde mellom to tikk der manøvreringsmodellen skulle ta båten (rett etter kast loss, og etter tid hentet inn med minuttsteget) satte henne tilbake: ved kast loss kjørte 3D-følgeren hele bildetiden i ett steg, 207 m ut fra kaia (197 m tilbake), og etter innhentingen flyttet `updateBoat` henne over 900 m til minuttstegets framskriving, opptil et spillminutt foran der modellen startet (177–196 m tilbake). Gjenskapt med tikket holdt og 22 s stans. Nå står hun til modellen tar henne (`dynSoon`, `view3d/16-motion.js`), simuleringen er da `b.pos` uten framskriving, og følgeren går aldri foran simuleringen. `trackfollow` 1b og 2a gjenskaper begge overgangene (røde før rettingen: 187 og 203 m; `fysikk-og-styring.md` 5.58). Rød med 78 målinger og grønn med 158 var lengre SwiftShader-stans, ikke farten: båten i testen er trebåten (7 kn), og «21–24» var m/s på skjermen.
- ~~«Stopp underway: she slacks off gradually» rød (8,4 m/s per s)~~: målingen. Farten fra 3D-båtens siste bilde ble delt på tiden for modellens siste tikk, så fire tikks avslakking havnet i ett. Modellen slakket av med 2,3 m/s per sekund på skjermen (0,064 m/s² i spilltid). Nå måles modellens fart ved hvert tikk, og et «Stopp» utenom modellen blir også rødt. Grensen står (5.58).

## Strøket 07.11.2026 (B, båtsalg mellom spillere hos Kystmegleren, gren `ccr-2cfcfb0c-tfhulm`, rullet ut i 98c7befa)

- ~~B, båtsalg mellom spillere hos Kystmegleren~~ (Jonas: «Oppgave: B, båtsalg mellom spillere hos Kystmegleren etter EAFC-mønsteret», V4 A, V5 A, V6 A; «Kjør migreringen på nytt, så ruller vi ut»): serveren (`supabase/migrations/20261107140000_broker.sql`, kjørt av Jonas i SQL-editoren og sjekket), spillet (`core/09k-market.js` uten NPC-oppføringer, `ui/10s-broker.js`, `ui/phone/13c-megler.js`, Rederi, verftet, Nettet, låsen i `depart`, «Selg nå» til 90 %), patchnotes og testene. Systemet i `docs/systemer/handel-og-steder.md` («B Båtsalg mellom spillere»). **Gjenstår:** prøvd mot den ekte serveren med to kontoer (bud, overbydd, oppgjøret etter en time); det som er antatt og ikke gjort, står under «Spillarbeid som venter».
- ~~M4 står igjen: V3 B (en oppføring trekkes for alle når én spiller kjøper)~~: oppføringene er spillernes og ligger på serveren (`listings`), og en solgt båt er borte for alle. Prøveturen ved kaia og bildene fra showroomet gjaldt NPC-oppføringene, som er tatt ut (B5).
- ~~M5 står igjen: innbyttebåten liggende ved verftets kai med «Til salgs»~~: innbyttebåten legges ikke ut igjen (B5: bare spillernes båter).

## Strøket 07.11.2026 (Neste mål og «Trenger deg», gren `ccr-bc0543eb-umtheg`)

- ~~«Neste mål» forsvinner ikke når målene er nådd~~ (Jonas 07.11.2026, med en autoliner, to sjarker og 93 millioner: «Første juksamaskin», så «Gammel tresnekke med hjemmel under 7 m»): stigen er flåtens, steg som er passert hoppes over, juksamaskinen bare til en båt som kan ha den, og med et havfiskefartøy i flåten er stigen ferdig og Neste mål borte når selskapet er et AS. Det siste steget er det billigste havfiskefartøyet som kan kjøpes, ikke «Havfiske, kommer» (`baater.md`, «Stigen er flåtens»).
- ~~«Rederiet trenger deg» for en torskekvote som er nesten fisket~~ (Jonas 07.11.2026: «hva trenger den meg til?»): kvoten står som en dempet linje på båtens kort i Rederi og teller ikke i «Trenger deg» eller på ikonet (`ui-og-telefon.md`, U2-5).
- **Antatt:** At «Stift Rederi AS» blir stående som Neste mål for et ENK med havfiskefartøy, er med vilje (et ekte valg med skatten). Om en kvote som er helt fisket opp bør bli et varsel igjen når driftsplanen fortsatt leverer torsk som inndras, er ikke avgjort.

## Strøket 07.11.2026 (rederilogoen på ringnotbåten, gren `ccr-3d7890ec-9bzzlc`)

- ~~Rederilogoen vises ikke på skroget til kystnotbåten 38,55 m~~ (`ringnot38`, funnet i gjennomgangen av butikken 07.11.2026, «Venter på Jonas»): `logoStrips('ringnot38')` var null fordi skrogets blå også går langs rekkverket og listene på overbygget, så `sideStrip` tok toppen fra styrhuset midtskips. Nå står logoen på det blå båndet mellom den hvite stripa og skansekledningen, på hver side midt i den strekningen nærmest midtskips der det ikke er koøyer, utløp eller lister rundt (`sideStrip(…, band)`, `stripBare`; `baater.md`, Rederilogo). De 14 andre typene er uendret, og modellen er ikke rørt. `maletest` krever nå plass til logoen og merket på alle typene (sett rød før: `"nostrip": ["ringnot38"]`), og `tests/unit/vessel3d.test.mjs` sjekker logoen, merket og kallesignalet på alle typene i Node. Ringnotbåten er låst for spillerne ennå, så rettingen merkes først når hun åpnes (H6).

## Strøket 07.11.2026 (Ø11.3 sammenstøt, gren `ccr-208d78a1-ruhxll`, rullet ut i 21ec10d3)

- L2 «sammenstøt mellom båter» i «Lover og regler på sjøen» (sjøloven kap. 8): kontakten, skylda etter §§ 161 og 162, betalingen og § 164 (`docs/systemer/sjofart-og-lover.md` kap. 5).
- 10.6 «`lanterntest` og `anchorlight3d` står ikke i `COVER` for filene Ø11.2 endret»: lagt inn for `core/05e-sjovei.js` på en egen linje etter `COVER` i `tests/run.py` (sammen med `hulltest`), så linja H3b også endrer, står urørt.

## Strøket 07.11.2026 (køen ved mottakene, K1–K4 og K6, gren `ccr-a9ff699b-re4zwf`)

- ~~Mottakene tar alle som kommer, samtidig~~: losseplasser etter kailengden (1–4), køen på serveren (`landing_q`, `land_begin`/`land_end`/`land_look`), «Kø · 2 foran · ca. 11 min» på stripa, Lever-siden med «Gå ut av køen» og «Lever et annet sted» (`havner-og-mottak.md`, «Køen ved mottakene»). Gjenstår: K5 (NPC-flåten tar plasser i sesongen), push «Din tur ved kaia», de andres lossing i 3D.
- **Antatt:** 25 m kai per plass, ventetida regnet som første ledige plass pluss én egen lossing per båt foran, en venting som ikke fornyes på ett minutt er borte. Justeres når flere spillere leverer samtidig.

## Strøket 07.11.2026 (UI 2, U2-6: Hjemskjermen, gren `ccr-67e5a499-sxgchb`, rullet ut i 533b8e29)

- K8 (hjemskjermen hadde sju kort før appene; på nettbrett stående synes seks av 22 apper, på telefonen tolv) fra `docs/planer/ui-2/kartlegging.md` kap. 4: Neste mål og Første uke (fartstiden etter den første uka) er én rad på to kort, og appene står i gruppene Drift, Handel og regler, Deg, Verden og System, fire på rad, på én glassflate med linjas strekikoner og merkene i én aksent. Apper synlige uten å rulle, av 22: telefonen 390×844 9 → 14, 412×915 12 → 18, nettbrett og PC 3 → 8 (målt med alle appene, merker og tre «Nå»-kort). Liggende telefon 0 → 0 (står i 10.5).
## Strøket 06.11.2026 (Tonys spilltest, gren `ccr-a9ff699b-re4zwf`)

Tony Hjelmseth prøvde spillet hos Jonas på iPhone (trebåt, Senjahopen, tilbakemeldingene #115 og #116 er hans). Jonas' liste etterpå, punkt for punkt:

- ~~Nivået i bløggekaret og sløyestatusen synes ikke under fisket~~: en femte måler på stripa (kg av karet, gul fra halvfullt, rød fra 90 %), og linje 3 sier «Sløyer 37 kg · 2 min» eller «Kar 42/60 kg»; kortet deler i «å sløye» og «sløyd og venter på is» (`ui-og-telefon.md`, «Etter Tonys spilltest»).
- ~~«HER» i fangstboksen over telefonknappen~~: bare kg/t.
- ~~Lang tid til sluttseddelen~~: `LANDING.note` 5 → 2, `wash` 6 → 3 (`havner-og-mottak.md`).
- ~~Ingen forklaring på hvorfor et todelt brukernavn ikke godtas~~: `nameWhy` under feltet mens det skrives, med forslag.
- ~~Eksosen blinker og blir grå skiver på iPhone~~: tones inn og ut, seks trinn, høyst 320 piksler (`3d-baater-og-animasjon.md`). Ikke sett på iPhone her.
- ~~Får automatisk håndjukse mer enn «Jukse selv»?~~ Nei: snittet var likt (din del ble tatt ut av den automatiske fangsten og kom via nappene), god spilling ga opp til 2×. Nå `SELF = 5`.
- ~~Venner-appen vises ikke etter registrering~~: ute så snart spilleren er registrert, og når en forespørsel kommer.
- ~~Skipperen klonet seg i trebåten~~: `DECKACT.me` holder rekkefiskeren borte, og `workAssign` holder spilleren ved rekka mens han jukser selv.
- ~~Nettet: layout~~: bokmerkene som rader, båten inne i rammen, brikkene venstrestilt.
- ~~Kjøpsbekreftelse~~: kvittering for alle kjøp (hva, pris, antall om bord, montering ferdig kl.), monteringstida på utstyrskortet og i Nettets fane.
- ~~Tony Hjelmseth som NPC~~: mannskap å ansette på kaia i Husøy, med historie og egne replikker (`folk-om-bord.md` 5.6d).
- ~~Varsel ved ny versjon~~: `version.json` og stripa «Oppdater nå» (`publisering.md`).
- ~~Registrering tidlig?~~ Åpningskortet forteller gjesten at spillet lagres i nettleseren og at registreringen kommer etter første levering.
- Svart i økta (ikke kode): mottak opptatt av en annen spiller, Autonav etter søk, salg av båt og utstyret, bruktsalg mellom spillere, vann i båten, staur/blåse/dregg, rund eller sløyd levering.

## Strøket 06.11.2026 (trimfarten, gren `ccr-dfa1209c-7vgp4x`)

- ~~Trim gir ingen fart i Autonav og ved roret~~ (TonyHjelmseth, «Legoy», trebåt, kjøpte «Økt turbotrykk» 18:49 og fikk ingen økning): manøvreringsmodellen hadde bare båttypens motor siden Fysikk 1 (19.10.2026), så trim, større motor og 90-hesteren ga fart bare på papiret og med spillet lukket. Rettet med `dynCalOf` (`fysikk-og-styring.md` 5.58, «Båtens egen motor»), sjekk i `tests/unit/trimfart.test.mjs`.
- ~~Rutefarten fulgte ikke trimmen~~: en rute satt på den gamle toppfarten eller marsjfarten fikk ingenting av trimmen før glidebryteren ble flyttet. `trimSet`/`trimEnd` skalerer rutefarten (`fysikk-og-styring.md` 5.58).
- ~~Rederilogoen kunne ikke kjøpes~~: `des_logo` manglet i `SHOP_PRODUCT` (kassen fikk et tomt produkt, «Kunne ikke åpne betalingen»), og malerverkstedet viste 29 kr der databasen tar 49. Sjekken `tests/unit/butikk.test.mjs` sammenligner hvert produkt spillet selger med migreringene.
- ~~Haill ga ikke mer av bifangsten i teinene~~ (torsk, brosme): `luck(sp)` manglet (`haill-pub-og-bonus.md` 5.10).

## Strøket 06.11.2026 (Ø11.2 sikt, lys og lyd, gren `claude/o11-2-sikring-lys-lyd-bsrlub`, rullet ut i f04d4feb)

- L3 «sikt, lyd og dagsignaler» i «Lover og regler på sjøen» (dagsignalene er ikke med, V7) og N8s lanterner og lydsignaler i «NPC-flåten for hele landet»: regel 19 d–e for båtene som ikke ser hverandre i nedsatt sikt, sikker fart og minste styrefart for Autonav gjennom `sjvAuto` og `sjvSail`, tåkesignalene (regel 35) for alle innen hørevidde og egen båt, manøversignalene (34 a) og fem korte (34 d), hornet med signalene i knappelinja, lanternene på NPC-ene etter det de gjør og innenfor sektorene, om dagen i tåke (20 c) og med Kystvaktas blå rundtlys (kap. II 53 d). Regel 19 d–e, 20–37 og vedlegg I og III lest ordrett på Lovdata 06.11.2026. Alt står i `docs/systemer/sjofart-og-lover.md` kap. 4 og `docs/systemer/lyd.md` 5.25b.
- 10.1 «Lyden tar imot tall som ikke er endelige»: et øre som er NaN høres om bord, og `set` og `place` i `ui/10e-sound.js` hopper over et tall som ikke er endelig. Sjekken i `soundtest` er grønn.
## Strøket 06.11.2026 (Ø8 Spillbarhet, gren `ccr-ccfb0017-rmieib`)

- 10.2 «Planleggeren viser ikke bølger langs ruta»: hvert rutekort viser sjøen på etappen ved tida båten er der (`draftSea`/`routeSeaDraw` i `ui/03b-route.js`), rød over `BOAT.risk[0]` med én linje under kortene; prøvd i Bergen, Bodø og Hammerfest i begge formater (`docs/systemer/autonav.md` 5.15).
- 10.6 «`autonavtest` henger i steg 9 (Havøysund) med hele kysten i bygget» (lagt inn tidligere samme dag): grønn på arbeidsgrenen 731e4792 med hele kysten, 25 OK på 27 s i `run.py changed`. Rettet av en annen økt mellom 554a5ae4 og 731e4792; ikke undersøkt hvilken commit.
- 10.4 «Sjøen langs ruta er spillets egen sjø, ikke varselet»: Jonas valgte varselet (R1 A, 06.11.2026); kortene bruker `hsAtFc`, sett rødt i `routetest` med avgang om 30 timer før byttet og grønt etter.
- 10.2 «Innloggingsbonusen»: teksten i Salg-appen sier ekte kalenderdager og «Neste prosent · i morgen, fra midnatt» (`ui/phone/09-vaer-post-salg-redning.js`; `haill-pub-og-bonus.md` 5.9).
- 10.2 «Mannskapet er ikke spilltestet»: spilt i `tests/mannskapsplay.py`, rapporten i `docs/playtest/rapport-4-mannskap.md`; det som bør endres, står i 10.2 og 10.5. M1, M2 og M3 bygd 08.11.2026 (Ø8b M).

## Strøket 06.11.2026 (Ø17 hooks og regler fra Game Studios, gren `ccr-d22aebce-865bcx`)

- ~~Verktøy fra Claude Code Game Studios: A1, A2, A4 og A6~~: deny-lista i `.claude/settings.json` (A1), øktstarten `.claude/hooks/okt-start.sh` (A2), lesevakten `.claude/hooks/lesevakt.py` (A4) regelen «se testen feile før den stoles på» i `CLAUDE.md`, `docs/systemer/testing.md` og `/lever` (A6), og senere samme dag commit-vakten `.claude/hooks/commitvakt.py` (A3, Jonas: «Fiks det du mener er nødvendig»). `tests/hooktest.py` (55 OK) i `LITE` og `COVER`; sett rød før hookene fantes (10 FEIL) og med hookene ødelagt med vilje. Prøvd i Claude Code i samme økt: lesevakten og alle deny-reglene slo til, den vanlige pushen gikk. Det som står igjen: «Verktøy fra Claude Code Game Studios, det som står igjen etter Ø17» over.

## Strøket 06.11.2026 (havsteget H3a, gren `ccr-1c785ad6-0di8o1`, rullet ut i 8982db93)

- **Tre av havflåtens snøkrabbefelt var ulovlige for et norsk fartøy** (h24 i russisk sone, h15 på russisk sokkel i Smutthullet, h03 innenfor 12 nm): `tools/npc/havflaate.py` setter snøkrabbefeltene bare der et norsk fartøy kan fange snøkrabbe (`sno_rules`), og `hav.test.mjs` sjekker alle 12 mot `rulesAt`.
- **Registeret hadde 34 snøkrabbetillatelser og en kvotefaktor på 0,6–1,4:** nå 30 (sak 17/2026) og ingen kvotefaktor (`HAVLIC.krab.flat`); migreringen er kjørt av Jonas i SQL Editor 06.11.2026.
- **`HPK.snokrabbe` (712 kr/kg) uten kilde:** tillatelsen prises etter driften (V6 B, `snoLicValue`).

## Strøket 06.11.2026 (Ø11.5 utstyret og merkingen på båtene, gren `ccr-2f9c820c-pucumq`)

- **`lsaOf` har feil antall livbøyer fra 15 m** (funnet i Ø11a 05.11.2026): kyst21 (21 m) får 4, FOR-2000-06-13-660 § 7-10 sier 3 under 24 m; pelagisk (75 m) får 6, paragrafen sier 8 fra 75 m. Røyk på bøyene (minst to, én under 24 m) finnes ikke. `core/02-species-gear.js` linje 247.  **Rettet i Ø11.5:** 3, 4, 6 og 8 bøyer fra 15 m, røyk på én under 24 m og to fra 24 m, MOB-båt fra 45 m (`lsaOf`, `tests/unit/sikker.test.mjs`).
- **Ø11.5 må ta ut eller skjule MOB-båtene som er bakt inn i skrogene (Ø11.4, 06.11.2026):** `al45.py` (H2), `tral60.py` og `ringnot38.py` har en enkel oransje MOB-båt med davit modellert inn i skroget (en ring med lokk og en stang). Den nye `deck-mob` skal stå på `K.mob` i stedet; to båter på samme plass vil synes. **Gjort i Ø11.5** (Jonas: «Skjul den gamle»): alle fire havbåtene fra 45 m hadde en; på egen båt tas den ut når modellen lages (`MOBCUT`, `mobCut`), og den nye står på `kit.mob`. ringnot38 (38,55 m) trenger ingen og beholder sin.
- **`deckshot` med `KYST_DECK` krasjer på slutten (funnet i Ø11.4, 06.11.2026):** `KYST_DECK=kyst15,kyst21 python3 tests/deckshot.py` tar bildene og sjekkene for de to båtene, men ender med `KeyError: ('hurtigsjark', 'fiske')`, fordi kranlista `CR` (linje 98–100) tar alle båtene med kran og ikke bare de valgte. Samme i utgangspunktet (110e4b7f). Rettes ved å filtrere `CR` med `boats`. **Rettet i Ø11.5:** `CR` og kassene tar bare båtene som er valgt.

## Strøket 06.11.2026 (Ø11.1 vikeplikten for spilleren og NPC-ene, gren `ccr-e5ae7b11-uibmpt`, rullet ut i d62153dc)

- L1 «vikeplikt og varsel (sjøveisreglene 13–18)» i «Lover og regler på sjøen» og N8s vikeplikt og AIS-status i «NPC-flåten for hele landet»: `core/05e-sjovei.js` med `colregCls`, `colregSit` og vikingen for NPC-ene og Autonav, varselet i stripa, boksen, kartplotteren og minikartet, AIS-statusen og nestenulykkene (`S.nearMiss`) til Ø11.7. Sjøveisreglene 1–18 og 19 a–c lest ordrett 06.11.2026. Prøvd i `colregtest` (Senja) og i Bergen, Bodø og Hammerfest. Alt står i `docs/systemer/sjofart-og-lover.md`.

## Strøket 06.11.2026 (Ø7 Småfeil i spillet, gren `ccr-3609ceee-8lzhrx`)

- **10.1 (1) Veiledningen låste seg på `route2`** når skuffen «Beholdning» fra fiskesteget lå over «Autonav» (UI-gjennomgangen 04.11.2026: ringen trykket 900 ganger): rettet i U0 (18d7c37f, `tutTip` lukker en skuff som dekker målet). **«Lukk telefonen først» sto fast** over telefonen også når steget bare var et lite tips uten noe å gjøre (seilingen ut, timen på feltet, veien inn): rettet i Ø7, et lite tips mister bare ringen med telefonen åpen og går av seg selv (`opning-og-veiledning.md`). Prøvd med `tut.py` i begge formater og et eget løp som åpner skuffen på dekkssteget og over kartplotteren på `route2` og telefonen på små tips: `route2` ferdig på 4 runder, alle stegene i rekkefølge, `"tut": 0`, ingen sidefeil.
- **10.1 (2) Sidefeil i `havNear` under seilingen til Botnhamn («reading 'x'»):** rettet i U0 04.11.2026 (18d7c37f): et skip som var skjult i en havn uten kjent kaiplass ett minutt før, gir ingen fart i stedet for å lese `P.p` (`core/05d-hav.js`, ikke `05-vessels.js`). Prøvd i Ø7 langs kysten (`npcStates` minutt for minutt i sju døgn ved Botnhamn, Kristiansand, Bergen, Ålesund, Bodø, Tromsø, Hammerfest og Båtsfjord): 0 feil i 80 640 kall; i 13 av minuttene ville den gamle linja ha kastet (6 ved Botnhamn, 7 ved Ålesund), ingen andre steder. Ny sjekk i `tests/unit/hav.test.mjs` (60 skip et halvt minutt etter avgang), rød med den gamle linja.
- **10.1 (3) Dagbokas håndskrift:** `.bk-et`, `.bk-gt`, `.bk-sn`, `.hw` og `.lg td` har Caveat, som siden har innebygd (U0, 18d7c37f); ingenting i `src/` ber lenger om Segoe Print, Bradley Hand eller Comic Sans. Sjekket i Ø7: skriften er lastet (`document.fonts.check('16px Caveat')`), skjermbilder av dagboka i 1280 × 800 og 800 × 1280.
- **10.1 (4)–(6), sjekket i Ø7:** (4) «Start på nytt» er tatt bort fra havnesiden og står bare i rødt i Innstillinger, med `confirm` (U0). (5) Lever-siden til sjøs sier «Du er ikke i havn. Fisken leveres på et fiskemottak.» med nærmeste mottak og «Autonav dit» over (U0); havnesiden har fortsatt «Prislisten under» med prislista under. (6) «Kjøp (test, ingen betaling)» er ikke en feil: `shopMode` gir den bare utenfor detstorebla.no eller for admin, og en spiller ser «Kjøp · kr» eller «Snart i salg». Skjermbilder i begge formater.
- **U10, rest (spilltest 3): ikonet i en knapp med to linjer sto en linje høyere enn naboene.** Knappene henger nå fra toppen av raden, og ved siden av hovedknappen starter de andre 8 px lavere, så ikonføttene og tekstene står på linje; `rowsUp` regner radene fra margkanten, og statusfeltet og viften står minst 10 px over den høyeste knappen (`ui-og-telefon.md`). Målt i 1280 × 800, 800 × 1280 og 390 × 844 på norsk og engelsk, også med «Fish on» som hovedknapp ved «Rest in the bunk» på to linjer: før 12 px mellom ikonføttene, nå 0; tekstene går ikke i hverandre.
- **`paintPlotter` kastet «reading '0'» i `drawSkiff`:** i G3-skopet er `inFrame` hendenes ramme (`view3d/09-landing-deck.js`), som skygget for verdens `inFrame(p)`, så skiffens levende kartplotter kastet hvert halve sekund når modellen med `skiff.scr` var nær kameraet. Det skjedde i spillet for alle med skiff, både ved båtbytte og når en lagring med skiffen ble lastet: kastet stoppet resten av bildet (kaia, karene, de andre båtene og snøen manglet), og skjermene sto svarte. Kjernen har nå `inMapFrame`, som `paintPlotter` bruker (`3d-baater-og-animasjon.md`). Prøvd i 3D i begge formater: før 3–21 sidefeil på 8 s, nå 0, og konsollen viser kartplotteren og målerne.
- **10.7 `S.owned`:** blir stående som merket for migreringen i `11-boot.js` (en lagring begynt etter 04.10.2026 har `['trebat']` fra `newState`, så en skiff kjøpt på verftet blir stående); kjøpet i telefonen legger ikke lenger til i lista, og det samme i `addVessel` står i 10.7 til H2 er ferdig. `boottest` 4 OK.
- **10.7 ikonet `sjomann`:** tatt bort (`ui/phone/00-shell.js`).
- **10.7 skiffen (`buildSkiff`):** sløyebordet og blødekaret sto ikke lenger ved setet: skiffrevisjonen 31.10.2026 la sløyebordet over babord ripe ved konsollen og blødekaret på dørken akter om det (`skiff-grunnlag.md`, rad 8), sett i 3D i Ø7. Skjermene var døde fordi `paintPlotter` kastet (over); nå lever de. `buildSkiff` blir, siden `handKit` bygger på den.

## Strøket 06.11.2026 (UI 2, U2-5: Rederi, gren `ccr-91234803-y9yb7j`)

- K9 (Rederi: flåten begynte 0,8 skjermer ned på telefonen og 1,1 på nettbrettet, bak regnskapet og to knapper) fra `docs/planer/ui-2/kartlegging.md` kap. 4: flåten står først i Rederi-appen med ett kort per båt, «Ta roret» som hovedknapp når begge ligger i havn og ellers grå med grunnen, regnskapet som én linje med «Bank ›» under flåten, ingen knapper over flåten. Målt med `kartlegging.py`: telefonen 1,0 skjermer og flåten 0,08 skjermer ned, nettbrettet 1,5 og 0,11 (`docs/systemer/ui-og-telefon.md`, «UI 2, U2-5»).

## Strøket 06.11.2026 (UI 2, U2-1: stripa og de faste sonene, gren `ccr-aee4fa08-paslvj`)

- K4 (boksen vokste 47 px mellom havn og underveis og minikartet flyttet seg), K5 (pilla sa det boksen sa), K6 (tredje linje tom i havn), K7 (minimer-knappene 32×30, målerknappen 31 px) og K13 (veiledningens mål) fra `docs/planer/ui-2/kartlegging.md`: stripa med tre linjer og fast høyde er normalen i stående, boksen er et kort ved trykk, minikartet står fast, pilla `#dockInfo` er borte og linje 3 sier det den sa, dekk-steget peker på `#hud .st.nx`, `hmin`, `plotMin` og målerknappen er 44 px (`docs/systemer/ui-og-telefon.md`, «UI 2, U2-1»). K12 står igjen (10.1, Ø7).

- ~~**Stripa på Jonas' telefon med 3D** (UI 2, U2-1, 06.11.2026): stripa er 73 vw bred og 60 px høy på en 390 px telefon, minikartet 37 vw under den; målt uten 3D i containeren. Ses på telefonen: om bredden dekker for mye av himmelen og landet, hvordan den tomme tredje linja ser ut mens båten ligger stille, og om «…» på lange stedsnavn («Fremme i Kristiansund N 07:34 · …») er greit. I liggende nettbrett og PC er boksens reserverte høyde 196 px (`styles.css`, `--bH`), som gir tom plass under «Kulde» i havn; U2-8 avgjør.~~ Sett 06.11.2026 kveld: for bred (det dobbelte av den gamle boksen). Jonas valgte B: 47 vw, like bred som minikartet, og kartet øverst; bygd og rullet ut samme kveld.
## Strøket 06.11.2026 (UI 2, U2-3: Knappelinja, gren `claude/u2-3-knappelinja-felp6h`)

- K1 (resten: «Mer» sto til sjøs i stående), K2 (viftene Bygd og Verft brakk til fire og én) og K3 (en til tre grå knapper til sjøs uten grunn før trykket) fra `docs/planer/ui-2/kartlegging.md` kap. 4, og 10.1 «Mer» til sjøs i stående etter U2-2: Auto-nav er ute av linja, redskapet er én knapp «Redskap» med vifte bare når båten har settredskap, grunnen står under etiketten på det som ikke kan brukes nå og det som aldri gjelder båten vises ikke, hovedknappen står først, viftene står i rader på høyst fire (fem som to og tre, seks som tre og tre). Målt med `kartlegging.py` i 22 tilstander: ingen «Mer», én rad, høyst fem, Om bord sist (`docs/systemer/ui-og-telefon.md`, «UI 2, U2-3»). «Mer» står igjen bare som vakt etter «Ligg» (Fortøy og Anker slått sammen) når Prai og Ta slep gjør raden for lang.
- 10.7 **«under Beholdning»** i `ui/07c-handbook.js` (dryppet `beh` heter «Om bord», kap. 5 sier «Om bord › Redskap» og «Om bord › Rigg»), `core/10-gear.js` (`rigWrong`, tapt redskap), `ui/10r-sponsor.js` og `ui/05d-plan2.js` sier «under Om bord», norsk og engelsk. Kaibodens kort «Beholdning» står. Ingen gren som gikk, hadde rørt filene (H3 har ikke rørt `05d-plan2.js`).
- 10.7 **`tests/kartlegging.py`, «havn-naust»** måler nå naustets kai (`K.naust`: `S.home = 'vangshamn'`, naustet funnet og `dock(id, 'naust')`, `berthKind` gir `naust`): raden Hvil · Naustet · Om bord. Nye tilstander: Redskap- og Sett ut-vifta, ved egen blåse 50 m, 600 m og 2 km, til ankers, full last fylt til kapasiteten (`K.fill` lå 4 kg under før, så Auto-nav/Til mottaket ble aldri målt).

## Strøket 06.11.2026 (UI 2, U2-2: Om bord, gren `ccr-5cc88064-l54ouc`)

- K1 (seks knapper til sjøs brakk til to rader på telefonen, Beholdning alene øverst) fra `docs/planer/ui-2/kartlegging.md` kap. 4: aldri to rader i stående nå (høyst fem, målt i 17 tilstander med `kartlegging.py`), Om bord sist i alle tilstander, Mannskap og Hvil ute av linja som globale, prikken for krangel og driftsplan på Om bord (`docs/systemer/ui-og-telefon.md`, «UI 2, U2-2»). Resten av K1 («Mer» står til sjøs) og K3 er U2-3 (Auto-nav ut, redskapet som én knapp, grunnen på knappen); K2 (viftene) U2-3; K10 og K11 (Ansatte-siden 55 %, to like tunge knapper per person) U2-7.

## Strøket 06.11.2026 (Ø16 sanntidsreléet, rullet ut i 01c89b6f)

- **Sanntidsreléet (S2 i `docs/planer/sanntid-posisjoner.md`, grenen `ccr-529a099b-0o66nk`)**: reléet `tools/server/rt/server.mjs`, billetten `rt_ticket()`, klienten med 5 Hz/1 Hz og interpolasjon 0,5 s bak i `ui/10h-world.js`, `setup.sh`, `Caddyfile` og `deploy.yml`; `rttest` 12 OK, `sqltest` 135 OK. Migreringen, `setup.sh` og hemmeligheten i Vault gjort av Jonas 06.11.2026, rullet ut samme natt etter hans ja. Det som må måles (ekte nett, lasten S3), står i 10.5.

## Strøket 05.11.2026 (Finnmark kalibrert mot sluttsedlene)

- **Vest- og Øst-Finnmark hadde for lite torsk, mest skrei:** `COD_AREA` i `core/03f-fiske.js` etter kilo per sjarkdag i sedlene 2025–2026 (`fiskerimodellen.md`).

## Strøket 05.11.2026 (garna kalibrert etter ERS)

- **Garna fisket for lite i skreisesongen:** rettet med en skreifaktor på torsken i bunngarn og høyere metning per garn (`redskap.md`, Kalibrering). Utenfor sesongen var de riktige og er uendret for torsken.

## Strøket 06.11.2026 (havsteget H2e, gren `ccr-4a897f45-dtssey`, rullet ut i 377b6c59)

- Kystvakta spurte ikke om minstemål eller merking, og så bare på midten av hvert sett (5.30): på en havbåt sjekker havsjekken posisjonen langs hele lina, merkingen, fartøykvoten, bifangsten og en stikkprøve mot minstemålene (5.30b i `kvoter-og-regler.md`).
- Båthandelen viste bare skrogets pris ved kjøpsknappene for autolineren (57,4 og 70 MNOK mot 202,8 og 215,4 MNOK betalt), med «Uten hjemmel … bifangst» under, og fanen Havfiske sa at båtene ikke kunne kjøpes (`baater.md`).
- Havbåten bunkret med kystbåtenes 90 l/min, så 180 m³ tok over et døgn (`PUMP.hav`, `havner-og-mottak.md`).
- En havbåt kunne ikke losse ved et havmottak (`havOnly`, Avaldsnes): `startLanding` og Lever-siden spurte bare `pt.mottak` (`plantFor`, `havner-og-mottak.md`). Feilen var der fra H0.
- Når du sovnet om bord på havbåten, sa loggen og søvnskjermen at båten drev, mens lagene arbeidet videre (`folk-om-bord.md`).
- Båtens egen kran ved lossingen var bare sett i Vannareid: `h2dshot` del 8 ved mottakene i Båtsfjord, Tromsø, Ålesund og Bergen.

## Strøket 06.11.2026 (havsteget H2d2, gren `ccr-29346d8a-qz1f9z`, rullet ut i b496da28)

- Autolineren satte lina uten noe over hekken (H2d1): settingen har nå lina med egnede kroker ned slisken, stengene, dreggene og blåsene over hekken (5.67 i `redskap.md`).
- Lagene på vakt på autolineren sto på de gamle plassene og delvis oppi haleren, og ingen gaffet fisken (H2d1): gafferen og den ved krokrenseren står i haleplassen, resten er inne, og fisken gaffes inn og sklir i renna.
- Lossingens pall hang i lufta ved kaikranens tupp nesten 4 m fra luka, fordi kaikranen ikke når luka på en autoliner (H2d1): pallene kommer opp fra rommet gjennom luka på båtens egen kran, med lossegjengen ved den.

## Strøket 05.11.2026 (havsteget H2d1, gren `ccr-87bd2cf3-hnz2ak`, rullet ut 06.11.2026 i b496da28)

- Lossingen på paller hadde en enkel pall (`PM.palF`) og ingen luke (H2b): Blender-pallen med film på pallegaffelen og lasteluka med lokk er i H2d1 (5.66 i `redskap.md`).
- Sidefeilen «map: mask block 94,18 has no pack» på autolinefeltet nord for Loppa i 3D (`groundStep` i `view3d/17-draw.js` leste landmasken der simuleringsruta manglet maskeblokka): faller nå tilbake til landandelen (`3d-verden.md`).

## Strøket 05.11.2026 (havsteget H2c, gren `ccr-94300c4c-ssnrxm`, rullet ut i 493c636)

- **10.2 Ligge bi i uvær, Driftsplan 2:** havfartøyene på planen gikk til kai i uvær med planens kystgrenser. Nå arbeider de under planens grenser, venter ved lina over dem og ligger bi over sine egne (`plan2Wx`, `plan2WorkStop`, `05-vessels.js`).
- **H2b: Driftsplan 2 kjente ikke lagene:** planen krevde utnevnt skipper og styrmann i `S.crew`, som havbåten ikke har. Nå går planen med lagene uten deg om bord (`plan2CrewWhy`, `plan2Check`, `plan2WatchTick`).
- **Hjem er mottaket:** `plan2LegOk` sa at leia mellom to like steder gikk over grunt vann («Leia mellom Vannareid og Vannareid går over grunt vann»), så en plan med hjem ved mottaket kunne ikke lages. Gjaldt kystbåtene også.
- **Lossemeldingen sa «i dag»** om en sluttseddel to døgn fram (`mottakWhen` regnet dagen fra lossingens slutt, ikke fra nå).
- **`plan2State` opprettet en tur** (`tripOf`) når siden regnet planen, så åpent og lukket spill kunne få ulike turer; `driftsplan2test` S9 (lukket spill midt i) var rød to ganger med den og grønn etter rettingen (S9 ligger nær grensen: 1,8 % på kr mot 3 %).

## Strøket 05.11.2026 (spilltest 3, Jonas' valg V1–V8)

- U1, U2, U4, U8, U12 og K3 bygd etter valgene (`docs/systemer/rettelser.md`). K2 (lina under kalibreringen) rettet etter ERS. K1 og «Lofoten i mars er tynn etter B2–B4» (10.5): ikke hevet, fordi kildene viser at Lofoten er tynn også i den ekte verden (`docs/systemer/fiskerimodellen.md`).

## Strøket 05.11.2026 (spilltest 3: F1–F7, U3, U5–U7, U9–U11, gren `ccr-9c21028c-lptg24`)

- F1–F7 og U3, U5, U6, U7, U9, U10, U11 fra `docs/playtest/rapport-3-redskap.md` er rettet (658bc77..3031f15, flettet inn og rullet ut 05.11.2026 etter Jonas' ja); hva og hvor står i `docs/systemer/rettelser.md`. U1, U2, U4, U8, U12 og K1–K3 venter på valgene i `docs/planer/spilltest3-valg.md`.
## Strøket 05.11.2026 (Ø6 funn 2–5 og 8–15, sikkerhetsgjennomgangen)

- **Funn 2–4** (068b7660, `supabase/migrations/20261105130000_guest_world.sql`, kjørt av Jonas): gjestenes landinger og fangst teller ikke i kvoten for åpen gruppe, markedet, cellene og sesongtoppen før kontoen er registrert, og `guest_merge` tar dem med; `land_put` avviser landinger foran den felles klokka, regner året selv og renser havn (med ÆØÅ for Østfold) og art. `sqltest`.
- **Funn 5 og 14** (acdaf0db, `20261105140000_liv_owned.sql`, kjørt av Jonas): butikken er stengt, aldri gratis, på spillets egne sider uten skyen (`pubHost()`); `pos_put` deler betalte malingsdesign bare når kontoen eier dem; `#seed` virker bare på en lokal testserver. `kjoptest`, `sqltest`, prøvd med detstorebla.no pekt til testserveren.
- **Funn 8–12 og 15** (656da4d2 og 8a36df67, `20261105150000_rydd.sql`, kjørt av Jonas): autofix-PR-er som viser til en tilbakemelding, venter på Jonas; tak på `tm_error` og `tm_perf` som vokser med de aktive spillerne, og på en hendelses data; en gjests kaiplass viker for en konto; delte fangstmerker uten haill; `anon` kan bare kjøre `sp_now`, `tm_error` og `tm_perf`; fire tabeller stengt; CSP i admin-siden; Caddyfile og `setup.sh` strammet inn. `sqltest` 133 OK, `sharetest`, `admintest`.

## Strøket 05.11.2026 (Ø6 funn 1 og 13, b5289877)

- **Lagret XSS i admin** (funn 1 i `docs/planer/sikkerhet-skyen.md`): `fbMeta` satte tilbakemeldingens `meta.pos` rett inn i HTML-en. Nå bare to endelige tall. Prøvd i Chromium mot admin i demo-modus: før rettingen kjørte skriptet, etter ikke; 800×1280 og 1280×800, ingen sidefeil. `sqltest` 127 OK med en ny sjekk av `pos`, `admintest` 4 OK. Databasen hadde ingen tilbakemelding med annet enn tall i `pos` (113 lest). Migreringen `20261105120000_fb_meta.sql`, som renser `pos` i `fb_send`, kjørte Jonas i SQL Editor samme kveld; bekreftet i databasen (ny kropp, `authenticated` kan kalle den, `anon` ikke).
- **Funn 13:** tittelen i `daily()` escapes, og agentens PR-lenker blir lenker bare til `https://github.com/`.

## Strøket 05.11.2026 (Ø2 Testriggen, `docs/planer/okter-etter-backloggen.md`)

Ø2 rettet testene, ikke spillet. Hver linje under er testens feil eller tid i testen; det som er spillets, står i 10.1 og 10.7.

- **`penshot` rød 28.10.2026 («GL errors» 1282):** kom ikke igjen. Testen skiller nå GL-feil fra starten og fra vimplene (`getError` gir den første siden forrige kall, fra alt som er tegnet); begge 0 og 4 OK i Ø2.
- **`maptest` var en tidsrace:** testen holder nå spillets `tick` for hele turen og spiller resten av `CATCH_LEFT` selv, slik `tick()` gjør; 5 OK. Bare i de 1,5 s pakken holdes tilbake slippes løkka (sammenslått 05.11.2026), så sjekken «klokka står mens pakken er borte» prøver `tick()` selv og ikke holder av seg selv.
- **`vessel3d` går ut på tid i `run.py`:** grensen er 4 500 s i `LONG` (rundt 60 minutter alene i skyen).
- **`drifttest` scenario 6 var ustabil:** `DT.run` stepper selv, men slapp løkka hvert 120. minutt, og spillets `tick()` spilte ekstra minutter etter veggklokka imens. Nå holder testen løkka (`TAB.held`) mens den stepper; 15 OK to ganger på rad. (Den gamle planen tas ut i Ø12 del 8, og testen med den.)
- **`quotatest` var rød på kvotesamarbeidet (`paid: False`):** testens feil. Kvotepartneren får betalt («… fikk 4 851 kr for torsken på kvoten hans»), men linja står nå femte fra slutten av leveringen (lotten, mannskapets replikk og ferskfisklinja kommer etter), og testen leste bare de tre siste. Nå leser den alle linjene fra leveringen; 17 OK. Ingenting å rette i `03d-quota.js` (planfila sa Ø10).
- **`turtest`, `selfcrew` og `driftsplan2test` S9:** turtest (27 OK) og selfcrew (18 OK) grønne to om gangen med frø. S9 var rød ved siden av en annen test (kg 1 393 mot 1 221) og grønn alene (62 OK, 0,3 % fra hverandre): den sammenligner en åpen kjøring med en lukket, og under last kommer simflisene inn mellom andre bilder. `driftsplan2test` går nå alene (`SOLO` i `run.py`). Om fangsten bør avhenge av når flisene kommer, står i 10.1.
- **`cloudtest` røde på grunnbygget (3 linjer):** testens feil. «nothing is sent» og «with the WorkOS token» falt på `sp_now`, sponsorlista som med vilje hentes uten konto (`ui/10r-sponsor.js`, M7 02.11.2026); «a server without the looks yet» fikk et ekstra `pos_put` med `lk` fra spillets egen `worldTick` ved siden av testens. Nå er `sp_now` unntatt, og flere kall med `lk` før det uten tåles; 33 OK. `pwatest` var rettet 04.11.
- **`cloudtest` rød én gang (to `save_put2`, 30.10.2026):** ikke sett igjen; trolig samme slags kappløp med spillets egne kall. Historikken (`run.py historikk`) teller den nå.
- **`driftsplan2ui`, `anchortest` og `fleet2test` var ustabile uten frø:** grønne med frø i parkjøringen 05.11.2026 (22, 9 og 16 OK). Følges i historikken.
- **`docktest` rød også alene (13 FEIL på viftene):** testen trykket på `#obGo` etter 1,5 s fast, og modalen «Båten etter far» ble liggende over dokka (`elementFromPoint` ga `#modal`). Nå starter den med `boot(pg)`; 96 OK. Det samme forklarer trolig «kan feile ved siden av en annen test» (30.10). Vifta ventes nå på (inntil 4 s) i stedet for 200–250 ms fast (sammenslått 05.11.2026), for «kan feile ved siden av en annen test».
- **`ordtest` var utdatert:** skrevet om mot oppdragene. Bestillingen tas under Bygd, Oppdrag i dokka (som `booktest`), leveres ved mottaket, en frist som går ut koster ry, og varmedressen kjøpes i Elektronikk og haler; 7 OK, i `LITE`.
- **`tabtest`, `crewwalk`, `boottest`, `fleet2test`, `streaktest` røde på `BrokenPipeError`/`ConnectionResetError`:** testserverens egen traceback når siden lastes på nytt mens en pakke er på vei. `_env.py` tier om dem nå; tabtest 17 OK.
- **`kjoptest` rød på «a cancelled payment» og tidsavbrudd i steg 2:** to kappløp. Oppstartens egen `shopStart` kunne svare «ikke klar» etter testens «klar», og toasten «Kjøpet ble avbrutt» ble byttet ut før testen så på den. Nå venter testen på oppstartens svar og samler alle toastene; 7 OK.
- **`synctest` «the tablet takes the game back by itself»** (rød i regresjonene 05.11, fra den andre Ø2-økta, `ccr-o2-tillegg`): telefonen hadde lagret etter at den tok spillet, så nettbrettet tar den lagringen, og `cloudTake` laster den med en omlasting av siden. Testen ventet 30 s uten å tåle omlastingen og var rød på `held: true, gate: true` med `active_name` riktig. Nå venter den inntil 120 s gjennom omlastingen og den nye starten. Alt OK.
- **`driftsplan2ui` «Hent redskapet»** (`ccr-o2-tillegg`): rød én gang i økta på det gamle bygget fordi juksingen går over timen sin mens karet er fullt og dekket står (40 min ved middag), så lina sto ikke i sjøen innen 720 steg. Fristen er nå 1 200 steg, og testen holder spillets løkke (`TAB.held`) som `drifttest`. 22 OK.
- **`teleport3d` på et bygg uten øyene** (`ccr-o2-tillegg`): steder uten fjernpakke i bygget gir `HOPP` i stedet for rødt (over, «`teleport3d` og `deckshot` i SwiftShader»).
- **`deckshot` kan kjøres for noen båter** (`KYST_DECK=…`, `ccr-o2-tillegg`) og skriver kranens stilling per scene; årsaken til den røde kranen står under «Spillarbeid som venter».
- **`run.py utenfor`** lister testskriptene som ikke står i noen liste (10.7).
- **Grensjekken i `/okt-slutt` punkt 5 ga sju falske treff:** `.claude/skills/okt-slutt/unmerged.py` ser nå på koden (linjene commiten la til, eller de nye navnene den innførte), ikke bare meldingen. 05.11.2026 gir den bare spilltest 3 (`ccr-9c21028c-lptg24`).
- **A5 historikk for ustabile tester** (`docs/planer/verktoy-fra-game-studios.md`): `run.py` skriver `tests/historikk.tsv`, i git med `merge=union`, så øktenes kjøringer blir tatt vare på og legges sammen ved fletting (sammenslått fra de to Ø2-øktene 05.11.2026), med om testen gikk ved siden av en annen og første røde linje. `python3 tests/run.py historikk` viser kjørt, røde, mønsteret, hvor mange av de røde som kom ved siden av en annen test, og «ustabil» bare når samme commit var både grønn og rød (`docs/systemer/testing.md`).
- **`gfxtest` «a camera that is not a number is sent once»** (sammenslått 05.11.2026): så lenge kameraet er NaN, står bildene nesten stille under SwiftShader (ett bilde på 118 s i en av kjøringene), så 30 s fast var ikke nok. NaN settes nå på nytt hver runde til spillet har sett det (`GFX.nan`), kameraet settes tilbake med en gang, og testen venter inntil 120 s og så 30 s til etter at kameraet er tilbake. Testen skriver hvor lang tid det tok. `cloudtest` slipper bare gjennom en `sp_now` uten token og uten innhold; en som bar spillerens token, ville telle.

## Strøket 05.11.2026 (PR #42 og de gamle PR-ene, Ø1 i `docs/planer/okter-etter-backloggen.md`)

- **Fire verft i Sverige** (10.1): de fire verftene ved Strømstad («Verft verft») er tatt ut av `steder.json`, og `steder.py` dropper steder sør for 59,2° N uten norsk poststed (ce056730). Unntakene i `soner.test.mjs` og `sonetest.py` er fjernet, `port-regions.json` skrevet på nytt. Ett verft uten poststed står igjen på Varangerhalvøya (i Norge) og heter «Verft verft».
- **Noen få leibiter i NPC-rutene skjærer et hjørne av land** (10.1): rettet i `tools/map/npc.py` (eb669fe7, `npc-trafikk.md` 4.16). Bygd fra spillpakkene: etapper over 25 m-masken Tromsø 13 → 0, Bergen 32 → 0, Bodø 29 → 1, Hammerfest 6 → 0. Kommer ut med neste kartrelease (Ø13); til da har pakkene de gamle leiene.
- **Hvite firkanter på sjøen bak de andre båtene på Adreno** (tilbakemelding #110 og #111): PR #42 (`fb/auto-2026-11-04-skum-nan`) er flettet inn etter Jonas' ja (5.20e i `vaer-og-hav.md`). Porten stoppet den 04.11.2026 fordi `f1test` og `gfxtest` var røde med rettingen. På arbeidsgrenen 05.11.2026 var `f1test` grønn med rettingen. `gfxtest` var rød én gang med rettingen og grønn én gang uten, og så grønn i begge byggene: meldingen «3D NaN i kameraet» kom etter et halvt sekund i begge. Sjekken er tidsavhengig (se 10.6). Skyggeleggerfila var ikke endret i arbeidsgrenen siden PR-økta kjørte `skytest`, `sea3d`, `lighttest`, `dbg23o`, `wetshot` og `sunshot`, så de er ikke kjørt på nytt. **Må ses:** kjølvannet bak de andre båtene på et Adreno-nettbrett; PR-økta så et lyst, rett avgrenset bånd bak båten i SwiftShader i stående format.
- PR #18 (lav grafikk høyst rundt full HD) og #19 (tredje og fjerde mann ved linehaleren) er lukket etter Jonas' valg 05.11.2026. De endret `view3d.js` og `05-phone.js`, som ble delt 26.10.2026. PR #33 er lukket fordi innholdet alt var i arbeidsgrenen.

## Strøket 05.11.2026 (havsteget H2b, gren `ccr-99204901-f1vpx2`, rullet ut i d5d6b4c)

- Krokbytte om bord (fra H2a-lista): mannskapet bytter om lag 5 % av bruket i døgnet idet lina kommer inn (4d67201, 0f1e8ee).
- Frysebåtene landet i kar på 300 kg (10.1, over 1 300 løft for en full båt): de lander nå på paller på om lag 1 t, 10 t i timen (4d67201). RSW-båtene står igjen i 10.1.
- Havlandingene i lukket gruppes lotteoppgjør med enkeltfolk: havbåten har nå to anonyme skift som deler etter § 6 (640bd64).

## Strøket 05.11.2026 (havsteget H2a, h2-autoline)

- En setting som ble stoppet halvveis (`gopAbort`), mistet det som ikke var satt ennå: stamper, garn eller teiner og agnet. Nå kommer det om bord igjen (`gearUnset`).
- `vesseltest` «no code branches on a vessel type name» (arten snøkrabbe, `sp === 'snokrabbe'`): testen skiller nå arten fra båttypen.

## Strøket 05.11.2026 (havsteget H1b R8, h1b-r8, rullet ut 05.11.2026)

- Autonav fant ingen rute fra Tromsø til Isfjorden utenom mars–mai, og ingen fra Bergen til havet vest for Shetland (`lnetExit`, 4.12h i `autonav.md`).
- Rutepanelet sa ikke fra når dieselen rakk ut til havs, men ikke tilbake (4.12i).
- Kuling langt ute: den første kaia med rute ble tatt, ikke den korteste (Sentralbanken 481 → 319 nm).
- Kompasslinja i stående format: tallene løp inn i hverandre (4.11n i `3d-verden.md`).
- Kuling langt til havs: båtene løp opptil 676 nm til nærmeste kai; nå ligger havfartøyene og båtene langt fra kai bi (Jonas: «Mange av de større havfiskebåtene er laget for å kunne være ute i orkan … du får ta en vurdering»; 4.12j).
- towtest: slep ved Svalbard fra Tromsø; nå Kystvakten fra Longyearbyen (Jonas).
- «3D ved store γ og k» fra planens kap. 5: prøvd i R8 (havshot), ingen feil (4.11n).

## Strøket 05.11.2026 (Driftsplan 2: U11 og U4, gren `ccr-3d7eb5bf-vgz41n`)
- U11: din egen hvile på planen startet ikke av seg selv ved rorbu eller naust, og avgangen ventet på «Hvil i naustet …» også mens spillet var lukket (0ff92d4). U4: Pause lot båten fiske videre og viste «I dag ←» (71d32f0). Testet med `driftsplan2test` (S1–S19 og S9 grønne), `driftsplan2ui`, `driftsplan2gui` (95 OK; de 4 røde er U6 og U7) og enhetstestene (1031 OK), bare rundt Senja.

## Strøket 05.11.2026 (Driftsplan 2: valgene etter GUI-gjennomgangen, gren `ccr-5e1ba2f4-pusvyd`)
- U9 (start uten blåsesett), U13 (grunnene som veier), U1, U7, U6, P1, P2, Pause ankrer der det går, U8, U14, P7, U2, U3, U5, U10, U12, P3, P4, P5 og P6. Testet med `driftsplan2gui` (99 OK; S16 rød på naustet i Finnsnes, rettet og grønn alene), `driftsplan2test` (62 OK), `driftsplan2ui` (22 OK), `driftsplan2map`, `worktest`, `dockrow`, `navbarshot`, `uishots` og enhetstestene (1063 OK), bare rundt Senja.

## Strøket 05.11.2026 (Driftsplan 2: GUI-gjennomgangen, F1–F7, gren `ccr-3d7eb5bf-vgz41n`)
- F2: dagdrift med rorbu som hjem gikk ut igjen hvert kvarter hele natta (cda7ca73). F7: negative timer og «i kveld» om en trekking neste morgen i dagen (1ab22044). F1: «Til Mannskap-siden» ble stående på Driftsplan (19e5c83e). F3 og F4: fangstlista og dokka over skuffen (3e2985b1). F5 og F6: «Tøff» over båtens grense og norske ord i den engelske utgaven (2163b9ab). Testet med `driftsplan2gui` (94 OK; de 4 røde er U6 og U7), `driftsplan2test` (58 OK), `driftsplan2ui` (19 OK), `driftsplan2map` (10 OK), `dockrow`, `navbarshot`, `uishots` og enhetstestene (1026 OK), bare rundt Senja.

## Strøket 05.11.2026 (havsteget H1b R7, h1b-r7, rullet ut 05.11.2026)
- **Autonav over en holme på Sunnmøre** (CI «Autonav langs hele kysten» rød etter utrullingen av R6 og R7, paret mM416 → mM2187): `legRuns` leser nå `isLand` på det åpne havet (4.12g i `autonav.md`). Alle 301 parene grønne lokalt; Tromsø–Isfjorden 3,4 s mot 2,9 s uten rettingen, her i skyen.
- **`routetest` rød siden R6:** testen leste havrutene (`hav` i `routes.json`) som en tegnet rute. Rettet i testen; 43 OK.
- **Ingen havn, verft eller butikk på Svalbard:** Longyearbyen har nå verft (diesel) og utstyrsbutikk etter regelen i `docs/handelssteder.md`, havna har ledige plasser, og mannskapet flyr til og fra Tromsø med billett og reisetid (`lybtest`).
- **Kuling ved Svalbard sendte båten hele veien tilbake til fastlandet:** nærmeste kai er nå i Longyearbyen.

## Strøket 05.11.2026 (havsteget H1b R6, h1b-r6, rullet ut 05.11.2026 med R7)
- **Autonav over åpent hav var svært treg** (funnet under R5): 80 km nord for Finnmark tok 2,3 s og 400 km 8,8 s for ett rett strekk; nå 0,1 og 0,3 s (4.12g i `autonav.md`).
- **Isen gjaldt ikke NPC-havflåten**: nå stenger den felt og leia går rundt (4.17b i `npc-trafikk.md`).
- **NPC-havflåten regnet 14 av 164 felt som borte**: nå ingen (192 feltpunkter).
- `havflaate.py` leste GEBCO-dybden (`deep`, `u8p` fra R2) som rene bytes; nå gjennom `pack.read_layer`.

## Strøket 04.11.2026 (3D-nivået og porten, PR #44 og #45)
- Auto senker 3D-nivået på en enhet som har tapt konteksten, krasjet eller hengt i 3D (Jonas: «3d nivå skal senkes automatisk om det må det»), PR #45, `qdowntest`.
- Porten for automatiske rettinger (`tools/autofix/gate.py`) teller ikke lenger rettingens egne skjermbilder i `docs/pr/<gren>/` som 1998 linjer (Jonas: «porten for automatiske rettinger skal slippe gjennom skjermbilder»), PR #44.

## Strøket 04.11.2026 (havsteget H1b R5, ccr-h1b-r5-is, rullet ut d008df9)

- `klima.yml` og `tidevann.yml` har fått vakten mot gjentatte releaser (`tools/ci/seen.py`), som `is.yml` og `dybde.yml`. Utrullingen av R5 startet dem på nytt og lager `klima-9` og `tide-9`, som ikke brukes (`src/data` har `klima-8` og `tide-8`); den neste kjøringen lager én release med merket, og deretter stopper de.

## Strøket 04.11.2026 (båtnavnet, ccr-bf5ccf26-rci1bj)

- Båtnavnet i en stygg skrift og tilsynelatende tilfeldig plassert, over registreringsmerket på trebåten: nå i blokkbokstaver på styrhustakets kant foran og på hekken med hjemmehavnen under, svart eller hvitt etter kontrasten, aldri i baugen (`baater.md` 4.23, `tests/unit/navn.test.mjs`).

## Strøket 04.11.2026 (fiskekar på dekk, `docs/planer/fiskekar-dekk.md`)

- Båtene uten lasterom hadde ett lite kar for hele kapasiteten (snekka) eller ingen (trebåten). Fyllingen hoppet i lag på seks, isen gikk gjennom karveggen nede, og fisken var like lang uansett art. Karene forsvant fra dekk når lossingen startet. Nå: hvite kar på 500 kg etter kapasiteten, fisk for fisk uten clipping, og karene løftes i land med stropp.
- Iskassa dukket opp ved pakkeren når han begynte å ise. Nå står den fast på dekk.
- Bløggekaret sto tvers over båten fra sløyebordet, og på skiffen og trebåten sto fiskeren inne i det. Fisken i det lå utenfor karveggen. Nå står det ved bordet, og fisken ligger i blodvannet i karets mål.

### Nytt 04.11.2026
- Ingen figur om bord hekter stroppen på karet ved lossing (krokene trekkes ut til hjørnene mens kroken senkes). Ikke målt at folkene aldri kommer borti karene i alle stillinger.
- `turtest` (rutetavla på liten tank) var rød én gang og grønn ved ny kjøring. Den avhenger trolig av klokka.

## Strøket 04.11.2026 (havsteget H1b R3, ccr-h1b-r3-svalbard, rullet ut d75e7b4)

- `kart.yml` og `gebco.yml` startet når en sammenslåing i arbeidsgrenen endret filene deres (10.7): `tools/ci/seen.py` stopper nå en kjøring når releasen alt er laget av de samme filene (`kart.yml`, `gebco.yml`, `s2.yml`, `dybde.yml`, `sjomerker.yml`; 4.9d).
- Bakken på Svalbard, Bjørnøya, Hopen og Jan Mayen var grønn som på fastlandet (10.3): satellittfargen og arealdekket (4.9d).

## Strøket 03.11.2026 (havsteget H1b R1, ccr-f23363d4-rx3fvy, rullet ut 04.11.2026 sammen med R2)

- `harbourtest` rød på Finnsnes: testen forventet båten en halv bredde fra den gamle kaifronten, men kaia bygges ut til båten (`quayOut`). Testen er rettet (80a772e).
- `vesseltest` rød på `03d-quota.js:301`: `sp === 'snokrabbe'` sammenlignet en art med samme navn som en båttype. Det er nå et oppslag i tabellen `HAVF_SP` (6e116a2).
- `sidetab` rød i liggende format: lista ble målt mens den fortsatt gled ut. Testen venter nå til den står stille (943aa46).
- `autonavtest`, `npctest` og `havflaate` er grønne med hele kysten (kart-28). De er bare røde uten den, som `testing.md` sier.

## Strøket 04.11.2026 (Autonav gjennom land ved Tufjord)

- Laget på `ccr-664fd66b-ftggff` (4c1c9379) og aldri flettet inn; flettet inn i arbeidsgrenen 05.11.2026 i Ø1 (8f503066). Isen i `leiaRoute` (havsteget H1b) følger nå `LEIA_RUN` som tidevannskreditten. Stikkprøve etter flettingen (veien inn, nærmeste avstand til land mer enn 120 m fra havnepunktet): Tufjord 22–25 m, Kristiansand 28–134 m, Bergen 24–100 m, Bodø 23–25 m, Hammerfest 41–75 m, Båtsfjord 85–113 m; en rute mellom to havner på hvert sted uten land, nærmeste avstand inne i havnene 16–49 m (Bergen verft–Florvåg verft 16 m, havnas egne punkter).

- Båten seilte i 3D oppå fjæra på vei inn til Tufjord (video fra Jonas): havnas vei inn (`approachPath`) gikk 1 m fra kystlinja. Nå holder veien inn seg ut fra land der det er plass, og utrettingen og strammingen holder 20 m fra land inne i havnene (`docs/systemer/autonav.md` 4.12k). Over alle 372 havnene: under 5 m fra land 111 → 3 havner, 0,95 % lengre veier inn, ingen havn mistet veien.
- Tidevannskreditten (og frisonene for hindringene) ble liggende igjen etter to Autonav-ruter som overlappet (`LEIA_RUN`, `autonavtest` 9a).
- `harbourtest` var rød på «every coastal vessel type lies alongside each quay face» (Finnsnes-kaia) da rettingen ble laget 04.11.2026. Etter flettingen 05.11.2026 er den grønn (11 OK); rettingen av testen (80a772e) kom inn i mellomtiden.

## Strøket 03.11.2026 (havflåten og havsteget H0, ccr-6829f3d4-kl3gp4, rullet ut 595de50)

- Nota og snurrevaden i 3D for havflåten (ad65c37), levering ved mottaket som tar fangsten (50ba30a, 836aafa), garnet og lina under vann (3064ac9), havfiskefartøyene jukser ikke (08125db).
- Havsteget H0: mottakene for havbåtene, prisene for havartene og sjøfryst fisk, havmottak i Rypefjord og Fiskarstrand øst (08d8f20, 3899559, 4f5fa88).

## Strøket 03.11.2026 (hakking, tilbakemelding #106-#109)

- **Hakking ved høy bildefrekvens** (#106): bildeklokka `frameClock` og `WALLF`/`wallNow` er inne igjen (`view3d/24-cinema.js`, `core/01-world.js`). Skumfeilen fra 02.11 var det første bildet etter at 3D vises eller slippes (`show`, `hold`): det ble målt fra kallet rett før, en brøkdel av et millisekund, og snittet `FPS.v` startet på tusenvis og brukte et minutt på å komme ned under SwiftShader. Første bilde teller nå som 1/60 s (`lastF = 0`). `#rawclock` satte `WALLF` på feil skala (uten `FCLK.off`), nå står den av der. Skum ved 21/30 m/s: 10,2/46,0 % mot 8,0/48,5 % på grunngrenen (samme måling). Ikke prøvd i ekte Firefox på 240 Hz.
- **Firefox og Opera på Android hakker** (#107-#109, 27-35 fps også på 3D-nivå 0): et kort på innlastingen anbefaler Chrome eller appen fra Chrome (`BRWTIP` i `ui/10p-install.js`, én gang i døgnet, `#brwtip` viser det overalt). Følg med på `brwtip_show`/`brwtip_go` og bildetakten for `opera`/`firefox` i telemetrien.

## Strøket 03.11.2026 (Oppdrag 2: K2 Kystkartet og U1 Ukas fangst)

- K2 Kystkartet bygd: fanen i Milepæler, laget i sjøkartet (av som standard, går av ved rute og 3D, Jonas: «Det blir bare støy») og trinnene i `ACHL` (5.58 i `samlinger-og-kultur.md`).
- U1 Ukas fangst bygd: søndagskortet, bildet, Sesong-appen og pushen søndag kveld (5.59 i `haill-pub-og-bonus.md`).
- Røde i `run.py changed` som ikke kommer av endringene: `autonavtest`, `npctest`, `etikett`, `vectest` og `routetest` krever hele kysten i `tools/map/out/game` (finnes ikke i økt-containeren); `sidetab` («land a tap slides the list off») var rød også før; `charttest` er tegnetiden over.
- Måles: `uke_card` og `uke_share` (andel som deler), og om pushen søndag 19:00 åpnes oftere enn mandagspushen gjorde.

## Strøket 02.11.2026 (lasteskjermen)

- Kortene («Båten etter far», «Mens du var borte») og meldingene (kystradioen, folk på land, «Laster 3D-terreng …») kom opp oppå «Laster kysten …». Nå venter de til lasteskjermen er borte (`loaderGone`, `body.booting`).

## Strøket 01.11.2026 (tilbakemelding #106 og kartplotteren)

- **Havet nær båten glatt på Windows** (#106): mellomsjøen på nivå 1 (`docs/systemer/vaer-og-hav.md`). Står igjen: ikke prøvd på ekte Direct3D; følg med på «3D mellomsjø feilet» i feilloggen.
- **Kartplotteren uten kart til spilleren zoomet ut**: `chartCompose` tegner foreløpige fliser på nytt når pakkene er inne, uansett hvordan de kom (`docs/systemer/kartplotter.md`).

## Strøket 01.11.2026 (tilbakemelding #105, hendene)

- **Mannskapets hender var speilvendt** (tilbakemelding #105): tomlene pekte utover på rekka. Rettet i `handMeshes` ved å bytte `hL_`/`hR_` (se `docs/systemer/folk-om-bord.md`). Står igjen: `tools/harbour/hender.py` bør få tommelen på −x på høyre hånd neste gang hendene bygges i Blender, og byttet tas bort samtidig.

## Strøket 01.11.2026 (L1, båtene ved ekte kaier, b3fd4d0 og b0b0135)

- **NPC-båtene lå i fjæra og på strandskråningen** (Jonas' bilder fra Finnsnes 01.11.2026; Senja-flåten uten graving, kystflåten med `npcPits`): en båt ligger bare ved en kai som står i 3D (`quayReal`), flytebrygge og bøye bare under 11 m og bare inne i havna, enhetenes kai åpen utenom plassene (`faceReserved`), og båter uten plass vises ikke i havn. `npc-trafikk.md` 4.16b-L1. Målt i Finnsnes, Tromsø, Bodø, Bergen og Båtsfjord.
- **`unitNear` på 60 m rundt enhetens midtpunkt** holdt hele mottakskaia fri for NPC-båter; nå bare blokka, bassenget og de to plassene (`unitHit`).

## Strøket 30.10.2026 (målingen av oppdragene, sesongflyttingen i etapper)

- **Sesongene var bare nyheter** (gap-analysen punkt 7, A2): felles tavle per hendelse med `ev_top`, landinger merket med hendelsen, merke og premie ved avslutning (`EVENTS` i `09c-seasons.js`, `evTop`/`evCloseTick` i `10h-world.js`, kortet i `06d-season-folk.js`). `eventtest`.
- **Oppdragene var alene** (gap-analysen 3.5): andres spørsmål om slep står som kort øverst på tavla med «Hjelp» (`turAskCards` i `05f-turer.js`, `pttake`/`ptgo`/`ptdrop` i `14-act.js`). `ptowtest`.
- **Ingenting skjedde underveis i oppdragene** (gap-analysen 3.2): ett middels eller langt oppdrag får én hendelse fra simuleringen (mottaket ringer etter mer, tips på VHF fra fiskemodellen, varselet skjerpet med havnetid som ikke teller) (`turEventRoll`, `turEventFire` i `09g-turer.js`). `turtest` sjekk 17.
- **Oppdragene uten avsender og hukommelse** (gap-analysen 3.1): bestillingene kommer fra bestyreren på mottaket, som sier noe når de tas og leveres og husker hvor mange, og fra tredje legger hun ei bestilling til båten (`turManager`, `turManagerSays`, `turAsk` i `09g-turer.js`). `turtest` sjekk 16.
- **Terskelen inn på oppdragene** (4 av 14, «turte ikke», gap-analysen 3.3): det første oppdraget legges klart etter første levering, litt post til nabohavna med ei uke på seg og ingenting tapt om den går ut (`turFirst` i `09g-turer.js`, kortet i `05f-turer.js`, drypp i `07c-handbook.js`). `turtest` sjekk 15. Les av i hendelsene: andel med `tur_take first` som tar et oppdrag til innen sju dager.
- **Sesongflyttingen gikk ut på tid uten utfall** (7 av 11, gap-analysen 3.4): nå tre etapper med en tredel av belønningen hver, det betalte beholdes når uka er ute, og oppdraget står som «delvis» (`turStages`, `turSesongStage` i `09g-turer.js`, kortet i `05f-turer.js`). `turtest` sjekk 6 utvidet.

- **Oppdragshendelsene kunne ikke skilles** (gap-analysen punkt 3.7): `tur_fail` sa ikke om oppdraget ble gitt fra seg eller gikk ut på tid, tavla sett ble ikke målt, og et `tur_take` kunne ikke kobles til sitt `tur_done`. Nå `tur_show`, `id`, `allow`, `frac` og `how` (`09g-turer.js`, `05f-turer.js`), og admin-tabellen viser dem (`20261030120000_tur_how.sql`, må kjøres). `turtest` sjekk 14. Grenen `claude/quest-mechanics-engagement-u12mlw`.

## Strøket 28.10.2026 (skatten for AS med forskudd fra før terminene)

- **CapteinAdrian ble trukket 795 941 kr i forskuddsskatt** (67 226 kr 1. april og 728 715 kr 1. juli i spillåret 2027) etter reglene før 27.10.2026: 22 % AS-skatt av 3,62 millioner kroner i overskudd så langt i året. Regnestykket var riktig etter de gamle reglene. Gjennomgangen fant en feil i de nye: forskuddet et AS hadde betalt før terminene, ble ikke regnet med ved årsskiftet, så selskapet ville betalt årets skatt én gang til i februar og april, og skattekontoen satte av for mye. Rettet i `txClose`, `taxOwed`, selskapets terminer og `taxPlan`; `skattetest` har tilfellet.
- **Gjennomgangen av ENK-fasen og overgangen til AS** (Jonas: «Om noe er urealistisk eller feil må vi gjøre opp for oss»): fire feil rettet, og ett oppgjør. (1) Stiftelsen delte året; en skattefri omdanning virker fra 1. januar, så hele året er nå selskapets, og ENK-forskuddet regnes med. (2) Dager på fiske telte bare båter ute ved midnatt; nå teller hver dag du er ute, og årets leveringsdager legges til. (3) Båtenes skattemessige verdi var 70 % av prisen; nå hele prisen (kvoten er utenfor), og gamle verdier løftes. (4) Skjermingsfradraget for ENK trakk ikke fra gjelden; nå gjør det det, og rentene på gjelden over eiendelene legges tilbake i personinntekten. Oppgjøret (`taxFix`): AS som fikk forskuddet trukket i inntektsåret etter de gamle reglene, får rentegodtgjørelse (3,5 % fra trekkdato til 15. mars året etter); CapteinAdrian får rundt 20 000 kr. Beløpet for 2027 var riktig: med virkning fra 1. januar er 22 % av hele årets overskudd selskapets skatt. Dagene på fiske (2) og skjermingen (4) gjelder ikke et AS. Den større avskrivningen (3) får han automatisk, fordi 2027 ikke er avsluttet ennå; oppgjøret 20. oktober 2028 betaler tilbake det han har betalt for mye. `skattetest` har alle.

## Strøket 27.10.2026 (Driftsplan 2, 7f817c3)

Revisjonens funn (`docs/planer/driftsplan-2/01-revisjon.md`) er løst med den nye planen: planen uten dag («Neste tur» som ikke stemte med det som skjedde), motoren som improviserte med feil konstanter og søkte asynkront i `catchUp` («Grunt vann forut», tre feil og stopp), siden som viste noe annet enn motoren gjorde, plassvalget som ble avbrutt av en ny tegning av siden (#95), ståtida som ikke ble holdt, den sovende vakta som ble regnet som i land («Rune har fri, så båten venter»), og statistikken uten dag og mottak. Alt sammen i `core/06g-plan2.js`, `core/06h-plan2-engine.js`, `ui/05d-plan2.js` og `ui/03g-planmap.js`; `docs/systemer/driftsplan.md` «Driftsplan 2» del 1–7.

## Strøket 26.10.2026 (oppdragsfristene, alternativ A)

- **Oppdragsfristene** (tilbakemeldingene #92 og #93, 23.10.2026): bestillingene får fisketida for kiloene i fristen i tillegg til 2,5 × seilingstida + 30 spilltimer (`turFishH`/`turBestH` i `09g-turer.js`: det raskeste redskapet spilleren eier, etter modellens vanlige fangst, × 1,5, høyst en spilluke). Ikke mindre fisk, belønningen uendret. Prøvd ved Finnsnes, Bergen, Bodø og Hammerfest. Tallene står i `docs/systemer/oppdrag-og-kystposten.md` (4.26, Fristen). Commit «Trip missions: an order's deadline includes the hours its kilos take» (26.10.2026).

## Strøket 26.10.2026 (E4, de røde testene)

- **routetest, Autonav Bodø–Reine** (andre økt): grønn med hele kysten i bygget (43 OK); i kjernebygget var det planleggeren på 200 m-celler (10.6). Ingen kodeendring.
- **charttest, Lyngen og navnene i regionen** (andre økt): Lyngen-punktet lå på kystlinjens egen strek, som pikselrutenettet stående traff; nå måles inne i Lyngsalpene. «Senja» forsvant fordi den 18 km lange etiketten «Kaldfarnes fiskebruk» sto først og boksene berørte hverandre akkurat på grensen; rang 0 «vises alltid» (`kartplotter.md`), så **spillet er rettet:** rang 0 plasseres før havneetikettene i `renderStatic`, og en havneetikett som ville dekke et slikt navn, droppes på det nivået. Fjordnavnene (rang 1) sjekkes slik pakkene plasserer dem uten havn i veien (Malangen møter Botnhamn og Vangshamn liggende, etter regelen). Tegnetiden måles som beste av to. fad44f5. Tegnetiden stående står igjen (10.6).

- **worktest og crewwalk** (ustabile): frø for `Math.random` inne i hver `evaluate`-blokk (mønsteret fra `caretest.py`), og mannskapet i crewwalk uten trekk: en sjøsyk mann (`sjosyk`) står over rekka i sjø over 1,2 m også under fart (`13-work.js idleWeights`, med vilje), og testen antok at alle går inn. c1f6427, 3bbbb7d.
- **anchor3d** (tidsfølsom): ventet et fast antall runder; nå venter den på tilstanden (rode ute, anker oppe og stuet) med frister fra kjernens egne tider (`ANCH.pay`, `anchorUpIn()`, `simRate()`) og romslig margin for stoppene i SwiftShader. Skriver spor ved feil. 00d858f.
- **geartest** (stasjonene ved haling, #75): testen ventet regelen fra 20.10; spillet følger 23.10 («fisken som kommer over ripa, bløgges» først, `folk-om-bord.md`). Garn med tre om bord: bløgging, haling, haling; line med to: bløgging, haling. 77d79cb.
- **routetest** (22 m fra siste veipunkt): testen satte `SIMREADY = false`, som også stanser manøvreringsmodellen (`dynCan`), og leste avstanden to spillminutter etter stoppet, da båten hadde drevet av punktet (`lieDrift`, Fysikk 2). Nå holdes spillets løkke med `TAB.held`, `dynTick` går per bilde, og avstanden leses idet ruta slutter: 0,3–0,4 m, 7° sving, 18 m drift etterpå. 999eb8b. (Bodø–Reine står igjen, 10.6.)
- **camtest** (Gisundbrua 0 av 24): båten driver med vinden rundt 24 m per spillminutt mens den ligger stille (`lieDrift`), og klokka tar igjen flere minutter om gangen i SwiftShader, så den var 100 m unna brua før sveipet. Testen holder løkka (`TAB.held`) under sveipet. 2 av 24 nå. 716a07e.
- **maptest** (62,6 mot 69,7 kg): to nye spill har hver sin `S.qseed` (`newState` uten felles klokke), og gytebestanden per år for torsk, hyse og sei (`stockF`, `ssbAt` i `03d-quota.js`) er nøklet på den. Pakkeholdingen var uskyldig: klokka sto, hvert minutt etterpå var likt. Testen låser `S.qseed`. 7287963.
- **bunkertest** (mottakene i nærheten): hvert kystmottak har havneenheten med landings- og bunkersplass siden 05.10.2026 (`havner-og-mottak.md`), så stasjonen står ved bunkersplassen; testen ventet «ved kaia». 7abb8f6.
- **kinotest** (rakk 2 av 5 opptakstyper, 29.10.2026): testen venter nå på at opptaksnummeret skifter (inntil 10 s) og leser regiens egen logg (`G3._debug.kinoLog`); med den nye regien 01.11.2026 gikk den gjennom 33 opptak og 10 slag i SwiftShader, alle sjekker OK.

## Strøket 24.10.2026 (løst eller foreldet)

Rettet 24.10.2026 etter gjennomgangen: Senja-flåtens skrog på land ved kaia (`hullDry` i `npcBerths`, Finnsnes hadde to), like havnenavn (`havnLocal` deler ut navnene blant havnene innen 6 km, også reservenavnene etter stedet), starthavna som sluttpunkt (`portByLabel`, og en havn nærmere enn et veipunkt tar trykket i `routeGrab`), driftsplanen uten adgang til torskefisket (varsel med råd om kveiteutstyr i `driftCheck`), utstyret ved båtbytte (merknad i tilbudet og linje i loggen, `swapLeaves`), klærne og kulden (`coldPen` regner med dem om bord), NPC-båtene på strandskråningen i 3D (`npcPits`, 4.16c), NPC-båtenes vei fra kaiplassen til havnemunningen (`coastWay` i `05-vessels.js`: rett der streken er fri for brygger, flytebrygger, merker og land, ellers rett ut fra kaia 25 eller 60 m først, ellers gjennom vannrutene i 25 m-masken (`coastCells`) og rettet ut der bitene er frie, og bare en vei som er fri hele veien; i Tromsø, Bergen, Bodø og Båtsfjord gikk de blokkerte strekene fra 16 til 3, lengste omvei 2,75 ganger den rette), kameraet inn i andre båter (`camFree` sjekker båtene som tegnes nær, `npcNow`, som bokser langs kursen), fartsglideren som fanget sveip (Chromium flytter glideren til fingeren allerede ved berøringen og sender `pointercancel` når sveipet blir rulling; da får glideren verdien tilbake, `rangeTouch` i `08-actions.js`, `slidertest.py`; `pressHold` slippes nå også ved `pointercancel`, så panelet ikke står stille etter en rulling).

Kino-visningen (d0fdfc2) og ristingen i bro-visningen (dc1a5a6, 5.40) fra 04.10; hviletiden i hele timer (regelen fjernet 11.10); kveithaill (fjernet 04.10); fraværsfangsten før dybdedataene (5448b5a, 02.10); bare skiffen med konsoll i 3D (varmen og ekkoloddet vises i det lille kartet for alle båter); sonarens monteringstid (alle verftsjobber tar `YARD_H`); sekkeis på driftsplanen (isen fylles på mottaket); drivstoff i Finnsnes (diesel ved butikk og verft, `docs/handelssteder.md`); § 32 og grunnlinja (håndheves fra R2, 04.10, `03e-rules.js`); minsteprisene etter 21.09 (rundskriv 13/2026, kontrollert); G (136 549 kr fra 1. mai 2026); sertifikatene i Sjømann (fjernet 09.10); heattest-målingen (besto 21.10 med 1,0 s); tester som sovner; dobbel kyst i kartplotteren (4.19); artifacten uten vec (artifacten oppdateres ikke lenger, appen har alltid vec; testbygget `dist/` har ikke vec, bare `npctest`, `havntest` og `vectest` bygger `dist-vec/`).
- 12.11.2026 (steg 89 OB11 runde 3, Jonas' økt, `claude/ob11-r3-breisjark`): **`vesseltest` rød etter HS3** lukket: sjekken «a bigger engine helps the sjark …» venter nå at skiffen tar trim som alle båter (Jonas 11.11.2026: «Trim-boost skal fungere på alle båter …») og fortsatt ikke større motor; rød før rettingen (`'skiff': (24, 24, 48, 24)`), grønn etter. En annen økt rettet det samme samtidig; deres utgave av testen står etter flettingen.
- 12.11.2026 (steg 89 OB11 runde 3): **`worktest` rød** («asleep the screen is black with a countdown …») lukket: alene og sovende til sjøs tar brovaktsalarmen skjermen («Trykk ACK for å kvittere») før testen leste nedtellingen; testen leser nå nedtellingen når han sovner og godtar alarmen etterpå. Spillet var riktig. Rød før, grønn etter. En annen økt rettet det samme samtidig; deres utgave av testen står etter flettingen.

- 16.11.2026 (Jonas' økt, gren ccr-349425a1-raf94t): strøket fra backloggen, rettet i `tests/cloudtest.py` (sjekken leser «mellomrom» uten å se på store bokstaver):
  - **`cloudtest` rød på navnekortet (10.11.2026, ikke HS1):** sjekken «every account has a player name» leter etter «mellomrom» med liten m, og spillet svarer «Mellomrom går ikke: brukernavnet er ett ord.» (teksten sto slik på arbeidsgrenen før HS1; testen var sist grønn 06.11.2026). De 32 andre sjekkene er grønne. Rettes i `tests/cloudtest.py` (HS1 eide ikke fila).

- **3D-visningen mister WebGL-konteksten på Direct3D 11 mens sjø-shaderen kompileres** (10.11.2026, trailerøkta på den leide GPU-maskinen: Windows 10, NVIDIA RTX PRO 6000 Blackwell, driver 595.97, Chromium 1243 hodeløs med `--use-angle=d3d11`): «sjø VS: konteksten er mistet» og «sjø middels VS: konteksten er mistet» fra `progEnd` i `initGL` (`view3d/18-setup.js`), også med `--disable-gpu-watchdog`, og `G3.isActive()` blir aldri sann. Med `--use-angle=gl` og `vulkan` på samme kort virker alt. D3D11 er Chromes vanlige vei på Windows, så spillere på Windows kan være rammet; ikke prøvd i en vanlig Chrome med skjerm. Undersøk om det er sjø-shaderens størrelse i HLSL-kompileringen (FXC) og om reserveveien (middels, enkel sjø) faktisk slår inn. **Strøket 04.12.2026** (Jonas' økt, grenen `ccr-f2bb5c38-rawtb7`): årsaken var kjølvannet i sjøens pikselskygger, som fikk Direct3D-kompilatoren til å krasje GPU-prosessen (stakkoverløp); omskrevet, og Direct3D starter på full sjø. Se «Årsaken funnet» i `docs/systemer/vaer-og-hav.md`.
