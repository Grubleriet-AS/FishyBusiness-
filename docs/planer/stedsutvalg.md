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

Legg til `KYST_MERKE=autonav2` i Bud-prøven med et bygg som har styringen. I en akselerert prøve kunne tretti spillminutter gå før søket etter bane rakk å svare. Da tok den gamle styringen over. Mens søket pågår får det nå samme tid per bilde som ved ny ruteberegning. Spillets tidsgrense og klokka går fortsatt.

Hver seilte etappe skal ha minst ett steg med aktiv bane og levende båtmodell når denne prøven er bestilt. `styrTicks` viser antallet. Det sier ikke at den nye styringen hadde kontroll hvert sekund. Uten valg av Autonav 2 brukes fremdeles de vanlige kravene. Et søk alene prøver ingen styring.

Med prøvebygg 29df7d2cdbbe og ny styring ved Bud fikk modellen en bane ut og inn. Innseilingen tok 9 spillminutter uten registrerte treff. Uten valget tok den 11 med treff i sjømerket. Før søket fikk tid var styringen aktiv på ingen av de to etappene i en lokal måling med valget på. For å etterprøve vakten, sett `styrTicks:0` i stedet for `styrTicks:I.styrTicks` i en lokal kopi. Det skal gi rødt også når bare innseilingen mangler dekning.
