# Målebrettet i kappløpet (278, sak #166)

Kjør `python3 tests/run.py smoke kapplopshot` alene med hele kysten bygd. Bruk begge retninger når berøringsmål eller plassering endres. `KYST_KL_ONE=staaende` eller `KYST_KL_ONE=liggende` avgrenser en lokal feilsøking. Andre ikke-tomme valg skal gi feil før nettleseren starter.

## Hva som kan gå galt

I del 4b legger spillet målet inn i lista straks spilleren bekrefter. Deretter viser det forrige fisk med fasit i 1,1 eller 1,9 sekunder. Et tregt bilde kan forlenge dette. Mens fasiten står, ignoreres trykk på brettet. Ti forsøk på å trykke kan derfor gi færre enn ti målinger. Da kommer heller ikke knappen for å sende.

Testen trykker på skalaen (24 cm), venter til knappen kan brukes og bekrefter. Før neste måling må antallet være nøyaktig riktig og fasiten borte. Etter ti målinger skal innsending med berøring fullføre oppgaven og gi tidsfradrag. Ingen ekstra trykk ved feil.

## Gjenskap forsinkelsen

Lokalt i en prøvekopi kan denne linja settes rett før del 4b. Den lar fasiten stå i 2,9 sekunder og lar øvrige tidsur gå som før. Bruk vanlig spillbygg. Forsinkelsen skal ikke inn i spillet eller den faste kjøringen.

```python
    await J("""() => {
        const orig = window.setTimeout;
        window.setTimeout = (fn, ms, ...args) => orig(fn, (ms === 1100 || ms === 1900) && document.querySelector('#turMeas .tm-right') ? 2900 : ms, ...args);
    }""")
```

Før endringen manglet sendeknappen i stående format med denne forsinkelsen. Dette gir samme symptom som #166. Den gamle GitHub-loggen beviser ikke hvilken forsinkelse som faktisk oppsto der. For motsatt prøve, hopp over det første trykket på skalaen. Testen skal da feile ved den deaktiverte bekreftelsesknappen.
