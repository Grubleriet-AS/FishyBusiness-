# Mindre last på databasen

Jonas 06.12.2026, etter at databasen gikk tom for minne og ble oppgradert til Medium: «Har oppgradert til medium. Men vi må se om vi kan gjøre noe for å redusere mengde compute som trengs.» Magnus samme dag: «trur vi ska justere inn litt korr ofte og ka som trigge en save. Hvert 30 sek e veldig hissig syns æi, og så må vi ta vare på saves lengere.»

Bakgrunnen (hva som skjedde 05.–06.12) står i «Databasen gikk tom for minne» i `docs/planer/drift-billig-og-stabil.md`. Denne planen gjelder det som gjør at databasen arbeider mer enn den må. Målet er at Medium holder med god margin når spillertallet dobles, og at vi kan vurdere Small igjen.

## Hva som finnes i dag

Målt i produksjon 06.12.2026, de første 8 minuttene etter omstarten på Medium, 145 spillere som lagret (tallene er høye av at alle koblet til på nytt; se «Usikkert»). Databasen brukte 56 % av én kjerne på spørringene, og hver spiller ga rundt 19 kall i minuttet.

| Kall | Andel av tida | Kall/min | ms per kall | Blokker lest per kall | Fra |
|---|---|---|---|---|---|
| `save_put4` | 26 % | 293 | 29 | 505 | `ui/10f-cloud.js` `cloudSaveSoon`, `setInterval(…, 30000)` |
| `top_list` | 19 % | 41 | 155 | 64 935 | `ui/10h-world.js` `WTOP`, når en liste vises, høyst én gang i minuttet per liste |
| `world_get` | 9 % | 23 | 135 | 4 488 | `ui/10h-world.js` `worldShare`, hvert 10. min |
| `news_get` | 7 % | 60 | 39 | 3 628 | `ui/05g-press.js` `pressFetch`, hvert 3. min |
| `pos_world` + `pos_put` | 10 % | 334 hver | 6 og 4 | 464 og 38 | `ui/10h-world.js` `worldTick`, 15 s, eller 60 s med reléet oppe |
| `save_beat` | 4 % | 467 | 3 | 18 | `ui/10f-cloud.js` `BEAT_MS` 15 s |
| `hails_get` | 3 % | 445 | 2 | 14 | `ui/10n-hail.js`, 15 s |
| `bygde_top`, `marks_get`, `friends_get`, `shop_state`, `audit_next`, `gear_near2`, `tow_open`, `rt_ticket` | 11 % til sammen | 600 til sammen | 2–48 | | 15–20 s hver |

Tre ting peker seg ut:

- **Lagringen.** Spillet lagrer på enheten hvert 5. sekund (`ui/08-actions.js` `lastSave`). Hver slik lagring setter `S.lastReal`, så `cloudSaveSoon` ser alltid noe nytt og sender hele lagringen (67 KB i snitt, opptil 347 KB) til skyen hvert 30. sekund, uansett om noe viktig har skjedd. Det ga 514 MB WAL på 8 minutter, nesten all skrivingen i databasen. Det er dette som bruker opp «Disk IO Budget» i Supabase-dashbordet.
- **Topplista.** `top_list` (nyeste kropp i `supabase/migrations/20261130120000_cheat_shared.sql`) regner hele lista hver gang noen ser på den: 65 000 blokkoppslag per kall (i minnet, ikke fra disken: `landings` er bare 19 MB, men alle spillerne, merkene og landingene slås opp rad for rad). Spillet henter den selv ved hvert salg (`ui/08-actions.js`), i ukekortet (`ui/05i-ukas.js`) og på puben, så noen få nøkler står for nesten alle kallene.
- **Antallet kall.** Rundt 19 kall i minuttet per spiller. Hvert kall koster også utenfor spørringen (PostgREST, token, tilkobling), som ikke står i tabellen.

Lagringshistorikken (`save_hist`: de ti nyeste per konto, rundt hvert 30. min) er 1 076 MB av databasens 2 107 MB.

**Målt på nytt i ro** (06.12.2026, 23 minutter fra 8 til 31 minutter etter omstarten, 155 spillere): databasen brukte 18 % av én kjerne på spørringene (Medium har to). Av det: `save_put4` 30 % (1,2 lagringer per spiller i minuttet, 17 ms per kall, 39 MB WAL i minuttet), `top_list` 22 % (28 kall i minuttet, 88 ms), `pos_world` 11 %, `news_get` 8 %, `save_beat` 5 %, `world_get` 4 %, `bygde_top` 3 %, `hails_get` 3 %. Det som veltet Micro var altså ikke prosessoren, men minnet (2,1 GB database på 1 GB) og skrivingen. Det er lagringene (K1) og størrelsen på historikken (K5) som avgjør om en mindre maskin holder.

## Fasene (én økt hver)

**K1. Lagringen til skyen går når noe har skjedd, ikke hvert 30. sekund.** `ui/10f-cloud.js` (`hoy`: PR til Jonas).
- Med en gang, som i dag: siden skjules eller lukkes, kjøp, megler, kvotemarked, poker, «Lagre nå», bytte av enhet. Kort etter, som i dag: salg (8 s), avgang (20 s), veiledningen ferdig.
- Nytt: taktlagringen sender bare når et fingeravtrykk av det viktige har endret seg (penger, landinger, flåten, utstyret, redskap satt eller trukket; ikke fangsten i rommet, som endres hele tida), og ellers når det er gått N minutter siden forrige (valg V1).
- Lagringen på enheten hvert 5. s røres ikke. På samme enhet tapes ingenting.
- Hva som kan tapes: bytter spilleren enhet etter at nettleseren ble drept uten å rekke å si fra, mangler opptil N minutter seiling på den nye enheten. Aldri et salg eller et kjøp.
- Må sjekkes i fasen: at ingenting på serveren regner med en lagring hvert 30. s (`saves_cheat_check`, regnskapet fra steg 176, `save_hist`).
- Ventet virkning: fra 2,0 til 0,3–0,5 lagringer per spiller i minuttet. Rundt 20 % av databasens tid og 75–85 % av skrivingen.
- Tester: en ny som teller `save_put4` over ti spilte minutter (sett rød mot dagens kode: 20 kall), og testen for to enheter som tar spillet fra hverandre.

**K2. Topplista regnes én gang i minuttet, ikke per kall.** `supabase/migrations/` (`hoy`: PR til Jonas).
- En ny tabell (`top_cache`, nøklene i `top_keys`) holder den ferdige lista per nøkkel (type, uke eller måned, gruppe). `top_list` leser den, og regner den på nytt bare når den er over 60 s gammel. Spillerens egen rad regnes alltid fersk, så et salg synes i egen plass med en gang; de andres rader er opptil 60 s gamle. Signaturen og svaret er som før, og reglene mot juks (steg 158 og 159) flyttes uendret.
- **Ferdig når:** (1) `sqltest` har samme svar som før for kg, kr, totalt og fartstid, også for en gjest og en merket konto; (2) en annen spillers nye landing synes ikke før lista er 60 s gammel, og egen landing synes straks (sett rød mot dagens kropp); (3) `migsjekk` sier «ok»; (4) alle topplistesjekkene som fantes fra før, er grønne.
- Ventet virkning: 19 % av tida og over halvparten av all lesing borte. Kostnaden slutter å vokse med antall landinger.
- Tester: `sqltest` for topplista (samme svar før og etter, også for en merket konto), og en som viser at to kall innen 60 s ikke regner to ganger.

**K3. `world_get`, `news_get` og `bygde_top` på serveren.** `supabase/migrations/`.
- `EXPLAIN` på hver i produksjon, så en indeks eller en omskriving. 135, 39 og 48 ms per kall og tusenvis av blokker tyder på at de leser hele tabeller. Til sammen 18 % av tida.
- Bare tillegg (indekser, kropper), ingen signatur endres.
- **Målt 06.12.2026, ingenting bygd:** planene er lest i produksjon (`EXPLAIN ANALYZE` på spørringene inni funksjonene). Ingen av dem mangler en indeks. Tabellene er små (`landings` 19 MB, `catches` 19 MB, `news` 2 MB), og tida går til selve arbeidet: `world_get` summerer tre døgn med fangster (73 000 rader, 104 ms) når et spill spør første gang, og `news_get` og `bygde_top` sorterer og summerer et døgns landinger (12 og 40 ms). Til sammen er de 15 % av 18 % av én kjerne. Å gjøre dem billigere krever at de holdes ferdige slik topplista nå gjør, og det rører fiskens fordeling og prisene i mottakene. Det lønner seg ikke nå. Det tas opp igjen hvis de tre til sammen går over en fjerdedel av databasens tid i målingen. Alle tre leser hele `players` for å finne gjestene (det var de 45 000 lesingene); det koster 1,5 ms per kall og er ikke verdt en endring alene.

**K4. Færre faste kall.** `ui/10n-hail.js`, `ui/10l-share.js`, `ui/10k-friends.js`, `ui/10o-ptow.js`, `ui/10h-world.js`, og et nytt kall ved siden av `save_beat`.
- `hails_get` følger med i svaret fra hjerteslaget (en ny `save_beat2`, den gamle står), eller går hvert 60. s.
- `marks_get`, `friends_get` og `tow_open` hvert 60. s, og med en gang når panelet åpnes.
- Finn ut hvorfor `pos_put` går 2,3 ganger i minuttet per spiller når den skal gå én gang med reléet oppe.
- Ventet virkning: fra rundt 19 til rundt 9 kall per spiller i minuttet.

**K5. Historikken tynnes i stedet for å kuttes.** Magnus' oppfølger etter PR #385.
- Tall til ham: 300–420 spillere om dagen første uka i desember, 67 KB per lagring i snitt. Én bevart lagring per spiller per dag i 14 dager er rundt 25 MB om dagen, altså rundt 350 MB i tillegg til dagens 1 076 MB.
- K1 endrer ikke hvor ofte historikken får en ny rad.

## Måling

Samme lette spørring mot `pg_stat_statements` før og etter hver fase (andel av tida, kall per spiller i minuttet, WAL), tatt to ganger med ti minutter mellom i en vanlig time. Spørringen legges i `tools/server/dblast.sql` i K1. Den leser aldri lagringene.

## Valgene

- **V1, lengste tid mellom to lagringer til skyen når ingenting viktig har skjedd:** A) 5 minutter (anbefalt: det meste av gevinsten, og det som kan tapes ved et enhetsbytte etter en krasj er fem minutter seiling); B) 2 minutter (tryggere, rundt halve gevinsten av A på de rolige strekkene); C) 10 minutter.
- **V2, hvem bygger K1:** A) Magnus, i samme løp som PR #385, siden han eier `ui/10f-cloud.js` nå og foreslo det (anbefalt: ingen kollisjon); B) en egen økt etter at #385 er flettet; C) denne økta nå, oppå #385-grenen.
- **V3, hvor fersk topplista er:** A) opptil ett minutt gammel (anbefalt: spillet henter den høyst én gang i minuttet fra før, så ingen merker forskjell); B) regnes når en landing kommer inn (alltid fersk, men rører landingsveien og jukssjekken).

## Usikkert

- Målingen er fra de første 8 minuttene etter omstarten, da alle koblet til på nytt. Andelene mellom kallene er til å stole på, nivået ikke. K1 starter med en måling i en vanlig time.
- Andelene gjelder tida i spørringene. Dashbordet viste 69 % CPU rett etter oppgraderingen; resten er PostgREST, WAL og autovacuum, som ikke er målt per kall.
- Om Small (2 GB) holder etter K1–K4, vet vi først når databasens størrelse og minnebruken er målt etterpå. Databasen er 2,1 GB og må få plass til det som leses ofte.
- Hvor ofte iOS dreper en fane uten at `pagehide` eller `visibilitychange` rekker å sende, er ikke målt. Det avgjør hvor ofte V1 faktisk koster noe.

## Hva planen ikke gjør

- Krymper ikke selve lagringen (formatet, `kystfiske_v2`).
- Flytter ikke økonomien til serveren.
- Endrer ikke `save_put4` eller andre kall en sluppet versjon bruker; nytt får nytt navn ved siden av.
- Rører ikke `ui/10f-cloud.js` før PR #385 er avklart (V2).

## Status

- 06.12.2026: planen skrevet. Jonas valgte V1 A (5 minutter), V2 A (Magnus bygger K1) og V3 A, og sa «kjør på» for K2 og K3.
- 06.12.2026: **K2 bygd** (`supabase/migrations/20261206150000_top_cache.sql`, sjekkene «the kept leaderboard» i `tests/sqltest.py`), i PR #386 som venter på Jonas (`hoy`). Virkningen kan først måles når den er sluppet: `top_list` skal falle fra 22 % til under 2 % av tida i målingen.
- 06.12.2026: **K3 målt og lukket uten endring** (se fasen).
- 25.12.2026: **K1 bygd og flettet** (#1045 etter Jonas' ja 25.12.2026; på testadressen, hos spillerne med neste slipp). Jonas ba denne økta om den («Ja gjør ferdig 1032 og 1033 og deretter punkt 2 og 3»), så V2 A gjelder ikke lenger for K1. `cloudTick` og `cloudMark` i `ui/10f-cloud.js`; testen er `tests/skytakt.py` (ti minutter uten hendelser: 20 lagringer før, 2 nå).
  - **Tallene på serveren** er sjekket i funksjonene: ingen regner med en lagring hvert halve minutt. `pk_sit` og `pk_rebuy` leser kronene fra siste lagring, så kronene står i merket. Regnskapet og juksesjekken regner fra forrige lagrings tid, og historikken får høyst én rad per halvtime som før.
  - **Målt før** (`tools/server/dblast.sql`, 06.12–25.12.2026): `save_put4` 191 kall i minuttet, 25 ms per kall, 29 % av databasens tid, 98 % av det databasen skriver (323 KB per lagring). `top_list` er 4,6 % etter K2 (22 % før).
  - **Måles etter slippet:** samme spørring, to ganger med ti minutter mellom. Ventet: under 50 kall i minuttet med like mange spillere.
- 26.12.2026: **K3 sett på igjen, uten ny måling i produksjon** (issue #1086, PR for Jonas): `world_get` fikk ingen mellomlagring, etter vedtaket over; terskelen står. To oppslag for fiskarlagene (laget etter målingen 06.12.2026) ble lettere uten at svaret endres: en indeks for `lag2_of` og én oppslag per medlem i `lag2_find` (`20261226120000_lag2_hid.sql`).
- K5: Magnus (V2 A). K4: ikke startet, venter på måling etter K1 og K2.
