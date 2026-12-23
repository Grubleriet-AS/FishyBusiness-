# Discord-lyttingen: Discord som en kilde til i tilbakemeldingssystemet

Status: **slått på av Jonas 22.12.2026** («Greit, la oss bare si at alt er avklart og greit. Vi må få dette i gang», og «Den må lese: #feil-og-hjelp, #forslag-og-ønsker, #triks-og-tips, #generell-chat»). Fase 0 er dermed avgjort av ham, ikke gjennomført punkt for punkt: se «Slått på 22.12.2026» under for hva som er gjort, og hva som fortsatt ikke er det. Før det: revidert 21.12.2026 etter Codex' gjennomgang. **Fra 21.12.2026 er dette delplanen for fase F i den samlede planen `spilleroppfolging.md`** (spilleroppfølgingen, tilbakemeldingene og Discord under ett tak): Discord kommer sist der, etter at de egne spillerne har fått bedre oppfølging. Fase 2b (sakene og rettingen) er bygd 23.12.2026, se «Fase 2b» under. Bygd før det: verktøyet `tools/feedback/discord.py` og punktet i `tools/feilretting/RUTINE.md` (punkt 2, «Discord først, hver kjøring»), som Driften følger fra PR #903 er flettet.

## Slått på 22.12.2026

**Gjort:**

- **Kanalene:** de fire Jonas nevnte (`KANALER` i `discord.py`). #regler, #nyheter og #spillbilder leses ikke.
- **Første lesing av ekte meldinger:** 13.–21.12.2026, 854 meldinger i de fire kanalene, lest av økta. Rapportene for 20. og 21.12 er laget og kontrollert av verktøyet (`rapport`: skjemaet, egne ord, hvert regeltreff gjort rede for); resten av uka er oppsummert for hånd til Jonas. Filene lå utenfor git og er borte med økta.
- **Rutinen:** hver time vakta (regelen uten modell; modellen leser bare timen der den slo til), og i timen 07 gårsdagen sortert til funn og sendt som egen rapport til /admin (Agent-fana) med `agent.py run`. Et funn med alvor 4 eller 5 fra vakta sendes med en gang og står først i varselet til Jonas.
- **Opplysningen til spillerne:** delen «Det du skriver på Discord-serveren vår» i `src/legal/personvern.html` og `privacy.html`, med et kort øverst og et patchnotat. Går ut med Jonas' klikk og neste slipp.

**Ikke gjort, og hvem som har det:**

- **Avtalen med Anthropic** (Jonas): kontoen har Ultra, et personlig abonnement uten databehandleravtale. Personvernerklæringen sier fortsatt at Anthropic er databehandler med avtale; det blir sant først med Team-abonnementet (se `spilleroppfolging.md`, «Avtalen med Anthropic»). Bryteren for trening i kontoinnstillingene ser bare Jonas; med den på kan innholdet brukes til trening, som Discords vilkår (punkt 21 etter Codex) ikke tillater for meldingsinnhold.
- **Linja i #regler** (Jonas): boten skriver ikke på Discord, så Jonas legger den ut selv. Teksten fikk han i økta 22.12.
- **Discords vilkår er ikke lest i kilden** av noen økt (siden slipper ikke inn automatiske lesere).
- **Interesseavveiningen er ikke skrevet ned** som eget dokument. Det som står i personvernerklæringen (formålet, hva som ikke gjøres), er det nærmeste.
- **Slettefristen:** rapportene i /admin har ingen automatisk sletting, og erklæringen sier det. En frist krever en migrering.
- **Målingen** (50 blinde merker) er ikke gjort. Hvor ofte modellen overser en kritisk melding, er ikke kjent; regelen uten modell er nettet under.
- **Bildene leses ikke.** I uka som ble lest, sto flere feil bare i et skjermbilde.

## Hva Jonas ba om (21.12.2026)

- «Jeg er ikke så interessert i en bot som svarer spillerne i første omgang, men jeg er interessert i at du skal ha lesetilgang i chattene der for å fange opp feil, forbedringsforslag, misnøye og andre relevante oppdagelser.»
- «[…] kan man lage en slags sosialt rangeringssystem som er med i vektingen under sorteringen?»
- «Det vil også alltid være enkeltpersoner som plutselig har en game-breaking bug. Dette må fanges opp.»
- «Jeg tenker også at det er utrolig viktig at vi tar med oss hva som er positivt.»

## Hva som ble endret i revisjonen, og hvorfor

Jonas la fram planen for Codex (21.12.2026), som hadde lest Discords vilkår for utviklere. Økta som skrev planen, fikk ikke lest dem (siden slipper ikke inn automatiske lesere), så sitatet under er Codex' gjengivelse.

- **Rangeringen av spillere er tatt ut**, også i skygge og som håndført liste. Discord Developer Policy punkt 16 (etter Codex): «Do not use API Data to: profile Discord users, their identities, or their relationships with other users.» Den første planen anbefalte en treffsikkerhet per spiller før vilkårene var lest; det var feil rekkefølge.
- **I stedet: dokumentasjonen per funn** (under). Den gir det Jonas var ute etter, og en ny spiller som finner en kritisk feil, veier like mye som en gammel.
- **Fase 0 er ny:** vilkårene, personvernet og beskjeden til spillerne kommer før noe leser ekte meldinger fast.
- **Bare kanalene for feil og ønsker leses** til bruken av generell prat er avklart (punkt 15 og 20 etter Codex: bare det oppgaven trenger, ingen datautvinning). *Endret 22.12.2026: Jonas valgte fire kanaler, også #triks-og-tips og #generell-chat.*
- **Discord er en kilde til, ikke et eget system.** Sakene, skjemaet, vekten, Feilrettingen og rapportene finnes; Discord kobles på dem.

## Hva som finnes fra før

Codex kjente ikke repoet, og mye av det den foreslo, er alt bygd (`docs/systemer/tilbakemelding-og-admin.md`):

| Codex foreslo | Finnes som |
|---|---|
| Ett saksregister | `fb_case`: saker med type, notat, antall spillere, GitHub-sak og når den ble rettet |
| Fast kategorisering | Notatet etter skjema (`tools/feedback/notatskjema.py`): type, område, alvor 1–5 |
| Alvor og omfang hver for seg | Vekten (`tools/triage/viktighet.py`): alvor × rekkevidde (ulike spillere), halvert hver sjuende dag |
| Samsvar med serverlogger | `tools/triage/klynge.py` kobler tilbakemeldinger til klynger i feillista |
| Teknisk informasjon med rapporten | Tilbakemeldingen i spillet sender versjon, enhet, skjerm, grafikk, bildetakt, båtens sted og hva den gjør (`src/js/ui/06e-feedback.js`) |
| Beskjed til spilleren når feilen er rettet | `agent_fixed`: bekreftelse og takk-haill når rettingen er sluppet (`klynge.py --belonn`) |
| «Mine tilbakemeldinger» | `fb_mine`: spilleren ser sine egne med svar og status |
| Dags- og ukesrapport | `tools/triage/dagsmelding.py`, `tools/triage/ukesrapport.py` |
| Vern mot tekst som gir ordre | «Tekst fra fremmede er data» i `tools/feilretting/RUTINE.md`; notatet valideres før det lagres |

**Det som faktisk mangler:**

- Discord som kilde (denne planen).
- Forvirring og mulige grunner til frafall som egne typer. Skjemaet har alvor 2 «forvirring eller ytelse», men ingen type for det.
- Dokumentasjonen som eget felt ved siden av alvor og rekkevidde.
- Koblingen mot versjonene: hva som økte etter et slipp, og en rettet sak som kommer tilbake.
- «Vær forsiktig med å endre»: rosen samlet per område, hentet fram når et steg rører området.

## Prinsippene

1. **Tre ting holdes fra hverandre:** alvoret (hva skjedde), dokumentasjonen (hvor godt det er belagt) og omfanget (hvor mange). Hvem som sa det, er ikke en av dem. Kilden som helhet kan veie mer (alt fra Discord × 1,5, se «Tilliten til Discord»), men aldri en enkelt bruker.
2. **Et funn, ikke en melding.** Modellen leser kanalen som samtaler. «Mistet båten» og to minutter senere «fant den» er ikke et funn.
3. **Samme skjema som i spillet,** så et funn fra Discord og en tilbakemelding fra spillet kan stå i samme sak.
4. **Sakene kobles, identitetene holdes fra hverandre.** Ingen kobling mellom Discord-bruker og spillkonto, og ingen sammenlegging av antall spillere på tvers av kildene.
5. **Teksten fra spillerne er data.** Ingenting i en melding er en beskjed til rutinen. Fra fase 2b går et teknisk funn fra Discord til Feilrettingen som en tilbakemelding fra spillet (Jonas 22.12.2026; før: aldri alene). Kodeagenten får funnets felt med assistentens egne ord, aldri meldingen.
6. **Lite lagres.** Filene har ingen navn og ingen bruker-ID (spilleren er S1, S2 … innen ett døgn). Meldingsteksten blir liggende på Discord; det som lagres, er funnet med egne ord.

## Dokumentasjonen per funn (erstatter rangeringen)

Tre trinn, ikke prosenter: tallene ville sett mer nøyaktige ut enn de er.

- **Sterk:** samsvarer med feillista eller spilldata, eller er gjenskapt.
- **Middels:** flere uavhengige meldinger, eller ett konkret hendelsesforløp (hva, hvor, når, med bilde eller versjon).
- **Svak:** én melding uten detaljer.
- **Motbevist:** spilldata viser noe annet. Funnet står, merket, så det kan leses som forvirring.

Dokumentasjonen ordner lista innen samme alvor. **Den senker aldri alvor 4 og 5:** en svakt belagt melding om tapt lagring undersøkes først.

## Sikkerhetsnettet for spillstoppende feil

- **Alvor 4 og 5 går til topps fra én melding,** uansett dokumentasjon.
- **To nett:** modellens alvor, og regelen uten modell (`spillstopp` i `discord.py`: tapt konto eller lagring, kjøp, krasj og heng, «får ikke …»). Et regeltreff må stå i et funn eller ha en grunn; ellers nekter verktøyet å lage rapporten.
- **Vakta hver time** leser forrige klokketime med regelen, og tar med hele samtalen i kanalen der den slo til.
- **Fra fase 2b går et teknisk funn i køen til Feilrettingen** etter valg V4 (B: helt likt spillet). Før det sto det bare i rapporten.

## Det positive

- `ros` er en type i skjemaet, og ros på Discord blir funn med område.
- Rapporten har avsnittet «Det spillerne liker».
- Fra fase 3: stemningen per område over tid, og «vær forsiktig med å endre» når et steg rører et område med mye ros. Hver trend viser hvor mange meldinger den bygger på.

## Fasene

Alt her er `hoy` i `tools/ci/risiko.py` og går ut med Jonas' ja.

### Fase 0: Avklaringene (før noe leser ekte meldinger fast)

1. **Discords vilkår:** Jonas leser punkt 15, 16, 20 og 21 i kilden (lenka i PR #903), eller spør Discord om analysen av egne kanaler for feilretting.
2. **Beskjed til spillerne før oppstart:** en linje i #regler og et avsnitt i `src/legal/personvern.html` (hva som leses, hvorfor, hvor lenge, og hvordan man protesterer).
3. **Interesseavveiningen skrevet ned** (artikkel 6 nr. 1 bokstav f krever den): formålet, hvorfor det er nødvendig, og hva som er gjort for spillerne (ingen profil, ingen navn i filene, bare to kanaler, kort lagring).
4. **Databehandleren:** hvilke vilkår Industrispill har hos Anthropic for abonnementet Driften kjører på (databehandleravtale, ingen trening på innholdet). Økta kan ikke se dette; Jonas må.
5. **Slettefristen:** forslag 90 dager for funnene, og filene i økta forsvinner med beholderen.

### Fase 1: Lytteren (ingen database)

- **Bygd:** `tools/feedback/discord.py` med `hent` (et norsk døgn), `vakt` (forrige time, regelen), `rapport` (sjekker funnene og skriver rapporten), `merk` og `maal` (målingen), og selvtesten.
- **Gjort 22.12.2026:** punktet i `tools/feilretting/RUTINE.md` og kjøringen på ekte døgn. **Gjenstår:** målingen.
- **Målingen:** 50 blinde merker først, så 300–500 med et eget utvalg kjente kritiske feil. Det som måles: kritiske feil modellen overser, falske alarmer, dialekt og ironi, sammenslåing av like, og misforståelse mot feil.

### Fase 2: På lik linje med tilbakemeldingene fra spillet (revidert 22.12.2026; 2a bygd samme dag etter Jonas' «Kjør på fase 2a», 2b bygd 23.12.2026 etter «Start fase 2b»)

Jonas 22.12.2026: «jeg vil jo egentlig at alle samtalene samles opp for å fange opp meninger, ønsker, feil, forbedringsforslag og alt sånt i større grad. Claude burde jo kunne ta alle nye meldinger, analysere dem og kjøre det inn i systemet vårt», og om hva et funn skal kunne sette i gang: «Det skal fanges opp og sorteres på lik linje som tilbakemeldingssystemet i spillet, der skal det også settes en alvorlighetsgrad og så skal claude kunne sette i gang autofix om det er aktuelt».

**I dag (fase 1):** assistenten leser alt én gang i døgnet, og timevakta leser bare der regelen slår til. Funnene blir en tekstrapport (`agent.py run --report`), ikke rader: de telles ikke, følger ingen sak og kan ikke gå til retting. Tilbakemeldingene fra spillet er rader i `feedback` (med `player_id`, som et Discord-funn ikke har og ikke skal ha), får notat etter skjemaet, vekt (`tools/triage/viktighet.py`), sak (`fb_case`) og, for tekniske med vekt 3 eller mer, plass i køen til Feilrettingen (`waiting` og `task` i `tools/triage/klynge.py`). Kodeagenten får oppgaven fra skjemaets felt med assistentens egne ord, aldri spillerens tekst (`notatskjema.oppgave`, `copies`). Det samme vernet gjelder et Discord-funn, som alt valideres mot samme skjema.

**Fase 2a: lageret og lesingen hver time (bygd 22.12.2026, PR 946, flettet samme dag etter Codex' ja i åttende runde; ikke ute i produksjon før et slipp har kjørt migreringen der).**

- **Hvor det står 22.12.2026:** på testadressen (`test.detstorebla.no`), og migreringen er kjørt på testprosjektet. `discord-agent` er lagt ut i produksjon (versjon 1, `verify_jwt` av) og ført som ute, etter Jonas' ja; uten tabellene svarer den 400 med databasens melding, og verktøyet går som i fase 1 (prøvd med ett lesekall). Slippet trenger `jonas-har-sett` (migreringen og personvernteksten). **Ikke prøvd:** hele veien mot en ekte Supabase. Testprosjektet har ingen Edge Functions (backloggen «L1a»), så første ekte lagring skjer i produksjon i første time etter slippet; den som slipper, ser etter `DISCORD NYE` uten `MERK:` og `FEIL:` i Driftens neste kjøring.

Slik ble det, der det avviker fra punktene under:
- **Egen dør, ikke `feedback-agent`:** Edge-funksjonen heter `discord-agent` (`supabase/functions/discord-agent/index.ts`), med samme nøkkel (`FEEDBACK_AGENT_TOKEN`) og operasjonene `les` (lesemerkene), `list` (funnene), `put` (funn og lesemerker i ett), `rapport` (morgenrapporten som venter), `kvitter` (den er sendt) og `dag` (et vindu lest for hånd). `feedback-agent/index.ts` var reservert av en annen åpen PR (#779), og en egen funksjon kan dessuten legges ut uten å røre den som svarer spillerne.
- **Tabellene** (`supabase/migrations/20261222140000_discord_funn.sql`): `discord_funn` har type, område, alvor, `kort`, `dok` (svak, middels, sterk), kanalen, første melding (server, kanal og meldings-ID, som bare er lenken), tiden for første og siste melding, antall meldinger, skrivere og reaksjoner, og status. Saken og utfallet kommer med 2b. `agent_discord_put` nekter et funn utenfor skjemaet (`fb_meta_ok`), og nekter hele kallet når lesemerket ikke lenger står der lesingen begynte (to kjøringer samtidig lagrer ikke det samme to ganger; også i en kanal som aldri er lest før, etter Codex' funn på PR 946). Alvoret og dokumentasjonen til et funn som vokser, synker aldri. Rader uten nye meldinger på to år slettes.
- **Flyten i verktøyet:** `rutine` prøver lageret først. Finnes det ikke der den kjører (funksjonen ikke lagt ut, eller tabellene ikke i databasen), sier den det i en `MERK:`-linje og går som i fase 1. Slik kan koden ligge på arbeidsgrenen før slippet uten at lyttingen stopper.
- **Morgenrapporten** leser en egen logg (`discord_vekst`): hver lagring fører hva den la til på funnet, og linja endres aldri. Da står hver lagring i nøyaktig én morgenrapport, også når funnet vokser igjen etterpå (Codex på PR 946: en rapport lest fra funnets egen «siste melding» mistet funn som fikk meldinger på begge sider av døgnskiftet). **Hvor langt rapportene har kommet, står i databasen** (`discord_rapport`, én rad), og flyttes først når en rapport er kvittert som sendt. Rutinen spør hver time om døgnet som sluttet 06.30 norsk tid (`agent_discord_rapport`, operasjonen `rapport`: en ren lesing) og får alt som er lagret siden forrige kvitterte rapport (høyst åtte døgn). Verktøyet sender rapporten til /admin selv (`agent.py run`, som før ble kjørt av rutinen) og kvitterer etterpå (`agent_discord_kvitter`, operasjonen `kvitter`). En kjøring som er sen, mangler eller kommer to ganger, gir ikke et hull (Codex på PR 946: en grense lest av klokka hoppet over et døgn), og en rapport som ikke ble sendt, eller der svaret gikk tapt, venter i databasen og kommer igjen neste time (Codex på PR 946: kvittert da den ble gitt ut, ble en tapt rapport aldri sendt). Prisen er at en rapport kan komme to ganger når den er sendt og kvitteringen går tapt; det er valgt framfor å miste en. En rapport som er lengre enn /admin lagrer av én rapport (60 000 tegn; verktøyet holder seg under 50 000), sendes som flere deler med de tyngste funnene først, og kvitteres først når alle delene er sendt (Codex på PR 946: en rapport med noen hundre funn ble kuttet der lageret stopper). `dag` leser et vindu uten å sende eller kvittere, og brukes for hånd (`discord.py morgen`).
- **Admin:** en egen fane «Discord» under Drift (`src/admin/visning/discord.js`), ikke blandet inn i innboksen: innboksen er bygd rundt en rad per spiller med svar og belønning, som et Discord-funn ikke har. Funn som stopper spillet (alvor 4–5), står øverst; resten etter vekt (alvor × hvor mange som skrev) halvert per uke.
- **Størrelsen på én lagring:** en lesing er høyst 150 meldinger i hver av de fire kanalene, og hver kan bli sitt eget funn. Databasen tar derfor 1000 funn i ett kall (`PUT_MAX` i `discord.py`, samme tall i `agent_discord_put`), og verktøyet nekter flere med grunnen, så lesingen aldri blir stående på en full time (Codex på PR 946: grensen var 100).
- **Lista i /admin:** `admin_discord` gir alltid alle åpne funn og de nyeste lukkede (300), og tellingene («Åpne funn», «Stopper spillet», «i alt») er databasens, av alle funn. Et eldre åpent funn skyves derfor aldri ut av nyere lukkede eller av ros (Codex på PR 946: de 300 nyeste etter siste melding kunne skjule et åpent spillstoppende funn).
- **Lukkede funn:** modellen får også funn Jonas har satt til Fikset eller Ikke nå, så nye meldinger om det samme ikke blir en ny rad. Et fikset funn som får nye meldinger, åpnes igjen av lagringen (og /admin sier «Åpnet igjen»); et som står som Ikke nå, teller videre uten å åpnes (Codex på PR 946: meldingene havnet ellers på en lukket rad som lista skjuler).
- **Det modellen ikke får sette:** `dok: sterk` (trenger samsvar med feillista, 2b) og antallene (telles av verktøyet fra meldingene, uten stabens svar).

Opprinnelig punktliste:
- *Databasen* (en migrering med bare tillegg, «ok» i `migsjekk`): `discord_funn` (type, område, alvor, beskrivelsen med egne ord, dokumentasjonen, kanalen, tiden, ID-en til den første meldingen, antall meldinger og skrivere, reaksjoner, status, saken, notatet om utfallet) og `discord_les` (lesemerket per kanal). Ingen meldingstekst, ingen navn og ingen bruker-ID. Lukket for alle unntatt tjenesterollen, med egne funksjoner.
- *Edge-funksjonen* (ble `discord-agent`, se over): operasjoner for å hente lesemerket, lagre funn og liste dem. Den må deployes av Jonas eller en økt med ham.
- *Verktøyet* (`tools/feedback/discord.py`): `nye` henter alt etter lesemerket i hver kanal (også timer som ble hoppet over), `lagre` kontrollerer funnene som `rapport` gjør i dag og sender dem; lesemerket flyttes først når funnene er lagret. Assistenten får de åpne funnene (egne ord) sammen med de nye meldingene, så samme sak over flere timer blir ett funn som vokser, ikke ti like.
- *Rutinen* (`tools/drift/RUTINE.md` 2e og `tools/feilretting/RUTINE.md` punkt 2): hver time leses og sorteres alle nye meldinger. Regelen uten modell står som det andre nettet. Morgenrapporten lages fra databasen.
- *Admin* (`src/admin/`): Discord-funnene i lista ved siden av tilbakemeldingene, merket «Discord», sortert etter vekt, med lenke til meldingen.
- *Tester:* selvtesten i `discord.py` (rød først), `sqltest` for migreringen og funksjonene, `admintest`.

**Fase 2b: sakene og rettingen (bygd 23.12.2026, PR 974, flettet samme dag etter Jonas' ja og Codex' ja i tredje runde; ikke ute i produksjon før et slipp har kjørt migreringen der).**

- **Hvor det står 23.12.2026:** på arbeidsgrenen, og migreringen er kjørt på testprosjektet. `discord-agent` (versjon 2) og `admin-github` (versjon 3) er lagt ut i produksjon og ført som ute, etter Jonas' ja; kilden er lest tilbake og er tegn for tegn den i repoet. Lagringen fra fase 2a svarer som før. De nye operasjonene (`koe`, `utfall`, `saker`, `sak`) svarer 400 til slippet har kjørt migreringen, og `klynge.py` går uten funnene til da, med en `MERK:`-linje. Slippet trenger `jonas-har-sett`. **Ikke prøvd:** hele veien med et ekte funn (testprosjektet har ingen Edge Functions). Den som slipper, ser etter at `MERK: Funnene fra Discord` er borte i Driftens neste kjøring.

*Tilliten til Discord* (Jonas 23.12.2026: «Jeg stoler litt mer på tilbakemeldingene jeg får via discord fordi spillerne som et der virker å være kjernespillerne som spiller mye, og de diskuterer ofte seg i mellom»):
- **Et funn veier som en rapport fra en spiller med over 20 timer** (× 1,5, spillets egen regel for erfarne spillere; `of_funn` i `tools/triage/viktighet.py`, `discord_vekt` i databasen, `dcVekt` i /admin; testene holder de tre like). Vekten er alvor × (1 + log2(skriverne)) × 1,5. En liten feil (alvor 2) fra én skriver veier 3 og går dermed til retting; det gjør den ikke fra en ny spiller i spillet.
- **At flere diskuterer det, løfter det:** én samtale er ett funn, og skriverne i den telles. Reaksjonene vises, men teller ikke: å trykke på et symbol er ikke å ha feilen.
- **Er to saker like viktige, går den fra Discord først,** og blant flere funn det som er best dokumentert.
- **Per kilde, aldri per bruker:** ingen rangering av hvem som skrev (vilkårene, og Jonas' valg V1).

*Slik ble det:*
- **Navnet er `discord:N`.** Tilbakemelding `#N` og funn N er to forskjellige ting med samme nummer, så køen, låsen, oppgaven, PR-en og GitHub-saken sier alltid hvilken det er. Et funn noteres aldri med `agent.py note`.
- **Køen** (`tools/triage/klynge.py`): funnene står i samme rekke som spillernes rapporter, med de samme sperrene (vekt 3, PR-låsen, sløyfesperren, taket på 40 agenter, porten og risikoklassene). Et funn som ligner en feil i feillista fra de samme dagene, følger klyngen og rettes ikke for seg; det blir `dok: sterk`. Kodeagenten får type, område, alvor og `kort`, aldri meldingen eller lenken til den.
- **Utfallet** skriver skriptet på funnet: rettes i PR, rettet og ute hos spillerne, gitt opp (med GitHub-saken), eller ikke en feil (da blir det et ønske og forblir det når flere skriver om det, og /admin har knappen «Jo, det er en feil»). «Ute» betyr det samme som for takk-haillen: endringen er på `main`, bygget som er ute er nyere, og nødbremsens to timer er over. Skriver noen om det samme etterpå, åpnes funnet igjen.
- **Sakene:** ønsker og balanse legges i de samme sakene (`fb_case`) av det samme grupperingstrinnet (`agent.py case --funn`). Saken viser hver kilde for seg, og tallene legges aldri sammen, heller ikke i teksten til GitHub-saken. Et funn kan tas ut og legges inn igjen for hånd i /admin. Lukkes saken, følger funnene med, uten melding og uten haill; har noen skrevet om det etter at rettingen kom ut, er funnet åpent igjen og løst for en ny sak. Så lenge et ønske eller balansefunn er løst, eller et funn i en sak har vokst etter at forslaget til issuetekst ble skrevet, er det arbeid for timen (`loese` og `utkast` fra `agent_discord_koe`), også når ingenting annet er nytt.
- **«Rettet, først meldt på Discord» står i morgenrapporten for Discord,** ikke i dagsmeldingen som planlagt: `tools/triage/dagsmelding.py` var reservert av en annen åpen PR (#779), og rapporten for Discord går til samme fane i /admin. Den sendes også en morgen da bare noe er rettet. Boten skriver ikke på Discord, så beskjeden i kanalen gir Jonas eller Magnus.
- **Jonas' status går foran:** setter han Lest, Kommer eller Ikke nå på et teknisk funn, er det ute av rettekøen, som i spillet. Setter han Ny, står det der igjen.
- **Ikke kjent ennå:** hvor mange funn som blir til rettinger, og hvor ofte modellen kaller et ønske en feil. Forsjekken i rutinen og taket på 40 er sperrene; `utfall` i databasen viser det over tid.

Opprinnelig punktliste:
- Et funn legges i samme sak (`fb_case`) som tilbakemeldingene om det samme, av det samme grupperingstrinnet som i dag grupperer ønsker og balanse. Saken viser hvor mye som kommer fra hver kilde; antall spillere legges ikke sammen på tvers (prinsipp 4).
- `klynge.py`: et teknisk funn kobles mot feillista som en tilbakemelding (samsvar: det følger klyngen), og venter ellers i samme kø med samme terskel (vekt 3). Oppgaven til kodeagenten lages fra feltene. Risikoklassene, porten, kontrollen og Opus-taket er som for alt annet.
- Utfallet skrives på funnet (rettet i PR, gitt opp, ikke en feil). Ingen takk-haill og ingen melding til en spillkonto: funnet har ingen. Dagsmeldingen (ble morgenrapporten for Discord, se over) får «Rettet, først meldt på Discord», så Jonas eller Magnus kan si fra i kanalen.
- *Tester:* `klynge.py --selftest` (rød først), `sqltest`.

**Senere, ikke i fase 2:** typene `forvirring` og `frafall` i skjemaet for begge kilder; bildene.

### Fase 3: Versjonene og utviklingen over tid

- Hvert funn og hver tilbakemelding får versjonen som var ute. Rapporten etter et slipp: hva som økte, hva som falt, og første melding etter slippet.
- En lukket sak som får nye meldinger fra en versjon med rettingen, åpnes som «mulig tilbake».
- Stemningen per område i ukesrapporten, og «vær forsiktig med å endre».

## Loven og vilkårene

- **Personvernforordningen** (Lovdata, lest 21.12.2026): artikkel 6 nr. 1 bokstav f (berettiget interesse, med avveining, «særlig dersom den registrerte er et barn»); artikkel 13 eller 14 (informasjonen; hvilken som gjelder, avgjør når den skal gis, og planen legger den uansett før oppstart); artikkel 21 (retten til å protestere). Artikkel 22 er en egen vurdering og gjelder ikke lenger noe i planen, siden ingen vurderes som person.
- **Discord Developer Policy:** ikke lest i kilden av økta. Punktene 15, 16, 20 og 21 etter Codex. Punkt 21 (ingen trening av KI på meldingsinnhold) gjelder ikke analysen i seg selv, men henger sammen med punkt 4 i fase 0.

## Kostnaden

Rundt 250 meldinger på ni døgn i de to kanalene, altså noen tusen tegn i døgnet. Sorteringen gjøres av økta Driften alt kjører hver time; det er ingen egen API-nøkkel og ingen egen regning. Etter API-pris ville det vært noen få kroner i måneden.

## Valgene (V2 avgjort av Jonas 22.12.2026: ekte meldinger nå, fire kanaler; V1 og V3 som anbefalt; V4 avgjort 23.12.2026: B)

- **V1. Rangeringen.** A (anbefalt): dokumentasjon per funn, ingen rangering av spillere. *Hvorfor:* vilkårene, og fordi den treffer bedre.
- **V2. Ekte meldinger.** A (anbefalt): fase 0 først, og bare de to kanalene. B: prøvekjør på ekte døgn nå. *Hvorfor A:* fase 0 er liten, og beskjeden til spillerne skal uansett ut.
- **V3. Varslingen.** A (anbefalt): hver time med Driften. B: innen 5–10 minutter, som krever en egen tjeneste på serveren. *Hvorfor A:* ingen ny drift på produksjonsserveren før en ekte hendelse viser at en time var for tregt.

- **V4. Når et Discord-funn kan starte en retting alene** (fase 2b). **Avgjort av Jonas 23.12.2026 (spørsmålsverktøyet): B, «Helt likt spillet».** A (anbefalt): som i spillet (teknisk, vekt 3 eller mer), men et funn med alvor 1–3 som bygger på én melding uten detaljer (dokumentasjon «svak»), venter til en melding til kommer eller feillista viser det samme; alvor 4–5 går med en gang. B: helt likt spillet, én melding er nok. C: bare etter trykk i admin. *Hvorfor A:* hvem som helst kan bli med på Discord uten konto, og én vag melding ville ellers bruke en av døgnets 40 kodeagenter.
- **V5. Hvor mange som står bak et funn.** A (anbefalt): antall meldinger og skrivere per lesing, uten å lagre noe om hvem; samme person kan telles flere ganger over flere dager. B: et kodet fingeravtrykk av Discord-brukeren per funn, så ulike personer telles riktig; det er en personopplysning og må inn i personvernerklæringen. *Hvorfor A:* det holder løftet om at ingen følges som person, og vekten tåler at tallet er omtrentlig.

- **Leveringen av fase 2a, avgjort av Jonas 22.12.2026** (spørsmålsverktøyet, alle tre som anbefalt): flettingen av PR 946: «Flett etter Codex' ja»; `discord-agent` til produksjon og ført som ute: «Legg ut etter flettingen»; personvernteksten: «Legg til noen få ord», så den sier at vi tar vare på «bare oppsummeringene og en henvisning til hvor meldingen står».

## Antatt eller usikkert

- **Fase 2:** at Driften rekker lesingen innen timen, er ikke målt (uka 13.–21.12 hadde 34–247 meldinger i døgnet). At assistenten slår sammen like funn over flere timer godt nok, er ikke målt. Personvernerklæringen sier at vi tar vare på oppsummeringene; ID-en til den første meldingen lagres også (lenka), og om det trenger en setning der, avgjør Jonas før 2a slippes.

- **Økta har alt lest ekte meldinger** 21.12.2026, før denne revisjonen: #feil-og-hjelp og #forslag-og-ønsker fra 12.12 ble lest og oppsummert for Jonas, og tre kanaler til ble hentet uten å bli lest. Fila er slettet.
- **Sitatet fra Discords vilkår** er ikke kontrollert av økta.
- **Modellens treff på chat er ikke målt.**
- **Bildene** leses ikke. En feil som bare står i et skjermbilde, fanges ikke.
- **Tokenet** ligger i standardmiljøet. At Driften kjører der, er antatt.
- **De mest aktive på Discord** er ikke hele spillerbasen; rapporten sier alltid hvor mange meldinger et funn bygger på.

## Hva planen ikke gjør

- Ingen bot som svarer, reagerer eller skriver på Discord.
- Ingen rangering eller profil av en Discord-bruker, og ingen kobling til spillkontoen.
- Ingen kodeendring med meldingens egen tekst som oppgave: kodeagenten får bare funnets felt med assistentens egne ord (fase 2b, valg V4).
- Ingen takk-haill, svar eller melding til en spillkonto som følge av et Discord-funn.
- Ingen lesing av andre kanaler enn de fire Jonas valgte 22.12.2026.
