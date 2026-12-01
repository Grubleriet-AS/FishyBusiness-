# Serveren leser regnskapet i lagringene, og setter tilbake den som er skrevet i (plan og status 30.11.2026)

## Hva Jonas ba om

30.11.2026, etter at kontoen «kvotebaronen» hadde skrevet 777 777 777 kr inn i lagringen sin (merket av sjekken fra steg 154):

- «Men kan vi resette juksingen hans også slik at han ikke har 777777777 krone?»
- «A - spillet skal automatisk gå tilbake til før juksingen ble fanget opp av systemet. Det skal ikke være mulig å drive med endring av lagringen i konsollen.»
- «Men det er jævlig viktig at vi fanger opp folk som prøver å endre spillet i konsollen, selv med små beløp, fordi det ødelegger hele spillet for alle om de ikke tas.»
- «Kjør på.»

## Det som ikke går

Å gjøre det umulig å endre lagringen i konsollen går ikke i et nettleserspill: lagringen og koden ligger på spillerens enhet. Det som kan gjøres, er at endringen ikke overlever: serveren ser den og setter spillet tilbake. Den som spiller uten sky, kan gjøre hva han vil med sin egen lagring, og er da ikke med på noen liste eller noe marked.

## Tre lag

| Lag | Hva | Status |
|---|---|---|
| **1** Regnskapet leses på serveren, og lagringen settes tilbake | Steg 176, under | bygd 30.11.2026, venter på Jonas (PR, Edge Function, bryteren) |
| **2** Bokført inntekt holdes mot serverens egne tall | En falsk postering med årssummen rettet («fisk levert 1 mill.») gir verken brudd eller drift. Landingsinntekten i regnskapet holdes mot `landings`, oppdragene mot hendelsene | ikke bygd |
| **3** Konsollen stenges så langt det går | Produksjonsbygget pakkes inn så spilltilstanden og funksjonene ikke nås fra konsollen. Alle testene styrer spillet gjennom nettopp dem, så testbygget må ha en egen inngang | ikke bygd |

## Lag 1 (steg 176): slik virker det

- **Regnskapet.** Hver krone går gjennom `bookAll` (`core/03-simulation.js`): kassa, en postering i `S.ledger` med saldoen etter (de siste 250), og årssummen per post i `S.stats.y`. I en lagring ingen har skrevet i, henger saldorekka sammen, og kassa minus alt som er bokført («driften»), er startkapitalen og endrer seg aldri. Målt 27.11.2026: tolv kontoer uten brudd, elleve med drift nøyaktig 2 000 kr (den tolvte er fra før regnskapet). «kvotebaronen» 30.11.2026: tre brudd (3 722, 5 881 800 og 771 772 894 kr) og 777 658 416 kr høyere drift.
- **Revisjonen** (`supabase/functions/save-audit/audit.mjs`, den samme fila i Edge Function og i enhetstesten): bruddene i rekka (over 2 kr), bruddet etter siste postering, og driften. Ren lesing.
- **Jobben** (`supabase/functions/save-audit/index.ts`, hvert femte minutt fra `pg_cron`): henter lagringene som ikke er lest (`audit_next`, en konto med åpent merke først), leser dem og gir svaret til databasen (`audit_done`).
- **Databasen avgjør** (`20261130150000_bokrevisjon.sql`): en hel lagring noteres med driften og tidspunktet (`save_audit`). Et brudd i rekka, eller en drift som har steget mer enn 2 kr, gir et merke av typen `bok` i `cheat_flags` (ute av listene med `cheat_on`, som de andre typene), én gang per brudd. En lavere drift (nytt spill) er ikke et brudd.
- **Tilbakestillingen** (`bok_restore`): den nyeste bevarte lagringen (`save_hist`) fra før en hel lagring sist ble lest, legges på kontoens plass i `saves` (én revisjon senere). De bevarte lagringene fra etter det tidspunktet tas bort, så verken serveren eller «Tidligere lagringer» i spillet kan legge en av dem tilbake. Lagringen som byttes ut, tas vare på i `save_clean` (`prev_data`), så et feil merke ikke koster spilleren spillet. Spillet får en rad i `fixes` av typen `tilbake`.
- **I spillet** (`fixBack` og `fixBackNow` i `ui/10w-fix.js`): spillet legger en melding til oppstarten («Lagringen på kontoen var endret utenfor spillet. Spillet er satt tilbake til den siste lagringen der regnskapet stemte.») og laster kontoens lagring. Det skjer også når en lagring møter den endrede kontoen (`cloudConflict` i `ui/10f-cloud.js` spør først), så spilleren ikke får valget mellom to spill.
- **Merket går bort** når spillet selv har lagret en hel lagring etter tilbakestillingen (en revisjon høyere enn den serveren la inn). Lagringen serveren selv la inn, teller ikke. Raden i `fixes` lukkes da også.
- **Bryteren** (`bok_cfg`, av fra start): av, et brudd merkes bare, og «Sett tilbake» på merket i fanen Juks setter den ene kontoen tilbake. På: det skjer av seg selv.
- **Ingenting sperres.** Et spill som skriver den gamle tilstanden tilbake (en eldre versjon som velger «denne enheten», eller en som hindrer meldingen), leses igjen innen fem minutter og settes tilbake til den samme hele lagringen, og merket står imens.
- **Det som ikke er et brudd:** en lavere drift, en drift lik et nytt spills (2 000 kr, `bok_start`), og en lagring fra før regnskapet som får det (`bookMigrate` flytter driften; driften holdes bare mellom to lagringer som begge har regnskapet). De to kronene i slakk gis én gang, ikke per lagring.
- **«Fjern merket»** på et slikt merke tar lagringen som den er (triggeren `cheat_flags_bok_cleared`): bruddene som ble lest sist, leses ikke igjen (kjent på størrelsen, siden plassen i rekka flytter seg), og driften som leses neste gang, er utgangspunktet.
- **En lagring som ikke kan leses** (feil format, over 12 MB utpakket, et tall ingen konto kan ha) noteres og merkes ikke; kortet i admin viser hvor mange.
- **Kontoen uten bevart lagring fra før** («kvotebaronen»): korrigeringen `nullstill` i fanen Korrigering (`resetApply` i `core/03-simulation.js`, Jonas 30.11.2026: «A»). Alle båtene går ut av rederiet (hjemlene tilbake til registeret), én båt av typen admin oppgir, ligger som levert i hjemhavna, kontiene tømmes, og lånet og kassa settes til det regnskapet viste før første brudd. Kassa flyttes med én postering, så rekka er hel; merkene fjernes av Jonas etterpå.

## Korrigeringen gjør kontoen ren fra da av (01.12.2026, `20261201150000_nullstill_ren.sql`)

«kvotebaronen» ble satt tilbake med `nullstill` 01.12.2026 kl. 10:26 UTC og skrev 999 999 999 kr inn i lagringen 17 minutter senere. Revisjonen merket det, men kunne ikke sette ham tilbake: bruddene fra før korrigeringen lå fortsatt i de siste 250 posteringene, så ingen lagring etter den var hel, og `clean_at` ble aldri satt. Jonas: «Ja, kjør på. Denne juksingen må stoppes». Nå tar `audit_done` bruddene fra før en `nullstill` (spillets klokke da, `fixes.result.t`) som sett, starter driften på nytt, holder på den første hele lagringen etter korrigeringen (`save_keep` med `keep`) og fjerner merkene «Regnskapet» og «Kronene». Et nytt brudd etter det settes tilbake til den lagringen, når bryteren er på (den ble slått på 01.12.2026 kl. 14:00 UTC på Jonas' ord).

## Den uavhengige kontrollen (30.11.2026)

Kontrollen sjekket de fem punktene og fant feil som er rettet og står i `tests/sqltest.py`, `tests/unit/bokrevisjon.test.mjs` og `tests/korrtest.py`:
- En lagring fra før regnskapet fikk merke ved første postering (kasse 50 000, årets inntekt 10 000 og kostnader 40 000 ga 30 000 kr «stigning»), og med bryteren på en evig runde. Det samme for «Start på nytt» fra en konto med lav drift.
- Andre tilbakestilling kunne legge den bevarte jukselagringen på plass, fordi tidspunktet for «sist hel» flyttet seg til tilbakestillingen.
- Merket gikk bort i neste runde uten at spillet hadde gjort noe.
- Et tall databasen ikke tar (kasse fra 1e19), eller en pakket bombe (408 kB til 300 MB), stoppet hele køen.
- «Fjern merket» på et merke med brudd i rekka ga nytt merke innen fem minutter.
- Et åpent spill fikk valget «Hvilket spill vil du fortsette med?» før meldingen, med en knapp som skrev juksen tilbake.
- Lagringen som ble byttet ut, ble ikke tatt vare på.

Ikke kontrollert av en uavhengig agent: korrigeringen `nullstill` (bygd etter at kontrollen startet). Den har enhetstest og nettlesertest.

## Belastningen

- En lagring er 100–250 kB slik den ligger lagret, og rundt 1 MB utpakket. Jobben leser hver konto som har lagret siden sist, høyst én gang per fem minutter: med 31 spillere inne er det høyst 31 lagringer per runde, rundt 7 MB lest fra databasen og under ett sekund regnetid. Til sammenligning laster hver spiller selv opp lagringen sin rundt en gang i minuttet.
- Første gang jobben kjører, leser den alle lagringene (rundt 880, 200 MB): seks om gangen i 40 sekunder per runde, så det tar noen runder.
- Ingen ny skriving per lagring: `save_audit` har én liten rad per konto, og `save_clean` får bare en rad for en konto som er satt tilbake.
- 288 kall til Edge Function i døgnet.

## Antatt eller svakt

- **Ikke målt mot alle lagringene.** Revisjonen er prøvd på tretten ekte lagringer (tolv hele, én skrevet i). Derfor er bryteren av fra start: jobben merker bare, og Jonas ser merkene før noe settes tilbake av seg selv. Et feil merke med bryteren på koster spilleren opptil 35 minutter (bevarte lagringer tas hvert 30. minutt, jobben går hvert femte).
- **En konto som alt er skrevet i når jobben leser den første gang, uten brudd igjen i de siste 250 posteringene,** får den høye driften som utgangspunkt og merkes ikke.
- **«kvotebaronen» kan ikke settes tilbake av automatikken:** de ti bevarte lagringene hans er alle tatt etter juksen. Han settes tilbake med korrigeringen `nullstill` (sjark, 118 200 kr, lån 912 889 kr, lest av regnskapet hans rett før første brudd 30.11.2026 kl. 07:30 UTC).
- **Et åpent `tilbake` i `fixes` slår av sjekken av kronene for kontoen** (`saves_cheat_check` går ut for enhver åpen korrigering). Regnskapsrevisjonen leser kontoen likevel, og raden lukkes når spillet har lagret en hel lagring.
- **Fanen Juks har ingen rad av typen «Regnskapet» i demodataene,** så merket og knappen «Sett tilbake» er ikke sett i et skjermbilde, bare teksten (`jkWhy`).
- **Den som har skrevet i lagringen, ser ikke lenger svaret fra jobben** (den svarer bare `ok`), men kan starte en runde selv; det gir ham ingenting.
- **Det som ikke er penger** (fangst i rommet, redskap, kvote brukt, haill), sees ikke av regnskapet.
- **Adressen til Edge Function i cron-jobben er produksjonens** (som for push). På testprosjektet starter jobben derfor en runde i produksjon, ikke i test.
- **En eldre migrering som kjøres på nytt** (`20261113200000_kapplop.sql`, `20261130120000_cheat_shared.sql`), setter tilbake lista over merketyper uten `bok`, og feiler om det finnes slike merker. Migreringer kjøres ikke på nytt i drift; `tests/sqltest.py` rydder merkene sine før den gjør det.
