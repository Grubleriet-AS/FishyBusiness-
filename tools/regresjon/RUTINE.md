# Regresjonen (D5; i GitHub Actions fra 19.11.2026, live-drift fase 5)

Jonas 19.11.2026: «flytt nattlig og ukentlig regresjon over til GitHub Actions (regresjon.yml) slik at testkjøringene går uten Claude-tokens og eventuelle nye røde tester plukkes opp automatisk av triagen i «Driften»». Om hvor det røde skal stå: «Saker» (én GitHub-sak per rød test).

Regresjonen er workflowen `.github/workflows/regresjon.yml`, uten modell. De to planlagte Claude-oppgavene «Nattlig regresjon» og «Ukentlig regresjon» (`trig_013Aut9VYSRkSPkQjUh17A36`) står på pause fra den første grønne kjøringen av workflowen; de slettes ikke, så historikken deres står.

## Når og hva

- **Hver natt kl. 01.17 UTC** (02.17 norsk vintertid): enhetstestene og testene uten 3D i fire deler side om side (`tools/regresjon/deler.py --json natt --lite 4`), og balansesjekken (`simday`, `progweek`, `fiskeplay`, uten 3D, frø 1).
- **Natt til mandag** også 3D-testene (etter hverandre på hver maskin, så aldri to 3D-tester samtidig på én maskin) og testene som måler tid (alene på egne maskiner).
- **Ukesrunden deles etter tidsgrensene** (steg 228, 11.12.2026; `deler.py pakk`): før sto 3D-testene åtte per maskin, og 30.11 og 07.12.2026 gikk fem og fire av de tolv delene i jobbens 340 minutter, så runden ble aldri ferdig. Målt fra jobbloggene tok `vessel3d` 8 663 s og `sea3d` 7 029 s på GitHubs maskin, og de gamle delene opptil 389 minutter i første kjøring. Nå får ingen maskin mer enn den blir ferdig med i verste fall: hver test ut på sin tidsgrense (`LONG` i `tests/run.py`, ganger `KYST_TIDSFAKTOR`) og hver rød test uten åpen sak én gang til, til sammen høyst 300 minutter. Det ga 32 maskiner for 3D og 2 for dem som måler tid med sakene som var åpne 11.12.2026 (36 og 2 om ingen test hadde hatt sak; 12 og 1 før; med de fem delene uten 3D 39 i alt), høyst 16 om gangen (`max-parallel`). Ingen test er tatt ut. `python3 tools/regresjon/deler.py --selftest` sjekker at tallene er workflowens egne og at ingen del går over.
- **For hånd:** «Run workflow» på «Regresjonen» med `natt` eller `uke`.
- **En PR som endrer workflowen eller `tools/regresjon/`** kjører en prøve: enhetstestene, `boottest` og `errtest`, og `saker.py --dry` (skriver ingen saker).
- Hver del bygger med hele kysten (`tools/map/game.py`, `node build.mjs`) på arbeidsgrenen. Repoet er offentlig, så GitHubs maskiner er gratis; en jobb har høyst seks timer.
- **Testene som tegner 3D uten å være 3D-tester** (`tut`, `markettest`, `DRAWS3D` i `tests/run.py`) går på en egen maskin (`tegner-3d`), og alle tidsgrensene i `run.py` er doble (`KYST_TIDSFAKTOR=2`): GitHubs maskiner tegner SwiftShader langsommere enn øktene, og `tut` gikk ut på tid to ganger første natt (19.11.2026, saken #150).
- **Skjermbildene får minst 300 s, ganger `KYST_TIDSFAKTOR`** (27.11.2026, `shot_limit` i `tests/_env.py`): natt til mandag 23.11.2026 var ni tester røde to ganger med samme slutt, «Page.screenshot: Timeout … exceeded» (`aurorashot`, `skoddeshot`, `deckshot`, `workshot`, `brotest`, `h2dshot`, `camtest`, `vessel3d`, `ultratest`; sakene #185–#188, #190, #196, #199–#201). Alle ga bildet 120 s; testene som selv gir bildet 300 s, var grønne på de samme maskinene. Grensa er ingen sjekk: en høyere grense i en test står, og et bilde som henger, stoppes fortsatt.
- **`sqltest` som vanlig bruker:** GitHubs maskin kjører ikke som root. Til 19.11.2026 var serverens valg skrevet bare for `su`-skallet, og PostgreSQL startet ikke (saken #149); nå sendes de riktig begge veier.

## Det røde: én sak per test (`tools/regresjon/saker.py`)

- **Rød to ganger:** en test som er rød, kjøres én gang til alene (`saker.py igjen`). Testene kjører med frø (`seed=1`), så rød to ganger er en feil i koden eller i testen, ikke et dårlig kast. Da åpnes eller oppdateres saken `regresjon` for testen: sjekklinja, antall netter på rad, filene testen dekker (`COVER` i `tests/run.py`), commitene som rørte dem fra regresjonen før den første røde natta, og lenke til kjøringen og loggene (artefaktene `logg-<del>`, 90 dager).
- **En test med åpen sak kjøres ikke på nytt** (steg 228, 11.12.2026; Jonas: «la oss trimme testingen», valg 3 A i `docs/planer/actions-gjennomgang.md`): jobben `plan` leser de åpne sakene én gang (`saker.py apne`), og en rød test som alt har en sak, kjøres ikke én gang til alene. Svaret er kjent: saken står, natta telles og `kronisk` settes som før. Er testen grønn i første kjøring, lukkes saken som før. Bare saker workflowen selv (`github-actions[bot]`) eller repoets folk har skrevet, teller. Svarer ikke GitHub, er lista tom, og alle røde kjøres to ganger som før. Er saken borte når natta summeres, åpnes ingen ny sak på én rød kjøring. Det som går tapt, og det er villet: en test med åpen sak som er rød én gang og ville vært grønn alene, sto før som «ustabil» og rørte ikke saken; nå telles natta, også mot `kronisk`, og saken lukkes først når testen er grønn i første kjøring. Å beholde «ustabil» ville krevd nettopp den andre kjøringen tiltaket tar bort. Målt 27.11–11.12.2026: 2 012 av 2 408 minutter i dette steget gjaldt tester som alt hadde åpen sak.
- **Kronisk:** tre netter på rad på samme test gir merkelappen `kronisk` (CLAUDE.md, «Kronisk røde tester»).
- **Sortering uten modell (steg 261 FS4, 16.12.2026).** `saker.py igjen` leser `tests/out/logs/<test>.txt` før et nytt forsøk kan overskrive loggen. `resultat-*.json` tar med signalet og kjøretiden for hvert rødt forsøk. Summen merker en manglende Python-pakke `avhengighet` og en feil ved start av Playwright-nettleseren `testmiljo` når de røde forsøkene peker på samme årsak. En vanlig `FEIL`-linje eller en tidsgrense på et klikk inne i spillet går til vanlig triage.
- **Tidsavbrudd og tidligere feil.** `treg` krever at testløperen stoppet hvert røde forsøk og at kjøretiden var minst det dobbelte av vanlig tid og minst 60 sekunder over den. Vanlig tid er medianen av de daglige medianene fra inntil fem av de siste 14 dagene med grønne kjøringer i samme tegnemodus, minst to dager, fra `tests/historikk.tsv` og kopiene under `docs/regresjon/`. `fantes-for` krever samme røde sjekk på forrige commit i samme tegnemodus, uten en grønn eller annen rød sjekk på den commiten i historikken. Ved manglende grunnlag går saken til vanlig triage.
- **Merkelappene følger siste røde resultat.** `saker.py saker` oppdaterer bare sorteringens egne merker og legger til `kronisk` når nettene tilsier det. En grønn test lukker saken også etter sortering. Prøvejobben i `regresjon.yml` bruker fortsatt `--dry` og viser bare hva som ville skjedd.
- **Ustabil:** rød, så grønn alene. Ingen sak; den står i oppsummeringen av kjøringen.
- **Grønn:** en test som er grønn, lukker saken sin med en kommentar.
- **Ikke kjørt i natt** (3D og tidsmålingene mellom mandagene): saken står urørt.
- **Triagen.** `tools/triage/klynge.py` sender `avhengighet`, `testmiljo` og `treg` utenom Opus-køen, også når saken er `kronisk`. `tools/triage/dagsmelding.py` viser sakene med merkelapp og lenke. Andre åpne `regresjon`-saker, også `fantes-for`, blir tekniske klynger med risiko etter filene testen dekker og vekt 3 (`kronisk` 4). Driften tar dem etter spillernes feil, innenfor Opus-taket. En PR som nevner `klynge:<id>` eller en sak med `trenger-jonas` gjør at klyngen hoppes over.
- **Ingen retter testen for å få den grønn:** koden rettes. Å endre eller slå av en sjekk krever Jonas (CLAUDE.md).

## Balansen

Utskriften fra `simday`, `progweek` og `fiskeplay` står i den ene saken `balanse` («Balansesjekken natt for natt»). Hver natt sammenlignes linje for linje med natta før: samme ord med tallene tatt ut er samme linje, og et tall som har flyttet seg mer enn 15 %, står øverst i saken (og i en kommentar). Ingen modell tolker tallene, og ingen rutine retter balansen: Driften leser ikke saken. Det er Jonas som avgjør.

## Absolutte regler

- Workflowen pusher ingenting: ingen git, ingen backlog, ingen `docs/regresjon/`. Den skriver bare saker (`issues: write` i den siste jobben).
- Den hopper aldri over, slår av eller myker opp en test eller en sjekk.
- En del som ikke blir ferdig (maskinen, bygget eller tidsgrensen), gjør kjøringen rød, og testene i den delen står urørt i sakene den natta. GitHub sender da e-post til Jonas.

## Før 19.11.2026

Fra 26.10.2026 var regresjonen to planlagte Claude-økter (natt til mandag med 3D, de andre nettene uten), som skrev backloggen 10.6 og loggene i `docs/regresjon/<dato>/` og flettet rapporten selv. Loggene derfra står i `docs/regresjon/`, og `tests/run.py historikk` leser dem fortsatt.
