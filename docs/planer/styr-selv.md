# Styr båten selv (plan 22.12.2026)

Status: **venter på valgene V1–V5 og klarsignal fra Jonas. Ingenting er bygd.** Stegene får nummer i køen når klarsignalet kommer.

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
3. **Kontrollene og hjelpen rundt mangler:** ingen tastatur eller håndkontroll, ingen kurslås, sidepropellene er ikke koblet til hånda, og båten kan ikke kjenne land med baugen, bare med midten.

## Hva som finnes, mot ønskene

Målt i Node mot kjernen 22.12.2026 (`dynInt` og `dynCal`, stille vann der ikke annet står).

| Ønske | I dag | Det som mangler |
|---|---|---|
| Treghet og stopplengde | Finnes. Fra marsjfart til 1 knop i fri: havsjarken 121 m (98 s), kyst21 577 m (7 min), bunntråleren 1 635 m (18 min) | Motoren svarer på null sekunder, så full bakk stopper havsjarken på **én båtlengde**. Med 4 s omstyring blir det 1,9, med 8 s 2,8. Lasten er ikke med: 6,5 t i havsjarken er halve vekta hennes, men hun manøvrerer som tom |
| Ror og hekk som svinger ut | Finnes. Dreiepunktet ligger 0,3–0,8 lengder foran midten. Roret biter dårlig uten fart: kyst21 i 2 knop i fri dreier 9° på 30 s | De tunge båtene driver litt for mye ut i svingen (20–22°, dreiepunktet foran baugen på kyst15). Stemmes mot ekte prøver |
| Bakk og propellvandring | Hekken går til babord på bakk, men bare 1–4° på 20 s med halv bakk | For svakt, og likt for alle båter. Forsinkelsen i omstyringen mangler |
| Baugpropell | Sju båttyper (fra kyst15 og opp) har baug- og hekkpropell, og dreier 12–49° på 30 s på stedet | **De virker bare for autopiloten.** `dynHelm` sender dem ikke videre. Småbåtene kan ikke kjøpe |
| Vind og strøm | Finnes, etter sideflaten til hver båt. 8 m/s tvers flytter havsjarken 14 m på et minutt, 14 m/s 32 m | Spilleren ser ikke hvor vinden setter henne |
| Krenging, stamp, hekkbølge, baugsprut | Finnes: krenging i sving, oppdrift i ni snitt, planing, slag, kjølvann og sprut etter fart | I seks ganger tempo må sjøen glattes ut, ellers rister båten. I ekte tid møter hun bølgene riktig, uten glatting |
| Dybde og grunnstøting | Finnes: squat, fjell eller sand, lekkasje, skade, vann under kjølen i instrumentet | Varsler i trinn, skraping før hun står, og hele skroget mot land. I dag spør modellen bare om båtens midtpunkt er på land |
| Tastatur | Ingenting | Alt |
| Berøring | Gasspak til høyre i steg på 5 %, joystick til venstre som fjærer tilbake | Telegraf med faste trinn, ror som blir stående, «Midtskips» |
| PS5- og Xbox-kontroller | Ingenting | Alt |
| Autopilot som valg | Autonav finnes og stopper når du tar roret | Kurslås, og en myk overgang begge veier |
| Kollisjon uten å sette seg fast | Kai, brygge og molo dytter tilbake med en femtedel av farten, stille under 1 knop, skade fra 3 | Land stopper henne brått. Andre båter går hun gjennom (Jonas 16.11.2026) |

**Et hull til:** lukker spilleren spillet med hånda på roret, blir båten stående stille på sjøen uten å drive (lest i `05-vessels.js`, minuttsteget hopper over henne; ikke kjørt). Det bryter regelen om at verden går videre.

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

1. **Ekte tid ved roret (V1).** Verdensklokka går som før, seks ganger, likt for alle. Bare *din båts bevegelse* går i ekte tid mens du styrer. Ingen andre merker det, og regelen om én klokke står. Dette er det som betyr mest.
2. **Linja som viser hvor hun havner.** En svak, buet strek i vannet viser hvor båten er om 10, 20 og 30 sekunder med gassen og roret som nå. Ekte skip har det på kartskjermen (predictor). Den lærer bort treghet bedre enn noen tekst, og den er spesielt viktig på en liten skjerm.
3. **Manøverkamera.** Under 4 knop nær en kai går kameraet høyere og ser litt ned, så avstanden til kaia synes. Et trykk gir styrhuset som før.
4. **Fortøyning i trinn.** Spring først, så for- og akterfortøyning, og båten hales inn med tauene. Slik gjøres det på ekte, og det tilgir den siste meteren.
5. **Påhengsmotoren styrer med skyvet.** Skiffen har ikke ror. Hun svinger på stedet med et gasstøt og styrer godt på bakk, men dårlig i fri.
6. **Ekte skippere som fasit.** Flere av spillerne har fisket selv. Tre–fire av dem prøver sin egen båttype på testadressen og sier hva som er feil, før det åpnes for alle. Jeg kan regne, men ikke kjenne etter.
7. **Øvingsløype.** Fem korte øvelser ved hjemmekaia: fra kai, stopp ved blåsa, sving i trangt farvann, bakk rett, legg til i sidevind.

## Regler for alt som bygges

1. **Autonav er like god og like lønnsom.** Å styre selv gir aldri mer fart, fangst eller penger, og ingen må gjøre det. Samme regel som i `mannskapsstyring.md`.
2. **Autonav røres ikke.** Alt nytt ligger rundt hånda (`dynHelm`, `16-helm.js`), ikke i den delen autopiloten bruker. En test sammenligner rutene før og etter.
3. **Verdensklokka røres ikke**, og verden går videre når spillet er lukket.
4. **Ingen kode velger etter båtens navn.** Nye tall er felt i `VESSELS`.
5. **Hun setter seg aldri fast i noe.** Hun kan alltid bakke av der hun kom fra. En hard grunnstøting er unntaket, og der finnes «flytt ut» fra før.
6. **Jevnt på mobil.** Ingen ny tung grafikk. Bildetakten måles før og etter i hver fase som rører 3D.
7. **Skjult for spillerne til alt under «Åpningen» holder.** Fram til da ligger den i Admin-appen, som nå.

## Valgene

**V1. Hvor fort går båten når du styrer selv?**
- **A (anbefalt): ekte tid med hånda på roret, verdens tempo med kurslås og Autonav.** En regel alle forstår, og det eneste som gir ekte treghet, bølger og tillegging. Prisen er at en tillegging på 400 m i 3 knop tar rundt 4 ekte minutter, altså 26 spillminutter mot rundt 4 med Autonav.
- B: glidende, ekte tid nær land og opp mot seks ganger på åpent hav. Kortere turer for hånd, men båten oppfører seg ulikt fra sted til sted.
- C: seks ganger overalt, som i dag. Da blir tillegging for hånd aldri realistisk.

**V2. Hvor mye hjelp får spilleren?**
- **A (anbefalt): «Med hjelp» som standard og «Ekte» som valg i innstillingene.** Samme fysikk i begge. Hjelpen er linja i vannet, varsler når farten er for høy mot kaia, og fortøyning fra 25 m. «Ekte» har ingen linje, og fortøyning først når hun ligger inntil.
- B: bare «Ekte». Mange på mobil gir opp.
- C: bare «Med hjelp».

**V3. Baugpropell å kjøpe?** 18.11.2026 valgte du at den følger båttypen og ikke kjøpes. Nå foreslår du den som oppgradering.
- **A (anbefalt): begge deler.** Båtene fra 15 m har den som før. Plastsjarken, havsjarken, hurtigsjarkene og breisjarken kan kjøpe baugpropell på verftet for spillpenger. Skiffen, trebåten og snekka får den ikke.
- B: som i dag, ingen kjøp.
- C: ingen har den før den er kjøpt, heller ikke de store. Det tar noe fra spillere som alt eier dem, og Autonav bruker den.

**V4. Hva skjer mot andre båter?** 16.11.2026 bestemte du at båten går gjennom kystens egne båter, så ingen blir påkjørt og må slepes.
- **A (anbefalt): båter som ligger stille, gir et mykt dytt og et dunk, uten skade. Båter i fart går hun gjennom som nå.** De går i verdens tempo og ville truffet deg uten at du rakk å vike.
- B: alle båter dytter.
- C: som i dag, gjennom alle.

**V5. Sette bruk for hånd** (kjøre lina, garna eller teinelenka ut selv)?
- **A (anbefalt): ja, som egen fase etter at styringen er åpnet.** Det rører redskapet, reglene og fangsten, og bør ikke forsinke resten.
- B: med fra første dag.
- C: nei, bare sette ut som nå.

## Fasene

Hver fase er én økt. S1–S3 gir noe du kan prøve på nettbrettet. **Der stopper vi, og du sier om følelsen er riktig, før S4–S7 bygges.**

### S1 Maskinen, spaken og fasiten
- **Fasiten først:** ekte prøver av fiskefartøy (svingsirkel, stoppvei, omstyring) hentes og skrives i denne fila. Modellen måles mot dem, båt for båt.
- **Motoren mellom spaken og propellen:** turtall som bygger seg opp, kobling gjennom fri, og omstyring etter båtens størrelse. Kraften går med kvadratet av turtallet. Stående propell bremser i fri.
- **Lasten veier med** i treghet, sving og stopp.
- **Propellvandringen** opp til det kildene sier, med propellens dreieretning som felt per båt.
- **Påhengsmotoren** som skyv i stedet for ror. **Sidepropellene** kobles til hånda.
- Filer: `core/16b-dyn.js` (bare `dynHelm` og nye hjelpefunksjoner), `core/16-helm.js`, `core/02-species-gear.js` (felt). Test: ny `tests/unit/styrselv.test.mjs`.
- **Ferdig når:** havsjarken holder under 2,5 knop på laveste trinn; full bakk fra marsjfart stopper henne på 2–4 lengder (startverdi til fasiten er inne); ingen båt over 30 m bruker mer enn 15 lengder; full last gir målbart lengre stopp; Autonavs ruter er uendret.

### S2 Ekte tid ved roret (V1)
- Båtens eget tempo (`boatRate`) i stedet for klokkas (`simRate`) overalt der *båtens* bevegelse leses: modellen, 3D-båten, sjøen rundt skroget, kjølvannet, vikeplikten, og farten andre spillere får tilsendt. Diesel og nautiske mil følger båtens tid.
- Overgangen fra Autonav og tilbake går over 3–4 sekunder, uten rykk.
- **Lukker du spillet,** går motoren i fri og båten driver etter reglene som finnes. Mannskapet holder henne unna land når noen er våkne. Skjules fanen, går roret midtskips og gassen i fri med en gang.
- Filer: `core/16b-dyn.js`, `core/16-helm.js`, `core/05-vessels.js`, `core/05e-sjovei.js`, `view3d/16-motion.js`, `view3d/14-sea.js`, `view3d/24-cinema.js`, `ui/10h-world.js`.
- **Ferdig når:** 6 knop er 3,1 m/s på skjermen for hånd og 18,5 med Autonav; verdensklokka går likt i begge; en annen spiller ser henne der hun er; en lukket økt for hånd ender med at hun driver.

### S3 Kontrollene
- **Telegrafen:** Full, Halv, Sakte og Meget sakte forover, Stopp, Meget sakte, Sakte, Halv og Full akterover. «Meget sakte» er lagt til dine trinn, fordi det er den man legger til kai med.
- **Berøring:** telegrafen til høyre, roret til venstre som blir stående der du slipper, og «Midtskips». Knapper for sidepropellene når båten har dem. Minst 48 px, i begge formater, uten å dekke skuffen, VHF-en eller kartet.
- **Tastatur:** W/S og pil opp/ned ett trinn, A/D og pilene roret, X midtskips, mellomrom stopp, Q/E baugpropell, F fortøy, R kurslås. Aldri mens et tekstfelt er i bruk.
- **PS5 og Xbox:** gass i trinn på RT/LT (R2/L2), roret på venstre stikke, kamera på høyre, sidepropeller på LB/RB (L1/R1), midtskips, fortøy, horn og kurslås på knappene. Tegnene på skjermen følger kontrolleren.
- **Kurslås:** hold kursen, og juster den med 1 og 10 grader. Et varsel om land eller grunne slår den av.
- Filer: `ui/10d-helm.js`, ny `ui/10z-kontroll.js`, `src/index.html`, `styles.css`. Tester: `helmtest.py`, ny test med en etterlignet kontroller.
- **Ferdig når:** alle tre styremåtene gir samme bevegelse i en test; skjermbildene i 800×1280 og 1280×800 er sett; **Jonas har prøvd på nettbrettet og på PC.**

### S4 Grunn, kai og andre båter (V4)
- **Hele skroget mot land,** de samme sju punktene som mot kaia. Under 2 knop glir hun langs og kan alltid bakke av.
- **Tre trinn på grunna:** varsel når vannet under kjølen minker (tall, farge og lyd), så skraping med fartstap og skrammer, så grunnstøting i fart. Ekkoloddet teller ned mot null.
- **Båter som ligger stille,** gir et mykt dytt. Kaia har fendere og friksjon som før.
- Filer: `core/16b-dyn.js`, `core/05e-sjovei.js`, `core/16c-hull.js`, `ui/04-panels-instruments.js`. Stikkprøver i minst tre havner sør, midt og nord.
- **Ferdig når:** 500 tilfeldige påkjørsler i land, kai og båt ender alle med at hun kommer løs på egen motor; ingen skade under 1 knop; varselet kommer minst 10 sekunder før hun tar grunn i Sakte.

### S5 Legge til (V2)
- Linja i vannet, manøverkameraet, vindpil med avdriften, og fortøyning i trinn. Fri plass ved kaia merkes i vannet.
- «Legg til for meg» gir roret til Autonav når som helst.
- Filer: `core/16-helm.js`, `ui/10d-helm.js`, `ui/10c-dock.js`, `view3d/15-env-mooring.js`, `view3d/23-camera-frame.js`.
- **Ferdig når:** en skriptet skipper legger til med skiffen, havsjarken, kyst21 og ringnotbåten i stille og i 10 m/s sidevind; linja treffer innen en halv båtlengde etter 20 sekunder.

### S6 Følelsen
- Motorlyden følger turtallet og ikke farten, med dunket når den kobles inn, sidepropellens dur og propellvannet mot kaia. Vibrasjon ved støt og skraping der enheten har det.
- Krenging, stamp, kjølvann og sprut sjekkes i ekte tid og stemmes, med høyst to forsøk per bevegelse.
- Filer: `ui/10e-sound.js`, `view3d/16-motion.js`, `view3d/14-sea.js`. Klipp av bevegelsen til Gemini med ja/nei-spørsmål.

### S7 Åpningen
- Øvingsløypa, siden i håndboka, patchnotatet og måling i admin: hvor mange som tar roret, hvor mange som legger til, og hvor mange som gir opp.
- Ekte skippere prøver på testadressen først. Etterpå åpnes det for alle, med Autonav som standard og en tydelig «Styr selv».
- **Ferdig når:** alt over holder, skipperne har prøvd og innvendingene er rettet, bildetakten er målt, og Jonas har sagt ja.

### S8 Baugpropell på verftet (V3)
- Oppgradering ved siden av motor og propell, med pris i spillpenger, gjennom `buyGate`. Autonav bruker den også.

### S9 Sett bruket selv (V5)
- «Kast blåsa», kjør, og redskapet går ut etter båten så lenge farten er riktig. Lina ligger der du kjørte. Egen plan før den bygges.

### S10 Noe å komme tilbake til
- Hver tillegging får en linje i dagboka (fart mot kaia, vinkel, vind), egne rekorder og merker, og en ukentlig havn med toppliste. Ingen penger for det, så ingen må.

## Rekkefølge og hva som er i veien

- **S1 og S2 rører `16b-dyn.js`,** som økta bak steg 143 (Autonav langs banen) eier kallene i. De må avtales eller vente. S1 kan begynne med fasiten og testen uten å røre fila.
- **S1 trenger `02-species-gear.js`** etter PR #932 (de tre nye båtene). De nye båtene må få de samme feltene.
- **S3 trenger `styles.css`** etter PR #934 (Romjulskampen).
- **S9 venter på snurrevaden** (steg 279), som eier `core/10-gear.js`.

## Det som er usikkert

- **Fasiten mangler.** En studie har målt sving og stopp i full skala med en hekktråler, en ringnotbåt og en blekksprutbåt, men siden lot seg ikke åpne fra denne økta. Tallene hentes i S1. Målene for stopplengde over er mine startverdier til da.
- **Omstyringstida** (4–8 sekunder) er mitt anslag. Jeg fant ingen kilde med tall.
- **Propellvandringen:** kildene spriker, fra 5–10 % av akterkraften til 10–14 % av skyvet. Vi har 7 %.
- **Kystens egne båter går i verdens tempo.** Styrer du i ekte tid, passerer rutebåten deg like fort som den gjør i dag når du ligger stille. Det kan ikke rettes uten å bryte den felles klokka.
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
- Ekte prøver med fiskefartøy, ikke lest ennå: https://www.mdpi.com/2077-1312/13/12/2256 og Yoshimura og Ma 2003, https://hdl.handle.net/2115/757.
- Propellvandring: https://cultofsea.com/ship-handling/transverse-thrust og https://www.marineinsight.com/transverse-thrust-in-ships/ (lest i søketreff, ikke hele).
- Dreiepunktet flytter seg akterover på bakk: https://man.fas.org/dod-101/navy/docs/swos/cmd/ms/Ms4-1/tsld013.htm (US Navy, lest i søketreff).
- Kontrollere i nettleseren: https://caniuse.com/gamepad og https://caniuse.com/mdn-api_gamepad_vibrationactuator.
- IMO MSC.137(76): krasjstopp innen 15 lengder. Gjelder skip fra 100 m, brukt her som yttergrense.

## Status

- 22.12.2026: planen skrevet. Venter på V1–V5 og klarsignal.
