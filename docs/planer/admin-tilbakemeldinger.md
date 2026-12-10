# Admin: tilbakemeldingene som innboks, koblet til GitHub (plan 08.12.2026)

Magnus 08.12.2026: «Look into improving Det Store Blå admin pages: streamline/automate the feedback page (look & feel + how it connects to GitHub issues). Consider using a classifier LM with rule-based importance scoring.»

Magnus 09.12.2026: «batch reply to all messages classified as just kudos, … group feedback on topic and make github issues out of them in a smooth way. … have that github connection loop back and reply "we have fixed this now" if that issue gets solved. … optimizing for spending less time on support tickets and feedbacks that does not warrant doing anything concrete.»

Status: **valgene er tatt (09.12.2026); AT0, bunkene (AT5a), AT1 og grupperingen i AT3 er bygd** (PR-ene fra `feat/admin-split`, `feat/admin-bunker`, `feat/admin-saker` og `feat/admin-forslag`). AT4 og AT7 er bygd (`feat/admin-github-loop`: saken kobles til en issue, og når PR-en som lukket den er sluppet, får alle i saken svar). Notatet etter fast skjema (AT3) og viktigheten (AT2, `tools/triage/viktighet.py`) er bygd. AT6 er bygd (`admin-github`, med forslaget til issuetekst fra rutinen og fra Claude; `GH_ISSUES_TOKEN` satt i begge prosjektene 09.12.2026, `ANTHROPIC_API_KEY` ikke). AT5, innboksen, er bygd på `feat/admin-innboks` (`admin_inbox`; «Admin: innboksen» i systemdokumentet).

## Avgjort 09.12.2026 (Magnus)

- **Først deles siden** (AT0): ren omstrukturering uten endret oppførsel, så resten havner i små filer.
- **V1 A:** saken (`fb_case`) og GitHub-koblingen i egne kolonner, ikke i `ai_note`.
- **V2 A, med `ros`:** notatrutinen får et fast JSON-skjema med typen `ros` (bare ros, «fint spill»), og admin har en regelreserve (høy karakter, ikke emnet Feil, ingen problemord). Magnus bekrefter bunken før noe sendes.
- **V3 B:** «Lag sak på GitHub» går gjennom en ny Edge Function med en finkornet nøkkel (bare dette repoet, bare Issues), så lenken kommer med en gang.
- **Hva som går til GitHub:** bare tekniske feil går dit automatisk. Ønsker grupperes i admin (helst av modellen først), og Magnus lager en sak av en gruppe for hånd, med sammendraget, aldri spillerens tekst. Det endrer regelen «ønsker og balanse går aldri til git» (Jonas 18.11.2026) til «aldri automatisk».
- **Omfanget** (Magnus): godt over 500 åpne, 200 lukket for hånd (de fleste «fint spill»), og rundt 400 automatiske grunnstøtingsrapporter (`[Grunnstøting] Spillerens svar: …`, `ui/06e-feedback.js`). Grunnstøtingene er hendelser, ikke meldinger: de samles på ett kort, ikke besvart én og én.

## Fasene etter valgene (09.12.2026)

1. **AT0 Siden i filer** (bygd): `src/admin/index.html` er en mal med `@include(sti)`, delene i `css/`, `js/` og `visning/` (én fil per fane); `build.mjs` setter dem sammen til ett `<script>` (CSP-hashen).
2. **AT1 Saken i databasen** (bygd, smalere enn under): `fb_case` med typene `teknisk`, `ønske`, `balanse`, `uklar` (ros og grunnstøtinger er bunker, ikke saker), `feedback.case_id`, og `admin_cases`, `admin_case_new`, `admin_case_add`, `admin_case_take`, `admin_case_set`. Område, alvor, viktighet og `agent_note2` kommer med AT2 og AT3, når de har noe å fylle dem med.
3. **AT3 Klassifisereren og grupperingen:** JSON-skjemaet under, med `ros`, og et forslag til sak (kort tittel) for ønsker som ligner; admin kan flytte en rapport til en annen sak og slå saker sammen. **Grupperingen er bygd** (`20261209180000_fb_case_agent.sql`, `agent.py cases`/`case`, punkt 3 i `tools/feilretting/RUTINE.md`, Godta, Løs opp, Flytt alt dit, haker i sakene og «Svar alle i saken»). JSON-skjemaet for notatet står igjen.
4. **AT5a Bunkene:** «Ros» med ett svar til alle (norsk og engelsk etter `players.lang`, status Lest, ingen takk-haill), og «Grunnstøtinger» som ett kort (antall, spillernes svar, styrt av, stedene) med «Merk alle lest». Statusen for mange settes av én ny RPC.
5. **AT6 Sak på GitHub:** Edge Function `admin-github` (bare admin med aal2), tittel og sammendrag skrevet eller rettet i admin, sakens nummer tilbake i `fb_case`.
6. **AT7 Tilbake fra GitHub:** `klynge.py --belonn` leser også sakene: lukket som fullført og rettingen på `main` gir `agent_fixed` for alle rapportene i saken («vi har rettet dette nå»); lukket som «not planned» gir Ikke nå uten melding.
7. **AT2 Viktigheten** og **AT5 Innboksen** som under.

## Det som finnes i dag

- **Tabellen** `feedback` (`supabase/migrations/20261005180000_feedback.sql`): spillerens felt (`topic`, `rating`, `body`, `img`, `meta`), Jonas' felt (`status` new/seen/planned/fixed/no, `reply`) og agentens (`ai_note`, `ai_reply`, `ai_status`, `ai_score`, `ai_at`; `20261006120000_feedback_agent.sql`).
- **Det finnes ingen kolonne for typen, saken eller GitHub.** Typen (`teknisk:`, `ønske:`, `balanse:`, `uklar:`, `grunnstøting:`), klyngen (`klynge:<8 hex>`) og PR-lenken står som tekst i `ai_note` og leses tilbake med regex (`tools/triage/klynge.py` `waiting`, `handled`; `links()` i admin).
- **To vekter som ikke er like:** notatrutinen (Sonnet) skriver `ai_score` = alvor × ulike spillere + 0,5-tillegg (`docs/systemer/tilbakemelding-og-admin.md` 4.22), mens `klynge.py` regner sin egen (`classify_feedback`: alvor × vekt, ×2 i starten, ×1,5 over 20 timer; nøkkelordlistene `TECH_KW`, `LOSS_KW`, `BAL_KW`, `WISH_KW`, `CRASH_KW`).
- **Admin-fanen** `tilbake` (`src/admin/index.html`, `VIEW.tilbake`, `fbLoad`, `fbWire`): fire nøkkeltall, en søyle per emne, to nedtrekk (emne, status), de 200 nyeste som store kort, status og svar lagres én og én (`admin_feedback_set`). Ingen sortering etter vekt, ingen søk, ingen gruppering av like saker, ingen PR- eller sakstatus, ingen status for mange på en gang. Ønskene og balansen står bare i rapportene i fanen Agent.
- **GitHub i dag:** Driftens Opus-agent åpner PR-er (`tools/feilretting/RUTINE.md`) med `klynge:<id>` og `tilbakemelding #N` i beskrivelsen; `klynge.py --gi-opp` åpner en sak `trenger-jonas`; `--belonn` finner flettede PR-er på `main` og kaller `agent_fixed` (takk-haillen). Repoet er offentlig: **ingen tekst fra spillerne i git** (4.22), og **ønsker og balanse går aldri til git** (Jonas 18.11.2026).
- **Risikoen:** `src/admin/`, `supabase/` og `tools/feedback/` er `hoy`; `tools/triage/` er `middels`. Alt i fase 1, 3 og 4 blir PR til Jonas.

## Grepet

Klassifisereren setter **merkelapper**, reglene regner **viktigheten**, og databasen har **saken** som egen ting med GitHub-koblingen på. Admin blir en innboks over saker, sortert etter viktighet.

## Fasene

**AT1 Saken i databasen** (`hoy`): ny tabell `fb_case` (id, type, område, alvor, `gh_kind` pr/issue, `gh_num`, `gh_state` open/merged/closed/ute, `gh_at`, viktighet) og nye kolonner på `feedback` (`case_id`, `kind`, `area`, `severity`, `importance`), alle med standardverdi (bare tillegg, «ok» i `migsjekk`). Nye RPC-er ved siden av de gamle (`agent_note2`, `agent_case_set`, `admin_cases`); `agent_note` og `admin_feedback` står urørt. Utfyllingen av de gamle radene fra prefiksene i `ai_note` er en dataendring, altså «jonas» i `migsjekk`, som Jonas kjører for hånd. Filer: `supabase/migrations/`, `supabase/functions/feedback-agent/`, `tools/feedback/agent.py`. Test: `sqltest`.

**AT2 Viktigheten på ett sted** (`middels`): `tools/triage/viktighet.py`, én ren funksjon med selvtest: alvor (5 tapt lagring, kjøp eller krasj; 3 feil; 2 forvirring eller ytelse; 1 ønske) × rekkevidde (ulike spillere, logaritmisk) × 2 i de første ti minuttene × 1,5 over 20 timer × tid (halveres etter sju dager uten ny rapport). Det følger prioriteringen i «Live-drift» i `CLAUDE.md`. `klynge.py` og notatrutinen bruker den; modellen skriver aldri en vekt selv. Test: selvtesten, sett rød.

**AT6: «Ferdig når»** (Magnus 09.12.2026: «Go ahead and go»; nøkkelen `GH_ISSUES_TOKEN` settes av Jonas, til da prøves det mot en falsk GitHub)
1. Edge Function `admin-github`: `GET` sier om nøkkelen er satt; `POST {cid, title, body}` bare for en admin med aal2 (`is_admin` med innloggingen), bare for en åpen sak uten issue. Tittelen 5–120 tegn, sammendraget høyst 3000. Uten nøkkel: 503, ingenting sendt.
2. Repoet er offentlig, så tittelen og sammendraget avvises når de gjentar seks av spillernes ord på rad (samme regel som notatene). Issuen får sammendraget og en fast linje (saken, antall rapporter og spillere, ingen tekst fra spillerne), og kobles til saken med `admin_case_gh`. Feiler koblingen, sier svaret issuens nummer, så den kobles for hånd.
3. Logikken står i `supabase/functions/_shared/issue.mjs` med enhetstester, sett røde først; `index.ts` bare kobler den til.
4. Admin: en sak uten issue får «Lag issue på GitHub» med tittelen fylt inn og et felt for sammendraget; etterpå vises lenken. Uten nøkkel står bare koblingsfeltet som i dag. Demoen gjør det samme, `admintest` dekker det, sett i begge formater.
5. Systemdokumentet og planen ajour; deployen og «ute» står i PR-en (etter flettingen, av Magnus).

**AT6, forslaget til issuetekst: «Ferdig når»** (Magnus 09.12.2026: «have an LLM look through each feedback that the case will consist of, and autogenerate a proposed issue text for me», begge veier; `ANTHROPIC_API_KEY` er ikke satt ennå, så knappen venter på den)
1. Rutinen: `agent.py drafts` gir de åpne sakene uten issue som mangler forslag eller har fått en melding siden (vasket med `agent_scrub`, uten hvem); `agent.py draft CID --text` lagrer i `fb_case.issue_draft` og nekter et forslag som gjentar seks ord på rad fra en melding. Steget står i `tools/feilretting/RUTINE.md` punkt 3.
2. Admin: sammendraget åpner med rutinens forslag og sier at det er et forslag. «Foreslå tekst» (bare når nøkkelen er satt, `GET ai`) spør `admin-github` med `{cid, draft: true}`: ett kall til Claude med sakens vaskede tekster, hver i sitt merke og merket som data; svaret sier hvilke meldinger forslaget gjentar. Det spør før det bytter ut en tekst. Ingenting sendes til GitHub av seg selv, og sendingen sjekkes som før.
3. Kontrollens funn i AT6 er rettet: sjekken ser hele tekstene (`admin_case_texts`), et nytt forsøk kobler issuen saken alt fikk, innlogging og admin før nøkkelen, typene, sifrene som i Python, tittelen kuttet til 120, og lastingen i admin går side om side.
4. Enhetstester, `sqltest`, `agent.py --selftest` og `admintest` sett røde; skjermbildene i begge formater.
5. Systemdokumentet ajour; deployen av `admin-github` og `feedback-agent` og «ute» står i PR-en.

**AT2: «Ferdig når»** (Magnus 09.12.2026: «lets begin on AT2»; ingen database, men `hoy` i `tools/ci/risiko.py` fordi `tools/feedback/agent.py` endres; lagringen av viktigheten for innboksen hører til AT5)
1. `tools/triage/viktighet.py` har vekten ett sted, med selvtest sett rød: alvor (1–5 fra skjemaet) × rekkevidde (1 + log2 av ulike spillere) × 2 i starten × 1,5 over 20 timer. Viktigheten er vekten halvert for hver sjuende dag siden den siste rapporten.
2. `klynge.py` veier hver tilbakemelding gjennom den (ingen egen regning i `classify_feedback`). Grensen for å vekke Opus (`MIN_FIX`) bruker vekten; køen og rapportens lister ordnes etter viktigheten, så ingenting gammelt faller ut av køen.
3. `agent.py note` regner `ai_score` selv av `--sev`, `--players` (hvor mange ulike spillere modellen talte) og radens spilletid. Et første notat med `--score` avvises; `RUTINE.md` punkt 3 sier det.
4. Feilklyngene fra feillista beholder sin egen vekt (økter, ikke spillere), og systemdokumentet sier hvorfor og beskriver vekten og viktigheten ett sted.

**Starten** er under én time spilt eller i veiledningen. «De første ti minuttene» kan ikke leses av rapporten: spilletiden kommer i bånd (`<1 t`), og `meta.t` er verdensklokka, ikke minutter spilt.

**AT3 Klassifisereren med fast skjema** (`middels`): notatet blir JSON etter et fast skjema (type, område fra en fast liste, alvor, «gjelder penger eller lagring», gjentakbar, kort beskrivelse uten spillerens ord, svarforslag), sjekket mot skjemaet før det lagres; nøkkelordlistene i `klynge.py` blir reserven når modellen ikke svarer. Før den stoles på: målt mot Jonas' egne statuser på de siste 100 (andelen der type og alvor stemmer). Filer: `tools/feilretting/RUTINE.md`, `tools/triage/klynge.py`, `tools/feedback/agent.py`.

**AT3, resten: «Ferdig når»** (Magnus 09.12.2026: målingen er status mot de menneskelige statusene pluss 50 meldinger han merker selv; områdelista under)
1. Skjemaet står ett sted (`tools/feedback/notatskjema.py`, med selvtest): type (`teknisk`, `ønske`, `balanse`, `ros`, `grunnstøting`, `uklar`), område fra den faste lista (navigasjon, grunnstøting, fiske, båt og utstyr, handel og økonomi, kart og verden, grafikk og ytelse, knapper og skjerm, veiledning, lagring og konto, kjøp, annet), alvor 1–5 (5 tapt lagring, kjøp eller krasj; 3 feil; 2 forvirring eller ytelse; 1 ønske), penger eller lagring, gjentakbar, kort beskrivelse uten spillerens ord, svarforslag. Et notat som ikke holder skjemaet, lagres ikke.
2. `agent.py note` tar feltene, sjekker dem og lagrer dem i `feedback.ai_meta` (ny kolonne, bare tillegg); notatteksten lages av feltene med typen som første ord, så alt som leser notatet i dag, virker som før.
3. Reglene i `klynge.py` (`classify_feedback`) fyller `ai_meta` for hver ny melding modellen ikke har notert, merket `regler`; modellens notat går foran.
4. Målt før det stoles på: statusen mot de menneskelige statusene på de siste 100 (i dag 76 %), typen mot notatene som finnes, og type og alvor mot Magnus' 50, for modellen og for reglene. Tallene står i systemdokumentet.
5. `RUTINE.md` punkt 3 bruker feltene; sqltest og selvtestene dekker det, sett røde først.

**AT4 GitHub tilbake i saken** (`middels` + `hoy` for RPC-en): Driften skriver PR- og sakstatus inn i `fb_case` hver time (`gh pr view`, `gh issue view`; `klynge.py` gjør oppslagene alt i dag), og «ute» når commiten er på `main`. Prefiksene i `ai_note` leses fortsatt, til AT1-utfyllingen er kjørt.

**AT5 Innboksen i admin** (`hoy`): fanen `tilbake` blir en liste over saker sortert etter viktighet, med merker for type, område og GitHub-status («PR #439 · flettet · ute»), filtre (type, område, status, GitHub), søk, sider i stedet for taket på 200, like rapporter samlet under saken, status og svar for flere på en gang, og «Til Jonas: ønsker og balanse» som et filter her i stedet for i rapportene. Sett i begge formater; `admintest`. Mobil-UX-malen med `ask_gemini` før og etter.

**AT5: «Ferdig når»** (Magnus 09.12.2026: «There are around 1000 reports now», «Yes please lets do it»; valgene: en sak rangeres etter sin tyngste rapport, og én blandet liste)
1. Databasen (`admin_inbox`, bare tillegg, bare admin med aal2): saker og løse rapporter i én liste, 50 per side, sortert etter viktighet: vekten (`ai_score`, fra AT2), halvert for hver sjuende dag siden den nyeste rapporten. En sak har vekten til sin tyngste rapport; en rapport uten notat teller som 2 til rutinen har notert den. Svaret har totalen, så sidene kan telles. `sqltest` dekker rekkefølgen, filtrene, sidene og hvem som når funksjonen, sett rødt.
2. Filtrene: type, område, status, GitHub (uten issue, åpen, PR, rettet) og «Til Jonas: ønsker og balanse». Søk i teksten, tittelen og notatet, og `#123` finner rapport eller sak 123. Ingen tak på 200 eller 500: alle de rundt 1000 nås med sidene.
3. Søket venter 300 ms etter siste tastetrykk før det spør databasen (debounce), og et eldre svar som kommer etter et nyere, kastes.
4. Hver rad har merker for type, område, viktighet og GitHub-status («PR #439 · flettet · ute»). Like rapporter står under saken sin. Status og svar for flere på en gang virker i den nye lista; bunkene (Ros, grunnstøtinger) og skjemaet for issuen virker som før.
5. Sett i 800×1280 og 1280×800, `admintest` sett rød. Mobil-UX-malen (tekst, kontrast, trykkflater på minst 48 px, tommelsonen, overlapp, sollys) vurderes før og etter av en fersk agent, siden Gemini ikke er satt opp. `/kontroll` før PR-en, og systemdokumentet ajour.

Rekkefølgen er AT1 → AT2 → AT3 → AT4 → AT5. AT2 kan gå først, fordi den ikke trenger databasen.

## Valgene (tatt 09.12.2026, se over)

**V1 Hvor saken og GitHub-koblingen bor.**
- **A (anbefalt):** egne kolonner og tabellen `fb_case` (AT1). Grunnen: admin kan filtrere og sortere, og ingenting står og faller med en regex.
- **B:** behold prefiksene i `ai_note` og les dem i admin. Raskest, men like skjørt som i dag.
- **C:** GitHub som sannheten (én sak per tilbakemeldingssak). Strider mot «ingen spillertekst i git» og «ønsker aldri i git».

**V2 Hvilken klassifiserer.**
- **A (anbefalt):** den Sonnet-rutinen som noterer i dag, med fast JSON-skjema og uten egen vekt. Grunnen: ingen ny leverandør eller nøkkel, ingen endring i `src/legal/`, og ingen ny kostnad.
- **B:** en liten modell (Haiku) kalt fra en Edge Function når tilbakemeldingen sendes. Merkelappene kommer med en gang, men det betyr en ny hemmelighet, en kostnad per melding og nytt i `src/legal/`, som må sjekkes.
- **C:** en lokal modell på Hetzner. Ingen tredjepart, men noen hundre rader er for lite til å lære den opp, og den er mer å drifte.

**V3 Sak på GitHub fra admin.**
- **A (anbefalt):** knappen «Lag sak» merker saken, og Driften åpner den neste time med bare notatet, aldri spillerens tekst, og bare for tekniske saker. Grunnen: admin får ingen GitHub-nøkkel, og CSP-en slipper bare til Supabase.
- **B:** en Edge Function med GitHub-nøkkel åpner saken med en gang.
- **C:** ingen knapp, bare lenkene.

## Antatt eller usikkert

- **Hvor mange tilbakemeldinger som kommer, er ikke målt per dag.** Det var 14 aktive spillere i november (4.22). Magnus 09.12.2026: «There are around 1000 reports now», og derfor ble AT5 bygd med sider og søk i databasen.
- **Hvor treffsikker klassifisereren er, er ikke målt.** Det er grunnen til målingen i AT3.
- **«Kommer» gir takk-haill før noe er rettet** (`admin_feedback_set`, `20261006140000_feedback_reward.sql`), mens `agent_fixed` gir den når rettingen er ute. Det gjelder haill og er Jonas' valg; planen endrer det ikke.
- Hva repoet blir privat betyr for regelen om ønsker i git, er ikke avgjort; planen holder regelen som den står.

## Det planen ikke gjør

Svarer ikke spillerne selv, endrer ikke hva spillerne sender (`ui/06e-feedback.js`), rører ikke takk-haillen eller betalingen, og legger ingen tekst fra spillerne i git.
