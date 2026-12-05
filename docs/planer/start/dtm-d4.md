# Steg 188, DTM D4: detaljkartet, utseendet

Les `docs/planer/dtm-detaljkart.md` (planen med Jonas' valg A1, B1, C1 og D1, og «D1 bygd», «D2 bygd» og «D3 bygd» med målingene), `docs/systemer/3d-verden.md` 4.11b3 (vinduet `DTMW` og skyggeleggeren) og 4.11b2 (fjellsidene, relieffet som er av), og koden: `terFS` i `view3d/01-shaders.js` (blokken `#if MATQ>1` med `uDtm`, `uDRect`, `uDOld`, `uDFade`) og `dtmJob` i `view3d/17-draw.js` (krumningen regnet fra normalene).

Dataene er i bygget for hele kysten (`python3 tools/map/release.py`, `python3 tools/map/game.py`, `node build.mjs`; releasen `dtm-16`). Vinduet tegnes på Høy og Ultra fra D3. `tests/dtmshot.py` tar bilder med og uten vinduet i Gryllefjord, Bergen og Hammerfest (lavt over sjøen og fra drone, `G3._debug.dtmHide` skjuler det i samme bilde). `tests/terrshot.py` tar stikkprøvene per årstid.

**Ferdig når:**
1. Kantene mellom snø og berg nær kameraet er skarpere enn 10 m-tekslene: detaljen fra 4.11b2 (eller tilsvarende) bare innenfor bergflatene fra vinduet, innen rundt 1 km. Før og etter fra samme sted, klokkeslett og frø.
2. Hvor mye bart berg det er om høsten, er sjekket mot satellittfargen og arealdekket `cover` (bart fjell, ur, vidde): berget fra vinduet legges ikke der `cover` sier vegetasjon og satellitten er grønn, og bergets farge hentes fra satellitten der den finnes.
3. Stikkprøver i Lofoten, på Senja, i Bergen og i Finnmark (vinter og høst, `/stikkprove`), og ett `ask_gemini`-kall med bildene før og etter.
4. Bildetakten på Høy i SwiftShader er målt før og etter, og `gfxtest`, `dbg23o` og `sunshot` er grønne.
5. `docs/spill-dette/dtm-d4.md` sier hva Jonas skal se på nettbrettet (og hva D3 ikke rakk å få sett der: `docs/spill-dette/dtm-d3.md`).

Merk: Lav og Middels skal tegne som før; skyggeleggerens blokk er bare i `MATQ 2`. Lasteren og vinduet endres ikke i D4; det som mangler der, er et funn.
