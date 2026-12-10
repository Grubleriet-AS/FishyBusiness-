---
name: feilsok
description: Feilsøking med fast framgangsmåte når noe er galt i spillet: gjenskap feilen med en sjekk som kan kjøres, list mulige grunner, mål én ting om gangen, test som er rød før rettingen, rydd etterpå. Brukes når Jonas eller en spiller melder at noe «virker ikke», «er feil», «krasjer», «henger», «hakker», «forsvant» eller «ble rart», og når en test er rød uten kjent grunn.
---

# /feilsok <hva som er galt>

En feil som er gjenskapt, er nesten rettet. En feil som rettes uten å være gjenskapt, kommer tilbake. Derfor bygges sjekken først, og rettingen sist. Feilmeldinger fra Jonas og spillerne kommer i spillets ord («båten la ikke til», «fisken forsvant»): oversett dem til noe som kan kjøres, ikke til en gjetning.

## 1. Lag en sjekk som viser feilen

Det er her arbeidet ligger. Prøv i denne rekkefølgen og ta den første som treffer feilen:

1. **Enhetstest** av en ren funksjon i kjernen (`tests/unit/*.test.mjs`, kjøres med `node tests/unit/run.mjs`). Raskest og sikrest.
2. **Playwright-skript** i `tests/` med `await boot(pg)` fra `_env.py`: last en lagring eller sett tilstanden, gjør det spilleren gjorde, skriv verdien som er feil. Logikk i 3D åpnes med `GAME3D_MIN`. Frøet står fast (`KYST_SEED=1`), og adressen har `ro0`.
3. **Spillerens egen sak:** feilmeldingen, fila og versjonen fra `/tilbakemeldinger` eller saken i `klynge.py`, stedet på kysten, båten og enheten. Gjenskap på samme sted med samme båt før du prøver et annet.
4. **To bygg mot hverandre:** samme skript mot bygget før og etter en endring (`KYST_DIST=<mappe>`), eller `git bisect run` med skriptet når feilen kom mellom to kjente commits.
5. **Ytelse og hakking:** mål før du endrer noe (tid per bilde, tegnekall, `Emulation.setCPUThrottlingRate` som stand-in for en telefon, slik `heattest.py` gjør). Ingen retting uten et tall før og et tall etter. Flyt på en ekte enhet ser bare Jonas.

Gjør sjekken rask og skarp: den skal skrive den ene verdien som er feil, ikke «krasjet ikke». **Feil som kommer av og til:** kjør sjekken mange ganger og med andre frø (`KYST_SEED=2`, `3` …) til den slår til ofte nok til å feilsøke.

**Får du ikke laget en sjekk,** si det rett ut, list det du prøvde, og spør Jonas om akkurat det som mangler (med spørsmålsverktøyet når han er med): stedet, båten, klokka i spillet, enheten, et skjermbilde. I en rutine gis rettingen opp med grunnen, slik `tools/feilretting/RUTINE.md` sier. Gjett ikke videre uten sjekk.

## 2. Se feilen

Kjør sjekken og se at den viser **den feilen som ble meldt**, ikke en annen feil like ved. Skriv ned nøyaktig hva den viser (meldingen, verdien, tiden), så rettingen kan måles mot det.

## 3. List mulige grunner

Skriv **tre til fem grunner**, den mest sannsynlige først, før du prøver noen av dem. Hver skal kunne motbevises: «Er det X, så forsvinner feilen når Y endres.» En grunn uten en slik setning er en gjetning.

Vis lista til Jonas i vanlige ord når han er med («Tre mulige grunner, mest sannsynlig først: …»). Han vet ofte noe som snur rekkefølgen («det endret vi i går»). Vent ikke på svar; gå videre med din rekkefølge.

## 4. Mål én ting om gangen

Hver måling svarer på én grunn fra lista. Endre én ting om gangen. Midlertidige logger merkes med samme merke, for eksempel `[FEILSOK-a4f2]`, så de kan finnes og fjernes med ett `grep`. Aldri «logg alt og let».

## 5. Rett, med test som er rød først

1. Gjør sjekken om til en test der feilen faktisk oppstår (samme vei gjennom koden som spilleren gikk, ikke en snarvei som bare ligner).
2. Se den rød mot koden før rettingen (`CLAUDE.md`, «Se testen feile før den stoles på»). Unntatt ren CSS og tekst (`css_tekst` i `tools/ci/risiko.py`): der holder bygget og skjermbildene i begge formater.
3. Rett.
4. Se den grønn, og kjør sjekken fra trinn 1 mot det opprinnelige tilfellet.

Finnes det ikke et sted i koden der en slik test kan stå, er det et funn i seg selv: si det i meldingen.

**To forsøk.** Holder ikke rettingen etter to forsøk, er grunnen feil: tilbake til trinn 3 med det du nå vet, eller spør Jonas. Ikke juster tall i blinde. I en rutine gjelder `tools/feilretting/RUTINE.md`: gi opp etter to forsøk.

## 6. Rydd og fortell

- Sjekken fra trinn 1 viser ikke lenger feilen.
- `grep` etter merket fra trinn 4 gir ingenting.
- Kan feilen gjelde hele kysten, kjøres `/stikkprove`.
- Commit-meldingen og meldingen til Jonas sier **hvilken grunn det var**, i vanlige ord, og hvordan testen ble sett rød.
- Spør til slutt: hva ville hindret denne feilen? Er svaret noe større enn rettingen, sier meldingen det i én linje.

Rutinene (`tools/feilretting/RUTINE.md`) følger sine egne regler for lås og risiko; denne framgangsmåten gjelder inne i selve rettingen.
