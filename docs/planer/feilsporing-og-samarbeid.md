# Feilsporing og samarbeid: Claude Code og Codex på samme spill (15.12.2026)

Plan, ikke bygd. Codex gikk gjennom planen 15.12.2026, og presiseringene derfra står inne (merket «Codex 15.12.2026»). Jonas sa ja til V1–V3 med Codex' presiseringer 15.12.2026 («Ja til alle tre»).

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

### Det viktigste funnet: `main` er ikke vernet i GitHub

`gh api repos/Grubleriet-AS/FishyBusiness-/branches/main` sier `"protected": false` (15.12.2026). Alt som hindrer en push til `main`, og dermed rett ut til spillerne på detstorebla.no, er lokalt: deny-lista og krokene i `.claude/` og push-vakten i `.githooks/pre-push`, som slås på av Claude Codes øktstart (`core.hooksPath`). Claude Codes kroker i `.claude/` kjører ikke for Codex. Codex kjører i Codex Cloud, og der er push-vakten slått på i skymiljøet (Codex 15.12.2026; ikke sjekket av Claude Code), så en vanlig push til `main` stoppes der også. Men vernet står og faller med at hvert miljø er satt opp riktig. **Hva en push rett til `main` hopper over** (rettet etter Codex' gjennomgang 15.12.2026; den første utgaven av planen sa feilaktig at også lagringsporten ble hoppet over): utrullingen fra `main` (`deploy.yml`) kjører fortsatt oppstartstesten (`smoke boottest`) og lagringsporten. Det som hoppes over, er alt i slippet: porten for automatiske rettinger (`gate.py`), kontrollene, kanarien, `jonas-har-sett` for ekte penger og lagringer, rekkefølgen for migreringene og at Edge Functions er ute.

Det er nivå 1 i prioriteringen (lagring og kjøp), og det er derfor FS1 kommer først.

## Fasene

Alle filene fasene rører, unntatt dokumentene, er `hoy` i `tools/ci/risiko.py` (`errtrap.js`, `10f-cloud.js`, `tools/triage/`, `tools/regresjon/`, `src/admin/`, `AGENTS.md`, `CLAUDE.md`). Hver fase blir derfor en ferdig testet PR som venter på Jonas' klikk, eller hans ja i en økt han følger. Ingen fase går ut av seg selv.

### FS1 (steg 258): Samarbeidsreglene, og `main` vernet i GitHub

- **Vernet:** en regel i GitHub (ruleset) på `main`: ingen push og ingen sletting, bare workflowen «Slipp» (GitHub Actions) får flytte den. Det kan bare Jonas sette (innstillingene i GitHub krever eier). Økta skriver trinnene i `docs/spill-dette/258.md` og sjekker etterpå med `gh api` (`rules/branches/main`) at regelen står, aldri med en prøvepush til `main`, og at «Slipp» fortsatt kan flytte `main` (`slipp.py --dry` og neste slipp).
- **Unntaket skal være smalt** (Codex 15.12.2026): «Slipp» er den eneste workflowen som pusher til `main` (`grep` i `.github/workflows/` 15.12.2026; linje 250 i `slipp.yml`). Den pusher med deploy-nøkkelen `SLIPP_KEY` når hemmeligheten er satt, ellers med workflowens eget token. Unntaket i regelen gis til deploy-nøkler, ikke til GitHub Actions generelt. Først sjekker Jonas i GitHub begge stedene, for det ene bekrefter ikke det andre (Codex 15.12.2026): under Settings → Deploy keys at det finnes en nøkkel med skrivetilgang, og under Settings → Secrets and variables → Actions at hemmeligheten `SLIPP_KEY` finnes. Selve nøkkelen deles aldri med noen modell. Et unntak i en regel i GitHub kan etter det Claude Code vet gis til «Deploy keys» som gruppe, ikke til én bestemt nøkkel; det sjekkes i GitHubs dokumentasjon i FS1. Stemmer det, holdes unntaket smalt ved at `SLIPP_KEY` er den eneste deploy-nøkkelen med skrivetilgang. Finnes den ikke, legges den inn før regelen settes. Verken Claude Code eller Codex kan lese hemmelighetene derfra (Claude Code fikk 403 fra proxyen 15.12.2026).
- **Push-vakten for Codex:** Codex kjører i Codex Cloud, og der er push-vakten allerede slått på i skymiljøet (Codex 15.12.2026). Økta skriver i `docs/systemer/publisering.md` hvor den er satt opp, så det ikke går tapt hvis miljøet lages på nytt.
- **Reglene, felles for begge:** i `CLAUDE.md` under «Slik går en økt», skrevet så de gjelder «en økt», uansett modell: les køen først, skriv steget og filene inn under «Øktene som kjører» før du bygger, hent arbeidsgrenen før du begynner og igjen før fletting, ingen fil en annen økt eier. Registreringen må kunne ses av den andre modellen før byggingen starter; en linje som bare står på en privat gren, ser ingen (Codex 15.12.2026). Codex' push-vakt verner også arbeidsgrenen (`vakt.nekt`), som den skal, så Codex kan ikke pushe linja dit. Forslaget til FS1: **en åpen utkast-PR mot arbeidsgrenen er registreringen.** Den som starter et steg, åpner PR-en med stegnummeret og filene det eier i beskrivelsen før byggingen. PR-låsen (`tools/triage/prlaas.py`) leser allerede hvilke filer ventende PR-er rører; koordinatoren og øktstarten leser de åpne PR-ene ved siden av «Øktene som kjører». Da trenger ingen å slå av vernet. PR-låsen må lese de **planlagte** filene fra PR-beskrivelsen (en fast linje, for eksempel `filer: …`), ikke bare filene PR-en alt har endret, ellers kan to økter starte på samme fil før noen av dem har committet (Codex 15.12.2026). Det testes i FS1: to utkast-PR-er som reserverer samme fil, gir nei for den andre. Claude Code-økter som pusher til arbeidsgrenen, skriver fortsatt linja i køen. `AGENTS.md` får én linje som sier at reglene for økter gjelder Codex like fullt, og at Claude Codes kroker ikke vokter Codex, så Codex må holde dem selv.
- **Krysskontrollen** (valg V1): den som ikke bygde, kontrollerer. Målet (Codex 15.12.2026): Jonas skal ikke bære beskjeder mellom modellene i hver sak. For Claude Codes PR-er finnes veien: workflowen «Kontroll Codex» (`kontroll-codex.yml`) leser Codex' svar på PR-er mot arbeidsgrenen og setter `codex-ok` eller `codex-nei`, og en ny commit tar merkelappene bort, så det nye kontrolleres på nytt. For Codex' PR-er mangler veien: FS1 lager den, for eksempel et punkt i Driften som starter `/kontroll` på en åpen PR fra Codex med merkelappen `kontroll-claude` og skriver svaret som en kommentar på PR-en.
- **Filer:** `CLAUDE.md`, `docs/regler-bakgrunn.md`, `AGENTS.md`, `docs/planer/start/README.md` (halen), `tools/plan/KOORDINATOR.md`. Ingen `src/`.
- **Ferdig når:**
  1. `gh api repos/Grubleriet-AS/FishyBusiness-/rules/branches/main` viser regelen (ingen push, ingen sletting, ingen tvungen push).
  2. «Slipp» flytter `main` etter vernet (neste slipp, eller en prøve Jonas godkjenner).
  3. `CLAUDE.md` og `AGENTS.md` har reglene, og `python3 tools/ci/risiko.py --selftest` er grønn.
  4. Codex har lest reglene og skrevet seg inn under «Øktene som kjører» på arbeidsgrenen i sin neste økt, og en Claude Code-økt som henter arbeidsgrenen, ser linja.
  5. `SLIPP_KEY` er bekreftet begge steder (Deploy keys og Actions secrets), og unntaket i regelen gjelder deploy-nøkler, ikke alle GitHub Actions.
  7. `prlaas.py --selftest` (eller en ny sjekk): en utkast-PR uten endrede filer, men med `filer:` i beskrivelsen, stenger de filene; en ny PR som vil reservere en av dem, får nei.
  6. En PR fra Codex får Claude Codes kontroll, og en PR fra Claude Code får Codex' kontroll, uten at Jonas sender noe mellom dem.

### FS2 (steg 259): Faste feilkoder og operasjonen i lagringens feilrapporter

- **Hjelperen:** én funksjon i `10f-cloud.js`, for eksempel `errOp(kode, felt, e)`, som sender en feil med fast melding (`SAVE_COMPRESS_FAILED: skylagringen fikk ikke pakket lagringen`) og et lite felt i rapporten: system, operasjon, steg, lokal kopi ok eller feilet, skyen ok eller feilet, sekunder siden siste vellykkede lagring (i trinn), lagringens størrelse i hele KB, nettet på eller av. Aldri innholdet i lagringen, aldri noe spilleren har skrevet, aldri posisjonen.
- **Hvor:** feltet legges i rapportens stabel som JSON, slik sporet gjør, fordi `tm_error` bare slipper gjennom de feltene den kjenner i `meta`. Det krever ingen migrering. Om et eget felt i databasen er verdt det, måles først (valgfritt, ikke i denne fasen).
- **Stedene:** hver `console.error(e)` uten sammenheng i lagringen, skyen, sikkerhetskopien, importen og gjenopprettingen i `10f-cloud.js` og `ui/02-format-state.js`. Listen over kodene står i systemdokumentet, én linje hver.
- **`klynge.py`:** en melding som begynner med en fast kode (`[A-Z_]+:`), klynges på koden alene, så samme feil fra Safari og Chrome blir én sak.
- **Filer:** `src/js/ui/10f-cloud.js`, `src/js/ui/02-format-state.js`, `tools/triage/klynge.py`, `tests/errtest.py` (eller den testen som dekker feilrapporten; kartlegges først), `docs/systemer/skyen-og-felles-verden.md`.
- **Tester:** `savestest`, `cloudtest`, `lagerfulltest`, `synctest`, `errtest`, `python3 tools/triage/klynge.py --selftest` hvis den har en, ellers en sjekk som skrives. To tester, ikke én (Codex 15.12.2026: lesefeilen fra #725 er rettet, så den gir ingen feilrapport nå): (a) lesefeilen fra #725 simulert, og lagringen lykkes uten feilrapport (vern mot at rettingen går tapt); (b) en ny feil som testen lager selv i hver operasjon (pakking, skylagring, sikkerhetskopi, import), og rapporten har riktig kode og operasjon (sett rød før).
- **Ferdig når:**
  1. En feil testen lager selv under skylagring, sikkerhetskopi og import gir tre ulike faste koder, og hver rapport sier operasjon, steg og utfallet lokalt og i skyen. Lesefeilen fra #725 gir fortsatt ingen rapport.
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
- **Først i observasjon** (V2, Codex 15.12.2026): i én til to uker lukker rutinen ingenting. Hver dag skriver den i dagsmeldingen hvilke saker den ville lukket og hvorfor, og Jonas eller en økt ser om treffene var riktige. Først da får den lukke selv.
- **Aldri automatisk:** saker om tapt spillerdata, ødelagte lagringer, kjøp som ikke ble levert og betaling. De foreslås bare, i «Til avgjørelse».
- **Stopper av seg selv:** ingen lukking mens et varsel fra FS6 står om at feillista har sluttet å få rader eller at målingen mangler. Fravær av feil betyr ingenting når rapporteringen selv er nede.
- **Filer:** `tools/triage/klynge.py` (eller en egen `tools/triage/lukk.py`), `tools/drift/RUTINE.md` (ett punkt), `docs/systemer/tilbakemelding-og-admin.md`.
- **Ferdig når:**
  1. En `--selftest` med laget data: en sak med retting ute og nok bruk lukkes, en med retting ute og for lite bruk står, en der klyngen er sett igjen, står.
  2. To saker med samme klynge-id blir én, med lenke.
  3. Kjørt én gang tørt (`--dry`) mot de åpne sakene, og lista over hva den ville lukket, står i meldingen til Jonas før noe lukkes.
  4. En sak om lagring eller kjøp lukkes aldri i `--selftest`, bare foreslås; et FS6-varsel stopper all lukking i `--selftest`.
  5. Observasjonen er på fra start; å slå på lukkingen er en egen, liten endring etter én til to uker.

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

### FS8 (steg 265): Kontrollen starter av seg selv, og den som bygde vekkes ved et nei (plan først)

Lagt til 15.12.2026 etter Jonas' spørsmål «Må jeg vente på driften? har ikke claude en lik funksjon som codex har med @codex review?» og Codex' svar, som Jonas sendte videre: «Undersøk først om den eksisterende kontrollen i punkt 6b kan startes på forespørsel. Behold samme lås, kostnadstak, kontrollkrav og domsformat. Bekreft også abonnementsvilkårene før vi velger GitHub Actions. Undersøk samtidig om en negativ dom automatisk kan starte en ny Codex-økt for retting […] Lag en plan før implementering. Ingen endringer i tilganger, abonnement eller GitHub-integrasjoner ennå.»

- **Målet** (Codex): når en PR går fra utkast til klar, starter kontrollen hos den andre modellen av seg selv; et nei går tilbake til den som bygde, som retter, og ny kontroll følger; Jonas kommer inn bare ved godkjenningen. Driften er sikkerhetsnettet, `@claude` den manuelle reserven.
- **Det som finnes** (15.12.2026): punkt 6b i Driften (`tools/drift/RUTINE.md`, `tools/triage/kryss.py`): én gang i timen, låsen `auto/kjorer`, Opus-taket (`laas.py teller` under 40), en fersk agent med bare diffen og «Ferdig når», dommen med maskinlinja for den nøyaktige commiten. Den andre veien (`kontroll-codex.yml`) leser Codex' svar, men noen må skrive `@codex review`. Ingen av veiene vekker den som bygde ved et nei: innvendingene står på PR-en og venter (Claude Code skrev 15.12.2026 at «Codex får innvendingene og retter dem»; det var upresist, påpekt av Codex).
- **Spørsmål 1: 6b på forespørsel.** Driften er en planlagt oppgave på claude.ai. Den kan startes med en gang fra en Claude-økt («Kjør nå»), men Claude Code kjenner ingen dokumentert vei for en workflow i GitHub til å starte den. Fra GitHub går veien gjennom Claude Code i GitHub Actions (`claude-code-action`): en workflow på `ready_for_review`, på `synchronize` (en ny commit etter et nei skal kontrolleres med en gang, ikke vente på Driften; Codex 15.12.2026) og på `@claude` i en kommentar, som gjør nøyaktig det 6b gjør: tar samme lås, sjekker taket med `laas.py teller`, hopper over når dommen for commiten finnes eller låsen er tatt, kjører kontrollen med samme brief og skriver dommen med `kryss.py --merk`. Kjøringen i Actions har ikke sett noe av byggingen, så uavhengigheten holder. Driften og workflowen kan ikke kontrollere samme commit samtidig: den som ikke får låsen, venter, og den som kommer etter, ser dommen og hopper over.
- **Spørsmål 2: abonnementet.** Claude Codes dokumentasjon (code.claude.com, «GitHub Actions», lest 15.12.2026) sier at nøkkelen fra `claude setup-token` (`CLAUDE_CODE_OAUTH_TOKEN`) virker med Pro, Max, Team og Enterprise og bruker abonnementets kvote; en API-nøkkel betales per bruk. GitHub-minuttene betales som for de andre workflowene. Den ferdige tjenesten Code Review (`@claude review`) er bare for Team og Enterprise og faktureres i tillegg; den er ikke med. **Merk:** kvoten er den samme som Driften og Jonas' egne økter bruker, og FS1-økta viste et varsel om ukegrensen 15.12.2026. Hver kontroll telles derfor i Opus-taket, som i dag. Lest 16.12.2026 (svar på spørsmål 2):
  - *Dokumentert:* `code.claude.com/docs/en/github-actions`: `CLAUDE_CODE_OAUTH_TOKEN` er «an OAuth token that authenticates with your Claude subscription, available on Pro, Max, Ultra, Team, and Enterprise plans», og kjøringene bruker abonnementet. Men samme side: «For a secret shared across repositories, authenticate with an API key from the Claude Console rather than an OAuth token, since an OAuth token is tied to the subscription of the person who ran `claude setup-token`.» `code.claude.com/docs/en/authentication`: nøkkelen er for «CI pipelines and scripts».
  - *Vilkårene for privatpersoner* (`anthropic.com/legal/consumer-terms`, punkt 3): forbudt å bruke tjenesten «through automated or non-human means, whether through a bot, script, or otherwise», unntatt «via an Anthropic API Key or where we otherwise explicitly permit it»; punkt 2: kontoen skal ikke gjøres tilgjengelig for andre. Bruksreglene (`anthropic.com/legal/aup`) forbyr «services that route requests through consumer subscriptions».
  - *Ikke avklart:* om dokumentasjonen av nøkkelen for CI er en slik uttrykkelig tillatelse for en ubemannet kontroll i et selskaps repo. Det sier ingen kilde. Gjelder et Team- eller Enterprise-abonnement for Grubleriet, gjelder de kommersielle vilkårene og ikke vilkårene for privatpersoner; hvilket abonnement Driften og øktene går på, vet ikke planen.
  - *Følgen for V4:* den dokumenterte og sikre veien for en workflow i GitHub er en API-nøkkel fra Claude Console (betales per bruk), ikke abonnementsnøkkelen. Driften, som er en planlagt oppgave i Claude selv, er ikke berørt av dette. Jonas avgjør: API-nøkkel, avklare med Anthropic, eller bli ved Driften.
- **Spørsmål 3: den som bygde, vekkes ved et nei.** Codex kan etter det Codex selv har sagt startes fra en kommentar på PR-en (`@codex …`). Om det også gjelder en kommentar fra en workflow eller et skript, og ikke bare fra en person med tilgang, er ikke sjekket; Codex sjekker det i sin egen dokumentasjon. Codex fant 15.12.2026 OpenAIs `codex-action` for GitHub Actions, men den bruker API-tilgang og kan faktureres for seg; at en `@codex`-kommentar fra en workflow starter en oppgave på ChatGPT-abonnementet, er ikke bekreftet (dokumentasjonen var stengt fra Codex' miljø). **Prøven 16.12.2026 (PR #775, lukket uten fletting):** `@codex review` fra Jonas' konto (skrevet av Claude Code) startet en gjennomgang innen sekunder, som alltid. Codex fant ikke en bevisst feil i et dokument (riktig etter «Review guidelines»: slikt er ikke et funn). En konkret oppgave i en kommentar fra samme konto («@codex … Rett tallet … og push rettingen til denne PR-ens gren») ga **ingenting på 21 minutter**: ingen reaksjon, intet svar, ingen commit, ingen ny gren eller PR. Svaret på spørsmål 3 er derfor foreløpig **nei**: en kommentar starter en gjennomgang, ikke en retting. Om retting fra kommentarer må slås på i Codex' innstillinger hos OpenAI (Codex' eget svar foreslår «@codex address that feedback»), kan bare Jonas eller Codex sjekke; til det er gjort, er det Jonas som sender et nei videre til Codex-økta, eller Codex bygger en egen vei. Holder det likevel, skriver `kryss.py --merk` ved et nei én linje til Codex om å rette innvendingene på samme gren, én gang per commit; to nei gir `venter-pa-jonas` som før. **Grensen for rettingsrunder** (Codex 15.12.2026): første nei gir én automatisk retting, den nye commiten kontrolleres automatisk, andre nei stopper og går til Jonas, et ja følger de vanlige godkjenningsreglene, og svarer ingen, tar Driften over. Modellene skal aldri rette hverandre fram og tilbake mens kvoten brukes opp. Den andre veien: et `codex-nei` på en PR fra Claude Code tas av Driften som en retting på PR-ens gren, under samme lås og tak.
- **Status 16.12.2026: det vi vet** (etter prøven på PR #775 og Codex' gjennomgang av innstillingene, som Jonas sendte videre: «Det finnes ingen synlig innstilling for automatisk retting fra GitHub-kommentarer. Vi lar innstillingene stå uendret.» Jonas ba om å skille mellom bekreftet, uavklart og det som krever betalt API-tilgang, uten nye kostnader, og ikke bygge noe ennå):
  - *Bekreftet, virker i dag uten nye kostnader:*
    - **Claude bygger, Codex kontrollerer.** Codex går gjennom en PR ved `@codex review`; dommen leses for den nøyaktige commiten (`codexdom.py`). Sett på PR #750, #761, #762, #769, #770, #773, #774, #775, alle med «Manual request» som utløser (Codex 16.12.2026). At Codex også går gjennom av seg selv når en PR åpnes, er **ikke bekreftet**: `@codex review` ble skrevet sekunder etter åpningen hver gang. Den skrives derfor alltid.
    - **Codex bygger, Claude kontrollerer.** Driften punkt 6b (`kryss.py`) én gang i timen, på abonnementet gjennom den planlagte oppgaven i Claude selv. Sett på PR #727 (tre runder) og #763. Ventetiden er opptil en time.
    - **Driften kan startes med en gang** fra en Claude-økt (den planlagte oppgaven «Kjør nå»), uten workflow og uten nøkkel. Codex kan ikke starte den.
  - *Uavklart:*
    - **Codex retter selv etter et nei.** Prøven 16.12.2026: en kommentar med en konkret oppgave fra Jonas' konto ga ingenting på 21 minutter, og det finnes ingen synlig innstilling for det. Et nei til en Codex-PR går derfor fortsatt via Jonas til Codex-økta.
    - **Abonnementsnøkkelen i en workflow** (spørsmål 2): dokumentert for CI, men vilkårene for privatpersoner forbyr bruk gjennom bot eller skript utenom API-nøkkel eller uttrykkelig tillatelse; om det gjelder her, sier ingen kilde, og hvilket abonnement Grubleriet har (privat eller Team/Enterprise), vet ikke planen.
  - *Mulig uten nye kostnader:*
    - **Claude retter selv etter et nei fra Codex (utkast #776).** `kontroll-codex.yml` setter `codex-nei` **bare** på PR-er med merkelappen `autofix` og bare med `CODEX_KONTROLL` på (linje 40; Codex 16.12.2026), så vanlige Claude-PR-er får den aldri, og de skal ikke få `autofix`. Driften leser derfor Codex' dom direkte med `codexdom.py` for siste commit. Utkastet til punkt 6c tar en åpen, overlevert Claude-PR mot arbeidsgrenen der `codexdom.py` gir funn for siste commit, starter én kodeagent på PR-ens gren med Codex' innvendinger (under låsen og Opus-taket, som 6b), pusher, og skriver `@codex review`. Andre nei gir `venter-pa-jonas`. Samme regler som `kryss.py`: bare PR-er som er merket som Claude-bygd (for eksempel `bygget-av: claude`), aldri utkast.
    - **Raskere Claude-kontroll av Codex-PR-er:** Driften går hver time; tettere går ikke uten flere kjøringer av samme abonnement. Alternativet er at Codex-økta, når den åpner PR-en, ber Jonas trykke «Kjør nå» på Driften, eller at en Claude-økt han har åpen gjør det.
  - *Krever betalt API-tilgang:*
    - **En workflow i GitHub som starter Claudes kontroll med en gang** (`ready_for_review`, `synchronize`, `@claude`): den dokumenterte veien er en API-nøkkel fra Claude Console, betalt per bruk.
    - **OpenAIs `codex-action`** for at Codex skal rette selv fra en workflow: bruker API-tilgang hos OpenAI (Codex 16.12.2026).
- **Valg V4: A** (Jonas 16.12.2026, med Codex' ord som han sendte videre: «Jeg velger V4 A. Ingen nye API-kostnader eller tilganger.» Og: «Behold én automatisk rettingsrunde, ny uavhengig kontroll av siste commit, eksisterende lås og kvotetak. Andre nei stopper hos meg. Alle gjeldende godkjenningskrav beholdes.») **A:** uten nye kostnader. Driften som i dag for kontrollen av Codex, pluss et nytt punkt i Driften der Claude retter etter et nei fra Codex på egne PR-er; et nei på en Codex-PR går som i dag via Jonas. *Fordi det fjerner halvparten av budtjenesten uten nøkler, workflows eller usikre vilkår.* B: A, pluss en workflow i GitHub med API-nøkkel, så kontrollen av Codex-PR-er starter med en gang (betalt per bruk). C: A, pluss abonnementsnøkkelen i en workflow etter at vilkårene er avklart med Anthropic.
- **Ekstra gjennomganger samordnes av modellene, ikke av Jonas** (Codex 16.12.2026, etter at PR #763 ble flettet mens en annen Codex-økt fortsatt gikk gjennom den): en PR har én økt som bygger og én offisiell kontrollør; en ekstra gjennomgang som er bestilt, står på PR-en (en kommentar eller en merkelapp); og den som fletter, sjekker siste commit, dommene og om en gjennomgang pågår, rett før flettingen. Hvordan det merkes, avgjøres her.
- **Det Jonas må gjøre:** med V4 A ingenting i GitHub eller hos Anthropic. Med B: legge en API-nøkkel fra Claude Console inn som hemmelighet i repoet. Med C: avklare vilkårene med Anthropic først, og så installere Claude-appen og abonnementsnøkkelen. Ingenting av dette gjøres før han har valgt.
- **Filer (V4 A):** `tools/drift/RUTINE.md` (nytt punkt etter 6b), `tools/triage/laas.py`, `tools/triage/test_kryss_claude.py` og `tools/triage/kryss_claude.py` (lister Claude-PR-er med funn fra Codex for siste commit, lest med `codexdom.py`; aldri merkelappen `autofix` på dem), `tools/autofix/kontroll-codex.md`, `.claude/skills/kontroll/SKILL.md`. Alle er `hoy`. I #776 bygger Codex og Claude Code kontrollerer før Jonas avgjør. Med B eller C i tillegg en ny `.github/workflows/kryss-claude.yml`.
- **Ferdig når (V4 A):**
  1. En åpen Claude-PR der `codexdom.py` gir funn for siste commit, blir rettet av Driften innen neste kjøring: én ny commit på PR-ens gren og en ny `@codex review`, uten at noen skriver noe.
  2. Andre nei på samme PR gir `venter-pa-jonas` og ingen ny retting.
  3. Rettingen telles i `laas.py teller`, tar låsen `auto/kjorer`, og starter ikke når Opus-taket er nådd.
  4. Driften rører aldri en PR som ikke er Claude-bygd, et utkast, eller en PR en annen økt eier (`prlaas.py --reservasjoner`).
  5. Ved et nei på en Codex-PR står det i Driftens melding til Jonas hva han skal sende til Codex-økta (én linje med PR-en og funnet).

## Arbeidsdelingen (Codex' forslag 15.12.2026)

| Steg | Bygger | Kontrollerer |
|---|---|---|
| Planen flettes | Claude Code | Codex |
| FS1 | Claude Code | Codex |
| FS2 | Codex | Claude Code |
| FS3 | Claude Code | Codex |
| FS4 | Codex | Claude Code |
| FS6 | Claude Code | Codex |
| FS5 | Codex | Claude Code |
| FS7 | Claude Code | Codex |
| FS8 | Codex | Claude Code |

FS2 og FS3 rører de samme filene og går etter hverandre. FS2, FS4 og FS5 rører alle `klynge.py` og ligger hos Codex, så de går heller ikke samtidig. FS4 (Codex) og FS6 (Claude Code) kan gå samtidig: de rører ulike filer.

## Rekkefølgen

FS1 først: det tar timer, og det lukker den største faren (en push til `main` uten port) før begge modellene bygger samtidig. Så FS2 og FS3 (feilrapporten og sporet), FS4 (billig og sparer Opus-kjøringer), FS6 (vakten, og kanarien som må forstås), FS5 (lukkingen trenger kodene fra FS2, og vakten fra FS6 må stå først så lukkingen kan stoppes når rapporteringen svikter) og FS7 sist.

## Valgene

**V1: Krysskontrollen.**
- **A (anbefalt):** den som ikke bygde, kontrollerer: Codex går gjennom Claude Code-økter som har endret `src/` (`@codex review` på PR-en), og en fersk Claude-agent (`/kontroll`) går gjennom Codex' endringer i `src/`. Dagens `/kontroll` er reserven når Codex ikke svarer. Tre krav (Codex 15.12.2026): kontrollen gjelder den nøyaktige commiten som flettes (som `codex_dom` i `gate.py` krever for rettingene i dag); endres koden etter kontrollen, kontrolleres endringen på nytt; og et nei fra kontrolløren kan aldri overstyres av reservekontrollen, bare av Jonas. *Fordi en annen modellfamilie ikke deler blindsonene til den som skrev koden.*
- B: bare for `hoy`.
- C: som i dag (Codex kontrollerer bare rutinens automatiske rettinger).

**V2: Lukking av saker.**
- **A (anbefalt, med Codex' presisering):** én til to uker der rutinen bare foreslår, så lukker den selv med en kommentar som sier hvorfor (versjonen, hvor mye operasjonen er brukt, døgnene), og Jonas kan åpne saken igjen. Lagring, kjøp og betaling lukkes aldri automatisk, og lukkingen stopper når rapporteringen svikter. *Fordi tiden din er det som er knappest, men treffsikkerheten må ses før vi stoler på den.*
- B: forslag i «Til avgjørelse», Jonas lukker.

**V3: FS2 og FS3 som ett eller to steg.**
- **A (anbefalt):** to steg, to PR-er, FS2 først. *Fordi lagringen er nivå 1, og en mindre PR er lettere å si ja til.*
- B: ett steg, én PR (Codex' første forslag).

## Det som er antatt eller usikkert

- **At push-vakten er på i Codex Cloud** sa Codex, men Jonas' skjermbilde av miljøet 15.12.2026 viser at installasjonsskriptet er tomt. Codex så den samme kveld aktiv i sitt kjøremiljø (en simulert push nektet), men ikke i en ny økt. Avklart samme dag: den første nye Codex-økta (PR #727) hadde vakten på ved start. Trinnene står i `docs/spill-dette/258.md`. Regelen på `main` verner `main` uansett.
- **Om `SLIPP_KEY` er satt** kan verken Claude Code eller Codex se. Jonas sjekker det i FS1 før regelen settes.
- **Bruk per funksjon** (FS5) finnes ikke for alt. Planen lukker bare der bruken kan telles.
- **Om de to kanariene med null økter** har en annen grunn enn den fra 13.12.2026, er ikke sjekket.
- **Codex' 30–50 hendelser i sporet** er målt i FS3 (16.12.2026): vakta sender sporet uten kutt, og med 45 av de lengste innslagene blir meldingen 2 113 tegn. `SPOR_N` er 40 (1 888 tegn i verste fall).

## Hva planen ikke gjør

- Ingen nye statuser eller fargekoder i sakene (Codex trakk det forslaget).
- Ingen ny felles oversikt ved siden av køen: «Øktene som kjører» er oversikten.
- Ingen endring i porten, `risiko.py`, Opus-taket eller kanariens tall.
- Ingen innsamling av lagringens innhold, spillerens tekst eller posisjon i noen rapport.

## Status

| Fase | Steg | Status |
|---|---|---|
| FS1 | 258 | ferdig 15.12.2026 (`74a9b28`): regelen på `main` prøvd av tre slipp, push-vakten i Codex Cloud sett i en ny økt, krysskontrollen i bruk på PR #727 |
| FS2 | 259 | ferdig (`8c7c6eec4`, 16.12.2026, versjon `1488af603afa` rullet ut til testutgaven via [PR #727](https://github.com/Grubleriet-AS/FishyBusiness-/pull/727)) |
| FS3 | 260 | ferdig (`828c4f8`, 16.12.2026, versjon `96785001e9d3` rullet ut til testutgaven via [PR #756](https://github.com/Grubleriet-AS/FishyBusiness-/pull/756)); `SPOR_N` 40 etter målingen («Sporet utvidet» i `docs/systemer/tilbakemelding-og-admin.md`); autonav-kallene venter på steg 143 (notert i dens rad i køen) |
| FS4 | 261 | bygd i PR #763, venter på Claude Codes kontroll av siste commit og Jonas' godkjenning |
| FS5 | 262 | venter på 263 |
| FS6 | 263 | startmelding i `docs/planer/start/263.md`, bygging avventer at 261 frigir `dagsmelding.py` |
| FS7 | 264 | venter på 258 |
| FS8 | 265 | Pågår i utkast #776. V4 A. Driften 6c retter én gang etter uttrykkelig overlevering, se `tools/autofix/kontroll-codex.md`. Kontrollert av Claude Code 25.12.2026: nei (Driften kunne aldri ta låsen i en grunn klone, og PR-er stanset uten et ord). Begge er rettet samme dag. Venter på ny kontroll, Jonas og første reelle kjøring. |

**Funnet i FS1 (15.12.2026):** GitHub åpner ingen PR uten en commit («No commits between»), så registreringen er en utkast-PR der første commit er linja under «Øktene som kjører»; og unntaket i en regel kan ikke gis til én bestemt deploy-nøkkel (`DeployKey` uten id i GitHubs API), så det er smalt bare fordi `SLIPP_KEY` er den eneste med skrivetilgang.

Startmeldingen for FS1 står i `docs/planer/start/258.md`, for FS2 i `259.md` og for FS3 i `260.md`. De andre skrives hele når valgene er besvart, av økta som avslutter steget før (regelen i `docs/planer/start/README.md`), fra fasene over.
