# Steg 186, DTM D2: detaljkartet inn i bygget og lasteren

Les `docs/planer/dtm-detaljkart.md` (planen, Jonas' valg A1, B1, C1 og D1, og «D1 bygd» med målingene), hodet i `tools/map/dtm.py` («THE LAYER 'dtm'»: tre byte per teksel, tre plan gjennom medianprediktoren, 0 i himmelbyten er ingen data), `docs/systemer/kart-og-terreng.md` 4.6f (laget `fin`, mønsteret som følges) og `tools/map/kart-release.json` (pinnen `dtm`).

Releasen er `dtm-16` (pinnen `"dtm"`; 2 055 pakker, én per blokk på 10 km, median 0,69 MB, 1 380 MB i én tar-fil): `manifest.json` (laget, pakkene med `tile`, `block`, `box` og tar-fila de ligger i, målingene per flis), `plan.json` og pakkene i `dtm-packs-<i>.tar` (`packs/dtm-bx-by-<hash>.wasm`, KMP1, `kind` `dtm`). Lasteren slår opp pakkene per flis på 50 km (`MAPD.byTile`); `dtm` trenger et oppslag per blokk. Hent med `curl` eller `requests` fra den offentlige adressen (`https://github.com/<repo>/releases/download/<tag>/<fil>`); `gh release download` bruker GraphQL og virker ikke i skyøkta.

**Ferdig når:**
1. `release.py` henter releasen `dtm` som `kart-release.json` peker på, og `game.py` legger `dtm`-pakkene og laget `dtm` i manifestet i `dist/map` (hele kysten når releasen er hentet; uten den bygger alt som før).
2. `core/01b-mapdata.js` kjenner typen `u8x3p` og laget `dtm` (u8 × 3, ikke høyder): en enhetstest i `tests/unit/` leser en ekte pakke fra releasen og får de samme bytene som `dtm.py` (normalen og himmelbyten i en kjent blokk, 0 der det ikke er data).
3. Pakkene hentes bare på Høy og Ultra (valg B1), innen rundt 6 km fra båten, som `fin` (`finStream` i `view3d/04-vec-packs.js`), og ingenting på Lav og Middels: en test som `fintest.py` viser det. `src/pwa/sw.js` behandler dem som de andre kartpakkene.
4. Minnet på Høy ved Finnsnes og hvor mye som hentes per sted (Bergen, Senja, Hammerfest) er målt og står i planen.
5. Spillet tegner ikke laget ennå; det gjør D3.

Merk: `src/js/core/` er `middels` i `tools/ci/risiko.py`. Enhetstestene (`node tests/unit/run.mjs`) skal være grønne før steget er ferdig.
