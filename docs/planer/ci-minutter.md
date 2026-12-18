# CI-minuttene og testtida (#343)

Utkast til Magnus, 05.12.2026. Grunnlaget for samtalen med Marius og Jonas i #343: hvor minuttene går, hva som er sløsing, og hva vi kan kutte uten å svekke testene. Ingenting her er bygd.

## Kort

- **Fire workflows står for 97 % av minuttene:** Automatisk retting, Regresjonen, Appen på Hetzner og Migreringer.
- **Den største sløsingen er røde tester som henger.** En test som ikke svarer, går til tidsgrensen (900 s, doblet på GitHub til 30 min) og kjøres så én gang til alene. I én natt brukte én del av regresjonen 118 min på testene og 104 min på å kjøre de røde på nytt.
- **Enhetstestene kjøres én fil om gangen**, og hver fil laster kjernen (6,45 MB) på nytt. Det tar 2 min lokalt og 5 min i hver utrulling.
- **PR-er fra folk og økter får ingen test på GitHub.** Bare rutinens egne PR-er (merket `autofix`) testes. Den eneste sjekken for resten er den lokale kjøringen.
- **Når repoet blir privat, teller hvert minutt.** Mens det er offentlig, er standardmaskinene gratis.

## Tallene

Actions 12.11–04.12.2026: 1 000 kjøringer (grensen i API-et), veggtid.

| Workflow | Kjøringer | Minutter (veggtid) | Hva én kjøring koster |
|---|---|---|---|
| Automatisk retting | 370 (266 hoppet over, 38 startup_failure, ~66 ekte) | 3 836 | 13 jobber, 54 jobbminutter |
| Regresjonen | 24 | 3 277 | 8 jobber, 403 jobbminutter |
| Appen på Hetzner | 298 | 2 184 | ~7 min, 5 av dem enhetstestene |
| Migreringer | 122 | 676 | |
| Resten (kart, data, slipp, dependabot) | 186 | 367 | |

Veggtid undervurderer matrisejobbene: Regresjonen er 24 kjøringer à opptil ~400 jobbminutter, i størrelsesorden 9 000 jobbminutter på tre uker, ikke 3 277.

**Testene selv** (`tests/historikk.tsv`, 7 352 kjøringer av 303 tester):

| | Antall | Sum av medianene, én etter én |
|---|---|---|
| Uten 3D (`lite`) | 230 | 4,8 t |
| Med 3D | 73 | 15 t |

Medianen for én test er 26 s, de 10 % tregeste over 700 s. Mange 3D-tester ender på runde tall (900, 1 800, 2 400 s), som ser ut som tidsgrensene i `tests/run.py` (900 s som standard), ikke testen selv. 175 av 303 tester har vært både røde og grønne.

## Hvor minuttene går

**Regresjonen** (`regresjon.yml`, hver natt uten 3D, natt til mandag alt): åtte deler i parallell. Oppsettet (Playwright, kartet, bygget) er 1–5 min per del og ikke problemet. Fra kjøringen 47248174588:

| Del | Testene | De røde på nytt |
|---|---|---|
| lite-1 | 39 min | 2 min |
| lite-2 | 16 min | 8 min |
| lite-3 | 13 min | – |
| lite-4 | 118 min | 104 min |
| tegner-3d (markettest, tut) | 78 min | – |

**Automatisk retting** (`autofix.yml`): på en PR med `autofix` bygger porten, kjører rettingens tester i tre deler og grunnlaget i én til (for å se om en rød test var rød før), og kjører så hver rød test alene i sin egen jobb, med eget oppsett. Rutinen har allerede kjørt de samme testene lokalt før den åpnet PR-en.

**Appen på Hetzner** (`deploy.yml`): hver push til arbeidsgrenen som rører `src/` bygger og ruller ut. 5 av ~7 min er enhetstestene (`node tests/unit/run.mjs`), som allerede er kjørt lokalt før pushen.

**Lokalt:** `tests/run.py changed` for en liten endring (10 tester) tok 11 min. Hver test starter sin egen nettleser og laster spillet; i SwiftShader koster det 1–2 min før 3D går.

## Forslag, ordnet etter gevinst mot risiko

| # | Tiltak | Sparer (anslag) | Risiko | Trenger |
|---|---|---|---|---|
| 1 | **Kort grense før en rød test kjøres på nytt:** en test som gikk på tidsgrensen, kjøres ikke alene igjen med samme grense; den er rød. `kronisk`-tester (rød tre netter) hoppes over i gjentakelsen | Opptil halve Regresjonen de nettene noe henger (104 av 222 min i lite-4) | Lav: en test som henger, er rød uansett | Jonas' ja (å endre en sjekk) |
| 2 | **Enhetstestene i parallell:** `tests/unit/run.mjs` med én arbeider per kjerne i stedet for én fil om gangen | 2 → ~0,5 min lokalt, 5 → ~1,5 min per utrulling (≈ 1 300 min/mnd på Hetzner-jobben: ~390 utrullinger i måneden × 3,5 min) | Lav: testene er alt isolert per fil | `tests/unit/run.mjs` er `hoy` |
| 3 | **Utrullingen stoler på den lokale kjøringen** for enhetstestene når commiten har en grønn kjøring i `historikk.tsv`, eller kjører bare filene som dekker endringen | ~5 min per push | Middels: en push uten lokal kjøring må fortsatt stoppes | Jonas |
| 4 | **Porten i Automatisk retting kjører grunnlaget bare for testene som er røde**, ikke alle på forhånd | 5–10 jobbminutter per rettelse | Lav | Jonas (`.github` er `hoy`) |
| 5 | **Én nettleser for flere tester uten 3D:** samme side, ny `localStorage` mellom testene, i stedet for ny nettleser og ny oppstart per test | Mesteparten av oppstarten per test (~10–20 s av medianen på 26 s) | Middels: testene må rydde etter seg | En økt for testselen (`_env.py`, `run.py`), Jonas |
| 6 | **En billig sjekk på alle PR-er** (ikke bare `autofix`): lint, enhetstestene og `run.py changed` uten 3D | Koster minutter, men fanger det som i dag går rett til testadressen | Lav | Marius' oppsett, Jonas |
| 7 | **Flytt logikk fra Playwright til enhetstester** der testen sjekker regler eller tall, ikke det som vises (mønsteret i `slippover.test.mjs` og `haillbestand.test.mjs`: `fish()` og `landFish` kjøres i Node med stedet stubbet) | Per test: 1–2 min til < 1 s | Lav per test, mye arbeid totalt | Steg for steg |
| 8 | **3D-testene en gang i uka**, ikke hver natt (gjelder allerede delvis), og bare de som tegner det endrede | Natt-delen av 3D | Middels: feil i 3D oppdages senere | Jonas |

1, 2 og 4 er små og kan bygges hver for seg som PR-er til Jonas. 6 er der Marius' oppsett fra de andre repoene kommer inn: lint, dekningsgrense og testrunneren.

## Det vi fant underveis

- **3D-testene var røde i VS Code-devcontaineren** uansett kode: Dev Containers sender vertens Wayland-socket inn, og Chromium mister WebGL (#347, rettet i #348). De røde 3D-kjøringene i `historikk.tsv` fra devcontainere kan ha samme årsak.
- **Ingen lint og ingen dekningsgrense** i repoet.
- `KYST_TIDSFAKTOR=2` på GitHub dobler alle grensene, også for tester som henger.

## Spørsmål til Marius og Jonas

- Marius: hvilket oppsett fra de andre repoene tar vi rett over (lint-regler, dekningsgrense, testrunneren)? Kjører testrunneren Playwright, eller er den for enhetstestene?
- Jonas: hvilke tester er kritiske for deg på hver push, og hvilke holder det med om natta eller ukentlig? Er det greit at en test som henger, ikke kjøres på nytt (tiltak 1)?

## Slik er tallene tatt fram

- Kjøringene: `gh api repos/Grubleriet-AS/FishyBusiness-/actions/runs?created=>=2026-11-04` (stopper på 1 000), veggtid `updated_at − run_started_at`.
- Jobbminutter: summen av jobbenes tid i én kjøring (`/actions/runs/<id>/jobs`), Regresjonen 47248174588 og Automatisk retting 46923280264.
- Testene: medianen per test i `tests/historikk.tsv` (kolonne 6, sekunder).
- Fakturerte minutter er ikke lest (krever `admin:org`).
