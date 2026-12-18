# Steg 272 · Når er det riktig å kaste loss?

Prøvd med Playwright 1.63.0 og systemets Chromium i skymiljøet. Kommandoen er `python3 tests/run.py smoke omstart innhenting routetest` med kartpakker for hele kysten. Tallene under er fra enkeltkjøringer, med varierende maskinlast.

- **Omstart (#739).** Den gamle testen nådde den nye velgeren, men ventingen gikk ut etter to godkjente sjekker. Den brukte den vanlige opplæringsadressen og tegnet 3D også ved lett kjøring. Den følger nå KYST_LITE og venter på den synlige velgeren. Andre plass må være en annen enn den første. Den sjekker fortsatt brevene, pengene, båten, første tur og loggen. Fem sjekker på 21 sekunder mot avbrudd etter 132.
- **Innhenting.** 14 spilldøgn er omtrent 2,33 døgn på veggklokka. Tidligere kunne simuleringen bli ferdig mens modeller fremdeles lastet. Ved ny innlasting holder prøven klokka med `TAB.held` til den har sett den ekte statuslinja og resttida, så slipper den klokka i en `finally`-blokk. I den første runden fikk `9c75f892229e` ni OK med arbeidsgrenens bygg og ni med bygget til steg 143. Den gamle prøven var grønn på arbeidsgrenen og hadde sviktet på bygget til steg 143. De målingene kom før kontrollen av fristen for å skjule lasteskjermen.
- **Rute (#193).** På det aktuelle kartet er det en grunne i den håndtegnede ruta. Den gamle prøven fikk 47 OK og ventet avgang ved første trykk. Nå må båten bli ved kai med tilbud om Autonav. Først etter «Kast loss likevel» kan en merket rute starte med kartet åpent. 49 OK, inkludert rutesøk, avstand, framdrift og stopp. Ingen automatisk godkjenning av fare i spillet.

Kartknapper og berøring skal fortsatt prøves både stående og liggende. De tunge søkene kjøres én gang. Testen av grunnevarselet er avhengig av kartet. Ved en kartendring må vi måle etappen på nytt og sikre at prøven fortsatt har et kjent farlig eksempel.

## Fristen etter innhenting (#808)

Ved oppvåkning (CPU 4×) og ny start (CPU 8×) er den første målingen med `CATCH_LEFT === 0` etter en positiv resttid starten på fristen. Lasteskjermen må være skjult innen 1,5 sekunder, inkludert uttoningen, og prøven bruker målinger ved eller før fristen selv om den leser av resultatet senere. Prøven måler hvert 100. ms. Sjekkene av tidlig lukking, teksten, fremdriften, resttida og klokka beholdes. Python avbryter hvert løp etter 300 sekunder, regnet fra oppvåkningen eller starten på omlastingen og inkludert ventingen på lasteskjermen. De eksisterende grensene for ventingen på spill og statuslinje ved oppstart gjelder fortsatt.

På `9c75f892229e` utsatte en nettleserprøve spillets faktiske skjuling med 2,50 sekunder i begge løp, etter at `CATCH_LEFT` var null. Begge sjekkene ble likevel grønne, fordi prøven ventet på at skjermen skulle gå før den sjekket. Forsinkelsen ble lagt i nettleseren for før- og etterprøven, uten å endre spillets kode eller klokka.

Med rettingen fikk normal kjøring ni OK. Skjermen var skjult 662 ms etter ferdig avspilling ved oppvåkning og 821 ms ved ny start. Kunstig forsinkelse ga to FEIL, én i hvert løp. Klokka viste null minutters etterslep ved avlesningen, også i de to røde løpene. En separat prøve flyttet testklokka over 300 sekunder og fikk en eksplisitt FEIL og avslutningskode 1 både ved fastlåst avspilling og ved fastlåst omlasting. På det gamle hodet kunne en ferdig avspilling med skjult skjerm først observert etter totalfristen fortsatt bli grønn.

I oppfølgingen fikk omstart 5 OK og ruteprøven 49 OK. En egen nettleserprøve lagret de gamle pengene og logglinja i `kystfiske_v2` før omstart og bekreftet at den aktive lagringen ble erstattet. Det ordinære løpet sjekker fortsatt ny hjemhavn, penger og logg i spillet. De to Playwright-ventingene ved velger og grunnevarsel gir fortsatt rødt via runneren ved tidsavbrudd. Ved normal oppstart her var innhentingsteksten synlig etter 27–29 sekunder fra omlasting med 8× CPU-struping. Merknaden om 90-sekundersgrensen på tregere Actions-maskiner er foreløpig bare vurdert med lokal måling.

Et separat bygg av `origin/ccr-5e1ba2f4-pusvyd` på `62a130cb6212` ga også ni OK i normal innhenting, med 828 ms ved oppvåkning og 742 ms ved ny start. Samme forsinkelse ga FEIL i begge løp også på dette bygget. Omstart ga 5 OK og ruteprøven 49 OK på begge bygg.

### Berørte systemer

- Prøven leser resttida og klokka fra `ui/08-actions.js`, statuslinja fra `ui/11-boot.js` og skjulingen fra `ui/02-format-state.js` og `src/styles.css`. Før- og etterprøven påvirket bare nettleserens skjuling av lasteskjermen.
- `tests/run.py` leser fortsatt de samme sjekknavnene og `OK`/`FEIL` fra innhentingsprøven. Ved totalfristen får runneren også en eksplisitt avslutningskode 1. Regresjonen bruker den konkrete feilmeldingen til å sammenligne med tidligere feil. Måleverdiene i fristmeldingene kan derfor gi en ny sammenligning, og totalfristen har egne sjekktekster for de to løpene.
