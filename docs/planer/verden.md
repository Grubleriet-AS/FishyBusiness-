# Verden: spillet utenfor Norge

Status 02.01.2027: **VK1–VK4 og VK5 del a (Shetland, steg 346) er flettet.** Ingen ny kyst er åpen for spillerne ennå. Feilen som ble funnet i det norske kartet på veien (sund i Ryfylke som var land, og fem fyr som manglet), er rettet i steg 347. Resten av Skottland (del b, steg 348) er bygd på grenen og i gang med å bli kontrollert. Dagboka står nederst.

Jonas 29.12.2026: «Vi må starte å gjøre oss klare til en internasjonal lansering av spillet, og det betyr at vi må starte å bygge utenfor norges kyst. Vi trenger naust, rorbuer, fiskemottak, utstyrsbutikker, verft, og alt sånt i alle land med kystlinje tror jeg. Se om du finner noe relevant ekte data for alle land i spillet. Vi må også finne ut hvilke arter som faktisk fiskes rundt om vi verden vi har tilgjengelig i spillet. Vi må også se på hvilken kartdata som brukes. Og hvordan dette lastes. Målet mitt er at alt blir like bra som vi har gjort norge nå, og kanskje enda bedre. Vi må være selvkritiske og hele tiden vurdere eget arbeid for å opprettholde en høy grad av realisme og autensitet.»

## Jonas' svar (29.12.2026)

- **Omfanget (V1):** «Jeg tror ikke vi trenger hele verden, men om vi har norge, sverige, danmark, finland, shetland, færøyene, england, irland, skottland, estland, litauen, latvia, polen, tyskland, island, svalbard, grønland, vestkysten av canada, vestkysten av usa så tror jeg vi har nok.» Lista hans gjelder i stedet for bølgene i forslaget. Én kyst om gangen, hver like god som Norge.
- **Første kyst (V2):** «Skottland med øyene».
- **Hvordan man kommer til en ny kyst (V3):** «Velge ved start, base senere».
- **Byggingen:** «Ja, kjør på fase 1». Bare VK1, og resultatet vises før neste.

Slik leser jeg lista der den er åpen (snus med ett ord): Wales, Nord-Irland, Man og Åland er med, fordi de ligger mellom kyster som er med. Nederland, Belgia og Frankrike er ikke med. «Vestkysten av USA» er Washington, Oregon og California, ikke Alaska. Grønland er vest- og sørkysten, der folk bor og fisker.

## Størrelsen og prisen (spurt av Jonas 29.12.2026)

**I dag:** hele Norge med Svalbard er 266 kartbiter på 50 km. De tar 0,5 GB, og de fineste detaljene (fjellsidene) 1,4 GB til. Alt ligger på én server i Helsinki. En spiller henter bare bitene rundt båten, og de blir liggende på enheten. Spillet blir derfor ikke tyngre å laste for spilleren når verden vokser.

| | Biter | Kartet | Med de fineste detaljene overalt |
|---|---:|---:|---:|
| Norge i dag | 266 | 0,5 GB | 1,9 GB |
| Hele lista til Jonas | rundt 1 000 (opptil 1 400 med sjøen rundt) | rundt 2–3 GB | 8–12 GB |
| Hele verden mellom 60° S og 72° N | rundt 11 000 | rundt 21 GB | rundt 90 GB |

Regnet av antall biter med kystlinje ganger snittet av de norske bitene (1,9 MB, og 6,5 MB for detaljene). Tallet for hele verden er lavt satt, for sjøbitene rundt er ikke med.

**Lagringen er billig.** Priser lest 29.12.2026: Cloudflare R2 tar 0,0185 dollar per GB i måneden for nye kunder fra 01.01.2027, de første 10 GB er gratis, og trafikken ut er gratis ([kilde](https://developers.cloudflare.com/r2/pricing/)). Hele verden blir da rundt 1,5 dollar i måneden, og lista til Jonas nesten gratis; i tillegg kommer 0,36 dollar per million hentinger. Hetzners egen lagring koster 6,49 euro i måneden uten mva med 1 TB lagring og 1 TB trafikk ([kilde](https://www.hetzner.com/storage/object-storage/)). Serveren vi har, har 160 GB disk, så lista får plass der.

**Det som koster, er arbeidet.** Hver kyst må ha dybde, havner, priser og regler som er riktige, og noen må kontrollere dem. Spillere i Amerika bør få kartet fra en server nær seg; det trengs først til den siste bølgen.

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

1. **Norgeskartet kan ikke bygges på nytt fra kilden.** Kartutgaven vi er låst til, er slettet hos dem som lager den. Spillerne merker ingenting, for de ferdige pakkene finnes. VK1: nye kyster får sitt eget lager hos oss, og en bygging uten kilde stopper med en feil i stedet for å lage et kart med bare sjø.
2. **Klimatallene er hentet fra en gratistjeneste som bare er for ikke-kommersiell bruk** (Open-Meteo). Dataene er fri, tjenesten er det ikke. VK1: `tools/climate/fetch.py` leser nå de åpne filene i stedet, og tjenesten brukes ikke lenger. Tallene som alt ligger i spillet, er samme data under CC BY 4.0 og står.

## Hvorfor Skottland først

| | Skottland, Shetland og Orknøyene | Island og Færøyene | New England (USA) |
|---|---|---|---|
| Kartramme | 96 fliser, 15 av dem sør for dagens ramme, som må forlenges (rettet i VK1; før sto det 57, som bare var flisene med kystlinje i dagens ramme) | I dagens ramme (68 fliser) | Ny ramme må bygges først |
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
| **VK1** Kildene (**gjort 29.12.2026**, steg 340) | Vårt eget lager av kartuttrekkene, ny kartutgave for nye kyster (Norge blir på `kart-31`), klimaet fra Copernicus, lisensene lest i originalen | `tools/map/ov.py`, `ovarkiv.py`, `kyster.json`, `overture.json`, `overture.yml`, `tools/climate/`, `klima.yml` | Tre norske fliser bygd med ny utgave mot dagens: hvor mye kyst og kai som er flyttet |
| **VK2** Kystpakka | De 22 norske datafilene ut av siden og inn i én pakke per kyst. Norge er den første | `build.mjs`, `src/index.html`, `core/00-proj.js`, `01-world.js`, `06b-coastports.js`, `ui/11-boot.js` | Norge regner helt likt før og etter. Siden blir rundt 3 MB mindre (0,8 MB over nettet); oppstarten på mobil måles |
| **VK3** Ord, regler og klokke | Regelverk, salgslag, tilsyn, kystvakt og lokal tid slås opp i kystpakka. I dag står Norge skrevet inn rundt 420 steder, og en del regler går på breddegrad | `core/03e-rules.js`, `03d-quota.js`, `03f-fiske.js`, `03-simulation.js`, tekstene | Enhetstester: norske svar uendret. En sjekk som er rød når en ny kyst viser et norsk navn |
| **VK4** Lagringen | Båten vet hvilken kyst hun hører til. Alt som er lagret i dag, er Norge uten endring. En lagring fra en kyst utgaven ikke har, stopper oppstarten og røres ikke | `ui/02-format-state.js`, `core/01f-land.js` (ingen endring i databasen) | En gammel lagring åpnes og er lik. **PR til Jonas (lagret spillerdata)** |

### Prøvekysten: Skottland, Shetland og Orknøyene

| Fase | Hva | Måles og testes |
|---|---|---|
| **VK5** Kartet | Rammen forlenges sørover, så 96 fliser: land, dybde, kaier, bygg, veier, navn og sjømerker. **Del a, Shetland, er bygd (steg 346), og del b, resten, også (steg 348)** | Punkt 1 i porten. Stikkprøver på Shetland, østkysten og vestkysten |
| **VK6** Stedene | Havnene fra landingslista, med mottak, butikk, verft og hjem etter reglene for handelssteder | Punkt 2. `havnetest` og seiling inn til hver havn |
| **VK7** Fisket | Felt, sesong og pris fra de britiske landingene; svømmekrabbe som ny art | Punkt 3. Kilo i timen med teiner og krok mot landingene. Avgjør hullet over 12 m |
| **VK8** Reglene | Lisens, minstemål, teinegrenser og fredning fra skotsk regelverk | Punkt 4. Enhetstester per regel |
| **VK9** Byggene og båten | Lokalt hjem, mottak, butikk og verft, og én lokal teinebåt | Punkt 5. Blender-bildene og Gemini mot fotografier |
| **VK10** Starten | Valg av kyst ved start, brevet, veiledningen og første tur på skotsk vis | Punkt 6 og 7, i begge formater |
| **VK11** Åpningen | En liten gruppe først, så alle | Punkt 8. Frafallet de første ti minuttene mot Norge |

VK9 venter til de nye byggene og båtene (PR #1131 og #1124) er inne, så vi ikke lager på gammelt grunnlag.

### Deretter, i bølger (etter lista til Jonas 29.12.2026)

| Bølge | Kyster | Biter | Det som må løses |
|---|---|---:|---|
| **1** | Resten av Storbritannia med Man, Irland, Island, Færøyene | 166 | Fem til ti nye arter, blant dem kamskjell, hvitting, rødspette og kongsnegl |
| **2** | Danmark, Sverige, Finland med Åland, Estland, Latvia, Litauen, Polen, Tyskland | 230 | Sveriges og Finlands egne dybder er stengt for oss, så vi må bruke det europeiske dybdekartet. Østersjøens arter |
| **3** | Grønland, vest og sør | 112 | Dybden: ingen kilde med klar lisens er funnet ennå. Is og isfjell |
| **4** | Vestkysten av Canada og USA | 159 | Ny kartramme, kartet nær spillerne, stillehavsartene, og et skriftlig ja fra Canada til dybdedataene. USA har den beste dybden i verden, så USA bør komme først |

Bitene er talt etter kystlinje; med sjøen rundt blir det noe flere (Skottland gikk fra 71 til 96). Resten av verden er lagt bort. Undersøkelsene av den ligger i `docs/planer/verden/` om det blir aktuelt.

## Valgene (V1–V3 er besvart, se øverst)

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

**V4. Den britiske dybden** (nytt etter VK1) krever at Industrispill AS godtar en lisens og lager en gratis konto. **Besvart 29.12.2026: A.** «Industrispill godtar den britiske dybdelisensen, så fremst det ikke kreves masse ekstra arbeid av oss», og kontoen er laget. Manuelt arbeid skal ikke havne hos Jonas.
- **A (anbefalt): Ja.** Det er den gode dybden, og 72 % av sjøen innen 1 km fra Shetland er målt. Lisensen kan sies opp med seks måneders varsel, og vi må dekke tap de får av vår bruk (`docs/planer/verden/lisenser.md`).
- B: Nei, bruk bare det europeiske kartet. Fritt, men grovere: vanlig feil nær land var 1–7,5 m i Norge, og porten er 3 m.

## Det jeg har bestemt selv (si fra om du vil ha det annerledes)

- **Én verden, én klokke, kroner overalt.** Topplista blir felles, med filter per kyst. Prisene er landets egne, regnet om til kroner. Klokkeslettet på skjermen blir lokalt; sola følger alt stedet båten er.
- **Land med bare det grove dybdekartet venter** til vi har bedre dybde. Et satellittkart fra Copernicus kan løse mye av det, men lisensen er ikke lest.
- **Norge beholder klimatallene sine.** Nye kyster får sine fra de åpne filene. Jeg prøvde å bytte de norske også, og det ville gjort vinteren feil: spillets utgangspunkt er Senja med -2,2 °C om vinteren, som er et tall for land, og med nye tall ville Bergenskysten (Marstein) fått 2,0 °C der kilden har 3,5 over sjøen. I dag har spillet 3,4. Skal Norge byttes en gang, må utgangspunktet på Senja flyttes samtidig.
- **Russland er ikke med** i bølgene.
- **Ingen fast dato.** Skottland avgjør hvor lang tid en kyst tar.

## Usikkert

- Målingene av dybden er gjort i Norge, der begge kartene trolig har norske målinger i seg. Land med lite målinger kan være dårligere.
- FAO-områdene er store, så artene per land er grove.
- Dybden i Skottland er målt for alle områdene (VK5 del b, tabellen i 4.9e i `docs/systemer/kart-og-terreng.md`): østkysten (1,7 m), sørvest (2,2 m) og Ytre Hebridene (2,8 m) holder kravet på 3 m der ingen har målt, Shetland (3,1 m) er godtatt, og Orknøyene er 2 cm over. Nordvest (5,3 m) og Skye og Mull (6,1 m) gjør ikke det; de er dype fjorder.
- Undersøkelsene av dybdekilder, bygg og havneregistre er gjort av forskningsagenter på én dag. Det som er merket som ikke sjekket der, er ikke sjekket. **Hver lisens leses én gang til før kilden brukes;** det er gjort for det Skottland trenger (`docs/planer/verden/lisenser.md`).
- FAOs tall er CC BY 4.0 med egne tilleggsvilkår. Vi bruker dem til å planlegge, ikke i spillet.
- Rettigheter, forbrukerlov og aldersgrenser utenfor Norge er ikke vurdert her. Det som er avklart, står i `docs/planer/the-cold-blue.md`.

## Det planen ikke gjør

- Den endrer ingenting i Norge ut over at det norske flyttes til sin egen pakke, og det skal regne likt.
- Den lager ikke strandlanding, tråling etter reker eller andre fiskerier spillet ikke har.
- Den oversetter ikke spillet til flere språk enn norsk og engelsk.

## VK1: resultatet (steg 340, 29.12.2026)

1. **Kartutgaven per kyst.** `tools/map/kyster.json` sier hvilken utgave hver kyst bygges av. Norge står på `kart-31`. Skottland har sitt eget lager hos oss: releasen `overture-2` (1,15 GB, 96 biter), laget av `.github/workflows/overture.yml`. **Prøvd:** fire biter (Lerwick, Peterhead, Mallaig og Fife), 13 deler hver, bygd fra kilden og fra lageret med kilden stengt, er like byte for byte. Prøven er rød når hver tusende bygning og vei tas bort.
2. **Tre norske biter bygd med den nye utgaven** mot dem spillerne har. Den nye er trygg å bruke:

| Bit | Kystlinja flyttet, snitt | Kaier som står | Bygg i dag → ny |
|---|---:|---:|---:|
| Egersund | 0,00 m | 100 % | 19 418 → 19 419 |
| Kristiansund | 0,03 m | 99,5 % | 37 131 → 37 198 |
| Båtsfjord | 0,01 m | 99,6 % | 2 761 → 2 833 |

3. **Klimaet** hentes fra de åpne filene til ERA5 og NOAA. De 32 punktene er regnet på nytt. Ute i havet er de like (0,02–0,08 °C, 1–4 % i vind). Nær land er den gamle tjenesten kaldere om vinteren og stillere, fordi den ga tall fra en rute på land: Lindesnes i januar 7,7 mot 10,9 m/s. **Tallene i spillet er ikke byttet,** og bør ikke byttes alene: vinteren i Norge treffer kilden innen rundt en halv grad i dag, og ville blitt 1–2 °C for kald (`tools/verden/vaereffekt.py`). Et nytt punkt på Shetland får vinden 4 % høyere enn den skal målt mot Norge; det rettes når punktene lages i VK5.
4. **Lisensene** er lest i originalen (`docs/planer/verden/lisenser.md`). Alt Skottland trenger, kan brukes. Fire kilder manglet på kildesiden vår; rettet på grenen, krever Jonas.
5. **Hvor Skottland er målt** (nytt, `tools/verden/ukho.py`): andelen av sjøen innen 1 km fra land som har britiske sjømålinger.

| Shetland | Sørvest | Nordvest | Orknøyene | Østkysten | Ytre Hebridene |
|---:|---:|---:|---:|---:|---:|
| 72 % | 66 % | 61 % | 60 % | 48 % | 42 % |

**Det betyr at Shetland bør komme først i VK5,** og at Ytre Hebridene trolig ikke klarer porten på 3 m uten bedre dybde. Kommer de ikke gjennom, åpnes de senere enn resten.

**Funnet for VK5: byggeskriptene tar Norge for gitt** tre steder, og de må rettes før en skotsk bit kan bli et helt kart: `cover_tile` i `coast.py` og navnene i `chart.py` spør om Norges landmaske, og `national.py` deler ut biter bare til Norge. Sjømerkene hentes av et utdrag som bare har Norge.

## Status

- 29.12.2026: undersøkelsene er gjort og planen er skrevet.
- 29.12.2026: Jonas svarte på V1–V3 og sa «kjør på fase 1». VK1 er gjort på grenen `claude/friendly-knuth-gswqdb`.
- 29.12.2026: Jonas sa ja til V4 og til VK2 («Ja, lag PR-en og start fase 2 etterpå»). VK2 er kartlagt og delt i to (`docs/planer/start/341.md`); den bygges når PR #1138 er flettet.
- 29.12.2026: #1138 er flettet. De britiske dybdene er hentet én gang for hånd som prøve (1 382 målinger, 89 GB ned, 6,4 GB krympet, ingen mangler), men en økt får ikke lage utgivelser på GitHub. Jonas: «lag jobben som egen PR». Jobben er steg 342 (`tools/verden/ukdybde.py`), og den kan hente andre britiske kyster senere.
- 29.12.2026: **VK2 del a er bygget.** Alt spillet vet om kysten, ligger i én pakke i koden (`COAST_PACK` i `core/01-world.js`), med det som er felles for alle kyster (isen og havflåten) for seg i `FRAME_PACK`. Det som regnes ut av dem, regnes i ett steg til slutt (`coastStart`). Alle navn i kjernen er like før og etter (målt på nytt 30.12.2026 med byggene fra #1131 inne: 1 627 navn), og 1 260 svar på åtte steder fra Kristiansand til Vardø. Del b er prøvd i en kopi der kysten først kom inn ved oppstarten: `boottest` og `trip2` gikk.
- 31.12.2026: del a er flettet (#1178), og alle 1 382 britiske målingene rundt Skottland ligger i utgivelsen `ukdybde-3` (#1142, #1180, #1181). **VK2 del b er bygget:** pakka ligger i to egne filer, og siden gikk fra 11,09 til 7,98 MB. En prøve med pakka holdt igjen fant ett krasj: 3D-delen leste fyrlyktene mens skriptet ble lastet. Tida til brevet med 4× strupet CPU og 20 Mbit/s, median av fem runder: første besøk 11,7 til 11,0 s, samme utgave igjen 7,7 til 7,1 s, dagen etter et slipp 8,5 til 7,6 s. Der hentes 3,2 MB i stedet for 4,1.
- 31.12.2026: #1190 er flettet, og del b er på testadressen. Jonas: «start fase 3 når #1190 er flettet». VK3 er steg 343, delt i tre (`docs/planer/start/343.md`). **Del a er bygget:** hvert land har sitt eget regelverk (`core/01f-land.js`), og en kyst uten eget regelverk stopper oppstarten i stedet for å få Norges. 383 856 norske svar er like før og etter. Klokka trenger ikke bygges om for Skottland: den går i UTC, og sola regnes fra stedet.
- 31.12.2026: #1191 (del a) er flettet og på testadressen. Jonas: «Ja, flett og start del 2». **Del b er bygget** (#1192): kvotene, trekkene, MVA og skatten kommer fra landets regelverk, og de norske ordningene finnes ikke på en annen kyst. Norge er uendret (332 297 svar og 1 872 leveringer). Neste er del c, tekstene.
- 31.12.2026: #1192 (del b) er flettet og på testadressen. Jonas: «start del 3 når #1192 er flettet». **Del c er bygget** (#1200), og med den er VK3 ferdig: navnene på etatene, hjemlene, årstidene og kortene i Regler-appen kommer fra landets bok, og en sjekk er rød når en ny kyst viser et norsk navn. Norges tekster er like, ord for ord, på norsk og engelsk. Det som fortsatt er norsk, står med grunn i `docs/planer/start/343.md`. Neste er VK4, lagringen, som går som PR til Jonas.
- 31.12.2026: #1200 (del c) er flettet og på testadressen. Jonas: «Ja» til å starte fase 4 som en PR han sier ja til. **VK4 er bygget** (steg 345, #1209): hver båt vet hvilken kyst hun hører til, og en norsk lagring er lik tegn for tegn. Åpner en utgave uten Skottland en skotsk lagring, stopper oppstarten med en beskjed, og ingenting røres på enheten eller kontoen. Før ville båten blitt flyttet til en norsk havn og lagret der. Databasen er ikke endret. Hvordan det virker: «Kysten i lagringen» i `docs/systemer/skyen-og-felles-verden.md`. Neste er VK5, kartet.
- 31.12.2026: #1209 (VK4) er flettet. Jonas: «Ja» til «Vil du at jeg starter fase 5, kartet over Skottland, med Shetland først?». VK5 er delt i to. **Del a er bygget** (steg 346, #1213): verktøyene kan bygge en annen kyst enn Norge, og de tolv bitene i Shetland er bygd, talt mot kilden og åpnet i spillet på prøve. Norge er likt på 70 av 70 deler. Dybden der ingen har målt, bommer vanligvis 3,1 m mot kravet på 3 (det europeiske kartet alene: 5,7). Alt står i 4.9e i `docs/systemer/kart-og-terreng.md`. **Funnet underveis:** sund i Norge er land i kartet som er ute, og fem fyr mangler (steg 347). Resten av Skottland er del b (steg 348).
- 02.01.2027: Jonas: «ja, godtar 3,1 m, flett #1213 og start steg 347». #1213 er flettet, og 3,1 m er skrevet inn som grensen for de tolv bitene i Shetland (`grense` i `tools/map/ukflis.py`); de andre kystene har fortsatt 3 m. **Steg 347 er bygget** (#1240): det var to steder og ikke fem (Sjernarøyane og Fisterøyene; de tre andre var en målefeil). Sundene er sjø, og husene, kaiene, ferjene, farledene og strømmen følger med. Resten av kartet er likt, og hele Norge er målt mot kystlinja uten at flere slike steder ble funnet.
- 02.01.2027: #1240 (steg 347) er flettet og på testadressen. Jonas: «start steg 348 når #1240 er flettet». **Del b er bygget** (#1249): alle 96 bitene lages av én jobb på GitHub og telles mot kilden, klippene har fått laserhøyder der den skotske staten har målt fritt, været har 18 egne punkter, og oversikten har sundene på Shetland og Ytre Hebridene som sjø (385 km²). Ingenting av det når spillerne før kysten åpnes. **Funnet underveis:** det britiske rutenettet må regnes om via lengde og bredde, ellers havner alt 64–116 m feil.

## Det VK4 gir videre til de neste fasene

- **VK6, rammen** (fra VK5 del b): `MAPB` i `core/01-world.js` slutter på y 1 720. Campbeltown, Solway og Eyemouth ligger sør for det. Oversikten for dem er laget (`tools/map/kystramme.py`), så det er bare tallet som gjenstår, sammen med en sjekk av at norske ruter går likt. Kildelinja i kartplotteren må ha med de britiske sjømålingene, EMODnet og Copernicus før noen ser kartet.
- **VK6, havnene:** id-en på en havn utenfor Norge starter med kysten og en bindestrek (`skottland-lerwick`), høyst 40 tegn, bokstaver, tall, `_` og `-`. En havn uten det stopper oppstarten (`kystHavner`).
- **VK7, fisket:** `world_get` gir de 4 000 rutene der de andre har tatt mest, samlet for alle kyster. Når flere kyster er åpne, må den spørre om området rundt båtene, ellers fyller den ene kysten plassen til den andre. Det krever en ny funksjon på serveren ved siden av den gamle.
- **VK9, byggene** (fra VK5 del a): de vanlige husene på Shetland får spillets norske farger, røde, hvite og gule trehus. Lerwick og Scalloway er grå stein og lys puss, og en stor hall på kaia blir tegnet som et hus med fem etasjer vinduer. Fargene og hallene må følge kysten.
- **VK10, starten:** i dag må alle båtene i en lagring være på kysten spillet er på (`saveFremmed`). Skal en spiller ha båter på to kyster, løses det opp her, sammen med hjemstedet, skatten og kvotene.
- **VK11, åpningen:** nødbremsen setter spillet tilbake til utgaven før. Er det en utgave uten den nye kysten, kommer ikke spillerne der inn før en ny utgave er ute; lagringen deres er trygg. Åpningen av en kyst bør derfor slippes for seg, uten andre endringer i samme utgave.
- **Bølge 4, vestkysten av Canada og USA:** kysten trenger en egen ramme, lagt på en ledig plass i det felles kartet. Serveren tar imot plasser innen 5 000 km fra midten, og x fra 2 600 til 5 000 er ledig.
