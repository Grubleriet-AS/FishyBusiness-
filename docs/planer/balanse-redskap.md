# Balansen mellom redskapene, og bestanden (plan 20.12.2026)

Status: **venter på valgene V1–V4 og klarsignal. Ingenting i spillet er endret.** Målingen (B0) er gjort i denne økta.

## Hva det ble bedt om

Jonas 20.12.2026: «jeg tror vi må se på balanseringen mellom fiskeredskaper. Folk virker å være litt irriterte og mener kun juksa fungerer godt nok. Vi må sikkert se på fiskebestandene også. Nå har vi jo ganske mange spillere også, og burde dermed se i hvilken grad bestander fiskes med.» Og etter første oversikt: «Ja, planlegg først før slippet. Vi må få oversikt over alle redskaper og se at de er nogenlunde balanserte.»

Forhistorien: lina ble løftet 19.12.2026 (sak #870, PR #871, `docs/planer/line-og-15-meteren.md`): dobbel fangst per krok, halv trekketid, 45 stamper på 15-meteren. Det ligger på testadressen og i slipp-PR #833, ikke hos spillerne. I #870 skrev Jonas: «Vurderer å kjøre en skikkelig runde på balansering av alle arter og redskap». Dette er den runden.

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

## Valgene

**V1 Lineløftet og slippet.**
- **A (anbefalt): mål en spilt dag først (B1, én økt), og slipp så alt samlet.** Hvorfor: å gi spillerne en line som er bedre enn juksa og ta den ned igjen uka etter er verre enn ett døgn til med den gamle.
- B: slipp nå med lineløftet, les `plan_day` per redskap i to–tre døgn, og juster.
- C: ta lineløftet ut av slippet, slipp resten nå, og lina kommer etter B1.

**V2 Hva «balansert» skal bety.**
- **A (anbefalt): hovedredskapene (juksa, line, garn, teiner) gir 80–120 % av hverandre i kroner per dag ute på en båt de passer, og de smale redskapene (blåkveite, breiflabb, hummer, sjøkreps, leppefisk, makrell) gir 120–150 % i sin sesong og på sitt sted.** Målt i spilte dager, og så hos spillerne. Hvorfor: da er valget av redskap et valg av sted, årstid og båt, og de smale redskapene er verdt å rigge om for.
- B: alt likt overalt.
- C: juksa skal alltid være best, de andre 70–90 %.

**V3 Juksa og båtstigen.**
- **A (anbefalt): la juksa stå, og løft de dyre båtene gjennom redskapet de tar** (stamper, garn, teiner, plasser ved haleren), etter B1. Hvorfor: spillerne mister ingen inntekt de har vent seg til, og hos spillerne fisker hurtigsjarken (innsats 14) allerede like mye som havsjarken (innsats 22), så det er ikke maskinene som begrenser juksa i praksis.
- B: senk maskinen fra innsats 4 til 3. Juksa ned 20–25 % på alle båter med maskiner.
- C: flere juksaplasser på de dyre båtene. Krever nye plasser på modellene.

**V4 Bestanden.**
- **A (anbefalt): mål først hvor mye av turenes tap som er nedfisking (B4), og løft så det ruta tåler og la de andres uttak glemmes like fort som ens eget.** Størrelsen velges etter målingen. Den siste delen er en ny databasefunksjon ved siden av den gamle (du kjører migreringen). Hvorfor: tallene over er regnet slik serveren ser det, ikke lest i spillernes egen sjø, og 2 600 kg per rute ble satt da det var få spillere.
- B: bare databaseendringen.
- C: la bestanden stå, og se hva redskapene gjør alene.

## Fasene

- **B0 Målingen** (gjort 20.12.2026): `tests/redskapsmaal.py` og spørringene over.
- **B1 Spilt dag** (én økt, før slippet om V1 A): nytt måleskript `tests/redskapsdag.py` som kjører driftsplanen en spilluke per redskap og båt på tre steder (sør, midt, nord), med uttaket på og uten 3D. Det skal først treffe spillernes tall for den gamle lina (bygget fra `main`, 49–72 % av juksa), og måler så det nye. Ingen endring i `src/`. Ut av økta: lineløftet står, eller et nytt tall for `GEAR.line.q` og trekketiden (`core/10-gear.js`, `tests/unit/linebalanse.test.mjs`, `tests/geartest.py`).
- **B2 Redskapet i hendelsene** (kort økt): `plan_day` og `sale` får redskapet turen brukte (`b.tripGear` finnes fra før), og admin-dashbordet får kortet «Kroner per dag ute, per redskap og båt». Filer: `core/06h-plan2-engine.js`, `ui/08-actions.js`, `ui/10f-cloud.js`, `src/admin/index.html`. Ingen migrering (hendelsene er fritt formet). Test: enhetstest av innholdet, sett rød først. Middels risiko: PR.
- **B3 Hovedredskapene på hver båt** (én økt): det B1 viser at mangler for V2 og V3: `gearMax` og plassene ved haleren i `VESSELS`, garn for hånd på de minste båtene, tiden per teine. `tests/vesseltest.py`, `tests/unit/`, stampene og garna på dekket i 3D i begge formater. Patchnotat.
- **B4 Bestanden** (én–to økter): et nytt felt i `slip_why` som skiller nedfiskingen fra sjø og kulde (to–tre døgn måling), så V4: `STK.K` og `STKR` i `core/03-simulation.js` (`tests/unit/gjenvekst.test.mjs`, `nedfisket.test.mjs`), og en ny utgave av `world_get` med raskere avskriving ved siden av den gamle, som migrering (`hoy`: PR til Jonas).
- **B5 De smale redskapene** (én økt): blåkveitegarn, breiflabbgarn, leppefiskteiner, juksa fisket høyt og bankline mot V2. Kalibreringen mot sluttsedlene (`tests/garnkal.py`, `leppekal.py`, `teinekal.py`) kjøres før og etter, og kilden oppgis for hvert tall som flyttes bort fra sedlene.
- **B6 Havbåtene** (egen økt, om Jonas vil): autolina og snøkrabben måles med samme metode. De er ikke målt her.
- Etter hver fase: kortet fra B2 leses i to–tre døgn før neste, og stikkprøver i sør, midt og nord.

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
- Sier aldri til spilleren at et sted er nedfisket (regelen fra 14.12.2026 står).
- Rører ikke haill og andre kjøp.
- Gjør ikke lina enklere å bruke (stamper i driftsplanen, egningen): det står i backloggen under driftsplanen.

## Status

- 20.12.2026: målt (B0) og skrevet. Slippet (PR #833) venter på V1.
