# Snurrevad på kystbåtene (plan 22.12.2026)

Status: **S1 (steg 278) og S2 (steg 279) er bygd, men ingen spiller merker dem ennå.** Valgene ble tatt 22.12.2026 (Jonas: «A på alle fire»), og båtene er **avgjort på nytt 23.12.2026**: ingen av dagens båter får snurrevad, bare to nye båter bygd for det, på 10,99 og 14,99 m (V1 og V2 under). Begge båtene er bygd og ligger låst i spillet (steg 285a og 285b, 24.12.2026, PR #985; `docs/skipsmodeller/snurrevad15-grunnlag.md` og `snurrevad11-grunnlag.md`). Neste er S3 (steg 280).

## Hva det ble bedt om

Jonas 22.12.2026: «Finn ut om alle kommersielle fiskemetoder som brukes i norge i dag. Se deretter hva vi har i spillet i dag og hva som eventuelt mangler.» Kartleggingen viste at snurrevaden er det største spilleren mangler på kysten, og Jonas svarte: «Planlegg snurrevad».

Spillerne har spurt etter en snurrevadbåt i fire tilbakemeldinger (#1565, 1553, 895 og 831, lest av økta bak steg 272, `docs/planer/nye-bater.md` i PR #932). Den økta lot båten ligge fordi redskapet ikke finnes.

**Hva snurrevad er:** en stor, lett not med en sekk bakerst og et langt tau på hver side. Båten legger tauene og nota i en ring på bunnen, og vinsjer så begge tauene inn. Tauene skremmer fisken sammen foran nota. Ett kast tar rundt halvannen time, og nota er om bord igjen etterpå. Den står altså ikke igjen i sjøen som garn og line.

**Avgrensningen:** de to nye snurrevadbåtene under 28 m. Snurrevad på kystnotbåten på 38 m er H6 i `havsteget.md` og venter på trålen. Den kan bruke det som bygges her.

## Hva virkeligheten sier

### Sluttsedlene 2025 (Fiskeridirektoratet, NLOD, redskapskode 61, norske fartøy)

Under 28 m: 42 700 tonn og 1,49 milliarder kroner på 273 båter. Finnmark har 43 % av all snurrevadfangst, Nordland 28, Troms 19, Møre og Romsdal 7 og Rogaland 2 (alle lengder).

Per leveringsdag, median (leveringer over 50 kg):

| Lengde | Snurrevad | Garn | Line | Juksa | Folk om bord med snurrevad |
|---|---|---|---|---|---|
| Under 11 m | 600 kg, 17 000 kr | 520 kg, 16 000 kr | 870 kg, 27 000 kr | 420 kg, 12 000 kr | 2 |
| 11–15 m | **3 470 kg, 97 000 kr** | 1 570 kg, 47 000 kr | 2 920 kg, 83 000 kr | 1 100 kg, 30 000 kr | 3 |
| 15–21 m | **7 110 kg, 189 000 kr** | 3 800 kg, 104 000 kr | 3 740 kg, 128 000 kr | (29 dager) | 4 |
| 21–28 m | **14 080 kg, 427 000 kr** | 7 080 kg, 263 000 kr | (12 dager) | | 5 |

- **Snurrevaden er et redskap for de større kystbåtene.** Under 11 m er den omtrent som garn. Fra 11 m gir den rundt det dobbelte av garn per leveringsdag.
- **Artene:** 11–15 m: torsk 64 %, hyse 20, sei 9, rødspette 3,5. 15–21 m: torsk 50, hyse 27, sei 20. Under 11 m er 16 % rødspette.
- **Sesongen (11–15 m, median per dag):** best i mars og april (6 600 og 6 100 kg), svakest i desember (1 800).

### Fangstdagbøkene 2025 og 2026 (ERS, 15 m og over)

24 100 kast under 28 m er lest. Mindre båter sender ikke disse meldingene, så under 15 m finnes bare sedlene.

| | 15–21 m (10 253 kast, 42 båter) | 21–28 m (13 862 kast, 62 båter) |
|---|---|---|
| Kilo per kast: kvartil, median, kvartil, 90 % | 610, **1 300**, 2 610, 5 190 | 550, **1 310**, 3 010, 6 470 |
| Minutter per kast: kvartil, median, kvartil | 75, **95**, 115 | 83, **107**, 129 |
| Kast per døgn: median og 90 % | 3 og 5 | 3 og 6 |
| Kilo per døgn, median | 4 500 | 5 830 |
| Meldt bomkast, og hull i sekken | 1,3 % og 0,2 % | 2,6 % og 0,7 % |

Fangsten per kast svinger mye: hvert tiende kast er fire ganger medianen eller mer. Det er redskapets egenart, og det skal kjennes i spillet.

### Reglene (lest på Lovdata og fiskeridir.no 22.12.2026)

Høstingsforskriften er FOR-2021-12-23-3910. Kvotereguleringen er J-209-2026. Lofotfisket er FOR-2025-12-19-2914.

| Regel | Hva den sier | Hvem i spillet |
|---|---|---|
| Høstingsforskriften § 32 | Snurrevad er forbudt innenfor fjordlinjene. **Unntak d: under 11 m lang, under 4,5 m bred og lasterom under 20 m³,** med liten not (høyst 90 m telne og omkrets, 880 m tau), når ingen lokal forskrift forbyr det. Under 11 m også flyndre 1.6–31.12 (170 mm) og hyse 1.7–30.9 med artsseparasjon | **Breisjarken er 10,99 × 4,20 m med lasterom på 19 m³ og er akkurat innenfor unntaket.** 15- og 21-meteren må holde seg utenfor linjene |
| § 15 | Innenfor 4 nautiske mil: høyst 123 m telne, 156 m omkrets og 2 000 m tau (9 kveiler). Forbudt å fiske breiflabb, og torsk og hyse skal tas på bunnen | Alle. Mer tau utenfor 4 mil er ikke med i første omgang |
| §§ 4 og 10 | Maskevidde 125 mm nord for 64° N, 120 mm sør for, og 130 mm for torsk innenfor 4 mil nord for 62° N fra 11 m. Kvadratmasker i posen nord for 62° N under 11 m og fra 21 m | Én not med 130 mm kvadratmasker holder alle kravene, så spilleren slipper å velge |
| § 50 a | 1.4–15.6: stengt for 15 m og over innenfor 4 mil fra Kinnarodden til Svartnes. Gjelder alt snurrevadfiske fra 1.1.2026 (FOR-2025-12-22-2946); i 2025 gjaldt den bare hyse (FOR-2025-03-10-413). I 2026 åpnet Fiskeridirektoratet deler av området fra 10. april med sorteringspanel (J-56-, J-60-, J-64- og J-73-2026). Spillet holder hovedregelen: åpningene er vedtak for ett år | 21-meteren |
| J-209-2026 § 32 | 21–27,99 m: ikke torsk, hyse og sei innenfor grunnlinja nord for 62° N, med unntak for hyse og sei i område 00, 06 og 07, og torsk i sesongen | 21-meteren (regelen finnes i spillet for garn og line) |
| J-209-2026 § 32 | Henningsværboksen er stengt 1.1–30.6 for båter over 11 m. Unntakene som kan gis, gjelder ikke snurrevad | 15- og 21-meteren |
| Lofotfisket §§ 2–9 (1.3–14.4) | Egne snurrevadfelt ved Røst, Bakken og på yttersida. Forbudt i linefeltene når de brukes. Felleshavene er åpne for snurrevad bare kl. 10–17. Minst 0,2 mil fra andres redskap (0,5 i 00–03 og 00–04). Høyst fem kveiler på innersida. **Ikke direktefiske etter torsk kl. 20–06** | Alle |
| § 41, og FOR-2025-12-19-2805 | Uer: inntil 10 % av fangsten (under 21 m 30 % fra 1.8). Torsk: høyst 8,5 % i Nordsjøen og 2,5 % i Skagerrak | Alle |
| § 49 | Høyst 15 % torsk, hyse og sei under minstemålet, i antall | Alle |

### Lokale forskrifter som forbyr snurrevad (lest på Lovdata 22.12.2026, alle i kraft)

Unntaket i § 32 d for små båter gjelder ikke der en lokal forskrift forbyr snurrevad. Derfor er forbudene bygd inn, også for breisjarken. Linjene er tegnet mot spillets kystlinje av `tools/rules/lokal.py` (71 områder), og Nordland følger fylkesgrensa fra Kartverket.

| Forskrift | Hvor og når |
|---|---|
| Troms, FOR-1988-11-03-875 §§ 1–3 | Hele året: Stålvikbotn, Ramfjorden, Langfjorden på Arnøya, Kvænangen innenfor straumen, Grunnfarnesbotn, Mefjorden, Lyngenfjorden, Rotsundet, Oksfjorden og Reisafjorden. 1.2–30.4 (men sild, brisling og makrell er lov): elleve til, blant dem Balsfjorden, Torskenfjorden, Ersfjorden på Senja og Kvænangens sidefjorder |
| Finnmark, FOR-1989-10-04-1005 §§ 1–2 | § 1, 1.2–31.5, all snurrevad unntatt etter sild, brisling og makrell: tolv, blant dem indre Altafjorden, Laksefjorden, Kjøllefjorden og Breivikfjorden. § 2, bare etter torsk, 1.2–31.5: 21, blant dem indre Porsangerfjorden, Tanafjorden, indre Varangerfjorden og Repparfjorden, og hele året i Frakkfjorden og Langfjorden i Loppa |
| Nordland, FOR-1989-10-04-999 § 1 | Hele fylket: forbudt kl. 18–08 fra 1.10 til 30.4 |
| Nord-Trøndelag, FOR-1989-10-04-993 § 3, og Verrasundet, FOR-1965-10-05-1 | Borgenfjorden med området utenfor Straumen, og Verrasundet |
| Sør-Trøndelag, FOR-1989-10-04-1004 § 5, og Agdenes, FOR-1975-05-23-14 | Valsfjorden, Bjugnfjorden og Hellfjorden: bare kl. 10–16 (15.2–14.3) og kl. 11–17 (15.3–30.4). Verrafjorden 1.2–15.4 |
| Møre og Romsdal, FOR-1989-10-04-991 §§ 4–5 | Karihavet og Kallandsvågen hele året, Tingvollvågen 1.1–30.4, og Borgundfjorden 1.2–30.4 (men sild, brisling og makrell er lov) |
| Bremanger, FOR-2010-03-09-376 | Sørgulenfjorden, Midtgulenfjorden, Bortnefjorden og Bremangerpollen, hele året |
| Sogn og Fjordane, FOR-1989-10-04-979 § 2 | Torskangerpollen, 1.1–31.5 |

- **Sør for 62° N finnes det ikke noe generelt forbud.** Der er Bremanger, Torskangerpollen, gytefeltene (lag 16, 18 og 19) og Oslofjorden det som stenger. Korallrevene, Raet, Jomfruland og Lindåspollene nevner bare redskap som slepes eller notredskap.
- **Ikke funnet:** noen forskrift som nevner snurrevad i Rogaland, Hordaland eller Agder, noe forbud i Sognefjorden, Hardangerfjorden eller selve Nordfjord, og noe forbud for hele Skagerrak.
- **Nattforbudet i Nordland** er bygd som det står, men bare innenfor grunnlinja, som sikkert er fylkets farvann. I Lofotfisket (1.3–14.4, innenfor områdene i § 1) gjelder årets egen forskrift i stedet, for den har egne klokkeslett (§ 9) som forutsetter at det fiskes ellers i døgnet. **Usikkert:** forbudet ser ikke ut til å følges: 35 % av kastene innenfor grunnlinja i Nordland fra oktober til februar er satt mellom kl. 18 og 08, omtrent som i Troms, som ikke har noe forbud. Forskriften står likevel som i kraft hos Lovdata.
- **Rettet mot kartet:** i Olderfjorden i Kvænangen har forskriften byttet om de to lengdegradene (peilingen i den samme linja stemmer bare når de byttes). Noen linjer ender på en holme og er ført videre til land. Tretten navn er ikke funnet eller skrevet annerledes hos Kartverket, og punktet er da det nærmeste som passer teksten («~» i `lokal.py`).
- **De stengte feltene for torsketrål og snurrevad** (Røstbanken, Nordsnaget, Sotbakken, Tiddlybanken og Spitsbergenbanken, J-193- og J-204-2026, og Smutthullet) er tatt inn i lag 0. De stenges og åpnes gjennom året, og spillet har dem som var stengt da dataene ble hentet. Andre redskap får ingen beskjed om dem. De korte stengningene på 14–21 dager («RTC») er ikke med.
- **§ 50 a** er sjekket mot Fiskeridirektoratets eget kartlag (lag 33): samme datoer, lengde, avstand og grenser.
- **Bare notert, ikke bygd:** noen av de samme forskriftene har regler for garn (Sør-Trøndelag forbyr stående garn i de samme timene). De gjelder ikke snurrevad.

**Tillatelsen:** snurrevad regnes som konvensjonelt redskap, og kystbåtene fisker på de samme kvotene som med garn, line og juksa (J-209-2026; konsesjonsforskriften § 1-1 krever ikke noe eget). Spilleren trenger altså ingen ny tillatelse.

### Hvilke båter som bruker snurrevad (sluttsedlene 2025, regnet 23.12.2026)

Aktive er norske fartøy med minst 20 landingsdager. Med snurrevad er de av dem som landet med redskap 61 minst fem dager. «Lever av det» er over halve fangstverdien fra snurrevad.

| Lengde | Aktive | Med snurrevad | Andel | Lever av det | Byggeår, median (med snurrevad) | Hestekrefter, median |
|---|---:|---:|---:|---:|---:|---:|
| Under 10 m | 871 | 11 | 1 % | 7 | – | – |
| 10–10,67 m | 791 | 15 | 2 % | 8 | 1998 | 175 |
| 10,67–11 m | 213 | 17 | 8 % | 12 | 2012 | 300 |
| 11–14 m | 209 | 9 | 4 % | 5 | 2007 | 320 |
| 14–15 m | 199 | 33 | 17 % | 26 | 2016 | 600 |
| 15–18 m | 15 | 0 | 0 % | 0 | – | – |
| 18–21 m | 52 | 23 | 44 % | 23 | 1995 | 550 |
| 21–28 m | 49 | 24 | 49 % | 18 | 2001 | 1 000 |

- **De fleste som bruker snurrevad, lever av det.** Det er sjelden noe man har ved siden av, og det stemmer med at båten må være bygd eller bygd om for det.
- **14,99 m er den vanligste nye:** 22 av 52 aktive båter på 14–15 m bygd fra 2010 bruker snurrevad, mot 11 av 147 eldre. På 10,67–11 m er det 9 av 130 bygd fra 2010.
- **Verdien under 28 m:** båter under 11 m tar 4 %, 11–15 m 23 %, 15–21 m 26 % og 21–28 m 47 %.
- Sedlene sier ikke hvordan båten er rigget. At dekket må være bygd for det, er sett på spillets egne modeller: breisjarken har motorcasing, garngalge og høy ripe akter, 15-meteren har tett shelterdekk helt til hekken, og 21-meteren har huset akter.

## Hva som finnes i dag

- **Redskapene** (`src/js/core/10-gear.js`): `GEAR` har garn, line og teiner. De settes, står i sjøen (`S.sets`, `SOAK`) og trekkes. `RIGS` sier hva båten er rigget for, og `buyGate` er kjøpslogikken. Et redskap man kaster og tar opp i samme arbeid, finnes ikke.
- **Trålen** (steg 32a, `havsteget-h4-tral.md`) er planlagt, men ikke bygd. Den blir også et aktivt redskap. Jonas har valgt styringen der: «automatisk med valg, og hånda på rattet når man vil» (V6 A, 03.11.2026) og ett trykk i kartet (V2 A, 11.11.2026). Snurrevaden følger det samme.
- **Kartet:** «Sett ut» (`ui/03d-setmode.js`) tegner redskapet ut fra båten, lar det dras og blir rødt med grunnen når det ikke går. Kastet kan bruke det samme.
- **Reglene** (`rulesAt` i `core/03e-rules.js`, `src/data/rules.json`): fjordlinjene, grunnlinja, 4 mil, Henningsværboksen og stengte felt ligger inne. Snurrevad er nevnt i `RU_BOTTOM`, men mangler i `RU_CONV`. Kartlaget for Lofotfisket (lag 1) har alle ti områdene for 2026: fem felleshav, to linefelt og tre snurrevadfelt. Motoren behandler dem likt og gir garn og line beskjeden om klokka 10–17 i alle ti, også i linefeltene og snurrevadfeltene, der regelen er en annen. Det rettes i S1.
- **3D** (`view3d/20-trawl-seine.js`, `drawSeine`): NPC-båtene på havet kaster snurrevad med ringen, tauene og hivingen etter klokka (`havFish` i `core/05d-hav.js`). NPC-båten med nettrommel (`tools/ships/snurrevad.py`) finnes. På kysten driver NPC-snurrevadbåtene bare som juksebåter.
- **Fiskeplassene** (`src/data/felt.json`): 396 av dem er meldt inn med snurrevad som redskap. De ligger ujevnt: innen 40 km er det 50 ved Ålesund, 29 ved Myre, 22 ved Måløy, 21 ved Henningsvær, 10 ved Båtsfjord og 7 ved Egersund, men ingen ved Bodø, Rørvik og Hvaler. Sedlene har snurrevad også uten felt, så feltene kan ikke alene avgjøre hvor det går an å kaste.
- **Bunntypen finnes ikke i spillet.** Bare dybden.
- **Bestanden:** en rute på 2 × 2 km tåler 2 600 kg (`STK.K`). Ett vanlig kast tar halve ruta, og et godt kast tar hele.
- **Sløyinga:** én mann sløyer 300 kg i timen (`DECK.gut`), og bløggekaret er på 450, 800 og 1 200 kg på de tre båtene. Et kast på 1 300 kg holder altså tre mann i arbeid til neste kast er inne.
- **Breisjarken, 15-meteren og 21-meteren lønner seg dårlig i dag** (B1 i `balanse-redskap.md`, netto per spilldøgn med juksa alene): breisjarken 23 600, 15-meteren 10 500 og 21-meteren 25 700 kr. Havsjarken til 1,15 mill. tjener 40 700. Line og garn alene går i null eller minus på 15- og 21-meteren.

## Slik blir det i spillet

1. **Båten og utstyret:** spilleren kjøper en av de to snurrevadbåtene på verftet. Nettrommelen, tautromlene, vinsjen og galgen står fast på dem. Tau og not kjøpes i utstyrsbutikken, og båten rigges for snurrevad under «Om bord», som for garn. Ingen andre båter får kjøpe tau og not.
2. **Kastet:** ved feltet trykker spilleren «Kast» og ser ringen i kartet, i riktig størrelse. Den dras dit den skal. Går det ikke, blir den rød med grunnen: land, for grunt, for bratt, innenfor fjordlinja, for nær andres garn.
3. **Turen rundt:** båten legger ut det første tauet, nota og det andre tauet, tar dem sammen og hiver inn. Med seks spilldøgn i et ekte døgn tar et kast på halvannen spilltime rundt 16 ekte minutter. Det går videre når spillet er lukket.
4. **Sekken:** fangsten er ukjent til sekken kommer opp. Så bløgges og sløyes den mens neste kast går. Er karet fullt, venter neste kast.
5. **Uhellet:** på bratt og ujevn bunn kan nota sette seg fast. Da blir det bomkast, eller hull i sekken som må bøtes.

**Hva den gir spilleren:** nå: velge hvor ringen skal ligge, og se hva sekken har. I dag: tre til fem kast, og et mannskap som må rekke å sløye. Denne uka: finne kastefeltene som passer sesongen, og tjene inn utstyret.

**Hver båt får sin egen rolle:** 10,99-meteren er innsteget og den eneste som kan kaste i fjordene, med liten not. 14,99-meteren kaster langs kysten, helt inn til fjordlinja, og tar de store fangstene.

## Valgene

**Besvart 22.12.2026 (Jonas): «A på alle fire».** V3 (rødspetta er siste fase) og V4 (styrken settes så båtene blir et steg opp fra havsjarken) står.

**V1 og V2 er avgjort på nytt 23.12.2026.** Jonas: «ikke alle båter skal kunne holde på med snurrevad, for det må de jo nesten være bygget for», og så: «Hvilke båter som har mulighet til å bruke snurrevad må vi ta en avgjørelse på i henhold til hva som er realistisk. Jeg skal også lage egne båt-modeller som er laget for formålet». Med andelene per lengde foran seg valgte han:

- **Hvilke av dagens båter:** «Ingen, bare dine nye».
- **Størrelsene:** «Jeg vil ha 2 ulike størrelser», og så «10,99 og 14,99 m». Den lille får kaste i fjordene når hun er under 4,5 m bred og har lasterom under 20 m³. Den store er den vanligste nye. Da han valgte, sa økta at nye båter på 14,99 m er rundt 8 m brede. Det var hentet fra fire verftsnyheter og er feil for de fleste: i fartøyregisteret er de som lever av snurrevad og er bygd fra 2010, 6,55 m brede (median av 17). Han er fortalt det etterpå.
- **Nettrommel, tautromler og galge:** «Ja, fast på båten». Han modellerer dem inn, og spilleren kjøper bare tau og not.

Det gjør at båtene må komme før kjøpet (S3), ikke etter S6. Breisjarken, 15-meteren og 21-meteren får altså ikke hjelp av snurrevaden. At de lønner seg dårlig, må løses i balanseplanen. Kystnotbåten på 38 m (H6 i `havsteget.md`) er ikke med i dette valget; hun er låst, og avgjøres når H6 kommer.

**V1 Hvilke båter får snurrevad?** (som spurt 22.12.2026; erstattet av valget over)
- **A (anbefalt den gangen): breisjarken, 15-meteren og 21-meteren.** Det er de tre båtene som lønner seg dårligst i dag, de har plass på dekk, og reglene gir dem hver sin rolle.
- B: bare 15- og 21-meteren. Mindre å bygge, men ingen kan kaste i fjordene.
- C: også de to hurtigsjarkene. De har lite lasterom og dekk, og den nye er 4,68 m bred og faller utenfor fjordunntaket.

**V2 Skal det også komme en egen snurrevadbåt?** (som spurt 22.12.2026; erstattet av valget over)
- **A (anbefalt den gangen): redskapet først, og en egen båt som et eget steg etterpå.** Da ser vi om redskapet er gøy og riktig balansert før en ny båt bygges rundt det.
- B: båten med i denne planen, som siste fase.
- C: ingen egen båt.

**V3 Rødspette, som er en ny art i spillet?**
- **A (anbefalt): med, som siste fase.** Den er 16 % av snurrevadfangsten under 11 m og gjør fjordfisket med den minste båten til noe eget. De andre fasene trenger den ikke. Den krever en rad i databasen, som Jonas må godkjenne.
- B: med fra start.
- C: ikke nå.

**V4 Hvor godt skal det lønne seg?** Netto per spilldøgn, i sesong og på riktig sted.
- **A (anbefalt): så båten blir et steg opp fra havsjarken (40 700 kr).** Foreslått mål den gangen: breisjarken 45–55 000, 15-meteren 60–80 000 og 21-meteren 80–110 000 kr. Etter 23.12.2026 gjelder de to første for snurrevadbåtene på 10,99 og 14,99 m, og prisen på båtene settes i S6 så veien til havflåten (fra 60 mill.) ikke blir kortere enn planlagt.
- B: som de andre redskapene i balanseplanen, 85–115 % av juksa på samme båt. Da tjener 15-meteren rundt 10 000 kr og er fortsatt et dårlig kjøp.
- C: som på sedlene, det dobbelte av garn. Garnet er for svakt i spillet nå, så det blir for lite.

## Fasene

Hver fase er én økt. **Ingenting er til salgs for spillerne før S6.** Til da ligger utstyret bak `adminOk()`, fordi arbeidsgrenen slippes hver natt. Den er på i lokale bygg og for Jonas' adminkonto, også på testadressen, men av for alle andre begge steder.

### S1 Reglene og ringen (steg 278)

- **Hva:** `rulesAt` svarer for snurrevad etter tabellen over, med båtens lengde, bredde og lasterom. Områdene i Lofotfisket ligger i kartdataene, men får hver sin regel i stedet for den ene de deler i dag. Klokkeslettene og avstandene til stående redskap legges til. Ringen: formen etter taulengden (880, 1 100 og 1 980 m per side), prøvd mot land, dybde, helning, regler og redskap i sjøen, langs hele ringen og ikke bare der båten ligger.
- **Filer:** ny `core/10g-snurrevad.js` (inn i malen etter `10e-krabbefabrikk.js`, og i `COVER` i `tests/run.py`), `core/03e-rules.js`, `tools/rules/` og `src/data/rules.json`.
- **Tester:** ny `tests/unit/snurrevad.test.mjs` (hver rad i regeltabellen med dato, sted og båt, sett rød først), `rules.test.mjs`.
- **Måles:** de 24 100 ekte kastene har posisjon. Hvor mange av dem sier spillet nei til? Et ja under 95 % betyr at en regel eller helningen er feil.
- **Ferdig når:** breisjarken får kaste innenfor fjordlinja og 15-meteren får nei samme sted, § 50 a og Lofotfiskets klokkeslett følger datoen, og målingen er ført inn her.

### S2 Kastet og fangsten (steg 279)

- **Hva:** kastet som egen tilstand på båten (`b.kast`: tau, not, tau, hiving, sekk), minutt for minutt mot den felles klokka, også når spillet er lukket (`catchUp`). Fangsten fra tettheten i hele ringen, med spredningen fra fangstdagbøkene, uttaket fordelt på rutene under ringen, seleksjonen i 130 mm, bomkast og hull i sekken. Mannskap (minst to på breisjarken, tre på de andre), kulde, tretthet, og lotten. Ferdigheten starter på halvparten av garnferdigheten til hver mann, ikke på null.
- **Hvorfor ikke `b.gop`:** et ukjent redskap der ville krasjet forrige utgave av spillet hvis nødbremsen ruller tilbake. Et eget felt blir bare oversett.
- **Filer:** `core/10g-snurrevad.js`, `core/10-gear.js` (`RIGS`, `gearRules`), `core/05-vessels.js` (minuttet), `core/04-crew.js` (`OPPG`), `core/03c-stability.js` (vekta), ny `tools/kalibrering/ers_snurrevad.py`.
- **Tester:** `snurrevad.test.mjs` (tiden, fangsten, uttaket, avbrudd, full last, en lagring midt i et kast), og den samme lagringen åpnet i forrige utgave uten krasj.
- **Måles:** kilo per kast og døgn mot tabellene over, i mars, juni, september og desember. Artsblandingen per område. Dybden og helningen der de ekte kastene ligger, lest fra spillets eget kart.
- **Ferdig når:** medianen og 90 %-tallet er innen 25 % av sedlene i de fire månedene, og et kast går ferdig med spillet lukket.

### Båtene: 10,99 m og 14,99 m (steg 285a og 285b)

- **Hva:** to nye båttyper bygd for snurrevad, med nettrommel, tautromler, vinsj og galge i modellen. Jonas starter modelløktene selv. De ligger låst til S6. Bestillingen med mål, utstyr, arbeidsflyt og felt i `VESSELS`: `docs/skipsmodeller/snurrevadbaatene-bestilling.md`.
- **Rekkefølgen mellom dem** er fri. Den første må være inne før S3.
- **Måles:** `tools/kalibrering/snurrevad_fangst.mjs` på nytt med de ekte typene. begge snurrevadbåtene er målt (steg 285a og 285b, 23.12.2026, «Målingen i S2»).

### S3 Kjøpet og skjermen (steg 280)

- **Hva:** tau og not i butikken gjennom `buyGate` og `equipFits`, bare for båtene som er bygd for snurrevad, riggen under «Om bord», ringen i kartet, «Kast», «Hiv inn» og framdriften på skjermen, sekken når den kommer opp, dekksloggen, og bøting av nota.
- **Filer:** `core/02-species-gear.js` (`EQUIP`), `ui/03d-setmode.js`, `ui/03-map.js`, `ui/08-actions.js`, `ui/10-gear-ui.js`, `ui/04-panels-instruments.js`, `ui/phone/12-utstyr-redskap.js`, `ui/phone/05-rigg-innst-admin.js`.
- **Venter på:** steg 143 (eier `ui/08-actions.js`) og den første av de to båtene (285a eller 285b).
- **Tester:** ny `tests/snurretest.py` (kjøp, rigg, kast, hiv inn, stoppet av regel), `geartest`, skjermbilder i 800×1280 og 1280×800.

### S4 3D: utstyret i bevegelse og kastet i sjøen (steg 281)

- **Hva:** nettrommelen og tautromlene, som er egne deler i de to modellene, går rundt og fylles og tømmes etter kastet. Kastet tegnes fra `b.kast` med `drawSeine`: tauene der båten har gått, hivingen, og sekken opp på siden. Under vann: nota på bunnen.
- **Filer:** ny `tools/gear/snurrevad.py` (nota og sekken), `view3d/20-trawl-seine.js`, `view3d/10-gear.js`.
- **Venter på:** begge båtene (285a og 285b), og steg 121 for folkene (`deckcrew.js`). Uten det står de på plassene de har ved haleren.
- **Tester:** ny `tests/snurreshot.py`, `vessel3d`, `potshot`. Målt bildetakt og lastetid før og etter på vanlig telefonprofil.

### S5 Driftsplanen (steg 282)

- **Hva:** ringen i Driftsplan 3 med snurrevad: skipperen kaster på de beste stedene i ringen, flytter når fangsten faller, venter når karet er fullt, holder klokkeslettene i Lofoten og går inn når lasten er full.
- **Filer:** `core/06k-plan3.js`, `core/06g-plan2.js`, `core/06h-plan2-engine.js`, `ui/05d-plan2.js`.
- **Tester:** `driftsplan2test` (ny del), og en uke spilt med `tests/redskapsdag.py`.

### S6 Styrken, Kystvakta og åpningen (steg 283)

- **Hva:** tallene settes mot V4 med målingen fra balanseplanen (fem frø, sør, midt og nord, mars og august). Prisen på de to båtene og på tau og not settes her, og båtene låses opp. Kystvakta sjekker ringen, taulengden, maskevidden og bifangsten. NPC-snurrevadbåtene på kysten kaster i stedet for å drive som juksebåter. Fiskeguiden, Regler-appen og patchnotatet. Så åpnes salget.
- **Filer:** `core/10g-snurrevad.js`, `core/09j-kystvakt.js`, `core/05-vessels.js`, `ui/06f-fishguide.js`, `ui/phone/03-regler.js`, `ui/phone/patch/`.
- **Venter på:** B4 i balanseplanen (bestanden).
- **Tester:** `kystvakttest`, `redskapsdag.py`, stikkprøver ved Egersund, Ålesund, Myre og Båtsfjord.
- **Leses av etterpå:** kroner per dag ute med snurrevad (`plan_day`, som får redskapet i B2), hvor mange som eier en av de to båtene, og hvor mange som kjøper tau og not.

### S7 Rødspette (steg 284, bare med V3 A)

- **Hva:** arten med utbredelse, sesong og pris fra sedlene, minstemål, og flyndrefisket innenfor fjordlinjene 1.6–31.12 med 170 mm for båter under 11 m.
- **Filer:** `core/02-species-gear.js`, `core/03f-fiske.js`, `tools/npc/fiske.py`, `src/data/fiske.json`, mottakene, Fiskeguiden, og en rad i `cheat_sp` (ny migrering, så PR til Jonas).

## Rekkefølgen

- **S1 er ferdig (22.12.2026).** Ringen er koblet inn i `src/index.html` og `COVER` i `tests/run.py` etter at PR #932 og #889 ble flettet. **S2 er ferdig (23.12.2026).** Så kommer den første av de to båtene (285a eller 285b), og deretter S3, som også venter på steg 143.
- **S6 bør ikke komme før B4.** Ett kast tømmer halve ruta. Settes styrken før bestanden er endret, må den settes to ganger, som balanseplanen advarer mot for de andre redskapene.
- **Trålen (32a) får det lettere.** Prøven av en hel linje mot regler og bunn, og et redskap som går mot klokka, blir bygd her først.

## Målingen i S1 (22.12.2026)

De ekte kastene fra fangstdagbøkene (redskap 61, norske fartøy på 15–28 m, bare de som er meldt med posisjon) er spurt i spillet på samme sted, dato, klokkeslett og båtlengde: `tools/kalibrering/ers_snurrevad.py --kast` og `tools/kalibrering/snurrevad_lov.mjs`. Dagbøkene har ikke kursen, så ringen er prøvd på åtte kurser, og det beste svaret teller.

| | Kast | Stedet lov | Hele ringen lov | … med § 50 a og de stengte feltene slik de var den dagen |
|---|---:|---:|---:|---:|
| Alle under 28 m | 23 745 | 92,6 % | 92,0 % | **96,2 %** |
| 15–21 m | 10 063 | 95,2 % | 94,1 % | 96,3 % |
| 21–28 m | 13 682 | 90,8 % | 90,5 % | 96,0 % |
| 2025 | 12 076 | 93,5 % | 92,9 % | 95,3 % |
| 2026 | 11 669 | 91,7 % | 91,1 % | 97,1 % |

- **Målet på 95 % holder når § 50 a og de stengte feltene er regnet som de var den dagen, ikke ellers.** I 2025 gjaldt § 50 a bare hyse, og i 2026 ble området åpnet i fire trinn: 10. april, 23. april, 30. april og 12. mai (J-56-, J-60-, J-64- og J-73-2026), hvert med sine grenser. Målingen følger datoene (`snurrevad_lov.mjs --selftest`), men åpningene krevde sorteringspanel, og dagbøkene sier ikke hvem som hadde det. Feltene for torsketrål og snurrevad i spillet er de som var stengt 22.12.2026, og alle de 354 kastene i dem er fra før de ble stengt. Med reglene slik spillet har dem, er 92,0 % lov, og 90,6 % når de 370 kastene som starter på land i spillets kart (1,5 %), er med.
- **De vanligste grunnene til nei:** § 50 a 3,7 %, stengte felt 1,5 %, J-209-2026 § 32 0,8 %, fjordlinjene 0,8 %, land under ringen 0,5 %, nattforbudet i Nordland 0,4 %, lokale forbud 0,1 %. Resten er høyst 0,3 % hver.
- **J-209-2026 § 32:** 139 av de 198 kommer fra to båtlengder (27,15 og 27,97 m), mens de andre følger regelen. Kartlaget til Fiskeridirektoratet sier det samme som spillet, så regelen står. Grunnen (en dispensasjon?) er ikke funnet.
- **Bunnen under ringen** (18 790 kast der det detaljerte kartet finnes): grunneste punkt er over 25 m for 99,5 % og over 68 m for 90 %. Dypeste punkt er under 335 m for 98 % og under 528 m for 99,9 %. Bratteste 200 m er 0,098 for 90 %, 0,171 for 98 % og 0,211 for 99,5 %. Derfor er grensene i spillet minst 15 m, høyst 0,25 bratt, og høyst taulengden delt på 2,5 i dybde (792 m med ni kveiler, 352 m med fire).
- **Fra start til stopp** i et kast er det 0,9, 2,0, **3,2**, 4,6 og 6,6 km (10, 25, 50, 75 og 90 %). Dagbøkene har ingen dybde for snurrevad.
- **Stikkprøve av ringen** (punkt for hver kilometer i sjøen innenfor 12 km, 15. oktober kl. 12, etter torsk; `--steder`):

| Kan kaste | Breisjarken | Den nye hurtigsjarken | 15-meteren | 21-meteren |
|---|---:|---:|---:|---:|
| Egersund | 95 % | 95 % | 90 % | 90 % |
| Ålesund | 88 % | 81 % | 83 % | 0 % (torsk innenfor grunnlinja) |
| Myre | 90 % | 90 % | 83 % | 40 % |
| Båtsfjord | 96 % | 41 % (fjordlinja) | 41 % | 39 % |

## Målingen i S2 (23.12.2026)

Kastet i spillet mot de ekte: fangstdagbøkene 2023–2026 (52 899 kast) og sluttsedlene 2023–2026 (23 980 dager), begge med redskap 61. `tools/kalibrering/snurrevad_fangst.mjs` spiller hele kast med spillets kjerne på de ekte stedene, datoene og båtlengdene, og `ers_snurrevad.py` og `sedler_snurrevad.py` leser kildene. **Alle 40 tallene er innenfor 25 %.** Den på under 11 m er målt på nytt med sin egen type (`snurrevad11`, steg 285b, 23.12.2026; før henne breisjarken, med de samme tallene på 5 kg nær). Hver rute er median / 90 %-tall i kilo, spillet mot kilden:

| | Mars | Juni | September | Desember |
|---|---:|---:|---:|---:|
| 18–21 m, per kast | 2 471 / 9 516 mot 2 510 / 10 603 | 1 179 / 4 025 mot 1 403 / 4 426 | 1 020 / 3 581 mot 870 / 3 300 | 1 404 / 4 903 mot 1 229 / 4 639 |
| 18–21 m, per døgn | 7 329 / 23 670 mot 9 000 / 23 920 | 4 128 / 12 512 mot 5 037 / 13 341 | 3 590 / 11 030 mot 2 905 / 10 170 | 4 465 / 14 620 mot 3 630 / 13 560 |
| 21–28 m, per kast | 3 032 / 11 005 mot 3 178 / 13 745 | 1 125 / 5 361 mot 1 200 / 5 638 | 898 / 4 008 mot 1 000 / 4 200 | 964 / 3 561 mot 1 090 / 4 276 |
| 21–28 m, per døgn | 9 608 / 29 641 mot 11 533 / 34 000 | 4 390 / 18 259 mot 5 400 / 17 529 | 3 672 / 14 978 mot 4 695 / 15 194 | 3 345 / 11 733 mot 3 652 / 13 265 |
| Snurrevadbåten 10,99 m, per dag | 844 / 5 794 mot 1 046 / 4 823 | 523 / 3 199 mot 500 / 3 186 | 324 / 1 775 mot 339 / 1 840 | 507 / 3 410 mot 434 / 4 365 |

- **De svakeste tallene:** 18–21 m per døgn er 24 % over i median i september og 23 % over i desember. Snurrevadbåten på 10,99 m er 19 % under i median og 20 % over i 90 %-tallet i mars, og 17 % over og 22 % under i desember. Kilden er selv usikker der: 80 %-intervallet for desember er 326–521 kg i median og 3 135–5 192 kg i 90 %-tallet.
- **Målingen er lik hver gang:** hvert sted og hvert kast har sine egne faste trekk. Med andre trekk flytter de knappeste tallene seg rundt tre prosentpoeng, så et tall på 24 % kan bli 26.
- **De andre månedene** er ikke del av kravet, og noen er utenfor: 18–21 m er 26 % under per kast i juli. 21–28 m er 43 % over i juli og 35 % over i august (90 %, per døgn). Breisjarken er 35 % over i februar og 34 % over i april (90 %), og 30 % under i juli og 25 % under i august (median).
- **Snurrevadbåten på 14,99 m** (`snurrevad15`, steg 285a, målt 23.12.2026 mot de samme kildene; før henne spillets 15-meter) har ingen dagbøker (den korteste båten der er 18,0 m), så kastet hennes er satt som for 18–21 m. Hun er holdt mot sedlene for 14–15 m, der en landing er gjort om til et døgn (median / 90 %-tall i kilo per døgn, spillet mot kilden; telles ikke med i kravet):

| | Mars | Juni | September | Desember |
|---|---:|---:|---:|---:|
| Snurrevadbåten 14,99 m, per døgn | 3 192 / 19 325 mot 6 721 / 19 907 | 2 133 / 9 259 mot 2 211 / 7 457 | 1 979 / 7 371 mot 1 692 / 5 125 | 1 950 / 8 731 mot 915 / 6 591 |

  Hun er altså jevnere gjennom året enn de ekte: 53 % under i median i mars, 4 % under i juni, 17 % over i september og 113 % over i desember. Hun gjør 1 / 3 / 4 kast i døgnet (kvartilene). De andre tallene i tabellen over er de samme som før (høyst 10 kg unna).
- **Snurrevadbåten på 10,99 m, ett kast på de samme stedene** (samme dag og klokkeslett): Ålesund 3 kg på 42 minutter (31 m dypt), Myre 132 kg på 45 minutter og Båtsfjord 43 kg på 45 minutter. I Båtsfjord får den store båten nei, for stedet er innenfor fjordlinja.
- **Ett kast på tre steder langs kysten** (`--steder`, 5. oktober kl. 9, tre mann): Ålesund 354 kg på 85 minutter, Myre 617 kg på 89 minutter og Båtsfjord 2 436 kg på 97 minutter. Mest sei alle tre stedene.
- **Artene** (torsk / hyse / sei i prosent, spillet mot dagbøkene): mars 66/18/15 mot 68/16/13, juni 22/41/29 mot 19/43/17, september 26/23/49 mot 21/24/52, desember 23/11/64 mot 13/10/74.

| Hovedområde | Torsk/hyse/sei i spillet | I dagbøkene | Kilo per kast, spillet mot dagbøkene |
|---|---:|---:|---:|
| 00 | 60/17/23 | 29/16/54 | 2 775 mot 3 593 |
| 03 | 44/29/27 | 34/33/31 | 2 725 mot 2 604 |
| 04 | 68/9/23 | 61/13/18 | 3 328 mot 3 765 |
| 05 | 48/18/31 | 58/15/24 | 3 078 mot 3 491 |
| 07 | 9/23/65 | 5/22/59 | 1 384 mot 1 456 |
| 08 | 26/22/47 | 32/11/35 | 801 mot 1 019 |
| 09 | 35/38/25 | 5/84/4 | 701 mot 1 000 (254 kast) |
| 12 | 4/11/20 | 1/6/0 | 1 625 mot 2 228 |
| 20 | 32/61/6 | 26/74/0 | 5 119 mot 2 471 |
| 28 | 15/24/55 | 6/17/60 | 848 mot 1 118 |
| 42 | 12/17/61 | 9/11/62 | 1 808 mot 1 336 |

- I område 20 fisker spillet dobbelt så mye som dagbøkene, og i 00 er torsken for mye av fangsten og seien for lite. Det følger av hvor fisken står i spillet, og snurrevaden har ikke egne steder. I 37 og 39 er de ekte kastene mest sild og andre arter spillet ikke fisker slik.
- **Stikkprøven,** hele kast minutt for minutt 5. oktober på det ekte kartet: ett kast med hver av de tre båtene ga 7–110 kg ved Egersund, 15–458 kg ved Ålesund, 236–2 735 kg ved Myre og 32–419 kg ved Båtsfjord, på 42–100 minutter. Det som ble tatt av bestanden, er det som kom om bord pluss det som ble igjen dødt, på ett kilo nær. Ett kast sier ingenting om nivået: det gjør tabellene over.
- **Kastet med spillet lukket** og lagringen i utgaven før: `tests/snurrevadtest.py --old <dist>`, kjørt mot bygget av `main` (det spillerne har) 23.12.2026. Utgaven før åpner lagringen, lar kastet ligge urørt, og den nye fortsetter der kastet var. Har båten sluttet å fiske i mellomtida, er kastet avbrutt uten fangst, og dekksdagboka sier det.

## Avgjort i S2

- **Et kast som ville sluttet inne i en forbudt time, begynnes ikke.** Er det begynt i tide og blir forsinket, hives det ferdig, som på ekte: redskapet kan ikke bli stående.
- **Ringen prøves bare når kastet begynner,** ikke mens båten hiver.
- **Kastet går ferdig om karet på dekk er fullt.** Er lasten full, blir resten av sekken igjen i sjøen som død fisk, og det trekkes fra bestanden.
- **Ingen går til køys mens kastet er i sjøen,** og garn, line og teiner kan ikke settes eller trekkes imens.
- **Lofotforskriften § 8 den andre veien:** garn og line settes ikke nærmere vår egen båt som fisker med snurrevad, enn 0,2 nautiske mil (0,5 i 00–03 og 00–04). De andre spillernes kast kjenner ikke spillet, for posisjonen de deler sier ikke hvor ringen ligger.
- **Fangst over kvoten i et kast** er tilsiktet når kvoten var full, og arten var minst halvparten av fisken, da nota ble satt (`b.kast.ti`). Det er regelen garn og line har (V-B i `docs/planer/vederlag-tilsiktet.md`): man vet ikke hva som er i nota før den er oppe. Slik fangst inndras uten vederlag, og loggen sier det når kastet begynner.

## Antatt eller usikkert

- **Hvordan kastet deles opp:** at båten setter i rundt 7 knop, og at ringen da er 1,3 km bred med fullt tau, 0,7 km med fem kveiler og 0,6 km med liten not. Bare hele varigheten er målt. Settingen blir da rundt 19 og 9 minutter.
- **Taulengden** i § 15 og § 32 leses som per side. Teksten sier det ikke rett ut.
- **Båter under 18 m:** fangstdagbøkene har ingen kast fra dem (den korteste er 18,0 m). Snurrevadbåten på 10,99 m er satt mot sedlene per dag, og den på 14,99 m er målt som 18–21 m. Sedlene for 14–15 m ligger over spillet i mars og under i desember («Målingen i S2»).
- **Dagen til den på 10,99 m:** lengden på dagen og tiden mellom kastene er som på 18–21 m, for sedlene har ingen klokkeslett.
- **Hvor kastet settes i målingen:** stedene er valgt så godt som de ekte fartøyene velger dem (kvartilene 0,43, 0,73 og 0,90 blant plassene i samme lokasjon, etter spillets egen fisk).
- **De to nye båtene:** fangsten følger båtens lengde, bredde og lasterom (`snvBoat`), så S1 og S2 virker for dem uten endring. Begge er målt (steg 285a og 285b). Fangstdagbøkene har ingen kast fra båter under 18 m.
- **Fjordunntaket** krever at båtens mål er dokumentert overfor Fiskeridirektoratet. Spillet regner båtens mål som dokumentert. De lokale forbudene er funnet og bygd inn (over).
- **Avstanden til andres redskap** er 0,2 nautiske mil overalt i spillet. Forskriften har tallet bare for Lofotfisket (§ 8, 0,5 mil i 00–03 og 00–04).
- **Linefeltene i Lofoten:** spillet stopper snurrevad der bare når det står en line i feltet, og varsler ellers. Felleshavene regnes som i bruk hele sesongen, så de er åpne kl. 10–17.
- **Bunnen:** kastene viser hvor bratt det fiskes, ikke hvor nota setter seg fast. Hull i sekken er satt til 0,5 % og bomkast til 3 % av kastene.
- **Lotten for snurrevad under 28 m** er regnet etter tabellen for garn (Jonas 23.12.2026: «Som garn»). Satsen står i Fiskerioverenskomsten, som bare ligger i Fiskarlagets medlemsapp (lest på fiskarlaget.no 23.12.2026). Fra 28 m gjelder § 6, som også er for snurrevad. Legger noen fram avtalen, byttes tabellen i `lottFishery` (`core/04-crew.js`).
- **Prisen på utstyret** er ikke funnet i noen kilde. Den settes etter innbetalingstiden.
- **Målene i V4** er øktas forslag, regnet mot dagens tall for havsjarken. De blir feil hvis B3 eller B4 flytter juksa.
- **I sør blir det tynt til S7:** torsken er der bare lov som bifangst, og rødspette og lysing finnes ikke i spillet.

## Hva planen ikke gjør

- Ingen snurrevad på kystnotbåten eller andre båter over 28 m (H6).
- Ingen snurrevad på noen av båtene som finnes i dag (V1, 23.12.2026), og ingen ombygging av dem på verftet.
- Ikke rattet under kastet i første omgang. Det hører til «hånda på rattet når man vil», og kan tas når steg 143 er ferdig med styringen.
- Ingen levendelagring av torsk, ingen småmasket snurrevad etter sild, og ingen deling av store kast mellom båter.
- Ikke lysing og andre flyndrer enn rødspette.
- Ingen endring av garn, line, juksa eller bestanden. Det er balanseplanen.
- Ingenting selges for ekte penger.

## Kilder

- Høstingsforskriften: https://lovdata.no/dokument/SF/forskrift/2021-12-23-3910
- J-209-2026: https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-209-2026
- Lofotfisket 2026: https://lovdata.no/dokument/LTII/forskrift/2025-12-19-2914
- Torsk i Nordsjøen og Skagerrak 2026: https://lovdata.no/dokument/SF/forskrift/2025-12-19-2805
- Bredden på de ekte båtene: Fiskeridirektoratets fartøyregister, `api.fiskeridir.no/vessel-api/api/v1/vessels` (lest 23.12.2026; bare målene er brukt).
- Sluttsedlene 2025: `register.fiskeridir.no/uttrekk/`. Fangstdagbøkene 2025 og 2026 (DCA, redskap 61): `register.fiskeridir.no/vms-ers/ERS/`. Per kast er summen av alle arter i samme melding, starttid og startposisjon, og bare siste versjon av hver melding.

## Status

- 22.12.2026: planen skrevet på grenen `claude/sweet-wozniak-psjxf1`.
- 22.12.2026: valgene tatt (A på alle fire), steg 278–285 lagt i køen og startmeldingen for 278 skrevet. To feil i planen rettet: områdene i Lofotfisket ligger i kartdataene fra før, og `adminOk()` er av for vanlige spillere også på testadressen.
- 22.12.2026: S1 bygd (steg 278, gren `claude/charming-maxwell-z0evpa`, PR #943): reglene, de lokale forbudene, ringen og målingen. Garn og line får nå riktig beskjed i line- og snurrevadfeltene i Lofoten. Ingenting er til salgs.
- 23.12.2026: S2 bygd (steg 279, gren `ccr-ea089d54-kbw3el`): kastet, fangsten, mannskapet, lotten og målingen. Kastet startes bare fra testene og `snvDev()` i konsollen for administratorer.
- Linja i `docs/INDEKS.md` legges inn når PR #885, som eier fila, er flettet.
- 23.12.2026: **båtene avgjort på nytt** etter sluttsedlene per lengde: ingen av dagens båter, to nye på 10,99 og 14,99 m med utstyret fast på båten. Båtene er flyttet foran S3 (steg 285a og 285b).
