# Fiskarlag 2: den sosiale planen (plan 07.12.2026)

Status: **FL1 (steg 198, PR #407), FL2 (steg 199, PR #414), FL3 (steg 200, PR #410) og FL4 (steg 201, PR #411) er flettet. FL4b (steg 202) er ferdig (PR #415, #426, #428; lagets samlede kvoter venter på personvernteksten). FL5 (steg 203) er bygd (`fiskarlag-2-liga.md`). FL6 (steg 204) er bygd (08.12.2026; Jonas' valg: nivåene 3, 8, 15 og 25, «Hovedleverandør» 60 tonn med 12 %, +4 står; se systemdokumentet). Valgene V1–V8 er tatt (07.12.2026). FL7 (steg 205) er bygd (08.12.2026; `fiskarlag-2-be-laget.md`). FL8 (steg 206) er bygd (08.12.2026; `fiskarlag-2-fadder.md`), PR venter på Jonas. Alle fasene FL1–FL8 er bygd.**

## Hva Jonas ba om

- 07.12.2026: «Vi skal jobbe med det sosiale aspektet av spillet og guild-mechanics som vil gjøre spillet til en sosial arena. Jeg tenker Fiskarlag er veien å gå.»
- 07.12.2026: «la oss sette opp den ultimate sosiale planen for hvordan vi kan bruke hva vi har lært av hvordan andre spill løser guild-mechanics til å gjøre "det store blå" og fiskarlag til noe spillerne kommer til å elske! Husk at det kan bli et viktig element av spillet og at det må være synlig og enkelt å starte, feks med en egen app i telefonen på spillet.»
- 07.12.2026, etter første utkast:
  - Om storbestillingen i hjemhavna: «Jeg mener oppdraget burde ligge i fiskar-appen eller hos de forskjellige fiskemottakene, fordi mange fiskere ikke er i hjemmehavna, de kan ha startet spillet på vestlandet, men holder 99% av tiden til i finnmark feks.» (Han mente Fiskarlag-appen.)
  - «Hvem burde velge ukesoppdragene til fiskemottaket? Formannen?»
  - «Jeg liker ikke vimpel-konseptet, mest fordi jeg synes rederi-logoene i spillet er ganske dårlige på dette stadiet.»
  - «Kosmetikk trenger vi heller ikke tenke så mye på for øyeblikket.»
  - «Det viktige er at å delta i et aktivt og bra fiskarlag kan være lønnsomt om alle drar i samme retning tenker jeg, og at suksessen blir synlig ovenfor andre spillere og fiskarlag for å skape konkurranse.»
- 07.12.2026, om kvotene: «Hvordan tenker du vi burde løse dette med kvoter? Jeg antar at for mange kommer det til å bli et reellt problem at de blir begrenset fordi de ikke har kvote nok til å kunne fiske torsk. Her har vi mulighet til å blidgjøre spillere og skape reell verdi.»
- Fra før (30.10.2026, `oppdrag-2.md`): «Ja, dette med fiskarlag må vi satse fullt ut på. Det kan vi et av de viktigste sosiale elementene i spillet.»

## Hva som finnes i dag

- **Fiskarlaget per havn** (F1–F3 i `oppdrag-2.md`, bygd 31.10.2026; `ui/09c-pubsoc.js`: `PUBSOC.lagCard`, `lagHit`, `LAG_LINES`, `lagBoardHtml`, `lagPost`, `lagMine`, `lagWeek`). Serveren: `lag_members`, `lag_join(port, w)`, `lag_get(w, x, y)` (`20261009120000_pub.sql`, `20261030140000_lag_goal.sql`), `lag_posts`, `lag_post`, `lag_board` (`20261030160000_lag_board.sql`). Laget er havnas id, uten navn. Innmelding bare i puben. Ukemålet er 1 500 kg per medlem som har levert, premien 3 000 kr. Tavla har faste lapper.
- **Bygdekampen** (`bygde_top(w)`, `bygdeCard` i `ui/06d-season-folk.js`): mottak mot mottak per landsdel.
- **Venner** (`ui/10k-friends.js`, `friends_get`), **delte fangstmerker** (`ui/10l-share.js`, `mark_share` med `scope 'l'` for laget), **tuting og faste hilsener** (`ui/10n-hail.js`), **slep mellom spillere** (`ui/10o-ptow.js`).
- **Pubpraten** (Puben 2 P2, `20261203100000_pub_chat.sql`, `pub_chat_get` i `ui/09c-pubsoc.js`): fritekst med filter (`chat_words`, lenker, telefonnumre, andre apper), rapportering, blokkering og demping. Koden ligger i arbeidsgrenen. Tabellene og funksjonene (`chat_lines`, `chat_words`, `chat_bad`, `pub_say`) finnes i produksjonen (sjekket på nytt 07.12.2026 under byggingen av FL1; den første sjekken samme dag leste feil og sa at de manglet).
- **Topplista** (`top_list` med `kr`, `kg`, `tot`, `tkg`, `fs`; `ui/phone/09-vaer-post-salg-redning.js`), **flagg og rederiflagg på andres båter** (TP1, `flagOf` i `ui/10j-paint.js`, de seks nærmeste innen 250 m), **juksesjekken** (`cheat_out_*`) som alt holder merkede kontoer ute av lagets mål.
- **Mottakene husker alt** for hver spiller: bestyrerens bestillinger fra tredje levering (`T.rep`, `turAsk` i `core/09g-turer.js`) og fast kunde (`core/09d-folk.js`, `FOLKAPP.page`). Avtalene i FL3 er det samme for et lag.
- **Kvotene** (`core/03d-quota.js`, 5.5 i `docs/systemer/kvoter-og-regler.md`): åpen gruppe har 4,0–6,4 tonn torsk, pluss 3,5 tonn i kystfiskeordningens kommuner og 2 tonn i alderstillegg; hyse og sei har ingen maksimalkvote der. Målt 25.11.2026: 48 av 330 spillere i åpen gruppe hadde fylt torskekvota, median fire ekte dager etter første levering. «Kvoten som tar slutt» er det spillerne klager mest på (20 tilbakemeldinger, `abonnement.md`). Kvotesamarbeid (§ 31) finnes med en NPC-eier (`COOP`, `coopOffer`), kvotemarkedet selger hjemler mellom spillere (`ui/phone/04b-kvotemarked.js`), og leie av kvote er ikke lov (§ 30).
- **Telefonen:** appene står i `APPS` og `GROUPS` i `ui/phone/00-shell.js`; `appShown` og `appUnlock` i `ui/07c-handbook.js` styrer når en app vises.

### Tallene fra produksjonen (07.12.2026, bare antall)

| | Antall |
|---|---|
| Registrerte spillere, aktive siste 7 dager | 5 892 av 6 175 |
| Aktive siste døgn | 1 817 |
| Medlemmer i et fiskarlag | 189 (3 %) |
| Lag med medlemmer | 94 |
| Lag med bare én aktiv | 45 |
| Lag med fem eller flere aktive | 6 (største: 11) |
| Hjemhavner blant de aktive | 150 |
| Spillere med minst én venn | 336 |
| Lapper på lagstavlene | 31 |
| Ukemål nådd siste 14 døgn | 540 (rundt 45 lag hver spilluke på 28 ekte timer) |

Fem grunner til at laget ikke virker: ingen finner det, lagene er for små, laget har ingen identitet, målet krever ikke samarbeid, og ingen kan snakke sammen.

## Det vi tar med fra andre spill

Fra hukommelsen, ikke slått opp 07.12.2026; enkelttall kan være utdaterte.

| Mønster | Hvor | Hva vi gjør |
|---|---|---|
| Navn som vises overalt | WoW | Lagets navn i AIS-kortet, på topplista, hos mottakene og i Kystposten (FL1, FL3, FL4) |
| Ranger, og en leder som kan byttes når han er borte | WoW | Formann, styre, medlem; formannen byttes automatisk etter 14 døgn borte (FL1) |
| Egen kanal og dagens beskjed | WoW, FFXIV | Lagets kanal i appen (FL2) |
| Felles mål med trinn, hver for seg | Clash of Clans, Hay Day | Avtalene med mottakene (FL3) og lagets uke (FL4) |
| Tak per medlem, så laget trenger bredde | Destiny 2 | Høyst 100 poeng per medlem per uke (FL4), og minst tre medlemmer på hver avtale (FL3) |
| Minimum for å hente lagets premie | Clash of Clans | 20 poeng selv (FL4) |
| Be om og gi små ting med dagstak | Clash of Clans | «Be laget» (FL7) |
| Liga mellom lag på samme nivå | Clash of Clans, Hay Day | Lagligaen, de ti beste teller (FL5) |
| Noe felles som varer | WoW, Guild Wars 2 | Lagets omdømme hos mottakene, «Fast leverandør» (FL6) |
| Lag tilbys rett etter opplæringen | mobilspill | Forslag rett etter registreringen (FL1), fadder og verving (FL8) |

Det vi lar ligge, og hvorfor:

- **Raid på fast tid:** gir plikt og utbrenthet, og bryter «sosialt er additivt».
- **Fordeler som vokser med antall medlemmer:** WoW tok dem ut i 2014 fordi de straffet små lag.
- **Gaver til hele laget når én kjøper for ekte penger:** viser hvem som kjøper spillfordeler, mot regelen om at haill aldri synes.
- **Territorium som kan tapes:** bryter «aldri tap av det spilleren eier».

## Slik blir det for spilleren

- **Nå (30–90 sekunder):** se hvem i laget som er på sjøen, svare i kanalen, se avtalen flytte seg etter egen levering.
- **I dag:** levere på en av lagets avtaler, fylle sine poeng, gi is eller agn til en som ber.
- **Denne uka:** fylle avtalene sammen og få tillegget, klatre i ligaen, bli ukas leverandør hos et mottak.

## Lønnsomt og synlig (Jonas 07.12.2026)

**Det som lønner seg**, i den rekkefølgen det merkes:

1. **Avtaletillegget** (FL3): en fylt avtale gir hvert medlem et tillegg i prosent av det hun selv leverte på den. Det er lagets viktigste inntekt, og det kommer bare når flere drar i samme retning.
2. **Ukas trinn** (FL4): kroner etter båtens egen kurve når laget når trinnene.
3. **Fast leverandør** (FL6): et lag som fyller avtaler hos samme mottak uke etter uke, får bedre vilkår der.
4. **Delte méd, «Be laget» og fadderen** (FL2, FL7, FL8): bedre fiske og lavere utgifter.

**Det som synes for andre:**

- Lagets navn i AIS-kortet, med divisjonen og plassen.
- Hvert mottaks tavle: lagene som leverer der denne uka, «Ukas leverandør» øverst, og «Fast leverandør» på mottakets kort i kartet.
- Topplista for lag: uka, sesongen og landsdelen.
- Kystposten: fylte avtaler med lagets navn, og «Ukas fiskarlag» i hver landsdel. Ukas varsel nevner det.
- «Finn et lag» er ordnet etter resultatene, så et lag som gjør det bra, får flere søkere.

## Fasene

Hver fase er én økt. Alle har en migrering og er `hoy` i `tools/ci/risiko.py`: de blir ferdig testede PR-er til Jonas. Migreringene er bare tillegg («ok» i `tools/ci/migsjekk.py`). `lag_join`, `lag_get`, `lag_post`, `lag_board`, `mark_share`, `pos_put` og `pos_world` endres ikke; alt nytt heter `lag2_*`.

### FL1: laget og appen

- **Bygger:**
  - Serveren: `lag2` (navn, farge, åpent/søknad/lukket, språk), `lag2_members` (rang), `lag2_req` (søknader og invitasjoner), og funksjonene `lag2_create`, `lag2_find`, `lag2_join`, `lag2_answer`, `lag2_leave`, `lag2_rank`, `lag2_get`, `lag2_world` (hvem som er i hvilket lag, for kartet).
  - Appen **Fiskarlag** (`lag`) på telefonen, først i gruppa «Verden», synlig for alle registrerte. Uten lag: «Finn et lag» (åpne lag som leverer der spilleren selv leverer, med aktive medlemmer, språk og resultater, ett trykk for å bli med) og «Stift et lag» (navn og farge: to trykk, gratis). Med lag: Laget, Medlemmer, og plass til fanene som kommer.
  - Laget har et navn og én farge (for kartet og listene). Ingen vimpel og ingen logo (Jonas 07.12.2026).
  - Laget har ingen hjemhavn. Appen viser «Leverer mest i …», regnet fra medlemmenes landinger.
  - Rangene formann, styre (inntil tre) og medlem. Formannen byttes automatisk til den i styret som har vært lengst med, når han har vært borte i 14 ekte døgn.
  - Inntil 30 medlemmer. En som har vært borte i 30 døgn, står «på land» og teller ikke mot taket; plassen er hennes når hun kommer tilbake. Ingen kastes ut automatisk.
  - Synligheten: forslag om lag rett etter registreringen, lagets navn i AIS-kortet med «Søk om plass» og «Inviter til laget», «Inviter til laget» i Venner, og pubens langbord og Sesong-kortet åpner appen.
  - De 189 som er i et havnelag i dag: ingen flyttes. De får ett kort («Fiskarlaget er nytt») med lagene som leverer der de selv leverer, og merket for uker med levering (`lagw`) teller videre.
- **Filer:** ny migrering, ny `ui/10x-lag.js` (`LAG2`), ny del `ui/phone/15-lag.js`, `ui/phone/00-shell.js`, `ui/07c-handbook.js`, `ui/10h-world.js` (AIS-kortet), `ui/10k-friends.js`, `ui/09c-pubsoc.js` (langbordet), `ui/06d-season-folk.js`, malen, `tools/server/` (admin: lagene, gi nytt navn).
- **Tester:** ny `tests/lag2test.py` (LITE, falsk database som `lagtest`, begge formater), `sqltest` for funksjonene, `friendtest`, `pubtest`.
- **Måles:** `lag2_create`, `lag2_join`, `lag2_leave`; ny rute i admin: andelen registrerte i et lag, lag med fem eller flere aktive, og tilbake dag 7 og 30 for medlemmer mot resten.
- **Ferdig når:**
  1. En registrert spiller stifter et lag på to trykk og en annen blir med på ett, i begge formater.
  2. Lagets navn står i AIS-kortet hos en tredje spiller.
  3. En formann som har vært borte i 14 døgn, er byttet, og `sqltest` viser det.
  4. Et navn som er en ekte organisasjon eller på filterlista, blir nektet (V3).
  5. En gammel klient som kaller `lag_join` og `lag_get`, får samme svar som før.

### FL2: kanalen og laget i kartet

- **Krever** pubpratens tabeller og filter. De er i produksjonen (sjekket 07.12.2026).
- **Bygger:**
  - Lagets kanal i appen: fritekst på inntil 420 tegn (Jonas 07.12.2026: «Fritekst på opp til 420 tegn. Trenger ikke moderering.»), bare for medlemmer (`lag2_chat_send`, `lag2_chat_get`). `chat_lines` har et tak på 140 tegn, så kanalen får sin egen tabell eller en ny kolonne; det avgjøres i steget. Hvor mye av pubpratens automatiske vern som følger med (filteret mot lenker, telefonnumre og ordlista, rapportering, blokkering), avklares med Jonas ved start: spillet har 13-årsgrense, og vernet i puben er bygd for den. De siste sju døgnene kan leses. De faste linjene (`LAG_LINES`) blir hurtigknapper.
  - Dagens beskjed fra formannen eller styret, øverst i appen.
  - Tall for ulest på appens flis. Ingen push (se «Planen gjør ikke»).
  - Kartet: lagets båter har en ring i lagets farge. «Hvem er på sjøen» i appen. **Ikke bygd, venter på Jonas:** et medlem med lukket spill der båten sist lå (som venner). I et åpent lag er medlemmene fremmede for hverandre, og hvor en båt ligger når spillet er lukket, bør han si ja til sammen med personvernteksten.
  - (Flyttet til FL7, 07.12.2026: delte fangstmerker til laget og et rop om slep merket «Fra laget». De hører til hjelpen mellom medlemmer.)
- **Filer:** ny migrering, `ui/10x-lag.js`, `ui/phone/15-lag.js`, `ui/03-map.js` eller `ui/03a-chart.js` (båtene), `ui/10l-share.js`, `ui/10o-ptow.js`, `src/legal/personvern.html` (ett avsnitt), admin («Pubpraten» får lagkanalene).
- **Tester:** `lag2test`, `sqltest` (filteret, bare medlemmer leser), `sharetest`, `ptowtest`.
- **Måles:** `lag2_chat` (antall linjer, ikke innholdet), andelen lag med prat siste døgn, rapporter per 1 000 linjer.
- **Ferdig når:**
  1. To medlemmer ser hverandres linjer innen 15 sekunder, og en som ikke er medlem, får ingenting.
  2. En linje med lenke, telefonnummer eller et ord på lista blir nektet, som i puben.
  3. To rapporter fra to kontoer skjuler linja for alle.
  4. Lagets båter står i lagets farge i kartet, i begge formater.

### FL3: avtalene med mottakene

- **Bygger:**
  - **Tilbudene:** hvert fiskemottak langs kysten har hver ekte uke (V4) tilbud til fiskarlag: inntil to arter som er i sesong der og som mottaket tar imot, hver i tre størrelser. Startverdier for torsk: liten 3 tonn med 4 % tillegg, middels 10 tonn med 7 %, stor 30 tonn med 10 % (målt mot landingene 07.12.2026; planen sa først 10, 30 og 80); andre arter etter prisen (V6).
  - **Hvor de står:** i fanen «Avtaler» i Fiskarlag-appen (ordnet etter hvor medlemmene er og leverer, med søk på art og landsdel), og hos hvert mottak når båten ligger der. Ingen avtale er knyttet til en hjemhavn.
  - **Hvem som tegner (V5):** formannen og styret tegner inntil tre avtaler i uka. Hvert medlem kan «ønske» et tilbud med ett trykk, og styret ser tallene. Har ingen tegnet innen tirsdag 06:00, får laget selv den mellomste avtalen hos mottaket og for arten medlemmene leverte mest av uka før. En tegnet avtale står uka ut.
  - **Fyllingen:** alt medlemmene leverer av arten til det mottaket fra de ble medlem, teller, fra `landings`. Minst tre medlemmer må ha levert sin del (5 % av avtalen, høyst 500 kg), ellers gis ikke tillegget.
  - **Tillegget:** når avtalen er fylt før søndag 20:00, får hvert medlem prosenten av verdien hun selv leverte på den, for kiloene som fylte avtalen. Er den minst 60 % fylt, gis halve prosenten. Under det skjer ingenting. Tillegget hentes i appen med serverens tall («Hent tillegget»), uten frist, også av den som har gått ut av laget.
  - **På skjermen:** leveringsskjermen og sluttseddelen hos mottaket viser «På lagets avtale: 12,4 av 30 tonn, +7 % når den er fylt». En som ikke er i et lag, ser at fiskarlag leverer på avtale der, med inngang til appen.
  - **Mottakets tavle:** lagene som leverer der denne uka, etter kilo, med «Ukas leverandør» øverst. Kortet til mottaket i kartet viser ukas leverandør.
  - **Kystposten** skriver om en fylt stor avtale med lagets navn.
- **Filer:** ny migrering (`lag2_avtale`, `lag2_avtale_sign`, `lag2_avtale_get`, `lag2_mottak_top`), ny `core/09r-lag.js` (tilbudene per mottak og uke, regnet likt hos alle fra uka og mottakets id; størrelsene og prosentene i én tabell som serveren også har), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `ui/07-guide.js` (sluttseddelen), `ui/08-actions.js` (`sell`), `core/09h-press.js`, kartets kort for mottak.
- **Tester:** ny `tests/unit/lag.test.mjs` (tilbudene: bare arter i sesong som mottaket tar; fyllingen, 60 %-regelen, tre medlemmer), `lag2test`, `sqltest` (serveren nekter en størrelse eller prosent utenfor tabellen; bare formann og styre tegner), `posttest`. `/stikkprove`: tilbudene sett hos mottak i sør, midt og nord.
- **Måles:** `lag2_avtale` (tegnet, fylt, størrelsen), andelen lag med minst én fylt avtale, medlemmer per fylt avtale, og kronene betalt i tillegg per uke mot all levert verdi.
- **Ferdig når:**
  1. Et lag tegner en avtale hos et mottak i Finnmark og en i Vestlandet, og medlemmer begge steder ser sin avtale på leveringsskjermen.
  2. Tre medlemmer fyller en avtale, og hver får prosenten av sin egen levering, én gang.
  3. Et lag uten formann på plass har en avtale tirsdag morgen.
  4. Et medlem alene som fyller avtalen, gir ikke tillegg (`sqltest`).
  5. Mottakets tavle viser lagene etter kilo hos en spiller som ikke er i noe lag.

### FL4: lagets uke og topplista for lag

- **Bygger:**
  - **Ukepoeng:** bidraget måles mot båtens eget lasterom, så en sjark og en tråler kan gi like mye. 1 poeng per 1 % av «ukeslasten» (fem fulle lasterom, startverdi), høyst 100 poeng per medlem per uke, uansett hvor på kysten det leveres. Regelen står ett sted (`lagPoeng` i `core/09r-lag.js`) og regnes på serveren fra `landings`.
  - **Tre trinn:** 300, 800 og 1 500 poeng for laget (startverdier). Alles poeng teller, så ingen trekker ned. Et lag med tre aktive når trinn 1.
  - **Premien** per trinn til hvert medlem som har minst 20 poeng selv: kroner etter båtens egen kurve (balanseregelen i `oppdrag-og-kystposten.md`), og et drypp fra kysten på trinn 2 og 3. Den flate premien på 3 000 kr går ut for nye klienter.
  - Fanen «Uka» i appen: stolpen med trinnene, hvert medlems poeng og avtalene.
  - **Topplista for lag** (fanen «Lag»): uka, sesongen og landsdelen, med poengene og antall fylte avtaler. AIS-kortet viser lagets plass.
  - **«Ukas fiskarlag»** i hver landsdel i Kystposten søndag kveld, og i ukas varsel.
- **Filer:** ny migrering (`lag2_week`, `lag2_top`), `core/09r-lag.js`, `core/09h-press.js`, `ui/10x-lag.js`, `ui/phone/15-lag.js`, `ui/phone/09-vaer-post-salg-redning.js`, `ui/05i-ukas.js` (lagets linje på søndagskortet), `ui/10h-world.js`.
- **Tester:** `lag.test.mjs` (poengregelen, taket, trinnene), `lag2test`, `sqltest`, `posttest`.
- **Måles:** `lag2_trinn` (lag per trinn per uke), andelen medlemmer over 20 poeng. Trinnene justeres etter to uker.
- **Ferdig når:**
  1. En sjark og en havgående båt som begge leverer ett fullt lasterom, får like mange poeng (enhetstest).
  2. Et medlem over 100 poeng gir laget 100, og et medlem som ikke har levert, endrer ingenting.
  3. Premien betales én gang per trinn, bare til medlemmer med 20 poeng.
  4. Merkede kontoer teller ikke i lagets sum eller på topplista (`cheat_out_*`), og haill vises ingen steder.

### FL4b: kvotene i laget (forslag 07.12.2026, V8)

Alt her finnes i regelverket spillet alt følger. Ingen ny kvote blir til.

- **Bygger:**
  - **Lagets kvoter** i appen: hvor mye hvert medlem har igjen per art, og summen for laget. Fanen «Avtaler» merker tilbudene som passer det laget har kvote til, og formannen ser det når han tegner.
  - **Kortet «Torskekvoten er full»** (`kvFull`, `kvFullLic`) får knappen «Lagets avtaler på andre arter». Den som har fylt torsken, får en avtale på hyse eller sei med tillegg i stedet for en vegg.
  - **Kvotesamarbeid mellom medlemmer** (§ 31, lukket gruppe under 11 m hjemmelslengde): et medlem som ikke fisker kvoten sin i år, tilbyr den til laget. Et annet medlem fisker den, og de deler verdien av torsken likt, som med NPC-eieren i dag. Eieren får sin del også når spillet er lukket, og den står i «Mens du var borte». Ett samarbeid per hjemmel per år.
  - **Hjemler til laget først:** en hjemmel som legges ut i kvotemarkedet, kan tilbys lagets medlemmer i et døgn før den går ut til alle. Laget blir veien fra åpen til lukket gruppe.
- **Filer:** ny migrering (`lag2_kvote`, `lag2_coop`, en hovedbok for eierens del som `broker_ledger`), `core/03d-quota.js` (`COOP` med et medlem som partner), `ui/phone/04-kvote.js`, `ui/phone/04b-kvotemarked.js`, `ui/10t-kvotemarked.js`, `ui/10x-lag.js`, `ui/phone/15-lag.js`. Rører lagret spillerdata: `hoy`.
- **Tester:** `tests/unit/` (kvotesamarbeidet: delingen, ett per hjemmel per år, årsskiftet), `quotatest`, `kvfulltest`, `sqltest` (eierens del betales én gang, bare av landet torsk), `lag2test`.
- **Måles:** andelen medlemmer med full torskekvote som leverer på en avtale uka etter, kvotesamarbeid per uke, tonn fisket på andres kvote, hjemler solgt innen laget, og tilbakemeldinger om kvote per uke.
- **Ferdig når:**
  1. Et medlem med full torskekvote kommer fra kvotekortet til en avtale på hyse eller sei på to trykk.
  2. To medlemmer i lukket gruppe under 11 m inngår kvotesamarbeid, torsken landes på eierens kvote, og begge får halve verdien, eieren også med spillet lukket.
  3. Samarbeidet nektes for åpen gruppe og for 11 m og over, med grunnen og kilden.
  4. En hjemmel tilbudt laget først er usynlig for andre i et døgn og går så ut til alle.

### FL5: lagligaen

- **Bygger:**
  - Sesonger på fire ekte uker. Lagets ligapoeng en uke er summen av de ti medlemmene med flest ukepoeng (høyst 1 000), pluss 100, 200 eller 300 for hver fylt avtale etter størrelsen. Et lag på tolv kan måle seg med et på tretti, og ingen trekker ned ved å være borte.
  - Divisjoner på 20 lag. De tre beste rykker opp og de tre siste ned; ingenting annet går tapt.
  - Premier: kroner til medlemmene i de tre beste lagene i hver divisjon (etter båtens kurve), sak i Kystposten, og divisjonen og plassen ved lagets navn overalt det vises.
  - Fanen «Liga» i appen, og sesonghendelsene (Lofotfisket og de andre) får en tavle for lag.
  - **Lagets rekorder** i appen (flyttet hit fra FL4, 07.12.2026): største fisk per art blant medlemmene. Rekordene ligger i dag bare i spillerens egen lagring (`recCatch`, `S.rec`), og nyhetstypen `fish` sendes ikke av spillet, så steget trenger en egen vei til serveren (`lag2_rec_put`, med et tak per art fra `SPECIES`) før laget kan vise dem.
- **Filer:** ny migrering (`lag2_liga`), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `core/09r-lag.js`, `core/09h-press.js`, `core/09c-seasons.js`.
- **Tester:** `lag.test.mjs` (de ti beste, avtalepoengene, opprykk), `lag2test`, `sqltest`, `posttest`.
- **Måles:** lag per divisjon, andelen lag som leverer alle fire ukene, tilbake dag 30 for medlemmer i liga mot resten.
- **Ferdig når:**
  1. Et lag med 12 og et med 30 medlemmer der de ti beste er like, får samme poeng.
  2. Sesongen lukkes på serveren én gang, med opprykk og nedrykk, også når ingen klient er åpen.
  3. Divisjonen og plassen står ved lagets navn i AIS-kortet og på mottakets tavle.

### FL6: omdømmet og «Fast leverandør»

- **Bygger:**
  - Laget får et omdømme hos hvert mottak, i fem nivåer, bygd av fylte avtaler der (som bestyrerens hukommelse for én spiller, `T.rep`). Omdømmet synker ikke når laget er borte.
  - Hvert nivå gir bedre vilkår hos det mottaket: ett prosentpoeng mer i tillegg per nivå fra nivå 2 (høyst +4), og fra nivå 3 en fjerde størrelse («Hovedleverandør»).
  - **Fast leverandør:** laget som fylte flest avtaler hos mottaket forrige sesong (minst tre av fire uker), står med navn på mottakets kort i kartet og øverst på tavla hele neste sesong.
  - Fanen «Avtaler» viser lagets omdømme per mottak.
- **Filer:** ny migrering (`lag2_rep`), `core/09r-lag.js`, `ui/10x-lag.js`, `ui/phone/15-lag.js`, kartets kort for mottak.
- **Tester:** `lag.test.mjs` (nivåene, taket på +4), `lag2test`, `sqltest`.
- **Måles:** lag med nivå 3 eller høyere et sted, mottak med en fast leverandør, tillegget i kroner per uke.
- **Ferdig når:**
  1. Tre fylte avtaler hos samme mottak løfter laget ett nivå der, og tillegget neste uke er ett prosentpoeng høyere.
  2. Et lag med 3 og et med 30 medlemmer får samme vilkår på samme nivå.
  3. «Fast leverandør» står på mottakets kort hos en spiller uten lag, sett på tre steder (sør, midt, nord).

### FL7: «Be laget»

- **Bygger:**
  - (Flyttet hit fra FL2, 07.12.2026.) Delte fangstmerker til laget går til det nye laget (`lag2_mark_share`), og et rop om slep fra et medlem merkes «Fra laget» i kartet og kanalen (`ui/10l-share.js`, `ui/10o-ptow.js`).
  - Et medlem ber laget om én ting: is, agn eller bøting av garn. Inntil tre medlemmer gir hver sin del, av eget lager eller for en liten sum.
  - Tak: tre spørsmål i døgnet, ti gaver i døgnet per giver, og en verdi per døgn som er liten mot en vanlig levering. Aldri spillkroner, aldri utstyr, aldri noe kjøpt.
  - Giveren får 2 ukepoeng per gave (høyst 20 i uka) og teller i merket «Hjelpsom». Medlemslista viser gitt og fått. «Takk» er en fast gest.
  - Gavene føres i en hovedbok på serveren og hentes inn i lagringen ved neste start (som `broker_ledger`).
- **Filer:** ny migrering (`lag2_help`), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `core/09f-merker.js`, `core/09r-lag.js`.
- **Tester:** `lag2test`, `sqltest` (takene, to kontoer kan ikke gi mer enn taket), `lag.test.mjs`, `merketest`.
- **Måles:** `lag2_be`, `lag2_gi`; andelen spørsmål som får svar innen en time.
- **Ferdig når:**
  1. Et spørsmål om is får is fra en annens lager, og begge lagringene stemmer etter omstart.
  2. Det ellevte forsøket på å gi samme døgn blir nektet på serveren.
  3. Ingen vei gjennom «Be laget» flytter spillkroner eller utstyr (`sqltest`).

### FL8: fadder og verving

- **Bygger:**
  - **Fadder:** et medlem med minst ti års fartstid kan si «Jeg tar imot lærlinger». En ny spiller som blir med, får en fadder. Fadderen ser lærlingens milepæler i «Første uke på sjøen», og får merket «Læremester» og et drypp når lærlingen fullfører et kapittel. Lærlingen får første is og agn fra fadderen.
  - **Verving:** en lenke rett inn i laget (`?lag=<kode>`), delt med telefonens delemeny. Den nye havner i laget etter registreringen, og begge får et drypp. Høyst fem vervegaver i uka per spiller.
- **Filer:** ny migrering (`lag2_fadder`, `lag2_invite`), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `core/09f-merker.js`, `ui/08c-start.js` eller `ui/11-boot.js` (lenka), `ui/10f-cloud.js` (etter registreringen; `hoy`).
- **Tester:** `lag2test`, `sqltest`, `merketest`; `tut.py` i liggende (lenka må ikke forstyrre første tur).
- **Måles:** `lag2_invite` sendt og fullført, andelen nye i lag innen første døgn, tilbake dag 7 for lærlinger mot andre nye.
- **Ferdig når:**
  1. En ny spiller som åpner lenka, fullfører første tur som vanlig og står i laget etter registreringen.
  2. Den sjette vervegaven samme uke blir nektet på serveren.
  3. Fadderen får merket når lærlingen fullfører kapittel 1, én gang.

## Valgene

**V1. Hvem eier laget?**
- **A (anbefalt):** spillerne stifter lag som gjelder hele kysten; havna beholder bygdekampen. *189 medlemmer på 94 havnelag viser at ett lag per havn blir for smått.*
- B: ett lag per havn som i dag, slått sammen til større områder.
- C: begge deler.

**V2. Fritekst i lagets kanal?**
- **A (anbefalt):** ja, med pubpratens vern. *Uten prat blir det ikke en sosial arena.* Pubpratens tabeller og filter er alt i produksjonen.
- B: bare faste linjer.

**V3. Lagets navn.**
- **A (anbefalt):** fritt navn gjennom navnefilteret, vist som «Fiskarlaget Nordavind». Navn på ekte organisasjoner og stedsnavn pluss «Fiskarlag» blir nektet. *Norges Fiskarlag har rundt 100 lokallag, og lagene heter som «Finnmark Fiskarlag» og «Sunnmøre Fiskarlag» (kildene nederst).*
- B: navnet settes sammen av to ordlister, uten moderering.
- C: fritt navn med bare det vanlige filteret.

**V4. Rytmen.**
- **A (anbefalt):** ekte uker, og sesonger på fire. *Folk samles etter sin egen uke, som i kappløpet.*
- B: spilluka på 28 ekte timer.

**V5. Hvem tegner avtalene med mottakene?**
- **A (anbefalt):** formannen og styret, etter medlemmenes ønsker, og laget får en avtale av seg selv om ingen har tegnet innen tirsdag morgen. *Lederen får en jobb som betyr noe, men laget står aldri uten avtale fordi én er borte.*
- B: medlemmene stemmer, og flertallet avgjør.
- C: helt automatisk, etter hvor medlemmene leverte uka før.

**V6. Hvor mye skal en fylt avtale lønne seg?**
- **A (anbefalt):** 4, 7 og 10 % tillegg for liten, middels og stor avtale, og inntil 4 prosentpoeng til fra omdømmet. *Det merkes på sluttseddelen, men er langt under haill (+100 %), så det tar ikke salget.*
- B: halvparten (2, 4 og 5 %).
- C: det dobbelte (8, 14 og 20 %).

**V7. Sjøhuset.**
- **A (anbefalt):** ut av planen nå. Lagets omdømme hos mottakene (FL6) er det felles som varer. *Sjøhuset var mest pynt, og omdømmet er både lønnsomt og synlig.*
- B: behold sjøhuset som en side i appen, i tillegg til omdømmet.

**V8. Kvoten for den som er i åpen gruppe.**
- **A (anbefalt):** bare det regelverket har (FL4b): avtaler på hyse og sei, kvotesamarbeid mellom medlemmer i lukket gruppe, og hjemler til laget først. *Kvoten er det som gir hjemlene og kvotemarkedet verdi, og spillet har til nå sagt nei til kvote uten hjemmel i forskriften.*
- B: i tillegg en «avtalekvote»: et lag som fyller en avtale på torsk, får en liten ekstra torskekvote til medlemmene. Den er spillets egen regel og finnes ikke i forskriften for 2026.
- C: rekrutteringskvotebonusen (§ 24, 16 tonn, av avsetningen på 450 tonn i kvotekjeden) deles ut gjennom lagligaen. Avsetningen og bonusen er ekte; at laget avgjør hvem som får den, er spillets egen regel. Jonas valgte bonusen bort 25.11.2026.

**Jonas 07.12.2026: «Greit, da prøver vi med A først. Kjør på.»** V8 er A. V1, V3, V4, V5 og V7 er tatt etter anbefalingen (A) og kan snus.

**Jonas 07.12.2026, spurt med spørsmålsverktøyet etter at FL1 var bygd:** V2: «Fritekst på opp til 420 tegn. Trenger ikke moderering.» V6: A (4, 7 og 10 %). PR-en for FL1: «Åpne PR-en».

Avgjort av Jonas 07.12.2026: ingen vimpel eller logo for laget, ingen kosmetikk i denne planen, avtalene ligger i Fiskarlag-appen og hos mottakene og ikke i en hjemhavn, et godt lag skal lønne seg, og suksessen skal synes for andre.

Valg økta har tatt selv, som kan snus: 30 medlemmer, formannen byttes etter 14 døgn, inntil tre avtaler i uka, minst tre medlemmer på en avtale, opprykk og nedrykk i ligaen, ingen hjemhavn for laget, ingen flytting av dagens medlemmer.

## Antatt eller usikkert

- **Økonomien i avtalene:** størrelsene (10, 30 og 80 tonn) og prosentene er ikke regnet mot hva lagene faktisk leverer. FL3 måler kronene betalt i tillegg mot all levert verdi, og tallene justeres etter to uker. Serveren kjenner ikke sesongene; den sjekker bare at størrelsen og prosenten står i tabellen, og teller landingene.
- **Kvotesamarbeidet:** § 31 krever at begge eierne er om bord. Med en NPC mønstrer han på; med et medlem som har lukket spillet, må figuren hennes gjøre det samme. Delingen 50/50 er en antakelse fra før. At ordningen gjelder lukket gruppe under 11 m hjemmelslengde, er lest i regjeringens omtale for 2025; § 31 for 2026 må leses ordrett før FL4b bygges.
- **Åpen gruppe:** forslaget gir ikke mer torsk til den som er i åpen gruppe, bare noe lønnsomt å gjøre i stedet og en raskere vei til en hjemmel. Om det er nok til at klagene på kvoten går ned, vises først av tallene.
- **Store båter og små:** en avtale telles i tonn, så et lag med havgående båter fyller den lettere enn et lag med sjarker. De tre størrelsene er svaret i første runde; om det holder, vises av hvilke lag som fyller hva.
- **Poengregelen:** «ukeslasten» på fem fulle lasterom er ikke målt. Serveren kjenner i dag ikke lasterommet per båttype; FL4 må gi den det (en liten tabell skrevet av bygget fra `VESSELS`). Om leveringene fra mannskapet mens spillet er lukket skal telle fullt, er ikke avgjort; planen teller dem fullt.
- **Trinnene** (300, 800, 1 500), ligapoengene for avtaler og tallene i «Be laget» er startverdier. De leses av etter to uker.
- **Belastningen:** kanalen hentet hvert 15. sekund av flere tusen spillere er ikke målt mot databasen. FL2 måler den, og går over reléet (`tools/server/rt/`) om den er for høy.
- **Modereringen:** fritekst i opptil 200 kanaler gir mer å se over enn puben. Hvor mange rapporter det blir, vet vi først etter FL2.
- **Andre spill:** mønstrene i tabellen er fra hukommelsen, ikke fra kilder.
- **Navn (V3):** lista over dagens lokallag er ikke hentet; fiskarlaget.no har den. Om et spillerlag med et fritt navn foran ordet «Fiskarlaget» kan forveksles med et ekte lag, er en vurdering Jonas tar.
- **Effekten:** at lag gir flere som kommer tilbake, er kjent fra andre spill, men ikke målt her. FL1 gjør det lesbart før resten bygges.

## Hva planen ikke gjør

- VHF-praten med kanal 16 (A1 i `docs/forslag.md`) og tale.
- Push for prat eller for det laget gjør. Regelen er push bare om egen båt og eget redskap; ukas varsel får lagets resultat.
- Spillkroner, utstyr eller båter mellom medlemmer, og båter laget eier sammen.
- Oppmøtekrav, automatisk utkastelse og alt som straffer den som er borte.
- Territorium som kan tapes.
- Vimpel, logo, sjøhus og annen kosmetikk for laget (Jonas 07.12.2026).
- En hjemhavn for laget.
- Abonnementet (`abonnement.md`): laget er gratis å stifte og være med i.
- Endringer i bygdekampen, venner og puben utover inngangene til appen.

## Kilder

- Samfiske (kvotesamarbeid) for lukket gruppe under 11 m: [Regjeringen, regulering av torsk, hyse og sei i nord i 2025](https://www.regjeringen.no/no/aktuelt/regulering-av-torsk-hyse-og-sei-i-nord-i-2025/id3081155/), søketreff 07.12.2026. Kvotene ellers: 5.5 i `docs/systemer/kvoter-og-regler.md` (J-161-2026).
- Navn og oppbygning: [Store norske leksikon, Norges Fiskarlag](https://snl.no/Norges_Fiskarlag); [Norges Fiskarlag, engelsk side](https://fiskarlaget.no/english/); [Lokalhistoriewiki, Finnmark Fiskarlag](https://lokalhistoriewiki.no/wiki/Finnmark_Fiskarlag); [Lokalhistoriewiki, Sunnmøre Fiskarlag](https://lokalhistoriewiki.no/wiki/Sunnm%C3%B8re_Fiskarlag). Søketreff 07.12.2026, sidene er ikke lest i sin helhet.
- Reglene: `CLAUDE.md` («Engasjement og inntekt»), `docs/engasjement.md`, `docs/handelssteder.md`, `docs/push-plan.md`.

## Status

- 07.12.2026: planen skrevet. Venter på V1–V7 og «kjør på».
- 07.12.2026: endret etter Jonas' svar: avtalene med mottakene (FL3) i stedet for storbestillingen i hjemhavna, lønnsomt og synlig som eget avsnitt, omdømmet og «Fast leverandør» (FL6) i stedet for sjøhuset, vimpelen, hjemhavna og kosmetikken (FL8, gamle V6 og V7) ut. V5–V7 er nye.
- 07.12.2026: FL4b (kvotene i laget) og V8 lagt til som forslag etter Jonas' spørsmål om kvotene.
- 07.12.2026: Jonas: «Greit, da prøver vi med A først. Kjør på.» Stegene 197–205 lagt i køen, FL1 startet (steg 198). Fanen «Lag» på topplista er flyttet fra FL1 til FL4, der den har noe å vise.
- 07.12.2026: **FL1 bygd** (steg 198, grenen `ccr-c34167f7-n3rigm`, PR til Jonas: migreringen er `hoy`). `supabase/migrations/20261207200000_lag2.sql`, `ui/10x-lag.js` (`LAG2`), appen `lag` først i «Verden», AIS-kortet, Venner, pubens langbord, Sesong-kortet, fanen «Fiskarlag» i admin. Dokumentert i `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2»). Avvik fra planen: `lag2_of` (lagene til de båtene spillet spør om) i stedet for `lag2_world` (alle), for å spare kall; `lag2_invite`, `lag2_decline`, `lag2_kick` og `lag2_set` kom til. Laget i puben (havnelaget) står som før til FL4, med inngangen til appen over. Tester: `sqltest` (seks sjekker), `lag2test` (22 sjekker, begge formater). Den uavhengige kontrollen fant tretten ting; det som ble rettet, står i systemdokumentet. Steder nektes nå på serveren (`lag2_place`, 471 navn fra `tools/lag/steder.py`).
- 07.12.2026: PR #407 åpnet for FL1 etter Jonas' svar. V2 («Fritekst på opp til 420 tegn. Trenger ikke moderering.») og V6 (A) besvart og skrevet inn.
- 07.12.2026: PR #407 flettet av økta etter Jonas' «Flett selv, og kjør på med neste steg når du er klar. La oss jobbe oss gjennom hele dette prosjektet.» Migreringen gikk av seg selv på testprosjektet.
- 07.12.2026: **FL3 bygd** (steg 200). `supabase/migrations/20261207230000_lag2_avtale.sql`, `core/09r-lag.js`, fanen «Avtaler» i `ui/10x-lag.js`, linjene på leveringssiden, Kystposten (`avt`), admin. Avvik fra planen, med grunnen: størrelsene er 3, 10 og 30 tonn (ikke 10, 30 og 80) etter målingen av landingene; mottaket tilbyr artene det tar imot mest av (de tre største), ikke fem; kartet har ikke noe kort for et mottak, så ukas leverandør står på leveringssiden og i appen; Dokumentert i `docs/systemer/skyen-og-felles-verden.md`.
- 07.12.2026: **FL3 etter den uavhengige kontrollen** (samme steg). Rettet: tillegget hentes i to steg, så et svar som blir borte, verken taper eller dobler det; sjekken av kronene kjenner tillegget; tilbudene er de tre største artene (lista ble ikke ordnet), i sesong hele uka, med riktig krabbe; fyllingen teller kiloene topplistene teller. Valg økta tok, som kan snus med ett tall hver: tillegget gis bare for kiloene som fylte avtalen (ellers ville en liten avtale gitt prosenten på alt et stort lag leverte); minst tre må ha levert sin del, 5 % av avtalen og høyst 500 kg (ellers fyller én alene med to som leverer ett kilo); tillegget har ingen frist og følger spilleren ut av laget (ingen straff for fravær).
- 07.12.2026: **PR #410 (FL3) flettet** av økta. Jonas, spurt med spørsmålsverktøyet: «Flett selv, alle stegene» (fiskarlag-PR-ene flettes av økta når testene og kontrollen holder; produksjonen endres fortsatt bare av et slipp), og for lagets kanal (V2): «Behold det automatiske vernet».
- 07.12.2026: **FL4 bygd** (steg 201). `supabase/migrations/20261207235000_lag2_uke.sql`, `LAG_UKE` i `core/09r-lag.js`, kortet «Lagets uke», poengene på «Medlemmer» og fanen «Topplista» i `ui/10x-lag.js`, lagets plass i AIS-kortet, linja på søndagskortet, Kystposten (`lagu`), admin. Målt først: i egne lasterom leverer spillerne 1,0 / 1,4 / 5,7 i uka (kvartilene), så planens fem lasterom og trinnene 300, 800 og 1 500 står. Valg økta tok: premien er 0,25, 0,5 og 1 time av båtens kurve, i takt med medlemmets egne poeng (ellers ville ett lasterom gitt samme premie som fem); lasterommet er rederiets største båt (landingene har ikke båttypen); uka står på «Laget», ikke i egen fane. Lagets rekorder er flyttet til FL5: rekordene ligger bare i spillerens egen lagring, og trenger en egen vei til serveren.
- 07.12.2026: **FL4 etter den uavhengige kontrollen** (seks punkter, femten funn). Rettet: tellingen av alle lag er én spørring, og de som leser, venter ikke på oppgjøret; lasterommet låses for uka, så en større båt kjøpt midt i uka ikke senker poengene; lag med like poeng deler plass overalt; en spiller uten lag har hele topplista med valgene; en merket konto synes ikke på medlemslista; kortet viser det låste resultatet fra søndag kl. 20; «ukas fiskarlag» har alltid en plass i Kystposten; uker ingen spurte i, lukkes også; `sqltest` viser at kronesjekken kjenner premien. Står som det er, med grunnen i systemdokumentet: serveren kjenner ikke verftets utvidelse av lasterommet; oppgjøret går i et spillerkall til det må flyttes til en planlagt jobb.
- 07.12.2026: **FL2 bygd** (steg 199). `supabase/migrations/20261208000000_lag2_kanal.sql` (egen tabell `lag2_chat`, 420 tegn, pubens filter, melding og blokkering, dagens beskjed), fanen «Kanal» i `ui/10x-lag.js`, ulest-tallet på appen, lagets ring i kartet (`ui/03-map.js`), de meldte linjene i admin. Kuttet til det «Ferdig når» krever: fangstmerkene og slepropet er flyttet til FL7, og medlemmer med lukket spill i kartet venter på Jonas sammen med personvernteksten (`docs/spill-dette/199.md` har forslaget til avsnittet).
- 07.12.2026: **FL2 etter den uavhengige kontrollen** (fem punkter holdt, tolv funn). Rettet: dagens beskjed kan meldes og skriveren blokkeres; et nytt medlem leser bare linjene fra hun ble med (et åpent lag kunne ellers leses ei uke bakover av hvem som helst); linjene slettes av en daglig jobb også når ingen skriver; en side ingen ser på, henter og leser ingenting; lesingen regner per skriver og er målt (6 ms); kanalen følger laget; blokkering tar to trykk og kan oppheves i kanalen; fanen åpner ved nyeste linje; ringen i kartet har lys kant på den mørke plotteren; admin viser riktig status og tallene planen leser. Står: skriveren kan ikke ta bort sin egen linje.
- 07.12.2026: **FL4b del A bygd** (steg 202, tre deler: `docs/planer/start/202.md`). Kortet «Torskekvoten er full» har knappen «Lagets avtaler på andre arter», som åpner «Avtaler» med torsken satt til side; ingenting i lagringen røres. Del B (kvotesamarbeid etter § 31 og lagets samlede kvoter) og del C (hjemler til laget først) står igjen: § 31 for 2026 leses ordrett først.
- 07.12.2026: **FL4b del C bygd** (steg 202, grenen `ccr-202c-laget-forst`). En hjemmel kan legges ut til selgerens lag i et døgn før den går ut til alle; usynligheten ligger på serveren (`km_lag_sees` i `20261208020000_lag2_hjemmel.sql`), og `km_put2` står ved siden av `km_put`. Økta valgte: døgnet kommer i tillegg til tiden selgeren velger, bare hjemler, og laget er det selgeren var i da hun la ut (alle tre kan gjøres om i `km_put2`). Den uavhengige kontrollen: punkt 7 holder; den fant at patchnotatet manglet og at de engelske tekstene sa «lag» der appen sier «club» (rettet). Lagets samlede kvoter er ikke bygd: de deler medlemmenes kvotetall med laget, og Jonas svarte «Vent» (til personvernteksten om fiskarlag er avklart). Flettet med PR #428 etter hans «Flett selv».
- 07.12.2026: **FL5 bygd** (steg 203). Plan og valg i `fiskarlag-2-liga.md` (L1–L4, Jonas: A på alle). `20261208030000_lag2_liga.sql`, `20261208040000_lag2_liga_ev.sql`, `20261208050000_lag2_rec.sql`, `LAG_LIGA` og `lagRecCap` i `core/09r-lag.js`, fanen «Liga», divisjonen ved lagets navn, kortet «Lagets rekorder» og sesongtavla for lag i `ui/10x-lag.js`, Kystposten (`ligs`), admin. Første sesong (12) går fra uke 48 og lukkes søndag 03.01.2027 kl. 20.
- 08.12.2026: **FL7 bygd** (steg 205, grenen `ccr-5e1ba2f4-pusvyd-205`, PR til Jonas: `hoy`). Jonas' valg: «Det dobbelte» (200 kg is, 20 kg agn, bøting for 600 kr, tak 4 000 kr per døgn), «Bare eget lager», «Bare ukas trinn». `supabase/migrations/20261208070000_lag2_help.sql`, `LAG_HELP` i `core/09r-lag.js`, kortet «Be laget» i `ui/10x-lag.js`, merket «Hjelpsom», delte merker og slepropet til det nye laget, admin-kortet. Detaljene: `fiskarlag-2-be-laget.md` og systemdokumentet.
