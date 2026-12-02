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
  - Med 5 km rundt 1 GB.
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

- Dekningen til Nasjonal høydemodell langs hele kysten og på øyene. Den er laserbasert; der den mangler, gir flisa ingenting og nettet gjelder. Det måles i D1.
- Hvor lang tid og hvor mange forespørsler Geonorge tåler for hele kysten. Gryllefjord, 625 km² på 5 m, tok 48 s.
- At 10 m er nok nær kameraet. Bildene fra sjøen viser bløte kanter innen rundt 1 km; D4 avgjør om det trengs 5 m der.
- Bildetakten og minnet på en telefon. Bare Jonas kan måle det.

## 7. Hva planen ikke gjør

- Endrer ikke geometrien (nettene, fysikken, silhuetten). Det er normaler og farge, ikke nye høyder. Silhuetten mot himmelen er fortsatt 25 m.
- Svalbard og øyene langt ute kommer bare med hvis høydemodellen dekker dem.
- Kartplotteren (2D) får ikke detaljkartet.

## Status

- 02.12.2026: prototypen i Gryllefjord er bygd (`dtm-3`, `#dtm1`).
- 02.12.2026, Jonas' svar: **A1** (5 km), **B1** (Høy og Ultra først), **C1** (egen release `dtm-N`), **D1** (krumningen regnes i spillet). Stegene 185–188 i køen; startmeldingen for D1 er `docs/planer/start/dtm-d1.md`.
