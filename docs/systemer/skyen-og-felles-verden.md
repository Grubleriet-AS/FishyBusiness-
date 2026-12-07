# Skyen, innloggingen og den felles verdenen

> Flyttet ordrett fra `docs/OVERLEVERING.md` 26.10.2026 (`docs/utviklingsplan.md`, fase A). Tallene i overskriftene er de gamle kapittelnumrene; `docs/systemer/gamle-numre.md` viser hvor hvert nummer havnet. Nytt skrives inn her, under det systemet det gjelder.

> **Sikkerhetsgjennomgangen 05.11.2026 (Ø6):** `docs/planer/sikkerhet-skyen.md` sier hva serveren stoler på fra klienten (landingene, fangsten, posisjonen, lagringen), hva gjester og kall uten innlogging kan gjøre, og 15 funn med rettinger. Les den før noe nytt skal deles mellom spillerne.

## 4.20 Skyen: innlogging, skylagring, måling og admin-dashbordet (04.10.2026)

Jonas' valg: gratis å spille med kjøp via Stripe, påkrevd innlogging med WorkOS, Supabase, samtykke til statistikk og bare han som admin. Hele lista står i `docs/lansering.md`.

- **Testutgaven (L1a, 10.11.2026):** `cloud.json` har en blokk `test` (testprosjektet i Supabase, WorkOS Staging, verten `test.detstorebla.no`), og `cloudCfg()` legger den over resten når siden er bygd med kanalen test eller ligger på testverten; `CLOUD_CFG` er resultatet. Se «Testutgave og produksjon» i `docs/systemer/publisering.md`.
- **Konfigurasjon:** `src/data/cloud.json` har bare offentlige verdier: vertene (`hosts`), Supabase-adressen og `anon`-nøkkelen, WorkOS-klient-ID-en, et eventuelt eget innloggingsdomene og den publiserbare Stripe-nøkkelen. Skyen er av når en verdi mangler eller siden ikke ligger på en av vertene. Derfor er den av i artifacten, i testene og lokalt. Hemmelige nøkler skal aldri inn her.
- **Databasen** (`supabase/migrations/20261004120000_cloud.sql`):
  - Tabellene er spillere, lagringer, økter, hendelser, feil, bildetakt, produkter, kjøp og rettigheter.
  - Alle tabellene har RLS, med lesetilgang bare for `is_admin()`. Det krever Supabase Auth-ID-en til Jonas i `admins` og totrinnsinnlogging (`aal2`).
  - Spillet skriver bare gjennom funksjonene `tm_hello`, `tm_consent`, `tm_batch`, `tm_error`, `tm_perf`, `save_get`, `save_put2` (før `save_put`), `save_hist_list`, `save_hist_get` og `delete_me` og `delete_me2` (security definer; den siste navngir kontoen for Edge Function `account-delete`, som også sletter brukeren hos WorkOS, se docs/lansering.md). Funksjonene sjekker WorkOS-ID-en (`pid()`, tokenets `sub`) og samtykket.
  - Under 13 år teller ikke et ja som samtykke.
  - **Admin-appen i spillet** (05.10.2026, Jonas: «admin-appen på telefonen skal kun være tilgjengelig på min konto»):
    - `players.game_admin` er satt for WorkOS-kontoen til Jonas, og bare der. Ingen spiller kan sette den selv, fordi tabellen ikke har skrivetilgang for spillere.
    - `tm_hello` gir `admin`, og `adminOk()` i `ui/10f-cloud.js` skjuler appen og handlingene uten flagget. Det gjelder på vertene i `cloud.json` (også med `#nocloud` og uten nett) og på GitHub Pages.
    - Artifacten og lokale bygg for testene har appen.
    - En ny admin settes i SQL Editor: `update public.players set game_admin = true where id = '<WorkOS-ID>'`.
    - Spillet kjører i nettleseren, så dette skjuler verktøyene for spillerne. Det stopper ikke noen som endrer siden. Det som må holde i en felles verden, må sjekkes på serveren.
  - Når kontoen slettes, forsvinner alt om spilleren. Kjøpene blir stående uten navn, fordi bokføringsloven krever det.
  - Rådata slettes etter 13 måneder (`pg_cron`).
  - `admin_dashboard(days)` gir alle tallene til dashbordet i ett svar.
  - **Test:** `sqltest` kjører skjemaet på en lokal PostgreSQL med Supabases `auth.jwt()`.
- **I spillet** (`ui/10f-cloud.js`, og AuthKit i `src/vendor/authkit.js`, MIT):
  - `bootMap().then(cloudGate)`: en ny spiller starter som **gjest** (fra 06.10.2026, se under). En enhet som har vært logget inn før, møter innloggingsskjermen når innloggingen er borte. Med innlogging hilser spillet (`tm_hello`), og `cloudSync` avgjør hvilket spill som går videre (se lagringen under).
  - **Gjester** (Jonas 06.10.2026: «nye brukere ikke trenger å logge inn til å starte med», kontoen etter tredje levering, «vær svært bevisst i måten det gjøres på»):
    - Anonym innlogging i Supabase i bakgrunnen (`guestStart`, nøkkelen i `dsb_guest`). Gjesten er med i den felles verdenen og lagres i skyen som alle andre.
    - Myke kort i spillets egne ord: etter «Første tur» («Ta vare på «Havbris»») og etter andre levering («Én landing til på fars papirer»).
    - Etter tredje levering (`S.landN`, `GUEST_LANDS`) venter «Kast loss» på et brev fra Fiskeridirektoratet om fiskermanntallet. Brevet viser båten, pengene og fisken, sier ærlig at spillet bare ligger i nettleseren, og gir en luksushaill. «Ikke nå» lukker alltid. Uten nett venter ingenting.
    - Gjester kan ikke kjøpe med ekte penger (`payBuy` og `shop_quote`).
    - **Butikken kan stenges for nye kontoer** (P5, steg 101, 10.11.2026; Jonas, med traileren klar: «Jeg vil bare ikke at nye brukere kommer inn i spillet og får en dårlig opplevelse»). De første spillerne kommer før betalingen er klar for fremmede (MVA og Stripe Tax i L2, serveren som fasit i HS2–HS4). Bryteren står i admin-dashbordet under Penger («Butikken for nye spillere») og setter `world_cfg.shop_new_from` til nå (`admin_shop_gate_set`, `supabase/migrations/20261110170000_shop_gate.sql`). En konto laget etter det får `shop:false` fra `tm_hello` (`CLOUD.shopOff`) og ser «Snart i salg» (`shopMode` gir `off`), og `shop_quote` nekter med `closed`, så ingenting kan betales selv om siden endres. Kontoene som fantes, beholder butikken og alt de har kjøpt, velkomstgaven gis som før, og admin-kontoen holdes aldri ute. Slås bryteren av, er butikken åpen for alle igjen. Migreringen lar den stå av (rullet ut 10.11.2026, versjon bc7736c28b09; Jonas: «Rull ut»). Antakelse: «ny» regnes fra `players.created_at`, som for en gjest som registrerer seg er tidspunktet kontoen ble laget, ikke da gjesten begynte. Testet i `sqltest` (P5) og `kjoptest` (punkt 6), begge sett røde uten sperren.
    - «Registrer meg»: spillet lastes opp, `guest_claim()` gir en engangskode som ligger på enheten (`dsb_guest_code`), og så kommer WorkOS. Tilbake som konto flytter `guest_merge(code)` alt fra gjesten til kontoen før lagringen hentes, og velkomstgaven ligger om bord.
    - **Velkomstgaven kommer fra serveren, én gang per konto** (HS1, 10.11.2026, `docs/planer/haill-saldo.md`; Jonas, valg 16 V7: «A»). `tm_hello` lager granten `reg_luksus` første gang en konto sier hei (aldri for en gjest; `insert … on conflict do nothing`), og den unike delindeksen `grants_reg_gift` holder den til én rad per konto. Spillet gir den fra `shop_pending` som alt annet (`shopClaim` i `ui/10i-shop.js`, grenen `data.gift`): `giveHaill('luksus', 'gift')`, Fiskeridirektoratets melding og toasten «Registrert! Luksushaill om bord.», ingen kjøpsbekreftelse og ingen pris, og `shop_done` etterpå. Da får også en konto laget uten gjest først («Lag konto») gaven. `guestGift` (`ui/10f-cloud.js`) gir ingenting selv: nøkkelen `dsb_reg_gift` ber bare om `shopClaim` med en gang og én gang til etter fem sekunder. Før ga nøkkelen gaven, så den som satte den for hånd, fikk en ny luksushaill ved hver start. `reg_luksus` står i `products` som ikke aktiv og til 0 kr, så `shop_quote` nekter den. Kontoene som fantes da migreringen ble kjørt (WorkOS-ID-ene, 13 den 10.11.2026), fikk en rad som alt var levert, fordi vi ikke kan se hvem som hadde fått gaven fra nøkkelen. Migreringen: `supabase/migrations/20261110150000_reg_gift.sql` (den har også den nyeste `tm_hello`). Testene: `sqltest` («the welcome gift») og `guesttest` (steg 6 og 6b).
    - **Haillen fra serveren ligger på serveren til den aktiveres** (HS2, steg 96, 10.11.2026, `supabase/migrations/20261110180000_haill_use.sql`; ikke kjørt og ikke rullet ut før Jonas har sett PR-en). For en grant med `data.give = 'haill'` (kjøpt, velkomstgaven, takken) betyr `done_at` bare at spillet har vist den fram; den er spillerens til `used_at` er satt.
      - `shop_pending()` gir de åpne grantene som før, og haillen som er levert og verken brukt eller tatt tilbake, merket `held:true`.
      - `haill_use(id)` (bare `authenticated`) setter `used_at` én gang for spillerens egen haill-grant og svarer `true`; `false` når den var brukt før, er tatt tilbake, er en annen spillers, ikke er haill eller ikke finnes. En haill aktivert uten nett før `shop_done` nådde fram, blir levert og brukt i ett.
      - `shop_refund` tar også tilbake en haill som er levert, så lenge den ikke er brukt.
      - Overgangen: haillen som er levert når migreringen kjøres, får `used_at = done_at` (den står alt i lagringenes tall). Det gjøres bare når kolonnen lages, så fila kan kjøres igjen uten å ta noe.
      - `guest_merge` flytter grantene som før, med `used_at`. Ingen funksjon som deler noe med andre, leser `grants` eller `used_at` (`sqltest` sjekker det).
      - Spillets side (`S.haillSrv`, `haillTell`, `haillProbe`) står under «Beholdningen er to ting fra HS2» i `docs/systemer/haill-pub-og-bonus.md` 5.10. Rekkefølgen i hvert miljø: migreringen først, koden rett etter. **Etter L1a (10.11.2026 kveld) er rekkefølgen:** Jonas kjører `20261110180000_haill_use.sql` for hånd i SQL Editor på testprosjektet (`xlrjbqdhdymcdjkqkulx`; øktenes Supabase-verktøy går mot produksjonen) før PR-en flettes til arbeidsgrenen og HS2 prøves på `test.detstorebla.no`. I produksjon kjøres migreringen først rett før slippet som tar med koden, aldri før: spillerne har til da koden fra forrige slipp, som ikke kjenner `held`, og et nytt spill eller en eldre lagring uten ID-en ville fått en levert, ubrukt haill på nytt ved hver start (lest av L1a-økta mot koden, og sett i `kjoptest` uten rettingen).
    - **Trim, Skippertak og «Ferdig nå» gis på nytt til en lagring som gikk videre uten dem** (HS3, steg 97, 11.11.2026, `supabase/migrations/20261111120000_shop_back.sql`; ikke kjørt og ikke rullet ut før Jonas har sett PR-en). De brukes når de leveres, så etter `shop_done` fantes kjøpet bare i lagringen; en konflikt mellom to enheter der den andre vinner, en tidligere lagring tatt tilbake, en opplasting som ikke nådde fram, eller et nytt spill tok det betalte med seg.
      - `shop_pending()` gir nå også grantene med `data.give` `trim` eller `skip` som er levert de siste 7 døgnene, og `yard` levert det siste døgnet, og ikke tatt tilbake, merket `held:true`, og hver levert grant (også haillen) har `done_at`. Ingen kolonne, ingen data og ingen annen funksjon er endret.
      - Spillet (`shopClaim` → `shopBack`) gir en slik grant på nytt bare når ID-en ikke står i lagringens `S.shopGiven`, med tida som er igjen regnet fra `done_at`; reglene står i `docs/systemer/haill-pub-og-bonus.md` 5.40. Ingen `shop_done` sendes for dem (de er levert).
      - En side fra HS2 hopper over en `held` som ikke er haill, og en side fra HS3 mot en server uten migreringen får ingen leverte: begge rekkefølger gir ingenting på nytt og ingenting to ganger. Rekkefølgen er likevel migreringen først (testprosjektet for hånd av Jonas, produksjon rett før slippet).
      - HS4 (steg 98) gjør serveren til fasiten for det samme; til da er dette bare en retting for lagringer som mangler kjøpet.
    - **Serveren er fasiten for haill og alt som er kjøpt** (HS4, steg 98, 11.11.2026, `supabase/migrations/20261111140000_haill_srv.sql`; bygd, ikke kjørt og ikke rullet ut før Jonas har sett PR #61). Reglene i spillet står i `docs/systemer/haill-pub-og-bonus.md` 5.10. På serveren:
      - `grants.t0` (spillminuttet en haill ble aktivert), tabellene `pub_rounds` (én runde per spiller og kveld) og `haill_once` (det som gis én gang per konto: `ach1`, `import`), begge med RLS og uten tilgang for `anon` og `authenticated`. Sju varer som aldri selges (`pub_haill`, `pub_luksus`, `ach_haill`, `imp_haill`, `imp_luksus`, `imp_takk`, `imp_yard`; ikke aktive, så `shop_quote` nekter dem).
      - `game_min()` og `game_min_at(ts)`: verdens minutt med konstantene i `core/01-world.js` (`WORLD_T0` 05.10.2026 15:00 UTC, `GAME_RATE` 6). Endres en av dem i spillet, må migreringen følge; enhetstesten `haillfasit` sjekker tallene.
      - `shop_state()`, `pub_spin()`, `ach_haill(ch)`, `haill_import(inv)`, `haill_on(id, t0)`, `yard_use(id)`: bare `authenticated`, bare spillerens egne. `shop_state()` skriver (den leverer de åpne grantene for haill, trim, Skippertak og verft), så den er ikke `stable`.
      - Triggeren `grants_moved` (før `update of player_id` på `grants`, det `guest_merge` gjør): en gjests kapittelhaill, importerte haill og pubhaill tas tilbake (`revoked_at`) når kontoen alt har hatt sitt, og ellers føres kontoen som å ha hatt det (`haill_once`, `pub_rounds`). Takk-haill og kjøp flyttes som før.
      - `shop_pending()` er som etter HS3, men lister ikke en verftsgrant som er brukt. `haill_use` og `shop_done` er urørt, så en side fra før HS4 går som før.
      - Verftsgrantene som er levert når migreringen kjøres første gang, regnes som brukt (`used_at = done_at`), som haillen i HS2: de står alt i lagringenes eget tall. Bare første gang (kolonnen `t0` er merket), så en ny kjøring tar ingenting.
      - Ingenting som deler noe med andre (`pos_put`, `pos_world`, `land_put`, topplistene, Kystposten), leser `grants`, `pub_rounds` eller `haill_once` (`sqltest` sjekker det).
    - Databasen: `supabase/migrations/20261006180000_guest.sql`. Testene: `guesttest.py` og gjestedelen av `sqltest`.
  - En enhet som har vært logget inn før, kan spille uten nett.
  - **Samtykket** spørres én gang, fire sekunder etter start, sammen med fødselsåret.
  - **Målingen** starter med et ja:
    - en økt med et livstegn hvert minutt, med aktiv tid bare når fanen er synlig
    - spilltilstanden: båt, kasse, flåte, rekke og hjemhavn
    - hendelsene, gjennom innpakning av spillets egne funksjoner: `depart`, `sell`, `runAground`, `startSet`, `startHaul`, `PHONE.open` og alle knapper med `data-pa`
    - feil, opptil 20 ulike per økt
    - bildetakten, anonymt
  - **Rage quit:** en økt som slutter innen ett minutt etter en grunnstøting eller en dårlig levering.
  - **Lagringen mellom enhetene** (05.10.2026, `supabase/migrations/20261005200000_save_sync.sql`, etter at Jonas mistet et spill: «Har plutselig mistet progresjon og fått denne båten igjen. Hvorfor?»):
    - **Årsaken var:** den nyeste lagringen etter klokka vant. En enhet med et gammelt spill åpent (en telefon i bakgrunnen) lagret det hvert tredje minutt og var derfor alltid «nyest». Neste start på nettbrettet hentet det over spillet der.
    - **Nå** husker hver enhet hvilken skylagring spillet kommer fra (`dsb_sync_<bruker>` i `localStorage`: skyens `saved_at` som `rev`, og tiden på den lokale lagringen da som `at`). `save_put2` får den som `base` og avviser lagringen når skyen har gått videre siden (en annen enhet har lagret).
    - **Ved start** (`cloudSync`):
      - Ingen spill her: kontoens hentes.
      - Kontoen har spillet herfra (`rev` stemmer): videre med det.
      - **Unntak (06.11.2026, oppstarten som låser seg, `BOOTG` i `11-boot.js`):** har spillet her låst siden to ganger på rad mens det ble bygd, og er enheten spilt forbi kontoens kopi av det (`lastReal` over `at`), hentes kontoens kopi én gang (litt eldre, uten det som ble gjort her siden), og spillet her legges i `kystfiske_v2_prev`. Spilleren får vite det (`dsb_note`). Adrian 06.11.2026: Autonav satt i Bodø rett før appen ble lukket, ruta nådde aldri skyen, og hver start leste den samme lagringen og låste seg. Se `tilbakemelding-og-admin.md` (Oppstarten).
      - Ikke spilt her siden sist i takt (opptil 150 sekunder, det siste minuttet som kanskje ikke nådde opp da siden ble lukket): kontoens hentes.
      - Spilt begge steder: spilleren velger før spillet starter, og ser begge (dag, penger, båtnavn og type, antall båter, om første tur pågår; `saveSum`, sendt med hver lagring som `summary`).
    - **Under spillet:** avviser skyen en lagring, kommer det samme valget som en dialog, og ingenting sendes før spilleren har valgt. «Spillet på denne enheten» sendes med `force`.
    - **Ingenting går tapt:**
      - Spillet som blir erstattet på enheten, legges i `kystfiske_v2_prev` (`loadCode`).
      - Skyen tar vare på de ti siste lagringene i `save_hist`: høyst én per halvtime, og alltid den en tvungen lagring skriver over.
      - Begge kan hentes tilbake under Innstillinger → kontokortet → «Tidligere lagringer» (`cloudHist`, `cloudRestore`). Spillet som byttes ut, tas vare på på samme måte.
    - **Den gamle `save_put`** virker for sider som fortsatt har den gamle koden, men skriver aldri over en lagring fra den nye uten `force` (den har `summary`).
    - **Opplastingen** går hvert minutt når spillet er endret (Jonas: «Kan progresjon lastes opp oftere til database?», før hvert tredje), når appen legges i bakgrunnen og når siden lukkes. Android avslutter ofte en side i bakgrunnen uten `pagehide`.
    - **Plass:** ti historikklagringer per spiller er opptil rundt 1 MB. Det må følges med når spillerne blir mange (gratisplanen i Supabase har 500 MB).
  - **Kontokortet** i Innstillinger har e-posten, statistikkbryteren, «Logg ut» og «Slett kontoen».
  - **Innloggingsdomenet:** WorkOS bruker utviklermodus (fornyelsesnøkkelen ligger i `localStorage`) til et eget innloggingsdomene som `auth.detstorebla.no` er satt opp og ført inn som `workosApiHostname`.
  - **Test:** `cloudtest` bruker stand-ins for WorkOS og Supabase.
- **Admin-dashbordet** (`src/admin/index.html` blir `admin/` i bygget, med verdiene fra `cloud.json` satt inn):
  - Innlogging med Supabase Auth og TOTP. Første gang vises QR-koden for autentiseringsappen.
  - Fanene er oversikt, spilletid, frafall, spillbruk, økonomi i spillet, penger, teknikk, geografi og det som må vente.
  - Diagrammene er SVG, uten biblioteker. Tallene oppdateres hvert minutt.
  - Uten nøkler, eller med `?demo`, vises oppdiktede tall.
  - **Test:** `admintest`.
- **Serveren** (`tools/server/setup.sh` og `Caddyfile`, `.github/workflows/deploy.yml`):
  - Caddy på Hetzner med HTTPS. Kartpakkene bufres i ett år, og siden, service workeren og kartmanifestet sjekkes hver gang.
  - En egen bruker for utrulling som bare kan kjøre `rsync` til `/srv/detstorebla` (rrsync).
  - En brannmur som bare slipper inn port 22, 80 og 443, og automatiske sikkerhetsoppdateringer.
  - Utrullingen går fra `main` og arbeidsgrenen når hemmelighetene `DEPLOY_HOST`, `DEPLOY_KEY` og `DEPLOY_KNOWN_HOSTS` finnes.
  - **`setup.sh` kjøres rett fra GitHub** (`curl … | bash -s detstorebla.no`) og henter da `Caddyfile` fra samme gren (`DSB_REF`).
    - Uten nøkkel lager skriptet deploy-nøkkelen på serveren og skriver ut de tre hemmelighetene. Slik går nøkkelen aldri gjennom chatten.
    - Først sjekker skriptet tre ting: SSH-portene holdes åpne, det stopper hvis noe annet bruker port 80 eller 443, og en fremmed Caddyfile tas vare på som `.bak`.
    - Det legger ut en «kommer snart»-side til første opplasting.
  - `try_files {path} {path}.html`, så `/personvern` og `/vilkar` virker uten `.html`.
- **Personvern og vilkår** (`src/legal/`, utkast 04.10.2026):
  - `build.mjs` legger `personvern.html` og `vilkar.html` ved siden av spillet, med stilen fra `legal.css` satt inn.
  - Innloggingsskjermen og samtykket lenker dit. Tekstene beskriver det databasen faktisk gjør, så en endring i hva som lagres må også inn der.
  - Uten samtykke lagrer `tm_hello` bare kontoen. Utstyret, landet og fødselsåret kommer først med et ja, og et nei i `tm_consent` sletter det igjen.
  - Det som står igjen, og hullet med WorkOS-brukeren ved «slett kontoen», står i `docs/lansering.md` under «Juridisk».
  - **Kilder og kontakt** (05.10.2026): `kilder.html` har dataene, skriftene og programvaren med lisensene, og `kontakt.html` foretaket etter ehandelsloven § 8. Alle fire sidene lenkes fra kontokortet i Innstillinger (ny fane) og fra hverandre. Kommer det nye data inn i spillet, må de også stå på kildesiden.
  - **Skriftene ligger i siden** (05.10.2026): Archivo og Source Serif 4 er lagt inn som latinsk delmengde (`src/data/font-archivo.b64`, `font-serif.b64`, `font-serif-i.b64`, hentet fra Google Fonts med `curl`), som Caveat og Rock Salt fra før. Spillet henter ingenting fra Google lenger, og skriftene virker uten nett.


## 4.21 Felles verden V1–V3: én klokke, én sjø og spillerne på kartet (05.10.2026)

Jonas: «det er viktig at alle har en delt klokke fordi dette er et online-spill». Planen V1–V3 er godkjent: verden starter ved utrullingen, går i 6×, og spillerne skal kunne se hverandre.

- **Klokka** (`core/01-world.js`):
  - Spillminutt 0 (1. mars 2027 kl. 06, `EPOCH`) var `WORLD_T0` = 5.10.2026 kl. 15:00 UTC.
  - Verdens minutt er `worldT()` = (nå − `WORLD_T0`) × `GAME_RATE` / 60 000.
  - «Nå» er serverens tid: `worldSync` (`ui/10f-cloud.js`) leser `Date` fra en ny HEAD av siden og legger forskjellen i `WCLOCK.off`. Uten nett brukes enhetens egen klokke.
  - Klokka gjelder overalt, også i artifacten og på GitHub Pages, men ikke for testene på en lokal server. Der går hvert spill fra 0 som før, med mindre adressen har `#world` (`worldtest`).
- **Spillet følger verdens minutt** (`tick` i `ui/08-actions.js`):
  - Hver tikk går simuleringen fram til verdens minutt, og `acc` er brøkdelen til den glatte bevegelsen.
  - Er spillet mer enn ti spillminutter bak (fanen har sovet), spilles fraværet med `catchUp`, også mer enn 72 timer. Mer enn to uker hoppes over til de siste to (`WORLD_SIM_MAX`).
  - Er spillet foran verdens klokke (en lagring fra før), går det med halv fart til verden har tatt det igjen. Ingenting stilles tilbake. Det gjelder bare de fire lagringene fra før start, som var høyst 0,6 spilldøgn foran.
- **Ingen egen fart:** `simRate()` ser bort fra `S.mult`. Admin-appen viser «Felles klokke» med verdens tid i stedet for fartsknappene. Spoling er fjernet fra før (p31).
- **Samme verden:** `S.qseed` = `WORLD_SEED` for alle, så kvoteårene, bestandene, ferskfiskplanene og kjøperne er like. Været, tidevannet, sola og årstidene regnes fra klokka og er derfor felles av seg selv.
- **Nye spill** begynner på verdens minutt (`newState`). Første tur virker uansett tid på døgnet, fordi mottaket alltid tar imot den første fangsten (`mottakOpen`).
- **V3, spillerne ser hverandre** (`ui/10h-world.js`, `supabase/migrations/20261005220000_presence.sql`):
  - Hvert 15. sekund, mens spillet er åpent, synlig og innlogget, sendes båten du følger med `pos_put`: posisjon (km i spillets ramme), kurs (radianer i rutenettet), fart, status, båtnavn og type. Det er én rad per spiller i `presence`, og den skrives over.
  - `pos_near(x, y, 25 km)` gir de andre båtene som er hørt de siste to minuttene, de nærmeste først. Id-en er en hash, aldri kontoen.
  - **Alle aktive spillere** (08.10.2026, `pos_world` i `20261008120000_pos_world.sql`): `pos_near` ga høyst 40 båter innenfor 80 km. `pos_world(x, y, 25)` gir alle som er hørt de siste to minuttene, uansett avstand (de 300 nærmeste hvis det er flere), nærmeste først. Båtene innenfor 25 km har malingen (`liv`) som før, de lenger unna går uten, så svaret blir lite. Spillet henter dem med ett kall hvert 15. sekund (`worldTick`), ikke ett per spiller. Uten funksjonen (404) faller spillet tilbake på `pos_near`. Gjester, brukernavn og at ingen kan skjule båten er som før.
  - De havner i `PEERS`, og `peerStates()` (`core/05-vessels.js`) legger dem til i `npcStates`. Slik vises de av AIS-en i kartplotteren (gul, `ais player`, eget AIS-kort med båttype og størrelse) og av 3D-visningen. Mellom meldingene glir de videre langs kursen.
  - **Jevn bevegelse** (02.11.2026, Jonas: «andre brukere sine båter og NPC-båter beveger seg i realtime uten hakking eller lagging»):
    - **Årsaken til hoppene:** avsenderen sendte `S.boat.pos`, som bare flyttes én gang per spillminutt (10 ekte sekunder, rundt 250 m i 8 knop), og mottakeren satte båten rett på den nye posisjonen hvert 15. sekund. Etter 30 sekunder uten melding stoppet båten brått.
    - **Nå** sender `worldTick` posisjonen og kursen der båten faktisk er (`livePose`, også manøvreringsmodellens), høyst 2 km fra `b.pos`.
    - Mottakeren holder et spor per båt (`PTRK`, `ptTake`, `ptPred`, `ptPose` i `core/05-vessels.js`): båten går videre langs kursen med farten, og svinger som den svingte mellom de to siste meldingene (svingraten dør ut over 6 s, `PT_TURN`, høyst 0,25 rad/s). Etter 35 s uten melding (`PT_MAX`) senker den farten mykt til stopp over 10 s (`PT_STOP`).
    - En ny melding flytter ikke båten med en gang: avstanden mellom der den vises og der den nye meldingen setter den, tas opp mykt over 1,2–6 s (lengre for et større sprang). Over 1,5 km (`PT_SNAP`: slept, ny start) hopper den. Samme melding igjen (avsenderens side er skjult, serveren holder raden i to minutter) endrer ingenting.
    - Kartet, AIS-en og 3D får det samme, fordi alt leser `peerStates()`. Testen er `tests/unit/peers.test.mjs`.
    - **Ruta følger med** (03.11.2026, steg 1 i `docs/planer/sanntid-posisjoner.md`, `supabase/migrations/20261103120000_route.sql`, kjørt av Jonas 03.11.2026): en båt i fart etter ruta i kartplotteren sender veipunktene fra etappen hun er på til og med første stopp (`peerRouteStr`: høyst 24 punkter og 40 km, «x,y;x,y» i km), i `pos_put` som `rt`. `pos_world` og `pos_near` gir den for båtene innenfor 25 km. Mottakeren regner posisjonen langs ruta (`peerRoute`, `routeWalk` i `ptPred`) i opptil to minutter, uten svingrate og uten oppbremsing, og stopper ved første stopp. Uten rute (håndstyring, manøvreringsmodellen uten plan) gjelder dødregningen over. En server uten `rt` (404) får resten som før (`WORLDP.noRt`).
    - **Sendes med en gang ved endring:** `worldSig` (status, farten i halve knop, ruta og etappen, anker) sjekkes hvert sekund; endres den, sendes posisjonen med en gang i stedet for ved neste 15 s-tikk, høyst hvert 3. sekund. De andre henter fortsatt hvert 15. sekund, så en endring når dem i snitt etter 7,5 s, men en båt på rute er nøyaktig hele veien.
    - **Sanntidsreléet** (05.11.2026, Ø16, S2 i `docs/planer/sanntid-posisjoner.md`; Jonas «kjør på» 03.11.2026 med 1A eget relé, 2A 5 Hz under fart og 1 Hz stille, 3A snapshot-interpolasjon; bygd på grenen `ccr-529a099b-0o66nk`; migreringen, `setup.sh` og hemmeligheten i Vault gjort av Jonas 06.11.2026, **rullet ut 06.11.2026** i 01c89b6f):
      - **Veien:** mens spillet er åpent, synlig og innlogget på detstorebla.no, holder siden som har spillet en WebSocket til reléet på samme server (`tools/server/rt/server.mjs` bak Caddy, `wss://detstorebla.no/rt`). Båten du følger sendes 5 ganger i sekundet når hun har fart eller har flyttet seg over 1 m, ellers én gang i sekundet (`rtSend`, posisjonen fra `livePose` som i `worldTick`). Reléet sender hver melding med en gang videre til båtene i samme rute på 10 km og de åtte rundt, og lagrer ingenting.
      - **Det som sendes** er sted, kurs, fart, båtens tilstand og tid, 18 byte opp og 20 byte per båt ned (id-en er den offentlige fra `pos_world`). Ingen navn, ingen haill og ingen penger (`CLAUDE.md`, «Haill gir plass på topplista, men synes aldri»). Navn, type og maling kommer som før med `pos_world`; en båt reléet kjenner før `pos_world`, gjør at listen hentes med en gang (høyst hvert 5. sekund).
      - **Tilstand 11, «i puben»** (Puben 2 P2, 02.12.2026): spillet sender 11 mens puben er åpen og båten ligger i havn. Et spill her leser den som «i havn» for båten og «i puben» for spilleren (`rtPubIds`). Reléet er ikke endret; listen i hodet på `server.mjs` (0–10) nevner den ikke ennå, og rettes neste gang den fila endres. Se 5.41 i `haill-pub-og-bonus.md`.
      - **Innloggingen:** `rt_ticket()` (`supabase/migrations/20261105160000_rt_ticket.sql`) gir en billett «1.id.gjest.utløp.nonce.hmac» som gjelder i 60 s og tas én gang, signert med HMAC-SHA256 og en hemmelighet bare databasen (Vault, `rt_secret`) og reléet (`/etc/dsb-rt.env`) kjenner. Reléet sjekker den uten å spørre databasen, og sjekker også `Origin`. Valget mellom HMAC og JWT står med grunnene i planen. **Gjester** er med og ser de andre, men en gjests båt sendes ikke videre, som i `pos_world`. Båten kan ikke skjules.
      - **Tegningen:** de andre tegnes 0,5 s bak reléets nyeste melding, mellom to kjente meldinger med Hermite (`rtPose`), så de beveger seg slik de beveget seg. Det legges inn i sporet fra 02.11 (`ptPose` og `ptTake` i `core/05-vessels.js` er pakket inn i `ui/10h-world.js`), så kartet, AIS-en og 3D får det samme. Overgangene glir: inn på reléet over 2 s (`RT_GLIDE`), og tilbake til sporet over minst 2,5 s, med reléets siste melding (sted, kurs, fart, sving) som ny rapport. En 15 s-rapport som er eldre enn reléets siste, flytter ikke båten.
      - **Uten relé** (ingen billett, serveren nede, siden skjult, GitHub Pages, testene uten `DSB_RT`) er alt som før: `pos_put` og `pos_world` hvert 15. sekund og sporet. De går også som før mens reléet er oppe, for AIS-en langt unna, topplista og dem uten forbindelse.
      - **Tak i reléet:** 12 meldinger i sekundet per tilkobling (24 i støt), 64 byte per melding, 16 tilkoblinger per adresse, 6 000 i alt, én side per spiller (den nyeste vinner), ny billett hver 12. time. Posisjonen stoles ikke mer på enn i `pos_put` (Ø6 funn 11).
      - **Tynningen (valg 28 A, Jonas 10.11.2026: «A»):** reléet sender en båt i fart videre til båtene mer enn 5 km unna én gang i sekundet i stedet for fem (`FAR2`, `FAR_MS` i `server.mjs`, regnet fra mottakerens siste melding); innenfor 5 km går hver melding, og en båt uten fart (én gang i sekundet) går til alle hver gang. `GET /stats` har `thin` (meldingene som ble holdt tilbake). Med 2 000 lokalt etterpå (3 minutter): 1,22 mill. meldinger og 25 MB ut i sekundet (45 % av før), p50 65 ms, p99 122 ms, 51 % av én kjerne (høyst 62 %), 142 MB, høyst 225 per mottaker per tiende sekund (taket 512 ikke nådd), reléet forkastet ingenting (lasttesten talte 0,04 % hull som før, trolig båter som går ut og inn av rutene). **Antatt:** en båt over 5 km unna tegnes som før 0,5 s bak, og i det halve sekundet etter nyeste melding fortsetter hun langs kursen (under 1 m feil i den krappeste svingen); går én slik melding tapt, glir hun over på 15 s-sporet og tilbake. Testen: `rttest` (13 OK, ny sjekk med mottakere 4,6 og 5,4 km unna, sett rød med `git stash` av reléet).
      - **Serveren:** `setup.sh` legger inn Node 22 (NodeSource), brukeren `dsbrt`, hemmeligheten og tjenestene `dsb-rt` og `dsb-rt-reload.path`; `deploy.yml` laster opp reléet til `/srv/detstorebla/rt`; `Caddyfile` har `reverse_proxy /rt`. `curl -s 127.0.0.1:8787/stats` på serveren gir tallene (tilkoblinger, gjester, ruter, meldinger inn og ut).
      - **Test:** `rttest.py` (reléet lokalt og spillet med stand-ins, se `testing.md`) og `sqltest` (billetten).
      - **Lasten** (S3, 10.11.2026, steg 47): reléet på denne maskinen (`node tests/lasttest_rt.mjs`, 500 båter i 10 minutter, 250 i en klynge på 30 × 16 km på Lofotfeltet og 250 langs kysten, 60 % i fart med 5 meldinger i sekundet, resten stille med én): alle 500 inne hele tiden, 1 730 meldinger inn og 177 000 ut i sekundet (3,6 MB/s), 55 ms median, 104 ms p99 og høyst 157 ms fra sending til mottak (det meste er samlingen ti ganger i sekundet), 15 % av én kjerne i snitt (høyst 22 %) og 113 MB. En båt i klyngen fikk 679 meldinger i sekundet, høyst 114 per tiende sekund (taket er 512); en båt langs kysten 31. Reléet forkastet ingenting (`drop` og `slow` 0); testen talte 0,04 % hull i løpenumrene, som passer med båter som går ut og inn av hverandres ruter. Serveren er ikke målt, og Supabase-delen (`tests/lasttest_db.mjs`) tas før lanseringen; tallene, grunnene og valget om 2 000 står i `docs/planer/sanntid-posisjoner.md` (status 10.11.2026). Med 2 000 båter lokalt (10.11.2026, valg 27 A; 1 000 i Lofoten-klyngen og 1 000 langs kysten, 10 minutter): alle 2 000 inne hele tiden, 6 756 meldinger inn og 2,72 mill. ut i sekundet (55 MB/s, rundt 440 Mbit/s), 73 ms median, 143 ms p99 og høyst 370 ms, 74 % av én kjerne i snitt (p95 91 %, toppen 105 %) og 208 MB. En båt i klyngen fikk 2 600 meldinger i sekundet, og taket på 512 per tiende sekund ble nådd; tapet målt som hull i løpenumrene var likevel 0,045 % (mot 0,038 % med 500, der taket aldri ble nådd), og reléet forkastet ingenting for takt eller treg mottaker; det som sprekker først, er trafikken ut i en tett klynge, og valg 28 A tynner den (over).
  - I 3D tegnes en annen spillers båt med modellen til sin egen båttype (`npcType` i `view3d.js`, også GLB-modellene), med skipper og mannskap som lokalflåten. Før 05.10.2026 fikk de boksmodellen, så en venn i trebåten så ut som en hvit plastbåt. `vessel3d.py peer` sjekker det.
  - «Vis båten min for andre spillere» på kontokortet (`S.settings.showMe`) stopper sendingen, og `pos_off` sletter raden med en gang.
  - Uten nett, eller før migreringen, sendes ingenting, og båtene forsvinner etter et minutt.
  - Personvernsiden har et eget avsnitt.
  - **Test:** `sqltest` (funksjonene og låsen) og `cloudtest` (sendingen, en båt i nærheten med AIS-kort, og avskrudd visning).
- **V2, felles sjø, kvote og marked** (05.10.2026; `core/03-simulation.js` `WSH`, `ui/10h-world.js` `worldShare`, `supabase/migrations/20261006000000_world_v2.sql`):
  - **Opp:** hvert salg (`sell`, `wshLand`) legges i `S.wq.l`: mottaket, spilltimen på den felles klokka, året, tilgangsgruppa, kilo per art og torsken som teller på kvoten i åpen gruppe. Fisken spillerens egne båter tar fra sjøen (`takeStock`, ikke lokalflåtens i `stockHour`; også bittene i jukse-spillet og fisken i krabbeteinene fra 12.11.2026), legges i `S.wq.c` per 2 × 2 km-celle med de samme vektene som bestanden, uten det hailla gir ekstra (steg 103, 5.10 i `haill-pub-og-bonus.md`). Køen ligger i lagringen og sendes hvert tiende minutt, og fire sekunder etter et salg (`land_put`, `catch_put` i bunker på 500 celler). En rad databasen avviser (400), droppes. Uten nett venter alt.
  - **Ned** (`world_get`, hvert tiende minutt):
    - De andre spillernes torsk i åpen gruppe i år. Den legges til flåtens fangst (`wshOpen` i `qyStep`), så stopp, økning og fritt fiske regnes med spillerne. Kvote-appen viser «Andre spillere har landet» med antall båter.
    - Hva de har levert til hvert mottak det siste døgnet, avskrevet med 3 % per spilltime som `S.market`. Det fyller mottaket og senker prisen (`wshSat` i `clsPrice`).
    - Fisken de har tatt siden forrige gang, per celle, avskrevet med 0,4 % per spilltime som gjenveksten. Den trekkes fra bestanden din med en gang (`wshTake`). Markøren `S.wcur` ligger i lagringen sammen med bestanden. Et nytt spill får de siste tre døgnene.
  - **Tak per spiller** (mot tull fra en endret klient): 60 t torsk i åpen gruppe per år, 40 t per mottak og 5 t per celle. Fangstradene slettes etter fire døgn, og leveransene blir stående for årstallene.
  - Ingen ser hvem, bare summer. Tabellene har ingen policy, og radene går med kontoen. Admin har `admin_world()` med leveranser, kilo, spillere og celler det siste døgnet.
  - **Topplistene «Norges beste båter»** (05.10.2026; Jonas: «Lag en toppliste for åpen gruppe, der spillere ikke er registrert med rederi, men med båtnavn», «Lag en toppliste for lukket gruppe også, der rederinavn og fartøynavn vil synes for alle», «alle topplistene [skal] være nasjonale lister»; `supabase/migrations/20261006020000_toplist.sql`):
    - Hvert salg har med båtnavnet (`boat` i `landings`), og i lukket gruppe rederinavnet (`company`). Begge er tomme når «Vis båten min for andre spillere» er av.
    - `world_top(w, grp)` rangerer spillerne langs hele kysten etter hva de har landet i åpen eller lukket gruppe i spilluke `w`, altså spilltime w·168 til (w+1)·168 som `weekOf`. Hver landing teller høyst 10 t i åpen gruppe og 60 t i lukket. Lista har topp 20, med båtnavnet (og rederiet i lukket gruppe) fra siste salg, mottaket de har levert mest til, og spillerens egen plass.
    - Salgslaget → Toppliste (`worldTop` i `ui/10h-world.js`) har fanene Åpen gruppe og Lukket gruppe (standard er spillerens egen) og Denne uka/Forrige uke. Lista hentes når den vises, høyst én gang i minuttet per liste, og på nytt etter egne salg. Uten sky vises Senja-flåten som før, nå med båtnavnet ditt og hjemhavna i stedet for firmanavnet og Finnsnes.
  - **Båtnavn fra andre spillere** blir HTML i kartets SVG og AIS-kortet. Derfor fjernes `<>&"'` og backslash og backtick både i spillet (`peerName` i `core/05-vessels.js`) og på serveren (`pos_put` og `land_put`). Før 05.10.2026 kunne et båtnavn med markup ha kjørt kode hos andre spillere i nærheten.
  - **Registeret og balansen (B4, 02.11.2026, `supabase/migrations/20261102120000_register.sql`):**
    - **Registeret i lukket gruppe** er ett for alle (`reg_rights`, `reg_held`): en hjemmel en spiller kjøper (`reg_take`), er borte fra NPC-eierne for alle, og en hjemmel som selges med båten, går tilbake (`reg_free`). Det nektes når ingen NPC-eier er igjen med den hjemmelslengden. En spiller uten landing eller kjøp på 90 dager gir plassen tilbake.
    - **`world_get` har med** registeret (`reg`), de aktive spillerne i åpen gruppe i år (`open_boats`, 90 dager), de andres fangst i år per gruppe og art (`grp`, kg) og bestanden fra serveren når admin har slått den på (`stock`). Det kommer ingen nye kall per spiller: alt følger det kallet som alt går hvert tiende minutt, og `reg_take`/`reg_free` sendes bare ved kjøp og salg.
    - **I spillet:** `npcReg` leser serverens register. Den virtuelle flåten i åpen gruppe er 2 100 båter minus de aktive spillerne (`qyBoats`), aldri under halvparten. Flåtens trykk viker for spillernes fangst i lukket gruppe og i hyse og sei (`trkPlayersF`). `stockYear` tar serverens år når bryteren er på.
    - **Ytelsen med 5 000 spillere** (`KYST_LAST=5000 python3 tests/sqltest.py`: 5 000 spillere, 200 000 landinger, 5 000 båter i `presence`, lokal PostgreSQL 16):
      - **Summene og det felles bildet:** årets summer per år, gruppe, art og spiller holdes i `world_year` (en trigger på `landings`), og det felles bildet (`world_agg`) regnes høyst én gang i minuttet.
      - **`world_get`:** 126–136 ms per kall, målt gjennom psql; psql selv tar rundt 30 ms. Det meste av resten er markedet siste døgn (`mkt`), og i testen er alle 200 000 landingene fra siste døgn. Uten sammendraget var kallet 337–372 ms, og delene som fantes før B4 (`open`, `boats`, `mkt`) kostet alene rundt 130 ms.
      - **Posisjonen** (`pos_put`) er under 1 ms over psql, og nabobåtene (`pos_near`) rundt 5 ms.
      - **Hva det betyr:** 500 kall i minuttet til `world_get` og 20 000 til `pos_put` er da rundt 50 og 20 s databasetid i minuttet i verste fall.
      - **Ikke målt:** det PostgREST, nettet og Supabase-planen legger til per kall. Det må prøves mot prosjektet før lansering.
    - **Admin:** fanen «Økonomi i spillet» har spillernes andel av gruppekvoten per gruppe og art (`admin_share`), registeret, og bryteren for bestanden på serveren med årene som ligger der (`admin_cfg_set`, `admin_stock_set`). Panelet sier fra når en gruppe passerer 1 % (`share_limit`).
    - **Migreringen må Jonas kjøre i SQL Editor**, etter de fire fra 30.10. Til den er kjørt, svarer `world_get` som før, og spillet bruker sitt eget register (`npcReg` faller tilbake til lagringen).
  - **Ikke felles ennå:** krabbebestanden. Gytebestanden og totalkvoten er felles fra serveren når admin slår på bryteren (B4); til da er de frøets.
  - **Test:** `sqltest` (summer, tak, markør, lås, sletting; registeret med to kontoer, 90 dager, bryteren, og lasten med `KYST_LAST=5000`), `cloudtest` (salg og celler opp, kvote, pris og bestand ned, markøren) og `tests/unit/trykk.test.mjs` (spillernes andel, åpen gruppes båter, registeret og bestanden fra serveren).

## Gjestene og den felles verdenen (05.11.2026, Ø6 funn 2–4)

- **Jonas: «Kjør på funn 2–4».** Migreringen ble kjørt av Jonas i SQL Editor 05.11.2026. En gjest (anonym innlogging) kan lages igjen og igjen, så det en gjest lander og fisker, teller bare for gjesten til kontoen er registrert (`supabase/migrations/20261105130000_guest_world.sql`):
  - `world_year_add` holder gjestens landinger utenfor årets summer, som er kvoten for åpen gruppe, båtene og gruppenes fangst.
  - `world_get` holder gjestene utenfor mottakenes marked (`mkt`) og cellene (`cells`).
  - `ev_top` holder dem utenfor sesongtoppen, som `world_top`, `bygde_top` og `push_week` alt gjorde. Gjesten ser sine egne.
  - `guest_merge` tar gjestens landinger med i `world_year` for kontoen. Før forsvant de med gjestens rad.
  - `catch_put` merker gjesten slik `land_put`, `pos_put` og `gear_put` gjør.
- **For alle:** `land_put` tar ingen landing mer enn 24 spilltimer foran den felles klokka (`world_gh()`), regner spillåret ut av `gh` (som `yearH`) i stedet for å ta `y` fra kallet, og renser havn (`[A-Za-z0-9ÆØÅæøå_-]`, fordi mottakene i Østfold heter `mØF50` osv.) og art (`[a-z0-9_]`). En landing som avvises (400), dropper klienten (`worldShare`).
- **Tak og rettigheter** (05.11.2026, Ø6 funn 9, 10 og 12, `supabase/migrations/20261105150000_rydd.sql`):
  - `tm_error` og `tm_perf` har tak som vokser med de aktive spillerne siste time (`tm_active()`), og en hendelses data i `tm_batch` er høyst 4 000 byte.
  - En gjests kaiplass viker for en konto og vises ikke for kontoene.
  - Bare `tm_error`, `tm_perf` og `sp_now` kan kalles uten innlogging, og nye funksjoner får ikke den retten av seg selv. En ny funksjon for `anon` trenger derfor `grant execute … to anon`.
  - Delte fangstmerker deles uten haillen om bord (`lf`, `ui/10l-share.js`).
- **Malingen som deles** (05.11.2026, Ø6 funn 5, `supabase/migrations/20261105140000_liv_owned.sql`): `pos_put` tar med de betalte delene av `liv` (ripe, totone, vann, stripe, lakk, flagg og rederilogo) bare når kontoen eier designet (`entitlements`, skrevet av `shop_paid`, tatt bort av `shop_refund`). Fargene, registreringsmerket og vimplene deles alltid. Butikken gir aldri noe gratis på spillets egne sider (`shopMode()`, `pubHost()` i `ui/10f-cloud.js`).
- **Igjen:** en registrert konto kan fortsatt melde falske landinger. Taket er 60 t i åpen gruppe per konto og år (`world_agg_get`) og 10 t åpen og 60 t lukket per landing på topplistene. Det står i `docs/planer/sikkerhet-skyen.md`.

## Kronene og landingene sjekket på serveren (HS5, 10.11.2026; HS5b, 27.11.2026)

Jonas 10.11.2026: «Spillere skal ikke kunne redigere sin egen lagring og gi seg selv så mye haill eller andre varer de selv vil. Det må fikses.» og «Du vet sikkert bedre enn meg hvordan vi forhindrer juksing i spillet. Du har tross alt skrevet koden». Kronene blir i spillet (valg 29 V4 A), fordi økonomien regnes der også når spillet er lukket. Serveren ser når en lagring eller en landing ikke kan være ekte, og hindrer at det skader andre. Planen og tallene: `docs/planer/haill-saldo.md` HS5. Migreringen: `supabase/migrations/20261110160000_cheat_flags.sql` (kjørt av Jonas i SQL Editor 10.11.2026; funksjonene sjekket mot fila etterpå).

- **Ingenting avvises og ingenting slettes.** Lagringen og landingen tas imot som før, og spilleren får ingen beskjed. Sjekkene ligger i egne blokker som aldri stopper en lagring eller en landing.
- **Merket** (`cheat_flags`): ett åpent merke per konto og slag (`cash` eller `land`), med det største som er sett over grensen (`over`, kr eller kg), antallet (`n`) og tallene bak (`data`). «Fjern merket» setter `cleared_at`, og kontoen er inne igjen. «La stå» setter `kept_at` (sett på, kontoen blir ute).
- **Kronene** sjekkes ved hver lagring av en trigger på `saves` (`saves_cheat_check`), så alle fire lagringsfunksjonene (`save_put` til `save_put4`) dekkes, også kontoens første lagring (da mot 15 000 kr; et nytt spill har 2 000 kr nå, resten er slakk). **Fra HS5b (27.11.2026, `20261127120000_cheat_worth.sql`) regner sjekken på det rederiet er verdt, ikke på kassa alene.** De tolv åpne merkene i produksjon den dagen var alle feil: regnskapet inne i lagringene (`S.ledger`, `S.stats.y`) viste hver krone bokført, og hoppene var penger flyttet fra sparekontoen eller skattekontoen (ti av tolv), et lån utbetalt eller en båt kjøpt med lån og innbytte, og typen til båten spilleren står i, som skiftet i en flåte på to (42 merker på én konto). Jonas 27.11.2026: «Kjør på med rettingen av sjekken.»
  - **Sammendraget** (`saveSum` i `ui/10f-cloud.js`, tallene fra `saveWorth` i `core/03-simulation.js`) har ved siden av `cash`, `type` og `fleet`: `bank` (sparekontoen og skattekontoen sammen), `debt` (lånene i Kystbanken og Kystfondet), `types` (typen til hver båt) og `licv` (det hjemlene er verdt nå, på båtene og de frie, strukturkvotene fullt ut).
  - **W = kasse + konti − lån.** Penger flyttet mellom kontoene, et lån utbetalt og et avdrag endrer den ikke.
  - **Inn:** listeprisen (`cheat_vt`) for hver båt det nye sammendraget har og det forrige ikke hadde, teller som penger som må ha vært der, så en båt kjøpt med innskrevne penger mellom to lagringer vises. En båt megleren har levert siden forrige lagring (`broker_ledger`, `boat`), telles ikke (en båt fra en annen spiller kan koste 40 % av taksten): den ene, etter typen, ikke en annen ved siden av.
  - **Ut:** listeprisen for hver båt som er borte (et salg til verftet eller et innbytte gir 70 %; resten er rom for det som ble betalt tilbake med henne), og det hjemmelverdien falt med (en hjemmel solgt til registeret gir 90 % av taksten).
  - **Økningen** er W nå − W før + inn − ut, mot forrige lagring og mot hver bevarte lagring (`save_hist`), den laveste av dem. En lagring tatt tilbake under Innstillinger står dermed mot seg selv og er aldri en økning. En konto sjekken har lest før, står også mot et nytt spill slik det er (15 000 kr og en trebåt; der teller hver annen båt og hele hjemmelverdien som «inn»), så «Start på nytt» fra et rederi med mer gjeld enn båten er verdt, ikke er en økning.
  - Økningen holdes mot det serveren kan forklare, som før: landingene siden forrige lagring til det dobbelte av den høyeste prisen arten kan få (`cheat_sp`), utbetalingene fra megleren og kvotemarkedet (`broker_ledger`), og 30 kr per kg last og ekte time siden forrige lagring (høyst 21 døgn), nå over lasten til hver båt i `types`.
  - **Bøtta** (`cheat_cash.tok`, ny): én last av flåten til 30 kr per kg (en sjark 195 000 kr, en trebåt 15 000 kr), full ved start og fylt i samme takt som taket per time. Den tar det som kommer i ett stykke mens spillet spilles (et oppdrag betalte 908 600 kr til en 21-meter i én postering, 0,01 time etter forrige lagring). Prisen: en million skrevet inn gir merke opp til en flåte på rundt 23 tonn last; en 15-meter har 840 000 kr i bøtta og en 21-meter 1 650 000, og med slakken på 300 000 kr går en million gjennom der, slik et oppdrag på den størrelsen gjør (ti millioner gjør det ikke).
  - Det som står igjen uforklart, legges sammen per konto (`cheat_cash.kr`) og lekker bort med 300 000 kr i døgnet. Over 300 000 kr får kontoen merke. Slakken er per døgn, ikke per lagring.
  - **Et sammendrag uten de nye feltene** (et spill som ikke er oppdatert ennå, eller en lagring uten kasse) kan ikke leses slik og gir ikke merke. Det siste som kunne leses, huskes med tida (`cheat_cash.base`), så en slik lagring mellom to ikke skjuler en økning, og timene og landingene regnes fra den (en annen enhet med et eldre spill, fisket på i seks timer). En konto som bare har lagret med et eldre spill, får sin første lesbare lagring uten sjekk.
  - En korrigering fra admin (`fixes`) som er åpen eller gjort siden forrige lagring, er ikke en økning: spillet lagrer først og svarer `fix_done` etterpå (`ui/10w-fix.js`). Spillets adminkonto (`players.game_admin`) sjekkes ikke for kroner.
  - **Prøvd mot de ekte tilfellene:** `tests/sqltest.py` har tallene fra merkene (sparekonto og skattekonto, båtkjøp med lån og innbytte, to båter, hjemler solgt til registeret, oppdraget på 908 600 kr), røde mot funksjonen fra 10.11.2026 og grønne nå. En uavhengig kontroll av steget fant fire feil som er rettet og står i samme test (korrigeringen som var åpen da lagringen kom, nytt spill fra et rederi med gjeld, to enheter der den ene ikke er oppdatert, og meglerkjøpet som slapp inn alle båter). Regnskapene til de tolv kontoene (250 posteringer hver, med en lagring etter hver postering; et skript utenfor repoet som hopper over båt- og landingsposteringene, som SQL-testen dekker) gir ingen merker med flåten de har, og med alle regnet som trebåt bare den ene kontoen med oppdrag på flere hundre tusen.
- **Regnskapet i lagringen leses på serveren (steg 176, 30.11.2026; `docs/planer/bokrevisjon.md`).** Sjekken av kronene over leser sammendraget spillet sender, og lar 300 000 kr i døgnet stå uforklart. Edge Function `save-audit` leser selve lagringen hvert femte minutt (`supabase/functions/save-audit/audit.mjs`): saldorekka i `S.ledger` skal henge sammen, og kassa minus alt som er bokført, skal aldri stige. Et brudd gir et merke av typen `bok`, uansett beløp (`audit_done` i `20261130150000_bokrevisjon.sql`). Med bryteren `bok_cfg` på settes lagringen tilbake til den nyeste bevarte fra før en hel lagring sist ble lest (`bok_restore`, `save_clean`), spillet får raden `tilbake` i `fixes` og laster kontoens lagring med en melding (`ui/10w-fix.js`), og merket går bort når en hel lagring er lest etterpå. Av (fra start): bare merket, og «Sett tilbake» i fanen Juks. Ingenting sperres; et spill som skriver den gamle tilstanden tilbake, settes tilbake igjen innen fem minutter.
- **To advarsler, så stengning (steg 180, 01.12.2026; `docs/planer/utestenging.md`, `20261201170000_utestenging.sql`).** Et nytt brudd er én advarsel (`strikes`, triggeren `cheat_flags_strike`): et nytt `bok`-merke, eller et annet brudd på det åpne merket (`n` i `cheat_flags`). Det gjelder bare når spillet har fått advarselen før (`strikes.seen_at`, satt når raden `tilbake` med nummeret er gjort, `fixes_strike_seen`). Det spilleren skriver inn før det, er samme sak. Med `bok_cfg` av blir ingenting satt tilbake og ingen fått beskjed, og det blir aldri mer enn én advarsel. Det samme bruddet lest igjen er ikke et nytt, og et merke admin fjerner med «Fjern merket», trekker advarselen tilbake. Det gjelder ikke merkene revisjonen selv tar bort når kontoen er hel igjen. En advarsel teller i `ban_cfg.strike_days` (365) og bare fra `ban_cfg.from_at`. Den står på `infinity` til vilkårene sier det, og admin setter da datoen (Jonas 01.12.2026, valg U-D). Raden `tilbake` får nummeret (`fixes.data.strike`/`max`, triggeren `fixes_strike`), og spillet viser det etter oppstart i en boks spilleren lukker selv: «Dette er advarsel 1 av 2» (`strikeNote`, `strikeShow` i `ui/10w-fix.js`). Beviset etter den siste advarselen gir et forslag i `bans`. Et menneske stenger i /admin (`admin_ban_set`), med mindre `ban_cfg.auto` er på (av). Grunnen er GDPR art. 22 og at spillet har spillere fra 13 år. En stengt konto (`aktiv`) får `banned` på alt den selv skriver til det som deles (utløseren `ban_block` per setning på lagringene, landingene, markedene, lagene, vennene, navnene, posisjonen, nyhetene og kjøpene), og merket `ban` holder den ute av listene (så lenge `cheat_on` står på, som de andre merkene). Ved stengningen lukkes kontoens åpne annonser hos Kystmegleren og i kvotemarkedet, og budene den holder, gis tilbake (`ban_activate`), så ingenting går videre til en annen konto. En oppdatering som en trigger gjør (fremmednøklene når kontoen slettes), slippes gjennom. Spillerraden (`tm_hello`), tilbakemeldingen (klagen), feilrapportene og slettingen av kontoen virker fortsatt. Spillet spør `ban_state` ved innloggingen, ved siden av oppstarten etter lagringssjekken (det ventes ikke på svaret; første lagring kommer minutter senere), sammen med korrigeringene, og når en lagring avvises. Det gjelder også gjester. Grunnen (`why`: `bok`, `epost` eller `admin`) og admins begrunnelse (`note`) vises i boksen. Spillet viser én gang at kontoen er stengt med knapp til Tilbakemelding, og slutter å sende lagringer, hjerteslag og posisjon (`CLOUD.banned`). «Fjern merket» på merket `ban` eller `admin_ban_lift` opphever stengningen. `ban_tidy` (hver natt) avslutter en stengning etter `keep_days` (730) og tar bort e-postens hash. `bans` har ingen fremmednøkkel til `players`, så raden står når kontoen slettes. **U5 (`20261201200000_utestenging_admin.sql`):** fanen Juks har «Advarsler og stengning». Der står forslagene (Steng/Avvis), de stengte kontoene (Opphev) og datoen advarslene telles fra. «Steng kontoen» på et regnskapsmerke stenger med begrunnelse (`admin_ban_new`). For hver konto står kjøpene med det som er igjen (`ban_refund`), regnet slik:
  - ubrukt haill, verft og hopp: hele prisen;
  - trim og skippertak som er startet: timene som ikke har gått;
  - kosmetikk: beholdes;
  - alt har en lenke til betalingen i Stripe.
  Beløpet regnes fra da kontoen ble stengt, og en pakke deles likt på delene. En trim kjøpt oppå en som går, regnes fra da den ble startet, så den kan stå for lavt. Refusjonen gjøres for hånd i Stripe, og admin trykker «Merk som refundert» (`admin_ban_refunded`, `purchases.data.ban_back`), fordi Stripes webhook bare merker en refusjon av hele prisen (`shop_refund`). Ingen kode flytter penger.

**U2 (`20261201210000_utestenging_epost.sql`, `supabase/functions/_shared/epost.mjs`):**
  - `save-audit` legger e-posten til en stengt konto som HMAC-SHA-256 med hemmeligheten `BAN_HMAC_KEY` i `bans.email_hmac`. Adressen leses hos WorkOS og normaliseres først: små bokstaver, uten +merke, og uten punktum hos Gmail. Adressen lagres aldri.
  - Et forslag får også hash når kontoen slettes før admin har avgjort det (`ban_mail_open`); avvises forslaget, går hashen bort. Så lenge en stengning har hash, holdes nye kontoer mot hashene. Er adressen den samme, blir det et forslag med `why: epost` som et menneske avgjør, også med `auto` på. For kontoer uten treff lagres ingenting.
  - `account-delete` lager hashen før kontoen slettes hos WorkOS.
  - Uten `BAN_HMAC_KEY` og `WORKOS_API_KEY` gjøres ingenting av dette.

**U4 (vilkårene og personvernerklæringen, fra 15. januar 2027):**
  - Vilkårene: § 5 forbyr å endre lagringen utenfor spillet, og § 10 beskriver trappen, stengningen, refusjonen og klagen. Personvernerklæringen har fått «Juks og utestenging».
  - Spillet varsler én gang per konto på enheten (`termsNote` i `ui/10f-cloud.js`, nøkkelen `dsb_terms_2027:<konto>`), for innloggede, ikke for gjester eller stengte, og bare når ingen annen dialog står. § 13 krever varsel minst 30 dager før, og datoen gir slippet to uker.
  - Etter kontrollen (`20261201220000_utestenging_kjop.sql`):
    - en stengt konto kan ikke kjøpe (radutløseren `purchases_ban`, også når `shop-checkout` skriver med tjenesterollen);
    - `ban_cfg.auto` kan ikke slås på fra admin;
    - `ban_state` gir grunnen;
    - et forslag ingen avgjør, avvises etter 90 dager (`ban_tidy`), og hashen går bort.
  - Når vilkårene gjelder, setter admin datoen advarslene telles fra (15.01.2027) i fanen Juks.
- **Landingene** sjekkes av `land_put` før radene legges inn (`cheat_land`):
  - **Flåten:** en bøtte i laster (`cheat_bucket`). Én last er den største lasten serveren kjenner for kontoen (`presence.vtype` og båttypen i lagringen, aldri under 500 kg) ganget med antall båter i lagringen; med flere båter også 8,5 kg per 1 000 kr flåteverdi når det er mer. Bøtta har 8 laster ved start og fylles med én last per ekte time (seks spilltimer), høyst 21 døgn. Da går tida som tas igjen etter dager borte, og havbåtene, gjennom. En landing over det som er i bøtta, får merke (`why: fleet`).
  - **Fangsten:** landingene de siste fire døgnene (ikke den siste timen, fordi fangsten for en landing sendes rett etter den; ikke blåkveite, krabbe og snøkrabbe, som spillet aldri melder fangst for, `cheat_sp.nocatch`; ikke det som ble landet før et merke sist ble fjernet) kan ikke være mer enn tre ganger fangsten kontoen har meldt med `catch_put` i de døgnene, pluss seks laster (`why: catch`). Fra steg 103 (12.11.2026) meldes fangsten uten det hailla gir ekstra, så med luksushaill (×3) er det meldte en tredel av det som landes; de tre gangene dekker det, og de seks lastene er marginen. Jukse-spillet og fisken i krabbeteinene meldes fra samme dag (de ble før aldri tatt fra bestanden).
  - **Fangsten fra tida borte meldes** (03.12.2026): `bootGame` (`ui/11-boot.js`) slår på `WSH.rec` før `catchUp` spiller tida spillet var lukket, når skyen er på (kjent siden `cloudGate`). Før ble den satt først av `worldStart`, etter at spillet var bygd, så fisken garn og line tok mens spillet var lukket, ble tatt fra bestanden uten å havne i køen til `catch_put`. Landingen ble meldt. En trebåt som setter garn, lukker spillet og kommer tilbake for å dra, fikk merke (merke 263, 3.12.2026: 4 498 kg landet mot 370 kg meldt; fjernet). Den dagen hadde 209 av 494 aktive kontoer meldt under en tredel av det de landet de siste fire døgnene; de seks lastene i margen holdt dem fri for merke. Det samme gjelder en landing som blir ferdig mens tida borte spilles av (en lossing som pågikk, en driftsplan): den meldes nå med `land_put`, og `worldShare` går 4 s etter oppstarten (fra `sell`). Før ble slike landinger aldri sendt. Testen: `tests/fangstboot.py` (rød uten rettingen).
- **Bryteren** `cheat_on` i `world_cfg` (av fra start). Av: merket skrives bare. På: en konto med åpent merke er ute av `world_top`, `bygde_top`, `ev_top`, fiskarlagets mål (`lag_get`: kiloene teller ikke i målet eller i lista de andre ser, og målet nås bare på de andres kilo), «Ukas beste fisker» (`push_week`) og summen for åpen gruppe og gruppenes fangst (`world_agg_get`). Kontoen ser seg selv som før i alle listene og i sin egen ukes-push.
- **«Fjern merket»** nullstiller også kontoens bøtte eller uforklarte kroner (hele raden i `cheat_cash`, med bøtta og det siste lesbare sammendraget), så de samme landingene eller de samme kronene ikke skriver merket på nytt.
- **Ukas push til en merket konto** sier det kontoens egne lister sier (`push_week_best` med kontoen selv regnet med), så meldingen ikke røper noe.
- **En gjests åpne merker** følger med til kontoen ved registrering (triggeren `players_cheat_follow`: `guest_merge` sletter gjestens rad som kontoen).
- **Admin:** fanen «Juks» (`admin_cheat_list`, `admin_cheat_clear`, `admin_cheat_keep`, bryteren med `admin_cfg_set`), bare `is_admin()` med aal2. Spillere har ingen rettigheter til tabellene eller funksjonene.
- **Tabellene `cheat_vt` og `cheat_sp`** er kopier av lasten og prisen per båttype i `VESSELS` og den høyeste prisen per art i `SPECIES`. En type tabellen ikke har, teller som 500 kg. Enhetstesten `tests/unit/juksetabell.test.mjs` blir rød når en båt eller en pris i spillet ikke stemmer med den siste migreringen som fyller tabellene; da trengs en ny migrering med de nye radene.
- **Det sjekken ikke gjør:** båttypen og antall båter er spillets ord (lagringen, `pos_put`, `tm_hello`), så den fanger den som skriver inn en million eller lander titalls tonn fra en trebåt, ikke den som jukser litt (under 300 000 kr uforklart i døgnet, eller under én last i timen med falsk fangst meldt). Fra HS5b er også kontiene, lånene, båttypene og hjemmelverdien spillets ord; en som bare bruker et spill fra før HS5b, sjekkes ikke for kroner (til ingen slike versjoner er i bruk); penger brukt på redskap og verft mellom to lagringer vises ikke; hjemmelverdien følger kvoteprisen, så et fall i den gir like mye rom; en hjemmel som kommer til, telles ikke (bare båten), så penger skrevet inn og brukt på en hjemmel vises ikke; den som er verdt mindre enn et nytt spill, kan skrive seg opp til det; og den eldste av de ti bevarte lagringene tatt tilbake gir merke, fordi `save_keep` sletter den før sjekken kjører (slik var det også før HS5b). Prisene i mottakene (`world_get`, `mkt`) holdt ikke merkede kontoer ute før steg 159 («Juksesjekken, det som deles»).
- **Den gamle varslingen** (`saves_cash_check`, `cash_flags`, «Mistenkelige pengehopp» under Økonomi i admin) står som før.

## Topplista tåler en redigert lagring (steg 158, 29.11.2026)

En spiller skrev til Jonas på Discord 29.11.2026 at han hadde brukt nettleserens konsoll til å gi seg selv penger, oppgraderinger og last, og sto først på «Norges beste fiskere, totalt» med 180 500 kg, 19 762 011 kr (110 kr per kilo) og selskapsverdi 1 182 862 639 kr. Kontoen slettet han selv. Jonas samme dag: «Start fiks av alt som må fikses asap». Lagringen og kronene er fortsatt spillets egne (valg 29 V4 A står); det andre ser, er det ikke. Migreringen: `supabase/migrations/20261129220000_cheat_top.sql`.

- **Bryteren `cheat_on` er på i produksjon fra 29.11.2026** (Jonas valgte «Fjern og slå på»). De 13 åpne merkene den dagen var alle fra regelen før HS5b og ble fjernet først (med tellerne i `cheat_cash`, slik «Fjern merket» gjør); etter HS5b var det ikke kommet noen nye på halvannet døgn. En konto med åpent merke er dermed ute av listene for andre. Den slås av i fanen Juks.
- **Verdien av en landing** (`land_put`, `land_krcap`): kronene på en rad er andelen for kiloene lista teller, og høyst to ganger den høyeste prisen arten kan få for de kiloene (`cheat_sp`, tabellen sjekken av kronene alt leser, og det samme «to ganger» som der; en art tabellen ikke har, teller som den billigste i den). Det er det som lagres i `landings.kr`, så alt som summerer den (`top_list`, `player_tot`, `guest_merge`), følger.
  - **Før** var taket 1 000 kr per kilo for alt, og kronene telte fullt for en rad der kiloene ikke gjorde det: lista teller høyst 10 tonn (åpen gruppe) eller 60 tonn av en rad (`land_cap`), så én rad på 100 tonn til 40 kr per kilo sto som 10 tonn til 400 kr per kilo. Det er trolig slik de 110 kr per kilo kom (den uavhengige kontrollen fant det; kontoen er slettet, så det kan ikke slås opp).
  - **Tallene 29.11.2026:** av 31 877 rader i produksjon hadde ingen flere kilo enn lista teller, og den høyeste prisen var 1,13 ganger tabellen (lyr til 31,6 kr). Spillets egen høyeste, med alle tillegg på topp, er 1,85 ganger (lyr over 2,8 kg).
  - **Havbåtene:** en ærlig rad over 60 tonn av én art (havbåtene laster 400 til 2 000 tonn, og spillet sender hele lasten per art i én rad) teller nå kronene for 60 tonn, som kiloene alltid har gjort. Før telte kronene for hele raden. Ingen slike rader finnes ennå.
  - Rader som alt er lagret, er urørt.
- **Selskapsverdien og flåtens verdi** (`cheat_worth_cap`, `cheat_value_cap`): `prof_put` lagrer det spillet sender, som før, men `top_list` og `profile_get` leser tallene under et tak serveren regner ut av kontoens lagring (`saves.summary`, de samme tallene som sjekken av kronene står på):
  - **Flåtens verdi:** hver båt til listepris (`cheat_vt`; spillet regner bokført verdi, kjøpsprisen minus 14 % i året, `companyWorth`, før 01.12.2026 70 % av prisen, `vesselValue`), hjemmelverdien og en million. Hjemmelverdien er spillets ord, og en økning i den gir ikke merke, så den teller høyst 30 millioner og tre ganger flåtens listepris (den høyeste i produksjon 29.11.2026 var 18,7 millioner).
  - **Selskapsverdien:** det, pluss kasse og konti minus lån (`cheat_w`).
  - **Et sammendrag fra et spill før HS5b** har ikke kontiene, lånene eller typene (194 av 403 profiler 29.11.2026, de fleste kontoer som ikke er spilt siden): taket er listeprisen til båten spilleren står i, høyst ti millioner, for høyst tre båter, og ti millioner; kassa teller høyst ti millioner til.
  - **En konto uten lagring:** ti millioner.
  - Taket legges på når tallet leses, ikke når det lagres, så en profil sendt et øyeblikk før lagringen er riktig igjen med neste lagring. Ingen av de 403 profilene i produksjon 29.11.2026 var over taket (minste margin rundt en million kroner, som er slakken).
- **Varselet** (`cheat_alert`, hvert tiende minutt fra pg_cron, slik `err_alert` går): merkene som er kommet siden sist, gir spillets adminkonto (`players.game_admin` med et push-abonnement) én push med hvor mange, av hvilket slag og det største. Ingenting om hvem. Første gang settes bare pekeren (`push_state`, `cheat_alert_id`; 0 når det ikke finnes noe merke, så det første merket noensinne også varsles). Et merke som skrives på nytt på samme konto, og et merke som alt er fjernet, gir ingen push. Har ingen adminkonto et push-abonnement, venter pekeren, så merkene varsles når abonnementet er der. Jobben trenger pg_cron (i produksjon går `dsb-err-alert` på samme måte, og én adminkonto har abonnement 29.11.2026).
- **Testene:** `tests/sqltest.py` («the value of a landing», «a row with more kilos than the list counts», «the company's worth», «the admin told of a new mark»), røde uten fila (`SQL_TOP=0`) og grønne med. Lanseringens egen sjekk i samme test har det nye tallet (ett kilo torsk sendt som en milliard teller 133 kr, ikke 1 000).
- **Den uavhengige kontrollen** (29.11.2026) fant at første utgave kappet kronene mot radens kilo og ikke mot kiloene lista teller, at hjemmelverdien løftet taket uten grense, at halvannen gang prisen kunne kutte en ærlig rad (lyr), og at varselet uteble med tom tabell og uten mottaker. Alt er rettet og står i testen.
- **Det dette ikke gjør:** den som redigerer lagringen, har fortsatt pengene i sitt eget spill. Kiloene og arten i en landing er spillets ord: bøtta i `cheat_land` gir merke på kiloene, og bryteren holder kontoen ute, men en rad som kalles krabbe, teller inntil 1 220 kr per kilo (to ganger tabellens 610), og krabbe holdes ikke mot meldt fangst. Selskapsverdien kan skrives opp til taket (rundt 30 millioner over det ekte for en liten båt) uten merke. Prisene på mottakene og spill fra før HS5b er tatt i steg 159 («Juksesjekken, det som deles»); et sammendrag uten de nye feltene sjekkes fortsatt ikke for kroner.

## Juksesjekken, det som deles (steg 159, 29.–30.11.2026)

Jonas' valg 29.11.2026 etter steg 158 («Etterpå starter vi å se på alt dette»). Migreringen: `supabase/migrations/20261130120000_cheat_shared.sql`. Funksjonene er skrevet slik `pg_get_functiondef` gir dem fra databasen, med de få linjene endret.

- **«Taket følger båten nå»** (`land_capp`, `landings.kgc`):
  - Taket for en landingsrad er to ganger lasterommet til kontoens største båt (to ganger dekker verftets største utvidelse, 1,7, og karene), aldri under 10 tonn i åpen gruppe og 60 tonn ellers (`land_cap`), og aldri over 2 500 tonn. En havbåt som lander 400 tonn av én art, står med 400 tonn.
  - **Båtene er typene i lagringens sammendrag når det kan leses** (`cheat_sum_ok`: sammendraget sjekken av kronene står på, der en båt som kommer til, teller listeprisen). Typen spillet melder med posisjonen (`presence`, et fritt ord) og et sammendrag fra før HS5b løfter ingenting.
  - Kiloene som teller, lagres med raden (`kgc`). `kg` er som før (høyst 100 tonn) og er det prisene og kvoten leser. Kronene på raden er andelen for `kgc`, som i steg 158.
  - `top_list`, totalen (`player_tot`) og `guest_merge` (totalen regnet om når en gjest blir konto) leser `kgc` der raden har den; en rad fra før telles som før.
  - Bøtta for landingene (`cheat_land`) får kiloene lista teller, aldri mindre enn før, så en rad ikke kan telle mer på lista enn i sjekken.
  - En rad der kiloene ikke er et tall (`NaN`, `Infinity`), tas ikke med. Før ble den lagret som 100 tonn.
  - **Ukekortet (`world_top`), bygdekampen (`bygde_top`), sesonglistene (`ev_top`) og ukas push teller fortsatt høyst 60 tonn av en rad** (10 i åpen gruppe).
  - I produksjon 29.11.2026: to kontoer får høyere tak framover (21-meterne, 110 tonn), 73 får over 10 tonn i åpen gruppe, og ingen lagret rad får nye tall.
- **«Merkede kontoer ute av prisene»** (`world_get`): med bryteren på teller ikke landingene til en konto med åpent merke i prisene andre ser på et mottak (`mkt`), og ikke fangsten i cellene de ser (`cells`), slik kiloene alt ikke teller i kvoten for åpen gruppe og i listene. Kontoen selv ser det den så (egne landinger har aldri vært i eget svar). De merkede kontoene hentes én gang per kall som en liste; første utgave spurte per rad, og kontrollen målte den til 700–1 000 ms ved 32 000 landinger i døgnet.
- **«Ute av listene til oppdatert, fra 6.12»** (`cheat_old_from`, merkeslaget `old`):
  - Fra 6. desember 2026 gir en lagring med et sammendrag uten de nye feltene (med kasse, men uten konti, lån og båttyper) kontoen et åpent merke av slaget `old`. Med bryteren på er den ute av listene for andre og ser seg selv som før.
  - Første lagring som kan leses, tar merket bort. Flere slike lagringer gir ett merke. To enheter der den ene er gammel: merket følger siste lagring.
  - **Bare listene:** kiloene teller som før i fiskarlagets mål (`lag_get`, `cheat_out_world`), summen for åpen gruppe (`world_agg_get`) og prisene og cellene (`world_get`), så en ærlig spiller på et spill som ikke er oppdatert, koster ikke de andre noe. Kappløpets tavle og «Ukas beste fisker» er lister og holder kontoen ute.
  - Admin varsles ikke (`cheat_alert`), og tallet «Kontoer med merke» er uten slaget (`admin_cheat_list`). Fanen Juks viser raden som «Utdatert spill», uten knapper.
  - En konto som ikke har lagret siden før datoen, berøres ikke. Spillets adminkonto får ikke merket.
  - **Kan ramme et oppdatert spill:** `saveSum` (`ui/10f-cloud.js`) sender sammendraget uten de nye feltene hvis `saveWorth` feiler. Lite sannsynlig (tallene rundes, og flåten er aldri tom), men kontoen er da ute av listene uten at noen varsles, til en lagring har feltene igjen.
- **Testene:** `tests/sqltest.py` («the cap of a row follows the vessel», «a marked account out of the prices and the cells», «a game from before HS5b»), røde hver for sin grunn uten fila (`SQL_SHARED=0`) og grønne med; `admintest` for teksten i fanen Juks.
- **Den uavhengige kontrollen** (29.11.2026) fant at `guest_merge` regnet totalen om med det gamle taket (400 tonn ble 60 tonn med kronene for 400), at taket stolte på typen fra `pos_put` mens bøtta fikk høyst 100 tonn per rad (120 000 tonn og 4,8 milliarder på lista uten merke), at `NaN` ga fullt tak, at merket `old` også tok kontoen ut av fiskarlaget, åpen gruppes sum og prisene, og at `world_get` ble treg med mange rader. Alt er rettet og står i testen.
- **Det dette ikke gjør:** typene i sammendraget er spillets ord ved en kontos første lagring (en gjest som registrerer seg sent, kan ha en ekte flåte), så en ny konto kan melde en havbåt og få hennes tak; bøtta fanger da kiloene som før. Arten på en rad er fortsatt spillets ord (steg 160).

## 4.24 Fartstid og «Mens du var borte» (07.10.2026)

Jonas' avgjørelser står i `docs/engasjement.md`, arbeidslista punkt 1. Dette er del 1 av 4.

- **Fartstid** (`core/09e-fartstid.js`, `S.fs = {p, rest, away}`):
  - Den går fra 0 til 40 år, uten rangnavn. Årene er nivået (RANK1, under): de setter taket for ferdighetene dine, og kassekreditten (5 år), lærlingen (10 år), turoppdragene og merkene leser dem.
  - Poengene til år N er `fsNeed(N) = 1 000 000 · (N/40)^2,8`: 33 til første år, 20 617 til tiende, 143 587 til tjuende og 1 000 000 til førtiende. Etter 40 koster hvert år like mye som det førtiende, og det vises som stjerner.
  - `fsOf(p)` gir år, døgn (0–364) og andelen av året. `fsText` lager «12 år fartstid», eller «12 år og 143 døgn fartstid».
  - Om bord tjenes 80 poeng per spilltime til sjøs (`fsMinute` i `step`) og 3·√kr per levering (`fsLand` i `sell`). Fangst tatt med haill teller.
  - Mens du er borte (`FS_AWAY`, mens borte-tida spilles i `catchUp`), og når et mannskap leverer uten deg, teller det en firedel («rederierfaring», `S.fs.away`).
  - **Uthvilt:** hver ekte time borte gir 2 spilltimer dobbel fartstid til sjøs, høyst 18 (`fsRested`). Hvilen brukes bare opp til sjøs og forsvinner aldri ved å vente.
  - Et lagret spill uten fartstid får den regnet ut fra det som er gjort (`fsSeed`): nautiske mil med deg om bord, antall turer og inntekten.
  - Et nytt år gir en linje i loggen og en toast. Hvert tiende år gir en melding fra Kystposten.
  - Tempoet er kalibrert for omtrent 1000 poeng per ekte spilletime. Det gir år 3 første dag, år 5 første uke, år 10 etter rundt en måned og år 40 etter 2–3 år. Tallene justeres i spilltesting.
- **Visningen:** en brikke under «Neste mål» på telefonen viser år og døgn, uthvilt eller døgn til neste år, med en linje. Et kort øverst i Sjømann-appen forklarer hvordan fartstid tjenes.
- **«Mens du var borte»** (`awayStart`, `awayEnd` og `showAway` i `ui/08-actions.js`):
  - `catchUp` tar et øyeblikksbilde før borte-tida spilles, også når den spilles i bolker (`CATCH_LEFT`).
  - Rapporten viser ett stort tall som teller opp: det som ble levert, eller døgnene med fartstid hvis ingenting ble levert. Fartstidslinja fylles, og ved et nytt år fylles den til enden og starter på nytt. Tre ruter viser levert, beste levering og uthvilt, og under står de seks siste hendelsene. Knappen heter «Til sjøs!».
  - Den viser bare det som er vunnet. Etter et kort fravær (under 5 ekte minutter) uten levering eller nytt år vises den ikke.
- **Test:** `fartstidtest` (kurven, utregningen fra statistikk, om bord, uthvilt, borte, levering, rapporten, kort fravær og telefonen).
- **Nivå, xp og dine egne ferdigheter (RANK1-a, steg 134, 16.11.2026; `docs/planer/rank1.md`, Jonas: A på V1–V4):**
  - **Nivået er årene fartstid, xp er poengene.** Kurven, kildene, uthvilt, firedelen og serverens tak er uendret.
  - **Ferdighetene dine** i `S.fs.sk`: juksa, line, garn, teiner, sloy, is og sort, 1–5 som mannskapets (`FSK` i `core/09e-fartstid.js`). Et nytt spill starter på 1,5 i alle.
  - **Taket** følger nivået: `fsCap(år) = 1,5 + 3,5 · (år/40)^0,6` (1,5 / 2,5 / 3,0 / 3,8 / 4,5 / 5,0 ved 0 / 5 / 10 / 20 / 30 / 40 år). Et nytt år skriver i dekksdagboka hvor høyt ferdighetene nå kan nå.
  - **Veksten:** hvert minutt til sjøs med deg på en stasjon (`S.mySt` i `workMinute`, `fsSkillMinute`) går ferdigheten stasjonen trener (`stationSkill`) en firedel av veien til taket per time (`fsLearn`), en firedel så fort med spillet lukket (`FS_AWAY`). Roret trener ingen av dem. Et helt tall gir én linje i dekksdagboka.
  - **Erfaringen** er taket for nivået (`fsErf`); søket med ekkoloddet leser den når du er om bord (`plan3Reader`, før fast 1,5).
  - **Farten din** på stasjonen er `meEff() · fsSkF(ferdighet)`, der `fsSkF = 1 + 0,07 · (v − 1,5)`, aldri under 1: fersk er som før steget, øverst 1,25 (`workTeam`, `jobRate`, `teamEff`, `jigMeShare`).
  - **Gamle lagringer** får ferdighetene én gang (`fsSkills`): juksa, sløying, ising og redskapet en båt i flåten er rigget for eller den bundne båten eier (krabbesortering med teinene), på taket for årene; resten halvveis. Leveringene (`S.sales`) har artene, ikke redskapet, så de brukes ikke.
  - **Hvilken stasjon du tar:** `stSkill(null)` er 3,2 som før, løftet av ferdigheten over starten (3,2 ved 1,5, 5 ved 5).
  - **Test:** `tests/unit/rank.test.mjs` (taket, starten, veksten, firedelen, dekksdagboka, stasjonen, oppstarten); `plan3.test.mjs` for søket. Kortet med nivået og ferdighetene er RANK1-b, fanen Fartstid i topplista RANK1-c.
- **Del 2: den navnløse båten, registreringen og brukernavnet** (Jonas: «Det gir en følelse av eierskap når man får døpe en navnløs båt selv»):
  - Et nytt spill starter uten båtnavn (`boatUnnamed` i `ui/08-actions.js`): `S.unnamed = true`, og `S.boatName` er registreringsmerket, så alt som viser navnet, viser merket. Merket nevnes ikke for spilleren (Jonas 10.10.2026: «bare la tildeles et nummer, så kan de heller få døpe båten under registreringen»): vinduet «Båten etter far» og veiledningen snakker bare om båten, og `reg`-steget sier at dåpen kommer med registreringen. Navnestripa på skroget tegnes ikke (`view3d.js`). Kortet «Båten etter far» har bare knappen «Ta over båten» (`#obGo`).
  - `boatChristen(navn)` døper båten: navnet males på skroget, det står i loggen, og overtroen får det nye navnet (`loreRename`).
  - **Registreringen** (`ui/10f-cloud.js`): `GUEST_LANDS = 2`. Etter første levering sier et kort at én levering er igjen. Etter den andre, eller ved andre åpning av spillet (`S.opens`, `guestOpenAsk`), kommer brevet fra Fiskeridirektoratet. Det ber om båtens navn (`#regBoat`, bare når båten er navnløs) og et brukernavn (`#regUser`, 3–20 tegn, `NAME_RE`). Brukernavnet er påkrevd (Jonas: «Alle registrerte brukere må ha et brukernavn. Det skal ikke være valgfritt»), og det sjekkes mot `name_free` før registreringen. «Har du konto? Logg inn» krever det ikke. Navnene holdes på enheten (`dsb_names`) til kontoen finnes. Da døper `namesApply` båten og tar brukernavnet med `name_claim`.
  - Uten skyen (artifacten) spør `nameNudge` om båtens navn på samme tidspunkt. Testene (`#notut`) får det bare når de ber om det.
  - **Brukernavnet** (`supabase/migrations/20261007120000_names.sql`):
    - Tabellen `names` har ett navn per spiller, unikt uansett store og små bokstaver. Ingen spiller leser tabellen.
    - `name_claim` gir 'ok', 'taken' eller 'bad'. Gjester kan ikke ta et navn.
    - `name_free` og `name_mine` (med grunnen hvis navnet er tatt bort).
    - Admin-fanen «Brukernavn» (`admin_names`, `admin_name_remove`) tar bort et navn med en grunn som spilleren leser i spillet (`nameCheck`). Navnet sperres for godt i `names_banned`, og et nytt navn er gratis.
  - Kontokortet under Innstillinger har brukernavnet og, mens båten er navnløs, båtens navn. Personvernsiden forklarer brukernavnet.
  - **Tester:**
    - `starttest`: den navnløse starten og dåpen.
    - `guesttest`: kortet etter første levering, og brevet med navnefeltene etter den andre. Et ugyldig brukernavn avvises, og navnene holdes på enheten og tas i bruk på kontoen.
    - `sqltest`: brukernavnene.
    - `tut`: åpningen.
- **Del 3: synlig på sjøen** (Jonas: «Det skal ikke være mulig å skjule båten sin posisjon for andre spillere, det er et krav»):
  - Valget «Vis båten min for andre spillere» er borte, sammen med `worldShowMe` og `pos_off`. `worldTick` (`ui/10h-world.js`) legger alltid ut posisjonen, og en levering har alltid båtnavnet (`wshLand`).
  - `pos_put` tar også fartstiden i poeng (`fs`). En server uten den (404) får posisjonen uten fartstid, og så uten maling (`WORLDP.noFs`, `WORLDP.noLiv`).
  - **Migrasjonen** `supabase/migrations/20261007130000_seen.sql`:
    - `players.guest` merkes i `pos_put` og av en trigger på `landings`. Gjestene fra før merkes etter id-formatet: uuid for Supabase-gjester, `user_` for WorkOS.
    - `pos_near` utelater gjester og gir eierens brukernavn (`user`) og fartstid (`fs`).
    - `world_top` utelater gjester, unntatt spilleren selv, og gir brukernavnet.
    - **Kontrollen av fartstiden:** første melding godtas opp til 65 000 poeng (15 år). Deretter vokser den med høyst 5 000 poeng per ekte time siden forrige melding, og den synker aldri. Spillet beholder sine egne poeng, og serveren tar dem igjen etter hvert.
  - **AIS-kortet** for en spiller (`aisInfo` i `ui/03-map.js`) viser eier og fartstid før båttypen.
  - **Kartet:** spillerne tegnes til slutt, gule og større, med en ring. Navnet vises fra `view.z > 1,5` og kommer først blant navnene. Kartplotteren (`#map.plot`) har egne farger, og minikartplotteren i 3D gjør det samme.
  - Topplista viser brukernavnet under båtnavnet.
  - **Alle kontoer har et brukernavn:** `nameCheck` henter navnet fra serveren (`name_mine`), også når det er tatt på en annen enhet.
    - Har kontoen ikke noe navn, spør `nameAsk`. Det gjelder kontoer fra før brukernavnene, navn som admin har tatt bort, og navn som en annen tok før kontoen var klar.
    - Kortet har ingen «Senere». Det venter til andre dialoger er lukket, og kommer tilbake hvis en annen dialog tar plassen.
    - Bare når serveren ikke kan ta navnet nå (frakoblet, eller før migrasjonen), går spillet videre. Da spør det igjen ved neste åpning.
  - Personvern og vilkår er oppdatert: alle registrerte er synlige, med brukernavn og fartstid, og det kan ikke skrus av. Gjester er bare synlige for seg selv.
  - **Tester:**
    - `cloudtest`: fartstiden går opp, eier og fartstid står på AIS-kortet, serveren uten fartstid, ingen skjuling, og det påkrevde brukernavnet (hentes, spørres om uten vei rundt, tatt bort).
    - `guesttest`: registreringen krever et ledig brukernavn.
    - `sqltest`: gjester skjult på AIS og topplista, eier og fartstid, kontrollen av fartstiden, `pos_off` borte.
- **Neste:** achievements («Første uke på sjøen»), se 4.25.

## Kystmegleren på serveren: båtsalg mellom spillere (B, 07.11.2026)

`supabase/migrations/20261107140000_broker.sql` (B1–B8 i `docs/planer/etter-tonys-test.md`; hele systemet i `handel-og-steder.md`, «B Båtsalg mellom spillere»). Spillet holder kontantene i lagringen, så serveren holder regnskapet for megleren: `broker_ledger` er innboksen (som `grants`), med én rad for hver krone som bindes (bud, kjøp), gis tilbake (overbydd, kjøpt av en annen, avlyst) eller betales ut (solgt, minus 5 %), og for hver båt som overleveres eller kommer tilbake. Spillet henter den med `broker_pending`, bruker hver rad én gang (`mbApply`, ID-ene huskes i `S.mkt.mb.done` også om `broker_done` ikke når fram) og sier `broker_done`. Budene ligger i `bids`, oppføringene i `listings`; `listing_settle` gjør opp hvert minutt (pg_cron `dsb-broker`) og fra `listings_get`, `listing_bid`, `listing_buy` og `broker_pending`. Funksjonene for spillet er bare for `authenticated`, og `broker_who` nekter gjester å handle; tabellene er stengt for alle spillere. `saves_cash_check` regner med meglerens utbetalinger. Ønsket båt går som push (`broker_tell`, taggen `mkt-wish`) til den som har push og ikke har vært i spillet de siste to minuttene, høyst én gang i tolv timer. Migreringen er kjørt 07.11.2026 (Jonas i SQL-editoren, etter at Supabase-verktøyet i økta to ganger spurte om lov uten at spørsmålet nådde ham) og sjekket i databasen. En server uten den svarer 404, og da viser spillet megleren tom (`MBC` slår seg av for økta).

## Kvotemarkedet på serveren (KM2, 08.11.2026)

`supabase/migrations/20261108230000_kvotemarked.sql` (KM2 i `docs/planer/kvotemarkedet.md`; reglene i `kvoter-og-regler.md` 5.5). Hjemler og strukturkvoter går gjennom det samme auksjonshuset som båtene: én tabell med oppføringer, de samme budene med pengene bundet, ett oppgjør (`listing_settle`, pg_cron `dsb-broker`) og én innboks (`broker_ledger`).

- **`listings`** har fått `kind` (`boat` som før, `right`, `struct`), `item` (varen fra `kmPack`, bygd opp på nytt av `km_item`) og `ref_kr` (serverens takst da den ble lagt ut). En kvoteoppføring har ingen `type`, ingen båt og intet verft (`port` er tom, `x` og `y` er `null`): ett nasjonalt marked. `vid` er selgerens egen nøkkel for varen (båtens id for hennes hjemmel, båtens id, `/` og en fast nøkkel for en strukturkvote, eller en nøkkel for en ledig hjemmel) og vises bare for selgeren. En hjemmel kan ikke legges ut mens båten, hjemmelen eller en strukturkvote på den ligger ute, og en båt ikke mens hjemmelen eller en strukturkvote på henne ligger ute (`listing_put` sjekker forstavelsen før `/`).
- **`km_put(vid, item, value, start_kr, buynow, hours, seller_name)`** svarer `{id, until, item}` eller en feil: `bad ref`, `bad item`, `short`, `bad hours`, `bad value` (utenfor båndet 0,3–2,5 ganger taksten fra `quota_ref`), `start`, `buynow`, `too many`, `listed`, `guest`. Budene og «Kjøp nå» er `listing_bid`, `listing_buy` og `listing_cancel` som for båtene (levering tas ikke betalt for kvoter).
- **Innboksen:** nye radtyper `right` og `struct` (`data.item`, `price`, `name`) til kjøperen; selgeren får `paid` (med `vid` og `item`) og `back` som for båtene. Hver rad har `lk`, slaget oppføringen er av (satt av triggeren `broker_ledger_lk`). **`broker_pending(km)`** gir kvoteradene bare når spillet ber om dem (`{km:true}`, KM3), så et spill fra før KM3 (en gammel side i hurtigbufferen) aldri merker en hjemmel det ikke kan bruke som gjort; radene venter til et nytt spill henter dem.
- **`listings_get(x, y, r, kind)`**: `kind` er `boat` (standard; svaret for båtene har de samme feltene som før, pluss `kind`), `right`, `struct` eller `km` (begge). `mine` og `sold` følger slaget, `bids` tar alle slag (pengene er de samme). Solgt for kvoter har `kind`, `id` (hjemmelslengden), `price` og `value`, aldri hvem.
- **Spillets side (KM3, 10.11.2026):** `ui/10t-kvotemarked.js` (`KMC`) har kallene (`listings_get` med `kind` `km`, `km_put`, `listing_bid`, `listing_buy`, `listing_cancel`, `km_wish_set`), og `MBC.sync` i `ui/10s-broker.js` henter innboksen med `{km:true}`. `mbApply` sender radene med `lk` `right` og `struct` til `mbKm` (`core/09k-market.js`). Sidene og reglene: `kvoter-og-regler.md` 5.5, «Kvotemarkedet i Kvote-appen».
- **«Ønsket hjemmel»:** `km_wish` (én per spiller, ved siden av «Ønsket båt» i `broker_wish`) med `km_wish_set(rid, kind, max_kr)`; `km_tell` sender push med taggen `km-wish` til den som har push og ikke har vært i spillet de siste to minuttene, høyst én gang i tolv timer per ønske, og et endret ønske kan varsles med én gang.
- **`admin_km(weeks)`** (bare admin): per uke, slag og hjemmelslengde (typen for en båt) lagt ut, solgt, usolgt, avlyst, medianprisen og medianprisen mot spillets takst (`value`) og mot serverens (`ref_kr`). Aldri hvem.
- Tabellene `quota_ref` og `km_wish` er stengt for spillerne; `km_item`, `km_band`, `km_tell`, `km_num`, `km_year` og triggeren kan ingen spiller kalle. `sqltest` dekker det hele (en båt, en hjemmel og en strukturkvote solgt i samme kjøring, og Kystmeglerens sjekker uendret).
- Migreringen ble kjørt av Jonas i SQL-editoren 08.11.2026 (Supabase-verktøyet i økta spurte om lov, og spørsmålet fikk ikke svar innen 60 sekunder) og sjekket i databasen etterpå: funksjonene, de sju radene i `quota_ref`, kolonnene, triggeren og rettighetene. Den gamle `listings_get(real, real, real)` og `broker_pending()` uten argument er borte, så spillets kall med navngitte argumenter finner de nye.
- **KM5 (12.11.2026, `supabase/migrations/20261112130000_km5.sql`; ikke kjørt ennå, Jonas kjører den på testprosjektet først):** `km_band` holder verdien innenfor 0,3–4,5 ganger 2026-taksten (var 2,5), fordi spillets takst følger enheten for året og kvoteprisen (`kpkAt`, 0,7–1,4): høyeste enhet mot 2026 over 400 frø og 2027–2060 er 3,153, × 1,4 = 4,41. `km_week(wk)` gir Kystposten kvotesalgene i en spilluke (antall per slag og medianen av pris mot verdi, aldri hvem; uka må være denne eller en av de 60 før, ellers `bad week`; bare `authenticated`). `admin_km5(weeks)` gir admin hendelsene per uke (`km_put`, `km_bid`, `km_buy`, `km_quick`, `km_view`, `km_wish`, `km_move`, `km_reg`, `mb_put` etter `lic`), timene til første bud, og kjøpt fra spillere mot registeret per gruppe. `sqltest` dekker alle tre (sett rød uten migreringen).

## 5.25f Sesongene som felles hendelser: Lofotfisket og årshjulet (30.10.2026)

Forslag A2 i `docs/forslag.md`, bestilt av Jonas 30.10.2026 som punkt 7 i rekkefølgen fra `docs/research/oppdrag-gap-analyse.md` («du kan starte arbeidet i ønsket rekkefølge»). Første runde, uten vimpelen og uten admin-redigering.

- **Hendelsene** (`EVENTS` i `core/09c-seasons.js`, like for alle på den felles klokka): Lofotfisket 20.1–10.4 (torsk, Vestfjorden), Finnmarksfisket 25.4–15.6 (torsk, Finnmark), Seisommeren 10.6–31.8 (sei, hele kysten), Krabbehøsten 1.9–30.11 (kongekrabbe, kvoteområdet). **Områdene er Fiskeridirektoratets egne** (rettet 30.10.2026 etter Jonas: «Ingenting skal være svakt eller antatt»): statistikkområdene fra `rules.json` `hom` (Yggdrasil/Statistikområder, NLOD, hentet av `tools/rules/fetch.py`, slått opp med `ruHom(p)` i `03e-rules.js`): 00 Vestfjorden for Lofotfisket, 03 Øst-Finnmark og 04 Vest-Finnmark for Finnmarksfisket, og for krabben kvoteområdets egen linje (`kcQuota`, Nordkapp og østover slik forskriften trekker den). `evDays(e, y)` gir timene fra første til etter siste dag, `evNow(H)` de aktive, `evDayN` dagen, `evIn(e, p)` om et sted ligger i området, `evAt(H, port, arter)` hendelsen en landing faller i (aktiv, mottaket i området, minst én av artene). Enhetstesten `tests/unit/turer.test.mjs` låser områdene med Svolvær, Bodø, Finnsnes, Hammerfest, Vardø, Tromsø og Bergen.
- **Landingen bærer hendelsen** (`wshLand` i `03-simulation.js`: `ev` i raden til `land_put`). Serveren (`supabase/migrations/20261030130000_season_ev.sql`): kolonnen `landings.ev`, `land_put` med `ev` (vasket til `[a-z0-9_]`, høyst 16 tegn; gamle spill sender ingen), og `ev_top(ev, y)`: totalt, antall båter, topp 50 båter (hver landing høyst 60 t, båtnavnet som på topplista), topp 10 mottak, og kallerens plass. Hendelsen stoles på som kiloene (lagringen er spillerens). **Migreringen må Jonas kjøre i SQL Editor**; til da sier Sesong-appen at tavla ikke er å få tak i (`EVTOP.off` ved 404). SQL-en er røyktestet mot databasen med MCP i en transaksjon som ble rullet tilbake (kolonnen lagt til og spørringen kjørt, tomt resultat).
- **Landingen bærer landsdelen** (F3, 31.10.2026): `reg` i raden til `land_put` (`landsdel` i `03e-rules.js`: `nord`, `midt`, `vest`, `sor`), lagret i `landings.reg` (`supabase/migrations/20261030170000_bygde.sql`). `bygde_top(w)` rangerer mottakene per landsdel for uka; kortet og saken står i `haill-pub-og-bonus.md` (Bygdekampen).
- **Tavla** (`evTop` i `ui/10h-world.js`, høyst én henting i minuttet per hendelse; kortet øverst i Sesong-appen fra ei uke før til to uker etter, `ui/06d-season-folk.js`): navn og år, dag n av N, hva som teller, tonn levert av hvor mange båter, din plass, mottaket som leder, og topp 8 båter med mottak. Uten sky: bare ordene.
- **Åpningen** går på VHF første dag (`seasonDay`). **Avslutningen**: dagen etter siste dag legges hendelsen i `S.evPending`; `evCloseTick` (hvert 20. sekund fra `worldStart`) henter tavla og kaller `evClose(e, y, top)` når den har kommet (eller er feilet eller mangler): de tre beste får 15 000, 7 500 og 3 000 kr (`EV_PRIZE`, lik `FEST_PRIZE`, Jonas' valg for skreifestivalen 05.10.2026, bokført som premie), og alle som har levert **tre fulle lastrom av båten de har når hendelsen stenger** (`evBadgeNeed`: 3 × `holdCap`, aldri under 1 000 kg eller over 30 t, så den åpne båten og den store sjarken bes om samme andel av sitt eget arbeid; trebåten 1 050 kg, havsjarken 15 t) får merket «Lofotfisker 2027» i `S.ach.ev[id+år] = {kg, rank, need, badge}`, meldt av Kystposten; uten tavle bare en melding om at hendelsen er over. Hendelsen `ev_close` sendes. Merket vises i Sesong-kortet; **Merker-appen og vimpelen med årstall på båten er ikke laget** (vimpelen trenger en ny nøkkel i `livStr` og tekstur i `view3d`).
- **Ikke laget i denne runden:** NPC-landinger på tavla (den er tom til spillere leverer), daglige saker i Kystposten fra `landings`, redigering i admin (hendelsene er konstanter i klienten og må endres i kode), rorbuenes gjesteliste for hendelsen, vimpelen med årstall. Tallene som er valg (tre lastrom, premiene) har sin regel over og låses av `tests/unit/turer.test.mjs`.
- **Måling:** andel aktive spillere som leverer i hendelsens område i uke 1 og uke 4, og D7/D30 for dem med merke mot uten (`ev_close` har kilo og plass; `landings.ev` gir resten).
- **Testen:** `eventtest` (dagene, boksene, landingsraden, VHF, tavla med falsk sky, avslutningen med premie og merke).

## 5.25e Sesongene som hendelser, og folk på kaia (05.10.2026)

Jonas valgte dem fra lista (nr. 5 og 7).

**Sesongene** (`core/09c-seasons.js`):
- Hver sesong (`SEASON_EV`) begynner på sin egen dag hvert år, i et vindu av noen dager. Dagen er den samme for alle (`seasonDoy`, fra `h2`):
  - Skreien kommer (rundt 20. januar).
  - Høysesong på feltene (rundt 1. mars).
  - Skreien drar (rundt 10. april).
  - Loddetorsk i Finnmark (rundt 25. april).
  - Seisommer (rundt 10. juni).
  - Høsthyse (rundt 5. september).
  - Sild og hval i fjordene (rundt 10. november).
  - Julefiske (15. desember).
- Hver sesong har tre kanaler:
  - Kystradio over VHF: en melding på dagen, fra `seasonDay`, som går hver time. Kystradioen (`radio` i `06-services.js`) vises på skjermen i 15 sekunder og legges aldri i Meldinger (Jonas 21.10.2026: «De fyller innboksen totalt»). Det gjelder værmeldingene kl. 09, 12, 15, 18 og 21, kulingvarselet på VHF og sesongnyhetene. De siste 40 står i `S.radio`, og dekksdagboka henter dagens værmeldinger derfra. Kulingvarsel som SMS («Værvarsel», uten VHF) er fortsatt en melding. Gamle Kystradio-meldinger flyttes fra `S.msgs` til `S.radio` ved oppstart. Det kystradioen sendte mens tiden borte ble spilt inn (`catchUp`, `LANDQ.away`), ble ikke hørt: det står bare i dekksdagboka og kommer ikke på skjermen (11.11.2026, tilbakemelding #119; før kom hver værmelding fra timene borte opp etter hverandre, 15 s hver, når spillet ble åpnet eller vekket).
  - Kystposten (`seasonNews` i `newsForDay`).
  - Praten på puben (`seasonTalk`).
- Regelverkets egne datoer står også i kalenderen (`SEASON_FIXED`). Nyhetene om dem ligger fortsatt i `06-services.js`.
- **Skreifestivalen:** andre helg i mars, fra lørdag 00 til søndag 18.
  - Største torsk som noen av båtene dine lander (`festCatch` i `addCatch`), mot sju skippere fra kysten (`festField`).
  - Premiene er 15 000, 7 500 og 3 000 kr, og resultatet kommer søndag kveld.
  - En drømmeskrei vinner nesten alltid.
- Telefonappen Sesong (`ui/06d-season-folk.js`) viser:
  - sesongen nå
  - festivaltavla fra en uke før til tre dager etter
  - det som kommer
  - en fiskekalender med 7 arter × 12 måneder, laget av `SPECIES[sp].av` (skrei lagt til for torsk)

**Folk på kaia** (`core/09d-folk.js`):
- **Edvard**, som kjente far, hilser i hjemhavna én gang om dagen mellom 08 og 20 (`folkPort` i `step`). Første gang sier han hvem han er. Siden snakker han om:
  - far og været, uten å gjenta seg på fem dager
  - veien til et méd du ikke har funnet (40 % av dagene)
  - storfisken du fikk
- **Mottakssjefen** (et navn per mottak, `folkPlantName`) teller det du lander der (`folkSold` i `sell`).
  - Etter 2, 10 og 30 tonn er du fast leverandør. Mottaket betaler da 1, 2 og 3 % mer på markedsprisen (`folkPf` i `clsPrice`).
  - Minsteprisen endres ikke.
- **Solveig i butikken** teller kjøp med pris (`folkShop`):
  - etter 5 kjøp er kaffen gratis (bare tekst)
  - fra 15 kjøp er sekkeisen 10 % billigere (`folkIce` i `shopIceKr`)
- Telefonappen Folk viser dem, hvor langt det er til neste trinn, og hva Edvard sa sist.

**Oppdrag langs kysten:** mottakene langs kysten er også kunder (`CUSTOMERS`, lagt til i `06b-coastports.js` med de tre artene de tar imot mest av). `custNear` gir bestillinger fra kunder innen 60 km fra hjemhavna eller 40 km fra båten. Med Senja som hjem gjelder Senjas egne kunder som før. Omdømmekortet viser bare kundene i nærheten og dem du har handlet med.

**Usikkert:** prosentene for faste leverandører er et anslag. Mottakene gir ofte bonus eller bedre vilkår til faste leverandører, men tallene er ikke sjekket mot noen avtale. Premiene i festivalen er satt av oss.

## 5.25g Innlastingen og innloggingen (05.10.2026)

- **Bildet nå** (`tools/brand/loader_sjark.py`, fra 08.10.2026): havsjarken (`tools/boats/havsjark35.py`) i blåtimen med styrhuset tent og Senja-tinder bak. Rendret på nytt 03.11.2026 med den reviderte havsjarken (Jonas: «bruk den oppdaterte versjonen av båten så den ser mer realistisk ut»), med kameraet litt nærmere så båten synes bedre. Kjøres med `bpy 4.5.4`, som krever Python 3.11 (`python3.11 -m venv` og `pip install bpy==4.5.4 pillow`). `quick` gir en rask prøve på sekunder; et fullt bilde tar noen minutter på fire kjerner. Delingsbildets fotohalvdel (`tools/brand/og-photo.jpg`) er klippet fra det liggende bildet.
- **Det første bildet** (`tools/brand/loader.py`, beholdt):
  - Fars naust på pålekaia i blåtimen, laget av de samme modellene som i spillet (`tools/harbour/naust.py` og `tools/boats/snekke23.py`).
  - Lampa over loftsdøra og vinduene lyser varmt, og trebåten ligger fortøyd med to tau.
  - Bak står Senja-tinder med snø i skyggeleggeren: høyt og ikke for bratt, brutt opp av støy. Fjellene er laget av ridged-støy.
  - I det åpne partiet til venstre står en blek fjellrekke i det siste lyset. Noen naboer har lys i vinduene langs stranda, og det er stjerner høyt oppe.
  - Det er to bilder:
    - Liggende: 1600 × 1000, med naustet i midten.
    - Stående: 960 × 1600, med naustet litt over midten, slik at innloggingskortet ligger over sjøen.
  - Bildene er WebP med kvalitet 84 (54 og 49 KB). De legges i siden som CSS (`.dsb-bg` i `src/index.html`), og `@media (orientation:portrait)` velger det stående.
  - `python3 tools/brand/loader.py quick` gir en rask prøve. `land` eller `port` renderer bare det ene bildet, på rundt to minutter.
- **Innlastingen** (`#loader`):
  - Bildet er mørkere øverst og nederst.
  - Øverst står «Kystfiske langs norskekysten» i sperrede versaler mellom to streker, og under den logoen i hvitt (Jonas 03.11.2026, se «Logoen» under). Navnet var satt i Source Serif 4 før det.
  - Nederst løper en tynn lysstripe, med «Laster kysten …» under.
  - `.gone` toner den ut og skjuler den etterpå (`visibility`), og da stopper stripa.
  - **Ingenting legger seg oppå den** (Jonas 02.11.2026: «Ingenting skal komme opp på skjermen mens spillet står å laster»). `<body>` har klassen `booting` til `loaderGone()` (`ui/02-format-state.js`) tar bort lasteskjermen; alle tre stedene som gjør det (3D er oppe, 3D feilet, `bootFail`) går gjennom den.
    - Så lenge `booting` står, skjuler `styles.css` dialogen (`#modal`, for eksempel «Båten etter far» og «Mens du var borte»), meldingslinja, tipsene, telefonen, dagboka og de andre overleggene med `visibility`, så de bygges og får knappene sine som før, bare usynlig.
    - `toast()` legger meldingene i kø (høyst 12) i stedet for å vise dem. `loaderGone()` spiller dem i rekkefølge etter uttoningen, hver i høyst 6 s før den neste; «Laster 3D-terreng …» droppes.
    - Brevet fra far (`#letter`), startstedet (`#startPick`) og innloggingen (`#cloudGate`) skjules ikke: de er egne steg, og 3D-en venter på de to første (`go3d` i `ui/11-boot.js`).
- **Innloggingen** (`cloudGateShow` i `ui/10f-cloud.js`):
  - Den har samme bilde og tittel.
  - Teksten og knappene står i et halvgjennomsiktig kort med uskarp bakgrunn. På telefon og nettbrett ligger kortet nederst. På brede skjermer (minst 900 × 600, liggende) står det til venstre, så naustet synes.
  - Klassene ligger i `styles.css` (`.cg-card`, `.cg-btn`), ikke inline.
- **Logoen** (Jonas 03.11.2026: «Bruk logoen slik den er nå, så kan vi eventuelt endre den senere»):
  - Ankeret der «DET», «STORE» og «BLÅ» danner ankeret, tegnet av Jonas. Den ligger i `src/brand/logo.svg` som én sti med `fill="currentColor"`, sporet fra bildet hans med potrace. Fargen kommer fra CSS-ens `color`, så samme fil er hvit på mørkt og marineblå på lyst.
  - Den står i innlastingen (`@include` i `src/index.html`), i innloggingen (`DSB_LOGO` i `ui/01-i18n.js`, `@text`), på bildet for Ukas fangst (`ukeLogo` i `ui/05i-ukas.js`, lastet når kortet åpnes) og øverst på de juridiske sidene (`<!--@logo-->`, satt inn av `build.mjs`). Høyden følger skjermen (`.ld-t svg` i `styles.css`), lavere i liggende format så båten i bildet synes.
  - App-ikonene, `favicon.svg` og delingsbildet (`og-image.jpg`) lages av `node tools/brand/logo-assets.mjs`: hvitt anker på logoens marineblå (`#16314c`). Det maskerbare ikonet har ankeret innenfor den trygge sirkelen. Delingsbildet har sjarken fra det gamle bildet til høyre (`tools/brand/og-photo.jpg`). `tools/brand/logo.py` (Blender-sjarken) lager ikke ikonene lenger.
  - Byttes logoen, erstattes `src/brand/logo.svg`, og `logo-assets.mjs` kjøres på nytt.
  - Hele UI-et skal redesignes før lansering (Jonas 03.11.2026). Fargene og skriftene i spillet er derfor ikke endret her.
- **Ikke gjort ennå:** innlastingsteksten er alltid norsk. Spillets språk er ikke lest inn ennå når den vises.

## 5.25h Push-varsler (05.10.2026)

- **Hvorfor de planlegges i spillet:** spillet kjører i nettleseren, så serveren vet ikke hva som skjer i det.
  - Når appen går i bakgrunnen (`visibilitychange` til `hidden`, og `pagehide`), regner `pushItems()` i `ui/10g-push.js` ut hva som skjer mens den er borte.
  - Den felles klokka går videre med `GAME_RATE` (6 spillminutter per minutt) når spillet er lukket. Spilltid T blir derfor `nå + (T − S.t) / 6` minutter. Planen ser 40 ekte timer fram (`PUSH_AHEAD`).
  - `push_plan` legger planen ut på serveren og erstatter den forrige.
  - Tilbake i appen tømmes planen, så ingenting kommer mens du spiller.
- **Det som varsles** (05.10.2026; Jonas: «Varselet må ha betydning», «Vi skal sende 4 pushvarsel i døgnet. kjør på med alle forslagene»). Hver type hører til en gruppe spilleren kan slå av på kontokortet (`S.settings.pushCat`), og har en tid den slutter å bety noe (`exp`):
  - *Fangst og båter:*
    - Redskap som har stått lenge nok: line 10 t, garn 20 t, teiner 40 t (`PUSH_SOAK`, etter `soakHour` i `core/10-gear.js`).
    - Fisk i lasterommet som snart går ned et kvalitetstrinn, to spilltimer før. Fallet regnes som i `vesselStep` (`keepHours`, fasene i is og temperaturen på dekk; fryst fisk aldri). Ikke når båten er på vei inn, for det dekker neste punkt.
    - En båt på rute når den er framme i havna med fisk, regnet som ETA i ruta. Uten fisk kommer det ikke.
  - *Verftet:* verftsjobbene på en båt er ferdige (`YARD_KINDS`).
  - *Kvoter:* Fiskeridirektoratet varsler stopp i åpen gruppe. Året regnes videre dag for dag på en kopi av `S.qy` (`qyStep`), med det som er igjen av kvoten (`codRoom`).
  - *Topplista* (serveren selv): når en annen spillers levering tar dem forbi deg i gruppa denne spilluka (`push_passed` i `land_put`, høyst én i døgnet), og ukeresultatet når spilluka er over (`push_week`, hver time i pg_cron, «Norges beste båt!» for nummer 1). Bare når spilleren ikke er i spillet (presence de siste to minuttene) og har topplista på (`push_prefs`).
  - *Sesonger:* sesongnyhetene kl. 07 den dagen de kommer, fra Kystradio, og skreifestivalen dagen før.
  - Høyst 24 i planen.
- **På for nye spillere** (05.10.2026; Jonas: «jeg ønsker at varsler skal være på by default for nye brukere»). Ingen side kan sende varsler før spilleren har sagt ja til nettleserens egen spørsmål, og på iPhone kan spørsmålet bare komme fra et trykk. Derfor:
  - Har nettleseren allerede gitt lov, slår spillet dem på av seg selv (`pushAuto`).
  - Ellers spør det med et eget vindu når «Første tur» er ferdig og etter en levering (`pushAsk`), høyst tre ganger og med minst et døgn mellom (`S.settings.pushAsk`).
  - Det spør aldri igjen når spilleren har sagt nei i nettleseren eller slått varslene av i Innstillinger (`S.settings.push` = false).
  - «Slå på varsler» spør nettleseren før noe annet venter (`pushOn`), så trykket fortsatt gjelder.
- **Reglene på serveren** (`supabase/migrations/20261006030000_push_rules.sql`, `push_claim`): høyst fire meldinger per spiller i døgnet. Det som forfaller samtidig, blir én melding med en linje per varsel. Ingenting går mellom 22 og 08 norsk tid. Det som har gått ut på dato, droppes usendt. `push_plan` erstatter bare spillets egne (`kind` = `plan`), ikke serverens (`srv`). `dsb.clock` lar testene sette klokka.
- **Serveren** (`supabase/migrations/20261005120000_push.sql`):
  - `push_subs` og `push_queue` er stengt for spillere.
  - `push_sub` godtar bare nettleserens egne varseltjenester (Google, Mozilla, Microsoft og Apple), så funksjonen poster aldri til en adresse spilleren velger.
  - `push_claim` tar det som er forfalt og merker det sendt i samme operasjon (`for update skip locked`). Bare service-rollen kan kalle den.
  - En slettet spiller tar med seg abonnementene og køen (`on delete cascade`).
- **Sendingen** (`supabase/functions/push-send`):
  - Den bruker `npm:web-push` med VAPID-nøklene som hemmeligheter, som bare Jonas lager.
  - pg_cron kaller den hvert femte minutt.
  - Et abonnement tjenesten melder borte (404 eller 410), slettes. Et som feiler over 50 ganger, slettes også.
  - `GET ?key` gir den offentlige nøkkelen. Uten nøkler viser ikke spillet bryteren.
- **I spillet:**
  - Bryteren «Varsler når appen er lukket» står på kontokortet under Innstillinger. Den vises bare innlogget, i appen og med nøkkelen på plass.
  - Service worker-en (`src/pwa/sw.js`) viser varselet med appens ikon, og et trykk henter appen fram.
  - Personvernerklæringen har et eget avsnitt om varsler.
- **Tester:**
  - `pushtest.py`: ingen bryter uten nøkkel, slå på og av, tidene i planen, og at planen legges ut i bakgrunnen og tømmes i appen.
  - `sqltest.py`: bare varseltjenestene, ingen plan uten abonnement, høyst to døgn, at det forfalte tas én gang, og at alt slettes med kontoen.
- **Status:**
  - Med MCP er bit 1, funksjonen og jobben lagt inn.
  - Bit 2 (med DELETE) og nøklene står igjen for Jonas, se `docs/lansering.md`.
  - På iPhone virker varslene bare når appen er lagt på hjemskjermen.

## Felles verden og tid (beslutninger 01.–02.10.2026)

- **Tiden:** 6× beholdes, også for farten i bildet. Et døgn i spillet er 4 ekte timer. Forslaget om ekte fart i bildet (med ETA i ekte tid og på spillklokka) ble vurdert og droppet: døgnrytmen er viktigere, og store båter som går saktere, oppleves uansett realistisk.
- **Spolingen** (tempo 180×, 1 800× og 10 800×) er et adminverktøy for testing og skal fjernes for spillerne. Den ligger nå i Admin-appen i telefonen, sammen med pause og «+ 100 000 kr».
- **Felles verden når serveren kommer:** samme klokke og dato, samme bestander og samme priser fra mottakene for alle. Konkurransen kommer av at alle er ute etter den samme fisken. Bestandene skal bygge på ekte data og forvaltes realistisk.
- **Ingen VHF og ingen sosiale møteplasser.** I kartplotteren kan du trykke på et AIS-mål innenfor rekkevidden og se hvem det er, hvilken båt og hvilket felt hun ligger på.
- **Spillet krever nett.** PWA-en mellomlagrer filene, men spilles bare med nett.

## 5.49 Venner (Jonas 09.10.2026)

- **Folk-appen er Venner** (id fortsatt `folk`, `ui/10k-friends.js`). Den viser vennekoden din (6 tegn, uten 0/O/1/I), et felt for en annens kode, forespørsler til deg (Godta/Avslå), vennene og forespørslene du har sendt.
- **Hver venn vises med** status («På sjøen nå», «I havn nå», «Fisker nå» eller «Sist sett for …»), nærmeste havn og avstanden fra deg. Knappen «Vis i kartet» åpner kartplotteren der vennen er. «Fjern venn» krever to trykk.
- **Legge til:** med kode, fra AIS-kortet til en spillerbåt i kartet («Legg til som venn», `FRIENDS.chip`), eller ved en spiller i puben («Hvem er her»). Spør to spillere hverandre, blir de venner uten å svare.
- **I kartet:**
  - Venners båter er grønne.
  - En venn med lukket spill står der båten sist lå, med stiplet ring og tiden (`FRIENDS.svg`).
  - Båten kan ikke skjules for venner. Jonas: «Det skal ikke være mulig å slå av posisjon».
- **Skyen:** `supabase/migrations/20261009180000_friends.sql`.
  - Tabellene `friend_codes`, `friends` og `friend_req`. Ingen tabell er åpen.
  - Funksjonene `friend_code`, `friend_ask`, `friend_answer`, `friend_remove` og `friends_get`.
  - Gjester stoppes både av tokenet og av `players.guest`.
  - Høyst 100 venner og 20 forespørsler i timen.
  - Spillerne er bare kjent ved samme hash som i `pos_world`.
  - Uten migreringen (404) sier appen at Venner ikke er klare.
- **Henting:** hvert minutt mens spilleren er logget inn, og med en gang etter en handling. En ny forespørsel gir én melding fra «Venner» (`S.frSeen`).
- **Fast kunde** (bonusen på mottakene og i butikken, `FOLKAPP.page`) står nå nederst i Priser i Salgslaget. Edvard er ikke lenger i appen. Han hilser fortsatt på kaia.
- **Testene:** `friendtest` (med en falsk database) og vennedelen av `sqltest` (på en lokal PostgreSQL).

## 5.51 Delte fangstmerker (Jonas 09.10.2026)

- **Dele:** trykk på et av dine egne fangstmerker i kartet (`SHARE.tap`, `ui/10l-share.js`). Da åpnes et kort med fangsten, tiden og avstanden, og knappene «Del med venner», «Del med fiskarlaget» og «Rute hit».
  - Delingen sender bare tallene (posisjon, kg/t eller kg per line, garn eller teine, ståtid og kvalitet), aldri tekst. Knappen blir «Delt» (`mk.sh`).
  - Trykk på et eget merke la før til et rutepunkt. Nå åpner det kortet, og «Rute hit» gjør det samme.
- **Se andres:**
  - Merker delt med deg (fra en venn, eller fra noen i fiskarlaget i havna di) står i kartet som en rute i fangstens farge, med navnet og fangsten.
  - De står i 4 ekte timer, som er ett spilldøgn ved 6×.
  - Trykk gir avsender og «Rute hit». Første gang et merke kommer, går en linje til Meldinger fra «Venner» eller «Fiskarlaget» (`S.shSeen`).
- **Skyen:** `supabase/migrations/20261009200000_shared_marks.sql`.
  - Tabellen `shared_marks`, som er stengt for spillerne, og funksjonene `mark_share` og `marks_get`.
  - Høyst 5 delinger på 4 timer. Gjester kan ikke dele.
  - Fiskarlag-deling krever medlemskap (`nolag`).
  - Ingen ser sine egne delte merker, og fremmede ser ingenting.
  - Merkene slettes etter ett døgn.
- **Testene:** `sharetest` (med en falsk database) og delte merker i `sqltest`.

## 5.53 Tuting og faste hilsener på sjøen (Jonas 09.10.2026)

- **Tut:** knappen kommer blant båtens knapper (ligger stille og under seiling) når en annen spillers båt er innenfor 1 nm (`HAIL.dockItem`, `ui/10n-hail.js`).
  - Hornet høres her (`SND.horn`), og hos den andre med styrke etter avstanden.
  - Du kan tute på samme båt én gang i minuttet.
  - Tutingen teller i merket «Tutet på andre båter» (1–200).
- **Faste hilsener:** AIS-kortet til en spillerbåt innenfor 5 nm har seks faste hilsener (`HAIL.LINES`). Det er ingen fritekst.
- **Mottak:**
  - Hentes hvert 15. sekund med id etter den siste du har sett (`S.hailId`).
  - Hver hilsen gir en melding: fra «Venner» om avsenderen er en venn, ellers fra «Sjøen».
  - Den vises også som en kort beskjed på skjermen og som tekst over båten i 3D i 10 sekunder (`G3.sayBoat`, som følger båten).
- **Skyen:** `supabase/migrations/20261009240000_hails.sql`.
  - Tabellen `hails`, som er stengt for spillerne, og funksjonene `hail_send` og `hails_get`.
  - Serveren måler avstanden selv mellom posisjoner som er rapportert de siste to minuttene.
  - Høyst 60 i timen. Gjester kan ikke sende.
  - Raden slettes etter ett døgn.
- **Testene:** `hailtest` (med en falsk database) og hilsenene i `sqltest`.

## 5.55 Slep mellom spillere (Jonas 09.10.2026: belønning «Kanskje 25000?»)

- **Den som trenger hjelp** (båten driver, har motorstopp eller står på grunn):
  - Redning-appen har kortet «Spør om slep» (`PTOW.card4phone`, `ui/10o-ptow.js`).
  - Spørsmålet sendes fra stedet der båten ligger (`tow_ask`), og ventetiden vises.
  - Når noen tar det, kommer en melding.
  - Når slepet er festet, får båten status `ptow`. Den ligger 50 m bak hjelperen og fortsetter langs hennes kurs mellom rapportene (`ptowStep`, en gren i `vesselStep`).
  - Når hjelperen fortøyer, legger båten seg i den havna (`dock`). Slepet er gratis.
  - Tar ingen spørsmålet innen 20 ekte minutter, eller kommer ikke den som tok det innen 20 minutter, avlyses det og redningsskøyta tilkalles (`rescue(true)`).
  - Starter motoren igjen av seg selv, avlyses spørsmålet.
- **Hjelperen:**
  - Spørsmål innenfor 30 nm hentes hvert 30. sekund (`tow_open`). De står som røde trekanter «Trenger slep» i kartet, og det kommer én melding per spørsmål.
  - Trykk på trekanten gir kortet med «Hjelp» (`tow_take`), og Autonav går dit.
  - Når båten ligger stille innenfor 150 m, kommer «Ta slep» blant knappene (`tow_hook`). Serveren sjekker selv at båtene er innenfor 200 m.
  - Under slep er farten begrenset til 5,5 kn, og drivstofforbruket er ×1,5, som på sleperturene (`ptowTowing` i `speedCap`/`fuelLph`).
  - Når hjelperen fortøyer i en havn (`PTOW.docked` fra `dock`), er jobben gjort. Spillet betaler 25 000 kr når serveren tillater det: én gang i døgnet for samme spiller, og høyst tre betalte slep i døgnet, så to venner ikke kan tjene på å late som.
  - Merket «Slept andre spillere» har trinnene 1–20.
  - Hjelperen kan «Gi fra seg» slepet. Da åpnes det for andre igjen.
  - **Fra 30.10.2026** står spørsmålene også som kort øverst på tavla i Oppdrag-appen («Nødanrop», `turAskCards` i `ui/05f-turer.js`), med «Hjelp», og det tatte slepet som «Ditt slep» med «Rute dit» og «Gi fra seg». Se `oppdrag-og-kystposten.md`.
- **Skyen:** `supabase/migrations/20261009260000_tows.sql`.
  - Tabellen `tows`, som er stengt for spillerne.
  - Funksjonene `tow_ask`, `tow_open`, `tow_take`, `tow_hook`, `tow_done`, `tow_cancel` og `tow_mine`.
  - Gjester kan verken spørre eller hjelpe.
- **I 3D** (`view3d.js` `drawNPC` og `drawTowLine`):
  - Den andre båten er funnet blant spillerbåtene ved festingen (`pid`, den nærmeste).
  - Hos hjelperen legges den slepte båten 30 m akterut, og tauet går fra hjelperens akterende til den slepte båtens baug. Hos den slepte legges hjelperen 30 m forut, og tauet går fra egen baug til hjelperens akterende.
  - Båtene følger dermed hverandre jevnt, selv om rapportene kommer hvert 15. sekund. Tauet henger litt, som ved slep av NPC-båter.
- **Testene:** `ptowtest` (begge rollene, med en falsk database) og slep i `sqltest`.

## Fiskarlag 2: lagene spillerne stifter selv (FL1, steg 198, 07.12.2026)

Planen: `docs/planer/fiskarlag-2.md`. Jonas 07.12.2026: «det må være synlig og enkelt å starte, feks med en egen app i telefonen på spillet», og «Kjør på». Målt samme dag: 189 av 5 892 aktive var med i havnelaget i puben (3 %), fordelt på 94 lag, og 45 av dem hadde én aktiv.

- **Laget:** et navn og én farge (tolv å velge mellom), for hele kysten. Ingen hjemhavn, vimpel eller logo (Jonas 07.12.2026). Navnet vises som «Fiskarlaget <navn>».
- **Appen «Fiskarlag»** (`lag`, `ui/10x-lag.js`, `LAG2`) står først i gruppa «Verden».
  - **Uten lag:** invitasjonene til deg, «Stift et lag» (navn og farge, gratis, du blir formann) og «Finn et lag» med søk. Lagene som leverer i samme landsdel som deg de siste 14 døgnene, står først, så de med flest i spillet siste uke. Ett trykk på «Bli med» (åpent lag) eller «Søk om plass».
  - **Med lag:** fanene Laget (hvem som er på sjøen og i havn nå, søknadene, invitasjonene, innstillingene) og Medlemmer (vervet, og om medlemmet er i spillet nå eller for hvor mange hele døgn siden; aldri klokkeslettet).
  - Det som er skrevet i navne- og søkefeltene, står igjen når siden tegnes på nytt, og et trykk på en knapp slipper feltet først, så siden viser laget etter stiftingen også på en telefon der feltet beholder fokus.
  - **Gjester** og spillere uten sky får én linje om å registrere seg. En database uten funksjonene (404) gir «ikke klare på serveren ennå».
- **Vervene:** formann (én), styret (inntil tre) og medlemmer.
  - Formannen setter styret, gir vervet videre, tar medlemmer ut og bytter navn. Styret tar inn dem som søker, inviterer, tar ut vanlige medlemmer og endrer farge, språk og hvordan man blir med (åpent, søknad, bare inviterte).
  - **Formannen byttes** når han har vært borte i 14 døgn og en annen ikke har det: den i styret som har vært lengst med, ellers et medlem (`lag2_fix`, kjørt når et medlem henter laget). Han går inn i styret. Det samme skjer når han går ut (`lag2_heir`).
  - Gi fra seg vervet, ta ut et medlem og gå ut av laget krever to trykk innen åtte sekunder.
- **«I spillet»** er det seneste av siste oppstart (`players.last_seen`) og båtens siste rapport (`presence.at`), så et spill som står åpent i ukevis, teller (`lag2_seen`).
- **Størrelsen:** 30 medlemmer som har vært i spillet de siste 30 døgnene (`lag2_n`). En som har vært borte lenger, står «på land», beholder plassen og teller ikke mot de 30. Ingen kastes ut av klokka. Den siste som går ut, legger ned laget, og navnet blir ledig.
- **Navnet** (valg V3 A): 3 til 24 tegn (bokstaver, tall, mellomrom, bindestrek), unikt uten hensyn til store og små bokstaver.
  - Serveren (`lag2_name_bad`) nekter navn med en ekte organisasjon i seg (`fiskarlag`, `fiskebåt`, `-fisklag`, `-salgslag`, `forbund`, `forening`, `kystvakt`, `direktorat`, `havforskning`, `redningsselskap`, `sjømat`, `Norges`, `norsk`), himmelretningene alene («Nord»), navn admin har sperret (`names_banned`) og ord pubpratens filter nekter (`chat_bad`).
  - **Steder nektes på serveren** (`lag2_place`): «Fiskarlaget Vardø» ville lest som et ekte lokallag. Lista har 471 navn og skrives av `tools/lag/steder.py`: kommunene og fylkene til spillets havner (`tools/regions/fylke.json`), stedene til mottakene, verftene og butikkene, og landsdelene og regionene («Norge», «Finnmark», «Sunnmøre», «Lofoten»). Bindestrek teller som mellomrom, og «kommune», «fylke», «og omegn» og lignende til slutt tas bort før sammenligningen. Spillet sjekker de samme ordene og sine egne havner før det spør, så svaret kommer med en gang.
  - Lista dekker ikke hvert stedsnavn i landet (en bygd uten mottak, verft eller butikk står ikke i den). Admin kan gi et lag nytt navn.
- **Synligheten:**
  - Én melding første gang («Kysten har fått fiskarlag …»), én per invitasjon, og én til formannen og styret per søker (`S.lgSeen`).
  - **AIS-kortet** til en spillerbåt viser lagets navn og farge. Den uten lag får «Bli med i laget» eller «Søk om plass i laget»; formannen og styret får «Inviter til laget» på en spiller uten lag (`LAG2.chip`, `lag2_of`, spurt én gang per båt og holdt i fem minutter).
  - **Venner-appen:** «Inviter til laget» på en venn uten lag (`LAG2.frBtn`).
  - **Pubens langbord** og **Sesong-appen** har inngangen til appen over havnelaget.
- **Havnelaget i puben** (`lag_members`, `lag_join`, `lag_get`, tavla) er ikke rørt og går som før til lagets uke kommer (FL4). De som er med der, får et kort i appen. To ting heter fiskarlag i mellomtida; pubens panel kaller det gamle «Laget i havna».
- **Skyen** (`supabase/migrations/20261207200000_lag2.sql`, bare tillegg, «ok» i `tools/ci/migsjekk.py`):
  - Tabellene `lag2`, `lag2_members` og `lag2_req` (søknader og invitasjoner). Ingen er åpne.
  - Funksjonene `lag2_create`, `lag2_find`, `lag2_join`, `lag2_answer`, `lag2_decline`, `lag2_invite`, `lag2_leave`, `lag2_rank`, `lag2_kick`, `lag2_set`, `lag2_get` og `lag2_of`.
  - Gjester og utestengte kan ikke være med, og en utestengt blir verken tatt inn eller invitert.
  - Høyst tre stiftede lag i døgnet, ti søknader og tjue invitasjoner i timen. De telles i `lag2_log`, så å stifte og gå ut, eller invitere og angre, ikke starter tellingen på nytt.
  - Alt som endrer hvem som er med eller vervene, tar lagets lås først (`lag2_lock`), og et lag kan bare ha én formann (indeksen `lag2_formann`): to kall i samme øyeblikk gir ikke 31 medlemmer, fire i styret eller to formenn.
  - Når en konto slettes, går medlemskapet, søknadene og tellingen med, og laget glemmer hvem som stiftet det og hvem som inviterte (`on delete set null`).
  - `lag2_find` leser lagets landsdel fra `lag2.reg`, som `lag2_get` regner på nytt når den er seks timer gammel.
  - Spillerne er bare kjent ved samme hash som i `pos_world`.
- **Henting:** `lag2_get` når appen åpnes og annethvert minutt mens den er åpen, ellers hvert tiende minutt. `lag2_find` høyst annethvert minutt. En side som ikke har spillet (en annen enhet styrer), henter ingenting.
- **Admin** (fanen «Fiskarlag», `admin_lag2`, `admin_lag2_name`): lagene med formann og antall, nytt navn til et lag, og tallene planen leser: andelen registrerte i et lag, lag med fem eller flere i spillet siste uke, og tilbake dag 7 og dag 30 for dem i lag mot resten. Tallene viser forskjellen, ikke årsaken: den som er i et lag i dag, telles som «i lag» uansett når hun ble med.
- **Hendelsene:** `lag2_create`, `lag2_join` (med `how`: `find`, `inv` eller `ais`), `lag2_ask`, `lag2_take`, `lag2_invite`, `lag2_leave`.
- **Den uavhengige kontrollen** (07.12.2026) fant at siden kunne bli stående på «Stift et lag» etter stiftingen når navnefeltet hadde fokus, at «Norge», «Finnmark» og «Sunnmøre» slapp gjennom og at steder bare ble sjekket i spillet, at takene kunne omgås ved å slette radene de telte, at to samtidige kall kunne gi 31 medlemmer eller to formenn, at utestengte ble ujevnt håndtert, at stifterens id sto igjen etter kontosletting, at medlemmene fikk «sist i spillet» på sekundet, og at knapper var 44 og 36 px. Alt er rettet og står i testene.
- **Åpent for Jonas:** personvernerklæringen (`src/legal/personvern.html`) nevner ikke at medlemmene i et lag ser hverandres spillernavn, båtnavn og omtrent når de sist var i spillet (heller ikke Venner). Teksten er hans.
- **Testene:** `sqltest` (seks sjekker merket «fiskarlag 2», de fire første sett røde med `SQL_LAG2=0`) og `lag2test` (22 sjekker med en falsk database, skjermbilder `lag2-*.png` i 800×1280 og 1280×800, trykkflatene målt til minst 48 px på alle sidene og på AIS-kortet, stifting og innmelding trykket i begge formater; de nye sjekkene sett røde mot bygget fra før rettingene).

## Fiskarlag 2: lagets kanal og laget i kartet (FL2, steg 199, 07.12.2026)

Jonas 07.12.2026 (V2): «Fritekst på opp til 420 tegn. Trenger ikke moderering.» Spurt om hva det betyr for det automatiske vernet: «Behold det automatiske vernet».

- **Kanalen** (`supabase/migrations/20261208000000_lag2_kanal.sql`, tabellen `lag2_chat`): fritekst på inntil 420 tegn mellom medlemmene i ett lag. Pubens `chat_lines` har et tak på 140 tegn som ikke kan endres i et automatisk spor, så kanalen har sin egen tabell. Linjene kan leses i sju døgn og slettes etter tretti av en daglig jobb (`dsb-lag2-chat`, som pubens), også når ingen skriver.
- **Vernet er pubens, og ingen leser:** `lag2_chat_send` bruker `chat_bad` (ordlista, lenker, e-post, telefonnumre, brukernavn og apper), samme takt (to sekunder mellom linjene, tolv i minuttet, 120 i timen, ikke samme linje to ganger), og den som er dempet (`chat_mutes`) eller utestengt, kan ikke skrive. Gjester og kontoer uten spillernavn skriver ikke.
- **Melding og blokkering:** ⚑ på en linje, og på dagens beskjed, åpner fire grunner og «Blokker» (to trykk). To medlemmer som melder en linje, skjuler den for alle (`lag2_chat_report`); meldingene ligger i pubens `chat_reports` (180 dager, med hvem som meldte) med negativ linje-id og rommet `lag:<id>`. Blokkeringen er pubens egen liste (`pub_block`): den som er blokkert, synes verken i puben eller i kanalen, og «Opphev» står nederst i kanalen.
- **Dagens beskjed** (`kind` 1): formannen og styret kan sende en linje som dagens beskjed. Den nyeste fra siste døgn står øverst i kanalen.
- **Lesingen** (`lag2_chat_get(p_after)`): linjene etter den siste klienten har, de åtti nyeste, og id-ene som er borte siden (skjult, eller fra en som er dempet, utestengt eller blokkert), så de tas bort hos den som har dem. Bare for medlemmer, og bare linjene fra medlemmet ble med: den som går inn i et åpent lag, leser ikke det som ble skrevet før (kontrollen 07.12.2026). Den som går ut av laget, leser ikke mer. Hva som er borte, regnes per skriver i vinduet, ikke per linje.
- **Appen** (`ui/10x-lag.js`, fanen «Kanal»): dagens beskjed øverst (og ikke en gang til blant linjene), linjene med hvem og når, et felt på 420 tegn, og fem ferdige linjer med ett trykk. Fanen åpner ved den nyeste linja og feltet. Lista tegnes om alene når det kommer linjer, så det som skrives, står. Sendetasten på telefonens tastatur sender. Kanalen følger laget: et annet lag i samme økt begynner fra ingenting.
- **Henting og belastning:** kanalen hentes hvert tolvte sekund mens fanen er åpen og siden synes (`document.hidden`), og ellers ikke; en side ingen ser på, leser heller ingenting. Tallet på ulest (`lag2_chat_n`, høyst 99) kommer når laget hentes (annethvert minutt med appen åpen, hvert tiende ellers), og står på appens flis og på fanen. Hvor langt spilleren har lest, ligger i lagringen (`S.lgChat`). Ingen push. Per spiller i timen: rundt 330 kall med fanen åpen, 60 med appen åpen på en annen fane, 12 med appen lukket. **Målt** (lokal PostgreSQL 16, tretti medlemmer og 400 linjer, 07.12.2026): 6 ms for en henting uten noe nytt, 7–9 ms for den første, 6 ms for ulest-tallet. Kallene står i `RPC_BG` (`ui/10f-cloud.js`), så de trekker seg tilbake når databasen henger. Blir kanalen tung, kan den legges på reléet (`tools/server/rt/`).
- **Kartet** (`ui/03-map.js`): en båt fra spillerens eget lag har en tykk ring i lagets farge utenfor den vanlige ringen (`LAG2.is`, `LAG2.col`), med en mørk kant under på lyst kart og en lys kant på den mørke plotteren, så også de mørke lagfargene synes. Medlemmer med lukket spill tegnes ikke (venter på Jonas, se planen).
- **Admin** (fanen «Fiskarlag», `admin_lag2_chat`, `admin_lag2_chat_hide`, `admin_lag2_chat_tall`): linjene som er meldt, med «Skjul» og «Vis igjen» (som også merker meldingene som sett), og tallene planen leser: linjer siste døgn og sju døgn, lag med prat siste døgn, meldinger per 1 000 linjer. Under «Pubpraten» står lagenes meldinger med status «Lagkanal», og derfra dempes den som skrev.
- **Personvernet:** fritekst er personopplysninger. Avsnittet i `src/legal/personvern.html` er Jonas' (juss); forslaget står i `docs/spill-dette/199.md`.
- **Ikke i steget:** delte fangstmerker til laget og slepropet «Fra laget» er flyttet til FL7.
- **Står som det er:** den som skrev en linje, kan ikke ta den bort selv. En linje sendt akkurat idet nettet faller ut, kan bli sendt to ganger om spilleren prøver igjen etter mer enn ett minutt.
- **Testene:** `sqltest` (åtte sjekker «fiskarlag 2 kanalen»: bare medlemmer leser og bare fra de ble med, filteret, 420 tegn, takten, dagens beskjed, to meldinger skjuler, blokkering, admin, puben som før) og `lag2kanal` (16 sjekker med en falsk database: ulest-tallet, sending, avslag, henting hvert tolvte sekund uten å røre feltet, en skjult side henter ikke, melding også av dagens beskjed, blokkering med to trykk og opphev, ringen i kartet; skjermbilder `lag2-kanal-*.png` og `lag2-kart-*.png`).

## Fiskarlag 2: avtalene med mottakene (FL3, steg 200, 07.12.2026)

Jonas 07.12.2026: avtalene skal ligge «i fiskar-appen eller hos de forskjellige fiskemottakene, fordi mange fiskere ikke er i hjemmehavna», og «det viktige er at å delta i et aktivt og bra fiskarlag kan være lønnsomt om alle drar i samme retning … og at suksessen blir synlig». Valgene: V5 formannen og styret tegner (anbefalingen), V6 4, 7 og 10 % (Jonas).

- **Avtalen:** én art til ett mottak innen uka er omme, i én av tre størrelser. Laget kan ha inntil tre i uka, hvor som helst på kysten. En tegnet avtale står uka ut.
- **Uka** er en ekte uke, mandag 06:00 til søndag 20:00 norsk tid (`lag2_w`, `lag2_w_from`, `lag2_w_to`). Det som leveres fra søndag 20:00 til mandag 06:00, går ikke på noen avtale.
- **Størrelsene og tillegget** (`LAG_AVT` i `core/09r-lag.js`; serveren har samme tabell i `lag2_avt_kg` og `lag2_avt_pct`, og `tests/unit/lag.test.mjs` leser migreringen og holder de to sammen):
  - Torsk: 3, 10 og 30 tonn, med 4, 7 og 10 % tillegg.
  - Andre arter etter prisen: sei, lyr, uer, makrell og taskekrabbe dobbelt så mange kilo, hyse 1,5, lange og brosme 2,5, breiflabb likt, kveite halvparten, sjøkreps 0,2, kongekrabbe og hummer 0,1.
  - **Målt først** (produksjonen, siste sju døgn, 07.12.2026): 834 spillere med landinger; i median leverte en spiller 1,2 tonn i uka og 0,7 tonn til sitt beste mottak med én art (p90 11,5 tonn). Planens 10, 30 og 80 tonn var derfor for store.
- **Tilbudene** (`lagTilbud`): hvert mottak tilbyr hver uke inntil to arter, trukket blant de tre mottaket tar imot mest av (`mk.sp` ordnet etter `kg`, eller torsk, hyse og sei der spillet ikke har en slik liste), som er i sesong (`av` 0,7 eller mer) i **alle** spillets måneder uka går over (en ekte uke er 42 spilldøgn, `lagMonths`), og som har en størrelse i tabellen. Registerets «krabbe» er taskekrabbe og «kongekrabbe» er spillets `krabbe` (`lagRegSp`). Trekningen følger uka og mottaket, så alle ser det samme, og et mottak skifter fra uke til uke. Serveren kjenner ikke sesongene eller hva mottaket tar imot: den sjekker at arten og størrelsen finnes i tabellen, og teller landingene. En avtale tegnet utenom appens tilbud (et kall rett mot databasen) gir derfor ikke mer enn tabellen gir, bare en art mottaket ikke tilbød.
- **Hvem som tegner:** formannen og styret, med to trykk (`lag2_avtale_sign`; siden sier før trykket at avtalen står uka ut). Et medlem kan ønske seg én størrelse med ett trykk, og styret ser hvor mange som ønsker hva (`lag2_avtale_wish`). Har laget ingen avtale 24 timer inn i uka, får det selv den mellomste hos mottaket og for arten medlemmene leverte mest av uka før (`lag2_avtale_auto`, når et medlem neste gang ser på avtalene; ikke etter søndag 20:00, og ikke for et lag stiftet det siste døgnet).
- **Fyllingen** (`lag2_avtale_sum`, `lag2_avtale_tick`): det medlemmene leverer av arten til mottaket i uka, fra de ble med i laget, lest fra `landings` med kiloene topplistene teller (`kgc`, ellers høyst 60 tonn per landing). Merkede kontoer teller ikke (`cheat_out_world`). Avtalen er fylt når kiloene er levert **og minst tre medlemmer har levert sin del**: 5 % av avtalen, høyst 500 kg (`lag2_avt_min`, `lagAvtMin`), så en tredje med ett kilo ikke teller. En avtale som er sett fylt, står fylt (`hit_at`), også om et medlem går ut med kiloene sine.
- **Tillegget:** fylt: hele prosenten av verdien hvert medlem leverte på avtalen (`landings.kr`), **bare for kiloene som fylte den**: landingene telles i den rekkefølgen de kom, til avtalen er full, og det som leveres etter det, gir ikke mer. Minst 60 % fylt og tre med sin del: halve prosenten. Mindre: ingenting, og ingenting er tapt. Når uka er omme, låses resultatet (`done_kg`, `done_n`) og hvert medlems kroner skrives ned (`lag2_pay`). De er hennes uten tidsfrist, også etter at hun har gått ut av laget og etter at laget er borte (ingen straff for fravær); går hun ut etter at uka er omme, men før noen har sett på avtalene, skrives hennes ned først (`lag2_avtale_close` i `lag2_leave` og `lag2_kick`). Den som går ut midt i uka, tar kiloene sine med seg ut av avtalen og får ikke tillegg for den uka.
- **Hentingen i to steg:** `lag2_avtale_claim` svarer med kronene, og svarer det samme til spillet har sagt at de er bokført (`lag2_avtale_done`). Spillet bokfører én gang («Tillegg fra fiskarlagets avtale»), husker det i lagringen (`S.lgPaid`) og lagrer til skyen før det sier fra; når beskjeden ikke kommer fram, sendes den igjen ved neste henting, og et nytt trykk bokfører ingenting. Et svar som blir borte, taper derfor ingenting og dobler ingenting.
- **Sjekken av kronene** (`saves_cheat_check`, hele funksjonen fra `20261205100000_poker_bord.sql` med ett ledd til): tillegg en spiller har til gode, eller har hentet siden forrige lagring (`lgb`), er forklart, og står i merkets data som `lag`.
- **Appen** (`ui/10x-lag.js`, fanen «Avtaler»): tillegg som kan hentes (fanen teller dem), forrige ukes avtaler som ikke ga noe, ukas avtaler med stolpe, hvor mange som har levert sin del og eget tillegg, og tilbudene: mottaket båten ligger ved, mottakene laget har avtale med eller leverer mest til, og de nærmeste, eller søk på mottak, art eller landsdel. «Mottakets tavle» åpner seg under hvert mottak, og «Vis mottaket i kartet» åpner kartet der. Mellom søndag 20:00 og mandag 06:00 kan ingenting tegnes eller ønskes, og siden sier når neste uke åpner. En spiller uten lag ser tillegg hun har til gode fra et lag hun har forlatt, og tavla til mottaket hun ligger ved.
- **Hos mottaket** (`LAG2.dockLine` og `slipLine`, kalt fra `landPage` i `ui/07-guide.js`): leveringssiden sier hvor langt lagets avtale der er kommet, hva du har om bord av arten, og hvem som er ukas leverandør, også for en spiller uten lag. Etter leveringen står det hva som gikk på avtalen. Ingenting av dette på den første turen (`tutOn`), og ingenting om avtalen når uka er lukket. Kartet har ikke noe eget kort for et mottak.
- **Mottakets tavle** (`lag2_mottak_top`): lagene etter det medlemmene har levert der denne uka (alle arter, kiloene topplistene teller), fem øverst, for alle som er logget inn.
- **Kystposten:** en stor avtale som fylles, er en sak med lagets navn på mottakets plass (nyhetstypen `avt`, skrevet av serveren; `pressStory`).
- **Meldinger:** en fylt avtale og et tillegg som kan hentes, sies én gang hver (`S.lgSeen`).
- **Admin** (fanen «Fiskarlag», `admin_lag2_avtale`): uke for uke hvor mange avtaler som er tegnet per størrelse og av seg selv, fylt og halvt fylt, tillegget som er skrevet ned og hvor mye av det som er hentet, og alt som er levert den uka, så tillegget kan holdes mot det.
- **Henting:** `lag2_avtale_get` annethvert minutt mens fanen er åpen, på leveringssiden når tallene er et minutt gamle, ellers hver halve time. `lag2_mottak_top` høyst hvert femte minutt per mottak.
- **Skyen** (`supabase/migrations/20261207230000_lag2_avtale.sql`, bare tillegg): tabellene `lag2_avtale`, `lag2_pay` og `lag2_wish`, indeksen `landings_port_at`, nyhetstypen `avt`, og nye utgaver av `lag2_leave`, `lag2_kick` (samme signatur og svar; de gjør opp avtalene først) og `saves_cheat_check` (ett ledd til).
- **Testene:** `tests/unit/lag.test.mjs` (tabellen og medlemmets del like på begge sider, fylt, 60 %, tre medlemmer, tillegget, krabbene, og tilbudene hos alle mottak i kjernen i tolv måneder og seks uker, i alle fire landsdeler: bare de tre største artene, i sesong hele uka), `sqltest` (ti sjekker «fiskarlag 2 avtaler») og `lag2avt` (17 sjekker med en falsk database: et mottak i Finnmark og ett på Vestlandet; skjermbilder `lag2-avtaler-*.png`, `lag2-tilbud-*.png` og `lag2-levering-*.png` i begge formater).

## Fiskarlag 2: lagets uke og topplista for lag (FL4, steg 201, 07.12.2026)

Planen: `docs/planer/fiskarlag-2.md` (FL4). Uka er den samme som avtalenes (mandag 06:00 til søndag 20:00 norsk tid, `lag2_w`).

- **Poengene** (`LAG_UKE` og `lagPoeng` i `core/09r-lag.js`; serveren har samme regel i `lag2_uke_pts`, og `tests/unit/lag.test.mjs` leser migreringen og holder dem sammen): hvert medlem gir laget 1 poeng for hver prosent av fem fulle lasterom hun leverer i uka, høyst 100, hvor som helst på kysten. Ett fullt lasterom er 20 poeng i en trebåt og i en tråler. Den som ikke har levert, gir 0, så ingen trekker laget ned.
- **Lasterommet** (`lag2_uke_hold`, `lag2_uke_m`): det største lasterommet blant båttypene rederiet har (`saves.summary.types` mot `cheat_vt`, som landingstaket `land_capp`), minst 500 kg. Landingene har ikke båttypen, så det er rederiets største båt som måler, og det er båttypens eget lasterom: det verftet har bygd på, kjenner ikke serveren, så en utvidet båt får litt mer enn 20 poeng for en full last. Lasterommet låses for uka første gang medlemmet telles i den, så en større båt kjøpt midt i uka senker ikke poengene hun alt har gitt (kontrollen 07.12.2026).
- **Kiloene** (`lag2_uke_sum`): det medlemmet har levert i uka fra hun ble med i laget, med kiloene topplistene teller (`kgc`). Gjester er ikke med. En merket konto (`cheat_out_world`) teller ikke i noen sum og står med 0 poeng hos de andre, som en som ikke har levert; selv ser hun sine egne poeng.
- **Målt først** (produksjonen, siste sju døgn, 07.12.2026, bare antall): 838 spillere med landinger; i egne lasterom leverte de 1,0 (nedre kvartil), 1,4 (median) og 5,7 (øvre kvartil), p90 11,5; 226 leverte fem lasterom eller mer. Et vanlig medlem gir rundt 50 poeng.
- **Trinnene** (`lagTrinn`, `lag2_uke_step`): 300, 800 og 1 500 poeng. Tre fullt aktive medlemmer når det første, rundt seksten vanlige det andre, og et fullt lag på tretti det tredje.
- **Premien** (`lagUkeKr`, `lag2_uke_kr`): når uka er omme, får hvert medlem med minst 20 poeng en premie for trinnet laget nådde: det båten hennes tjener på en time (`turCapOf`, oppdragenes kurve), ganger 0,25, 0,5 eller 1 time for trinn 1, 2 og 3, i takt med hennes egne poeng (100 poeng gir hele). For en trebåt med 100 poeng: 2 800, 5 600 og 11 100 kr; rundt 5, 10 og 20 % av det fem lasterom gir. Sammen med avtalenes tillegg holder det seg under 30 % av fisket (balanseregelen i `oppdrag-og-kystposten.md`). Trinn 2 og 3 gir også en gave fra kysten med premien (`achGive`, som merkenes).
- **Oppgjøret** (`lag2_uke_close`, én gang per uke, av den første som spør etter søndag 20:00; også de tre ukene før, om ingen spurte da): alle lag telles i én spørring og låses (`lag2_uke.done_at`), premiene skrives ned i `lag2_pay` (`step` 1–3, én rad per medlem og uke), og det beste laget i hver landsdel som nådde et trinn, blir en sak i Kystposten (`lagu`, på plassen til lagets siste avtale, der et medlem sist var i avisa, eller landsdelens by). Premien hentes i to steg som avtalenes tillegg (`lag2_avtale_claim`, `lag2_avtale_done`), har ingen frist, følger spilleren ut av laget, og sjekken av kronene kjenner den (`lgb` summerer hele `lag2_pay`). Den som går ut etter at uka er omme, får sin skrevet ned først (`lag2_avtale_close` gjør opp uka også, og venter på en annen som holder på). De som bare leser (`lag2_avtale_get`, `lag2_top`), venter ikke på hverandre (`skip locked`), og et oppgjør som feiler, stopper aldri svaret: neste som spør, gjør det. Låsene tas i samme rekkefølge overalt (lagets før ukas).
- **Søndag 20:00 til mandag 06:00:** kortet viser resultatet slik det ble låst (`uke.done`), og sier når neste uke begynner. Det som leveres da, teller ikke i noen uke, som for avtalene.
- **Appen** (`ui/10x-lag.js`): kortet «Lagets uke» øverst på «Laget» (stolpen med de tre trinnene, hva som mangler, egne poeng i lasterom, premien de gir, lagets plass og forrige uke), hvert medlems poeng på «Medlemmer», og fanen «Topplista». En premie som kan hentes, står øverst på «Laget»; avtalenes tillegg står på «Avtaler». Avvik fra planen: uka har ikke egen fane; den står der medlemmet først ser, på «Laget».
- **Topplista for lag** (`lag2_top`, fanen «Topplista»): lagene etter ukas poeng, denne uka eller forrige, hele kysten eller én landsdel, de tretti første og eget lag, med medlemmer som leverte, avtaler fylt og trinn. Lag med like mange poeng deler plass, på lista som på kortet og i AIS-kortet. For alle som er logget inn; en spiller uten lag har samme liste med de samme valgene (de ti første) under «Finn et lag». Bare lagenes navn, ingen spillere. Hele kysten telles om høyst hvert femte minutt (`lag2_uke_all`, av den som spør; de andre leser det som står); eget lag hver gang appen henter.
- **AIS-kortet:** lagets plass denne uka står ved navnet (`lag2_of` har fått `place`).
- **Søndagskortet** (`ui/05i-ukas.js`): én linje med lagets poeng, trinn og plass (`LAG2.ukeLine`).
- **Meldinger:** et trinn laget når, og en premie som kan hentes, sies én gang hver (`S.lgSeen`).
- **Henting:** tallene kommer med avtalene (`lag2_avtale_get` har fått `uke`, og `step` på hver rad i `due`), annethvert minutt mens appen er åpen. Topplista hentes når fanen åpnes, høyst annethvert minutt per utvalg.
- **Admin** (fanen «Fiskarlag», `admin_lag2_uke`): uke for uke lag med poeng, lag per trinn, medlemmer som leverte og som hadde 20 poeng, og premiene skrevet ned og hentet. `admin_lag2_avtale` teller nå bare avtalenes egne tillegg (`step` 0).
- **Skyen** (`supabase/migrations/20261207235000_lag2_uke.sql`, bare tillegg): kolonnen `lag2_pay.step`, tabellene `lag2_uke`, `lag2_uke_w` og `lag2_uke_m`, nyhetstypen `lagu`, og nye utgaver med samme signatur av `lag2_avtale_get`, `lag2_avtale_close`, `lag2_of` og `admin_lag2_avtale`. En klient fra før FL4 viser en ukepremie som et avtaletillegg uten art og mottak (kronene bokføres riktig); FL3 og FL4 slippes sammen.
- **Ytelsen:** tellingen av alle lag er én spørring over medlemmene (et oppslag i `landings` per medlem). Ikke målt med tusen lag: med dagens 838 spillere med landinger i uka er den langt unna grensa, og blir den tung, flyttes oppgjøret til en planlagt jobb (`pg_cron`).
- **Ikke i steget:** lagets rekorder (største fisk per art blant medlemmene) er flyttet til FL5 i planen: rekordene ligger bare i spillerens egen lagring (`S.rec`), og trenger en egen vei til serveren. Havnelagets flate premie i puben er som før.
- **Testene:** `tests/unit/lag.test.mjs` (regelen lik på begge sider, ett lasterom er 20 poeng i hver båttype, trinnene, premien), `sqltest` (åtte sjekker «fiskarlag 2 uka»: poeng og tak, medlem fra innmeldingen, merket konto, oppgjøret én gang, premien i to steg og i kronesjekken, Kystposten, svaret til appen, topplista med delt plass, låst lasterom, lukkede tabeller, admin) og `lag2uke` (16 sjekker med en falsk database, 48 px i begge formater, skjermbilder `lag2-uke-*.png` og `lag2-topp-*.png`).

## Fiskarlag 2: fra full torskekvote til lagets avtaler (FL4b del A, steg 202, 07.12.2026)

Jonas 07.12.2026 (V8 A): «bare det regelverket alt har». Del A lager ingen kvote og skriver ingenting i lagringen.

- **Knappen** (`LAG2.kvBtn`, i `kvFull` og `kvFullLic` i `ui/phone/04-kvote.js`): kortet «Torskekvoten er full» i Kvote-appen har «Lagets avtaler på andre arter» (uten lag: «Fiskarlagenes avtaler på andre arter», som åpner appen med en linje om hva et lag gir). Bare når spilleren er logget inn og fiskarlagene finnes på serveren.
- **Ett trykk** åpner fanen «Avtaler» med torsken nord for 62° N satt til side (`G.other`): lagets avtaler på andre arter, og mottakene som tilbyr andre arter (de ti nærmeste i stedet for fire). Et kort øverst sier hvorfor, og «Vis alle avtaler og tilbud» tar torsken inn igjen. Et søk viser alt. Visningen varer ti minutter eller til en fane velges, så torsken aldri blir skjult etter at grunnen er borte.
- **Merket:** når torskekvoten er full, står «torskekvoten din er full» ved torsk i tilbudene nord for 62° N (`LAG2.codFull`: `codLimitNow` og `quotaState` fra `core/03-simulation.js`, spurt slik kortet selv spør, med samme 25 kg). Sør for 62° N teller torsken på andre tak (Nordsjøen og Skagerrak), så der merkes og skjules den ikke. De andre artenes kvoter merkes ikke: spillet har ingen felles funksjon for «kvote igjen per art».
- **Ikke i del A:** lagets samlede kvoter (hvor mye hvert medlem har igjen) krever at kvotene deles med serveren, og hører til del B sammen med kvotesamarbeidet (§ 31). Del C er hjemler til laget først. Se `docs/planer/start/202.md`.
- **Testene:** `lag2avt` (to nye sjekker: fra kortet til avtalen på sei på to trykk med knappen 48 px i begge formater, torsken på Vestlandet står, søk viser torsken med merket, «Vis alle», ti minutter, og at `S.quota` er uendret; skjermbilder `lag2-kvotekort-*.png` og `lag2-kvote-*.png`), `kvfulltest` og `quotatest` som før. Ikke prøvd av noen test: knappen i lukket gruppes kort (`kvFullLic`, samme linje).

## Fiskarlag 2: kvotesamarbeid mellom medlemmer (FL4b del B, steg 202, 07.12.2026)

Plan og valg: `docs/planer/fiskarlag-2-kvotesamarbeid.md`. Kilden: forskrift om regulering av fisket etter torsk, hyse og sei nord for 62° N i 2026, § 31, lest 07.12.2026 i J-209-2026 (fiskeridir.no; gjeldende fra 27.11.2026, § 31 uendret fra J-187-2026). Jonas 07.12.2026: eieren regnes som påmønstret og får sin del med spillet lukket; § 31 f og § 31 c står som forenklinger; begge kan avslutte når som helst.

- **Hva det er:** et medlem med hjemmelslengde under 11 m tilbyr torskekvoten sin for året til laget (`lag2_coop_offer`), et annet medlem med hjemmelslengde under 11 m tar den (`lag2_coop_take`) og fisker den. Torsk ut over fiskerens egen kvote går på eierens, og eieren får halve verdien (`COOP.share`, `lag2_coop_share`; delingen er spillets antakelse, som med NPC-eieren). Ett samarbeid per konto per kvoteår, som eier eller fisker (to unike indekser og sjekkene i funksjonene). Et tilbud ingen har tatt, kan trekkes og bruker ikke året.
- **Hvem som kan** (`coopWhy` i `core/03d-quota.js`, tekstene i `COOP_WHY`, kilden i `COOP.law`): åpen gruppe og havtillatelser (`open`), hjemmelslengde 11 m og over (`len`), den særlige ordningen (`two`), kjøpt i år (`since`), har alt hatt et samarbeid i år (`have`). `coopOK` (NPC-samarbeidet) spør samme funksjon. Serveren nekter også: `lag2_coop_cap` er `null` for alt annet enn `u7`–`h10`.
- **Lagringen:** den som fisker, har `lic.coop = {y, id, name, crew, srv, kg, used, end}` (`kg` er kiloene som er lånt, fra serveren; etter slutten det som ble fisket). Eieren har `lic.lent = {y, srv, q, used, name, taken, end}`. `licQ` regner kiloene om til kvotefaktor: inn hos den som fisker, ut hos eieren (hele `q` mens det varer, `used` etter slutten). Hyse og sei følger i samme forhold, som NPC-samarbeidet.
- **Det passive fartøyet** (`lentOn`): båten med hjemmelen går ikke ut (`depart` i `core/06-services.js`, med grunnen og kilden i loggen) fra hun tilbyr kvoten til samarbeidet er over. Hjemmelen kan ikke selges eller flyttes i år (`kmWhy`), og båten med den kan ikke legges ut for salg i år (`mbWhy`, `mbQuickWhy`): kiloene som ble fisket på hjemmelen, følger den året ut. For å tilby må fangsten være levert, redskapen tatt inn og driftsplanen av (`coHold`). Eieren kan fiske med en annen båt i flåten.
- **Hvilke kilo, og kronene** (`lag2_coop_tick`): spillet sier med hver landing av torsk i lukket gruppe hvor mange av kiloene som gikk på partnerens kvote (`landings.kgq`, som lukket gruppe ikke brukte før; `wshLand` i `core/03-simulation.js` får dem fra `sell`). Det er de samme kiloene spillet trekker eierens halvdel av: torsken som teller på fartøykvoten ut over fiskerens egen, bare for båten med samarbeidet. Serveren teller dem i rekkefølge fra hun tok tilbudet, i kvoteåret, aldri mer enn landingens torsk og opp til kiloene som er lånt; en landing som kommer inntil en time etter slutten (køen i spillet), teller. Kiloene eieren låner ut, er årets kvote slik spillet sier den, begrenset til to ganger 2026-kvoten for hjemmelslengden, minus torsken hun selv har landet (serverens tall). Hver landing gir én rad i `lag2_coop_ledger` (unik på landingen). Første utgave regnet kiloene på serveren fra all torsken hennes; kontrollen 07.12.2026 fant at det ikke var det spillet trakk av (ferskfiskordningen, en båt til i flåten).
- **Hullet som er lukket:** raden er både eierens del og trekket hos den som fisker. Kronesjekken (`saves_cheat_check`, ny utgave sist i `20261208010000_lag2_coop.sql`) trekker beløpet fra det landingene forklarer hos den som fisker (`coopcut`) og forklarer det hos eieren (`coop`). Verdien er begrenset til det sjekken selv godtar for kiloene, så de to til sammen ikke får forklart mer for en landing enn før, når eierens spill har sagt at raden er bokført. Til da forklarer raden hennes ved hver lagring, som et tillegg som ikke er hentet (`lag2_pay`): samme mønster, ikke strammet inn her. Spillet trekker det samme når hun leverer (`coopKr` i `sell`, `ui/08-actions.js`). Sjekken har samme slingringsmonn som før (to ganger artens toppris og bøtta).
- **Eierens del hentes av seg selv, i to steg** (`coClaim` i `ui/10x-lag.js`): `lag2_coop_claim(p_after)` gir summen av radene etter den siste som er bokført (`S.lgCo.upto`), spillet bokfører én gang (`annet`), lagrer og sier fra (`lag2_coop_done`). Blir svaret borte, er ingenting bokført; blir «bokført» borte, sies det igjen ved neste henting. En melding per utbetaling i innboksen, så den står der når hun åpner spillet igjen; boksen «Mens du var borte» vises før hentingen og har den ikke som egen linje. `S.lgCo.u` er kontoen radene gjelder, så en lagring fra en annen konto begynner på null.
- **Samsvar med serveren** (`coSync`): hver gang kortet har hentet, rettes lagringen etter serverens rader for kvoteåret: tatt, hvor langt, avsluttet (den andre avsluttet, eller kontoen er borte). Årsskiftet (`quotaNewYear`) tar bort begge sider og setter eieren i land.
- **Appen:** kortet «Kvotesamarbeid i laget (§ 31)» på lagets side i Fiskarlag-appen (`coCard`): tilbudene, «Fisk kvoten» og «Tilby torskekvoten min til laget» med to trykk, tilstanden, «Avslutt samarbeidet», grunnen når det nektes, og kilden. Kvote → Marked → Registeret viser tilstanden og en knapp til kortet. En som har gått ut av laget, ser fortsatt samarbeidet sitt.
- **Sammendraget** (`saveSum` i `ui/10f-cloud.js`): `hj` er flåtens hjemmelslengder. Har sammendraget dem, må den som tilbyr eller tar, ha hjemmelen der.
- **Admin:** `admin_lag2_coop()` og kortet «Kvotesamarbeid mellom medlemmer, per kvoteår» i /admin.
- **Forenklinger, skrevet ned:** ingen melding til direktoratet og ingen av unntakene fra «om bord»; redusert overregulering (§ 31 f) er ikke med; aktivitetskravet (§ 31 c) er «hjemmelen eid siden året før»; kvoteåret er spillets kalenderår på den felles klokka (`lag2_coop_y`), og et tilbud for et annet år nektes. Se også `docs/systemer/kvoter-og-regler.md` («Kvotesamarbeid mellom to spillere»).
- **Testene:** `sqltest` (sju sjekker, `SQL_COOP=0` viser dem røde), `tests/unit/kvotesamarbeid.test.mjs` (57 sjekker, også serverens tabell mot `HJ`), `tests/lag2coop.py` (14 sjekker, skjermbilder `lag2-coop-*.png` i begge formater).

## Fiskarlag 2: hjemler til laget først (FL4b del C, steg 202, 07.12.2026)

Planen: `docs/planer/fiskarlag-2.md` FL4b: «en hjemmel som legges ut i kvotemarkedet, kan tilbys lagets medlemmer i et døgn før den går ut til alle». Migreringen: `supabase/migrations/20261208020000_lag2_hjemmel.sql` («ok» i `migsjekk`: bare tillegg og funksjoner med samme argumenter).

- **Hva det er:** selgeren velger «Laget først, et døgn» i «Legg ut». Det første døgnet ser bare selgeren og medlemmene i laget hennes oppføringen, og bare de kan by eller kjøpe. Så går den ut til alle, og tiden hun valgte (1, 6, 24 eller 72 timer), løper fra da: `until` er døgnet pluss timene.
- **Usynlig ligger på serveren:** `listings.lag` (selgerens lag da hun la ut) og `listings.lag_until`. `km_lag_sees(l, p)` er den ene regelen (alle når det ikke er noe døgn eller døgnet er over; i døgnet selgeren og medlemmene i `l.lag`), og `listings_get`, `listing_bid` og `listing_buy` spør den. En oppføring spilleren ikke skal se, sendes aldri til spillet, og et bud eller kjøp på den er `gone`, som for en som ikke finnes. Medlemskapet leses når det spørres: den som blir med i laget i døgnet, ser den; den som går ut, ser den ikke lenger (et bud hun la mens hun var med, står).
- **Ingen ny signatur på det en sluppet versjon kaller:** `km_put` står urørt, og det nye går i `km_put2(…, lag_first)`. `listings_get`, `listing_bid`, `listing_buy` og `listing_settle` er erstattet med samme argumenter; svaret fra `listings_get` har to felt til på en oppføring med lagsdøgn (`lag_until`, og `lag: true` så lenge bare laget ser den), som en eldre klient ikke leser.
- **Hvem som kan:** bare en hjemmel (`lag kind` for en strukturkvote: den tar ingen fra åpen til lukket gruppe), og bare et medlem i et lag med minst ett annet medlem (`no lag`). Klienten spør det samme (`KMC.lagWhy` i `ui/10t-kvotemarked.js`, `LAG2.others()`), så valget står bare for en hjemmel og bare for et lagsmedlem, og er grått med grunnen når hun er alene i laget.
- **Et lag som opphører** setter `listings.lag` til null (`on delete set null`): oppføringen er da ute til alle med en gang, med resten av tiden.
- **«Ønsket hjemmel»** (`km_tell`) varsles ikke når en slik legges ut, men når døgnet er over: `km_lag_open()` går fra oppgjøret hvert minutt (`listing_settle`) og merker `lag_told`, så det varsles én gang.
- **Klienten:** `KMC.put(src, start, buynow, hours, lagFirst)` kaller `km_put2` bare når valget er tatt (ellers `km_put` som før, så en server uten migreringen fortsatt tar en vanlig oppføring); låsen (`kmLock`) settes for døgnet og timene; en server uten `km_put2` (404) gir en melding, og markedet blir stående på. `KM_LAG_H` og `kmLagLeft` i `core/03i-kvotemarked.js`. Linja «Til laget ditt først. Ute til alle om …» står på kortet, i arket og i Dine (`kxLagLine` i `ui/phone/04b-kvotemarked.js`). Hendelsen `km_put` har `lag: 1`.
- **Valg tatt av økta (kan gjøres om):** døgnet kommer i tillegg til tiden selgeren velger (ikke av den); bare hjemler; laget er det selgeren var i da hun la ut. Alle tre står i `km_put2` og kan endres uten å røre lagringer.
- **Testene:** `sqltest` (to sjekker, `SQL_HJEMMEL=0` viser dem røde), `kvotemarkedtest` 8e (tre sjekker og bilder i tre formater, `kvotemarked_laget_*.png`), `tests/unit/kvotemarked.test.mjs` (`kmLagLeft`).
- **Ikke bygd i del C:** lagets samlede kvoter (hvor mye hvert medlem har igjen per art). Jonas 07.12.2026: «Vent», til personvernteksten om fiskarlag er avklart. Se «Status» i `docs/planer/start/202.md`.

### Venner-appen etter registrering (Tonys spilltest 06.11.2026)

Nye spillere fikk «X vil bli venn med deg. Svar i Venner-appen» uten å finne appen: den kom først fra tredje landing (Onboarding 2, O5). Nå: `appShown('folk')` er sann for en registrert spiller utenfor første tur (`ui/07c-handbook.js`), og `news()` i `ui/10k-friends.js` kaller `appUnlock('folk')` når en forespørsel kommer. Gjester ser den fra tredje landing som før.

## Spillets Content-Security-Policy (L1e, 11.11.2026)

Funn 7 i `docs/planer/sikkerhet-skyen.md`: WorkOS går i utviklermodus (Jonas' valg V6 A 10.11.2026: «behold `workosDevMode`, og vern innloggingen med en CSP for spillet og kortere økter hos WorkOS»), så fornyelsesnøkkelen ligger i `localStorage`, og gjestens nøkler i `dsb_guest`. Et skript som kom inn i siden (en tilbakemelding, et navn, en sponsors tekst som slapp forbi `esc()`), kunne lest dem og sendt dem ut. CSP-en gjør at et slikt skript ikke kjører, og at ingenting kan sendes til en fremmed vert.

- **Hvor:** `build.mjs` (`CSP_OF`) lager den og legger den i siden som `<meta http-equiv="Content-Security-Policy">` på linja til `<meta charset>`, før det første skriptet, så Pages, appen og `KYST_ONE` får den samme. Linjene i siden flytter seg ikke (kildekartet teller dem). `tools/server/Caddyfile` sender `frame-ancestors 'none'` og `X-Frame-Options DENY` for alt (kan ikke settes i en meta); nettleseren holder siden til begge. **GitHub Pages kan ikke sette hoder**, så der står siden uten `frame-ancestors`.
- **Kartlagt før den ble skrevet** (ikke gjettet): en kopi med `Content-Security-Policy-Report-Only: default-src 'none'` gjennom oppstarten, brevet, telefonens apper, kartplotteren, 3D og teleport til Bergen, Bodø og Hammerfest med vec-pakkene, og skyen som gjest. Det siden gjør: 8 innebygde skript, innebygde stiler (i `<style>` og i `style=` over hele UI-et), skrifter og bilder som `data:`, workers fra `blob:`, og kall til egen vert og Supabase. Ingen `eval`, ingen `new Function`, ingen inline-hendelser (`onclick="…"`), ingen rammer, ingen skjema. **Ingen omskriving av kode trengtes.**
- **Policyen:**

  | Direktiv | Verdi | Hvorfor |
  |---|---|---|
  | `default-src` | `'none'` | alt som ikke er nevnt, er stengt |
  | `script-src` | én `'sha256-…'` per innebygde skript | ingen `'unsafe-inline'`, ingen `'unsafe-eval'`, ingen vert. **Ikke `'wasm-unsafe-eval'`:** kartpakkene heter `.wasm`, men er data som fflate pakker ut; ingenting kompilerer WebAssembly |
  | `style-src` | `'unsafe-inline'` | stilene er innebygd. Det står, ærlig sagt: en stil kan ikke kjøre skript, og det den kunne hentet (`url()`), holdes av `img-src` og `font-src` |
  | `worker-src` | `'self' blob:` | vec- og kystworkerne og fflate lages fra `blob:`; tjenestearbeideren er `sw.js` på egen vert |
  | `connect-src` | `'self'`, Supabase-prosjektet, `https://api.workos.com` (eller `workosApiHostname`), `wss://<vert>/rt` per vert | lest fra `src/data/cloud.json` for kanalen bygget er for (`KYST_CHANNEL=test` gir testprosjektet og `test.detstorebla.no`), slik `cloudCfg` leser den: ingen vert står to steder |
  | `img-src` | `'self' data: blob:` og Supabase-prosjektet | brevet, verftets kort og logoene er `data:`, tilbakemeldingens bilder `blob:`. **En sponsors logo må ligge i Supabase-lageret** (eller være `data:`): et bilde fra en annen vert hentes ikke, fordi en bildeadresse er en vei ut for en nøkkel |
  | `font-src` | `'self' data:` | skriftene er innebygd |
  | `media-src` | `'self' data: blob:` | tilbakemeldingens video; lyden lages i siden (WebAudio) |
  | `manifest-src` | `'self'` | appens manifest |
  | `base-uri`, `form-action` | `'none'` | siden har ingen `<base>` og ingen skjema |

  Innloggingen hos WorkOS og betalingen hos Stripe er omdirigeringer av hele siden (`location.assign`, `location.href`), og dem styrer ikke CSP-en.
- **Bygget feiler høyt** (`process.exit(1)`, ikke en advarsel) når noe ikke ville kjørt under policyen: et `<script>` med `src=` eller en ukjent type, et innebygd skript uten hash, `eval`, `new Function` eller en tidtaker med tekst, en inline-hendelse i siden eller i HTML et skript skriver, eller en vert i `cloud.json` policyen ikke kan ta. Skriv en lytter i stedet.
- **Policyen uten hashene er med i versjonen**, så et bygg som bare endrer hva siden kan nå, er et nytt bygg (tjenestearbeideren bytter lager).
- **Det lokale bygget** (`dist/` og `dist-vec/`, verken appen eller én fil: det testene åpner, aldri lastet opp) slipper også testenes stedfortredere gjennom i `connect-src`: `https://sb.test` (skyen i 13 tester; `.test` finnes aldri på nettet) og `ws://127.0.0.1:*`, `ws://localhost:*` (reléets stedfortreder i `rttest`). Et bygg for en server (`KYST_PWA=1`) eller `KYST_ONE=1` har dem ikke, og `csptest` sjekker det når `sw.js` ligger ved siden.
- **Brudd hos en spiller synes i admin:** `js/errtrap.js` lytter på `securitypolicyviolation` og sender `csp: <direktiv> <adresse uten spørring>` til feillista (`tm_error`, samme vei som andre feil, `kind` `csp`). Det nettleserutvidelser legger inn i siden, er ikke spillets og sendes ikke.
- **Grensene:** policyen er laget fra det en førstetur, telefonen, plotteren og tre steder langs kysten gjør. Noe som skjer sjelden (en worker, en `blob:`-adresse, en lyd) kan bli stoppet hos en spiller og ingen andre steder; da kommer det i feillista som `csp: …`. `'unsafe-inline'` for stiler står. Pages har ikke `frame-ancestors`. CSP-en stopper ikke en XSS i å gjøre ting *som* spilleren mot Supabase (kalle funksjonene med økta som alt er i siden); den stopper at nøkkelen tas ut og brukes varig et annet sted.
- **Testene:** `tests/csptest.py` (LITE, rundt to minutter): policyen i den bygde siden, hele førsteturen uten 3D med en omlasting, Kontoen og butikken som gjest med skyens stedfortreder på adressen policyen tillater, uten ett brudd i siden eller i workerne; så det en angriper ville prøvd (`<img onerror>`, `javascript:`-lenke, innsatt `<script>`, skript fra en annen vert, `eval`, `new Function`, `fetch`, bilde, beacon og WebSocket til en annen vert), som ikke kjører og ikke kommer ut, og at bruddene havner i feillista. Sett rød med policyens `<meta>` tatt ut av `dist/index.html`: da kjørte alle de innsatte skriptene, og gjestens nøkler sto i adressen som gikk ut.
- **Kjørt under policyen 11.11.2026:** `csptest` (16 OK mot det lokale bygget og mot et appbygg med `KYST_PWA=1 KYST_CHANNEL=test`), `boottest`, `trip2`, `pwatest`, `errtest`, `kanaltest`, `roetest`, `guesttest`, `kjoptest` (17 OK, alene; den tar tolv minutter med hele kysten i bygget), `admintest` (admin-CSP-en urørt), `rttest`, `feedbacktest`, `maletest`, `sponsortest`, `pushtest`, `sharetest`, `installtest`, `starttest`, `vectest` (vec-workerne, 16 OK) og `tut` (liggende). `cloudtest` har én rød linje som står i backloggen fra 10.11.2026 (navnekortet, «mellomrom»), ikke CSP-en. **Stikkprøver** med 3D og vec-pakkene under håndhevet policy: Senja (begge formater), Bergen (begge), Bodø og Hammerfest: ingen brudd i siden eller i workernes konsoll, ingen sidefeil, kartet, byggene og 3D kom alle steder. Bildene i `docs/okter/2026-11-11-78/`. Ingen andre 3D-tester ble kjørt (`sea3d`, `hull3d`, `kaishot` ser ikke på noe policyen rører).
- **`wait_for_function` i testene:** Playwright sjekker betingelsen med `eval` inne i siden mellom avspørringene, og policyen stopper det (med rette). `tests/_env.py` bytter derfor `Page.wait_for_function` med en som spør gjennom `evaluate` hvert 100. ms (feilsøkeren slipper gjennom), så alle testene går under den ekte policyen. En test som ikke importerer `_env`, må gjøre det samme.
- **Det Jonas gjør:** kortere økter hos WorkOS (`lansering-plan.md` kap. 5 punkt 12), og `setup.sh` på serveren på nytt, så Caddy får `frame-ancestors` for hele siden (punkt 14).


## Lanseringen: topplista, profilen, Founders og grunnstøtingsrapporten (16.11.2026)

Jonas 16.11.2026, før lanseringen 17.11. Migreringen er `supabase/migrations/20261116120000_lansering.sql`, kjørt for hånd på testprosjektet før den trengs; klienten faller tilbake på de gamle kallene til den er der.

- **Topplista** (`top_list(kind, w, grp)`, `ui/10h-world.js worldTop`, Salgslaget → Toppliste):
  - `kg` og `kr` per spilluke, og `tot` (all verdi siden start).
  - Åpen og lukket gruppe står på samme liste (`grp 'all'`, Jonas: «La også norges beste båter være en blanding av lukket og åpen gruppe»). Hver rad har sitt eget tak: 10 t i åpen gruppe, 60 t i lukket.
  - Lista står alene; valgene ligger bak én Filter-knapp (Jonas: «gjem alle søkemulighetene bak en filter-knapp»).
  - Et trykk på en rad åpner profilen.
  - `landings.kr` kommer med `land_put` (`wshLand krSp`), høyst 1 000 kr/kg; fra steg 158 (29.11.2026) kronene for kiloene lista teller, høyst to ganger artens høyeste pris («Topplista tåler en redigert lagring»). Rader fra før har 0 kr.
  - `world_top` står for Ukas-kortet, puben og Kystposten.
  - **Lista holdes i et minutt** (06.12.2026, K2 i `docs/planer/database-last.md`, `supabase/migrations/20261206150000_top_cache.sql`; Jonas, V3 A: de andres rader kan være opptil ett minutt gamle). `top_list` regnet hele lista ved hvert kall (19 % av databasens tid). Nå ligger radene i `top_cache` per liste (uka eller måneden og gruppa; totalt; fartstid), og regnes på nytt av ett kall om gangen når de er `top_cfg.ttl_s` sekunder gamle (60; 0 regner ved hvert kall, som før, og er bryteren hvis noe er galt: `update top_cfg set ttl_s = 0 where one`). Spillerens egen rad regnes alltid fersk (`top_base(…, who_)`), så et salg synes i egen plass med en gang, og en gjest eller en merket konto ser fortsatt seg selv. Tabellene er `unlogged`: de regnes fra `landings` når de er tomme. Svaret og signaturen er uendret.
  - **Filteret, perioden, plassen og den lange lista** (Jonas 16.11.2026: «standard som skal komme opp når man trykker inn på topplisten skal være totalt-filteret med kg, kr», «vi må også ha ukentlig, månedlig, og all-time på filter-søkene», «selskapsverdi MÅ vises på total», «Det burde også stå noe sånt som "Din plassering #420"», «Jeg vil at man skal kunne scrolle nedover laaaaangt på topplisten»; `supabase/migrations/20261116220000_toplist_lang.sql`):
    - Filteret har «Ranger etter» (Kroner, Kilo, Fartstid, `sub.salgK`) og «Periode» (Denne uka, Denne måneden, Totalt, `sub.salgP`). Lista åpner på Totalt etter kroner. Alle listene viser kg og kr; Totalt også selskapsverdien (`profiles.worth`, det profilen alt viser alle; fra 01.12.2026 bokført verdi, se «Selskapsverdien» under), uke og måned mottaket.
    - Serveren: `top_list(kind, w, grp, off, n, h0, h1)`. `kg`/`kr` med `h0..h1` er en spillmåned (spilltimer, høyst 32 døgn; klienten regner måneden fra `gDate`), uten dem uka `w`. `tot` (kroner) og `tkg` (kilo) er hele tiden, fra `player_tot`, med `worth` på radene og `mine`. `off`/`n` (1–100) gir en side; likt nummer skilles på spiller-id, så ingen rad kommer to ganger. Den gamle signaturen (tre argumenter) er tatt bort; et kall med bare `kind`, `w` og `grp` går til den nye.
    - **Selskapsverdien** (01.12.2026, Jonas: «Bokført verdi»; `companyWorth` i `core/03-simulation.js`, sendt med `prof_put` fra `ui/10v-profil.js`, og samme tall i Bank → Regnskap «Verdien av rederiet»): båtene til bokført verdi (`saldoOf`: kjøpsprisen minus 14 % i året, som regnskapet og skatten), kvoterettene til dagens takst med strukturkvotene, også de som står uten båt (`S.licFree`), havtillatelsene til `havValue` (det kjøpet betalte for dem i `havPrice`; `licValue` leser bare torsken, og snøkrabbetillatelsen har ingen), konto og sparekonto, minus lånene. Ikke skattekontoen (den er skyldig), og ikke redskap og ombygginger (kostnader når de kjøpes, som i regnskapet). Før var flåten 70 % av prisen (`vesselValue`, innbytteverdien), så et båtkjøp på bankens 80 % ga negativ verdi: 69 av 447 profiler sto under null 01.12.2026. Taket på serveren (`cheat_value_cap`) holder for kystflåten: bokført verdi er høyst listeprisen, og kvoteverdien er den samme som `licv` i sammendraget. **Åpent fordi: Jonas** (lagret spillerdata og juksesjekken, `hoy`): for et havfartøy regner `saveWorth` fortsatt `licv` med `licValue`, så taket kutter havtillatelsens verdi på topplista og profilen (Regnskap i spillet viser den hele); ingen profil hadde et havfartøy 01.12.2026. Lukkes av en endring i `saveWorth` (`licv` med `havValue`) som Jonas godkjenner sammen med `cheat_step`. En båt med ukjent type hoppes over i stedet for at hele verdien blir 0. Lista rangerer fortsatt etter det som er landet; selskapsverdien er en kolonne. Teksten under lista sier hva som er med (før «alt de eier»). Testene: `tests/unit/selskapsverdi.test.mjs`, `tests/batkjoptest.py` (balansen). Én konto sto 01.12.2026 med 990 mill i selskapsverdi, nesten bare penger i lagringen; Jonas ser på den selv.
    - «Din plassering #420 av 1 312» øverst i kortet (`mine.rank`, `n`), eller «Du er ikke på lista ennå».
    - Den lange lista: første side er 20 rader som før; når bunnen kommer til syne (`IntersectionObserver` på «Vis flere», som også kan trykkes), hentes 100 til (`worldTopMore`), til «Det var hele lista». Det som er hentet lenger ned, blir stående når første side hentes på nytt hvert minutt.
    - Uten migreringen: uka og Totalt etter kroner virker som før, måneden og Totalt etter kilo sier «kommer snart» (404 slår ikke de andre listene over til `world_top`), og lista stopper på 20.
  - **Fanen Fartstid** (RANK1-c, steg 134; Jonas 16.11.2026, V4 A: «Fane i topplista»; `supabase/migrations/20261116200000_rank_fs.sql`): `top_list('fs')` gir de registrerte spillerne etter serverens fartstid (`players.fs`, poengene spillet sender med `pos_put`, med taket der), høyest først: plassen, brukernavnet, siste båtnavn, Founder-nummeret og **bare nivået** i år (`y`, `fs_years(p)` regner som `fsOf`; over 40 år som stjerner). Ikke poengene, ikke ferdighetene (de står på profilen, ett trykk unna, fra PR #97 samme dag), ikke haill. Gjester og kontoer med åpent juksemerke når `cheat_on` står på, er ikke med; en gjest ser bare seg selv. En spiller uten fartstid står ikke på lista. Fanen har ingen uke. Nivået er serverens: `players.fs` kommer med `pos_put` (taket 65 000 ved første innsending, så 5 000 i timen fra `fs_at`), så lista kan ligge litt bak hjemskjermen til neste innsending, og tida med spillet lukket kommer med når klienten sender etter `catchUp`. Uten innlogging eller når lista ikke kan hentes, sier fanen det (ingen kilo-liste under filteret Fartstid). Uten migreringen (404, eller en `top_list` som svarer `kg` fordi den ikke kjenner `fs`) sier fanen at den kommer snart (`e.old` i `worldTop`, sjekket på nytt ved hver henting, så fanen kommer uten ny innlasting når migreringen er kjørt; det samme gjelder kroner og totalt). Testene: `sqltest` (rekkefølgen, nivået ved grensene, gjest og juksemerke ute, feltene, `SQL_RANK=0` for å se dem røde) og `profiltest` (fanen i begge formater, «kommer snart»).
- **Founders** (`founders`, `founders_cfg.start`, `founder_take` i `land_put`):
  - Jonas: «de 100 første som leverer fisk får merket».
  - Tellingen går fra du slår den på i admin (fanen Lansering, `admin_founders_set`).
  - Kontoer laget før det, gjester og admin teller aldri. Nummeret beholdes.
  - **Testerne fra før lanseringen** (Jonas 25.–26.11.2026: «Testere skal jo i allefall ha founder-merke, de var jo tross alt med å skapte spillet før lanseringen»): de seks kontoene laget før tellingen startet, med minst én time spilt, fikk merket for hånd 26.11.2026. Tabellen tillater bare 1–100, og Jonas valgte de ledige numrene etter slettede kontoer framfor 101–106: 11, 22, 30, 36, 40 og 66 (84 står ledig). Det er et unntak fra at et ledig nummer ikke gis ut igjen; `founder_take` gir fortsatt ingen nye.
  - Starten står i en egen tabell, fordi eldre filer setter `world_cfg`-nøklene på nytt.
- **Profilen** (`ui/10v-profil.js`, Profil-appen, «Se profilen» på AIS-kortet):
  - `profile_get(hid | 'me')` gir navn, fartstid, Founder-nummer, plass på totallista, kg og kr i alt, og antall mottak.
  - `prof_put` sender spillets egne tall: båtene, flåtens verdi, selskapsverdien (flåten + brukskonto + sparing − lån), formen, milepælene og de største fiskene. Det skjer med den delte verdenen når tallene endres.
  - Profilen er åpen for alle og kan ikke skjules (Jonas: «Alt åpent, ikke valgbart»). Haill vises aldri.
  - «Ferdigheter» er milepælene og rekordene, fordi spilleren ikke har egne ferdighetstall (bare mannskapet har, `13-work.js stSkill`).
- **Profilbildet** (`avatars`, `av_put`, `av_mine`, `admin_av_list`, `admin_av_set`):
  - Bildet er 256 px. Andre ser det først når admin har godkjent det (Jonas: «Eget bilde med godkjenning»).
- **Grunnstøtingsrapporten** (`ag_put`):
  - Rapporten er en tilbakemelding med emnet bug og `meta.ag`.
  - Den har sin egen grense på 40 om dagen og teller ikke mot spillerens 20 tilbakemeldinger.
  - Se fysikk-og-styring.md.
- **Personvernerklæringen:** utkastet står i `docs/planer/personvern-profil-utkast.md` og venter på Jonas (`src/legal/` går som PR).

- **Ferdighetene på profilen** (Jonas 16.11.2026: «Ferdigheter skal vises inne i spillerprofilen»; `supabase/migrations/20261116210000_profil_ferdigheter.sql`): spillet sender de sju ferdighetene (`fsSkills`, én desimal) som `sk` med profilens andre tall (`prof_put`), og `profile_get` gir dem til alle. Profilen viser dem som søyler til 5; milepælene og de største fiskene har fått sitt eget kort. Et spill fra før sender ingen `sk`, og da står det at ferdighetene vises når spilleren har vært inne i en nyere versjon.
- **Kildelinja er ute av lastesiden** (Jonas 16.11.2026): kildene står i Innstillinger › Kilder (`src/legal/kilder.html`, med OpenStreetMap og ODbL-lenka). OSMFs retningslinjer godtar for spill «the credits page, in the menu, or in another suitable location». Kartplotteren beholder sin linje i hjørnet.

## Færre kall og tåling av nedetid (steg 137, 17.11.2026)

Jonas 17.11.2026: «driften og kostnadene … så billige men stabile som mulig, uten at det går på bekostning av brukerne.» Samme dag hang Supabase fra 11:45 til 12:15 UTC. Planen og tallene står i `docs/planer/drift-billig-og-stabil.md`.

- **Én enhet om gangen:** `save_beat` går hvert 15. s (`BEAT_MS` i `ui/10f-cloud.js`; var 5). En enhet som har mistet spillet, merker det innen 15 s, og skrivingen er fortsatt sikret med revisjonen (`base_rev`). Grensene som hører til, er beatet pluss rundt 20 s: `prev_age` 35 s i `cloudClaim`, `active_age` 45 s og `fresh` 35 s i `cloudPassed`.
- **De andres båter:** mens reléet er åpent (`RT.st`), går `pos_put` og `pos_world` hvert 45. eller 60. s: 15-sekundersrunden sender når det har gått 44 s (`WORLD_RT_MS` i `ui/10h-world.js`). Lista over de andre (`PEERS`) tømmes først etter 90 s uten svar. Uten reléet går de hvert 15. s som før. En endring (`worldSig`) sendes med en gang. Båtene langt unna gjettes videre i 125 s (`PT_MAX` i `core/05-vessels.js`), innenfor serverens to minutter i `pos_world`.
- **`cloudRpc`:** tidsavbrudd på 15 s (60 s for `RPC_SLOW`). Kallene i `RPC_BG`, de spillet gjør selv på en timer, venter etter en feil (5 s, så dobbelt så lenge, opptil 2 minutter; `RPCB`) og kaster `<fn> wait` uten å sende. `online` nullstiller ventetidene. Det spilleren gjør, `keep` og `opt.now` holdes aldri tilbake. `opt.now` brukes for lagringen spilleren ber om selv og lagringen når siden lukkes (`cloudSaveSoon`), for overleveringen i `cloudPassed`, for `save_head` mens en enhet venter på overleveringen i `cloudClaim` (beatet pluss 15 s, 30 s), og for beatet etter at siden har sovet (`cloudWake`).
- **401:** `cloudToken(force)` gir ny token (WorkOS `forceRefresh`, gjestens `refresh_token`), høyst én gang i minuttet, og kallet prøves én gang til. En gjest får ikke ny gjestekonto når fornyingen svarer 429. En innlogging som er borte for godt (WorkOS avviste fornyingen), er ikke en 401 som går over: se «Innloggingen går ut midt i spillet» (02.12.2026).
- Testen er `tests/nedetest.py`.

## En enhet som mistet spillet, tar kontoens spill ved oppstart (25.11.2026)

- **Feilen** (tilbakemelding 376, 23.11.2026: «Spilte i hele dag på tlf og nå når jeg logget på pc er alt jeg gjorde bort»): hver lagring på en side som er passert av en annen enhet, også den som går når fanen skjules eller lukkes (`save()` i `visibilitychange`), setter `lastReal` til nå. Oppstarten (`cloudSync`) leste det som «spilt her siden sist i takt», valgte siste lagring etter klokka, og det gamle spillet på enheten ble tvunget over kontoens (`forceNext`). Det som ble skrevet over, lå bare i kontoens ti siste «Tidligere lagringer».
- **Rettingen** (`ui/10f-cloud.js`): `cloudPassed` setter merket `dsb_passed_<bruker>` i `localStorage` (`passSet`). `cloudSync` leser og fjerner merket først: er det satt, og kontoens siste lagring er fra en annen enhet, tas kontoens spill (`cloudTake(cs, true)`), og beskjeden sier at spillet som lå på enheten, er tatt vare på under Tidligere lagringer. Merket går også bort når enheten har spillet igjen: `cloudTake`, «Spill her i stedet» som fortsetter her (`cloudPlayHere`), og en lagring som går gjennom (`cloudSaveSoon`).
- **Samme valg som knappen:** «Spill her i stedet» har hele tiden tatt kontoens spill når det har gått videre. Nå gjør en ny lasting av siden det samme.
- **Målingen:** det oppstarten velger mellom to spill, sendes som `sync_pick` med `how: 'passed'` eller `how: 'start'` når økta har begynt (`cloudEvLater`, tømt i `cloudBegin`). Før sendte oppstarten ingenting, så valget kunne ikke leses av.
- **Ikke dekket:** en side som våkner og ikke får svar på beatet innen åtte sekunder (`cloudWake`), spiller videre til svaret kommer. Merket settes først da.
- **Lagringskonfliktene i hendelsene** (`save_conflict` med `moved: false`, 93 på to døgn hos 37 spillere 23.–25.11.2026) er noe annet: samme enhet møter sin egen lagring med en gammel revisjon, og går videre med spillet her (`sync_pick` `here`/`auto`). Ingen fremdrift går tapt i dem. Årsaken (27.11.2026): en lagring som nådde kontoen uten at svaret kom tilbake (nettet, eller et svar etter grensen på 15 sekunder i `cloudRpc`), så enheten teller videre fra revisjonen før; se avsnittet under. 362 `here`/`auto` hos 97 spillere på ti dager, og 11 `cloud`/`auto` hos 4.
- Testen er punkt 7 i `tests/synctest.py`.

## En lagring enheten selv sendte, tas aldri tilbake over et nyere spill her (27.11.2026)

- **Feilen:** en lagring kan nå kontoen uten at svaret når enheten: siden går til Stripe, appen lukkes, eller nettet faller. Enheten teller da fra revisjonen før (`dsb_sync_<bruker>`), mens kontoen har gått én videre med enhetens eget spill.
  - **Ved start** (`cloudSync`) ble det lest som «ikke spilt her siden sist i takt, den nyere fra et annet sted» (150-sekundersregelen), og kontoens kopi ble hentet over spillet på enheten, også når spillet her var nyere. Inntil et halvt minutt gikk tapt uten at noen merket det, men en båt som ble holdt for et betalt hopp, mistet holdet, og hoppet ble avvist (se «Hopp som ble avvist etter betalingen» i `autonav.md`).
  - **Under spillet** (`cloudConflict`, samme enhet) ble kontoens kopi valgt når serverens tid for den (`updated_at`) lå etter enhetens klokke (`S.lastReal`): en enhet med klokka bak tok sitt eget eldre spill tilbake.
- **Rettingen** (`ui/10f-cloud.js`): er kontoens lagring fra denne enheten (`cs.device === deviceId()`) og ikke nyere enn spillet her, går spillet her videre, tellet fra kontoens revisjon (`syncSet`), og valget sendes som `sync_pick` med `how: 'own'`. Begge tider er enhetens egen klokke (`saved_at` er `S.lastReal` for lagringen som ble sendt), så sammenligningen tåler at klokka går feil. `cloudConflict` sammenligner på samme måte for enhetens egen lagring. Redningen for en oppstart som låser seg (`bootgRescue`) gjelder som før, også her.
- **Ikke endret:** en lagring fra en annen enhet og merket `dsb_passed`. Et spill her som ligger bak det enheten sist fikk svar på (`sq`: en side som sto åpen og skrev spillet sitt tilbake), går heller ikke videre i den nye grenen: da hentes kontoens, som før.
- **Kjent grense:** stilles enhetens klokke tilbake mellom en lagring uten svar og den neste, kan `cloudConflict` velge kontoens kopi (lagringens `saved_at` ligger da etter klokka). Tapet er høyst det som er spilt siden den lagringen, og kopien som byttes ut, ligger i `kystfiske_v2_prev`.
- Testen er punkt 2, 3 og 3b i `tests/hoppskytest.py`.

## Innloggingen går ut midt i spillet (02.12.2026)

- **Funnet i produksjonen:** rundt 1 % av `save_put4` ble avvist (401, «permission denied for function save_put4», 1 283 på et døgn; 88 % fra iPhone og iPad, 110 IP-er). Kallene hadde ingen token. Per enhet gikk lagringene, så ble hver lagring avvist i 15 min til 3 timer, til siden ble lastet på nytt.
- **Årsaken:** når WorkOS avviser en fornying for godt (ikke nett eller 5xx, som AuthKit regner som forbigående), sletter AuthKit økta og går i tilstanden `ERROR`. Etter det kaster `getAccessToken` «No access token available» (`LoginRequiredError`). `cloudToken` gjorde det om til `null`, og alt ble sendt som anon. Spilleren fikk ikke vite noe. **Hvorfor WorkOS avviser, er ikke kjent** (en fornying som ble brukt opp da iOS frøs siden midt i den, er det sannsynligste); feilen under samler det.
- **Nå** (`ui/10f-cloud.js`):
  - **Oppdagelsen:** `cloudLost` kalles fra AuthKits `onRefreshFailure` eller fra den feilen i `cloudToken`. Gjester, utlogging og sletting av konto (`CLOUD.out`) regnes ikke med.
  - **Beskjeden:** spilleren ser straks «Innloggingen har gått ut», med «Logg inn» og «Senere». Den kommer igjen hver gang siden kommer på skjermen. Statuslinja og kontokortet sier det, og kontokortet har «Logg inn igjen».
  - **Lagringene:** lagringene til kontoen venter. «Lagre nå» lagrer på enheten.
  - **Ingen kall som anon:** `cloudRpc` sender ingenting som anon, bortsett fra `tm_error` og `tm_perf` (`RPC_ANON`, de eneste anon har rett til).
  - **Ny innlogging:** «Logg inn» lagrer på enheten først. Tilbake fra WorkOS går spillet her videre (`cloudSync`: kontoen har den lagringen enheten sist fikk svar på).
  - **Rapporten:** feilen sendes én gang, i faste trinn så den grupperes: `refresh` eller `token`, `app` eller `fane`, tid siden siden ble synlig og siden siste lagring nådde kontoen.
- **To enheter:** enheten merker tidspunktet (`dsb_lost_<bruker>`). Har en annen enhet lagret til kontoen etter det, velger spilleren ved neste innlogging (`cloudChoose`, `sync_pick` med `how: 'lost'`). Klokka sier ingenting da: hver lagring her satte den til nå, og ingen `save_beat` fortalte denne enheten at den andre hadde tatt spillet.
- **Testen:** `tests/innloggtest.py`. Den bruker en stand-in for AuthKit og sjekker at kopien i `src/vendor/` fortsatt har teksten og tilbakekallet stand-in-en etterligner.

## Funksjoner med UPDATE eller DELETE uten WHERE (02.12.2026)

- **Sperren:** Supabase laster pg-safeupdate i PostgREST-øktene. En `UPDATE` eller `DELETE` uten `WHERE` i en funksjon som kalles over `/rest/v1/rpc` stoppes derfor med «UPDATE requires a WHERE clause». Fra `psql` og `pg_cron` går den gjennom.
- **Feilene:**
  - `ban_mail_check` (fra save-audit) feilet på hvert kall fra 01.12 22:04 UTC: rundt 240 i timen, uten at noen merket det.
  - `admin_ban_cfg` og `admin_bok_set` hadde samme feil.
  - Rettet i `20261202160000_safeupdate_where.sql` med `where id`, siden tabellene har én rad.
- **Vakten:** `tests/sqltest.py` sjekker alle sql- og plpgsql-funksjonene i `public`. Ingen `UPDATE` eller `DELETE` uten egen `WHERE` er lov, og en `WHERE` i en underspørring teller ikke. SQL bygd som tekst (`EXECUTE`) ser sjekken ikke.

