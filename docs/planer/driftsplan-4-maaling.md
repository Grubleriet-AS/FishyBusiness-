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
| + plastsjark med rett (du på henne, trebåten ved kai) | +20 000 | +141 000 | +298 000 | +61 000 |
| Trebåten byttet i plastsjark med rett | +16 000 | +114 000 | +285 000 | +57 000 |
| **Havsjarken med rett alene** | 639 000 | 490 000 | 589 000 | 272 000 |
| + plastsjark uten rett (leid mannskap) | −22 000 | −249 000 | −3 000 | −155 000 |
| + plastsjark uten rett, breiflabbgarn | – | – | −13 000 | −34 000 |
| + plastsjark uten rett (du om bord på henne) | −260 000 | −310 000 | −157 000 | −192 000 |
| + plastsjark med egen rett | +186 000 | +58 000 | +9 000 | −27 000 |
| Havsjarken byttet i garnsjark, retten med | −66 000 | −111 000 | −181 000 | −50 000 |

**To rader er ikke til å stole på ennå** og kjøres på nytt: «du om bord på henne» er rammet av feilen med døgndrift (under), og i breiflabbraden sto det ene av de to forsøkene 556 av 720 timer på «Finner veien …». Det andre gikk omtrent i null (−2 700 og −1 400 kr på båten): 1,2–1,4 tonn levert, der lotten tok tre fjerdedeler av inntekten. Mannskapet ble også trukket på nytt mellom de to frøene (rettet 31.12.2026, funnet av Codex); i den nye kjøringen er det det samme.

Avdrag kommer i tillegg. Avdrag og renter til sammen er 44 700 kr i måneden for plastsjarken med rett som første båt med kvoterett (247 000 kr selv, Kystfondet), 35 400 kr med rett som båt nummer to (990 000 kr selv) og 7 900 kr uten rett (170 000 kr selv).

**Etter avdrag** er endringen med plastsjark med egen rett +174 000, +46 000, −4 000 og −40 000 kr (Codex fikk det samme). Med rett ved siden av trebåten: −200 000, −74 000, +35 000 og −101 000. Byttet: 0, +98 000, +269 000 og +41 000.

**Det tallene sier:**

- **En båt til uten egen kvoterett taper i alle fire når hun fisker som en torskebåt.** Hun kan bare ha bifangst. Med juksa slippes nesten alt ut, med line inndras en del. Hva hun kan tjene på arter hun har lov til å lande, måles for seg (`plandekning.py --uten`: breiflabb, kveite, krabbe og sjøkreps, fire årstider).
- **For trebåten er det bedre å bytte enn å legge til.** Kjøpes en båt med rett ved siden av, mister trebåten plassen i åpen gruppe og går fra 13 000 til under null kroner i døgnet.
- **Havsjark og plastsjark med hver sin rett lønner seg klart bare med juksa i nord.** I sør er forskjellen mindre enn spennet mellom to frø.
- **Kvoten setter taket.** Med juksa i nord er hele torskekvoten med fleksen tatt etter 9–12 spilldøgn, også for båt nummer to. Havsjarken går da fra 58 000 til 4 000 kr i døgnet. En måned sier derfor lite om et år; årsmålingen svarer på det.
- Plastsjarken i «sør, line» står fast på sjøen med fullt bløggekar og utslitt mannskap (20 timer fiske i døgnet, 86 kg levert), så den kolonnen har en feil i seg.

## Feilene målingen har funnet

Alle hører til D4-1b. Ingen er rettet.

| Feil | Hva som skjer | Hvor | Sett hos spillere |
|---|---|---|---|
| Fullt bløggekar og utslitt mannskap | Uten deg om bord går ingen til bordet når alle er over 85 % slitne (`workAssign`). Karet blir aldri tømt, trekket aldri ferdig, og mannskapet får aldri hvile. Gjenskapt på seks båter, med line og med garn (Codex) | `13-work.js`, `05-vessels.js` (`fish`), `04-crew.js` | 3 av 540 spillere hadde tre eller flere døgn på rad på sjøen uten fangst siste 30 dager. Ikke sikkert at alle har denne årsaken |
| Døgndrift uten vaktfolk | Planen velger døgndrift når den lages, og da trengs fire om bord. Går du over på en annen båt, sitter døgndriften igjen, men hvilevaktene slutter (`plan2WatchTick` krever fire). Lages planen etter byttet, blir det dagdrift. Det samme gjelder når noen slutter, er syke eller har fri. Funnet av Codex, bekreftet i koden | `06k-plan3.js` (`plan3Rhythm`), `06h-plan2-engine.js` (`plan2WatchTick`, `plan2Key`) | Ukjent |
| En feil på én båt stopper båtene etter henne | De får ikke minuttet sitt, og det som er betalt før feilen, betales på nytt hvert minutt | `03-simulation.js` (`eachVessel`) | Sjelden: 8 av 64 363 innsendte feil siste 30 dager kom inne i en båts minutt, hos minst 2 spillere. Om noen betalte to ganger, er ikke kjent. Prøvd med en feil lagt inn med vilje |
| Planen lages med feil båts redskap | Bytter du båt mens planen lages, brukes den andre båtens redskap, og hun kan bli rigget om | `06h-plan2-engine.js` (`plan2Make`), `06k-plan3.js` (`plan3Make`) | Ukjent |
| «Finner veien …» i dagevis | Båten ligger der kartet har dybde 0 ved land, og veien ut finnes ikke. Den prøves på nytt hvert tiende minutt, og du får ikke vite det | `06d-plan-felles.js` (`drFetch`) | 16 døgn med over ti timer siste uke |
| Båt uten rett fisker for ingenting | Prøven på 14 døgn: 137 timer fiske, 23 tonn sluppet ut, 19 kg beholdt. Advarselen kommer når planen lages, ikke under drift | `06g-plan2.js` (`plan2Check`) | Ukjent |

**Dette holdt:** årsskiftet, spillet lukket midt i setting, trekking og lossing, motorstopp på én av ti, og to like båter med ulikt redskap. Tilfellene kjøres på nytt med de rettede skriptene.

## Færre folk om bord

`plandekning.py --navn folk`: sju båter, 10 spilldøgn i mars, uten deg om bord. «Står fast» betyr redskapsarbeid uten framgang i over et døgn i strekk.

| Leid mannskap | Line | Garn |
|---|---:|---:|
| 1 | planen lar seg ikke lage (trenger skipper og styrmann) | det samme |
| 2 | 25 av 42 står fast | 15 av 42 står fast |
| 3 | 2 av 30 står fast | 9 av 30 står fast |

Med to leide og full last line står hurtigsjarkene og 15-metringen fast i alle forsøkene, og havsjarken i fire av seks. Med tre leide er lina nesten kvitt feilen. For garn gjelder det de tre største båtene. To er det minste planen godtar uten deg om bord, så dette er oppsettet en spiller får når han går over på båt nummer to.

## Når kvoten blir full med garn i sjøen

`planflaate.py vanskelig slutt` (forslagene er Codex'): havsjark med leid mannskap, fire garnlenker i sjøen, seks spilldøgn videre fra samme utgangspunkt, snitt av to frø.

| Utgangspunkt | Skipperen | Landet | Av neste års kvote | Inndratt | Netto på seks døgn |
|---|---|---:|---:|---:|---:|
| 1 500 kg igjen av ordinær kvote | setter på nytt, som i dag | 6 431 kg | 1 907 kg | 2 669 kg | 67 800 kr |
|  | setter til fleksen er tatt | 5 526 kg | 1 907 kg | 1 785 kg | 63 900 kr |
|  | **setter til ordinær kvote er tatt** | 3 174 kg | 1 474 kg | 0 kg | 51 700 kr |
|  | setter ikke mer | 1 298 kg | 0 kg | 0 kg | 19 000 kr |
|  | henter med en gang | 1 254 kg | 0 kg | 0 kg | 21 900 kr |
| Ordinær kvote nettopp tatt, hele fleksen igjen | setter på nytt, som i dag | 6 449 kg | 1 907 kg | 4 182 kg | 38 900 kr |
|  | setter til fleksen er tatt | 3 174 kg | 1 907 kg | 1 064 kg | 34 000 kr |
|  | **setter ikke mer** | 1 298 kg | 1 233 kg | 0 kg | 19 000 kr |
|  | henter med en gang | 1 254 kg | 1 192 kg | 0 kg | 21 900 kr |
| 200 kg igjen av fleksen | setter på nytt, som i dag | 6 182 kg | 200 kg | 5 630 kg | 6 900 kr |
|  | setter til fleksen er tatt | 2 294 kg | 200 kg | 1 962 kg | 5 300 kr |
|  | **setter ikke mer** | 1 298 kg | 200 kg | 1 033 kg | 4 800 kr |
|  | henter med en gang | 1 254 kg | 200 kg | 992 kg | 5 900 kr |

- **Nesten all inndragningen kommer av garn som settes etter at kvoten er tatt.**
- **Slutter skipperen å sette når den ordinære kvoten er tatt, blir ingenting inndratt.** Garnene som står ute da, er større enn man skulle tro: de tar 1 200–1 500 kg av fleksen på 1 907 kg. Fleksen er altså den bufferen planen kaller den. Det koster 12 000–20 000 kr på seks døgn mot å fortsette.
- **Setter han til fleksen er tatt, er det for sent:** 1 100–2 000 kg inndras likevel, fordi garn fortsatt står ute.
- **Når fleksen er tatt, er det nesten ingenting igjen å tjene:** 900–2 100 kr på seks døgn, mot 3 700–4 600 kg mer inndratt.
- Dette er garn på én båt i mars. Årsmålingen er med juksa og svarer ikke på dette.

## Sett hos spillerne og forklart

253 døgn på en uke så ut som hele døgn på sjøen uten fangst. Av 271 slike døgn med et døgn etter seg i planen kom fangsten dagen etter i 218: `plan_day` teller fangsten den dagen båten kommer inn. Det var altså turer over flere døgn, ikke en feil.
