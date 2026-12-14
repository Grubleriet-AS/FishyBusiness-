# OV2b: De første ti minuttene, åtte sider (steg 247)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet er godkjent av Jonas 14.12.2026; «Avgjort av økta 14.12.2026» punkt 1 setter dette steget foran 242). OV1 og OV2 er bygd, og Magnus' «?» i hver meny (PR #636) er flettet inn: les «Bygd i OV1» og «Bygd i OV2» i planen og «Appen bygd om (OV2)» i `docs/systemer/opning-og-veiledning.md` først. `line-staatid` har alt `flater: ["redskap"]` og `baatene-side-om-side` `["fartoy"]` (Magnus).

## Ferdig når

1. Åtte nye sider står i `src/handbok/`, én for hver av flatene en ny spiller møter: skuffen `lever`, `is`, `fiske`, `last`, og appene `vaer`, `guide`, `kvote`, `regler`. Hver har feltet `flater` med sin flate, begge språk, og `OPPSLAG.forFlate(<flate>)` gir den riktige siden for alle åtte (sjekk i `tests/unit/hbsok.test.mjs`, sett rød før sidene fantes). Telleren «menyene uten side» i `node tests/unit/run.mjs handbok` går fra 43 til 35 (av 45), og «?» på de åtte menyene er ikke lenger grå (Magnus' `HJQ` i `ui/07e-hjelpknapp.js` leser `flater` selv; `tests/hjelpknapptest.py` grønn).
2. Hver påstand har et opphav (planens «Kontrollesingen»): et tall er et merke (`[[nøkkel]]`; en ny nøkkel i `core/18-fakta.js` har en sjekk i `tests/unit/handbok.test.mjs`), en påstand om hvordan noe virker er lest i koden, og ekte regelverk har kilden i `kilde`. Et tall som følger året (kvotene), leses fra `yearQuota(yearH(S.t / 60))` og er sjekket i to ulike år.
3. En fersk agent har kryssjekket sidene mot koden og fant ingenting som står igjen; det som ikke kunne bekreftes, er strøket. Meldingen til Jonas sier hvor mange sider som ble sjekket, hva som ble rettet og hva som ble strøket.
4. Søkeprøven i `tests/unit/hbsok.test.mjs` har minst ett spørsmål per ny side, skrevet slik en ny spiller ville spurt («hvor leverer jeg fisken», «hvorfor er lasterommet fullt»), og riktig side står først for hvert. De nye sidene av typen `sporsmaal` og `veivalg` står i `VANLIGE` (`ui/07d-oppslag.js`) i den rekkefølgen en ny spiller møter dem.
5. Sidene er sett i appen i begge formater (800×1280 og 1280×800), med tallene fylt inn og ingen `[[` igjen (`tests/hbtest.py` grønn).

## Les

- `docs/planer/handbok-oppslagsverk.md`: «Kontrollesingen (V2)», «Samordnet med Magnus» (flatene og hvorfor disse åtte), «Tall som skifter med året», «Avgjort av økta 14.12.2026».
- `src/handbok/LES.md`: sideformatet, med `flater`, `**fet**` og `[[side-id]]` (lenke; aldri punktum, et tallmerke har alltid punktum).
- `src/js/core/18-fakta.js`: nøklene som finnes (`baat.*`, `staa.*`, `tid.*`); nye legges der.
- Systemdokumentene for flatene: `havner-og-mottak.md` og `priser-og-salg.md` (levering, sluttseddelen, inndragning), `redskap.md` og `fiskerimodellen.md` (fiske, juksa), `baater.md` (lasterommet: #633 14.12.2026 gjorde rommet til sløyd vekt pluss is, `lotRoom` og `holdLoad` i `core/05-vessels.js`; kvoten, prisen og bestillingene i rund vekt), `vaer-og-hav.md` (Vær-appen, bølgegrensene), `kvoter-og-regler.md` (Kvote og Regler), Fiskeguiden i `ui/06f-fishguide.js`.
- Isen: `iceRate`, `iceReady` og `lotIce` i `core/05-vessels.js`, og isen på mottaket (`S.iceFree` for første fylling).

## Oppgaven

1. **Kartlegg** for hver flate hva en ny spiller ser og lurer på der (les flatens kode, og tilbakemeldingene fra spillerne: `python3 tools/feedback/agent.py` for «første tur» og «levering»). Skriv ned spørsmålene først; de blir søkeprøven.
2. **Skriv sidene**, korte: svaret først (`sporsmaal`), eller hva flaten er og hva man gjør der (`fakta`). Lenk til hverandre med `[[side-id]]` der det hjelper (is → lasterom, levering → kvote). Ingen priser for ekte penger eller 💎, og ingen formler bak fangst og fiskelykke.
3. **Nøklene** som trengs (for eksempel isen per kg fisk, minstemålene, bølgegrensa båten styrer etter) legges i `core/18-fakta.js` med en sjekk. Bølgegrensa: koden har flere (`risk[0]`, `risk[1]`, `seaLim`, driftsplanens 95 %); les ut hvilken spilleren styrer etter før den får en nøkkel, ellers stå over.
4. **Kontrollesingen:** én fersk agent får sidene og koden (ikke øktas oppsummering) og leter etter påstander som ikke stemmer, mangler opphav, eller sier noe annet på engelsk enn på norsk.
5. **Søkeprøven** utvidet, sett rød før sidene kom.

## Regler som gjelder

- Ingen endring i appen utover `VANLIGE`; «?» på menyene er Magnus' (steg 244, PR #636, flettet 14.12.2026), og blir aktiv av seg selv når en side har menyen i `flater`.
- Begge språk alltid; et merke for hvert tall.
- Patchnotat bare om sidene merkes i spillet (en egen fil i `src/js/ui/phone/patch/`).
- Jonas har ikke iPhone: si «ikke prøvd på iPhone».
- Sjekk nye filer for usynlige tegn før bygget (skriveverktøyet kan gjøre `\uXXXX` om til selve tegnet).
