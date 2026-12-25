# Folkenes bevegelser: fra stilling til stilling

FB8, første del (25.12.2026). Jonas: «Se på hvordan animasjonene til mannskapet fungerer, og om det kan forbedres mye», og «Ja kjør» på de to første av fire deler. Figuren selv står i `folk-modellene.md`, arkitekturen og stegene i `docs/planer/folk-2.md`.

**Fire lag, i denne rekkefølgen:**
1. **Hva han gjør** (`workAssign`) og **hvor han står og går** (`crewSim` i `src/js/deckcrew.js`).
2. **Stillingen** (`drawWorker0` i `src/js/view3d/08-plants.js`): hvor hendene, ryggen og beina er i hver oppgave, regnet rett fra klokka. Dette laget husker ingenting, så det hopper når oppgaven skifter.
3. **Det levende laget** (`LIV` i `src/js/deckcrew.js`, nytt): gjør veien mellom stillingene hel, og legger på blikket, pusten og vekten.
4. **Leddene** (`armIk`, `ik2`, `figFromJoints` i `src/js/figpose.js`): regner ut albuer, knær og rygg.

**Tallene står bare i `LIV`.** Hver person har sin egen tilstand (`livState`, på `a.mv`), også folkene på de andre båtene.

## Overgangene (`livEase`)
- **Metoden er «inertialization»** (David Bollo, GDC 2018): på en jevn vei legges det til ingenting, så hånda er nøyaktig der arbeidet har den, uten etterslep. Der veien brytes, fortsetter hånda som den gikk, og det som er igjen, dør ut på rundt et tredels sekund. Lukket løsning, så den er lik ved 30 og 120 bilder i sekundet.
- **Et brudd** er når punktet er lenger fra «rett fram» enn `KNOCK`-tallene tillater på ett bilde.
- **Det som glir over:** hendene, hvordan håndflaten er vendt (`livTurn`), hvor i hånda grepet sitter, fingrene (`figGripMix`), albuen (`livElbow`: rundt linja fra skulder til håndledd, aldri gjennom armen), ryggen, knærne, sitte og reise seg, retningen han står i, og plassen på dekket (`livPlace`).
- **Det han holder, går med hånda** (kleppen, kniven, fisken, bøtta).
- **Starter på nytt** når han ikke er tegnet på 0,3 s eller er flyttet over en halv meter (inn og ut av huset).

## Blikket, pusten og vekten
- **Blikket:** har oppgaven øyne (`HOLDT.eyes`), vendes hodet mot det han arbeider med (kleppspissen, snøret, garnet, ellers mellom hendene), og han ser opp en gang iblant (`livGlance`). Hodet er en fjær, så det henger litt etter.
- **Pusten** (`livBreath`) og **vekten** fra det ene beinet til det andre (`livWeight`, gjennom sjøbeina), hver i sin takt, og klokka hans går inntil 6 % fortere eller seinere enn de andres (`LIV.PACE`).
- **Skuldrene og ryggen** følger hendene litt etter.

## Juksa for hånd
Snøret hales hånd over hånd (`HOLDT.jigup`), og han snur seg mot karet når han bløgger. Før byttet hendene plass på ett bilde, og fisken gikk gjennom kroppen hans.

## Når det er av
- **`#liv0`** i adressen slår alt av.
- **Lenger unna enn 40 m** (`LIV.FAR`).
- **Når en test holder klokka** (`SJOBEIN.test.T` eller `.t`): stillingen som den er, bare med blikket på arbeidet. Derfor måler `folk2maal`, `lemmer` og `sjobein` det samme som før.

## Målt (sjark, stille sjø, 120 steg i sekundet, `tests/folkliv.py`)
MAALTABELL

**Gangen er ikke rørt** (del 3): steglengden, og farten i rykk når to går fra hverandre, er som før.

**Testene:** `tests/unit/folkliv.test.mjs` (regnestykkene) og `tests/folkliv.py` (leddene slik de tegnes; `KYST_LIV=0` er «før», og er rød).
