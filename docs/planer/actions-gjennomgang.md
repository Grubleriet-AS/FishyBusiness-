# GitHub Actions før repoet blir privat: gjennomgangen (steg 224, 11.12.2026)

Til Jonas og Magnus. Dette steget har bare lest og målt. Ingenting er endret, ingen test er slått av, og repoet er fortsatt offentlig.

Hvert tall er merket **målt** (lest fra GitHubs API, `tests/historikk.tsv` eller koden 11.12.2026), **antatt** (et overslag, med hva det bygger på) eller **ubekreftet** (ikke funnet på en side GitHub eier).

Fagord, én linje hver:

- **Workflow:** en oppskrift i `.github/workflows/` som GitHub kjører av seg selv, for eksempel «test denne rettingen» eller «rull ut».
- **Jobb:** én maskin som kjører én del av en workflow. GitHub tar betalt per jobb, rundet opp til hele minutter.
- **Runner:** maskinen som kjører jobben. GitHubs egne er «GitHub-hostede»; en vi eier selv, er en «self-hosted runner» (egen testmaskin).
- **Porten:** sjekken en automatisk retting må gjennom før den flettes (`autofix.yml`, `tools/autofix/gate.py`).
- **Regresjonen:** den store testrunden hver natt og hver uke (`regresjon.yml`).
- **3D-test:** en test som tegner spillets 3D-bilde. På GitHubs maskiner tegnes det uten grafikkort, og det er det som er tregt.

## 1. Anbefalingen

**Trim først, gjør repoet privat på GitHubs maskiner med et beløpstak, og bygg egen testmaskin først når volumet passerer rundt ti rettinger i døgnet.**

Hvorfor: rundt halvparten av minuttene i dag går til ting som ikke gir noe svar (tester som er kjent røde og kjøres to ganger, samme commit testet om igjen, en ukesrunde som aldri blir ferdig). Når det er borte, koster dagens volum rundt 1 000 til 1 600 kr i måneden, omtrent det samme som en egen maskin, og uten sikkerhetsarbeidet en egen maskin krever når koden skrives av agenter.

Tre ting må gjøres **før** byttet, ellers stopper utrullingen og slippet samme dag (del 5):

1. Kartpakkene hentes uten innlogging i dag. Alle bygg som ruller ut, bruker dem.
2. Serveren som kjører produksjonsmigreringene, henter dem uten innlogging.
3. GitHub Pages (flyttesiden for gamle spillere) slås av på gratisplanen.

Og ett funn som ikke handler om penger, men om 20-minuttersmålet: **ingen av de 13 rettingene porten flettet de siste 14 dagene, gikk alene ut til spillerne.** De ventet i snitt over et døgn på neste vanlige slipp (del 7).

## 2. De fem viktigste tallene

| | Tall | Merket |
|---|---|---|
| Minutter siste 14 dager (27.11–11.12) | 21 055 på 1 013 kjøringer og 1 523 jobber. Det er rundt 45 000 i måneden | målt |
| Hva det ville kostet privat, uten å endre noe | rundt 2 550 kr i måneden (uten engangsarbeidet med terrengkartet), rundt 3 900 kr hvis testene går 1,5 ganger tregere på de mindre maskinene private repoer får | målt minutter, antatt kurs og treghet |
| Andelen som er oppsett (Playwright, Chromium, kart, bygg) | 1 til 3 %. Oppsettet er **ikke** problemet; testene selv er 94 til 99 % | målt |
| Tester som er røde hver natt uten at noen retter dem | 40 åpne saker, 25 av dem eldre enn 14 dager. Hver rød test kjøres to ganger | målt |
| Fra «Slipp» startes til detstorebla.no har bygget | 20 til 28 minutter, median 23. Lagringsporten er 16 av dem | målt |

Kontroll mot tallene Jonas ser i GitHub for 1.–11.12: jeg får 15 054 minutter mot hans 14 466, `autofix.yml` 6 283 mot 6 248, `regresjon.yml` 6 066 mot 6 068, `deploy.yml` 1 049 mot 1 043, `migreringer.yml` 212 mot 212. Avviket er `dtm.yml` (1 200 mot 645); jeg vet ikke hvorfor GitHub viser mindre der.

## 3. Hvor minuttene går (målt, 27.11–11.12.2026)

Minuttene er regnet slik GitHub fakturerer: hver jobb rundet opp til hele minutter.

### Per workflow

| Workflow | Kjøringer | Jobber | Minutter | Andel | Røde kjøringer | Avbrutt | Hoppet over |
|---|---|---|---|---|---|---|---|
| `regresjon.yml` (regresjonen) | 15 | 135 | 10 225 | 48,6 % | 2 | 2 | 0 |
| `autofix.yml` (porten) | 459 | 808 | 7 726 | 36,7 % | 9 | 19 | 363 |
| `deploy.yml` (utrulling) | 168 | 157 | 1 379 | 6,5 % | 4 | 12 | 12 |
| `dtm.yml` (terrengkartet, engangsarbeid 2.12) | 22 | 60 | 1 200 | 5,7 % | 2 | 2 | 1 |
| `migreringer.yml` | 269 | 259 | 260 | 1,2 % | 9 | 1 | 10 |
| `autonav.yml` | 8 | 32 | 88 | 0,4 % | 7 | 1 | 0 |
| `d3d-sjo.yml` (Windows, ligger ikke på arbeidsgrenen) | 13 | 13 | 55 | 0,3 % | 1 | 1 | 0 |
| `mottak.yml`, `fiske.yml`, `ferje.yml`, `regler.yml`, `sjomerker.yml` | 29 | 29 | 89 | 0,4 % | 0 | 0 | 0 |
| `slipp.yml` | 18 | 18 | 21 | 0,1 % | 1 | 0 | 0 |
| Dependabot (gratis også i private repoer) | 12 | 12 | 12 | 0,1 % | 12 | 0 | 0 |

«Hoppet over» i `autofix.yml`: 363 av 459 kjøringer startet fordi en PR fikk en merkelapp eller en commit, og sluttet uten å gjøre noe fordi PR-en ikke var en automatisk retting. De koster ingen minutter. 89 kjøringer testet faktisk noe.

### Per jobb

| Workflow | Jobb | Antall | Minutter | Snitt | Avbrutt |
|---|---|---|---|---|---|
| regresjonen | `del` (en del av testene) | 92 | 10 066 | 109 min | 9 |
| porten | `tester` (testene på rettingens bygg) | 263 | 4 636 | 17 min | 16 |
| porten | `igjen` (røde tester kjørt på nytt) | 177 | 1 540 | 8 min | 16 |
| utrulling | `deploy` | 157 | 1 379 | 8 min | 0 |
| terrengkartet | `fetch` | 30 | 1 153 | 38 min | 1 |
| porten | `gate` (avgjørelsen, med enhetstestene) | 94 | 805 | 8 min | 14 |
| porten | `utfall` (fletter, og prøver å slippe til spillerne) | 93 | 574 | 6 min | 15 |
| migreringer | `migreringer` | 259 | 260 | 0,4 min | 0 |
| regresjonen | `balanse` | 13 | 128 | 9 min | 0 |
| porten | `plan` og `rode` (planlegger, finner røde) | 181 | 171 | under 1 min | 19 |

### Per steg i regresjonen (`del`, 92 jobber, 10 014 minutter)

| Steg | Minutter | Andel |
|---|---|---|
| Testene | 7 475 | 74,6 % |
| De røde én gang til, alene | 2 408 | 24,0 % |
| Oppsett: Playwright, Chromium, hele kysten og byggene | 100 | 1,0 % (1,1 min per jobb) |
| Utsjekking, Node, Python, opplasting | 31 | 0,3 % |

- **En natt uten 3D** koster 314 til 455 minutter (snitt rundt 365) og tar to og en halv til nesten fire timer. Rundt 30 % er «de røde én gang til».
- **Ukesrunden med 3D** kostet 3 133 og 3 026 minutter. **Begge ble avbrutt:** fem og fire av de tolv 3D-delene gikk i tidsgrensen på 340 minutter. Det er 3 069 minutter (ni jobber på 341) som ikke ga noe svar for de testene som sto igjen. Ukesrunden har altså ikke blitt ferdig noen av gangene i perioden.
- Delene er ujevne: `lite-4` tok 151 og 221 minutter, `lite-2` og `lite-3` 16 til 26. Nye tester legges bakerst i lista og havner i siste del.
- Nattkjøringen er satt til 01.17 UTC, men startet til ulike tider på døgnet, for eksempel 08.49, 17.27, 22.46 og 02.00 UTC (målt på når kjøringen ble opprettet). GitHub forsinker planlagte kjøringer; «om natta» stemmer ikke.

### Per steg i porten

| Jobb | Steg | Minutter | Andel av jobben |
|---|---|---|---|
| `tester` | Testene (med bygget av rettingen) | 4 213 | 93,7 % |
| `tester` | Playwright og Chromium | 126 | 2,8 % (0,5 min per jobb) |
| `tester` | Utsjekking (to ganger per jobb), Node, Python | 139 | 3,1 % |
| `igjen` | Testen på nytt | 1 210 | 87,4 % |
| `igjen` | Oppsett | 163 | 11,8 % |
| `gate` | Avgjørelsen | 660 | 86,8 % |
| `utfall` | «Slipper rettingen til spillerne» | 475 | 88,3 % |

### Hvorfor koster en retting rundt 95 minutter?

Målt per retting (50 rettinger, 89 kjøringer som testet noe):

- **Per kjøring:** median 47 minutter, snitt 87, 8,3 jobber. Det stemmer med «rundt 95» i GitHubs oversikt.
- **Per retting:** median 75 minutter, snitt 155, den dyreste 747. En retting testes i snitt 1,8 ganger.
- **Ventetiden** (fra kjøringen starter til porten har svart): median 31 minutter, snitt 50, hver tiende over 116.

Det er fire grunner, i rekkefølge etter størrelse:

1. **Noen få rettinger drar inn 3D-tester.** 20 av de 89 kjøringene kostet over 100 minutter hver og sto for 4 875 av 7 726 minutter (63 %). De andre 69 kostet 41 minutter i snitt. Porten kjører alle testene som dekker de endrede filene, og en fil som `08-actions.js` dekkes av 26 tester.
2. **Røde tester kjøres på nytt:** 1 540 minutter i `igjen` (20 %), pluss en del av de 660 i avgjørelsen. Av 210 kodefiler i testenes dekningsliste har 73 minst én test som er kjent rød fra regresjonen. En retting i en slik fil betaler for å bevise at testen var rød fra før.
3. **Samme commit testes om igjen:** 21 av 61 testede commits ble testet to ganger uten at koden var endret (en merkelapp som `kontroll-ok` eller `jonas-har-sett` starter alt på nytt). 1 646 minutter (21 %).
4. **Avbrutte kjøringer:** 12 kjøringer, 671 minutter, fordi en ny commit kom mens den forrige ble testet.

**Oppsett som gjentas i hver jobb er lite:** rundt ett minutt per jobb (Playwright og Chromium 0,5, to utsjekkinger 0,4, Node 0,1), til sammen rundt 430 av 7 726 minutter (under 6 %). Å lagre Chromium mellom jobbene («cache») ville spart lite.

### Utrullingen (`deploy.yml`, 157 jobber)

| Steg | Median på testadressen | Median på `main` |
|---|---|---|
| Enhetstestene av kjernen | 4,2 min | 4,1 min |
| Lagringsporten (hver spillers lagring starter med bygget) | kjører ikke | 15,8 min |
| Oppstartstesten | 0,8 min | 0,8 min |
| Kartpakkene og bygget | 0,6 min | 0,6 min |
| Opplasting og sjekk av siden | 0,3 min | 0,7 min |
| **Hele jobben** | **6,5 min** | **rundt 23 min** |

- `CLAUDE.md` sier at enhetstestene tar sekunder. De tar over fire minutter på GitHubs maskiner (målt), og 4 minutter 27 sekunder i denne økta (7 200 sjekker i 231 filer). De er to tredeler av hver utrulling til testadressen.
- 151 utrullinger til testadressen på 14 dager, snitt 11 om dagen, opptil 22. 137 kom av en push, 14 startet av porten. 11 ble avbrutt.

## 4. Hver test veid

Kildene: `tests/historikk.tsv` (8 336 kjøringer i øktene siden 5.11; **målt i øktene**, GitHubs maskiner er tregere), listene i `tests/run.py` (`D3` 101, `LITE` 250, `SOLO` 5, `HAND` 51 som bare kjøres for hånd), og sakene med merkelappen `regresjon` (62 siden 19.11).

**Det jeg ikke fikk målt:** varigheten per test på GitHubs maskiner. Den står i loggene fra regresjonen, og de kunne ikke lastes ned fra denne økta (nettverket slipper ikke gjennom til lagringen). Tallene under er øktenes median.

### Rødt: ekte feil eller støy?

En sak åpnes bare når testen er rød to ganger samme natt, andre gang alene. Støy som blir grønn andre gang, gir ingen sak.

| | Antall | Hva det sier |
|---|---|---|
| Saker i alt siden 19.11 | 62 | |
| Lukket (testen ble grønn igjen) | 22 | 12 innen tre dager: en ekte feil som ble rettet, eller en test som ble rettet |
| Åpne nå | 40 (20 lette, 19 med 3D, 1 som måler tid) | røde hver natt |
| Åpne i 14 dager eller mer | 25 | ingen har rettet dem; 23 av de 40 er merket `kronisk` |
| Tester som har vært grønne og røde på samme commit i øktene | 19 | ustabile: `docktest`, `tut`, `trip2`, `sqltest`, `routetest`, `geartest`, `maptest`, `errtest` og elleve til |

Konklusjonen: regresjonen finner ekte feil (22 saker lukket), men 25 tester har vært røde i over to uker. De gir ikke lenger noe signal, koster dobbelt hver natt, og gjør rettinger i filene de dekker, dyrere i porten.

### Tre grupper (forslag; ingen test er slått av)

| Gruppe | Antall | Tid én om gangen (øktenes median) | Regelen jeg har brukt |
|---|---|---|---|
| **A. Beholdes i porten og hver natt** | 230 | 119 min | lette tester under 5 minutter, uten gammel sak |
| **B. Flyttes til ukesregresjonen** | 96 | 816 min | alle 3D-tester, de som måler tid, og lette over 5 minutter (`tut`, `havplantest`, `colregtest`, `farttest`, `radartest`) |
| **C. Foreslås satt på vent til de er rettet** | 25 | 132 min | åpen sak i 14 dager eller mer |

Gruppe C, og hva som ikke lenger er dekket om de tas ut: `sportest`, `lemmer`, `folk2deck`, `sjobein`, `anchor3d`, `vessel3d`, `kinotest`, `skoddeshot`, `workshot`, `h2dshot`, `h3dshot`, `sprelltest`, `kapplopshot`, `sor62test`, `havtur`, `crewclip`, `hulltest`, `dyntest`, `crewwalk`, `walktest`, `ptowtest`, `yardupgtest`, `placetest`, `routetest`, `allesteder`. De står for 100 koblinger fra kodefiler i dekningslista (flest: `vessel3d` 11 filer, `routetest` 10, `kapplopshot` 9, `h3dshot` 7, `havtur` 7). I praksis dekker de ingenting i dag, fordi de er røde uansett. Det som går tapt, er at en **ny** feil i samme test ikke ses før den gamle er rettet. Det tapet har vi allerede.

Et mildere alternativ for gruppe C som gir det meste av innsparingen: la dem stå i ukesrunden, men **ikke kjør en test med åpen sak på nytt**, verken i regresjonen eller i porten.

Hva gruppe B betyr for tryggheten: en lav-risiko-retting som rører en fil med 3D-tester, blir ikke 3D-testet før den flettes. Feilen fanges da av ukesrunden, eller av nødbremsen og kanarislippet (steg 222) hvis den gir krasj. For `middels` (kjernen og 3D-motoren) kan 3D-testene stå i porten som nå.

Hele tabellen per test står i vedlegget nederst.

## 5. Det som slutter å virke når repoet blir privat

| # | Hva | Hva som skjer | Hva som må gjøres før byttet | Hvem |
|---|---|---|---|---|
| 1 | **Kartpakkene** (`tools/map/release.py`: `kart-`, `sjomerker-` og `dtm-`-releasene hentes fra `github.com/.../releases/download/` uten innlogging) | Bygget i `deploy.yml` (hver utrulling og hvert slipp), `regresjon.yml`, prøven på `/auto/` i `autofix.yml`, devcontaineren og øktene som henter hele kysten, får «ikke funnet». **Utrulling og slipp stopper.** | `release.py` må sende med et token, og workflowene må gi det. Prøves mens repoet er offentlig | en økt med Jonas (endrer `tools/` og `.github/`, som er høy risiko) |
| 2 | **Produksjonsmigreringene** (`tools/server/gate/migrer.py` leser fra `api.github.com` og `raw.githubusercontent.com` uten innlogging) | Et slipp med en migrering stopper før `main` flyttes. Trygt, men ingenting med databaseendring kommer ut | Serveren får en lesenøkkel til repoet (deploy-nøkkel, bare lesing), og `migrer.py` bruker den. `setup.sh` kjøres på nytt på portens server | økt med Jonas bygger, Jonas kjører på serveren |
| 3 | **GitHub Pages** (flyttesiden `grubleriet-as.github.io/FishyBusiness-/` med «Kopier lagringen») | På gratisplanen avpubliseres siden automatisk. Spillere som fortsatt har lagringen sin på den gamle adressen, mister veien til å kopiere den | Enten Team-planen (Pages virker da fra privat repo), eller si at siden kan gå, eller flytt den til et eget lite offentlig repo | Jonas velger (valg 2) |
| 4 | **Serverskriptene** (`tools/server/setup.sh`, `gate/setup.sh`, `vakt/setup.sh`, `flytt.sh`, `status.sh` hentes med `curl` fra `raw.githubusercontent.com`) | Kommandoene i toppen av filene og i dokumentene virker ikke. Rammer bare når en server settes opp eller sjekkes, ikke den daglige driften | Kjør fra en utsjekking i stedet (skriptene støtter det), og rett kommandoene i dokumentene | en økt |
| 5 | **Admin lager saker** (`supabase/functions/_shared/issue.mjs` bruker et token mot `api.github.com`) | Virker hvis tokenet har tilgang til private repoer. Et token laget for «bare offentlige» gir «ikke funnet» | Sjekk tokenets tilgang; bytt om nødvendig | Jonas |
| 6 | **Vern av `main`** | Det finnes ikke noe grenvern eller regelsett på `main` eller arbeidsgrenen hos GitHub i dag (målt: API-et svarer «Branch not protected», og lista over regelsett er tom). Vernet er hooks og deny-lista i øktene. Ingenting går tapt, men på gratisplanen kan det heller ikke legges til for et privat repo | Ingenting. Vil dere ha vern hos GitHub, krever det Team | Jonas velger (valg 2) |
| 7 | **Miljøet `github-pages`** (`pwa.yml`) | Miljøer («environments») finnes ikke for private repoer på gratisplanen | Følger punkt 3 | |
| 8 | **Merkelappene porten leser** (`autofix`, `kontroll-ok`, `jonas-har-sett`, `venter-pa-jonas`, `autofix-stoppet`, `regresjon`, `kronisk`) | Virker som før; merkelapper og saker er ikke bundet til planen | Ingenting | |
| 9 | **Sky-øktene, rutinene og Claude-appen** | Antatt å virke: de går gjennom Claudes GitHub-app, som må ha tilgang til repoet også når det er privat | Prøv én økt og én kjøring av Driften rett etter byttet. Se at appen er installert for organisasjonen med dette repoet valgt | Jonas |
| 10 | **Maskinene blir mindre** | Offentlige repoer får 4 kjerner og 16 GB, private 2 kjerner og 8 GB. Testene går tregere, og flere kan gå i tidsgrensene (`KYST_TIDSFAKTOR`, 340 minutter per del) | Mål én natt etter byttet før noe konkluderes | en økt |
| 11 | **Forker, stjerner og følgere** | Offentlige forker kobles fra og forblir offentlige. Stjerner og følgere slettes | Se om noen har forket repoet; koden deres blir liggende åpent | Jonas |
| 12 | **Tekster som sier at repoet er offentlig** | `tools/regresjon/RUTINE.md` linje 13 og `docs/systemer/kart-og-terreng.md` linje 171 («gratis»), kommentaren øverst i `regresjon.yml`, `tools/plan/RUTINE.md` 21, `tools/plan/OPPGAVE.md` 37, `tools/feilretting/RUTINE.md` 17, `docs/systemer/tilbakemelding-og-admin.md` 26 og 255, `redskap.md` 92, `publisering.md` 120, og `issue.mjs` | Rett «gratis». **Behold** regelen om at spillerdata aldri havner i git eller logger: et privat repo er ikke et trygt sted for dem, og GitHubs databehandleravtale dekker fortsatt ikke kontoen | en økt |
| 13 | Lenkene fra admin til GitHub (`src/admin/visning/`) | Krever innlogging hos GitHub. Jonas og Magnus har det | Ingenting | |

Det jeg **ikke fikk lest** fra denne økta (GitHubs API slapp ikke gjennom): hemmelighetene og variablene i repoet, deploy-nøklene, Pages-innstillingene, hvor mye lagring artefaktene bruker (det finnes 1 218 artefakter), og organisasjonens plan. Jonas ser dem under Settings.

### Hva planene gir for private repoer (kilde: GitHubs egne sider)

| | Free for organisasjoner | Team |
|---|---|---|
| Pris | 0 | 4 dollar per bruker per måned |
| Inkludert Actions-bruk per måned | 12 dollar, som er 2 000 minutter på vanlig Linux | 18 dollar, som er 3 000 minutter |
| Lagring for artefakter | 500 MB | 2 GB |
| Vern av grener og regelsett i private repoer | nei | ja |
| GitHub Pages fra privat repo | nei (siden avpubliseres) | ja (siden er fortsatt offentlig) |
| Miljøer og miljøhemmeligheter i private repoer | nei | ja (men ikke påkrevd godkjenning) |

- Pris per minutt, vanlig Linux med 2 kjerner: **0,006 dollar**. Linux med 4 kjerner 0,012, Windows 0,010. Hver jobb rundes opp til hele minutter. Kilder: `docs.github.com/en/billing/reference/actions-runner-pricing` og `docs.github.com/en/billing/concepts/product-billing/github-actions`.
- Uten betalingskort stopper bruken når det inkluderte er brukt opp. Det er i praksis et beløpstak.
- Egne maskiner er gratis hos GitHub nå. Avgiften på 0,002 dollar per minutt ble varslet i desember 2025 og utsatt («postponing … to re-evaluate», GitHubs innlegg 17.12.2025 i `github.com/orgs/community/discussions/182186`). Dokumentasjonen (oktober 2026) sier at egne maskiner ikke trekker fra det inkluderte.
- Sidene er lest fra kildekoden til GitHubs dokumentasjon (`github/docs`) 11.12.2026, fordi `docs.github.com` er sperret i øktas nettverk. Sitatene er ordrette derfra.

## 6. Tre veier med tall

Forutsetninger, alle **antatt**: 10,5 kr per dollar; minuttprisen 0,006 dollar; tallene uten tillegg for at private maskiner er mindre (legg på opptil 50 % for testjobbene); `dtm.yml` er engangsarbeid og holdt utenfor. Volumet i dag er 3,6 rettinger i døgnet (**målt**: 50 på 14 dager).

Dagens minutter per måned (**målt**, ganget opp fra 14 dager): regresjonen 21 900, porten 16 600 (155 per retting), utrulling 2 950, migreringer og resten 1 100. Til sammen rundt 42 500.

### Vei A: bli på GitHubs maskiner, med trimmede tester

Hva som trimmes, og hva det er bygget på:

| Tiltak | Sparer (per 14 dager, målt grunnlag) | Koster i trygghet |
|---|---|---|
| Ikke kjør en test med åpen sak på nytt (regresjonen og porten) | opptil 2 400 i regresjonen og rundt 800 i porten | ingenting: svaret er kjent |
| Ikke test samme commit to ganger i porten | 1 646 | ingenting |
| 3D-testene ut av porten for lav-risiko-rettinger | opptil 4 000 (overlapper med de to over) | en 3D-feil fra en lav retting ses først i ukesrunden, av nødbremsen eller kanarien |
| Ukesrunden med 3D én gang i måneden, eller delt så den blir ferdig | rundt 4 000 | 3D-feil oppdages senere. I dag blir runden uansett ikke ferdig |
| Enhetstestene i utrullingen bare når kjernen er endret | rundt 500 | liten: porten og øktene kjører dem allerede |
| Færre utrullinger til testadressen (del 7) | opptil 600 | ingen, hvis ingen ser på dem |

Overslag etter trimming (**antatt**): regresjonen 11 000 minutter i måneden, porten 45 minutter per retting, utrulling 1 300, resten 1 100.

### Vei B: egen testmaskin for testjobbene, uten trimming

Testjobbene (`tester`, `igjen` og `gate` i porten, `del` og `balanse` i regresjonen) flyttes til en maskin vi eier. Jobbene med nøkler blir hos GitHub.

**Holder jobbene med nøkler seg innenfor gratisminuttene?** Nei, ikke i dag. Målt 14 dager: 2 436 minutter (utrulling 1 379, `utfall` 574, migreringer 260, `plan` og `rode` 171, slipp 21, regresjonens saker 31). Det er rundt 5 200 i måneden mot 2 000 gratis (3 000 på Team). Det som går over, koster rundt 200 kr i måneden. Med enhetstestene ut av utrullingen og færre utrullinger til testadressen kommer det ned mot 3 400, og overskytende rundt 90 kr.

Maskinen: testjobbene er 36 800 minutter i måneden i dag. Én jobb om gangen ville fylt en maskin 85 % av døgnet; en maskin som kjører fire jobber samtidig, er opptatt rundt 20 % av tiden. Prisen på en slik leid maskin har jeg ikke slått opp hos en leverandør: **antatt** 600 til 1 200 kr i måneden.

**Slik settes den opp trygt når PR-ene skrives av agenter:**

- En egen maskin, ikke produksjonsserveren og ikke portens server. Ingen nøkler til dem, og brannmuren slipper den ikke inn dit.
- Ingen hemmeligheter på maskinen. Testjobbene har ingen i dag heller (de kjører med et token som bare kan lese), og slik må det bli.
- En fersk beholder (container) per jobb, som kastes etterpå, og runneren registrert for én jobb om gangen («ephemeral» eller «just-in-time»). GitHub anbefaler dette selv og advarer om at en egen maskin ellers kan bli varig kompromittert av koden den kjører.
- Bare testjobbene får merkelappen som sender dem dit. `deploy.yml`, `slipp.yml`, `migreringer.yml` og `utfall` i `autofix.yml` blir på GitHubs maskiner.
- Repoet må være privat først: GitHub fraråder egne maskiner på offentlige repoer, fordi hvem som helst kan sende en PR som kjører kode på maskinen.
- En rest som må sies: også med alt dette kjører maskinen kode en agent har skrevet, styrt av tekst som i siste ledd kan komme fra en spiller. Den må regnes som utrygg og aldri få noe den kan misbruke.

Må bygges: maskinen og oppsettet, en oppskrift for å lage runneren på nytt, `runs-on` i to workflower, overvåking (står maskinen, står jobbene i kø), og en vei tilbake til GitHubs maskiner når den er nede.

### Vei C: begge

Trim først, og flytt testjobbene til egen maskin når regningen eller volumet tilsier det.

### Tallene side om side (per måned)

| | I dag (3,6 rettinger i døgnet) | 10 i døgnet | 50 i døgnet |
|---|---|---|---|
| **Ingen endring, privat** | 42 500 min, rundt 2 550 kr | 72 500 min, rundt 4 400 kr | 258 000 min, rundt 16 100 kr |
| **A: trimmet, GitHubs maskiner** | 18 300 min, rundt 1 000 kr | 26 900 min, rundt 1 600 kr | 80 900 min, rundt 5 000 kr |
| **B: egen maskin, utrimmet** | 5 200 min hos GitHub (rundt 200 kr) + maskinen 600–1 200 kr | 8 100 min (rundt 400 kr) + maskinen | 26 100 min (rundt 1 500 kr) + to maskiner: testene fyller mer enn én |
| **C: trimmet + egen maskin** | 3 400 min (rundt 90 kr) + maskinen | rundt 5 000 min (rundt 200 kr) + maskinen | rundt 14 000 min (rundt 750 kr) + én maskin (rundt 45 % opptatt) |
| **Tid per retting i porten** | i dag: median 31 min, snitt 50, hver tiende over 116 | A og C: antatt 15–25 min | B: som i dag eller litt raskere (avhenger av maskinen) |

Alle kronetallene er **antatt** fra målte minutter. Innfører GitHub avgiften for egne maskiner (0,002 dollar per minutt), blir tillegget for vei B rundt 770 kr i måneden i dag og for vei C rundt 330 kr.

Lesningen: ved dagens volum er A billigst og enklest. Ved 50 rettinger i døgnet er C klart billigst, og B alene holder ikke uten trimming. Trimmingen trengs uansett vei.

## 7. 20 minutter fra flettet til live

### Hva det tar i dag (målt)

**Et vanlig slipp** (18 kjøringer av «Slipp»): fra workflowen startes til `detstorebla.no/version.json` har bygget, går det 20,4 til 28,1 minutter, median 23.

| Steg | Tid |
|---|---|
| «Slipp» (sjekker og flytter `main`) | 0,5–1,5 min |
| Utsjekking, Node, Python | 0,5 min |
| Enhetstestene | 4,1 min |
| Kartpakkene, bygget, oppstartstesten | 1,4 min |
| Lagringsporten på vår egen server | 15,8 min |
| Opplasting, bytte av utgave, sjekk, reléene | 1 min |

**En automatisk retting alene:** av 13 rettinger porten flettet i perioden, gikk **ingen** alene til spillerne. Workflowens egne kommentarer på PR-ene sier hvorfor:

- 6 ganger: «prøven av bygget på test.detstorebla.no/auto/ holdt ikke (oppstarten på /auto/)». Det er alle seks gangene prøven ble kjørt (#251, #254, #335, #337, #395, #522). Det ser ut som en feil i prøven eller i oppsettet av `/auto/`, ikke i rettingene.
- 6 ganger: rettingen «bygger på noe som ikke er sluppet ennå» og lot seg ikke legge rett på `main` (#243, #257, #330, #338, #462, #464).
- 1 gang (#432): flettet etter et nytt forsøk, uten eget slipp.

De ventet på neste vanlige produksjonsbygg: tidligst 0,6 til 44 timer etter flettingen, median 31 timer. Tre ganger kjørte dessuten steget alle testene på nytt mot `main` på én maskin, og brukte 116, 122 og 179 minutter på det før prøven feilet.

Før flettingen kommer portens egen tid: median 23 minutter fra kjøringen starter til rettingen er flettet, lengste 115.

### Hva som må til for 20 minutter

Fra flettet til live er det i dag minst 23 minutter selv når alt virker, og for en retting alene kommer porten mot `main`, bygget og prøven på `/auto/` først (10 til 17 minutter i de lette tilfellene). Realistisk i dag: 35 til 45 minutter, hvis prøven hadde virket.

| Endring | Sparer | Koster i trygghet |
|---|---|---|
| Rett prøven på `/auto/` (feiler hver gang) | gjør veien mulig i det hele tatt | ingenting; i dag stopper den alt |
| Dropp enhetstestene i utrullingen på `main` når porten nettopp har kjørt dem på samme kode | 4 min | liten |
| Ikke kjør alle testene på nytt mot `main` når rettingen legger seg rent på; bare rettingens egne tester og oppstarten | 10 min til 3 timer | liten når `main` og arbeidsgrenen er like i de filene; større når de har sklidd fra hverandre |
| Slipp oftere, så `main` og arbeidsgrenen ikke sklir fra hverandre (seks av tretten rettinger strandet på det) | gjør at rettinger faktisk kan gå alene | hver vanlige endring står kortere på testadressen |
| Lagringsporten: bare lagringene som er endret siden forrige slipp, eller parallelt med bygget | opptil 10 min | må vurderes nøye: dette er vernet mot tapt lagring, øverst på prioriteringslista. Den vokser også med antall spillere |

**Realistisk mål:** 20 til 25 minutter fra flettet til live for en lav-risiko-retting, når prøven på `/auto/` er rettet, enhetstestene ikke kjøres to ganger og porten mot `main` er smal. Under 20 minutter krever at lagringsporten blir raskere, og det bør ikke skje uten en egen gjennomgang.

**Det dette berører:**

- **Seks timer på testadressen** gjelder nattslippet, ikke rettinger alene. Men klokka måles fra siste bygg på testadressen (`at` i `version.json`), og med 11 utrullinger om dagen nullstilles den hele tiden. Regelen holder i praksis bare om natta.
- **Nattslippet** (03–05) er nettet som tar ut alt som ikke kunne gå alene. Det bør stå.
- **Kanarien** (steg 222) gjør det tryggere å slippe raskt, men legger til ventetid for de spillerne som ikke er i kanarigruppa (antatt to timer i planen). «Live for alle på 20 minutter» og «kanari i to timer» kan ikke begge gjelde; «live for kanarigruppa på 20 minutter» kan.

### Kanarien slik den er bygd (steg 222, PR #528, lest 11.12.2026; ikke flettet, bryteren `KANARI` av)

**Etterpå (steg 226, 11.12.2026):** forslag 1 under er bygd. Jobben venter ikke lenger; en retting som blir klar mens en kanari går, står i kø (merkelappen `kanari-ko`) og startes av workflowen «Kanari». Forslag 2 (samling) er ikke bygd, etter Jonas' valg. Se «Køen bak kanarien» i `docs/systemer/publisering.md`. Punktet om betalte minutter og nøklene under beskriver det som var.

Lest fra grenen `grunnmur/g4-kanari` (`tools/server/kanari.json` og `autofix.yml` der), ikke prøvd:

- **Tallene:** 50 % av spillerne får rettingen først, i 60 til 150 minutter og minst 60 økter, bare mellom kl. 07 og 22, og **én kanari om gangen**.
- **Taket på dagtid:** 15 timer delt på 60 til 150 minutter gir **6 til 15 rettinger alene i døgnet**, ikke flere. Ved 10 rettinger i døgnet er køen full det meste av dagen; ved 50 går det ikke uten å samle dem.
- **Ventingen er betalte minutter:** med bryteren på venter jobben `utfall` inne i Actions i inntil 170 minutter på at en kanari som går, blir ferdig (tidsgrensen på jobben er hevet fra 180 til 360 minutter). I et privat repo er det opptil 170 minutter, rundt 11 kr, per retting som må vente. Venter ti rettinger i døgnet en time hver, er det 18 000 minutter og rundt 1 100 kr i måneden for en maskin som bare står og venter (**antatt** ventetid). Jobben har dessuten utrullingsnøklene i seg mens den venter.
- **20-minuttersmålet:** med kanarien på er en retting tidligst hos halvparten av spillerne etter 20 til 25 minutter, og hos alle 60 til 150 minutter senere, pluss køen foran. Hva som skjer med en retting som blir klar mellom 22 og 07, har jeg ikke lest.

To forslag (ikke bygd; grenen er ikke denne øktas):

1. **Legg ventingen utenfor jobben.** Jobben spør én gang; er en kanari i gang, legger den rettingen i en kø og slutter, og serveren eller neste kjøring av Driften tar den når kanarien er ferdig. Da koster ventingen ingenting, og nøklene står ikke i en ventende jobb.
2. **Samle rettingene som er klare, i én kanari.** Da er taket antall kanarier, ikke antall rettinger. Prisen er at en tilbakerulling tar med seg alle i bunken, og at det blir vanskeligere å se hvilken som var skyld.

### Hvor mye av utrullingen til testadressen trengs?

Målt: 151 utrullinger på 14 dager, 6,5 minutter hver, rundt 1 000 minutter. 14 ble startet av porten etter en fletting; 137 kom av en push til arbeidsgrenen som rørte `src/`, kartoppsettet eller serverfilene.

Hvem som faktisk åpner testadressen etter en utrulling, kan jeg ikke måle herfra. Det som kan sies: rettinger porten fletter, ruller ut uten at noen ser på resultatet (porten har testet dem), og det samme gjelder det arbeidsrutinen pusher om natta. Testadressen trengs når Jonas eller Magnus skal se på noe, og som grunnlag for nattslippet.

Et forslag som ikke fjerner noe dere bruker: rull ut til testadressen når en økt ber om det («rull ut»), og ellers samlet én gang i timen når noe er endret, i stedet for etter hver push.

## 8. Valgene til Jonas og Magnus

**Valg 1: Hvilken vei?**

- **A (anbefalt): Trim, bli privat på GitHubs maskiner uten betalingskort eller med et lavt tak, og mål i to uker.** Rundt 1 000–1 600 kr i måneden ved dagens volum, ingen ny maskin å passe på.
- B: Egen testmaskin med en gang, uten trimming. Billigere hos GitHub, men maskinen koster det samme som A sparer, og den må sikres og passes.
- C: Trim nå, og bygg egen maskin som eget steg når dere nærmer dere ti rettinger i døgnet eller regningen passerer rundt 1 500 kr i måneden. Dette er A med en avtalt terskel.

**Valg 2: Hvilken GitHub-plan?**

- **A (anbefalt): Team for de to brukerne, 8 dollar i måneden.** Flyttesiden på Pages overlever, `main` kan få ekte vern hos GitHub, og dere får 3 000 minutter.
- B: Gratisplanen. Flyttesiden forsvinner, og `main` kan ikke vernes hos GitHub.
- C: Gratisplanen, og flyttesiden flyttes til et eget lite offentlig repo.

**Valg 3: De 25 testene som har vært røde i over to uker**

- **A (anbefalt): La dem stå, men kjør ikke en test med åpen sak på nytt.** Ingen test slås av, og det meste av innsparingen kommer.
- B: Sett dem på vent (ut av natta og porten) til de er rettet, og lag ett steg i køen for å rette eller endre dem.
- C: Ingen endring.

**Valg 4: 3D-testene i porten**

- **A (anbefalt): Ut av porten for lav-risiko-rettinger, inn for `middels`.** Lav risiko er grensesnittet og tekst; `middels` er kjernen og 3D-motoren, der 3D-testene betyr mest.
- B: Ut for alle. Billigst, men en 3D-feil ses senere.
- C: Som i dag.

**Valg 5: 20-minuttersmålet**

- **A (anbefalt): Sikt på 20–25 minutter, og la lagringsporten være i fred.** Rett prøven på `/auto/`, slutt å kjøre enhetstestene to ganger, gjør porten mot `main` smal.
- B: Sikt på under 20, med en egen gjennomgang av lagringsporten først.
- C: La det stå til kanarien (steg 222) er ferdig, og bestem da.

Uansett valg: før bryteren `KANARI` slås på i et privat repo, bør ventingen ligge utenfor jobben, og dere bør bestemme om flere rettinger skal samles i én kanari (se «Kanarien slik den er bygd» i del 7). Målet blir da «hos kanarigruppa på 20–25 minutter, hos alle innen to til tre timer».

**Valg 6: Utrullingen til testadressen**

- **A (anbefalt): Når en økt ber om det, og ellers samlet én gang i timen.**
- B: Som i dag, etter hver push.
- C: Bare når en økt ber om det, og før nattslippet.

## 9. Det som er ubekreftet eller ikke målt

- **Hvor mye tregere testene går på 2 kjerner.** Private repoer får halvparten så store maskiner. Antatt opptil 50 % tregere; må måles en natt etter byttet.
- **Varighet per test på GitHubs maskiner.** Loggene kunne ikke lastes ned herfra; tabellen bruker øktenes tall.
- **At nedlasting av release-filer og `raw.githubusercontent.com` krever innlogging for et privat repo.** Ikke funnet som en egen setning i GitHubs dokumentasjon, men API-et gir «ikke funnet» uten innlogging (bekreftet), og slik oppfører private repoer seg. Prøv det på et lite privat prøverepo før byttet.
- **Om release-filene (19,6 GB i 168 releaser) teller mot noen lagringskvote.** Dokumentasjonen sier bare at det ikke er noen grense på størrelse eller båndbredde.
- **Om avgiften for egne maskiner kommer.** Utsatt uten ny dato, ikke avlyst.
- **Prisen på en egen testmaskin.** Ikke slått opp hos en leverandør.
- **Kronekursen** (10,5 kr per dollar) og alle kronebeløpene.
- **Innsparingen per tiltak i vei A.** Tiltakene overlapper; totalen (fra 42 500 til rundt 18 300 minutter) er et overslag, ikke en måling.
- **Hvem som ser på testadressen** etter en utrulling.
- **Kanarien** (PR #528) er lest, ikke prøvd; ventetiden per retting er et overslag, og hva som skjer med en retting om natta, er ikke lest.
- **Hvorfor prøven på `/auto/` feiler.** Jeg har bare lest workflowens kommentarer, ikke loggene.
- **Hvorfor `dtm.yml` er 1 200 minutter hos meg og 645 hos GitHub.**
- **Innstillingene i repoet** (hemmeligheter, variabler, deploy-nøkler, Pages, organisasjonens plan, lagringen artefaktene bruker) kunne ikke leses fra økta.
- **At sky-øktene og rutinene virker uendret** mot et privat repo.

## Vedlegg: hver test

Kolonnene: **Slag** (lett, 3D eller tid); **Min** er medianen av grønne kjøringer i øktene, i minutter (– betyr aldri kjørt i historikken); **Kjørt** og **Røde** er fra `tests/historikk.tsv` siden 5.11 (`u` betyr grønn og rød på samme commit); **Sak nå** er en åpen sak fra regresjonen og hvor gammel den er; **Saker lukket** er hvor mange ganger en sak for testen er lukket; **Filer** er hvor mange kodefiler i `src/` som drar testen inn i porten.

### Gruppe A: beholdes i porten og hver natt

| Test | Slag | Min | Kjørt | Røde | Sak nå | Saker lukket | Filer |
|---|---|---|---|---|---|---|---|
| `stromtest` | lett | 4.8 | 6 | 0 | – | 0 | 1 |
| `mobtest` | lett | 3.4 | 48 | 6 u | – | 0 | 7 |
| `kjoptest` | lett | 3.0 | 70 | 17 | – | 0 | 2 |
| `etikett` | lett | 2.9 | 28 | 2 | – | 0 | 1 |
| `telefonflate` | lett | 2.6 | 52 | 7 | – | 1 | 4 |
| `bootgtest` | lett | 2.4 | 34 | 0 | – | 0 | 2 |
| `starttest` | lett | 2.3 | 49 | 0 | – | 0 | 6 |
| `vhfui` | lett | 2.3 | 9 | 1 | – | 0 | 6 |
| `driftsplan2gui` | lett | 2.2 | 25 | 15 | – | 0 | 0 |
| `kaiover` | lett | 2.1 | 21 | 1 | – | 0 | 2 |
| `roetest` | lett | 2.0 | 48 | 4 | – | 0 | 3 |
| `jobbstripe` | lett | 2.0 | 23 | 6 | – | 0 | 1 |
| `driftsplan2kyst` | lett | 1.8 | 34 | 6 u | åpen 3 d | 1 | 4 |
| `tabtest` | lett | 1.8 | 34 | 3 | – | 0 | 2 |
| `hengtest` | lett | 1.8 | 15 | 0 | – | 0 | 2 |
| `utfrakai` | lett | 1.6 | 31 | 0 | – | 0 | 4 |
| `csptest` | lett | 1.5 | 33 | 5 | – | 0 | 3 |
| `uishots` | lett | 1.5 | 87 | 4 | – | 0 | 3 |
| `brottaar` | lett | 1.4 | 7 | 0 | – | 0 | 0 |
| `hudtest` | lett | 1.4 | 91 | 6 | – | 0 | 3 |
| `guesttest` | lett | 1.4 | 44 | 1 | – | 0 | 2 |
| `vhftest` | lett | 1.2 | 1 | 0 | – | 0 | 0 |
| `synctest` | lett | 1.2 | 35 | 11 | – | 0 | 1 |
| `bwtest` | lett | 1.2 | 16 | 1 | – | 0 | 7 |
| `kanaltest` | lett | 1.1 | 24 | 3 | – | 0 | 3 |
| `streaktest` | lett | 1.1 | 10 | 0 | – | 0 | 0 |
| `docktest` | lett | 1.1 | 312 | 48 u | – | 0 | 18 |
| `sqltest` | lett | 0.9 | 51 | 21 u | – | 2 | 0 |
| `opptest` | lett | 0.9 | 84 | 24 | – | 0 | 10 |
| `kartlegging` | lett | 0.8 | 18 | 0 | – | 0 | 0 |
| `boostklokke` | lett | 0.8 | 27 | 1 | – | 0 | 2 |
| `rttest` | lett | 0.8 | 22 | 7 | – | 0 | 1 |
| `installtest` | lett | 0.8 | 13 | 0 | – | 0 | 1 |
| `dockrow` | lett | 0.7 | 63 | 1 | – | 0 | 2 |
| `opsowntest` | lett | 0.7 | 39 | 1 | – | 1 | 4 |
| `progweek` | lett | 0.7 | 31 | 0 | – | 0 | 5 |
| `fasittest` | lett | 0.7 | 40 | 4 | – | 0 | 6 |
| `fixtest` | lett | 0.6 | 17 | 0 | – | 0 | 2 |
| `profiltest` | lett | 0.6 | 22 | 5 | – | 0 | 2 |
| `vhfaudio` | lett | 0.6 | 5 | 1 | – | 0 | 2 |
| `cloudtest` | lett | 0.6 | 69 | 25 | – | 0 | 15 |
| `skagtest` | lett | 0.6 | 15 | 2 | åpen 5 d, kronisk | 0 | 1 |
| `hoppskytest` | lett | 0.6 | 13 | 0 | – | 0 | 4 |
| `errtest` | lett | 0.6 | 39 | 5 u | – | 0 | 5 |
| `trip2` | lett | 0.6 | 247 | 5 u | – | 0 | 30 |
| `fleet2test` | lett | 0.6 | 65 | 10 | – | 1 | 7 |
| `folk2shot` | lett | 0.6 | 6 | 0 | – | 0 | 4 |
| `driftsplan3test` | lett | 0.6 | 38 | 6 u | åpen 4 d, kronisk | 0 | 3 |
| `d4dorer` | lett | 0.6 | 13 | 2 | – | 0 | 1 |
| `geartest` | lett | 0.6 | 118 | 33 u | – | 2 | 12 |
| `shoptest` | lett | 0.6 | 82 | 2 | – | 0 | 9 |
| `hailltest` | lett | 0.6 | 23 | 4 | – | 0 | 2 |
| `driftsplan2ui` | lett | 0.5 | 45 | 3 | – | 0 | 1 |
| `navbarshot` | lett | 0.5 | 36 | 1 | – | 0 | 1 |
| `pwatest` | lett | 0.5 | 24 | 1 | – | 0 | 8 |
| `kvotemarkedtest` | lett | 0.5 | 48 | 6 | – | 0 | 7 |
| `boottest` | lett | 0.5 | 280 | 2 | – | 0 | 18 |
| `lag2fadder` | lett | 0.5 | 18 | 5 | – | 0 | 5 |
| `lagringtest` | lett | 0.5 | 2 | 0 | – | 0 | 2 |
| `kapplop` | lett | 0.5 | 18 | 5 | – | 0 | 2 |
| `autonav2` | lett | 0.4 | 2 | 0 | – | 0 | 1 |
| `kvotemaal` | lett | 0.4 | 19 | 2 | – | 0 | 4 |
| `nettest` | lett | 0.4 | 28 | 9 | – | 0 | 2 |
| `booktest` | lett | 0.4 | 50 | 5 | – | 0 | 5 |
| `maptest` | lett | 0.4 | 26 | 4 u | – | 0 | 4 |
| `helmtest` | lett | 0.4 | 32 | 2 u | – | 0 | 4 |
| `lag2coop` | lett | 0.4 | 16 | 6 | – | 0 | 1 |
| `lag2kanal` | lett | 0.4 | 22 | 5 | – | 0 | 1 |
| `autonavtest` | lett | 0.4 | 88 | 22 | – | 0 | 10 |
| `posttest` | lett | 0.4 | 31 | 1 | – | 0 | 4 |
| `telefontilbake` | lett | 0.4 | 3 | 0 | – | 0 | 8 |
| `megletest` | lett | 0.4 | 51 | 1 | – | 0 | 7 |
| `itemcardtest` | lett | 0.4 | 59 | 27 | – | 0 | 7 |
| `pushtest` | lett | 0.4 | 30 | 3 | – | 0 | 2 |
| `rundshot` | lett | 0.4 | 20 | 2 | – | 0 | 3 |
| `nedetest` | lett | 0.4 | 13 | 0 | – | 0 | 2 |
| `skipdrift` | lett | 0.4 | 34 | 2 | – | 1 | 4 |
| `tidetest` | lett | 0.4 | 25 | 0 | – | 0 | 4 |
| `worktest` | lett | 0.4 | 113 | 51 | – | 0 | 8 |
| `mig2test` | lett | 0.4 | 14 | 1 | – | 0 | 1 |
| `lag2hjelp` | lett | 0.4 | 11 | 3 | – | 0 | 1 |
| `mannskapsordre` | lett | 0.4 | 6 | 1 | – | 0 | 1 |
| `romtest` | lett | 0.4 | 29 | 7 | – | 0 | 7 |
| `lybtest` | lett | 0.4 | 21 | 2 | – | 0 | 2 |
| `lag2avt` | lett | 0.4 | 33 | 7 | – | 0 | 2 |
| `vesseltest` | lett | 0.3 | 119 | 21 | – | 0 | 33 |
| `lag2test` | lett | 0.3 | 41 | 7 u | – | 0 | 1 |
| `maletest` | lett | 0.3 | 47 | 1 | – | 0 | 5 |
| `navntest` | lett | 0.3 | 2 | 0 | – | 0 | 1 |
| `krabbefabrikktest` | lett | 0.3 | 51 | 1 | – | 0 | 7 |
| `worldtest` | lett | 0.3 | 35 | 1 | – | 0 | 4 |
| `selltest` | lett | 0.3 | 61 | 2 | – | 0 | 5 |
| `seatest` | lett | 0.3 | 13 | 0 | – | 0 | 3 |
| `havnstengt` | lett | 0.3 | 11 | 2 | – | 0 | 2 |
| `kotest` | lett | 0.3 | 18 | 3 | – | 0 | 1 |
| `draftlooptest` | lett | 0.3 | 15 | 0 | – | 0 | 2 |
| `lag2uke` | lett | 0.3 | 21 | 2 | – | 0 | 2 |
| `lag2liga` | lett | 0.3 | 6 | 0 | – | 0 | 2 |
| `pokertest` | lett | 0.3 | 18 | 5 | åpen 1 d | 0 | 3 |
| `ferrytest` | lett | 0.3 | 15 | 2 | – | 0 | 2 |
| `havkart` | lett | 0.3 | 4 | 0 | – | 0 | 3 |
| `tattest` | lett | 0.3 | 28 | 1 | – | 0 | 4 |
| `timetest` | lett | 0.3 | 11 | 2 | – | 0 | 1 |
| `trinntest` | lett | 0.3 | 17 | 7 | – | 1 | 8 |
| `kalendertest` | lett | 0.3 | 7 | 0 | – | 0 | 3 |
| `gatetest` | lett | 0.3 | 9 | 0 | – | 0 | 0 |
| `naustclear` | lett | 0.3 | 8 | 0 | – | 0 | 0 |
| `vederlagvarsel` | lett | 0.3 | 7 | 1 | – | 0 | 3 |
| `planhjem` | lett | 0.3 | 10 | 3 | – | 0 | 1 |
| `sponsor2test` | lett | 0.3 | 26 | 1 | – | 0 | 4 |
| `skiptest` | lett | 0.3 | 70 | 3 | – | 0 | 7 |
| `hbtest` | lett | 0.3 | 50 | 3 | – | 0 | 1 |
| `turtest` | lett | 0.3 | 76 | 5 | – | 0 | 9 |
| `havntest` | lett | 0.3 | 21 | 1 | – | 0 | 3 |
| `loretest` | lett | 0.3 | 8 | 0 | – | 0 | 1 |
| `towtest` | lett | 0.3 | 32 | 1 | – | 0 | 3 |
| `lanterntest` | lett | 0.3 | 38 | 0 | – | 0 | 6 |
| `harbourtest` | lett | 0.3 | 32 | 1 | – | 0 | 5 |
| `stabtest` | lett | 0.3 | 19 | 0 | – | 0 | 1 |
| `mannskapshot` | lett | 0.3 | 26 | 2 | – | 0 | 4 |
| `lukket` | lett | 0.3 | 15 | 1 | – | 0 | 5 |
| `ordtest` | lett | 0.3 | 8 | 0 | – | 0 | 0 |
| `searchtest` | lett | 0.2 | 9 | 0 | – | 0 | 1 |
| `merketest` | lett | 0.2 | 37 | 1 | – | 0 | 4 |
| `fartstidtest` | lett | 0.2 | 33 | 10 | – | 0 | 3 |
| `feedbacktest` | lett | 0.2 | 9 | 0 | – | 0 | 1 |
| `rorbutest` | lett | 0.2 | 42 | 3 | – | 0 | 7 |
| `airtest` | lett | 0.2 | 8 | 0 | – | 0 | 2 |
| `legmemotest` | lett | 0.2 | 19 | 1 | – | 0 | 3 |
| `istest` | lett | 0.2 | 10 | 1 | – | 0 | 2 |
| `fabrikktest` | lett | 0.2 | 31 | 8 | – | 0 | 3 |
| `kystkarttest` | lett | 0.2 | 13 | 0 | – | 0 | 3 |
| `driftsplan2map` | lett | 0.2 | 33 | 2 | – | 0 | 2 |
| `slidertest` | lett | 0.2 | 16 | 1 | – | 0 | 1 |
| `looktest` | lett | 0.2 | 19 | 0 | – | 0 | 3 |
| `r4test` | lett | 0.2 | 54 | 1 | – | 0 | 5 |
| `keeptest` | lett | 0.2 | 41 | 1 | – | 0 | 3 |
| `decktest` | lett | 0.2 | 58 | 1 | – | 0 | 4 |
| `fleet3test` | lett | 0.2 | 48 | 1 | – | 0 | 3 |
| `fuelcal` | lett | 0.2 | 28 | 0 | – | 0 | 2 |
| `bunktest` | lett | 0.2 | 28 | 1 | – | 0 | 3 |
| `aerendshot` | lett | 0.2 | 17 | 0 | – | 0 | 3 |
| `laerlingshot` | lett | 0.2 | 18 | 0 | – | 0 | 3 |
| `innloggtest` | lett | 0.2 | 16 | 9 | – | 0 | 2 |
| `climtest` | lett | 0.2 | 22 | 0 | – | 0 | 2 |
| `sidetab` | lett | 0.2 | 28 | 1 | – | 0 | 2 |
| `regnrtest` | lett | 0.2 | 14 | 0 | – | 0 | 1 |
| `admintest` | lett | 0.2 | 88 | 10 | – | 0 | 29 |
| `simday` | lett | 0.2 | 43 | 0 | – | 0 | 8 |
| `calib` | lett | 0.2 | 35 | 0 | – | 0 | 7 |
| `jigalongtest` | lett | 0.2 | 43 | 7 | – | 0 | 2 |
| `projtest` | lett | 0.2 | 8 | 0 | – | 0 | 1 |
| `snokrabbetest` | lett | 0.2 | 42 | 2 | – | 0 | 4 |
| `kvtest` | lett | 0.2 | 24 | 0 | – | 0 | 4 |
| `planlaas_ui` | lett | 0.2 | 10 | 0 | – | 0 | 2 |
| `avtaleshot` | lett | 0.2 | 21 | 0 | – | 0 | 3 |
| `rulestest` | lett | 0.2 | 29 | 3 | åpen 3 d, kronisk | 0 | 3 |
| `kartkorridortest` | lett | 0.2 | 5 | 1 | – | 0 | 0 |
| `fangstboot` | lett | 0.2 | 3 | 1 | – | 0 | 1 |
| `jukseboot` | lett | 0.2 | 20 | 0 | – | 0 | 1 |
| `havflaate` | lett | 0.2 | 18 | 0 | – | 0 | 3 |
| `sponsortest` | lett | 0.2 | 15 | 0 | – | 0 | 2 |
| `sleeptest` | lett | 0.2 | 29 | 3 | – | 0 | 2 |
| `kvfulltest` | lett | 0.2 | 24 | 3 | – | 0 | 4 |
| `autolinetest` | lett | 0.2 | 55 | 2 | – | 0 | 10 |
| `kystvakttest` | lett | 0.2 | 31 | 7 | – | 0 | 5 |
| `caretest` | lett | 0.2 | 42 | 3 | – | 0 | 2 |
| `adminbuytest` | lett | 0.2 | 28 | 0 | – | 0 | 2 |
| `utryggtest` | lett | 0.2 | 10 | 4 u | – | 0 | 2 |
| `sonetest` | lett | 0.1 | 21 | 0 | – | 0 | 4 |
| `lagtest` | lett | 0.1 | 22 | 3 | – | 0 | 5 |
| `boktest` | lett | 0.1 | 45 | 5 | – | 0 | 4 |
| `cashfxtest` | lett | 0.1 | 27 | 2 | – | 0 | 4 |
| `guidetest` | lett | 0.1 | 51 | 6 | – | 0 | 1 |
| `npctest` | lett | 0.1 | 45 | 5 | – | 0 | 8 |
| `vervtest` | lett | 0.1 | 15 | 0 | – | 0 | 2 |
| `vakttest` | lett | 0.1 | 3 | 0 | – | 0 | 0 |
| `uketest` | lett | 0.1 | 16 | 0 | – | 0 | 5 |
| `lotttest` | lett | 0.1 | 41 | 2 | – | 0 | 4 |
| `crewlifetest` | lett | 0.1 | 47 | 6 | – | 0 | 2 |
| `friendtest` | lett | 0.1 | 18 | 1 | – | 0 | 1 |
| `savestest` | lett | 0.1 | 29 | 0 | – | 0 | 1 |
| `anchortest` | lett | 0.1 | 16 | 0 | – | 0 | 2 |
| `tutdrift` | lett | 0.1 | 21 | 1 | – | 0 | 1 |
| `marktest` | lett | 0.1 | 23 | 3 | – | 0 | 3 |
| `naustleia` | lett | 0.1 | 23 | 0 | – | 0 | 3 |
| `lagrefeiltest` | lett | 0.1 | 14 | 1 | – | 0 | 1 |
| `quotatest` | lett | 0.1 | 69 | 7 u | – | 0 | 6 |
| `wpchiptest` | lett | 0.1 | 2 | 0 | – | 0 | 1 |
| `ordredekk` | lett | 0.1 | 2 | 0 | – | 0 | 2 |
| `skattetest` | lett | 0.1 | 27 | 0 | – | 0 | 2 |
| `anchorswing` | lett | 0.1 | 13 | 1 | – | 0 | 1 |
| `selfcrew` | lett | 0.1 | 47 | 2 | – | 0 | 4 |
| `regmarktest` | lett | 0.1 | 29 | 0 | – | 0 | 4 |
| `icestep` | lett | 0.1 | 11 | 1 | – | 0 | 1 |
| `tutfull` | lett | 0.1 | 45 | 3 | – | 0 | 4 |
| `obstest` | lett | 0.1 | 36 | 9 | – | 0 | 3 |
| `seasontest` | lett | 0.1 | 22 | 0 | – | 0 | 5 |
| `bktest` | lett | 0.1 | 47 | 3 | åpen 5 d, kronisk | 1 | 8 |
| `hopptest` | lett | 0.1 | 33 | 5 | – | 0 | 3 |
| `sharetest` | lett | 0.1 | 13 | 1 | – | 1 | 1 |
| `haillplass` | lett | 0.1 | 26 | 0 | – | 0 | 2 |
| `eventtest` | lett | 0.1 | 16 | 0 | – | 0 | 3 |
| `seaworktest` | lett | 0.1 | 19 | 1 | – | 0 | 2 |
| `hailtest` | lett | 0.1 | 13 | 0 | – | 0 | 1 |
| `gbtest` | lett | 0.1 | 9 | 0 | – | 0 | 1 |
| `heatgeartest` | lett | 0.1 | 11 | 0 | – | 0 | 2 |
| `stedertest` | lett | 0.1 | 13 | 0 | – | 0 | 3 |
| `heatpick` | lett | 0.1 | 19 | 1 | – | 0 | 2 |
| `soundtest` | lett | 0.1 | 14 | 1 | – | 0 | 1 |
| `fetchsaves` | lett | 0.1 | 1 | 0 | – | 0 | 0 |
| `anvtreff` | lett | 0.1 | 4 | 2 | – | 0 | 1 |
| `turlinjetest` | lett | 0.1 | 34 | 2 | – | 0 | 5 |
| `batkjoptest` | lett | 0.1 | 5 | 0 | – | 0 | 1 |
| `vederlagtest` | lett | 0.1 | 8 | 2 | – | 0 | 3 |
| `rectest` | lett | 0.1 | 14 | 1 | åpen 8 d, kronisk | 0 | 2 |
| `plantsaytest` | lett | 0.1 | 10 | 0 | – | 0 | 1 |
| `peergear` | lett | 0.1 | 33 | 0 | – | 0 | 3 |
| `planstartkai` | lett | 0.1 | 3 | 0 | – | 0 | 1 |
| `korrtest` | lett | 0.1 | 17 | 4 | – | 0 | 1 |
| `hooktest` | lett | 0.0 | 15 | 0 | – | 0 | 0 |
| `dtmbake` | lett | 0.0 | 2 | 0 | åpen 8 d, kronisk | 0 | 0 |
| `mannskapflytt` | lett | – | 0 | 0 | – | 0 | 3 |
| `rutestopp` | lett | – | 0 | 0 | – | 0 | 1 |
| `trangut` | lett | – | 0 | 0 | – | 0 | 1 |
| `waketest` | lett | – | 0 | 0 | – | 0 | 1 |
| `kaiut` | lett | – | 0 | 0 | – | 0 | 1 |
| `leppetest` | lett | – | 0 | 0 | – | 0 | 3 |
| `ordkvalitet` | lett | – | 0 | 0 | – | 0 | 2 |
| `landfast` | lett | – | 0 | 0 | – | 0 | 2 |

### Gruppe B: flyttes til ukesregresjonen

| Test | Slag | Min | Kjørt | Røde | Sak nå | Saker lukket | Filer |
|---|---|---|---|---|---|---|---|
| `sea3d` | 3D | 59.1 | 20 | 14 | – | 0 | 7 |
| `hull3d` | 3D | 37.5 | 15 | 3 | – | 0 | 3 |
| `flaggshot` | 3D | 33.9 | 5 | 2 | – | 0 | 3 |
| `sp44shot` | 3D | 31.5 | 6 | 5 | – | 0 | 1 |
| `havshot` | 3D | 26.3 | 1 | 0 | – | 0 | 1 |
| `tut` | 3D | 23.6 | 63 | 11 u | – | 2 | 13 |
| `signtest` | 3D | 22.9 | 2 | 1 | – | 1 | 3 |
| `trytest` | 3D | 22.8 | 10 | 6 | – | 0 | 4 |
| `navnshot` | 3D | 22.7 | 6 | 1 | – | 0 | 2 |
| `trackfollow` | 3D | 22.2 | 29 | 12 | – | 1 | 3 |
| `teleport3d` | 3D | 20.0 | 10 | 1 | – | 0 | 10 |
| `havplantest` | lett | 18.4 | 38 | 29 | åpen 5 d, kronisk | 0 | 4 |
| `wetshot` | 3D | 17.6 | 4 | 0 | – | 0 | 7 |
| `hoppshot` | 3D | 14.2 | 11 | 6 | – | 0 | 2 |
| `coast3d` | 3D | 13.8 | 8 | 4 | – | 0 | 5 |
| `kystshot` | 3D | 12.7 | 9 | 6 | – | 0 | 2 |
| `vindshot` | 3D | 12.6 | 8 | 0 | – | 0 | 5 |
| `mobshot` | 3D | 12.4 | 3 | 1 | – | 0 | 3 |
| `oppshot` | 3D | 12.3 | 2 | 1 | – | 0 | 3 |
| `potshot` | 3D | 12.1 | 8 | 6 | – | 0 | 3 |
| `yardtest` | 3D | 11.8 | 3 | 0 | – | 0 | 2 |
| `havnshot` | 3D | 11.2 | 2 | 0 | – | 0 | 4 |
| `colregtest` | lett | 11.1 | 59 | 7 | – | 0 | 8 |
| `deckshot` | 3D | 10.8 | 7 | 6 | – | 1 | 8 |
| `vectest` | 3D | 10.6 | 24 | 6 | – | 0 | 12 |
| `seabedtest` | 3D | 10.4 | 4 | 1 | – | 0 | 2 |
| `sitetest` | 3D | 10.1 | 8 | 7 | – | 0 | 5 |
| `jigshot` | 3D | 9.6 | 5 | 0 | – | 0 | 6 |
| `benchshot` | 3D | 9.2 | 5 | 0 | – | 0 | 4 |
| `profshot` | 3D | 8.2 | 4 | 0 | – | 1 | 3 |
| `fintest` | 3D | 7.4 | 1 | 0 | – | 0 | 3 |
| `stamper3d` | 3D | 7.0 | 1 | 0 | – | 0 | 3 |
| `fellessjo` | 3D | 6.5 | 19 | 11 | åpen 11 d | 0 | 1 |
| `lighttest` | 3D | 6.5 | 5 | 0 | – | 0 | 4 |
| `helmjit` | 3D | 6.4 | 1 | 0 | – | 0 | 2 |
| `farttest` | lett | 6.4 | 23 | 2 | – | 0 | 7 |
| `signcoast` | 3D | 6.3 | 1 | 0 | – | 0 | 2 |
| `radartest` | lett | 6.0 | 6 | 2 | – | 0 | 4 |
| `f1test` | 3D | 5.6 | 15 | 0 | – | 0 | 7 |
| `unittest` | 3D | 5.5 | 20 | 13 | – | 0 | 11 |
| `kystshot_st` | 3D | 5.5 | 5 | 0 | – | 0 | 2 |
| `sunshot` | 3D | 5.2 | 4 | 0 | – | 0 | 2 |
| `brottshot` | 3D | 5.0 | 4 | 1 | – | 0 | 2 |
| `monster` | 3D | 4.8 | 3 | 0 | – | 0 | 4 |
| `heattest` | tid | 4.6 | 28 | 2 | – | 0 | 10 |
| `anchorlight3d` | 3D | 4.2 | 14 | 5 u | åpen 11 d | 0 | 4 |
| `haultest` | 3D | 3.8 | 7 | 0 | – | 0 | 5 |
| `seatrytest` | 3D | 3.6 | 10 | 0 | – | 0 | 2 |
| `gl1test` | 3D | 3.4 | 1 | 0 | – | 0 | 4 |
| `nearedge` | 3D | 3.4 | 1 | 0 | – | 0 | 1 |
| `ultratest` | 3D | 3.2 | 2 | 0 | – | 1 | 2 |
| `markettest` | 3D | 2.9 | 24 | 7 | – | 0 | 7 |
| `qdowntest` | 3D | 2.8 | 1 | 0 | – | 0 | 2 |
| `wakeshot` | 3D | 2.4 | 8 | 1 | – | 0 | 2 |
| `skumkant` | 3D | 2.4 | 4 | 1 | – | 0 | 2 |
| `naust3dtest` | 3D | 2.3 | 1 | 0 | – | 0 | 2 |
| `skytest` | 3D | 2.2 | 6 | 3 | – | 0 | 2 |
| `stromshot` | 3D | 2.2 | 1 | 0 | – | 0 | 1 |
| `saytest` | 3D | 1.7 | 5 | 0 | – | 0 | 1 |
| `pubfolk` | 3D | 1.7 | 11 | 1 | åpen 4 d | 0 | 3 |
| `pikseltest` | 3D | 1.6 | 2 | 0 | – | 0 | 4 |
| `driftsplan2test` | tid | 1.6 | 76 | 34 u | – | 0 | 5 |
| `landtest` | tid | 1.6 | 15 | 1 u | – | 0 | 9 |
| `pubfolk2` | 3D | 1.4 | 7 | 3 | – | 0 | 2 |
| `pubmidt` | 3D | 1.4 | 8 | 2 | – | 0 | 3 |
| `bunkertest` | 3D | 1.2 | 7 | 0 | – | 0 | 3 |
| `gfxtest` | 3D | 1.1 | 8 | 1 | åpen 4 d | 0 | 2 |
| `pubtest` | 3D | 1.1 | 20 | 1 | – | 0 | 6 |
| `charttest` | tid | 0.8 | 33 | 9 | – | 0 | 4 |
| `dbg23o` | 3D | 0.7 | 82 | 4 | – | 0 | 30 |
| `moortest` | 3D | 0.7 | 20 | 5 u | – | 0 | 6 |
| `mellomsjotest` | 3D | 0.5 | 1 | 0 | – | 0 | 2 |
| `krengtest` | 3D | – | 0 | 0 | – | 0 | 1 |
| `kaishot` | 3D | – | 7 | 7 | åpen 11 d | 0 | 5 |
| `lifeshot` | 3D | – | 0 | 0 | – | 0 | 5 |
| `treeshot` | 3D | – | 0 | 0 | – | 0 | 2 |
| `tral3d` | 3D | – | 6 | 6 | åpen 11 d | 0 | 8 |
| `camtest` | 3D | – | 0 | 0 | – | 1 | 3 |
| `aurorashot` | 3D | – | 0 | 0 | – | 1 | 0 |
| `brotest` | 3D | – | 3 | 3 | – | 1 | 9 |
| `svalbardtest` | 3D | – | 0 | 0 | – | 0 | 1 |
| `merkeshot` | 3D | – | 0 | 0 | – | 0 | 1 |
| `dekk125d` | 3D | – | 0 | 0 | – | 0 | 0 |
| `fugletest` | 3D | – | 0 | 0 | – | 0 | 4 |
| `enhetshot` | 3D | – | 1 | 1 | – | 0 | 1 |
| `as1valga` | 3D | – | 0 | 0 | – | 0 | 0 |
| `npcshot` | 3D | – | 3 | 3 | – | 0 | 8 |
| `npcshot_st` | 3D | – | 0 | 0 | – | 0 | 6 |
| `npcshot_fisk` | 3D | – | 0 | 0 | – | 0 | 7 |
| `folk2maal` | 3D | – | 0 | 0 | – | 0 | 5 |
| `fotgli` | 3D | – | 0 | 0 | – | 0 | 3 |
| `folk2fall` | 3D | – | 0 | 0 | – | 0 | 1 |
| `dtmtest` | 3D | – | 0 | 0 | – | 0 | 3 |
| `dtmshot` | 3D | – | 1 | 1 | – | 0 | 3 |
| `sjoflimmer` | 3D | – | 0 | 0 | – | 0 | 1 |
| `chunkstart` | 3D | – | 0 | 0 | – | 0 | 2 |

### Gruppe C: åpen sak i 14 dager eller mer

| Test | Slag | Min | Kjørt | Røde | Sak nå | Saker lukket | Filer |
|---|---|---|---|---|---|---|---|
| `kapplopshot` | 3D | 34.3 | 10 | 7 | åpen 21 d | 0 | 9 |
| `kinotest` | 3D | 16.4 | 7 | 1 | åpen 21 d | 0 | 3 |
| `sprelltest` | 3D | 15.9 | 5 | 2 | åpen 18 d | 0 | 5 |
| `sportest` | 3D | 10.9 | 9 | 3 | åpen 18 d | 0 | 3 |
| `folk2deck` | 3D | 6.0 | 3 | 2 | åpen 18 d, kronisk | 0 | 5 |
| `hulltest` | lett | 1.2 | 33 | 6 | åpen 22 d, kronisk | 0 | 3 |
| `sor62test` | lett | 1.1 | 17 | 5 | åpen 15 d, kronisk | 0 | 1 |
| `routetest` | tid | 0.7 | 42 | 13 u | åpen 18 d, kronisk | 0 | 10 |
| `yardupgtest` | lett | 0.2 | 30 | 12 | åpen 22 d, kronisk | 0 | 2 |
| `crewwalk` | lett | 0.2 | 27 | 5 | åpen 22 d, kronisk | 0 | 1 |
| `ptowtest` | lett | 0.1 | 11 | 6 | åpen 22 d, kronisk | 0 | 1 |
| `placetest` | lett | 0.1 | 31 | 7 | åpen 22 d, kronisk | 0 | 4 |
| `lemmer` | 3D | – | 1 | 1 | åpen 18 d, kronisk | 0 | 2 |
| `sjobein` | 3D | – | 0 | 0 | åpen 18 d, kronisk | 0 | 3 |
| `anchor3d` | 3D | – | 1 | 1 | åpen 18 d, kronisk | 0 | 2 |
| `vessel3d` | 3D | – | 1 | 1 | åpen 18 d | 0 | 11 |
| `skoddeshot` | 3D | – | 0 | 0 | åpen 18 d | 0 | 0 |
| `workshot` | 3D | – | 4 | 4 | åpen 18 d | 0 | 4 |
| `h2dshot` | 3D | – | 0 | 0 | åpen 18 d | 0 | 3 |
| `h3dshot` | 3D | – | 1 | 1 | åpen 18 d | 0 | 7 |
| `havtur` | lett | – | 29 | 29 | åpen 22 d, kronisk | 0 | 7 |
| `crewclip` | lett | – | 48 | 48 | åpen 22 d, kronisk | 0 | 6 |
| `dyntest` | lett | – | 34 | 34 | åpen 22 d, kronisk | 0 | 3 |
| `walktest` | lett | – | 33 | 33 | åpen 22 d, kronisk | 0 | 3 |
| `allesteder` | lett | – | 6 | 6 | åpen 22 d, kronisk | 0 | 2 |

## Tillegg: tallene etter trimmingen (steg 228, 11.12.2026)

Steg 228 bygde de tre tiltakene som ikke koster noe i trygghet (valg 3 A, «samme commit testes ikke to ganger», og ukesrunden delt så den blir ferdig), og valg 4 A (3D-testene ut av porten for lav risiko). Valg 6 A og enhetstestene i valg 5 A ble også bygd og målt, og tatt ut igjen samme dag da Jonas snudde valg 6 til «som i dag»; se «De tre valgene» under. Dette er det samme regnestykket på de samme 14 dagene (27.11–11.12.2026): hva tiltakene **ville ha spart** om de hadde stått på da. Ingenting er målt etter at de kom i drift; det må leses av etter to uker.

Grunnlaget, alt **målt** fra GitHubs API 11.12.2026: kjøringene og jobbene med stegene sine (regresjonen 15 kjøringer og 10 225 minutter, som i del 3; porten fram til rapportens 459. kjøring, 7 757 minutter mot 7 726 da rapporten ble skrevet, fordi noen jobber ble ferdige etterpå), jobbloggene for alle de 92 delene av regresjonen, alle de 62 sakene `regresjon` med når de ble åpnet og lukket, og hver flytting av arbeidsgrenen (300 på 19 dager).

**En retting av rapporten:** del 4 og del 9 sier at varigheten per test på GitHubs maskiner ikke kunne måles. Artefaktene kan fortsatt ikke lastes ned fra en økt, men jobbloggene kan (`gh api repos/<repo>/actions/jobs/<id>/logs`), og de har `run.py`s linjer med sekunder per test. Tallene per test under er derfor **målt på GitHubs maskiner**.

### Tiltak 1: en test med åpen sak kjøres ikke på nytt

| | Før | Ville spart | Merket |
|---|---|---|---|
| Regresjonen, steget «de røde én gang til» | 2 408 min | **2 012 min** (84 %) | målt steg for steg; innen hver del er stegets minutter fordelt på de røde testene etter hvor lenge de tok første gang, og de med åpen sak da kjøringen startet, er regnet som spart |
| av dette: de 11 nettene uten 3D | 1 183 min | 1 087 min, rundt 99 per natt (en natt kostet 314 til 455) | målt |
| av dette: de to ukesrundene | 1 223 min | 922 min | målt |
| Porten, jobben `igjen`, slik det står på (fersk sak, tre vilkår) | 163 jobber, 1 564 min | **13 jobber, 109 min** | målt: hele jobben når saken var skrevet av regresjonen, testen var rød i siste regresjon som kjørte den, og ingen commit på arbeidsgrenen hadde rørt testens filer siden |
| Porten, om enhver åpen sak hadde talt (bygd først, tatt ut) | | 62 jobber, 973 min | målt |

Rapporten anslo «opptil 2 400 i regresjonen og rundt 800 i porten». Målt: 2 012 i regresjonen. I porten 109, ikke 973: den andre uavhengige kontrollen fant at en åpen sak alene vinket gjennom en test som var blitt grønn igjen (en retting for testen flettet, saken åpen til neste regresjon, og neste retting som knekker testen, ble «rød fra før»). Med vilkårene som stenger det hullet, treffer tiltaket sjelden, fordi rettingene i porten nettopp rører filene testene dekker.

Ikke med i tallet for porten: røde tester ut over de seks som får egen maskin, kjøres i jobben `gate`, og de med åpen sak spares der også. Det kan ikke skilles ut av stegenes tider.

### Tiltak 2: samme commit testes ikke to ganger i porten (bygd, ikke koblet inn)

| | Kjøringer som ville truffet | Ville spart | Merket |
|---|---|---|---|
| Samme commit og samme base (ordlyden i startmeldingen; `LAGRET_ANNEN_BASE = False`) | 1 av 80 | 68 min | målt |
| Samme commit uansett base, alt gjenbrukt (det rapporten regnet med) | 21 av 80 | 1 625 min | målt; rapporten sa 1 646 |
| Samme commit uansett base, og alt som avhenger av basen kjørt på nytt (`LAGRET_ANNEN_BASE = True`; slik funksjonene i `gate.py` er bygd) | 21 av 80 | **rundt 1 180 min** | målt grunnlag (testjobbene på rettingens bygg og det meste av `gate`), antatt at `gate` da tar 4 minutter |

**Tiltaket står ikke på.** Det ble bygd med workflowens mellomlager og tatt ut samme dag: jobbene som kjører PR-ens kode, kan skrive i det mellomlageret, så én PR kunne skrevet «resultatene» til en annen. Funksjonene står i `gate.py` med selvtest; koblingen trenger en kilde PR-kode ikke kan skrive. Tallene under er hva det ville spart.

**Funnet om basen:** Startmeldingen krevde «nøyaktig den commiten og den basen». Arbeidsgrenen flyttes i snitt 16 ganger i døgnet, så når `kontroll-ok` eller `jonas-har-sett` settes, er basen nesten alltid en annen enn da commiten ble testet. Med kravet om samme base treffer tiltaket nesten aldri.

Kravet er strengere enn tryggheten trenger: porten bygger og tester PR-ens tre slik det er, ikke flettet med arbeidsgrenen. Svarene fra rettingens eget bygg kan derfor ikke bli annerledes av at arbeidsgrenen flytter seg. Bare tre ting avhenger av basen: hvilke tester som velges (dekningslista), rettingens egne tester kjørt på arbeidsgrenen («rød test først»), og en rød test kjørt på arbeidsgrenen for å se om den var rød fra før. Den tredje raden i tabellen gjenbruker det første og kjører de tre siste på nytt. Koordinatoren svarte «A» på funnet 11.12.2026, så den står på; den strenge er én linje unna.

Fra samme dag avbryter heller ikke en merkelapp testene som går (kjøringen for merkelappen venter og tar avgjørelsen fra det lagrede). I perioden ble 12 kjøringer avbrutt halvveis (671 minutter i rapporten); hvor mange av dem som skyldtes en merkelapp og ikke en ny commit, er **ikke målt**.

### Tiltak 3: ukesrunden med 3D blir ferdig

Dette tiltaket sparer ingen minutter. Det gjør at minuttene gir svar.

| | 30.11 | 07.12 | Merket |
|---|---|---|---|
| 3D-delene og tidsmålingene, slik de gikk | 2 830 min på 12 deler, 5 avbrutt (1 705 min) | 2 566 min på 13 deler, 4 avbrutt (1 364 min) | målt |
| Første kjøring per gammel del, med målt tid per test | 59 til 389 min; fire deler over 289 | | målt (høyeste målte tid per test) |

Hvorfor de gamle delene sprakk: åtte tester per maskin etter hverandre, og noen tester tar alene over to timer på GitHubs maskin. Målt: `npcshot_fisk` 150 min (ut på tidsgrensen), `vessel3d` 144, `sea3d` 121, `oppshot` 119, `kapplopshot` 100, `dtmshot` 80, `deckshot` 80. En rød test uten sak ble i tillegg kjørt én gang til.

Den nye delingen (`deler.py pakk`): hver test teller med sitt verste fall, tidsgrensen i `tests/run.py` ganger to (GitHubs maskiner), og én gang til hvis den ikke har åpen sak. Ingen maskin får mer enn 300 minutter i verste fall; jobbens grense er 340.

| | Tall | Merket |
|---|---|---|
| Maskiner | 32 for 3D og 2 for dem som måler tid (12 og 1 før), høyst 16 om gangen | målt på listene 11.12.2026 |
| Verste fall per maskin | 150 til 300 min | regnet fra tidsgrensene |
| Lengste maskin med de målte tidene | 300 min (`npcshot_fisk` alene: ut på grensen to ganger) | målt tid per test; fire tester som aldri er nådd (`gl1test`, `sjoflimmer`, `chunkstart`, `autoprovetest`), er satt til tidsgrensen |
| Hele ukesrundens 3D og tid, første uke | rundt 3 560 min (3 522 for testene, rundt 1,1 min oppsett per maskin) | målt tid per test, antatt at de røde uten sak er røde igjen |
| Ukene etter, når de røde har fått sak | rundt 2 650 min | som over |

Ukesrunden blir altså ikke billigere enn de avbrutte rundene (2 830 og 2 566 minutter), men alle testene får et svar. De 3 069 minuttene rapporten kalte «uten svar», blir til minutter med svar, ikke til sparte minutter. Raden i vei A i del 6 («rundt 4 000 spart») gjelder bare alternativet der ukesrunden går én gang i måneden; det er ikke bygd.

### De tre valgene (Jonas svarte A på alle 11.12.2026, og snudde valg 6 samme dag)

| Valg | Ville spart på de 14 dagene | Merket |
|---|---|---|
| **Valg 4 A: 3D-testene ut av porten for `lav`** | rundt **400 min** (13 kjøringer) | antatt: klassen er regnet fra filene i hver PR (15 lave, 25 middels, 9 høye av 49 rettinger), og en testjobbs minutter er fordelt på testene etter øktenes tider. Rapporten sa «opptil 4 000»: det meste av 3D-testingen i porten gjelder `middels`, som fortsatt 3D-testes |
| **Valg 6 A: utrullingen til testadressen på forespørsel og én gang i timen** | **rundt null** | simulert på de målte utrullingene: 102 utrullinger mot 151, men timesjekken er en egen jobb (346 timer, ett fakturert minutt hver) |
| **Enhetstestene i utrullingen bare når kjernen, testene eller det de leser, er endret** | **rundt null** | simulert: 101 av de 102 utrullingene hadde en endring i noe enhetstestene leser |

Regnestykket for utrullingen: før 151 utrullinger à 6,5 minutter, rundt 980 minutter. Etter: 359 minutter til timesjekken og de 13 forespørslene, pluss 101 utrullinger med enhetstestene (6,5) og 1 uten (2,5), til sammen rundt 1 020 minutter. Det er **ikke en innsparing**.

**Jonas snudde valg 6 til B («som i dag», etter hver push) samme dag**, på grunnlag av tallene over og av at GitHub starter planlagte kjøringer i dette repoet 8 til 14 timer for sent (regresjonen, planlagt 01.17 UTC, startet 09.52, 12.49 og 15.24), så en timesutrulling kunne latt nattslippet stå. Valg 6 A er tatt ut igjen før noe ble flettet, og enhetstestene i utrullingen sammen med det: uten merket fra forrige utrulling kan «siden forrige utrulling» ikke regnes trygt, og innsparingen var uansett rundt null. **Utrullingen står altså som før steget**, og bare valg 4 A av de tre står på.

Hvorfor de to ikke sparte noe:

- **Enhetstestene leser mer enn kjernen.** Enkelte tester leser hele `src/js/ui/` og `src/js/view3d/`, og andre leser `src/data/`, migreringene og verktøy. Med en smal regel (bare `src/js/core/`, testene, `src/index.html` og `src/data/`) ville 67 av 102 utrullinger kjørt dem; da kjøres ikke en enhetstest som leser en UI-fil, når bare den UI-fila er endret. Jonas: tryggheten går foran de få minuttene.
- **Timesjekken ville kostet rundt 720 minutter i måneden alene** når repoet er privat.
- Rapportens anslag («opptil 600» og «rundt 500») regnet ikke med noen av delene.

### Summen, og hva en retting koster

| | Før (14 dager) | Etter, slik det står på | Merket |
|---|---|---|---|
| Regresjonen, nettene (11) | 4 050 min | 2 963 min | målt grunnlag |
| Regresjonen, de to ukesrundene | 6 159 min, ikke ferdige | rundt 7 700 min første gang (to uker à 3 560 pluss delene uten 3D), rundt 5 900 når de røde har fått sak; ferdige | antatt fra målte tider per test |
| Porten, kjøringene som testet noe (80): ferske saker | 7 743 min | 7 634 min (−109) | målt grunnlag |
| Porten med valg 4 A i tillegg | | rundt 7 230 min | antatt |
| Porten: hele kysten i byggene | | rundt +300 til +450 min | antatt fra 1,1 min per jobb i regresjonen |
| Porten per retting (49), median | 83 min | 83 min | målt grunnlag |
| Porten per retting, snitt | 158 min | 156 min | målt grunnlag |
| Porten per kjøring, median | 64,5 min | 62,5 min | målt grunnlag |
| Utrullingen til testadressen | rundt 980 min | uendret | målt |

**Porten blir altså ikke merkbart billigere av dette steget.** Det som ville gjort den billigere, er gjenbruket for samme commit (rundt 1 180 minutter, median 64 per retting), som venter på en trygg kilde. Det steget gir porten, er riktigere svar: hele kysten i bygget, ingen avgjørelse fra en avbrutt kjøring, og 3D-testene ute for lav risiko.

Rapporten oppga median 75 minutter per retting og 47 per kjøring. Jeg teller bare kjøringene der testjobben faktisk gikk, og samler dem per gren; derfor 83 og 64,5 før. Før og etter er regnet på samme måte.

Per måned (ganget med 30/14, **antatt** at volumet er det samme): nettene fra rundt 8 700 til 6 350 minutter, ukesrundene fra rundt 13 200 uten svar til rundt 12 600 med svar, porten omtrent uendret (rundt −1 100 for ferske saker og valg 4 A, rundt +800 for kysten), utrullingen uendret. Til sammen sparer det som står på, rundt **3 000 minutter i måneden** av rapportens rundt 42 500, nesten alt i regresjonen. Vei A la opp til 24 000. Forskjellen: ukesrunden blir ferdig i stedet for sjeldnere, 3D-testene står fortsatt i porten for `middels`, gjenbruket for samme commit står ikke på, sakene teller bare når de er ferske, og utrullingen er uendret.

### Ikke målt

- Ingenting er målt etter at tiltakene kom i drift.
- Portens mellomlager er tatt ut; antakelsen om hvem som kan skrive i det, er derfor ikke lenger noe steget hviler på.
- **Porten tester nå på et bygg med hele kysten** (lagt til etter PR #536). Det legger til rundt ett minutt per testjobb i porten (målt i regresjonen, der det samme oppsettet er 1,1 min per jobb); det er ikke trukket fra i tallene over. Med 263 testjobber og 177 `igjen`-jobber på 14 dager er det i størrelsen 300 til 450 minutter før de andre tiltakene, mindre etter.
- **Ubekreftet om GitHub:** om `cancelled()` i en jobbs `if` er sann etter at en nødvendig jobb gikk ut på sin egen tidsgrense (kjøring 47794438293 tyder på det). Er den det, blir en PR der en testdel går ut på tid, stående uten merkelapp og kommentar: trygt, men stille.
- Valg 4 A er regnet, ikke målt. Portens workflow er ikke kjørt (det ville testet en ekte retting); regresjonens prøvekjøring på PR #543 er grønn, med saklista lest hos GitHub.
- Hvor mange maskiner GitHub lar gå samtidig på kontoen (antatt 20 på gratisplanen; derfor `max-parallel: 16`).
