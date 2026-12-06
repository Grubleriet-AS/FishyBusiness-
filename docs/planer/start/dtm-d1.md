# Steg 185, DTM D1: detaljkartets data for hele kysten

Les `docs/planer/dtm-detaljkart.md` (planen, Jonas' valg A1, B1, C1 og D1), `docs/systemer/3d-verden.md` 4.11b2 og `tools/map/dtm.py` med `.github/workflows/dtm.yml` (prototypen: `dtm-3`, Gryllefjord).

**Ferdig når:**
1. Lisensen for Nasjonal høydemodell (WCS `wcs.hoyde-dtm-nhm-25833`, `nhm_dtm_topo_25833`) er lest på Geonorge eller Kartverket, og kilden og lisensen står i planen og der spillet oppgir kildene for kartdataene.
2. `dtm.yml` henter alle kystflisene (land innen 5 km fra sjøen) i deler side om side, uten å feile på en enkelt flis, og lager releasen `dtm-N` med KMP1-pakker for laget `dtm` (tre byte per teksel på 10 m: normal x, normal z og himmellys), blokker på 10 km.
3. Størrelsen per flis og totalt, dekningen per flis og tiden mot Geonorge står i planen.
4. En enhetstest av bakingen er grønn og ble sett rød først: normalen på et kjent skråplan og himmellyset i en kunstig dal.
5. `kart-release.json` peker på `dtm-N`. Spillet leser ikke laget ennå; det er D2.

Merk: Geonorge er stengt fra skyøkta. Alt hentes i workflowen, og loggen leses med `gh api .../actions/runs/<id>/logs`. Releasen lastes ned med `curl` fra den offentlige adressen, fordi `gh release download` bruker GraphQL.
