# Verden: spillet utenfor Norge

Status 29.12.2026: **forslag. Ingenting er bygd.** Bygging starter når Jonas sier «kjør på».

Jonas 29.12.2026: «Vi må starte å gjøre oss klare til en internasjonal lansering av spillet, og det betyr at vi må starte å bygge utenfor norges kyst. Vi trenger naust, rorbuer, fiskemottak, utstyrsbutikker, verft, og alt sånt i alle land med kystlinje tror jeg. Se om du finner noe relevant ekte data for alle land i spillet. Vi må også finne ut hvilke arter som faktisk fiskes rundt om vi verden vi har tilgjengelig i spillet. Vi må også se på hvilken kartdata som brukes. Og hvordan dette lastes. Målet mitt er at alt blir like bra som vi har gjort norge nå, og kanskje enda bedre. Vi må være selvkritiske og hele tiden vurdere eget arbeid for å opprettholde en høy grad av realisme og autensitet.»

## Kort svar

- **Det går, men ikke alle land på en gang.** Verdens kyst er rundt 43 ganger så stor som Norges i kartfliser, og dataene er svært ulike fra land til land. Målet «like bra som Norge» holder bare om vi tar én kyst om gangen.
- **Jeg anbefaler å begynne i Skottland med Shetland og Orknøyene.** Nesten hele kysten ligger alt i kartrammen vår, fire femdeler av det småbåtene tjener der, er arter spillet har, folk snakker engelsk, og de åpne fangsttallene har havn, art, måned, redskap og båtlengde, som sluttsedlene vi bruker i Norge.
- **Kartet kan lastes som i dag.** Bitene hentes rundt båten uansett hvor stor verden er. Det som må endres, er at alt det norske ligger fast i selve siden.
- **Utenfor Europa, Nord-Amerika og Australia fant vi nesten bare grove dybdedata.** Der blir ikke fisket ekte, uansett hvor fine havnene er. De landene må vente.

## Det vi fant

Tallene kan regnes ut på nytt med skriptene i `tools/verden/`. Hver undersøkelse har sitt eget dokument i `docs/planer/verden/`.

### Artene (`arter-per-land.md`)

Spillet har 18 arter. Andelen av fangsten i landets eget farvann som er arter vi alt har (FAO, snittet av 2019–2023):

| Kyst | Andel |
|---|---|
| Finland, Storbritannia, Norge, Island, Sverige | 51–77 % |
| Færøyene, Tyskland, Grønland, Baltikum, Irland, Nederland | 36–48 % |
| Canada, Danmark, Polen, Russland | 16–29 % |
| Resten av verden | under 15 %, de fleste 0 |

- Bare i 5 av 164 land har vi i dag minst fem av de åtte vanligste artene. Med 40 nye arter blir det 89 land, med 120 blir det 152.
- **Tonn lurer oss.** Tallene er mest store trålere. Hva småbåtene lever av, må hentes fra hvert land.
- I mange tropiske land er fangsten ikke ført på art i det hele tatt (India 72 %, Indonesia 60 %, Vietnam 97 %).

### Stedene (`steder-per-land.md`, `havneregistre.md`)

Jeg telte 54 316 åpne steder innen 3 km fra sjøen i 195 land og områder: 13 770 verft og båtverksteder, 10 387 utstyrsbutikker, 14 764 fiskehandlere og 15 395 marinaer og brygger. Det er samme kilde som butikkene og verftene våre i Norge er laget av.

- Storbritannia, Danmark, Frankrike, Spania og Italia har slike steder innen 50 km langs nesten hele kysten. Norge ligger på rundt 65 %.
- 67 land og områder har ikke ett verft i dataene, og Kina har 8. Der mangler dataene, ikke stedene.
- **Fangsttall per havn, art og måned** finnes åpent for Storbritannia, Island, Spania, Italia, Frankrike, Portugal, Nederland, Belgia, Polen, Estland, Tyskland og Argentina, og trolig Japan, Sør-Korea og Danmark. Canada har lista over 658 fiskehavner, men ikke fangst per havn.
- Vi fant ingen åpne tall per havn for resten av Afrika, Asia og Latin-Amerika, eller for Australia og New Zealand. Det betyr «ikke funnet», ikke «finnes ikke».

### Byggene og måten båtene ligger på (`bygg-og-baater.md`)

- **Husene kan byttes ut fra land til land. Kaia kan ikke det.** I Vest- og Øst-Afrika, Sør-Asia utenom de store havnene, Karibia, Mexico og Stillehavsøyene lander småbåtene på strand, og de er åpne og under 9 m. Der passer ikke spillet slik det er nå.
- Naust har ekte slektninger på Island, Færøyene, Newfoundland, i Sverige og Japan. **Rorbua er sjelden** utenfor Norge. Andre steder må hvilestedet være noe annet.

### Kartet og dybden (`kartdata.md`)

- Rammen vår når alt sør til 57,5° N og kan vokse til Bretagne uten at noe i Norge flyttes. Lenger bort trengs en ny ramme per havområde, rundt 20 for hele verden.
- **Dybden er det svakeste punktet.** Jeg målte verdenskartet (GEBCO) mot fasiten ni steder i Norge. Vanlig feil nær land er 2–13 m, og ved Bergen viser det over 20 m på 59 % av grunnene under 10 m. Det europeiske kartet (EMODnet) er rundt dobbelt så godt.
- Byggene finnes i åpne kart nesten overalt. Kaiene mangler i Japan, Korea, Sørøst-Asia og Vest-Afrika.
- Hele verden blir 22–33 GB kart. Det kan ikke ligge i hvert bygg, og én server i Helsinki er for langt unna for spillere i Amerika og Asia.

### To feil jeg fant hos oss på veien

1. **Norgeskartet kan ikke bygges på nytt fra kilden.** Kartutgaven vi er låst til, er slettet hos dem som lager den. Spillerne merker ingenting, for de ferdige pakkene finnes. Rettes i VK1.
2. **Klimatallene er hentet fra en gratistjeneste som bare er for ikke-kommersiell bruk** (Open-Meteo). Dataene er fri, tjenesten er det ikke. Rettes i VK1 ved å hente det samme direkte fra Copernicus, som er kilden deres, eller ved å kjøpe tilgang.

## Hvorfor Skottland først

| | Skottland, Shetland og Orknøyene | Island og Færøyene | New England (USA) |
|---|---|---|---|
| Kartramme | I dagens ramme (57 fliser), unntatt en stripe helt sør | I dagens ramme (68 fliser) | Ny ramme må bygges først |
| Dybde | Sjømålinger under åpen lisens, med hull; EMODnet fyller | EMODnet, 115 m | Best i verden, 3–30 m |
| Arter vi har | 80 % av verdien for båtene på 10 m og under | 58 % (Island) og 48 % (Færøyene) av all fangst | 13 % av all fangst i området |
| Språk | Engelsk | Islandsk og færøysk | Engelsk |
| Fangsttall | Per havn, art, måned, redskap og båtlengde | Island: 65 havner, art og måned. Færøyene: ikke funnet per havn | Bare totalen for de 20 største havnene |

**Hva småbåtene der lever av** (`skottland.md`, britiske landinger 2023–2025, åpen lisens):

- Båtene på 10 m og under lander for 60,7 millioner pund i året i **256 havner**. Vi har altså en ekte liste over havnene, med hva som landes i hver.
- På båtene under 8 m er 39 % av verdien hummer, 15 % sjøkreps, 11 % berggylt, 10 % svømmekrabbe, 7 % makrell og 7 % taskekrabbe. **Torsk er 1 %.** 86 % tas i teiner og 9 % på håndline.
- **Det endrer starten.** Fars skiff med juksa etter torsk er norsk. I Skottland begynner man med teiner, og makrell på krok om sommeren. Artene og teinene finnes i spillet, men veien opp må bygges på nytt.
- **Et hull:** fra 12 m og opp tar trålen 56–92 % av verdien der. I spillet har bare havbåtene trål. En spiller i Skottland kan leve av teiner opp til 12 m, men stigen videre er ikke ekte før vi har en liten kysttråler. Det tas med i VK7 som et eget valg når tallene er på plass.

## Slik holder vi kvaliteten: porten hver kyst må gjennom

En kyst åpnes ikke for spillerne før alt dette holder. Tallene er startverdier.

1. **Dybden:** vanlig feil høyst 3 m innen 1 km fra land, og høyst 5 % av grunnene under 10 m vist som dypere enn 20 m, målt mot sjømålinger vi har holdt utenfor.
2. **Havnene:** hver havn er et ekte sted, i ly, med kai i 3D og minst 1,5 km til neste, etter `docs/handelssteder.md`.
3. **Fisket:** artene i spillet dekker minst 80 % av det småbåtene der tjener på, og fangst, sesong og pris er kalibrert mot landets egne tall.
4. **Reglene:** hver regel har kilde og dato fra landets egen myndighet.
5. **Byggene:** hjem, mottak, butikk og verft er tegnet etter bilder fra stedet. Ingen firmanavn.
6. **Tre stikkprøver** spredt langs kysten, i begge skjermformater.
7. **Like raskt som Norge** på en vanlig telefon.
8. **Noen som kjenner kysten,** har prøvd den og sagt hva som er feil.

## Fasene

Hver fase er én økt. VK2, VK3 og VK4 rører kjernen og lagringene, så de går som PR til Jonas der reglene krever det.

### Grunnmuren (ingen ny kyst synes ennå)

| Fase | Hva | Filer | Måles og testes |
|---|---|---|---|
| **VK1** Kildene | Vårt eget lager av kartuttrekkene, ny kartutgave for nye kyster (Norge blir på `kart-31`), klimaet fra Copernicus, lisensene lest i originalen | `tools/map/ov.py`, `kart.json`, `tools/climate/`, `kart.yml`, `klima.yml` | Tre norske fliser bygd med ny utgave mot dagens: hvor mye kyst og kai som er flyttet |
| **VK2** Kystpakka | De 22 norske datafilene ut av siden og inn i én pakke per kyst. Norge er den første | `build.mjs`, `src/index.html`, `core/00-proj.js`, `01-world.js`, `06b-coastports.js`, `ui/11-boot.js` | Norge regner helt likt før og etter. Siden blir rundt 2 MB mindre; oppstarten på mobil måles |
| **VK3** Ord, regler og klokke | Regelverk, salgslag, tilsyn, kystvakt og lokal tid slås opp i kystpakka. I dag står Norge skrevet inn rundt 420 steder, og en del regler går på breddegrad | `core/03e-rules.js`, `03d-quota.js`, `03f-fiske.js`, `03-simulation.js`, tekstene | Enhetstester: norske svar uendret. En sjekk som er rød når en ny kyst viser et norsk navn |
| **VK4** Lagringen | Båten og fangstrutene vet hvilken kyst de hører til. Alt som er lagret i dag, er Norge uten endring | `ui/02-format-state.js`, `supabase/` | En gammel lagring åpnes og er lik. **PR til Jonas (lagret spillerdata)** |

### Prøvekysten: Skottland, Shetland og Orknøyene

| Fase | Hva | Måles og testes |
|---|---|---|
| **VK5** Kartet | 57 fliser: land, dybde, kaier, bygg, veier, navn og sjømerker | Punkt 1 i porten. Stikkprøver på Shetland, østkysten og vestkysten |
| **VK6** Stedene | Havnene fra landingslista, med mottak, butikk, verft og hjem etter reglene for handelssteder | Punkt 2. `havnetest` og seiling inn til hver havn |
| **VK7** Fisket | Felt, sesong og pris fra de britiske landingene; svømmekrabbe som ny art | Punkt 3. Kilo i timen med teiner og krok mot landingene. Avgjør hullet over 12 m |
| **VK8** Reglene | Lisens, minstemål, teinegrenser og fredning fra skotsk regelverk | Punkt 4. Enhetstester per regel |
| **VK9** Byggene og båten | Lokalt hjem, mottak, butikk og verft, og én lokal teinebåt | Punkt 5. Blender-bildene og Gemini mot fotografier |
| **VK10** Starten | Valg av kyst ved start, brevet, veiledningen og første tur på skotsk vis | Punkt 6 og 7, i begge formater |
| **VK11** Åpningen | En liten gruppe først, så alle | Punkt 8. Frafallet de første ti minuttene mot Norge |

VK9 venter til de nye byggene og båtene (PR #1131 og #1124) er inne, så vi ikke lager på gammelt grunnlag.

### Deretter, i bølger

| Bølge | Kyster | Hvorfor der | Det som må løses |
|---|---|---|---|
| **1** | Resten av Storbritannia og Irland, Island, Færøyene | Samme ramme, samme slags fiske, åpne data | Rundt fem–ti nye arter, blant dem kamskjell, hvitting, rødspette og kongsnegl |
| **2** | Danmark, Sverige, Finland, Baltikum, Tyskland, Nederland, Belgia, Nord-Frankrike | Samme ramme | Finlands og Sveriges egne dybder er stengt for oss, så vi må bruke EMODnet |
| **3** | New England, så Atlantisk Canada | Beste dybde i verden; naust og samvirkekai passer nesten rett inn | Ny ramme, kartene nær spillerne (egen lagring), og et skriftlig ja fra Canada til dybdedataene |
| **4** | Biscaya, Spania, Portugal, Middelhavet | Tette havner og gode stedsdata | Nesten bare nye arter: sardin, blekksprut, lysing, ansjos, tunfisk |
| **5** | Alaska, Britisk Columbia, vestkysten av USA | Kaier og fiske som passer | Stillehavsartene |
| **6** | Japan, Korea, New Zealand, Australia | Japan har både naust og rorbu i egen form | Kaiene må leses ut av kystlinja; dybden i Japan er for grov |
| **7** | Havnebyer i resten av verden | Kai finnes | Dybde og artstall for hvert land |
| **8** | Kyster der man lander på strand | Her bor de fleste fiskerne i verden | Spillet må først ha strandlanding og åpne småbåter |

## Valgene

**V1. Hvordan bygger vi ut?**
- **A (anbefalt): Én kyst om gangen, hver like god som Norge.** Det er den eneste måten målet ditt holder på.
- B: Hele verden på en gang, enklere. Flere land raskt, men med feil dybde og tomme eller norske havner.
- C: Bare engelskspråklige land. Raskere, men hopper over Island og Norden, der spillet passer best.

**V2. Hvilken kyst først?**
- **A (anbefalt): Skottland, Shetland og Orknøyene.** Best treff på arter, språk og fangsttall, og ingen ny kartramme.
- B: Island og Færøyene. Nærmest det norske fisket, men svakere dybde og et lite marked.
- C: New England. Størst marked og best dybde, men ny ramme og nesten bare nye arter først.

**V3. Hvordan kommer spilleren til en ny kyst?**
- **A (anbefalt): Man velger kyst når man begynner, og kan senere kjøpe seg base på en ny.** Båtene hører til der de er. Innenfor samme kartramme kan man også seile over, for eksempel fra Vestlandet til Shetland.
- B: Man må alltid seile dit. Ekte, men en ny spiller i Skottland måtte begynt i Norge.
- C: Man flytter fritt mellom kystene. Enkelt, men da betyr ikke hjemhavna noe.

## Det jeg har bestemt selv (si fra om du vil ha det annerledes)

- **Én verden, én klokke, kroner overalt.** Topplista blir felles, med filter per kyst. Prisene er landets egne, regnet om til kroner. Klokkeslettet på skjermen blir lokalt; sola følger alt stedet båten er.
- **Land med bare det grove dybdekartet venter** til vi har bedre dybde. Et satellittkart fra Copernicus kan løse mye av det, men lisensen er ikke lest.
- **Russland er ikke med** i bølgene.
- **Ingen fast dato.** Skottland avgjør hvor lang tid en kyst tar.

## Usikkert

- Målingene av dybden er gjort i Norge, der begge kartene trolig har norske målinger i seg. Land med lite målinger kan være dårligere.
- FAO-områdene er store, så artene per land er grove.
- De britiske sjømålingene er ikke lastet ned og prøvd ennå. Vi vet at lisensen er åpen og at de har hull, ikke hvor store hullene er nord i Skottland. Det er det første VK5 må svare på.
- Undersøkelsene av dybdekilder, bygg og havneregistre er gjort av forskningsagenter på én dag. Det som er merket som ikke sjekket der, er ikke sjekket. **Hver lisens leses én gang til før kilden brukes.**
- FAOs tall er CC BY 4.0 med egne tilleggsvilkår. Vi bruker dem til å planlegge, ikke i spillet.
- Jeg har ikke sett på hva det koster å ha kartene nær spillerne. Det må regnes ut før bølge 3, og er ditt valg.
- Rettigheter, forbrukerlov og aldersgrenser utenfor Norge er ikke vurdert her. Det som er avklart, står i `docs/planer/the-cold-blue.md`.

## Det planen ikke gjør

- Den endrer ingenting i Norge ut over at det norske flyttes til sin egen pakke, og det skal regne likt.
- Den lager ikke strandlanding, tråling etter reker eller andre fiskerier spillet ikke har.
- Den oversetter ikke spillet til flere språk enn norsk og engelsk.

## Status

- 29.12.2026: undersøkelsene er gjort og planen er skrevet. Venter på V1–V3 og «kjør på».
