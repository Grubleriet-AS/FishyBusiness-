# Driftsplan 4: målingen av dagens driftsplan (D4-1a)

Status 31.12.2026: **pågår.** Hører til `driftsplan-4.md`. Spillet er ikke endret. Skriptene ligger i `tests/driftsplan4/`, og hver tabell sier hvilken kjøring den kommer fra. Ett spilldøgn er fire timer på klokka, så 30 spilldøgn er fem ekte døgn.

## Hva målingen ikke har med

- Bestanden er urørt av andre spillere, så fangsten er høyere enn på et felt mange bruker.
- Hovedmålingen er i mars. Årsmålingen viser resten av året for jukse.
- Mannskapet er det samme i alle kjøringer: middels gode, uthvilte ved starten, ingen sykdom og ingen fridager.
- Slitasje på redskap og båt, bruktmarkedet og ekstra mannskap underveis er ikke regnet inn.

## Lønner båt nummer to seg?

`planreder.py --navn reder`: 76 kjøringer, 30 spilldøgn i mars, to frø. Netto etter lott, drift og renter, før skatt og avdrag. Alle båtene går med samme redskap.

| Fra én båt til | Nord, juksa | Nord, line | Sør, juksa | Sør, line |
|---|---:|---:|---:|---:|
| **Trebåten alene** | 391 000 | 124 000 | 186 000 | 45 000 |
| + plastsjark med rett (leid mannskap) | −183 000 | −58 000 | +51 000 | −85 000 |
| Trebåten byttet i plastsjark med rett | +16 000 | +114 000 | +285 000 | +57 000 |
| **Havsjarken med rett alene** | 639 000 | 490 000 | 589 000 | 272 000 |
| + plastsjark uten rett (leid mannskap) | −22 000 | −249 000 | −3 000 | −155 000 |
| + plastsjark uten rett (du om bord på henne) | −260 000 | −310 000 | −157 000 | −192 000 |
| + plastsjark med egen rett | +186 000 | +58 000 | +9 000 | −27 000 |
| Havsjarken byttet i garnsjark, retten med | −66 000 | −111 000 | −181 000 | −50 000 |

Avdrag kommer i tillegg. Avdrag og renter til sammen er 44 700 kr i måneden for plastsjarken med rett som første båt med kvoterett (247 000 kr selv, Kystfondet), 35 400 kr med rett som båt nummer to (990 000 kr selv) og 7 900 kr uten rett (170 000 kr selv).

**Det tallene sier:**

- **En båt til uten egen kvoterett taper i alle fire.** Hun kan bare ha bifangst. Med juksa slippes nesten alt ut, med line inndras en del.
- **For trebåten er det bedre å bytte enn å legge til.** Kjøpes en båt med rett ved siden av, mister trebåten plassen i åpen gruppe og går fra 13 000 til under null kroner i døgnet.
- **Havsjark og plastsjark med hver sin rett lønner seg klart bare med juksa i nord.** I sør er forskjellen mindre enn spennet mellom to frø.
- **Kvoten setter taket.** Med juksa i nord er hele torskekvoten med fleksen tatt etter 9–12 spilldøgn, også for båt nummer to. Havsjarken går da fra 58 000 til 4 000 kr i døgnet. En måned sier derfor lite om et år; årsmålingen svarer på det.
- Plastsjarken i «sør, line» står fast på sjøen med fullt bløggekar og utslitt mannskap (20 timer fiske i døgnet, 86 kg levert), så den kolonnen har en feil i seg.

## Feilene målingen har funnet

Alle hører til D4-1b. Ingen er rettet.

| Feil | Hva som skjer | Hvor | Sett hos spillere |
|---|---|---|---|
| Fullt bløggekar og utslitt mannskap | Uten deg om bord går ingen til bordet når alle er over 85 % slitne (`workAssign`). Karet blir aldri tømt, trekket aldri ferdig, og mannskapet får aldri hvile. Gjenskapt på seks båter, med line og med garn (Codex) | `13-work.js`, `05-vessels.js` (`fish`), `04-crew.js` | 3 av 540 spillere hadde tre eller flere døgn på rad på sjøen uten fangst siste 30 dager. Ikke sikkert at alle har denne årsaken |
| En feil på én båt stopper båtene etter henne | De får ikke minuttet sitt, og det som er betalt før feilen, betales på nytt hvert minutt | `03-simulation.js` (`eachVessel`) | Ikke sett. Prøvd med en feil lagt inn med vilje |
| Planen lages med feil båts redskap | Bytter du båt mens planen lages, brukes den andre båtens redskap, og hun kan bli rigget om | `06h-plan2-engine.js` (`plan2Make`), `06k-plan3.js` (`plan3Make`) | Ukjent |
| «Finner veien …» i dagevis | Båten ligger der kartet har dybde 0 ved land, og veien ut finnes ikke. Den prøves på nytt hvert tiende minutt, og du får ikke vite det | `06d-plan-felles.js` (`drFetch`) | 16 døgn med over ti timer siste uke |
| Båt uten rett fisker for ingenting | Prøven på 14 døgn: 137 timer fiske, 23 tonn sluppet ut, 19 kg beholdt. Advarselen kommer når planen lages, ikke under drift | `06g-plan2.js` (`plan2Check`) | Ukjent |

**Dette holdt:** årsskiftet, spillet lukket midt i setting, trekking og lossing, motorstopp på én av ti, og to like båter med ulikt redskap. Tilfellene kjøres på nytt med de rettede skriptene.

## Sett hos spillerne og forklart

253 døgn på en uke så ut som hele døgn på sjøen uten fangst. Av 271 slike døgn med et døgn etter seg i planen kom fangsten dagen etter i 218: `plan_day` teller fangsten den dagen båten kommer inn. Det var altså turer over flere døgn, ikke en feil.
