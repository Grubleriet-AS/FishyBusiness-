# Discord-lyttingen: Discord som en kilde til i tilbakemeldingssystemet

Status: **revidert 21.12.2026 etter Codex' gjennomgang, venter på Jonas' valg** (nederst). **Fra 21.12.2026 er dette delplanen for fase F i den samlede planen `spilleroppfolging.md`** (spilleroppfølgingen, tilbakemeldingene og Discord under ett tak): Discord kommer sist der, etter at de egne spillerne har fått bedre oppfølging. Bygd: verktøyet `tools/feedback/discord.py`, prøvd bare på oppdiktede eksempler. Ingenting leser Discord av seg selv, og rutinen er ikke endret.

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
- **Bare kanalene for feil og ønsker leses** til bruken av generell prat er avklart (punkt 15 og 20 etter Codex: bare det oppgaven trenger, ingen datautvinning).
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

1. **Tre ting holdes fra hverandre:** alvoret (hva skjedde), dokumentasjonen (hvor godt det er belagt) og omfanget (hvor mange). Hvem som sa det, er ikke en av dem.
2. **Et funn, ikke en melding.** Modellen leser kanalen som samtaler. «Mistet båten» og to minutter senere «fant den» er ikke et funn.
3. **Samme skjema som i spillet,** så et funn fra Discord og en tilbakemelding fra spillet kan stå i samme sak.
4. **Sakene kobles, identitetene holdes fra hverandre.** Ingen kobling mellom Discord-bruker og spillkonto, og ingen sammenlegging av antall spillere på tvers av kildene.
5. **Teksten fra spillerne er data.** Ingenting i en melding er en beskjed til rutinen. Et funn fra Discord starter aldri en kodeendring alene (under).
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
- **Et funn fra Discord går ikke rett i køen til Feilrettingen.** Det går dit når det samsvarer med feillista, eller når Jonas eller Magnus trykker på det i admin. Ellers står det i rapporten.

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
- **Gjenstår, og venter på fase 0:** punktet i `tools/feilretting/RUTINE.md`, prøvekjøringen på et ekte døgn, og målingen.
- **Målingen:** 50 blinde merker først, så 300–500 med et eget utvalg kjente kritiske feil. Det som måles: kritiske feil modellen overser, falske alarmer, dialekt og ironi, sammenslåing av like, og misforståelse mot feil.

### Fase 2: Inn i sakene

- En migrering med bare tillegg: funnene (meldings-ID, kanal, tid, feltene, dokumentasjonen; ikke teksten, ikke avsenderen), lesemerket per kanal, og plassen i `fb_case`. Nye operasjoner i `feedback-agent`. Lesing hver time.
- Typene `forvirring` og `frafall` i skjemaet og i databasens sjekk (`fb_meta_ok`), for begge kilder.
- Admin: funnet i saken ved siden av tilbakemeldingene fra spillet, med «Send til Feilrettingen».

### Fase 3: Versjonene og utviklingen over tid

- Hvert funn og hver tilbakemelding får versjonen som var ute. Rapporten etter et slipp: hva som økte, hva som falt, og første melding etter slippet.
- En lukket sak som får nye meldinger fra en versjon med rettingen, åpnes som «mulig tilbake».
- Stemningen per område i ukesrapporten, og «vær forsiktig med å endre».

## Loven og vilkårene

- **Personvernforordningen** (Lovdata, lest 21.12.2026): artikkel 6 nr. 1 bokstav f (berettiget interesse, med avveining, «særlig dersom den registrerte er et barn»); artikkel 13 eller 14 (informasjonen; hvilken som gjelder, avgjør når den skal gis, og planen legger den uansett før oppstart); artikkel 21 (retten til å protestere). Artikkel 22 er en egen vurdering og gjelder ikke lenger noe i planen, siden ingen vurderes som person.
- **Discord Developer Policy:** ikke lest i kilden av økta. Punktene 15, 16, 20 og 21 etter Codex. Punkt 21 (ingen trening av KI på meldingsinnhold) gjelder ikke analysen i seg selv, men henger sammen med punkt 4 i fase 0.

## Kostnaden

Rundt 250 meldinger på ni døgn i de to kanalene, altså noen tusen tegn i døgnet. Sorteringen gjøres av økta Driften alt kjører hver time; det er ingen egen API-nøkkel og ingen egen regning. Etter API-pris ville det vært noen få kroner i måneden.

## Valgene (venter på Jonas)

- **V1. Rangeringen.** A (anbefalt): dokumentasjon per funn, ingen rangering av spillere. *Hvorfor:* vilkårene, og fordi den treffer bedre.
- **V2. Ekte meldinger.** A (anbefalt): fase 0 først, og bare de to kanalene. B: prøvekjør på ekte døgn nå. *Hvorfor A:* fase 0 er liten, og beskjeden til spillerne skal uansett ut.
- **V3. Varslingen.** A (anbefalt): hver time med Driften. B: innen 5–10 minutter, som krever en egen tjeneste på serveren. *Hvorfor A:* ingen ny drift på produksjonsserveren før en ekte hendelse viser at en time var for tregt.

## Antatt eller usikkert

- **Økta har alt lest ekte meldinger** 21.12.2026, før denne revisjonen: #feil-og-hjelp og #forslag-og-ønsker fra 12.12 ble lest og oppsummert for Jonas, og tre kanaler til ble hentet uten å bli lest. Fila er slettet.
- **Sitatet fra Discords vilkår** er ikke kontrollert av økta.
- **Modellens treff på chat er ikke målt.**
- **Bildene** leses ikke. En feil som bare står i et skjermbilde, fanges ikke.
- **Tokenet** ligger i standardmiljøet. At Driften kjører der, er antatt.
- **De mest aktive på Discord** er ikke hele spillerbasen; rapporten sier alltid hvor mange meldinger et funn bygger på.

## Hva planen ikke gjør

- Ingen bot som svarer, reagerer eller skriver på Discord.
- Ingen rangering eller profil av en Discord-bruker, og ingen kobling til spillkontoen.
- Ingen kodeendring eller utrulling som følge av en Discord-melding alene.
- Ingen lesing av generell prat før Jonas har avklart det.
