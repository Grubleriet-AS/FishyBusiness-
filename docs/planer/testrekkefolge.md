# Steg 274 · Begynn med de lange prøvene

Målt i de sju siste planlagte kjøringene til og med 17.12.2026. GitHub oppgir start og slutt for hver jobb. Tidene er hele minutter, rundet ned, med oppsett og eventuelle nye forsøk.

| Kjøring | lite-1 | lite-2 | lite-3 | lite-4 |
|---|---:|---:|---:|---:|
| 48825095426 | 36 | 17 | 14 | 127 |
| 48992567877 | 48 | 16 | 22 | 77 |
| 49121633694 | 37 | 20 | 26 | 86 |
| 49324946758 | 67 | 16 | 16 | 119 |
| 49638530771 | 52 | 21 | 27 | 82 |
| 49796415760 | 49 | 17 | 27 | 95 |
| 49999723891 | 40 | 18 | 15 | 110 |

Siste gruppe brukte lengst tid alle sju gangene. Vi har ikke målt hvor stor del av den tida hvert skript brukte på GitHub. På 274c42e59 sto allesteder som nummer 31 i gruppa. Den har høyest tidsgrense og har gått ut på tid i alle seks radene i den lokale historikken. En grønn median for den finnes derfor ikke.

I jobbene lite-1 til lite-4 i GitHub går enhetstestene fortsatt først der de er med. Deretter kjører tests/run.py to lette tester om gangen. Start skriptene med høyest tidsgrense først. Lik tidsgrense beholder innbyrdes rekkefølge. Tidsgrensen er et anslag på hvor tung en prøve kan være. Antallet tester, maskiner og forsøk er uendret. Hver test blir på samme maskin. Hver prøve får fortsatt en egen prosess. 3D og tidsmåling kjører som før.

## Regneeksempel

La de to neste ledige plassene i lite-4 ta én test etter tur. Bruk 5 400 sekunder for allesteder og ellers deler.tid med medianer fra deler.tider og standardverdi for ukjent tid. Da begynner allesteder etter 674 sekunder i gammel rekkefølge og straks i ny. Siste test er ferdig etter henholdsvis 6 074 og 5 400 sekunder. De 11 minuttene og 14 sekundene er et regneeksempel. Maskinlast, andre forsøk og bygging er utelatt.

Sammenlign de fire jobbene i GitHub etter endringen. Se også om flere får tidsavbrudd eller må kjøres på nytt. Kortere ventetid teller bare dersom de samme prøvene fullfører pålitelig.

Kjør `python3 tools/regresjon/deler.py --selftest`. Før endringen feilet alle fire grupper i natt og uke på den nye sjekken. Alle åtte er grønne etterpå. Sammenligning av matrisene viser samme 3, 270 og 381 tester med standardoppsettet uten åpne saker. Andre jobber enn lite-gruppene hadde identiske kommandoer.
