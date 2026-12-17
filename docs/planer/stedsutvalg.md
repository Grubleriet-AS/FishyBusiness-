# Steg 276 · Hva ble faktisk seilt?

Ved prøving av én kai kunne en skrivefeil gi null steder og grønne påstander om hele kysten. Sto en riktig id sammen med en feil, prøvde den bare den riktige uten å si fra. Kjøreren skal si hvilken id den ikke kjenner. Bare steder som blir valgt bort, eller bare steder som avviser alle båter, gir heller ingen seilprøve. Ugyldig utvalg gir kode 2. En gjennomført prøve med feil gir kode 1 og skriver fortsatt FEIL, som tests/run.py leser.

Seilasen ut og prøven av innseilingen er to forskjellige simuleringer. Innseilingen starter på sjøen utenfor stedet som testes. Spillet sjekket hver etappe i begge retninger, men prøven beholdt bare antall etapper over land på vei ut. Nå følger overLand også med i inn. En tur med sluttstatus må ha et målt nulltall for å bestå. Et rent rutesøk uten seilas får ingen godkjenning av sjøveien basert på et tomt svar.

## Slik gjentas prøven

Bruk et bygg med kartpakkene for hele kysten og KYST_LITE=1. Sett KYST_DIST til bygget om det ligger utenfor dist-vec.

- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes,ukjent python3 tests/allesteder.py` må avvise ukjent.
- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes,mN411 python3 tests/allesteder.py` prøver Finnsnes og Stamsund. Kontroller både antall steder og antall ruter. Med standardvalgene skal to steder med vellykket inn- og utseiling gi fire kontroller av etapper over land.
- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes KYST_ALLE_ROUTE=1 python3 tests/allesteder.py` prøver å finne ruter. Den skal ikke si at båten seilte dem.

I tillegg ble det satt inn et svar med bare et utelatt sted og en kunstig landkryssing kun ved retur, i egne lokale prøver. Ingen spillfiler, kart eller lagringer ble endret. De lokale avgangene er stikkprøver. En skade i en annen kjøring, som #141, må fremdeles undersøkes med sine vilkår.

## Ankomst og kontakt med hindringer

`KYST_ALLE=ports KYST_ALLE_ID=mM212 KYST_ALLE_H=21.17 python3 tests/allesteder.py` prøver Bud med kyst21. I lokalt bygg med kartpakkene, frø 1 og sjøkartnull viste den første prøven to ankomster og ingen etappe over land. Likevel hadde innseilingen et treff i 2,2 knop. Det lå i inn.hits i JSON-fila. Den vanlige utskriften nevnte det ikke.

Nå viser linjene som starter med `kontakt:` sted, retning, starttid i timer fra prøvens utgangspunkt, treff med fart i knop, antall registrerte fartøykollisjoner og utdrag av loggen. I Bud viste spillets egen logg «Smell i sjømerket, 2,2 knop. Skrammer i malingen.» Koden `merke` alene kan også bety en brupilar eller vindturbin. Treff ved kai omfatter også berøringer som fenderne tar. Et treff betyr ikke nødvendigvis skade.

Tallet gjelder etapper med minst én registrert kontakt. Historikken per etappe er begrenset, og testen kan ikke bevise at hele skroget har vært fritt for alle hindringer. Det gamle kravet om ankomst uten grunnstøting eller alvorlig skade står uendret. Delkjøringer skriver hver sin fil, og må vurderes sammen. Sammenlign med stedene i det aktuelle bygget før det sies at hele utvalget er dekket.

## Prøv den nye styringen uttrykkelig

Legg til `KYST_MERKE=autonav2` i Bud-prøven med et bygg som har styringen. I en akselerert prøve kunne tretti spillminutter gå før søket etter bane rakk å svare. Da tok den gamle styringen over. Mens søket pågår gir testen 250 millisekunder til hvert modellsteg på 0,25 sekund. Modellen ganger selv med spillfarten. Ved Narvik verft ga 40 millisekunder for lite tid, og prøven viste bare aktivitet på innseilingen. Spillets tidsgrense og klokka går fortsatt.

Hver seilte etappe skal ha minst ett steg med aktiv bane og levende båtmodell når denne prøven er bestilt. `styrTicks` viser antallet. Det sier ikke at den nye styringen hadde kontroll hvert sekund. Uten valg av Autonav 2 brukes fremdeles de vanlige kravene. Et søk alene prøver ingen styring.

Med prøvebygg 29df7d2cdbbe og ny styring ved Bud fikk modellen en bane ut og inn. Innseilingen i sluttprøven tok 8 spillminutter uten registrerte treff. Uten valget tok den 11 med treff i sjømerket. Før søket fikk tid var styringen aktiv på ingen av de to etappene i en lokal måling med valget på. For å etterprøve vakten, sett `styrTicks:0` i stedet for `styrTicks:I.styrTicks` i en lokal kopi. Det skal gi rødt også når bare innseilingen mangler dekning.

## Elleve steder der første kjøring registrerte kontakt

Bygg 29df7d2cdbbe, Playwright 1.63.0 med systemets Chromium. Samme bygg, frø, dybdegrunnlag ved sjøkartnull, starttid, vind og båt (kyst21) med og uten `KYST_MERKE=autonav2`. Én separat kjøring per sted og innstilling. Bruk `KYST_ALLE=ports` og sett `KYST_ALLE_ID` og `KYST_ALLE_H` etter kolonnene Id og Timer. Med ny styring fikk hver av de 22 etappene utslag på styrTicks, ingen kontakt i hits eller clash, og begge ankomster lyktes ved hvert sted. Den gamle styringen ga kontakt ved 9 av de 11 stedene da vi gjentok prøven. Ingen kontakt ved Skjeberg eller Træna i gjentakelsen.

| Sted | Id | Timer | Mål | Gammel ut/inn, min | Kontakt, knop | Ny valgt ut/inn, min | Kontakt, knop | Med ny styring |
|---|---|---|---|---|---|---|---|---|
| Havøysund | mTF70 | 5.65 | Måsøy utstyrsbutikk | 104/9 | kai 1.5 | 93/10 | – | 2/2 |
| Ramberg | mN2350 | 20.47 | Fredvang | 24/13 | kai 0.6, kai 0 | 19/10 | – | 2/2 |
| Bud | mM212 | 21.17 | Molde verft | 124/11 | merke 2.2 | 105/8 | – | 2/2 |
| Narvik verft | sv848971_456929 | 188.4 | Harstad verft | 397/8 | kai 0 | 411/9 | – | 2/2 |
| Vannvåg | mT1094 | 10.77 | Vannvåg verft | 49/7 | merke 1.8 | 50/9 | – | 2/2 |
| Skjervøy | mT82 | 31.97 | Skjervøy verft | 32/13 | kai 2.9, kai 2.9 | 27/13 | – | 2/2 |
| Fredvang | mN439 | 32.72 | Ramberg | 23/8 | kai 2.5, kai 0.3 | 19/10 | – | 2/2 |
| Bøvågen | mH85 | 56.42 | Manger verft | 45/15 | merke 1.9 | 50/9 | – | 2/2 |
| Kvitsøy | mR960 | 106.92 | Skudeneshavn | 63/12 | merke 1.8 | 64/14 | – | 2/2 |
| Skjeberg verft | sv532088_1482291 | 179.08 | Sponvika verft | 45/8 | – | 45/9 | – | 2/2 |
| Træna utstyrsbutikk | sb623865_666688 | 184.5 | Træna verft | 30/10 | – | 18/8 | – | 2/2 |

Ut er turen til målet. Inn er en egen innseiling til startstedet fra sjøen, med startpunkt hentet fra utseilingen når det går. Det kan være ulikt mellom de to styringene. Samlet tok prøvene 1 050 mot 1 010 spillminutter. Fire av elleve par tok lengre tid med ny styring. Farten som står ved en kontakt er avrundet til én desimal, også når den vises som null.

Stedene ble valgt etter registrert kontakt på arbeidsgrenen i en sammenhengende kystprøve. Dette er en målrettet gjentakelse med fersk tilstand ved hvert sted. Tallene kan ikke brukes som treffrate for kysten, og ett forsøk er for lite til å bedømme fart eller regularitet generelt. Prøven går via draftWay og depart, uten spillerens trykk i plotteren. Den måler heller ikke ventetid på spillerens enhet, manuelle ruter, Hopp eller terrenget i 3D.
