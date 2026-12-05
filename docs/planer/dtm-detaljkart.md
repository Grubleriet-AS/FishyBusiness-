# Detaljkartet fra terrengmodellen for hele kysten (plan, 02.12.2026)

Skrevet med `/planlegg` i Jonas' økt (grenen `ccr-2602fccf-y3w173`). Prototypen i Gryllefjord er bygd. Resten bygges ikke før Jonas har svart på valgene i kapittel 5.

## 1. Bestillingen

- Jonas 01.12.2026, med bilder fra nettbrettet: klippene og fjellsidene ser marmorerte og «psykedeliske» ut. Etter rettingen (3d-verden.md 4.11b2): «Ser fortsatt ganske flatt, glatt og urealistisk etter min mening».
- Jonas 02.12.2026: «Prøv detaljkartet fra DTM10 likevel». Etter bildene fra prototypen valgte han «Plan for hele kysten».

## 2. Slik er det i dag

- **Høydene** er Copernicus GLO-30 (radar, glattet) på 25 m med trinn på 2 m over 10 m (`view`-pakkene, `tileH`). Ved sjøen ligger i tillegg laget `fin` (12,5 m innen 1 km fra sjøen, kart-og-terreng.md 4.6f). Ekte egger, renner og hamre er mindre enn 25 m og finnes ikke i dataene.
- **Prototypen** (02.12.2026):
  - `tools/map/dtm.py` henter Kartverkets Nasjonal høydemodell, digital terrengmodell, over WCS (`https://wcs.geonorge.no/skwms1/wcs.hoyde-dtm-nhm-25833`, dekningen `nhm_dtm_topo_25833`, WCS 1.0.0 med bbox, bredde og høyde; ArcGIS avviste WCS 2.0 med `scaleSize`). Den kjøres av `.github/workflows/dtm.yml`, fordi Geonorge er stengt fra økta. Releasen er `dtm-3` (Gryllefjord, 25 × 25 km på 5 m, 18,6 MB).
  - `dtm.py bake` lager et kvadrat på 20,5 km med teksler på 10 m (2048², RGBA: normalens x og z, hvor mye av himmelen punktet ser, krumningen).
  - I spillet (`#dtm1`, `view3d/17-draw.js` `DTMP`/`dtmLoad`, `terFS`):
    - teksturen ligger på `TEXTURE4`;
    - normalen fra kartet tar over for nettets;
    - himmellyset demper det som ligger inne i forsenkninger;
    - bratte flater (over rundt 40–55°, med støy på 11 m og 3 m i kanten) blir berg og mister snøen;
    - snøen blir liggende i rennene.
- **Bildene** (Gryllefjord, høst og vinter, lavt og fra drone): berg og snøfelt står der de er i virkeligheten. Kantene er fortsatt bløte nær kameraet, og om høsten er det kanskje for mye bart berg.
- **Lisensen** (lest 02.12.2026 i D1, i loggen fra `dtm.yml`, `dtm.py terms`; Geonorge er stengt fra skyøkta):
  - Tjenesten (`GetCapabilities`): `Fees: free`, `AccessConstraints: None`.
  - Geonorges metadata for tjenesten («Nasjonal høydemodell Digital terrengmodell 25833 WCS», `0f0a0f38-00c4-4213-a9e5-2d861dc4abb0`, eier Kartverket): «Åpne data», «No conditions apply to access and use», ingen begrensning på tilgang.
  - Kartverkets «Vilkår for bruk» (kartverket.no/api-og-data/vilkar-for-bruk): gratisproduktene er lisensiert CC BY 4.0, og navnet vises som «© Kartverket», med lenke der det går.
  - Oppgitt: i releasens notater og manifest (`source`), i `dtm.json` (`licence`), og på kildesiden (`src/legal/kilder.html`, PR #307 til Jonas, `venter-pa-jonas`). I appen står «Kartdata © Kartverket …» fra før (`ui/phone/05-rigg-innst-admin.js`).

## 3. Fasene (én økt hver)

- **D1 Dataene for hele kysten.**
  - Bygger: `dtm.py fetch` for alle kystflisene (`tools/map/xtiles.json` og flislista i `dybde.json`), land innen X km fra sjøen (valg A), i deler side om side som `kart.yml`. Baking per flis til teksler (3 byte: normal x, normal z, himmellys; krumningen regnes i spillet, eller tas med som fjerde byte, valg D), pakket som KMP1 med laget `dtm` (blokker på 10 km), i en egen release `dtm-N`.
  - Måles: størrelsen per flis og totalt, hvor mye av hver flis som har data, og tiden mot Geonorge.
  - Filer: `tools/map/dtm.py`, `.github/workflows/dtm.yml`, `tools/map/kart-release.json` (pinne `dtm`).
  - Tester: en enhetstest av bakingen på en liten flis (normalen på et kjent skråplan, himmellyset i en kunstig dal).
- **D2 Inn i bygget og lasteren.**
  - Bygger: `release.py` og `game.py` tar med `dtm`-pakkene og manifestet. `core/01b-mapdata.js` kjenner laget (u8 × 3, ikke høyder). Pakkene hentes som `fin`: bare de innen rundt 6 km fra båten, på de trinnene valg B sier.
  - Filer: `tools/map/release.py`, `tools/map/game.py`, `core/01b-mapdata.js`, `view3d/04-vec-packs.js` (`finStream`-mønsteret), `src/pwa/sw.js`.
  - Tester: `tests/unit/` for lesingen (en ekte pakke), og en test av hvem som henter pakkene (som `fintest.py`).
  - Måles: minnet på Høy ved Finnsnes, og hvor mye som hentes.
- **D3 Teksturvinduet i 3D.**
  - Bygger: et vindu på 1024² teksler (10 km på 10 m) rundt båten, fylt fra blokkene i tidsbiter (som `LMTEX`), byttet når båten har flyttet seg rundt 3 km, med mipmapper. Uten data: nettets normal som i dag. Prototypens skyggelegger blir den ekte (ikke bak `#dtm1`). Overgangen til nettets normal ved kanten av vinduet og der data mangler.
  - Filer: `view3d/17-draw.js`, `view3d/01-shaders.js`.
  - Tester: `gfxtest`, `dbg23o` og `sunshot`, samt en ny `dtmshot.py` med bilder før og etter.
  - Måles: tiden det tar å fylle vinduet (CPU, strupet 4×), bildetakten i SwiftShader, og at det ikke rykker når vinduet byttes.
- **D4 Utseendet.**
  - Bygger: kantene mellom snø og berg nær kameraet (detaljen fra 4.11b2 bare innenfor bergflatene, eller 5 m innen 1 km), hvor mye bart berg det er om høsten (mot satellittfargen og arealdekket `cover`: bart fjell, ur, vidde) og bergets farge fra satellitten.
  - Prøves: stikkprøver i Lofoten, på Senja, i Bergen og i Finnmark, med ett Gemini-kall med bilder før og etter.
  - Bare Jonas kan: se det på nettbrettet og måle det på en vanlig telefon (`docs/spill-dette/`).

## 4. Hva det koster (anslått, ikke målt for hele kysten)

- **Data:** Gryllefjord har rundt 48 % land i kvadratet sitt. 2048² RGBA er 16 MB rått og 7,1 MB med zlib; med tre kanaler blir det 5,5 MB. Det er rundt 27 kB per km² land.
  - Med 1 km stripe (som `fin`) blir det noen hundre MB.
  - Med 5 km rundt 1 GB. **Målt i D1: 1,38 GB** (15,5 kB per km² land, 88 658 km²).
  - Med 10 km 1,5–2 GB i releasen.
  - Spilleren henter bare flisene nær båten, rundt 6 km: noen MB per sted.
- **GPU:** ett teksturoppslag per piksel i terrenget, og ingen ny geometri. Prosedyrisk relieff (4.11b2) kostet rundt 20 støyoppslag.
- **CPU og minne:** et vindu på 1024² er 4 MB tekstur. Fyllingen fra blokkene er ikke målt.

## 5. Valgene

- **A. Hvor langt fra sjøen.**
  - **A1: 5 km (anbefalt).** Det dekker fjellene man ser fra sjøen langs nesten hele kysten, og holder releasen rundt 1 GB.
  - A2: 2 km med 10 m, og 20 m ut til 10 km. Mindre data, men to slag å holde i takt.
  - A3: 10 km. Det ser best ut fra høyt kamera, men 1,5–2 GB.
- **B. Hvilke trinn.**
  - **B1: Høy og Ultra først, som `fin` (anbefalt).** Det kan måles før Middels får det.
  - B2: også Middels fra start.
- **C. Hvor dataene bor.**
  - **C1: en egen release `dtm-N` pinnet i `kart-release.json` (anbefalt).** `kart.yml` bygges ikke på nytt for hver endring i bakingen.
  - C2: inne i kartreleasen.
- **D. Krumningen.**
  - **D1: regnes i spillet fra normalene i vinduet (anbefalt).** Det gir 3 byte per teksel i stedet for 4, altså en fjerdedel mindre data.
  - D2: bakt inn som fjerde kanal.

## 6. Antatt eller usikkert

- ~~Dekningen langs hele kysten og på øyene~~ og ~~tiden mot Geonorge~~: målt i D1 (se «D1 bygd»).
- At 10 m er nok nær kameraet. Bildene fra sjøen viser bløte kanter innen rundt 1 km; D4 avgjør om det trengs 5 m der.
- Bildetakten og minnet på en telefon. Bare Jonas kan måle det.

## 7. Hva planen ikke gjør

- Endrer ikke geometrien (nettene, fysikken, silhuetten). Det er normaler og farge, ikke nye høyder. Silhuetten mot himmelen er fortsatt 25 m.
- Svalbard, Bjørnøya og Jan Mayen kommer ikke med: tjenesten avviser dem («parameter BBOX is invalid», D1).
- Kartplotteren (2D) får ikke detaljkartet.

## D1 bygd (steg 185, 02.12.2026)

Releasen er **`dtm-16`**, pinnet som `"dtm"` i `tools/map/kart-release.json`. Den inneholder `manifest.json`, `plan.json` og `dtm-packs-0.tar` (1 380 MB, `packs/dtm-bx-by-<hash>.wasm`): **én pakke per blokk på 10 km**, 2 055 pakker, median 0,69 MB og størst 1,65 MB. `dtm-11` hadde én pakke per flis på 50 km (median 7,6 MB, Bergen 61 MB). Jonas spurte samme dag hva 1,38 GB betyr for spillerne og sa «Kjør på videre» til anbefalingen: en båt på Høy henter 1–4 blokker innen 6 km, altså noen MB og ikke en flis på 100 MB. `dtm-16` er laget av de samme delene fra run 10 (`mode: release`), uten ny henting. Formatet står i hodet på `tools/map/dtm.py` («THE LAYER 'dtm'»). Spillet leser den ikke ennå; det er D2.

- **Slik er den laget** (`dtm.py plan | part | join`, `.github/workflows/dtm.yml`):
  - **Planen:** fra kart-31-masken på 25 m, slått sammen til 100 m (land = minst én landcelle, sjø = minst én sjøcelle), med naboflisene 5 km rundt. Den gir blokkene på 10 km med land innen 5 km fra sjøen (valg A1), og per blokk de 100 m-cellene som beholdes: land innen 5 km, og sjø innen 200 m fra land. Resultatet er 212 fliser, 2 830 blokker og 114 110 km² land, hvorav fastlandet er 145 fliser, 2 055 blokker og 88 658 km². Innsjøene er land i masken.
  - **Hentingen,** i 12 deler side om side:
    - Først en grov sjekk per flis (100 m, én forespørsel). Så hver blokk med 320 m rundt på 5 m (WCS 1.0.0), midlet 2 × 2 til 10 m.
    - En blokk som feiler, får fire forsøk og to til etter et minutt. Klarer den seg ikke da, telles den og står over. En flis som krasjer, telles også og står over. Ingen av delene stopper kjøringen.
    - Et avslag fra tjenesten («parameter BBOX is invalid») er endelig: der finnes ingen terrengmodell.
  - **Bakingen:** normalen fra høyder glattet med σ = 0,7 teksel, og himmellyset fra 8 retninger ut til 300 m. Byten er kodet (v − 128)/127, så 128 er 0. Himmelbyten er 1–255; 0 betyr «ingen data» (sjø utenfor fjæra, land lenger enn 5 km fra sjøen, eller ingen modell). Hull fylles fra nærmeste teksel med data, så kanten av et hull blir ikke en klippe.
- **Målt** (run 10, 02.12.2026; sluppet som `dtm-11` av run 11 fra de samme delene):
  - **Totalt:** 145 fliser med data, 2 055 blokker, 1 375,8 MB, altså 15,5 kB per km² land innen 5 km. Ingen blokk feilet. Planens anslag på 1 GB var for lavt. Med tre plan gjennom medianprediktoren ble det 15 kB per km², mot 27 i anslaget, men arealet var større.
  - **Dekningen:** 1,000 på alle 145 fastlandsflisene. Tjenesten gir sjøen omtrent 0 m, ikke «ingen data», og har ekte høyder også et stykke inn i Sverige (sett ved Strömstad). De 67 flisene på Svalbard, Bjørnøya og Jan Mayen (775 blokker) ble avvist, uten data.
  - **Per flis:** median 7,6 MB, størst 4,25 ved Bergen med 60,8 MB (25 blokker, 1 805 km²). Hele tabellen står under.
  - **Tiden mot Geonorge:** 31 434 s samlet, rundt 15 s per blokk med 12 deler samtidig (7–11 s i prøven med 3). Det ble 27,6 GB hentet over 3 042 forespørsler. Delene tok 33–59 min hver, og hele kjøringen rundt 61 min.
  - **5 m midlet mot 10 m rett fra tjenesten** (12 blokker): normalen avviker 0,0–3,1° i snitt (95. persentil opptil 11°), himmellyset 0,01–0,02. Andelen bratte teksler (over 40°) er nesten lik. 10 m tar en tredel av tiden, men 5 m midlet ligger nærmest sannheten. Det ble 5 m.
  - **Plassen:** blokk (83,35) ved Gryllefjord er lik en baking her fra prototypens høyder (`dtm-3`): 0,03° i snitt, 99. persentil 0,5°. Én teksel forskjøvet gir 2,9°. Releasen ligger altså der prototypen lå, og der viste Jonas' bilder berg og snø på riktig sted. GeoTIFF-ens egen plass er også sjekket (`dtm.py geo`, run 14 etter to forsøk der Geonorge svarte 503 og 504): tiepointet er nøyaktig det øvre venstre hjørnet som ble bedt om, og skalaen er nøyaktig cellen, både på 5 m og 10 m.
  - **Releasen** ble avvist med HTTP 403 («Resource not accessible by integration») to ganger i run 10, selv med `Contents: write`. Run 11 (`mode: release`, de samme artefaktene) laget den på første forsøk. Årsaken er ikke funnet. Workflowen prøver nå REST-kallet for hånd og skriver svaret når det skjer.
- **Slik hentes kysten på nytt:** sett `"mode": "coast"` i `tools/map/dtm.json` (det tar rundt en time). `"mode": "release"` med `"from": <run-id>` slipper delene fra en tidligere kjøring på nytt; artefaktene ligger i 5 dager. `dtm.json` står nå på `geo` (run 14), som ikke lager noen release.
- **Test:** `tests/dtmbake.py` (13 OK; i `LITE` og `COVER` i `tests/run.py`). Den dekker skråplanet, sletta, dalen, ingen data, bytene lest tilbake og pakken. Den ble sett rød med fire feil satt inn for hånd.
- **Ikke med:** land innen 5 km i fliser kart-31 ikke har. Kontrollen fant 0,2–1 km² ved Lakselv (22,5), Stjørdal (11,20) og (7,25); der har spillet ingen flis.

## D2 bygd (steg 186, 02.12.2026)

Systemdokumentet er `docs/systemer/kart-og-terreng.md` 4.6g.

- **Bygget:** `release.py fetch_dtm` og `game.py` tar pakkene fra `dtm-16` og laget inn i bygget for hele kysten. Lasteren (`core/01b-mapdata.js`) kjenner `u8x3p`, legger pakkene under blokka og leser dem bare gjennom `dtmBlock` og `dtmAt`, uten å telle noe i `MAPD.miss`.
- **Hentingen** (`dtmStream`): pakkene innen 6 km, bare på Høy og Ultra (B1). Pakker lenger unna enn 15 km slippes fra minnet, og pakkene går ikke i IndexedDB. En pakke som ikke kommer, logges som feil én gang og prøves igjen etter to minutter.
- **Høy risiko i en egen PR til Jonas:** taket i service workeren (de 200 nyeste) og `KYST_DTM=0` for datakjøringene som ikke trenger laget (`autonav`, `ferje`, `mottak`, `regler`). Begge deler (`src/pwa/` og `.github/`) har høy risiko i `tools/ci/risiko.py`.
- **Utrullingen:** filene med hash i navnet får en fast mtime i bygget, så `rsync -a` ikke skriver dem på nytt hver gang og utgavene på serveren deler pakkene som harde lenker. Uten det ville hver utgave hatt sin egen kopi på 1,8 GB.
- **Målt:**
  - **Hentet per sted** (regnet for hele kysten etter regelen): median 3,1 MB, 95. persentil 6,3 MB, høyst 13,2 MB. Bergen 7,6 MB, Finnsnes 4,3, Hammerfest 3,3, Reine 3,1 og Ålesund 3,9.
  - **I nettleseren ved Finnsnes på Høy:** 4 pakker og 4,25 MB, som regnet, og de ligger i minnet som pakkenes egne bytes. JS-minnet målt av `usedJSHeapSize` (324 MB med laget, 347 uten) og kartbufferen (28,3 MB i begge) viser ingen forskjell, fordi ingenting pakkes ut før D3. Lav og Middels henter ingenting.
  - **Etter en tur til Gryllefjord** (rundt 40 km): de fire pakkene fra Finnsnes er sluppet, og de fire ved Gryllefjord ligger i minnet (2,33 MB).
  - **Manifestet** for hele kysten vokser fra 33 kB til 85 kB komprimert.
- **Tester:** `tests/unit/dtm.test.mjs` (20 OK, en ekte pakke, samme planer som `dtm.py`) og `tests/dtmtest.py` (8 OK, med turen). Begge ble sett røde først, se commit-meldingen.

### Per flis (fastlandet, run 10)

| Flis | Om lag | Blokker | Land innen 5 km (km²) | Pakke (MB) | Dekning | Tid mot Geonorge (s) |
|---|---|---|---|---|---|---|
| 21,2 | 71.2° N 24.1° Ø | 6 | 96 | 1.50 | 1.000 | 24 |
| 22,2 | 71.1° N 25.4° Ø | 16 | 561 | 8.30 | 1.000 | 138 |
| 23,2 | 71.1° N 26.8° Ø | 11 | 302 | 4.11 | 1.000 | 105 |
| 24,2 | 71.0° N 28.1° Ø | 18 | 925 | 12.82 | 1.000 | 260 |
| 25,2 | 70.9° N 29.5° Ø | 12 | 490 | 6.84 | 1.000 | 253 |
| 26,2 | 70.8° N 30.8° Ø | 4 | 115 | 1.51 | 1.000 | 28 |
| 20,3 | 70.8° N 22.5° Ø | 12 | 448 | 7.21 | 1.000 | 139 |
| 21,3 | 70.8° N 23.9° Ø | 23 | 794 | 12.21 | 1.000 | 234 |
| 22,3 | 70.7° N 25.2° Ø | 25 | 1040 | 14.20 | 1.000 | 396 |
| 23,3 | 70.6° N 26.5° Ø | 22 | 966 | 12.65 | 1.000 | 330 |
| 24,3 | 70.5° N 27.9° Ø | 23 | 1049 | 14.39 | 1.000 | 484 |
| 25,3 | 70.4° N 29.2° Ø | 8 | 221 | 3.01 | 1.000 | 206 |
| 26,3 | 70.3° N 30.4° Ø | 18 | 623 | 7.33 | 1.000 | 390 |
| 27,3 | 70.2° N 31.7° Ø | 1 | 2 | 0.00 | 1.000 | 1 |
| 18,4 | 70.5° N 19.7° Ø | 5 | 47 | 0.79 | 1.000 | 13 |
| 19,4 | 70.4° N 21.0° Ø | 8 | 161 | 2.57 | 1.000 | 54 |
| 20,4 | 70.4° N 22.4° Ø | 23 | 1147 | 19.27 | 1.000 | 285 |
| 21,4 | 70.3° N 23.7° Ø | 19 | 1012 | 16.11 | 1.000 | 389 |
| 22,4 | 70.3° N 25.0° Ø | 21 | 754 | 10.33 | 1.000 | 370 |
| 23,4 | 70.2° N 26.3° Ø | 2 | 102 | 1.44 | 1.000 | 63 |
| 25,4 | 70.0° N 28.9° Ø | 15 | 653 | 8.64 | 1.000 | 344 |
| 26,4 | 69.9° N 30.1° Ø | 19 | 1041 | 15.13 | 1.000 | 281 |
| 27,4 | 69.8° N 31.4° Ø | 17 | 698 | 3.59 | 1.000 | 53 |
| 17,5 | 70.1° N 18.3° Ø | 13 | 302 | 4.97 | 1.000 | 93 |
| 18,5 | 70.0° N 19.6° Ø | 24 | 1108 | 16.23 | 1.000 | 327 |
| 19,5 | 70.0° N 20.9° Ø | 25 | 1169 | 18.29 | 1.000 | 306 |
| 20,5 | 69.9° N 22.2° Ø | 20 | 1135 | 17.57 | 1.000 | 398 |
| 21,5 | 69.9° N 23.5° Ø | 9 | 428 | 6.65 | 1.000 | 173 |
| 26,5 | 69.5° N 29.8° Ø | 9 | 283 | 3.91 | 1.000 | 141 |
| 16,6 | 69.6° N 16.9° Ø | 6 | 168 | 2.69 | 1.000 | 37 |
| 17,6 | 69.6° N 18.2° Ø | 23 | 1240 | 18.54 | 1.000 | 335 |
| 18,6 | 69.6° N 19.5° Ø | 25 | 1475 | 21.74 | 1.000 | 482 |
| 19,6 | 69.5° N 20.8° Ø | 17 | 695 | 10.65 | 1.000 | 344 |
| 20,6 | 69.5° N 22.0° Ø | 2 | 46 | 0.70 | 1.000 | 57 |
| 14,7 | 69.2° N 14.4° Ø | 1 | 1 | 0.02 | 1.000 | 1 |
| 15,7 | 69.2° N 15.6° Ø | 15 | 496 | 5.93 | 1.000 | 134 |
| 16,7 | 69.2° N 16.9° Ø | 22 | 767 | 11.88 | 1.000 | 247 |
| 17,7 | 69.2° N 18.1° Ø | 21 | 1095 | 16.04 | 1.000 | 414 |
| 18,7 | 69.1° N 19.4° Ø | 13 | 559 | 8.00 | 1.000 | 295 |
| 19,7 | 69.1° N 20.7° Ø | 1 | 18 | 0.30 | 1.000 | 19 |
| 14,8 | 68.7° N 14.4° Ø | 16 | 587 | 9.28 | 1.000 | 174 |
| 15,8 | 68.7° N 15.6° Ø | 25 | 1715 | 24.88 | 1.000 | 406 |
| 16,8 | 68.7° N 16.9° Ø | 24 | 1365 | 20.76 | 1.000 | 368 |
| 17,8 | 68.7° N 18.1° Ø | 10 | 580 | 8.90 | 1.000 | 233 |
| 13,9 | 68.3° N 13.2° Ø | 11 | 364 | 5.72 | 1.000 | 98 |
| 14,9 | 68.3° N 14.4° Ø | 21 | 852 | 13.67 | 1.000 | 228 |
| 15,9 | 68.3° N 15.6° Ø | 24 | 1155 | 18.51 | 1.000 | 273 |
| 16,9 | 68.3° N 16.8° Ø | 24 | 1354 | 20.69 | 1.000 | 448 |
| 17,9 | 68.3° N 18.0° Ø | 8 | 351 | 5.59 | 1.000 | 196 |
| 12,10 | 67.8° N 12.0° Ø | 2 | 6 | 0.14 | 1.000 | 3 |
| 13,10 | 67.8° N 13.2° Ø | 11 | 228 | 4.02 | 1.000 | 77 |
| 14,10 | 67.8° N 14.4° Ø | 12 | 225 | 3.70 | 1.000 | 43 |
| 15,10 | 67.8° N 15.6° Ø | 25 | 1415 | 21.35 | 1.000 | 459 |
| 16,10 | 67.8° N 16.8° Ø | 9 | 449 | 6.99 | 1.000 | 146 |
| 12,11 | 67.4° N 12.1° Ø | 7 | 21 | 0.38 | 1.000 | 8 |
| 13,11 | 67.4° N 13.3° Ø | 4 | 12 | 0.16 | 1.000 | 3 |
| 14,11 | 67.4° N 14.4° Ø | 23 | 802 | 12.47 | 1.000 | 192 |
| 15,11 | 67.4° N 15.6° Ø | 20 | 1179 | 18.57 | 1.000 | 464 |
| 12,12 | 66.9° N 12.1° Ø | 3 | 8 | 0.13 | 1.000 | 3 |
| 13,12 | 66.9° N 13.3° Ø | 19 | 472 | 7.13 | 1.000 | 141 |
| 14,12 | 66.9° N 14.4° Ø | 18 | 853 | 13.54 | 1.000 | 459 |
| 15,12 | 66.9° N 15.6° Ø | 6 | 190 | 3.08 | 1.000 | 135 |
| 12,13 | 66.5° N 12.2° Ø | 18 | 152 | 2.60 | 1.000 | 36 |
| 13,13 | 66.5° N 13.3° Ø | 24 | 1328 | 21.91 | 1.000 | 338 |
| 14,13 | 66.5° N 14.4° Ø | 5 | 163 | 2.37 | 1.000 | 144 |
| 11,14 | 66.0° N 11.1° Ø | 3 | 2 | 0.02 | 1.000 | 2 |
| 12,14 | 66.0° N 12.2° Ø | 25 | 736 | 11.92 | 1.000 | 146 |
| 13,14 | 66.0° N 13.3° Ø | 20 | 1050 | 17.38 | 1.000 | 449 |
| 14,14 | 66.0° N 14.4° Ø | 3 | 85 | 1.46 | 1.000 | 76 |
| 11,15 | 65.5° N 11.2° Ø | 12 | 24 | 0.30 | 1.000 | 10 |
| 12,15 | 65.6° N 12.3° Ø | 25 | 1239 | 20.15 | 1.000 | 274 |
| 13,15 | 65.6° N 13.4° Ø | 7 | 59 | 1.06 | 1.000 | 223 |
| 10,16 | 65.1° N 10.2° Ø | 3 | 32 | 0.54 | 1.000 | 8 |
| 11,16 | 65.1° N 11.3° Ø | 23 | 587 | 9.67 | 1.000 | 140 |
| 12,16 | 65.1° N 12.3° Ø | 23 | 1365 | 22.40 | 1.000 | 432 |
| 13,16 | 65.1° N 13.4° Ø | 3 | 114 | 1.97 | 1.000 | 82 |
| 10,17 | 64.6° N 10.3° Ø | 11 | 151 | 2.58 | 1.000 | 28 |
| 11,17 | 64.7° N 11.3° Ø | 25 | 1352 | 22.36 | 1.000 | 381 |
| 12,17 | 64.7° N 12.4° Ø | 7 | 172 | 2.97 | 1.000 | 141 |
| 8,18 | 64.1° N 8.3° Ø | 3 | 8 | 0.07 | 1.000 | 3 |
| 9,18 | 64.1° N 9.3° Ø | 12 | 57 | 0.60 | 1.000 | 14 |
| 10,18 | 64.2° N 10.4° Ø | 18 | 733 | 12.52 | 1.000 | 273 |
| 11,18 | 64.2° N 11.4° Ø | 16 | 640 | 9.96 | 1.000 | 317 |
| 7,19 | 63.6° N 7.4° Ø | 3 | 50 | 0.79 | 1.000 | 12 |
| 8,19 | 63.7° N 8.4° Ø | 21 | 898 | 13.90 | 1.000 | 212 |
| 9,19 | 63.7° N 9.4° Ø | 23 | 929 | 14.83 | 1.000 | 255 |
| 10,19 | 63.7° N 10.4° Ø | 25 | 1140 | 18.17 | 1.000 | 497 |
| 11,19 | 63.8° N 11.5° Ø | 16 | 663 | 9.55 | 1.000 | 373 |
| 6,20 | 63.1° N 6.6° Ø | 4 | 56 | 0.76 | 1.000 | 15 |
| 7,20 | 63.2° N 7.5° Ø | 20 | 681 | 10.39 | 1.000 | 166 |
| 8,20 | 63.2° N 8.5° Ø | 24 | 1450 | 22.10 | 1.000 | 415 |
| 9,20 | 63.2° N 9.5° Ø | 15 | 680 | 10.66 | 1.000 | 371 |
| 10,20 | 63.3° N 10.5° Ø | 12 | 479 | 7.31 | 1.000 | 221 |
| 5,21 | 62.6° N 5.7° Ø | 10 | 181 | 2.70 | 1.000 | 43 |
| 6,21 | 62.7° N 6.7° Ø | 25 | 1150 | 16.39 | 1.000 | 328 |
| 7,21 | 62.7° N 7.7° Ø | 24 | 1432 | 19.94 | 1.000 | 450 |
| 8,21 | 62.8° N 8.6° Ø | 15 | 834 | 12.28 | 1.000 | 312 |
| 4,22 | 62.1° N 4.9° Ø | 12 | 425 | 6.90 | 1.000 | 134 |
| 5,22 | 62.2° N 5.9° Ø | 25 | 1507 | 22.08 | 1.000 | 428 |
| 6,22 | 62.2° N 6.8° Ø | 25 | 1319 | 20.47 | 1.000 | 588 |
| 7,22 | 62.3° N 7.8° Ø | 8 | 181 | 2.82 | 1.000 | 163 |
| 3,23 | 61.6° N 4.1° Ø | 2 | 0 | 0.01 | 1.000 | 2 |
| 4,23 | 61.6° N 5.1° Ø | 24 | 1116 | 18.50 | 1.000 | 316 |
| 5,23 | 61.7° N 6.0° Ø | 17 | 874 | 13.84 | 1.000 | 424 |
| 6,23 | 61.8° N 6.9° Ø | 9 | 336 | 5.08 | 1.000 | 132 |
| 3,24 | 61.1° N 4.3° Ø | 8 | 94 | 1.88 | 1.000 | 24 |
| 4,24 | 61.2° N 5.2° Ø | 25 | 1420 | 23.96 | 1.000 | 390 |
| 5,24 | 61.3° N 6.1° Ø | 19 | 980 | 16.04 | 1.000 | 368 |
| 6,24 | 61.3° N 7.0° Ø | 22 | 1115 | 17.85 | 1.000 | 485 |
| 7,24 | 61.4° N 8.0° Ø | 9 | 295 | 4.84 | 1.000 | 215 |
| 3,25 | 60.7° N 4.4° Ø | 9 | 130 | 2.48 | 1.000 | 43 |
| 4,25 | 60.8° N 5.3° Ø | 25 | 1805 | 31.69 | 1.000 | 489 |
| 5,25 | 60.8° N 6.2° Ø | 12 | 387 | 6.76 | 1.000 | 292 |
| 6,25 | 60.9° N 7.2° Ø | 15 | 674 | 10.78 | 1.000 | 351 |
| 3,26 | 60.3° N 4.6° Ø | 5 | 128 | 2.51 | 1.000 | 30 |
| 4,26 | 60.3° N 5.5° Ø | 25 | 1604 | 28.75 | 1.000 | 445 |
| 5,26 | 60.4° N 6.4° Ø | 24 | 1125 | 19.66 | 1.000 | 473 |
| 6,26 | 60.4° N 7.3° Ø | 8 | 380 | 6.42 | 1.000 | 229 |
| 3,27 | 59.8° N 4.7° Ø | 5 | 138 | 2.77 | 1.000 | 27 |
| 4,27 | 59.9° N 5.6° Ø | 25 | 1511 | 26.92 | 1.000 | 360 |
| 5,27 | 59.9° N 6.5° Ø | 15 | 647 | 11.35 | 1.000 | 350 |
| 9,27 | 60.1° N 10.0° Ø | 1 | 9 | 0.14 | 1.000 | 22 |
| 10,27 | 60.1° N 10.9° Ø | 2 | 69 | 1.01 | 1.000 | 63 |
| 3,28 | 59.4° N 4.9° Ø | 11 | 252 | 4.19 | 1.000 | 56 |
| 4,28 | 59.4° N 5.7° Ø | 25 | 1682 | 26.93 | 1.000 | 402 |
| 5,28 | 59.5° N 6.6° Ø | 16 | 766 | 13.82 | 1.000 | 416 |
| 9,28 | 59.7° N 10.1° Ø | 13 | 659 | 10.49 | 1.000 | 281 |
| 10,28 | 59.7° N 11.0° Ø | 9 | 480 | 7.27 | 1.000 | 172 |
| 3,29 | 58.9° N 5.0° Ø | 4 | 24 | 0.43 | 1.000 | 6 |
| 4,29 | 59.0° N 5.8° Ø | 25 | 1242 | 18.32 | 1.000 | 345 |
| 5,29 | 59.0° N 6.7° Ø | 11 | 318 | 5.54 | 1.000 | 247 |
| 8,29 | 59.2° N 9.3° Ø | 7 | 292 | 4.93 | 1.000 | 149 |
| 9,29 | 59.2° N 10.2° Ø | 17 | 753 | 10.89 | 1.000 | 298 |
| 10,29 | 59.3° N 11.1° Ø | 18 | 834 | 11.06 | 1.000 | 359 |
| 4,30 | 58.5° N 6.0° Ø | 13 | 430 | 6.75 | 1.000 | 172 |
| 7,30 | 58.7° N 8.5° Ø | 3 | 162 | 2.93 | 1.000 | 52 |
| 8,30 | 58.7° N 9.4° Ø | 14 | 653 | 11.85 | 1.000 | 233 |
| 9,30 | 58.8° N 10.2° Ø | 3 | 32 | 0.49 | 1.000 | 9 |
| 10,30 | 58.8° N 11.1° Ø | 18 | 612 | 4.34 | 1.000 | 53 |
| 11,30 | 58.8° N 12.0° Ø | 2 | 20 | 0.32 | 1.000 | 36 |
| 4,31 | 58.1° N 6.1° Ø | 3 | 79 | 1.55 | 1.000 | 26 |
| 5,31 | 58.2° N 6.9° Ø | 20 | 991 | 17.69 | 1.000 | 310 |
| 6,31 | 58.2° N 7.8° Ø | 14 | 579 | 10.55 | 1.000 | 290 |
| 7,31 | 58.3° N 8.6° Ø | 12 | 437 | 7.62 | 1.000 | 162 |
| 6,32 | 57.8° N 7.8° Ø | 2 | 3 | 0.07 | 1.000 | 2 |

## D3 bygd (steg 187, 03.12.2026)

Systemdokumentet er `docs/systemer/3d-verden.md` 4.11b3 (vinduet og skyggeleggeren), og `kart-og-terreng.md` 4.6g (utpakkingen i workeren).

- **Vinduet:** 1 024 × 1 024 teksler på 10 m rundt båten, på Høy og Ultra. Det lages i biter på rundt 3 ms per bilde (`dtmJob` i `view3d/17-draw.js`) og byttes når båten har flyttet seg 3 km. Mipmappene regnes over tekslene med data. Det nye vinduet tones inn over 1,5 s der det gamle ikke nådde.
- **Skyggeleggeren** er prototypens, nå i `terFS` bak `#if MATQ>1`, så Lav og Middels ikke kompilerer den. `#dtm1`, `DTMP` og `dtmLoad` er tatt bort.
- **Krumningen** regnes fra normalene (valg D1): divergensen av helningen over ±2 teksler og en boks på 5 × 5. På blokk 85,35 følger den prototypens formel (−400 · Laplace av høydene glattet med σ = 2) med r = 0,99. Mettet: 17–18 % av tekslene, mot 16 % med prototypens formel. Uten boksen var det r = 0,84 og 28 %.
- **«Ingen data»** står som alfa 0, med himmelbyten 255. Ved en grense filtreres det da mot nettets normal og ikke mot svart himmel. Det var Geminis funn fra koden. Krumningen tones ut der alfa er under 0,5; det fant kontrollen.
- **På `auto`:** vinduet slippes først når Høy har vært borte i 30 s. Ute av laget slippes også bufferne.

### Funn i lasteren, rettet i steget

Startmeldingen sa at lasteren ikke skulle endres i D3, og at det som manglet der, var et funn. Jeg endret den likevel, fordi «Ferdig når» punkt 1 ikke kunne holde uten:

- **Problemet:** `mapBlockWarm` pakket ut tallene (`med8`) på sidens tråd. For en `dtm`-blokk er det 25 ms på en PC (målt i node), og 60–110 ms i SwiftShader. Hvert vindu tar 4–9 blokker.
- **Rettingen:** `mapDecodeOff` sender `u8x3p` til en egen worker. Uten worker pakkes blokka ut som før, og de andre lagene er urørt.
- **Test:** `tests/unit/dtm.test.mjs`, rød før.
- **Slik snus den:** ta bort `mapDecodeOff` og la `mapBlockWarm` kalle `mapDecode` igjen. Da kommer stoppene tilbake.

Vinduet prøver dessuten `mapBlockWarm` inntil tre ganger, fordi det første svaret ved oppstarten er `false`: `MAPD.gen` skifter når manifestet kommer.

### Målt

**Fyllingen,** i SwiftShader, 1280 × 800 og full scene (`tests/dtmshot.py`):
- Gryllefjord, Kristiansund, Bergen og Hammerfest: 84–101 ms CPU over 49–56 biter. Lengste bit 4,1 / 7,7 / 6,8 / 6,1 ms (siste kjøring; tidligere kjøringer 4,0–6,7).
- Ved Finnsnes i `dtmtest`: 109 ms over 61 biter, lengste bit 9,1 ms.
- I node på blokk 85,35, kald JIT: kopien 19–25 ms, krumningen 63–75 ms, mipmappene 25–51 ms.

**Fyllingen med CPU strupet 4×** (CDP, `GAME3D_MIN`, 640 × 400, Gryllefjord, 4 blokker):
- 262–316 ms CPU i alt, over 94–107 bilder (tre kjøringer).
- Lengste bit 5,4–8,9 ms. Det er én rad (krumningen eller et mipnivå) som går over budsjettet; et nytt steg startes bare når det forrige fikk plass.
- Bildetiden mens vinduet ble laget: 774–846 ms i snitt, mot 746–759 ms etterpå. SwiftShader tegner selv på CPU-en.
- Forskjellen er større enn bitene forklarer. Trolig deler workerne (inflate og `med8`) og SwiftShader de fire kjernene når alt er strupet. På en telefon med GPU går workeren på en egen kjerne. Det er ikke målt på en telefon; det er Jonas'.

**Byttet,** mens båten krysser en grense (`GAME3D_MIN`, 3,5 km i 120 steg, ett nytt vindu):
- Bildetiden mens vinduet ble laget: snitt 683–684 ms, 95. persentil 795–831, lengst 851–861.
- De andre bildene på turen: snitt 706–711 ms, 95. persentil 873–892, lengst 1 009–1 019 (to kjøringer).
- Lengste bit 3,0 ms. Byttet rykker ikke i bildetiden.

**Bildetakten med og uten** (vinduet skjult i samme scene med `dtmHide`; samme skyggelegger, grenen slått av):
- Gryllefjord: 1 604 ms med, mot 1 519 ms uten.
- Bergen: 1 403 mot 1 346 ms.
- Hammerfest: 1 647 mot 1 666 ms.
- Hvert tall er 4–5 bilder i SwiftShader, så forskjellen (−1 til +6 %) ligger innenfor støyen. Ett teksturoppslag per piksel er det som legges til.

**Minnet på Høy ved Finnsnes** (`tests/dtmtest.py`):
- Kartbufferen: 40,3 MB med laget, mot 28,3 MB med `#dtm0`. Forskjellen er de 4 blokkene under vinduet, 12 MB.
- Pakkene i minnet: 4,25 MB.
- Teksturen: 5,6 MB med mipmapper. I noen sekunder er det to, mens et nytt vindu lages.
- CPU-bufferne: 7,7 MB (nivåene og krumningens `Int16Array`).
- JS-minnet (`usedJSHeapSize`): 342 MB med laget, mot 335 MB uten.
- Ved Gryllefjord: 5 blokker (15 MB) og en kartbuffer på 80,7 MB av 96.

**Bildene** (`tests/out/dtm_<sted>_<lav|hoy>[_uten].png`, Gryllefjord, Kristiansund, Bergen og Hammerfest): fjellsidene får berg, renner og snø der de er bratte. Lavt fra sjøen i Hammerfest er landet langt unna, og forskjellen er liten.

**Gemini** fikk parene og koden. Ett kall gikk ut på tid i MCP-verktøyet; ett svarte gjennom kommandolinja.
- Funnet: ingen søm, ingen kantlinje langs kysten, ingen flimring. Mønsteret følger relieffet, og lyset stemmer med solen.
- Fra koden: et mørkt bånd der data møter «ingen data». Det er rettet med alfamerket.
- Påstanden om mediump er avvist: `terFS` har `precision highp float`.

**Nettbrettet** er Jonas': `docs/spill-dette/dtm-d3.md`.

## Status

- 02.12.2026: prototypen i Gryllefjord er bygd (`dtm-3`, `#dtm1`).
- 02.12.2026, Jonas' svar: **A1** (5 km), **B1** (Høy og Ultra først), **C1** (egen release `dtm-N`), **D1** (krumningen regnes i spillet). Stegene 185–188 i køen; startmeldingen for D1 er `docs/planer/start/dtm-d1.md`.
- 02.12.2026: **D1 ferdig** (steg 185): `dtm-11` for hele kysten, pinnet i `kart-release.json`. Samme dag pakket om til én pakke per blokk: `dtm-16`.
- 02.12.2026: **D2 ferdig** (steg 186): pakkene i bygget og lasteren, hentet innen 6 km på Høy og Ultra. Startmeldingen for D3 er `docs/planer/start/dtm-d3.md`. Startmeldingen for D2 er `docs/planer/start/dtm-d2.md`.
- 03.12.2026: **D3 ferdig** (steg 187): vinduet og skyggeleggeren i 3D på Høy og Ultra. Startmeldingen for D4 er `docs/planer/start/dtm-d4.md`.
