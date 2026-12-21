# Spilleroppfølgingen: tilbakemeldingene, svarene og Discord under ett tak

Status: **forslag til diskusjon, 21.12.2026. Ingenting er bygd, slått på eller endret.** Planen venter på Jonas' valg (nederst). Den samler tre ting som til nå har hatt hver sin plan: tilbakemeldingene i admin (`admin-tilbakemeldinger.md`, AT0–AT7, alt bygd), de automatiske svarene (G3 i `grunnmuren.md`, bygd) og Discord (`discord-lytting.md`, som fra nå er delplanen for fase F her).

## Målet (Jonas 21.12.2026)

Spillerne skal oppleve at de blir sett, hørt og verdsatt. KI skal frigjøre tid til personlig kontakt, ikke erstatte den: «selv om vi får ti ganger så mange spillere, skal det fortsatt oppleves som om det er kort vei til meg og Magnus.»

Rammene han satte for dette arbeidet: ingenting bygges eller slås på før planen er diskutert; ingen gamle saker endres, lukkes, belønnes eller besvares før framgangsmåten er gjennomgått; personvern og Discords vilkår avklares før ekte Discord-meldinger behandles; ingen rangering av Discord-brukere, heller ikke i det skjulte; ingen automatisk posting på Discord.

## Slik er tallene laget

Tallene under er opptellinger fra produksjonsdatabasen 21.12.2026 rundt kl. 11 norsk tid, hentet med to lesespørringer. Ingen spillertekst er lest for denne planen, og ingen rad er endret. «Sikkert» betyr talt i databasen. «Anslag» betyr regnet ut fra noe annet og merket slik.

## Det som faktisk er i produksjon

**Omfanget (sikkert).** 1630 rader i alt siden 05.10.2026, ikke «over 2000». 346 av dem er spillets egne grunnstøtingsrapporter. **1282 er skrevet av spillere, fra 436 spillere.** Snittlengden er 119 tegn, 225 har bilde, og 9 er på engelsk. Farten øker: 139–185 i uka i uke 47–49, 354 i uke 50 og 329 i uke 51 (rundt 47 om dagen siste sju dager).

**Hva som har skjedd med de 1282 (sikkert).**

| Tilstand | Antall | Merknad |
|---|---|---|
| Har fått en svartekst | 860 | 506 sendt av seg selv (ønske 368, balanse 84, ros 49, FAQ 5), 354 ikke |
| Aldri noen oppfølging (status «Mottatt», ingen tekst) | **379** | fra **232 spillere** |
| Lukket eller merket uten tekst | 43 | 34 «Fikset» uten tekst, 2 lukket av alder, resten enkeltsaker |

De 379 som venter, er 126 under sju dager gamle, 122 mellom 7 og 14 dager, 113 mellom 14 og 30 dager og 18 eldre enn 30 dager. 233 av dem er tekniske feil; 19 har alvor 4 eller 5, og 17 gjelder penger, kjøp eller konto. 361 av de 379 har et ferdig svarforslag fra assistenten som ingen har sendt.

**Sett fra spilleren (sikkert).** Av de 436 som har skrevet, har 82 aldri fått noe svar, 167 har bare fått automatiske svar, og 187 har fått minst ett svar som ikke gikk av seg selv. 95 spillere har ventet over 14 dager på minst én melding. De 76 ivrigste (fem meldinger eller flere) står for 654 av de 1282.

**Hvor fort (sikkert).** Et automatisk svar kommer etter 0,7 timer (median). Et svar som ikke er automatisk, kommer etter 47 timer (median); siste 30 dager 72 timer, og hver tiende venter over 14 dager.

**Hva vi ikke kan måle.** Databasen har ikke noe felt for hvem som svarte. «Ikke automatisk» er derfor en øvre grense for personlige svar: 180 av de 354 er «rettet»-bekreftelser som i hovedsak skrives av systemet, 132 er ordrett lik assistentens forslag, og 164 «Lest»-svar har bare 103 ulike tekster (den vanligste er brukt 35 ganger). Hvor mange svar Jonas og Magnus har skrevet selv, kan ingen si i dag.

**Automatikken (sikkert).** Bryteren «Automatiske svar» har stått på siden 11.12.2026. Lukkingen av meldinger eldre enn 30 dager er aktiv, men har bare lukket 2. Takk-haill er gitt for 234 meldinger til 92 spillere. Rutinen har levert 129 rapporter siste sju dager.

**Sakene (sikkert).** 133 saker: 131 åpne, 114 av dem er assistentens forslag som ingen har godtatt. 344 meldinger ligger i slike ubehandlede forslag. 7 saker har en sak på GitHub, og ingen er ført som rettet. Svaret spilleren får på et ønske, sier «notert, samles i én sak», og det er sant, men for de fleste har ingen av oss sett saken.

**Tilfredsheten (sikkert).** Av dem som ga karakter: 595 femmere, 202 firere, 50 treere, 7 toere, 10 enere. Snittet siste 30 dager er 4,55 mot 4,60 de 30 før. Spillerne er fornøyde med spillet; det er oppfølgingen som henger etter.

## Codex' funn, kontrollert mot koden

| Påstand | Dom | Det koden og basen sier |
|---|---|---|
| «Over 2000 tilbakemeldinger» | Feil | 1630 rader, 1282 skrevet av spillere |
| «Lest» kan settes uten at et menneske har lest | Bekreftet | De automatiske svarene, lukkingen av en sak og «Merk alle lest» setter «Lest». Samtidig lover appen «Vi leser alt som kommer inn» |
| Ett svarfelt som skrives over | Delvis | Admin, «Svar alle i saken», «rettet»-bekreftelsen og GitHub-sløyfa skriver over uten å se etter et svar fra før. De automatiske svarene gjør det ikke |
| Ingen dialog | Bekreftet | Spilleren kan bare sende en ny, løs melding |
| Lista over egne meldinger blir gammel | Bekreftet | Hentes første gang appen åpnes etter sidelasting og etter en sending. Ingen oppfrisking, ingen prikk på ikonet. Feiler hentingen, står det «Ingen ennå» |
| Push bare ved takk-haill | Bekreftet | Ingen push for et vanlig svar, og teksten handler om haillen, ikke svaret |
| 30 meldinger og 300 tegn | Bekreftet | Og verre: grunnstøtingsrapportene ligger i samme liste og bruker opp plassene |
| Lukking etter 30 dager | Bekreftet, men liten | Aktiv, 2 lukket. Tekniske med vekt 3 eller mer og alt om penger røres aldri |
| Agent-fana i admin har gammel tekst | Bekreftet | «kl. 05.58, 11.58, 17.58 og 23.58» og «svarer aldri spillerne selv». Rutinen går hver time og svarer |
| Det meste av forslagene finnes fra før | Bekreftet | Sakene, skjemaet, vekten, bunkene, GitHub-sløyfa, «rettet»-bekreftelsen, rapportene |

**Tre funn Codex ikke hadde:**

1. **Personvernerklæringen stemmer ikke lenger.** `src/legal/personvern.html` sier at assistenten leser «fire ganger i døgnet», og at «Svaret til deg sender et menneske hos oss, ikke assistenten». Siden 11.12 er 506 svar sendt uten et menneske. Tekstene er faste og ærlige, men opplysningen til spillerne er feil og må rettes. Det er jus (`hoy`), og det er Jonas' klikk.
2. **De tekniske feilene er de som venter.** De automatiske svarene rører med vilje aldri en teknisk feil. Derfor får ros og ønsker svar på under en time, mens den som melder at noe er ødelagt, venter i dager. 233 av de 379 er slike.
3. **Flaskehalsen er godkjenningen, ikke sorteringen.** Alt er notert og sortert innen en time. Det som står, er det som krever et menneske: 361 svarforslag og 114 saksforslag.

## Prinsippene

1. **Det spilleren ser, skal være sant.** «Lest» betyr lest av et menneske. Et automatisk svar sier at det er automatisk.
2. **Maskinen sorterer og kvitterer, menneskene svarer der det betyr noe.** Personlig kontakt blir ikke flere svar, men riktige svar: til den som har mistet noe, den som har ventet lengst, og den som aldri har hørt fra oss.
3. **Ingenting forsvinner.** Et nytt svar legger seg etter det gamle, det skriver ikke over.
4. **Én liste om dagen.** Jonas og Magnus skal ha 15–30 minutter med ti til femten navngitte ting, ikke en innboks på flere hundre.
5. **Ingen nye løfter fra en maskin.** Assistenten foreslår, et menneske lover. Sperren mot svar som lover noe (`fb_reply_why`), står.
6. **Spillerens tekst er upålitelig innhold.** Den styrer aldri en handling, og den går aldri til Discord, GitHub eller git.
7. **Discord er en ekstra kilde inn i de samme sakene,** aldri et eget system, og kobles aldri til spillkontoen.

## Vurderingen av forslagene

| Forslag | Anbefaling | Hvorfor |
|---|---|---|
| Åtte statuser | Nei til åtte for spilleren, ja til sannheten bak | Spilleren beholder fem ord, men får se hvem som svarte (automatisk eller «fra Jonas»). «Venter på oss» og «venter på deg» regnes ut av hendelsene, ikke lagret som nye statuser |
| Svarhistorikk | Ja, som en hendelseslogg | Én ny tabell gir historikk, menneske mot maskin, løfter og måltall på én gang |
| Dialog | Ja, men smal | Spilleren kan svare én gang på et svar fra oss. Ikke en åpen prat: den tåler ikke ti ganger volumet |
| Oppdage svar | Ja, først | Oppfrisking, prikk på ikonet og ulest-merke er billig og merkes med en gang |
| Push ved svar | Ja, bare for personlige svar og «rettet» | Et automatisk svar skal ikke vekke telefonen |
| Lukking etter 30 dager | Behold, men aldri stille | En lukket melding får en ærlig linje. Etterslepet løses for hånd først (under) |
| Fana «Spillerkontakt» | Ja, kjernen i planen | Men som én dagsliste med tak, ikke sju lister |
| Tilfeldig utvalg av originalmeldinger | Ja | Billig vakt mot at sorteringen glir ut |
| «Det vi lovet» | Ja, smalt | Meldinger med «Kommer» eldre enn 14 dager, og godtatte saker uten bevegelse |
| Alvor, dokumentasjon, omfang | Ja | Alvor og omfang finnes. Dokumentasjon (sterk, middels, svak, motbevist) er nytt felt i notatet. Ingen prosenter |
| Typen «forvirring» | Ja | Friksjon de første ti minuttene er nivå 3 i prioriteringen og drukner i «uklar» i dag |
| Typen «frafall» | Nei som type, ja som merke | De som slutter, skriver sjelden. Frafallet måles i trakten; meldingen får bare et merke «sier at hen slutter» |
| Versjonskobling | Ja, uten modell | Versjonen står alt på hver melding. En opptelling per versjon er nok |
| Balanse mot spilldata | Ikke nå | Et utredningsarbeid på bestilling, ikke en fast rutine |
| «Vær forsiktig med å endre» | Ja, i ukesrapporten | Rosen per område, én gang i uka |
| «Dere sa, vi gjorde» | Ja, tidlig | Mest følelse av å bli hørt per krone. Starter i patchnotatene |
| Stjernespørsmålet «lytter vi?» | Bytt ut | Tommel opp eller ned på selve svaret («Ga svaret mening?»), høyst én gang per spiller per 30 dager. Det kan handles på; et snitt av stjerner kan ikke |
| Egne daglige og ukentlige rapporter | Nei til nye | Dagsmeldingen og ukesrapporten finnes og får noen linjer til |
| Discord som kilde | Ja, sist | Fase 0 (vilkår og personvern) er ikke gjort, og de egne spillerne venter |

## Fasene

Hver fase kan stå alene, og spillerne merker hver av dem. Tidene er anslag i økter, ikke målt.

### Fase A: Sannheten og de små tingene (1 økt, pluss Jonas' klikk)

Det som gir spillerne en merkbart bedre opplevelse før resten er bygd:

1. **Personvernerklæringen rettes** til det som er sant: hver time, og at noen svar sendes automatisk. (`src/legal/`, Jonas' klikk.)
2. **«Mine tilbakemeldinger» friskes opp** hver gang appen åpnes, og en feilet henting viser «Kunne ikke hente» med en knapp, ikke «Ingen ennå».
3. **Prikk på ikonet** når det har kommet et svar spilleren ikke har sett (husket på enheten, ingen endring i databasen eller lagringen).
4. **Tekstene i admin og ukesrapporten rettes** (Agent-fana, «taket er 6»).
5. **Patchnotatene sier det når spillerne meldte feilen** («meldt av spillere»), som en linje i `LES.md` for notatene.
6. **Dagslista for hånd:** til fana finnes, kan Jonas og Magnus bruke filteret i admin (tekniske, eldst først) og sende de ferdige forslagene. Ingen kode, men det er gamle saker, så det venter på valg 2.

Nesten alt her er `hoy` i `tools/ci/risiko.py` (tilbakemeldingsappen, admin, rutinene, de juridiske sidene), så det bygges og testes ferdig og venter på Jonas' ja.

### Fase B: Hendelsesloggen og spillerens liste (2 økter, migrering og funksjon ut med Jonas)

- **Ny tabell `fb_event`:** én rad hver gang en melding får status, svar, lukking, takk eller et svar fra spilleren, med hvem (spiller, automatikk, assistent, Jonas eller Magnus) og teksten. Den fylles av en utløser på `feedback`, så ingen av funksjonene som finnes i dag, endres. Gamle meldinger får én rad med dagens tilstand, merket «ukjent hvem».
- **Ny `fb_mine2`** (den gamle står urørt for versjoner som er ute): hele teksten, uten grunnstøtingene, flere enn 30, hvem som svarte, historikken og ulest-merke.
- **Spilleren ser forskjellen:** «Automatisk svar» mot «Svar fra Jonas». «Lest» vises bare når et menneske har åpnet meldingen; ellers «Sortert».
- **Kvittering for tekniske feil** (valg 3): en fast, ærlig tekst innen timen, merket automatisk, uten å endre status.

### Fase C: Fana «Spillerkontakt» i admin (2 økter)

Én dagsliste med tak på femten, regnet ut uten modell, i denne rekkefølgen:

1. Penger, kjøp, konto og tapt lagring.
2. Tekniske feil med alvor 4–5.
3. De som har ventet lengst uten noe svar.
4. Spillere som aldri har fått et personlig svar (alle skal ha fått minst ett).
5. Det vi har lovet («Kommer» eldre enn 14 dager).
6. Tre tilfeldige originalmeldinger, og dagens ros.

Hvert kort har meldingen, historikken, assistentens forslag og knappene Send, Rett og send, Spør spilleren, Ikke nå. Øverst står fire tall: venter over 7 dager, median tid til første svar, spillere uten noe svar, personlige svar denne uka.

### Fase D: Samtalen og varslene (1–2 økter)

- **Spilleren kan svare** én gang på et svar fra oss. Svaret er en ny melding koblet til den første (`parent_id`, ny `fb_send3`), så det går gjennom samme sladding og sortering.
- **«Spør spilleren»** gir tilstanden «venter på deg» hos spilleren, med prikk.
- **Push** når et menneske har svart, og ved «rettet», bare til dem som har slått på varsler.
- **Tommel på svaret** («Ga svaret mening?»).

### Fase E: Målingen og «Dere sa, vi gjorde» (1 økt)

- Dagsmeldingen får tre linjer: venter over 7 dager, dagslista, det vi har lovet. Ukesrapporten får oppfølgingen og det spillerne liker per område.
- Notatet får feltet dokumentasjon og typen «forvirring»; meldinger per versjon telles uten modell.
- I appen: «Siden sist er N ting spillerne meldte, rettet», med lenke til nyhetene.

### Fase F: Discord (fase 0 hos Jonas, så 1–2 økter)

Som i `discord-lytting.md`: først vilkårene, opplysningen til spillerne og interesseavveiningen. Så blir funnene rader i de samme sakene, med lenke til meldingen, uten navn, uten kobling til spillkontoen, uten takk-haill og uten at Claude skriver noe på Discord. Verktøyet er bygd (`tools/feedback/discord.py`) og står ubrukt til fase 0 er gjort.

## Etterslepet: forslag til framgangsmåte (ingenting gjøres før Jonas har sagt ja)

De 379 tas i fire bolker, minst først, og hver bolk vises til Jonas før noe sendes:

1. **17 om penger, kjøp og konto:** Jonas leser og svarer selv.
2. **19 tekniske med alvor 4–5:** økta sjekker om feilen er rettet, og legger fram et personlig svar per melding.
3. **44 der assistenten har notert «rettet» (11) eller «på vei» (33), men spilleren fortsatt ser «Mottatt»:** finn hvorfor bekreftelsen ikke har gått, før noe sendes.
4. **Resten (rundt 300; bolkene kan overlappe):** Jonas eller Magnus leser de 30 første forslagene. Holder de, sendes resten i bolker på 50 med en ærlig åpning («beklager at svaret kom sent»), aldri med takk-haill som ikke er fortjent etter dagens regler.

## Databasen

Bare tillegg («expand»), ingenting tas bort eller endrer type:

| Endring | Fase | Merknad |
|---|---|---|
| Tabellen `fb_event` og utløseren på `feedback` | B | Utløseren må aldri kunne stoppe en lagring: den fanger sine egne feil |
| `fb_mine2`, `fb_seen` | B | Nye navn; `fb_mine` står |
| `feedback.parent_id`, `fb_send3` | D | `fb_send2` står |
| `admin_contact` (bare lesing) | C | |
| Notatfeltene dokumentasjon og «forvirring» | E | I `ai_meta` (JSON), sjekket i `feedback-agent` og `notatskjema.py` |
| Discord-radene | F | Som i `discord-lytting.md` |

Alt i `supabase/` er `hoy`: bygges og prøves på testprosjektet, og kjøres i produksjon av slippet eller Jonas, som reglene sier. Edge Function-en `feedback-agent` får nye operasjoner og deployes av Jonas.

## Det som leser det som endres

| Leser | Hva som kan gå galt | Hvordan det sjekkes |
|---|---|---|
| `agent_auto_run` | Tar bare meldinger uten svartekst. En kvittering på tekniske feil er en svartekst | Tekniske er alt unntatt; test med en kvittert melding |
| `list2` og `uten_svar_24t` i dagsmeldingen | En kvittering kan få en ubesvart melding til å se besvart ut | Tellingen flyttes til hendelsesloggen («svar fra menneske») |
| `klynge.py` (`kan_rettes`) | Leser notatet, ikke svaret | Uendret; kjøres mot testprosjektet |
| `agent_fixed`, `agent_case_gh_set` | Skriver over svaret | Med loggen blir det gamle svaret stående i historikken |
| Versjoner som er ute | Kaller `fb_mine` og `fb_send2` | Ingen av dem endres |
| `tools/triage/dagsmelding.py`, `docs/systemer/tilbakemelding-og-admin.md` | Eies nå av PR #779 | Røres etter at den er flettet |

## Risikoen

- **Utløseren på `feedback`** er det eneste som kan skade noe som virker i dag. Den skrives så en feil i loggen aldri stopper en melding, og prøves med en feil lagt inn med vilje.
- **Et automatisk svar på en teknisk feil kan virke kaldt.** Derfor merket som automatisk, uten løfte, og personlige svar går foran.
- **Dialogen kan bli en supportkø.** Derfor ett svar per svar, og tak på dagslista.
- **Personvern:** ingen ny kategori opplysninger om spillerne i fase A–E. Hendelsesloggen slettes med kontoen som resten. Fase F har sin egen avklaring.

## Kostnaden

**Modellen (anslag).** En melding er rundt 400 tegnbiter (tokens, bitene modellen regner tekst i) inn (teksten, opplysningene om spillet, rammen) og 120 ut. Til listepris for Opus 5.5 (4 og 20 dollar per million) blir det rundt 0,4 cent per melding.

| Volum | Meldinger per dag | Sortering og notat per måned |
|---|---|---|
| I dag | 47 | rundt 6 dollar (60–70 kr) |
| 5 ganger | 235 | rundt 30 dollar (300–350 kr) |
| 10 ganger | 470 | rundt 60 dollar (600–700 kr) |

Med den minste modellen (Haiku 5.5) er det en førtiendedel. Discord er i dag rundt 28 meldinger om dagen i de to kanalene: noen kroner i måneden. Dagslista, tallene og versjonstellingen bruker ingen modell.

**Det vi ikke kan måle herfra:** rutinen går på et abonnement, ikke per bruk, så tallene over er hva arbeidet ville kostet, ikke en regning. Det som kan bli trangt, er taket i abonnementet og de 50 minuttene per kjøring, ikke kronene. Den faste kostnaden per timeskjøring (rutinen leser reglene sine) er større enn sorteringen og endres ikke av denne planen.

**Menneskene (anslag) er den egentlige kostnaden.** I dag trenger rundt en firedel av meldingene et menneske. Ved ti ganger volumet er det over hundre om dagen, og det går ikke. Derfor taket på femten: andelen som får personlig svar, synker, men alle får en sann kvittering, alle skal ha fått minst ett personlig svar over tid, og «Dere sa, vi gjorde» når alle.

## Valgene (venter på Jonas)

1. **Personvernerklæringen.** A (anbefalt): rett teksten nå, som en egen liten endring. B: slå av de automatiske svarene til teksten er rettet. Jeg er ikke jurist; teksten bør leses av den som godkjenner de juridiske sidene.
2. **Etterslepet.** A (anbefalt): de fire bolkene over, bolk 1 og 2 først. B: la alt stå til fase C er bygd. C: send alle forslagene nå.
3. **Kvittering for tekniske feil.** A (anbefalt): ja, merket automatisk, uten løfte. B: nei, bare mennesker svarer på feil.
4. **Dialogen.** A (anbefalt): ett svar per svar fra oss. B: fri tråd. C: ikke nå.
5. **Navn på svarene.** A (anbefalt): fornavn («Svar fra Jonas», «Svar fra Magnus»). B: «Svar fra oss».
6. **Rekkefølgen.** A (anbefalt): A–F, Discord sist. B: Discord før C.
7. **Saksforslagene (114).** Et spørsmål til Magnus, som eier flyten: skal et forslag med tre eller flere spillere godtas av seg selv?

Valgene V1–V3 i `discord-lytting.md` gjelder fortsatt for fase F.

## Antatt eller usikkert

- **Discords vilkår for utviklere er ikke lest av økta** (siden slipper ikke inn automatiske lesere). Codex' gjengivelse av punkt 15, 16, 20 og 21 er grunnlaget. Jonas må lese dem selv før fase F.
- **Hvem som har svart hva,** kan ikke telles før hendelsesloggen finnes. «Personlige svar» over er øvre grenser.
- **Andelen som trenger et menneske** (en firedel) er et anslag fra typene, ikke målt.
- **Tidene i økter** er anslag.
- **Avtalen med Anthropic** for planen rutinen går på (databehandleravtale, lagringstid) er ikke kontrollert.
- **Indeksen** (`docs/INDEKS.md`) har ikke fått denne planen: fila er reservert av PR #885.

## Hva planen ikke gjør

Ingen rangering av spillere eller Discord-brukere. Ingen automatisk posting på Discord. Ingen kobling mellom Discord-navn og spillkonto. Ingen spillertekst i git, GitHub eller Gemini. Ingen endring i takk-haillen. Ingen endring i portene for automatisk retting og slipp.
