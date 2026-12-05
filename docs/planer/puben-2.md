# Puben 2: det sosiale midtpunktet (plan 02.12.2026)

Status: **P0 og P2 bygd (02.–03.12.2026, Jonas' økt, grenen `ccr-85220637-dlec2d`), med chatten i puben (fritekst, Jonas 03.12.2026); P1 bygd 03.12.2026 (steg 193), P3 bygd 03.12.2026 (steg 194), P5 punkt 1–3 bygd 04.12.2026 (steg 195); P4 bygd 05.12.2026 (steg 196) etter at hvert valg ble stilt til Jonas først.** Valgene: V1 C, V2 B, V3 A, V4 A, og 03.12.2026 gjester usynlige, ingen reserve over Supabase, fritekst nå. I køen som steg 192–196; alle bygd og venter på Jonas i PR-ene. Igjen av planen: P5 punkt 4–8 (ikke i køen).

## Hva Jonas ba om

Jonas 02.12.2026, med to skjermbilder fra Discord (spillere: «Puben har vært slik hos meg siden jeg startet og spille», «Sånn der syn har eg også hatt på pubkveld i Rørvik»):

> Puben virker å være litt fucked for enkeltspillere der halve skjermen er svart. Kan du sjekke opp i dette?
>
> Jeg tenker også at hele pubben trenger å oppgraderes. Her er noen tanker:
> - Folkene der inne må ha samme nye modellene som i #folk2.
> - Vi må åpne for at spillere kan spille poker (texas hold'em) med pengene sine, ikke ekte penger. De skal kunne spille mot NPC eller ekte spillere samt se hverandre i puben med navn over figuren.
> - QUIZ må speilvendes for nå står det ZIUQ på tavla tydeligvis.
> - Kom gjerne med flere forslag til forbedringer som vil gjøre pubben til et sosialt midtpunkt i spillet

## Hva som finnes i dag

- **Rommet:** `tools/harbour/pub.py` → `src/data/pub.b64`: ett rom med lyset bakt inn i hjørnefargene med Cycles. Bartenderen, to faste gjester, tre ledige fiskere og to kortspillere er figurene fra `arbeider.py`, **bakt inn i rommets mesh** (`join([room] + figs, 'ROOM')`). De står stille.
- **Scenen:** `ui/09b-pub.js` (`PUB3`): et eget lite WebGL 1-lerret, egne skyggeleggere, trykkpunkter fra `anchors.spots`, panelene (hjulet, bartenderen med kjentmannen, oppslagstavla, mannskapsbørsen, kortspillerne, peisen, fiskarlaget, quizen, «I kveld»).
- **Det sosiale:** `ui/09c-pubsoc.js` (`PUBSOC`): «I kveld» lister de andre båtene i havna (`peerStates`, under 2 km), seks faste hilsener (`pub_greets`), fiskarlaget med ukemål og lapper, ukas quiz (fem spørsmål av 30, 400 kr per riktig). Ingen ser hverandre i rommet.
- **Folk 2:** den nye figuren (`folk2.b64`, `figpose.js`, skinningen i `view3d/18-setup.js` bak `#folk2`), med garderoben. Den tegnes i 3D-visningen (`G3`), ikke i pubens eget lerret.
- **Sanntid:** reléet (`tools/server/rt/server.mjs`) bærer bare båtposisjoner (18 byte opp, 20 ned), ingen navn og ingen rom. Navn kommer fra `pos_world` og `names` (moderert).
- **Penger mellom spillere:** båtsalget (`listings`, `broker_ledger`) er den eneste veien spillkroner går fra én lagring til en annen i dag. Kontantene ligger i lagringen (`S.cash`), og juksesjekken (`cheat_cash`) vokter dem.
- **Alder:** fødselsåret er frivillig og lagres bare med samtykke (`players.birth_year`, `tm_consent`); spillet vet ikke alderen til alle.

## P0: feilene (bygd 02.12.2026)

- **Den svarte halvdelen.** Årsaken: støyen i skyggeleggeren (`sin(dot(gl_FragCoord.xy, (12.99, 78.23))) · 43758`) i `mediump`. Apple-GPU-er (iPhone, iPad) holder `mediump` som 16-biters flyttall, og summen går over 65 504 i den øvre delen av en høy skjerm: uendelig, NaN, svart. Linja går der 12,99·x + 78,23·y = 65 504 i bildepunkter fra bunnen: på en iPhone Pro Max (860 × 1864 med dpr 2) fra 55 % av høyden til venstre til 63 % til høyre, akkurat som på begge skjermbildene. Skiltet over baren har sin egen skyggelegger og sto alene i mørket. Andre enheter (Android, PC) regner `mediump` som 32 bit og så aldri feilen. Naustet (`ui/09c-naust3d.js`) hadde samme skyggelegger og samme feil. Rettet med interleaved gradient noise på `mod(gl_FragCoord.xy, 64)` (ingen mellomverdi over 53); enhetstesten `tests/unit/dither16.test.mjs` regner støyen i 16-biters tall over 2048 × 2048 punkter (rød mot den gamle koden: 188 653 gale punkter per fil).
- **ZIUQ.** Tavla henger på venstre vegg og vender mot +x; ordet ble lagt ut langs −y, som er venstre for den som ser på den. Rettet i `pub.py` (høyrevektoren (0, 1, 0)), og kritlinjene begynner nå fra venstre kant. Krever ny baking av rommet (rundt 15 min, `python3.11 tools/harbour/pub.py fast`).

## Fasene

Hver fase er én økt.

### P1: Folk 2 i puben

- Figurene ut av bakingen: rommet bakes uten folk (skyggene de kaster på gulv og disk bakes som en egen myk mørk flekk, så de ikke svever), og bartenderen, gjestene, de ledige og kortspillerne blir Folk 2-figurer i pubens eget lerret, hver med sitt utseende fra garderobens deler.
- Pubens lerret får skinnprogrammet fra `view3d/18-setup.js` (samme `figpose.js`, samme `LITN_SKIN_VS`, WebGL 1 med 37 bein der enheten er trang), og et enkelt lys som stemmer med bakingen: lampene over disken, peisen (som flakker) og skumringen.
- Stillinger og små bevegelser fra «Arkitekturen for bevegelsen» i `folk-2.md`: sittende på krakk og stol, bartenderen som tørker glass og tapper, kortspillerne som legger kort, pust, vektskift og blikk. Hendene eier ingen ting som går inn i kroppen (`folk2maal.py` som vakt).
- **Måles på telefonen før den går ut** (CLAUDE.md: rask start og jevn bildetakt foran grafikk): ni skinnede figurer i et lite rom. Ikke gjettet: målt med `#prof` på en vanlig telefon, og med færre figurer for en enhet som ikke tåler det.
- Filer: `tools/harbour/pub.py`, `src/data/pub.b64`, `ui/09b-pub.js`, kanskje en delt skinnmodul ut av `view3d/` (kjernemekanikk: `middels`). Tester: `pubtest` (3D), `figpose`-enhetstestene, bildeklipp av bevegelsen til `ask_gemini` med ja/nei-spørsmål.

### P2: spillerne ser hverandre i puben

- Hver pub er et rom (havnas id). Spilleren som går inn, får en plass (krakk ved disken, stol ved et bord) og vises for de andre i samme pub som sin egen figur fra garderoben, med navnet over (spillernavnet fra `names`, det modererte, aldri fritekst; spillere fra 13 år).
- Veien: et lite rom-lag i reléet (`server.mjs`: bli med, gå, plass, en av de faste hilsenene/gestene: skål, vink, nikk), ingen posisjoner med tekst, samme billett som i dag. Uten relé: `pub_here` hvert 10. sekund via Supabase (ny funksjon, bare tillegg).
- «I kveld» får de som sitter i puben øverst, så båtene i havna som før.
- Gjester ser de andre, men vises uten navn (som i dag: gjester kan ikke sende hilsener).
- Filer: `tools/server/rt/server.mjs`, `ui/09b-pub.js`, `ui/09c-pubsoc.js`, ny migrering (bare tillegg). Tester: `rttest` med pubrommet, to sider i samme pub.

### P3: poker mot NPC

- Texas hold'em ved kortbordet: motoren som rene funksjoner i `core/` (stokking med spillets frø, innsatsrunder, side-potter, håndrangering), enhetstestet mot kjente hender. NPC-ene spiller etter håndstyrke og bordets bilde, med litt bløff, ulike typer (forsiktig, løs, fisker-Kåre som aldri kaster).
- Spillkroner fra brukskontoen uten tak på innsatsen (V2 B), aldri haill, aldri noe kjøpt.
- Kortene på bordet i 3D, hendene dine nede på skjermen; tydelige knapper (kast, sjekk, syn, høyn) på minst 48 px i tommelsonen, i begge formater.
- Filer: ny `core/09q-poker.js`, `ui/09d-poker.js`, malen. Tester: enhetstester, en ny `pokertest.py` (LITE) i begge formater.

### P4: poker mellom spillere

- Bordet styres av serveren: stokking med kryptografisk tilfeldighet på serveren, hver spiller får bare sine egne kort, tidsfrist per trekk (frakobling er kast). Naturlig hjem: reléet, som alt holder spillerne åpne.
- Oppgjøret flytter spillkroner mellom lagringer slik båtsalget gjør (en hovedbok på serveren, hentet inn i lagringen ved neste start, som `broker_ledger`). Det rører lagret spillerdata: `hoy` i `tools/ci/risiko.py`, PR til Jonas.
- Vern mot å flytte penger mellom egne kontoer gjennom potten (chip dumping): tak per kveld, samme person ikke ved samme bord fra to kontoer, uvanlige tap mot samme motspiller til `cheat_cash`.
- Filer: `tools/server/rt/`, ny migrering, `ui/09d-poker.js`. Tester: `sqltest`, `rttest` med et bord med to stedfortredere.

### P5: puben som midtpunkt (forslagene)

Ordnet etter hva som gir spilleren noe å gjøre nå, i dag og denne uka:

1. **Kveldens skrøne:** ukas største fisk fra hver båt i havna (fra `recCatch`, ekte og sjekket) henger på veggen bak disken med båtnavnet; de andre kan «skåle» for den (fast gest). Status uten penger.
2. **Spander en runde på alle:** for spillkroner, til alle som sitter i puben akkurat nå; det står i deres hilsener («Måken spanderte en runde»). Gjensidighet gjør det sosialt. **Prisen: 120 kr per annen spiller som sitter i puben** (som runden på mannskapet, `ROUND_PP`), én gang per pubkveld, fra brukskontoen; aldri haill.
3. **Live-quiz på fast tid:** én gang i uka (fredag kveld spilltid, likt for alle i den felles verdenen) går quizen med dem som er i puben, med spørsmålet på tavla og svarene i sanntid; den vanlige ukesquizen står som før for dem som ikke kommer.
4. **Fiskarlagets bord lever:** lagets ukemål som stolpe på vimpelen, og medlemmene som er i puben, setter seg ved langbordet.
5. **Havnas rekordvegg:** største fisk landet i havna denne sesongen, per art (fra `landings`).
6. **Pila og armbrytingen** (står under «Senere» i 5.41): korte ferdighetsspill mot NPC og spillere, uten innsats.
7. **Lyset etter tida på døgnet og årstida:** vinduene viser ikke lenger skumring midt på sommeren (en kjent svakhet).
8. **Jukeboksen:** et stykke musikk alle i puben hører, for spillkroner.

## Valgene

**V1. Poker og alder.** Poker med spillkroner er «simulert pengespill». PEGI gir 18 år til spill som simulerer kasinospill uten ekte penger. Den regelen ble finjustert i februar 2025, men gjelder fortsatt for kasino og spillehaller. Spillet har 13-årsgrense, og spillkronene kan indirekte økes med ting kjøpt for ekte penger (Skippertak, Turbotrim, haill). Pengespilloven § 2 gjelder spill der deltakerne mot en innsats kan vinne «en premie av økonomisk verdi»; om spillkroner som ikke kan tas ut, er det, er ikke avklart for oss.
- **A (anbefalt):** poker bare for innloggede som har oppgitt fødselsår og er 18 år eller eldre; andre kan se på ved bordet. *Holder spillet for 13-åringer utenfor simulert pengespill og er det forsvarlige før juristen har sett på det.*
- **B:** poker for alle fra 13 år med gratis sjetonger per kveld (ingen spillkroner), bare ære og en toppliste.
- **C:** poker med spillkroner for alle.

**V2. Taket på innsatsen (gjelder A og C).**
- **A (anbefalt):** høyst 5 000 kr inn per bord og kveld, og høyst 20 000 kr tapt per spilldøgn. *Puben skal ikke bli en snarvei rundt fisket eller en vei å tømme rederiet på.*
- **B:** ingen tak, bare det du har.
- **C:** fast innkjøp på 1 000 kr per kveld.

**V3. Rekkefølgen.**
- **A (anbefalt):** P2 (se hverandre) → P1 (Folk 2) → P3 (poker mot NPC) → P5 (punkt 1–3) → P4 (poker mellom spillere). *Det sosiale gir mest per økt, og P4 rører lagret spillerdata og er størst.*
- **B:** P1 først, slik ønsket ble ramset opp.
- **C:** P3 først (poker mot NPC kan bygges uten server).

**V4. Navnet over figuren.**
- **A (anbefalt):** spillernavnet fra `names` (det modererte), og båtnavnet under i mindre skrift.
- **B:** bare båtnavnet.

## Antatt eller usikkert

- **Juss:** om spillkroner som ikke kan tas ut, er «økonomisk verdi» etter pengespilloven § 2, er ikke slått opp i forarbeidene eller hos Lotteritilsynet. *Åpent fordi: ekte penger eller juss.* Det som lukker det: en jurist eller Lotteritilsynet svarer på om spillkroner som indirekte kan økes med kjøp, er en «premie av økonomisk verdi».
  - **Lovteksten, lest 03.12.2026** (steg 194; Lovdata, LOV-2022-03-18-12, `https://lovdata.no/dokument/NL/lov/2022-03-18-12`, i kraft 01.01.2023, sist endret ved LOV-2024-12-06-74 fra 01.01.2025). § 2 «Hva loven gjelder»: «Loven gjelder pengespill der deltakere mot en innsats kan vinne en premie av økonomisk verdi, og resultatet er helt eller delvis tilfeldig.» Det er tre vilkår: (1) en innsats, (2) en premie av økonomisk verdi, (3) et utfall som er helt eller delvis tilfeldig. Loven har ingen egen definisjon av «pengespill», «innsats», «premie» eller «økonomisk verdi», og den sier ingenting om virtuell valuta eller premier som ikke kan veksles til penger. § 4 forbyr å tilby pengespill uten tillatelse, så § 2 avgjør hvor langt forbudet går. § 1 (formålet): forebygge spilleproblemer, sikre ansvarlig og trygg gjennomføring, og la overskuddet gå til ideelle formål.
  - **Jonas' vurdering** (03.12.2026, etter at steg 194 ble startet, gjengitt av økta som startet det): «Kan kan ikke kjøpe spillkroner for ekte penger i spillet, så jeg tror vi er trygge.» Det stemmer: ingen produkt i butikken gir spillkroner direkte. Vurderingen er hans.
  - **Det som står mot det, sakelig:** haill, Skippertak, Turbotrim og Hopp kjøpes for ekte penger og kan gjøre det raskere å tjene spillkroner (mer fangst, kortere vei), og båtsalget mellom spillere flytter spillkroner mellom lagringer. Begge deler er grunnen til at spørsmålet ble stilt. P3 er mot NPC-ene, så ingen spillkroner går mellom spillere ved bordet; det endrer seg i P4.
  - **Hva det betyr for P3:** vilkår 1 og 3 er oppfylt (innsatsen er spillkroner, kortene er delvis tilfeldige). Om vilkår 2 er oppfylt, er ikke avgjort av lovteksten: spillkronene kan ikke tas ut, selges eller overføres til en annen spiller ved bordet (P3 er bare mot NPC-ene), men de kan indirekte økes med ting kjøpt for ekte penger (haill, Skippertak, Turbotrim), og det taler for at de har en økonomisk verdi for spilleren. Svaret står i forarbeidene (Prop. 220 L (2020–2021), Innst. 163 L (2021–2022)) og i Lotteritilsynets praksis, som ikke er lest. Jonas valgte 03.12.2026 «Spillkroner nå» og tar risikoen; steget er bygd uten å vente. P4 (poker mellom spillere) gjør vilkår 2 sterkere, fordi spillkroner da går mellom ekte kontoer. Jonas 04.12.2026 for P4: «Bygg og slipp som P3» (samme vurdering, han tar risikoen).
- **PEGI** setter ikke aldersgrensen for et nettspill uten butikk-app, men den viser hvordan bransjen ser det. App-butikkene (om spillet kommer dit) har egne regler for simulerte kasinospill.
- **Ytelsen** til ni Folk 2-figurer i puben på en vanlig telefon er ikke målt (03.12.2026: målt i SwiftShader, 58–65 ms mot 47–60 for dagens figur; telefonen i `docs/spill-dette/193p.md`). Puben trapper selv ned til dagens figur når bildene er trege.
- **Skrøna (P5, steg 195):** sjekken er grov. En fisk vises når båten har levert minst fiskens vekt av arten den uka, så en konto som har levert 90 kg kveite, kan skrive inn en kveite på 90 kg uten at serveren ser det. Det stopper fisk som ikke finnes i leveringene og kontoer som juksesjekken har merket, ikke en overdrevet vekt innenfor det leverte. Et tak per art (artens største kjente vekt) kan legges på serveren senere; spillet har ikke en slik tabell for alle arter i dag.
- **Runden (P5):** den som har fått en hilsen fra den som spanderer de siste fem minuttene, hører ikke runden (`pub_greet` tar én til samme spiller per fem minutter), men runden er betalt for alle. Sjelden, og ingen får penger av den uansett.
- **Live-quizen (P5)** er ikke prøvd med flere ekte spillere samtidig; svarene går over Supabase hvert 3. sekund (som praten), og `docs/spill-dette/195.md` har det som bare kan prøves med flere.
- At det mørke området hos spillerne ikke hadde en annen årsak i tillegg, er ikke sett på en iPhone: linja stemmer med regnestykket på begge skjermbildene, men Jonas eller spillerne må se puben etter at rettingen er ute.

## Hva planen ikke gjør

- Ingen poker for ekte penger, ingen kjøp av sjetonger, ingen haill i potten.
- ~~Ingen fritekst (chat) mellom spillere; bare de faste linjene og gestene.~~ Endret 03.12.2026: Jonas valgte «Fritekst nå» (se Status). Chatten har filter, takt, rapporter, blokkering og demping på serveren (`20261203100000_pub_chat.sql`).
- Ingen nye handelssteder: puben selger ingenting for ekte penger.

## Kilder

- Lov 18. mars 2022 nr. 12 om pengespill (pengespilloven) § 2 (definisjonen, sitert fra regjeringens høringsnotat om nettpoker): https://www.regjeringen.no/contentassets/e36483a5672a41848338a296ea409198/horingsnotat-endringer-i-pengespillforskriften-nettpoker-m.m.-.pdf
- PEGI og simulert pengespill (PEGI 18 siden 2020, Balatro-avgjørelsen februar 2025): https://www.pcgamer.com/games/card-games/balatro-finally-escapes-its-silly-18-age-rating-pegi-promises-a-more-granular-set-of-classification-criteria-for-gambling-themed-games-in-the-future , https://www.askaboutgames.com/news/pegi-rating-for-gambling-is-now-always-18

## Status

- 02.12.2026: P0 bygd (den svarte halvdelen i puben og naustet på Apple-GPU-er, QUIZ-tavla). Planen skrevet.
- 02.12.2026: Jonas svarte i økta (spørsmålsverktøyet): **V1 C** («Alle, spillkroner»), **V2 B** («Ingen tak»), **V3 A** (P2 → P1 → P3 → P5 → P4), **V4 A** (spillernavn og båtnavn). Følger av V1 C og V2 B: uten tak er vernet mot å flytte penger mellom egne kontoer gjennom potten (P4) det eneste som holder pokeren fra å bli en vei rundt juksesjekken, så det bygges før P4 går ut, og den juridiske avklaringen (pengespilloven § 2, spill for 13-åringer om spillkroner som indirekte kan økes med kjøp) står åpen til Jonas har fått den. *Åpent fordi: ekte penger eller juss.* P2 venter på «kjør på».
- 02.12.2026: P2 bygd (steg 192; Jonas: «Start neste steg»). Spillerne i samme pub ser hverandre på de ledige plassene med spillernavn og båtnavn, gjennom tilstand 11 i reléets byte, uten endring i reléet eller databasen. Gjester tegnes ikke for andre (som båtene deres), og reserven over Supabase (`pub_here`) er ikke bygd; begge kan snus (`haill-pub-og-bonus.md` 5.41). Neste: P1 (steg 193).
- 03.12.2026 (etter kontrollen, spørsmålsverktøyet): **gjester** «Som nå, usynlig (Anbefalt)»; **reserven** «Nei, bare reléet (Anbefalt)»; **gestene**: Jonas svarte «Tenker puben må ha en fysisk chat der spillere kan snakke sammen. Hva tror du?», og da faste linjer, fritekst planlagt og fritekst nå ble lagt fram: **«Fritekst nå»**. Bygd samme dag som PR til Jonas (database og personvern, `hoy`): `pub_say`, `pub_chat_get`, rapporter, blokkering, demping og ordlista på serveren, panelet «Praten» og boblene over figurene i spillet, fanen «Pubpraten» i /admin og et utkast i personvernerklæringen. Gestene (skål, vink, nikk) er ikke bygd: chatten tar plassen deres, og en animasjon hører til P1.
- 03.12.2026: **P1 bygd** (steg 193, Jonas' økt, grenen `ccr-013bxxirf-193` fra 192-grenen). Rommet bakt uten folk med skyggekropper som gir den myke flekken; bygdefolket og spillerne er Folk 2-figurer i pubens lerret med pust, vektskift og blikk på en lukket fjær; dagens figur som reserve på en treg enhet. Bartenderen tørker ikke glass og kortspillerne legger ikke kort: startmeldingen begrenset bevegelsene til pust, vektskift og blikk. Bildetakten på en vanlig telefon er ikke målt (`docs/spill-dette/193p.md`). Detaljene i `haill-pub-og-bonus.md` 5.41. Neste: P3 (steg 194), som venter på den juridiske avklaringen.
- 03.12.2026 (spørsmålsverktøyet, etter steg 193; Jonas: «Start steg 194 i en ny økt»): valget om juss før P3, med A «Sjetonger først (Anbefalt)», B «Spillkroner nå», C «18 år med fødselsår», D «Vent». Jonas valgte **B «Spillkroner nå»**: P3 bygges som planen (V1 C, V2 B) uten å vente på avklaringen; Jonas tar den juridiske risikoen. Økta for steg 194 leser § 2 på Lovdata og skriver hva den fant under «Antatt eller usikkert».
- 03.12.2026: **P3 bygd** (steg 194, Jonas' økt, grenen `ccr-013bxxirf-194` fra 193-grenen). Texas hold'em ved kortbordet mot Alf og Kåre om spillkroner fra brukskontoen, uten tak på innsatsen; motoren i `core/09q-poker.js`, bordet i `ui/09d-poker.js`, kortene på bordet i pubens lerret. Kontoen tar nettoen for en økt ved bordet som én postering når spilleren reiser seg (ikke en postering per pott), fordi juksesjekken (`cheat_cash`) ikke trekker et fall fra en økning. Økta bygde først en kveldsgrense på 30 000 kr for NPC-enes tap; Jonas 04.12.2026 (spørsmålsverktøyet): **«Ingen tak, endre sjekken»**, og regnskapet **«Som nå»** (gevinst er «Andre inntekter», tap er en kostnad på puben). Grensen er tatt bort, og juksesjekken leser pokerøktene (`20261204100000_poker_ledger.sql`, `hoy`: venter på Jonas i PR-en; kjøres på testprosjektet når den når arbeidsgrenen, i produksjon med slippet). § 2 lest på Lovdata, se «Antatt eller usikkert». Detaljene i `haill-pub-og-bonus.md` 5.41. Det som bare kan prøves på en enhet: `docs/spill-dette/194.md`. Neste: P5 (steg 195).
- 04.12.2026: **P5 punkt 1–3 bygd** (steg 195, Jonas' økt, grenen `ccr-013bxxirf-195` fra 194-grenen). Kveldens skrøne på bakveggen (ukas største fisk fra hver båt som har levert i havna, sjekket mot leveringene på serveren, skål én gang per konto), en runde på alle (120 kr per annen spiller i puben, hilsen nr. 6 gjennom `pub_greet`) og live-quizen fredag 20:00 spilltid (svarene over Supabase, serveren holder tida, uten reléet; en tavle bak disken fordi quiztavla på venstre vegg ikke kan leses fra krakken). Migreringen `20261204140000_pub_midtpunkt.sql` (bare tillegg) er `hoy`: PR til Jonas. Pubens klokke viste seks timer bak og er rettet. Detaljene i `haill-pub-og-bonus.md` 5.41. Neste: P4 (steg 196).
- 04.12.2026 (steg 196, spørsmålsverktøyet før noe ble bygd; Jonas hadde etter steg 195 sagt fra om at økta improviserte, så hvert valg ble stilt først). Jonas svarte:
  - **Jussen:** «Bygg og slipp som P3» (samme vurdering som for P3; Jonas tar risikoen for P4 også, se «Antatt eller usikkert»).
  - **Hvor bordet kjøres:** «Databasen» (avvik fra planens «naturlig hjem: reléet»: reléet lagrer ingenting, kjenner ikke kontoen og finnes ikke på testadressen; i databasen virker bordet på testadressen, overlever en omstart og gjør opp i samme transaksjon som hovedboka).
  - **Stolene og NPC-ene:** «Kortbordet må ha 4 stoler. NPCer sitter på ledige stoler, men flytter seg om en ekte spiller ønsker å delta. På den måten prioriteres alltid ekte spillere.» Den fjerde stolen får en ny NPC, «stram og hard» (kaster mye, høyner hardt på gode kort). Ved et bord med spillere spiller databasen NPC-ene etter en enklere regel (håndstyrke, pottodds, type, litt bløff). Når en spiller vil sette seg og alle fire stolene er tatt, reiser NPC-en seg **«Med en gang»**.
  - **Alene ved bordet:** «Som i dag, bytt når noen kommer»: alene spilles det i spillet som i P3; setter en annen innlogget spiller seg, spilles hånda ferdig, økta gjøres opp, og begge går over til databasens bord.
  - **Gjester:** «Nei, bare innloggede» (konto med brukernavn, ikke stengt); gjester ser på og spiller mot NPC-ene.
  - **Innsatsen:** «Som NPC-bordet» (innkjøp 2 000, 5 000, 10 000 kr eller alt, blindene 50/100 kr, ingen tak).
  - **Fristen:** «30 s, ut etter 2» (30 sekunder per trekk; to trekk på rad uten svar: spilleren reiser seg, stakken går tilbake til kontoen, og en NPC tar stolen).
  - **To kontoer:** «Enhet stopper, IP merkes» (en tilfeldig enhets-id i nettleseren; samme enhet ved samme bord nektes; samme IP er lov, men det som går mellom dem, regnes som uvanlig i juksesjekken).
  - **Uvanlige tap:** «Nettostrøm per par» (det A har vunnet netto fra B over sju dager, regnes som forklart opp til 50 000 kr; over det, eller mellom to på samme IP, står det som uforklart som enhver annen økning; ingen tak ved bordet). Planens «tak per kveld» er dermed tatt ut (det sto mot V2 B «Ingen tak»).
- 05.12.2026: **P4 bygd** (steg 196, Jonas' økt, grenen `ccr-013bxxirf-196` fra 195-grenen), etter svarene over og ingenting utenom dem. Bordet mellom spillere i databasen (`supabase/migrations/20261205100000_poker_bord.sql`, bare tillegg, `hoy`), fire stoler med Ottar på den fjerde (rommet bakt på nytt), byttet fra bordet alene, hovedboka inn i lagringen og vernet i juksesjekken. Detaljene i `haill-pub-og-bonus.md` 5.41. Det som bare kan prøves med to ekte spillere: `docs/spill-dette/196.md`. Jussen står åpen som før (Jonas «Bygg og slipp som P3»).
