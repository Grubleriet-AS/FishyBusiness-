# Steg 276 · Hva ble faktisk seilt?

Ved prøving av én kai kunne en skrivefeil gi null steder og grønne påstander om hele kysten. Sto en riktig id sammen med en feil, prøvde den bare den riktige uten å si fra. Kjøreren skal si hvilken id den ikke kjenner. Bare steder som blir valgt bort, eller bare steder som avviser alle båter, gir heller ingen seilprøve. Ugyldig utvalg gir kode 2. En gjennomført prøve med feil gir kode 1 og skriver fortsatt FEIL, som tests/run.py leser.

Seilasen ut og prøven av innseilingen er to forskjellige simuleringer. Innseilingen starter på sjøen utenfor stedet som testes. Spillet sjekket hver etappe i begge retninger, men prøven beholdt bare antall etapper over land på vei ut. Nå følger overLand også med i inn. En tur med sluttstatus må ha et målt nulltall for å bestå. Et rent rutesøk uten seilas får ingen godkjenning av sjøveien basert på et tomt svar.

## Slik gjentas prøven

Bruk et bygg med kartpakkene for hele kysten og KYST_LITE=1. Sett KYST_DIST til bygget om det ligger utenfor dist-vec.

- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes,ukjent python3 tests/allesteder.py` må avvise ukjent.
- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes,mN411 python3 tests/allesteder.py` prøver Finnsnes og Stamsund. Kontroller både antall steder og antall ruter. Med standardvalgene skal to steder med vellykket inn- og utseiling gi fire kontroller av etapper over land.
- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes KYST_ALLE_ROUTE=1 python3 tests/allesteder.py` prøver å finne ruter. Den skal ikke si at båten seilte dem.

I tillegg ble det satt inn et svar med bare et utelatt sted og en kunstig landkryssing kun ved retur, i egne lokale prøver. Ingen spillfiler, kart eller lagringer ble endret. De lokale avgangene er stikkprøver. En skade i en annen kjøring, som #141, må fremdeles undersøkes med sine vilkår.
