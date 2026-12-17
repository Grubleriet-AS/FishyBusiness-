# Steg 271 · Hva prøver vi, og kan vi stole på svaret?

Målt på arbeidsgrenen 274c42e59 den 17.12.2026. Kjør `python3 tools/regresjon/tilsyn.py` på nytt etter endringer. Rapporten leser registeret, de tre kjøreplanene og historikken uten å starte en test. Med `--json` får du navn, tilknytning til kildefiler, tid og utfall. Med `--plan src/js/ui/08-actions.js` ser du hvilke tester endringen velger, hvilke som tegner 3D og hva de har kostet. Manglende historikk er ukjent tid.

## Hva som faktisk kjøres

- Prøven har 3 oppføringer, natten 270 og uka 381. Hver teller hele enhetskjøringen som én. Den har 261 filer.
- Av 478 Python-skript utenom hjelperne og kjøreren er 380 med i uka og 52 i den manuelle lista. Ingen registrerte filer manglet. 46 er utenfor begge listene. Å ha en test i repoet betyr dermed ikke at den kjøres om natta.
- 14 automatiske tester manglet en kobling til andre filer enn tester i COVER. De går i uka, men velges ikke direkte av en slik kobling ved en spillendring. Filnavn og standardvalg er ikke bevis på hva en test faktisk dekker.
- Ti utenfor listene besto en målrettet kjøring med full kartpakke tilgjengelig. Det var bootborte, bootles, errextest, manifestretry, vhfmicnei, ptowslutt, sidetabkant, rundvekt, turgifra og redskapslep. Kontroller testens forutsetninger og tidsbruk før registrering. Blant de øvrige er kalibrering og bildeopptak. Ikke legg alle i nattjobben automatisk.
- På GitHub var 52 regresjonssaker åpne. Ni hadde stått røde i 27 netter, blant annet allesteder, placetest og dyntest. Følg opp første røde sjekk med samme kart og spillversjon. Et rødt resultat alene sier ikke om feilen ligger i spillet eller testen.

## Hvor det lønner seg å spare tid

Historikken fra 5.11 til 16.12 har 8 852 unike rader for de registrerte skriptene, til sammen 250,08 timer. Dette er summen av testtider, også samtidige og avbrutte kjøringer. Det er ingen måling av GitHub-kostnader. De ti dyreste står for rundt 41 prosent. 19 tester har både rødt og grønt på samme rene commit. Det gir grunn til å sjekke testdata, maskin, skjermform og timing før man konkluderer.

Første tur (tut) brukte 26,8 timer over 63 forsøk. Kappløpet (kapplopshot) brukte 5,0 timer over 12. Median i grønne kjøringer var henholdsvis 23,6 og 30,0 minutter. Bruk ett format ved lokal utprøving av ren logikk, med KYST_TUT_ONE eller KYST_KL_ONE satt til liggende eller staaende. La begge stå i regresjonen. Ved endringer i kart, menyer, berøring, kamera eller plass til tekst skal begge prøves. Gjenbruk samme spilltilstand når selve endringen som skal prøves er skjermformen. Se utryggtest for varselet i kartet og routetest for tunge søk som bare kjøres én gang.

## Når en kjøring kan endre saker

Planen sjekkes mot registeret og de nedlastede resultatene mot planen. En fil per del, ett svar per test, gyldig status og en ny kjøring ved rødt uten åpen sak. Et rødt spillresultat blir behandlet som før. Et avbrudd, tom logg uten forventet sjekk, feil del eller manglende svar stopper jobben før den kan åpne eller lukke saker. dbg23o forventer stillhet. trip2 og tut har egne sluttkrav. LES er for prøver som må leses. En feil i den separate balansejobben gir rødt der, og hindrer oppdatering av balansesaken.

Prøv med `python3 tools/regresjon/resultater.py --selftest` og `python3 tools/regresjon/saker.py --selftest`. Matrisetestene lager kunstige svar for alle tre kjøreplanene. De prøver at rapporteringen virker, og sier ingenting om nattens eller ukas spillresultater.
