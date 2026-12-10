---
name: forklar
description: Forklarer hvordan en del av spillet virker, i spillets ord først og koden etterpå, uten å bygge noe. Brukes når Jonas spør «hvordan virker…», «hva gjør…», «hvor i koden…», «forklar», eller ber om oversikt over et område han ikke kjenner. Også når en økt må forklare et fagord eller noe en annen økt, en PR eller en gjennomgang skrev.
---

# /forklar <hva>

Jonas er ikke programmerer, men han kjenner spillet best. En forklaring som starter med filnavn, mister ham; en som starter med det spilleren opplever, gir ham det han trenger for å ta valg. Ingenting bygges, endres eller committes.

## Slik

1. **Les bare det som trengs:** systemdokumentet i `docs/systemer/`, `docs/systemer/kodekart.md` og `grep`. Les filer med `offset` og `limit`.
2. **Svar i tre lag**, og stopp når spørsmålet er besvart:
   - **Det spilleren merker:** hva som skjer i spillet, med et eksempel fra kysten («Du legger til i Båtsfjord, og …»).
   - **Hvordan det henger sammen:** delene som er med, og hvem som spør hvem, med navnene fra spillet (mottaket, driftsplanen, verftet). En liten tegning i tekst når det er mer enn tre deler.
   - **Hvor det står:** filene og funksjonene, én linje hver, for den som vil se selv eller gi en økt beskjed.
3. **Fagord forklares med én linje** første gang, i vanlige ord, og forkortelser skrives ut: «en kø (meldinger venter i rekkefølge til noen tar dem)». Har Jonas sitt eget ord for noe, brukes hans ord, og fagordet står i parentes.
4. **Si hva du ikke vet.** Det som er lest i koden, sies som det; det som er antatt, merkes «antatt». Står dokumentet og koden mot hverandre, si det: det er et funn. Er det en feil i spillet, si det og tilby `/feilsok`.
5. **Ingen kodeblokker** med mindre han ber om dem.

## Forklare andres tekst

Når en PR, en gjennomgang eller en annen økt skriver presist og teknisk: plukk ut ordene som bærer meningen, forklar hva hvert betyr, og si hva setningen påstår med én setning i vanlige ord. Er Jonas på vei til å svare, kan økta tilby å stramme ordene hans så det han mener, kommer fram, uten å skrive om meldingen hans.
