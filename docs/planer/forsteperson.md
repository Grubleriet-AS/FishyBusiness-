# Førsteperson: arbeidet om bord med egne øyne (plan 26.12.2026)

Status: **klarsignal til F1 26.12.2026** («Ja, bygg prøven på havsjarken når filene er ledige»), V1–V3: A på alle. **F1 er bygd 26.12.2026** (steg 299, PR #1070; slik den virker: 5.24b i `docs/systemer/3d-verden.md`), bare i Admin-appen. Resten venter på at Jonas har prøvd den (`docs/spill-dette/299.md`). Dette er planen som S11 i `styr-selv.md` ba om, utvidet fra broa til hele dekket.

## Hva Jonas ba om

Jonas 26.12.2026: «Er det mulig å gjøre det slik at man kan spille spillet i first person-mode, samt gjøre alle arbeidsoppgavene? Fishing: Barents sea og andre fiskespill gjør dette på en veldig bra måte og jeg tror at det ville vært prikken over i'en om vi klarte å implementere dette på en måte som dekket alle funksjoner i spillet om du skjønner hva jeg mener. Det skal selvfølgelig være frivillig»

Fra før: 22.12.2026, «Jeg tenker faktisk kanskje at man skal kunne spille i first-person på et tidspunkt om man ønsker det.»

## Kort sagt

Ja, for alt arbeid som skjer på dekk og på broa. Det vanskelige er alt bygd: folkene går på dekket, hver jobb har sin plass, og kjernen kan sette din egen figur på en jobb. Det som mangler, er øyet i hodet ditt og noe å gjøre med hendene. Arbeid under dekk (byssa, køyene, fabrikken på havbåtene) er ikke modellert og blir automatisk som nå.

## Hva som finnes (prøvd 26.12.2026)

Prøvd med et skript utenfor repoet, i SwiftShader. Bildene ligger i `docs/okter/2026-12-26-forsteperson/`.

| Del | I dag | Kilde |
|---|---|---|
| Broa | Bro-visningen finnes på alle 20 båttypene, og hodet holdes rolig i sjøen. Havsjarken har konsoll, men skjermene er svarte (bilde 3). Skjermene på kyst15 har faste farger, ikke ekte tall | `cam.helm` i `view3d/24-cinema.js`, `tests/brotest.py` |
| Gå på dekk | 18 av 20 båttyper har folk som går rundt ting på et dekkskart. Skiffen og trebåten har faste figurer | `crewSim` i `deckcrew.js`, `deckMap` i `vessel3d.js` |
| Din egen figur på en jobb | `S.myPost` tar elleve jobber i kjernen, men skjermen tilbyr bare «Sløye selv». Prøvd på havsjarken: haling, bløgging, sløying, ising og krabbesortering setter deg på plassen når det er arbeid der. De seks andre er ikke prøvd | `POST_ST`, `workAssign` i `core/13-work.js` |
| Bevegelsene | 50 stillinger med hender som holder tingene. Flere har kjente avvik, blant dem sløyingen | `folk-handlinger.md` |
| Arbeid spilleren gjør med hånda | Bare «Jukse selv»: rykk når nåla er i midten, fem ganger det automatikken tar | `JIGG` i `ui/10-rod-acts.js` |
| Styre selv | Maskinen, tempoet og kontrollene er bygd (S1–S3), bare i Admin-appen. Tastatur og kontroller virker | `styr-selv.md` |

**Slik ser det ut uten at noe er bygd:** ved haleren (bilde 1) og i garntrekket på kyst15 (bilde 2) holder dekket, redskapet og sjøen på nært hold. Et ansikt på armlengdes avstand gjør det ikke (bilde 4).

## Regler for alt som bygges

1. **Frivillig.** Av som standard, og ett trykk ut igjen. Den som aldri slår det på, merker ingenting.
2. **Automatikken er like god** (valg V2). Slipper du jobben midt i, tar figuren din over.
3. **Verden venter ikke.** Klokka går seks ganger så fort som i virkeligheten, også mens du står ved bordet. Ett grep teller derfor for flere fisk, som i «Jukse selv».
4. **Ingen tekst om at et sted er nedfisket,** og ingen kjøp i denne visningen.
5. **Egen utforming.** Jonas 13.11.2026 om dekksdagboka: «hele konseptet er stjålet fra fishing: barents sea spillet, så for å gjøre den til noe eget …». Grepene følger det en fisker gjør, ikke minispillene deres.
6. **Rask på mobil.** Måles før og etter på en vanlig telefon. Blir bildetakten dårligere enn i dagens visning, stopper fasen.
7. **Bare utsiden av båtene** (06.10.2026) står. Konsollen på broa er unntaket som må avgjøres i F6.

## Valgene

### V1 Hvordan du flytter deg
- **A (anbefalt): trykk på en plass, og du går dit.** Mannskapets egne veier brukes, så du setter deg aldri fast, og det går med én tommel.
- B: gå fritt med styrespak eller WASD. Friere på PC, men trangt på en sjark og tungt på mobil. Kan legges oppå A senere.

### V2 Hva det gir å gjøre jobben selv
- **A (anbefalt): like mye som når figuren din gjør den på auto.** Belønningen er egne rekorder og merker. Samme regel som for styringen og mannskapet, og ingen må.
- B: litt mer, med et tak. Gir flere en grunn, men de som spiller i små økter, taper på det.
- C: mye mer, som juksingen. Da blir håndarbeid den eneste måten å konkurrere på.

«Jukse selv» beholder det den gir i dag, uansett valg.

### V3 Når
- **A (anbefalt): prøven (F1) når filene er ledige, resten etter at Jonas har kjent på den.** Den er én økt og svarer på det ingen vet: om det føles riktig, og om telefonen holder.
- B: etter at styringen er åpnet for spillerne, som S11 sa. Tryggest for rekkefølgen, men da vet vi ingenting før.

## Fasene

Hver fase er én økt der ikke annet står. Alt ligger i Admin-appen til F7.

### F1 Prøven: øynene på dekk, på havsjarken
- Øyet i hodet på din egen figur, som følger ham når han går og arbeider. Eget hode tegnes ikke, armene og hendene gjør det. Se rundt med finger, mus eller stikke.
- Trykk på en plass: du går dit og tar jobben (`OWN_POST`, en ordre som `S.myPost`, men aldri i lagringen). Ingen minispill ennå.
- Filene, og det som er funnet om øyet og hodet: `start/299.md`.
- **Ferdig når:** alle jobbene med arbeid kan nås med trykk i begge formater; øyet går aldri gjennom vegg, folk eller redskap; bildetakten er målt mot dagens visning; fangsten er den samme med og uten; **Jonas har prøvd på nettbrettet.** Der stopper vi.

### F2 Hendene: haling, høtting, bløgging og sløying
- Ett felles sett for alle håndjobber (sikte, dra, holde, slippe) for berøring, mus, tastatur og kontroller. Så de fire jobbene som går igjen på hver tur, og «Jukse selv» fra egne øyne.
- **Ferdig når:** en tur med line kan gjøres for hånd fra trekk til is på havsjarken; ingen jobb krever mer enn én tommel på mobil; den som slipper, taper ingenting.

### F3 De åpne båtene
- Skiffen og trebåten, der nye spillere starter. De mangler folk som går, men trenger bare to plasser: roret og rekka.

### F4 Resten av arbeidet (to til tre økter)
- Ising og pakking, garnplukking, teiner og krabbesortering, egning, rensing, bøting, vedlikehold, setting, lasting, bunkring og fortøyning.

### F5 Resten av kystbåtene
- De tolv andre kystbåtene med folk på dekk, én og én sett fra øyet. Det som er galt på nært hold, rettes i modellen.

### F6 Broa (S11)
- Hender på ratt og telegraf, og ekte tall på skjermene i konsollen. Venter på at styringen er åpnet (S4–S7).

### F7 Åpningen
- Innstillingen «Egne øyne», siden i håndboka, patchnotatet, og måling i admin: hvor mange prøver, hvor mange kommer tilbake til det, hvor de gir opp. Havbåtene får dekket, ikke fabrikken.

## Det som er usikkert

- **Mobilen.** Ingenting er målt på en ekte telefon. F1 finnes for å svare på det. Det blir ikke prøvd på iPhone av oss.
- **Kvalme.** Et dekk som gynger sett innenfra, kan gjøre noen uvel. Broa har dempingen; dekket må ha den samme.
- **Om spillerne vil ha det.** I notatene til de 150 siste meldingene fant jeg ingen som ber om det. Notatene er korte, så det er et svakt tegn.
- **Gjentakelsen.** Anmelderne kalte Fishing: Barents Sea «svært repeterende» (`docs/research/oppdragsdesign-psykologi.md`). Derfor skal håndarbeid være noe man går innom, aldri noe man må.
- **Tempoet på de store båtene.** Hvor mange fisk ett grep må telle for, er ikke regnet.
- **Fishing: Barents Sea** er bare lest i søketreff; sidene var stengt herfra. Der står det at halingen er tastekombinasjoner som mannskapet også kan gjøre, at sløyingen følger en stiplet linje, og at små teiner settes i førsteperson. Om man går fritt på dekk der, fant jeg ikke.

## Hva som er i veien

- PR #1050 og steg 121 eier figurene (`deckcrew.js`, `08-plants.js`, `20-trawl-seine.js`), og PR #1055 eier `25-controls.js`. F1 starter når de er flettet.
- `hoy` i `tools/ci/risiko.py` røres ikke: ingen penger, kontoer eller nye lagrede felt i F1.

## Hva planen ikke gjør

- Ingen innredning under dekk, og ingen gange på land. Naustet og puben er i førsteperson fra før.
- Handel, kvoter, salg og telefonen blir som nå, oppå bildet.
- Ingen endring i fangst, priser eller klokka.

## Status

- 26.12.2026: planen skrevet, med V1–V3 som spørsmål.
- 26.12.2026: Jonas sa ja til anbefalingene og til F1 når filene er ledige. Prøvd at et fast øye ikke holder når du ser ned på hendene (`5-retninger.jpg`), så F1 trenger figurfilene som #1050 eier.
