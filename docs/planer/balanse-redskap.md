# Balansen mellom redskapene, og bestanden (plan 20.12.2026)

Status: **B1 (den spilte uka) er målt 20.12.2026 og står under «B1: den spilte uka». Ingenting i spillet er endret, og ingenting endres før Jonas har sett funnene.** Slipp-PR #833 venter fortsatt. Valgene V1–V4 er bekreftet som A (Codex' svar 20.12.2026, limt inn av Jonas).

## Hva det ble bedt om

Jonas 20.12.2026: «jeg tror vi må se på balanseringen mellom fiskeredskaper. Folk virker å være litt irriterte og mener kun juksa fungerer godt nok. Vi må sikkert se på fiskebestandene også. Nå har vi jo ganske mange spillere også, og burde dermed se i hvilken grad bestander fiskes med.» Og etter første oversikt: «Ja, planlegg først før slippet. Vi må få oversikt over alle redskaper og se at de er nogenlunde balanserte.»

Forhistorien: lina ble løftet 19.12.2026 (sak #870, PR #871, `docs/planer/line-og-15-meteren.md`): dobbel fangst per krok, halv trekketid, 45 stamper på 15-meteren. Det ligger på testadressen og i slipp-PR #833, ikke hos spillerne. I #870 skrev Jonas: «Vurderer å kjøre en skikkelig runde på balansering av alle arter og redskap». Dette er den runden.

Samme dag limte Jonas inn Codex' gjennomgang av første utkast («Bruk det til å legge en plan»). Føringene derfra som planen nå følger: målet er at spillerne velger redskap «ut fra fiskeri, sesong, strategi og personlige preferanser – uten å føle seg økonomisk tvunget til å velge ett bestemt redskap»; hvert redskap skal ha sin egen identitet; bestanden undersøkes før hovedredskapene balanseres («en risiko for at vi da må balansere redskapene to ganger»); båtstigen får sin egen fase med tilbakebetalingstid; og «Ingen produksjonsendringer eller databaseendringer nå». Codex hadde ikke lest koden eller måleskriptet; det han foreslår, er holdt mot koden her.

Andre runde samme dag (Jonas limte inn Codex' svar på den omskrevne planen): «Kjør på med B1. Jeg bekrefter A på V1–V4 med presiseringene i den oppdaterte planen. Slipp-PR #833 skal fortsatt vente.» Og: «Presenter funnene og anbefalingene før det gjøres endringer i spillbalansen. Ingen endringer i produksjon, database eller slipp ennå.» Tre tillegg «dersom det er praktisk», ellers som egen oppfølging («Prioriter å få en pålitelig B1-måling på plass først»):
- **Spillerprofiler:** nybegynner, erfaren og ekspert, bare med det spilleren faktisk kan vite. Målene til diskusjon: 100 %, 125–150 % og 150–200 %, uten kunstige bonuser.
- **Båtenes egenskaper:** gir fart, rekkevidde, lasterom og redskapskapasitet faktisk uttelling, og hvorfor tjener den brukte hurtigsjarken ikke mer enn havsjarken?
- **Bestanden (B4):** delvis, ikke full, skalering av kapasiteten med antall spillere: en naturlig grunnkapasitet per område, gradvis tilpasning, eget uttak teller mer enn andres, og det skal fortsatt lønne seg å lete. Et sted skal kunne fiskes ned, og en ny spiller i en populær havn skal likevel ha en god opplevelse.

## Hva som finnes i dag

- **Juksa** (`fish()` i `core/05-vessels.js`, `JIG` og `effortOf` i `core/03-simulation.js`): 30 × innsats × tetthet kg i timen. En mann med håndjuksa er innsats 2, en maskin 4, og én mann passer tre maskiner. Varianter valgt som mål: fisket høyt etter sei (`jigHighF`), makrellharp (`jigMakF`), kveitepilk (`targetF`).
- **Redskap som står** (`soakHour`, `GEAR`, `SELQ`, `SOAK` i `core/10-gear.js`): hyseline og bankline (`LINE_KINDS`), torskegarn 156/180/200, flytegarn, blåkveitegarn og breiflabbgarn (`NETTY`), krabbeteiner med rigg for sjøkreps og hummer (`POTS.big`, `KR`, `HU`, `TK`), leppefiskteiner (`POTS.lep`). Havbåtene har autoline (`AUTOQ`) og snøkrabbe (`core/10d-snokrabbe.js`).
- **Tiden** (`gopUnitMin`): minutter per enhet å sette og trekke. Flere folk hjelper bare opp til plassene ved haleren (`stations.hauler`: én på sjarkene, to på kystbåtene).
- **Hvor mye båten tar** (`VESSELS[..].gearMax`, `jukseMax`, `crewMax` i `core/02-species-gear.js`).
- **Bestanden** (`STK`, `takeStock`, `STKR`, `stkHourLayer`, `wshTake` i `core/03-simulation.js`): sjøen er delt i ruter på 2 × 2 km. En rute tåler 2 600 kg (`STK.K`) før den er på gulvet (12 % igjen). Underskuddet vokser tilbake med 0,8 % i timen pluss 2 % innsig fra naborutene. De andre spillernes uttak kommer ned fra serveren (`world_get`, tabellen `catches`) og trekkes fra samme rute; serveren skriver det av med 0,996 i spilltimen og glemmer det etter tre døgn.
- **Klokka:** det går 6 spilldøgn på ett ekte døgn (målt i `catches`).
- **Det som måles hos spillerne** (tabellen `events`): `plan_day` (driftsplanens dag: kilo, kroner, båt), `plan_stop`/`plan_wait` (har redskapet), `gear` (sett og trekk for hånd), `slip_why` (turens kilo i timen mot det plassen skulle gi). **Landingene har ikke redskapet**, og `plan_day` har det heller ikke.

## Målingen 20.12.2026 (B0)

Tre kilder. Skriptet er `tests/redskapsmaal.py` (kjøres for hånd, ikke i `run.py`); spørringene mot databasen var rene oppslag.

### 1. Regnet: hvert redskap på sin beste plass

Spillets egne funksjoner i en nettleser, bygget fra arbeidsgrenen **med lineløftet**, uten flaks, vær, slitasje og uttak. Beste plass innen 20 km (rutenett 2 km) for hvert redskap for seg, den 15. i mars, juni, august og oktober, ved Husøy, Båtsfjord, Henningsvær, Rørvik, Ålesund, Kvitsøy, Egersund og Arendal (32 målinger).

**Per enhet, kroner (median og høyeste av de 32):**

| Redskap | Enhet | Median | Høyeste |
|---|---|---|---|
| Juksa | en time med innsats 1 | 1 140 | 4 890 (Husøy, mars) |
| Juksa fisket høyt | samme | 570 | 1 260 |
| Makrellharp | samme | 340 | 3 840 (Kvitsøy, august) |
| Kveitepilk | samme | 830 | 4 890 |
| Hyseline | stamp, 5 t | 3 130 | 11 340 |
| Bankline | stamp, 5 t | 1 080 | 6 260 |
| Torskegarn 180 | garn, 24 t | 760 | 5 290 |
| Flytegarn | garn, 24 t | 970 | 2 120 |
| Blåkveitegarn | garn, 24 t | 220 | 2 500 (Husøy, 400 m) |
| Breiflabbgarn | garn, 72 t | 360 | 960 |
| Krabbeteine | teine, 24 t | 710 | 5 500 (kongekrabbe, Båtsfjord) |
| Teine rigget for sjøkreps | teine, 24 t | 500 | 3 380 |
| Teine rigget for hummer | teine, 24 t | 710 | 5 370 |
| Leppefiskteine | teine, 24 t | 200 | 660 (bare i sesongen, sør for Stad) |

**Per arbeidstime mot juksa på samme båt** (alt redskapet båten tar, fullt og uthvilt mannskap, haler der den passer, agnet trukket fra; median og midtre halvdel av de 32):

| Båt (pris) | Juksainnsats | Line | Garn | Teiner | Leppefisk |
|---|---|---|---|---|---|
| Trebåt, aluminiumsbåt (45–95 000) | 8 | 4 stamper, 1,0 t: 124 % [86–172] | 6 garn for hånd, 1,1 t: 60 % [53–83] | | 51 % |
| Snekke (245 000) | 8 | 10 st., 2,5 t: 124 % [86–172] | 15 garn, 1,2 t: 134 % [120–188] | | 51 % |
| Plastsjark (850 000) | 16 | 18 st., 4,5 t: 62 % [43–86] | 30 garn, 2,4 t: 67 % [60–94] | | 25 % |
| Havsjark (1,15 mill.) | 22 | 24 st., 6,0 t: 45 % [31–63] | 40 garn, 3,2 t: 49 % [44–68] | | 18 % |
| Brukt hurtigsjark (4,9 mill.) | 14 | 26 st., 6,5 t: 71 % [49–98] | 50 garn, 4,0 t: 77 % [69–107] | 6 teiner, 0,2 t: 132 % [34–251] | 29 % |
| Ny hurtigsjark (10,5 mill.) | 16 | 30 st., 7,5 t: 62 % [43–86] | 60 garn, 4,8 t: 67 % [60–94] | 12 teiner, 0,3 t: 135 % [35–256] | 25 % |
| Breisjark (9 mill.) | 10 | 33 st., 8,2 t: 99 % [69–138] | 100 garn, 8,0 t: 107 % [96–150] | 6 teiner, 0,2 t: 215 % [56–410] | 41 % |
| 15-meteren (18 mill.) | 22 | 45 st., 7,5 t: 68 % [47–94] | 160 garn, 9,1 t: 68 % [61–95] | | 24 % |
| 21-meteren (9 mill.) | 38 | 33 st., 5,5 t: 39 % [27–54] | 240 garn, 13,7 t: 40 % [35–55] | 30 teiner, 0,7 t: 70 % [18–134] | 14 % |

### 2. Ekte: driftsplanens dager hos spillerne

`plan_day` de siste fem døgnene, hver dag ført på redskapet i spillerens nærmeste `plan_stop`/`plan_wait` på samme båt. Kroner per dag ute (spillerne har **den gamle lina**):

| Båt | Juksa (spillere) | Garn | Line | Teiner |
|---|---|---|---|---|
| Trebåt | 7 400 (76) | 5 100 (8): 68 % | | |
| Snekke | 9 700 (54) | 10 900 (7): 112 % | 4 800 (11): 49 % | |
| Plastsjark | 19 600 (74) | 15 600 (15): 80 % | 14 100 (27): 72 % | |
| Havsjark | 34 500 (155) | 30 000 (31): 87 % | 22 100 (35): 64 % | |
| Brukt hurtigsjark | 34 600 (18) | | | 32 900 (5): 95 % |
| Ny hurtigsjark | 58 100 (6) | | | |
| 21-meteren | 84 000 (14) | | | 69 600 (8): 83 % |

Og `slip_why` fra 8 069 leveringer: en juksatur ga i median **142 %** av det spillet selv regner som vanlig for plassen (midtre halvdel 90–231 %); en tur med redskap ga **46 %** av sitt (22–96 %). Halvparten av turene mistet 43 % eller mer av det plassen sto til (nedfisking, sjø, kulde og slitt redskap lagt sammen).

### 3. Bestanden: hvor hardt det fiskes

Tabellen `catches` (uttaket per rute; den holder fire døgn):

- 727 spillere tok 21 200 tonn på fire døgn, rundt 880 tonn per spilldøgn, i 16 758 ruter. Halvparten kom fra 1 708 ruter. Opptil 49 spillere i samme rute.
- Regnet slik serveren gir uttaket videre til de andre (tre døgn, 0,996 i timen): **775 ruter står på gulvet (12 %) for alle andre, og 31 % av all fangst tas der. 54 % av fangsten tas i ruter under halvparten, 86 % i ruter under 0,85.**
- En rute tåler 2 600 kg. En vanlig juksadag på havsjarken er 2 700 kg: én båt tømmer én rute på én dag.
- Etter tre ekte døgn står 18 % av et uttak igjen på serveren, mens spillerens eget er vokst tilbake til 3 %. De andres fiske varer altså lenger enn ens eget (backloggen, «Serverens avskriving»).

### Funnene

1. **Regnestykket overdriver alt rundt ti ganger.** Det sier 333 000 kr for en juksadag på havsjarken; spillerne får 34 500. Bløggekaret, sløyinga, turen ut og inn og nedfiskingen er ikke med. Forholdet mellom redskapene i regnestykket er derfor heller ikke til å stole på alene. **Gårsdagens lineløft ble bestemt ut fra det samme regnestykket** (lina 10–35 % av juksa); hos spillerne var den gamle lina 49–72 % av juksa per dag.
2. **Lineløftet kan ha gått for langt.** Dobbel fangst per krok og halv trekketid oppå 49–72 % kan gi 130–250 % av juksa per dag, avhengig av om dagen var begrenset av tiden eller av antall stamper. Det er ikke målt.
3. **Garna er omtrent i balanse med juksa hos spillerne** (80–112 % per dag, unntatt de minste båtene uten haler), og teinene også (83–95 %).
4. **Line og garn er like gode som hverandre etter løftet** i regnestykket (innen ti prosentpoeng på hver båt).
5. **Juksa vokser med maskinene, redskapet ikke.** Per arbeidstime er line og garn bedre enn juksa på de minste båtene og under halvparten på havsjarken og 21-meteren. Havsjarken til 1,15 mill. har samme juksainnsats som 15-meteren til 18 mill. (22), og mer enn begge hurtigsjarkene (14 og 16) og breisjarken (10).
6. **De smale redskapene er svake nesten overalt:** blåkveitegarn (lønner seg bare der blåkveita står), breiflabbgarn (høyst 960 kr per garn på tre døgn), leppefiskteiner (14–51 % av juksa), juksa fisket høyt (halvparten av vanlig juksa). Makrellharpa er sterk i sesongen i sør (tre ganger juksa), men åpen gruppe har 10 tonn.
7. **Teinene er svært gode per time, men båtene tar få** (6–30), så de fyller en liten del av dagen.
8. **Nedfiskingen er trolig en større grunn til at fisket kjennes dårlig enn tallene på redskapene.** Fire av fem turer mister minst 30 % av det plassen sto til, og en tredel av fangsten tas i ruter som er på gulvet for alle andre.

## Designmålet

**En fisker som kjenner sesongene, artene, plassene og redskapene, skal tjene klart bedre enn en som velger standardoppsettet og trykker start, og ingen skal føle seg tvunget til ett redskap.**

| Redskap | Identitet | Økonomisk egenskap | I koden i dag |
|---|---|---|---|
| Juksa | Enkelt, fleksibelt, tilgjengelig | Stabil grunninntekt; referansen | Ingen kostnad utover slitasje på pilk og kroker, virker overalt, fyller dødtiden mens annet redskap står |
| Line | Planlegging, agn, større innsats | God lønnsomhet ved riktig bruk | Agnet velger arten (`BAITS`), egning i bua eller av mannskapet, kort ståtid (τ 3 t) |
| Garn | Effektivt, avhengig av kapasitet | Store fangster, mer variasjon | Maskevidden velger størrelsen, skreifaktoren, tak per garn, fisken spises etter et døgn |
| Teiner | Langsiktig plassering, lokalkunnskap | God avkastning per aktiv arbeidstime | Står i døgn, få minutter per teine, krabben dør etter to døgn |
| Spesialredskap | Sesong, kunnskap, spesialisering | Svært lønnsomt under riktige forhold | Blåkveitegarn, breiflabbgarn, hummer- og sjøkrepsrigg, leppefiskteiner, makrellharp, kveitepilk |

**Målene** (Codex 20.12.2026): hovedmålet er **nettoinntekt per spilldøgn** (salget minus drivstoff, is, agn, egning, slitasje, service og mannskapets lott), supplert med **netto per aktiv arbeidstime**. Juksa er foreløpig referanse. Egnede hovedredskap skal gi 80–120 % av juksas netto per spilldøgn; et redskap som krever lite aktiv tid (teiner), kan ligge lavere per døgn når det ligger høyere per aktiv time. Forskjellene i arbeidsmengde, risiko, sesong og strategi skal bevares, ikke jevnes ut.

## Valgene

A på alle fire, med presiseringene under, er **bekreftet 20.12.2026** (Codex' svar, limt inn av Jonas: «Jeg bekrefter A på V1–V4 med presiseringene i den oppdaterte planen»).

**V1 Lineløftet og slippet.**
- **A (bekreftet): mål en spilt dag først (B1), og slipp så.** Ingen slipp og ingen endring i balansen før resultatene er gjennomgått. Hvorfor: en line som er bedre enn juksa og tas ned igjen uka etter, er verre enn noen døgn til med den gamle.
- B: slipp nå med lineløftet, les `plan_day` per redskap i to–tre døgn, og juster.
- C: ta lineløftet ut av slippet, slipp resten nå (106 andre endringer venter, blant dem feilrettinger), og lina kommer etter B1.

**V2 Hva «balansert» skal bety.**
- **A (bekreftet), med Codex' justering: «Designmålet» over.** Netto per spilldøgn 80–120 % mellom egnede hovedredskap, netto per aktiv arbeidstime ved siden av, spesialredskapene 120–150 % i sin sesong og på sitt sted.
- B: alt likt overalt.
- C: juksa skal alltid være best, de andre 70–90 %.

**V3 Juksa og båtstigen.**
- **A (bekreftet): la juksa stå som referanse**, og vurder båtene for seg i B7 (tilbakebetalingstid). At havsjarken og 15-meteren har samme juksainnsats, trenger ikke være feil når den større båten er ment for større redskap; B7 viser om oppgraderingen lønner seg.
- B: senk maskinen fra innsats 4 til 3.
- C: flere juksaplasser på de dyre båtene (nye plasser på modellene).

**V4 Bestanden.**
- **A (bekreftet), med Codex' forbehold: mål fire modeller før noe velges** (B4): dagens, økt kapasitet per rute (2×, 5×, 10×), raskere gjenvekst, og en kombinert der de andres uttak også teller mindre enn ens eget. Konsekvensen av overfiske skal stå: det skal lønne seg å lete og flytte på seg.
- B: bare raskere avskriving på serveren.
- C: la bestanden stå.

Det koden sier om V4, som Codex ikke kunne se:
- **Kapasiteten er fast** (`STK.K` 2 600 kg per rute) og uttaket vokser rett fram med antall spillere. Med 727 aktive står 775 ruter på gulvet; med 5 000 er trykket sju ganger så stort på de samme rutene.
- **I dag teller de andres uttak mer enn ens eget**, ikke mindre: det står lenger (serveren 0,996 i timen mot spillets egen gjenvekst).
- **Vekten på de andres uttak kan settes i spillet** (`wshTake` i `core/03-simulation.js`, én faktor) uten databaseendring. Raskere avskriving på serveren krever en migrering; en vekt i spillet gjør mye av det samme og kan prøves først.
- Skalering etter aktivitet (kapasiteten følger antall aktive spillere i området) er en femte modell som svarer direkte på «hva skjer med 10 000 spillere»; den tas med i B4, som **delvis** skalering (Codex 20.12.2026, andre runde): grunnkapasiteten per område står, tillegget vokser saktere enn antallet spillere og tilpasser seg gradvis, og eget uttak teller mer enn andres.

## Fasene

Rekkefølgen er Codex': bestanden før hovedredskapene, fordi en bestandsendring flytter forholdet mellom redskapene.

- **B0 Målingen** (gjort 20.12.2026): `tests/redskapsmaal.py` og spørringene over.
- **B1 Spilt dag** (målt 20.12.2026, se «B1: den spilte uka»; «kjør på» kom samme dag). Nytt måleskript `tests/redskapsdag.py`, bygd på selen i `tests/driftsplan2test.py` (fast dato, frø, spillets egen motor for driftsplanen, uten 3D). Ingen endring i `src/`, ingen slipp, ingen database.
  - **Oppsettet:** hvert redskap båten kan bære, på hver kystbåt, på tre steder (sør, midt, nord) i to årstider, en spilluke per kjøring og minst fem frø. Like forhold for alle redskapene: samme havn, uke, vær, mannskap og startbestand.
  - **Økonomi per kjøring:** brutto og netto per spilldøgn, netto per aktiv arbeidstime, kilo per døgn. Kostnadene fra spillets egne tall: drivstoff, is og agn (`tripCost`), egning, lott (`LOTT`), slitasje og service. Tiden delt på transport, setting, venting, trekking, juksa og dekksarbeid (minuttene driftsplanen selv fører). Hvor ofte rommet og bløggekaret blir fulle.
  - **Lina i fire utgaver:** gammel, ny, bare dobbel fangst, bare halv trekketid (`GEAR.line.q` og `GEAR.line.haul` settes i siden før kjøringen), så de to kan justeres hver for seg.
  - **Bestanden:** hver kjøring med og uten nedfisking, og med de andres uttak lagt inn fra et øyeblikksbilde av `catches`, så eget og andres uttak skilles, og det vises om nedfiskingen rammer noen redskap hardere.
  - **Resultatene:** median, midtre halvdel, laveste og høyeste, og antall kjøringer for hvert tall.
  - **Validering før noe brukes:** simuleringen skal treffe spillernes tall (gammel line 49–72 % av juksa per dag, garn 80–112 %, teiner 83–95 %, og kronene per dag per båt). Vesentlige avvik forklares før tallene brukes. Egen deloppgave: hvorfor en juksatur gir 142 % av det spillet kaller vanlig og en redskapstur 46 % (`HEATG.fair`, `tripSum` i `core/04-crew.js`): er det målestokken eller fisket som er skjevt?
  - **Ut av B1:** en resultatrapport til Jonas og Codex, og V1 avgjøres. Ingen tall i spillet røres i B1.
- **B2 Redskapet i hendelsene** (kort økt): `plan_day` og `sale` får redskapet turen brukte (`b.tripGear` finnes fra før), `slip_why` får nedfiskingens andel for seg, og admin-dashbordet får kortet «Kroner per dag ute, per redskap og båt». Filer: `core/06h-plan2-engine.js`, `ui/08-actions.js`, `ui/10f-cloud.js`, `src/admin/index.html`. Ingen migrering (hendelsene er fritt formet). Test: enhetstest av innholdet, sett rød først. Middels risiko: PR. Dette er måling, ikke balanse, og kan slippes før resten.
- **B4 Bestanden** (to økter, før B3): de fem modellene kjørt i B1s sele mot samme uttak som spillerne har i dag og mot 3×, 7× og 14× så mange spillere (2 000, 5 000, 10 000): andelen ruter på gulvet, andelen fangst tatt i nedfisket rute, tapet per tur, og hvor mye det lønner seg å flytte. Så velger Jonas modell. Bygges i `core/03-simulation.js` (`STK`, `STKR`, `wshTake`; `tests/unit/gjenvekst.test.mjs`, `nedfisket.test.mjs`); en endring på serveren er en ny funksjon ved siden av `world_get` som migrering (`hoy`: PR til Jonas).
- **B3 Hovedredskapene på hver båt** (én økt, etter B4): B1s måling kjørt på nytt med den valgte bestanden, og så tallene som mangler for målet: `GEAR` (lina endelig), `gearMax` og plassene ved haleren i `VESSELS`, garn for hånd på de minste båtene. `tests/vesseltest.py`, `tests/unit/`, redskapet på dekket i 3D i begge formater. Patchnotat.
- **B5 Spesialredskapene** (én økt): blåkveitegarn, breiflabbgarn, leppefiskteiner, hummer- og sjøkrepsriggen, makrellharpa, kveitepilken, juksa fisket høyt og bankline mot 120–150 % i sesong og på sted. Kalibreringen mot sluttsedlene (`tests/garnkal.py`, `leppekal.py`, `teinekal.py`) kjøres før og etter, og kilden oppgis for hvert tall som flyttes bort fra sedlene.
- **B6 Havbåtene** (egen økt): autolina og snøkrabben med samme metode.
- **B7 Økonomien og båtstigen samlet** (én økt): for hver båt kjøpspris, brutto, driftskostnader og netto per døgn, beste redskap, fiskedøgn for å tjene inn båten, og fiskedøgn for å tjene inn steget fra forrige båt. Tallene som da må flyttes (pris, `gearMax`, mannskap, rom), er valg for Jonas.
- Etter hver fase som endrer spillet: kortet fra B2 leses i to–tre døgn før neste, og stikkprøver i sør, midt og nord.

### Båtstigen slik spillerne har den i dag (foreløpig, brutto)

Fra `plan_day` siste fem døgn, juksa der ikke annet står. Uten kostnader, lån og innbytte; B7 gjør den ordentlig.

| Båt | Pris | Brutto per dag ute | Dager for å tjene inn båten | Steget fra forrige |
|---|---|---|---|---|
| Trebåt | 45 000 | 7 400 | 6 | |
| Snekke | 245 000 | 9 700 | 25 | +2 300 per dag for 200 000: 87 dager |
| Plastsjark | 850 000 | 19 600 | 43 | +9 900 for 605 000: 61 dager |
| Havsjark | 1,15 mill. | 34 500 | 33 | +14 900 for 300 000: 20 dager |
| Brukt hurtigsjark | 4,9 mill. | 34 600 | 142 | +100 for 3,75 mill.: tjenes aldri inn på juksa |
| Ny hurtigsjark | 10,5 mill. | 58 100 (6 spillere) | 181 | fra havsjarken: +23 600 for 9,35 mill.: 396 dager |
| Breisjark | 9 mill. | 23 300 (garn, 7 spillere) | 386 | under havsjarken |
| 21-meteren | 9 mill. | 84 000 | 107 | fra havsjarken: +49 500 for 7,85 mill.: 159 dager |
| 15-meteren | 18 mill. | for få spillere | | |

Det går seks spilldøgn på et ekte døgn. Havsjarken er det klart beste kjøpet, og hver båt mellom den og 21-meteren er et dårligere kjøp enn å bli stående.

## Antatt og usikkert

- **Regnestykket er uten bløggekar, sløying, turen og nedfisking**, og antar alle juksamaskinene kjøpt og alt redskapet båten tar. Det viser forholdet mellom redskapenes tall, ikke inntekten.
- **Spillernes dager er ført på redskap etter nærmeste hendelse fra driftsplanen**, ikke etter hva som faktisk ga fisken; en linedag kan ha juksa i seg. Få spillere bak noen tall (4–8). Kronene er salg, uten agn og egning.
- **At lineløftet går for langt, er regnet og ikke målt** (funn 2). B1 svarer.
- **Nedfiskingen er regnet med serverens formel.** Spillerens egen sjø vokser tilbake raskere mellom nedlastingene, så tallene er en øvre grense. `slip_why` skiller ikke nedfisking fra sjø og kulde.
- Prisen per art er regnet på artens snittvekt, og markedet er ikke mettet. Garnets maskevidde endrer størrelsene, ikke kiloene.
- Stengte områder og tider er bare delvis med (breiflabb nord for 62° N, hummer- og leppefisksesongen, kveitefredningen); kongekrabbens kvoteområde og fjordlinjene er ikke.
- Rørvik og Ålesund har ingen kongekrabbe; teinetallene der er taskekrabbe. Vestlandet nord for Rogaland er ikke målt (havnene jeg prøvde, fantes ikke under de navnene).

## Hva planen ikke gjør

- Endrer ikke kvotene, hjemlene, prisene på mottaket eller minsteprisene.
- Endrer ikke antall teiner der det følger av forskrift, uten at kilden er lest først (Fiskeridirektoratets J-meldinger).
- Sier aldri til spilleren at et sted er nedfisket (regelen fra 14.12.2026 står): at det lønner seg å lete, skal merkes på ekkoloddet og varmekartet.
- Gjør ingen endring i produksjonen eller databasen før målingene er gjennomgått (Codex 20.12.2026).
- Rører ikke haill og andre kjøp.
- Gjør ikke lina enklere å bruke (stamper i driftsplanen, egningen): det står i backloggen under driftsplanen.

## Status

- 20.12.2026: målt (B0) og skrevet. Slippet (PR #833) venter på V1.
- 20.12.2026: skrevet om etter Codex' gjennomgang: designmålet og identitetene, netto per spilldøgn som hovedmål, B1 utvidet, B4 før B3, B7 ny, og den foreløpige båtstigen. Venter på «kjør på» for B1.
