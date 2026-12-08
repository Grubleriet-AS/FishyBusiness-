# Admin: tilbakemeldingene som innboks, koblet til GitHub (plan 08.12.2026)

Magnus 08.12.2026: «Look into improving Det Store Blå admin pages: streamline/automate the feedback page (look & feel + how it connects to GitHub issues). Consider using a classifier LM with rule-based importance scoring.»

Status: **venter på valgene og «kjør på».** Ingenting er bygd.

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

**AT3 Klassifisereren med fast skjema** (`middels`): notatet blir JSON etter et fast skjema (type, område fra en fast liste, alvor, «gjelder penger eller lagring», gjentakbar, kort beskrivelse uten spillerens ord, svarforslag), sjekket mot skjemaet før det lagres; nøkkelordlistene i `klynge.py` blir reserven når modellen ikke svarer. Før den stoles på: målt mot Jonas' egne statuser på de siste 100 (andelen der type og alvor stemmer). Filer: `tools/feilretting/RUTINE.md`, `tools/triage/klynge.py`, `tools/feedback/agent.py`.

**AT4 GitHub tilbake i saken** (`middels` + `hoy` for RPC-en): Driften skriver PR- og sakstatus inn i `fb_case` hver time (`gh pr view`, `gh issue view`; `klynge.py` gjør oppslagene alt i dag), og «ute» når commiten er på `main`. Prefiksene i `ai_note` leses fortsatt, til AT1-utfyllingen er kjørt.

**AT5 Innboksen i admin** (`hoy`): fanen `tilbake` blir en liste over saker sortert etter viktighet, med merker for type, område og GitHub-status («PR #439 · flettet · ute»), filtre (type, område, status, GitHub), søk, sider i stedet for taket på 200, like rapporter samlet under saken, status og svar for flere på en gang, og «Til Jonas: ønsker og balanse» som et filter her i stedet for i rapportene. Sett i begge formater; `admintest`. Mobil-UX-malen med `ask_gemini` før og etter.

Rekkefølgen er AT1 → AT2 → AT3 → AT4 → AT5. AT2 kan gå først, fordi den ikke trenger databasen.

## Valgene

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

- **Hvor mange tilbakemeldinger som kommer per dag nå, er ikke målt i denne planen.** Det var 14 aktive spillere i november (4.22). Med få rader kan AT5 være mer enn behovet; da er AT1–AT4 og en enklere liste nok.
- **Hvor treffsikker klassifisereren er, er ikke målt.** Det er grunnen til målingen i AT3.
- **«Kommer» gir takk-haill før noe er rettet** (`admin_feedback_set`, `20261006140000_feedback_reward.sql`), mens `agent_fixed` gir den når rettingen er ute. Det gjelder haill og er Jonas' valg; planen endrer det ikke.
- Hva repoet blir privat betyr for regelen om ønsker i git, er ikke avgjort; planen holder regelen som den står.

## Det planen ikke gjør

Svarer ikke spillerne selv, endrer ikke hva spillerne sender (`ui/06e-feedback.js`), rører ikke takk-haillen eller betalingen, og legger ingen tekst fra spillerne i git.
