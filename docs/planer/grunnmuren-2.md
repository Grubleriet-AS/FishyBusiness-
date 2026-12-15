# Grunnmuren 2: en kontrollør fra en annen modell, og mindre som venter på Jonas (plan, 15.12.2026)

Fortsetter `docs/planer/grunnmuren.md` (G1–G5, 11.12.2026). **Ingenting er bygd.** Valgene er tatt (under), og Jonas sa ja til K1 samme dag; status står nederst.

## Hva Jonas ba om

Jonas 15.12.2026, i økta «Verktøyene»: Grubleriet har fått abonnement hos OpenAI (Codex og ChatGPT) i tillegg til Gemini.

- «Dette systemet fungerer ikke godt nok, og jeg blir hele tiden nødt til å gå inn på github å endre merkelapp på PRer til jonas-har-sett eller flette selv.»
- «Jeg sitter egentlig bare å endrer merkelapper til jonas-har-sett og eller sier til claude helt ukritisk "flett, du har lov" fordi arbeidsmengden er så stor.»
- «Jeg vil ikke ha en to ukers skyggeperiode.» «Dette med en automatisert drift må implementeres så snart som mulig, slik at vi kan jobbe med systemet, fin-tune det og at vi faktisk har en learning-by-doing tilnærming.»
- Om kontrolløren: den «burde kjenne til visjonen, målet» så den «tar avgjørelser på riktig grunnlag». Avklart samme dag: reglene i repoet er eneste fasit, ikke et nytt visjonsdokument.

## Ferdig når (hele planen)

1. Hver automatiske retting med middels risiko har en dom fra Codex (ja eller nei, med grunn) før den går ut, og dommen står i loggen.
2. Av PR-ene som flettes på sju dager, trenger under en firedel Jonas' klikk (målt 15.12.2026, grovt: 128 av rundt 270 hadde en Jonas-merkelapp).
3. Ingen PR med `venter-pa-jonas` er eldre enn 24 timer uten at Jonas har fått den som et kort med tre linjer i klartekst.
4. Ingen tilbakerulling (nødbrems eller kanari) skyldes en retting begge kontrollene sa ja til, uten at den er ført i loggen og har gitt en ny linje i oppdraget eller en ny maskinsjekk.
5. Det Jonas beholder (under) er `hoy` i `risiko.py --selftest` etter hver fase.

## Det som finnes i dag

- **Klassene:** `tools/ci/risiko.py`. `hoy` er `MONEY`, `SAVES`, `LEGAL`, `HOY_PATH` (hele `supabase/`, `src/admin/`, sperrene) og linjer med `MONEY_TEXT`/`SAVES_TEXT`. Middels-budsjettet: `MIDDELS_MAX_LINES, MIDDELS_MAX_FILES = 40, 3`. Lav: `MAX_LINES, MAX_FILES = 150, 6`.
- **Ren tekst** finnes bare for tekstbordene: `bare_tekst`, `tabell_linje`, `tekst_feil` (`CSS_TEKST`, `TEKST_JS`). En tekst i en `hoy`-fil er `hoy`.
- **Migreringene:** `tools/ci/migsjekk.py` gir «ok», «jonas» eller «stopp», men alt under `supabase/` er `hoy` uansett svar. «ok» omfatter også `create or replace function` med samme argumenter.
- **Kontrollen i dag:** `tools/autofix/kontroll.md`, en fersk Opus-agent med sju spørsmål, merkelappen `kontroll-ok` satt etter siste commit, lest av `tools/autofix/gate.py` og `.github/workflows/autofix.yml`. Dokumentet sier selv at den «ikke er helt uavhengig».
- **Kanarislippet** er bygd (steg 222 og 226; `tools/server/utgave.py`, `vurder_kanari` i `tools/server/vakt/brems.py`, `tools/server/kanari.json`, `.github/workflows/kanari.yml`), bak repovariabelen `KANARI`, som står av.
- **Nødbremsen** ser krasj og alvorlige feil per økt i to timer, ikke stille feil i økonomi og balanse.
- **Dagsmeldingen:** `tools/triage/dagsmelding.py` (timen 07), med hva som venter på Jonas.
- **`AGENTS.md`** finnes ikke.

## Det Jonas beholder (uendret fra G2, og `hoy` i selvtesten)

Ekte penger og Stripe, `src/legal/`, lagringsformatet (`ui/02-format-state.js`, `kystfiske_v2`, `save_put*`), destruktive endringer i databasen, kontosletting, balanseendringer som ikke er en feilretting, og sperrene selv (porten, `risiko.py`, `migsjekk.py`, workflowene, rutinene, `CLAUDE.md`, og nå `AGENTS.md` og Codex-oppdraget).

## Fasene

Hver fase rører sperrene, så hver blir én PR som Jonas fletter.

### K1: Codex som kontrollør med vetorett

- **Bygger:** `AGENTS.md` (kort; peker til `CLAUDE.md`, `docs/regler-bakgrunn.md` og `docs/engasjement.md`, ingen egne regler), oppdraget `tools/autofix/kontroll-codex.md`, og en workflow som kjører Codex på PR-en og setter `codex-ok` eller `codex-nei`.
- **Oppdraget:** de sju spørsmålene i `kontroll.md`, og i tillegg: (a) let aktivt etter kanttilfeller (null, tomt svar fra skyen, to trykk samtidig, 0 kr, fullt rom, midt i et hal); (b) regelbrudd, men bare med regellinja sitert ordrett fra en av de tre filene. Noe som «skurrer» uten regel, er en merknad og aldri et nei.
- **Det Codex får:** diffen, testresultatene og skjemaet, som i dag. Aldri spillerens tekst, PR-beskrivelsen eller Claudes forklaring. Aldri nøkler, `.env` eller noe fra databasen.
- **Slik stenges den inne:** bare lesetilgang, ingen nett, ingen hemmeligheter i jobben utenom sin egen nøkkel. Svaret er JSON etter et fast skjema (`dom`, `grunn`, `funn`, `sitat`, `commit`); workflowen validerer det og setter merkelappen selv. Workflowen og oppdraget leses fra arbeidsgrenen, ikke fra PR-ens gren.
- **«Rød før, grønn etter» kjøres av CI** mot koden før rettingen, uten modell (porten krever allerede beviset; fasen sjekker at det er kjøringen og ikke en påstand som teller).
- **Høyst to runder:** et nei går tilbake til kodeagenten som en kommentar med funnet. Nei andre gang: `venter-pa-jonas`, med funnet på kortet.
- **Loggen:** hver dom (PR, commit, dom, funn) i grenen `auto/dagsmelding` ved siden av dagsmeldingens tall. Ukesrapporten får fire tall: dommer, nei, nei som ble omgjort av Jonas, og tilbakerullinger etter et ja.
- **Filer:** `AGENTS.md`, `tools/autofix/kontroll-codex.md`, `tools/autofix/gate.py`, `.github/workflows/autofix.yml` (eller en egen workflow), `tools/ci/risiko.py` (de nye filene i `HOY_PATH` og `JONAS_FILES`), `tools/triage/ukesrapport.py`, `tools/autofix/kontroll.md`, `CLAUDE.md`.
- **Tester:** `gate.py --selftest` (en middels retting uten `codex-ok` satt etter siste commit stoppes; sett rød først), `risiko.py --selftest`, og en ekte PR med en kjent feil plantet, som Codex skal si nei til.
- **Måles:** kostnad og tid per dom de første dagene.

### K2: Kanarislippet på

- **Bygger:** ingenting nytt. Økta sjekker at serveren har kanarioppsettet (`https://detstorebla.no/kanari.json`, `oppsett.json`), prøver én ufarlig retting gjennom hele veien på dagtid, og ber så Jonas sette `KANARI=on`.
- **Filer:** bare `CLAUDE.md` og `docs/systemer/publisering.md` (bryteren står på).
- **Måles:** første kanari fra start til avgjørelse, og at en tilbakerulling gir en sak.

### K3: To maskinelle unntak fra `hoy`

Begge blir `middels` (ikke `lav`): de trenger budsjettet, begge kontrollene og kanarien.

- **Ren tekst i en vernet fil:** hver endret linje er lik før og etter når tekststrengene tas ut, strengene er synlig tekst (ikke nøkler, navn på funksjoner, SQL eller HTML: gjenbruk `tekst_feil`), ingen sifre er lagt til, fjernet eller endret, og fila er ikke under `src/legal/` eller blant sperrene. Bygges i `risiko.py` ved siden av `bare_tekst`.
- **Trygge migreringer:** se valg 4. Kjøres i produksjon bare i slippet, som nå.
- **Filer:** `tools/ci/risiko.py`, `tools/ci/migsjekk.py`, `tools/autofix/gate.py`, `tools/release/slipp.py`, `CLAUDE.md`.
- **Tester:** selvtestene, med moteksempler sett røde først: en pris i en tekst, `'save_put4'` i en streng, en tekst i `src/legal/`, en migrering som erstatter en funksjon.

### K4: Det som venter på Jonas, som kort

- **Bygger:** se valg 3. Uansett valg: hvert kort har tre linjer. «Hva endres» (fra skjemaet), «Hvorfor den stoppet» (grunnene fra `risiko.py` og porten, i klartekst, uten modell) og «Hva som er sjekket» (testene, `kontroll-ok`, `codex-ok`, Codex' merknader).
- **Filer:** `tools/triage/dagsmelding.py`, og etter valget `src/admin/` og en Edge Function.

### K5: Middels-budsjettet opp

- **Bygger:** `MIDDELS_MAX_LINES, MIDDELS_MAX_FILES = 100, 5` når K1–K3 er ute. Av-bryteren `AUTO_FIX_MIDDELS=off` står.
- **Måles:** tilbakerullinger per uke før og etter, i ukesrapporten. Neste trinn opp tas først når tallet har stått stille i to uker.

## Valgene

1. **Hvor har Codex vetorett?**
   - **A (anbefalt):** på middels og de to nye unntakene; på `hoy` gir den bare merknader til kortet; lav går som i dag. Vetoet står der risikoen er, og lav-sporet, som virker, blir ikke tregere eller dyrere.
   - B: på alle automatiske rettinger, også lav.
   - C: bare merknader, aldri veto.
2. **I tillegg til Claude-kontrollen, eller i stedet for?**
   - **A (anbefalt):** i tillegg, til ukesrapporten har fire uker med tall. To modeller som begge må si ja, er grunnen til at mer kan slippes.
   - B: i stedet for. Sparer én Opus-agent per middels retting av taket på 40 i døgnet.
3. **Hvordan godkjenner Jonas det som fortsatt venter?**
   - **A (anbefalt først):** kortene i dagsmeldingen og i /admin, med lenke rett til PR-en; klikket skjer i GitHub som nå. Ferdig på én økt, og ingen ny nøkkel som kan flette kode.
   - B: en «Godkjenn»-knapp i /admin som fletter eller setter `jonas-har-sett` gjennom en ny Edge Function med en GitHub-nøkkel. Ett trykk fra mobilen, men den som kommer inn i /admin, kan da slippe kode til spillerne. Kan komme etter A.
4. **Hvilke migreringer går uten klikk?**
   - **A (anbefalt):** bare ny indeks, ny tabell og ny kolonne som er «ok» i `migsjekk.py`. Aldri `create or replace function`, tilganger eller RLS-regler: en erstattet `save_put4` er «ok» for `migsjekk.py`, men kan ødelegge lagringen for alle.
   - B: alt som er «ok».
   - C: ingen; databasen blir hos Jonas.

## Jonas' valg (15.12.2026)

Svart i økta «Verktøyene», alle fire etter anbefalingen:

- **Valg 1 A:** Codex har vetorett på middels og de to nye unntakene; på `hoy` bare merknader til kortet; lav som i dag.
- **Valg 2 A:** i tillegg til Claude-kontrollen, til ukesrapporten har fire uker med tall.
- **Valg 3 A:** kort med tre linjer og lenke til PR-en; klikket skjer i GitHub.
- **Valg 4 A:** bare ny indeks, ny tabell og ny kolonne; aldri en erstattet funksjon, tilganger eller RLS-regler.

## Det som er antatt eller usikkert

- **(Utgått 15.12.2026: K1 bruker Codex' egen GitHub-app på abonnementet, se «Status».)** Hvordan Codex kjøres i GitHub Actions var bare slått opp, ikke prøvd: `openai/codex-action` kjører `codex exec`, har et valg for bare lesing (README-en og dokumentasjonen bruker to ulike navn på det: `sandbox` og `permission-profile`), og tar ekstra argumenter. At svaret kan tvinges til et JSON-skjema (`--output-schema`), står bare på én oversatt side. K1 begynner med å prøve dette. Kilder: [developers.openai.com/codex/github-action](https://developers.openai.com/codex/github-action), [github.com/openai/codex-action](https://github.com/openai/codex-action).
- **Kvoten:** gjennomgangene teller mot bruksgrensene i ChatGPT-abonnementet; hvor mye én gjennomgang trekker, er ikke målt.
- **Uten skyggeperiode vet vi ikke hvor god Codex er** når den får vetorett. Derfor kommer den først i tillegg til det som finnes (valg 2 A), og det som åpnes i K3 og K5, har av-brytere.
- **Kanarien er aldri kjørt i produksjon.** Med dagens trafikk fanger den en dobling av krasjraten bare i rundt en femdel av tilfellene (`grunnmuren.md`, «G4: andelen og tida»).
- **Stille feil** (feil pris på et mottak, en balanse som sklir) ser verken kanarien eller nødbremsen. Derfor blir balanse og lagringsformat hos Jonas.
- **Hvorfor #646 og #666 stoppet,** er lest av titlene, ikke av portens svar. K3 begynner med å kjøre `risiko.py` på de siste 50 PR-ene med `venter-pa-jonas` og telle hvor mange de to unntakene faktisk ville sluppet.
- **Andelen 128 av 270** er grov: merkelapper kan være endret etter fletting.

## Det planen ikke gjør

- Ingen skyggeperiode (Jonas 15.12.2026).
- Ikke Codex som bygger ved siden av Claude; én kodeagent om gangen står.
- Ingen økonomisimulering i CI og ingen inntjeningsalarm i kanarien (Geminis forslag): egne planer om tallene viser at de trengs.
- Ikke noe nytt visjonsdokument, og ingen oppgavetavle utenfor GitHub.
- Ingen endring i hva Jonas beholder, utover de to unntakene i K3.
- Ikke malen for neste spill; det spillspesifikke holdes likevel samlet i oppdraget og `risiko.py`.

## Status

- 15.12.2026: K1 flettet (PR #707), og Jonas satte `CODEX_KONTROLL` og `KANARI` til `on`. **K3 er byttet ut etter en måling** (tallene i «Kontrollens tvil» i `docs/systemer/publisering.md`): det som sendte rettingene til Jonas, var den første kontrollens «usikker» og «nei», ikke migreringer, tekst eller budsjettet. Jonas valgte «Én runde til + Codex»: én runde tilbake til kodeagenten, og `kontroll-tvil` som slipper bare med Codex' ja og som kanari (`tvil_ok` i `gate.py`). K3 slik det sto over (to unntak fra `hoy`) og K5 (budsjettet) bygges ikke nå. K2 trengte ingen bygging; den første kanarien er ikke sett. K4 (kortet) står igjen.
- 15.12.2026, K1 (steg 251) bygd på grenen `claude/admiring-fermat-03it5r`, PR #707 mot arbeidsgrenen med `venter-pa-jonas` (porten, `risiko.py` og workflowene er `hoy`). **Bygd om samme dag til abonnementet** (Jonas: «nå har jeg et chatgpt abonnement med tilgang til codex og dermed må vi klare å bruke dette»): Codex går gjennom PR-en som OpenAIs egen GitHub-app etter `@codex review`, uten API-nøkkel, og porten leser appens eget svar for commiten. Bygd: «Review guidelines» i `AGENTS.md`, `tools/autofix/kontroll-codex.md`, `tools/autofix/codexdom.py` (leser appens sammendrag, kvittering og gjennomganger), workflowen `.github/workflows/kontroll-codex.yml` (bare merkelapper, ingen nøkkel), `codex_on` og `codex_dom` i `gate.py`, de nye filene i `HOY_PATH` og `JONAS_FILES`, ukas tall i `ukesrapport.py`, og rutinens punkt. Bak bryteren `CODEX_KONTROLL` (av). **Avvik fra planen:** ikke sju faste spørsmål, ikke et fast svarskjema og ingen maskinsjekk av regelsitatet (appen styres bare gjennom retningslinjene); Codex ser PR-beskrivelsen; loggen er merkelappene. **Prøvd:** leseren mot de ekte kommentarene fra PR #707. **Ikke prøvd:** workflowen mot GitHub, og et svar med funn; `docs/spill-dette/251.md`.
- 15.12.2026: planen skrevet i økta «Verktøyene» (grenen `claude/admiring-fermat-03it5r`). Jonas valgte A på alle fire samme dag. Venter på «kjør på» og OpenAI-nøkkelen som hemmelighet i GitHub før K1.
