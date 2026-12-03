# Steg 187, DTM D3: detaljkartet i 3D

Les `docs/planer/dtm-detaljkart.md` (planen med Jonas' valg A1, B1, C1 og D1, «D1 bygd» og «D2 bygd»), `docs/systemer/kart-og-terreng.md` 4.6g (laget `dtm`, `dtmBlock`, `dtmAt`, `dtmStream`), `docs/systemer/3d-verden.md` 4.11b2 (fjellsidene) og prototypen i `view3d/17-draw.js` (`DTMP`, `dtmLoad`, `#dtm1`) og `terFS` i `view3d/01-shaders.js` (`uDOn`, `uDtm`, `uDRect`, `TEXTURE4`).

Dataene er i bygget for hele kysten fra D2 (`python3 tools/map/release.py`, `python3 tools/map/game.py`, `node build.mjs`; releasen `dtm-16`, én pakke per blokk på 10 km). `dtmStream` henter pakkene innen 6 km fra visningen på Høy og Ultra, men pakker dem ikke ut. `dtmBlock(bx, by)` gir de tre planene (3 MB) eller `null`.

**Ferdig når:**
1. Et vindu på 1024 × 1024 teksler (10 km på 10 m) rundt båten fylles fra blokkene i tidsbiter, som `LMTEX`/`lmStep`, uten å stoppe et bilde mer enn noen få ms. Det byttes når båten har flyttet seg rundt 3 km, og har mipmapper. Fyllingen er målt med CPU strupet 4×.
2. Prototypens skyggelegger blir den ekte, ikke bak `#dtm1`, og bare på Høy og Ultra:
   - normalen fra vinduet, himmellyset og berget i det bratte;
   - krumningen regnes fra normalene i vinduet (valg D1);
   - der det ikke er data (himmelbyten 0, utenfor vinduet), og mot kanten av vinduet, gjelder nettets normal med en myk overgang.
3. Lav og Middels tegner som før. `gfxtest`, `dbg23o` og `sunshot` er grønne, og en ny `tests/dtmshot.py` tar bilder før og etter i Gryllefjord, Bergen og Hammerfest.
4. Bildetakten i SwiftShader med og uten laget er målt. Det rykker ikke når vinduet byttes (målt i bildetiden mens båten krysser en grense).
5. Minnet på Høy ved Finnsnes med vinduet (blokkene i kartbufferen og teksturen) står i planen.

Merk: `#dtm1` og `DTMP` tas bort når den ekte skyggeleggeren er inne. Lasteren skal ikke endres i D3; det som mangler der, er et funn. Bildene går til `ask_gemini` før og etter (`/gemini`), og nettbrettet er Jonas' (`docs/spill-dette/`).
