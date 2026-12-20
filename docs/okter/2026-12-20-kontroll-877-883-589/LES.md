# Kontroll av PR #877, PR #883 og sak #589 (20.–21.12.2026)

Måleskript, utskrifter og bilder fra en kontrolløkt (Jonas' økt, grenen `claude/admiring-tesla-ydt52l`). Ingenting her er
spillkode eller en test i `tests/`: skriptene er egne forsøk med syntetiske data, og de kjøres bare for hånd. Ingen fil her
leses av bygget, porten eller rutinene.

Skriptene ble kjørt fra en midlertidig mappe. De som henter `_env` fra `tests/`, har stien `/home/user/FishyBusiness-/tests`
skrevet inn øverst; bytt den til repoets `tests/` før de kjøres et annet sted. Oppsett som testene ellers: `pip install
playwright==1.63.0`, bygg først.

## PR #877: Googles gjengiver og «sw Error: Rejected» (`877/`)

- `exp877.py <dist> <merkelapp>`: app-bygget (`KYST_PWA=1 node build.mjs`) i ekte Chromium, med en stedfortreder for skyen som
  skriver ned alt spillet sender til `tm_error`. I kopien av den bygde sida må `https://sb.test` legges til i `connect-src`
  (app-bygget har ikke teststubben i innholdsreglene).
- `exp877-uten.log`, `exp877-med.log`: uten og med rettingen (`f5c4bbd`), 11 av 11 sjekker i begge. `exp877-med-ny.log`: rettingen
  flettet inn i arbeidsgrenen `6b49880` 21.12, 11 av 11.
- `unit1.mjs`: kjører én enhetstest alene (brukt til å se PR-ens test rød med fem feil lagt inn med vilje).

**Bekreftet:** uten rettingen sender Googles gjengiver «sw Error: Rejected» som spillets feil, med rettingen ingenting. En annen
avsender, ekte feil i registreringen (fila mangler, kan ikke tolkes, er omdirigert) og fem ekte spillerfeil sendes som før, også hos
Googles gjengiver. I produksjon hadde 76 av 96 slike meldinger på 14 dager Googles kjennetegn (`wrsParams.` i stakken); 20 hadde en
annen stakk (`ServiceWorkerContainer.<anonymous>`), og dem fjerner rettingen ikke.
**Hypotese:** de 20 er også et innlagt skript eller en robot. Avventes til det finnes produksjonstall etter #877.

## PR #883: kilo i timen over fangstkortene (`883/`)

- `exp883.py <merkelapp> <bildemappe>` (`KYST_DIST`, `SIZES=480x320,…`, `LANGS=no,en`): 22 skjermstørrelser, tre tilstander (raten
  alene, ett kort, fire kort og en rekord), hva som ligger under lista, klipping. Skriver bare `FEIL`-linjer og målene.
- `exp883-for.log` (`81073ec`, før), `exp883-etter.log` (`d16e2b8`, etter), `exp883-ny.log` (arbeidsgrenen `6b49880` med #894,
  de liggende størrelsene på nytt 21.12: uendret).
- `shot883.py <mappe>` og `bilder/`: skjermbilder med en fryst kopi av lista (kortene er ellers borte før bildet er tatt).

**Bekreftet rettet:** stående, 320×480 til 800×1280, norsk og engelsk: kilo i timen vises alltid, ingenting klippes, ingenting
trykkbart ligger under lista. Ingen andre elementer er flyttet.
**Bekreftede feil som står igjen i liggende** (fantes før #883; `tests/fangstrate_plass.py` sjekker raten bare i stående):

| Liggende | Kilo i timen | Overlapp |
|---|---|---|
| 480×320, 568×320 | vises aldri, heller ikke alene | kortet dekker `#kbBtn`, med rekord også `#kinoBtn` |
| 640×360, 740×360 | borte når et kort vises | kortet går 7 px (22 px med rekord) inn over `#kbBtn` |
| 844×390 | borte når rekordkortet vises | ingen |
| 854×384 | borte når et kort vises | ingen |
| 915×412 og større | vises | ingen |

Årsak: i liggende er det rundt 58 px mellom knappene øverst til høyre (bunn 160 px + 8) og listas bunn (158 px opp når
`#vhfDock` står der). Ikke prøvd på iPhone.

## Sak #589: sportest og krasjmeldingen fra forrige økt (`589/`)

- `github-logg/`: utskriftene fra porten 19.12.2026 (kjøring 50474844763): `pr-sportest.txt` (PR-ens bygg),
  `arbeidsgren-sportest.txt` (arbeidsgrenen alene, `4e0acad`), `pr-errtest.txt` (errtest i samme jobb).
- `spor589.py`, `spor589b.py`, `spor589c.py <merkelapp> [ventetid]`: samme døde notat og stedfortredere som `tests/sportest.py`,
  men skriver når ting skjedde: hver runde i krasjvakten (`aliveCheck`) med gapet siden forrige, om ventetiden startet på nytt,
  hovedtrådens lange oppgaver og alle `tm_error`. `c` kan bremse tegneprosessen (`GPUCORE=0 NLOAD=2`).
- `sportest_stall.py` (`STALL=13000 FREE=13000`): `tests/sportest.py` uendret, pluss et eget oppstartsskript som lar sida stå
  stille `STALL` ms og gå `FREE` ms, om og om igjen de første 150 s.
- `spor589*.log`, `sportest-*.log`, `stall-*.log`: utskriftene.

**Bekreftet:**
1. Det som er rødt i porten, er krasjsjekken (sjekk 5), med tom liste: ingen melding med `src: crash` kom innen testens 30 s
   etter `ERR.ready`. Rødt både med PR-en og på arbeidsgrenen alene. #757 rettet hengsjekken, en annen sjekk.
2. I samme jobb på GitHub var errtest grønn, med samme døde notat og samme 30 s, men uten 3D-tegning (`KYST_LITE`).
3. I kjøringen på arbeidsgrenen sto sida stille: 294 s gammel ved neste sjekk, `catchup` med 12 spillminutter i sporet, og et
   trykk som gikk ut på tid etter 120 s.
4. Spillet: `aliveCheck` går hvert 5. sekund og melder når notatet har stått urørt i 15 s (`ALIVE_WAIT`), men tømmer det den
   har sett når det har gått mer enn 12 s siden dens egen forrige runde (`ALIVE.seen = {}`). Målt: ett stopp på 18–25 s ga
   «RESET» og flyttet meldingen fra ca. 16 s til 46 s ut i sida (`spor589c-*.log`).
5. Testen: `sportest_stall.py` med stopp på 13 s er rød med nøyaktig samme utskrift som på GitHub (`[]`, `stall-13000.log`);
   med stopp på 5 s er den grønn (`stall-5000.log`).

**Ikke målt (hypotese):** at stoppene på GitHubs maskin i PR-kjøringen faktisk var over 12 s. Uten kunstige stopp ble testen aldri
rød lokalt (rundt tolv kjøringer: 4, 2 og 1 kjerne, med last, med bremset tegneprosess, Senja og hele kysten). Loggene fra fem av
seks røde kjøringer er ikke lest.
**Ikke sett:** at meldingen går som «Ukjent slutt» (`found_s` var 61–65 i alle målinger), eller at taket på 25 feil i økta
(`ERR_MAX`) stopper den (2–8 feil lokalt). `aliveCheck` sletter notatet før `cloudErr`, så en krasj funnet etter at taket er nådd,
ville gått tapt; det er lest i koden, ikke utløst.

**Forslag, ikke bygd:** la krasjsjekken vente til meldingen kommer, med en øvre grense som følger `KYST_TIDSFAKTOR`, og skrive ut
rundene i krasjvakten og alle sendte feil når den er rød. Påstandene (økta, sporet, versjonen, én melding) er de samme. Det endrer
en eksisterende test og krever Jonas. Regelen i spillet ligger i `src/js/ui/10f-cloud.js`.

**Slippet:** nattens slipp kjører ikke sportest (`tools/release/slipp.py`); saken stopper bare automatiske rettinger som rører
filene sportest dekker.
