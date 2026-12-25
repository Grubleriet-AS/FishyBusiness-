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

## Hva som tegnes underveis

Programvarebasert 3D kan ta nesten all regnetiden på testmaskinen. Bruk spillets eksisterende `G3.hold` fra `view3d/25-controls.js` mens bare telefonen, målebrettet og ruteberegningen prøves. Det lar forrige bilde stå. Nettleseren sender berøringer, og spillet regner fremdeles ut rutene, viser fasit og avgjør oppgavene. Tegningen går som vanlig ved alle seks skjermbildene, klokka i 3D og fotograferingen av fyret. En egen prøve med kontinuerlig tegning er fortsatt relevant ved mistanke om ytelsesfeil mens en spiller seiler.

På denne skymaskinen med Chromium, SwiftShader og frø 1 målte jeg to deler i stående format. Begge forsøkene hadde den samme ventingen på faktisk registrerte fisk. Første forsøk tegnet 3D hele tiden, det andre lot bakgrunnen stå i de nevnte delene. Les tiden til Bergen i testloggen. Bruk `DEBUG=pw:api` for å se tiden fra første venting på `#turMeas svg` til ventingen på aktiv sendeknapp.

| Måling | Med kontinuerlig tegning | Med pauser i tegningen |
|---|---:|---:|
| Fra trykk på avgang til ruta Lindesnes–Bergen er klar | 640,1 s | 2,3 s |
| Fra første fisk til ventingen på sendeknappen | 1 112,0 s | 16,6 s |

Første forsøk fikk fullført oppgaven med ti fisk og tidsfradrag, men nådde den lokale grensen på 3 000 sekunder før stående format var ferdig. Tallene gjelder kjøring av testen på denne maskinen. De sier ikke hvordan spillet yter på spillerens telefon. Ingen tidsgrense er endret.

Med pausene tok begge skjermretninger til sammen 22 min 10 s, med 29 godkjente sjekker og seks skjermbilder per retning. I liggende format tok avgangen til Bergen 1,8 s. Det finnes ingen sluttid for hele løpet uten pauser i denne sammenligningen.
