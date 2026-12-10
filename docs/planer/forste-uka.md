# Fra første til tredje levering (issue #495, plan 10.12.2026)

**Status: valgene tatt 10.12.2026 (V1 A, V2 A, V3 A, V4 A); venter på «kjør på».** Rekkefølgen: F0 og «Ta over»-saken først, så F1, F2 og F3 én om gangen med 3–4 døgn måling mellom.

## Bestillingen

Issue #495 (10.12.2026): «Currently a lot of our players stop playing before hitting their 3rd delivery … Could we implement some hooks, to keep them playing?» Ideene der: et nytt brev om hva spillet er (tempo, hva man kan vente seg, takk fra oss som lager det), gratis ting knyttet til en handling (et oppdrag til butikken, en oppgradering «on the house»), en innføring i fiskarlag, VHF og puben med belønning, og klar tale om økonomien og tempoet. Jonas samme dag: «Jeg tenker det er sinnsykt viktig at vi jobber med å minimere churn i en tidlig fase, og finner ut hva vi kan gjøre.»

## Tallene (produksjonen, lest 10.12.2026, bare summer)

**Åpningen fra lagringene** (`admin_opening`-logikken; alle nye spill med `op`, også de uten samtykke; tellingen begynte 07.12.2026, så det er 3,5 døgn):

| Steg | Spill | Av forrige |
|---|---|---|
| Lagret | 2 122 | |
| «Ta over» (brevet) | 478 | 23 % |
| Naustet | 434 | 91 % |
| Første fisk | 313 | 72 % |
| Første levering | 233 | 74 % |
| Andre levering | 131 | 56 % |
| Tredje levering | 109 | 83 % |

Per startdag: 07.12 og 08.12 (1 871 spill, trolig en kampanje) har 20 % «Ta over»; 09.12 og 10.12 (250 spill) har 41–52 %. Av de 2 122 som lagret uten å trykke «Ta over», gikk 1 268 innen to minutter.

**Fra første til tredje levering, bare spill som er minst 36 timer gamle** (de yngre har ikke rukket det):

| Står på | Spill | Registrert | Levetid, median | Kroner, median |
|---|---|---|---|---|
| 1 levering | 68 | 24 (35 %) | 60 min (p25 17 min, p75 20 t) | 30 501 |
| 2 leveringer | 12 | 8 | 15,6 t | 45 852 |
| 3 eller flere | 86 | 85 (99 %) | 48,5 t | 40 337 |

Frafallet ligger **mellom første og andre levering**: den som leverer to ganger, leverer nesten alltid en tredje. Halvparten av dem som stopper etter første levering, er borte innen en time etter at de begynte, altså i samme økt som første tur.

**Leveringene etter nummer** (hendelsen `sale`, siste 30 dager, bare spillere med samtykke):

| Levering | Antall | kr, median | kg, median | kr, p25 | Ekte minutter siden forrige, median |
|---|---|---|---|---|---|
| 1 | 966 | 12 644 | 500 | 10 073 | |
| 2 | 603 | 4 502 | 152 | 1 772 | 121 |
| 3 | 535 | 7 282 | 254 | 3 090 | 173 |
| 4 | 490 | 9 872 | 314 | 3 782 | 157 |
| 5 | 458 | 11 736 | 427 | 6 137 | 164 |

Andre levering gir **en tredjedel av første** i kilo og kroner. Det tar gjerne fem leveringer å komme tilbake dit første tur var.

## Hvorfor andre tur kjennes som et fall (koden)

1. **Første tur fylles til full last.** `TUT_HOLD` er 1 (`core/03-simulation.js`), og påfyllingen i `fish()` (`core/05-vessels.js`) fyller trebåtens kar til 500 kg innen fisketida er ute. Andre tur er vanlig fiske, 20–80 kg i timen med håndjuksa (O6 i `docs/systemer/opning-og-veiledning.md`). Linja som sa at første tur var ekstra god, ble tatt bort 09.11.2026 (Jonas: tall om fiskeplassene skal ikke serveres).
2. **Sløyingen kommer tilbake på andre tur.** Første tur leverer rundt (`tutRound`, `catchGut` i `core/13-work.js`). Etter `tutFinish` sløyes fangsten igjen (`S.settings.gut` er ikke satt, så den er på), og alene stopper juksa mens skipperen sløyer, rundt 300 kg i timen. Gevinsten er 1 % for torsk og 2–2,5 % for hyse og sei (lever, rogn, sløyetrekket på 0,30 kr/kg). Spillerne melder det samme: «bløgekaret fylles raskere enn sløyinga tømmer det, fisket stopper av seg selv» (07.12.2026, to rapporter).
3. **Ingen grunn til å komme tilbake i morgen.** Når første tur er ferdig, har spilleren ingenting i sjøen og ingenting som venter. Push-spørsmålet kommer først når båten går ut igjen (`S.pushWait` i `tutFinish`, tatt i `tutUpdate`), så den som slutter etter første tur, blir aldri spurt og kan aldri få et varsel.
4. **Ingen forventning.** Ingenting sier at spillet er langsomt med vilje, eller hva de første dagene går ut på. Tilbakemeldingene fra spillere som ble, sier det samme: «alt tar lang tid og er dyrt» (08.12), «tiden går for sakte» (23.11), «raskere progresjon» (07.12).

## Fasene

Hver fase er én økt. Etter hver fase måles 3–4 døgn før neste rulles ut (`docs/engasjement.md`: én ting om gangen). Måltallet er **andelen av dem med én levering som leverer igjen** (i dag 56 %, og 59 % for dem som startet 07.–08.12), lest fra lagringene for spill som er minst 36 timer gamle, og kroner og kilo på andre levering fra `sale`.

### F0: målingen i admin (liten, først)

- `admin_opening` får `ln2` og et utvalg som bare tar spill eldre enn 36 timer for stegene etter første levering, så de ferske ikke trekker andelen ned. Visningen `opView` i `src/admin/visning/trakt.js` får raden «Andre levering».
- Filer: en ny migrering i `supabase/migrations/` (bare `create or replace` av en admin-funksjon; `migsjekk` avgjør), `src/admin/visning/trakt.js`. Test: `admintest`.
- Risiko: `supabase/` er `hoy`, så det blir en PR til Jonas.

### F1: andre tur uten stopp for kniven (V1)

- Med V1 A: et nytt spill leverer rundt også etter første tur, til spilleren selv slår på sløying i innstillingene eller mønstrer på en mann. Kaia sier allerede hva sløying gir (`PSAY.round` i `core/09d-folk.js`), og dryppet `sloy` (`07c-handbook.js`) forklarer det når det blir aktuelt.
- Filer: `core/13-work.js` (`catchGut`), `ui/07b-first-trip.js` (`tutFinish` setter `S.settings.gut = false` for et nytt spill), dryppet `sloy` i `ui/07c-handbook.js`. Lagringer fra før røres ikke.
- Tester: `tests/unit/rund.test.mjs` utvides (rød før), `trip2.py`, `hbtest`.
- Risiko: `middels` (kjernen), så det blir en PR med `venter-pa-jonas`.
- Måles: kilo på andre levering og andelen som leverer igjen.

### F2: noe i sjøen til i morgen (V2)

- Med V2 A: når første tur er ferdig, har far satt en garnlenke (eller en line, etter hva båten og stedet tillater; regelmotoren avgjør) på et felt nær hjemhavna. Den står og fisker i ekte tid, og push-varselet «redskap har stått lenge nok» (`gear-`, `docs/push-plan.md`) er et ekte varsel om spillerens eget redskap. Push-spørsmålet stilles da ved slutten av første tur, med den grunnen.
- Tur 2 har et klart mål: trekk garnet. Garnet er spillerens etterpå (nye ting starter aldri på null).
- Filer: `ui/07b-first-trip.js` (`tutFinish`, `S.pushWait`), `core/10-gear.js` (sette redskapet), `ui/07c-handbook.js` (dryppet), teksten i `ui/01-i18n.js`. Sjekkes mot regelmotoren (`core/03e-rules.js`) på alle startstedene: garn er ikke tillatt overalt og hele året.
- Tester: en ny LITE-test (garnet står etter første tur, varselet er planlagt, regelmotoren godtar feltet) og `/stikkprove` sør, midt og nord.
- Risiko: `middels`.

### F3: brevet etter første tur (V3)

- Med V3 A: et brev i samme form som det første (`ui/08b-letter.js`) når første tur er ferdig, eller første gang spillet åpnes etter den. Hva spillet er (en sesong på kysten, langsomt med vilje, tiden går når du er borte), hva de første dagene går ut på (garnet, isen, egne plasser, laget), at første tur var en god dag på fars plass og at fisket varierer (uten tall, Jonas 09.11.2026), og takk fra oss som lager spillet. Ingen priser, ingen butikk.
- Filer: `ui/08b-letter.js`, `ui/07b-first-trip.js`, `ui/01-i18n.js`. Tekst og UI: `lav`/`css_tekst`, ses i begge formater.

### F4 og F5: senere, etter at F1–F3 er målt

- **F4, en gratis oppgradering for en handling** (issue-ideen om «on the house»): kniv trinn 2 som belønning for milepælen «Besøk utstyrsbutikken» i kapittel 1 av «Første uke på sjøen» (`core/09f-merker.js`). Med F1 trengs kniven senere, så den hører hjemme når sløyingen slås på.
- **F5, laget, VHF og puben:** milepæler i kapittel 2 (bli med i et lag, si noe på kanal 16, gå på puben), med dryppene som belønning. Fadderen fra FL8 (`fiskarlag-2-fadder.md`) finnes alt. Dette virker trolig mest på dag 7 og 30, ikke på andre levering.

## Valgene

- **V1, sløyingen etter første tur.** A: rund som standard til spilleren slår på sløying eller mønstrer på (anbefalt: gevinsten er 1–2,5 %, mens stoppet er det spillerne klager på). B: rund på tur 2 og 3, så sløying. C: som nå.
- **V2, en krok til i morgen.** A: fars garnlenke i sjøen og push-spørsmålet ved slutten av første tur (anbefalt: et ekte redskap og et ekte varsel, innenfor push-reglene). B: bare flytt push-spørsmålet til slutten av første tur. C: ingenting.
- **V3, brevet.** A: et brev etter første tur om tempoet og de første dagene, med takk fra oss (anbefalt: billig, og det issuet ber om). B: bare én linje i dekksdagboka. C: ingenting.
- **V4, rekkefølgen.** A: F1, F2 og F3 én om gangen med 3–4 døgn måling mellom (anbefalt: regelen om én ting om gangen, og trafikken er stor nok til å se forskjellen). B: alle tre i én bølge (raskere, men vi vet ikke hva som virket).

## Jonas' valg (10.12.2026, spørsmålsverktøyet)

- V1 A: rund som standard til spilleren slår på sløying eller mønstrer på.
- V2 A: fars garnlenke i sjøen og push-spørsmålet ved slutten av første tur.
- V3 A: brevet etter første tur.
- V4 A: én om gangen, og frafallet ved «Ta over» undersøkes først, sammen med F0.

## Det som er usikkert

- Åpningen er målt i bare 3,5 døgn, og 07.–08.12 var en kampanje med mange tilfeldige besøk. Leveringene etter nummer er 30 dager, men bare fra dem som deler statistikk.
- Sammenhengen er ikke årsaken. At 99 % av dem med tre leveringer er registrert mot 35 % av dem med én, sier trolig mer om hvem som blir enn om registreringen.
- Hvorfor de som stopper etter første levering, har median 30 501 kr (første levering gir median 12 644), er ikke forklart. Det kan være registreringsgaven eller noe annet; sjekkes i F0.
- At sløyingen er hovedgrunnen til 152 kg på andre tur, er antatt. Påfyllingen på første tur forklarer trolig mer. F1 måles alene for å se det.

## Det planen ikke gjør

- **Brevet og «Ta over»**: der går flest, 77 % av alle (48–59 % utenom kampanjedagene), og 1 268 forsvinner innen to minutter. Det er en egen sak, trolig lastetiden på mobil og nettlesere inne i apper, og den bør bli neste steg i køen etter F0, før F1, fordi den rammer flest (prioritet 3 i «Live-drift»).
- Ingen kunstig fangst på tur 2 og 3 og ingen skjult styring av fangsten per spiller.
- Ingen ventetid, energi eller pris endret. Ingenting om ekte penger, haill eller butikken.
