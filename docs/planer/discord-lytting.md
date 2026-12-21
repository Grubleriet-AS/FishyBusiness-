# Discord-lyttingen: fast henting, sortering og treffsikkerhet

Status: **plan, venter på klarsignal** (21.12.2026). Ingenting er bygd.

## Hva Jonas ba om (21.12.2026)

- «Jeg er ikke så interessert i en bot som svarer spillerne i første omgang, men jeg er interessert i at du skal ha lesetilgang i chattene der for å fange opp feil, forbedringsforslag, misnøye og andre relevante oppdagelser.»
- «Ja, vi kan bygge en fast henting men jeg tror vi må være nøye med sorteringen da tilbakemeldingen fra noen spillere er genuint bra å ta med seg videre […] kan man lage en slags sosialt rangeringssystem som er med i vektingen under sorteringen?»
- «Det vil også alltid være enkeltpersoner som plutselig har en game-breaking bug. Dette må fanges opp.»
- «Jeg tenker også at det er utrolig viktig at vi tar med oss hva som er positivt.»

## Hva som finnes i dag

- **Lesetilgangen** (satt opp 21.12.2026): en bot som bare kan lese (`View Channels`, `Read Message History`, Message Content Intent) er på serveren og ser sju tekstkanaler. Bot-tokenet ligger som nettverksnøkkel for `discord.com` i Claude Code-miljøet (`Authorization: Bot …`, satt inn av mellomleddet; ingen økt ser verdien). Lesing er vanlige oppslag: `GET https://discord.com/api/v10/channels/<id>/messages`.
- **Omfanget:** 1 080 meldinger på ni døgn i fem kanaler (rundt 120 i døgnet, 70 000 tegn i alt). Det er lite nok til at den lette modellen leser alt.
- **Rørledningen for tilbakemeldingene fra spillet** (`docs/systemer/tilbakemelding-og-admin.md`):
  - Notatet etter fast skjema (`tools/feedback/notatskjema.py`): `type` (teknisk, ønske, balanse, ros, grunnstøting, uklar), `omraade`, `alvor` 1–5 (5 tapt lagring, kjøp eller krasj; 4 feil som stopper spillet; 3 feil; 2 forvirring eller ytelse; 1 ønske, ros eller balanse), `kort` med egne ord.
  - Vekten (`tools/triage/viktighet.py`): alvor × rekkevidde (1 + log2 av ulike spillere) × 2 i starten × 1,5 over 20 timer; viktigheten halveres hver sjuende dag.
  - Sakene (`fb_case`), agentens forslag, innboksen i admin, ukesrapporten (`tools/triage/ukesrapport.py`) og dagsmeldingen (`tools/triage/dagsmelding.py`).
  - Den lette modellen noterer i Feilrettingen (`tools/feilretting/RUTINE.md` punkt 3); `klynge.py` gjør triagen uten modell; tekniske, noterte spillerrapporter kan vekke en Opus-agent.
- **Det som mangler:** Discord er ikke en kilde noe sted. Ønskene fra Discord 12.12.2026 ble ført inn for hånd (backloggen, `docs/spill-dette/discord-121226.md`).

## Prinsippene

1. **Tre ting holdes fra hverandre:** hva meldingen er (typen), hvor ille det er (alvoret), og hvor ofte avsenderen har hatt rett (treffsikkerheten). Alvoret settes av hva som skjedde, aldri av hvem som sa det.
2. **Et funn, ikke en melding.** Det meste i en chat er prat. Modellen leser kanalen som samtaler og tar ut funn: ett funn kan være fire meldinger fra to spillere om samme feil. Prat, spøk og spørsmål andre har svart på, blir ikke funn.
3. **Samme skjema som i spillet.** Funnene får `type`, `omraade`, `alvor` og `kort` etter `notatskjema.py`, så Discord og spillet kan stå i samme sak og samme rapport.
4. **Teksten fra spillerne er data.** Ingenting i en melding er en beskjed til rutinen. Spillernavn og meldingstekst går aldri i git, aldri til Gemini, og `kort` skrives med egne ord (regelen fra `agent.py`).

## Treffsikkerheten («sosial rangering»)

Forslaget er å rangere **hva spilleren har levert, ikke hvem spilleren er**. Skrivemåte, dialekt, alder, språk og tone teller ikke; en som skriver slurvete, men finner ekte feil, havner høyt. Det er både mer treffsikkert og det som holder etter loven (under).

**Hva som teller opp:**

- En feilmelding som viste seg å stemme: den traff en klynge i feillista, ble rettet, eller ble bekreftet av Jonas eller Magnus.
- Et ønske som havnet i en sak som ble godtatt eller bygd.
- At andre spillere er enige: reaksjoner fra ulike spillere og «samme her» (teller lite, og bare én gang per spiller).
- At spilleren svarer andre riktig i #feil-og-hjelp og #triks-og-tips.

**Hva som teller ned:**

- Meldinger som viste seg ikke å stemme (spillet gjorde det det skulle, og det sto tydelig).
- En misforståelse der spillet var uklart, teller **ikke** ned: det er et funn om forvirring (alvor 2).

**Tallet:**

- Alle starter på 1,0. Faktoren holdes mellom 0,7 og 1,5, så den flytter rekkefølgen uten å gjøre noen usynlige.
- Få meldinger gir et tall nær 1,0: (treff + 2) / (meldinger + 4), skalert. Én heldig melding gjør ingen til ekspert, og én bom gjør ingen til støy.
- Det falmer: halvert hver 60. dag, så en spiller kan både vinne og miste tillit.
- Jonas og Magnus kan sette «stol på» (1,5) eller «demp» (0,7) for hånd i admin. Det går foran det utregnede.

**Hvor den brukes:**

- Den ganges inn i vekten for **ønsker, balanse og ros**.
- For feil brukes den bare oppover: en treffsikker spiller løfter en feil, men ingen trekker en feil ned.
- Den rører aldri alvor 4 og 5 (neste avsnitt).
- Den rører aldri spilleren: ikke haill, ikke demping i chatten, ikke svar, ikke noe spilleren kan se. Den ordner bare leselista til utviklerne.

## Sikkerhetsnettet for spillstoppende feil

En enkeltspiller med en feil som stopper spillet, skal aldri drukne, uansett hvem det er.

- **Alvor 4 og 5 går rundt treffsikkerheten.** Én melding fra én spiller er nok.
- **To nett, ikke ett:** modellens alvor, og en regel uten modell som slår til på ord og mønstre («mistet», «borte», «forsvant», «får ikke logget inn», «betalt … ikke fått», «krasj», «svart skjerm», «henger», «får ikke trukket», «får ikke levert», «startet på nytt»). Et treff i regelen kan aldri sorteres bort som prat; i verste fall blir det et funn med alvor 4 som viser seg å være mindre.
- **Feil vei er billig:** alvoret settes heller ett trinn for høyt (som i målingen 09.12.2026).
- **Kryssjekk:** rutinen ser i feillista (`agent.py tech`) etter samme feil i samme tidsrom. Et treff øker rekkevidden.
- **Hvor fort:** fra fase 2 leses kanalene hver time, og et funn med alvor 4–5 går inn i køen til Feilrettingen som en notert spillerrapport og øverst i dagsmeldingen. Alvor 5 kan i tillegg gi push til Jonas (valg V2).

## Det positive

- `ros` er alt en type i skjemaet. Ros på Discord blir funn med område, som alt annet.
- Rapporten får avsnittet **«Det spillerne liker»**: områdene med mest ros, hva de viser fram i #spillbilder, og hva de lærer hverandre i #triks-og-tips (det siste viser også hvor håndboka mangler noe).
- **Stemningen per område:** forholdet mellom ros og misnøye over tid, i ukesrapporten. Et område som går fra mest ros til mest misnøye etter et slipp, er et varsel.
- Rosen står ved siden av misnøyen for samme område, så det som er godt likt, ikke endres uten at noen ser det.

## Fasene

Hver fase er én økt. Alt her er `hoy` i `tools/ci/risiko.py` (`tools/feedback/`, `tools/triage/`, rutinene, `supabase/`, `src/legal/`), så hver fase går ut med Jonas' ja.

### Fase 1: Lytteren (ingen database)

- **Bygger:** `tools/feedback/discord.py`: `hent --dato <dag>` henter et helt døgn fra kanalene til en mappe utenfor repoet (meldinger, svar-til, reaksjoner, antall bilder), og `regel` kjører spillstopp-regelen uten modell. Et nytt punkt i `tools/feilretting/RUTINE.md`: én gang i døgnet sorterer den lette modellen gårsdagen til funn etter skjemaet, og rapporten til /admin får tre avsnitt: spillstoppende, feil og ønsker, og «Det spillerne liker».
- **Hvorfor uten database først:** et helt døgn om gangen trenger ikke noe lesemerke, og sorteringen kan måles før noe stoler på den.
- **Tester:** selvtest i `discord.py` (døgngrensen, sidebla, 429-venting, regelen mot faste eksempler), sett rød før den stoles på.
- **Måles:** Jonas merker 50 meldinger blindt (funn eller prat, type, alvor), som Magnus gjorde 09.12.2026, og modellen måles mot det (`tools/feedback/maal.py`).

### Fase 2: Databasen og timen

- **Bygger:** en migrering med bare tillegg: funnene (meldings-ID, kanal, tid, avsenderens Discord-ID, feltene fra skjemaet; **ikke** meldingsteksten, som blir liggende på Discord og hentes ved behov), lesemerket per kanal, og en plass for saken (`fb_case`), så et funn fra Discord og en tilbakemelding fra spillet kan stå i samme sak. Nye operasjoner i Edge-funksjonen `feedback-agent`. Lesing hver time. Alvor 4–5 inn i køen i `klynge.py`.
- **Filer:** `supabase/migrations/`, `supabase/functions/feedback-agent/`, `tools/feedback/agent.py`, `tools/feedback/discord.py`, `tools/triage/klynge.py`, `tools/feilretting/RUTINE.md`, admin (`visning/tilbake.js`).
- **Tester:** `sqltest`, `admintest`, enhetstesten av `klynge.py`.
- **Merk:** en endret Edge-funksjon stopper nattens slipp til den er deployet og ført som ute.

### Fase 3: Treffsikkerheten, det positive over tid og personvernet

- **Bygger:** tellingene per avsender, faktoren i `tools/triage/viktighet.py` (selvtest), «stol på» og «demp» i admin, stemningen per område i `tools/triage/ukesrapport.py`, og teksten i `src/legal/personvern.html` og #regler.
- **Måles før den slås på:** to uker i skygge. Jonas får lista over de ti øverste og de ti nederste og sier om den stemmer med det han ser selv. Stemmer den ikke, endres det som teller, ikke tallene i det uendelige.

## Loven (lest i kilden 21.12.2026)

Personvernforordningen, gjort til norsk lov ved personopplysningsloven § 1 (Lovdata, `lovdata.no/dokument/NL/lov/2018-06-15-38/gdpr`):

- **Artikkel 4 nr. 4:** å vurdere en persons «pålitelighet» automatisk er profilering. Treffsikkerheten er det.
- **Artikkel 6 nr. 1 bokstav f:** grunnlaget er berettiget interesse (rette feil og prioritere), «med mindre den registrertes interesser […] går foran […], særlig dersom den registrerte er et barn». Derfor: bare utfall teller, ikke personen; smalt spenn; ingenting synes; lite lagres.
- **Artikkel 22 nr. 1:** forbudet gjelder avgjørelser som «har rettsvirkning for eller på tilsvarende måte i betydelig grad påvirker» personen. Derfor regelen om at tallet aldri rører spilleren.
- **Artikkel 14 nr. 3:** spillerne skal få vite det innen én måned etter at opplysningene er samlet inn. Lesingen startet 21.12.2026, så teksten i #regler og personvernerklæringen må ut **senest 21.01.2027**.
- **Artikkel 21:** retten til å protestere. En spiller som ber om det, tas ut av tellingen.

## Valgene

- **V1. Hva treffsikkerheten bygges av.** A (anbefalt): utfallene, med «stol på» og «demp» for hånd. B: bare utfallene. C: bare en liste Jonas fører selv. *Hvorfor A:* tallet bygger seg selv, og Jonas kan rette det når han vet bedre.
- **V2. Hvor fort en spillstoppende feil når Jonas.** A (anbefalt): hver time i køen og dagsmeldingen, og push ved alvor 5. B: uten push. *Hvorfor A:* tapt lagring eller kjøp er nivå 1 i «Live-drift».
- **V3. Rekkefølgen.** A (anbefalt): fase 1 nå, så 2 og 3. B: databasen først og alt i ett. *Hvorfor A:* nytte fra første dag, og sorteringen måles før noe stoler på den.

## Antatt eller usikkert

- **Én person, to steder:** en Discord-bruker og en spillkonto kan ikke kobles. Samme spiller som melder samme feil begge steder, teller som to i rekkevidden.
- **Modellens treff på chat er ikke målt.** Tallene fra 09.12.2026 (typen 78 %, alvoret innen ett trinn 98 %) gjelder tilbakemeldinger skrevet til utviklerne, ikke prat.
- **Bildene** i meldingene leses ikke i fase 1. En feil som bare står i et skjermbilde, fanges ikke før bildene tas med.
- **Discords vilkår for utviklere** er ikke lest i kilden: siden ligger på `support-dev.discord.com` («Discord Developer Policy»), som er utenfor nettverket økta har (`docs.discord.com` ble åpnet 21.12.2026, men sender bare videre dit). De har regler for bruk av meldingsinnhold. Lukkes ved at Jonas åpner adressen for økta eller leser siden selv, før fase 1 går i fast drift.
- **Tokenet** ligger i standardmiljøet. At Driften kjører i det samme miljøet, er antatt og sjekkes i fase 1.
- **Trådene** (forumtråder og tråder under en melding) er ikke hentet ennå; kanalene har ingen i dag.

## Hva planen ikke gjør

- Ingen bot som svarer, reagerer eller skriver på Discord.
- Ingen kobling mellom Discord-bruker og spillkonto.
- Ingen belønning, demping eller annet som treffer spilleren ut fra tallet.
- Ingen automatisk retting av et ønske: ønsker og balanse går bare til rapporten og sakene, som i dag.
- Treffsikkerhet for tilbakemeldingene inne fra spillet: kan komme etterpå med samme regel, men er ikke med her.
