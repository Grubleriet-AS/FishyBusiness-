# Driften billig og stabil (plan, 17.11.2026)

**Status:** D1–D4 er bygd og i drift (steg 137 og 138, 17.11.2026).

## Hva Jonas ba om

Jonas 17.11.2026: «Jeg vil at driften og kostnadene av spillet skal være så billige men stabile som mulig, uten at det går på bekostning av brukerne.» Han trodde feilene den dagen kom av «tekniske problemer» hos Supabase.

## Hva som skjedde 17.11.2026 (målt i økta, bare lest)

- **Databasen hang fra 11:45 til 12:15 UTC.** Svartida ved Supabase-inngangen gikk fra 55–70 ms til 50–130 s i snitt. Det kom rundt 1 000 svar med 5xx (504, så 520–525), pg_cron rakk ikke å starte jobbene sine, og Postgres startet på nytt kl. 12:14:45. Etter det var alt normalt (rundt 55 ms, ingen 5xx).
- Ingen spørring varte over 7,7 s (`pg_stat_statements`), så det var ikke en tung spørring fra oss. Forløpet passer med en feil hos Supabase, men statussiden deres (status.supabase.com) kan ikke leses fra en økt, så det er **ikke bekreftet**.
- **Trafikken har økt kraftig:** rundt 2 000 forespørsler i timen 16.11 kveld og 45 000 kl. 11 17.11, med 84 spillere den siste timen og 204 det siste døgnet. Databasen er 69 MB, har 21 av 60 tilkoblinger i bruk og 100 % treff i bufferet. Innstillingene (60 tilkoblinger, `shared_buffers` 320 MB) tyder på compute-størrelsen Micro. Det er ikke sett i dashbordet.
- **Kallene det siste døgnet:** `save_beat` 48 000, `pos_put` 37 000, `pos_world` 36 000, `hails_get` 16 000 og `save_put4` 16 000. De tre første er over halvparten av alt.
- **401:** rundt 1 400 svar siden 16.11 kl. 15, mest `pos_put` (922) og `save_put4` (139). Det ser ut som klienter som går videre med en innlogging som har gått ut. Hvem og hvorfor er ikke funnet.
- **Varslet om at noe er nede** (`uptime_tick`, `err_alert`) går som pg_cron inne i databasen. Når databasen står, varsler ingenting. 17.11 startet ikke jobbene i det hele tatt mellom 11:50 og omstarten.

## Hva som finnes i dag

- `ui/10f-cloud.js`: `cloudRpc` (fetch uten tidsavbrudd; en feil kastes som `fn status`), `cloudBeat` (`save_beat` hvert 5. s mens siden er synlig; holder rede på at én enhet styrer om gangen), `cloudSaveSoon` hvert 30. s, `cloudToken` og `guestToken`.
- `ui/10h-world.js`: `worldTick` (`pos_put` og `pos_world` hvert 15. s, også når reléet er oppe), `gearSync`, og reléet `RT` (`rtWant`, `rtOpen`, `rtRetry` med eksponentiell tilbaketrekking).
- `ui/10n-hail.js`: `hails_get` hvert 15. s.
- `tools/server/rt/server.mjs`: reléet på `ubuntu-8gb-hel1-1` sender posisjoner til båter i nærheten 1–5 ganger i sekundet. `pos_put` hvert 15. s er beholdt for AIS langt unna, topplistene og spill som ikke når reléet.
- `docs/systemer/tilbakemelding-og-admin.md`: `uptime_tick` og `err_alert`.

## Fasene (én økt hver)

**D1. Færre kall mot databasen.** `ui/10f-cloud.js` og `ui/10h-world.js`.
- `save_beat`: fra hvert 5. s til hvert 15. s (V1).
- `pos_put` og `pos_world` hvert 60. s mens reléet er åpent og hvert 15. s ellers (V2). Båtene i nærheten går live gjennom reléet uansett. En endring i `worldSig` (båten legger fra, stopper eller får ny rute) sender som i dag med en gang.
- Ventet virkning: rundt 45 % færre kall, regnet fra tallene over. Det måles i edge-loggen dagen etter utrullingen.
- Tester: `rttest.py` og `worldtest.py` (dekker `10h-world.js`), og testen for to enheter som tar spillet fra hverandre (finnes med `grep save_beat tests/`).

**D2. Spillet tåler at Supabase er nede.** `ui/10f-cloud.js` `cloudRpc`.
- Tidsavbrudd på 15 s (`AbortController`).
- Etter 5xx eller tidsavbrudd venter hver funksjon dobbelt så lenge før neste forsøk, opptil 2 minutter. Første svar som går gjennom, nullstiller ventetida. Lagringen ligger på enheten imens, som i dag.
- 401: ny token én gang og så ett nytt forsøk. Er svaret fortsatt 401, sendes ingenting før innloggingen er fornyet (ingen løkke). Årsaken til 401 finnes først i loggene (hvilken innlogging, gjest eller WorkOS, og etter hvor lang søvn).
- Tester: en test der skyen svarer 503 og 401 og henger (Playwright-ruting), og som teller kallene. Den skal ses rød mot dagens kode først.

**D3. Varsel når databasen selv er nede.**
- Et lite systemd-timerskript på spillets server spør Supabase hvert minutt, og varsler etter to bom på rad og når det går igjen (V3). Ingen spillerdata, bare ja/nei og svartid.
- I tillegg abonnerer Jonas på status.supabase.com (gratis, e-post).

**D4. Driftstall fra serveren.** Et skript, `tools/server/status.sh`, som bare leser: CPU, minne, disk, I/O-ventetid, reléets `/stats`, Caddy-feil og trafikken i timen. Jonas kjører det med SSH og limer inn svaret, eller timeren fra D3 skriver det til en fil reléet viser til admin. Det er dette som ville gitt en tabell som Laksebaronens.

## Valgene

- **V1, `save_beat`:** A) hvert 15. s (anbefalt: en tredjedel av kallene, og den andre enheten merker at spillet er flyttet innen 15 s i stedet for 5); B) beholde 5 s; C) la reléet si fra om bytte av enhet med en gang (mest arbeid, og reléet må vite om lagringene).
- **V2, `pos_put` og `pos_world` når reléet er oppe:** A) hvert 60. s (anbefalt: båtene langt unna på AIS oppdateres hvert minutt, de nære er live uansett); B) hvert 30. s; C) som i dag.
- **V3, hvordan varselet når Jonas:** A) push gjennom ntfy.sh, gratis app, uten konto og uten spillerdata (anbefalt: virker selv når Supabase er nede); B) e-post gjennom Hetzner-serveren (trenger en avsender som ikke blir spam); C) bare status.supabase.com.
- **Compute:** behold Micro nå (anbefalt). Gå opp til Small når p95-svartida ligger over 300 ms ved vanlig last, eller når dashbordet i Supabase viser CPU eller minne over 70 % over tid. Det koster ekte penger og er Jonas' valg.
  - **06.12.2026: Medium (4 GB), valgt av Jonas.** Micro holdt ikke lenger. Se «Databasen gikk tom for minne» under.

## Databasen gikk tom for minne (05.–06.12.2026)

Jonas 06.12.2026, med bilder fra Discord: «Spillere opplever mye trøbbel her nå». Spillerne så «Lagringen til kontoen feilet. Prøver igjen om litt.», enheter som ikke synket, og innlogginger som hang.

- **Det som skjedde:** fra 05.12 rundt 13:30 UTC svarte databasen tregt eller ikke. Feillista gikk fra 0–5 nettfeil i timen til 130–640 (tidsavbrudd og 50x; «tm_hello timeout» 3 302 hos 242 spillere og «tm_consent timeout» 1 589 hos 219 på to døgn). Postgres ble startet på nytt uten ren stopp tre ganger (rundt 18, 20 og 22:44 UTC), og alle `pg_cron`-jobbene sto i seks minutter 22:30. Korte forvarsler 02.12 kl. 18, 03.12 kl. 20 og 04.12 kl. 22 UTC.
- **Ikke en utgivelse og ikke flere spillere:** samme versjon siden 03.12 og 50–100 spillere i timen som dagene før.
- **Årsaken:** databasen vokste fra 69 MB (17.11) til 2 107 MB (06.12) på en instans med 1 GB minne og 256 MB `shared_buffers`. `save_hist` er 1 076 MB, `events` 400 MB og `saves` 356 MB. En spørring som leste `events` (189 MB) sto over 70 s i `DataFileRead`, altså under 3 MB/s fra disken. **Ikke sett:** dashbordets tall for minne, CPU og «Disk IO % consumed»; at det var diskbudsjettet som var brukt opp, er sluttet av ventetidene, ikke lest av.
- **Lasten, målt på tretten timer** (`pg_stat_statements` og `pg_statio_user_tables` etter omstarten 05.12 22:44 UTC):
  - `save_put4`: 55 000 kall (rundt 70 i minuttet), 10 GB WAL. Hver lagring er rundt 220 KB tekst, som skrives på nytt i TOAST. Autovacuum av TOAST-tabellen til `saves` leste rundt 10 GB fra disk.
  - `top_list`: 9 100 kall à 19 500 blokker (153 MB) i minnet, og 50 kall med `off` og `n` à 2 millioner blokker (3,7 s). `landings` (10 MB) ble lest 285 millioner blokker.
  - `tm_consent` leste hele `errors` for hvert nei (731 MB på 111 kall): indeksen `errors_player` (`20261206130000_errors_player_idx.sql`).
  - `players` ble lest fra ende til annen 45 000 ganger. Hvilket kall, er ikke funnet.
- **Følgen for lagringene:** når oppstartskallene feiler, spilles spillet på enheten innlogget og kan skrive over kontoen (hull 1 i steg 197, PR #385). Overbelastningen gjorde at det hullet ble truffet mye oftere enn ellers.
- **Etter oppgraderingen** (06.12 kl. 13:10 UTC): `shared_buffers` 1 GB, `effective_cache_size` 3 GB, 120 tilkoblinger. De to første minuttene: 93 lagringer, `save_put4` 41 ms i snitt (117 før).
- **Gå ned igjen** til Small først når databasen får plass i minnet der (2 GB) med god margin, etter at historikken er tynnet (utenfor PR #385, egen PR) og `top_list` leser mindre.
- **Varselet som manglet:** feilvarselet (`err_alert`) kjører i den samme databasen og hang sammen med den. Et varsel om at databasen er treg, må komme utenfra (V3).

## Antatt eller usikkert

- At 17.11 var Supabases feil, er ikke bekreftet (statussiden kan ikke leses fra økta).
- Compute-størrelsen er lest ut av innstillingene, ikke sett i dashbordet (06.12.2026: Medium, lest på samme måte).
- Årsaken til 401 er ikke funnet.
- Besparelsen i D1 er regnet, ikke målt.
- Prisene hos Supabase og Hetzner er ikke slått opp. Kostnaden i kroner før og etter står derfor ikke her.

## Hva planen ikke gjør

- Endrer ikke grafikken, spillet eller hva spillerne ser, bortsett fra at AIS-båtene langt unna oppdateres sjeldnere.
- Flytter ikke lagringsporten av den lille serveren (den står for seg av sikkerhetsgrunner, `docs/systemer/publisering.md`).
- Rører ikke ekte penger eller `src/legal/`.
- Legges ikke over lanseringslinja eller i porten (køen er frossen der). Stegene går under linja, med mindre Jonas sier noe annet.

## Status

- 17.11.2026: planen er skrevet. Jonas valgte V1 A, V2 A og V3 A, og «Kjør på D1 og D2 nå».
- 17.11.2026, steg 137 (D1–D2), rullet ut til testutgaven:
  - `save_beat` går hvert 15. s (`BEAT_MS`), og grensene i `cloudClaim` og `cloudPassed` er hevet like mye (35 s, 45 s og 35 s).
  - Mens reléet er åpent, sender 15-sekundersrunden i `worldTick` bare når det har gått et minutt (`WORLD_RT_MS`). En endring (`worldSig`) og en side som kommer tilbake, sender med en gang.
  - Båtene langt unna gjettes videre i 125 s før de bremser (`PT_MAX`, var 35), og serveren holder på en rapport i to minutter.
  - `cloudRpc` har et tidsavbrudd på 15 s (60 s for hele lagringer). Kallene i `RPC_BG` venter 5 s etter 5xx, 401, 408, 429, tidsavbrudd eller nettfeil, så dobbelt så lenge hver gang, opptil 2 minutter, og første svar som går gjennom, nullstiller ventetida. Det spilleren gjør, og den siste lagringen med `keep`, holdes aldri tilbake. Ved 401 tvinges ny token (høyst én gang i minuttet), og kallet prøves én gang til. En gjest får ikke lenger en ny gjestekonto når fornyingen svarer 429.
  - `tests/nedetest.py` (LITE, COVER for `10f-cloud.js` og `10h-world.js`): 12 sjekker. Den var rød mot koden før (503 og 401 sendt hver gang, ingen ventetid) og er grønn etter.
  - Den uavhengige kontrollen fant tre ting, og alle er rettet: overleveringen ventet bare 15 s (nå beatet + 15 s); ventetida holdt tilbake spillerens egen lagring, overleveringen og spørsmålet etter søvn (nå `opt.now`); og `PEERS` ble tømt etter 60 s, så båtene langt unna kunne blinke (nå 90 s, og runden sender etter 44 s). `nedetest` har fått sjekker for de to siste.
  - **Ikke målt ennå:** hvor mange kall det sparer. Det leses i edge-loggen dagen etter slippet, mot 48 000 `save_beat`, 37 000 `pos_put` og 36 000 `pos_world` i døgnet 16.–17.11.
- 17.11.2026, steg 138 (D3–D4): vakta med ntfy.sh, telleren i Caddy og `status.sh`. Se «Vakta på databasen og serverens tall» i `docs/systemer/publisering.md`. `tests/vakttest.py` har 16 OK. Jonas kjørte oppsettet på serveren samme dag, og vakta går.
