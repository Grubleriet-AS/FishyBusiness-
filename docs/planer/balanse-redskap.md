# Balansen mellom redskapene, og bestanden (plan 20.12.2026)

Status: **B1 (den spilte uka) er målt 20.12.2026. Feilene i døgndriften som målingen fant, er rettet og flettet inn i arbeidsgrenen 20.12.2026 (PR #893, flettingen `9ce9254`, etter Codex' ja for `b9466dc`; Codex' egen retting #899 er med): på testadressen, ikke sluppet.** Kontrollmålingen av gammel og ny line er gjort (354 uker, under «Feilene i døgndriften rettet, og kontrollmålingen»). Ingenting annet i spillbalansen er endret. **Neste, i Jonas' rekkefølge (20.12.2026):** hans avgjørelse om slipp-PR #833 (lineløftet; anbefalt sluppet), så B2, resten av B1, B4, B3 og B5–B7. Jonas 20.12.2026: «Ingen produksjonsutrulling ennå. La #833 og de øvrige åpne punktene stå urørt inntil videre.» Valgene V1–V4 er bekreftet som A (Codex' svar 20.12.2026, limt inn av Jonas).

## Hva det ble bedt om

Jonas 20.12.2026: «jeg tror vi må se på balanseringen mellom fiskeredskaper. Folk virker å være litt irriterte og mener kun juksa fungerer godt nok. Vi må sikkert se på fiskebestandene også. Nå har vi jo ganske mange spillere også, og burde dermed se i hvilken grad bestander fiskes med.» Og etter første oversikt: «Ja, planlegg først før slippet. Vi må få oversikt over alle redskaper og se at de er nogenlunde balanserte.»

Forhistorien: lina ble løftet 19.12.2026 (sak #870, PR #871, `docs/planer/line-og-15-meteren.md`): dobbel fangst per krok, halv trekketid, 45 stamper på 15-meteren. Det ligger på testadressen og i slipp-PR #833, ikke hos spillerne. I #870 skrev Jonas: «Vurderer å kjøre en skikkelig runde på balansering av alle arter og redskap». Dette er den runden.

Samme dag limte Jonas inn Codex' gjennomgang av første utkast («Bruk det til å legge en plan»). Føringene derfra som planen nå følger: målet er at spillerne velger redskap «ut fra fiskeri, sesong, strategi og personlige preferanser – uten å føle seg økonomisk tvunget til å velge ett bestemt redskap»; hvert redskap skal ha sin egen identitet; bestanden undersøkes før hovedredskapene balanseres («en risiko for at vi da må balansere redskapene to ganger»); båtstigen får sin egen fase med tilbakebetalingstid; og «Ingen produksjonsendringer eller databaseendringer nå». Codex hadde ikke lest koden eller måleskriptet; det han foreslår, er holdt mot koden her.

Andre runde samme dag (Jonas limte inn Codex' svar på den omskrevne planen): «Kjør på med B1. Jeg bekrefter A på V1–V4 med presiseringene i den oppdaterte planen. Slipp-PR #833 skal fortsatt vente.» Og: «Presenter funnene og anbefalingene før det gjøres endringer i spillbalansen. Ingen endringer i produksjon, database eller slipp ennå.» Tre tillegg «dersom det er praktisk», ellers som egen oppfølging («Prioriter å få en pålitelig B1-måling på plass først»):
- **Spillerprofiler:** nybegynner, erfaren og ekspert, bare med det spilleren faktisk kan vite. Målene til diskusjon: 100 %, 125–150 % og 150–200 %, uten kunstige bonuser.
- **Båtenes egenskaper:** gir fart, rekkevidde, lasterom og redskapskapasitet faktisk uttelling, og hvorfor tjener den brukte hurtigsjarken ikke mer enn havsjarken?
- **Bestanden (B4):** delvis, ikke full, skalering av kapasiteten med antall spillere: en naturlig grunnkapasitet per område, gradvis tilpasning, eget uttak teller mer enn andres, og det skal fortsatt lønne seg å lete. Et sted skal kunne fiskes ned, og en ny spiller i en populær havn skal likevel ha en god opplevelse.

Tredje runde samme dag (Codex' svar på B1, limt inn av Jonas): «Ja, rett begge feilene i døgndriften nå, som en egen PR mot arbeidsgrenen. Legg ved regresjonstester som viser at feilene er rettet, og kontroller at vanlig dagdrift fortsatt fungerer. Ingen andre endringer i spillbalansen i denne PR-en.» Og:
- **Slippet:** «Vent med slippet til vi har gjennomført en kontrollmåling etter feilrettingene. Mål gammel og ny line med minst fem forskjellige tilfeldige frø på relevante båter, særlig båtene med døgndrift.»
- **Målet for B3:** «Juksa skal ikke være obligatorisk for å oppnå konkurransedyktig økonomi.» Anbefalingen fra B1 (redskapet alene 60–80 %, med juksa 115–140 %) er **forkastet**: den ville gjort «alltid redskap + juksa» til den ene riktige strategien. De nye, foreløpige målene står under «Designmålet» og brukes foreløpig til analyse.
- **Videre B1:** et detaljert tidsregnskap per redskap (seiling, setting, trekking, venting, egning, hvile, levering, havneopphold, tid uten produktiv aktivitet); hvorfor garnet gir så lav netto og båtene bare rekker deler av garna; hvorfor line med juksa taper så mye på havsjarken; og skillet mellom svakheter i driftsplanens valg, tekniske feil, redskapets egenskaper og selve fangstberegningen. Og de manglende målingene: riktig redskap per sesong, flere frø, ekspertprofilen, kongekrabbe og de større båtene.
- **B2:** målingen skal skille rent redskapsfiske fra kombinasjonsfiske, gjerne med fangst, salgsverdi og tidsbruk per redskap innenfor samme spilldøgn.
- **Tre spørsmål holdes fra hverandre:** hvor godt er redskapet brukt optimalt, hvor godt bruker driftsplanen det, og hvor godt bruker en vanlig spiller det? «Dersom et redskap fungerer godt ved manuell drift, men dårlig i driftsplanen, kan en generell fangstøkning gjøre det altfor kraftig for manuelle spillere.»
- **Bestanden:** forskjellen mellom «uten uttak» og «alles uttak» inneholder også eget uttak (det står i tabellen i B1: Myre 52 500 uten, 35 200 med eget, 24 500 med alles). Foreløpige mål for gjenværende fangstpotensial: lite beskattet område 90–100 %, normalt 75–90 %, populært felt 55–75 %, kraftig overfisket 25–55 %.
- **Juksa** står foreløpig, men kan være for effektiv i enkelte situasjoner; å løfte alt annet opp til juksa gir inflasjon i spilløkonomien, særlig om bestanden bedres samtidig.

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
2. **Lineløftet kan ha gått for langt.** Dobbel fangst per krok og halv trekketid oppå 49–72 % kan gi 130–250 % av juksa per dag, avhengig av om dagen var begrenset av tiden eller av antall stamper. Det er ikke målt. **Målt i B1: det holder ikke.** Den nye lina er 24–50 % av juksa alene (83 % på trebåten, 75 % på breisjarken) og slår ikke juksa på noen båt.
3. **Garna er omtrent i balanse med juksa hos spillerne** (80–112 % per dag, unntatt de minste båtene uten haler), og teinene også (83–95 %). **B1 forklarer tallet:** dagene er juksadager med redskap ved siden av; garnet alene er 5–23 % av juksa.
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

**Målene** (Codex 20.12.2026): hovedmålet er **nettoinntekt per spilldøgn** (salget minus drivstoff, is, agn, egning, slitasje, service og mannskapets lott), supplert med **netto per aktiv arbeidstime**. Juksa er foreløpig referanse. Forskjellene i arbeidsmengde, risiko, sesong og strategi skal bevares, ikke jevnes ut.

**Foreløpige mål, tredje runde 20.12.2026** (netto per spilldøgn på samme båt under egnede forhold; brukes foreløpig til analyse, ikke til å sette tall). En rendyrket garn-, line-, teine- eller juksabåt skal kunne drives lønnsomt; juksa skal ikke være obligatorisk.

| Fiskeri | Mål mot juksa alene |
|---|---|
| Juksa alene | 100 % |
| Line alene | 85–115 % |
| Garn alene | 85–115 % |
| Teiner alene | 75–110 % |
| Line eller garn + juksa | 105–125 % |
| Teiner + juksa | 100–120 % |
| Spesialredskap i riktig sesong og område | 120–150 % |

Kombinasjonsfiske vurderes mot faktisk merarbeid, kostnader og risiko: automatiserer driftsplanen alt uten ulempe, skal fordelen være mindre. (Før tredje runde: 80–120 % mellom egnede hovedredskap.)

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

**Rekkefølgen nå (tredje runde 20.12.2026):** (1) de to feilene i døgndriften rettes (PR #893, se «Feilene i døgndriften rettet» under); (2) kontrollmåling av gammel og ny line etter rettingen, fem frø; (3) Jonas avgjør PR #833; (4) B2; (5) resten av B1 (tidsregnskapet, garnet, line med juksa på havsjarken, riktig redskap per sesong, flere frø, eksperten, kongekrabbe, de større båtene); (6) B4; (7) B3; (8) B5–B7. Ingen endring i produksjonen eller databasen og ingen slipp uten egen godkjenning.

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

## B1: den spilte uka (målt 20.12.2026)

**Hva som er målt.** `tests/redskapsdag.py` lar spillets egen driftsplan (Driftsplan 3, uten 3D) spille én uke (sju spilldøgn) om gangen: båten med fullt mannskap og spilleren om bord, alle juksamaskinene, alt redskapet båten tar (torskegarn 180 mm, hyseline egnet med sild, krabbeteiner), agn om bord for uka, vær og sjø med fast frø. `tests/redskapsdag_les.py` leser ukene: netto til rederen per spilldøgn er salget og tilleggene minus alt regnskapet fører ut (lott, mannskap, diesel, is, agn, havn, proviant, forsikring, avgifter). 855 uker er spilt, og 741 er brukt: 82 uker med gammel line er forkastet (måleskriptet satte trekketiden feil; rettet og spilt på nytt), og 32 fant ingen lovlig plass (mest 15- og 21-meteren).

| Sett | Hva | Uker brukt |
|---|---|---|
| A | Erfaren (beste plass innen en times seiling), eget uttak, ti båter, alle redskapene, Husøy, Rørvik og Egersund, mars og august | 211 |
| G | Det samme med juksa ved siden av redskapet (driftsplanens eget valg) | 140 |
| B | Nybegynner (nærmeste lovlige plass 5–10 km ut), mars | 92 |
| C | Lina i fire utgaver, mars | 87 |
| D | Bestanden: uten uttak, eget uttak, og med de andre spillernes uttak (fra `catches` 20.12.2026) på Husøy og Myre | 70 |
| E | Én mann færre, mars | 25 |
| V | Spillernes sesong (juli) med lina de har i dag, seks oppsett, med og uten juksa ved siden av | 116 |

### Hovedtabellen: netto per spilldøgn, i prosent av juksa på samme båt

Median over tre havner og to måneder, frø 1 (seks uker bak hvert tall). «+ juksa» er redskapet med juksa ved siden av.

| Båt | Juksa, kr | Line | Line + juksa | Garn | Garn + juksa | Teiner | Teiner + juksa |
|---|---|---|---|---|---|---|---|
| Åpen plastbåt | 6 600 | 44 % | 103 % | 5 % | 91 % | | |
| Trebåt | 8 000 | 58 % | 91 % | 13 % | 100 % | | |
| Snekke | 18 000 | 50 % | 92 % | 18 % | 87 % | | |
| Plastsjark | 35 000 | 40 % | 71 % | 10 % | 100 % | | |
| Havsjark | 40 700 | 29 % | 47 % | 9 % | 88 % | | |
| Brukt hurtigsjark | 34 400 | 42 % | 80 % | 13 % | 97 % | −1 % | 107 % |
| Ny hurtigsjark | 36 300 | 27 % | 63 % | 12 % | 89 % | −3 % | 106 % |
| Breisjark | 23 600 | 68 % | 57 % | 23 % | 96 % | −1 % | 98 % |
| 15-meteren | 10 500 | −44 % | −10 % | −1 % | 75 % | | |
| 21-meteren | 25 700 | −11 % | 59 % | −3 % | 59 % | −9 % | 69 % |

I garnets egen sesong (mars) er garnet alene 23–64 % av juksa på Husøy, 11–54 % på Rørvik og 8–39 % på Egersund (én uke bak hvert tall); i august 3–17 %, men da er 180 mm torskegarn feil garn, så det tallet er urettferdig mot garnet.

### Hvorfor: det hver enhet gir, og hvor tiden går

| | Kilo per enhet trukket | Spillets «vanlig» (`HEATG.fair`) | Andel av båtens redskap trukket per døgn | Ledig tid |
|---|---|---|---|---|
| Line (stamp; 20 på 15- og 21-meteren) | 66–93 | 100 | 41–76 % | 0–10 % |
| Garn | 17–23 | 40 | 50–71 % (30–32 % på 15- og 21-meteren) | 16–34 % på dagbåtene |
| Krabbeteiner | 9–12 | 20 | 43 % | 84–88 % på dagbåtene |

- **Havsjarken som eksempel:** juksa gir 2 700 kg i døgnet. Garna gir 29 garn × 18 kg = 500 kg. Selv med alle 40 garna trukket hvert døgn og «vanlig» fangst (40 kg) blir det 1 600 kg. Garnet kan altså ikke nå juksa på den båten uten flere garn, mer per garn eller begge.
- **Lotten er den største kostnaden:** 37 400 av 83 700 kr brutto per døgn på havsjarken med juksa. Agnet til lina er 900–2 000 kr per døgn.
- **Døgndrift:** havsjarken, den nye hurtigsjarken, 15- og 21-meteren går i vakter (85–93 % av tiden på sjøen); de andre går dagsturer (16–53 %).

### Lina: gammel, ny, og de to delene hver for seg (mars, tre uker bak hvert tall)

Netto per spilldøgn i prosent av juksa på samme båt.

| Båt | Gammel (før 19.12) | Bare halv trekketid | Bare dobbel fangst | Ny (begge) |
|---|---|---|---|---|
| Åpen plastbåt | 20 % | 18 % | 25 % | 37 % |
| Trebåt | 50 % | 39 % | 88 % | 83 % |
| Snekke | 35 % | 37 % | 33 % | 50 % |
| Plastsjark | 16 % | 26 % | 37 % | 40 % |
| Havsjark | 8 % | 21 % | 33 % | 37 % |
| Brukt hurtigsjark | 23 % | 34 % | 23 % | 46 % |
| Ny hurtigsjark | 7 % | 17 % | 23 % | 24 % |
| Breisjark | 17 % | 21 % | 38 % | 75 % |

**Lineløftet går ikke for langt.** Det mer enn dobler lina på de fleste båtene, begge delene trengs, og lina slår ikke juksa på noen båt. Frykten i funn 2 over (130–250 % av juksa) holder ikke i en spilt uke.

### Bestanden: eget og andres uttak (mars, frø 1, median av snekke, havsjark og ny hurtigsjark)

De andre spillernes uttak er hentet fra `catches`: 19 tonn per spilldøgn innen 22 km fra Husøy, 37 tonn rundt Myre (den mest brukte havna).

| Havn | Bestand | Juksa | Line | Garn |
|---|---|---|---|---|
| Husøy | uten uttak | 46 700 | 20 000 | 18 300 |
| Husøy | eget uttak | 46 200 | 17 600 | 15 100 |
| Husøy | eget og de andres | 42 300 | 10 800 | 12 000 |
| Myre | uten uttak | 52 500 | 8 600 | 12 000 |
| Myre | eget uttak | 35 200 | 5 600 | 10 400 |
| Myre | eget og de andres, beste plass | 24 500 | 7 600 | 6 900 |
| Myre | eget og de andres, nærmeste plass | 19 700 | 3 900 | 4 600 |

**De andres uttak halverer inntekten i den mest brukte havna, for alle redskapene.** Det er ikke redskapet som rammes skjevt, det er stedet. En nybegynner i Myre som setter på nærmeste plass, får under 40 % av det samme båt og redskap gir uten uttak; å lete fram beste plass innen 20 km gir bare 24 % mer.

### Mot spillernes egne tall (juli, lina de har i dag)

Kroner per dag ute etter lott, slik `plan_day` fører dagen. Simuleringen er median av seks oppsett (tre havner, og Husøy og Myre med de andres uttak).

| Båt | Juksa: spilt uke | Juksa: spillerne | Garn alene | Garn + juksa | Garn: spillerne | Line alene | Line + juksa | Line: spillerne |
|---|---|---|---|---|---|---|---|---|
| Trebåt | 9 200 | 7 400 | 1 000 | 8 600 | 5 100 | 2 200 | 9 600 | |
| Snekke | 17 400 | 9 800 | 3 200 | 16 300 | 10 900 | 5 500 | 18 600 | 5 100 |
| Plastsjark | 26 700 | 19 600 | 8 700 | 27 500 | 15 600 | 7 500 | 28 100 | 14 100 |
| Havsjark | 38 600 | 34 800 | 5 000 | 37 500 | 29 900 | 7 600 | 19 200 | 22 000 |
| Brukt hurtigsjark | 29 300 | 34 700 | | | | | | |

- **Juksa treffer:** kiloene per dag ute er 500, 1 000, 1 900, 3 000 og 2 000 i den spilte uka mot 449, 753, 1 859, 3 059 og 2 495 hos spillerne, og timene på sjøen ligger innen 25 %. Kronene er 10–80 % høyere i den spilte uka på alle unntatt den brukte hurtigsjarken, som ligger 16 % under (fullt mannskap, alle maskinene, beste plass, og markedet er ikke mettet: spillerne får 11 kr kiloen etter lott mot 21 i simuleringen i mars).
- **Spillernes redskapsdager ligger mellom «redskapet alene» og «redskapet + juksa».** Det forklarer funn 3 over: garndagene hos spillerne så ut som 80–112 % av juksa fordi de er juksadager med garn ved siden av. Garnet alene bærer ikke dagen.

### De tre tilleggene fra Codex' andre runde

- **Spillerprofilene (delvis målt).** Nybegynneren (nærmeste lovlige plass) mot den erfarne (beste plass innen en times seiling, mars, tre uker bak hvert tall): på juksa gir den erfarne 76–138 % av nybegynneren, på redskapet 100–190 %. Dyktighet i valg av plass lønner seg altså lite i dag, langt under 125–150 %: forskjellene i fisketetthet innen rekkevidde er små, og tettest fisk ligger ofte lengst ut og mest værutsatt. Eksperten (rett garn for sesongen, flytting i uka) er ikke målt.
- **Båtenes egenskaper.** Den brukte hurtigsjarken tjener mer per time på sjøen enn havsjarken (2 600 mot 1 700 kr), men det samme per døgn (34 400 mot 40 700), fordi den har tre juksaplasser mot fem, to mann mot tre, og to køyer, så den går dagsturer (13,5 timer på sjøen mot 21,7) mens havsjarken går døgndrift. Farten sparer lite når feltene ligger 10–15 km ut. Spillernes tall sier det samme (34 700 mot 34 800 per dag ute; 2 460 mot 1 540 kr per time på sjøen). Redskapskapasiteten betaler seg ikke, siden redskapet gir mindre enn juksa. 15- og 21-meteren går i minus på kystredskapet i målingen, men de tallene er svake (få uker, plassen søkt bare 20 km ut).
- **Én mann færre** (Husøy og Rørvik, én uke bak hvert tall, svakt): rederen sitter igjen med like mye eller mer (havsjark juksa 52 100 med én færre mot 38 700 med fullt mannskap). Den siste mannen koster mer i lott enn han fisker. Tas med i B7.
- **Delvis skalering av bestanden:** tallene over (Myre) er grunnlaget for B4.

### Feil i spillet som målingen fant (ikke balanse; rettet 20.12.2026, se «Feilene i døgndriften rettet»)

1. **I døgndrift kjøper driftsplanen ikke agn** til line og teiner (`planDay` i `core/06g-plan2.js`: agnet regnes bare når båten ikke går i vakter). Når de egnede stampene er brukt, blir døgnet «kast loss, vakt, lever, ut» med tomt rom, om og om igjen med få minutters mellomrom.
2. **Samme sløyfe ut og inn av havna for garn i døgndrift** mens garna står (6–8 % av tiden på havsjarken og den nye hurtigsjarken).
Hos spillerne: dager med minst en time ut og inn av havna er 13 av 536 garndager (9 av 79 spillere) og 13 av 638 linedager (8 av 78). Begge rammer nettopp båtene som skulle bruke redskapet mest.

### Funnene fra B1

1. **Redskapet alene gir langt under juksa på alle båtene:** line 27–68 % (i minus på 15- og 21-meteren), garn 5–23 % (i sesong 8–64 %), krabbeteiner rundt null. Spillerne har rett.
2. **Å sette redskap ved siden av juksa lønner seg ikke:** garn + juksa gir 87–100 % av juksa alene, line + juksa 47–103 %. Tiden redskapet tar, er verdt mer brukt på juksa. Bare teinene legger noe til (98–107 %).
3. **Lineløftet er riktig vei og for lite**, ikke for mye.
4. **Garnet er lengst unna:** halvparten av det spillet selv kaller vanlig per garn, og båtene rekker 50–71 % av garna i døgnet. Spillets egen dom («under vanlig» på sluttseddelen) forsterker inntrykket.
5. **De andres uttak er like viktig som redskapstallene** der mange fisker, og rammer alle redskapene.
6. **Dyktighet og dyrere båt lønner seg lite på juksa.**

### Anbefalingene

- **V1: slipp lineløftet.** Det er trygt (lina når ikke juksa), og det er en klar bedring for dem som fisker med line. Patchnotatet bør ikke love at lina er like god som juksa.
- **Rett de to feilene i døgndriften først,** som egen liten retting; de trekker ned nettopp line, garn og teiner på de største sjarkene.
- **B2 som planlagt** (redskapet inn i hendelsene), så spillernes dager kan leses per redskap uten gjetting.
- **B4 før B3 som planlagt,** med delvis skalering som en av modellene.
- **Forkastet i tredje runde (se «Designmålet»):** B3 trenger et valg av mål før tallene settes: målet på 80–120 % «mellom hovedredskapene» kan leses som redskapet alene eller som dagen slik spillerne spiller den (redskapet med juksa ved siden av). Anbefalingen er det siste: *redskapet + juksa skal gi 115–140 % av juksa alene i redskapets sesong, og redskapet alene 60–80 %.* Da lønner det seg alltid å ha redskap ute, juksa er fortsatt grunnfisket, og løftet blir mindre brutalt enn å gjøre garnet fem ganger så godt. For garnet betyr det grovt regnet dobbelt så mye per garn og at båten rekker alle garna i døgnet; for lina at egningen og trekkingen tar mindre av juksatiden.
- **Teinene tas i B5** (kongekrabbe og hummer er ikke målt; krabbeteinene er et tillegg, ikke et hovedredskap).

### Svakt i B1

- Ett frø for det meste (tre til seks uker bak hvert tall, én bak tallene per havn og måned); planen sa minst fem frø. Retningene er entydige, enkelttallene er ikke nøyaktige.
- Bare 180 mm torskegarn, hyseline og krabbeteiner. Garnet i august er derfor ikke rettferdig målt.
- 15- og 21-meteren: få gyldige uker og plassen søkt for kort ut.
- Markedet er ikke mettet i simuleringen, og kostnaden til agn er grovt ført.
- Den «erfarne» velger plass etter spillets sanne tetthet, som er mer enn spilleren ser på varmekartet.
- Eksperten, og den gamle faktoren for mann nummer to ved haleren, er ikke målt.

## Feilene i døgndriften rettet, og kontrollmålingen (20.12.2026)

PR #893 mot arbeidsgrenen (`core/06g-plan2.js`, `core/06h-plan2-engine.js`, `tests/unit/plandogn.test.mjs`; beskrevet i `docs/systemer/driftsplan.md`). Ingen fangst-, pris- eller tidstall er endret, og dagdriften er urørt.

1. **Agnet og egningen i døgndrift:** døgnet slutter på mottaket med levering, agnkjøp når agnet mangler, og mannskapet egner de uegnede stampene der før hun går ut igjen. Teinene får også agn.
2. **Sløyfa ut og inn av havna:** en dag uten noe å seile gjør det som er å gjøre ved kaia én gang, og venter så til hun må gå for å være ved første trekk når ståtida er ute.
3. **En tredje feil, funnet i kontrollmålingen:** en dag lagt mens båten lå på sjøen (etter søket i ringen når garna ga lite) ventet på skipperens energi der det ikke fantes hvile, time etter time, resten av uka (80 timer). Den fantes før de to rettingene også (2 av 32 garnuker), men ble vanligere etter dem (7 av 49). Nå går hun videre på turen, og vaktene gir køya. Etter rettingen: 0 av 12 garnuker på båten og havna der den var vanligst, og 0 av 23 line- og juksauker på de to båtene i døgndrift (ny line 13 300 og 11 500 kr per spilldøgn, som i kontrollen under).

Testene: 33 sjekker i `plandogn` (15 røde før de to første rettingene, 2 røde uten den tredje), og testene som dekker filene.

**Kontrollen (Codex, 20.12.2026) fant tre ting, alle rettet før fletting:** (1) merket for «arbeidet ved kaia gjøres» var et nytt felt i den lagrede turen; det er nå turobjektet selv i et sett i minnet. (2) Timen for trekket vant over egningen som var ferdig før; planen våkner nå for det som kommer først. (3) Timen båten skal vente til, lå som et nytt felt i den lagrede dagen for kystbåtene; Codex rettet det selv (PR #899: planleggeren gir timen til motoren i et lokalt objekt, og ventetiden huskes i feltene som fantes fra før), og Claude Code kontrollerte den rettingen og kjørte hele snøkrabbesesongen (`havplantest`, 56 OK).

### Kontrollen: gammel og ny line, fem frø (354 spilte uker)

Mars, tre havner (Egersund, Rørvik, Husøy), frø 1–5, den erfarne profilen, eget uttak, og planen kjøper agnet selv (ikke agn lagt om bord på forhånd, som i B1). «Før» er koden før rettingene, bygd for seg; «etter» er med de to første. Netto per spilldøgn, median av 15 uker.

| Båt | Drift | Juksa | Gammel line | Ny line | Ny line av juksa | Høyeste enkeltuke, ny line |
|---|---|---|---|---|---|---|
| Snekke | dag | 17 500 | 3 300 | 6 900 | 40 % | 13 500 |
| Plastsjark | dag | 33 600 | 3 800 | 11 800 | 35 % | 19 800 |
| Brukt hurtigsjark | dag | 32 800 | 4 500 | 17 300 | 53 % | 26 100 |
| Bred sjark | dag | 21 600 | 4 100 | 13 000 | 60 % | 18 700 |
| Havsjark | døgn | 32 300 | 6 100 | 11 700 | 36 % | 26 000 |
| Ny hurtigsjark | døgn | 32 400 | 3 700 | 12 300 | 38 % | 23 900 |

Båtene i døgndrift, før og etter rettingene:

| Båt | Line | Før | Etter | Stamper trukket per døgn | Ut og inn av havna |
|---|---|---|---|---|---|
| Havsjark | gammel | 2 500 | 6 100 | 3,4 → 8,6 | 19 % → 0 % |
| Havsjark | ny | 4 800 | 11 700 | 3,4 → 10,3 | 20 % → 0 % |
| Ny hurtigsjark | gammel | 2 100 | 3 700 | 4,3 → 10,9 | 11 % → 0 % |
| Ny hurtigsjark | ny | 5 100 | 12 300 | 4,3 → 11,9 | 11 % → 0 % |

- **Lineløftet går ikke for langt.** Den nye lina gir 35–60 % av juksa på samme båt (den gamle 11–19 %), og ingen enkeltuke med ny line når medianen for juksa på samme båt. Løftet er to til fire ganger den gamle lina, og lina alene er fortsatt langt under målet på 85–115 %.
- **Rettingene mer enn dobler lina i døgndrift,** og tiden ut og inn av havna er borte. Båtene trekker likevel bare 9–12 av 24–30 stamper i døgnet, og ligger 14–16 % av tiden ved kaia mens lina egnes: det er stoff til tidsregnskapet.
- **Anbefaling om PR #833:** slipp lineløftet. Avgjørelsen er Jonas'.

### Garnet i døgndrift, før og etter (93 uker)

Havsjarken og den nye hurtigsjarken, frø 1–7 i Husøy og Rørvik og frø 1–2 i Egersund. Netto per spilldøgn, median.

| Båt | Havn | Før | Etter | Timer på sjøen i uka | Uker |
|---|---|---|---|---|---|
| Havsjark | Egersund | 3 700 | 5 700 | 153 → 43 | 2 + 2 |
| Havsjark | Husøy | 14 600 | 15 500 | 107 → 41 | 7 + 7 |
| Havsjark | Rørvik | 10 300 | 7 100 | 155 → 60 | 7 + 7 |
| Ny hurtigsjark | Egersund | 5 500 | 7 900 | 117 → 52 | 2 + 2 |
| Ny hurtigsjark | Husøy | 19 400 | 15 500 (15 600 med den tredje rettingen, 12 uker) | 114 → 47 | 7 + 24 |
| Ny hurtigsjark | Rørvik | 7 700 | 8 900 | 160 → 60 | 7 + 7 |

Fire av seks går opp og to ned; samlet er medianen lik (11 900 før, 11 600 etter). Båten ligger nå ved kaia der hun før lå på feltet og ventet (41–60 timer på sjøen i uka mot 107–160), og trekkingen starter på samme tid i forhold til ståtida: tidslinjene for samme uke før og etter viser samme setting, samme ståtid og samme trekketid. De to som går ned, er ikke forklart: spredningen mellom to kjøringer av samme uke er ±25 % per garnsett, så sju uker skiller ikke 20 % fra tilfeldig, og jeg fant ingen mekanisme i koden som gir mindre fangst av at båten ligger ved kaia. Det bør måles med flere uker i tidsregnskapet. **Målt 21.12.2026 med 240 uker i par, se «Fjerde runde»:** nedgangen på den nye hurtigsjarken i Husøy var tilfeldig, og den på havsjarken i Rørvik er ekte i mars og har en forklaring.

### Det kontrollmålingen fant ellers (til «Videre B1», ikke rørt)

- **En uke kan ikke spilles likt to ganger med samme frø:** samme oppsett ga 2 700 og 3 500 kg på første garnsett i to kjøringer. Målingene må derfor ha mange uker bak hvert tall, og par av enkeltuker sier lite. **Årsaken funnet 21.12.2026, se «Fjerde runde»:** måleselen, ikke spillet; `tests/redskapsdag.py` spiller nå samme uke likt i en ny side.
- **Tapt garnsett stopper planen:** rundt 2 % av garnsettene tapes mens de står (8 sett på 93 uker), og er det båtens eneste, står planen med «ingen garn om bord» resten av uka; den kjøper ikke nye. Én slik uke ga null fangst.
- **Garnets trekketid:** et sett på 37–47 garn tar 8–16 timer med bløggekaret fullt flere ganger («Stopper fisket for å sløye og ise»), mot 4,3 minutter per garn (rundt tre timer) i planens regnestykke. Det er trolig hovedgrunnen til at garnet gir lite per døgn.
- **Lina går tom for kroker og agn underveis** («Ikke en krok igjen i kassa», «Agnet er tomt»): planen kjøper ikke kroker.
- **Dagdrift, åpen båt, en havn uten hvile (mulig feil, ikke gjenskapt, ikke rettet):** snekka ble i 2 av 15 lineuker liggende 72–75 timer i en havn som verken er hjemhavna eller har rorbu, med «Du har 25 % energi og trenger 27 % til dagen. Hvil i naustet, på en rorbu eller i køya først». Der finnes ingen hvile for en åpen båt, så planen står til spilleren griper inn. Hva planen skal gjøre da (gå hjem, eller ta inn på nærmeste rorbu og betale), er et valg for Jonas; det tas i tidsregnskapet. **Gjenskapt 21.12.2026 på tre steder, se «Fjerde runde».**
- **Samme stillstand på sjøen i døgndrift rammet også juksa** (2 av 30 uker på havsjarken, 56–57 timer) og lina (1 av 60); den tredje rettingen gjelder alle redskapene.
- **Dagdriftens hvile:** 11–17 timer i uka «må hvile før dagen kan begynne» på den brukte hurtigsjarken og den brede sjarken med line; det er regelen for hvile, ikke en feil, men det hører hjemme i tidsregnskapet.
- **Dagsteksten i døgndrift** sier «Leverer i … når lasten er full», mens motoren går til mottaket når døgnets arbeid er gjort.
- **To sjekker i eksisterende tester er ustabile** (sett 20.12.2026, ikke rørt; å endre en eksisterende test krever Jonas' ja): S2 i `tests/driftsplan2test.py` («three strings stand at the end»: et garnsett tapt i været i dagdrift, rød én gang og grønn på neste kjøring, også rød på grenen `claude/awesome-cori-8zttqj` samme dag), og «juksa med alle i arbeid: han på 80 jukser videre» i `tests/unit/hvilesjo.test.mjs` (rød én gang i en hel kjøring av enhetstestene, grønn alene to ganger og i de hele kjøringene før og etter; årsaken er ikke undersøkt). **Begge årsakene funnet og rettet i testene 21.12.2026, se «Fjerde runde».**

## Fjerde runde 21.12.2026: garnet som gikk ned, snekka uten hvile, de ustabile sjekkene, og forslaget til B2

Bestilt av Codex før slippet (PR #833): fire oppgaver, ingen endring i `src/`, i balansetall, i databasen eller i produksjonen. Bygget «før» er arbeidsgrenen med `core/06g-plan2.js` og `core/06h-plan2-engine.js` fra commiten før PR #893; «etter» er arbeidsgrenen. Hele kysten, uten 3D.

### Hvorfor samme uke ikke kunne spilles to ganger

Det var måleselen, ikke spillet. Selen `D2` setter frøet (`D2.reset`) og venter så på kartet og på at planen lages; i ventetiden tegner sidens egne bilder tall fra den frøstyrte generatoren, 49–79 trekk avhengig av hvor travel maskinen er (én gang 352 907). Utfallet er en ren funksjon av det tallet: 73 trekk ga et tapt garnsett to ganger på rad, 70 ga ingen tap to ganger. I tillegg trakk `plan3New` søkets frø (`o.sokSeed`) fra samme generator. `tests/redskapsdag.py` setter nå frøet på nytt rett før planen starter, gir søket et fast frø, og bruker en ny side per uke: samme uke ga 4 030 kg tre av tre ganger (før: 3 780–4 840 kg). Det som står igjen: i Husøy avviker noen få uker fortsatt mellom to hele kjøringer (ruta finnes i bakgrunnen, og svaret kommer ikke alltid på samme minutt); i Rørvik var alle ukene like. Det er samme rest som T3 i `docs/planer/fangst-lik.md` og hører til steg 267.

### Garnet før og etter rettingene: 240 uker i par

`python3 tests/redskapsdag_par.py <før.json> <etter.json>` (ny) leser to bygg mot hverandre, uke for uke med samme båt, havn, måned og frø. Mars, tolv frø per rad, netto per spilldøgn:

| Båt | Havn | Før (median) | Etter (median) | Forskjell i paret (median) | Opp |
|---|---|---|---|---|---|
| Havsjark | Husøy | 14 800 | 14 750 | +295 | 9 av 12 |
| Havsjark | Rørvik | 8 700 | 7 950 | −812 (snitt −1 023) | 1 av 12 |
| Ny hurtigsjark | Husøy | 16 280 | 16 170 | +253 (snitt +676) | 8 av 12 |
| Ny hurtigsjark | Rørvik | 6 520 | 7 050 | +233 | 9 av 12 |

De andre månedene (januar, februar, april, oktober, november, desember; to frø, tolv par per rad): havsjarken i Rørvik +188 (snitt +555, opp i 9 av 12), den nye hurtigsjarken i Husøy +159 (snitt +382, opp i 11 av 12).

- **Den nye hurtigsjarken i Husøy gikk ikke ned.** 19 400 → 15 500 i går var sju uker med ±25 % spredning. Med par og tolv frø er den lik eller litt opp.
- **Havsjarken i Rørvik går ned i mars, 9 %, og bare der.** Alle tolv frøene deler samme vær (været følger verdensklokka, ikke frøet), så det er én værsituasjon, ikke tolv uavhengige uker. Mekanismen: båten ligger nå ved kaia mellom trekkene, og på vei ut den siste dagen møter hun 2,7 m sjø i det åpne stykket (grensen hennes er 2,4 m). Hun snur («Sjøen økte til 2,7 m. Går i ly til Rørvik samme vei tilbake»), fortøyer, og avgangssjekken slipper henne ut igjen med en gang, fordi den bare ser på sjøen der turen arbeider og ender, ikke langs veien. Frø 1, dag 7: ut 07:32, snudd 08:25, ut 09:25, snudd 10:19, ut 11:20, snudd 12:13, ut 13:13, trekker 14:42. Garnet sto 30 timer mot 24 før, og siste levering ga 906 kg til 20,6 kr/kg mot 966 kg til 28,7 kr/kg. Før rettingene lå hun på feltet og ventet, så hun slapp overfarten. I mars «etter»: 29 slike vendinger i 11 av 12 uker; den nye hurtigsjarken har ingen (hun er framme før sjøen øker).
- **Vendingen er en gammel feil, ikke en ny:** i de andre månedene har «før» 20 vendinger (19 i én uke) og «etter» 19. Rettingene i #893 gjorde bare at havsjarken i Rørvik møter den oftere i dette ene været.
- **Rettet 25.12.2026** (grenen `claude/uvaersnu-179823588514143`; «Snudd for været» i `docs/systemer/driftsplan.md`): planen husker punktet der været snudde henne (`plan2Turn`, i siden, ikke i lagringen), og avgangen leser varselet der også mens turen går forbi det. De samme ukene før og etter (havsjarken i Rørvik, garn, mars, frø 1–6): vendingene går fra 16 til 6 (én per uke: den første, som er slik punktet blir kjent), nettoen går opp i fem av seks uker (98–792 kr) og er lik i den sjette, og fangsten er den samme (±22 kg). Tolv andre uker uten vendinger (Rørvik i januar og februar, Husøy og Mandal i mars, den nye hurtigsjarken i Rørvik) er like på krona. Den sene trekkingen står: i for høy sjø skal hun ikke ut. I dagdrift var sløyfa verre enn målt 21.12.: en snekke fra Mandal med fire timer for høy sjø på veien gikk ut og snudde hvert tolvte til trettiandre minutt i fire timer; nå snur hun én gang, venter («sjøen på veien blir 3,5 m, og grensen er 2,4 m. Går kl. 09:24») og går da.
- **Forslaget fra 21.12.2026 (bygd slik 25.12.2026):** avgangssjekken (`plan2Go` i `core/06h-plan2-engine.js`) tar med punktet der hun sist snudde, så hun venter ved kaia til sjøen der er under grensen. Det fjerner sløyfa og dieselen (3 × 35 liter den dagen), men ikke den sene trekkingen: i for høy sjø skal hun ikke ut. Middels risiko, enhetstest i `tests/unit/`.
- Timer på sjøen i uka går fra 102–160 til 42–62 i alle fire radene, som i går.
- Frø 4 på havsjarken i Rørvik «etter» (1 140 kr per døgn, to trekk) er feilen som alt står over: garnsettet tapt i været dag 2, og planen kjøper ikke nytt. Tapet avhenger ikke av om båten ligger ved kaia (`core/10-gear.js`); 6 tapte sett «etter» mot 1 «før» i mars er tilfeldig.

### Åpen snekke uten hvile: gjenskapt

- **Den naturlige veien dit er ikke gjenskapt:** 62 lineuker med snekka (Egersund, Rørvik og Husøy med ti frø; Senjahopen, Lebesby, Mandal, Sirevåg, Burfjord, Norddyrøy, Steinsdalen og Skånevik med fire) ga ingen stillstand.
- **Men stedene finnes over hele kysten:** av 20 mottak fra Gamvik til Mandal har 9 en lykai for feltet (`o.ly`) der en åpen båt ikke får hvile: et verft, kaia til en utstyrsbutikk eller nabomottaket. Lebesby, Burfjord, Fjordgard (Senjahopen), Steinsdalen, Mausund (Norddyrøy), Valderøya, Høylandsbygd (Skånevik), Hellvik (Sirevåg) og Mandal. Hjemhavna er 0,7–9,7 km unna, nærmeste rorbu 2,1–9,9 km.
- **Tilstanden gjenskapt direkte på tre steder** (Lebesby, Norddyrøy, Mandal: nord, midt, sør): snekka lagt ved lykaia med planen på og fint vær. Med 40 % energi går det bra (kortere dag, hun ender hjemme). Med 25 % går hun ut, og blir så liggende stille **på sjøen** i tre døgn med «Mannskapet hviler. Neste tur går kl. …», flyttet en halv time om gangen; 0 kg, energien ned til 14–16 %. Gårsdagens utgave sto ved kaia med «Du har 25 % energi og trenger 27 % til dagen».
- **Samme rot:** skipperen er om bord i en båt uten køye, der hun ligger finnes ingen hvile (`p2MeRate` gir 0), og planen har ingen måte å skaffe den på. `plan2Spent` regner da «en halv time til», og `plan2Go` venter på en hvile som aldri kommer.
- **To løsninger:** (A, anbefalt) hun går til planens egen hjemhavn (`o.home`, som `plan3Home` alt velger etter hvile: naustet eller en rorbu spilleren ser på plansiden) og hviler der; 1–10 km, 1–4 % energi. (B) nærmeste rorbu fra der hun ligger; kortere vei noen steder og raskere hvile (16,7 mot 12,5 % i timen), men koster 150 kr natta, og planen velger da et sted spilleren ikke har sett. Rettingen ligger i `plan2Go` og `plan2Spent`/`plan2Boundary` (`core/06h-plan2-engine.js`), middels risiko, enhetstest i `tests/unit/plandogn.test.mjs`. **Jonas valgte B 21.12.2026: nærmeste rorbu.** **Rettet 22.12.2026 av en annen økt, etter løsning A** (#945, tilbakemelding #1653, «Driftsplanen går hjem når du må hvile og båten ligger ute»; sluppet): hun går til planens hjemhavn og hviler der. Prøvd på nytt 25.12.2026 med samme oppsett som 21.12.: Lebesby hjemme etter 30 minutter (1 117 kg på fire dager), Norddyrøy etter en time (1 846 kg), Mandal etter 35 minutter (975 kg; 21.12. lå hun stille i tre døgn, 0 kg), og med naustet et annet sted går hun til rorbua planen har som hjem. Uten 150 kr til rorbua (prøvd 25.12.2026 i Mandal, rorbua som planens hjem og 100 kr i kassa): hun går dit, «Nå» sier én gang «men der får du ikke hvilt», og så blir hun liggende med «Mannskapet hviler. Neste tur går kl. …» uten å si at det er pengene; 0 kg på to døgn. Ikke prøvd: en åpen båt der planens hjem verken er naust eller rorbu (koden sier det samme, og hun blir liggende). **Jonas 26.12.2026, spurt i økta med begge deler:** «Nærmeste rorbu» står (B, ikke bygd; A er det som er sluppet), og for den som ikke har råd: «Hva med at spiller lar deg hvile på kreditt, men at du da opparbeider deg en gjeld som betales når du har penger?» Begge bygges i en egen økt (`docs/BACKLOG.md`, «Hvile ute på driftsplanen»). Det som må avklares der: om gjelda er rorbuas egen (et nytt lagret felt, krever Jonas' ja) eller om natta bare trekkes så brukskontoen går i minus (banken har alt minus og kassekreditt, `core/03-simulation.js`), og hva nærmeste rorbu betyr når den ligger lenger unna enn hjemmet.

### De to ustabile sjekkene: årsakene

- **`tests/unit/hvilesjo.test.mjs`, «han på 80 jukser videre»:** testens feil. Linja som ga mannskapet faste id-er (`c.id = 'hv' + …`), sto bak `//` på samme linje og ble aldri kjørt, så id-ene var tilfeldige. Spillets små avbrekk i arbeidet (`pWhim`, `pBreak` i `core/13-work.js`) regnes av id-en, og med noen id-er tar han på 80 en pause akkurat i minuttet sjekken ser. Rød 2 av 60 kjøringer før, 150 av 150 grønne etter at id-en er satt. Sjekkene er de samme.
- **`tests/driftsplan2test.py`, S2 «three strings stand at the end»:** selens feil, den samme som over. Rød 3 av 10 kjøringer i nye sider uten nytt frø, 5 av 5 like med `D2.seed(22)` rett før de tre døgnene spilles. **Det holdt ikke** (25.12.2026): med S1 spilt først var S2 rød i 3 av 7, fordi S1 endte ulikt hver gang og etterlot en annen sjø. Frøet settes nå i `D2.run`, for hver kjøring og alle testene som bruker `D2`. Samtidig ble S9 rettet (V4 A i `fangst-lik.md`), og mannskapets egne hendelser er slått av også etter at S14 laster siden på nytt (den faste mannen i S21 fikk feber). Hele testen gir de samme linjene fem av fem ganger (67 OK).

### Forslag til B2: inntekt, kostnad og tid per redskap i kombinasjonsfiske

I dag vet `plan_day` bare dagens sum (`kg`, `kr`, `trips`), og `b.tripGear` bare hvilke redskap turen brukte. En dag med line og juksa føres derfor på ett av dem.

- **Kilo ved rekka:** hvert trekk og hver jukseøkt fører kiloene på redskapet og arten der fisken kommer om bord (`core/10-gear.js` der `b.tripGear` settes, og juksa i `core/05-vessels.js`), i dagens regnskap i planen (`o.dag`).
- **Minutter:** setting og trekking fra redskapsarbeidet (`b.gop`), juksa fra fisketiden, egning for seg, og seilingen delt etter hvilket redskap steget gjaldt; resten er «felles».
- **Kroner:** leveringens kroner per art deles etter redskapenes andel av kiloene av den arten. Garn mot krok er nøyaktig (partiene i rommet har alt merket `hook`); line mot juksa blir forholdsmessig. Ingen nye lagrede felt i rommet.
- **Kostnader:** agn, kroker og tapt redskap rett på redskapet, drivstoff etter seilingsminuttene, lott etter kronene, resten felles.
- **Hendelsen:** `plan_day` får `g: {juksa: {kg, kr, min, kost}, line: {…}}` ved siden av det som står der. Hendelsen er fritt formet, så ingen migrering, og de som leser den i dag (motoren, `cloudEv`, enhetstestene `planlogg` og `lyflagg`, måleskriptene) merker ingenting; kortet i admin viser dagens sum når `g` mangler.
- **Grenseverdien måles i par:** samme uke og frø med redskapet og juksa, og med juksa alene. Forskjellen er det redskapet faktisk tilfører, også når det tar tid fra juksa. `tests/redskapsdag_par.py` leser parene.

### Svakt i fjerde runde

- Mars i Rørvik er én værsituasjon; at nedgangen kommer igjen i et annet år, er ikke målt.
- «Før»-loggene er fulle av fortøyningslinjer fra den gamle venteløkka, så antall trekk «før» er lest av hendelsene, ikke av loggen.
- Snekkas naturlige vei til stillstanden er ikke funnet; tilstanden er satt opp direkte.
- Forslaget til B2 er lest av koden, ikke bygd eller prøvd.

## Antatt og usikkert

- **Regnestykket er uten bløggekar, sløying, turen og nedfisking**, og antar alle juksamaskinene kjøpt og alt redskapet båten tar. Det viser forholdet mellom redskapenes tall, ikke inntekten.
- **Spillernes dager er ført på redskap etter nærmeste hendelse fra driftsplanen**, ikke etter hva som faktisk ga fisken; en linedag kan ha juksa i seg. Få spillere bak noen tall (4–8). Kronene er salg, uten agn og egning.
- **At lineløftet går for langt, var regnet og ikke målt** (funn 2). B1 har målt det: det går ikke for langt.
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
- 20.12.2026: B1 målt (741 spilte uker brukt) og ført inn over. Venter på Jonas: V1 (slippe lineløftet), rettingen av de to feilene i døgndriften, og målet for B3 (redskapet alene eller med juksa ved siden av).
- 20.12.2026, tredje runde: de to feilene i døgndriften og en tredje funnet underveis er rettet (PR #893 mot arbeidsgrenen), kontrollmålingen er gjort (354 uker for lina, 93 for garnet) og ført inn, og de foreløpige målene og rekkefølgen er oppdatert. Venter på Jonas: PR #833 (anbefalt: slipp lineløftet). Neste: B2.
- 21.12.2026, fjerde runde (bestilt av Codex før slippet): garnnedgangen målt i par (240 uker), snekka uten hvile gjenskapt, årsakene til de to ustabile sjekkene funnet og rettet i testene, og forslaget til B2 skrevet. Ingen endring i `src/`. Ingen av funnene er nye med slippet. Jonas avgjorde samme dag: snekka tar inn på nærmeste rorbu (B), og begge rettingene i `src/` (snekka og vendingen i været) bygges etter slippet, ikke i det. Neste: de to rettingene i en egen økt, så B2.
- 25.12.2026: vendingen i været rettet (`plan2Turn`, `plan2WxPts`; grenen `claude/uvaersnu-179823588514143`), og snekka uten hvile sett rettet av #945 (løsning A, hjem). Jonas 26.12.2026: nærmeste rorbu (B) står, og hvile på kreditt for den som ikke har råd; egen økt.
- 31.12.2026: begge bygd (ved kai i #1186, ute på sjøen og kreditten i denne grenen; `docs/systemer/driftsplan.md` «Hvile når hun ligger ute, og natta på kreditt»). Snekka i Mandal med 100 kr: 0 → 457 kg på to døgn. Neste: B2.
