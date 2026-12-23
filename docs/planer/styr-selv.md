# Styr båten selv (plan 22.12.2026)

Status: **S1 er bygd 22.12.2026 (steg 291, Jonas: «Start S1»), flettet samme dag (PR #951) og på testadressen, bare i Admin-appen.** **S2 er bygd og flettet samme dag (steg 292, Jonas: «Start S2», PR #960),** også bare i Admin-appen. Valgene V1–V5 er tatt («Valgene» under). **S3 er bygd 23.12.2026 (steg 294, Jonas: «Start S3»).** **S4 er bygd samme dag (steg 297, Jonas: «Sikkert bra. Start s4»).** Neste er S5 (`docs/planer/start/299.md`), og den venter på klarsignal.

## Hva Jonas ba om

Jonas 22.12.2026: «Jeg driver å skal lage sånn i spillet at spillerne kan kjøre båtene selv og det er svært viktig for meg at dette blir så realistisk som overhodet mulig. Kan du hjelpe meg å legge en plan for dette?» Med det fulgte elleve ønsker (tabellen under) og «du må gjerne skyte inn flere forslag eller meninger».

Fra før gjelder:

- **03.10.2026:** manuell styring ble bygd første gang. Jonas ville ikke at klokka skulle gå saktere mens man styrer, fordi alle spillerne deler den.
- **16.11.2026:** «Jeg vil bare ikke at spillere skal ha mulighet til å manuelt kjøre båten selv.» Den ble skjult for spillerne og finnes bare i Admin-appen.
- **18.11.2026:** «Det ble fjernet før lansering og trenger en re-work før re-lansering» (`docs/BACKLOG.md`). Tilbakemelding #164 ba om det samme og fikk svaret at den kommer. Denne planen er ombyggingen.

## Kort sagt

Fysikken er det minste problemet. Spillet har alt en manøvreringsmodell av samme slag som treningssimulatorene (tre frihetsgrader etter Fossen, `core/16b-dyn.js`). Det som gjør at det ikke føles ekte i dag, er tre andre ting:

1. **Båten går seks ganger så fort som i virkeligheten.** I 2 knop glir hun over 6 meter i sekundet på skjermen. Ingen kan legge til kai i det tempoet.
2. **Gassen har ingen sakte fart.** Ti prosent på spaken gir havsjarken 4,7 knop, nesten halv toppfart.
3. **Kontrollene mangler:** ingen tastatur eller håndkontroll, ingen kurslås, sidepropellene er ikke koblet til hånda, og båten kan ikke kjenne land med baugen, bare med midten.

## Hva som finnes, mot ønskene

Målt i Node mot kjernen 22.12.2026 (`dynInt` og `dynCal`, stille vann der ikke annet står).

| Ønske | I dag | Det som mangler |
|---|---|---|
| Treghet og stopplengde | Finnes. Fra marsjfart til 1 knop i fri: havsjarken 121 m (98 s), kyst21 577 m (7 min), bunntråleren 1 635 m (18 min) | Motoren svarer på null sekunder, så full bakk stopper havsjarken på **én båtlengde**. Med 4 s omstyring blir det 1,9, med 8 s 2,8. Lasten er ikke med: 6,5 t i havsjarken er halve vekta hennes, men hun manøvrerer som tom |
| Ror og hekk som svinger ut | Finnes. Dreiepunktet ligger 0,3–0,8 lengder foran midten. Roret biter dårlig uten fart: kyst21 i 2 knop i fri dreier 9° på 30 s | De tunge båtene driver litt for mye ut i svingen (20–22°, dreiepunktet foran baugen på kyst15). Stemmes mot ekte prøver |
| Bakk og propellvandring | Hekken går til babord på bakk, men bare 1–4° på 20 s med halv bakk | For svakt, og likt for alle båter. Forsinkelsen i omstyringen mangler |
| Baugpropell | Sju båttyper (fra kyst15 og opp) har baug- og hekkpropell, og dreier 12–49° på 30 s på stedet | **De virker bare for autopiloten.** `dynHelm` sender dem ikke videre. De andre kan ikke kjøpe |
| Vind og strøm | Finnes, etter sideflaten til hver båt. 8 m/s tvers flytter havsjarken 14 m på et minutt, 14 m/s 32 m | I seks ganger tempo rekker ingen å rette det opp. Det løses av V1 |
| Krenging, stamp, hekkbølge, baugsprut | Finnes: krenging i sving, oppdrift i ni snitt, planing, slag, kjølvann og sprut etter fart | I seks ganger tempo må sjøen glattes ut, ellers rister båten. I ekte tid møter hun bølgene riktig, uten glatting |
| Dybde og grunnstøting | Finnes: squat, fjell eller sand, lekkasje, skade, vann under kjølen i instrumentet | Varsler i trinn, skraping før hun står, og hele skroget mot land. I dag spør modellen bare om båtens midtpunkt er på land |
| Tastatur | Ingenting | Alt |
| Berøring | Gasspak til høyre i steg på 5 %, joystick til venstre som fjærer tilbake | Telegraf med faste trinn, ror som blir stående, «Midtskips» |
| PS5- og Xbox-kontroller | Ingenting | Alt |
| Autopilot som valg | Autonav finnes og stopper når du tar roret | Kurslås, og en myk overgang begge veier |
| Kollisjon uten å sette seg fast | Kai, brygge og molo dytter tilbake med en femtedel av farten, stille under 1 knop, skade fra 3 | Land stopper henne brått. Andre båter går hun gjennom (Jonas 16.11.2026) |

**Et hull til:** lukker spilleren spillet med hånda på roret, blir båten stående stille på sjøen uten å drive (lest i `05-vessels.js`, minuttsteget hopper over henne; ikke kjørt). Det bryter regelen om at verden går videre. (Rettet i S2: hun driver.)

**Slik er spaken i dag** (jevn fart i knop):

| Båt | 5 % | 10 % | 30 % | 100 % | Halv bakk i 20 s fra stille |
|---|---|---|---|---|---|
| Skiffen | 4,7 | 5,8 | 13,2 | 23,7 | 10,9 akterover |
| Trebåten | 2,6 | 3,4 | 4,9 | 6,9 | 3,9 |
| Havsjarken | 3,5 | 4,7 | 6,6 | 9,8 | 6,5 |
| Kyst21 | 3,9 | 5,4 | 7,9 | 10,9 | 3,4 |
| Bunntråleren | 4,7 | 6,6 | 10,4 | 14,9 | 2,1 |

Spaken er skyvekraft rett fram. På en ekte båt er den turtall, og kraften går med kvadratet av turtallet. Det gir den sakte farten som mangler.

## Forslagene mine utover lista

1. **Tempoet følger farten (V1).** Verdensklokka går som før, likt for alle. Bare *din båts bevegelse* går i ekte tid når hun går sakte, og opp i dagens tempo når hun får fart.
2. **Manøverkamera.** Under 4 knop nær en kai kan kameraet gå høyere og se litt ned, så avstanden til kaia synes. Det er et kamera å velge, ikke hjelp, og bro-visningen er ett trykk unna som før.
3. **Fortøyning i trinn.** Spring først, så for- og akterfortøyning, og båten hales inn med tauene. Slik gjøres det på ekte.
4. **Påhengsmotoren styrer med skyvet.** Skiffen har ikke ror. Hun svinger på stedet med et gasstøt og styrer godt på bakk, men dårlig i fri.
5. **Ekte skippere som fasit.** Flere av spillerne har fisket selv. Tre–fire av dem prøver sin egen båttype på testadressen og sier hva som er feil, før det åpnes for alle.

**Tatt ut etter V2 («Vi trenger ikke med hjelp»):** linja i vannet som viser hvor hun havner, varselet om for høy fart mot kaia, merket for ledig plass, pilen for avdriften, fortøyning på avstand og øvingsløypa. Instrumentene står (fart, kurs, dybde, vind), og dybdevarslene står, fordi Jonas ba om dem selv.

## Regler for alt som bygges

1. **Autonav er like god og like lønnsom.** Å styre selv gir aldri mer fart, fangst eller penger, og ingen må gjøre det. Samme regel som i `mannskapsstyring.md`.
2. **Autonav røres ikke.** Alt nytt ligger rundt hånda (`dynHelm`, `16-helm.js`), ikke i den delen autopiloten bruker. En test sammenligner rutene før og etter.
3. **Verdensklokka røres ikke**, og verden går videre når spillet er lukket.
4. **Ingen kode velger etter båtens navn.** Nye tall er felt i `VESSELS`.
5. **Hun setter seg aldri fast i noe.** Hun kan alltid bakke av der hun kom fra. En hard grunnstøting er unntaket, og der finnes «flytt ut» fra før.
6. **Jevnt på mobil.** Ingen ny tung grafikk. Bildetakten måles før og etter i hver fase som rører 3D.
7. **Skjult for spillerne til alt under «Åpningen» holder.** Fram til da ligger den i Admin-appen, som nå.

## Valgene (Jonas 22.12.2026)

### V1 Tempoet: like fort som i dag i fart, i ekte tid ved kaia
Jonas: «Jeg mener fortsatt at båtene må kunne gå "like fort" som de gjør i dag, men det må gå ant å kontrollere båten til å fra kai på en kontrollert og realistisk måte uansett. Det må jo også være en følelse av å bygge fart, ikke at båten bare skyter fart fremover eller bakover.»

Ingen av A, B og C ga begge deler. Løsningen er en fjerde: **tempoet følger farten hennes.**

- Opp til 4 knop (eller 35 % av toppfarten på de trege båtene) går hun i ekte tid. Mellom der og 80 % av toppfarten glir tempoet opp til dagens seks ganger. Akterover går hun alltid i ekte tid.
- Tempoet øker aldri fortere enn en firedel i sekundet, og motoren bygger turtall. Det er det som gir følelsen av å bygge fart.
- **Lagt til i S2:** i en sving går tempoet ned, så hun høyst svinger rundt 11° i sekundet på skjermen. Uten det kunne ingen holde kursen i full fart.
- Kurslås og Autonav går i verdens tempo som nå.
- **Veien er alltid ekte.** Bare avspillingen går fortere eller saktere, så svingen og stoppveien i meter er de samme i alle tempo.
- Samme regel overalt. Den bryr seg ikke om hvor kaia er, så ingen usynlig grense endrer båten midt i en manøver.

Regnet i Node 22.12.2026 med motor med omstyring, kvadratisk skyv og denne regelen (startverdier):

| Båt | Toppfart på skjermen, i dag og nytt | Fra stille til 90 % av den | Akterover etter 5 s full bakk | Marsjfart til stopp med full bakk |
|---|---|---|---|---|
| Skiffen | 73 m/s | 2 s → 22 s | 58 → 1,7 m/s | 1 → 3 s, 9,8 lengder |
| Trebåten | 21 | 2 → 25 | 18 → 0,4 | 2 → 4 s, 3,7 |
| Havsjarken | 30 | 1 → 24 | 25 → 0,7 | 1 → 3 s, 2,6 |
| Kyst21 | 34 | 4 → 31 | 25 → 0,1 | 4 → 15 s, 4,0 |
| Bunntråleren | 46 | 10 → 46 | 18 → 0 | 8 → 34 s, 3,8 |

Et helt anløp fra marsjfart 400–650 m ute til stille ved kaia tok en skriptet skipper 65 sekunder med havsjarken, rundt halvannet minutt med skiffen og trebåten, 3 minutter med kyst21 og 4–5 med bunntråleren. Med ringnotbåten klarte skriptet det ikke (5 knop i kaia).

Prisen:
- **Sakte langt ute er saktere enn i dag.** I 4 knop på åpent hav går hun en sjettedel så fort på skjermen som nå. Kurslåsen gir dagens tempo.
- **En nødstopp fra marsjfart ser brå ut på småbåtene** (havsjarken 27 m på 3 sekunder). Veien er ekte, men farten inn i den er seks ganger.

### V2 Hjelp: ingen
Jonas: «Vi trenger ikke med hjelp.» Én måte å styre på, den ekte, og ingen innstilling for det. Hun kan fortøyes først når hun ligger inntil (skutesida innen 2 m og under en halv knop, startverdi), ikke fra 120 m som i dag. Autonav, «Kjør til kai» og kurslåsen er valg og ikke hjelp; dem ba Jonas om å beholde.

### V3 Baugpropell: noen har den, andre kan kjøpe
Jonas: «Ja, noen båter har det fra før, andre skal kunne oppgradere til det, litt avhengig av om det er realistisk at den båten kan ha en baugthruster.»

| | Båter | Hvorfor |
|---|---|---|
| **Har den fra før** (baug og hekk) | kyst15, kyst21, autoliner, snøkrabbe, bunntråler, ringnot38, pelagisk | som i dag |
| **Kan kjøpe** (bare baug) | plastsnekka 26 fot, plastsjarken 31 fot, havsjarken, begge hurtigsjarkene, sjarken på 36 fot, og juksebåten og garnsjarken når de kommer | Tunnelpropeller på 125 mm selges til båter på 20–28 fot. Skroget må ha plass til tunnelen under vann, motor og batteri |
| **Kan ikke** | skiffen, trebåten, teinekatamaranen | Skiffen er en åpen båt med påhengsmotor og grunn baug. Trebåten har 8 hk og ikke noe eget strømanlegg å drive den med. Katamaranen har to motorer langt fra hverandre og svinger på dem |

Snekka sto som nei i første utkast. Hun er i plast, 26 fot og stikker 1,2 m, så det går. At trebåten ikke kan, er min vurdering, ikke en kilde.

### V4 Andre båter: alle dytter
Jonas: «B». Det snur valget fra 16.11.2026 (`SJV.ghost`) når spilleren styrer selv.

- **Dyttet må være mykt.** Slås dagens støt bare på igjen, skyver en kystbåt på 21 m i 8 knop havsjarken foran seg i 25 m/s på skjermen og flytter henne 109 m før hun ligger stille, fordi kystbåten går i seks ganger tempo. Med et dytt på høyst 3 m/s ble hun flyttet 34 m, i 2 knop på det meste, og var fri etter ett sekund (regnet i Node med havsjarken og kyst21; tolv møter ga 6–34 m).
- Uten skade og uten slep, som bestemt 16.11.2026 (`SJV.harm` står av), og aldri fast: hun glir av den andre.
- **Bare når spilleren styrer selv eller har kurslås.** På Autonav og med spillet lukket går hun gjennom som nå, fordi ingen står ved roret og kan vike. Det er min tolkning av valget.
- Andre spilleres båter: samme myke dytt på din egen båt. Du kan ikke flytte en annens båt som ligger fortøyd.

### V5 Sette bruk selv: ja, etter åpningen
Jonas: «Ja etter at styringen er åpen. Jeg tenker faktisk kanskje at man skal kunne spille i first-person på et tidspunkt om man ønsker det.»

**Førsteperson er kommet et stykke:** bro-visningen finnes på alle båter (kameraknappen, `cam.helm` i `view3d/24-cinema.js`), med øyet der hodet til den som styrer er, og styrhusene er prøvd innenfra (`brotest`). Det som mangler, er hender på rattet, ekte instrumenter i konsollen og å gå på dekk. Om den gamle styringen virker derfra, er ikke prøvd. Se S11. Kontrollene i S3 lages så de virker fra broa fra dag én.

## Fasene

Hver fase er én økt. S1–S3 gir noe du kan prøve på nettbrettet. **Der stopper vi, og du sier om følelsen er riktig, før S4–S7 bygges.**

### S1 Maskinen, spaken og fasiten (bygd 22.12.2026, steg 291)
Bygd i `core/16-helm.js`, `dynInt` og `dynHelm` (`core/16b-dyn.js`), med `tests/unit/styrselv.test.mjs`. Slik virker det: «Maskinen mellom spaken og propellen» under 5.22 i `docs/systemer/fysikk-og-styring.md`.

- Spaken er turtall, motoren bygger det opp over noen sekunder, og omstyringen går gjennom fri. Stående propell bremser i fri og skygger for roret.
- Lasten er med i treghet, sving og stopp.
- Propellvandringen er 12 % av skyvet på bakk (påhengsmotoren 4 %). Dreieretningen er feltet `prop` i `VESSELS`; ingen båt har det satt, så alle er høyredreide (`core/02-species-gear.js` er i PR #932).
- Påhengsmotoren styrer med skyvet, og sidepropellene tar imot hånda. Knappene kommer i S3.
- Autonav er uendret til siste bit.

### S2 Tempoet etter farten (V1)
- Båtens eget tempo (`boatRate`, 1–6 etter farten) i stedet for klokkas (`simRate`) overalt der *båtens* bevegelse leses: modellen, 3D-båten, sjøen rundt skroget, kjølvannet, vikeplikten, og farten andre spillere får tilsendt. Diesel og nautiske mil følger båtens tid.
- Overgangen til og fra Autonav og kurslås går over noen sekunder, uten rykk.
- **Lukker du spillet,** går motoren i fri og båten driver etter reglene som finnes. Mannskapet holder henne unna land når noen er våkne. Skjules fanen, går roret midtskips og gassen i fri med en gang.
- Filer: `core/16b-dyn.js`, `core/16-helm.js`, `core/05e-sjovei.js`, `view3d/16-motion.js`, `view3d/14-sea.js`, `view3d/24-cinema.js`, `ui/10h-world.js`.
- **Ferdig når:** toppfarten på skjermen er den samme for hånd som med Autonav for alle båttypene; under grensa i V1 (4 knop, lavere på de trege båtene) går hun i ekte tid; havsjarken bruker 20–30 sekunder fra stille til full fart, og ingen båt øker farten på skjermen med mer enn 6 m/s i sekundet; stoppveien i meter er den samme i alle tempo; verdensklokka går likt; en annen spiller ser henne der hun er; en lukket økt for hånd ender med at hun driver.

### S3 Kontrollene (bygd 23.12.2026, steg 294)
Slik virker det: «Kontrollene» under 5.22 i `docs/systemer/fysikk-og-styring.md`. Vibrasjon i kontrolleren kommer med S6.

- **Telegrafen:** Full, Halv, Sakte og Meget sakte forover, Stopp, Meget sakte, Sakte, Halv og Full akterover. «Meget sakte» er lagt til dine trinn, fordi det er den man legger til kai med.
- **Berøring:** telegrafen til høyre, roret til venstre som blir stående der du slipper, og «Midtskips». Knapper for sidepropellene når båten har dem. Minst 48 px, i begge formater, uten å dekke skuffen, VHF-en eller kartet, og de samme i bro-visningen.
- **Tastatur:** W/S og pil opp/ned ett trinn, A/D og pilene roret, X midtskips, mellomrom stopp, Q/E baugpropell, F fortøy, R kurslås. Aldri mens et tekstfelt er i bruk.
- **PS5 og Xbox:** gass i trinn på RT/LT (R2/L2), roret på venstre stikke, kamera på høyre, sidepropeller på LB/RB (L1/R1), midtskips, fortøy, horn og kurslås på knappene. Tegnene på skjermen følger kontrolleren.
- **Kurslås:** hold kursen, og juster den med 1 og 10 grader. Et varsel om land eller grunne slår den av.
- Filer: `ui/10d-helm.js`, ny `ui/10z-kontroll.js`, `src/index.html`, `styles.css`. Tester: `helmtest.py`, ny test med en etterlignet kontroller.
- **Ferdig når:** alle tre styremåtene gir samme bevegelse i en test, også fra broa; skjermbildene i 800×1280 og 1280×800 er sett; **Jonas har prøvd på nettbrettet og på PC.**

### S4 Grunn, kai og andre båter (V4) (bygd 23.12.2026, steg 297)
Slik virker det: «Grunn, kai og andre båter» under 5.22 i `docs/systemer/fysikk-og-styring.md`.

- **Hele skroget mot land,** de samme sju punktene som mot kaia. Under 2 knop glir hun langs og kan alltid bakke av.
- **Tre trinn på grunna:** varsel når vannet under kjølen minker (tall, farge og lyd), så skraping med fartstap og skrammer, så grunnstøting i fart. Ekkoloddet teller ned mot null.
- **Alle båter dytter mykt** når spilleren styrer selv, både de som ligger stille og de i fart, uten skade (V4). Kaia har fendere og friksjon som før.
- Filer: `core/16b-dyn.js`, `core/05e-sjovei.js`, `core/16c-hull.js`, `ui/04-panels-instruments.js`. Stikkprøver i minst tre havner sør, midt og nord.
- **Ferdig når:** 500 tilfeldige påkjørsler i land, kai og båt ender alle med at hun kommer løs på egen motor; ingen båt i fart flytter henne fortere enn 3 knop; med Autonav går hun gjennom kystens båter som før; ingen skade under 1 knop; varselet kommer minst 10 sekunder før hun tar grunn i Sakte.

### S5 Legge til
- Fortøyning i trinn når hun ligger inntil, og manøverkameraet som valg. Ingen linje, merker eller fartsvarsel (V2).
- «Kjør til kai» gir roret til Autonav når som helst.
- Filer: `core/16-helm.js`, `ui/10d-helm.js`, `ui/10c-dock.js`, `view3d/15-env-mooring.js`, `view3d/23-camera-frame.js`.
- **Ferdig når:** en skriptet skipper legger til med skiffen, havsjarken, kyst21 og ringnotbåten i stille og i 10 m/s sidevind; hun kan ikke fortøyes fra avstand.

### S6 Følelsen
- Motorlyden følger turtallet og ikke farten, med dunket når den kobles inn, sidepropellens dur og propellvannet mot kaia. Vibrasjon ved støt og skraping der enheten har det.
- Krenging, stamp, kjølvann og sprut sjekkes i ekte tid og stemmes, med høyst to forsøk per bevegelse.
- Filer: `ui/10e-sound.js`, `view3d/16-motion.js`, `view3d/14-sea.js`. Klipp av bevegelsen til Gemini med ja/nei-spørsmål.

### S7 Åpningen
- Siden i håndboka om kontrollene, patchnotatet og måling i admin: hvor mange som tar roret, hvor mange som legger til, og hvor mange som gir opp.
- Ekte skippere prøver på testadressen først. Etterpå åpnes det for alle, med Autonav som standard og en tydelig «Styr selv».
- **Ferdig når:** alt over holder, skipperne har prøvd og innvendingene er rettet, bildetakten er målt, og Jonas har sagt ja.

### S8 Baugpropell på verftet (V3)
- Oppgradering ved siden av motor og propell, med pris i spillpenger, gjennom `buyGate`, for båtene i tabellen under V3. Hvem som kan, er et felt i `VESSELS`. Autonav bruker den også.

### S9 Sett bruket selv (V5)
- «Kast blåsa», kjør, og redskapet går ut etter båten så lenge farten er riktig. Lina ligger der du kjørte. Egen plan før den bygges.

### S10 Noe å komme tilbake til
- Hver tillegging får en linje i dagboka (fart mot kaia, vinkel, vind), egne rekorder og merker, og en ukentlig havn med toppliste. Ingen penger for det, så ingen må.

### S11 Førsteperson
- Styre, sette bruk og legge til fra broa: hender på ratt og telegraf, instrumentene i konsollen viser de ekte tallene, og et valg i innstillingene om å starte der. Så dekket, når S9 er bygd.
- **Må avgjøres da:** regelen fra 06.10.2026 sier bare utsiden av båtene, ingen innredning. Førsteperson trenger en konsoll som tåler å ses på nært hold. Egen plan før den bygges, med måling på en vanlig telefon.

## Fasiten (lest 22.12.2026)

Ekte prøver av fiskefartøy. L er lengden mellom perpendikulærene, satt til 0,92 av hele lengden på våre båter (mitt anslag).

| Fartøy | Framløp | Taktisk diameter | Full bakk fra full fart |
|---|---|---|---|
| Hekktråler 64,5 m | 2,43 L | 2,91 L | 4,6 L, 300 m, 60 s fra 16,1 kn |
| Hekktråler 63 m | 2,17 | 2,68 | 7,0 L |
| Hekktråler 85 m | 2,50 | 2,88 | 10,1 L |
| Ringnotbåt 72,5 m | 3,51–3,55 | 3,16–3,34 | 13,8 L, 1 007 m, 195 s fra 17,1 kn |
| Blekksprutbåt 64 m | 2,30–3,15 | 3,30–3,44 | 6,2 L, 402 m, 113 s fra 11,8 kn |
| Modell av båt på 27,5 m | 3,60–3,75 | 2,58–2,80 | – |
| Modell, 33,7 m | 2,96–3,08 | 2,64–2,73 | – |
| Modell, 26,9 m | 3,01–3,23 | 2,49–2,61 | – |
| Modell, 26,2 m, svært bred, klaffror | 2,75–2,81 | 1,59–1,84 | – |

Sikksakk: første utslag 3,5–13,4° på 10° og 11–25° på 20°. De fem øverste er målt i full skala, de fire nederste er modellforsøk lest av figur 14 i studien.

**Modellen vår for hånd** (`styrselv.test.mjs` skriver tallene):

| Båt | Framløp | Taktisk diameter | Full bakk fra full fart |
|---|---|---|---|
| Havsjarken | 2,9 L | 3,0 L | 2,9 L, 11 s |
| Kyst21 | 3,0 | 3,0 | 4,7 L, 32 s |
| Bunntråleren | 2,8 | 3,0 | 5,2 L, 75 s |
| Pelagisk | 2,9 | 3,1 | 10,9 L, 181 s |
| Ringnot38 | 3,4 | 3,8 | 13,5 L, 149 s |

- Svingen er stemt mot fasiten. **Stoppene og sikksakken er ikke stemt:** de er modellens egne svar, og treffer. Sikksakken gir 3,7–5,4° og 10–15°, i den nedre delen av det målte (ringnot38 ligger så vidt under, med 10,1° mot 11,0°). Bunntråleren bruker 75 s på å stoppe mot 60 s på den som er målt.
- Med fullt rom blir svingen 16–54 % romsligere (ringnot38 4,7 av hele lengden) og stoppen 18–47 % lengre. Ringnot38 med fullt rom bruker da 14,8 lengder fra marsjfart, rett under grensa i «Ferdig når».
- Ringnot38 er litt romsligere enn den romsligste i tabellen. Hun har lite motor for vekta.
- Skiffen og hurtigsjarken planer og beholder svingen de hadde (6 lengder). For dem fant jeg ingen prøver.
- **Under 26 m finnes det ingen prøver i kildene.** Sjarkene er regnet med de samme formlene. Der avgjør de ekte skipperne i S7.

## Rekkefølge og hva som er i veien

- **I full fart var hun for kvikk for en hånd** (målt i steg 291). Løst i S2 med tempoet i sving: en rormann som ser hvert halve sekund, holder kursen innen 5° på alle båttypene (før: 62°). Ser han bare hvert 0,75 sekund, holder han den innen 8°. Om det føles riktig, avgjør Jonas og skipperne med kontrollene fra S3.
- **I halv fart går hun saktere på skjermen enn andre båter i samme fart** (V1): havsjarken i 5 knop går i 2,3 ganger ekte tid, ferja i seks. Hun tar igjen de andre først i full fart.
- **S2 rører kallene i `16b-dyn.js`,** de samme som steg 143 (Autonav langs banen). Koden derfra er på arbeidsgrenen siden 22.12.2026 (PR #800), og ingen økt eide filene da.
- **De tre nye båtene i PR #932** trenger ingen nye felter for S1. Katamaranen har to motorer, og det regner ikke modellen med ennå.
- **S3 trenger `styles.css`** etter PR #934 (Romjulskampen).
- **S9 venter på snurrevaden** (steg 279), som eier `core/10-gear.js`.

## Det som er usikkert

- **Småbåtene har ingen fasit** («Fasiten» over): kildene starter på 26 m.
- **Omstyringstida** er vår: fra full forover til halvt turtall bakover 5 s på havsjarken, 9 på 30 m, 14 på 60 m. Kilden har 10 s for en taubåt. Stoppetida til tråleren (75 s mot 60 målt) sier at den ikke er for kort.
- **Propellvandringen:** kildene spriker, fra 5–10 % av akterkraften til 10–14 % av skyvet. Hånda har 12 %, Autonav 7.
- **Roret kan høyst snu 40 % av skyvet til siden.** Det er vårt tall. Uten et tak ga de tunge båtene mer sidekraft enn hele skyvet.
- **Kystens egne båter går i verdens tempo.** Går du sakte, passerer rutebåten deg like fort som den gjør i dag når du ligger stille, og med V4 kan den dytte deg. De viker etter sjøveisreglene som før. Målt i S4 på en som ligger i ro i havna: 0,05 ganger i timen i Måløy, 0,06 i Båtsfjord, aldri i Egersund, Ålesund og Svolvær. Andre spillere er ikke med i det tallet.
- **Tallene for tempoet** er regnet med mine startverdier for motoren, og er ikke sett på skjermen. Følelsen avgjør Jonas etter S3.
- **Havnene regnes som mudret** innen 600 m fra havnepunktet, så grunne merkes bare utenfor. Inne i havna er det land, kai og båter som stopper henne.
- **iPhone:** kontrolleren skal virke i Safari, men vibrasjonen gjør det ikke. Ingen her kan prøve på iPhone.
- **Hvor mange som vil styre selv,** er ikke målt. Jeg fant én tilbakemelding (#164) i backloggen og har ikke talt resten. S7 måler det.

## Hva planen ikke gjør

- Endrer ikke verdensklokka, Autonav, dieselprisen eller fangsten.
- Ingen kjøp for ekte penger.
- Ingen menyer med håndkontroller. Den styrer båten, kameraet, hornet og fortøyningen; resten tas med mus eller finger.
- Ingen kantring, og ingen skade på andre spilleres båter.
- Ingen slep av andre for hånd, og ingen bruk av trål for hånd.

## Kilder

- Modellen og målingene fra før: `docs/systemer/fysikk-og-styring.md` (5.22, 5.58–5.62), sidepropellene: `docs/planer/thrustere.md`.
- Ekte prøver med fiskefartøy (lest hele 22.12.2026): tabell 3, 5 og 9 i https://www.mdpi.com/2077-1312/13/12/2256, avsnitt 3.2 i https://doi.org/10.3390/jmse14171580, og tabell 1 og 3 og figur 14 i Yoshimura og Ma 2003, https://hdl.handle.net/2115/757. Fartstapet i svingen (0,63 av massen) er snittet av de seks skrogene i den siste.
- Propellvandring: https://cultofsea.com/ship-handling/transverse-thrust og https://www.marineinsight.com/transverse-thrust-in-ships/ (lest i søketreff, ikke hele).
- Dreiepunktet flytter seg akterover på bakk: https://man.fas.org/dod-101/navy/docs/swos/cmd/ms/Ms4-1/tsld013.htm (US Navy, lest i søketreff).
- Kontrollere i nettleseren: https://caniuse.com/gamepad og https://caniuse.com/mdn-api_gamepad_vibrationactuator.
- Baugpropell på småbåter: 125 mm tunnel til 20–28 fot (Side-Power SE30, https://www.fisheriessupply.com/side-power-se30-12v-single-prop-thruster-2-0-hp-motor-66-lb-thrust/se30-125s, lest i søketreff), tunnelens topp minst en halv diameter under vannlinja (https://www.fisheriessupply.com/side-power-steel-bow-thruster-tunnels/sm13021, lest i søketreff). Forbildet til juksebåten på 10,65 m har sidepropeller for og akter (`docs/skipsmodeller/juksebat-grunnlag.md` i PR #932).
- IMO MSC.137(76): krasjstopp innen 15 lengder. Gjelder skip fra 100 m, brukt her som yttergrense.

## Status

- 22.12.2026: planen skrevet, med V1–V5 som spørsmål.
- 22.12.2026: Jonas svarte. V1 løst med tempo etter fart, V2 uten hjelp, V3 med kjøp der det er realistisk, V4 B, V5 etter åpningen, og førsteperson lagt til som S11. Venter på klarsignal til S1.
- 22.12.2026: S1 bygd (steg 291) etter «Start S1». Fasiten lest og ført inn, svingen stemt mot den. Ikke sett på skjerm av Jonas: kontrollene er de gamle til S3, og tempoet er seks ganger til S2.
- 22.12.2026: S1 flettet (PR #951, `452ec1802`, testversjon `549df706bd71`). Codex sa nei to ganger. Det første funnet (sidepropellene ble lagret) er rettet. Det andre godtok Jonas uten endring: `S.helm.thr` lagres, og tallet betyr nå turtall, ikke skyv.
- 22.12.2026: S2 bygd (steg 292) etter «Start S2». Havsjarken bruker 24 s til full fart på skjermen, og ingen båt øker med mer enn 5,1 m/s på et sekund (før 36,6). To ting kom til underveis: tempoet går ned i en hard sving, og fanen som skjules, setter motoren i fri. Ikke sett på skjerm av Jonas.
- 22.12.2026: S2 flettet (PR #960, `ca0d39e94`, testversjon `5cdce42a5dd8`). Codex fant én feil i første runde: de andre spillerne fikk for sjelden beskjed mens tempoet steg (opptil 110 m feil for havsjarken, nå 11). Rettet, og ja i andre runde. S3 er steg 294, og venter på at PR #934 (`styles.css`) er flettet.
- 23.12.2026: S3 flettet (PR #973, `b95a1cb6a`). Jonas: «Sikkert bra. Start s4».
- 23.12.2026: S4 bygd (steg 297). 500 påkjørsler uten at hun satt fast, dyttet under 3 knop, og varselet minst 13 sekunder før i fem havner. To ting kom til underveis: store skip satt fast på flate grunner og ved kaiplassene (bunnen holder nå bare igjen den veien hun kom fra), og de gamle støtene virker fortsatt når bryteren deres slås på. Ikke sett på nettbrettet av Jonas.
