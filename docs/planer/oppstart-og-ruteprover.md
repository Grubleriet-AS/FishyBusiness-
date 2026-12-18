# Steg 272 · Når er det riktig å kaste loss?

Prøvd med Playwright 1.63.0 og systemets Chromium i skymiljøet. Kommandoen er `python3 tests/run.py smoke omstart innhenting routetest` med kartpakker for hele kysten. Tallene under er fra enkeltkjøringer, med varierende maskinlast.

- **Omstart (#739).** Den gamle testen nådde den nye velgeren, men ventingen gikk ut etter to godkjente sjekker. Den brukte den vanlige opplæringsadressen og tegnet 3D også ved lett kjøring. Den følger nå KYST_LITE og venter på den synlige velgeren. Andre plass må være en annen enn den første. I første runde sjekket den brevet, pengene, båten, første tur og loggen. Fem sjekker på 21 sekunder mot avbrudd etter 132. Se den utvidede lagringsprøven nedenfor.
- **Innhenting.** 14 spilldøgn er omtrent 2,33 døgn på veggklokka. Tidligere kunne simuleringen bli ferdig mens modeller fremdeles lastet. Ved ny innlasting holder prøven klokka med `TAB.held` til den har sett den ekte statuslinja og resttida, så slipper den klokka i en `finally`-blokk. I den første runden fikk `9c75f892229e` ni OK med arbeidsgrenens bygg og ni med bygget til steg 143. Den gamle prøven var grønn på arbeidsgrenen og hadde sviktet på bygget til steg 143. De målingene kom før kontrollen av fristen for å skjule lasteskjermen.
- **Rute (#193).** På det aktuelle kartet er det en grunne i den håndtegnede ruta. Den gamle prøven fikk 47 OK og ventet avgang ved første trykk. Nå må båten bli ved kai med tilbud om Autonav. Først etter «Kast loss likevel» kan en merket rute starte med kartet åpent. 49 OK, inkludert rutesøk, avstand, framdrift og stopp. Ingen automatisk godkjenning av fare i spillet.

Kartknapper og berøring skal fortsatt prøves både stående og liggende. De tunge søkene kjøres én gang. Testen av grunnevarselet er avhengig av kartet. Ved en kartendring må vi måle etappen på nytt og sikre at prøven fortsatt har et kjent farlig eksempel.

## Fristen etter innhenting (#808)

Ved oppvåkning (CPU 4×) og ny start (CPU 8×) er den første målingen med `CATCH_LEFT === 0` etter en positiv resttid starten på fristen. Lasteskjermen må være skjult innen 1,5 sekunder, inkludert uttoningen, og prøven bruker målinger ved eller før fristen selv om den leser av resultatet senere. Prøven måler hvert 100. ms. Sjekkene av tidlig lukking, teksten, fremdriften, resttida og klokka beholdes. Python avbryter hvert løp etter 300 sekunder, regnet fra oppvåkningen eller starten på omlastingen og inkludert ventingen på lasteskjermen. Ved ny start skalerer bare ventingen på statuslinja med `TIDSFAKTOR` fra `tests/_env.py` (90 s lokalt, 180 s med faktor 2). Den deler totalfristen med resten av løpet.

På `9c75f892229e` utsatte en nettleserprøve spillets faktiske skjuling med 2,50 sekunder i begge løp, etter at `CATCH_LEFT` var null. Begge sjekkene ble likevel grønne, fordi prøven ventet på at skjermen skulle gå før den sjekket. Forsinkelsen ble lagt i nettleseren for før- og etterprøven, uten å endre spillets kode eller klokka.

Med rettingen fikk normal kjøring ni OK. Skjermen var skjult 662 ms etter ferdig avspilling ved oppvåkning og 821 ms ved ny start. Kunstig forsinkelse ga to FEIL, én i hvert løp. Klokka viste null minutters etterslep ved avlesningen, også i de to røde løpene. En separat prøve flyttet testklokka over 300 sekunder og fikk en eksplisitt FEIL og avslutningskode 1 både ved fastlåst avspilling og ved fastlåst omlasting. På det gamle hodet kunne en ferdig avspilling med skjult skjerm først observert etter totalfristen fortsatt bli grønn.

Ved `4d4e6e24d881` fikk omstart 5 OK og ruteprøven 49 OK. En egen nettleserprøve lagret de gamle pengene og logglinja i `kystfiske_v2` før omstart og bekreftet at den aktive lagringen ble erstattet. Det ordinære løpet sjekket da bare ny hjemhavn, penger og logg i spillet. De to Playwright-ventingene ved velger og grunnevarsel gir fortsatt rødt via runneren ved tidsavbrudd. Ved normal oppstart her var innhentingsteksten synlig etter 27–29 sekunder fra omlasting med 8× CPU-struping. Dette var før ventetiden ble skalert.

Et separat bygg av `origin/ccr-5e1ba2f4-pusvyd` på `62a130cb6212` ga også ni OK i normal innhenting, med 828 ms ved oppvåkning og 742 ms ved ny start. Samme forsinkelse ga FEIL i begge løp også på dette bygget. Omstart ga 5 OK og ruteprøven 49 OK på begge bygg.

## Prøvd på nytt 18. desember 2026

Spill fra `efc20c0e4ee3`, vanlig bygg `4a6629c0ba55` med 2 821 kartpakker, Chromium og Playwright 1.63.0. Kjør `node build.mjs` på spillversjonen. Sett `KYST_DIST` til den bygde mappa, `KYST_NOHIST=1` og `KYST_SEED=1`. Kjør `python3 tests/run.py smoke` med ett testnavn om gangen. Bruk `KYST_TIDSFAKTOR=2` for `innhenting` for å prøve samme ventefrist som på GitHub. Feilforsøkene brukte egne kopier av bygget og `KYST_LITE=1` med hvert skript direkte.

**Rute.** 49 OK uten sidefeil. Berøring og kartknapper ble prøvd liggende (1 293 × 830) og stående (915 × 1 208). Ved grunnevarslet lå båten ved kai uten aktiv plan og fikk tilbud om Autonav. «Kast loss likevel» startet en merket rute med plotteren åpen. Rutesøket og grunnevarslet ble prøvd én gang, liggende.

**Feilforsøk med fjernet grunnevarsel (#193).** I en egen kopi av spillet med hele kysten ble `if (bad.length)` endret til `if (false && bad.length)` i `src/js/ui/08-actions.js`. Da kunne båten starte den håndtegnede ruta over grunna uten å spørre spilleren. [Resultatene fra forsøket](https://github.com/Grubleriet-AS/FishyBusiness-/pull/808#issuecomment-7850189121) viser forskjellen mellom de to versjonene av `tests/routetest.py`.

| Prøve med feilen | Resultat | Hva prøven målte |
|---|---|---|
| Arbeidsgrenen | 48 OK, 0 FEIL, kode 0 | Båten startet og plotteren sto åpen. Prøven godtok at varselet manglet. |
| #808 | Tidsavbrudd (`TimeoutError`), kode 1 | Knappen «Kast loss likevel» (`#modal #hzGo`) ble ikke synlig innen 10 sekunder. |

Ruteprøven er identisk i `4d4e6e24d881` og `c3e12cf42f7c`. Med varselet på plass krever den både at båten venter på spillerens valg og at den deretter starter som beskrevet over. [Jonas godkjente de endrede sjekkene for #193 og #739](https://github.com/Grubleriet-AS/FishyBusiness-/pull/808#issuecomment-7850229443) 18. desember 2026.

**Omstart.** Et nytt spill i Myre ble lagret med 99 999 kr og «før omstart» i loggen. Prøven leste disse verdiene fra `kystfiske_v2`. Da stedsvelgeren åpnet, viste den lagrede fila 2 000 kr, ingen hjemhavn og ingen gammel logglinje. Etter valg av Andenes og «Ta over båten» var den nye hjemhavna lagret. Etter omlasting var samme hjemhavn og beløp i bruk, uten den gamle logglinja. 9 OK.

Fjern bare `save()` mellom `LETTER.read = true` og `refreshAll()` i `reset` i en isolert kopi av `ui/08-actions.js`. Med feilen ga `4d4e6e24d881` 5 OK. Den nye prøven ga 8 OK, én FEIL og kode 1. Ved åpning av stedsvelgeren lå Myre, 99 999 kr og den gamle logglinja fortsatt i lagringen. Valget av Andenes skrev senere over den. Derfor tar prøven et øyeblikksbilde når `#startPick` settes inn, før en ny lagring kan skjule feilen.

**Innhenting.** Ved vanlig oppvåkning og ny start var skjermen skjult etter henholdsvis 781 og 740 ms (9 OK, ingen sidefeil). I en separat simulering ble teksten klar etter 100 s. Ved faktor 2 fikk gammel venting tidsavbrudd mens ny venting godtok svaret. Ved faktor 1 fikk begge tidsavbrudd. Alle fire slapp `TAB.held`. Dette prøver grensene lokalt, uten måling av GitHub-maskinen.

To feil ble lagt inn hver for seg ved avslutningen av `catchTick` i `ui/11-boot.js`. I A ble starten på skjulingen forsinket med 2,5 s i begge grener (`then()` eller direkte tildeling av `gone`). I B kom `gone` som vanlig, men `opacity` brukte 2,5 s og `visibility` ble skjult først etter uttoningen. Begge løp ble kontrollert per versjon.

| Prøve | A · forsinket start på skjulingen | B · treg uttoning |
|---|---|---|
| Arbeidsgrenen `efc20c0e4ee3` | 2 FEIL, kode 0 | Begge OK, kode 0 |
| Første PR-versjon `9c75f892229e` | Begge OK, kode 0 | Ikke prøvd |
| Oppdatert #808 | 2 FEIL, kode 1 | 2 FEIL, kode 1 |

Arbeidsgrenen sjekket klassen etter 1,5 s. Første PR-versjon ventet på klassen og kunne godta sen skjuling. Nå må både klassen og den faktiske synligheten stemme innen fristen. `tests/run.py` leser FEIL selv ved kode 0. Direkte kjøring skal også returnere kode 1.

## Berørte systemer

- `ui/08-actions.js` nullstiller spillet og `ui/08c-start.js` lagrer havnevalget. `ui/02-format-state.js` skriver og leser den aktive lagringen. `omstart.py` sjekker både lagret og innlastet tilstand. Testen bruker en egen nettleserprofil uten spillerkonto. Når en sjekk feiler eller det oppstår en sidefeil, avslutter `omstart.py` med kode 1. `tests/run.py` leser både loggen og sluttkoden.
- `tests/_env.py` leser `KYST_TIDSFAKTOR` fra `.github/workflows/regresjon.yml`. Ingen endring av tidsgrensene for spilleren eller av testkjørerens ytre frist.

- Prøven leser resttida og klokka fra `ui/08-actions.js`, statuslinja fra `ui/11-boot.js` og skjulingen fra `ui/02-format-state.js` og `src/styles.css`. Før- og etterprøven påvirket bare nettleserens skjuling av lasteskjermen.
- `tests/run.py` leser fortsatt de samme sjekknavnene og `OK`/`FEIL` fra innhentingsprøven. Ved totalfristen får runneren også en eksplisitt avslutningskode 1. Regresjonen bruker den konkrete feilmeldingen til å sammenligne med tidligere feil. Måleverdiene i fristmeldingene kan derfor gi en ny sammenligning, og totalfristen har egne sjekktekster for de to løpene.
