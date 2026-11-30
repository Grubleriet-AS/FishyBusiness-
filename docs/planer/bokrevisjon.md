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
- **Tilbakestillingen** (`bok_restore`): den nyeste bevarte lagringen (`save_hist`) fra før en hel lagring sist ble lest, legges på kontoens plass i `saves` (én revisjon senere), tas vare på i `save_clean`, og spillet får en rad i `fixes` av typen `tilbake`. `ui/10w-fix.js` sier fra til serveren, legger en melding til oppstarten («Lagringen på kontoen var endret utenfor spillet. Spillet er satt tilbake til den siste lagringen der regnskapet stemte.») og laster kontoens lagring. Merket går bort når en hel lagring er lest etterpå.
- **Bryteren** (`bok_cfg`, av fra start): av, et brudd merkes bare, og «Sett tilbake» på merket i fanen Juks setter den ene kontoen tilbake. På: det skjer av seg selv.
- **Ingenting sperres.** Et spill som skriver den gamle tilstanden tilbake (en eldre versjon som velger «denne enheten» i valget mellom lagringene, eller en som hindrer meldingen), leses igjen innen fem minutter og settes tilbake igjen, og kontoen er ute av listene så lenge merket står.
- **«Fjern merket»** på et slikt merke tar lagringens drift som den er (triggeren `cheat_flags_bok_cleared`), så den samme driften ikke merkes på nytt.

## Belastningen

- En lagring er 100–250 kB slik den ligger lagret, og rundt 1 MB utpakket. Jobben leser hver konto som har lagret siden sist, høyst én gang per fem minutter: med 31 spillere inne er det høyst 31 lagringer per runde, rundt 7 MB lest fra databasen og under ett sekund regnetid. Til sammenligning laster hver spiller selv opp lagringen sin rundt en gang i minuttet.
- Første gang jobben kjører, leser den alle lagringene (rundt 880, 200 MB): seks om gangen i 40 sekunder per runde, så det tar noen runder.
- Ingen ny skriving per lagring: `save_audit` har én liten rad per konto, og `save_clean` får bare en rad for en konto som er satt tilbake.
- 288 kall til Edge Function i døgnet.

## Antatt eller svakt

- **Ikke målt mot alle lagringene.** Revisjonen er prøvd på tretten ekte lagringer (tolv hele, én skrevet i). Derfor er bryteren av fra start: jobben merker bare, og Jonas ser merkene før noe settes tilbake av seg selv. Et feil merke med bryteren på koster spilleren opptil 35 minutter (bevarte lagringer tas hvert 30. minutt, jobben går hvert femte).
- **En konto som alt er skrevet i når jobben leser den første gang, uten brudd igjen i de siste 250 posteringene,** får den høye driften som utgangspunkt og merkes ikke.
- **«kvotebaronen» kan ikke settes tilbake av denne mekanismen:** de ti bevarte lagringene hans er alle tatt etter juksen. Merket vil stå med «ingen bevart lagring fra før bruddet».
- **Det som ikke er penger** (fangst i rommet, redskap, kvote brukt, haill), sees ikke av regnskapet.
- **Adressen til Edge Function i cron-jobben er produksjonens** (som for push). På testprosjektet starter jobben derfor en runde i produksjon, ikke i test.
- **En eldre migrering som kjøres på nytt** (`20261113200000_kapplop.sql`, `20261130120000_cheat_shared.sql`), setter tilbake lista over merketyper uten `bok`, og feiler om det finnes slike merker. Migreringer kjøres ikke på nytt i drift; `tests/sqltest.py` rydder merkene sine før den gjør det.
