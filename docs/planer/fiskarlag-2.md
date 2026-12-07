# Fiskarlag 2: den sosiale planen (plan 07.12.2026)

Status: **plan, ingenting bygd. Venter på valgene V1–V7 og «kjør på».**

## Hva Jonas ba om

- 07.12.2026: «Vi skal jobbe med det sosiale aspektet av spillet og guild-mechanics som vil gjøre spillet til en sosial arena. Jeg tenker Fiskarlag er veien å gå.»
- 07.12.2026: «la oss sette opp den ultimate sosiale planen for hvordan vi kan bruke hva vi har lært av hvordan andre spill løser guild-mechanics til å gjøre "det store blå" og fiskarlag til noe spillerne kommer til å elske! Husk at det kan bli et viktig element av spillet og at det må være synlig og enkelt å starte, feks med en egen app i telefonen på spillet.»
- Fra før (30.10.2026, `oppdrag-2.md`): «Ja, dette med fiskarlag må vi satse fullt ut på. Det kan vi et av de viktigste sosiale elementene i spillet.»

## Hva som finnes i dag

- **Fiskarlaget per havn** (F1–F3 i `oppdrag-2.md`, bygd 31.10.2026; `ui/09c-pubsoc.js`: `PUBSOC.lagCard`, `lagHit`, `LAG_LINES`, `lagBoardHtml`, `lagPost`, `lagMine`, `lagWeek`). Serveren: `lag_members`, `lag_join(port, w)`, `lag_get(w, x, y)` (`20261009120000_pub.sql`, `20261030140000_lag_goal.sql`), `lag_posts`, `lag_post`, `lag_board` (`20261030160000_lag_board.sql`). Laget er havnas id, uten navn. Innmelding bare i puben. Ukemålet er 1 500 kg per medlem som har levert, premien 3 000 kr. Tavla har faste lapper.
- **Bygdekampen** (`bygde_top(w)`, `bygdeCard` i `ui/06d-season-folk.js`): mottak mot mottak per landsdel.
- **Venner** (`ui/10k-friends.js`, `friends_get`), **delte fangstmerker** (`ui/10l-share.js`, `mark_share` med `scope 'l'` for laget), **tuting og faste hilsener** (`ui/10n-hail.js`), **slep mellom spillere** (`ui/10o-ptow.js`).
- **Pubpraten** (Puben 2 P2, `20261203100000_pub_chat.sql`, `pub_chat_get` i `ui/09c-pubsoc.js`): fritekst med filter (`chat_words`, lenker, telefonnumre, andre apper), rapportering, blokkering og demping. Koden ligger i arbeidsgrenen; tabellene finnes ikke i produksjonen (sjekket 07.12.2026).
- **Topplista** (`top_list` med `kr`, `kg`, `tot`, `tkg`, `fs`; `ui/phone/09-vaer-post-salg-redning.js`), **flagg og rederiflagg på andres båter** (TP1, `flagOf` i `ui/10j-paint.js`, de seks nærmeste innen 250 m), **juksesjekken** (`cheat_out_*`) som alt holder merkede kontoer ute av lagets mål.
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
| Navn og merke som vises overalt | WoW | Navn og vimpel i AIS-kortet, på båten, på topplista og på kaia (FL1) |
| Ranger, og en leder som kan byttes når han er borte | WoW | Formann, styre, medlem; formannen byttes automatisk etter 14 døgn borte (FL1) |
| Egen kanal og dagens beskjed | WoW, FFXIV | Lagets kanal i appen (FL2) |
| Felles mål med trinn, hver for seg | Clash of Clans, Hay Day | Lagets uke (FL3) |
| Tak per medlem, så laget trenger bredde | Destiny 2 | Høyst 100 poeng per medlem per uke (FL3) |
| Minimum for å hente lagets premie | Clash of Clans | 20 poeng selv (FL3) |
| Be om og gi små ting med dagstak | Clash of Clans | «Be laget» (FL4) |
| Liga mellom lag på samme nivå | Clash of Clans, Hay Day | Lagligaen, de ti beste teller (FL5) |
| Noe felles som varer | WoW, Guild Wars 2 | Sjøhuset (FL6) |
| Lag tilbys rett etter opplæringen | mobilspill | Forslag rett etter registreringen (FL1), fadder og verving (FL7) |

Det vi lar ligge, og hvorfor:

- **Raid på fast tid:** gir plikt og utbrenthet, og bryter «sosialt er additivt».
- **Fordeler som vokser med antall medlemmer:** WoW tok dem ut i 2014 fordi de straffet små lag.
- **Gaver til hele laget når én kjøper for ekte penger:** viser hvem som kjøper spillfordeler, mot regelen om at haill aldri synes.
- **Territorium som kan tapes:** bryter «aldri tap av det spilleren eier».

## Slik blir det for spilleren

- **Nå (30–90 sekunder):** se hvem i laget som er på sjøen, svare i kanalen, gi is eller agn til en som ber, se stolpen for uka flytte seg etter egen levering.
- **I dag:** fylle sine poeng, levere på storbestillingen, hjelpe en lærling.
- **Denne uka:** nå trinn 3 sammen, klatre i ligaen, bygge neste nivå på sjøhuset.

## Fasene

Hver fase er én økt. Alle har en migrering og er `hoy` i `tools/ci/risiko.py`: de blir ferdig testede PR-er til Jonas. Migreringene er bare tillegg («ok» i `tools/ci/migsjekk.py`). `lag_join`, `lag_get`, `lag_post`, `lag_board`, `mark_share`, `pos_put` og `pos_world` endres ikke; alt nytt heter `lag2_*`.

### FL1: laget og appen

- **Bygger:**
  - Serveren: `lag2` (navn, vimpel, hjemhavn, åpent/søknad/lukket, språk), `lag2_members` (rang), `lag2_req` (søknader og invitasjoner), og funksjonene `lag2_create`, `lag2_find`, `lag2_join`, `lag2_answer`, `lag2_leave`, `lag2_rank`, `lag2_get`, `lag2_world` (hvem som er i hvilket lag, for kartet).
  - Appen **Fiskarlag** (`lag`) på telefonen, først i gruppa «Verden», synlig for alle registrerte. Uten lag: «Finn et lag» (åpne lag nær hjemhavna, med aktive medlemmer og språk, ett trykk for å bli med) og «Stift et lag» (navn, vimpel, hjemhavn: tre trykk, gratis). Med lag: Laget, Medlemmer, og plass til fanene som kommer.
  - Vimpelen: tre former, to farger og ett av rundt 24 tegn. Ingen opplasting.
  - Rangene formann, styre (inntil tre) og medlem. Formannen byttes automatisk til den i styret som har vært lengst med, når han har vært borte i 14 ekte døgn.
  - Inntil 30 medlemmer. En som har vært borte i 30 døgn, står «på land» og teller ikke mot taket; plassen er hennes når hun kommer tilbake. Ingen kastes ut automatisk.
  - Synligheten: forslag om lag rett etter registreringen, lagets navn og vimpel i AIS-kortet med «Søk om plass» og «Inviter til laget», «Inviter til laget» i Venner, fanen «Lag» på topplista (tom til FL3), og pubens langbord og Sesong-kortet åpner appen.
  - De 189 som er i et havnelag i dag: ingen flyttes. De får ett kort («Fiskarlaget er nytt») med lagene som har hjemhavn der de var medlem, og merket for uker med levering (`lagw`) teller videre.
- **Filer:** ny migrering, ny `ui/10x-lag.js` (`LAG2`), ny del `ui/phone/15-lag.js`, `ui/phone/00-shell.js`, `ui/07c-handbook.js`, `ui/10h-world.js` (AIS-kortet), `ui/10k-friends.js`, `ui/09c-pubsoc.js` (langbordet), `ui/06d-season-folk.js`, malen, `tools/server/` (admin: lagene, gi nytt navn).
- **Tester:** ny `tests/lag2test.py` (LITE, falsk database som `lagtest`, begge formater), `sqltest` for funksjonene, `friendtest`, `pubtest`.
- **Måles:** `lag2_create`, `lag2_join`, `lag2_leave`; ny rute i admin: andelen registrerte i et lag, lag med fem eller flere aktive, og tilbake dag 7 og 30 for medlemmer mot resten.
- **Ferdig når:**
  1. En registrert spiller stifter et lag på tre trykk og en annen blir med på ett, i begge formater.
  2. Lagets navn og vimpel står i AIS-kortet hos en tredje spiller.
  3. En formann som har vært borte i 14 døgn, er byttet, og `sqltest` viser det.
  4. Et navn som er en ekte organisasjon eller på filterlista, blir nektet (V3).
  5. En gammel klient som kaller `lag_join` og `lag_get`, får samme svar som før.

### FL2: kanalen og laget i kartet

- **Krever** at pubpratens tabeller er i produksjonen (Puben 2 P2 sluppet).
- **Bygger:**
  - Lagets kanal i appen: fritekst på inntil 140 tegn med pubpratens filter, rapportering, blokkering og demping (`lag2_chat_send`, `lag2_chat_get` på `chat_lines` med rommet `lag-<id>`, bare for medlemmer). De siste sju døgnene kan leses. De faste linjene (`LAG_LINES`) blir hurtigknapper.
  - Dagens beskjed fra formannen eller styret, øverst i appen.
  - Tall for ulest på appens flis. Ingen push (se «Planen gjør ikke»).
  - Kartet: lagets båter i lagets farge med vimpelen, og en som har lukket spillet, står der båten sist lå (som venner). «Hvem er på sjøen» i appen.
  - Delte fangstmerker til laget går til det nye laget (`lag2_mark_share`), og et rop om slep fra et medlem merkes «Fra laget» i kartet og kanalen.
- **Filer:** ny migrering, `ui/10x-lag.js`, `ui/phone/15-lag.js`, `ui/03-map.js` eller `ui/03a-chart.js` (båtene), `ui/10l-share.js`, `ui/10o-ptow.js`, `src/legal/personvern.html` (ett avsnitt), admin («Pubpraten» får lagkanalene).
- **Tester:** `lag2test`, `sqltest` (filteret, bare medlemmer leser), `sharetest`, `ptowtest`.
- **Måles:** `lag2_chat` (antall linjer, ikke innholdet), andelen lag med prat siste døgn, rapporter per 1 000 linjer.
- **Ferdig når:**
  1. To medlemmer ser hverandres linjer innen 15 sekunder, og en som ikke er medlem, får ingenting.
  2. En linje med lenke, telefonnummer eller et ord på lista blir nektet, som i puben.
  3. To rapporter fra to kontoer skjuler linja for alle.
  4. Lagets båter står i lagets farge i kartet, i begge formater.

### FL3: lagets uke

- **Bygger:**
  - **Uka** er en ekte uke, mandag 06:00 til søndag 20:00 norsk tid (V4).
  - **Ukepoeng:** bidraget måles mot båtens eget lasterom, så en sjark og en tråler kan gi like mye. 1 poeng per 1 % av «ukeslasten» (fem fulle lasterom, startverdi), høyst 100 poeng per medlem per uke. Regelen står ett sted (`lagPoeng` i ny `core/09r-lag.js`) og regnes på serveren fra `landings`.
  - **Tre trinn:** 300, 800 og 1 500 poeng for laget (startverdier). Alles poeng teller, så ingen trekker ned. Et lag med tre aktive når trinn 1.
  - **Premien** per trinn til hvert medlem som har minst 20 poeng selv: kroner etter båtens egen kurve (balanseregelen i `oppdrag-og-kystposten.md`), et drypp fra kysten på trinn 2, og byggepoeng til sjøhuset på trinn 3. Den flate premien på 3 000 kr går ut for nye klienter.
  - **Storbestillingen:** mottaket i lagets hjemhavn bestiller hver uke én art i sesong som medlemmenes redskap kan ta, i en mengde etter lagets størrelse, levert dit før søndag kveld. De som leverte, deler en premie etter andelen sin, og Kystposten skriver om laget med navn. Mislykkes den, skjer ingenting.
  - Fanen «Uka» i appen: stolpen med trinnene, hvert medlems poeng, storbestillingen. Fanen «Lag» på topplista fylles.
- **Filer:** ny migrering (`lag2_week`, `lag2_order`), ny `core/09r-lag.js`, `core/09h-press.js` (saken), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `ui/phone/09-vaer-post-salg-redning.js`, `ui/05i-ukas.js` (lagets linje på søndagskortet).
- **Tester:** ny `tests/unit/lag.test.mjs` (poengregelen, taket, trinnene), `lag2test`, `sqltest`, `posttest`.
- **Måles:** `lag2_trinn` (lag per trinn per uke), andelen medlemmer over 20 poeng, storbestillinger fylt. Trinnene justeres etter to uker.
- **Ferdig når:**
  1. En sjark og en havgående båt som begge leverer ett fullt lasterom, får like mange poeng (enhetstest).
  2. Et medlem over 100 poeng gir laget 100, og et medlem som ikke har levert, endrer ingenting.
  3. Premien betales én gang per trinn, bare til medlemmer med 20 poeng.
  4. Merkede kontoer teller ikke i lagets sum (`cheat_out_*`), og haill vises ingen steder.
  5. Storbestillingen velger aldri en art utenfor sesong eller som ingen i laget har redskap til (enhetstest).

### FL4: «Be laget»

- **Bygger:**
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

### FL5: lagligaen

- **Bygger:**
  - Sesonger på fire ekte uker. Lagets ligapoeng en uke er summen av de ti medlemmene med flest ukepoeng (høyst 1 000), så et lag på tolv kan måle seg med et på tretti, og ingen trekker ned ved å være borte.
  - Divisjoner på 20 lag. De tre beste rykker opp og de tre siste ned; ingenting annet går tapt.
  - Premier: en sesongstripe på lagets vimpel (varig), plass på troféhylla for de tre beste, sak i Kystposten, og vinnerlagets vimpel på kaia i hjemhavna hele neste sesong.
  - Fanen «Liga» i appen, og sesonghendelsene (Lofotfisket og de andre) får en tavle for lag.
- **Filer:** ny migrering (`lag2_liga`), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `core/09h-press.js`, `core/09c-seasons.js`, `view3d/` (vimpelen på kaia).
- **Tester:** `lag.test.mjs` (de ti beste, opprykk), `lag2test`, `sqltest`, `posttest`; vimpelen på kaia i `GAME3D_MIN` med ett bilde.
- **Måles:** lag per divisjon, andelen lag som leverer alle fire ukene, tilbake dag 30 for medlemmer i liga mot resten.
- **Ferdig når:**
  1. Et lag med 12 og et med 30 medlemmer der de ti beste er like, får samme poeng.
  2. Sesongen lukkes på serveren én gang, med opprykk og nedrykk, også når ingen klient er åpen.
  3. Vinnerens vimpel henger på kaia i hjemhavna, sett i 3D på tre steder (sør, midt, nord).

### FL6: sjøhuset

- **Bygger:**
  - Lagets hus i hjemhavna med fem nivåer, bygd av byggepoeng (alle ukepoeng, trinn 3 og ligaen) og frivillige innskudd i spillkroner med et dagstak per medlem.
  - Siden «Sjøhuset» i appen: huset som vokser, rekordveggen (lagets største fisk per art, fra `recCatch`), troféhylla og sesongstripene.
  - I 3D: lagenes vimpler på en rekke stenger på kaia i hjemhavna, høyst seks, ordnet etter ligaen (V6).
  - Små felles fordeler per nivå, som ikke kan kjøpes og ikke vokser med antall medlemmer (V5): delte méd står to spilldøgn, «Be laget» tar fem givere, og hvile i sjøhuset som på rorbua. Sjøhuset selger ingenting (`docs/handelssteder.md`).
- **Filer:** ny migrering (`lag2_hus`), `ui/10x-lag.js`, `ui/phone/15-lag.js`, `view3d/` (stengene), `core/09r-lag.js`; bildene av huset med `generate_game_asset` (ett per nivå).
- **Tester:** `lag2test`, `lag.test.mjs` (nivåene), ett bilde av kaia; bildetakten på en vanlig telefon måles av Jonas (`docs/spill-dette/`).
- **Måles:** `lag2_hus` (nivå per lag), innskudd per uke.
- **Ferdig når:**
  1. Byggepoeng fra en uke løfter huset til riktig nivå, likt for alle medlemmene.
  2. Fordelen på hvert nivå virker for et lag på 3 og et på 30 på samme måte.
  3. Seks stenger på kaia koster ikke målbar bildetakt i `GAME3D_MIN`.

### FL7: fadder og verving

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

### FL8: lagets kosmetikk for ekte penger

- Vimpeldesign og lagets stripe på skroget, som ett medlem kan kjøpe til hele laget, med navnet til den som spanderte (V7). Ingen spillfordel. Bygges først når tallene fra FL1–FL5 er lest. Ekte penger: egen PR til Jonas, og prisen settes av ham.

## Valgene

**V1. Hvem eier laget?**
- **A (anbefalt):** spillerne stifter lag med hjemhavn; havna beholder bygdekampen. *189 medlemmer på 94 havnelag viser at ett lag per havn blir for smått.*
- B: ett lag per havn som i dag, slått sammen til større områder.
- C: begge deler.

**V2. Fritekst i lagets kanal?**
- **A (anbefalt):** ja, med pubpratens vern. *Uten prat blir det ikke en sosial arena.* Krever at Puben 2 P2 slippes først.
- B: bare faste linjer.

**V3. Lagets navn.**
- **A (anbefalt):** fritt navn gjennom navnefilteret, vist som «Fiskarlaget Nordavind». Navn på ekte organisasjoner og stedsnavn pluss «Fiskarlag» blir nektet. *Norges Fiskarlag har rundt 100 lokallag, og lagene heter som «Finnmark Fiskarlag» og «Sunnmøre Fiskarlag» (kildene nederst).*
- B: navnet settes sammen av to ordlister, uten moderering.
- C: fritt navn med bare det vanlige filteret.

**V4. Rytmen.**
- **A (anbefalt):** ekte uker, og sesonger på fire. *Folk samles etter sin egen uke, som i kappløpet.*
- B: spilluka på 28 ekte timer.

**V5. Hva gir laget utover status?**
- A: bare status og kosmetikk.
- **B (anbefalt):** også små felles fordeler fra sjøhuset, som ikke kan kjøpes og ikke vokser med antall medlemmer. *Kosmetikk er 0,2 % av salget, så status alene motiverer trolig for lite.*

**V6. Sjøhuset.**
- **A (anbefalt):** en side i appen og vimpler på kaia i 3D nå; et eget bygg i 3D først etter måling på telefon. *Inntil 200 lag kan ikke få hvert sitt bygg innenfor reglene for plassering og bildetakt.*
- B: ett felles bygg per havn i 3D fra starten, med lagenes vimpler.

**V7. Kosmetikk et medlem kjøper til hele laget (FL8).**
- **A (anbefalt):** ja, til slutt, med navnet til den som spanderte. *Kosmetikk skal synes, og å spandere på laget er et kjøp de andre ser.*
- B: nei, lagets utseende er alltid gratis.

Valg økta har tatt selv, som kan snus: 30 medlemmer, formannen byttes etter 14 døgn, opprykk og nedrykk i ligaen, ingen flytting av dagens medlemmer.

## Antatt eller usikkert

- **Poengregelen:** «ukeslasten» på fem fulle lasterom er ikke målt. Serveren kjenner i dag ikke lasterommet per båttype; FL3 må gi den det (en liten tabell skrevet av bygget fra `VESSELS`). Om leveringene fra mannskapet mens spillet er lukket skal telle fullt, er ikke avgjort; planen teller dem fullt.
- **Trinnene** (300, 800, 1 500) og tallene i «Be laget» er startverdier. De leses av etter to uker.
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
- Et eget 3D-bygg per lag.
- Abonnementet (`abonnement.md`): laget er gratis å stifte og være med i.
- Endringer i bygdekampen, venner og puben utover inngangene til appen.

## Kilder

- Navn og oppbygning: [Store norske leksikon, Norges Fiskarlag](https://snl.no/Norges_Fiskarlag); [Norges Fiskarlag, engelsk side](https://fiskarlaget.no/english/); [Lokalhistoriewiki, Finnmark Fiskarlag](https://lokalhistoriewiki.no/wiki/Finnmark_Fiskarlag); [Lokalhistoriewiki, Sunnmøre Fiskarlag](https://lokalhistoriewiki.no/wiki/Sunnm%C3%B8re_Fiskarlag). Søketreff 07.12.2026, sidene er ikke lest i sin helhet.
- Reglene: `CLAUDE.md` («Engasjement og inntekt»), `docs/engasjement.md`, `docs/handelssteder.md`, `docs/push-plan.md`.

## Status

- 07.12.2026: planen skrevet. Venter på V1–V7 og «kjør på».
