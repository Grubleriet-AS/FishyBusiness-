---
name: ny-regel
description: Gjør det Jonas sier skal gjelde framover for hvordan øktene jobber (ikke en endring i spillet), til en regel på riktig sted: en sperre som håndheves av seg selv når det går, ellers én linje i CLAUDE.md med bakgrunnen i docs/regler-bakgrunn.md, eller en skill når det er en framgangsmåte. Brukes når Jonas skriver «ny regel», «husk alltid», «aldri mer», «fra nå av», «heretter», eller gir samme beskjed for andre gang. Også når han ber om å fjerne eller lempe en regel.
---

# /ny-regel <det som skal gjelde>

En regel som bare står i tekst, glemmes en gang i blant. En regel som håndheves av en sperre, glemmes aldri. Derfor spørres det først om regelen kan håndheves av seg selv, og først deretter skrives den ned.

## 1. Forstå regelen

En endring i spillet («fra nå av skal mottaket betale mer i mars») er ikke en regel: bygg den som vanlig. Gjenta regelen med én setning, og spør (spørsmålsverktøyet, ett spørsmål, anbefaling først) bare når den kan forstås på to måter. Sjekk at den ikke allerede står i `CLAUDE.md`: da er det et tegn på at den gamle regelen ikke virker, og den skal heller gjøres sterkere enn skrives to ganger.

## 2. Velg stedet

| Regelen er … | Den går til … |
|---|---|
| noe en maskin kan sjekke hver gang (en kommando som aldri skal kjøres, en fil som aldri skal røres, et ord som aldri skal stå i en commit) | en hook i `.claude/hooks/` (registrert under `hooks` i `.claude/settings.json`) eller deny-lista i samme fil, med en sak i `tests/hooktest.py`, og nevnt i linja «Hooks og deny-liste» i `CLAUDE.md` |
| noe som gjelder i hver avgjørelse | én linje i `CLAUDE.md` under riktig overskrift |
| en framgangsmåte med flere trinn | en skill i `.claude/skills/<navn>/` (eller et nytt trinn i en som finnes), og en rad i tabellen i `docs/utviklingsplan.md` |
| noe som gjelder ett system | systemdokumentet i `docs/systemer/` |

## 3. Skriv den

- Linja i `CLAUDE.md` er kort, i samme stil som de andre, med datoen.
- Bakgrunnen står i `docs/regler-bakgrunn.md`: **Jonas' egne ord ordrett i sitat**, datoen og hvorfor. Det er den neste økt slår opp i når regelen må veies mot en annen.
- En regel som erstatter en gammel, sier det («før: …»), slik de andre gjør.
- Det er en endring i `CLAUDE.md` eller `.claude/` og derfor `hoy` i `tools/ci/risiko.py`: den går som PR til Jonas.

## Når Jonas vil fjerne eller lempe en regel

Det er hans valg, men han skal ta det med kunnskap om hva regelen beskytter:

1. Slå opp bakgrunnen i `docs/regler-bakgrunn.md` og si med én setning hvorfor regelen kom (hans egne ord når de står der).
2. Foreslå om mulig en endring som fjerner det som plager, uten å fjerne vernet (for eksempel et unntak som er smalt og navngitt).
3. Si hva som kan skje igjen uten regelen.
4. Gjør så det han bestemmer, og skriv det som en ny regel med «før: …».
