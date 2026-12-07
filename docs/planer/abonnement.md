# Abonnement: Rederikontoret (plan 06.12.2026)

Status: **plan, ingenting bygd. Venter på valgene V1–V6 og «kjør på».** Jonas 07.12.2026 heller mot V1 D (Kystrapporten).

## Hva Jonas ba om

Jonas 06.12.2026: «Jeg ønsker å lage en slags abonnement-modell til spillet som ikke konkurrerer med inntektskildene jeg allerede har nå. Kan du hjelpe med å lage en god plan for dette basert på analyse av salg, forbedringsforslag og ønsker?»

Fra før (`docs/engasjement.md`, «Vurderes senere»): «abonnement («Rederi-medlemskap») med bekvemmeligheter der ingenting går tapt ved oppsigelse (vent til betalingsviljen for kosmetikk er kjent)». Regelen fra 18.11.2026: abonnementsstatus skal synes på kartet og topplista; bare kjøpte spillfordeler synes aldri.

## Analysen

Tallene er lest i produksjonsdatabasen 06.12.2026 (`purchases`, `grants`, `players`, `sessions`, `feedback`). Økter og hendelser finnes bare for spillere som deler statistikk, så alt som bygger på `sessions`, er nedre grenser.

### Salget (17.11–06.12.2026, tre uker)

- **58 746 kr på 1 386 betalte kjøp fra 157 kjøpere.** Per uke: 17 437 kr (uke fra 16.11), 15 778 kr (23.11), 25 376 kr (30.11, 101 kjøpere).
- **Hva som selger:**

  | Vare | Kroner | Andel |
  |---|---|---|
  | Hopp over resten av ruta | 17 639 | 30 % |
  | Pakkene (Sjøværspakken 11 205, Black Week 1 497) | 12 702 | 22 % |
  | Skippertak | 8 172 | 14 % |
  | Haill og luksushaill | 7 579 | 13 % |
  | Verftet ferdig nå | 7 391 | 13 % |
  | Turbotrim | 5 118 | 9 % |
  | Kosmetikk (malingsdesign, 5 kjøp) | 145 | 0,2 % |

  Alt som selger, er **tid og fart**. Haill alene er ikke størst (antakelsen fra 06.10.2026 holder ikke): hoppet er størst, og 243 av de 653 hoppene kostet under 10 kr.
- **Inntekten er konsentrert.** Medianen for en kjøper er 96 kr i alt, snittet 374 kr. De 16 største (10 %) står for 55 %, og de 34 som har brukt 500 kr eller mer, for 78 % (45 559 kr). 57 kjøpere har brukt under 50 kr.
- **Kjøpelysten faller fort.** Av de 65 som kjøpte første gang for minst 14 dager siden: 64 kjøpte i første uke (21 872 kr), 24 i andre (37 %, 8 247 kr), 14 i tredje (22 %, 6 426 kr). 48 av de 65 spiller fortsatt (sett siste 7 dager), og **28 av dem har ikke kjøpt noe den siste uka** (187 kr i snitt i alt). 16 er borte.
- **De som blir, betaler.** Andelen kjøpere blant registrerte etter antall dager spilt: 1 dag 4,6 %, 2 dager 9,6 %, 3–6 dager 21 %, 7–13 dager 33 %, 14 dager eller mer 48,5 % (33 av 68, 724 kr i snitt).
- **Kosmetikken selger ikke.** Fem kjøp på tre uker. Betalingsviljen for kosmetikk alene er altså kjent nå, og den er lav slik den selges i dag.
- **Halvparten fullfører ikke betalingen.** 332 spillere har startet en betaling hos Stripe, 157 har betalt: 175 (53 %) gjorde det aldri. Undersøkt 06.12.2026 (`purchases` og `events`, ikke Stripe):
  - **Det er den første betalingen som stopper dem.** Et forsøk fra en som aldri har betalt, fullføres i 33 % av tilfellene (159 av 483); har spilleren betalt én gang, er det 82 %, og etter tre betalinger 92–94 %.
  - **Enheten avgjør.** Første forsøk fullføres av 42 % på iPhone (25 s fra trykk til betalt), 29 % på PC og 19 % på Android (52 s). Fra andre kjøp er alle på 87–96 % og 16–25 s: betalingsmåten er da lagret.
  - **De ser på siden og går.** Tre av fire som avbryter, er tilbake i spillet innen 40 sekunder (medianen 20 s). Bare 17 % blir lenger enn 40 sekunder; det er der avviste kort og BankID i tilfelle ligger.
  - **De fleste prøvde én gang, på det billigste:** 144 av de 175 har ett forsøk, 113 så aldri på noe over 19 kr, og «Ferdig nå» (153) og hoppet (110) er første forsøk for 263 av 334. 152 av de 175 har vært inne siste 7 dager.
  - **Ingen feil hos oss forklarer det:** én `shop-checkout` 500 i feillista. Webhooken har svart 500 sju ganger 05.–06.12 («db: upstream request timeout»); det forsinker leveringen, ikke betalingen.
  - **Stripe (Jonas' bilder 07.12.2026):** kort, Apple Pay, Google Pay, Link og Klarna er slått på; Vipps står ikke i lista (forespørsel sendt). Av 924 kortbetalinger siste tre måneder gikk 98,48 % gjennom: 14 feilet (11 uten dekning, 1 ugyldig konto, 1 stoppet av Radar, 1 for mange forsøk). 3D Secure ble brukt i 3,35 % og feilet aldri. Avviste kort og BankID er altså ikke årsaken: de 444 avbrutte forsøkene ble forlatt før noen prøvde å betale.
  - **I koden:** `shop-checkout` sendte ikke spillerens e-post (`customer_email`), så den måtte skrives inn sammen med kortet ved første betaling. Rettet 07.12.2026 sammen med teksten under knappen (`docs/systemer/handel-og-steder.md`, «Første betaling skal gå fort»); venter på at Jonas fletter PR-en.
  - Ikke sett: fordelingen mellom Apple Pay, Google Pay, Link, Klarna og inntastet kort (fanen «Payment methods»).
- **Veksten:** 7 646 nye spillere uka fra 30.11 (rundt 1 500 om dagen fra 02.12), mot 756 og 442 ukene før. Av de 756 fra uka 16.11 kom minst 130 (17 %) tilbake etter 7 dager og minst 87 (11,5 %) etter 14. Hvor mange av de nye som blir, vet vi først om en til to uker.

### Tilbakemeldingene (771, 05.10–06.12.2026, alle lest)

- **Ingen nevner abonnement, medlemskap, premium eller «pay to win».** Etterspørselen kan ikke leses ut; bare hva et abonnement kunne inneholdt.
- **Tonen overfor betaling er nøytral til velvillig.** Ingen klager på prisene eller på at spillet selger noe. Én spør hvordan han kan «sponse pådriveren av dette fantastiske prosjektet» (#609), to foreslår selv betalte ting (#58, #252).
- **Det som irriterer betalende, er timer som brenner uten verdi:** pakken til 499 kr og luksushaillen mens båten ligger værfast (#550, #305), og hoppet til 79 kr som ikke tok med bøtingen (#554). Kjøpene er sjekket i databasen: alle fem klagene (#243, #305, #550, #554, #719/#720) er levert; #243 er refundert, og #719/#720 ble levert 4 minutter etter betalingen (Turbotrim 2 timer, webhooken sen). Ingen tapte kjøp, men sakene står som nye.
- **Det spillerne ber om, som ikke er mer fisk eller fart:**
  - oversikt og statistikk (17): kvote brukt per art (#507), prosent per art om bord (#545), når garna er klare (#614, #455), båtpriser på telefonen (#200, #582), værkart for området (#407)
  - egne merker og lagrede fiskeplasser (7): «sette "pinpoints" på kartet» (#711), «der hvor jeg tidligere har fisket blir lagret i plotteren» (#710)
  - mer styring av mannskapet (ca. 15) og mer i Driftsplanen (8 ønsker, 28 feilrapporter): «Nå må jeg fiske aktivt selv hele tiden og det har jeg forsåvidt ikke tid til» (#624)
  - eierskap: innrede sjøboden (#430), lager for redskap (#521), bytte hjemmehavn (#311)
  - sosialt: chat (#762, #759, #745), «starte rederi sammen online» (#420)
- **Friksjonen de klager på** er den enkeltkjøpene selger seg på: været (10), hvile og trøtthet (11), venting (10), avstand (8), og kvoten som tar slutt (20).

### Hva dette sier om et abonnement

1. **Det må ikke inneholde tid, fart eller fangst.** De 34 største kjøperne bruker 500–4 200 kr på tre uker på nettopp det. En månedspris som ga dem noe av det, eller rabatt på det, bytter tusenlapper mot en femtilapp.
2. **Det har et hull å fylle:** de som fortsatt spiller, men har sluttet å kjøpe (28 av 48), og de som spiller i ukevis uten å kjøpe (halvparten av dem med 14 dager eller mer). Enkeltkjøpene treffer de utålmodige; et abonnement må treffe de trofaste.
3. **Kosmetikk kan legges inn uten tap** (145 kr på tre uker), men kan ikke bære abonnementet alene.
4. **Det spillerne ber om utenom fisk og fart, er rederiets kontor:** oversikt, egne merker, eierskap og status. Det er innholdet.

## Hva som finnes i dag

- **Butikken:** `src/js/ui/10i-shop.js` (`SHOP_PRODUCT`, `shopMode`, `shopClaim4`, `srvApply`), `supabase/functions/shop-checkout/index.ts` (Stripe Checkout, `mode: 'payment'`, skattekoden `txcd_10201001` som er «not a subscription»), `supabase/functions/stripe-webhook/index.ts` (46 linjer), `_shared/kjop.mjs` (`sessionVerdict`).
- **Databasen:** `products` (41 rader, `kind` er `booster` eller `skin`), `purchases`, `grants` (det som er levert), `entitlements` (varig eie; brukt av malingsdesignene, `20261007100000_designs.sql`, og av `pos_put` for å vise bare eide design, `20261105140000_liv_owned.sql`), `shop_quote`, `shop_paid`, `shop_state`.
- **Synlig status:** Founder-nummeret på topplista og profilen (`founders`, `top_list`, `profile_get`), vimplene fra milepælene, Malerverkstedet (`ui/10j-paint.js`).
- **Ingenting om abonnement:** ingen Stripe-kunde per spiller, ingen fornyelse, ingen oppsigelse, ingenting i `src/legal/`.
- Alt planen rører av dette, er `hoy` i `tools/ci/risiko.py` og går som PR til Jonas.

## Forslaget: Rederikontoret

Ett månedsabonnement. Medlemmet får rederiets kontor: oversikten, verktøyene og merket på båten. Ikke fisk, ikke fart, ikke tid, og ingen rabatt på det som selges enkeltvis (V1 A).

| Del | Innhold | Hvorfor det ikke konkurrerer |
|---|---|---|
| **Synlig** | Rederivimpel på båten, medlemsmerke på topplista, profilen og AIS-kortet | Selges ikke i dag; regelen fra 18.11.2026 sier at det skal synes |
| **Malerverkstedet** | Alle design, flagg, skrifter og logo så lenge man er medlem, og **månedens design** som beholdes for alltid | Kosmetikken er 0,2 % av salget |
| **Kontoret** | Fangstdagbok (hva, hvor, når, kroner per tur og per felt), kvoten brukt per art, klokke på redskap i sjøen, flere egne merker og lagrede fiskeplasser | Finnes ikke i dag; spillerne ber om det (17 + 7 tilbakemeldinger) |
| **Støttespiller** | Navnet på en side for støttespillere, og en hilsen i Meldinger hver måned med hva pengene gikk til | #609; koster ingenting å gi |

- **Gratisspilleren mister ingenting:** alt som finnes i dag, er som før. Kontoret er nytt.
- **Ingenting går tapt ved oppsigelse:** månedens design, dagboka og merkene beholdes. Dagboka slutter å fylles og kan fortsatt leses; merker over gratistallet kan ses og slettes, ikke legges til. Utseendet fra medlemskatalogen huskes og kommer tilbake om man melder seg inn igjen.
- **Tre sløyfer:** nå: klokka på redskapet og kvoten per art; i dag: dagboka etter hver levering; denne uka og måneden: månedens design og hilsenen.
- **Starter ikke på null:** dagboka fylles fra landingene serveren alt har (`landings`), så den er full første dag.
- **Måles** i trakten og i en egen fane i admin, med kontrollen mot enkeltkjøpene (AB5).

### Det som er holdt utenfor, med vilje

- **Haill, trim, Skippertak, hopp og «Ferdig nå», og rabatt på dem.** Se punkt 1 over.
- **Mer kvote.** Det mest etterspurte (20), men det er spillets kjerne og regelverket, ikke bekvemmelighet. Hører til `docs/planer/kvotemarkedet.md`.
- **Dypere automatikk i Driftsplanen.** Mest ønsket og mest ustabilt (28 feilrapporter). Den må virke for alle før noe rundt den selges, og mer automatikk mens man er borte, er framdrift for penger. Vurderes etter AB5.
- **Chat og rederi med venner.** Sosialt skal være additivt og åpent; et rederi der bare betalende kan være med, deler vennegjenger.

## Ny retning: Kystrapporten (Jonas 07.12.2026)

Jonas 07.12.2026: «jeg tenker fortsatt at det kan være en god ide å lage et abonnement, men da kanskje med fangstdata, rapporter samt andre ting som gjør det lettere å finne fisk eller sånne ting. Kanskje noe som skaper synergi-effekter med de andre betalte boosterne vi har i spillet i dag, fordi det kan stimulere til mersalg».

Dette er V1 D under. Det er ikke lenger et abonnement uten spillfordel: medlemmet kjøper kunnskap. Tanken som bærer det: **boosterne selger timer, abonnementet sier hvor og når timene er verdt mest.** Da øker hver booster i verdi i stedet for å bli erstattet.

### Hva spillet alt har, og hvor abonnementet legger seg

- **Lokalt, for spillkroner:** ekkoloddet (1 nm), CHIRP (1,5 nm, 13 900 kr) og sonaren (3 nm, 150 000 kr) tegner varmekartet rundt båten (`HEAT.tiers`, `docs/systemer/baater.md`). Fiskeguiden har artene og sesongene, puben gir et rykte en sjelden gang, og «Vær» har varselet (`hsAtFc`).
- **Abonnementet er det regionale laget:** hvor langs kysten det lønner seg å dra, og når. Det erstatter ikke utstyret: rapporten sier hvilket felt, ekkoloddet sier hvor på feltet. Utstyret for spillkroner beholder verdien sin.

### Innholdet, og hva hver del selger

| Del | Hva medlemmet får | Synergien |
|---|---|---|
| **Kystrapporten** | Hver spilldag: de beste feltene per art i regionen og langs kysten, i kg per time, fra det flåten faktisk leverte det siste døgnet (`landings`) og fiskerimodellen (`density`, bestanden) | Gode felt ligger ofte langt unna: **hopp og trim** |
| **Haill-rådet** | På feltet: «her og nå gir en haill rundt 41 000 kr ekstra de neste 24 timene», regnet av fisken, været og båten | **Haill** kjøpt i rett øyeblikk; færre «aktivert, men ingen fisk» (#268, #60) |
| **Værvinduet** | Når sjøen holder båten ved kai de neste to døgnene, sett mot boosterne som går | **Alle tidsboosterne**: ingen starter 72 timer rett før en storm (#550, #305) |
| **Prisvarselet** | Hvilket mottak som betaler best for det som ligger i rommet nå, med avstand og tid | Lengre leveringsturer: **hopp og trim** |
| **Fangstdagboka** | Egne tall per felt, redskap og tur, med hva hver booster ga («haillen ga 412 kg ekstra», «trimmen sparte 3 t 10 min») | Kvitteringen som gjør neste kjøp lett |
| **Synlig** | Vimpel og merke, som før | – |

- **Ærlig vare:** rapporten bygger på ekte leveringer og samme modell som fangsten. Mange medlemmer på samme felt fisker det ned (bestanden er spillernes avvik, `STK`), så rådet er ferskvare og balanserer seg selv.
- **Aldri hvem:** bare felt og tall, ingen båter og ingen spillere. Haill-bruk synes aldri; tallene i rapporten regnes uten haill.
- **Alt kan fortsatt nås uten å betale:** den som leser Fiskeguiden, følger flåten på AIS og bruker ekkoloddet, finner de samme feltene. Medlemmet sparer letingen.
- **Fortsatt ingen forbruksvarer og ingen rabatt** i abonnementet. Synergien er at boosterne blir mer verdt, ikke billigere.

### Det som må avgjøres på nytt

- **Merket på topplista (V6).** Regelen fra 18.11.2026 sier at abonnementsstatus synes, og at bare kjøpte spillfordeler aldri synes. Med Kystrapporten er abonnementet en spillfordel. A (anbefalt): merket synes som planlagt; det er et medlemskap, ikke en booster, og fordelen er kunnskap alle kan skaffe seg. B: merket skjules.
- **V4 får en ny side.** Timer som står stille når båten ligger værfast, er den sterkeste synergien som finnes («værgaranti»: medlemmets boostere brenner aldri i uvær). Det taler for V4 B. Mot: den som betalte 499 kr for en pakke, må da betale mer for å få det han trodde han kjøpte. Værvinduet over gir medlemmet varselet uansett valg.
- **V3 prisen.** Med spillfordel tåler abonnementet 79 kr (det en luksushaill koster) bedre enn 59 kr.

### Usikkert ved denne retningen

- **Kan ta fra hoppet.** Bedre kunnskap kan også gi kortere turer. Jeg tror det motsatte, men det er ikke målt; AB5 måler det.
- **Serverlasten.** Rapporten må regnes én gang i timen til en liten tabell (som `top_cache`), aldri per spiller: databasen hadde tidsavbrudd 5.–6. desember.
- **Haill-rådets tall** må stemme godt nok med det spilleren faktisk får, ellers blir det en klage. Det trenger en test mot simuleringen før det vises.
- **Ingen har bedt om abonnement,** men én spiller foreslo selv å selge «ekkolodd rapport» for et valgt område (#58), og 17 ber om oversikt og statistikk.

### Fasene med denne retningen

AB1 og AB2 (serveren, klienten og vilkårene) er som under. Så:

- **AB3 Fangstdagboka med booster-kvitteringen.** Mest på klienten, ingen ny serverlast. Viser verdien av boosterne fra første dag.
- **AB4 Kystrapporten og prisvarselet.** En tabell regnet hver time på serveren, lest av medlemmene. Stikkprøver sør, midt og nord.
- **AB5 Haill-rådet og værvinduet.** Kjernen regner; enhetstester mot simuleringen.
- **AB6 Målingen** (som AB5 under): medlemmenes enkeltkjøp før og etter, mot kontrollgruppa. Her avgjøres om synergien er ekte.
- Vimpelen, medlemskatalogen i Malerverkstedet og støttespillersiden tas etterpå, om de tas.

## Fasene

Hver fase er én økt. Alt i AB1–AB3 er `hoy` og blir PR-er Jonas fletter.

**AB1 Serveren.**
- Bygger: tabellen `subs` (spiller, Stripe-kunde og -abonnement, status, betalt til, sagt opp fra), varen `medlem` i `products`, `medlem_state()` (det spillet spør om), en ny funksjon `medlem-checkout` (Stripe Checkout i `mode: 'subscription'`, oppsigelse og angring som egne kall), og webhooken utvidet med fornyelse, feilet trekk og avsluttet abonnement. Bare tillegg: ingen RPC en sluppet versjon kaller, endres.
- Filer: `supabase/migrations/<dato>_medlem.sql`, ny `supabase/functions/medlem-checkout/`, `supabase/functions/stripe-webhook/index.ts`, `supabase/functions/_shared/kjop.mjs`.
- Tester: enhetstest av dommen over Stripes hendelser (ren funksjon i `_shared/`, sett rød først), `sqltest.py` (medlem til betalt-til-datoen, ikke lenger; oppsigelse virker ut perioden; refusjon tar medlemskapet; alt slettes med kontoen), `tools/ci/migsjekk.py` «ok».
- Måles: ingenting ennå.

**AB2 Klienten og det juridiske.**
- Bygger: siden «Rederikontoret» (hva man får, prisen per måned med 💎, at det fornyes, hvordan man sier opp), knappen merket som bestilling med betalingsplikt, «Si opp» med ett trykk og bekreftelse, kvittering i Meldinger, og vilkårene.
- Filer: ny `src/js/ui/10w-medlem.js` (inn i malen og `COVER`), `ui/10i-shop.js` (`srvApply`), `src/styles.css`, `src/legal/` (vilkår og personvern: Stripe-kunde, fornyelse, angrerett, oppsigelse).
- Tester: `tests/run.py changed`, en ny lett test av siden uten sky (`shopMode` «test»), skjermbilder i 800×1280 og 1280×800, ett `ask_gemini`-kall etter malen for mobil-UX.
- Jonas gjør: Stripe (produktet, webhook-hendelsene, skattekoden for abonnement), en ekte innmelding og oppsigelse på testadressen (`docs/spill-dette/`).

**AB3 Det som synes.**
- Bygger: vimpelen og medlemsmerket (topplista, profilen, AIS-kortet), medlemskatalogen i Malerverkstedet, månedens design.
- Filer: `ui/10j-paint.js`, `ui/10h-world.js`, `ui/10v-profil.js`, en migrering med nye utgaver av `pos_put`-sjekken og listene der medlemsflagget skal med (nye navn ved siden av de gamle).
- Tester: `sqltest.py` (et design fra katalogen synes bare mens kontoen er medlem; månedens design blir stående), `vesseltest.py` for utseendet, skjermbilder i begge formater.

**AB4 Kontoret.**
- Bygger: fangstdagboka fra `landings` og spillets egen logg, kvoten per art, klokka på redskap i sjøen, flere egne merker. Rene funksjoner i kjernen får enhetstester.
- Filer: ny del i `src/js/ui/phone/` (slå opp i kodekartet), `core/` der tallene regnes, `ui/03-map.js` for merkene.
- Tester: `node tests/unit/run.mjs`, `tests/run.py changed`, skjermbilder i begge formater. `middels` der kjernen røres: PR med `venter-pa-jonas`.

**AB5 Målingen.**
- Bygger: hendelsene `sub_view`, `sub_start`, `sub_paid`, `sub_cancel`, og en fane i admin: medlemmer, kroner per måned, oppsigelser, og **kontrollen mot enkeltkjøpene**: hva medlemmene brukte på enkeltkjøp de 14 dagene før og etter innmeldingen, mot kjøpere i samme forbruksgruppe som ikke er medlemmer.
- Regelen: faller medlemmenes enkeltkjøp med mer enn månedsprisen mot kontrollgruppa, er abonnementet en konkurrent, og innholdet tas opp på nytt før AB6.

**AB6 Senere, bare hvis AB5 sier ja:** det neste i kontoret (lagrede driftsplaner, vaktlister for mannskapet, sjøboden), ett av gangen.

## Valgene

**V1 Innholdet.**
- **A (anbefalt): Rederikontoret som over,** uten forbruksvarer og uten rabatt. Det eneste som sikkert ikke tar fra dagens salg.
- B: A pluss en månedlig tildeling (for eksempel to haill og én «Ferdig nå»). Lettere å selge, men de 34 som står for 78 %, får da billigere det de i dag betaler full pris for.
- C: A pluss 10–15 % medlemsrabatt på enkeltkjøp. Samme tap, og det skalerer med de største kjøperne.

- **D (anbefalt fra 07.12.2026): Kystrapporten** (se «Ny retning»): kunnskap om hvor og når, som gjør boosterne mer verdt. Ingen forbruksvarer og ingen rabatt. Selger trolig bedre enn A, fordi det som selger i dag er framdrift, ikke utseende; til gjengjeld er det en spillfordel, og virkningen på hoppet er ikke målt.

**V2 Formen.**
- **A (anbefalt): løpende, måned for måned,** med oppsigelse i ett trykk som virker ut perioden. Det er dette som gir fast inntekt.
- B: 30 dager uten fornyelse, kjøpes igjen. Ingen oppsigelse å bygge og minst juss, men ingen løpende inntekt.
- C: begge. Mer å bygge og forklare; kan legges til etter AB5.

**V3 Prisen per måned.**
- **A (anbefalt): 59 kr.** Under luksushaillen og åtte timer trim (79 kr), over én haill (39 kr), og under det en median kjøper har brukt i alt (96 kr).
- B: 79 kr.
- C: 49 kr.

**V4 Betalte timer som brenner mens båten ligger værfast** (#550, #305).
- **A (anbefalt): rettes for alle kjøpere,** som egen sak utenfor abonnementet (klokka på haill, trim og Skippertak står når været nekter båten å gå). Det er en mangel ved varen, og en fornøyd kjøper kjøper igjen.
- B: medlemsfordel («værgaranti»). Gjør enkeltkjøpene mer verdt for medlemmer, men den som betalte 499 kr, må da betale mer for å få det han trodde han kjøpte.
- C: stå som i dag.

**V5 Aldersgrensen for abonnementet.**
- **A (anbefalt): 18 år** (`players.birth_year`); enkeltkjøpene som i dag.
- B: 13 år som resten av butikken. Se «Usikkert».

## Regelverket, med kildene

- **Opplysninger og knappen:** prisen per avregningsperiode, at avtalen fornyes, og vilkårene for å si opp skal stå rett før bestillingen, og knappen skal si at bestillingen gir betalingsplikt (angrerettloven § 8 bokstav e og n, § 16; Lovdata, lest 06.12.2026).
- **Angrerett:** 14 dager fra avtalen om en tjeneste ble inngått (§§ 20, 21). Starter leveringen før fristen er ute, skal spilleren uttrykkelig be om det (§ 19), og avtalen bekreftes på et varig medium (§ 18). Unntaket dagens butikk bruker (§ 22 bokstav n, digitalt innhold levert med én gang), gjelder ikke en løpende tjeneste. Planen bygger derfor en angreknapp som virker i 14 dager og gir pengene tilbake.
- **Oppsigelse:** skal kunne gjøres med samme kommunikasjonsmiddel som avtalen ble inngått med, og Forbrukertilsynet mener den skal være enkel (digitalytelsesloven § 33, markedsføringsloven §§ 6, 9 og 22; Forbrukertilsynets veiledning om enkel oppsigelse og oppsigelsestid, juni 2026). Planen: «Si opp» ett trykk fra samme side som innmeldingen, ingen spørsmål og ingen tilbud i veien.
- **Elektronisk angrefunksjon:** lov 19. juni 2026 nr. 34 tilføyer § 20 a i angrerettloven («Elektronisk angrefunksjon for avtaler inngått ved hjelp av et nettbasert grensesnitt»), i kraft fra den tid Kongen bestemmer. Angreknappen i AB2 dekker den når den kommer.
- **Spillets egne regler:** pris i kroner med 💎, ingen nedtelling, gjester kan ikke kjøpe, ingen straff for fravær (ingen push om at medlemskapet går ut, bare kvitteringen og et varsel om feilet trekk i Meldinger), ingenting tapt ved oppsigelse.

## Usikkert, ærlig

- **Hvor mange som melder seg inn, er gjetning.** Ingen har bedt om abonnement. Regnestykket: blir 11,5 % av ukas 7 646 nye værende etter 14 dager, er det rundt 870 spillere; melder 5–15 % av dem seg inn til 59 kr, er det 45–130 medlemmer og 2 700–7 700 kr i måneden med MVA, mot rundt 20 000 kr i uka fra enkeltkjøpene. Abonnementet blir et tillegg og en fast bunn, ikke hovedinntekten, med mindre spillertallet fortsetter å vokse.
- **Lommeboka er én.** Selv uten overlapp i innholdet kan 59 kr i måneden ta noe fra småkjøpene hos dem som bruker lite. Det kan bare måles (AB5), ikke regnes ut.
- **Forbrukertilsynets veiledning, Stortingets lovvedtak og veiledningen om avtalevilkår er ikke lest i fulltekst** (nettstedene er sperret fra økta); det som står over, er fra søketreffene og Lovdata. § 26 (hva spilleren betaler for tida før en angring) er ikke lest ordrett. Prisendringer i løpende abonnement og varsling før fornyelse er ikke slått opp. Leses før AB2 skriver vilkårene.
- **Aldersgrensen (V5)** bygger på at mindreårige ikke kan inngå løpende avtaler alene (vergemålsloven). Ikke slått opp i kilden i denne økta.
- **Stripe:** skattekoden for abonnement, gebyret per trekk og om betalingsmåtene i dag (for eksempel Klarna) kan brukes til fornyelser, er ikke sjekket; Stripe-koblingen var ikke logget inn i økta.
- **Kohorttallene** er fra tre uker og fra spillere som deler statistikk. Bølgen fra 02.12 kan oppføre seg annerledes enn de første.

## Hva planen ikke gjør

- Endrer ingen priser og ingen varer i dagens butikk.
- Retter ikke de 53 % som ikke fullfører betalingen (se «Salget»: den første betalingen er muren, særlig på Android og PC). Det er trolig verdt mer enn abonnementet, og begynner i Stripe: hvilke betalingsmåter som er slått på.
- Bygger ikke årsabonnement, gaveabonnement, familiedeling eller prøveperiode.
- Rører ikke kvotene, Driftsplanens automatikk, chat eller rederi med venner.

## Status

- 06.12.2026: planen skrevet. Ingenting bygd.
- 07.12.2026: ny retning fra Jonas (Kystrapporten, V1 D). Ingenting bygd.
