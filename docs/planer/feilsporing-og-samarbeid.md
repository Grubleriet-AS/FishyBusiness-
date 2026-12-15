# Feilsporing og samarbeid: Claude Code og Codex på samme spill (15.12.2026)

Plan, ikke bygd. Ingenting her bygges før Jonas har svart på valgene nederst og Codex har gått gjennom planen (Jonas' ønske).

## Hva Jonas ba om

Jonas 15.12.2026 tok i bruk Codex ved siden av Claude Code, og sa til Codex: «Om du under noe tidspunkt føler at arbeidsmetodene våre er for dårlige eller noe annet i hvordan vi arbeider kan forbedres, så si gjerne i fra så skal jeg ta det opp til diskusjon.» Codex foreslo seks tiltak (presis feilrapportering, en «svart boks», opprydding i sakene, skille spillfeil fra testfeil, samarbeidsregler, et helsedashbord) og la etter Claude Codes gjennomgang til et sjuende: overvåking av selve automatiseringen. Jonas sendte svarene fram og tilbake og ba om denne planen, med Codex' ord: «Prioriter eksisterende infrastruktur og minst mulig ekstra administrasjon for meg. Lag planen først, slik at vi kan gjennomgå den sammen før implementeringen begynner.»

Grunntanken for hele planen: **bygg videre på det som finnes, ikke ved siden av.** To systemer for det samme blir to sannheter.

## Hva som finnes i dag

| Tiltak | Finnes | Mangler |
|---|---|---|
| Feilrapporten | `cloudErr` og `cloudMeta` i `src/js/ui/10f-cloud.js`: versjon, nettleser, plattform, PWA, språk. Stedet i koden oversettes til fil og linje (`srcMapStr`). Feilfangeren `src/js/errtrap.js` fanger kast, avviste løfter, filer som ikke lastet, CSP og `console.error`. | Hva spillet holdt på med. Mange steder i lagringskoden skriver bare `console.error(e)` (`10f-cloud.js` rundt linje 299, 348, 357, 466, 1137), så saken sier «console» og nettleserens egen tekst. Noen steder sier det allerede («Kopien av spillet på enheten ble ikke tatt vare på», linje 514). |
| Sammenstillingen av like feil | `tools/triage/klynge.py`: meldingen uten tall, id-er og linjenumre, pluss første sted i vår kode, gir klynge-id-en. | En fast kode i meldingen. I dag deler samme feil seg i flere klynger når nettleserne skriver teksten ulikt (Safari og Chrome sier ikke det samme om en lesefeil). |
| «Svart boks» | Sporet, steg 139 (`DSB_ERRTRAP.spor` i `errtrap.js`): de siste `SPOR_N = 10` tilstandsovergangene, faste koder (`KODER`), aldri fritekst eller posisjon. Følger krasj, heng og alvorlige 3D-feil (`errSporOf`), og sporet fra siden som krasjet, sendes ved neste oppstart (`aliveCheck`). | Koder for lagring, sky, import, gjenoppretting, autonav, driftsplan og fiske. Sporet følger ikke andre feil. Rapporten har 2000 tegn, og de eldste hendelsene kuttes først (`errWithSpor`). |
| Sakene i GitHub | `klynge.py` med merkelappene `regresjon`, `kronisk`, `trenger-jonas`; `venter-pa-jonas` på PR-ene; karantenen (det låsen er tatt for siste døgn, deles ikke ut igjen); takk-haillen når en retting når `main` (`--belonn`). | Lukking når feilen er borte, og duplikater blant sakene. |
| Testfeil | `tools/regresjon/saker.py`: rød to ganger, andre gang alene, blir én sak; tre netter på rad gir `kronisk`. | Å skille ut manglende pakke, nettleser som ikke starter, tidsavbrudd på en treg maskin, og feil som fantes før endringen. |
| Samarbeidet | «Øktene som kjører» i `docs/planer/koen.md`; koordinatoren tar bort linjer uten commit på åtte timer (`tools/plan/KOORDINATOR.md`). Codex går gjennom rettingene fra rutinen (K1, `CODEX_KONTROLL`, `tools/autofix/kontroll-codex.md`). `AGENTS.md` peker Codex til de tre regelfilene. | Se «Det viktigste funnet» under. Codex skrev seg ikke inn under «Øktene som kjører» i sin første økt (Codex' egen observasjon). Claude kontrollerer ikke Codex' endringer. |
| Helsen | Admin: Status (trender), Trakt (frafallet), agentrapportene, «Til avgjørelse» (15.12.2026). Ukesrapporten har andelen krasjfrie økter. Hendelsene `sync_ok` og `sync_fail` finnes (`10f-cloud.js` 466, 498). | Én stripe øverst med de fire tallene. |
| Overvåking av automatiseringen | Dagsmeldingen (`tools/triage/dagsmelding.py`) sier «kan ikke måles» for sine fem punkter. Kanarien rulles tilbake når den ikke kan avgjøres (`vurder_kanari` i `tools/server/vakt/brems.py`); 13.12.2026 gikk den første tilbake med «0 økter» fordi vakta leste testprosjektets adresse. | Varsel når feillista tier, når samme sak tas om og om igjen over flere døgn, når en test har vært kronisk lenge, og når kanarien gang på gang ikke kan avgjøres. |

### Det viktigste funnet: vernet om `main` finnes bare i Claude Code

`gh api repos/Grubleriet-AS/FishyBusiness-/branches/main` sier `"protected": false` (15.12.2026). Alt som hindrer en push til `main`, og dermed rett ut til spillerne på detstorebla.no, er lokalt: deny-lista og krokene i `.claude/` og push-vakten i `.githooks/pre-push`, som slås på av Claude Codes øktstart (`core.hooksPath`). **Codex kjører ingen av dem.** Det samme gjelder lesevakten og commit-vakten. Én feil push fra en Codex-økt til `main` går ut til alle uten port, uten lagringsport og uten nødbremsens to timer før skaden er gjort.

Det er nivå 1 i prioriteringen (lagring og kjøp), og det er derfor FS1 kommer først.

## Fasene

Alle filene fasene rører, unntatt dokumentene, er `hoy` i `tools/ci/risiko.py` (`errtrap.js`, `10f-cloud.js`, `tools/triage/`, `tools/regresjon/`, `src/admin/`, `AGENTS.md`, `CLAUDE.md`). Hver fase blir derfor en ferdig testet PR som venter på Jonas' klikk, eller hans ja i en økt han følger. Ingen fase går ut av seg selv.

### FS1 (steg 258): Samarbeidsreglene, og `main` vernet i GitHub

- **Vernet:** en regel i GitHub (ruleset) på `main`: ingen push og ingen sletting, bare workflowen «Slipp» (GitHub Actions) får flytte den. Det kan bare Jonas sette (innstillingene i GitHub krever eier). Økta skriver trinnene i `docs/spill-dette/258.md` og sjekker etterpå med `gh api` (`rules/branches/main`) at regelen står, aldri med en prøvepush til `main`, og at «Slipp» fortsatt kan flytte `main` (`slipp.py --dry` og neste slipp).
- **Push-vakten for Codex:** Codex' oppsett slår på `core.hooksPath .githooks` og `vakt.nekt` slik Claude Codes øktstart gjør. Hvor det står, avhenger av hvordan Jonas kjører Codex (skyen eller på maskinen); det avgjøres i økta.
- **Reglene, felles for begge:** i `CLAUDE.md` under «Slik går en økt», skrevet så de gjelder «en økt», uansett modell: les køen først, skriv steget og filene inn under «Øktene som kjører» før du bygger, hent arbeidsgrenen før du begynner og igjen før fletting, ingen fil en annen økt eier. `AGENTS.md` får én linje som sier at reglene for økter gjelder Codex like fullt, og at Claude Codes kroker ikke vokter Codex, så Codex må holde dem selv.
- **Krysskontrollen** (valg V1): den som ikke bygde, kontrollerer.
- **Filer:** `CLAUDE.md`, `docs/regler-bakgrunn.md`, `AGENTS.md`, `docs/planer/start/README.md` (halen), `tools/plan/KOORDINATOR.md`. Ingen `src/`.
- **Ferdig når:**
  1. `gh api repos/Grubleriet-AS/FishyBusiness-/rules/branches/main` viser regelen (ingen push, ingen sletting, ingen tvungen push).
  2. «Slipp» flytter `main` etter vernet (neste slipp, eller en prøve Jonas godkjenner).
  3. `CLAUDE.md` og `AGENTS.md` har reglene, og `python3 tools/ci/risiko.py --selftest` er grønn.
  4. Codex har lest reglene og skrevet seg inn under «Øktene som kjører» i sin neste økt (Jonas ser det i køen).

### FS2 (steg 259): Faste feilkoder og operasjonen i lagringens feilrapporter

- **Hjelperen:** én funksjon i `10f-cloud.js`, for eksempel `errOp(kode, felt, e)`, som sender en feil med fast melding (`SAVE_COMPRESS_FAILED: skylagringen fikk ikke pakket lagringen`) og et lite felt i rapporten: system, operasjon, steg, lokal kopi ok eller feilet, skyen ok eller feilet, sekunder siden siste vellykkede lagring (i trinn), lagringens størrelse i hele KB, nettet på eller av. Aldri innholdet i lagringen, aldri noe spilleren har skrevet, aldri posisjonen.
- **Hvor:** feltet legges i rapportens stabel som JSON, slik sporet gjør, fordi `tm_error` bare slipper gjennom de feltene den kjenner i `meta`. Det krever ingen migrering. Om et eget felt i databasen er verdt det, måles først (valgfritt, ikke i denne fasen).
- **Stedene:** hver `console.error(e)` uten sammenheng i lagringen, skyen, sikkerhetskopien, importen og gjenopprettingen i `10f-cloud.js` og `ui/02-format-state.js`. Listen over kodene står i systemdokumentet, én linje hver.
- **`klynge.py`:** en melding som begynner med en fast kode (`[A-Z_]+:`), klynges på koden alene, så samme feil fra Safari og Chrome blir én sak.
- **Filer:** `src/js/ui/10f-cloud.js`, `src/js/ui/02-format-state.js`, `tools/triage/klynge.py`, `tests/errtest.py` (eller den testen som dekker feilrapporten; kartlegges først), `docs/systemer/skyen-og-felles-verden.md`.
- **Tester:** `savestest`, `cloudtest`, `lagerfulltest`, `synctest`, `errtest`, `python3 tools/triage/klynge.py --selftest` hvis den har en, ellers en sjekk som skrives. Lesefeilen fra #725 simulert: rapporten har koden og operasjonen (sett rød før).
- **Ferdig når:**
  1. En simulert lesefeil under skylagring, sikkerhetskopi og import gir tre ulike faste koder, og hver rapport sier operasjon, steg og utfallet lokalt og i skyen.
  2. `grep` etter `console.error(e)` uten kode i lagringsstiene gir ingen treff (eller en liste med grunnen for hvert som står igjen).
  3. Rapporten inneholder ikke lagringen: testen leter etter et kjent felt fra lagringen i det som sendes, og finner det ikke.
  4. `klynge.py` gir samme klynge-id for samme kode med to ulike nettlesertekster.
  5. `savestest`, `cloudtest`, `lagerfulltest` og `synctest` er grønne.

### FS3 (steg 260): Sporet utvidet

- **Nye koder** i `KODER`: lagring, sky-lagring, sky-henting, sikkerhetskopi, import, gjenoppretting, hver med start, ferdig og feilet; autonav start og stopp; driftsplan lagt og avbrutt; et hal eller en levering startet. Fasen tar bare kallene som ikke ligger i filer en annen økt eier (autonavens filer eies i dag av steg 143; de kodene venter til den er ferdig).
- **Gjentakelser slås sammen:** samme kode etter hverandre blir én hendelse med en teller.
- **Viktige først:** når rapporten blir for lang, kuttes de minst viktige hendelsene før de eldste (koder merket «viktig»: feilet, gl-mistet, offline, catchup).
- **Følger flere feil:** sporet sendes også med en feil som har en fast kode fra FS2, ikke bare krasj og heng.
- **Antallet:** `SPOR_N` økes fra 10 bare så langt målingen tillater: hvor mange tegn sporet bruker i en rapport, og at `spor()` ikke koster målbart i en bildeflate på telefonen. Om 2000-tegnsgrensen bør heves, er et spørsmål for en migrering, og den tas ikke her.
- **Filer:** `src/js/errtrap.js`, kallene i `10f-cloud.js`, `02-format-state.js`, og ett kall per sted i driftsplanen og fisket (kartlegges i økta; ett kall per fil i `core/`, ingen nye toppnivånavn).
- **Ferdig når:**
  1. En simulert feil under skylagring gir en rapport med sporet, og sporet viser lagringen som startet og feilet.
  2. Tjue like feil etter hverandre blir én hendelse med teller 20 i sporet.
  3. En rapport med fullt spor er under 2000 tegn, og de viktige hendelsene står igjen etter kuttet.
  4. Kostnaden er målt: tegn per hendelse og tiden `spor()` bruker per kall, skrevet i systemdokumentet.
  5. `errtest`, `savestest` og `node tests/unit/run.mjs` er grønne.

### FS4 (steg 261): Testfeil sortert uten modell

- **Sorteringen** i `tools/regresjon/saker.py`, etter utskriften i `tests/out/logs/`: manglende pakke (`ModuleNotFoundError`, `ImportError`), nettleseren startet ikke, tidsavbrudd (sammenlignet med testens vanlige kjøretid fra de siste nettene), rød også på commiten før (feilen fantes fra før). Resten er «spillfeil eller uavklart».
- **Hva sorteringen gjør:** setter merkelappen (`testmiljo`, `avhengighet`, `treg`, `fantes-for`) på saken. `klynge.py` vekker ikke Opus for `testmiljo`, `avhengighet` og `treg`; de går i dagsmeldingen. En sortering gjør aldri en rød test grønn og endrer ingen test.
- **«Utdatert test»** sorteres ikke av maskinen: at en test forventer en mekanikk Jonas har bestemt å fjerne, krever skjønn. Den går som i dag til Opus, og å endre testen krever fortsatt Jonas' ja.
- **Filer:** `tools/regresjon/saker.py`, `tools/triage/klynge.py`, `tools/regresjon/RUTINE.md`, `docs/systemer/testing.md`.
- **Ferdig når:**
  1. Fire laget utskrifter (manglende pakke, nettleser som ikke starter, tidsavbrudd, rød også før) gir hver sin merkelapp i en `--selftest`.
  2. En utskrift med en vanlig feil i en sjekklinje gir ingen merkelapp fra sorteringen.
  3. `klynge.py` vekker ikke Opus for en sak med `testmiljo` (sjekk i `--selftest`).
  4. Sakene som er åpne nå med `regresjon`, er kjørt gjennom sorteringen én gang, og resultatet står i meldingen til Jonas.

### FS5 (steg 262): Sakene lukkes når feilen er borte, etter faktisk bruk

- **Regelen** (Codex' poeng): fravær av feil teller bare når det som feilet, har vært brukt etter rettingen. En sak lukkes når rettingen har nådd `main`, det har gått minst sju døgn, og den berørte operasjonen er brukt minst N ganger på den nye versjonen, på samme plattform som feilen kom fra, uten at klyngen er sett igjen.
- **Bruken:** for feil med fast kode fra FS2 telles operasjonen (for eksempel `sync_ok` for skylagring). For de andre klyngene telles øktene på den nye versjonen med samme plattform og nettleser. Å telle bruk per funksjon generelt (som snøkrabbefartøyet) krever hendelser som ikke finnes for alt i dag; fasen kartlegger hvilke som finnes (`cloudEv`) og tar bare klyngene der bruken kan telles. Resten blir stående.
- **Duplikater:** åpne saker med samme klynge-id eller samme faste kode slås sammen; den nyeste lukkes med lenke til den eldste.
- **Valg V2:** lukke selv eller foreslå i «Til avgjørelse».
- **Filer:** `tools/triage/klynge.py` (eller en egen `tools/triage/lukk.py`), `tools/drift/RUTINE.md` (ett punkt), `docs/systemer/tilbakemelding-og-admin.md`.
- **Ferdig når:**
  1. En `--selftest` med laget data: en sak med retting ute og nok bruk lukkes, en med retting ute og for lite bruk står, en der klyngen er sett igjen, står.
  2. To saker med samme klynge-id blir én, med lenke.
  3. Kjørt én gang tørt (`--dry`) mot de åpne sakene, og lista over hva den ville lukket, står i meldingen til Jonas før noe lukkes.

### FS6 (steg 263): Vakten over automatiseringen

- **I dagsmeldingen** (`dagsmelding.py`), uten modell, som linjer øverst når noe er galt:
  - feillista har ikke fått en eneste rad på seks timer mens det har vært økter;
  - kanarien er rullet tilbake med «kunne ikke avgjøres» mer enn én gang siste uke (og første gang: les hvorfor, før mer bygges på den; Codex fant to tilbakerullinger med null økter);
  - samme klynge er tatt av låsen tre ganger eller mer siste sju døgn uten PR eller rettet (karantenen tar bare ett døgn);
  - en test har vært `kronisk` i mer enn fjorten netter;
  - en linje under «Øktene som kjører» uten commit på tre døgn (koordinatoren rydder bare når den kjører).
- **Først i fasen:** finne ut hvorfor de to kanariene Codex fant gikk tilbake med null økter, og om grunnen fra 13.12.2026 (vakta leste testprosjektets adresse) er hele forklaringen. Er den ikke det, rettes det før varselet bygges.
- **Filer:** `tools/triage/dagsmelding.py`, `docs/systemer/tilbakemelding-og-admin.md`.
- **Ferdig når:**
  1. Grunnen til de to kanariene med null økter er funnet og skrevet i systemdokumentet, og rettet om den ikke var det.
  2. `dagsmelding.py --selftest` dekker hvert av de fem varslene, rødt og grønt.
  3. Kjørt mot dagens tall: meldingen til Jonas sier hvilke av de fem som slo ut.

### FS7 (steg 264): Helsestripa i admin

- **Fire tall** øverst i Status, med utviklingen over sju døgn og «kan ikke måles: hvorfor» når grunnlaget mangler: andelen skylagringer som lykkes (`sync_ok` mot `sync_fail`), andelen betalte kjøp som er levert, andelen krasjfrie økter (samme tall som ukesrapporten), og andelen nye spillere som kommer gjennom oppstarten (fra trakten).
- **Filer:** `src/admin/visning/status.js`, en migrering med en lesefunksjon hvis tallene ikke kan hentes fra det som finnes (bare tillegg, «ok» i `migsjekk.py`).
- **Ferdig når:**
  1. De fire tallene vises på testadressens admin med demodata og med testprosjektets tall.
  2. Et tall uten grunnlag sier «kan ikke måles» og hvorfor, aldri 0 % eller 100 %.
  3. Krasjfrie økter gir samme tall som ukesrapporten for samme uke.
  4. Skjermbilder i begge formater.

## Rekkefølgen

FS1 først: det tar timer, og det lukker den største faren (en push til `main` uten port) før begge modellene bygger samtidig. Så FS2 og FS3 (feilrapporten og sporet), FS4 (billig og sparer Opus-kjøringer), FS6 (vakten, og kanarien som må forstås), FS5 (lukkingen trenger kodene fra FS2) og FS7 sist.

## Valgene

**V1: Krysskontrollen.**
- **A (anbefalt):** den som ikke bygde, kontrollerer: Codex går gjennom Claude Code-økter som har endret `src/` (`@codex review` på PR-en), og en fersk Claude-agent (`/kontroll`) går gjennom Codex' endringer i `src/`. Dagens `/kontroll` er reserven når Codex ikke svarer. *Fordi en annen modellfamilie ikke deler blindsonene til den som skrev koden.*
- B: bare for `hoy`.
- C: som i dag (Codex kontrollerer bare rutinens automatiske rettinger).

**V2: Lukking av saker.**
- **A (anbefalt):** rutinen lukker selv, med en kommentar som sier hvorfor (versjonen, hvor mye operasjonen er brukt, døgnene), og Jonas kan åpne den igjen. *Fordi tiden din er det som er knappest, og en sak som ble lukket feil, kommer tilbake av seg selv når feilen dukker opp igjen.*
- B: forslag i «Til avgjørelse», Jonas lukker.

**V3: FS2 og FS3 som ett eller to steg.**
- **A (anbefalt):** to steg, to PR-er, FS2 først. *Fordi lagringen er nivå 1, og en mindre PR er lettere å si ja til.*
- B: ett steg, én PR (Codex' første forslag).

## Det som er antatt eller usikkert

- **Hvordan Jonas kjører Codex** (i skyen, i ChatGPT-appen eller på maskinen) vet ikke planen. Det avgjør hvor push-vakten for Codex settes opp i FS1.
- **Om GitHub-regelen på `main` lar workflowen «Slipp» flytte den** uten endring i `slipp.yml`: avhenger av hvilken nøkkel den bruker. Prøves i FS1 før regelen står alene.
- **Bruk per funksjon** (FS5) finnes ikke for alt. Planen lukker bare der bruken kan telles.
- **Om de to kanariene med null økter** har en annen grunn enn den fra 13.12.2026, er ikke sjekket.
- **Codex' 30–50 hendelser i sporet** er ikke målt mot grensen på 2000 tegn. FS3 måler før tallet settes.

## Hva planen ikke gjør

- Ingen nye statuser eller fargekoder i sakene (Codex trakk det forslaget).
- Ingen ny felles oversikt ved siden av køen: «Øktene som kjører» er oversikten.
- Ingen endring i porten, `risiko.py`, Opus-taket eller kanariens tall.
- Ingen innsamling av lagringens innhold, spillerens tekst eller posisjon i noen rapport.

## Status

| Fase | Steg | Status |
|---|---|---|
| FS1 | 258 | venter på Jonas: planen gjennomgås (Codex og Jonas) og V1 |
| FS2 | 259 | venter på 258 og V3 |
| FS3 | 260 | venter på 259 |
| FS4 | 261 | venter på 258 |
| FS5 | 262 | venter på 259 og V2 |
| FS6 | 263 | venter på 258 |
| FS7 | 264 | venter på 258 |

Startmeldingen for FS1 står i `docs/planer/start/258.md`. De andre skrives hele når valgene er besvart, av økta som avslutter steget før (regelen i `docs/planer/start/README.md`), fra fasene over.
